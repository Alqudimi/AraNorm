"""The one-call corpus complexity surface (since 1.61.0).

One function that answers, in a single call, the question every
content-desk triage, corpus curator and preprocessing pipeline asks
about an incoming collection: **how morphologically demanding is every
document, which complexity does the corpus lean towards, and which
documents carry no complexity evidence at all?**::

    from aranorm import corpus_complexity

    report = corpus_complexity(texts)      # one call over the whole collection
    report.documents[0].label               # per-document complexity verdict
    report.label_counts                     # corpus-wide per-label totals
    report.mean_avg_word_length             # corpus-wide mean word length
    report.dominant_label                   # the corpus' leaning
    report.most_complex                     # triage entry point
    report.least_complex                    # triage entry point
    report.unevidenced                      # documents with no complexity evidence

The surface reuses the exact engine the lexis toolkit has always
exposed — :class:`~aranorm.analysis.complexity_analyzer.ComplexityAnalyzer`
with its diacritic-insensitive average word length, the fused-form
share, the per-length distribution and the ``simple`` / ``moderate`` /
``complex`` label — with zero drift: the per-document verdicts inside
the report agree field-for-field with ``analyze_complexity(t)`` for
every document.  On top of the per-document evidence the surface adds
the corpus aggregates the toolkit never computed as one report: the
corpus-wide per-label totals in canonical label order, the mean word
length over all documents, the mean fused ratio over the documents
with evidence, the dominant complexity label with its document count
(ties resolve to the earlier canonical label), the most / least
complex triage entry points with the earlier-index tie rule, and the
honest evidenced / unevidenced split — a document with no content
words (empty, punctuation-only or Latin-only) is reported as *without
complexity evidence*, never a confident verdict.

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
:func:`~aranorm.corpus_style.corpus_style` and
:func:`~aranorm.corpus_keywords.corpus_keywords`.  An empty iterable
is valid and returns an empty report (``texts_count == 0``,
``dominant_label is None``, ``summary() == "Empty corpus."``).

Examples
--------
>>> from aranorm import corpus_complexity
>>> texts = [
...     "ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.",
...     "استفاد المستثمرون من التطورات التقنية المتسارعة التي أعادت تشكيل أسواق الطاقة المتجددة على مستوى العالم.",
...     "...",
... ]
>>> report = corpus_complexity(texts)
>>> report.texts_count
3
>>> report.dominant_label in ("simple", "moderate", "complex")
True
>>> corpus_complexity([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.complexity_corpus import (
    COMPLEXITY_LABELS,
    ComplexityCorpusAnalyzer,
    ComplexityCorpusReport,
    ComplexityDoc,
    analyze_corpus_complexity,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "COMPLEXITY_LABELS",
    "ComplexityCorpusAnalyzer",
    "ComplexityCorpusReport",
    "ComplexityDoc",
    "analyze_corpus_complexity",
    "corpus_complexity",
]


def corpus_complexity(texts: Iterable[str]) -> ComplexityCorpusReport:
    """Profile the morphological complexity of every document and aggregate.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    ComplexityCorpusReport
        Per-document verdicts in ``documents`` (the diacritic-insensitive
        average word length, the maximum word length, the fused-form
        share, the per-length distribution, the content-word count and
        the ``simple`` / ``moderate`` / ``complex`` label —
        field-identical to ``analyze_complexity(t)``), the corpus-wide
        ``label_counts`` (canonical label order), the
        ``mean_avg_word_length`` over all documents, the
        ``mean_fused_ratio`` over the documents with evidence, the
        ``dominant_label`` with ``dominant_count`` (ties resolve to the
        earlier canonical label), the ``most_complex`` /
        ``least_complex`` triage entry points with the earlier-index
        tie rule, the honest ``evidenced`` / ``unevidenced`` split and
        actionable ``recommendations``.  Carries ``to_dict()`` /
        ``to_json()`` / ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_complexity
    >>> report = corpus_complexity(["الكتاب جيد.", "مدرسة"])
    >>> report.texts_count
    2
    >>> report.evidenced
    2
    """
    if isinstance(texts, str):
        raise InvalidTextError("corpus_complexity() expects an iterable of str documents, got a single str")
    return ComplexityCorpusAnalyzer().analyze(texts)
