"""Corpus-wide rhetorical-figure aggregation (since 1.68.0).

One engine that answers, in a single pass, the question every
literary desk, style-audit pipeline and content-grading gate asks
about an incoming Arabic collection: **which documents lean on
rhetorical figures (simile, antithesis, synonymy, refrain), how much
figurative texture the corpus carries overall, and which documents
read plain and literal?**

The engine reuses the exact rule-based figurative-language detector
the library has always exposed —
:class:`~aranorm.analysis.figurate_analyzer.FigurateAnalyzer` with its
simile / tibaq / taraduf / takrir detection — with zero drift: the
per-document verdicts inside the report agree field-for-field with
``figurate(t)`` / ``analyze_figurative(t)`` for every document it
measures (the report is position-addressed, not text-addressed: the
engine's ``traces`` echo stays out — it repeats the detector's own
weight configuration — while the offset-true ``occurrences`` stay
source-true: ``text[occ.start:occ.end]`` lies inside the figure's
word span).

On top of the per-document evidence the engine adds the corpus
aggregates the single-text surface never computed as one report: the
corpus-wide ``total_figures`` over ``docs_with_figures``, the mean
``figure_index`` with its population spread over the documents with
evidence, the aggregated ``figure_distribution`` (tashbih / tibaq /
taraduf / takrir) ranked count-descending with lexicographic ties, the
aggregated ``label_distribution`` in the canonical richness order
(plain / moderate / rich), the most-figurative / most-literal triage
entry points with the earlier-index tie rule, and the honest evidenced
/ unevidenced split — the gate is engine-native: the detector returns
its zero default for blank documents (empty or whitespace-only), so
they are covered by ``unevidenced``, while every non-blank document IS
measured — a zero ``figure_index`` is a real zero reading (a plain,
literal document), never a default.

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Documents keep input order and the same
corpus produces byte-identical JSON in every process.

Example
-------
>>> from aranorm.analysis.figurative_corpus import analyze_corpus_figurative
>>> report = analyze_corpus_figurative(
...     ["كالسهم ينطلق الصبر عناد البعوض والعلم نور والجهل ظلام", "العلم نور والعمل ثمرة النجاح."]
... )
>>> report.texts_count
2
>>> report.evidenced
2
>>> report.total_figures
2
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple

from aranorm.analysis.figurate_analyzer import FigurateAnalyzer, FigureOccurrence, FigurativeResult
from aranorm.exceptions import InvalidTextError

#: The canonical richness order for the aggregated label distribution.
FIGURE_LABEL_ORDER = ("plain", "moderate", "rich")

#: The per-document "figure-heavy" routing gate — a document carrying
#: 3+ rhetorical figures reads style-heavy and routes to a style
#: review.
HEAVY_FIGURE_DOC_THRESHOLD = 3


@dataclass
class FigurativeDoc:
    """Per-document figurative verdict inside a :class:`FigurativeCorpusReport`.

    Carries every :class:`~aranorm.analysis.figurate_analyzer.FigurativeResult`
    measurement field except the echoed ``traces`` configuration (the
    report is position-addressed, not text-addressed — the weights are
    the detector's own configuration, always visible in the
    single-text surface), so the carried fields agree field-for-field
    with ``figurate(t)`` for every document it measures.  The
    occurrences stay source-true: ``text[occ.start:occ.end]`` lies
    inside the figure's word span.
    """

    index: int  # position of the document in the input
    figure_index: float
    label: str
    figures: List[str]
    occurrences: List[FigureOccurrence]
    simile_count: int
    tibaq_count: int
    taraduf_count: int
    takrir_count: int
    takrir_words: List[str]
    word_count: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "figure_index": round(self.figure_index, 4),
            "label": self.label,
            "figures": list(self.figures),
            "occurrences": [occurrence.to_dict() for occurrence in self.occurrences],
            "simile_count": self.simile_count,
            "tibaq_count": self.tibaq_count,
            "taraduf_count": self.taraduf_count,
            "takrir_count": self.takrir_count,
            "takrir_words": list(self.takrir_words),
            "word_count": self.word_count,
        }

    def figure_count(self) -> int:
        """Total detected figures in the document — the sum of the
        four per-figure counts, equal to ``len(occurrences)``."""
        return self.simile_count + self.tibaq_count + self.taraduf_count + self.takrir_count

    def headline(self) -> str:
        """A one-token headline for CLI listings: the first detected
        figure type, else ``"-"``.  Deterministic."""
        if self.figures:
            return self.figures[0]
        return "-"


@dataclass
class FigurativeCorpusReport:
    """Corpus-wide rhetorical-figure report (since 1.68.0).

    Attributes
    ----------
    texts_count:
        Number of documents in the input.
    documents:
        One :class:`FigurativeDoc` per input document, in input order
        (zero drift with ``figurate(t)`` for every carried field).
    evidenced:
        Non-blank documents — the detector measures every one of them;
        a zero ``figure_index`` is a real zero reading.
    unevidenced:
        Documents without figurative evidence — empty or
        whitespace-only, reported as *without figurative evidence*,
        never a measurement.
    total_figures:
        Sum of the per-document figure counts (simile + tibaq +
        taraduf + takrir) over the documents with evidence.
    docs_with_figures:
        Documents with evidence that carry at least one rhetorical
        figure.
    mean_figure_index:
        Mean ``figure_index`` over the documents **with evidence**;
        the unevidenced are excluded.  An all-unevidenced corpus
        yields ``0.0``.
    figure_index_std:
        Population standard deviation of the per-document figure
        indices over the documents with evidence.
    figure_distribution:
        The aggregated per-figure-type counts (``tashbih`` /
        ``tibaq`` / ``taraduf`` / ``takrir``) over the documents with
        evidence, ranked count-descending with lexicographic ties.
        Empty when no document carries a figure.
    label_distribution:
        The aggregated ``plain`` / ``moderate`` / ``rich`` label
        counts over the documents with evidence, in the canonical
        richness order.  Empty when the corpus carries no evidence.
    most_figurative:
        Index of the evidenced document with the **highest**
        ``figure_index`` — the one a style review pays off on first
        (``None`` when no document carries evidence); ties resolve to
        the earlier index.
    most_literal:
        Index of the evidenced document with the **lowest**
        ``figure_index`` (``None`` when no document carries evidence);
        ties resolve to the earlier index.
    recommendations:
        Deterministic, actionable next steps.
    """

    texts_count: int
    documents: List[FigurativeDoc] = field(default_factory=list)
    evidenced: int = 0
    unevidenced: int = 0
    total_figures: int = 0
    docs_with_figures: int = 0
    mean_figure_index: float = 0.0
    figure_index_std: float = 0.0
    figure_distribution: Dict[str, int] = field(default_factory=dict)
    label_distribution: Dict[str, int] = field(default_factory=dict)
    most_figurative: Optional[int] = None
    most_literal: Optional[int] = None
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "texts_count": self.texts_count,
            "documents": [d.to_dict() for d in self.documents],
            "evidenced": self.evidenced,
            "unevidenced": self.unevidenced,
            "total_figures": self.total_figures,
            "docs_with_figures": self.docs_with_figures,
            "mean_figure_index": self.mean_figure_index,
            "figure_index_std": self.figure_index_std,
            "figure_distribution": dict(self.figure_distribution),
            "label_distribution": dict(self.label_distribution),
            "most_figurative": self.most_figurative,
            "most_literal": self.most_literal,
            "recommendations": list(self.recommendations),
        }

    def to_json(self, *, indent: Optional[int] = 2) -> str:
        import json

        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    def summary(self) -> str:
        if self.texts_count == 0:
            return "Empty corpus."
        if self.evidenced == 0:
            return f"Figurative: {self.texts_count} text(s) — 0 with figure " f"evidence + {self.unevidenced} without."
        return (
            f"Figurative: {self.texts_count} text(s) — {self.evidenced} with "
            f"figure evidence + {self.unevidenced} without; {self.total_figures} "
            f"figure(s) over {self.docs_with_figures} document(s); "
            f"mean figure index {self.mean_figure_index:.4f}; most figurative at index {self.most_figurative}."
        )


class FigurativeCorpusAnalyzer:
    """Corpus-wide rhetorical-figure detection over :class:`FigurateAnalyzer` (since 1.68.0).

    Runs the exact default figurative-language detector over every
    document (zero drift with :func:`figurate`), then aggregates the
    per-document verdicts into a corpus report: the corpus-wide
    ``total_figures`` over ``docs_with_figures``, the mean
    ``figure_index`` with its population spread over the documents
    with evidence, the aggregated ``figure_distribution`` and
    ``label_distribution``, the most-figurative / most-literal triage
    entry points with the earlier-index tie rule, and the honest
    evidenced / unevidenced split — a blank document is reported as
    *without figurative evidence*, never a measurement.  Fully
    deterministic: the same corpus produces byte-identical JSON in
    every process.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.
    """

    def analyze(self, texts: Iterable[str]) -> FigurativeCorpusReport:
        if isinstance(texts, str):
            raise InvalidTextError(
                "FigurativeCorpusAnalyzer.analyze() expects an iterable of str documents, got a single str"
            )
        corpus = list(texts)
        for i, text in enumerate(corpus):
            if not isinstance(text, str):
                raise InvalidTextError(f"document at index {i} is {type(text).__name__}, expected str")

        engine = FigurateAnalyzer()
        results: List[FigurativeResult] = [engine.analyze(text) for text in corpus]

        documents = [
            FigurativeDoc(
                index=i,
                figure_index=r.figure_index,
                label=r.label,
                figures=list(r.figures),
                occurrences=list(r.occurrences),
                simile_count=r.simile_count,
                tibaq_count=r.tibaq_count,
                taraduf_count=r.taraduf_count,
                takrir_count=r.takrir_count,
                takrir_words=list(r.takrir_words),
                word_count=r.word_count,
            )
            for i, r in enumerate(results)
        ]

        # Evidence gate: the detector returns its zero default for blank
        # documents — empty or whitespace-only.  Every non-blank
        # document IS measured: a zero figure_index is a real zero
        # reading (a plain, literal document), never a default.
        evidential_indices = [i for i, text in enumerate(corpus) if text.strip()]
        evidenced = len(evidential_indices)
        unevidenced = len(documents) - evidenced

        total_figures = sum(documents[idx].figure_count() for idx in evidential_indices)
        docs_with_figures = sum(1 for idx in evidential_indices if documents[idx].figure_count() > 0)

        index_values = [documents[idx].figure_index for idx in evidential_indices]

        def _mean_and_std(values: List[float]) -> Tuple[float, float]:
            if not values:
                return 0.0, 0.0
            mean = sum(values) / len(values)
            variance = (sum((v - mean) ** 2 for v in values) / len(values)) if len(values) > 1 else 0.0
            return mean, variance**0.5

        mean_figure_index, figure_index_std = _mean_and_std(index_values)

        # Figure types aggregated count-first with lexicographic ties
        # for cross-process determinism.
        figure_counts: Dict[str, int] = {}
        for idx in evidential_indices:
            doc = documents[idx]
            for figure, count in (
                ("simile", doc.simile_count),
                ("tibaq", doc.tibaq_count),
                ("taraduf", doc.taraduf_count),
                ("takrir", doc.takrir_count),
            ):
                if count > 0:
                    figure_counts[figure] = figure_counts.get(figure, 0) + count
        figure_distribution = {
            figure: count for figure, count in sorted(figure_counts.items(), key=lambda kv: (-kv[1], kv[0]))
        }

        label_counts: Dict[str, int] = {}
        for idx in evidential_indices:
            label = documents[idx].label
            label_counts[label] = label_counts.get(label, 0) + 1
        label_distribution = {label: label_counts[label] for label in FIGURE_LABEL_ORDER if label in label_counts}

        most_figurative: Optional[int] = None
        most_literal: Optional[int] = None
        if evidential_indices:
            index_max = -1.0
            index_min = 2.0  # the index never exceeds 1.0
            for idx in evidential_indices:  # input order → earlier index wins ties
                value = documents[idx].figure_index
                if value > index_max:
                    index_max, most_figurative = value, idx
                if value < index_min:
                    index_min, most_literal = value, idx

        recommendations: List[str] = []
        if corpus and evidenced == 0:
            recommendations.append(
                "No figurative evidence in any document — the texts may be empty or whitespace-only; "
                "verify with figurate() on individual documents."
            )
        elif unevidenced > 0:
            recommendations.append(
                f"{unevidenced} document(s) carry no figurative evidence — review them " "individually with figurate()."
            )
        if (
            evidenced > 0
            and most_figurative is not None
            and len(documents) > 1
            and documents[most_figurative].figure_count() >= HEAVY_FIGURE_DOC_THRESHOLD
        ):
            doc = documents[most_figurative]
            recommendations.append(
                f"Document at index {most_figurative} is the most figurative ({doc.figure_count()} "
                "figure(s)) — review its style first: dense figurative language signals literary "
                "or elevated register; its occurrences carry the offsets."
            )
        if evidenced > 0 and len(documents) > 1 and figure_distribution:
            top_figure, top_count = next(iter(figure_distribution.items()))
            recommendations.append(
                f"The corpus leans on {top_figure} ({top_count} occurrence(s)) — " "route the style audit there first."
            )
        if evidenced > 0 and len(documents) > 1 and total_figures == 0:
            recommendations.append(
                "The corpus carries no rhetorical figures — a plain, literal register confirmed; "
                "keep figurate() in the pipeline for future intakes."
            )
        if evidenced > 0 and len(documents) > 1 and label_distribution.get("rich", 0) > 0:
            recommendations.append(
                f"{label_distribution['rich']} document(s) read rich in figures — start the "
                f"literary-breadth review at index {most_figurative}."
            )

        return FigurativeCorpusReport(
            texts_count=len(corpus),
            documents=documents,
            evidenced=evidenced,
            unevidenced=unevidenced,
            total_figures=total_figures,
            docs_with_figures=docs_with_figures,
            mean_figure_index=round(mean_figure_index, 4),
            figure_index_std=round(figure_index_std, 4),
            figure_distribution=figure_distribution,
            label_distribution=label_distribution,
            most_figurative=most_figurative,
            most_literal=most_literal,
            recommendations=recommendations,
        )


def analyze_corpus_figurative(texts: Iterable[str]) -> FigurativeCorpusReport:
    """One-call corpus figurative language — thin wrapper over :class:`FigurativeCorpusAnalyzer`.

    Example
    -------
    >>> report = analyze_corpus_figurative(
    ...     ["كالسهم ينطلق الصبر عناد البعوض والعلم نور والجهل ظلام", "العلم نور والعمل ثمرة النجاح."]
    ... )
    >>> report.texts_count
    2
    >>> report.unevidenced
    0
    """
    return FigurativeCorpusAnalyzer().analyze(texts)


__all__ = [
    "FIGURE_LABEL_ORDER",
    "HEAVY_FIGURE_DOC_THRESHOLD",
    "FigurativeCorpusAnalyzer",
    "FigurativeCorpusReport",
    "FigurativeDoc",
    "analyze_corpus_figurative",
]
