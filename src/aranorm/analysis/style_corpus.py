"""Corpus-wide register (style) analysis (since 1.59.0).

One engine that answers, for a whole collection, the question every
Arabic corpus builder, content curator and register-aware pipeline asks:
**what register is every document written in, which register does the
corpus lean towards, and which documents carry no register evidence at
all?**

The corpus layer reuses the exact engine the single-text
:func:`aranorm.style.style` surface has always used —
:class:`aranorm.analysis.style_analyzer.StyleAnalyzer`, the deterministic
lexicon- and pattern-based register scorer over the three signal families
(formal markers, colloquial markers, digital signals) — with zero drift:
every per-document verdict inside the report agrees field-for-field with
``style(t).to_dict()`` (``label``, ``style_index``, ``signals``,
``emoji_count``).

On top of the per-document evidence the report adds the corpus
aggregates the single-text surface never computed:

* ``label_counts`` — corpus-wide per-label document totals in the
  canonical label order (``formal``, ``semi_formal``, ``informal``,
  ``mixed``, ``digital``); the shape never depends on the input and the
  five entries always sum to ``evidenced``.
* ``formal_side`` / ``casual_side`` / ``mixed_count`` — the register
  split behind the dominant label (formal-side = ``formal`` +
  ``semi_formal``; casual-side = ``informal`` + evidenced ``digital``;
  the three buckets sum to ``evidenced``).
* ``assumed_digital_count`` — documents that carry *zero* register
  evidence (no formal word, no colloquial word, no digital signal, no
  emoji) yet still read ``"digital"`` at index ``0.0`` — the engine's
  neutral-band default, assumed rather than measured.
* ``mean_index`` over **all** documents (unevidenced contribute 0.0).
* ``dominant_label`` with ``dominant_count`` — the corpus' leaning
  (ties resolve to the earlier canonical label).
* ``most_formal`` / ``most_casual`` — the triage entry points: the
  evidenced documents with the highest and lowest ``style_index``
  (ties resolve to the earlier index in both directions).
* the honest evidenced / unevidenced split — a document without any
  matched marker or signal is reported as *without register evidence*,
  never a confident verdict.

Everything is rule-based and fully deterministic: no models, no
network, no randomness.  Documents keep input order and the same
corpus produces byte-identical JSON in every process.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple

from aranorm.analysis.style_analyzer import StyleAnalyzer
from aranorm.exceptions import InvalidTextError

__all__ = [
    "STYLE_LABELS",
    "StyleCorpusAnalyzer",
    "StyleCorpusReport",
    "StyleDoc",
    "analyze_corpus_style",
]

#: The canonical register-label order for every corpus-wide distribution
#: (matches the engine's index-band check order).
STYLE_LABELS: Tuple[str, ...] = (
    "formal",
    "semi_formal",
    "informal",
    "mixed",
    "digital",
)


@dataclass
class StyleDoc:
    """Per-document register verdict inside a :class:`StyleCorpusReport`.

    Field-identical to :meth:`aranorm.analysis.style_analyzer.StyleAnalysisResult.to_dict`
    (zero drift with :func:`aranorm.style.style`) apart from the echoed
    text — deliberately not carried, the report is position-addressed —
    with the word/signal lists folded into their counts.  Plus the
    document position.
    """

    index: int  # position of the document in the input
    label: str
    style_index: float
    formal_markers: float
    colloquial_markers: float
    digital_signals: float
    formal_count: int  # len(formal_words)
    colloquial_count: int  # len(colloquial_words)
    digital_hits: int  # len(elongations) — emoji/elongation/slang signal entries
    emoji_count: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "label": self.label,
            "style_index": self.style_index,
            "signals": {
                "formal_markers": self.formal_markers,
                "colloquial_markers": self.colloquial_markers,
                "digital_signals": self.digital_signals,
            },
            "formal_count": self.formal_count,
            "colloquial_count": self.colloquial_count,
            "digital_hits": self.digital_hits,
            "emoji_count": self.emoji_count,
        }


@dataclass
class StyleCorpusReport:
    """Corpus-wide register (style) report (since 1.59.0).

    Attributes
    ----------
    texts_count:
        Number of documents in the input.
    documents:
        One :class:`StyleDoc` per input document, in input order
        (field-identical to ``style(t).to_dict()`` apart from the echoed
        text, with the evidence lists folded into counts).
    label_counts:
        Corpus-wide per-label document totals in the canonical label
        order (``formal``, ``semi_formal``, ``informal``, ``mixed``,
        ``digital``); the shape never depends on the input and the five
        entries always sum to ``evidenced``.  Documents without register
        evidence are *not* bucketed here — the ``unevidenced`` count
        covers them.
    formal_side:
        Documents with a formal-side verdict (``formal`` +
        ``semi_formal``).
    casual_side:
        Documents with a casual-side verdict (``informal`` + evidenced
        ``digital``).
    mixed_count:
        Documents with the ``mixed`` verdict (``formal_side`` +
        ``casual_side`` + ``mixed_count`` always equals ``evidenced``).
    assumed_digital_count:
        Documents that carry zero register evidence yet read ``digital``
        at index ``0.0`` — the engine's neutral-band default, assumed
        rather than measured (equals ``unevidenced`` by construction).
    mean_index:
        Corpus-wide mean ``style_index`` over **all** documents;
        documents without register evidence contribute 0.0.
    dominant_label:
        The label carried by the most documents (``None`` for an empty
        corpus or a corpus with no register evidence); ties resolve to
        the earlier canonical label.
    dominant_count:
        How many documents carry the dominant label.
    most_formal:
        Index of the evidenced document with the highest ``style_index``
        (``None`` when no document carries evidence); ties resolve to
        the earlier index.
    most_casual:
        Index of the evidenced document with the lowest ``style_index``
        (``None`` when no document carries evidence); ties resolve to
        the earlier index.
    evidenced:
        Documents with register evidence (at least one matched formal or
        colloquial word, digital signal entry, or emoji).
    unevidenced:
        Documents without register evidence — empty or fully neutral
        texts reported as *without register evidence*, never a confident
        verdict.
    recommendations:
        Deterministic, actionable next steps.
    """

    texts_count: int
    documents: List[StyleDoc] = field(default_factory=list)
    label_counts: Dict[str, int] = field(default_factory=dict)
    formal_side: int = 0
    casual_side: int = 0
    mixed_count: int = 0
    assumed_digital_count: int = 0
    mean_index: float = 0.0
    dominant_label: Optional[str] = None
    dominant_count: int = 0
    most_formal: Optional[int] = None
    most_casual: Optional[int] = None
    evidenced: int = 0
    unevidenced: int = 0
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "texts_count": self.texts_count,
            "documents": [d.to_dict() for d in self.documents],
            "label_counts": dict(self.label_counts),
            "formal_side": self.formal_side,
            "casual_side": self.casual_side,
            "mixed_count": self.mixed_count,
            "assumed_digital_count": self.assumed_digital_count,
            "mean_index": self.mean_index,
            "dominant_label": self.dominant_label,
            "dominant_count": self.dominant_count,
            "most_formal": self.most_formal,
            "most_casual": self.most_casual,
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
            f'Style: {self.texts_count} text(s) — dominant label "{self.dominant_label}" '
            f"({self.dominant_count} doc(s)); {self.formal_side} formal-side + "
            f"{self.casual_side} casual-side + {self.mixed_count} mixed; "
            f"{self.evidenced} with register evidence + {self.unevidenced} without."
        )


class StyleCorpusAnalyzer:
    """Corpus-wide register analysis over :class:`StyleAnalyzer` (since 1.59.0).

    Runs the exact default :class:`StyleAnalyzer` engine over every
    document (zero drift with :func:`aranorm.style.style`), then
    aggregates the per-document verdicts into a corpus report: the
    corpus-wide per-label totals in canonical label order, the register
    split, the honest assumed-digital flag, the mean index, the dominant
    label (ties resolve to the earlier canonical label), the most-formal
    and most-casual triage entry points with the earlier-index tie rule,
    and the honest evidenced / unevidenced split — a document without
    any matched marker or signal is reported as *without register
    evidence*, never a confident verdict.  Fully deterministic: the same
    corpus produces byte-identical JSON in every process.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.
    """

    def analyze(self, texts: Iterable[str]) -> StyleCorpusReport:
        if isinstance(texts, str):
            raise InvalidTextError(
                "StyleCorpusAnalyzer.analyze() expects an iterable of str documents, got a single str"
            )
        corpus = list(texts)
        for i, text in enumerate(corpus):
            if not isinstance(text, str):
                raise InvalidTextError(f"document at index {i} is {type(text).__name__}, expected str")

        engine = StyleAnalyzer()
        documents = []
        for i, text in enumerate(corpus):
            result = engine.analyze(text)
            documents.append(
                StyleDoc(
                    index=i,
                    label=result.label,
                    style_index=result.style_index,
                    formal_markers=result.signals.formal_markers,
                    colloquial_markers=result.signals.colloquial_markers,
                    digital_signals=result.signals.digital_signals,
                    formal_count=len(result.formal_words),
                    colloquial_count=len(result.colloquial_words),
                    digital_hits=len(result.elongations),
                    emoji_count=result.emoji_count,
                )
            )

        evidential_indices: List[int] = []
        label_counts: Dict[str, int] = {label: 0 for label in STYLE_LABELS}
        for doc in documents:
            has_evidence = bool(doc.formal_count or doc.colloquial_count or doc.digital_hits or doc.emoji_count)
            if has_evidence:
                evidential_indices.append(doc.index)
                label_counts[doc.label] += 1

        evidenced = len(evidential_indices)
        unevidenced = len(documents) - evidenced
        formal_side = label_counts["formal"] + label_counts["semi_formal"]
        casual_side = label_counts["informal"] + label_counts["digital"]
        mixed_count = label_counts["mixed"]

        indices = [doc.style_index for doc in documents]
        mean_index = sum(indices) / len(indices) if indices else 0.0

        dominant_label: Optional[str] = None
        dominant_count = 0
        for label, count in label_counts.items():  # canonical label order
            if count > dominant_count:
                dominant_label, dominant_count = label, count

        most_formal: Optional[int] = None
        most_casual: Optional[int] = None
        if evidential_indices:
            best_high = float("-inf")
            best_low = float("inf")
            for idx in evidential_indices:  # input order → earlier index wins ties
                value = documents[idx].style_index
                if value > best_high:
                    best_high, most_formal = value, idx
                if value < best_low:
                    best_low, most_casual = value, idx

        recommendations: List[str] = []
        active_labels = [label for label, count in label_counts.items() if count > 0]
        if corpus and evidenced == 0:
            recommendations.append(
                "No register evidence in any document — the texts may be empty, neutral prose or "
                "non-Arabic; verify with style() on individual documents."
            )
        elif unevidenced > 0:
            recommendations.append(
                f"{unevidenced} document(s) carry no register evidence (the engine's neutral digital "
                "default at index 0.0) — assumed, not measured; review them individually with style()."
            )
        if evidenced > 0 and len(documents) > 1 and len(active_labels) == 1:
            recommendations.append(
                f'The corpus reads uniformly "{active_labels[0]}" — route it as a '
                "uniform-register collection or inspect the wording with search()."
            )
        if evidenced > 0 and len(documents) > 1 and len(active_labels) > 1:
            recommendations.append(
                "Mixed-register corpus — route documents by their label_counts, "
                "group same-register documents with cluster(), or rank sentences with search()."
            )
        if evidenced > 0 and formal_side > 0 and casual_side > 0 and len(documents) > 1:
            recommendations.append(
                f"The corpus mixes registers ({formal_side} formal-side + {casual_side} casual-side + "
                f"{mixed_count} mixed) — keep the two registers separate for MSA-trained models or "
                "normalize the casual documents first."
            )
        if evidenced > 0 and len(documents) > 1 and dominant_label == "digital":
            recommendations.append(
                "The corpus leans digital chat register — strip emoji and elongations with "
                "normalize() before feeding MSA-trained models."
            )
        if evidenced > 0 and len(documents) > 1 and dominant_label == "informal":
            recommendations.append(
                "The corpus leans informal dialectal — run normalize() on the informal documents "
                "before feeding MSA-trained models."
            )
        if evidenced > 0 and most_formal is not None and most_casual is not None and most_formal != most_casual:
            recommendations.append(
                f"Triangulate the register spread at document #{most_formal} (most formal, "
                f"index {documents[most_formal].style_index:+.2f}) and #{most_casual} "
                f"(most casual, index {documents[most_casual].style_index:+.2f})."
            )

        return StyleCorpusReport(
            texts_count=len(corpus),
            documents=documents,
            label_counts=label_counts,
            formal_side=formal_side,
            casual_side=casual_side,
            mixed_count=mixed_count,
            assumed_digital_count=unevidenced,
            mean_index=round(mean_index, 4),
            dominant_label=dominant_label,
            dominant_count=dominant_count,
            most_formal=most_formal,
            most_casual=most_casual,
            evidenced=evidenced,
            unevidenced=unevidenced,
            recommendations=recommendations,
        )


def analyze_corpus_style(texts: Iterable[str]) -> StyleCorpusReport:
    """One-call corpus style analysis — thin wrapper over :class:`StyleCorpusAnalyzer`.

    Example
    -------
    >>> report = analyze_corpus_style(["كي ننجز لذا نبني وبالتالي نستمر", "يلا حبيبي شو الجديد"])
    >>> report.texts_count
    2
    >>> report.evidenced
    2
    """
    return StyleCorpusAnalyzer().analyze(texts)
