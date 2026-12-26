"""Corpus-wide root-derivation aggregation (since 1.67.0).

One engine that answers, in a single pass, the question every language
desk, editorial pipeline and pre-publication gate asks about an
incoming Arabic collection: **which documents derive their vocabulary
richly from distinct trilateral roots, how much derivation texture the
corpus carries overall, and which documents read templated or
boilerplate?**

The engine reuses the exact root-density analyzer the library has
always exposed — :class:`~aranorm.analysis.root_density_analyzer.RootDensityAnalyzer`
over the deterministic pattern-matching root extractor embedded in
:mod:`aranorm.utils.root_extractor` — with zero drift: the
per-document verdicts inside the report agree field-for-field with
``roots(t)`` / ``analyze_root_density(t).to_dict()`` for every
document.  On top of the per-document evidence the engine adds the
corpus aggregates the single-text surface never computed as one
report: the corpus-wide distinct-root vocabulary, the mean
``unique_roots`` / ``hapax_ratio`` / ``diversity_index`` with their
population spreads over the documents with evidence, the dominant
roots ranked by corpus-wide occurrence, the aggregated
``label_distribution``, the richest / most-repetitive triage entry
points with the earlier-index tie rule, and the honest evidenced /
unevidenced split — the gate is engine-native: the analyzer returns
its zero-content default when fewer than :data:`ROOT_MIN_WORDS`
content tokens are examined, so a document below that gate (empty,
stop-words-only, digit-only or Latin-only) is covered by
``unevidenced``, never a measurement.

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Documents keep input order and the same
corpus produces byte-identical JSON in every process.

Example
-------
>>> from aranorm.analysis.root_corpus import analyze_corpus_roots
>>> report = analyze_corpus_roots(
...     ["يكتب الكاتب كتاباً ويقرأ القارئ قراءة", "العلم نور والعمل ثمرة النجاح"]
... )
>>> report.texts_count
2
>>> report.evidenced
2
>>> report.corpus_unique_roots >= 6
True
"""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple

from aranorm.analysis.root_density_analyzer import (
    _SKIP_TOKENS,
    _WORD_RE,
    _strip_article,
    _strip_prefixes,
    RootDensityAnalyzer,
    RootDensityResult,
)
from aranorm.exceptions import InvalidTextError
from aranorm.utils.root_extractor import extract_root

#: The dominant-roots cap (occurrence-ranked).
ROOT_REPORT_LIMIT = 10

#: The engine-native evidence gate: ``RootDensityAnalyzer.analyze()``
#: returns its zero-content default when fewer than ``minimum_words``
#: (default 3) content tokens are examined.  A document below the gate
#: is reported *without root-derivation evidence*, never a measurement.
ROOT_MIN_WORDS = RootDensityAnalyzer().minimum_words

#: The "templated vocabulary" routing gate — a diversity index below the
#: engine's own sparse threshold routes the most-repetitive document to a
#: boilerplate inspection.
REPETITIVE_DIVERSITY_THRESHOLD = RootDensityAnalyzer().root_sparse_threshold

#: The analyzer's three labels in canonical richness order.
ROOT_LABEL_ORDER = ("root_rich", "moderate", "sparse")


def _root_occurrences(text: str) -> Counter:
    """The exact root-occurrence stream behind :meth:`RootDensityAnalyzer.analyze`.

    Replays the engine's token pipeline — the same token regex, the same
    skip list, the same length and Arabic-letter guards, the same
    prefix/article stripping and the same deterministic
    :func:`extract_root` — so the corpus occurrence table and the
    per-document ``unique_roots`` / ``top_root`` can never disagree.
    """
    tokens = [
        token
        for token in _WORD_RE.findall(text)
        if token not in _SKIP_TOKENS and len(token) >= 3 and re.search(r"[\u0621-\u064A]", token)
    ]
    occurrences: Counter = Counter()
    for token in tokens:
        root = extract_root(_strip_article(_strip_prefixes(token)))
        if root:
            occurrences[root] += 1
    return occurrences


@dataclass
class RootDoc:
    """Per-document root-derivation verdict inside a :class:`RootCorpusReport`.

    Carries every :meth:`RootDensityResult.to_dict` field (zero drift
    with :func:`roots` for every field it carries).  The report is
    position-addressed, not text-addressed — same doctrine as
    :class:`~aranorm.analysis.loanword_corpus.LoanwordDoc`.
    """

    index: int  # position of the document in the input
    root_count: int
    unique_roots: int
    hapax_ratio: float
    top_root: Optional[Dict[str, Any]]
    diversity_index: float
    label: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "root_count": self.root_count,
            "unique_roots": self.unique_roots,
            "hapax_ratio": round(self.hapax_ratio, 4),
            "top_root": dict(self.top_root) if self.top_root is not None else None,
            "diversity_index": round(self.diversity_index, 4),
            "label": self.label,
        }

    def headline(self) -> str:
        """A one-token headline for CLI listings: the document's top
        root, else ``"-"``.  Deterministic."""
        if self.top_root is not None:
            return str(self.top_root["root"])
        return "-"


@dataclass
class RootCorpusReport:
    """Corpus-wide root-derivation report (since 1.67.0).

    Attributes
    ----------
    texts_count:
        Number of documents in the input.
    documents:
        One :class:`RootDoc` per input document, in input order
        (zero drift with ``roots(t)`` for every carried field).
    evidenced:
        Documents with root-derivation evidence (at least
        :data:`ROOT_MIN_WORDS` content tokens examined by the engine).
    unevidenced:
        Documents without root-derivation evidence — empty,
        whitespace-only, stop-words-only, digit-only or Latin-only
        documents below the engine's gate, reported as *without
        root-derivation evidence*, never a measurement.
    total_examined:
        Sum of ``root_count`` (the engine's examined content tokens)
        over the documents with evidence.
    corpus_unique_roots:
        Number of distinct roots extracted across the documents with
        evidence — the corpus-wide derivation vocabulary.
    mean_unique_roots:
        Mean per-document ``unique_roots`` over the documents with
        evidence; the unevidenced are excluded (their ``0`` is the
        engine's zero-content default, not a measurement).  An
        all-unevidenced corpus yields ``0.0``.
    unique_roots_std:
        Population standard deviation of the per-document
        ``unique_roots`` over the documents with evidence.
    mean_hapax_ratio:
        Mean ``hapax_ratio`` over the documents with evidence.
    hapax_ratio_std:
        Population standard deviation of the hapax ratios over the
        documents with evidence.
    mean_diversity:
        Mean ``diversity_index`` over the documents with evidence.
    diversity_std:
        Population standard deviation of the diversity indices over
        the documents with evidence.
    dominant_roots:
        The distinct roots aggregated across the documents with
        evidence, ranked by corpus-wide occurrence count, each entry
        carrying ``root``, ``occurrences`` and ``documents`` (how many
        evidenced documents carry the root); ties resolve to the
        lexicographically earlier root; capped at
        :data:`ROOT_REPORT_LIMIT` entries.  Empty when no document
        carries root evidence.
    label_distribution:
        The aggregated ``label`` counts over the documents with
        evidence in canonical richness order (``root_rich`` /
        ``moderate`` / ``sparse``), always summing to ``evidenced``;
        labels absent from the corpus are omitted.
    richest:
        Index of the evidenced document with the **highest**
        ``diversity_index`` — the one whose derivation texture reads
        literary (``None`` when no document carries evidence); ties
        resolve to the earlier index.
    most_repetitive:
        Index of the evidenced document with the **lowest**
        ``diversity_index`` (``None`` when no document carries
        evidence); ties resolve to the earlier index.
    recommendations:
        Deterministic, actionable next steps.
    """

    texts_count: int
    documents: List[RootDoc] = field(default_factory=list)
    evidenced: int = 0
    unevidenced: int = 0
    total_examined: int = 0
    corpus_unique_roots: int = 0
    mean_unique_roots: float = 0.0
    unique_roots_std: float = 0.0
    mean_hapax_ratio: float = 0.0
    hapax_ratio_std: float = 0.0
    mean_diversity: float = 0.0
    diversity_std: float = 0.0
    dominant_roots: List[Dict[str, Any]] = field(default_factory=list)
    label_distribution: Dict[str, int] = field(default_factory=dict)
    richest: Optional[int] = None
    most_repetitive: Optional[int] = None
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "texts_count": self.texts_count,
            "documents": [d.to_dict() for d in self.documents],
            "evidenced": self.evidenced,
            "unevidenced": self.unevidenced,
            "total_examined": self.total_examined,
            "corpus_unique_roots": self.corpus_unique_roots,
            "mean_unique_roots": self.mean_unique_roots,
            "unique_roots_std": self.unique_roots_std,
            "mean_hapax_ratio": self.mean_hapax_ratio,
            "hapax_ratio_std": self.hapax_ratio_std,
            "mean_diversity": self.mean_diversity,
            "diversity_std": self.diversity_std,
            "dominant_roots": [dict(entry) for entry in self.dominant_roots],
            "label_distribution": dict(self.label_distribution),
            "richest": self.richest,
            "most_repetitive": self.most_repetitive,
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
                f"Roots: {self.texts_count} text(s) — 0 with root-derivation " f"evidence + {self.unevidenced} without."
            )
        return (
            f"Roots: {self.texts_count} text(s) — {self.evidenced} with "
            f"root-derivation evidence + {self.unevidenced} without; "
            f"{self.corpus_unique_roots} distinct roots; mean diversity "
            f"{self.mean_diversity:.4f}; richest at index {self.richest}."
        )


class RootCorpusAnalyzer:
    """Corpus-wide root-derivation aggregation over
    :class:`RootDensityAnalyzer` (since 1.67.0).

    Runs the exact default root-density analyzer over every document
    (zero drift with :func:`roots`), then aggregates the per-document
    verdicts into a corpus report: the corpus-wide distinct-root
    vocabulary, the mean ``unique_roots`` / ``hapax_ratio`` /
    ``diversity_index`` with their population spreads over the
    documents with evidence, the dominant roots by corpus-wide
    occurrence, the aggregated label distribution, the richest /
    most-repetitive triage entry points with the earlier-index tie
    rule, and the honest evidenced / unevidenced split — a document
    below the engine's :data:`ROOT_MIN_WORDS` gate is reported as
    *without root-derivation evidence*, never a measurement.  Fully
    deterministic: the same corpus produces byte-identical JSON in
    every process.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.
    """

    def analyze(self, texts: Iterable[str]) -> RootCorpusReport:
        if isinstance(texts, str):
            raise InvalidTextError(
                "RootCorpusAnalyzer.analyze() expects an iterable of str documents, got a single str"
            )
        corpus = list(texts)
        for i, text in enumerate(corpus):
            if not isinstance(text, str):
                raise InvalidTextError(f"document at index {i} is {type(text).__name__}, expected str")

        engine = RootDensityAnalyzer()
        results: List[RootDensityResult] = [engine.analyze(text) for text in corpus]

        documents = [
            RootDoc(
                index=i,
                root_count=r.root_count,
                unique_roots=r.unique_roots,
                hapax_ratio=r.hapax_ratio,
                top_root=dict(r.top_root) if r.top_root is not None else None,
                diversity_index=r.diversity_index,
                label=r.label,
            )
            for i, r in enumerate(results)
        ]

        # Evidence gate: the analyzer returns its zero-content default
        # when fewer than minimum_words content tokens are examined —
        # a document below the gate carries no derivation evidence.
        # Digit-only and Latin-only documents are covered too: their
        # tokens fail the engine's Arabic-letter guard, so root_count
        # stays below the gate.
        evidential_indices = [i for i, doc in enumerate(documents) if doc.root_count >= ROOT_MIN_WORDS]
        evidenced = len(evidential_indices)
        unevidenced = len(documents) - evidenced

        total_examined = sum(documents[idx].root_count for idx in evidential_indices)

        # The root-occurrence stream behind the corpus table — the exact
        # engine pipeline, replayed with the engine's own helpers.
        occurrence_counts: Counter = Counter()
        doc_freq: Dict[str, int] = {}
        for idx in evidential_indices:
            occurrences = _root_occurrences(corpus[idx])
            if not occurrences:
                continue
            for root, count in occurrences.items():
                occurrence_counts[root] += count
                doc_freq[root] = doc_freq.get(root, 0) + 1
        corpus_unique_roots = len(occurrence_counts)

        dominant_roots = [
            {"root": root, "occurrences": occurrence_counts[root], "documents": doc_freq[root]}
            for root in sorted(occurrence_counts, key=lambda r: (-occurrence_counts[r], r))[:ROOT_REPORT_LIMIT]
        ]

        unique_roots_values = [documents[idx].unique_roots for idx in evidential_indices]
        hapax_values = [documents[idx].hapax_ratio for idx in evidential_indices]
        diversity_values = [documents[idx].diversity_index for idx in evidential_indices]

        def _mean_and_std(values: List[Any]) -> Tuple[float, float]:
            if not values:
                return 0.0, 0.0
            mean = sum(values) / len(values)
            variance = (sum((v - mean) ** 2 for v in values) / len(values)) if len(values) > 1 else 0.0
            return mean, variance**0.5

        mean_unique_roots, unique_roots_std = _mean_and_std(unique_roots_values)
        mean_hapax_ratio, hapax_ratio_std = _mean_and_std(hapax_values)
        mean_diversity, diversity_std = _mean_and_std(diversity_values)

        label_distribution: Dict[str, int] = {}
        for idx in evidential_indices:
            label = documents[idx].label
            label_distribution[label] = label_distribution.get(label, 0) + 1
        label_distribution = {
            label: label_distribution[label] for label in ROOT_LABEL_ORDER if label in label_distribution
        }

        richest: Optional[int] = None
        most_repetitive: Optional[int] = None
        if evidential_indices:
            diversity_max = -1.0
            diversity_min = 2.0  # the index is in [0, 1]; 2 is never reached
            for idx in evidential_indices:  # input order → earlier index wins ties
                diversity = documents[idx].diversity_index
                if diversity > diversity_max:
                    diversity_max, richest = diversity, idx
                if diversity < diversity_min:
                    diversity_min, most_repetitive = diversity, idx

        recommendations: List[str] = []
        if corpus and evidenced == 0:
            recommendations.append(
                "No root-derivation evidence in any document — the texts may be empty, tokenless or "
                "below the engine's 3-word gate; verify with roots() on individual documents."
            )
        elif unevidenced > 0:
            recommendations.append(
                f"{unevidenced} document(s) carry no root-derivation evidence — review them "
                "individually with roots()."
            )
        if evidenced > 0 and richest is not None and len(documents) > 1:
            doc = documents[richest]
            recommendations.append(
                f"Document at index {richest} is the most root-rich (diversity {doc.diversity_index:.2f}) "
                "— the corpus' literary breadth lives there; its top root is the entry point."
            )
        if (
            evidenced > 0
            and most_repetitive is not None
            and len(documents) > 1
            and documents[most_repetitive].diversity_index < REPETITIVE_DIVERSITY_THRESHOLD
        ):
            doc = documents[most_repetitive]
            recommendations.append(
                f"Document at index {most_repetitive} reads templated (diversity {doc.diversity_index:.2f}, "
                f"label {doc.label}) — inspect its repeated derivational family first."
            )
        if evidenced > 0 and len(documents) > 1 and dominant_roots:
            top = dominant_roots[0]
            if top["occurrences"] >= 2:
                recommendations.append(
                    f"Root \"{top['root']}\" drives {top['occurrences']} occurrence(s) across "
                    f"{top['documents']} document(s) — inspect whether the derivational family is "
                    "intended or a phrasing habit."
                )
        if evidenced > 0 and len(documents) > 1 and mean_diversity >= engine.root_diversity_threshold:
            recommendations.append(
                f"The corpus leans root-rich (mean diversity {mean_diversity:.4f}) — treat the "
                "derivation texture as publication-grade; keep the per-document verdicts for audit."
            )

        return RootCorpusReport(
            texts_count=len(corpus),
            documents=documents,
            evidenced=evidenced,
            unevidenced=unevidenced,
            total_examined=total_examined,
            corpus_unique_roots=corpus_unique_roots,
            mean_unique_roots=round(mean_unique_roots, 4),
            unique_roots_std=round(unique_roots_std, 4),
            mean_hapax_ratio=round(mean_hapax_ratio, 4),
            hapax_ratio_std=round(hapax_ratio_std, 4),
            mean_diversity=round(mean_diversity, 4),
            diversity_std=round(diversity_std, 4),
            dominant_roots=dominant_roots,
            label_distribution=label_distribution,
            richest=richest,
            most_repetitive=most_repetitive,
            recommendations=recommendations,
        )


def analyze_corpus_roots(texts: Iterable[str]) -> RootCorpusReport:
    """One-call corpus roots — thin wrapper over :class:`RootCorpusAnalyzer`.

    Example
    -------
    >>> report = analyze_corpus_roots(
    ...     ["يكتب الكاتب كتاباً", "العلم نور والعمل ثمرة النجاح"]
    ... )
    >>> report.texts_count
    2
    >>> report.unevidenced
    0
    """
    return RootCorpusAnalyzer().analyze(texts)


__all__ = [
    "REPETITIVE_DIVERSITY_THRESHOLD",
    "ROOT_LABEL_ORDER",
    "ROOT_MIN_WORDS",
    "ROOT_REPORT_LIMIT",
    "RootCorpusAnalyzer",
    "RootCorpusReport",
    "RootDoc",
    "analyze_corpus_roots",
]
