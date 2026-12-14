"""The one-call insights surface (since 1.32.0).

Two functions that answer the two most-asked "what does this text feel
like / what is it about" questions in one call::

    from aranorm import sentiment, keywords

    result = sentiment(review)
    result.label               # "positive" / "negative" / "neutral"
    result.score               # float in [-1.0, 1.0]
    result.confidence          # heuristic confidence in [0.0, 1.0]
    result.positive_words      # evidence for the label

    kw = keywords(article, top_n=5)
    kw.top_keywords            # most salient content words, ordered
    kw.keyword_count           # distinct keywords kept

Both surfaces reuse the exact engines the CLI commands and the
``analyze_sentiment`` / ``analyze_keywords`` one-shots have always used —
one implementation, three entry points, no drift.

:func:`sentiment` is **lexicon-based and fully deterministic**: no
models, no network, no randomness. It scores Arabic (MSA plus common
Egyptian, Gulf and North-African vocabulary) with polarity lexicons,
intensifier boosting, a 3-token negation window and a per-sentence
breakdown. The output of the same input is always identical.

:func:`keywords` extracts the most salient content words with
stop-word filtering + term-frequency scoring (TF-IDF when a
*reference_corpus* is supplied). Deterministic as well.

Validation contract: non-``str`` input raises
:class:`~aranorm.exceptions.InvalidTextError`; out-of-range parameters
raise :class:`~aranorm.exceptions.ConfigurationError`. Empty or
whitespace-only text is valid: ``sentiment("")`` yields a neutral
result with score ``0.0`` and no evidence words, and ``keywords("")``
yields an empty keyword list. Typical cost: sub-millisecond for a
screenful of text.

Examples
--------
>>> from aranorm import sentiment, keywords
>>> r = sentiment("هذا المنتج رائع جداً وممتاز")
>>> r.label
'positive'
>>> r.score > 0.5
True
>>> sentiment("تجربة مخيبة للآمال والخدمة سيئة").label
'negative'
>>> kw = keywords("الطاقة الشمسية مصدر مهم للطاقة النظيفة والطاقة المتجددة")
>>> kw.top_keywords[0]
'الطاقة'
>>> kw.keyword_count >= 3
True
"""

from __future__ import annotations

from typing import List, Optional, Sequence

from aranorm.analysis.keyword_extractor import KeywordExtractor, KeywordResult
from aranorm.analysis.sentiment_analyzer import SentimentAnalyzer, SentimentResult
from aranorm.exceptions import ConfigurationError, InvalidTextError

__all__ = ["KeywordResult", "SentimentResult", "keywords", "sentiment"]


def sentiment(text: str) -> SentimentResult:
    """Analyze Arabic text sentiment in one call — lexicon-based, deterministic.

    Example
    -------
    >>> from aranorm import sentiment
    >>> sentiment("أنا سعيد جداً بهذا النجاح").label
    'positive'
    >>> sentiment("").label
    'neutral'
    """
    if not isinstance(text, str):
        raise InvalidTextError("sentiment() expects a str, got " + type(text).__name__)
    return SentimentAnalyzer().analyze(text)


def keywords(
    text: str,
    *,
    top_n: int = 10,
    min_freq: int = 1,
    min_word_length: int = 3,
    reference_corpus: Optional[Sequence[str]] = None,
) -> KeywordResult:
    """Extract the most salient Arabic keywords in one call.

    Parameters
    ----------
    text:
        The input Arabic text.
    top_n:
        Maximum keywords to return (default 10).
    min_freq:
        Minimum term frequency for a candidate keyword (default 1).
    min_word_length:
        Minimum character length for a candidate keyword (default 3).
    reference_corpus:
        Optional sequence of reference texts; when supplied, scoring
        becomes TF-IDF instead of plain TF.

    Example
    -------
    >>> from aranorm import keywords
    >>> keywords("الطاقة الشمسية مصدر مهم للطاقة النظيفة", top_n=3).keyword_count <= 3
    True
    """
    if not isinstance(text, str):
        raise InvalidTextError("keywords() expects a str, got " + type(text).__name__)
    if top_n < 1:
        raise ConfigurationError(f"keywords() top_n must be >= 1, got {top_n!r}")
    if min_freq < 1:
        raise ConfigurationError(f"keywords() min_freq must be >= 1, got {min_freq!r}")
    if min_word_length < 1:
        raise ConfigurationError(f"keywords() min_word_length must be >= 1, got {min_word_length!r}")
    corpus: Optional[List[str]] = None
    if reference_corpus is not None:
        corpus = [t for t in reference_corpus]
        for t in corpus:
            if not isinstance(t, str):
                raise InvalidTextError("keywords() reference_corpus entries must be str, got " + type(t).__name__)
    extractor = KeywordExtractor(
        top_n=top_n,
        min_freq=min_freq,
        min_word_length=min_word_length,
        reference_corpus=corpus,
    )
    return extractor.extract(text)
