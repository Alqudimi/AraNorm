# One-call dialect identification — `dialect()`

**AraNorm v1.33.0** · `dialect()` · `DialectIdentification` · `ALL_DIALECT_LABELS` · `DialectIdentifier` · CLI `aranorm dialect`

The first question an AI assistant should ask about a raw Arabic
string is not "what does it mean?" but *which Arabic is this?* — a
tweet from Cairo, a WhatsApp message from Riyadh, and a news article
share a script but not a vocabulary, and every downstream choice
(stop-word lists, stemmers, codafication targets, normalization
presets) depends on the answer. The engine has been in AraNorm since
the dialect stage shipped (`DialectIdentifier`, the `dialect` CLI
command, the pipeline's `dialect_id` stage) — but until 1.33.0 there
was no top-level one-call import. The one-call dialect surface closes
that gap:

```python
from aranorm import dialect

result = dialect("إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق")
result.dialect_label       # "EGY"
result.confidence_score    # 0.95
result.is_msa              # False
```

> **157 named public exports** · weighted lexical markers over ten
> labels · fully deterministic, offline · no models, no network, no
> randomness · same input → same label, same score · optional CAMeL
> Tools model upgrade · typical cost < 1 ms for a screenful of text

---

## Contents

1. [Why a dialect-identification surface](#1-why-a-dialect-identification-surface)
2. [Quick start](#2-quick-start)
3. [The result record](#3-the-result-record)
4. [Supported dialect labels](#4-supported-dialect-labels)
5. [How confidence works](#5-how-confidence-works)
6. [Restricting candidates: `supported`](#6-restricting-candidates-supported)
7. [The CAMeL Tools model upgrade](#7-the-camel-tools-model-upgrade)
8. [CLI: `aranorm dialect`](#8-cli-aranorm-dialect)
9. [Errors you can get](#9-errors-you-can-get)
10. [Recipes with the rest of the toolkit](#10-recipes-with-the-rest-of-the-toolkit)
11. [For AI agents](#11-for-ai-agents)
12. [FAQ](#12-faq)

---

## 1. Why a dialect-identification surface

- **"Which Arabic is this?" is a top-3 text ask.** Before an AI
  assistant can normalize, lemmatize, stem, summarize or route an
  Arabic text, it needs to know the variety. One importable function
  with a stable, JSON-ready record puts the answer one call away —
  no pipeline construction, no stage wiring.
- **Four entry points, one engine.** `dialect()` (top-level import),
  `aranorm dialect` (CLI), the pipeline's `dialect_id` stage and — for
  the full-accuracy path — CAMeL Tools, all rest on the same
  `DialectIdentifier`. 1.33.0 routes the CLI handler through the new
  surface, so the entry points can never drift apart.
- **Deterministic by construction.** No neural models, no API calls,
  no RNG. The label and confidence are pure functions of the input
  text: reproducible, cacheable, safe for offline environments and CI.
- **Typed validation, fail fast.** Passing `supported=["XYZ"]`
  previously created an identifier that scanned an empty dialect set
  and silently answered `MSA 0.40`; the surface now raises
  `ConfigurationError` naming the valid labels instead.

## 2. Quick start

Executed with 1.33.0 (outputs are real):

```python
from aranorm import dialect

dialect("إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق").dialect_label
# 'EGY'

dialect("شخبارك؟ ابغى أروح الدامسة الحين بس ما أدري وين الطريق").dialect_label
# 'GLF'

dialect("شو الأخبار؟ بدي أروح عالسوق هلق بس ما منيح الطريق").dialect_label
# 'LEV'

dialect("إنّ اللغة العربية بحر واسع، وكان الكتاب دليلاً على ذلك، وبالتالي فهمتُ المعنى").confidence_score
# 0.83   (MSA, is_msa=True)

dialect("بزاف ديال الشغل واش راك داير اليوم؟ خاصني نمشي دابا").dialect_label
# 'NOR'
```

Empty and non-Arabic text are **valid** — a machine-checkable "not
enough signal" verdict, not an exception:

```python
dialect("")
# DialectIdentification(dialect_label='UNK', confidence_score=0.0, is_msa=False)

dialect("Hello world 123")
# DialectIdentification(dialect_label='UNK', confidence_score=0.0, is_msa=False)
```

## 3. The result record

`dialect()` returns a frozen
[`DialectIdentification`](api.md) record — the same class the pipeline
stage and the CLI have always returned:

| Field | Type | Meaning |
|-------|------|---------|
| `dialect_label` | `str` | One of the ten labels in [§4](#4-supported-dialect-labels), or `UNK` |
| `confidence_score` | `float` | Soft confidence in `[0.0, 0.95]`; `0.0` for `UNK` |
| `is_msa` | `bool` | `True` when the label is `MSA` (including the no-marker fallback) |
| `dialect` | `str` | Backward-compatible short alias of `dialect_label` |

New in 1.33.0 — JSON-ready serialization on the record itself, with
keys matching the CLI `--json` output exactly:

```python
result = dialect("إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق")
result.to_dict()
# {'dialect': 'EGY', 'confidence': 0.95, 'is_msa': False}

result.to_json(indent=2)
# {
#   "dialect": "EGY",
#   "confidence": 0.95,
#   "is_msa": false
# }
```

## 4. Supported dialect labels

Labels follow the CAMeL Tools schema (uppercase ISO-like codes);
`ALL_DIALECT_LABELS` is the frozenset of all ten, exported at top
level so agents can enumerate them programmatically:

| Code | Variety | Region / countries | Lexical markers |
|------|---------|--------------------|----------------:|
| `EGY` | Egyptian | Egypt | 33 |
| `GLF` | Gulf | Saudi Arabia, UAE, Kuwait, Bahrain, Qatar, Oman | 25 |
| `LEV` | Levantine | Syria, Lebanon, Palestine, Jordan | 25 |
| `IRQ` | Iraqi | Iraq | 14 |
| `NOR` | North African | Algeria, Libya, Morocco | 18 |
| `TUN` | Tunisian | Tunisia | 16 |
| `YEM` | Yemeni | Yemen | 12 |
| `MSA` | Modern Standard | pan-Arab (Fus-ha) | 21 |
| `SDN` | Sudanese | Sudan | 19 |
| `MTN` | Mauritanian | Mauritania | 8 |

```python
from aranorm import ALL_DIALECT_LABELS

sorted(ALL_DIALECT_LABELS)
# ['EGY', 'GLF', 'IRQ', 'LEV', 'MSA', 'MTN', 'NOR', 'SDN', 'TUN', 'YEM']
```

Each label is identified by *weighted word-level lexical markers*
(higher weight = stronger discriminator; e.g. `دلوقتي` weight 3 for
EGY, `هلق` weight 3 for LEV, `بزاف` weight 3 for NOR, `برشا` weight 3
for TUN). Markers match whole Arabic tokens or phrases only —
boundary-aware matching means `شلونك` contributes the `شلونك` marker
but not also the `شلون` marker.

## 5. How confidence works

The heuristic score is a transparent soft function of the marker
evidence — no black box:

- **No Arabic at all** (empty text, whitespace, Latin digits only) →
  `UNK` with confidence `0.0`.
- **Arabic text, zero dialect markers matched** → the engine's MSA
  default: `MSA` with confidence `0.40`, `is_msa=True`.
- **At least one marker hit** → the winner is the label with the
  highest weighted marker score; confidence is
  `0.55 + gap × 0.05 + top_score × 0.02`, capped at `0.95`, where
  *gap* is the distance between the winner and the runner-up (a clear
  separation boosts confidence; a tie stays near the floor).

```python
from aranorm import dialect

dialect("كتب الطالب الواجب في الدفتر بخط جميل")
# DialectIdentification(dialect_label='MSA', confidence_score=0.4, is_msa=True)
```

**Distinguishing `UNK` from `MSA 0.40`:** `UNK` means "this is not
usable Arabic input"; `MSA 0.40` means "this is Arabic, but nothing in
it points to a specific dialect". Check `dialect_label == "UNK"`
first, then branch.

## 6. Restricting candidates: `supported`

When your application only understands a subset of varieties, pass
`supported` — the engine then scores only those labels' markers:

```python
from aranorm import dialect

dialect("شخبارك؟ ابغى أروح الدامسة الحين بس ما أدري وين الطريق", supported=["EGY", "LEV"])
# DialectIdentification(dialect_label='MSA', confidence_score=0.4, is_msa=True)
# GLF markers are excluded, no EGY/LEV markers match → MSA fallback
```

Invalid labels fail fast with a typed error naming the valid set:

```python
dialect("نص", supported=["XYZ"])
# ConfigurationError: dialect() unsupported dialect label 'XYZ'; valid labels: EGY, GLF, IRQ, LEV, MSA, MTN, NOR, SDN, TUN, YEM

dialect("نص", supported=[42])
# ConfigurationError: dialect() supported entries must be str, got int
```

## 7. The CAMeL Tools model upgrade

The heuristic is dependency-free and instant, but for model-level
accuracy (>90% on the MADAR benchmark) install the optional extra and
pass `use_camel_tools=True`:

```bash
pip install aranorm[camel]
```

```python
from aranorm import dialect

dialect("إزاي الحال؟", use_camel_tools=True)
# IntegrationUnavailableError if camel_tools is not installed —
# install with: pip install aranorm[camel]
```

The default (`use_camel_tools=False`) **never** touches the optional
dependency: a missing install only matters when you explicitly ask for
the model. Both paths return the same `DialectIdentification` record.

## 8. CLI: `aranorm dialect`

The CLI command has existed for several releases; since 1.33.0 it
routes through the same `dialect()` surface and gains two flags —
`--supported` (comma-separated candidate labels) and `--camel` (use
the CAMeL Tools model).

```text
aranorm dialect <text> [--supported LABELS] [--camel] [--json]
```

**Output.** Human mode prints the dialect label, a confidence
percentage, and whether the text is MSA. JSON mode returns
`dialect`, `confidence`, `is_msa` — identical to
`DialectIdentification.to_dict()`.

```console
$ aranorm dialect "شخبارك؟ ابغى أروح الدامسة الحين بس ما أدري وين الطريق"
Dialect    : GLF
Confidence : 95%
Is MSA     : No
```

```console
$ aranorm dialect --json "شو الأخبار؟ بدي أروح عالسوق هلق بس ما منيح الطريق"
{
  "dialect": "LEV",
  "confidence": 0.95,
  "is_msa": false
}
```

```console
$ aranorm dialect --json --supported "EGY,GLF" "شخبارك؟ ابغى أروح الدامسة الحين بس ما أدري وين الطريق"
{
  "dialect": "GLF",
  "confidence": 0.95,
  "is_msa": false
}
```

Invalid labels and a missing CAMeL install exit non-zero with the
error on stderr:

```console
$ aranorm dialect --supported "XYZ" "نص"
Error: dialect() unsupported dialect label 'XYZ'; valid labels: EGY, GLF, IRQ, LEV, MSA, MTN, NOR, SDN, TUN, YEM
$ echo $?
1
```

## 9. Errors you can get

```python
from aranorm import dialect

dialect(123)
# InvalidTextError: dialect() expects a str, got int

dialect(None)
# InvalidTextError: dialect() expects a str, got NoneType

dialect("نص", supported=["XYZ"])
# ConfigurationError: dialect() unsupported dialect label 'XYZ'; valid labels: EGY, GLF, IRQ, LEV, MSA, MTN, NOR, SDN, TUN, YEM

dialect("نص", supported=[42])
# ConfigurationError: dialect() supported entries must be str, got int

dialect("نص", supported=["  "])
# ConfigurationError: dialect() supported entries must be non-empty

dialect("نص", use_camel_tools=True)
# IntegrationUnavailableError: CAMeL Tools is required for model-based dialect identification; install with: pip install aranorm[camel]
```

Empty and non-Arabic text are **not** errors: `dialect("")` and
`dialect("Hello")` yield `UNK / 0.0 / False` (see [§2](#2-quick-start)).

## 10. Recipes with the rest of the toolkit

**Route each message by its variety.** Deterministic, so batch jobs
are reproducible:

```python
from aranorm import dialect

messages = [
    "إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق",
    "شخبارك؟ ابغى أروح الدامسة الحين بس ما أدري وين الطريق",
    "كتب الطالب الواجب في الدفتر بخط جميل",
]
for message in messages:
    result = dialect(message)
    print(result.dialect_label, result.confidence_score)
# EGY 0.95
# GLF 0.95
# MSA 0.4
```

**Identify, then normalize with the right preset.** The dialect label
chooses the cleaning strength:

```python
from aranorm import dialect, normalize

raw = "إزاي الحال؟   عايز  أروح دلوقتي 😍"
preset = "social_media" if dialect(raw).dialect_label == "EGY" else "standard"
normalize(raw, preset=preset)
# 'ازاي الحال? عايز اروح دلوقتي'
```

**Pipeline codafication / MSA rewriting.** The full dialect ecosystem
(dialect→CODA/MSA rewriting, dialect-aware stop words) lives in the
pipeline stage — see the [Dialects guide](dialects.md) for the deep
dive:

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig

pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="deep", dialect_target="msa"))
result = pipeline.process("شلونك يا خوي وايد زين دلوقتي")
result.dialect             # 'GLF'
result.dialect_confidence  # 0.95
result.msa_text            # 'كيف حالك يا خوي كثير جيد الآن'
```

**Tag a dataset for training.** Emit one JSON line per text, ready
for any downstream trainer:

```python
import json

from aranorm import dialect

for line in corpus_lines:
    record = dialect(line).to_dict()
    record["text"] = line
    print(json.dumps(record, ensure_ascii=False))
```

## 11. For AI agents

- **Import**: `from aranorm import dialect` — one call, no setup.
- **When to use**: any "what dialect is this? / أي لهجة؟ / Egyptian
  or Gulf or Levantine? / is this MSA?" request about Arabic text —
  and *before* choosing normalization presets, stop-word scopes or
  codafication targets.
- **Decision order**: `UNK` → not usable Arabic; `MSA` → pan-Arab
  pipeline defaults are safe; any dialect label → pick that variety's
  stop-word list / codafication target (see the
  [Dialects guide](dialects.md)).
- **Determinism**: same input → same output; safe to cache.
- **JSON**: `result.to_dict()` / `result.to_json()` for structured
  replies; keys identical to `aranorm dialect --json`.
- **Discovery**: `aranorm.capabilities()` advertises the surface in
  its `dialect_id` section (`labels`, `method`,
  `confidence_cap`, `msa_fallback_confidence`, `optional_model`) —
  agents can enumerate the ten labels without reading these docs.
- **Honesty about limits**: the heuristic is a lexical-marker
  classifier, not a neural model. Marker-free dialect sentences,
  code-switched text and heavy Latin transliteration can mislabel;
  short strings (< 5 words) carry little evidence; an `MSA 0.40`
  verdict on dialect-looking text means zero markers matched — treat
  it as a hint, not a verdict. For benchmark-grade
  accuracy install `aranorm[camel]` and pass `use_camel_tools=True`.
- **Full guide (Arabic)**: [docs/ar/dialect-identification.md](ar/dialect-identification.md).

## 12. FAQ

**Does `dialect()` use an ML model?** Not by default. Weighted
word-level lexical markers for ten labels — no downloads, no GPU, no
network, fully offline and deterministic. The optional CAMeL Tools
model is opt-in via `use_camel_tools=True`.

**Why did my Gulf sentence return `MSA 0.40`?** Either it contained
zero dialect markers (the engine's MSA fallback for marker-free
Arabic) or you restricted `supported` to a set excluding its markers.
Pass the full candidate set (the default) and check the confidence.

**Is `UNK` an error?** No — it is a valid "not enough Arabic signal"
verdict for empty, whitespace-only or non-Arabic input, with
confidence `0.0`. Branch on it before trusting any label.

**What is the difference between `dialect()` and the pipeline's
dialect stage?** The pipeline stage (`dialect_id`) runs inside
`pipeline.process(...)` and feeds codafication / MSA rewriting
(`--dialect-target`); `dialect()` is the standalone one-call question
"which variety is this?" Both share the same `DialectIdentifier` —
one implementation, zero drift.

**What is the difference between `dialect()` and `DialectTarget`?**
`DialectTarget` configures the pipeline's rewriting stage (where the
dialect text should *go* — CODA or MSA); `dialect()` reports where the
text *is from*. Identification first, rewriting second —
see the [Dialects guide](dialects.md).

**How accurate is the heuristic?** Strong for marker-rich dialect
text (confidence typically 0.75–0.95 on messages carrying
characteristic vocabulary); honest-weak on marker-free MSA-like
sentences (returns the documented `MSA 0.40` fallback). For
benchmark-grade accuracy use the CAMeL Tools model.
