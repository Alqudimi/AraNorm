"""The one-call comparison surface (since 1.26.0).

Four convenience functions that reduce the second most common operation —
"how similar are these two Arabic texts?" — to a single call, without
constructing a comparator by hand::

    from aranorm import similarity, compare_texts, most_similar, deduplicate

    score = similarity("ذهب أحمد إلى السوق", "ذهب أحمد إلى السوق صباحاً")
    result = compare_texts("أنا سعيد اليوم", "أنا فرحان اليوم")
    matches = most_similar("الطقس جميل اليوم", ["الجو جميل اليوم", "ذهبت إلى السوق"])
    clean = deduplicate(corpus_lines, threshold=0.85)

All four delegate to :class:`~aranorm.analysis.text_comparator.TextComparator`
(the exact same engine behind the ``compare`` / ``similar`` CLI commands and
the ``analyze_similarity`` one-shot), so behaviour, scores, verdicts and
exceptions are identical to the engine API.  :func:`similarity` and
:func:`compare_texts` are pure delegations — the parity contract
``similarity(a, b) == TextComparator().compare(a, b).overall_similarity``
holds unconditionally.

Known engine semantics (documented, not hidden): the composite score is
token/content based.  Two *empty* strings — or two identical strings made
entirely of stop words — score 0.5, not 1.0, because the content-cosine
component is 0.0 when there are no content words.  For any content-bearing
sentence, ``similarity(text, text) == 1.0``.  :func:`deduplicate` treats
exact string equality as a duplicate regardless of that quirk, because a
repeated line in a corpus is a repeated line.

Performance: the four functions share one lazily built module-level
``TextComparator`` — ``compare`` only reads engine state, so one instance
serves every caller (thread-safe by construction).  Building a comparator
costs ≈ 8 ms (stop-word machinery) while a comparison costs ≈ 0.1 ms, so
the shared instance turns every call after the first into pure engine
work.  For a custom stop-words configuration, construct your own
``TextComparator`` and pass it where accepted, or use the engine classes
directly.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional

from aranorm.analysis.text_comparator import SimilarityResult, TextComparator
from aranorm.exceptions import InvalidTextError

__all__ = [
    "similarity",
    "compare_texts",
    "most_similar",
    "deduplicate",
    "SimilarityMatch",
    "DuplicateRecord",
    "DeduplicationResult",
]

_default_comparator: Optional[TextComparator] = None


def _get_comparator() -> TextComparator:
    """Return the shared module-level comparator, building it on first use."""
    global _default_comparator
    if _default_comparator is None:
        _default_comparator = TextComparator()
    return _default_comparator


def _validate_text(value: object, name: str) -> str:
    """Return *value* if it is a ``str``, otherwise raise :class:`InvalidTextError`."""
    if not isinstance(value, str):
        raise InvalidTextError(f"{name} must be a str, got {type(value).__name__}")
    return value


def _validate_candidates(values: Iterable[str], name: str) -> List[str]:
    """Validate an iterable of texts and return it as a list."""
    if isinstance(values, (str, bytes)):
        raise TypeError(f"{name} must be an iterable of strings, not a single string")
    items = list(values)
    for position, item in enumerate(items):
        if not isinstance(item, str):
            raise InvalidTextError(f"{name}[{position}] must be a str, got {type(item).__name__}")
    return items


# ── Result types ──────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class SimilarityMatch:
    """A candidate text ranked against a query by :func:`most_similar`.

    Attributes
    ----------
    text:
        The candidate text (as passed in).
    similarity:
        The composite ``overall_similarity`` score (0-1).
    verdict:
        Human-readable similarity band (``"identical"`` … ``"different"``).
    result:
        The full :class:`SimilarityResult` for the (query, candidate) pair.
    """

    text: str
    similarity: float
    verdict: str
    result: SimilarityResult

    def to_dict(self) -> Dict[str, object]:
        """Return a plain dictionary representation."""
        return {
            "text": self.text,
            "similarity": self.similarity,
            "verdict": self.verdict,
        }


@dataclass(frozen=True)
class DuplicateRecord:
    """One dropped text reported by :func:`deduplicate`.

    Attributes
    ----------
    index:
        Position of the dropped text in the original input.
    duplicate_of:
        Position of the kept text it duplicates (always an earlier index).
    similarity:
        Score against the kept text (1.0 for exact string equality).
    verdict:
        Human-readable similarity band of the pair.
    text:
        The dropped text itself.
    """

    index: int
    duplicate_of: int
    similarity: float
    verdict: str
    text: str

    def to_dict(self) -> Dict[str, object]:
        """Return a plain dictionary representation."""
        return {
            "index": self.index,
            "duplicate_of": self.duplicate_of,
            "similarity": self.similarity,
            "verdict": self.verdict,
        }


@dataclass(frozen=True)
class DeduplicationResult:
    """Outcome of a first-occurrence-wins deduplication pass.

    Attributes
    ----------
    kept:
        The deduplicated texts, in first-occurrence order.
    kept_indices:
        Positions of the kept texts in the original input (strictly increasing).
    duplicates:
        One :class:`DuplicateRecord` per dropped text, ordered by input index.
    duplicate_count:
        Number of dropped texts (``len(duplicates)``).
    threshold:
        The similarity threshold this pass used.
    input_count:
        Number of texts the pass received.
    """

    kept: List[str]
    kept_indices: List[int]
    duplicates: List[DuplicateRecord]
    duplicate_count: int
    threshold: float
    input_count: int

    def to_dict(self) -> Dict[str, object]:
        """Return a plain dictionary representation."""
        return {
            "kept": list(self.kept),
            "kept_indices": list(self.kept_indices),
            "duplicates": [record.to_dict() for record in self.duplicates],
            "duplicate_count": self.duplicate_count,
            "threshold": self.threshold,
            "input_count": self.input_count,
        }

    def to_json(self, *, indent: Optional[int] = 2) -> str:
        """Return a JSON serialization of the deduplication result."""
        import json

        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)


# ── One-call functions ────────────────────────────────────────────────────────


def similarity(text_a: str, text_b: str) -> float:
    """Score the similarity of two Arabic texts in one call (0-1).

    The shortest public path into the comparison engine: returns the
    composite ``overall_similarity`` — ``content_cosine × 0.5 +
    content_jaccard × 0.3 + jaccard_similarity × 0.2`` — the same number the
    ``compare`` CLI command prints and the same number
    :class:`~aranorm.analysis.text_comparator.TextComparator` computes.

    Parameters
    ----------
    text_a, text_b:
        Arabic text strings.  Must be ``str``; empty strings are valid.

    Returns
    -------
    float
        Composite similarity score between 0.0 and 1.0.

    Raises
    ------
    InvalidTextError
        If either argument is not a ``str``.

    Example
    -------
    >>> from aranorm import similarity
    >>> similarity("أنا سعيد اليوم", "أنا فرحان اليوم")
    0.1
    >>> similarity("ذهب أحمد إلى السوق", "ذهب أحمد إلى السوق صباحاً")
    0.6635
    >>> similarity("الطقس جميل اليوم", "الطقس جميل اليوم")
    1.0

    Engine semantics, stated openly: the score is token/content based, so
    two empty strings (or two identical strings made only of stop words)
    score 0.5 — the content-cosine component is 0.0 when no content words
    exist.  Use :func:`deduplicate` when you need repeated lines removed;
    it treats exact string equality as a duplicate regardless.
    """
    _validate_text(text_a, "text_a")
    _validate_text(text_b, "text_b")
    return _get_comparator().compare(text_a, text_b).overall_similarity


def compare_texts(text_a: str, text_b: str) -> SimilarityResult:
    """Compare two Arabic texts in one call and return the full result.

    Identical to :func:`similarity` except it returns the complete
    :class:`~aranorm.analysis.text_comparator.SimilarityResult` — Jaccard
    and cosine metrics, content-word metrics, stop-word overlap, shared and
    unique tokens, the composite score and its verdict band.

    Parameters
    ----------
    text_a, text_b:
        Arabic text strings (``str``; empty strings are valid).

    Returns
    -------
    SimilarityResult
        The exact object ``TextComparator().compare(text_a, text_b)``
        would have returned.

    Raises
    ------
    InvalidTextError
        If either argument is not a ``str``.

    Example
    -------
    >>> from aranorm import compare_texts
    >>> result = compare_texts("أنا سعيد اليوم", "أنا فرحان اليوم")
    >>> result.verdict
    'different'
    >>> result.overall_similarity
    0.1
    >>> sorted(result.shared_tokens)
    ['أنا', 'اليوم']
    """
    _validate_text(text_a, "text_a")
    _validate_text(text_b, "text_b")
    return _get_comparator().compare(text_a, text_b)


def most_similar(
    query: str,
    candidates: Iterable[str],
    *,
    top_n: Optional[int] = None,
) -> List[SimilarityMatch]:
    """Rank candidate texts by similarity to *query*, best first.

    The obvious one-call form of "find the text closest to this one" —
    built on :meth:`TextComparator.rank_by_similarity
    <aranorm.analysis.text_comparator.TextComparator.rank_by_similarity>`,
    so it inherits the same composite score and verdict bands.

    Parameters
    ----------
    query:
        Reference text to compare against.  Must be ``str``.
    candidates:
        Iterable of candidate texts (each must be ``str``).
    top_n:
        Optional cap on the number of returned matches.  ``0`` returns an
        empty list; negative or non-integer values raise ``ValueError``.

    Returns
    -------
    List[SimilarityMatch]
        Matches sorted by descending similarity; ties keep candidate order.

    Raises
    ------
    InvalidTextError
        If *query* or any candidate is not a ``str``.
    TypeError
        If *candidates* is a single string rather than an iterable of strings.
    ValueError
        If *top_n* is negative or not an integer.

    Example
    -------
    >>> from aranorm import most_similar
    >>> matches = most_similar(
    ...     "الطقس جميل اليوم",
    ...     ["الجو جميل اليوم", "ذهبت إلى السوق صباحاً", "الطقس سيء جداً"],
    ... )
    >>> matches[0].text
    'الجو جميل اليوم'
    >>> matches[0].similarity
    0.45
    >>> matches[-1].verdict
    'different'
    """
    _validate_text(query, "query")
    items = _validate_candidates(candidates, "candidates")
    if top_n is not None:
        if not isinstance(top_n, int) or isinstance(top_n, bool) or top_n < 0:
            raise ValueError("top_n must be a non-negative integer or None")
    comparator = _get_comparator()
    matches = [
        SimilarityMatch(text=text, similarity=result.overall_similarity, verdict=result.verdict, result=result)
        for text, result in comparator.rank_by_similarity(query, items)
    ]
    if top_n is None:
        return matches
    return matches[:top_n]


def deduplicate(
    texts: Iterable[str],
    *,
    threshold: float = 0.85,
) -> DeduplicationResult:
    """Drop near-duplicate texts from a collection, first occurrence wins.

    The obvious one-call form of corpus cleaning: each text is compared
    against every kept text in order; the first occurrence of any text (or
    of anything scoring at least *threshold* against a kept text) is kept
    and every later duplicate is recorded and dropped.  Exact string
    equality always counts as a duplicate — a repeated line is a repeated
    line, even when it contains nothing but stop words.

    Parameters
    ----------
    texts:
        Iterable of Arabic texts (each must be ``str``).
    threshold:
        Minimum composite similarity for a text to count as a near-duplicate
        of a kept one (0-1, default 0.85).

    Returns
    -------
    DeduplicationResult
        The kept texts (with their original indices) plus one record per
        dropped text naming what it duplicates and at what score.

    Raises
    ------
    InvalidTextError
        If any text is not a ``str``.
    TypeError
        If *texts* is a single string rather than an iterable of strings.
    ValueError
        If *threshold* is not a number between 0 and 1.

    Example
    -------
    >>> from aranorm import deduplicate
    >>> corpus = [
    ...     "أهلاً وسهلاً بكم في الموقع",
    ...     "أهلاً وسهلاً بكم في الموقع!",
    ...     "الطقس جميل اليوم",
    ... ]
    >>> result = deduplicate(corpus)
    >>> result.kept
    ['أهلاً وسهلاً بكم في الموقع', 'الطقس جميل اليوم']
    >>> result.duplicate_count
    1
    >>> result.duplicates[0].index, result.duplicates[0].duplicate_of
    (1, 0)
    """
    items = _validate_candidates(texts, "texts")
    if not isinstance(threshold, (int, float)) or isinstance(threshold, bool) or not 0 <= threshold <= 1:
        raise ValueError("threshold must be a number between 0 and 1")

    comparator = _get_comparator()
    kept: List[str] = []
    kept_indices: List[int] = []
    duplicates: List[DuplicateRecord] = []

    for index, text in enumerate(items):
        matched: Optional[DuplicateRecord] = None
        for kept_position, kept_index in enumerate(kept_indices):
            kept_text = kept[kept_position]
            if text == kept_text:
                matched = DuplicateRecord(
                    index=index, duplicate_of=kept_index, similarity=1.0, verdict="identical", text=text
                )
                break
            result = comparator.compare(kept_text, text)
            if result.overall_similarity >= threshold:
                matched = DuplicateRecord(
                    index=index,
                    duplicate_of=kept_index,
                    similarity=result.overall_similarity,
                    verdict=result.verdict,
                    text=text,
                )
                break
        if matched is None:
            kept.append(text)
            kept_indices.append(index)
        else:
            duplicates.append(matched)

    return DeduplicationResult(
        kept=kept,
        kept_indices=kept_indices,
        duplicates=duplicates,
        duplicate_count=len(duplicates),
        threshold=float(threshold),
        input_count=len(items),
    )
