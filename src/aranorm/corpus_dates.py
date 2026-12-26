"""The one-call corpus temporal-coverage surface (since 1.68.0).

One function that answers, in a single call, the question every
newsroom, fact-checking desk and digital-humanities pipeline asks
about an incoming Arabic collection: **which documents carry calendar
dates, which calendars the corpus leans on (Hijri / Gregorian / bare
numeric), which years dominate the coverage window, and which
documents are date-free?**::

    from aranorm import corpus_dates

    report = corpus_dates(texts)            # one call over the whole collection
    report.documents[0].date_count          # per-document verdicts, zero drift with dates()
    report.total_dates                      # corpus-wide temporal evidence
    report.calendar_distribution            # hijri / gregorian / numeric mix
    report.dominant_years                   # what the extractor fired on
    (report.earliest_year, report.latest_year)   # the coverage window
    report.most_dated                       # triage entry point
    report.least_dated                      # triage entry point
    report.unevidenced                      # blank documents, honestly reported

The surface reuses the exact rule-based date extractor the library has
always exposed — :class:`~aranorm.analysis.date_analyzer.DateAnalyzer`
with its Hijri + Gregorian + numeric detection and its tabular
conversion — with zero drift: the per-document verdicts inside the
report agree field-for-field with ``dates(t)`` for every document it
measures (``DateResult`` carries no echoed text, so the whole surface
transfers: the offset-true date records —
``text[span.start:span.end] == span.raw`` — the per-kind counts, the
``calendars`` view, the ``years`` vocabulary, the ``iso_dates`` stream
and the ``word_count``).  On top of the per-document evidence the
surface adds the corpus aggregates the single-text surface never
computed as one report: the corpus-wide ``total_dates`` over
``docs_with_dates``, the mean ``date_count`` with its population
spread, the aggregated ``calendar_distribution`` ranked
count-descending with lexicographic ties, the ``dominant_years`` table
ranked by corpus-wide occurrence, the corpus temporal window
``earliest_year`` / ``latest_year``, the most-dated / least-dated
triage entry points, and the honest evidenced / unevidenced split —
the gate is engine-native: the extractor short-circuits blank
documents, so they are covered by ``unevidenced``, while every
non-blank document IS measured — a ``date_count`` of zero is a real
zero reading (a date-free document), never a default.

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Documents keep input order and the same
corpus produces byte-identical JSON in every process.

Validation contract: a single ``str`` is rejected (pass a one-element
list) and non-``str`` members raise
:class:`~aranorm.exceptions.InvalidTextError` — identical to
:func:`~aranorm.batch.batch`, :func:`~aranorm.dedupe.dedupe`,
:func:`~aranorm.search.search`, :func:`~aranorm.cluster.cluster`,
:func:`~aranorm.corpus_topics.corpus_topics`,
:func:`~aranorm.timeline.timeline`,
:func:`~aranorm.corpus_sentiment.corpus_sentiment`,
:func:`~aranorm.corpus_emotions.corpus_emotions`,
:func:`~aranorm.corpus_entities.corpus_entities`,
:func:`~aranorm.corpus_readability.corpus_readability`,
:func:`~aranorm.corpus_dialects.corpus_dialects`,
:func:`~aranorm.corpus_style.corpus_style`,
:func:`~aranorm.corpus_keywords.corpus_keywords`,
:func:`~aranorm.corpus_complexity.corpus_complexity`,
:func:`~aranorm.corpus_quality.corpus_quality`,
:func:`~aranorm.corpus_summarize.corpus_summarize`,
:func:`~aranorm.corpus_spelling.corpus_spelling`,
:func:`~aranorm.corpus_fillers.corpus_fillers`,
:func:`~aranorm.corpus_loanwords.corpus_loanwords`,
:func:`~aranorm.corpus_roots.corpus_roots` and
:func:`~aranorm.corpus_idioms.corpus_idioms`.  An empty iterable is
valid and returns an empty report (``texts_count == 0``,
``most_dated is None``, ``summary() == "Empty corpus."``).

Examples
--------
>>> from aranorm import corpus_dates
>>> texts = [
...     "غادر يوم 15/3/2024 إلى الرياض، وعاد في 20 مارس 2024.",
...     "العلم نور والعمل ثمرة النجاح.",
...     "    ",
... ]
>>> report = corpus_dates(texts)
>>> report.texts_count
3
>>> (report.evidenced, report.unevidenced)
(2, 1)
>>> report.total_dates
2
>>> corpus_dates([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.date_corpus import (
    DATE_REPORT_LIMIT,
    HEAVY_DATE_DOC_THRESHOLD,
    DateCorpusAnalyzer,
    DateCorpusReport,
    DateDoc,
    analyze_corpus_dates,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "DATE_REPORT_LIMIT",
    "HEAVY_DATE_DOC_THRESHOLD",
    "DateCorpusAnalyzer",
    "DateCorpusReport",
    "DateDoc",
    "analyze_corpus_dates",
    "corpus_dates",
]


def corpus_dates(texts: Iterable[str]) -> DateCorpusReport:
    """Aggregate temporal coverage (calendar dates) across a corpus.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    DateCorpusReport
        Per-document verdicts in ``documents`` (the extractor's
        ``dates`` records with their offsets and ISO conversions, the
        per-kind counts, the ``calendars`` view, the ``years``
        vocabulary, the ``iso_dates`` stream and the ``word_count`` —
        zero drift with ``dates(t)`` for every carried field), the
        honest ``evidenced`` / ``unevidenced`` split, the corpus-wide
        ``total_dates`` over ``docs_with_dates``, the mean
        ``date_count`` with its population spread over the documents
        with evidence, the aggregated ``calendar_distribution``, the
        ``dominant_years`` table with the corpus temporal window
        ``earliest_year`` / ``latest_year``, the ``most_dated`` /
        ``least_dated`` triage entry points with the earlier-index tie
        rule and actionable ``recommendations``.  Carries ``to_dict()``
        / ``to_json()`` / ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_dates
    >>> report = corpus_dates(["غادر يوم 15/3/2024 إلى الرياض", "العلم نور والعمل ثمرة النجاح."])
    >>> report.texts_count
    2
    >>> report.evidenced
    2
    """
    if isinstance(texts, str):
        raise InvalidTextError("corpus_dates() expects an iterable of str documents, got a single str")
    return DateCorpusAnalyzer().analyze(texts)
