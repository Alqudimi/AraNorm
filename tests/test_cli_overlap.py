"""CLI zero-drift tests for the ``overlap`` command (since 1.46.0).

The human and JSON outputs below were captured from real executions of
the command on the three-document corpus, then locked here. The corpus,
diff and similar commands route through the new one-call surface
(``aranorm.corpus``) with byte-identical output (zero drift).
"""

import argparse
import json

import pytest

from aranorm.cli import _build_parser, _cmd_corpus, _cmd_overlap, _cmd_similar, main

THREE_DOCS = [
    "الطالب في المدرسة يكتب",
    "الطالب في الصف يقرأ",
    "المهندس يصمم الجسر",
]


def _namespace(**overrides):
    defaults = {"file": None, "json": False, "top_n": 10}
    defaults.update(overrides)
    return argparse.Namespace(**defaults)


def _write_docs(tmp_path, docs):
    path = tmp_path / "docs.txt"
    path.write_text("\n".join(docs) + "\n", encoding="utf-8")
    return str(path)


class TestOverlapCli:
    def test_human_output_captured(self, tmp_path, capsys) -> None:
        path = _write_docs(tmp_path, THREE_DOCS)
        assert _cmd_overlap(_namespace(file=path)) == 0
        out = capsys.readouterr().out
        assert "Documents        : 3" in out
        assert "Average overlap  : 0.0667" in out
        assert "Most similar     : #0 ⬌ #1 : 0.2000" in out
        assert "Least similar    : #0 ⬌ #2 : 0.0000" in out
        assert "  0,1 : 0.2000" in out
        assert "  0,2 : 0.0000" in out
        assert "  1,2 : 0.0000" in out
        assert "#0: 0.6667 (unique: المدرسة, يكتب)" in out
        assert "#1: 0.6667 (unique: الصف, يقرأ)" in out
        assert "#2: 1.0000 (unique: الجسر, المهندس, يصمم)" in out

    def test_json_output_contract(self, tmp_path, capsys) -> None:
        path = _write_docs(tmp_path, THREE_DOCS)
        assert _cmd_overlap(_namespace(file=path, json=True)) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["document_count"] == 3
        assert payload["overlap_matrix"] == {"0,1": 0.2, "0,2": 0.0, "1,2": 0.0}
        assert payload["most_similar_pair"] == [0, 1, 0.2]
        assert payload["least_similar_pair"] == [0, 2, 0.0]
        assert payload["average_similarity"] == 0.0667
        assert payload["texts"] == THREE_DOCS
        assert len(payload["distinctiveness"]) == 3

    def test_json_matches_surface_to_dict(self, tmp_path, capsys) -> None:
        from aranorm.corpus import overlap as _surface

        path = _write_docs(tmp_path, THREE_DOCS)
        assert _cmd_overlap(_namespace(file=path, json=True)) == 0
        payload = json.loads(capsys.readouterr().out)
        surface = _surface(THREE_DOCS).to_dict()
        assert payload["most_similar_pair"] == list(surface["most_similar_pair"])
        assert payload["overlap_matrix"] == surface["overlap_matrix"]
        assert payload["texts"] == THREE_DOCS

    def test_missing_file_returns_one(self, capsys) -> None:
        assert _cmd_overlap(_namespace(file="/nonexistent/does-not-exist.txt")) == 1
        err = capsys.readouterr().err
        assert "file not found" in err

    def test_single_document_is_rejected(self, tmp_path, capsys) -> None:
        path = _write_docs(tmp_path, ["نص واحد فقط"])
        assert _cmd_overlap(_namespace(file=path)) == 1
        err = capsys.readouterr().err
        assert "at least 2 documents" in err

    def test_blank_lines_are_skipped(self, tmp_path, capsys) -> None:
        path = tmp_path / "with-blanks.txt"
        path.write_text("\n".join(THREE_DOCS) + "\n\n\n", encoding="utf-8")
        assert _cmd_overlap(_namespace(file=str(path))) == 0
        assert "Documents        : 3" in capsys.readouterr().out


class TestZeroDriftRouting:
    def test_corpus_command_unchanged(self, tmp_path, capsys) -> None:
        path = _write_docs(tmp_path, THREE_DOCS)
        assert _cmd_corpus(_namespace(file=path)) == 0
        out = capsys.readouterr().out
        assert "Documents          : 3" in out
        assert "Stop-word ratio    : 18.2%" in out
        assert "Lexical diversity  : 0.8889" in out

    def test_corpus_json_unchanged(self, tmp_path, capsys) -> None:
        path = _write_docs(tmp_path, THREE_DOCS)
        assert _cmd_corpus(_namespace(file=path, json=True)) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["document_count"] == 3
        assert payload["lexical_diversity"] == 0.8889

    def test_diff_command_unchanged(self, capsys) -> None:
        assert main(["diff", "أنا سعيد", "أنا فرحان"]) == 0
        out = capsys.readouterr().out
        assert "Identical        : no" in out
        assert "Similarity ratio : 0.5000" in out
        assert "Replaced         : 1" in out

    def test_diff_json_routes_through_surface(self, capsys) -> None:
        assert main(["diff", "أنا سعيد", "أنا فرحان", "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["similarity_ratio"] == 0.5

    def test_similar_command_unchanged(self, tmp_path, capsys) -> None:
        path = tmp_path / "texts.txt"
        path.write_text("نص واحد\nنص واحد آخر\nمختلف تماما\n", encoding="utf-8")
        ns = argparse.Namespace(
            texts=[], files=[str(path)], json=False, score="overall_similarity", threshold=0.0, top=10, matrix=False
        )
        assert _cmd_similar(ns) == 0
        out = capsys.readouterr().out
        assert "Texts            : 3" in out
        assert "Pairs compared   : 3" in out
        assert "#0 ⬌ #1 : 0.6369 (similar)" in out

    def test_overlap_via_main(self, tmp_path, capsys) -> None:
        path = _write_docs(tmp_path, THREE_DOCS)
        assert main(["overlap", "-f", path]) == 0
        assert "Documents        : 3" in capsys.readouterr().out

    def test_command_count_is_60(self) -> None:
        parser = _build_parser()
        for action in parser._actions:
            if action.dest == "command" and getattr(action, "choices", None):
                assert len(action.choices) == 67
                assert "overlap" in action.choices
                return
        pytest.fail("command choice action not found")


class TestHelpRegistrations:
    def test_help_lists_overlap(self, capsys) -> None:
        parser = _build_parser()
        with pytest.raises(SystemExit):
            parser.parse_args(["--help"])
        assert "overlap" in capsys.readouterr().out
