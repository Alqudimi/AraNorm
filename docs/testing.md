# Testing Guide

AraNorm's test suite is the safety net under every change: **2,312 collected tests across 112 test files**, covering unit behavior, cross-surface contracts, property-based invariants, CLI round-trips, HTTP contracts, resumable streaming, packaging smoke checks, and security regressions. A full run takes about **50 seconds** on a laptop.

This guide explains how the suite is organized, how to run exactly the slice you need, and how to write tests that match the repository's conventions.

---

## Table of contents

1. [Suite at a glance](#suite-at-a-glance)
2. [How the suite is organized](#how-the-suite-is-organized)
3. [Running tests](#running-tests)
4. [Test configuration](#test-configuration)
5. [Fixtures and shared data](#fixtures-and-shared-data)
6. [Property-based testing with Hypothesis](#property-based-testing-with-hypothesis)
7. [Optional-dependency tests](#optional-dependency-tests)
8. [Writing new tests](#writing-new-tests)
9. [Coverage](#coverage)
10. [The installed-smoke test](#the-installed-smoke-test)
11. [Tests in CI](#tests-in-ci)

---

## Suite at a glance

| Metric | Value |
|---|---|
| Collected tests | 2,312 |
| Test files | 112 (`tests/test_*.py`, 107 top-level + 5 in `tests/test_stop_words/`) |
| Full-suite runtime | ≈ 50 s (`make test-fast`) |
| Property-based engine | Hypothesis (200 examples per invariant by default) |
| Markers | `slow`, `integration` |
| Coverage target | ≥ 90 % on all new code |

## How the suite is organized

File names map to functional areas. Use the prefix to find the suite you need:

| Name pattern (real files) | Area |
|---|---|
| `test_pipeline.py`, `test_pipeline_enhanced.py`, `test_pipeline_introspection.py`, `test_config_contracts.py`, `test_builder_contracts.py` | Core pipeline & configuration |
| `test_registry.py`, `test_registry_resilience.py`, `test_registry_serialization.py` | `ProcessorRegistry`, plugin discovery |
| `test_contracts.py`, `test_result_contracts.py`, `test_runtime_contracts.py`, `test_operational_serialization.py`, `test_metrics*.py` | Cross-surface contracts & operational telemetry |
| `test_processors.py`, `test_new_processors.py`, `test_stages.py`, `test_morphological_stop_processor.py`, `test_phrase_stop_processor.py` | Individual processors and stage composition |
| `test_stop_words/` (5 files: `test_registry.py`, `test_processor.py`, `test_dialect.py`, `test_context_aware.py`, `test_integrations.py`) | Stop-word engine |
| `test_analysis.py`, `test_quality_score.py`, `test_spelling_report.py`, `test_summarizer.py`, `test_batch_analysis.py` | Analysis toolkit |
| `test_cli.py`, `test_cli_commands.py`, `test_cli_round6.py` … `test_cli_round10.py`, `test_cli_handlers_r18.py` … `test_cli_handlers_r22.py`, `test_cli_operational.py`, `test_wp2_cli.py` | CLI (one suite per feature round) |
| `test_streaming.py`, `test_streaming_session_round10.py`, `test_streaming_session_round11.py`, `test_streaming_primitives_round11.py`, `test_server_streaming_round10.py` | Resumable streaming |
| `test_server_contracts.py`, `test_coverage_round15_p0*_server.py`, `test_coverage_round15_p0c_serve.py` | HTTP server & `serve` CLI |
| `test_cancellation_contracts.py`, `test_async_contracts.py`, `test_cache_concurrency.py`, `test_batch_failure_policies.py`, `test_batch_retry_contracts.py`, `test_round7_retry_policy.py` | Concurrency, cancellation, batch policies |
| `test_plugin_installation_round8.py`, `test_optional_dependency_contracts.py`, `test_integration_matrix.py` | Plugins & optional integrations |
| `test_coverage_round12…17_*.py`, `test_round18…24_features.py`, `test_coverage_gaps.py`, `test_hardening.py`, `test_new_features.py` | Coverage rounds and feature hardening |
| `test_security_hardening.py`, `test_round5_security.py` | Security & resource boundaries |
| `test_property_based.py` | Hypothesis invariants |
| `test_installed_smoke.py`, `test_public_api_exports.py` | Packaging & public API surface |

The "round" numbering (`round5` … `round24`) reflects the project's incremental hardening history: each release round grew the suite alongside the feature it shipped. New features extend the matching existing suite rather than starting a new one wherever possible.

## Running tests

```bash
# Everything, quiet — the fastest full feedback loop (~50 s)
make test-fast               # python -m pytest tests -q

# Everything, verbose (shows each test name)
make test                     # python -m pytest tests -v

# A single file
python -m pytest tests/test_processors.py -v

# A single test by name
python -m pytest tests/test_processors.py::test_alef_processor_normalizes_all_variants

# By keyword (matches test names, including parametrized cases)
python -m pytest tests/ -k "tatweel"

# Re-run only what failed last time
python -m pytest --lf

# Re-run failures first, then the rest of the suite
python -m pytest --ff

# Skip the slow packaging tests
python -m pytest -m "not slow"

# Only integration-marked tests
python -m pytest -m integration
```

Expected runtimes: a single processor/analysis file completes in well under a second; the whole suite in roughly 50 seconds on a modern laptop (CI reports similar times per Python version). The two slowest citizens are the property-based file and the installed-smoke test, which builds a wheel and an sdist — that is why it carries both the `slow` and `integration` markers.

Targeted contract suites also have Makefile shortcuts: `make server-contracts`, `make streaming-contracts`, `make plugin-contracts`, and `make installed-smoke`.

### Tips for faster feedback loops

```bash
# Stop at the first failure — ideal while iterating on one bug
python -m pytest tests/test_processors.py -x

# Drop into the debugger on failure (no ipdb needed)
python -m pytest tests/test_pipeline.py --pdb

# Show captured output (print/log lines) for failing tests only
python -m pytest tests/test_cli.py -ra --tb=short

# Deselect the two heavyweights while working on core behavior
python -m pytest -m "not slow" --deselect tests/test_property_based.py
```

Hypothesis remembers failing examples in its local database (`.hypothesis/`), so a property that failed once is re-tested first on the next run — delete the directory only when you are certain a failure was environmental.

## Test configuration

pytest reads `pyproject.toml` under `[tool.pytest.ini_options]`:

```ini
testpaths = ["tests"]
addopts = "-ra --strict-markers"
markers = [
    "slow: marks tests as slow (deselect with -m 'not slow')",
    "integration: marks tests requiring optional dependencies",
]
```

`--strict-markers` means a typo like `@pytest.mark.sloww` is an error, not a silently ignored decorator — only `slow` and `integration` are registered. Coverage lives in the same file under `[tool.coverage.*]` (see [Coverage](#coverage)).

## Fixtures and shared data

The suite deliberately keeps pytest fixtures scarce and puts reusable *data* in one module: `tests/fixtures/sample_texts.py`. Import the constants you need (the `tests` directory is a package, so `from tests.fixtures.sample_texts import …` works from anywhere in the suite):

| Constant | Provides |
|---|---|
| `ALEF_VARIANTS` | `(source, expected)` pairs for alef unification (أحمد→احمد, آمن→امن, ٱلله→الله …) |
| `HAMZA_VARIANTS` | Hamza-seat pairs (سؤال→سءال, شيئ→شيء …) |
| `DIACRITICS_CASES` | Fully vocalized → bare text (مَرْحَبًا→مرحبا) |
| `TATWEEL_CASES` | Kashida-stretched → clean (مـرحـبـا→مرحبا) |
| `DIGIT_CASES` | Arabic-Indic/Extended digits → Western (١٢٣→123, ۱۲۳→123) |
| `LIGATURE_CASES` | Presentation-form ligatures → decomposed (ﻻ→لا, ﻷ→لأ) |
| `TAA_MARBUTA_CASES` | ة→ه pairs (مدرسة→مدرسه) |
| `ALEF_MAQSURA_CASES` | ى→ي pairs (على→علي) |
| `REPEATED_CHARS_CASES` | Elongation collapse (يااااا→ياا) |
| `URL_CASES`, `EMAIL_CASES`, `MENTION_CASES`, `HASHTAG_CASES`, `HTML_CASES`, `EMOJI_CASES` | Content-cleaning pairs |
| `DIALECT_MARKERS` | `{"EGY": [...], "GLF": [...], "LEV": [...], "TUN": [...], "NOR": [...]}` marker sentences |
| `ARABIZI_SAMPLES` | Latin-script Arabic strings ("7abibi shloanak el yom" …) |
| `PIPELINE_CASES` | End-to-end dicts with `input`, `has_no_url`, `has_no_emoji`, `dialect` expectations |
| `EDGE_CASES` | Empty string, whitespace-only, 1000-char run, multiline, tabs, punctuation-only, laughter strings |
| `BATCH_100`, `BATCH_1000` | 100 / 1,000 mixed Arabic + English texts for batch APIs |

Real pytest fixtures in the suite:

- **`_isolate_optional_modules`** (`tests/conftest.py`) — an *autouse*, function-scoped fixture that deletes `nltk`, `nltk.corpus`, `spacy`, `pandas`, `datasets`, `camel_tools`, `camel_tools.dialectid`, and `transformers` from `sys.modules` before every test. This keeps the fake optional-dependency modules injected by coverage tests from leaking into other suites.
- **`registry`** (`tests/test_stop_words/test_registry.py`) — a module-scoped `StopWordsRegistry` shared by that file's lookups.

## Property-based testing with Hypothesis

`tests/test_property_based.py` asserts invariants that must hold for **any** input, not just hand-picked examples. Two strategies generate the inputs:

```python
_arabic_codepoints = st.text(
    st.sampled_from("أإآاؤئءىةبتثجحخدذرزسشصضطظعغفقكهلمنوي"),
    min_size=0, max_size=12,
)

_whitespace_junk = st.text(
    st.sampled_from(" \t\n\r\u00a0\u2002\u2003\u3000"),
    min_size=0, max_size=6,
)
```

Each invariant runs 200 generated examples (`@settings(max_examples=200, deadline=None)`):

| Invariant | Statement |
|---|---|
| Idempotence | `process(process(x).normalized_text) == process(x).normalized_text` |
| Whitespace squeezed | no `\s{2,}` run survives normalization, even with junk padding around the text |
| Latin/punctuation preserved | pure Latin + punctuation input keeps the same characters in the same order (spacing aside) |
| Dialect robust under junk | the detected dialect is identical with or without whitespace junk around the text |
| Empty input | `""` normalizes to `""` and reports dialect `"UNK"` |

When one of these fails, Hypothesis shrinks the counterexample to the minimal string that breaks the invariant — save that string as a regression case in a normal unit test.

## Optional-dependency tests

AraNorm's core has zero dependencies, and the suite must keep it honest about that. `tests/test_optional_dependency_contracts.py` verifies that each integration adapter fails with a **descriptive** `IntegrationUnavailableError` when its library is missing, using `monkeypatch` to plant a `None` sentinel in `sys.modules`:

```python
def test_pandas_adapter_reports_missing_dependency(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "pandas", None)

    with pytest.raises(IntegrationUnavailableError, match="pandas is not installed"):
        PandasNormalizer()
```

The same technique covers `HuggingFaceNormalizer` (datasets), `SpacyStopWordsAdapter` (spaCy), and `NLTKStopWordsAdapter` (NLTK). Two supporting mechanisms:

- The autouse `_isolate_optional_modules` conftest fixture guarantees a clean `sys.modules` between tests (see above).
- `test_integration_matrix.py` skips environment-dependent cases when the real library is present — e.g. its pandas absence test reports `importlib resolves the real pandas even when sys.modules holds a None sentinel`.

> **Tip:** when a test behaves differently on your machine than in CI, check whether you have `pandas`/`spacy`/`nltk`/`camel_tools`/`transformers` installed locally — CI installs only the `quality` extra, so absence-path tests run there but may skip or fail locally.

## Writing new tests

Conventions that keep the suite consistent:

**Naming.** Files are `test_<area>.py` (or `test_<area>_round<N>.py` when they belong to a feature round); functions are `test_<unit>_<behavior>`; CLI tests group into `class TestCLI<Command>`. Add new cases to the existing area file where one exists.

**AAA structure.** Tests read as Arrange–Act–Assert, usually collapsing arrange into the call itself:

```python
def test_hamza_processor_preserves_standalone_hamza():
    assert HamzaProcessor().process("سؤال شيئ") == "سءال شيئ"
```

**Parametrize for case tables.** Inline literal lists for small sets, shared constants from `tests/fixtures/sample_texts.py` for bigger ones — both patterns come straight from `test_processors.py`:

```python
@pytest.mark.parametrize(
    ("processor", "source", "expected"),
    [
        (TaaMarbutaProcessor(), "مدرسة", "مدرسه"),
        (AlefMaqsuraProcessor(), "على", "علي"),
        (DiacriticsProcessor(), "مَرْحَبًا", "مرحبا"),
    ],
)
def test_basic_processors(processor, source, expected):
    assert processor.process(source) == expected


@pytest.mark.parametrize("source,expected", TATWEEL_CASES)
def test_tatweel_processor(source, expected):
    assert TatweelProcessor().process(source) == expected
```

**Error-path tests** assert on the exception *type* and a `match` fragment of the message:

```python
def test_pipeline_rejects_oversized_and_null_byte_inputs() -> None:
    pipeline = _limited_pipeline()
    with pytest.raises(InvalidTextError, match="exceeds maximum"):
        pipeline.process("أ" * 33)
```

**Type hints** — newer suites annotate test functions (`def test_x(...) -> None:`) and fixture parameters; follow that style in new files.

**CLI tests** call `main()` directly and capture output through pytest's `capsys`:

```python
from aranorm.cli import main

def test_info_runs_successfully(capsys) -> None:
    rc = main(["info"])
    assert rc == 0
    assert "AraNorm" in capsys.readouterr().out
```

**Security tests** live in `test_security_hardening.py` / `test_round5_security.py` and double as executable specifications of the limits — see the [Security & hardening guide](security.md).

## Coverage

```bash
make test-cov
# python -m pytest tests --cov=src --cov-report=term-missing -q

# Or with the HTML report for click-through navigation:
python -m pytest tests --cov=src --cov-report=html
```

Coverage is configured in `pyproject.toml`:

```ini
[tool.coverage.run]
source = ["src/aranorm"]
omit = ["src/aranorm/models/*", "src/aranorm/integrations/*"]
branch = true

[tool.coverage.report]
show_missing = true
exclude_lines = [
    "pragma: no cover",
    "if TYPE_CHECKING:",
    "@abstractmethod",
    "raise NotImplementedError",
    "if __name__ == .__main__.:",
]
```

The philosophy: **branch coverage** on the shipped core, with the optional-dependency adapters (`models/`, `integrations/`) omitted because they only execute with third-party libraries installed. The contribution bar is ≥ 90 % coverage on all *new* code, and the repository's history of `test_coverage_round12…17` files shows gaps being burned down in dedicated rounds rather than left to rot.

## The installed-smoke test

`tests/test_installed_smoke.py` is the packaging tripwire — and the reason a version bump can never be half-applied. Marked `@pytest.mark.slow` and `@pytest.mark.integration`, it:

1. Builds a **wheel and an sdist** with `python -m build --no-isolation` into a temporary directory, outside the source tree.
2. Installs each artifact into an isolated target directory with `pip install --no-deps --no-index --no-build-isolation --target …`.
3. Runs a probe script against each install (with `PYTHONPATH` pointing only at the installed target) that exercises the public API: `ArabicNormalizationPipeline.from_preset("light")`, `PipelineRuntime()`, `process_batch_retry`, and `describe_operational()`'s `config_fingerprint` key.
4. Asserts the probe's `version` field matches the semver shape
   (`\d+\.\d+\.\d+`) — the probe prints `aranorm.__version__` from the
   installed artifact, so a half-applied version bump (or a stale build)
   is caught here rather than on PyPI.

That last assertion is the crucial one for releases: the version string is asserted in **`tests/test_installed_smoke.py` itself**, so bumping `pyproject.toml` and `src/aranorm/__init__.py` without touching this file fails the suite — see the [Developer Guide](development.md#the-release-process). Run it in isolation with:

```bash
make installed-smoke    # python -m pytest tests/test_installed_smoke.py -q
```

## Tests in CI

The `Quality` workflow (`.github/workflows/quality.yml`) runs on every push and pull request:

- **quality job** — a matrix over Python 3.9 / 3.10 / 3.11 / 3.12 / 3.13, installing `-e ".[quality]"`, running the full suite with `pytest -q`, then re-running the resumable streaming contracts (`test_streaming_session_round10.py`, `test_cli_round10.py`, `test_server_streaming_round10.py`).
- **packaging job** — builds the distribution, validates it with `twine check`, and runs `tests/test_installed_smoke.py` against the fresh artifacts.

The `Release` workflow re-uses the same installed-smoke gate before anything reaches PyPI — full details in the [Developer Guide](development.md).

Related guides: [Developer Guide](development.md) for the contribution workflow, [Architecture](architecture.md) for what sits under test, and [Troubleshooting](troubleshooting.md) for failures you might hit while running the suite.
