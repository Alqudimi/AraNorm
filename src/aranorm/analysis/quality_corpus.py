"""Corpus-wide quality aggregation (since 1.62.0).

One engine that answers, in a single pass, the question every
content-desk triage, corpus curator and preprocessing pipeline asks
about an incoming collection: **how clean is every document, which
quality band does the corpus lean towards, and which documents carry
no quality evidence at all?**

The engine reuses the exact scorer the assessment toolkit has always
exposed — :class:`~aranorm.analysis.quality_score.QualityScoreAnalyzer`
with its eight weighted components (spelling, consistency,
lexical_balance, readability, diacritics, rhetorical_richness,
structural_balance, rhetorical_depth), the aggregated issues and
suggestions and the ``excellent`` / ``good`` / ``fair`` / ``poor``
band label — with zero drift: the per-document verdicts inside the
report agree field-for-field with ``quality(t)`` for every document.
On top of the per-document evidence the engine adds the corpus
aggregates the toolkit never computed as one report: the corpus-wide
per-band totals in canonical band order, the mean score over all
documents with its population spread, the per-component corpus means
over the documents with evidence with the weakest / strongest
component named, the dominant band with its document count (ties
resolve to the earlier canonical band), the best / worst quality
triage entry points with the earlier-index tie rule, and the honest
evidenced / unevidenced split — a document without a single Arabic
letter (empty, whitespace-only, punctuation-only, digit-only or
Latin-only) is reported as *without quality evidence*, never a
confident verdict: the scorer's composite for such texts is its
zero-content default, not a measurement.

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Documents keep input order and the same
corpus produces byte-identical JSON in every process.

Example
-------
>>> from aranorm.analysis.quality_corpus import analyze_corpus_quality
>>> report = analyze_corpus_quality(["الكتاب جيد.", "مدرسة"])
>>> report.texts_count
2
>>> report.evidenced
2
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple

from aranorm.analysis.quality_score import QualityScoreAnalyzer, TextQualityScore
from aranorm.exceptions import InvalidTextError
from aranorm.utils.constants import ARABIC_LETTERS

QUALITY_LABELS: Tuple[str, ...] = ("excellent", "good", "fair", "poor")

QUALITY_COMPONENTS: Tuple[str, ...] = (
    "spelling",
    "consistency",
    "lexical_balance",
    "readability",
    "diacritics",
    "rhetorical_richness",
    "structural_balance",
    "rhetorical_depth",
)


@dataclass
class QualityDoc:
    """Per-document quality verdict inside a :class:`QualityCorpusReport`.

    Field-identical to :meth:`TextQualityScore.to_dict` (zero drift with
    :func:`quality`) plus the document position.  The echoed text is
    deliberately not carried — the report is position-addressed, not
    text-addressed.
    """

    index: int  # position of the document in the input
    score: float
    label: str
    components: List[Dict[str, Any]]
    issues: List[str]
    suggestions: List[str]
    analyzed_text_length: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "score": self.score,
            "label": self.label,
            "components": [dict(component) for component in self.components],
            "issues": list(self.issues),
            "suggestions": list(self.suggestions),
            "analyzed_text_length": self.analyzed_text_length,
        }


@dataclass
class QualityCorpusReport:
    """Corpus-wide quality report (since 1.62.0).

    Attributes
    ----------
    texts_count:
        Number of documents in the input.
    documents:
        One :class:`QualityDoc` per input document, in input order
        (field-identical to ``quality(t)``).
    label_counts:
        Corpus-wide per-band document totals in the canonical band
        order (``excellent``, ``good``, ``fair``, ``poor``); the shape
        never depends on the input and the four entries always sum to
        ``evidenced``.  Documents without quality evidence (no Arabic
        letter at all) are *not* bucketed here — the ``unevidenced``
        count covers them.
    mean_score:
        Corpus-wide mean composite score over **all** documents;
        documents without quality evidence contribute 0.0.
    score_std:
        Population standard deviation of the scores over all documents.
    mean_component_scores:
        Per-component corpus mean over the documents with evidence, in
        the canonical component order (``spelling``,
        ``consistency``, ``lexical_balance``, ``readability``,
        ``diacritics``, ``rhetorical_richness``,
        ``structural_balance``, ``rhetorical_depth``); the shape never
        depends on the input and an all-unevidenced corpus yields the
        canonical all-zero skeleton.
    weakest_component:
        The component with the **lowest** corpus mean among documents
        with evidence (``None`` when no document carries evidence);
        ties resolve to the earlier canonical component order.  This is
        the corpus' dominant quality weakness — the one pass that pays
        off first.
    strongest_component:
        The component with the **highest** corpus mean among documents
        with evidence (``None`` when no document carries evidence);
        ties resolve to the earlier canonical component order.
    dominant_label:
        The band carried by the most documents (``None`` for an empty
        corpus or a corpus with no quality evidence); ties resolve to
        the earlier canonical band.
    dominant_count:
        How many documents carry the dominant band.
    best_quality:
        Index of the document with the **highest** score among
        documents with quality evidence (``None`` when no document
        carries evidence); ties resolve to the earlier index.
    worst_quality:
        Index of the document with the **lowest** score among
        documents with quality evidence (``None`` when no document
        carries evidence); ties resolve to the earlier index.
    evidenced:
        Documents with quality evidence (at least one Arabic letter).
    unevidenced:
        Documents without quality evidence — empty, whitespace-only,
        punctuation-only, digit-only or Latin-only (no Arabic letter),
        reported as *without quality evidence*, never a confident
        verdict.
    recommendations:
        Deterministic, actionable next steps.
    """

    texts_count: int
    documents: List[QualityDoc] = field(default_factory=list)
    label_counts: Dict[str, int] = field(default_factory=dict)
    mean_score: float = 0.0
    score_std: float = 0.0
    mean_component_scores: Dict[str, float] = field(default_factory=dict)
    weakest_component: Optional[str] = None
    strongest_component: Optional[str] = None
    dominant_label: Optional[str] = None
    dominant_count: int = 0
    best_quality: Optional[int] = None
    worst_quality: Optional[int] = None
    evidenced: int = 0
    unevidenced: int = 0
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "texts_count": self.texts_count,
            "documents": [d.to_dict() for d in self.documents],
            "label_counts": dict(self.label_counts),
            "mean_score": self.mean_score,
            "score_std": self.score_std,
            "mean_component_scores": dict(self.mean_component_scores),
            "weakest_component": self.weakest_component,
            "strongest_component": self.strongest_component,
            "dominant_label": self.dominant_label,
            "dominant_count": self.dominant_count,
            "best_quality": self.best_quality,
            "worst_quality": self.worst_quality,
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
            f'Quality: {self.texts_count} text(s) — dominant band "{self.dominant_label}" '
            f"({self.dominant_count} doc(s)); mean score {self.mean_score:.2f}; "
            f"{self.evidenced} with quality evidence + {self.unevidenced} without."
        )


class QualityCorpusAnalyzer:
    """Corpus-wide quality over :class:`QualityScoreAnalyzer` (since 1.62.0).

    Runs the exact default :class:`QualityScoreAnalyzer` engine over
    every document (zero drift with :func:`quality`), then aggregates
    the per-document verdicts into a corpus report: the corpus-wide
    per-band totals in canonical band order, the mean score with its
    population spread, the per-component corpus means with the
    weakest / strongest component named, the dominant band (ties
    resolve to the earlier canonical band), the best / worst quality
    triage entry points with the earlier-index tie rule, and the
    honest evidenced / unevidenced split — a document without a single
    Arabic letter is reported as *without quality evidence*, never a
    confident verdict.  Fully deterministic: the same corpus produces
    byte-identical JSON in every process.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.
    """

    def analyze(self, texts: Iterable[str]) -> QualityCorpusReport:
        if isinstance(texts, str):
            raise InvalidTextError(
                "QualityCorpusAnalyzer.analyze() expects an iterable of str documents, got a single str"
            )
        corpus = list(texts)
        for i, text in enumerate(corpus):
            if not isinstance(text, str):
                raise InvalidTextError(f"document at index {i} is {type(text).__name__}, expected str")

        results: List[TextQualityScore] = QualityScoreAnalyzer().analyze_batch(corpus)

        documents = [
            QualityDoc(
                index=i,
                score=r.score,
                label=r.label,
                components=[c.to_dict() for c in r.components],
                issues=list(r.issues),
                suggestions=list(r.suggestions),
                analyzed_text_length=r.analyzed_text_length,
            )
            for i, r in enumerate(results)
        ]

        # Evidence gate: a document without a single Arabic letter (empty,
        # whitespace-only, punctuation-only, digit-only or Latin-only)
        # yields the scorer's zero-content default — not a measurement.
        evidential_flags = [any(ch in ARABIC_LETTERS for ch in text) for text in corpus]
        evidential_indices = [i for i, flag in enumerate(evidential_flags) if flag]
        evidenced = len(evidential_indices)
        unevidenced = len(documents) - evidenced

        label_counts: Dict[str, int] = {label: 0 for label in QUALITY_LABELS}
        for idx in evidential_indices:  # evidence gate
            label = documents[idx].label
            if label in label_counts:
                label_counts[label] += 1

        scores = [doc.score for doc in documents]
        mean_score = sum(scores) / len(scores) if scores else 0.0
        variance = sum((score - mean_score) ** 2 for score in scores) / len(scores) if len(scores) > 1 else 0.0
        score_std = variance**0.5

        component_totals: Dict[str, float] = {name: 0.0 for name in QUALITY_COMPONENTS}
        if evidential_indices:
            for idx in evidential_indices:
                for component in documents[idx].components:
                    if component["name"] in component_totals:
                        component_totals[component["name"]] += component["score"]
            mean_component_scores = {name: round(total / evidenced, 4) for name, total in component_totals.items()}
        else:
            mean_component_scores = {name: 0.0 for name in QUALITY_COMPONENTS}

        weakest_component: Optional[str] = None
        strongest_component: Optional[str] = None
        if evidential_indices:
            low_mean = 101.0
            high_mean = -1.0
            for name in QUALITY_COMPONENTS:  # canonical order → earlier name wins ties
                value = mean_component_scores[name]
                if value < low_mean:
                    low_mean, weakest_component = value, name
                if value > high_mean:
                    high_mean, strongest_component = value, name

        dominant_label: Optional[str] = None
        dominant_count = 0
        for label, count in label_counts.items():  # canonical band order
            if count > dominant_count:
                dominant_label, dominant_count = label, count

        best_quality: Optional[int] = None
        worst_quality: Optional[int] = None
        if evidential_indices:
            best_score = -1.0
            worst_score = 101.0
            for idx in evidential_indices:  # input order → earlier index wins ties
                score = documents[idx].score
                if score > best_score:
                    best_score, best_quality = score, idx
                if score < worst_score:
                    worst_score, worst_quality = score, idx

        recommendations: List[str] = []
        active_labels = [label for label, count in label_counts.items() if count > 0]
        if corpus and evidenced == 0:
            recommendations.append(
                "No quality evidence in any document — the texts may be empty or wordless; "
                "verify with quality() on individual documents."
            )
        elif unevidenced > 0:
            recommendations.append(
                f"{unevidenced} document(s) carry no quality evidence — review them " "individually with quality()."
            )
        if evidenced > 0 and len(documents) > 1 and len(active_labels) == 1:
            recommendations.append(
                f'The corpus reads uniformly "{active_labels[0]}" — route it as a '
                "uniform-quality collection or inspect the wording with search()."
            )
        if evidenced > 0 and len(documents) > 1 and len(active_labels) > 1:
            recommendations.append(
                "Mixed-quality corpus — route documents by their label_counts, "
                "group same-band documents with cluster(), or rank sentences with search()."
            )
        if dominant_label in ("poor", "fair") and evidenced > 0 and len(documents) > 1:
            recommendations.append(
                f"The corpus leans {dominant_label} — clean the weakest documents first "
                f"(start at index {worst_quality}) with the normalize()/fix pipeline."
            )
        if evidenced > 0 and weakest_component is not None and mean_component_scores[weakest_component] < 50.0:
            recommendations.append(
                f"{weakest_component} is the corpus' weakest quality component "
                f"(mean {mean_component_scores[weakest_component]}/100) — address it with the "
                "matching normalize() pass before downstream modeling."
            )
        if dominant_label == "excellent" and evidenced > 0 and len(documents) > 1:
            recommendations.append(
                "The corpus leans excellent — publication-ready; keep an eye on the "
                f"weakest document (index {worst_quality})."
            )

        return QualityCorpusReport(
            texts_count=len(corpus),
            documents=documents,
            label_counts=label_counts,
            mean_score=round(mean_score, 4),
            score_std=round(score_std, 4),
            mean_component_scores=mean_component_scores,
            weakest_component=weakest_component,
            strongest_component=strongest_component,
            dominant_label=dominant_label,
            dominant_count=dominant_count,
            best_quality=best_quality,
            worst_quality=worst_quality,
            evidenced=evidenced,
            unevidenced=unevidenced,
            recommendations=recommendations,
        )


def analyze_corpus_quality(texts: Iterable[str]) -> QualityCorpusReport:
    """One-call corpus quality — thin wrapper over :class:`QualityCorpusAnalyzer`.

    Example
    -------
    >>> report = analyze_corpus_quality(["الكتاب جيد.", "مدرسة"])
    >>> report.texts_count
    2
    >>> report.unevidenced
    0
    """
    return QualityCorpusAnalyzer().analyze(texts)


__all__ = [
    "QUALITY_LABELS",
    "QUALITY_COMPONENTS",
    "QualityCorpusAnalyzer",
    "QualityCorpusReport",
    "QualityDoc",
    "analyze_corpus_quality",
]
