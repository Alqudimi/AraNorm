# One-call corpus spelling — `corpus_spelling()`

**Since 1.64.0** · zero dependencies · deterministic · zero drift with `analyze_spelling()`

## Contents

- [1. Why a corpus spelling surface](#1-why-a-corpus-spelling-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the spelling surface](#4-zero-drift-with-the-spelling-surface)
- [5. Error-rate semantics, ties and the unevidenced honesty rule](#5-error-rate-semantics-ties-and-the-unevidenced-honesty-rule)
- [6. corpus_spelling() vs analyze_spelling() vs normalize() vs corpus_quality()](#6-corpus_spelling-vs-analyze_spelling-vs-normalize-vs-corpus_quality)
- [7. Validation and empty input](#7-validation-and-empty-input)
- [8. JSON serialization](#8-json-serialization)
- [9. CLI session](#9-cli-session)
- [10. Recipes](#10-recipes)
- [11. Notes for AI agents](#11-notes-for-ai-agents)
- [12. FAQ](#12-faq)

## 1. Why a corpus spelling surface

The spelling toolkit has always answered the single-document question —
`analyze_spelling(text)` returns the deterministic rule-based spelling
report of **one** Arabic document (the corrected text, the applied
corrections with their categories, the `correct_ratio`, the
`confidence`). But every content desk, data-cleaning pipeline and
pre-processing gate asks the **collection** question, and until now you
had to hand-roll it:

> *which documents carry spelling issues, what is the corpus-wide error
> load, and which documents need a correction pass first?*

`corpus_spelling(texts)` answers it in **one call** over the exact default
`SpellingAnalyzer` engine: per-document verdicts with zero drift, plus
the corpus aggregates the single-text surface never computed as one report —
the corpus-wide `error_rate` (total applied corrections / total Arabic
words over the documents with evidence), the mean `correct_ratio` with its
population spread, the total issue / word / rule counts and the distinct
correction pairs, the dominant corrections ranked by corpus-wide
occurrence, the aggregated correction-category distribution, the
most-error-prone / cleanest triage entry points, the honest evidenced /
unevidenced split and deterministic recommendations.

## 2. Quick start

```python
from aranorm import corpus_spelling

texts = [
    "بالزبط الاعلام مسئول مسئولية المشروع.",
    "الاقتصاد يدفع التنمية والافراد يستفيدون.",
    "انسان يتعلم من اخطائه علي مدار الرحله",
    "",
    "...",
]

report = corpus_spelling(texts)           # one call over the whole collection
report.texts_count                        # 5
(report.evidenced, report.unevidenced)    # (3, 2)
report.documents[0].corrected_text        # 'بالضبط الإعلام مسؤول مسؤولية المشروع.'
report.error_rate                         # 0.4118 — total issues / total words over evidenced docs
report.mean_correct_ratio                 # 0.5714 — mean over the documents WITH evidence
report.correct_ratio_std                  # 0.265 — population spread over the same docs
report.total_words                        # 17
report.total_issues                       # 7
report.total_unique_rules                 # 7
report.distinct_corrections               # 7
report.most_error_prone                   # 0 — triage entry point (lowest correct ratio)
report.cleanest                           # 1 — triage entry point (highest correct ratio)
report.dominant_corrections
# ['الاعلام->الإعلام', 'انسان->إنسان', 'بالزبط->بالضبط', 'علي->على',
#  'مسئول->مسؤول', 'مسئولية->مسؤولية', 'والافراد->والأفراد']
report.dominant_categories                # {'typo': 3, 'waw': 2, 'alef': 1, 'hamza': 1}
report.summary()
# 'Spelling: 5 text(s) — 3 with spelling evidence + 2 without; error rate 0.4118; most error prone at index 0.'
```

## 3. Reading the report

**Per-document layer** — `report.documents` keeps input order; each
`SpellingDoc` carries the `corrected_text`, the issue and rule counts,
the `correct_ratio`, the `corrections` (each with its `word`,
`replacement`, `count`, `category` and `suggestions`) and the
`category_distribution` — zero drift with `analyze_spelling(t)` for
every carried field. The echoed `original_text` is deliberately **not**
carried — the report is position-addressed, not text-addressed (the
same doctrine as `SummaryDoc`):

```python
doc = report.documents[0]
doc.index                                 # 0
doc.corrected_text                        # 'بالضبط الإعلام مسؤول مسؤولية المشروع.'
doc.total_words                           # 5
doc.spelling_issues_found                 # 4
doc.unique_issues                         # 4
doc.correct_ratio                         # 0.2
doc.confidence                            # 0.88
doc.category_distribution                 # {'typo': 2, 'waw': 2}
doc.corrections[1].word                   # 'بالزبط'
doc.corrections[1].replacement            # 'بالضبط'
doc.corrections[1].category               # 'typo'
doc.corrections[3].category               # 'waw' — مسئولية → مسؤولية
"original_text" in doc.to_dict()          # False — position-addressed by design
```

**Corpus layer** — the aggregates computed once over the collection:

- `evidenced` / `unevidenced` — the honest split (documents with / without
  at least one Arabic letter).
- `total_words` / `total_issues` / `total_unique_rules` — the word,
  correction-occurrence and distinct-rule totals over the documents with
  evidence.
- `distinct_corrections` — the number of distinct `word->replacement`
  pairs across the documents with evidence.
- `error_rate` — the corpus-wide error load: `total_issues / total_words`
  over the documents with evidence. This is the length-weighted
  counterpart of the per-document `1 - correct_ratio` — long documents
  weigh proportionally.
- `mean_correct_ratio` — mean `correct_ratio` over the documents **with
  evidence**; the unevidenced are excluded (their flattering 1.0 is the
  engine's zero-content default, not a measurement).
- `correct_ratio_std` — population standard deviation over the same docs.
- `dominant_corrections` — the distinct pairs aggregated across the
  documents with evidence, ranked by corpus-wide occurrence (a pair
  applied N times in one document counts N times); ties resolve to the
  lexicographically earlier pair; capped at 10 entries.
- `dominant_categories` — the aggregated correction-category distribution
  (`hamza` | `waw` | `alef` | `typo`), ordered by count descending then
  lexicographically.
- `most_error_prone` / `cleanest` — triage entry points (lowest / highest
  `correct_ratio` among documents with evidence); ties resolve to the
  earlier index.
- `recommendations` — deterministic, actionable next steps.

## 4. Zero drift with the spelling surface

The corpus layer runs the exact default `SpellingAnalyzer` — no tuned
copy, no simplified proxy. Every per-document verdict is field-identical
to `analyze_spelling(t)`:

```python
from aranorm import analyze_spelling

texts = ["بالزبط الاعلام مسئول مسئولية المشروع.", "الاقتصاد يدفع التنمية."]
report = corpus_spelling(texts)
for i, text in enumerate(texts):
    expected = {
        "index": i,
        **{k: v for k, v in analyze_spelling(text).to_dict().items() if k != "original_text"},
    }
    assert report.documents[i].to_dict() == expected      # passes
```

That means any correction pass you build from the corpus report is backed
by the same numbers the single-text surface reports — no drift between
the two layers.

## 5. Error-rate semantics, ties and the unevidenced honesty rule

**What the error rate means** — the corpus `error_rate` is
`total_issues / total_words` over the documents with evidence, so it is
the length-weighted share of words that carry a correction. The canonical
corpus above applies 7 corrections over 17 Arabic words (0.4118). The
per-document `correct_ratio` is `(total_words - touched) / total_words`;
the corpus aggregate answers the *typical word* question, the
`mean_correct_ratio` answers the *typical document* question — both are
reported because they rank collections differently when document lengths
differ.

**The correction categories** — the engine classifies every applied
correction into four categories: `hamza` (an initial أ/إ the source was
missing, e.g. `انسان → إنسان`), `waw` (hamza on waw, e.g.
`مسئولية → مسؤولية`), `alef` (a final ي/ى swap, e.g. `علي → على`) and
`typo` (everything else, e.g. `بالزبط → بالضبط`). The rule table is
deliberately conservative — only unambiguous, high-precision corrections
fire, and prefixed forms are handled (`والافراد → والأفراد`).

**Triage ties** — `most_error_prone` and `cleanest` compare correct
ratios over the documents with evidence in input order, so the **earlier
index wins** any tie; when all evidenced documents spell identically the
two endpoints coincide.

**Dominant-correction ties** — pairs tie on corpus-wide occurrence count
resolve to the lexicographically earlier pair (deterministic under any
`PYTHONHASHSEED`); the list is capped at `SPELLING_CORRECTION_LIMIT == 10`.

**The unevidenced honesty rule** — the rule table only fires on Arabic
words. A document without a single Arabic letter (empty, whitespace-only,
punctuation-only, digit-only or Latin-only) yields the engine's
zero-content defaults — zero issues and the flattering
`correct_ratio == 1.0`. The corpus layer refuses to treat that default as
a measurement: such a document is excluded from every aggregate and is
reported as *without spelling evidence*:

```python
report = corpus_spelling(["نص عربي واضح للقارئ.", "hello world", "", "123 456"])
report.documents[1].correct_ratio         # 1.0 (the engine's zero-content default)
report.evidenced                          # 1
report.unevidenced                        # 3
report.mean_correct_ratio                 # 1.0 — over the one evidenced document only
```

A document with at least one Arabic letter always carries evidence —
`"ok hello world الاعلام"` is evidenced (and its `الاعلام` is counted);
`"123 456"` and `"hello world"` are not.

## 6. corpus_spelling() vs analyze_spelling() vs normalize() vs corpus_quality()

- `analyze_spelling(text)` — one text in, one spelling report out. Use it
  to correct an individual document the corpus layer flagged.
- `corpus_spelling(texts)` — the collection question: per-document
  verdicts + corpus aggregates + triage + recommendations in one call.
- `normalize(text)` — the full normalization pipeline (diacritics,
  punctuation, character forms). The spelling surface complements it:
  triage the corpus with `corpus_spelling`, then run the normalization
  pass on the flagged documents — the per-document `corrected_text`
  doubles as the audit trail.
- `corpus_quality(texts)` — the composite cleanliness view (eight
  weighted components); `corpus_spelling()` answers the narrower
  orthography question (which words are misspelled, where, how often).
  Both run over the same corpus with the same zero-drift contract.
- `search(texts, query)` — ranks sentences against a query; pair it with
  `dominant_corrections` to locate every occurrence of a systematic
  misspelling before fixing it at the source.
- `cluster(texts)` — groups documents by vocabulary overlap; pair it with
  `corpus_spelling` to route whole clusters through the correction pass.

## 7. Validation and empty input

Identical to every corpus one-call surface: an empty iterable is valid and
yields an empty report; a single `str` and non-`str` members raise
`InvalidTextError`:

```python
from aranorm.exceptions import InvalidTextError

corpus_spelling([]).texts_count           # 0
corpus_spelling([]).summary()             # 'Empty corpus.'
corpus_spelling([]).most_error_prone      # None

try:
    corpus_spelling("نص مفرد")
except InvalidTextError:
    ...                                   # a bare str is not a corpus

corpus_spelling(["نص عربي", 42])          # InvalidTextError: document at index 1 is int, expected str
```

## 8. JSON serialization

`to_dict()` / `to_json()` are deterministic and byte-identical across
processes for the same corpus:

```python
import json
from aranorm import corpus_spelling

report = corpus_spelling(["الكتاب جميل والمحتوى مفيد للقارئ العربي في كل مكان.", ""])
payload = json.loads(report.to_json())
list(payload.keys())
# ['texts_count', 'documents', 'evidenced', 'unevidenced', 'total_words',
#  'total_issues', 'total_unique_rules', 'distinct_corrections', 'error_rate',
#  'mean_correct_ratio', 'correct_ratio_std', 'dominant_corrections',
#  'dominant_categories', 'most_error_prone', 'cleanest', 'recommendations']
payload["error_rate"]                     # 0.0
payload["evidenced"]                      # 1
```

Rebuild the report from JSON with the exported dataclasses —
`SpellingCorpusReport(**{k: v for k, v in payload.items() if k !=
"documents"})` plus one `SpellingDoc(...)` per entry of
`payload["documents"]` (wrap each entry's `corrections` dicts in
`SpellingCorrection(**c)`).

## 9. CLI session

The `spellingreport` command reads a file (one document per line; blank
lines are skipped) and prints the corpus report:

```bash
cat texts.txt
# بالزبط الاعلام مسئول مسئولية المشروع.
# الاقتصاد يدفع التنمية والافراد يستفيدون.
# انسان يتعلم من اخطائه علي مدار الرحله
# ...

python -m aranorm.cli spellingreport -f texts.txt
# Documents        : 4
# Error load       : 7 issue(s) over 17 word(s) — error rate 0.4118
# Mean correct     : 0.5714 (spread 0.2650)
# Triage entry     : most error prone #0 / cleanest #1
# Corrections      : الاعلام->الإعلام, انسان->إنسان, بالزبط->بالضبط, علي->على, مسئول->مسؤول, مسئولية->مسؤولية, والافراد->والأفراد
# Categories       : typo=3, waw=2, alef=1, hamza=1
# Evidenced        : 3 + 1 without spelling evidence
# Documents        :
#   #0 — 4 issue(s) over 5 word(s), correct 0.20: بالضبط الإعلام مسؤول مسؤولية المشروع.
#   #1 — 1 issue(s) over 5 word(s), correct 0.80: الاقتصاد يدفع التنمية والأفراد يستفيدون.
#   #2 — 2 issue(s) over 7 word(s), correct 0.71: إنسان يتعلم من اخطائه على مدار الرحله
#   #3 — 0 issue(s) over 0 word(s), correct 1.00: ...
# Recommendations  :
#   - 1 document(s) carry no spelling evidence — review them individually with analyze_spelling().
#   - Document at index 0 is the most error prone (correct ratio 0.20) — more than half of its words carry a correction; run the spelling pass and keep its corrected_text before downstream modeling.
# Summary          : Spelling: 4 text(s) — 3 with spelling evidence + 1 without; error rate 0.4118; most error prone at index 0.

python -m aranorm.cli spellingreport -f texts.txt --json   # machine-readable, echoes "texts"
```

## 10. Recipes

**Correction-pass triage** — route the corpus through the correction
pass starting at the document that needs it most, keeping the
`corrected_text` as the audit trail:

```python
from aranorm import corpus_spelling

texts = [
    "بالزبط الاعلام مسئول مسئولية المشروع.",
    "الاقتصاد يدفع التنمية والافراد يستفيدون.",
    "انسان يتعلم من اخطائه علي مدار الرحله",
]
report = corpus_spelling(texts)
report.most_error_prone                   # 0 — correct this one first
report.documents[0].corrected_text        # 'بالضبط الإعلام مسؤول مسؤولية المشروع.'
report.dominant_categories                # {'typo': 2, 'waw': 2} — where the effort goes
```

**Systematic-source audit** — one misspelling repeated across documents
is a source problem, not a text problem; the report names it:

```python
report = corpus_spelling(["مسئول الامر", "مسئولية الوزير", "مسئولية الطبيب"])
report.dominant_corrections[0]            # 'مسئولية->مسؤولية' — carried by two documents
report.recommendations[0]
# '"مسئولية" is corrected to "مسؤولية" 2 time(s) across the corpus — if the misspelling is systematic, fix it at the source before re-ingesting.'
```

**Pre-processing gate** — a clean corpus feeds modeling directly; a
dirty one should pass through the correction stage first:

```python
gate = corpus_spelling(["الاقتصاد يدفع التنمية", "العلم نور والعمل ثمرة"])
gate.error_rate                           # 0.0
gate.recommendations[0]
# 'The corpus is already clean (error rate 0.0000) — treat it as publication-ready; keep the per-document corrected_text for audit purposes.'
```

**Unevidenced audit** — documents without a single Arabic letter carry no
spelling evidence; the report keeps them out of every aggregate and points
at them for a manual review:

```python
report = corpus_spelling(["...", "hello world", "", "123 456"])
report.evidenced                          # 0
report.unevidenced                        # 4
report.recommendations[0]
# 'No spelling evidence in any document — the texts may be empty or wordless; verify with analyze_spelling() on individual documents.'
```

## 11. Notes for AI agents

- Import path: `from aranorm import corpus_spelling` (the analysis
  namespace exposes `analyze_corpus_spelling`, `SpellingCorpusAnalyzer`,
  `SpellingCorpusReport`, `SpellingDoc`, `SPELLING_CORRECTION_LIMIT`,
  `ERROR_PRONE_DOC_THRESHOLD` and `CLEAN_CORPUS_THRESHOLD`).
- One call, no setup, no models: `corpus_spelling(texts)` accepts any
  iterable of `str` (list, generator, file lines) and returns a
  `SpellingCorpusReport` carrying `to_dict()` / `to_json()` / `summary()`.
- The report is **position-addressed**: per-document evidence lives in
  `report.documents[i]` (with `index`); the echoed `original_text` is
  deliberately not carried — every other `SpellingReport` field is,
  field-identical to `analyze_spelling(t)`.
- Error-rate semantics: `total_issues / total_words` over the documents
  with evidence; `mean_correct_ratio` and `correct_ratio_std` run over the
  documents **with evidence** only; the unevidenced (no Arabic letter at
  all) are excluded from every aggregate and counted in `unevidenced`.
- Ties: triage endpoints → earlier input index; dominant corrections →
  lexicographically earlier pair. All aggregates are deterministic; the
  same corpus produces byte-identical JSON in every process.
- Capability manifest: `aranorm.capabilities()["corpus_spelling"]` carries
  the section (engines, defaults, aggregates, unevidenced rule).
- CLI: `python -m aranorm.cli spellingreport -f FILE [--json]`.
- Stable facts (1.64.0): 333 top-level named exports, 80 CLI commands,
  202 analysis-namespace names, 33 top-level one-shot `analyze_*`
  functions.

## 12. FAQ

**Does the corpus layer re-tune the spell-checker?** No — it runs the
exact default `SpellingAnalyzer` over the exact rule table of
`SpellingProcessor` (whole-word, unambiguous, high-precision
corrections); zero drift with `analyze_spelling()` is test-pinned.

**Why is an empty document not "1.0 correct ratio" in the corpus
aggregates?** The checker's zero-content default (zero issues over zero
words with the flattering `correct_ratio == 1.0`) is not a measurement. A
document without a single Arabic letter carries no spelling evidence; the
corpus layer reports it as unevidenced instead of folding a fake 1.0 into
the mean.

**Why can `mean_correct_ratio` differ from `1 - error_rate`?**
`mean_correct_ratio` averages per-document ratios (each document weighs
equally); `1 - error_rate` is total clean words / total words (long
documents weigh proportionally). Both are reported because they answer
different questions: the typical document vs the typical word.

**Does the corpus layer count duplicate corrections?** Yes —
`total_issues` counts every applied occurrence (a pair applied twice in
one document counts twice), while `distinct_corrections` counts the
distinct `word->replacement` pairs. `dominant_corrections` ranks by
occurrence, so a systematic misspelling rises to the top naturally.

**Is it deterministic?** Yes — rule-based, no randomness; repeated calls
and cross-process runs yield byte-identical JSON.

**What is the difference from corpus_quality()?**
`corpus_quality()` answers "how well is every document written" (the
composite cleanliness view with eight weighted components);
`corpus_spelling()` answers the narrower orthography question (which
words are misspelled, where, how often, which category). Both run over
the same corpus with the same zero-drift contract.
