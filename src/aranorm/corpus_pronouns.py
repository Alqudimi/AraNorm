"""The one-call corpus attached-pronoun surface (since 1.70.0).

One function that answers, in a single call, the question every editor,
style desk and narrative analyst asks about an incoming Arabic
collection: **which documents carry attached-pronoun texture (and how
much), which documents read pronoun-free, which grammatical roles and
which attached forms dominate the corpus voice, and where should a
voice / audience review start?**::

    from aranorm import corpus_pronouns

    report = corpus_pronouns(texts)        # one call over the whole collection
    report.documents[0].pronoun_count      # per-document verdicts, zero drift with pronouns()
    report.total_pronouns                  # corpus-wide pronoun evidence
    report.corpus_pronoun_density          # length-weighted pronoun load
    report.role_distribution               # the grammatical-role mix
    report.dominant_pronouns               # the attached forms the engine fired on
    report.most_pronoun_rich               # triage entry point
    report.least_pronoun_rich              # triage entry point
    report.pronoun_rich_docs               # documents reading pronoun-rich on the engine label
    report.unevidenced                     # blank documents, honestly reported

The surface reuses the exact clitic engine the library has always
exposed — :func:`~aranorm.analysis.pronoun_analyzer.analyze_pronouns`
with its offset-true attached-pronoun mentions, role statistics and
density labels — with zero drift: the per-document verdicts inside the
report agree field-for-field with ``pronouns(t)`` for every document it
measures (the measurement surface transfers: the offset-true mentions —
``text[mention.start:mention.end] == mention.text`` — the per-document
``pronoun_count``, ``token_count``, ``pronoun_ratio``, the engine's own
``label`` and the per-role ``by_role`` counts).  The full per-token
decomposition table stays available on the single-text surface
(``pronouns(t).tokens``); the corpus report carries the mention-level
evidence the corpus decisions need.  On top of the per-document
evidence the surface adds the corpus aggregates the single-text
surface never computed as one report: the corpus-wide
``total_pronouns`` over ``docs_with_pronouns``, the mean
``pronoun_ratio`` with its population spread, the length-weighted
``corpus_pronoun_density`` over ``total_words``, the aggregated
``role_distribution`` ranked count-descending with lexicographic ties,
the ``dominant_pronouns`` table ranked by corpus-wide occurrence, the
most-pronoun-rich / least-pronoun-rich triage entry points, and the
honest evidenced / unevidenced split — the gate is engine-native: the
engine yields its zero defaults on blank documents, so they are
covered by ``unevidenced``, while every non-blank document IS measured
— a ``pronoun_count`` of zero is a real zero reading (a pronoun-free
document), never a default.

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
:func:`~aranorm.corpus_figurative.corpus_figurative` and
:func:`~aranorm.corpus_numbers.corpus_numbers`.  An empty iterable is
valid and returns an empty report (``texts_count == 0``,
``most_pronoun_rich is None``, ``summary() == "Empty corpus."``).

Examples
--------
>>> from aranorm import corpus_pronouns
>>> texts = [
...     "كتب الطالب مقالته وذكر كتابهم.",
...     "العلم نور والعمل ثمرة النجاح.",
...     "    ",
... ]
>>> report = corpus_pronouns(texts)
>>> report.texts_count
3
>>> (report.evidenced, report.unevidenced)
(2, 1)
>>> report.total_pronouns
2
>>> corpus_pronouns([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.pronoun_corpus import (
    PRONOUN_RICH_DOC_THRESHOLD,
    PRONOUNS_REPORT_LIMIT,
    PronounsCorpusAnalyzer,
    PronounsCorpusReport,
    PronounDoc,
    analyze_corpus_pronouns,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "PRONOUN_RICH_DOC_THRESHOLD",
    "PRONOUNS_REPORT_LIMIT",
    "PronounsCorpusAnalyzer",
    "PronounsCorpusReport",
    "PronounDoc",
    "analyze_corpus_pronouns",
    "corpus_pronouns",
]


def corpus_pronouns(texts: Iterable[str]) -> PronounsCorpusReport:
    """Aggregate attached pronouns (clitic pronoun texture) across a corpus.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    PronounsCorpusReport
        Per-document verdicts in ``documents`` (the engine's offset-true
        attached-pronoun mentions, the per-document ``pronoun_count``,
        ``token_count``, ``pronoun_ratio``, the engine's density
        ``label`` and the per-role ``by_role`` counts — zero drift with
        ``pronouns(t)`` for every carried field), the honest
        ``evidenced`` / ``unevidenced`` split, the corpus-wide
        ``total_pronouns`` over ``docs_with_pronouns``, the mean
        ``pronoun_ratio`` with its population spread over the documents
        with evidence, the length-weighted ``corpus_pronoun_density``
        over ``total_words``, the aggregated ``role_distribution``, the
        ``dominant_pronouns`` table of distinct attached forms, the
        ``most_pronoun_rich`` / ``least_pronoun_rich`` triage entry
        points with the earlier-index tie rule, the count of
        pronoun-rich documents on the engine's own label and actionable
        ``recommendations``.  Carries ``to_dict()`` / ``to_json()`` /
        ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_pronouns
    >>> report = corpus_pronouns(["كتب الطالب مقالته وذكر كتابهم.", "العلم نور والعمل ثمرة النجاح."])
    >>> report.texts_count
    2
    >>> report.evidenced
    2
    """
    if isinstance(texts, str):
        raise InvalidTextError("corpus_pronouns() expects an iterable of str documents, got a single str")
    return PronounsCorpusAnalyzer().analyze(texts)
