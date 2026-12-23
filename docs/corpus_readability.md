# One-call corpus readability — `corpus_readability()`

**Since 1.57.0** · zero dependencies · deterministic · zero drift with `analyze_readability()`

## Contents

- [1. Why a corpus readability surface](#1-why-a-corpus-readability-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the assessment toolkit](#4-zero-drift-with-the-assessment-toolkit)
- [5. Dominant label, ties and the unevidenced honesty rule](#5-dominant-label-ties-and-the-unevidenced-honesty-rule)
- [6. corpus_readability() vs analyze_readability() vs quality() vs batch()](#6-corpus_readability-vs-analyze_readability-vs-quality-vs-batch)
- [7. Validation and empty input](#7-validation-and-empty-input)
- [8. JSON serialization](#8-json-serialization)
- [9. CLI session](#9-cli-session)
- [10. Recipes](#10-recipes)
- [11. Notes for AI agents](#11-notes-for-ai-agents)
- [12. FAQ](#12-faq)

## 1. Why a corpus readability surface

The assessment toolkit has always answered the single-document question —
`analyze_readability(text)` returns the 0–100 FARS score and the difficulty
label of **one** text. But every content-desk triage, curriculum builder and
simplification pipeline asks the **collection** question, and until now you
had to hand-roll it:

> *how hard is every document to read, which difficulty does the corpus lean
> towards, and which documents carry no readability evidence at all?*

`corpus_readability(texts)` answers it in **one call** over the exact default
`ArabicReadabilityAnalyzer` engine: per-document verdicts with zero drift,
plus the corpus aggregates — the corpus-wide per-label totals in canonical
label order, the mean score with its spread, the dominant difficulty label,
the easiest / hardest documents as triage entry points, the honest evidenced
/ unevidenced split and deterministic recommendations.

## 2. Quick start

```python
from aranorm import corpus_readability

corpus = [
    "ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.",
    "أعلنت الوزارة عن خطة إصلاح شاملة تستهدف إعادة هيكلة القطاع بما يخدم التنمية المستدامة عبر سنوات قادمة.",
    "...",
    "سُئل الوزيرُ عن قرارِ المجلسِ الذي اعتُمد بالأمسَ فأجابَ بأن التنسيقَ يجري بين الجهاتِ المعنية كافةً لضمان التنفيذ.",
    "سعيدة جداً بالنجاح اليوم.",
    "الكتاب الكتاب الكتاب الكتاب الكتاب الكتاب الكتاب الكتاب.",
]

report = corpus_readability(corpus)       # one call over the whole collection
report.texts_count                        # 6
report.dominant_label                     # 'easy'
report.dominant_count                     # 2
report.mean_score                         # 53.9783
report.score_std                          # 27.6717
report.easiest                            # 5 — triage entry point
report.hardest                            # 3 — triage entry point
(report.evidenced, report.unevidenced)    # (5, 1)
report.summary()
# 'Readability: 6 text(s) — dominant label "easy" (2 doc(s)); mean score 53.98; 5 with readability evidence + 1 without.'
```

## 3. Reading the report

**Per-document layer** — `report.documents` keeps input order; each
`ReadabilityDoc` carries the 0–100 FARS score, the difficulty label and every
sentence / word / vocabulary / complexity metric — field-identical to
`analyze_readability(t)` apart from the echoed `text_preview`:

```python
doc = report.documents[0]
doc.score                                 # 72.22
doc.readability_label                     # 'easy'
doc.sentence_count                        # 1
doc.word_count                            # 9
doc.avg_sentence_length                   # 9.0
doc.max_sentence_length                   # 9
doc.type_token_ratio                      # 0.8889
doc.hapax_ratio                           # 0.875
doc.diacritic_ratio                       # 0.0
doc.detail
# {'sentence_length_score': 100.0, 'word_length_score': 100.0, 'vocabulary_score': 11.11,
#  'complexity_score': 100.0, 'diacritic_score': 0.0}
```

**Corpus layer** — the aggregates the toolkit never computed as one report:

```python
report.label_counts
# {'very_easy': 1, 'easy': 2, 'moderate': 2, 'complex': 0, 'very_complex': 0}
```

`label_counts` is always in the canonical label order (`very_easy`, `easy`,
`moderate`, `complex`, `very_complex`) — the shape never depends on the
input, and the five buckets always sum to `evidenced`.  Documents without
readability evidence (label `unknown`) are *not* buckets here; the
`unevidenced` count covers them.  `mean_score` runs over **all** documents
(unevidenced ones contribute 0.0); `mean_sentence_length` and
`mean_type_token_ratio` average over the documents **with** evidence.

## 4. Zero drift with the assessment toolkit

The surface reuses the exact `ArabicReadabilityAnalyzer` engine the
assessment toolkit has always exposed — the per-document fields agree
field-for-field with `analyze_readability(t)` (minus the echoed
`text_preview`, plus `index`):

```python
from aranorm import analyze_readability

doc = report.documents[3]
engine = analyze_readability(corpus[3])
{key: value for key, value in doc.to_dict().items() if key != "index"} == engine.to_dict()
# True — score, label, all metrics and the detail sub-scores agree
```

## 5. Dominant label, ties and the unevidenced honesty rule

`dominant_label` is the label carried by the most documents; ties resolve to
the **earlier canonical label** (`very_easy` before `easy` before `moderate`
before `complex` before `very_complex`) — a tie between `easy` and
`moderate` therefore leans *easier*:

```python
tie = corpus_readability(corpus)
tie.label_counts["easy"]                  # 2
tie.label_counts["moderate"]              # 2
tie.dominant_label                        # 'easy' — the earlier canonical label wins the 2-2 tie
```

`easiest` / `hardest` are the highest / lowest scored evidenced documents
(earlier index wins ties; `None` when no document carries evidence):

```python
twin = corpus_readability([
    "ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.",
    "ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.",
])
twin.easiest                              # 0 — same score twice, the earlier index wins
twin.hardest                              # 0
```

An empty or wordless document (label `unknown`, score 0.0) is reported as
**without readability evidence** — nothing is invented for it, and the
recommendations route deterministically:

```python
corpus_readability(["الاجتماع يوم الاثنين", "...", "!!! ؟؟؟"]).recommendations
# ['2 document(s) carry no readability evidence — review them individually with analyze_readability().',
#  'The corpus reads uniformly "easy" — route it as a uniform-difficulty collection or inspect the wording with search().',
#  'The corpus leans easy — ready for a broad audience; keep an eye on the hardest document (index 0).']
```

The full recommendation catalogue (each rule is deterministic):

```python
corpus_readability([
    "الكتاب مفيد للجميع.",
    "ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.",
    "سعيدة جداً بالنجاح اليوم.",
]).recommendations
# ['The corpus reads uniformly "easy" — route it as a uniform-difficulty collection or inspect the wording with search().',
#  'The corpus leans easy — ready for a broad audience; keep an eye on the hardest document (index 0).']

corpus_readability([
    "استطاعت اللجنةُ التي شُكّلت من أجل صياغة التوصياتِ التي أقرها المجلسُ أن تنهي عملها الذي استغرق شهوراً طويلة قبل أن يُعلن عن النتائج التي وصلت إليها لأن كل الأعضاء الذين شاركوا كانوا متفانين في أداء مهامهم.",
    "تشير الدراساتُ التي أجرتها المؤسسةُ إلى أن الطلابَ الذين يواجهون صعوباتٍ في القراءةِ عندما تكون النصوصُ التي تُعرض عليهم معقدةً يحتاجون إلى تدخلاتٍ تعليميةٍ مُصممةٍ بعنايةٍ لأن التطورَ الذي يحدث للطالبَ يعتمد على الطريقةِ التي يُقدَّم بها المحتوىُ وتفاعلِ المعلمين معه.",
]).recommendations
# ['The corpus reads uniformly "complex" — route it as a uniform-difficulty collection or inspect the wording with search().',
#  'The corpus leans complex — simplify the hardest documents first (start at index 0) or condense them with summarize().']

corpus_readability(["...", "!!! ؟؟؟", ""]).recommendations
# ['No readability evidence in any document — the texts may be empty or wordless; verify with analyze_readability() on individual documents.']
```

## 6. corpus_readability() vs analyze_readability() vs quality() vs batch()

| Surface | Scope | Question |
| --- | --- | --- |
| `analyze_readability(text)` | one text | the 0–100 FARS score and difficulty label of a single document |
| `corpus_readability(texts)` | a collection | per-document scores + corpus-wide label totals, mean score with spread, dominant label, easiest/hardest triage entry points |
| `quality(text)` | one text | a separate quality profile (encoding, spacing, correctness) — *correctness*, not *difficulty* |
| `batch(texts)` | a collection | normalization + per-document quality profile with no corpus difficulty layer |

Chain them: `corpus_readability()` routes, `analyze_readability()` inspects
one document, `summarize()` condenses the hardest, `cluster()` groups by
vocabulary, `search()` ranks inside a route.

## 7. Validation and empty input

The same contract as the other corpus one-calls — a bare `str` is rejected,
non-`str` members raise with the index, an empty iterable is a valid zero
report:

```python
corpus_readability("نص واحد مفرد")
# InvalidTextError: corpus_readability() expects an iterable of str documents, got a single str

corpus_readability(["نص سليم", 123])
# InvalidTextError: document at index 1 is int, expected str

empty = corpus_readability([])
empty.texts_count                         # 0
empty.label_counts
# {'very_easy': 0, 'easy': 0, 'moderate': 0, 'complex': 0, 'very_complex': 0}
empty.dominant_label                      # None
empty.easiest                             # None
empty.hardest                             # None
empty.summary()                           # 'Empty corpus.'
```

## 8. JSON serialization

```python
payload = report.to_dict()
sorted(payload)
# ['documents', 'dominant_count', 'dominant_label', 'easiest', 'evidenced', 'hardest',
#  'label_counts', 'mean_score', 'mean_sentence_length', 'mean_type_token_ratio',
#  'recommendations', 'score_std', 'texts_count', 'unevidenced']
report.to_json()                          # JSON string, byte-identical per corpus in every process
report.documents[0].to_dict()
# {'index': 0, 'score': 72.22, 'readability_label': 'easy',
#  'sentence_count': 1, 'word_count': 9, 'unique_words': 8,
#  'avg_sentence_length': 9.0, 'max_sentence_length': 9,
#  'sentence_length_variance': 0.0, 'avg_word_length': 4.33,
#  'long_word_ratio': 0.2222, 'type_token_ratio': 0.8889,
#  'hapax_ratio': 0.875, 'diacritic_ratio': 0.0,
#  'complexity_marker_count': 0, 'connector_count': 0,
#  'detail': {'sentence_length_score': 100.0, 'word_length_score': 100.0,
#             'vocabulary_score': 11.11, 'complexity_score': 100.0,
#             'diacritic_score': 0.0}}
```

## 9. CLI session

```console
$ cat readers.txt
ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.
أعلنت الوزارة عن خطة إصلاح شاملة تستهدف إعادة هيكلة القطاع بما يخدم التنمية المستدامة عبر سنوات قادمة.
...
سُئل الوزيرُ عن قرارِ المجلسِ الذي اعتُمد بالأمسَ فأجابَ بأن التنسيقَ يجري بين الجهاتِ المعنية كافةً لضمان التنفيذ.
سعيدة جداً بالنجاح اليوم.
الكتاب الكتاب الكتاب الكتاب الكتاب الكتاب الكتاب الكتاب.

$ aranorm readabilityreport -f readers.txt
Documents        : 6
Dominant label   : easy (2 doc(s))
Mean score       : 53.98 (std 27.67)
Triage entry     : easiest #5 / hardest #3
Evidenced        : 5 + 1 without readability evidence
Label totals     :
  very_easy   : 1
  easy        : 2
  moderate    : 2
  complex     : 0
  very_complex: 0
Documents        :
  #0 — 72.22 easy — 1 sentence(s) 9 word(s)
  #1 — 49.50 moderate — 1 sentence(s) 17 word(s)
  #2 — 0.00 unknown — 0 sentence(s) 0 word(s)
  #3 — 46.15 moderate — 1 sentence(s) 20 word(s)
  #4 — 70.50 easy — 1 sentence(s) 4 word(s)
  #5 — 85.50 very_easy — 1 sentence(s) 8 word(s)
Recommendations  :
  - 1 document(s) carry no readability evidence — review them individually with analyze_readability().
  - Mixed-difficulty corpus — route documents by their label_counts, group same-difficulty documents with cluster(), or rank sentences with search().
  - The corpus leans easy — ready for a broad audience; keep an eye on the hardest document (index 3).
Summary          : Readability: 6 text(s) — dominant label "easy" (2 doc(s)); mean score 53.98; 5 with readability evidence + 1 without.
```

`--json` prints the full payload plus a `"texts"` echo of the input documents
(zero drift with the API). A missing file exits 1 with the reason on stderr;
blank lines are skipped.

## 10. Recipes

**Simplify-first triage.** Route the hardest document for simplification
before anything else:

```python
hardest_doc = report.hardest              # 3
hardest_text = corpus[hardest_doc]
report.documents[hardest_doc].detail
# {'sentence_length_score': 50.0, 'word_length_score': 100.0, 'vocabulary_score': 0.0,
#  'complexity_score': 50.0, 'diacritic_score': 11.49}
```

`summarize()` condenses it; `analyze_readability()` pinpoints which of the
five components drags the score down (here: sentence length and vocabulary).

**Rank inside a difficulty route.** Bucket the corpus by label, then rank
inside each bucket with `search()`:

```python
from aranorm import search

hard_bucket = [corpus[3]]
easy_bucket = [corpus[0], corpus[4], corpus[5]]
hits = search([corpus[3], corpus[4], corpus[5]], "الوزير المجلس التنسيق")
[(h.index, round(h.score, 4)) for h in hits.hits]   # [(0, 2.1636)]
hits.matched_docs                         # 1
```

**Curriculum sequencing.** `label_counts` + `easiest`/`hardest` give the
reading order for learners: start near `easiest`, finish near `hardest`.

**Audience gate before publishing.** An easy-dominant corpus is ready for a
broad audience; the recommendation still names the watchpoint document
(`hardest`) so a single dense outlier never ships unnoticed.

## 11. Notes for AI agents

- Import once: `from aranorm import corpus_readability` — one call over any iterable of `str` documents (list, generator, file lines).
- Zero drift: the per-document fields equal `analyze_readability(doc).to_dict()` field-for-field (minus the echoed `text_preview`, plus `index`); do not re-implement aggregation on top of `analyze_readability` loops — the corpus aggregates (`label_counts`, `mean_score`, `score_std`, `dominant_label`, `easiest`, `hardest`, `evidenced`/`unevidenced`) are already computed deterministically.
- `label_counts` is in the fixed canonical label order regardless of input and always sums to `evidenced`; treat `dominant_label` as a leaning, not a truth — check `dominant_count` and `mean_score` before acting.
- `easiest` and `hardest` are **indices into the input list** (or `None` when no document carries evidence) — resolve them against `report.documents[idx]`.
- The `evidenced` / `unevidenced` split on readability evidence: an empty or wordless document (label `unknown`, score 0.0) is *without readability evidence*, never a confident verdict.
- A complex/very_complex-dominant corpus adds the simplify-first recommendation routing to `summarize()`; an easy-dominant corpus adds the broad-audience recommendation naming the watchpoint.
- `InvalidTextError` for a bare `str` (pass a one-element list) or non-`str` members (the error names the index).
- Empty iterables are valid and produce the honest zero report (with the canonical all-zero `label_counts` skeleton); there is no exception to catch around empty input.
- `report.summary()` is a one-line deterministic description safe for logs and agent traces.
- The CLI command `aranorm readabilityreport -f FILE [--json]` routes through the same surface — JSON output equals `to_dict()` plus the `"texts"` echo.

## 12. FAQ

**Does corpus_readability() use a model?**
No. It runs the built-in heuristic readability engine (`ArabicReadabilityAnalyzer`, five weighted components — sentence length 30%, word length 20%, vocabulary richness 20%, complexity markers 20%, diacritic density 10%) over every document — no models, no network, fully deterministic.

**Why did my document score 0.0 with label "unknown"?**
The engine found no Arabic words (empty text, punctuation only, or a script outside the Arabic ranges). Such a document is reported as *without readability evidence* — it never counts toward `label_counts`, `dominant_label`, `easiest` or `hardest`, and it contributes 0.0 to `mean_score`.

**What counts toward dominant_label — scores or documents?**
Documents. `label_counts` and `dominant_count` count documents per label; `evidenced`/`unevidenced` also count documents; `mean_score` aggregates scores. A few extreme documents can sit far from the dominant label — read `score_std` to judge the spread.

**Why is the easiest document's label not "very_easy"?**
Labels are per-document bins; `easiest` is the *highest scored* evidenced document whatever its bin. A corpus of documents all scoring in the 60–79 range still has an `easiest` document labeled `easy`.

**Is the report deterministic?**
Yes — no models, no randomness; the same corpus yields byte-identical `to_json()` in every process (regression-locked under three `PYTHONHASHSEED` values).

**How does it differ from quality()?**
`quality()` profiles *correctness* (encoding, spacing, symbol hygiene) per document; `corpus_readability()` profiles *difficulty* (how hard the language is to read) per document and adds the corpus difficulty layer.
