"""The one-call corpus readability surface (since 1.57.0).

One function that answers, in a single call, the question every
content-desk triage, curriculum builder and simplification pipeline
asks about an incoming collection: **how hard is every document to
read, which difficulty does the corpus lean towards, and which
documents carry no readability evidence at all?**::

    from aranorm import corpus_readability

    report = corpus_readability(texts)       # one call over the whole collection
    report.documents[0].score                # per-document difficulty verdict
    report.label_counts                      # corpus-wide per-label totals
    report.mean_score                        # corpus-wide mean score
    report.dominant_label                    # the corpus' leaning
    report.easiest                           # triage entry point
    report.hardest                           # triage entry point
    report.unevidenced                       # documents with no readability evidence

The surface reuses the exact engine the assessment toolkit has always
exposed — :class:`~aranorm.analysis.readability.ArabicReadabilityAnalyzer`
with its five weighted components (sentence length, word length,
vocabulary richness, complexity markers, diacritic density) and the
Flesch-inspired 0–100 Arabic Readability Score where higher is easier —
with zero drift: the per-document verdicts inside the report agree
field-for-field with ``analyze_readability(t)`` for every document
(minus the echoed ``text_preview``).  On top of the per-document
evidence the surface adds the corpus aggregates the toolkit never
computed as one report: the corpus-wide per-label totals in canonical
label order, the mean score with its spread, the dominant difficulty
label with its document count (ties resolve to the earlier canonical
label), the easiest and hardest documents with the earlier-index tie
rule, and the honest evidenced / unevidenced split — an empty or
wordless document (label ``unknown``, score 0.0) is reported as
*without readability evidence*, never a confident verdict.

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
:func:`~aranorm.corpus_emotions.corpus_emotions` and
:func:`~aranorm.corpus_entities.corpus_entities`.  An empty iterable
is valid and returns an empty report (``texts_count == 0``,
``dominant_label is None``, ``summary() == "Empty corpus."``).

Examples
--------
>>> from aranorm import corpus_readability
>>> texts = [
...     "ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.",
...     "أعلنت الوزارة عن خطة إصلاح شاملة تستهدف إعادة هيكلة القطاع بما يخدم التنمية المستدامة.",
...     "...",
... ]
>>> report = corpus_readability(texts)
>>> report.texts_count
3
>>> report.dominant_label in ("very_easy", "easy", "moderate", "complex", "very_complex")
True
>>> corpus_readability([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.readability import (
    READABILITY_LABELS,
    ArabicReadabilityAnalyzer,
    ReadabilityCorpusAnalyzer,
    ReadabilityCorpusReport,
    ReadabilityDoc,
    ReadabilityResult,
    analyze_corpus_readability,
    analyze_readability,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "READABILITY_LABELS",
    "ArabicReadabilityAnalyzer",
    "ReadabilityCorpusAnalyzer",
    "ReadabilityCorpusReport",
    "ReadabilityDoc",
    "ReadabilityResult",
    "analyze_corpus_readability",
    "analyze_readability",
    "corpus_readability",
]


def corpus_readability(texts: Iterable[str]) -> ReadabilityCorpusReport:
    """Score the readability of every document in a collection and aggregate.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    ReadabilityCorpusReport
        Per-document verdicts in ``documents`` (the 0–100 FARS score,
        the difficulty label and all sentence / word / vocabulary /
        complexity metrics — field-identical to ``analyze_readability(t)``
        apart from the echoed ``text_preview``), the corpus-wide
        ``label_counts`` (canonical label order), the ``mean_score``
        with its ``score_std`` spread, the ``dominant_label`` with
        ``dominant_count`` (ties resolve to the earlier canonical
        label), the ``easiest`` / ``hardest`` triage entry points with
        the earlier-index tie rule, the honest ``evidenced`` /
        ``unevidenced`` split and actionable ``recommendations``.
        Carries ``to_dict()`` / ``to_json()`` / ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_readability
    >>> report = corpus_readability(["الكتاب جيد.", "مدرسة"])
    >>> report.texts_count
    2
    >>> report.evidenced
    2
    """
    if isinstance(texts, str):
        raise InvalidTextError("corpus_readability() expects an iterable of str documents, got a single str")
    return ReadabilityCorpusAnalyzer().analyze(texts)
