"""The one-call corpus rhythm surface (since 1.71.0).

One function that answers, in a single call, the question every editor,
style desk and narrative analyst asks about an incoming Arabic
collection: **which documents carry rhythmic texture (and how strong),
which documents read flat, which saj rhymes dominate the corpus voice,
and where should a cadence / delivery review start?**::

    from aranorm import corpus_rhythm

    report = corpus_rhythm(texts)        # one call over the whole collection
    report.documents[0].rhythm_index     # per-document verdicts, zero drift with rhythm()
    report.total_saj_signals             # corpus-wide saj evidence
    report.label_distribution            # the engine's rhythmic / semi_rhythmic / flat mix
    report.dominant_saj_stems            # the rhymes the engine fired on
    report.most_rhythmic                 # triage entry point
    report.least_rhythmic                # triage entry point
    report.rhythmic_docs                 # documents reading rhythmic on the engine label
    report.unevidenced                   # blank documents, honestly reported

The surface reuses the exact rhythm engine the library has always
exposed — :func:`~aranorm.analysis.rhythm_analyzer.analyze_rhythm`
with its four deterministic indicators (saj pair detection over
clause-final stems, parallel sentence-length balance, content-word
repetition density and the poetic-line ratio) blended into the
``rhythm_index`` and the ``rhythmic`` / ``semi_rhythmic`` / ``flat``
labels — with zero drift: the per-document verdicts inside the report
agree field-for-field with ``rhythm(t)`` for every document it
measures (the per-document ``rhythm_index``, ``label``, ``saj_signals``,
``parallel_balance``, ``repetition_density``, ``poetic_line_ratio``,
``sentence_count`` and ``word_count``, plus the compact ``saj_stems``
evidence list mirroring the engine's own ``shared_stem`` values).  The
full saj-pair table (the paired clause texts with their character
offsets) stays available on the single-text surface
(``rhythm(t).saj_pairs``); the corpus report carries the rhyme-level
evidence the corpus decisions need.  On top of the per-document
evidence the surface adds the corpus aggregates the single-text
surface never computed as one report: the corpus-wide
``total_saj_signals`` over ``docs_with_saj``, the mean
``rhythm_index`` with its population spread over the documents with
evidence, the aggregated ``label_distribution`` ranked count-descending
with lexicographic ties, the ``dominant_saj_stems`` table ranked by
corpus-wide occurrence, the most-rhythmic / least-rhythmic triage
entry points, and the honest evidenced / unevidenced split — the gate
is engine-native: the engine yields its zero defaults on blank
documents, so they are covered by ``unevidenced``, while every
non-blank document IS measured — a ``rhythm_index`` of ``0.0`` is a
real zero reading (a flat document), never a default.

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
:func:`~aranorm.corpus_spelling.corpus_spelling`,
:func:`~aranorm.corpus_fillers.corpus_fillers`,
:func:`~aranorm.corpus_loanwords.corpus_loanwords`,
:func:`~aranorm.corpus_roots.corpus_roots`,
:func:`~aranorm.corpus_idioms.corpus_idioms`,
:func:`~aranorm.corpus_dates.corpus_dates`,
:func:`~aranorm.corpus_figurative.corpus_figurative`,
:func:`~aranorm.corpus_numbers.corpus_numbers` and
:func:`~aranorm.corpus_pronouns.corpus_pronouns`.  An empty iterable is
valid and returns an empty report (``texts_count == 0``,
``most_rhythmic is None``, ``summary() == "Empty corpus."``).

Examples
--------
>>> from aranorm import corpus_rhythm
>>> texts = [
...     "الفهم نفع، والعلم منفعه.",
...     "طلبنا الفهم فنالنا الفهم، وسعينا العطاء فنلنا العطاء.",
...     "العلم نور والعمل ثمرة النجاح.",
...     "    ",
... ]
>>> report = corpus_rhythm(texts)
>>> report.texts_count
4
>>> (report.evidenced, report.unevidenced)
(3, 1)
>>> report.total_saj_signals
1
>>> corpus_rhythm([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.rhythm_corpus import (
    RHYTHM_REPORT_LIMIT,
    RHYTHM_ROUTING_INDEX,
    RhythmCorpusAnalyzer,
    RhythmCorpusReport,
    RhythmDoc,
    analyze_corpus_rhythm,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "RHYTHM_REPORT_LIMIT",
    "RHYTHM_ROUTING_INDEX",
    "RhythmCorpusAnalyzer",
    "RhythmCorpusReport",
    "RhythmDoc",
    "analyze_corpus_rhythm",
    "corpus_rhythm",
]


def corpus_rhythm(texts: Iterable[str]) -> RhythmCorpusReport:
    """Aggregate rhythm and cadence signals across a corpus.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    RhythmCorpusReport
        Per-document verdicts in ``documents`` (the engine's
        ``rhythm_index``, ``label``, ``saj_signals``, the compact
        ``saj_stems`` evidence list, ``parallel_balance``,
        ``repetition_density``, ``poetic_line_ratio``,
        ``sentence_count`` and ``word_count`` — zero drift with
        ``rhythm(t)`` for every carried field), the honest
        ``evidenced`` / ``unevidenced`` split, the corpus-wide
        ``total_saj_signals`` over ``docs_with_saj``, the mean
        ``rhythm_index`` with its population spread over the documents
        with evidence, the aggregated ``label_distribution``, the
        ``dominant_saj_stems`` table of distinct rhymes, the
        ``most_rhythmic`` / ``least_rhythmic`` triage entry points
        with the earlier-index tie rule, the count of rhythmic
        documents on the engine's own label and actionable
        ``recommendations``.  Carries ``to_dict()`` / ``to_json()`` /
        ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_rhythm
    >>> report = corpus_rhythm(["الفهم نفع، والعلم منفعه.", "العلم نور والعمل ثمرة النجاح."])
    >>> report.texts_count
    2
    >>> report.evidenced
    2
    """
    if isinstance(texts, str):
        raise InvalidTextError("corpus_rhythm() expects an iterable of str documents, got a single str")
    return RhythmCorpusAnalyzer().analyze(texts)
