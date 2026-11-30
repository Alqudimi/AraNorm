"""Example 18: Error handling, failure policies, and retries.

Demonstrates the exception hierarchy, input validation, the three batch
failure policies, fallback handlers, bounded retries, and graceful
degradation when optional dependencies are missing.
"""

import logging

from aranorm import (
    ArabicNormalizationPipeline,
    BatchProcessingError,
    BatchProcessingPolicy,
    BatchRetryPolicy,
    IntegrationUnavailableError,
    InvalidTextError,
    PipelineConfig,
)
from aranorm.exceptions import AraNormError
from aranorm.exceptions.errors import (
    ConfigurationError,
    DataLoadError,
    NormalizationError,
    ProcessorNotFoundError,
)
from aranorm.utils.validators import validate_text

# The pipeline logs one WARNING per failed batch item; silence it so this
# example's own output stays readable.
logging.getLogger("aranorm").setLevel(logging.CRITICAL)

pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="light"))
DIRTY_BATCH = ["أهلاً بكم", None, "شلونك حبيبي؟", 42]

# ── 1. The exception hierarchy ─────────────────────────────────────────────────
print("Exception hierarchy (all subclass AraNormError):")
for error_cls in (
    NormalizationError,
    InvalidTextError,
    ConfigurationError,
    ProcessorNotFoundError,
    DataLoadError,
    IntegrationUnavailableError,
    BatchProcessingError,
):
    print(f"  {error_cls.__name__:28} bases={[b.__name__ for b in error_cls.__bases__]}")
print(
    f"  catch-all works: issubclass(BatchProcessingError, AraNormError) "
    f"= {issubclass(BatchProcessingError, AraNormError)}"
)
print()

# ── 2. Input validation errors ─────────────────────────────────────────────────
try:
    pipeline.process(123)  # not a string
except InvalidTextError as error:
    print(f"process(123) → InvalidTextError: {error}")
try:
    validate_text("أهلاً\x00", reject_null_bytes=True)
except InvalidTextError as error:
    print(f"null byte     → InvalidTextError: {error}")
print()

# ── 3. Batch failure policies: fail_fast / collect / skip ──────────────────────
try:
    pipeline.process_batch(DIRTY_BATCH, policy=BatchProcessingPolicy(mode="fail_fast"))
except InvalidTextError as error:
    print(f"fail_fast: stops at the first bad item ({error})")
try:
    pipeline.process_batch(DIRTY_BATCH, policy=BatchProcessingPolicy(mode="collect"))
except BatchProcessingError as error:
    print(f"collect:  failed indices={error.failed_indices}, " f"partial results kept={len(error.results or [])}")
skipped = pipeline.process_batch(DIRTY_BATCH, policy=BatchProcessingPolicy(mode="skip"))
print(f"skip:     {len(skipped)}/{len(DIRTY_BATCH)} items returned")
print()


# ── 4. Graceful degradation with an on_error fallback handler ──────────────────
def fallback_text(index: int, text: str, error: Exception) -> str:
    """Substitute a placeholder for items that cannot be processed."""
    return "نص غير صالح"


salvaged = pipeline.process_batch(DIRTY_BATCH, on_error=fallback_text)
print(
    f"on_error fallback: {len(salvaged)}/{len(DIRTY_BATCH)} results, "
    f"item 1 normalized to {salvaged[1].normalized_text!r}"
)
print()


# ── 5. Bounded retries for transient failures ──────────────────────────────────
class FlakyPipeline(ArabicNormalizationPipeline):
    """Demo pipeline: one text always fails, one succeeds on the 2nd try."""

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.attempts: dict = {}

    def process(self, text: str):
        seen = self.attempts.get(text, 0) + 1
        self.attempts[text] = seen
        if text == "هذا العنصر معطّل دائماً":
            raise RuntimeError("permanent failure")
        if text == "هذا العنصر ينجح في المحاولة الثانية" and seen < 2:
            raise RuntimeError("transient failure")
        return super().process(text)


flaky = FlakyPipeline(PipelineConfig(preset="light"))
retry_texts = [
    "أهلاً بكم",
    "هذا العنصر ينجح في المحاولة الثانية",
    "هذا العنصر معطّل دائماً",
]
report = flaky.process_batch_retry(
    retry_texts,
    retry_policy=BatchRetryPolicy(max_retries=3, batch_size=8, n_workers=1),
)
print(f"Retry report: {report.retry_report}")
print(f"  succeeded texts: {[r.original_text for r in report.results]}")
print(f"  failed indices:  {report.failed_indices}")
print()

# ── 6. Optional integrations degrade gracefully ────────────────────────────────
try:
    from aranorm.models.dialect_id_model import DialectIDModel

    DialectIDModel().predict("شلونك؟")  # requires CAMeL Tools
except IntegrationUnavailableError as error:
    print(f"Optional model unavailable: {error}")
    print("  → catch IntegrationUnavailableError and fall back to the " "built-in heuristic (see example 11)")
