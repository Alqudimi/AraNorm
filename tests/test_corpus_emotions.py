"""Tests for the one-call corpus emotions surface (1.55.0).

Covers captured-output basics (values locked from real executions),
zero drift with the assessment surface (``corpus_emotions`` ↔
``analyze_emotions`` minus the echoed ``text`` and the derived
``total_matches``), the first-occurrence verdict distribution, the
dominant-emotion tie rule, the corpus-wide per-bucket totals, the
most-emotional triage entry point with the earlier-index tie rule, the
honest emotional/unevidenced split, serialization and ``summary()``
contracts, determinism (repeat-call byte-identity and cross-process
byte-identity under three PYTHONHASHSEED values),
empty/punct-only/single/generator contracts, typed validation, CLI
zero-drift (human, JSON, texts echo, missing file, blank lines) and
the exports/manifest count pins (301 exports, 72 commands).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

import aranorm
from aranorm import corpus_emotions
from aranorm.analysis.emotion_analyzer import (
    EmotionCorpusAnalyzer,
    analyze_corpus_emotions,
    analyze_emotions,
)
from aranorm.cli import main
from aranorm.exceptions import InvalidTextError

CANON = [
    "نجاح رائع وممتاز وفرحة كبيرة بالفوز",
    "تجربة جميلة وسعادة كبيرة بالمكان",
    "مبروك على النجاح والحب يزدهر",
    "حزن ودموع على الخسارة الكبيرة",
    "ألم ووفاة في العائلة",
    "الاجتماع يوم الاثنين في المكتب",
]

TIE_CORPUS = [
    "نجاح رائع",
    "حزن ودموع",
    "فرح وبهجة",
    "ألم وكسر قلب",
]

MOST_TIE_CORPUS = ["نجاح رائع", "فرح وبهجة"]

UNIFORM_CORPUS = [
    "نجاح رائع وممتاز",
    "فرحة كبيرة ونجاح آخر",
    "نجاح وبهجة عظيمة",
]

NEGATIVE_VALENCE_CORPUS = [
    "حزن ودموع",
    "ألم وخسارة كبيرة",
    "كآبة وحزن عميق",
]

PUNCT_CORPUS = ["...", "!!! ؟؟؟"]


def _run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "aranorm.cli", *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestCorpusEmotionsCapturedOutputs:
    def test_corpus_counts(self) -> None:
        report = corpus_emotions(CANON)
        assert report.texts_count == 6
        assert (report.emotional, report.unevidenced) == (5, 1)
        assert report.most_emotional == 0

    def test_emotion_totals_canonical_order(self) -> None:
        report = corpus_emotions(CANON)
        assert report.emotion_counts == {
            "joy": 7,
            "sadness": 5,
            "anger": 0,
            "fear": 0,
            "surprise": 0,
            "disgust": 0,
            "trust": 0,
            "hope": 0,
        }
        # Canonical bucket order, never a first-occurrence order.
        assert list(report.emotion_counts) == [
            "joy",
            "sadness",
            "anger",
            "fear",
            "surprise",
            "disgust",
            "trust",
            "hope",
        ]

    def test_verdict_counts_first_occurrence_order(self) -> None:
        report = corpus_emotions(CANON)
        assert report.verdict_counts == {"joy": 3, "sadness": 2, "neutral": 1}
        assert list(report.verdict_counts) == ["joy", "sadness", "neutral"]

    def test_dominant_emotion_captured(self) -> None:
        report = corpus_emotions(CANON)
        assert report.dominant_emotion == "joy"
        assert report.dominant_count == 3

    def test_summary_line_captured(self) -> None:
        assert corpus_emotions(CANON).summary() == (
            'Emotions: 6 text(s) — dominant "joy" (3 doc(s)); ' "5 emotional + 1 without emotion evidence."
        )

    def test_recommendations_captured(self) -> None:
        assert corpus_emotions(CANON).recommendations == [
            "1 document(s) carry no emotion evidence — review them individually with analyze_emotions().",
            "Mixed-emotion corpus — route documents by their verdict from verdict_counts, "
            "group same-emotion documents with cluster(), or rank matches with search().",
        ]

    def test_documents_captured(self) -> None:
        docs = corpus_emotions(CANON).documents
        assert docs[0].dominant_emotion == "joy"
        assert docs[0].total_matches == 4
        assert docs[0].matched_words["joy"] == ["نجاح", "رائع", "وممتاز", "وفرحة"]
        assert docs[0].confidence == 1.0
        assert docs[1].matched_words["joy"] == ["جميلة", "وسعادة"]
        assert docs[2].matched_words["joy"] == ["النجاح"]
        assert docs[3].dominant_emotion == "sadness"
        assert docs[3].matched_words["sadness"] == ["حزن", "ودموع", "الخسارة"]
        assert docs[4].matched_words["sadness"] == ["ألم", "ووفاة"]
        assert docs[5].dominant_emotion == "neutral"
        assert docs[5].confidence == 0.0
        assert docs[5].total_matches == 0
        assert docs[5].matched_words == {bucket: [] for bucket in docs[5].counts}

    def test_counts_dict_canonical_per_document(self) -> None:
        doc = corpus_emotions(CANON).documents[0]
        assert doc.counts == {
            "joy": 4,
            "sadness": 0,
            "anger": 0,
            "fear": 0,
            "surprise": 0,
            "disgust": 0,
            "trust": 0,
            "hope": 0,
        }


class TestCorpusEmotionsZeroDrift:
    def test_per_document_matches_analyze_emotions(self) -> None:
        report = corpus_emotions(CANON)
        for doc, text in zip(report.documents, CANON):
            engine = analyze_emotions(text)
            expected = {k: v for k, v in engine.to_dict().items() if k != "text"}
            actual = {k: v for k, v in doc.to_dict().items() if k not in ("index", "total_matches")}
            assert actual == expected

    def test_total_matches_matches_engine_total(self) -> None:
        report = corpus_emotions(CANON)
        for doc, text in zip(report.documents, CANON):
            assert doc.total_matches == analyze_emotions(text).counts.total()

    def test_surface_identity(self) -> None:
        assert corpus_emotions(CANON).to_dict() == analyze_corpus_emotions(CANON).to_dict()
        assert corpus_emotions(CANON).to_dict() == EmotionCorpusAnalyzer().analyze(CANON).to_dict()


class TestCorpusEmotionsSemantics:
    def test_dominant_tie_first_occurrence(self) -> None:
        report = corpus_emotions(TIE_CORPUS)
        assert report.verdict_counts == {"joy": 2, "sadness": 2}
        assert list(report.verdict_counts) == ["joy", "sadness"]
        # 2 vs 2 → the earlier first occurrence (joy, document 0) wins.
        assert report.dominant_emotion == "joy"
        assert report.dominant_count == 2

    def test_most_emotional_tie_earlier_index(self) -> None:
        report = corpus_emotions(MOST_TIE_CORPUS)
        assert [(d.index, d.total_matches) for d in report.documents] == [(0, 2), (1, 2)]
        assert report.most_emotional == 0  # both carry 2 matches → earlier index wins

    def test_uniform_emotion_recommendation(self) -> None:
        report = corpus_emotions(UNIFORM_CORPUS)
        assert report.verdict_counts == {"joy": 3}
        assert report.emotional == 3
        assert report.unevidenced == 0
        assert report.recommendations == [
            'The whole corpus leans "joy" — route it as a uniform-emotion collection '
            "or check the tone with analyze_sentiment()."
        ]

    def test_no_evidence_recommendation(self) -> None:
        report = corpus_emotions(PUNCT_CORPUS)
        assert report.emotional == 0
        assert report.unevidenced == 2
        assert report.verdict_counts == {"neutral": 2}
        assert report.recommendations == [
            "No emotion-bearing words found in any document — the texts may be factual "
            "content or use vocabulary outside the built-in emotion lexicon; verify "
            "with analyze_emotions() on individual documents."
        ]

    def test_negative_valence_recommendation(self) -> None:
        report = corpus_emotions(NEGATIVE_VALENCE_CORPUS)
        assert report.dominant_emotion == "sadness"
        assert report.dominant_count == 3
        assert report.recommendations == [
            'The whole corpus leans "sadness" — route it as a uniform-emotion collection '
            "or check the tone with analyze_sentiment().",
            'The corpus leans toward a negative-valence emotion ("sadness") — check '
            "the polarity with corpus_sentiment() before triage.",
        ]

    def test_unevidenced_neutral_is_honest(self) -> None:
        # A zero-match document is reported as neutral/without evidence,
        # never as a confident verdict.
        report = corpus_emotions(["الاجتماع يوم الاثنين في المكتب"])
        doc = report.documents[0]
        assert doc.dominant_emotion == "neutral"
        assert doc.confidence == 0.0
        assert doc.total_matches == 0
        assert report.emotional == 0
        assert report.unevidenced == 1

    def test_evidenced_mixed_document(self) -> None:
        # A document can carry several buckets; the dominant one wins by count.
        report = corpus_emotions(["خوف وقلق من التأخير المتوقع"])
        doc = report.documents[0]
        assert doc.dominant_emotion == "fear"
        assert doc.counts["fear"] == 2
        assert doc.counts["surprise"] == 1
        assert doc.total_matches == 3


class TestCorpusEmotionsContracts:
    def test_empty_corpus(self) -> None:
        report = corpus_emotions([])
        assert report.texts_count == 0
        assert report.documents == []
        # The empty corpus still reports the canonical bucket skeleton with zeros.
        assert report.emotion_counts == {
            "joy": 0,
            "sadness": 0,
            "anger": 0,
            "fear": 0,
            "surprise": 0,
            "disgust": 0,
            "trust": 0,
            "hope": 0,
        }
        assert list(report.emotion_counts) == [
            "joy",
            "sadness",
            "anger",
            "fear",
            "surprise",
            "disgust",
            "trust",
            "hope",
        ]
        assert report.verdict_counts == {}
        assert report.dominant_emotion is None
        assert report.dominant_count == 0
        assert report.most_emotional is None
        assert (report.emotional, report.unevidenced) == (0, 0)
        assert report.recommendations == []
        assert report.summary() == "Empty corpus."

    def test_generator_input(self) -> None:
        assert corpus_emotions(text for text in CANON).texts_count == 6

    def test_single_document(self) -> None:
        report = corpus_emotions([CANON[0]])
        assert report.verdict_counts == {"joy": 1}
        assert report.dominant_emotion == "joy"
        assert report.unevidenced == 0
        # A single-document corpus produces no routing recommendations.
        assert report.recommendations == []

    def test_bare_str_rejected(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            corpus_emotions(CANON[0])
        assert str(exc.value) == "corpus_emotions() expects an iterable of str documents, got a single str"

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            corpus_emotions(["نص", 5])
        assert str(exc.value) == "document at index 1 is int, expected str"

    def test_analyzer_validation_message(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            EmotionCorpusAnalyzer().analyze("نص واحد")
        assert "EmotionCorpusAnalyzer.analyze() expects an iterable of str documents" in str(exc.value)


class TestCorpusEmotionsSerialization:
    def test_json_roundtrip(self) -> None:
        report = corpus_emotions(CANON)
        assert json.loads(report.to_json()) == report.to_dict()

    def test_repeat_call_byte_identity(self) -> None:
        assert corpus_emotions(CANON).to_json() == corpus_emotions(CANON).to_json()

    def test_cross_process_byte_identity(self) -> None:
        code = (
            "import json; from aranorm import corpus_emotions; "
            f"texts = json.loads({json.dumps(CANON)!r}); print(corpus_emotions(texts).to_json())"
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


class TestCorpusEmotionsCLI:
    def test_human_output_captured(self, tmp_path) -> None:
        corpus = tmp_path / "corpus.txt"
        corpus.write_text("\n".join(CANON) + "\n", encoding="utf-8")
        proc = _run_cli("emotionsreport", "-f", str(corpus))
        assert proc.returncode == 0
        assert "Documents        : 6" in proc.stdout
        assert "Dominant emotion : joy (3 doc(s))" in proc.stdout
        assert "Triage entry     : most emotional #0" in proc.stdout
        assert "Emotional        : 5 + 1 without emotion evidence" in proc.stdout
        assert "joy       : 7" in proc.stdout
        assert "sadness   : 5" in proc.stdout
        assert "#0 — joy        matches 4 confidence 1.00 evidence: نجاح, رائع, وممتاز, وفرحة" in proc.stdout
        assert "#5 — neutral    matches 0 confidence 0.00" in proc.stdout
        assert corpus_emotions(CANON).summary() in proc.stdout

    def test_json_output_and_texts_echo(self, tmp_path) -> None:
        corpus = tmp_path / "corpus.txt"
        corpus.write_text("\n".join(CANON) + "\n", encoding="utf-8")
        proc = _run_cli("emotionsreport", "-f", str(corpus), "--json")
        assert proc.returncode == 0
        payload = json.loads(proc.stdout)
        assert set(payload) == {
            "texts_count",
            "documents",
            "emotion_counts",
            "verdict_counts",
            "dominant_emotion",
            "dominant_count",
            "most_emotional",
            "emotional",
            "unevidenced",
            "recommendations",
            "texts",
        }
        assert payload["texts"] == CANON
        payload.pop("texts")
        assert payload == corpus_emotions(CANON).to_dict()

    def test_missing_file_exits_1(self, tmp_path) -> None:
        proc = _run_cli("emotionsreport", "-f", str(tmp_path / "missing.txt"))
        assert proc.returncode == 1
        assert "Error: file not found" in proc.stderr

    def test_blank_lines_skipped(self, tmp_path) -> None:
        corpus = tmp_path / "corpus.txt"
        corpus.write_text("\n\n".join(CANON) + "\n\n", encoding="utf-8")
        proc = _run_cli("emotionsreport", "-f", str(corpus))
        assert proc.returncode == 0
        assert "Documents        : 6" in proc.stdout

    def test_help_lists_emotionsreport(self) -> None:
        proc = _run_cli("--help")
        assert "emotionsreport" in proc.stdout

    def test_command_help(self) -> None:
        proc = _run_cli("emotionsreport", "--help")
        assert proc.returncode == 0
        assert "--file" in proc.stdout


class TestCorpusEmotionsCountPins:
    def test_exports_pin_297(self) -> None:
        assert len(aranorm.__all__) == 325
        for name in ("corpus_emotions", "EmotionCorpusReport", "EmotionCorpusAnalyzer", "EmotionDoc"):
            assert name in aranorm.__all__

    def test_analysis_namespace(self) -> None:
        from aranorm import analysis

        assert analysis.analyze_corpus_emotions is analyze_corpus_emotions
        assert "analyze_corpus_emotions" in analysis.__all__
        assert "EmotionCorpusReport" in analysis.__all__
        assert "EmotionDoc" in analysis.__all__

    def test_engine_identity_across_namespaces(self) -> None:
        from aranorm import analysis

        assert aranorm.EmotionCorpusAnalyzer is analysis.EmotionCorpusAnalyzer
        assert aranorm.EmotionCorpusReport is analysis.EmotionCorpusReport
        assert aranorm.EmotionDoc is analysis.EmotionDoc

    def test_manifest_counts(self) -> None:
        from aranorm.capabilities import capabilities

        manifest = capabilities()
        assert manifest.counts["cli_commands"] == 78
        assert manifest.counts["public_exports"] == 325
        assert manifest.corpus_emotions["functions"] == ["corpus_emotions"]
        assert manifest.corpus_emotions["engines"] == ["EmotionCorpusAnalyzer", "EmotionAnalyzer"]
        assert manifest.corpus_emotions["deterministic"] is True

    def test_capabilities_json_has_corpus_emotions(self, capsys: pytest.CaptureFixture) -> None:
        assert main(["capabilities", "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert "corpus_emotions" in payload
        assert payload["counts"]["cli_commands"] == 78
        assert payload["counts"]["public_exports"] == 325
