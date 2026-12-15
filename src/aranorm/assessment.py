"""The one-call assessment surface (since 1.34.0).

Two functions that answer the two next-most-asked "understand this text"
questions in one call each::

    from aranorm import readability, emotions

    r = readability(article)
    r.score               # composite 0-100; higher = easier to read
    r.readability_label   # "very_easy" / "easy" / "moderate" / "complex" / "very_complex"
    r.avg_sentence_length # mean words per sentence

    e = emotions(review)
    e.dominant_emotion    # "joy" / "sadness" / "anger" / "fear" / "surprise"
                          # / "disgust" / "trust" / "hope" / "neutral"
    e.counts.joy          # per-bucket match counts (EmotionCounts)
    e.matched_words       # the evidence: bucket -> matched surface forms

Both surfaces reuse the exact engines the CLI ``readability`` / ``emotions``
commands and the ``analyze_readability`` / ``analyze_emotions`` one-shots
have always used — one implementation, three entry points, no drift.

:func:`readability` is a **deterministic multi-metric composite** (0-100):
sentence-length, word-length, vocabulary-diversity, complexity-marker and
diacritic components, weighted and reported both as a headline score and a
per-component ``detail`` breakdown. :func:`emotions` is a **Plutchik-style
lexicon classifier** over eight buckets; since 1.34.0 its matching is
**prefix-aware** — clitic-glued surface forms such as ``النجاح``،
``وفرحان``، ``بالخوف``، ``والقلق`` now match their bare lexicon stems
(exact forms win over stripped ones), so real prose detects instead of
returning a false "neutral". Both surfaces are fully deterministic: no
models, no network, no randomness — the same input always yields the same
result.

Validation contract: non-``str`` input raises
:class:`~aranorm.exceptions.InvalidTextError`; out-of-range parameters
raise :class:`~aranorm.exceptions.ConfigurationError`. Empty or
whitespace-only text is valid: ``readability("")`` yields a zeroed result
with score ``0.0`` and label ``"unknown"`` (no signal to report), and
``emotions("")`` yields ``"neutral"`` with an all-zero distribution.
Typical cost: sub-millisecond for a screenful of text.

Examples
--------
>>> from aranorm import readability, emotions
>>> r = readability("الجو جميل اليوم. ذهبت إلى الحديقة. رأيت أطفالاً يلعبون.")
>>> r.readability_label
'easy'
>>> r.score > 60
True
>>> e = emotions("أشعر بالخوف من المستقبل والقلق يملأ قلبي")
>>> e.dominant_emotion
'fear'
>>> e.counts.fear
2
>>> emotions("ما أجمل هذا الخبر! سعيد جداً وفرحان بقدوم النجاح").counts.joy
2
>>> emotions("درجة الحرارة اليوم خمسة وعشرون درجة").dominant_emotion
'neutral'
"""

from __future__ import annotations

from aranorm.analysis.emotion_analyzer import EmotionAnalysisResult, EmotionAnalyzer, EmotionCounts
from aranorm.analysis.readability import ArabicReadabilityAnalyzer, ReadabilityResult
from aranorm.exceptions import ConfigurationError, InvalidTextError

__all__ = ["EmotionAnalysisResult", "EmotionCounts", "ReadabilityResult", "emotions", "readability"]


def readability(
    text: str,
    *,
    max_easy_sentence: int = 10,
    max_easy_word: int = 5,
) -> ReadabilityResult:
    """Score Arabic text readability in one call — deterministic multi-metric composite.

    Parameters
    ----------
    text:
        The input Arabic (or mixed Arabic/Latin) text.
    max_easy_sentence:
        Sentence length (in words) considered "easy" for the sentence-length
        component (default 10). Must be ``>= 1``.
    max_easy_word:
        Word length (in characters) considered "easy" for the word-length
        component (default 5). Must be ``>= 1``.

    Returns
    -------
    ReadabilityResult
        Composite ``score`` (0-100, higher = easier), ``readability_label``
        ("very_easy" / "easy" / "moderate" / "complex" / "very_complex";
        "unknown" for empty input) and the full metric set
        (sentence/word/vocabulary/complexity/diacritic) with a raw
        per-component ``detail`` breakdown; also serializable via
        ``to_dict()``/``to_json()``.

    Raises
    ------
    InvalidTextError
        If *text* is not a ``str``.
    ConfigurationError
        If ``max_easy_sentence`` or ``max_easy_word`` is ``< 1``.

    Example
    -------
    >>> from aranorm import readability
    >>> readability("الجو جميل اليوم. ذهبت إلى الحديقة. رأيت أطفالاً يلعبون.").score
    70.23
    >>> readability("").score
    0.0
    """
    if not isinstance(text, str):
        raise InvalidTextError("readability() expects a str, got " + type(text).__name__)
    if max_easy_sentence < 1:
        raise ConfigurationError(f"readability() max_easy_sentence must be >= 1, got {max_easy_sentence!r}")
    if max_easy_word < 1:
        raise ConfigurationError(f"readability() max_easy_word must be >= 1, got {max_easy_word!r}")
    analyzer = ArabicReadabilityAnalyzer(max_easy_sentence=max_easy_sentence, max_easy_word=max_easy_word)
    return analyzer.analyze(text)


def emotions(text: str) -> EmotionAnalysisResult:
    """Detect the emotional tone of Arabic text in one call — Plutchik-style, deterministic.

    The classifier scans eight emotion buckets (joy, sadness, anger, fear,
    surprise, disgust, trust, hope) with prefix-aware lexicon matching
    (since 1.34.0), reports the dominant bucket with a soft confidence
    (share of dominant matches among all matches) and the full evidence
    chain. Texts with no emotion words are **valid** and report
    ``"neutral"`` with confidence ``0.0`` — not an error.

    Parameters
    ----------
    text:
        The input Arabic text.

    Returns
    -------
    EmotionAnalysisResult
        ``dominant_emotion``, ``counts`` (per-bucket ``EmotionCounts``),
        ``matched_words`` (evidence) and the derived ``confidence``; also
        serializable via ``to_dict()``/``to_json()``.

    Raises
    ------
    InvalidTextError
        If *text* is not a ``str``.

    Example
    -------
    >>> from aranorm import emotions
    >>> emotions("أشعر بالخوف من المستقبل والقلق يملأ قلبي").dominant_emotion
    'fear'
    >>> emotions("").dominant_emotion
    'neutral'
    """
    if not isinstance(text, str):
        raise InvalidTextError("emotions() expects a str, got " + type(text).__name__)
    return EmotionAnalyzer().analyze(text)
