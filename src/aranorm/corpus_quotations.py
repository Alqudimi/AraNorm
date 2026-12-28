"""The one-call corpus quotation surface (since 1.72.0).

One function that answers, in a single call, the question every editor,
sourcing desk and dialogue analyst asks about an incoming Arabic
collection: **which documents quote the most (reportage /
interview-heavy), which read plain, which quotation conventions
dominate the corpus voice, which quoted passages recur across
documents, and where should a dialogue / sourcing review start?**::

    from aranorm import corpus_quotations

    report = corpus_quotations(texts)    # one call over the whole collection
    report.documents[0].quotation_ratio  # per-document verdicts, zero drift with quotation()
    report.total_spans                   # corpus-wide quotation evidence
    report.label_distribution            # the engine's quoted / partially_quoted / plain mix
    report.dominant_conventions          # the conventions the corpus leans on
    report.dominant_quotes               # the quoted passages that recur — recycled citations
    report.most_quoted                   # triage entry point
    report.least_quoted                  # triage entry point
    report.quoted_docs                   # documents reading quoted on the engine label
    report.unevidenced                   # blank documents, honestly reported

The surface reuses the exact quotation engine the library has always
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
evidence the corpus decisions need.  On top of the per-document
evidence the surface adds the corpus aggregates the single-text
surface never computed as one report: the corpus-wide ``total_spans``
over ``docs_with_quotes``, the honest ``total_partial_count`` /
``docs_with_partial`` unclosed-mark audit, the mean ``quotation_ratio``
with its population spread over the documents with evidence, the
aggregated ``label_distribution`` ranked count-descending with
lexicographic ties, the ``dominant_conventions`` table ranked by
corpus-wide occurrence, the ``dominant_quotes`` recycled-citation
table, the most-quoted / least-quoted triage entry points, and the
honest evidenced / unevidenced split — the gate is engine-native: the
engine yields its zero defaults on blank documents, so they are
covered by ``unevidenced``, while every non-blank document IS
measured — a ``quotation_ratio`` of ``0.0`` is a real zero reading
(plain prose), never a default.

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
:func:`~aranorm.corpus_idioms.corpus_idioms`,
:func:`~aranorm.corpus_dates.corpus_dates`,
:func:`~aranorm.corpus_figurative.corpus_figurative`,
:func:`~aranorm.corpus_numbers.corpus_numbers`,
:func:`~aranorm.corpus_pronouns.corpus_pronouns` and
:func:`~aranorm.corpus_rhythm.corpus_rhythm`.  An empty iterable is
valid and returns an empty report (``texts_count == 0``,
``most_quoted is None``, ``summary() == "Empty corpus."``).

Examples
--------
>>> from aranorm import corpus_quotations
>>> texts = [
...     'قال المدير: «سنحقق النمو المستهدف هذا العام» أمام المجلس.',
...     'صرح المتحدث: "العمل ركيزة التقدم" في المؤتمر.',
...     'العلم نور والعمل ثمرة النجاح.',
...     "    ",
... ]
>>> report = corpus_quotations(texts)
>>> report.texts_count
4
>>> (report.evidenced, report.unevidenced)
(3, 1)
>>> report.total_spans
2
>>> corpus_quotations([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.quotation_corpus import (
    QUOTATION_REPORT_LIMIT,
    QUOTATION_ROUTING_RATIO,
    QuotationCorpusAnalyzer,
    QuotationCorpusReport,
    QuotationDoc,
    analyze_corpus_quotations,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "QUOTATION_REPORT_LIMIT",
    "QUOTATION_ROUTING_RATIO",
    "QuotationCorpusAnalyzer",
    "QuotationCorpusReport",
    "QuotationDoc",
    "analyze_corpus_quotations",
    "corpus_quotations",
]


def corpus_quotations(texts: Iterable[str]) -> QuotationCorpusReport:
    """Aggregate quotation and direct-speech signals across a corpus.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    QuotationCorpusReport
        Per-document verdicts in ``documents`` (the engine's
        ``quotation_ratio``, ``label``, ``quotation_types``, the compact
        ``span_texts`` evidence list, ``partial_count``,
        ``word_count`` and ``quoted_words`` — zero drift with
        ``quotation(t)`` for every carried field), the honest
        ``evidenced`` / ``unevidenced`` split, the corpus-wide
        ``total_spans`` over ``docs_with_quotes``, the
        ``total_partial_count`` / ``docs_with_partial`` unclosed-mark
        audit, the mean ``quotation_ratio`` with its population spread
        over the documents with evidence, the aggregated
        ``label_distribution``, the ``dominant_conventions`` table, the
        ``dominant_quotes`` recycled-citation table, the
        ``most_quoted`` / ``least_quoted`` triage entry points with the
        earlier-index tie rule, the count of quote-heavy documents on
        the engine's own label and actionable ``recommendations``.
        Carries ``to_dict()`` / ``to_json()`` / ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_quotations
    >>> report = corpus_quotations(
    ...     ['قال المدير: «سنحقق النمو المستهدف هذا العام» أمام المجلس.',
    ...      'العلم نور والعمل ثمرة النجاح.']
    ... )
    >>> report.texts_count
    2
    >>> report.evidenced
    2
    """
    if isinstance(texts, str):
        raise InvalidTextError("corpus_quotations() expects an iterable of str documents, got a single str")
    return QuotationCorpusAnalyzer().analyze(texts)
