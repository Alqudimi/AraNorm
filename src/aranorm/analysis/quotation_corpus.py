"""Corpus-wide quotation and direct-speech aggregation (since 1.72.0).

One engine that answers, in a single pass, the question every editor,
sourcing desk and dialogue analyst asks about an incoming Arabic
collection: **which documents quote the most (reportage /
interview-heavy), which read plain, which quotation conventions
dominate the corpus voice, which quoted passages recur across
documents, and where should a dialogue / sourcing review start?**

The engine reuses the exact quotation analyzer the library has always
exposed — :func:`~aranorm.analysis.quotation_analyzer.analyze_quotations`
with its full quotation-convention coverage (standard ``"..."`` and
smart ``“...”`` double quotes, angle ``«...»`` guillemets, single
``'...'`` / ``'...'`` quotes, the ``quotation_ratio`` share of quoted
content words and the ``quoted`` / ``partially_quoted`` / ``plain``
labels) — with zero drift: the per-document verdicts inside the report
agree field-for-field with ``quotation(t)`` for every document it
measures (the per-document ``quotation_ratio``, ``label``,
``quotation_types``, ``partial_count`` and ``word_count``, plus the
compact ``span_texts`` evidence list carrying the quoted environment
texts verbatim and the ``quoted_words`` count behind the ratio).  The
offset-true span table (every ``QuotationSpan`` with its character
offsets and category) stays available on the single-text surface
(``quotation(t).spans``); the corpus report carries the quote-level
evidence the corpus decisions need.

On top of the per-document evidence the engine adds the corpus
aggregates the single-text surface never computed as one report: the
corpus-wide ``total_spans`` over ``docs_with_quotes``, the honest
``total_partial_count`` / ``docs_with_partial`` unclosed-mark audit,
the mean ``quotation_ratio`` with its population spread over the
documents with evidence, the aggregated ``label_distribution`` ranked
count-descending with lexicographic ties, the ``dominant_conventions``
table (standard / angle / single) ranked by corpus-wide occurrence,
the ``dominant_quotes`` table of distinct quoted passages ranked by
corpus-wide occurrence — the recycled-citation detector — the
most-quoted / least-quoted triage entry points, and the honest
evidenced / unevidenced split — the gate is engine-native: the
quotation engine yields its zero defaults on blank documents (empty or
whitespace-only), so they are covered by ``unevidenced``, while every
non-blank document IS measured — a ``quotation_ratio`` of ``0.0`` is a
real zero reading (plain prose), never a default.  A punctuation-only
document is measured too (it carries no words, hence a real zero
reading on every indicator).

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Documents keep input order and the same
corpus produces byte-identical JSON in every process.

Example
-------
>>> from aranorm.analysis.quotation_corpus import analyze_corpus_quotations
>>> report = analyze_corpus_quotations(
...     ['قال المدير: «سنحقق النمو المستهدف هذا العام» أمام المجلس.',
...      'العلم نور والعمل ثمرة النجاح.']
... )
>>> report.texts_count
2
>>> report.evidenced
2
>>> report.total_spans
1
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple

from aranorm.analysis.quotation_analyzer import analyze_quotations
from aranorm.exceptions import InvalidTextError

# The engine's own content-token regex — mirrored verbatim so the
# corpus ``quoted_words`` count agrees field-for-field with the
# engine's quoted-content-word count behind ``quotation_ratio``.
_CONTENT_TOKENS = re.compile(r"[\u0621-\u064A\u0660-\u06690-9A-Za-z]+")

#: The dominant-conventions / dominant-quotes cap (occurrence-ranked).
QUOTATION_REPORT_LIMIT = 10

#: The per-document routing gate — the quotation engine's own
#: ``"quoted"`` label threshold (``quotation_ratio >= 0.5``); a document
#: reading ``"quoted"`` routes to the dialogue / sourcing review first.
QUOTATION_ROUTING_RATIO = 0.5

#: Headline cap for CLI listings — a longer quoted environment is
#: truncated to this many characters with an ASCII ellipsis.
_HEADLINE_LIMIT = 48


def _headline(text: str) -> str:
    if len(text) <= _HEADLINE_LIMIT:
        return text
    return text[:_HEADLINE_LIMIT] + "..."


@dataclass
class QuotationDoc:
    """Per-document quotation verdict inside a :class:`QuotationCorpusReport`.

    Carries every :func:`~aranorm.analysis.quotation_analyzer.analyze_quotations`
    measurement field — the per-document ``quotation_ratio``, ``label``,
    ``quotation_types``, ``partial_count`` and ``word_count``, plus the
    compact ``span_texts`` evidence list (the quoted environment texts
    verbatim, in detection order) and the ``quoted_words`` count behind
    the ratio.  Every carried field agrees field-for-field with
    ``quotation(t)`` for every document it measures.
    """

    index: int  # position of the document in the input
    quotation_ratio: float
    label: str
    quotation_types: Dict[str, int]
    span_texts: List[str]
    partial_count: int
    word_count: int
    quoted_words: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "quotation_ratio": self.quotation_ratio,
            "label": self.label,
            "quotation_types": dict(self.quotation_types),
            "span_texts": list(self.span_texts),
            "partial_count": self.partial_count,
            "word_count": self.word_count,
            "quoted_words": self.quoted_words,
        }

    def headline(self) -> str:
        """A one-phrase headline for CLI listings: the first quoted
        environment text (capped at :data:`_HEADLINE_LIMIT`
        characters with an ASCII ellipsis), else ``"-"``.  Deterministic."""
        if self.span_texts:
            return _headline(self.span_texts[0])
        return "-"

    def carries_quotes(self) -> bool:
        """True when the document carries at least one quotation
        environment — evidence-backed reportage, not a default."""
        return bool(self.span_texts)

    def carries_partial(self) -> bool:
        """True when the document carries at least one unclosed
        quotation mark — the editorial-repair signal."""
        return self.partial_count > 0

    def is_reportage(self) -> bool:
        """True when the document reads ``"quoted"`` on the engine's own
        label (``quotation_ratio >= 0.5``)."""
        return self.label == "quoted"


@dataclass
class QuotationCorpusReport:
    """Corpus-wide quotation report (since 1.72.0).

    Attributes
    ----------
    texts_count:
        Number of documents in the input.
    documents:
        One :class:`QuotationDoc` per input document, in input order
        (zero drift with ``quotation(t)`` for every carried field).
    evidenced:
        Non-blank documents — the engine measures every one of them; a
        ``quotation_ratio`` of ``0.0`` is a real zero reading.
    unevidenced:
        Documents without quotation evidence — empty or
        whitespace-only, reported as *without quotation evidence*,
        never a measurement.
    total_spans:
        Sum of quotation environments over the documents with evidence.
    docs_with_quotes:
        Documents with evidence that carry at least one quotation
        environment.
    docs_with_partial:
        Documents with evidence that carry at least one unclosed
        quotation mark.
    total_partial_count:
        Sum of unclosed quotation marks over the documents with
        evidence.
    total_quoted_words:
        Sum of quoted content words over the documents with evidence.
    mean_quotation_ratio:
        Mean per-document ``quotation_ratio`` over the documents **with
        evidence**; the unevidenced are excluded.  An all-unevidenced
        corpus yields ``0.0``.
    quotation_ratio_std:
        Population standard deviation of the per-document quotation
        ratios over the documents with evidence.
    label_distribution:
        The aggregated per-label counts (the engine's own
        ``quoted`` / ``partially_quoted`` / ``plain`` vocabulary) over
        the documents with evidence, ranked count-descending with
        lexicographic ties.  Empty when no document carries evidence.
    dominant_conventions:
        The distinct quotation conventions (the engine's
        ``standard_quotes`` / ``angle_quotes`` / ``single_quotes``
        categories) aggregated across the documents with evidence,
        ranked by corpus-wide occurrence as
        ``{"convention": ..., "occurrences": n}`` entries; ties resolve
        to the lexicographically earlier convention; capped at
        :data:`QUOTATION_REPORT_LIMIT` entries.  Empty when no document
        carries a quotation environment.
    dominant_quotes:
        The distinct quoted passages (the quoted environment texts)
        aggregated across the documents with evidence, ranked by
        corpus-wide occurrence as
        ``{"quote": ..., "occurrences": n, "documents": m}`` entries —
        the recycled-citation detector; ties resolve to the
        lexicographically earlier passage; capped at
        :data:`QUOTATION_REPORT_LIMIT` entries.  Empty when no document
        carries a quotation environment.
    most_quoted:
        Index of the evidenced document with the **highest**
        ``quotation_ratio`` — the one a dialogue / sourcing review pays
        off on first (``None`` when no document carries evidence); ties
        resolve to the earlier index.
    least_quoted:
        Index of the evidenced document with the **lowest**
        ``quotation_ratio`` (``None`` when no document carries
        evidence); ties resolve to the earlier index.
    quoted_docs:
        Count of evidenced documents whose engine label reads
        ``"quoted"`` (``quotation_ratio >= QUOTATION_ROUTING_RATIO``).
    recommendations:
        Deterministic, actionable next steps.
    """

    texts_count: int
    documents: List[QuotationDoc] = field(default_factory=list)
    evidenced: int = 0
    unevidenced: int = 0
    total_spans: int = 0
    docs_with_quotes: int = 0
    docs_with_partial: int = 0
    total_partial_count: int = 0
    total_quoted_words: int = 0
    mean_quotation_ratio: float = 0.0
    quotation_ratio_std: float = 0.0
    label_distribution: Dict[str, int] = field(default_factory=dict)
    dominant_conventions: List[Dict[str, Any]] = field(default_factory=list)
    dominant_quotes: List[Dict[str, Any]] = field(default_factory=list)
    most_quoted: Optional[int] = None
    least_quoted: Optional[int] = None
    quoted_docs: int = 0
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "texts_count": self.texts_count,
            "documents": [d.to_dict() for d in self.documents],
            "evidenced": self.evidenced,
            "unevidenced": self.unevidenced,
            "total_spans": self.total_spans,
            "docs_with_quotes": self.docs_with_quotes,
            "docs_with_partial": self.docs_with_partial,
            "total_partial_count": self.total_partial_count,
            "total_quoted_words": self.total_quoted_words,
            "mean_quotation_ratio": self.mean_quotation_ratio,
            "quotation_ratio_std": self.quotation_ratio_std,
            "label_distribution": dict(self.label_distribution),
            "dominant_conventions": [dict(e) for e in self.dominant_conventions],
            "dominant_quotes": [dict(e) for e in self.dominant_quotes],
            "most_quoted": self.most_quoted,
            "least_quoted": self.least_quoted,
            "quoted_docs": self.quoted_docs,
            "recommendations": list(self.recommendations),
        }

    def to_json(self, *, indent: Optional[int] = 2) -> str:
        import json

        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    def summary(self) -> str:
        if self.texts_count == 0:
            return "Empty corpus."
        if self.evidenced == 0:
            return f"Quotations: {self.texts_count} text(s) — 0 with quotation evidence + {self.unevidenced} without."
        return (
            f"Quotations: {self.texts_count} text(s) — {self.evidenced} with "
            f"quotation evidence + {self.unevidenced} without; "
            f"{self.total_spans} quotation environment(s) over "
            f"{self.docs_with_quotes} document(s); mean ratio "
            f"{self.mean_quotation_ratio:.4f}; most quoted at index "
            f"{self.most_quoted}."
        )


class QuotationCorpusAnalyzer:
    """Corpus-wide quotation aggregation over the quotation engine (since 1.72.0).

    Runs the exact default quotation engine over every document (zero
    drift with :func:`quotation`), then aggregates the per-document
    verdicts into a corpus report: the corpus-wide ``total_spans`` over
    ``docs_with_quotes``, the ``total_partial_count`` /
    ``docs_with_partial`` unclosed-mark audit, the mean
    ``quotation_ratio`` with its population spread over the documents
    with evidence, the aggregated ``label_distribution``, the
    ``dominant_conventions`` table, the ``dominant_quotes`` recycled-
    citation table, the most-quoted / least-quoted triage entry points
    with the earlier-index tie rule, the count of quote-heavy documents
    on the engine's own label, and the honest evidenced / unevidenced
    split — a blank document is reported as *without quotation
    evidence*, never a measurement.  Fully deterministic: the same
    corpus produces byte-identical JSON in every process.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.
    """

    def analyze(self, texts: Iterable[str]) -> QuotationCorpusReport:
        if isinstance(texts, str):
            raise InvalidTextError(
                "QuotationCorpusAnalyzer.analyze() expects an iterable of str documents, got a single str"
            )
        corpus = list(texts)
        for i, text in enumerate(corpus):
            if not isinstance(text, str):
                raise InvalidTextError(f"document at index {i} is {type(text).__name__}, expected str")

        results = [analyze_quotations(text) for text in corpus]

        documents = [
            QuotationDoc(
                index=i,
                quotation_ratio=r.quotation_ratio,
                label=r.label,
                quotation_types=dict(r.quotation_types),
                span_texts=[span.text for span in r.spans],
                partial_count=r.partial_count,
                word_count=r.word_count,
                quoted_words=sum(len(_CONTENT_TOKENS.findall(span.text)) for span in r.spans),
            )
            for i, r in enumerate(results)
        ]

        # Evidence gate: the engine yields its zero defaults on blank
        # documents — empty or whitespace-only.  Every non-blank
        # document IS measured: a quotation_ratio of 0.0 is a real zero
        # reading (plain prose), never a default.  A punctuation-only
        # document is measured too (it carries no words, hence a real
        # zero reading on every indicator).
        evidential_indices = [i for i, text in enumerate(corpus) if text.strip()]
        evidenced = len(evidential_indices)
        unevidenced = len(documents) - evidenced

        total_spans = sum(len(documents[idx].span_texts) for idx in evidential_indices)
        docs_with_quotes = sum(1 for idx in evidential_indices if documents[idx].carries_quotes())
        docs_with_partial = sum(1 for idx in evidential_indices if documents[idx].carries_partial())
        total_partial_count = sum(documents[idx].partial_count for idx in evidential_indices)
        total_quoted_words = sum(documents[idx].quoted_words for idx in evidential_indices)

        ratio_values = [documents[idx].quotation_ratio for idx in evidential_indices]

        def _mean_and_std(values: List[float]) -> Tuple[float, float]:
            if not values:
                return 0.0, 0.0
            mean = sum(values) / len(values)
            variance = (sum((v - mean) ** 2 for v in values) / len(values)) if len(values) > 1 else 0.0
            return mean, variance**0.5

        mean_quotation_ratio, quotation_ratio_std = _mean_and_std(ratio_values)

        # Labels aggregated count-first with lexicographic ties for
        # cross-process determinism.  Zero entries are dropped.
        label_counts: Dict[str, int] = {}
        for idx in evidential_indices:
            label_counts[documents[idx].label] = label_counts.get(documents[idx].label, 0) + 1
        label_distribution = {
            label: count for label, count in sorted(label_counts.items(), key=lambda kv: (-kv[1], kv[0])) if count > 0
        }

        # Distinct quotation conventions aggregated by corpus-wide
        # occurrence; ties resolve to the lexicographically earlier
        # convention.
        convention_counts: Dict[str, int] = {}
        for idx in evidential_indices:
            for convention, count in documents[idx].quotation_types.items():
                convention_counts[convention] = convention_counts.get(convention, 0) + count
        dominant_conventions: List[Dict[str, Any]] = [
            {"convention": convention, "occurrences": count}
            for convention, count in sorted(convention_counts.items(), key=lambda kv: (-kv[1], kv[0]))[
                :QUOTATION_REPORT_LIMIT
            ]
        ]

        # Distinct quoted passages aggregated by corpus-wide occurrence
        # — the recycled-citation detector; ties resolve to the
        # lexicographically earlier passage.
        quote_occurrences: Dict[str, int] = {}
        quote_carrying: Dict[str, set] = {}
        for idx in evidential_indices:
            for quote in documents[idx].span_texts:
                quote_occurrences[quote] = quote_occurrences.get(quote, 0) + 1
            for quote in set(documents[idx].span_texts):
                quote_carrying.setdefault(quote, set()).add(idx)
        dominant_quotes: List[Dict[str, Any]] = [
            {"quote": quote, "occurrences": count, "documents": len(quote_carrying.get(quote, set()))}
            for quote, count in sorted(quote_occurrences.items(), key=lambda kv: (-kv[1], kv[0]))[
                :QUOTATION_REPORT_LIMIT
            ]
        ]

        most_quoted: Optional[int] = None
        least_quoted: Optional[int] = None
        if evidential_indices:
            ratio_max = -1.0
            ratio_min = 2.0  # beyond the engine's [0, 1] output range
            for idx in evidential_indices:  # input order → earlier index wins ties
                value = documents[idx].quotation_ratio
                if value > ratio_max:
                    ratio_max, most_quoted = value, idx
                if value < ratio_min:
                    ratio_min, least_quoted = value, idx

        quoted_docs = sum(1 for idx in evidential_indices if documents[idx].is_reportage())

        recommendations: List[str] = []
        if corpus and evidenced == 0:
            recommendations.append(
                "No quotation evidence in any document — the texts may be empty or whitespace-only; "
                "verify with quotation() on individual documents."
            )
        elif unevidenced > 0:
            recommendations.append(
                f"{unevidenced} document(s) carry no quotation evidence — review them " "individually with quotation()."
            )
        if evidenced > 0 and most_quoted is not None and len(documents) > 1 and documents[most_quoted].is_reportage():
            doc = documents[most_quoted]
            recommendations.append(
                f"Document at index {most_quoted} is the most quoted (quotation ratio {doc.quotation_ratio:.4f}, "
                f"{len(doc.span_texts)} quotation environment(s)) — route it to the dialogue / sourcing review first: "
                "verify its spans with quotation()."
            )
        if evidenced > 0 and len(documents) > 1 and dominant_quotes:
            top_quote = dominant_quotes[0]["quote"]
            top_count = dominant_quotes[0]["occurrences"]
            if top_count >= 2:
                recommendations.append(
                    f"The quote '{_headline(top_quote)}' recurs {top_count} time(s) across the corpus — "
                    "if it is a recycled citation, decide an editorial policy before re-ingesting."
                )
        if evidenced > 0 and docs_with_partial > 0:
            recommendations.append(
                f"{docs_with_partial} document(s) carry {total_partial_count} unclosed quotation mark(s) — "
                "review them individually with quotation() to locate the unclosed environments."
            )
        if evidenced > 0 and len(documents) > 1 and total_spans == 0:
            recommendations.append(
                "The corpus carries no quotation environments — a quote-free collection confirmed; keep "
                "quotation() in the pipeline for future intakes."
            )
        if evidenced > 0 and len(documents) > 1 and quoted_docs >= 2:
            recommendations.append(
                f"{quoted_docs} document(s) read quote-heavy (ratio >= 0.5) — check "
                "reportage / sourcing fit before publication."
            )

        return QuotationCorpusReport(
            texts_count=len(corpus),
            documents=documents,
            evidenced=evidenced,
            unevidenced=unevidenced,
            total_spans=total_spans,
            docs_with_quotes=docs_with_quotes,
            docs_with_partial=docs_with_partial,
            total_partial_count=total_partial_count,
            total_quoted_words=total_quoted_words,
            mean_quotation_ratio=round(mean_quotation_ratio, 4),
            quotation_ratio_std=round(quotation_ratio_std, 4),
            label_distribution=label_distribution,
            dominant_conventions=dominant_conventions,
            dominant_quotes=dominant_quotes,
            most_quoted=most_quoted,
            least_quoted=least_quoted,
            quoted_docs=quoted_docs,
            recommendations=recommendations,
        )


def analyze_corpus_quotations(texts: Iterable[str]) -> QuotationCorpusReport:
    """One-call corpus quotations — thin wrapper over :class:`QuotationCorpusAnalyzer`.

    Example
    -------
    >>> report = analyze_corpus_quotations(
    ...     ['قال المدير: «سنحقق النمو المستهدف هذا العام» أمام المجلس.',
    ...      'العلم نور والعمل ثمرة النجاح.']
    ... )
    >>> report.texts_count
    2
    >>> report.unevidenced
    0
    """
    return QuotationCorpusAnalyzer().analyze(texts)


__all__ = [
    "QUOTATION_REPORT_LIMIT",
    "QUOTATION_ROUTING_RATIO",
    "QuotationCorpusAnalyzer",
    "QuotationCorpusReport",
    "QuotationDoc",
    "analyze_corpus_quotations",
]
