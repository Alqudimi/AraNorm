"""Corpus-wide temporal-coverage aggregation (since 1.68.0).

One engine that answers, in a single pass, the question every newsroom,
fact-checking desk and digital-humanities pipeline asks about an
incoming Arabic collection: **which documents carry calendar dates,
which calendars the corpus leans on (Hijri / Gregorian / bare numeric),
which years dominate the coverage window, and which documents are
date-free?**

The engine reuses the exact rule-based date extractor the library has
always exposed — :class:`~aranorm.analysis.date_analyzer.DateAnalyzer`
with its Hijri + Gregorian + numeric detection and its tabular
conversion — with zero drift: the per-document verdicts inside the
report agree field-for-field with ``dates(t)`` /
``analyze_dates(t)`` for every document it measures (the report is
position-addressed, not text-addressed, but ``DateResult`` carries no
echoed text anyway — every field is a measurement, so the whole
surface is carried: the offset-true date records, the per-kind counts,
the ``calendars`` view, the ``years`` vocabulary, the ``iso_dates``
stream and the ``word_count``).

On top of the per-document evidence the engine adds the corpus
aggregates the single-text surface never computed as one report: the
corpus-wide ``total_dates`` over ``docs_with_dates``, the mean
``date_count`` with its population spread over the documents with
evidence, the aggregated ``calendar_distribution`` ranked
count-descending with lexicographic ties, the ``dominant_years`` table
(year / occurrences) ranked by corpus-wide occurrence, the corpus
temporal window ``earliest_year`` / ``latest_year``, the most-dated /
least-dated triage entry points with the earlier-index tie rule, and
the honest evidenced / unevidenced split — the gate is engine-native:
the extractor short-circuits blank documents (empty or whitespace-only
→ a zero default), so they are covered by ``unevidenced``, while every
non-blank document IS measured — a ``date_count`` of zero is a real
zero reading (a date-free document), never a default.

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Documents keep input order and the same
corpus produces byte-identical JSON in every process.

Example
-------
>>> from aranorm.analysis.date_corpus import analyze_corpus_dates
>>> report = analyze_corpus_dates(
...     ["غادر يوم 15/3/2024 إلى الرياض", "العلم نور والعمل ثمرة النجاح."]
... )
>>> report.texts_count
2
>>> report.evidenced
2
>>> report.total_dates
1
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple

from aranorm.analysis.date_analyzer import DateAnalyzer, DateResult, DateSpan
from aranorm.exceptions import InvalidTextError

#: The dominant-years cap (occurrence-ranked).
DATE_REPORT_LIMIT = 10

#: The per-document "data-heavy" routing gate — a document carrying
#: 3+ calendar dates reads data-heavy and routes to a fact-check /
#: timeline review.
HEAVY_DATE_DOC_THRESHOLD = 3


@dataclass
class DateDoc:
    """Per-document temporal verdict inside a :class:`DateCorpusReport`.

    Carries every :class:`~aranorm.analysis.date_analyzer.DateResult`
    measurement field — the engine carries no echoed text, so the
    whole surface transfers: the offset-true date records
    (``text[span.start:span.end] == span.raw``), the per-kind counts,
    the ``calendars`` view, the ``years`` vocabulary, the
    ``iso_dates`` stream and the ``word_count``.  Every carried field
    agrees field-for-field with ``dates(t)`` for every document it
    measures.
    """

    index: int  # position of the document in the input
    dates: List[DateSpan]
    date_count: int
    hijri_count: int
    gregorian_count: int
    numeric_count: int
    calendars: List[str]
    years: List[int]
    iso_dates: List[str]
    word_count: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "dates": [span.to_dict() for span in self.dates],
            "date_count": self.date_count,
            "hijri_count": self.hijri_count,
            "gregorian_count": self.gregorian_count,
            "numeric_count": self.numeric_count,
            "calendars": list(self.calendars),
            "years": list(self.years),
            "iso_dates": list(self.iso_dates),
            "word_count": self.word_count,
        }

    def headline(self) -> str:
        """A one-token headline for CLI listings: the first matched
        date's raw form, else ``"-"``.  Deterministic."""
        if self.dates:
            return self.dates[0].raw
        return "-"

    def mixed_calendar(self) -> bool:
        """True when the document carries both Hijri and Gregorian
        dates — the conversion-audit signal."""
        return self.hijri_count > 0 and self.gregorian_count > 0


@dataclass
class DateCorpusReport:
    """Corpus-wide temporal-coverage report (since 1.68.0).

    Attributes
    ----------
    texts_count:
        Number of documents in the input.
    documents:
        One :class:`DateDoc` per input document, in input order
        (zero drift with ``dates(t)`` for every carried field).
    evidenced:
        Non-blank documents — the extractor measures every one of
        them; a ``date_count`` of zero is a real zero reading.
    unevidenced:
        Documents without date evidence — empty or whitespace-only,
        reported as *without date evidence*, never a measurement.
    total_dates:
        Sum of ``date_count`` over the documents with evidence.
    docs_with_dates:
        Documents with evidence that carry at least one date.
    mean_date_count:
        Mean ``date_count`` over the documents **with evidence**; the
        unevidenced are excluded.  An all-unevidenced corpus yields
        ``0.0``.
    date_count_std:
        Population standard deviation of the per-document date counts
        over the documents with evidence.
    calendar_distribution:
        The aggregated per-kind counts (``hijri`` / ``gregorian`` /
        ``numeric``) over the documents with evidence, ranked
        count-descending with lexicographic ties.  Empty when no
        document carries a date.
    dominant_years:
        The distinct years aggregated across the documents with
        evidence, ranked by corpus-wide occurrence as ``{"year": y,
        "occurrences": n}`` entries; ties resolve to the earlier year;
        capped at :data:`DATE_REPORT_LIMIT` entries.  Empty when no
        document carries a datable year.
    earliest_year:
        The earliest year carried by any evidenced document (``None``
        when no document carries a datable year).
    latest_year:
        The latest year carried by any evidenced document (``None``
        when no document carries a datable year).
    most_dated:
        Index of the evidenced document with the **highest**
        ``date_count`` — the one a fact-check review pays off on first
        (``None`` when no document carries evidence); ties resolve to
        the earlier index.
    least_dated:
        Index of the evidenced document with the **lowest**
        ``date_count`` (``None`` when no document carries evidence);
        ties resolve to the earlier index.
    recommendations:
        Deterministic, actionable next steps.
    """

    texts_count: int
    documents: List[DateDoc] = field(default_factory=list)
    evidenced: int = 0
    unevidenced: int = 0
    total_dates: int = 0
    docs_with_dates: int = 0
    mean_date_count: float = 0.0
    date_count_std: float = 0.0
    calendar_distribution: Dict[str, int] = field(default_factory=dict)
    dominant_years: List[Dict[str, int]] = field(default_factory=list)
    earliest_year: Optional[int] = None
    latest_year: Optional[int] = None
    most_dated: Optional[int] = None
    least_dated: Optional[int] = None
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "texts_count": self.texts_count,
            "documents": [d.to_dict() for d in self.documents],
            "evidenced": self.evidenced,
            "unevidenced": self.unevidenced,
            "total_dates": self.total_dates,
            "docs_with_dates": self.docs_with_dates,
            "mean_date_count": self.mean_date_count,
            "date_count_std": self.date_count_std,
            "calendar_distribution": dict(self.calendar_distribution),
            "dominant_years": [dict(e) for e in self.dominant_years],
            "earliest_year": self.earliest_year,
            "latest_year": self.latest_year,
            "most_dated": self.most_dated,
            "least_dated": self.least_dated,
            "recommendations": list(self.recommendations),
        }

    def to_json(self, *, indent: Optional[int] = 2) -> str:
        import json

        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    def summary(self) -> str:
        if self.texts_count == 0:
            return "Empty corpus."
        if self.evidenced == 0:
            return f"Dates: {self.texts_count} text(s) — 0 with date " f"evidence + {self.unevidenced} without."
        window = ""
        if self.earliest_year is not None and self.latest_year is not None:
            window = f"; coverage window {self.earliest_year}–{self.latest_year}"
        return (
            f"Dates: {self.texts_count} text(s) — {self.evidenced} with "
            f"date evidence + {self.unevidenced} without; {self.total_dates} "
            f"date(s) over {self.docs_with_dates} document(s){window}; "
            f"most dated at index {self.most_dated}."
        )


class DateCorpusAnalyzer:
    """Corpus-wide temporal-coverage detection over :class:`DateAnalyzer` (since 1.68.0).

    Runs the exact default date extractor over every document (zero
    drift with :func:`dates`), then aggregates the per-document
    verdicts into a corpus report: the corpus-wide ``total_dates``
    over ``docs_with_dates``, the mean ``date_count`` with its
    population spread over the documents with evidence, the aggregated
    ``calendar_distribution``, the ``dominant_years`` table with the
    corpus temporal window, the most-dated / least-dated triage entry
    points with the earlier-index tie rule, and the honest evidenced /
    unevidenced split — a blank document is reported as *without date
    evidence*, never a measurement.  Fully deterministic: the same
    corpus produces byte-identical JSON in every process.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.
    """

    def analyze(self, texts: Iterable[str]) -> DateCorpusReport:
        if isinstance(texts, str):
            raise InvalidTextError(
                "DateCorpusAnalyzer.analyze() expects an iterable of str documents, got a single str"
            )
        corpus = list(texts)
        for i, text in enumerate(corpus):
            if not isinstance(text, str):
                raise InvalidTextError(f"document at index {i} is {type(text).__name__}, expected str")

        engine = DateAnalyzer()
        results: List[DateResult] = [engine.analyze(text) for text in corpus]

        documents = [
            DateDoc(
                index=i,
                dates=list(r.dates),
                date_count=r.date_count,
                hijri_count=r.hijri_count,
                gregorian_count=r.gregorian_count,
                numeric_count=r.numeric_count,
                calendars=list(r.calendars),
                years=list(r.years),
                iso_dates=list(r.iso_dates),
                word_count=r.word_count,
            )
            for i, r in enumerate(results)
        ]

        # Evidence gate: the extractor short-circuits blank documents —
        # empty or whitespace-only.  Every non-blank document IS
        # measured: a date_count of zero is a real zero reading (a
        # date-free document), never a default.
        evidential_indices = [i for i, text in enumerate(corpus) if text.strip()]
        evidenced = len(evidential_indices)
        unevidenced = len(documents) - evidenced

        total_dates = sum(documents[idx].date_count for idx in evidential_indices)
        docs_with_dates = sum(1 for idx in evidential_indices if documents[idx].date_count > 0)

        date_counts_values = [documents[idx].date_count for idx in evidential_indices]

        def _mean_and_std(values: List[int]) -> Tuple[float, float]:
            if not values:
                return 0.0, 0.0
            mean = sum(values) / len(values)
            variance = (sum((v - mean) ** 2 for v in values) / len(values)) if len(values) > 1 else 0.0
            return mean, variance**0.5

        mean_date_count, date_count_std = _mean_and_std(date_counts_values)

        # Calendar kinds aggregated count-first with lexicographic ties
        # for cross-process determinism.
        calendar_counts: Dict[str, int] = {}
        for idx in evidential_indices:
            for span in documents[idx].dates:
                calendar_counts[span.kind] = calendar_counts.get(span.kind, 0) + 1
        calendar_distribution = {
            kind: count for kind, count in sorted(calendar_counts.items(), key=lambda kv: (-kv[1], kv[0]))
        }

        # Years aggregated by corpus-wide occurrence; ties resolve to
        # the earlier (smaller) year.
        year_counts: Dict[int, int] = {}
        for idx in evidential_indices:
            for span in documents[idx].dates:
                if span.year is not None:
                    year_counts[span.year] = year_counts.get(span.year, 0) + 1
        dominant_years = [
            {"year": year, "occurrences": count}
            for year, count in sorted(year_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:DATE_REPORT_LIMIT]
        ]

        all_years = [year for idx in evidential_indices for year in documents[idx].years]
        earliest_year = min(all_years) if all_years else None
        latest_year = max(all_years) if all_years else None

        most_dated: Optional[int] = None
        least_dated: Optional[int] = None
        if evidential_indices:
            count_max = -1
            count_min = 2**31  # beyond any real date count
            for idx in evidential_indices:  # input order → earlier index wins ties
                count = documents[idx].date_count
                if count > count_max:
                    count_max, most_dated = count, idx
                if count < count_min:
                    count_min, least_dated = count, idx

        recommendations: List[str] = []
        if corpus and evidenced == 0:
            recommendations.append(
                "No date evidence in any document — the texts may be empty or whitespace-only; "
                "verify with dates() on individual documents."
            )
        elif unevidenced > 0:
            recommendations.append(
                f"{unevidenced} document(s) carry no date evidence — review them " "individually with dates()."
            )
        if (
            evidenced > 0
            and most_dated is not None
            and len(documents) > 1
            and documents[most_dated].date_count >= HEAVY_DATE_DOC_THRESHOLD
        ):
            doc = documents[most_dated]
            recommendations.append(
                f"Document at index {most_dated} is the most dated ({doc.date_count} date(s)) — "
                "route it to the fact-check / timeline review first: its date spans carry the "
                "offsets and the ISO conversions."
            )
        if evidenced > 0 and len(documents) > 1 and calendar_distribution:
            top_kind, top_count = next(iter(calendar_distribution.items()))
            recommendations.append(
                f"The corpus leans on {top_kind} dates ({top_count} occurrence(s)) — "
                "route the calendar audit there first."
            )
        if evidenced > 0 and len(documents) > 1 and total_dates == 0:
            recommendations.append(
                "The corpus carries no calendar dates — a date-free collection confirmed; keep "
                "dates() in the pipeline for future intakes."
            )
        if evidenced > 0 and len(documents) > 1 and dominant_years:
            top_year = dominant_years[0]["year"]
            top_count = dominant_years[0]["occurrences"]
            if top_count >= HEAVY_DATE_DOC_THRESHOLD:
                recommendations.append(
                    f"Year {top_year} appears {top_count} time(s) across the corpus — if the "
                    "coverage is retrospective, decide a temporal-scope policy before re-ingesting."
                )
        if evidenced > 0 and len(documents) > 1:
            mixed = [idx for idx in evidential_indices if documents[idx].mixed_calendar()]
            if mixed:
                recommendations.append(
                    f"{len(mixed)} document(s) mix Hijri and Gregorian dates — verify the "
                    "conversion alignment: the engine's gregorian_iso/hijri_iso fields carry a "
                    "±1-day tabular-conversion note."
                )

        return DateCorpusReport(
            texts_count=len(corpus),
            documents=documents,
            evidenced=evidenced,
            unevidenced=unevidenced,
            total_dates=total_dates,
            docs_with_dates=docs_with_dates,
            mean_date_count=round(mean_date_count, 4),
            date_count_std=round(date_count_std, 4),
            calendar_distribution=calendar_distribution,
            dominant_years=dominant_years,
            earliest_year=earliest_year,
            latest_year=latest_year,
            most_dated=most_dated,
            least_dated=least_dated,
            recommendations=recommendations,
        )


def analyze_corpus_dates(texts: Iterable[str]) -> DateCorpusReport:
    """One-call corpus dates — thin wrapper over :class:`DateCorpusAnalyzer`.

    Example
    -------
    >>> report = analyze_corpus_dates(
    ...     ["غادر يوم 15/3/2024 إلى الرياض", "العلم نور والعمل ثمرة النجاح."]
    ... )
    >>> report.texts_count
    2
    >>> report.unevidenced
    0
    """
    return DateCorpusAnalyzer().analyze(texts)


__all__ = [
    "DATE_REPORT_LIMIT",
    "HEAVY_DATE_DOC_THRESHOLD",
    "DateCorpusAnalyzer",
    "DateCorpusReport",
    "DateDoc",
    "analyze_corpus_dates",
]
