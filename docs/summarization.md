# One-call summarization — `summarize()`

**AraNorm v1.31.0** · `summarize()` · `SummaryResult` · `analyze_summary()` · CLI `aranorm summarize`

Every long Arabic document triggers the same first question from users
and AI assistants alike: *what is this text actually saying?* The
extractive engine has been part of AraNorm since early versions
(`ArabicTextSummarizer`, the `summarize` CLI command, the
`analyze_summary` one-shot) — but until 1.31.0 there was no top-level
one-call import for it. The one-call summarization surface closes that
gap::

    from aranorm import summarize

    result = summarize(article)
    result.summary_text            # the extractive summary
    result.summary_sentence_count  # sentences kept
    result.original_sentence_count # sentences in the source
    result.compression_ratio       # kept / original word count
    result.top_keywords            # content words driving the selection

> **150 named public exports** · fully extractive and deterministic ·
> no models, no network, no randomness · same input → same summary ·
> typical cost < 1 ms for a screenful of text

---

## Contents

1. [Why a summarization surface](#1-why-a-summarization-surface)
2. [Quick start](#2-quick-start)
3. [How sentence selection works](#3-how-sentence-selection-works)
4. [Parameters](#4-parameters)
5. [The SummaryResult record](#5-the-summaryresult-record)
6. [CLI: `aranorm summarize`](#6-cli-aranorm-summarize)
7. [Errors you can get](#7-errors-you-can-get)
8. [Recipes with the rest of the toolkit](#8-recipes-with-the-rest-of-the-toolkit)
9. [For AI agents](#9-for-ai-agents)
10. [FAQ](#10-faq)

---

## 1. Why a summarization surface

- **Summarization is the most-asked text question.** "لخّص هذا المقال"
  ("summarize this article") is among the most common requests an AI
  assistant receives about Arabic text. A single importable function
  with stable, JSON-ready output makes the answer one call away.
- **Three entry points, one engine.** `summarize()` (top-level import),
  `analyze_summary()` (analysis one-shot) and `aranorm summarize`
  (CLI) all call the same `ArabicTextSummarizer` — the surfaces can
  never drift apart. 1.31.0 routes the CLI handler through the new
  surface and adds a `--ratio` flag that was previously missing.
- **Deterministic by construction.** No neural models, no API calls,
  no RNG. The selection is a pure function of the input text, so it is
  safe for reproducible pipelines, tests and offline environments.
- **Arabic-native.** Stop-word filtering uses the shared `universal`
  Arabic stop-word registry; the sentence splitter understands Arabic
  terminators (`.` `!` `؟` `؛` `…`) and paragraph breaks; position
  bias mirrors journalistic Arabic prose conventions.

## 2. Quick start

Executed with 1.31.0 (outputs are real):

```python
from aranorm import summarize

article = (
    "أعلنت وزارة الطاقة أمس عن خطة وطنية جديدة لتوسيع إنتاج الطاقة "
    "المتجددة. وتشمل الخطة بناء عشرة محطات شمسية خلال السنوات الخمس "
    "القادمة. وقال وزير الطاقة إن المشروع سيوفر آلاف فرص العمل "
    "للشباب. كما تسهم المحطات الجديدة في خفض انبعاثات الكربون بنسبة "
    "كبيرة. ويرى خبراء أن الخطة تعزز مكانة الدولة في سوق الطاقة "
    "النظيفة. وتشير التقديرات إلى أن الاستثمار المطلوب يتجاوز عشرة "
    "مليارات دولار. ومن المتوقع أن تبدأ أعمال البناء مطلع العام القادم."
)

result = summarize(article)
result.summary_text
# 'أعلنت وزارة الطاقة أمس عن خطة وطنية جديدة لتوسيع إنتاج الطاقة المتجددة. كما تسهم المحطات الجديدة في خفض انبعاثات الكربون بنسبة كبيرة.'
result.summary_sentence_count, result.original_sentence_count
# (2, 7)
result.compression_ratio
# 0.3056
result.top_keywords[:3]
# ['الطاقة', 'الخطة', 'عشرة']
```

Shorter control forms:

```python
from aranorm import summarize

text = "العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. من جد وجد. ومن زرع حصد. النجاح يحتاج صبراً. الصبر مفتاح الفرج."

summarize(text).summary_text
# 'العلم نور. يفتح العقل أبواب الفهم.'          (default ratio=0.3 → 2 of 7)

summarize(text, ratio=0.5).summary_text
# 'العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. من جد وجد.'  (4 of 7)

summarize(text, max_sentences=1).summary_text
# 'العلم نور.'                                   (hard cap beats ratio)

summarize("جملة واحدة فقط.").summary_text
# 'جملة واحدة فقط.'                              (compression 1.0)

summarize("").summary_text
# ''                                             (empty in → empty out)
```

## 3. How sentence selection works

The engine scores every sentence and keeps the top *k*, re-emitted in
**original document order**:

1. **TF-IDF sentence scoring.** Each sentence is scored by the sum of
   its content words' TF-IDF weights: words that appear in fewer
   sentences (`idf`) but often within the sentence (`tf`) matter most.
2. **Position bias.** Sentences in the first ~20% of the document get
   a `position_weight` bonus (default 1.2×) — Arabic news prose leads
   with the substance.
3. **Stop-word filtering.** Function words (from the `universal`
   registry) and 1-character tokens never contribute, so the score
   reflects content only.
4. **Selection.** The highest-scoring *k* sentences are re-ordered
   back into their original positions — the summary reads as a
   coherent opening of the document, not a shuffled list.

The `top_keywords` field is derived from the document's global
frequency profile (words of ≥ 3 characters), which explains *why*
those sentences were chosen.

## 4. Parameters

| Parameter | Default | Meaning |
| --- | --- | --- |
| `ratio` | `0.3` | Target fraction of the document to keep, in `(0, 1]`. Ignored when `max_sentences` is given. |
| `max_sentences` | `None` | Hard cap on summary sentences; takes priority over `ratio`. |
| `min_sentences` | `1` | Minimum summary sentences even for very short documents. |
| `position_weight` | `1.2` | Bonus multiplier for lead sentences. |

```python
from aranorm import summarize

# Keep ~half of a 7-sentence document
summarize(text, ratio=0.5).summary_sentence_count
# 4

# At most 2 sentences regardless of document size
summarize(text, max_sentences=2).summary_sentence_count
# 2

# Never compress below 2 sentences, even for tiny inputs
summarize("جملة أولى. جملة ثانية.", min_sentences=2).summary_text
# 'جملة أولى. جملة ثانية.'
```

## 5. The SummaryResult record

`summarize()` returns the same `SummaryResult` the engine has always
produced (re-exported at the top level since 1.31.0):

| Field | Type | Meaning |
| --- | --- | --- |
| `original_text` | `str` | First ≤ 200 characters of the source. |
| `summary_text` | `str` | The extracted summary, sentences joined with spaces. |
| `summary_sentences` | `List[str]` | The selected sentences, in document order. |
| `sentence_scores` | `Dict[str, float]` | Every considered sentence → normalized score in `[0, 1]`; the maximum is exactly `1.0`. |
| `original_sentence_count` | `int` | Sentences in the source document. |
| `summary_sentence_count` | `int` | Sentences in the summary. |
| `compression_ratio` | `float` | `summary_words / original_words` (0.0 for empty input). |
| `top_keywords` | `List[str]` | Content words (≥ 3 chars) by document frequency, up to 10. |

Serialization is built in:

```python
from aranorm import summarize, SummaryResult

result = summarize(article)
payload = result.to_dict()           # plain dict
js = result.to_json()                # ready-to-write JSON string
restored = SummaryResult.from_dict(payload)   # round-trips losslessly
```

## 6. CLI: `aranorm summarize`

The command predates the surface; since 1.31.0 it also accepts
`--ratio` and reports errors from the same validation contract.

```console
$ aranorm summarize "العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. من جد وجد. ومن زرع حصد. النجاح يحتاج صبراً. الصبر مفتاح الفرج."
Compression : 7 → 3 sentences (43%)
Keywords    : نور, يفتح, العقل, أبواب, الفهم

Summary:
العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم.

$ aranorm summarize --ratio 0.5 "العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. من جد وجد. ومن زرع حصد. النجاح يحتاج صبراً. الصبر مفتاح الفرج."
Compression : 7 → 4 sentences (57%)
Keywords    : نور, يفتح, العقل, أبواب, الفهم

Summary:
العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. من جد وجد.

$ aranorm summarize --json --max-sentences 2 "العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. من جد وجد. ومن زرع حصد. النجاح يحتاج صبراً. الصبر مفتاح الفرج."
{
  "summary": "العلم نور. يفتح العقل أبواب الفهم.",
  "original_sentences": 7,
  "summary_sentences": 2,
  "compression_ratio": 0.2857,
  "top_keywords": ["نور", "يفتح", "العقل", "أبواب", "الفهم", "والعمل", "ثمرة", "زرع", "حصد", "النجاح"]
}
```

Options: `TEXT` positional (or `--file/-f PATH`, or stdin),
`--max-sentences N` (default 3), `--ratio F` (overrides
`--max-sentences`), `--json`. Exit code 1 with a stderr message on
missing files or invalid parameters.

## 7. Errors you can get

```python
from aranorm import summarize
from aranorm.exceptions import InvalidTextError, ConfigurationError

summarize(123)
# InvalidTextError: summarize() expects a str, got int

summarize("نص", ratio=0)
# ConfigurationError: summarize() ratio must be in (0, 1], got 0.0

summarize("نص", ratio=1.5)
# ConfigurationError: summarize() ratio must be in (0, 1], got 1.5

summarize("نص", max_sentences=0)
# ConfigurationError: summarize() max_sentences must be >= 1, got 0

summarize("نص", min_sentences=0)
# ConfigurationError: summarize() min_sentences must be >= 1, got 0
```

Empty and whitespace-only text are **not** errors: they yield an empty
`SummaryResult` (`summary_text == ""`, counts 0, ratio 0.0).

## 8. Recipes with the rest of the toolkit

**Diagnose before you summarize.** Very messy input (elongations,
emoji spam) dilutes the TF-IDF signal — normalize first:

```python
from aranorm import diagnose, normalize, summarize

raw = "أهـــلاً!!! شلونك؟  😊  العالم نور. والعمل ثمرة العلم."
verdict = diagnose(raw)
clean = normalize(raw, preset=verdict.recommended_preset, **verdict.recommended_overrides)
summary = summarize(clean)
```

**Summarize then extract keywords explicitly.** `top_keywords` comes
free, but the dedicated keyword extractor scores TF-IDF differently:

```python
from aranorm import summarize, analyze_keywords

summary = summarize(article)
kw = analyze_keywords(article)
# summary.top_keywords → document-frequency profile (selection explanation)
# kw.top_keywords      → TF-IDF keyword ranking (retrieval / tagging)
```

**Summarize each document in a collection.** Fully deterministic, so
batch jobs are reproducible:

```python
from aranorm import summarize

for doc in documents:
    r = summarize(doc, max_sentences=3)
    print(r.summary_text)
```

**Tokenize the summary for downstream indexing.** Spans stay
offset-addressable inside the summary string:

```python
from aranorm import summarize, sentences

summary = summarize(article).summary_text
for span in sentences(summary):
    print(span.start, span.end, span.text)
```

## 9. For AI agents

- **Import**: `from aranorm import summarize` — one call, no setup.
- **When to use**: any "لخّص / summarize / TL;DR / give me the gist"
  request about Arabic text; also as the cheap first stage before
  showing a long document to a model (send the summary + offsets).
- **Determinism**: same input → same output; safe to cache.
- **JSON**: `result.to_dict()` / `result.to_json()` for structured
  replies; `compression_ratio` tells the user how much was kept.
- **Fallback chain**: if the text is very messy, run
  `diagnose(text)` → apply its verified `recommendation` → then
  `summarize(...)`.
- **Manifest**: the `summarization` section of `aranorm.capabilities()`
  advertises this surface (`method: tfidf_extractive`,
  `position_bias: true`, parameters list) — agents can discover it
  without reading these docs.
- **Full guide (Arabic)**: [docs/ar/summarization.md](ar/summarization.md).

## 10. FAQ

**Does it use an ML model?** No. Pure TF-IDF + position bias over the
shared Arabic stop-word registry — no downloads, no GPU, no network,
fully offline and deterministic.

**Does it support dialectal Arabic?** Yes — the engine is
script-based, not variant-based; colloquial content words score
normally as long as they are repeated or salient in the document.

**What about non-Arabic text?** Works for any text with sentence
terminators; the stop-word filter is Arabic-focused, so Latin content
words are never filtered (they act as content words).

**Why did my one-sentence document return itself?** `min_sentences=1`
guarantees the summary is never empty for a non-empty document; a
single sentence is the whole document, so `compression_ratio` is 1.0.

**Is `summarize()` different from `analyze_summary()`?** No engine —
`summarize()` adds validation (typed errors) and is the documented
top-level entry point; `analyze_summary()` remains the analysis-toolkit
one-shot with default parameters.

**How do I cite which sentences were chosen?** Use
`result.summary_sentences` (ordered list) or
`result.sentence_scores` (every considered sentence with its score).
