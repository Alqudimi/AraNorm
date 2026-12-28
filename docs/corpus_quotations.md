# One-call corpus quotations — `corpus_quotations()`

**Since 1.72.0** · zero dependencies · deterministic · zero drift with `quotation()` / `analyze_quotations()`

## Contents

- [1. Why a corpus quotation surface](#1-why-a-corpus-quotation-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the quotation surface](#4-zero-drift-with-the-quotation-surface)
- [5. Quoted passages and the unevidenced honesty rule](#5-quoted-passages-and-the-unevidenced-honesty-rule)
- [6. The engine label family](#6-the-engine-label-family)
- [7. corpus_quotations() vs quotation() vs corpus_rhythm() vs corpus_numbers()](#7-corpus_quotations-vs-quotation-vs-corpus_rhythm-vs-corpus_numbers)
- [8. Validation and empty input](#8-validation-and-empty-input)
- [9. JSON serialization](#9-json-serialization)
- [10. CLI session](#10-cli-session)
- [11. Recipes](#11-recipes)
- [12. Notes for AI agents](#12-notes-for-ai-agents)
- [13. FAQ](#13-faq)

## 1. Why a corpus quotation surface

The discourse toolkit has always answered the single-document question —
`quotation(text)` returns the deterministic quotation report of **one**
Arabic document (the full quotation-convention coverage: standard
`"..."` and smart `“...”` double quotes, angle `«...»` guillemets,
single `'...'` / `'...'` quotes, the offset-true `QuotationSpan` table,
the `quotation_ratio` share of quoted content words, the unclosed-mark
`partial_count`, and the `quoted` / `partially_quoted` / `plain`
label). But every editor, sourcing desk and dialogue analyst asks the
**collection** question, and until now you had to hand-roll it:

> *which documents quote the most (reportage / interview-heavy), which
> read plain, which quotation conventions dominate the corpus voice,
> which quoted passages recur across documents, and where should a
> dialogue / sourcing review start?*

`corpus_quotations(texts)` answers it in **one call** over the exact
quotation engine behind `quotation()`: per-document verdicts with zero
drift, plus the corpus aggregates the single-text surface never
computed as one report — the corpus-wide `total_spans` over
`docs_with_quotes`, the honest `total_partial_count` /
`docs_with_partial` unclosed-mark audit, the mean `quotation_ratio`
with its population spread over the documents with evidence, the
aggregated `label_distribution` (the engine's own label vocabulary),
the `dominant_conventions` table ranked by corpus-wide occurrence, the
`dominant_quotes` recycled-citation table, the most-quoted /
least-quoted triage entry points, the count of quote-heavy documents
on the engine's own label, the honest evidenced / unevidenced split
and deterministic recommendations.

## 2. Quick start

```python
from aranorm import corpus_quotations

texts = [
    'قال المدير: «سنحقق النمو المستهدف هذا العام» أمام المجلس.',
    'صرح المتحدث: "العمل ركيزة التقدم" في المؤتمر.',
    'العلم نور والعمل ثمرة النجاح.',
]

report = corpus_quotations(texts)            # one call over the whole collection
report.texts_count                           # 3
(report.evidenced, report.unevidenced)       # (3, 0)
report.total_spans                           # 2 quotation environments across the corpus
report.docs_with_quotes                      # 2 documents carry them
report.mean_quotation_ratio                  # 0.328 — mean over the documents WITH evidence
report.quotation_ratio_std                   # 0.2377 — population spread over the same docs
report.label_distribution                    # {'partially_quoted': 1, 'plain': 1, 'quoted': 1}
report.dominant_conventions                  # [{'convention': 'angle_quotes', 'occurrences': 1},
                                             #  {'convention': 'standard_quotes', 'occurrences': 1}]
report.dominant_quotes                       # [{'quote': '"العمل ركيزة التقدم"', 'occurrences': 1, 'documents': 1},
                                             #  {'quote': '«سنحقق النمو المستهدف هذا العام»', 'occurrences': 1, 'documents': 1}]
report.most_quoted                           # 0 — highest quotation ratio (earlier-index ties)
report.least_quoted                          # 2 — lowest quotation ratio (earlier-index ties)
report.quoted_docs                           # 1 — documents reading quoted on the engine label
report.documents[0].quotation_ratio          # 0.5555555555555556
report.documents[0].span_texts               # ['«سنحقق النمو المستهدف هذا العام»']
report.documents[0].headline()               # '«سنحقق النمو المستهدف هذا العام»'
report.documents[1].label                    # 'partially_quoted' — measured on its own ratio
report.documents[2].carries_quotes()         # False — the proverb IS measured, a real zero
```

Every value above was executed on the real engine before being written
here.

## 3. Reading the report

- `documents` — one `QuotationDoc` per input document, **in input
  order**, each carrying the exact `quotation(t)` measurement surface:
  `quotation_ratio`, `label`, `quotation_types` (the
  `standard_quotes` / `angle_quotes` / `single_quotes` per-document
  counts), the compact `span_texts` evidence list (the quoted
  environment texts verbatim, in detection order), `partial_count`,
  `word_count`, the `quoted_words` count behind the ratio, plus a
  `headline()` helper (the first quoted environment text, capped at 48
  characters with an ASCII ellipsis, for CLI listings),
  `carries_quotes()` (True when the document carries at least one
  quotation environment), `carries_partial()` (True when it carries at
  least one unclosed quotation mark), `is_reportage()` (True when the
  engine label reads `"quoted"`) and `to_dict()`. The offset-true span
  table (every `QuotationSpan` with its character offsets and
  category) stays available on the single-text surface
  (`quotation(t).spans`).
- `evidenced` / `unevidenced` — the honest split (see section 5).
- `total_spans` — sum of quotation environments over the documents
  with evidence.
- `docs_with_quotes` — evidenced documents carrying at least one
  quotation environment.
- `docs_with_partial` / `total_partial_count` — the unclosed-mark
  audit: evidenced documents carrying at least one unclosed quotation
  mark, and the sum of those marks. The repair pass locates the
  offsets via `quotation(texts[i]).spans` plus the engine's
  `_OPEN_MARKERS` scan — every partial fires from an opening mark the
  pair regexes did not consume.
- `total_quoted_words` — sum of quoted content words over the
  documents with evidence.
- `mean_quotation_ratio` / `quotation_ratio_std` — mean and
  **population** standard deviation of the per-document
  `quotation_ratio` over the documents **with evidence**; the
  unevidenced are excluded (their zeros are the engine's blank-input
  defaults, not measurements). An all-unevidenced corpus yields `0.0`.
- `label_distribution` — the aggregated per-label counts (the engine's
  own `quoted` / `partially_quoted` / `plain` vocabulary) over the
  documents with evidence, ranked count-descending with lexicographic
  ties; zero entries dropped; empty when no document carries evidence.
- `dominant_conventions` — the distinct **quotation conventions**
  (the engine's own categories: `standard_quotes`, `angle_quotes`,
  `single_quotes`) aggregated across the corpus, each entry
  `{"convention": ..., "occurrences": ...}`, ranked
  occurrence-descending with ties resolving to the lexicographically
  earlier convention, capped at `QUOTATION_REPORT_LIMIT == 10`.
- `dominant_quotes` — the distinct **quoted passages** (the quoted
  environment texts verbatim) aggregated across the corpus, each entry
  `{"quote": ..., "occurrences": ..., "documents": ...}` — the
  recycled-citation detector; ranked occurrence-descending with ties
  resolving to the lexicographically earlier passage, capped at
  `QUOTATION_REPORT_LIMIT == 10`. `occurrences` counts every detected
  environment instance; `documents` counts the distinct documents
  carrying it.
- `most_quoted` / `least_quoted` — the indices of the highest /
  lowest `quotation_ratio` documents among the evidenced; ties resolve
  to the **earlier index**; `None` when no document carries evidence.
- `quoted_docs` — the count of evidenced documents whose engine label
  reads `"quoted"` (`quotation_ratio >= QUOTATION_ROUTING_RATIO ==
  0.5`).
- `recommendations` — deterministic, actionable next steps (each rule
  fires in a fixed order, so the list is stable across runs).

## 4. Zero drift with the quotation surface

The corpus engine runs the **exact** quotation engine behind the
`quotation()` one-shot — no second implementation, no re-tuning. The
per-document verdicts agree field-for-field:

```python
from aranorm import corpus_quotations, quotation

texts = ['قال المدير: «سنحقق النمو المستهدف هذا العام» أمام المجلس.',
         'صرح المتحدث: "العمل ركيزة التقدم" في المؤتمر.']
report = corpus_quotations(texts)

doc = report.documents[0]
single = quotation(texts[0])
doc.quotation_ratio == single.quotation_ratio    # True
doc.label == single.label                        # True — the engine's own label
doc.quotation_types == single.quotation_types    # True
doc.partial_count == single.partial_count        # True
doc.word_count == single.word_count              # True
doc.span_texts == [s.text for s in single.spans]  # True — same quoted environments
single.spans[0].start, single.spans[0].end       # 12, 44 — offset-true on the single-text surface
single.spans[0].category                         # 'angle_quotes'
```

The one deliberate difference: the engine's `QuotationResult` carries
the full `spans` table (quoted environment texts with character
offsets and categories), so the corpus report carries the
**measurement fields** plus the compact evidence texts only —
documents are identified by their `index` into the input list you
already hold, and the offset-true span table is one
`quotation(texts[i])` call away.

## 5. Quoted passages and the unevidenced honesty rule

The evidence gate is **engine-native**: the quotation engine yields
its zero defaults on blank documents (empty or whitespace-only —
`quotation_ratio == 0.0`, `label == "plain"`), so they are covered by
`unevidenced`, while every non-blank document IS measured — a
`quotation_ratio` of `0.0` is a real zero reading (plain prose),
never a default. A punctuation-only document is measured too (it has
no words, hence a real zero reading on every indicator):

```python
report = corpus_quotations([
    'قال المدير: «سنحقق النمو المستهدف هذا العام» أمام المجلس.',
    'العلم نور.',
    '!!!!',
    '   ',
])
(report.evidenced, report.unevidenced)   # (3, 1)
report.documents[1].quotation_ratio      # 0.0 — a real zero reading, measured
report.documents[2].word_count           # 0 — punctuation-only, still measured
report.documents[3].label                # 'plain' — the blank document's zero defaults
report.most_quoted                       # 0
```

Quoted passages come from the engine's pair regexes (the exact text
inside each quotation environment — the same `span.text` strings
`quotation(t).spans` carries). `dominant_quotes` ranks them by
corpus-wide occurrence with the lexicographic tie rule, capped at 10
entries.

The triage endpoints follow the earlier-index tie rule: two documents
with identical quotation ratios resolve to the earlier one for both
`most_quoted` and `least_quoted`.

## 6. The engine label family

The engine labels every document on its own ratio thresholds — the
same labels `quotation(t).label` carries:

| label | rule | reading |
| --- | --- | --- |
| `"quoted"` | `quotation_ratio >= 0.5` | quote-dominated — reportage, interviews, citational writing |
| `"partially_quoted"` | `0.1 <= ratio < 0.5`, or any unclosed mark | some quotation texture |
| `"plain"` | `ratio < 0.1` and no unclosed mark (or blank) | prose without quotation environments |

The corpus report surfaces this natively through `quoted_docs` (the
count of evidenced documents at `"quoted"`) and each
`QuotationDoc.is_reportage()` helper, so a dialogue / sourcing review
can route directly to the quote-heavy documents without recomputing
thresholds. `label_distribution` gives the full mix in one dict.

## 7. corpus_quotations() vs quotation() vs corpus_rhythm() vs corpus_numbers()

| surface | scope | question it answers in one call |
| --- | --- | --- |
| `quotation(text)` | one document | the offset-true span table, ratio, conventions, unclosed marks and label of **one** text |
| `corpus_quotations(texts)` | a collection | which documents read quote-heavy, which conventions and passages dominate, where does a sourcing review start |
| `corpus_rhythm(texts)` | a collection | which documents read rhythmic, which saj rhymes dominate |
| `corpus_numbers(texts)` | a collection | which documents are quantified, which number categories dominate |

All four are rule-based, deterministic, and zero-drift with their
single-text engines.

## 8. Validation and empty input

```python
corpus_quotations("نص واحد فقط")
# InvalidTextError: corpus_quotations() expects an iterable of str documents, got a single str

corpus_quotations(["نص صحيح", 42])
# InvalidTextError: document at index 1 is int, expected str

corpus_quotations([])              # valid — empty report
corpus_quotations([]).texts_count  # 0
corpus_quotations([]).summary()    # 'Empty corpus.'
```

Identical to `batch()`, `dedupe()`, `search()`, `cluster()`,
`corpus_topics()`, `timeline()`, `corpus_sentiment()`,
`corpus_emotions()`, `corpus_entities()`, `corpus_readability()`,
`corpus_dialects()`, `corpus_style()`, `corpus_keywords()`,
`corpus_complexity()`, `corpus_quality()`, `corpus_summarize()`,
`corpus_spelling()`, `corpus_fillers()`, `corpus_loanwords()`,
`corpus_roots()`, `corpus_idioms()`, `corpus_dates()`,
`corpus_figurative()`, `corpus_numbers()`, `corpus_pronouns()` and
`corpus_rhythm()`.

## 9. JSON serialization

```python
import json

texts = ['قال المدير: «سنحقق النمو المستهدف هذا العام» أمام المجلس.',
         'صرح المتحدث: "العمل ركيزة التقدم" في المؤتمر.',
         'العلم نور والعمل ثمرة النجاح.']
payload = json.loads(corpus_quotations(texts).to_json())
list(payload.keys())
# ['texts_count', 'documents', 'evidenced', 'unevidenced', 'total_spans',
#  'docs_with_quotes', 'docs_with_partial', 'total_partial_count',
#  'total_quoted_words', 'mean_quotation_ratio', 'quotation_ratio_std',
#  'label_distribution', 'dominant_conventions', 'dominant_quotes',
#  'most_quoted', 'least_quoted', 'quoted_docs', 'recommendations']
payload["total_spans"]             # 2
payload["mean_quotation_ratio"]    # 0.328
payload["label_distribution"]      # {'partially_quoted': 1, 'plain': 1, 'quoted': 1}
```

The same corpus produces **byte-identical JSON** in every process
(verified under three different `PYTHONHASHSEED` values in the test
suite) — safe for caching, diffing and golden-file tests.

## 10. CLI session

```console
$ aranorm quotreport -f corpus.txt
Documents        : 3
Quote load       : 2 quotation environment(s) over 2 document(s) — mean ratio 0.3280 (spread 0.2377)
Label mix        : partially_quoted=1, plain=1, quoted=1
Conventions      : angle_quotes (x1), standard_quotes (x1)
Recurring quotes : '"العمل ركيزة التقدم"' (x1), '«سنحقق النمو المستهدف هذا العام»' (x1)
Triage entry     : most quoted #0 / least quoted #2
Quote-heavy      : 1 document(s) at ratio >= 0.5
Partial marks    : 0 document(s) carrying 0 unclosed mark(s)
Evidenced        : 3 + 0 without quotation evidence
Documents        :
  #0 — 1 quotation environment(s), ratio 0.5556 (quoted): «سنحقق النمو المستهدف هذا العام»
  #1 — 1 quotation environment(s), ratio 0.4286 (-): "العمل ركيزة التقدم"
  #2 — 0 quotation environment(s), ratio 0.0000 (-): -
Recommendations  :
  - Document at index 0 is the most quoted (quotation ratio 0.5556, 1 quotation environment(s)) — route it to the dialogue / sourcing review first: verify its spans with quotation().
Summary          : Quotations: 3 text(s) — 3 with quotation evidence + 0 without; 2 quotation environment(s) over 2 document(s); mean ratio 0.3280; most quoted at index 0.

$ aranorm quotreport -f corpus.txt --json | jq .total_spans
2
```

The `--json` payload carries the full report plus the echoed `texts`
(the file's non-blank lines, in order) — the same zero-drift contract
as the Python surface.

## 11. Recipes

**Convention audit over a news collection** — find which quotation
convention a wire set leans on before republishing it:

```python
report = corpus_quotations(articles)
if report.dominant_conventions:
    convention = report.dominant_conventions[0]["convention"]
    hits = report.dominant_conventions[0]["occurrences"]
```

**Sourcing triage** — route the quote-heavy documents to a
dialogue / sourcing review first:

```python
reportage = [d.index for d in report.documents if d.is_reportage()]
# e.g. [0] — verify the span offsets with quotation(texts[i])
```

**Recycled-citation detection** — a quote recurring across documents
is a recycled citation; decide an editorial policy before
re-ingesting:

```python
recycled = [e for e in report.dominant_quotes if e["occurrences"] >= 2]
# [{'quote': '«العلم نور»', 'occurrences': 2, 'documents': 2}]
```

**Unclosed-mark repair pass** — run the audit before publication and
repair the partial environments:

```python
report = corpus_quotations(docs)
report.docs_with_partial       # e.g. 1 — documents needing repair
report.total_partial_count     # e.g. 1 — unclosed marks to fix
# locate the offsets: quotation(docs[i]).spans + the engine's partial scan
```

**Corpus-voice balance** — keep the quotation-ratio spread under a
target before mixing documents into one voice:

```python
report = corpus_quotations(docs)
report.quotation_ratio_std     # e.g. 0.2377 — decide the mixing threshold from the spread
```

**Quote-free confirmation** — a corpus with `total_spans == 0` and
every document measured is a confirmed quote-free collection; keep
`quotation()` in the pipeline for future intakes instead of re-rolling
the desk review.

## 12. Notes for AI agents

- Import once: `from aranorm import corpus_quotations` — it is a
  top-level public export (since 1.72.0), also importable from
  `aranorm.analysis` as `analyze_corpus_quotations`.
- The engine behind it is `QuotationCorpusAnalyzer`
  (`aranorm.analysis.quotation_corpus`) over
  `analyze_quotations` — the same engine behind `quotation()`.
- Zero drift is a **tested contract**: every carried field is asserted
  against `quotation(t)` per document in the test suite.
- Deterministic: no models, no network, no randomness. Same corpus →
  byte-identical JSON. Safe in cached pipelines and golden tests.
- The CLI command is `aranorm quotreport -f FILE [--json]` (one
  document per line; blank lines are skipped).
- Capability manifest: `aranorm.capabilities()["corpus_quotations"]`
  carries the machine-readable section (functions, engines, defaults,
  method, per_document, aggregates, determinism).
- For a single document use `quotation(text)` — the corpus surface
  adds no offset-true span table by design; drop to the single-text
  surface when you need the character offsets and categories.
- Constants: `QUOTATION_REPORT_LIMIT == 10` (the dominant-tables cap)
  and `QUOTATION_ROUTING_RATIO == 0.5` (the engine's own `"quoted"`
  label threshold).

## 13. FAQ

**Does `corpus_quotations()` echo my texts?**
No — `QuotationCorpusReport` carries no echoed text; documents are
identified by `index` into the input list you already hold. The CLI's
`--json` payload does echo `texts` (the non-blank input lines) so the
report is self-contained. The `span_texts` evidence list carries the
quoted environment texts verbatim — that is quotation evidence, not an
echo of the input documents.

**Why is `mean_quotation_ratio` not what I get by dividing totals?**
The mean is over the documents **with evidence**; blank documents are
excluded (their zeros are blank-input defaults, not measurements).
There is no length-weighted density here by design: the quotation
ratio is already a per-document 0–1 share, so the corpus view is the
mean and its spread, not a per-word rate.

**Why does the report not carry the span offsets?**
The offset-true span table (quoted environment texts + character
offsets + categories) is the single-text surface's job —
`quotation(texts[i]).spans`. The corpus report carries the
quote-level evidence (`span_texts`, `quotation_types`,
`partial_count`) the corpus decisions need, so the payload stays
compact on 100k-document corpora.

**Are `label_distribution` keys English?**
Yes — they are the engine's own label strings (`quoted`,
`partially_quoted`, `plain`), the same strings `quotation(t).label`
carries. Rank order is count-descending with lexicographic ties.

**What if two documents tie in quotation ratio?**
Both triage endpoints resolve to the earlier index (deterministic).

**Is a `quotation_ratio` of 0.0 a missing measurement?**
No — the gate is engine-native: blank documents (empty or
whitespace-only) are `unevidenced`; every non-blank document IS
measured, so a zero ratio is a real zero reading (plain prose, or a
punctuation-only one — measured, with no words to score).

**How is `dominant_quotes` different from `dominant_conventions`?**
`dominant_conventions` aggregates the quotation **categories** (the
engine's `standard_quotes` / `angle_quotes` / `single_quotes` counts)
— the style-policy view. `dominant_quotes` aggregates the **verbatim
quoted passages** ranked by corpus-wide occurrence — the
recycled-citation view. A corpus can lean on one convention while
recycling several passages through it, and vice versa.
