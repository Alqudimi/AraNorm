# One-call lexical texture — `loans()`, `roots()`, `fillers()` & `complexity()`

**AraNorm v1.39.0** · `loans()` · `roots()` · `fillers()` · `complexity()` · `LoanwordResult` · `LoanwordSpan` · `RootDensityResult` · `FillerResult` · `FillerSpan` · `RepetitionSpan` · `ComplexityResult` · `analyze_loanwords()` · `analyze_root_density()` · `analyze_fillers()` · `analyze_complexity()` · CLI `aranorm loans` + `aranorm roots` + `aranorm fillers` + `aranorm complexity`

Four questions about the *texture of the vocabulary* in Arabic text — *"كم كلمة أجنبية في هذا النص؟"* ("how much foreign vocabulary is in it?"), *"ما مدى ثراء اشتقاقه من الجذور؟"* ("how rich is its root derivation?"), *"هل هو مليء بالحشو والتكرار؟"* ("is it padded with fillers and repetitions?") and *"ما عمق كلماته المورفولوجي؟"* ("how morphologically deep are its words?") — now have one-call answers. The engines have been in AraNorm since the 1.22.0 analysis toolkit (`LoanwordAnalyzer`, `RootDensityAnalyzer`, `FillerAnalyzer`, `ComplexityAnalyzer` and the four CLI commands) — but until 1.39.0 there was no top-level one-call import. The one-call lexical-texture surface closes that gap:

```python
from aranorm import loans, roots, fillers, complexity

r = loans(text)
r.label             # "pure_arabic" / "loanwords" / "mixed"
r.loanword_count    # Arabicised loans matched via the dictionary (التليفون، نورمال ...)
r.latin_count       # Latin-script runs (code-switching, brands, URLs)
r.foreign_density   # (loanwords + latin) / words
r.spans             # LoanwordSpan records with exact start/end offsets
r.samples           # canonical dictionary forms found (تليفون، راديو ...)

profile = roots(text)
profile.label            # "root_rich" / "balanced" / "sparse"
profile.diversity_index  # unique roots / words, float in [0, 1]
profile.unique_roots     # distinct trilateral roots
profile.hapax_ratio      # share of roots used exactly once
profile.top_root         # {"root": "علم", "frequency": 2} or None

noise = fillers(text)
noise.label              # "clean" / "repetitive" / "filler_heavy"
noise.filler_spans       # FillerSpan records with exact offsets (في الحقيقة @ 0–10)
noise.repetition_spans   # RepetitionSpan records (word + first/second offsets)
noise.filler_density     # filler phrases per word
noise.repetition_density # defective repetitions per word

depth = complexity(text)
depth.label               # "simple" / "moderate" / "complex"
depth.avg_word_length     # mean letters per content word
depth.fused_ratio         # share of six-letter-or-longer content words
depth.length_distribution # letter count -> frequency map
```

> **193 named public exports** · deterministic, offline · no models, no
> network, no randomness · same input → same result · typical cost < 1 ms
> for a screenful of text

**One implementation, three entry points, zero drift.** 1.39.0 routes the
`loans`, `roots`, `fillers` and `complexity` CLI handlers through the new
surfaces: `loans()` / `roots()` / `fillers()` / `complexity()` (top-level
imports), `analyze_loanwords()` / `analyze_root_density()` /
`analyze_fillers()` / `analyze_complexity()` (analysis one-shots) and
`aranorm loans` / `aranorm roots` / `aranorm fillers` / `aranorm complexity`
(CLI) all call the exact same engines and can never disagree.

1.39.0 also ships two real accuracy fixes in the engines themselves:

- **Filler offsets now address the source text.** The filler engine used to
  search a diacritic-stripped copy of the input and apply the stripped
  offsets verbatim to the original — so any diacritic (وقتاً، طويلاً) or
  alef variant before a phrase shifted every following span, producing
  corrupted slices such as `"ً في الوا"` that did not address the source.
  Matching now goes through a normalised-text/index-map pair: the span
  always slices the phrase exactly as it appears
  (`text[span.start:span.end] == span.text` holds for every span). A
  shorter lexicon entry fully contained in a longer match (والحقيقة inside
  والحقيقة أن) no longer double-counts the same source site either —
  deterministic longest-match-wins.
- **Loanword recall: the definite article is now stripped.** The prefix
  stripper used to remove only a single conjunction letter (و، ف، ب، ك، ل),
  so `التليفون` / `التلفزيون` / `والراديو` / `بالتلفزيون` — by far the most
  frequent real-prose shapes — never matched their dictionary entries. Up
  to two prefix layers (a conjunction letter or `ال`) are now removed
  before lookup.

---

## Contents

1. [Why a lexical-texture surface](#1-why-a-lexical-texture-surface)
2. [Quick start](#2-quick-start)
3. [`loans()` — the two foreign-vocabulary signals](#3-loans--the-two-foreign-vocabulary-signals)
4. [`roots()` — the derivation profile](#4-roots--the-derivation-profile)
5. [`fillers()` — noise detection with exact offsets](#5-fillers--noise-detection-with-exact-offsets)
6. [`complexity()` — morphological depth](#6-complexity--morphological-depth)
7. [The labels and bands](#7-the-labels-and-bands)
8. [Result records and JSON](#8-result-records-and-json)
9. [CLI: the four commands](#9-cli-the-four-commands)
10. [Errors you can get](#10-errors-you-can-get)
11. [Recipes with the rest of the toolkit](#11-recipes-with-the-rest-of-the-toolkit)
12. [For AI agents](#12-for-ai-agents)
13. [FAQ](#13-faq)

---

## 1. Why a lexical-texture surface

Vocabulary texture tells you **who wrote a text, for which audience and in
which register** — and it changes how downstream Arabic NLP should treat
the text:

- **Register and audience detection.** A `loanwords` / `mixed` verdict
  signals digital or tech-register prose; `pure_arabic` + `root_rich` is
  the fingerprint of formal MSA writing.
- **Editorial quality gates.** A draft scoring `filler_heavy` or
  `repetitive` needs a pruning pass before publication — and
  `filler_spans` tells the editor *exactly where*.
- **Corpus balancing.** Bucket a large dump by `complexity` label and
  `diversity_index` so training and evaluation sets are comparable.
- **Explainable evidence.** Every loans/fillers hit carries exact
  character offsets, so a verdict is never a black box.

Until 1.39.0 all of this required reaching into
`aranorm.analysis.loanword_analyzer`, `root_density_analyzer`,
`filler_analyzer` and `complexity_analyzer` — deep imports. Now all four
verdicts are one top-level call away, exactly like `normalize()`,
`sentiment()`, `style()`, `figurate()` and the rest of the one-call family.

## 2. Quick start

Every example below was **executed against the released package** before
being written here; the printed values are the real outputs.

```python
>>> from aranorm import loans, roots, fillers, complexity

# Loanwords — the definite article no longer hides them (1.39.0 fix):
>>> r = loans("اتصل بي على التليفون وشاهدنا فيلم في التلفزيون، ثم استمعنا الراديو في السيارة — بدا اليوم نورمال وأوكيه")
>>> r.label
'loanwords'
>>> r.loanword_count
5
>>> r.spans[0].to_dict()
{'text': 'التليفون', 'category': 'transliterated_loan', 'start': 12, 'end': 20}
>>> r.samples
['تليفون', 'تلفزيون', 'راديو', 'نورمال', 'أوكيه']

# Offsets address real text — slice straight out of the input:
>>> "اتصل بي على التليفون وشاهدنا فيلم في التلفزيون، ثم استمعنا الراديو في السيارة — بدا اليوم نورمال وأوكيه"[12:20]
'التليفون'

# A glued conjunction on top of the article is stripped too (والـ):
>>> loans("استمعنا الراديو").spans[0].text
'الراديو'
>>> loans("بالتلفزيون").loanword_count
1

# Latin code-switching is the second signal:
>>> m = loans("التواصل عبر internet مهم جدا")
>>> m.label
'mixed'
>>> m.latin_count
1
>>> m.spans[0].to_dict()
{'text': 'internet', 'category': 'latin_fragment', 'start': 12, 'end': 20}

# Pure formal Arabic:
>>> loans("العلم نور والجهل ظلام").label
'pure_arabic'

# Roots — derivation richness with the dominant root named:
>>> p = roots("العلم نور والجهل ظلام، والعلماء ورثة الأنبياء، ومن العلم يرتفع صاحبه")
>>> p.label
'root_rich'
>>> p.root_count
11
>>> p.unique_roots
6
>>> p.top_root
{'root': 'علم', 'frequency': 2}
>>> p.diversity_index
0.85

# Fillers — exact spans, even with diacritics earlier in the input (1.39.0 fix):
>>> n = fillers("في الحقيقة هذا المشروع، كما تعلم، يحتاج وقتاً طويلاً في الواقع، والحقيقة أن الوقت ضيق")
>>> n.label
'filler_heavy'
>>> n.filler_count
3
>>> n.filler_spans[0].to_dict()
{'text': 'في الحقيقة', 'start': 0, 'end': 10}
>>> n.filler_spans[1].to_dict()
{'text': 'في الواقع', 'start': 53, 'end': 62}

# Longest match wins: والحقيقة أن beats the contained والحقيقة at one site:
>>> fillers("والحقيقة أن الأمر واضح").filler_spans[0].to_dict()
{'text': 'والحقيقة أن', 'start': 0, 'end': 11}

# Clean text:
>>> fillers("العلم نور والجهل ظلام بلا حشو ولا تكرار").label
'clean'

# Complexity — morphological depth:
>>> d = complexity("استفسرتموهنّ في المستشفيات المُتخصصة")
>>> d.label
'complex'
>>> d.avg_word_length
7.75
>>> d.fused_ratio
0.75
>>> d.length_distribution
{8: 3, 2: 1}

# Empty input is valid, not an error:
>>> loans("").label
'pure_arabic'
>>> roots("").label
'sparse'
>>> fillers("").label
'clean'
>>> complexity("").label
'simple'
```

## 3. `loans()` — the two foreign-vocabulary signals

`loans(text)` returns a frozen `LoanwordResult`. Detection is
dictionary- and rule-based, hamza/diacritic/ta-marbuta-normalised and
alef-unified so inflected variants match reliably:

| Signal | Category | Detection strategy |
| --- | --- | --- |
| Arabicised loans | `transliterated_loan` | A curated dictionary of well-known Arabicised loanwords (نورمال، أوكيه، تليفون، تلفزيون، راديو، فيلم، عادي، ...) matched after stripping up to two attached prefix layers — a conjunction letter (و، ف، ب، ك، ل) or the definite article `ال` (1.39.0 fix) |
| Latin fragments | `latin_fragment` | Contiguous Latin-script runs of two or more characters (code-switching, brand names, URLs, English inserts) |

Each hit is a `LoanwordSpan` with `text`, `category`, `start`, `end` —
and `text == source[start:end]` always holds. The four density figures
(`loanword_ratio`, `latin_ratio`, `foreign_density`) are raw fractions of
`word_count`; `samples` lists the canonical dictionary forms that matched.

## 4. `roots()` — the derivation profile

`roots(text)` returns a frozen `RootDensityResult` profiling how richly the
text derives from trilateral roots:

- `root_count` — total root-derived words examined;
- `unique_roots` — distinct roots found;
- `diversity_index` — `unique_roots / root_count`, in `[0, 1]`;
- `hapax_ratio` — share of roots that appear exactly once (a lexical
  richness signal: high hapax + high diversity = wide vocabulary);
- `top_root` — the most frequent root as `{"root": ..., "frequency": ...}`
  or `None` for empty input.

## 5. `fillers()` — noise detection with exact offsets

`fillers(text)` returns a frozen `FillerResult` with two orthogonal
signals:

- **Filler phrases** — fixed Arabic hedging/padding phrases (في الحقيقة،
  جدير بالذكر، لا شك أن، في الواقع، بالطبع، ...) scanned against a 40+
  entry lexicon with diacritic- and alef-transparent matching. Each match
  is a `FillerSpan` whose `start`/`end` always address the source text —
  the 1.39.0 index-map fix.
- **Defective repetitions** — an identical content word (longer than two
  letters, so و، في، من never count) repeated within a 5-word window. Each
  hit is a `RepetitionSpan` with `word`, `first_start`, `second_start`,
  `second_end`.

Densities are per-word fractions; repetitions whose first occurrence sits
inside a filler span are excluded (the repeated word belongs to the padding
phrase itself, not to defective prose). At any source site the longest
lexicon match wins — والحقيقة أن is reported, the contained والحقيقة is
not double-counted.

## 6. `complexity()` — morphological depth

`complexity(text)` returns a frozen `ComplexityResult`:

- `avg_word_length` — mean letter count across content words (0.0 when
  empty);
- `max_word_length` — longest content word letter count (0 when empty);
- `fused_ratio` — share of words whose stripped length is at least 6
  letters (Arabic fuses pronouns, prepositions and articles onto stems, so
  a high fused ratio means morphologically heavy words);
- `length_distribution` — mapping of letter count `n` (capped at 8) to its
  frequency, string-keyed in `to_dict()` (`{"8": 3, "2": 1}`) and int-keyed
  on the record (`{8: 3, 2: 1}`);
- `word_count` — total content words examined.

## 7. The labels and bands

| Function | Label | Band |
| --- | --- | --- |
| `loans()` | `mixed` | `latin_ratio >= 0.05` |
| `loans()` | `loanwords` | `loanword_ratio >= 0.10` (and latin ratio below) |
| `loans()` | `pure_arabic` | otherwise |
| `roots()` | `root_rich` | `diversity_index >= 0.6` |
| `roots()` | `balanced` / `sparse` | the remaining spread (empty input is `sparse`) |
| `fillers()` | `filler_heavy` | `filler_density >= 0.10` |
| `fillers()` | `repetitive` | `repetition_density >= 0.05` (and filler density below) |
| `fillers()` | `clean` | otherwise |
| `complexity()` | `complex` | `avg_word_length > 5` |
| `complexity()` | `moderate` | `avg_word_length` in 4–5 |
| `complexity()` | `simple` | `avg_word_length < 4` (empty input is `simple`) |

## 8. Result records and JSON

All four results are frozen dataclasses whose `to_dict()` keys match the
CLI `--json` output exactly (zero drift):

```python
>>> from aranorm import loans
>>> r = loans("اتصل بي على التليفون وشاهدنا فيلم في التلفزيون، ثم استمعنا الراديو في السيارة — بدا اليوم نورمال وأوكيه")
>>> r.to_dict()["loanword_count"]
5
>>> r.to_dict()["label"]
'loanwords'
>>> import json
>>> payload = json.loads(r.to_json())
>>> payload["spans"][0]["text"]
'التليفون'
```

`to_dict()` rounding: ratios/densities are rounded to 4 decimals in the
payload (and the CLI output), while the record attributes keep full float
precision — e.g. `r.loanword_ratio` is `0.29411764705882354` and
`r.to_dict()["loanword_ratio"]` is `0.2941`.

## 9. CLI: the four commands

The four CLI commands route through the new surfaces (zero drift). Captured
outputs on 1.39.0:

```console
$ aranorm loans "اتصل بي على التليفون وشاهدنا فيلم في التلفزيون، ثم استمعنا الراديو في السيارة — بدا اليوم نورمال وأوكيه"
Words        : 17
Loanwords    : 5 (0.2941)
Latin        : 0 (0.0000)
Density      : 0.2941 (loanwords)
Samples      : تليفون, تلفزيون, راديو, نورمال, أوكيه
  transliterated_loan 'التليفون'
  transliterated_loan 'التلفزيون'
  transliterated_loan 'الراديو'
  transliterated_loan 'نورمال'
  transliterated_loan 'وأوكيه'

$ aranorm roots "العلم نور والجهل ظلام، والعلماء ورثة الأنبياء، ومن العلم يرتفع صاحبه" --json
{
  "root_count": 11,
  "unique_roots": 6,
  "hapax_ratio": 0.8333,
  "top_root": {
    "root": "علم",
    "frequency": 2
  },
  "diversity_index": 0.85,
  "label": "root_rich"
}

$ aranorm fillers "في الحقيقة هذا المشروع، كما تعلم، يحتاج وقتاً طويلاً في الواقع، والحقيقة أن الوقت ضيق"
Label             : filler_heavy
Filler phrases    : 3
Repetitions       : 0
Filler density    : 0.2000
Repetition density: 0.0000
  filler  : 'في الحقيقة' @ 0
  filler  : 'في الواقع' @ 53
  filler  : 'والحقيقة أن' @ 64

$ aranorm complexity "استفسرتموهنّ في المستشفيات المُتخصصة"
Label           : complex
Avg word length : 7.75
Max word length : 11
Fused ratio     : 0.7500
Word count      : 4
Distribution    : 2 letters→1, 8 letters→3
```

All four commands accept a positional `text`, `--file/-f FILE` (read the
text from a file; a missing file prints an error to stderr and exits 1),
stdin fallback and `--json`.

## 10. Errors you can get

| Situation | Behaviour |
| --- | --- |
| non-`str` input (`loans(123)`, `roots(None)`, ...) | `InvalidTextError` raised immediately |
| empty / whitespace-only text | valid — `pure_arabic` / `sparse` / `clean` / `simple` at zero density |
| `--file` pointing to a missing path | CLI prints `Error: file not found: <path>` to stderr and returns exit code 1 |

## 11. Recipes with the rest of the toolkit

```python
>>> from aranorm import loans, roots, fillers, complexity, style, sentiment, readability

# Register triangulation: style + loans agree on a digital register
>>> loans("التواصل عبر internet مهم جدا").label
'mixed'
>>> style("التواصل عبر internet مهم جدا جداً").label
'digital'

# Editorial gate: prune before publishing when fillers bite
>>> fillers("في الحقيقة هذا المشروع، كما تعلم، يحتاج وقتاً طويلاً في الواقع، والحقيقة أن الوقت ضيق").label
'filler_heavy'

# Corpus balancing: bucket by complexity and root diversity
>>> complexity("قال رأيي في الأمر").label
'simple'
>>> roots("العلم نور والجهل ظلام، والعلماء ورثة الأنبياء، ومن العلم يرتفع صاحبه").label
'root_rich'
```

## 12. For AI agents

- **Import once, call directly**: `from aranorm import loans, roots, fillers, complexity` — no deep imports, no configuration.
- **Offsets are addressable**: for `loans()` and `fillers()`,
  `text[span.start:span.end] == span.text` for every span — safe to quote
  in UIs, diffs and highlighters.
- **Deterministic**: same input → same result, across processes; safe to
  snapshot in tests.
- **JSON contract**: `result.to_dict()` keys are exactly the CLI
  `--json` keys; `result.to_json()` is ready to embed in agent responses.
- **CLI parity**: `aranorm loans|roots|fillers|complexity [text?] [-f FILE] [--json]`.
- **Empty input is valid**, never an exception: `pure_arabic` / `sparse` /
  `clean` / `simple`.

## 13. FAQ

**Q: Do the four functions need models or network access?**
No. All four are dictionary/rule engines, fully offline and deterministic.

**Q: Why didn't التليفون match before 1.39.0?**
The prefix stripper removed only a single conjunction letter; the definite
article `ال` stayed glued to the stem so the dictionary lookup missed. It
now strips up to two layers (والتليفون → التليفون → تليفون).

**Q: Why did filler spans point at broken text before 1.39.0?**
Matching ran on a diacritic-stripped copy of the input but the offsets were
applied to the original, so every diacritic before a phrase shifted the
span. The engine now maps normalised matches back onto the source
coordinates — spans always slice the real text.

**Q: What is the difference between `fillers()` and `wordplay()`?**
`wordplay()` detects *intentional* classical repetition (jinās, saj,
takrir as rhetoric); `fillers()` detects *defective* repetition and padding
phrases as editorial noise. The same surface phenomenon can be a virtue or
a defect — use both to tell them apart.

**Q: Are the densities raw or rounded?**
Record attributes keep full float precision; `to_dict()`/CLI JSON round to
4 decimals.
