# One-call corpus quality — `corpus_quality()`

**Since 1.62.0** · zero dependencies · deterministic · zero drift with `quality()`

## Contents

- [1. Why a corpus quality surface](#1-why-a-corpus-quality-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the quality surface](#4-zero-drift-with-the-quality-surface)
- [5. Bands, ties and the unevidenced honesty rule](#5-bands-ties-and-the-unevidenced-honesty-rule)
- [6. corpus_quality() vs quality() vs cluster() vs normalize()](#6-corpus_quality-vs-quality-vs-cluster-vs-normalize)
- [7. Validation and empty input](#7-validation-and-empty-input)
- [8. JSON serialization](#8-json-serialization)
- [9. CLI session](#9-cli-session)
- [10. Recipes](#10-recipes)
- [11. Notes for AI agents](#11-notes-for-ai-agents)
- [12. FAQ](#12-faq)

## 1. Why a corpus quality surface

The assessment toolkit has always answered the single-document question —
`quality(text)` scores how clean **one** Arabic text is (the composite
0-100 score over the eight weighted components: spelling, consistency,
lexical_balance, readability, diacritics, rhetorical_richness,
structural_balance, rhetorical_depth, plus the aggregated issues and
suggestions and the `excellent` / `good` / `fair` / `poor` band).
But every corpus curator, content-desk triage and preprocessing
pipeline asks the **collection** question, and until now you had to
hand-roll it:

> *how clean is every document, which quality band does the corpus
> lean towards, and which documents carry no quality evidence at all?*

`corpus_quality(texts)` answers it in **one call** over the exact
default `QualityScoreAnalyzer` engine: per-document verdicts with zero
drift, plus the corpus aggregates the single-text surface never
computed as one report — the corpus-wide per-band totals in canonical
band order (`excellent` → `good` → `fair` → `poor`), the mean score
over all documents with its population spread, the per-component
corpus means over the documents with evidence with the weakest /
strongest component named, the dominant band with its document count,
the best-quality and worst-quality documents as triage entry points,
the honest evidenced / unevidenced split and deterministic
recommendations.

## 2. Quick start

```python
from aranorm import corpus_quality

texts = [
    "هذا نص عربي خالٍ من الأخطاء الإملائية، مكتوب بجُمل قصيرة واضحة ومرتبة.",
    "الكتاب جميل والمحتوى مفيد للقارئ العربي.",
    "ok hello world okay hello world fine hello world نص",
    "",
]

report = corpus_quality(texts)            # one call over the whole collection
report.texts_count                        # 4
report.label_counts                       # {'excellent': 0, 'good': 2, 'fair': 1, 'poor': 0}
report.mean_score                         # 79.97 — mean over ALL documents
report.score_std                          # 4.4555 — population spread over all documents
report.weakest_component                  # 'diacritics' — the corpus' dominant weakness
report.strongest_component                # 'spelling'
report.dominant_label                     # 'good' — the corpus' leaning
report.dominant_count                     # 2
report.best_quality                       # 0 — triage entry point (highest score)
report.worst_quality                      # 2 — triage entry point (lowest evidenced score)
(report.evidenced, report.unevidenced)    # (3, 1)
report.mean_component_scores
# {'spelling': 100.0, 'consistency': 86.6667, 'lexical_balance': 85.5567,
#  'readability': 68.1767, 'diacritics': 33.3333, 'rhetorical_richness': 50.0,
#  'structural_balance': 62.5, 'rhetorical_depth': 45.0}
report.summary()
# 'Quality: 4 text(s) — dominant band "good" (2 doc(s)); mean score 79.97; 3 with quality evidence + 1 without.'
```

## 3. Reading the report

**Per-document layer** — `report.documents` keeps input order; each
`QualityDoc` carries the composite `score`, the quality `label`, the
eight weighted `components` (each with `name`, `score`, `weight` and
its own `issues`), the aggregated `issues` and `suggestions` and the
`analyzed_text_length` — field-identical to `quality(t).to_dict()`
plus the `index`:

```python
doc = report.documents[2]
doc.index                                 # 2
doc.score                                 # 73.03
doc.label                                 # 'fair'
doc.components[0]
# {'name': 'spelling', 'score': 100.0, 'weight': 0.26, 'issues': []}
doc.issues                                # ['Some quality components scored below 75.']
doc.suggestions[:2]
# ['Consider separating Latin fragments from Arabic prose.',
#  'Reduce code-switching for formal Arabic documents.']
doc.analyzed_text_length                  # 51
doc.to_dict() == {'index': 2, **quality(texts[2]).to_dict()}   # True
```

**Corpus layer** — the aggregates computed once over the collection:

- `label_counts` — corpus-wide per-band document totals in the
  canonical band order; the shape never depends on the input and the
  four entries always sum to `evidenced`.
- `mean_score` — mean composite score over **all** documents;
  documents without quality evidence contribute 0.0.
- `score_std` — population standard deviation of the scores over all
  documents.
- `mean_component_scores` — per-component corpus mean over the
  documents with evidence, in the canonical component order (`spelling`,
  `consistency`, `lexical_balance`, `readability`, `diacritics`,
  `rhetorical_richness`, `structural_balance`, `rhetorical_depth`);
  the shape never depends on the input and an all-unevidenced corpus
  yields the canonical all-zero skeleton.
- `weakest_component` / `strongest_component` — the components with
  the lowest / highest corpus mean; ties resolve to the earlier
  canonical component order. The weakest component is the corpus'
  dominant quality weakness — the one pass that pays off first.
- `dominant_label` / `dominant_count` — the band carried by the most
  documents; ties resolve to the earlier canonical band.
- `best_quality` / `worst_quality` — triage entry points (highest /
  lowest score among documents with evidence); ties resolve to the
  earlier index.
- `evidenced` / `unevidenced` — the honest split.
- `recommendations` — deterministic, actionable next steps.

## 4. Zero drift with the quality surface

The corpus layer runs the exact default `QualityScoreAnalyzer` engine —
no tuned copy, no simplified proxy. Every per-document verdict is
field-identical to `quality(t)`:

```python
from aranorm import quality

texts = ["الكتاب جميل والمحتوى مفيد للقارئ العربي.", "مرحبا"]
report = corpus_quality(texts)
for i, text in enumerate(texts):
    expected = {"index": i, **quality(text).to_dict()}
    assert report.documents[i].to_dict() == expected      # passes
```

That means any routing decision you make from the corpus report is
backed by the same numbers the single-text surface reports — no drift
between the two layers.

## 5. Bands, ties and the unevidenced honesty rule

**Canonical band order** — `QUALITY_LABELS == ("excellent", "good",
"fair", "poor")`, exactly the scorer's own bands (`excellent` >= 90,
`good` >= 75, `fair` >= 55, `poor` below 55). The `label_counts` dict
always carries all four keys in this order (zero entries included),
so reports are comparable across corpora and the shape never depends
on the input. The canonical component order — `QUALITY_COMPONENTS ==
("spelling", "consistency", "lexical_balance", "readability",
"diacritics", "rhetorical_richness", "structural_balance",
"rhetorical_depth")` — matches the scorer's fixed emission order and
is test-pinned.

**Dominant-band ties** — a tie on the document count resolves to the
earlier canonical band: a 1-1 good/fair tie leans **good**.

**Component ties** — `weakest_component` and `strongest_component`
compare corpus means in the canonical component order, so the
**earlier component wins** any tie: three components at 100.0 name
`spelling` as the strongest.

**Triage ties** — `best_quality` and `worst_quality` compare composite
scores over the documents with evidence in input order, so the
**earlier index wins** any tie; when all evidenced documents share
the same score the two endpoints coincide.

**The unevidenced honesty rule** — the scorer defaults a document
without a single Arabic letter (empty, whitespace-only,
punctuation-only, digit-only or Latin-only) to its zero-content
composite (81.28 / `"good"`). The corpus layer refuses to treat that
default as a verdict: such a document is **not bucketed** into
`label_counts` and is reported as *without quality evidence*:

```python
from aranorm.utils.constants import ARABIC_LETTERS

report = corpus_quality(["نص عربي واضح للقارئ.", "hello world", "", "123 456"])
report.documents[1].score                 # 81.28 (the scorer's zero-content default)
report.documents[1].label                 # 'good' — but NOT bucketed below
report.label_counts["good"]               # 1 — only the evidenced document
report.evidenced                          # 1
report.unevidenced                        # 3
```

A document with at least one Arabic letter always carries evidence —
`"نص 123"` is evidenced (its Arabic letters dominate the verdict);
`"123 456"` and `"hello world"` are not.

## 6. corpus_quality() vs quality() vs cluster() vs normalize()

- `quality(text)` — one text in, one verdict out. Use it to verify an
  individual document the corpus layer flagged.
- `corpus_quality(texts)` — the collection question: per-document
  verdicts + corpus aggregates + triage + recommendations in one call.
- `cluster(texts)` — groups documents by vocabulary overlap; it does
  not score cleanliness. Route by `label_counts`, then group
  same-band documents with `cluster()` if needed.
- `normalize(text)` — the normalization pipeline (spelling, hamza,
  punctuation passes); the natural next step for the `worst_quality`
  entry point when the corpus leans poor/fair — then re-score with
  `quality()` to confirm the lift.
- `search(texts, query)` — ranks sentences against a query; use it to
  inspect the wording inside a uniform or leaning corpus.
- `analyze_readability(text)` / `corpus_readability(texts)` — the
  difficulty view (how hard to read), a different question from the
  cleanliness view (how well written).

## 7. Validation and empty input

Identical to every corpus one-call surface: an empty iterable is valid
and yields an empty report; a single `str` and non-`str` members raise
`InvalidTextError`:

```python
from aranorm.exceptions import InvalidTextError

corpus_quality([]).texts_count            # 0
corpus_quality([]).summary()              # 'Empty corpus.'
corpus_quality([]).dominant_label         # None

try:
    corpus_quality("نص مفرد")
except InvalidTextError:
    ...                                   # a bare str is not a corpus

corpus_quality(["نص عربي", 42])           # InvalidTextError: document at index 1 is int, expected str
```

## 8. JSON serialization

`to_dict()` / `to_json()` are deterministic and byte-identical across
processes for the same corpus:

```python
import json
from aranorm import corpus_quality

report = corpus_quality(["الكتاب جميل والمحتوى مفيد للقارئ العربي.", ""])
payload = json.loads(report.to_json())
list(payload.keys())
# ['texts_count', 'documents', 'label_counts', 'mean_score', 'score_std',
#  'mean_component_scores', 'weakest_component', 'strongest_component',
#  'dominant_label', 'dominant_count', 'best_quality', 'worst_quality',
#  'evidenced', 'unevidenced', 'recommendations']
payload["dominant_label"]                 # 'good'
payload["evidenced"]                      # 1
```

Rebuild the report from JSON with the exported dataclasses —
`QualityCorpusReport(**{k: v for k, v in payload.items() if k !=
"documents"})` plus one `QualityDoc` per entry of
`payload["documents"]`.

## 9. CLI session

The `qualityreport` command reads a file (one document per line) and
prints the corpus report:

```bash
cat texts.txt
# هذا نص عربي خالٍ من الأخطاء الإملائية، مكتوب بجُمل قصيرة واضحة ومرتبة.
# الكتاب جميل والمحتوى مفيد للقارئ العربي.
# ok hello world okay hello world fine hello world نص
# ...

python -m aranorm.cli qualityreport -f texts.txt
# Documents        : 4
# Bands            : excellent 0 / good 2 / fair 1 / poor 0
# Mean score       : 79.9700
# Score spread     : 4.4555
# Components       : weakest diacritics / strongest spelling
# Triage entry     : best #0 / worst #2
# Evidenced        : 3 + 1 without quality evidence
# Documents        :
#   #0 — good, 85.40/100 (8 component(s))
#   #1 — good, 80.17/100 (8 component(s))
#   #2 — fair, 73.03/100 (8 component(s))
#   #3 — good, 81.28/100 (8 component(s))
# Recommendations  :
#   - 1 document(s) carry no quality evidence — review them individually with quality().
#   - Mixed-quality corpus — route documents by their label_counts, group same-band documents with cluster(), or rank sentences with search().
#   - diacritics is the corpus' weakest quality component (mean 33.3333/100) — address it with the matching normalize() pass before downstream modeling.
# Summary          : Quality: 4 text(s) — dominant band "good" (2 doc(s)); mean score 79.97; 3 with quality evidence + 1 without.

python -m aranorm.cli qualityreport -f texts.txt --json   # machine-readable, echoes "texts"
```

## 10. Recipes

**Clean-up triage** — route the corpus, then act on the weakest
document first with its own suggestions as the work list:

```python
from aranorm import corpus_quality, quality

texts = [
    "هذا نص عربي سليم مكتوب بعناية للقارئ.",
    "ok hello world okay hello world fine hello world نص",
    "الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المستمرة على مر العصور.",
]
report = corpus_quality(texts)
report.worst_quality                      # 1 — the weakest evidenced document
report.documents[1].score                 # 73.03
report.documents[1].label                 # 'fair'
report.documents[1].suggestions[:2]
# ['Consider separating Latin fragments from Arabic prose.',
#  'Reduce code-switching for formal Arabic documents.']
quality(texts[1]).summary()               # 'Quality: 73.0/100 (fair) — 1 issue(s).'
```

Note: `normalize()` cleans spelling/hamza/punctuation but does not
translate Latin code-switching — the document's own `suggestions`
list is the honest work list for that case.

**Unevidenced audit** — audit the documents the corpus could not
assess before drawing any conclusion:

```python
from aranorm.utils.constants import ARABIC_LETTERS

mixed = ["نص عربي واضح للقارئ.", "...", "hello world", ""]
report = corpus_quality(mixed)
report.unevidenced                        # 3
for i, doc in enumerate(report.documents):
    if not any(ch in ARABIC_LETTERS for ch in mixed[i]):
        print(i, "— no quality evidence")
# 1 — no quality evidence
# 2 — no quality evidence
# 3 — no quality evidence
```

**Pre-processing gate** — a good/excellent-leaning corpus is ready for
downstream modeling; a poor/fair-dominant corpus should be cleaned
first. Use `dominant_label` as the gate, `worst_quality` as the
starting index and `label_counts` as the route map:

```python
gate = ["نص جاهز للنمذجة بجمل قصيرة واضحة.", "نص آخر سليم ومكتوب بعناية للقارئ العربي."]
gate_report = corpus_quality(gate)
gate_report.dominant_label                # 'good'
all(d.score >= 75 for d in gate_report.documents)   # True — proceed
```

**Component-driven improvement** — `weakest_component` names the one
pass that pays off first; when its corpus mean drops below 50 the
recommendations name it explicitly with the matching `normalize()`
pass.

## 11. Notes for AI agents

- Import path: `from aranorm import corpus_quality` (the analysis
  namespace exposes `analyze_corpus_quality`, `QUALITY_LABELS` and
  `QUALITY_COMPONENTS`).
- One call, no setup, no models: `corpus_quality(texts)` accepts any
  iterable of `str` (list, generator, file lines) and returns a
  `QualityCorpusReport` carrying `to_dict()` / `to_json()` /
  `summary()`.
- The report is **position-addressed**: per-document evidence lives in
  `report.documents[i]` (with `index`), the echoed text is not carried.
- Band semantics: the scorer's zero-content default is the composite
  81.28 / `"good"`, but the corpus layer buckets only documents with
  at least one Arabic letter — `label_counts` always sums to
  `evidenced`, and `unevidenced` covers empty / whitespace-only /
  punctuation-only / digit-only / Latin-only documents.
- Ties: dominant band → earlier canonical band; component endpoints →
  earlier canonical component; triage endpoints → earlier input index.
  All aggregates are deterministic; the same corpus produces
  byte-identical JSON in every process.
- Capability manifest: `aranorm.capabilities()["corpus_quality"]`
  carries the section (engines, defaults, aggregates, unevidenced rule).
- CLI: `python -m aranorm.cli qualityreport -f FILE [--json]`.
- Stable facts (1.62.0): 325 top-level named exports, 78 CLI commands,
  188 analysis-namespace names, 33 top-level one-shot `analyze_*`
  functions.

## 12. FAQ

**Does the corpus layer re-tune the scorer?** No — it runs the exact
default `QualityScoreAnalyzer` (weights: spelling 0.26, consistency
0.22, lexical_balance 0.19, readability 0.10, diacritics 0.05,
rhetorical_richness 0.08, structural_balance 0.07, rhetorical_depth
0.03); zero drift with `quality()` is test-pinned.

**Why is an empty document not "good" in the corpus totals?** The
scorer's zero-content default composite (81.28) is not a measurement.
A document without a single Arabic letter carries no quality evidence;
the corpus layer reports it as unevidenced instead of a confident
verdict.

**How do I get the raw per-document component details?**
`report.documents[i].components` — each entry carries `name`, `score`,
`weight` and the component's own `issues`, exactly as the scorer
reports them.

**Is it deterministic?** Yes — rule-based, no randomness; repeated
calls and cross-process runs yield byte-identical JSON.

**Does it handle mixed Arabic/Latin text?** A document with any Arabic
letter is evidenced and scored over its full content (Latin mixing
affects the consistency component); a Latin-only document is
unevidenced.

**What is the difference from corpus_readability()?**
`corpus_readability()` answers "how hard is every document to read"
(the difficulty view); `corpus_quality()` answers "how well is every
document written" (the cleanliness view — spelling, consistency,
balance and rhetorical coverage). Both run over the same corpus with
the same zero-drift contract.
