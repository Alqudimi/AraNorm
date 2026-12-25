"""Tests for the one-call corpus temporal timeline surface (1.53.0).

Covers captured-output basics (values locked from real executions),
zero drift with the toolkit surface (``timeline`` ↔ ``analyze_dates``),
the ascending chronological distribution contract, the peak-year tie
rule, the honest dated/undated split, serialization and ``summary()``
contracts, determinism (repeat-call byte-identity and cross-process
byte-identity under three PYTHONHASHSEED values),
empty/punct-only/single/generator contracts, typed validation, CLI
zero-drift (human, JSON, texts echo, missing file, blank lines) and
the exports/manifest count pins (289 exports, 69 commands).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

import aranorm
from aranorm import timeline
from aranorm.analysis.date_analyzer import analyze_dates
from aranorm.analysis.timeline_analyzer import TimelineAnalyzer, analyze_timeline
from aranorm.cli import main
from aranorm.exceptions import InvalidTextError

CANON = [
    "أعلنت الوزارة في 15 مارس 2024 عن خطة جديدة للطاقة المتجددة",
    "وصل الحجاج في 10 محرم 1446هـ إلى المدينة المنورة",
    "أقيم المؤتمر في 2023/11/02 بحضور رسمي واسع",
    "انطلقت البطولة يوم 5 يناير 2025 على الملاعب المحلية",
    "نشر التقرير السنوي في 2024/06/18 بعد مراجعة شاملة",
    "شكراً لكم على المتابعة",
]

TIE_CORPUS = [
    "بدأ العمل في 2024/01/05",
    "أُغلق المشروع في 2024/12/20",
    "اجتمع الفريق في 2023/06/01",
    "عاد المسار في 2023/07/15",
]

PUNCT_CORPUS = ["...", "!!! ؟؟؟"]


def _run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "aranorm.cli", *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestTimelineCapturedOutputs:
    def test_corpus_counts(self) -> None:
        report = timeline(CANON)
        assert report.texts_count == 6
        assert report.total_dates == 5
        assert (report.dated, report.undated) == (5, 1)

    def test_year_counts_ascending_with_hijri_year(self) -> None:
        report = timeline(CANON)
        assert report.year_counts == {"1446": 1, "2023": 1, "2024": 2, "2025": 1}
        assert list(report.year_counts) == ["1446", "2023", "2024", "2025"]

    def test_month_counts_ascending(self) -> None:
        report = timeline(CANON)
        assert report.month_counts == {
            "2023-11": 1,
            "2024-03": 1,
            "2024-06": 1,
            "2024-07": 1,
            "2025-01": 1,
        }
        assert list(report.month_counts) == ["2023-11", "2024-03", "2024-06", "2024-07", "2025-01"]

    def test_span_and_peak(self) -> None:
        report = timeline(CANON)
        assert report.earliest == "2023-11-02"
        assert report.latest == "2025-01-05"
        assert report.peak_year == "2024"
        assert report.peak_count == 2

    def test_summary_line_captured(self) -> None:
        assert timeline(CANON).summary() == (
            "Timeline: 6 text(s) — 5 date(s) across 4 year(s), spanning 2023-11-02 "
            "to 2025-01-05; peak year 2024 (2); 5 dated + 1 without date evidence."
        )

    def test_recommendations_captured(self) -> None:
        assert timeline(CANON).recommendations == [
            "1 document(s) carry no date evidence — review them individually with analyze_dates().",
            "Wide temporal span (1446-2025) — bucket documents by year from year_counts, "
            "drill into months with month_counts, or group same-period documents with cluster().",
        ]

    def test_documents_captured(self) -> None:
        docs = timeline(CANON).documents
        assert docs[0].date_count == 1
        assert docs[0].calendars == ["gregorian"]
        assert docs[0].years == [2024]
        assert docs[0].iso_dates == ["2024-03-15"]
        assert docs[1].hijri_count == 1
        assert docs[1].years == [1446]
        assert docs[1].iso_dates == ["2024-07-17"]
        assert docs[2].numeric_count == 1
        assert docs[5].date_count == 0
        assert docs[5].calendars == []
        assert docs[5].iso_dates == []

    def test_hijri_year_contributes_own_year(self) -> None:
        report = timeline(CANON)
        # The Hijri date votes its own calendar year in year_counts ...
        assert report.year_counts["1446"] == 1
        # ... while the Gregorian ISO conversion feeds month_counts and the span.
        assert report.month_counts["2024-07"] == 1


class TestTimelineZeroDrift:
    def test_per_document_matches_analyze_dates(self) -> None:
        report = timeline(CANON)
        for doc, text in zip(report.documents, CANON):
            engine = analyze_dates(text)
            assert doc.date_count == engine.date_count
            assert doc.years == engine.years
            assert doc.iso_dates == engine.iso_dates
            assert doc.calendars == engine.calendars

    def test_surface_identity(self) -> None:
        assert timeline(CANON).to_dict() == analyze_timeline(CANON).to_dict()
        assert timeline(CANON).to_dict() == TimelineAnalyzer().analyze(CANON).to_dict()


class TestTimelineSemantics:
    def test_peak_tie_earlier_year(self) -> None:
        report = timeline(TIE_CORPUS)
        assert report.year_counts == {"2023": 2, "2024": 2}
        assert report.peak_year == "2023"
        assert report.peak_count == 2

    def test_year_counts_count_instances(self) -> None:
        report = timeline(["بدأ في 2024/01/05 وأنتهى في 2024/12/20"])
        assert report.year_counts == {"2024": 2}
        assert report.total_dates == 2
        assert report.documents[0].years == [2024]

    def test_single_period_recommendation(self) -> None:
        report = timeline(CANON[:1] + CANON[4:])
        assert any("sits in one year (2024)" in rec for rec in report.recommendations)

    def test_no_evidence_recommendation(self) -> None:
        report = timeline(PUNCT_CORPUS)
        assert report.dated == 0
        assert report.undated == 2
        assert report.recommendations == [
            "No calendar dates found in any document — the texts may be undated "
            "content or use formats outside the supported patterns; verify with "
            "analyze_dates() on individual documents.",
        ]

    def test_month_only_no_resolvable_year(self) -> None:
        report = timeline(["الاجتماع يوم 15 مارس"])
        assert report.total_dates == 1
        assert report.year_counts == {}
        assert report.month_counts == {}
        assert report.peak_year is None
        assert report.summary() == (
            "Timeline: 1 text(s) — 1 date(s) found but no resolvable year; " "1 dated + 0 without date evidence."
        )


class TestTimelineContracts:
    def test_empty_corpus(self) -> None:
        report = timeline([])
        assert report.texts_count == 0
        assert report.total_dates == 0
        assert report.year_counts == {}
        assert report.month_counts == {}
        assert report.earliest is None
        assert report.latest is None
        assert report.peak_year is None
        assert report.peak_count == 0
        assert (report.dated, report.undated) == (0, 0)
        assert report.recommendations == []
        assert report.summary() == "Empty corpus."

    def test_generator_input(self) -> None:
        assert timeline(text for text in CANON).texts_count == 6

    def test_single_document(self) -> None:
        report = timeline([CANON[0]])
        assert report.year_counts == {"2024": 1}
        assert report.peak_year == "2024"
        assert report.undated == 0

    def test_bare_str_rejected(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            timeline(CANON[0])
        assert str(exc.value) == "timeline() expects an iterable of str documents, got a single str"

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            timeline(["نص", 5])
        assert str(exc.value) == "document at index 1 is int, expected str"

    def test_analyzer_validation_message(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            TimelineAnalyzer().analyze("نص واحد")
        assert "TimelineAnalyzer.analyze() expects an iterable of str documents" in str(exc.value)


class TestTimelineSerialization:
    def test_json_roundtrip(self) -> None:
        report = timeline(CANON)
        assert json.loads(report.to_json()) == report.to_dict()

    def test_repeat_call_byte_identity(self) -> None:
        assert timeline(CANON).to_json() == timeline(CANON).to_json()

    def test_cross_process_byte_identity(self) -> None:
        code = (
            "import json; from aranorm import timeline; "
            f"texts = json.loads({json.dumps(CANON)!r}); print(timeline(texts).to_json())"
        )
        outs = []
        for seed in ("0", "1", "42"):
            proc = subprocess.run(
                [sys.executable, "-c", code],
                capture_output=True,
                text=True,
                check=True,
                env={**os.environ, "PYTHONHASHSEED": seed},
            )
            outs.append(proc.stdout)
        assert outs[0] == outs[1] == outs[2]


class TestTimelineCLI:
    def test_human_output_captured(self, tmp_path) -> None:
        corpus = tmp_path / "corpus.txt"
        corpus.write_text("\n".join(CANON) + "\n", encoding="utf-8")
        proc = _run_cli("timeline", "-f", str(corpus))
        assert proc.returncode == 0
        assert "Documents        : 6" in proc.stdout
        assert "Total dates      : 5 (5 dated + 1 without date evidence)" in proc.stdout
        assert "Span             : 2023-11-02 to 2025-01-05" in proc.stdout
        assert "Peak year        : 2024 (2 date(s))" in proc.stdout
        assert "1446: 1" in proc.stdout
        assert "2024-07: 1" in proc.stdout
        assert "#5 — 0 date(s) years: - iso: [no date evidence]" in proc.stdout
        assert timeline(CANON).summary() in proc.stdout

    def test_json_output_and_texts_echo(self, tmp_path) -> None:
        corpus = tmp_path / "corpus.txt"
        corpus.write_text("\n".join(CANON) + "\n", encoding="utf-8")
        proc = _run_cli("timeline", "-f", str(corpus), "--json")
        assert proc.returncode == 0
        payload = json.loads(proc.stdout)
        assert set(payload) == {
            "texts_count",
            "documents",
            "total_dates",
            "year_counts",
            "month_counts",
            "earliest",
            "latest",
            "peak_year",
            "peak_count",
            "dated",
            "undated",
            "recommendations",
            "texts",
        }
        assert payload["texts"] == CANON
        payload.pop("texts")
        assert payload == timeline(CANON).to_dict()

    def test_missing_file_exits_1(self, tmp_path) -> None:
        proc = _run_cli("timeline", "-f", str(tmp_path / "missing.txt"))
        assert proc.returncode == 1
        assert "Error: file not found" in proc.stderr

    def test_blank_lines_skipped(self, tmp_path) -> None:
        corpus = tmp_path / "corpus.txt"
        corpus.write_text("\n\n".join(CANON) + "\n\n", encoding="utf-8")
        proc = _run_cli("timeline", "-f", str(corpus))
        assert proc.returncode == 0
        assert "Documents        : 6" in proc.stdout

    def test_help_lists_timeline(self) -> None:
        proc = _run_cli("--help")
        assert "timeline" in proc.stdout

    def test_command_help(self) -> None:
        proc = _run_cli("timeline", "--help")
        assert proc.returncode == 0
        assert "--file" in proc.stdout


class TestTimelineCountPins:
    def test_exports_pin_289(self) -> None:
        assert len(aranorm.__all__) == 337
        for name in ("timeline", "TimelineReport", "TimelineAnalyzer", "TimelineDoc"):
            assert name in aranorm.__all__

    def test_analysis_namespace(self) -> None:
        from aranorm import analysis

        assert analysis.analyze_timeline is analyze_timeline
        assert "analyze_timeline" in analysis.__all__
        assert "TimelineReport" in analysis.__all__

    def test_engine_identity_across_namespaces(self) -> None:
        from aranorm import analysis

        assert aranorm.TimelineAnalyzer is analysis.TimelineAnalyzer
        assert aranorm.TimelineReport is analysis.TimelineReport
        assert aranorm.TimelineDoc is analysis.TimelineDoc

    def test_manifest_counts(self) -> None:
        from aranorm.capabilities import capabilities

        manifest = capabilities()
        assert manifest.counts["cli_commands"] == 81
        assert manifest.counts["public_exports"] == 337
        assert manifest.timeline["functions"] == ["timeline"]
        assert manifest.timeline["engines"] == ["TimelineAnalyzer", "DateAnalyzer"]
        assert manifest.timeline["deterministic"] is True

    def test_capabilities_json_has_timeline(self, capsys: pytest.CaptureFixture) -> None:
        assert main(["capabilities", "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert "timeline" in payload
        assert payload["counts"]["cli_commands"] == 81
        assert payload["counts"]["public_exports"] == 337
