"""Unit tests for the one-call wordplay surface (since 1.35.0).

Every expected value below was captured from a real execution against the
package before being locked here (the strict docs-truthfulness rule).
"""

import json

import pytest

import aranorm
from aranorm import (
    InvalidTextError,
    WordplayMention,
    WordplayResult,
    wordplay,
)
from aranorm.analysis.wordplay_analyzer import (
    WordplayResult as _EngineWordplayResult,
)
from aranorm.cli import _cmd_wordplay
from aranorm.wordplay import wordplay as _surface_wordplay

# Real texts (outputs captured by execution, 1.35.0).
JINAS_TEXT = "العلم يبني صاحبه، والعمل يرفع صاحبه"
SAJ_TEXT = "مرّت السنون ورد. ثم جاءت الأخبار وسرد. ولم يبقَ إلا الفرد."
LITERAL_TEXT = "القمر يضيء الليل"


class TestWordplayBasics:
    def test_jinas_text_is_moderate(self) -> None:
        result = wordplay(JINAS_TEXT)
        assert result.label == "moderate"
        assert result.paronomasia_pairs == [("العلم", "والعمل")]
        assert result.tamm_pairs == [("العلم", "والعمل")]
        assert result.saj_lines == 0
        assert result.pun_words == []
        assert result.wordplay_density == 16.666666666666664
        assert result.word_count == 6

    def test_jinas_mention_offsets(self) -> None:
        result = wordplay(JINAS_TEXT)
        assert len(result.mentions) == 1
        mention = result.mentions[0]
        assert mention.text == "العلم / والعمل"
        assert mention.kind == "jinās_tām"
        assert mention.pair == ("العلم", "والعمل")
        assert mention.start == 0
        assert mention.end == 24
        # Offset contract: the mention spans real characters of the input.
        assert JINAS_TEXT[mention.start : mention.end] == JINAS_TEXT[:24]

    def test_saj_text_is_playful(self) -> None:
        result = wordplay(SAJ_TEXT)
        assert result.label == "playful"
        assert result.saj_lines == 3
        assert result.wordplay_density == 8.333333333333332
        assert result.word_count == 12

    def test_literal_text_is_literal(self) -> None:
        result = wordplay(LITERAL_TEXT)
        assert result.label == "literal"
        assert result.paronomasia_pairs == []
        assert result.tamm_pairs == []
        assert result.mentions == []

    def test_empty_text_is_valid_literal(self) -> None:
        result = wordplay("")
        assert result.label == "literal"
        assert result.wordplay_density == 0.0
        assert result.word_count == 0
        assert result.mentions == []
        assert wordplay("   ").label == "literal"


class TestWordplayContract:
    def test_result_identity_with_engine(self) -> None:
        from aranorm.analysis.wordplay_analyzer import analyze_wordplay

        for text in (JINAS_TEXT, SAJ_TEXT, LITERAL_TEXT, ""):
            assert wordplay(text).to_dict() == analyze_wordplay(text).to_dict()

    def test_result_is_engine_record(self) -> None:
        result = wordplay(JINAS_TEXT)
        assert isinstance(result, WordplayResult)
        assert isinstance(result, _EngineWordplayResult)
        assert isinstance(result.mentions[0], WordplayMention)

    def test_deterministic_repeat_calls(self) -> None:
        first = wordplay(JINAS_TEXT).to_dict()
        for _ in range(3):
            assert wordplay(JINAS_TEXT).to_dict() == first

    def test_to_dict_keys_match_cli_json(self) -> None:
        payload = wordplay(JINAS_TEXT).to_dict()
        assert set(payload.keys()) == {
            "mentions",
            "paronomasia_pairs",
            "tamm_pairs",
            "saj_lines",
            "pun_words",
            "wordplay_density",
            "label",
            "word_count",
        }
        assert payload["wordplay_density"] == 16.6667  # rounded in to_dict

    def test_to_json_roundtrip(self) -> None:
        result = wordplay(JINAS_TEXT)
        payload = json.loads(result.to_json())
        assert payload["label"] == "moderate"
        assert payload["paronomasia_pairs"] == [["العلم", "والعمل"]]
        assert payload["wordplay_density"] == 16.6667


class TestWordplayCliZeroDrift:
    def test_cli_json_matches_surface(self, capsys) -> None:
        import argparse

        args = argparse.Namespace(text=JINAS_TEXT, file=None, json=True)
        assert _cmd_wordplay(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == wordplay(JINAS_TEXT).to_dict()

    def test_cli_human_matches_surface_label(self, capsys) -> None:
        import argparse

        args = argparse.Namespace(text=SAJ_TEXT, file=None, json=False)
        assert _cmd_wordplay(args) == 0
        output = capsys.readouterr().out
        assert "playful" in output
        assert "Saj' lines       : 3" in output


class TestWordplayExports:
    def test_exported_at_top_level(self) -> None:
        names = ("wordplay", "WordplayResult", "WordplayMention")
        for name in names:
            assert hasattr(aranorm, name)
            assert name in aranorm.__all__
        assert aranorm.wordplay is wordplay
        assert aranorm.wordplay is _surface_wordplay
        assert len(aranorm.__all__) == 293

    def test_capability_manifest_section(self) -> None:
        manifest = aranorm.capabilities().to_dict()
        section = manifest["wordplay"]
        assert section["functions"] == ["wordplay"]
        assert section["labels"] == ["playful", "moderate", "literal"]
        assert section["deterministic"] is True
        assert manifest["counts"]["public_exports"] == 293


class TestWordplayValidation:
    def test_non_str_raises_invalid_text(self) -> None:
        with pytest.raises(InvalidTextError):
            wordplay(12345)  # type: ignore[arg-type]
        with pytest.raises(InvalidTextError):
            wordplay(None)  # type: ignore[arg-type]
        with pytest.raises(InvalidTextError):
            wordplay(["العلم", "والعمل"])  # type: ignore[arg-type]
