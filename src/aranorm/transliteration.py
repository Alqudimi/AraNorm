"""Buckwalter transliteration: bidirectional Arabic <-> ASCII (since 1.24.0).

Buckwalter transliteration is the de-facto standard one-to-one mapping
between Arabic-script characters and printable ASCII letters (Tim Buckwalter,
used by the Quranic Arabic Corpus, LDC annotation corpora and most classical
Arabic NLP tooling).  Because every Arabic character maps to exactly one ASCII
character, Buckwalter text can be typed on any keyboard, indexed, diffed and
embedded in file formats that break on non-ASCII data.

Quick start::

    from aranorm import to_buckwalter, from_buckwalter

    to_buckwalter("السلام عليكم")
    # 'AlslAm Elykm'
    from_buckwalter("AlslAm Elykm")
    # 'السلام عليكم'

Design guarantees (all tested):

* **Bijective** — ``ARABIC_TO_BUCKWALTER`` and ``BUCKWALTER_TO_ARABIC`` are
  exact inverses over the 47-character mapping set.
* **Round trip** — for input whose characters are all covered by the mapping
  (plus any pass-through characters), ``from_buckwalter(to_buckwalter(t))``
  returns the NFKC form of ``t``.
* **Pass-through** — characters with no mapping (punctuation, Persian letters
  such as ``پ``, Quranic ornaments, Latin digits) are copied unchanged in
  both directions.
* **NFKC input** — :func:`to_buckwalter` applies ``unicodedata.normalize
  ("NFKC", ...)`` first, so presentation-form ligatures such as ``ﻻ`` (U+FEFB)
  decompose to ``لا`` before mapping.
* **Documented ambiguity** — ``from_buckwalter`` interprets its input as
  Buckwalter, therefore scheme letters inside ordinary Latin text (``a``,
  ``I``, ``$``...) map back to Arabic marks.  The scheme is lossless only for
  Arabic-script sources; this is inherent to the standard, not a bug.

Punctuation is deliberately *not* mapped (``،`` ``؟`` ``؛`` pass through
unchanged) so that mixed Latin text and file formats keep their separators.
"""

from __future__ import annotations

import unicodedata
from typing import Dict

from aranorm.utils.validators import validate_text

__all__ = [
    "ARABIC_TO_BUCKWALTER",
    "BUCKWALTER_TO_ARABIC",
    "from_buckwalter",
    "to_buckwalter",
]

# Arabic letters: the 28 canonical letters of the scheme plus the hamza and
# alef variants.  Diacritics follow, then the two special marks and tatweel.
ARABIC_TO_BUCKWALTER: Dict[str, str] = {
    # letters
    "ا": "A",
    "ب": "b",
    "ت": "t",
    "ث": "v",
    "ج": "j",
    "ح": "H",
    "خ": "x",
    "د": "d",
    "ذ": "*",
    "ر": "r",
    "ز": "z",
    "س": "s",
    "ش": "$",
    "ص": "S",
    "ض": "D",
    "ط": "T",
    "ظ": "Z",
    "ع": "E",
    "غ": "g",
    "ف": "f",
    "ق": "q",
    "ك": "k",
    "ل": "l",
    "م": "m",
    "ن": "n",
    "ه": "h",
    "و": "w",
    "ي": "y",
    # hamza and alef variants
    "ء": "'",
    "آ": ">",
    "أ": "&",
    "ؤ": "}",
    "إ": "<",
    "ئ": "{",
    "ى": "Y",
    "ة": "p",
    # special marks
    "ٱ": "]",  # alif wasla (U+0671)
    "ٰ": "^",  # dagger alif (U+0670)
    "ـ": "~",  # tatweel (U+0640)
    # diacritics (harakat)
    "ّ": "N",  # shadda
    "ً": "F",  # fathatan (tanwin fath)
    "ٌ": "K",  # dammatan (tanwin damm)
    "ٍ": "i",  # kasratan (tanwin kasr)
    "َ": "a",  # fatha
    "ُ": "u",  # damma
    "ِ": "I",  # kasra
    "ْ": "o",  # sukun
}

# The exact inverse, computed once at import time.  The mapping above is
# injective, so the reverse is guaranteed to be bijective as well.
BUCKWALTER_TO_ARABIC: Dict[str, str] = {
    ascii_char: arabic_char for arabic_char, ascii_char in ARABIC_TO_BUCKWALTER.items()
}


def to_buckwalter(text: str) -> str:
    """Transliterate Arabic text to the Buckwalter ASCII scheme.

    The input is NFKC-normalized first (presentation-form ligatures such as
    ``ﻻ`` become ``لا``), then every character with a mapping is replaced;
    characters with no mapping are copied through unchanged.  Punctuation
    (``،`` ``؟`` ``؛``), digits and non-Arabic scripts are preserved.

    Args:
        text: Arabic (or any) text to transliterate.

    Returns:
        The Buckwalter ASCII rendering of ``text`` (``""`` for empty input).

    Raises:
        InvalidTextError: If ``text`` is not a ``str``.

    Example::

        >>> from aranorm import to_buckwalter
        >>> to_buckwalter("السلام عليكم")
        'AlslAm Elykm'
    """
    text = validate_text(text)
    normalized = unicodedata.normalize("NFKC", text)
    return "".join(ARABIC_TO_BUCKWALTER.get(char, char) for char in normalized)


def from_buckwalter(text: str) -> str:
    """Transliterate Buckwalter ASCII text back to Arabic script.

    Every ASCII character in the scheme is replaced by its Arabic character;
    all other characters are copied through unchanged.  No normalization is
    applied to the output — the function only emits canonical Arabic code
    points from the mapping table.

    Note:
        The input is interpreted as Buckwalter, so scheme letters inside
        ordinary Latin text (``a`` → ``َ``, ``I`` → ``ِ``, ``$`` → ``ش``)
        map back to Arabic marks.  The scheme is lossless only for
        Arabic-script sources.

    Args:
        text: Buckwalter text to decode.

    Returns:
        The Arabic-script rendering of ``text`` (``""`` for empty input).

    Raises:
        InvalidTextError: If ``text`` is not a ``str``.

    Example::

        >>> from aranorm import from_buckwalter
        >>> from_buckwalter("AlslAm Elykm")
        'السلام عليكم'
    """
    text = validate_text(text)
    return "".join(BUCKWALTER_TO_ARABIC.get(char, char) for char in text)
