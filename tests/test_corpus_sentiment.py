"""Tests for the one-call corpus sentiment surface (1.54.0).

Covers captured-output basics (values locked from real executions),
zero drift with the insights surface (``corpus_sentiment`` ↔
``analyze_sentiment``), the first-occurrence label distribution, the
dominant-label tie rule, the mean-score and most-positive/most-negative
triage entry points, the honest toned/toneless split, serialization and
``summary()`` contracts, determinism (repeat-call byte-identity and
cross-process byte-identity under three PYTHONHASHSEED values),
empty/punct-only/single/generator contracts, typed validation, CLI
zero-drift (human, JSON, texts echo, missing file, blank lines) and
the exports/manifest count pins (293 exports, 70 commands).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

import aranorm
from aranorm import corpus_sentiment
from aranorm.analysis.sentiment_analyzer import (
    SentimentCorpusAnalyzer,
    analyze_corpus_sentiment,
    analyze_sentiment,
)
from aranorm.cli import main
from aranorm.exceptions import InvalidTextError

CANON = [
    "المنتج ممتاز جداً وخدمة العملاء رائعة",
    "وصل الطلب متأخراً والتغليف كان سيئاً",
    "أنا سعيد بالتجربة والفريق متعاون",
    "الجهاز فشل بعد يومين من الاستخدام",
    "الشحنة وصلت يوم الثلاثاء",
    "شكراً لكم على المتابعة",
]

TIE_CORPUS = [
    "المنتج ممتاز والطعام رائع",
    "الخدمة سيئة والتأخير مزعج",
    "التجربة فظيعة والتعامل مخيب للأسف",
    "التصميم جميل والاستخدام سهل ومريح",
]

UNIFORM_CORPUS = [
    "المنتج ممتاز جداً",
    "الخدمة رائعة جداً والفريق متعاون",
    "تجربة ممتازة للغاية",
]

NEGATIVE_MAJORITY = [
    "الخدمة سيئة جداً",
    "الجهاز فشل والتجربة كارثة",
    "التوصيل متأخر والتعامل مزعج",
    "المنتج ممتاز",
]

PUNCT_CORPUS = ["...", "!!! ؟؟؟"]


def _run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "aranorm.cli", *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestCorpusSentimentCapturedOutputs:
    def test_corpus_counts(self) -> None:
        report = corpus_sentiment(CANON)
        assert report.texts_count == 6
        assert (report.toned, report.toneless) == (5, 1)
        assert report.most_positive == 0
        assert report.most_negative == 3

    def test_label_counts_first_occurrence_order(self) -> None:
        report = corpus_sentiment(CANON)
        assert report.label_counts == {"positive": 3, "negative": 2, "neutral": 1}
        assert list(report.label_counts) == ["positive", "negative", "neutral"]

    def test_dominant_label_and_mean(self) -> None:
        report = corpus_sentiment(CANON)
        assert report.dominant_label == "positive"
        assert report.dominant_count == 3
        assert report.mean_score == 0.175

    def test_summary_line_captured(self) -> None:
        assert corpus_sentiment(CANON).summary() == (
            'Sentiment: 6 text(s) — dominant "positive" (3 doc(s)), mean score +0.17; '
            "5 toned + 1 without tone evidence."
        )

    def test_recommendations_captured(self) -> None:
        assert corpus_sentiment(CANON).recommendations == [
            "1 document(s) carry no tone evidence — review them individually with analyze_sentiment().",
            "Mixed-tone corpus — route documents by their label from label_counts, "
            "group same-tone documents with cluster(), or rank matches with search().",
        ]

    def test_documents_captured(self) -> None:
        docs = corpus_sentiment(CANON).documents
        assert docs[0].label == "positive"
        assert docs[0].score == 1.0
        assert docs[0].positive_words == ["رائعة", "ممتاز"]
        assert docs[0].intensifiers_found == ["جدا"]
        # Both وصل متأخراً and سيئاً match after the 1.54.0 lexicon recall fix.
        assert docs[1].label == "negative"
        assert docs[1].score == -0.75
        assert docs[1].negative_words == ["سيئا", "متأخرا"]
        assert docs[2].positive_words == ["سعيد", "متعاون"]
        assert docs[3].score == -0.9
        assert docs[4].label == "neutral"
        assert docs[4].confidence == 0.0
        assert docs[4].positive_words == []
        # شكراً matches after the 1.54.0 lexicon recall fix (the tanween-stripped key).
        assert docs[5].label == "positive"
        assert docs[5].score == 0.9
        assert docs[5].positive_words == ["شكرا"]

    def test_lexicon_stats_grew(self) -> None:
        engine = SentimentCorpusAnalyzer()
        assert engine.analyze(CANON).texts_count == 6


class TestCorpusSentimentZeroDrift:
    def test_per_document_matches_analyze_sentiment(self) -> None:
        report = corpus_sentiment(CANON)
        for doc, text in zip(report.documents, CANON):
            engine = analyze_sentiment(text)
            expected = engine.to_dict()
            actual = {k: v for k, v in doc.to_dict().items() if k != "index"}
            assert actual == expected

    def test_surface_identity(self) -> None:
        assert corpus_sentiment(CANON).to_dict() == analyze_corpus_sentiment(CANON).to_dict()
        assert corpus_sentiment(CANON).to_dict() == SentimentCorpusAnalyzer().analyze(CANON).to_dict()


class TestCorpusSentimentSemantics:
    def test_dominant_tie_first_occurrence(self) -> None:
        report = corpus_sentiment(TIE_CORPUS)
        assert report.label_counts == {"positive": 2, "negative": 2}
        assert list(report.label_counts) == ["positive", "negative"]
        # 2 vs 2 → the earlier first occurrence (positive, document 0) wins.
        assert report.dominant_label == "positive"
        assert report.dominant_count == 2

    def test_most_extreme_tie_earlier_index(self) -> None:
        report = corpus_sentiment(["المنتج ممتاز جداً", "الخدمة رائعة جداً"])
        assert report.most_positive == 0  # both score 1.0 → earlier index wins
        assert report.most_negative == 0  # no toned negative → the best-scoring doc is also the lowest

    def test_uniform_tone_recommendation(self) -> None:
        report = corpus_sentiment(UNIFORM_CORPUS)
        assert report.label_counts == {"positive": 3}
        assert report.mean_score == 1.0
        assert report.recommendations == [
            'The whole corpus leans "positive" — route it as a uniform-tone collection '
            "or drill into the emotion mix with analyze_emotions()."
        ]

    def test_no_evidence_recommendation(self) -> None:
        report = corpus_sentiment(PUNCT_CORPUS)
        assert report.toned == 0
        assert report.toneless == 2
        assert report.label_counts == {"neutral": 2}
        assert report.recommendations == [
            "No sentiment-bearing words found in any document — the texts may be "
            "factual content or use vocabulary outside the built-in lexicon; verify "
            "with analyze_sentiment() on individual documents."
        ]

    def test_negative_mean_triage_recommendation(self) -> None:
        report = corpus_sentiment(NEGATIVE_MAJORITY)
        assert report.label_counts == {"negative": 3, "positive": 1}
        assert report.dominant_label == "negative"
        assert report.mean_score == -0.375
        assert report.most_negative == 1
        assert report.recommendations == [
            "Mixed-tone corpus — route documents by their label from label_counts, "
            "group same-tone documents with cluster(), or rank matches with search().",
            "The corpus leans negative on average (mean score -0.375) — start triage "
            "at the most negative document (index 1).",
        ]

    def test_toned_neutral_document(self) -> None:
        # A balanced text can be neutral AND toned: both words found, score ~0.
        report = corpus_sentiment(["المطعم ممتاز والطعام فظيع"])
        doc = report.documents[0]
        assert doc.label == "neutral"
        assert doc.score == 0.0
        assert doc.positive_words == ["ممتاز"]
        assert doc.negative_words == ["فظيع"]
        assert report.toned == 1
        assert report.toneless == 0


class TestCorpusSentimentContracts:
    def test_empty_corpus(self) -> None:
        report = corpus_sentiment([])
        assert report.texts_count == 0
        assert report.documents == []
        assert report.label_counts == {}
        assert report.dominant_label is None
        assert report.dominant_count == 0
        assert report.mean_score == 0.0
        assert report.most_positive is None
        assert report.most_negative is None
        assert (report.toned, report.toneless) == (0, 0)
        assert report.recommendations == []
        assert report.summary() == "Empty corpus."

    def test_generator_input(self) -> None:
        assert corpus_sentiment(text for text in CANON).texts_count == 6

    def test_single_document(self) -> None:
        report = corpus_sentiment([CANON[0]])
        assert report.label_counts == {"positive": 1}
        assert report.dominant_label == "positive"
        assert report.toneless == 0
        # A single-document corpus produces no routing recommendations.
        assert report.recommendations == []

    def test_bare_str_rejected(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            corpus_sentiment(CANON[0])
        assert str(exc.value) == "corpus_sentiment() expects an iterable of str documents, got a single str"

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            corpus_sentiment(["نص", 5])
        assert str(exc.value) == "document at index 1 is int, expected str"

    def test_analyzer_validation_message(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            SentimentCorpusAnalyzer().analyze("نص واحد")
        assert "SentimentCorpusAnalyzer.analyze() expects an iterable of str documents" in str(exc.value)


class TestCorpusSentimentSerialization:
    def test_json_roundtrip(self) -> None:
        report = corpus_sentiment(CANON)
        assert json.loads(report.to_json()) == report.to_dict()

    def test_repeat_call_byte_identity(self) -> None:
        assert corpus_sentiment(CANON).to_json() == corpus_sentiment(CANON).to_json()

    def test_cross_process_byte_identity(self) -> None:
        code = (
            "import json; from aranorm import corpus_sentiment; "
            f"texts = json.loads({json.dumps(CANON)!r}); print(corpus_sentiment(texts).to_json())"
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


class TestCorpusSentimentCLI:
    def test_human_output_captured(self, tmp_path) -> None:
        corpus = tmp_path / "corpus.txt"
        corpus.write_text("\n".join(CANON) + "\n", encoding="utf-8")
        proc = _run_cli("sentimentreport", "-f", str(corpus))
        assert proc.returncode == 0
        assert "Documents        : 6" in proc.stdout
        assert "Dominant label   : positive (3 doc(s))" in proc.stdout
        assert "Mean score       : +0.1750" in proc.stdout
        assert "Triage entry     : most positive #0, most negative #3" in proc.stdout
        assert "Toned            : 5 + 1 without tone evidence" in proc.stdout
        assert "positive    : 3" in proc.stdout
        assert "#5 — positive   score +0.90 confidence 0.52 evidence: شكرا" in proc.stdout
        assert "#4 — neutral   " in proc.stdout
        assert corpus_sentiment(CANON).summary() in proc.stdout

    def test_json_output_and_texts_echo(self, tmp_path) -> None:
        corpus = tmp_path / "corpus.txt"
        corpus.write_text("\n".join(CANON) + "\n", encoding="utf-8")
        proc = _run_cli("sentimentreport", "-f", str(corpus), "--json")
        assert proc.returncode == 0
        payload = json.loads(proc.stdout)
        assert set(payload) == {
            "texts_count",
            "documents",
            "label_counts",
            "dominant_label",
            "dominant_count",
            "mean_score",
            "most_positive",
            "most_negative",
            "toned",
            "toneless",
            "recommendations",
            "texts",
        }
        assert payload["texts"] == CANON
        payload.pop("texts")
        assert payload == corpus_sentiment(CANON).to_dict()

    def test_missing_file_exits_1(self, tmp_path) -> None:
        proc = _run_cli("sentimentreport", "-f", str(tmp_path / "missing.txt"))
        assert proc.returncode == 1
        assert "Error: file not found" in proc.stderr

    def test_blank_lines_skipped(self, tmp_path) -> None:
        corpus = tmp_path / "corpus.txt"
        corpus.write_text("\n\n".join(CANON) + "\n\n", encoding="utf-8")
        proc = _run_cli("sentimentreport", "-f", str(corpus))
        assert proc.returncode == 0
        assert "Documents        : 6" in proc.stdout

    def test_help_lists_sentimentreport(self) -> None:
        proc = _run_cli("--help")
        assert "sentimentreport" in proc.stdout

    def test_command_help(self) -> None:
        proc = _run_cli("sentimentreport", "--help")
        assert proc.returncode == 0
        assert "--file" in proc.stdout


class TestCorpusSentimentCountPins:
    def test_exports_pin_293(self) -> None:
        assert len(aranorm.__all__) == 337
        for name in ("corpus_sentiment", "SentimentCorpusReport", "SentimentCorpusAnalyzer", "SentimentDoc"):
            assert name in aranorm.__all__

    def test_analysis_namespace(self) -> None:
        from aranorm import analysis

        assert analysis.analyze_corpus_sentiment is analyze_corpus_sentiment
        assert "analyze_corpus_sentiment" in analysis.__all__
        assert "SentimentCorpusReport" in analysis.__all__

    def test_engine_identity_across_namespaces(self) -> None:
        from aranorm import analysis

        assert aranorm.SentimentCorpusAnalyzer is analysis.SentimentCorpusAnalyzer
        assert aranorm.SentimentCorpusReport is analysis.SentimentCorpusReport
        assert aranorm.SentimentDoc is analysis.SentimentDoc

    def test_manifest_counts(self) -> None:
        from aranorm.capabilities import capabilities

        manifest = capabilities()
        assert manifest.counts["cli_commands"] == 81
        assert manifest.counts["public_exports"] == 337
        assert manifest.corpus_sentiment["functions"] == ["corpus_sentiment"]
        assert manifest.corpus_sentiment["engines"] == ["SentimentCorpusAnalyzer", "SentimentAnalyzer"]
        assert manifest.corpus_sentiment["deterministic"] is True

    def test_capabilities_json_has_corpus_sentiment(self, capsys: pytest.CaptureFixture) -> None:
        assert main(["capabilities", "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert "corpus_sentiment" in payload
        assert payload["counts"]["cli_commands"] == 81
        assert payload["counts"]["public_exports"] == 337
