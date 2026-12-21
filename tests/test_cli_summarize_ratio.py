"""Tests for the ``summarize`` CLI command — ratio mode added in 1.31.0.

The command itself existed before; 1.31.0 adds ``--ratio`` and routes the
handler through the one-call ``aranorm.summarize`` surface. Outputs locked
here were captured from real executions.
"""

import json

import pytest

from aranorm.cli import main

TEXT = (
    "العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. "
    "من جد وجد. ومن زرع حصد. النجاح يحتاج صبراً. الصبر مفتاح الفرج."
)


def _json_output(capsys):
    return json.loads(capsys.readouterr().out)


class TestSummarizeRatioMode:
    def test_ratio_overrides_max_sentences(self, capsys) -> None:
        assert main(["summarize", "--ratio", "0.5", TEXT]) == 0
        out = capsys.readouterr().out
        assert "4 sentences" in out
        # 1.51.0 stop-word dictionary fix: العمل ثمرة العلم now scores as
        # content and the selection shifts by one sentence.
        assert "العلم نور. يفتح العقل أبواب الفهم. من جد وجد. ومن زرع حصد." in out

    def test_default_stays_three_sentences(self, capsys) -> None:
        assert main(["summarize", TEXT]) == 0
        out = capsys.readouterr().out
        assert "3 sentences" in out

    def test_max_sentences_still_works(self, capsys) -> None:
        assert main(["summarize", "--max-sentences", "1", TEXT]) == 0
        out = capsys.readouterr().out
        assert "1 sentence" in out or "1 sentences" in out
        assert "العلم نور." in out

    def test_ratio_json_output(self, capsys) -> None:
        assert main(["summarize", "--json", "--ratio", "0.5", TEXT]) == 0
        payload = _json_output(capsys)
        assert payload["summary_sentences"] == 4
        assert payload["compression_ratio"] > 0

    def test_invalid_ratio_reports_error(self, capsys) -> None:
        assert main(["summarize", "--ratio", "0", TEXT]) == 1
        assert "ratio must be in (0, 1]" in capsys.readouterr().err

    def test_ratio_above_one_reports_error(self, capsys) -> None:
        assert main(["summarize", "--ratio", "1.5", TEXT]) == 1
        assert "ratio must be in (0, 1]" in capsys.readouterr().err

    def test_help_lists_ratio_option(self, capsys) -> None:
        with pytest.raises(SystemExit):
            main(["summarize", "--help"])
        out = capsys.readouterr().out
        assert "--ratio" in out
