"""Unit tests for the one-call normalization surface (since 1.25.0).

Every expected value below was captured from a real execution against the
package before being locked here (the strict docs-truthfulness rule).
"""

import pytest

from aranorm import (
    ArabicNormalizationPipeline,
    InvalidTextError,
    StopWordsConfig,
    normalize,
    normalize_detailed,
)
from aranorm.core import NormalizationResult

# Real outputs captured by execution (1.25.0).
TEXT_GLF = "أهـــلاً شلونك حبيبي؟"
TEXT_GLF_OUT = "اهلا شلونك حبيبي?"
TEXT_URL = "زوروا موقعنا https://example.com"


class TestNormalizeBasics:
    def test_returns_str(self) -> None:
        assert isinstance(normalize("مرحبا"), str)

    def test_glf_sample_real_output(self) -> None:
        assert normalize(TEXT_GLF) == TEXT_GLF_OUT

    def test_deep_preset_real_output(self) -> None:
        assert normalize("مَرْحَبًا بالعالم", preset="deep") == "مرحبا بالعالم"

    def test_digits_real_output(self) -> None:
        assert normalize("السعر ١٥ ريالاً") == "السعر 15 ريالا"

    def test_empty_string_is_valid(self) -> None:
        assert normalize("") == ""

    def test_whitespace_only(self) -> None:
        assert normalize("   ") == ""

    def test_default_preset_is_standard(self) -> None:
        # standard removes URLs by default (captured output)
        assert normalize(TEXT_URL) == "زوروا موقعنا"

    def test_light_preset_keeps_url_with_fix_spacing_off(self) -> None:
        assert normalize(TEXT_URL, preset="light", fix_spacing=False) == "زوروا موقعنا https://example.com"

    def test_all_four_presets_accepted(self) -> None:
        for preset in ("light", "standard", "deep", "social_media"):
            assert isinstance(normalize("مرحبا", preset=preset), str)

    def test_unicode_string_passthrough(self) -> None:
        # No Arabic content — pipeline still normalizes punctuation/whitespace
        assert isinstance(normalize("Hello world 123"), str)


class TestNormalizeOverrides:
    def test_remove_diacritics_false_keeps_harakat(self) -> None:
        assert normalize("مَرْحَبًا", remove_diacritics=False) == "مَرْحَبًا"

    def test_deep_keep_diacritics(self) -> None:
        assert normalize("مَرْحَبًا", preset="deep", remove_diacritics=False) == "مَرْحَبًا"

    def test_normalize_digits_false(self) -> None:
        # Real output (1.25.0): disabling digit normalization keeps Arabic-Indic digits
        assert normalize("السعر ١٥", normalize_digits=False) == "السعر ١٥"

    def test_explicit_overrides_beat_preset_defaults(self) -> None:
        # social_media strips emojis; explicit clean_emojis=False must win
        text = "جميل 😊"
        assert normalize(text, preset="social_media", clean_emojis=False) == "جميل 😊"

    def test_stop_words_remove_mode_contract(self) -> None:
        # Real captured contract (1.25.0): mode="remove" fills the
        # stop-words fields on the result; normalized_text itself is the
        # letter/digit/punctuation normalization output and is not rewritten.
        config = StopWordsConfig(mode="remove", scope="universal")
        result = normalize_detailed("أنا سعيد جداً اليوم", stop_words_config=config)
        assert result.normalized_text == "انا سعيد جدا اليوم"
        assert result.stop_words_removed == "سعيد"
        assert result.stop_words_found == {"انا", "جدا", "اليوم"}

    def test_dialect_target_coda(self) -> None:
        result_text = normalize("شلونك؟", dialect_target="coda")
        assert isinstance(result_text, str)

    def test_unknown_override_raises_type_error(self) -> None:
        with pytest.raises(TypeError):
            normalize("مرحبا", not_a_real_field=True)

    def test_unknown_preset_raises_value_error(self) -> None:
        with pytest.raises(ValueError):
            normalize("مرحبا", preset="bogus")


class TestNormalizeDetailed:
    def test_returns_normalization_result(self) -> None:
        result = normalize_detailed(TEXT_GLF)
        assert isinstance(result, NormalizationResult)

    def test_real_output_and_dialect(self) -> None:
        result = normalize_detailed(TEXT_GLF)
        assert result.normalized_text == TEXT_GLF_OUT
        assert result.dialect == "GLF"

    def test_agrees_with_normalize(self) -> None:
        for text in (TEXT_GLF, "مَرْحَبًا بالعالم", "الطالب في المدرسة"):
            assert normalize(text) == normalize_detailed(text).normalized_text

    def test_applied_steps_list(self) -> None:
        result = normalize_detailed(TEXT_GLF)
        assert isinstance(result.applied_steps, list)
        assert len(result.applied_steps) > 0

    def test_original_text_preserved(self) -> None:
        result = normalize_detailed(TEXT_GLF)
        assert result.original_text == TEXT_GLF

    def test_preset_and_overrides_pass_through(self) -> None:
        result = normalize_detailed("مَرْحَبًا", preset="deep", remove_diacritics=False)
        assert result.normalized_text == "مَرْحَبًا"


class TestErrorContract:
    def test_none_raises_invalid_text(self) -> None:
        with pytest.raises(InvalidTextError):
            normalize(None)  # type: ignore[arg-type]

    def test_int_raises_invalid_text(self) -> None:
        with pytest.raises(InvalidTextError):
            normalize(123)  # type: ignore[arg-type]

    def test_detailed_none_raises_invalid_text(self) -> None:
        with pytest.raises(InvalidTextError):
            normalize_detailed(None)  # type: ignore[arg-type]

    def test_exception_type_matches_pipeline(self) -> None:
        pipeline = ArabicNormalizationPipeline()
        with pytest.raises(InvalidTextError):
            pipeline.process(None)  # type: ignore[arg-type]


class TestPipelineParity:
    def test_identical_to_pipeline_process_standard(self) -> None:
        pipeline = ArabicNormalizationPipeline()
        expected = pipeline.process(TEXT_GLF).normalized_text
        assert normalize(TEXT_GLF) == expected

    def test_identical_to_from_preset_deep(self) -> None:
        pipeline = ArabicNormalizationPipeline.from_preset("deep")
        expected = pipeline.process("مَرْحَبًا بالعالم").normalized_text
        assert normalize("مَرْحَبًا بالعالم", preset="deep") == expected

    def test_describe_preset_matches(self) -> None:
        # The one-call path is exactly from_preset + process
        pipeline = ArabicNormalizationPipeline.from_preset("light")
        assert pipeline.describe()["preset"] == "light"


class TestImportSurface:
    def test_module_reexport(self) -> None:
        from aranorm.normalize import normalize as n1, normalize_detailed as nd1

        assert n1 is normalize
        assert nd1 is normalize_detailed

    def test_docstring_examples_are_doctests(self) -> None:
        import doctest
        import sys

        module = sys.modules["aranorm.normalize"]
        results = doctest.testmod(module, verbose=False)
        assert results.failed == 0
        assert results.attempted >= 10
