"""The one-call rhetoric surface (since 1.38.0).

Two functions that answer, in a single call, the two classical questions of
Arabic balāgha applied to modern text analysis::

    from aranorm import figurate, rhythm

    result = figurate(text)
    result.label             # "rich" / "moderate" / "plain"
    result.figure_index      # float in [0, 1]
    result.figures           # e.g. ["tibaq", "tashbih"]
    result.occurrences       # FigureOccurrence records with exact offsets
    result.simile_count      # tashbih (simile) bridges like كما / مثل / كأنّ
    result.tibaq_count       # antonym pairs in one sentence (خير/شر، نور/ظلام)
    result.taraduf_count     # synonym pairs in one sentence (عظيم/كبير)
    result.takrir_count      # a content word repeated three or more times

    cadence = rhythm(text)
    cadence.label             # "rhythmic" / "semi_rhythmic" / "flat"
    cadence.rhythm_index      # float in [0, 1]
    cadence.saj_pairs         # SajPair records (rhymed-prose clause pairs)
    cadence.parallel_balance  # near 1.0 = deliberately symmetrical clauses
    cadence.repetition_density
    cadence.poetic_line_ratio # short-line formatting typical of verse

The surfaces reuse the exact engines the ``figurate`` and ``rhythm`` CLI
commands and the ``analyze`` pipeline stages have always used — one
implementation, three entry points, no drift.

Both analyses are **rule-based and fully deterministic**: no models, no
network, no randomness. Diacritics are stripped and hamza forms unified so
inflected variants match reliably. ``figurate()`` reports every hit with
exact character offsets; ``rhythm()`` reports the four indicator signals and
the saj clause pairs with their shared rhyming stem, so every verdict is
explainable.

Validation contract: non-``str`` input raises
:class:`~aranorm.exceptions.InvalidTextError`. Empty or whitespace-only text
is valid: ``figurate("")`` yields index ``0.0`` with label ``"plain"`` and
``rhythm("")`` yields index ``0.0`` with label ``"flat"``. Typical cost:
sub-millisecond for a screenful of text.

Examples
--------
>>> from aranorm import figurate, rhythm
>>> r = figurate("العلم نور، والجهل ظلام")
>>> r.label
'moderate'
>>> "tibaq" in r.figures
True
>>> cadence = rhythm("كتبَ، فتعلم. وعلمَ، فنفع. ونفعَ، فانتفع")
>>> cadence.label in ("rhythmic", "semi_rhythmic")
True
>>> figurate("").figure_index
0.0
>>> rhythm("").label
'flat'
"""

from __future__ import annotations

from typing import Any, Dict

from aranorm.analysis.figurate_analyzer import (
    FigureOccurrence,
    FigurateAnalyzer,
    FigurativeResult,
)
from aranorm.analysis.rhythm_analyzer import (
    RhythmAnalyzer,
    RhythmResult,
    SajPair,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "FigureOccurrence",
    "FigurativeResult",
    "RhythmResult",
    "SajPair",
    "figurate",
    "rhythm",
]


def figurate(text: str) -> FigurativeResult:
    """Detect Arabic rhetorical figures in one call — deterministic.

    Parameters
    ----------
    text:
        The input Arabic text.

    Returns
    -------
    FigurativeResult
        Frozen record with ``label`` (``"rich"`` / ``"moderate"`` /
        ``"plain"``), ``figure_index`` (float in ``[0, 1]``), the detected
        ``figures`` list, offset-addressable ``occurrences``, per-figure
        counters (``simile_count``, ``tibaq_count``, ``taraduf_count``,
        ``takrir_count``), ``takrir_words`` and ``word_count``. Carries
        ``to_dict()`` / ``to_json()`` matching the CLI JSON keys.

    Example
    -------
    >>> from aranorm import figurate
    >>> figurate("العلم نور، والجهل ظلام").label
    'moderate'
    >>> figurate("").figure_index
    0.0
    """
    if not isinstance(text, str):
        raise InvalidTextError("figurate() expects a str, got " + type(text).__name__)
    return FigurateAnalyzer().analyze(text)


def rhythm(text: str) -> RhythmResult:
    """Score the rhythmic signal of Arabic text in one call — deterministic.

    Parameters
    ----------
    text:
        The input Arabic text.

    Returns
    -------
    RhythmResult
        Frozen record with ``label`` (``"rhythmic"`` / ``"semi_rhythmic"`` /
        ``"flat"``), ``rhythm_index`` (float in ``[0, 1]``), ``saj_signals``
        count, offset-addressable ``saj_pairs`` (``SajPair`` with
        ``clause_a`` / ``clause_b`` / ``shared_stem``), ``parallel_balance``,
        ``repetition_density``, ``poetic_line_ratio``, ``sentence_count`` and
        ``word_count``. Carries ``to_dict()`` / ``to_json()`` matching the
        CLI JSON keys.

    Example
    -------
    >>> from aranorm import rhythm
    >>> rhythm("كتبَ، فتعلم. وعلمَ، فنفع. ونفعَ، فانتفع").label
    'rhythmic'
    >>> rhythm("").label
    'flat'
    """
    if not isinstance(text, str):
        raise InvalidTextError("rhythm() expects a str, got " + type(text).__name__)
    return RhythmAnalyzer().analyze(text)


def _manifest() -> Dict[str, Any]:  # pragma: no cover - informational helper
    return {
        "functions": ["figurate", "rhythm"],
        "figurate_figures": ["tashbih", "tibaq", "taraduf", "takrir"],
        "figurate_labels": ["rich", "moderate", "plain"],
        "rhythm_labels": ["rhythmic", "semi_rhythmic", "flat"],
        "index_range": [0.0, 1.0],
        "deterministic": True,
        "empty_input": "plain (index 0.0) and flat (index 0.0)",
    }
