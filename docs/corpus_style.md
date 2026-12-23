# One-call corpus style — `corpus_style()`

**Since 1.59.0** · zero dependencies · deterministic · zero drift with `style()`

## Contents

- [1. Why a corpus style surface](#1-why-a-corpus-style-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the style surface](#4-zero-drift-with-the-style-surface)
- [5. Dominant label, ties, assumed digital and the unevidenced honesty rule](#5-dominant-label-ties-assumed-digital-and-the-unevidenced-honesty-rule)
- [6. corpus_style() vs style() vs cluster() vs dialects()](#6-corpus_style-vs-style-vs-cluster-vs-dialects)
- [7. Validation and empty input](#7-validation-and-empty-input)
- [8. JSON serialization](#8-json-serialization)
- [9. CLI session](#9-cli-session)
- [10. Recipes](#10-recipes)
- [11. Notes for AI agents](#11-notes-for-ai-agents)
- [12. FAQ](#12-faq)

## 1. Why a corpus style surface

The register toolkit has always answered the single-document question —
`style(text)` scores the formal ↔ colloquial ↔ digital continuum of **one**
text. But every corpus builder, content curator and register-aware pipeline
asks the **collection** question, and until now you had to hand-roll it:

> *what register is every document written in, which register does the
> corpus lean towards, and which documents carry no register evidence at
> all?*

`corpus_style(texts)` answers it in **one call** over the exact default
`StyleAnalyzer` engine: per-document verdicts with zero drift, plus the
corpus aggregates — the corpus-wide per-label totals in canonical label
order (the five register labels), the formal-side / casual-side / mixed
register split with the honest assumed-digital flag, the mean index, the
dominant register label, the most-formal and most-casual documents as
triage entry points, the honest evidenced / unevidenced split and
deterministic recommendations.

## 2. Quick start

```python
from aranorm import corpus_style

corpus = [
    "كي ننجز لذا نبني وبالتالي نستمر في تنفيذ التوصيات",
    "يلا حبيبي شو الجديد ممتااااااز 😂🔥",
    "لدي هنا خطة العمل والتي تنظم المهام لذا نبدأ بها صباح كل يوم من أيام الأسبوع",
    "هذه رحلة طويلة جداً عبر البحار يعني مغامرة لا تنسى مع الأصدقاء",
    "مرحبا",
    "",
    "Hello world",
]

report = corpus_style(corpus)             # one call over the whole collection
report.texts_count                        # 7
report.dominant_label                     # 'formal'
report.dominant_count                     # 1
report.formal_side                        # 2 — formal + semi_formal
report.casual_side                        # 1 — informal + evidenced digital
report.mixed_count                        # 1
report.assumed_digital_count              # 3 — the neutral-band default, not measured
report.mean_index                         # -0.0596
report.most_formal                        # 0 — triage entry point
report.most_casual                        # 1 — triage entry point
(report.evidenced, report.unevidenced)    # (4, 3)
report.summary()
# 'Style: 7 text(s) — dominant label "formal" (1 doc(s)); 2 formal-side + 1 casual-side + 1 mixed; 4 with register evidence + 3 without.'
```

## 3. Reading the report

**Per-document layer** — `report.documents` keeps input order; each
`StyleDoc` carries the register label, the style index, the three signal
intensities and the evidence counts — field-identical to
`style(t).to_dict()` (the evidence lists folded into counts) plus the
`index`:

```python
doc = report.documents[0]
doc.index                                 # 0
doc.label                                 # 'formal'
doc.style_index                           # 0.15
doc.formal_count                          # 3
doc.colloquial_count                      # 0
doc.digital_hits                          # 0
report.documents[1].to_dict()
# {'index': 1, 'label': 'informal', 'style_index': -0.59,
#  'signals': {'formal_markers': 0.0, 'colloquial_markers': 0.6, 'digital_signals': 1.0},
#  'formal_count': 0, 'colloquial_count': 3, 'digital_hits': 2, 'emoji_count': 2}
report.documents[2].to_dict()
# {'index': 2, 'label': 'semi_formal', 'style_index': 0.05625,
#  'signals': {'formal_markers': 0.125, 'colloquial_markers': 0.0, 'digital_signals': 0.0},
#  'formal_count': 2, 'colloquial_count': 0, 'digital_hits': 0, 'emoji_count': 0}
```

**Corpus layer** — the aggregates the single-text surface never computed as
one report:

```python
report.label_counts
# {'formal': 1, 'semi_formal': 1, 'informal': 1, 'mixed': 1, 'digital': 0}
```

`label_counts` is always in the canonical label order (`formal`,
`semi_formal`, `informal`, `mixed`, `digital`) — the shape never depends on
the input, and the five buckets always sum to `evidenced`.  Documents
without register evidence are *not* bucketed here; the `unevidenced` count
covers them.  `mean_index` runs over **all** documents (unevidenced ones
contribute 0.0).  The split buckets sum to the same total:
`formal_side + casual_side + mixed_count == evidenced`.

## 4. Zero drift with the style surface

The surface reuses the exact `StyleAnalyzer` engine the single-text
`style()` surface has always exposed — the per-document fields agree
field-for-field with `style(t).to_dict()` (plus `index`):

```python
from aranorm import style

doc = report.documents[0]
engine = style(corpus[0])
d = {k: v for k, v in doc.to_dict().items() if k != "index"}
d["label"] == engine.to_dict()["label"] and d["style_index"] == engine.to_dict()["style_index"]
# True — label, index, signals and emoji count agree; the evidence counts
# equal the lengths of style()'s formal_words / colloquial_words / elongations lists
```

## 5. Dominant label, ties, assumed digital and the unevidenced honesty rule

`dominant_label` is the label carried by the most documents; ties resolve to
the **earlier canonical label** (`formal` before `semi_formal` before
`informal` before `mixed` before `digital`) — a tie between `formal` and
`informal` therefore leans formal:

```python
tie = corpus_style([
    "كي ننجز لذا نبني وبالتالي نستمر في تنفيذ التوصيات",
    "يلا حبيبي شو الجديد ممتااااااز 😂🔥",
])
tie.label_counts["formal"]                # 1
tie.label_counts["informal"]              # 1
tie.dominant_label                        # 'formal' — the earlier canonical label wins the 1-1 tie
```

`most_formal` and `most_casual` are the triage entry points — the evidenced
documents with the highest and lowest `style_index` (earlier index wins
ties; `None` when no document carries evidence):

```python
twin = corpus_style(["يلا حبيبي شو الجديد", "يلا حبيبي شو الجديد"])
twin.most_formal                          # 0 — same index twice, the earlier index wins
twin.most_casual                          # 0 — the same document is both endpoints
```

The register split carries an honesty flag the single-text surface cannot
express: a document with **zero** matched evidence (no formal word, no
colloquial word, no digital signal, no emoji) still reads `digital` at index
`0.0` — the engine's **neutral-band default**, assumed rather than measured.
`assumed_digital_count` counts those documents separately from evidenced
digital documents (emoji- or slang-bearing texts that genuinely land in the
digital band):

```python
report.assumed_digital_count              # 3 — "مرحبا", "" and "Hello world" (zero evidence)
report.label_counts["digital"]            # 0 — no evidenced digital document in this corpus
```

A document without any matched marker or signal is reported as **without
register evidence** — nothing is invented for it, and the recommendations
route deterministically:

```python
corpus_style(["الاجتماع يوم الاثنين", "...", "!!! ؟؟؟"]).recommendations
# ['1 document(s) carry no register evidence (the engine's neutral digital default at index 0.0) — assumed, not measured; review them individually with style().',
#  'The corpus reads uniformly "digital" — route it as a uniform-register collection or inspect the wording with search().']
```

The full recommendation catalogue (each rule is deterministic):

```python
corpus_style([
    "يلا حبيبي شو الجديد",
    "يلا حبيبي شو الجديد",
    "يعني ماشي بس خلاص ونشوف",
]).recommendations
# ['The corpus reads uniformly "informal" — route it as a uniform-register collection or inspect the wording with search().',
#  'The corpus leans informal dialectal — run normalize() on the informal documents before feeding MSA-trained models.',
#  'Triangulate the register spread at document #0 (most formal, index -0.30) and #2 (most casual, index -0.32).']

corpus_style([
    "كي ننجز لذا نبني وبالتالي نستمر في تنفيذ التوصيات",
    "يلا حبيبي شو الجديد ممتااااااز 😂🔥",
]).recommendations
# ['Mixed-register corpus — route documents by their label_counts, group same-register documents with cluster(), or rank sentences with search().',
#  'The corpus mixes registers (1 formal-side + 1 casual-side + 0 mixed) — keep the two registers separate for MSA-trained models or normalize the casual documents first.',
#  'Triangulate the register spread at document #0 (most formal, index +0.15) and #1 (most casual, index -0.59).']

corpus_style(["...", "!!! ؟؟؟", ""]).recommendations
# ['No register evidence in any document — the texts may be empty, neutral prose or non-Arabic; verify with style() on individual documents.']
```

## 6. corpus_style() vs style() vs cluster() vs dialects()

| Surface | Scope | Question |
| --- | --- | --- |
| `style(text)` | one text | the formal ↔ colloquial ↔ digital register score of a single document |
| `corpus_style(texts)` | a collection | per-document verdicts + corpus-wide label totals, register split with the assumed-digital flag, mean index, dominant label, most-formal / most-casual triage entry points |
| `cluster(texts)` | a collection | vocabulary-overlap grouping — clusters by shared words, not by register |
| `corpus_dialects(texts)` | a collection | per-document **variety** labels (ten CAMeL-schema dialect labels) — orthogonal to register |

Chain them: `corpus_style()` routes by register, `style()` inspects one
document, `normalize()` cleans the casual documents before MSA-trained
models, `cluster()` groups by vocabulary, `corpus_dialects()` answers the
variety question, `search()` ranks inside a route.

## 7. Validation and empty input

The same contract as the other corpus one-calls — a bare `str` is rejected,
non-`str` members raise with the index, an empty iterable is a valid zero
report:

```python
corpus_style("نص واحد مفرد")
# InvalidTextError: corpus_style() expects an iterable of str documents, got a single str

corpus_style(["نص سليم", 123])
# InvalidTextError: document at index 1 is int, expected str

empty = corpus_style([])
empty.texts_count                         # 0
empty.label_counts
# {'formal': 0, 'semi_formal': 0, 'informal': 0, 'mixed': 0, 'digital': 0}
empty.dominant_label                      # None
empty.most_formal                         # None
empty.most_casual                         # None
empty.summary()                           # 'Empty corpus.'
```

## 8. JSON serialization

```python
payload = report.to_dict()
sorted(payload)
# ['assumed_digital_count', 'casual_side', 'documents', 'dominant_count', 'dominant_label',
#  'evidenced', 'formal_side', 'label_counts', 'mean_index', 'mixed_count', 'most_casual',
#  'most_formal', 'recommendations', 'texts_count', 'unevidenced']
report.to_json()                          # JSON string, byte-identical per corpus in every process
report.documents[0].to_dict()
# {'index': 0, 'label': 'formal', 'style_index': 0.15,
#  'signals': {'formal_markers': 0.3333333333333333, 'colloquial_markers': 0.0, 'digital_signals': 0.0},
#  'formal_count': 3, 'colloquial_count': 0, 'digital_hits': 0, 'emoji_count': 0}
```

## 9. CLI session

```console
$ cat texts.txt
كي ننجز لذا نبني وبالتالي نستمر في تنفيذ التوصيات
يلا حبيبي شو الجديد ممتااااااز 😂🔥
لدي هنا خطة العمل والتي تنظم المهام لذا نبدأ بها صباح كل يوم
هذه رحلة طويلة جداً عبر البحار يعني مغامرة لا تنسى مع الأصدقاء
مرحبا

$ aranorm stylereport -f texts.txt
Documents        : 5
Dominant label   : formal (1 doc(s))
Register split   : 2 formal-side + 1 casual-side + 1 mixed
Assumed digital  : 1 (neutral-band default, not measured)
Mean index       : -0.08
Triage entry     : most formal #0 / most casual #1
Evidenced        : 4 + 1 without register evidence
Label totals     :
  formal      : 1
  semi_formal : 1
  informal    : 1
  mixed       : 1
  digital     : 0
Documents        :
  #0 — formal +0.15
  #1 — informal -0.59
  #2 — semi_formal +0.07
  #3 — mixed -0.03
  #4 — digital +0.00
Recommendations  :
  - 1 document(s) carry no register evidence (the engine's neutral digital default at index 0.0) — assumed, not measured; review them individually with style().
  - Mixed-register corpus — route documents by their label_counts, group same-register documents with cluster(), or rank sentences with search().
  - The corpus mixes registers (2 formal-side + 1 casual-side + 1 mixed) — keep the two registers separate for MSA-trained models or normalize the casual documents first.
  - Triangulate the register spread at document #0 (most formal, index +0.15) and #1 (most casual, index -0.59).
Summary          : Style: 5 text(s) — dominant label "formal" (1 doc(s)); 2 formal-side + 1 casual-side + 1 mixed; 4 with register evidence + 1 without.
```

`--json` prints the full payload plus a `"texts"` echo of the input documents
(zero drift with the API). A missing file exits 1 with the reason on stderr;
blank lines are skipped.

## 10. Recipes

**Route by register, then rank inside a bucket.** Bucket the corpus by
label, then rank inside each bucket with `search()`:

```python
from aranorm import corpus_style, search

corpus = [
    "كي ننجز لذا نبني وبالتالي نستمر في تنفيذ التوصيات",
    "التوصيات الجديدة تعزز جودة التعليم في المدارس",
    "لدي هنا خطة العمل والتي تنظم المهام لذا نبدأ بها صباح كل يوم",
    "يلا حبيبي شو الجديد ممتااااااز",
    "شخبارك؟ ابغى أروح السوق الحين",
    "مرحبا",
]
report = corpus_style(corpus)
formal_bucket = [i for i, d in enumerate(report.documents) if d.label in ("formal", "semi_formal")]
formal_bucket                             # [0, 1, 2]

hits = search([corpus[i] for i in formal_bucket], "التوصيات")
[(h.index, round(h.score, 4)) for h in hits.hits]
# [(1, 0.5366), (0, 0.4851)] — document #1 ranks first inside the formal bucket
```

**Normalize the casual side before MSA-trained models.** The
`casual_side` count names the documents to clean first; mind the honesty
flag — an assumed-digital document (zero evidence) carries no register
signal at all, so route on evidenced documents only:

```python
casual = [
    i for i, d in enumerate(report.documents)
    if d.label in ("informal", "digital") and (d.colloquial_count or d.digital_hits or d.emoji_count)
]
casual                                    # [3] — the evidenced casual documents
```

**Register-aware training splits.** `formal_side` + `casual_side` +
`mixed_count` give the three-way split for MSA-trained models: keep the
formal side as-is, normalize the casual side, and review the mixed
documents individually.

**Verify the assumed-digital stragglers.** The documents behind
`assumed_digital_count` carry no register evidence — they may be plain
neutral MSA prose that simply matched no marker. Confirm them with
`style()` on the individual document (its `formal_words` /
`colloquial_words` / `elongations` lists show exactly what matched or
didn't).

## 11. Notes for AI agents

- Import once: `from aranorm import corpus_style` — one call over any iterable of `str` documents (list, generator, file lines).
- Zero drift: the per-document fields equal `style(doc).to_dict()` field-for-field (plus `index`; evidence lists folded into counts); do not re-implement aggregation on top of `style()` loops — the corpus aggregates (`label_counts`, `formal_side`, `casual_side`, `mixed_count`, `assumed_digital_count`, `mean_index`, `dominant_label`, `most_formal`, `most_casual`, `evidenced`/`unevidenced`) are already computed deterministically.
- `label_counts` is in the fixed canonical label order (`formal`, `semi_formal`, `informal`, `mixed`, `digital`) regardless of input and always sums to `evidenced`; treat `dominant_label` as a leaning, not a truth — check `dominant_count` and `mean_index` before acting.
- `most_formal` and `most_casual` are **indices into the input list** (or `None` when no document carries evidence) — resolve them against `report.documents[idx]`.
- The `assumed_digital_count` flag: a zero-evidence document reads `digital` at index `0.0` — the engine's neutral-band default, assumed, not measured; evidenced digital documents (emoji/slang-bearing texts that genuinely land in the digital band) are bucketed in `label_counts["digital"]`.
- The `evidenced` / `unevidenced` split on register evidence: a document without any matched marker or signal is *without register evidence*, never a confident verdict.
- A casual-dominant corpus adds the normalize-before-MSA-models recommendation; a mixed-register corpus adds the register-separation recommendation; when the two triage endpoints differ, the spread is named at `most_formal` and `most_casual`.
- `InvalidTextError` for a bare `str` (pass a one-element list) or non-`str` members (the error names the index).
- Empty iterables are valid and produce the honest zero report (with the canonical all-zero `label_counts` skeleton); there is no exception to catch around empty input.
- `report.summary()` is a one-line deterministic description safe for logs and agent traces.
- The CLI command `aranorm stylereport -f FILE [--json]` routes through the same surface — JSON output equals `to_dict()` plus the `"texts"` echo.

## 12. FAQ

**Does corpus_style() use a model?**
No. It runs the built-in deterministic register scorer (`StyleAnalyzer`, lexicon- and pattern-based over the three signal families — formal MSA markers, colloquial markers, digital signals) over every document — no models, no network, fully deterministic.

**Why did my document get label "digital" with index 0.0?**
The engine found no register evidence at all (empty text, punctuation-only text, or plain Arabic prose matching no formal/colloquial marker and carrying no emoji/elongation). The neutral band `(-0.03, 0.03]` maps to `digital` — such a document is reported as *without register evidence* (counted in `unevidenced` and `assumed_digital_count`); it never counts toward `label_counts`, `dominant_label` or the triage entry points, and it contributes 0.0 to `mean_index`.

**What is assumed_digital_count?**
The count of zero-evidence documents that read `digital` at index `0.0` — the engine's neutral-band default. That verdict is *assumed, not measured*: the corpus report counts those documents separately so you can review them with `style()` before trusting the register split. It always equals `unevidenced`.

**Why did my emoji-heavy text come out "informal" instead of "digital"?**
Digital signals enter the index with weight `0.35`: strong digital density (multiple emoji over a short text) pushes the index to `-0.35`, which crosses the `-0.25` informal threshold. The `digital` band `(-0.03, 0.03]` is reached either by *weak* digital density over a long text (evidenced digital) or by *zero* evidence (assumed digital). Both layers are reported honestly.

**What counts toward dominant_label — indices or documents?**
Documents. `label_counts` and `dominant_count` count documents per label; `mean_index` aggregates indices. A corpus can lean `formal` by document count while its informal documents carry the most extreme indices — read both layers before acting.

**Is the report deterministic?**
Yes — no models, no randomness; the same corpus yields byte-identical `to_json()` in every process (regression-locked under three `PYTHONHASHSEED` values).

**How does it differ from dialects()/corpus_dialects()?**
Register and variety are orthogonal questions. `corpus_style()` asks *how* a document is written (formal MSA prose vs dialectal chat vs digital chat); `corpus_dialects()` asks *which variety* it carries (EGY, GLF, LEV, ... MSA). A Gulf dialect tweet and an Egyptian dialect tweet both score "informal" on `corpus_style()`, but `corpus_dialects()` separates GLF from EGY.
