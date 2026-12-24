"""Tests for the one-call corpus style surface (1.59.0).

Covers captured-output basics (values locked from real executions),
zero drift with the single-text style surface (``corpus_style`` ↔
``style``), the canonical per-label totals (the five register labels
always sum to ``evidenced``), the register split with the honest
``assumed_digital_count`` flag, the mean index, the dominant-label
canonical tie rule, the ``most_formal`` / ``most_casual`` triage entry
points with the earlier-index tie rule, the honest evidenced/unevidenced
split, serialization and ``summary()`` contracts, determinism (repeat-
call byte-identity and cross-process byte-identity under three
PYTHONHASHSEED values), empty/punct-only/single/generator contracts,
typed validation, CLI zero-drift (human, JSON, texts echo, missing
file, blank lines) and the exports/manifest count pins (317 exports,
76 commands).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

import aranorm
from aranorm import corpus_style
from aranorm.analysis.style_corpus import (
    STYLE_LABELS,
    StyleCorpusAnalyzer,
    StyleCorpusReport,
    StyleDoc,
    analyze_corpus_style,
)
from aranorm.cli import main
from aranorm.exceptions import InvalidTextError
from aranorm.style import style

CANON = [
    "كي ننجز لذا نبني وبالتالي نستمر في تنفيذ التوصيات",  # formal +0.15
    "يلا حبيبي شو الجديد ممتااااااز 😂🔥",  # informal -0.59
    "لدي هنا خطة العمل والتي تنظم المهام لذا نبدأ بها صباح كل يوم من أيام الأسبوع",  # semi_formal +0.05625
    "هذه رحلة طويلة جداً عبر البحار يعني مغامرة لا تنسى مع الأصدقاء",  # mixed -0.0333
    "مرحبا",  # zero evidence — neutral digital default
    "",  # zero evidence
    "Hello world",  # zero evidence
]

# formal (1) vs informal (1) tie → the earlier canonical label (formal) wins.
LABEL_TIE_CORPUS = [
    "كي ننجز لذا نبني وبالتالي نستمر في تنفيذ التوصيات",
    "يلا حبيبي شو الجديد ممتااااااز 😂🔥",
]

# Two identical documents → same index; the earlier index wins both triage entries.
TIE_INDEX_CORPUS = ["يلا حبيبي شو الجديد"] * 2

UNIFORM_CORPUS = ["كي ننجز لذا نبني وبالتالي نستمر في تنفيذ التوصيات"] * 3

# Emoji-only chat register: strong digital signals pull the index to -0.35,
# which lands in the informal band — the informal-dominant corpus.
INFORMAL_DOMINANT_CORPUS = ["يلا حبيبي شو الجديد"] * 2 + ["يعني ماشي بس خلاص ونشوف"]

# Evidenced digital documents: one emoji over a long neutral text keeps the
# digital density weak (index ≈ -0.026) — inside the digital band WITH evidence.
_LONG_NEUTRAL = ("النص العربي الطويل يعالج مواضيع كثيرة متنوعة ") * 30
DIGITAL_DOMINANT_CORPUS = [_LONG_NEUTRAL + "🙂", _LONG_NEUTRAL + "🙂"]

NO_EVIDENCE_CORPUS = ["...", "!!! ؟؟؟", ""]

PUNCT_CORPUS = ["...", "!!! ؟؟؟"]


def _run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "aranorm.cli", *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestCorpusStyleCapturedOutputs:
    def test_corpus_counts(self) -> None:
        report = corpus_style(CANON)
        assert report.texts_count == 7

    def test_label_totals_canonical_order(self) -> None:
        report = corpus_style(CANON)
        assert list(report.label_counts.keys()) == list(STYLE_LABELS)
        assert report.label_counts == {
            "formal": 1,
            "semi_formal": 1,
            "informal": 1,
            "mixed": 1,
            "digital": 0,
        }
        # the five buckets always sum to evidenced — unevidenced never bucketed
        assert sum(report.label_counts.values()) == report.evidenced == 4
        assert report.unevidenced == 3

    def test_register_split_captured(self) -> None:
        report = corpus_style(CANON)
        assert report.formal_side == 2
        assert report.casual_side == 1
        assert report.mixed_count == 1
        assert report.formal_side + report.casual_side + report.mixed_count == report.evidenced
        assert report.formal_side == report.label_counts["formal"] + report.label_counts["semi_formal"]
        assert report.casual_side == report.label_counts["informal"] + report.label_counts["digital"]
        assert report.mixed_count == report.label_counts["mixed"]

    def test_corpus_aggregates_captured(self) -> None:
        report = corpus_style(CANON)
        assert report.mean_index == -0.0596
        assert report.most_formal == 0
        assert report.most_casual == 1

    def test_dominant_label_captured(self) -> None:
        report = corpus_style(CANON)
        assert report.dominant_label == "formal"
        assert report.dominant_count == 1

    def test_assumed_digital_is_the_zero_evidence_count(self) -> None:
        report = corpus_style(CANON)
        # indices 4/5/6 carry zero evidence → the engine's neutral digital default
        assert report.assumed_digital_count == report.unevidenced == 3
        for idx in (4, 5, 6):
            assert report.documents[idx].label == "digital"
            assert report.documents[idx].style_index == 0.0
            assert report.documents[idx].formal_count == 0
            assert report.documents[idx].colloquial_count == 0
            assert report.documents[idx].digital_hits == 0
            assert report.documents[idx].emoji_count == 0

    def test_summary_line_captured(self) -> None:
        report = corpus_style(CANON)
        assert report.summary() == (
            'Style: 7 text(s) — dominant label "formal" (1 doc(s)); '
            "2 formal-side + 1 casual-side + 1 mixed; 4 with register evidence + 3 without."
        )

    def test_recommendations_captured(self) -> None:
        report = corpus_style(CANON)
        assert report.recommendations == [
            "3 document(s) carry no register evidence (the engine's neutral digital default at "
            "index 0.0) — assumed, not measured; review them individually with style().",
            "Mixed-register corpus — route documents by their label_counts, group same-register "
            "documents with cluster(), or rank sentences with search().",
            "The corpus mixes registers (2 formal-side + 1 casual-side + 1 mixed) — keep the two "
            "registers separate for MSA-trained models or normalize the casual documents first.",
            "Triangulate the register spread at document #0 (most formal, index +0.15) and #1 "
            "(most casual, index -0.59).",
        ]

    def test_documents_captured(self) -> None:
        report = corpus_style(CANON)
        rows = [
            (d.index, d.label, round(d.style_index, 4), d.formal_count, d.colloquial_count) for d in report.documents
        ]
        assert rows == [
            (0, "formal", 0.15, 3, 0),
            (1, "informal", -0.59, 0, 3),
            (2, "semi_formal", 0.0563, 2, 0),
            (3, "mixed", -0.0333, 0, 1),
            (4, "digital", 0.0, 0, 0),
            (5, "digital", 0.0, 0, 0),
            (6, "digital", 0.0, 0, 0),
        ]

    def test_full_doc_dict_captured(self) -> None:
        report = corpus_style(CANON)
        assert report.documents[1].to_dict() == {
            "index": 1,
            "label": "informal",
            "style_index": -0.59,
            "signals": {"formal_markers": 0.0, "colloquial_markers": 0.6, "digital_signals": 1.0},
            "formal_count": 0,
            "colloquial_count": 3,
            "digital_hits": 2,
            "emoji_count": 2,
        }

    def test_evidenced_digital_documents_bucketed(self) -> None:
        report = corpus_style(DIGITAL_DOMINANT_CORPUS)
        # weak digital density over a long text → digital band WITH emoji evidence
        assert report.label_counts["digital"] == 2
        assert report.evidenced == 2
        assert report.unevidenced == 0
        assert report.assumed_digital_count == 0
        assert report.dominant_label == "digital"


class TestCorpusStyleZeroDrift:
    def test_per_document_matches_style(self) -> None:
        report = corpus_style(CANON)
        for doc, text in zip(report.documents, CANON):
            expected = style(text).to_dict()
            actual = doc.to_dict()
            assert actual["label"] == expected["label"]
            assert actual["style_index"] == expected["style_index"]
            assert actual["signals"] == expected["signals"]
            assert actual["emoji_count"] == expected["emoji_count"]
            assert actual["formal_count"] == len(expected["formal_words"])
            assert actual["colloquial_count"] == len(expected["colloquial_words"])
            assert actual["digital_hits"] == len(expected["elongations"])

    def test_surface_identity(self) -> None:
        a = corpus_style(CANON)
        b = analyze_corpus_style(CANON)
        assert a.to_dict() == b.to_dict()

    def test_analyzer_engine_identity(self) -> None:
        a = StyleCorpusAnalyzer().analyze(CANON)
        b = corpus_style(CANON)
        assert a.to_dict() == b.to_dict()

    def test_type_is_exported_report(self) -> None:
        report = corpus_style(CANON)
        assert isinstance(report, StyleCorpusReport)
        assert isinstance(report.documents[0], StyleDoc)


class TestCorpusStyleSemantics:
    def test_dominant_label_canonical_tie(self) -> None:
        report = corpus_style(LABEL_TIE_CORPUS)
        assert report.label_counts["formal"] == 1
        assert report.label_counts["informal"] == 1
        # formal sits before informal in the canonical label order
        assert report.dominant_label == "formal"
        assert report.dominant_count == 1

    def test_dominant_label_none_when_no_evidence(self) -> None:
        report = corpus_style(NO_EVIDENCE_CORPUS)
        assert report.dominant_label is None
        assert report.dominant_count == 0

    def test_triage_earlier_index_tie(self) -> None:
        report = corpus_style(TIE_INDEX_CORPUS)
        assert round(report.documents[0].style_index, 4) == round(report.documents[1].style_index, 4) == -0.3
        # both triage entries point to the earlier index
        assert report.most_formal == 0
        assert report.most_casual == 0

    def test_triage_none_when_no_evidence(self) -> None:
        report = corpus_style(NO_EVIDENCE_CORPUS)
        assert report.most_formal is None
        assert report.most_casual is None

    def test_uniform_register_recommendation(self) -> None:
        report = corpus_style(UNIFORM_CORPUS)
        assert report.label_counts["formal"] == 3
        assert report.dominant_label == "formal"
        assert report.most_formal == 0
        assert report.most_casual == 0
        # same-index documents collapse the triage pointers into one entry
        assert report.recommendations == [
            'The corpus reads uniformly "formal" — route it as a uniform-register collection '
            "or inspect the wording with search()."
        ]

    def test_informal_dominant_recommendation(self) -> None:
        report = corpus_style(INFORMAL_DOMINANT_CORPUS)
        assert report.label_counts["informal"] == 3
        assert report.dominant_label == "informal"
        assert report.recommendations == [
            'The corpus reads uniformly "informal" — route it as a uniform-register collection '
            "or inspect the wording with search().",
            "The corpus leans informal dialectal — run normalize() on the informal documents "
            "before feeding MSA-trained models.",
            "Triangulate the register spread at document #0 (most formal, index -0.30) and #2 "
            "(most casual, index -0.32).",
        ]

    def test_digital_dominant_recommendation(self) -> None:
        report = corpus_style(DIGITAL_DOMINANT_CORPUS)
        assert report.dominant_label == "digital"
        assert report.recommendations == [
            'The corpus reads uniformly "digital" — route it as a uniform-register collection '
            "or inspect the wording with search().",
            "The corpus leans digital chat register — strip emoji and elongations with "
            "normalize() before feeding MSA-trained models.",
        ]

    def test_mixed_register_recommendation(self) -> None:
        report = corpus_style(LABEL_TIE_CORPUS)
        assert report.formal_side == 1
        assert report.casual_side == 1
        assert report.recommendations == [
            "Mixed-register corpus — route documents by their label_counts, group same-register "
            "documents with cluster(), or rank sentences with search().",
            "The corpus mixes registers (1 formal-side + 1 casual-side + 0 mixed) — keep the two "
            "registers separate for MSA-trained models or normalize the casual documents first.",
            "Triangulate the register spread at document #0 (most formal, index +0.15) and #1 "
            "(most casual, index -0.59).",
        ]

    def test_no_evidence_recommendation(self) -> None:
        report = corpus_style(NO_EVIDENCE_CORPUS)
        assert report.evidenced == 0
        assert report.unevidenced == 3
        assert report.recommendations == [
            "No register evidence in any document — the texts may be empty, neutral prose or "
            "non-Arabic; verify with style() on individual documents."
        ]

    def test_unevidenced_document_is_honest(self) -> None:
        report = corpus_style(CANON)
        # the neutral and empty documents carry the digital default —
        # without register evidence, never a confident verdict
        assert report.unevidenced == 3
        assert report.assumed_digital_count == 3

    def test_mean_index_counts_unevidenced_as_zero(self) -> None:
        report = corpus_style(CANON)
        # (0.15 - 0.59 + 0.05625 - 0.033333 + 0 + 0 + 0) / 7 = -0.0596
        assert report.mean_index == -0.0596


class TestCorpusStyleContracts:
    def test_empty_corpus(self) -> None:
        report = corpus_style([])
        assert report.texts_count == 0
        assert report.documents == []
        assert report.dominant_label is None
        assert report.dominant_count == 0
        assert report.most_formal is None
        assert report.most_casual is None
        assert report.evidenced == 0
        assert report.unevidenced == 0
        assert report.mean_index == 0.0
        assert report.formal_side == 0
        assert report.casual_side == 0
        assert report.mixed_count == 0
        assert report.assumed_digital_count == 0
        # the canonical all-zero label skeleton
        assert report.label_counts == {label: 0 for label in STYLE_LABELS}
        assert report.recommendations == []
        assert report.summary() == "Empty corpus."

    def test_punct_only_documents(self) -> None:
        report = corpus_style(PUNCT_CORPUS)
        assert report.texts_count == 2
        assert all(doc.label == "digital" and doc.style_index == 0.0 for doc in report.documents)
        assert report.evidenced == 0
        assert report.unevidenced == 2
        assert report.dominant_label is None

    def test_generator_input(self) -> None:
        report = corpus_style(text for text in CANON)
        assert report.texts_count == 7
        assert report.to_dict() == corpus_style(CANON).to_dict()

    def test_single_document(self) -> None:
        report = corpus_style(["كي ننجز لذا نبني وبالتالي نستمر في تنفيذ التوصيات"])
        assert report.texts_count == 1
        assert report.dominant_label == "formal"
        assert report.most_formal == 0
        assert report.most_casual == 0
        assert report.mean_index == 0.15
        # no corpus-level routing advice for a single document
        assert report.recommendations == []

    def test_bare_str_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            corpus_style("كي ننجز لذا نبني")

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError) as excinfo:
            corpus_style(["نص عربي", 42])
        assert "index 1" in str(excinfo.value)

    def test_analyzer_validation_message(self) -> None:
        with pytest.raises(InvalidTextError):
            StyleCorpusAnalyzer().analyze("one bare str")


class TestCorpusStyleSerialization:
    def test_json_roundtrip(self) -> None:
        report = corpus_style(CANON)
        payload = json.loads(report.to_json())
        rebuilt = StyleCorpusReport(**{k: v for k, v in payload.items() if k != "documents"})
        rebuilt.documents = [
            StyleDoc(
                index=d["index"],
                label=d["label"],
                style_index=d["style_index"],
                formal_markers=d["signals"]["formal_markers"],
                colloquial_markers=d["signals"]["colloquial_markers"],
                digital_signals=d["signals"]["digital_signals"],
                formal_count=d["formal_count"],
                colloquial_count=d["colloquial_count"],
                digital_hits=d["digital_hits"],
                emoji_count=d["emoji_count"],
            )
            for d in payload["documents"]
        ]
        assert rebuilt.to_dict() == report.to_dict()

    def test_repeat_call_byte_identity(self) -> None:
        first = corpus_style(CANON).to_json()
        second = corpus_style(CANON).to_json()
        assert first == second

    def test_cross_process_byte_identity(self) -> None:
        code = (
            "import json; from aranorm import corpus_style; "
            f"texts = json.loads({json.dumps(CANON)!r}); print(corpus_style(texts).to_json())"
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


class TestCorpusStyleCLI:
    def test_human_output_captured(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        # 3 documents + one blank line + one repeat → 4 documents (blank skipped)
        infile.write_text("\n".join(CANON[:3]) + "\n\n" + CANON[3] + "\n", encoding="utf-8")
        proc = _run_cli("stylereport", "-f", str(infile))
        assert proc.returncode == 0
        assert "Documents        : 4" in proc.stdout
        assert "Dominant label   : formal (1 doc(s))" in proc.stdout
        assert "Register split   : 2 formal-side + 1 casual-side + 1 mixed" in proc.stdout
        assert "Assumed digital  : 0 (neutral-band default, not measured)" in proc.stdout
        assert "Mean index       : -0.10" in proc.stdout
        assert "Triage entry     : most formal #0 / most casual #1" in proc.stdout
        assert "Evidenced        : 4 + 0 without register evidence" in proc.stdout
        assert "  formal      : 1" in proc.stdout
        assert "  digital     : 0" in proc.stdout
        assert "  #0 — formal +0.15" in proc.stdout
        assert "  #1 — informal -0.59" in proc.stdout
        assert "  #2 — semi_formal +0.06" in proc.stdout
        assert (
            'Summary          : Style: 4 text(s) — dominant label "formal" (1 doc(s)); '
            "2 formal-side + 1 casual-side + 1 mixed; 4 with register evidence + 0 without."
        ) in proc.stdout

    def test_json_output_and_texts_echo(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text("\n".join(CANON[:2]) + "\n", encoding="utf-8")
        proc = _run_cli("stylereport", "-f", str(infile), "--json")
        assert proc.returncode == 0
        payload = json.loads(proc.stdout)
        assert payload["texts"] == CANON[:2]
        surface = corpus_style(CANON[:2]).to_dict()
        for key, value in surface.items():
            assert payload[key] == value

    def test_missing_file_exits_1(self, tmp_path) -> None:
        proc = _run_cli("stylereport", "-f", str(tmp_path / "missing.txt"))
        assert proc.returncode == 1
        assert "file not found" in proc.stderr

    def test_blank_lines_skipped(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text(CANON[0] + "\n\n\n" + CANON[1] + "\n", encoding="utf-8")
        proc = _run_cli("stylereport", "-f", str(infile))
        assert proc.returncode == 0
        assert "Documents        : 2" in proc.stdout

    def test_help_lists_stylereport(self) -> None:
        proc = _run_cli("--help")
        assert proc.returncode == 0
        assert "stylereport" in proc.stdout

    def test_command_help(self) -> None:
        proc = _run_cli("stylereport", "--help")
        assert proc.returncode == 0
        assert "--file" in proc.stdout

    def test_direct_main_routing(self, tmp_path, capsys) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text("\n".join(CANON[:2]) + "\n", encoding="utf-8")
        assert main(["stylereport", "-f", str(infile), "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["texts_count"] == 2


class TestCorpusStyleCountPins:
    def test_exports_pin_313(self) -> None:
        # The 1.59.0 corpus-style quartet (corpus_style,
        # StyleCorpusAnalyzer, StyleCorpusReport, StyleDoc) pushes
        # the named surface from 309 to 313.
        assert len(aranorm.__all__) == 317
        assert len(set(aranorm.__all__)) == len(aranorm.__all__)
        for name in ("corpus_style", "StyleCorpusAnalyzer", "StyleCorpusReport", "StyleDoc"):
            assert name in aranorm.__all__

    def test_analysis_namespace(self) -> None:
        from aranorm import analysis

        for name in (
            "STYLE_LABELS",
            "StyleCorpusAnalyzer",
            "StyleCorpusReport",
            "StyleDoc",
            "analyze_corpus_style",
        ):
            assert name in analysis.__all__
            assert hasattr(analysis, name)
        assert STYLE_LABELS == ("formal", "semi_formal", "informal", "mixed", "digital")

    def test_engine_identity_across_namespaces(self) -> None:
        from aranorm import analysis

        assert analysis.analyze_corpus_style is analyze_corpus_style
        assert analysis.StyleCorpusAnalyzer is StyleCorpusAnalyzer
        assert analysis.StyleCorpusReport is StyleCorpusReport
        assert analysis.StyleDoc is StyleDoc

    def test_manifest_counts(self) -> None:
        manifest = aranorm.capabilities()
        assert manifest.counts["cli_commands"] == 76
        assert manifest.counts["public_exports"] == 317
        assert manifest.counts["one_shot_analysis_functions"] == 33

    def test_capabilities_json_has_corpus_style(self, capsys: pytest.CaptureFixture) -> None:
        assert main(["capabilities", "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert "corpus_style" in payload
        section = payload["corpus_style"]
        assert section["functions"] == ["corpus_style"]
        assert section["engines"] == ["StyleCorpusAnalyzer", "StyleAnalyzer"]
        assert section["deterministic"] is True
        assert "assumed_digital" in section
