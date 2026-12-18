"""Text chunking utilities for processing long Arabic documents.

Splits large texts into manageable chunks while respecting sentence and
word boundaries, making them suitable for LLM context windows, batch NLP
pipelines, and streaming processing.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any, Dict, Generator, List, Tuple

_SENTENCE_ENDS = re.compile(r"[.!?؟…]+|\n{2,}", re.UNICODE)
_TOKEN_RE = re.compile(r"\S+")


@dataclass
class TextChunk:
    """One chunk of a larger text.

    Attributes
    ----------
    text:
        The chunk content — the verbatim slice
        ``source_text[char_start:char_end]`` (exact since 1.45.0;
        the old engine rebuilt it by joining tokens with single spaces,
        which corrupted the slice whenever the source span contained
        newlines or repeated whitespace).
    index:
        Zero-based position in the chunk sequence.
    char_start:
        Start character offset in the original text.
    char_end:
        End character offset (exclusive) in the original text.
    token_count:
        Approximate whitespace-token count for this chunk.
    is_last:
        ``True`` for the final chunk.
    """

    text: str
    index: int
    char_start: int
    char_end: int
    token_count: int
    is_last: bool = False

    def to_dict(self) -> Dict[str, Any]:
        """Return the chunk as a plain dict — keys match the ``chunk`` CLI JSON."""
        return {
            "text": self.text,
            "index": self.index,
            "char_start": self.char_start,
            "char_end": self.char_end,
            "token_count": self.token_count,
            "is_last": self.is_last,
        }

    def to_json(self) -> str:
        """Return the chunk as a JSON string (``ensure_ascii=False``)."""
        return json.dumps(self.to_dict(), ensure_ascii=False)


class TextChunker:
    """Split long Arabic texts into overlapping or non-overlapping chunks.

    Parameters
    ----------
    max_tokens:
        Maximum whitespace-separated tokens per chunk.
    overlap_tokens:
        Number of tokens to repeat at the start of the next chunk
        (sliding-window / context overlap). Default is 0 (no overlap).
    respect_sentences:
        When *True* (default), avoid splitting mid-sentence when possible.

    Example
    -------
    >>> chunker = TextChunker(max_tokens=100, overlap_tokens=10)
    >>> chunks = chunker.chunk("نص طويل جداً …")
    >>> for chunk in chunks:
    ...     print(chunk.index, chunk.token_count)
    """

    def __init__(
        self,
        max_tokens: int = 512,
        overlap_tokens: int = 0,
        respect_sentences: bool = True,
    ) -> None:
        if max_tokens < 1:
            raise ValueError("max_tokens must be >= 1")
        if overlap_tokens < 0 or overlap_tokens >= max_tokens:
            raise ValueError("overlap_tokens must be >= 0 and < max_tokens")
        self.max_tokens = max_tokens
        self.overlap_tokens = overlap_tokens
        self.respect_sentences = respect_sentences

    # ── Public API ────────────────────────────────────────────────────────

    def chunk(self, text: str) -> List[TextChunk]:
        """Return a list of :class:`TextChunk` objects for *text*.

        The final chunk always has :attr:`TextChunk.is_last` set to ``True``.
        """
        chunks = list(self._iter_chunks(text))
        if chunks:
            # Ensure the last chunk always carries the is_last flag regardless
            # of which branch (sentence-split vs. hard-split) produced it.
            last = chunks[-1]
            if not last.is_last:
                chunks[-1] = TextChunk(
                    text=last.text,
                    index=last.index,
                    char_start=last.char_start,
                    char_end=last.char_end,
                    token_count=last.token_count,
                    is_last=True,
                )
        return chunks

    def chunk_iter(self, text: str) -> Generator[TextChunk, None, None]:
        """Yield :class:`TextChunk` objects one at a time (memory-efficient)."""
        yield from self._iter_chunks(text)

    def chunk_texts(self, texts: List[str]) -> List[List[TextChunk]]:
        """Chunk each text independently.

        Parameters
        ----------
        texts:
            List of document strings.
        """
        return [self.chunk(t) for t in texts]

    # ── Private ────────────────────────────────────────────────────────────

    def _iter_chunks(self, text: str) -> Generator[TextChunk, None, None]:
        if not text or not text.strip():
            return

        # Every token is an exact (token, char_start, char_end) span into
        # *text*; a chunk is the verbatim source slice between the first
        # token's start and the last token's end, so the invariant
        # text[char_start:char_end] == chunk.text holds for every chunk.
        units = self._token_units(text)

        current: List[Tuple[str, int, int]] = []
        chunk_idx = 0
        retry_after_yield = False
        i = 0
        while i < len(units):
            unit_tokens = units[i]

            if len(current) + len(unit_tokens) > self.max_tokens:
                if current:
                    # When the overlap tail carried from the just-yielded chunk
                    # plus this unit still cannot fit into one chunk, drop the
                    # overlap context and hard-split the unit. Without this,
                    # the same unit would be retried forever
                    # (yield -> keep tail -> retry -> yield -> ...).
                    if (
                        retry_after_yield
                        and self.overlap_tokens > 0
                        and self.overlap_tokens + len(unit_tokens) > self.max_tokens
                    ):
                        current = []
                        continue
                    yield self._make_chunk(text, current, chunk_idx)
                    chunk_idx += 1
                    # Overlap: keep tail tokens for next chunk
                    if self.overlap_tokens > 0:
                        current = current[-self.overlap_tokens :]
                        retry_after_yield = True
                    else:
                        current = []
                        retry_after_yield = False
                    # Don't advance i — retry the same unit with overlap context
                    continue
                else:
                    # Single unit longer than max_tokens: hard-split
                    while unit_tokens:
                        batch = unit_tokens[: self.max_tokens]
                        unit_tokens = unit_tokens[self.max_tokens :]
                        yield self._make_chunk(text, batch, chunk_idx)
                        chunk_idx += 1
                    retry_after_yield = False
                    i += 1
                    continue

            current.extend(unit_tokens)
            retry_after_yield = False
            i += 1

        if current:
            yield self._make_chunk(text, current, chunk_idx, is_last=True)

    @staticmethod
    def _make_chunk(
        text: str,
        tokens: List[Tuple[str, int, int]],
        index: int,
        is_last: bool = False,
    ) -> TextChunk:
        """Build one chunk as the verbatim source span of *tokens*."""
        start = tokens[0][1]
        end = tokens[-1][2]
        return TextChunk(
            text=text[start:end],
            index=index,
            char_start=start,
            char_end=end,
            token_count=len(tokens),
            is_last=is_last,
        )

    def _token_units(self, text: str) -> List[List[Tuple[str, int, int]]]:
        """Group whitespace tokens into units (sentences when enabled).

        In sentence mode each unit is one sentence's tokens; a single
        sentence longer than ``max_tokens`` is hard-split at word
        boundaries by :meth:`_iter_chunks`. In word mode every token is
        its own unit (matching the historic ``text.split()`` grouping).
        """
        units: List[List[Tuple[str, int, int]]] = []
        if self.respect_sentences:
            pos = 0
            for m in _SENTENCE_ENDS.finditer(text):
                units.append(self._spans_in_range(text, pos, m.start()))
                pos = m.end()
            units.append(self._spans_in_range(text, pos, len(text)))
        else:
            units = [[(m.group(0), m.start(), m.end())] for m in _TOKEN_RE.finditer(text)]
        return [u for u in units if u]

    @staticmethod
    def _spans_in_range(text: str, start: int, end: int) -> List[Tuple[str, int, int]]:
        """Whitespace-token (token, start, end) spans inside ``text[start:end]``.

        ``Pattern.finditer(text, pos, endpos)`` already reports absolute
        indices into *text*, so ``m.start()`` needs no re-offsetting.
        """
        return [(m.group(0), m.start(), m.end()) for m in _TOKEN_RE.finditer(text, start, end)]


# ── Convenience function ───────────────────────────────────────────────────────


def chunk_text(
    text: str,
    max_tokens: int = 512,
    overlap_tokens: int = 0,
) -> List[str]:
    """Return a list of chunk strings for *text*.

    Convenience wrapper around :class:`TextChunker`.
    """
    chunker = TextChunker(max_tokens=max_tokens, overlap_tokens=overlap_tokens)
    return [c.text for c in chunker.chunk(text)]
