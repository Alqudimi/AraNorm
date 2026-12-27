"""The one-call corpus quantification surface (since 1.69.0).

One function that answers, in a single call, the question every
newsroom, data desk and fact-checking pipeline asks about an incoming
Arabic collection: **which documents are data-backed (quantified) and
which read vague, how much quantification texture the corpus carries
overall, which numeral systems and number categories it leans on, and
which numeric expressions dominate?**::

    from aranorm import corpus_numbers

    report = corpus_numbers(texts)         # one call over the whole collection
    report.documents[0].number_count       # per-document verdicts, zero drift with numbers()
    report.total_numbers                   # corpus-wide quantification evidence
    report.corpus_numeric_density          # length-weighted number load
    report.category_distribution           # western / arabic-indic / written / ... mix
    report.dominant_numbers                # what the extractor fired on
    report.most_quantified                 # triage entry point
    report.least_quantified                # triage entry point
    report.unevidenced                     # blank documents, honestly reported

The surface reuses the exact rule-based numeric extractor the library
has always exposed — :class:`~aranorm.analysis.numeric_analyzer.NumericAnalyzer`
with its Western / Arabic-Indic / written / percentage / currency /
time / ordinal detection — with zero drift: the per-document verdicts
inside the report agree field-for-field with ``numbers(t)`` for every
document it measures (``NumericResult`` carries no echoed text, so the
whole surface transfers: the offset-true numeric spans —
``text[span.start:span.end] == span.text`` — the per-category counts,
the ``digit_system_mix`` signal, the per-document ``numeric_density``
and the ``word_count``).  On top of the per-document evidence the
surface adds the corpus aggregates the single-text surface never
computed as one report: the corpus-wide ``total_numbers`` over
``docs_with_numbers``, the mean ``number_count`` with its population
spread, the length-weighted ``corpus_numeric_density`` over
``total_words``, the aggregated ``category_distribution`` ranked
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
:func:`~aranorm.corpus_roots.corpus_roots`,
:func:`~aranorm.corpus_idioms.corpus_idioms` and
:func:`~aranorm.corpus_dates.corpus_dates`.  An empty iterable is
valid and returns an empty report (``texts_count == 0``,
``most_quantified is None``, ``summary() == "Empty corpus."``).

Examples
--------
>>> from aranorm import corpus_numbers
>>> texts = [
...     "في عام 2023 بلغ عدد السكان 10 ملايين بنسبة 25%.",
...     "العلم نور والعمل ثمرة النجاح.",
...     "    ",
... ]
>>> report = corpus_numbers(texts)
>>> report.texts_count
3
>>> (report.evidenced, report.unevidenced)
(2, 1)
>>> report.total_numbers
4
>>> corpus_numbers([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.numeric_corpus import (
    CLEAN_CORPUS_THRESHOLD,
    HEAVY_NUMBER_DOC_THRESHOLD,
    NUMBERS_REPORT_LIMIT,
    NUMBER_CATEGORY_ORDER,
    NumbersCorpusAnalyzer,
    NumbersCorpusReport,
    NumberDoc,
    analyze_corpus_numbers,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "CLEAN_CORPUS_THRESHOLD",
    "HEAVY_NUMBER_DOC_THRESHOLD",
    "NUMBERS_REPORT_LIMIT",
    "NUMBER_CATEGORY_ORDER",
    "NumbersCorpusAnalyzer",
    "NumbersCorpusReport",
    "NumberDoc",
    "analyze_corpus_numbers",
    "corpus_numbers",
]


def corpus_numbers(texts: Iterable[str]) -> NumbersCorpusReport:
    """Aggregate quantification (numeric expressions) across a corpus.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    NumbersCorpusReport
        Per-document verdicts in ``documents`` (the extractor's numeric
        spans with their offsets, the per-category counts, the
        ``digit_system_mix`` signal, the per-document ``numeric_density``
        and the ``word_count`` — zero drift with ``numbers(t)`` for
        every carried field), the honest ``evidenced`` /
        ``unevidenced`` split, the corpus-wide ``total_numbers`` over
        ``docs_with_numbers``, the mean ``number_count`` with its
        population spread over the documents with evidence, the
        length-weighted ``corpus_numeric_density`` over ``total_words``,
        the aggregated ``category_distribution``, the
        ``dominant_numbers`` table, the ``most_quantified`` /
        ``least_quantified`` triage entry points with the earlier-index
        tie rule and actionable ``recommendations``.  Carries
        ``to_dict()`` / ``to_json()`` / ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_numbers
    >>> report = corpus_numbers(["في عام 2023 بلغ عدد السكان 10 ملايين.", "العلم نور والعمل ثمرة النجاح."])
    >>> report.texts_count
    2
    >>> report.evidenced
    2
    """
    if isinstance(texts, str):
        raise InvalidTextError("corpus_numbers() expects an iterable of str documents, got a single str")
    return NumbersCorpusAnalyzer().analyze(texts)
