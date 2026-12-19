"""The one-call n-gram & collocation surface (since 1.47.0).

Three functions that answer, in a single call, the three classical corpus-linguistics
questions about the **phrase structure** of an Arabic text — which phrases recur,
which word pairs co-occur more than chance would predict, and where exactly does
a keyword appear in its context::

    from aranorm import ngrams, collocations, concordance

    top = ngrams(text, n=2)          # recurring content phrases, rank-ordered
    top.entries[0].ngram             # ['الطاقة', 'الشمسيه'] — canonical keys
    top.entries[0].count             # 3

    collos = collocations(text)      # statistically significant adjacent pairs
    collos.pairs[0].pair             # ['الطاقه', 'الشمسيه']
    collos.pairs[0].pmi              # natural-log pointwise mutual information

    kwic = concordance(text, "الطاقة")
    kwic.match_count                 # 5 occurrences
    kwic.lines[0].left               # context words before the match
    kwic.lines[0].char_offset        # char offset into the original text

The surfaces reuse the exact engine the ``ngrams``/``collocations``/``concordance``
CLI commands route through (:class:`~aranorm.analysis.ngram_analyzer.NGramAnalyzer`)
— one implementation, two entry points, no drift.

Every token is reduced to the same canonical key the word-frequency profiler
uses (diacritics removal, hamza/alef normalization, taa-marbuta folding), so
``الطاقة``/``الطاقَة``/``الطاقه`` count as one component and the emitted
``ngram``/``pair``/``matched_keyword`` values are the canonical keys.  Keyword
matching in :func:`concordance` is whole-word on the canonical key — ``العلم``
matches ``العِلْم`` but not ``علماء`` (no stemming).

All three analyses are **rule-based and fully deterministic**: no models, no
network, no randomness.  Ordering is count descending, then PMI (collocations),
then first occurrence.

Validation contract: non-``str`` input raises
:class:`~aranorm.exceptions.InvalidTextError`; ``n < 1`` raises ``ValueError``
(same contract as ``chunk()``).  Empty or whitespace-only text is valid:
``ngrams("")`` reports zero tokens, ``collocations("")`` reports zero pairs and
``concordance(text, "لا-يوجد")`` returns ``match_count == 0`` — "not found" is
a valid verdict, not an error.

Examples
--------
>>> from aranorm import ngrams, collocations, concordance
>>> text = (
...     "تعد الطاقة الشمسية من أهم مصادر الطاقة النظيفة في العالم. "
...     "وتنمو مشاريع الطاقة الشمسية بسرعة كبيرة في الدول العربية، "
...     "لأن الطاقة الشمسية متوفرة طول العام في تلك الدول. "
...     "كما تدعم الحكومات أبحاث الطاقة المتجددة لتقليل الاعتماد على النفط."
... )
>>> top = ngrams(text, n=2)
>>> (top.total_tokens, top.total_ngrams, top.unique_ngrams)
(38, 19, 17)
>>> top.entries[0].ngram, top.entries[0].count
(['الطاقه', 'الشمسيه'], 3)
>>> [e.ngram for e in top.entries[1:4]]
[['تعد', 'الطاقه'], ['اهم', 'مصادر'], ['مصادر', 'الطاقه']]
>>> collos = collocations(text)
>>> (collos.total_tokens, collos.total_pairs, collos.unique_pairs)
(38, 19, 17)
>>> collos.pairs[0].pair, collos.pairs[0].count
(['الطاقه', 'الشمسيه'], 3)
>>> round(collos.pairs[0].pmi, 6)
2.721295
>>> kwic = concordance(text, "الطاقة")
>>> kwic.match_count
5
>>> kwic.matched_keyword
'الطاقه'
>>> kwic.lines[0].left
['تعد']
>>> kwic.lines[0].right
['الشمسية', 'من', 'أهم', 'مصادر', 'الطاقة']
>>> text[kwic.lines[0].char_offset : kwic.lines[0].char_offset + 6]
'الطاقة'
>>> ngrams("").total_tokens
0
>>> concordance(text, "الكمبيوتر").match_count
0
"""

from __future__ import annotations

from aranorm.analysis.ngram_analyzer import (
    CollocationPair,
    CollocationResult,
    ConcordanceLine,
    ConcordanceResult,
    NGramAnalyzer,
    NGramEntry,
    NGramResult,
    analyze_collocations,
    analyze_concordance,
    analyze_ngrams,
)
from aranorm.exceptions import InvalidTextError

__all__ = [
    "CollocationPair",
    "CollocationResult",
    "ConcordanceLine",
    "ConcordanceResult",
    "NGramAnalyzer",
    "NGramEntry",
    "NGramResult",
    "collocations",
    "concordance",
    "ngrams",
]


def ngrams(text: str, n: int = 2, *, top_n: int = 20, ignore_stopwords: bool = True) -> NGramResult:
    """Mine recurring *n*-gram phrases — one call.

    Parameters
    ----------
    text:
        The input Arabic text (any length; empty text is valid).
    n:
        Window size (1 = unigrams, 2 = bigrams, 3 = trigrams, ...).
        Must be ``>= 1``.
    top_n:
        Number of top phrases kept in the result (default 20).
    ignore_stopwords:
        When ``True`` (default), an *n*-gram is only reported when **every**
        token in it is a content word — the token sequence stays intact, so
        no cross-boundary phrases are fabricated.  ``False`` reports raw
        *n*-grams over the full token sequence.

    Returns
    -------
    NGramResult
        Totals, ``unique_ngrams`` and rank-ordered ``NGramEntry`` records
        (canonical-key ``ngram``, ``count``, ``rank``, ``relative_frequency``,
        ``first_positions`` — up to 3 token-index positions).  Carries
        ``to_dict()`` / ``to_json()``.

    Raises
    ------
    InvalidTextError
        If *text* is not a ``str``.
    ValueError
        If *n* is below 1.

    Example
    -------
    >>> from aranorm import ngrams
    >>> text = "تعد الطاقة الشمسية من أهم مصادر الطاقة النظيفة في العالم."
    >>> top = ngrams(text, n=2)
    >>> top.entries[0].ngram
    ['تعد', 'الطاقه']
    >>> top.total_ngrams
    5
    """
    if not isinstance(text, str):
        raise InvalidTextError("ngrams() expects a str, got " + type(text).__name__)
    if not isinstance(n, int) or isinstance(n, bool):
        raise InvalidTextError("ngrams() expects an int n, got " + type(n).__name__)
    return analyze_ngrams(text, n=n, top_n=top_n, ignore_stopwords=ignore_stopwords)


def collocations(
    text: str, *, top_n: int = 10, min_count: int = 2, exclude_stopwords: bool = True
) -> CollocationResult:
    """Find statistically significant adjacent word pairs (PMI-scored) — one call.

    Parameters
    ----------
    text:
        The input Arabic text (any length; empty text is valid).
    top_n:
        Number of top pairs kept in the result (default 10).
    min_count:
        Minimum pair occurrence count (default 2 — pairs seen once are
        noise, not collocations; set to 1 to include all adjacent pairs).
    exclude_stopwords:
        When ``True`` (default), pairs containing a stop-word token are
        dropped entirely, so what remains are content-content pairs such
        as ``الطاقة الشمسية``.

    Returns
    -------
    CollocationResult
        ``total_tokens``, ``total_pairs`` (adjacent pairs considered after
        filtering), ``unique_pairs`` and PMI-ranked ``CollocationPair``
        records (``pair``, ``count``, ``pmi``, ``rank``).  Carries
        ``to_dict()`` / ``to_json()``.

    Raises
    ------
    InvalidTextError
        If *text* is not a ``str``.

    Example
    -------
    >>> from aranorm import collocations
    >>> text = (
    ...     "تعد الطاقة الشمسية من أهم مصادر الطاقة النظيفة في العالم. "
    ...     "وتنمو مشاريع الطاقة الشمسية بسرعة كبيرة في الدول العربية، "
    ...     "لأن الطاقة الشمسية متوفرة طول العام في تلك الدول. "
    ...     "كما تدعم الحكومات أبحاث الطاقة المتجددة لتقليل الاعتماد على النفط."
    ... )
    >>> collos = collocations(text)
    >>> collos.pairs[0].pair
    ['الطاقه', 'الشمسيه']
    >>> collos.pairs[0].count
    3
    """
    if not isinstance(text, str):
        raise InvalidTextError("collocations() expects a str, got " + type(text).__name__)
    return analyze_collocations(text, top_n=top_n, min_count=min_count, exclude_stopwords=exclude_stopwords)


def concordance(text: str, keyword: str, *, width: int = 5, max_lines: int = 20) -> ConcordanceResult:
    """Return keyword-in-context (KWIC) lines for every occurrence of *keyword* — one call.

    Parameters
    ----------
    text:
        The input Arabic text (any length; empty text is valid).
    keyword:
        The word to locate.  Matching is whole-word on the canonical key
        (diacritics/hamza-insensitive): ``العِلْم`` finds ``العلم``; it does
        not match inside longer words like ``علماء``.
    width:
        Number of context words kept on each side (default 5).
    max_lines:
        Maximum number of lines returned, in text order (default 20).

    Returns
    -------
    ConcordanceResult
        ``matched_keyword`` (canonical form actually matched), ``match_count``,
        ``total_occurrences`` and text-order ``ConcordanceLine`` records with
        ``keyword`` (matched surface form), ``left``/``right`` context word
        lists, ``token_index`` and ``char_offset`` — every offset addresses
        the original text exactly (``text[offset:offset+len(keyword)]`` is the
        match surface).  Carries ``to_dict()`` / ``to_json()``.

    Raises
    ------
    InvalidTextError
        If *text* or *keyword* is not a ``str``.

    Example
    -------
    >>> from aranorm import concordance
    >>> text = "تعد الطاقة الشمسية من أهم مصادر الطاقة النظيفة في العالم."
    >>> kwic = concordance(text, "الطاقة", width=2)
    >>> kwic.match_count
    2
    >>> kwic.lines[0].left
    ['تعد']
    >>> kwic.lines[0].right
    ['الشمسية', 'من']
    >>> text[kwic.lines[1].char_offset : kwic.lines[1].char_offset + 6]
    'الطاقة'
    """
    if not isinstance(text, str):
        raise InvalidTextError("concordance() expects a str text, got " + type(text).__name__)
    if not isinstance(keyword, str):
        raise InvalidTextError("concordance() expects a str keyword, got " + type(keyword).__name__)
    return analyze_concordance(text, keyword, width=width, max_lines=max_lines)
