"""Tests for the one-call corpus root-derivation surface (since 1.67.0).

Every captured value below was executed against the real engine before
being locked here. The 1.67.0 headline contracts:

1. **Zero drift** — the per-document verdicts inside the report agree
   field-for-field with ``roots(t)`` for every document: the corpus
   engine runs the exact default ``RootDensityAnalyzer`` and carries
   every ``RootDensityResult.to_dict()`` field.
2. **Engine-native evidence gate** — the analyzer returns its
   zero-content default when fewer than ``ROOT_MIN_WORDS`` (3) content
   tokens are examined, so such documents are reported *without
   root-derivation evidence*, never a measurement.
3. **Corpus aggregates** — the distinct-root vocabulary
   (``corpus_unique_roots``), the dominant roots ranked by corpus-wide
   occurrence with the exact engine pipeline replayed through the
   engine's own helpers, the mean/spread family over the documents
   with evidence, the canonical ``label_distribution``, the
   richest/most-repetitive triage with the earlier-index tie rule and
   deterministic recommendations.
"""

import json
import os
import subprocess
import sys

import pytest

import aranorm
from aranorm import (
    InvalidTextError,
    RootCorpusAnalyzer,
    RootCorpusReport,
    RootDoc,
    corpus_roots,
    roots,
)
from aranorm.analysis.root_corpus import (
    REPETITIVE_DIVERSITY_THRESHOLD,
    ROOT_LABEL_ORDER,
    ROOT_MIN_WORDS,
    ROOT_REPORT_LIMIT,
    analyze_corpus_roots,
)

# Executed before locking (1.67.0): the three-document literary corpus.
LITERARY_CORPUS = [
    "يكتب الكاتب كتاباً ويقرأ القارئ قراءة",
    "العلم نور والعمل ثمرة النجاح.",
    "المدرسة نظيفة والحديقة واسعة",
]


class TestCapturedLiteraryCorpus:
    def test_captured_counts(self) -> None:
        report = corpus_roots(LITERARY_CORPUS)
        assert report.texts_count == 3
        assert (report.evidenced, report.unevidenced) == (3, 0)

    def test_captured_corpus_aggregates(self) -> None:
        report = corpus_roots(LITERARY_CORPUS)
        assert report.corpus_unique_roots == 11
        assert report.total_examined == 15
        assert report.mean_diversity == 0.9283
        assert report.mean_unique_roots == 3.6667
        assert report.unique_roots_std == 1.2472
        assert report.mean_hapax_ratio == 0.9167
        assert report.hapax_ratio_std == 0.1179

    def test_captured_triage(self) -> None:
        report = corpus_roots(LITERARY_CORPUS)
        assert report.richest == 1
        assert report.most_repetitive == 0

    def test_captured_dominant_roots(self) -> None:
        report = corpus_roots(LITERARY_CORPUS)
        assert report.dominant_roots[0] == {"root": "كتب", "occurrences": 2, "documents": 1}
        # 11 distinct roots corpus-wide, capped at ROOT_REPORT_LIMIT (10)
        # in the ranked table — the full vocabulary lives in
        # corpus_unique_roots.
        assert len(report.dominant_roots) == ROOT_REPORT_LIMIT
        assert report.corpus_unique_roots == 11
        # Occurrence-ranked with lexicographic ties: the x1 roots follow
        # the x2 leader in Arabic lexicographic order.
        assert [entry["occurrences"] for entry in report.dominant_roots] == [2] + [1] * 9

    def test_captured_label_distribution(self) -> None:
        report = corpus_roots(LITERARY_CORPUS)
        assert report.label_distribution == {"root_rich": 3}

    def test_captured_document_verdicts(self) -> None:
        report = corpus_roots(LITERARY_CORPUS)
        doc0 = report.documents[0]
        assert doc0.index == 0
        assert (doc0.root_count, doc0.unique_roots) == (6, 4)
        assert doc0.hapax_ratio == 0.75
        assert doc0.top_root == {"root": "كتب", "frequency": 2}
        assert round(doc0.diversity_index, 4) == 0.785
        assert doc0.label == "root_rich"
        assert doc0.headline() == "كتب"
        assert doc0.to_dict()["diversity_index"] == 0.785
        assert report.documents[1].to_dict()["diversity_index"] == 1.0
        assert report.documents[2].headline() == "درس"

    def test_captured_recommendations(self) -> None:
        report = corpus_roots(LITERARY_CORPUS)
        assert report.recommendations == [
            "Document at index 1 is the most root-rich (diversity 1.00) — the corpus' literary "
            "breadth lives there; its top root is the entry point.",
            'Root "كتب" drives 2 occurrence(s) across 1 document(s) — inspect whether the '
            "derivational family is intended or a phrasing habit.",
            "The corpus leans root-rich (mean diversity 0.9283) — treat the derivation texture "
            "as publication-grade; keep the per-document verdicts for audit.",
        ]

    def test_captured_summary(self) -> None:
        report = corpus_roots(LITERARY_CORPUS)
        assert report.summary() == (
            "Roots: 3 text(s) — 3 with root-derivation evidence + 0 without; "
            "11 distinct roots; mean diversity 0.9283; richest at index 1."
        )


class TestZeroDrift:
    def test_document_fields_agree_with_roots(self) -> None:
        for text in LITERARY_CORPUS:
            single = roots(text).to_dict()
            doc = corpus_roots([text]).documents[0].to_dict()
            carried = {k: v for k, v in doc.items() if k != "index"}
            assert carried == single, text

    def test_analyzer_identity(self) -> None:
        # The corpus engine routes through the exact default analyzer.
        report = RootCorpusAnalyzer().analyze(LITERARY_CORPUS)
        assert report == corpus_roots(LITERARY_CORPUS)

    def test_thin_wrapper_identity(self) -> None:
        assert analyze_corpus_roots(LITERARY_CORPUS) == corpus_roots(LITERARY_CORPUS)


class TestEvidenceGate:
    def test_captured_all_unevidenced(self) -> None:
        report = corpus_roots(["", "   ", "123 456", "hello world"])
        assert (report.evidenced, report.unevidenced) == (0, 4)
        assert report.richest is None
        assert report.most_repetitive is None
        assert report.dominant_roots == []
        assert report.label_distribution == {}
        assert report.corpus_unique_roots == 0
        assert report.total_examined == 0
        assert report.summary() == "Roots: 4 text(s) — 0 with root-derivation evidence + 4 without."
        assert report.recommendations == [
            "No root-derivation evidence in any document — the texts may be empty, tokenless or "
            "below the engine's 3-word gate; verify with roots() on individual documents."
        ]

    def test_captured_below_gate_document(self) -> None:
        # A two-content-word document is below the engine's minimum_words
        # gate → its zero-content default is honestly unevidenced.
        report = corpus_roots(["العلم نور", "يكتب الكاتب كتاباً ويقرأ القارئ قراءة"])
        assert (report.evidenced, report.unevidenced) == (1, 1)
        assert report.documents[0].root_count == 2
        assert report.documents[0].label == "sparse"
        assert report.documents[0].top_root is None
        assert report.recommendations[0] == (
            "1 document(s) carry no root-derivation evidence — review them individually with roots()."
        )

    def test_gate_is_engine_native(self) -> None:
        assert ROOT_MIN_WORDS == 3
        from aranorm.analysis.root_density_analyzer import RootDensityAnalyzer

        assert ROOT_MIN_WORDS == RootDensityAnalyzer().minimum_words
        assert REPETITIVE_DIVERSITY_THRESHOLD == RootDensityAnalyzer().root_sparse_threshold


class TestTriage:
    def test_captured_earlier_index_tie(self) -> None:
        # Two documents tied at diversity 1.0 → richest keeps the earlier index.
        report = corpus_roots(
            [
                "على الرغم من كثرة العوائق تقدم الفريق بثبات نحو تحقيق أهدافه المرسومة",
                "العلم نور والعمل ثمرة النجاح.",
            ]
        )
        assert report.documents[0].to_dict()["diversity_index"] == 1.0
        assert report.documents[1].to_dict()["diversity_index"] == 1.0
        assert report.richest == 0

    def test_captured_templated_routing(self) -> None:
        # A one-root document below the sparse gate routes to the
        # boilerplate inspection recommendation.
        report = corpus_roots(["كتب الكاتب الكتاب", "على الرغم من كثرة العوائق تقدم الفريق بثبات نحو أهدافه"])
        assert round(report.documents[0].diversity_index, 4) == 0.2333
        assert report.documents[0].label == "sparse"
        assert report.most_repetitive == 0
        assert report.richest == 1
        assert (
            "Document at index 0 reads templated (diversity 0.23, label sparse) — inspect its "
            "repeated derivational family first." in report.recommendations
        )


class TestValidation:
    def test_bare_string_rejected(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            corpus_roots("العلم نور")
        assert "corpus_roots() expects an iterable of str documents, got a single str" in str(exc.value)

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            corpus_roots(["نص", 42])
        assert "document at index 1 is int, expected str" in str(exc.value)

    def test_analyzer_bare_string_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            RootCorpusAnalyzer().analyze("العلم نور")


class TestEmptyAndSerialization:
    def test_empty_corpus(self) -> None:
        report = corpus_roots([])
        assert report.texts_count == 0
        assert report.documents == []
        assert report.richest is None
        assert report.most_repetitive is None
        assert report.summary() == "Empty corpus."
        assert report.recommendations == []

    def test_generator_input(self) -> None:
        report = corpus_roots(t for t in LITERARY_CORPUS)
        assert report.texts_count == 3
        assert report.evidenced == 3

    def test_to_dict_json_roundtrip(self) -> None:
        report = corpus_roots(LITERARY_CORPUS)
        payload = report.to_dict()
        assert json.loads(report.to_json()) == payload
        assert payload["texts_count"] == 3
        assert payload["dominant_roots"][0] == {"root": "كتب", "occurrences": 2, "documents": 1}
        doc_payload = report.documents[1].to_dict()
        assert doc_payload["index"] == 1
        assert doc_payload["top_root"] is not None

    def test_byte_identical_json_across_hash_seeds(self) -> None:
        code = "from aranorm import corpus_roots; " f"print(corpus_roots({LITERARY_CORPUS!r}).to_json())"
        outs = []
        for seed in ("0", "1", "12345"):
            env = dict(os.environ, PYTHONHASHSEED=seed)
            outs.append(subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env).stdout)
        assert outs[0] == outs[1] == outs[2]

    def test_cli_rootsreport_json(self, capsys) -> None:
        from aranorm.cli import main

        import tempfile

        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as fh:
            fh.write("\n".join(LITERARY_CORPUS) + "\n")
            path = fh.name
        try:
            assert main(["rootsreport", "-f", path, "--json"]) == 0
            payload = json.loads(capsys.readouterr().out)
            assert payload["texts_count"] == 3
            assert payload["corpus_unique_roots"] == 11
            assert payload["texts"] == LITERARY_CORPUS
            assert payload["richest"] == 1
        finally:
            os.unlink(path)


class TestSurfaceWiring:
    def test_exported_names(self) -> None:
        for name in (
            "corpus_roots",
            "RootCorpusAnalyzer",
            "RootCorpusReport",
            "RootDoc",
        ):
            assert hasattr(aranorm, name), name
            assert name in aranorm.__all__, name

    def test_constants_exported(self) -> None:
        assert ROOT_REPORT_LIMIT == 10
        assert ROOT_LABEL_ORDER == ("root_rich", "moderate", "sparse")
        assert ROOT_MIN_WORDS == 3
        assert 0 < REPETITIVE_DIVERSITY_THRESHOLD < 1

    def test_report_type(self) -> None:
        assert isinstance(corpus_roots(LITERARY_CORPUS), RootCorpusReport)
        assert isinstance(corpus_roots(LITERARY_CORPUS).documents[0], RootDoc)
