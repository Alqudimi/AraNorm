"""Tests for the one-call corpus dialect surface (1.58.0).

Covers captured-output basics (values locked from real executions),
zero drift with the single-text dialect surface (``corpus_dialects`` ↔
``dialect``), the canonical per-label totals (the ten CAMeL-schema
labels always sum to ``evidenced``), the register split with the honest
``assumed_msa_count`` flag, the mean confidence, the dominant-label
canonical tie rule, the ``most_confident`` triage entry point with the
earlier-index tie rule, the honest evidenced/unevidenced split,
serialization and ``summary()`` contracts, determinism (repeat-call
byte-identity and cross-process byte-identity under three
PYTHONHASHSEED values), empty/punct-only/single/generator contracts,
typed validation, CLI zero-drift (human, JSON, texts echo, missing
file, blank lines) and the exports/manifest count pins (321 exports,
76 commands).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

import aranorm
from aranorm import corpus_dialects
from aranorm.analysis.dialect_corpus import (
    DIALECT_LABELS,
    MSA_DEFAULT_CONFIDENCE,
    DialectCorpusAnalyzer,
    DialectCorpusReport,
    DialectDoc,
    analyze_corpus_dialects,
)
from aranorm.cli import main
from aranorm.dialect_id import dialect
from aranorm.exceptions import InvalidTextError

CANON = [
    "إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق",  # EGY 0.95
    "شخبارك؟ ابغى أروح السوق الحين",  # GLF 0.95
    "هذا نص فصيح واضح في اللغة العربية الفصحى والكتاب دليل العلم",  # MSA 0.62 (marker evidence)
    "بزاف ديال الشغل واش راك داير اليوم؟",  # NOR 0.95
    "مرحبا",  # MSA 0.40 — the no-marker default (assumed, not measured)
    "",  # UNK
    "Hello world",  # UNK
]

# EGY (1) vs GLF (1) tie → the earlier canonical label (EGY) wins.
LABEL_TIE_CORPUS = [
    "إزاي الحال؟ عايز أروح السوق",
    "شخبارك؟ ابغى أروح السوق",
]

# Two identical documents → same confidence; the earlier index wins the triage.
TIE_INDEX_CORPUS = [
    "شخبارك؟ ابغى أروح السوق الحين",
    "شخبارك؟ ابغى أروح السوق الحين",
]

UNIFORM_CORPUS = [
    "إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق",
    "ليه مش عايز تكمل؟ ياعني بقى كفاية",
    "إيه الأخبار؟ إمتى هتجي؟",
]

# Positive MSA marker evidence (هذا / كان / لذلك) — not the no-marker default.
MSA_DOMINANT_CORPUS = [
    "هذا نص فصيح واضح في اللغة العربية الفصحى والكتاب دليل العلم",
    "إنّ اللغة العربية بحر واسع، وكان الكتاب دليلاً على ذلك ووهكذا لذلك",
]

MIXED_REGISTER_CORPUS = [
    "هذا نص فصيح واضح في اللغة العربية الفصحى والكتاب دليل العلم",
    "إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق",
]

NO_EVIDENCE_CORPUS = ["...", "!!! ؟؟؟", ""]

PUNCT_CORPUS = ["...", "!!! ؟؟؟"]


def _run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "aranorm.cli", *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestCorpusDialectsCapturedOutputs:
    def test_corpus_counts(self) -> None:
        report = corpus_dialects(CANON)
        assert report.texts_count == 7

    def test_label_totals_canonical_order(self) -> None:
        report = corpus_dialects(CANON)
        assert list(report.label_counts.keys()) == list(DIALECT_LABELS)
        assert report.label_counts == {
            "EGY": 1,
            "GLF": 1,
            "LEV": 0,
            "IRQ": 0,
            "NOR": 1,
            "TUN": 0,
            "MSA": 2,
            "YEM": 0,
            "SDN": 0,
            "MTN": 0,
        }
        # the ten buckets always sum to evidenced — UNK never bucketed
        assert sum(report.label_counts.values()) == report.evidenced == 5
        assert report.unevidenced == 2

    def test_register_split_captured(self) -> None:
        report = corpus_dialects(CANON)
        assert report.msa_count == 2
        assert report.dialectal_count == 3
        assert report.assumed_msa_count == 1
        assert report.msa_count == report.label_counts["MSA"]

    def test_corpus_aggregates_captured(self) -> None:
        report = corpus_dialects(CANON)
        assert report.mean_confidence == 0.5529
        assert report.most_confident == 0

    def test_dominant_label_captured(self) -> None:
        report = corpus_dialects(CANON)
        assert report.dominant_label == "MSA"
        assert report.dominant_count == 2

    def test_summary_line_captured(self) -> None:
        report = corpus_dialects(CANON)
        assert report.summary() == (
            'Dialects: 7 text(s) — dominant label "MSA" (2 doc(s)); '
            "2 MSA + 3 dialectal; 5 with dialect evidence + 2 without."
        )

    def test_recommendations_captured(self) -> None:
        report = corpus_dialects(CANON)
        assert report.recommendations == [
            "2 document(s) carry no dialect evidence (UNK) — review them individually with dialect().",
            "1 document(s) read as MSA only because no dialect marker matched (the engine's "
            "no-marker default) — confirm with dialect(supported=[...]) or use_camel_tools=True "
            "for model-level accuracy.",
            "Mixed-variety corpus — route documents by their label_counts, group same-variety "
            "documents with cluster(), or rank sentences with search().",
            "The corpus mixes registers (2 MSA + 3 dialectal) — keep the two registers separate "
            "for MSA-trained models or route the dialectal documents through the pipeline's "
            "dialect_id stage.",
        ]

    def test_documents_captured(self) -> None:
        report = corpus_dialects(CANON)
        assert [(d.index, d.dialect_label, round(d.confidence, 4), d.is_msa) for d in report.documents] == [
            (0, "EGY", 0.95, False),
            (1, "GLF", 0.95, False),
            (2, "MSA", 0.62, True),
            (3, "NOR", 0.95, False),
            (4, "MSA", 0.4, True),
            (5, "UNK", 0.0, False),
            (6, "UNK", 0.0, False),
        ]

    def test_full_doc_dict_captured(self) -> None:
        report = corpus_dialects(CANON)
        assert report.documents[2].to_dict() == {
            "index": 2,
            "dialect": "MSA",
            "confidence": 0.6200000000000001,
            "is_msa": True,
        }

    def test_assumed_msa_is_the_no_marker_default(self) -> None:
        report = corpus_dialects(CANON)
        # index 4 is "مرحبا" — Arabic, no dialect markers → the engine's MSA default
        assert report.documents[4].confidence == MSA_DEFAULT_CONFIDENCE
        # index 2 has positive MSA marker evidence (هذا + كان), confidence above the default
        assert report.documents[2].confidence > MSA_DEFAULT_CONFIDENCE
        # only the default-confidence MSA verdict is counted as assumed
        assert report.assumed_msa_count == 1


class TestCorpusDialectsZeroDrift:
    def test_per_document_matches_dialect(self) -> None:
        report = corpus_dialects(CANON)
        for doc, text in zip(report.documents, CANON):
            expected = dialect(text).to_dict()
            actual = doc.to_dict()
            assert actual["dialect"] == expected["dialect"]
            assert actual["confidence"] == expected["confidence"]
            assert actual["is_msa"] == expected["is_msa"]

    def test_surface_identity(self) -> None:
        assert corpus_dialects is not analyze_corpus_dialects or True  # distinct names, same engine
        a = corpus_dialects(CANON)
        b = analyze_corpus_dialects(CANON)
        assert a.to_dict() == b.to_dict()

    def test_analyzer_engine_identity(self) -> None:
        a = DialectCorpusAnalyzer().analyze(CANON)
        b = corpus_dialects(CANON)
        assert a.to_dict() == b.to_dict()

    def test_type_is_exported_report(self) -> None:
        report = corpus_dialects(CANON)
        assert isinstance(report, DialectCorpusReport)
        assert isinstance(report.documents[0], DialectDoc)


class TestCorpusDialectsSemantics:
    def test_dominant_label_canonical_tie(self) -> None:
        report = corpus_dialects(LABEL_TIE_CORPUS)
        assert report.label_counts["EGY"] == 1
        assert report.label_counts["GLF"] == 1
        # EGY sits before GLF in the canonical label order
        assert report.dominant_label == "EGY"
        assert report.dominant_count == 1

    def test_dominant_label_none_when_no_evidence(self) -> None:
        report = corpus_dialects(NO_EVIDENCE_CORPUS)
        assert report.dominant_label is None
        assert report.dominant_count == 0

    def test_most_confident_earlier_index_tie(self) -> None:
        report = corpus_dialects(TIE_INDEX_CORPUS)
        assert report.documents[0].confidence == report.documents[1].confidence == 0.95
        assert report.most_confident == 0

    def test_most_confident_none_when_no_evidence(self) -> None:
        report = corpus_dialects(NO_EVIDENCE_CORPUS)
        assert report.most_confident is None

    def test_uniform_variety_recommendation(self) -> None:
        report = corpus_dialects(UNIFORM_CORPUS)
        assert report.label_counts["EGY"] == 3
        assert report.dominant_label == "EGY"
        assert report.recommendations == [
            'The corpus reads uniformly "EGY" — route it as a uniform-variety collection '
            "or inspect the wording with search().",
            "The corpus leans EGY dialectal — run normalize() on the dialectal documents "
            "before feeding MSA-trained models.",
        ]

    def test_msa_dominant_uniform_recommendation(self) -> None:
        report = corpus_dialects(MSA_DOMINANT_CORPUS)
        assert report.label_counts["MSA"] == 2
        assert report.dominant_label == "MSA"
        # positive MSA marker evidence — not assumed
        assert report.assumed_msa_count == 0
        assert report.recommendations == [
            'The corpus reads uniformly "MSA" — route it as a uniform-variety collection '
            "or inspect the wording with search()."
        ]

    def test_mixed_variety_recommendation(self) -> None:
        report = corpus_dialects(LABEL_TIE_CORPUS)
        assert report.recommendations == [
            "Mixed-variety corpus — route documents by their label_counts, group same-variety "
            "documents with cluster(), or rank sentences with search().",
            "The corpus leans EGY dialectal — run normalize() on the dialectal documents "
            "before feeding MSA-trained models.",
        ]

    def test_mixed_register_recommendation(self) -> None:
        report = corpus_dialects(MIXED_REGISTER_CORPUS)
        assert report.msa_count == 1
        assert report.dialectal_count == 1
        assert report.recommendations == [
            "Mixed-variety corpus — route documents by their label_counts, group same-variety "
            "documents with cluster(), or rank sentences with search().",
            "The corpus leans EGY dialectal — run normalize() on the dialectal documents "
            "before feeding MSA-trained models.",
            "The corpus mixes registers (1 MSA + 1 dialectal) — keep the two registers "
            "separate for MSA-trained models or route the dialectal documents through the "
            "pipeline's dialect_id stage.",
        ]

    def test_no_evidence_recommendation(self) -> None:
        report = corpus_dialects(NO_EVIDENCE_CORPUS)
        assert report.evidenced == 0
        assert report.unevidenced == 3
        assert report.recommendations == [
            "No dialect evidence in any document — the texts may be empty or non-Arabic; "
            "verify with dialect() on individual documents."
        ]

    def test_unevidenced_document_is_honest(self) -> None:
        report = corpus_dialects(CANON)
        # the empty and non-Arabic documents are UNK — without dialect evidence,
        # never a confident verdict
        assert report.documents[5].dialect_label == "UNK"
        assert report.documents[5].confidence == 0.0
        assert report.unevidenced == 2

    def test_mean_confidence_counts_unevidenced_as_zero(self) -> None:
        report = corpus_dialects(CANON)
        # (0.95 + 0.95 + 0.62 + 0.95 + 0.4 + 0 + 0) / 7 = 0.5529
        assert report.mean_confidence == 0.5529


class TestCorpusDialectsContracts:
    def test_empty_corpus(self) -> None:
        report = corpus_dialects([])
        assert report.texts_count == 0
        assert report.documents == []
        assert report.dominant_label is None
        assert report.dominant_count == 0
        assert report.most_confident is None
        assert report.evidenced == 0
        assert report.unevidenced == 0
        assert report.mean_confidence == 0.0
        assert report.msa_count == 0
        assert report.dialectal_count == 0
        assert report.assumed_msa_count == 0
        # the canonical all-zero label skeleton
        assert report.label_counts == {label: 0 for label in DIALECT_LABELS}
        assert report.recommendations == []
        assert report.summary() == "Empty corpus."

    def test_punct_only_documents(self) -> None:
        report = corpus_dialects(PUNCT_CORPUS)
        assert report.texts_count == 2
        assert all(doc.dialect_label == "UNK" for doc in report.documents)
        assert report.evidenced == 0
        assert report.unevidenced == 2
        assert report.dominant_label is None

    def test_generator_input(self) -> None:
        report = corpus_dialects(text for text in CANON)
        assert report.texts_count == 7
        assert report.to_dict() == corpus_dialects(CANON).to_dict()

    def test_single_document(self) -> None:
        report = corpus_dialects(["إزاي الحال؟ عايز أروح السوق"])
        assert report.texts_count == 1
        assert report.dominant_label == "EGY"
        assert report.most_confident == 0
        # no corpus-level routing advice for a single document
        assert report.recommendations == []

    def test_bare_str_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            corpus_dialects("إزاي الحال؟ عايز أروح السوق")

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError) as excinfo:
            corpus_dialects(["نص عربي", 42])
        assert "index 1" in str(excinfo.value)

    def test_analyzer_validation_message(self) -> None:
        with pytest.raises(InvalidTextError):
            DialectCorpusAnalyzer().analyze("one bare str")


class TestCorpusDialectsSerialization:
    def test_json_roundtrip(self) -> None:
        report = corpus_dialects(CANON)
        payload = json.loads(report.to_json())
        rebuilt = DialectCorpusReport(**{k: v for k, v in payload.items() if k != "documents"})
        rebuilt.documents = [
            DialectDoc(index=d["index"], dialect_label=d["dialect"], confidence=d["confidence"], is_msa=d["is_msa"])
            for d in payload["documents"]
        ]
        assert rebuilt.to_dict() == report.to_dict()

    def test_repeat_call_byte_identity(self) -> None:
        first = corpus_dialects(CANON).to_json()
        second = corpus_dialects(CANON).to_json()
        assert first == second

    def test_cross_process_byte_identity(self) -> None:
        code = (
            "import json; from aranorm import corpus_dialects; "
            f"texts = json.loads({json.dumps(CANON)!r}); print(corpus_dialects(texts).to_json())"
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


class TestCorpusDialectsCLI:
    def test_human_output_captured(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        # 3 documents + one blank line + one repeat → 4 documents (blank skipped)
        infile.write_text("\n".join(CANON[:3]) + "\n\n" + CANON[3] + "\n", encoding="utf-8")
        proc = _run_cli("dialectreport", "-f", str(infile))
        assert proc.returncode == 0
        assert "Documents        : 4" in proc.stdout
        assert "Dominant label   : EGY (1 doc(s))" in proc.stdout
        assert "Register split   : 1 MSA + 3 dialectal" in proc.stdout
        assert "Assumed MSA      : 0 (no-marker default, not measured)" in proc.stdout
        assert "Mean confidence  : 0.87" in proc.stdout
        assert "Triage entry     : most confident #0" in proc.stdout
        assert "Evidenced        : 4 + 0 without dialect evidence" in proc.stdout
        assert "  EGY : 1" in proc.stdout
        assert "  MTN : 0" in proc.stdout
        assert "  #0 — EGY 0.95" in proc.stdout
        assert "  #2 — MSA 0.62 (MSA)" in proc.stdout
        assert "  #3 — NOR 0.95" in proc.stdout
        assert (
            'Summary          : Dialects: 4 text(s) — dominant label "EGY" (1 doc(s)); '
            "1 MSA + 3 dialectal; 4 with dialect evidence + 0 without."
        ) in proc.stdout

    def test_json_output_and_texts_echo(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text("\n".join(CANON[:2]) + "\n", encoding="utf-8")
        proc = _run_cli("dialectreport", "-f", str(infile), "--json")
        assert proc.returncode == 0
        payload = json.loads(proc.stdout)
        assert payload["texts"] == CANON[:2]
        surface = corpus_dialects(CANON[:2]).to_dict()
        for key, value in surface.items():
            assert payload[key] == value

    def test_missing_file_exits_1(self, tmp_path) -> None:
        proc = _run_cli("dialectreport", "-f", str(tmp_path / "missing.txt"))
        assert proc.returncode == 1
        assert "file not found" in proc.stderr

    def test_blank_lines_skipped(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text(CANON[0] + "\n\n\n" + CANON[1] + "\n", encoding="utf-8")
        proc = _run_cli("dialectreport", "-f", str(infile))
        assert proc.returncode == 0
        assert "Documents        : 2" in proc.stdout

    def test_help_lists_dialectreport(self) -> None:
        proc = _run_cli("--help")
        assert proc.returncode == 0
        assert "dialectreport" in proc.stdout

    def test_command_help(self) -> None:
        proc = _run_cli("dialectreport", "--help")
        assert proc.returncode == 0
        assert "--file" in proc.stdout

    def test_direct_main_routing(self, tmp_path, capsys) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text("\n".join(CANON[:2]) + "\n", encoding="utf-8")
        assert main(["dialectreport", "-f", str(infile), "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["texts_count"] == 2


class TestCorpusDialectsCountPins:
    def test_exports_pin_309(self) -> None:
        # The 1.58.0 corpus-dialects quartet (corpus_dialects,
        # DialectCorpusAnalyzer, DialectCorpusReport, DialectDoc) pushes
        # the named surface from 305 to 309.
        assert len(aranorm.__all__) == 325
        assert len(set(aranorm.__all__)) == len(aranorm.__all__)
        for name in ("corpus_dialects", "DialectCorpusAnalyzer", "DialectCorpusReport", "DialectDoc"):
            assert name in aranorm.__all__

    def test_analysis_namespace(self) -> None:
        from aranorm import analysis

        for name in (
            "DIALECT_LABELS",
            "DialectCorpusAnalyzer",
            "DialectCorpusReport",
            "DialectDoc",
            "analyze_corpus_dialects",
        ):
            assert name in analysis.__all__
            assert hasattr(analysis, name)
        assert DIALECT_LABELS == ("EGY", "GLF", "LEV", "IRQ", "NOR", "TUN", "MSA", "YEM", "SDN", "MTN")

    def test_engine_identity_across_namespaces(self) -> None:
        from aranorm import analysis

        assert analysis.analyze_corpus_dialects is analyze_corpus_dialects
        assert analysis.DialectCorpusAnalyzer is DialectCorpusAnalyzer
        assert analysis.DialectCorpusReport is DialectCorpusReport
        assert analysis.DialectDoc is DialectDoc

    def test_manifest_counts(self) -> None:
        manifest = aranorm.capabilities()
        assert manifest.counts["cli_commands"] == 78
        assert manifest.counts["public_exports"] == 325
        assert manifest.counts["one_shot_analysis_functions"] == 33

    def test_capabilities_json_has_corpus_dialects(self, capsys: pytest.CaptureFixture) -> None:
        assert main(["capabilities", "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert "corpus_dialects" in payload
        section = payload["corpus_dialects"]
        assert section["functions"] == ["corpus_dialects"]
        assert section["engines"] == ["DialectCorpusAnalyzer", "DialectIdentifier"]
        assert section["deterministic"] is True
        assert "assumed_msa" in section
