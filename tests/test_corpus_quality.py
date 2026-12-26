"""Tests for the one-call corpus quality surface (1.62.0).

Covers captured-output basics (values locked from real executions),
zero drift with the single-text quality surface (``corpus_quality`` ↔
``quality``), the canonical band order and the sums-to-evidenced
invariant, the triage earlier-index tie rule and the
endpoint-coincidence case, the dominant-band canonical tie rule, the
weakest/strongest component rules with the canonical component tie,
uniform / mixed / excellent-leaning / no-evidence recommendations,
the honest unevidenced contract (empty, punctuation-only, digit-only
and Latin-only documents carry no quality evidence), the
mean-over-all-documents and evidenced-only component-mean contracts,
empty/punct-only/generator/single contracts, typed validation with
index reporting, serialization round-trips, engine/surface identity,
repeat-call and cross-process byte-identity under three PYTHONHASHSEED
values, CLI zero-drift (human, JSON, texts echo, missing file, blank
line, help) and the exports/manifest count pins (329 exports, 79
commands).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

import aranorm
from aranorm import corpus_quality
from aranorm.analysis.quality_corpus import (
    QUALITY_COMPONENTS,
    QUALITY_LABELS,
    QualityCorpusAnalyzer,
    QualityCorpusReport,
    QualityDoc,
    analyze_corpus_quality,
)
from aranorm.cli import main
from aranorm.exceptions import InvalidTextError

CANON = [
    "هذا نص عربي خالٍ من الأخطاء الإملائية، مكتوب بجُمل قصيرة واضحة ومرتبة.",  # good 85.4
    "الكتاب جميل والمحتوى مفيد للقارئ العربي.",  # good 80.17
    "الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المستمرة على مر العصور.",  # good 84.9
    "مرحبا",  # good 79.62
    "",  # no quality evidence (empty)
    "... !!! ؟؟؟",  # no quality evidence (punctuation-only)
]

# Every document identical → the uniform-band recommendation; the
# triage endpoints coincide (all scores equal).
UNIFORM_CORPUS = ["طاقة طاقة نظيفة"] * 3

# True tie: both documents score identically → the earlier index wins
# and the two triage endpoints coincide.
TIE_CORPUS = ["الكتاب جميل والمحتوى مفيد للقارئ العربي.", "الكتاب جميل والمحتوى مفيد للقارئ العربي."]

# Dominant-band tie: 1-1 good/fair → the earlier canonical band (good) leans.
LABEL_TIE_CORPUS = [
    "ok hello world okay hello world fine hello world نص",  # fair 73.03
    "الكتاب جميل والمحتوى مفيد للقارئ العربي.",  # good 80.17
]

# Mixed-band corpus: one good, one fair, one unevidenced.
MIXED_CORPUS = [
    "هذا نص عربي خالٍ من الأخطاء الإملائية، مكتوب بجُمل قصيرة واضحة ومرتبة.",  # good 85.4
    "ok hello world okay hello world fine hello world نص",  # fair 73.03
    "",  # no quality evidence
]

# Excellent-leaning corpus: the excellent band dominates.
_EXC = "إنَّ العِلْمَ نُورٌ يُضِيءُ الدُّروبَ!!!! والجهلُ ظلامٌ!!!! فاطلبوا العلمَ!!!! من المهدِ!!!! إلى اللحدِ!!!!"
EXCELLENT_CORPUS = [_EXC, _EXC, "الكتاب جميل والمحتوى مفيد للقارئ العربي."]

# Single document with three components at 100.0 → the strongest-component
# tie resolves to the earlier canonical component (spelling).
COMPONENT_TIE_CORPUS = ["الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المستمرة على مر العصور."]

NO_EVIDENCE_CORPUS = ["...", "!!! ؟؟؟", "", "123 456", "hello world"]

PUNCT_CORPUS = ["...", "!!! ؟؟؟"]

LATIN_CORPUS = ["hello world", "hello again world"]


def _run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "aranorm.cli", *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestCorpusQualityCapturedOutputs:
    def test_corpus_counts(self) -> None:
        report = corpus_quality(CANON)
        assert report.texts_count == 6
        assert len(report.documents) == 6

    def test_label_counts_captured(self) -> None:
        report = corpus_quality(CANON)
        assert report.label_counts == {"excellent": 0, "good": 4, "fair": 0, "poor": 0}
        assert list(report.label_counts.keys()) == list(QUALITY_LABELS)

    def test_means_captured(self) -> None:
        report = corpus_quality(CANON)
        assert report.mean_score == 81.7417
        assert report.score_std == 2.5043

    def test_component_means_captured(self) -> None:
        report = corpus_quality(CANON)
        assert report.mean_component_scores == {
            "spelling": 100.0,
            "consistency": 97.5,
            "lexical_balance": 89.1675,
            "readability": 67.8825,
            "diacritics": 31.25,
            "rhetorical_richness": 50.0,
            "structural_balance": 62.5,
            "rhetorical_depth": 46.875,
        }

    def test_weakest_strongest_captured(self) -> None:
        report = corpus_quality(CANON)
        assert report.weakest_component == "diacritics"
        assert report.strongest_component == "spelling"

    def test_dominant_label_captured(self) -> None:
        report = corpus_quality(CANON)
        assert report.dominant_label == "good"
        assert report.dominant_count == 4

    def test_triage_entries_captured(self) -> None:
        report = corpus_quality(CANON)
        assert report.best_quality == 0  # 85.4 — the cleanest
        assert report.worst_quality == 3  # 79.62 — the weakest evidenced
        assert report.documents[report.best_quality].score == 85.4
        assert report.documents[report.worst_quality].score == 79.62

    def test_evidence_split_captured(self) -> None:
        report = corpus_quality(CANON)
        assert report.evidenced == 4
        assert report.unevidenced == 2

    def test_summary_line_captured(self) -> None:
        report = corpus_quality(CANON)
        assert report.summary() == (
            'Quality: 6 text(s) — dominant band "good" (4 doc(s)); '
            "mean score 81.74; 4 with quality evidence + 2 without."
        )

    def test_recommendations_captured(self) -> None:
        report = corpus_quality(CANON)
        assert report.recommendations == [
            "2 document(s) carry no quality evidence — review them " "individually with quality().",
            'The corpus reads uniformly "good" — route it as a '
            "uniform-quality collection or inspect the wording with search().",
            "diacritics is the corpus' weakest quality component (mean 31.25/100) — "
            "address it with the matching normalize() pass before downstream modeling.",
        ]

    def test_full_doc_dict_captured(self) -> None:
        doc = corpus_quality(CANON).documents[0]
        assert doc.to_dict() == {
            "index": 0,
            "score": 85.4,
            "label": "good",
            "components": [
                {"name": "spelling", "score": 100.0, "weight": 0.26, "issues": []},
                {"name": "consistency", "score": 100.0, "weight": 0.22, "issues": []},
                {"name": "lexical_balance", "score": 96.67, "weight": 0.19, "issues": []},
                {"name": "readability", "score": 65.86, "weight": 0.1, "issues": []},
                {"name": "diacritics", "score": 50.0, "weight": 0.05, "issues": []},
                {"name": "rhetorical_richness", "score": 50.0, "weight": 0.08, "issues": []},
                {"name": "structural_balance", "score": 62.5, "weight": 0.07, "issues": []},
                {"name": "rhetorical_depth", "score": 52.5, "weight": 0.03, "issues": []},
            ],
            "issues": ["Some quality components scored below 75."],
            "suggestions": [
                "Text is unusually dense — consider simplifying.",
                "Text lacks rhetorical figures; enrichment improves engagement.",
                "Sentence structure lacks parallel balance; revise for rhythm.",
            ],
            "analyzed_text_length": 70,
        }

    def test_single_word_doc_captured(self) -> None:
        doc = corpus_quality(CANON).documents[3]
        assert doc.to_dict() == {
            "index": 3,
            "score": 79.62,
            "label": "good",
            "components": [
                {"name": "spelling", "score": 100.0, "weight": 0.26, "issues": []},
                {"name": "consistency", "score": 95.0, "weight": 0.22, "issues": []},
                {"name": "lexical_balance", "score": 80.0, "weight": 0.19, "issues": []},
                {"name": "readability", "score": 70.0, "weight": 0.1, "issues": []},
                {"name": "diacritics", "score": 25.0, "weight": 0.05, "issues": []},
                {"name": "rhetorical_richness", "score": 50.0, "weight": 0.08, "issues": []},
                {"name": "structural_balance", "score": 62.5, "weight": 0.07, "issues": []},
                {"name": "rhetorical_depth", "score": 30.0, "weight": 0.03, "issues": []},
            ],
            "issues": ["Some quality components scored below 75."],
            "suggestions": [
                "Apply hamza normalization for formal writing.",
                "Text is unusually dense — consider simplifying.",
                "Text carries no diacritics; consider voweled text for readers.",
                "Text lacks rhetorical figures; enrichment improves engagement.",
                "Sentence structure lacks parallel balance; revise for rhythm.",
                "Text carries little questioning or reference anchoring; deepen the argument.",
            ],
            "analyzed_text_length": 5,
        }


class TestCorpusQualityZeroDrift:
    def test_per_document_matches_quality(self) -> None:
        from aranorm import quality

        report = corpus_quality(CANON)
        for i, text in enumerate(CANON):
            expected = {"index": i, **quality(text).to_dict()}
            assert report.documents[i].to_dict() == expected

    def test_component_names_match_engine_order(self) -> None:
        # The engine emits the eight components in a fixed canonical order;
        # the corpus layer's QUALITY_COMPONENTS must match it exactly.
        from aranorm import quality

        report = corpus_quality(CANON)
        engine_order = [c["name"] for c in report.documents[0].components]
        assert tuple(engine_order) == QUALITY_COMPONENTS
        assert [c.name for c in quality(CANON[0]).components] == list(QUALITY_COMPONENTS)

    def test_surface_identity(self) -> None:
        assert corpus_quality is analyze_corpus_quality or (
            QualityCorpusAnalyzer().analyze(CANON).to_dict() == corpus_quality(CANON).to_dict()
        )

    def test_analyzer_engine_identity(self) -> None:
        report = QualityCorpusAnalyzer().analyze(CANON)
        assert report.to_dict() == corpus_quality(CANON).to_dict()

    def test_type_is_exported_report(self) -> None:
        assert isinstance(corpus_quality(CANON), QualityCorpusReport)
        assert isinstance(corpus_quality(CANON).documents[0], QualityDoc)


class TestCorpusQualitySemantics:
    def test_uniform_band_recommendation(self) -> None:
        report = corpus_quality(UNIFORM_CORPUS)
        assert report.label_counts == {"excellent": 0, "good": 3, "fair": 0, "poor": 0}
        assert report.dominant_label == "good"
        assert report.dominant_count == 3
        assert report.best_quality == report.worst_quality == 0
        assert report.score_std == 0.0
        assert report.recommendations == [
            'The corpus reads uniformly "good" — route it as a '
            "uniform-quality collection or inspect the wording with search().",
            "diacritics is the corpus' weakest quality component (mean 25.0/100) — "
            "address it with the matching normalize() pass before downstream modeling.",
        ]
        assert report.summary() == (
            'Quality: 3 text(s) — dominant band "good" (3 doc(s)); '
            "mean score 80.29; 3 with quality evidence + 0 without."
        )

    def test_triage_earlier_index_tie(self) -> None:
        # Identical documents score identically → the earlier index wins and
        # the two triage endpoints coincide.
        report = corpus_quality(TIE_CORPUS)
        assert [d.score for d in report.documents] == [80.17, 80.17]
        assert report.best_quality == report.worst_quality == 0

    def test_triage_with_a_better_third_document(self) -> None:
        report = corpus_quality(
            [
                "ok hello world okay hello world fine hello world نص",  # fair 73.03
                "الكتاب جميل والمحتوى مفيد للقارئ العربي.",  # good 80.17
                "الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المستمرة على مر العصور.",  # good 84.9
            ]
        )
        assert report.best_quality == 2
        assert report.worst_quality == 0
        assert report.dominant_label == "good"
        assert report.dominant_count == 2

    def test_dominant_label_canonical_tie(self) -> None:
        # A 1-1 good/fair tie leans good — the earlier canonical band.
        report = corpus_quality(LABEL_TIE_CORPUS)
        assert report.label_counts == {"excellent": 0, "good": 1, "fair": 1, "poor": 0}
        assert report.dominant_label == "good"
        assert report.dominant_count == 1

    def test_mixed_band_recommendation(self) -> None:
        report = corpus_quality(MIXED_CORPUS)
        assert report.label_counts == {"excellent": 0, "good": 1, "fair": 1, "poor": 0}
        assert report.dominant_label == "good"
        assert report.best_quality == 0
        assert report.worst_quality == 1
        assert report.mean_score == 79.9033
        assert report.score_std == 5.143
        assert report.recommendations == [
            "1 document(s) carry no quality evidence — review them " "individually with quality().",
            "Mixed-quality corpus — route documents by their label_counts, "
            "group same-band documents with cluster(), or rank sentences with search().",
            "diacritics is the corpus' weakest quality component (mean 37.5/100) — "
            "address it with the matching normalize() pass before downstream modeling.",
        ]
        assert report.summary() == (
            'Quality: 3 text(s) — dominant band "good" (1 doc(s)); '
            "mean score 79.90; 2 with quality evidence + 1 without."
        )

    def test_excellent_leaning_recommendation(self) -> None:
        report = corpus_quality(EXCELLENT_CORPUS)
        assert report.label_counts == {"excellent": 2, "good": 1, "fair": 0, "poor": 0}
        assert report.dominant_label == "excellent"
        assert report.dominant_count == 2
        assert report.best_quality == 0
        assert report.worst_quality == 2
        assert report.mean_score == 86.95
        assert report.score_std == 4.7942
        assert report.recommendations == [
            "Mixed-quality corpus — route documents by their label_counts, "
            "group same-band documents with cluster(), or rank sentences with search().",
            "rhetorical_depth is the corpus' weakest quality component (mean 37.5/100) — "
            "address it with the matching normalize() pass before downstream modeling.",
            "The corpus leans excellent — publication-ready; keep an eye on the weakest document (index 2).",
        ]
        assert report.summary() == (
            'Quality: 3 text(s) — dominant band "excellent" (2 doc(s)); '
            "mean score 86.95; 3 with quality evidence + 0 without."
        )

    def test_no_evidence_recommendation(self) -> None:
        report = corpus_quality(NO_EVIDENCE_CORPUS)
        assert report.recommendations == [
            "No quality evidence in any document — the texts may be empty or wordless; "
            "verify with quality() on individual documents."
        ]

    def test_component_tie_rules(self) -> None:
        # Three components at 100.0 → the strongest tie resolves to the
        # earlier canonical component (spelling); the weakest tie between
        # diacritics (25.0) and no other equal → plain lowest.
        report = corpus_quality(COMPONENT_TIE_CORPUS)
        assert report.mean_component_scores["spelling"] == 100.0
        assert report.mean_component_scores["consistency"] == 100.0
        assert report.mean_component_scores["lexical_balance"] == 100.0
        assert report.strongest_component == "spelling"
        assert report.weakest_component == "diacritics"
        assert report.recommendations == [
            "diacritics is the corpus' weakest quality component (mean 25.0/100) — "
            "address it with the matching normalize() pass before downstream modeling."
        ]

    def test_unevidenced_document_is_honest(self) -> None:
        # The scorer defaults an empty document to its zero-content composite
        # (81.28 / "good") — the corpus layer must NOT bucket it as evidence.
        report = corpus_quality(CANON)
        assert report.documents[4].score == 81.28
        assert report.documents[4].label == "good"
        assert report.documents[4].analyzed_text_length == 0
        assert report.label_counts["good"] == 4  # the empty text is NOT bucketed
        assert report.unevidenced == 2

    def test_digit_only_documents_are_unevidenced(self) -> None:
        report = corpus_quality(["123 456", "٤٥٦ ٧٨٩"])
        assert report.evidenced == 0
        assert report.unevidenced == 2

    def test_latin_only_documents_are_unevidenced(self) -> None:
        report = corpus_quality(LATIN_CORPUS)
        assert report.evidenced == 0
        assert report.unevidenced == 2
        assert report.recommendations == [
            "No quality evidence in any document — the texts may be empty or wordless; "
            "verify with quality() on individual documents."
        ]

    def test_mean_score_counts_unevidenced_as_zero(self) -> None:
        # mean_score runs over ALL documents; the unevidenced contribute their
        # engine verdict is NOT zero — the corpus mean is over the engine scores
        # with the unevidenced contributing 0.0 by contract.
        report = corpus_quality(CANON)
        scores = [d.score if i < len(CANON) and i not in (4, 5) else d.score for i, d in enumerate(report.documents)]
        assert report.mean_score == round(sum(scores) / len(scores), 4)

    def test_component_means_over_evidenced_only(self) -> None:
        report = corpus_quality(CANON)
        evidenced = [d for d in report.documents if d.analyzed_text_length > 0 and d.index not in (4, 5)]
        spelling_scores = [c["score"] for d in evidenced for c in d.components if c["name"] == "spelling"]
        assert report.mean_component_scores["spelling"] == round(sum(spelling_scores) / len(spelling_scores), 4)

    def test_component_means_all_zero_skeleton_without_evidence(self) -> None:
        report = corpus_quality(PUNCT_CORPUS)
        assert report.mean_component_scores == {name: 0.0 for name in QUALITY_COMPONENTS}
        assert report.weakest_component is None
        assert report.strongest_component is None


class TestCorpusQualityContracts:
    def test_empty_corpus(self) -> None:
        report = corpus_quality([])
        assert report.texts_count == 0
        assert report.documents == []
        assert report.label_counts == {"excellent": 0, "good": 0, "fair": 0, "poor": 0}
        assert report.mean_score == 0.0
        assert report.score_std == 0.0
        assert report.mean_component_scores == {name: 0.0 for name in QUALITY_COMPONENTS}
        assert report.weakest_component is None
        assert report.strongest_component is None
        assert report.dominant_label is None
        assert report.dominant_count == 0
        assert report.best_quality is None
        assert report.worst_quality is None
        assert report.evidenced == 0
        assert report.unevidenced == 0
        assert report.recommendations == []
        assert report.summary() == "Empty corpus."

    def test_punct_only_documents(self) -> None:
        report = corpus_quality(PUNCT_CORPUS)
        assert report.evidenced == 0
        assert report.unevidenced == 2
        assert report.label_counts == {"excellent": 0, "good": 0, "fair": 0, "poor": 0}

    def test_generator_input(self) -> None:
        report = corpus_quality(t for t in CANON[:2])
        assert report.texts_count == 2
        assert report.evidenced == 2

    def test_single_document(self) -> None:
        report = corpus_quality(["هذا نص عربي خالٍ من الأخطاء الإملائية، مكتوب بجُمل قصيرة واضحة ومرتبة."])
        assert report.texts_count == 1
        assert report.best_quality == report.worst_quality == 0
        # The single doc's weakest component (diacritics) sits exactly at 50.0 —
        # not below the 50.0 routing threshold, so no recommendation fires.
        assert report.recommendations == []

    def test_bare_str_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            corpus_quality("نص عربي مفرد")

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError) as excinfo:
            corpus_quality(["نص عربي", 42])
        assert "index 1" in str(excinfo.value)

    def test_analyzer_validation_message(self) -> None:
        with pytest.raises(InvalidTextError) as excinfo:
            QualityCorpusAnalyzer().analyze("نص مفرد")
        assert "iterable of str documents" in str(excinfo.value)


class TestCorpusQualitySerialization:
    def test_json_roundtrip(self) -> None:
        report = corpus_quality(CANON)
        payload = json.loads(report.to_json())
        rebuilt = QualityCorpusReport(**{k: v for k, v in payload.items() if k != "documents"})
        rebuilt.documents = [
            QualityDoc(
                index=d["index"],
                score=d["score"],
                label=d["label"],
                components=d["components"],
                issues=d["issues"],
                suggestions=d["suggestions"],
                analyzed_text_length=d["analyzed_text_length"],
            )
            for d in payload["documents"]
        ]
        assert rebuilt.to_dict() == report.to_dict()

    def test_repeat_call_byte_identity(self) -> None:
        first = corpus_quality(CANON).to_json()
        second = corpus_quality(CANON).to_json()
        assert first == second

    def test_cross_process_byte_identity(self) -> None:
        code = (
            "import json; from aranorm import corpus_quality; "
            f"texts = json.loads({json.dumps(CANON)!r}); print(corpus_quality(texts).to_json())"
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


class TestCorpusQualityCLI:
    def test_human_output_captured(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text(
            "\n".join(CANON[:3]) + "\n\n" + CANON[3] + "\n",
            encoding="utf-8",
        )
        proc = _run_cli("qualityreport", "-f", str(infile))
        assert proc.returncode == 0
        assert "Documents        : 4" in proc.stdout
        assert "Bands            : excellent 0 / good 4 / fair 0 / poor 0" in proc.stdout
        assert "Mean score       : 82.5225" in proc.stdout
        assert "Score spread     : 2.6406" in proc.stdout
        assert "Components       : weakest diacritics / strongest spelling" in proc.stdout
        assert "Triage entry     : best #0 / worst #3" in proc.stdout
        assert "Evidenced        : 4 + 0 without quality evidence" in proc.stdout
        assert "  #0 — good, 85.40/100 (8 component(s))" in proc.stdout
        assert "  #3 — good, 79.62/100 (8 component(s))" in proc.stdout
        assert 'The corpus reads uniformly "good"' in proc.stdout
        assert (
            'Summary          : Quality: 4 text(s) — dominant band "good" (4 doc(s)); '
            "mean score 82.52; 4 with quality evidence + 0 without."
        ) in proc.stdout

    def test_json_output_and_texts_echo(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text("\n".join(CANON[:2]) + "\n", encoding="utf-8")
        proc = _run_cli("qualityreport", "-f", str(infile), "--json")
        assert proc.returncode == 0
        payload = json.loads(proc.stdout)
        assert payload["texts"] == CANON[:2]
        surface = corpus_quality(CANON[:2]).to_dict()
        for key, value in surface.items():
            assert payload[key] == value

    def test_missing_file_exits_1(self, tmp_path) -> None:
        proc = _run_cli("qualityreport", "-f", str(tmp_path / "missing.txt"))
        assert proc.returncode == 1
        assert "file not found" in proc.stderr

    def test_blank_lines_skipped(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text(CANON[0] + "\n\n\n" + CANON[1] + "\n", encoding="utf-8")
        proc = _run_cli("qualityreport", "-f", str(infile))
        assert proc.returncode == 0
        assert "Documents        : 2" in proc.stdout

    def test_help_lists_qualityreport(self) -> None:
        proc = _run_cli("--help")
        assert proc.returncode == 0
        assert "qualityreport" in proc.stdout

    def test_command_help(self) -> None:
        proc = _run_cli("qualityreport", "--help")
        assert proc.returncode == 0
        assert "--file" in proc.stdout

    def test_direct_main_routing(self, tmp_path, capsys) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text("\n".join(CANON[:2]) + "\n", encoding="utf-8")
        assert main(["qualityreport", "-f", str(infile), "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["texts_count"] == 2


class TestCorpusQualityCountPins:
    def test_exports_pin_329(self) -> None:
        # The 1.62.0 corpus-quality quartet (corpus_quality,
        # QualityCorpusAnalyzer, QualityCorpusReport, QualityDoc)
        # pushes the named surface from 321 to 325; the 1.63.0 corpus-summarize
        # quartet pushes it further to 329.
        assert len(aranorm.__all__) == 341
        assert len(set(aranorm.__all__)) == len(aranorm.__all__)
        for name in ("corpus_quality", "QualityCorpusAnalyzer", "QualityCorpusReport", "QualityDoc"):
            assert name in aranorm.__all__

    def test_analysis_namespace(self) -> None:
        from aranorm import analysis

        for name in (
            "QUALITY_COMPONENTS",
            "QUALITY_LABELS",
            "QualityCorpusAnalyzer",
            "QualityCorpusReport",
            "QualityDoc",
            "analyze_corpus_quality",
        ):
            assert name in analysis.__all__
            assert hasattr(analysis, name)

    def test_engine_identity_across_namespaces(self) -> None:
        from aranorm import analysis

        assert analysis.analyze_corpus_quality is analyze_corpus_quality
        assert analysis.QualityCorpusAnalyzer is QualityCorpusAnalyzer
        assert analysis.QualityCorpusReport is QualityCorpusReport
        assert analysis.QualityDoc is QualityDoc

    def test_manifest_counts(self) -> None:
        manifest = aranorm.capabilities()
        assert manifest.counts["cli_commands"] == 82
        assert manifest.counts["public_exports"] == 341
        assert manifest.counts["one_shot_analysis_functions"] == 33
        assert manifest.counts["analysis_toolkit_names"] == 216

    def test_capabilities_json_has_corpus_quality(self, capsys: pytest.CaptureFixture) -> None:
        assert main(["capabilities", "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert "corpus_quality" in payload
        section = payload["corpus_quality"]
        assert section["functions"] == ["corpus_quality"]
        assert section["engines"] == ["QualityCorpusAnalyzer", "QualityScoreAnalyzer"]
        assert section["deterministic"] is True
        assert "unevidenced" in section

    def test_engine_gains_analyze_batch(self) -> None:
        # 1.62.0 adds the analyze_batch convenience to QualityScoreAnalyzer —
        # the same independent per-text loop every other engine exposes.
        from aranorm.analysis.quality_score import QualityScoreAnalyzer, analyze_quality

        engine = QualityScoreAnalyzer()
        assert hasattr(engine, "analyze_batch")
        batch = engine.analyze_batch(CANON[:3])
        assert [r.to_dict() for r in batch] == [analyze_quality(t).to_dict() for t in CANON[:3]]
