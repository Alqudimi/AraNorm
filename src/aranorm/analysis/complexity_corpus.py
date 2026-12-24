"""Corpus-wide morphological complexity aggregation (since 1.61.0).

One engine that answers, in a single pass, the question every
content-desk triage, corpus curator and preprocessing pipeline asks
about an incoming collection: **how morphologically demanding is every
document, which complexity does the corpus lean towards, and which
documents carry no complexity evidence at all?**

The engine reuses the exact profiler the lexis toolkit has always
exposed — :class:`~aranorm.analysis.complexity_analyzer.ComplexityAnalyzer`
with its diacritic-insensitive average word length, the fused-form
share (words of at least six letters carrying several proclitics,
infixes and suffixes at once), the per-length distribution and the
``simple`` / ``moderate`` / ``complex`` label — with zero drift: the
per-document verdicts inside the report agree field-for-field with
``analyze_complexity(t)`` for every document.  On top of the
per-document evidence the engine adds the corpus aggregates the
toolkit never computed as one report: the corpus-wide per-label
totals in canonical label order, the mean word length over all
documents, the mean fused ratio over the documents with evidence,
the dominant complexity label with its document count (ties resolve
to the earlier canonical label), the most / least complex triage
entry points with the earlier-index tie rule, and the honest
evidenced / unevidenced split — a document with no content words
(empty, punctuation-only or Latin-only) is reported as *without
complexity evidence*, never a confident verdict.

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Documents keep input order and the same
corpus produces byte-identical JSON in every process.

Example
-------
>>> from aranorm.analysis.complexity_corpus import analyze_corpus_complexity
>>> report = analyze_corpus_complexity(["الكتاب جيد.", "مدرسة"])
>>> report.texts_count
2
>>> report.evidenced
2
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple

from aranorm.analysis.complexity_analyzer import (
    ComplexityAnalyzer,
    ComplexityResult,
)
from aranorm.exceptions import InvalidTextError

COMPLEXITY_LABELS: Tuple[str, ...] = ("simple", "moderate", "complex")


@dataclass
class ComplexityDoc:
    """Per-document complexity verdict inside a :class:`ComplexityCorpusReport`.

    Field-identical to :meth:`ComplexityResult.to_dict` (zero drift with
    :func:`analyze_complexity`) plus the document position.  The echoed
    text is deliberately not carried — the report is position-addressed,
    not text-addressed.
    """

    index: int  # position of the document in the input
    avg_word_length: float
    max_word_length: int
    fused_ratio: float
    length_distribution: Dict[int, int]
    word_count: int
    label: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "avg_word_length": round(self.avg_word_length, 4),
            "max_word_length": self.max_word_length,
            "fused_ratio": round(self.fused_ratio, 4),
            "length_distribution": {str(key): value for key, value in self.length_distribution.items()},
            "word_count": self.word_count,
            "label": self.label,
        }


@dataclass
class ComplexityCorpusReport:
    """Corpus-wide morphological complexity report (since 1.61.0).

    Attributes
    ----------
    texts_count:
        Number of documents in the input.
    documents:
        One :class:`ComplexityDoc` per input document, in input order
        (field-identical to ``analyze_complexity(t)``).
    label_counts:
        Corpus-wide per-label document totals in the canonical label
        order (``simple``, ``moderate``, ``complex``); the shape never
        depends on the input and the three entries always sum to
        ``evidenced``.  Documents without complexity evidence (no
        content words at all) are *not* bucketed here — the
        ``unevidenced`` count covers them.
    mean_avg_word_length:
        Corpus-wide mean average word length over **all** documents;
        documents without complexity evidence contribute 0.0.
    mean_fused_ratio:
        Mean ``fused_ratio`` over the documents with evidence.
    dominant_label:
        The label carried by the most documents (``None`` for an empty
        corpus or a corpus with no complexity evidence); ties resolve
        to the earlier canonical label.
    dominant_count:
        How many documents carry the dominant label.
    most_complex:
        Index of the document with the **highest** average word length
        among documents with complexity evidence (``None`` when no
        document carries evidence); ties resolve to the earlier index.
    least_complex:
        Index of the document with the **lowest** average word length
        among documents with complexity evidence (``None`` when no
        document carries evidence); ties resolve to the earlier index.
    evidenced:
        Documents with complexity evidence (at least one content word).
    unevidenced:
        Documents without complexity evidence — empty, punctuation-only
        or Latin-only (no Arabic content words), reported as *without
        complexity evidence*, never a confident verdict.
    recommendations:
        Deterministic, actionable next steps.
    """

    texts_count: int
    documents: List[ComplexityDoc] = field(default_factory=list)
    label_counts: Dict[str, int] = field(default_factory=dict)
    mean_avg_word_length: float = 0.0
    mean_fused_ratio: float = 0.0
    dominant_label: Optional[str] = None
    dominant_count: int = 0
    most_complex: Optional[int] = None
    least_complex: Optional[int] = None
    evidenced: int = 0
    unevidenced: int = 0
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "texts_count": self.texts_count,
            "documents": [d.to_dict() for d in self.documents],
            "label_counts": dict(self.label_counts),
            "mean_avg_word_length": self.mean_avg_word_length,
            "mean_fused_ratio": self.mean_fused_ratio,
            "dominant_label": self.dominant_label,
            "dominant_count": self.dominant_count,
            "most_complex": self.most_complex,
            "least_complex": self.least_complex,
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
            f'Complexity: {self.texts_count} text(s) — dominant label "{self.dominant_label}" '
            f"({self.dominant_count} doc(s)); mean word length {self.mean_avg_word_length:.2f}; "
            f"{self.evidenced} with complexity evidence + {self.unevidenced} without."
        )


class ComplexityCorpusAnalyzer:
    """Corpus-wide complexity over :class:`ComplexityAnalyzer` (since 1.61.0).

    Runs the exact default :class:`ComplexityAnalyzer` engine over
    every document (zero drift with :func:`analyze_complexity`), then
    aggregates the per-document verdicts into a corpus report: the
    corpus-wide per-label totals in canonical label order, the mean
    word length with the mean fused ratio, the dominant complexity
    label (ties resolve to the earlier canonical label), the most /
    least complex triage entry points with the earlier-index tie rule,
    and the honest evidenced / unevidenced split — a document with no
    content words is reported as *without complexity evidence*, never
    a confident verdict.  Fully deterministic: the same corpus produces
    byte-identical JSON in every process.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.
    """

    def analyze(self, texts: Iterable[str]) -> ComplexityCorpusReport:
        if isinstance(texts, str):
            raise InvalidTextError(
                "ComplexityCorpusAnalyzer.analyze() expects an iterable of str documents, got a single str"
            )
        corpus = list(texts)
        for i, text in enumerate(corpus):
            if not isinstance(text, str):
                raise InvalidTextError(f"document at index {i} is {type(text).__name__}, expected str")

        results: List[ComplexityResult] = ComplexityAnalyzer().analyze_batch(corpus)

        documents = [
            ComplexityDoc(
                index=i,
                avg_word_length=r.avg_word_length,
                max_word_length=r.max_word_length,
                fused_ratio=r.fused_ratio,
                length_distribution=dict(r.length_distribution),
                word_count=r.word_count,
                label=r.label,
            )
            for i, r in enumerate(results)
        ]

        label_counts: Dict[str, int] = {label: 0 for label in COMPLEXITY_LABELS}
        for doc in documents:
            if doc.word_count > 0 and doc.label in label_counts:  # evidence gate
                label_counts[doc.label] += 1

        avg_lengths = [doc.avg_word_length for doc in documents]
        mean_avg_word_length = sum(avg_lengths) / len(avg_lengths) if avg_lengths else 0.0

        evidential_indices = [d.index for d in documents if d.word_count > 0]
        evidenced = len(evidential_indices)
        unevidenced = len(documents) - evidenced

        if evidential_indices:
            mean_fused_ratio = sum(documents[i].fused_ratio for i in evidential_indices) / evidenced
        else:
            mean_fused_ratio = 0.0

        dominant_label: Optional[str] = None
        dominant_count = 0
        for label, count in label_counts.items():  # canonical label order
            if count > dominant_count:
                dominant_label, dominant_count = label, count

        most_complex: Optional[int] = None
        least_complex: Optional[int] = None
        if evidential_indices:
            best_length = -1.0
            worst_length = float("inf")
            for idx in evidential_indices:  # input order → earlier index wins ties
                length = documents[idx].avg_word_length
                if length > best_length:
                    best_length, most_complex = length, idx
                if length < worst_length:
                    worst_length, least_complex = length, idx

        recommendations: List[str] = []
        active_labels = [label for label, count in label_counts.items() if count > 0]
        if corpus and evidenced == 0:
            recommendations.append(
                "No complexity evidence in any document — the texts may be empty or wordless; "
                "verify with analyze_complexity() on individual documents."
            )
        elif unevidenced > 0:
            recommendations.append(
                f"{unevidenced} document(s) carry no complexity evidence — review them "
                "individually with analyze_complexity()."
            )
        if evidenced > 0 and len(documents) > 1 and len(active_labels) == 1:
            recommendations.append(
                f'The corpus reads uniformly "{active_labels[0]}" morphologically — route it as '
                "a uniform collection or inspect the wording with search()."
            )
        if evidenced > 0 and len(documents) > 1 and len(active_labels) > 1:
            recommendations.append(
                "Mixed-complexity corpus — route documents by their label_counts, "
                "group similar documents with cluster(), or rank sentences with search()."
            )
        if dominant_label == "complex" and evidenced > 0 and len(documents) > 1:
            recommendations.append(
                "The corpus leans complex — simplify the densest documents first "
                f"(start at index {most_complex}) or condense them with summarize()."
            )
        if dominant_label == "simple" and evidenced > 0 and len(documents) > 1:
            recommendations.append(
                "The corpus leans simple — light morphological load, ready for broad audiences; "
                f"keep an eye on the densest document (index {most_complex})."
            )

        return ComplexityCorpusReport(
            texts_count=len(corpus),
            documents=documents,
            label_counts=label_counts,
            mean_avg_word_length=round(mean_avg_word_length, 4),
            mean_fused_ratio=round(mean_fused_ratio, 4),
            dominant_label=dominant_label,
            dominant_count=dominant_count,
            most_complex=most_complex,
            least_complex=least_complex,
            evidenced=evidenced,
            unevidenced=unevidenced,
            recommendations=recommendations,
        )


def analyze_corpus_complexity(texts: Iterable[str]) -> ComplexityCorpusReport:
    """One-call corpus complexity — thin wrapper over :class:`ComplexityCorpusAnalyzer`.

    Example
    -------
    >>> report = analyze_corpus_complexity(["الكتاب جيد.", "مدرسة"])
    >>> report.texts_count
    2
    >>> report.unevidenced
    0
    """
    return ComplexityCorpusAnalyzer().analyze(texts)


__all__ = [
    "COMPLEXITY_LABELS",
    "ComplexityCorpusAnalyzer",
    "ComplexityCorpusReport",
    "ComplexityDoc",
    "analyze_corpus_complexity",
]
