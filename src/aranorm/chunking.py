"""The one-call chunking surface (since 1.45.0).

One function that answers "how do I feed this long Arabic text to an LLM or
a batch pipeline?" in a single call::

    from aranorm import chunk

    chunks = chunk(text, max_tokens=200, overlap_tokens=20)
    chunks[0].text          # the chunk content
    chunks[0].char_start    # start offset in the original text
    chunks[0].char_end      # end offset (exclusive) in the original text
    chunks[0].token_count   # approximate whitespace-token count
    chunks[0].is_last       # True for the final chunk

The surface reuses the exact engine the ``utils`` toolbox has always
exposed (:class:`~aranorm.utils.chunker.TextChunker`) — one implementation,
every entry point, no drift.

Chunking is **boundary-aware and fully deterministic**: no models, no
network, no randomness. It splits long Arabic documents into
LLM-context-window-sized pieces while

- respecting sentence boundaries when possible (punctuation ``.`` ``!``
  ``?`` ``؟`` ``…`` and blank lines are treated as sentence ends), and
- optionally carrying a sliding window of *overlap tokens* between
  consecutive chunks, the context continuity RAG pipelines need.

Every chunk carries exact ``char_start``/``char_end`` character offsets,
so ``text[char_start:char_end] == chunk.text`` holds for every chunk and
downstream tools can highlight or re-anchor each piece in the source
string. Because the split never adds, removes or reorders characters,
concatenating all chunk texts (ignoring overlap tails) reproduces the
input verbatim.

Validation contract: non-``str`` input raises
:class:`~aranorm.exceptions.InvalidTextError`. Empty or whitespace-only
text is valid: ``chunk("")`` returns ``[]`` — nothing to chunk is a valid
verdict, not an error. ``max_tokens`` below 1 and ``overlap_tokens``
outside ``0 <= overlap_tokens < max_tokens`` raise ``ValueError`` (the
engine's own contract, surfaced unchanged).

Typical cost: sub-millisecond for a screenful, linear in text length.

Examples
--------
>>> from aranorm import chunk
>>> parts = chunk("القطة تجلس على السجادة. الشمس تغرب ببطء.", max_tokens=4)
>>> len(parts)
2
>>> parts[0].text
'القطة تجلس على السجادة'
>>> parts[1].text
'الشمس تغرب ببطء'
>>> chunk("")
[]
"""

from __future__ import annotations

from typing import Any, Dict, List

from aranorm.exceptions import InvalidTextError
from aranorm.utils.chunker import TextChunk, TextChunker, chunk_text

__all__ = ["TextChunk", "TextChunker", "chunk", "chunk_text"]


def chunk(
    text: str,
    max_tokens: int = 512,
    overlap_tokens: int = 0,
    respect_sentences: bool = True,
) -> List[TextChunk]:
    """Split long Arabic text into LLM-ready chunks in one call — deterministic.

    Parameters
    ----------
    text:
        The input Arabic text (any length).
    max_tokens:
        Maximum whitespace-separated tokens per chunk. Default ``512``.
    overlap_tokens:
        Number of tokens repeated at the start of the next chunk
        (sliding-window context overlap). Default ``0`` (no overlap).
        Must satisfy ``0 <= overlap_tokens < max_tokens``.
    respect_sentences:
        When *True* (default), avoid splitting mid-sentence whenever a
        sentence fits inside one chunk; a single over-long sentence is
        hard-split at word boundaries.

    Returns
    -------
    List[TextChunk]
        One record per chunk with ``text``, ``index``,
        ``char_start``, ``char_end``, ``token_count`` and ``is_last``;
        every record carries ``to_dict()`` / ``to_json()`` matching the
        CLI JSON keys. The invariant
        ``text[c.char_start:c.char_end] == c.text`` holds for every chunk.

    Raises
    ------
    InvalidTextError
        If *text* is not a ``str``.
    ValueError
        If ``max_tokens < 1`` or ``overlap_tokens`` is outside
        ``[0, max_tokens)``.

    Example
    -------
    >>> from aranorm import chunk
    >>> parts = chunk("أحمد ذهب إلى السوق. اشترى خبزاً وطعاماً.", max_tokens=4)
    >>> parts[0].text, parts[1].text
    ('أحمد ذهب إلى السوق', 'اشترى خبزاً وطعاماً')
    >>> chunk("")
    []
    """
    if not isinstance(text, str):
        raise InvalidTextError("chunk() expects a str, got " + type(text).__name__)
    return TextChunker(
        max_tokens=max_tokens,
        overlap_tokens=overlap_tokens,
        respect_sentences=respect_sentences,
    ).chunk(text)


def _manifest() -> Dict[str, Any]:  # pragma: no cover - informational helper
    return {
        "function": "chunk",
        "defaults": {"max_tokens": 512, "overlap_tokens": 0, "respect_sentences": True},
        "offsets": True,
        "deterministic": True,
        "empty_input": "empty list",
    }
