"""Corpus-wide filler/repetition aggregation (since 1.65.0).

One engine that answers, in a single pass, the question every content
desk, editorial pipeline and pre-publication gate asks about an
incoming collection: **which documents are padded with filler phrases
and defective repetitions, what is the corpus-wide noise load, and
which documents need a trimming pass first?**

The engine reuses the exact rule-based filler detector the library has
always exposed — :class:`~aranorm.analysis.filler_analyzer.FillerAnalyzer`
over its 40+-phrase Arabic padding lexicon and its 5-word defective-
repetition window — with zero drift: the per-document verdicts inside
the report agree field-for-field with ``fillers(t)`` /
``analyze_fillers(t)`` for every document (the engine result carries no
echoed text, so the report carries **every** field).  On top of the
per-document evidence the engine adds the corpus aggregates the
single-text surface never computed as one report: the corpus-wide
``noise_rate`` (total filler hits + total defective repetitions / total
tokens over the documents with evidence — the length-weighted counterpart
of the per-document ``filler_density + repetition_density``), the mean
``filler_density`` and ``repetition_density`` with their population
spreads, the total token / filler / repetition counts, the dominant
filler phrases and dominant repeated words ranked by corpus-wide
occurrence, the aggregated ``label_distribution`` over the engine's
three labels, the most-padded / cleanest triage entry points with the
earlier-index tie rule, and the honest evidenced / unevidenced split —
the gate is engine-native: the densities' denominator is the engine's
own token stream (``_WORD_RE`` — Arabic words, Latin words and digit
runs), so a document without a single token (empty, whitespace-only or
punctuation-only) yields the engine's zero-content defaults and is
covered by ``unevidenced``, while digit-only and Latin-only documents
ARE measured — their tokens genuinely enter the repetition engine (a
repeated brand name or number is detected), so their zero densities are
real zero readings, never a default.

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Documents keep input order and the same
corpus produces byte-identical JSON in every process.

Example
-------
>>> from aranorm.analysis.filler_corpus import analyze_corpus_fillers
>>> report = analyze_corpus_fillers(
...     ["في الحقيقة هذا الموضوع في الحقيقة ضعيف", "العلم نور والعمل ثمرة النجاح"]
... )
>>> report.texts_count
2
>>> report.evidenced
2
>>> report.total_fillers
2
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional

from aranorm.analysis.filler_analyzer import FillerAnalyzer, FillerResult, FillerSpan, RepetitionSpan, _normalize_token
from aranorm.exceptions import InvalidTextError
from aranorm.utils.constants import CLEAN_CORPUS_THRESHOLD

FILLER_REPORT_LIMIT = 10  # dominant_fillers / dominant_repetitions cap (occurrence-ranked)
PADDED_DOC_THRESHOLD = 0.10  # per-document "most padded" routing gate (the engine's own filler_heavy gate)
# CLEAN_CORPUS_THRESHOLD lives in aranorm.utils.constants (shared with the
# 1.64.0 spelling corpus gate) and is re-exported here for path stability.

#: The engine's three labels in canonical severity order.
LABEL_ORDER = ("clean", "repetitive", "filler_heavy")


def _noise_density(density_filler: float, density_repetition: float) -> float:
    """The per-document combined noise load the triage endpoints rank on."""
    return density_filler + density_repetition


@dataclass
class FillerDoc:
    """Per-document filler verdict inside a :class:`FillerCorpusReport`.

    Carries every :meth:`FillerResult.to_dict` field (zero drift with
    :func:`fillers` for every field it carries — the engine result has no
    echoed text, so nothing is dropped; the report is position-addressed,
    not text-addressed — same doctrine as
    :class:`~aranorm.analysis.spelling_corpus.SpellingDoc`).  The offset
    spans stay source-true: ``text[span.start:span.end] == span.text``
    holds for every carried span.
    """

    index: int  # position of the document in the input
    filler_spans: List[FillerSpan]
    repetition_spans: List[RepetitionSpan]
    filler_count: int
    repetition_count: int
    filler_density: float
    repetition_density: float
    word_count: int
    label: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "filler_spans": [span.to_dict() for span in self.filler_spans],
            "repetition_spans": [span.to_dict() for span in self.repetition_spans],
            "filler_count": self.filler_count,
            "repetition_count": self.repetition_count,
            "filler_density": round(self.filler_density, 4),
            "repetition_density": round(self.repetition_density, 4),
            "word_count": self.word_count,
            "label": self.label,
        }

    def label_headline(self) -> str:
        """A one-token headline for CLI listings: the first filler phrase
        found, else the first repeated word, else ``"-"``.  Deterministic."""
        if self.filler_spans:
            return self.filler_spans[0].text
        if self.repetition_spans:
            return self.repetition_spans[0].word
        return "-"


@dataclass
class FillerCorpusReport:
    """Corpus-wide filler/repetition report (since 1.65.0).

    Attributes
    ----------
    texts_count:
        Number of documents in the input.
    documents:
        One :class:`FillerDoc` per input document, in input order
        (zero drift with ``fillers(t)`` for every carried field).
    evidenced:
        Documents with filler evidence (at least one token in the
        engine's stream — an Arabic word, a Latin word or a digit run).
    unevidenced:
        Documents without filler evidence — empty, whitespace-only or
        punctuation-only (no token at all), reported as *without filler
        evidence*, never a measurement.
    total_words:
        Sum of ``word_count`` over the documents with evidence.
    total_fillers:
        Sum of ``filler_count`` over the documents with evidence.
    total_repetitions:
        Sum of ``repetition_count`` over the documents with evidence.
    noise_rate:
        The corpus-wide noise load: ``(total_fillers + total_repetitions)
        / total_words`` over the documents with evidence — the
        length-weighted counterpart of the per-document
        ``filler_density + repetition_density``, so long documents weigh
        proportionally.  ``0.0`` when no document carries evidence or no
        token carries noise.
    mean_filler_density:
        Mean ``filler_density`` over the documents **with evidence**;
        the unevidenced are excluded (their ``0.0`` is the engine's
        zero-content default, not a measurement).  An all-unevidenced
        corpus yields ``0.0``.
    filler_density_std:
        Population standard deviation of the filler densities over the
        documents with evidence.
    mean_repetition_density:
        Mean ``repetition_density`` over the documents with evidence.
    repetition_density_std:
        Population standard deviation of the repetition densities over
        the documents with evidence.
    dominant_fillers:
        The distinct filler phrases aggregated across the documents with
        evidence by their engine-normalised form (diacritics stripped,
        alef variants unified — the same normalisation the matcher runs),
        ranked by corpus-wide occurrence count; ties resolve to the
        lexicographically earlier phrase; capped at
        :data:`FILLER_REPORT_LIMIT` entries.  Empty when no document
        carries a filler.
    dominant_repetitions:
        The distinct repeated words aggregated across the documents with
        evidence by their engine-normalised form, ranked by corpus-wide
        occurrence count; ties resolve to the lexicographically earlier
        word; capped at :data:`FILLER_REPORT_LIMIT` entries.  Empty when
        no document carries a defective repetition.
    label_distribution:
        The aggregated ``label`` counts over the documents with evidence
        in canonical severity order (``clean`` / ``repetitive`` /
        ``filler_heavy``), always summing to ``evidenced``; labels absent
        from the corpus are omitted.
    most_padded:
        Index of the evidenced document with the **highest** combined
        noise density (``filler_density + repetition_density``) — the one
        a trimming pass pays off on first (``None`` when no document
        carries evidence); ties resolve to the earlier index.
    cleanest:
        Index of the evidenced document with the **lowest** combined
        noise density (``None`` when no document carries evidence); ties
        resolve to the earlier index.
    recommendations:
        Deterministic, actionable next steps.
    """

    texts_count: int
    documents: List[FillerDoc] = field(default_factory=list)
    evidenced: int = 0
    unevidenced: int = 0
    total_words: int = 0
    total_fillers: int = 0
    total_repetitions: int = 0
    noise_rate: float = 0.0
    mean_filler_density: float = 0.0
    filler_density_std: float = 0.0
    mean_repetition_density: float = 0.0
    repetition_density_std: float = 0.0
    dominant_fillers: List[str] = field(default_factory=list)
    dominant_repetitions: List[str] = field(default_factory=list)
    label_distribution: Dict[str, int] = field(default_factory=dict)
    most_padded: Optional[int] = None
    cleanest: Optional[int] = None
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "texts_count": self.texts_count,
            "documents": [d.to_dict() for d in self.documents],
            "evidenced": self.evidenced,
            "unevidenced": self.unevidenced,
            "total_words": self.total_words,
            "total_fillers": self.total_fillers,
            "total_repetitions": self.total_repetitions,
            "noise_rate": self.noise_rate,
            "mean_filler_density": self.mean_filler_density,
            "filler_density_std": self.filler_density_std,
            "mean_repetition_density": self.mean_repetition_density,
            "repetition_density_std": self.repetition_density_std,
            "dominant_fillers": list(self.dominant_fillers),
            "dominant_repetitions": list(self.dominant_repetitions),
            "label_distribution": dict(self.label_distribution),
            "most_padded": self.most_padded,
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
            return f"Fillers: {self.texts_count} text(s) — 0 with filler evidence + {self.unevidenced} without."
        return (
            f"Fillers: {self.texts_count} text(s) — {self.evidenced} with "
            f"filler evidence + {self.unevidenced} without; noise rate "
            f"{self.noise_rate:.4f}; most padded at index {self.most_padded}."
        )


class FillerCorpusAnalyzer:
    """Corpus-wide filler detection over :class:`FillerAnalyzer` (since 1.65.0).

    Runs the exact default filler detector over every document (zero
    drift with :func:`fillers`), then aggregates the per-document
    verdicts into a corpus report: the corpus-wide ``noise_rate``, the
    mean densities with their population spreads over the documents with
    evidence, the total token / filler / repetition counts, the dominant
    fillers and repetitions by corpus-wide occurrence, the aggregated
    label distribution, the most-padded / cleanest triage entry points
    with the earlier-index tie rule, and the honest evidenced /
    unevidenced split — a document without a single token is reported as
    *without filler evidence*, never a measurement.  Fully
    deterministic: the same corpus produces byte-identical JSON in every
    process.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.
    """

    def analyze(self, texts: Iterable[str]) -> FillerCorpusReport:
        if isinstance(texts, str):
            raise InvalidTextError(
                "FillerCorpusAnalyzer.analyze() expects an iterable of str documents, got a single str"
            )
        corpus = list(texts)
        for i, text in enumerate(corpus):
            if not isinstance(text, str):
                raise InvalidTextError(f"document at index {i} is {type(text).__name__}, expected str")

        engine = FillerAnalyzer()
        results: List[FillerResult] = [engine.analyze(text) for text in corpus]

        documents = [
            FillerDoc(
                index=i,
                filler_spans=list(r.filler_spans),
                repetition_spans=list(r.repetition_spans),
                filler_count=r.filler_count,
                repetition_count=r.repetition_count,
                filler_density=r.filler_density,
                repetition_density=r.repetition_density,
                word_count=r.word_count,
                label=r.label,
            )
            for i, r in enumerate(results)
        ]

        # Evidence gate: the densities' denominator is the engine's own
        # token stream — a document without a single token (empty,
        # whitespace-only or punctuation-only) yields the engine's
        # zero-content defaults, not a measurement.  Digit-only and
        # Latin-only documents ARE measured: their tokens genuinely enter
        # the repetition engine, so their zero densities are real zeros.
        evidential_indices = [i for i, doc in enumerate(documents) if doc.word_count > 0]
        evidenced = len(evidential_indices)
        unevidenced = len(documents) - evidenced

        total_words = sum(documents[idx].word_count for idx in evidential_indices)
        total_fillers = sum(documents[idx].filler_count for idx in evidential_indices)
        total_repetitions = sum(documents[idx].repetition_count for idx in evidential_indices)
        noise_rate = round((total_fillers + total_repetitions) / total_words, 4) if total_words else 0.0

        filler_densities = [documents[idx].filler_density for idx in evidential_indices]
        repetition_densities = [documents[idx].repetition_density for idx in evidential_indices]

        def _mean_and_std(values: List[float]) -> tuple:
            if not values:
                return 0.0, 0.0
            mean = sum(values) / len(values)
            variance = (sum((v - mean) ** 2 for v in values) / len(values)) if len(values) > 1 else 0.0
            return mean, variance**0.5

        mean_filler_density, filler_density_std = _mean_and_std(filler_densities)
        mean_repetition_density, repetition_density_std = _mean_and_std(repetition_densities)

        # Distinct fillers / repetitions aggregated by corpus-wide
        # occurrence over the engine-normalised form.
        filler_counts: Dict[str, int] = {}
        for idx in evidential_indices:
            for span in documents[idx].filler_spans:
                phrase = _normalize_token(span.text)
                filler_counts[phrase] = filler_counts.get(phrase, 0) + 1
        dominant_fillers = [
            phrase for phrase, _ in sorted(filler_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:FILLER_REPORT_LIMIT]
        ]

        repetition_counts: Dict[str, int] = {}
        for idx in evidential_indices:
            for rep in documents[idx].repetition_spans:
                word = _normalize_token(rep.word)
                repetition_counts[word] = repetition_counts.get(word, 0) + 1
        dominant_repetitions = [
            word for word, _ in sorted(repetition_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:FILLER_REPORT_LIMIT]
        ]

        label_distribution: Dict[str, int] = {}
        for idx in evidential_indices:
            label = documents[idx].label
            label_distribution[label] = label_distribution.get(label, 0) + 1
        label_distribution = {label: label_distribution[label] for label in LABEL_ORDER if label in label_distribution}

        most_padded: Optional[int] = None
        cleanest: Optional[int] = None
        if evidential_indices:
            padded_load = -1.0
            clean_load = 3.0  # densities are each in [0, 1]; the sum cannot reach 3
            for idx in evidential_indices:  # input order → earlier index wins ties
                load = _noise_density(documents[idx].filler_density, documents[idx].repetition_density)
                if load > padded_load:
                    padded_load, most_padded = load, idx
                if load < clean_load:
                    clean_load, cleanest = load, idx

        recommendations: List[str] = []
        if corpus and evidenced == 0:
            recommendations.append(
                "No filler evidence in any document — the texts may be empty or tokenless; "
                "verify with fillers() on individual documents."
            )
        elif unevidenced > 0:
            recommendations.append(
                f"{unevidenced} document(s) carry no filler evidence — review them " "individually with fillers()."
            )
        if (
            evidenced > 0
            and most_padded is not None
            and len(documents) > 1
            and _noise_density(documents[most_padded].filler_density, documents[most_padded].repetition_density)
            >= PADDED_DOC_THRESHOLD
        ):
            doc = documents[most_padded]
            recommendations.append(
                f"Document at index {most_padded} is the most padded (noise density "
                f"{_noise_density(doc.filler_density, doc.repetition_density):.2f}) — trim its "
                "filler phrases and defective repetitions first; its filler_spans and "
                "repetition_spans are the audit trail."
            )
        if evidenced > 0 and len(documents) > 1 and dominant_fillers:
            top_phrase = dominant_fillers[0]
            top_count = filler_counts[top_phrase]
            if top_count >= 2:
                recommendations.append(
                    f'"{top_phrase}" appears {top_count} time(s) across the corpus — '
                    "if the padding is systematic, trim it at the source before re-ingesting."
                )
        if evidenced > 0 and len(documents) > 1 and dominant_repetitions:
            top_word = dominant_repetitions[0]
            top_count = repetition_counts[top_word]
            if top_count >= 2:
                recommendations.append(
                    f'"{top_word}" is repeated {top_count} time(s) across the corpus — '
                    "if the repetition is systematic, rewrite it at the source before re-ingesting."
                )
        if evidenced > 0 and len(documents) > 1 and noise_rate <= CLEAN_CORPUS_THRESHOLD:
            recommendations.append(
                "The corpus is already clean (noise rate "
                f"{noise_rate:.4f}) — treat it as publication-ready; keep the per-document "
                "spans for audit purposes."
            )

        return FillerCorpusReport(
            texts_count=len(corpus),
            documents=documents,
            evidenced=evidenced,
            unevidenced=unevidenced,
            total_words=total_words,
            total_fillers=total_fillers,
            total_repetitions=total_repetitions,
            noise_rate=noise_rate,
            mean_filler_density=round(mean_filler_density, 4),
            filler_density_std=round(filler_density_std, 4),
            mean_repetition_density=round(mean_repetition_density, 4),
            repetition_density_std=round(repetition_density_std, 4),
            dominant_fillers=dominant_fillers,
            dominant_repetitions=dominant_repetitions,
            label_distribution=label_distribution,
            most_padded=most_padded,
            cleanest=cleanest,
            recommendations=recommendations,
        )


def analyze_corpus_fillers(texts: Iterable[str]) -> FillerCorpusReport:
    """One-call corpus fillers — thin wrapper over :class:`FillerCorpusAnalyzer`.

    Example
    -------
    >>> report = analyze_corpus_fillers(
    ...     ["في الحقيقة هذا الموضوع في الحقيقة ضعيف", "العلم نور والعمل ثمرة النجاح"]
    ... )
    >>> report.texts_count
    2
    >>> report.unevidenced
    0
    """
    return FillerCorpusAnalyzer().analyze(texts)


__all__ = [
    "CLEAN_CORPUS_THRESHOLD",
    "FILLER_REPORT_LIMIT",
    "LABEL_ORDER",
    "PADDED_DOC_THRESHOLD",
    "FillerCorpusAnalyzer",
    "FillerCorpusReport",
    "FillerDoc",
    "analyze_corpus_fillers",
]
