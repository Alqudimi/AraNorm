"""CLI tests for the ``aranorm dates`` sub-command (1.19.0)."""

from __future__ import annotations

import json
import sys
from typing import Any

import pytest

from aranorm.cli import main

# ── human output ──────────────────────────────────────────────────────────────


class TestDatesCommand:
    def test_human_output_counts_and_conversions(self, capsys: pytest.CaptureFixture) -> None:
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(
                sys,
                "argv",
                ["aranorm", "dates", "اجتمع مجلس الإدارة يوم 15 مارس 2024، وأُعيد الاجتماع في ٢٧ رمضان ١٤٤٧هـ."],
            )
            exit_code = main()
        assert exit_code == 0
        out = capsys.readouterr().out
        assert "Dates       : 2" in out
        assert "hijri=1  gregorian=1  numeric=0" in out
        assert "greg 2024-03-15" in out
        assert "hijri 1447-09-27" in out
        assert "tabular conversion ±1 day" in out

    def test_numeric_date_human_output(self, capsys: pytest.CaptureFixture) -> None:
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(sys, "argv", ["aranorm", "dates", "الموعد النهائي 2026-12-09"])
            exit_code = main()
        assert exit_code == 0
        out = capsys.readouterr().out
        assert "numeric" in out
        assert "greg 2026-12-09" in out
        assert "hijri 1448-06-28" in out

    def test_no_dates_message(self, capsys: pytest.CaptureFixture) -> None:
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(sys, "argv", ["aranorm", "dates", "نص عربي بلا تواريخ."])
            exit_code = main()
        assert exit_code == 0
        out = capsys.readouterr().out
        assert "Dates       : 0" in out

    def test_json_output(self, capsys: pytest.CaptureFixture) -> None:
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(sys, "argv", ["aranorm", "dates", "الموعد 2026-12-09", "--json"])
            exit_code = main()
        assert exit_code == 0
        payload: dict[str, Any] = json.loads(capsys.readouterr().out)
        assert payload["date_count"] == 1
        assert payload["numeric_count"] == 1
        span = payload["dates"][0]
        assert span["kind"] == "numeric"
        assert span["gregorian_iso"] == "2026-12-09"
        assert span["hijri_iso"] == "1448-06-28"
        assert span["raw"] == "2026-12-09"

    def test_json_empty_text(self, capsys: pytest.CaptureFixture) -> None:
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(sys, "argv", ["aranorm", "dates", "لا شيء", "--json"])
            exit_code = main()
        assert exit_code == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["date_count"] == 0
        assert payload["dates"] == []

    def test_file_input(self, tmp_path: Any, capsys: pytest.CaptureFixture) -> None:
        source = tmp_path / "events.txt"
        source.write_text("الانطلاقة في 10 يناير 2027 والتسليم في 2027-05-01.", encoding="utf-8")
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(sys, "argv", ["aranorm", "dates", "--file", str(source)])
            exit_code = main()
        assert exit_code == 0
        out = capsys.readouterr().out
        assert "Dates       : 2" in out
        assert "greg 2027-01-10" in out

    def test_missing_file_error(self, capsys: pytest.CaptureFixture) -> None:
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(sys, "argv", ["aranorm", "dates", "--file", "does-not-exist.txt"])
            exit_code = main()
        assert exit_code == 1
        err = capsys.readouterr().err
        assert "file not found" in err

    def test_stdin_fallback(self, capsys: pytest.CaptureFixture) -> None:
        import io

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(sys, "argv", ["aranorm", "dates"])
            mp.setattr(sys, "stdin", io.StringIO("صدر في 2026-12-09"))
            exit_code = main()
        assert exit_code == 0
        out = capsys.readouterr().out
        assert "Dates       : 1" in out

    def test_help_lists_dates(self, capsys: pytest.CaptureFixture) -> None:
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(sys, "argv", ["aranorm", "--help"])
            try:
                main(["--help"])
            except SystemExit:
                pass
        out = capsys.readouterr().out
        assert "dates" in out


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
