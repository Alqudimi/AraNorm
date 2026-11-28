"""Example 20: The command-line interface.

Demonstrates every-day CLI commands (normalize, stopwords, analyze,
dialect, keywords, sentiment, readability, quality, info) run as
subprocesses without installing the package — the same entry point that
the `aranorm` console script uses after `pip install aranorm`.
"""

import os
import subprocess
import sys
from pathlib import Path

# Point the child interpreter at the in-repo package (not needed once
# the package is pip-installed).
SRC = Path(__file__).resolve().parents[1] / "src"
ENV = dict(os.environ)
ENV["PYTHONPATH"] = os.pathsep.join([str(SRC), ENV.get("PYTHONPATH", "")]).rstrip(os.pathsep)

TEXTS = {
    "normalize": "أهـلاً وَسَهـلاً بِكُم! https://example.com 😊",
    "stopwords": "أنا سعيد جداً اليوم لأنني أنجزت العمل",
    "analyze": "أعلن الرئيس عن خطة اقتصادية شاملة لتطوير البنية التحتية",
    "dialect": "شلونك حبيبي؟ وايد زين",
    "keywords": "الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المتعاقبة",
    "sentiment": "هذا المنتج رائع جداً وأنصح بشرائه",
    "readability": "التعليم أساس التقدم. الاستثمار في المدارس يبني المستقبل.",
    "quality": "الشركه اعلنت عن نتائجها الماليه للربع الثالث",
}


def run_cli(*args: str, max_lines: int = 6) -> int:
    """Run one CLI command and print a trimmed view of its output."""
    process = subprocess.run(
        [sys.executable, "-m", "aranorm.cli", *args],
        capture_output=True,
        text=True,
        env=ENV,
    )
    print(f"$ aranorm {' '.join(args)}")
    lines = process.stdout.splitlines()
    if not lines:
        lines = process.stderr.splitlines()
    for line in lines[:max_lines]:
        print(f"  {line[:88]}")
    if len(lines) > max_lines:
        print(f"  … ({len(lines) - max_lines} more lines)")
    return process.returncode


# ── 1. normalize (plain and --json) ────────────────────────────────────────────
print("── normalize ───────────────────────────────────────────────────────────")
run_cli("normalize", TEXTS["normalize"])
run_cli("normalize", TEXTS["normalize"], "--json")
print()

# ── 2. stopwords ───────────────────────────────────────────────────────────────
print("── stopwords ────────────────────────────────────────────────────────────")
run_cli("stopwords", TEXTS["stopwords"])
print()

# ── 3. analyze (text statistics) ───────────────────────────────────────────────
print("── analyze ──────────────────────────────────────────────────────────────")
run_cli("analyze", TEXTS["analyze"])
print()

# ── 4. dialect ─────────────────────────────────────────────────────────────────
print("── dialect ──────────────────────────────────────────────────────────────")
run_cli("dialect", TEXTS["dialect"], "--json")
print()

# ── 5. keywords ────────────────────────────────────────────────────────────────
print("── keywords ─────────────────────────────────────────────────────────────")
run_cli("keywords", TEXTS["keywords"], "--top-n", "3")
print()

# ── 6. sentiment ───────────────────────────────────────────────────────────────
print("── sentiment ────────────────────────────────────────────────────────────")
run_cli("sentiment", TEXTS["sentiment"])
print()

# ── 7. readability ─────────────────────────────────────────────────────────────
print("── readability ──────────────────────────────────────────────────────────")
run_cli("readability", TEXTS["readability"])
print()

# ── 8. quality ─────────────────────────────────────────────────────────────────
print("── quality ──────────────────────────────────────────────────────────────")
run_cli("quality", TEXTS["quality"])
print()

# ── 9. info --json (library version and stop-word registry stats) ──────────────
print("── info --json ──────────────────────────────────────────────────────────")
run_cli("info", "--json", max_lines=8)
print()

# ── 10. Exit codes: success and usage errors ──────────────────────────────────
print("── exit codes ───────────────────────────────────────────────────────────")
ok = run_cli("version")
bad = subprocess.run(
    [sys.executable, "-m", "aranorm.cli", "no-such-command"],
    capture_output=True,
    text=True,
    env=ENV,
)
print(f"  exit code of unknown command: {bad.returncode} " f"(0 = success above, 2 = argparse usage error)")
