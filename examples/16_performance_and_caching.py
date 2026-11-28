"""Example 16: Performance — caching, chunking, progress, and preset timing.

Demonstrates the LRU result cache, token-budgeted chunking for long
documents, batch progress callbacks, and a quick preset speed comparison.
"""

import time

from aranorm import ArabicNormalizationPipeline, PipelineConfig
from aranorm.utils.cache import NormalizationCache
from aranorm.utils.chunker import TextChunker
from aranorm.utils.progress import ConsoleProgressCallback, ProgressCallback

TEXTS = [
    "أهلاً وسهلاً بكم في المؤتمر السنوي للغة العربية",
    "شلونكم اليوم يا أهل الخليج؟ وايد زين",
    "إزيك عامل إيه النهاردة يا صديقي؟",
    "الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات",
] * 6

# ── 1. LRU result cache: identical strings are processed only once ────────────
pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard"))
cache = NormalizationCache(pipeline, maxsize=128)
cache.process(TEXTS[0])  # miss
cache.process(TEXTS[0])  # hit
cache.process_batch(TEXTS[:8])  # 4 misses + 4 hits
print(f"Cache stats: {cache.stats()}")
print(f"  size={len(cache)}, contains first text: {TEXTS[0] in cache}")
cache.invalidate(TEXTS[0])
print(f"  after invalidate: {cache.stats()['size']} entries")
print()

# ── 2. Cached vs. uncached throughput ──────────────────────────────────────────
start = time.perf_counter()
pipeline.process_batch(TEXTS)
uncached_ms = (time.perf_counter() - start) * 1000
start = time.perf_counter()
cache.process_batch(TEXTS)  # everything is cached now
cached_ms = (time.perf_counter() - start) * 1000
print(
    f"Batch of {len(TEXTS)} texts: uncached {uncached_ms:.1f} ms, "
    f"cached {cached_ms:.1f} ms ({uncached_ms / max(cached_ms, 0.001):.0f}x)"
)
print()

# ── 3. Chunking long documents on token budgets ────────────────────────────────
long_text = ". ".join(f"الجملة رقم {i} تتحدث عن تطور الاقتصاد والتعليم في المنطقة العربية" for i in range(1, 61))
chunker = TextChunker(max_tokens=40, overlap_tokens=5)
chunks = chunker.chunk(long_text)
print(f"Chunker: {len(chunks)} chunks for a {len(long_text.split())}-token document")
first, second = chunks[0], chunks[1]
print(f"  chunk 0: tokens={first.token_count} span=({first.char_start}," f"{first.char_end}) last={first.is_last}")
print(f"  chunk 1: tokens={second.token_count} (first 5 tokens repeat the " f"previous chunk's tail)")
result = pipeline.process_long_text(long_text, max_chunk_tokens=40)
print(f"  process_long_text → {len(result.normalized_text.split())} tokens, " f"{result.processing_time_ms:.1f} ms")
print()

# ── 4. Progress callbacks during batch processing ──────────────────────────────


class CountingCallback(ProgressCallback):
    """Minimal callback that counts items without printing a bar."""

    def __init__(self) -> None:
        self.started = self.finished = self.items = self.failures = 0

    def on_start(self, total: int) -> None:
        self.started = total

    def on_item(self, index: int, text: str, success: bool) -> None:
        self.items += 1
        if not success:
            self.failures += 1

    def on_finish(self) -> None:
        self.finished = self.items


counting = CountingCallback()
pipeline.process_batch(TEXTS[:12], progress_callback=counting)
print(f"Custom callback: started={counting.started}, items={counting.items}, " f"failures={counting.failures}")
print("ConsoleProgressCallback (renders to stderr):")
pipeline.process_batch(TEXTS[:12], progress_callback=ConsoleProgressCallback(total=12, width=20))
print()

# ── 5. Preset speed comparison ─────────────────────────────────────────────────
print("Preset timing (median of 3 runs over the 24-text batch):")
for preset in ("light", "standard", "deep"):
    preset_pipeline = ArabicNormalizationPipeline(PipelineConfig(preset=preset))
    preset_pipeline.process("تسخين")  # warm-up: load data files once
    timings = []
    for _ in range(3):
        start = time.perf_counter()
        preset_pipeline.process_batch(TEXTS)
        timings.append((time.perf_counter() - start) * 1000)
    print(f"  {preset:12} {sorted(timings)[1]:6.1f} ms/batch")
