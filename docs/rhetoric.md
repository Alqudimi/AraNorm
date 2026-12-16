# One-call rhetoric — `figurate()` & `rhythm()`

**AraNorm v1.38.0** · `figurate()` · `rhythm()` · `FigurativeResult` · `FigureOccurrence` · `RhythmResult` · `SajPair` · `analyze_figurative()` · `analyze_rhythm()` · CLI `aranorm figurate` + `aranorm rhythm`

The two classical questions of Arabic balāgha applied to modern text — *"ما الصور البلاغية في هذا النص؟"* ("which rhetorical figures does it use?") and *"ما إيقاع هذا النص؟"* ("how rhythmic is it?") — now have one-call answers. The engines have been in AraNorm since the 1.21.0 analysis toolkit (`FigurateAnalyzer`, `RhythmAnalyzer`, the `figurate`/`rhythm` CLI commands and their one-shots) — but until 1.38.0 there was no top-level one-call import. The one-call rhetoric surface closes that gap:

```python
from aranorm import figurate, rhythm

r = figurate(text)
r.label             # "rich" / "moderate" / "plain"
r.figure_index      # float in [0, 1]
r.figures           # e.g. ["tibaq", "tashbih", "takrir"]
r.occurrences       # FigureOccurrence records with exact start/end offsets
r.simile_count      # tashbih — simile bridges (كما، مثل، كأنّ ...)
r.tibaq_count       # antonym pairs in one sentence (نور/ظلام، خير/شر ...)
r.taraduf_count     # synonym pairs in one sentence (عظيم/كبير، جميل/حسن ...)
r.takrir_count      # a content word repeated three or more times

c = rhythm(text)
c.label             # "rhythmic" / "semi_rhythmic" / "flat"
c.rhythm_index      # float in [0, 1]
c.saj_pairs         # SajPair records (rhymed-prose clause pairs with shared stem)
c.parallel_balance  # near 1.0 = deliberately symmetrical sentence lengths
c.repetition_density
c.poetic_line_ratio # short-line formatting typical of verse
```

> **182 named public exports** · deterministic, offline · no models, no
> network, no randomness · same input → same result · typical cost < 1 ms
> for a screenful of text

**One implementation, three entry points, zero drift.** 1.38.0 routes the
`figurate` and `rhythm` CLI handlers through the new surfaces: `figurate()` /
`rhythm()` (top-level imports), `analyze_figurative()` / `analyze_rhythm()`
(analysis one-shots) and `aranorm figurate` / `aranorm rhythm` (CLI) all call
the exact same engines and can never disagree.

1.38.0 also ships two real accuracy fixes in the figurate engine: (a) a
`tashbih` occurrence's `end` offset used to be a fixed `bridge end + 80`
that could point past the end of the input, breaking offset-addressable
spans — it now addresses the real end of the detected content phrase
(`text[occ.start:occ.end]` always slices cleanly); and (b) the `figures`
list used to be built from a bare set, whose iteration order is salted per
process — it is now ordered by first occurrence so the determinism
contract ("same input → same result") holds across processes.

---

## Contents

1. [Why a rhetoric surface](#1-why-a-rhetoric-surface)
2. [Quick start](#2-quick-start)
3. [`figurate()` — the four figures](#3-figurate--the-four-figures)
4. [`rhythm()` — the four cadence indicators](#4-rhythm--the-four-cadence-indicators)
5. [The index and label bands](#5-the-index-and-label-bands)
6. [Result records and JSON](#6-result-records-and-json)
7. [CLI: `aranorm figurate` and `aranorm rhythm`](#7-cli-aranorm-figurate-and-aranorm-rhythm)
8. [Errors you can get](#8-errors-you-can-get)
9. [Recipes with the rest of the toolkit](#9-recipes-with-the-rest-of-the-toolkit)
10. [For AI agents](#10-for-ai-agents)
11. [FAQ](#11-faq)

---

## 1. Why a rhetoric surface

Rhetoric tells you **how a text argues, persuades and moves its reader** —
and it changes how downstream Arabic NLP should treat the text:

- **Literary corpus building.** Pull the `rich` / `rhythmic` texts out of a
  mixed dump before training or quoting a model on "literary Arabic".
- **Content quality gates.** Marketing copy or a speech draft scoring
  `plain` + `flat` is a red flag before delivery.
- **Explainable scoring.** Every hit carries exact character offsets, so a
  verdict is never a black box — you can quote the exact simile or antithesis
  a reviewer needs to see.
- **Plagiarism and authorship signals.** Distinctive cadence (high
  `parallel_balance`, saj pairs) is a fingerprint of a writer's drafting
  habits.

Until 1.38.0 all of this required reaching into
`aranorm.analysis.figurate_analyzer` and `aranorm.analysis.rhythm_analyzer` —
deep imports. Now both verdicts are one top-level call away, exactly like
`normalize()`, `sentiment()`, `dialect()`, `style()` and the rest of the
one-call family.

## 2. Quick start

Every example below was **executed against the released package** before
being written here; the printed values are the real outputs.

```python
>>> from aranorm import figurate, rhythm

# Antithesis (tibaq): نور / ظلام in one sentence:
>>> r = figurate("العلم نور، والجهل ظلام")
>>> r.label
'moderate'
>>> r.figure_index
0.14
>>> r.figures
['tibaq']
>>> r.occurrences[0].to_dict()
{'figure': 'tibaq', 'words': ['نور', 'ظلام'], 'start': 0, 'end': 22}

# Simile (tashbih): the كما bridge connecting two content phrases:
>>> r2 = figurate("العلم يبني صاحبه كما يبني المطر الأرض")
>>> r2.figures
['tashbih']
>>> r2.occurrences[0].words
['كما', 'يبني', 'المطر', 'الأرض']
>>> (r2.occurrences[0].start, r2.occurrences[0].end)
(17, 37)

# Offsets address real text — slice straight out of the input:
>>> "العلم يبني صاحبه كما يبني المطر الأرض"[17:37]
'كما يبني المطر الأرض'

# Refrain (takrir): a content word repeated three or more times:
>>> r3 = figurate("العلم يبني صاحبه، والعمل يرفع صاحبه، والعلم يبني صاحبه")
>>> r3.takrir_count
1
>>> r3.takrir_words
['صاحبه']

# Synonymy (taraduf): جميل / حسن in one sentence:
>>> figurate("الجميل حسن الوجه في الطريق السريع").figures
['taraduf']

# Rich — three figure families stacked in one line:
>>> r4 = figurate("العلم نور والجهل ظلام، والحرب حرب والنور نور، كما أن الجهل ظلام")
>>> r4.label
'rich'
>>> r4.figure_index
0.49
>>> r4.figures
['tashbih', 'tibaq', 'takrir']

# Rhythm: saj + perfectly balanced clauses:
>>> c = rhythm("كتبَ، فتعلم. وعلمَ، فنفع. ونفعَ، فانتفع")
>>> c.label
'rhythmic'
>>> c.rhythm_index
0.65
>>> c.saj_pairs[0].to_dict()
{'clause_a': 'فنفع. ونفعَ', 'clause_b': 'فانتفع', 'shared_stem': 'فع', 'start': 7, 'end': 18}

# Verse-like formatting: short lines push the poetic line ratio to 1.0:
>>> c2 = rhythm("كتبَ، فتعلم\nوعلمَ، فنفع\nونفعَ، فانتفع")
>>> c2.label
'rhythmic'
>>> c2.rhythm_index
0.8
>>> c2.poetic_line_ratio
1.0

# Flat prose — no saj, unbalanced sentences:
>>> rhythm("ذهبتُ إلى السوق صباحاً واشتريت الخبز والحليب ثم عدت إلى البيت وقرأت الكتاب").label
'flat'

# Empty input is valid, not an error:
>>> figurate("").label
'plain'
>>> rhythm("").label
'flat'
```

## 3. `figurate()` — the four figures

`figurate(text)` returns a frozen `FigurativeResult`. Detection is
lexicon- and rule-based, diacritics-stripped and hamza-unified so inflected
variants match reliably:

| Figure | Arabic name | Detection signal |
| --- | --- | --- |
| `tashbih` | تشبيه (simile) | A bridge word — كما، مثل، كأنّ، كأنه، كأنها، كال، كالذي — followed by content words within an 80-character window |
| `tibaq` | طباق (antithesis) | Two known antonym stems in one sentence (خير/شر، نور/ظلام، حرب/سلام، ليل/نهار، قريب/بعيد، كبير/صغير، قليل/كثير، فرح/حزن، حياة/موت، غني/فقير، قوة/ضعف، ربح/خسارة، صدق/كذب، صواب/خطأ، عالم/جاهل، صاحب/عدو، صيف/شتاء، بدء/نهاية، أعلى/أسفل، يمين/شمال — 20 pairs) |
| `taraduf` | ترادف (synonymy) | Two known synonym stems in one sentence (عظيم/كبير، جميل/حسن، سريع/عاجل، حزن/غم، فرح/سرور، علم/معرفة، بيت/منزل، طريق/سبيل، قول/كلام — 10 pairs) |
| `takrir` | تكرير (refrain) | A content (non-stop-word) token appearing three or more times across the text |

Each `FigureOccurrence` carries `figure`, `words` (the matched tokens), and
exact `start`/`end` character offsets into the original input — so
`text[occ.start:occ.end]` always slices the real passage.

## 4. `rhythm()` — the four cadence indicators

`rhythm(text)` returns a frozen `RhythmResult` scored from four independent
deterministic indicators:

| Indicator | Rationale |
| --- | --- |
| `saj_signals` / `saj_pairs` | Paired clause endings sharing the final 2-3 radicals (سجع / rhymed prose), detected by stripping common suffixes and comparing trailing stems. Each `SajPair` reports `clause_a`, `clause_b`, `shared_stem` and offsets |
| `parallel_balance` | Near-equal sentence-length runs (balance coefficient close to 1.0) suggest deliberately symmetrical drafting |
| `repetition_density` | Whole-word repetition beyond functional repetition (stop words / pronouns) signals refrain-like rhythm |
| `poetic_line_ratio` | Ratio of short line breaks (< ~12 tokens) to total lines; elevated ratios flag verse-like formatting |

The combined `rhythm_index` blends the four with weights
`0.40*saj + 0.25*balance + 0.20*repetition + 0.15*line_ratio`.

## 5. The index and label bands

Both indices live in `[0, 1]` and map to three labels each:

| `figure_index` | Label | Meaning |
| --- | --- | --- |
| ≥ 0.35 | `rich` | Several figure families stacked — literary density |
| ≥ 0.13 | `moderate` | At least one clear figure |
| < 0.13 | `plain` | No rhetorical figures detected |

| `rhythm_index` | Label | Meaning |
| --- | --- | --- |
| ≥ 0.35 | `rhythmic` | Strong cadence — saj, balance or verse formatting |
| ≥ 0.18 | `semi_rhythmic` | Some cadence signal, e.g. balanced clauses |
| < 0.18 | `flat` | No rhythmic signal |

The per-figure weights inside `figure_index` are each `0.35`
(`0.35 * min(1.0, hits * saturation)` with saturation 0.5 for similes and
refrains, 0.4 for antithesis and synonymy pairs), so one hit of any figure
lands the index near 0.14-0.175 → `moderate`, and stacking families pushes
it into `rich`.

## 6. Result records and JSON

Both results carry `to_dict()` / `to_json()` matching the CLI `--json`
payloads exactly:

```python
>>> import json
>>> from aranorm import rhythm
>>> payload = json.loads(rhythm("كتبَ، فتعلم. وعلمَ، فنفع. ونفعَ، فانتفع").to_json())
>>> payload["label"], payload["rhythm_index"], payload["saj_signals"]
('rhythmic', 0.65, 1)
>>> sorted(payload.keys())
['label', 'parallel_balance', 'poetic_line_ratio', 'repetition_density', 'rhythm_index', 'saj_pairs', 'saj_signals', 'sentence_count', 'traces', 'word_count']
```

`traces` records the weights used, so a score is always reproducible and
explainable. The record classes (`FigurativeResult`, `FigureOccurrence`,
`RhythmResult`, `SajPair`) are frozen dataclasses re-exported at top level.

## 7. CLI: `aranorm figurate` and `aranorm rhythm`

Both commands take `TEXT`, `--file/-f FILE` (falls back to stdin when TEXT
is empty), and `--json`. The handlers route through the same one-call
surfaces — zero drift. Real captured outputs:

```console
$ aranorm figurate "العلم نور، والجهل ظلام"
Words       : 4
Figure idx  : 0.1400 (moderate)
Figures     : tibaq
Counts      : simile=0 tibaq=1 taraduf=0 takrir=0
  occurrence: tibaq (نور, ظلام)

$ aranorm rhythm "كتبَ، فتعلم. وعلمَ، فنفع. ونفعَ، فانتفع"
Sentences   : 3   Words : 6
Rhythm idx  : 0.6500 (rhythmic)
Saj signals : 1
Balance     : 1.0000   Repetition  : 0.0000   Line ratio  : 0.0000
  saj' pair : 'فنفع. ونفعَ' ≈ 'فانتفع' (فع)
```

`--json` prints the exact `to_dict()` payload (see the example in
[Quick start](#2-quick-start) for the full simile JSON, including the
corrected `end` offset `37` on a 37-character input).

## 8. Errors you can get

- Passing a non-`str` to either function raises
  `aranorm.exceptions.InvalidTextError` (`figurate(12345)` → error). Empty
  or whitespace-only strings are **valid**: `figurate("")` → `plain` with
  index `0.0`, `rhythm("")` → `flat` with index `0.0`.
- CLI: a missing `--file` path prints `Error: file not found: ...` to
  stderr and exits with code `1`.
- The analyses themselves never throw on Arabic or mixed content — unknown
  words simply produce no hits.

## 9. Recipes with the rest of the toolkit

**Literary bucketing of a corpus** — rhetoric + style. Even when the
register verdict is identical (both texts land in the style neutral zone,
labelled `digital`), rhetoric separates the literary draft from everyday
prose:

```python
>>> from aranorm import figurate, rhythm, style
>>> docs = [
...     "العلم نور والجهل ظلام، والحرب حرب والنور نور، كما أن الجهل ظلام",
...     "ذهبتُ إلى السوق صباحاً واشتريت الخبز والحليب ثم عدت إلى البيت وقرأت الكتاب",
... ]
>>> for doc in docs:
...     (style(doc).label, figurate(doc).label, rhythm(doc).label)
('digital', 'rich', 'flat')
('digital', 'plain', 'flat')
```

**Quote the evidence** — offsets + `explain()`-style reporting: every
`FigureOccurrence` / `SajPair` carries offsets, so UIs and review tools can
highlight the exact passage instead of trusting a bare score.

**Poetry detection** — `rhythm()` on line-formatted text
(`poetic_line_ratio` near 1.0) plus `wordplay()` on the same lines gives a
robust verse-vs-prose classifier without any model.

**Expressiveness scoring** — combine `figurate().figure_index` with
`emotions()` / `sentiment()` to rank persuasive copy, or with
`readability()` to check that "literary" copy is still readable.

**Batch scoring** — the engines expose `analyze_batch()`:

```python
>>> from aranorm import figurate
>>> from aranorm.analysis.figurate_analyzer import FigurateAnalyzer
>>> batch = FigurateAnalyzer().analyze_batch(["العلم نور، والجهل ظلام", ""])
>>> [r.label for r in batch]
['moderate', 'plain']
```

## 10. For AI agents

- Import once, call once: `from aranorm import figurate, rhythm` — no deep
  imports, no configuration, no I/O.
- Deterministic and offline: same input → same result; safe in tests and
  pipelines; no model downloads.
- JSON contract: `result.to_dict()` == `aranorm figurate TEXT --json` /
  `aranorm rhythm TEXT --json` output, key for key. `to_json()` is available
  for direct serialization.
- Offset-addressable: every `occurrence` / `saj_pairs[i]` has `start`/`end`
  — slice `text[start:end]` to quote the evidence verbatim.
- Labels only, or full evidence: use `label` for routing, `occurrences` /
  `saj_pairs` / `traces` for explanations.
- Discoverability: `aranorm capabilities --json` exposes a `rhetoric`
  section (`functions`, `figurate_figures`, `figurate_labels`,
  `rhythm_labels`, `deterministic`); this guide ships inside
  [llms-full.txt](https://raw.githubusercontent.com/Alqudimi/AraNorm/main/llms-full.txt).

## 11. FAQ

**Does it detect استعارة (metaphor) or كناية (metonymy)?**
No. Detection is rule-based and covers the four mechanically identifiable
figures: explicit simile bridges (`tashbih`), known antonym pairs
(`tibaq`), known synonym pairs (`taraduf`) and 3+ word repetition
(`takrir`). Free-form metaphor needs a semantic model and is out of scope
by design — determinism is a core contract.

**Which simile bridge words are recognised?**
كما، مثل، كأنّ، كأنه، كأنها، كال، كالذي (plus tokens starting with those
bridges, e.g. كالأصدقاء). The window after the bridge is 80 characters and
the occurrence covers up to the first four content words.

**How does this differ from `wordplay()`?**
`wordplay()` answers "is this text built on jinās (paronomasia)?" —
lexical pun pairs and saj density. `rhythm()` answers "is the prose
cadenced?" — saj pairs plus balance, repetition and verse formatting.
They share the saj signal but rank different questions.

**Does it work on dialectal Arabic?**
The figure lexicons are MSA-oriented; hits may still land in dialectal
text but `plain`/`flat` verdicts there are expected, not errors.

**Is it deterministic and versioned?**
Yes — pure rules, no randomness; and `traces` embeds the weights so any
score is reproducible. Locked by tests in `tests/test_rhetoric_surface.py`
(27 tests, values captured from real executions on 1.38.0).
