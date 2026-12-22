"""The one-call corpus emotions surface (since 1.55.0).

One function that answers, in a single call, the question every
review-inbox triage, support-queue router and RAG-recipe asks about an
incoming collection: **which emotion does every document carry, what
emotion does the corpus lean towards, and which documents carry no
emotion evidence at all?**::

    from aranorm import corpus_emotions

    report = corpus_emotions(texts)          # one call over the whole collection
    report.documents[0].dominant_emotion      # 'joy' — per-document verdict
    report.emotion_counts                     # corpus-wide per-bucket totals
    report.verdict_counts                     # {'joy': 3, 'sadness': 2, ...}
    report.dominant_emotion                   # the corpus' leaning
    report.most_emotional                     # triage entry point
    report.unevidenced                        # documents with zero emotion matches

The surface reuses the exact engine the assessment toolkit has always
exposed — :class:`~aranorm.analysis.emotion_analyzer.EmotionAnalyzer`
with its eight Plutchik buckets and prefix-aware lexicon matching — with
zero drift: the per-document verdicts inside the report agree
field-for-field with ``analyze_emotions(t)`` for every document (minus
the echoed ``text``).  On top of the per-document evidence the surface
adds the corpus aggregates the toolkit never computed as one report: the
corpus-wide per-bucket totals in canonical bucket order, the
dominant-verdict distribution (keys in first-occurrence order so the
report is deterministic), the dominant verdict with its count (ties
resolve to the earlier first occurrence), the most emotional document
with the earlier-index tie rule, and the honest emotional / unevidenced
split — a document with zero emotion matches is reported as *without
emotion evidence*, never as a confident "neutral" verdict.

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Documents keep input order, the verdict
distribution follows first-occurrence order, and the same corpus
produces byte-identical JSON in every process.

Validation contract: a single ``str`` is rejected (pass a one-element
list) and non-``str`` members raise
:class:`~aranorm.exceptions.InvalidTextError` — identical to
:func:`~aranorm.batch.batch`, :func:`~aranorm.dedupe.dedupe`,
:func:`~aranorm.search.search`, :func:`~aranorm.cluster.cluster`,
:func:`~aranorm.corpus_topics.corpus_topics`,
:func:`~aranorm.timeline.timeline` and
:func:`~aranorm.corpus_sentiment.corpus_sentiment`.  An empty iterable
is valid and returns an empty report (``texts_count == 0``,
``dominant_emotion is None``, ``summary() == "Empty corpus."``).

Examples
--------
>>> from aranorm import corpus_emotions
>>> texts = [
...     "نجاح رائع وممتاز وفرحة كبيرة",
...     "حزن ودموع على الخسارة",
...     "غضب واستياء من التعامل",
...     "خوف وقلق من المستقبل",
...     "الاجتماع يوم الاثنين",
...     "ثقة وأمل بالفريق",
... ]
>>> report = corpus_emotions(texts)
>>> report.texts_count
6
>>> report.dominant_emotion in ("joy", "sadness", "anger", "fear", "trust", "hope")
True
>>> corpus_emotions([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.emotion_analyzer import (
    EmotionAnalyzer,
    EmotionAnalysisResult,
    EmotionCounts,
    EmotionCorpusAnalyzer,
    EmotionCorpusReport,
    EmotionDoc,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "EmotionAnalyzer",
    "EmotionAnalysisResult",
    "EmotionCounts",
    "EmotionCorpusAnalyzer",
    "EmotionCorpusReport",
    "EmotionDoc",
    "corpus_emotions",
]


def corpus_emotions(texts: Iterable[str]) -> EmotionCorpusReport:
    """Classify the emotions of every document in a collection and aggregate.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    EmotionCorpusReport
        Per-document verdicts in ``documents`` (dominant emotion,
        confidence, per-bucket counts, the ``matched_words`` evidence
        chain and ``total_matches`` — field-identical to
        ``analyze_emotions(t)`` apart from the echoed ``text``), the
        corpus-wide per-bucket ``emotion_counts`` (canonical bucket
        order), the ``verdict_counts`` distribution (first-occurrence
        key order), the ``dominant_emotion`` with ``dominant_count``,
        the ``most_emotional`` triage entry point, the honest
        ``emotional`` / ``unevidenced`` split and actionable
        ``recommendations``.  Carries ``to_dict()`` / ``to_json()`` /
        ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_emotions
    >>> report = corpus_emotions(["نجاح رائع", "حزن ودموع"])
    >>> [d.dominant_emotion for d in report.documents]
    ['joy', 'sadness']
    """
    if isinstance(texts, str):
        raise InvalidTextError("corpus_emotions() expects an iterable of str documents, got a single str")
    return EmotionCorpusAnalyzer().analyze(texts)
