"""The one-call style surface (since 1.37.0).

One function that answers "what register is this Arabic text written in —
and what pulls it there?" in a single call::

    from aranorm import style

    result = style(text)
    result.label             # "formal" / "semi_formal" / "informal" / "mixed" / "digital"
    result.style_index       # float in [-1, 1]; positive formal, negative informal/digital
    result.signals           # StyleSignals: formal_markers, colloquial_markers, digital_signals
    result.formal_words      # the MSA particles/words that pulled the text formal
    result.colloquial_words  # the dialectal vocabulary that pulled it informal
    result.elongations       # digital signal hits (emoji:N, elongation:N, slang:N)
    result.emoji_count       # raw emoji count in the input

The surface reuses the exact engine the ``style`` CLI command and the
``analyze_style`` one-shot have always used — one implementation, three
entry points, no drift.

Register detection is **lexicon- and pattern-based and fully
deterministic**: no models, no network, no randomness. It scores three
independent signal families:

- *formal markers*: Modern Standard Arabic particles and prepared-prose
  vocabulary (كي، لذا، بناءً، وفقاً، التوصيات، ...).
- *colloquial markers*: dialectal vocabulary across major dialects
  (يلا، شو، إيش، وين، دحين، ...).
- *digital signals*: emoji density, character elongation (ممتازاااا) and
  chat-slang patterns — the signature of chat and social-media register.

The overall ``style_index`` is a weighted blend
``0.45*formal − 0.40*colloquial − 0.35*digital`` mapped to labels in
``[-1, 1]``. Every matched word and signal is reported, so the verdict is
always explainable.

Validation contract: non-``str`` input raises
:class:`~aranorm.exceptions.InvalidTextError`. Empty or whitespace-only
text is valid: ``style("")`` yields index ``0.0`` with the neutral-zone
label ``"digital"`` (the engine maps the ``(-0.03, 0.03]`` index band to
``"digital"``; an empty text carries no register evidence). Typical cost:
sub-millisecond for a screenful of text.

Examples
--------
>>> from aranorm import style
>>> r = style("كي ننجز لذا نبني وبالتالي نستمر")
>>> r.label
'formal'
>>> r.formal_words
['كي', 'لذا']
>>> style("يلا حبيبي شو الجديد").label
'informal'
>>> style("").style_index
0.0
"""

from __future__ import annotations

from typing import Any, Dict

from aranorm.analysis.style_analyzer import (
    StyleAnalysisResult,
    StyleAnalyzer,
    StyleSignals,
)
from aranorm.exceptions import InvalidTextError

__all__ = ["StyleAnalysisResult", "StyleSignals", "style"]


def style(text: str) -> StyleAnalysisResult:
    """Score the register (style) of Arabic text in one call — deterministic.

    Parameters
    ----------
    text:
        The input Arabic text.

    Returns
    -------
    StyleAnalysisResult
        Frozen record with ``label`` (``"formal"`` / ``"semi_formal"`` /
        ``"informal"`` / ``"mixed"`` / ``"digital"``), ``style_index``
        (float in ``[-1, 1]``), ``signals`` (normalized
        formal/colloquial/digital intensities), ``formal_words``,
        ``colloquial_words``, ``elongations`` and ``emoji_count``.
        Carries ``to_dict()`` / ``to_json()`` matching the CLI JSON keys.

    Example
    -------
    >>> from aranorm import style
    >>> style("كي ننجز لذا نبني وبالتالي نستمر").label
    'formal'
    >>> style("يلا حبيبي شو الجديد").label
    'informal'
    >>> style("").style_index
    0.0
    """
    if not isinstance(text, str):
        raise InvalidTextError("style() expects a str, got " + type(text).__name__)
    return StyleAnalyzer().analyze(text)


def _manifest() -> Dict[str, Any]:  # pragma: no cover - informational helper
    return {
        "function": "style",
        "labels": ["formal", "semi_formal", "informal", "mixed", "digital"],
        "signal_families": ["formal_markers", "colloquial_markers", "digital_signals"],
        "index_range": [-1.0, 1.0],
        "deterministic": True,
        "empty_input": "digital label with index 0.0",
    }
