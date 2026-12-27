# One-call corpus numbers — `corpus_numbers()`

**Since 1.69.0** · zero dependencies · deterministic · zero drift with `numbers()` / `analyze_numeric()`

## Contents

- [1. Why a corpus quantification surface](#1-why-a-corpus-quantification-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the numbers surface](#4-zero-drift-with-the-numbers-surface)
- [5. Categories, ties and the unevidenced honesty rule](#5-categories-ties-and-the-unevidenced-honesty-rule)
- [6. The 1.69.0 digit-run honesty fix](#6-the-1690-digit-run-honesty-fix)
- [7. corpus_numbers() vs numbers() vs corpus_dates() vs corpus_quality()](#7-corpus_numbers-vs-numbers-vs-corpus_dates-vs-corpus_quality)
- [8. Validation and empty input](#8-validation-and-empty-input)
- [9. JSON serialization](#9-json-serialization)
- [10. CLI session](#10-cli-session)
- [11. Recipes](#11-recipes)
- [12. Notes for AI agents](#12-notes-for-ai-agents)
- [13. FAQ](#13-faq)

## 1. Why a corpus quantification surface

The signals toolkit has always answered the single-document question —
`numbers(text)` returns the deterministic numeric-expression report of
**one** Arabic document (the Western / Arabic-Indic / written /
percentage / currency / time / ordinal spans with their offsets). But
every newsroom, data desk and fact-checking pipeline asks the
**collection** question, and until now you had to hand-roll it:

> *which documents are data-backed (quantified) and which read vague,
> how much quantification texture the corpus carries overall, which
> numeral systems and number categories it leans on, and which numeric
> expressions dominate?*

`corpus_numbers(texts)` answers it in **one call** over the exact
default `NumericAnalyzer` engine: per-document verdicts with zero
drift, plus the corpus aggregates the single-text surface never
computed as one report — the corpus-wide `total_numbers` over
`docs_with_numbers`, the mean `number_count` with its population
spread over the documents with evidence, the length-weighted
`corpus_numeric_density` over `total_words`, the aggregated
`category_distribution`, the `dominant_numbers` table ranked by
corpus-wide occurrence, the most-quantified / least-quantified triage
entry points, the honest evidenced / unevidenced split and
deterministic recommendations.

## 2. Quick start

```python
from aranorm import corpus_numbers

texts = [
    "في عام 2023 بلغ عدد السكان 10 ملايين بنسبة 25%.",
    "العلم نور والعمل ثمرة النجاح.",
    "بلغت الميزانية ٢٥٠ ألف ريال في ٢٠٢٤.",
]

report = corpus_numbers(texts)               # one call over the whole collection
report.texts_count                           # 3
(report.evidenced, report.unevidenced)       # (3, 0)
report.total_numbers                         # 7 counted numbers across the corpus
report.docs_with_numbers                     # 2 documents carry them
report.mean_number_count                     # 2.3333 — mean over the documents WITH evidence
report.number_count_std                      # 2.0548 — population spread over the same docs
report.total_words                           # 17 — Arabic words over the evidenced documents
report.corpus_numeric_density                # 0.4118 — 7 numbers / 17 words
report.category_distribution                 # {'western_digits': 3, 'arabic_indic_digits': 2, 'written': 2, 'currency': 1, 'percentage': 1}
report.dominant_numbers                      # [{'text': '10', 'occurrences': 1}, {'text': '2023', 'occurrences': 1}, ...]
report.most_quantified                       # 0 — highest number count (earlier-index ties)
report.least_quantified                      # 1 — lowest number count (earlier-index ties)
report.documents[0].number_count             # 5
report.documents[0].headline()               # '2023'
report.documents[1].quantified()             # False — the proverb IS measured, a real zero
```

Every value above was executed on the real engine before being written
here.

## 3. Reading the report

- `documents` — one `NumberDoc` per input document, **in input order**,
  each carrying the exact `numbers(t)` measurement surface:
  `spans` (the offset-true numeric spans — `text`, `category`, `start`,
  `end`), `number_count` (the engine's own density numerator:
  `western_count + arabic_indic_count + written_count`),
  `western_count`, `arabic_indic_count`, `written_count`,
  `percentage_count`, `currency_count`, `time_count`, `ordinal_count`,
  `digit_system_mix`, `numeric_density` and `word_count`, plus a
  `headline()` helper (the first span's raw form for CLI listings),
  `quantified()` (True when the document carries at least one counted
  number) and `to_dict()`.
- `evidenced` / `unevidenced` — the honest split (see section 5).
- `total_numbers` — sum of `number_count` over the documents with
  evidence.
- `docs_with_numbers` — evidenced documents carrying at least one
  counted number.
- `mean_number_count` / `number_count_std` — mean and **population**
  standard deviation over the documents **with evidence**; the
  unevidenced are excluded (their zeros are the engine's blank-input
  defaults, not measurements). An all-unevidenced corpus yields `0.0`.
- `total_words` — sum of `word_count` over the documents with evidence.
- `corpus_numeric_density` — `total_numbers / total_words`; the
  length-weighted counterpart of the per-document `numeric_density`.
- `category_distribution` — the aggregated per-category counts
  (`western_digits` / `arabic_indic_digits` / `written` /
  `percentage` / `currency` / `time_expression` / `ordinal`) ranked
  count-descending with lexicographic ties; zero entries dropped;
  empty when no document carries a number. `written` is the count of
  written number words (the extractor scores them without emitting
  offset spans); every other key is a span-backed category with the
  engine's exact name.
- `dominant_numbers` — the distinct **span-backed** numeric
  expressions aggregated across the corpus, each entry
  `{"text": ..., "occurrences": ...}`, ranked occurrence-descending
  with ties resolving to the lexicographically earlier text, capped at
  `NUMBERS_REPORT_LIMIT == 10`. Written number words carry a count but
  no span, so they appear in `category_distribution` only.
- `most_quantified` / `least_quantified` — the indices of the highest /
  lowest `number_count` documents among the evidenced; ties resolve to
  the **earlier index**; `None` when no document carries evidence.
- `recommendations` — deterministic, actionable next steps.
- `summary()` — a one-line verdict; `to_dict()` / `to_json()` for
  serialization.

## 4. Zero drift with the numbers surface

The corpus engine runs the **exact default** `NumericAnalyzer` — the
same analyzer behind the public `numbers()` — and every carried
per-document field is field-identical to `numbers(t)`:

```python
from aranorm import corpus_numbers, numbers

text = "في عام 2023 بلغ عدد السكان 10 ملايين بنسبة 25%."
single = numbers(text).to_dict()
doc = corpus_numbers([text]).documents[0].to_dict()
assert doc["western_count"] == single["western_count"] == 3
assert doc["written_count"] == single["written_count"] == 2
assert doc["percentage_count"] == single["percentage_count"] == 1
assert doc["word_count"] == single["word_count"] == 7
```

`NumericResult` carries no echoed text, so the whole measurement
surface transfers into the report — the numeric spans stay offset-true:
`text[span.start:span.end] == span.text` for every carried span (the
digit run `2023` is exactly one span at offsets 7–11 in the sentence
above).

## 5. Categories, ties and the unevidenced honesty rule

**The evidence gate is engine-native.** The extractor yields its zero
defaults on blank documents — empty or whitespace-only (`""`, `"   "`).
A blank document is covered by `unevidenced`: its zeros are the
engine's blank-input defaults, **never a measurement**. Every
non-blank document IS measured — a `number_count` of zero is a real
zero reading (a vague, number-free document). Punctuation-only
documents are measured too (they carry no Arabic words, so their
density stays `0.0`, but they count as evidence-bearing).

**Categories.** The engine detects seven categories, and the report
aggregates all seven:

| Category | What fires it | Span-addressed? |
| --- | --- | --- |
| `western_digits` | `2023`, `1,234.56` | yes |
| `arabic_indic_digits` | `٢٥٠`, `١٬٢٣٤` | yes |
| `written` | `ملايين`, `ألف` | count only |
| `percentage` | `25%`, `٢٥٪` | yes |
| `currency` | `٢٥٠ ألف ريال` | yes |
| `time_expression` | `الساعة ٣:٣٠`, `اليوم` | yes |
| `ordinal` | `الأول`, `العشرون` | yes |

The engine's own overlap semantics are preserved: `25%` fires both a
`western_digits` span (`25`) and a `percentage` span (`25%`) at the
same offsets — the per-document counts stay field-identical to
`numbers(t)` by construction.

**Tie rule.** The triage scan walks documents in input order and only
replaces the running best on a strictly better value — so equal number
counts keep the **earlier index** for both `most_quantified` and
`least_quantified` (an all-zero corpus makes the two endpoints
coincide).

**Recommendations** (all deterministic):

- no evidenced documents → verify with `numbers()` individually;
- some unevidenced documents → review them individually with
  `numbers()`;
- a document carrying **3+ counted numbers**
  (`HEAVY_NUMBER_DOC_THRESHOLD`) routes to the fact-check / data
  review — its spans carry the offsets;
- documents **mixing Western and Arabic-Indic digits** route to a
  numeral-system normalization pass before publication;
- the corpus' dominant category is named — route the numeric audit
  there first;
- a **number-free corpus** gets a confirmation note ("keep `numbers()`
  in the pipeline for future intakes");
- a span-backed expression appearing **2+ times** corpus-wide routes
  to a fixed-figure editorial-policy decision;
- a corpus at **density ≤ 0.02** (`CLEAN_CORPUS_THRESHOLD`) with at
  least one number gets a data-sufficiency warning — if the desk
  expects data-backed reporting, audit the evidence trail.

## 6. The 1.69.0 digit-run honesty fix

`corpus_numbers()` ships together with an engine accuracy fix: the
Western-digit extractor used to chunk every digit run longer than
three digits every three digits (`2023` → `202` + `3`,
`123456` → `123` + `456`), corrupting offsets, inflating
`western_count` and distorting `numeric_density`. The fixed pattern
emits **one span per digit run**:

```python
from aranorm import numbers

numbers("عام 2023 انتهى").western_count        # 1 — was 2 before 1.69.0
numbers("الرقم 123456").western_count          # 1 — was 2 before 1.69.0
[(s.text, s.start, s.end) for s in numbers("الأرقام 1234 و 5678").spans]
# [('1234', 8, 12), ('5678', 15, 19)] — two runs, two spans
[(s.text, s.start, s.end) for s in numbers("السعر 1,234.56 ريال").spans if s.category == "western_digits"]
# [('1,234.56', 6, 14, ...)] — grouping and decimals untouched
[(s.text, s.start, s.end) for s in numbers("الرقم ١٢٣٤٥٦").spans]
# [('١٢٣٤٥٦', 6, 12, ...)] — Arabic-Indic runs were always whole
```

Grouped forms (`1,234`), decimals (`3.5`) and their combinations
(`1,234.56`) are unchanged; Arabic-Indic runs were never chunked and
stay untouched. The `numbers()` surface, `analyze_profile()`'s numeric
axis, the CLI `numeric` command and `corpus_numbers()` all read the
same fixed engine.

## 7. corpus_numbers() vs numbers() vs corpus_dates() vs corpus_quality()

| Surface | Question | Scope |
| --- | --- | --- |
| `numbers(text)` | one document's numeric expressions with offsets | single text |
| `corpus_numbers(texts)` | which documents are quantified, category mix, dominant expressions, corpus density | collection |
| `corpus_dates(texts)` | which documents carry calendar dates, calendar mix, coverage window | collection |
| `corpus_quality(texts)` | how clean every document is (spelling, diacritics, balance) | collection |

`corpus_numbers()` measures the **quantification evidence** — how
heavily each document leans on numbers of any kind, not whether those
numbers are correct: `corpus_dates()` narrows to calendar dates with
ISO conversions; `corpus_numbers()` keeps the full seven-category
numeric texture and the numeral-system mix signal. The two surfaces
read well together on a fact-check intake: dates name the temporal
claims, numbers name the quantitative ones.

## 8. Validation and empty input

```python
from aranorm import corpus_numbers
from aranorm.exceptions import InvalidTextError

corpus_numbers("في عام 2023")   # InvalidTextError — a bare str is rejected (pass [text])
corpus_numbers(["نص", 42])      # InvalidTextError: document at index 1 is int, expected str
corpus_numbers([])              # valid: empty report, summary() == "Empty corpus."
corpus_numbers(t for t in texts)  # generators/file lines are fine
```

The validation contract matches `batch()`, `dedupe()`, `search()`,
`cluster()`, `corpus_topics()`, `timeline()`, `corpus_sentiment()`,
`corpus_emotions()`, `corpus_entities()`, `corpus_readability()`,
`corpus_dialects()`, `corpus_style()`, `corpus_keywords()`,
`corpus_complexity()`, `corpus_quality()`, `corpus_summarize()`,
`corpus_spelling()`, `corpus_fillers()`, `corpus_loanwords()`,
`corpus_roots()`, `corpus_idioms()`, `corpus_dates()` and
`corpus_figurative()`.

## 9. JSON serialization

`to_dict()` returns a plain JSON-serializable dictionary; `to_json()`
serializes with `ensure_ascii=False, indent=2` (Arabic stays
readable). The same corpus produces **byte-identical** JSON in every
process (verified across three `PYTHONHASHSEED` values) — documents
keep input order and every ranking carries an explicit tie rule.

```python
from aranorm import corpus_numbers

texts = [
    "في عام 2023 بلغ عدد السكان 10 ملايين بنسبة 25%.",
    "العلم نور والعمل ثمرة النجاح.",
    "بلغت الميزانية ٢٥٠ ألف ريال في ٢٠٢٤.",
]
payload = corpus_numbers(texts).to_dict()
payload["texts_count"]             # 3
payload["evidenced"]               # 3
payload["total_numbers"]           # 7
payload["corpus_numeric_density"]  # 0.4118
payload["category_distribution"]   # {'western_digits': 3, 'arabic_indic_digits': 2, 'written': 2, 'currency': 1, 'percentage': 1}
payload["documents"][0]["spans"]   # [{'text': '2023', 'category': 'western_digits', 'start': 7, 'end': 11},
                                   #  {'text': '10', 'category': 'western_digits', 'start': 27, 'end': 29},
                                   #  {'text': '25', 'category': 'western_digits', 'start': 43, 'end': 45},
                                   #  {'text': '25%', 'category': 'percentage', 'start': 43, 'end': 46}]
```

## 10. CLI session

```console
$ cat texts.txt
في عام 2023 بلغ عدد السكان 10 ملايين بنسبة 25%.
العلم نور والعمل ثمرة النجاح.
بلغت الميزانية ٢٥٠ ألف ريال في ٢٠٢٤.

$ aranorm numbersreport -f texts.txt
Documents        : 3
Number load      : 7 number(s) over 2 document(s) — mean 2.3333 (spread 2.0548)
Corpus density   : 0.4118 over 17 word(s)
Triage entry     : most quantified #0 / least quantified #1
Dominant numbers : '10' (x1), '2023' (x1), '25' (x1), '25%' (x1), 'ألف ريال' (x1), '٢٠٢٤' (x1), '٢٥٠' (x1)
Categories       : western_digits=3, arabic_indic_digits=2, written=2, currency=1, percentage=1
Evidenced        : 3 + 0 without number evidence
Documents        :
  #0 — 5 number(s), density 0.7143 (single): 2023
  #1 — 0 number(s), density 0.0000 (single): -
  #2 — 2 number(s), density 0.4000 (single): ٢٥٠
Recommendations  :
  - Document at index 0 is the most quantified (5 number(s)) — route it to the fact-check / data review first: its numeric spans carry the offsets.
  - The corpus leans on western_digits expressions (3 occurrence(s)) — route the numeric audit there first.
Summary          : Numbers: 3 text(s) — 3 with number evidence + 0 without; 7 number(s) over 2 document(s); corpus density 0.4118; most quantified at index 0.

$ aranorm numbersreport -f texts.txt --json   # full NumbersCorpusReport.to_dict() payload + "texts" echo
```

The CLI routes through the `corpus_numbers()` one-call surface — zero
drift; blank input lines are skipped.

## 11. Recipes

**Data-desk intake audit** — run `corpus_numbers()` first: the
`category_distribution` tells you whether the corpus is quantified in
digits, Arabic-Indic script or number words; `corpus_numeric_density`
is the one-number load measure (7 numbers / 17 words = 0.4118 in the
sample above).

**Fact-check routing** — `most_quantified` is where the checkable
quantitative claims cluster: 3+ counted numbers in one document is the
engine's data-heavy gate. Pull the document's `spans` — each carries
`text`, `category` and the exact offsets.

**Numeral-system normalization audit** —
`documents[i].mixed_numeral_systems()` flags every document that mixes
Western and Arabic-Indic digits; route those to a digit-normalization
pass (e.g. AraNorm's digit processors) before publication so search
and analytics see one consistent numeral system.

**Vagueness audit** — `least_quantified` (plus the density warning at
≤ 0.02) names the documents that read vague; if the desk expects
data-backed reporting, those are where the evidence trail is thin.

**Repeated-figure editorial policy** — `dominant_numbers[0]` with 2+
occurrences names a fixed figure the corpus leans on (a budget line, a
percentage target); decide whether that figure needs sourcing or a
standing note.

## 12. Notes for AI agents

- One call: `corpus_numbers(texts)` where `texts` is any iterable of
  `str` (list, generator, file lines). A bare `str` raises
  `InvalidTextError` — pass `[text]`.
- Zero drift with `numbers()`: every carried per-document field is
  field-identical to `numbers(t)` (`NumericResult` has no echoed text,
  so the whole measurement surface transfers).
- Empty corpus is valid: `texts_count == 0`, `most_quantified is
  None`, `summary() == "Empty corpus."`.
- `unevidenced` documents are **without number evidence** —
  empty/whitespace-only — never a measurement; a `number_count` of
  zero on a non-blank document is a real zero reading.
- `mean_number_count` / `number_count_std` are computed over the
  documents **with evidence**; population spreads; rounded to 4
  decimals. `corpus_numeric_density` is `total_numbers / total_words`
  over the same documents, rounded to 4 decimals.
- `number_count` is the engine's own density numerator:
  `western_count + arabic_indic_count + written_count` — percentages,
  currencies, times and ordinals are NOT added on top (they are
  span-backed views of the same or related digit runs).
- `dominant_numbers` is capped at 10 entries (`NUMBERS_REPORT_LIMIT`);
  ties resolve to the lexicographically earlier text; written number
  words appear in `category_distribution` only (no spans).
- Triage tie rule: earlier input index wins.
- Deterministic: byte-identical JSON per corpus in every process; no
  models, no network, no randomness.
- CLI: `aranorm numbersreport -f FILE [--json]` — same surface, zero
  drift.
- Machine-readable capability manifest: `aranorm capabilities --json`
  carries a dedicated `corpus_numbers` section (engines, defaults,
  method, per-document fields, aggregates).

## 13. FAQ

**Q: How is this different from `numbers()`?**
`numbers(text)` profiles one document. `corpus_numbers(texts)` runs
the same engine over the whole collection and adds what a single
report cannot carry: the corpus-wide number load, the category mix,
the dominant expressions, the length-weighted density, the
most-quantified/least-quantified triage and deterministic
recommendations.

**Q: Why is my empty document "unevidenced" but my number-free
article "evidenced with 0"?**
The extractor yields its zero defaults on blank documents (empty or
whitespace-only) — the corpus report honestly files them as *without
number evidence* instead of presenting the engine's blank-input
default as a measurement. A non-blank document IS measured: zero
numbers found is a real zero reading (a vague document).

**Q: What exactly counts as one "number"?**
`number_count = western_count + arabic_indic_count + written_count` —
the same numerator the engine's `numeric_density` uses. A `25%`
percentage fires a `western_digits` span AND a `percentage` span, but
`number_count` counts the digit run once; written number words count
once each even when they carry no offset span.

**Q: Why does `25%` appear twice in the spans?**
The engine's own overlap semantics: the digits `25` are a
`western_digits` span and the full expression `25%` is a `percentage`
span at the same offsets. The per-document counts stay field-identical
to `numbers(t)` by construction — the report never reinterprets the
engine.

**Q: Did anything change in the underlying `numbers()` engine in
1.69.0?**
Yes — the digit-run honesty fix: Western digit runs longer than three
digits are now ONE span each (`2023` was `202` + `3` before). Counts,
offsets and densities are now honest for years, serials and
identifiers. Grouped (`1,234`), decimal (`3.5`) and Arabic-Indic forms
are unchanged.

**Q: Two documents have the same number count — who wins the triage?**
The earlier input index (the scan only replaces on a strictly better
value).

**Q: Does it need models or network access?**
No — rule-based and fully deterministic, like every AraNorm analyzer.
