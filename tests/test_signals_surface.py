"""Unit tests for the one-call signals surface (since 1.41.0).

Every expected value below was captured from a real execution against the
package before being locked here (the strict docs-truthfulness rule).
The cycle also ships one real engine fix and one real engine feature:

1. recall fix: the clitic decomposer checked the Arabic character class on
   the raw token, so any fully-vocalized token (``كتابُهم``، ``صفحاتِه``)
   failed ``^[\u0621-\u064a...]+$`` and was silently treated as non-Arabic
   ("نص غير عربي أو فارغ") — vocalized text produced zero decompositions.
   The check now runs on the diacritic-stripped form, the exact form the
   segmentation already works on.
2. feature: text-level attached-pronoun mining ``analyze_pronouns`` /
   ``pronouns()`` — the engine previously only decomposed single tokens;
   the new view tokenizes the input, decomposes each Arabic word, and
   returns offset-addressable ``PronounMention`` records plus role
   statistics and a density label.
"""

import argparse
import json

import pytest

import aranorm
from aranorm import (
    CliticSegment,
    DateResult,
    DateSpan,
    InvalidTextError,
    NumericResult,
    NumericSpan,
    PronounAnalysisResult,
    PronounMention,
    PronounTextResult,
    SpellingCorrection,
    SpellingReport,
    dates,
    numbers,
    pronouns,
    spelling,
)
from aranorm.analysis.date_analyzer import DateAnalyzer, DateResult as _EngineDateResult
from aranorm.analysis.date_analyzer import analyze_dates
from aranorm.analysis.numeric_analyzer import NumericAnalyzer, NumericResult as _EngineNumericResult
from aranorm.analysis.numeric_analyzer import analyze_numeric
from aranorm.analysis.pronoun_analyzer import PronounTextResult as _EnginePronounTextResult
from aranorm.analysis.pronoun_analyzer import analyze_pronoun, analyze_pronouns
from aranorm.analysis.spelling_report import SpellingReport as _EngineSpellingReport
from aranorm.analysis.spelling_report import analyze_spelling
from aranorm.cli import _cmd_dates, _cmd_numbers, _cmd_pronouns, _cmd_spelling
from aranorm.signals import dates as _surface_dates
from aranorm.signals import numbers as _surface_numbers
from aranorm.signals import pronouns as _surface_pronouns
from aranorm.signals import spelling as _surface_spelling

# Real texts (outputs captured by execution, 1.41.0).
DATE_MIXED_TEXT = "اجتمع الفريق يوم 15 مارس 2024 وسيقدم التقرير في 10 رمضان 1445هـ."
DATE_NUMERIC_TEXT = "بدأت الحملة في 2026/01/05 وانتهت في 09-12-2026."
NUM_RICH_TEXT = "حققنا نمواً بنسبة 25% أي ٢٥ بالمئة، والربح 1.5 مليون ريال في الساعة ٣:٣٠"
SPELL_DIRTY_TEXT = "مسئول الاعلان عن الحدث الاهمية"
SPELL_CLEAN_TEXT = "العلم نور والعمل قيمة."
PRON_RICH_TEXT = "كتب الطالبُ مقالته وهو يجتهد، وذكر كتابهم في هذا الباب، وقالوا إن كتبتَ فستفوز أنت وإننا نرى أهلَه"
PRON_VOCALIZED_TEXT = "كتابُهم مفيدٌ وقرأتُ صفحاتِه كلِّها"
PRON_MODERATE_TEXT = "العلم نور والعمل قيمة، وكتابهم مفيد للقارئ"
PRON_SPARSE_TEXT = "العلم نور والعمل قيمة"


class TestDatesBasics:
    def test_mixed_calendars(self) -> None:
        found = dates(DATE_MIXED_TEXT)
        assert isinstance(found, DateResult)
        assert found.date_count == 2
        assert found.hijri_count == 1
        assert found.gregorian_count == 1
        assert found.numeric_count == 0
        assert found.calendars == ["gregorian", "hijri"]
        assert found.years == [1445, 2024]
        assert found.iso_dates == ["2024-03-15", "2024-03-20"]
        assert found.word_count == 12

    def test_span_records_address_source_text(self) -> None:
        found = dates(DATE_MIXED_TEXT)
        first, second = found.dates
        assert isinstance(first, DateSpan)
        assert (first.raw, first.kind, first.day, first.month, first.year) == ("15 مارس 2024", "gregorian", 15, 3, 2024)
        assert (first.start, first.end) == (17, 29)
        assert DATE_MIXED_TEXT[first.start : first.end] == first.raw
        assert (second.raw, second.kind) == ("10 رمضان 1445هـ", "hijri")
        assert second.month_name == "رمضان"
        assert second.gregorian_iso == "2024-03-20"
        assert DATE_MIXED_TEXT[second.start : second.end] == second.raw

    def test_tabular_conversion_caveat_note(self) -> None:
        found = dates(DATE_MIXED_TEXT)
        for span in found.dates:
            assert "tabular conversion ±1 day" in span.note

    def test_numeric_triplets(self) -> None:
        found = dates(DATE_NUMERIC_TEXT)
        assert found.date_count == 2
        assert found.calendars == ["numeric"]
        assert found.years == [2026]
        assert found.dates[0].gregorian_iso == "2026-01-05"
        assert found.dates[1].gregorian_iso == "2026-12-09"
        for span in found.dates:
            assert DATE_NUMERIC_TEXT[span.start : span.end] == span.raw

    def test_empty_input(self) -> None:
        empty = dates("")
        assert empty.date_count == 0
        assert empty.dates == []
        assert empty.years == []
        assert dates("   ").date_count == 0


class TestNumbersBasics:
    def test_rich_numeric_profile(self) -> None:
        amounts = numbers(NUM_RICH_TEXT)
        assert isinstance(amounts, NumericResult)
        assert amounts.digit_system_mix is True
        assert amounts.western_count == 2
        assert amounts.arabic_indic_count == 3
        assert amounts.written_count == 2
        assert amounts.percentage_count == 1
        assert amounts.currency_count == 1
        assert amounts.time_count == 1
        assert amounts.ordinal_count == 0
        assert amounts.numeric_density == pytest.approx(0.7)
        assert amounts.word_count == 10

    def test_span_records_address_source_text(self) -> None:
        amounts = numbers(NUM_RICH_TEXT)
        first = amounts.spans[0]
        assert isinstance(first, NumericSpan)
        assert (first.text, first.category, first.start, first.end) == ("25", "western_digits", 18, 20)
        assert NUM_RICH_TEXT[first.start : first.end] == first.text
        by_category = {
            span.category: span.text
            for span in amounts.spans
            if span.category in {"percentage", "currency", "time_expression"}
        }
        assert by_category == {"percentage": "25%", "currency": "مليون ريال", "time_expression": "الساعة ٣:٣٠"}
        for span in amounts.spans:
            assert NUM_RICH_TEXT[span.start : span.end] == span.text

    def test_empty_input(self) -> None:
        empty = numbers("")
        assert empty.digit_system_mix is False
        assert empty.numeric_density == 0.0
        assert empty.spans == []
        assert empty.word_count == 0
        assert numbers("   ").spans == []


class TestPronounsBasics:
    def test_rich_profile(self) -> None:
        mined = pronouns(PRON_RICH_TEXT)
        assert isinstance(mined, PronounTextResult)
        assert mined.token_count == 18
        assert mined.pronoun_count == 4
        assert mined.pronoun_ratio == pytest.approx(0.2222, abs=1e-4)
        assert mined.label == "pronoun-rich"
        assert mined.by_role == {
            "ضمير الغائب المفرد المتصل": 2,
            "ضمير الغائبين الجمع المتصل": 1,
            "ضمير المتكلمين الجمع المتصل": 1,
        }

    def test_mention_records_address_source_text(self) -> None:
        mined = pronouns(PRON_RICH_TEXT)
        first, second, third, fourth = mined.attached_pronouns
        assert isinstance(first, PronounMention)
        assert (first.text, first.pronoun, first.stem, first.start, first.end) == ("مقالته", "ه", "مقالت", 12, 18)
        assert (second.text, second.pronoun) == ("كتابهم", "هم")
        assert (third.text, third.pronoun, third.prefixes) == ("وإننا", "نا", ["و"])
        assert (fourth.text, fourth.pronoun) == ("أهلَه", "ه")
        for mention in mined.attached_pronouns:
            assert PRON_RICH_TEXT[mention.start : mention.end] == mention.text

    def test_vocalized_recall_after_141_fix(self) -> None:
        # 1.41.0 fix: vocalized tokens used to be rejected as non-Arabic.
        mined = pronouns(PRON_VOCALIZED_TEXT)
        assert mined.pronoun_count == 3
        assert mined.pronoun_ratio == pytest.approx(0.6)
        assert mined.label == "pronoun-rich"
        first, second, third = mined.attached_pronouns
        assert (first.text, first.pronoun, first.stem) == ("كتابُهم", "هم", "كتاب")
        assert (second.text, second.pronoun) == ("صفحاتِه", "ه")
        assert (third.text, third.pronoun) == ("كلِّها", "ها")
        for mention in mined.attached_pronouns:
            assert PRON_VOCALIZED_TEXT[mention.start : mention.end] == mention.text

    def test_engine_level_single_token_fix(self) -> None:
        result = analyze_pronoun("كتابُهم")
        assert result.has_pronoun is True
        assert result.stem == "كتاب"
        assert result.suffixes == ["هم"]
        # non-Arabic input is still rejected
        latin = analyze_pronoun("hello123")
        assert latin.has_pronoun is False
        assert latin.stem == "hello123"

    def test_per_word_decompositions(self) -> None:
        mined = pronouns("كتب الطالب مقالته وذكر كتابهم")
        assert mined.token_count == 5
        assert all(isinstance(token, PronounAnalysisResult) for token in mined.tokens)
        assert any(isinstance(segment, CliticSegment) for token in mined.tokens for segment in token.segments)

    def test_moderate_sparse_and_empty(self) -> None:
        moderate = pronouns(PRON_MODERATE_TEXT)
        assert moderate.label == "moderate"
        assert moderate.pronoun_ratio == pytest.approx(0.1429, abs=1e-4)
        sparse = pronouns(PRON_SPARSE_TEXT)
        assert sparse.label == "sparse"
        assert sparse.pronoun_count == 0
        empty = pronouns("")
        assert empty.label == "sparse"
        assert empty.token_count == 0
        assert empty.pronoun_ratio == 0.0
        assert empty.attached_pronouns == []
        assert pronouns("   ").label == "sparse"


class TestSpellingBasics:
    def test_dirty_text_report(self) -> None:
        report = spelling(SPELL_DIRTY_TEXT)
        assert isinstance(report, SpellingReport)
        assert report.spelling_issues_found == 3
        assert report.unique_issues == 3
        assert report.correct_ratio == pytest.approx(0.4)
        assert report.confidence == pytest.approx(0.91)
        assert report.total_words == 5
        assert report.corrected_text == "مسؤول الإعلان عن الحدث الأهمية"
        assert report.category_distribution == {"typo": 2, "waw": 1}

    def test_correction_records(self) -> None:
        report = spelling(SPELL_DIRTY_TEXT)
        first, second, third = report.corrections
        assert isinstance(first, SpellingCorrection)
        assert (first.word, first.replacement, first.count, first.category) == ("الاعلان", "الإعلان", 1, "typo")
        assert (second.word, second.replacement, second.category) == ("الاهمية", "الأهمية", "typo")
        assert (third.word, third.replacement, third.category) == ("مسئول", "مسؤول", "waw")
        assert third.suggestions[0]["word"] == "مسؤول"
        assert report.summary().startswith("3 spelling issue(s) in 5 words")

    def test_clean_and_empty(self) -> None:
        report = spelling(SPELL_CLEAN_TEXT)
        assert report.spelling_issues_found == 0
        assert report.correct_ratio == 1.0
        assert report.corrections == []
        empty = spelling("")
        assert empty.spelling_issues_found == 0
        assert empty.total_words == 0
        assert spelling("   ").spelling_issues_found == 0


class TestSignalsContract:
    def test_result_identity_with_engine(self) -> None:
        for text in (DATE_MIXED_TEXT, DATE_NUMERIC_TEXT, ""):
            assert dates(text).to_dict() == analyze_dates(text).to_dict()
        for text in (NUM_RICH_TEXT, ""):
            assert numbers(text).to_dict() == analyze_numeric(text).to_dict()
        for text in (PRON_RICH_TEXT, PRON_VOCALIZED_TEXT, ""):
            assert pronouns(text).to_dict() == analyze_pronouns(text).to_dict()
        for text in (SPELL_DIRTY_TEXT, SPELL_CLEAN_TEXT, ""):
            assert spelling(text).to_dict() == analyze_spelling(text).to_dict()

    def test_result_is_engine_record(self) -> None:
        assert isinstance(dates(DATE_MIXED_TEXT), _EngineDateResult)
        assert isinstance(numbers(NUM_RICH_TEXT), _EngineNumericResult)
        assert isinstance(pronouns(PRON_RICH_TEXT), _EnginePronounTextResult)
        assert isinstance(spelling(SPELL_DIRTY_TEXT), _EngineSpellingReport)

    def test_deterministic_repeat_calls(self) -> None:
        cases = (
            (dates, DATE_MIXED_TEXT),
            (numbers, NUM_RICH_TEXT),
            (pronouns, PRON_RICH_TEXT),
            (spelling, SPELL_DIRTY_TEXT),
        )
        for function, text in cases:
            first = function(text).to_dict()
            for _ in range(3):
                assert function(text).to_dict() == first

    def test_to_dict_keys_match_engine_json(self) -> None:
        assert set(dates(DATE_MIXED_TEXT).to_dict().keys()) == {
            "date_count",
            "hijri_count",
            "gregorian_count",
            "numeric_count",
            "calendars",
            "years",
            "word_count",
            "dates",
        }
        assert set(numbers(NUM_RICH_TEXT).to_dict().keys()) == {
            "digit_system_mix",
            "western_count",
            "arabic_indic_count",
            "written_count",
            "percentage_count",
            "currency_count",
            "time_count",
            "ordinal_count",
            "numeric_density",
            "spans",
            "word_count",
            "traces",
        }
        assert set(pronouns(PRON_RICH_TEXT).to_dict().keys()) == {
            "text",
            "token_count",
            "pronoun_count",
            "pronoun_ratio",
            "label",
            "by_role",
            "attached_pronouns",
            "tokens",
        }
        assert set(spelling(SPELL_DIRTY_TEXT).to_dict().keys()) == {
            "original_text",
            "corrected_text",
            "total_words",
            "spelling_issues_found",
            "unique_issues",
            "correct_ratio",
            "corrections",
            "category_distribution",
            "confidence",
        }

    def test_to_json_roundtrip(self) -> None:
        payload = json.loads(dates(DATE_MIXED_TEXT).to_json())
        assert payload["date_count"] == 2
        assert payload["dates"][1]["kind"] == "hijri"
        payload = json.loads(numbers(NUM_RICH_TEXT).to_json())
        assert payload["percentage_count"] == 1
        assert payload["digit_system_mix"] is True
        payload = json.loads(pronouns(PRON_RICH_TEXT).to_json())
        assert payload["label"] == "pronoun-rich"
        assert payload["attached_pronouns"][0]["text"] == "مقالته"
        payload = json.loads(spelling(SPELL_DIRTY_TEXT).to_json())
        assert payload["corrected_text"] == "مسؤول الإعلان عن الحدث الأهمية"

    def test_batch_consistency(self) -> None:
        batch = DateAnalyzer().analyze_batch([DATE_MIXED_TEXT, DATE_NUMERIC_TEXT])
        assert batch[0].to_dict() == dates(DATE_MIXED_TEXT).to_dict()
        assert batch[1].to_dict() == dates(DATE_NUMERIC_TEXT).to_dict()
        batch = NumericAnalyzer().analyze_batch([NUM_RICH_TEXT, PRON_SPARSE_TEXT])
        assert batch[0].to_dict() == numbers(NUM_RICH_TEXT).to_dict()
        assert batch[1].to_dict() == numbers(PRON_SPARSE_TEXT).to_dict()
        # SpellingAnalyzer is single-text by design; the surface must agree
        # with repeated engine calls.
        assert spelling(SPELL_DIRTY_TEXT).to_dict() == analyze_spelling(SPELL_DIRTY_TEXT).to_dict()


class TestSignalsCliZeroDrift:
    def test_dates_cli_json_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=DATE_MIXED_TEXT, file=None, json=True)
        assert _cmd_dates(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == dates(DATE_MIXED_TEXT).to_dict()

    def test_dates_cli_human_matches_surface_counts(self, capsys) -> None:
        args = argparse.Namespace(text=DATE_MIXED_TEXT, file=None, json=False)
        assert _cmd_dates(args) == 0
        output = capsys.readouterr().out
        assert "Dates       : 2   (hijri=1  gregorian=1  numeric=0)" in output
        assert "Years       : 1445, 2024" in output

    def test_numbers_cli_json_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=NUM_RICH_TEXT, file=None, json=True)
        assert _cmd_numbers(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == numbers(NUM_RICH_TEXT).to_dict()

    def test_numbers_cli_human_matches_surface_counts(self, capsys) -> None:
        args = argparse.Namespace(text=NUM_RICH_TEXT, file=None, json=False)
        assert _cmd_numbers(args) == 0
        output = capsys.readouterr().out
        assert "Currency    : 1   Mix systems  : True" in output
        assert "Density     : 0.7000" in output

    def test_spelling_cli_json_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=SPELL_DIRTY_TEXT, file=None, json=True)
        assert _cmd_spelling(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == spelling(SPELL_DIRTY_TEXT).to_dict()

    def test_spelling_cli_human_matches_surface_counts(self, capsys) -> None:
        args = argparse.Namespace(text=SPELL_DIRTY_TEXT, file=None, json=False)
        assert _cmd_spelling(args) == 0
        output = capsys.readouterr().out
        assert "Issues     : 3 (3 unique)" in output
        assert "Correct    : 40%" in output

    def test_cli_file_input(self, capsys, tmp_path) -> None:
        path = tmp_path / "sample.txt"
        path.write_text(DATE_MIXED_TEXT, encoding="utf-8")
        args = argparse.Namespace(text=None, file=str(path), json=True)
        assert _cmd_dates(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == dates(DATE_MIXED_TEXT).to_dict()

    def test_cli_missing_file_returns_one(self, capsys) -> None:
        args = argparse.Namespace(text=None, file="/nonexistent/sample.txt", json=False)
        assert _cmd_dates(args) == 1
        assert _cmd_numbers(args) == 1
        assert _cmd_spelling(args) == 1
        assert "file not found" in capsys.readouterr().err

    def test_pronouns_cli_vocalized_token_after_141_fix(self, capsys) -> None:
        # the token-level CLI rides the same fixed engine
        args = argparse.Namespace(text="كتابُهم", file=None, json=False)
        assert _cmd_pronouns(args) == 0
        output = capsys.readouterr().out
        assert "كتابُهم -> stem='كتاب'" in output
        assert "suffix=['هم']" in output


class TestSignalsExports:
    def test_exported_at_top_level(self) -> None:
        names = (
            "dates",
            "DateResult",
            "DateSpan",
            "numbers",
            "NumericResult",
            "NumericSpan",
            "pronouns",
            "PronounTextResult",
            "PronounMention",
            "PronounAnalysisResult",
            "CliticSegment",
            "spelling",
            "SpellingCorrection",
        )
        for name in names:
            assert hasattr(aranorm, name)
            assert name in aranorm.__all__
        assert aranorm.dates is dates
        assert aranorm.dates is _surface_dates
        assert aranorm.numbers is numbers
        assert aranorm.numbers is _surface_numbers
        assert aranorm.pronouns is pronouns
        assert aranorm.pronouns is _surface_pronouns
        assert aranorm.spelling is spelling
        assert aranorm.spelling is _surface_spelling
        assert len(aranorm.__all__) == 285

    def test_capability_manifest_section(self) -> None:
        manifest = aranorm.capabilities().to_dict()
        section = manifest["signals"]
        assert section["functions"] == ["dates", "numbers", "pronouns", "spelling"]
        assert section["date_kinds"] == ["hijri", "gregorian", "numeric"]
        assert section["numeric_categories"] == [
            "western_digits",
            "arabic_indic_digits",
            "written_numbers",
            "percentage",
            "currency",
            "time_expression",
            "ordinal",
        ]
        assert section["pronouns_labels"] == ["pronoun-rich", "moderate", "sparse"]
        assert section["spelling_categories"] == ["hamza", "waw", "alef", "typo"]
        assert section["deterministic"] is True
        assert section["offset_addressable"] is True
        assert manifest["counts"]["public_exports"] == 285


class TestSignalsValidation:
    def test_non_str_raises_invalid_text(self) -> None:
        for function in (dates, numbers, pronouns, spelling):
            with pytest.raises(InvalidTextError):
                function(12345)  # type: ignore[arg-type]
            with pytest.raises(InvalidTextError):
                function(None)  # type: ignore[arg-type]
            with pytest.raises(InvalidTextError):
                function(["15 مارس 2024"])  # type: ignore[arg-type]
