# One-call text metrics — `profile()`, `quality()`, `wordfreq()` & `idioms()`

**Since 1.42.0.** Four functions that answer, in a single call, the four
classical questions about the quantitative shape of an Arabic text: what is
it made of (`profile()`), how good is it (`quality()`), which words dominate
it (`wordfreq()`), and which fixed expressions does it contain (`idioms()`).
They reuse the exact engines behind the `textprofile` / `quality` /
`freqprofile` / `idioms` CLI commands — one implementation, three entry
points, no drift.

```python
from aranorm import profile, quality, wordfreq, idioms

report = profile(text)
report.axes          # 22 analysis axes, each a plain dict (labels + metrics)
report.insights      # cross-signal notes derived from two or more axes

verdict = quality(text)
verdict.score        # composite 0-100
verdict.components   # weighted per-component scores with issues
verdict.suggestions  # actionable improvement suggestions

freq = wordfreq(text)
freq.frequency_table     # rank-ordered FrequencyEntry records
freq.type_token_ratio    # lexical diversity 0.0-1.0
freq.zipf_exponent       # Zipf slope over the ranked table

found = idioms(text)
found.idioms             # offset-addressable IdiomSpan records
found.by_category        # category -> spans (دعاء، استدراك، أمثال ...)
found.unique_idioms      # canonical forms, first-occurrence order
```

All four analyses are **rule-based and fully deterministic**: no models, no
network, no randomness. Every example below was executed against the real
package before being written here — the shown values are real outputs.

## Contents

1. [Why a text-metrics surface](#1-why-a-text-metrics-surface)
2. [Quick start](#2-quick-start)
3. [`profile()` — the 22-axis composite](#3-profile--the-22-axis-composite)
4. [`quality()` — the weighted composite score](#4-quality--the-weighted-composite-score)
5. [`wordfreq()` — frequency and diversity](#5-wordfreq--frequency-and-diversity)
6. [`idioms()` — fixed expressions with offsets](#6-idioms--fixed-expressions-with-offsets)
7. [Result records and JSON](#7-result-records-and-json)
8. [CLI: the four commands](#8-cli-the-four-commands)
9. [Errors you can get](#9-errors-you-can-get)
10. [Recipes with the rest of the toolkit](#10-recipes-with-the-rest-of-the-toolkit)
11. [For AI agents](#11-for-ai-agents)
12. [FAQ](#12-faq)

## 1. Why a text-metrics surface

Before 1.42.0 the four capabilities existed but lived in different places:
the 22-axis profiler was reachable only through `analyze_profile()` in the
analysis package, the composite score through `analyze_quality()`, the
frequency profiler through `WordFrequencyProfiler`, and the idiom detector
through `analyze_idioms()`. Four import paths, four naming conventions, and
the CLI commands each importing engines directly.

The text-metrics surface collapses all of that into four top-level names
that mirror the questions you actually ask about a text:

| Question | One call | Returns |
| --- | --- | --- |
| "What is this text made of, overall?" | `profile(text)` | `ProfilerResult` — 22 axes + cross-signal insights |
| "How good is it, and what should I fix?" | `quality(text)` | `TextQualityScore` — 0-100 composite with component breakdown |
| "Which words dominate it? How diverse is it?" | `wordfreq(text)` | `WordFrequencyResult` — rank table + TTR/CTTR/root-TTR/density/Zipf |
| "Which fixed expressions does it contain, where?" | `idioms(text)` | `IdiomAnalysisResult` — offset-addressable `IdiomSpan` records |

The CLI keeps its exact behavior: `textprofile`, `quality`, `freqprofile`
and `idioms` now route through these same functions (zero drift), and
`textprofile --axes` keeps its subset path on the shared engine.

## 2. Quick start

```python
from aranorm import profile, quality, wordfreq, idioms

# The 22-axis composite — every analyzer's verdict in one pass:
report = profile("شكراً لك على المساعدة السريعة. لكن هناك مشكلة صغيرة في التوقيت.")
len(report.axes)                    # → 22
report.axes["sentiment"]["label"]   # → 'negative'
report.axes["quality"]["label"]     # → 'good'
report.insights[0].rule             # → 'root_rich'

# The composite quality score:
verdict = quality("هذا نص عربي خالٍ من الأخطاء الإملائية، مكتوب بجُمل قصيرة واضحة ومرتبة.")
verdict.label                       # → 'good'
verdict.components[0].name          # → 'spelling'
verdict.components[0].score         # → 100.0

# Frequency and diversity:
freq = wordfreq("العلم نور والعلم حياة. العلم يرفع صاحبه.")
freq.total_tokens, freq.unique_types  # → (7, 6)
freq.frequency_table[0].word          # → 'العلم'

# Fixed expressions with exact offsets:
found = idioms("إن شاء الله سافر غداً على أي حال")
found.idiom_count                   # → 2
found.idioms[0].category            # → 'دعاء'
```

Empty input is valid, not an error:

```python
wordfreq("").total_tokens   # → 0
idioms("").idiom_count      # → 0
profile("").axes            # still all 22 axes, each empty
quality("")                 # the empty text is scored too (81.28, 'good')
```

## 3. `profile()` — the 22-axis composite

`profile(text)` runs every analyzer in the toolkit over one text and
returns a consolidated `ProfilerResult`.

```python
from aranorm import profile

report = profile("شكراً لك على المساعدة السريعة. لكن هناك مشكلة صغيرة في التوقيت.")
```

Real output — the axis labels for this text (each axis also carries its
full metric payload inside the same dict):

```text
sentiment: negative      coherence: fragmented   quality: good
style: digital           emotions: dominant=neutral
rhythm: semi_rhythmic    figurate: plain         quotation: plain
loanwords: pure_arabic   root_density: root_rich
contrast: neutral        fillers: clean          complexity: moderate
rquestions: plain        anaphora: loose         wordplay: literal
```

**Insights** — cross-signal notes derived from two or more axes (here,
three fired):

```python
report.insights[0].to_dict()
# {'rule': 'root_rich', 'message': 'النص يوظف تنوعًا جذريًا واسعًا — معجم لغوي ثري.'}
report.insights[1].to_dict()
# {'rule': 'loose_cohesion', 'message': 'التماسك المرجعي بين الجمل منخفض — إعادة الربط الإحالي مفيدة.'}
report.insights[2].to_dict()
# {'rule': 'wordplay_present', 'message': 'النص يوظف تلاعبًا لفظيًا (تورية) — أسلوب فني بلاغي.'}
```

`ProfilerResult` fields: `text`, `axes` (dict of 22 payloads),
`insights` (list of `ProfilerInsight(rule, message)`), plus `to_dict()` /
`to_json()`. `profile("")` is valid: the 22 axes are still present, each
holding the empty-text payload of its analyzer.

**Engine path preserved:** `profile()` delegates to
`AnalysisProfiler().profile(text)` — identical to
`analyze_profile(text)`. The `textprofile --axes a,b` CLI option keeps its
subset path (`AnalysisProfiler(axes=[...])`).

## 4. `quality()` — the weighted composite score

`quality(text)` scores the text 0-100 over eight weighted components.

```python
from aranorm import quality

verdict = quality("هذا نص عربي خالٍ من الأخطاء الإملائية، مكتوب بجُمل قصيرة واضحة ومرتبة.")
verdict.score        # → 85.4
verdict.label        # → 'good'
verdict.summary()    # → 'Quality: 85.4/100 (good) — 1 issue(s).'
```

The eight components, their captured scores and weights for this text (the
weights sum to exactly 1.0, and the composite is their weighted sum):

| Component | Score | Weight |
| --- | --- | --- |
| `spelling` | 100.0 | 0.26 |
| `consistency` | 100.0 | 0.22 |
| `lexical_balance` | 96.67 | 0.19 |
| `readability` | 65.86 | 0.10 |
| `diacritics` | 50.0 | 0.05 |
| `rhetorical_richness` | 50.0 | 0.08 |
| `structural_balance` | 62.5 | 0.07 |
| `rhetorical_depth` | 52.5 | 0.03 |

```python
verdict.issues       # → ['Some quality components scored below 75.']
verdict.suggestions[0]   # → 'Text is unusually dense — consider simplifying.'
```

**Label bands:** `excellent` ≥ 90, `good` ≥ 75, `fair` ≥ 55, `poor` below
55. The composite is deterministic: same text, same score, every run.

```python
quality("نص عربي جيد.").score   # → 80.3
quality("").score               # → 81.28
```

## 5. `wordfreq()` — frequency and diversity

`wordfreq(text, top_n=10)` builds the rank-ordered frequency table plus the
standard lexical-diversity metrics.

```python
from aranorm import wordfreq

freq = wordfreq("العلم نور والعلم حياة. العلم يرفع صاحبه.")
freq.total_tokens       # → 7
freq.unique_types       # → 6
freq.type_token_ratio   # → 0.8571
freq.lexical_density    # → 1.0
freq.zipf_exponent      # → 0.3462
```

The top of the captured table (`FrequencyEntry` records — words are
normalized inside the profiler, which is why حياة appears as حياه):

```python
freq.frequency_table[0].to_dict()
# {'word': 'العلم', 'count': 2, 'rank': 1, 'relative_frequency': 0.285714,
#  'first_positions': [0, 4]}
```

CLI human view of the same text (matches the `freqprofile` command):

```text
Top words:
  #1   العلم           x2    (28.57%)
  #2   حياه            x1    (14.29%)
  #3   صاحبه           x1    (14.29%)
  ...
```

**Metrics explained:** `type_token_ratio` — unique/total (falls toward 0
for long repetitive texts); `corrected_ttr` — length-corrected variant;
`root_ttr` — root-based diversity; `lexical_density` — content-word share;
`zipf_exponent` — the negative slope of log-rank vs log-frequency over the
ranked table (`None` below 4 ranked types). `top_n` (default 10, engine
wrapper default 20) controls how many entries `frequency_table` keeps —
all summary metrics always cover the whole text.

```python
wordfreq("").total_tokens   # → 0
wordfreq("").zipf_exponent  # → None
```

## 6. `idioms()` — fixed expressions with offsets

`idioms(text)` detects the built-in idiom inventory (35 expressions with
spelling variants, tagged by category).

```python
from aranorm import idioms

found = idioms("إن شاء الله سافر غداً على أي حال")
found.idiom_count        # → 2
```

Real output — every span addresses the source text
(`text[span.start:span.end] == span.text`):

```python
found.idioms[0].to_dict()
# {'text': 'إن شاء الله', 'canonical': 'إن شاء الله', 'category': 'دعاء',
#  'start': 0, 'end': 11}
found.idioms[1].to_dict()
# {'text': 'على أي حال', 'canonical': 'على أي حال', 'category': 'استدراك',
#  'start': 22, 'end': 32}
found.by_category   # {'دعاء': [...], 'استدراك': [...]}
found.unique_idioms # ['إن شاء الله', 'على أي حال']
```

**1.42.0 engine fix:** `unique_idioms` was previously built from a bare
set, whose salted iteration order varied across processes — JSON pipelines
and docs captured different orders for the same text on different runs.
It is now ordered by first occurrence (`dict.fromkeys`), restoring the
determinism contract:

```python
r = idioms("انشاء الله سنتقابل مرة أخرى على أي حال")
r.idiom_count     # → 3
r.unique_idioms   # → ['إن شاء الله', 'مرة أخرى', 'على أي حال']
```

Idiom spans also protect their text from aggressive normalization: the
spelling analyzer excludes idiom spans by default so that انشاء الله is
never "corrected" to إن شاء الله inside a fixed expression.

## 7. Result records and JSON

All four results are frozen dataclasses with `to_dict()` / `to_json()`:

```python
from aranorm import quality, wordfreq

quality("نص عربي جيد.").to_dict().keys()
# dict_keys(['score', 'label', 'components', 'issues', 'suggestions',
#            'analyzed_text_length'])
wordfreq("العلم نور والعلم حياة. العلم يرفع صاحبه.").to_dict().keys()
# dict_keys(['original_text', 'total_tokens', 'unique_types',
#            'frequency_table', 'type_token_ratio', 'corrected_ttr',
#            'root_ttr', 'lexical_density', 'zipf_exponent', 'top_n'])
```

```python
verdict.to_json()[:60]
# '{
#   "score": 85.4,
#   "label": "good",
#   "components": [
#     {
#       "name": "spelling",'
```

`ProfilerResult.to_json()` carries the full 22-axis payload; `TextQualityScore`
also exposes a human `summary()` line.

## 8. CLI: the four commands

The commands did not change their output — they now route through the same
one-call surfaces (zero drift):

```bash
$ aranorm textprofile "شكراً لك على المساعدة السريعة. لكن هناك مشكلة صغيرة في التوقيت."
Text     : شكراً لك على المساعدة السريعة. لكن هناك مشكلة صغيرة في التوقيت.
sentiment        negative
coherence        fragmented
quality          good
style            digital
...
Insights:
  [root_rich] النص يوظف تنوعًا جذريًا واسعًا — معجم لغوي ثري.
  [loose_cohesion] التماسك المرجعي بين الجمل منخفض — إعادة الربط الإحالي مفيدة.
  [wordplay_present] النص يوظف تلاعبًا لفظيًا (تورية) — أسلوب فني بلاغي.

$ aranorm quality "نص عربي جيد."
Quality score : 80.3/100 (good)

Components:
  spelling: 100.0 (weight 26%)
  consistency: 95.0 (weight 22%)
  ...

$ aranorm freqprofile "العلم نور والعلم حياة. العلم يرفع صاحبه."
Text           : العلم نور والعلم حياة. العلم يرفع صاحبه.
Tokens         : 7
Unique types   : 6
TTR            : 0.8571
...

$ aranorm idioms "إن شاء الله سافر غداً على أي حال"
Text         : إن شاء الله سافر غداً على أي حال
Idioms found : 2 (2 unique)

Detected idioms:
  [دعاء] إن شاء الله -> إن شاء الله (0:11)
  [استدراك] على أي حال -> على أي حال (22:32)
```

All four accept `--file PATH` (read from a file), `-` / empty text (read
stdin) and `--json` (exact `to_dict()` payload). `textprofile --axes
sentiment,quality` keeps the subset engine path.

## 9. Errors you can get

- Non-`str` input → `InvalidTextError` (`profile(123)`, `quality(None)`,
  `wordfreq(["نص"])`, `idioms(3.14)` all raise). The message names the
  function and the received type, e.g.
  `"profile() expects a str, got int"`.
- Empty and whitespace-only input is **valid** — see the per-function
  empty behavior above.
- CLI: a missing `--file` path prints
  `Error: file not found: <path>` to stderr and exits with code 1.

## 10. Recipes with the rest of the toolkit

Normalize first, then score — the metrics describe the text you will ship:

```python
from aranorm import normalize, quality

clean = normalize("النص الذى فيه همزات كثيره!!")
clean                     # → 'النص الذي فيه همزات كثيره!!'
quality(clean).score      # → 83.1  (label 'good')
```

Pre-publication hygiene — fix spelling, then re-score the corrected text:

```python
from aranorm import spelling, quality

report = spelling("مسئول الاعلان")
report.corrected_text     # → 'مسؤول الإعلان'
quality(report.corrected_text).score   # → 80.53 (label 'good')
```

Vocabulary screening for corpus curation:

```python
from aranorm import wordfreq

freq = wordfreq("ذهبت إلى السوق ثم رجعت من السوق بالسريع", top_n=2)
freq.total_tokens, freq.unique_types   # → 8, 7
[(e.word, e.count) for e in freq.frequency_table]
# → [('السوق', 2), ('الى', 1)]
```

One-pass profiling to route texts into buckets:

```python
from aranorm import profile

p = profile("العلم نور والعلم حياة. العلم يرفع صاحبه.")
len(p.axes)                          # → 22
p.axes["root_density"]["label"]      # → 'root_rich'
p.insights[0].rule                   # → 'high_quality_positive'
```

## 11. For AI agents

- Import the four names straight from the top level:
  `from aranorm import profile, quality, wordfreq, idioms` — no subpackage
  imports needed.
- All four are deterministic and offline: safe inside tests, CI and
  reproducible pipelines.
- Offsets in `IdiomSpan` address the exact source text
  (`text[start:end] == text`); `unique_idioms` is first-occurrence ordered
  since 1.42.0.
- The `textprofile` / `quality` / `freqprofile` / `idioms` CLI commands
  emit the same payloads as the functions with `--json` — scriptable
  without Python.
- Machine-readable capability manifest: `aranorm.capabilities()` carries a
  `textmetrics` section (functions, quality labels, diversity metrics).
- Prompt-friendly summary: "AraNorm exposes profile() for a 22-axis text
  profile, quality() for a 0-100 composite score with component breakdown,
  wordfreq() for frequency/diversity metrics (TTR, corrected TTR, root
  TTR, lexical density, Zipf exponent) and idioms() for offset-addressable
  fixed-expression detection."

## 12. FAQ

**Is `profile()` the same as `analyze_profile()`?**
Yes — same engine, same payload. The surface exists so the top level has
one obvious name per question.

**Why does `wordfreq()` default to `top_n=10` while `analyze_word_frequency()`
returns up to 20 entries?**
The CLI command `freqprofile` has always defaulted to 10, and the surface
mirrors the CLI. Pass `top_n=20` to match the engine-wrapper default; all
summary metrics are unaffected by `top_n`.

**Does `quality()` use models?**
No — eight rule-based weighted components (spelling, consistency, lexical
balance, readability, diacritics, rhetorical richness, structural balance,
rhetorical depth), fully deterministic and offline.

**Can I profile several texts at once?**
`AnalysisProfiler().profile_batch(texts)` (the engine behind `profile()`)
and the `batch` CLI command both exist; each text is profiled
independently and deterministically.

**Why did `unique_idioms` order change in 1.42.0?**
It was set-ordered before, which silently varied between processes. The
first-occurrence order is deterministic and matches the order spans appear
in `idioms`.
