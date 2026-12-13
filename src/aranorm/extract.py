"""The one-call extraction surface (since 1.28.0).

One function that pulls structured entities *out* of raw Arabic text —
instead of just removing them — using the exact patterns the processors
and :func:`~aranorm.diagnose` use, so extraction can never drift from
what the engine actually detects::

    from aranorm import extract

    result = extract("راسلني على info@site.com أو زر https://site.com #تقنية")
    result.count          # 3
    for entity in result.entities:
        print(entity.kind, entity.value, entity.start, entity.end)

    result["emails"]      # tuple of email entities only
    result["hashtags"]    # tuple of hashtag entities only

Eight entity kinds are supported (``EXTRACT_KINDS``): ``urls``,
``emails``, ``html``, ``mentions``, ``hashtags``, ``emojis``,
``arabizi`` and ``numbers``. Every entity is a frozen
:class:`ExtractedEntity` record with ``kind``, ``value`` (the exact
matched text), ``start`` / ``end`` (offsets into the original text) and
``context`` (a deterministic ±10-character snippet).

Ownership rules — every character is claimed by at most one entity, in
the same spirit the diagnose surface assigns findings: the five
structural kinds (``urls`` ``emails`` ``html`` ``mentions``
``hashtags``) own their pattern spans; ``emojis`` are emoji code points
outside those spans; ``arabizi`` tokens are Latin tokens *inside
Arabic text* that fall outside all claimed spans (same definition as
diagnose); ``numbers`` are digit runs (ASCII, Arabic-Indic or Persian)
outside every claimed span — so ``7abibi`` is one Arabizi entity, not a
number plus a word. This keeps ``extract`` results disjoint,
deterministic and consistent with both the processors and
:func:`~aranorm.diagnose`.

Filter by kind by passing kind names positionally::

    extract(text, "urls", "emails")     # only URLs and emails
    extract(text, "numbers")            # only numbers

Unknown kind names raise :class:`~aranorm.exceptions.ConfigurationError`
(listing the valid kinds); non-``str`` input raises
:class:`~aranorm.exceptions.InvalidTextError`. Empty text is valid and
yields an empty result. Typical cost: sub-millisecond, pure detection —
no pipeline construction, fully deterministic.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Dict, Iterator, List, Mapping, Tuple

from aranorm.exceptions import ConfigurationError
from aranorm.processors.emoji_processor import EmojiProcessor
from aranorm.utils.constants import ARABIC_INDIC_DIGITS, ARABIC_LETTERS, PERSIAN_DIGITS
from aranorm.utils.patterns import (
    ARABIZI_WORD_PATTERN,
    EMAIL_PATTERN,
    HASHTAG_PATTERN,
    HTML_PATTERN,
    MENTION_PATTERN,
    URL_PATTERN,
)
from aranorm.utils.validators import validate_text

if TYPE_CHECKING:  # pragma: no cover
    from aranorm.redact import RedactResult

__all__ = ["EXTRACT_KINDS", "ExtractedEntity", "ExtractResult", "extract"]

# Stable presentation order of the eight kinds (deterministic output).
EXTRACT_KINDS: Tuple[str, ...] = (
    "urls",
    "emails",
    "html",
    "mentions",
    "hashtags",
    "emojis",
    "arabizi",
    "numbers",
)

_VALID_KINDS = frozenset(EXTRACT_KINDS)
_IS_EMOJI = EmojiProcessor._is_emoji
_LATIN_LETTER_RE = re.compile(r"[A-Za-z]")
_ASCII_DIGIT_RE = re.compile(r"[0-9]+")
_ARABIC_DIGIT_RE = re.compile("[" + ARABIC_INDIC_DIGITS + "]+")
_PERSIAN_DIGIT_RE = re.compile("[" + PERSIAN_DIGITS + "]+")
_DIGIT_TO_ASCII = str.maketrans(ARABIC_INDIC_DIGITS + PERSIAN_DIGITS, "01234567890123456789")


def _context(text: str, start: int, end: int) -> str:
    """Return a deterministic context snippet around ``text[start:end]``."""
    lo = max(0, start - 10)
    hi = min(len(text), end + 10)
    return text[lo:hi]


def _is_covered(claimed: List[Tuple[int, int]], start: int, end: int) -> bool:
    """True when ``[start, end)`` overlaps any already-claimed span."""
    return any(s < end and e > start for s, e in claimed)


@dataclass(frozen=True)
class ExtractedEntity:
    """One entity extracted from a text.

    Attributes
    ----------
    kind:
        Stable identifier — one of ``EXTRACT_KINDS`` (``"urls"``,
        ``"emails"``, ``"html"``, ``"mentions"``, ``"hashtags"``,
        ``"emojis"``, ``"arabizi"``, ``"numbers"``).
    value:
        The exact matched text (hashtags include the leading ``#``;
        mentions include the leading ``@``).
    start:
        Offset of the first character in the original text.
    end:
        Offset one past the last character (so ``text[start:end] ==
        value`` always holds).
    context:
        Deterministic snippet of the original text with ±10 characters
        of surrounding context.
    """

    kind: str
    value: str
    start: int
    end: int
    context: str

    @property
    def ascii_value(self) -> str:
        """The value with every Arabic-Indic/Persian digit folded to ASCII.

        A generic, always-defined convenience: number entities come back
        in ASCII form (``"٥٦"`` → ``"56"``), and any other kind that
        happens to contain digits keeps them folded too.
        """
        return self.value.translate(_DIGIT_TO_ASCII)

    def to_dict(self) -> Dict[str, Any]:
        """Return a plain JSON-serialisable dictionary."""
        return {
            "kind": self.kind,
            "value": self.value,
            "start": self.start,
            "end": self.end,
            "context": self.context,
        }


@dataclass(frozen=True)
class ExtractResult:
    """All entities extracted from one text.

    Attributes
    ----------
    text:
        The source text, unchanged.
    entities:
        Every extracted entity, sorted by ``start`` (ties broken by
        ``end`` then ``kind``) — a deterministic, disjoint set.
    """

    text: str
    entities: Tuple[ExtractedEntity, ...]

    @property
    def count(self) -> int:
        """Total number of extracted entities."""
        return len(self.entities)

    @property
    def is_empty(self) -> bool:
        """``True`` when no entity was found."""
        return not self.entities

    @property
    def kinds_found(self) -> Tuple[str, ...]:
        """Kinds that actually occurred, in stable ``EXTRACT_KINDS`` order."""
        present = {e.kind for e in self.entities}
        return tuple(kind for kind in EXTRACT_KINDS if kind in present)

    def filter(self, kind: str) -> Tuple[ExtractedEntity, ...]:
        """Return the entities of one *kind*, in document order.

        Raises
        ------
        ConfigurationError
            If *kind* is not one of ``EXTRACT_KINDS``.
        """
        if kind not in _VALID_KINDS:
            raise _unknown_kind_error(kind)
        return tuple(e for e in self.entities if e.kind == kind)

    def by_kind(self) -> Dict[str, Tuple[ExtractedEntity, ...]]:
        """Group entities by kind (keys in stable ``EXTRACT_KINDS`` order)."""
        return {kind: self.filter(kind) for kind in self.kinds_found}

    def __iter__(self) -> Iterator[ExtractedEntity]:
        """Iterate over every extracted entity in document order."""
        return iter(self.entities)

    def __len__(self) -> int:
        """Number of extracted entities (same as :attr:`count`)."""
        return len(self.entities)

    def __getitem__(self, key: Any) -> Any:
        """Two access modes: ``result[0]`` indexes entities, ``result["emails"]`` filters by kind.

        An ``int`` (or ``bool``, following list semantics) indexes into
        :attr:`entities`; a ``str`` filters by kind exactly like
        :meth:`filter` (including its ``ConfigurationError`` for unknown
        kinds).  Anything else raises ``TypeError``.
        """
        if isinstance(key, str):
            return self.filter(key)
        if isinstance(key, int):
            return self.entities[key]
        raise TypeError(
            "ExtractResult indices must be int (entity position) or str (kind name), got {}".format(type(key).__name__)
        )

    def __contains__(self, kind: object) -> bool:
        """``"emails" in result`` — is there at least one entity of that kind?"""
        return isinstance(kind, str) and any(e.kind == kind for e in self.entities)

    def to_dict(self) -> Dict[str, Any]:
        """Return a plain JSON-serialisable dictionary."""
        return {
            "text": self.text,
            "count": self.count,
            "kinds_found": list(self.kinds_found),
            "entities": [e.to_dict() for e in self.entities],
        }

    def to_json(self, *, indent: int = 2) -> str:
        """Serialise to a JSON string (``ensure_ascii=False``)."""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)

    def redact(
        self, *kinds: str, replacement: "str | None" = None, tokens: "Mapping[str, str] | None" = None
    ) -> "RedactResult":
        """Mask this result's entities — the one-call privacy twin of :func:`~aranorm.redact`.

        Applies the exact same splicing as :func:`aranorm.redact.redact`
        to the entities already detected here (no re-detection, so the
        two surfaces can never disagree)::

            extract(text).redact()                      # kind tokens
            extract(text).redact("emails", "mentions")  # only those kinds
            extract(text).redact(replacement="▇")       # uniform mask

        Parameters and errors are identical to
        :func:`~aranorm.redact.redact` (unknown kinds raise
        :class:`~aranorm.exceptions.ConfigurationError`, a non-``str``
        *replacement* or token value too, and passing both *replacement*
        and *tokens* raises it as well).

        Returns
        -------
        RedactResult
            With ``text``, ``redacted``, ``tokens`` (applied
            replacements in document order) and the same accessors as
            the module-level surface.
        """
        from aranorm.redact import _redact_from_entities, _validate_replacement, _validate_tokens

        _validate_replacement(replacement)
        _validate_tokens(tokens)
        if replacement is not None and tokens is not None:
            raise ConfigurationError("pass either replacement or tokens, not both")
        if replacement is not None:
            token_for = lambda kind: replacement  # noqa: E731
        elif tokens is not None:
            from aranorm.redact import REDACT_TOKENS

            token_for = lambda kind: tokens.get(kind, REDACT_TOKENS[kind])  # noqa: E731
        else:
            from aranorm.redact import REDACT_TOKENS

            token_for = REDACT_TOKENS.__getitem__
        wanted = tuple(dict.fromkeys(kinds)) if kinds else EXTRACT_KINDS
        for kind in wanted:
            if kind not in _VALID_KINDS:
                raise _unknown_kind_error(kind)
        allowed = frozenset(wanted)
        entities = tuple(e for e in self.entities if e.kind in allowed)
        return _redact_from_entities(self.text, entities, token_for)


def _unknown_kind_error(kind: str) -> ConfigurationError:
    valid = ", ".join(EXTRACT_KINDS)
    return ConfigurationError("unknown extraction kind: {!r} (valid kinds: {})".format(kind, valid))


def _detect(text: str, has_arabic: bool) -> Tuple[ExtractedEntity, ...]:
    """Run every extraction on the raw text; return disjoint entities."""
    entities: List[ExtractedEntity] = []
    claimed: List[Tuple[int, int]] = []  # spans owned by higher-priority kinds

    # Priority 1 — structural kinds own their pattern spans.
    for kind, pattern in (
        ("urls", URL_PATTERN),
        ("emails", EMAIL_PATTERN),
        ("html", HTML_PATTERN),
        ("mentions", MENTION_PATTERN),
        ("hashtags", HASHTAG_PATTERN),
    ):
        for match in pattern.finditer(text):
            start, end = match.start(), match.end()
            entities.append(ExtractedEntity(kind, match.group(0), start, end, _context(text, start, end)))
            claimed.append((start, end))

    # Priority 2 — emojis: emoji code points outside structural spans.
    for index, char in enumerate(text):
        if _IS_EMOJI(char) and not _is_covered(claimed, index, index + 1):
            entities.append(ExtractedEntity("emojis", char, index, index + 1, _context(text, index, index + 1)))
            claimed.append((index, index + 1))

    # Priority 3 — Arabizi: Latin tokens inside Arabic text, outside all
    # claimed spans (same definition as the diagnose surface).
    if has_arabic:
        for match in ARABIZI_WORD_PATTERN.finditer(text):
            start, end = match.start(), match.end()
            if _LATIN_LETTER_RE.search(match.group(0)) and not _is_covered(claimed, start, end):
                entities.append(ExtractedEntity("arabizi", match.group(0), start, end, _context(text, start, end)))
                claimed.append((start, end))

    # Priority 4 — numbers: digit runs (ASCII, Arabic-Indic or Persian)
    # outside every claimed span; Arabizi tokens keep their own digits
    # (7abibi is one Arabizi token, not a number plus a word).
    for pattern in (_ASCII_DIGIT_RE, _ARABIC_DIGIT_RE, _PERSIAN_DIGIT_RE):
        for match in pattern.finditer(text):
            start, end = match.start(), match.end()
            if not _is_covered(claimed, start, end):
                entities.append(ExtractedEntity("numbers", match.group(0), start, end, _context(text, start, end)))
                claimed.append((start, end))

    return tuple(sorted(entities, key=lambda e: (e.start, e.end, e.kind)))


def extract(text: str, *kinds: str) -> ExtractResult:
    """Extract structured entities from Arabic text in one call.

    Detection is pure and deterministic (no pipeline state); every
    pattern is the exact one the corresponding processor uses, so the
    extraction can never drift from what the engine removes. Entities
    are disjoint: every character is claimed by at most one kind, with
    the structural kinds (``urls`` ``emails`` ``html`` ``mentions``
    ``hashtags``) owning their pattern spans, ``emojis`` outside those
    spans, ``arabizi`` tokens (Latin inside Arabic text) next, and
    ``numbers`` (ASCII, Arabic-Indic and Persian digit runs) last —
    an Arabizi token such as ``7abibi`` is one Arabizi entity, not a
    number plus a word.

    Parameters
    ----------
    text:
        Input text. Must be ``str``; empty strings are valid and yield
        an empty result.
    *kinds:
        Optional kind names to filter to (any of ``EXTRACT_KINDS``).
        Omit them to extract all eight kinds. Unknown names raise
        :class:`~aranorm.exceptions.ConfigurationError`.

    Returns
    -------
    ExtractResult
        Disjoint entities sorted by offset, with ``filter`` /
        ``by_kind`` / ``to_dict`` / ``to_json`` accessors.

    Raises
    ------
    InvalidTextError
        If *text* is not a ``str``.
    ConfigurationError
        If any kind name in *kinds* is unknown.

    Example
    -------
    >>> from aranorm import extract
    >>> result = extract("راسلني على info@site.com أو زر https://site.com")
    >>> result.count
    2
    >>> result.kinds_found
    ('urls', 'emails')
    >>> result["emails"][0].value
    'info@site.com'
    >>> extract("السعر ٥٦ ريالاً")["numbers"][0].ascii_value
    '56'
    >>> extract("تواصل @admin يا 7abibi")["arabizi"][0].value
    '7abibi'
    >>> extract("نص عربي").is_empty
    True
    """
    validate_text(text)
    wanted = tuple(dict.fromkeys(kinds)) if kinds else EXTRACT_KINDS
    for kind in wanted:
        if kind not in _VALID_KINDS:
            raise _unknown_kind_error(kind)
    has_arabic = any(ch in ARABIC_LETTERS for ch in text)
    entities = _detect(text, has_arabic)
    if set(wanted) != set(EXTRACT_KINDS):
        allowed = frozenset(wanted)
        entities = tuple(e for e in entities if e.kind in allowed)
    return ExtractResult(text=text, entities=entities)
