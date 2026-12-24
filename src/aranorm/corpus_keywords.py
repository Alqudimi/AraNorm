"""The one-call corpus keyword surface (since 1.60.0).

One function that answers, in a single call, the question every Arabic
corpus builder, content curator and topic-aware pipeline asks about an
incoming collection: **which words dominate every document, which terms
characterize the whole corpus, and which documents yield no keyword
evidence at all?**::

    from aranorm import corpus_keywords

    report = corpus_keywords(texts)          # one call over the whole collection
    report.documents[0].top_keywords          # per-document keyword verdict
    report.corpus_top_terms                   # ranked [term, total_freq, doc_freq]
    report.shared_terms                       # terms carried by 2+ documents
    report.vocabulary_size                    # distinct canonical keys
    report.total_content_tokens               # content-word occurrences
    report.mean_coverage                      # mean keyword coverage
    report.most_dense                         # triage entry point (highest coverage)
    report.least_dense                        # triage entry point (lowest coverage)
    report.unevidenced                        # documents with no keyword evidence

The surface reuses the exact engine the single-text
:func:`~aranorm.analyze_keywords` surface has always used — the
stop-word-filtered TF scorer with conservative clitic grouping
(``والطاقة`` / ``للطاقة`` / ``الطاقة`` share one canonical key) — with
zero drift: the per-document verdicts inside the report agree
field-for-field with ``analyze_keywords(t).to_dict()``.  On top of the
per-document evidence the surface adds the corpus aggregates the
single-text surface never computed as one report: the corpus-wide
ranked vocabulary table over the same canonical keys, the shared-term
table naming what the corpus is about, the vocabulary and content-token
totals, the mean coverage, the most-dense and least-dense documents
with the earlier-index tie rule, and the honest evidenced /
unevidenced split — a document that yields no keyword (empty,
punctuation-only, stop-words-only or too short) is reported as
*without keyword evidence*, never an invented verdict.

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
:func:`~aranorm.corpus_dialects.corpus_dialects` and
:func:`~aranorm.corpus_style.corpus_style`.  An empty
iterable is valid and returns an empty report (``texts_count == 0``,
empty ``corpus_top_terms``, ``summary() == "Empty corpus."``).

Examples
--------
>>> from aranorm import corpus_keywords
>>> texts = [
...     "الطاقة الشمسية مصدر مهم للطاقة النظيفة",
...     "طاقة الرياح طاقة نظيفة ومتجددة",
...     "هذا نص عربي واضح وقصير",
... ]
>>> report = corpus_keywords(texts)
>>> report.texts_count
3
>>> report.corpus_top_terms[0][0]
'طاقة'
>>> corpus_keywords([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.keyword_corpus import (
    KeywordCorpusAnalyzer,
    KeywordCorpusReport,
    KeywordDoc,
    analyze_corpus_keywords,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "KeywordCorpusAnalyzer",
    "KeywordCorpusReport",
    "KeywordDoc",
    "analyze_corpus_keywords",
    "corpus_keywords",
]


def corpus_keywords(texts: Iterable[str]) -> KeywordCorpusReport:
    """Extract the keywords of every document in a collection and aggregate.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    KeywordCorpusReport
        Per-document verdicts in ``documents`` (the keyword table with
        scores, ``top_keywords``, ``keyword_count``,
        ``content_word_count``, ``stop_word_count`` and
        ``coverage_ratio`` — field-identical to
        ``analyze_keywords(t).to_dict()`` apart from the echoed text),
        the corpus-wide ranked ``corpus_top_terms`` table ``[term,
        total_freq, doc_freq]`` over the engine's canonical keys, the
        ``shared_terms`` table (terms carried by 2+ documents), the
        ``vocabulary_size`` and ``total_content_tokens`` totals, the
        ``mean_coverage`` over all documents, the ``most_dense`` /
        ``least_dense`` triage entry points with the earlier-index tie
        rule, the honest ``evidenced`` / ``unevidenced`` split and
        actionable ``recommendations``.  Carries ``to_dict()`` /
        ``to_json()`` / ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_keywords
    >>> report = corpus_keywords(["الطاقة الشمسية مهمة للطاقة النظيفة", "طاقة الرياح طاقة نظيفة"])
    >>> report.texts_count
    2
    >>> report.evidenced
    2
    """
    if isinstance(texts, str):
        raise InvalidTextError("corpus_keywords() expects an iterable of str documents, got a single str")
    return KeywordCorpusAnalyzer().analyze(texts)
