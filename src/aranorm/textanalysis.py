"""The one-call text-analysis surface (since 1.43.0).

Two functions that answer, in a single call, the two remaining
"describe the text" questions not yet covered by the other one-call
surfaces — what is the full statistical anatomy of the text, and where
does it deploy classical antithesis (تضاد / طباق)::

    from aranorm import textanalysis, contrast

    report = textanalysis(text)
    report.total_words          # Arabic words only
    report.top_content_words    # rank-ordered (word, count) pairs
    report.lexical_diversity    # unique / total words
    report.estimated_complexity # simple / moderate / complex
    report.dialect_hint         # EGY / GLF / LEV / IRQ / NOR or None

    verdict = contrast(text)
    verdict.label               # contrastive / moderate / neutral
    verdict.contrast_pairs      # offset-addressable ContrastPair records
    verdict.unique_pairs        # distinct antonym pairs used
    verdict.contrast_density    # contrast-bearing words / all words

The surfaces reuse the exact engines behind the ``contrast`` CLI command
and the ``aranorm.analysis`` family — one implementation, multiple entry
points, no drift.

Both analyses are **rule-based and fully deterministic**: no models, no
network, no randomness. ``textanalysis`` runs the composite
:class:`~aranorm.analysis.text_analyzer.TextAnalyzer` engine (stop-word
density via the universal stop-words registry, content-word mining, word
and content frequency tables, sentence statistics, complexity heuristic
and a stop-word dialect hint); ``contrast`` runs the
:class:`~aranorm.analysis.contrast_analyzer.ContrastAnalyzer` antonym
engine over a curated lexicon of 100+ high-confidence Arabic opposite
pairs, with proclitic and article handling (``والنهار`` still matches
``ليل``).

Validation contract: non-``str`` input raises
:class:`~aranorm.exceptions.InvalidTextError`. Empty or whitespace-only
text is valid: ``textanalysis("")`` returns the zeroed report and
``contrast("")`` is a ``"neutral"`` verdict with no pairs.

Examples
--------
>>> from aranorm import textanalysis, contrast
>>> report = textanalysis("ذهب الطالب إلى المدرسة مبكراً ليجد المدرسة مفتوحة.")
>>> (report.total_tokens, report.total_words, report.unique_words)
(8, 8, 7)
>>> report.top_content_words[0]
('المدرسة', 2)
>>> round(report.stop_words_ratio, 4)
0.25
>>> round(report.lexical_diversity, 4)
0.875
>>> report.estimated_complexity
'moderate'
>>> verdict = contrast("الليل والنهار، والصواب والخطأ")
>>> verdict.label
'contrastive'
>>> verdict.contrast_pairs_count
2
>>> verdict.contrast_pairs[0].member_a, verdict.contrast_pairs[0].member_b
('الليل', 'والنهار')
>>> verdict.contrast_pairs[0].second_start
6
>>> verdict.unique_pairs
2
>>> contrast("").contrast_pairs_count
0
"""

from __future__ import annotations

from typing import Any, Dict

from aranorm.analysis.contrast_analyzer import ContrastPair, ContrastResult, analyze_contrast
from aranorm.analysis.text_analyzer import TextAnalysisResult, TextAnalyzer
from aranorm.exceptions import InvalidTextError

__all__ = [
    "ContrastPair",
    "ContrastResult",
    "TextAnalysisResult",
    "contrast",
    "textanalysis",
]


def textanalysis(text: str, *, top_n: int = 10) -> TextAnalysisResult:
    """Run the composite full-text statistical analysis in one call.

    Parameters
    ----------
    text:
        The input Arabic text (one or more sentences).
    top_n:
        How many top content words to keep in ``top_content_words``
        (default 10).

    Returns
    -------
    TextAnalysisResult
        Frozen record with ``original_text``, ``total_tokens`` (whitespace
        tokens), ``total_words`` (non-empty Arabic words only),
        ``total_chars`` (Arabic-word characters), ``unique_words``,
        ``stop_words_count`` / ``stop_words_ratio`` (0.0-1.0),
        ``content_words_count`` / ``content_words_ratio`` (0.0-1.0),
        ``content_words`` (order-preserving), ``stop_words_found`` and
        ``stop_words_by_category``, ``word_frequency`` and
        ``content_word_frequency`` dicts, ``top_content_words`` (rank
        ordered ``(word, count)`` pairs), ``avg_word_length``,
        ``lexical_diversity`` (unique / total words, 0.0-1.0),
        ``stop_word_density`` (stop words per sentence),
        ``estimated_complexity`` (``"simple"`` / ``"moderate"`` /
        ``"complex"``), ``sentence_count``, ``avg_sentence_length`` and
        ``dialect_hint`` (``"EGY"``/``"GLF"``/``"LEV"``/``"IRQ"``/``"NOR"``
        or ``None``). Carries ``to_dict()`` / ``to_json()``.

    Example
    -------
    >>> from aranorm import textanalysis
    >>> report = textanalysis("ذهب الطالب إلى المدرسة مبكراً ليجد المدرسة مفتوحة.")
    >>> (report.total_tokens, report.total_words, report.unique_words)
    (8, 8, 7)
    >>> report.top_content_words[0]
    ('المدرسة', 2)
    >>> round(report.stop_words_ratio, 4)
    0.25
    >>> round(report.lexical_diversity, 4)
    0.875
    >>> report.estimated_complexity
    'moderate'
    >>> textanalysis("").total_words
    0
    """
    if not isinstance(text, str):
        raise InvalidTextError("textanalysis() expects a str, got " + type(text).__name__)
    return TextAnalyzer(top_n=top_n).analyze(text)


def contrast(text: str) -> ContrastResult:
    """Detect Arabic antonym pairs (تضاد / طباق) in one call.

    Parameters
    ----------
    text:
        The input Arabic text.

    Returns
    -------
    ContrastResult
        Frozen record with ``contrast_pairs`` (offset-addressable
        ``ContrastPair`` records: ``member_a``, ``member_b``, the
        ``second_start``/``second_end`` character span of the member that
        completes the opposition, and the ``normalised_key`` used for
        grouping), ``contrast_density`` (contrast-bearing words over all
        words), ``unique_pairs`` and ``label`` (``"contrastive"`` /
        ``"moderate"`` / ``"neutral"`` derived from the density).
        Carries ``to_dict()`` / ``to_json()`` and the
        ``contrast_pairs_count`` property.

    Example
    -------
    >>> from aranorm import contrast
    >>> verdict = contrast("الليل والنهار، والصواب والخطأ")
    >>> verdict.label
    'contrastive'
    >>> verdict.contrast_pairs_count
    2
    >>> verdict.contrast_pairs[0].member_a, verdict.contrast_pairs[0].member_b
    ('الليل', 'والنهار')
    >>> verdict.contrast_pairs[0].second_start
    6
    >>> verdict.unique_pairs
    2
    >>> round(verdict.contrast_density, 4)
    1.0
    >>> contrast("").label
    'neutral'
    """
    if not isinstance(text, str):
        raise InvalidTextError("contrast() expects a str, got " + type(text).__name__)
    return analyze_contrast(text)


def _manifest() -> Dict[str, Any]:  # pragma: no cover - informational helper
    return {
        "functions": ["textanalysis", "contrast"],
        "complexity_labels": ["simple", "moderate", "complex"],
        "contrast_labels": ["contrastive", "moderate", "neutral"],
        "dialect_hints": ["EGY", "GLF", "LEV", "IRQ", "NOR"],
        "method": "rule_and_dictionary_composite_text_statistics_and_antonym_detection",
        "offset_addressable": True,
        "deterministic": True,
        "empty_input": "a zeroed report / a neutral verdict with no pairs",
    }
