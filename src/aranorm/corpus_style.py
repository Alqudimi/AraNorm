"""The one-call corpus style surface (since 1.59.0).

One function that answers, in a single call, the question every Arabic
corpus builder, content curator and register-aware pipeline asks about
an incoming collection: **what register is every document written in,
which register does the corpus lean towards, and which documents carry
no register evidence at all?**::

    from aranorm import corpus_style

    report = corpus_style(texts)             # one call over the whole collection
    report.documents[0].label                 # per-document register verdict
    report.label_counts                       # corpus-wide per-label totals
    report.formal_side                        # formal + semi_formal documents
    report.casual_side                        # informal + evidenced digital documents
    report.assumed_digital_count              # neutral digital defaults, not measured
    report.dominant_label                     # the corpus' leaning
    report.most_formal                        # triage entry point (highest index)
    report.most_casual                        # triage entry point (lowest index)
    report.unevidenced                        # documents with no register evidence

The surface reuses the exact engine the single-text
:func:`~aranorm.style.style` surface has always used — the deterministic
lexicon- and pattern-based register scorer over the three signal families
(``formal`` / ``semi_formal`` / ``informal`` / ``mixed`` / ``digital``) —
with zero drift: the per-document verdicts inside the report agree
field-for-field with ``style(t).to_dict()``.  On top of the per-document
evidence the surface adds the corpus aggregates the single-text surface
never computed as one report: the corpus-wide per-label totals in
canonical label order, the formal-side / casual-side / mixed register
split with the honest assumed-digital flag (a zero-evidence document
reads ``digital`` at index ``0.0`` — the engine's neutral-band default,
assumed, not measured), the mean index, the dominant register label with
its document count (ties resolve to the earlier canonical label), the
most-formal and most-casual documents with the earlier-index tie rule,
and the honest evidenced / unevidenced split — a document without any
matched marker or signal is reported as *without register evidence*,
never a confident verdict.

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
:func:`~aranorm.corpus_readability.corpus_readability` and
:func:`~aranorm.corpus_dialects.corpus_dialects`.  An empty
iterable is valid and returns an empty report (``texts_count == 0``,
``dominant_label is None``, ``summary() == "Empty corpus."``).

Examples
--------
>>> from aranorm import corpus_style
>>> texts = [
...     "كي ننجز لذا نبني وبالتالي نستمر في تنفيذ التوصيات وفقاً للخطة",
...     "يلا حبيبي شو الجديد ممتااااااز",
...     "هذا نص عربي واضح وقصير",
... ]
>>> report = corpus_style(texts)
>>> report.texts_count
3
>>> report.dominant_label in ("formal", "semi_formal", "informal", "mixed", "digital")
True
>>> corpus_style([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.style_corpus import (
    STYLE_LABELS,
    StyleCorpusAnalyzer,
    StyleCorpusReport,
    StyleDoc,
    analyze_corpus_style,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "STYLE_LABELS",
    "StyleCorpusAnalyzer",
    "StyleCorpusReport",
    "StyleDoc",
    "analyze_corpus_style",
    "corpus_style",
]


def corpus_style(texts: Iterable[str]) -> StyleCorpusReport:
    """Score the register (style) of every document in a collection and aggregate.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    StyleCorpusReport
        Per-document verdicts in ``documents`` (the register label, the
        style index, the three signal intensities and the evidence
        counts — field-identical to ``style(t).to_dict()`` apart from
        the echoed text plus the index), the corpus-wide
        ``label_counts`` (canonical label order), the ``formal_side`` /
        ``casual_side`` / ``mixed_count`` register split with the honest
        ``assumed_digital_count`` flag, the ``mean_index`` over all
        documents, the ``dominant_label`` with ``dominant_count`` (ties
        resolve to the earlier canonical label), the ``most_formal`` /
        ``most_casual`` triage entry points with the earlier-index tie
        rule, the honest ``evidenced`` / ``unevidenced`` split and
        actionable ``recommendations``.  Carries ``to_dict()`` /
        ``to_json()`` / ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_style
    >>> report = corpus_style(["كي ننجز لذا نبني وبالتالي نستمر", "يلا حبيبي شو الجديد"])
    >>> report.texts_count
    2
    >>> report.evidenced
    2
    """
    if isinstance(texts, str):
        raise InvalidTextError("corpus_style() expects an iterable of str documents, got a single str")
    return StyleCorpusAnalyzer().analyze(texts)
