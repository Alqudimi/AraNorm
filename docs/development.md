# Developer Guide

Everything you need to hack on AraNorm itself: environment setup, project layout, quality gates, the recipe for every common contribution (processors, analyzers, CLI commands, stop-word lists), and the automated release pipeline.

For the user-facing side of the library, start with [Getting started](getting-started.md). This guide assumes you want to *change* the library.

---

## Table of contents

1. [Development environment setup](#development-environment-setup)
2. [Project layout](#project-layout)
3. [The Makefile: every target](#the-makefile-every-target)
4. [Quality gates: black, flake8, mypy](#quality-gates-black-flake8-mypy)
5. [Continuous integration](#continuous-integration)
6. [Adding a new processor](#adding-a-new-processor)
7. [Adding a new analyzer](#adding-a-new-analyzer)
8. [Adding a new CLI command](#adding-a-new-cli-command)
9. [Adding a new stop-word list](#adding-a-new-stop-word-list)
10. [The release process](#the-release-process)
11. [Pull request & contribution flow](#pull-request--contribution-flow)

---

## Development environment setup

Prerequisites: **Python 3.9+** (CI tests 3.9 through 3.13) and `git`.

```bash
# 1. Clone
git clone https://github.com/Alqudimi/AraNorm.git
cd AraNorm

# 2. Create and activate an isolated environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install the package in editable mode WITH the dev extras
pip install -e ".[dev]"

# 4. Install the pre-commit hooks (optional but recommended)
pre-commit install
```

The `dev` extra is defined in `pyproject.toml` and pulls in the complete toolchain: pytest (>= 7.0.0), pytest-cov (>= 4.0.0), hypothesis (>= 6.68.0), black (>= 23.0.0), flake8 (>= 6.0.0), isort (>= 5.12.0), mypy (>= 1.0.0), build (>= 1.0.0), twine (>= 4.0.0), and pre-commit (>= 3.0.0).

There is also a smaller `quality` extra (pytest, pytest-cov, hypothesis, black, flake8, mypy) — exactly what GitHub Actions installs, so use it when you want CI parity with fewer packages: `pip install -e ".[quality]"`.

> **Tip:** `make dev-install` is a shortcut for `pip install -e ".[dev]"`, and `make install` installs the package alone (editable, no extras). Before doing anything else, verify the environment: `aranorm version` should print `aranorm 1.16.2`, and `make verify` should pass end to end.

---

## Project layout

AraNorm uses the **src layout** (`src/aranorm/` instead of a top-level `aranorm/` directory). This matters: with the src layout, `import aranorm` only works after the package is *installed*, which forces your test runs to exercise the same import path your users will use — accidental "works from the repo but breaks in the wheel" bugs are caught immediately.

```
aranorm-release/
├── pyproject.toml          # PEP 621 packaging + ALL tool configs (black, mypy,
│                           #   isort, pytest, coverage) + optional-dependencies
├── setup.cfg               # flake8 configuration only (it cannot read pyproject)
├── Makefile                # Quality-gate and packaging shortcuts
├── MANIFEST.in             # sdist contents: tests, docs, examples, .github…
├── CONTRIBUTING.md         # Contribution rules (bilingual EN/AR)
├── SECURITY.md             # Vulnerability reporting policy
├── CHANGELOG.md            # Keep a Changelog format, SemVer
├── docs/                   # This documentation set
├── examples/               # 10 numbered runnable scripts (01_… to 10_…)
├── scripts/                # benchmark.py, performance_audit.py, security_audit.py
├── tests/                  # 112 test files + conftest.py + fixtures/ (see Testing guide)
├── .github/
│   ├── workflows/quality.yml    # CI: test matrix 3.9–3.13, lint, packaging
│   ├── workflows/release.yml    # Tag-driven PyPI publishing via a stored token
│   ├── dependabot.yml           # Weekly dependency updates
│   ├── ISSUE_TEMPLATE/          # bug_report.md, feature_request.md
│   └── PULL_REQUEST_TEMPLATE.md
└── src/aranorm/
    ├── __init__.py         # Public API re-exports + __version__ = "1.16.2"
    ├── py.typed            # PEP 561 marker: the package ships type hints
    ├── cli.py              # argparse CLI: _build_parser() + main() with handler map
    ├── server.py           # Opt-in stdlib HTTP service (never started on import)
    ├── core/               # The engine room
    │   ├── base.py         #   Processor ABC + ProcessorContext
    │   ├── config.py       #   PipelineConfig, Preset, DialectTarget, ResourceLimits
    │   ├── pipeline.py     #   ArabicNormalizationPipeline, NormalizationResult, PipelineBuilder
    │   ├── registry.py     #   ProcessorRegistry + ProcessorFactory + plugin discovery
    │   ├── contracts.py    #   CancellationToken, BatchProcessingPolicy, progress protocol
    │   ├── runtime.py      #   PipelineRuntime: hot-reloadable snapshots for services
    │   ├── spec.py         #   PipelineSpec: versioned, fingerprinted config deployment
    │   ├── streaming.py    #   StreamingSession: resumable, checkpointed processing
    │   ├── metrics.py      #   ProcessingMetrics snapshots (never source text)
    │   ├── snapshot.py     #   Pipeline configuration snapshots
    │   ├── stop_words_config.py    # StopWordsConfig (immutable dataclass)
    │   └── stop_words_registry.py  # Trie-backed lazy stop-word registry
    ├── stages/             # Pipeline stages that COMPOSE processors
    │   ├── cleaner.py      #   ContentCleaner (URLs, HTML, mentions, emojis…)
    │   ├── normalizer.py   #   OrthographicNormalizer (alef, hamza, diacritics…)
    │   ├── dialect_id.py   #   DialectIdentifier (heuristic + CAMeL adapter)
    │   └── …               #   dialect_norm, morphological, stop_words_stage
    ├── processors/         # 43 individual Processor subclasses + _base.py helpers
    ├── analysis/           # 33 modules, 45+ analyzers (sentiment, quality, rhetoric…)
    ├── utils/              # Tokenizer, stemmer, root extractor, cache, exporters,
    │                       #   keyboard fixer, fuzzy matcher, validators, patterns…
    ├── integrations/       # Optional adapters: pandas, spaCy, NLTK, HuggingFace
    ├── models/             # Lazy ML model wrappers (Transformers, CAMeL)
    ├── exceptions/         # errors.py: the 15-class exception hierarchy
    └── data/               # Bundled data: stopwords/*.txt, dialect_mappings.json,
                            #   arabizi_mappings.json, chat_abbreviations.json
```

The layered rule of thumb: `processors` never import from `stages`; `stages` compose processors; `core` orchestrates stages; `cli.py` and `server.py` are thin adapters over `core`.

---

## The Makefile: every target

Run `make help` to see this list in your terminal; every target is phony and safe to run repeatedly.

| Target | What it does |
|---|---|
| `make help` | Print the target list with descriptions |
| `make install` | `pip install -e .` — editable install, no extras |
| `make dev-install` | `pip install -e ".[dev]"` — editable install + full dev toolchain |
| `make test` | `python -m pytest tests -v` — full suite, verbose |
| `make test-fast` | `python -m pytest tests -q` — full suite, quiet (≈50 s on a laptop) |
| `make test-cov` | Full suite with `--cov=src --cov-report=term-missing` |
| `make server-contracts` | Runtime/HTTP/serve CLI contract tests (`test_runtime_contracts.py`, `test_server_contracts.py`, `test_cli_round8.py`) |
| `make streaming-contracts` | Resumable-streaming contracts (`test_streaming_session_round10.py`, `test_cli_round10.py`, `test_server_streaming_round10.py`) |
| `make plugin-contracts` | Installed-style processor entry-point contracts (`test_plugin_installation_round8.py`) |
| `make installed-smoke` | Build wheel + sdist in a temp dir and smoke-test both artifacts (`test_installed_smoke.py`) |
| `make lint` | `flake8 src tests --max-line-length=120 --extend-ignore=E203,W503` |
| `make format` | `black src tests scripts --line-length=120` — **writes** files |
| `make format-check` | `black --check src tests scripts --line-length=120` — read-only |
| `make type-check` | `mypy src --ignore-missing-imports` |
| `make verify` | `format-check` + `lint` + `type-check` + `test` — the complete non-mutating quality gate |
| `make build` | `python -m build` — produces `dist/*.whl` + `dist/*.tar.gz` |
| `make check-package` | `build` + `python -m twine check dist/*` — metadata validation |
| `make benchmark` | `python scripts/benchmark.py` — full pipeline benchmark |
| `make benchmark-quick` | `python scripts/benchmark.py --quick` — 100-text benchmark |
| `make clean` | Remove `build/`, `dist/`, egg-info, `__pycache__`, `.mypy_cache`, `.pytest_cache` |
| `make all` | Alias for `verify` |

> **Tip:** `make verify` is what the PR checklist asks for. If it passes locally, CI will almost certainly pass — the lint job runs the same black/flake8/mypy commands.

---

## Quality gates: black, flake8, mypy

All three gates must pass before a PR can merge; the CI `lint` job enforces them on every push.

### black — formatting

Configured in `pyproject.toml` under `[tool.black]`:

```ini
line-length = 120
target-version = ["py39", "py310", "py311", "py312", "py313"]
skip-string-normalization = false
```

```bash
make format          # auto-format src/, tests/, scripts/
make format-check    # CI mode: fail if anything is unformatted
black src tests scripts --line-length=120   # raw equivalent
```

### flake8 — linting

flake8 cannot read `pyproject.toml`, so its config lives in `setup.cfg`. `E203`/`W503` are ignored because they conflict with black's slice-spacing style; `W504` alongside its sibling; `F401` is allowed in the six `__init__.py` re-export files; `E501` is allowed in the data-definition file `utils/root_extractor.py`.

```ini
[flake8]
max-line-length = 120
extend-ignore = E203, W503, W504
per-file-ignores =
    src/aranorm/__init__.py: F401
    src/aranorm/core/__init__.py: F401
    src/aranorm/processors/__init__.py: F401
    src/aranorm/utils/__init__.py: F401
    src/aranorm/analysis/__init__.py: F401
    src/aranorm/exceptions/__init__.py: F401
    src/aranorm/utils/root_extractor.py: E501
```

```bash
make lint
flake8 src tests --max-line-length=120 --extend-ignore=E203,W503
```

### mypy — static typing

Configured in `pyproject.toml` under `[tool.mypy]`:

```ini
python_version = "3.10"
check_untyped_defs = true
disallow_untyped_defs = true
no_implicit_optional = true
warn_return_any = true
ignore_missing_imports = true
```

Note `disallow_untyped_defs = true`: every function in `src/` needs annotations (the test suite is exempt — mypy only runs on `src`).

```bash
make type-check
mypy src --ignore-missing-imports
```

Import order follows `isort` with `profile = "black"` and `line_length = 120`; run `isort src/ tests/` or let pre-commit do it. `.pre-commit-config.yaml` wires the same gates into git hooks — whitespace/file-ending hygiene, YAML/JSON/TOML validation, large-file rejection (`--maxkb=500`), `debug-statements`, plus pinned black (24.4.2), isort (5.13.2), flake8 (7.1.0), and mypy (v1.10.0). After editing it, run `pre-commit run --all-files`.

> **Tip:** Type hints are **required** on all public functions and methods, docstrings follow **Google style** with `Parameters`, `Returns`, `Raises`, and `Example` sections, and line length is **120 characters**. The full prose rules live in the [style guide](style-guide.md).

---

## Continuous integration

Two workflows in `.github/workflows/` guard every change:

**`quality.yml`** — runs on pushes to `main`/`master` and on all pull requests:

| Job | What it does |
|---|---|
| `quality` | Matrix over Python 3.9–3.13 on ubuntu-24.04 (3.9 has no ubuntu-26.04 builds); installs `-e ".[quality]"`; runs `pytest -q`; then re-runs the resumable streaming contracts (`test_streaming_session_round10.py`, `test_cli_round10.py`, `test_server_streaming_round10.py`) |
| `lint` | Python 3.12; `flake8 src tests`, `mypy src`, `black --check src tests --line-length=120` |
| `packaging` | Python 3.12; `python -m build`, `twine check dist/*`, then `pytest tests/test_installed_smoke.py -q` against the fresh artifacts |

**`release.yml`** — the publish pipeline, described in [the release process](#the-release-process) below.

**Dependabot** (`.github/dependabot.yml`) opens weekly grouped update PRs for both the `github-actions` ecosystem and `pip` dependencies.

---

## Adding a new processor

Processors are the smallest unit of transformation. The real mechanism has four moving parts: the class, the export, the stage wiring, and the tests.

### 1. Create the processor class

Add `src/aranorm/processors/<feature>_processor.py`. Subclass `TextProcessor` from `aranorm/processors/_base.py`, set a unique `name`, and implement `transform()`. `TextProcessor.process()` already validates input via `validate_text()` and records your step name into the `ProcessorContext`, so **never** override `process()` for ordinary cases.

```python
"""Emoticon-to-word conversion."""

from aranorm.processors._base import TextProcessor


class EmoticonProcessor(TextProcessor):
    """Convert common emoticons to Arabic sentiment words."""

    name = "convert_emoticons"

    def transform(self, text: str) -> str:
        """Replace :-) / :-( with sentiment words."""
        return text.replace(":-)", " سعيد").replace(":-(", " حزين")
```

For pure regex substitutions, `RegexProcessor` is even shorter — set class attributes `pattern` (a compiled `re.Pattern`) and `replacement`, and inherit the `transform()` implementation.

### 2. Export it

Add the import and the `__all__` entry in `src/aranorm/processors/__init__.py`. The flake8 `F401` per-file ignore makes these "unused" re-export imports legal.

### 3. Wire it into a stage

Processors only run when a stage composes them. For an orthographic processor, add a branch to `OrthographicNormalizer._build_processors()` in `src/aranorm/stages/normalizer.py`:

```python
if self.config.convert_emoticons:
    processors.append(EmoticonProcessor())
```

For a cleaning processor, the equivalent lives in `stages/cleaner.py` (`ContentCleaner`). If the processor needs a new toggle, add the boolean field to `PipelineConfig` in `src/aranorm/core/config.py` **and** extend the three places that enumerate fields:

1. the dataclass field definition,
2. `to_dict()` (so configs round-trip through JSON),
3. the `boolean_keys` set inside `merge()` (so `PipelineConfig.merge()` treats it as an explicit override).

`PipelineConfig.from_dict()` rejects unknown keys, so forgetting `to_dict()` makes the config non-round-trippable and will fail the config contract tests.

### 4. Test it

Extend `tests/test_processors.py` — plain asserts plus `@pytest.mark.parametrize`, importing shared cases from `tests/fixtures/sample_texts.py`:

```python
@pytest.mark.parametrize(
    ("source", "expected"),
    [("فزت :-)", "فزت  سعيد"), ("خسرت :-(", "خسرت  حزين")],
)
def test_emoticon_processor(source, expected):
    assert EmoticonProcessor().process(source) == expected
```

Then run `make verify` and add a `CHANGELOG.md` entry. Full conventions are in the [Testing guide](testing.md).

> **Tip:** If the processor should be distributable as an **external plugin** instead of core code, the same `TextProcessor` base applies — expose the class under the `aranorm.processors` entry-point group in your own `pyproject.toml`, and `ProcessorRegistry.discover()` (or `aranorm plugins --strict`) picks it up. See [Processors](processors.md).

---

## Adding a new analyzer

Analyzers live in `src/aranorm/analysis/` and follow one uniform shape — a module with a dataclass result type plus a module-level `analyze_*` function. `analyzer.py` + `result dataclass` + `__init__` export + CLI wiring.

### 1. Write the module

Create `src/aranorm/analysis/<name>_analyzer.py` following the family pattern (see `filler_analyzer.py` or `coherence_score.py` for reference): a dataclass result exposing `to_dict()` / `to_json()`, plus a module-level `analyze_<feature>(text)` function. The family contract is **deterministic, dependency-free, dataclass results with JSON-compatible APIs**.

```python
"""Arabic <feature> analysis."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Dict


@dataclass
class FeatureResult:
    """Result of <feature> analysis."""

    score: float
    label: str

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON-compatible representation."""
        return {"score": self.score, "label": self.label}

    def to_json(self) -> str:
        """Serialize the report to a JSON string."""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)


def analyze_feature(text: str) -> FeatureResult:
    """Analyze <feature> in *text* deterministically."""
    ...
```

### 2. Export from the package

Add the analyzer class, its result dataclass(es), and the `analyze_*` function to `src/aranorm/analysis/__init__.py` imports and `__all__`.

### 3. Wire the CLI

Follow the three-step recipe in [adding a new CLI command](#adding-a-new-cli-command) below — every analyzer ships with a matching `aranorm <command>` sub-command (e.g. `fillers`, `coherence`, `rhythm`).

### 4. Test and document

Unit tests assert on the result fields and the label bands; CLI tests run `main(["<command>", ...])` through `capsys`. Update `CHANGELOG.md`. If the analyzer contributes to `QualityScoreAnalyzer` or the `AnalysisProfiler` axes, extend those compositions too — the CHANGELOG for 1.15.0 shows what such an integration looks like.

---

## Adding a new CLI command

The CLI is a single module, `src/aranorm/cli.py`, with a strict three-part pattern: a handler function, a subparser registration, and a dispatch entry.

### 1. Write the handler

Handlers are named `_cmd_<name>`, take the parsed `argparse.Namespace`, and return an exit code. Heavy imports happen **inside** the handler so `aranorm version` stays instant:

```python
def _cmd_greet(args: argparse.Namespace) -> int:
    """Handle the ``greet`` sub-command."""
    from aranorm import ArabicNormalizationPipeline

    result = ArabicNormalizationPipeline().process(args.text)
    if args.json:
        print(json.dumps({"greeting": result.normalized_text}, ensure_ascii=False))
    else:
        print(result.normalized_text)
    return 0
```

Exit-code conventions used across the CLI: `0` success, `1` expected error (bad file, bad arguments), `2` partial failure (e.g. items failed after retries), `130` on `KeyboardInterrupt` (handled centrally in `main()`).

### 2. Register the subparser

In `_build_parser()`, next to the existing commands, add:

```python
# ── greet ────────────────────────────────────────────────────────────
p_greet = sub.add_parser("greet", help="Greet after normalizing text")
p_greet.add_argument("text", help="Text to greet with")
p_greet.add_argument("--json", action="store_true", default=False)
```

Every command supports `--json` for machine-readable output — keep the convention.

### 3. Add the dispatch entry

`main()` dispatches through the `_handlers` dict at the bottom of `cli.py`:

```python
_handlers = {
    ...
    "greet": _cmd_greet,
}
```

### 4. Test it

CLI tests call `main()` directly and capture stdout — copy the pattern from `tests/test_cli.py`:

```python
from aranorm.cli import main


class TestCLIGreet:
    def test_greet_json_output(self, capsys) -> None:
        rc = main(["greet", "أهلاً", "--json"])
        assert rc == 0
        out = capsys.readouterr().out
        assert "greeting" in out
```

The complete command reference is in the [CLI guide](cli.md).

---

## Adding a new stop-word list

Stop-word data lives in `src/aranorm/data/stopwords/` as plain text files — one word per line, blank lines ignored, `#`-prefixed lines treated as comments (see `_read_txt()` in the registry).

### 1. Add the data file

Create `src/aranorm/data/stopwords/<code>.txt`:

```
# Sudanese Arabic (Sudani) stop words
أنا
إنت
شديد
```

No packaging change is needed: `[tool.setuptools.package-data]` already ships `data/stopwords/*.txt` and `data/stopwords/domains/*.txt` in the wheel.

### 2. Register the dialect code (for dialect lists)

Two edits wire a *dialect* list into the engine:

1. `src/aranorm/core/stop_words_registry.py` — add the entry to `_DIALECT_FILE_MAP`:

   ```python
   _DIALECT_FILE_MAP: Dict[str, str] = {
       ...
       "SDN": "sdn.txt",
   }
   ```

   The registry lazy-loads the file into its own Trie on first access, and `get_stats()` automatically reports the new list (it iterates `_DIALECT_FILE_MAP`).

2. `src/aranorm/core/stop_words_config.py` — extend `valid_dialects` in `StopWordsConfig.__post_init__()` (currently `{"EGY", "GLF", "LEV", "IRQ", "NOR", "TUN", "YEM", "MSA"}`) so `dialect_aware` scopes accept the code.

For a non-dialect *category* list (like `filler.txt` or `internet.txt`), follow the existing pattern instead: add a lazy loader method (`_load_numbers()` is the smallest example), a branch in `get_words()` for the new scope name, and an entry in `get_stats()`.

### 3. Verify and test

```bash
aranorm info   # the stop-words table now includes your list
```

Add lookups to `tests/test_stop_words/test_registry.py` (it has a module-scoped `registry` fixture):

```python
def test_is_stop_dialect_sdn(registry: StopWordsRegistry) -> None:
    assert registry.is_stop("أنا", dialect="SDN") is True
```

Update [Stop words](stopwords.md) and `CHANGELOG.md`. Domain lists (`data/stopwords/domains/`) are loaded by `DomainStopProcessor` and validated against its supported-domain set — extend that set when adding a domain file.

---

## The release process

Releases are fully automated via GitHub Actions: pushing a version tag builds the artifacts, verifies them, publishes them to PyPI with a **project-scoped API token stored as a GitHub Actions secret**, and creates the GitHub Release with the artifacts attached.

### Where the version lives

The version string `1.16.2` appears in **two places that must stay in sync**:

| File | What holds the version |
|---|---|
| `pyproject.toml` | `version = "1.16.2"` under `[project]` — the packaging source of truth |
| `src/aranorm/__init__.py` | `__version__ = "1.16.2"` — what `aranorm version` prints |

The installed-artifact smoke test does not hard-code the version: it asserts the probe output is a valid `X.Y.Z` string and that the pipeline contract holds inside the freshly built wheel and sdist, so the same test keeps working at every bump while still failing on any malformed version.

### CHANGELOG discipline

`CHANGELOG.md` follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) with [SemVer](https://semver.org/spec/v2.0.0.html) headings like `## [1.16.2] — 2026-11-28` and `### Added / Changed / Fixed` subsections. Every PR adds its entry to the top unreleased section during development; at release time the section gets its version number and date. Breaking changes require a deprecation notice and a major bump.

### Local pre-flight

```bash
make verify          # format-check + lint + type-check + full test suite
make check-package   # python -m build + twine check dist/*
make installed-smoke # build in a temp dir; install wheel AND sdist; probe both
```

### The automated pipeline (`.github/workflows/release.yml`)

Trigger: push a version tag (`git tag v1.16.2 && git push origin v1.16.2`) or a manual `workflow_dispatch` run (which builds and verifies but never publishes).

```
tag push v*.*.*  (or workflow_dispatch — builds but never publishes)
      ▼
  build            Python 3.12, checkout with persist-credentials: false
                   python -m build → twine check dist/* → upload dist/ artifact
      ▼
  verify-artifacts downloads the dists, installs build + -e ".[quality]",
                   runs pytest tests/test_installed_smoke.py -q (installs the
                   wheel AND the sdist in isolation, probes public API + version)
      ▼  (only for tag pushes)
  publish-to-pypi   environment "pypi",
                   pypa/gh-action-pypi-publish@release/v1 with the
                   PYPI_API_TOKEN repository secret (user __token__)
      ▼  (only for tag pushes)
  github-release    permissions contents: write, softprops/action-gh-release@v3
                   with dist/* attached, generate-release-notes: true
```

Publishing is doubly gated: the `publish-to-pypi` job only runs `if: startsWith(github.ref, 'refs/tags/')` **and** only after `verify-artifacts` has passed — a broken wheel can never reach PyPI.

**One-time maintainer setup**: store the PyPI API token as the repository secret `PYPI_API_TOKEN` (Settings → Secrets and variables → Actions → New repository secret). The `pypi` environment already exists; it can optionally require manual approval as an extra release gate, and the token is rotated from the same settings page whenever needed.

### The full release checklist

1. Update the version in **both** files listed above.
2. Finalize the `CHANGELOG.md` section (version + date).
3. Merge to `main`; wait for the `Quality` workflow to pass on all five Python versions.
4. Tag and push: `git tag vX.Y.Z && git push origin vX.Y.Z`.
5. Watch the `Release` workflow: build → verify → publish → GitHub Release.
6. Confirm the new version on <https://pypi.org/p/aranorm>.
---

## Pull request & contribution flow

The complete rules live in [CONTRIBUTING.md](../CONTRIBUTING.md); the short version:

1. **Branch** from `main` using a conventional prefix: `feat/`, `fix/`, `docs/`, `refactor/`, `perf/`, `test/`, `chore/`.
2. **Change** code with atomic, descriptive commits. Every code path you touch gets tests; every public thing gets a Google-style docstring with at least one `Example`.
3. **Changelog**: add an entry under the unreleased section.
4. **Gate**: `make verify` must pass locally — the PR template's checklist asks for exactly this plus updated docs.
5. **Open the PR** against `main` in `Alqudimi/AraNorm`, fill in the bilingual template (description, change type, checklist, references), and let CI confirm.
6. **Review**: a maintainer reviews; PRs adding processors, analyzers, or integrations must include unit tests with ≥ 90% coverage on the new code.

Bugs and features go through the GitHub issue templates (`bug_report.md` asks for `aranorm version`, Python version, and a minimal reproducible example; `feature_request.md` asks for the use-case before the implementation). Security issues follow a different, private path — see the [Security & hardening guide](security.md).

Related guides: [Testing](testing.md) for the suite's conventions, [Architecture](architecture.md) for how the layers fit together, and [Troubleshooting](troubleshooting.md) when something misbehaves.
