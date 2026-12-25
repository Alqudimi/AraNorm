"""The one-call corpus filler surface (since 1.65.0).

One function that answers, in a single call, the question every
content desk, editorial pipeline and pre-publication gate asks about
an incoming collection: **which documents are padded with filler
phrases and defective repetitions, what is the corpus-wide noise load,
and which documents need a trimming pass first?**::

    from aranorm import corpus_fillers

    report = corpus_fillers(texts)          # one call over the whole collection
    report.documents[0].filler_spans       # per-document padding with exact offsets
    report.noise_rate                       # corpus-wide noise load
    report.mean_filler_density              # corpus-wide mean padding
    report.most_padded                      # triage entry point
    report.cleanest                         # triage entry point
    report.dominant_fillers                 # what the padding lexicon fired on
    report.dominant_repetitions             # what the repetition window fired on
    report.label_distribution               # clean / repetitive / filler_heavy mix
    report.unevidenced                      # documents with no filler evidence

The surface reuses the exact rule-based filler detector the library has
always exposed — :class:`~aranorm.analysis.filler_analyzer.FillerAnalyzer`
with its 40+-phrase Arabic padding lexicon and its 5-word defective
repetition window — with zero drift: the per-document verdicts inside
the report agree field-for-field with ``fillers(t)`` for every document
(the engine result carries no echoed text, so nothing is dropped — the
offset spans stay source-true: ``text[span.start:span.end] ==
span.text``).  On top of the per-document evidence the surface adds the
corpus aggregates the single-text surface never computed as one report:
the corpus-wide ``noise_rate`` (total filler hits + total defective
repetitions / total tokens over the documents with evidence), the mean
``filler_density`` and ``repetition_density`` with their population
spreads, the dominant fillers and repetitions ranked by corpus-wide
occurrence, the aggregated ``label_distribution``, the most-padded /
cleanest triage entry points with the earlier-index tie rule, and the
honest evidenced / unevidenced split — the gate is engine-native: the
densities' denominator is the engine's own token stream (Arabic words,
Latin words and digit runs), so a document without a single token
(empty, whitespace-only or punctuation-only) is covered by
``unevidenced``, while digit-only and Latin-only documents ARE measured
— their tokens genuinely enter the repetition engine, so their zero
densities are real zero readings, never a default.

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
:func:`~aranorm.corpus_summarize.corpus_summarize` and
:func:`~aranorm.corpus_spelling.corpus_spelling`.  An empty iterable is
valid and returns an empty report (``texts_count == 0``,
``most_padded is None``, ``summary() == "Empty corpus."``).

Examples
--------
>>> from aranorm import corpus_fillers
>>> texts = [
...     "في الحقيقة هذا الموضوع في الحقيقة ضعيف.",
...     "أعجبني الكتاب كثير كثير.",
...     "العلم نور والعمل ثمرة النجاح.",
...     "",
... ]
>>> report = corpus_fillers(texts)
>>> report.texts_count
4
>>> report.dominant_fillers
['في الحقيقة']
>>> corpus_fillers([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.filler_corpus import (
    CLEAN_CORPUS_THRESHOLD,
    FILLER_REPORT_LIMIT,
    LABEL_ORDER,
    PADDED_DOC_THRESHOLD,
    FillerCorpusAnalyzer,
    FillerCorpusReport,
    FillerDoc,
    analyze_corpus_fillers,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "CLEAN_CORPUS_THRESHOLD",
    "FILLER_REPORT_LIMIT",
    "LABEL_ORDER",
    "PADDED_DOC_THRESHOLD",
    "FillerCorpusAnalyzer",
    "FillerCorpusReport",
    "FillerDoc",
    "analyze_corpus_fillers",
    "corpus_fillers",
]


def corpus_fillers(texts: Iterable[str]) -> FillerCorpusReport:
    """Detect fillers and defective repetitions across a corpus and aggregate.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    FillerCorpusReport
        Per-document verdicts in ``documents`` (the offset-addressable
        ``filler_spans`` and ``repetition_spans``, the counts, the
        densities, the ``word_count`` and the ``label`` — zero drift with
        ``fillers(t)`` for every carried field), the honest ``evidenced``
        / ``unevidenced`` split, the corpus-wide ``noise_rate``, the
        ``mean_filler_density`` / ``mean_repetition_density`` with their
        population spreads over the documents with evidence, the
        ``total_words`` / ``total_fillers`` / ``total_repetitions``
        counts, the ``dominant_fillers`` and ``dominant_repetitions``
        ranked by corpus-wide occurrence, the aggregated
        ``label_distribution``, the ``most_padded`` / ``cleanest`` triage
        entry points with the earlier-index tie rule and actionable
        ``recommendations``.  Carries ``to_dict()`` / ``to_json()`` /
        ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_fillers
    >>> report = corpus_fillers(["في الحقيقة هذا ضعيف", "العلم نور"])
    >>> report.texts_count
    2
    >>> report.evidenced
    2
    """
    if isinstance(texts, str):
        raise InvalidTextError("corpus_fillers() expects an iterable of str documents, got a single str")
    return FillerCorpusAnalyzer().analyze(texts)
