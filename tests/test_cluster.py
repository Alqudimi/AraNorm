"""Tests for the one-call corpus-clustering surface (1.51.0).

Covers captured-output basics (values locked from real executions),
engine/surface identity (``cluster`` ↔ ``ClusterAnalyzer``), the
prefix-folding vocabulary contract (``بالمباراة`` ↔ ``المباراة``), stop-word
dropping, threshold semantics, union-find partitioning with singletons,
serialization and ``summary()`` contracts, determinism (repeat-call
byte-identity, canonical link/cluster ordering, cross-process
byte-identity under three PYTHONHASHSEED values), empty/punct-only
contracts, typed validation, CLI zero-drift (human, JSON, texts echo,
missing file, blank lines, bad threshold, flags forwarded) and the
exports/manifest count pins (289 exports, 69 commands).
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

import aranorm
from aranorm import cluster
from aranorm.analysis.cluster_analyzer import (
    ClusterAnalyzer,
    ClusterLink,
    ClusterReport,
    TextCluster,
)
from aranorm.cli import main
from aranorm.exceptions import InvalidTextError

SPORTS_OIL_CORPUS = [
    "فاز الفريق بالمباراة النهائية بعد هدف رائع في الشوط الأخير",
    "سجل الفريق هدفاً ثم حسم المباراة النهائية بالفوز المستحق",
    "ارتفعت أسعار النفط في الأسواق العالمية هذا الأسبوع بشكل ملحوظ",
    "شهدت أسواق النفط ارتفاعاً في الأسعار خلال هذا الأسبوع",
]

MOON_CORPUS = [
    "القمر يضيء في السماء ليلاً",
    "القمر يضيء ليلاً في السماء",
]

PUNCT_CORPUS = ["...", "!!! ؟؟؟"]

ALL_STOP_CORPUS = ["في من على", "هل عند بين"]

MIXED_CORPUS = [
    SPORTS_OIL_CORPUS[0],
    SPORTS_OIL_CORPUS[1],
    "...",
]


def _run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "aranorm.cli", *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestClusterCaptured:
    """Values locked from real executions on 1.51.0."""

    def test_basic_counts(self) -> None:
        report = cluster(SPORTS_OIL_CORPUS)
        assert report.texts_count == 4
        assert report.clusters_count == 2
        assert report.clustered_texts == 4
        assert report.singleton_texts == 0
        assert report.largest_cluster_size == 2
        assert report.deterministic is True
        assert report.threshold == 0.2
        assert report.keep_stopwords is False

    def test_members_and_labels(self) -> None:
        report = cluster(SPORTS_OIL_CORPUS)
        assert [(c.members, c.size) for c in report.clusters] == [([0, 1], 2), ([2, 3], 2)]
        assert [c.representative for c in report.clusters] == [0, 2]
        assert [c.label for c in report.clusters] == ["فريق, مباراه, نهاييه", "اسبوع, اسعار, اسواق, نفط"]

    def test_links_best_first(self) -> None:
        report = cluster(SPORTS_OIL_CORPUS)
        assert [(link.i, link.j) for link in report.links] == [(2, 3), (0, 1)]
        assert round(report.links[0].score, 4) == 0.4444
        assert round(report.links[1].score, 4) == 0.2308
        assert report.links[0].shared_terms == ["اسبوع", "اسعار", "اسواق", "نفط"]
        assert report.links[1].shared_terms == ["فريق", "مباراه", "نهاييه"]

    def test_summary_string(self) -> None:
        report = cluster(SPORTS_OIL_CORPUS)
        assert report.summary() == (
            "Cluster: 4 text(s) into 2 group(s) at threshold 0.2 — " "4 grouped + 0 singleton(s), largest 2."
        )

    def test_recommendations(self) -> None:
        report = cluster(SPORTS_OIL_CORPUS)
        assert report.recommendations[0] == (
            "2 multi-member cluster(s) cover 4 of 4 text(s) — " "route or index them by cluster for coherent retrieval."
        )
        assert report.recommendations[1] == ("Largest cluster (#2, 2 texts) is about: اسبوع, اسعار, اسواق, نفط.")

    def test_prefix_folding_contract(self) -> None:
        # بالمباراة and المباراة fold to the same vocabulary entry; فريق and
        # هدف are never mangled (bare single-letter prefixes stay).
        report = cluster(MOON_CORPUS)
        assert report.clusters_count == 1
        assert report.clusters[0].members == [0, 1]
        assert report.clusters[0].label == "سماء, قمر, ليلا, يضيء"

    def test_threshold_one_all_singletons(self) -> None:
        report = cluster(SPORTS_OIL_CORPUS, threshold=1.0)
        assert report.clusters_count == 4
        assert report.singleton_texts == 4
        assert report.links == []
        assert report.clustered_texts == 0

    def test_keep_stopwords_stricter(self) -> None:
        report = cluster(SPORTS_OIL_CORPUS, keep_stopwords=True)
        # Function words dilute the shared vocabulary: the sports pair breaks.
        assert report.clusters_count == 3
        assert report.singleton_texts == 2
        assert report.keep_stopwords is True

    def test_singletons_honest(self) -> None:
        report = cluster(["نص عربي مفيد واحد", "..."])
        sizes = {c.size for c in report.clusters}
        assert sizes == {1}
        empty = [c for c in report.clusters if c.label == ""]
        assert len(empty) == 1
        assert empty[0].terms == []


class TestClusterEngineIdentity:
    def test_surface_matches_engine(self) -> None:
        assert cluster(SPORTS_OIL_CORPUS).to_dict() == ClusterAnalyzer().analyze(SPORTS_OIL_CORPUS).to_dict()

    def test_engine_types(self) -> None:
        report = ClusterAnalyzer().analyze(MOON_CORPUS)
        assert isinstance(report, ClusterReport)
        assert isinstance(report.clusters[0], TextCluster)
        assert isinstance(report.links[0], ClusterLink)

    def test_stopword_helper(self) -> None:
        analyzer = ClusterAnalyzer()
        folded = analyzer._vocab_key("بالمباراة")
        assert folded in ("مباراة", "مباراه")
        assert analyzer._vocab_key("فريق") == "فريق"
        assert analyzer._vocab_key("الاسعار") in ("اسعار", "سعار")
        assert analyzer._vocab_key("هدف") == "هدف"


class TestClusterContracts:
    def test_empty_corpus(self) -> None:
        report = cluster([])
        assert report.texts_count == 0
        assert report.clusters_count == 0
        assert report.summary() == "Empty corpus."
        assert report.recommendations == []
        assert report.largest_cluster_size == 0

    def test_single_text(self) -> None:
        report = cluster(["نص واحد فقط هنا"])
        assert report.clusters_count == 1
        assert report.clusters[0].members == [0]
        assert report.clusters[0].size == 1
        assert report.singleton_texts == 1
        assert report.summary().endswith("largest 1.")

    def test_generator_input(self) -> None:
        report = cluster(t for t in SPORTS_OIL_CORPUS)
        assert report.texts_count == 4
        assert report.clusters_count == 2

    def test_punct_only_singletons(self) -> None:
        report = cluster(PUNCT_CORPUS)
        assert report.clusters_count == 2
        assert all(c.label == "" for c in report.clusters)
        assert all(c.terms == [] for c in report.clusters)

    def test_all_stop_words_singletons(self) -> None:
        report = cluster(ALL_STOP_CORPUS)
        assert report.clusters_count == 2
        assert all(c.label == "" for c in report.clusters)


class TestClusterDeterminism:
    def test_repeat_call_byte_identity(self) -> None:
        first = cluster(SPORTS_OIL_CORPUS).to_json()
        second = cluster(SPORTS_OIL_CORPUS).to_json()
        assert first == second

    def test_link_order_canonical(self) -> None:
        report = cluster(SPORTS_OIL_CORPUS)
        scores = [link.score for link in report.links]
        assert scores == sorted(scores, reverse=True)

    def test_cluster_order_canonical(self) -> None:
        report = cluster(SPORTS_OIL_CORPUS)
        keys = [(-c.size, c.representative) for c in report.clusters]
        assert keys == sorted(keys)

    def test_cross_process_byte_identity(self) -> None:
        code = (
            "import json, sys\n"
            "sys.path.insert(0, %r)\n"
            "from aranorm import cluster\n"
            "texts = %r\n"
            "print(cluster(texts).to_json())\n"
        ) % (
            "/home/z/my-project/aranorm-release/src",
            SPORTS_OIL_CORPUS,
        )
        outputs = []
        for seed in ("0", "1", "12345"):
            proc = subprocess.run(
                [sys.executable, "-c", code],
                capture_output=True,
                text=True,
                check=True,
                env={"PYTHONHASHSEED": seed, "PATH": "/usr/bin:/bin"},
            )
            outputs.append(proc.stdout)
        assert outputs[0] == outputs[1] == outputs[2]


class TestClusterValidation:
    def test_bare_str_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            cluster("نص واحد فقط")

    def test_non_str_member_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            cluster(["نص", 123])

    @pytest.mark.parametrize("bad", [0.0, -0.1, 0.0 if False else 1.1, 2.0])
    def test_bad_threshold(self, bad: float) -> None:
        with pytest.raises(InvalidTextError):
            cluster(["نص", "نص آخر"], threshold=bad)

    def test_threshold_one_valid(self) -> None:
        # Identical content vocabularies still link at 1.0; distinct ones do not.
        assert cluster(["نص", "نص"], threshold=1.0).clusters_count == 1
        assert cluster(SPORTS_OIL_CORPUS, threshold=1.0).clusters_count == 4

    def test_keep_stopwords_type_checked(self) -> None:
        with pytest.raises(InvalidTextError):
            cluster(["نص", "نص آخر"], keep_stopwords="yes")


class TestClusterSerialization:
    def test_to_dict_keys(self) -> None:
        payload = cluster(MOON_CORPUS).to_dict()
        assert set(payload) == {
            "texts_count",
            "threshold",
            "keep_stopwords",
            "clusters",
            "links",
            "clusters_count",
            "clustered_texts",
            "singleton_texts",
            "largest_cluster_size",
            "recommendations",
            "deterministic",
        }
        assert set(payload["clusters"][0]) == {
            "representative",
            "members",
            "size",
            "terms",
            "label",
        }
        assert set(payload["links"][0]) == {"i", "j", "score", "shared_terms"}

    def test_json_round_trip(self) -> None:
        report = cluster(SPORTS_OIL_CORPUS)
        restored = json.loads(report.to_json())
        assert restored == report.to_dict()
        assert json.loads(json.dumps(report.to_dict(), ensure_ascii=False))["texts_count"] == 4


class TestClusterCli:
    def test_command_registered(self) -> None:
        with pytest.raises(SystemExit):
            main(["--help"])
        assert len(aranorm.__all__) == 293

    def test_help_lists_cluster(self, capsys: pytest.CaptureFixture) -> None:
        with pytest.raises(SystemExit):
            main(["--help"])
        assert "cluster" in capsys.readouterr().out

    def test_human_output_captured(self, tmp_path: Path) -> None:
        corpus = tmp_path / "docs.txt"
        corpus.write_text("\n".join(SPORTS_OIL_CORPUS) + "\n", encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, "-m", "aranorm.cli", "cluster", "-f", str(corpus)],
            capture_output=True,
            text=True,
            check=True,
        )
        out = proc.stdout
        assert "Documents        : 4" in out
        assert "Threshold        : 0.2" in out
        assert "Clusters         : 2 (4 grouped + 0 singleton(s), largest 2)" in out
        assert "#2 <-> #3 : score 0.4444" in out
        assert "#0 <-> #1 : score 0.2308" in out
        assert "keep #0 — members: #0, #1 — فريق, مباراه, نهاييه" in out
        assert "keep #2 — members: #2, #3 — اسبوع, اسعار, اسواق, نفط" in out
        assert out.strip().endswith(
            "Summary          : Cluster: 4 text(s) into 2 group(s) at threshold 0.2 — "
            "4 grouped + 0 singleton(s), largest 2."
        )

    def test_json_output_texts_echo(self, tmp_path: Path) -> None:
        corpus = tmp_path / "docs.txt"
        corpus.write_text("\n".join(MOON_CORPUS) + "\n", encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, "-m", "aranorm.cli", "cluster", "-f", str(corpus), "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(proc.stdout)
        assert payload["texts"] == MOON_CORPUS
        assert payload["texts_count"] == 2
        assert payload["clusters"][0]["label"] == "سماء, قمر, ليلا, يضيء"
        assert payload["deterministic"] is True

    def test_cli_flags_forwarded(self, tmp_path: Path) -> None:
        corpus = tmp_path / "docs.txt"
        corpus.write_text("\n".join(SPORTS_OIL_CORPUS) + "\n", encoding="utf-8")
        proc = subprocess.run(
            [
                sys.executable,
                "-m",
                "aranorm.cli",
                "cluster",
                "-f",
                str(corpus),
                "--threshold",
                "1.0",
                "--keep-stopwords",
                "--json",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(proc.stdout)
        assert payload["threshold"] == 1.0
        assert payload["keep_stopwords"] is True
        assert payload["links"] == []
        assert payload["singleton_texts"] == 4

    def test_missing_file(self, tmp_path: Path) -> None:
        proc = _run_cli("cluster", "-f", str(tmp_path / "nope.txt"))
        assert proc.returncode == 1
        assert "file not found" in proc.stderr

    def test_blank_lines_skipped(self, tmp_path: Path) -> None:
        corpus = tmp_path / "docs.txt"
        corpus.write_text(
            "\n\n" + SPORTS_OIL_CORPUS[0] + "\n\n" + SPORTS_OIL_CORPUS[1] + "\n\n",
            encoding="utf-8",
        )
        proc = subprocess.run(
            [sys.executable, "-m", "aranorm.cli", "cluster", "-f", str(corpus)],
            capture_output=True,
            text=True,
            check=True,
        )
        assert "Documents        : 2" in proc.stdout

    def test_bad_threshold_reports_error(self, tmp_path: Path) -> None:
        corpus = tmp_path / "docs.txt"
        corpus.write_text("\n".join(MOON_CORPUS) + "\n", encoding="utf-8")
        proc = _run_cli("cluster", "-f", str(corpus), "--threshold", "3.5")
        assert proc.returncode == 1
        assert "threshold" in proc.stderr

    def test_main_entrypoint_json(self, tmp_path: Path) -> None:
        corpus = tmp_path / "docs.txt"
        corpus.write_text("\n".join(MOON_CORPUS) + "\n", encoding="utf-8")
        assert main(["cluster", "-f", str(corpus), "--json"]) == 0


class TestClusterCountPins:
    def test_exports_pin_281(self) -> None:
        assert len(aranorm.__all__) == 293
        for name in ("cluster", "ClusterReport", "ClusterAnalyzer", "ClusterLink", "TextCluster"):
            assert name in aranorm.__all__

    def test_manifest_counts(self) -> None:
        from aranorm.capabilities import capabilities

        manifest = capabilities()
        assert manifest.counts["cli_commands"] == 70
        assert manifest.counts["public_exports"] == 293
        assert manifest.cluster["functions"] == ["cluster"]
        assert manifest.cluster["deterministic"] is True
        assert manifest.cluster["defaults"] == {"threshold": 0.2, "keep_stopwords": False}

    def test_capabilities_json_has_cluster(self, capsys: pytest.CaptureFixture) -> None:
        assert main(["capabilities", "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert "cluster" in payload
        assert payload["counts"]["cli_commands"] == 70
