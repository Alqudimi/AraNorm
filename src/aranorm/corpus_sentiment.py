"""The one-call corpus sentiment surface (since 1.54.0).

One function that answers, in a single call, the question every review
inbox, feedback queue and RAG-triage pipeline asks about an incoming
collection: **how does every document feel, what tone does the corpus
lean towards, and which documents carry no tone evidence at all?**::

    from aranorm import corpus_sentiment

    report = corpus_sentiment(texts)          # one call over the whole collection
    report.documents[0].score                 # 0.9 — per-document verdict
    report.label_counts                       # {'positive': 2, 'negative': 1, ...}
    report.dominant_label                     # the corpus' leaning
    report.most_negative                      # triage entry point
    report.toneless                           # documents with zero polarity words

The surface reuses the exact engine the insights toolkit has always
exposed — :class:`~aranorm.analysis.sentiment_analyzer.SentimentAnalyzer`
with its built-in lexicons, intensifiers and negation window — with zero
drift: the per-document verdicts inside the report agree field-for-field
with ``analyze_sentiment(t)`` for every document.  On top of the
per-document evidence the surface adds the corpus aggregates the toolkit
never computed as one report: the label distribution (keys in
first-occurrence order so the report is deterministic), the dominant
label with its count (ties resolve to the earlier first occurrence), the
mean sentiment score, the most positive / most negative documents, and
the honest toned / toneless split — a document with zero polarity words
is reported as *without tone evidence*, never as a confident "neutral"
verdict.

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Documents keep input order, the distribution
follows first-occurrence order, and the same corpus produces
byte-identical JSON in every process.

Validation contract: a single ``str`` is rejected (pass a one-element
list) and non-``str`` members raise
:class:`~aranorm.exceptions.InvalidTextError` — identical to
:func:`~aranorm.batch.batch`, :func:`~aranorm.dedupe.dedupe`,
:func:`~aranorm.search.search`, :func:`~aranorm.cluster.cluster`,
:func:`~aranorm.corpus_topics.corpus_topics` and
:func:`~aranorm.timeline.timeline`.  An empty iterable is valid and
returns an empty report (``texts_count == 0``, ``dominant_label is
None``, ``summary() == "Empty corpus."``).

Examples
--------
>>> from aranorm import corpus_sentiment
>>> texts = [
...     "المنتج ممتاز جداً وخدمة العملاء رائعة",
...     "وصل الطلب متأخراً والتغليف كان سيئاً",
...     "أنا سعيد بالتجربة والفريق متعاون",
...     "الجهاز فشل بعد يومين من الاستخدام",
...     "الشحنة وصلت يوم الثلاثاء",
...     "شكراً لكم على المتابعة",
... ]
>>> report = corpus_sentiment(texts)
>>> report.texts_count
6
>>> report.dominant_label
'positive'
>>> report.dominant_count
3
>>> report.label_counts
{'positive': 3, 'negative': 2, 'neutral': 1}
>>> [(d.index, d.label) for d in report.documents]
[(0, 'positive'), (1, 'negative'), (2, 'positive'), (3, 'negative'), (4, 'neutral'), (5, 'positive')]
>>> (report.toned, report.toneless)
(5, 1)
>>> report.most_negative
3
>>> report.summary()
'Sentiment: 6 text(s) — dominant "positive" (3 doc(s)), mean score +0.17; 5 toned + 1 without tone evidence.'
>>> corpus_sentiment([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.sentiment_analyzer import (
    SentimentAnalyzer,
    SentimentResult,
    SentimentCorpusAnalyzer,
    SentimentCorpusReport,
    SentimentDoc,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "SentimentAnalyzer",
    "SentimentResult",
    "SentimentCorpusAnalyzer",
    "SentimentCorpusReport",
    "SentimentDoc",
    "corpus_sentiment",
]


def corpus_sentiment(texts: Iterable[str]) -> SentimentCorpusReport:
    """Score the sentiment of every document in a collection and aggregate.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    SentimentCorpusReport
        Per-document verdicts in ``documents`` (score, label, confidence,
        positive/negative/intensifier/negated words — field-identical to
        ``analyze_sentiment(t)``), the corpus ``label_counts``
        (first-occurrence key order), the ``dominant_label`` with
        ``dominant_count``, the ``mean_score``, the ``most_positive`` /
        ``most_negative`` triage entry points, the honest ``toned`` /
        ``toneless`` split and actionable ``recommendations``.  Carries
        ``to_dict()`` / ``to_json()`` / ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_sentiment
    >>> report = corpus_sentiment(["المنتج ممتاز جداً", "الخدمة كانت سيئة"])
    >>> [d.label for d in report.documents]
    ['positive', 'negative']
    """
    if isinstance(texts, str):
        raise InvalidTextError("corpus_sentiment() expects an iterable of str documents, got a single str")
    return SentimentCorpusAnalyzer().analyze(texts)
