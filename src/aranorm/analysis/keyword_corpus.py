"""Corpus-wide keyword analysis (since 1.60.0).

One engine that answers, for a whole collection, the question every
Arabic corpus builder, content curator and topic-aware pipeline asks:
**which words dominate every document, which terms characterize the
whole corpus, and which documents yield no keyword evidence at all?**

The corpus layer reuses the exact engine the single-text
:func:`aranorm.analyze_keywords` surface has always used —
:class:`aranorm.analysis.keyword_extractor.KeywordExtractor`, the
stop-word-filtered TF scorer with conservative clitic grouping
(``والطاقة`` / ``للطاقة`` / ``الطاقة`` share one canonical key) — with
zero drift: every per-document verdict inside the report agrees
field-for-field with ``analyze_keywords(t).to_dict()`` (``keywords``,
``top_keywords``, ``keyword_count``, ``content_word_count``,
``stop_word_count``, ``coverage_ratio``).

On top of the per-document evidence the report adds the corpus
aggregates the single-text surface never computed as one report:

* ``corpus_top_terms`` — the corpus-wide ranked vocabulary table
  ``[term, total_freq, doc_freq]`` over the same canonical keys the
  engine groups by (a term's reported surface is its most frequent
  corpus-wide form, ties resolved to the earliest corpus position;
  ranking is total frequency descending, then document frequency
  descending, then earliest appearance).
* ``shared_terms`` — the same table restricted to terms carried by at
  least two documents: the thematic glue that names what the corpus is
  about.
* ``vocabulary_size`` — the number of distinct canonical keys in the
  whole corpus; ``total_content_tokens`` — the total content-word
  occurrences corpus-wide.
* ``mean_coverage`` — mean ``coverage_ratio`` over **all** documents
  (unevidenced documents contribute 0.0).
* ``most_dense`` / ``least_dense`` — the triage entry points: the
  evidenced documents with the highest and lowest ``coverage_ratio``
  (ties resolve to the earlier index in both directions).
* the honest evidenced / unevidenced split — a document that yields no
  keyword at all (empty, punctuation-only, stop-words-only or shorter
  than the engine's minimum word length) is reported as *without
  keyword evidence*, never an invented verdict.

Everything is rule-based and fully deterministic: no models, no
network, no randomness.  Documents keep input order and the same
corpus produces byte-identical JSON in every process.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple

from aranorm.analysis.keyword_extractor import (
    KeywordExtractor,
    _ARABIC_WORD,
    _canonical_key,
    _normalise,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "KeywordCorpusAnalyzer",
    "KeywordCorpusReport",
    "KeywordDoc",
    "analyze_corpus_keywords",
]


@dataclass
class KeywordDoc:
    """Per-document keyword verdict inside a :class:`KeywordCorpusReport`.

    Field-identical to
    :meth:`aranorm.analysis.keyword_extractor.KeywordResult.to_dict`
    (zero drift with :func:`aranorm.analyze_keywords`) apart from the
    echoed text — deliberately not carried, the report is
    position-addressed.  Plus the document position.
    """

    index: int  # position of the document in the input
    keywords: List[Tuple[str, float]]
    top_keywords: List[str]
    keyword_count: int
    content_word_count: int
    stop_word_count: int
    coverage_ratio: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "keywords": [[word, score] for word, score in self.keywords],
            "top_keywords": list(self.top_keywords),
            "keyword_count": self.keyword_count,
            "content_word_count": self.content_word_count,
            "stop_word_count": self.stop_word_count,
            "coverage_ratio": self.coverage_ratio,
        }


@dataclass
class KeywordCorpusReport:
    """Corpus-wide keyword report (since 1.60.0).

    Attributes
    ----------
    texts_count:
        Number of documents in the input.
    documents:
        One :class:`KeywordDoc` per input document, in input order
        (field-identical to ``analyze_keywords(t).to_dict()`` apart
        from the echoed text).
    corpus_top_terms:
        The corpus-wide ranked vocabulary table ``[term, total_freq,
        doc_freq]`` over the engine's canonical keys (a term's
        reported surface is its most frequent corpus-wide form, ties
        resolved to the earliest corpus position; ranked by total
        frequency descending, then document frequency descending, then
        earliest appearance).
    shared_terms:
        ``corpus_top_terms`` restricted to terms carried by at least
        two documents — the thematic glue of the corpus.
    vocabulary_size:
        Number of distinct canonical keys in the whole corpus.
    total_content_tokens:
        Total content-word occurrences corpus-wide (every token that
        survived the stop-word filter, counted once per occurrence
        under its canonical key).
    mean_coverage:
        Mean ``coverage_ratio`` over **all** documents; unevidenced
        documents contribute 0.0.
    most_dense:
        Index of the evidenced document with the highest
        ``coverage_ratio`` (``None`` when no document carries keyword
        evidence); ties resolve to the earlier index.
    least_dense:
        Index of the evidenced document with the lowest
        ``coverage_ratio`` (``None`` when no document carries keyword
        evidence); ties resolve to the earlier index.
    evidenced:
        Documents that yield at least one keyword.
    unevidenced:
        Documents that yield no keyword — empty, punctuation-only,
        stop-words-only or too-short texts reported as *without
        keyword evidence*, never an invented verdict.
    recommendations:
        Deterministic, actionable next steps.
    """

    texts_count: int
    documents: List[KeywordDoc] = field(default_factory=list)
    corpus_top_terms: List[Tuple[str, int, int]] = field(default_factory=list)
    shared_terms: List[Tuple[str, int, int]] = field(default_factory=list)
    vocabulary_size: int = 0
    total_content_tokens: int = 0
    mean_coverage: float = 0.0
    most_dense: Optional[int] = None
    least_dense: Optional[int] = None
    evidenced: int = 0
    unevidenced: int = 0
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "texts_count": self.texts_count,
            "documents": [d.to_dict() for d in self.documents],
            "corpus_top_terms": [[t, total, docs] for t, total, docs in self.corpus_top_terms],
            "shared_terms": [[t, total, docs] for t, total, docs in self.shared_terms],
            "vocabulary_size": self.vocabulary_size,
            "total_content_tokens": self.total_content_tokens,
            "mean_coverage": self.mean_coverage,
            "most_dense": self.most_dense,
            "least_dense": self.least_dense,
            "evidenced": self.evidenced,
            "unevidenced": self.unevidenced,
            "recommendations": list(self.recommendations),
        }

    def to_json(self, *, indent: Optional[int] = 2) -> str:
        import json

        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    def summary(self) -> str:
        if self.texts_count == 0:
            return "Empty corpus."
        return (
            f"Keywords: {self.texts_count} text(s) — {self.vocabulary_size} distinct term(s) "
            f"({self.total_content_tokens} content token(s)), {len(self.shared_terms)} shared "
            f"across 2+ document(s); {self.evidenced} with keyword evidence + "
            f"{self.unevidenced} without."
        )


class KeywordCorpusAnalyzer:
    """Corpus-wide keyword analysis over :class:`KeywordExtractor` (since 1.60.0).

    Runs the exact default :class:`KeywordExtractor` engine over every
    document (zero drift with :func:`aranorm.analyze_keywords`), then
    aggregates the per-document verdicts into a corpus report: the
    corpus-wide ranked vocabulary table over the same canonical keys,
    the shared-term table (terms carried by 2+ documents), the
    vocabulary and content-token totals, the mean coverage, the
    most/least dense triage entry points with the earlier-index tie
    rule, and the honest evidenced / unevidenced split — a document
    that yields no keyword is reported as *without keyword evidence*,
    never an invented verdict.  Fully deterministic: the same corpus
    produces byte-identical JSON in every process.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.
    """

    def analyze(self, texts: Iterable[str]) -> KeywordCorpusReport:
        if isinstance(texts, str):
            raise InvalidTextError(
                "KeywordCorpusAnalyzer.analyze() expects an iterable of str documents, got a single str"
            )
        corpus = list(texts)
        for i, text in enumerate(corpus):
            if not isinstance(text, str):
                raise InvalidTextError(f"document at index {i} is {type(text).__name__}, expected str")

        engine = KeywordExtractor()
        documents: List[KeywordDoc] = []
        for i, text in enumerate(corpus):
            result = engine.extract(text)
            documents.append(
                KeywordDoc(
                    index=i,
                    keywords=list(result.keywords),
                    top_keywords=list(result.top_keywords),
                    keyword_count=result.keyword_count,
                    content_word_count=result.content_word_count,
                    stop_word_count=result.stop_word_count,
                    coverage_ratio=result.coverage_ratio,
                )
            )

        # Corpus-wide vocabulary table over the engine's canonical keys.
        # The inventory pass mirrors the engine's exact filtering and
        # grouping rules (same stop-word processor instance, same
        # normalisation, same canonical key, same minimum word length)
        # so every key-level total agrees with the per-document verdicts.
        key_total: Dict[str, int] = {}
        key_doc_indices: Dict[str, set] = {}
        key_first: Dict[str, Tuple[int, int]] = {}
        surface_total: Dict[str, Dict[str, int]] = {}
        surface_first: Dict[str, Dict[str, Tuple[int, int]]] = {}
        for i, text in enumerate(corpus):
            if not text or not text.strip():
                continue
            tokens = text.split()
            stop_set = engine.processor.process_detailed(text).stop_words_found
            for position, token in enumerate(tokens):
                w = _normalise(token)
                if w and w not in stop_set and _ARABIC_WORD.match(w) and len(w) >= engine.min_word_length:
                    key = _canonical_key(w)
                    key_total[key] = key_total.get(key, 0) + 1
                    key_doc_indices.setdefault(key, set()).add(i)
                    if key not in key_first or (i, position) < key_first[key]:
                        key_first[key] = (i, position)
                    surfaces = surface_total.setdefault(key, {})
                    firsts = surface_first.setdefault(key, {})
                    surfaces[w] = surfaces.get(w, 0) + 1
                    if w not in firsts:
                        firsts[w] = (i, position)

        corpus_top_terms: List[Tuple[str, int, int]] = []
        for key, total in key_total.items():
            surfaces = surface_total[key]
            # Representative surface: most frequent corpus-wide, ties
            # resolved to the earliest corpus position of that surface.
            word = max(surfaces, key=lambda s: (surfaces[s], -surface_first[key][s][0], -surface_first[key][s][1]))
            doc_freq = len(key_doc_indices[key])
            corpus_top_terms.append((word, total, doc_freq))
        corpus_top_terms.sort(key=lambda entry: (-entry[1], -entry[2], key_first[_canonical_key(entry[0])]))
        shared_terms = [entry for entry in corpus_top_terms if entry[2] >= 2]

        vocabulary_size = len(key_total)
        total_content_tokens = sum(key_total.values())

        evidenced_indices: List[int] = [doc.index for doc in documents if doc.keyword_count > 0]
        evidenced = len(evidenced_indices)
        unevidenced = len(documents) - evidenced

        coverages = [doc.coverage_ratio for doc in documents]
        mean_coverage = sum(coverages) / len(coverages) if coverages else 0.0

        most_dense: Optional[int] = None
        least_dense: Optional[int] = None
        if evidenced_indices:
            best_high = float("-inf")
            best_low = float("inf")
            for idx in evidenced_indices:  # input order → earlier index wins ties
                value = documents[idx].coverage_ratio
                if value > best_high:
                    best_high, most_dense = value, idx
                if value < best_low:
                    best_low, least_dense = value, idx

        recommendations: List[str] = []
        if corpus and evidenced == 0:
            recommendations.append(
                "No keyword evidence in any document — the texts may be empty, punctuation-only, "
                "stop-words-only or non-Arabic; verify with analyze_keywords() on individual documents."
            )
        elif unevidenced > 0:
            recommendations.append(
                f"{unevidenced} document(s) yield no keywords (empty, punctuation-only or "
                "stop-words-only) — review them individually with analyze_keywords()."
            )
        if evidenced > 0 and len(documents) > 1:
            if shared_terms and vocabulary_size > 0 and len(shared_terms) / vocabulary_size >= 0.5:
                recommendations.append(
                    f"The corpus shares {len(shared_terms)} term(s) across 2+ documents — a thematic "
                    "glue; tag the collection by shared_terms or rank its vocabulary with "
                    "corpus_top_terms."
                )
            elif vocabulary_size > len(shared_terms):
                recommendations.append(
                    f"Thematically scattered corpus ({vocabulary_size} distinct term(s), only "
                    f"{len(shared_terms)} shared across 2+ documents) — group thematically-similar "
                    "documents with cluster() before tagging."
                )
        if evidenced > 0 and len(documents) > 1 and corpus_top_terms:
            lead_term, lead_total, lead_docs = corpus_top_terms[0]
            if lead_docs >= 2:
                recommendations.append(
                    f'The term "{lead_term}" dominates the corpus (total frequency {lead_total} '
                    f"across {lead_docs} document(s)) — inspect its contexts with search(texts, "
                    f'"{lead_term}").'
                )
        if evidenced > 0 and most_dense is not None and least_dense is not None and most_dense != least_dense:
            recommendations.append(
                f"Triangulate keyword density at document #{most_dense} (most dense, coverage "
                f"{documents[most_dense].coverage_ratio:.2f}) and #{least_dense} (least dense, "
                f"coverage {documents[least_dense].coverage_ratio:.2f})."
            )

        return KeywordCorpusReport(
            texts_count=len(corpus),
            documents=documents,
            corpus_top_terms=corpus_top_terms,
            shared_terms=shared_terms,
            vocabulary_size=vocabulary_size,
            total_content_tokens=total_content_tokens,
            mean_coverage=round(mean_coverage, 4),
            most_dense=most_dense,
            least_dense=least_dense,
            evidenced=evidenced,
            unevidenced=unevidenced,
            recommendations=recommendations,
        )


def analyze_corpus_keywords(texts: Iterable[str]) -> KeywordCorpusReport:
    """One-call corpus keyword analysis — thin wrapper over :class:`KeywordCorpusAnalyzer`.

    Example
    -------
    >>> report = analyze_corpus_keywords(["الطاقة الشمسية مهمة للطاقة النظيفة", "طاقة الرياح طاقة نظيفة"])
    >>> report.texts_count
    2
    >>> report.shared_terms[0][0]
    'طاقة'
    """
    return KeywordCorpusAnalyzer().analyze(texts)
