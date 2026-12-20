"""BM25 corpus search over a collection of Arabic texts.

One engine answers the question every RAG pipeline, documentation bot and
"find me the document that ..." workflow asks right after dedupe: **which
documents in this collection are relevant to a query, best first, and what
do they actually say there?**  Given an iterable of texts and one query the
engine scores every document with the classic Okapi BM25 ranking function
over the same canonical token key the whole library already shares — fully
deterministic, rule-based, no models and no network.

Method (transparent and exact — no sketches, no approximation):

1. Each text is tokenized with the shared
   :class:`~aranorm.utils.tokenizer.ArabicTokenizer` and every token is
   reduced to the same **canonical key** the word-frequency profiler, the
   n-gram engine and the duplicate detector use (diacritics removal,
   hamza-variant folding, alef normalization, taa-marbuta -> heh,
   punctuation stripped with offsets re-anchored).  A query for ``العِلْم``
   therefore also hits ``العلم`` and ``العلْم``.
2. **Query processing**: the query is reduced to its canonical tokens,
   stop words are dropped by default (``include_stopwords=False``) and the
   remaining terms are deduplicated — each unique term votes once, which
   keeps the score scale stable when a user repeats a word in the query.
3. **Okapi BM25 scoring**: for every document *D* and query term *t*,

   ``score(D, t) = idf(t) * tf(t, D) * (k1 + 1) / (tf + k1 * (1 - b + b * |D| / avgdl))``

   with ``idf(t) = ln(1 + (N - df + 0.5) / (df + 0.5))`` (the Lucene /
   rank_bm25 variant — always positive), ``k1 = 1.5`` (term-frequency
   saturation) and ``b = 0.75`` (length normalization).  A document's
   score is the sum over the query terms it actually contains; documents
   matching none of the terms score 0 and are never reported.
4. **Ranking**: hits sort by descending score with ascending index as the
   tie-break, truncated to ``top_n`` (default 5); ``matched_docs`` always
   reports the *total* number of documents with a positive score, so the
   caller knows what the truncation hid.
5. **Snippet extraction**: every hit carries a snippet cut from the
   *original* text around the first occurrence of its best-matching term
   (highest term frequency, lexicographically smallest on ties) — the
   same re-anchored char offsets the n-gram engine uses, so ``snippet``
   always addresses real characters of the input document.

Determinism: term statistics iterate in document order, ``matched_terms``
is sorted, the best-term choice is fully pinned and no hash-ordered
structure reaches the output — the same corpus and query produce
byte-identical JSON in every process.

Validation contract: a single ``str`` corpus is rejected (pass a
one-element list) and non-``str`` members raise
:class:`~aranorm.exceptions.InvalidTextError`, the same contract as
``dedupe()`` / ``batch()``.  The query must be a non-empty ``str``; a
query whose every term is a stop word is *valid* and simply matches
nothing (with an actionable recommendation).  ``top_n >= 1``, ``k1 > 0``
and ``0 <= b <= 1``.  An empty iterable is valid and returns an empty
result (``texts_count == 0``, ``summary() == "Empty corpus."``).  Pure
punctuation documents have no canonical tokens, can never match and still
count toward the corpus statistics.

Example
-------
>>> from aranorm.analysis.search_engine import SearchAnalyzer
>>> analyzer = SearchAnalyzer()
>>> texts = [
...     "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة",
...     "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته",
...     "احتفلت المدينة بعيدها الوطني بحضور آلاف الزوار وفعاليات ثقافية متنوعة",
...     "يتعلم الطلاب في المدرسة كل يوم دروسا جديدة مفيدة مع معلميهم",
... ]
>>> result = analyzer.analyze(texts, "المدرسة يتعلم الطلاب")
>>> result.texts_count
4
>>> [hit.index for hit in result.hits]
[3, 0]
>>> result.hits[0].matched_terms
['الطلاب', 'المدرسه', 'يتعلم']
>>> result.matched_docs
2
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Sequence, Tuple

from aranorm.analysis.ngram_analyzer import _STRIP_CHARS, _normalize_key
from aranorm.core.stop_words_registry import StopWordsRegistry
from aranorm.exceptions import InvalidTextError
from aranorm.utils.tokenizer import ArabicTokenizer

__all__ = [
    "SearchAnalyzer",
    "SearchHit",
    "SearchResult",
]


# ── Data classes ─────────────────────────────────────────────────────────────


@dataclass
class SearchHit:
    """One ranked document.

    Attributes
    ----------
    index:
        Index of the document inside the input collection.
    score:
        Okapi BM25 relevance score (``> 0``; higher is more relevant).
    matched_terms:
        The canonical query terms this document contains, sorted.
    term_count:
        Number of matched terms (``len(matched_terms)``).
    snippet:
        A window of the *original* text around the first occurrence of
        the document's best-matching term.
    """

    index: int
    score: float
    matched_terms: List[str] = field(default_factory=list)
    term_count: int = 0
    snippet: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON-serializable representation."""
        return {
            "index": self.index,
            "score": self.score,
            "matched_terms": list(self.matched_terms),
            "term_count": self.term_count,
            "snippet": self.snippet,
        }


@dataclass
class SearchResult:
    """BM25 ranking of a corpus against one query.

    Attributes
    ----------
    query:
        The original query string, verbatim.
    query_terms:
        Canonical query terms actually searched (sorted; stop words
        removed unless ``include_stopwords`` was set).
    texts_count:
        Number of documents in the corpus.
    matched_docs:
        Number of documents with a positive score (may exceed the number
        of reported hits when ``top_n`` truncates).
    hits:
        The best ``top_n`` documents, best first.
    top_n:
        Echoed parameter — maximum number of reported hits.
    k1:
        Echoed parameter — BM25 term-frequency saturation.
    b:
        Echoed parameter — BM25 length normalization.
    include_stopwords:
        Echoed parameter — whether stop-word query terms were kept.
    recommendations:
        Actionable, fully deterministic follow-up advice.
    """

    query: str
    query_terms: List[str] = field(default_factory=list)
    texts_count: int = 0
    matched_docs: int = 0
    hits: List[SearchHit] = field(default_factory=list)
    top_n: int = 5
    k1: float = 1.5
    b: float = 0.75
    include_stopwords: bool = False
    recommendations: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON-serializable representation."""
        return {
            "query": self.query,
            "query_terms": list(self.query_terms),
            "texts_count": self.texts_count,
            "matched_docs": self.matched_docs,
            "hits": [hit.to_dict() for hit in self.hits],
            "top_n": self.top_n,
            "k1": self.k1,
            "b": self.b,
            "include_stopwords": self.include_stopwords,
            "recommendations": list(self.recommendations),
        }

    def to_json(self, indent: int = 2) -> str:
        """Serialize to a JSON string (byte-identical across processes)."""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    def summary(self) -> str:
        """One-line human verdict."""
        if self.texts_count == 0:
            return "Empty corpus."
        if not self.query_terms:
            return f"Search: {self.texts_count} document(s), query has no searchable terms."
        if self.matched_docs == 0:
            return f"Search: {self.texts_count} document(s), 0 matched " f"{len(self.query_terms)} query term(s)."
        best = self.hits[0]
        return (
            f"Search: {self.texts_count} document(s), {self.matched_docs} matched "
            f"{len(self.query_terms)} query term(s), top hit #{best.index} "
            f"score {best.score:.4f}."
        )


# ── Engine ───────────────────────────────────────────────────────────────────


class SearchAnalyzer:
    """Okapi BM25 ranking of a text collection against one query.

    Shares the tokenizer, canonical key and stop-word registry with the
    rest of the library, so search, n-grams, dedupe and the word-frequency
    profiler all see the *same* normalized tokens.
    """

    # snippet window budget around the matched token, in characters
    _SNIPPET_PAD = 40

    def __init__(self) -> None:
        self._registry = StopWordsRegistry()
        self._tokenizer = ArabicTokenizer()

    # ── helpers ───────────────────────────────────────────────────────────

    def _tokens(self, text: str) -> List[Tuple[str, str, int]]:
        """Return ``[(surface, canonical_key, char_offset), ...]``.

        Identical token pipeline to the n-gram engine: whitespace tokens,
        punctuation stripped from both ends (pure punctuation tokens are
        dropped) with the char offset re-anchored on the stripped surface.
        """
        tokens: List[Tuple[str, str, int]] = []
        for tok in self._tokenizer.tokenize_detailed(text):
            surface = tok.text.strip(_STRIP_CHARS)
            if not surface:
                continue
            offset = tok.start + tok.text.find(surface)
            tokens.append((surface, _normalize_key(surface), offset))
        return tokens

    def _is_stop(self, key: str) -> bool:
        return self._registry.is_stop(key)

    def _query_terms(self, query: str, include_stopwords: bool) -> List[str]:
        """Canonical, deduplicated, stop-word-filtered query terms (sorted)."""
        terms = {key for _, key, _ in self._tokens(query) if include_stopwords or not self._is_stop(key)}
        return sorted(terms)

    def _snippet(self, text: str, tokens: Sequence[Tuple[str, str, int]], term: str) -> str:
        """Cut a window of the original text around *term*'s first occurrence."""
        offset = -1
        length = 0
        for surface, key, off in tokens:
            if key == term:
                offset = off
                length = len(surface)
                break
        if offset < 0:  # pragma: no cover — callers only pass matched terms
            return ""
        pad = self._SNIPPET_PAD
        start = max(0, offset - pad)
        end = min(len(text), offset + length + pad)
        return text[start:end]

    def _recommendations(
        self,
        query_terms: List[str],
        matched_docs: int,
        hits: List[SearchHit],
        include_stopwords: bool,
    ) -> List[str]:
        """Deterministic, actionable follow-up advice."""
        recs: List[str] = []
        if not query_terms:
            if not include_stopwords:
                recs.append("The query contains only stop words — pass " "include_stopwords=True or add content words.")
            return recs
        if matched_docs == 0:
            recs.append(
                "No document matched the query — check spelling with " "analyze_spelling or broaden the query terms."
            )
            return recs
        if len(query_terms) > 1 and hits and hits[0].term_count < len(query_terms):
            recs.append(
                f"The top hit covers only {hits[0].term_count} of "
                f"{len(query_terms)} query terms — refine the query or "
                "require all terms before ranking."
            )
        if matched_docs > len(hits):
            recs.append(
                f"{matched_docs} documents matched but only {len(hits)} are " "reported — raise top_n to see more."
            )
        return recs

    # ── main API ──────────────────────────────────────────────────────────

    def analyze(
        self,
        texts: Iterable[str],
        query: str,
        *,
        top_n: int = 5,
        k1: float = 1.5,
        b: float = 0.75,
        include_stopwords: bool = False,
    ) -> SearchResult:
        """Rank *texts* against *query* with Okapi BM25.

        Parameters
        ----------
        texts:
            Any iterable of ``str`` documents (list, generator, file
            lines).  An empty iterable is valid and yields an empty result.
        query:
            The search query (non-empty ``str``).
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
            Best-first ``hits`` with scores, matched terms and snippets,
            the full ``matched_docs`` count and actionable
            ``recommendations``.  Carries ``to_dict()`` / ``to_json()`` /
            ``summary()``.

        Raises
        ------
        InvalidTextError
            If *texts* is a single ``str``, contains non-``str`` members,
            the query is empty or not a ``str``, or *top_n* / *k1* / *b*
            are out of range.
        """
        if isinstance(texts, str):
            raise InvalidTextError("search() expects an iterable of str documents, got a single str")
        if not isinstance(query, str):
            raise InvalidTextError("query must be a str")
        if not query.strip():
            raise InvalidTextError("query must not be empty")
        if not isinstance(top_n, int) or isinstance(top_n, bool) or top_n < 1:
            raise InvalidTextError("top_n must be an int >= 1")
        if not isinstance(k1, (int, float)) or isinstance(k1, bool) or k1 <= 0:
            raise InvalidTextError("k1 must be a number > 0")
        if not isinstance(b, (int, float)) or isinstance(b, bool) or not (0 <= b <= 1):
            raise InvalidTextError("b must be a number in [0, 1]")

        docs: List[str] = []
        for item in texts:
            if not isinstance(item, str):
                raise InvalidTextError("every document must be a str")
            docs.append(item)

        doc_tokens: List[List[Tuple[str, str, int]]] = [self._tokens(doc) for doc in docs]
        doc_lengths = [len(tokens) for tokens in doc_tokens]
        n_docs = len(docs)
        avgdl = (sum(doc_lengths) / n_docs) if n_docs else 0.0

        query_terms = self._query_terms(query, include_stopwords)
        result = SearchResult(
            query=query,
            query_terms=list(query_terms),
            texts_count=n_docs,
            top_n=top_n,
            k1=float(k1),
            b=float(b),
            include_stopwords=include_stopwords,
        )
        if n_docs == 0:
            return result

        # document frequency per query term (iterate docs in order, terms sorted)
        df: Dict[str, int] = {term: 0 for term in query_terms}
        for tokens in doc_tokens:
            seen = {key for _, key, _ in tokens}
            for term in query_terms:
                if term in seen:
                    df[term] += 1

        scored: List[Tuple[float, int, List[str]]] = []
        for idx, tokens in enumerate(doc_tokens):
            tf: Dict[str, int] = {}
            for _, key, _ in tokens:
                tf[key] = tf.get(key, 0) + 1
            dl = doc_lengths[idx]
            score = 0.0
            matched: List[str] = []
            for term in query_terms:
                count = tf.get(term, 0)
                if count == 0:
                    continue
                idf = math.log(1.0 + (n_docs - df[term] + 0.5) / (df[term] + 0.5))
                denom = count + k1 * (1.0 - b + b * (dl / avgdl if avgdl > 0 else 0.0))
                score += idf * (count * (k1 + 1.0)) / denom
                matched.append(term)
            if score > 0.0:
                scored.append((score, idx, matched))

        scored.sort(key=lambda item: (-item[0], item[1]))
        result.matched_docs = len(scored)

        for score, idx, matched in scored[:top_n]:
            # best term: highest tf in this doc, lexicographically smallest on ties
            best_term = min(matched, key=lambda term: (-_tf_in(doc_tokens[idx], term), term))
            result.hits.append(
                SearchHit(
                    index=idx,
                    score=score,
                    matched_terms=sorted(matched),
                    term_count=len(matched),
                    snippet=self._snippet(docs[idx], doc_tokens[idx], best_term),
                )
            )

        result.recommendations = self._recommendations(query_terms, result.matched_docs, result.hits, include_stopwords)
        return result


def _tf_in(tokens: Sequence[Tuple[str, str, int]], term: str) -> int:
    """Term frequency of *term* inside a token list (helper for tie-breaks)."""
    return sum(1 for _, key, _ in tokens if key == term)
