# One-call signals — `dates()`, `numbers()`, `pronouns()` & `spelling()`

**AraNorm v1.41.0** · `dates()` · `numbers()` · `pronouns()` · `spelling()` · `DateResult` · `DateSpan` · `NumericResult` · `NumericSpan` · `PronounTextResult` · `PronounMention` · `PronounAnalysisResult` · `CliticSegment` · `SpellingCorrection` · `analyze_dates()` · `analyze_numeric()` · `analyze_pronouns()` · `analyze_spelling()` · CLI `aranorm dates` + `aranorm numbers` + `aranorm pronouns` + `aranorm spelling`

Four questions about the **concrete signals** an Arabic text carries — *"ما التواريخ المذكورة، وبأي تقويم؟"* ("which dates appear, in which calendar?"), *"كم عدداً ونسبة ومبلغاً يحويه النص؟"* ("how many numbers, percentages and money amounts?"), *"لمن تشير الضمائر المتصلة؟"* ("who do the attached pronouns point to?") and *"ما الأخطاء الإملائية وكيف تُصحَّح؟"* ("which misspellings, and how do they correct?") — now have one-call answers. Three of the engines have been in AraNorm since the analysis toolkit (`DateAnalyzer`, `NumericAnalyzer`, `SpellingAnalyzer`/`SpellingProcessor` and the four CLI commands); the clitic decomposer has always been there too (`PronounAnalyzer`) — but until 1.41.0 there was no top-level one-call import, and the pronoun engine only decomposed single tokens. The one-call signals surface closes both gaps:

```python
from aranorm import dates, numbers, pronouns, spelling

found = dates(text)
found.date_count       # every calendar date found
found.hijri_count      # 10 رمضان 1445هـ style dates
found.gregorian_count  # 15 مارس 2024 style dates
found.numeric_count    # 2026/01/05 style triplets
found.iso_dates        # every date normalized to a Gregorian ISO string
found.dates            # DateSpan records with offsets

amounts = numbers(text)
amounts.percentage_count    # 25% / ٢٥٪
amounts.currency_count      # مليون ريال style money amounts
amounts.time_count          # الساعة ٣:٣٠ / اليوم / الأسبوع القادم
amounts.digit_system_mix    # western + Arabic-Indic digits side by side
amounts.spans               # NumericSpan records with offsets

mined = pronouns(text)
mined.attached_pronouns  # offset-addressable PronounMention records
mined.pronoun_ratio      # attached-pronoun density 0.0-1.0
mined.by_role            # grammatical role -> count
mined.label              # "pronoun-rich" / "moderate" / "sparse"
mined.tokens             # per-word PronounAnalysisResult decompositions

report = spelling(text)
report.corrected_text        # rule-corrected text
report.corrections           # word -> replacement with category + suggestions
report.correct_ratio         # fraction of words untouched by corrections
report.category_distribution # hamza / waw / alef / typo -> count
```

> **218 named public exports** · deterministic, offline · no models, no
> network, no randomness · same input → same result · typical cost < 1 ms
> for a screenful of text

**One implementation, three entry points, zero drift.** 1.41.0 routes the
`dates`, `numbers` and `spelling` CLI handlers through the new surfaces:
the same engine objects, the same `to_dict()` JSON contract, one place to
fix. The `pronouns` CLI keeps its per-token line semantics on the same
fixed engine.

**A real engine fix ships with the surface.** The clitic decomposer checked
the Arabic character class on the raw token, so any fully-vocalized token
(harakat: `كتابُهم`، `صفحاتِه`) failed `^[\u0621-\u064A...]+$` and was
silently treated as non-Arabic — vocalized text produced zero
decompositions, and the `pronouns` CLI returned "نص غير عربي أو فارغ" for
every diacritic-bearing word. The check now runs on the diacritic-stripped
form, the exact form the segmentation already works on.

**A real engine feature ships with the surface.** Text-level attached-
pronoun mining (`pronouns(text)` / `analyze_pronouns(text)`): the engine
previously only decomposed single tokens; the new view tokenizes the
input, decomposes each Arabic word, and returns offset-addressable
`PronounMention` records plus role statistics and a density label.

## Contents

1. [Why a signals surface](#1-why-a-signals-surface)
2. [Quick start](#2-quick-start)
3. [`dates()` — every calendar date, both calendars](#3-dates--every-calendar-date-both-calendars)
4. [`numbers()` — every numeric expression](#4-numbers--every-numeric-expression)
5. [`pronouns()` — attached-pronoun mining](#5-pronouns--attached-pronoun-mining)
6. [`spelling()` — the rule-corrected report](#6-spelling--the-rule-corrected-report)
7. [The labels and bands](#7-the-labels-and-bands)
8. [Result records and JSON](#8-result-records-and-json)
9. [CLI: the four commands](#9-cli-the-four-commands)
10. [Errors you can get](#10-errors-you-can-get)
11. [Recipes with the rest of the toolkit](#11-recipes-with-the-rest-of-the-toolkit)
12. [For AI agents](#12-for-ai-agents)
13. [FAQ](#13-faq)

---

## 1. Why a signals surface

Entity-level tools tell you what a text *contains*: which days it points
to, how much money moves through it, who owns what inside a single word,
and how badly it is spelled. AraNorm shipped three of these engines as
analyzers and CLI commands long ago, and the clitic decomposer has been
part of the morphology toolkit from the start — but every caller had to
import from `aranorm.analysis.*` and remember four different module paths,
and pronoun mining over a *whole text* simply did not exist. Since 1.41.0
the four verbs are top-level imports, like every other one-call surface in
the library:

```python
from aranorm import dates, numbers, pronouns, spelling
```

All four are rule-based, fully deterministic and offline — no models, no
network, no randomness. Typical cost is sub-millisecond for a screenful of
text.

## 2. Quick start

```python
from aranorm import dates, numbers, pronouns, spelling

# Dates — Hijri + Gregorian + numeric triplets, normalized to ISO:
found = dates("اجتمع الفريق يوم 15 مارس 2024 وسيقدم التقرير في 10 رمضان 1445هـ.")
found.date_count            # 2
found.hijri_count           # 1
found.gregorian_count       # 1
found.years                 # [1445, 2024]
found.iso_dates             # ['2024-03-15', '2024-03-20']
found.dates[0].gregorian_iso    # '2024-03-15'
found.dates[1].kind             # 'hijri'

# Numbers — digits, written numbers, percentages, currency, clock times:
amounts = numbers("حققنا نمواً بنسبة 25% أي ٢٥ بالمئة، والربح 1.5 مليون ريال في الساعة ٣:٣٠")
amounts.percentage_count    # 1
amounts.currency_count      # 1
amounts.digit_system_mix    # True
amounts.numeric_density     # 0.7
amounts.spans[-1].category  # 'time_expression'

# Pronouns — offset-addressable attached-pronoun mining (1.41.0 feature):
mined = pronouns("كتب الطالبُ مقالته وهو يجتهد، وذكر كتابهم في هذا الباب، وقالوا إن كتبتَ فستفوز أنت وإننا نرى أهلَه")
mined.label                 # 'pronoun-rich'
mined.pronoun_count         # 4
mined.pronoun_ratio         # 0.2222
mined.attached_pronouns[0].text     # 'مقالته'
mined.attached_pronouns[0].pronoun  # 'ه'

# Vocalized text works after the 1.41.0 recall fix:
mined = pronouns("كتابُهم مفيدٌ وقرأتُ صفحاتِه كلِّها")
mined.pronoun_count         # 3  (before 1.41.0: 0)

# Spelling — the rule-corrected report:
report = spelling("مسئول الاعلان عن الحدث الاهمية")
report.spelling_issues_found    # 3
report.corrected_text           # 'مسؤول الإعلان عن الحدث الأهمية'
report.correct_ratio            # 0.4
report.category_distribution    # {'typo': 2, 'waw': 1}

# Empty input is valid, not an error:
dates("").date_count        # 0
numbers("").digit_system_mix    # False
pronouns("").label          # 'sparse'
spelling("").spelling_issues_found  # 0
```

Every value above is a real execution output against 1.41.0, captured
before being written here.

## 3. `dates()` — every calendar date, both calendars

`dates(text)` returns a `DateResult` with offset-addressable `DateSpan`
records covering the three script conventions used in real-world Arabic
content:

- **`hijri`** — day + Hijri month name (`رمضان`, `شعبان`, `ذو الحجة` ...)
  with an optional year and the `هـ` / `هجري` marker.
- **`gregorian`** — day + Gregorian month name in Arabic
  (`يناير`/`كانون الثاني`, `مارس`/`آذار` ...) with an optional year.
- **`numeric`** — digit triplets like `2026/12/09`, `09-12-2026`, `١٥/٣/٢٠٢٤`
  in YMD or DMY order (day-first is assumed for ambiguous triplets and
  flagged in the span note).

Every Hijri date is converted to a Gregorian ISO date (and vice versa)
using the deterministic tabular (Kuwaiti-algorithm) civil Islamic calendar —
pure Python, no dependencies. Every converted value carries the ±1 day
tabular caveat in its `note`. Conversion ranges: Hijri years 1300–1500 AH
(≈ 1882–2127 CE) and Gregorian years 1900–2100; outside these the span
keeps its parsed parts but ISO conversion is skipped with an explanatory
note.

```python
found = dates("بدأت الحملة في 2026/01/05 وانتهت في 09-12-2026.")
found.calendars             # ['numeric']
found.dates[0].gregorian_iso    # '2026-01-05'
found.dates[1].gregorian_iso    # '2026-12-09'
found.dates[0].hijri_iso    # '1447-07-16'
```

For every span, `text[span.start:span.end] == span.raw` holds — spans
slice the real source text.

## 4. `numbers()` — every numeric expression

`numbers(text)` returns a `NumericResult` with offset-addressable
`NumericSpan` records across seven expression classes:

| Category | Detection signal |
| --- | --- |
| `western_digits` | `123`, `1,234.56` — Latin digits with grouping/decimal separators |
| `arabic_indic_digits` | `١٢٣`, `١٬٢٣٤٫٥٦` — Arabic-Indic digits |
| `written_numbers` | `ألف`, `خمسمائة`, `مليون ونصف` — Arabic number words |
| `percentage` | `25%`, `٢٥٪` — any digit system plus the percent sign |
| `currency` | money amounts with currency words (ريال، درهم، دولار ...) |
| `time_expression` | clock times (`الساعة ٣:٣٠`), day/period words (`اليوم`, `غداً`), relative frames (`الأسبوع القادم`) |
| `ordinal` | written ordinals (`الأول`, `الثانية`, `العشرون`) and digit-led forms |

`digit_system_mix` is `True` when western and Arabic-Indic digits appear
side by side — a style/quality hint, not an error. `numeric_density` is
numeric expressions per word.

```python
amounts = numbers("حققنا نمواً بنسبة 25% أي ٢٥ بالمئة، والربح 1.5 مليون ريال في الساعة ٣:٣٠")
amounts.western_count       # 2  (25, 1.5)
amounts.arabic_indic_count  # 3  (٢٥, ٣, ٣٠)
amounts.spans[5]            # NumericSpan(text='25%', category='percentage', start=18, end=21)
amounts.spans[6]            # NumericSpan(text='مليون ريال', category='currency', start=47, end=57)
```

## 5. `pronouns()` — attached-pronoun mining

`pronouns(text)` is the 1.41.0 text-level view over the clitic engine.
Arabic words carry subject, object and possession inside a single token —
`كتابهم` = كتاب + هم, `يكتبانه` = ي + كتب + ان + ه. The surface tokenizes
the input, decomposes each Arabic word, and reports:

- **`attached_pronouns`** — offset-addressable `PronounMention` records:
  `text` (the exact word substring), `pronoun` (the attached suffix),
  `role` (grammatical role from the suffix inventory), `stem`,
  `prefixes`, `suffixes`, `start`/`end`.
- **`tokens`** — per-word `PronounAnalysisResult` decompositions (the full
  clitic anatomy, prefixes + stem + suffixes).
- **`pronoun_ratio`** — tokens with an attached pronoun / tokens (0.0-1.0).
- **`by_role`** — grammatical role → count.
- **`label`** — `pronoun-rich` at ratio ≥ 0.15, `moderate` at ≥ 0.05,
  else `sparse`.

```python
mined = pronouns("كتب الطالبُ مقالته وهو يجتهد، وذكر كتابهم في هذا الباب، وقالوا إن كتبتَ فستفوز أنت وإننا نرى أهلَه")
mined.attached_pronouns[0]
# PronounMention(text='مقالته', pronoun='ه', role='ضمير الغائب المفرد المتصل', stem='مقالت', prefixes=[], suffixes=['ه'], start=12, end=18)
mined.attached_pronouns[2]
# PronounMention(text='وإننا', pronoun='نا', role='ضمير المتكلمين الجمع المتصل', stem='إن', prefixes=['و'], suffixes=['نا'], start=83, end=88)
```

For every mention, `text[mention.start:mention.end] == mention.text`
holds — diacritics included. Since 1.41.0 fully-vocalized tokens decompose
like plain text:

```python
mined = pronouns("كتابُهم مفيدٌ وقرأتُ صفحاتِه كلِّها")
mined.pronoun_count                     # 3
mined.attached_pronouns[0].pronoun      # 'هم'
mined.attached_pronouns[0].stem         # 'كتاب'
```

The `pronouns` CLI command keeps its per-token line semantics (one token
per line) on the same fixed engine; `pronouns()` is the whole-text view.

## 6. `spelling()` — the rule-corrected report

`spelling(text)` returns a `SpellingReport` bundling the corrected text
with per-issue diagnostics:

- **`corrected_text`** — the text after the deterministic spelling rules
  were applied.
- **`corrections`** — `SpellingCorrection` records: `word`,
  `replacement`, `count`, `category` (`hamza` / `waw` / `alef` / `typo`)
  and `suggestions` (with per-suggestion confidence).
- **`correct_ratio`** — fraction of words untouched by any correction.
- **`confidence`** — heuristic confidence in the report (always high when
  the engine only applies unambiguous rules).
- **`category_distribution`** — correction category → count.

```python
report = spelling("مسئول الاعلان عن الحدث الاهمية")
report.corrections[2]
# SpellingCorrection(word='مسئول', replacement='مسؤول', count=1, category='waw', suggestions=[...])
report.summary()
# '3 spelling issue(s) in 5 words (40% correct): الاعلان->الإعلان (x1), الاهمية->الأهمية (x1), مسئول->مسؤول (x1).'
```

## 7. The labels and bands

| Function | Label band | Meaning |
| --- | --- | --- |
| `pronouns()` | `pronoun-rich` (ratio ≥ 0.15) | dense attached-pronoun texture (dialogue, possessive prose) |
| | `moderate` (ratio ≥ 0.05) | ordinary pronoun density |
| | `sparse` | few or none (also: empty input) |
| `dates()` | — | count-based: `date_count`, `hijri_count`, `gregorian_count`, `numeric_count` |
| `numbers()` | — | count-based: per-category counts + `digit_system_mix` |
| `spelling()` | — | count-based: `spelling_issues_found`, `unique_issues`, `correct_ratio` |

`dates()`, `numbers()` and `spelling()` deliberately carry no label — their
verdicts are exact counts and normalized values, not bands.

## 8. Result records and JSON

Each result is a dataclass with `to_dict()` and `to_json()`. The dict keys
are exactly the CLI `--json` keys:

```python
import json
payload = json.loads(dates("اجتمع الفريق يوم 15 مارس 2024 وسيقدم التقرير في 10 رمضان 1445هـ.").to_json())
payload["dates"][1]
# {'raw': '10 رمضان 1445هـ', 'kind': 'hijri', 'day': 10, 'month': 9, 'year': 1445, 'month_name': 'رمضان', 'gregorian_iso': '2024-03-20', 'hijri_iso': '1445-09-10', 'note': 'tabular conversion ±1 day', 'start': 48, 'end': 63}
```

Record attributes keep full float precision; `to_dict()`/CLI JSON round to
4 decimals (`pronoun_ratio` 0.2222, `numeric_density` 0.7, `correct_ratio`
0.4, `confidence` 0.91).

## 9. CLI: the four commands

The four commands accept `[text?] [-f FILE] [--json]` (stdin fallback);
`dates`, `numbers` and `spelling` route through the new surfaces, the
`pronouns` command keeps its per-token line semantics:

```console
$ aranorm dates "اجتمع الفريق يوم 15 مارس 2024 وسيقدم التقرير في 10 رمضان 1445هـ."
Dates       : 2   (hijri=1  gregorian=1  numeric=0)
Words       : 12
Years       : 1445, 2024
  gregorian  '15 مارس 2024' → greg 2024-03-15 / hijri 1445-09-05  (tabular conversion ±1 day)
  hijri      '10 رمضان 1445هـ' → greg 2024-03-20 / hijri 1445-09-10  (tabular conversion ±1 day)

$ aranorm numbers "حققنا نمواً بنسبة 25% أي ٢٥ بالمئة، والربح 1.5 مليون ريال في الساعة ٣:٣٠"
Words       : 10
Western     : 2   Arabic-Indic : 3
Written     : 2   Percentages  : 1
Currency    : 1   Mix systems  : True
Density     : 0.7000
  western_digits   '25'
  western_digits   '1.5'
  arabic_indic_digits '٢٥'
  arabic_indic_digits '٣'
  arabic_indic_digits '٣٠'
  percentage       '25%'
  currency         'مليون ريال'
  time_expression  'الساعة ٣:٣٠'

$ aranorm spelling "مسئول الاعلان عن الحدث الاهمية"
Original   : مسئول الاعلان عن الحدث الاهمية
Corrected  : مسؤول الإعلان عن الحدث الأهمية
Words      : 5
Issues     : 3 (3 unique)
Correct    : 40%

Corrections:
  الاعلان -> الإعلان (x1, typo)
  الاهمية -> الأهمية (x1, typo)
  مسئول -> مسؤول (x1, waw)

Category distribution:
  typo: 2
  waw: 1

$ aranorm pronouns "كتابُهم"
كتابُهم -> stem='كتاب' [ضمير الغائبين الجمع المتصل]  prefix=[] suffix=['هم']
```

Every captured output above is byte-identical to a real 1.41.0 execution.

## 10. Errors you can get

- Non-`str` input raises `InvalidTextError` (`dates(12345)`).
- Empty / whitespace-only input is **valid** for all four functions —
  no dates / no numeric activity / `sparse` / no issues.
- `--file` pointing at a missing path prints
  `Error: file not found: <path>` and returns exit code 1.
- Dates outside the conversion ranges (Hijri 1300–1500 AH, Gregorian
  1900–2100) keep their parsed parts; the ISO fields stay empty with an
  explanatory note instead of raising.

## 11. Recipes with the rest of the toolkit

```python
from aranorm import dates, numbers, pronouns, spelling, normalize, entities

# News archive indexing: normalize once, then mine the calendar layer
clean = normalize(article)
found = dates(clean)
if found.hijri_count:
    ...  # archive under both ISO date and Hijri month

# Finance brief validation: numbers + entities tell different halves
amounts = numbers(brief)
who = entities(brief)
if amounts.currency_count and not who.by_type.get("organization"):
    ...  # money without a responsible party — flag for review

# Register fingerprint: dialogue texts are pronoun-rich
mined = pronouns(post)
if mined.label == "pronoun-rich":
    ...  # conversational register, likely dialogue or narrative

# Pre-publication hygiene: spelling + quality together
report = spelling(draft)
if report.unique_issues > 2 and report.correct_ratio < 0.9:
    ...  # send corrected_text back to the author
```

## 12. For AI agents

- **Import once, call directly**: `from aranorm import dates, numbers,
  pronouns, spelling` — no deep imports, no configuration.
- **Offsets are addressable**: for `dates()`, `numbers()` and
  `pronouns()`, `text[span.start:span.end] == span.text` for every
  record — safe to quote in UIs, diffs and highlighters.
- **Deterministic**: same input → same result, across processes; safe to
  snapshot in tests.
- **JSON contract**: `result.to_dict()` keys are exactly the CLI
  `--json` keys; `result.to_json()` is ready to embed in agent responses.
- **CLI parity**: `aranorm dates|numbers|spelling [text?] [-f FILE] [--json]`
  and `aranorm pronouns [token|-f FILE] [--json]` (one token per line).
- **Empty input is valid**, never an exception: no dates / no numeric
  activity / `sparse` / no issues.

## 13. FAQ

**Q: Do the four functions need models or network access?**
No. All four are rule engines over calendars, lexicons and the clitic
suffix/prefix inventories, fully offline and deterministic.

**Q: Why didn't كتابُهم decompose before 1.41.0?**
The decomposer checked the Arabic character class on the raw token; the
class has no room for harakat, so every diacritic-bearing word was
treated as non-Arabic and returned "نص غير عربي أو فارغ". The check now
runs on the diacritic-stripped form, which is also the form the
segmentation works on.

**Q: How accurate is the Hijri conversion?**
It is the deterministic tabular (Kuwaiti-algorithm) civil calendar —
reproducible everywhere, but observed lunar calendars (e.g. Umm al-Qura)
may deviate by ±1 day. Every converted span carries that caveat in its
`note`.

**Q: What is the difference between `pronouns()` and `anaphora()`?**
`pronouns()` is the morphological view: which words carry attached
pronouns and what the clitic anatomy is. `anaphora()` is the discourse
view: where the references point and how cohesive the text is. Use both
together — the mention in `anaphora()` for a word is the same word
`pronouns()` decomposes.

**Q: Does `spelling()` fix every Arabic misspelling?**
No — it applies an explicit, deterministic correction table (initial
hamza forms, hamza on waw, alef maqsura, common typos). It never guesses:
if no rule matches, the word passes through unchanged, and `confidence`
stays high precisely because only unambiguous rules ever fire.

**Q: Are the counts raw or rounded?**
Record attributes keep full float precision; `to_dict()`/CLI JSON round
to 4 decimals.
