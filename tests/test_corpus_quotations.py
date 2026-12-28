"""Tests for the one-call corpus quotation surface (since 1.72.0).

Every captured value below was executed against the real engine before
being locked here. The 1.72.0 headline contracts:

1. **Zero drift** — the per-document verdicts inside the report agree
   field-for-field with ``quotation(t)`` for every document the engine
   measures: the corpus engine runs the exact quotation engine behind
   the ``quotation()`` one-shot and carries every measurement field
   (the per-document ``quotation_ratio``, ``label``, ``quotation_types``,
   ``partial_count`` and ``word_count``, plus the compact ``span_texts``
   evidence list carrying the quoted environment texts verbatim and the
   ``quoted_words`` count behind the ratio).  The offset-true span
   table (character offsets and category) stays on the single-text
   surface (``quotation(t).spans``).
2. **Engine-native evidence gate** — the engine yields its zero
   defaults on blank documents (empty or whitespace-only) →
   ``unevidenced``; every non-blank document IS measured, so a
   ``quotation_ratio`` of ``0.0`` is a real zero reading (plain prose),
   never a default.  A punctuation-only document is measured too (no
   words, hence a real zero reading on every indicator).
3. **Corpus aggregates** — ``total_spans`` over ``docs_with_quotes``,
   the honest ``total_partial_count`` / ``docs_with_partial``
   unclosed-mark audit, the mean-ratio/spread family over the documents
   with evidence, the aggregated ``label_distribution`` ranked
   count-descending with lexicographic ties, the ``dominant_conventions``
   table ranked by corpus-wide occurrence, the ``dominant_quotes``
   recycled-citation table, the most-quoted / least-quoted triage with
   the earlier-index tie rule, the quote-heavy document count on the
   engine's own label, and deterministic recommendations.
"""

import json
import os
import subprocess
import sys

import pytest

import aranorm
from aranorm import (
    QUOTATION_REPORT_LIMIT,
    QUOTATION_ROUTING_RATIO,
    InvalidTextError,
    QuotationCorpusAnalyzer,
    QuotationCorpusReport,
    QuotationDoc,
    corpus_quotations,
    quotation,
)
from aranorm.analysis.quotation_corpus import analyze_corpus_quotations

# Executed before locking (1.72.0): the four-document press-desk corpus.
DATA_CORPUS = [
    "قال المدير: «سنحقق النمو المستهدف هذا العام» أمام المجلس.",
    'صرح المتحدث: "العمل ركيزة التقدم" في المؤتمر.',
    "العلم نور والعمل ثمرة النجاح.",
    "",
]

# Executed before locking (1.72.0): a corpus with a recycled quotation.
RECUR_CORPUS = [
    "أكد الوزير: «العلم نور» في كلمته.",
    "كما قال الرئيس: «العلم نور» في مقابلة أخرى.",
    "ذهب الرجل إلى السوق صباحاً واشترى الخضار.",
]

# Executed before locking (1.72.0): a corpus with an unclosed quotation.
PARTIAL_CORPUS = [
    "قال المتحدث: «سنبدأ المشروع الأسبوع القادم ثم انقطع الخبر.",
    "الجو صافٍ والسماء صرحاء اليوم.",
]

# Executed before locking (1.72.0): a quote-free prose corpus.
FLAT_CORPUS = [
    "ذهب الرجل إلى السوق صباحاً واشترى الخضار للحاجات المنزلية الأسبوعية ثم عاد إلى منزله مباشرة.",
    "قرأت المقال الطويل عن التغيرات المناخية في المنطقة الشمالية خلال العقود الثلاثة الماضية بتعمق شديد.",
]

# Executed before locking (1.72.0): eleven distinct-quote documents for the cap.
QUOTE_CORPUS = [
    "قال الأول: «الحرف أمانة» في الورشة.",
    'قال الثاني: "الوقت بركة" في الاجتماع.',
    "قال الثالث: 'الصبر مفتاح الفرج' في الدرس.",
    "قال الرابع: «الماء أصل الحياة» في المؤتمر.",
    'قال الخامس: "الأرض مزرعة" في المقابلة.',
    "قال السادس: 'الخبز رزق' في السوق.",
    "قال السابع: «الهواء مسؤولية» في المدرسة.",
    'قال الثامن: "الشمس موعد" في الرحلة.',
    "قال التاسع: 'النجوم دليل' في الليل.",
    "قال العاشر: «الكتاب صديق» في المكتبة.",
    'قال الحادي عشر: "البحر ذخيرة" في الميناء.',
]


class TestCapturedDataCorpus:
    def test_captured_counts(self) -> None:
        report = corpus_quotations(DATA_CORPUS)
        assert report.texts_count == 4
        assert (report.evidenced, report.unevidenced) == (3, 1)
        assert report.total_spans == 2
        assert report.docs_with_quotes == 2

    def test_captured_mean_and_spread(self) -> None:
        report = corpus_quotations(DATA_CORPUS)
        assert report.mean_quotation_ratio == 0.328
        assert report.quotation_ratio_std == 0.2377

    def test_captured_labels(self) -> None:
        report = corpus_quotations(DATA_CORPUS)
        assert report.label_distribution == {"partially_quoted": 1, "plain": 1, "quoted": 1}

    def test_captured_dominant_conventions(self) -> None:
        report = corpus_quotations(DATA_CORPUS)
        assert report.dominant_conventions == [
            {"convention": "angle_quotes", "occurrences": 1},
            {"convention": "standard_quotes", "occurrences": 1},
        ]

    def test_captured_dominant_quotes(self) -> None:
        report = corpus_quotations(DATA_CORPUS)
        assert report.dominant_quotes == [
            {"quote": '"العمل ركيزة التقدم"', "occurrences": 1, "documents": 1},
            {"quote": "«سنحقق النمو المستهدف هذا العام»", "occurrences": 1, "documents": 1},
        ]

    def test_captured_triage(self) -> None:
        report = corpus_quotations(DATA_CORPUS)
        assert report.most_quoted == 0
        assert report.least_quoted == 2
        assert report.quoted_docs == 1

    def test_captured_recommendations(self) -> None:
        report = corpus_quotations(DATA_CORPUS)
        assert report.recommendations == [
            "1 document(s) carry no quotation evidence — review them individually with quotation().",
            "Document at index 0 is the most quoted (quotation ratio 0.5556, 1 quotation environment(s)) — "
            "route it to the dialogue / sourcing review first: verify its spans with quotation().",
        ]

    def test_captured_summary(self) -> None:
        assert corpus_quotations(DATA_CORPUS).summary() == (
            "Quotations: 4 text(s) — 3 with quotation evidence + 1 without; "
            "2 quotation environment(s) over 2 document(s); mean ratio 0.3280; "
            "most quoted at index 0."
        )

    def test_captured_document_verdicts(self) -> None:
        report = corpus_quotations(DATA_CORPUS)
        angle_doc, standard_doc, proverb, blank = report.documents
        assert (angle_doc.quotation_ratio, angle_doc.label) == (0.5555555555555556, "quoted")
        assert angle_doc.quotation_types == {"angle_quotes": 1}
        assert angle_doc.span_texts == ["«سنحقق النمو المستهدف هذا العام»"]
        assert (angle_doc.partial_count, angle_doc.word_count, angle_doc.quoted_words) == (0, 9, 5)
        assert angle_doc.headline() == "«سنحقق النمو المستهدف هذا العام»"
        assert angle_doc.carries_quotes() is True
        assert angle_doc.is_reportage() is True
        # The standard-quote document IS measured — partially_quoted on
        # its own ratio.
        assert (standard_doc.quotation_ratio, standard_doc.label) == (0.42857142857142855, "partially_quoted")
        assert (standard_doc.quoted_words, standard_doc.word_count) == (3, 7)
        assert standard_doc.is_reportage() is False
        assert proverb.label == "plain"
        assert (proverb.quotation_ratio, proverb.word_count) == (0.0, 5)
        assert proverb.carries_quotes() is False
        assert proverb.headline() == "-"
        assert (blank.quotation_ratio, blank.word_count) == (0.0, 0)


class TestCapturedRecurCorpus:
    def test_captured_counts(self) -> None:
        report = corpus_quotations(RECUR_CORPUS)
        assert (report.total_spans, report.docs_with_quotes) == (2, 2)
        assert (report.mean_quotation_ratio, report.quotation_ratio_std) == (0.1944, 0.1416)
        assert report.label_distribution == {"partially_quoted": 2, "plain": 1}

    def test_captured_dominant_order(self) -> None:
        report = corpus_quotations(RECUR_CORPUS)
        assert report.dominant_conventions == [{"convention": "angle_quotes", "occurrences": 2}]
        assert report.dominant_quotes == [{"quote": "«العلم نور»", "occurrences": 2, "documents": 2}]

    def test_captured_triage(self) -> None:
        report = corpus_quotations(RECUR_CORPUS)
        assert (report.most_quoted, report.least_quoted) == (0, 2)
        assert report.quoted_docs == 0

    def test_captured_recurring_quote_recommendation(self) -> None:
        report = corpus_quotations(RECUR_CORPUS)
        assert (
            "The quote '«العلم نور»' recurs 2 time(s) across the corpus — if it is a "
            "recycled citation, decide an editorial policy before re-ingesting."
        ) in report.recommendations

    def test_captured_summary(self) -> None:
        assert corpus_quotations(RECUR_CORPUS).summary() == (
            "Quotations: 3 text(s) — 3 with quotation evidence + 0 without; "
            "2 quotation environment(s) over 2 document(s); mean ratio 0.1944; "
            "most quoted at index 0."
        )


class TestCapturedPartialAndFlat:
    def test_captured_partial_corpus(self) -> None:
        report = corpus_quotations(PARTIAL_CORPUS)
        assert (report.evidenced, report.unevidenced) == (2, 0)
        assert (report.total_spans, report.docs_with_quotes) == (0, 0)
        assert (report.docs_with_partial, report.total_partial_count) == (1, 1)
        assert report.label_distribution == {"partially_quoted": 1, "plain": 1}
        assert (report.most_quoted, report.least_quoted) == (0, 0)
        assert report.recommendations == [
            "1 document(s) carry 1 unclosed quotation mark(s) — review them individually "
            "with quotation() to locate the unclosed environments.",
            "The corpus carries no quotation environments — a quote-free collection confirmed; keep "
            "quotation() in the pipeline for future intakes.",
        ]
        assert report.summary() == (
            "Quotations: 2 text(s) — 2 with quotation evidence + 0 without; "
            "0 quotation environment(s) over 0 document(s); mean ratio 0.0000; "
            "most quoted at index 0."
        )

    def test_captured_flat_corpus(self) -> None:
        report = corpus_quotations(FLAT_CORPUS)
        assert (report.evidenced, report.unevidenced) == (2, 0)
        assert (report.total_spans, report.docs_with_quotes, report.quoted_docs) == (0, 0, 0)
        assert (report.mean_quotation_ratio, report.quotation_ratio_std) == (0.0, 0.0)
        assert report.label_distribution == {"plain": 2}
        assert report.dominant_conventions == []
        assert report.dominant_quotes == []
        assert (report.most_quoted, report.least_quoted) == (0, 0)
        assert report.recommendations == [
            "The corpus carries no quotation environments — a quote-free collection confirmed; keep "
            "quotation() in the pipeline for future intakes."
        ]


class TestZeroDrift:
    def test_document_fields_agree_with_quotation(self) -> None:
        report = corpus_quotations(DATA_CORPUS + RECUR_CORPUS + PARTIAL_CORPUS + FLAT_CORPUS + QUOTE_CORPUS)
        for doc in report.documents:
            source = (DATA_CORPUS + RECUR_CORPUS + PARTIAL_CORPUS + FLAT_CORPUS + QUOTE_CORPUS)[doc.index]
            single = quotation(source)
            assert doc.quotation_ratio == single.quotation_ratio
            assert doc.label == single.label
            assert doc.quotation_types == single.quotation_types
            assert doc.partial_count == single.partial_count
            assert doc.word_count == single.word_count
            assert doc.span_texts == [span.text for span in single.spans]

    def test_analyzer_identity(self) -> None:
        assert isinstance(QuotationCorpusAnalyzer().analyze(DATA_CORPUS), QuotationCorpusReport)

    def test_thin_wrapper_identity(self) -> None:
        assert analyze_corpus_quotations(DATA_CORPUS).to_dict() == corpus_quotations(DATA_CORPUS).to_dict()


class TestEvidenceGate:
    def test_captured_blank_corpus(self) -> None:
        report = corpus_quotations(["", "   ", ""])
        assert (report.texts_count, report.evidenced, report.unevidenced) == (3, 0, 3)
        assert report.total_spans == 0
        assert report.most_quoted is None
        assert report.least_quoted is None
        assert report.summary() == "Quotations: 3 text(s) — 0 with quotation evidence + 3 without."
        assert report.recommendations == [
            "No quotation evidence in any document — the texts may be empty or whitespace-only; "
            "verify with quotation() on individual documents."
        ]

    def test_punctuation_only_document_is_measured(self) -> None:
        report = corpus_quotations(["!!!!", "... ؟؟"])
        assert (report.evidenced, report.unevidenced) == (2, 0)
        assert [(doc.index, doc.quotation_ratio, doc.word_count) for doc in report.documents] == [
            (0, 0.0, 0),
            (1, 0.0, 0),
        ]
        assert (report.most_quoted, report.least_quoted) == (0, 0)
        assert report.recommendations == [
            "The corpus carries no quotation environments — a quote-free collection confirmed; keep "
            "quotation() in the pipeline for future intakes."
        ]

    def test_single_document_corpus(self) -> None:
        report = corpus_quotations(["قال المدير: «سنحقق النمو المستهدف هذا العام» أمام المجلس."])
        assert (report.texts_count, report.evidenced, report.total_spans) == (1, 1, 1)
        assert (report.most_quoted, report.least_quoted) == (0, 0)
        assert report.mean_quotation_ratio == 0.5556
        assert report.recommendations == []
        assert report.summary() == (
            "Quotations: 1 text(s) — 1 with quotation evidence + 0 without; "
            "1 quotation environment(s) over 1 document(s); mean ratio 0.5556; "
            "most quoted at index 0."
        )


class TestDominantQuotesContract:
    def test_dominant_quotes_capped_and_deterministic(self) -> None:
        report = corpus_quotations(QUOTE_CORPUS)
        assert report.total_spans == 11
        assert len(report.dominant_quotes) == QUOTATION_REPORT_LIMIT
        occurrences = [entry["occurrences"] for entry in report.dominant_quotes]
        assert occurrences == sorted(occurrences, reverse=True)
        # Ties resolve to the lexicographically earlier passage — the
        # eleven distinct quotes compete on identical occurrence counts,
        # so the cap keeps the lexicographically first ten.
        assert [entry["quote"] for entry in report.dominant_quotes] == [
            '"الأرض مزرعة"',
            '"البحر ذخيرة"',
            '"الشمس موعد"',
            '"الوقت بركة"',
            "'الخبز رزق'",
            "'الصبر مفتاح الفرج'",
            "'النجوم دليل'",
            "«الحرف أمانة»",
            "«الكتاب صديق»",
            "«الماء أصل الحياة»",
        ]

    def test_dominant_conventions_ranked(self) -> None:
        report = corpus_quotations(QUOTE_CORPUS)
        assert report.dominant_conventions == [
            {"convention": "angle_quotes", "occurrences": 4},
            {"convention": "standard_quotes", "occurrences": 4},
            {"convention": "single_quotes", "occurrences": 3},
        ]

    def test_label_distribution_drops_zero_and_ranks(self) -> None:
        report = corpus_quotations(DATA_CORPUS)
        counts = list(report.label_distribution.values())
        assert counts == sorted(counts, reverse=True)
        assert all(count > 0 for count in counts)


class TestValidation:
    def test_bare_string_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            corpus_quotations("نص واحد فقط")

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError) as excinfo:
            corpus_quotations(["نص صحيح", 42])
        assert "index 1" in str(excinfo.value)

    def test_analyzer_bare_string_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            QuotationCorpusAnalyzer().analyze("نص واحد فقط")


class TestEmptyAndSerialization:
    def test_empty_corpus(self) -> None:
        report = corpus_quotations([])
        assert report.texts_count == 0
        assert report.evidenced == 0
        assert report.most_quoted is None
        assert report.documents == []
        assert report.summary() == "Empty corpus."
        assert report.to_dict()["documents"] == []

    def test_generator_input(self) -> None:
        report = corpus_quotations(doc for doc in DATA_CORPUS[:2])
        assert report.texts_count == 2
        assert report.evidenced == 2

    def test_to_dict_json_roundtrip(self) -> None:
        payload = json.loads(corpus_quotations(DATA_CORPUS).to_json())
        assert payload["texts_count"] == 4
        assert payload["total_spans"] == 2
        assert payload["mean_quotation_ratio"] == 0.328
        assert payload["label_distribution"]["plain"] == 1
        assert payload["dominant_conventions"] == [
            {"convention": "angle_quotes", "occurrences": 1},
            {"convention": "standard_quotes", "occurrences": 1},
        ]

    def test_byte_identical_json_across_hash_seeds(self) -> None:
        code = "from aranorm import corpus_quotations; " f"print(corpus_quotations({DATA_CORPUS!r}).to_json())"
        outs = []
        for seed in ("0", "1", "12345"):
            env = dict(os.environ, PYTHONHASHSEED=seed)
            outs.append(subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env).stdout)
        assert outs[0] == outs[1] == outs[2]

    def test_cli_quotreport_json(self, capsys) -> None:
        from aranorm.cli import main

        import tempfile

        # The CLI contract skips blank lines, so this test uses the
        # three evidenced documents only.
        cli_corpus = DATA_CORPUS[:3]
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as fh:
            fh.write("\n".join(cli_corpus) + "\n")
            path = fh.name
        try:
            assert main(["quotreport", "-f", path, "--json"]) == 0
            payload = json.loads(capsys.readouterr().out)
            assert payload["texts_count"] == 3
            assert payload["total_spans"] == 2
            assert payload["texts"] == cli_corpus
            assert payload["most_quoted"] == 0
            assert payload["mean_quotation_ratio"] == 0.328
        finally:
            os.unlink(path)

    def test_cli_quotreport_human_output(self, capsys) -> None:
        from aranorm.cli import main

        import tempfile

        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as fh:
            fh.write(DATA_CORPUS[0] + "\n" + DATA_CORPUS[1] + "\n")
            path = fh.name
        try:
            assert main(["quotreport", "-f", path]) == 0
            out = capsys.readouterr().out
            assert "Quote load" in out
            assert "Label mix" in out
            assert "Conventions" in out
            assert "Recurring quotes" in out
            assert "most quoted #0" in out
            assert "Summary" in out
        finally:
            os.unlink(path)

    def test_cli_missing_file(self, capsys) -> None:
        from aranorm.cli import main

        assert main(["quotreport", "-f", "/nonexistent/path/file.txt"]) == 1
        err = capsys.readouterr().err
        assert "file not found" in err

    def test_cli_blank_line_only_file(self, capsys) -> None:
        from aranorm.cli import main

        import tempfile

        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as fh:
            fh.write("\n   \n\n")
            path = fh.name
        try:
            assert main(["quotreport", "-f", path]) == 1
            err = capsys.readouterr().err
            assert "need at least 1 document" in err
        finally:
            os.unlink(path)


class TestSurfaceWiring:
    def test_exported_names(self) -> None:
        for name in (
            "corpus_quotations",
            "QuotationCorpusAnalyzer",
            "QuotationCorpusReport",
            "QuotationDoc",
            "QUOTATION_REPORT_LIMIT",
            "QUOTATION_ROUTING_RATIO",
        ):
            assert hasattr(aranorm, name), name
            assert name in aranorm.__all__, name

    def test_report_type(self) -> None:
        assert isinstance(corpus_quotations(DATA_CORPUS), QuotationCorpusReport)
        assert isinstance(corpus_quotations(DATA_CORPUS).documents[0], QuotationDoc)

    def test_capability_manifest_section(self) -> None:
        payload = aranorm.capabilities().to_dict()
        section = payload["corpus_quotations"]
        assert section["functions"] == ["corpus_quotations"]
        assert section["engines"] == ["QuotationCorpusAnalyzer", "QuotationAnalyzer"]
        assert section["deterministic"] is True
        assert manifest_counts_ok(payload)

    def test_constants(self) -> None:
        assert QUOTATION_REPORT_LIMIT == 10
        assert QUOTATION_ROUTING_RATIO == 0.5


def manifest_counts_ok(payload: dict) -> bool:
    counts = payload["counts"]
    assert counts["public_exports"] == 383
    assert counts["cli_commands"] == 90
    assert counts["analysis_toolkit_names"] == 268
    return True
