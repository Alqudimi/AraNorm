"""The one-call corpus topic-classification surface (since 1.52.0).

One function that answers, in a single call, the question every news
feed, ticketing queue and RAG-routing pipeline asks about an incoming
collection: **what is each document about, what does the corpus lean
towards, and which documents carry no topic evidence at all?**::

    from aranorm import corpus_topics

    report = corpus_topics(texts)               # one call over the whole collection
    report.documents[0].primary_topic    # 'sport' — per-document verdict
    report.distribution                  # {'sport': 2, 'economy': 1, ...}
    report.dominant_topic                # the corpus' leaning
    report.unclassified                  # documents with zero evidence

The surface reuses the exact engine the topic toolkit has always
exposed — :class:`~aranorm.analysis.topic_classifier.TopicClassifier`
with its default lexicons and every built-in topic — with zero drift:
``topics([t]).documents[0]`` agrees with ``analyze_topics(t)`` on the
primary topic, the score, the confidence and the top-3 ranking for
every document.  On top of the per-document verdicts the surface adds
the corpus aggregates the toolkit never computed as one report: the
primary-topic distribution (keys in first-occurrence order so the
report is deterministic), the dominant topic with its count and share
(ties resolve to the earlier first occurrence), and the honest
classified / unclassified split — a document classified ``general``
with a zero score is reported as *without topic evidence*, not as a
confident "general" verdict.

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Documents keep input order, the distribution
follows first-occurrence order, and the same corpus produces
byte-identical JSON in every process.

Validation contract: a single ``str`` is rejected (pass a one-element
list) and non-``str`` members raise
:class:`~aranorm.exceptions.InvalidTextError` — identical to
:func:`~aranorm.batch.batch`, :func:`~aranorm.dedupe.dedupe`,
:func:`~aranorm.search.search` and :func:`~aranorm.cluster.cluster`.
An empty iterable is valid and returns an empty report
(``texts_count == 0``, ``dominant_topic is None``, ``summary() ==
"Empty corpus."``).

Examples
--------
>>> from aranorm import corpus_topics
>>> texts = [
...     "سجل اللاعب الهدف الحاسم في مباراة الأمس وفاز الفريق",
...     "تأهل النادي إلى نهائي الدوري بعد فوز مهم أمام الجمهور",
...     "ارتفعت أسهم البورصة هذا الأسبوع وأعلنت الشركات أرباحاً قياسية",
...     "المحكمة أصدرت حكماً بالبراءة بعد الاستماع لشهادة الشاهد",
...     "شكراً لكم على المتابعة",
... ]
>>> report = corpus_topics(texts)
>>> report.texts_count
5
>>> report.dominant_topic
'sport'
>>> report.dominant_count
2
>>> report.distribution
{'sport': 2, 'economy': 1, 'legal': 1, 'general': 1}
>>> [(d.index, d.primary_topic) for d in report.documents]
[(0, 'sport'), (1, 'sport'), (2, 'economy'), (3, 'legal'), (4, 'general')]
>>> (report.classified, report.unclassified)
(4, 1)
>>> report.summary()
'Topics: 5 text(s) — dominant "sport" (2 doc(s), 40%), 4 classified + 1 without topic evidence.'
>>> corpus_topics([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.topic_classifier import (
    TopicClassifier,
    TopicClassificationResult,
    TopicCorpusAnalyzer,
    TopicCorpusReport,
    TopicDoc,
    TopicScore,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "TopicClassifier",
    "TopicClassificationResult",
    "TopicCorpusAnalyzer",
    "TopicCorpusReport",
    "TopicDoc",
    "TopicScore",
    "corpus_topics",
]


def corpus_topics(texts: Iterable[str]) -> TopicCorpusReport:
    """Classify every document in a collection and aggregate the verdicts.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    TopicCorpusReport
        Per-document verdicts in ``documents`` (topic, score,
        confidence, top-3 topics, matched-lexicon count), the corpus
        ``distribution`` (first-occurrence key order), the
        ``dominant_topic`` with ``dominant_count``, the honest
        ``classified`` / ``unclassified`` split and actionable
        ``recommendations``.  Carries ``to_dict()`` / ``to_json()`` /
        ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_topics
    >>> report = corpus_topics(["سجل اللاعب الهدف الحاسم في مباراة الأمس", "ارتفعت أسهم البورصة"])
    >>> [d.primary_topic for d in report.documents]
    ['sport', 'economy']
    """
    if isinstance(texts, str):
        raise InvalidTextError("corpus_topics() expects an iterable of str documents, got a single str")
    return TopicCorpusAnalyzer().analyze(texts)
