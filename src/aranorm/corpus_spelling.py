"""The one-call corpus spelling surface (since 1.64.0).

One function that answers, in a single call, the question every
content desk, data-cleaning pipeline and pre-processing gate asks
about an incoming collection: **which documents carry spelling issues,
what is the corpus-wide error load, and which documents need a
correction pass first?**::

    from aranorm import corpus_spelling

    report = corpus_spelling(texts)        # one call over the whole collection
    report.documents[0].corrected_text     # per-document corrected form
    report.error_rate                      # corpus-wide error load
    report.mean_correct_ratio              # corpus-wide mean cleanliness
    report.most_error_prone                # triage entry point
    report.cleanest                        # triage entry point
    report.dominant_corrections            # what the rule table fired on
    report.dominant_categories             # hamza / waw / alef / typo mix
    report.unevidenced                     # documents with no spelling evidence

The surface reuses the exact rule-based spell-checker the library has
always exposed — :class:`~aranorm.analysis.spelling_report.SpellingAnalyzer`
over :class:`~aranorm.processors.spelling_processor.SpellingProcessor`
with its unambiguous, high-precision correction table — with zero
drift: the per-document verdicts inside the report agree field-for-field
with ``analyze_spelling(t)`` for every document.  On top of the
per-document evidence the surface adds the corpus aggregates the
single-text surface never computed as one report: the corpus-wide
``error_rate`` (total applied corrections / total Arabic words over the
documents with evidence), the mean ``correct_ratio`` with its
population spread, the total issue / word / rule counts and the
distinct correction pairs, the dominant corrections ranked by
corpus-wide occurrence, the aggregated correction-category
distribution, the most-error-prone / cleanest triage entry points with
the earlier-index tie rule, and the honest evidenced / unevidenced
split — a document without a single Arabic letter (empty,
whitespace-only, punctuation-only, digit-only or Latin-only) is
covered by ``unevidenced`` instead: the rule table only fires on
Arabic words, so such documents yield the engine's zero-content
defaults (``total_words == 0``, zero issues and the flattering
``correct_ratio == 1.0``), not a cleanliness reading.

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
:func:`~aranorm.corpus_quality.corpus_quality` and
:func:`~aranorm.corpus_summarize.corpus_summarize`.  An empty iterable is
valid and returns an empty report (``texts_count == 0``,
``most_error_prone is None``, ``summary() == "Empty corpus."``).

Examples
--------
>>> from aranorm import corpus_spelling
>>> texts = [
...     "الاعلام بالزبط مسئولية الجميع في الموضوع.",
...     "الاقتصاد يدفع التنمية والافراد يستفيدون.",
...     "مرحبا",
...     "",
... ]
>>> report = corpus_spelling(texts)
>>> report.texts_count
4
>>> report.documents[0].corrected_text
'الإعلام بالضبط مسؤولية الجميع في الموضوع.'
>>> corpus_spelling([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.spelling_corpus import (
    CLEAN_CORPUS_THRESHOLD,
    ERROR_PRONE_DOC_THRESHOLD,
    SPELLING_CORRECTION_LIMIT,
    SpellingCorpusAnalyzer,
    SpellingCorpusReport,
    SpellingDoc,
    analyze_corpus_spelling,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "CLEAN_CORPUS_THRESHOLD",
    "ERROR_PRONE_DOC_THRESHOLD",
    "SPELLING_CORRECTION_LIMIT",
    "SpellingCorpusAnalyzer",
    "SpellingCorpusReport",
    "SpellingDoc",
    "analyze_corpus_spelling",
    "corpus_spelling",
]


def corpus_spelling(texts: Iterable[str]) -> SpellingCorpusReport:
    """Spell-check every document and aggregate the corpus report.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    SpellingCorpusReport
        Per-document verdicts in ``documents`` (the ``corrected_text``,
        the issue and rule counts, the ``correct_ratio``, the
        ``corrections`` with their categories and the
        ``category_distribution`` — zero drift with ``analyze_spelling(t)``
        for every carried field), the honest ``evidenced`` /
        ``unevidenced`` split, the corpus-wide ``error_rate``, the
        ``mean_correct_ratio`` with its ``correct_ratio_std`` over the
        documents with evidence, the ``total_words`` / ``total_issues`` /
        ``total_unique_rules`` / ``distinct_corrections`` counts, the
        ``dominant_corrections`` ranked by corpus-wide occurrence, the
        aggregated ``dominant_categories``, the ``most_error_prone`` /
        ``cleanest`` triage entry points with the earlier-index tie rule
        and actionable ``recommendations``.  Carries ``to_dict()`` /
        ``to_json()`` / ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_spelling
    >>> report = corpus_spelling(["الاعلام بالزبط مسئولية الجميع", "الاقتصاد يدفع التنمية"])
    >>> report.texts_count
    2
    >>> report.evidenced
    2
    """
    if isinstance(texts, str):
        raise InvalidTextError("corpus_spelling() expects an iterable of str documents, got a single str")
    return SpellingCorpusAnalyzer().analyze(texts)
