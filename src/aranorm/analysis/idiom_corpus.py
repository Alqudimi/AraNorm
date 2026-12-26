"""Corpus-wide idiom / fixed-expression aggregation (since 1.67.0).

One engine that answers, in a single pass, the question every editorial
desk, register-audit pipeline and pre-publication gate asks about an
incoming Arabic collection: **which documents lean on idioms and fixed
expressions, which canonical forms and categories the corpus leans on,
and which documents read boilerplate in their fixed phrasing?**

The engine reuses the exact rule-based idiom detector the library has
always exposed — :class:`~aranorm.analysis.idiom_analyzer.IdiomAnalyzer`
with its curated fixed-expression dictionary and its variant-tolerant
matching — with zero drift: the per-document verdicts inside the report
agree field-for-field with ``idioms(t)`` / ``analyze_idioms(t)`` for
every document (the report is position-addressed, not text-addressed:
the engine's echoed ``original_text`` stays out, while the offset spans
stay source-true — ``text[span.start:span.end] == span.text``).  On top
of the per-document evidence the engine adds the corpus aggregates the
single-text surface never computed as one report: the corpus-wide
``total_idioms``, the mean ``idiom_count`` with its population spread
over the documents with evidence, the dominant idioms ranked by
corpus-wide occurrence over their canonical dictionary form, the
aggregated ``category_distribution`` ranked count-descending with
lexicographic ties, the most-idiomatic / plainest triage entry points
with the earlier-index tie rule, and the honest evidenced / unevidenced
split — the gate is engine-native: the detector short-circuits blank
documents (empty or whitespace-only), so they are covered by
``unevidenced``, while every non-blank document IS measured — an
``idiom_count`` of zero is a real zero reading (no fixed expressions
found), never a default.

Idioms are *not* spelling errors even when their words would
individually look like mistakes — the detector's coverage helper
(:meth:`IdiomAnalyzer.is_idiom_covered`) is what spell-checking
pipelines use to suppress those false positives, so a corpus with heavy
idiom coverage and a :func:`corpus_spelling` pass should be read
together: the idiom spans here name exactly which offsets the spelling
pass must skip.

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Documents keep input order and the same
corpus produces byte-identical JSON in every process.

Example
-------
>>> from aranorm.analysis.idiom_corpus import analyze_corpus_idioms
>>> report = analyze_corpus_idioms(
...     ["إن شاء الله سافر غداً على أي حال", "العلم نور والعمل ثمرة النجاح"]
... )
>>> report.texts_count
2
>>> report.evidenced
2
>>> report.total_idioms
2
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple

from aranorm.analysis.idiom_analyzer import IdiomAnalysisResult, IdiomAnalyzer, IdiomSpan
from aranorm.exceptions import InvalidTextError

#: The dominant-idioms cap (occurrence-ranked).
IDIOM_REPORT_LIMIT = 10

#: The per-document "pattern-heavy" routing gate — a document carrying
#: 3+ fixed expressions reads formula-heavy and routes to a register
#: review.
HEAVY_IDIOM_DOC_THRESHOLD = 3

#: The boilerplate routing gate — the same canonical form carried 2+
#: times corpus-wide routes to an editorial-policy decision.
BOILERPLATE_IDIOM_THRESHOLD = 2


@dataclass
class IdiomDoc:
    """Per-document idiom verdict inside a :class:`IdiomCorpusReport`.

    Carries every :meth:`IdiomAnalysisResult` measurement field except
    the echoed ``original_text`` (the report is position-addressed, not
    text-addressed — same doctrine as
    :class:`~aranorm.analysis.loanword_corpus.LoanwordDoc`), so the
    carried fields agree field-for-field with ``idioms(t)`` for every
    document it measures.  The offset spans stay source-true:
    ``text[span.start:span.end] == span.text`` holds for every carried
    span.
    """

    index: int  # position of the document in the input
    idiom_spans: List[IdiomSpan]
    idiom_count: int
    unique_idioms: List[str]
    categories: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "idiom_spans": [span.to_dict() for span in self.idiom_spans],
            "idiom_count": self.idiom_count,
            "unique_idioms": list(self.unique_idioms),
            "categories": list(self.categories),
        }

    def headline(self) -> str:
        """A one-token headline for CLI listings: the first matched
        canonical idiom, else ``"-"``.  Deterministic."""
        if self.idiom_spans:
            return self.idiom_spans[0].canonical
        return "-"


@dataclass
class IdiomCorpusReport:
    """Corpus-wide idiom / fixed-expression report (since 1.67.0).

    Attributes
    ----------
    texts_count:
        Number of documents in the input.
    documents:
        One :class:`IdiomDoc` per input document, in input order
        (zero drift with ``idioms(t)`` for every carried field).
    evidenced:
        Non-blank documents — the detector measures every one of them;
        an ``idiom_count`` of zero is a real zero reading.
    unevidenced:
        Documents without idiom evidence — empty or whitespace-only,
        reported as *without idiom evidence*, never a measurement.
    total_idioms:
        Sum of ``idiom_count`` over the documents with evidence.
    mean_idiom_count:
        Mean ``idiom_count`` over the documents **with evidence**; the
        unevidenced are excluded.  An all-unevidenced corpus yields
        ``0.0``.
    idiom_count_std:
        Population standard deviation of the per-document idiom counts
        over the documents with evidence.
    dominant_idioms:
        The distinct idioms aggregated across the documents with
        evidence by their canonical dictionary form, ranked by
        corpus-wide occurrence count; ties resolve to the
        lexicographically earlier canonical form; capped at
        :data:`IDIOM_REPORT_LIMIT` entries.  Empty when no document
        carries a fixed expression.
    category_distribution:
        The aggregated category counts over the documents with
        evidence, ranked count-descending with lexicographic ties.
        Empty when no document carries a fixed expression.
    docs_with_idioms:
        Documents with evidence that carry at least one fixed
        expression.
    most_idiomatic:
        Index of the evidenced document with the **highest**
        ``idiom_count`` — the one a register review pays off on first
        (``None`` when no document carries evidence); ties resolve to
        the earlier index.
    plainest:
        Index of the evidenced document with the **lowest**
        ``idiom_count`` (``None`` when no document carries evidence);
        ties resolve to the earlier index.
    recommendations:
        Deterministic, actionable next steps.
    """

    texts_count: int
    documents: List[IdiomDoc] = field(default_factory=list)
    evidenced: int = 0
    unevidenced: int = 0
    total_idioms: int = 0
    mean_idiom_count: float = 0.0
    idiom_count_std: float = 0.0
    dominant_idioms: List[str] = field(default_factory=list)
    category_distribution: Dict[str, int] = field(default_factory=dict)
    docs_with_idioms: int = 0
    most_idiomatic: Optional[int] = None
    plainest: Optional[int] = None
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "texts_count": self.texts_count,
            "documents": [d.to_dict() for d in self.documents],
            "evidenced": self.evidenced,
            "unevidenced": self.unevidenced,
            "total_idioms": self.total_idioms,
            "mean_idiom_count": self.mean_idiom_count,
            "idiom_count_std": self.idiom_count_std,
            "dominant_idioms": list(self.dominant_idioms),
            "category_distribution": dict(self.category_distribution),
            "docs_with_idioms": self.docs_with_idioms,
            "most_idiomatic": self.most_idiomatic,
            "plainest": self.plainest,
            "recommendations": list(self.recommendations),
        }

    def to_json(self, *, indent: Optional[int] = 2) -> str:
        import json

        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    def summary(self) -> str:
        if self.texts_count == 0:
            return "Empty corpus."
        if self.evidenced == 0:
            return f"Idioms: {self.texts_count} text(s) — 0 with idiom " f"evidence + {self.unevidenced} without."
        return (
            f"Idioms: {self.texts_count} text(s) — {self.evidenced} with "
            f"idiom evidence + {self.unevidenced} without; {self.total_idioms} "
            f"fixed expression(s) over {self.docs_with_idioms} document(s); "
            f"most idiomatic at index {self.most_idiomatic}."
        )


class IdiomCorpusAnalyzer:
    """Corpus-wide idiom detection over :class:`IdiomAnalyzer` (since 1.67.0).

    Runs the exact default idiom detector over every document (zero
    drift with :func:`idioms`), then aggregates the per-document
    verdicts into a corpus report: the corpus-wide ``total_idioms``,
    the mean ``idiom_count`` with its population spread over the
    documents with evidence, the dominant idioms by corpus-wide
    occurrence over their canonical dictionary form, the aggregated
    ``category_distribution``, the most-idiomatic / plainest triage
    entry points with the earlier-index tie rule, and the honest
    evidenced / unevidenced split — a blank document is reported as
    *without idiom evidence*, never a measurement.  Fully
    deterministic: the same corpus produces byte-identical JSON in
    every process.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.
    """

    def analyze(self, texts: Iterable[str]) -> IdiomCorpusReport:
        if isinstance(texts, str):
            raise InvalidTextError(
                "IdiomCorpusAnalyzer.analyze() expects an iterable of str documents, got a single str"
            )
        corpus = list(texts)
        for i, text in enumerate(corpus):
            if not isinstance(text, str):
                raise InvalidTextError(f"document at index {i} is {type(text).__name__}, expected str")

        engine = IdiomAnalyzer()
        results: List[IdiomAnalysisResult] = [engine.analyze(text) for text in corpus]

        documents = [
            IdiomDoc(
                index=i,
                idiom_spans=list(r.idioms),
                idiom_count=r.idiom_count,
                unique_idioms=list(r.unique_idioms),
                categories=list(r.by_category.keys()),
            )
            for i, r in enumerate(results)
        ]

        # Evidence gate: the detector short-circuits blank documents —
        # empty or whitespace-only.  Every non-blank document IS
        # measured: an idiom_count of zero is a real zero reading (no
        # fixed expressions found), never a default.
        evidential_indices = [i for i, text in enumerate(corpus) if text.strip()]
        evidenced = len(evidential_indices)
        unevidenced = len(documents) - evidenced

        total_idioms = sum(documents[idx].idiom_count for idx in evidential_indices)
        docs_with_idioms = sum(1 for idx in evidential_indices if documents[idx].idiom_count > 0)

        idiom_counts_values = [documents[idx].idiom_count for idx in evidential_indices]

        def _mean_and_std(values: List[int]) -> Tuple[float, float]:
            if not values:
                return 0.0, 0.0
            mean = sum(values) / len(values)
            variance = (sum((v - mean) ** 2 for v in values) / len(values)) if len(values) > 1 else 0.0
            return mean, variance**0.5

        mean_idiom_count, idiom_count_std = _mean_and_std(idiom_counts_values)

        # Distinct idioms aggregated by corpus-wide occurrence over the
        # canonical dictionary form; categories aggregated count-first
        # with lexicographic ties for cross-process determinism.
        canonical_counts: Dict[str, int] = {}
        for idx in evidential_indices:
            for span in documents[idx].idiom_spans:
                canonical_counts[span.canonical] = canonical_counts.get(span.canonical, 0) + 1
        dominant_idioms = [
            form for form, _ in sorted(canonical_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:IDIOM_REPORT_LIMIT]
        ]

        category_counts: Dict[str, int] = {}
        for idx in evidential_indices:
            for span in documents[idx].idiom_spans:
                category_counts[span.category] = category_counts.get(span.category, 0) + 1
        category_distribution = {
            category: count for category, count in sorted(category_counts.items(), key=lambda kv: (-kv[1], kv[0]))
        }

        most_idiomatic: Optional[int] = None
        plainest: Optional[int] = None
        if evidential_indices:
            count_max = -1
            count_min = 2**31  # beyond any real idiom count
            for idx in evidential_indices:  # input order → earlier index wins ties
                count = documents[idx].idiom_count
                if count > count_max:
                    count_max, most_idiomatic = count, idx
                if count < count_min:
                    count_min, plainest = count, idx

        recommendations: List[str] = []
        if corpus and evidenced == 0:
            recommendations.append(
                "No idiom evidence in any document — the texts may be empty or whitespace-only; "
                "verify with idioms() on individual documents."
            )
        elif unevidenced > 0:
            recommendations.append(
                f"{unevidenced} document(s) carry no idiom evidence — review them " "individually with idioms()."
            )
        if (
            evidenced > 0
            and most_idiomatic is not None
            and len(documents) > 1
            and documents[most_idiomatic].idiom_count >= HEAVY_IDIOM_DOC_THRESHOLD
        ):
            doc = documents[most_idiomatic]
            recommendations.append(
                f"Document at index {most_idiomatic} is the most idiomatic ({doc.idiom_count} fixed "
                "expression(s)) — review its register first: idioms often signal informal or "
                "dialectal flavor; its spans are the audit trail."
            )
        if evidenced > 0 and len(documents) > 1 and dominant_idioms:
            top_form = dominant_idioms[0]
            top_count = canonical_counts[top_form]
            if top_count >= BOILERPLATE_IDIOM_THRESHOLD:
                recommendations.append(
                    f'"{top_form}" appears {top_count} time(s) across the corpus — if the fixed '
                    "expression is boilerplate, decide an editorial policy (keep for tone, or "
                    "normalize at the source) before re-ingesting."
                )
        if evidenced > 0 and len(documents) > 1 and total_idioms == 0:
            recommendations.append(
                "The corpus carries no fixed expressions — a formal register confirmed; keep "
                "idioms() in the pipeline for future intakes."
            )
        if evidenced > 0 and len(documents) > 1 and category_distribution:
            top_category, top_count = next(iter(category_distribution.items()))
            recommendations.append(
                f"The corpus leans on {top_category} expressions ({top_count} occurrence(s)) — "
                "route the register audit there first."
            )

        return IdiomCorpusReport(
            texts_count=len(corpus),
            documents=documents,
            evidenced=evidenced,
            unevidenced=unevidenced,
            total_idioms=total_idioms,
            mean_idiom_count=round(mean_idiom_count, 4),
            idiom_count_std=round(idiom_count_std, 4),
            dominant_idioms=dominant_idioms,
            category_distribution=category_distribution,
            docs_with_idioms=docs_with_idioms,
            most_idiomatic=most_idiomatic,
            plainest=plainest,
            recommendations=recommendations,
        )


def analyze_corpus_idioms(texts: Iterable[str]) -> IdiomCorpusReport:
    """One-call corpus idioms — thin wrapper over :class:`IdiomCorpusAnalyzer`.

    Example
    -------
    >>> report = analyze_corpus_idioms(
    ...     ["إن شاء الله سافر غداً على أي حال", "العلم نور والعمل ثمرة النجاح"]
    ... )
    >>> report.texts_count
    2
    >>> report.unevidenced
    0
    """
    return IdiomCorpusAnalyzer().analyze(texts)


__all__ = [
    "BOILERPLATE_IDIOM_THRESHOLD",
    "HEAVY_IDIOM_DOC_THRESHOLD",
    "IDIOM_REPORT_LIMIT",
    "IdiomCorpusAnalyzer",
    "IdiomCorpusReport",
    "IdiomDoc",
    "analyze_corpus_idioms",
]
