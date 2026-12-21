# One-call corpus temporal timeline — `timeline()`

> **Since 1.53.0.** One call that answers the temporal question every news archive, ticketing queue and RAG-routing pipeline asks about an incoming collection: **which time period does each document come from, what span does the corpus cover, and which documents carry no date evidence at all?**

The surface reuses the exact engine the date toolkit has always exposed — `DateAnalyzer` with its Hijri, Gregorian and numeric patterns — with **zero drift**: the per-document evidence inside the report is field-identical to `analyze_dates(text)` for every document. On top of that evidence it adds the corpus aggregates the toolkit never computed as one report: the chronological year and month distributions, the earliest / latest Gregorian ISO span, the peak year, and the honest dated / undated split.

## Contents

- [1. Why a corpus timeline surface](#1-why-a-corpus-timeline-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the date toolkit](#4-zero-drift-with-the-date-toolkit)
- [5. Peak year, ties and the undated honesty rule](#5-peak-year-ties-and-the-undated-honesty-rule)
- [6. timeline() vs dates() vs corpus_topics() vs cluster()](#6-timeline-vs-dates-vs-corpus_topics-vs-cluster)
- [7. Validation and empty input](#7-validation-and-empty-input)
- [8. JSON serialization](#8-json-serialization)
- [9. CLI session](#9-cli-session)
- [10. Recipes](#10-recipes)
- [11. Notes for AI agents](#11-notes-for-ai-agents)
- [12. FAQ](#12-faq)

## 1. Why a corpus timeline surface

The date toolkit (`dates()`, `analyze_dates()`, `DateAnalyzer.analyze_batch()`) answers one question per **single text**: *which calendar dates does this text contain?* It never computed anything about the **collection**. Yet every archive-ingestion pipeline needs the corpus-level answer in one deterministic report:

- What time period does this collection cover (earliest → latest)?
- Which years and months carry the most dated content (where should retrieval focus)?
- Which documents carry **no date evidence at all** (the honest split)?

`timeline(texts)` computes all three layers in one call — per-document evidence, corpus distributions and a deterministic routing recommendation list — with no models, no network and no randomness.

## 2. Quick start

```python
from aranorm import timeline

corpus = [
    "أعلنت الوزارة في 15 مارس 2024 عن خطة جديدة للطاقة المتجددة",
    "وصل الحجاج في 10 محرم 1446هـ إلى المدينة المنورة",
    "أقيم المؤتمر في 2023/11/02 بحضور رسمي واسع",
    "انطلقت البطولة يوم 5 يناير 2025 على الملاعب المحلية",
    "نشر التقرير السنوي في 2024/06/18 بعد مراجعة شاملة",
    "شكراً لكم على المتابعة",
]

report = timeline(corpus)
report.texts_count          # 6
report.total_dates          # 5
report.year_counts          # {'1446': 1, '2023': 1, '2024': 2, '2025': 1}
report.month_counts         # {'2023-11': 1, '2024-03': 1, '2024-06': 1, '2024-07': 1, '2025-01': 1}
report.earliest             # '2023-11-02'
report.latest               # '2025-01-05'
report.peak_year            # '2024'
report.peak_count           # 2
report.dated, report.undated  # (5, 1)
report.summary()
# 'Timeline: 6 text(s) — 5 date(s) across 4 year(s), spanning 2023-11-02 to 2025-01-05; peak year 2024 (2); 5 dated + 1 without date evidence.'
```

Every value above is captured from a real execution on 1.53.0.

## 3. Reading the report

| Attribute | Meaning |
| --- | --- |
| `texts_count` | Number of documents in the input |
| `documents` | One `TimelineDoc` per document, in input order |
| `total_dates` | Calendar-date **instances** found across the corpus (a document mentioning two dates contributes two) |
| `year_counts` | `"YYYY" -> date-instance count`, keys in **ascending chronological order** |
| `month_counts` | `"YYYY-MM" -> date-instance count` from Gregorian ISO dates, keys ascending |
| `earliest` / `latest` | Earliest / latest Gregorian ISO date found (`None` when none resolves) |
| `peak_year` / `peak_count` | The year carrying the most date instances; ties resolve to the **earlier year** |
| `dated` / `undated` | Documents with ≥1 detected date vs documents with zero date evidence |
| `recommendations` | Deterministic, actionable next steps |

Each `TimelineDoc` carries: `index`, `date_count`, `hijri_count`, `gregorian_count`, `numeric_count`, `calendars` (sorted distinct kinds), `years` (sorted distinct resolvable years) and `iso_dates` (Gregorian ISO strings in found order).

**One calendar, two views.** The Hijri date in document #1 votes its **own calendar year** (`1446`) in `year_counts`, while its Gregorian ISO conversion (`2024-07-17`) feeds `month_counts`, `earliest`/`latest` and the span. The report never silently converts a Hijri year into a Gregorian one — each layer states its own basis.

```python
report.year_counts["1446"]      # 1 — the Hijri year itself
report.month_counts["2024-07"]  # 1 — the Gregorian ISO conversion
report.documents[1].years       # [1446]
report.documents[1].iso_dates   # ['2024-07-17']
```

## 4. Zero drift with the date toolkit

The surface routes every document through the exact default `DateAnalyzer` engine — the same engine behind `analyze_dates()` and the `dates` CLI command. The per-document fields are **field-identical** to the toolkit's output:

```python
from aranorm import timeline, analyze_dates

text = corpus[1]
doc = timeline(corpus).documents[1]
engine = analyze_dates(text)
doc.date_count == engine.date_count      # True
doc.years == engine.years                # True
doc.iso_dates == engine.iso_dates        # True
doc.calendars == engine.calendars        # True
```

Zero drift is regression-locked in the test suite (`tests/test_timeline.py::TestTimelineZeroDrift`).

## 5. Peak year, ties and the undated honesty rule

**Tie rule.** When two years carry the same instance count, `peak_year` resolves to the **earlier year** — the distributions are built in ascending chronological order and the scan keeps the first maximum:

```python
tie = timeline([
    "بدأ العمل في 2024/01/05",
    "أُغلق المشروع في 2024/12/20",
    "اجتمع الفريق في 2023/06/01",
    "عاد المسار في 2023/07/15",
])
tie.year_counts   # {'2023': 2, '2024': 2}
tie.peak_year     # '2023'
tie.peak_count    # 2
```

**Instance counting.** `year_counts` counts date *instances*, not documents. One document that mentions 2024 twice votes twice:

```python
one = timeline(["بدأ في 2024/01/05 وأنتهى في 2024/12/20"])
one.year_counts     # {'2024': 2}
one.total_dates     # 2
one.documents[0].years  # [2024] — distinct per document
```

**Honest undated split.** A document with zero detected dates is reported as *without date evidence* — never invented, never defaulted to the corpus mean:

```python
report.undated  # 1 — document #5 ("شكراً لكم على المتابعة") carries no date evidence
```

The recommendations route the next step deterministically:

```python
timeline(corpus).recommendations
# ['1 document(s) carry no date evidence — review them individually with analyze_dates().',
#  'Wide temporal span (1446-2025) — bucket documents by year from year_counts, drill into months with month_counts, or group same-period documents with cluster().']
```

A single-period corpus gets the opposite routing:

```python
sp = timeline([corpus[0], corpus[4], corpus[5]])
sp.summary()
# 'Timeline: 3 text(s) — 2 date(s) across 1 year(s), spanning 2024-03-15 to 2024-06-18; peak year 2024 (2); 2 dated + 1 without date evidence.'
sp.recommendations
# ['1 document(s) carry no date evidence — review them individually with analyze_dates().',
#  'The whole corpus sits in one year (2024) — route it as a single-period collection or diversify the corpus.']
```

And a corpus whose dates carry no resolvable year (month-name only) is reported as such, not dropped:

```python
m = timeline(["الاجتماع يوم 15 مارس"])
m.total_dates   # 1
m.year_counts   # {}
m.summary()
# 'Timeline: 1 text(s) — 1 date(s) found but no resolvable year; 1 dated + 0 without date evidence.'
```

## 6. timeline() vs dates() vs corpus_topics() vs cluster()

| Surface | Question | Scope |
| --- | --- | --- |
| `dates()` / `analyze_dates()` | Which calendar dates does this text contain? | one text |
| **`timeline()`** | Which period does each document come from, what does the corpus span, who is undated? | whole collection |
| `corpus_topics()` | What is every document about, what does the corpus lean towards? | whole collection |
| `cluster()` | Which distinct groups does this collection fall into? | whole collection |
| `search()` | Which documents match this query, best first? | collection + query |

The surfaces compose: `corpus_topics()` routes by **subject**, `timeline()` routes by **time**, `cluster()` routes by **vocabulary**, `search()` ranks inside the route.

## 7. Validation and empty input

The validation contract is identical to `batch()`, `dedupe()`, `search()`, `cluster()` and `corpus_topics()`:

```python
timeline([])            # valid — empty report, summary() == 'Empty corpus.'
timeline(iter([]))      # generators accepted
timeline("نص واحد")     # InvalidTextError: timeline() expects an iterable of str documents, got a single str
timeline(["نص", 5])     # InvalidTextError: document at index 1 is int, expected str
```

```python
empty = timeline([])
empty.texts_count       # 0
empty.year_counts       # {}
empty.peak_year         # None
empty.recommendations   # []
empty.summary()         # 'Empty corpus.'
```

## 8. JSON serialization

`to_dict()` returns a plain JSON-serializable mapping; `to_json()` is byte-identical per corpus across processes (regression-locked under three `PYTHONHASHSEED` values):

```python
import json
payload = json.loads(timeline(corpus).to_json())
sorted(payload)
# ['dated', 'documents', 'earliest', 'latest', 'month_counts', 'peak_count',
#  'peak_year', 'recommendations', 'texts_count', 'total_dates', 'undated', 'year_counts']
payload["peak_year"] == timeline(corpus).peak_year   # True
```

## 9. CLI session

```console
$ cat corpus.txt
أعلنت الوزارة في 15 مارس 2024 عن خطة جديدة للطاقة المتجددة
وصل الحجاج في 10 محرم 1446هـ إلى المدينة المنورة
أقيم المؤتمر في 2023/11/02 بحضور رسمي واسع
انطلقت البطولة يوم 5 يناير 2025 على الملاعب المحلية
نشر التقرير السنوي في 2024/06/18 بعد مراجعة شاملة
شكراً لكم على المتابعة

$ aranorm timeline -f corpus.txt
Documents        : 6
Total dates      : 5 (5 dated + 1 without date evidence)
Span             : 2023-11-02 to 2025-01-05
Peak year        : 2024 (2 date(s))
Year counts      :
  1446: 1
  2023: 1
  2024: 2
  2025: 1
Month counts     :
  2023-11: 1
  2024-03: 1
  2024-06: 1
  2024-07: 1
  2025-01: 1
Documents        :
  #0 — 1 date(s) years: [2024] iso: [2024-03-15]
  #1 — 1 date(s) years: [1446] iso: [2024-07-17]
  #2 — 1 date(s) years: [2023] iso: [2023-11-02]
  #3 — 1 date(s) years: [2025] iso: [2025-01-05]
  #4 — 1 date(s) years: [2024] iso: [2024-06-18]
  #5 — 0 date(s) years: - iso: [no date evidence]
Recommendations  :
  - 1 document(s) carry no date evidence — review them individually with analyze_dates().
  - Wide temporal span (1446-2025) — bucket documents by year from year_counts, drill into months with month_counts, or group same-period documents with cluster().
Summary          : Timeline: 6 text(s) — 5 date(s) across 4 year(s), spanning 2023-11-02 to 2025-01-05; peak year 2024 (2); 5 dated + 1 without date evidence.
```

`--json` prints the full payload plus a `"texts"` echo of the input documents (zero drift with the API). A missing file exits 1 with the reason on stderr; blank lines are skipped.

## 10. Recipes

**Time-routed RAG.** Bucket the corpus by year from the timeline, then rank inside each period with `search()`:

```python
from aranorm import timeline, search

report = timeline(corpus)
by_year = {}
for doc, text in zip(report.documents, corpus):
    for iso in doc.iso_dates:
        by_year.setdefault(iso[:4], []).append(text)
sorted(by_year)                      # ['2023', '2024', '2025']

hits = search(by_year["2024"], "خطة الطاقة")
[(h.index, round(h.score, 4)) for h in hits.hits]   # [(0, 0.9079)]
hits.matched_docs                    # 1
```

**Quality gate before ingestion.** A high `undated` share signals metadata-poor documents — review them with `analyze_dates()` or enrich them before indexing.

**Subject × time matrix.** Combine `corpus_topics()` and `timeline()` to answer "what was written about *sport* in *2024*?" without any external model.

## 11. Notes for AI agents

- Import once: `from aranorm import timeline` — one call over any iterable of `str` documents (list, generator, file lines).
- Zero drift: the per-document fields equal `analyze_dates(doc)` field-for-field; do not re-implement aggregation on top of `analyze_dates` loops — the corpus aggregates (`year_counts`, `month_counts`, `earliest`/`latest`, `peak_year`, `dated`/`undated`) are already computed deterministically.
- Distributions are dictionaries in ascending chronological order; JSON keys are strings (`"2024"`), and Hijri dates vote their own year in `year_counts` while `month_counts`/`earliest`/`latest` use the Gregorian ISO.
- `peak_year is None` means either an empty corpus or no resolvable year — check `texts_count` and `total_dates` before interpreting.
- `InvalidTextError` for a bare `str` (pass a one-element list) or non-`str` members (the error names the index).
- Empty iterables are valid and produce the honest zero report; there is no exception to catch around empty input.
- `report.summary()` is a one-line deterministic description safe for logs and agent traces.
- The CLI command `aranorm timeline -f FILE [--json]` routes through the same surface — JSON output equals `to_dict()` plus the `"texts"` echo.

## 12. FAQ

**Does timeline() convert Hijri years to Gregorian in the distributions?**
No. `year_counts` counts each date's own calendar year (a Hijri date contributes its Hijri year, e.g. `1446`); `month_counts`, `earliest` and `latest` use the Gregorian ISO conversions. Both layers are reported side by side.

**What counts toward peak_year — documents or dates?**
Date instances. A document mentioning two dates in 2024 votes twice in `year_counts`, while its `TimelineDoc.years` lists each year once.

**Why is a date with no year (like "15 مارس") missing from the distributions?**
It is still counted in `total_dates` and shown as date evidence for its document; it simply has no year bucket. The summary reports it via the "no resolvable year" variant instead of dropping it.

**Is the report deterministic?**
Yes — no models, no randomness; the same corpus yields byte-identical `to_json()` in every process (regression-locked under three `PYTHONHASHSEED` values).

**How does it differ from batch()?**
`batch()` normalizes and profiles each document (quality, readability, language mix) with no temporal layer; `timeline()` is the corpus-wide temporal view over the exact date engine.
