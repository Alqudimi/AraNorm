"""Corpus-wide summarization aggregation (since 1.63.0).

One engine that answers, in a single pass, the question every
content desk, digest builder and RAG pipeline asks about an incoming
collection: **what is every document actually saying, how much of the
corpus survives the extractive cut, and which documents are so verbose
that summarization discards most of them?**

The engine reuses the exact extractive summarizer the summarization
toolkit has always exposed — :class:`~aranorm.analysis.summarizer.ArabicTextSummarizer`
with its TF-IDF sentence scoring, the lead-position bonus and the
stop-word filtering — with zero drift: the per-document verdicts
inside the report agree field-for-field with ``summarize(t)`` for
every document.  On top of the per-document evidence the engine adds
the corpus aggregates the single-text surface never computed as one
report: the aggregate word compression over the documents with
evidence (total kept words / total original words), the mean
compression with its population spread, the total sentence counts,
the most-verbose / most-succinct triage entry points with the
earlier-index tie rule, the dominant keywords (the vocabulary the
extractor's selection keyed on across the corpus, ranked by document
frequency), and the honest evidenced / unevidenced split — a document
without a single Arabic letter (empty, whitespace-only,
punctuation-only, digit-only or Latin-only) is reported as *without
summarization evidence*, never a measurement: the extractor's
TF-IDF selection scores sentences via Arabic content words, so such
documents yield the engine's zero-content defaults (an empty summary
or a pass-through with compression 0.0), not a compression reading.

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Documents keep input order and the same
corpus produces byte-identical JSON in every process.

Example
-------
>>> from aranorm.analysis.summary_corpus import analyze_corpus_summarize
>>> report = analyze_corpus_summarize(["العلم نور. يفتح العقل أبواب الفهم.", "مرحبا"])
>>> report.texts_count
2
>>> report.evidenced
2
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional

from aranorm.analysis.summarizer import ArabicTextSummarizer, SummaryResult
from aranorm.exceptions import InvalidTextError
from aranorm.utils.constants import ARABIC_LETTERS

SUMMARY_KEYWORD_LIMIT = 10  # dominant_keywords cap (document-frequency ranked)
VERBOSE_DOC_THRESHOLD = 0.3  # per-document "most verbose" routing gate
LEAN_CORPUS_THRESHOLD = 0.7  # aggregate "already lean" routing gate


@dataclass
class SummaryDoc:
    """Per-document summarization verdict inside a :class:`SummaryCorpusReport`.

    Carries every :meth:`SummaryResult.to_dict` field except the echoed
    ``original_text`` (zero drift with :func:`summarize` for every field
    it carries; the report is position-addressed, not text-addressed —
    same doctrine as :class:`~aranorm.analysis.quality_corpus.QualityDoc`).
    """

    index: int  # position of the document in the input
    summary_text: str
    summary_sentences: List[str]
    sentence_scores: Dict[str, float]
    original_sentence_count: int
    summary_sentence_count: int
    compression_ratio: float
    top_keywords: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "summary_text": self.summary_text,
            "summary_sentences": list(self.summary_sentences),
            "sentence_scores": dict(self.sentence_scores),
            "original_sentence_count": self.original_sentence_count,
            "summary_sentence_count": self.summary_sentence_count,
            "compression_ratio": self.compression_ratio,
            "top_keywords": list(self.top_keywords),
        }


@dataclass
class SummaryCorpusReport:
    """Corpus-wide summarization report (since 1.63.0).

    Attributes
    ----------
    texts_count:
        Number of documents in the input.
    documents:
        One :class:`SummaryDoc` per input document, in input order
        (zero drift with ``summarize(t)`` for every carried field).
    evidenced:
        Documents with summarization evidence (at least one Arabic
        letter — the content word the extractor's TF-IDF selection
        scores sentences by).
    unevidenced:
        Documents without summarization evidence — empty,
        whitespace-only, punctuation-only, digit-only or Latin-only
        (no Arabic letter), reported as *without summarization
        evidence*, never a compression reading.
    mean_compression:
        Mean ``compression_ratio`` over the documents **with evidence**;
        the unevidenced are excluded (their 0.0 is the engine's
        zero-content default, not a measurement).  An all-unevidenced
        corpus yields 0.0.
    compression_std:
        Population standard deviation of the compression ratios over
        the documents with evidence.
    corpus_compression_ratio:
        The aggregate cut: total kept words / total original words over
        the documents with evidence.  This is the honest corpus-level
        counterpart of the engine's word-based per-document
        ``compression_ratio`` — long documents weigh proportionally.
    total_original_sentences:
        Sum of ``original_sentence_count`` over the documents with
        evidence.
    total_summary_sentences:
        Sum of ``summary_sentence_count`` over the documents with
        evidence.
    most_verbose:
        Index of the evidenced document with the **lowest**
        ``compression_ratio`` — the extractor discards most of it
        (``None`` when no document carries evidence); ties resolve to
        the earlier index.
    most_succinct:
        Index of the evidenced document with the **highest**
        ``compression_ratio`` — already lean (``None`` when no document
        carries evidence); ties resolve to the earlier index.
    dominant_keywords:
        The vocabulary the extractor's selection keyed on across the
        documents with evidence, ranked by document frequency (a
        keyword counts once per document regardless of repetitions);
        ties resolve to the lexicographically earlier keyword; capped
        at :data:`SUMMARY_KEYWORD_LIMIT` entries.  Empty when no
        document carries evidence.
    recommendations:
        Deterministic, actionable next steps.
    """

    texts_count: int
    documents: List[SummaryDoc] = field(default_factory=list)
    evidenced: int = 0
    unevidenced: int = 0
    mean_compression: float = 0.0
    compression_std: float = 0.0
    corpus_compression_ratio: float = 0.0
    total_original_sentences: int = 0
    total_summary_sentences: int = 0
    most_verbose: Optional[int] = None
    most_succinct: Optional[int] = None
    dominant_keywords: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "texts_count": self.texts_count,
            "documents": [d.to_dict() for d in self.documents],
            "evidenced": self.evidenced,
            "unevidenced": self.unevidenced,
            "mean_compression": self.mean_compression,
            "compression_std": self.compression_std,
            "corpus_compression_ratio": self.corpus_compression_ratio,
            "total_original_sentences": self.total_original_sentences,
            "total_summary_sentences": self.total_summary_sentences,
            "most_verbose": self.most_verbose,
            "most_succinct": self.most_succinct,
            "dominant_keywords": list(self.dominant_keywords),
            "recommendations": list(self.recommendations),
        }

    def to_json(self, *, indent: Optional[int] = 2) -> str:
        import json

        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    def summary(self) -> str:
        if self.texts_count == 0:
            return "Empty corpus."
        if self.evidenced == 0:
            return (
                f"Summarization: {self.texts_count} text(s) — 0 with summarization "
                f"evidence + {self.unevidenced} without."
            )
        return (
            f"Summarization: {self.texts_count} text(s) — {self.evidenced} with "
            f"summarization evidence + {self.unevidenced} without; aggregate "
            f"compression {self.corpus_compression_ratio:.2f}; most verbose at "
            f"index {self.most_verbose}."
        )


class SummaryCorpusAnalyzer:
    """Corpus-wide summarization over :class:`ArabicTextSummarizer` (since 1.63.0).

    Runs the exact default summarizer over every document (zero drift
    with :func:`summarize`), then aggregates the per-document verdicts
    into a corpus report: the aggregate word compression, the mean
    compression with its population spread over the documents with
    evidence, the total sentence counts, the most-verbose /
    most-succinct triage entry points with the earlier-index tie rule,
    the dominant keywords by document frequency, and the honest
    evidenced / unevidenced split — a document without a single Arabic
    letter is reported as *without summarization evidence*, never a
    compression reading.  Fully deterministic: the same corpus produces
    byte-identical JSON in every process.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.
    """

    def analyze(self, texts: Iterable[str]) -> SummaryCorpusReport:
        if isinstance(texts, str):
            raise InvalidTextError(
                "SummaryCorpusAnalyzer.analyze() expects an iterable of str documents, got a single str"
            )
        corpus = list(texts)
        for i, text in enumerate(corpus):
            if not isinstance(text, str):
                raise InvalidTextError(f"document at index {i} is {type(text).__name__}, expected str")

        engine = ArabicTextSummarizer()
        results: List[SummaryResult] = [engine.summarize(text) for text in corpus]

        documents = [
            SummaryDoc(
                index=i,
                summary_text=r.summary_text,
                summary_sentences=list(r.summary_sentences),
                sentence_scores=dict(r.sentence_scores),
                original_sentence_count=r.original_sentence_count,
                summary_sentence_count=r.summary_sentence_count,
                compression_ratio=r.compression_ratio,
                top_keywords=list(r.top_keywords),
            )
            for i, r in enumerate(results)
        ]

        # Evidence gate: a document without a single Arabic letter (empty,
        # whitespace-only, punctuation-only, digit-only or Latin-only)
        # yields the extractor's zero-content defaults — not a measurement.
        evidential_flags = [any(ch in ARABIC_LETTERS for ch in text) for text in corpus]
        evidential_indices = [i for i, flag in enumerate(evidential_flags) if flag]
        evidenced = len(evidential_indices)
        unevidenced = len(documents) - evidenced

        compressions = [documents[idx].compression_ratio for idx in evidential_indices]
        if compressions:
            mean_compression = sum(compressions) / len(compressions)
            variance = (
                sum((c - mean_compression) ** 2 for c in compressions) / len(compressions)
                if len(compressions) > 1
                else 0.0
            )
            compression_std = variance**0.5
        else:
            mean_compression = 0.0
            compression_std = 0.0

        kept_words = sum(len(documents[idx].summary_text.split()) for idx in evidential_indices)
        original_words = sum(len(corpus[idx].split()) for idx in evidential_indices)
        corpus_compression_ratio = round(kept_words / original_words, 4) if original_words else 0.0

        total_original_sentences = sum(documents[idx].original_sentence_count for idx in evidential_indices)
        total_summary_sentences = sum(documents[idx].summary_sentence_count for idx in evidential_indices)

        most_verbose: Optional[int] = None
        most_succinct: Optional[int] = None
        if evidential_indices:
            verbose_ratio = 1.1
            succinct_ratio = -1.0
            for idx in evidential_indices:  # input order → earlier index wins ties
                ratio = documents[idx].compression_ratio
                if ratio < verbose_ratio:
                    verbose_ratio, most_verbose = ratio, idx
                if ratio > succinct_ratio:
                    succinct_ratio, most_succinct = ratio, idx

        keyword_document_frequency: Dict[str, int] = {}
        for idx in evidential_indices:
            for keyword in set(documents[idx].top_keywords):
                keyword_document_frequency[keyword] = keyword_document_frequency.get(keyword, 0) + 1
        dominant_keywords = [
            keyword
            for keyword, _ in sorted(keyword_document_frequency.items(), key=lambda kv: (-kv[1], kv[0]))[
                :SUMMARY_KEYWORD_LIMIT
            ]
        ]

        recommendations: List[str] = []
        if corpus and evidenced == 0:
            recommendations.append(
                "No summarization evidence in any document — the texts may be empty or wordless; "
                "verify with summarize() on individual documents."
            )
        elif unevidenced > 0:
            recommendations.append(
                f"{unevidenced} document(s) carry no summarization evidence — review them "
                "individually with summarize()."
            )
        if (
            evidenced > 0
            and len(documents) > 1
            and all(documents[idx].original_sentence_count == 1 for idx in evidential_indices)
        ):
            recommendations.append(
                "Every evidenced document is a single sentence — summarization is a "
                "pass-through here; sentence-level tools (search(), keywords()) fit better."
            )
        if (
            evidenced > 0
            and most_verbose is not None
            and len(documents) > 1
            and documents[most_verbose].compression_ratio < VERBOSE_DOC_THRESHOLD
        ):
            recommendations.append(
                f"Document at index {most_verbose} is the most verbose "
                f"(compression ratio {documents[most_verbose].compression_ratio:.2f}) — "
                "the extractor discards most of it; trim or split it before downstream modeling."
            )
        if evidenced > 0 and len(documents) > 1 and corpus_compression_ratio > LEAN_CORPUS_THRESHOLD:
            recommendations.append(
                "The corpus is already lean (aggregate compression "
                f"{corpus_compression_ratio:.2f}) — documents carry little redundancy; treat it "
                "as a uniform collection or inspect the wording with search()."
            )
        if evidenced > 0 and len(documents) > 1 and dominant_keywords:
            top_keyword, top_frequency = next((kw, keyword_document_frequency[kw]) for kw in dominant_keywords)
            if top_frequency >= 2:
                recommendations.append(
                    f'"{top_keyword}" drives {top_frequency} summary(ies) across the corpus — '
                    f'inspect its wording with search(texts, "{top_keyword}") if it is unintended.'
                )

        return SummaryCorpusReport(
            texts_count=len(corpus),
            documents=documents,
            evidenced=evidenced,
            unevidenced=unevidenced,
            mean_compression=round(mean_compression, 4),
            compression_std=round(compression_std, 4),
            corpus_compression_ratio=corpus_compression_ratio,
            total_original_sentences=total_original_sentences,
            total_summary_sentences=total_summary_sentences,
            most_verbose=most_verbose,
            most_succinct=most_succinct,
            dominant_keywords=dominant_keywords,
            recommendations=recommendations,
        )


def analyze_corpus_summarize(texts: Iterable[str]) -> SummaryCorpusReport:
    """One-call corpus summarization — thin wrapper over :class:`SummaryCorpusAnalyzer`.

    Example
    -------
    >>> report = analyze_corpus_summarize(["العلم نور. يفتح العقل أبواب الفهم.", "مرحبا"])
    >>> report.texts_count
    2
    >>> report.unevidenced
    0
    """
    return SummaryCorpusAnalyzer().analyze(texts)


__all__ = [
    "LEAN_CORPUS_THRESHOLD",
    "SUMMARY_KEYWORD_LIMIT",
    "VERBOSE_DOC_THRESHOLD",
    "SummaryCorpusAnalyzer",
    "SummaryCorpusReport",
    "SummaryDoc",
    "analyze_corpus_summarize",
]
