"""Tests for the one-call corpus quantification surface (since 1.69.0).

Every captured value below was executed against the real engine before
being locked here. The 1.69.0 headline contracts:

1. **Digit-run honesty (engine fix)** — the Western-digit extractor
   emits ONE span per digit run of any length: a year ``2023`` is one
   ``western_digits`` span, a serial ``123456`` is one span.  The old
   pattern chunked every run longer than three digits every three
   digits ("2023" -> "202" + "3"), corrupting offsets, counts and the
   density numerator.
2. **Zero drift** — the per-document verdicts inside the report agree
   field-for-field with ``numbers(t)`` for every document the extractor
   measures: the corpus engine runs the exact default ``NumericAnalyzer``
   and carries every measurement field (``NumericResult`` carries no
   echoed text, so the whole surface transfers — the offset-true
   numeric spans, the per-category counts, the ``digit_system_mix``
   signal, the per-document ``numeric_density`` and the
   ``word_count``).
3. **Engine-native evidence gate** — the extractor yields its zero
   defaults on blank documents (empty or whitespace-only) →
   ``unevidenced``; every non-blank document IS measured, so a
   ``number_count`` of zero is a real zero reading (a vague,
   number-free document), never a default.
4. **Corpus aggregates** — ``total_numbers`` over ``docs_with_numbers``,
   the mean/spread family over the documents with evidence, the
   length-weighted ``corpus_numeric_density`` over ``total_words``, the
   ``category_distribution`` ranked count-descending with
   lexicographic ties, the ``dominant_numbers`` table ranked by
   corpus-wide occurrence, the most-quantified / least-quantified
   triage with the earlier-index tie rule and deterministic
   recommendations.
"""

import json
import os
import subprocess
import sys

import pytest

import aranorm
from aranorm import (
    HEAVY_NUMBER_DOC_THRESHOLD,
    NUMBERS_REPORT_LIMIT,
    InvalidTextError,
    NumbersCorpusAnalyzer,
    NumbersCorpusReport,
    NumberDoc,
    corpus_numbers,
    numbers,
)
from aranorm.analysis.numeric_corpus import (
    NUMBER_CATEGORY_ORDER,
    analyze_corpus_numbers,
)

# Executed before locking (1.69.0): the four-document data-desk corpus.
DATA_CORPUS = [
    "في عام 2023 بلغ عدد السكان 10 ملايين بنسبة 25%.",
    "العلم نور والعمل ثمرة النجاح.",
    "بلغت الميزانية ٢٥٠ ألف ريال في ٢٠٢٤.",
    "",
]

# Executed before locking (1.69.0): numeral-system mix and a repeated figure.
MIXED_CORPUS = [
    "العدد 123 والعدد ٤٥٦ متساويان.",
    "بلغت الحصة 15% وبلغت التكلفة 15% من الميزانية.",
    "السعر 123 في السوق.",
]


class TestCapturedDataCorpus:
    def test_captured_counts(self) -> None:
        report = corpus_numbers(DATA_CORPUS)
        assert report.texts_count == 4
        assert (report.evidenced, report.unevidenced) == (3, 1)
        assert report.total_numbers == 7
        assert report.docs_with_numbers == 2

    def test_captured_mean_and_spread(self) -> None:
        report = corpus_numbers(DATA_CORPUS)
        assert report.mean_number_count == 2.3333
        assert report.number_count_std == 2.0548

    def test_captured_density(self) -> None:
        report = corpus_numbers(DATA_CORPUS)
        assert report.total_words == 17
        assert report.corpus_numeric_density == 0.4118

    def test_captured_categories(self) -> None:
        report = corpus_numbers(DATA_CORPUS)
        assert report.category_distribution == {
            "western_digits": 3,
            "arabic_indic_digits": 2,
            "written": 2,
            "currency": 1,
            "percentage": 1,
        }

    def test_captured_dominant_numbers(self) -> None:
        report = corpus_numbers(DATA_CORPUS)
        assert report.dominant_numbers == [
            {"text": "10", "occurrences": 1},
            {"text": "2023", "occurrences": 1},
            {"text": "25", "occurrences": 1},
            {"text": "25%", "occurrences": 1},
            {"text": "ألف ريال", "occurrences": 1},
            {"text": "٢٠٢٤", "occurrences": 1},
            {"text": "٢٥٠", "occurrences": 1},
        ]

    def test_captured_triage(self) -> None:
        report = corpus_numbers(DATA_CORPUS)
        assert report.most_quantified == 0
        assert report.least_quantified == 1

    def test_captured_recommendations(self) -> None:
        report = corpus_numbers(DATA_CORPUS)
        assert report.recommendations == [
            "1 document(s) carry no number evidence — review them individually with numbers().",
            "Document at index 0 is the most quantified (5 number(s)) — route it to the "
            "fact-check / data review first: its numeric spans carry the offsets.",
            "The corpus leans on western_digits expressions (3 occurrence(s)) — route the "
            "numeric audit there first.",
        ]

    def test_captured_summary(self) -> None:
        assert corpus_numbers(DATA_CORPUS).summary() == (
            "Numbers: 4 text(s) — 3 with number evidence + 1 without; "
            "7 number(s) over 2 document(s); corpus density 0.4118; most quantified at index 0."
        )

    def test_captured_document_verdicts(self) -> None:
        report = corpus_numbers(DATA_CORPUS)
        first, vague, arabic_doc, blank = report.documents
        assert (first.number_count, first.western_count, first.written_count, first.percentage_count) == (5, 3, 2, 1)
        assert (round(first.numeric_density, 4), first.word_count) == (0.7143, 7)
        assert first.headline() == "2023"
        assert first.quantified() is True
        # The proverb document IS measured — zero is a real zero reading.
        assert (vague.number_count, vague.numeric_density) == (0, 0.0)
        assert vague.quantified() is False
        assert vague.headline() == "-"
        assert (arabic_doc.number_count, arabic_doc.arabic_indic_count, arabic_doc.currency_count) == (2, 2, 1)
        assert arabic_doc.headline() == "٢٥٠"
        assert (blank.number_count, blank.word_count) == (0, 0)

    def test_captured_span_offsets_source_true(self) -> None:
        report = corpus_numbers(DATA_CORPUS)
        doc = report.documents[0]
        text = DATA_CORPUS[0]
        assert doc.spans, "the quantified document carries numeric spans"
        for span in doc.spans:
            assert text[span.start : span.end] == span.text


class TestCapturedMixedNumeralCorpus:
    def test_captured_mixed_systems(self) -> None:
        report = corpus_numbers(MIXED_CORPUS)
        assert [(doc.index, doc.number_count, doc.digit_system_mix) for doc in report.documents] == [
            (0, 2, True),
            (1, 2, False),
            (2, 1, False),
        ]

    def test_captured_mixed_recommendation(self) -> None:
        report = corpus_numbers(MIXED_CORPUS)
        assert (
            "1 document(s) mix Western and Arabic-Indic digits — route them "
            "to a numeral-system normalization pass before publication."
        ) in report.recommendations

    def test_captured_repeated_figure_recommendation(self) -> None:
        report = corpus_numbers(MIXED_CORPUS)
        assert (
            "The expression '123' occurs 2 time(s) across the corpus — if it is a fixed "
            "figure, decide an editorial policy before re-ingesting."
        ) in report.recommendations

    def test_captured_dominant_order(self) -> None:
        report = corpus_numbers(MIXED_CORPUS)
        assert report.dominant_numbers == [
            {"text": "123", "occurrences": 2},
            {"text": "15", "occurrences": 2},
            {"text": "15%", "occurrences": 2},
            {"text": "٤٥٦", "occurrences": 1},
        ]

    def test_captured_mixed_summary(self) -> None:
        assert corpus_numbers(MIXED_CORPUS).summary() == (
            "Numbers: 3 text(s) — 3 with number evidence + 0 without; "
            "5 number(s) over 3 document(s); corpus density 0.4167; most quantified at index 0."
        )


class TestZeroDrift:
    def test_document_fields_agree_with_numbers(self) -> None:
        report = corpus_numbers(DATA_CORPUS + MIXED_CORPUS)
        for doc in report.documents:
            source = (DATA_CORPUS + MIXED_CORPUS)[doc.index]
            single = numbers(source)
            assert doc.number_count == single.western_count + single.arabic_indic_count + single.written_count
            assert doc.western_count == single.western_count
            assert doc.arabic_indic_count == single.arabic_indic_count
            assert doc.written_count == single.written_count
            assert doc.percentage_count == single.percentage_count
            assert doc.currency_count == single.currency_count
            assert doc.time_count == single.time_count
            assert doc.ordinal_count == single.ordinal_count
            assert doc.digit_system_mix == single.digit_system_mix
            # The doc carries the engine's raw density; the JSON view
            # rounds it for display.
            assert doc.numeric_density == single.numeric_density
            assert doc.word_count == single.word_count
            assert len(doc.spans) == len(single.spans)
            for carried, engine_span in zip(doc.spans, single.spans):
                assert carried.text == engine_span.text
                assert carried.start == engine_span.start
                assert carried.end == engine_span.end
                assert carried.category == engine_span.category

    def test_analyzer_identity(self) -> None:
        assert isinstance(NumbersCorpusAnalyzer().analyze(DATA_CORPUS), NumbersCorpusReport)

    def test_thin_wrapper_identity(self) -> None:
        assert analyze_corpus_numbers(DATA_CORPUS).to_dict() == corpus_numbers(DATA_CORPUS).to_dict()


class TestEvidenceGate:
    def test_captured_blank_corpus(self) -> None:
        report = corpus_numbers(["", "   ", ""])
        assert (report.texts_count, report.evidenced, report.unevidenced) == (3, 0, 3)
        assert report.total_numbers == 0
        assert report.most_quantified is None
        assert report.least_quantified is None
        assert report.summary() == "Numbers: 3 text(s) — 0 with number evidence + 3 without."
        assert report.recommendations == [
            "No number evidence in any document — the texts may be empty or whitespace-only; "
            "verify with numbers() on individual documents."
        ]

    def test_captured_zero_numbers_corpus(self) -> None:
        report = corpus_numbers(["العلم نور والعمل ثمرة النجاح.", "الصبر مفتاح الفرج."])
        assert report.evidenced == 2
        assert (report.total_numbers, report.docs_with_numbers) == (0, 0)
        assert report.corpus_numeric_density == 0.0
        # Identical zero counts make the two triage endpoints coincide
        # at the earlier index.
        assert (report.most_quantified, report.least_quantified) == (0, 0)
        assert report.recommendations == [
            "The corpus carries no numbers — a quantification-free collection confirmed; "
            "keep numbers() in the pipeline for future intakes."
        ]

    def test_punctuation_only_document_is_measured(self) -> None:
        report = corpus_numbers(["!!!!", "... ؟؟"])
        assert (report.evidenced, report.unevidenced) == (2, 0)
        assert [(doc.index, doc.number_count) for doc in report.documents] == [(0, 0), (1, 0)]

    def test_single_document_corpus(self) -> None:
        report = corpus_numbers(["بلغ التعداد 2023 و 2024 و 2025 و 2022."])
        assert (report.texts_count, report.evidenced, report.total_numbers) == (1, 1, 4)
        assert (report.most_quantified, report.least_quantified) == (0, 0)
        assert report.corpus_numeric_density == 0.8
        assert report.summary() == (
            "Numbers: 1 text(s) — 1 with number evidence + 0 without; "
            "4 number(s) over 1 document(s); corpus density 0.8000; most quantified at index 0."
        )


class TestDigitRunContract:
    """The 1.69.0 engine fix: ONE span per Western digit run."""

    def test_year_is_one_span(self) -> None:
        result = numbers("عام 2023 انتهى")
        assert [(sp.text, sp.start, sp.end, sp.category) for sp in result.spans] == [("2023", 4, 8, "western_digits")]
        assert result.western_count == 1

    def test_serial_is_one_span(self) -> None:
        result = numbers("الرقم 123456")
        assert [(sp.text, sp.start, sp.end) for sp in result.spans] == [("123456", 6, 12)]
        assert result.western_count == 1

    def test_two_runs_stay_two_spans(self) -> None:
        result = numbers("الأرقام 1234 و 5678")
        assert [(sp.text, sp.start, sp.end) for sp in result.spans] == [("1234", 8, 12), ("5678", 15, 19)]
        assert result.western_count == 2

    def test_grouping_and_decimal_untouched(self) -> None:
        result = numbers("السعر 1,234.56 ريال")
        assert [(sp.text, sp.start, sp.end, sp.category) for sp in result.spans if sp.category == "western_digits"] == [
            ("1,234.56", 6, 14, "western_digits")
        ]

    def test_long_run_offsets_source_true(self) -> None:
        text = "في عام 2023 بلغ 10 ملايين"
        result = numbers(text)
        assert all(text[sp.start : sp.end] == sp.text for sp in result.spans)

    def test_arabic_indic_long_run_untouched(self) -> None:
        result = numbers("الرقم ١٢٣٤٥٦")
        assert [(sp.text, sp.start, sp.end, sp.category) for sp in result.spans] == [
            ("١٢٣٤٥٦", 6, 12, "arabic_indic_digits")
        ]

    def test_density_counts_honest(self) -> None:
        # 4 digit tokens in a 5-word sentence → 0.8, not the inflated
        # 1.2 the chunking bug produced ("2023" counted twice).
        result = numbers("بلغ التعداد 2023 و 2024 و 2025 و 2022.")
        assert result.western_count == 4
        assert result.numeric_density == 0.8

    def test_corpus_surface_aggregates_honest_counts(self) -> None:
        report = corpus_numbers(["بلغ التعداد 2023 و 2024 و 2025 و 2022."])
        assert report.total_numbers == 4
        assert report.dominant_numbers == [
            {"text": "2022", "occurrences": 1},
            {"text": "2023", "occurrences": 1},
            {"text": "2024", "occurrences": 1},
            {"text": "2025", "occurrences": 1},
        ]


class TestTriageAndRecommendations:
    def test_captured_heavy_document_routing(self) -> None:
        report = corpus_numbers(DATA_CORPUS)
        assert report.most_quantified == 0
        assert report.documents[0].number_count >= HEAVY_NUMBER_DOC_THRESHOLD
        assert any("most quantified" in rec for rec in report.recommendations)

    def test_dominant_numbers_capped_and_deterministic(self) -> None:
        docs = [f"العدد {n} هنا." for n in range(1, 13)]
        report = corpus_numbers(docs)
        assert len(report.dominant_numbers) == NUMBERS_REPORT_LIMIT
        assert report.total_numbers == 12
        occurrences = [entry["occurrences"] for entry in report.dominant_numbers]
        assert occurrences == sorted(occurrences, reverse=True)
        # All twelve expressions tie at one occurrence; the cap keeps the
        # lexicographically earliest ten ('1' < '10' < '11' < '12' < '2' ...).
        assert [entry["text"] for entry in report.dominant_numbers] == [
            "1",
            "10",
            "11",
            "12",
            "2",
            "3",
            "4",
            "5",
            "6",
            "7",
        ]

    def test_recommendations_absent_for_single_document(self) -> None:
        assert corpus_numbers(["بلغ التعداد 2023 و 2024 و 2025 و 2022."]).recommendations == []


class TestValidation:
    def test_bare_string_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            corpus_numbers("نص واحد فقط")

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError) as excinfo:
            corpus_numbers(["نص صحيح", 42])
        assert "index 1" in str(excinfo.value)

    def test_analyzer_bare_string_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            NumbersCorpusAnalyzer().analyze("نص واحد فقط")


class TestEmptyAndSerialization:
    def test_empty_corpus(self) -> None:
        report = corpus_numbers([])
        assert report.texts_count == 0
        assert report.evidenced == 0
        assert report.most_quantified is None
        assert report.documents == []
        assert report.summary() == "Empty corpus."
        assert report.to_dict()["documents"] == []

    def test_generator_input(self) -> None:
        report = corpus_numbers(doc for doc in DATA_CORPUS[:2])
        assert report.texts_count == 2
        assert report.evidenced == 2

    def test_to_dict_json_roundtrip(self) -> None:
        payload = json.loads(corpus_numbers(DATA_CORPUS).to_json())
        assert payload["texts_count"] == 4
        assert payload["total_numbers"] == 7
        assert payload["corpus_numeric_density"] == 0.4118
        assert payload["category_distribution"]["western_digits"] == 3

    def test_byte_identical_json_across_hash_seeds(self) -> None:
        code = "from aranorm import corpus_numbers; " f"print(corpus_numbers({DATA_CORPUS!r}).to_json())"
        outs = []
        for seed in ("0", "1", "12345"):
            env = dict(os.environ, PYTHONHASHSEED=seed)
            outs.append(subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env).stdout)
        assert outs[0] == outs[1] == outs[2]

    def test_cli_numbersreport_json(self, capsys) -> None:
        from aranorm.cli import main

        import tempfile

        # The CLI contract skips blank lines, so this test uses the
        # three evidenced documents only.
        cli_corpus = DATA_CORPUS[:3]
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as fh:
            fh.write("\n".join(cli_corpus) + "\n")
            path = fh.name
        try:
            assert main(["numbersreport", "-f", path, "--json"]) == 0
            payload = json.loads(capsys.readouterr().out)
            assert payload["texts_count"] == 3
            assert payload["total_numbers"] == 7
            assert payload["texts"] == cli_corpus
            assert payload["most_quantified"] == 0
            assert payload["corpus_numeric_density"] == 0.4118
        finally:
            os.unlink(path)

    def test_cli_numbersreport_human_output(self, capsys) -> None:
        from aranorm.cli import main

        import tempfile

        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as fh:
            fh.write(DATA_CORPUS[0] + "\n" + DATA_CORPUS[1] + "\n")
            path = fh.name
        try:
            assert main(["numbersreport", "-f", path]) == 0
            out = capsys.readouterr().out
            assert "Number load" in out
            assert "Corpus density" in out
            assert "most quantified #0" in out
            assert "Summary" in out
        finally:
            os.unlink(path)


class TestSurfaceWiring:
    def test_exported_names(self) -> None:
        for name in (
            "corpus_numbers",
            "NumbersCorpusAnalyzer",
            "NumbersCorpusReport",
            "NumberDoc",
            "NUMBERS_REPORT_LIMIT",
            "HEAVY_NUMBER_DOC_THRESHOLD",
        ):
            assert hasattr(aranorm, name), name
            assert name in aranorm.__all__, name

    def test_report_type(self) -> None:
        assert isinstance(corpus_numbers(DATA_CORPUS), NumbersCorpusReport)
        assert isinstance(corpus_numbers(DATA_CORPUS).documents[0], NumberDoc)

    def test_category_order_constant(self) -> None:
        assert NUMBER_CATEGORY_ORDER == (
            "western_digits",
            "arabic_indic_digits",
            "written",
            "percentage",
            "currency",
            "time_expression",
            "ordinal",
        )

    def test_capability_manifest_section(self) -> None:
        payload = aranorm.capabilities().to_dict()
        section = payload["corpus_numbers"]
        assert section["functions"] == ["corpus_numbers"]
        assert section["engines"] == ["NumbersCorpusAnalyzer", "NumericAnalyzer"]
        assert section["deterministic"] is True
        assert manifest_counts_ok(payload)

    def test_constants_shared(self) -> None:
        from aranorm.utils.constants import CLEAN_CORPUS_THRESHOLD

        assert CLEAN_CORPUS_THRESHOLD == 0.02


def manifest_counts_ok(payload: dict) -> bool:
    counts = payload["counts"]
    assert counts["public_exports"] == 377
    assert counts["cli_commands"] == 89
    assert counts["analysis_toolkit_names"] == 262
    return True
