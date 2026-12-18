"""Keyword extraction for Arabic texts using stop-word filtering + TF scoring."""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from aranorm.core.stop_words_config import StopWordsConfig
from aranorm.core.stop_words_registry import StopWordsRegistry
from aranorm.processors.stop_words_processor import StopWordsProcessor

_ARABIC_WORD = re.compile(r"[\u0621-\u064A\u0671-\u06D3]{2,}")
_DIACRITICS = re.compile(r"[\u064B-\u0652\u0670\u0640]")


def _normalise(word: str) -> str:
    word = _DIACRITICS.sub("", word)
    return word.strip(".,،؟!؛:()[]{}\"'«»")


def _canonical_key(word: str) -> str:
    """Grouping key for keyword merging: strip up to three proclitic layers.

    Since 1.44.0 the extractor groups clitic-glued surface forms of the
    same word — ``والطاقة`` / ``للطاقة`` / ``الطاقة`` all carry one word
    (``طاقة``) — instead of reporting them as three unrelated keywords.
    Conservative stripping rules (a layer is removed only when the word
    is long enough that the leading letter is very likely a proclitic,
    never a root letter):

    - the definite article ``ال`` — needs >= 4 characters overall
      (``الطاقة`` → ``طاقة``);
    - the merged preposition-plus-article ``لل`` (لِ + ال drops the
      alef) — needs >= 5 characters overall (``للطاقة`` → ``طاقة``);
    - the conjunction ``و`` / ``ف`` — needs >= 5 characters overall
      (``والطاقة`` → ``الطاقة``), so short and 4-letter words like
      ولد، ورد، وجد، وفد، وجوه keep their leading letter;
    - the prepositions ``ب`` / ``ل`` / ``ك`` — need >= 6 characters
      overall (``بالقلم`` → ``القلم``), so words like كتاب، لسان،
      لعبة، كريم، كابوس keep their leading letter;

    up to three layers (``والطاقة`` → ``الطاقة`` → ``طاقة``).  The key is
    used for grouping only — the reported keyword keeps its real surface
    form.
    """
    core = word
    for _ in range(3):
        if core.startswith("ال") and len(core) >= 4:
            core = core[2:]
        elif core.startswith("لل") and len(core) >= 5:
            core = core[2:]
        elif core[0:1] in "وف" and len(core) >= 5:
            core = core[1:]
        elif core[0:1] in "بلك" and len(core) >= 6:
            core = core[1:]
        else:
            break
    return core


@dataclass
class KeywordResult:
    """Result of keyword extraction for one text."""

    original_text: str
    keywords: List[Tuple[str, float]]  # [(word, score), …] sorted by score
    top_keywords: List[str]  # just the words, ordered
    keyword_count: int
    content_word_count: int
    stop_word_count: int
    coverage_ratio: float  # keywords / total words

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON-serialisable dictionary."""
        return {
            "original_text": self.original_text,
            "keywords": [[word, score] for word, score in self.keywords],
            "top_keywords": list(self.top_keywords),
            "keyword_count": self.keyword_count,
            "content_word_count": self.content_word_count,
            "stop_word_count": self.stop_word_count,
            "coverage_ratio": round(self.coverage_ratio, 4),
        }

    def to_json(self, indent: int = 2, ensure_ascii: bool = False) -> str:
        """Return the result as a ready-to-write JSON string."""
        import json

        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=ensure_ascii)


class KeywordExtractor:
    """Extract the most salient Arabic content words from a text.

    Uses stop-word removal + term-frequency scoring (with optional
    document-frequency penalty when a reference corpus is provided).

    Parameters
    ----------
    config:
        :class:`~aranorm.core.stop_words_config.StopWordsConfig`.
    registry:
        Optional shared registry.
    top_n:
        Maximum keywords to return per text (default 10).
    min_freq:
        Minimum term frequency to be considered a keyword (default 1).
    min_word_length:
        Minimum character length for a keyword candidate (default 3).
    reference_corpus:
        Optional list of texts used to compute IDF weights.  When supplied
        the scorer becomes TF-IDF instead of plain TF.

    Example
    -------
    >>> extractor = KeywordExtractor(top_n=5)
    >>> result = extractor.extract("الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات")
    >>> result.top_keywords
    ['الاقتصاد', 'تحولات', 'جذرية', 'الأزمات', 'يشهد']
    """

    def __init__(
        self,
        config: Optional[StopWordsConfig] = None,
        registry: Optional[StopWordsRegistry] = None,
        top_n: int = 10,
        min_freq: int = 1,
        min_word_length: int = 3,
        reference_corpus: Optional[List[str]] = None,
    ) -> None:
        self.config = config or StopWordsConfig(mode="remove", scope="universal", remove_filler=True)
        self.registry = registry or StopWordsRegistry()
        self.processor = StopWordsProcessor(config=self.config, registry=self.registry)
        self.top_n = top_n
        self.min_freq = min_freq
        self.min_word_length = min_word_length
        self._idf: Optional[Dict[str, float]] = self._build_idf(reference_corpus) if reference_corpus else None

    # ── Public ────────────────────────────────────────────────────────────

    def extract(self, text: str) -> KeywordResult:
        """Extract keywords from a single *text*."""
        if not text or not text.strip():
            return KeywordResult(
                original_text=text,
                keywords=[],
                top_keywords=[],
                keyword_count=0,
                content_word_count=0,
                stop_word_count=0,
                coverage_ratio=0.0,
            )

        tokens = text.split()
        total_words = len(tokens)
        sw_result = self.processor.process_detailed(text)
        stop_set = sw_result.stop_words_found

        # Collect candidate content words grouped by canonical key (1.44.0):
        # clitic-glued surface forms of one word share their frequencies.
        group_freq: Dict[str, int] = {}
        surface_freq: Dict[str, Dict[str, int]] = {}
        surface_first: Dict[str, Dict[str, int]] = {}
        group_order: Dict[str, int] = {}
        for position, token in enumerate(tokens):
            w = _normalise(token)
            if w and w not in stop_set and _ARABIC_WORD.match(w) and len(w) >= self.min_word_length:
                key = _canonical_key(w)
                group_freq[key] = group_freq.get(key, 0) + 1
                group_order.setdefault(key, position)
                surfaces = surface_freq.setdefault(key, {})
                firsts = surface_first.setdefault(key, {})
                surfaces[w] = surfaces.get(w, 0) + 1
                firsts.setdefault(w, position)

        # Score
        scored: List[Tuple[str, float]] = []
        for key in group_order:
            freq = group_freq[key]
            if freq < self.min_freq:
                continue
            # Representative surface form: highest frequency, ties broken
            # by earliest occurrence in the text.
            word = max(surface_freq[key], key=lambda s: (surface_freq[key][s], -surface_first[key][s]))
            tf_score = freq / total_words
            if self._idf is not None:
                idf = self._idf.get(key, math.log(2))
                score = tf_score * idf
            else:
                # Plain TF with length bonus (longer Arabic words tend to carry more meaning)
                length_bonus = min(len(word) / 10, 0.5)
                score = tf_score + length_bonus
            scored.append((word, round(score, 6)))

        scored.sort(key=lambda x: x[1], reverse=True)
        top = scored[: self.top_n]

        content_count = len(group_order)
        stop_count = len(stop_set)
        coverage = len(top) / total_words if total_words else 0.0

        return KeywordResult(
            original_text=text,
            keywords=top,
            top_keywords=[w for w, _ in top],
            keyword_count=len(top),
            content_word_count=content_count,
            stop_word_count=stop_count,
            coverage_ratio=round(coverage, 4),
        )

    def extract_batch(self, texts: List[str]) -> List[KeywordResult]:
        """Extract keywords from multiple texts."""
        return [self.extract(t) for t in texts]

    def extract_common_keywords(self, texts: List[str], min_text_occurrences: int = 2) -> List[Tuple[str, int]]:
        """Return keywords that appear in at least *min_text_occurrences* texts."""
        from collections import Counter

        word_text_count: Counter = Counter()
        for result in self.extract_batch(texts):
            for w in result.top_keywords:
                word_text_count[w] += 1

        return [(w, c) for w, c in word_text_count.most_common() if c >= min_text_occurrences]

    # ── Private ───────────────────────────────────────────────────────────

    def _build_idf(self, corpus: List[str]) -> Dict[str, float]:
        """Compute IDF weights from a reference corpus (canonical keys, 1.44.0)."""
        n_docs = len(corpus)
        df: Dict[str, int] = {}
        for text in corpus:
            words = {_canonical_key(_normalise(t)) for t in text.split() if _normalise(t)}
            for w in words:
                df[w] = df.get(w, 0) + 1
        return {w: math.log((n_docs + 1) / (count + 1)) + 1 for w, count in df.items()}


def analyze_keywords(text: str) -> KeywordResult:
    """One-shot keyword extraction — module-level wrapper over :class:`KeywordExtractor`.

    Example
    -------
    Since 1.44.0 the three clitic-glued forms والطاقة / للطاقة / الطاقة
    are one merged keyword with their true combined frequency 3:

    >>> result = analyze_keywords("الطاقة الشمسية مصدر مهم للطاقة النظيفة والطاقة المتجددة")
    >>> result.keywords[0]
    ('الطاقة', 0.875)
    >>> result.top_keywords[0]
    'الطاقة'
    """
    return KeywordExtractor().extract(text)
