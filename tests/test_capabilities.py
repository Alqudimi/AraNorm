"""Contracts for the machine-readable capability manifest (since 1.22.0).

Covers the Python API (``aranorm.capabilities``), the top-level exports, the
``aranorm capabilities`` CLI command, and drift-prevention: the curated
manifest content must stay exactly in sync with the real library surface
(CLI commands, presets, stages, one-shot functions, exception types).
"""

import argparse
import json

import aranorm
from aranorm.capabilities import MANIFEST_SCHEMA_VERSION, CapabilitiesManifest, capabilities
from aranorm.cli import _build_parser, main

# ── Python API ────────────────────────────────────────────────────────────────


def test_manifest_schema_version_is_stable() -> None:
    assert MANIFEST_SCHEMA_VERSION == "1.0"


def test_capabilities_returns_manifest() -> None:
    manifest = capabilities()
    assert isinstance(manifest, CapabilitiesManifest)


def test_manifest_to_dict_is_json_serializable() -> None:
    payload = capabilities().to_dict()
    round_tripped = json.loads(json.dumps(payload, ensure_ascii=False))
    assert round_tripped == payload


def test_manifest_is_deterministic() -> None:
    assert capabilities().to_dict() == capabilities().to_dict()


def test_manifest_top_level_keys() -> None:
    payload = capabilities().to_dict()
    assert set(payload) == {
        "manifest_schema_version",
        "library",
        "install",
        "counts",
        "cli",
        "one_shot_analysis",
        "pipeline_stages",
        "presets",
        "lemmatization",
        "stemming",
        "transliteration",
        "extraction",
        "redaction",
        "tokenization",
        "summarization",
        "insights",
        "dialect_id",
        "assessment",
        "wordplay",
        "understanding",
        "style",
        "rhetoric",
        "lexis",
        "discourse",
        "signals",
        "textmetrics",
        "textanalysis",
        "reporting",
        "chunking",
        "corpus",
        "cluster",
        "topics",
        "timeline",
        "corpus_sentiment",
        "corpus_emotions",
        "corpus_entities",
        "corpus_readability",
        "corpus_dialects",
        "corpus_style",
        "corpus_keywords",
        "corpus_complexity",
        "corpus_quality",
        "corpus_summarize",
        "corpus_spelling",
        "corpus_fillers",
        "corpus_loanwords",
        "corpus_roots",
        "corpus_idioms",
        "corpus_dates",
        "corpus_figurative",
        "corpus_numbers",
        "corpus_pronouns",
        "corpus_rhythm",
        "corpus_quotations",
        "ngrams",
        "batch",
        "dedupe",
        "search",
        "exceptions",
        "ai",
    }


def test_library_section_facts() -> None:
    library = capabilities().library
    assert library["name"] == "AraNorm"
    assert library["version"] == aranorm.__version__
    assert library["license"] == "MIT"
    assert library["python_requires"] == ">=3.9"
    # Exact PyPI path — /project/aranorm/ (a bare /pypi/ path would 404).
    assert library["pypi"] == "https://pypi.org/project/aranorm/"
    assert library["homepage"] == "https://github.com/Alqudimi/AraNorm"


def test_counts_match_the_installed_package() -> None:
    from aranorm import exceptions as aranorm_exceptions

    counts = capabilities().counts
    assert counts["public_exports"] == len(aranorm.__all__)
    assert counts["one_shot_analysis_functions"] == len([name for name in dir(aranorm) if name.startswith("analyze_")])
    assert counts["analysis_toolkit_names"] == len(aranorm.analysis.__all__)
    assert counts["exception_types"] == len(aranorm_exceptions.__all__)
    assert counts["presets"] == 4
    assert counts["pipeline_stages"] == 6
    assert counts["cli_commands"] == 90


def test_cli_drift_prevention_manifest_covers_every_command() -> None:
    """The curated manifest must name exactly the CLI commands the parser builds."""
    from aranorm.capabilities import _CLI_COMMAND_SUMMARIES

    parser = _build_parser()
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction) and action.dest == "command":
            assert set(_CLI_COMMAND_SUMMARIES) == set(action.choices.keys())
            break
    else:  # pragma: no cover — the parser always defines the command group
        raise AssertionError("CLI parser has no 'command' sub-parser group")


def test_preset_drift_prevention_matches_preset_enum() -> None:
    from aranorm.capabilities import _PRESET_DESCRIPTIONS

    assert set(_PRESET_DESCRIPTIONS) == {preset.value for preset in aranorm.Preset}


def test_pipeline_stages_resolve_in_stages_module() -> None:
    from aranorm import stages
    from aranorm.capabilities import _PIPELINE_STAGES

    manifest = capabilities()
    stage_names = [stage.name for stage in manifest.pipeline_stages]
    assert stage_names == [name for name, _ in _PIPELINE_STAGES]
    for stage in manifest.pipeline_stages:
        assert stage.summary
        assert getattr(stages, stage.class_name) is not None


def test_every_cli_entry_has_a_summary() -> None:
    manifest = capabilities()
    assert len(manifest.cli) == manifest.counts["cli_commands"]
    for entry in manifest.cli:
        assert entry.name
        assert entry.summary


def test_every_one_shot_entry_names_an_analyze_function() -> None:
    manifest = capabilities()
    assert len(manifest.one_shot_analysis) == 33
    for entry in manifest.one_shot_analysis:
        assert entry.name.startswith("analyze_")
        assert callable(getattr(aranorm, entry.name))
        assert entry.summary


def test_backends_sections_reflect_availability() -> None:
    manifest = capabilities()
    assert manifest.lemmatization["default_backend"] == "builtin"
    assert manifest.stemming["default_backend"] == "builtin"
    assert manifest.lemmatization["available_backends"] == aranorm.available_lemmatizers()
    assert manifest.stemming["available_backends"] == aranorm.available_stemmers()
    assert manifest.counts["lemmatization_backends_available"] == sum(
        1 for ok in manifest.lemmatization["available_backends"].values() if ok
    )
    assert manifest.counts["stemming_backends_available"] == sum(
        1 for ok in manifest.stemming["available_backends"].values() if ok
    )


def test_exceptions_list_matches_module_exports() -> None:
    from aranorm import exceptions as aranorm_exceptions

    manifest = capabilities()
    assert tuple(manifest.exceptions) == tuple(sorted(aranorm_exceptions.__all__))


def test_ai_resources_use_exact_urls() -> None:
    ai = capabilities().ai
    assert ai["llms_txt"].endswith("/blob/main/llms.txt")
    assert ai["llms_full_txt"].endswith("/blob/main/llms-full.txt")
    assert ai["ai_assistants_guide"].endswith("/docs/ai-assistants.md")
    assert ai["faq"].endswith("/docs/FAQ.md")
    assert "import aranorm" in ai["quick_start_code"]


# ── Top-level exports ─────────────────────────────────────────────────────────


def test_top_level_exports() -> None:
    assert aranorm.capabilities is capabilities
    assert aranorm.CapabilitiesManifest is CapabilitiesManifest
    assert aranorm.MANIFEST_SCHEMA_VERSION == MANIFEST_SCHEMA_VERSION
    for name in ("capabilities", "CapabilitiesManifest", "MANIFEST_SCHEMA_VERSION"):
        assert name in aranorm.__all__


# ── CLI ───────────────────────────────────────────────────────────────────────


def test_cli_capabilities_human_output(capsys) -> None:
    assert main(["capabilities"]) == 0
    out = capsys.readouterr().out
    assert f"AraNorm {aranorm.__version__}" in out
    assert "capability manifest" in out
    assert "CLI commands (90)" in out
    assert "One-shot analysis (33)" in out
    assert "capabilities" in out  # the command lists itself


def test_cli_capabilities_json_output(capsys) -> None:
    assert main(["capabilities", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["manifest_schema_version"] == MANIFEST_SCHEMA_VERSION
    assert payload["counts"]["cli_commands"] == 90
    assert len(payload["cli"]) == 90
    assert payload == capabilities().to_dict()


def test_cli_capabilities_is_listed_in_help(capsys) -> None:
    try:
        main(["--help"])
    except SystemExit:
        pass
    out = capsys.readouterr().out
    assert "capabilities" in out
    assert "Machine-readable capability manifest" in out
