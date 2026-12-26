"""Tests for the one-call corpus spelling surface (1.64.0).

Covers captured-output basics (values locked from real executions),
zero drift with the single-text spelling surface (``corpus_spelling`` ↔
``analyze_spelling`` — every carried field, with the echoed
``original_text`` deliberately not carried), the position-addressed
doctrine, the honest unevidenced contract (empty, punctuation-only,
digit-only and Latin-only documents carry no spelling evidence), the
evidenced-only mean/std contracts, the corpus-wide error-rate
arithmetic, the triage earlier-index tie rule and the
endpoint-coincidence case, the dominant-correction occurrence ranking
with its lexicographic tie and the 10-pair cap, the aggregated
category distribution across all four categories (hamza, waw, alef,
typo), the error-prone / systematic-pair / clean recommendation rules,
the no-evidence recommendation, empty/punct-only/generator/single
contracts, typed validation with index reporting, serialization
round-trips, engine/surface identity, repeat-call and cross-process
byte-identity under three PYTHONHASHSEED values, CLI zero-drift
(human, JSON, texts echo, missing file, blank line, help) and the
exports/manifest count pins (333 exports, 80 commands).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

import aranorm
from aranorm import analyze_spelling, corpus_spelling
from aranorm.analysis.spelling_corpus import (
    CLEAN_CORPUS_THRESHOLD,
    ERROR_PRONE_DOC_THRESHOLD,
    SPELLING_CORRECTION_LIMIT,
    SpellingCorpusAnalyzer,
    SpellingCorpusReport,
    SpellingDoc,
    analyze_corpus_spelling,
)
from aranorm.cli import main
from aranorm.analysis.spelling_report import SpellingCorrection
from aranorm.exceptions import InvalidTextError

CANON = [
    # 5 words, 4 issues → correct 0.2 (the most error prone evidenced doc)
    "بالزبط الاعلام مسئول مسئولية المشروع.",
    # 5 words, 1 issue → correct 0.8 (the cleanest evidenced doc)
    "الاقتصاد يدفع التنمية والافراد يستفيدون.",
    # 7 words, 2 issues → correct 5/7, one hamza + one alef correction
    "انسان يتعلم من اخطائه علي مدار الرحله",
    # no spelling evidence (empty)
    "",
    # no spelling evidence (punctuation-only)
    "...",
]

# True tie: both documents spell identically → the earlier index wins
# and the two triage endpoints coincide.
TIE_CORPUS = [
    "مسئول مسئولية المشروع",
    "مسئول مسئولية المشروع",
]

# The same misspelling carried by two different documents → the
# systematic-source recommendation.
SYSTEMATIC_CORPUS = ["مسئول الامر", "مسئولية الوزير", "مسئولية الطبيب"]

# A zero-issue corpus → the publication-ready go-ahead.
CLEAN_CORPUS = ["الاقتصاد يدفع التنمية", "العلم نور والعمل ثمرة"]

NO_EVIDENCE_CORPUS = ["...", "hello world", "", "123 456"]

PUNCT_CORPUS = ["...", "!!! ؟؟؟"]

LATIN_CORPUS = ["hello world", "hello again world"]

# More than 10 distinct single-occurrence pairs → the cap applies.
WIDE_CORPUS = ["انسان اعلام مسئول مسئولين اكيد افضل اوضاع افراد اجيال اولاد اول علي شكرا"]


def _run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "aranorm.cli", *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestCorpusSpellingCapturedOutputs:
    def test_corpus_counts(self) -> None:
        report = corpus_spelling(CANON)
        assert report.texts_count == 5
        assert len(report.documents) == 5

    def test_evidence_split_captured(self) -> None:
        report = corpus_spelling(CANON)
        assert report.evidenced == 3
        assert report.unevidenced == 2

    def test_aggregates_captured(self) -> None:
        report = corpus_spelling(CANON)
        assert report.total_words == 17
        assert report.total_issues == 7
        assert report.total_unique_rules == 7
        assert report.distinct_corrections == 7
        assert report.error_rate == 0.4118
        assert report.mean_correct_ratio == 0.5714
        assert report.correct_ratio_std == 0.265

    def test_triage_entries_captured(self) -> None:
        report = corpus_spelling(CANON)
        assert report.most_error_prone == 0  # correct 0.2 — the checker corrects most
        assert report.cleanest == 1  # correct 0.8 — already lean
        assert report.documents[report.most_error_prone].correct_ratio == 0.2
        assert report.documents[report.cleanest].correct_ratio == 0.8

    def test_dominant_corrections_captured(self) -> None:
        # All seven pairs occur once → the lexicographic (codepoint) tie.
        report = corpus_spelling(CANON)
        assert report.dominant_corrections == [
            "الاعلام->الإعلام",
            "انسان->إنسان",
            "بالزبط->بالضبط",
            "علي->على",
            "مسئول->مسؤول",
            "مسئولية->مسؤولية",
            "والافراد->والأفراد",
        ]

    def test_dominant_categories_captured(self) -> None:
        # All four categories of the rule table in one corpus.
        report = corpus_spelling(CANON)
        assert report.dominant_categories == {"typo": 3, "waw": 2, "alef": 1, "hamza": 1}

    def test_summary_line_captured(self) -> None:
        report = corpus_spelling(CANON)
        assert report.summary() == (
            "Spelling: 5 text(s) — 3 with spelling evidence + 2 without; "
            "error rate 0.4118; most error prone at index 0."
        )

    def test_recommendations_captured(self) -> None:
        report = corpus_spelling(CANON)
        assert report.recommendations == [
            "2 document(s) carry no spelling evidence — review them " "individually with analyze_spelling().",
            "Document at index 0 is the most error prone (correct ratio 0.20) — "
            "more than half of its words carry a correction; run the spelling pass "
            "and keep its corrected_text before downstream modeling.",
        ]

    def test_full_doc_dict_captured(self) -> None:
        doc = corpus_spelling(CANON).documents[0]
        assert doc.to_dict() == {
            "index": 0,
            "corrected_text": "بالضبط الإعلام مسؤول مسؤولية المشروع.",
            "total_words": 5,
            "spelling_issues_found": 4,
            "unique_issues": 4,
            "correct_ratio": 0.2,
            "corrections": [
                {
                    "word": "الاعلام",
                    "replacement": "الإعلام",
                    "count": 1,
                    "category": "typo",
                    "suggestions": [{"word": "الإعلام", "confidence": 0.9, "source": "rule"}],
                },
                {
                    "word": "بالزبط",
                    "replacement": "بالضبط",
                    "count": 1,
                    "category": "typo",
                    "suggestions": [{"word": "بالضبط", "confidence": 0.9, "source": "rule"}],
                },
                {
                    "word": "مسئول",
                    "replacement": "مسؤول",
                    "count": 1,
                    "category": "waw",
                    "suggestions": [{"word": "مسؤول", "confidence": 0.9, "source": "rule"}],
                },
                {
                    "word": "مسئولية",
                    "replacement": "مسؤولية",
                    "count": 1,
                    "category": "waw",
                    "suggestions": [{"word": "مسؤولية", "confidence": 0.9, "source": "rule"}],
                },
            ],
            "category_distribution": {"typo": 2, "waw": 2},
            "confidence": 0.88,
        }

    def test_hamza_and_alef_doc_captured(self) -> None:
        doc = corpus_spelling(CANON).documents[2]
        assert doc.to_dict() == {
            "index": 2,
            "corrected_text": "إنسان يتعلم من اخطائه على مدار الرحله",
            "total_words": 7,
            "spelling_issues_found": 2,
            "unique_issues": 2,
            "correct_ratio": 5 / 7,
            "corrections": [
                {
                    "word": "انسان",
                    "replacement": "إنسان",
                    "count": 1,
                    "category": "hamza",
                    "suggestions": [{"word": "إنسان", "confidence": 0.9, "source": "rule"}],
                },
                {
                    "word": "علي",
                    "replacement": "على",
                    "count": 1,
                    "category": "alef",
                    "suggestions": [{"word": "على", "confidence": 0.9, "source": "rule"}],
                },
            ],
            "category_distribution": {"hamza": 1, "alef": 1},
            "confidence": 0.94,
        }

    def test_document_order_preserved(self) -> None:
        report = corpus_spelling(CANON)
        assert [d.index for d in report.documents] == [0, 1, 2, 3, 4]
        assert report.documents[1].corrected_text == "الاقتصاد يدفع التنمية والأفراد يستفيدون."


class TestCorpusSpellingZeroDrift:
    def test_per_document_matches_analyze_spelling(self) -> None:
        report = corpus_spelling(CANON)
        for i, text in enumerate(CANON):
            expected = {
                "index": i,
                **{k: v for k, v in analyze_spelling(text).to_dict().items() if k != "original_text"},
            }
            assert report.documents[i].to_dict() == expected

    def test_echoed_text_deliberately_not_carried(self) -> None:
        # The report is position-addressed, not text-addressed (same doctrine
        # as SummaryDoc): every SpellingReport field is carried except original_text.
        doc = corpus_spelling(CANON).documents[0]
        engine_keys = set(analyze_spelling(CANON[0]).to_dict().keys())
        assert "original_text" in engine_keys
        assert "original_text" not in doc.to_dict()
        assert set(doc.to_dict().keys()) == {"index"} | (engine_keys - {"original_text"})

    def test_surface_identity(self) -> None:
        assert corpus_spelling is analyze_corpus_spelling or (
            SpellingCorpusAnalyzer().analyze(CANON).to_dict() == corpus_spelling(CANON).to_dict()
        )

    def test_analyzer_engine_identity(self) -> None:
        report = SpellingCorpusAnalyzer().analyze(CANON)
        assert report.to_dict() == corpus_spelling(CANON).to_dict()

    def test_type_is_exported_report(self) -> None:
        assert isinstance(corpus_spelling(CANON), SpellingCorpusReport)
        assert isinstance(corpus_spelling(CANON).documents[0], SpellingDoc)


class TestCorpusSpellingSemantics:
    def test_triage_earlier_index_tie(self) -> None:
        # Identical documents spell identically → the earlier index wins
        # and the two triage endpoints coincide.
        report = corpus_spelling(TIE_CORPUS)
        assert [d.correct_ratio for d in report.documents] == [1 / 3, 1 / 3]
        assert report.most_error_prone == report.cleanest == 0

    def test_triage_with_a_cleaner_third_document(self) -> None:
        report = corpus_spelling(CANON[:3])
        assert report.most_error_prone == 0
        assert report.cleanest == 1
        assert report.most_error_prone != report.cleanest

    def test_evidenced_only_mean_and_std(self) -> None:
        # The unevidenced correct ratio (1.0) is the checker's zero-content
        # default, not a measurement — mean/std run over evidence only.
        report = corpus_spelling(CANON)
        ratios = [d.correct_ratio for d in report.documents if d.index in (0, 1, 2)]
        mean = sum(ratios) / len(ratios)
        variance = sum((r - mean) ** 2 for r in ratios) / len(ratios)
        assert report.mean_correct_ratio == round(mean, 4)
        assert report.correct_ratio_std == round(variance**0.5, 4)

    def test_all_unevidenced_yields_zero_aggregates(self) -> None:
        report = corpus_spelling(PUNCT_CORPUS)
        assert report.total_words == 0
        assert report.total_issues == 0
        assert report.total_unique_rules == 0
        assert report.distinct_corrections == 0
        assert report.error_rate == 0.0
        assert report.mean_correct_ratio == 0.0
        assert report.correct_ratio_std == 0.0
        assert report.most_error_prone is None
        assert report.cleanest is None
        assert report.dominant_corrections == []
        assert report.dominant_categories == {}

    def test_error_rate_is_length_weighted(self) -> None:
        # The corpus load is total issues / total words over the documents
        # with evidence — long documents weigh proportionally.
        report = corpus_spelling(CANON)
        issues = sum(d.spelling_issues_found for d in report.documents if d.index in (0, 1, 2))
        words = sum(d.total_words for d in report.documents if d.index in (0, 1, 2))
        assert report.error_rate == round(issues / words, 4)

    def test_dominant_corrections_occurrence_ranking(self) -> None:
        # A pair applied twice across two documents outranks every
        # single-occurrence pair (count aggregates, not document frequency).
        report = corpus_spelling(SYSTEMATIC_CORPUS)
        assert report.dominant_corrections == ["مسئولية->مسؤولية", "مسئول->مسؤول"]
        assert report.distinct_corrections == 2

    def test_dominant_corrections_cap(self) -> None:
        report = corpus_spelling(WIDE_CORPUS)
        assert len(report.dominant_corrections) == SPELLING_CORRECTION_LIMIT == 10
        # All occurrences are single → the lexicographic (codepoint) tie.
        assert report.dominant_corrections == sorted(report.dominant_corrections)

    def test_dominant_categories_aggregate_and_rank(self) -> None:
        report = corpus_spelling(TIE_CORPUS)
        # Two documents, each typo-free: both corrections are waw.
        assert report.dominant_categories == {"waw": 4}

    def test_error_prone_recommendation_threshold(self) -> None:
        report = corpus_spelling(CANON[:3])
        assert ERROR_PRONE_DOC_THRESHOLD == 0.5
        assert report.documents[0].correct_ratio < ERROR_PRONE_DOC_THRESHOLD
        assert report.recommendations == [
            "Document at index 0 is the most error prone (correct ratio 0.20) — "
            "more than half of its words carry a correction; run the spelling pass "
            "and keep its corrected_text before downstream modeling."
        ]

    def test_systematic_pair_recommendation(self) -> None:
        report = corpus_spelling(SYSTEMATIC_CORPUS)
        assert report.error_rate == 0.5
        assert report.recommendations == [
            '"مسئولية" is corrected to "مسؤولية" 2 time(s) across the '
            "corpus — if the misspelling is systematic, fix it at the source "
            "before re-ingesting."
        ]

    def test_tie_corpus_fires_prone_and_systematic(self) -> None:
        report = corpus_spelling(TIE_CORPUS)
        assert report.recommendations == [
            "Document at index 0 is the most error prone (correct ratio 0.33) — "
            "more than half of its words carry a correction; run the spelling pass "
            "and keep its corrected_text before downstream modeling.",
            '"مسئول" is corrected to "مسؤول" 2 time(s) across the corpus — '
            "if the misspelling is systematic, fix it at the source before re-ingesting.",
        ]

    def test_clean_recommendation(self) -> None:
        report = corpus_spelling(CLEAN_CORPUS)
        assert CLEAN_CORPUS_THRESHOLD == 0.02
        assert report.error_rate <= CLEAN_CORPUS_THRESHOLD
        assert report.recommendations == [
            "The corpus is already clean (error rate 0.0000) — treat it as "
            "publication-ready; keep the per-document corrected_text for audit purposes."
        ]

    def test_no_evidence_recommendation(self) -> None:
        report = corpus_spelling(NO_EVIDENCE_CORPUS)
        assert report.evidenced == 0
        assert report.unevidenced == 4
        assert report.recommendations == [
            "No spelling evidence in any document — the texts may be empty or wordless; "
            "verify with analyze_spelling() on individual documents."
        ]
        assert report.summary() == "Spelling: 4 text(s) — 0 with spelling evidence + 4 without."

    def test_unevidenced_documents_are_honest(self) -> None:
        # The checker defaults a wordless document to zero issues with the
        # flattering correct_ratio 1.0 — the corpus layer must NOT treat
        # that as evidence.
        report = corpus_spelling(CANON)
        assert report.documents[3].total_words == 0
        assert report.documents[3].correct_ratio == 1.0
        assert report.documents[4].total_words == 0
        assert report.documents[4].correct_ratio == 1.0
        assert report.evidenced == 3  # only the Arabic-bearing documents
        assert report.unevidenced == 2

    def test_digit_only_and_latin_only_documents_are_unevidenced(self) -> None:
        for corpus in (["123 456", "٤٥٦ ٧٨٩"], LATIN_CORPUS):
            report = corpus_spelling(corpus)
            assert report.evidenced == 0
            assert report.unevidenced == len(corpus)

    def test_mixed_arabic_latin_document_is_evidenced(self) -> None:
        # Any Arabic letter carries evidence — Latin mixing does not gate it.
        report = corpus_spelling(["ok hello world الاعلام"])
        assert report.evidenced == 1
        assert report.unevidenced == 0
        assert report.total_issues == 1


class TestCorpusSpellingContracts:
    def test_empty_corpus(self) -> None:
        report = corpus_spelling([])
        assert report.texts_count == 0
        assert report.documents == []
        assert report.evidenced == 0
        assert report.unevidenced == 0
        assert report.total_words == 0
        assert report.total_issues == 0
        assert report.total_unique_rules == 0
        assert report.distinct_corrections == 0
        assert report.error_rate == 0.0
        assert report.mean_correct_ratio == 0.0
        assert report.correct_ratio_std == 0.0
        assert report.most_error_prone is None
        assert report.cleanest is None
        assert report.dominant_corrections == []
        assert report.dominant_categories == {}
        assert report.recommendations == []
        assert report.summary() == "Empty corpus."

    def test_generator_input(self) -> None:
        report = corpus_spelling(t for t in CANON[:2])
        assert report.texts_count == 2
        assert report.evidenced == 2

    def test_single_document(self) -> None:
        report = corpus_spelling(["الاعلام مسئولية الجميع"])
        assert report.texts_count == 1
        assert report.evidenced == 1
        assert report.most_error_prone == report.cleanest == 0
        assert report.error_rate == 0.6667
        # No multi-document routing rule applies to a single document.
        assert report.recommendations == []

    def test_bare_str_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            corpus_spelling("نص عربي مفرد")

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError) as excinfo:
            corpus_spelling(["نص عربي", 42])
        assert "index 1" in str(excinfo.value)

    def test_analyzer_validation_message(self) -> None:
        with pytest.raises(InvalidTextError) as excinfo:
            SpellingCorpusAnalyzer().analyze("نص مفرد")
        assert "iterable of str documents" in str(excinfo.value)


class TestCorpusSpellingSerialization:
    def test_json_roundtrip(self) -> None:
        report = corpus_spelling(CANON)
        payload = json.loads(report.to_json())
        rebuilt = SpellingCorpusReport(**{k: v for k, v in payload.items() if k != "documents"})
        rebuilt.documents = [
            SpellingDoc(
                index=d["index"],
                corrected_text=d["corrected_text"],
                total_words=d["total_words"],
                spelling_issues_found=d["spelling_issues_found"],
                unique_issues=d["unique_issues"],
                correct_ratio=d["correct_ratio"],
                corrections=[SpellingCorrection(**c) for c in d["corrections"]],
                category_distribution=d["category_distribution"],
                confidence=d["confidence"],
            )
            for d in payload["documents"]
        ]
        assert rebuilt.to_dict() == report.to_dict()

    def test_repeat_call_byte_identity(self) -> None:
        first = corpus_spelling(CANON).to_json()
        second = corpus_spelling(CANON).to_json()
        assert first == second

    def test_cross_process_byte_identity(self) -> None:
        code = (
            "import json; from aranorm import corpus_spelling; "
            f"texts = json.loads({json.dumps(CANON)!r}); print(corpus_spelling(texts).to_json())"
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


class TestCorpusSpellingCLI:
    def test_human_output_captured(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text(
            "\n".join(CANON[:3]) + "\n\n" + CANON[3] + "\n...\n",
            encoding="utf-8",
        )
        proc = _run_cli("spellingreport", "-f", str(infile))
        assert proc.returncode == 0
        assert "Documents        : 4" in proc.stdout
        assert "Error load       : 7 issue(s) over 17 word(s) — error rate 0.4118" in proc.stdout
        assert "Mean correct     : 0.5714 (spread 0.2650)" in proc.stdout
        assert "Triage entry     : most error prone #0 / cleanest #1" in proc.stdout
        assert (
            "Corrections      : الاعلام->الإعلام, انسان->إنسان, بالزبط->بالضبط, علي->على, "
            "مسئول->مسؤول, مسئولية->مسؤولية, والافراد->والأفراد" in proc.stdout
        )
        assert "Categories       : typo=3, waw=2, alef=1, hamza=1" in proc.stdout
        assert "Evidenced        : 3 + 1 without spelling evidence" in proc.stdout
        assert "  #0 — 4 issue(s) over 5 word(s), correct 0.20: بالضبط الإعلام مسؤول مسؤولية المشروع." in proc.stdout
        assert "  #3 — 0 issue(s) over 0 word(s), correct 1.00: ..." in proc.stdout
        assert "1 document(s) carry no spelling evidence" in proc.stdout
        assert (
            "Summary          : Spelling: 4 text(s) — 3 with spelling evidence + 1 without; "
            "error rate 0.4118; most error prone at index 0."
        ) in proc.stdout

    def test_json_output_and_texts_echo(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text("\n".join(CANON[:2]) + "\n", encoding="utf-8")
        proc = _run_cli("spellingreport", "-f", str(infile), "--json")
        assert proc.returncode == 0
        payload = json.loads(proc.stdout)
        assert payload["texts"] == CANON[:2]
        surface = corpus_spelling(CANON[:2]).to_dict()
        for key, value in surface.items():
            assert payload[key] == value

    def test_missing_file_exits_1(self, tmp_path) -> None:
        proc = _run_cli("spellingreport", "-f", str(tmp_path / "missing.txt"))
        assert proc.returncode == 1
        assert "file not found" in proc.stderr

    def test_blank_lines_skipped(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text(CANON[0] + "\n\n\n" + CANON[1] + "\n", encoding="utf-8")
        proc = _run_cli("spellingreport", "-f", str(infile))
        assert proc.returncode == 0
        assert "Documents        : 2" in proc.stdout

    def test_help_lists_spellingreport(self) -> None:
        proc = _run_cli("--help")
        assert proc.returncode == 0
        assert "spellingreport" in proc.stdout

    def test_command_help(self) -> None:
        proc = _run_cli("spellingreport", "--help")
        assert proc.returncode == 0
        assert "--file" in proc.stdout

    def test_direct_main_routing(self, tmp_path, capsys) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text("\n".join(CANON[:2]) + "\n", encoding="utf-8")
        assert main(["spellingreport", "-f", str(infile), "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["texts_count"] == 2


class TestCorpusSpellingCountPins:
    def test_exports_pin_333(self) -> None:
        # The 1.64.0 corpus-spelling quartet (corpus_spelling,
        # SpellingCorpusAnalyzer, SpellingCorpusReport, SpellingDoc)
        # pushes the named surface from 333 to 337.
        assert len(aranorm.__all__) == 341
        assert len(set(aranorm.__all__)) == len(aranorm.__all__)
        for name in ("corpus_spelling", "SpellingCorpusAnalyzer", "SpellingCorpusReport", "SpellingDoc"):
            assert name in aranorm.__all__

    def test_analysis_namespace(self) -> None:
        from aranorm import analysis

        for name in (
            "CLEAN_CORPUS_THRESHOLD",
            "ERROR_PRONE_DOC_THRESHOLD",
            "SPELLING_CORRECTION_LIMIT",
            "SpellingCorpusAnalyzer",
            "SpellingCorpusReport",
            "SpellingDoc",
            "analyze_corpus_spelling",
        ):
            assert name in analysis.__all__
            assert hasattr(analysis, name)

    def test_engine_identity_across_namespaces(self) -> None:
        from aranorm import analysis

        assert analysis.analyze_corpus_spelling is analyze_corpus_spelling
        assert analysis.SpellingCorpusAnalyzer is SpellingCorpusAnalyzer
        assert analysis.SpellingCorpusReport is SpellingCorpusReport
        assert analysis.SpellingDoc is SpellingDoc

    def test_manifest_counts(self) -> None:
        manifest = aranorm.capabilities()
        assert manifest.counts["cli_commands"] == 82
        assert manifest.counts["public_exports"] == 341
        assert manifest.counts["one_shot_analysis_functions"] == 33
        assert manifest.counts["analysis_toolkit_names"] == 216

    def test_capabilities_json_has_corpus_spelling(self, capsys: pytest.CaptureFixture) -> None:
        assert main(["capabilities", "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert "corpus_spelling" in payload
        section = payload["corpus_spelling"]
        assert section["functions"] == ["corpus_spelling"]
        assert section["engines"] == ["SpellingCorpusAnalyzer", "SpellingAnalyzer", "SpellingProcessor"]
        assert section["deterministic"] is True
        assert "unevidenced" in section

    def test_engine_constants_exported(self) -> None:
        assert SPELLING_CORRECTION_LIMIT == 10
        assert ERROR_PRONE_DOC_THRESHOLD == 0.5
        assert CLEAN_CORPUS_THRESHOLD == 0.02
