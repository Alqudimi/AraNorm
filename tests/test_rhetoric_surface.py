"""Unit tests for the one-call rhetoric surface (since 1.38.0).

Every expected value below was captured from a real execution against the
package before being locked here (the strict docs-truthfulness rule).
The cycle also fixes the ``tashbih`` occurrence ``end`` offset, which used
to be a fixed ``bridge end + 80`` that could point past the input length.
"""

import argparse
import json

import pytest

import aranorm
from aranorm import (
    FigureOccurrence,
    FigurativeResult,
    InvalidTextError,
    RhythmResult,
    SajPair,
    figurate,
    rhythm,
)
from aranorm.analysis.figurate_analyzer import (
    FigurativeResult as _EngineFigurativeResult,
    analyze_figurative,
)
from aranorm.analysis.rhythm_analyzer import (
    RhythmResult as _EngineRhythmResult,
    analyze_rhythm,
)
from aranorm.cli import _cmd_figurate, _cmd_rhythm
from aranorm.rhetoric import figurate as _surface_figurate
from aranorm.rhetoric import rhythm as _surface_rhythm

# Real texts (outputs captured by execution, 1.38.0).
TIBAQ_TEXT = "العلم نور، والجهل ظلام"
SIMILE_TEXT = "العلم يبني صاحبه كما يبني المطر الأرض"
TAKRIR_TEXT = "العلم يبني صاحبه، والعمل يرفع صاحبه، والعلم يبني صاحبه"
TARADUF_TEXT = "الجميل حسن الوجه في الطريق السريع"
PLAIN_TEXT = "خيرٌ يبقى بعد الحرب، والصبر يقرب البعيد"
RHYTHMIC_TEXT = "كتبَ، فتعلم. وعلمَ، فنفع. ونفعَ، فانتفع"
SEMI_TEXT = "مرّت السنون ورد. ثم جاءت الأخبار وسرد. ولم يبقَ إلا الفرد."
FLAT_TEXT = "ذهبتُ إلى السوق صباحاً واشتريت الخبز والحليب ثم عدت إلى البيت وقرأت الكتاب"


class TestFigurateBasics:
    def test_tibaq_antithesis(self) -> None:
        result = figurate(TIBAQ_TEXT)
        assert result.label == "moderate"
        assert result.figure_index == pytest.approx(0.14)
        assert result.figures == ["tibaq"]
        assert result.simile_count == 0
        assert result.tibaq_count == 1
        assert result.taraduf_count == 0
        assert result.takrir_count == 0
        assert result.word_count == 4
        occurrence = result.occurrences[0]
        assert isinstance(occurrence, FigureOccurrence)
        assert occurrence.figure == "tibaq"
        assert occurrence.words == ["نور", "ظلام"]
        assert (occurrence.start, occurrence.end) == (0, 22)

    def test_simile_bridge(self) -> None:
        result = figurate(SIMILE_TEXT)
        assert result.label == "moderate"
        assert result.figure_index == pytest.approx(0.175)
        assert result.figures == ["tashbih"]
        assert result.simile_count == 1
        occurrence = result.occurrences[0]
        assert occurrence.words == ["كما", "يبني", "المطر", "الأرض"]
        assert (occurrence.start, occurrence.end) == (17, 37)

    def test_simile_offsets_address_real_text(self) -> None:
        # Regression for the 1.38.0 offset fix: ``end`` must never exceed the
        # input length and the span must cover the detected phrase.
        result = figurate(SIMILE_TEXT)
        for occurrence in result.occurrences:
            assert 0 <= occurrence.start < len(SIMILE_TEXT)
            assert occurrence.end <= len(SIMILE_TEXT)
        assert SIMILE_TEXT[result.occurrences[0].start : result.occurrences[0].end] == ("كما يبني المطر الأرض")

    def test_takrir_refrain(self) -> None:
        result = figurate(TAKRIR_TEXT)
        assert result.label == "moderate"
        assert result.figure_index == pytest.approx(0.175)
        assert result.figures == ["takrir"]
        assert result.takrir_count == 1
        assert result.takrir_words == ["صاحبه"]
        occurrence = result.occurrences[0]
        assert occurrence.words == ["صاحبه", "صاحبه", "صاحبه"]
        assert (occurrence.start, occurrence.end) == (11, 49)

    def test_taraduf_synonymy(self) -> None:
        result = figurate(TARADUF_TEXT)
        assert result.label == "moderate"
        assert result.figure_index == pytest.approx(0.14)
        assert result.figures == ["taraduf"]
        assert result.taraduf_count == 1
        assert result.occurrences[0].words == ["جميل", "حسن"]
        assert (result.occurrences[0].start, result.occurrences[0].end) == (0, 33)

    def test_figures_order_is_deterministic(self) -> None:
        # 1.38.0 fix: the figures list is ordered by first occurrence, not
        # by salted set iteration order (which varies across processes).
        result = figurate("العلم نور والجهل ظلام، وهو كالشمس في السماء")
        assert result.figures == ["tashbih", "tibaq"]
        result = figurate("العلم نور والجهل ظلام، والحرب حرب والنور نور، كما أن الجهل ظلام")
        assert result.figures == ["tashbih", "tibaq", "takrir"]

    def test_plain_text(self) -> None:
        result = figurate(PLAIN_TEXT)
        assert result.label == "plain"
        assert result.figure_index == 0.0
        assert result.figures == []
        assert result.occurrences == []

    def test_empty_text_is_valid(self) -> None:
        result = figurate("")
        assert result.figure_index == 0.0
        assert result.label == "plain"
        assert result.figures == []
        assert result.word_count == 0
        assert figurate("   ").label == "plain"


class TestRhythmBasics:
    def test_saj_rhythmic_text(self) -> None:
        result = rhythm(RHYTHMIC_TEXT)
        assert result.label == "rhythmic"
        assert result.rhythm_index == pytest.approx(0.65)
        assert result.saj_signals == 1
        assert result.parallel_balance == pytest.approx(1.0)
        assert result.repetition_density == pytest.approx(0.0)
        assert result.poetic_line_ratio == pytest.approx(0.0)
        assert result.sentence_count == 3
        assert result.word_count == 6
        pair = result.saj_pairs[0]
        assert isinstance(pair, SajPair)
        assert pair.clause_a == "فنفع. ونفعَ"
        assert pair.clause_b == "فانتفع"
        assert pair.shared_stem == "فع"
        assert (pair.start, pair.end) == (7, 18)

    def test_semi_rhythmic_text(self) -> None:
        result = rhythm(SEMI_TEXT)
        assert result.label == "semi_rhythmic"
        assert result.rhythm_index == pytest.approx(0.25)
        assert result.saj_signals == 0
        assert result.saj_pairs == []
        assert result.parallel_balance == pytest.approx(1.0)
        assert result.sentence_count == 3
        assert result.word_count == 12

    def test_flat_text(self) -> None:
        result = rhythm(FLAT_TEXT)
        assert result.label == "flat"
        assert result.rhythm_index == pytest.approx(0.0)
        assert result.saj_signals == 0
        assert result.parallel_balance == pytest.approx(0.0)
        assert result.sentence_count == 1
        assert result.word_count == 13

    def test_empty_text_is_valid(self) -> None:
        result = rhythm("")
        assert result.rhythm_index == 0.0
        assert result.label == "flat"
        assert result.saj_pairs == []
        assert result.sentence_count == 0
        assert result.word_count == 0
        assert rhythm("   ").label == "flat"


class TestRhetoricContract:
    def test_result_identity_with_engine(self) -> None:
        texts = (TIBAQ_TEXT, SIMILE_TEXT, TAKRIR_TEXT, TARADUF_TEXT, PLAIN_TEXT, "")
        for text in texts:
            assert figurate(text).to_dict() == analyze_figurative(text).to_dict()
        rhythm_texts = (RHYTHMIC_TEXT, SEMI_TEXT, FLAT_TEXT, "")
        for text in rhythm_texts:
            assert rhythm(text).to_dict() == analyze_rhythm(text).to_dict()

    def test_result_is_engine_record(self) -> None:
        figurative = figurate(TIBAQ_TEXT)
        cadence = rhythm(RHYTHMIC_TEXT)
        assert isinstance(figurative, FigurativeResult)
        assert isinstance(figurative, _EngineFigurativeResult)
        assert isinstance(cadence, RhythmResult)
        assert isinstance(cadence, _EngineRhythmResult)

    def test_deterministic_repeat_calls(self) -> None:
        first = figurate(TIBAQ_TEXT).to_dict()
        for _ in range(3):
            assert figurate(TIBAQ_TEXT).to_dict() == first
        cadence = rhythm(RHYTHMIC_TEXT).to_dict()
        for _ in range(3):
            assert rhythm(RHYTHMIC_TEXT).to_dict() == cadence

    def test_figurate_to_dict_keys_match_cli_json(self) -> None:
        payload = figurate(TIBAQ_TEXT).to_dict()
        assert set(payload.keys()) == {
            "figure_index",
            "label",
            "figures",
            "occurrences",
            "simile_count",
            "tibaq_count",
            "taraduf_count",
            "takrir_count",
            "takrir_words",
            "word_count",
            "traces",
        }
        assert payload["tibaq_count"] == 1
        assert payload["figure_index"] == pytest.approx(0.14)

    def test_rhythm_to_dict_keys_match_cli_json(self) -> None:
        payload = rhythm(RHYTHMIC_TEXT).to_dict()
        assert set(payload.keys()) == {
            "rhythm_index",
            "label",
            "saj_signals",
            "saj_pairs",
            "parallel_balance",
            "repetition_density",
            "poetic_line_ratio",
            "sentence_count",
            "word_count",
            "traces",
        }
        assert payload["saj_signals"] == 1
        assert payload["rhythm_index"] == pytest.approx(0.65)

    def test_to_json_roundtrip(self) -> None:
        payload = json.loads(figurate(TIBAQ_TEXT).to_json())
        assert payload["label"] == "moderate"
        assert payload["occurrences"][0]["words"] == ["نور", "ظلام"]
        cadence = json.loads(rhythm(RHYTHMIC_TEXT).to_json())
        assert cadence["label"] == "rhythmic"
        assert cadence["saj_pairs"][0]["shared_stem"] == "فع"

    def test_batch_consistency(self) -> None:
        from aranorm.analysis.figurate_analyzer import FigurateAnalyzer
        from aranorm.analysis.rhythm_analyzer import RhythmAnalyzer

        batch = FigurateAnalyzer().analyze_batch([TIBAQ_TEXT, SIMILE_TEXT])
        assert batch[0].to_dict() == figurate(TIBAQ_TEXT).to_dict()
        assert batch[1].to_dict() == figurate(SIMILE_TEXT).to_dict()
        batch = RhythmAnalyzer().analyze_batch([RHYTHMIC_TEXT, FLAT_TEXT])
        assert batch[0].to_dict() == rhythm(RHYTHMIC_TEXT).to_dict()
        assert batch[1].to_dict() == rhythm(FLAT_TEXT).to_dict()


class TestRhetoricCliZeroDrift:
    def test_figurate_cli_json_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=TIBAQ_TEXT, file=None, json=True)
        assert _cmd_figurate(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == figurate(TIBAQ_TEXT).to_dict()

    def test_figurate_cli_human_matches_surface_label(self, capsys) -> None:
        args = argparse.Namespace(text=TIBAQ_TEXT, file=None, json=False)
        assert _cmd_figurate(args) == 0
        output = capsys.readouterr().out
        assert "moderate" in output
        assert "Figure idx  : 0.1400 (moderate)" in output
        assert "tibaq=1" in output

    def test_rhythm_cli_json_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=RHYTHMIC_TEXT, file=None, json=True)
        assert _cmd_rhythm(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == rhythm(RHYTHMIC_TEXT).to_dict()

    def test_rhythm_cli_human_matches_surface_label(self, capsys) -> None:
        args = argparse.Namespace(text=RHYTHMIC_TEXT, file=None, json=False)
        assert _cmd_rhythm(args) == 0
        output = capsys.readouterr().out
        assert "rhythmic" in output
        assert "Rhythm idx  : 0.6500 (rhythmic)" in output
        assert "Saj signals : 1" in output

    def test_cli_file_input(self, capsys, tmp_path) -> None:
        path = tmp_path / "verse.txt"
        path.write_text(RHYTHMIC_TEXT, encoding="utf-8")
        args = argparse.Namespace(text=None, file=str(path), json=True)
        assert _cmd_rhythm(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == rhythm(RHYTHMIC_TEXT).to_dict()
        args = argparse.Namespace(text=None, file=str(path), json=True)
        assert _cmd_figurate(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == figurate(RHYTHMIC_TEXT).to_dict()

    def test_cli_missing_file_returns_one(self, capsys) -> None:
        args = argparse.Namespace(text=None, file="/nonexistent/verse.txt", json=False)
        assert _cmd_rhythm(args) == 1
        assert _cmd_figurate(args) == 1
        assert "file not found" in capsys.readouterr().err


class TestRhetoricExports:
    def test_exported_at_top_level(self) -> None:
        names = (
            "figurate",
            "FigurativeResult",
            "FigureOccurrence",
            "rhythm",
            "RhythmResult",
            "SajPair",
        )
        for name in names:
            assert hasattr(aranorm, name)
            assert name in aranorm.__all__
        assert aranorm.figurate is figurate
        assert aranorm.figurate is _surface_figurate
        assert aranorm.rhythm is rhythm
        assert aranorm.rhythm is _surface_rhythm
        assert len(aranorm.__all__) == 205

    def test_capability_manifest_section(self) -> None:
        manifest = aranorm.capabilities().to_dict()
        section = manifest["rhetoric"]
        assert section["functions"] == ["figurate", "rhythm"]
        assert section["figurate_figures"] == ["tashbih", "tibaq", "taraduf", "takrir"]
        assert section["figurate_labels"] == ["rich", "moderate", "plain"]
        assert section["rhythm_labels"] == ["rhythmic", "semi_rhythmic", "flat"]
        assert section["deterministic"] is True
        assert manifest["counts"]["public_exports"] == 205


class TestRhetoricValidation:
    def test_non_str_raises_invalid_text(self) -> None:
        with pytest.raises(InvalidTextError):
            figurate(12345)  # type: ignore[arg-type]
        with pytest.raises(InvalidTextError):
            figurate(None)  # type: ignore[arg-type]
        with pytest.raises(InvalidTextError):
            figurate(["نور", "ظلام"])  # type: ignore[arg-type]
        with pytest.raises(InvalidTextError):
            rhythm(3.14)  # type: ignore[arg-type]
        with pytest.raises(InvalidTextError):
            rhythm(None)  # type: ignore[arg-type]
        with pytest.raises(InvalidTextError):
            rhythm(["كتبَ"])  # type: ignore[arg-type]
