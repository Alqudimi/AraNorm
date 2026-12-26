"""Tests for the one-call corpus readability surface (1.57.0).

Covers captured-output basics (values locked from real executions),
zero drift with the assessment surface (``corpus_readability`` ↔
``analyze_readability`` minus the echoed ``text_preview``), the
canonical per-label totals, the mean score with its spread, the
dominant-label canonical tie rule, the easiest/hardest triage entry
points with the earlier-index tie rule, the honest
evidenced/unevidenced split, serialization and ``summary()``
contracts, determinism (repeat-call byte-identity and cross-process
byte-identity under three PYTHONHASHSEED values),
empty/punct-only/single/generator contracts, typed validation, CLI
zero-drift (human, JSON, texts echo, missing file, blank lines) and
the exports/manifest count pins (305 exports, 73 commands).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

import aranorm
from aranorm import corpus_readability
from aranorm.analysis.readability import (
    ReadabilityCorpusAnalyzer,
    ReadabilityCorpusReport,
    ReadabilityDoc,
    analyze_corpus_readability,
    analyze_readability,
)
from aranorm.cli import main
from aranorm.exceptions import InvalidTextError

CANON = [
    "ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.",
    ("أعلنت الوزارة عن خطة إصلاح شاملة تستهدف إعادة هيكلة القطاع " "بما يخدم التنمية المستدامة عبر سنوات قادمة."),
    "...",
    (
        "سُئل الوزيرُ عن قرارِ المجلسِ الذي اعتُمد بالأمسَ فأجابَ بأن "
        "التنسيقَ يجري بين الجهاتِ المعنية كافةً لضمان التنفيذ."
    ),
    "سعيدة جداً بالنجاح اليوم.",
    "الكتاب الكتاب الكتاب الكتاب الكتاب الكتاب الكتاب الكتاب.",
]

# easy (2) vs moderate (2) tie → the earlier canonical label (easy) wins.
# easiest is doc 5 (85.5) and hardest is doc 3 (46.15).
TIE_DOMINANT_CORPUS = CANON

# Two identical documents → same score; the earlier index wins both triages.
TIE_INDEX_CORPUS = [
    "ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.",
    "ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.",
]

UNIFORM_CORPUS = [
    "الكتاب مفيد للجميع.",
    "ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.",
    "سعيدة جداً بالنجاح اليوم.",
]

_HARD_1 = (
    "استطاعت اللجنةُ التي شُكّلت من أجل صياغة التوصياتِ التي أقرها المجلسُ "
    "أن تنهي عملها الذي استغرق شهوراً طويلة قبل أن يُعلن عن النتائج التي "
    "وصلت إليها لأن كل الأعضاء الذين شاركوا كانوا متفانين في أداء مهامهم."
)
_HARD_2 = (
    "تشير الدراساتُ التي أجرتها المؤسسةُ إلى أن الطلابَ الذين يواجهون صعوباتٍ "
    "في القراءةِ عندما تكون النصوصُ التي تُعرض عليهم معقدةً يحتاجون إلى "
    "تدخلاتٍ تعليميةٍ مُصممةٍ بعنايةٍ لأن التطورَ الذي يحدث للطالبَ يعتمد على "
    "الطريقةِ التي يُقدَّم بها المحتوىُ وتفاعلِ المعلمين معه."
)
HARD_DOMINANT_CORPUS = [_HARD_1, _HARD_2]

NO_EVIDENCE_CORPUS = ["...", "!!! ؟؟؟", ""]

PUNCT_CORPUS = ["...", "!!! ؟؟؟"]


def _run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "aranorm.cli", *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestCorpusReadabilityCapturedOutputs:
    def test_corpus_counts(self) -> None:
        report = corpus_readability(CANON)
        assert report.texts_count == 6
        assert (report.evidenced, report.unevidenced) == (5, 1)
        assert report.easiest == 5
        assert report.hardest == 3

    def test_label_totals_canonical_order(self) -> None:
        report = corpus_readability(CANON)
        assert report.label_counts == {
            "very_easy": 1,
            "easy": 2,
            "moderate": 2,
            "complex": 0,
            "very_complex": 0,
        }
        # Canonical label order, never a first-occurrence order.
        assert list(report.label_counts) == ["very_easy", "easy", "moderate", "complex", "very_complex"]
        # The five buckets always sum to the evidenced count.
        assert sum(report.label_counts.values()) == report.evidenced

    def test_corpus_aggregates_captured(self) -> None:
        report = corpus_readability(CANON)
        assert report.mean_score == 53.9783
        assert report.score_std == 27.6717
        assert report.mean_sentence_length == 11.6
        assert report.mean_type_token_ratio == 0.8028

    def test_dominant_label_captured(self) -> None:
        report = corpus_readability(CANON)
        assert report.dominant_label == "easy"
        assert report.dominant_count == 2

    def test_summary_line_captured(self) -> None:
        assert corpus_readability(CANON).summary() == (
            'Readability: 6 text(s) — dominant label "easy" (2 doc(s)); mean score 53.98; '
            "5 with readability evidence + 1 without."
        )

    def test_recommendations_captured(self) -> None:
        assert corpus_readability(CANON).recommendations == [
            "1 document(s) carry no readability evidence — review them individually with analyze_readability().",
            "Mixed-difficulty corpus — route documents by their label_counts, "
            "group same-difficulty documents with cluster(), or rank sentences with search().",
            "The corpus leans easy — ready for a broad audience; keep an eye on the hardest document (index 3).",
        ]

    def test_documents_captured(self) -> None:
        docs = corpus_readability(CANON).documents
        assert [(d.score, d.readability_label) for d in docs] == [
            (72.22, "easy"),
            (49.5, "moderate"),
            (0.0, "unknown"),
            (46.15, "moderate"),
            (70.5, "easy"),
            (85.5, "very_easy"),
        ]
        assert docs[0].sentence_count == 1
        assert docs[0].word_count == 9
        assert docs[0].max_sentence_length == 9
        assert docs[0].detail == {
            "sentence_length_score": 100.0,
            "word_length_score": 100.0,
            "vocabulary_score": 11.11,
            "complexity_score": 100.0,
            "diacritic_score": 0.0,
        }
        assert docs[3].detail["diacritic_score"] == 11.49
        assert docs[3].complexity_marker_count == 1
        assert docs[5].type_token_ratio == 0.125
        # The unevidenced document carries no verdict — nothing is invented.
        assert docs[2].score == 0.0
        assert docs[2].readability_label == "unknown"
        assert docs[2].word_count == 0
        assert docs[2].detail == {}

    def test_full_doc_dict_captured(self) -> None:
        doc = corpus_readability(CANON).documents[0].to_dict()
        assert doc == {
            "index": 0,
            "score": 72.22,
            "readability_label": "easy",
            "sentence_count": 1,
            "word_count": 9,
            "unique_words": 8,
            "avg_sentence_length": 9.0,
            "max_sentence_length": 9,
            "sentence_length_variance": 0.0,
            "avg_word_length": 4.33,
            "long_word_ratio": 0.2222,
            "type_token_ratio": 0.8889,
            "hapax_ratio": 0.875,
            "diacritic_ratio": 0.0,
            "complexity_marker_count": 0,
            "connector_count": 0,
            "detail": {
                "sentence_length_score": 100.0,
                "word_length_score": 100.0,
                "vocabulary_score": 11.11,
                "complexity_score": 100.0,
                "diacritic_score": 0.0,
            },
        }


class TestCorpusReadabilityZeroDrift:
    def test_per_document_matches_analyze_readability(self) -> None:
        report = corpus_readability(CANON)
        for doc, text in zip(report.documents, CANON):
            engine = analyze_readability(text)
            expected = engine.to_dict()
            actual = {k: v for k, v in doc.to_dict().items() if k != "index"}
            assert actual == expected

    def test_surface_identity(self) -> None:
        assert corpus_readability(CANON).to_dict() == analyze_corpus_readability(CANON).to_dict()
        assert corpus_readability(CANON).to_dict() == ReadabilityCorpusAnalyzer().analyze(CANON).to_dict()

    def test_type_is_exported_report(self) -> None:
        report = corpus_readability(CANON)
        assert isinstance(report, ReadabilityCorpusReport)
        assert isinstance(report.documents[0], ReadabilityDoc)


class TestCorpusReadabilitySemantics:
    def test_dominant_label_canonical_tie(self) -> None:
        # easy (2) vs moderate (2) → the earlier canonical label (easy) wins.
        report = corpus_readability(TIE_DOMINANT_CORPUS)
        assert report.label_counts["easy"] == 2
        assert report.label_counts["moderate"] == 2
        assert report.dominant_label == "easy"
        assert report.dominant_count == 2

    def test_easiest_hardest_earlier_index_tie(self) -> None:
        report = corpus_readability(TIE_INDEX_CORPUS)
        assert [(d.index, d.score) for d in report.documents] == [(0, 72.22), (1, 72.22)]
        # Same score twice → the earlier index wins both triages.
        assert report.easiest == 0
        assert report.hardest == 0

    def test_uniform_difficulty_recommendation(self) -> None:
        report = corpus_readability(UNIFORM_CORPUS)
        assert [d.readability_label for d in report.documents] == ["easy", "easy", "easy"]
        assert report.dominant_label == "easy"
        assert report.dominant_count == 3
        assert report.unevidenced == 0
        assert report.recommendations == [
            'The corpus reads uniformly "easy" — route it as a uniform-difficulty '
            "collection or inspect the wording with search().",
            "The corpus leans easy — ready for a broad audience; keep an eye on the hardest document (index 0).",
        ]

    def test_hard_dominant_simplify_recommendation(self) -> None:
        report = corpus_readability(HARD_DOMINANT_CORPUS)
        assert [d.readability_label for d in report.documents] == ["complex", "complex"]
        assert report.dominant_label == "complex"
        assert report.dominant_count == 2
        assert report.hardest == 0
        assert report.recommendations == [
            'The corpus reads uniformly "complex" — route it as a uniform-difficulty '
            "collection or inspect the wording with search().",
            "The corpus leans complex — simplify the hardest documents first (start at index 0) "
            "or condense them with summarize().",
        ]
        assert report.summary() == (
            'Readability: 2 text(s) — dominant label "complex" (2 doc(s)); mean score 22.38; '
            "2 with readability evidence + 0 without."
        )

    def test_no_evidence_recommendation(self) -> None:
        report = corpus_readability(NO_EVIDENCE_CORPUS)
        assert report.evidenced == 0
        assert report.unevidenced == 3
        assert report.dominant_label is None
        assert report.dominant_count == 0
        assert report.easiest is None
        assert report.hardest is None
        assert report.label_counts == {"very_easy": 0, "easy": 0, "moderate": 0, "complex": 0, "very_complex": 0}
        assert report.mean_score == 0.0
        assert report.score_std == 0.0
        assert report.mean_sentence_length == 0.0
        assert report.mean_type_token_ratio == 0.0
        assert report.recommendations == [
            "No readability evidence in any document — the texts may be empty or wordless; "
            "verify with analyze_readability() on individual documents."
        ]

    def test_unevidenced_document_is_honest(self) -> None:
        # A punctuation-only document carries no score verdict, no metrics,
        # no detail — nothing is invented for it.
        report = corpus_readability(["..."])
        doc = report.documents[0]
        assert doc.score == 0.0
        assert doc.readability_label == "unknown"
        assert doc.word_count == 0
        assert doc.sentence_count == 0
        assert doc.detail == {}
        assert report.evidenced == 0
        assert report.unevidenced == 1

    def test_mixed_difficulty_document(self) -> None:
        # One corpus can span several labels at once — buckets count documents.
        report = corpus_readability(CANON)
        assert len({d.readability_label for d in report.documents if d.word_count > 0}) == 3

    def test_mean_score_counts_unevidenced_as_zero(self) -> None:
        # mean_score runs over ALL documents; the unevidenced one contributes 0.0.
        report = corpus_readability(CANON)
        manual = (72.22 + 49.5 + 0.0 + 46.15 + 70.5 + 85.5) / 6
        assert report.mean_score == round(manual, 4)


class TestCorpusReadabilityContracts:
    def test_empty_corpus(self) -> None:
        report = corpus_readability([])
        assert report.texts_count == 0
        assert report.documents == []
        # The empty corpus still reports the canonical label skeleton with zeros.
        assert report.label_counts == {"very_easy": 0, "easy": 0, "moderate": 0, "complex": 0, "very_complex": 0}
        assert list(report.label_counts) == ["very_easy", "easy", "moderate", "complex", "very_complex"]
        assert report.mean_score == 0.0
        assert report.score_std == 0.0
        assert report.dominant_label is None
        assert report.dominant_count == 0
        assert report.easiest is None
        assert report.hardest is None
        assert (report.evidenced, report.unevidenced) == (0, 0)
        assert report.recommendations == []
        assert report.summary() == "Empty corpus."

    def test_punct_only_documents(self) -> None:
        report = corpus_readability(PUNCT_CORPUS)
        assert report.evidenced == 0
        assert report.unevidenced == 2

    def test_generator_input(self) -> None:
        assert corpus_readability(text for text in CANON).texts_count == 6

    def test_single_document(self) -> None:
        report = corpus_readability(["الكتاب مفيد للجميع."])
        assert report.dominant_label == "easy"
        assert report.dominant_count == 1
        assert report.unevidenced == 0
        assert report.easiest == 0
        assert report.hardest == 0
        # A single-document corpus produces no routing recommendations.
        assert report.recommendations == []

    def test_bare_str_rejected(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            corpus_readability(CANON[0])
        assert str(exc.value) == "corpus_readability() expects an iterable of str documents, got a single str"

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            corpus_readability(["نص", 5])
        assert str(exc.value) == "document at index 1 is int, expected str"

    def test_analyzer_validation_message(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            ReadabilityCorpusAnalyzer().analyze("نص واحد")
        assert "ReadabilityCorpusAnalyzer.analyze() expects an iterable of str documents" in str(exc.value)


class TestCorpusReadabilitySerialization:
    def test_json_roundtrip(self) -> None:
        report = corpus_readability(CANON)
        assert json.loads(report.to_json()) == report.to_dict()

    def test_repeat_call_byte_identity(self) -> None:
        assert corpus_readability(CANON).to_json() == corpus_readability(CANON).to_json()

    def test_cross_process_byte_identity(self) -> None:
        code = (
            "import json; from aranorm import corpus_readability; "
            f"texts = json.loads({json.dumps(CANON)!r}); print(corpus_readability(texts).to_json())"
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


class TestCorpusReadabilityCLI:
    def test_human_output_captured(self, tmp_path) -> None:
        corpus = tmp_path / "corpus.txt"
        corpus.write_text("\n".join(CANON) + "\n", encoding="utf-8")
        proc = _run_cli("readabilityreport", "-f", str(corpus))
        assert proc.returncode == 0
        assert "Documents        : 6" in proc.stdout
        assert "Dominant label   : easy (2 doc(s))" in proc.stdout
        assert "Mean score       : 53.98 (std 27.67)" in proc.stdout
        assert "Triage entry     : easiest #5 / hardest #3" in proc.stdout
        assert "Evidenced        : 5 + 1 without readability evidence" in proc.stdout
        assert "very_easy   : 1" in proc.stdout
        assert "easy        : 2" in proc.stdout
        assert "very_complex: 0" in proc.stdout
        assert "#0 — 72.22 easy — 1 sentence(s) 9 word(s)" in proc.stdout
        assert "#2 — 0.00 unknown — 0 sentence(s) 0 word(s)" in proc.stdout
        assert "#5 — 85.50 very_easy — 1 sentence(s) 8 word(s)" in proc.stdout
        assert corpus_readability(CANON).summary() in proc.stdout

    def test_json_output_and_texts_echo(self, tmp_path) -> None:
        corpus = tmp_path / "corpus.txt"
        corpus.write_text("\n".join(CANON) + "\n", encoding="utf-8")
        proc = _run_cli("readabilityreport", "-f", str(corpus), "--json")
        assert proc.returncode == 0
        payload = json.loads(proc.stdout)
        assert set(payload) == {
            "texts_count",
            "documents",
            "label_counts",
            "mean_score",
            "score_std",
            "mean_sentence_length",
            "mean_type_token_ratio",
            "dominant_label",
            "dominant_count",
            "easiest",
            "hardest",
            "evidenced",
            "unevidenced",
            "recommendations",
            "texts",
        }
        assert payload["texts"] == CANON
        payload.pop("texts")
        assert payload == corpus_readability(CANON).to_dict()

    def test_missing_file_exits_1(self, tmp_path) -> None:
        proc = _run_cli("readabilityreport", "-f", str(tmp_path / "missing.txt"))
        assert proc.returncode == 1
        assert "Error: file not found" in proc.stderr

    def test_blank_lines_skipped(self, tmp_path) -> None:
        corpus = tmp_path / "corpus.txt"
        corpus.write_text("\n\n".join(CANON) + "\n\n", encoding="utf-8")
        proc = _run_cli("readabilityreport", "-f", str(corpus))
        assert proc.returncode == 0
        assert "Documents        : 6" in proc.stdout

    def test_help_lists_readabilityreport(self) -> None:
        proc = _run_cli("--help")
        assert "readabilityreport" in proc.stdout

    def test_command_help(self) -> None:
        proc = _run_cli("readabilityreport", "--help")
        assert proc.returncode == 0
        assert "--file" in proc.stdout


class TestCorpusReadabilityCountPins:
    def test_exports_pin_305(self) -> None:
        assert len(aranorm.__all__) == 349
        for name in ("corpus_readability", "ReadabilityCorpusReport", "ReadabilityCorpusAnalyzer", "ReadabilityDoc"):
            assert name in aranorm.__all__

    def test_analysis_namespace(self) -> None:
        from aranorm import analysis

        assert analysis.analyze_corpus_readability is analyze_corpus_readability
        assert "analyze_corpus_readability" in analysis.__all__
        assert "ReadabilityCorpusReport" in analysis.__all__
        assert "ReadabilityDoc" in analysis.__all__

    def test_engine_identity_across_namespaces(self) -> None:
        from aranorm import analysis

        assert aranorm.ReadabilityCorpusAnalyzer is analysis.ReadabilityCorpusAnalyzer
        assert aranorm.ReadabilityCorpusReport is analysis.ReadabilityCorpusReport
        assert aranorm.ReadabilityDoc is analysis.ReadabilityDoc

    def test_manifest_counts(self) -> None:
        from aranorm.capabilities import capabilities

        manifest = capabilities()
        assert manifest.counts["cli_commands"] == 84
        assert manifest.counts["public_exports"] == 349
        assert manifest.corpus_readability["functions"] == ["corpus_readability"]
        assert manifest.corpus_readability["engines"] == ["ReadabilityCorpusAnalyzer", "ArabicReadabilityAnalyzer"]
        assert manifest.corpus_readability["deterministic"] is True

    def test_capabilities_json_has_corpus_readability(self, capsys: pytest.CaptureFixture) -> None:
        assert main(["capabilities", "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert "corpus_readability" in payload
        assert payload["counts"]["cli_commands"] == 84
        assert payload["counts"]["public_exports"] == 349
