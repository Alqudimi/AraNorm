# Error Handling Guide

Every exception AraNorm can raise, every error message it can print, and every recovery pattern worth knowing — all captured from real executions against release 1.16.1, not from imagination. AI coding agents: the patterns in this guide are the *correct* ones to generate; each output shown was produced by actually running the code.

AraNorm's error design follows three rules:

1. **One root class.** Every library exception inherits from `AraNormError`, so `except AraNormError` is a complete safety net for library failures.
2. **Stdlib base mixing.** Each error also inherits a natural stdlib base (`ValueError`, `LookupError`, `RuntimeError`, `IOError`), so generic handlers in existing code keep working.
3. **No hidden failures.** Invalid input is rejected *before* processing starts; batch failures are collected with full metadata; streaming checkpoints fail loudly on any mismatch.

---

## Table of contents

1. [The hierarchy at a glance](#the-hierarchy-at-a-glance)
2. [The umbrella: catching AraNormError](#the-umbrella-catching-aranormerror)
3. [InvalidTextError — bad input shape](#invalidtexterror-bad-input-shape)
4. [ConfigurationError — spec and runtime configuration](#configurationerror-spec-and-runtime-configuration)
5. [Plain ValueError cases — validation you should expect](#plain-valueerror-cases-validation-you-should-expect)
6. [ProcessorNotFoundError and the registry](#processornotfounderror-and-the-registry)
7. [Batch errors and the three policies](#batch-errors-and-the-three-policies)
8. [Recovery patterns: on_error, retry report, skip](#recovery-patterns-on_error-retry-report-skip)
9. [Cancellation: ProcessingCancelledError](#cancellation-processingcancellederror)
10. [Streaming session errors](#streaming-session-errors)
11. [IntegrationUnavailableError — optional extras](#integrationunavailableerror-optional-extras)
12. [Model-backed errors: NormalizationError and DialectDetectionError](#model-backed-errors-normalizationerror-and-dialectdetectionerror)
13. [Reserved exceptions: DataLoadError and ProcessingTimeoutError](#reserved-exceptions-dataloaderror-and-processingtimeouterror)
14. [CLI error surfaces](#cli-error-surfaces)
15. [HTTP server error surfaces](#http-server-error-surfaces)
16. [Decision table: message → meaning → fix](#decision-table-message-meaning-fix)
17. [Anti-patterns](#anti-patterns)

---

## The hierarchy at a glance

Verified at runtime with `aranorm 1.16.1` (module `aranorm.exceptions.errors`):

```text
AraNormError (Exception)
├── NormalizationError                  # a processor or model operation failed
├── DialectDetectionError               # model-based dialect identification failed
├── InvalidTextError (ValueError)       # bad input: type, null bytes, length
├── ProcessorNotFoundError (LookupError)
├── IntegrationUnavailableError (RuntimeError)   # optional extra missing
├── ConfigurationError (ValueError)     # PipelineSpec / runtime config invalid
├── ProcessingTimeoutError (RuntimeError)          # reserved, see §13
├── ProcessingCancelledError (RuntimeError)        # cooperative cancellation
├── DataLoadError (IOError)                        # reserved, see §13
├── BatchProcessingError                # carries failed_indices, errors, results
└── StreamingSessionError (RuntimeError)
    ├── CheckpointError (ValueError)    # checkpoint missing/malformed/mismatched
    ├── StreamingSessionConflictError   # lock held by another process
    └── StreamingSourceChangedError     # source mutated mid-run
```

Class definition example, verified from source (`exceptions/errors.py`):

```python
class ProcessingTimeoutError(AraNormError, RuntimeError):
    """Raised when a processing operation exceeds its time budget."""
```

The double inheritance is deliberate: `except ValueError` in legacy code still catches `InvalidTextError`, and `except OSError` still catches `DataLoadError`. Also note: `PluginDiscoveryFailure` is a *report object* returned by plugin discovery, **not** an exception — never try to catch it.

---

## The umbrella: catching AraNormError

One `except` clause covers every failure the library raises itself. Verified:

```python
import aranorm

pipeline = aranorm.ArabicNormalizationPipeline.from_preset("standard")

try:
    pipeline.process(123)
except aranorm.AraNormError as error:
    print(type(error).__name__, "-", error)
```

Output (real):

```text
InvalidTextError - text must be str, got int
```

Use the umbrella at service boundaries (web handlers, queue consumers); use the specific classes below inside your logic, where a targeted response is possible.

---

## InvalidTextError: bad input shape

Raised by `validate_text()` (`src/aranorm/utils/validators.py`) **before any processor runs**. All messages below are real:

| Trigger | Message |
|---|---|
| `pipeline.process(123)` | `text must be str, got int` |
| `pipeline.process(None)` | `text must be str, got NoneType` |
| `pipeline.process("hi\x00")` | `text contains a null byte` |
| text longer than `max_text_length` | `text length 33 exceeds maximum allowed length 32` |

The length case, verified with a constrained pipeline:

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig, ResourceLimits
from aranorm.exceptions import InvalidTextError

pipeline = ArabicNormalizationPipeline(
    PipelineConfig(resource_limits=ResourceLimits(max_text_length=32))
)

try:
    pipeline.process("أ" * 33)
except InvalidTextError as error:
    print(error)   # text length 33 exceeds maximum allowed length 32
```

Because `InvalidTextError` also inherits `ValueError`, `except (ValueError, TypeError)` in existing pipelines keeps working unchanged. Defaults for the limits live on `ResourceLimits`: `max_text_length=1_000_000`, `max_batch_size=10_000`, `max_workers=64`, `reject_null_bytes=True`.

---

## ConfigurationError: spec and runtime configuration

`ConfigurationError` guards the *serializable* configuration surface: `PipelineSpec` round-trips, runtime reloads, and retry-policy misuse. Every message below was triggered for real:

| Trigger | Message |
|---|---|
| `PipelineSpec.from_json("{ broken")` | `Invalid PipelineSpec JSON: Expecting property name enclosed in double quotes` |
| unknown field in spec JSON | `Unknown PipelineSpec field(s): unknown_x` |
| `"schema_version": 999` | `Unsupported PipelineSpec schema version: 999` |
| fingerprint not 64 hex chars | `config_fingerprint must be a 64-character SHA-256 hex string` |
| `config` edited after fingerprinting | `config_fingerprint does not match config` |
| spec text larger than the byte limit | `PipelineSpec exceeds the 1048576-byte limit` |
| non-JSON value inside a spec | `PipelineSpec contains a non-JSON value` |
| non-JSON value in a spec field | `metadata must be JSON-compatible` |
| `process_batch_retry(policy=fail_fast)` | `process_batch_retry requires BatchProcessingPolicy(mode='collect' or 'skip'); fail_fast aborts the batch before all failures are known.` |
| missing spec fields | `Missing PipelineSpec field(s): config, pipeline_class, schema_version` |
| extra spec fields | `Unknown PipelineSpec field(s): unknown_x` |

Verified round-trip tampering detection — AraNorm refuses specs whose config was edited after fingerprinting:

```python
import json
import aranorm
from aranorm import PipelineSpec

spec = aranorm.ArabicNormalizationPipeline.from_preset("standard").to_spec()
data = json.loads(spec.to_json())
data["config"]["remove_diacritics"] = "yes-not-bool"   # tamper

try:
    PipelineSpec.from_json(json.dumps(data))
except aranorm.ConfigurationError as error:
    print(error)
```

Output (real):

```text
config_fingerprint does not match config
```

The same class also validates `stop_words_config` invariants at pipeline construction — both messages verified live:

- `scope='dialect_aware'` without dialects → `stop_words_config.scope='dialect_aware' requires at least one dialect code in stop_words_config.dialects.`
- `scope='custom'` without words → `stop_words_config.scope='custom' requires stop_words_config.custom_stop_words to be non-empty.`

(See [configuration.md](configuration.md) for the full rules.)

One important nuance for agents: **runtime reload does not raise.** `PipelineRuntime.reload_from_spec_file(path)` returns a `ReloadResult` instead of throwing, so a bad spec file never crashes the server:

```python
from aranorm.core.runtime import PipelineRuntime

runtime = PipelineRuntime()
result = runtime.reload_from_spec_file("/nonexistent.json")
print(result.success)        # False
print(result.error_type)     # ConfigurationError
print(result.error_message)  # Cannot inspect PipelineSpec file: [Errno 2] No such file or directory: '/nonexistent.json'
print(result.generation)     # 0 - unchanged; the runtime keeps serving the old config
```

All four values above are real. Check `result.success` before trusting a reload; the pattern for a *constructor* call (`PipelineSpec.from_json`) is the opposite — it raises `ConfigurationError` directly, as the table above shows. The byte limit applies to `from_json(text, max_bytes=1_048_576)` and to files inspected by `reload_from_spec_file` (1 MiB default); the HTTP server's separate 2 MB body limit is `DEFAULT_MAX_BODY_BYTES` (see §15).

---

## Plain ValueError cases: validation you should expect

An honest note, because AI tools frequently get this wrong: several *construction-time* validations raise **plain `ValueError`**, not `ConfigurationError`. These are enum lookups and dataclass constructor checks that happen before AraNorm's own error wrapping. All verified:

| Trigger | Raised | Message |
|---|---|---|
| `PipelineConfig.from_preset("nope")` | `ValueError` | `'nope' is not a valid Preset` |
| `PipelineConfig.from_preset("standard", dialect_target="klingon")` | `ValueError` | `'klingon' is not a valid DialectTarget` |
| `StopWordsConfig(mode="bogus")` | `ValueError` | `Invalid mode 'bogus'. Choose from ['count', 'extract', 'highlight', 'remove'].` |
| `PipelineBuilder().add_cleaner(bogus_option=True).build()` | `ValueError` | `Unknown cleaner option: bogus_option` |
| `process_batch(batch_size=0)` | `ValueError` | `batch_size must be positive` |
| `process_batch(n_workers=99)` | `ValueError` | `n_workers cannot exceed configured maximum 64` |
| `ResourceLimits(max_text_length=0)` | `ValueError` | `max_text_length must be a positive integer or None` |
| `ResourceLimits(max_batch_size=-1)` | `ValueError` | `max_batch_size must be a positive integer` |
| `ResourceLimits(max_workers=True)` | `ValueError` | `max_workers must be a positive integer` |
| `ResourceLimits.from_dict({"bogus_key": 1})` | `ValueError` | `Unknown ResourceLimits field(s): bogus_key` |
| `StreamingSession(source_path=out_path, ...)` same paths | `ValueError` | `source, output, and checkpoint paths must be distinct` |
| assigning to a frozen limit | `FrozenInstanceError` | `cannot assign to field 'max_text_length'` |

Practical consequence: for *user-supplied* presets, dialect targets, or stop-word modes, validate the string yourself or catch `ValueError` — not `AraNormError`:

```python
import aranorm

def build_config(preset_name: str) -> aranorm.PipelineConfig:
    try:
        return aranorm.PipelineConfig.from_preset(preset_name)
    except ValueError as error:          # note: ValueError, not AraNormError
        print("bad preset:", error)
        return aranorm.PipelineConfig.from_preset("standard")
```

Valid values, verified from the runtime: presets are `light`, `standard`, `deep`, `social_media`; dialect targets are the members of `aranorm.DialectTarget`; stop-word modes are `count`, `extract`, `highlight`, `remove`; stop-word scopes are `universal`, `msa_only`, `dialect_aware`, `custom`.

---

## ProcessorNotFoundError and the registry

Raised by `ProcessorRegistry.get()` and `unregister()` when a name is missing, including the list of what *is* available:

```python
from aranorm import ProcessorRegistry, ProcessorNotFoundError

registry = ProcessorRegistry()
try:
    registry.get("does_not_exist")
except ProcessorNotFoundError as error:
    print(error)
```

Output (real):

```text
processor 'does_not_exist' is not registered. Available: <none>
```

After registering a processor named `boom`, the same lookup failure reports `Available: boom`. The registry stores **classes**, not instances — `register(name, processor_class)` and `get(name)` followed by calling the class to instantiate. For a full walkthrough see [development.md](development.md).

`NormalizationError` is the sibling that surfaces *runtime* processor failures. In the current release its internal raise sites are the model-backed stages ([models.md](models.md)): a HuggingFace model failing to load or to generate wraps the original exception with `raise ... from error`, so the `__cause__` chain preserves the root cause for logging.

---

## Batch errors and the three policies

This is the single most misunderstood area of the library. `BatchProcessingPolicy` has **three modes** and the default is `fail_fast`:

| Mode | On a failed item | What you get |
|---|---|---|
| `fail_fast` (**default**) | the original exception propagates immediately; no `BatchProcessingError` wrapper | the raw exception, e.g. `InvalidTextError` |
| `collect` | failure recorded; processing continues | at the end: `BatchProcessingError` with full metadata |
| `skip` | failure recorded; processing continues | results list **without** the failed items; no exception |

Verified with a batch containing a bad item (`123`):

```python
import aranorm

pipeline = aranorm.ArabicNormalizationPipeline.from_preset("standard")
texts = ["الســلام عليكم", 123, "كيف حالك"]

# 1. Default (fail_fast): raw exception escapes
try:
    pipeline.process_batch(texts)
except aranorm.InvalidTextError as error:
    print(error)                              # text must be str, got int

# 2. collect: BatchProcessingError with metadata
try:
    pipeline.process_batch(texts, policy=aranorm.BatchProcessingPolicy(mode="collect"))
except aranorm.BatchProcessingError as error:
    print(error)                              # 1 item(s) failed during batch processing
    print(error.failed_indices)               # [1]
    print(error.errors)                       # {1: InvalidTextError('text must be str, got int')}
    print([r.normalized_text for r in error.results])   # ['السلام عليكم', 'كيف حالك']

# 3. skip: failed items silently dropped
results = pipeline.process_batch(texts, policy=aranorm.BatchProcessingPolicy(mode="skip"))
print(len(results))                           # 2
```

The `collect` output is real; the exception carries three fields:

| Attribute | Type | Meaning |
|---|---|---|
| `failed_indices` | `list[int]` | zero-based indices of failed inputs, sorted |
| `errors` | `dict[int, Exception]` | the original exception per failed index |
| `results` | `list[NormalizationResult]` | results of the items that succeeded |

`BatchProcessingError` is *not* raised by `process_batch_retry` — that method never raises for item failures; it returns a `BatchRetryReport` instead (next section). It is also not raised by `process_iter`'s `skip` mode. And note that `process_batch_retry` refuses `fail_fast` outright with a `ConfigurationError` (see §4).

---

## Recovery patterns: on_error, retry report, skip

Three verified recovery patterns. **Pattern 1 — `on_error` fallback:** the callback receives `(index, text, exception)`; return a *string* to retry that item with the fallback text, or `None` to skip it:

```python
import aranorm

pipeline = aranorm.ArabicNormalizationPipeline.from_preset("standard")

def coerce(index, text, exc):
    print(f"item {index} failed: {type(exc).__name__}: {exc}")
    return str(text) if text is not None else "بديل"

results = pipeline.process_batch(
    ["الســلامُ عليكم", None, "كيف حالك"], on_error=coerce
)
print([r.normalized_text for r in results])
```

Output (real):

```text
item 1 failed: InvalidTextError: text must be str, got NoneType
['السلام عليكم', 'بديل', 'كيف حالك']
```

**Pattern 2 — bounded retries with a report.** `process_batch_retry` re-processes failed items up to `max_retries` times (0–10) and returns a report instead of raising:

```python
report = pipeline.process_batch_retry(
    ["الســلامُ عليكم", 42, "كيف حالك"], max_retries=3
)
print([r.normalized_text for r in report.results])   # ['السلام عليكم', 'كيف حالك']
print(report.failed_indices)                          # [1]
print(report.retry_report)
```

Output (real):

```python
{'total_inputs': 3, 'max_retries': 3, 'retry_attempts': 3, 'recovered_count': 0}
```

`retry_attempts` counts every retry actually made; `recovered_count` counts items that eventually succeeded. Persist `failed_indices` + `retry_report` to your job store — the pair is the audit trail for "what could not be processed and why".

**Pattern 3 — skip and reconcile.** For data-cleaning pipelines where losing 0.1% of rows is fine:

```python
results = pipeline.process_batch(texts, policy=aranorm.BatchProcessingPolicy(mode="skip"))
assert len(results) <= len(texts)   # failed items are omitted, order preserved
```

---

## Cancellation: ProcessingCancelledError

Cooperative cancellation via `CancellationToken` — checked at batch boundaries, never mid-processor. Verified:

```python
import aranorm

pipeline = aranorm.ArabicNormalizationPipeline.from_preset("standard")
token = aranorm.CancellationToken()
token.cancel()
print(token.is_cancelled)         # True

try:
    pipeline.process_batch(["مرحبا", "سلام"], cancellation_token=token)
except aranorm.ProcessingCancelledError as error:
    print(error)                  # Processing was cancelled cooperatively
```

`token.raise_if_cancelled()` is a no-op until `cancel()` is called, then raises the same `ProcessingCancelledError("Processing was cancelled cooperatively")`. Wire a shutdown handler (SIGTERM, task cancellation) to `token.cancel()` and in-flight batches stop at the next safe boundary; results already yielded are kept.

---

## Streaming session errors

The resumable streaming layer ([streaming.md](streaming.md)) fails *loudly* rather than resuming against the wrong state. All four messages are real, triggered by experiment:

| Situation | Exception | Message |
|---|---|---|
| another process holds the lock | `StreamingSessionConflictError` | `another process owns this streaming session` |
| checkpoint JSON corrupted | `CheckpointError` | `cannot load checkpoint: Expecting property name enclosed in double quotes: line 1 column 3 (char 2)` |
| source file edited between runs | `CheckpointError` | `source fingerprint does not match checkpoint` |
| pipeline config changed between runs | `CheckpointError` | `pipeline fingerprint does not match checkpoint` |
| source mutated **during** the run | `StreamingSourceChangedError` | `source file changed during streaming` |
| source == output == checkpoint path | `ValueError` | `source, output, and checkpoint paths must be distinct` |

Recovery recipe per case:

- **`StreamingSessionConflictError`** — another owner is alive. Either wait for it to finish (the lock releases on close) or delete a stale `.lock` file after confirming the owner process is dead. Do *not* disable `lock_enabled` to "fix" this.
- **`CheckpointError` (fingerprint mismatches)** — the checkpoint is valid but describes a *different* job. Start fresh: delete the checkpoint and output files, then run without `resume`. Never hand-edit checkpoint JSON.
- **`CheckpointError` (corrupt JSON)** — the checkpoint file was truncated or manually edited. Same remedy: delete and re-run; completed output rows are already in the output JSONL.
- **`StreamingSourceChangedError`** — the run aborted; the last atomic checkpoint is the recovery point. Fix or restore the source, then `run(resume=True)`.

Verified conflict trigger (the lock is a real advisory `flock` beside the checkpoint):

```python
import fcntl
import aranorm

lock_file = open(checkpoint_path + ".lock", "w")
fcntl.flock(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)   # simulate another owner

session = aranorm.StreamingSession(
    pipeline=pipeline, source_path=src, output_path=out,
    checkpoint_path=cp, lock_enabled=True,
)
session.run()
# aranorm.exceptions.errors.StreamingSessionConflictError:
#   another process owns this streaming session
```

---

## IntegrationUnavailableError: optional extras

Raised the moment an optional backend is requested but its package is missing. Every message includes the exact `pip install` command. All six were verified live: the first two because transformers/CAMeL are genuinely absent here, and the pandas/nltk/spacy/datasets ones by executing the guard paths directly (blocking the import for the packages that happen to be installed in this environment):

| Call | Message |
|---|---|
| `aranorm.models.DialectIDModel().predict(...)` | `CAMeL Tools is not installed; use 'pip install aranorm[camel]'` |
| `aranorm.models.MSAModel("ac").predict(...)` | `Transformers is not installed; use 'pip install aranorm[ml]'` |
| pandas integration without pandas | `pandas is not installed. Run: pip install pandas` |
| NLTK stop-word integration without nltk | `NLTK is not installed. Run: pip install nltk` |
| spaCy integration without spacy | `spaCy is not installed. Run: pip install spacy` |
| HF datasets export without datasets | `HuggingFace `datasets` is not installed. Run: pip install datasets` |

```python
import aranorm
from aranorm import models

try:
    models.DialectIDModel().predict("شلونك")
except aranorm.IntegrationUnavailableError as error:
    print(error)   # CAMeL Tools is not installed; use 'pip install aranorm[camel]'
```

It also inherits `RuntimeError`, and it is raised **only on explicit use** — importing `aranorm` never requires any extra. Note the trigger points: `HuggingFaceNormalizer()` and `PandasNormalizer()` raise at construction, `DialectIDModel().predict()` / `MSAModel().predict()` raise on first call, and the NLTK/spaCy adapters raise on their merge/enrich methods. If the package is installed but its *data* is missing, you get the package's own error instead (e.g. NLTK raises `LookupError: Resource stopwords not found` until you run `nltk.download('stopwords')`). Feature-detect with a small helper:

```python
def has_extra(name: str) -> bool:
    try:
        importlib.import_module(name)
        return True
    except ModuleNotFoundError:
        return False
```

---

## Model-backed errors: NormalizationError and DialectDetectionError

Two exceptions are raised exclusively inside model-backed paths (HuggingFace / CAMeL Tools). Their raise sites are verified in source; triggering them live requires the corresponding extra installed plus a real model download, so the messages below are quoted from the code paths (`stages/dialect_norm.py`, `models/_transformers_model.py`, `stages/dialect_id.py`, `models/dialect_id_model.py`):

| Situation | Exception | Message pattern |
|---|---|---|
| transformers model fails to load | `NormalizationError` | `failed to load model '<model_name>'` |
| transformers model fails at generate time | `NormalizationError` | `failed to generate output with model '<model_name>'` |
| model-backed dialect normalization fails | `NormalizationError` | `model normalization failed for '<model_name>'` |
| CAMeL dialect prediction fails | `DialectDetectionError` | `CAMeL Tools could not identify the dialect` |
| CAMeL prediction raises inside `DialectIDModel` | `DialectDetectionError` | `CAMeL Tools dialect prediction failed` |

Both wrap the original exception via `raise ... from error` — always log `traceback.print_exc()` or `error.__cause__` to see the underlying model/PyTorch error. Rule of thumb: if the message names a model, it is `NormalizationError` or `DialectDetectionError`; if it names a *missing package*, it is `IntegrationUnavailableError`.

---

## Reserved exceptions: DataLoadError and ProcessingTimeoutError

Two exported exceptions currently have **no internal raise site** in release 1.16.1 — verified by searching the entire `src/` tree:

- `DataLoadError(AraNormError, IOError)` — defined for data-file loading failures. In the current release, missing bundled data files surface as ordinary `FileNotFoundError`/`OSError` (which `except OSError` also catches, since `DataLoadError` shares that base by design).
- `ProcessingTimeoutError(AraNormError, RuntimeError)` — defined for time-budget enforcement. Current code raises plain `RuntimeError`-family errors from the HTTP layer instead; the class remains part of the stable catchable surface for wrapper code that wants to enforce deadlines:

```python
from aranorm.exceptions import ProcessingTimeoutError

class Deadline:
    """Wrap any call and translate wall-clock overruns into AraNorm's API."""
    def __init__(self, seconds: float) -> None:
        self._budget = seconds
    def guard(self, fn, *args, **kwargs):
        import signal
        def _timeout(signum, frame):
            raise ProcessingTimeoutError(f"processing exceeded {self._budget}s")
        old = signal.signal(signal.SIGALRM, _timeout)
        signal.alarm(int(self._budget))
        try:
            return fn(*args, **kwargs)
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, old)
```

Documented here so AI-generated code that catches them is still *correct* — they are importable, inherit the right bases, and may gain raise sites in future releases without being breaking changes.

---

## CLI error surfaces

The 46 CLI subcommands report failures on **stderr** with three exit codes. All verified:

| Exit code | Meaning | Real examples |
|---|---|---|
| `0` | success | `aranorm normalize "الســلامُ عليكم"` → stdout `السلام عليكم` |
| `1` | runtime failure | `Error: file not found: /nonexistent.txt` |
| `2` | usage / argument error | `aranorm: error: argument command: invalid choice: 'bogus-command' (choose from normalize, stopwords, ...)` |

More real messages, verbatim:

```text
Error: file not found: /nonexistent.jsonl                     # batch --file missing, exit 1
Error: streaming session failed: source file does not exist: /nonexistent.txt   # exit 1
Error: invalid PipelineSpec: Invalid PipelineSpec JSON: Expecting value          # spec validate, exit 1
Error: invalid PipelineSpec: Cannot inspect PipelineSpec file: [Errno 2] No such file or directory: '/nonexistent.json'   # exit 1
```

Usage errors print argparse's full usage block first, then the specific complaint (`invalid choice: 'bogus'`, `the following arguments are required: --file/-f`, `unrecognized arguments: --analyzer`). Remember that `version` is a **subcommand** (`aranorm version` prints `aranorm 1.16.1`), not a `--version` flag. In scripts, branch on exit codes — stderr text is for humans and may change between minor releases:

```bash
if ! aranorm batch --file "$INPUT" --output "$OUT"; then
  code=$?
  if [ "$code" -eq 2 ]; then echo "usage error - check flags"; else echo "runtime failure"; fi
  exit "$code"
fi
```

---

## HTTP server error surfaces

`aranorm serve` (and `create_server()`) returns every failure as a uniform JSON envelope — verified against a live server:

```json
{"schema_version": 1, "error": {"code": "<machine-readable>", "message": "<human-readable>"}}
```

| HTTP status | `code` | Trigger (verified) |
|---|---|---|
| `400` | `invalid_json` | body is not valid UTF-8 JSON |
| `400` | `missing_text` | `{"nope": 1}` — no `text` field |
| `400` | `invalid_texts` | `/v1/batch` with a non-string item in `texts` |
| `413` | `request_too_large` | body over the 2 MB default (`max_body_bytes`) |
| `415` | `unsupported_media_type` | `Content-Type` is not `application/json` |
| `422` | `invalid_text` | `{"text": 123}` / `{"text": "hi\u0000"}` (message = the `InvalidTextError` text) |
| `404` | `not_found` | unknown route |
| `200` | — | `/health/live` → `{"status":"live"}` |
| `200` | — | `/health/ready` → `{"status":"ready","ready":true,"generation":0,"config_fingerprint":"...","last_reload_error":null}` |

Verified 422 response for a null byte:

```json
{"schema_version": 1, "error": {"code": "invalid_text", "message": "text contains a null byte"}}
```

Client rule: treat `4xx` codes as *your* bug (payload shape) and `5xx` as *server-side* processing failure; the `code` field is stable API, the `message` field is not. Load-balancer health checks should use `/health/ready` — it flips to `503` (with the same envelope) when the runtime is mid-reload.

---

## Decision table: message, meaning, fix

| You saw | It means | Do this |
|---|---|---|
| `text must be str, got X` | a non-string reached `process()` | cast/validate before the pipeline; for batches use `on_error` or `skip` |
| `text contains a null byte` | `\x00` inside the payload | strip at ingestion: `text.replace("\x00", "")` |
| `text length N exceeds maximum allowed length M` | over `ResourceLimits.max_text_length` | split the text (see `utils.chunk_text`) or raise the limit consciously |
| `'x' is not a valid Preset/DialectTarget` | typo in a construction string | use the verified lists in §5 |
| `Invalid mode 'x'. Choose from [...]` | stop-word mode typo | same — the message lists the valid values |
| `processor 'x' is not registered. Available: ...` | typo or plugin not loaded | check the Available list; verify plugin entry points |
| `N item(s) failed during batch processing` | you used `collect` policy | inspect `failed_indices` / `errors`; re-run failed items with `process_batch_retry` |
| `Processing was cancelled cooperatively` | your token was cancelled | expected shutdown path — persist checkpoint state |
| `another process owns this streaming session` | concurrent session on same paths | wait for the owner, or clean a stale `.lock` |
| `source fingerprint does not match checkpoint` | source edited between runs | delete checkpoint + output, re-run fresh |
| `pipeline fingerprint does not match checkpoint` | config changed between runs | same, or pin the config |
| `source file changed during streaming` | mid-run mutation | restore source, `run(resume=True)` from last checkpoint |
| `... is not installed; use 'pip install aranorm[...]'` | optional extra missing | install the quoted extra |
| `failed to load model 'x'` / `failed to generate output` | model backend failure | log `__cause__`; check disk/network/model name |
| `Invalid PipelineSpec JSON` / `Unknown PipelineSpec field(s)` | spec file corrupted or hand-edited | re-export with `pipeline.to_spec()` |
| `config_fingerprint does not match config` | config edited after fingerprinting | regenerate the spec; never edit fingerprints |
| CLI exit 2 | usage error | read the argparse block; fix flags |
| HTTP 4xx envelope | payload shape bug | fix the request; `code` field is your key |
| HTTP 5xx envelope | server-side failure | retry with backoff; check server logs |

---

## Anti-patterns

Patterns AI assistants should **never** generate:

1. **`except: pass` around `process()`** — swallowing `AraNormError` hides data-loss in batches. At minimum log `type(error).__name__` and the message.
2. **Catching `ValueError` when you mean `InvalidTextError`** — over-broad catches also swallow the *plain* ValueErrors from §5 that indicate config bugs. Catch the specific class where a targeted response exists.
3. **Assuming the default batch policy collects failures** — the default is `fail_fast`; one bad item aborts the whole batch. Pass an explicit `BatchProcessingPolicy` in production code.
4. **Wrapping every call in a bare `try` inside the `on_error` callback** — an exception inside `on_error` itself propagates and kills the batch. Keep the callback trivial.
5. **Hand-editing checkpoint or spec JSON** — fingerprint verification will reject it (`CheckpointError`/`ConfigurationError`); regenerate programmatically instead.
6. **Retrying `IntegrationUnavailableError`** — installing packages at runtime is a deployment action, not a retry. Fail the pod/container and fix the image.
7. **Parsing CLI stderr for control flow** — messages are human-facing; use exit codes (0/1/2).
8. **Treating `PluginDiscoveryFailure` as an exception** — it is a report object; discovery problems never raise.
9. **Assuming `DataLoadError`/`ProcessingTimeoutError` are dead code** — they are exported, catchable, and reserved; catching them keeps wrapper code forward-compatible (see §13).

---

## Where to go next

- [Security & hardening](security.md) — the threat model behind these errors, including log-leak guarantees
- [Streaming](streaming.md) — resumable sessions, checkpoints, and fingerprinting in depth
- [Configuration](configuration.md) — every field, preset, and validation rule
- [Server](server.md) — the HTTP API these error envelopes belong to
- [docs/ar/error-handling.md](ar/error-handling.md) — هذا الدليل بالعربية
