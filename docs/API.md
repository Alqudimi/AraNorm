# API Reference — AraNorm

AraNorm ships **three real, documented interfaces** on the same normalization engine:

| Interface | Entry point | Reference |
|---|---|---|
| **Python API** | `import aranorm` — 90 top-level public exports + 110 names in `aranorm.analysis` | [api.md](api.md) (complete, 800+ lines) |
| **CLI** | `aranorm <command>` — 47 sub-commands (or `python -m aranorm.cli <command>`) | [cli.md](cli.md) |
| **HTTP server** | `aranorm serve` — `/v1/normalize`, `/v1/batch`, opt-in `/v1/stream`, `/health/live`, `/health/ready` | [server.md](server.md) |

The project **is** published as a library on [PyPI](https://pypi.org/project/aranorm/) (`pip install aranorm`) and **does** expose a public HTTP API through its built-in server — both claims verified below with executed output.

---

## Python API — quick start

```python
from aranorm import ArabicNormalizationPipeline

pipeline = ArabicNormalizationPipeline.from_preset("standard")
result = pipeline.process("أَهلاً بكم ٢٠٢٥!!")
print(result.normalized_text)   # 'اهلا بكم 2025!!'
```

Lemmatization and stemming (built-in backends, zero dependencies):

```python
from aranorm import AraNormLemmatizer, AraNormLightStemmer

print(AraNormLemmatizer().lemmatize("المدارس"))   # 'مدرسة'
print(AraNormLightStemmer().stem("والمدارس"))     # 'مدارس'
```

Analysis (34 analyzer engines + 19 one-shot `analyze_*` helpers in `aranorm.analysis`):

```python
from aranorm.analysis import SentimentAnalyzer, analyze_wordplay

print(SentimentAnalyzer().analyze("هذا المنتج رائع جداً").label)   # 'positive'
print(analyze_wordplay("العلم يبني صاحبه، والعمل يرفع صاحبه").tamm_pairs)
# [('العلم', 'والعمل')]
```

All outputs above were executed against AraNorm 1.17.0. The complete typed surface — pipeline, processors, analyzers, batch retry, streaming sessions, snapshots, specs, exceptions — is documented symbol-by-symbol in [api.md](api.md).

## HTTP server — quick start

```console
$ aranorm serve --port 8765 &
$ curl -s http://127.0.0.1:8765/health/ready
{"schema_version":1,"status":"ready","ready":true, …}

$ curl -s -X POST http://127.0.0.1:8765/v1/normalize \
    -H "Content-Type: application/json" \
    -d '{"text": "أَهلاً بكم", "preset": "standard"}'
{"schema_version":1,"result":{"original_text":"أَهلاً بكم","normalized_text":"اهلا بكم", …}}
```

- `POST /v1/normalize` — normalize one text with the server's pipeline
- `POST /v1/batch` — normalize a list of texts in one call
- `GET /v1/stream` — resumable file-to-file normalization; **opt-in**, start the server with `--streaming-enabled`
- `GET /health/live`, `GET /health/ready` — liveness/readiness probes

Request/response schemas, error codes (400/404/413/422/500) and the hot-reload flow: [server.md](server.md).

## Where to look

1. **Programmatic integration:** [api.md](api.md) — every public symbol, typed and test-covered.
2. **Terminal workflows:** [cli.md](cli.md) — all 47 commands with flags and JSON output.
3. **Internal design:** [ARCHITECTURE.md](ARCHITECTURE.md) for the system map, then [architecture.md](architecture.md) for the deep dive.
4. Need a stable programmatic surface that isn't there yet? Open an issue — requests shape roadmaps.

---

Maintained by [Abdulaziz Mohammed Alqudimi](https://github.com/Alqudimi) · Alqudimi Technology
