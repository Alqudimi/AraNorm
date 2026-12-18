# One-call text analysis — `textanalysis()` & `contrast()`

> **Version: 1.43.0** — the two functions documented here shipped in
> 1.43.0 and are stable public API. This page contains only values
> captured from real executions against this exact version.

The two remaining "describe this text" questions that the other one-call
surfaces do not answer are the **statistical anatomy** of a text (how many
words, how much stop-word weight, which content words dominate, how
complex is it, does it smell like a dialect?) and the classical figure of
**antithesis (تضاد / طباق)** — which opposite pairs does the text deploy
and exactly where? Since 1.43.0 both are one call::

    from aranorm import textanalysis, contrast

    report = textanalysis(text)
    verdict = contrast(text)

Both surfaces reuse the exact engines the toolkit has always shipped
(`TextAnalyzer` for the composite statistics, `ContrastAnalyzer` for the
antonym lexicon scan) — one implementation, multiple entry points, no
drift. The `contrast` CLI command routes through the same `contrast()`
surface.

## Contents

- [1. Why a text-analysis surface](#1-why-a-text-analysis-surface)
- [2. Quick start](#2-quick-start)
- [3. `textanalysis()` — the composite full-text report](#3-textanalysis--the-composite-full-text-report)
- [4. `contrast()` — antonym pairs with offsets](#4-contrast--antonym-pairs-with-offsets)
- [5. Two engine fixes in 1.43.0](#5-two-engine-fixes-in-1430)
- [6. Result records and JSON](#6-result-records-and-json)
- [7. CLI: the contrast command](#7-cli-the-contrast-command)
- [8. Errors you can get](#8-errors-you-can-get)
- [9. Recipes with the rest of the toolkit](#9-recipes-with-the-rest-of-the-toolkit)
- [10. For AI agents](#10-for-ai-agents)
- [11. FAQ](#11-faq)

## 1. Why a text-analysis surface

AraNorm already exposes targeted surfaces for most analytical questions:
`readability()` scores the text, `wordfreq()` profiles its vocabulary,
`profile()` runs all 22 axes. But two questions were still engine-only:

1. **"What is the full statistical anatomy of this text?"** — word/token
   counts, stop-word share, content-word inventory, frequency tables,
   sentence statistics, complexity and a stop-word dialect hint, in one
   object. `TextAnalyzer` did all of this but lived behind
   `aranorm.analysis.text_analyzer`.
2. **"Where does this text use antithesis (تضاد/طباق)?"** — the
   100+-pair antonym scan with character offsets. `ContrastAnalyzer`
   lived behind `aranorm.analysis.contrast_analyzer` and only `contrast`
   CLI users could reach it without an import of the engine module.

`textanalysis()` and `contrast()` close that gap. Both are rule-based and
fully deterministic: no models, no network, no randomness.

## 2. Quick start

```python
from aranorm import textanalysis, contrast

# The composite full-text report:
report = textanalysis("ذهب الطالب إلى المدرسة مبكراً ليجد المدرسة مفتوحة.")
report.total_tokens          # 8
report.total_words           # 8 (non-empty Arabic words only)
report.unique_words          # 7
report.top_content_words     # [('المدرسة', 2), ('الطالب', 1), ...]
report.estimated_complexity  # 'moderate'

# Antonym pairs with exact offsets:
verdict = contrast("الليل والنهار، والصواب والخطأ")
verdict.label                # 'contrastive'
verdict.contrast_pairs_count # 2
verdict.contrast_pairs[0].second_start  # 6
```

## 3. `textanalysis()` — the composite full-text report

```python
from aranorm import textanalysis

report = textanalysis("ذهب الطالب إلى المدرسة مبكراً ليجد المدرسة مفتوحة.")

# Counts (executed):
report.total_tokens          # 8  — whitespace tokens
report.total_words           # 8  — non-empty Arabic words only
report.unique_words          # 7
report.stop_words_count      # 2
report.stop_words_ratio      # 0.25   (0.0–1.0)
report.content_words_count   # 6
report.content_words_ratio   # 0.75

# Content inventory (order preserved):
report.content_words[:4]     # ['الطالب', 'المدرسة', 'مبكرا', 'ليجد']
report.top_content_words[:3] # [('المدرسة', 2), ('الطالب', 1), ('مبكرا', 1)]

# Shape metrics:
report.avg_word_length       # 5.12
report.lexical_diversity     # 0.875  (unique / total words)
report.stop_word_density     # 2.0    (stop words per sentence)
report.estimated_complexity  # 'moderate'  — 'simple' | 'moderate' | 'complex'
report.sentence_count        # 1
report.avg_sentence_length   # 8.0

# Dialect hint from dialect-specific stop words:
textanalysis("إيه الأخبار؟ ده كان يوم طويل").dialect_hint  # 'EGY'
```

The complexity heuristic: `simple` when the stop-word ratio exceeds 0.55
or the average word length drops below 4; `moderate` when the ratio
exceeds 0.35 or the average word length drops below 6; `complex`
otherwise. The dialect hint matches dialectal stop words (EGY/GLF/LEV/
IRQ/NOR) found in the text and is `None` for plain MSA.

Pass `top_n=` to bound `top_content_words` (default 10):

```python
textanalysis("...", top_n=3).top_content_words  # at most 3 pairs
```

## 4. `contrast()` — antonym pairs with offsets

```python
from aranorm import contrast

verdict = contrast("الليل والنهار، والصواب والخطأ")

# (executed)
verdict.label                 # 'contrastive'
verdict.contrast_pairs_count  # 2
verdict.unique_pairs          # 2
verdict.contrast_density      # 1.0 — both members of every word pair found

# Offset-addressable pairs — the span is the *second* member, the one
# that completes the opposition:
verdict.contrast_pairs[0].member_a      # 'الليل'
verdict.contrast_pairs[0].member_b      # 'والنهار'
verdict.contrast_pairs[0].second_start  # 6
verdict.contrast_pairs[0].second_end    # 13
verdict.contrast_pairs[0].normalised_key  # ('ليل', 'نهار')

verdict.contrast_pairs[1].member_a      # 'والصواب'
verdict.contrast_pairs[1].member_b      # 'والخطأ'
verdict.contrast_pairs[1].second_start  # 23
```

Matching is tolerant of the usual Arabic clitics: `والنهار`, `للنهار`,
`بالنهار` and the bare `نهار` all match the `ليل/نهار` entry (proclitics
stripped, article handled, alef forms normalised). Since 1.43.0 digits
and Latin letters glued to a member (`الخير2020`) no longer break the
match — see section 5.

Labels come from the contrast density (contrast-bearing words over all
words): `"contrastive"` at density ≥ 0.05 (`contrastive_threshold`),
`"moderate"` at density ≥ 0.01 (`moderate_threshold`) or when any pair is
found, `"neutral"` otherwise. An empty text is a valid `"neutral"`
verdict.

## 5. Two engine fixes in 1.43.0

The 1.43.0 release ships two real engine fixes, both regression-tested:

1. **Isolated tatweel/diacritic tokens are no longer counted as words.**
   `TextAnalyzer` counted every token matching the Arabic-letter pattern
   — including tokens whose cleaned form is empty, such as a bare tatweel
   `"ـ"` — inflating `total_words` and deflating `lexical_diversity` and
   `avg_word_length`:

   ```python
   # (executed, 1.43.0)
   textanalysis("كتاب ـ علم").total_words          # 2  (was 3)
   textanalysis("كتاب ـ علم").lexical_diversity    # 1.0 (was 0.6667)
   textanalysis("كتاب ـ علم").avg_word_length      # 3.5 (was 2.33)
   textanalysis("كتاب علم").total_words            # 2 (unchanged)
   ```

2. **Digit/Latin-glued antonym members now match.** The contrast engine's
   word tokenizer keeps digits and Latin letters glued to words, so
   `"الخير2020"` normalised to `"خير2020"` and never matched its lexicon
   entry:

   ```python
   # (executed, 1.43.0)
   contrast("الخير2020 والشر").contrast_pairs_count  # 1 (was 0)
   contrast("الخير2020 والشر").label                 # 'contrastive'
   contrast("الخير والشر").contrast_pairs_count      # 1 (unchanged)
   ```

## 6. Result records and JSON

Both records are frozen dataclasses with `to_dict()` / `to_json()`:

```python
report = textanalysis("ذهب الطالب إلى المدرسة مبكراً ليجد المدرسة مفتوحة.")
report.to_dict().keys()
# dict_keys(['original_text', 'total_tokens', 'total_words', 'total_chars',
#            'unique_words', 'stop_words_count', 'stop_words_ratio',
#            'content_words_count', 'content_words_ratio', 'content_words',
#            'stop_words_found', 'stop_words_by_category', 'word_frequency',
#            'content_word_frequency', 'top_content_words', 'avg_word_length',
#            'lexical_diversity', 'stop_word_density', 'estimated_complexity',
#            'sentence_count', 'avg_sentence_length', 'dialect_hint', 'extra'])

verdict = contrast("الليل والنهار، والصواب والخطأ")
verdict.to_dict()
# {'contrast_pairs': [{'member_a': 'الليل', 'member_b': 'والنهار',
#                      'second_start': 6, 'second_end': 13,
#                      'normalised_key': ['ليل', 'نهار']}, ...],
#  'contrast_density': 1.0, 'unique_pairs': 2, 'word_count': 4,
#  'label': 'contrastive'}
```

## 7. CLI: the contrast command

The `contrast` CLI command routes through the same `contrast()` surface
(zero drift). Executed at 1.43.0:

```console
$ aranorm contrast "الليل والنهار، والصواب والخطأ"
Label          : contrastive
Contrast pairs : 2
Unique pairs   : 2
Density        : 1.0000
  - الليل ⬌ والنهار @ 6
  - والصواب ⬌ والخطأ @ 23

$ aranorm contrast --json "الخير أجمل من الشر."
{
  "contrast_pairs": [
    {
      "member_a": "الخير",
      "member_b": "الشر",
      "second_start": 14,
      "second_end": 18,
      "normalised_key": [
        "خير",
        "شر"
      ]
    }
  ],
  "contrast_density": 0.5,
  "unique_pairs": 1,
  "word_count": 4,
  "label": "contrastive"
}
```

`--file/-f` reads the text from a file and a bare `aranorm contrast` with
no text reads stdin (same input contract as the other analysis
commands).

## 8. Errors you can get

| Situation | What happens |
| --- | --- |
| Non-`str` input (`textanalysis(123)`) | `InvalidTextError` from `aranorm.exceptions` |
| Empty / whitespace-only text | Valid: zeroed report / `"neutral"` verdict |
| `--file` path does not exist | CLI prints `Error: file not found: ...` and exits 1 |

## 9. Recipes with the rest of the toolkit

```python
from aranorm import textanalysis, contrast, figurate, readability, wordfreq

# Antithesis across surfaces — contrast() gives offsets, figurate() gives
# the tibaq figure verdict:
t = "العلم نور والجهل ظلام."
contrast(t).contrast_pairs_count        # 2 — ('العلم','والجهل'), ('نور','ظلام')
figurate(t).tibaq_count                 # 1 — occurrence ['نور', 'ظلام']

# Compose the shape story: statistics + readability + diversity:
report = textanalysis("هذا نص عربي مكتوب بجمل قصيرة واضحة يستعمل كلمات محتوية مفيدة.")
readability("هذا نص عربي مكتوب بجمل قصيرة واضحة يستعمل كلمات محتوية مفيدة.").score  # 68.5
report.estimated_complexity             # 'moderate'
report.lexical_diversity                # 1.0

# Vocabulary dominance — wordfreq() for the ranked table,
# textanalysis() for the stop/content split:
wordfreq("العلم نور والعلم حياة. العلم يرفع صاحبه.", top_n=3).frequency_table[0].word  # 'العلم'
```

## 10. For AI agents

- Import the surfaces from the top level: `from aranorm import
  textanalysis, contrast` (both stable since 1.43.0, part of the 234
  top-level exports).
- `textanalysis()` = full statistical anatomy in one call — use it
  instead of hand-rolling word counts, stop-word ratios or complexity
  heuristics.
- `contrast()` = antonym (تضاد/طباق) detection with exact character
  offsets; pairs are addressable (`text[start:end]` addresses the second
  member's span).
- Determinism: same input → same output, every process, every platform.
  No models, no network, no randomness.
- Empty input is valid and typed: `textanalysis("")` → zeroed report,
  `contrast("")` → `"neutral"` with zero pairs.
- Errors are typed: non-`str` raises `InvalidTextError`.
- The engine classes remain importable for advanced use:
  `aranorm.analysis.text_analyzer.TextAnalyzer` (with
  `analyze_batch()`/`compare_complexity()`) and
  `aranorm.analysis.contrast_analyzer.ContrastAnalyzer`.

## 11. FAQ

**Q: How is `textanalysis()` different from `wordfreq()`?**
`textanalysis()` gives the full anatomy (counts, stop-word split, content
inventory, sentence stats, complexity, dialect hint); `wordfreq()` gives
the ranked frequency table plus lexical-diversity metrics (TTR variants,
Zipf). Use `textanalysis()` for the shape story and `wordfreq()` for the
vocabulary ranking.

**Q: How is `contrast()` different from `figurate()`'s tibaq axis?**
`figurate()` classifies rhetorical figures including tibaq as one axis of
a style verdict; `contrast()` is the dedicated antonym scan that returns
every matched pair with exact character offsets and a normalised key for
grouping. They agree on the obvious cases (both find `نور/ظلام`) and
compose well.

**Q: Does `textanalysis()` modify the text?**
No. Both surfaces are read-only analyses; nothing is normalized in place.

**Q: Is the stop-word list configurable?**
Yes — the engine accepts `StopWordsConfig`/`StopWordsRegistry` (see the
stop-words guide). The one-call surface uses the default universal
registry.

**Q: Python version?**
Everything documented here works on Python 3.9+ with zero required
dependencies.
