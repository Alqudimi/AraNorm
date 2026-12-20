"""The one-call BM25 corpus-search surface (since 1.50.0).

One function that answers, in a single call, the question every RAG
pipeline, documentation bot and "find me the document that ..." workflow
asks right after dedupe: **which documents in this collection are
relevant to a query — best first — and what do they actually say there?**::

    from aranorm import search

    result = search(texts, "المدرسة يتعلم الطلاب")   # one call, ranked hits
    result.hits[0].index                            # the document to read
    result.hits[0].score                            # BM25 relevance
    result.hits[0].matched_terms                    # which terms matched
    result.hits[0].snippet                          # real text, real offsets
    result.matched_docs                             # total matches, not just top_n

The surface is powered by
:class:`~aranorm.analysis.search_engine.SearchAnalyzer`, the library's
first query-side retrieval engine — not a re-exposure.  Every document
and the query are reduced to the same canonical token key the
word-frequency profiler, the n-gram engine and the duplicate detector use
(diacritics, hamza variants, alef and taa-marbuta folded, punctuation
stripped), so a query for ``العِلْم`` also hits ``العلم``.  Documents are
scored with classic Okapi BM25 (``k1 = 1.5``, ``b = 0.75``, the
always-positive Lucene idf variant), stop-word query terms are dropped by
default, hits sort best-first with ascending index tie order, and every
hit carries a snippet cut from the original text around its
best-matching term.

``matched_docs`` always reports the *total* number of matching documents
even when ``top_n`` truncates the hits — the caller always knows what the
limit hid, and ``recommendations`` say exactly that when it happens.

Everything is **rule-based and fully deterministic**: no models, no
network, no randomness.  The same corpus and query produce byte-identical
JSON in every process.

Validation contract: a single ``str`` corpus is rejected (pass a
one-element list), non-``str`` members raise
:class:`~aranorm.exceptions.InvalidTextError`, the query must be a
non-empty ``str`` (a query made only of stop words is valid and simply
matches nothing, with an actionable recommendation), ``top_n >= 1``,
``k1 > 0`` and ``0 <= b <= 1``.  An empty iterable is valid and returns
an empty result (``texts_count == 0``, ``summary() == "Empty corpus."``).

Examples
--------
>>> from aranorm import search
>>> texts = [
...     "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة",
...     "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته",
...     "احتفلت المدينة بعيدها الوطني بحضور آلاف الزوار وفعاليات ثقافية متنوعة",
...     "يتعلم الطلاب في المدرسة كل يوم دروسا جديدة مفيدة مع معلميهم",
... ]
>>> result = search(texts, "المدرسة يتعلم الطلاب")
>>> result.texts_count
4
>>> result.matched_docs
2
>>> [(hit.index, hit.term_count) for hit in result.hits]
[(3, 3), (0, 3)]
>>> result.hits[0].matched_terms
['الطلاب', 'المدرسه', 'يتعلم']
>>> search([], "نص").summary()
'Empty corpus.'
"""

from __future__ import annotations

from typing import Iterable

from aranorm.analysis.search_engine import SearchAnalyzer, SearchHit, SearchResult
from aranorm.exceptions import InvalidTextError

__all__ = [
    "SearchAnalyzer",
    "SearchHit",
    "SearchResult",
    "search",
]


def search(
    texts: Iterable[str],
    query: str,
    *,
    top_n: int = 5,
    k1: float = 1.5,
    b: float = 0.75,
    include_stopwords: bool = False,
) -> SearchResult:
    """Rank a document collection against one query with Okapi BM25.

    Parameters
    ----------
    texts:
        Any iterable of ``str`` documents (list, generator, file lines).
        An empty iterable is valid and yields an empty result.
    query:
        The search query (non-empty ``str``).  Reduced to the same
        canonical keys as the documents, so diacritics and hamza/alef
        variants match transparently.
    top_n:
        Maximum number of reported hits (``>= 1``, default 5).
        ``matched_docs`` always reports the full match count.
    k1:
        BM25 term-frequency saturation (``> 0``, default 1.5).
    b:
        BM25 length normalization (``0 <= b <= 1``, default 0.75).
    include_stopwords:
        Keep stop-word query terms (default ``False``).

    Returns
    -------
    SearchResult
        Best-first ``hits`` with ``score`` / ``matched_terms`` /
        ``term_count`` / ``snippet``, the full ``matched_docs`` count and
        actionable ``recommendations``.  Carries ``to_dict()`` /
        ``to_json()`` / ``summary()``.

    Raises
    ------
    InvalidTextError
        If *texts* is a single ``str`` or contains non-``str`` members,
        the query is empty or not a ``str``, or *top_n* / *k1* / *b* are
        out of range.

    Example
    -------
    >>> from aranorm import search
    >>> result = search(["يتعلم الطلاب في المدرسة كل يوم.", "ذهب الطفل إلى السوق."], "الطلاب المدرسة")
    >>> [hit.index for hit in result.hits]
    [0]
    """
    if isinstance(texts, str):
        raise InvalidTextError("search() expects an iterable of str documents, got a single str")
    return SearchAnalyzer().analyze(
        texts,
        query,
        top_n=top_n,
        k1=k1,
        b=b,
        include_stopwords=include_stopwords,
    )
