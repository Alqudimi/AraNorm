"""The one-call corpus rhetorical-figure surface (since 1.68.0).

One function that answers, in a single call, the question every
literary desk, style-audit pipeline and content-grading gate asks
about an incoming Arabic collection: **which documents lean on
rhetorical figures (simile, antithesis, synonymy, refrain), how much
figurative texture the corpus carries overall, and which documents
read plain and literal?**::

    from aranorm import corpus_figurative

    report = corpus_figurative(texts)       # one call over the whole collection
    report.documents[0].figure_index        # per-document verdicts, zero drift with figurate()
    report.total_figures                    # corpus-wide figurative load
    report.figure_distribution              # tashbih / tibaq / taraduf / takrir mix
    report.label_distribution               # plain / moderate / rich mix
    report.most_figurative                  # triage entry point
    report.most_literal                     # triage entry point
    report.unevidenced                      # blank documents, honestly reported

The surface reuses the exact rule-based figurative-language detector
the library has always exposed —
:class:`~aranorm.analysis.figurate_analyzer.FigurateAnalyzer` with its
simile / tibaq / taraduf / takrir detection — with zero drift: the
per-document verdicts inside the report agree field-for-field with
``figurate(t)`` for every document it measures (the report is
position-addressed, not text-addressed: the engine's ``traces`` echo
stays out — it repeats the detector's own weight configuration — while
the offset-true ``occurrences`` stay source-true).  On top of the
per-document evidence the surface adds the corpus aggregates the
single-text surface never computed as one report: the corpus-wide
``total_figures`` over ``docs_with_figures``, the mean
``figure_index`` with its population spread, the aggregated
``figure_distribution`` ranked count-descending with lexicographic
ties, the aggregated ``label_distribution`` in the canonical richness
order (plain / moderate / rich), the most-figurative / most-literal
triage entry points, and the honest evidenced / unevidenced split —
the gate is engine-native: the detector returns its zero default for
blank documents, so they are covered by ``unevidenced``, while every
non-blank document IS measured — a zero ``figure_index`` is a real
zero reading (a plain, literal document), never a default.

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
``most_figurative is None``, ``summary() == "Empty corpus."``).

Examples
--------
>>> from aranorm import corpus_figurative
>>> texts = [
...     "كالسهم ينطلق الصبر عناد البعوض والعلم نور والجهل ظلام",
...     "العلم نور والعمل ثمرة النجاح.",
...     "   ",
... ]
>>> report = corpus_figurative(texts)
>>> report.texts_count
3
>>> (report.evidenced, report.unevidenced)
(2, 1)
>>> report.total_figures
2
>>> corpus_figurative([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.figurative_corpus import (
    FIGURE_LABEL_ORDER,
    HEAVY_FIGURE_DOC_THRESHOLD,
    FigurativeCorpusAnalyzer,
    FigurativeCorpusReport,
    FigurativeDoc,
    analyze_corpus_figurative,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "FIGURE_LABEL_ORDER",
    "HEAVY_FIGURE_DOC_THRESHOLD",
    "FigurativeCorpusAnalyzer",
    "FigurativeCorpusReport",
    "FigurativeDoc",
    "analyze_corpus_figurative",
    "corpus_figurative",
]


def corpus_figurative(texts: Iterable[str]) -> FigurativeCorpusReport:
    """Aggregate rhetorical-figure texture across a corpus.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    FigurativeCorpusReport
        Per-document verdicts in ``documents`` (the detector's
        ``figure_index``, ``label``, ``figures``, offset-true
        ``occurrences``, the four per-figure counts,
        ``takrir_words`` and ``word_count`` — zero drift with
        ``figurate(t)`` for every carried field), the honest
        ``evidenced`` / ``unevidenced`` split, the corpus-wide
        ``total_figures`` over ``docs_with_figures``, the mean
        ``figure_index`` with its population spread over the documents
        with evidence, the aggregated ``figure_distribution`` and
        ``label_distribution``, the ``most_figurative`` /
        ``most_literal`` triage entry points with the earlier-index
        tie rule and actionable ``recommendations``.  Carries
        ``to_dict()`` / ``to_json()`` / ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_figurative
    >>> report = corpus_figurative(
    ...     ["كالسهم ينطلق الصبر عناد البعوض والعلم نور والجهل ظلام", "العلم نور والعمل ثمرة النجاح."]
    ... )
    >>> report.texts_count
    2
    >>> report.evidenced
    2
    """
    if isinstance(texts, str):
        raise InvalidTextError("corpus_figurative() expects an iterable of str documents, got a single str")
    return FigurativeCorpusAnalyzer().analyze(texts)
