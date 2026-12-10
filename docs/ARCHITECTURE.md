# Architecture — AraNorm

> Starter architecture map. The deep dive — every stage, every module, data flow diagrams, extension contracts — lives in [architecture.md](architecture.md).

## Design Summary

AraNorm is a **composable normalization pipeline** with an analysis layer on top:

1. **Pipeline core** — raw text passes ordered stages (Unicode → orthography → dialect/Arabizi → stop-words). The `standard` preset applies 14 steps: `remove_html_tags`, `remove_urls`, `remove_emails`, `normalize_whitespace`, `normalize_unicode`, `normalize_ligatures`, `normalize_alef`, `normalize_alef_maqsura`, `normalize_hamza`, `normalize_diacritics`, `normalize_tatweel`, `normalize_digits`, `normalize_punctuation`, `fix_spacing` (verified on 1.20.0 via `result.applied_steps`).
2. **Processors** — 41 processor classes (+2 reusable base classes you can subclass: `TextProcessor` and `RegexProcessor`), each independently testable and documented.
3. **Analysis layer** — 27 analyzer engines + 33 one-shot `analyze_*` functions over the normalized text (sentiment, dialects, readability, quality, keywords, entities, rhetoric…).
4. **Lemmatization & stemming** — backend registry: built-in (dependency-free) plus optional Alma/SinaTools, CAMeL Tools, Farasa, Tashaphyne, ARLSTem/ARLSTem2.
5. **Three service surfaces over the same engine** — Python API (`import aranorm`), 51-command CLI (`aranorm …`), and the HTTP server (`aranorm serve`).

## Category & Role

- **Category:** arabic-nlp
- **Project type:** library (published on [PyPI](https://pypi.org/project/aranorm/))
- **Stack:** pure Python 3.9–3.13, zero mandatory dependencies, MIT

## Repository Layout

| Path | Purpose |
|---|---|
| `src/aranorm/core/` | Pipeline, config, registry, runtime, snapshot, spec |
| `src/aranorm/processors/` | The 41 processor implementations + base classes |
| `src/aranorm/analysis/` | The 27 analyzer engines + result types |
| `src/aranorm/lemmatization.py` / `stemming.py` | Backend registries + built-in lemmatizer/stemmers |
| `src/aranorm/server.py` | Zero-dependency HTTP service |
| `src/aranorm/data/` | Dictionaries: stop-words (universal + dialect), Arabizi tables |
| `tests/` | 2,591 tests |
| `docs/` | Deep bilingual guide set (40 EN + 40 AR, mirrored 1:1) + starter set (GUIDE/API/FAQ/…) |
| `llms.txt` / `llms-full.txt` | Curated index + flattened corpus for AI agents |

## Key Design Principles

1. **Zero mandatory dependencies** — the built-in pipeline, CLI, server and analyzers run on a bare Python 3.9 install; every advanced backend is opt-in.
2. **Determinism** — same input, same output, no hidden randomness; safe for tests and reproducible research.
3. **Typed everything** — `py.typed`, mypy-clean `src/`, result dataclasses with `to_dict()`/`to_json()`.
4. **Honest documentation** — behavior, requirements, and limits documented as they actually are; every doc example executed.
5. **Bilingual-first docs** — English (`docs/`) and Arabic (`docs/ar/`) kept in sync.
6. **AI-readable by design** — `llms.txt`/`llms-full.txt` plus stable facts (version, counts, paths) so assistants quote the library correctly.

## Data & Control Flow (typical run)

```
Input (string / file / HTTP body)
   │
   ▼
ArabicNormalizationPipeline (preset or config or spec)
   │   stages: Unicode → orthography → dialect/Arabizi → stop-words
   ▼
NormalizationResult (normalized_text + applied_steps + dialect info)
   │
   ├── analysis layer (27 engines + 33 one-shot helpers) → typed results
   ├── lemmatization / stemming backends → LemmaResult / stem forms
   └── CLI or HTTP surface → terminal output / JSON response
```

## Extension Points

- **New processors:** subclass the processor base and register it — contract tests in `tests/` enforce the interface. See [CONTRIBUTING.md](../CONTRIBUTING.md).
- **New lemmatization/stemming backends:** implement the backend protocol and register it — the registry discovers entry points.
- **Pipeline portability:** `aranorm spec export` produces a validated, shareable pipeline spec; `snapshot save/restore` reproduces exact configurations.
- **HTTP integration:** same engine behind `aranorm serve` — hot-reload config via `--config`.

## Testing & CI

Two workflows in `.github/workflows/`:

- **`quality.yml`** — lint (flake8), types (mypy), format (black), and the full pytest matrix on Python 3.9–3.13 plus packaging/installed-smoke jobs. Seven jobs, all required green.
- **`release.yml`** — tag-triggered: build wheel+sdist, verify artifacts, publish to PyPI via the stored trusted-publishing token, create the GitHub Release.

## Known Limitations

Documented honestly: dictionary backends need their optional extras (Farasa needs Java); neural CODA normalization needs the `[models]` extra; `/v1/stream` is opt-in server-side. If you find an undocumented limitation, please open an issue — closing the gap matters more than the gap existing.

---

Maintained by [Abdulaziz Mohammed Alqudimi](https://github.com/Alqudimi) · Alqudimi Technology
