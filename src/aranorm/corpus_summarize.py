"""The one-call corpus summarization surface (since 1.63.0).

One function that answers, in a single call, the question every
content desk, digest builder and RAG pipeline asks about an incoming
collection: **what is every document actually saying, how much of the
corpus survives the extractive cut, and which documents are so verbose
that summarization discards most of them?**::

    from aranorm import corpus_summarize

    report = corpus_summarize(texts)      # one call over the whole collection
    report.documents[0].summary_text      # per-document extractive summary
    report.corpus_compression_ratio       # total kept words / total original words
    report.mean_compression               # corpus-wide mean compression
    report.most_verbose                   # triage entry point
    report.most_succinct                  # triage entry point
    report.dominant_keywords              # what the selection keyed on
    report.unevidenced                    # documents with no summarization evidence

The surface reuses the exact engine the summarization toolkit has
always exposed — :class:`~aranorm.analysis.summarizer.ArabicTextSummarizer`
with its TF-IDF sentence scoring, the lead-position bonus and the
stop-word filtering — with zero drift: the per-document verdicts
inside the report agree field-for-field with ``summarize(t)`` for
every document.  On top of the per-document evidence the surface adds
the corpus aggregates the toolkit never computed as one report: the
aggregate word compression over the documents with evidence (total
kept words / total original words), the mean compression with its
population spread, the total sentence counts, the most-verbose /
most-succinct triage entry points with the earlier-index tie rule, the
dominant keywords ranked by document frequency, and the honest
evidenced / unevidenced split — a document without a single Arabic
letter (empty, whitespace-only, punctuation-only, digit-only or
Latin-only) is covered by ``unevidenced`` instead: the extractor's
TF-IDF selection scores sentences via Arabic content words, so such
documents yield the engine's zero-content defaults (an empty summary
or a pass-through with compression 0.0), not a compression reading.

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
:func:`~aranorm.corpus_complexity.corpus_complexity` and
:func:`~aranorm.corpus_quality.corpus_quality`.  An empty iterable is
valid and returns an empty report (``texts_count == 0``,
``most_verbose is None``, ``summary() == "Empty corpus."``).

Examples
--------
>>> from aranorm import corpus_summarize
>>> texts = [
...     "العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. من جد وجد. "
...     "ومن زرع حصد. النجاح يحتاج صبراً. الصبر مفتاح الفرج.",
...     "الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المستمرة على مر العصور. "
...     "وتتقلص الأسواق وترتفع الأسعار. لكن الأمل يبقى راسخاً عند كثير من الباحثين.",
...     "مرحبا",
...     "",
... ]
>>> report = corpus_summarize(texts)
>>> report.texts_count
4
>>> report.documents[0].summary_text
'العلم نور. يفتح العقل أبواب الفهم.'
>>> report.corpus_compression_ratio
0.413
>>> corpus_summarize([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.summary_corpus import (
    LEAN_CORPUS_THRESHOLD,
    SUMMARY_KEYWORD_LIMIT,
    VERBOSE_DOC_THRESHOLD,
    SummaryCorpusAnalyzer,
    SummaryCorpusReport,
    SummaryDoc,
    analyze_corpus_summarize,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "LEAN_CORPUS_THRESHOLD",
    "SUMMARY_KEYWORD_LIMIT",
    "VERBOSE_DOC_THRESHOLD",
    "SummaryCorpusAnalyzer",
    "SummaryCorpusReport",
    "SummaryDoc",
    "analyze_corpus_summarize",
    "corpus_summarize",
]


def corpus_summarize(texts: Iterable[str]) -> SummaryCorpusReport:
    """Summarize every document and aggregate the corpus report.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    SummaryCorpusReport
        Per-document verdicts in ``documents`` (the extractive
        ``summary_text``, the kept ``summary_sentences`` with their
        TF-IDF ``sentence_scores``, the sentence counts, the
        ``compression_ratio`` and the ``top_keywords`` — zero drift
        with ``summarize(t)`` for every carried field), the honest
        ``evidenced`` / ``unevidenced`` split, the ``mean_compression``
        with its ``compression_std`` over the documents with evidence,
        the aggregate ``corpus_compression_ratio`` (total kept words /
        total original words), the ``total_original_sentences`` /
        ``total_summary_sentences`` counts, the ``most_verbose`` /
        ``most_succinct`` triage entry points with the earlier-index
        tie rule, the ``dominant_keywords`` ranked by document
        frequency and actionable ``recommendations``.  Carries
        ``to_dict()`` / ``to_json()`` / ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_summarize
    >>> report = corpus_summarize(["الكتاب جميل والمحتوى مفيد للقارئ العربي.", "مرحبا"])
    >>> report.texts_count
    2
    >>> report.evidenced
    2
    """
    if isinstance(texts, str):
        raise InvalidTextError("corpus_summarize() expects an iterable of str documents, got a single str")
    return SummaryCorpusAnalyzer().analyze(texts)
