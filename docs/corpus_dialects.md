# One-call corpus dialect identification — `corpus_dialects()`

**Since 1.58.0** · zero dependencies · deterministic · zero drift with `dialect()`

## Contents

- [1. Why a corpus dialect surface](#1-why-a-corpus-dialect-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the dialect surface](#4-zero-drift-with-the-dialect-surface)
- [5. Dominant label, ties, assumed MSA and the unevidenced honesty rule](#5-dominant-label-ties-assumed-msa-and-the-unevidenced-honesty-rule)
- [6. corpus_dialects() vs dialect() vs cluster() vs style()](#6-corpus_dialects-vs-dialect-vs-cluster-vs-style)
- [7. Validation and empty input](#7-validation-and-empty-input)
- [8. JSON serialization](#8-json-serialization)
- [9. CLI session](#9-cli-session)
- [10. Recipes](#10-recipes)
- [11. Notes for AI agents](#11-notes-for-ai-agents)
- [12. FAQ](#12-faq)

## 1. Why a corpus dialect surface

The dialect toolkit has always answered the single-document question —
`dialect(text)` returns the variety label, the confidence and the MSA flag of
**one** text. But every corpus builder, dialect-data curator and
register-aware pipeline asks the **collection** question, and until now you
had to hand-roll it:

> *which variety of Arabic does every document carry, which variety does the
> corpus lean towards, and which documents carry no dialect evidence at all?*

`corpus_dialects(texts)` answers it in **one call** over the exact default
`DialectIdentifier` engine: per-document verdicts with zero drift, plus the
corpus aggregates — the corpus-wide per-label totals in canonical label order
(the ten CAMeL-schema labels), the MSA/dialectal register split with the
honest assumed-MSA flag, the mean confidence, the dominant variety label, the
most-confident document as the triage entry point, the honest evidenced /
unevidenced split and deterministic recommendations.

## 2. Quick start

```python
from aranorm import corpus_dialects

corpus = [
    "إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق",
    "شخبارك؟ ابغى أروح السوق الحين",
    "هذا نص فصيح واضح في اللغة العربية الفصحى والكتاب دليل العلم",
    "بزاف ديال الشغل واش راك داير اليوم؟",
    "مرحبا",
    "",
    "Hello world",
]

report = corpus_dialects(corpus)          # one call over the whole collection
report.texts_count                        # 7
report.dominant_label                     # 'MSA'
report.dominant_count                     # 2
report.msa_count                          # 2
report.dialectal_count                    # 3
report.assumed_msa_count                  # 1 — the no-marker MSA default
report.mean_confidence                    # 0.5529
report.most_confident                     # 0 — triage entry point
(report.evidenced, report.unevidenced)    # (5, 2)
report.summary()
# 'Dialects: 7 text(s) — dominant label "MSA" (2 doc(s)); 2 MSA + 3 dialectal; 5 with dialect evidence + 2 without.'
```

## 3. Reading the report

**Per-document layer** — `report.documents` keeps input order; each
`DialectDoc` carries the variety label, the confidence and the MSA flag —
field-identical to `dialect(t).to_dict()` plus the `index`:

```python
doc = report.documents[0]
doc.index                                 # 0
doc.dialect_label                         # 'EGY'
doc.confidence                            # 0.95
doc.is_msa                                # False
report.documents[2].to_dict()
# {'index': 2, 'dialect': 'MSA', 'confidence': 0.6200000000000001, 'is_msa': True}
report.documents[4].to_dict()
# {'index': 4, 'dialect': 'MSA', 'confidence': 0.4, 'is_msa': True}
```

**Corpus layer** — the aggregates the single-text surface never computed as
one report:

```python
report.label_counts
# {'EGY': 1, 'GLF': 1, 'LEV': 0, 'IRQ': 0, 'NOR': 1, 'TUN': 0, 'MSA': 2, 'YEM': 0, 'SDN': 0, 'MTN': 0}
```

`label_counts` is always in the canonical label order (`EGY`, `GLF`, `LEV`,
`IRQ`, `NOR`, `TUN`, `MSA`, `YEM`, `SDN`, `MTN`) — the shape never depends on
the input, and the ten buckets always sum to `evidenced`.  Documents without
dialect evidence (label `UNK`) are *not* buckets here; the `unevidenced`
count covers them.  `mean_confidence` runs over **all** documents
(unevidenced ones contribute 0.0).

## 4. Zero drift with the dialect surface

The surface reuses the exact `DialectIdentifier` engine the single-text
`dialect()` surface has always exposed — the per-document fields agree
field-for-field with `dialect(t).to_dict()` (plus `index`):

```python
from aranorm import dialect

doc = report.documents[3]
engine = dialect(corpus[3])
{key: value for key, value in doc.to_dict().items() if key != "index"} == engine.to_dict()
# True — label, confidence and the MSA flag agree
```

## 5. Dominant label, ties, assumed MSA and the unevidenced honesty rule

`dominant_label` is the label carried by the most documents; ties resolve to
the **earlier canonical label** (`EGY` before `GLF` before `LEV` before `IRQ`
before `NOR` before `TUN` before `MSA` before `YEM` before `SDN` before
`MTN`) — a tie between `EGY` and `GLF` therefore leans Egyptian:

```python
tie = corpus_dialects([
    "إزاي الحال؟ عايز أروح السوق",
    "شخبارك؟ ابغى أروح السوق",
])
tie.label_counts["EGY"]                   # 1
tie.label_counts["GLF"]                   # 1
tie.dominant_label                        # 'EGY' — the earlier canonical label wins the 1-1 tie
```

`most_confident` is the highest-confidence evidenced document (earlier index
wins ties; `None` when no document carries evidence) — your clearest example
of the corpus' voice:

```python
twin = corpus_dialects([
    "شخبارك؟ ابغى أروح السوق الحين",
    "شخبارك؟ ابغى أروح السوق الحين",
])
twin.most_confident                       # 0 — same confidence twice, the earlier index wins
```

The register split carries an honesty flag the single-text surface cannot
express: an `MSA` verdict at confidence exactly `0.40` is the engine's
**no-marker default** — assumed, not measured.  `assumed_msa_count` counts
those verdicts separately from positive MSA marker evidence:

```python
report.assumed_msa_count                  # 1 — "مرحبا" (no dialect marker matched)
report.documents[4].confidence            # 0.4 — the no-marker default
report.documents[2].confidence            # 0.62 — positive MSA marker evidence (هذا + كان)
```

An empty or non-Arabic document (label `UNK`, confidence 0.0) is reported as
**without dialect evidence** — nothing is invented for it, and the
recommendations route deterministically:

```python
corpus_dialects(["الاجتماع يوم الاثنين", "...", "!!! ؟؟؟"]).recommendations
# ['2 document(s) carry no dialect evidence (UNK) — review them individually with dialect().',
#  "1 document(s) read as MSA only because no dialect marker matched (the engine's no-marker default) — confirm with dialect(supported=[...]) or use_camel_tools=True for model-level accuracy.",
#  'The corpus reads uniformly "MSA" — route it as a uniform-variety collection or inspect the wording with search().']
```

The full recommendation catalogue (each rule is deterministic):

```python
corpus_dialects([
    "إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق",
    "ليه مش عايز تكمل؟ ياعني بقى كفاية",
    "إيه الأخبار؟ إمتى هتجي؟",
]).recommendations
# ['The corpus reads uniformly "EGY" — route it as a uniform-variety collection or inspect the wording with search().',
#  'The corpus leans EGY dialectal — run normalize() on the dialectal documents before feeding MSA-trained models.']

corpus_dialects([
    "هذا نص فصيح واضح في اللغة العربية الفصحى والكتاب دليل العلم",
    "إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق",
]).recommendations
# ['Mixed-variety corpus — route documents by their label_counts, group same-variety documents with cluster(), or rank sentences with search().',
#  'The corpus leans EGY dialectal — run normalize() on the dialectal documents before feeding MSA-trained models.',
#  'The corpus mixes registers (1 MSA + 1 dialectal) — keep the two registers separate for MSA-trained models or route the dialectal documents through the pipeline\'s dialect_id stage.']

corpus_dialects(["...", "!!! ؟؟؟", ""]).recommendations
# ['No dialect evidence in any document — the texts may be empty or non-Arabic; verify with dialect() on individual documents.']
```

## 6. corpus_dialects() vs dialect() vs cluster() vs style()

| Surface | Scope | Question |
| --- | --- | --- |
| `dialect(text)` | one text | the variety label, confidence and MSA flag of a single document |
| `corpus_dialects(texts)` | a collection | per-document verdicts + corpus-wide label totals, register split with the assumed-MSA flag, mean confidence, dominant label, most-confident triage entry point |
| `cluster(texts)` | a collection | vocabulary-overlap grouping — clusters by shared words, not by variety |
| `style(text)` | one text | formal/dialectal *register scoring* of a single document — a continuum, not a variety label |

Chain them: `corpus_dialects()` routes, `dialect()` inspects one document,
`normalize()` cleans the dialectal documents before MSA-trained models,
`cluster()` groups by vocabulary, `search()` ranks inside a route.

## 7. Validation and empty input

The same contract as the other corpus one-calls — a bare `str` is rejected,
non-`str` members raise with the index, an empty iterable is a valid zero
report:

```python
corpus_dialects("نص واحد مفرد")
# InvalidTextError: corpus_dialects() expects an iterable of str documents, got a single str

corpus_dialects(["نص سليم", 123])
# InvalidTextError: document at index 1 is int, expected str

empty = corpus_dialects([])
empty.texts_count                         # 0
empty.label_counts
# {'EGY': 0, 'GLF': 0, 'LEV': 0, 'IRQ': 0, 'NOR': 0, 'TUN': 0, 'MSA': 0, 'YEM': 0, 'SDN': 0, 'MTN': 0}
empty.dominant_label                      # None
empty.most_confident                      # None
empty.summary()                           # 'Empty corpus.'
```

## 8. JSON serialization

```python
payload = report.to_dict()
sorted(payload)
# ['assumed_msa_count', 'dialectal_count', 'documents', 'dominant_count', 'dominant_label',
#  'evidenced', 'label_counts', 'mean_confidence', 'most_confident', 'msa_count',
#  'recommendations', 'texts_count', 'unevidenced']
report.to_json()                          # JSON string, byte-identical per corpus in every process
report.documents[0].to_dict()
# {'index': 0, 'dialect': 'EGY', 'confidence': 0.95, 'is_msa': False}
```

## 9. CLI session

```console
$ cat texts.txt
إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق
شخبارك؟ ابغى أروح السوق الحين
هذا نص فصيح واضح في اللغة العربية الفصحى والكتاب دليل العلم

بزاف ديال الشغل واش راك داير اليوم؟

$ aranorm dialectreport -f texts.txt
Documents        : 4
Dominant label   : EGY (1 doc(s))
Register split   : 1 MSA + 3 dialectal
Assumed MSA      : 0 (no-marker default, not measured)
Mean confidence  : 0.87
Triage entry     : most confident #0
Evidenced        : 4 + 0 without dialect evidence
Label totals     :
  EGY : 1
  GLF : 1
  LEV : 0
  IRQ : 0
  NOR : 1
  TUN : 0
  MSA : 1
  YEM : 0
  SDN : 0
  MTN : 0
Documents        :
  #0 — EGY 0.95
  #1 — GLF 0.95
  #2 — MSA 0.62 (MSA)
  #3 — NOR 0.95
Recommendations  :
  - Mixed-variety corpus — route documents by their label_counts, group same-variety documents with cluster(), or rank sentences with search().
  - The corpus leans EGY dialectal — run normalize() on the dialectal documents before feeding MSA-trained models.
  - The corpus mixes registers (1 MSA + 3 dialectal) — keep the two registers separate for MSA-trained models or route the dialectal documents through the pipeline's dialect_id stage.
Summary          : Dialects: 4 text(s) — dominant label "EGY" (1 doc(s)); 1 MSA + 3 dialectal; 4 with dialect evidence + 0 without.
```

`--json` prints the full payload plus a `"texts"` echo of the input documents
(zero drift with the API). A missing file exits 1 with the reason on stderr;
blank lines are skipped.

## 10. Recipes

**Normalize-before-models triage.** A dialectal-dominant corpus routes to
`normalize()` first — the dominant label names the variety, and
`most_confident` gives you the clearest example to show stakeholders:

```python
corpus[report.most_confident]             # the corpus' clearest voice
```

**Rank inside a variety route.** Bucket the corpus by label, then rank
inside each bucket with `search()`:

```python
from aranorm import search

nor_bucket = [corpus[3]]
hits = search([corpus[3], corpus[0], corpus[1]], "السوق")
[(h.index, round(h.score, 4)) for h in hits.hits]   # [(2, 0.5485), (1, 0.4039)]
hits.matched_docs                         # 2
```

**Register-aware training splits.** `msa_count` + `dialectal_count` give the
split for MSA-trained models: keep the two registers separate, or route the
dialectal documents through the pipeline's `dialect_id` stage.

**Verify the assumed-MSA stragglers.** The documents behind
`assumed_msa_count` carry no dialect marker evidence — confirm them with
`dialect(supported=["EGY", "GLF", ...])` to restrict the candidates, or
enable `use_camel_tools=True` for model-level accuracy (>90% on MADAR).

## 11. Notes for AI agents

- Import once: `from aranorm import corpus_dialects` — one call over any iterable of `str` documents (list, generator, file lines).
- Zero drift: the per-document fields equal `dialect(doc).to_dict()` field-for-field (plus `index`); do not re-implement aggregation on top of `dialect()` loops — the corpus aggregates (`label_counts`, `msa_count`, `dialectal_count`, `assumed_msa_count`, `mean_confidence`, `dominant_label`, `most_confident`, `evidenced`/`unevidenced`) are already computed deterministically.
- `label_counts` is in the fixed canonical label order (`EGY`, `GLF`, `LEV`, `IRQ`, `NOR`, `TUN`, `MSA`, `YEM`, `SDN`, `MTN`) regardless of input and always sums to `evidenced`; treat `dominant_label` as a leaning, not a truth — check `dominant_count` and `mean_confidence` before acting.
- `most_confident` is an **index into the input list** (or `None` when no document carries evidence) — resolve it against `report.documents[idx]`.
- The `assumed_msa_count` flag: an `MSA` verdict at confidence exactly `0.40` is the engine's no-marker default — assumed, not measured; positive MSA marker evidence sits above it (e.g. 0.62+).
- The `evidenced` / `unevidenced` split on dialect evidence: an empty or non-Arabic document (label `UNK`, confidence 0.0) is *without dialect evidence*, never a confident verdict.
- A dialectal-dominant corpus adds the normalize-before-MSA-models recommendation; a mixed-register corpus adds the register-separation recommendation routing to the pipeline's `dialect_id` stage.
- `InvalidTextError` for a bare `str` (pass a one-element list) or non-`str` members (the error names the index).
- Empty iterables are valid and produce the honest zero report (with the canonical all-zero `label_counts` skeleton); there is no exception to catch around empty input.
- `report.summary()` is a one-line deterministic description safe for logs and agent traces.
- The CLI command `aranorm dialectreport -f FILE [--json]` routes through the same surface — JSON output equals `to_dict()` plus the `"texts"` echo.

## 12. FAQ

**Does corpus_dialects() use a model?**
No. It runs the built-in deterministic heuristic classifier (`DialectIdentifier`, weighted word-level lexical markers over the ten CAMeL-schema labels, boundary-aware whole-token matching, confidence capped at 0.95) over every document — no models, no network, fully deterministic. For model-level accuracy (>90% on MADAR) install CAMeL Tools and pass `use_camel_tools=True` to the single-text `dialect()`; the corpus surface always runs the dependency-free heuristic.

**Why did my document get label "UNK" with confidence 0.0?**
The engine found no Arabic content (empty text or a script outside the Arabic ranges). Such a document is reported as *without dialect evidence* — it never counts toward `label_counts`, `dominant_label` or `most_confident`, and it contributes 0.0 to `mean_confidence`.

**What is assumed_msa_count?**
The engine's no-marker default: Arabic text where not a single dialect marker matched reads as `MSA` at confidence exactly `0.40`. That verdict is *assumed, not measured* — the corpus report counts those documents separately so you can confirm them with `dialect(supported=[...])` or CAMeL Tools before trusting the register split.

**What counts toward dominant_label — confidences or documents?**
Documents. `label_counts` and `dominant_count` count documents per label; `mean_confidence` aggregates confidences. A corpus can lean `MSA` by document count while its dialectal documents carry the higher confidences — read both layers before acting.

**Why did my dialectal document get confidence 0.76 on a single marker?**
The engine's soft confidence is `0.55 + gap·0.05 + top_score·0.02`, capped at 0.95 — a single marker hit therefore lands around 0.62–0.76 depending on the gap. The confidence is a leaning strength, not a probability.

**Is the report deterministic?**
Yes — no models, no randomness; the same corpus yields byte-identical `to_json()` in every process (regression-locked under three `PYTHONHASHSEED` values).

**How does it differ from style()?**
`style()` scores the *register continuum* of a single text (formal ↔ dialectal ↔ digital chat signals) into one index; `corpus_dialects()` assigns each document to a *variety label* (ten CAMeL-schema labels) and adds the corpus variety layer. A formal text and an MSA news article both score "formal" on `style()`, but `corpus_dialects()` separates their varieties.
