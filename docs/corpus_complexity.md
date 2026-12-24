# One-call corpus complexity — `corpus_complexity()`

**Since 1.61.0** · zero dependencies · deterministic · zero drift with `analyze_complexity()`

## Contents

- [1. Why a corpus complexity surface](#1-why-a-corpus-complexity-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the complexity surface](#4-zero-drift-with-the-complexity-surface)
- [5. Labels, ties and the unevidenced honesty rule](#5-labels-ties-and-the-unevidenced-honesty-rule)
- [6. corpus_complexity() vs analyze_complexity() vs cluster() vs summarize()](#6-corpus_complexity-vs-analyze_complexity-vs-cluster-vs-summarize)
- [7. Validation and empty input](#7-validation-and-empty-input)
- [8. JSON serialization](#8-json-serialization)
- [9. CLI session](#9-cli-session)
- [10. Recipes](#10-recipes)
- [11. Notes for AI agents](#11-notes-for-ai-agents)
- [12. FAQ](#12-faq)

## 1. Why a corpus complexity surface

The lexis toolkit has always answered the single-document question —
`analyze_complexity(text)` profiles how morphologically dense **one**
Arabic text is (diacritic-insensitive average word length, fused-form
share, per-length distribution, the `simple` / `moderate` / `complex`
label). But every corpus curator, content-desk triage and
preprocessing pipeline asks the **collection** question, and until now
you had to hand-roll it:

> *how morphologically demanding is every document, which complexity
> does the corpus lean towards, and which documents carry no
> complexity evidence at all?*

`corpus_complexity(texts)` answers it in **one call** over the exact
default `ComplexityAnalyzer` engine: per-document verdicts with zero
drift, plus the corpus aggregates the single-text surface never
computed as one report — the corpus-wide per-label totals in canonical
label order (`simple` → `moderate` → `complex`), the mean word length
over all documents, the mean fused ratio over the documents with
evidence, the dominant complexity label with its document count, the
most-complex and least-complex documents as triage entry points, the
honest evidenced / unevidenced split and deterministic recommendations.

## 2. Quick start

```python
from aranorm import corpus_complexity

corpus = [
    "الطاقة الشمسية مصدر مهم للطاقة النظيفة",
    "طاقة الرياح طاقة نظيفة ومتجددة",
    "الطاقة المتجددة تطوير مهم للمستقبل",
    "أهلاً يا صديقي شلونك اليوم",
    "",
    "... !!! ؟؟؟",
]

report = corpus_complexity(corpus)        # one call over the whole collection
report.texts_count                        # 6
report.label_counts                       # {'simple': 0, 'moderate': 1, 'complex': 3}
report.mean_avg_word_length               # 3.4833 — mean over ALL documents
report.mean_fused_ratio                   # 0.4167 — mean over the evidenced
report.dominant_label                     # 'complex' — the corpus' leaning
report.dominant_count                     # 3
report.most_complex                       # 2 — triage entry point (highest avg length)
report.least_complex                      # 3 — triage entry point (lowest evidenced avg length)
(report.evidenced, report.unevidenced)    # (4, 2)
report.summary()
# 'Complexity: 6 text(s) — dominant label "complex" (3 doc(s)); mean word length 3.48; 4 with complexity evidence + 2 without.'
```

## 3. Reading the report

**Per-document layer** — `report.documents` keeps input order; each
`ComplexityDoc` carries the diacritic-insensitive `avg_word_length`,
`max_word_length`, the `fused_ratio` share, the per-length
`length_distribution`, the content `word_count` and the complexity
`label` — field-identical to `analyze_complexity(t).to_dict()` plus
the `index`:

```python
doc = report.documents[0]
doc.index                                 # 0
doc.avg_word_length                       # 5.5
doc.max_word_length                       # 7
doc.fused_ratio                           # 0.6666666666666666
doc.length_distribution                   # {6: 2, 7: 2, 4: 1, 3: 1}
doc.word_count                            # 6
doc.label                                 # 'complex'
report.documents[0].to_dict()
# {'index': 0, 'avg_word_length': 5.5, 'max_word_length': 7,
#  'fused_ratio': 0.6667,
#  'length_distribution': {'6': 2, '7': 2, '4': 1, '3': 1},
#  'word_count': 6, 'label': 'complex'}
report.documents[3].to_dict()
# {'index': 3, 'avg_word_length': 4.2, 'max_word_length': 5,
#  'fused_ratio': 0.0,
#  'length_distribution': {'4': 1, '2': 1, '5': 3},
#  'word_count': 5, 'label': 'moderate'}
```

**Corpus layer** — the aggregates computed once over the collection:

- `label_counts` — corpus-wide per-label document totals in the
  canonical label order; the shape never depends on the input and the
  three entries always sum to `evidenced`.
- `mean_avg_word_length` — mean average word length over **all**
  documents; documents without complexity evidence contribute 0.0.
- `mean_fused_ratio` — mean fused-form share over the documents with
  evidence.
- `dominant_label` / `dominant_count` — the label carried by the most
  documents; ties resolve to the earlier canonical label.
- `most_complex` / `least_complex` — triage entry points (highest /
  lowest average word length among documents with evidence); ties
  resolve to the earlier index.
- `evidenced` / `unevidenced` — the honest split.
- `recommendations` — deterministic, actionable next steps.

## 4. Zero drift with the complexity surface

The corpus layer runs the exact default `ComplexityAnalyzer` engine —
no tuned copy, no simplified proxy. Every per-document verdict is
field-identical to `analyze_complexity(t)`:

```python
from aranorm.analysis.complexity_analyzer import analyze_complexity

corpus = ["الطاقة الشمسية مصدر مهم للطاقة النظيفة", "مرحبا"]
report = corpus_complexity(corpus)
for i, text in enumerate(corpus):
    expected = {"index": i, **analyze_complexity(text).to_dict()}
    assert report.documents[i].to_dict() == expected      # passes
```

That means any routing decision you make from the corpus report is
backed by the same numbers the single-text surface reports — no drift
between the two layers.

## 5. Labels, ties and the unevidenced honesty rule

**Canonical label order** — `COMPLEXITY_LABELS == ("simple", "moderate",
"complex")`. The `label_counts` dict always carries all three keys in
this order (zero entries included), so reports are comparable across
corpora and the shape never depends on the input.

**Dominant-label ties** — a tie on the document count resolves to the
earlier canonical label: a 1-1 simple/moderate tie leans **simple**.

**Triage ties** — `most_complex` and `least_complex` compare average
word lengths over the documents with evidence in input order, so the
**earlier index wins** any tie; when all evidenced documents share the
same length the two endpoints coincide.

**The unevidenced honesty rule** — the engine defaults a document with
no content words to label `"simple"` with zero metrics. The corpus
layer refuses to treat that default as a verdict: a document with
`word_count == 0` (empty, punctuation-only or Latin-only — the engine
drops pure-Latin fragments) is **not bucketed** into `label_counts`
and is reported as *without complexity evidence*:

```python
report = corpus_complexity(["الطاقة الشمسية مصدر مهم", "hello world", ""])
report.documents[1].word_count             # 0
report.documents[1].label                  # 'simple' (the engine's zero-text default)
report.label_counts["simple"]              # 0 — NOT bucketed as evidence
report.evidenced                           # 1
report.unevidenced                         # 2
```

The same rule protects a mixed-script document: Latin fragments are
dropped before the length statistics, so `"هذا نص عربي hello"` is
profiled over its Arabic content words only.

## 6. corpus_complexity() vs analyze_complexity() vs cluster() vs summarize()

- `analyze_complexity(text)` — one text in, one verdict out. Use it to
  verify an individual document the corpus layer flagged.
- `corpus_complexity(texts)` — the collection question: per-document
  verdicts + corpus aggregates + triage + recommendations in one call.
- `cluster(texts)` — groups documents by vocabulary overlap; it does
  not measure morphological density. Route by `label_counts`, then
  group same-difficulty documents with `cluster()` if needed.
- `summarize(text)` — condenses a document; the natural next step for
  the `most_complex` entry point when the corpus leans complex.
- `search(texts, query)` — ranks sentences against a query; use it to
  inspect the wording inside a uniform or leaning corpus.

## 7. Validation and empty input

Identical to every corpus one-call surface: an empty iterable is valid
and yields an empty report; a single `str` and non-`str` members raise
`InvalidTextError`:

```python
from aranorm.exceptions import InvalidTextError

corpus_complexity([]).texts_count          # 0
corpus_complexity([]).summary()            # 'Empty corpus.'
corpus_complexity([]).dominant_label       # None

try:
    corpus_complexity("نص مفرد")
except InvalidTextError:
    ...                                    # a bare str is not a corpus

corpus_complexity(["نص عربي", 42])         # InvalidTextError: document at index 1 is int, expected str
```

## 8. JSON serialization

`to_dict()` / `to_json()` are deterministic and byte-identical across
processes for the same corpus:

```python
import json
from aranorm import corpus_complexity

report = corpus_complexity(["طاقة نظيفة ومتجددة", ""])
payload = json.loads(report.to_json())
payload["label_counts"]                    # {'simple': 0, 'moderate': 0, 'complex': 1}
payload["mean_avg_word_length"]            # 2.6667
payload["documents"][0]["length_distribution"]
# {'4': 1, '5': 1, '7': 1}
```

Rebuild the report from JSON with the exported dataclasses —
`ComplexityCorpusReport(**{k: v for k, v in payload.items() if k !=
"documents"})` plus one `ComplexityDoc` per entry of
`payload["documents"]` (note `length_distribution` keys come back as
strings from JSON; rebuild them as `int`).

## 9. CLI session

The `complexityreport` command reads a file (one document per line)
and prints the corpus report:

```bash
cat texts.txt
# الطاقة الشمسية مصدر مهم للطاقة النظيفة
# طاقة الرياح طاقة نظيفة ومتجددة
# الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات
# مرحبا

python -m aranorm.cli complexityreport -f texts.txt
# Documents        : 4
# Labels           : simple 0 / moderate 1 / complex 3
# Mean word length : 5.2062
# Mean fused ratio : 0.3917
# Triage entry     : most complex #0 / least complex #3
# Evidenced        : 4 + 0 without complexity evidence
# Documents        :
#   #0 — complex, avg len 5.50, fused 0.67 (6 word(s))
#   #1 — complex, avg len 5.20, fused 0.40 (5 word(s))
#   #2 — complex, avg len 5.12, fused 0.50 (8 word(s))
#   #3 — moderate, avg len 5.00, fused 0.00 (1 word(s))
# Recommendations  :
#   - Mixed-complexity corpus — route documents by their label_counts, group similar documents with cluster(), or rank sentences with search().
#   - The corpus leans complex — simplify the densest documents first (start at index 0) or condense them with summarize().
# Summary          : Complexity: 4 text(s) — dominant label "complex" (3 doc(s)); mean word length 5.21; 4 with complexity evidence + 0 without.

python -m aranorm.cli complexityreport -f texts.txt --json   # machine-readable, echoes "texts"
```

## 10. Recipes

**Simplify-first triage** — route the corpus, then act on the densest
document first:

```python
from aranorm import corpus_complexity

corpus = [
    "استفاد المستثمرون من التطورات التقنية المتسارعة التي أعادت تشكيل أسواق الطاقة المتجددة على مستوى العالم خلال العقد الأخير",
    "ذهب الولد إلى المدرسة ورجع إلى البيت قبل الظهر",
    "أعلنت الوزارة عن خطة إصلاح شاملة تستهدف إعادة هيكلة القطاع بما يخدم التنمية المستدامة",
    "أكل أحمد خبزا",
]
report = corpus_complexity(corpus)
report.label_counts                        # {'simple': 1, 'moderate': 1, 'complex': 2}
report.most_complex                        # 0 — the densest document
report.dominant_label                      # 'complex'
# report.recommendations[1]
# 'The corpus leans complex — simplify the densest documents first (start at index 0) or condense them with summarize().'
```

**Unevidenced audit** — audit the documents the corpus could not
profile before drawing any conclusion:

```python
unevidenced = [i for i, d in enumerate(report.documents) if d.word_count == 0]
```

**Pre-embedding gate** — a complex-leaning corpus often benefits from a
normalization + summarization pass before vector storage; use
`report.most_complex` as the starting index and `label_counts` as the
route map.

**Curriculum sequencing** — order documents from `least_complex` to
`most_complex` to build a graded reading path over the collection.

## 11. Notes for AI agents

- Import path: `from aranorm import corpus_complexity` (the analysis
  namespace exposes `analyze_corpus_complexity` and
  `COMPLEXITY_LABELS`).
- One call, no setup, no models: `corpus_complexity(texts)` accepts any
  iterable of `str` (list, generator, file lines) and returns a
  `ComplexityCorpusReport` carrying `to_dict()` / `to_json()` /
  `summary()`.
- The report is **position-addressed**: per-document evidence lives in
  `report.documents[i]` (with `index`), the echoed text is not carried.
- Label semantics: the engine's zero-text default is `"simple"`, but the
  corpus layer buckets only documents with `word_count > 0` —
  `label_counts` always sums to `evidenced`, and `unevidenced` covers
  empty / punctuation-only / Latin-only documents.
- Ties: dominant label → earlier canonical label; triage endpoints →
  earlier input index. All aggregates are deterministic; the same
  corpus produces byte-identical JSON in every process.
- Capability manifest: `aranorm.capabilities()["corpus_complexity"]`
  carries the section (engines, defaults, aggregates, unevidenced rule).
- CLI: `python -m aranorm.cli complexityreport -f FILE [--json]`.
- Stable facts (1.61.0): 321 top-level named exports, 77 CLI commands,
  182 analysis-namespace names, 33 top-level one-shot `analyze_*`
  functions.

## 12. FAQ

**Does the corpus layer re-tune the engine?** No — it runs the exact
default `ComplexityAnalyzer` (`complex_threshold=5.0`,
`simple_threshold=4.0`, `fused_length=6`); zero drift with
`analyze_complexity()` is test-pinned.

**Why is an empty document not "simple" in the corpus totals?** The
engine's zero-text default label is `"simple"`, but a document without
content words carries no measurement. The corpus layer reports it as
without complexity evidence instead of a confident verdict.

**How do I get the raw per-document distributions?**
`report.documents[i].length_distribution` — keys are letter counts
capped at 8, values are frequencies, exactly as the engine reports.

**Is it deterministic?** Yes — rule-based, no randomness; repeated
calls and cross-process runs yield byte-identical JSON.

**Does it handle mixed Arabic/Latin text?** Pure-Latin fragments are
dropped before the statistics; the profile covers the Arabic content
words only. A Latin-only document is unevidenced.

**Where does the JSON come back with string distribution keys?**
JSON object keys are always strings; rebuild `length_distribution`
with `{int(k): v for k, v in payload.items()}` when reconstructing.
