"""The one-call corpus quality surface (since 1.62.0).

One function that answers, in a single call, the question every
content-desk triage, corpus curator and preprocessing pipeline asks
about an incoming collection: **how clean is every document, which
quality band does the corpus lean towards, and which documents carry
no quality evidence at all?**::

    from aranorm import corpus_quality

    report = corpus_quality(texts)         # one call over the whole collection
    report.documents[0].label              # per-document quality verdict
    report.label_counts                    # corpus-wide per-band totals
    report.mean_score                      # corpus-wide mean quality score
    report.weakest_component               # the corpus' dominant weakness
    report.dominant_label                  # the corpus' leaning
    report.best_quality                    # triage entry point
    report.worst_quality                   # triage entry point
    report.unevidenced                     # documents with no quality evidence

The surface reuses the exact scorer the assessment toolkit has always
exposed — :class:`~aranorm.analysis.quality_score.QualityScoreAnalyzer`
with its eight weighted components (spelling, consistency,
lexical_balance, readability, diacritics, rhetorical_richness,
structural_balance, rhetorical_depth), the aggregated issues and
suggestions and the ``excellent`` / ``good`` / ``fair`` / ``poor``
band label — with zero drift: the per-document verdicts inside the
report agree field-for-field with ``quality(t)`` for every document.
On top of the per-document evidence the surface adds the corpus
aggregates the toolkit never computed as one report: the corpus-wide
per-band totals in canonical band order, the mean score over all
documents with its population spread, the per-component corpus means
over the documents with evidence with the weakest / strongest
component named, the dominant band with its document count (ties
resolve to the earlier canonical band), the best / worst quality
triage entry points with the earlier-index tie rule, and the honest
evidenced / unevidenced split — a document without a single Arabic
letter (empty, whitespace-only, punctuation-only, digit-only or
Latin-only) is reported as *without quality evidence*, never a
confident verdict: the scorer's composite for such texts is its
zero-content default, not a measurement.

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
:func:`~aranorm.corpus_keywords.corpus_keywords` and
:func:`~aranorm.corpus_complexity.corpus_complexity`.  An empty
iterable is valid and returns an empty report (``texts_count == 0``,
``dominant_label is None``, ``summary() == "Empty corpus."``).

Examples
--------
>>> from aranorm import corpus_quality
>>> texts = [
...     "هذا نص عربي خالٍ من الأخطاء الإملائية، مكتوب بجُمل قصيرة واضحة ومرتبة.",
...     "الكتاب جميل والمحتوى مفيد للقارئ العربي.",
...     "...",
... ]
>>> report = corpus_quality(texts)
>>> report.texts_count
3
>>> report.dominant_label in ("excellent", "good", "fair", "poor")
True
>>> corpus_quality([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.quality_corpus import (
    QUALITY_COMPONENTS,
    QUALITY_LABELS,
    QualityCorpusAnalyzer,
    QualityCorpusReport,
    QualityDoc,
    analyze_corpus_quality,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "QUALITY_COMPONENTS",
    "QUALITY_LABELS",
    "QualityCorpusAnalyzer",
    "QualityCorpusReport",
    "QualityDoc",
    "analyze_corpus_quality",
    "corpus_quality",
]


def corpus_quality(texts: Iterable[str]) -> QualityCorpusReport:
    """Profile the quality of every document and aggregate the corpus report.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    QualityCorpusReport
        Per-document verdicts in ``documents`` (the composite score,
        the ``excellent`` / ``good`` / ``fair`` / ``poor`` band, the
        eight weighted components, the aggregated issues and
        suggestions and the analyzed character length — field-identical
        to ``quality(t)``), the corpus-wide ``label_counts`` (canonical
        band order), the ``mean_score`` over all documents with its
        ``score_std`` population spread, the per-component
        ``mean_component_scores`` over the documents with evidence with
        the ``weakest_component`` / ``strongest_component`` named, the
        ``dominant_label`` with ``dominant_count`` (ties resolve to the
        earlier canonical band), the ``best_quality`` /
        ``worst_quality`` triage entry points with the earlier-index
        tie rule, the honest ``evidenced`` / ``unevidenced`` split and
        actionable ``recommendations``.  Carries ``to_dict()`` /
        ``to_json()`` / ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_quality
    >>> report = corpus_quality(["الكتاب جيد.", "مدرسة"])
    >>> report.texts_count
    2
    >>> report.evidenced
    2
    """
    if isinstance(texts, str):
        raise InvalidTextError("corpus_quality() expects an iterable of str documents, got a single str")
    return QualityCorpusAnalyzer().analyze(texts)
