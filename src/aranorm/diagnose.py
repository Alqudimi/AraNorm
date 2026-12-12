"""The one-call diagnosis surface (since 1.27.0).

One function that inspects raw Arabic text *before* any processing and
answers the question every user — and every AI assistant — asks first:
"what is wrong with this text, and what should I run on it?"::

    from aranorm import diagnose

    result = diagnose("أهـــلاً شلونك حبيبي؟ 😊")
    print(result.is_clean)           # False
    for finding in result.findings:
        print(finding.kind, finding.count, finding.remedy)
    print(result.recommendation)     # a ready-to-paste normalize(...) call

The recommendation is a contract, not a suggestion: applying it —

    normalize(text, preset=result.recommended_preset, **result.recommended_overrides)

— removes every *fixable* finding, so re-running :func:`diagnose` on the
output reports a clean text. That "diagnose → normalize → re-diagnose is
clean" loop is verified *per call*: :func:`diagnose` executes the
recommended call against the real engine once (twice if it escalates to
the ``deep`` preset) and exposes the outcome in
``recommendation_verified``. The guarantee is unconditional for every
text except one documented case: Arabizi tokens containing letters the
transliteration map does not cover (``o u g p c v q x z …``) keep those
letters after ``handle_arabizi=True`` — for such texts the recommendation
is best-effort and ``recommendation_verified`` is ``False``; the finding
detail says so before the call is ever made. Detections reuse the exact
patterns and character sets the processors use
(``aranorm.utils.patterns`` / ``aranorm.utils.constants``), so the
diagnosis can never drift from what the engine actually fixes. Typical
cost: well under a millisecond of detection plus one deterministic
pipeline run (≈0.5 ms).

Every finding carries five fields: ``kind`` (stable identifier),
``fixable`` (whether normalization removes it), ``count`` (occurrences),
``example`` (first occurrence with surrounding context, deterministic)
and ``detail`` (human-readable explanation), plus ``remedy`` — the exact
flag or preset that addresses it.
"""

from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Dict, List, Tuple

from aranorm.processors.emoji_processor import EmojiProcessor
from aranorm.utils.constants import (
    ALEF_MAQSURA,
    ALEF_VARIANTS,
    ARABIC_INDIC_DIGITS,
    ARABIC_LETTERS,
    DEFAULT_REPEATED_CHAR_LIMIT,
    DIACRITICS,
    HAMZA_CARRIERS,
    LIGATURE_REPLACEMENTS,
    PERSIAN_DIGITS,
    TAA_MARBUTA,
    TATWEEL,
)
from aranorm.normalize import normalize as _normalize
from aranorm.utils.patterns import (
    ARABIZI_WORD_PATTERN,
    EMAIL_PATTERN,
    HASHTAG_PATTERN,
    HTML_PATTERN,
    MENTION_PATTERN,
    REPEATED_PUNCTUATION_PATTERN,
    URL_PATTERN,
)
from aranorm.utils.validators import validate_text

__all__ = ["Finding", "DiagnoseResult", "diagnose"]

# Detection helpers reuse the exact processor patterns / character sets.
_ARABIZI_LETTER_RE = re.compile(r"[A-Za-z]")
_REPEATED_RUN_RE = re.compile(r"(\S)\1{" + str(DEFAULT_REPEATED_CHAR_LIMIT) + r",}")
_WHITESPACE_ISSUE_RE = re.compile(r"(?<=\S)\s{2,}(?=\S)|\n|\t|^\s+|\s+$")
_IS_EMOJI = EmojiProcessor._is_emoji

# Stable presentation order for findings (deterministic output).
_KIND_ORDER: Tuple[str, ...] = (
    "diacritics",
    "tatweel",
    "alef_variants",
    "hamza_carriers",
    "alef_maqsura",
    "non_ascii_digits",
    "presentation_forms",
    "repeated_chars",
    "repeated_punctuation",
    "urls",
    "emails",
    "html",
    "mentions",
    "hashtags",
    "emojis",
    "arabizi",
    "extra_whitespace",
    "taa_marbuta",
    "latin_only",
    "empty",
)

_ASCII_DIGITS = frozenset("0123456789")


def _example(text: str, start: int, end: int) -> str:
    """Return a deterministic context snippet around ``text[start:end]``."""
    lo = max(0, start - 10)
    hi = min(len(text), end + 10)
    return text[lo:hi]


@dataclass(frozen=True)
class Finding:
    """One detected issue in a diagnosed text.

    Attributes
    ----------
    kind:
        Stable identifier (``"diacritics"``, ``"tatweel"``, ``"urls"`` …).
    fixable:
        ``True`` when applying the recommended normalization removes it.
    count:
        Number of occurrences (chars for character-level kinds, matches
        for pattern-level kinds).
    example:
        First occurrence with surrounding context (deterministic); may be
        an empty string when there is nothing to show.
    detail:
        Human-readable one-line explanation, including any caveats.
    remedy:
        The exact flag or preset that addresses the finding; empty string
        when ``fixable`` is ``False``.
    """

    kind: str
    fixable: bool
    count: int
    example: str
    detail: str
    remedy: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """Return a plain JSON-serialisable dictionary."""
        return {
            "kind": self.kind,
            "fixable": self.fixable,
            "count": self.count,
            "example": self.example,
            "detail": self.detail,
            "remedy": self.remedy,
        }


@dataclass(frozen=True)
class DiagnoseResult:
    """Full diagnosis of one text.

    Attributes
    ----------
    text:
        The diagnosed input, unchanged.
    findings:
        All findings in stable presentation order.
    has_arabic:
        ``True`` when the text contains Arabic letters at all.
    recommended_preset:
        Preset name to pass to ``normalize`` (``"standard"`` or
        ``"deep"``).
    recommended_overrides:
        Keyword overrides for ``normalize`` addressing exactly the
        findings the built-in presets leave enabled.
    recommendation:
        A ready-to-paste one-line call, or a short statement when no
        changes are needed.
    recommendation_verified:
        ``True`` when the engine confirmed that applying the
        recommendation leaves no fixable finding (checked per call on
        this exact text). Only Arabizi texts with letters outside the
        transliteration map can yield ``False`` — see the ``arabizi``
        finding detail.
    """

    text: str
    findings: Tuple[Finding, ...]
    has_arabic: bool
    recommended_preset: str
    recommended_overrides: Dict[str, Any] = field(default_factory=dict)
    recommendation: str = ""
    recommendation_verified: bool = True

    @property
    def is_clean(self) -> bool:
        """``True`` when no *fixable* finding remains (informational findings do not count)."""
        return not any(f.fixable for f in self.findings)

    @property
    def fixable_findings(self) -> Tuple[Finding, ...]:
        """Findings that the recommended call removes."""
        return tuple(f for f in self.findings if f.fixable)

    @property
    def informational_findings(self) -> Tuple[Finding, ...]:
        """Findings that are context, not defects (no normalization action)."""
        return tuple(f for f in self.findings if not f.fixable)

    def to_dict(self) -> Dict[str, Any]:
        """Return a plain JSON-serialisable dictionary."""
        return {
            "text": self.text,
            "has_arabic": self.has_arabic,
            "is_clean": self.is_clean,
            "finding_count": len(self.findings),
            "fixable_count": len(self.fixable_findings),
            "informational_count": len(self.informational_findings),
            "findings": [f.to_dict() for f in self.findings],
            "recommended_preset": self.recommended_preset,
            "recommended_overrides": dict(self.recommended_overrides),
            "recommendation": self.recommendation,
            "recommendation_verified": self.recommendation_verified,
        }

    def to_json(self, *, indent: int = 2) -> str:
        """Serialise to a JSON string (``ensure_ascii=False``)."""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)


def _finding(kind: str, fixable: bool, count: int, example: str, detail: str, remedy: str) -> Finding:
    return Finding(kind=kind, fixable=fixable, count=count, example=example, detail=detail, remedy=remedy)


def _detect(text: str, has_arabic: bool) -> List[Finding]:
    """Run every detection on the raw text and return the findings list."""
    findings: List[Finding] = []

    # Empty / whitespace-only text: one finding, nothing else to look at.
    if not text.strip():
        findings.append(
            _finding(
                "empty",
                False,
                1,
                "",
                "text is empty or whitespace-only; normalization returns an empty string",
                "",
            )
        )
        return findings

    # Informational: no Arabic script at all, but Latin letters present.
    latin_match = _ARABIZI_LETTER_RE.search(text)
    if not has_arabic and latin_match:
        findings.append(
            _finding(
                "latin_only",
                False,
                len(_ARABIZI_LETTER_RE.findall(text)),
                _example(text, *latin_match.span()),
                "no Arabic script found; AraNorm targets Arabic text "
                "(Latin words and ASCII digits pass through normalization unchanged)",
                "",
            )
        )

    # Character-level orthographic findings (all fixed by the standard preset).
    dia_offsets = [i for i, ch in enumerate(text) if ch in DIACRITICS and ch != TATWEEL]
    if dia_offsets:
        findings.append(
            _finding(
                "diacritics",
                True,
                len(dia_offsets),
                _example(text, dia_offsets[0], dia_offsets[0] + 1),
                "{} diacritical mark(s) — harakat, tanwin, shadda, Quranic annotation; "
                "the standard preset removes them (remove_diacritics=True is the default)".format(len(dia_offsets)),
                "preset=standard",
            )
        )

    tat_offsets = [i for i, ch in enumerate(text) if ch == TATWEEL]
    if tat_offsets:
        findings.append(
            _finding(
                "tatweel",
                True,
                len(tat_offsets),
                _example(text, tat_offsets[0], tat_offsets[0] + 1),
                "{} tatweel/kashida elongation character(s) (ـ); "
                "the standard preset removes them".format(len(tat_offsets)),
                "preset=standard",
            )
        )

    alef_chars = [ch for ch in text if ch in ALEF_VARIANTS]
    if alef_chars:
        findings.append(
            _finding(
                "alef_variants",
                True,
                len(alef_chars),
                _example(text, text.index(alef_chars[0]), text.index(alef_chars[0]) + 1),
                "{} alef variant(s) among أ إ آ ٱ; "
                "the standard preset folds them to bare alef (ا)".format(len(alef_chars)),
                "preset=standard",
            )
        )

    hamza_chars = [ch for ch in text if ch in HAMZA_CARRIERS]
    if hamza_chars:
        findings.append(
            _finding(
                "hamza_carriers",
                True,
                len(hamza_chars),
                _example(text, text.index(hamza_chars[0]), text.index(hamza_chars[0]) + 1),
                "{} hamza-carrier seat(s) (ؤ ئ); "
                "the standard preset normalizes them to bare hamza (ء)".format(len(hamza_chars)),
                "preset=standard",
            )
        )

    maqsura_chars = [ch for ch in text if ch == ALEF_MAQSURA]
    if maqsura_chars:
        findings.append(
            _finding(
                "alef_maqsura",
                True,
                len(maqsura_chars),
                _example(text, text.index(ALEF_MAQSURA), text.index(ALEF_MAQSURA) + 1),
                "{} alef maqsura character(s) (ى); the standard preset folds them to ya (ي)".format(len(maqsura_chars)),
                "preset=standard",
            )
        )

    odd_digits = [ch for ch in text if ch in ARABIC_INDIC_DIGITS or ch in PERSIAN_DIGITS]
    if odd_digits:
        findings.append(
            _finding(
                "non_ascii_digits",
                True,
                len(odd_digits),
                _example(text, text.index(odd_digits[0]), text.index(odd_digits[0]) + 1),
                "{} Arabic-Indic/Persian digit(s) (٠-٩ ۰-۹); "
                "the standard preset converts them to ASCII digits".format(len(odd_digits)),
                "preset=standard",
            )
        )

    pres_offsets = [
        i
        for i, ch in enumerate(text)
        if ch in LIGATURE_REPLACEMENTS or (0xFB50 <= ord(ch) <= 0xFEFF and unicodedata.normalize("NFKC", ch) != ch)
    ]
    if pres_offsets:
        findings.append(
            _finding(
                "presentation_forms",
                True,
                len(pres_offsets),
                _example(text, pres_offsets[0], pres_offsets[0] + 1),
                "{} Arabic presentation-form / ligature code point(s) (e.g. ﷲ لا ligatures); "
                "the standard preset decomposes them to base letters".format(len(pres_offsets)),
                "preset=standard",
            )
        )

    # Repetition findings. Tatweel runs are excluded — TatweelProcessor
    # removes the whole run before the repeated-chars processor ever sees it.
    runs = [m for m in _REPEATED_RUN_RE.finditer(text) if m.group(1) != TATWEEL]
    if runs:
        findings.append(
            _finding(
                "repeated_chars",
                True,
                len(runs),
                _example(text, runs[0].start(), runs[0].end()),
                "{} expressive character run(s) of {}+ identical letters (e.g. تووووب); "
                "the deep preset reduces them to two characters".format(len(runs), DEFAULT_REPEATED_CHAR_LIMIT + 1),
                "preset=deep",
            )
        )

    punct_runs = list(REPEATED_PUNCTUATION_PATTERN.finditer(text))
    if punct_runs:
        findings.append(
            _finding(
                "repeated_punctuation",
                True,
                len(punct_runs),
                _example(text, punct_runs[0].start(), punct_runs[0].end()),
                "{} repeated punctuation run(s) (e.g. !!! ؟؟); the standard preset keeps them — "
                "pass remove_extra_punctuation=True to collapse each run to one mark".format(len(punct_runs)),
                "remove_extra_punctuation=True",
            )
        )

    # Content-cleaning findings.
    urls = list(URL_PATTERN.finditer(text))
    if urls:
        findings.append(
            _finding(
                "urls",
                True,
                len(urls),
                _example(text, urls[0].start(), urls[0].end()),
                "{} URL(s); the standard preset removes them (the light preset keeps them)".format(len(urls)),
                "preset=standard",
            )
        )

    emails = list(EMAIL_PATTERN.finditer(text))
    if emails:
        findings.append(
            _finding(
                "emails",
                True,
                len(emails),
                _example(text, emails[0].start(), emails[0].end()),
                "{} email address(es); the standard preset removes them".format(len(emails)),
                "preset=standard",
            )
        )

    html = list(HTML_PATTERN.finditer(text))
    if html:
        findings.append(
            _finding(
                "html",
                True,
                len(html),
                _example(text, html[0].start(), html[0].end()),
                "{} HTML/markup fragment(s); the standard preset removes them".format(len(html)),
                "preset=standard",
            )
        )

    mentions = list(MENTION_PATTERN.finditer(text))
    if mentions:
        findings.append(
            _finding(
                "mentions",
                True,
                len(mentions),
                _example(text, mentions[0].start(), mentions[0].end()),
                "{} @mention(s); the standard preset keeps them — "
                "pass clean_mentions=True to remove".format(len(mentions)),
                "clean_mentions=True",
            )
        )

    hashtags = list(HASHTAG_PATTERN.finditer(text))
    if hashtags:
        findings.append(
            _finding(
                "hashtags",
                True,
                len(hashtags),
                _example(text, hashtags[0].start(), hashtags[0].end()),
                "{} #hashtag(s); the standard preset keeps them — "
                "pass clean_hashtags=True to remove".format(len(hashtags)),
                "clean_hashtags=True",
            )
        )

    emoji_chars = [ch for ch in text if _IS_EMOJI(ch)]
    if emoji_chars:
        findings.append(
            _finding(
                "emojis",
                True,
                len(emoji_chars),
                _example(text, text.index(emoji_chars[0]), text.index(emoji_chars[0]) + 1),
                "{} emoji/pictograph code point(s); the standard preset keeps them — "
                "pass clean_emojis=True to remove".format(len(emoji_chars)),
                "clean_emojis=True",
            )
        )

    # Arabizi: Latin tokens inside Arabic text. Tokens already covered by
    # the structural findings above (URLs, emails, mentions, hashtags,
    # HTML) are excluded — those findings own their removal. The flag
    # transliterates every remaining Latin token, and Latin digits 2-9 map
    # to Arabic letters — the detail says so openly so callers can judge
    # digit-bearing text.
    if has_arabic:
        covered: List[Tuple[int, int]] = [
            (m.start(), m.end())
            for pattern in (URL_PATTERN, EMAIL_PATTERN, MENTION_PATTERN, HASHTAG_PATTERN, HTML_PATTERN)
            for m in pattern.finditer(text)
        ]
        arabizi_tokens = [
            m.group(0)
            for m in ARABIZI_WORD_PATTERN.finditer(text)
            if _ARABIZI_LETTER_RE.search(m.group(0)) and not any(s < m.end() and e > m.start() for s, e in covered)
        ]
        if arabizi_tokens:
            findings.append(
                _finding(
                    "arabizi",
                    True,
                    len(arabizi_tokens),
                    arabizi_tokens[0],
                    "{} Latin/Arabizi token(s) inside Arabic text (e.g. 7abibi); "
                    "handle_arabizi=True transliterates them to Arabic — "
                    "designed for chat Arabizi: it also maps Latin digits 2-9 to Arabic letters, "
                    "so review digit-bearing text first".format(len(arabizi_tokens)),
                    "handle_arabizi=True",
                )
            )

    # Whitespace hygiene (fixed by the standard preset).
    ws_issues = list(_WHITESPACE_ISSUE_RE.finditer(text))
    if ws_issues:
        findings.append(
            _finding(
                "extra_whitespace",
                True,
                len(ws_issues),
                _example(text, ws_issues[0].start(), ws_issues[0].end()),
                "{} whitespace problem(s) — runs of 2+ spaces, newlines, tabs, or leading/trailing space; "
                "the standard preset collapses and trims them".format(len(ws_issues)),
                "preset=standard",
            )
        )

    # Informational: taa marbuta is a legitimate stylistic choice.
    taa_chars = [ch for ch in text if ch == TAA_MARBUTA]
    if taa_chars:
        findings.append(
            _finding(
                "taa_marbuta",
                False,
                len(taa_chars),
                _example(text, text.index(TAA_MARBUTA), text.index(TAA_MARBUTA) + 1),
                "{} taa marbuta character(s) (ة); the standard preset keeps them — "
                "pass normalize_taa_marbuta=True only "
                "for search/index-style folding (ة→ه)".format(len(taa_chars)),
                "",
            )
        )

    return findings


def _render_call(preset: str, overrides: Dict[str, Any]) -> str:
    """Render the ready-to-paste ``normalize(...)`` call string."""
    call = 'normalize(text, preset="{}"'.format(preset)
    for key, value in overrides.items():
        call += ", {}={}".format(key, value)
    return call + ")"


def _is_clean_output(text: str) -> bool:
    """Pure post-check: does this output leave any fixable finding?"""
    has_arabic = any(ch in ARABIC_LETTERS for ch in text)
    return not any(f.fixable for f in _detect(text, has_arabic))


def _recommendation(findings: List[Finding]) -> Tuple[str, Dict[str, Any], str]:
    """Compute (preset, overrides, human recommendation) from the findings."""
    fixable = [f for f in findings if f.fixable]
    preset = "deep" if any(f.kind == "repeated_chars" for f in fixable) else "standard"
    overrides: Dict[str, Any] = {}
    if any(f.kind == "arabizi" for f in fixable):
        overrides["handle_arabizi"] = True
    if any(f.kind == "repeated_punctuation" for f in fixable):
        overrides["remove_extra_punctuation"] = True
    if any(f.kind == "mentions" for f in fixable):
        overrides["clean_mentions"] = True
    if any(f.kind == "hashtags" for f in fixable):
        overrides["clean_hashtags"] = True
    if any(f.kind == "emojis" for f in fixable):
        overrides["clean_emojis"] = True

    if fixable:
        return preset, overrides, _render_call(preset, overrides)
    if any(f.kind == "empty" for f in findings):
        return preset, overrides, "nothing to process — the text is empty"
    return preset, overrides, "text is already clean — no normalization changes flagged"


def diagnose(text: str) -> DiagnoseResult:
    """Inspect raw Arabic text and recommend the right normalization call.

    Detection is pure (no pipeline state, fully deterministic); every
    detection reuses the exact pattern or character set the corresponding
    processor uses. The recommendation is then *verified against the real
    engine*: ``normalize`` runs on this text with the recommended preset
    and overrides (escalating to ``"deep"`` when the standard-level fixes
    alone would leave new artifacts — e.g. adjacent alef variants folding
    into letter runs), and the outcome is reported in
    ``recommendation_verified``. When it is ``True``, applying the
    returned call leaves no fixable finding behind. The only documented
    exception is Arabizi with letters outside the transliteration map
    (``o u g p …``) — the ``arabizi`` finding detail explains it, and
    ``recommendation_verified`` is ``False`` so callers can branch.

    Typical cost: sub-millisecond detection plus one (or two) pipeline
    runs — still a cheap pre-flight check before choosing a configuration.

    Parameters
    ----------
    text:
        Input text. Must be ``str``; empty strings are valid and diagnose
        to a single ``empty`` informational finding.

    Returns
    -------
    DiagnoseResult
        Findings, the Arabic-content flag, and the recommended
        ``normalize`` call (``recommended_preset`` plus
        ``recommended_overrides``).

    Raises
    ------
    InvalidTextError
        If *text* is not a ``str``.

    Example
    -------
    >>> from aranorm import diagnose
    >>> result = diagnose("أهـــلاً شلونك حبيبي؟ 😊")
    >>> result.is_clean
    False
    >>> result.fixable_findings[0].kind
    'tatweel'
    >>> result.recommended_preset
    'standard'
    >>> result.recommended_overrides
    {'clean_emojis': True}
    >>> diagnose("نص نظيف").is_clean
    True
    """
    validate_text(text)
    has_arabic = any(ch in ARABIC_LETTERS for ch in text)
    findings = _detect(text, has_arabic)
    findings.sort(key=lambda f: _KIND_ORDER.index(f.kind))
    preset, overrides, recommendation = _recommendation(findings)
    verified = True
    if any(f.fixable for f in findings):
        # The recommendation is a contract — verify it against the real
        # engine, escalating to "deep" when standard-level fixes alone
        # would leave new fixable findings behind (deterministic, no
        # recursion). The outcome is reported honestly.
        outcome = _normalize(text, preset=preset, **overrides)
        if not _is_clean_output(outcome) and preset == "standard":
            residue = [f for f in _detect(outcome, any(ch in ARABIC_LETTERS for ch in outcome)) if f.fixable]
            # Escalate only when deep can actually help; Arabizi residue
            # (unmapped Latin letters) is not fixable by any preset.
            if any(f.kind != "arabizi" for f in residue):
                preset = "deep"
                recommendation = _render_call(preset, overrides)
                outcome = _normalize(text, preset=preset, **overrides)
        verified = _is_clean_output(outcome)
    return DiagnoseResult(
        text=text,
        findings=tuple(findings),
        has_arabic=has_arabic,
        recommended_preset=preset,
        recommended_overrides=overrides,
        recommendation=recommendation,
        recommendation_verified=verified,
    )
