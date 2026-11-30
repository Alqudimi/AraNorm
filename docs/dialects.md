# Dialects & Codafication Guide — اللهجات والتقنين

Real-world Arabic is not one language: a tweet from Cairo, a WhatsApp message from Riyadh, and a news article share a script but not a vocabulary. AraNorm v1.16.2 treats dialects as a first-class concern with three coordinated, dependency-free capabilities — **dialect identification** (which variety is this?), **codafication / taqnin التقنين** (mapping dialectal wording toward MSA or a consistent CODA-style orthography), and **dialect-aware stop words** — plus optional model upgrades via CAMeL Tools and Transformers.

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig

pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="deep", dialect_target="msa"))
result = pipeline.process("شلونك يا خوي وايد زين دلوقتي")

result.dialect             # "GLF" — detected dialect label
result.dialect_confidence  # 0.95
result.normalized_text     # dialect preserved by the base pipeline
result.msa_text            # "كيف حالك يا خوي كثير جيد الآن" — dialect → MSA
```

## Why dialect handling matters

Most Arabic NLP resources — corpora, stemmers, topic models, machine translation — are built on Modern Standard Arabic (MSA, الفصحى). Most Arabic *users* write in a regional variety: Egyptian dominates film and social media, Gulf and Levantine drive large online communities, and Maghrebi text often mixes in French spelling conventions. The consequences for a normalization pipeline:

- **Vocabulary mismatch** — `وايد` ("very", Gulf), `كتير` (Levant/Egypt), `بزاف` (Maghreb), and `برشا` (Tunisia) all mean كثير. Stop-word lists and keyword extractors tuned on MSA miss them entirely.
- **Orthographic drift** — dialectal writing drops hamzas (`اكتر` → أكثر), merges words (`انشاءالله` → إن شاء الله), and uses non-standard letters (گ and چ in Gulf/Iraqi transliterations of g/ch sounds).
- **Downstream model robustness** — search, classification, and MT systems degrade when dialect words leak through untouched; over-aggressive normalization to MSA destroys the very signal that identifies the speaker's region.

## Supported dialects

Dialect labels follow the CAMeL Tools schema (uppercase ISO-like codes). `ALL_DIALECT_LABELS` in `aranorm/stages/dialect_id.py` defines ten labels; the built-in heuristic ships lexical markers for all of them.

| Code | Variety | Region / countries | ID markers | Stop-word list | Dialect→MSA mappings |
|------|---------|--------------------|-----------:|----------------|---------------------:|
| `EGY` | Egyptian | Egypt | 33 | ✅ `egy.txt` (102 words) | 73 |
| `GLF` | Gulf | Saudi Arabia, UAE, Kuwait, Bahrain, Qatar, Oman | 25 | ✅ `glf.txt` (67 words) | 47 |
| `LEV` | Levantine | Syria, Lebanon, Palestine, Jordan | 25 | ✅ `lev.txt` (51 words) | 45 |
| `IRQ` | Iraqi | Iraq | 14 | ✅ `irq.txt` (43 words) | 31 |
| `NOR` | North African | Algeria, Libya, Morocco | 18 | ✅ `nor.txt` (46 words) | 35 |
| `TUN` | Tunisian | Tunisia | 16 | ✅ `tun.txt` (48 words) | 30 |
| `YEM` | Yemeni | Yemen | 12 | ✅ `yem.txt` (40 words) | 16 |
| `MSA` | Modern Standard | pan-Arab (Fus-ha) | 21 | ✅ `msa.txt` (715 words) | 15 |
| `SDN` | Sudanese | Sudan | 19 | ⚠️ `sdn.txt` ships but is **not wired** to the stop-word registry | — |
| `MTN` | Mauritanian | Mauritania | 8 | — | — |

Notes on the table:

- **Stop-word counts** come from `aranorm info` (the registry in `aranorm/core/stop_words_registry.py` maps only EGY, GLF, LEV, IRQ, NOR, TUN, YEM to files). See [Stop words](stopwords.md).
- **Mapping counts** are the per-dialect entries in `data/dialect_mappings.json` — 292 in total (EGY 73 + GLF 47 + LEV 45 + IRQ 31 + NOR 35 + TUN 30 + YEM 16 + MSA 15). SDN and MTN can be *identified* but have no bundled mappings; for reliable Sudanese/Mauritanian handling, restrict `supported_dialects` or use the CAMeL backend.

> **Tip:** `MTN` markers are intentionally few (`دوبا`, `اشنو`, `آشكو`…). For ten-label accuracy above 90 % on MADAR-style data, install the optional backend: `pip install "aranorm[camel]"`.

## Automatic dialect identification

`DialectIdentifier` (in `aranorm/stages/dialect_id.py`) classifies a text and returns an immutable `DialectIdentification` dataclass:

```python
from aranorm.stages.dialect_id import DialectIdentifier

identifier = DialectIdentifier()
result = identifier.identify("شلونك يا صاحبي شخبارك وايد زين")

result.dialect_label      # "GLF"
result.confidence_score   # 0.95
result.is_msa             # False
result.dialect            # "GLF" — backward-compatible alias for dialect_label
```

### How the heuristic works

The default path is a **weighted lexical marker** scorer — deterministic and dependency-free:

1. Each dialect has a marker table of `(marker, weight)` pairs with weights 1–3. High-weight markers are strong discriminators (e.g. `دلوقتي` → 3 for EGY, `وايد` → 3 for GLF); weight-1 markers (`مش`, `بس`, `هذا`) are common but weaker.
2. Markers are counted only when they occupy a **complete token**. The matcher uses Arabic-letter boundary assertions (`(?<![\u0621-\u064A])marker(?![\u0621-\u064A])`), so `شلونك` scores the `شلونك` marker but does *not* double-count the shorter `شلون`. Spaces inside multi-word markers (`ما أدري`, `يعطيك العافية`, `علاوة على ذلك`) match any whitespace run.
3. Each dialect's score is `Σ (weight × marker occurrences)`. The highest-scoring dialect wins.
4. **Confidence** rewards both absolute score and separation from the runner-up:

   `confidence = min(0.95, 0.55 + gap × 0.05 + top_score × 0.02)`

   where `gap` is the winner's score minus the second-place score (the full score when only one dialect matched). Confidence is capped at 0.95 and floored at 0.55 whenever any marker hits.

```python
identifier.identify("شلونك")
# ("GLF", 0.66) — شلونك is a GLF-3 marker but also an IRQ-2 marker → small gap

identifier.identify("شلونك شخبارك وايد زين الحين")
# ("GLF", 0.95) — five GLF markers, no competition
```

### Fallbacks and edge cases

| Input | Result | Why |
|-------|--------|-----|
| Empty or non-Arabic text | `("UNK", 0.0, False)` | No Arabic characters → nothing to score |
| Arabic text with **zero** marker hits | `("MSA", 0.40, True)` | Conservative default: unmarked Arabic is assumed standard |
| MSA discourse markers (`الذي`, `وبالتالي`, `علاوة على ذلك`…) | `("MSA", ~0.62, True)` | MSA has its own marker table |
| Mixed MSA + dialect sentences | Dialect usually wins | Only the dialect words carry regional markers; e.g. `"أعتقد أن الوضع دلوقتي أصبح أفضل"` → `EGY` at 0.71 (the MSA marker `أن` competes; via the full pipeline, hamza normalization removes it and confidence rises to 0.76) |

The `is_msa` flag is simply `label == "MSA"` — a quick boolean for routing MSA text away from codafication entirely.

### Restricting the candidate set

Pass `supported_dialects` to score only the labels you expect. Markers from out-of-scope dialects are ignored, which sharpens confidence on in-scope text:

```python
from aranorm.stages.dialect_id import DialectIdentifier

egy_only = DialectIdentifier(supported_dialects=["EGY"])
egy_only.identify("إزاي حالك يا باشا دلوقتي")   # ("EGY", 0.95, False)
egy_only.identify("شلونك وايد زين")             # ("MSA", 0.40, True) — GLF out of scope
```

> **Tip:** The pipeline constructor applies this automatically: `PipelineConfig(supported_dialects=["EGY"])` is forwarded to the pipeline's internal `DialectIdentifier`.

## Dialect depth analysis

While `DialectIdentifier` answers "which dialect *label*?", `aranorm.utils.dialect_depth` answers "how *deeply* dialectal is this text, and from which region?" It scores four macro-regions — `gulf`, `levant`, `egyptian`, `maghrebi` — by **marker density** (marker hits per Arabic word) and returns a profile rather than a hard label:

```python
from aranorm.utils.dialect_depth import analyze_dialect, DialectAnalyzer

result = analyze_dialect("شنو دابا، بزاف مزيان ياك")

result.dominant_region    # "maghrebi"
result.region_scores      # {"gulf": 0.0, "levant": 0.0, "egyptian": 0.0, "maghrebi": 1.0}
result.region_hits        # {"gulf": 0, "levant": 0, "egyptian": 0, "maghrebi": 5}
result.marker_words       # ["شنو", "دابا", "بزاف", "مزيان", "ياك"]
result.word_count         # 5
result.is_dialectal       # True (dominant_region != "none")
result.dialect_strength   # 1.0 — max regional density, capped at 1.0
result.to_dict()          # JSON-ready with scores rounded to 4 decimals
```

A region must reach the density threshold (default `0.06`, i.e. 6 marker hits per 100 words) to be a candidate; if none does — typical for clean MSA — `dominant_region` is `"none"` and `is_dialectal` is `False`. Tokens are normalized before matching (diacritics stripped, `أ إ آ` folded to `ا`), so hamza variants of a marker still count.

Use `DialectAnalyzer` when you need a custom threshold, or `analyze_batch` for lists:

```python
from aranorm.utils.dialect_depth import DialectAnalyzer

analyzer = DialectAnalyzer(region_threshold=0.10)
result = analyzer.analyze("إزاي إيه دلوقتي كده أوي خالص")
result.dominant_region, result.region_scores["egyptian"]  # ("egyptian", 0.5)

for r in analyzer.analyze_batch(["شنو دابا", "شلونك زين"]):
    print(r.dominant_region, r.dialect_strength)   # maghrebi 1.0, then levant 0.5
```

> **Tip:** Depth analysis and label identification complement each other: use `DialectIdentifier` to tag a document with one code, and `analyze_dialect`'s `region_scores` to see mixed-region text (e.g. Maghrebi expats writing Gulf slang) or to rank how dialectal a corpus is before deciding whether codafication is worth it.

## Codafication (تقنين)

Codafication converts dialectal text toward a target form. `DialectNormalizer` (in `aranorm/stages/dialect_norm.py`) routes to one of two rule-based strategies:

```python
from aranorm.stages.dialect_norm import DialectNormalizer

to_coda = DialectNormalizer("coda")
to_msa = DialectNormalizer("msa")

to_coda.process("هاذا الاشياء انشاءالله اكثر")
# "هذا الأشياء إن شاء الله أكثر" — orthographic repairs only

to_msa.process("شلونك وايد زين دلوقتي")
# "كيف حالك كثير جيد الآن" — dialect vocabulary → MSA
```

Only `"coda"` and `"msa"` are valid targets; anything else raises `ValueError: unsupported dialect target '…'; choose from ['coda', 'msa']`.

### The `"coda"` strategy — orthographic repair

`RuleBasedCODAStrategy` applies 27 conservative, unambiguous whole-word fixes: restoring dropped hamzas and correcting common colloquial spellings, without touching dialect *vocabulary*. A representative sample:

| Colloquial | CODA-corrected | Class of fix |
|------------|----------------|--------------|
| `هاذا` / `هاذه` / `هاذي` | `هذا` / `هذه` / `هذه` | inflated ها-demonstratives |
| `انشاءالله` / `انشالله` / `إنشالله` | `إن شاء الله` | merged religious phrases |
| `ماشاءالله` | `ما شاء الله` | merged religious phrases |
| `الاشياء` / `الاطفال` / `الامر` | `الأشياء` / `الأطفال` / `الأمر` | dropped hamza after ال |
| `الاخ` / `الاخت` / `الاب` / `الام` | `الأخ` / `الأخت` / `الأب` / `الأم` | dropped hamza on kinship terms |
| `اكل` / `امل` / `اكثر` / `اقل` / `اهم` | `أكل` / `أمل` / `أكثر` / `أقل` / `أهم` | dropped initial hamza |

The result keeps the writer's dialect wording but makes it orthographically consistent — the right choice when the downstream consumer *wants* dialect (chatbots, sociolinguistics).

### The `"msa"` strategy — lexical mapping

`RuleBasedMSAStrategy` merges every dialect table in `data/dialect_mappings.json` into one lookup, then applies the mappings **longest-source-first** (so `شو بدك` is replaced before `بدك`, and `مش عارف` before `مش`). Mappings are applied as whole words only — see [the whole-word rule](#the-whole-word-rule) below.

Representative real mappings from `data/dialect_mappings.json`:

| Dialect | Dialectal | MSA |
|---------|-----------|-----|
| EGY | `دلوقتي` | `الآن` |
| EGY | `ازاي` / `إزاي` | `كيف` |
| EGY | `ليه` | `لماذا` |
| EGY | `عايز` / `عاوز` | `يريد` |
| EGY | `مش` | `ليس` |
| EGY | `إيه` / `ايه` | `ما` |
| EGY | `فين` | `أين` |
| EGY | `أوي` | `جداً` |
| GLF | `شلونك` | `كيف حالك` |
| GLF | `شخبارك` | `ما أخبارك` |
| GLF | `وايد` | `كثير` |
| GLF | `الحين` | `الآن` |
| GLF | `ليش` | `لماذا` |
| GLF | `زين` / `خوش` | `جيد` |
| LEV | `شو` | `ماذا` |
| LEV | `كيفك` | `كيف حالك` |
| LEV | `هلق` / `هلأ` | `الآن` |
| LEV | `بدي` | `أريد` |
| LEV | `منيح` | `جيد` |
| LEV | `هيك` | `هكذا` |
| IRQ | `هواية` | `كثير` |
| IRQ | `أكو` / `ماكو` | `يوجد` / `لا يوجد` |
| IRQ | `گلت` / `گال` | `قلت` / `قال` |
| IRQ | `چون` | `لأن` |
| NOR | `بزاف` | `كثير` |
| NOR | `شنو` | `ماذا` |
| NOR | `ديال` | `خاص بـ` |
| NOR | `كيفاش` | `كيف` |
| NOR | `علاش` | `لماذا` |
| NOR | `دابا` | `الآن` |
| TUN | `برشا` / `ياسر` | `كثير` |
| TUN | `شنوة` | `ماذا` |
| TUN | `وقتاش` | `متى` |
| TUN | `مانجمش` | `لا أستطيع` |
| TUN | `موش` | `ليس` |
| YEM | `أيش` / `إيش` / `وش` | `ماذا` |
| YEM | `يمة` | `يا أمي` |
| YEM | `شفيك` | `ما بك` |
| MSA | `بيد أن` | `غير أن` |
| MSA | `ناهيك عن` | `فضلاً عن` |
| MSA | `وعليه` | `وبناء على ذلك` |

The MSA entries are formal-connector paraphrases (register smoothing) applied regardless of the detected dialect; EGY contributes the largest table, including multi-word idioms such as `مش عارف` → `لا أعرف` and `على طول` → `دائماً / مباشرة`.

### The whole-word rule

Every replacement — in both strategies — fires only when the source stands as a **complete word**, enforced with `(?<!\S)source(?!\S)` lookarounds (any non-whitespace run counts as a word; matches must sit at whitespace or string edges). This prevents mangled substrings, but it also means cliticized forms are *not* converted:

```python
from aranorm.stages.dialect_norm import DialectNormalizer

to_coda = DialectNormalizer("coda")
to_coda.process("انشاءالله")    # "إن شاء الله" — standalone word ✅
to_coda.process("بالانشاءالله")  # unchanged — glued to the بال prefix ❌

to_msa = DialectNormalizer("msa")
to_msa.process("شلونك")         # "كيف حالك" ✅
to_msa.process("والشلونك")      # unchanged — cliticized و prefix ❌
```

If your corpus attaches prefixes (و، ف، ب، ال…) to mapping sources, pre-split them or add the cliticized variant via a custom mapping (below).

### Adding custom mappings

`DialectNormalizer` accepts plug-in strategies for either target. Subclass `RuleBasedMSAStrategy` (or `DialectStrategy` for from-scratch logic) and pass it in:

```python
import re

from aranorm.stages.dialect_norm import DialectNormalizer, RuleBasedMSAStrategy


class ExtendedMSAStrategy(RuleBasedMSAStrategy):
    """Bundled 292 mappings plus project-specific entries."""

    EXTRA_MAPPINGS = [
        ("يا هلا", "أهلاً"),
        ("مبروك عليكم", "تهانينا"),
    ]

    def normalize(self, text: str) -> str:
        text = super().normalize(text)          # bundled tables first
        for source, target in self.EXTRA_MAPPINGS:
            pattern = r"(?<!\S)" + re.escape(source) + r"(?!\S)"  # whole-word
            text = re.sub(pattern, target, text)
        return text


to_msa = DialectNormalizer("msa", msa_strategy=ExtendedMSAStrategy())
to_msa.process("يا هلا شلونك مبروك عليكم")
# "أهلاً كيف حالك تهانينا"
```

`coda_strategy` accepts an equivalent strategy for the `"coda"` target. For neural quality, `ModelDialectStrategy(model_name)` and the `CODAModel` wrapper load any Hugging Face Seq2Seq model — see [Models](models.md); they require the `ml` extra (`pip install "aranorm[ml]"`).

## Pipeline integration

Dialect behavior is controlled by two `PipelineConfig` options:

| Option | Type / choices | Default | Effect |
|--------|----------------|---------|--------|
| `dialect_target` | `"none"` \| `"coda"` \| `"msa"` (or `DialectTarget` enum) | `"none"` | `none` keeps the dialect as written; `coda`/`msa` add a `DialectNormalizer` stage after orthographic normalization |
| `supported_dialects` | `Optional[List[str]]` of dialect codes | `None` (all labels) | Restricts the internal `DialectIdentifier` to the given labels |

Dialect identification itself **always runs** — `result.dialect` and `result.dialect_confidence` are populated on every result — while the conversion stage only exists when `dialect_target` is set:

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig

# 1) Dialect preserved (default) — detect only
r = ArabicNormalizationPipeline(PipelineConfig()).process("شلونك وايد زين")
r.dialect, r.dialect_confidence   # ("GLF", 0.95)
r.coda_text, r.msa_text           # (None, None) — no target configured

# 2) CODA target — repairs orthography, keeps dialect words
r = ArabicNormalizationPipeline(PipelineConfig(dialect_target="coda")).process("هاذا الاشياء انشاءالله")
r.coda_text, r.msa_text   # ("هذا الأشياء إن شاء الله", None) — msa_text stays None
```

The `NormalizationResult` fields and their convenience aliases:

| Field / property | Populated when | Example |
|------------------|----------------|---------|
| `dialect` (alias `dialect_label`) | always | `"GLF"` |
| `dialect_confidence` (alias `confidence_score`) | always | `0.95` |
| `is_msa` | always | `False` |
| `coda_text` | `dialect_target="coda"` | `"هذا الأشياء إن شاء الله"` |
| `msa_text` | `dialect_target="msa"` | `"كيف حالك كثير جيد الآن"` |
| `applied_steps` | always | includes `normalize_to_coda` / `normalize_to_msa` |

For programmatic assembly, `PipelineBuilder` exposes the same knobs:

```python
from aranorm.core.pipeline import PipelineBuilder

pipeline = PipelineBuilder().add_cleaner().add_normalizer().add_dialect_processor(
    normalize_to="msa", supported_dialects=["EGY", "GLF"]
).build()
result = pipeline.process("هاذا الانشاءالله شلونك")
result.msa_text is not None   # MSA target was chosen
```

`pipeline.describe()` reports the resolved `dialect_target`, and invalid targets are rejected at construction time. See [Configuration](configuration.md) for the full option catalog.

## The DialectIDModel class (CAMeL backend)

For label-level accuracy above 90 % on MADAR-style benchmarks, `aranorm.models.DialectIDModel` wraps CAMeL Tools' pretrained identifier. It is **optional**: without `camel-tools` installed, `predict` raises `IntegrationUnavailableError`, so guard the import path:

```python
from aranorm.exceptions import IntegrationUnavailableError
from aranorm.models import DialectIDModel

try:
    model = DialectIDModel(supported_dialects=["EGY", "GLF", "LEV", "MSA"])
    label, confidence = model.predict("شلونك شخبارك وايد زين")
    # ("GLF", 0.9x) — CAMeL's neural identifier
except IntegrationUnavailableError:
    from aranorm.stages.dialect_id import DialectIdentifier  # heuristic fallback
    fallback = DialectIdentifier().identify("شلونك شخبارك وايد زين")
    label, confidence = fallback.dialect_label, fallback.confidence_score
```

The CAMeL model loads lazily on the first `predict` call; labels outside `supported_dialects` are reported as `("UNK", 0.0)`; unexpected backend failures raise `DialectDetectionError`. The same optional-backend pattern powers `DialectIdentifier(use_camel_tools=True)`.

## CLI usage

Two dedicated sub-commands cover detection workflows:

```console
$ aranorm dialect "شلونك يا صاحبي شخبارك وايد زين"
Dialect    : GLF
Confidence : 95%
Is MSA     : No

$ aranorm detect "hello 3arabi" --json
{
  "label": "arabizi",
  "arabic_ratio": 0.0,
  "latin_ratio": 0.9091,
  "arabizi_score": 0.7455,
  "is_arabic": false
}
```

- `aranorm dialect TEXT [--json]` — lexical dialect identification (heuristic `DialectIdentifier`).
- `aranorm detect TEXT [--json]` — script/language detection: Arabic vs Latin vs [Arabizi](arabizi.md).
- `aranorm normalize TEXT --dialect-target {none,coda,msa}` — runs the full pipeline with a codafication target. Note the converted text lives on `msa_text`/`coda_text` in the JSON output.
- `aranorm batch -f texts.txt --dialect-target msa` — bulk normalize; every output row carries `dialect` and `dialect_confidence`.

See the full flag reference in [CLI](cli.md).

## Scenario walkthroughs

### 1) Detect only — keep the dialect untouched

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig

pipeline = ArabicNormalizationPipeline(PipelineConfig())  # dialect_target="none"
result = pipeline.process("إزاي إنت يا باشا؟ عايز نروح فين دلوقتي؟")
print(result.dialect, f"{result.dialect_confidence:.2f}")   # EGY 0.95
print(result.normalized_text)  # cleaned + orthographically normalized, still Egyptian
```

### 2) Normalize keeping dialect (CODA target)

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig

pipeline = ArabicNormalizationPipeline(PipelineConfig(dialect_target="coda"))
result = pipeline.process("هاذا الاشياء انشاءالله اكثر")
print(result.dialect, f"{result.dialect_confidence:.2f}")  # GLF 0.69 — هاذا is itself a GLF marker
print(result.coda_text)    # هذا الأشياء إن شاء الله أكثر
```

### 3) Deep preset + MSA target

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig

pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="deep", dialect_target="msa"))
result = pipeline.process("شلونك يا خوي وايد زين دلوقتي")
print(result.dialect, f"{result.dialect_confidence:.2f}")  # GLF 0.95
print(result.normalized_text)  # base pipeline output (dialect preserved)
print(result.msa_text)         # كيف حالك يا خوي كثير جيد الآن
```

### 4) Batch detection

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig

pipeline = ArabicNormalizationPipeline(PipelineConfig(dialect_target="msa"))
texts = ["شلونك وايد زين", "إزاي إنت دلوقتي", "هذا نص فصيح"]
for result in pipeline.process_batch(texts):
    print(f"{result.dialect:<4} {result.msa_text}")
# GLF  كيف حالك كثير جيد
# EGY  كيف انت الآن
# MSA  هذا نص فصيح
```

### 5) Mixed MSA / dialect text

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig

pipeline = ArabicNormalizationPipeline(PipelineConfig(dialect_target="msa"))
result = pipeline.process("أعتقد أن الوضع دلوقتي أصبح أفضل بكثير")
print(result.dialect, f"{result.dialect_confidence:.2f}")  # EGY 0.76
print(result.msa_text)   # اعتقد ان الوضع الآن اصبح افضل بكثير
```

Only `دلوقتي` is regional, so EGY wins on markers but confidence stays below 0.95 — a signal to route borderline documents to human review or the CAMeL backend.

### 6) Unknown and low-confidence input

```python
from aranorm.stages.dialect_id import DialectIdentifier

identifier = DialectIdentifier()
print(identifier.identify(""))                  # UNK, 0.0 — empty input
print(identifier.identify("hello world"))       # UNK, 0.0 — no Arabic content
print(identifier.identify("مقابل مبنى الشركة")) # MSA, 0.40 — no markers matched
```

Treat `UNK` as "not classifiable" (skip or route by script detection via `aranorm detect`) and a 0.40 `MSA` label as "probably standard, low evidence".

## Troubleshooting

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| Every text is `MSA` at 0.40 | No markers matched — text too short, formal, or its dialect is out of `supported_dialects` scope | Feed longer text; widen `supported_dialects`; for SDN/MTN accuracy use the CAMeL backend |
| Wrong dialect wins on mixed text | The heuristic is marker-weighted; the dialect with more/heavier markers wins | Check `dialect_confidence`, corroborate with `analyze_dialect` region scores |
| A dialect word was not converted to MSA | Whole-word rule: the source was cliticized (`بالانشاءالله`) or absent from the 292 bundled mappings | Split clitics upstream, or add a custom mapping via `msa_strategy` (see [Adding custom mappings](#adding-custom-mappings)) |
| `ValueError: unsupported dialect target '…'` | `DialectNormalizer("arabic")` or an invalid `dialect_target` | Only `"coda"` and `"msa"` are valid targets |
| `msa_text` / `coda_text` is `None` | `dialect_target` was `"none"` (default) or set after the pipeline was built | Construct the pipeline with `PipelineConfig(dialect_target="msa")` |
| `IntegrationUnavailableError: CAMeL Tools …` | `DialectIDModel` / `use_camel_tools=True` without the extra | `pip install "aranorm[camel]"`, or use the default heuristic |
| Sudanese stop words not applied | `sdn.txt` ships in `data/stopwords/` but is **not** registered in `_DIALECT_FILE_MAP` | Use `sdn.txt` via a custom stop-word list; SDN is identifiable but has no wired stop words or mappings |

## Further reading

- [Stop words](stopwords.md) — dialect stop-word lists (`egy.txt` … `yem.txt`) and `dialect_aware` scope
- [Arabizi](arabizi.md) — Latin-script Arabic (`waied zain` → `وايد زين`), often the first step before dialect ID
- [Models](models.md) — `DialectIDModel`, `CODAModel`, `MSAModel` and their optional backends
- [Configuration](configuration.md) — every `PipelineConfig` option, including `dialect_target` and `supported_dialects`
- [CLI](cli.md) — full command reference (`dialect`, `detect`, `normalize --dialect-target`)
- [Data files](data-files.md) — bundled `dialect_mappings.json` and stop-word file layout
- [Getting started](getting-started.md) — the five-minute tour
- [Cookbook](cookbook.md) — end-to-end recipes combining dialects, stop words, and exports
