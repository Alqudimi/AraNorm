# One-call corpus dates — `corpus_dates()`

**Since 1.68.0** · zero dependencies · deterministic · zero drift with `dates()` / `analyze_dates()`

## Contents

- [1. Why a corpus temporal-coverage surface](#1-why-a-corpus-temporal-coverage-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the dates surface](#4-zero-drift-with-the-dates-surface)
- [5. Calendar semantics, ties and the unevidenced honesty rule](#5-calendar-semantics-ties-and-the-unevidenced-honesty-rule)
- [6. corpus_dates() vs dates() vs timeline() vs corpus_roots()](#6-corpus_dates-vs-dates-vs-timeline-vs-corpus_roots)
- [7. Validation and empty input](#7-validation-and-empty-input)
- [8. JSON serialization](#8-json-serialization)
- [9. CLI session](#9-cli-session)
- [10. Recipes](#10-recipes)
- [11. Notes for AI agents](#11-notes-for-ai-agents)
- [12. FAQ](#12-faq)

## 1. Why a corpus temporal-coverage surface

The signals toolkit has always answered the single-document question —
`dates(text)` returns the deterministic calendar-date report of **one**
Arabic document (the Hijri / Gregorian / numeric spans with their
offsets, ISO conversions and per-kind counts). But every newsroom,
fact-checking desk and digital-humanities pipeline asks the
**collection** question, and until now you had to hand-roll it:

> *which documents carry calendar dates, which calendars the corpus
> leans on (Hijri / Gregorian / bare numeric), which years dominate
> the coverage window, and which documents are date-free?*

`corpus_dates(texts)` answers it in **one call** over the exact
default `DateAnalyzer` engine: per-document verdicts with zero drift,
plus the corpus aggregates the single-text surface never computed as
one report — the corpus-wide `total_dates` over `docs_with_dates`,
the mean `date_count` with its population spread over the documents
with evidence, the aggregated `calendar_distribution`, the
`dominant_years` table ranked by corpus-wide occurrence, the corpus
temporal window (`earliest_year` / `latest_year`), the most-dated /
least-dated triage entry points, the honest evidenced / unevidenced
split and deterministic recommendations.

## 2. Quick start

```python
from aranorm import corpus_dates

texts = [
    "غادر يوم 15/3/2024 إلى الرياض، وعاد في 20 مارس 2024 بعد أسبوع.",
    "العلم نور والعمل ثمرة النجاح.",
    "بدايةً في 1445/9/10 هـ تُفتح التسجيلات، وتنتهي في 30 أبريل 2024.",
]

report = corpus_dates(texts)             # one call over the whole collection
report.texts_count                       # 3
(report.evidenced, report.unevidenced)   # (3, 0)
report.total_dates                       # 4 dates across the corpus
report.docs_with_dates                   # 2 documents carry them
report.mean_date_count                   # 1.3333 — mean over the documents WITH evidence
report.date_count_std                    # 0.9428 — population spread over the same docs
report.calendar_distribution             # {'gregorian': 2, 'numeric': 2}
report.dominant_years                    # [{'year': 2024, 'occurrences': 3}, {'year': 1445, 'occurrences': 1}]
(report.earliest_year, report.latest_year)   # (1445, 2024) — the coverage window
report.most_dated                        # 0 — highest date count (earlier-index ties)
report.least_dated                       # 1 — lowest date count (earlier-index ties)
report.documents[0].date_count           # 2
report.documents[0].calendars            # ['gregorian', 'numeric']
report.documents[0].iso_dates            # ['2024-03-15', '2024-03-20']
```

Every value above was executed on the real engine before being written
here.

## 3. Reading the report

- `documents` — one `DateDoc` per input document, **in input order**,
  each carrying the exact `dates(t)` measurement surface:
  `dates` (the offset-true records — `raw`, `kind`, `day`, `month`,
  `year`, `month_name`, `gregorian_iso`, `hijri_iso`, `note`, `start`,
  `end`), `date_count`, `hijri_count`, `gregorian_count`,
  `numeric_count`, `calendars` (the sorted distinct kinds), `years`
  (the sorted distinct datable years), `iso_dates` (the Gregorian ISO
  stream) and `word_count`, plus a `headline()` helper (the first
  date's raw form for CLI listings), `mixed_calendar()` (True when the
  document carries both Hijri and Gregorian dates) and `to_dict()`.
- `evidenced` / `unevidenced` — the honest split (see section 5).
- `total_dates` — sum of `date_count` over the documents with
  evidence.
- `docs_with_dates` — evidenced documents carrying at least one date.
- `mean_date_count` / `date_count_std` — mean and **population**
  standard deviation over the documents **with evidence**; the
  unevidenced are excluded (their zeros are the engine's blank-input
  defaults, not measurements). An all-unevidenced corpus yields `0.0`.
- `calendar_distribution` — the aggregated per-kind counts
  (`hijri` / `gregorian` / `numeric`) ranked count-descending with
  lexicographic ties; empty when no document carries a date.
- `dominant_years` — the distinct years aggregated across the corpus,
  each entry `{"year": ..., "occurrences": ...}`, ranked
  occurrence-descending with ties resolving to the earlier year,
  capped at `DATE_REPORT_LIMIT == 10`.
- `earliest_year` / `latest_year` — the corpus temporal window over
  every datable year carried by the evidenced documents (`None` when
  no document carries a datable year).
- `most_dated` / `least_dated` — the indices of the highest / lowest
  `date_count` documents among the evidenced; ties resolve to the
  **earlier index**; `None` when no document carries evidence.
- `recommendations` — deterministic, actionable next steps.
- `summary()` — a one-line verdict; `to_dict()` / `to_json()` for
  serialization.

## 4. Zero drift with the dates surface

The corpus engine runs the **exact default** `DateAnalyzer` — the same
analyzer behind the public `dates()` — and every carried per-document
field is field-identical to `dates(t)`:

```python
from aranorm import corpus_dates, dates

text = "غادر يوم 15/3/2024 إلى الرياض، وعاد في 20 مارس 2024 بعد أسبوع."
single = dates(text).to_dict()
doc = corpus_dates([text]).documents[0].to_dict()
assert doc["date_count"] == single["date_count"] == 2
assert doc["calendars"] == single["calendars"] == ["gregorian", "numeric"]
assert doc["iso_dates"] == single["iso_dates"] == ["2024-03-15", "2024-03-20"]
assert doc["years"] == single["years"] == [2024]
```

`DateResult` carries no echoed text, so the whole measurement surface
transfers into the report — the date records stay offset-true:
`text[span.start:span.end] == span.raw` for every carried span.

## 5. Calendar semantics, ties and the unevidenced honesty rule

**The evidence gate is engine-native.** The extractor short-circuits
blank documents — empty or whitespace-only (`""`, `"   "`). A blank
document is covered by `unevidenced`: its zeros are the engine's
blank-input defaults, **never a measurement**. Every non-blank
document IS measured — a `date_count` of zero is a real zero reading
(a date-free document).

**Calendar kinds.** The engine detects three kinds: `gregorian` (a
Gregorian month name, e.g. `20 مارس 2024`), `hijri` (a Hijri month
name, e.g. `10 رمضان 1445هـ`) and `numeric` (bare numeric forms like
`15/3/2024` — including `1445/9/10` even when followed by `هـ`, which
stays numeric; the month-name forms are what flip the kind). Each
Gregorian-kind record additionally carries the tabular Hijri
conversion (`hijri_iso`) with the engine's `±1 day` note.

**Tie rule.** The triage scan walks documents in input order and only
replaces the running best on a strictly better value — so equal date
counts keep the **earlier index** for both `most_dated` and
`least_dated`.

**Recommendations** (all deterministic):

- no evidenced documents → verify with `dates()` individually;
- some unevidenced documents → review them individually with `dates()`;
- a document carrying **3+ dates** (`HEAVY_DATE_DOC_THRESHOLD`) routes
  to the fact-check / timeline review — its spans carry the offsets
  and the ISO conversions;
- the corpus' dominant calendar kind is named — route the calendar
  audit there first;
- a year appearing **3+ times** corpus-wide routes to a
  temporal-scope policy decision (is the retrospective coverage
  intended?);
- a **date-free corpus** gets a confirmation note ("keep `dates()` in
  the pipeline for future intakes");
- documents **mixing Hijri and Gregorian dates in the same document**
  route to a conversion-alignment audit — the engine's
  `gregorian_iso`/`hijri_iso` fields carry a ±1-day tabular-conversion
  note.

## 6. corpus_dates() vs dates() vs timeline() vs corpus_roots()

| Surface | Question | Scope |
| --- | --- | --- |
| `dates(text)` | one document's calendar dates with offsets | single text |
| `corpus_dates(texts)` | which documents are dated, calendar mix, dominant years, coverage window | collection |
| `timeline(texts)` | when each document was written (relative aging) | collection |
| `corpus_roots(texts)` | derivational vocabulary texture | collection |

`corpus_dates()` measures the **calendar evidence** (explicit dates,
not document age): `timeline()` orders documents by their detected
timestamps; `corpus_dates()` audits which calendar systems the corpus
leans on and which years dominate the coverage window — the two
surfaces answer different questions and read well together.

## 7. Validation and empty input

```python
from aranorm import corpus_dates
from aranorm.exceptions import InvalidTextError

corpus_dates("غادر يوم 15/3/2024")   # InvalidTextError — a bare str is rejected (pass [text])
corpus_dates(["نص", 42])             # InvalidTextError: document at index 1 is int, expected str
corpus_dates([])                     # valid: empty report, summary() == "Empty corpus."
corpus_dates(t for t in texts)       # generators/file lines are fine
```

The validation contract matches `batch()`, `dedupe()`, `search()`,
`cluster()`, `corpus_topics()`, `timeline()`, `corpus_sentiment()`,
`corpus_emotions()`, `corpus_entities()`, `corpus_readability()`,
`corpus_dialects()`, `corpus_style()`, `corpus_keywords()`,
`corpus_complexity()`, `corpus_quality()`, `corpus_summarize()`,
`corpus_spelling()`, `corpus_fillers()`, `corpus_loanwords()`,
`corpus_roots()`, `corpus_idioms()` and `corpus_figurative()`.

## 8. JSON serialization

`to_dict()` returns a plain JSON-serializable dictionary; `to_json()`
serializes with `ensure_ascii=False, indent=2` (Arabic stays
readable). The same corpus produces **byte-identical** JSON in every
process (verified across three `PYTHONHASHSEED` values) — documents
keep input order and every ranking carries an explicit tie rule.

```python
from aranorm import corpus_dates

texts = [
    "غادر يوم 15/3/2024 إلى الرياض، وعاد في 20 مارس 2024 بعد أسبوع.",
    "العلم نور والعمل ثمرة النجاح.",
    "بدايةً في 1445/9/10 هـ تُفتح التسجيلات، وتنتهي في 30 أبريل 2024.",
]
payload = corpus_dates(texts).to_dict()
payload["texts_count"]           # 3
payload["evidenced"]             # 3
payload["total_dates"]           # 4
payload["calendar_distribution"] # {'gregorian': 2, 'numeric': 2}
payload["dominant_years"]        # [{'year': 2024, 'occurrences': 3}, {'year': 1445, 'occurrences': 1}]
payload["documents"][0]          # {'index': 0, 'dates': [...], 'date_count': 2,
                                 #  'hijri_count': 0, 'gregorian_count': 1, 'numeric_count': 1,
                                 #  'calendars': ['gregorian', 'numeric'], 'years': [2024],
                                 #  'iso_dates': ['2024-03-15', '2024-03-20'], 'word_count': 12}
```

## 9. CLI session

```console
$ cat texts.txt
غادر يوم 15/3/2024 إلى الرياض، وعاد في 20 مارس 2024 بعد أسبوع.
العلم نور والعمل ثمرة النجاح.
بدايةً في 1445/9/10 هـ تُفتح التسجيلات، وتنتهي في 30 أبريل 2024.

$ aranorm datesreport -f texts.txt
Documents        : 3
Date load        : 4 date(s) over 2 document(s) — mean 1.3333 (spread 0.9428)
Coverage window  : 1445–2024
Triage entry     : most dated #0 / least dated #1
Dominant years   : 2024 (×3), 1445 (×1)
Calendars        : gregorian=2, numeric=2
Evidenced        : 3 + 0 without date evidence
Documents        :
  #0 — 2 date(s), calendars: gregorian, numeric: 15/3/2024
  #1 — 0 date(s), calendars: -: -
  #2 — 2 date(s), calendars: gregorian, numeric: 1445/9/10
Recommendations  :
  - The corpus leans on gregorian dates (2 occurrence(s)) — route the calendar audit there first.
  - Year 2024 appears 3 time(s) across the corpus — if the coverage is retrospective, decide a temporal-scope policy before re-ingesting.
Summary          : Dates: 3 text(s) — 3 with date evidence + 0 without; 4 date(s) over 2 document(s); coverage window 1445–2024; most dated at index 0.

$ aranorm datesreport -f texts.txt --json   # full DateCorpusReport.to_dict() payload + "texts" echo
```

The CLI routes through the `corpus_dates()` one-call surface — zero
drift; blank input lines are skipped.

## 10. Recipes

**Newsroom intake audit** — run `corpus_dates()` first: the
`calendar_distribution` tells you whether the desk writes in Hijri,
Gregorian or a mixed convention; `dominant_years` names the coverage
window before you commit a retrospective edition.

**Fact-check routing** — `most_dated` is where the checkable claims
cluster: 3+ explicit dates in one document is the engine's
data-heavy gate. Pull the document's `dates` records — each carries
`raw`, both ISO conversions and the exact offsets.

**Calendar-conversion audit** — `documents[i].mixed_calendar()`
flags every document that mixes Hijri and Gregorian dates; verify
those against a civil calendar before contractual use, because the
built-in conversion is tabular (±1 day).

**Digital-humanities coverage window** —
`(earliest_year, latest_year)` is the corpus' temporal span in one
pair; a suspiciously narrow window (one dominant year with 3+
occurrences) means the collection is event-centered, not longitudinal.

## 11. Notes for AI agents

- One call: `corpus_dates(texts)` where `texts` is any iterable of
  `str` (list, generator, file lines). A bare `str` raises
  `InvalidTextError` — pass `[text]`.
- Zero drift with `dates()`: every carried per-document field is
  field-identical to `dates(t)` (`DateResult` has no echoed text, so
  the whole measurement surface transfers).
- Empty corpus is valid: `texts_count == 0`, `most_dated is None`,
  `summary() == "Empty corpus."`.
- `unevidenced` documents are **without date evidence** —
  empty/whitespace-only — never a measurement; a `date_count` of zero
  on a non-blank document is a real zero reading.
- `mean_*` aggregates are computed over the documents **with
  evidence**; population spreads; rounded to 4 decimals.
- `dominant_years` is capped at 10 entries; ties resolve to the
  earlier year.
- Triage tie rule: earlier input index wins.
- Deterministic: byte-identical JSON per corpus in every process; no
  models, no network, no randomness.
- CLI: `aranorm datesreport -f FILE [--json]` — same surface, zero
  drift.
- Machine-readable capability manifest: `aranorm capabilities --json`
  carries a dedicated `corpus_dates` section (engines, defaults,
  method, per-document fields, aggregates).

## 12. FAQ

**Q: How is this different from `dates()`?**
`dates(text)` profiles one document. `corpus_dates(texts)` runs the
same engine over the whole collection and adds what a single report
cannot carry: the corpus-wide date load, the calendar mix, the
dominant years with the coverage window, the most-dated/least-dated
triage and deterministic recommendations.

**Q: Why is my empty document "unevidenced" but my date-free article
"evidenced with 0"?**
The extractor short-circuits blank documents (empty or
whitespace-only) — the corpus report honestly files them as *without
date evidence* instead of presenting the engine's blank-input default
as a measurement. A non-blank document IS measured: zero dates found
is a real zero reading.

**Q: Why does `1445/9/10 هـ` read `numeric` and not `hijri`?**
The extractor's kind assignment keys on month names: `hijri` fires on
Hijri month names (`10 رمضان 1445هـ`), `gregorian` on Gregorian month
names (`20 مارس 2024`); bare numeric forms stay `numeric` — the same
contract the single-text surface applies. The `calendars` view and
`calendar_distribution` carry exactly what the engine detected.

**Q: Is the Hijri conversion exact?**
It is the engine's tabular conversion, and each converted record
carries the `note: "tabular conversion ±1 day"`. For contractual or
religious-critical use, verify against a civil calendar — the
mixed-calendar recommendation exists precisely for that audit.

**Q: Two documents have the same date count — who wins the triage?**
The earlier input index (the scan only replaces on a strictly better
value).

**Q: Does it need models or network access?**
No — rule-based and fully deterministic, like every AraNorm analyzer.
