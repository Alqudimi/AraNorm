"""Corpus-wide spelling aggregation (since 1.64.0).

One engine that answers, in a single pass, the question every content
desk, data-cleaning pipeline and pre-processing gate asks about an
incoming collection: **which documents carry spelling issues, what is
the corpus-wide error load, and which documents need a correction pass
first?**

The engine reuses the exact rule-based spell-checker the library has
always exposed — :class:`~aranorm.analysis.spelling_report.SpellingAnalyzer`
over :class:`~aranorm.processors.spelling_processor.SpellingProcessor`
with its unambiguous, high-precision correction table — with zero
drift: the per-document verdicts inside the report agree field-for-field
with ``analyze_spelling(t)`` for every document.  On top of the
per-document evidence the engine adds the corpus aggregates the
single-text surface never computed as one report: the corpus-wide
``error_rate`` (total applied corrections / total Arabic words over the
documents with evidence — the length-weighted counterpart of the
per-document ``1 - correct_ratio``), the mean ``correct_ratio`` with
its population spread, the total issue / word / rule counts, the
distinct correction pairs, the dominant corrections ranked by
corpus-wide occurrence, the aggregated correction-category
distribution, the most-error-prone / cleanest triage entry points with
the earlier-index tie rule, and the honest evidenced / unevidenced
split — a document without a single Arabic letter (empty,
whitespace-only, punctuation-only, digit-only or Latin-only) is
reported as *without spelling evidence*, never a measurement: the
rule table only fires on Arabic words, so such documents yield the
engine's zero-content defaults (``total_words == 0``, zero issues and
the flattering ``correct_ratio == 1.0``), not a cleanliness reading.

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Documents keep input order and the same
corpus produces byte-identical JSON in every process.

Example
-------
>>> from aranorm.analysis.spelling_corpus import analyze_corpus_spelling
>>> report = analyze_corpus_spelling(["الاعلام بالزبط مسئولية الجميع", "الاقتصاد يدفع التنمية"])
>>> report.texts_count
2
>>> report.evidenced
2
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional

from aranorm.analysis.spelling_report import SpellingAnalyzer, SpellingCorrection, SpellingReport
from aranorm.exceptions import InvalidTextError
from aranorm.utils.constants import ARABIC_LETTERS, CLEAN_CORPUS_THRESHOLD

SPELLING_CORRECTION_LIMIT = 10  # dominant_corrections cap (occurrence-ranked)
ERROR_PRONE_DOC_THRESHOLD = 0.5  # per-document "most error prone" routing gate
# CLEAN_CORPUS_THRESHOLD lives in aranorm.utils.constants (shared with the
# 1.65.0 filler corpus gate) and is re-exported here for path stability.


@dataclass
class SpellingDoc:
    """Per-document spelling verdict inside a :class:`SpellingCorpusReport`.

    Carries every :meth:`SpellingReport.to_dict` field except the echoed
    ``original_text`` (zero drift with :func:`analyze_spelling` for every
    field it carries; the report is position-addressed, not text-addressed —
    same doctrine as :class:`~aranorm.analysis.summary_corpus.SummaryDoc`).
    """

    index: int  # position of the document in the input
    corrected_text: str
    total_words: int
    spelling_issues_found: int
    unique_issues: int
    correct_ratio: float
    corrections: List[SpellingCorrection]
    category_distribution: Dict[str, int]
    confidence: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "corrected_text": self.corrected_text,
            "total_words": self.total_words,
            "spelling_issues_found": self.spelling_issues_found,
            "unique_issues": self.unique_issues,
            "correct_ratio": self.correct_ratio,
            "corrections": [correction.to_dict() for correction in self.corrections],
            "category_distribution": dict(self.category_distribution),
            "confidence": self.confidence,
        }


@dataclass
class SpellingCorpusReport:
    """Corpus-wide spelling report (since 1.64.0).

    Attributes
    ----------
    texts_count:
        Number of documents in the input.
    documents:
        One :class:`SpellingDoc` per input document, in input order
        (zero drift with ``analyze_spelling(t)`` for every carried field).
    evidenced:
        Documents with spelling evidence (at least one Arabic letter —
        the token class the rule table corrects).
    unevidenced:
        Documents without spelling evidence — empty, whitespace-only,
        punctuation-only, digit-only or Latin-only (no Arabic letter),
        reported as *without spelling evidence*, never a measurement.
    total_words:
        Sum of ``total_words`` over the documents with evidence.
    total_issues:
        Sum of ``spelling_issues_found`` over the documents with
        evidence (duplicate occurrences included).
    total_unique_rules:
        Sum of ``unique_issues`` over the documents with evidence.
    distinct_corrections:
        Number of distinct ``word->replacement`` pairs across the
        documents with evidence.
    error_rate:
        The corpus-wide error load: ``total_issues / total_words`` over
        the documents with evidence — the length-weighted counterpart
        of the per-document ``1 - correct_ratio``, so long documents
        weigh proportionally.  ``0.0`` when no document carries
        evidence or no word carries an issue.
    mean_correct_ratio:
        Mean ``correct_ratio`` over the documents **with evidence**;
        the unevidenced are excluded (their ``1.0`` is the engine's
        zero-content default, not a measurement).  An all-unevidenced
        corpus yields ``0.0``.
    correct_ratio_std:
        Population standard deviation of the correct ratios over the
        documents with evidence.
    dominant_corrections:
        The distinct correction pairs aggregated across the documents
        with evidence, ranked by corpus-wide occurrence count (a pair
        applied N times in one document counts N times); ties resolve
        to the lexicographically earlier pair; capped at
        :data:`SPELLING_CORRECTION_LIMIT` entries as ``"word->replacement"``
        strings.  Empty when no document carries an issue.
    dominant_categories:
        The aggregated correction-category distribution over the
        documents with evidence (``hamza`` | ``waw`` | ``alef`` |
        ``typo``), ordered by count descending then lexicographically;
        empty when no document carries an issue.
    most_error_prone:
        Index of the evidenced document with the **lowest**
        ``correct_ratio`` — the one a correction pass pays off on first
        (``None`` when no document carries evidence); ties resolve to
        the earlier index.
    cleanest:
        Index of the evidenced document with the **highest**
        ``correct_ratio`` (``None`` when no document carries evidence);
        ties resolve to the earlier index.
    recommendations:
        Deterministic, actionable next steps.
    """

    texts_count: int
    documents: List[SpellingDoc] = field(default_factory=list)
    evidenced: int = 0
    unevidenced: int = 0
    total_words: int = 0
    total_issues: int = 0
    total_unique_rules: int = 0
    distinct_corrections: int = 0
    error_rate: float = 0.0
    mean_correct_ratio: float = 0.0
    correct_ratio_std: float = 0.0
    dominant_corrections: List[str] = field(default_factory=list)
    dominant_categories: Dict[str, int] = field(default_factory=dict)
    most_error_prone: Optional[int] = None
    cleanest: Optional[int] = None
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "texts_count": self.texts_count,
            "documents": [d.to_dict() for d in self.documents],
            "evidenced": self.evidenced,
            "unevidenced": self.unevidenced,
            "total_words": self.total_words,
            "total_issues": self.total_issues,
            "total_unique_rules": self.total_unique_rules,
            "distinct_corrections": self.distinct_corrections,
            "error_rate": self.error_rate,
            "mean_correct_ratio": self.mean_correct_ratio,
            "correct_ratio_std": self.correct_ratio_std,
            "dominant_corrections": list(self.dominant_corrections),
            "dominant_categories": dict(self.dominant_categories),
            "most_error_prone": self.most_error_prone,
            "cleanest": self.cleanest,
            "recommendations": list(self.recommendations),
        }

    def to_json(self, *, indent: Optional[int] = 2) -> str:
        import json

        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    def summary(self) -> str:
        if self.texts_count == 0:
            return "Empty corpus."
        if self.evidenced == 0:
            return f"Spelling: {self.texts_count} text(s) — 0 with spelling " f"evidence + {self.unevidenced} without."
        return (
            f"Spelling: {self.texts_count} text(s) — {self.evidenced} with "
            f"spelling evidence + {self.unevidenced} without; error rate "
            f"{self.error_rate:.4f}; most error prone at index {self.most_error_prone}."
        )


class SpellingCorpusAnalyzer:
    """Corpus-wide spelling over :class:`SpellingAnalyzer` (since 1.64.0).

    Runs the exact default spell-checker over every document (zero
    drift with :func:`analyze_spelling`), then aggregates the
    per-document verdicts into a corpus report: the corpus-wide
    ``error_rate``, the mean ``correct_ratio`` with its population
    spread over the documents with evidence, the total issue / word /
    rule counts and the distinct correction pairs, the dominant
    corrections by corpus-wide occurrence, the aggregated category
    distribution, the most-error-prone / cleanest triage entry points
    with the earlier-index tie rule, and the honest evidenced /
    unevidenced split — a document without a single Arabic letter is
    reported as *without spelling evidence*, never a measurement.
    Fully deterministic: the same corpus produces byte-identical JSON
    in every process.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.
    """

    def analyze(self, texts: Iterable[str]) -> SpellingCorpusReport:
        if isinstance(texts, str):
            raise InvalidTextError(
                "SpellingCorpusAnalyzer.analyze() expects an iterable of str documents, got a single str"
            )
        corpus = list(texts)
        for i, text in enumerate(corpus):
            if not isinstance(text, str):
                raise InvalidTextError(f"document at index {i} is {type(text).__name__}, expected str")

        engine = SpellingAnalyzer()
        results: List[SpellingReport] = [engine.analyze(text) for text in corpus]

        documents = [
            SpellingDoc(
                index=i,
                corrected_text=r.corrected_text,
                total_words=r.total_words,
                spelling_issues_found=r.spelling_issues_found,
                unique_issues=r.unique_issues,
                correct_ratio=r.correct_ratio,
                corrections=list(r.corrections),
                category_distribution=dict(r.category_distribution),
                confidence=r.confidence,
            )
            for i, r in enumerate(results)
        ]

        # Evidence gate: a document without a single Arabic letter (empty,
        # whitespace-only, punctuation-only, digit-only or Latin-only)
        # yields the checker's zero-content defaults — not a measurement.
        evidential_flags = [any(ch in ARABIC_LETTERS for ch in text) for text in corpus]
        evidential_indices = [i for i, flag in enumerate(evidential_flags) if flag]
        evidenced = len(evidential_indices)
        unevidenced = len(documents) - evidenced

        total_words = sum(documents[idx].total_words for idx in evidential_indices)
        total_issues = sum(documents[idx].spelling_issues_found for idx in evidential_indices)
        total_unique_rules = sum(documents[idx].unique_issues for idx in evidential_indices)
        error_rate = round(total_issues / total_words, 4) if total_words else 0.0

        correct_ratios = [documents[idx].correct_ratio for idx in evidential_indices]
        if correct_ratios:
            mean_correct_ratio = sum(correct_ratios) / len(correct_ratios)
            variance = (
                sum((c - mean_correct_ratio) ** 2 for c in correct_ratios) / len(correct_ratios)
                if len(correct_ratios) > 1
                else 0.0
            )
            correct_ratio_std = variance**0.5
        else:
            mean_correct_ratio = 0.0
            correct_ratio_std = 0.0

        # Distinct correction pairs aggregated by corpus-wide occurrence.
        pair_counts: Dict[str, int] = {}
        for idx in evidential_indices:
            for correction in documents[idx].corrections:
                pair = f"{correction.word}->{correction.replacement}"
                pair_counts[pair] = pair_counts.get(pair, 0) + correction.count
        dominant_corrections = [
            pair for pair, _ in sorted(pair_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:SPELLING_CORRECTION_LIMIT]
        ]
        distinct_corrections = len(pair_counts)

        dominant_categories: Dict[str, int] = {}
        for idx in evidential_indices:
            for category, count in documents[idx].category_distribution.items():
                dominant_categories[category] = dominant_categories.get(category, 0) + count
        dominant_categories = dict(sorted(dominant_categories.items(), key=lambda kv: (-kv[1], kv[0])))

        most_error_prone: Optional[int] = None
        cleanest: Optional[int] = None
        if evidential_indices:
            prone_ratio = 1.1
            clean_ratio = -1.0
            for idx in evidential_indices:  # input order → earlier index wins ties
                ratio = documents[idx].correct_ratio
                if ratio < prone_ratio:
                    prone_ratio, most_error_prone = ratio, idx
                if ratio > clean_ratio:
                    clean_ratio, cleanest = ratio, idx

        recommendations: List[str] = []
        if corpus and evidenced == 0:
            recommendations.append(
                "No spelling evidence in any document — the texts may be empty or wordless; "
                "verify with analyze_spelling() on individual documents."
            )
        elif unevidenced > 0:
            recommendations.append(
                f"{unevidenced} document(s) carry no spelling evidence — review them "
                "individually with analyze_spelling()."
            )
        if (
            evidenced > 0
            and most_error_prone is not None
            and len(documents) > 1
            and documents[most_error_prone].correct_ratio < ERROR_PRONE_DOC_THRESHOLD
        ):
            recommendations.append(
                f"Document at index {most_error_prone} is the most error prone "
                f"(correct ratio {documents[most_error_prone].correct_ratio:.2f}) — "
                "more than half of its words carry a correction; run the spelling pass "
                "and keep its corrected_text before downstream modeling."
            )
        if evidenced > 0 and len(documents) > 1 and dominant_corrections:
            top_pair = dominant_corrections[0]
            top_count = pair_counts[top_pair]
            if top_count >= 2:
                word, replacement = top_pair.split("->", 1)
                recommendations.append(
                    f'"{word}" is corrected to "{replacement}" {top_count} time(s) across the '
                    "corpus — if the misspelling is systematic, fix it at the source "
                    "before re-ingesting."
                )
        if evidenced > 0 and len(documents) > 1 and error_rate <= CLEAN_CORPUS_THRESHOLD:
            recommendations.append(
                "The corpus is already clean (error rate "
                f"{error_rate:.4f}) — treat it as publication-ready; keep the per-document "
                "corrected_text for audit purposes."
            )

        return SpellingCorpusReport(
            texts_count=len(corpus),
            documents=documents,
            evidenced=evidenced,
            unevidenced=unevidenced,
            total_words=total_words,
            total_issues=total_issues,
            total_unique_rules=total_unique_rules,
            distinct_corrections=distinct_corrections,
            error_rate=error_rate,
            mean_correct_ratio=round(mean_correct_ratio, 4),
            correct_ratio_std=round(correct_ratio_std, 4),
            dominant_corrections=dominant_corrections,
            dominant_categories=dominant_categories,
            most_error_prone=most_error_prone,
            cleanest=cleanest,
            recommendations=recommendations,
        )


def analyze_corpus_spelling(texts: Iterable[str]) -> SpellingCorpusReport:
    """One-call corpus spelling — thin wrapper over :class:`SpellingCorpusAnalyzer`.

    Example
    -------
    >>> report = analyze_corpus_spelling(["الاعلام بالزبط مسئولية الجميع", "الاقتصاد يدفع التنمية"])
    >>> report.texts_count
    2
    >>> report.unevidenced
    0
    """
    return SpellingCorpusAnalyzer().analyze(texts)


__all__ = [
    "CLEAN_CORPUS_THRESHOLD",
    "ERROR_PRONE_DOC_THRESHOLD",
    "SPELLING_CORRECTION_LIMIT",
    "SpellingCorpusAnalyzer",
    "SpellingCorpusReport",
    "SpellingDoc",
    "analyze_corpus_spelling",
]
