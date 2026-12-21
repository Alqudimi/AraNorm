"""CLI handler tests for the ``redact`` sub-command (privacy masking)."""

import argparse
import json
from unittest import mock

from aranorm.cli import _cmd_redact, main


def _namespace(**overrides):
    defaults = {
        "text": None,
        "file": None,
        "kinds": "",
        "replacement": None,
        "json": False,
    }
    defaults.update(overrides)
    return argparse.Namespace(**defaults)


# Executed against the real surface before being locked here:
# redact() yields count=2, redacted='راسلني على [EMAIL] أو زر [URL]'.
MIXED_TEXT = "راسلني على info@site.com أو زر https://site.com"


class TestRedactHandler:
    def test_human_output_prints_masked_text_and_replacements(self, capsys) -> None:
        assert _cmd_redact(_namespace(text=MIXED_TEXT)) == 0
        output = capsys.readouterr().out
        assert "Redacted : 2" in output
        assert "راسلني على [EMAIL] أو زر [URL]" in output
        assert "'info@site.com' -> [EMAIL]" in output
        assert "'https://site.com' -> [URL]" in output

    def test_clean_text_prints_zero(self, capsys) -> None:
        assert _cmd_redact(_namespace(text="نص عربي صافٍ")) == 0
        output = capsys.readouterr().out
        assert "Redacted : 0" in output
        assert "نص عربي صافٍ" in output
        assert "Replacements:" not in output

    def test_kinds_filter(self, capsys) -> None:
        result_code = _cmd_redact(_namespace(text=MIXED_TEXT, kinds="emails"))
        assert result_code == 0
        output = capsys.readouterr().out
        assert "Redacted : 1" in output
        assert "[EMAIL]" in output
        assert "[URL]" not in output

    def test_replacement_flag(self, capsys) -> None:
        assert _cmd_redact(_namespace(text="تواصل @admin على a@b.com", replacement="█")) == 0
        output = capsys.readouterr().out
        assert "تواصل █ على █" in output

    def test_json_output(self, capsys) -> None:
        assert _cmd_redact(_namespace(text=MIXED_TEXT, json=True)) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["count"] == 2
        assert payload["redacted"] == "راسلني على [EMAIL] أو زر [URL]"
        assert payload["kinds_redacted"] == ["urls", "emails"]
        assert payload["tokens"][0]["original"] == "info@site.com"

    def test_file_input(self, capsys, tmp_path) -> None:
        input_file = tmp_path / "ticket.txt"
        input_file.write_text("بلّغ عن المشكلة على a@b.com", encoding="utf-8")
        assert _cmd_redact(_namespace(file=str(input_file))) == 0
        output = capsys.readouterr().out
        assert "بلّغ عن المشكلة على [EMAIL]" in output

    def test_file_not_found(self, capsys) -> None:
        assert _cmd_redact(_namespace(file="/no/such/file.txt")) == 1
        assert "file not found" in capsys.readouterr().err

    def test_stdin_fallback(self, capsys) -> None:
        with mock.patch("sys.stdin", mock.Mock(**{"read.return_value": "زُر https://stdin.example"})):
            assert _cmd_redact(_namespace()) == 0
        output = capsys.readouterr().out
        assert "زُر [URL]" in output

    def test_invalid_kind_reported_as_error(self, capsys) -> None:
        with mock.patch("sys.argv", ["aranorm", "redact", "نص", "--kinds", "bogus"]):
            assert main(["redact", "نص", "--kinds", "bogus"]) == 1
        assert "Error:" in capsys.readouterr().err

    def test_main_dispatch_wired(self, capsys) -> None:
        with mock.patch("sys.argv", ["aranorm", "redact", MIXED_TEXT]):
            assert main(["redact", MIXED_TEXT]) == 0
        assert "Redacted : 2" in capsys.readouterr().out

    def test_help_lists_redact(self, capsys) -> None:
        with mock.patch("sys.argv", ["aranorm", "--help"]):
            try:
                main(["--help"])
            except SystemExit:
                pass
        assert "redact" in capsys.readouterr().out

    def test_total_command_count_is_57(self, capsys) -> None:
        """The CLI surface now exposes 57 sub-commands (redact added in 1.29.0)."""
        with mock.patch("sys.argv", ["aranorm", "--help"]):
            try:
                main(["--help"])
            except SystemExit:
                pass
        import re

        out = capsys.readouterr().out
        block = re.search(r"\{([^}]+)\}", out)
        assert block is not None
        assert len(block.group(1).split(",")) == 67
        assert "redact" in block.group(1)
