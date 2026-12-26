"""The one-call corpus loanword surface (since 1.66.0).

One function that answers, in a single call, the question every
language desk, orthography pipeline and pre-publication gate asks about
an incoming Arabic collection: **which documents lean on Arabicised
loanwords or Latin-script insertions, what is the corpus-wide
foreign-vocabulary load, and which documents need a transliteration /
replacement pass first?**::

    from aranorm import corpus_loanwords

    report = corpus_loanwords(texts)        # one call over the whole collection
    report.documents[0].loanword_spans      # per-document loans with exact offsets
    report.foreign_load                     # corpus-wide foreign-vocabulary load
    report.mean_foreign_density             # corpus-wide mean foreign density
    report.most_foreign                     # triage entry point
    report.purest                           # triage entry point
    report.dominant_loanwords               # what the loan dictionary fired on
    report.dominant_latin                   # what the Latin-run scanner fired on
    report.label_distribution               # pure_arabic / loanwords / mixed mix
    report.unevidenced                      # documents with no foreign-vocabulary evidence

The surface reuses the exact rule-based loanword detector the library
has always exposed — :class:`~aranorm.analysis.loanword_analyzer.LoanwordAnalyzer`
with its curated Arabicised-loan dictionary and its Latin-run scanner —
with zero drift: the per-document verdicts inside the report agree
field-for-field with ``loans(t)`` for every document (the engine result
carries no echoed text, so nothing is dropped — the offset spans stay
source-true: ``text[span.start:span.end] == span.text``).  On top of
the per-document evidence the surface adds the corpus aggregates the
single-text surface never computed as one report: the corpus-wide
``foreign_load`` (total loanword hits + total Latin fragments / total
tokens over the documents with evidence), the mean ``loanword_ratio``,
``latin_ratio`` and ``foreign_density`` with their population spreads,
the dominant loanwords (deduplicated to their canonical dictionary
form) and dominant Latin fragments ranked by corpus-wide occurrence,
the aggregated ``label_distribution``, the most-foreign / purest triage
entry points with the earlier-index tie rule, and the honest evidenced
/ unevidenced split — the gate is engine-native: the ratios' denominator
is the engine's own token stream (Arabic words, Latin words and digit
runs), so a document without a single token (empty, whitespace-only or
punctuation-only) is covered by ``unevidenced``, while digit-only and
Latin-only documents ARE measured — their tokens genuinely enter the
detector (a Latin-only document earns a real, high ``latin_ratio``; a
digit-only document earns a real zero reading), so their labels are
measurements, never a default.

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
:func:`~aranorm.corpus_quality.corpus_quality`,
:func:`~aranorm.corpus_summarize.corpus_summarize`,
:func:`~aranorm.corpus_spelling.corpus_spelling` and
:func:`~aranorm.corpus_fillers.corpus_fillers`.  An empty iterable is
valid and returns an empty report (``texts_count == 0``,
``most_foreign is None``, ``summary() == "Empty corpus."``).

Examples
--------
>>> from aranorm import corpus_loanwords
>>> texts = [
...     "اتصل بي على التليفون وأرسل الإيميل.",
...     "العلم نور والعمل ثمرة النجاح.",
...     "زوروا موقعنا على https://example.com مباشرة.",
...     "",
... ]
>>> report = corpus_loanwords(texts)
>>> report.texts_count
4
>>> report.dominant_loanwords
['ايميل', 'تليفون']
>>> corpus_loanwords([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.loanword_corpus import (
    CLEAN_CORPUS_THRESHOLD,
    FOREIGN_DOC_THRESHOLD,
    LOANWORD_LABEL_ORDER,
    LOANWORD_REPORT_LIMIT,
    LoanwordCorpusAnalyzer,
    LoanwordCorpusReport,
    LoanwordDoc,
    analyze_corpus_loanwords,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "CLEAN_CORPUS_THRESHOLD",
    "FOREIGN_DOC_THRESHOLD",
    "LOANWORD_LABEL_ORDER",
    "LOANWORD_REPORT_LIMIT",
    "LoanwordCorpusAnalyzer",
    "LoanwordCorpusReport",
    "LoanwordDoc",
    "analyze_corpus_loanwords",
    "corpus_loanwords",
]


def corpus_loanwords(texts: Iterable[str]) -> LoanwordCorpusReport:
    """Detect loanwords and Latin fragments across a corpus and aggregate.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    LoanwordCorpusReport
        Per-document verdicts in ``documents`` (the offset-addressable
        ``loanword_spans`` and ``latin_spans``, the counts, the ratios,
        the densities, the canonical ``samples``, the ``word_count`` and
        the ``label`` — zero drift with ``loans(t)`` for every carried
        field), the honest ``evidenced`` / ``unevidenced`` split, the
        corpus-wide ``foreign_load``, the ``mean_loanword_ratio`` /
        ``mean_latin_ratio`` / ``mean_foreign_density`` with their
        population spreads over the documents with evidence, the
        ``total_words`` / ``total_loanwords`` / ``total_latin`` counts,
        the ``dominant_loanwords`` and ``dominant_latin`` ranked by
        corpus-wide occurrence, the aggregated ``label_distribution``,
        the ``most_foreign`` / ``purest`` triage entry points with the
        earlier-index tie rule and actionable ``recommendations``.
        Carries ``to_dict()`` / ``to_json()`` / ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_loanwords
    >>> report = corpus_loanwords(["اتصل بي على التليفون", "العلم نور"])
    >>> report.texts_count
    2
    >>> report.evidenced
    2
    """
    if isinstance(texts, str):
        raise InvalidTextError("corpus_loanwords() expects an iterable of str documents, got a single str")
    return LoanwordCorpusAnalyzer().analyze(texts)
