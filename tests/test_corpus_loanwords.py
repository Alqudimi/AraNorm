"""Tests for the one-call corpus loanword surface (1.66.0).

Covers captured-output basics (values locked from real executions),
zero drift with the single-text loanword surface (``corpus_loanwords``
↔ ``loans`` — every carried field, nothing dropped because the engine
result carries no echoed text), the position-addressed doctrine, the
honest unevidenced contract (empty, whitespace-only and punctuation-only
documents carry no foreign-vocabulary evidence while digit-only and
Latin-only documents ARE measured — their tokens genuinely enter the
detector), the evidenced-only mean/std contracts, the corpus-wide
foreign-load arithmetic, the triage earlier-index tie rule and the
endpoint-coincidence case, the dominant-loanword / dominant-Latin
occurrence ranking with its lexicographic tie and the 10-entry cap, the
aggregated label distribution across all three labels (pure_arabic,
loanwords, mixed), the most-foreign / systematic-loan / systematic-
Latin / clean-corpus recommendation rules, the no-evidence
recommendation, empty/punct-only/generator/single contracts, typed
validation with index reporting, serialization round-trips, engine/
surface identity, repeat-call and cross-process byte-identity under
three PYTHONHASHSEED values, CLI zero-drift (human, JSON, texts echo,
missing file, blank line, help) and the exports/manifest count pins
(341 exports, 82 commands).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

import aranorm
from aranorm import corpus_loanwords, loans
from aranorm.analysis.loanword_corpus import (
    CLEAN_CORPUS_THRESHOLD,
    FOREIGN_DOC_THRESHOLD,
    LOANWORD_LABEL_ORDER,
    LOANWORD_REPORT_LIMIT,
    LoanwordCorpusAnalyzer,
    LoanwordCorpusReport,
    LoanwordDoc,
    analyze_corpus_loanwords,
)
from aranorm.analysis.loanword_analyzer import LoanwordSpan
from aranorm.cli import main
from aranorm.exceptions import InvalidTextError

CANON = [
    # 6 tokens, 2 Arabicised loans → loanword ratio 2/6 — the most foreign doc
    "اتصل بي على التليفون وأرسل الإيميل.",
    # 5 tokens, no foreign vocabulary — the purest evidenced doc
    "العلم نور والعمل ثمرة النجاح.",
    # 7 tokens, 2 Latin fragments (URL) → latin ratio 2/7 — the code-switching doc
    "زوروا موقعنا على https://example.com مباشرة.",
    # no foreign-vocabulary evidence (empty)
    "",
    # no foreign-vocabulary evidence (punctuation-only)
    "...",
]

# True tie: both documents carry the identical loan load → the earlier
# index wins and the two triage endpoints coincide.
TIE_CORPUS = [
    "اتصل بي على التليفون.",
    "اتصل بي على التليفون.",
]

# The same loanword carried by three different documents → the
# systematic-source recommendation.
SYSTEMATIC_CORPUS = ["التليفون الأول.", "التليفون الثاني.", "التليفون الثالث."]

# The same Latin fragment carried by two different documents → the
# systematic-Latin recommendation.
LATIN_SYSTEMATIC_CORPUS = [
    "راسلنا على https://example.com اليوم.",
    "راسلنا على https://example.com غداً.",
]

# A zero-foreign corpus → the publication-ready go-ahead.
CLEAN_CORPUS = ["العلم نور والعمل ثمرة.", "الجهل ظلام والكسل عائق."]

NO_EVIDENCE_CORPUS = ["", "   ", "...", "!!! ؟؟؟"]

PUNCT_CORPUS = ["...", "!!! ؟؟؟"]

# Digit-only and Latin-only documents ARE measured (engine-native gate).
LATIN_CORPUS = ["hello world hello world hello world"]

DIGIT_CORPUS = ["11111 22222 11111"]

MIXED_CORPUS = ["ok التليفون يعني"]

# More than 10 distinct dictionary loans in one document → the cap applies.
WIDE_LOANS_CORPUS = ["التليفون الراديو الكمبيوتر اللابتوب الموبايل الفيديو الكوبون الإيميل الزوم التويتر الفيسبوك"]

# More than 10 distinct Latin fragments in one document → the cap applies.
WIDE_LATIN_CORPUS = ["alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu"]


def _run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "aranorm.cli", *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestCorpusLoanwordsCapturedOutputs:
    def test_corpus_counts(self) -> None:
        report = corpus_loanwords(CANON)
        assert report.texts_count == 5
        assert len(report.documents) == 5

    def test_evidence_split_captured(self) -> None:
        report = corpus_loanwords(CANON)
        assert report.evidenced == 3
        assert report.unevidenced == 2

    def test_aggregates_captured(self) -> None:
        report = corpus_loanwords(CANON)
        assert report.total_words == 18
        assert report.total_loanwords == 2
        assert report.total_latin == 2
        assert report.foreign_load == 0.2222
        assert report.mean_loanword_ratio == 0.1111
        assert report.loanword_ratio_std == 0.1571
        assert report.mean_latin_ratio == 0.0952
        assert report.latin_ratio_std == 0.1347
        assert report.mean_foreign_density == 0.2063
        assert report.foreign_density_std == 0.1472

    def test_triage_entries_captured(self) -> None:
        report = corpus_loanwords(CANON)
        assert report.most_foreign == 0  # foreign density 0.3333 — the most foreign doc
        assert report.purest == 1  # foreign density 0.0 — already pure
        assert report.documents[report.most_foreign].label == "loanwords"
        assert report.documents[report.purest].label == "pure_arabic"

    def test_dominant_loanwords_captured(self) -> None:
        # Two distinct loans, one hit each → the lexicographic tie rule.
        report = corpus_loanwords(CANON)
        assert report.dominant_loanwords == ["ايميل", "تليفون"]

    def test_dominant_latin_captured(self) -> None:
        report = corpus_loanwords(CANON)
        assert report.dominant_latin == ["example.com", "https"]

    def test_label_distribution_captured(self) -> None:
        # All three labels in one corpus, canonical severity order.
        report = corpus_loanwords(CANON)
        assert report.label_distribution == {"pure_arabic": 1, "loanwords": 1, "mixed": 1}
        assert LOANWORD_LABEL_ORDER == ("pure_arabic", "loanwords", "mixed")

    def test_summary_line_captured(self) -> None:
        report = corpus_loanwords(CANON)
        assert report.summary() == (
            "Loanwords: 5 text(s) — 3 with foreign-vocabulary evidence + 2 without; "
            "foreign load 0.2222; most foreign at index 0."
        )

    def test_recommendations_captured(self) -> None:
        report = corpus_loanwords(CANON)
        assert report.recommendations == [
            "2 document(s) carry no foreign-vocabulary evidence — review them " "individually with loans().",
            "Document at index 0 is the most foreign-laden (foreign density 0.33) — "
            "review its Arabicised loanwords and Latin fragments first; its "
            "spans are the audit trail.",
        ]

    def test_loanword_doc_dict_captured(self) -> None:
        doc = corpus_loanwords(CANON).documents[0]
        assert doc.to_dict() == {
            "index": 0,
            "loanword_spans": [
                {"text": "التليفون", "category": "transliterated_loan", "start": 12, "end": 20},
                {"text": "الإيميل", "category": "transliterated_loan", "start": 27, "end": 34},
            ],
            "latin_spans": [],
            "loanword_count": 2,
            "latin_count": 0,
            "loanword_ratio": 0.3333,
            "latin_ratio": 0.0,
            "foreign_density": 0.3333,
            "spans": [
                {"text": "التليفون", "category": "transliterated_loan", "start": 12, "end": 20},
                {"text": "الإيميل", "category": "transliterated_loan", "start": 27, "end": 34},
            ],
            "samples": ["تليفون", "ايميل"],
            "word_count": 6,
            "label": "loanwords",
        }

    def test_mixed_doc_dict_captured(self) -> None:
        doc = corpus_loanwords(MIXED_CORPUS).documents[0]
        assert doc.to_dict() == {
            "index": 0,
            "loanword_spans": [{"text": "التليفون", "category": "transliterated_loan", "start": 3, "end": 11}],
            "latin_spans": [{"text": "ok", "category": "latin_fragment", "start": 0, "end": 2}],
            "loanword_count": 1,
            "latin_count": 1,
            "loanword_ratio": 0.3333,
            "latin_ratio": 0.3333,
            "foreign_density": 0.6667,
            "spans": [
                {"text": "التليفون", "category": "transliterated_loan", "start": 3, "end": 11},
                {"text": "ok", "category": "latin_fragment", "start": 0, "end": 2},
            ],
            "samples": ["تليفون"],
            "word_count": 3,
            "label": "mixed",
        }

    def test_spans_are_source_true(self) -> None:
        report = corpus_loanwords(CANON)
        for doc, text in zip(report.documents, CANON):
            for span in doc.spans:
                assert text[span.start : span.end] == span.text

    def test_document_order_preserved(self) -> None:
        report = corpus_loanwords(CANON)
        assert [d.index for d in report.documents] == [0, 1, 2, 3, 4]
        assert report.documents[1].word_count == 5
        assert report.documents[1].label == "pure_arabic"


class TestCorpusLoanwordsZeroDrift:
    def test_per_document_matches_loans(self) -> None:
        report = corpus_loanwords(CANON)
        for i, text in enumerate(CANON):
            engine = loans(text).to_dict()
            doc = report.documents[i].to_dict()
            for key, value in engine.items():
                assert doc[key] == value, f"field {key} drifted at index {i}"

    def test_every_engine_field_is_carried(self) -> None:
        # The engine result carries no echoed text, so nothing is dropped:
        # every LoanwordResult.to_dict field is carried field-identical,
        # plus the position index and the two derived span splits
        # (loanword_spans / latin_spans) the corpus layer adds as
        # conveniences over the engine's unified spans list.
        doc = corpus_loanwords(CANON).documents[0]
        engine_keys = set(loans(CANON[0]).to_dict().keys())
        assert "original_text" not in engine_keys
        assert engine_keys <= set(doc.to_dict().keys())
        assert {"index", "loanword_spans", "latin_spans"} <= set(doc.to_dict().keys())

    def test_surface_identity(self) -> None:
        assert corpus_loanwords is analyze_corpus_loanwords or (
            LoanwordCorpusAnalyzer().analyze(CANON).to_dict() == corpus_loanwords(CANON).to_dict()
        )

    def test_analyzer_engine_identity(self) -> None:
        report = LoanwordCorpusAnalyzer().analyze(CANON)
        assert report.to_dict() == corpus_loanwords(CANON).to_dict()

    def test_type_is_exported_report(self) -> None:
        assert isinstance(corpus_loanwords(CANON), LoanwordCorpusReport)
        assert isinstance(corpus_loanwords(CANON).documents[0], LoanwordDoc)


class TestCorpusLoanwordsSemantics:
    def test_triage_earlier_index_tie(self) -> None:
        # Identical documents carry identical loan loads → the earlier
        # index wins and the two triage endpoints coincide.
        report = corpus_loanwords(TIE_CORPUS)
        assert [d.foreign_density for d in report.documents] == [0.25, 0.25]
        assert report.most_foreign == report.purest == 0

    def test_triage_with_a_purer_third_document(self) -> None:
        report = corpus_loanwords([TIE_CORPUS[0], CLEAN_CORPUS[0], CANON[2]])
        assert report.most_foreign == 2
        assert report.purest == 1
        assert report.most_foreign != report.purest

    def test_evidenced_only_mean_and_std(self) -> None:
        # The unevidenced ratios (0.0) are the detector's zero-content
        # defaults, not measurements — mean/std run over evidence only.
        report = corpus_loanwords(CANON)
        lw_ratios = [d.loanword_ratio for d in report.documents if d.index in (0, 1, 2)]
        mean = sum(lw_ratios) / len(lw_ratios)
        variance = sum((x - mean) ** 2 for x in lw_ratios) / len(lw_ratios)
        assert report.mean_loanword_ratio == round(mean, 4)
        assert report.loanword_ratio_std == round(variance**0.5, 4)
        latin_ratios = [d.latin_ratio for d in report.documents if d.index in (0, 1, 2)]
        mean_l = sum(latin_ratios) / len(latin_ratios)
        variance_l = sum((x - mean_l) ** 2 for x in latin_ratios) / len(latin_ratios)
        assert report.mean_latin_ratio == round(mean_l, 4)
        assert report.latin_ratio_std == round(variance_l**0.5, 4)

    def test_all_unevidenced_yields_zero_aggregates(self) -> None:
        report = corpus_loanwords(PUNCT_CORPUS)
        assert report.total_words == 0
        assert report.total_loanwords == 0
        assert report.total_latin == 0
        assert report.foreign_load == 0.0
        assert report.mean_loanword_ratio == 0.0
        assert report.loanword_ratio_std == 0.0
        assert report.mean_latin_ratio == 0.0
        assert report.latin_ratio_std == 0.0
        assert report.mean_foreign_density == 0.0
        assert report.foreign_density_std == 0.0
        assert report.most_foreign is None
        assert report.purest is None
        assert report.dominant_loanwords == []
        assert report.dominant_latin == []
        assert report.label_distribution == {}

    def test_foreign_load_is_length_weighted(self) -> None:
        # The corpus load is (total loans + total Latin fragments) / total
        # tokens over the documents with evidence — long documents weigh
        # proportionally.
        report = corpus_loanwords(CANON)
        foreign = sum(d.loanword_count + d.latin_count for d in report.documents if d.index in (0, 1, 2))
        words = sum(d.word_count for d in report.documents if d.index in (0, 1, 2))
        assert report.foreign_load == round(foreign / words, 4)

    def test_dominant_loanwords_occurrence_ranking(self) -> None:
        # A loanword carried three times across three documents outranks
        # everything else (count aggregates, not document frequency).
        report = corpus_loanwords(SYSTEMATIC_CORPUS)
        assert report.dominant_loanwords == ["تليفون"]
        assert report.foreign_load == 0.5

    def test_dominant_loanwords_cap(self) -> None:
        report = corpus_loanwords(WIDE_LOANS_CORPUS)
        assert len(report.dominant_loanwords) == LOANWORD_REPORT_LIMIT == 10
        # All occurrences are single → the lexicographic (codepoint) tie.
        assert report.dominant_loanwords == sorted(report.dominant_loanwords)

    def test_dominant_loanwords_are_canonical_dictionary_forms(self) -> None:
        # The aggregation keys on the canonical dictionary form behind the
        # engine's normalisation pipeline (attached prefixes peeled, alef
        # variants unified) so surface variants count together; the
        # per-document spans stay source-true.
        report = corpus_loanwords(CANON)
        assert "ايميل" in report.dominant_loanwords  # canonical (hamza-unified) form
        assert report.documents[0].loanword_spans[1].text == "الإيميل"  # source-true span

    def test_dominant_latin_cap(self) -> None:
        report = corpus_loanwords(WIDE_LATIN_CORPUS)
        assert len(report.dominant_latin) == LOANWORD_REPORT_LIMIT == 10
        assert report.dominant_latin == sorted(report.dominant_latin)

    def test_label_distribution_canonical_order(self) -> None:
        report = corpus_loanwords(CANON)
        assert list(report.label_distribution.keys()) == ["pure_arabic", "loanwords", "mixed"]

    def test_most_foreign_recommendation_threshold(self) -> None:
        report = corpus_loanwords([CANON[0], CLEAN_CORPUS[0], CANON[2]])
        assert FOREIGN_DOC_THRESHOLD == 0.15
        doc = report.documents[report.most_foreign]
        assert doc.foreign_density >= FOREIGN_DOC_THRESHOLD
        assert report.recommendations == [
            "Document at index 0 is the most foreign-laden (foreign density 0.33) — "
            "review its Arabicised loanwords and Latin fragments first; its "
            "spans are the audit trail.",
        ]

    def test_systematic_loanword_recommendation(self) -> None:
        report = corpus_loanwords(SYSTEMATIC_CORPUS)
        assert report.recommendations == [
            "Document at index 0 is the most foreign-laden (foreign density 0.50) — "
            "review its Arabicised loanwords and Latin fragments first; its "
            "spans are the audit trail.",
            '"تليفون" appears 3 time(s) across the corpus — '
            "if the Arabicised borrowing is systematic, transliterate or replace it "
            "at the source before re-ingesting.",
        ]

    def test_systematic_latin_recommendation(self) -> None:
        report = corpus_loanwords(LATIN_SYSTEMATIC_CORPUS)
        assert report.recommendations == [
            "Document at index 0 is the most foreign-laden (foreign density 0.33) — "
            "review its Arabicised loanwords and Latin fragments first; its "
            "spans are the audit trail.",
            '"example.com" appears 2 time(s) across the corpus — '
            "if the Latin insertion is systematic, decide a fixed rendering "
            "at the source before re-ingesting.",
        ]

    def test_clean_recommendation(self) -> None:
        report = corpus_loanwords(CLEAN_CORPUS)
        assert CLEAN_CORPUS_THRESHOLD == 0.02
        assert report.foreign_load <= CLEAN_CORPUS_THRESHOLD
        assert report.recommendations == [
            "The corpus is already pure Arabic (foreign load 0.0000) — treat it as "
            "publication-ready; keep the per-document spans for audit purposes."
        ]

    def test_no_evidence_recommendation(self) -> None:
        report = corpus_loanwords(NO_EVIDENCE_CORPUS)
        assert report.evidenced == 0
        assert report.unevidenced == 4
        assert report.recommendations == [
            "No foreign-vocabulary evidence in any document — the texts may be empty or tokenless; "
            "verify with loans() on individual documents."
        ]
        assert report.summary() == "Loanwords: 4 text(s) — 0 with foreign-vocabulary evidence + 4 without."

    def test_unevidenced_documents_are_honest(self) -> None:
        # The detector defaults a tokenless document to zero foreign load
        # with the flattering "pure_arabic" label — the corpus layer must
        # NOT treat that as evidence.
        report = corpus_loanwords(CANON)
        assert report.documents[3].word_count == 0
        assert report.documents[3].label == "pure_arabic"
        assert report.documents[4].word_count == 0
        assert report.documents[4].label == "pure_arabic"
        assert report.evidenced == 3  # only the token-bearing documents
        assert report.unevidenced == 2

    def test_digit_only_and_latin_only_documents_are_measured(self) -> None:
        # Engine-native evidence gate: digit and Latin tokens genuinely
        # enter the detector, so these are real measurements.
        for corpus in (DIGIT_CORPUS, LATIN_CORPUS):
            report = corpus_loanwords(corpus)
            assert report.evidenced == 1
            assert report.unevidenced == 0
        assert corpus_loanwords(DIGIT_CORPUS).documents[0].foreign_density == 0.0  # a real zero reading
        assert corpus_loanwords(LATIN_CORPUS).documents[0].latin_ratio == 1.0  # a real full reading

    def test_mixed_arabic_latin_document_is_measured(self) -> None:
        report = corpus_loanwords(MIXED_CORPUS)
        assert report.evidenced == 1
        assert report.unevidenced == 0
        assert report.documents[0].loanword_count == 1
        assert report.documents[0].latin_count == 1

    def test_thresholds_shared_constant_identity(self) -> None:
        from aranorm.analysis.filler_corpus import CLEAN_CORPUS_THRESHOLD as FILLER_CLEAN
        from aranorm.analysis.loanword_corpus import CLEAN_CORPUS_THRESHOLD as LOAN_CLEAN
        from aranorm.analysis.spelling_corpus import CLEAN_CORPUS_THRESHOLD as SPELLING_CLEAN
        from aranorm.utils.constants import CLEAN_CORPUS_THRESHOLD as CONSTANTS_CLEAN

        assert SPELLING_CLEAN is CLEAN_CORPUS_THRESHOLD
        assert FILLER_CLEAN is CLEAN_CORPUS_THRESHOLD
        assert LOAN_CLEAN is CLEAN_CORPUS_THRESHOLD
        assert CONSTANTS_CLEAN is CLEAN_CORPUS_THRESHOLD


class TestCorpusLoanwordsContracts:
    def test_empty_corpus(self) -> None:
        report = corpus_loanwords([])
        assert report.texts_count == 0
        assert report.documents == []
        assert report.evidenced == 0
        assert report.unevidenced == 0
        assert report.total_words == 0
        assert report.total_loanwords == 0
        assert report.total_latin == 0
        assert report.foreign_load == 0.0
        assert report.mean_loanword_ratio == 0.0
        assert report.loanword_ratio_std == 0.0
        assert report.mean_latin_ratio == 0.0
        assert report.latin_ratio_std == 0.0
        assert report.mean_foreign_density == 0.0
        assert report.foreign_density_std == 0.0
        assert report.most_foreign is None
        assert report.purest is None
        assert report.dominant_loanwords == []
        assert report.dominant_latin == []
        assert report.label_distribution == {}
        assert report.recommendations == []
        assert report.summary() == "Empty corpus."

    def test_generator_input(self) -> None:
        report = corpus_loanwords(t for t in CANON[:2])
        assert report.texts_count == 2
        assert report.evidenced == 2

    def test_single_document(self) -> None:
        report = corpus_loanwords(["اتصل بي على التليفون فقط"])
        assert report.texts_count == 1
        assert report.evidenced == 1
        assert report.most_foreign == report.purest == 0
        assert report.foreign_load == 0.2
        # No multi-document routing rule applies to a single document.
        assert report.recommendations == []

    def test_bare_str_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            corpus_loanwords("نص عربي مفرد")

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError) as excinfo:
            corpus_loanwords(["نص عربي", 42])
        assert "index 1" in str(excinfo.value)

    def test_analyzer_validation_message(self) -> None:
        with pytest.raises(InvalidTextError) as excinfo:
            LoanwordCorpusAnalyzer().analyze("نص مفرد")
        assert "iterable of str documents" in str(excinfo.value)


class TestCorpusLoanwordsSerialization:
    def test_json_roundtrip(self) -> None:
        report = corpus_loanwords(CANON)
        payload = json.loads(report.to_json())
        rebuilt = LoanwordCorpusReport(**{k: v for k, v in payload.items() if k != "documents"})
        rebuilt.documents = [
            LoanwordDoc(
                index=d["index"],
                loanword_spans=[LoanwordSpan(**s) for s in d["loanword_spans"]],
                latin_spans=[LoanwordSpan(**s) for s in d["latin_spans"]],
                loanword_count=d["loanword_count"],
                latin_count=d["latin_count"],
                loanword_ratio=d["loanword_ratio"],
                latin_ratio=d["latin_ratio"],
                foreign_density=d["foreign_density"],
                spans=[LoanwordSpan(**s) for s in d["spans"]],
                samples=d["samples"],
                word_count=d["word_count"],
                label=d["label"],
            )
            for d in payload["documents"]
        ]
        assert rebuilt.to_dict() == report.to_dict()

    def test_repeat_call_byte_identity(self) -> None:
        first = corpus_loanwords(CANON).to_json()
        second = corpus_loanwords(CANON).to_json()
        assert first == second

    def test_cross_process_byte_identity(self) -> None:
        code = (
            "import json; from aranorm import corpus_loanwords; "
            f"texts = json.loads({json.dumps(CANON)!r}); print(corpus_loanwords(texts).to_json())"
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


class TestCorpusLoanwordsCLI:
    def test_human_output_captured(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text(
            "\n".join(CANON[:3]) + "\n\n" + CANON[3] + "\n...\n",
            encoding="utf-8",
        )
        proc = _run_cli("loansreport", "-f", str(infile))
        assert proc.returncode == 0
        assert "Documents        : 4" in proc.stdout
        assert (
            "Foreign load     : 2 loan(s) + 2 Latin fragment(s) over 18 token(s) — foreign load 0.2222" in proc.stdout
        )
        assert "Mean densities   : loanword 0.1111 (spread 0.1571) / Latin 0.0952 (spread 0.1347)" in proc.stdout
        assert "Triage entry     : most foreign #0 / purest #1" in proc.stdout
        assert "Dominant loans   : ايميل, تليفون" in proc.stdout
        assert "Dominant Latin   : example.com, https" in proc.stdout
        assert "Labels           : pure_arabic=1, loanwords=1, mixed=1" in proc.stdout
        assert "Evidenced        : 3 + 1 without foreign-vocabulary evidence" in proc.stdout
        assert "  #0 — 2 loan(s) + 0 Latin fragment(s) over 6 token(s), loanwords: التليفون" in proc.stdout
        assert "  #3 — 0 loan(s) + 0 Latin fragment(s) over 0 token(s), pure_arabic: -" in proc.stdout
        assert "1 document(s) carry no foreign-vocabulary evidence" in proc.stdout
        assert (
            "Summary          : Loanwords: 4 text(s) — 3 with foreign-vocabulary evidence + 1 without; "
            "foreign load 0.2222; most foreign at index 0."
        ) in proc.stdout

    def test_json_output_and_texts_echo(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text("\n".join(CANON[:2]) + "\n", encoding="utf-8")
        proc = _run_cli("loansreport", "-f", str(infile), "--json")
        assert proc.returncode == 0
        payload = json.loads(proc.stdout)
        assert payload["texts"] == CANON[:2]
        surface = corpus_loanwords(CANON[:2]).to_dict()
        for key, value in surface.items():
            assert payload[key] == value

    def test_missing_file_exits_1(self, tmp_path) -> None:
        proc = _run_cli("loansreport", "-f", str(tmp_path / "missing.txt"))
        assert proc.returncode == 1
        assert "file not found" in proc.stderr

    def test_blank_lines_skipped(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text(CANON[0] + "\n\n\n" + CANON[1] + "\n", encoding="utf-8")
        proc = _run_cli("loansreport", "-f", str(infile))
        assert proc.returncode == 0
        assert "Documents        : 2" in proc.stdout

    def test_help_lists_loansreport(self) -> None:
        proc = _run_cli("--help")
        assert proc.returncode == 0
        assert "loansreport" in proc.stdout

    def test_command_help(self) -> None:
        proc = _run_cli("loansreport", "--help")
        assert proc.returncode == 0
        assert "--file" in proc.stdout

    def test_direct_main_routing(self, tmp_path, capsys) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text("\n".join(CANON[:2]) + "\n", encoding="utf-8")
        assert main(["loansreport", "-f", str(infile), "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["texts_count"] == 2


class TestCorpusLoanwordsCountPins:
    def test_exports_pin_341(self) -> None:
        # The 1.66.0 corpus-loanwords quartet (corpus_loanwords,
        # LoanwordCorpusAnalyzer, LoanwordCorpusReport, LoanwordDoc)
        # pushes the named surface from 337 to 341.
        assert len(aranorm.__all__) == 349
        assert len(set(aranorm.__all__)) == len(aranorm.__all__)
        for name in ("corpus_loanwords", "LoanwordCorpusAnalyzer", "LoanwordCorpusReport", "LoanwordDoc"):
            assert name in aranorm.__all__

    def test_analysis_namespace(self) -> None:
        from aranorm import analysis

        for name in (
            "CLEAN_CORPUS_THRESHOLD",
            "FOREIGN_DOC_THRESHOLD",
            "LOANWORD_LABEL_ORDER",
            "LOANWORD_REPORT_LIMIT",
            "LoanwordCorpusAnalyzer",
            "LoanwordCorpusReport",
            "LoanwordDoc",
            "analyze_corpus_loanwords",
        ):
            assert name in analysis.__all__
            assert hasattr(analysis, name)

    def test_engine_identity_across_namespaces(self) -> None:
        from aranorm import analysis

        assert analysis.analyze_corpus_loanwords is analyze_corpus_loanwords
        assert analysis.LoanwordCorpusAnalyzer is LoanwordCorpusAnalyzer
        assert analysis.LoanwordCorpusReport is LoanwordCorpusReport
        assert analysis.LoanwordDoc is LoanwordDoc

    def test_manifest_counts(self) -> None:
        manifest = aranorm.capabilities()
        assert manifest.counts["cli_commands"] == 84
        assert manifest.counts["public_exports"] == 349
        assert manifest.counts["one_shot_analysis_functions"] == 33
        assert manifest.counts["analysis_toolkit_names"] == 231

    def test_capabilities_json_has_corpus_loanwords(self, capsys: pytest.CaptureFixture) -> None:
        assert main(["capabilities", "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert "corpus_loanwords" in payload
        section = payload["corpus_loanwords"]
        assert section["functions"] == ["corpus_loanwords"]
        assert section["engines"] == ["LoanwordCorpusAnalyzer", "LoanwordAnalyzer"]
        assert section["deterministic"] is True
        assert "unevidenced" in section

    def test_engine_constants_exported(self) -> None:
        assert LOANWORD_REPORT_LIMIT == 10
        assert FOREIGN_DOC_THRESHOLD == 0.15
        assert CLEAN_CORPUS_THRESHOLD == 0.02
        assert LOANWORD_LABEL_ORDER == ("pure_arabic", "loanwords", "mixed")
