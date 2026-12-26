"""Tests for the one-call corpus temporal-coverage surface (since 1.68.0).

Every captured value below was executed against the real engine before
being locked here. The 1.68.0 headline contracts:

1. **Zero drift** — the per-document verdicts inside the report agree
   field-for-field with ``dates(t)`` for every document the extractor
   measures: the corpus engine runs the exact default ``DateAnalyzer``
   and carries every measurement field (``DateResult`` carries no
   echoed text, so the whole surface transfers — the offset-true date
   records, the per-kind counts, the ``calendars`` view, the ``years``
   vocabulary, the ``iso_dates`` stream and the ``word_count``).
2. **Engine-native evidence gate** — the extractor short-circuits
   blank documents (empty or whitespace-only) → ``unevidenced``; every
   non-blank document IS measured, so a ``date_count`` of zero is a
   real zero reading (a date-free document), never a default.
3. **Corpus aggregates** — ``total_dates`` over ``docs_with_dates``,
   the mean/spread family over the documents with evidence, the
   ``calendar_distribution`` ranked count-descending with
   lexicographic ties, the ``dominant_years`` table ranked by
   corpus-wide occurrence with the corpus temporal window
   ``earliest_year`` / ``latest_year``, the most-dated / least-dated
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
    DateCorpusAnalyzer,
    DateCorpusReport,
    DateDoc,
    InvalidTextError,
    corpus_dates,
    dates,
)
from aranorm.analysis.date_corpus import (
    DATE_REPORT_LIMIT,
    HEAVY_DATE_DOC_THRESHOLD,
    analyze_corpus_dates,
)

# Executed before locking (1.68.0): the four-document newsroom corpus.
NEWSROOM_CORPUS = [
    "غادر يوم 15/3/2024 إلى الرياض، وعاد في 20 مارس 2024 بعد أسبوع.",
    "العلم نور والعمل ثمرة النجاح.",
    "بدايةً في 1445/9/10 هـ تُفتح التسجيلات، وتنتهي في 30 أبريل 2024.",
    "",
]


class TestCapturedNewsroomCorpus:
    def test_captured_counts(self) -> None:
        report = corpus_dates(NEWSROOM_CORPUS)
        assert report.texts_count == 4
        assert (report.evidenced, report.unevidenced) == (3, 1)
        assert (report.total_dates, report.docs_with_dates) == (4, 2)

    def test_captured_mean_and_spread(self) -> None:
        report = corpus_dates(NEWSROOM_CORPUS)
        assert report.mean_date_count == 1.3333
        assert report.date_count_std == 0.9428

    def test_captured_calendar_and_years(self) -> None:
        report = corpus_dates(NEWSROOM_CORPUS)
        assert report.calendar_distribution == {"gregorian": 2, "numeric": 2}
        assert report.dominant_years == [
            {"year": 2024, "occurrences": 3},
            {"year": 1445, "occurrences": 1},
        ]
        assert (report.earliest_year, report.latest_year) == (1445, 2024)

    def test_captured_triage_earlier_index_tie(self) -> None:
        # Documents 0 and 2 tie at two dates each → most_dated keeps the
        # earlier index; the zero-reading document is the least_dated.
        report = corpus_dates(NEWSROOM_CORPUS)
        assert report.most_dated == 0
        assert report.least_dated == 1

    def test_captured_recommendations(self) -> None:
        report = corpus_dates(NEWSROOM_CORPUS)
        assert report.recommendations == [
            "1 document(s) carry no date evidence — review them individually with dates().",
            "The corpus leans on gregorian dates (2 occurrence(s)) — route the calendar " "audit there first.",
            "Year 2024 appears 3 time(s) across the corpus — if the coverage is retrospective, "
            "decide a temporal-scope policy before re-ingesting.",
        ]

    def test_captured_summary(self) -> None:
        report = corpus_dates(NEWSROOM_CORPUS)
        assert report.summary() == (
            "Dates: 4 text(s) — 3 with date evidence + 1 without; 4 date(s) "
            "over 2 document(s); coverage window 1445–2024; most dated at index 0."
        )

    def test_captured_document_verdicts(self) -> None:
        report = corpus_dates(NEWSROOM_CORPUS)
        doc0 = report.documents[0]
        assert doc0.date_count == 2
        assert (doc0.hijri_count, doc0.gregorian_count, doc0.numeric_count) == (0, 1, 1)
        assert doc0.calendars == ["gregorian", "numeric"]
        assert doc0.years == [2024]
        assert doc0.iso_dates == ["2024-03-15", "2024-03-20"]
        assert doc0.headline() == "15/3/2024"
        assert report.documents[1].date_count == 0  # a real zero reading
        assert report.documents[1].headline() == "-"
        assert report.documents[2].date_count == 2
        assert report.documents[2].years == [1445, 2024]
        assert report.documents[3].date_count == 0

    def test_captured_span_offsets_source_true(self) -> None:
        text = NEWSROOM_CORPUS[0]
        doc0 = corpus_dates([text]).documents[0]
        assert (doc0.dates[0].start, doc0.dates[0].end) == (9, 18)
        assert (doc0.dates[1].start, doc0.dates[1].end) == (39, 51)
        for span in doc0.dates:
            assert text[span.start : span.end] == span.raw

    def test_captured_hijri_month_name_fires_hijri_kind(self) -> None:
        # The hijri kind fires on Hijri month names ("10 رمضان 1445هـ");
        # a bare numeric form with هـ stays numeric — the extractor's
        # own contract, carried verbatim.
        report = corpus_dates(["سافر في 10 رمضان 1445هـ إلى الرياض"])
        doc0 = report.documents[0]
        assert doc0.hijri_count == 1
        assert doc0.dates[0].kind == "hijri"
        assert report.calendar_distribution == {"hijri": 1}


class TestCapturedMixedCalendarCorpus:
    def test_captured_mixed_calendar_recommendation(self) -> None:
        report = corpus_dates(
            [
                "سافر في 10 رمضان 1445هـ وعاد في 20 مارس 2024",
                "العلم نور والعمل ثمرة النجاح.",
            ]
        )
        assert report.documents[0].mixed_calendar() is True
        assert report.calendar_distribution == {"gregorian": 1, "hijri": 1}
        assert report.recommendations[-1] == (
            "1 document(s) mix Hijri and Gregorian dates — verify the conversion alignment: "
            "the engine's gregorian_iso/hijri_iso fields carry a ±1-day tabular-conversion note."
        )


class TestZeroDrift:
    def test_document_fields_agree_with_dates(self) -> None:
        for text in NEWSROOM_CORPUS:
            single = dates(text)
            doc = corpus_dates([text]).documents[0]
            assert doc.date_count == single.date_count, text
            assert doc.hijri_count == single.hijri_count, text
            assert doc.gregorian_count == single.gregorian_count, text
            assert doc.numeric_count == single.numeric_count, text
            assert doc.calendars == single.calendars, text
            assert doc.years == single.years, text
            assert doc.iso_dates == single.iso_dates, text
            assert doc.word_count == single.word_count, text
            assert [s.to_dict() for s in doc.dates] == [s.to_dict() for s in single.dates], text

    def test_analyzer_identity(self) -> None:
        assert DateCorpusAnalyzer().analyze(NEWSROOM_CORPUS) == corpus_dates(NEWSROOM_CORPUS)

    def test_thin_wrapper_identity(self) -> None:
        assert analyze_corpus_dates(NEWSROOM_CORPUS) == corpus_dates(NEWSROOM_CORPUS)


class TestEvidenceGate:
    def test_captured_blank_corpus(self) -> None:
        report = corpus_dates(["", "   "])
        assert (report.evidenced, report.unevidenced) == (0, 2)
        assert report.total_dates == 0
        assert report.calendar_distribution == {}
        assert report.dominant_years == []
        assert report.earliest_year is None
        assert report.latest_year is None
        assert report.most_dated is None
        assert report.least_dated is None
        assert report.summary() == "Dates: 2 text(s) — 0 with date evidence + 2 without."
        assert report.recommendations == [
            "No date evidence in any document — the texts may be empty or whitespace-only; "
            "verify with dates() on individual documents."
        ]

    def test_captured_zero_dates_corpus(self) -> None:
        report = corpus_dates(["العلم نور والعمل ثمرة النجاح.", "المدرسة نظيفة والحديقة واسعة"])
        assert report.total_dates == 0
        assert report.evidenced == 2
        assert (report.earliest_year, report.latest_year) == (None, None)
        assert report.recommendations == [
            "The corpus carries no calendar dates — a date-free collection confirmed; keep "
            "dates() in the pipeline for future intakes."
        ]

    def test_punctuation_only_document_is_measured(self) -> None:
        # Punctuation-only text is NOT blank — the extractor measures it
        # and a zero date_count is a real zero reading.
        report = corpus_dates(["!!! ???"])
        assert (report.evidenced, report.unevidenced) == (1, 0)
        assert report.documents[0].date_count == 0

    def test_gate_thresholds(self) -> None:
        assert HEAVY_DATE_DOC_THRESHOLD == 3
        assert DATE_REPORT_LIMIT == 10


class TestTriageAndRecommendations:
    def test_captured_heavy_document_routing(self) -> None:
        report = corpus_dates(
            [
                "نُشر الخبر يوم 1/1/2024، وحدث التسليم في 15 يناير 2024، وتنتهي المهلة في 1/2/2024.",
                "العلم نور",
            ]
        )
        assert report.documents[0].date_count == 3
        assert report.most_dated == 0
        assert report.recommendations[0] == (
            "Document at index 0 is the most dated (3 date(s)) — route it to the fact-check / "
            "timeline review first: its date spans carry the offsets and the ISO conversions."
        )

    def test_dominant_years_capped_and_deterministic(self) -> None:
        big = ["نشر يوم 1/1/2023 خبر", "نشر يوم 1/1/2024 خبر", "نشر يوم 1/1/2025 خبر"] * 4
        report = corpus_dates(big)
        assert report.texts_count == 12
        assert report.total_dates == 12
        assert len(report.dominant_years) <= DATE_REPORT_LIMIT
        assert report.to_json() == corpus_dates(big).to_json()


class TestValidation:
    def test_bare_string_rejected(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            corpus_dates("غادر يوم 15/3/2024")
        assert "corpus_dates() expects an iterable of str documents, got a single str" in str(exc.value)

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            corpus_dates(["نص", 42])
        assert "document at index 1 is int, expected str" in str(exc.value)

    def test_analyzer_bare_string_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            DateCorpusAnalyzer().analyze("غادر يوم 15/3/2024")


class TestEmptyAndSerialization:
    def test_empty_corpus(self) -> None:
        report = corpus_dates([])
        assert report.texts_count == 0
        assert report.documents == []
        assert report.most_dated is None
        assert report.least_dated is None
        assert report.summary() == "Empty corpus."
        assert report.recommendations == []

    def test_generator_input(self) -> None:
        report = corpus_dates(t for t in NEWSROOM_CORPUS)
        assert report.texts_count == 4
        assert report.evidenced == 3

    def test_to_dict_json_roundtrip(self) -> None:
        report = corpus_dates(NEWSROOM_CORPUS)
        payload = report.to_dict()
        assert json.loads(report.to_json()) == payload
        assert payload["total_dates"] == 4
        assert payload["dominant_years"][0] == {"year": 2024, "occurrences": 3}
        assert payload["calendar_distribution"] == {"gregorian": 2, "numeric": 2}
        assert payload["documents"][0]["dates"][0]["gregorian_iso"] == "2024-03-15"

    def test_byte_identical_json_across_hash_seeds(self) -> None:
        code = "from aranorm import corpus_dates; " f"print(corpus_dates({NEWSROOM_CORPUS!r}).to_json())"
        outs = []
        for seed in ("0", "1", "12345"):
            env = dict(os.environ, PYTHONHASHSEED=seed)
            outs.append(subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env).stdout)
        assert outs[0] == outs[1] == outs[2]

    def test_cli_datesreport_json(self, capsys) -> None:
        from aranorm.cli import main

        import tempfile

        # The CLI contract skips blank lines, so this test uses the
        # three evidenced documents only.
        cli_corpus = NEWSROOM_CORPUS[:3]
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as fh:
            fh.write("\n".join(cli_corpus) + "\n")
            path = fh.name
        try:
            assert main(["datesreport", "-f", path, "--json"]) == 0
            payload = json.loads(capsys.readouterr().out)
            assert payload["texts_count"] == 3
            assert payload["total_dates"] == 4
            assert payload["texts"] == cli_corpus
            assert payload["most_dated"] == 0
        finally:
            os.unlink(path)


class TestSurfaceWiring:
    def test_exported_names(self) -> None:
        for name in (
            "corpus_dates",
            "DateCorpusAnalyzer",
            "DateCorpusReport",
            "DateDoc",
        ):
            assert hasattr(aranorm, name), name
            assert name in aranorm.__all__, name

    def test_report_type(self) -> None:
        assert isinstance(corpus_dates(NEWSROOM_CORPUS), DateCorpusReport)
        assert isinstance(corpus_dates(NEWSROOM_CORPUS).documents[0], DateDoc)
