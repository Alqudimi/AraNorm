"""Tests for the one-call corpus keyword surface (1.60.0).

Covers captured-output basics (values locked from real executions),
zero drift with the single-text keyword surface (``corpus_keywords`` ↔
``analyze_keywords``), the corpus-wide ranked vocabulary table over the
engine's canonical keys (clitic-glued surface forms share one term),
the shared-term table (terms carried by 2+ documents), the
total-frequency → document-frequency → earliest-appearance ranking,
the vocabulary and content-token totals, the mean coverage, the
``most_dense`` / ``least_dense`` triage entry points with the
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
from aranorm import corpus_keywords
from aranorm.analysis.keyword_corpus import (
    KeywordCorpusAnalyzer,
    KeywordCorpusReport,
    KeywordDoc,
    analyze_corpus_keywords,
)
from aranorm.cli import main
from aranorm.exceptions import InvalidTextError

CANON = [
    "الطاقة الشمسية مصدر مهم للطاقة النظيفة",
    "طاقة الرياح طاقة نظيفة ومتجددة",
    "الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات",
    "مرحبا",  # one keyword, coverage 1.0
    "",  # no keyword evidence
    "... !!! ؟؟؟",  # no keyword evidence
]

# Every document identical → the thematic-glue recommendation; the
# shared table covers the whole vocabulary (4/4 = 1.0 >= 0.5) and the
# two triage endpoints coincide (all coverages equal) so no density
# triangulation fires.
GLUE_CORPUS = ["الطاقة الشمسية مصدر مهم"] * 3

# All-distinct single-occurrence terms → the ranking collapses to pure
# appearance order (total freq and doc freq all tie at 1).
TIE_CORPUS = ["ثمرة التفاح حلوة", "الموز لذيذ وسريع"]

# Ranking cascade: total freq desc → doc freq desc → earliest appearance.
# طاقة (4,1) > نظيفة (2,2) > الماء (2,1) > the singles in appearance order.
RANK_CORPUS = ["طاقة طاقة طاقة طاقة شمس", "الماء الماء", "نظيفة هواء", "نظيفة أرض"]

NO_EVIDENCE_CORPUS = ["...", "!!! ؟؟؟", ""]

PUNCT_CORPUS = ["...", "!!! ؟؟؟"]

SW_CORPUS = ["في من على", "الطاقة نظيفة اليوم غدا"]


def _run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "aranorm.cli", *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestCorpusKeywordsCapturedOutputs:
    def test_corpus_counts(self) -> None:
        report = corpus_keywords(CANON)
        assert report.texts_count == 6
        assert len(report.documents) == 6

    def test_vocabulary_table_captured(self) -> None:
        report = corpus_keywords(CANON)
        # clitic-glued والطاقة/للطاقة/الطاقة + طاقة are ONE term, total 4 in 2 docs
        assert report.corpus_top_terms[0] == ("طاقة", 4, 2)
        assert report.corpus_top_terms[1] == ("النظيفة", 2, 2)
        assert ("الشمسية", 1, 1) in report.corpus_top_terms
        assert ("مرحبا", 1, 1) in report.corpus_top_terms

    def test_shared_terms_captured(self) -> None:
        report = corpus_keywords(CANON)
        assert report.shared_terms == [("طاقة", 4, 2), ("النظيفة", 2, 2)]

    def test_vocabulary_totals_captured(self) -> None:
        report = corpus_keywords(CANON)
        assert report.vocabulary_size == len(report.corpus_top_terms) == 14
        assert report.total_content_tokens == sum(t for _, t, _ in report.corpus_top_terms) == 18

    def test_mean_coverage_captured(self) -> None:
        report = corpus_keywords(CANON)
        assert report.mean_coverage == 0.5639

    def test_triage_entries_captured(self) -> None:
        report = corpus_keywords(CANON)
        assert report.most_dense == 3  # مرحبا — coverage 1.0
        assert report.least_dense == 2  # 0.75 — the lowest evidenced coverage
        assert report.documents[report.most_dense].coverage_ratio == 1.0
        assert report.documents[report.least_dense].coverage_ratio == 0.75

    def test_evidence_split_captured(self) -> None:
        report = corpus_keywords(CANON)
        assert report.evidenced == 4
        assert report.unevidenced == 2

    def test_summary_line_captured(self) -> None:
        report = corpus_keywords(CANON)
        assert report.summary() == (
            "Keywords: 6 text(s) — 14 distinct term(s) (18 content token(s)), "
            "2 shared across 2+ document(s); 4 with keyword evidence + 2 without."
        )

    def test_recommendations_captured(self) -> None:
        report = corpus_keywords(CANON)
        assert report.recommendations == [
            "2 document(s) yield no keywords (empty, punctuation-only or stop-words-only) — "
            "review them individually with analyze_keywords().",
            "Thematically scattered corpus (14 distinct term(s), only 2 shared across 2+ documents) "
            "— group thematically-similar documents with cluster() before tagging.",
            'The term "طاقة" dominates the corpus (total frequency 4 across 2 document(s)) — '
            'inspect its contexts with search(texts, "طاقة").',
            "Triangulate keyword density at document #3 (most dense, coverage 1.00) and "
            "#2 (least dense, coverage 0.75).",
        ]

    def test_full_doc_dict_captured(self) -> None:
        doc = corpus_keywords(CANON).documents[0]
        assert doc.to_dict() == {
            "index": 0,
            "keywords": [
                ["الطاقة", 0.833333],
                ["الشمسية", 0.666667],
                ["النظيفة", 0.666667],
                ["مصدر", 0.566667],
                ["مهم", 0.466667],
            ],
            "top_keywords": ["الطاقة", "الشمسية", "النظيفة", "مصدر", "مهم"],
            "keyword_count": 5,
            "content_word_count": 5,
            "stop_word_count": 0,
            "coverage_ratio": 0.8333,
        }

    def test_stop_word_count_captured(self) -> None:
        report = corpus_keywords(CANON)
        assert report.documents[2].stop_word_count == 2  # في + ظل
        assert report.documents[0].stop_word_count == 0

    def test_glue_corpus_captured(self) -> None:
        report = corpus_keywords(GLUE_CORPUS)
        assert report.vocabulary_size == 4
        assert report.shared_terms == [("الطاقة", 3, 3), ("الشمسية", 3, 3), ("مصدر", 3, 3), ("مهم", 3, 3)]
        assert report.most_dense == report.least_dense == 0
        assert report.recommendations[0] == (
            "The corpus shares 4 term(s) across 2+ documents — a thematic glue; tag the "
            "collection by shared_terms or rank its vocabulary with corpus_top_terms."
        )
        assert report.recommendations[1] == (
            'The term "الطاقة" dominates the corpus (total frequency 3 across 3 document(s)) — '
            'inspect its contexts with search(texts, "الطاقة").'
        )
        # All coverages equal → the two endpoints coincide → no triangulation.
        assert len(report.recommendations) == 2


class TestCorpusKeywordsZeroDrift:
    def test_per_document_matches_analyze_keywords(self) -> None:
        report = corpus_keywords(CANON)
        for i, text in enumerate(CANON):
            single = aranorm.analyze_keywords(text).to_dict()
            single.pop("original_text")
            mine = report.documents[i].to_dict()
            mine.pop("index")
            assert single == mine, f"drift at document {i}"

    def test_surface_identity(self) -> None:
        a = corpus_keywords(CANON)
        b = analyze_corpus_keywords(CANON)
        assert a.to_dict() == b.to_dict()

    def test_analyzer_engine_identity(self) -> None:
        assert KeywordCorpusAnalyzer().analyze(CANON).to_dict() == corpus_keywords(CANON).to_dict()

    def test_type_is_exported_report(self) -> None:
        report = corpus_keywords(["نص عربي واضح", "نص آخر مختلف تماما"])
        assert isinstance(report, KeywordCorpusReport)
        assert isinstance(report.documents[0], KeywordDoc)


class TestCorpusKeywordsSemantics:
    def test_ranking_cascade(self) -> None:
        # total freq desc → doc freq desc → earliest appearance
        report = corpus_keywords(RANK_CORPUS)
        assert report.corpus_top_terms == [
            ("طاقة", 4, 1),
            ("نظيفة", 2, 2),
            ("الماء", 2, 1),
            ("شمس", 1, 1),
            ("هواء", 1, 1),
            ("أرض", 1, 1),
        ]

    def test_appearance_order_tie(self) -> None:
        report = corpus_keywords(TIE_CORPUS)
        assert report.corpus_top_terms == [
            ("ثمرة", 1, 1),
            ("التفاح", 1, 1),
            ("حلوة", 1, 1),
            ("الموز", 1, 1),
            ("لذيذ", 1, 1),
            ("وسريع", 1, 1),
        ]

    def test_shared_terms_require_two_documents(self) -> None:
        report = corpus_keywords(RANK_CORPUS)
        # طاقة has total freq 4 but lives in ONE document → not shared
        assert ("طاقة", 4, 1) not in report.shared_terms
        assert ("نظيفة", 2, 2) in report.shared_terms
        assert all(df >= 2 for _, _, df in report.shared_terms)

    def test_clitic_grouping_is_corpus_wide(self) -> None:
        report = corpus_keywords(["الطاقة مهمة", "للطاقة مصدر", "طاقة نظيفة"])
        # three surfaces of one canonical key — corpus total 3 in 3 docs;
        # the representative surface is the earliest corpus position (الطاقة)
        assert report.corpus_top_terms[0] == ("الطاقة", 3, 3)
        assert report.vocabulary_size == len(report.corpus_top_terms)

    def test_triage_earlier_index_tie(self) -> None:
        report = corpus_keywords(["عربي واضح", "عربي واضح", "عربي واضح كلمات إضافية هنا"])
        # the two identical documents share the highest coverage; the earlier wins
        assert report.most_dense == 0
        assert report.least_dense == 2

    def test_triage_none_when_no_evidence(self) -> None:
        report = corpus_keywords(NO_EVIDENCE_CORPUS)
        assert report.most_dense is None
        assert report.least_dense is None

    def test_no_evidence_recommendation(self) -> None:
        report = corpus_keywords(NO_EVIDENCE_CORPUS)
        assert report.recommendations == [
            "No keyword evidence in any document — the texts may be empty, punctuation-only, "
            "stop-words-only or non-Arabic; verify with analyze_keywords() on individual documents."
        ]
        assert report.evidenced == 0
        assert report.unevidenced == 3

    def test_unevidenced_document_is_honest(self) -> None:
        report = corpus_keywords(SW_CORPUS)
        assert report.documents[0].keyword_count == 0
        assert report.documents[0].coverage_ratio == 0.0
        assert report.evidenced == 1
        assert report.unevidenced == 1
        assert report.recommendations[0].startswith(
            "1 document(s) yield no keywords (empty, punctuation-only or stop-words-only)"
        )

    def test_mean_coverage_counts_unevidenced_as_zero(self) -> None:
        report = corpus_keywords(SW_CORPUS)
        # (0.0 + 0.5) / 2 — the stop-words-only document contributes 0.0
        assert report.mean_coverage == 0.25

    def test_scattered_recommendation(self) -> None:
        report = corpus_keywords(TIE_CORPUS)
        assert any(
            rec.startswith("Thematically scattered corpus (6 distinct term(s), only 0 shared")
            for rec in report.recommendations
        )


class TestCorpusKeywordsContracts:
    def test_empty_corpus(self) -> None:
        report = corpus_keywords([])
        assert report.texts_count == 0
        assert report.documents == []
        assert report.corpus_top_terms == []
        assert report.shared_terms == []
        assert report.vocabulary_size == 0
        assert report.total_content_tokens == 0
        assert report.mean_coverage == 0.0
        assert report.most_dense is None
        assert report.least_dense is None
        assert report.evidenced == 0
        assert report.unevidenced == 0
        assert report.recommendations == []
        assert report.summary() == "Empty corpus."

    def test_punct_only_documents(self) -> None:
        report = corpus_keywords(PUNCT_CORPUS)
        assert report.evidenced == 0
        assert report.unevidenced == 2
        assert report.corpus_top_terms == []
        assert report.vocabulary_size == 0

    def test_generator_input(self) -> None:
        report = corpus_keywords(t for t in CANON[:2])
        assert report.texts_count == 2
        assert report.evidenced == 2

    def test_single_document(self) -> None:
        report = corpus_keywords(["الطاقة الشمسية مصدر مهم للطاقة النظيفة"])
        assert report.texts_count == 1
        assert report.corpus_top_terms[0] == ("الطاقة", 2, 1)
        assert report.shared_terms == []
        assert report.most_dense == report.least_dense == 0

    def test_bare_str_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            corpus_keywords("الطاقة الشمسية")

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError) as excinfo:
            corpus_keywords(["نص عربي", 42])
        assert "index 1" in str(excinfo.value)

    def test_analyzer_validation_message(self) -> None:
        with pytest.raises(InvalidTextError) as excinfo:
            KeywordCorpusAnalyzer().analyze("نص مفرد")
        assert "iterable of str documents" in str(excinfo.value)


class TestCorpusKeywordsSerialization:
    def test_json_roundtrip(self) -> None:
        report = corpus_keywords(CANON)
        payload = json.loads(report.to_json())
        rebuilt = KeywordCorpusReport(**{k: v for k, v in payload.items() if k != "documents"})
        rebuilt.documents = [
            KeywordDoc(
                index=d["index"],
                keywords=[(w, s) for w, s in d["keywords"]],
                top_keywords=d["top_keywords"],
                keyword_count=d["keyword_count"],
                content_word_count=d["content_word_count"],
                stop_word_count=d["stop_word_count"],
                coverage_ratio=d["coverage_ratio"],
            )
            for d in payload["documents"]
        ]
        rebuilt.corpus_top_terms = [tuple(t) for t in payload["corpus_top_terms"]]
        rebuilt.shared_terms = [tuple(t) for t in payload["shared_terms"]]
        assert rebuilt.to_dict() == report.to_dict()

    def test_repeat_call_byte_identity(self) -> None:
        first = corpus_keywords(CANON).to_json()
        second = corpus_keywords(CANON).to_json()
        assert first == second

    def test_cross_process_byte_identity(self) -> None:
        code = (
            "import json; from aranorm import corpus_keywords; "
            f"texts = json.loads({json.dumps(CANON)!r}); print(corpus_keywords(texts).to_json())"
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


class TestCorpusKeywordsCLI:
    def test_human_output_captured(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text(
            "\n".join(CANON[:3]) + "\n\n" + CANON[3] + "\n",
            encoding="utf-8",
        )
        proc = _run_cli("keywordreport", "-f", str(infile))
        assert proc.returncode == 0
        assert "Documents        : 4" in proc.stdout
        assert "Vocabulary       : 14 distinct term(s), 18 content token(s)" in proc.stdout
        assert "Shared terms     : 2 across 2+ document(s)" in proc.stdout
        assert "Mean coverage    : 0.8458" in proc.stdout
        assert "Triage entry     : most dense #3 / least dense #2" in proc.stdout
        assert "Evidenced        : 4 + 0 without keyword evidence" in proc.stdout
        assert "  طاقة — total freq 4 in 2 doc(s)" in proc.stdout
        assert "  #0 — 5 keyword(s), coverage 0.83 (الطاقة, الشمسية, النظيفة)" in proc.stdout
        assert "  #3 — 1 keyword(s), coverage 1.00 (مرحبا)" in proc.stdout
        assert 'The term "طاقة" dominates the corpus' in proc.stdout
        assert (
            "Summary          : Keywords: 4 text(s) — 14 distinct term(s) (18 content token(s)), "
            "2 shared across 2+ document(s); 4 with keyword evidence + 0 without."
        ) in proc.stdout

    def test_json_output_and_texts_echo(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text("\n".join(CANON[:2]) + "\n", encoding="utf-8")
        proc = _run_cli("keywordreport", "-f", str(infile), "--json")
        assert proc.returncode == 0
        payload = json.loads(proc.stdout)
        assert payload["texts"] == CANON[:2]
        surface = corpus_keywords(CANON[:2]).to_dict()
        for key, value in surface.items():
            assert payload[key] == value

    def test_missing_file_exits_1(self, tmp_path) -> None:
        proc = _run_cli("keywordreport", "-f", str(tmp_path / "missing.txt"))
        assert proc.returncode == 1
        assert "file not found" in proc.stderr

    def test_blank_lines_skipped(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text(CANON[0] + "\n\n\n" + CANON[1] + "\n", encoding="utf-8")
        proc = _run_cli("keywordreport", "-f", str(infile))
        assert proc.returncode == 0
        assert "Documents        : 2" in proc.stdout

    def test_help_lists_keywordreport(self) -> None:
        proc = _run_cli("--help")
        assert proc.returncode == 0
        assert "keywordreport" in proc.stdout

    def test_command_help(self) -> None:
        proc = _run_cli("keywordreport", "--help")
        assert proc.returncode == 0
        assert "--file" in proc.stdout

    def test_direct_main_routing(self, tmp_path, capsys) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text("\n".join(CANON[:2]) + "\n", encoding="utf-8")
        assert main(["keywordreport", "-f", str(infile), "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["texts_count"] == 2


class TestCorpusKeywordsCountPins:
    def test_exports_pin_321(self) -> None:
        # The 1.60.0 corpus-keywords quartet (corpus_keywords,
        # KeywordCorpusAnalyzer, KeywordCorpusReport, KeywordDoc) pushes
        # the named surface from 313 to 321.
        assert len(aranorm.__all__) == 329
        assert len(set(aranorm.__all__)) == len(aranorm.__all__)
        for name in ("corpus_keywords", "KeywordCorpusAnalyzer", "KeywordCorpusReport", "KeywordDoc"):
            assert name in aranorm.__all__

    def test_analysis_namespace(self) -> None:
        from aranorm import analysis

        for name in (
            "KeywordCorpusAnalyzer",
            "KeywordCorpusReport",
            "KeywordDoc",
            "analyze_corpus_keywords",
        ):
            assert name in analysis.__all__
            assert hasattr(analysis, name)

    def test_engine_identity_across_namespaces(self) -> None:
        from aranorm import analysis

        assert analysis.analyze_corpus_keywords is analyze_corpus_keywords
        assert analysis.KeywordCorpusAnalyzer is KeywordCorpusAnalyzer
        assert analysis.KeywordCorpusReport is KeywordCorpusReport
        assert analysis.KeywordDoc is KeywordDoc

    def test_manifest_counts(self) -> None:
        manifest = aranorm.capabilities()
        assert manifest.counts["cli_commands"] == 79
        assert manifest.counts["public_exports"] == 329
        assert manifest.counts["one_shot_analysis_functions"] == 33

    def test_capabilities_json_has_corpus_keywords(self, capsys: pytest.CaptureFixture) -> None:
        assert main(["capabilities", "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert "corpus_keywords" in payload
        section = payload["corpus_keywords"]
        assert section["functions"] == ["corpus_keywords"]
        assert section["engines"] == ["KeywordCorpusAnalyzer", "KeywordExtractor"]
        assert section["deterministic"] is True
        assert "unevidenced" in section
