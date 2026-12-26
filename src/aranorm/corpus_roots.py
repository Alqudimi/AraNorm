"""The one-call corpus root-derivation surface (since 1.67.0).

One function that answers, in a single call, the question every
language desk, editorial pipeline and pre-publication gate asks about
an incoming Arabic collection: **which documents derive their
vocabulary richly from distinct trilateral roots, how much derivation
texture the corpus carries overall, and which documents read templated
or boilerplate?**::

    from aranorm import corpus_roots

    report = corpus_roots(texts)            # one call over the whole collection
    report.documents[0].root_count          # per-document verdicts, zero drift with roots()
    report.corpus_unique_roots              # the corpus-wide derivation vocabulary
    report.mean_diversity                   # corpus-wide mean diversity index
    report.richest                          # triage entry point
    report.most_repetitive                  # triage entry point
    report.dominant_roots                   # what the root extractor fired on
    report.label_distribution               # root_rich / moderate / sparse mix
    report.unevidenced                      # documents without derivation evidence

The surface reuses the exact deterministic root-density analyzer the
library has always exposed —
:class:`~aranorm.analysis.root_density_analyzer.RootDensityAnalyzer`
over the pattern-matching root extractor embedded in
:mod:`aranorm.utils.root_extractor` — with zero drift: the
per-document verdicts inside the report agree field-for-field with
``roots(t)`` for every document.  On top of the per-document evidence
the surface adds the corpus aggregates the single-text surface never
computed as one report: the corpus-wide distinct-root vocabulary, the
mean ``unique_roots`` / ``hapax_ratio`` / ``diversity_index`` with
their population spreads, the dominant roots ranked by corpus-wide
occurrence, the aggregated ``label_distribution``, the richest /
most-repetitive triage entry points with the earlier-index tie rule,
and the honest evidenced / unevidenced split — the gate is
engine-native: the analyzer returns its zero-content default when
fewer than :data:`~aranorm.analysis.root_corpus.ROOT_MIN_WORDS`
content tokens are examined, so a document below that gate (empty,
stop-words-only, digit-only or Latin-only) is covered by
``unevidenced``, never a measurement.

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
:func:`~aranorm.corpus_idioms.corpus_idioms`.  An empty iterable is
valid and returns an empty report (``texts_count == 0``,
``richest is None``, ``summary() == "Empty corpus."``).

Examples
--------
>>> from aranorm import corpus_roots
>>> texts = [
...     "يكتب الكاتب كتاباً ويقرأ القارئ قراءة",
...     "العلم نور والعمل ثمرة النجاح.",
...     "١٢٣ ٤٥٦",
...     "",
... ]
>>> report = corpus_roots(texts)
>>> report.texts_count
4
>>> (report.evidenced, report.unevidenced)
(2, 2)
>>> corpus_roots([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.root_corpus import (
    REPETITIVE_DIVERSITY_THRESHOLD,
    ROOT_LABEL_ORDER,
    ROOT_MIN_WORDS,
    ROOT_REPORT_LIMIT,
    RootCorpusAnalyzer,
    RootCorpusReport,
    RootDoc,
    analyze_corpus_roots,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "REPETITIVE_DIVERSITY_THRESHOLD",
    "ROOT_LABEL_ORDER",
    "ROOT_MIN_WORDS",
    "ROOT_REPORT_LIMIT",
    "RootCorpusAnalyzer",
    "RootCorpusReport",
    "RootDoc",
    "analyze_corpus_roots",
    "corpus_roots",
]


def corpus_roots(texts: Iterable[str]) -> RootCorpusReport:
    """Aggregate trilateral-root derivation texture across a corpus.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    RootCorpusReport
        Per-document verdicts in ``documents`` (the engine's
        ``root_count``, ``unique_roots``, ``hapax_ratio``, ``top_root``,
        ``diversity_index`` and ``label`` — zero drift with ``roots(t)``
        for every carried field), the honest ``evidenced`` /
        ``unevidenced`` split, the corpus-wide ``corpus_unique_roots``
        derivation vocabulary over the ``total_examined`` content
        tokens, the mean ``unique_roots`` / ``hapax_ratio`` /
        ``diversity_index`` with their population spreads over the
        documents with evidence, the ``dominant_roots`` ranked by
        corpus-wide occurrence, the aggregated ``label_distribution``,
        the ``richest`` / ``most_repetitive`` triage entry points with
        the earlier-index tie rule and actionable ``recommendations``.
        Carries ``to_dict()`` / ``to_json()`` / ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_roots
    >>> report = corpus_roots(["يكتب الكاتب كتاباً", "العلم نور والعمل ثمرة النجاح"])
    >>> report.texts_count
    2
    >>> report.evidenced
    2
    """
    if isinstance(texts, str):
        raise InvalidTextError("corpus_roots() expects an iterable of str documents, got a single str")
    return RootCorpusAnalyzer().analyze(texts)
