"""The one-call corpus-clustering surface (since 1.51.0).

One function that answers, in a single call, the question every corpus
organization, topic-routing and RAG-curation pipeline asks after
deduplication: **which distinct groups does this collection fall into?**::

    from aranorm import cluster

    report = cluster(texts)              # one call over the whole collection
    report.clusters[0].members           # [0, 1, ...] — indices into the input
    report.clusters[0].label             # 'فريق, مباراه, نهاييه'
    report.links[0].score                # vocabulary Jaccard that linked them
    report.singleton_texts               # texts with no partner — valid groups
    report.recommendations               # actionable routing advice

The surface reuses the exact engine defined by
:class:`~aranorm.analysis.cluster_analyzer.ClusterAnalyzer` (the
library's first built-in clustering engine — not a re-exposure): every
text is reduced to its canonical content-word set (diacritics, hamza
variants, alef and taa-marbuta folded, punctuation stripped — the shared
canonical key — with stop words dropped by default and the definite
article plus attached prepositions folded off the vocabulary view), every
pair is scored by exact Jaccard similarity between those unordered word
sets, and pairs at or above the threshold are grouped with a union-find
into a full partition — every text assigned, singletons included and
honestly reported.  This is deliberately different from
:func:`~aranorm.dedupe.dedupe`, which compares *ordered word shingles*
(phrasing copies): ``cluster()`` groups texts that talk about the same
subject even when every sentence is different.

Default ``threshold = 0.2``: texts sharing roughly a fifth of their
content vocabulary group together, while unrelated texts (0-1 shared
content words) stay apart.  Raise it toward ``1.0`` to group only
near-identical vocabularies; lower it to merge loosely related texts.

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Links sort best-first with ``(i, j)`` ascending
tie order, clusters sort by descending size with ascending representative
ties, members are sorted, terms are ranked by descending frequency with
alphabetical ties — the same corpus produces byte-identical JSON in
every process.

Validation contract: a single ``str`` is rejected (pass a one-element
list), non-``str`` members raise
:class:`~aranorm.exceptions.InvalidTextError`, ``threshold`` must be
inside ``(0, 1]``.  An empty iterable is valid and
returns an empty report (``texts_count == 0``, ``summary() == "Empty
corpus."``).  Texts with no canonical content words (pure punctuation /
all-stop-word texts) become singletons with an empty label.

Examples
--------
>>> from aranorm import cluster
>>> texts = [
...     "فاز الفريق بالمباراة النهائية بعد هدف رائع في الشوط الأخير",
...     "سجل الفريق هدفاً ثم حسم المباراة النهائية بالفوز المستحق",
...     "ارتفعت أسعار النفط في الأسواق العالمية هذا الأسبوع بشكل ملحوظ",
...     "شهدت أسواق النفط ارتفاعاً في الأسعار خلال هذا الأسبوع",
... ]
>>> report = cluster(texts)
>>> report.texts_count
4
>>> report.clusters_count
2
>>> [(c.members, c.size) for c in report.clusters]
[([0, 1], 2), ([2, 3], 2)]
>>> [c.label for c in report.clusters]
['فريق, مباراه, نهاييه', 'اسبوع, اسعار, اسواق, نفط']
>>> [(link.i, link.j, round(link.score, 4)) for link in report.links]
[(2, 3, 0.4444), (0, 1, 0.2308)]
>>> (report.clustered_texts, report.singleton_texts)
(4, 0)
>>> report.summary()
'Cluster: 4 text(s) into 2 group(s) at threshold 0.2 — 4 grouped + 0 singleton(s), largest 2.'
>>> cluster(texts, threshold=1.0).singleton_texts
4
>>> cluster([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.cluster_analyzer import (
    ClusterAnalyzer,
    ClusterLink,
    ClusterReport,
    TextCluster,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "ClusterAnalyzer",
    "ClusterLink",
    "ClusterReport",
    "TextCluster",
    "cluster",
]


def cluster(
    texts: Iterable[str],
    *,
    threshold: float = 0.2,
    keep_stopwords: bool = False,
) -> ClusterReport:
    """Partition a collection of Arabic texts into deterministic clusters.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.
    threshold:
        Jaccard similarity a pair needs to link (``0 < t <= 1``,
        default ``0.2``).  ``1.0`` groups only identical content
        vocabularies.
    keep_stopwords:
        Keep stop words in the vocabulary comparison (default ``False``).
        Keeping them makes the clustering stricter because function words
        dilute the shared vocabulary.

    Returns
    -------
    ClusterReport
        The full partition: ``clusters`` with members, characteristic
        ``terms`` and labels, above-threshold ``links``, aggregates
        (``clusters_count`` / ``clustered_texts`` / ``singleton_texts`` /
        ``largest_cluster_size``) and actionable ``recommendations``.
        Carries ``to_dict()`` / ``to_json()`` / ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str``, contains non-``str`` members, or
        *threshold* is out of range.

    Example
    -------
    >>> from aranorm import cluster
    >>> report = cluster(["فاز الفريق بالمباراة النهائية", "حسم الفريق المباراة بالفوز", "ارتفعت أسعار النفط"])
    >>> report.clusters_count
    2
    >>> report.clusters[0].members
    [0, 1]
    """
    if isinstance(texts, str):
        raise InvalidTextError("cluster() expects an iterable of str documents, got a single str")
    return ClusterAnalyzer().analyze(texts, threshold=threshold, keep_stopwords=keep_stopwords)
