"""Example 15: Exporters and operational reports.

Demonstrates writing normalization results to CSV/JSON/JSONL (batch and
streaming), pipeline metrics, configuration snapshots, and the spelling
report as JSON.
"""

import json
import tempfile
from pathlib import Path

from aranorm import ArabicNormalizationPipeline, PipelineConfig
from aranorm.analysis.spelling_report import analyze_spelling
from aranorm.core.metrics import ProcessingMetrics, ProcessingMetricsSnapshot
from aranorm.core.snapshot import PipelineSnapshot
from aranorm.utils.exporters import BatchExporter, export_jsonl

TEXTS = [
    "أهلاً وسهلاً بكم في المؤتمر السنوي https://example.com",
    "شلونكم اليوم يا أهل الخليج؟",
    "إزيك عامل إيه النهاردة؟",
    "الشركه بلغت الأرباح مليون ريال بزياده",
]

pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard"))
results = pipeline.process_batch(TEXTS)

# ── 1. BatchExporter: CSV / JSON / JSONL files ─────────────────────────────────
tmp = Path(tempfile.mkdtemp(prefix="aranorm-export-"))
exporter = BatchExporter(results)
exporter.to_csv(tmp / "results.csv")  # utf-8-sig → Excel-friendly
exporter.to_json(tmp / "results.json")
exporter.to_jsonl(tmp / "results.jsonl")
print("BatchExporter wrote:")
for path in sorted(tmp.iterdir()):
    print(f"  {path.name:14} {path.stat().st_size:5} bytes")
print()

# ── 2. In-memory CSV and JSONL strings ────────────────────────────────────────
print("CSV preview:")
for line in exporter.to_csv_string().splitlines()[:3]:
    print(f"  {line[:80]}")
jsonl_lines = exporter.to_jsonl_string().splitlines()
print(f"JSONL: {len(jsonl_lines)} lines, first keys: " f"{list(json.loads(jsonl_lines[0]))[:4]}")
print()


# ── 3. Streaming export from a generator (constant memory) ────────────────────
def slow_corpora():
    yield from TEXTS


count = export_jsonl(
    (pipeline.process(text) for text in slow_corpora()),
    tmp / "stream.jsonl",
    fields=["original_text", "normalized_text", "dialect"],
)
print(f"Streaming export_jsonl: {count} rows (3 fields per row)")
print()

# ── 4. Operational metrics: counters, snapshots, JSON round-trip ──────────────
metrics = ProcessingMetrics()
for result in results:
    metrics.record(success=True, elapsed_ms=result.processing_time_ms or 0.1)
metrics.record(success=False, elapsed_ms=2.0)
snapshot = metrics.snapshot()
print(
    f"Metrics: {snapshot.total_items} items, {snapshot.succeeded} ok, "
    f"{snapshot.failed} failed, {snapshot.throughput_per_second:.0f}/s"
)
restored = ProcessingMetricsSnapshot.from_json(snapshot.to_json())
print(f"Round-trip via JSON: total_items={restored.total_items} " f"(schema v{restored.SCHEMA_VERSION})")
pipeline_snapshot = pipeline.metrics_snapshot()
print(
    f"Pipeline counters: {pipeline_snapshot.total_items} processed, "
    f"{pipeline_snapshot.average_time_ms:.2f} ms/item avg"
)
print()

# ── 5. Pipeline configuration snapshots (save / load / diff) ──────────────────
first = PipelineSnapshot(
    config=PipelineConfig(preset="standard").to_dict(),
    stage_order=["cleaner", "normalizer"],
    metadata={"creator": "example-15"},
)
saved_path = first.save(str(tmp / "snapshot.json"))
loaded = PipelineSnapshot.load(saved_path)
second = PipelineSnapshot(config=PipelineConfig(preset="deep").to_dict())
changes = loaded.diff(second)["config_changes"]
print(f"Snapshot saved to: {Path(saved_path).name}")
print(f"Round-trip equal:  {loaded == first}")
print(f"Diff vs 'deep' preset: {sorted(changes)[:3]} changed keys")
print()

# ── 6. Spelling report as a JSON payload ───────────────────────────────────────
report = analyze_spelling("مسئول الاعلان عن الحدث الاهمية هذا الاسبوع")
print(f"Spelling report: {report.spelling_issues_found} issues in " f"{report.total_words} words → JSON payload:")
print(f"  {report.to_json(indent=None)[:80]}...")
