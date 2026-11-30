# Security & Hardening Guide

AraNorm processes **untrusted text by design** — social media posts, user comments, scraped documents. This guide explains the threat model for a text-normalization library, the protections that actually exist in the code (with the tests that prove them), the exception hierarchy you should handle, and how to deploy the optional HTTP service safely.

If you found a vulnerability, skip to [reporting vulnerabilities](#reporting-vulnerabilities) — do not open a public issue.

---

## Table of contents

1. [Threat model](#threat-model)
2. [Protections in the library](#protections-in-the-library)
3. [The exception hierarchy](#the-exception-hierarchy)
4. [Server hardening](#server-hardening)
5. [Dependency policy](#dependency-policy)
6. [Secrets hygiene in CI](#secrets-hygiene-in-ci)
7. [Reporting vulnerabilities](#reporting-vulnerabilities)
8. [Deployment security checklist](#deployment-security-checklist)

---

## Threat model

A normalization library sits early in the data path, usually fed directly with end-user content: tweets, comments, chat messages, scraped documents. Attackers do not need to "exploit" such a library in the classical sense — it is enough to hand it input that makes it consume unbounded memory, burn CPU, or leak the very text it was trusted to process. AraNorm's security posture therefore concentrates on four questions: *what shape of input is accepted*, *how much work a single request may cost*, *what leaves the process in logs and telemetry*, and *what files the long-running layers are allowed to touch*.

Concretely:

| Threat | Vector | AraNorm's answer |
|---|---|---|
| Untrusted input shape | Non-string input, null bytes, absurd lengths | `validate_text()` + `ResourceLimits` reject before processing (see below) |
| ReDoS (regex denial of service) | Adversarial strings that trigger catastrophic backtracking | Only precompiled, linear-time patterns; adversarial regression tests |
| Resource exhaustion | Huge texts, huge batches, unbounded thread pools | Hard limits on text length, batch size, and workers, enforced **before** executor creation |
| Data leakage into logs/telemetry | Secret-bearing text echoed by metrics or operational descriptions | Telemetry contains counters/config only — contract-tested to never include source text |
| Path traversal / file attacks | Malicious `source_path`/`output_path` in streaming requests | `streaming_root` confinement, symlink-alias rejection, atomic checkpoint writes |
| Malicious config/spec/checkpoint files | Tampered JSON handed to `from_file()`, `PipelineSpec`, or a resume | Strict schema versions, unknown-field rejection, bounded file sizes, fingerprint verification |
| Supply chain | Compromised dependencies | Zero mandatory dependencies; optional extras pinned at minimum versions; weekly Dependabot |
| Code execution | Text that somehow becomes code | No `eval()`/`exec()`/`subprocess`/`os.system` anywhere in `src/` (verified by grep) |

## Protections in the library

### Input size limits (ResourceLimits)

Every pipeline carries a `ResourceLimits` dataclass (`src/aranorm/core/config.py`) with **finite defaults**, so untrusted input can never silently create unbounded CPU, memory, or thread pressure:

| Limit | Default | Meaning |
|---|---|---|
| `max_text_length` | `1_000_000` code points | Maximum accepted text length (`None` only for trusted, explicitly managed workloads) |
| `max_batch_size` | `10_000` items | Maximum batch size for `process_batch` / `process_iter` |
| `max_workers` | `64` | Maximum thread-pool workers |
| `reject_null_bytes` | `True` | Reject embedded `\x00` characters |

All four are validated at construction (`__post_init__` rejects zero, negatives, booleans masquerading as ints, and non-bool flags), and `ResourceLimits.from_dict()` rejects unknown keys so a typo in a config file cannot silently disable a limit. `validate_text()` in `src/aranorm/utils/validators.py` turns violations into `InvalidTextError` **before** any processor runs:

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

Batch and worker limits are enforced *before* the thread executor is created — the error messages are `batch_size cannot exceed configured maximum N` and `n_workers cannot exceed configured maximum N`, and the async API (`process_batch_async`) enforces the same boundary. `tests/test_security_hardening.py` and `tests/test_round5_security.py` pin all of this down as executable contracts.

### Bounded regex behavior (ReDoS defense)

All cleaning patterns live in `src/aranorm/utils/patterns.py` as module-level `re.compile` constants — URL, email, mention, hashtag, HTML, repeated punctuation, whitespace, and Arabizi. They are deliberately simple, linear substitutions with no nested quantifiers that could backtrack catastrophically.

The regression test `test_security_sensitive_regexes_finish_on_adversarial_inputs` drives all five cleaning patterns over an 80,000-character adversarial string (`<`×20k + `@`×20k + `#`×20k + `a`×20k) and asserts completion within a generous CI bound of 2 seconds. `scripts/security_audit.py` extends the same measurement to 1k/5k/10k/20k sizes for all six patterns and prints a JSON timing report — run it after touching any pattern:

```bash
python scripts/security_audit.py
```

### Cancellation, not termination

Long batch jobs can be stopped **cooperatively** with `CancellationToken` (`src/aranorm/core/contracts.py`). Cancellation is observed between input items and at safe batch boundaries; AraNorm never forcefully interrupts a worker thread mid-processor:

```python
from aranorm import CancellationToken

token = CancellationToken()
token.cancel()                      # from another thread, or on a signal
token.is_cancelled                  # True
token.raise_if_cancelled()          # raises ProcessingCancelledError
```

### No dynamic execution, no network, no secrets

Verified properties of the core library (asserted by `SECURITY.md` and re-checkable with `grep -rE "eval\(|exec\(|subprocess|os\.system" src/` returning nothing):

- **No `eval()`, `exec()`, or dynamic code generation.**
- **No network calls** — all processing is purely in-memory.
- **No file writes** in the core pipeline (the streaming layer writes only the files you explicitly point it at).
- **No secrets** — AraNorm never handles credentials, tokens, or sensitive data itself.
- **Bundled-data paths are not user-controllable** — stop-word and mapping files resolve relative to the installed package directory, not caller input.

### Telemetry never contains your text

Metrics snapshots and operational descriptions are built from counters and configuration only. `test_round5_security.py` processes hostile text (containing `</script>`, quotes, and a planted marker string) and asserts the marker appears in **no** telemetry serialization, and that `configuration_fingerprint()` is a stable 64-hex SHA-256 that does not change based on the text processed — fingerprints identify *configurations*, never content.

### Bounded, verified persistence (streaming & specs)

The resumable-streaming and deployment layers add their own defenses:

- **Checkpoints** carry a schema version (`CHECKPOINT_SCHEMA_VERSION = 1`) and a size ceiling (`DEFAULT_CHECKPOINT_MAX_BYTES` = 1 MiB); they are written atomically (temporary file → fsync → `os.replace`) and validated for version, paths, source SHA-256, configuration fingerprint, and output offset before a resume is accepted.
- **Source mutation detection**: a lightweight signature is verified at safe batch boundaries; a changed source raises `StreamingSourceChangedError` instead of silently corrupting output.
- **Single-writer locking**: with `lock_enabled=True` a non-blocking advisory lock guards the checkpoint; a competing owner gets `StreamingSessionConflictError`.
- **Artifact aliasing**: identical source/output/checkpoint paths — including through symlinks — are rejected before any file is opened for writing, so a bad `output_path` cannot truncate the source or destroy progress.
- **Input size ceiling**: `max_input_bytes` (default 1 GiB, configurable via `--max-input-bytes` in the CLI) bounds the streaming source.
- **Pipeline specs** (`PipelineSpec`) are versioned (`PIPELINE_SPEC_SCHEMA_VERSION = 1`), capped at `DEFAULT_MAX_SPEC_BYTES` = 1 MiB, reject unknown fields, and are verified against a canonical SHA-256 configuration fingerprint after reconstruction — a tampered spec fails validation instead of producing a mystery pipeline. Installed plugins are never silently reconstructed from spec metadata.

### Configuration file hygiene

`PipelineConfig.from_file()` accepts only `.json`, `.yaml`, and `.yml` extensions — anything else raises `ValueError` before a byte is parsed. Once parsed, `from_dict()` rejects unknown field names ("Unknown PipelineConfig field(s): …"), so a config typo cannot silently flip a security-relevant flag: either the key exists or loading fails loudly. The operational rules that follow from this:

- Keep configuration and spec files **owned and writable only by the service account** — anyone who can edit them can reconfigure resource limits or enable the streaming endpoints.
- Prefer the versioned, fingerprint-verified `PipelineSpec` over raw config files when promoting configuration between environments; its reconstruction path re-validates everything.

### Cancellation and failure policies in practice

Resource limits bound *what* enters the pipeline; the batch APIs bound *what happens when things go wrong* inside it. Combine them for a defensive processing loop:

```python
from aranorm import (
    ArabicNormalizationPipeline,
    BatchProcessingPolicy,
    CancellationToken,
    PipelineConfig,
    ResourceLimits,
)
from aranorm.exceptions import BatchProcessingError, ProcessingCancelledError

pipeline = ArabicNormalizationPipeline(
    PipelineConfig(
        preset="standard",
        resource_limits=ResourceLimits(
            max_text_length=100_000,   # per-item ceiling
            max_batch_size=1_000,      # per-call ceiling
            max_workers=8,             # thread ceiling
            reject_null_bytes=True,    # drop embedded NULs loudly
        ),
    )
)

# fail_fast (default): first error aborts the batch
# collect: process everything, then raise once with .failed_indices / .errors
# skip: tolerate failures, yield successes and fallbacks
results = pipeline.process_batch(texts, batch_size=500, n_workers=8)

try:
    for result in pipeline.process_iter(texts, batch_size=100, cancellation_token=token):
        handle(result)
except ProcessingCancelledError:
    pass  # clean cooperative stop — safe to checkpoint and exit
except BatchProcessingError as error:
    retry_only(error.failed_indices, error.errors)
```

Cancellation is checked between items and at safe batch boundaries, so a cancelled run never leaves a half-written batch behind — the natural companion to `StreamingSession` checkpoints.

### Verify the claims yourself

The guarantees above are not prose — they are pinned by tests and greppable in source:

```bash
# No dynamic code execution anywhere in the package
rg -n "eval\(|exec\(|subprocess|os\.system" src/     # → no matches

# The resource-boundary and telemetry contracts
python -m pytest tests/test_security_hardening.py tests/test_round5_security.py -v

# Adversarial regex timing report (1k/5k/10k/20k sizes × six patterns)
python scripts/security_audit.py

# ReDoS regression bound: all cleaning patterns over 80,000 hostile chars
python -m pytest tests/test_security_hardening.py -k adversarial
```

## The exception hierarchy

All errors derive from `AraNormError` (`src/aranorm/exceptions/errors.py`) and are exported from both `aranorm.exceptions` and the top-level `aranorm` package. Catch `AraNormError` for a single boundary, or the specific classes for precise handling:

| Exception | Inherits from | When it fires | How to handle |
|---|---|---|---|
| `AraNormError` | `Exception` | Never raised directly — the root of the hierarchy | Single catch-all boundary |
| `InvalidTextError` | `AraNormError`, `ValueError` | Input is not a `str`, exceeds `max_text_length`, or contains a null byte while `reject_null_bytes=True` | Reject the request (HTTP 422 in the built-in server) |
| `ConfigurationError` | `AraNormError`, `ValueError` | Invalid/inconsistent pipeline configuration (e.g. `dialect_aware` scope with no dialect codes) | Fix the config; surfaced by `PipelineConfig.validate()` |
| `NormalizationError` | `AraNormError` | A processor cannot normalize its input | Wrap per-item; use batch failure policies |
| `DialectDetectionError` | `AraNormError` | Dialect identification fails | Fall back to a default label |
| `ProcessorNotFoundError` | `AraNormError`, `LookupError` | A requested processor name is not registered | Check `registry.names()`; the message lists available processors |
| `IntegrationUnavailableError` | `AraNormError`, `RuntimeError` | An optional integration (pandas, spaCy, NLTK, HuggingFace) was requested but its library is missing | Install the matching extra or degrade gracefully |
| `ProcessingTimeoutError` | `AraNormError`, `RuntimeError` | A processing operation exceeds its time budget | Part of the public time-budget contract; retry or shed load |
| `ProcessingCancelledError` | `AraNormError`, `RuntimeError` | Cooperative cancellation stopped a batch (`CancellationToken`) | Treat as a clean stop, not a failure |
| `DataLoadError` | `AraNormError`, `IOError` | A required bundled data file cannot be loaded | Reinstall the package; check installation integrity |
| `BatchProcessingError` | `AraNormError` | One or more batch items failed; carries `failed_indices`, `errors`, and (under the `collect` policy) partial `results` | Inspect `.failed_indices` / `.errors`; retry just the failures |
| `StreamingSessionError` | `AraNormError`, `RuntimeError` | A resumable session cannot continue safely | Inspect the checkpoint; usually restart or resume |
| `CheckpointError` | `StreamingSessionError`, `ValueError` | Checkpoint metadata is missing, malformed, or incompatible | Discard the checkpoint and re-run |
| `StreamingSessionConflictError` | `StreamingSessionError` | Another process owns the session lock | Stop the other owner, or wait |
| `StreamingSourceChangedError` | `StreamingSessionError` | The source file changed mid-run | Re-verify the source; restart the session |

## Server hardening

`aranorm.server` is a small standard-library HTTP service (`ThreadingHTTPServer`). It is **opt-in**: importing AraNorm never starts a listener, and the module is designed to sit behind a production reverse proxy that owns TLS, authentication, and rate limiting.

Defaults that matter:

| Control | Default | Notes |
|---|---|---|
| Bind address | `127.0.0.1` (port `8765`) | Loopback-only out of the box; reachable only locally |
| Max request body | `DEFAULT_MAX_BODY_BYTES = 2_000_000` | Larger bodies get `413 request_too_large` |
| Content-Type | must be `application/json` | Anything else gets `415 unsupported_media_type` |
| Content-Length | required | Missing/invalid gets `411 length_required` |
| Body decoding | strict UTF-8 JSON object | Bad payloads get `400 invalid_json` / `invalid_payload` |
| `/v1/stream` | **disabled** | Opt-in only (`--streaming-enabled`), because its payload names local filesystem paths |
| Responses | `Cache-Control: no-store` | Normalized text is never cached by intermediaries |

Endpoints: `GET /health/live`, `GET /health/ready`, `GET /v1/describe`, `POST /v1/normalize`, `POST /v1/batch`, and the opt-in `POST /v1/stream`.

When you enable `/v1/stream`, **always** set `--streaming-root` (or `streaming_root=`): the server then resolves every requested path with `realpath` and confines it under that existing directory, rejecting traversal and symlink escapes with a `403 stream_path_forbidden`. Conflict and source-mutation conditions return bounded `409` responses (`stream_conflict`, `stream_source_changed`) instead of stack traces; all other domain errors collapse to `422 invalid_request`, and unexpected failures to a generic `500 internal_error` that never echoes internals.

```bash
# Safe local serving pattern
aranorm serve --host 127.0.0.1 --port 8765 \
  --max-body-bytes 2000000

# If you expose the streaming endpoint, jail it:
aranorm serve --streaming-enabled --streaming-root /srv/aranorm-streams
```

**Reverse-proxy recommendations.** Terminate TLS at the proxy; add authentication and authorization there (the built-in server has none); apply rate limiting per client; cap body sizes again at the proxy (`client_max_body_size` in nginx, for example) as defense in depth; and restrict which source/output directories the service may touch. The [Deployment guide](deployment.md) covers the full topology, and the [Server](server.md) guide documents the API contracts.

## Dependency policy

The core package installs with **zero mandatory dependencies** (`dependencies = []` in `pyproject.toml`) — the smallest possible supply-chain surface. Optional extras exist only when you opt in:

| Extra | Adds |
|---|---|
| `camel` | `camel-tools>=1.5.0` (model-based dialect ID) |
| `ml` | `transformers>=4.30.0`, `torch>=2.0.0`, `sentencepiece>=0.1.99` |
| `full` | camel-tools, pyarabic, tnkeeh, tahdheeb, transformers, torch, sentencepiece, emoji, regex, tqdm (all with minimum versions) |
| `quality` / `dev` | Test and tooling packages only — never installed in production |

As `SECURITY.md` directs for optional-dependency environments: pin dependency versions in production, review advisories for those packages independently, and run `pip audit` or `safety check` in your CI. AraNorm itself does not ship a lockfile because it has no mandatory dependencies to lock.

**Dependabot** (`.github/dependabot.yml`, config version 2) checks both the `github-actions` ecosystem and `pip` weekly, with grouped updates so PRs stay reviewable.

## Secrets hygiene in CI

The release pipeline publishes with a **project-scoped PyPI API token stored as the GitHub Actions secret `PYPI_API_TOKEN`** — encrypted at rest by GitHub, never printed in logs (secrets are masked automatically), and rotatable from the repository settings at any time:

- Every checkout in `release.yml` uses `persist-credentials: false`, so the build never sees the repository's git credentials.
- The workflow-level permission is the least-privilege `contents: read`.
- Only the `publish-to-pypi` job — inside the protected `pypi` environment, which can be configured to require manual approval — reads the secret, and it is never passed to any other job.
- Publishing runs only on tag pushes (`if: startsWith(github.ref, 'refs/tags/')`) and only after the artifacts have been built, `twine check`-ed, and smoke-tested from an isolated install.

The same discipline applies to the `Quality` workflow: read-only permissions, no secrets, no tokens. The [Developer Guide](development.md#the-release-process) walks through the full pipeline.

## Reporting vulnerabilities

From the project's [SECURITY.md](../SECURITY.md):

- **Do not open a public GitHub issue for security vulnerabilities.**
- Report privately via GitHub's **"Report a vulnerability"** button on the repository's [Security tab](https://github.com/Alqudimi/AraNorm/security), or by emailing the maintainer directly. Include a description, steps to reproduce, an impact assessment, and any suggested mitigations.
- You will receive an **acknowledgment within 48 hours** and a **full response within 7 days**.

Disclosure timeline:

| Day | Action |
|---|---|
| 0 | Report received |
| 1–2 | Acknowledgment sent to the reporter |
| 3–7 | Initial assessment and triage |
| 7–30 | Fix developed and tested |
| 30 | Fix released and CVE requested (if applicable) |
| 30+ | Public disclosure, coordinated with the reporter |

Only the latest released version receives security updates — keep deployments current.

## Deployment security checklist

Run through this before exposing any AraNorm-powered service:

- [ ] Core-only install (`pip install aranorm`) unless an extra is genuinely needed
- [ ] `ResourceLimits` reviewed for your workload (`max_text_length`, `max_batch_size`, `max_workers`, `reject_null_bytes`)
- [ ] Server bound to loopback behind a reverse proxy that owns TLS
- [ ] Authentication + authorization enforced at the proxy
- [ ] Rate limiting and request-size caps configured at the proxy
- [ ] `--max-body-bytes` set no higher than needed (default 2,000,000)
- [ ] `/v1/stream` left disabled, or confined with `--streaming-root` to a dedicated directory
- [ ] Config/spec files (`--config`, `--spec`) owned and writable only by the service account
- [ ] Streaming sources protected against mid-run mutation and concurrent writers (session lock enabled)
- [ ] `CancellationToken` wired to your shutdown path for long batches
- [ ] Optional dependencies pinned; `pip audit` (or `safety check`) running in CI
- [ ] Logs and metrics verified to carry counters/config only — never source text
- [ ] Deployment updated to the latest released version

Related guides: [Deployment](deployment.md) for the full serving topology, [Server](server.md) for the HTTP API, [Streaming](streaming.md) for checkpointed sessions, and [Troubleshooting](troubleshooting.md) for diagnosing the errors above.
