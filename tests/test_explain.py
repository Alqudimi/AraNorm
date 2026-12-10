"""Tests for the explain surface: per-processor normalization replay."""

from __future__ import annotations

import json

import pytest

from aranorm import PipelineConfig, StopWordsConfig, explain_normalization
from aranorm.core.pipeline import ArabicNormalizationPipeline
from aranorm.explain import ExplainResult, ExplainStep
from aranorm.exceptions import InvalidTextError

_TEXTS = [
    "مَرْحَبًا  بالعالم",
    "مرحبا!!!!!  بالعالمــ",
    "أستخدم الحاسوب الإلكتروني في إنشاء المواقع",
    "الرقم ٥ يحول إلى خمسة؟ لا 5 يبقى",
]
_PRESETS = ["standard", "deep"]


@pytest.mark.parametrize("text", _TEXTS)
@pytest.mark.parametrize("preset", _PRESETS)
def test_final_text_matches_pipeline_output(text: str, preset: str) -> None:
    """The replay's final text must equal the real pipeline's normalized text."""
    result = explain_normalization(text, preset=preset)
    pipeline = ArabicNormalizationPipeline(PipelineConfig(preset=preset))
    reference = pipeline.process(text)
    assert result.final_text == reference.normalized_text


@pytest.mark.parametrize("preset", _PRESETS)
def test_first_step_receives_the_input(preset: str) -> None:
    text = "مرحبا  بالعالم"
    result = explain_normalization(text, preset=preset)
    assert result.steps[0].before == text
    assert result.input_text == text


@pytest.mark.parametrize("preset", _PRESETS)
def test_changed_flag_is_consistent(preset: str) -> None:
    """``changed`` is exactly ``before != after`` for every step."""
    result = explain_normalization("مَرْحَبًا  بالعالم", preset=preset)
    for step in result.steps:
        assert step.changed == (step.before != step.after)
        if not step.changed:
            assert step.summary == "unchanged"
    # The chain is contiguous: every step starts where the previous one ended.
    for previous, nxt in zip(result.steps, result.steps[1:]):
        assert previous.after == nxt.before
    assert result.steps[-1].after == result.final_text


def test_changed_steps_returns_only_changed_in_order() -> None:
    result = explain_normalization("مَرْحَبًا  بالعالم", preset="standard")
    changed = result.changed_steps()
    assert all(step.changed for step in changed)
    assert changed == [step for step in result.steps if step.changed]
    assert result.changed_step_count == len(changed)
    assert result.total_step_count == len(result.steps)
    assert result.changed_step_count > 0


def test_to_dict_json_and_roundtrip() -> None:
    result = explain_normalization("أستخدم الحاسوب الإلكتروني", preset="standard")
    payload = result.to_dict()
    assert payload["total_step_count"] == result.total_step_count
    assert payload["changed_step_count"] == result.changed_step_count
    assert len(payload["steps"]) == result.total_step_count
    # JSON-serializable without ensure_ascii tricks
    encoded = result.to_json(indent=None)
    decoded = json.loads(encoded)
    assert decoded["final_text"] == result.final_text
    rebuilt = ExplainResult.from_dict(payload)
    assert rebuilt == result


def test_step_names_are_the_registered_processor_names() -> None:
    """Step names come from the processors that actually ran."""
    pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard"))
    cleaner_names = [p.name for p in pipeline.cleaner.processors]
    normalizer_names = [p.name for p in pipeline.normalizer.processors]
    result = explain_normalization("مرحبا  بالعالم", preset="standard")
    assert [s.name for s in result.steps if s.stage == "cleaner"] == cleaner_names
    assert [s.name for s in result.steps if s.stage == "normalizer"] == normalizer_names
    assert {s.stage for s in result.steps} == {"cleaner", "normalizer"}


def test_explain_step_from_dict_roundtrip() -> None:
    result = explain_normalization("مرحبا  بالعالم", preset="standard")
    step = result.steps[0]
    rebuilt = ExplainStep.from_dict(step.to_dict())
    assert rebuilt == step


@pytest.mark.parametrize("preset", ["light", "standard", "deep", "social_media"])
def test_preset_label_is_a_plain_string(preset: str) -> None:
    result = explain_normalization("مرحبا  بالعالم", preset=preset)
    assert result.preset == preset
    assert isinstance(result.preset, str)


def test_explain_with_custom_config() -> None:
    """A config that disables most processors yields fewer steps."""
    config = PipelineConfig(preset="light")
    result = explain_normalization("مرحبا  بالعالم", config=config)
    assert result.preset == "light"
    light_count = len(result.steps)
    deep = explain_normalization("مرحبا  بالعالم", preset="deep")
    assert deep.total_step_count >= light_count


def test_explain_with_prebuilt_pipeline_is_reused() -> None:
    pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard"))
    result = explain_normalization("مرحبا  بالعالم", pipeline=pipeline)
    reference = pipeline.process("مرحبا  بالعالم")
    assert result.final_text == reference.normalized_text
    # preset label follows the pipeline's own configuration
    assert result.preset == "standard"


def test_explain_rejects_non_string() -> None:
    with pytest.raises(InvalidTextError):
        explain_normalization(42)  # type: ignore[arg-type]


def test_explain_rejects_null_bytes() -> None:
    with pytest.raises(InvalidTextError):
        explain_normalization("مرحبا\x00بالعالم", preset="standard")


def test_explain_stop_words_stage_summary() -> None:
    """With a stop-words config the summary is attached but final text is untouched."""
    config = PipelineConfig(preset="standard", stop_words_config=StopWordsConfig(mode="remove", scope="universal"))
    text = "أنا سعيد جداً اليوم"
    result = explain_normalization(text, config=config)
    assert result.stop_words_summary is not None
    assert isinstance(result.stop_words_summary["found"], list)
    # The main chain is still byte-identical to the real pipeline output.
    pipeline = ArabicNormalizationPipeline(config)
    reference = pipeline.process(text)
    assert result.final_text == reference.normalized_text
    assert reference.stop_words_removed == result.stop_words_summary["removed_text"]


def test_explain_dialect_normalizer_target() -> None:
    """With dialect_target the target variant is reported, final text unchanged."""
    config = PipelineConfig(preset="standard", dialect_target="msa")
    text = "شلونك اليوم؟"
    result = explain_normalization(text, config=config)
    pipeline = ArabicNormalizationPipeline(config)
    reference = pipeline.process(text)
    assert result.final_text == reference.normalized_text
    assert result.msa_text == reference.msa_text
    assert result.coda_text is None


def test_diff_summary_is_deterministic() -> None:
    from aranorm.explain import _diff_summary

    assert _diff_summary("abc", "abc") == "unchanged"
    assert _diff_summary("abc", "abd") == "edited region: -1 chars, +1 chars (length 3 -> 3)"
    assert _diff_summary("abc", "abcxyz") == "edited region: -0 chars, +3 chars (length 3 -> 6)"
    # Deterministic: same inputs, same output, forever.
    assert _diff_summary("abc", "abd") == _diff_summary("abc", "abd")


def test_repr_is_stable_and_informative() -> None:
    result = explain_normalization("مَرْحَبًا  بالعالم", preset="standard")
    text = repr(result)
    assert text.startswith("ExplainResult(")
    assert "preset='standard'" in text
    assert f"steps={result.total_step_count}" in text
