"""End-to-end CLI contracts for portable PipelineSpec operations."""

import io
import json

from aranorm.cli import main


def test_spec_export_to_file_and_validate_json(tmp_path, capsys) -> None:
    path = tmp_path / "pipeline.spec.json"

    assert main(["spec", "export", "--preset", "deep", "--metadata-json", '{"team":"nlp"}', "--output", str(path)]) == 0
    exported_output = capsys.readouterr().out
    assert f"Wrote PipelineSpec to {path}" in exported_output

    assert main(["spec", "validate", str(path), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["valid"] is True
    assert payload["schema_version"] == 1
    assert payload["metadata"] == {"team": "nlp"}


def test_spec_export_stdout_is_valid_json(capsys) -> None:
    assert main(["spec", "export", "--preset", "light"]) == 0

    payload = json.loads(capsys.readouterr().out)
    assert payload["pipeline_class"] == "ArabicNormalizationPipeline"
    assert payload["config"]["preset"] == "light"
    assert len(payload["config_fingerprint"]) == 64


def test_spec_export_json_result_contains_output(tmp_path, capsys) -> None:
    path = tmp_path / "spec.json"

    assert main(["spec", "export", "--output", str(path), "--json"]) == 0

    payload = json.loads(capsys.readouterr().out)
    assert payload["valid"] is True
    assert payload["output"] == str(path)
    assert path.exists()


def test_spec_validate_invalid_file_returns_nonzero(tmp_path, capsys) -> None:
    path = tmp_path / "invalid.json"
    path.write_text('{"schema_version": 99}', encoding="utf-8")

    assert main(["spec", "validate", str(path)]) == 1
    assert "Error: invalid PipelineSpec" in capsys.readouterr().err


def test_spec_requires_subcommand() -> None:
    try:
        main(["spec"])
    except SystemExit as error:
        assert error.code == 2
    else:
        raise AssertionError("argparse should require a spec sub-command")


def test_spec_metadata_must_be_object(capsys) -> None:
    assert main(["spec", "export", "--metadata-json", "[]"]) == 1
    assert "metadata-json" in capsys.readouterr().err


def test_serve_parser_accepts_spec_without_starting_listener(monkeypatch, tmp_path) -> None:
    from aranorm import ArabicNormalizationPipeline, PipelineConfig
    from aranorm import cli

    spec_path = tmp_path / "serve.spec.json"
    ArabicNormalizationPipeline(PipelineConfig(preset="deep")).to_spec().write_file(spec_path)
    observed = {}

    def fake_serve(runtime, **kwargs):
        observed["fingerprint"] = runtime.health().config_fingerprint
        observed["spec_path"] = kwargs["spec_path"]

    monkeypatch.setattr(cli, "_cmd_serve", cli._cmd_serve)
    monkeypatch.setattr("aranorm.server.serve", fake_serve)

    assert cli.main(["serve", "--spec", str(spec_path)]) == 0
    assert observed["spec_path"] == str(spec_path)
    assert (
        observed["fingerprint"]
        == ArabicNormalizationPipeline(PipelineConfig(preset="deep")).configuration_fingerprint()
    )


def test_serve_rejects_config_and_spec_together(capsys) -> None:
    from aranorm import cli

    assert cli.main(["serve", "--config", "config.json", "--spec", "spec.json"]) == 1
    assert "mutually exclusive" in capsys.readouterr().err


# ── spec run (since 1.22.0) ──────────────────────────────────────────────────


def _export_spec(tmp_path, capsys, preset="standard"):
    """Export a PipelineSpec file and return its path string (drains stdout)."""
    spec_path = tmp_path / "run.spec.json"
    assert main(["spec", "export", "--preset", preset, "--output", str(spec_path)]) == 0
    capsys.readouterr()  # drain the "Wrote PipelineSpec ..." line
    return str(spec_path)


def test_spec_run_normalizes_text_from_argument(tmp_path, capsys) -> None:
    spec_path = _export_spec(tmp_path, capsys)

    assert main(["spec", "run", spec_path, "شلونك حبيبي؟"]) == 0
    out = capsys.readouterr().out.strip()
    assert out  # non-empty normalized text
    assert "شلونك" in out


def test_spec_run_json_payload_round_trip(tmp_path, capsys) -> None:
    spec_path = _export_spec(tmp_path, capsys, preset="light")

    assert main(["spec", "run", spec_path, "أنا سعيد جداً اليوم", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["ok"] is True
    assert payload["spec"]["file"] == spec_path
    assert payload["spec"]["generation"] >= 1
    assert len(payload["spec"]["config_fingerprint"]) == 64
    assert payload["result"]["original"] == "أنا سعيد جداً اليوم"
    assert payload["result"]["normalized"] == "انا سعيد جدا اليوم"
    assert payload["result"]["dialect"]


def test_spec_run_reads_text_file(tmp_path, capsys) -> None:
    spec_path = _export_spec(tmp_path, capsys)
    text_path = tmp_path / "input.txt"
    text_path.write_text("مرحباً بالعالم", encoding="utf-8")

    assert main(["spec", "run", spec_path, "--text-file", str(text_path)]) == 0
    assert "مرحبا بالعالم" in capsys.readouterr().out


def test_spec_run_reads_text_from_stdin(tmp_path, capsys, monkeypatch) -> None:
    import sys as _sys

    spec_path = _export_spec(tmp_path, capsys)
    monkeypatch.setattr(_sys, "stdin", io.StringIO("أنا سعيد جداً اليوم\n"))

    assert main(["spec", "run", spec_path]) == 0
    assert "انا سعيد جدا اليوم" in capsys.readouterr().out


def test_spec_run_missing_spec_file_returns_one(tmp_path, capsys) -> None:
    missing = tmp_path / "nope.spec.json"

    assert main(["spec", "run", str(missing), "نص"]) == 1
    assert "PipelineSpec" in capsys.readouterr().err


def test_spec_run_without_text_returns_two(tmp_path, capsys, monkeypatch) -> None:
    import sys as _sys

    spec_path = _export_spec(tmp_path, capsys)
    monkeypatch.setattr(_sys, "stdin", io.StringIO(""))

    assert main(["spec", "run", spec_path]) == 2
    assert "spec run needs a text argument" in capsys.readouterr().err


def test_spec_run_text_file_missing_returns_one(tmp_path, capsys) -> None:
    spec_path = _export_spec(tmp_path, capsys)

    assert main(["spec", "run", spec_path, "--text-file", str(tmp_path / "gone.txt")]) == 1
    assert "text file not found" in capsys.readouterr().err


def test_spec_run_inherits_preset_from_spec(tmp_path, capsys) -> None:
    """The runtime fingerprint after ``spec run`` matches the spec's preset."""
    from aranorm import ArabicNormalizationPipeline, PipelineConfig

    deep_path = _export_spec(tmp_path, capsys, preset="deep")
    expected = ArabicNormalizationPipeline(PipelineConfig(preset="deep")).configuration_fingerprint()

    assert main(["spec", "run", deep_path, "شلونك حبيبي؟", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["spec"]["config_fingerprint"] == expected
