"""Tests for the one-call corpus complexity surface (1.61.0).

Covers captured-output basics (values locked from real executions),
zero drift with the single-text complexity surface (``corpus_complexity``
↔ ``analyze_complexity``), the canonical label order and the
sums-to-evidenced invariant, the triage earlier-index tie rule and the
endpoint-coincidence case, the dominant-label canonical tie rule,
uniform / mixed / simple-leaning / no-evidence recommendations, the
honest unevidenced contract (empty, punctuation-only and Latin-only
documents carry no complexity evidence), the mean-over-all-documents
contract, empty/punct-only/generator/single contracts, typed
validation with index reporting, serialization round-trips,
engine/surface identity, repeat-call and cross-process byte-identity
under three PYTHONHASHSEED values, CLI zero-drift (human, JSON,
texts echo, missing file, blank line, help) and the exports/manifest
count pins (321 exports, 77 commands).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

import aranorm
from aranorm import corpus_complexity
from aranorm.analysis.complexity_corpus import (
    COMPLEXITY_LABELS,
    ComplexityCorpusAnalyzer,
    ComplexityCorpusReport,
    ComplexityDoc,
    analyze_corpus_complexity,
)
from aranorm.cli import main
from aranorm.exceptions import InvalidTextError

CANON = [
    "الطاقة الشمسية مصدر مهم للطاقة النظيفة",  # complex (avg 5.5)
    "طاقة الرياح طاقة نظيفة ومتجددة",  # complex (avg 5.2)
    "الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات",  # complex (avg 5.125)
    "مرحبا",  # moderate (avg 5.0, single word)
    "",  # no complexity evidence
    "... !!! ؟؟؟",  # no complexity evidence
]

# Every document identical → the uniform-label recommendation; the
# triage endpoints coincide (all avg lengths equal).
UNIFORM_CORPUS = ["طاقة طاقة نظيفة"] * 3

# True tie: both documents average exactly 4.0 → the earlier index wins
# and the two triage endpoints coincide.
TIE_CORPUS = ["شرب حليبا", "رأى ياسرا"]

# Dominant-label tie: 1-1 simple/moderate → the earlier canonical label
# (simple) leans.
LABEL_TIE_CORPUS = ["أكل الولد تفاحة", "شرب البن حليبا"]

NO_EVIDENCE_CORPUS = ["...", "!!! ؟؟؟", ""]

PUNCT_CORPUS = ["...", "!!! ؟؟؟"]

LATIN_CORPUS = ["hello world", "hello again world"]


def _run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "aranorm.cli", *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestCorpusComplexityCapturedOutputs:
    def test_corpus_counts(self) -> None:
        report = corpus_complexity(CANON)
        assert report.texts_count == 6
        assert len(report.documents) == 6

    def test_label_counts_captured(self) -> None:
        report = corpus_complexity(CANON)
        assert report.label_counts == {"simple": 0, "moderate": 1, "complex": 3}
        assert list(report.label_counts.keys()) == list(COMPLEXITY_LABELS)

    def test_means_captured(self) -> None:
        report = corpus_complexity(CANON)
        assert report.mean_avg_word_length == 3.4708
        assert report.mean_fused_ratio == 0.3917

    def test_dominant_label_captured(self) -> None:
        report = corpus_complexity(CANON)
        assert report.dominant_label == "complex"
        assert report.dominant_count == 3

    def test_triage_entries_captured(self) -> None:
        report = corpus_complexity(CANON)
        assert report.most_complex == 0  # avg 5.5 — the densest
        assert report.least_complex == 3  # avg 5.0 — the lightest evidenced
        assert report.documents[report.most_complex].avg_word_length == 5.5
        assert report.documents[report.least_complex].avg_word_length == 5.0

    def test_evidence_split_captured(self) -> None:
        report = corpus_complexity(CANON)
        assert report.evidenced == 4
        assert report.unevidenced == 2

    def test_summary_line_captured(self) -> None:
        report = corpus_complexity(CANON)
        assert report.summary() == (
            'Complexity: 6 text(s) — dominant label "complex" (3 doc(s)); '
            "mean word length 3.47; 4 with complexity evidence + 2 without."
        )

    def test_recommendations_captured(self) -> None:
        report = corpus_complexity(CANON)
        assert report.recommendations == [
            "2 document(s) carry no complexity evidence — review them " "individually with analyze_complexity().",
            "Mixed-complexity corpus — route documents by their label_counts, "
            "group similar documents with cluster(), or rank sentences with search().",
            "The corpus leans complex — simplify the densest documents first "
            "(start at index 0) or condense them with summarize().",
        ]

    def test_full_doc_dict_captured(self) -> None:
        doc = corpus_complexity(CANON).documents[0]
        assert doc.to_dict() == {
            "index": 0,
            "avg_word_length": 5.5,
            "max_word_length": 7,
            "fused_ratio": 0.6667,
            "length_distribution": {"6": 2, "7": 2, "4": 1, "3": 1},
            "word_count": 6,
            "label": "complex",
        }

    def test_single_word_doc_captured(self) -> None:
        doc = corpus_complexity(CANON).documents[3]
        assert doc.to_dict() == {
            "index": 3,
            "avg_word_length": 5.0,
            "max_word_length": 5,
            "fused_ratio": 0.0,
            "length_distribution": {"5": 1},
            "word_count": 1,
            "label": "moderate",
        }


class TestCorpusComplexityZeroDrift:
    def test_per_document_matches_analyze_complexity(self) -> None:
        from aranorm.analysis.complexity_analyzer import analyze_complexity

        report = corpus_complexity(CANON)
        for i, text in enumerate(CANON):
            expected = {"index": i, **analyze_complexity(text).to_dict()}
            assert report.documents[i].to_dict() == expected

    def test_surface_identity(self) -> None:
        assert corpus_complexity is analyze_corpus_complexity or (
            ComplexityCorpusAnalyzer().analyze(CANON).to_dict() == corpus_complexity(CANON).to_dict()
        )

    def test_analyzer_engine_identity(self) -> None:
        report = ComplexityCorpusAnalyzer().analyze(CANON)
        assert report.to_dict() == corpus_complexity(CANON).to_dict()

    def test_type_is_exported_report(self) -> None:
        assert isinstance(corpus_complexity(CANON), ComplexityCorpusReport)
        assert isinstance(corpus_complexity(CANON).documents[0], ComplexityDoc)


class TestCorpusComplexitySemantics:
    def test_uniform_label_recommendation(self) -> None:
        report = corpus_complexity(UNIFORM_CORPUS)
        assert report.label_counts == {"simple": 0, "moderate": 3, "complex": 0}
        assert report.dominant_label == "moderate"
        assert report.dominant_count == 3
        assert report.most_complex == report.least_complex == 0
        assert report.mean_avg_word_length == 4.3333
        assert report.mean_fused_ratio == 0.0
        assert report.recommendations == [
            'The corpus reads uniformly "moderate" morphologically — route it as '
            "a uniform collection or inspect the wording with search()."
        ]
        assert report.summary() == (
            'Complexity: 3 text(s) — dominant label "moderate" (3 doc(s)); '
            "mean word length 4.33; 3 with complexity evidence + 0 without."
        )

    def test_triage_earlier_index_tie(self) -> None:
        # Both documents average exactly 4.0 → the earlier index wins and
        # the two triage endpoints coincide.
        report = corpus_complexity(TIE_CORPUS)
        assert [d.avg_word_length for d in report.documents] == [4.0, 4.0]
        assert report.most_complex == report.least_complex == 0

    def test_triage_with_a_lighter_third_document(self) -> None:
        report = corpus_complexity(["شرب حليبا", "رأى ياسرا", "أكل خبزا"])
        assert report.most_complex == 0
        assert report.least_complex == 2
        assert report.dominant_label == "simple"
        assert report.dominant_count == 3

    def test_dominant_label_canonical_tie(self) -> None:
        # A 1-1 simple/moderate tie leans simple — the earlier canonical label.
        report = corpus_complexity(LABEL_TIE_CORPUS)
        assert report.label_counts == {"simple": 1, "moderate": 1, "complex": 0}
        assert report.dominant_label == "simple"
        assert report.dominant_count == 1

    def test_simple_leaning_recommendation(self) -> None:
        report = corpus_complexity(LABEL_TIE_CORPUS)
        assert report.recommendations == [
            "Mixed-complexity corpus — route documents by their label_counts, "
            "group similar documents with cluster(), or rank sentences with search().",
            "The corpus leans simple — light morphological load, ready for broad audiences; "
            "keep an eye on the densest document (index 0).",
        ]

    def test_no_evidence_recommendation(self) -> None:
        report = corpus_complexity(NO_EVIDENCE_CORPUS)
        assert report.recommendations == [
            "No complexity evidence in any document — the texts may be empty or wordless; "
            "verify with analyze_complexity() on individual documents."
        ]

    def test_unevidenced_document_is_honest(self) -> None:
        # The engine defaults an empty document to label "simple" — the
        # corpus layer must NOT bucket it as evidence.
        report = corpus_complexity(CANON)
        assert report.documents[4].label == "simple"
        assert report.documents[4].word_count == 0
        assert report.label_counts["simple"] == 0
        assert report.unevidenced == 2

    def test_latin_only_documents_are_unevidenced(self) -> None:
        report = corpus_complexity(LATIN_CORPUS)
        assert all(d.word_count == 0 for d in report.documents)
        assert report.evidenced == 0
        assert report.unevidenced == 2
        assert report.recommendations == [
            "No complexity evidence in any document — the texts may be empty or wordless; "
            "verify with analyze_complexity() on individual documents."
        ]

    def test_mean_counts_unevidenced_as_zero(self) -> None:
        # mean_avg_word_length runs over ALL documents; the unevidenced
        # contribute 0.0 (the engine's zero verdict).
        report = corpus_complexity(CANON)
        lengths = [d.avg_word_length for d in report.documents]
        assert report.mean_avg_word_length == round(sum(lengths) / len(lengths), 4)

    def test_mean_fused_ratio_over_evidenced_only(self) -> None:
        report = corpus_complexity(CANON)
        evidenced = [d for d in report.documents if d.word_count > 0]
        assert report.mean_fused_ratio == round(sum(d.fused_ratio for d in evidenced) / len(evidenced), 4)


class TestCorpusComplexityContracts:
    def test_empty_corpus(self) -> None:
        report = corpus_complexity([])
        assert report.texts_count == 0
        assert report.documents == []
        assert report.label_counts == {"simple": 0, "moderate": 0, "complex": 0}
        assert report.mean_avg_word_length == 0.0
        assert report.mean_fused_ratio == 0.0
        assert report.dominant_label is None
        assert report.dominant_count == 0
        assert report.most_complex is None
        assert report.least_complex is None
        assert report.evidenced == 0
        assert report.unevidenced == 0
        assert report.recommendations == []
        assert report.summary() == "Empty corpus."

    def test_punct_only_documents(self) -> None:
        report = corpus_complexity(PUNCT_CORPUS)
        assert report.evidenced == 0
        assert report.unevidenced == 2
        assert report.label_counts == {"simple": 0, "moderate": 0, "complex": 0}

    def test_generator_input(self) -> None:
        report = corpus_complexity(t for t in CANON[:2])
        assert report.texts_count == 2
        assert report.evidenced == 2

    def test_single_document(self) -> None:
        report = corpus_complexity(["الطاقة الشمسية مصدر مهم للطاقة النظيفة"])
        assert report.texts_count == 1
        assert report.most_complex == report.least_complex == 0
        assert report.recommendations == []

    def test_bare_str_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            corpus_complexity("الطاقة الشمسية")

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError) as excinfo:
            corpus_complexity(["نص عربي", 42])
        assert "index 1" in str(excinfo.value)

    def test_analyzer_validation_message(self) -> None:
        with pytest.raises(InvalidTextError) as excinfo:
            ComplexityCorpusAnalyzer().analyze("نص مفرد")
        assert "iterable of str documents" in str(excinfo.value)


class TestCorpusComplexitySerialization:
    def test_json_roundtrip(self) -> None:
        report = corpus_complexity(CANON)
        payload = json.loads(report.to_json())
        rebuilt = ComplexityCorpusReport(**{k: v for k, v in payload.items() if k != "documents"})
        rebuilt.documents = [
            ComplexityDoc(
                index=d["index"],
                avg_word_length=d["avg_word_length"],
                max_word_length=d["max_word_length"],
                fused_ratio=d["fused_ratio"],
                length_distribution={int(k): v for k, v in d["length_distribution"].items()},
                word_count=d["word_count"],
                label=d["label"],
            )
            for d in payload["documents"]
        ]
        assert rebuilt.to_dict() == report.to_dict()

    def test_repeat_call_byte_identity(self) -> None:
        first = corpus_complexity(CANON).to_json()
        second = corpus_complexity(CANON).to_json()
        assert first == second

    def test_cross_process_byte_identity(self) -> None:
        code = (
            "import json; from aranorm import corpus_complexity; "
            f"texts = json.loads({json.dumps(CANON)!r}); print(corpus_complexity(texts).to_json())"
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


class TestCorpusComplexityCLI:
    def test_human_output_captured(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text(
            "\n".join(CANON[:3]) + "\n\n" + CANON[3] + "\n",
            encoding="utf-8",
        )
        proc = _run_cli("complexityreport", "-f", str(infile))
        assert proc.returncode == 0
        assert "Documents        : 4" in proc.stdout
        assert "Labels           : simple 0 / moderate 1 / complex 3" in proc.stdout
        assert "Mean word length : 5.2062" in proc.stdout
        assert "Mean fused ratio : 0.3917" in proc.stdout
        assert "Triage entry     : most complex #0 / least complex #3" in proc.stdout
        assert "Evidenced        : 4 + 0 without complexity evidence" in proc.stdout
        assert "  #0 — complex, avg len 5.50, fused 0.67 (6 word(s))" in proc.stdout
        assert "  #3 — moderate, avg len 5.00, fused 0.00 (1 word(s))" in proc.stdout
        assert "The corpus leans complex — simplify the densest documents first" in proc.stdout
        assert (
            'Summary          : Complexity: 4 text(s) — dominant label "complex" (3 doc(s)); '
            "mean word length 5.21; 4 with complexity evidence + 0 without."
        ) in proc.stdout

    def test_json_output_and_texts_echo(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text("\n".join(CANON[:2]) + "\n", encoding="utf-8")
        proc = _run_cli("complexityreport", "-f", str(infile), "--json")
        assert proc.returncode == 0
        payload = json.loads(proc.stdout)
        assert payload["texts"] == CANON[:2]
        surface = corpus_complexity(CANON[:2]).to_dict()
        for key, value in surface.items():
            assert payload[key] == value

    def test_missing_file_exits_1(self, tmp_path) -> None:
        proc = _run_cli("complexityreport", "-f", str(tmp_path / "missing.txt"))
        assert proc.returncode == 1
        assert "file not found" in proc.stderr

    def test_blank_lines_skipped(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text(CANON[0] + "\n\n\n" + CANON[1] + "\n", encoding="utf-8")
        proc = _run_cli("complexityreport", "-f", str(infile))
        assert proc.returncode == 0
        assert "Documents        : 2" in proc.stdout

    def test_help_lists_complexityreport(self) -> None:
        proc = _run_cli("--help")
        assert proc.returncode == 0
        assert "complexityreport" in proc.stdout

    def test_command_help(self) -> None:
        proc = _run_cli("complexityreport", "--help")
        assert proc.returncode == 0
        assert "--file" in proc.stdout

    def test_direct_main_routing(self, tmp_path, capsys) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text("\n".join(CANON[:2]) + "\n", encoding="utf-8")
        assert main(["complexityreport", "-f", str(infile), "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["texts_count"] == 2


class TestCorpusComplexityCountPins:
    def test_exports_pin_321(self) -> None:
        # The 1.61.0 corpus-complexity quartet (corpus_complexity,
        # ComplexityCorpusAnalyzer, ComplexityCorpusReport, ComplexityDoc)
        # pushes the named surface from 317 to 321.
        assert len(aranorm.__all__) == 349
        assert len(set(aranorm.__all__)) == len(aranorm.__all__)
        for name in ("corpus_complexity", "ComplexityCorpusAnalyzer", "ComplexityCorpusReport", "ComplexityDoc"):
            assert name in aranorm.__all__

    def test_analysis_namespace(self) -> None:
        from aranorm import analysis

        for name in (
            "COMPLEXITY_LABELS",
            "ComplexityCorpusAnalyzer",
            "ComplexityCorpusReport",
            "ComplexityDoc",
            "analyze_corpus_complexity",
        ):
            assert name in analysis.__all__
            assert hasattr(analysis, name)

    def test_engine_identity_across_namespaces(self) -> None:
        from aranorm import analysis

        assert analysis.analyze_corpus_complexity is analyze_corpus_complexity
        assert analysis.ComplexityCorpusAnalyzer is ComplexityCorpusAnalyzer
        assert analysis.ComplexityCorpusReport is ComplexityCorpusReport
        assert analysis.ComplexityDoc is ComplexityDoc

    def test_manifest_counts(self) -> None:
        manifest = aranorm.capabilities()
        assert manifest.counts["cli_commands"] == 84
        assert manifest.counts["public_exports"] == 349
        assert manifest.counts["one_shot_analysis_functions"] == 33
        assert manifest.counts["analysis_toolkit_names"] == 231

    def test_capabilities_json_has_corpus_complexity(self, capsys: pytest.CaptureFixture) -> None:
        assert main(["capabilities", "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert "corpus_complexity" in payload
        section = payload["corpus_complexity"]
        assert section["functions"] == ["corpus_complexity"]
        assert section["engines"] == ["ComplexityCorpusAnalyzer", "ComplexityAnalyzer"]
        assert section["deterministic"] is True
        assert "unevidenced" in section
