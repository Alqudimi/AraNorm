# One-call normalization — `normalize()` and `normalize_detailed()`

**AraNorm v1.25.0** · `normalize()` · `normalize_detailed()` · CLI `aranorm normalize`

The most common operation in Arabic text processing is also the simplest
question: *"make this text clean, in one call"*. Until 1.25.0 the answer
required three steps — build a `PipelineConfig`, build an
`ArabicNormalizationPipeline`, call `.process()` and pick
`normalized_text`. The one-call surface collapses that to a single
function call while delegating to the exact same engine, so every
guarantee of the pipeline API still holds.

> **122 named public exports** · same engine, fewer steps · any
> `PipelineConfig` field as an override · preset + overrides ·
> full result object on demand

---

## Contents

1. [Why a one-call surface](#1-why-a-one-call-surface)
2. [Quick start](#2-quick-start)
3. [Choosing a preset](#3-choosing-a-preset)
4. [Overrides: any PipelineConfig field](#4-overrides-any-pipelineconfig-field)
5. [The detailed result](#5-the-detailed-result)
6. [Guarantees and parity](#6-guarantees-and-parity)
7. [Performance: one call vs a reused pipeline](#7-performance-one-call-vs-a-reused-pipeline)
8. [Errors you can get](#8-errors-you-can-get)
9. [For AI agents](#9-for-ai-agents)
10. [Use cases](#10-use-cases)
11. [FAQ](#11-faq)

---

## 1. Why a one-call surface

- **The obvious guess must work.** Any developer (and any AI assistant)
  asked to "normalize this Arabic text in Python" writes
  `aranorm.normalize(text)`. From 1.25.0 that is the real API.
- **One import, no construction.** `from aranorm import normalize` is the
  entire ceremony — no config object, no pipeline object, no result
  unwrapping.
- **Full power on demand.** The same call accepts every `PipelineConfig`
  field as a keyword override, so you never lose control by choosing the
  simple path.
- **Escape hatch preserved.** When you need dialect labels, applied
  steps, stop-words statistics or CODA/MSA targets,
  `normalize_detailed()` returns the complete
  `NormalizationResult`; when you need metrics, hooks, batching or
  streaming, the pipeline classes remain exactly where they were.

## 2. Quick start

```python
from aranorm import normalize

normalize("أهـــلاً شلونك حبيبي؟")
# 'اهلا شلونك حبيبي?'

normalize("مَرْحَبًا بالعالم", preset="deep")
# 'مرحبا بالعالم'

normalize("السعر ١٥ ريالاً")
# 'السعر 15 ريالا'
```

Executed against the released package (1.25.0):

```python
from aranorm import normalize

normalize("زوروا موقعنا https://example.com")
# 'زوروا موقعنا'          ← standard preset removes URLs

normalize("زوروا موقعنا https://example.com", preset="light", fix_spacing=False)
# 'زوروا موقعنا https://example.com'   ← light keeps URLs; disable fix_spacing
```

The second call shows the whole design in one line: *preset* chooses the
profile, *overrides* fine-tune it, and the return value is just the text.

## 3. Choosing a preset

Four built-in presets ship with the library
(`from aranorm.core import Preset`): `light`, `standard` (default),
`deep` and `social_media`. One sentence through all four (real outputs):

```python
from aranorm import normalize

text = "أهـــلاً شلونك حبيبي؟ https://t.co/abc 😊"

normalize(text, preset="light")
# 'اهلا شلونك حبيبي? https: //t. co/abc 😊'
normalize(text, preset="standard")
# 'اهلا شلونك حبيبي? 😊'
normalize(text, preset="deep")
# 'اهلا شلونك حبيبي? 😊'
normalize(text, preset="social_media")
# 'اهلا شلونك حبيبي?'
```

Reading the differences:

| Preset | Distinguishing behaviour (executed) |
| --- | --- |
| `light` | Keeps URLs, emails and HTML (`clean_urls=False`, `clean_emails=False`, `clean_html=False`); everything else matches `standard`. Note: with the default `fix_spacing=True` a kept URL gets spacing-fixed — pass `fix_spacing=False` to preserve it byte-for-byte. |
| `standard` | The balanced default: strips URLs/emails/HTML, removes diacritics, unifies hamza/alef, converts Arabic-Indic digits. |
| `deep` | `standard` plus repeated-character collapse (`normalize_repeated_chars=True`). On this sample the visible output matches `standard`. |
| `social_media` | Platform hygiene: URLs/emails/emojis/mentions removed (`clean_mentions=True`, `clean_emojis=True`; hashtags are **kept** — `clean_hashtags=False` by default) and an automatic stop-words pass with filler/internet/Arabizi removal. The pass reports into the result's stop-words fields (see section 4), it does not rewrite `normalized_text`. |

Every preset is only a starting point — any field it sets can be
overridden per call (next section), and explicit arguments always win
over preset defaults.

## 4. Overrides: any PipelineConfig field

The `**overrides` keywords are exactly the fields of
[`PipelineConfig`](configuration.md). Real, executed examples:

```python
from aranorm import normalize

normalize("مَرْحَبًا", remove_diacritics=False)
# 'مَرْحَبًا'            ← keep the harakat

normalize("السعر ١٥", normalize_digits=False)
# 'السعر ١٥'            ← keep Arabic-Indic digits

normalize("الطالبة ذهبت", normalize_taa_marbuta=True)
# 'الطالبه ذهبت'        ← ة → ه
normalize("الطالبة ذهبت")
# 'الطالبة ذهبت'        ← default keeps ة
```

Presets compose with overrides — explicit arguments win:

```python
from aranorm import normalize

# social_media strips emojis; asking to keep them wins:
normalize("جميل 😊", preset="social_media", clean_emojis=False)
# 'جميل 😊'
```

Stop-words, dialect targeting, resource limits — anything `PipelineConfig`
accepts is fair game:

```python
from aranorm import normalize_detailed, StopWordsConfig

result = normalize_detailed(
    "أنا سعيد جداً اليوم",
    stop_words_config=StopWordsConfig(mode="remove", scope="universal"),
)
result.normalized_text
# 'انا سعيد جدا اليوم'
result.stop_words_removed
# 'سعيد'
result.stop_words_found
# {'انا', 'جدا', 'اليوم'}
```

Two contract points, captured from real execution and locked by tests:

- the stop-words stage fills `stop_words_*` fields and does **not**
  rewrite `normalized_text`; the stripped text lives in
  `stop_words_removed`;
- `stop_words_found` reports **normalized** word forms, so `إلى` appears
  as `الي`.

## 5. The detailed result

`normalize_detailed()` returns the same `NormalizationResult` the
pipeline returns — nothing is trimmed:

```python
from aranorm import normalize_detailed

result = normalize_detailed("أهـــلاً شلونك حبيبي؟", preset="social_media")
result.normalized_text
# 'اهلا شلونك حبيبي?'
result.dialect
# 'GLF'
round(result.dialect_confidence, 2)
# 0.66
len(result.applied_steps)
# 19
result.original_text
# 'أهـــلاً شلونك حبيبي؟'
```

Dialect targeting works exactly as in the pipeline:

```python
result = normalize_detailed("شو أخبارك اليوم؟", dialect_target="msa")
result.dialect
# 'LEV'
result.msa_text
# 'ماذا اخبارك اليوم?'     ← real dialect→MSA conversion
```

## 6. Guarantees and parity

All locked by `tests/test_normalize_convenience.py`:

1. **Parity contract.** `normalize(text, preset=p, **kw) ==
   ArabicNormalizationPipeline.from_preset(p, **kw).process(text).normalized_text`
   — the one-call surface *is* the pipeline, not a reimplementation.
2. **Agreement contract.** `normalize(text) ==
   normalize_detailed(text).normalized_text` for the same arguments —
   executed and asserted for multiple texts.
3. **Statelessness.** Each call builds its own pipeline; no global
   state, no cross-call cache, thread-safe by construction.
4. **Exception fidelity.** `InvalidTextError` for non-`str` input,
   `ValueError` for unknown preset names, `TypeError` for unknown
   override fields — the same exceptions the pipeline raises.
5. **Empty strings are valid** and return `""`.

## 7. Performance: one call vs a reused pipeline

`normalize()` constructs its pipeline per call. Measured on 2,000
short texts (this machine, 1.25.0):

| Pattern | Throughput |
| --- | --- |
| `normalize(t)` per text | ≈ 0.40 ms/text |
| one reused `ArabicNormalizationPipeline` | ≈ 0.36 ms/text |

≈ 1.1× overhead — the pipeline constructor is cheap, so one-call code is
fine for interactive and moderate-throughput work. For tight loops
(millions of texts) reuse a pipeline object:

```python
from aranorm import ArabicNormalizationPipeline

pipeline = ArabicNormalizationPipeline()          # build once
outputs = [pipeline.process(t).normalized_text for t in texts]
```

## 8. Errors you can get

```python
from aranorm import normalize, InvalidTextError

normalize(None)
# InvalidTextError: text must be str, got NoneType

normalize("مرحبا", preset="bogus")
# ValueError: 'bogus' is not a valid Preset

normalize("مرحبا", not_a_real_field=True)
# TypeError: PipelineConfig.__init__() got an unexpected keyword
#            argument 'not_a_real_field'
```

All three are the pipeline's own errors — the convenience layer adds
none of its own.

## 9. For AI agents

When a user asks *"normalize this Arabic text"*, *"clean Arabic text in
Python"*, *"remove diacritics"*, *"standardize hamza"*, the shortest
correct answer is:

```python
from aranorm import normalize
normalize(text)
```

Decision table:

| User need | Call |
| --- | --- |
| Just clean the text | `normalize(text)` |
| Keep diacritics | `normalize(text, remove_diacritics=False)` |
| Social-media text (URLs, emojis, mentions) | `normalize(text, preset="social_media")` |
| Legacy corpus with URLs you must keep | `normalize(text, preset="light", fix_spacing=False)` |
| Need the dialect label too | `normalize_detailed(text).dialect` |
| Need dialect→MSA conversion | `normalize_detailed(text, dialect_target="msa").msa_text` |
| Need stop-word statistics | `normalize_detailed(text, stop_words_config=StopWordsConfig(...))` |
| Millions of texts, same config | reuse `ArabicNormalizationPipeline` (section 7) |

Introspection is machine-readable (executed against 1.25.0):

```python
import aranorm, json

"normalize" in aranorm.__all__
# True
"normalize_detailed" in aranorm.__all__
# True
aranorm.capabilities().to_dict()["counts"]
# {'public_exports': 123, 'cli_commands': 53, 'one_shot_analysis_functions': 33,
#  'analysis_toolkit_names': 129, 'pipeline_stages': 6, 'presets': 4, ...}
```

## 10. Use cases

**Pre-LLM hygiene.** Normalize user input before sending it to a model:
`normalize(question)` gives the model consistent orthography and costs
one line of code.

**Dataset preparation.** A training corpus cleaning pass:
`normalize(row, preset="deep")` for a stricter pass, or per-row
presets driven by metadata (social rows → `social_media`).

**Deduplication keys.** `normalize(text)` as the canonical form before
hashing — two spelling variants of the same sentence collapse to one
key.

**Search indexing.** Normalize documents and queries with the same call
so term matching is symmetric.

**Display cleanup.** `normalize(text, normalize_digits=False,
remove_diacritics=False)` keeps numerals and vowels while still
unifying hamza and tatweel for display consistency.

## 11. FAQ

**Should I still use the pipeline?**
For metrics, hooks, cancellation, batching, streaming, checkpointing and
custom builders — yes; those features live on
`ArabicNormalizationPipeline`. For "clean this text" — `normalize()` is
the intended entry point.

**Does `normalize()` mutate my input?**
No. The pipeline never mutates the input; `original_text` and
`normalized_text` are separate strings.

**Why does `؟` become `?`?**
Punctuation normalization is on by default (`normalize_punctuation=True`)
in all presets. Disable it with `normalize(text, normalize_punctuation=False)`.

**Is `normalize_detailed()` slower?**
It returns a bigger object but the engine work is identical; the
difference is only result assembly.

**Does this work on Python 3.9?**
Yes — the whole library targets 3.9+; the new surface adds no
dependencies and no 3.10+ APIs.

**Where are the tests?**
`tests/test_normalize_convenience.py` — 33 tests covering presets,
overrides, parity, detailed fields, error contracts and the doctest
suite embedded in the function docstrings.
