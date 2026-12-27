"""Corpus-wide quantification aggregation (since 1.69.0).

One engine that answers, in a single pass, the question every newsroom,
fact-checking desk and data desk asks about an incoming Arabic
collection: **which documents are data-backed (quantified) and which
read vague, how much quantification texture the corpus carries overall,
which numeral systems and number categories it leans on, and which
expressions dominate?**

The engine reuses the exact rule-based numeric extractor the library
has always exposed — :class:`~aranorm.analysis.numeric_analyzer.NumericAnalyzer`
with its Western / Arabic-Indic / written / percentage / currency /
time / ordinal detection — with zero drift: the per-document verdicts
inside the report agree field-for-field with ``numbers(t)`` /
``analyze_numeric(t)`` for every document it measures (``NumericResult``
carries no echoed text, so the whole measurement surface transfers:
the offset-true numeric spans — ``text[span.start:span.end] ==
span.text`` — the per-category counts, the ``digit_system_mix`` signal,
the per-document ``numeric_density`` and the ``word_count``).

On top of the per-document evidence the engine adds the corpus
aggregates the single-text surface never computed as one report: the
corpus-wide ``total_numbers`` over ``docs_with_numbers``, the mean
``number_count`` with its population spread over the documents with
evidence, the length-weighted corpus density ``corpus_numeric_density``
over ``total_words``, the aggregated ``category_distribution`` ranked
count-descending with lexicographic ties, the ``dominant_numbers``
table ranked by corpus-wide occurrence, the most-quantified /
least-quantified triage entry points, and the honest evidenced /
unevidenced split — the gate is engine-native: the extractor yields
its zero defaults on blank documents, so they are covered by
``unevidenced``, while every non-blank document IS measured — a
``number_count`` of zero is a real zero reading (a vague, number-free
document), never a default.

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Documents keep input order and the same
corpus produces byte-identical JSON in every process.

Example
-------
>>> from aranorm.analysis.numeric_corpus import analyze_corpus_numbers
>>> report = analyze_corpus_numbers(
...     ["في عام 2023 بلغ عدد السكان 10 ملايين بنسبة 25%.", "العلم نور والعمل ثمرة النجاح."]
... )
>>> report.texts_count
2
>>> report.evidenced
2
>>> report.total_numbers
4
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple

from aranorm.analysis.numeric_analyzer import NumericAnalyzer, NumericResult, NumericSpan
from aranorm.exceptions import InvalidTextError
from aranorm.utils.constants import CLEAN_CORPUS_THRESHOLD

#: The dominant-expressions cap (occurrence-ranked).
NUMBERS_REPORT_LIMIT = 10

#: The per-document "data-heavy" routing gate — a document carrying
#: 3+ counted numbers reads data-heavy and routes to a fact-check /
#: data review.
HEAVY_NUMBER_DOC_THRESHOLD = 3

#: The category keys of :data:`category_distribution`, in the engine's
#: own vocabulary.  ``written`` is the count of written number words
#: (the extractor scores them without emitting offset spans); every
#: other key is a span-backed category with the engine's exact name.
NUMBER_CATEGORY_ORDER = (
    "western_digits",
    "arabic_indic_digits",
    "written",
    "percentage",
    "currency",
    "time_expression",
    "ordinal",
)


@dataclass
class NumberDoc:
    """Per-document quantification verdict inside a :class:`NumbersCorpusReport`.

    Carries every :class:`~aranorm.analysis.numeric_analyzer.NumericResult`
    measurement field — the engine carries no echoed text, so the whole
    surface transfers: the offset-true numeric spans
    (``text[span.start:span.end] == span.text``), the per-category
    counts, the ``digit_system_mix`` signal, the per-document
    ``numeric_density`` and the ``word_count``.  Every carried field
    agrees field-for-field with ``numbers(t)`` for every document it
    measures.
    """

    index: int  # position of the document in the input
    spans: List[NumericSpan]
    number_count: int
    western_count: int
    arabic_indic_count: int
    written_count: int
    percentage_count: int
    currency_count: int
    time_count: int
    ordinal_count: int
    digit_system_mix: bool
    numeric_density: float
    word_count: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "spans": [span.to_dict() for span in self.spans],
            "number_count": self.number_count,
            "western_count": self.western_count,
            "arabic_indic_count": self.arabic_indic_count,
            "written_count": self.written_count,
            "percentage_count": self.percentage_count,
            "currency_count": self.currency_count,
            "time_count": self.time_count,
            "ordinal_count": self.ordinal_count,
            "digit_system_mix": self.digit_system_mix,
            "numeric_density": round(self.numeric_density, 4),
            "word_count": self.word_count,
        }

    def headline(self) -> str:
        """A one-token headline for CLI listings: the first matched
        numeric expression's raw form, else ``"-"``.  Deterministic."""
        if self.spans:
            return self.spans[0].text
        if self.written_count:
            return "written"
        return "-"

    def quantified(self) -> bool:
        """True when the document carries at least one counted number —
        a data-backed reading, not a default."""
        return self.number_count > 0

    def mixed_numeral_systems(self) -> bool:
        """True when the document mixes Western and Arabic-Indic digits —
        the numeral-normalization signal."""
        return self.digit_system_mix


@dataclass
class NumbersCorpusReport:
    """Corpus-wide quantification report (since 1.69.0).

    Attributes
    ----------
    texts_count:
        Number of documents in the input.
    documents:
        One :class:`NumberDoc` per input document, in input order
        (zero drift with ``numbers(t)`` for every carried field).
    evidenced:
        Non-blank documents — the extractor measures every one of
        them; a ``number_count`` of zero is a real zero reading.
    unevidenced:
        Documents without number evidence — empty or whitespace-only,
        reported as *without number evidence*, never a measurement.
    total_numbers:
        Sum of ``number_count`` over the documents with evidence.
    docs_with_numbers:
        Documents with evidence that carry at least one counted number.
    mean_number_count:
        Mean ``number_count`` over the documents **with evidence**; the
        unevidenced are excluded.  An all-unevidenced corpus yields
        ``0.0``.
    number_count_std:
        Population standard deviation of the per-document number counts
        over the documents with evidence.
    total_words:
        Sum of ``word_count`` over the documents with evidence.
    corpus_numeric_density:
        ``total_numbers / total_words`` — the length-weighted
        counterpart of the per-document ``numeric_density``; ``0.0``
        when the evidenced corpus carries no words.
    category_distribution:
        The aggregated per-category counts (``western_digits`` /
        ``arabic_indic_digits`` / ``written`` / ``percentage`` /
        ``currency`` / ``time_expression`` / ``ordinal``) over the
        documents with evidence, ranked count-descending with
        lexicographic ties.  Empty when no document carries a number.
    dominant_numbers:
        The distinct span-backed numeric expressions aggregated across
        the documents with evidence, ranked by corpus-wide occurrence
        as ``{"text": t, "occurrences": n}`` entries; ties resolve to
        the lexicographically earlier text; capped at
        :data:`NUMBERS_REPORT_LIMIT` entries.  Written number words are
        counted but not span-addressed, so they appear in
        ``category_distribution`` only.  Empty when no document carries
        a span-backed expression.
    most_quantified:
        Index of the evidenced document with the **highest**
        ``number_count`` — the one a data review pays off on first
        (``None`` when no document carries evidence); ties resolve to
        the earlier index.
    least_quantified:
        Index of the evidenced document with the **lowest**
        ``number_count`` (``None`` when no document carries evidence);
        ties resolve to the earlier index.
    recommendations:
        Deterministic, actionable next steps.
    """

    texts_count: int
    documents: List[NumberDoc] = field(default_factory=list)
    evidenced: int = 0
    unevidenced: int = 0
    total_numbers: int = 0
    docs_with_numbers: int = 0
    mean_number_count: float = 0.0
    number_count_std: float = 0.0
    total_words: int = 0
    corpus_numeric_density: float = 0.0
    category_distribution: Dict[str, int] = field(default_factory=dict)
    dominant_numbers: List[Dict[str, Any]] = field(default_factory=list)
    most_quantified: Optional[int] = None
    least_quantified: Optional[int] = None
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "texts_count": self.texts_count,
            "documents": [d.to_dict() for d in self.documents],
            "evidenced": self.evidenced,
            "unevidenced": self.unevidenced,
            "total_numbers": self.total_numbers,
            "docs_with_numbers": self.docs_with_numbers,
            "mean_number_count": self.mean_number_count,
            "number_count_std": self.number_count_std,
            "total_words": self.total_words,
            "corpus_numeric_density": self.corpus_numeric_density,
            "category_distribution": dict(self.category_distribution),
            "dominant_numbers": [dict(e) for e in self.dominant_numbers],
            "most_quantified": self.most_quantified,
            "least_quantified": self.least_quantified,
            "recommendations": list(self.recommendations),
        }

    def to_json(self, *, indent: Optional[int] = 2) -> str:
        import json

        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    def summary(self) -> str:
        if self.texts_count == 0:
            return "Empty corpus."
        if self.evidenced == 0:
            return f"Numbers: {self.texts_count} text(s) — 0 with number " f"evidence + {self.unevidenced} without."
        return (
            f"Numbers: {self.texts_count} text(s) — {self.evidenced} with "
            f"number evidence + {self.unevidenced} without; {self.total_numbers} "
            f"number(s) over {self.docs_with_numbers} document(s); "
            f"corpus density {self.corpus_numeric_density:.4f}; "
            f"most quantified at index {self.most_quantified}."
        )


class NumbersCorpusAnalyzer:
    """Corpus-wide quantification detection over :class:`NumericAnalyzer` (since 1.69.0).

    Runs the exact default numeric extractor over every document (zero
    drift with :func:`numbers`), then aggregates the per-document
    verdicts into a corpus report: the corpus-wide ``total_numbers``
    over ``docs_with_numbers``, the mean ``number_count`` with its
    population spread over the documents with evidence, the
    length-weighted ``corpus_numeric_density``, the aggregated
    ``category_distribution``, the ``dominant_numbers`` table, the
    most-quantified / least-quantified triage entry points with the
    earlier-index tie rule, and the honest evidenced / unevidenced
    split — a blank document is reported as *without number evidence*,
    never a measurement.  Fully deterministic: the same corpus produces
    byte-identical JSON in every process.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.
    """

    def analyze(self, texts: Iterable[str]) -> NumbersCorpusReport:
        if isinstance(texts, str):
            raise InvalidTextError(
                "NumbersCorpusAnalyzer.analyze() expects an iterable of str documents, got a single str"
            )
        corpus = list(texts)
        for i, text in enumerate(corpus):
            if not isinstance(text, str):
                raise InvalidTextError(f"document at index {i} is {type(text).__name__}, expected str")

        engine = NumericAnalyzer()
        results: List[NumericResult] = [engine.analyze(text) for text in corpus]

        documents = [
            NumberDoc(
                index=i,
                spans=list(r.spans),
                number_count=r.western_count + r.arabic_indic_count + r.written_count,
                western_count=r.western_count,
                arabic_indic_count=r.arabic_indic_count,
                written_count=r.written_count,
                percentage_count=r.percentage_count,
                currency_count=r.currency_count,
                time_count=r.time_count,
                ordinal_count=r.ordinal_count,
                digit_system_mix=r.digit_system_mix,
                numeric_density=r.numeric_density,
                word_count=r.word_count,
            )
            for i, r in enumerate(results)
        ]

        # Evidence gate: the extractor yields its zero defaults on blank
        # documents — empty or whitespace-only.  Every non-blank
        # document IS measured: a number_count of zero is a real zero
        # reading (a vague, number-free document), never a default.
        evidential_indices = [i for i, text in enumerate(corpus) if text.strip()]
        evidenced = len(evidential_indices)
        unevidenced = len(documents) - evidenced

        total_numbers = sum(documents[idx].number_count for idx in evidential_indices)
        docs_with_numbers = sum(1 for idx in evidential_indices if documents[idx].number_count > 0)

        number_counts_values = [documents[idx].number_count for idx in evidential_indices]

        def _mean_and_std(values: List[int]) -> Tuple[float, float]:
            if not values:
                return 0.0, 0.0
            mean = sum(values) / len(values)
            variance = (sum((v - mean) ** 2 for v in values) / len(values)) if len(values) > 1 else 0.0
            return mean, variance**0.5

        mean_number_count, number_count_std = _mean_and_std(number_counts_values)

        total_words = sum(documents[idx].word_count for idx in evidential_indices)
        corpus_numeric_density = (total_numbers / total_words) if total_words else 0.0

        # Categories aggregated count-first with lexicographic ties for
        # cross-process determinism.  Zero entries are dropped.
        category_counts: Dict[str, int] = {}
        for key, attr in (
            ("western_digits", "western_count"),
            ("arabic_indic_digits", "arabic_indic_count"),
            ("written", "written_count"),
            ("percentage", "percentage_count"),
            ("currency", "currency_count"),
            ("time_expression", "time_count"),
            ("ordinal", "ordinal_count"),
        ):
            category_counts[key] = sum(getattr(documents[idx], attr) for idx in evidential_indices)
        category_distribution = {
            key: count for key, count in sorted(category_counts.items(), key=lambda kv: (-kv[1], kv[0])) if count > 0
        }

        # Dominant span-backed expressions aggregated by corpus-wide
        # occurrence; ties resolve to the lexicographically earlier text.
        expression_counts: Dict[str, int] = {}
        for idx in evidential_indices:
            for span in documents[idx].spans:
                expression_counts[span.text] = expression_counts.get(span.text, 0) + 1
        dominant_numbers: List[Dict[str, Any]] = [
            {"text": text, "occurrences": count}
            for text, count in sorted(expression_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:NUMBERS_REPORT_LIMIT]
        ]

        most_quantified: Optional[int] = None
        least_quantified: Optional[int] = None
        if evidential_indices:
            count_max = -1
            count_min = 2**31  # beyond any real number count
            for idx in evidential_indices:  # input order → earlier index wins ties
                count = documents[idx].number_count
                if count > count_max:
                    count_max, most_quantified = count, idx
                if count < count_min:
                    count_min, least_quantified = count, idx

        recommendations: List[str] = []
        if corpus and evidenced == 0:
            recommendations.append(
                "No number evidence in any document — the texts may be empty or whitespace-only; "
                "verify with numbers() on individual documents."
            )
        elif unevidenced > 0:
            recommendations.append(
                f"{unevidenced} document(s) carry no number evidence — review them " "individually with numbers()."
            )
        if (
            evidenced > 0
            and most_quantified is not None
            and len(documents) > 1
            and documents[most_quantified].number_count >= HEAVY_NUMBER_DOC_THRESHOLD
        ):
            doc = documents[most_quantified]
            recommendations.append(
                f"Document at index {most_quantified} is the most quantified ({doc.number_count} number(s)) — "
                "route it to the fact-check / data review first: its numeric spans carry the offsets."
            )
        if evidenced > 0 and len(documents) > 1:
            mixed = [idx for idx in evidential_indices if documents[idx].mixed_numeral_systems()]
            if mixed:
                recommendations.append(
                    f"{len(mixed)} document(s) mix Western and Arabic-Indic digits — route them "
                    "to a numeral-system normalization pass before publication."
                )
        if evidenced > 0 and len(documents) > 1 and category_distribution:
            top_category, top_count = next(iter(category_distribution.items()))
            recommendations.append(
                f"The corpus leans on {top_category} expressions ({top_count} occurrence(s)) — "
                "route the numeric audit there first."
            )
        if evidenced > 0 and len(documents) > 1 and total_numbers == 0:
            recommendations.append(
                "The corpus carries no numbers — a quantification-free collection confirmed; keep "
                "numbers() in the pipeline for future intakes."
            )
        if evidenced > 0 and len(documents) > 1 and dominant_numbers:
            top_text = dominant_numbers[0]["text"]
            top_expr_count = dominant_numbers[0]["occurrences"]
            if top_expr_count >= 2:
                recommendations.append(
                    f"The expression '{top_text}' occurs {top_expr_count} time(s) across the corpus — "
                    "if it is a fixed figure, decide an editorial policy before re-ingesting."
                )
        low_density = total_numbers > 0 and corpus_numeric_density <= CLEAN_CORPUS_THRESHOLD
        if evidenced > 0 and len(documents) > 1 and low_density:
            recommendations.append(
                "The corpus carries almost no numbers (density <= 0.02) — if the desk expects "
                "data-backed reporting, audit the evidence trail with numbers() per document."
            )

        return NumbersCorpusReport(
            texts_count=len(corpus),
            documents=documents,
            evidenced=evidenced,
            unevidenced=unevidenced,
            total_numbers=total_numbers,
            docs_with_numbers=docs_with_numbers,
            mean_number_count=round(mean_number_count, 4),
            number_count_std=round(number_count_std, 4),
            total_words=total_words,
            corpus_numeric_density=round(corpus_numeric_density, 4),
            category_distribution=category_distribution,
            dominant_numbers=dominant_numbers,
            most_quantified=most_quantified,
            least_quantified=least_quantified,
            recommendations=recommendations,
        )


def analyze_corpus_numbers(texts: Iterable[str]) -> NumbersCorpusReport:
    """One-call corpus numbers — thin wrapper over :class:`NumbersCorpusAnalyzer`.

    Example
    -------
    >>> report = analyze_corpus_numbers(
    ...     ["في عام 2023 بلغ عدد السكان 10 ملايين.", "العلم نور والعمل ثمرة النجاح."]
    ... )
    >>> report.texts_count
    2
    >>> report.unevidenced
    0
    """
    return NumbersCorpusAnalyzer().analyze(texts)


__all__ = [
    "CLEAN_CORPUS_THRESHOLD",
    "HEAVY_NUMBER_DOC_THRESHOLD",
    "NUMBERS_REPORT_LIMIT",
    "NUMBER_CATEGORY_ORDER",
    "NumbersCorpusAnalyzer",
    "NumbersCorpusReport",
    "NumberDoc",
    "analyze_corpus_numbers",
]
