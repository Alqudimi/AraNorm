"""Tests for the one-call batch-analysis surface (1.48.0).

Covers captured-output basics (values locked from real executions),
engine/surface identity (``batch`` ↔ ``analyze_batch`` ↔ ``BatchAnalyzer``),
serialization and ``summary()`` contracts, determinism (repeat-call
byte-identity, ``top_issues`` ordering, first-occurrence distribution
order), empty-corpus and generator-input contracts, typed validation,
CLI zero-drift (human, JSON, file echo, missing file) and the
exports/manifest count pins (289 exports, 69 commands).
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

import aranorm
from aranorm import batch
from aranorm.analysis.batch_analysis import (
    BatchAnalysisReport,
    BatchAnalyzer,
    QualityDistribution,
    analyze_batch,
)
from aranorm.cli import main
from aranorm.exceptions import InvalidTextError

CLEAN_CORPUS = [
    "العلم نور والجهل ظلام. في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة.",
    "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته.",
    "أعلنت الشركة عن نتائجها المالية الربعية أمام المستثمرين في الرياض أمس.",
    "احتفلت المدينة بعيدها الوطني بحضور آلاف الزوار وفعاليات ثقافية متنوعة.",
    "كتب الكاتب رواية جديدة تحكي قصة القرية قبل خمسين عاماً بأسلوب بسيط.",
]

MIXED_CORPUS = [
    "enta tayeb w ana kaman tayez",  # Arabizi — latin at script level
    "hello أهلا ومرحبا",  # half/half — mixed at detector level
    CLEAN_CORPUS[0],  # plain Arabic
]

MISSPELLED_CORPUS = [
    "مسئول الاعلان عن الحدث الاهمية.",
    "مسئول الاعلان عن الحدث.",
    "الاعلان الاهمية عن الحدث.",
]


class TestBatchBasics:
    def test_captured_clean_corpus(self) -> None:
        report = batch(CLEAN_CORPUS)
        assert report.texts_count == 5
        assert (report.total_tokens, report.total_chars, report.unique_words) == (57, 342, 55)
        assert report.avg_quality_score == 85.22
        assert report.avg_readability == 68.29
        assert round(report.corpus_lexical_diversity, 4) == 0.9773
        assert report.quality_distribution.to_dict() == {
            "excellent": 0,
            "good": 5,
            "fair": 0,
            "poor": 0,
        }
        assert report.language_distribution == {"arabic": 5}
        assert report.dialect_distribution == {"arabic": 5}
        assert report.spelling_issues_total == 0
        assert report.top_issues == []
        assert report.recommendations == [
            "A significant share of texts is hard to read — shorten sentences and simplify vocabulary."
        ]

    def test_captured_summary_line(self) -> None:
        assert batch(CLEAN_CORPUS).summary() == (
            "Corpus: 5 text(s), 57 words, avg quality 85.2/100 (0 spelling issue(s))."
        )

    def test_captured_misspelled_corpus(self) -> None:
        report = batch(MISSPELLED_CORPUS)
        assert report.summary() == ("Corpus: 3 text(s), 13 words, avg quality 69.4/100 (6 spelling issue(s)).")
        assert report.spelling_issues_total == 6
        assert report.top_issues == [
            {"correction": "الاعلان->الإعلان", "count": 3},
            {"correction": "مسئول->مسؤول", "count": 2},
            {"correction": "الاهمية->الأهمية", "count": 1},
        ]
        assert report.quality_distribution.to_dict() == {
            "excellent": 0,
            "good": 0,
            "fair": 3,
            "poor": 0,
        }

    def test_recommendation_chain(self) -> None:
        report = batch(MISSPELLED_CORPUS)
        assert report.recommendations == [
            (
                "Over half of the corpus scored fair or poor — "
                "consider running bulk normalization and spelling correction first."
            ),
            ("Address 6 spelling issue(s) before publishing or " "feeding the corpus to downstream models."),
            ("A significant share of texts is hard to read — " "shorten sentences and simplify vocabulary."),
        ]

    def test_captured_mixed_corpus_distributions(self) -> None:
        report = batch(MIXED_CORPUS)
        assert report.language_distribution == {"latin": 1, "arabic": 2}
        assert report.dialect_distribution == {"latin": 1, "mixed": 1, "arabic": 1}

    def test_quality_bands_thresholds(self) -> None:
        # The four bands exist with the documented names and zero defaults.
        empty = QualityDistribution()
        assert (empty.excellent, empty.good, empty.fair, empty.poor) == (0, 0, 0, 0)
        assert empty.to_dict() == {"excellent": 0, "good": 0, "fair": 0, "poor": 0}


class TestEngineIdentity:
    def test_surface_matches_analyze_batch(self) -> None:
        assert batch(CLEAN_CORPUS).to_dict() == analyze_batch(CLEAN_CORPUS).to_dict()

    def test_surface_matches_batch_analyzer(self) -> None:
        assert batch(MISSPELLED_CORPUS).to_dict() == BatchAnalyzer().analyze(MISSPELLED_CORPUS).to_dict()

    def test_records_are_public(self) -> None:
        report = batch(CLEAN_CORPUS)
        assert isinstance(report, BatchAnalysisReport)
        assert isinstance(report.quality_distribution, QualityDistribution)


class TestSerialization:
    def test_to_dict_round_trip(self) -> None:
        report = batch(CLEAN_CORPUS)
        payload = json.loads(report.to_json())
        assert payload["texts_count"] == 5
        assert payload["total_tokens"] == 57
        assert payload["quality_distribution"]["good"] == 5
        assert payload["language_distribution"] == {"arabic": 5}
        assert json.loads(report.to_json()) == report.to_dict()

    def test_summary_empty_corpus(self) -> None:
        assert batch([]).summary() == "Empty corpus."


class TestDeterminism:
    def test_repeat_call_byte_identical(self) -> None:
        first = batch(CLEAN_CORPUS).to_json()
        second = batch(CLEAN_CORPUS).to_json()
        assert first == second

    def test_distribution_order_first_occurrence(self) -> None:
        # The mixed corpus sees latin first, then mixed, then arabic —
        # the emitted dict order follows first occurrence, and the JSON
        # byte-stream preserves it.
        report = batch(MIXED_CORPUS)
        assert list(report.dialect_distribution.keys()) == ["latin", "mixed", "arabic"]

    def test_top_issues_sorted_desc_then_alpha(self) -> None:
        report = batch(MISSPELLED_CORPUS)
        counts = [issue["count"] for issue in report.top_issues]
        assert counts == sorted(counts, reverse=True)
        assert [issue["correction"] for issue in report.top_issues] == [
            "الاعلان->الإعلان",
            "مسئول->مسؤول",
            "الاهمية->الأهمية",
        ]


class TestValidationAndEmpty:
    def test_bare_string_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            batch("نص واحد فقط")

    def test_non_str_member_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            batch(["نص", 123])

    def test_empty_corpus_valid(self) -> None:
        report = batch([])
        assert report.texts_count == 0
        assert report.total_tokens == 0
        assert report.to_dict()["language_distribution"] == {}
        assert report.recommendations == []

    def test_generator_input_accepted(self) -> None:
        gen = (t for t in CLEAN_CORPUS[:2])
        assert batch(gen).texts_count == 2

    def test_single_element_list(self) -> None:
        report = batch([CLEAN_CORPUS[0]])
        assert report.texts_count == 1
        assert report.language_distribution == {"arabic": 1}


class TestExportsAndManifest:
    def test_export_count(self) -> None:
        assert len(aranorm.__all__) == 293
        assert "batch" in aranorm.__all__
        assert "BatchAnalysisReport" in aranorm.__all__
        assert "BatchAnalyzer" in aranorm.__all__
        assert "QualityDistribution" in aranorm.__all__
        assert len(set(aranorm.__all__)) == 293

    def test_top_level_is_module_function(self) -> None:
        assert callable(aranorm.batch)

    def test_manifest_counts(self) -> None:
        manifest = aranorm.capabilities()
        payload = manifest.to_dict()
        assert payload["counts"]["public_exports"] == 293
        assert payload["counts"]["cli_commands"] == 70
        assert payload["batch"]["functions"] == ["batch"]
        assert payload["batch"]["engines"][0] == "BatchAnalyzer"
        assert payload["batch"]["deterministic"] is True

    def test_cli_command_registered(self) -> None:
        from aranorm.cli import _build_parser

        choices = _build_parser()._subparsers._group_actions[0].choices
        assert len(choices) == 70
        assert "batchreport" in choices
        assert "batch" in choices  # the bulk normalizer keeps its command


class TestCliZeroDrift:
    def _run(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, "-m", "aranorm.cli", *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )

    @pytest.fixture()
    def corpus_file(self, tmp_path: Path) -> Path:
        path = tmp_path / "corpus.txt"
        path.write_text("\n".join(CLEAN_CORPUS) + "\n", encoding="utf-8")
        return path

    def test_human_output_matches_surface(self, corpus_file: Path) -> None:
        proc = self._run("batchreport", "-f", str(corpus_file))
        assert proc.returncode == 0
        report = batch(CLEAN_CORPUS)
        assert f"Documents        : {report.texts_count}" in proc.stdout
        assert f"Words / chars    : {report.total_tokens} / {report.total_chars}" in proc.stdout
        assert f"Avg quality      : {report.avg_quality_score:.2f}/100" in proc.stdout
        assert "excellent 0 · good 5 · fair 0 · poor 0" in proc.stdout
        assert "{'arabic': 5}" in proc.stdout
        assert report.summary() in proc.stdout

    def test_json_output_matches_surface(self, corpus_file: Path) -> None:
        proc = self._run("batchreport", "-f", str(corpus_file), "--json")
        assert proc.returncode == 0
        payload = json.loads(proc.stdout)
        assert payload["texts_count"] == batch(CLEAN_CORPUS).texts_count
        assert payload["quality_distribution"] == batch(CLEAN_CORPUS).quality_distribution.to_dict()
        # the documented texts echo
        assert payload["texts"] == CLEAN_CORPUS

    def test_missing_file_exit_code(self, tmp_path: Path) -> None:
        proc = self._run("batchreport", "-f", str(tmp_path / "absent.txt"))
        assert proc.returncode == 1
        assert "file not found" in proc.stderr

    def test_blank_lines_skipped(self, tmp_path: Path) -> None:
        path = tmp_path / "gaps.txt"
        path.write_text("\n".join(["", CLEAN_CORPUS[0], "", CLEAN_CORPUS[1], ""]), encoding="utf-8")
        proc = self._run("batchreport", "-f", str(path))
        assert proc.returncode == 0
        assert "Documents        : 2" in proc.stdout

    def test_module_main_entry(self, corpus_file: Path) -> None:
        assert main(["batchreport", "-f", str(corpus_file), "--json"]) == 0
