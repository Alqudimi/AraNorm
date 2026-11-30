# HTTP Server & REST API — الخادم وواجهة REST

AraNorm ships an **opt-in HTTP service** built entirely on the Python standard library — no Flask, no FastAPI, no uvicorn. One `aranorm serve` command turns any pipeline configuration into a JSON REST API with health probes, batch throughput, an opt-in streaming endpoint, and atomic hot reload. Importing `aranorm` never starts a listener; the server exists only when you ask for it.

This guide is the complete REST reference: every flag, every endpoint, every request/response schema, and every error shape — all extracted from `src/aranorm/server.py` and verified against the server contract tests. For reverse proxies, containers, scaling, and monitoring, continue to the [Deployment guide](deployment.md).

---

## Table of contents

1. [Starting the server](#starting-the-server)
2. [Endpoint overview](#endpoint-overview)
3. [Endpoint reference](#endpoint-reference)
4. [The streaming endpoint](#the-streaming-endpoint)
5. [Concurrency and threading model](#concurrency-and-threading-model)
6. [Configuration hot reload](#configuration-hot-reload)
7. [Security notes](#security-notes)
8. [A complete Python client (stdlib only)](#a-complete-python-client-stdlib-only)
9. [Scenario walkthroughs](#scenario-walkthroughs)
10. [Troubleshooting](#troubleshooting)

---

## Starting the server

The fastest start — defaults are `127.0.0.1:8765` with the `standard` preset:

```console
$ aranorm serve
AraNorm server listening on http://127.0.0.1:8765
```

The banner goes to **stderr**; the process serves until interrupted (`Ctrl-C`), then stops its reload watcher and closes the socket cleanly. The full flag set (from the `serve` subcommand in `src/aranorm/cli.py`):

| Flag | Default | Description |
|------|---------|-------------|
| `--host H` | `127.0.0.1` | Bind address. Loopback by default — see [Security notes](#security-notes). |
| `--port P` | `8765` | Bind port. |
| `--config PATH` | — | JSON/YAML `PipelineConfig` file for the initial pipeline ([Configuration](configuration.md)). |
| `--spec PATH` | — | Validated `PipelineSpec` JSON file. Mutually exclusive with `--config`. |
| `--preset {light,standard,deep,social_media}` | `standard` | Preset used when `--config`/`--spec` are omitted. |
| `--max-body-bytes N` | `2000000` | Request body ceiling (`DEFAULT_MAX_BODY_BYTES`); larger bodies get `413`. |
| `--reload-interval SECONDS` | `0.0` (off) | Poll the `--config`/`--spec` file and hot-reload on change ([below](#configuration-hot-reload)). |
| `--streaming-enabled` | off | Enable `POST /v1/stream` (opt-in). |
| `--streaming-root PATH` | — | Confine `/v1/stream` paths to this existing directory (requires `--streaming-enabled`). |

Examples:

```bash
# Deep-cleaning preset on port 9000
aranorm serve --preset deep --port 9000

# Initial config from a file, hot-reload every 2 seconds
aranorm serve --config pipeline.json --reload-interval 2.0

# Opt-in file-to-file streaming, confined to /data
aranorm serve --streaming-enabled --streaming-root /data

# Configuration errors are reported on stderr with exit code 1
$ aranorm serve --config missing.json
Error: could not load configuration: [Errno 2] No such file or directory: 'missing.json'
```

`--streaming-root` without `--streaming-enabled` is rejected at startup (`Error: could not start server: --streaming-root requires --streaming-enabled`), as is passing both `--config` and `--spec`.

> **Note (fixed in v1.16.1):** pipelines that enable stop words (including the `social_media` preset) serialize correctly over HTTP. In v1.15.0 they answered `422` (`Object of type StopWordsResult is not JSON serializable`); upgrading to ≥ 1.16.1 fixes `/v1/normalize`, `/v1/batch`, `/v1/stream`, and `result.to_json()`. See [Scenario 7](#7-stop-words-through-the-server).

### Starting it programmatically

The Python API mirrors the CLI. `create_server()` builds without starting (useful for embedding and tests); `serve()` blocks until interrupted:

```python
from aranorm import PipelineConfig, PipelineRuntime
from aranorm.server import create_server, serve

runtime = PipelineRuntime(PipelineConfig(preset="deep"))

server = create_server(runtime, "127.0.0.1", 8765)   # created, not started
server.serve_forever()                                # your responsibility to shutdown()

# …or the one-shot form with hot reload:
# serve(runtime, "127.0.0.1", 8765,
#       config_path="pipeline.json", reload_interval=2.0)
```

Both accept `max_body_bytes` (must be a positive `int` — `0`, negatives, and booleans raise `ValueError`), `streaming_enabled` (bool), and `streaming_root` (an **existing** directory; a nonexistent path raises `ValueError`).

---

## Endpoint overview

| Method | Path | Purpose | Availability |
|--------|------|---------|--------------|
| `GET` | `/health/live` | Liveness — is the process up? | always |
| `GET` | `/health/ready` | Readiness — runtime health snapshot | always |
| `GET` | `/v1/describe` | Machine-readable pipeline metadata | always |
| `POST` | `/v1/normalize` | Normalize one text | always |
| `POST` | `/v1/batch` | Normalize many texts | always |
| `POST` | `/v1/stream` | Run a locked file-to-file streaming session | opt-in (`--streaming-enabled`) |

Rules that apply to every request:

- **All POST endpoints require `Content-Type: application/json`** (anything else → `415 unsupported_media_type`) **and a valid `Content-Length` header** (missing or non-numeric → `411 length_required`). Chunked transfer encoding is not supported.
- **Bodies above `--max-body-bytes` are rejected with `413`** *before* being read. **Every response is UTF-8 JSON** with `Content-Type: application/json; charset=utf-8`, an explicit `Content-Length`, and `Cache-Control: no-store`.
- **Unknown paths — or the wrong method on a known path — return `404`**, e.g. `GET /v1/normalize` or `POST /health/live`.
- The server speaks **HTTP/1.0** (`Server: AraNormHTTP/1.0`) — one request per connection; there is no keep-alive. Stdlib clients handle this transparently.
- Every success body starts with `"schema_version": 1`; every failure body is the error envelope `{"schema_version": 1, "error": {"code": "...", "message": "..."}}`.

---

## Endpoint reference

### `GET /health/live` — liveness

Constant response, no pipeline involvement — wire to container/Kubernetes *liveness* probes.

```console
$ curl -s http://127.0.0.1:8765/health/live
{"schema_version":1,"status":"live"}
```

| Field | Type | Value |
|---|---|---|
| `schema_version` | int | `1` |
| `status` | string | `"live"` |

### `GET /health/ready` — readiness

Reports the `PipelineRuntime` health snapshot: `status` is `"ready"` or `"degraded"` (`degraded` = the last reload attempt failed, but the previous good pipeline is still serving), `generation` counts configurations published so far, `config_fingerprint` identifies the active pipeline, and `last_reload_error` carries `{"error_type", "message"}` after a failed reload (otherwise `null`).

```console
$ curl -s http://127.0.0.1:8765/health/ready
{"schema_version":1,"status":"ready","ready":true,"generation":0,
 "config_fingerprint":"e5144fa23504f33e7cc430627ba0ac536ba70e8690787250a19763d51628b3ed",
 "last_reload_error":null}
```

| Field | Type | Notes |
|---|---|---|
| `schema_version` | int | `1` |
| `status` | string | `"ready"` or `"degraded"` |
| `ready` | bool | whether a usable pipeline snapshot is available |
| `generation` | int | increments on every successful reload |
| `config_fingerprint` | string | SHA-256-style fingerprint of the active config |
| `last_reload_error` | object \| null | `{"error_type": ..., "message": ...}` or `null` |

Status code: `200` when `ready` is true, `503` otherwise.

### `GET /v1/describe` — pipeline metadata

The operational description of the active pipeline plus runtime generation — handy for pinning which configuration a service instance is running.

```console
$ curl -s http://127.0.0.1:8765/v1/describe | python -m json.tool
```

```json
{
  "schema_version": 1,
  "pipeline_class": "ArabicNormalizationPipeline",
  "config_fingerprint": "e5144fa23504f33e7cc430627ba0ac536ba70e8690787250a19763d51628b3ed",
  "config": {
    "preset": "standard", "dialect_target": "none",
    "cleaning": {"clean_urls": true, "clean_emails": true, "clean_html": true, "...": "..."},
    "normalization": {"remove_diacritics": true, "normalize_alef": true, "...": "..."}
  },
  "runtime": {"generation": 0, "status": "ready"}
}
```

### `POST /v1/normalize` — one text

**Request body**

| Field | Type | Required | Notes |
|---|---|---|---|
| `text` | string | yes | The Arabic text to normalize. Non-strings (e.g. `{"text": 123}`) are rejected with `422 invalid_text`. |

**Example**

```console
$ curl -s -X POST http://127.0.0.1:8765/v1/normalize \
       -H "Content-Type: application/json" \
       -d '{"text": "أَهـــلاً شلونك؟"}'
```

**Response** (abridged; `result` is exactly `NormalizationResult.to_dict()` — [Getting started](getting-started.md) documents every field):

```json
{
  "schema_version": 1,
  "result": {
    "original_text": "أَهـــلاً شلونك؟",
    "normalized_text": "اهلا شلونك?",
    "dialect": "GLF",
    "dialect_confidence": 0.66,
    "coda_text": null,
    "msa_text": null,
    "processing_metadata": {"is_msa": false},
    "applied_steps": ["remove_html_tags", "remove_urls", "remove_emails",
                      "normalize_whitespace", "normalize_unicode", "normalize_ligatures",
                      "normalize_alef", "normalize_alef_maqsura", "normalize_hamza",
                      "normalize_diacritics", "normalize_tatweel", "normalize_digits",
                      "normalize_punctuation", "fix_spacing"],
    "processing_time_ms": 11.079,
    "stop_words_removed": null,
    "stop_words_found": null,
    "stop_words_stats": null
  }
}
```

Missing `text` → `400 missing_text`: `{"schema_version":1,"error":{"code":"missing_text","message":"field 'text' is required"}}`.

### `POST /v1/batch` — many texts

**Request body**

| Field | Type | Required | Default | Notes |
|---|---|---|---|---|
| `texts` | list[string] | yes | — | Non-empty list of strings; anything else → `400` |
| `batch_size` | int | no | `32` | Must be an integer (booleans rejected → `422`) |
| `workers` | int | no | `1` | Thread count for parallel processing; must be an integer (booleans rejected → `422`) |

**Example**

```console
$ curl -s -X POST http://127.0.0.1:8765/v1/batch \
       -H "Content-Type: application/json" \
       -d '{"texts": ["الأول", "الثاني"], "batch_size": 2, "workers": 1}'
```

**Response** — every element of `results` has the same shape as `/v1/normalize`'s `result`:

```json
{
  "schema_version": 1,
  "count": 2,
  "results": [
    {"original_text": "الأول", "normalized_text": "الاول", "dialect": "MSA", "...": "..."},
    {"original_text": "الثاني", "normalized_text": "الثاني", "dialect": "MSA", "...": "..."}
  ]
}
```

Rejections: `texts` not a list of strings → `400 invalid_texts` (`field 'texts' must be a list of strings`); empty list → `400 empty_batch` (`field 'texts' cannot be empty`); boolean `batch_size`/`workers` → `422 invalid_request` (`batch_size must be an integer`).

### Error responses (all endpoints)

Every failure uses the same envelope — stable `code`, human-readable `message`, no input text and no stack traces ever echoed back (the `500` body is a constant; the exception is logged server-side):

```json
{"schema_version": 1, "error": {"code": "invalid_json", "message": "request body is not valid UTF-8 JSON"}}
```

| Status | Code | Trigger |
|--------|------|---------|
| `400` | `invalid_json` | Body is not valid UTF-8 JSON. |
| `400` | `invalid_payload` | Body is valid JSON but not an object (e.g. `[1,2,3]`). |
| `400` | `missing_text` | `/v1/normalize` without a `text` field. |
| `400` | `invalid_texts` / `empty_batch` | `/v1/batch` with a non-list, non-strings, or empty `texts`. |
| `400` | `invalid_stream_paths` | `/v1/stream` missing any of the three path strings. |
| `403` | `stream_path_forbidden` | A `/v1/stream` path resolves outside `--streaming-root`. |
| `404` | `not_found` | Unknown path or method (also: `/v1/stream` when streaming is not enabled). |
| `409` | `stream_conflict` | Another request/process holds the streaming session lock. |
| `409` | `stream_source_changed` | The source file changed during the streamed run. |
| `411` | `length_required` | Missing or non-numeric `Content-Length`. |
| `413` | `request_too_large` | Declared body size exceeds `--max-body-bytes`. |
| `415` | `unsupported_media_type` | `Content-Type` is not `application/json`. |
| `422` | `invalid_text` | Wrong input type, e.g. `{"text": 123}` → `text must be str, got int`. |
| `422` | `invalid_request` | Other invalid values (non-integer/boolean `batch_size`, `workers`, `resume`, non-positive stream options …). |
| `500` | `internal_error` | Unexpected exception; details go to the server log only. |

---

## The streaming endpoint

`POST /v1/stream` is **disabled by default**. Enable it with `--streaming-enabled` (it then runs a `StreamingSession` — the same resumable engine as the `aranorm stream` CLI command, described in depth in the [Streaming guide](streaming.md)). Unlike the other POST endpoints it operates on **local files**, which is why it is opt-in and can be confined with `--streaming-root`.

**Request body**

| Field | Type | Required | Default | Notes |
|---|---|---|---|---|
| `source_path` | string | yes | — | Input file: one text per line, UTF-8 |
| `output_path` | string | yes | — | Output JSONL (one `NormalizationResult` object per line); parent directories are created |
| `checkpoint_path` | string | yes | — | Checkpoint file enabling crash-safe resume |
| `resume` | bool | no | `true` | Continue from the checkpoint when it exists |
| `batch_size` | int | no | `32` | Positive integer (booleans rejected) |
| `workers` | int | no | `1` | Positive integer (booleans rejected) |
| `max_input_bytes` | int | no | `1073741824` (1 GiB) | Positive integer — guard against oversized inputs |

All three `*_path` values must be non-empty strings, are resolved with `os.path.realpath`, and — when `--streaming-root` is configured — must resolve **inside** that directory (symlinks that resolve inside are allowed; anything else → `403 stream_path_forbidden`).

**Example**

```console
$ printf 'الأول\nالثاني\n' > /data/in.txt
$ curl -s -X POST http://127.0.0.1:8765/v1/stream \
       -H "Content-Type: application/json" \
       -d '{"source_path": "/data/in.txt",
            "output_path": "/data/out.jsonl",
            "checkpoint_path": "/data/cp.json",
            "resume": false, "batch_size": 8, "workers": 1}'
```

**Response** — the `report` is `StreamingSessionReport.to_dict()`:

```json
{
  "schema_version": 1,
  "report": {
    "source_path": "/data/in.txt",
    "output_path": "/data/out.jsonl",
    "checkpoint_path": "/data/cp.json",
    "source_fingerprint": "d97df07114abfb7adbeeec168d3248513bf3cc4ccca6dc8b68492c6367ecaa72",
    "pipeline_fingerprint": "e5144fa23504f33e7cc430627ba0ac536ba70e8690787250a19763d51628b3ed",
    "processed_count": 2,
    "next_index": 2,
    "resumed": false,
    "completed": true,
    "cancelled": false
  }
}
```

Behavior to know:

- The session runs with `lock_enabled=True` — a concurrent request for the same checkpoint gets `409 stream_conflict`.
- Resuming with `resume: true` after a completed or interrupted run returns `resumed: true` and skips already-committed lines; if the source file's SHA-256 no longer matches the checkpoint, you get `409 stream_source_changed`.
- When streaming is **not** enabled, `/v1/stream` returns the ordinary `404 not_found` — the endpoint does not exist.

---

## Concurrency and threading model

The implementation in `src/aranorm/server.py` is deliberately small:

- **`AraNormHTTPServer` extends `ThreadingHTTPServer`** with `daemon_threads = True` (worker threads never block shutdown) and `allow_reuse_address = True` (fast restarts don't hit `TIME_WAIT` races). **Each request is handled on its own thread.**
- The handler class is manufactured per server as a subclass of `AraNormRequestHandler` carrying the `runtime`, `max_body_bytes`, `streaming_enabled`, and `streaming_root` as class attributes — no globals, so multiple servers can coexist in one process (the test suite does exactly that).
- **`PipelineRuntime` is the thread-safety boundary.** It guards an immutable pipeline *snapshot* with an `RLock`: request threads read the current snapshot; a hot reload builds a complete replacement pipeline and publishes it atomically. No request ever observes a half-built pipeline, and in-flight requests keep using the snapshot they started with.
- The underlying `ArabicNormalizationPipeline` is safe for concurrent `process()` / `process_batch()` calls — its operational counters are lock-protected, which is precisely what allows one shared pipeline to serve parallel requests.
- **`ConfigReloadWatcher`** (hot reload) runs as a single daemon thread named `aranorm-config-reloader`.
- Logging goes through the standard `logging` module (`aranorm.server` logger) instead of raw stderr — one INFO line per request, warnings for rejected requests, full tracebacks for unexpected failures.

---

## Configuration hot reload

With `--config` (or `--spec`) plus a positive `--reload-interval`, a daemon watcher polls the file every N seconds and compares `(st_mtime_ns, st_size)` — the size component catches same-tick rewrites on filesystems with coarse mtime granularity. On change:

1. The new config is parsed and validated **completely** — a new pipeline is built before anything is published.
2. On success, the new snapshot is published atomically; `generation` increments; requests from the next call onward use the new pipeline.
3. On failure (bad JSON, invalid field, missing file), **the previous pipeline keeps serving**, the failure is logged (`configuration reload failed: ...`), `/health/ready` reports `"status": "degraded"` with the error in `last_reload_error`, and the watcher keeps polling — fix the file and the next poll recovers automatically.

`--config` and `--spec` are mutually exclusive in both the CLI and `serve()`; the spec variant reloads through `runtime.reload_from_spec_file`, the config variant through `runtime.reload_from_file`. Full operational coverage — degradation, fingerprints, runbooks — is in the [Deployment guide](deployment.md).

---

## Security notes

- **The default bind address is `127.0.0.1`** — the server is unreachable from the network until you explicitly pass `--host 0.0.0.0`. It is designed to run *behind a reverse proxy* (nginx, Caddy, a service mesh) that owns TLS, authentication, and rate limiting; it performs none of those itself.
- **No CORS headers are sent.** Responses contain only `Content-Type`, `Content-Length`, and `Cache-Control: no-store` — browser cross-origin fetches will fail unless your proxy adds the headers. Same-origin or server-to-server use needs nothing.
- **Request bodies are capped** (`--max-body-bytes`, default 2,000,000 bytes) and rejected *before being read* — oversized uploads cannot exhaust memory.
- **Error responses leak nothing**: no input text, no stack traces; the `500` body is a constant string while the traceback goes to the server log.
- **`/v1/stream` touches the filesystem**, so it is opt-in and confinable: `--streaming-root` restricts every request path (source, output, checkpoint — after `realpath` resolution) to one directory, with `403` for anything outside. Do not enable it on hosts where clients should not read/write local files.
- There is **no authentication layer** — anyone who can reach the port can normalize text. Keep it on loopback or behind a proxy.

---

## A complete Python client (stdlib only)

No SDK needed — `urllib.request` is enough. This client covers every endpoint and decodes the error envelope on failure:

```python
"""Minimal AraNorm REST client using only the Python standard library."""
import json
import urllib.error
import urllib.request


class AraNormClient:
    def __init__(self, base_url: str = "http://127.0.0.1:8765", timeout: float = 30.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _request(self, path: str, payload=None):
        """GET when payload is None, JSON POST otherwise. Returns (status, body)."""
        if payload is None:
            request = urllib.request.Request(self.base_url + path, method="GET")
        else:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            request = urllib.request.Request(
                self.base_url + path,
                data=body,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return response.status, json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:                 # 4xx/5xx bodies are JSON too
            return error.code, json.loads(error.read().decode("utf-8"))

    # ── endpoints ────────────────────────────────────────────────
    def health_live(self):
        return self._request("/health/live")

    def health_ready(self):
        return self._request("/health/ready")

    def describe(self):
        return self._request("/v1/describe")

    def normalize(self, text: str):
        return self._request("/v1/normalize", {"text": text})

    def batch(self, texts, batch_size: int = 32, workers: int = 1):
        return self._request("/v1/batch",
            {"texts": list(texts), "batch_size": batch_size, "workers": workers})

    def stream(self, source_path: str, output_path: str, checkpoint_path: str, **options):
        # **options: resume, batch_size, workers, max_input_bytes
        return self._request("/v1/stream", {
            "source_path": source_path,
            "output_path": output_path,
            "checkpoint_path": checkpoint_path,
            **options,
        })


if __name__ == "__main__":
    client = AraNormClient()

    print(client.health_live())    # (200, {'schema_version': 1, 'status': 'live'})
    print(client.health_ready())   # (200, {'schema_version': 1, 'status': 'ready', ...})

    status, body = client.normalize("أَهـــلاً شلونك؟")
    print(status, body["result"]["normalized_text"])    # 200 اهلا شلونك?
    print(client.batch(["الأول", "الثاني"], batch_size=2)[1]["count"])   # 2

    status, body = client._request("/v1/normalize", {"text": 123})
    print(status, body["error"]["code"])                 # 422 invalid_text
```

> **Tip:** treat non-200 statuses as first-class results, not exceptions — the error envelope's `code` field is stable and designed for programmatic branching (`invalid_json` → fix the payload; `request_too_large` → chunk the batch; `degraded` readiness → alert).

---

## Scenario walkthroughs

### 1. Health check before serving traffic

```bash
$ curl -s -w "\n%{http_code}\n" http://127.0.0.1:8765/health/live
{"schema_version":1,"status":"live"}
200
```

For load balancers, use `/health/ready` and treat `"status": "degraded"` (still `200`) as "serving stale config — page a human", and a real `503` as "remove from rotation".

### 2. Normalize one text

```bash
$ curl -s -X POST http://127.0.0.1:8765/v1/normalize \
       -H "Content-Type: application/json" \
       -d '{"text": "السَّلامُ عَلَيْكُم، شلونك اليوم؟"}' | python -m json.tool
```

The response's `result` carries the normalized text, the detected dialect and confidence, applied steps, and timing (see [Endpoint reference](#endpoint-reference) for the schema).

### 3. Batch normalize

```bash
$ curl -s -X POST http://127.0.0.1:8765/v1/batch \
       -H "Content-Type: application/json" \
       -d '{"texts": ["كيف حالك؟", "وين تروح؟"], "batch_size": 2, "workers": 1}'
```

`count` and `len(results)` always match; each result preserves input order. For tens of thousands of texts, prefer `/v1/stream` or the offline batch tools in the [CLI](cli.md).

### 4. Stream a file (opt-in)

Start with `aranorm serve --streaming-enabled --streaming-root /data`, then POST once with `resume: false` and re-POST with `resume: true` after any interruption — the second response reports `"resumed": true` and only processes the remaining lines. Details in [The streaming endpoint](#the-streaming-endpoint) and the [Streaming guide](streaming.md).

### 5. Inspect the running configuration

```bash
$ curl -s http://127.0.0.1:8765/v1/describe | python -m json.tool
```

Use `runtime.generation` to confirm a hot reload landed, and `config_fingerprint` to correlate instances with configuration versions in your logs.

### 6. Error cases

```bash
# Bad JSON → 400 invalid_json
$ curl -s -X POST http://127.0.0.1:8765/v1/normalize -H "Content-Type: application/json" -d '{not-json}'
{"schema_version":1,"error":{"code":"invalid_json","message":"request body is not valid UTF-8 JSON"}}

# Missing field → 400 missing_text
$ curl -s -X POST http://127.0.0.1:8765/v1/normalize -H "Content-Type: application/json" -d '{}'
{"schema_version":1,"error":{"code":"missing_text","message":"field 'text' is required"}}

# Oversized input → 413 request_too_large (body larger than --max-body-bytes)
$ python -c "import json; print(json.dumps({'text': 'ا' * 3_000_000}, ensure_ascii=False))" > big.json
$ curl -s -X POST http://127.0.0.1:8765/v1/normalize \
       -H "Content-Type: application/json" --data-binary @big.json
{"schema_version":1,"error":{"code":"request_too_large","message":"request body exceeds the configured limit"}}

# Wrong content type → 415; missing Content-Length → 411; wrong method → 404 not_found
$ curl -s -X POST http://127.0.0.1:8765/v1/normalize -H "Content-Type: text/plain" -d 'x'
{"schema_version":1,"error":{"code":"unsupported_media_type","message":"Content-Type must be application/json"}}
```

### 7. Stop words through the server

The server has **no dedicated stop-words or analysis endpoints** — stop-word behavior comes from the pipeline configuration you start it with. Since v1.16.1 the stop-words result is fully JSON-serializable, so the `social_media` preset (and any explicit `stop_words_config`) works over HTTP:

```console
$ aranorm serve --preset social_media
$ curl -s -X POST http://127.0.0.1:8765/v1/normalize \
       -H "Content-Type: application/json" -d '{"text": "شفت هالفديو 😂 https://youtube.com/x"}'
```

```json
{
 "schema_version": 1,
 "result": {
  "original_text": "شفت هالفديو 😂 https://youtube.com/x",
  "normalized_text": "شفت هالفديو",
  "processing_metadata": {
   "is_msa": true,
   "stop_words_result": {
    "stop_words_found": [],
    "stop_words_stats": {"count": 0, "total_tokens": 2, "percentage": 0.0, "by_category": {}},
    "applied_stop_words_steps": ["scope:universal", "mode:remove"]
   }
  },
  "dialect": "MSA",
  "stop_words_removed": "شفت هالفديو"
 }
}
```

The stop-words stage stores its rich `StopWordsResult` inside `NormalizationResult.processing_metadata`; `to_dict()` serializes it as a plain JSON object (sets become sorted lists), so `json.dumps`, `result.to_json()`, `/v1/normalize`, `/v1/batch`, and `/v1/stream` all work with stop-words-enabled pipelines. (In v1.15.0 this raised `Object of type StopWordsResult is not JSON serializable`; upgrading fixes it.)

---

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `Error: could not start server: [Errno 98] Address already in use` | Another process holds the port (or a previous instance didn't exit) | Choose another `--port`, or stop the old process; `allow_reuse_address` helps restarts but cannot share a live socket |
| `Error: could not start server: --streaming-root requires --streaming-enabled` | Flag ordering constraint | Add `--streaming-enabled`, or drop `--streaming-root` |
| `Error: could not start server: streaming_root must be an existing directory` | Root path doesn't exist | Create the directory first — the server validates at startup |
| Browser fetch fails with a CORS error | The server sends no CORS headers by design | Add `Access-Control-Allow-Origin` (etc.) in your reverse proxy, or call from same-origin/server-side |
| Client hangs until timeout on large batches | Batch still processing (threads + your HTTP timeout) | Raise the client timeout, lower `batch_size`, split the request, or move to `/v1/stream` |
| Random `400 invalid_json` from a custom client | Body not UTF-8 or missing `Content-Length` (chunked encoding is unsupported) | Send `Content-Length` explicitly and encode the body as UTF-8 — see the client example above |
| `404 not_found` on `/v1/stream` | Streaming not enabled on this instance | Restart with `--streaming-enabled` |
| `409 stream_conflict` | A previous streaming request is still running for that checkpoint | Let it finish, or use a different `checkpoint_path` |
| `413 request_too_large` on legitimate requests | Body exceeds `--max-body-bytes` (default 2,000,000) | Raise the flag at startup, or send smaller batches |
| `422 invalid_request: Object of type StopWordsResult is not JSON serializable` | Running AraNorm 1.15.0 with a stop-words-enabled pipeline (`social_media` preset or explicit config) — fixed in 1.16.1 | Upgrade to ≥ 1.16.1; see [Scenario 7](#7-stop-words-through-the-server) |
| `/health/ready` says `"degraded"` | The last hot-reload attempt failed (bad config file) | Check `last_reload_error`, fix the config file — the watcher recovers on the next poll; the old pipeline keeps serving meanwhile |
| Requests slow after a reload | New pipeline rebuilt (cold counters) | Expected; pipelines are cheap — measure with `/v1/describe` and the metrics snapshot |

For deeper operational scenarios — Docker recipes, systemd units, zero-downtime reloads, monitoring, and the operations runbook — see the [Deployment guide](deployment.md). For the underlying streaming engine, checkpoints, and cancellation, see the [Streaming guide](streaming.md).
