"""The one-call tokenization & segmentation surface (since 1.30.0).

Two functions that turn raw Arabic (or mixed) text into structured,
offset-addressable units — the most fundamental building block every
NLP pipeline asks for first::

    from aranorm import tokenize, sentences

    result = tokenize("مرحباً بكم! تفضلوا بزيارة https://site.com #تقنية 🎉")
    result.count              # number of tokens
    result.words              # ('مرحباً', 'بكم', 'تفضلوا', 'بزيارة', 'تقنية')
    result["hashtags"][0].value
    result[0].kind            # 'words'
    result[0].start, result[0].end

    sents = sentences("أهلاً بكم. كيف حالكم؟", with_tokens=True)
    sents[0].text             # 'أهلاً بكم.'
    sents[0].start, sents[0].end
    sents[0].tokens[0].text   # 'أهلاً'  (offsets into the ORIGINAL text)

Ten token kinds make up the stable :data:`TOKEN_KINDS` order: the eight
extraction kinds (:data:`~aranorm.EXTRACT_KINDS` — ``urls``, ``emails``,
``html``, ``mentions``, ``hashtags``, ``emojis``, ``arabizi``,
``numbers``) plus ``words`` and ``punct``. Tokenization reuses the exact
detection machinery of :func:`~aranorm.extract` and then fills every
remaining non-whitespace gap, so the output is **disjoint and total**:
every character is claimed by at most one token, tokens are sorted by
offset, and nothing that is not whitespace is lost. An Arabizi token
such as ``7abibi`` inside Arabic text is one ``arabizi`` token (not a
number plus a word), exactly as in :func:`~aranorm.extract` and
:func:`~aranorm.diagnose`.

Gap classification is deliberately simple and deterministic: a run of
letter / mark / digit characters becomes a ``words`` token, any other
non-whitespace run becomes a ``punct`` token (adjacent punctuation
merges into one token). The sentence splitter uses the very same
boundary rules as the CLI ``tokenize --sentences`` command (imported
from :mod:`aranorm.utils.tokenizer`), so the two surfaces can never
drift apart.

Every token carries ``start`` / ``end`` offsets that always index the
**original** text (``text[start:end] == token.text``), plus ``kind``,
``index`` (position in the token stream) and ``normalized`` (lower-cased
for ``words`` and ``arabizi`` — case folding only affects Latin script
— otherwise the unchanged surface).

Filter by kind by passing kind names positionally::

    tokenize(text, "words", "hashtags")   # only words and hashtags
    tokenize(text, "numbers")             # only numbers

Unknown kind names raise :class:`~aranorm.exceptions.ConfigurationError`
(listing the valid kinds); non-``str`` input raises
:class:`~aranorm.exceptions.InvalidTextError`. Empty text is valid and
yields an empty result. Sentence spans exclude leading/trailing
whitespace but keep everything inside, including the closing
punctuation. Typical cost: sub-millisecond, pure scanning — no pipeline
construction, fully deterministic.
"""

from __future__ import annotations

import json
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Dict, Iterator, List, Tuple

from aranorm.exceptions import ConfigurationError
from aranorm.extract import EXTRACT_KINDS, ExtractedEntity
from aranorm.extract import extract as _extract
from aranorm.utils.tokenizer import _SENTENCE_ENDS
from aranorm.utils.validators import validate_text

__all__ = [
    "TOKEN_KINDS",
    "TextToken",
    "SentenceSpan",
    "TokenizationResult",
    "SentenceResult",
    "tokenize",
    "sentences",
]

# Stable presentation order of the ten token kinds (deterministic output).
# The first eight are exactly the extraction kinds; ``words`` and ``punct``
# cover every remaining non-whitespace character.
TOKEN_KINDS: Tuple[str, ...] = EXTRACT_KINDS + ("words", "punct")

_VALID_KINDS = frozenset(TOKEN_KINDS)

_WORD_CHARS = ("L", "M", "N")  # letter / combining mark / digit categories


def _is_word_char(ch: str) -> bool:
    """True for letters, combining marks and digits (Unicode categories L/M/N)."""
    return unicodedata.category(ch)[0] in _WORD_CHARS


def _normalized(kind: str, text: str) -> str:
    """Case-fold Latin-script surface; leave Arabic and structured values as-is."""
    if kind in ("words", "arabizi"):
        return text.lower()
    return text


@dataclass(frozen=True)
class TextToken:
    """One token of the token stream.

    Attributes
    ----------
    text:
        Surface form (the exact slice ``original[start:end]``).
    kind:
        Stable identifier — one of :data:`TOKEN_KINDS`.
    start:
        Offset of the first character in the original text.
    end:
        Offset one past the last character.
    index:
        Zero-based position in the token stream.
    normalized:
        Lower-cased surface for ``words`` / ``arabizi`` tokens, otherwise
        the unchanged surface.
    """

    text: str
    kind: str
    start: int
    end: int
    index: int
    normalized: str

    def to_dict(self) -> Dict[str, Any]:
        """Return a plain JSON-serialisable dictionary."""
        return {
            "text": self.text,
            "kind": self.kind,
            "start": self.start,
            "end": self.end,
            "index": self.index,
            "normalized": self.normalized,
        }


@dataclass(frozen=True)
class TokenizationResult:
    """The complete token stream of one text.

    Attributes
    ----------
    text:
        The source text, unchanged.
    tokens:
        Every token, sorted by ``start`` — a deterministic, disjoint,
        total (non-whitespace-complete) stream.
    """

    text: str
    tokens: Tuple[TextToken, ...]

    @property
    def count(self) -> int:
        """Total number of tokens."""
        return len(self.tokens)

    @property
    def is_empty(self) -> bool:
        """``True`` when no token was found."""
        return not self.tokens

    @property
    def kinds_found(self) -> Tuple[str, ...]:
        """Kinds that actually occurred, in stable :data:`TOKEN_KINDS` order."""
        present = {t.kind for t in self.tokens}
        return tuple(kind for kind in TOKEN_KINDS if kind in present)

    @property
    def words(self) -> Tuple[str, ...]:
        """Surface texts of the ``words`` tokens, in document order."""
        return tuple(t.text for t in self.tokens if t.kind == "words")

    @property
    def plain(self) -> Tuple[str, ...]:
        """Surface texts of *all* tokens, in document order."""
        return tuple(t.text for t in self.tokens)

    def filter(self, kind: str) -> Tuple[TextToken, ...]:
        """Return the tokens of one *kind*, in document order.

        Raises
        ------
        ConfigurationError
            If *kind* is not one of :data:`TOKEN_KINDS`.
        """
        if kind not in _VALID_KINDS:
            raise _unknown_token_kind_error(kind)
        return tuple(t for t in self.tokens if t.kind == kind)

    def by_kind(self) -> Dict[str, Tuple[TextToken, ...]]:
        """Group tokens by kind (keys in stable :data:`TOKEN_KINDS` order)."""
        return {kind: self.filter(kind) for kind in self.kinds_found}

    def __iter__(self) -> Iterator[TextToken]:
        """Iterate over every token in document order."""
        return iter(self.tokens)

    def __len__(self) -> int:
        """Number of tokens (same as :attr:`count`)."""
        return len(self.tokens)

    def __getitem__(self, key: Any) -> Any:
        """Two access modes: ``result[0]`` indexes tokens, ``result["hashtags"]`` filters by kind.

        An ``int`` (or ``bool``, following list semantics) indexes into
        :attr:`tokens`; a ``str`` filters by kind exactly like
        :meth:`filter` (including its ``ConfigurationError`` for unknown
        kinds).  Anything else raises ``TypeError``.
        """
        if isinstance(key, str):
            return self.filter(key)
        if isinstance(key, int):
            return self.tokens[key]
        raise TypeError(
            "TokenizationResult indices must be int (token position) or str (kind name), got {}".format(
                type(key).__name__
            )
        )

    def __contains__(self, kind: object) -> bool:
        """``"hashtags" in result`` — is there at least one token of that kind?"""
        return isinstance(kind, str) and any(t.kind == kind for t in self.tokens)

    def to_dict(self) -> Dict[str, Any]:
        """Return a plain JSON-serialisable dictionary."""
        return {
            "text": self.text,
            "count": self.count,
            "kinds_found": list(self.kinds_found),
            "tokens": [t.to_dict() for t in self.tokens],
        }

    def to_json(self, *, indent: int = 2) -> str:
        """Serialise to a JSON string (``ensure_ascii=False``)."""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)


@dataclass(frozen=True)
class SentenceSpan:
    """One sentence with offsets into the original text.

    Attributes
    ----------
    text:
        Sentence surface (leading/trailing whitespace excluded, closing
        punctuation included).
    start:
        Offset of the first character in the original text.
    end:
        Offset one past the last character (``text[start:end]`` equals
        :attr:`text`).
    index:
        Zero-based sentence index.
    tokens:
        :class:`TextToken` objects fully contained in this span (only
        populated when :func:`sentences` is called with
        ``with_tokens=True``; offsets stay absolute in the original
        text).
    """

    text: str
    start: int
    end: int
    index: int
    tokens: Tuple[TextToken, ...] = field(default=())

    @property
    def token_count(self) -> int:
        """Number of tokens attached to this sentence."""
        return len(self.tokens)

    def to_dict(self) -> Dict[str, Any]:
        """Return a plain JSON-serialisable dictionary."""
        return {
            "text": self.text,
            "start": self.start,
            "end": self.end,
            "index": self.index,
            "token_count": self.token_count,
            "tokens": [t.to_dict() for t in self.tokens],
        }


@dataclass(frozen=True)
class SentenceResult:
    """All sentences detected in one text.

    Attributes
    ----------
    text:
        The source text, unchanged.
    sentences:
        Sentence spans, in document order.
    """

    text: str
    sentences: Tuple[SentenceSpan, ...]

    @property
    def count(self) -> int:
        """Total number of sentences."""
        return len(self.sentences)

    @property
    def is_empty(self) -> bool:
        """``True`` when no sentence was found."""
        return not self.sentences

    @property
    def plain(self) -> Tuple[str, ...]:
        """Sentence texts, in document order."""
        return tuple(s.text for s in self.sentences)

    def __iter__(self) -> Iterator[SentenceSpan]:
        """Iterate over every sentence in document order."""
        return iter(self.sentences)

    def __len__(self) -> int:
        """Number of sentences (same as :attr:`count`)."""
        return len(self.sentences)

    def __getitem__(self, key: int) -> SentenceSpan:
        """Index into :attr:`sentences` (integers only)."""
        if isinstance(key, str):
            raise TypeError("SentenceResult is not indexed by kind; use int indexing or .plain")
        return self.sentences[key]

    def to_dict(self) -> Dict[str, Any]:
        """Return a plain JSON-serialisable dictionary."""
        return {
            "text": self.text,
            "count": self.count,
            "sentences": [s.to_dict() for s in self.sentences],
        }

    def to_json(self, *, indent: int = 2) -> str:
        """Serialise to a JSON string (``ensure_ascii=False``)."""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)


def _unknown_token_kind_error(kind: str) -> ConfigurationError:
    """Configuration error listing the valid token kinds."""
    valid = ", ".join(TOKEN_KINDS)
    return ConfigurationError("unknown tokenization kind: {!r} (valid kinds: {})".format(kind, valid))


def _entities_to_tokens(entities: Tuple[ExtractedEntity, ...]) -> List[TextToken]:
    """Convert extraction entities into unindexed TextToken records."""
    return [
        TextToken(
            text=e.value,
            kind=e.kind,
            start=e.start,
            end=e.end,
            index=0,
            normalized=_normalized(e.kind, e.value),
        )
        for e in entities
    ]


def _fill_gaps(text: str, entities: Tuple[ExtractedEntity, ...]) -> List[TextToken]:
    """Classify every non-whitespace character the extraction did not claim.

    Between disjoint, sorted entities the leftover regions are scanned
    into maximal runs: letter/mark/digit runs become ``words`` tokens,
    any other non-whitespace run becomes one ``punct`` token.
    """
    out: List[TextToken] = []
    cursor = 0
    for e in entities:
        if cursor < e.start:
            out.extend(_runs(text, cursor, e.start))
        cursor = max(cursor, e.end)
    if cursor < len(text):
        out.extend(_runs(text, cursor, len(text)))
    return out


def _runs(text: str, lo: int, hi: int) -> List[TextToken]:
    """Split ``text[lo:hi]`` into word / punct runs (whitespace skipped)."""
    out: List[TextToken] = []
    j = lo
    while j < hi:
        ch = text[j]
        if ch.isspace():
            j += 1
            continue
        is_word = _is_word_char(ch)
        k = j + 1
        while k < hi and not text[k].isspace() and _is_word_char(text[k]) == is_word:
            k += 1
        kind = "words" if is_word else "punct"
        surface = text[j:k]
        out.append(TextToken(text=surface, kind=kind, start=j, end=k, index=0, normalized=_normalized(kind, surface)))
        j = k
    return out


def _full_tokenize(text: str) -> Tuple[TextToken, ...]:
    """Run extraction + gap filling; return the sorted, indexed token stream."""
    entities = _extract(text).entities
    tokens = _entities_to_tokens(entities) + _fill_gaps(text, entities)
    tokens.sort(key=lambda t: (t.start, t.end, t.kind))
    return tuple(
        TextToken(text=t.text, kind=t.kind, start=t.start, end=t.end, index=i, normalized=t.normalized)
        for i, t in enumerate(tokens)
    )


def tokenize(text: str, *kinds: str) -> TokenizationResult:
    """Tokenize Arabic (or mixed) text in one call — ten kinds, disjoint, offset-addressable.

    Detection reuses :func:`~aranorm.extract` for the eight entity kinds
    (``urls``, ``emails``, ``html``, ``mentions``, ``hashtags``,
    ``emojis``, ``arabizi``, ``numbers``) and fills every remaining
    non-whitespace gap with ``words`` (letter/mark/digit runs) and
    ``punct`` (adjacent punctuation merged) tokens, so the stream is
    deterministic and total: every character is claimed by at most one
    token and nothing non-whitespace is lost. Offsets always index the
    original text (``text[start:end] == token.text``).

    Parameters
    ----------
    text:
        Input text. Must be ``str``; empty strings are valid and yield
        an empty result.
    *kinds:
        Optional kind names to filter to (any of :data:`TOKEN_KINDS`).
        Omit them to keep all ten kinds. Unknown names raise
        :class:`~aranorm.exceptions.ConfigurationError`.

    Returns
    -------
    TokenizationResult
        Tokens sorted by offset, with ``words`` / ``plain`` / ``filter``
        / ``by_kind`` / ``to_dict`` / ``to_json`` accessors.

    Raises
    ------
    InvalidTextError
        If *text* is not a ``str``.
    ConfigurationError
        If any kind name in *kinds* is unknown.

    Example
    -------
    >>> from aranorm import tokenize
    >>> result = tokenize("السلام عليكم!")
    >>> result.count
    3
    >>> result.words
    ('السلام', 'عليكم')
    >>> result["punct"][0].text
    '!'
    >>> tokenize("تواصل #تقنية")["hashtags"][0].text
    '#تقنية'
    >>> tokenize("اتصل على ٩٦٥٠٠")["numbers"][0].text
    '٩٦٥٠٠'
    >>> tokenize("مرحبا").plain
    ('مرحبا',)
    """
    validate_text(text)
    wanted = tuple(dict.fromkeys(kinds)) if kinds else TOKEN_KINDS
    for kind in wanted:
        if kind not in _VALID_KINDS:
            raise _unknown_token_kind_error(kind)
    tokens = _full_tokenize(text)
    if set(wanted) != set(TOKEN_KINDS):
        allowed = frozenset(wanted)
        kept = [t for t in tokens if t.kind in allowed]
        tokens = tuple(
            TextToken(text=t.text, kind=t.kind, start=t.start, end=t.end, index=i, normalized=t.normalized)
            for i, t in enumerate(kept)
        )
    return TokenizationResult(text=text, tokens=tokens)


def sentences(text: str, *, with_tokens: bool = False) -> SentenceResult:
    """Split text into offset-addressable sentences in one call.

    Boundary rules are imported from :mod:`aranorm.utils.tokenizer` —
    the exact regex the CLI ``tokenize --sentences`` command uses — so
    both surfaces always agree: sentence-final punctuation (``.``,
    ``!``, ``?``, ``؟``, ``…`` runs), ``،`` / ``؛`` / ``:`` followed by
    significant whitespace, and paragraph breaks.

    Parameters
    ----------
    text:
        Input text. Must be ``str``; empty strings are valid and yield
        an empty result.
    with_tokens:
        When *True*, attach :class:`TextToken` objects fully contained
        in each sentence span. Token offsets remain absolute in the
        original text (one coordinate system everywhere).

    Returns
    -------
    SentenceResult
        Spans with ``text`` / ``start`` / ``end`` / ``index`` (and
        ``tokens`` when requested), plus ``plain`` / ``to_dict`` /
        ``to_json`` accessors.

    Raises
    ------
    InvalidTextError
        If *text* is not a ``str``.

    Example
    -------
    >>> from aranorm import sentences
    >>> result = sentences("أهلاً بكم. كيف حالكم؟")
    >>> result.count
    2
    >>> result.plain
    ('أهلاً بكم.', 'كيف حالكم؟')
    >>> result[0].text == "أهلاً بكم."
    True
    """
    validate_text(text)
    all_tokens = _full_tokenize(text) if with_tokens else ()
    spans: List[SentenceSpan] = []

    def _push(lo: int, hi: int) -> None:
        seg = text[lo:hi]
        stripped = seg.strip()
        if not stripped:
            return
        start = lo + (len(seg) - len(seg.lstrip()))
        end = hi - (len(seg) - len(seg.rstrip()))
        sent_tokens = tuple(t for t in all_tokens if t.start >= start and t.end <= end) if with_tokens else ()
        spans.append(SentenceSpan(text=stripped, start=start, end=end, index=len(spans), tokens=sent_tokens))

    cursor = 0
    for match in _SENTENCE_ENDS.finditer(text):
        _push(cursor, match.end())
        cursor = match.end()
    if cursor < len(text):
        _push(cursor, len(text))
    return SentenceResult(text=text, sentences=tuple(spans))
