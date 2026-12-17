"""The one-call signals surface (since 1.41.0).

Four functions that answer, in a single call, the four classical questions
about the **concrete signals** an Arabic text carries — when, how much, who
owns what, and how badly it is spelled::

    from aranorm import dates, numbers, pronouns, spelling

    found = dates(text)
    found.date_count        # every calendar date, hijri + gregorian + numeric
    found.hijri_count       # 10 رمضان 1445هـ style dates
    found.iso_dates         # every date normalized to a Gregorian ISO string

    amounts = numbers(text)
    amounts.percentage_count    # 25% / ٢٥٪
    amounts.currency_count      # مليون ريال style money amounts
    amounts.digit_system_mix    # western + arabic-indic digits side by side

    mined = pronouns(text)
    mined.attached_pronouns     # offset-addressable PronounMention records
    mined.pronoun_ratio        # attached-pronoun density 0.0-1.0
    mined.by_role              # grammatical role -> count

    report = spelling(text)
    report.corrected_text       # rule-corrected text
    report.corrections          # word -> replacement with category + suggestions
    report.correct_ratio        # fraction of words untouched by corrections

The surfaces reuse the exact engines the ``dates``/``numbers``/
``pronouns``/``spelling`` CLI commands have always used — one
implementation, three entry points, no drift.

All four analyses are **rule-based and fully deterministic**: no models, no
network, no randomness. Every span reported by ``dates()`` and
``numbers()`` and every mention reported by ``pronouns()`` carries exact
character offsets that address the source text
(``text[span.start:span.end] == span.text`` holds for every record).

1.41.0 recall fix in the pronoun engine: the clitic decomposer checked the
Arabic character class on the raw token, so any fully-vocalized token
(harakat: ``كتابُهم``، ``صفحاتِه``) was silently treated as non-Arabic and
yielded no decomposition.  The check now runs on the diacritic-stripped
form, so vocalized text decomposes like plain text.  The same release adds
the text-level mining view ``pronouns(text)`` (the engine previously only
decomposed single tokens); the ``pronouns`` CLI command keeps its
per-token line semantics on the shared engine.

Validation contract: non-``str`` input raises
:class:`~aranorm.exceptions.InvalidTextError`. Empty or whitespace-only
text is valid: ``dates("")`` finds no dates, ``numbers("")`` reports no
numeric activity, ``pronouns("")`` is ``sparse`` and ``spelling("")``
finds no issues. Typical cost: sub-millisecond for a screenful of text.

Examples
--------
>>> from aranorm import dates, numbers, pronouns, spelling
>>> found = dates("اجتمع الفريق يوم 15 مارس 2024 وسيقدم التقرير في 10 رمضان 1445هـ.")
>>> found.date_count
2
>>> found.dates[0].gregorian_iso
'2024-03-15'
>>> found.iso_dates
['2024-03-15', '2024-03-20']
>>> dates("").date_count
0
>>> amounts = numbers("حققنا نمواً بنسبة 25% أي ٢٥ بالمئة، والربح 1.5 مليون ريال في الساعة ٣:٣٠")
>>> amounts.percentage_count
1
>>> amounts.currency_count
1
>>> amounts.digit_system_mix
True
>>> numbers("").digit_system_mix
False
>>> mined = pronouns("كتب الطالب مقالته وذكر كتابهم")
>>> mined.attached_pronouns[0].text
'مقالته'
>>> mined.label
'pronoun-rich'
>>> pronouns("").label
'sparse'
>>> report = spelling("مسئول الاعلان عن الحدث الاهمية")
>>> report.spelling_issues_found
3
>>> report.corrected_text
'مسؤول الإعلان عن الحدث الأهمية'
>>> spelling("").spelling_issues_found
0
"""

from __future__ import annotations

from typing import Any, Dict

from aranorm.analysis.date_analyzer import DateResult, DateSpan, analyze_dates
from aranorm.analysis.numeric_analyzer import NumericResult, NumericSpan, analyze_numeric
from aranorm.analysis.pronoun_analyzer import (
    CliticSegment,
    PronounAnalysisResult,
    PronounMention,
    PronounTextResult,
    analyze_pronouns,
)
from aranorm.analysis.spelling_report import SpellingCorrection, SpellingReport, analyze_spelling
from aranorm.exceptions import InvalidTextError

__all__ = [
    "CliticSegment",
    "DateResult",
    "DateSpan",
    "NumericResult",
    "NumericSpan",
    "PronounAnalysisResult",
    "PronounMention",
    "PronounTextResult",
    "SpellingCorrection",
    "dates",
    "numbers",
    "pronouns",
    "spelling",
]


def dates(text: str) -> DateResult:
    """Extract every calendar date (Hijri, Gregorian, numeric) in one call.

    Parameters
    ----------
    text:
        The input Arabic text.

    Returns
    -------
    DateResult
        Frozen record with ``dates`` (offset-addressable ``DateSpan``
        records: ``raw``, ``kind`` ``"hijri"`` / ``"gregorian"`` /
        ``"numeric"``, ``day``/``month``/``year``, ``month_name``,
        ``gregorian_iso``, ``hijri_iso``, ``note``, ``start``/``end``),
        ``date_count``, ``hijri_count``, ``gregorian_count``,
        ``numeric_count``, ``calendars``, ``years``, ``iso_dates`` and
        ``word_count``. Hijri dates are converted with the deterministic
        tabular (Kuwaiti-algorithm) civil calendar (±1 day caveat in the
        span note). Carries ``to_dict()`` / ``to_json()``.

    Example
    -------
    >>> from aranorm import dates
    >>> found = dates("اجتمع الفريق يوم 15 مارس 2024 وسيقدم التقرير في 10 رمضان 1445هـ.")
    >>> found.date_count
    2
    >>> found.dates[1].kind
    'hijri'
    >>> found.dates[1].gregorian_iso
    '2024-03-20'
    >>> dates("").date_count
    0
    """
    if not isinstance(text, str):
        raise InvalidTextError("dates() expects a str, got " + type(text).__name__)
    return analyze_dates(text)


def numbers(text: str) -> NumericResult:
    """Extract and classify every numeric expression in one call.

    Parameters
    ----------
    text:
        The input Arabic text.

    Returns
    -------
    NumericResult
        Frozen record with ``spans`` (offset-addressable ``NumericSpan``
        records with ``category`` ``"western_digits"`` /
        ``"arabic_indic_digits"`` / ``"written_numbers"`` /
        ``"percentage"`` / ``"currency"`` / ``"time_expression"`` /
        ``"ordinal"``), per-category counts (``western_count``,
        ``arabic_indic_count``, ``written_count``, ``percentage_count``,
        ``currency_count``, ``time_count``, ``ordinal_count``),
        ``digit_system_mix`` (western + Arabic-Indic digits side by side —
        a style hint), ``numeric_density`` (expressions per word) and
        ``word_count``. Carries ``to_dict()`` / ``to_json()``.

    Example
    -------
    >>> from aranorm import numbers
    >>> amounts = numbers("حققنا نمواً بنسبة 25% أي ٢٥ بالمئة، والربح 1.5 مليون ريال في الساعة ٣:٣٠")
    >>> amounts.percentage_count
    1
    >>> amounts.spans[-1].category
    'time_expression'
    >>> amounts.digit_system_mix
    True
    >>> numbers("").numeric_density
    0.0
    """
    if not isinstance(text, str):
        raise InvalidTextError("numbers() expects a str, got " + type(text).__name__)
    return analyze_numeric(text)


def pronouns(text: str) -> PronounTextResult:
    """Mine every attached pronoun in a whole text with offsets in one call.

    Tokenizes *text* and decomposes each Arabic word with the clitic
    engine (the same engine behind ``analyze_pronoun`` and the
    ``pronouns`` CLI command). Since 1.41.0 the engine handles
    fully-vocalized tokens correctly (the Arabic check runs on the
    diacritic-stripped form).

    Parameters
    ----------
    text:
        The input Arabic text (one or more sentences).

    Returns
    -------
    PronounTextResult
        Frozen record with ``attached_pronouns`` (offset-addressable
        ``PronounMention`` records: ``text`` (the word), ``pronoun`` (the
        attached suffix), ``role`` (grammatical role), ``stem``,
        ``prefixes``, ``suffixes``, ``start``/``end``), ``tokens``
        (per-word ``PronounAnalysisResult`` decompositions),
        ``token_count``, ``pronoun_count``, ``pronoun_ratio`` (0.0-1.0),
        ``by_role`` (role -> count) and ``label`` (``"pronoun-rich"`` at
        ratio >= 0.15, ``"moderate"`` at >= 0.05, else ``"sparse"``).
        Carries ``to_dict()`` / ``to_json()``.

    Example
    -------
    >>> from aranorm import pronouns
    >>> mined = pronouns("كتب الطالب مقالته وذكر كتابهم")
    >>> mined.attached_pronouns[0].text
    'مقالته'
    >>> mined.attached_pronouns[0].pronoun
    'ه'
    >>> mined.label
    'pronoun-rich'
    >>> pronouns("").label
    'sparse'
    """
    if not isinstance(text, str):
        raise InvalidTextError("pronouns() expects a str, got " + type(text).__name__)
    return analyze_pronouns(text)


def spelling(text: str) -> SpellingReport:
    """Produce a rule-based spelling report with corrections in one call.

    Parameters
    ----------
    text:
        The input Arabic text.

    Returns
    -------
    SpellingReport
        Frozen record with ``original_text``, ``corrected_text`` (the
        rule-corrected form), ``total_words``, ``spelling_issues_found``,
        ``unique_issues``, ``correct_ratio`` (fraction of words untouched,
        0.0-1.0), ``corrections`` (``SpellingCorrection`` records with
        ``word``, ``replacement``, ``count``, ``category`` and
        ``suggestions``), ``category_distribution`` (``hamza`` / ``waw`` /
        ``alef`` / ``typo`` -> count) and ``confidence`` (heuristic
        0.0-1.0). Carries ``to_dict()`` / ``to_json()``.

    Example
    -------
    >>> from aranorm import spelling
    >>> report = spelling("مسئول الاعلان عن الحدث الاهمية")
    >>> report.spelling_issues_found
    3
    >>> report.corrected_text
    'مسؤول الإعلان عن الحدث الأهمية'
    >>> report.corrections[2].category
    'waw'
    >>> spelling("").spelling_issues_found
    0
    """
    if not isinstance(text, str):
        raise InvalidTextError("spelling() expects a str, got " + type(text).__name__)
    return analyze_spelling(text)


def _manifest() -> Dict[str, Any]:  # pragma: no cover - informational helper
    return {
        "functions": ["dates", "numbers", "pronouns", "spelling"],
        "date_kinds": ["hijri", "gregorian", "numeric"],
        "numeric_categories": [
            "western_digits",
            "arabic_indic_digits",
            "written_numbers",
            "percentage",
            "currency",
            "time_expression",
            "ordinal",
        ],
        "pronouns_labels": ["pronoun-rich", "moderate", "sparse"],
        "offset_addressable": True,
        "deterministic": True,
        "empty_input": "no dates / no activity / sparse / no issues",
    }
