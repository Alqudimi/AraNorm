"""Tests for the one-call corpus topic-classification surface (1.52.0).

Covers captured-output basics (values locked from real executions),
zero drift with the toolkit surface (``corpus_topics`` ↔
``analyze_topics``), the first-occurrence distribution contract, the
dominant-topic tie rule, the honest classified/unclassified split,
serialization and ``summary()`` contracts, determinism (repeat-call
byte-identity and cross-process byte-identity under three
PYTHONHASHSEED values), empty/punct-only/single/generator contracts,
typed validation, CLI zero-drift (human, JSON, texts echo, missing
file, blank lines) and the exports/manifest count pins (289 exports,
69 commands).
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

import aranorm
from aranorm import corpus_topics
from aranorm.analysis.topic_classifier import (
    TopicCorpusAnalyzer,
    analyze_topics,
)
from aranorm.cli import main
from aranorm.exceptions import InvalidTextError

NEWS_FEED = [
    "سجل اللاعب الهدف الحاسم في مباراة الأمس وفاز الفريق",
    "تأهل النادي إلى نهائي الدوري بعد فوز مهم أمام الجمهور",
    "ارتفعت أسهم البورصة هذا الأسبوع وأعلنت الشركات أرباحاً قياسية",
    "المحكمة أصدرت حكماً بالبراءة بعد الاستماع لشهادة الشاهد",
    "شكراً لكم على المتابعة",
]

SPORT_ONLY = [
    "سجل اللاعب الهدف الحاسم في مباراة الأمس وفاز الفريق",
    "تأهل النادي إلى نهائي الدوري بعد فوز مهم أمام الجمهور",
]

PUNCT_CORPUS = ["...", "!!! ؟؟؟"]

TIE_CORPUS = [
    "سجل اللاعب الهدف الحاسم في مباراة الأمس وفاز الفريق",
    "المحكمة أصدرت حكماً بالبراءة بعد الاستماع لشهادة الشاهد",
]


def _run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "aranorm.cli", *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestTopicsCaptured:
    """Values locked from real executions on 1.52.0."""

    def test_basic_counts(self) -> None:
        report = corpus_topics(NEWS_FEED)
        assert report.texts_count == 5
        assert report.dominant_topic == "sport"
        assert report.dominant_count == 2
        assert report.classified == 4
        assert report.unclassified == 1

    def test_distribution_first_occurrence_order(self) -> None:
        report = corpus_topics(NEWS_FEED)
        assert report.distribution == {"sport": 2, "economy": 1, "legal": 1, "general": 1}
        assert list(report.distribution) == ["sport", "economy", "legal", "general"]

    def test_per_document_verdicts(self) -> None:
        report = corpus_topics(NEWS_FEED)
        assert [(d.index, d.primary_topic) for d in report.documents] == [
            (0, "sport"),
            (1, "sport"),
            (2, "economy"),
            (3, "legal"),
            (4, "general"),
        ]
        assert [round(d.primary_score, 4) for d in report.documents] == [2.55, 3.95, 2.7, 1.35, 0.0]
        assert [round(d.confidence, 4) for d in report.documents] == [1.0, 1.0, 1.0, 1.0, 0.0]
        assert [d.top_topics for d in report.documents] == [
            ["sport", "community", "culture"],
            ["sport", "community", "culture"],
            ["economy", "community", "culture"],
            ["legal", "community", "culture"],
            ["community", "culture", "economy"],
        ]
        assert [d.topic_word_count for d in report.documents] == [2, 3, 2, 1, 0]

    def test_summary_string(self) -> None:
        report = corpus_topics(NEWS_FEED)
        assert report.summary() == (
            'Topics: 5 text(s) — dominant "sport" (2 doc(s), 40%), ' "4 classified + 1 without topic evidence."
        )

    def test_recommendations(self) -> None:
        report = corpus_topics(NEWS_FEED)
        assert report.recommendations[0] == (
            "1 document(s) showed no topic evidence — review them individually with "
            "analyze_topics() or seed domain terms via TopicClassifier.add_terms()."
        )
        assert report.recommendations[1] == (
            "Mixed-topic corpus — route documents by their primary_topic, or group "
            "same-subject documents with cluster() and rank matches with search()."
        )

    def test_zero_drift_with_analyze_topics(self) -> None:
        report = corpus_topics(NEWS_FEED)
        for doc in report.documents:
            single = analyze_topics(NEWS_FEED[doc.index])
            assert doc.primary_topic == single.primary_topic
            assert doc.primary_score == single.primary_score
            assert doc.confidence == single.confidence
            assert doc.top_topics == single.top_topics
            assert doc.topic_word_count == single.topic_word_count

    def test_dominant_tie_first_occurrence(self) -> None:
        report = corpus_topics(TIE_CORPUS)
        assert report.dominant_topic == "sport"  # sport precedes legal in the input
        assert report.dominant_count == 1
        assert report.distribution == {"sport": 1, "legal": 1}

    def test_whole_corpus_single_topic_recommendation(self) -> None:
        report = corpus_topics(SPORT_ONLY)
        assert report.dominant_topic == "sport"
        assert report.dominant_count == 2
        assert report.unclassified == 0
        assert report.recommendations == [
            'The whole corpus maps to one topic ("sport") — route it as a '
            "single-topic collection or verify diversity with cluster()."
        ]

    def test_no_evidence_recommendation(self) -> None:
        report = corpus_topics(PUNCT_CORPUS)
        assert report.classified == 0
        assert report.unclassified == 2
        assert report.dominant_topic == "general"
        assert report.recommendations == [
            "No topic evidence in any document — the texts may be too short or "
            "off-lexicon; extend the lexicon with TopicClassifier.add_terms() or "
            "check the spelling with analyze_spelling()."
        ]

    def test_unclassified_honest_split(self) -> None:
        # A 'general' primary with a zero score is without evidence, not a
        # confident verdict.
        report = corpus_topics(NEWS_FEED)
        last = report.documents[-1]
        assert last.primary_topic == "general"
        assert last.primary_score == 0.0
        assert report.unclassified == 1


class TestTopicsContracts:
    def test_empty_iterable(self) -> None:
        report = corpus_topics([])
        assert report.texts_count == 0
        assert report.documents == []
        assert report.distribution == {}
        assert report.dominant_topic is None
        assert report.dominant_count == 0
        assert report.classified == 0
        assert report.unclassified == 0
        assert report.recommendations == []
        assert report.summary() == "Empty corpus."

    def test_single_document(self) -> None:
        report = corpus_topics([NEWS_FEED[0]])
        assert report.texts_count == 1
        assert report.documents[0].primary_topic == "sport"
        assert report.dominant_topic == "sport"
        assert report.summary() == (
            'Topics: 1 text(s) — dominant "sport" (1 doc(s), 100%), ' "1 classified + 0 without topic evidence."
        )

    def test_generator_input(self) -> None:
        report = corpus_topics(t for t in NEWS_FEED)
        assert report.texts_count == 5
        assert report.dominant_topic == "sport"

    def test_bare_str_rejected(self) -> None:
        with pytest.raises(InvalidTextError, match="iterable of str documents"):
            corpus_topics(NEWS_FEED[0])

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError, match="index 2"):
            corpus_topics([NEWS_FEED[0], NEWS_FEED[1], 123])

    def test_to_dict_round_trip(self) -> None:
        report = corpus_topics(NEWS_FEED)
        payload = report.to_dict()
        assert payload["texts_count"] == 5
        assert payload["dominant_topic"] == "sport"
        assert payload["documents"][0]["index"] == 0
        assert payload["documents"][0]["primary_topic"] == "sport"
        assert json.loads(json.dumps(payload)) == payload

    def test_to_json_round_trip(self) -> None:
        report = corpus_topics(NEWS_FEED)
        assert json.loads(report.to_json()) == report.to_dict()

    def test_repeat_call_byte_identity(self) -> None:
        first = corpus_topics(NEWS_FEED).to_json()
        second = corpus_topics(NEWS_FEED).to_json()
        assert first == second

    def test_cross_process_byte_identity(self) -> None:
        script = (
            "from aranorm import corpus_topics; import hashlib;"
            f"print(hashlib.sha256(corpus_topics({NEWS_FEED!r}).to_json().encode()).hexdigest())"
        )
        hashes = set()
        for seed in ("0", "1", "42"):
            out = subprocess.run(
                [sys.executable, "-c", script],
                capture_output=True,
                text=True,
                check=True,
                env={"PYTHONHASHSEED": seed, "PATH": "/usr/bin:/bin:/usr/local/bin"},
            )
            hashes.add(out.stdout.strip())
        assert len(hashes) == 1

    def test_engine_surface_identity(self) -> None:
        assert corpus_topics(NEWS_FEED).to_dict() == TopicCorpusAnalyzer().analyze(NEWS_FEED).to_dict()

    def test_report_dataclasses_exposed(self) -> None:
        for name in ("TopicCorpusAnalyzer", "TopicCorpusReport", "TopicDoc"):
            assert name in aranorm.__all__
        assert "corpus_topics" in aranorm.__all__


class TestTopicsCLI:
    def test_human_output(self, tmp_path: Path) -> None:
        corpus = tmp_path / "feed.txt"
        corpus.write_text("\n".join(NEWS_FEED) + "\n", encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, "-m", "aranorm.cli", "topicsreport", "-f", str(corpus)],
            capture_output=True,
            text=True,
            check=True,
        )
        out = proc.stdout
        assert "Documents        : 5" in out
        assert "Dominant topic   : sport (2 doc(s))" in out
        assert "Classified       : 4 + 1 without topic evidence" in out
        assert "  sport       : 2" in out
        assert "  economy     : 1" in out
        assert "#0 — sport        score 2.55 confidence 1.00 top: sport, community, culture" in out
        assert "#4 — general      score 0.00 confidence 0.00 top: community, culture, economy" in out
        assert out.strip().endswith(
            'Summary          : Topics: 5 text(s) — dominant "sport" (2 doc(s), 40%), '
            "4 classified + 1 without topic evidence."
        )

    def test_json_output_texts_echo(self, tmp_path: Path) -> None:
        corpus = tmp_path / "feed.txt"
        corpus.write_text("\n".join(SPORT_ONLY) + "\n", encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, "-m", "aranorm.cli", "topicsreport", "-f", str(corpus), "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(proc.stdout)
        assert payload["texts"] == SPORT_ONLY
        assert payload["texts_count"] == 2
        assert payload["dominant_topic"] == "sport"
        assert payload["classified"] == 2
        assert payload["unclassified"] == 0

    def test_missing_file(self, tmp_path: Path) -> None:
        proc = _run_cli("topicsreport", "-f", str(tmp_path / "nope.txt"))
        assert proc.returncode == 1
        assert "file not found" in proc.stderr

    def test_blank_lines_skipped(self, tmp_path: Path) -> None:
        corpus = tmp_path / "feed.txt"
        corpus.write_text("\n\n" + NEWS_FEED[0] + "\n\n" + NEWS_FEED[2] + "\n\n", encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, "-m", "aranorm.cli", "topicsreport", "-f", str(corpus)],
            capture_output=True,
            text=True,
            check=True,
        )
        assert "Documents        : 2" in proc.stdout

    def test_main_entrypoint_json(self, tmp_path: Path) -> None:
        corpus = tmp_path / "feed.txt"
        corpus.write_text("\n".join(SPORT_ONLY) + "\n", encoding="utf-8")
        assert main(["topicsreport", "-f", str(corpus), "--json"]) == 0

    def test_help_lists_topicsreport(self) -> None:
        proc = _run_cli("--help")
        assert "topicsreport" in proc.stdout


class TestTopicsCountPins:
    def test_exports_pin_285(self) -> None:
        assert len(aranorm.__all__) == 317
        for name in ("corpus_topics", "TopicCorpusReport", "TopicCorpusAnalyzer", "TopicDoc"):
            assert name in aranorm.__all__

    def test_manifest_counts(self) -> None:
        from aranorm.capabilities import capabilities

        manifest = capabilities()
        assert manifest.counts["cli_commands"] == 76
        assert manifest.counts["public_exports"] == 317
        assert manifest.topics["functions"] == ["corpus_topics"]
        assert manifest.topics["deterministic"] is True
        assert manifest.topics["engines"] == ["TopicCorpusAnalyzer", "TopicClassifier"]

    def test_capabilities_json_has_topics(self, capsys: pytest.CaptureFixture) -> None:
        assert main(["capabilities", "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert "topics" in payload
        assert payload["counts"]["cli_commands"] == 76
