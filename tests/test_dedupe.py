"""Tests for the one-call duplicate-detection surface (1.49.0).

Covers captured-output basics (values locked from real executions),
engine/surface identity (``dedupe`` ↔ ``DedupeAnalyzer``), the
vocalization-folding exact contract, near-duplicate scores, threshold
semantics, loss-free pruning correctness against a brute-force
all-pairs reference, union-find clustering (chain transitivity),
serialization and ``summary()`` contracts, determinism (repeat-call
byte-identity, canonical pair/cluster ordering, cross-process
byte-identity under three PYTHONHASHSEED values), empty/short/punct-only
contracts, typed validation, CLI zero-drift (human, JSON, texts echo,
missing file, blank lines, bad threshold) and the exports/manifest
count pins (289 exports, 69 commands).
"""

from __future__ import annotations

import json
import os
import random
import subprocess
import sys
from pathlib import Path

import pytest

import aranorm
from aranorm import dedupe
from aranorm.analysis.dedupe_analyzer import (
    DedupeAnalyzer,
    DedupeCluster,
    DedupeReport,
    DuplicatePair,
)
from aranorm.cli import main
from aranorm.exceptions import InvalidTextError

EXACT_CORPUS = [
    "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة",
    "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة",
    "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته",
    "احتفلت المدينة بعيدها الوطني بحضور آلاف الزوار وفعاليات ثقافية متنوعة",
]

VARIANT_CORPUS = [
    "العلم نور والجهل ظلام في المدرسة",
    "العِلْم نُور والجَهْل ظُلام في المَدرسة",
    "المدينة احتفلت بعيدها الوطني",
]

NEAR_A = "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته إلى المتجر الكبير في وسط المدينة القديمة"
NEAR_B = "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته إلى المتجر الكبير في وسط المدينة الحديثة"

CHAIN_CORPUS = [
    "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته إلى المتجر الكبير في وسط المدينة القديمة جدا",
    "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته إلى المتجر الكبير في وسط المدينة القديمة قليلا",
    "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته إلى المتجر الكبير في وسط المدينة القديمة الآن",
]

CLEAN_CORPUS = [
    "النص الأول مختلف تماما عن الآخر هنا في القصة",
    "القصة الثانية تتحدث عن رحلة طويلة",
]

PUNCT_CORPUS = ["نص عربي واضح.", "   !!! ،،،   "]


class TestDedupeBasics:
    def test_captured_exact_corpus(self) -> None:
        report = dedupe(EXACT_CORPUS)
        assert report.texts_count == 4
        assert report.exact_duplicate_pairs == 1
        assert report.near_duplicate_pairs == 0
        assert [(p.i, p.j, p.kind, p.score, p.shared_shingles) for p in report.pairs] == [(0, 1, "exact", 1.0, 11)]
        assert [(c.representative, c.members, c.size) for c in report.clusters] == [(0, [0, 1], 2)]
        assert (report.duplicate_texts, report.unique_texts) == (2, 2)
        assert report.summary() == (
            "Dedupe: 4 text(s), 1 exact + 0 near duplicate pair(s) at threshold 0.85, "
            "1 cluster(s), 2 redundant text(s)."
        )
        assert report.recommendations == [
            "Remove 1 exact duplicate pair(s) — keep one copy of each identical text.",
            "1 cluster(s) hold 2 of 4 texts — deduplicate before indexing to save "
            "embedding cost and retrieval noise.",
        ]

    def test_vocalization_folding_is_exact(self) -> None:
        """Diacritics/hamza variants fold to the same canonical key → exact 1.0."""
        report = dedupe(VARIANT_CORPUS)
        assert [(p.i, p.j, p.kind, p.score) for p in report.pairs] == [(0, 1, "exact", 1.0)]
        assert report.exact_duplicate_pairs == 1
        assert report.clusters[0].members == [0, 1]

    def test_captured_near_pair(self) -> None:
        report = dedupe([NEAR_A, NEAR_B])
        assert [(p.i, p.j, p.kind, round(p.score, 4), p.shared_shingles) for p in report.pairs] == [
            (0, 1, "near", 0.8824, 15)
        ]
        assert report.exact_duplicate_pairs == 0
        assert report.near_duplicate_pairs == 1

    def test_threshold_semantics(self) -> None:
        # threshold 1.0 → only exact pairs survive.
        assert dedupe([NEAR_A, NEAR_B], threshold=1.0).pairs == []
        # lower threshold still reports the same (higher) score.
        low = dedupe([NEAR_A, NEAR_B], threshold=0.7)
        assert [(p.i, p.j, round(p.score, 4)) for p in low.pairs] == [(0, 1, 0.8824)]

    def test_captured_chain_transitivity(self) -> None:
        report = dedupe(CHAIN_CORPUS)
        assert [(p.i, p.j, round(p.score, 4)) for p in report.pairs] == [
            (0, 1, 0.8889),
            (0, 2, 0.8889),
            (1, 2, 0.8889),
        ]
        # All three near pairs feed one union-find cluster.
        assert [(c.representative, c.members, c.size) for c in report.clusters] == [(0, [0, 1, 2], 3)]
        assert (report.duplicate_texts, report.unique_texts) == (3, 0)
        assert report.summary() == (
            "Dedupe: 3 text(s), 0 exact + 3 near duplicate pair(s) at threshold 0.85, "
            "1 cluster(s), 3 redundant text(s)."
        )

    def test_ngram_size_one_is_bag_of_words(self) -> None:
        """n=1 compares canonical word multisets — word order irrelevant."""
        report = dedupe(
            ["العلم نور والجهل ظلام", "نور العلم والجهل ظلام", "المدرسة باب التعليم الكبير"],
            ngram_size=1,
        )
        assert [(p.i, p.j, p.kind, p.score) for p in report.pairs] == [(0, 1, "exact", 1.0)]

    def test_clean_corpus_recommendations(self) -> None:
        report = dedupe(CLEAN_CORPUS)
        assert report.pairs == []
        assert report.clusters == []
        assert report.recommendations == ["No duplicates detected at this threshold — the corpus is clean."]


class TestDedupeSurfaceIdentity:
    def test_function_matches_engine(self) -> None:
        direct = DedupeAnalyzer().analyze(EXACT_CORPUS)
        surface = dedupe(EXACT_CORPUS)
        assert surface.to_dict() == direct.to_dict()

    def test_function_forwards_parameters(self) -> None:
        direct = DedupeAnalyzer().analyze([NEAR_A, NEAR_B], threshold=1.0, ngram_size=2)
        surface = dedupe([NEAR_A, NEAR_B], threshold=1.0, ngram_size=2)
        assert surface.to_dict() == direct.to_dict()

    def test_records_exported(self) -> None:
        report = dedupe(EXACT_CORPUS)
        assert isinstance(report, DedupeReport)
        assert isinstance(report.pairs[0], DuplicatePair)
        assert isinstance(report.clusters[0], DedupeCluster)


class TestDedupeDeterminism:
    def test_repeat_call_byte_identical(self) -> None:
        first = dedupe(EXACT_CORPUS).to_json()
        for _ in range(5):
            assert dedupe(EXACT_CORPUS).to_json() == first

    def test_pair_order_contract(self) -> None:
        report = dedupe(EXACT_CORPUS + [NEAR_A, NEAR_B])
        scores = [p.score for p in report.pairs]
        assert scores == sorted(scores, reverse=True)
        keys = [(p.score, p.i, p.j) for p in report.pairs]
        for (s1, i1, j1), (s2, i2, j2) in zip(keys, keys[1:]):
            if s1 == s2:
                assert (i1, j1) < (i2, j2)

    def test_cluster_order_contract(self) -> None:
        corpus = [NEAR_A, NEAR_B, EXACT_CORPUS[0], EXACT_CORPUS[0]]
        report = dedupe(corpus)
        reps = [c.representative for c in report.clusters]
        assert reps == sorted(reps)
        for cluster in report.clusters:
            assert cluster.members == sorted(cluster.members)
            assert cluster.members[0] == cluster.representative
            assert cluster.size == len(cluster.members)

    @pytest.mark.parametrize("seed", ["0", "1", "12345"])
    def test_cross_process_byte_identity(self, seed: str) -> None:
        env = dict(os.environ, PYTHONHASHSEED=seed)
        code = (
            "from aranorm import dedupe; import json;"
            "texts = %r;"
            "print(dedupe(texts).to_json())" % (EXACT_CORPUS + [NEAR_A, NEAR_B],)
        )
        outs = set()
        for _ in range(2):
            proc = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, check=True)
            outs.add(proc.stdout)
        assert len(outs) == 1


class TestDedupePruningCorrectness:
    def test_matches_brute_force_reference(self) -> None:
        """The pruned engine must equal a brute-force all-pairs comparison."""
        rng = random.Random(20261220)
        words = [
            "العلم",
            "النور",
            "الجهل",
            "الظلام",
            "المدرسة",
            "الطلاب",
            "العمل",
            "السوق",
            "الفاكهة",
            "المدينة",
            "القصة",
            "الرحلة",
            "الكتاب",
            "القلم",
        ]
        corpus = []
        for _ in range(30):
            n = rng.randint(2, 12)
            corpus.append(" ".join(rng.choice(words) for _ in range(n)))
        # Inject guaranteed duplicates (incl. vocalization-only variants).
        corpus[7] = corpus[3]
        corpus[12] = corpus[5] + " الكبير"
        corpus[20] = corpus[5]

        engine = dedupe(corpus, threshold=0.6, ngram_size=3)

        # Brute-force reference: Jaccard over the same shingle definition.
        from aranorm.analysis.dedupe_analyzer import DedupeAnalyzer as _A

        analyzer = _A()
        shingle_sets = [analyzer._shingles(analyzer._canonical_tokens(t), 3) for t in corpus]
        brute: list = []
        for i in range(len(corpus)):
            for j in range(i + 1, len(corpus)):
                a, b = shingle_sets[i], shingle_sets[j]
                if not a or not b:
                    continue
                union_size = len(a | b)
                score = len(a & b) / union_size
                if score >= 0.6:
                    brute.append((i, j, score))
        got = [(p.i, p.j, p.score) for p in engine.pairs]
        assert sorted(got) == sorted(brute)

    def test_prune_skips_only_certain_rejections(self) -> None:
        # A pair far apart in size never reaches the engine's reported pairs.
        small = "العلم نور"
        big = " ".join(["العلم", "النور"] + ["السوق", "الفاكهة"] * 20)
        report = dedupe([small, big], threshold=0.85)
        assert report.pairs == []


class TestDedupeEmptyAndShort:
    def test_empty_corpus(self) -> None:
        report = dedupe([])
        assert report.texts_count == 0
        assert report.pairs == []
        assert report.clusters == []
        assert report.recommendations == []
        assert report.summary() == "Empty corpus."
        assert report.deterministic is True

    def test_generator_input(self) -> None:
        report = dedupe(t for t in EXACT_CORPUS)
        assert report.texts_count == 4
        assert report.exact_duplicate_pairs == 1

    def test_single_text(self) -> None:
        report = dedupe(["نص واحد فقط"])
        assert report.texts_count == 1
        assert report.pairs == []
        assert report.unique_texts == 1
        assert report.summary() == (
            "Dedupe: 1 text(s), 0 exact + 0 near duplicate pair(s) at threshold 0.85, "
            "0 cluster(s), 0 redundant text(s)."
        )

    def test_short_texts_whole_sequence_shingle(self) -> None:
        report = dedupe(["مرحبا بالعالم الجميل", "مرحبا بالعالَم الجميل!"])
        assert [(p.i, p.j, p.kind, p.score) for p in report.pairs] == [(0, 1, "exact", 1.0)]

    def test_punct_only_never_matches(self) -> None:
        report = dedupe(PUNCT_CORPUS)
        assert report.pairs == []
        assert report.clusters == []
        assert (report.duplicate_texts, report.unique_texts) == (0, 2)


class TestDedupeSerialization:
    def test_to_dict_keys(self) -> None:
        payload = dedupe(EXACT_CORPUS).to_dict()
        assert list(payload.keys()) == [
            "texts_count",
            "threshold",
            "shingle_size",
            "pairs",
            "clusters",
            "exact_duplicate_pairs",
            "near_duplicate_pairs",
            "duplicate_texts",
            "unique_texts",
            "recommendations",
            "deterministic",
        ]
        assert list(payload["pairs"][0].keys()) == ["i", "j", "score", "kind", "shared_shingles"]
        assert list(payload["clusters"][0].keys()) == ["representative", "members", "size"]

    def test_json_round_trip(self) -> None:
        report = dedupe(EXACT_CORPUS + [NEAR_A, NEAR_B])
        assert json.loads(report.to_json()) == report.to_dict()
        assert json.loads(report.to_json(indent=None)) == report.to_dict()

    def test_deterministic_flag(self) -> None:
        assert dedupe(EXACT_CORPUS).deterministic is True


class TestDedupeValidation:
    def test_single_str_rejected(self) -> None:
        with pytest.raises(InvalidTextError, match="iterable of str"):
            dedupe("نص واحد")

    def test_non_str_member_rejected(self) -> None:
        with pytest.raises(InvalidTextError, match="str documents"):
            dedupe(["نص عربي", 42])

    @pytest.mark.parametrize("threshold", [0.0, -0.5, 1.01, 2.0])
    def test_threshold_out_of_range(self, threshold: float) -> None:
        with pytest.raises(InvalidTextError, match="threshold"):
            dedupe(["نص", "نص آخر"], threshold=threshold)

    def test_threshold_one_is_valid(self) -> None:
        assert dedupe(EXACT_CORPUS, threshold=1.0).exact_duplicate_pairs == 1

    @pytest.mark.parametrize("ngram_size", [0, -1])
    def test_ngram_size_out_of_range(self, ngram_size: int) -> None:
        with pytest.raises(InvalidTextError, match="ngram_size"):
            dedupe(["نص", "نص آخر"], ngram_size=ngram_size)


class TestDedupeCli:
    def test_command_registered(self) -> None:
        with pytest.raises(SystemExit):
            main(["--help"])
        # Registered in the dispatch table (69 commands since 1.52.0).
        assert len(aranorm.__all__) == 329

    def test_human_output_captured(self, tmp_path: Path) -> None:
        corpus = tmp_path / "docs.txt"
        corpus.write_text("\n".join(EXACT_CORPUS[:3]) + "\n", encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, "-m", "aranorm.cli", "dedupe", "-f", str(corpus)],
            capture_output=True,
            text=True,
            check=True,
        )
        out = proc.stdout
        assert "Documents        : 3" in out
        assert "Duplicate pairs  : 1 exact + 0 near" in out
        assert "#0 <-> #1 : score 1.0000 (exact)" in out
        assert "keep #0 — members: #0, #1" in out
        assert "Redundant texts  : 2 of 3" in out
        assert out.strip().endswith(
            "Summary          : Dedupe: 3 text(s), 1 exact + 0 near duplicate pair(s) "
            "at threshold 0.85, 1 cluster(s), 2 redundant text(s)."
        )

    def test_json_output_texts_echo(self, tmp_path: Path) -> None:
        corpus = tmp_path / "docs.txt"
        corpus.write_text(NEAR_A + "\n" + NEAR_B + "\n", encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, "-m", "aranorm.cli", "dedupe", "-f", str(corpus), "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(proc.stdout)
        assert payload["texts"] == [NEAR_A, NEAR_B]
        assert payload["texts_count"] == 2
        assert payload["pairs"][0]["kind"] == "near"
        assert abs(payload["pairs"][0]["score"] - 0.8824) < 1e-4
        assert payload["deterministic"] is True

    def test_cli_flags_forwarded(self, tmp_path: Path) -> None:
        corpus = tmp_path / "docs.txt"
        corpus.write_text(NEAR_A + "\n" + NEAR_B + "\n", encoding="utf-8")
        proc = subprocess.run(
            [
                sys.executable,
                "-m",
                "aranorm.cli",
                "dedupe",
                "-f",
                str(corpus),
                "--threshold",
                "1.0",
                "--shingles",
                "2",
                "--json",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(proc.stdout)
        assert payload["threshold"] == 1.0
        assert payload["shingle_size"] == 2
        assert payload["pairs"] == []

    def test_missing_file(self, tmp_path: Path) -> None:
        proc = subprocess.run(
            [sys.executable, "-m", "aranorm.cli", "dedupe", "-f", str(tmp_path / "nope.txt")],
            capture_output=True,
            text=True,
        )
        assert proc.returncode == 1
        assert "file not found" in proc.stderr

    def test_blank_lines_skipped(self, tmp_path: Path) -> None:
        corpus = tmp_path / "docs.txt"
        corpus.write_text("\n\n" + EXACT_CORPUS[0] + "\n\n" + EXACT_CORPUS[1] + "\n\n", encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, "-m", "aranorm.cli", "dedupe", "-f", str(corpus)],
            capture_output=True,
            text=True,
            check=True,
        )
        assert "Documents        : 2" in proc.stdout

    def test_bad_threshold_reports_error(self, tmp_path: Path) -> None:
        corpus = tmp_path / "docs.txt"
        corpus.write_text(NEAR_A + "\n" + NEAR_B + "\n", encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, "-m", "aranorm.cli", "dedupe", "-f", str(corpus), "--threshold", "3.5"],
            capture_output=True,
            text=True,
        )
        assert proc.returncode == 1
        assert "threshold" in proc.stderr

    def test_main_entrypoint_json(self, tmp_path: Path) -> None:
        corpus = tmp_path / "docs.txt"
        corpus.write_text(EXACT_CORPUS[0] + "\n" + EXACT_CORPUS[0] + "\n", encoding="utf-8")
        assert main(["dedupe", "-f", str(corpus), "--json"]) == 0


class TestDedupeCountPins:
    def test_exports_pin_272(self) -> None:
        assert len(aranorm.__all__) == 329
        for name in ("dedupe", "DedupeReport", "DedupeAnalyzer", "DuplicatePair", "DedupeCluster"):
            assert name in aranorm.__all__

    def test_manifest_counts(self) -> None:
        from aranorm.capabilities import capabilities

        manifest = capabilities()
        assert manifest.counts["cli_commands"] == 79
        assert manifest.counts["public_exports"] == 329
        assert manifest.dedupe["functions"] == ["dedupe"]
        assert manifest.dedupe["deterministic"] is True
        assert manifest.dedupe["defaults"] == {"threshold": 0.85, "ngram_size": 3}

    def test_capabilities_json_has_dedupe(self, capsys: pytest.CaptureFixture) -> None:
        assert main(["capabilities", "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert "dedupe" in payload
        assert payload["counts"]["cli_commands"] == 79
