"""Corpus-wide loanword / Latin-fragment aggregation (since 1.66.0).

One engine that answers, in a single pass, the question every language
desk, orthography pipeline and pre-publication gate asks about an
incoming Arabic collection: **which documents lean on Arabicised
loanwords or Latin-script insertions, how much foreign-vocabulary
pressure does the corpus carry, and which documents need a
transliteration / replacement pass first?**

The engine reuses the exact rule-based loanword detector the library
has always exposed — :class:`~aranorm.analysis.loanword_analyzer.LoanwordAnalyzer`
over its curated Arabicised-loan dictionary and its Latin-run scanner —
with zero drift: the per-document verdicts inside the report agree
field-for-field with ``loans(t)`` / ``analyze_loanwords(t).to_dict()``
for every document (the engine result carries no echoed text, so the
report carries **every** field; the offset spans stay source-true:
``text[span.start:span.end] == span.text``).  On top of the
per-document evidence the engine adds the corpus aggregates the
single-text surface never computed as one report: the corpus-wide
``foreign_load`` (total transliterated-loan hits + total Latin
fragments / total tokens over the documents with evidence — the
length-weighted counterpart of the per-document ``foreign_density``),
the mean ``loanword_ratio`` / ``latin_ratio`` / ``foreign_density``
with their population spreads over the documents with evidence, the
total token / loanword / Latin-fragment counts, the dominant loanwords
(deduplicated to their canonical dictionary form) and dominant Latin
fragments ranked by corpus-wide occurrence, the aggregated
``label_distribution`` over the engine's three labels, the
most-foreign / purest triage entry points with the earlier-index tie
rule, and the honest evidenced / unevidenced split — the gate is
engine-native: the ratios' denominator is the engine's own token
stream (Arabic words, Latin words and digit runs), so a document
without a single token (empty, whitespace-only or punctuation-only) is
covered by ``unevidenced``, while digit-only and Latin-only documents
ARE measured — their tokens genuinely enter the detector (a Latin-only
document earns a real, high ``latin_ratio``; a digit-only document
earns a real zero reading), so their labels are measurements, never a
default.

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Documents keep input order and the same
corpus produces byte-identical JSON in every process.

Example
-------
>>> from aranorm.analysis.loanword_corpus import analyze_corpus_loanwords
>>> report = analyze_corpus_loanwords(
...     ["اتصل بي على التليفون والراديو", "العلم نور والعمل ثمرة النجاح"]
... )
>>> report.texts_count
2
>>> report.evidenced
2
>>> report.total_loanwords
2
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple

from aranorm.analysis.loanword_analyzer import (
    _LOAN_MAP,
    _normalise_token,
    _strip_attached_prefixes,
    LoanwordAnalyzer,
    LoanwordResult,
    LoanwordSpan,
)
from aranorm.exceptions import InvalidTextError
from aranorm.utils.constants import CLEAN_CORPUS_THRESHOLD

LOANWORD_REPORT_LIMIT = 10  # dominant_loanwords / dominant_latin cap (occurrence-ranked)
FOREIGN_DOC_THRESHOLD = 0.15  # per-document "most foreign" routing gate (the engine's declared heavy-load value)
# CLEAN_CORPUS_THRESHOLD lives in aranorm.utils.constants (shared with the
# 1.64.0 spelling corpus gate and the 1.65.0 filler corpus gate) and is
# re-exported here for path stability.

#: The engine's three labels in canonical severity order.
LOANWORD_LABEL_ORDER = ("pure_arabic", "loanwords", "mixed")


def _canonical_loan(surface: str) -> str:
    """The canonical dictionary form behind a matched loanword surface.

    The engine matches through a normalisation pipeline (diacritics
    stripped, hamza removed, alef variants unified, attached prefixes
    peeled); the corpus aggregate groups hits by the same canonical
    form, falling back to the normalised surface for dictionary shapes
    the lookup cannot round-trip.
    """
    normalised = _normalise_token(_strip_attached_prefixes(surface))
    return _LOAN_MAP.get(normalised, normalised)


@dataclass
class LoanwordDoc:
    """Per-document loanword verdict inside a :class:`LoanwordCorpusReport`.

    Carries every :meth:`LoanwordResult.to_dict` field (zero drift with
    :func:`loans` for every field it carries — the engine result has no
    echoed text, so nothing is dropped; the report is position-addressed,
    not text-addressed — same doctrine as
    :class:`~aranorm.analysis.filler_corpus.FillerDoc`).  The offset
    spans stay source-true: ``text[span.start:span.end] == span.text``
    holds for every carried span.
    """

    index: int  # position of the document in the input
    loanword_spans: List[LoanwordSpan]
    latin_spans: List[LoanwordSpan]
    loanword_count: int
    latin_count: int
    loanword_ratio: float
    latin_ratio: float
    foreign_density: float
    spans: List[LoanwordSpan]
    samples: List[str]
    word_count: int
    label: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "loanword_spans": [span.to_dict() for span in self.loanword_spans],
            "latin_spans": [span.to_dict() for span in self.latin_spans],
            "loanword_count": self.loanword_count,
            "latin_count": self.latin_count,
            "loanword_ratio": round(self.loanword_ratio, 4),
            "latin_ratio": round(self.latin_ratio, 4),
            "foreign_density": round(self.foreign_density, 4),
            "spans": [span.to_dict() for span in self.spans],
            "samples": list(self.samples),
            "word_count": self.word_count,
            "label": self.label,
        }

    def label_headline(self) -> str:
        """A one-token headline for CLI listings: the first matched
        loanword, else the first Latin fragment, else ``"-"``.
        Deterministic."""
        if self.loanword_spans:
            return self.loanword_spans[0].text
        if self.latin_spans:
            return self.latin_spans[0].text
        return "-"


@dataclass
class LoanwordCorpusReport:
    """Corpus-wide loanword / Latin-fragment report (since 1.66.0).

    Attributes
    ----------
    texts_count:
        Number of documents in the input.
    documents:
        One :class:`LoanwordDoc` per input document, in input order
        (zero drift with ``loans(t)`` for every carried field).
    evidenced:
        Documents with foreign-vocabulary evidence (at least one token
        in the engine's stream — an Arabic word, a Latin word or a
        digit run).
    unevidenced:
        Documents without foreign-vocabulary evidence — empty,
        whitespace-only or punctuation-only (no token at all), reported
        as *without foreign-vocabulary evidence*, never a measurement.
    total_words:
        Sum of ``word_count`` over the documents with evidence.
    total_loanwords:
        Sum of ``loanword_count`` over the documents with evidence.
    total_latin:
        Sum of ``latin_count`` over the documents with evidence.
    foreign_load:
        The corpus-wide foreign-vocabulary load:
        ``(total_loanwords + total_latin) / total_words`` over the
        documents with evidence — the length-weighted counterpart of
        the per-document ``foreign_density``, so long documents weigh
        proportionally.  ``0.0`` when no document carries evidence or
        no token is foreign.
    mean_loanword_ratio:
        Mean ``loanword_ratio`` over the documents **with evidence**;
        the unevidenced are excluded (their ``0.0`` is the engine's
        zero-content default, not a measurement).  An all-unevidenced
        corpus yields ``0.0``.
    loanword_ratio_std:
        Population standard deviation of the loanword ratios over the
        documents with evidence.
    mean_latin_ratio:
        Mean ``latin_ratio`` over the documents with evidence.
    latin_ratio_std:
        Population standard deviation of the Latin ratios over the
        documents with evidence.
    mean_foreign_density:
        Mean ``foreign_density`` over the documents with evidence.
    foreign_density_std:
        Population standard deviation of the foreign densities over the
        documents with evidence.
    dominant_loanwords:
        The distinct Arabicised loanwords aggregated across the
        documents with evidence by their canonical dictionary form (the
        same normalisation the matcher runs), ranked by corpus-wide
        occurrence count; ties resolve to the lexicographically earlier
        form; capped at :data:`LOANWORD_REPORT_LIMIT` entries.  Empty
        when no document carries a transliterated loan.
    dominant_latin:
        The distinct Latin fragments aggregated across the documents
        with evidence by their lowercased surface, ranked by corpus-wide
        occurrence count; ties resolve to the lexicographically earlier
        fragment; capped at :data:`LOANWORD_REPORT_LIMIT` entries.
        Empty when no document carries a Latin fragment.
    label_distribution:
        The aggregated ``label`` counts over the documents with evidence
        in canonical severity order (``pure_arabic`` / ``loanwords`` /
        ``mixed``), always summing to ``evidenced``; labels absent from
        the corpus are omitted.
    most_foreign:
        Index of the evidenced document with the **highest**
        ``foreign_density`` — the one a transliteration / replacement
        pass pays off on first (``None`` when no document carries
        evidence); ties resolve to the earlier index.
    purest:
        Index of the evidenced document with the **lowest**
        ``foreign_density`` (``None`` when no document carries
        evidence); ties resolve to the earlier index.
    recommendations:
        Deterministic, actionable next steps.
    """

    texts_count: int
    documents: List[LoanwordDoc] = field(default_factory=list)
    evidenced: int = 0
    unevidenced: int = 0
    total_words: int = 0
    total_loanwords: int = 0
    total_latin: int = 0
    foreign_load: float = 0.0
    mean_loanword_ratio: float = 0.0
    loanword_ratio_std: float = 0.0
    mean_latin_ratio: float = 0.0
    latin_ratio_std: float = 0.0
    mean_foreign_density: float = 0.0
    foreign_density_std: float = 0.0
    dominant_loanwords: List[str] = field(default_factory=list)
    dominant_latin: List[str] = field(default_factory=list)
    label_distribution: Dict[str, int] = field(default_factory=dict)
    most_foreign: Optional[int] = None
    purest: Optional[int] = None
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "texts_count": self.texts_count,
            "documents": [d.to_dict() for d in self.documents],
            "evidenced": self.evidenced,
            "unevidenced": self.unevidenced,
            "total_words": self.total_words,
            "total_loanwords": self.total_loanwords,
            "total_latin": self.total_latin,
            "foreign_load": self.foreign_load,
            "mean_loanword_ratio": self.mean_loanword_ratio,
            "loanword_ratio_std": self.loanword_ratio_std,
            "mean_latin_ratio": self.mean_latin_ratio,
            "latin_ratio_std": self.latin_ratio_std,
            "mean_foreign_density": self.mean_foreign_density,
            "foreign_density_std": self.foreign_density_std,
            "dominant_loanwords": list(self.dominant_loanwords),
            "dominant_latin": list(self.dominant_latin),
            "label_distribution": dict(self.label_distribution),
            "most_foreign": self.most_foreign,
            "purest": self.purest,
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
                f"Loanwords: {self.texts_count} text(s) — 0 with foreign-vocabulary "
                f"evidence + {self.unevidenced} without."
            )
        return (
            f"Loanwords: {self.texts_count} text(s) — {self.evidenced} with "
            f"foreign-vocabulary evidence + {self.unevidenced} without; foreign load "
            f"{self.foreign_load:.4f}; most foreign at index {self.most_foreign}."
        )


class LoanwordCorpusAnalyzer:
    """Corpus-wide loanword detection over :class:`LoanwordAnalyzer` (since 1.66.0).

    Runs the exact default loanword detector over every document (zero
    drift with :func:`loans`), then aggregates the per-document
    verdicts into a corpus report: the corpus-wide ``foreign_load``, the
    mean ratios with their population spreads over the documents with
    evidence, the total token / loanword / Latin-fragment counts, the
    dominant loanwords and Latin fragments by corpus-wide occurrence,
    the aggregated label distribution, the most-foreign / purest triage
    entry points with the earlier-index tie rule, and the honest
    evidenced / unevidenced split — a document without a single token is
    reported as *without foreign-vocabulary evidence*, never a
    measurement.  Fully deterministic: the same corpus produces
    byte-identical JSON in every process.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.
    """

    def analyze(self, texts: Iterable[str]) -> LoanwordCorpusReport:
        if isinstance(texts, str):
            raise InvalidTextError(
                "LoanwordCorpusAnalyzer.analyze() expects an iterable of str documents, got a single str"
            )
        corpus = list(texts)
        for i, text in enumerate(corpus):
            if not isinstance(text, str):
                raise InvalidTextError(f"document at index {i} is {type(text).__name__}, expected str")

        engine = LoanwordAnalyzer()
        results: List[LoanwordResult] = [engine.analyze(text) for text in corpus]

        documents = [
            LoanwordDoc(
                index=i,
                loanword_spans=[s for s in r.spans if s.category == "transliterated_loan"],
                latin_spans=[s for s in r.spans if s.category == "latin_fragment"],
                loanword_count=r.loanword_count,
                latin_count=r.latin_count,
                loanword_ratio=r.loanword_ratio,
                latin_ratio=r.latin_ratio,
                foreign_density=r.foreign_density,
                spans=list(r.spans),
                samples=list(r.samples),
                word_count=r.word_count,
                label=r.label,
            )
            for i, r in enumerate(results)
        ]

        # Evidence gate: the ratios' denominator is the engine's own
        # token stream — a document without a single token (empty,
        # whitespace-only or punctuation-only) yields the engine's
        # zero-content defaults, not a measurement.  Digit-only and
        # Latin-only documents ARE measured: their tokens genuinely
        # enter the detector, so their ratios are real readings.
        evidential_indices = [i for i, doc in enumerate(documents) if doc.word_count > 0]
        evidenced = len(evidential_indices)
        unevidenced = len(documents) - evidenced

        total_words = sum(documents[idx].word_count for idx in evidential_indices)
        total_loanwords = sum(documents[idx].loanword_count for idx in evidential_indices)
        total_latin = sum(documents[idx].latin_count for idx in evidential_indices)
        foreign_load = round((total_loanwords + total_latin) / total_words, 4) if total_words else 0.0

        loanword_ratios = [documents[idx].loanword_ratio for idx in evidential_indices]
        latin_ratios = [documents[idx].latin_ratio for idx in evidential_indices]
        foreign_densities = [documents[idx].foreign_density for idx in evidential_indices]

        def _mean_and_std(values: List[float]) -> Tuple[float, float]:
            if not values:
                return 0.0, 0.0
            mean = sum(values) / len(values)
            variance = (sum((v - mean) ** 2 for v in values) / len(values)) if len(values) > 1 else 0.0
            return mean, variance**0.5

        mean_loanword_ratio, loanword_ratio_std = _mean_and_std(loanword_ratios)
        mean_latin_ratio, latin_ratio_std = _mean_and_std(latin_ratios)
        mean_foreign_density, foreign_density_std = _mean_and_std(foreign_densities)

        # Distinct loanwords aggregated by corpus-wide occurrence over
        # the canonical dictionary form; Latin fragments over the
        # lowercased surface.
        loanword_counts: Dict[str, int] = {}
        for idx in evidential_indices:
            for span in documents[idx].loanword_spans:
                canonical = _canonical_loan(span.text)
                loanword_counts[canonical] = loanword_counts.get(canonical, 0) + 1
        dominant_loanwords = [
            form for form, _ in sorted(loanword_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:LOANWORD_REPORT_LIMIT]
        ]

        latin_counts: Dict[str, int] = {}
        for idx in evidential_indices:
            for span in documents[idx].latin_spans:
                fragment = span.text.lower()
                latin_counts[fragment] = latin_counts.get(fragment, 0) + 1
        dominant_latin = [
            frag for frag, _ in sorted(latin_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:LOANWORD_REPORT_LIMIT]
        ]

        label_distribution: Dict[str, int] = {}
        for idx in evidential_indices:
            label = documents[idx].label
            label_distribution[label] = label_distribution.get(label, 0) + 1
        label_distribution = {
            label: label_distribution[label] for label in LOANWORD_LABEL_ORDER if label in label_distribution
        }

        most_foreign: Optional[int] = None
        purest: Optional[int] = None
        if evidential_indices:
            foreign_max = -1.0
            foreign_min = 3.0  # the ratio is in [0, 1]; 3 is never reached
            for idx in evidential_indices:  # input order → earlier index wins ties
                density = documents[idx].foreign_density
                if density > foreign_max:
                    foreign_max, most_foreign = density, idx
                if density < foreign_min:
                    foreign_min, purest = density, idx

        recommendations: List[str] = []
        if corpus and evidenced == 0:
            recommendations.append(
                "No foreign-vocabulary evidence in any document — the texts may be empty or tokenless; "
                "verify with loans() on individual documents."
            )
        elif unevidenced > 0:
            recommendations.append(
                f"{unevidenced} document(s) carry no foreign-vocabulary evidence — review them "
                "individually with loans()."
            )
        if (
            evidenced > 0
            and most_foreign is not None
            and len(documents) > 1
            and documents[most_foreign].foreign_density >= FOREIGN_DOC_THRESHOLD
        ):
            doc = documents[most_foreign]
            recommendations.append(
                f"Document at index {most_foreign} is the most foreign-laden (foreign density "
                f"{doc.foreign_density:.2f}) — review its Arabicised loanwords and Latin fragments "
                "first; its spans are the audit trail."
            )
        if evidenced > 0 and len(documents) > 1 and dominant_loanwords:
            top_form = dominant_loanwords[0]
            top_count = loanword_counts[top_form]
            if top_count >= 2:
                recommendations.append(
                    f'"{top_form}" appears {top_count} time(s) across the corpus — '
                    "if the Arabicised borrowing is systematic, transliterate or replace it "
                    "at the source before re-ingesting."
                )
        if evidenced > 0 and len(documents) > 1 and dominant_latin:
            top_fragment = dominant_latin[0]
            top_count = latin_counts[top_fragment]
            if top_count >= 2:
                recommendations.append(
                    f'"{top_fragment}" appears {top_count} time(s) across the corpus — '
                    "if the Latin insertion is systematic, decide a fixed rendering "
                    "at the source before re-ingesting."
                )
        if evidenced > 0 and len(documents) > 1 and foreign_load <= CLEAN_CORPUS_THRESHOLD:
            recommendations.append(
                "The corpus is already pure Arabic (foreign load "
                f"{foreign_load:.4f}) — treat it as publication-ready; keep the per-document "
                "spans for audit purposes."
            )

        return LoanwordCorpusReport(
            texts_count=len(corpus),
            documents=documents,
            evidenced=evidenced,
            unevidenced=unevidenced,
            total_words=total_words,
            total_loanwords=total_loanwords,
            total_latin=total_latin,
            foreign_load=foreign_load,
            mean_loanword_ratio=round(mean_loanword_ratio, 4),
            loanword_ratio_std=round(loanword_ratio_std, 4),
            mean_latin_ratio=round(mean_latin_ratio, 4),
            latin_ratio_std=round(latin_ratio_std, 4),
            mean_foreign_density=round(mean_foreign_density, 4),
            foreign_density_std=round(foreign_density_std, 4),
            dominant_loanwords=dominant_loanwords,
            dominant_latin=dominant_latin,
            label_distribution=label_distribution,
            most_foreign=most_foreign,
            purest=purest,
            recommendations=recommendations,
        )


def analyze_corpus_loanwords(texts: Iterable[str]) -> LoanwordCorpusReport:
    """One-call corpus loanwords — thin wrapper over :class:`LoanwordCorpusAnalyzer`.

    Example
    -------
    >>> report = analyze_corpus_loanwords(
    ...     ["اتصل بي على التليفون", "العلم نور والعمل ثمرة النجاح"]
    ... )
    >>> report.texts_count
    2
    >>> report.unevidenced
    0
    """
    return LoanwordCorpusAnalyzer().analyze(texts)


__all__ = [
    "CLEAN_CORPUS_THRESHOLD",
    "FOREIGN_DOC_THRESHOLD",
    "LOANWORD_LABEL_ORDER",
    "LOANWORD_REPORT_LIMIT",
    "LoanwordCorpusAnalyzer",
    "LoanwordCorpusReport",
    "LoanwordDoc",
    "analyze_corpus_loanwords",
]
