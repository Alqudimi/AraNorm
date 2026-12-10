# Explain — per-processor before/after trace of normalization

**AraNorm v1.23.0** · `explain_normalization()` · `ExplainResult` · `ExplainStep` · CLI `aranorm explain`

Ever asked *"why did my text become this?"* — `explain` answers it. It replays
the real pipeline on your real input **one processor at a time** and records
what every single processor did: its name, its stage, whether it changed the
text, and the exact before/after strings. It is the audit trail of a
normalization run.

The guarantee that makes this trustworthy:

> **The replay's `final_text` is byte-identical to
> `ArabicNormalizationPipeline.process(text).normalized_text`** for the same
> configuration and input. Explanation and execution can never drift apart —
> this equality is asserted by tests for every preset.

---

## Contents

1. [Why explain](#1-why-explain)
2. [Quick start](#2-quick-start)
3. [The result objects](#3-the-result-objects)
4. [Presets and step counts](#4-presets-and-step-counts)
5. [Custom pipelines: stop words & dialect targets](#5-custom-pipelines-stop-words--dialect-targets)
6. [CLI usage](#6-cli-usage)
7. [For AI agents](#7-for-ai-agents)
8. [Relation to `steps_trace`](#8-relation-to-steps_trace)
9. [FAQ](#9-faq)

---

## 1. Why explain

- **Debugging a surprising output.** "My text lost the diacritics and the
  double space — which processor did that?" One call lists every change with
  the exact strings.
- **Trust before you commit to a preset.** Compare `standard` vs `deep` on a
  real sample and see exactly what the aggressive preset adds.
- **Agent verification.** An AI assistant can call `explain --json`, verify
  which processors fired, and explain the transformation to the user —
  without reading any documentation.
- **CI sanity checks.** Serialize the whole run with `to_json()` and diff it
  against a stored snapshot to catch unintended dictionary or code changes.

---

## 2. Quick start

```python
from aranorm import explain_normalization

result = explain_normalization("مَرْحَبًا  بالعالم", preset="standard")
print(result.preset)              # "standard"
print(result.total_step_count)    # 15
print(result.changed_step_count)  # 2
for step in result.changed_steps():
    print(step.stage, step.name, step.before, "->", step.after)
print(result.final_text)
```

Executed output:

```text
standard
15
2
cleaner.normalize_whitespace مَرْحَبًا  بالعالم -> مَرْحَبًا بالعالم
normalizer.normalize_diacritics مَرْحَبًا بالعالم -> مرحبا بالعالم
مرحبا بالعالم
```

And the guarantee, verified live:

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig, explain_normalization

text = "مَرْحَبًا  بالعالم"
replay = explain_normalization(text, preset="standard")
pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard"))
assert replay.final_text == pipeline.process(text).normalized_text
```

No output — the assertion simply holds (and does so for every preset in the
test suite).

---

## 3. The result objects

### `ExplainResult`

| Field | Type | Meaning |
|---|---|---|
| `input_text` | `str` | The validated (and hook-processed) input text |
| `preset` | `str` | Preset label the pipeline ran with (`"standard"` by default) |
| `final_text` | `str` | The normalized text — identical to `pipeline.process(...).normalized_text` |
| `dialect` | `Optional[str]` | Dialect label identified for the final text (e.g. `"MSA"`, `"GLF"`) |
| `dialect_confidence` | `Optional[float]` | Identifier confidence, the raw value the pipeline reports |
| `steps` | `List[ExplainStep]` | Ordered records, one per processor |
| `msa_text` | `Optional[str]` | MSA variant when `dialect_target` is set |
| `coda_text` | `Optional[str]` | CODA variant when `dialect_target` is set |
| `stop_words_summary` | `Optional[dict]` | Small JSON-safe summary when the stop-words stage is enabled |

| Member | What it does |
|---|---|
| `total_step_count` | Number of processors that ran |
| `changed_step_count` | Number of processors that modified the text |
| `changed_steps()` | Only the steps with `changed=True`, in execution order |
| `to_dict()` | JSON-serializable dict (adds the two counts) |
| `to_json(indent=2)` | JSON string |
| `ExplainResult.from_dict(data)` | Round-trip rebuild — `from_dict(r.to_dict()) == r` |

### `ExplainStep`

| Field | Type | Meaning |
|---|---|---|
| `stage` | `str` | `"cleaner"` or `"normalizer"` |
| `name` | `str` | The processor's registered name, e.g. `"normalize_diacritics"` |
| `changed` | `bool` | Exactly `before != after` |
| `before` | `str` | Text fed into this processor |
| `after` | `str` | Text produced by this processor |
| `summary` | `str` | `"unchanged"` or `"edited region: -7 chars, +3 chars (length 17 -> 13)"` |

The `summary` trims the common prefix/suffix, so it states the size of the
edited region and is deterministic (no timestamps, no variance between runs).

The full JSON payload of one changed step (executed):

```json
{
  "stage": "cleaner",
  "name": "normalize_whitespace",
  "changed": true,
  "before": "مَرْحَبًا  بالعالم",
  "after": "مَرْحَبًا بالعالم",
  "summary": "edited region: -1 chars, +0 chars (length 18 -> 17)"
}
```

---

## 4. Presets and step counts

The number of steps equals the number of enabled processors. Executed on
`"مَرْحَبًا  بالعالم"`:

| Preset | Steps | Changed | Notes |
|---|---|---|---|
| `light` | 12 | 2 | whitespace + diacritics |
| `standard` | 15 | 2 | adds ligatures, alef, hamza, digits, punctuation, spacing |
| `deep` | 16 | 2 | adds non-Arabic removal |
| `social_media` | 18 | 2 | keeps emojis/hashtags/mentions handling |

Passing a `PipelineConfig` that disables processors shrinks the list
accordingly — the trace always mirrors the real configuration.

---

## 5. Custom pipelines: stop words & dialect targets

Side stages are explained too, without polluting the main chain:

```python
from aranorm import PipelineConfig, StopWordsConfig, explain_normalization

config = PipelineConfig(preset="standard", stop_words_config=StopWordsConfig(mode="remove", scope="universal"))
result = explain_normalization("أنا سعيد جداً اليوم", config=config)
print(result.total_step_count, result.changed_step_count)
print(result.final_text)
print(result.stop_words_summary)
```

Executed output:

```text
15 2
انا سعيد جدا اليوم
{'found': ['اليوم', 'انا', 'جدا'], 'removed_text': 'سعيد', 'processed_text': 'سعيد', 'applied_steps': ['scope:universal', 'mode:remove']}
```

Note the design: the stop-words stage never rewrites the main chain
(`final_text` is still the normalizer's output — exactly what
`pipeline.process(...)` reports), and its effect is reported in
`stop_words_summary` instead.

Dialect targets behave the same way:

```python
r2 = explain_normalization("شلونك اليوم؟", config=PipelineConfig(preset="standard", dialect_target="msa"))
print(r2.final_text)  # شلونك اليوم?
print(r2.msa_text)    # كيف حالك اليوم?
```

Executed output:

```text
final: شلونك اليوم?
msa: كيف حالك اليوم?
```

`coda_text` is populated instead when `dialect_target="coda"`.

You can also explain a pipeline you already built — its hooks, config and
resource limits are reused as-is:

```python
pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="deep"))
result = explain_normalization("مرحبا  بالعالم", pipeline=pipeline)
```

---

## 6. CLI usage

```text
aranorm explain [TEXT] [--file/-f FILE] [--preset PRESET] [--changed-only] [--json]
```

| Option | Meaning |
|---|---|
| `TEXT` (positional) | Text to explain; omit to read from `--file` or stdin |
| `--file`, `-f` | Read the text from a UTF-8 file |
| `--preset` | `light`, `standard` (default), `deep`, `social_media` |
| `--changed-only` | Print only the processors that modified the text |
| `--json` | Print the full machine-readable payload |

Exit codes: `0` success · `1` unreadable input file or runtime error · `2` no
input text was provided.

Human output (executed):

```text
$ aranorm explain "مَرْحَبًا  بالعالم"
Preset : standard
Steps  : 15 total, 2 changed
Dialect: MSA
  [cleaner.remove_html_tags] unchanged (unchanged)
  [cleaner.remove_urls] unchanged (unchanged)
  [cleaner.remove_emails] unchanged (unchanged)
  [cleaner.normalize_whitespace] changed (edited region: -1 chars, +0 chars (length 18 -> 17))
      before: مَرْحَبًا  بالعالم
      after : مَرْحَبًا بالعالم
  [normalizer.normalize_unicode] unchanged (unchanged)
  [normalizer.normalize_ligatures] unchanged (unchanged)
  [normalizer.normalize_alef] unchanged (unchanged)
  [normalizer.normalize_alef_maqsura] unchanged (unchanged)
  [normalizer.normalize_hamza] unchanged (unchanged)
  [normalizer.normalize_diacritics] changed (edited region: -7 chars, +3 chars (length 17 -> 13))
      before: مَرْحَبًا بالعالم
      after : مرحبا بالعالم
  [normalizer.normalize_tatweel] unchanged (unchanged)
  [normalizer.normalize_digits] unchanged (unchanged)
  [normalizer.normalize_punctuation] unchanged (unchanged)
  [normalizer.fix_spacing] unchanged (unchanged)
  [normalizer.normalize_whitespace] unchanged (unchanged)
Final  : مرحبا بالعالم
```

Only the changes (`--changed-only`, executed):

```text
$ aranorm explain "أنا سعيد جداً اليوم" --preset light --changed-only
Preset : light
Steps  : 12 total, 2 changed
Dialect: MSA
  [normalizer.normalize_alef] changed (edited region: -1 chars, +1 chars (length 19 -> 19))
      before: أنا سعيد جداً اليوم
      after : انا سعيد جداً اليوم
  [normalizer.normalize_diacritics] changed (edited region: -1 chars, +0 chars (length 19 -> 18))
      before: انا سعيد جداً اليوم
      after : انا سعيد جدا اليوم
Final  : انا سعيد جدا اليوم
```

`--json` prints the complete `ExplainResult.to_dict()` payload (executed
shape):

```text
$ aranorm explain "مَرْحَبًا  بالعالم" --json
{
  "input_text": "مَرْحَبًا  بالعالم",
  "preset": "standard",
  "final_text": "مرحبا بالعالم",
  "dialect": "MSA",
  "dialect_confidence": 0.4,
  "total_step_count": 15,
  "changed_step_count": 2,
  "steps": [ ... 15 step objects ... ],
  "msa_text": null,
  "coda_text": null,
  "stop_words_summary": null
}
```

---

## 7. For AI agents

`explain` is designed as a **verification tool** for assistants and agents:

1. **Self-check before answering.** After normalizing with
   `aranorm normalize --json`, an agent can call
   `aranorm explain --json` with the same input and confirm which processors
   fired — then explain the changes to the user in natural language using
   `step.name` + `step.summary`.
2. **Preset selection.** Run `explain` twice with `--preset standard` and
   `--preset deep` on a representative sample, compare
   `changed_step_count` and the step names, and pick the least aggressive
   preset that satisfies the task.
3. **JSON contract.** `to_dict()` is deterministic and JSON-safe: string
   fields only where content matters, counts where structure matters, no
   timestamps. `ExplainResult.from_dict()` restores the exact object.

```python
import json, subprocess

proc = subprocess.run(
    ["aranorm", "explain", "مَرْحَبًا  بالعالم", "--json"],
    capture_output=True, text=True, check=True,
)
payload = json.loads(proc.stdout)
report = [
    f"{s['stage']}.{s['name']}: {s['summary']}"
    for s in payload["steps"]
    if s["changed"]
]
print("\n".join(report))
```

Executed output:

```text
cleaner.normalize_whitespace: edited region: -1 chars, +0 chars (length 18 -> 17)
normalizer.normalize_diacritics: edited region: -7 chars, +3 chars (length 17 -> 13)
```

---

## 8. Relation to `steps_trace`

The pipeline already had `PipelineConfig(emit_steps_trace=True)`, which fills
`NormalizationResult.steps_trace` with `(step_name, action)` tuples — a
compact *names only* record. `explain` is the next level:

| | `steps_trace` | `explain_normalization` |
|---|---|---|
| What | `(name, action)` tuples | Full per-processor records |
| Before/after | — | exact strings for every step |
| Requires touching the pipeline config | yes (`emit_steps_trace`) | no — separate function/CLI command |
| Preset & side stages | inside the run | also explains stop-words/dialect side stages |
| Serialization | list of tuples | `to_dict()` / `to_json()` with counts |

Use `steps_trace` when you need names inside the existing run; use `explain`
when you need the whole story.

---

## 9. FAQ

**Q: Does `explain` run the pipeline twice (slower)?**
It runs each processor once, in the same order as the pipeline, building the
result incrementally. It does not invoke `pipeline.process()`; the equality
with `normalized_text` holds because the replay executes the identical
processor list (verified by tests across presets).

**Q: Why does `dialect_confidence` look like `0.6600000000000001`?**
It is the raw float the dialect identifier produces — the same value
`NormalizationResult.to_dict()` reports. Explain never re-rounds pipeline
values, so the two surfaces always agree.

**Q: Are `unchanged` steps useful?**
Yes: they prove a processor *ran* and deliberately did nothing (e.g.
`normalize_alef` on text without hamza forms). That distinguishes "processor
disabled" from "processor enabled but not applicable".

**Q: Does it change the input?**
No. `explain` is a pure replay; hooks are honored but the pipeline's metrics
are not sampled and no streaming or batch machinery is involved.

**Q: Where do the processor names come from?**
Each processor's registered `name` (the same strings that appear in
`ProcessorContext.applied_steps` and in [processors.md](processors.md)).

---

*Related: [CLI reference](cli.md) · [Processors](processors.md) ·
[Configuration](configuration.md) · [API reference](api.md) ·
[AI assistants & agents](ai-assistants.md)*
