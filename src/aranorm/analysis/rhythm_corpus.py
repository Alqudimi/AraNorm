"""Corpus-wide rhythm and cadence aggregation (since 1.71.0).

One engine that answers, in a single pass, the question every editor,
style desk and narrative analyst asks about an incoming Arabic
collection: **which documents carry rhythmic texture (and how strong),
which documents read flat, which saj rhymes dominate the corpus voice,
and where should a cadence / delivery review start?**

The engine reuses the exact rhythm analyzer the library has always
exposed — :func:`~aranorm.analysis.rhythm_analyzer.analyze_rhythm`
with its four deterministic indicators (saj pair detection over
clause-final stems, parallel sentence-length balance, content-word
repetition density and the poetic-line ratio) blended into the
``rhythm_index`` and the ``rhythmic`` / ``semi_rhythmic`` / ``flat``
labels — with zero drift: the per-document verdicts inside the report
agree field-for-field with ``rhythm(t)`` for every document it
measures (the per-document ``rhythm_index``, ``label``, ``saj_signals``,
``parallel_balance``, ``repetition_density``, ``poetic_line_ratio``,
``sentence_count`` and ``word_count``, plus the compact ``saj_stems``
evidence list mirroring the engine's own ``shared_stem`` values).  The
full saj-pair table (the paired clause texts with their character
offsets) stays available on the single-text surface
(``rhythm(t).saj_pairs``); the corpus report carries the rhyme-level
evidence the corpus decisions need.

On top of the per-document evidence the engine adds the corpus
aggregates the single-text surface never computed as one report: the
corpus-wide ``total_saj_signals`` over ``docs_with_saj``, the mean
``rhythm_index`` with its population spread over the documents with
evidence, the aggregated ``label_distribution`` (the engine's own
label vocabulary) ranked count-descending with lexicographic ties, the
``dominant_saj_stems`` table of distinct rhymes ranked by corpus-wide
occurrence, the most-rhythmic / least-rhythmic triage entry points,
and the honest evidenced / unevidenced split — the gate is
engine-native: the rhythm engine yields its zero defaults on blank
documents (empty or whitespace-only), so they are covered by
``unevidenced``, while every non-blank document IS measured — a
``rhythm_index`` of ``0.0`` is a real zero reading (a flat document),
never a default.  A punctuation-only document is measured too (it has
no words, hence a real zero reading on every indicator).

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Documents keep input order and the same
corpus produces byte-identical JSON in every process.

Example
-------
>>> from aranorm.analysis.rhythm_corpus import analyze_corpus_rhythm
>>> report = analyze_corpus_rhythm(
...     ["الفهم نفع، والعلم منفعه.", "العلم نور والعمل ثمرة النجاح."]
... )
>>> report.texts_count
2
>>> report.evidenced
2
>>> report.total_saj_signals
1
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple

from aranorm.analysis.rhythm_analyzer import analyze_rhythm
from aranorm.exceptions import InvalidTextError

#: The dominant-rhymes cap (occurrence-ranked).
RHYTHM_REPORT_LIMIT = 10

#: The per-document routing gate — the rhythm engine's own ``"rhythmic"``
#: label threshold (``rhythm_index >= 0.35``); a document reading
#: ``"rhythmic"`` routes to the cadence / delivery review first.
RHYTHM_ROUTING_INDEX = 0.35


@dataclass
class RhythmDoc:
    """Per-document rhythm verdict inside a :class:`RhythmCorpusReport`.

    Carries every :func:`~aranorm.analysis.rhythm_analyzer.analyze_rhythm`
    measurement field — the per-document ``rhythm_index``, ``label``,
    ``saj_signals``, ``parallel_balance``, ``repetition_density``,
    ``poetic_line_ratio``, ``sentence_count`` and ``word_count``, plus
    the compact ``saj_stems`` evidence list (the engine's own
    ``shared_stem`` values in detection order).  Every carried field
    agrees field-for-field with ``rhythm(t)`` for every document it
    measures.
    """

    index: int  # position of the document in the input
    rhythm_index: float
    label: str
    saj_signals: int
    saj_stems: List[str]
    parallel_balance: float
    repetition_density: float
    poetic_line_ratio: float
    sentence_count: int
    word_count: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "rhythm_index": self.rhythm_index,
            "label": self.label,
            "saj_signals": self.saj_signals,
            "saj_stems": list(self.saj_stems),
            "parallel_balance": self.parallel_balance,
            "repetition_density": self.repetition_density,
            "poetic_line_ratio": self.poetic_line_ratio,
            "sentence_count": self.sentence_count,
            "word_count": self.word_count,
        }

    def headline(self) -> str:
        """A one-token headline for CLI listings: the first detected
        saj rhyme's shared stem, else ``"-"``.  Deterministic."""
        if self.saj_stems:
            return self.saj_stems[0]
        return "-"

    def carries_saj(self) -> bool:
        """True when the document carries at least one saj pair —
        evidence-backed texture, not a default."""
        return self.saj_signals > 0

    def is_rhythmic(self) -> bool:
        """True when the document reads rhythmic on the engine's own
        label (``rhythm_index >= 0.35``)."""
        return self.label == "rhythmic"


@dataclass
class RhythmCorpusReport:
    """Corpus-wide rhythm report (since 1.71.0).

    Attributes
    ----------
    texts_count:
        Number of documents in the input.
    documents:
        One :class:`RhythmDoc` per input document, in input order
        (zero drift with ``rhythm(t)`` for every carried field).
    evidenced:
        Non-blank documents — the engine measures every one of them; a
        ``rhythm_index`` of ``0.0`` is a real zero reading.
    unevidenced:
        Documents without rhythm evidence — empty or whitespace-only,
        reported as *without rhythm evidence*, never a measurement.
    total_saj_signals:
        Sum of ``saj_signals`` over the documents with evidence.
    docs_with_saj:
        Documents with evidence that carry at least one saj pair.
    mean_rhythm_index:
        Mean per-document ``rhythm_index`` over the documents **with
        evidence**; the unevidenced are excluded.  An all-unevidenced
        corpus yields ``0.0``.
    rhythm_index_std:
        Population standard deviation of the per-document rhythm
        indices over the documents with evidence.
    label_distribution:
        The aggregated per-label counts (the engine's own
        ``rhythmic`` / ``semi_rhythmic`` / ``flat`` vocabulary) over
        the documents with evidence, ranked count-descending with
        lexicographic ties.  Empty when no document carries evidence.
    dominant_saj_stems:
        The distinct saj rhymes (the engine's ``shared_stem`` strings)
        aggregated across the documents with evidence, ranked by
        corpus-wide occurrence as ``{"stem": ..., "occurrences": n}``
        entries; ties resolve to the lexicographically earlier stem;
        capped at :data:`RHYTHM_REPORT_LIMIT` entries.  Empty when no
        document carries a saj pair.
    most_rhythmic:
        Index of the evidenced document with the **highest**
        ``rhythm_index`` — the one a cadence / delivery review pays off
        on first (``None`` when no document carries evidence); ties
        resolve to the earlier index.
    least_rhythmic:
        Index of the evidenced document with the **lowest**
        ``rhythm_index`` (``None`` when no document carries evidence);
        ties resolve to the earlier index.
    rhythmic_docs:
        Count of evidenced documents whose engine label reads
        ``"rhythmic"`` (``rhythm_index >= RHYTHM_ROUTING_INDEX``).
    recommendations:
        Deterministic, actionable next steps.
    """

    texts_count: int
    documents: List[RhythmDoc] = field(default_factory=list)
    evidenced: int = 0
    unevidenced: int = 0
    total_saj_signals: int = 0
    docs_with_saj: int = 0
    mean_rhythm_index: float = 0.0
    rhythm_index_std: float = 0.0
    label_distribution: Dict[str, int] = field(default_factory=dict)
    dominant_saj_stems: List[Dict[str, Any]] = field(default_factory=list)
    most_rhythmic: Optional[int] = None
    least_rhythmic: Optional[int] = None
    rhythmic_docs: int = 0
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "texts_count": self.texts_count,
            "documents": [d.to_dict() for d in self.documents],
            "evidenced": self.evidenced,
            "unevidenced": self.unevidenced,
            "total_saj_signals": self.total_saj_signals,
            "docs_with_saj": self.docs_with_saj,
            "mean_rhythm_index": self.mean_rhythm_index,
            "rhythm_index_std": self.rhythm_index_std,
            "label_distribution": dict(self.label_distribution),
            "dominant_saj_stems": [dict(e) for e in self.dominant_saj_stems],
            "most_rhythmic": self.most_rhythmic,
            "least_rhythmic": self.least_rhythmic,
            "rhythmic_docs": self.rhythmic_docs,
            "recommendations": list(self.recommendations),
        }

    def to_json(self, *, indent: Optional[int] = 2) -> str:
        import json

        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    def summary(self) -> str:
        if self.texts_count == 0:
            return "Empty corpus."
        if self.evidenced == 0:
            return f"Rhythm: {self.texts_count} text(s) — 0 with rhythm evidence + {self.unevidenced} without."
        return (
            f"Rhythm: {self.texts_count} text(s) — {self.evidenced} with "
            f"rhythm evidence + {self.unevidenced} without; "
            f"{self.total_saj_signals} saj signal(s) over "
            f"{self.docs_with_saj} document(s); mean index "
            f"{self.mean_rhythm_index:.4f}; most rhythmic at index "
            f"{self.most_rhythmic}."
        )


class RhythmCorpusAnalyzer:
    """Corpus-wide rhythm aggregation over the rhythm engine (since 1.71.0).

    Runs the exact default rhythm engine over every document (zero
    drift with :func:`rhythm`), then aggregates the per-document
    verdicts into a corpus report: the corpus-wide ``total_saj_signals``
    over ``docs_with_saj``, the mean ``rhythm_index`` with its
    population spread over the documents with evidence, the aggregated
    ``label_distribution``, the ``dominant_saj_stems`` table of
    distinct rhymes, the most-rhythmic / least-rhythmic triage entry
    points with the earlier-index tie rule, the count of rhythmic
    documents on the engine's own label, and the honest evidenced /
    unevidenced split — a blank document is reported as *without
    rhythm evidence*, never a measurement.  Fully deterministic: the
    same corpus produces byte-identical JSON in every process.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.
    """

    def analyze(self, texts: Iterable[str]) -> RhythmCorpusReport:
        if isinstance(texts, str):
            raise InvalidTextError(
                "RhythmCorpusAnalyzer.analyze() expects an iterable of str documents, got a single str"
            )
        corpus = list(texts)
        for i, text in enumerate(corpus):
            if not isinstance(text, str):
                raise InvalidTextError(f"document at index {i} is {type(text).__name__}, expected str")

        results = [analyze_rhythm(text) for text in corpus]

        documents = [
            RhythmDoc(
                index=i,
                rhythm_index=r.rhythm_index,
                label=r.label,
                saj_signals=r.saj_signals,
                saj_stems=[pair.shared_stem for pair in r.saj_pairs],
                parallel_balance=r.parallel_balance,
                repetition_density=r.repetition_density,
                poetic_line_ratio=r.poetic_line_ratio,
                sentence_count=r.sentence_count,
                word_count=r.word_count,
            )
            for i, r in enumerate(results)
        ]

        # Evidence gate: the engine yields its zero defaults on blank
        # documents — empty or whitespace-only.  Every non-blank
        # document IS measured: a rhythm_index of 0.0 is a real zero
        # reading (a flat document), never a default.  A
        # punctuation-only document is measured too (it carries no
        # words, hence a real zero reading on every indicator).
        evidential_indices = [i for i, text in enumerate(corpus) if text.strip()]
        evidenced = len(evidential_indices)
        unevidenced = len(documents) - evidenced

        total_saj_signals = sum(documents[idx].saj_signals for idx in evidential_indices)
        docs_with_saj = sum(1 for idx in evidential_indices if documents[idx].saj_signals > 0)

        index_values = [documents[idx].rhythm_index for idx in evidential_indices]

        def _mean_and_std(values: List[float]) -> Tuple[float, float]:
            if not values:
                return 0.0, 0.0
            mean = sum(values) / len(values)
            variance = (sum((v - mean) ** 2 for v in values) / len(values)) if len(values) > 1 else 0.0
            return mean, variance**0.5

        mean_rhythm_index, rhythm_index_std = _mean_and_std(index_values)

        # Labels aggregated count-first with lexicographic ties for
        # cross-process determinism.  Zero entries are dropped.
        label_counts: Dict[str, int] = {}
        for idx in evidential_indices:
            label_counts[documents[idx].label] = label_counts.get(documents[idx].label, 0) + 1
        label_distribution = {
            label: count for label, count in sorted(label_counts.items(), key=lambda kv: (-kv[1], kv[0])) if count > 0
        }

        # Distinct saj rhymes aggregated by corpus-wide occurrence;
        # ties resolve to the lexicographically earlier stem.
        stem_counts: Dict[str, int] = {}
        for idx in evidential_indices:
            for stem in documents[idx].saj_stems:
                stem_counts[stem] = stem_counts.get(stem, 0) + 1
        dominant_saj_stems: List[Dict[str, Any]] = [
            {"stem": stem, "occurrences": count}
            for stem, count in sorted(stem_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:RHYTHM_REPORT_LIMIT]
        ]

        most_rhythmic: Optional[int] = None
        least_rhythmic: Optional[int] = None
        if evidential_indices:
            index_max = -1.0
            index_min = 2.0  # beyond the engine's [0, 1] output range
            for idx in evidential_indices:  # input order → earlier index wins ties
                value = documents[idx].rhythm_index
                if value > index_max:
                    index_max, most_rhythmic = value, idx
                if value < index_min:
                    index_min, least_rhythmic = value, idx

        rhythmic_docs = sum(1 for idx in evidential_indices if documents[idx].is_rhythmic())

        recommendations: List[str] = []
        if corpus and evidenced == 0:
            recommendations.append(
                "No rhythm evidence in any document — the texts may be empty or whitespace-only; "
                "verify with rhythm() on individual documents."
            )
        elif unevidenced > 0:
            recommendations.append(
                f"{unevidenced} document(s) carry no rhythm evidence — review them " "individually with rhythm()."
            )
        if (
            evidenced > 0
            and most_rhythmic is not None
            and len(documents) > 1
            and documents[most_rhythmic].is_rhythmic()
        ):
            doc = documents[most_rhythmic]
            recommendations.append(
                f"Document at index {most_rhythmic} is the most rhythmic (rhythm index {doc.rhythm_index:.4f}, "
                f"{doc.saj_signals} saj signal(s)) — route it to the cadence / delivery review first: "
                "verify its saj pairs with rhythm()."
            )
        if evidenced > 0 and len(documents) > 1 and dominant_saj_stems:
            top_stem = dominant_saj_stems[0]["stem"]
            top_count = dominant_saj_stems[0]["occurrences"]
            if top_count >= 2:
                recommendations.append(
                    f"The saj rhyme '{top_stem}' fires {top_count} time(s) across the corpus — "
                    "if it is a deliberate cadence signature, decide an editorial policy before re-ingesting."
                )
        if evidenced > 0 and len(documents) > 1 and total_saj_signals == 0:
            recommendations.append(
                "The corpus carries no saj — a saj-free collection confirmed; keep "
                "rhythm() in the pipeline for future intakes."
            )
        if evidenced > 0 and len(documents) > 1 and rhythmic_docs >= 2:
            recommendations.append(
                f"{rhythmic_docs} document(s) read rhythmic (index >= 0.35) — check "
                "delivery / performance fit before publication."
            )

        return RhythmCorpusReport(
            texts_count=len(corpus),
            documents=documents,
            evidenced=evidenced,
            unevidenced=unevidenced,
            total_saj_signals=total_saj_signals,
            docs_with_saj=docs_with_saj,
            mean_rhythm_index=round(mean_rhythm_index, 4),
            rhythm_index_std=round(rhythm_index_std, 4),
            label_distribution=label_distribution,
            dominant_saj_stems=dominant_saj_stems,
            most_rhythmic=most_rhythmic,
            least_rhythmic=least_rhythmic,
            rhythmic_docs=rhythmic_docs,
            recommendations=recommendations,
        )


def analyze_corpus_rhythm(texts: Iterable[str]) -> RhythmCorpusReport:
    """One-call corpus rhythm — thin wrapper over :class:`RhythmCorpusAnalyzer`.

    Example
    -------
    >>> report = analyze_corpus_rhythm(
    ...     ["الفهم نفع، والعلم منفعه.", "العلم نور والعمل ثمرة النجاح."]
    ... )
    >>> report.texts_count
    2
    >>> report.unevidenced
    0
    """
    return RhythmCorpusAnalyzer().analyze(texts)


__all__ = [
    "RHYTHM_REPORT_LIMIT",
    "RHYTHM_ROUTING_INDEX",
    "RhythmCorpusAnalyzer",
    "RhythmCorpusReport",
    "RhythmDoc",
    "analyze_corpus_rhythm",
]
