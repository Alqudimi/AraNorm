"""Unit tests for the one-call text-analysis surface (since 1.43.0).

Every expected value below was captured from a real execution against the
package before being locked here (the strict docs-truthfulness rule).
The surface wires the two remaining engines into one-call top-level
functions — ``textanalysis`` (composite full-text statistics via
``TextAnalyzer``) and ``contrast`` (antonym detection via
``ContrastAnalyzer``) — and reroutes the ``contrast`` CLI handler through
the same surface (zero drift: one implementation, multiple entry points).

1.43.0 also ships two real engine fixes:

1. ``TextAnalyzer.analyze`` counted tokens whose cleaned form is empty
   (bare tatweel or diacritic clusters such as the token "ـ") as words,
   inflating ``total_words`` and deflating ``lexical_diversity`` and
   ``avg_word_length`` — "'كتاب ـ علم'" reported 3 words, 0.6667
   diversity and 2.33 average word length instead of 2 words, 1.0 and
   3.5. Non-empty cleaned tokens are now required.
2. ``ContrastAnalyzer._normalize_word`` kept Western/Arabic-Indic digits
   and Latin letters glued to a word, so digit-glued antonym members
   ("الخير2020") normalised to "خير2020" and never matched their lexicon
   entry — "'الخير2020 والشر'" reported no pairs. Non-Arabic-letter
   characters are now stripped before lookup.
"""

import argparse
import json

import pytest

import aranorm
from aranorm import (
    ContrastPair,
    ContrastResult,
    InvalidTextError,
    TextAnalysisResult,
    contrast,
    textanalysis,
)
from aranorm.analysis.contrast_analyzer import (
    ContrastAnalyzer,
    ContrastResult as _EngineContrastResult,
    analyze_contrast,
)
from aranorm.analysis.text_analyzer import TextAnalysisResult as _EngineTextResult
from aranorm.analysis.text_analyzer import TextAnalyzer
from aranorm.cli import _cmd_contrast
from aranorm.textanalysis import contrast as _surface_contrast
from aranorm.textanalysis import textanalysis as _surface_textanalysis

# Real texts (outputs captured by execution, 1.43.0).
STATS_TEXT = "ذهب الطالب إلى المدرسة مبكراً ليجد المدرسة مفتوحة."
CONTRAST_TEXT = "الليل والنهار، والصواب والخطأ"
CONTRAST_TEXT_2 = "الخير أجمل من الشر، والصحة أغلى من المرض."
NEUTRAL_TEXT = "ذهب الولد إلى السوق وشاهد الطيور فوق الأشجار العالية."
DIALECT_TEXT = "إيه الأخبار؟ ده كان يوم طويل"


class TestTextAnalysisBasics:
    def test_full_stats_report(self) -> None:
        report = textanalysis(STATS_TEXT)
        assert isinstance(report, TextAnalysisResult)
        assert report.original_text == STATS_TEXT
        assert (report.total_tokens, report.total_words, report.unique_words) == (8, 8, 7)
        assert report.top_content_words[0] == ("المدرسة", 2)
        assert round(report.stop_words_ratio, 4) == 0.25
        assert round(report.content_words_ratio, 4) == 0.75
        assert report.estimated_complexity == "moderate"
        assert report.dialect_hint is None

    def test_more_captured_metrics(self) -> None:
        report = textanalysis(STATS_TEXT)
        assert report.avg_word_length == 5.12
        assert round(report.lexical_diversity, 4) == 0.875
        assert report.stop_word_density == 2.0
        assert (report.sentence_count, report.avg_sentence_length) == (1, 8.0)
        assert report.content_words[:3] == ["الطالب", "المدرسة", "مبكرا"]

    def test_top_n_parameter(self) -> None:
        report = textanalysis(STATS_TEXT, top_n=2)
        assert len(report.top_content_words) <= 2
        assert report.top_content_words[0] == ("المدرسة", 2)

    def test_empty_input_contract(self) -> None:
        report = textanalysis("")
        assert report.total_tokens == 0
        assert report.total_words == 0
        assert report.estimated_complexity == "simple"
        assert report.sentence_count == 0
        assert report.dialect_hint is None
        assert report.top_content_words == []
        whitespace = textanalysis("   ")
        assert whitespace.total_words == 0

    def test_dialect_hint_from_stop_words(self) -> None:
        report = textanalysis(DIALECT_TEXT)
        assert report.dialect_hint == "EGY"


class TestEngineFixRegressions:
    def test_tatweel_token_no_longer_counts_as_word(self) -> None:
        # Regression for the 1.43.0 TextAnalyzer fix: "ـ" cleans to "" and
        # used to be counted as a word (3 words, 0.6667 diversity, 2.33 avg).
        report = TextAnalyzer().analyze("كتاب ـ علم")
        assert report.total_words == 2
        assert report.unique_words == 2
        assert report.lexical_diversity == 1.0
        assert report.avg_word_length == 3.5
        # The clean control text is unchanged by the fix (كتاب=4 + علم=3 chars).
        clean = TextAnalyzer().analyze("كتاب علم")
        assert (clean.total_words, clean.lexical_diversity, clean.avg_word_length) == (2, 1.0, 3.5)

    def test_digit_glued_antonym_member_still_matches(self) -> None:
        # Regression for the 1.43.0 ContrastAnalyzer fix: "الخير2020" used
        # to normalise to "خير2020" and never match "خير".
        verdict = analyze_contrast("الخير2020 والشر")
        assert verdict.contrast_pairs_count == 1
        assert verdict.label == "contrastive"
        assert verdict.contrast_pairs[0].normalised_key == ("خير", "شر")
        # The clean control text keeps its captured pre-fix behaviour.
        clean = analyze_contrast("الخير والشر")
        assert [(p.member_a, p.member_b) for p in clean.contrast_pairs] == [("الخير", "والشر")]
        # The docstring example is unchanged by the fix.
        example = analyze_contrast(CONTRAST_TEXT)
        assert [(p.member_a, p.member_b) for p in example.contrast_pairs] == [
            ("الليل", "والنهار"),
            ("والصواب", "والخطأ"),
        ]

    def test_multi_pair_text_keeps_working(self) -> None:
        verdict = analyze_contrast("الصعود والنزول والحياة والموت")
        assert {(p.member_a, p.member_b) for p in verdict.contrast_pairs} == {
            ("والنزول", "الصعود"),
            ("والحياة", "والموت"),
        }
        assert verdict.unique_pairs == 2


class TestContrastBasics:
    def test_contrastive_verdict(self) -> None:
        verdict = contrast(CONTRAST_TEXT)
        assert isinstance(verdict, ContrastResult)
        assert verdict.label == "contrastive"
        assert verdict.contrast_pairs_count == 2
        assert verdict.unique_pairs == 2
        assert round(verdict.contrast_density, 4) == 1.0

    def test_pair_offsets(self) -> None:
        verdict = contrast(CONTRAST_TEXT)
        first = verdict.contrast_pairs[0]
        assert isinstance(first, ContrastPair)
        assert (first.member_a, first.member_b) == ("الليل", "والنهار")
        assert first.second_start == 6
        assert first.second_end == 13
        assert first.normalised_key == ("ليل", "نهار")
        second = verdict.contrast_pairs[1]
        assert (second.member_a, second.member_b) == ("والصواب", "والخطأ")
        assert second.second_start == 23

    def test_two_pair_sentence_captured(self) -> None:
        verdict = contrast(CONTRAST_TEXT_2)
        assert verdict.label == "contrastive"
        assert verdict.contrast_pairs_count == 2
        assert verdict.unique_pairs == 2
        assert round(verdict.contrast_density, 4) == 0.5
        assert [(p.member_a, p.member_b) for p in verdict.contrast_pairs] == [
            ("الخير", "الشر"),
            ("والصحة", "المرض"),
        ]

    def test_neutral_verdict(self) -> None:
        verdict = contrast(NEUTRAL_TEXT)
        assert verdict.label == "neutral"
        assert verdict.contrast_pairs_count == 0
        assert verdict.unique_pairs == 0
        assert verdict.contrast_density == 0.0

    def test_empty_input_contract(self) -> None:
        verdict = contrast("")
        assert verdict.label == "neutral"
        assert verdict.contrast_pairs_count == 0
        assert verdict.contrast_density == 0.0


class TestSerialization:
    def test_to_dict_keys(self) -> None:
        payload = textanalysis(STATS_TEXT).to_dict()
        expected = {
            "original_text",
            "total_tokens",
            "total_words",
            "total_chars",
            "unique_words",
            "stop_words_count",
            "stop_words_ratio",
            "content_words_count",
            "content_words_ratio",
            "content_words",
            "stop_words_found",
            "stop_words_by_category",
            "word_frequency",
            "content_word_frequency",
            "top_content_words",
            "avg_word_length",
            "lexical_diversity",
            "stop_word_density",
            "estimated_complexity",
            "sentence_count",
            "avg_sentence_length",
            "dialect_hint",
        }
        assert expected.issubset(set(payload))

    def test_to_json_roundtrip(self) -> None:
        payload = json.loads(textanalysis(STATS_TEXT).to_json())
        assert payload["total_words"] == 8
        assert payload["top_content_words"][0] == ["المدرسة", 2]
        payload = json.loads(contrast(CONTRAST_TEXT).to_json())
        assert payload["label"] == "contrastive"
        assert payload["contrast_pairs"][0]["member_a"] == "الليل"
        assert payload["contrast_pairs"][0]["second_start"] == 6

    def test_batch_consistency(self) -> None:
        batch = TextAnalyzer().analyze_batch([STATS_TEXT, CONTRAST_TEXT])
        assert batch[0].to_dict() == textanalysis(STATS_TEXT).to_dict()
        assert batch[1].to_dict() == textanalysis(CONTRAST_TEXT).to_dict()


class TestSurfaceEngineIdentity:
    def test_textanalysis_identity(self) -> None:
        assert textanalysis(STATS_TEXT).to_dict() == TextAnalyzer().analyze(STATS_TEXT).to_dict()
        assert isinstance(textanalysis(STATS_TEXT), _EngineTextResult)

    def test_contrast_identity(self) -> None:
        assert contrast(CONTRAST_TEXT).to_dict() == analyze_contrast(CONTRAST_TEXT).to_dict()
        assert contrast(CONTRAST_TEXT).to_dict() == ContrastAnalyzer().analyze(CONTRAST_TEXT).to_dict()
        assert isinstance(contrast(NEUTRAL_TEXT), _EngineContrastResult)


class TestTextAnalysisCliZeroDrift:
    def test_contrast_cli_json_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=CONTRAST_TEXT, file=None, json=True)
        assert _cmd_contrast(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == contrast(CONTRAST_TEXT).to_dict()

    def test_contrast_cli_human_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=CONTRAST_TEXT, file=None, json=False)
        assert _cmd_contrast(args) == 0
        output = capsys.readouterr().out
        assert "Label          : contrastive" in output
        assert "Contrast pairs : 2" in output
        assert "Unique pairs   : 2" in output
        assert "Density        : 1.0000" in output
        assert "الليل ⬌ والنهار @ 6" in output
        assert "والصواب ⬌ والخطأ @ 23" in output

    def test_cli_file_input(self, capsys, tmp_path) -> None:
        path = tmp_path / "sample.txt"
        path.write_text(CONTRAST_TEXT, encoding="utf-8")
        args = argparse.Namespace(text=None, file=str(path), json=True)
        assert _cmd_contrast(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == contrast(CONTRAST_TEXT).to_dict()

    def test_cli_missing_file_returns_one(self, capsys) -> None:
        args = argparse.Namespace(text=None, file="/nonexistent/sample.txt", json=False)
        assert _cmd_contrast(args) == 1
        assert "file not found" in capsys.readouterr().err


class TestTextAnalysisExports:
    def test_exported_at_top_level(self) -> None:
        names = (
            "textanalysis",
            "TextAnalysisResult",
            "contrast",
            "ContrastResult",
            "ContrastPair",
        )
        for name in names:
            assert hasattr(aranorm, name)
            assert name in aranorm.__all__
        assert aranorm.textanalysis is textanalysis
        assert aranorm.textanalysis is _surface_textanalysis
        assert aranorm.contrast is contrast
        assert aranorm.contrast is _surface_contrast
        assert len(aranorm.__all__) == 256

    def test_capability_manifest_section(self) -> None:
        manifest = aranorm.capabilities().to_dict()
        section = manifest["textanalysis"]
        assert section["functions"] == ["textanalysis", "contrast"]
        assert section["complexity_labels"] == ["simple", "moderate", "complex"]
        assert section["contrast_labels"] == ["contrastive", "moderate", "neutral"]
        assert section["dialect_hints"] == ["EGY", "GLF", "LEV", "IRQ", "NOR"]
        assert section["deterministic"] is True
        assert section["offset_addressable"] is True
        assert manifest["counts"]["public_exports"] == 256


class TestTextAnalysisValidation:
    def test_non_str_raises_invalid_text(self) -> None:
        for function in (textanalysis, contrast):
            with pytest.raises(InvalidTextError):
                function(12345)  # type: ignore[arg-type]
            with pytest.raises(InvalidTextError):
                function(None)  # type: ignore[arg-type]
            with pytest.raises(InvalidTextError):
                function(["العلم نور"])  # type: ignore[arg-type]
