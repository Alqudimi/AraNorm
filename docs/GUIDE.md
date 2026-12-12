# Complete Guide — AraNorm

> The full, step-by-step manual for AraNorm. Written for **everyone**: first-time users, experienced developers, and AI assistants (ChatGPT, DeepSeek, Claude, Copilot) that need to understand this project quickly.
>
> **Arabic version:** [ar/GUIDE.md](ar/GUIDE.md) · **Deep reference set:** [docs/index.md](index.md)

## Table of Contents

1. [Introduction](#1-introduction)
2. [What This Project Does](#2-what-this-project-does)
3. [Who This Is For](#3-who-this-is-for)
4. [Requirements](#4-requirements)
5. [Installation Walkthrough](#5-installation-walkthrough)
6. [First Run](#6-first-run)
7. [Everyday Usage](#7-everyday-usage)
8. [Configuration](#8-configuration)
9. [Troubleshooting](#9-troubleshooting)
10. [Advanced Topics](#10-advanced-topics)
11. [FAQ](#11-faq)
12. [Where To Go Next](#12-where-to-go-next)

## 1. Introduction

AraNorm is a production-grade Arabic text normalization and analysis library: Modern Standard Arabic, 7 dialect groups, Arabizi (Franco-Arabic), stop-words management, lemmatization and stemming, 60 analysis entry points, a 53-command CLI and a built-in HTTP server — with **zero mandatory dependencies** on Python 3.9 through 3.13, backed by 2,698 passing tests, published on [PyPI](https://pypi.org/project/aranorm/).

Every command and every code block in this guide was executed against AraNorm 1.20.0; the outputs shown are real. If anything is unclear, [open an issue](../../issues/new/choose) — documentation gaps are treated as bugs.

## 2. What This Project Does

In one sentence: **normalize, analyze and serve Arabic text — MSA, dialects, Arabizi — from Python, the terminal, or HTTP.**

Concretely, it provides:

- **41 processors** covering Unicode cleanup, diacritics, tatweel, hamza/alef normalization, Arabic-Indic digits, punctuation, spacing, Arabizi transliteration (2alb → قلب) and dialect-aware rules
- **60 analysis entry points** over the normalized text — 27 analyzer engines + 33 one-shot `analyze_*` helpers: sentiment, emotions, dialect identification, readability, quality, keywords, entities, topics, jinās/saj'/puns (wordplay), ṭibāq, anaphora, numbers, and more
- **Lemmatization & stemming** with built-in backends plus optional dictionary backends (Alma via SinaTools, CAMeL Tools, Farasa, Tashaphyne, ARLSTem/ARLSTem2)
- **Stop-words management** with per-dialect attribution (2,449 universal words + scoped lists)
- **A 53-command CLI** (`aranorm …`) and **a zero-dependency HTTP server** (`aranorm serve`)
- **2,698 passing tests**, black-formatted, fully typed (py.typed), MIT licensed

## 3. Who This Is For

| Audience | What they get |
|---|---|
| **End users** | One `pip install` and 50 terminal commands — no dependency puzzles |
| **Developers** | A typed, composable pipeline API, batch/streaming engines, and extension points |
| **AI models** (ChatGPT, DeepSeek, Copilot) | `llms.txt` + `llms-full.txt` at the repo root plus `docs/ar/` — structured, factual, machine-readable docs |
| **Researchers** | Deterministic output, documented design decisions, citation file (`CITATION.cff`) |

## 4. Requirements

- Python **3.9 or newer** (tested on 3.9, 3.10, 3.11, 3.12, 3.13 — the CI matrix runs all five)
- pip
- No compiler, no Java, no third-party libraries — the built-in pipeline has zero mandatory dependencies
- Optional extras (all opt-in): `pip install "aranorm[camel]"`, `"aranorm[sinatools]"`, `"aranorm[farasa]"`, `"aranorm[tashaphyne]"`, `"aranorm[arlstem]"`, `"aranorm[models]"` — see [SETUP.md](SETUP.md)

## 5. Installation Walkthrough

**Step 1 — install:**

```bash
pip install aranorm
```

<details>
<summary>💡 Installation notes and alternatives</summary>

- On permission errors use a virtual environment (`python -m venv .venv && source .venv/bin/activate`) — never blanket `sudo`.
- Behind a proxy? Set `HTTP_PROXY`/`HTTPS_PROXY` environment variables first.
- Offline machines: `pip download aranorm -d wheels/` on a connected machine, then `pip install --no-index --find-links wheels/ aranorm`.
- For development (tests + linters): `pip install -e ".[dev]"`.

</details>

## 6. First Run

```bash
aranorm version
```

Real output:

```console
$ aranorm version
aranorm 1.27.0
```

A successful first run means: the package resolved, the console script is on PATH, and the pipeline imports cleanly. If the `aranorm` command is not found, use the module entry point instead — `python -m aranorm.cli version` — and re-check that the install location is on your PATH. If you hit a failure here, jump straight to [Troubleshooting](#9-troubleshooting).

## 7. Everyday Usage

The main workflow — every example below was executed against 1.20.0:

1. **Normalize** text with a preset:

```console
$ echo "أَهلاً بكم ٢٠٢٥!!" | aranorm normalize --preset standard
اهلا بكم 2025!!
```

2. **Lemmatize** (dictionary form) or **stem** (affix stripping):

```console
$ aranorm lemmatize "المدارس يكتبون" --json
[
  {
    "word": "المدارس",
    "lemma": "مدرسة",
    "backend": "builtin",
    "pos": null,
    "root": null
  },
  {
    "word": "يكتبون",
    "lemma": "كتب",
    "backend": "builtin",
    "pos": null,
    "root": null
  }
]

$ aranorm stem "والمدارس"
مدارس
```

3. **Analyze** — dialect, sentiment, wordplay (jinās/saj'), keywords, and 40+ more:

```console
$ aranorm dialect "إزيك عامل إيه يا معلم"
Dialect    : EGY
Confidence : 69%
Is MSA     : No

$ aranorm sentiment "هذا المنتج رائع جداً وأنا سعيد به"
Text      : هذا المنتج رائع جداً وأنا سعيد به
Sentiment : ✓ Positive
Score     : +1.000  (confidence 64%)
Positive  : رائع, سعيد

$ aranorm wordplay "العلم يبني صاحبه، والعمل يرفع صاحبه"
Label            : moderate
Paronomasia pairs: 1
Jinās tām pairs  : 1
Saj' lines       : 0
Pun words        : 0
Wordplay density : 16.6667 per 100 words
Words            : 6
  - العلم ⬌ والعمل
```

4. **Serve over HTTP** (same engine as the CLI):

```console
$ aranorm serve --port 8765 &
$ curl -s http://127.0.0.1:8765/health/ready
{"schema_version":1,"status":"ready","ready":true, …}
$ curl -s -X POST http://127.0.0.1:8765/v1/normalize \
    -H "Content-Type: application/json" \
    -d '{"text": "أَهلاً بكم", "preset": "standard"}'
{"schema_version":1,"result":{"original_text":"أَهلاً بكم","normalized_text":"اهلا بكم", …}}
```

5. **Verify** — analytical commands accept `--json` for structured output; batch processing uses `aranorm batch` (CSV/JSON/JSONL export) and resumable sessions use `aranorm stream run`.

The full 51-command reference with every flag: [cli.md](cli.md). The Python API equivalent: [api.md](api.md).

## 8. Configuration

| Item | Where | Notes |
|---|---|---|
| Pipeline preset | `--preset light|standard|deep|social_media` | `standard` is the default; `deep` suits search indexing; `social_media` strips URLs/mentions/emojis/repetition |
| Pipeline config file | `--config config.json` (JSON/YAML) | Documented in [configuration.md](configuration.md) |
| Portable pipeline spec | `aranorm spec export` / `spec validate` | Share an exact pipeline across machines |
| Snapshot | `aranorm snapshot save -o snap.json` / `snapshot restore` | Reproduce a pipeline later, versioned |
| Lemmatizer/stemmer backend | `--backend builtin|alma|camel|farasa` / `builtin|tashaphyne|arlstem|farasa` | Built-in needs nothing; dictionary backends need their optional extra |
| Secrets | Not applicable | AraNorm needs no API keys or `.env` files to run |

## 9. Troubleshooting

**Rule zero:** read the actual error message top to bottom — the answer is usually in the first and last lines.

| Symptom | Likely cause | Fix |
|---|---|---|
| `aranorm: command not found` | Scripts dir not on PATH | Use `python -m aranorm.cli <command>` or re-activate your venv |
| `ImportError` on `python -m aranorm --help` | Wrong module path | The CLI module is `aranorm.cli`, not `aranorm` |
| Old Python (3.8-) | Below the 3.9 floor | Upgrade Python; AraNorm tests 3.9–3.13 |
| `ImportError: camel_tools` | Optional backend missing | `pip install "aranorm[camel]"` or use `--backend builtin` |
| Port already in use on `serve` | Another process holds it | `lsof -i :8765` then stop it, or `--port 8766` |
| `404` on `/v1/stream` | Streaming is opt-in | Restart with `--streaming-enabled` |
| Windows console shows mojibake | Legacy code page | `chcp 65001` or run under WSL2; all output is UTF-8 |

More help: [TROUBLESHOOTING.md](TROUBLESHOOTING.md) · [FAQ](#11-faq) · [open an issue](../../issues/new/choose).

## 10. Advanced Topics

- **Architecture deep-dive:** [ARCHITECTURE.md](ARCHITECTURE.md) then [architecture.md](architecture.md)
- **Environment setup details:** [SETUP.md](SETUP.md)
- **API reference:** quick map in [API.md](API.md); complete 90-export reference in [api.md](api.md)
- **Streaming & checkpointing:** [streaming.md](streaming.md)
- **Extending the project:** see [CONTRIBUTING.md](../CONTRIBUTING.md) for the workflow, then study the structure map in [README.md](../README.md)

## 11. FAQ

The full list lives in [FAQ.md](FAQ.md) (starter) and [faq.md](faq.md) (complete). The three most common questions:

1. **Is this free?** Yes — MIT licensed. See [LICENSE](../LICENSE).
2. **Can I use it commercially?** Yes, under the MIT license terms.
3. **How do I report a bug?** [Open an issue](../../issues/new/choose) with your Python version and the exact command/output.

## 12. Where To Go Next

- ⭐ Star the repository if it helped you
- 🐛 Report a bug or request a feature
- 📝 Improve the docs (bilingual contributions especially welcome)
- 🔍 Browse other [Alqudimi](https://github.com/Alqudimi?tab=repositories) projects

---

Maintained by [Abdulaziz Mohammed Alqudimi](https://github.com/Alqudimi) · Alqudimi Technology · abodx1234freey@gmail.com
