"""CLI tests for the ``explain`` sub-command."""

from __future__ import annotations

import json

import pytest

from aranorm.cli import _build_parser, main


def test_help_lists_explain(capsys) -> None:
    with pytest.raises(SystemExit):
        main(["--help"])
    out = capsys.readouterr().out
    assert "explain" in out
    assert "Per-processor before/after trace" in out


def test_explain_is_registered_as_a_top_level_command() -> None:
    parser = _build_parser()
    choices = parser._subparsers._group_actions[0].choices  # noqa: SLF001
    assert "explain" in choices
    assert len(choices) == 54


def test_human_output_shows_the_trace(capsys) -> None:
    assert main(["explain", "مَرْحَبًا  بالعالم"]) == 0
    out = capsys.readouterr().out
    assert "Preset : standard" in out
    assert "Steps  : 15 total" in out
    assert "[cleaner.normalize_whitespace] changed" in out
    assert "[normalizer.normalize_diacritics] changed" in out
    assert "before:" in out
    assert "Final  : مرحبا بالعالم" in out


def test_json_output_is_the_full_payload(capsys) -> None:
    assert main(["explain", "مرحبا  بالعالم", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["preset"] == "standard"
    assert payload["final_text"] == "مرحبا بالعالم"
    assert payload["total_step_count"] == len(payload["steps"])
    assert payload["changed_step_count"] > 0
    names = [step["name"] for step in payload["steps"]]
    assert "normalize_unicode" in names


def test_changed_only_filters_unchanged_steps(capsys) -> None:
    assert main(["explain", "مرحبا  بالعالم", "--changed-only"]) == 0
    out = capsys.readouterr().out
    assert "unchanged" not in out
    assert "changed" in out


def test_preset_option_changes_the_step_count(capsys) -> None:
    assert main(["explain", "مرحبا  بالعالم", "--preset", "light", "--json"]) == 0
    light_payload = json.loads(capsys.readouterr().out)
    assert main(["explain", "مرحبا  بالعالم", "--preset", "deep", "--json"]) == 0
    deep_payload = json.loads(capsys.readouterr().out)
    assert light_payload["preset"] == "light"
    assert deep_payload["preset"] == "deep"
    assert deep_payload["total_step_count"] >= light_payload["total_step_count"]


def test_file_input(tmp_path, capsys) -> None:
    source = tmp_path / "input.txt"
    source.write_text("مَرْحَبًا  بالعالم", encoding="utf-8")
    assert main(["explain", "--file", str(source), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["input_text"] == "مَرْحَبًا  بالعالم"
    assert payload["final_text"] == "مرحبا بالعالم"


def test_missing_file_returns_one(capsys) -> None:
    assert main(["explain", "--file", "no-such-file.txt"]) == 1
    err = capsys.readouterr().err
    assert "file not found" in err


def test_stdin_input(monkeypatch, capsys) -> None:
    import io

    monkeypatch.setattr("sys.stdin", io.StringIO("مَرْحَبًا  بالعالم"))
    assert main(["explain"]) == 0
    out = capsys.readouterr().out
    assert "Preset : standard" in out
    assert "Final  : مرحبا بالعالم" in out


def test_missing_text_returns_two(monkeypatch, capsys) -> None:
    import io

    monkeypatch.setattr("sys.stdin", io.StringIO(""))
    assert main(["explain"]) == 2
    err = capsys.readouterr().err
    assert "explain needs a text argument" in err


def test_error_paths_do_not_leak_tracebacks(capsys) -> None:
    assert main(["explain", "--preset", "no_such_preset", "مرحبا"]) == 1
    err = capsys.readouterr().err
    assert "Error:" in err
    assert "Traceback" not in err
