"""Example 11: Dialect identification and codafication.

Demonstrates heuristic dialect labeling, regional dialect-depth scoring,
rule-based CODA/MSA normalization, and the optional CAMeL Tools model.
"""

from aranorm import (
    ArabicNormalizationPipeline,
    IntegrationUnavailableError,
    PipelineConfig,
)
from aranorm.stages.dialect_id import DialectIdentifier
from aranorm.stages.dialect_norm import DialectNormalizer
from aranorm.utils.dialect_depth import DialectAnalyzer

SAMPLES = [
    "شلونك حبيبي؟ وايد زين",
    "إزيك عامل إيه النهاردة؟",
    "كيفك اليوم؟ شو بدك وين نروح",
    "شنو دابا؟ بزاف مزيان ياك",
    "أعلنت الشركة عن نتائجها المالية السنوية",
]

# ── 1. Heuristic dialect identification (dependency-free) ─────────────────────
identifier = DialectIdentifier()
print("Heuristic identification:")
for text in SAMPLES:
    result = identifier.identify(text)
    print(f"  {result.dialect_label:4} ({result.confidence_score:.0%}, " f"MSA={result.is_msa})  {text}")
print()

# ── 2. Dialect label + confidence straight from the pipeline ──────────────────
pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard"))
print("Pipeline detection:")
for result in pipeline.process_batch(SAMPLES):
    print(f"  {result.dialect:4} ({result.dialect_confidence:.0%})  " f"{result.original_text[:30]}")
print()

# ── 3. Regional dialect depth (density of regional markers) ───────────────────
analyzer = DialectAnalyzer()
print("Dialect depth analysis:")
for text, depth in zip(SAMPLES, analyzer.analyze_batch(SAMPLES)):
    if depth.is_dialectal:
        top = max(depth.region_scores, key=depth.region_scores.get)
        print(
            f"  {depth.dominant_region:9} strength={depth.dialect_strength:.2f} "
            f"({top} density {depth.region_scores[top]:.2f}) "
            f"markers={depth.marker_words}  {text[:24]}"
        )
    else:
        print(f"  {'none':9} (MSA or no regional markers)  {text[:24]}")
print()

# ── 4. CODA codafication: safe orthographic fixes ─────────────────────────────
coda = DialectNormalizer("coda")
noisy = "انشاءالله هاذا الامر مهم للاطفال والاب"
print("CODA codafication:")
print(f"  Before: {noisy}")
print(f"  After:  {coda.process(noisy)}")
print()

# ── 5. Dialect → MSA mapping via bundled dialect tables ───────────────────────
msa = DialectNormalizer("msa")
print("Dialect → MSA conversion:")
for text in ("شلونك وايد زين الحين", "شنو دابا بزاف"):
    print(f"  {text} → {msa.process(text)}")
print()

# ── 6. Pipeline-level dialect targets (coda_text / msa_text) ──────────────────
for target in ("coda", "msa"):
    targeted = ArabicNormalizationPipeline(PipelineConfig(preset="deep", dialect_target=target))
    result = targeted.process("شلونكم الحين؟ ابغى شيء زين")
    converted = result.coda_text if target == "coda" else result.msa_text
    print(f"dialect_target={target!r}: {converted}")
print()

# ── 7. Optional: neural dialect ID with CAMeL Tools ───────────────────────────
try:
    from aranorm.models.dialect_id_model import DialectIDModel

    model = DialectIDModel(supported_dialects=["GLF", "EGY", "MSA"])
    label, confidence = model.predict("شلونك حبيبي؟")
    print(f"CAMeL Tools prediction: {label} ({confidence:.0%})")
except IntegrationUnavailableError:
    print("CAMeL Tools is not installed — skipping the neural model section")
    print("Install with: pip install aranorm[camel]")
