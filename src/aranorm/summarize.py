"""The one-call summarization surface (since 1.31.0).

One function that answers the single most-asked question about a long
Arabic document: "what is this text actually saying?"::

    from aranorm import summarize

    result = summarize(article)
    result.summary_text            # the extractive summary
    result.summary_sentence_count  # sentences kept
    result.compression_ratio       # kept / original word count
    result.top_keywords            # words driving the selection

The engine is fully extractive and deterministic — no models, no network,
no randomness. Sentence selection combines three signals:

* **TF-IDF sentence scoring** — sentences rich in high-information
  content words score higher;
* **Position bias** — sentences in the first ~20% of the document get a
  small bonus, mirroring journalistic Arabic prose conventions where the
  lead paragraph carries the news;
* **Stop-word filtering** — function words never drive the selection
  (the shared ``universal`` stop-word list).

The surface reuses the exact :class:`~aranorm.analysis.summarizer.SummaryResult`
dataclass and :class:`~aranorm.analysis.summarizer.ArabicTextSummarizer`
engine that the ``summarize`` CLI command and the ``analyze_summary``
one-shot have always used — one implementation, three entry points, no
drift. Output is stable across calls: same input, same summary.

Parameters
----------
ratio:
    Target fraction of the document to keep in ``(0, 1]`` (default 0.3).
    Ignored when *max_sentences* is given.
max_sentences:
    Hard cap on summary sentences; takes priority over *ratio*.
min_sentences:
    Minimum summary sentences even for very short documents (default 1).
position_weight:
    Bonus multiplier for lead sentences (default 1.2).

Validation contract: non-``str`` input raises
:class:`~aranorm.exceptions.InvalidTextError`; out-of-range parameters
raise :class:`~aranorm.exceptions.ConfigurationError`. Empty or
whitespace-only text is valid and yields an empty result
(``summary_text == ""``, ``original_sentence_count == 0``), and a
single-sentence document yields itself unchanged with a compression
ratio of 1.0. Typical cost: sub-millisecond for a screenful of text.

Examples
--------
>>> from aranorm import summarize
>>> text = (
...     "العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. "
...     "من جد وجد. ومن زرع حصد. النجاح يحتاج صبراً. الصبر مفتاح الفرج."
... )
>>> result = summarize(text)
>>> result.summary_text
'العلم نور. يفتح العقل أبواب الفهم.'
>>> result.summary_sentence_count, result.original_sentence_count
(2, 7)
>>> result.top_keywords[:3]
['نور', 'يفتح', 'العقل']
>>> summarize("جملة واحدة فقط.").summary_text
'جملة واحدة فقط.'
"""

from __future__ import annotations

from typing import Optional

from aranorm.analysis.summarizer import ArabicTextSummarizer, SummaryResult
from aranorm.exceptions import ConfigurationError, InvalidTextError

__all__ = ["SummaryResult", "summarize"]


def summarize(
    text: str,
    *,
    ratio: float = 0.3,
    max_sentences: Optional[int] = None,
    min_sentences: int = 1,
    position_weight: float = 1.2,
) -> SummaryResult:
    """Summarize Arabic text in one call — extractive and deterministic.

    Example
    -------
    >>> from aranorm import summarize
    >>> summarize("العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم.").summary_text
    'العلم نور.'
    >>> summarize("العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم.", max_sentences=2).summary_text
    'العلم نور. يفتح العقل أبواب الفهم.'
    """
    if not isinstance(text, str):
        raise InvalidTextError("summarize() expects a str, got " + type(text).__name__)
    if not 0.0 < ratio <= 1.0:
        raise ConfigurationError(f"summarize() ratio must be in (0, 1], got {ratio!r}")
    if max_sentences is not None and max_sentences < 1:
        raise ConfigurationError(f"summarize() max_sentences must be >= 1, got {max_sentences!r}")
    if min_sentences < 1:
        raise ConfigurationError(f"summarize() min_sentences must be >= 1, got {min_sentences!r}")
    summarizer = ArabicTextSummarizer(
        ratio=ratio,
        max_sentences=max_sentences,
        min_sentences=min_sentences,
        position_weight=position_weight,
    )
    return summarizer.summarize(text)
