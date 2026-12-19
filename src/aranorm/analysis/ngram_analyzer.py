"""N-gram, collocation and concordance (KWIC) analysis for Arabic text.

Provides :class:`NGramAnalyzer`, a deterministic, dependency-free engine with
three analysis methods:

* :meth:`NGramAnalyzer.analyze`          — recurring word *n*-grams (phrases) with counts
* :meth:`NGramAnalyzer.collocations`     — statistically significant adjacent word pairs (PMI)
* :meth:`NGramAnalyzer.concordance`      — keyword-in-context (KWIC) lines with offsets

The engine tokenizes with the shared :class:`~aranorm.utils.tokenizer.ArabicTokenizer`
(word tokens with source offsets), reduces every token to the same canonical
key used by the word-frequency profiler (diacritics removal, hamza/alef
normalization, taa-marbuta folding) so that ``الكتابُ`` and ``الكتاب`` count
together, and consults the universal stop-word registry for the optional
stop-word filtering.

All computation is deterministic: results are ordered by count (descending),
then PMI (for collocations), then first occurrence — never by set or dict
iteration order — so the same input produces byte-identical output in every
process.
"""

from __future__ import annotations

import json
import math
from collections import Counter
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from aranorm.core.stop_words_registry import StopWordsRegistry
from aranorm.utils.normalizer_utils import normalize_alef, remove_diacritics
from aranorm.utils.tokenizer import ArabicTokenizer

# Same leading/trailing punctuation strip set as the corpus analyzer engine.
_STRIP_CHARS = ".,،؟!؛:()[]{}\"'«»\n\r\t…–—"

# Same canonical-key pipeline as the word-frequency profiler: diacritics
# removal, hamza variant folding, alef normalization, taa-marbuta -> heh.
_HAMZA_MAP = {
    "\u0623": "\u0627",
    "\u0625": "\u0627",
    "\u0622": "\u0627",
    "\u0624": "\u0648",
    "\u0626": "\u064a",
}


def _normalize_key(token: str) -> str:
    """Reduce *token* to the canonical comparison key used across the library."""
    text = remove_diacritics(token)
    for hamza, replacement in _HAMZA_MAP.items():
        text = text.replace(hamza, replacement)
    text = normalize_alef(text)
    text = text.replace("\u0629", "\u0647")  # taa marbuta -> heh
    return text


@dataclass
class NGramEntry:
    """Frequency data for a single *n*-gram phrase."""

    ngram: List[str]
    count: int
    rank: int
    relative_frequency: float
    first_positions: List[int]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "ngram": self.ngram,
            "count": self.count,
            "rank": self.rank,
            "relative_frequency": round(self.relative_frequency, 6),
            "first_positions": self.first_positions,
        }


@dataclass
class NGramResult:
    """Output of :meth:`NGramAnalyzer.analyze`."""

    original_text: str
    n: int
    ignore_stopwords: bool
    total_tokens: int
    total_ngrams: int
    unique_ngrams: int
    entries: List[NGramEntry]
    top_n: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "original_text": self.original_text,
            "n": self.n,
            "ignore_stopwords": self.ignore_stopwords,
            "total_tokens": self.total_tokens,
            "total_ngrams": self.total_ngrams,
            "unique_ngrams": self.unique_ngrams,
            "entries": [entry.to_dict() for entry in self.entries],
            "top_n": self.top_n,
        }

    def to_json(self, *, indent: Optional[int] = 2) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)


@dataclass
class CollocationPair:
    """One adjacent word pair with its PMI significance score."""

    pair: List[str]
    count: int
    pmi: float
    rank: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "pair": self.pair,
            "count": self.count,
            "pmi": round(self.pmi, 6),
            "rank": self.rank,
        }


@dataclass
class CollocationResult:
    """Output of :meth:`NGramAnalyzer.collocations`."""

    original_text: str
    total_tokens: int
    total_pairs: int
    unique_pairs: int
    pairs: List[CollocationPair]
    min_count: int
    exclude_stopwords: bool

    def to_dict(self) -> Dict[str, Any]:
        return {
            "original_text": self.original_text,
            "total_tokens": self.total_tokens,
            "total_pairs": self.total_pairs,
            "unique_pairs": self.unique_pairs,
            "pairs": [pair.to_dict() for pair in self.pairs],
            "min_count": self.min_count,
            "exclude_stopwords": self.exclude_stopwords,
        }

    def to_json(self, *, indent: Optional[int] = 2) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)


@dataclass
class ConcordanceLine:
    """One keyword-in-context line."""

    keyword: str
    left: List[str]
    right: List[str]
    token_index: int
    char_offset: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "keyword": self.keyword,
            "left": self.left,
            "right": self.right,
            "token_index": self.token_index,
            "char_offset": self.char_offset,
        }


@dataclass
class ConcordanceResult:
    """Output of :meth:`NGramAnalyzer.concordance`."""

    keyword: str
    matched_keyword: str
    match_count: int
    total_occurrences: int
    lines: List[ConcordanceLine]
    width: int
    total_tokens: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "keyword": self.keyword,
            "matched_keyword": self.matched_keyword,
            "match_count": self.match_count,
            "total_occurrences": self.total_occurrences,
            "lines": [line.to_dict() for line in self.lines],
            "width": self.width,
            "total_tokens": self.total_tokens,
        }

    def to_json(self, *, indent: Optional[int] = 2) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)


class NGramAnalyzer:
    """Mine recurring phrases, significant word pairs and KWIC lines.

    The analyzer keeps one canonical key per surface token (diacritics
    stripped, hamza/alef normalized, taa-marbuta folded) and reports the
    canonical key — the same convention the word-frequency profiler uses —
    so ``العِلْم`` and ``العلم`` count as one phrase component.

    Ordering is fully deterministic everywhere: by count descending, then
    PMI (collocations), then first occurrence position.
    """

    def __init__(
        self,
        *,
        top_n: int = 20,
        ignore_stopwords: bool = True,
        min_count: int = 2,
        exclude_stopwords: bool = True,
        width: int = 5,
        max_lines: int = 20,
    ) -> None:
        self.top_n = top_n
        self.ignore_stopwords = ignore_stopwords
        self.min_count = min_count
        self.exclude_stopwords = exclude_stopwords
        self.width = width
        self.max_lines = max_lines
        self._registry = StopWordsRegistry()
        self._tokenizer = ArabicTokenizer()

    # ── helpers ───────────────────────────────────────────────────────────

    def _tokens(self, text: str) -> List[Tuple[str, str, int]]:
        """Return ``[(surface, canonical_key, char_offset), ...]``.

        Leading/trailing punctuation is stripped from every whitespace
        token (pure punctuation tokens are dropped), and the char offset
        is re-anchored on the stripped surface so offsets always address
        the original text.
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

    # ── n-grams ───────────────────────────────────────────────────────────

    def analyze(self, text: str, n: int = 2) -> NGramResult:
        """Compute recurring *n*-gram phrases for *text*.

        When ``ignore_stopwords`` is enabled (the default) an *n*-gram is
        only reported when **every** token in it is a content word — the
        token sequence itself stays intact, so no cross-boundary phrases
        are fabricated.  With the filter disabled, raw *n*-grams over the
        full token sequence are reported.
        """
        tokens = self._tokens(text)
        keys = [key for _, key, _ in tokens]
        total_tokens = len(keys)

        if n < 1:
            raise ValueError("n must be >= 1")
        if n > total_tokens:
            return NGramResult(
                original_text=text,
                n=n,
                ignore_stopwords=self.ignore_stopwords,
                total_tokens=total_tokens,
                total_ngrams=0,
                unique_ngrams=0,
                entries=[],
                top_n=self.top_n,
            )

        windows = range(0, total_tokens - n + 1)
        counts: Counter = Counter()
        first_pos: Dict[Tuple[str, ...], int] = {}
        total_ngrams = 0
        for start in windows:
            gram = tuple(keys[start : start + n])
            if self.ignore_stopwords and any(self._is_stop(k) for k in gram):
                continue
            total_ngrams += 1
            counts[gram] += 1
            if gram not in first_pos:
                first_pos[gram] = start

        ranked = sorted(counts.items(), key=lambda kv: (-kv[1], first_pos[kv[0]]))
        entries: List[NGramEntry] = []
        for rank, (gram, count) in enumerate(ranked[: self.top_n], start=1):
            positions = [start for start in windows if tuple(keys[start : start + n]) == gram][:3]
            entries.append(
                NGramEntry(
                    ngram=list(gram),
                    count=count,
                    rank=rank,
                    relative_frequency=(count / total_ngrams) if total_ngrams else 0.0,
                    first_positions=positions,
                )
            )

        return NGramResult(
            original_text=text,
            n=n,
            ignore_stopwords=self.ignore_stopwords,
            total_tokens=total_tokens,
            total_ngrams=total_ngrams,
            unique_ngrams=len(counts),
            entries=entries,
            top_n=self.top_n,
        )

    # ── collocations ──────────────────────────────────────────────────────

    def collocations(self, text: str) -> CollocationResult:
        """Find statistically significant adjacent word pairs (PMI-scored).

        A pair is kept when it occurs at least ``min_count`` times and —
        with ``exclude_stopwords`` enabled (the default) — when it does not
        consist solely of stop words.  PMI is the natural-log
        ``log(p(pair) / (p(w1) * p(w2)))``; ranking is PMI descending, ties
        broken by count descending, then first occurrence.
        """
        tokens = self._tokens(text)
        keys = [key for _, key, _ in tokens]
        total_tokens = len(keys)

        pair_counts: Counter = Counter()
        first_pos: Dict[Tuple[str, str], int] = {}
        total_pairs = 0
        for i in range(total_tokens - 1):
            w1, w2 = keys[i], keys[i + 1]
            if self.exclude_stopwords and (self._is_stop(w1) or self._is_stop(w2)):
                continue
            total_pairs += 1
            pair_counts[(w1, w2)] += 1
            if (w1, w2) not in first_pos:
                first_pos[(w1, w2)] = i

        uni_counts: Counter = Counter(keys)
        scored: List[Tuple[Tuple[str, str], int, float]] = []
        for (w1, w2), count in pair_counts.items():
            if count < self.min_count:
                continue
            p_pair = count / total_pairs if total_pairs else 0.0
            p_w1 = uni_counts[w1] / total_tokens if total_tokens else 0.0
            p_w2 = uni_counts[w2] / total_tokens if total_tokens else 0.0
            pmi = math.log(p_pair / (p_w1 * p_w2)) if p_pair > 0 and p_w1 > 0 and p_w2 > 0 else 0.0
            scored.append(((w1, w2), count, pmi))

        scored.sort(key=lambda item: (-item[2], -item[1], first_pos[item[0]]))
        pairs: List[CollocationPair] = []
        for rank, ((w1, w2), count, pmi) in enumerate(scored[: self.top_n], start=1):
            pairs.append(CollocationPair(pair=[w1, w2], count=count, pmi=pmi, rank=rank))

        return CollocationResult(
            original_text=text,
            total_tokens=total_tokens,
            total_pairs=total_pairs,
            unique_pairs=len(pair_counts),
            pairs=pairs,
            min_count=self.min_count,
            exclude_stopwords=self.exclude_stopwords,
        )

    # ── concordance (KWIC) ────────────────────────────────────────────────

    def concordance(self, text: str, keyword: str) -> ConcordanceResult:
        """Return keyword-in-context lines for every occurrence of *keyword*.

        Matching is on the canonical key, so the search for ``العلم`` also
        matches ``العِلْم`` and ``علماء``-forms are *not* matched (whole-word
        match, no stemming).  ``width`` context words are kept on each side;
        at most ``max_lines`` lines are returned, in text order.
        """
        tokens = self._tokens(text)
        keys = [key for _, key, _ in tokens]
        matched = _normalize_key(keyword).strip()

        hits = [i for i, key in enumerate(keys) if key == matched]
        lines: List[ConcordanceLine] = []
        for i in hits[: self.max_lines]:
            lines.append(
                ConcordanceLine(
                    keyword=tokens[i][0],
                    left=[surface for surface, _, _ in tokens[max(0, i - self.width) : i]],
                    right=[surface for surface, _, _ in tokens[i + 1 : i + 1 + self.width]],
                    token_index=i,
                    char_offset=tokens[i][2],
                )
            )

        return ConcordanceResult(
            keyword=keyword,
            matched_keyword=matched,
            match_count=len(hits),
            total_occurrences=len(hits),
            lines=lines,
            width=self.width,
            total_tokens=len(keys),
        )


# ── module-level one-shot wrappers ────────────────────────────────────────────


def analyze_ngrams(text: str, n: int = 2, *, top_n: int = 20, ignore_stopwords: bool = True) -> NGramResult:
    """One-shot n-gram mining — module-level wrapper over :class:`NGramAnalyzer`."""
    return NGramAnalyzer(top_n=top_n, ignore_stopwords=ignore_stopwords).analyze(text, n=n)


def analyze_collocations(
    text: str, *, top_n: int = 10, min_count: int = 2, exclude_stopwords: bool = True
) -> CollocationResult:
    """One-shot collocation mining — module-level wrapper over :class:`NGramAnalyzer`."""
    return NGramAnalyzer(top_n=top_n, min_count=min_count, exclude_stopwords=exclude_stopwords).collocations(text)


def analyze_concordance(text: str, keyword: str, *, width: int = 5, max_lines: int = 20) -> ConcordanceResult:
    """One-shot KWIC concordance — module-level wrapper over :class:`NGramAnalyzer`."""
    return NGramAnalyzer(width=width, max_lines=max_lines).concordance(text, keyword)
