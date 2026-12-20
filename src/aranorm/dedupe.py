"""The one-call duplicate-detection surface (since 1.49.0).

One function that answers, in a single call, the question every RAG
ingest, crawl-cleaning and corpus-curation pipeline asks before it embeds
or indexes anything: **which documents in this collection are duplicates —
exact or near — and which copy should survive?**::

    from aranorm import dedupe

    report = dedupe(texts)               # one call over the whole collection
    report.pairs[0].kind                 # 'exact' | 'near'
    report.clusters[0].representative    # the index to keep
    report.duplicate_texts               # redundant copies included
    report.recommendations               # actionable cleanup advice

The surface reuses the exact engine the comparison has always been defined
by (:class:`~aranorm.analysis.dedupe_analyzer.DedupeAnalyzer`, the
library's first built-in duplicate detector — not a re-exposure): every
text is reduced to canonical tokens (diacritics, hamza variants, alef and
taa-marbuta folded, punctuation stripped), identical canonical sequences
score 1.0 as ``exact`` duplicates, everything else is scored by exact
Jaccard similarity over word shingles with a loss-free length prune, and
hits are grouped into union-find clusters whose representative is the
smallest member index.  The reported pairs are identical to a brute-force
all-pairs comparison — pruning only skips pairs that provably cannot reach
the threshold.

Default ``threshold = 0.85``: near-verbatim reposts, scrape re-encodings
and light rewordings cluster together, while genuinely different texts on
the same topic stay apart.  Raise it toward ``1.0`` to hunt only true
copies; lower it (e.g. ``0.6``) to surface heavily reworded variants.

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  Pairs sort best-first with ``(i, j)`` ascending
tie order, clusters sort by representative, members are sorted — the same
corpus produces byte-identical JSON in every process.

Validation contract: a single ``str`` is rejected (pass a one-element
list), non-``str`` members raise :class:`~aranorm.exceptions.InvalidTextError`,
``threshold`` must be inside ``(0, 1]`` and ``ngram_size >= 1``.  An empty
iterable is valid and returns an empty report (``texts_count == 0``,
``summary() == "Empty corpus."``).  Texts with no canonical tokens (pure
punctuation / whitespace) never match anything.

Examples
--------
>>> from aranorm import dedupe
>>> texts = [
...     "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة",
...     "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة",
...     "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته",
...     "احتفلت المدينة بعيدها الوطني بحضور آلاف الزوار وفعاليات ثقافية متنوعة",
... ]
>>> report = dedupe(texts)
>>> report.texts_count
4
>>> report.exact_duplicate_pairs
1
>>> [(pair.i, pair.j, pair.kind) for pair in report.pairs]
[(0, 1, 'exact')]
>>> [(c.representative, c.members, c.size) for c in report.clusters]
[(0, [0, 1], 2)]
>>> (report.duplicate_texts, report.unique_texts)
(2, 2)
>>> report.summary()
'Dedupe: 4 text(s), 1 exact + 0 near duplicate pair(s) at threshold 0.85, 1 cluster(s), 2 redundant text(s).'
>>> dedupe(texts, threshold=1.0).near_duplicate_pairs
0
>>> dedupe([]).summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.dedupe_analyzer import (
    DedupeAnalyzer,
    DedupeCluster,
    DedupeReport,
    DuplicatePair,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "DedupeAnalyzer",
    "DedupeCluster",
    "DedupeReport",
    "DuplicatePair",
    "dedupe",
]


def dedupe(
    texts: Iterable[str],
    *,
    threshold: float = 0.85,
    ngram_size: int = 3,
) -> DedupeReport:
    """Find exact & near-duplicate documents across a collection in one call.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty report.
    threshold:
        Jaccard similarity a pair needs to be reported (``0 < t <= 1``,
        default ``0.85``).  ``1.0`` reports only exact duplicates.
    ngram_size:
        Word-shingle size for the comparison (default ``3``).  Texts with
        fewer canonical tokens than this are compared through their whole
        canonical token sequence.

    Returns
    -------
    DedupeReport
        ``pairs`` (best first), ``clusters`` with representatives,
        ``exact_duplicate_pairs`` / ``near_duplicate_pairs``, redundancy
        aggregates (``duplicate_texts`` / ``unique_texts``) and actionable
        ``recommendations``.  Carries ``to_dict()`` / ``to_json()`` /
        ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str``, contains non-``str`` members, or
        *threshold* / *ngram_size* are out of range.

    Example
    -------
    >>> from aranorm import dedupe
    >>> report = dedupe(["نص عربي قصير للتكرار.", "نص عربي قصير للتكرار.", "نص مختلف تماماً هنا."])
    >>> report.exact_duplicate_pairs
    1
    >>> report.clusters[0].members
    [0, 1]
    """
    if isinstance(texts, str):
        raise InvalidTextError("dedupe() expects an iterable of str documents, got a single str")
    return DedupeAnalyzer().analyze(texts, threshold=threshold, ngram_size=ngram_size)
