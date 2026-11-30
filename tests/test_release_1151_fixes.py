"""Regression tests for the 1.15.1 release fixes.

Covers:
- JSON serialization of results produced with stop words enabled (the
  ``social_media`` preset) — ``to_dict`` / ``to_json`` / ``from_dict`` and
  the code path the HTTP server uses for ``/v1/normalize`` and ``/v1/batch``.
- ``PipelineConfig`` explicit-argument precedence over preset defaults
  (constructor, ``from_preset``, ``from_dict`` round-trips, ``replace``).
- ``PipelineConfig.copy_with`` accepting nested config instances.
- ``ArabicKeyboardFixer`` documented examples.
"""

from __future__ import annotations

import dataclasses
import json

from aranorm import ArabicNormalizationPipeline, PipelineConfig
from aranorm.core.pipeline import NormalizationResult
from aranorm.core.stop_words_config import StopWordsConfig
from aranorm.utils.keyboard_fixer import ArabicKeyboardFixer

# ── 1. Stop-words JSON serialization (fixed in 1.15.1) ──────────────────


def test_to_json_with_social_media_preset() -> None:
    pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="social_media"))
    result = pipeline.process("شفت هالفديو 😂 https://youtube.com/x")

    payload = json.loads(result.to_json())  # used to raise TypeError
    assert payload["normalized_text"]
    metadata = payload["processing_metadata"]
    assert "stop_words_result" in metadata
    stop_words = metadata["stop_words_result"]
    assert isinstance(stop_words, dict)
    assert isinstance(stop_words["stop_words_found"], list)
    assert all(isinstance(word, str) for word in stop_words["stop_words_found"])


def test_to_dict_is_directly_json_dumpsable_with_stop_words() -> None:
    # This is the exact code path the HTTP server uses (_send_json).
    pipeline = ArabicNormalizationPipeline(
        PipelineConfig(stop_words_config=StopWordsConfig(mode="remove", scope="universal"))
    )
    result = pipeline.process("أنا ذهبت إلى السوق لكي أشتري بعض الفواكه")
    assert json.dumps(result.to_dict(), ensure_ascii=False)  # must not raise


def test_result_round_trip_with_stop_words_metadata() -> None:
    pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="social_media"))
    result = pipeline.process("شلونك حبيبي كيف الحال")

    restored = NormalizationResult.from_dict(json.loads(result.to_json()))
    assert restored.normalized_text == result.normalized_text
    assert restored.stop_words_found == result.stop_words_found
    # The embedded stop-words result round-trips as a plain dictionary.
    assert isinstance(restored.processing_metadata["stop_words_result"], dict)


def test_stop_words_result_to_dict_helper() -> None:
    from aranorm.processors.stop_words_processor import StopWordsProcessor

    processor = StopWordsProcessor(StopWordsConfig(mode="remove", scope="universal"))
    payload = processor.process_detailed("أنا ذهبت إلى السوق").to_dict()
    assert json.dumps(payload, ensure_ascii=False)
    assert isinstance(payload["stop_words_found"], list)


# ── 2. Explicit constructor arguments beat preset defaults ───────────────


def test_constructor_explicit_overrides_win_over_preset() -> None:
    assert PipelineConfig(preset="social_media", clean_emojis=False).clean_emojis is False
    assert PipelineConfig(preset="social_media", clean_mentions=False).clean_mentions is False
    assert PipelineConfig(preset="light", clean_urls=True).clean_urls is True
    assert PipelineConfig(preset="deep", normalize_repeated_chars=False).normalize_repeated_chars is False


def test_constructor_preset_defaults_still_apply() -> None:
    social = PipelineConfig(preset="social_media")
    assert social.clean_emojis is True
    assert social.clean_mentions is True
    assert social.stop_words_config is not None

    light = PipelineConfig(preset="light")
    assert light.clean_urls is False
    assert light.normalize_repeated_chars is False

    deep = PipelineConfig(preset="deep")
    assert deep.normalize_repeated_chars is True
    assert deep.clean_html is True


def test_explicit_none_stop_words_config_is_respected() -> None:
    assert PipelineConfig(preset="social_media", stop_words_config=None).stop_words_config is None


def test_explicit_stop_words_config_is_not_replaced() -> None:
    custom = StopWordsConfig(mode="count", scope="msa_only")
    config = PipelineConfig(preset="social_media", stop_words_config=custom)
    assert config.stop_words_config is custom


def test_from_preset_overrides_win() -> None:
    config = PipelineConfig.from_preset("social_media", clean_emojis=False)
    assert config.clean_emojis is False
    assert config.clean_mentions is True  # untouched preset default


def test_positional_preset_argument_still_supported() -> None:
    assert PipelineConfig("light").preset.value == "light"


def test_dataclasses_replace_preserves_explicit_values() -> None:
    config = dataclasses.replace(PipelineConfig(preset="social_media"), clean_emojis=False)
    assert config.clean_emojis is False


def test_from_dict_round_trip_keeps_overrides() -> None:
    config = PipelineConfig(preset="social_media", clean_emojis=False)
    assert PipelineConfig.from_dict(config.to_dict()).clean_emojis is False


def test_merge_still_overrides_preset_fields() -> None:
    config = PipelineConfig(preset="social_media").merge({"clean_emojis": False})
    assert config.clean_emojis is False
    assert config.clean_mentions is True


# ── 3. copy_with ─────────────────────────────────────────────────────────


def test_copy_with_overrides_win_over_preset() -> None:
    base = PipelineConfig(preset="social_media")
    variant = base.copy_with(clean_emojis=False)
    assert variant.clean_emojis is False
    assert variant.clean_mentions is True


def test_copy_with_accepts_nested_instances() -> None:
    stop_words = StopWordsConfig(mode="extract", scope="universal")
    variant = PipelineConfig(preset="standard").copy_with(stop_words_config=stop_words)
    assert variant.stop_words_config is stop_words


# ── 4. Keyboard fixer documented examples ────────────────────────────────


def test_keyboard_fixer_documented_examples() -> None:
    fixer = ArabicKeyboardFixer()
    assert fixer.fix_text("a;v hgp]de") == "شكر الحديث"
    assert ArabicKeyboardFixer(preserve_numbers=False).fix_text(";d4 hg9hg") == "كيف الحال"
