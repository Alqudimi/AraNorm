"""The one-call corpus temporal timeline surface (since 1.53.0).

One function that answers, in a single call, the temporal question every
news archive, ticketing queue and RAG-routing pipeline asks about an
incoming collection: **which time period does each document come from,
what span does the corpus cover, and which documents carry no date
evidence at all?**::

    from aranorm import timeline

    report = timeline(texts)          # one call over the whole collection
    report.documents[0].iso_dates     # ['2024-03-15'] — per-document evidence
    report.year_counts                # {'2023': 1, '2024': 2, ...} ascending
    report.peak_year                  # the corpus' busiest year
    report.undated                    # documents with zero date evidence

The surface reuses the exact engine the date toolkit has always
exposed — :class:`~aranorm.analysis.date_analyzer.DateAnalyzer` with its
Hijri, Gregorian and numeric patterns — with zero drift: the
per-document verdicts inside the report agree field-for-field with
``analyze_dates(t)`` for every document.  On top of the per-document
evidence the surface adds the corpus aggregates the toolkit never
computed as one report: the chronological year and month distributions
(counting date instances, keys ascending), the earliest / latest
Gregorian ISO span, the peak year (ties resolve to the earlier year),
and the honest dated / undated split — a document with zero detected
dates is reported as *without date evidence*, never invented.

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Documents keep input order, the distributions
follow ascending chronological order, and the same corpus produces
byte-identical JSON in every process.

Validation contract: a single ``str`` is rejected (pass a one-element
list) and non-``str`` members raise
:class:`~aranorm.exceptions.InvalidTextError` — identical to
:func:`~aranorm.batch.batch`, :func:`~aranorm.dedupe.dedupe`,
:func:`~aranorm.search.search`, :func:`~aranorm.cluster.cluster` and
:func:`~aranorm.corpus_topics.corpus_topics`.  An empty iterable is
valid and returns an empty report (``texts_count == 0``, ``peak_year is
None``, ``summary() == "Empty corpus."``).
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.timeline_analyzer import (
    TimelineAnalyzer,
    TimelineDoc,
    TimelineReport,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "TimelineAnalyzer",
    "TimelineDoc",
    "TimelineReport",
    "timeline",
]


def timeline(texts: Iterable[str]) -> TimelineReport:
    """Extract the temporal evidence of every document and aggregate it.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    TimelineReport
        Per-document evidence in ``documents`` (date counts by calendar,
        distinct years, Gregorian ISO dates), the corpus
        ``year_counts`` / ``month_counts`` (ascending chronological
        order), the ``earliest`` / ``latest`` ISO span, the ``peak_year``
        with ``peak_count``, the honest ``dated`` / ``undated`` split and
        actionable ``recommendations``.  Carries ``to_dict()`` /
        ``to_json()`` / ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import timeline
    >>> report = timeline(["غادر في 15 مارس 2024", "أقيم المؤتمر في 2023/11/02"])
    >>> report.texts_count
    2
    >>> sorted(report.year_counts)
    ['2023', '2024']
    """
    if isinstance(texts, str):
        raise InvalidTextError("timeline() expects an iterable of str documents, got a single str")
    return TimelineAnalyzer().analyze(texts)
