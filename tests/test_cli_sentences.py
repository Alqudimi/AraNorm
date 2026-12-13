"""CLI handler tests for the ``sentences`` sub-command (since 1.30.0).

Every expected value below was captured from a real execution against the
package before being locked here (the strict docs-truthfulness rule).
"""

import argparse
import json

from aranorm.cli import _cmd_sentences, main


def _namespace(**overrides):
    defaults = {
        "text": None,
        "file": None,
        "with_tokens": False,
        "json": False,
    }
    defaults.update(overrides)
    return argparse.Namespace(**defaults)


# Executed against the real surface before being locked here:
# sentences("أهلاً بكم. كيف حالكم؟") -> 2 spans, ('أهلاً بكم.', 'كيف حالكم؟')
TWO_SENTS = "أهلاً بكم. كيف حالكم؟"


class TestSentencesHandler:
    def test_human_output_shows_index_offsets_and_text(self, capsys) -> None:
        assert _cmd_sentences(_namespace(text=TWO_SENTS)) == 0
        output = capsys.readouterr().out
        assert "[0] 0-10: أهلاً بكم." in output
        assert "[1] 11-21: كيف حالكم؟" in output

    def test_empty_text_prints_placeholder(self, capsys) -> None:
        assert _cmd_sentences(_namespace(text="   ")) == 0
        assert "No sentences found." in capsys.readouterr().out

    def test_with_tokens_prints_token_line(self, capsys) -> None:
        assert _cmd_sentences(_namespace(text=TWO_SENTS, with_tokens=True)) == 0
        output = capsys.readouterr().out
        assert "tokens: أهلاً | بكم | ." in output
        assert "tokens: كيف | حالكم | ؟" in output

    def test_json_output(self, capsys) -> None:
        assert _cmd_sentences(_namespace(text=TWO_SENTS, json=True)) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["count"] == 2
        assert payload["sentences"][0]["text"] == "أهلاً بكم."
        assert payload["sentences"][0]["start"] == 0
        assert payload["sentences"][0]["end"] == 10

    def test_json_with_tokens(self, capsys) -> None:
        assert _cmd_sentences(_namespace(text=TWO_SENTS, json=True, with_tokens=True)) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["sentences"][0]["token_count"] == 3
        assert [t["text"] for t in payload["sentences"][1]["tokens"]] == ["كيف", "حالكم", "؟"]

    def test_positional_text_argument(self, capsys) -> None:
        assert main(["sentences", "جملة واحدة بلا نهاية"]) == 0
        output = capsys.readouterr().out
        assert "[0]" in output and "جملة واحدة بلا نهاية" in output

    def test_file_not_found(self, capsys) -> None:
        assert _cmd_sentences(_namespace(file="/nonexistent/arabizi.txt")) == 1
        assert "file not found" in capsys.readouterr().err

    def test_help_lists_sentences(self, capsys) -> None:
        from unittest import mock

        with mock.patch("sys.argv", ["aranorm", "--help"]):
            try:
                main(["--help"])
            except SystemExit:
                pass
        assert "sentences" in capsys.readouterr().out
