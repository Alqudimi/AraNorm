"""The one-call corpus entities surface (since 1.56.0).

One function that answers, in a single call, the question every
news-desk triage, knowledge-graph builder and RAG-recipe asks about an
incoming collection: **which entities does every document carry, which
entity type does the corpus center on, and which documents carry no
entity evidence at all?**::

    from aranorm import corpus_entities

    report = corpus_entities(texts)          # one call over the whole collection
    report.documents[0].entity_count         # per-document entity verdict
    report.type_counts                       # corpus-wide per-type totals
    report.top_entities                      # ranked (surface, type) mentions
    report.dominant_type                     # the corpus' leaning
    report.most_entities                     # triage entry point
    report.unevidenced                       # documents with zero entities

The surface reuses the exact engine the extraction toolkit has always
exposed — :class:`~aranorm.analysis.entity_analyzer.EntityAnalyzer`
with its six typed detectors (person, location, organization, money,
date, phone) and character-offset spans — with zero drift: the
per-document verdicts inside the report agree field-for-field with
``analyze_entities(t)`` for every document (minus the echoed
``original_text``).  On top of the per-document evidence the surface
adds the corpus aggregates the toolkit never computed as one report:
the corpus-wide per-type totals in canonical type order, the ranked
``(surface, type)`` mention table with per-entry document indices, the
dominant entity type with its mention count (ties resolve to the
earlier canonical type), the richest document with the earlier-index
tie rule, and the honest evidenced / unevidenced split — a document
with zero entities is reported as *without entity evidence*, never
invented.

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Documents keep input order, the mention table
follows first-occurrence order for ties, and the same corpus produces
byte-identical JSON in every process.

Validation contract: a single ``str`` is rejected (pass a one-element
list) and non-``str`` members raise
:class:`~aranorm.exceptions.InvalidTextError` — identical to
:func:`~aranorm.batch.batch`, :func:`~aranorm.dedupe.dedupe`,
:func:`~aranorm.search.search`, :func:`~aranorm.cluster.cluster`,
:func:`~aranorm.corpus_topics.corpus_topics`,
:func:`~aranorm.timeline.timeline`,
:func:`~aranorm.corpus_sentiment.corpus_sentiment` and
:func:`~aranorm.corpus_emotions.corpus_emotions`.  An empty iterable
is valid and returns an empty report (``texts_count == 0``,
``dominant_type is None``, ``summary() == "Empty corpus."``).

Examples
--------
>>> from aranorm import corpus_entities
>>> texts = [
...     "زار الرئيس القاهرة أمس والتقى وزير الخارجية",
...     "أعلنت وزارة الصحة عن خطة جديدة",
...     "الاجتماع يوم الاثنين",
... ]
>>> report = corpus_entities(texts)
>>> report.texts_count
3
>>> report.dominant_type in ("person", "location", "organization", "money", "date", "phone")
True
>>> corpus_entities([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.entity_analyzer import (
    ENTITY_TYPES,
    EntityAnalyzer,
    EntityAnalysisResult,
    EntityCorpusAnalyzer,
    EntityCorpusReport,
    EntityDoc,
    EntitySpan,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "ENTITY_TYPES",
    "EntityAnalyzer",
    "EntityAnalysisResult",
    "EntityCorpusAnalyzer",
    "EntityCorpusReport",
    "EntityDoc",
    "EntitySpan",
    "corpus_entities",
]


def corpus_entities(texts: Iterable[str]) -> EntityCorpusReport:
    """Extract the entities of every document in a collection and aggregate.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    EntityCorpusReport
        Per-document verdicts in ``documents`` (typed spans with
        character offsets, the ``by_type`` grouping and all per-type
        counts — field-identical to ``analyze_entities(t)`` apart from
        the echoed ``original_text``), the corpus-wide ``type_counts``
        (canonical type order), the ranked ``top_entities`` mention
        table (count-descending with first-occurrence ties, each entry
        carrying its document indices), the ``dominant_type`` with
        ``dominant_type_count``, the ``most_entities`` triage entry
        point, the honest ``evidenced`` / ``unevidenced`` split and
        actionable ``recommendations``.  Carries ``to_dict()`` /
        ``to_json()`` / ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_entities
    >>> report = corpus_entities(["زار الرئيس القاهرة أمس", "خطة جديدة"])
    >>> report.texts_count
    2
    >>> report.type_counts["person"] >= 1
    True
    """
    if isinstance(texts, str):
        raise InvalidTextError("corpus_entities() expects an iterable of str documents, got a single str")
    return EntityCorpusAnalyzer().analyze(texts)
