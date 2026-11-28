# ML Models & Optional Backends — النماذج والخلفيات الاختيارية

AraNorm's core installs **zero third-party dependencies**, yet dialect identification, dialect→MSA rewriting, and CODA codification all work out of the box. They work because the defaults are fast, deterministic **heuristic engines**. This guide documents the optional machine-learning layer that sits *on top* of that core: the model adapter classes in `aranorm.models`, the Transformers/CAMeL Tools backends they wrap, the exact install commands, the config flags that switch engines, and the fallback behavior you get when the heavy libraries are absent.

If you only read one section, make it [Scenario walkthroughs](#scenario-walkthroughs) — it shows every tier working side by side.

---

## Table of contents

1. [Design philosophy: heuristics first, models opt-in](#design-philosophy-heuristics-first-models-opt-in)
2. [Installation: the extras](#installation-the-extras)
3. [The model adapter layer](#the-model-adapter-layer)
4. [The Transformers backend](#the-transformers-backend)
5. [CAMeL Tools integration](#camel-tools-integration)
6. [Plugging models into the pipeline](#plugging-models-into-the-pipeline)
7. [HuggingFace `datasets` normalizer](#huggingface-datasets-normalizer)
8. [Config flags that govern model behavior](#config-flags-that-govern-model-behavior)
9. [Scenario walkthroughs](#scenario-walkthroughs)
10. [Performance and quality trade-offs](#performance-and-quality-trade-offs)
11. [Troubleshooting](#troubleshooting)

---

## Design philosophy: heuristics first, models opt-in

Every capability in AraNorm has a dependency-free implementation, and — only when you ask for it — a model-backed upgrade path:

| Capability | Default engine (always available) | Model-backed upgrade |
|---|---|---|
| Dialect identification | Weighted lexical markers for 10 labels (`EGY, GLF, LEV, IRQ, NOR, TUN, MSA, YEM, SDN, MTN`) | CAMeL Tools pretrained identifier — >90% accuracy on the MADAR corpus (`[camel]` extra) |
| Dialect → MSA rewriting | `RuleBasedMSAStrategy` — whole-word rewrites from the bundled `dialect_mappings.json` | Seq2Seq Transformer (`[ml]` extra, `MSAModel`) |
| Dialect → CODA codification | `RuleBasedCODAStrategy` — conservative orthographic fixes | Seq2Seq Transformer (`[ml]` extra, `CODAModel`) |
| Arabizi transliteration | Deterministic digit/letter tables in `ArabiziProcessor` | — (no ML tier; the tables are the whole job) |

Three rules make this safe in production:

1. **Importing `aranorm` never needs `transformers`, `torch`, or `camel_tools`.** In `pyproject.toml` the core `dependencies` list is literally empty; the ML imports happen *inside* methods, at call time.
2. **Models are never loaded at construction.** Every adapter class is lazy — instantiating `MSAModel("...")` or `DialectIDModel()` costs nothing, touches no network, and imports nothing heavy. Weights load on the first prediction call.
3. **Optional is optional.** A missing library is never silently ignored: if you *explicitly request* a model-backed path, you get a precise `IntegrationUnavailableError` naming the exact `pip install` command. If you don't request it, the heuristic tier runs and nothing ever raises.

---

## Installation: the extras

The optional extras are defined in `pyproject.toml`. The exact names and contents:

```bash
# CAMeL Tools — model-based dialect identification (MADAR corpus, >90% accuracy)
pip install "aranorm[camel]"
# → camel-tools>=1.5.0

# Neural CODA / MSA normalization via HuggingFace Seq2Seq models
pip install "aranorm[ml]"
# → transformers>=4.30.0, torch>=2.0.0, sentencepiece>=0.1.99

# Everything: all integrations + all optional libraries
pip install "aranorm[full]"
# → camel-tools>=1.5.0, pyarabic>=0.6.0, tnkeeh>=0.0.9, tahdheeb>=0.1.1,
#   transformers>=4.30.0, torch>=2.0.0, sentencepiece>=0.1.99,
#   emoji>=2.0.0, regex>=2023.0.0, tqdm>=4.65.0
```

> **Tip:** `[ml]` installs PyTorch — a multi-gigabyte download on most platforms. That is exactly why it is *not* part of the default install. The core library (all four presets, stop words, 45+ analyzers, CLI, HTTP server) never needs it.

Python 3.9 – 3.13 is supported. The HuggingFace `datasets` normalizer covered [below](#huggingface-datasets-normalizer) is *not* part of any extra — it needs a plain `pip install datasets`.

---

## The model adapter layer

All adapters live in `aranorm.models` and are re-exported at the top of the package:

```python
from aranorm.models import CODAModel, DialectIDModel, MSAModel
```

### `TransformersSeq2SeqModel` — the shared lazy base

`MSAModel` and `CODAModel` are thin facades over one base class (importable as `aranorm.models._transformers_model.TransformersSeq2SeqModel` when you want a generic Seq2Seq wrapper with no opinion about the target):

| Member | Signature | Behavior |
|---|---|---|
| Constructor | `TransformersSeq2SeqModel(model_name, device=None, max_new_tokens=128)` | Stores parameters only — no download, no import of `transformers` |
| `predict` | `predict(text: str) -> str` | Delegates to `predict_batch([text])`; single-string convenience |
| `predict_batch` | `predict_batch(texts: List[str]) -> List[str]` | Loads the model on first call, tokenizes with `padding=True, truncation=True, max_length=512`, generates in **one forward pass**, decodes with `skip_special_tokens=True`. Empty list → `[]` without loading anything |
| `is_loaded` | `is_loaded() -> bool` | `True` once tokenizer and model weights are resident |
| `unload` | `unload() -> None` | Drops tokenizer and model references; next predict re-loads |

Constructor parameters:

- **`model_name`** — any Hugging Face Hub identifier for a Seq2Seq model (e.g. `"Helsinki-NLP/opus-mt-ar-ar"`). There is no default: you choose the model.
- **`device`** — a torch device string (`"cpu"`, `"cuda:0"`). When given, *both* the model and the encoded input tensors are moved to it. When `None`, the model stays on its default device.
- **`max_new_tokens`** — generation budget per input, default `128`.

### `MSAModel` — dialectal → Modern Standard Arabic

```python
from aranorm.models import MSAModel

model = MSAModel("Helsinki-NLP/opus-mt-ar-ar", device="cpu", max_new_tokens=128)

model.normalize("شلونك؟")                  # one string → MSA string
model.normalize_batch(["شلونك؟", "إزاي؟"]) # many strings, one forward pass
```

`MSAModel` inherits everything from `TransformersSeq2SeqModel` (`predict`, `predict_batch`, `is_loaded`, `unload`) and adds the domain-named aliases `normalize` / `normalize_batch`. Use it when you want full sentence-level rewriting of dialect text into MSA — the neural counterpart of the rule-based `dialect_target="msa"` pipeline option.

### `CODAModel` — dialectal → CODA orthography

```python
from aranorm.models import CODAModel

model = CODAModel("CAMeL-Lab/arabart")     # your chosen Seq2Seq CODA model
model.normalize("شلونك وايد مبسوط")
model.normalize_batch(["شلونك", "خوش حيل"])
```

CODA (Conventional Orthography for Dialectal Arabic) keeps the *dialect* but spells it consistently — the standard target for dialect corpora. `CODAModel` deliberately ships **no default model identifier**: appropriate CODA models are domain-specific and change over time. Community options include models published by CAMeL Lab or QCRI on the Hugging Face Hub; the CAMeL-Lab `arabart` family is a common starting point.

### `DialectIDModel` — CAMeL-backed dialect prediction

| Member | Signature | Behavior |
|---|---|---|
| Constructor | `DialectIDModel(supported_dialects=None)` | Accepts an optional sequence of dialect labels (upper-cased internally); no model load |
| `predict` | `predict(text: str) -> tuple` | Returns `(label, confidence)` — label upper-cased, confidence a `float`. The CAMeL `DialectIdentifier.pretrained()` model loads on the first call and is cached on the instance |

The `supported_dialects` filter turns the model into a router: if the predicted label is **not** in your allow-list, `predict` returns `("UNK", 0.0)` instead of an out-of-domain label:

```python
from aranorm.models import DialectIDModel

did = DialectIDModel(supported_dialects=["EGY", "GLF", "LEV"])

did.predict("شلونك اليوم؟ شخبارك")   # e.g. ('GLF', 0.93)
did.predict("نص فرنسي")             # label outside the allow-list → ('UNK', 0.0)
```

> **Tip:** there is no Transformers-based dialect ID in AraNorm — the model tier for identification is CAMeL Tools. The `[ml]` extra covers *normalization* models (`MSAModel`, `CODAModel`), `[camel]` covers *identification*.

---

## The Transformers backend

What actually happens when you call `MSAModel(...).normalize(text)`:

**With `transformers` installed (`pip install "aranorm[ml]"`):**

1. Construction — nothing happens. Only the three constructor arguments are stored.
2. First `normalize` / `normalize_batch` — `_load()` runs: `from transformers import AutoModelForSeq2SeqLM, AutoTokenizer` (import deferred to this moment), then `AutoTokenizer.from_pretrained(model_name)` and `AutoModelForSeq2SeqLM.from_pretrained(model_name)`. If `device` was given, the model is moved with `.to(device)`. **This step needs network access to the Hugging Face Hub the first time** (afterwards the local HF cache is used).
3. Generation — inputs are tokenized (`padding=True`, `truncation=True`, `max_length=512`), moved to `device` if set, passed to `model.generate(**encoded, max_new_tokens=...)`, and decoded with `skip_special_tokens=True`. For a batch, all outputs come back in input order.
4. Later calls reuse the resident weights; `is_loaded()` reports `True` until you call `unload()`.

**Without `transformers` installed:**

- Construction still succeeds — an offline, dependency-free process.
- The *first prediction* raises `IntegrationUnavailableError` with the message:
  `Transformers is not installed; use 'pip install aranorm[ml]'`.
- A load failure (bad model ID, no network, corrupted cache) raises `NormalizationError`: `failed to load model '<model_name>'`.
- A generation failure (e.g. out-of-memory during `generate`) raises `NormalizationError`: `failed to generate output with model '<model_name>'`.

That is the whole contract: **two exception types, three failure modes, no silent degradation**. Catch `IntegrationUnavailableError` to branch to a heuristic fallback; see [Scenario 6](#scenario-6-fallback-behavior-without-deps).

The same contract is reused by the pipeline-level `ModelDialectStrategy` ([below](#plugging-models-into-the-pipeline)), whose messages are `Transformers is required for model-backed normalization; install with: pip install aranorm[ml]` and `model normalization failed for '<model_name>'`.

---

## CAMeL Tools integration

CAMeL Tools enters AraNorm in two places, both requiring `pip install "aranorm[camel]"` (`camel-tools>=1.5.0`):

### 1. The `DialectIDModel` adapter

Covered [above](#dialectidmodel--camel-backed-dialect-prediction). Without `camel_tools` installed, `predict` raises:

```
IntegrationUnavailableError: CAMeL Tools is not installed; use 'pip install aranorm[camel]'
```

If the CAMeL model itself fails mid-prediction, AraNorm wraps it in `DialectDetectionError("CAMeL Tools dialect prediction failed")`.

### 2. The `DialectIdentifier` stage

The pipeline's built-in dialect tagging is powered by `aranorm.stages.dialect_id.DialectIdentifier`, which runs **both engines behind one interface**:

```python
from aranorm.stages.dialect_id import DialectIdentifier

# A) Heuristic engine — default, dependency-free
heuristic = DialectIdentifier()

# B) Model engine — CAMeL Tools
model_based = DialectIdentifier(use_camel_tools=True)

# Both return the same frozen dataclass:
result = heuristic.identify("إزيك عامل إيه النهاردة؟")
print(result.dialect_label, round(result.confidence_score, 2), result.is_msa)
# EGY 0.69 False
print(result.dialect)   # backward-compatible alias → 'EGY'
```

The heuristic engine scores weighted lexical markers (each marker has a weight of 1–3; boundary-aware matching prevents `شلونك` double-counting as `شلون`). Text with no Arabic or no markers at all yields `("MSA", 0.40, True)`; matched-marker confidence is soft-capped in `[0.55, 0.95]`. Asking for `use_camel_tools=True` without the `[camel]` extra raises `IntegrationUnavailableError`:

```
CAMeL Tools is required for model-based dialect identification; install with: pip install aranorm[camel]
```

while a failing CAMeL call surfaces as `DialectDetectionError("CAMeL Tools could not identify the dialect")` and is logged with a full traceback.

---

## Plugging models into the pipeline

`aranorm.stages.dialect_norm` implements dialect-target normalization as a **strategy pattern**, so the pipeline can swap rule-based and neural engines without touching call sites:

| Strategy | Target | Dependencies | Source of truth |
|---|---|---|---|
| `RuleBasedCODAStrategy` | CODA | none | Hard-coded ordered whole-word fixes (هاذا → هذا، انشاءالله → إن شاء الله، اكل → أكل …) |
| `RuleBasedMSAStrategy` | MSA | none | `data/dialect_mappings.json` — 292 dialect→MSA mappings, longest-source-first |
| `ModelDialectStrategy` | CODA or MSA | `[ml]` extra | Any Hugging Face Seq2Seq model you name |

`DialectNormalizer` routes to whichever strategy matches its `target`, and accepts custom strategies through the same constructor:

```python
# Rule-based (this is what PipelineConfig(dialect_target="msa") uses internally):
from aranorm.stages.dialect_norm import DialectNormalizer

normalizer = DialectNormalizer("msa")
normalizer.process("شلونك وايد زين اليوم")   # كيف حالك كثير جيد اليوم

# Neural — inject the model strategy:
# pip install "aranorm[ml]"
from aranorm.stages.dialect_norm import ModelDialectStrategy

neural = DialectNormalizer(
    target="msa",
    msa_strategy=ModelDialectStrategy("Helsinki-NLP/opus-mt-ar-ar", device="cpu"),
)
neural.process("شلونك وايد زين اليوم")       # fluent sentence-level MSA rewrite
```

`ModelDialectStrategy(model_name, device=None, max_new_tokens=128)` follows the same lazy contract as the adapters — nothing downloads until the first `normalize` call, a missing `transformers` raises `IntegrationUnavailableError`, and load/generation failures raise `NormalizationError`. Any custom class implementing `normalize(text) -> str` can be passed as `coda_strategy` / `msa_strategy`, which makes this the natural extension point for in-house models.

---

## HuggingFace `datasets` normalizer

AraNorm also ships a map-style adapter for HuggingFace `datasets` — not part of any extra; it needs a plain `pip install datasets`:

```python
# pip install datasets
from datasets import load_dataset
from aranorm.integrations import HuggingFaceNormalizer

ds = load_dataset("twitter_ar_sarcasm_detection", split="train")
norm = HuggingFaceNormalizer(batch_size=512)        # optional: pipeline=..., num_proc=...

ds_normalized = norm.normalize_dataset(ds, text_column="text")
# → adds a "text_normalized" column (rename with output_column=...,
#   drop the original with remove_original=True)

ds_expanded = norm.expand_dataset(ds, text_column="text")
# → adds one column per requested NormalizationResult field:
#   normalized_text, dialect, dialect_confidence (override with fields=[...])
```

Works with both `Dataset` and `DatasetDict`; missing `datasets` raises `IntegrationUnavailableError` at construction. The full story (plus the pandas, spaCy, NLTK and scikit-learn adapters) is in the [Integrations guide](integrations.md).

---

## Config flags that govern model behavior

Model backends are opt-in per call site, but these `PipelineConfig` and stage options control everything around them (see the [Configuration guide](configuration.md) for the complete field list):

| Option | Where | Values | Effect |
|---|---|---|---|
| `dialect_target` | `PipelineConfig` | `"none"` (default), `"coda"`, `"msa"` | Populates `result.coda_text` / `result.msa_text` using the rule-based strategies; `"coda"`/`"msa"` route through `DialectNormalizer` |
| `supported_dialects` | `PipelineConfig` | `Optional[List[str]]`, e.g. `["EGY", "GLF"]` | Restricts the dialect universe the pipeline will consider |
| `use_camel_tools` | `DialectIdentifier(...)` | `bool`, default `False` | `True` switches the identification stage from the heuristic engine to CAMeL Tools |
| `supported_dialects` | `DialectIdentifier(...)`, `DialectIDModel(...)` | `Optional[Sequence[str]]` | Allow-list; unsupported predictions come back `UNK` / are excluded from scoring |
| `coda_strategy` / `msa_strategy` | `DialectNormalizer(...)` | any `DialectStrategy` | Defaults are the rule-based strategies; pass `ModelDialectStrategy(...)` for the neural tier |

There is deliberately **no** `use_ml=True` flag on `PipelineConfig`: neural models need a model identifier, so they are always constructed explicitly (`MSAModel("...")` or `ModelDialectStrategy("...")`) and injected where you want them. That keeps the core config serializable and offline-safe.

---

## Scenario walkthroughs

### Scenario 1: Pure heuristic, zero dependencies

Everything here runs on a bare `pip install aranorm`:

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
from aranorm.stages.dialect_id import DialectIdentifier

# Dialect tagging is part of every pipeline result (heuristic engine):
pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard"))
result = pipeline.process("شلونك وايد زين اليوم؟")
print(result.dialect, round(result.dialect_confidence, 2))   # GLF 0.95

# Rule-based dialect → MSA, driven by the bundled mappings file:
msa_pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard", dialect_target="msa"))
result = msa_pipeline.process("شلونك وايد زين اليوم")
print(result.normalized_text)   # rule-based normalization of the input
print(result.msa_text)          # كيف حالك كثير جيد اليوم (whole-word dialect→MSA mapping)

# Standalone identification with a restricted dialect universe:
identifier = DialectIdentifier(supported_dialects=["EGY", "GLF"])
identification = identifier.identify("إزيك عامل إيه النهاردة؟")
print(identification.dialect_label, identification.is_msa)   # EGY False
```

### Scenario 2: Model-based dialect identification (CAMeL Tools)

```bash
pip install "aranorm[camel]"
```

```python
from aranorm.models import DialectIDModel
from aranorm.stages.dialect_id import DialectIdentifier

# Standalone adapter — predict() returns a (label, confidence) tuple:
did = DialectIDModel(supported_dialects=["EGY", "GLF", "LEV", "MSA"])
label, confidence = did.predict("شلونك اليوم؟ شخبارك")
print(label, confidence)          # e.g. 'GLF' 0.93 (CAMeL Tools output)

# Or the pipeline stage, same result type as the heuristic engine:
model_based = DialectIdentifier(use_camel_tools=True)
identification = model_based.identify("إزيك عامل إيه النهاردة؟")
print(identification.dialect_label, identification.confidence_score, identification.is_msa)
```

The CAMeL model downloads on the **first** `predict`/`identify` call, not at construction — safe to build objects at import time in web workers.

### Scenario 3: Neural MSA correction

```bash
pip install "aranorm[ml]"
```

```python
import torch
from aranorm.models import MSAModel

device = "cuda:0" if torch.cuda.is_available() else "cpu"
model = MSAModel("Helsinki-NLP/opus-mt-ar-ar", device=device, max_new_tokens=128)

print(model.normalize("شلونك؟"))              # first call downloads from the HF Hub
print(model.is_loaded())                      # True — weights cached on the instance
model.unload()                                # release GPU memory between phases
```

### Scenario 4: Neural codafication

```python
from aranorm.models import CODAModel
from aranorm.stages.dialect_norm import DialectNormalizer, ModelDialectStrategy

# Direct adapter:
model = CODAModel("CAMeL-Lab/arabart")        # your chosen Seq2Seq CODA model
print(model.normalize("شلونك وايد مبسوط"))    # CODA keeps the dialect, fixes the orthography

# Or wired into the strategy router used by the pipeline:
neural_coda = DialectNormalizer(
    target="coda",
    coda_strategy=ModelDialectStrategy("CAMeL-Lab/arabart"),
)
print(neural_coda.process("شلونك وايد مبسوط"))
```

### Scenario 5: Batch scoring

Batch mode is the throughput workhorse — one padded forward pass instead of a loop:

```python
from aranorm.models import MSAModel

model = MSAModel("Helsinki-NLP/opus-mt-ar-ar")

texts = [
    "شلونك اليوم؟",
    "إزاي بقى كده؟",
    "شو بتعمل هلق؟",
    "شنو الأخبار؟",
]

msa_texts = model.normalize_batch(texts)      # inputs truncated at 512 tokens
print(len(msa_texts))                         # 4 — outputs in input order

print(model.predict_batch([]))                # [] — empty input never loads the model
```

### Scenario 6: Fallback behavior without deps

The recommended pattern: probe for the optional module yourself, and treat `IntegrationUnavailableError` as the safety net.

```python
import importlib.util

from aranorm.exceptions import IntegrationUnavailableError
from aranorm.models import MSAModel
from aranorm.stages.dialect_norm import DialectNormalizer

HAS_ML = importlib.util.find_spec("transformers") is not None

if HAS_ML:
    strategy = MSAModel("Helsinki-NLP/opus-mt-ar-ar")
else:
    strategy = DialectNormalizer("msa")       # dependency-free tier, same call shape

try:
    print(strategy.normalize("شلونك؟") if hasattr(strategy, "normalize") else strategy.process("شلونك؟"))
except IntegrationUnavailableError as error:
    print(f"neural tier unavailable: {error}")   # names the exact pip command
    strategy = DialectNormalizer("msa")
    print(strategy.process("شلونك؟"))
```

Without the extras installed you will see exactly these messages (they are test-verified):

| Call | Raised error message |
|---|---|
| `MSAModel(...).normalize(...)` / `CODAModel(...).normalize_batch(...)` | `Transformers is not installed; use 'pip install aranorm[ml]'` |
| `DialectIDModel().predict(...)` | `CAMeL Tools is not installed; use 'pip install aranorm[camel]'` |
| `DialectIdentifier(use_camel_tools=True).identify(...)` | `CAMeL Tools is required for model-based dialect identification; install with: pip install aranorm[camel]` |
| `ModelDialectStrategy(...).normalize(...)` | `Transformers is required for model-backed normalization; install with: pip install aranorm[ml]` |

Construction **never** raises — only the first prediction does.

---

## Performance and quality trade-offs

| | Heuristic / rule-based (core) | CAMeL Tools (`[camel]`) | Seq2Seq models (`[ml]`) |
|---|---|---|---|
| **What it does** | Dialect ID + whole-word MSA/CODA rewrites | Dialect identification only | Sentence-level MSA/CODA rewriting |
| **Accuracy** | Solid on marker-heavy social text; conservative rewrites | >90% on the MADAR corpus | Highest fluency — depends on the chosen model |
| **Speed** | Microseconds per text; ~1,600+ texts/s in pipelines | Milliseconds per text (ML classifier) | Slow on CPU; GPU strongly recommended for corpora |
| **Memory** | A few MB of bundled word lists | CAMeL model in process | Model-dependent; hundreds of MB typical |
| **Determinism** | Identical output every run | Identical per model version | Model- and decoding-dependent |
| **Offline** | Fully offline (data bundled in the wheel) | First use downloads CAMeL data | First use downloads from the HF Hub |
| **Batch support** | `process_batch(texts, n_workers=...)` | Loop `predict` (single-string API) | `normalize_batch` — one padded forward pass |
| **Best for** | ETL, search indexing, latency-critical services | Dialect routing at scale, short texts | Corpus preparation, quality-critical rewriting |

A pragmatic hybrid: run the heuristic tier everywhere by default and reserve neural models for the subset your system flags as low-confidence — every pipeline result already carries `dialect_confidence` for exactly this.

---

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `NormalizationError: failed to load model '<id>'` | Model ID typo, gated/removed repo, or download failure | Verify the ID on the HF Hub; check the network; retry after clearing the local cache |
| `IntegrationUnavailableError: Transformers is not installed` | `[ml]` extra missing in this environment | `pip install "aranorm[ml]"` |
| `IntegrationUnavailableError: CAMeL Tools is not installed` / `is required` | `[camel]` extra missing | `pip install "aranorm[camel]"` |
| `NormalizationError: failed to generate output with model '<id>'` | Generation-time failure (often OOM) | Lower `max_new_tokens`, use a smaller model, batch fewer texts, or move to a bigger `device` |
| First prediction hangs or times out | No network access to the Hugging Face Hub / CAMeL data servers | Pre-download in a networked environment and ship the cache (`HF_HOME` for transformers); afterwards everything runs offline |
| `DialectDetectionError: CAMeL Tools dialect prediction failed` | CAMeL model failure mid-prediction | The full traceback is logged; check the CAMeL Tools data installation and input text |
| `torch` / `transformers` version conflicts with other libraries | The `[ml]` floor is `transformers>=4.30.0`, `torch>=2.0.0` | Install the extras in a dedicated virtual environment; AraNorm core itself never constrains them |
| Model works locally, fails in Docker | Weights never downloaded inside the image | Bake the HF cache into the image, or mount a cache volume and warm it with one `normalize` call at startup |

> **Tip:** to keep cold starts fast in services, call `model.predict("مرحبا")` once during worker warm-up — the lazy loader then pays the download cost before the first real request arrives. Use `unload()` on adapters you no longer need to release memory.

---

## Next steps

- **[Integrations guide](integrations.md)** — pandas, scikit-learn, spaCy, NLTK, HuggingFace `datasets` adapters and the error-handling recipe
- **[Dialects guide](dialects.md)** — the dialect labels, detection markers, and mapping tables in depth
- **[Configuration](configuration.md)** — every `PipelineConfig` and `ResourceLimits` field
- **[Performance](performance.md)** — throughput numbers for the heuristic tier
- **[Troubleshooting](troubleshooting.md)** — installation and data-file errors
