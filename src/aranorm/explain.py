"""Per-processor explanation of a normalization run.

The :func:`explain_normalization` function replays a real pipeline on real
input one processor at a time and records what every single processor did:
its name, its stage, whether it changed the text, and the before/after
strings.  The final text of the replay is identical to
``ArabicNormalizationPipeline.process(text).normalized_text`` for the same
configuration — explanation and execution can never drift apart.

Quick start::

    from aranorm import explain_normalization

    result = explain_normalization("مَرْحَبًا  بالعالم", preset="standard")
    print(result.preset)              # "standard"
    print(result.total_step_count)    # 15
    print(result.changed_step_count)  # 2
    for step in result.changed_steps():
        print(step.stage, step.name, step.before, "->", step.after)
    print(result.final_text)          # "مرحبا بالعالم"

Every step is a :class:`ExplainStep` record; the whole run is a
:class:`ExplainResult` that serializes to JSON for agents and CI logs.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional

from aranorm.core.base import ProcessorContext
from aranorm.core.config import DialectTarget, PipelineConfig, Preset
from aranorm.core.pipeline import ArabicNormalizationPipeline
from aranorm.utils.validators import validate_text

__all__ = ["ExplainStep", "ExplainResult", "explain_normalization"]


def _diff_summary(before: str, after: str) -> str:
    """Return a deterministic, human-readable one-line summary of a change.

    The summary states the size of the edited region (the common prefix and
    suffix are trimmed away) so it is stable across runs and never contains
    timestamps or other volatile data.
    """
    if before == after:
        return "unchanged"
    prefix = 0
    limit = min(len(before), len(after))
    while prefix < limit and before[prefix] == after[prefix]:
        prefix += 1
    suffix = 0
    while suffix < len(before) - prefix and suffix < len(after) - prefix:
        if before[len(before) - 1 - suffix] != after[len(after) - 1 - suffix]:
            break
        suffix += 1
    removed = len(before) - prefix - suffix
    added = len(after) - prefix - suffix
    return f"edited region: -{removed} chars, +{added} chars (length {len(before)} -> {len(after)})"


@dataclass
class ExplainStep:
    """One processor application inside a normalization replay.

    Attributes
    ----------
    stage:
        Pipeline stage the processor belongs to (``"cleaner"`` or
        ``"normalizer"``).
    name:
        The processor's registered name (for example ``normalize_alef``).
    changed:
        ``True`` when the processor modified the text.
    before:
        Text fed into this processor.
    after:
        Text produced by this processor.
    summary:
        Deterministic one-line description of the edit.
    """

    stage: str
    name: str
    changed: bool
    before: str
    after: str
    summary: str

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON-serializable dictionary of this step."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ExplainStep":
        """Rebuild an :class:`ExplainStep` from :meth:`to_dict` output."""
        return cls(
            stage=data["stage"],
            name=data["name"],
            changed=bool(data["changed"]),
            before=data["before"],
            after=data["after"],
            summary=data["summary"],
        )


@dataclass
class ExplainResult:
    """Full explanation of one normalization replay.

    Attributes
    ----------
    input_text:
        The validated (and hook-processed, when hooks exist) input text.
    preset:
        Preset label the pipeline ran with (``"standard"`` by default).
    final_text:
        The normalized text — identical to ``pipeline.process(input).normalized_text``.
    dialect:
        Dialect label identified for the final text (``None`` when unknown).
    dialect_confidence:
        Identifier confidence between 0 and 1 (``None`` when unknown).
    steps:
        Ordered :class:`ExplainStep` records, one per processor.
    msa_text:
        MSA-targeted variant when the pipeline has a dialect normalizer.
    coda_text:
        CODA-targeted variant when the pipeline has a dialect normalizer.
    stop_words_summary:
        Small JSON-safe summary of the stop-words stage when it is enabled.
    """

    input_text: str
    preset: str
    final_text: str
    dialect: Optional[str]
    dialect_confidence: Optional[float]
    steps: List[ExplainStep]
    msa_text: Optional[str] = None
    coda_text: Optional[str] = None
    stop_words_summary: Optional[Dict[str, Any]] = None

    @property
    def total_step_count(self) -> int:
        """Number of processors that ran."""
        return len(self.steps)

    @property
    def changed_step_count(self) -> int:
        """Number of processors that modified the text."""
        return sum(1 for step in self.steps if step.changed)

    def changed_steps(self) -> List[ExplainStep]:
        """Return only the steps that modified the text, in execution order."""
        return [step for step in self.steps if step.changed]

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON-serializable dictionary of the whole run."""
        return {
            "input_text": self.input_text,
            "preset": self.preset,
            "final_text": self.final_text,
            "dialect": self.dialect,
            "dialect_confidence": self.dialect_confidence,
            "total_step_count": self.total_step_count,
            "changed_step_count": self.changed_step_count,
            "steps": [step.to_dict() for step in self.steps],
            "msa_text": self.msa_text,
            "coda_text": self.coda_text,
            "stop_words_summary": self.stop_words_summary,
        }

    def to_json(self, indent: Optional[int] = 2, ensure_ascii: bool = False) -> str:
        """Serialize the run to a JSON string."""
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=ensure_ascii)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ExplainResult":
        """Rebuild an :class:`ExplainResult` from :meth:`to_dict` output."""
        return cls(
            input_text=data["input_text"],
            preset=data["preset"],
            final_text=data["final_text"],
            dialect=data["dialect"],
            dialect_confidence=data["dialect_confidence"],
            steps=[ExplainStep.from_dict(step) for step in data["steps"]],
            msa_text=data.get("msa_text"),
            coda_text=data.get("coda_text"),
            stop_words_summary=data.get("stop_words_summary"),
        )

    def __repr__(self) -> str:
        return (
            f"ExplainResult(preset={self.preset!r}, steps={self.total_step_count}, "
            f"changed={self.changed_step_count}, dialect={self.dialect!r})"
        )


def _preset_label(config: PipelineConfig) -> str:
    """Return a stable string label for the pipeline preset."""
    raw = config.preset
    if isinstance(raw, Preset):
        return raw.value
    return str(raw)


def explain_normalization(
    text: str,
    *,
    preset: Optional[str] = None,
    config: Optional[PipelineConfig] = None,
    pipeline: Optional[ArabicNormalizationPipeline] = None,
) -> ExplainResult:
    """Replay normalization one processor at a time and explain every step.

    The replay runs the *same* processors in the *same* order as
    :meth:`~aranorm.core.pipeline.ArabicNormalizationPipeline.process`, so the
    returned :attr:`ExplainResult.final_text` is exactly the pipeline's
    ``normalized_text`` for the same configuration and input.

    Parameters
    ----------
    text:
        Input Arabic string to explain.
    preset:
        Preset name (``"light"``, ``"standard"``, ``"deep"``,
        ``"social_media"``).  Ignored when *config* or *pipeline* is given.
    config:
        Full :class:`~aranorm.core.config.PipelineConfig` — overrides *preset*.
    pipeline:
        A pre-built pipeline — overrides both *config* and *preset* and is
        reused as-is (including its hooks and resource limits).

    Returns
    -------
    ExplainResult
        Per-processor trace with before/after texts and a final text that is
        byte-identical to the pipeline output.

    Raises
    ------
    InvalidTextError
        If *text* is not a string or violates the pipeline resource limits.

    Example
    -------
    >>> from aranorm import explain_normalization
    >>> result = explain_normalization("مَرْحَبًا  بالعالم", preset="standard")
    >>> result.changed_step_count > 0
    True
    """
    if pipeline is None:
        pipeline = ArabicNormalizationPipeline(config or PipelineConfig(preset=preset or "standard"))
    limits = pipeline.config.resource_limits
    current = validate_text(
        text,
        max_length=limits.max_text_length,
        reject_null_bytes=limits.reject_null_bytes,
    )
    if pipeline.hooks.before_process is not None:
        current = validate_text(
            pipeline.hooks.before_process(current),
            max_length=limits.max_text_length,
            reject_null_bytes=limits.reject_null_bytes,
        )
    original_text = current
    context = ProcessorContext()
    steps: List[ExplainStep] = []
    for stage_name, stage in (("cleaner", pipeline.cleaner), ("normalizer", pipeline.normalizer)):
        for processor in stage.processors:
            before = current
            after = processor.process(before, context)
            current = after
            changed = before != after
            steps.append(
                ExplainStep(
                    stage=stage_name,
                    name=processor.name,
                    changed=changed,
                    before=before,
                    after=after,
                    summary=_diff_summary(before, after),
                )
            )
    identification = pipeline.dialect_identifier.identify(current)
    msa_text: Optional[str] = None
    coda_text: Optional[str] = None
    if pipeline.dialect_normalizer is not None:
        target_text = pipeline.dialect_normalizer.process(current, context)
        if pipeline.config.dialect_target == DialectTarget.CODA:
            coda_text = target_text
        else:
            msa_text = target_text
    stop_words_summary: Optional[Dict[str, Any]] = None
    if pipeline.stop_words_stage is not None:
        pipeline.stop_words_stage.execute(current, context)
        sw_result = context.metadata.get("stop_words_result")
        if sw_result is not None:
            stop_words_summary = {
                "found": sorted(sw_result.stop_words_found),
                "removed_text": sw_result.stop_words_removed,
                "processed_text": sw_result.processed_text,
                "applied_steps": list(sw_result.applied_stop_words_steps),
            }
    return ExplainResult(
        input_text=original_text,
        preset=_preset_label(pipeline.config),
        final_text=current,
        dialect=identification.dialect_label,
        dialect_confidence=identification.confidence_score,
        steps=steps,
        msa_text=msa_text,
        coda_text=coda_text,
        stop_words_summary=stop_words_summary,
    )
