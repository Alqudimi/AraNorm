"""CLI handler tests for the ``wordplay`` sub-command (jinās / saj' / puns)."""

import argparse
import json
from unittest import mock

from aranorm.cli import _cmd_wordplay, main


def _namespace(**overrides):
    defaults = {
        "text": None,
        "file": None,
        "json": False,
    }
    defaults.update(overrides)
    return argparse.Namespace(**defaults)


# Executed against the real analyzer before being locked here: this text
# yields label=moderate, one jinās tām pair, density 16.6667.
JINAS_TEXT = "العلم يبني صاحبه، والعمل يرفع صاحبه"
# Executed: label=playful, saj' lines=3, density 8.3333.
SAJ_TEXT = "مرّت السنون ورد. ثم جاءت الأخبار وسرد. ولم يبقَ إلا الفرد."


class TestWordplayHandler:
    def test_jinas_print(self, capsys) -> None:
        assert _cmd_wordplay(_namespace(text=JINAS_TEXT)) == 0
        output = capsys.readouterr().out
        assert "moderate" in output
        assert "Paronomasia pairs: 1" in output
        assert "العلم" in output and "والعمل" in output

    def test_saj_print(self, capsys) -> None:
        assert _cmd_wordplay(_namespace(text=SAJ_TEXT)) == 0
        output = capsys.readouterr().out
        assert "playful" in output
        assert "Saj' lines       : 3" in output

    def test_literal_print(self, capsys) -> None:
        assert _cmd_wordplay(_namespace(text="نص عربي عادي بلا أي تلاعب لفظي")) == 0
        output = capsys.readouterr().out
        assert "literal" in output
        assert "Paronomasia pairs: 0" in output
        assert "Pun words        : 0" in output

    def test_json_output(self, capsys) -> None:
        assert _cmd_wordplay(_namespace(text=JINAS_TEXT, json=True)) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["label"] in ("playful", "moderate", "literal")
        assert payload["paronomasia_pairs"] == [["العلم", "والعمل"]]
        assert payload["tamm_pairs"] == [["العلم", "والعمل"]]
        assert payload["wordplay_density"] == 16.6667
        assert payload["word_count"] == 6
        assert "mentions" in payload
        assert payload["mentions"][0]["kind"] == "jinās_tām"

    def test_json_saj(self, capsys) -> None:
        assert _cmd_wordplay(_namespace(text=SAJ_TEXT, json=True)) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["saj_lines"] == 3
        assert payload["label"] == "playful"

    def test_file_input(self, tmp_path, capsys) -> None:
        file_path = tmp_path / "wordplay.txt"
        file_path.write_text(JINAS_TEXT, encoding="utf-8")
        assert _cmd_wordplay(_namespace(file=str(file_path))) == 0
        assert "Paronomasia pairs: 1" in capsys.readouterr().out

    def test_file_not_found(self, capsys) -> None:
        assert _cmd_wordplay(_namespace(file="/missing/file.txt")) == 1
        assert "file not found" in capsys.readouterr().err

    def test_stdin_fallback(self, capsys) -> None:
        with mock.patch("sys.stdin", mock.MagicMock(read=lambda: JINAS_TEXT)):
            assert _cmd_wordplay(_namespace(text="")) == 0
        assert "Paronomasia pairs: 1" in capsys.readouterr().out


class TestWordplayMain:
    def test_main_positional(self, capsys) -> None:
        assert main(["wordplay", JINAS_TEXT]) == 0
        assert "moderate" in capsys.readouterr().out

    def test_main_json_flag(self, capsys) -> None:
        assert main(["wordplay", JINAS_TEXT, "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["label"] == "moderate"

    def test_main_file_flag(self, tmp_path, capsys) -> None:
        file_path = tmp_path / "w.txt"
        file_path.write_text(SAJ_TEXT, encoding="utf-8")
        assert main(["wordplay", "--file", str(file_path)]) == 0
        assert "playful" in capsys.readouterr().out

    def test_help_lists_wordplay(self, capsys) -> None:
        with mock.patch("sys.argv", ["aranorm", "--help"]):
            try:
                main(["--help"])
            except SystemExit:
                pass
        assert "wordplay" in capsys.readouterr().out

    def test_total_command_count_is_49(self, capsys) -> None:
        """The CLI surface now exposes 49 sub-commands (similar/diff added in 1.18.0)."""
        with mock.patch("sys.argv", ["aranorm", "--help"]):
            try:
                main(["--help"])
            except SystemExit:
                pass
        import re

        out = capsys.readouterr().out
        block = re.search(r"\{([^}]+)\}", out)
        assert block is not None
        assert len(block.group(1).split(",")) == 49
        assert "wordplay" in block.group(1)
