"""Arabic calendar-date extraction, classification, and Hijri↔Gregorian conversion.

Extracts every calendar date written in an Arabic text and structures it,
covering the three script conventions used in real-world Arabic content:

+------------------+--------------------------------------------------------------+
| Kind             | Detection signal                                             |
+------------------+--------------------------------------------------------------+
| ``hijri``        | Day + Hijri month name (رمضان، شعبان، ذو الحجة، ...) with     |
|                  | an optional year and the ``هـ`` / ``هجري`` marker.           |
+------------------+--------------------------------------------------------------+
| ``gregorian``    | Day + Gregorian month name in Arabic (يناير/كانون الثاني،    |
|                  | مارس/آذار، ...) with an optional year.                       |
+------------------+--------------------------------------------------------------+
| ``numeric``      | Digit triplets like ``2026/12/09`` ، ``09-12-2026`` ،        |
|                  | ``١٥/٣/٢٠٢٤`` in YMD or DMY order (day-first assumed for     |
|                  | ambiguous triplets and flagged in the result note).          |
+------------------+--------------------------------------------------------------+

Every Hijri date is converted to a Gregorian ISO date (and vice versa)
using the deterministic tabular (Kuwaiti-algorithm) civil Islamic calendar —
pure Python, no dependencies. Observed lunar calendars (e.g. Umm al-Qura)
may deviate from the tabular approximation by ±1 day; every converted value
carries that caveat in its note.

Supported conversion ranges: Hijri years 1300–1500 AH (≈ 1882–2127 CE) and
Gregorian years 1900–2100; outside these the span keeps its parsed parts but
``iso`` conversion is skipped with an explanatory note.

The extraction is deterministic, dependency-free, and consistent with the
``aranorm.analysis`` family (dataclass results with ``to_dict``/JSON APIs).

Example
-------
>>> from aranorm.analysis.date_analyzer import analyze_dates
>>> result = analyze_dates("اجتمع الفريق في 15 مارس 2024 ولم يلتقِ بعدها.")
>>> result.date_count >= 1
True
>>> result.dates[0].gregorian_iso
'2024-03-15'
"""

from __future__ import annotations

import datetime as _dt
import json
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

__all__ = [
    "DateSpan",
    "DateResult",
    "DateAnalyzer",
    "analyze_dates",
    "hijri_to_gregorian",
    "gregorian_to_hijri",
]

# ── digits ────────────────────────────────────────────────────────────────────
_ARABIC_INDIC = "٠١٢٣٤٥٦٧٨٩"
_TO_WESTERN = str.maketrans(_ARABIC_INDIC, "0123456789")
_DIGIT_CLASS = r"[0-9\u0660-\u0669]"

# ── month name tables (variant → canonical (month number, canonical name)) ───
_HIJRI_MONTHS: Dict[str, Tuple[int, str]] = {
    "محرم": (1, "مُحرَّم"),
    "صفر": (2, "صفر"),
    "ربيع الأول": (3, "ربيع الأول"),
    "ربيع الآخر": (4, "ربيع الآخر"),
    "ربيع الثاني": (4, "ربيع الآخر"),
    "ربيع الأخر": (4, "ربيع الآخر"),
    "جمادى الأولى": (5, "جمادى الأولى"),
    "جمادى الأول": (5, "جمادى الأولى"),
    "جمادى الآخرة": (6, "جمادى الآخرة"),
    "جمادى الأخرة": (6, "جمادى الآخرة"),
    "جمادى الأخيرة": (6, "جمادى الآخرة"),
    "جمادى الثانية": (6, "جمادى الآخرة"),
    "رجب": (7, "رجب"),
    "شعبان": (8, "شعبان"),
    "رمضان": (9, "رمضان"),
    "شوال": (10, "شوال"),
    "ذو القعدة": (11, "ذو القعدة"),
    "ذوالقعدة": (11, "ذو القعدة"),
    "ذي القعدة": (11, "ذو القعدة"),
    "ذو الحجة": (12, "ذو الحجة"),
    "ذوالحجة": (12, "ذو الحجة"),
    "ذي الحجة": (12, "ذو الحجة"),
}

_GREGORIAN_MONTHS: Dict[str, Tuple[int, str]] = {
    "يناير": (1, "يناير"),
    "كانون الثاني": (1, "كانون الثاني"),
    "فبراير": (2, "فبراير"),
    "شباط": (2, "شباط"),
    "مارس": (3, "مارس"),
    "آذار": (3, "آذار"),
    "أبريل": (4, "أبريل"),
    "ابريل": (4, "أبريل"),
    "نيسان": (4, "نيسان"),
    "مايو": (5, "مايو"),
    "أيار": (5, "أيار"),
    "ايار": (5, "أيار"),
    "يونيو": (6, "يونيو"),
    "حزيران": (6, "حزيران"),
    "يوليو": (7, "يوليو"),
    "تموز": (7, "تموز"),
    "أغسطس": (8, "أغسطس"),
    "اغسطس": (8, "أغسطس"),
    "آب": (8, "آب"),
    "سبتمبر": (9, "سبتمبر"),
    "أيلول": (9, "أيلول"),
    "ايلول": (9, "أيلول"),
    "أكتوبر": (10, "أكتوبر"),
    "اكتوبر": (10, "أكتوبر"),
    "تشرين الأول": (10, "تشرين الأول"),
    "نوفمبر": (11, "نوفمبر"),
    "تشرين الثاني": (11, "تشرين الثاني"),
    "ديسمبر": (12, "ديسمبر"),
    "كانون الأول": (12, "كانون الأول"),
}

# Longest variants first so compound names (تشرين الثاني) win over prefixes.
_HIJRI_ALT = "|".join(sorted(_HIJRI_MONTHS, key=len, reverse=True))
_GREG_ALT = "|".join(sorted(_GREGORIAN_MONTHS, key=len, reverse=True))
_HIJRI_SUFFIX = r"(?:هـ|هجرياً|هجريًا|هجريا|هجري|هجرية)"
_DAY = _DIGIT_CLASS + r"{1,2}"
_YEAR = _DIGIT_CLASS + r"{1,4}"

_HIJRI_DATE_RE = re.compile(
    r"(?<![\u0660-\u0669])(?P<day>" + _DAY + r")\s+"
    r"(?:(?:ال)?)"
    r"(?P<month>" + _HIJRI_ALT + r")"
    r"(?:\s+(?P<year>" + _YEAR + r")\s*(?P<suf>" + _HIJRI_SUFFIX + r"))?"
)
_GREGORIAN_DATE_RE = re.compile(
    r"(?<![\u0660-\u0669])(?P<day>" + _DAY + r")\s+"
    r"(?:(?:ال)?)"
    r"(?P<month>" + _GREG_ALT + r")"
    r"(?:\s+(?P<year>" + _YEAR + r"))?"
)
_NUMERIC_DATE_RE = re.compile(
    r"(?<![0-9\u0660-\u0669.])"
    r"(?P<a>" + _DIGIT_CLASS + r"{1,4})"
    r"(?P<sep>[./-])"
    r"(?P<b>" + _DIGIT_CLASS + r"{1,4})"
    r"(?P=sep)"
    r"(?P<c>" + _DIGIT_CLASS + r"{1,4})"
    r"(?![0-9\u0660-\u0669])"
)

# Conversion windows (tabular civil calendar reliability range).
_MIN_HIJRI_YEAR, _MAX_HIJRI_YEAR = 1300, 1500
_MIN_GREG_YEAR, _MAX_GREG_YEAR = 1900, 2100

_TABULAR_CAVEAT = "tabular conversion ±1 day"


# ── Hijri ↔ Gregorian conversion (tabular civil calendar) ────────────────────
def _gregorian_to_jdn(year: int, month: int, day: int) -> int:
    """Proleptic-Gregorian date → Julian Day Number (standard formula)."""
    a = (14 - month) // 12
    y = year + 4800 - a
    m = month + 12 * a - 3
    return day + (153 * m + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045


def _jdn_to_gregorian(jdn: int) -> Tuple[int, int, int]:
    """Julian Day Number → proleptic-Gregorian (year, month, day)."""
    a = jdn + 32044
    b = (4 * a + 3) // 146097
    c = a - (146097 * b) // 4
    d = (4 * c + 3) // 1461
    e = c - (1461 * d) // 4
    m = (5 * e + 2) // 153
    day = e - (153 * m + 2) // 5 + 1
    month = m + 3 - 12 * (m // 10)
    year = 100 * b + d - 4800 + m // 10
    return year, month, day


def _hijri_to_jdn(year: int, month: int, day: int) -> int:
    """Tabular civil Hijri date (Kuwaiti algorithm) → Julian Day Number."""
    return (11 * year + 3) // 30 + 354 * year + 30 * month - (month - 1) // 2 + day + 1948440 - 385


def _jdn_to_hijri(jdn: int) -> Tuple[int, int, int]:
    """Julian Day Number → tabular civil Hijri (year, month, day).

    Inverts :func:`_hijri_to_jdn` by direct day-count scan — exact by
    construction and immune to transcription drift of closed formulas.
    """
    days = jdn - _hijri_to_jdn(1, 1, 1)
    if days < 0:
        return (0, 0, 0)
    year = max(1, days // 354)
    while _hijri_to_jdn(year, 1, 1) > jdn and year > 1:
        year -= 1
    while _hijri_to_jdn(year + 1, 1, 1) <= jdn:
        year += 1
    month = 1
    while month < 12 and _hijri_to_jdn(year, month + 1, 1) <= jdn:
        month += 1
    day = jdn - _hijri_to_jdn(year, month, 1) + 1
    return year, month, day


def hijri_to_gregorian(year: int, month: int, day: int) -> Optional[_dt.date]:
    """Convert a tabular Hijri date to a :class:`datetime.date`.

    Uses the civil tabular (Kuwaiti) calendar; observed calendars such as
    Umm al-Qura may differ by ±1 day. Returns ``None`` when the Hijri year
    is outside the supported 1300–1500 AH window or the parts are invalid.
    """
    if not (_MIN_HIJRI_YEAR <= year <= _MAX_HIJRI_YEAR):
        return None
    if not (1 <= month <= 12 and 1 <= day <= 30):
        return None
    jdn = _hijri_to_jdn(year, month, day)
    gy, gm, gd = _jdn_to_gregorian(jdn)
    try:
        return _dt.date(gy, gm, gd)
    except ValueError:  # pragma: no cover — formula cannot produce invalid dates
        return None


def gregorian_to_hijri(year: int, month: int, day: int) -> Optional[Tuple[int, int, int]]:
    """Convert a Gregorian date to tabular Hijri ``(year, month, day)``.

    Returns ``None`` when the Gregorian year is outside the supported
    1900–2100 window or the parts are invalid.
    """
    if not (_MIN_GREG_YEAR <= year <= _MAX_GREG_YEAR):
        return None
    try:
        _dt.date(year, month, day)
    except ValueError:
        return None
    return _jdn_to_hijri(_gregorian_to_jdn(year, month, day))


# ── helpers ───────────────────────────────────────────────────────────────────
def _to_int(raw: str) -> int:
    return int(raw.translate(_TO_WESTERN))


def _lookup_month(name: str, table: Dict[str, Tuple[int, str]]) -> Optional[Tuple[int, str]]:
    stripped = name[2:] if name.startswith("ال") else name
    hit = table.get(stripped)
    if hit is None:
        hit = table.get(name)
    return hit


def _days_in_gregorian_month(year: int, month: int) -> int:
    if month == 12:
        return 31
    nxt = _dt.date(year + (month == 12), month % 12 + 1, 1) - _dt.date(year, month, 1)
    return nxt.days


def _pivot_year(yy: int) -> int:
    return 2000 + yy if yy <= 49 else 1900 + yy


# ── result types ──────────────────────────────────────────────────────────────
@dataclass
class DateSpan:
    """A detected calendar date with its parts, ISO conversions and offsets."""

    raw: str
    kind: str  # "hijri" | "gregorian" | "numeric"
    day: int
    month: int
    year: Optional[int]
    month_name: str  # canonical Arabic month name ("" for numeric dates)
    gregorian_iso: Optional[str]
    hijri_iso: Optional[str]
    note: str
    start: int
    end: int

    def to_dict(self) -> Dict[str, Any]:
        return {
            "raw": self.raw,
            "kind": self.kind,
            "day": self.day,
            "month": self.month,
            "year": self.year,
            "month_name": self.month_name,
            "gregorian_iso": self.gregorian_iso,
            "hijri_iso": self.hijri_iso,
            "note": self.note,
            "start": self.start,
            "end": self.end,
        }


@dataclass
class DateResult:
    """All calendar dates found in one text, sorted by position."""

    dates: List[DateSpan] = field(default_factory=list)
    word_count: int = 0

    @property
    def date_count(self) -> int:
        return len(self.dates)

    @property
    def hijri_count(self) -> int:
        return sum(1 for d in self.dates if d.kind == "hijri")

    @property
    def gregorian_count(self) -> int:
        return sum(1 for d in self.dates if d.kind == "gregorian")

    @property
    def numeric_count(self) -> int:
        return sum(1 for d in self.dates if d.kind == "numeric")

    @property
    def calendars(self) -> List[str]:
        return sorted({d.kind for d in self.dates})

    @property
    def years(self) -> List[int]:
        return sorted({d.year for d in self.dates if d.year is not None})

    @property
    def iso_dates(self) -> List[str]:
        return [d.gregorian_iso for d in self.dates if d.gregorian_iso]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "date_count": self.date_count,
            "hijri_count": self.hijri_count,
            "gregorian_count": self.gregorian_count,
            "numeric_count": self.numeric_count,
            "calendars": self.calendars,
            "years": self.years,
            "word_count": self.word_count,
            "dates": [d.to_dict() for d in self.dates],
        }

    def to_json(self, indent: int = 2, ensure_ascii: bool = False) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=ensure_ascii, indent=indent)


# ── span builders ─────────────────────────────────────────────────────────────
def _span_from_parts(
    raw: str,
    kind: str,
    day: int,
    month: int,
    year: Optional[int],
    month_name: str,
    start: int,
    hijri_parts: Optional[Tuple[int, int, int]] = None,
    gregorian_date: Optional[_dt.date] = None,
    extra_note: str = "",
) -> DateSpan:
    note_bits: List[str] = []
    if extra_note:
        note_bits.append(extra_note)

    greg_iso: Optional[str] = None
    hij_iso: Optional[str] = None
    back: Optional[Tuple[int, int, int]] = None

    if kind == "hijri":
        if hijri_parts is not None:
            hij_iso = "{:04d}-{:02d}-{:02d}".format(*hijri_parts)
        conv = hijri_to_gregorian(hijri_parts[0], hijri_parts[1], hijri_parts[2]) if hijri_parts else None
        if conv is not None:
            greg_iso = conv.isoformat()
            back = _jdn_to_hijri(_gregorian_to_jdn(conv.year, conv.month, conv.day))
            if back != hijri_parts:
                note_bits.append("day 30 not present in tabular month — maps to next month start")
            if year is None:
                note_bits.append("year unspecified")
            note_bits.append(_TABULAR_CAVEAT)
        elif year is not None:
            note_bits.append("outside conversion range 1300–1500 AH")
        else:
            note_bits.append("year unspecified")
    elif kind == "gregorian":
        if year is None:
            note_bits.append("year unspecified")
        elif gregorian_date is None:
            note_bits.append("invalid Gregorian day for month")
        else:
            greg_iso = gregorian_date.isoformat()
            back = gregorian_to_hijri(gregorian_date.year, gregorian_date.month, gregorian_date.day)
            if back is not None:
                hij_iso = "{:04d}-{:02d}-{:02d}".format(back[0], back[1], back[2])
                note_bits.append(_TABULAR_CAVEAT)
    else:  # numeric
        if year is None:
            note_bits.append("invalid date")
        elif gregorian_date is None:
            note_bits.append("invalid Gregorian day for month")
        else:
            greg_iso = gregorian_date.isoformat()
            back = gregorian_to_hijri(gregorian_date.year, gregorian_date.month, gregorian_date.day)
            if back is not None:
                hij_iso = "{:04d}-{:02d}-{:02d}".format(back[0], back[1], back[2])
                note_bits.append(_TABULAR_CAVEAT)

    note = "; ".join(note_bits) if note_bits else ""
    end = start + len(raw)
    return DateSpan(
        raw=raw,
        kind=kind,
        day=day,
        month=month,
        year=year,
        month_name=month_name,
        gregorian_iso=greg_iso,
        hijri_iso=hij_iso,
        note=note,
        start=start,
        end=end,
    )


def _hijri_spans(text: str) -> List[DateSpan]:
    out: List[DateSpan] = []
    for match in _HIJRI_DATE_RE.finditer(text):
        month_hit = _lookup_month(match.group("month"), _HIJRI_MONTHS)
        if month_hit is None:  # pragma: no cover — alternation built from table
            continue
        month_num, canonical = month_hit
        day = _to_int(match.group("day"))
        year_raw = match.group("year")
        year = _to_int(year_raw) if year_raw else None
        raw = match.group(0)
        if year is not None and not (1200 <= year <= 1600):
            continue  # number after a Hijri month but implausible as a year
        parts = (year, month_num, day) if year is not None else None
        out.append(
            _span_from_parts(
                raw=raw,
                kind="hijri",
                day=day,
                month=month_num,
                year=year,
                month_name=canonical,
                start=match.start(),
                hijri_parts=parts,
            )
        )
    return out


def _gregorian_spans(text: str) -> List[DateSpan]:
    out: List[DateSpan] = []
    for match in _GREGORIAN_DATE_RE.finditer(text):
        month_hit = _lookup_month(match.group("month"), _GREGORIAN_MONTHS)
        if month_hit is None:  # pragma: no cover — alternation built from table
            continue
        month_num, canonical = month_hit
        day = _to_int(match.group("day"))
        year_raw = match.group("year")
        year = _to_int(year_raw) if year_raw else None
        if year is not None and not (1900 <= year <= 2100):
            continue  # number after a month name but implausible as a year
        greg_date: Optional[_dt.date] = None
        if year is not None and 1 <= day <= _days_in_gregorian_month(year, month_num):
            greg_date = _dt.date(year, month_num, day)
        out.append(
            _span_from_parts(
                raw=match.group(0),
                kind="gregorian",
                day=day,
                month=month_num,
                year=year,
                month_name=canonical,
                start=match.start(),
                gregorian_date=greg_date,
            )
        )
    return out


def _numeric_spans(text: str) -> List[DateSpan]:
    out: List[DateSpan] = []
    for match in _NUMERIC_DATE_RE.finditer(text):
        a_raw, b_raw, c_raw = match.group("a"), match.group("b"), match.group("c")
        a, b, c = _to_int(a_raw), _to_int(b_raw), _to_int(c_raw)
        if len(c_raw) < 2 and len(a_raw) < 3:
            continue  # year needs at least two digits (filters 1.2.0-style noise)
        year: Optional[int] = None
        note = ""
        if len(a_raw) >= 3:  # unambiguous YMD (e.g. 2026-12-09)
            year, month, day = a, b, c
        elif len(c_raw) >= 3:  # unambiguous DMY (e.g. 09-12-2026)
            day, month, year = a, b, c
        else:  # all parts ≤ 99 → day-first reading, flagged
            day, month = a, b
            year = _pivot_year(c)
            note = "day-first assumed; two-digit year " + c_raw.translate(_TO_WESTERN)
        if not (1 <= month <= 12 and 1 <= day <= 31):
            continue
        greg_date: Optional[_dt.date] = None
        if year is not None and 1 <= day <= _days_in_gregorian_month(year, month):
            try:
                greg_date = _dt.date(year, month, day)
            except ValueError:
                greg_date = None
        out.append(
            _span_from_parts(
                raw=match.group(0),
                kind="numeric",
                day=day,
                month=month,
                year=year,
                month_name="",
                start=match.start(),
                gregorian_date=greg_date,
                extra_note=note,
            )
        )
    return out


# ── public analyzer ───────────────────────────────────────────────────────────
class DateAnalyzer:
    """Extract and structure Arabic calendar dates (Hijri + Gregorian)."""

    def analyze(self, text: str) -> DateResult:
        """Return every calendar date found in ``text``, sorted by position."""
        if not text or not text.strip():
            return DateResult(dates=[], word_count=0)
        spans = _hijri_spans(text) + _gregorian_spans(text) + _numeric_spans(text)
        spans.sort(key=lambda s: (s.start, s.end))
        word_count = len(text.split())
        return DateResult(dates=spans, word_count=word_count)

    def analyze_batch(self, texts: List[str]) -> List[DateResult]:
        """Analyze many texts independently, preserving input order."""
        return [self.analyze(text) for text in texts]


def analyze_dates(text: str) -> DateResult:
    """Convenience one-shot wrapper around :class:`DateAnalyzer.analyze`."""
    return DateAnalyzer().analyze(text)
