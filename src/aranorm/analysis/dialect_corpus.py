"""Corpus-wide dialect identification (since 1.58.0).

One engine that answers, for a whole collection, the question every
Arabic corpus builder, dialect-data curator and register-aware pipeline
asks: **which variety of Arabic does every document carry, which
variety does the corpus lean towards, and which documents carry no
dialect evidence at all?**

The corpus layer reuses the exact engine the single-text
:func:`aranorm.dialect_id.dialect` surface has always used —
:class:`aranorm.stages.dialect_id.DialectIdentifier`, the weighted
word-level lexical-marker classifier over the ten CAMeL-schema labels —
with zero drift: every per-document verdict inside the report agrees
field-for-field with ``dialect(t).to_dict()`` (``dialect``,
``confidence``, ``is_msa``).

On top of the per-document evidence the report adds the corpus
aggregates the single-text surface never computed:

* ``label_counts`` — corpus-wide per-label document totals in the
  canonical label order (``EGY``, ``GLF``, ``LEV``, ``IRQ``, ``NOR``,
  ``TUN``, ``MSA``, ``YEM``, ``SDN``, ``MTN``); the shape never
  depends on the input and the ten entries always sum to ``evidenced``.
* ``msa_count`` / ``dialectal_count`` — the register split behind the
  dominant label.
* ``assumed_msa_count`` — how many of the MSA verdicts are the engine's
  *no-marker default* (confidence exactly ``0.40``) rather than
  positive MSA-marker evidence; the honest "assumed, not measured"
  flag.
* ``mean_confidence`` over **all** documents (unevidenced contribute
  0.0).
* ``dominant_label`` with ``dominant_count`` — the corpus' leaning
  (ties resolve to the earlier canonical label).
* ``most_confident`` — the triage entry point: the document with the
  highest confidence among evidenced documents (ties resolve to the
  earlier index).
* the honest evidenced / unevidenced split — an empty or non-Arabic
  document (label ``UNK``, confidence 0.0) is reported as *without
  dialect evidence*, never a confident verdict.

Everything is rule-based and fully deterministic: no models, no
network, no randomness.  Documents keep input order and the same
corpus produces byte-identical JSON in every process.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple

from aranorm.exceptions import InvalidTextError
from aranorm.stages.dialect_id import DialectIdentifier

__all__ = [
    "DIALECT_LABELS",
    "MSA_DEFAULT_CONFIDENCE",
    "DialectCorpusAnalyzer",
    "DialectCorpusReport",
    "DialectDoc",
    "analyze_corpus_dialects",
]

#: The canonical dialect-label order for every corpus-wide distribution
#: (matches the engine's marker-table definition order).
DIALECT_LABELS: Tuple[str, ...] = (
    "EGY",
    "GLF",
    "LEV",
    "IRQ",
    "NOR",
    "TUN",
    "MSA",
    "YEM",
    "SDN",
    "MTN",
)

#: The exact confidence the heuristic engine assigns to its
#: no-marker MSA default — a verdict without positive marker evidence.
MSA_DEFAULT_CONFIDENCE = 0.40


@dataclass
class DialectDoc:
    """Per-document dialect verdict inside a :class:`DialectCorpusReport`.

    Field-identical to :meth:`aranorm.stages.dialect_id.DialectIdentification.to_dict`
    (zero drift with :func:`aranorm.dialect_id.dialect`) plus the
    document position.  The echoed text is deliberately not carried —
    the report is position-addressed, not text-addressed.
    """

    index: int  # position of the document in the input
    dialect_label: str
    confidence: float
    is_msa: bool

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "dialect": self.dialect_label,
            "confidence": self.confidence,
            "is_msa": self.is_msa,
        }


@dataclass
class DialectCorpusReport:
    """Corpus-wide dialect-identification report (since 1.58.0).

    Attributes
    ----------
    texts_count:
        Number of documents in the input.
    documents:
        One :class:`DialectDoc` per input document, in input order
        (field-identical to ``dialect(t).to_dict()`` plus the index).
    label_counts:
        Corpus-wide per-label document totals in the canonical label
        order (``EGY``, ``GLF``, ``LEV``, ``IRQ``, ``NOR``, ``TUN``,
        ``MSA``, ``YEM``, ``SDN``, ``MTN``); the shape never depends
        on the input and the ten entries always sum to ``evidenced``.
        Documents without dialect evidence (label ``UNK``) are *not*
        bucketed here — the ``unevidenced`` count covers them.
    msa_count:
        Documents whose verdict is ``MSA`` (equals
        ``label_counts["MSA"]``).
    dialectal_count:
        Documents with a non-MSA, non-UNK verdict (``evidenced`` minus
        ``msa_count``).
    assumed_msa_count:
        ``MSA`` verdicts that are the engine's no-marker default
        (confidence exactly ``0.40``) — assumed, not measured.
    mean_confidence:
        Corpus-wide mean confidence over **all** documents; documents
        without dialect evidence contribute 0.0.
    dominant_label:
        The label carried by the most documents (``None`` for an empty
        corpus or a corpus with no dialect evidence); ties resolve to
        the earlier canonical label.
    dominant_count:
        How many documents carry the dominant label.
    most_confident:
        Index of the document with the highest confidence among
        evidenced documents (``None`` when no document carries
        evidence); ties resolve to the earlier index.
    evidenced:
        Documents with dialect evidence (a verdict that is not
        ``UNK``).
    unevidenced:
        Documents without dialect evidence — empty or non-Arabic
        (label ``UNK``, confidence 0.0), reported as *without dialect
        evidence*, never a confident verdict.
    recommendations:
        Deterministic, actionable next steps.
    """

    texts_count: int
    documents: List[DialectDoc] = field(default_factory=list)
    label_counts: Dict[str, int] = field(default_factory=dict)
    msa_count: int = 0
    dialectal_count: int = 0
    assumed_msa_count: int = 0
    mean_confidence: float = 0.0
    dominant_label: Optional[str] = None
    dominant_count: int = 0
    most_confident: Optional[int] = None
    evidenced: int = 0
    unevidenced: int = 0
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "texts_count": self.texts_count,
            "documents": [d.to_dict() for d in self.documents],
            "label_counts": dict(self.label_counts),
            "msa_count": self.msa_count,
            "dialectal_count": self.dialectal_count,
            "assumed_msa_count": self.assumed_msa_count,
            "mean_confidence": self.mean_confidence,
            "dominant_label": self.dominant_label,
            "dominant_count": self.dominant_count,
            "most_confident": self.most_confident,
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
            f'Dialects: {self.texts_count} text(s) — dominant label "{self.dominant_label}" '
            f"({self.dominant_count} doc(s)); {self.msa_count} MSA + {self.dialectal_count} dialectal; "
            f"{self.evidenced} with dialect evidence + {self.unevidenced} without."
        )


class DialectCorpusAnalyzer:
    """Corpus-wide dialect identification over :class:`DialectIdentifier` (since 1.58.0).

    Runs the exact default :class:`DialectIdentifier` engine over every
    document (zero drift with :func:`aranorm.dialect_id.dialect`), then
    aggregates the per-document verdicts into a corpus report: the
    corpus-wide per-label totals in canonical label order, the register
    split with the honest assumed-MSA flag, the mean confidence, the
    dominant label (ties resolve to the earlier canonical label), the
    most-confident triage entry point with the earlier-index tie rule,
    and the honest evidenced / unevidenced split — an empty or
    non-Arabic document (label ``UNK``) is reported as *without dialect
    evidence*, never a confident verdict.  Fully deterministic: the
    same corpus produces byte-identical JSON in every process.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.
    """

    def analyze(self, texts: Iterable[str]) -> DialectCorpusReport:
        if isinstance(texts, str):
            raise InvalidTextError(
                "DialectCorpusAnalyzer.analyze() expects an iterable of str documents, got a single str"
            )
        corpus = list(texts)
        for i, text in enumerate(corpus):
            if not isinstance(text, str):
                raise InvalidTextError(f"document at index {i} is {type(text).__name__}, expected str")

        engine = DialectIdentifier()
        documents = []
        for i, text in enumerate(corpus):
            verdict = engine.identify(text)
            documents.append(
                DialectDoc(
                    index=i,
                    dialect_label=verdict.dialect_label,
                    confidence=verdict.confidence_score,
                    is_msa=verdict.is_msa,
                )
            )

        label_counts: Dict[str, int] = {label: 0 for label in DIALECT_LABELS}
        evidential_indices: List[int] = []
        assumed_msa_indices: List[int] = []
        for doc in documents:
            if doc.dialect_label in label_counts:
                label_counts[doc.dialect_label] += 1
                evidential_indices.append(doc.index)
            if doc.dialect_label == "MSA" and doc.confidence == MSA_DEFAULT_CONFIDENCE:
                assumed_msa_indices.append(doc.index)

        evidenced = len(evidential_indices)
        unevidenced = len(documents) - evidenced
        msa_count = label_counts["MSA"]
        dialectal_count = evidenced - msa_count
        assumed_msa_count = len(assumed_msa_indices)

        confidences = [doc.confidence for doc in documents]
        mean_confidence = sum(confidences) / len(confidences) if confidences else 0.0

        dominant_label: Optional[str] = None
        dominant_count = 0
        for label, count in label_counts.items():  # canonical label order
            if count > dominant_count:
                dominant_label, dominant_count = label, count

        most_confident: Optional[int] = None
        if evidential_indices:
            best_confidence = -1.0
            for idx in evidential_indices:  # input order → earlier index wins ties
                confidence = documents[idx].confidence
                if confidence > best_confidence:
                    best_confidence, most_confident = confidence, idx

        recommendations: List[str] = []
        active_labels = [label for label, count in label_counts.items() if count > 0]
        if corpus and evidenced == 0:
            recommendations.append(
                "No dialect evidence in any document — the texts may be empty or non-Arabic; "
                "verify with dialect() on individual documents."
            )
        elif unevidenced > 0:
            recommendations.append(
                f"{unevidenced} document(s) carry no dialect evidence (UNK) — review them "
                "individually with dialect()."
            )
        if assumed_msa_count > 0:
            recommendations.append(
                f"{assumed_msa_count} document(s) read as MSA only because no dialect marker "
                "matched (the engine's no-marker default) — confirm with "
                "dialect(supported=[...]) or use_camel_tools=True for model-level accuracy."
            )
        if evidenced > 0 and len(documents) > 1 and len(active_labels) == 1:
            recommendations.append(
                f'The corpus reads uniformly "{active_labels[0]}" — route it as a '
                "uniform-variety collection or inspect the wording with search()."
            )
        if evidenced > 0 and len(documents) > 1 and len(active_labels) > 1:
            recommendations.append(
                "Mixed-variety corpus — route documents by their label_counts, "
                "group same-variety documents with cluster(), or rank sentences with search()."
            )
        if dominant_label is not None and dominant_label not in ("MSA",) and evidenced > 0 and len(documents) > 1:
            recommendations.append(
                f"The corpus leans {dominant_label} dialectal — run normalize() on the "
                "dialectal documents before feeding MSA-trained models."
            )
        if msa_count > 0 and dialectal_count > 0:
            recommendations.append(
                f"The corpus mixes registers ({msa_count} MSA + {dialectal_count} dialectal) — "
                "keep the two registers separate for MSA-trained models or route the "
                "dialectal documents through the pipeline's dialect_id stage."
            )

        return DialectCorpusReport(
            texts_count=len(corpus),
            documents=documents,
            label_counts=label_counts,
            msa_count=msa_count,
            dialectal_count=dialectal_count,
            assumed_msa_count=assumed_msa_count,
            mean_confidence=round(mean_confidence, 4),
            dominant_label=dominant_label,
            dominant_count=dominant_count,
            most_confident=most_confident,
            evidenced=evidenced,
            unevidenced=unevidenced,
            recommendations=recommendations,
        )


def analyze_corpus_dialects(texts: Iterable[str]) -> DialectCorpusReport:
    """One-call corpus dialect identification — thin wrapper over :class:`DialectCorpusAnalyzer`.

    Example
    -------
    >>> report = analyze_corpus_dialects(["إزاي الحال؟ عايز أروح السوق", "الكتاب كبير"])
    >>> report.texts_count
    2
    >>> report.unevidenced
    0
    """
    return DialectCorpusAnalyzer().analyze(texts)
