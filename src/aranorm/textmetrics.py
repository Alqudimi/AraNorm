"""The one-call text-metrics surface (since 1.42.0).

Four functions that answer, in a single call, the four classical questions
about the **quantitative shape** of an Arabic text — what is it made of, how
good is it, which words dominate it, and which fixed expressions does it
contain::

    from aranorm import profile, quality, wordfreq, idioms

    report = profile(text)
    report.axes          # 22 analysis axes, each a plain dict (labels + metrics)
    report.insights      # cross-signal notes derived from two or more axes

    verdict = quality(text)
    verdict.score        # composite 0-100
    verdict.components   # weighted per-component scores with issues
    verdict.suggestions  # actionable improvement suggestions

    freq = wordfreq(text)
    freq.frequency_table     # rank-ordered FrequencyEntry records
    freq.type_token_ratio    # lexical diversity 0.0-1.0
    freq.zipf_exponent       # Zipf slope over the ranked table

    found = idioms(text)
    found.idioms             # offset-addressable IdiomSpan records
    found.by_category        # category -> spans (دعاء، استدراك، أمثال ...)
    found.unique_idioms      # canonical forms, first-occurrence order

The surfaces reuse the exact engines the ``textprofile``/``quality``/
``freqprofile``/``idioms`` CLI commands have always used — one
implementation, three entry points, no drift.

All four analyses are **rule-based and fully deterministic**: no models, no
network, no randomness.

Validation contract: non-``str`` input raises
:class:`~aranorm.exceptions.InvalidTextError`. Empty or whitespace-only
text is valid: ``profile("")`` still returns the 22 axes (each axis empty),
``quality("")`` scores the empty text, ``wordfreq("")`` reports zero tokens
and ``idioms("")`` finds no idioms. Typical cost: sub-millisecond for a
screenful of text (``profile`` runs all 22 axes and costs a few
milliseconds).

Examples
--------
>>> from aranorm import profile, quality, wordfreq, idioms
>>> report = profile("شكراً لك على المساعدة السريعة. لكن هناك مشكلة صغيرة في التوقيت.")
>>> len(report.axes)
22
>>> report.axes["sentiment"]["label"]
'negative'
>>> report.insights[0].rule
'root_rich'
>>> verdict = quality("هذا نص عربي خالٍ من الأخطاء الإملائية، مكتوب بجُمل قصيرة واضحة ومرتبة.")
>>> verdict.label
'good'
>>> verdict.components[0].name
'spelling'
>>> freq = wordfreq("العلم نور والعلم حياة. العلم يرفع صاحبه.")
>>> (freq.total_tokens, freq.unique_types)
(7, 6)
>>> freq.frequency_table[0].word, freq.frequency_table[0].count
('العلم', 2)
>>> found = idioms("إن شاء الله سافر غداً على أي حال")
>>> found.idiom_count
2
>>> found.idioms[0].category
'دعاء'
>>> idioms("").idiom_count
0
"""

from __future__ import annotations

from typing import Any, Dict

from aranorm.analysis.idiom_analyzer import IdiomAnalysisResult, IdiomSpan, analyze_idioms
from aranorm.analysis.profiler import ProfilerInsight, ProfilerResult, analyze_profile
from aranorm.analysis.quality_score import ComponentScore, TextQualityScore, analyze_quality
from aranorm.analysis.word_frequency import (
    FrequencyEntry,
    WordFrequencyProfiler,
    WordFrequencyResult,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "ComponentScore",
    "FrequencyEntry",
    "IdiomAnalysisResult",
    "IdiomSpan",
    "ProfilerInsight",
    "ProfilerResult",
    "TextQualityScore",
    "WordFrequencyResult",
    "idioms",
    "profile",
    "quality",
    "wordfreq",
]


def profile(text: str) -> ProfilerResult:
    """Run the full 22-axis text profile in one call.

    Parameters
    ----------
    text:
        The input Arabic text (one or more sentences).

    Returns
    -------
    ProfilerResult
        Frozen record with ``text``, ``axes`` (a ``dict`` mapping each of
        the 22 axis names — sentiment, coherence, quality, style, rhythm,
        figurate, quotation, loanwords, root_density, contrast, fillers,
        complexity, rquestions, anaphora, wordplay and the numeric axes —
        to its plain-dict payload with ``label`` and axis metrics) and
        ``insights`` (cross-signal ``ProfilerInsight`` notes with ``rule``
        and ``message`` derived from two or more axes). Carries
        ``to_dict()`` / ``to_json()``.

    Example
    -------
    >>> from aranorm import profile
    >>> report = profile("شكراً لك على المساعدة السريعة. لكن هناك مشكلة صغيرة في التوقيت.")
    >>> len(report.axes)
    22
    >>> report.axes["sentiment"]["label"]
    'negative'
    >>> report.axes["quality"]["label"]
    'good'
    >>> report.insights[0].rule
    'root_rich'
    """
    if not isinstance(text, str):
        raise InvalidTextError("profile() expects a str, got " + type(text).__name__)
    return analyze_profile(text)


def quality(text: str) -> TextQualityScore:
    """Score the overall quality of a text in one call.

    Parameters
    ----------
    text:
        The input Arabic text.

    Returns
    -------
    TextQualityScore
        Frozen record with ``score`` (composite 0-100), ``label``
        (``"excellent"`` >= 90, ``"good"`` >= 75, ``"fair"`` >= 55,
        ``"poor"`` below 55), ``components`` (weighted ``ComponentScore``
        records: ``name``, ``score`` 0-100, ``weight`` 0.0-1.0,
        ``issues``), ``issues`` (aggregated problems),
        ``suggestions`` (actionable improvements) and
        ``analyzed_text_length``. Carries ``to_dict()`` / ``to_json()`` /
        ``summary()``.

    Example
    -------
    >>> from aranorm import quality
    >>> verdict = quality("هذا نص عربي خالٍ من الأخطاء الإملائية، مكتوب بجُمل قصيرة واضحة ومرتبة.")
    >>> verdict.label
    'good'
    >>> 75 <= verdict.score < 90
    True
    >>> verdict.components[0].name
    'spelling'
    >>> verdict.components[0].score
    100.0
    """
    if not isinstance(text, str):
        raise InvalidTextError("quality() expects a str, got " + type(text).__name__)
    return analyze_quality(text)


def wordfreq(text: str, top_n: int = 10) -> WordFrequencyResult:
    """Profile word frequency and lexical diversity in one call.

    Parameters
    ----------
    text:
        The input Arabic text.
    top_n:
        How many top words to keep in ``frequency_table`` (default 10).

    Returns
    -------
    WordFrequencyResult
        Frozen record with ``original_text``, ``total_tokens``,
        ``unique_types``, ``frequency_table`` (rank-ordered
        ``FrequencyEntry`` records: ``word``, ``count``, ``rank``,
        ``relative_frequency``, ``first_positions``), ``type_token_ratio``
        and ``corrected_ttr`` and ``root_ttr`` (lexical diversity
        0.0-1.0), ``lexical_density`` (content-word share),
        ``zipf_exponent`` (``None`` below 4 ranked types) and ``top_n``.
        Carries ``to_dict()`` / ``to_json()``.

    Example
    -------
    >>> from aranorm import wordfreq
    >>> freq = wordfreq("العلم نور والعلم حياة. العلم يرفع صاحبه.")
    >>> (freq.total_tokens, freq.unique_types)
    (7, 6)
    >>> freq.frequency_table[0].word, freq.frequency_table[0].count
    ('العلم', 2)
    >>> round(freq.type_token_ratio, 4)
    0.8571
    >>> wordfreq("").total_tokens
    0
    """
    if not isinstance(text, str):
        raise InvalidTextError("wordfreq() expects a str, got " + type(text).__name__)
    return WordFrequencyProfiler(top_n=top_n).profile(text)


def idioms(text: str) -> IdiomAnalysisResult:
    """Detect Arabic idioms and fixed expressions in one call.

    Parameters
    ----------
    text:
        The input Arabic text.

    Returns
    -------
    IdiomAnalysisResult
        Frozen record with ``original_text``, ``idioms`` (offset-addressable
        ``IdiomSpan`` records: ``text`` as it appears, ``canonical``,
        ``category`` (دعاء، استدراك، أمثال، ...), ``start``/``end``),
        ``idiom_count``, ``by_category`` (category -> spans) and
        ``unique_idioms`` (canonical forms in first-occurrence order).
        Carries ``to_dict()`` / ``to_json()``.

    Example
    -------
    >>> from aranorm import idioms
    >>> found = idioms("إن شاء الله سافر غداً على أي حال")
    >>> found.idiom_count
    2
    >>> found.idioms[0].text
    'إن شاء الله'
    >>> found.idioms[0].category
    'دعاء'
    >>> found.idioms[1].start, found.idioms[1].end
    (22, 32)
    >>> idioms("").idiom_count
    0
    """
    if not isinstance(text, str):
        raise InvalidTextError("idioms() expects a str, got " + type(text).__name__)
    return analyze_idioms(text)


def _manifest() -> Dict[str, Any]:  # pragma: no cover - informational helper
    return {
        "functions": ["profile", "quality", "wordfreq", "idioms"],
        "quality_labels": ["excellent", "good", "fair", "poor"],
        "profile_axes": 22,
        "diversity_metrics": ["type_token_ratio", "corrected_ttr", "root_ttr", "lexical_density", "zipf_exponent"],
        "offset_addressable": True,
        "deterministic": True,
        "empty_input": "22 empty axes / a scored empty text / zero tokens / no idioms",
    }
