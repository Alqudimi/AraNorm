"""The one-call redaction surface (since 1.29.0).

The privacy counterpart of :func:`~aranorm.extract`: one function that
*masks* the entities it finds instead of returning them. Detection is
delegated to :func:`~aranorm.extract` — the exact patterns the
processors use — so what gets redacted can never drift from what the
engine detects::

    from aranorm import redact

    result = redact("راسلني على info@site.com أو زر https://site.com")
    result.redacted      # 'راسلني على [EMAIL] أو زر [URL]'
    result.count         # 2
    result.tokens[0].original   # 'info@site.com'
    result.tokens[0].token      # '[EMAIL]'

By default every entity is replaced with an AI-friendly kind token
(``REDACT_TOKENS``): ``[URL]`` ``[EMAIL]`` ``[HTML]`` ``[MENTION]``
``[HASHTAG]`` ``[EMOJI]`` ``[ARABIZI]`` ``[NUMBER]``. Keeping a stable
token per kind (rather than blanking the span) preserves the semantic
signal for downstream LLMs and analytics — a redacted support ticket
still reads as a sentence, and models can still count "one email, one
URL" without ever seeing the raw values.

Two override knobs:

* ``replacement="▇"`` — replace *every* entity with one uniform string
  (full masking; no kind information leaks into the output);
* ``tokens={"emails": "[بريد]", "urls": "[رابط]"}`` — per-kind token
  overrides; kinds not in the mapping fall back to ``REDACT_TOKENS``.

Passing both raises :class:`~aranorm.exceptions.ConfigurationError`.
Kinds can be filtered exactly like :func:`~aranorm.extract`::

    redact(text, "emails", "mentions")    # only those kinds are masked
    redact(text, replacement="[حُجب]")    # uniform token

Unknown kind names (as ``*kinds`` or as keys of ``tokens``) raise
:class:`~aranorm.exceptions.ConfigurationError`; non-``str`` input
raises :class:`~aranorm.exceptions.InvalidTextError`; a non-``str``
``replacement`` or token value raises
:class:`~aranorm.exceptions.ConfigurationError`. Empty text is valid
and yields an empty result. Because entities from
:func:`~aranorm.extract` are disjoint and sorted, splicing is a single
deterministic left-to-right pass — offsets in :class:`RedactedToken`
always satisfy ``text[start:end] == original``.

:func:`redact` never mutates or validates the *content* of what it
masks beyond detection: it is a pure, deterministic string transform
(typically sub-millisecond), safe to run on logs, chat exports and
training corpora before they reach an LLM.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Dict, Iterator, List, Mapping, Optional, Tuple

from aranorm.exceptions import ConfigurationError
from aranorm.extract import EXTRACT_KINDS, ExtractedEntity, _unknown_kind_error, extract
from aranorm.utils.validators import validate_text

__all__ = ["REDACT_TOKENS", "RedactedToken", "RedactResult", "redact"]

# Stable default token per kind (deterministic output; AI-friendly labels).
REDACT_TOKENS: Dict[str, str] = {
    "urls": "[URL]",
    "emails": "[EMAIL]",
    "html": "[HTML]",
    "mentions": "[MENTION]",
    "hashtags": "[HASHTAG]",
    "emojis": "[EMOJI]",
    "arabizi": "[ARABIZI]",
    "numbers": "[NUMBER]",
}

_VALID_KINDS = frozenset(EXTRACT_KINDS)


@dataclass(frozen=True)
class RedactedToken:
    """One replacement applied during redaction.

    Attributes
    ----------
    kind:
        Stable identifier — one of ``EXTRACT_KINDS``.
    original:
        The exact text that was masked (``text[start:end]`` of the
        *source* text, so redaction is fully reversible from the
        token list if the caller keeps it).
    token:
        The replacement string that now occupies the span in
        :attr:`RedactResult.redacted`.
    start:
        Offset of the first masked character in the original text.
    end:
        Offset one past the last masked character.
    """

    kind: str
    original: str
    token: str
    start: int
    end: int

    def to_dict(self) -> Dict[str, Any]:
        """Return a plain JSON-serialisable dictionary."""
        return {
            "kind": self.kind,
            "original": self.original,
            "token": self.token,
            "start": self.start,
            "end": self.end,
        }


@dataclass(frozen=True)
class RedactResult:
    """Outcome of one :func:`redact` call.

    Attributes
    ----------
    text:
        The source text, unchanged.
    redacted:
        The masked text — every entity span replaced by its token,
        everything else byte-identical to the source.
    tokens:
        Every applied replacement, in document order (same order as
        the underlying :class:`~aranorm.extract.ExtractedEntity` list).
    """

    text: str
    redacted: str
    tokens: Tuple[RedactedToken, ...]

    @property
    def count(self) -> int:
        """Total number of applied replacements."""
        return len(self.tokens)

    @property
    def is_empty(self) -> bool:
        """``True`` when nothing was redacted (``redacted == text``)."""
        return not self.tokens

    @property
    def kinds_redacted(self) -> Tuple[str, ...]:
        """Kinds actually redacted, in stable ``EXTRACT_KINDS`` order."""
        present = {t.kind for t in self.tokens}
        return tuple(kind for kind in EXTRACT_KINDS if kind in present)

    @property
    def original_chars(self) -> int:
        """Total number of source characters covered by tokens."""
        return sum(t.end - t.start for t in self.tokens)

    def filter(self, kind: str) -> Tuple[RedactedToken, ...]:
        """Return the tokens of one *kind*, in document order.

        Raises
        ------
        ConfigurationError
            If *kind* is not one of ``EXTRACT_KINDS``.
        """
        if kind not in _VALID_KINDS:
            raise _unknown_kind_error(kind)
        return tuple(t for t in self.tokens if t.kind == kind)

    def by_kind(self) -> Dict[str, Tuple[RedactedToken, ...]]:
        """Group tokens by kind (keys in stable ``EXTRACT_KINDS`` order)."""
        return {kind: self.filter(kind) for kind in self.kinds_redacted}

    def __iter__(self) -> Iterator[RedactedToken]:
        """Iterate over every applied token in document order."""
        return iter(self.tokens)

    def __len__(self) -> int:
        """Number of applied tokens (same as :attr:`count`)."""
        return len(self.tokens)

    def __getitem__(self, key: Any) -> Any:
        """Two access modes: ``result[0]`` indexes tokens, ``result["emails"]`` filters by kind.

        An ``int`` (or ``bool``, following list semantics) indexes into
        :attr:`tokens`; a ``str`` filters by kind exactly like
        :meth:`filter` (including its ``ConfigurationError`` for
        unknown kinds).  Anything else raises ``TypeError``.
        """
        if isinstance(key, str):
            return self.filter(key)
        if isinstance(key, int):
            return self.tokens[key]
        raise TypeError(
            "RedactResult indices must be int (token position) or str (kind name), got {}".format(type(key).__name__)
        )

    def __contains__(self, kind: object) -> bool:
        """``"emails" in result`` — was at least one entity of that kind redacted?"""
        return isinstance(kind, str) and any(t.kind == kind for t in self.tokens)

    def to_dict(self) -> Dict[str, Any]:
        """Return a plain JSON-serialisable dictionary."""
        return {
            "text": self.text,
            "redacted": self.redacted,
            "count": self.count,
            "kinds_redacted": list(self.kinds_redacted),
            "tokens": [t.to_dict() for t in self.tokens],
        }

    def to_json(self, *, indent: int = 2) -> str:
        """Serialise to a JSON string (``ensure_ascii=False``)."""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)


def _validate_replacement(replacement: Optional[str]) -> None:
    """Validate the uniform ``replacement`` argument (``None`` or ``str``)."""
    if replacement is not None and not isinstance(replacement, str):
        raise ConfigurationError("replacement must be a str or None, got {}".format(type(replacement).__name__))


def _validate_tokens(tokens: Optional[Mapping[str, str]]) -> None:
    """Validate the per-kind ``tokens`` mapping (``None``, or str→str with known kinds)."""
    if tokens is None:
        return
    if not isinstance(tokens, Mapping):
        raise ConfigurationError("tokens must be a mapping of kind name to str, got {}".format(type(tokens).__name__))
    for kind, value in tokens.items():
        if kind not in _VALID_KINDS:
            raise _unknown_kind_error(kind)
        if not isinstance(value, str):
            raise ConfigurationError("token for kind {!r} must be a str, got {}".format(kind, type(value).__name__))


def _redact_from_entities(text: str, entities: Tuple[ExtractedEntity, ...], token_for: Any) -> RedactResult:
    """Splice token strings over disjoint, sorted entity spans (single pass)."""
    tokens: List[RedactedToken] = []
    parts: List[str] = []
    cursor = 0
    for entity in entities:
        token = token_for(entity.kind)
        tokens.append(
            RedactedToken(kind=entity.kind, original=entity.value, token=token, start=entity.start, end=entity.end)
        )
        parts.append(text[cursor : entity.start])
        parts.append(token)
        cursor = entity.end
    parts.append(text[cursor:])
    return RedactResult(text=text, redacted="".join(parts), tokens=tuple(tokens))


def redact(
    text: str,
    *kinds: str,
    replacement: Optional[str] = None,
    tokens: Optional[Mapping[str, str]] = None,
) -> RedactResult:
    """Mask the entities :func:`~aranorm.extract` finds, in one call.

    Detection is delegated to :func:`~aranorm.extract` — the exact
    patterns the processors use — so redaction can never drift from
    what the engine detects. By default each entity is replaced with
    its AI-friendly kind token from ``REDACT_TOKENS`` (``[URL]``,
    ``[EMAIL]``, ``[HTML]``, ``[MENTION]``, ``[HASHTAG]``, ``[EMOJI]``,
    ``[ARABIZI]``, ``[NUMBER]``), preserving semantic signal for
    downstream models without exposing raw values.

    Parameters
    ----------
    text:
        Input text. Must be ``str``; empty strings are valid and yield
        an empty result.
    *kinds:
        Optional kind names to redact (any of ``EXTRACT_KINDS``).
        Omit them to redact all eight kinds. Unknown names raise
        :class:`~aranorm.exceptions.ConfigurationError`.
    replacement:
        Optional uniform replacement string for *every* entity (full
        masking — no kind information in the output). Mutually
        exclusive with *tokens*.
    tokens:
        Optional per-kind token overrides, e.g.
        ``{"emails": "[بريد]", "urls": "[رابط]"}``. Kinds not in the
        mapping fall back to ``REDACT_TOKENS``. Unknown kind keys,
        non-``str`` values, or combining with *replacement* raise
        :class:`~aranorm.exceptions.ConfigurationError`.

    Returns
    -------
    RedactResult
        ``text`` (unchanged), ``redacted`` (masked text), ``tokens``
        (applied replacements in document order) plus ``count``,
        ``is_empty``, ``kinds_redacted``, ``original_chars``,
        ``filter`` / ``by_kind`` / ``to_dict`` / ``to_json`` accessors.

    Raises
    ------
    InvalidTextError
        If *text* is not a ``str``.
    ConfigurationError
        If any kind name is unknown, if *replacement* / token values
        are not ``str``, or if both *replacement* and *tokens* are given.

    Example
    -------
    >>> from aranorm import redact
    >>> result = redact("راسلني على info@site.com أو زر https://site.com")
    >>> result.redacted
    'راسلني على [EMAIL] أو زر [URL]'
    >>> result.kinds_redacted
    ('urls', 'emails')
    >>> result["emails"][0].original
    'info@site.com'
    >>> redact("رقمي ٠٥٥ أو 7abibi", "numbers").redacted
    'رقمي [NUMBER] أو 7abibi'
    >>> redact("تواصل @admin", replacement="█").redacted
    'تواصل █'
    >>> redact("نص عربي صافٍ").is_empty
    True
    """
    validate_text(text)
    _validate_replacement(replacement)
    _validate_tokens(tokens)
    if replacement is not None and tokens is not None:
        raise ConfigurationError("pass either replacement or tokens, not both")
    if replacement is not None:
        token_for = lambda kind: replacement  # noqa: E731
    elif tokens is not None:
        token_for = lambda kind: tokens.get(kind, REDACT_TOKENS[kind])  # noqa: E731
    else:
        token_for = REDACT_TOKENS.__getitem__
    detected = extract(text, *kinds)
    return _redact_from_entities(detected.text, detected.entities, token_for)
