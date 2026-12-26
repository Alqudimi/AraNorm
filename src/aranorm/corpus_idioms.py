"""The one-call corpus idiom surface (since 1.67.0).

One function that answers, in a single call, the question every
editorial desk, register-audit pipeline and pre-publication gate asks
about an incoming Arabic collection: **which documents lean on idioms
and fixed expressions, which canonical forms and categories the corpus
leans on, and which documents read boilerplate in their fixed
phrasing?**::

    from aranorm import corpus_idioms

    report = corpus_idioms(texts)           # one call over the whole collection
    report.documents[0].idiom_spans         # per-document idioms with exact offsets
    report.total_idioms                     # corpus-wide fixed-expression load
    report.mean_idiom_count                 # corpus-wide mean idiom count
    report.most_idiomatic                   # triage entry point
    report.plainest                         # triage entry point
    report.dominant_idioms                  # what the detector fired on
    report.category_distribution            # دعاء / استدراك / زمن / ... mix
    report.unevidenced                      # blank documents, honestly reported

The surface reuses the exact rule-based idiom detector the library has
always exposed — :class:`~aranorm.analysis.idiom_analyzer.IdiomAnalyzer`
with its curated fixed-expression dictionary and its variant-tolerant
matching — with zero drift: the per-document verdicts inside the report
agree field-for-field with ``idioms(t)`` for every document it measures
(the report is position-addressed, not text-addressed: the engine's
echoed ``original_text`` stays out, while the offset spans stay
source-true — ``text[span.start:span.end] == span.text``).  On top of
the per-document evidence the surface adds the corpus aggregates the
single-text surface never computed as one report: the corpus-wide
``total_idioms``, the mean ``idiom_count`` with its population spread,
the dominant idioms (deduplicated to their canonical dictionary form)
ranked by corpus-wide occurrence, the aggregated
``category_distribution`` ranked count-descending with lexicographic
ties, the most-idiomatic / plainest triage entry points, and the
honest evidenced / unevidenced split — the gate is engine-native: the
detector short-circuits blank documents, so they are covered by
``unevidenced``, while every non-blank document IS measured — an
``idiom_count`` of zero is a real zero reading (no fixed expressions
found), never a default.

Idioms are *not* spelling errors even when their words would
individually look like mistakes — a corpus with heavy idiom coverage
and a :func:`~aranorm.corpus_spelling.corpus_spelling` pass should be
read together: the idiom spans here name exactly which offsets the
spelling pass must skip.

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
:func:`~aranorm.corpus_loanwords.corpus_loanwords` and
:func:`~aranorm.corpus_roots.corpus_roots`.  An empty iterable is
valid and returns an empty report (``texts_count == 0``,
``most_idiomatic is None``, ``summary() == "Empty corpus."``).

Examples
--------
>>> from aranorm import corpus_idioms
>>> texts = [
...     "إن شاء الله سافر غداً على أي حال",
...     "العلم نور والعمل ثمرة النجاح.",
...     "إن شاء الله يوفقهم",
...     "   ",
... ]
>>> report = corpus_idioms(texts)
>>> report.texts_count
4
>>> (report.evidenced, report.unevidenced)
(3, 1)
>>> report.total_idioms
3
>>> corpus_idioms([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.idiom_corpus import (
    BOILERPLATE_IDIOM_THRESHOLD,
    HEAVY_IDIOM_DOC_THRESHOLD,
    IDIOM_REPORT_LIMIT,
    IdiomCorpusAnalyzer,
    IdiomCorpusReport,
    IdiomDoc,
    analyze_corpus_idioms,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "BOILERPLATE_IDIOM_THRESHOLD",
    "HEAVY_IDIOM_DOC_THRESHOLD",
    "IDIOM_REPORT_LIMIT",
    "IdiomCorpusAnalyzer",
    "IdiomCorpusReport",
    "IdiomDoc",
    "analyze_corpus_idioms",
    "corpus_idioms",
]


def corpus_idioms(texts: Iterable[str]) -> IdiomCorpusReport:
    """Detect idioms and fixed expressions across a corpus and aggregate.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    IdiomCorpusReport
        Per-document verdicts in ``documents`` (the offset-addressable
        ``idiom_spans`` with exact source-true offsets, the
        ``idiom_count``, the ``unique_idioms`` in first-occurrence
        order and the ``categories`` — zero drift with ``idioms(t)``
        for every carried field), the honest ``evidenced`` /
        ``unevidenced`` split, the corpus-wide ``total_idioms`` over
        the ``docs_with_idioms`` documents that carry any, the
        ``mean_idiom_count`` with its population spread over the
        documents with evidence, the ``dominant_idioms`` ranked by
        corpus-wide occurrence over their canonical dictionary form,
        the aggregated ``category_distribution``, the
        ``most_idiomatic`` / ``plainest`` triage entry points with the
        earlier-index tie rule and actionable ``recommendations``.
        Carries ``to_dict()`` / ``to_json()`` / ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_idioms
    >>> report = corpus_idioms(["إن شاء الله سافر", "العلم نور"])
    >>> report.texts_count
    2
    >>> report.evidenced
    2
    """
    if isinstance(texts, str):
        raise InvalidTextError("corpus_idioms() expects an iterable of str documents, got a single str")
    return IdiomCorpusAnalyzer().analyze(texts)
