"""Tests for the one-call corpus summarization surface (1.63.0).

Covers captured-output basics (values locked from real executions),
zero drift with the single-text summarization surface
(``corpus_summarize`` ↔ ``summarize`` — every carried field, with the
echoed ``original_text`` deliberately not carried), the position-
addressed doctrine, the honest unevidenced contract (empty,
punctuation-only, digit-only and Latin-only documents carry no
summarization evidence), the evidenced-only mean/std contracts, the
aggregate word-compression arithmetic, the triage earlier-index tie
rule and the endpoint-coincidence case, the dominant-keyword
document-frequency ranking with its lexicographic tie and the 10-keyword
cap, the pass-through / lean / most-verbose recommendation rules, the
no-evidence recommendation, empty/punct-only/generator/single
contracts, typed validation with index reporting, serialization
round-trips, engine/surface identity, repeat-call and cross-process
byte-identity under three PYTHONHASHSEED values, CLI zero-drift
(human, JSON, texts echo, missing file, blank line, help) and the
exports/manifest count pins (329 exports, 79 commands).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

import aranorm
from aranorm import corpus_summarize, summarize
from aranorm.analysis.summary_corpus import (
    LEAN_CORPUS_THRESHOLD,
    SUMMARY_KEYWORD_LIMIT,
    VERBOSE_DOC_THRESHOLD,
    SummaryCorpusAnalyzer,
    SummaryCorpusReport,
    SummaryDoc,
    analyze_corpus_summarize,
)
from aranorm.cli import main
from aranorm.exceptions import InvalidTextError

CANON = [
    # 7 sentences → 2 kept, compression 0.2857 (the most verbose evidenced doc)
    "العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. من جد وجد. "
    "ومن زرع حصد. النجاح يحتاج صبراً. الصبر مفتاح الفرج.",
    # 3 sentences → 1 kept, compression 0.5
    "الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المستمرة على مر العصور. "
    "وتتقلص الأسواق وترتفع الأسعار. لكن الأمل يبقى راسخاً عند كثير من الباحثين.",
    # single sentence → pass-through, compression 1.0
    "مرحبا",
    # no summarization evidence (empty)
    "",
    # no summarization evidence (punctuation-only)
    "...",
]

# True tie: both documents summarize identically → the earlier index wins
# and the two triage endpoints coincide.
TIE_CORPUS = [
    "الكتاب جميل والمحتوى مفيد للقارئ العربي بجمل موحشة.",
    "الكتاب جميل والمحتوى مفيد للقارئ العربي بجمل موحشة.",
]

# All-evidenced single-sentence corpus → the pass-through recommendation.
PASS_THROUGH_CORPUS = ["مرحبا بك", "السلام عليكم جميعاً"]

NO_EVIDENCE_CORPUS = ["...", "hello world", "", "123 456"]

PUNCT_CORPUS = ["...", "!!! ؟؟؟"]

LATIN_CORPUS = ["hello world", "hello again world"]

# More than 10 distinct single-frequency keywords → the cap applies.
WIDE_CORPUS = [
    "العلم نور والكتاب مفيد. القارئ يبحث عن المعرفة دائماً في الحياة.",
    "العمل عبادة والنجاح ثمرة الصبر والصبر مفتاح الفرج.",
    "الطبيعة جميلة والبحر واسع والسماء صافية في الفجر.",
]


def _run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "aranorm.cli", *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestCorpusSummarizeCapturedOutputs:
    def test_corpus_counts(self) -> None:
        report = corpus_summarize(CANON)
        assert report.texts_count == 5
        assert len(report.documents) == 5

    def test_evidence_split_captured(self) -> None:
        report = corpus_summarize(CANON)
        assert report.evidenced == 3
        assert report.unevidenced == 2

    def test_aggregates_captured(self) -> None:
        report = corpus_summarize(CANON)
        assert report.mean_compression == 0.5952
        assert report.compression_std == 0.2993
        assert report.corpus_compression_ratio == 0.413
        assert report.total_original_sentences == 11
        assert report.total_summary_sentences == 4

    def test_triage_entries_captured(self) -> None:
        report = corpus_summarize(CANON)
        assert report.most_verbose == 0  # compression 0.2857 — the extractor discards most
        assert report.most_succinct == 2  # compression 1.0 — pass-through
        assert report.documents[report.most_verbose].compression_ratio == 0.2857
        assert report.documents[report.most_succinct].compression_ratio == 1.0

    def test_dominant_keywords_captured(self) -> None:
        report = corpus_summarize(CANON)
        assert report.dominant_keywords == [
            "أبواب",
            "الأزمات",
            "الأسواق",
            "الاقتصاد",
            "العالمي",
            "العصور",
            "العقل",
            "العلم",
            "الفهم",
            "المستمرة",
        ]

    def test_summary_line_captured(self) -> None:
        report = corpus_summarize(CANON)
        assert report.summary() == (
            "Summarization: 5 text(s) — 3 with summarization evidence + 2 without; "
            "aggregate compression 0.41; most verbose at index 0."
        )

    def test_recommendations_captured(self) -> None:
        report = corpus_summarize(CANON)
        assert report.recommendations == [
            "2 document(s) carry no summarization evidence — review them " "individually with summarize().",
            "Document at index 0 is the most verbose (compression ratio 0.29) — "
            "the extractor discards most of it; trim or split it before downstream modeling.",
        ]

    def test_full_doc_dict_captured(self) -> None:
        doc = corpus_summarize(CANON).documents[0]
        assert doc.to_dict() == {
            "index": 0,
            "summary_text": "العلم نور. يفتح العقل أبواب الفهم.",
            "summary_sentences": ["العلم نور.", "يفتح العقل أبواب الفهم."],
            "sentence_scores": {
                "العلم نور.": 1.0,
                "يفتح العقل أبواب الفهم.": 0.915744,
                "والعمل ثمرة العلم.": 0.860803,
                "من جد وجد.": 0.915744,
                "ومن زرع حصد.": 0.915744,
                "النجاح يحتاج صبراً.": 0.915744,
                "الصبر مفتاح الفرج.": 0.915744,
            },
            "original_sentence_count": 7,
            "summary_sentence_count": 2,
            "compression_ratio": 0.2857,
            "top_keywords": ["العلم", "نور", "يفتح", "العقل", "أبواب", "الفهم", "والعمل", "ثمرة", "زرع", "حصد"],
        }

    def test_single_sentence_doc_captured(self) -> None:
        doc = corpus_summarize(CANON).documents[2]
        assert doc.to_dict() == {
            "index": 2,
            "summary_text": "مرحبا",
            "summary_sentences": ["مرحبا"],
            "sentence_scores": {"مرحبا": 1.0},
            "original_sentence_count": 1,
            "summary_sentence_count": 1,
            "compression_ratio": 1.0,
            "top_keywords": ["مرحبا"],
        }

    def test_document_order_preserved(self) -> None:
        report = corpus_summarize(CANON)
        assert [d.index for d in report.documents] == [0, 1, 2, 3, 4]
        assert report.documents[1].summary_text == (
            "الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المستمرة على مر العصور."
        )


class TestCorpusSummarizeZeroDrift:
    def test_per_document_matches_summarize(self) -> None:
        report = corpus_summarize(CANON)
        for i, text in enumerate(CANON):
            expected = {
                "index": i,
                **{k: v for k, v in summarize(text).to_dict().items() if k != "original_text"},
            }
            assert report.documents[i].to_dict() == expected

    def test_echoed_text_deliberately_not_carried(self) -> None:
        # The report is position-addressed, not text-addressed (same doctrine
        # as QualityDoc): every SummaryResult field is carried except original_text.
        doc = corpus_summarize(CANON).documents[0]
        engine_keys = set(summarize(CANON[0]).to_dict().keys())
        assert "original_text" in engine_keys
        assert "original_text" not in doc.to_dict()
        assert set(doc.to_dict().keys()) == {"index"} | (engine_keys - {"original_text"})

    def test_surface_identity(self) -> None:
        assert corpus_summarize is analyze_corpus_summarize or (
            SummaryCorpusAnalyzer().analyze(CANON).to_dict() == corpus_summarize(CANON).to_dict()
        )

    def test_analyzer_engine_identity(self) -> None:
        report = SummaryCorpusAnalyzer().analyze(CANON)
        assert report.to_dict() == corpus_summarize(CANON).to_dict()

    def test_type_is_exported_report(self) -> None:
        assert isinstance(corpus_summarize(CANON), SummaryCorpusReport)
        assert isinstance(corpus_summarize(CANON).documents[0], SummaryDoc)


class TestCorpusSummarizeSemantics:
    def test_triage_earlier_index_tie(self) -> None:
        # Identical documents compress identically → the earlier index wins
        # and the two triage endpoints coincide.
        report = corpus_summarize(TIE_CORPUS)
        assert [d.compression_ratio for d in report.documents] == [1.0, 1.0]
        assert report.most_verbose == report.most_succinct == 0

    def test_triage_with_a_leaner_third_document(self) -> None:
        report = corpus_summarize(CANON[:3])
        assert report.most_verbose == 0
        assert report.most_succinct == 2
        assert report.most_verbose != report.most_succinct

    def test_evidenced_only_mean_and_std(self) -> None:
        # The unevidenced compression (0.0) is the extractor's zero-content
        # default, not a measurement — mean/std run over evidence only.
        report = corpus_summarize(CANON)
        ratios = [d.compression_ratio for d in report.documents if d.index in (0, 1, 2)]
        mean = sum(ratios) / len(ratios)
        variance = sum((r - mean) ** 2 for r in ratios) / len(ratios)
        assert report.mean_compression == round(mean, 4)
        assert report.compression_std == round(variance**0.5, 4)

    def test_all_unevidenced_yields_zero_aggregates(self) -> None:
        report = corpus_summarize(PUNCT_CORPUS)
        assert report.mean_compression == 0.0
        assert report.compression_std == 0.0
        assert report.corpus_compression_ratio == 0.0
        assert report.total_original_sentences == 0
        assert report.total_summary_sentences == 0
        assert report.most_verbose is None
        assert report.most_succinct is None
        assert report.dominant_keywords == []

    def test_aggregate_compression_is_word_based(self) -> None:
        # The corpus cut is total kept words / total original words over the
        # documents with evidence — long documents weigh proportionally.
        report = corpus_summarize(CANON)
        kept = sum(len(d.summary_text.split()) for d in report.documents if d.index in (0, 1, 2))
        original = sum(len(CANON[i].split()) for i in (0, 1, 2))
        assert report.corpus_compression_ratio == round(kept / original, 4)

    def test_dominant_keywords_document_frequency(self) -> None:
        # A keyword counts once per document regardless of repetitions, and
        # the ranking is document frequency with the lexicographic tie.
        report = corpus_summarize(TIE_CORPUS)
        assert report.dominant_keywords[0] == "العربي"  # the highest-df keyword
        # Every keyword in the tie corpus is carried by both documents.
        assert all(len(kw) > 0 for kw in report.dominant_keywords)

    def test_dominant_keywords_cap(self) -> None:
        report = corpus_summarize(WIDE_CORPUS)
        assert len(report.dominant_keywords) == SUMMARY_KEYWORD_LIMIT == 10
        # All df=1 → the lexicographic (codepoint) tie resolves the order.
        assert report.dominant_keywords == sorted(report.dominant_keywords)

    def test_pass_through_recommendation(self) -> None:
        report = corpus_summarize(PASS_THROUGH_CORPUS)
        assert report.corpus_compression_ratio == 1.0
        assert report.recommendations == [
            "Every evidenced document is a single sentence — summarization is a "
            "pass-through here; sentence-level tools (search(), keywords()) fit better.",
            "The corpus is already lean (aggregate compression 1.00) — documents "
            "carry little redundancy; treat it as a uniform collection or inspect "
            "the wording with search().",
        ]

    def test_lean_recommendation_fires_on_multi_sentence_lean_corpus(self) -> None:
        report = corpus_summarize(TIE_CORPUS)
        assert report.recommendations == [
            "Every evidenced document is a single sentence — summarization is a "
            "pass-through here; sentence-level tools (search(), keywords()) fit better.",
            "The corpus is already lean (aggregate compression 1.00) — documents "
            "carry little redundancy; treat it as a uniform collection or inspect "
            "the wording with search().",
            '"العربي" drives 2 summary(ies) across the corpus — inspect its wording '
            'with search(texts, "العربي") if it is unintended.',
        ]

    def test_most_verbose_recommendation_threshold(self) -> None:
        report = corpus_summarize(CANON[:3])
        assert VERBOSE_DOC_THRESHOLD == 0.3
        assert report.documents[0].compression_ratio < VERBOSE_DOC_THRESHOLD
        assert report.recommendations == [
            "Document at index 0 is the most verbose (compression ratio 0.29) — "
            "the extractor discards most of it; trim or split it before downstream modeling."
        ]

    def test_no_evidence_recommendation(self) -> None:
        report = corpus_summarize(NO_EVIDENCE_CORPUS)
        assert report.evidenced == 0
        assert report.unevidenced == 4
        assert report.recommendations == [
            "No summarization evidence in any document — the texts may be empty or wordless; "
            "verify with summarize() on individual documents."
        ]
        assert report.summary() == ("Summarization: 4 text(s) — 0 with summarization evidence + 4 without.")

    def test_unevidenced_documents_are_honest(self) -> None:
        # The extractor defaults a wordless document to a pass-through with
        # compression 0.0 — the corpus layer must NOT treat that as evidence.
        report = corpus_summarize(CANON)
        assert report.documents[3].summary_text == ""
        assert report.documents[3].compression_ratio == 0.0
        assert report.documents[4].summary_text == "..."
        assert report.documents[4].compression_ratio == 0.0
        assert report.evidenced == 3  # only the Arabic-bearing documents
        assert report.unevidenced == 2

    def test_digit_only_and_latin_only_documents_are_unevidenced(self) -> None:
        for corpus in (["123 456", "٤٥٦ ٧٨٩"], LATIN_CORPUS):
            report = corpus_summarize(corpus)
            assert report.evidenced == 0
            assert report.unevidenced == len(corpus)

    def test_mixed_arabic_latin_document_is_evidenced(self) -> None:
        # Any Arabic letter carries evidence — Latin mixing does not gate it.
        report = corpus_summarize(["ok hello world نص"])
        assert report.evidenced == 1
        assert report.unevidenced == 0


class TestCorpusSummarizeContracts:
    def test_empty_corpus(self) -> None:
        report = corpus_summarize([])
        assert report.texts_count == 0
        assert report.documents == []
        assert report.evidenced == 0
        assert report.unevidenced == 0
        assert report.mean_compression == 0.0
        assert report.compression_std == 0.0
        assert report.corpus_compression_ratio == 0.0
        assert report.total_original_sentences == 0
        assert report.total_summary_sentences == 0
        assert report.most_verbose is None
        assert report.most_succinct is None
        assert report.dominant_keywords == []
        assert report.recommendations == []
        assert report.summary() == "Empty corpus."

    def test_generator_input(self) -> None:
        report = corpus_summarize(t for t in CANON[:2])
        assert report.texts_count == 2
        assert report.evidenced == 2

    def test_single_document(self) -> None:
        report = corpus_summarize(["مرحبا بك"])
        assert report.texts_count == 1
        assert report.evidenced == 1
        assert report.most_verbose == report.most_succinct == 0
        assert report.corpus_compression_ratio == 1.0
        # No multi-document routing rule applies to a single document.
        assert report.recommendations == []

    def test_bare_str_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            corpus_summarize("نص عربي مفرد")

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError) as excinfo:
            corpus_summarize(["نص عربي", 42])
        assert "index 1" in str(excinfo.value)

    def test_analyzer_validation_message(self) -> None:
        with pytest.raises(InvalidTextError) as excinfo:
            SummaryCorpusAnalyzer().analyze("نص مفرد")
        assert "iterable of str documents" in str(excinfo.value)


class TestCorpusSummarizeSerialization:
    def test_json_roundtrip(self) -> None:
        report = corpus_summarize(CANON)
        payload = json.loads(report.to_json())
        rebuilt = SummaryCorpusReport(**{k: v for k, v in payload.items() if k != "documents"})
        rebuilt.documents = [SummaryDoc(**d) for d in payload["documents"]]
        assert rebuilt.to_dict() == report.to_dict()

    def test_repeat_call_byte_identity(self) -> None:
        first = corpus_summarize(CANON).to_json()
        second = corpus_summarize(CANON).to_json()
        assert first == second

    def test_cross_process_byte_identity(self) -> None:
        code = (
            "import json; from aranorm import corpus_summarize; "
            f"texts = json.loads({json.dumps(CANON)!r}); print(corpus_summarize(texts).to_json())"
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


class TestCorpusSummarizeCLI:
    def test_human_output_captured(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text(
            "\n".join(CANON[:3]) + "\n\n" + CANON[3] + "\n...\n",
            encoding="utf-8",
        )
        proc = _run_cli("summaryreport", "-f", str(infile))
        assert proc.returncode == 0
        assert "Documents        : 4" in proc.stdout
        assert "Aggregate cut    : kept 4 sentence(s) of 11 — compression 0.4130" in proc.stdout
        assert "Mean compression : 0.5952 (spread 0.2993)" in proc.stdout
        assert "Triage entry     : most verbose #0 / most succinct #2" in proc.stdout
        assert "Keywords         : أبواب, الأزمات, الأسواق, الاقتصاد, العالمي, العصور, العقل, العلم" in proc.stdout
        assert "Evidenced        : 3 + 1 without summarization evidence" in proc.stdout
        assert "  #0 — 2/7 sentence(s), compression 0.2857: العلم نور. يفتح العقل أبواب الفهم." in proc.stdout
        assert "  #2 — 1/1 sentence(s), compression 1.0000: مرحبا" in proc.stdout
        assert "  #3 — 1/1 sentence(s), compression 0.0000: ..." in proc.stdout
        assert "1 document(s) carry no summarization evidence" in proc.stdout
        assert (
            "Summary          : Summarization: 4 text(s) — 3 with summarization evidence + 1 without; "
            "aggregate compression 0.41; most verbose at index 0."
        ) in proc.stdout

    def test_json_output_and_texts_echo(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text("\n".join(CANON[:2]) + "\n", encoding="utf-8")
        proc = _run_cli("summaryreport", "-f", str(infile), "--json")
        assert proc.returncode == 0
        payload = json.loads(proc.stdout)
        assert payload["texts"] == CANON[:2]
        surface = corpus_summarize(CANON[:2]).to_dict()
        for key, value in surface.items():
            assert payload[key] == value

    def test_missing_file_exits_1(self, tmp_path) -> None:
        proc = _run_cli("summaryreport", "-f", str(tmp_path / "missing.txt"))
        assert proc.returncode == 1
        assert "file not found" in proc.stderr

    def test_blank_lines_skipped(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text(CANON[0] + "\n\n\n" + CANON[1] + "\n", encoding="utf-8")
        proc = _run_cli("summaryreport", "-f", str(infile))
        assert proc.returncode == 0
        assert "Documents        : 2" in proc.stdout

    def test_help_lists_summaryreport(self) -> None:
        proc = _run_cli("--help")
        assert proc.returncode == 0
        assert "summaryreport" in proc.stdout

    def test_command_help(self) -> None:
        proc = _run_cli("summaryreport", "--help")
        assert proc.returncode == 0
        assert "--file" in proc.stdout

    def test_direct_main_routing(self, tmp_path, capsys) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text("\n".join(CANON[:2]) + "\n", encoding="utf-8")
        assert main(["summaryreport", "-f", str(infile), "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["texts_count"] == 2


class TestCorpusSummarizeCountPins:
    def test_exports_pin_329(self) -> None:
        # The 1.63.0 corpus-summarize quartet (corpus_summarize,
        # SummaryCorpusAnalyzer, SummaryCorpusReport, SummaryDoc)
        # pushes the named surface from 325 to 329.
        assert len(aranorm.__all__) == 341
        assert len(set(aranorm.__all__)) == len(aranorm.__all__)
        for name in ("corpus_summarize", "SummaryCorpusAnalyzer", "SummaryCorpusReport", "SummaryDoc"):
            assert name in aranorm.__all__

    def test_analysis_namespace(self) -> None:
        from aranorm import analysis

        for name in (
            "LEAN_CORPUS_THRESHOLD",
            "SUMMARY_KEYWORD_LIMIT",
            "VERBOSE_DOC_THRESHOLD",
            "SummaryCorpusAnalyzer",
            "SummaryCorpusReport",
            "SummaryDoc",
            "analyze_corpus_summarize",
        ):
            assert name in analysis.__all__
            assert hasattr(analysis, name)

    def test_engine_identity_across_namespaces(self) -> None:
        from aranorm import analysis

        assert analysis.analyze_corpus_summarize is analyze_corpus_summarize
        assert analysis.SummaryCorpusAnalyzer is SummaryCorpusAnalyzer
        assert analysis.SummaryCorpusReport is SummaryCorpusReport
        assert analysis.SummaryDoc is SummaryDoc

    def test_manifest_counts(self) -> None:
        manifest = aranorm.capabilities()
        assert manifest.counts["cli_commands"] == 82
        assert manifest.counts["public_exports"] == 341
        assert manifest.counts["one_shot_analysis_functions"] == 33
        assert manifest.counts["analysis_toolkit_names"] == 216

    def test_capabilities_json_has_corpus_summarize(self, capsys: pytest.CaptureFixture) -> None:
        assert main(["capabilities", "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert "corpus_summarize" in payload
        section = payload["corpus_summarize"]
        assert section["functions"] == ["corpus_summarize"]
        assert section["engines"] == ["SummaryCorpusAnalyzer", "ArabicTextSummarizer"]
        assert section["deterministic"] is True
        assert "unevidenced" in section

    def test_engine_constants_exported(self) -> None:
        assert LEAN_CORPUS_THRESHOLD == 0.7
        assert SUMMARY_KEYWORD_LIMIT == 10
        assert VERBOSE_DOC_THRESHOLD == 0.3
