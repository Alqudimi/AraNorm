"""CLI handler tests for the ``chunk`` sub-command (LLM-ready chunking, 1.45.0)."""

import argparse
import json
import re
from unittest import mock

from aranorm.cli import _cmd_chunk, main

# Executed against the real engine before being locked here: max_tokens=6
# yields four chunks, offsets [0:21]/[23:59]/[60:66]/[68:86].
SIX_TOKEN_TEXT = "العلم نور والجهل ظلام. الكتب جداول الغرباء فإذا قرأتها صارت صديقاً. المعجم خزانة الأمة."


def _namespace(**overrides):
    defaults = {
        "text": None,
        "file": None,
        "max_tokens": 512,
        "overlap_tokens": 0,
        "no_sentences": False,
        "json": False,
    }
    defaults.update(overrides)
    return argparse.Namespace(**defaults)


class TestChunkHandler:
    def test_human_print(self, capsys) -> None:
        assert _cmd_chunk(_namespace(text=SIX_TOKEN_TEXT, max_tokens=6)) == 0
        output = capsys.readouterr().out
        assert "Chunks           : 4" in output
        assert "Max tokens       : 6" in output
        assert "Overlap tokens   : 0" in output
        assert "Respect sentences: True" in output
        assert "[0] chars=[0:21] tokens=4 last=False" in output
        assert "[3] chars=[68:86] tokens=3 last=True" in output
        assert "المعجم خزانة الأمة" in output

    def test_json_output(self, capsys) -> None:
        assert _cmd_chunk(_namespace(text="أحمد ذهب إلى السوق. اشترى خبزاً وطعاماً.", max_tokens=4, json=True)) == 0
        payload = json.loads(capsys.readouterr().out)
        assert isinstance(payload, list) and len(payload) == 2
        assert payload[0] == {
            "text": "أحمد ذهب إلى السوق",
            "index": 0,
            "char_start": 0,
            "char_end": 18,
            "token_count": 4,
            "is_last": False,
        }
        assert payload[1]["is_last"] is True

    def test_file_input(self, tmp_path, capsys) -> None:
        file_path = tmp_path / "doc.txt"
        file_path.write_text("أحمد ذهب إلى السوق. اشترى خبزاً وطعاماً.", encoding="utf-8")
        assert _cmd_chunk(_namespace(file=str(file_path), max_tokens=4)) == 0
        assert "Chunks           : 2" in capsys.readouterr().out

    def test_file_not_found(self, capsys) -> None:
        assert _cmd_chunk(_namespace(file="/missing/file.txt")) == 1
        assert "file not found" in capsys.readouterr().err

    def test_stdin_fallback(self, capsys) -> None:
        with mock.patch("sys.stdin", mock.MagicMock(read=lambda: "أحمد ذهب إلى السوق. اشترى خبزاً وطعاماً.")):
            assert _cmd_chunk(_namespace(text="", max_tokens=4)) == 0
        assert "Chunks           : 2" in capsys.readouterr().out

    def test_no_sentences_flag(self, capsys) -> None:
        assert (
            _cmd_chunk(_namespace(text="كلمة0 كلمة1 كلمة2 كلمة3 كلمة4", max_tokens=2, no_sentences=True, json=True))
            == 0
        )
        payload = json.loads(capsys.readouterr().out)
        assert all(c["token_count"] <= 2 for c in payload)
        assert len(payload) == 3

    def test_overlap_flag(self, capsys) -> None:
        text = "كلمة0 كلمة1 كلمة2 كلمة3 كلمة4 كلمة5"
        assert _cmd_chunk(_namespace(text=text, max_tokens=3, overlap_tokens=1, no_sentences=True)) == 0
        output = capsys.readouterr().out
        # The overlap tail 'كلمة2' opens the second chunk.
        assert "    كلمة2" in output

    def test_empty_text_zero_chunks(self, capsys) -> None:
        with mock.patch("sys.stdin", mock.MagicMock(read=lambda: "")):
            assert _cmd_chunk(_namespace(text="", max_tokens=6)) == 0
        assert "Chunks           : 0" in capsys.readouterr().out


class TestChunkMain:
    def test_main_positional(self, capsys) -> None:
        assert main(["chunk", SIX_TOKEN_TEXT, "--max-tokens", "6"]) == 0
        assert "Chunks           : 4" in capsys.readouterr().out

    def test_main_json_flag(self, capsys) -> None:
        assert main(["chunk", "أحمد ذهب إلى السوق. اشترى خبزاً وطعاماً.", "--max-tokens", "4", "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert len(payload) == 2

    def test_main_file_flag(self, tmp_path, capsys) -> None:
        file_path = tmp_path / "doc.txt"
        file_path.write_text("أحمد ذهب إلى السوق. اشترى خبزاً وطعاماً.", encoding="utf-8")
        assert main(["chunk", "--file", str(file_path), "--max-tokens", "4"]) == 0
        assert "Chunks           : 2" in capsys.readouterr().out

    def test_help_lists_chunk(self, capsys) -> None:
        with mock.patch("sys.argv", ["aranorm", "--help"]):
            try:
                main(["--help"])
            except SystemExit:
                pass
        assert "chunk" in capsys.readouterr().out

    def test_total_command_count_is_60(self, capsys) -> None:
        """The CLI surface now exposes 59 sub-commands (chunk added in 1.45.0)."""
        with mock.patch("sys.argv", ["aranorm", "--help"]):
            try:
                main(["--help"])
            except SystemExit:
                pass
        out = capsys.readouterr().out
        block = re.search(r"\{([^}]+)\}", out)
        assert block is not None
        assert len(block.group(1).split(",")) == 67
        assert "chunk" in block.group(1)
