"""Unit tests for the one-call style surface (since 1.37.0).

Every expected value below was captured from a real execution against the
package before being locked here (the strict docs-truthfulness rule).
"""

import argparse
import json

import pytest

import aranorm
from aranorm import (
    InvalidTextError,
    StyleAnalysisResult,
    StyleSignals,
    style,
)
from aranorm.analysis.style_analyzer import (
    StyleAnalysisResult as _EngineStyleAnalysisResult,
)
from aranorm.cli import _cmd_style
from aranorm.style import style as _surface_style

# Real texts (outputs captured by execution, 1.37.0).
FORMAL_TEXT = "كي ننجز لذا نبني وبالتالي نستمر"
FORMAL_PARAGRAPH = "بناءً على التوصيات، ستعقد المنظمة اجتماعاً لمناقشة استراتيجية التنمية وفقاً للتقارير الحديثة."
INFORMAL_TEXT = "يلا حبيبي شو الجديد"
DIGITAL_TEXT = "ممتازاااا يا وينك 🔥🔥"
MIXED_TEXT = "شو رأيك في التقرير؟"
DIGITAL_LONG = "الموضوع لازم يتقفل اليوم " + "كل حاجة تمام ونكمل شغلنا مع بعض " * 50 + "🔥"


class TestStyleBasics:
    def test_formal_text(self) -> None:
        result = style(FORMAL_TEXT)
        assert result.label == "formal"
        assert result.style_index == pytest.approx(0.15)
        assert result.formal_words == ["كي", "لذا"]
        assert result.colloquial_words == []
        assert result.signals.formal_markers == pytest.approx(0.3333333333333333)
        assert result.signals.colloquial_markers == 0.0
        assert result.signals.digital_signals == 0.0
        assert result.emoji_count == 0

    def test_formal_paragraph(self) -> None:
        result = style(FORMAL_PARAGRAPH)
        assert result.label == "formal"
        assert result.style_index == pytest.approx(0.15)
        assert result.formal_words == ["التوصيات", "المنظمة", "استراتيجية", "التنمية"]

    def test_informal_text(self) -> None:
        result = style(INFORMAL_TEXT)
        assert result.label == "informal"
        assert result.style_index == pytest.approx(-0.3)
        assert result.colloquial_words == ["يلا", "حبيبي", "شو"]
        assert result.signals.colloquial_markers == pytest.approx(0.75)
        assert result.formal_words == []

    def test_digital_signals_text(self) -> None:
        result = style(DIGITAL_TEXT)
        # The digital signal saturates and pulls the index to -0.35: the
        # band mapping sends it to "informal" (<= -0.25).
        assert result.label == "informal"
        assert result.style_index == pytest.approx(-0.35)
        assert result.elongations == ["emoji:2", "elongation:1"]
        assert result.emoji_count == 2
        assert result.signals.digital_signals == pytest.approx(1.0)

    def test_mixed_text(self) -> None:
        result = style(MIXED_TEXT)
        assert result.label == "mixed"
        assert result.style_index == pytest.approx(-0.1)
        assert result.colloquial_words == ["شو"]
        assert result.signals.colloquial_markers == pytest.approx(0.25)

    def test_digital_label_long_text(self) -> None:
        # A long chat log with a single emoji: the digital density lands in
        # the (-0.03, 0.03] band → the neutral-zone label "digital".
        result = style(DIGITAL_LONG)
        assert result.label == "digital"
        assert result.style_index == pytest.approx(-0.021525215252152522)
        assert result.emoji_count == 1
        assert result.elongations == ["emoji:1"]

    def test_empty_text_is_valid(self) -> None:
        result = style("")
        assert result.style_index == 0.0
        assert result.label == "digital"  # neutral-zone band, no evidence
        assert result.signals.to_dict() == {
            "formal_markers": 0.0,
            "colloquial_markers": 0.0,
            "digital_signals": 0.0,
        }
        assert style("   ").label == "digital"


class TestStyleContract:
    def test_result_identity_with_engine(self) -> None:
        from aranorm.analysis.style_analyzer import analyze_style

        for text in (FORMAL_TEXT, INFORMAL_TEXT, DIGITAL_TEXT, MIXED_TEXT, ""):
            assert style(text).to_dict() == analyze_style(text).to_dict()

    def test_result_is_engine_record(self) -> None:
        result = style(FORMAL_TEXT)
        assert isinstance(result, StyleAnalysisResult)
        assert isinstance(result, _EngineStyleAnalysisResult)
        assert isinstance(result.signals, StyleSignals)

    def test_deterministic_repeat_calls(self) -> None:
        first = style(FORMAL_TEXT).to_dict()
        for _ in range(3):
            assert style(FORMAL_TEXT).to_dict() == first

    def test_to_dict_keys_match_cli_json(self) -> None:
        payload = style(FORMAL_TEXT).to_dict()
        assert set(payload.keys()) == {
            "text",
            "style_index",
            "label",
            "signals",
            "formal_words",
            "colloquial_words",
            "elongations",
            "emoji_count",
        }
        assert payload["formal_words"] == ["كي", "لذا"]

    def test_to_json_roundtrip(self) -> None:
        result = style(INFORMAL_TEXT)
        payload = json.loads(result.to_json())
        assert payload["label"] == "informal"
        assert payload["colloquial_words"] == ["يلا", "حبيبي", "شو"]
        assert payload["style_index"] == pytest.approx(-0.3)

    def test_batch_consistency(self) -> None:
        from aranorm.analysis.style_analyzer import StyleAnalyzer

        batch = StyleAnalyzer().analyze_batch([FORMAL_TEXT, INFORMAL_TEXT])
        assert batch[0].to_dict() == style(FORMAL_TEXT).to_dict()
        assert batch[1].to_dict() == style(INFORMAL_TEXT).to_dict()


class TestStyleCliZeroDrift:
    def test_cli_json_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=FORMAL_TEXT, file=None, json=True)
        assert _cmd_style(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == style(FORMAL_TEXT).to_dict()

    def test_cli_human_matches_surface_label(self, capsys) -> None:
        args = argparse.Namespace(text=FORMAL_TEXT, file=None, json=False)
        assert _cmd_style(args) == 0
        output = capsys.readouterr().out
        assert "formal" in output
        assert "Style index : 0.1500 (formal)" in output


class TestStyleExports:
    def test_exported_at_top_level(self) -> None:
        names = ("style", "StyleAnalysisResult", "StyleSignals")
        for name in names:
            assert hasattr(aranorm, name)
            assert name in aranorm.__all__
        assert aranorm.style is style
        assert aranorm.style is _surface_style
        assert len(aranorm.__all__) == 176

    def test_capability_manifest_section(self) -> None:
        manifest = aranorm.capabilities().to_dict()
        section = manifest["style"]
        assert section["functions"] == ["style"]
        assert section["labels"] == [
            "formal",
            "semi_formal",
            "informal",
            "mixed",
            "digital",
        ]
        assert section["deterministic"] is True
        assert manifest["counts"]["public_exports"] == 176


class TestStyleValidation:
    def test_non_str_raises_invalid_text(self) -> None:
        with pytest.raises(InvalidTextError):
            style(12345)  # type: ignore[arg-type]
        with pytest.raises(InvalidTextError):
            style(None)  # type: ignore[arg-type]
        with pytest.raises(InvalidTextError):
            style(["كي", "لذا"])  # type: ignore[arg-type]
