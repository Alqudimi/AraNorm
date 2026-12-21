"""Corpus-wide temporal timeline over the calendar-date engine (since 1.53.0).

One engine that answers, in a single pass over a collection, the temporal
question every news archive, ticketing queue and RAG pipeline asks:
**which time period does each document come from, what span does the
corpus cover, and which documents carry no date evidence at all?**

The surface reuses the exact engine the date toolkit has always exposed —
:class:`~aranorm.analysis.date_analyzer.DateAnalyzer` with its Hijri,
Gregorian and numeric patterns — with zero drift:
``analyze_dates(t)`` agrees field-for-field with the per-document verdict
inside the corpus report for every document.  On top of the per-document
evidence the engine adds the corpus aggregates the toolkit never
computed as one report: the chronological year and month distributions
(counting date instances, keys ascending), the earliest / latest
Gregorian ISO span, the peak year (ties resolve to the earlier year),
and the honest dated / undated split — a document with zero detected
dates is reported as *without date evidence*, never invented.

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Documents keep input order, distributions are
built in ascending chronological order, and the same corpus produces
byte-identical JSON in every process.

Validation contract: a single ``str`` is rejected (pass a one-element
list) and non-``str`` members raise
:class:`~aranorm.exceptions.InvalidTextError`.  An empty iterable is
valid and returns an empty report (``texts_count == 0``, ``peak_year is
None``, ``summary() == "Empty corpus."``).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional

from aranorm.analysis.date_analyzer import DateAnalyzer
from aranorm.exceptions import InvalidTextError

__all__ = [
    "TimelineAnalyzer",
    "TimelineDoc",
    "TimelineReport",
    "analyze_timeline",
]


@dataclass
class TimelineDoc:
    """Per-document date evidence inside a :class:`TimelineReport`."""

    index: int  # position of the document in the input
    date_count: int
    hijri_count: int
    gregorian_count: int
    numeric_count: int
    calendars: List[str]  # sorted distinct kinds present ("gregorian", "hijri", "numeric")
    years: List[int]  # sorted distinct resolvable years of this document
    iso_dates: List[str]  # Gregorian ISO strings in found order

    def to_dict(self) -> Dict[str, object]:
        return {
            "index": self.index,
            "date_count": self.date_count,
            "hijri_count": self.hijri_count,
            "gregorian_count": self.gregorian_count,
            "numeric_count": self.numeric_count,
            "calendars": list(self.calendars),
            "years": list(self.years),
            "iso_dates": list(self.iso_dates),
        }


@dataclass
class TimelineReport:
    """Corpus-wide temporal timeline report (since 1.53.0).

    Attributes
    ----------
    texts_count:
        Number of documents in the input.
    documents:
        One :class:`TimelineDoc` per input document, in input order.
    total_dates:
        Number of calendar-date instances found across the whole corpus
        (a document mentioning two dates contributes two).
    year_counts:
        ``"YYYY" -> date-instance count`` over the corpus; keys follow
        ascending chronological order so the report is deterministic.
    month_counts:
        ``"YYYY-MM" -> date-instance count`` from Gregorian ISO dates;
        keys ascending chronological order.
    earliest:
        Earliest Gregorian ISO date found (``None`` when no ISO date).
    latest:
        Latest Gregorian ISO date found (``None`` when no ISO date).
    peak_year:
        The year carrying the most date instances (``None`` for an empty
        corpus or when no year resolves); ties resolve to the earlier year.
    peak_count:
        How many date instances fall in ``peak_year``.
    dated:
        Documents with at least one detected date.
    undated:
        Documents with zero detected dates (honest split, never invented).
    recommendations:
        Deterministic, actionable next steps.
    """

    texts_count: int
    documents: List[TimelineDoc] = field(default_factory=list)
    total_dates: int = 0
    year_counts: Dict[str, int] = field(default_factory=dict)
    month_counts: Dict[str, int] = field(default_factory=dict)
    earliest: Optional[str] = None
    latest: Optional[str] = None
    peak_year: Optional[str] = None
    peak_count: int = 0
    dated: int = 0
    undated: int = 0
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, object]:
        return {
            "texts_count": self.texts_count,
            "documents": [d.to_dict() for d in self.documents],
            "total_dates": self.total_dates,
            "year_counts": dict(self.year_counts),
            "month_counts": dict(self.month_counts),
            "earliest": self.earliest,
            "latest": self.latest,
            "peak_year": self.peak_year,
            "peak_count": self.peak_count,
            "dated": self.dated,
            "undated": self.undated,
            "recommendations": list(self.recommendations),
        }

    def to_json(self, *, indent: Optional[int] = 2) -> str:
        import json

        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    def summary(self) -> str:
        if self.texts_count == 0:
            return "Empty corpus."
        if not self.year_counts:
            return (
                f"Timeline: {self.texts_count} text(s) — {self.total_dates} date(s) found "
                f"but no resolvable year; {self.dated} dated + {self.undated} without date evidence."
            )
        span = ""
        if self.earliest and self.latest:
            span = f", spanning {self.earliest} to {self.latest}"
        return (
            f"Timeline: {self.texts_count} text(s) — {self.total_dates} date(s) across "
            f"{len(self.year_counts)} year(s){span}; peak year {self.peak_year} "
            f"({self.peak_count}); {self.dated} dated + {self.undated} without date evidence."
        )


class TimelineAnalyzer:
    """Corpus-wide temporal timeline over :class:`DateAnalyzer` (since 1.53.0).

    Extracts every calendar date from every document with the exact
    default :class:`DateAnalyzer` engine (zero drift with
    :func:`analyze_dates`), then aggregates the per-document evidence
    into a corpus report: chronological year and month distributions,
    the earliest / latest Gregorian ISO span, the peak year and the
    dated / undated split.  Fully deterministic: the same corpus
    produces byte-identical JSON in every process.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.
    """

    def analyze(self, texts: Iterable[str]) -> TimelineReport:
        if isinstance(texts, str):
            raise InvalidTextError("TimelineAnalyzer.analyze() expects an iterable of str documents, got a single str")
        corpus = list(texts)
        for i, text in enumerate(corpus):
            if not isinstance(text, str):
                raise InvalidTextError(f"document at index {i} is {type(text).__name__}, expected str")

        results = DateAnalyzer().analyze_batch(corpus)

        documents = [
            TimelineDoc(
                index=i,
                date_count=r.date_count,
                hijri_count=r.hijri_count,
                gregorian_count=r.gregorian_count,
                numeric_count=r.numeric_count,
                calendars=list(r.calendars),
                years=list(r.years),
                iso_dates=list(r.iso_dates),
            )
            for i, r in enumerate(results)
        ]

        total_dates = sum(d.date_count for d in documents)

        year_counts: Dict[str, int] = {}
        years_sorted = sorted({s.year for r in results for s in r.dates if s.year is not None})
        for year in years_sorted:
            year_counts[str(year)] = sum(1 for r in results for s in r.dates if s.year == year)

        iso_list = [s.gregorian_iso for r in results for s in r.dates if s.gregorian_iso]
        month_counts: Dict[str, int] = {}
        months_sorted = sorted({iso[:7] for iso in iso_list})
        for month in months_sorted:
            month_counts[month] = sum(1 for iso in iso_list if iso[:7] == month)

        earliest = min(iso_list) if iso_list else None
        latest = max(iso_list) if iso_list else None

        peak_year: Optional[str] = None
        peak_count = 0
        for year in years_sorted:  # ascending order → earlier year wins ties
            count = year_counts[str(year)]
            if count > peak_count:
                peak_year, peak_count = str(year), count

        dated = sum(1 for d in documents if d.date_count > 0)
        undated = len(documents) - dated

        recommendations: List[str] = []
        if corpus and dated == 0:
            recommendations.append(
                "No calendar dates found in any document — the texts may be undated "
                "content or use formats outside the supported patterns; verify with "
                "analyze_dates() on individual documents."
            )
        elif undated > 0:
            recommendations.append(
                f"{undated} document(s) carry no date evidence — review them " "individually with analyze_dates()."
            )
        if len(year_counts) == 1 and len(documents) > 1:
            recommendations.append(
                f"The whole corpus sits in one year ({peak_year}) — route it as a "
                "single-period collection or diversify the corpus."
            )
        if len(year_counts) > 1:
            first_year, last_year = years_sorted[0], years_sorted[-1]
            recommendations.append(
                f"Wide temporal span ({first_year}-{last_year}) — bucket documents by "
                "year from year_counts, drill into months with month_counts, or group "
                "same-period documents with cluster()."
            )

        return TimelineReport(
            texts_count=len(corpus),
            documents=documents,
            total_dates=total_dates,
            year_counts=year_counts,
            month_counts=month_counts,
            earliest=earliest,
            latest=latest,
            peak_year=peak_year,
            peak_count=peak_count,
            dated=dated,
            undated=undated,
            recommendations=recommendations,
        )


def analyze_timeline(texts: Iterable[str]) -> TimelineReport:
    """One-call corpus temporal timeline — thin wrapper over
    :class:`TimelineAnalyzer`.

    Example
    -------
    >>> report = analyze_timeline(["غادر في 15 مارس 2024", "أقيم المؤتمر في 2023/11/02"])
    >>> report.texts_count
    2
    >>> report.peak_year  # tie between 2023 and 2024 -> earlier year wins
    '2023'
    >>> report.undated
    0
    """
    return TimelineAnalyzer().analyze(texts)
