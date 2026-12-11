# Dates — Arabic calendar-date analysis & Hijri↔Gregorian conversion

**AraNorm v1.26.0** · `DateAnalyzer` · `analyze_dates()` · CLI `aranorm dates`

Every calendar date written in Arabic text, extracted, structured, and
converted to the other calendar's ISO form — deterministic, dependency-free,
and tested against Umm al-Qura anchor dates.

---

## Contents

1. [Why this analyzer](#1-why-this-analyzer)
2. [Quick start](#2-quick-start)
3. [What is detected](#3-what-is-detected)
4. [The result objects](#4-the-result-objects)
5. [Hijri↔Gregorian conversion](#5-hijrigregorian-conversion)
6. [CLI usage](#6-cli-usage)
7. [Edge cases & guarantees](#7-edge-cases--guarantees)
8. [Recipes](#8-recipes)
9. [FAQ](#9-faq)

---

## 1. Why this analyzer

Arabic real-world text mixes two calendars and three numeral systems in the
same sentence — a news item can say *"اجتمع المجلس يوم ١٥ رمضان ١٤٤٧هـ
الموافق 2026-03-05"* with a Hijri date, a Gregorian ISO stamp, and
Arabic-Indic digits side by side. Downstream systems (databases, calendars,
search indexes) need one canonical ISO representation plus a calendar label
for every mention. `DateAnalyzer` gives you exactly that in one pass:

- every date span with character offsets,
- its calendar kind (`hijri` / `gregorian` / `numeric`),
- normalized parts (day, month, year) and the canonical Arabic month name,
- both ISO forms (`gregorian_iso` and `hijri_iso`) where conversion applies,
- a note describing every assumption or caveat (±1-day tabular caveat,
  day-first assumption, unspecified year, out-of-range conversions).

The Hijri side uses the **tabular civil Islamic calendar** (the Kuwaiti
algorithm) — the same deterministic arithmetic used across mainstream
software. Observed calendars such as Umm al-Qura can deviate by **±1 day**;
every converted value carries that caveat in its `note`.

## 2. Quick start

```python
>>> from aranorm.analysis.date_analyzer import analyze_dates
>>> result = analyze_dates("بدأ العمل في 15 مارس 2024، وأُعيد الاجتماع في ٢٧ رمضان ١٤٤٧هـ، والموعد النهائي 2027-01-05.")
>>> result.date_count
3
>>> result.hijri_count, result.gregorian_count, result.numeric_count
(1, 1, 1)
>>> result.years
[1447, 2024, 2027]
>>> [(d.kind, d.gregorian_iso, d.hijri_iso) for d in result.dates]
[('gregorian', '2024-03-15', '1445-09-05'), ('hijri', '2026-03-16', '1447-09-27'), ('numeric', '2027-01-05', '1448-07-26')]
```

Or from the terminal:

```console
$ aranorm dates "بدأ العمل في 15 مارس 2024، وأُعيد الاجتماع في ٢٧ رمضان ١٤٤٧هـ، والموعد النهائي 2027-01-05."
Dates       : 3   (hijri=1  gregorian=1  numeric=1)
Words       : 15
Years       : 1447, 2024, 2027
  gregorian  '15 مارس 2024' → greg 2024-03-15 / hijri 1445-09-05  (tabular conversion ±1 day)
  hijri      '٢٧ رمضان ١٤٤٧هـ' → greg 2026-03-16 / hijri 1447-09-27  (tabular conversion ±1 day)
  numeric    '2027-01-05' → greg 2027-01-05 / hijri 1448-07-26  (tabular conversion ±1 day)
```

## 3. What is detected

| Kind | Detection signal | Examples |
|---|---|---|
| `hijri` | Day digits + Hijri month name, optional year + `هـ`/`هجري` marker | `١٥ رمضان ١٤٤٧هـ` ، `1 رمضان 1447 هجرياً` ، `5 ذو الحجة` |
| `gregorian` | Day digits + Gregorian month name in Arabic (MSA *and* Levantine/Iraqi names), optional year | `15 مارس 2024` ، `٩ كانون الأول ٢٠٢٦` ، `10 شباط` |
| `numeric` | Digit triplets with consistent `/` `-` `.` separators | `2026-12-09` ، `05/01/2027` ، `٢٠٢٦/٠١/٠٥` |

Month-name coverage:

- **Hijri (12 months):** محرم، صفر، ربيع الأول، ربيع الآخر/الثاني، جمادى
  الأولى/الأولى، جمادى الآخرة/الأخرة/الثانية، رجب، شعبان، رمضان، شوال،
  ذو القعدة/ذوالقعدة/ذي القعدة، ذو الحجة/ذوالحجة/ذي الحجة — with optional
  definite article (الرمضان) accepted.
- **Gregorian (12 months × 2 naming families):** يناير/كانون الثاني،
  فبراير/شباط، مارس/آذار، أبريل/نيسان، مايو/أيار، يونيو/حزيران،
  يوليو/تموز، أغسطس/آب، سبتمبر/أيلول، أكتوبر/تشرين الأول،
  نوفمبر/تشرين الثاني، ديسمبر/كانون الأول.
- **Digits:** Western `0-9` and Arabic-Indic `٠-٩` everywhere, freely mixed.

## 4. The result objects

### `DateResult`

| Field / property | Meaning |
|---|---|
| `dates` | `List[DateSpan]`, sorted by `start` offset |
| `date_count` | total number of date mentions |
| `hijri_count`, `gregorian_count`, `numeric_count` | per-kind counts |
| `calendars` | sorted unique kinds, e.g. `['gregorian', 'hijri', 'numeric']` |
| `years` | sorted unique specified years |
| `iso_dates` | every non-empty `gregorian_iso`, in position order |
| `word_count` | word count of the analyzed text |
| `to_dict()` / `to_json()` | JSON-safe payload (ensure_ascii off by default) |

### `DateSpan`

| Field | Meaning |
|---|---|
| `raw` | the matched substring exactly as written |
| `kind` | `hijri` / `gregorian` / `numeric` |
| `day`, `month`, `year` | normalized integer parts (`year` may be `None`) |
| `month_name` | canonical Arabic month name (`""` for numeric dates) |
| `gregorian_iso` | Gregorian ISO date — the input itself, or the converted Hijri |
| `hijri_iso` | Hijri ISO date — the input itself, or the converted Gregorian |
| `note` | assumptions and caveats, `""` when none beyond the tabular caveat |
| `start`, `end` | character offsets; `text[start:end] == raw` |

```python
>>> from aranorm.analysis.date_analyzer import analyze_dates
>>> result = analyze_dates("نشر التقرير في ٩ ديسمبر ٢٠٢٦.")
>>> span = result.dates[0]
>>> span.raw
'٩ ديسمبر ٢٠٢٦'
>>> span.kind, span.day, span.month, span.year
('gregorian', 9, 12, 2026)
>>> span.month_name
'ديسمبر'
>>> span.gregorian_iso
'2026-12-09'
>>> span.hijri_iso
'1448-06-28'
>>> span.note
'tabular conversion ±1 day'
>>> span.start, span.end
(15, 28)
```

## 5. Hijri↔Gregorian conversion

The conversion functions are public and usable on their own:

```python
>>> from aranorm.analysis.date_analyzer import hijri_to_gregorian, gregorian_to_hijri
>>> hijri_to_gregorian(1448, 9, 1)
datetime.date(2027, 2, 8)
>>> gregorian_to_hijri(2027, 2, 8)
(1448, 9, 1)
```

**Algorithm.** Tabular civil Islamic calendar (Kuwaiti algorithm) over
Julian Day Numbers — pure integer arithmetic, no dependencies, no
`hijri-converter` requirement. Round trips are exact:

```python
>>> from aranorm.analysis.date_analyzer import hijri_to_gregorian, gregorian_to_hijri
>>> g = hijri_to_gregorian(1447, 9, 15)   # mid-Ramadan 1447
>>> gregorian_to_hijri(g.year, g.month, g.day)
(1447, 9, 15)
```

**Windows.** Hijri years 1300–1500 AH (≈ 1882–2127 CE) and Gregorian years
1900–2100. Outside the window the function returns `None` instead of a
silently wrong answer:

```python
>>> hijri_to_gregorian(1600, 1, 1) is None
True
>>> gregorian_to_hijri(1850, 1, 1) is None
True
```

**Accuracy.** Against published Umm al-Qura dates for 1447–1448 AH
(1 Muharram 1447, 1 Ramadan 1447, 1 Shawwal 1447, 10 Dhu al-Hijja 1447,
1 Ramadan 1448) the tabular result stays within **±1 day**. The test suite
locks these anchors in `tests/test_date_analyzer.py`.

## 6. CLI usage

```text
aranorm dates [text?] [-f FILE] [--json]
```

- positional text, `--file/-f` (full content), or stdin;
- human mode: counts by kind, years, one line per date with both ISO forms
  and the note;
- `--json`: the full `DateResult.to_dict()` payload.

```console
$ aranorm dates "نُشر التقرير في ٩ كانون الأول ٢٠٢٦." --json
{
  "date_count": 1,
  "hijri_count": 0,
  "gregorian_count": 1,
  "numeric_count": 0,
  "calendars": [
    "gregorian"
  ],
  "years": [
    2026
  ],
  "word_count": 7,
  "dates": [
    {
      "raw": "٩ كانون الأول ٢٠٢٦",
      "kind": "gregorian",
      "day": 9,
      "month": 12,
      "year": 2026,
      "month_name": "كانون الأول",
      "gregorian_iso": "2026-12-09",
      "hijri_iso": "1448-06-28",
      "note": "tabular conversion ±1 day",
      "start": 16,
      "end": 34
    }
  ]
}
```

## 7. Edge cases & guarantees

- **Ambiguous numeric triplets.** A leading 3–4 digit component is read as
  the year (`2026-12-09`); otherwise day-first is assumed (`05/01/2027`)
  and the note says so. Triplets where every part has ≤ 2 digits
  (`15/3/26`) additionally get the two-digit-year pivot note
  (`26 → 2026`).
- **Version numbers are not dates.** `1.2.0` fails the two-digit-year rule
  and IP-style triplets (`192.168.10`) fail month validation — both return
  zero dates.
- **Unspecified years.** `10 نوفمبر` or `3 شعبان` still count as date
  mentions with `year=None`; ISO conversion is skipped and the note says
  `year unspecified`.
- **Impossible Gregorian days.** `31 فبراير 2026` is reported as a span
  with `gregorian_iso=None` and the note `invalid Gregorian day for month`.
- **Leap years.** `29 فبراير 2028` converts normally; `2026-02-29` (not a
  leap year) is flagged invalid.
- **Hijri day 30 in a 29-day month.** The tabular month length rolls the
  conversion to the next month's first day, and the note says so explicitly
  (`day 30 not present in tabular month — maps to next month start`).
- **Offsets always align.** `text[span.start:span.end] == span.raw` holds
  for every span, verified by tests.
- **Empty input.** `analyze_dates("")` and whitespace-only input return a
  zero-count result with `word_count=0`; no exception is raised.
- **Determinism.** Same input, same output — no randomness, no locale
  dependence.

## 8. Recipes

### Normalize every date in a corpus file to ISO

```python
>>> from aranorm.analysis.date_analyzer import analyze_dates
>>> text = "المؤتمر في 10 شباط 2027، والعقد ينتهي 2027-02-10، أي ٢١ شعبان ١٤٤٨هـ."
>>> result = analyze_dates(text)
>>> result.date_count
3
>>> result.years
[1448, 2027]
>>> for d in result.dates:
...     print(d.kind, "|", d.raw, "|", d.gregorian_iso, "|", d.hijri_iso)
gregorian | 10 شباط 2027 | 2027-02-10 | 1448-09-03
numeric | 2027-02-10 | 2027-02-10 | 1448-09-03
hijri | ٢١ شعبان ١٤٤٨هـ | 2027-01-30 | 1448-08-21
```

### Batch analysis

```python
>>> from aranorm.analysis.date_analyzer import DateAnalyzer
>>> analyzer = DateAnalyzer()
>>> results = analyzer.analyze_batch(["الموعد 2026-12-09.", "بدون تواريخ هنا."])
>>> [r.date_count for r in results]
[1, 0]
```

### Feed a database with canonical dates

```python
>>> from aranorm.analysis.date_analyzer import analyze_dates
>>> rows = analyze_dates("بدأ رمضان في ١ رمضان ١٤٤٧هـ.").iso_dates
>>> rows
['2026-02-18']
```

## 9. FAQ

**Is the Hijri conversion astronomical?**
No — it is the deterministic tabular civil calendar (Kuwaiti algorithm).
Observed calendars (Umm al-Qura, local moon sighting) may differ by ±1 day,
and every converted value says so in its note.

**Why is a Hijri date sometimes returned with no ISO value?**
Either the year was not written (`year unspecified`) or the Hijri year is
outside the 1300–1500 AH conversion window.

**Does it detect dates without a day, like "شعبان ١٤٤٧"?**
No — a date mention needs day + month at minimum. This keeps precision
high: bare month names (رمضان كريم، رجب) are very common in Arabic prose
without any date meaning.

**Does it handle time-of-day expressions?**
No — clock times, period words (اليوم، غداً)، and relative frames live in
the `numbers` analyzer (`time_expression` category). `dates` is strictly
calendar dates.

**Is it Python 3.9 compatible?**
Yes — the analyzer is dependency-free and uses no 3.10+ APIs.

---

*Verified against AraNorm 1.19.0 — all examples above were executed on the
shipped package.*
