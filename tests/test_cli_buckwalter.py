"""CLI handler tests for the ``buckwalter`` sub-command (since 1.24.0)."""

import argparse
import json

from aranorm.cli import _cmd_buckwalter, main

# Executed against the real codec before being locked here (1.24.0).
ARABIC_TEXT = "السلام عليكم"
BUCKWALTER_TEXT = "AlslAm Elykm"


def _namespace(**overrides):
    defaults = {
        "text": None,
        "file": None,
        "decode": False,
        "json": False,
    }
    defaults.update(overrides)
    return argparse.Namespace(**defaults)


class TestBuckwalterHandler:
    def test_encode_print(self, capsys) -> None:
        assert _cmd_buckwalter(_namespace(text=ARABIC_TEXT)) == 0
        output = capsys.readouterr().out
        assert "Arabic input     : السلام عليكم" in output
        assert "Buckwalter output: AlslAm Elykm" in output

    def test_decode_print(self, capsys) -> None:
        assert _cmd_buckwalter(_namespace(text=BUCKWALTER_TEXT, decode=True)) == 0
        output = capsys.readouterr().out
        assert "Buckwalter input : AlslAm Elykm" in output
        assert "Arabic output    : السلام عليكم" in output

    def test_encode_json(self, capsys) -> None:
        assert _cmd_buckwalter(_namespace(text=ARABIC_TEXT, json=True)) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["direction"] == "encode"
        assert payload["input"] == ARABIC_TEXT
        assert payload["output"] == BUCKWALTER_TEXT

    def test_decode_json(self, capsys) -> None:
        assert _cmd_buckwalter(_namespace(text=BUCKWALTER_TEXT, decode=True, json=True)) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["direction"] == "decode"
        assert payload["output"] == ARABIC_TEXT

    def test_file_input(self, capsys, tmp_path) -> None:
        source = tmp_path / "input.txt"
        source.write_text(ARABIC_TEXT, encoding="utf-8")
        assert _cmd_buckwalter(_namespace(file=str(source))) == 0
        assert "Buckwalter output: AlslAm Elykm" in capsys.readouterr().out

    def test_file_not_found(self, capsys) -> None:
        assert _cmd_buckwalter(_namespace(file="/nonexistent/buck.txt")) == 1
        assert "file not found" in capsys.readouterr().err

    def test_stdin_input(self, capsys, monkeypatch) -> None:
        import io

        monkeypatch.setattr("sys.stdin", io.StringIO(ARABIC_TEXT))
        assert _cmd_buckwalter(_namespace()) == 0
        assert "Buckwalter output: AlslAm Elykm" in capsys.readouterr().out

    def test_missing_input_exit_code(self, capsys) -> None:
        assert _cmd_buckwalter(_namespace(text="   ")) == 2
        assert "needs a text argument" in capsys.readouterr().err

    def test_help_lists_buckwalter(self, capsys) -> None:
        try:
            main(["--help"])
        except SystemExit:
            pass
        assert "buckwalter" in capsys.readouterr().out

    def test_command_help(self, capsys) -> None:
        try:
            main(["buckwalter", "--help"])
        except SystemExit:
            pass
        out = capsys.readouterr().out
        assert "--decode" in out
        assert "--json" in out
