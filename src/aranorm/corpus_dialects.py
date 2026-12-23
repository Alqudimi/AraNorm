"""The one-call corpus dialect surface (since 1.58.0).

One function that answers, in a single call, the question every Arabic
corpus builder, dialect-data curator and register-aware pipeline asks
about an incoming collection: **which variety of Arabic does every
document carry, which variety does the corpus lean towards, and which
documents carry no dialect evidence at all?**::

    from aranorm import corpus_dialects

    report = corpus_dialects(texts)          # one call over the whole collection
    report.documents[0].dialect_label         # per-document variety verdict
    report.label_counts                       # corpus-wide per-label totals
    report.msa_count                          # register split
    report.assumed_msa_count                  # MSA verdicts without marker evidence
    report.dominant_label                     # the corpus' leaning
    report.most_confident                     # triage entry point
    report.unevidenced                        # documents with no dialect evidence

The surface reuses the exact engine the single-text
:func:`~aranorm.dialect_id.dialect` surface has always used — the
weighted word-level lexical-marker classifier over the ten
CAMeL-schema labels (``EGY``, ``GLF``, ``LEV``, ``IRQ``, ``NOR``,
``TUN``, ``MSA``, ``YEM``, ``SDN``, ``MTN``) — with zero drift: the
per-document verdicts inside the report agree field-for-field with
``dialect(t).to_dict()``.  On top of the per-document evidence the
surface adds the corpus aggregates the single-text surface never
computed as one report: the corpus-wide per-label totals in canonical
label order, the MSA/dialectal register split with the honest
assumed-MSA flag (an MSA verdict at confidence exactly ``0.40`` is the
engine's no-marker default — assumed, not measured), the mean
confidence, the dominant variety label with its document count (ties
resolve to the earlier canonical label), the most-confident document
with the earlier-index tie rule, and the honest evidenced /
unevidenced split — an empty or non-Arabic document (label ``UNK``,
confidence 0.0) is reported as *without dialect evidence*, never a
confident verdict.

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
:func:`~aranorm.corpus_entities.corpus_entities` and
:func:`~aranorm.corpus_readability.corpus_readability`.  An empty
iterable is valid and returns an empty report (``texts_count == 0``,
``dominant_label is None``, ``summary() == "Empty corpus."``).

Examples
--------
>>> from aranorm import corpus_dialects
>>> texts = [
...     "إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق",
...     "شخبارك؟ ابغى أروح السوق الحين",
...     "هذا نص فصيح واضح في اللغة العربية الفصحى والكتاب دليل العلم",
... ]
>>> report = corpus_dialects(texts)
>>> report.texts_count
3
>>> report.dominant_label in ("EGY", "GLF", "LEV", "IRQ", "NOR", "TUN", "MSA", "YEM", "SDN", "MTN")
True
>>> corpus_dialects([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.dialect_corpus import (
    DIALECT_LABELS,
    MSA_DEFAULT_CONFIDENCE,
    DialectCorpusAnalyzer,
    DialectCorpusReport,
    DialectDoc,
    analyze_corpus_dialects,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "DIALECT_LABELS",
    "MSA_DEFAULT_CONFIDENCE",
    "DialectCorpusAnalyzer",
    "DialectCorpusReport",
    "DialectDoc",
    "analyze_corpus_dialects",
    "corpus_dialects",
]


def corpus_dialects(texts: Iterable[str]) -> DialectCorpusReport:
    """Identify the dialect of every document in a collection and aggregate.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.

    Returns
    -------
    DialectCorpusReport
        Per-document verdicts in ``documents`` (the variety label, the
        confidence and the MSA flag — field-identical to
        ``dialect(t).to_dict()`` apart from the echoed text plus the
        index), the corpus-wide ``label_counts`` (canonical label
        order), the ``msa_count`` / ``dialectal_count`` register split
        with the honest ``assumed_msa_count`` flag, the
        ``mean_confidence`` over all documents, the ``dominant_label``
        with ``dominant_count`` (ties resolve to the earlier canonical
        label), the ``most_confident`` triage entry point with the
        earlier-index tie rule, the honest ``evidenced`` /
        ``unevidenced`` split and actionable ``recommendations``.
        Carries ``to_dict()`` / ``to_json()`` / ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members.

    Example
    -------
    >>> from aranorm import corpus_dialects
    >>> report = corpus_dialects(["إزاي الحال؟ عايز أروح السوق", "الكتاب كبير"])
    >>> report.texts_count
    2
    >>> report.evidenced
    2
    """
    if isinstance(texts, str):
        raise InvalidTextError("corpus_dialects() expects an iterable of str documents, got a single str")
    return DialectCorpusAnalyzer().analyze(texts)
