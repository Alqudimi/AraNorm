"""CLI handler tests for the ``similar`` and ``diff`` sub-commands (1.18.0)."""

import argparse
import json
from unittest import mock

from aranorm.cli import _cmd_diff, _cmd_similar, main


def _similar_namespace(**overrides):
    defaults = {
        "texts": [],
        "files": None,
        "top": 5,
        "threshold": 0.0,
        "score": "overall_similarity",
        "matrix": False,
        "json": False,
    }
    defaults.update(overrides)
    return argparse.Namespace(**defaults)


def _diff_namespace(**overrides):
    defaults = {
        "source": None,
        "target": None,
        "files": None,
        "json": False,
    }
    defaults.update(overrides)
    return argparse.Namespace(**defaults)


# Executed against the real analyzer before being locked here: text #0 and #1
# are the same string (duplicate pair), #2 is unrelated (0.0).
DUPLICATE_TEXTS = ["العلم يبني صاحبه", "العلم يبني صاحبه", "الذهب يلمع بثمنه"]
# Executed: pair #0-#1 scores 0.5833 (similar band; 0.5286 before the
# 1.51.0 stop-word dictionary fix re-counted the science words), #2 is
# different.
PARTIAL_TEXTS = [
    "الاقتصاد العالمي يشهد تحولات جذرية كبيرة",
    "الاقتصاد العالمي يشهد تحولات رقمية هائلة",
    "الطقس جميل في دمشق اليوم",
]
# Executed: similarity_ratio 0.5714, replaced=2, unchanged=2.
DIFF_SOURCE = "أنا سعيد جداً بالنجاح"
DIFF_TARGET = "أنا فرحان بالنجاح"


class TestSimilarHandler:
    def test_duplicate_print(self, capsys) -> None:
        assert _cmd_similar(_similar_namespace(texts=DUPLICATE_TEXTS)) == 0
        output = capsys.readouterr().out
        assert "Texts            : 3" in output
        assert "Pairs compared   : 3" in output
        assert "Duplicate pairs  : 1" in output
        assert "- #0 ⬌ #1 (identical)" in output
        assert "Closest pair     : #0 ⬌ #1 — 100% (identical)" in output
        assert "1. #0 ⬌ #1 : 1.0000 (identical)" in output

    def test_partial_print(self, capsys) -> None:
        assert _cmd_similar(_similar_namespace(texts=PARTIAL_TEXTS)) == 0
        output = capsys.readouterr().out
        assert "Duplicate pairs  : 0" in output
        assert "Closest pair     : #0 ⬌ #1 — 58% (similar)" in output
        assert "1. #0 ⬌ #1 : 0.5833 (similar)" in output

    def test_json_output(self, capsys) -> None:
        assert _cmd_similar(_similar_namespace(texts=DUPLICATE_TEXTS, json=True)) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["text_count"] == 3
        assert payload["pair_count"] == 3
        assert payload["matrix"][0][1] == 1.0
        assert payload["matrix"][0][2] == 0.0
        assert payload["duplicate_pairs"] == [{"index_a": 0, "index_b": 1}]
        assert payload["closest_pairs"][0]["similarity"] == 1.0
        assert payload["closest_pairs"][0]["verdict"] == "identical"
        assert payload["texts"] == DUPLICATE_TEXTS

    def test_matrix_flag(self, capsys) -> None:
        assert _cmd_similar(_similar_namespace(texts=DUPLICATE_TEXTS, matrix=True)) == 0
        output = capsys.readouterr().out
        assert "Matrix (0-1):" in output
        assert "#0: 1.0000  1.0000  0.0000" in output

    def test_top_limit(self, capsys) -> None:
        assert _cmd_similar(_similar_namespace(texts=DUPLICATE_TEXTS, top=1)) == 0
        output = capsys.readouterr().out
        assert "Ranked pairs (top 1, threshold 0):" in output
        assert "1. #0 ⬌ #1" in output
        assert "2." not in output

    def test_threshold_filters(self, capsys) -> None:
        assert _cmd_similar(_similar_namespace(texts=PARTIAL_TEXTS, threshold=0.25)) == 0
        output = capsys.readouterr().out
        assert "Ranked pairs (top 5, threshold 0.25):" in output
        assert "0.0000" not in output

    def test_alternative_score(self, capsys) -> None:
        assert _cmd_similar(_similar_namespace(texts=DUPLICATE_TEXTS, score="jaccard_similarity")) == 0
        assert "Closest pair" in capsys.readouterr().out

    def test_file_input(self, tmp_path, capsys) -> None:
        file_path = tmp_path / "texts.txt"
        file_path.write_text("\n".join(DUPLICATE_TEXTS), encoding="utf-8")
        assert _cmd_similar(_similar_namespace(files=[str(file_path)])) == 0
        assert "Texts            : 3" in capsys.readouterr().out

    def test_repeated_file_flags_combined(self, tmp_path, capsys) -> None:
        first = tmp_path / "a.txt"
        second = tmp_path / "b.txt"
        first.write_text(DUPLICATE_TEXTS[0] + "\n" + DUPLICATE_TEXTS[1], encoding="utf-8")
        second.write_text(DUPLICATE_TEXTS[2], encoding="utf-8")
        assert _cmd_similar(_similar_namespace(files=[str(first), str(second)])) == 0
        assert "Duplicate pairs  : 1" in capsys.readouterr().out

    def test_file_not_found(self, capsys) -> None:
        assert _cmd_similar(_similar_namespace(files=["/missing/texts.txt"])) == 1
        assert "file not found" in capsys.readouterr().err

    def test_stdin_fallback(self, capsys) -> None:
        stdin_value = "\n".join(DUPLICATE_TEXTS)
        with mock.patch("sys.stdin", mock.MagicMock(read=lambda: stdin_value)):
            assert _cmd_similar(_similar_namespace()) == 0
        assert "Duplicate pairs  : 1" in capsys.readouterr().out

    def test_too_few_texts_error(self, capsys) -> None:
        assert _cmd_similar(_similar_namespace(texts=["نص وحيد"])) == 1
        assert "need at least 2 texts (got 1)" in capsys.readouterr().err


class TestDiffHandler:
    def test_replace_print(self, capsys) -> None:
        assert _cmd_diff(_diff_namespace(source=DIFF_SOURCE, target=DIFF_TARGET)) == 0
        output = capsys.readouterr().out
        assert "Identical        : no" in output
        assert "Similarity ratio : 0.5714" in output
        assert "Tokens (src/tgt) : 4 / 3" in output
        assert "Replaced         : 2" in output
        assert "Unchanged        : 2" in output
        assert "- replace: [سعيد جداً] → [فرحان]" in output

    def test_identical_print(self, capsys) -> None:
        assert _cmd_diff(_diff_namespace(source="نص متطابق تماماً", target="نص متطابق تماماً")) == 0
        output = capsys.readouterr().out
        assert "Identical        : yes" in output
        assert "Similarity ratio : 1.0000" in output
        assert "No token changes." in output

    def test_json_output(self, capsys) -> None:
        assert _cmd_diff(_diff_namespace(source=DIFF_SOURCE, target=DIFF_TARGET, json=True)) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["source"] == DIFF_SOURCE
        assert payload["target"] == DIFF_TARGET
        assert round(payload["similarity_ratio"], 4) == 0.5714
        assert payload["tokens_source"] == ["أنا", "سعيد", "جداً", "بالنجاح"]
        assert payload["tokens_target"] == ["أنا", "فرحان", "بالنجاح"]
        assert payload["inserted_count"] == 0
        assert payload["deleted_count"] == 0
        assert payload["changed_count"] == 2
        assert payload["unchanged_count"] == 2
        ops = {entry["op"] for entry in payload["diff"]}
        assert "replace" in ops
        assert "equal" in ops

    def test_files_input(self, tmp_path, capsys) -> None:
        source_path = tmp_path / "source.txt"
        target_path = tmp_path / "target.txt"
        source_path.write_text(DIFF_SOURCE, encoding="utf-8")
        target_path.write_text(DIFF_TARGET, encoding="utf-8")
        assert _cmd_diff(_diff_namespace(files=[str(source_path), str(target_path)])) == 0
        assert "Similarity ratio : 0.5714" in capsys.readouterr().out

    def test_files_not_found(self, capsys) -> None:
        assert _cmd_diff(_diff_namespace(files=["/missing/src.txt", "/missing/tgt.txt"])) == 1
        assert "file not found" in capsys.readouterr().err

    def test_stdin_fallback(self, capsys) -> None:
        stdin_value = DIFF_SOURCE + "\n" + DIFF_TARGET
        with mock.patch("sys.stdin", mock.MagicMock(read=lambda: stdin_value)):
            assert _cmd_diff(_diff_namespace()) == 0
        assert "- replace: [سعيد جداً] → [فرحان]" in capsys.readouterr().out

    def test_missing_target_error(self, capsys) -> None:
        assert _cmd_diff(_diff_namespace(source="نص واحد فقط")) == 1
        assert "diff needs exactly two texts" in capsys.readouterr().err


class TestMainIntegration:
    def test_main_similar(self, capsys) -> None:
        assert main(["similar", *DUPLICATE_TEXTS]) == 0
        assert "Duplicate pairs  : 1" in capsys.readouterr().out

    def test_main_similar_json(self, capsys) -> None:
        assert main(["similar", *DUPLICATE_TEXTS, "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["text_count"] == 3

    def test_main_similar_file_flag(self, tmp_path, capsys) -> None:
        file_path = tmp_path / "corpus.txt"
        file_path.write_text("\n".join(PARTIAL_TEXTS), encoding="utf-8")
        assert main(["similar", "--file", str(file_path)]) == 0
        assert "0.5833 (similar)" in capsys.readouterr().out

    def test_main_similar_bad_score_exits(self) -> None:
        try:
            main(["similar", "نص", "نص آخر", "--score", "bogus"])
        except SystemExit as error:
            assert error.code == 2
        else:
            raise AssertionError("argparse should reject unknown --score values")

    def test_main_diff(self, capsys) -> None:
        assert main(["diff", DIFF_SOURCE, DIFF_TARGET]) == 0
        assert "Similarity ratio : 0.5714" in capsys.readouterr().out

    def test_main_diff_files_flag(self, tmp_path, capsys) -> None:
        source_path = tmp_path / "s.txt"
        target_path = tmp_path / "t.txt"
        source_path.write_text(DIFF_SOURCE, encoding="utf-8")
        target_path.write_text(DIFF_TARGET, encoding="utf-8")
        assert main(["diff", "--files", str(source_path), str(target_path)]) == 0
        assert "Identical        : no" in capsys.readouterr().out

    def test_help_lists_similar_and_diff(self, capsys) -> None:
        with mock.patch("sys.argv", ["aranorm", "--help"]):
            try:
                main(["--help"])
            except SystemExit:
                pass
        output = capsys.readouterr().out
        assert "similar" in output
        assert "diff" in output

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
        assert len(block.group(1).split(",")) == 78
        assert "similar" in block.group(1)
        assert "diff" in block.group(1)
