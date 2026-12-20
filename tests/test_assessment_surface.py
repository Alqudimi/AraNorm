"""Unit tests for the one-call assessment surface (since 1.34.0).

Every expected value below was captured from a real execution against the
package before being locked here (the strict docs-truthfulness rule).
The emotion values also lock the 1.34.0 prefix-aware matching fix:
clitic-glued surface forms (النجاح، وفرحان، بالخوف، والقلق) now match
their bare lexicon stems.
"""

import json

import pytest

from aranorm import (
    ConfigurationError,
    EmotionAnalysisResult,
    EmotionCounts,
    InvalidTextError,
    ReadabilityResult,
    emotions,
    readability,
)
from aranorm.analysis.emotion_analyzer import EmotionAnalysisResult as _EngineEmotionResult
from aranorm.analysis.emotion_analyzer import EmotionCounts as _EngineEmotionCounts
from aranorm.analysis.emotion_analyzer import analyze_emotions
from aranorm.analysis.readability import ReadabilityResult as _EngineReadabilityResult
from aranorm.analysis.readability import analyze_readability

# Real texts (outputs captured by execution, 1.34.0).
SIMPLE = "الجو جميل اليوم. ذهبت إلى الحديقة. رأيت أطفالاً يلعبون."
COMPLEX = (
    "وقد أشار المحللون الاقتصاديون إلى أن السياسات النقدية التوسعية التي "
    "انتهجتها البنوك المركزية خلال الفترة الماضية، على الرغم من أهدافها "
    "المعلنة في دعم النمو، قد أسهمت في تراكم ضغوط تضخمية مستمرة تهدد "
    "استقرار الأسواق المالية العالمية."
)
JOY = "ما أجمل هذا الخبر! سعيد جداً وفرحان بقدوم النجاح"
FEAR = "أشعر بالخوف من المستقبل والقلق يملأ قلبي"
NEUTRAL = "درجة الحرارة اليوم خمسة وعشرون درجة"


class TestReadabilitySurface:
    def test_simple_text_is_easy(self) -> None:
        result = readability(SIMPLE)
        assert result.readability_label == "easy"
        assert result.score == 70.23
        assert result.sentence_count == 3
        assert result.word_count == 9
        assert result.avg_sentence_length == 3.0
        assert result.complexity_marker_count == 0

    def test_complex_text_is_very_complex(self) -> None:
        result = readability(COMPLEX)
        assert result.readability_label == "very_complex"
        assert result.score == 19.78
        assert result.sentence_count == 1
        assert result.word_count == 36
        assert result.max_sentence_length == 36
        assert result.complexity_marker_count == 2
        assert result.detail["sentence_length_score"] == 0.0

    def test_empty_text_is_valid_unknown(self) -> None:
        result = readability("")
        assert result.score == 0.0
        assert result.readability_label == "unknown"
        assert result.word_count == 0
        assert result.detail == {}

    def test_whitespace_only_text_is_valid(self) -> None:
        result = readability("   \n\t  ")
        assert result.score == 0.0
        assert result.readability_label == "unknown"

    def test_score_and_label_contract(self) -> None:
        for text in (SIMPLE, COMPLEX, JOY, "", NEUTRAL):
            result = readability(text)
            assert 0.0 <= result.score <= 100.0
            assert result.readability_label in {
                "unknown",
                "very_easy",
                "easy",
                "moderate",
                "complex",
                "very_complex",
            }

    def test_to_dict_and_to_json(self) -> None:
        result = readability(SIMPLE)
        payload = result.to_dict()
        assert payload["score"] == 70.23
        assert payload["readability_label"] == "easy"
        assert json.loads(result.to_json()) == payload

    def test_max_easy_sentence_parameter(self) -> None:
        relaxed = readability(COMPLEX, max_easy_sentence=50)
        assert relaxed.score == 49.78
        assert relaxed.detail["sentence_length_score"] == 100.0
        strict = readability(COMPLEX, max_easy_sentence=10)
        assert strict.score == 19.78
        assert strict.detail["sentence_length_score"] == 0.0

    def test_max_easy_word_parameter(self) -> None:
        result = readability(SIMPLE, max_easy_word=8)
        assert result.score == 70.23
        assert result.long_word_ratio == 0.0

    @pytest.mark.parametrize("param", ["max_easy_sentence", "max_easy_word"])
    def test_out_of_range_parameters_raise(self, param: str) -> None:
        with pytest.raises(ConfigurationError) as excinfo:
            readability(SIMPLE, **{param: 0})
        assert param in str(excinfo.value)

    def test_non_str_text_raises(self) -> None:
        with pytest.raises(InvalidTextError):
            readability(123)  # type: ignore[arg-type]
        with pytest.raises(InvalidTextError):
            readability(None)  # type: ignore[arg-type]

    def test_parity_with_one_shot(self) -> None:
        assert readability(COMPLEX).to_dict() == analyze_readability(COMPLEX).to_dict()

    def test_result_type_is_engine_type(self) -> None:
        assert readability(SIMPLE).__class__ is _EngineReadabilityResult
        assert issubclass(ReadabilityResult, _EngineReadabilityResult)


class TestEmotionsSurface:
    def test_prefixed_joy_is_detected(self) -> None:
        # 1.34.0 prefix-aware matching: "وفرحان" and "النجاح" match their
        # bare stems — the text is no longer falsely "neutral".
        result = emotions(JOY)
        assert result.dominant_emotion == "joy"
        assert result.counts.joy == 2
        assert result.confidence == 1.0
        assert result.matched_words["joy"] == ["وفرحان", "النجاح"]

    def test_prefixed_fear_is_detected(self) -> None:
        result = emotions(FEAR)
        assert result.dominant_emotion == "fear"
        assert result.counts.fear == 2
        assert result.confidence == 1.0
        assert result.matched_words["fear"] == ["بالخوف", "والقلق"]

    def test_bare_forms_still_match(self) -> None:
        result = emotions("هذا نجاح رائع وممتاز")
        assert result.dominant_emotion == "joy"
        assert result.counts.joy == 3

    def test_neutral_text(self) -> None:
        result = emotions(NEUTRAL)
        assert result.dominant_emotion == "neutral"
        assert result.confidence == 0.0
        assert result.counts.total() == 0

    def test_empty_text_is_valid_neutral(self) -> None:
        result = emotions("")
        assert result.dominant_emotion == "neutral"
        assert result.counts.total() == 0
        assert all(v == [] for v in result.matched_words.values())

    def test_eight_buckets_present(self) -> None:
        result = emotions(JOY)
        assert set(result.counts.to_dict()) == {
            "joy",
            "sadness",
            "anger",
            "fear",
            "surprise",
            "disgust",
            "trust",
            "hope",
        }

    def test_to_dict_and_to_json(self) -> None:
        result = emotions(FEAR)
        payload = result.to_dict()
        assert payload["dominant_emotion"] == "fear"
        assert payload["counts"]["fear"] == 2
        assert payload["confidence"] == 1.0
        assert json.loads(result.to_json()) == payload

    def test_non_str_text_raises(self) -> None:
        with pytest.raises(InvalidTextError) as excinfo:
            emotions(42)  # type: ignore[arg-type]
        assert "emotions() expects a str" in str(excinfo.value)

    def test_parity_with_one_shot(self) -> None:
        assert emotions(FEAR).to_dict() == analyze_emotions(FEAR).to_dict()

    def test_result_type_is_engine_type(self) -> None:
        assert emotions(FEAR).__class__ is _EngineEmotionResult
        assert issubclass(EmotionAnalysisResult, _EngineEmotionResult)
        assert EmotionCounts is _EngineEmotionCounts


class TestManifestAndExports:
    def test_surface_listed_in_capability_manifest(self) -> None:
        from aranorm.capabilities import capabilities

        payload = capabilities().to_dict()
        section = payload["assessment"]
        assert section["functions"] == ["readability", "emotions"]
        assert section["emotions_prefix_matching"] is True
        assert len(section["emotions_buckets"]) == 8
        assert section["readability_method"] == "multi_metric_composite_0_100"

    def test_top_level_exports(self) -> None:
        import aranorm

        for name in (
            "readability",
            "ReadabilityResult",
            "emotions",
            "EmotionAnalysisResult",
            "EmotionCounts",
        ):
            assert name in aranorm.__all__, name
            assert getattr(aranorm, name) is not None


def _ns(**overrides):
    import argparse

    defaults = {"text": None, "file": None, "json": False}
    defaults.update(overrides)
    return argparse.Namespace(**defaults)


class TestCliRouting:
    """The CLI commands route through the new surface (zero drift)."""

    def test_readability_print(self, capsys) -> None:
        from aranorm.cli import _cmd_readability

        assert _cmd_readability(_ns(text=SIMPLE)) == 0
        out = capsys.readouterr().out
        assert "Readability" in out
        assert "easy" in out

    def test_readability_json_keys_unchanged(self, capsys) -> None:
        from aranorm.cli import _cmd_readability

        assert _cmd_readability(_ns(text=SIMPLE, json=True)) == 0
        payload = json.loads(capsys.readouterr().out)
        assert set(payload) == {
            "score",
            "label",
            "avg_sentence_length",
            "avg_word_length",
            "long_word_ratio",
            "complexity_marker_count",
        }
        assert payload["score"] == 70.23
        assert payload["label"] == "easy"

    def test_readability_file_input(self, tmp_path, capsys) -> None:
        from aranorm.cli import _cmd_readability

        file_path = tmp_path / "read.txt"
        file_path.write_text(SIMPLE, encoding="utf-8")
        assert _cmd_readability(_ns(text=None, file=str(file_path))) == 0
        assert "Readability" in capsys.readouterr().out

    def test_readability_stdin(self, monkeypatch, capsys) -> None:
        import io

        from aranorm.cli import _cmd_readability

        monkeypatch.setattr("sys.stdin", io.StringIO(SIMPLE))
        assert _cmd_readability(_ns(text=None, file=None)) == 0
        assert "Readability" in capsys.readouterr().out

    def test_readability_file_not_found(self, capsys) -> None:
        from aranorm.cli import _cmd_readability

        assert _cmd_readability(_ns(text=None, file="/missing/file.txt")) == 1
        assert "file not found" in capsys.readouterr().err

    def test_emotions_routes_through_surface(self, capsys) -> None:
        from aranorm.cli import _cmd_emotions

        assert _cmd_emotions(_ns(text=FEAR)) == 0
        out = capsys.readouterr().out
        assert "fear" in out
        # prefix-aware evidence now printed (1.34.0)
        assert "بالخوف" in out and "والقلق" in out

    def test_emotions_json(self, capsys) -> None:
        from aranorm.cli import _cmd_emotions

        assert _cmd_emotions(_ns(text=FEAR, json=True)) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["dominant_emotion"] == "fear"
        assert payload["counts"]["fear"] == 2

    def test_parser_still_registers_57_commands(self) -> None:
        from aranorm.cli import _build_parser

        parser = _build_parser()
        subs = [a for a in parser._actions if isinstance(a, __import__("argparse")._SubParsersAction)]
        assert len(subs[0].choices) == 64
        assert "readability" in subs[0].choices
        assert "emotions" in subs[0].choices
