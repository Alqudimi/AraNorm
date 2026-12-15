"""The one-call wordplay surface (since 1.35.0).

One function that answers "is this text playful — and where exactly does
it play?" in a single call::

    from aranorm import wordplay

    result = wordplay(text)
    result.label               # "playful" / "moderate" / "literal"
    result.paronomasia_pairs   # near-homophone word pairs (jinās)
    result.tamm_pairs          # exact-skeleton jinās pairs
    result.saj_lines           # rhymed sentence-final runs (saj')
    result.pun_words           # words punning over two neighbours
    result.wordplay_density    # mentions per 100 words
    result.mentions            # every hit with exact character offsets

The surface reuses the exact engine the ``wordplay`` CLI command and the
``analyze_wordplay`` one-shot have always used — one implementation, three
entry points, no drift.

Wordplay detection is **lexicon- and pattern-based and fully
deterministic**: no models, no network, no randomness. It detects the
three classical Arabic rhetorical figures most relevant to modern NLP:

- *jinās* (paronomasia): near-homophone word pairs that share a skeleton
  but differ in one or two radicals (both the exact-skeleton ``tām``
  variant and the weaker ``nāqiṣ`` variant).
- *saj'*: rhymed sentence-final words that form rhythmic runs (the
  signature of oratory and advertising copy).
- *puns*: a single word that plays over two distinct neighbours at once.

The output of the same input is always identical. Every mention carries
exact ``start``/``end`` character offsets so downstream tools can
highlight the played words in the original string.

Validation contract: non-``str`` input raises
:class:`~aranorm.exceptions.InvalidTextError`. Empty or whitespace-only
text is valid: ``wordplay("")`` yields a ``literal`` result with no
mentions and density ``0.0`` — no wordplay detected is a valid verdict,
not an error. Typical cost: sub-millisecond for a screenful of text.

Examples
--------
>>> from aranorm import wordplay
>>> r = wordplay("العلم يبني صاحبه، والعمل يرفع صاحبه")
>>> r.label
'moderate'
>>> r.paronomasia_pairs
[('العلم', 'والعمل')]
>>> wordplay("القمر يضيء الليل").label
'literal'
>>> wordplay("").label
'literal'
"""

from __future__ import annotations

from typing import Any, Dict

from aranorm.analysis.wordplay_analyzer import (
    WordPlayAnalyzer,
    WordplayMention,
    WordplayResult,
)
from aranorm.exceptions import InvalidTextError

__all__ = ["WordplayMention", "WordplayResult", "wordplay"]


def wordplay(text: str) -> WordplayResult:
    """Detect Arabic wordplay (jinās, saj', puns) in one call — deterministic.

    Parameters
    ----------
    text:
        The input Arabic text.

    Returns
    -------
    WordplayResult
        Frozen record with ``label`` (``"playful"`` / ``"moderate"`` /
        ``"literal"``), ``paronomasia_pairs``, ``tamm_pairs``,
        ``saj_lines``, ``pun_words``, ``wordplay_density`` (per 100
        words), ``word_count`` and ``mentions`` with exact offsets.
        Carries ``to_dict()`` / ``to_json()`` matching the CLI JSON keys.

    Example
    -------
    >>> from aranorm import wordplay
    >>> wordplay("العلم يبني صاحبه، والعمل يرفع صاحبه").label
    'moderate'
    >>> wordplay("").label
    'literal'
    """
    if not isinstance(text, str):
        raise InvalidTextError("wordplay() expects a str, got " + type(text).__name__)
    return WordPlayAnalyzer().analyze(text)


def _manifest() -> Dict[str, Any]:  # pragma: no cover - informational helper
    return {
        "function": "wordplay",
        "labels": ["playful", "moderate", "literal"],
        "kinds": ["paronomasia", "jinās_tām", "saj", "pun"],
        "deterministic": True,
        "empty_input": "literal with 0.0 density",
    }
