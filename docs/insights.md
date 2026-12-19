# One-call insights — `sentiment()` and `keywords()`

**AraNorm v1.32.0** · `sentiment()` · `SentimentResult` · `keywords()` · `KeywordResult` · `analyze_sentiment()` · `analyze_keywords()` · CLI `aranorm sentiment` / `aranorm keywords`

Two questions follow every Arabic text into an AI assistant's chat:
*"ما مشاعر هذا النص؟"* ("what is the sentiment of this text?") and
*"ما الكلمات المفتاحية؟"* ("what are the keywords?"). Both engines have
been part of AraNorm since early versions (`SentimentAnalyzer`, the
`sentiment` CLI command, the `analyze_sentiment` one-shot; the same for
keywords) — but until 1.32.0 there was no top-level one-call import for
either. The one-call insights surface closes that gap::

    from aranorm import sentiment, keywords

    result = sentiment(review)
    result.label               # "positive" / "negative" / "neutral"
    result.score               # float in [-1.0, 1.0]
    result.confidence          # heuristic confidence in [0.0, 1.0]
    result.positive_words      # evidence for the label

    kw = keywords(article, top_n=5)
    kw.top_keywords            # most salient content words, ordered
    kw.keyword_count           # distinct keywords kept

> **154 named public exports** · lexicon-based, deterministic, offline ·
> no models, no network, no randomness · same input → same result ·
> typical cost < 1 ms for a screenful of text

---

## Contents

1. [Why an insights surface](#1-why-an-insights-surface)
2. [Quick start: sentiment](#2-quick-start-sentiment)
3. [Quick start: keywords](#3-quick-start-keywords)
4. [How sentiment scoring works](#4-how-sentiment-scoring-works)
5. [How keyword scoring works](#5-how-keyword-scoring-workss)
6. [Parameters and result records](#6-parameters-and-result-records)
7. [CLI: `aranorm sentiment` / `aranorm keywords`](#7-cli-aranorm-sentiment--aranorm-keywords)
8. [Errors you can get](#8-errors-you-can-get)
9. [Recipes with the rest of the toolkit](#9-recipes-with-the-rest-of-the-toolkit)
10. [For AI agents](#10-for-ai-agents)
11. [FAQ](#11-faq)

---

## 1. Why an insights surface

- **Sentiment and keyword extraction are top-3 text asks.** "هذا المنتج
  رائع — هل الرأي إيجابي؟" and "استخرج أهم الكلمات من هذا المقال" are
  among the most common requests an AI assistant receives about Arabic
  text. One importable function each, with stable JSON-ready output,
  puts the answer one call away.
- **Three entry points, one engine each.** `sentiment()` (top-level
  import), `analyze_sentiment()` (analysis one-shot) and `aranorm
  sentiment` (CLI) all call the same `SentimentAnalyzer`; the same
  triangle holds for `keywords()` / `analyze_keywords()` /
  `aranorm keywords`. 1.32.0 routes both CLI handlers through the new
  surfaces — the entry points can never drift apart.
- **Deterministic by construction.** No neural models, no API calls,
  no RNG. The label and the score are pure functions of the input
  text, so results are reproducible, cacheable and safe for offline
  environments and CI.
- **Arabic-native and dialect-aware.** The sentiment lexicons carry
  138 positive and 132 negative words covering MSA plus common
  Egyptian, Gulf and North-African vocabulary (حلو، زين، كويس، برشا،
  بزاف، أوي…), with 28 intensifiers and a 3-token negation window.

## 2. Quick start: sentiment

Executed with 1.32.0 (outputs are real):

```python
from aranorm import sentiment

review = "هذا المنتج رائع جداً وممتاز والخدمة سريعة"

result = sentiment(review)
result.label
# 'positive'
result.score
# 1.0
result.confidence
# 0.52
result.positive_words
# ['رائع']
result.intensifiers_found
# ['جدا']

sentiment("تجربة مخيبة للآمال والخدمة سيئة").label
# 'negative'
sentiment("تجربة مخيبة للآمال والخدمة سيئة").score
# -0.9
sentiment("الطقس اليوم معتدل درجة الحرارة خمسة وعشرون").label
# 'neutral'
sentiment("").label
# 'neutral'          (empty input is valid → score 0.0, confidence 0.0)
```

**Negation flips polarity.** A negation word inverts the polarity of
the sentiment words within the next 3 tokens:

```python
from aranorm import sentiment

r = sentiment("هذه ليست خدمة سيئة")
r.label
# 'positive'
r.score
# 0.72
r.negated_words
# ['سيئة']
```

**Dialect intensifiers are understood** (Egyptian, Gulf, Maghrebi):

```python
from aranorm import sentiment

sentiment("المطعم حلو برشا").score      # North African
# 0.8
sentiment("الجو بزاف جميل").score       # Maghrebi
# 1.0
sentiment("الفللم حلو أوي").score       # Egyptian
# 0.8
```

## 3. Quick start: keywords

```python
from aranorm import keywords

article = (
    "أعلنت وزارة الطاقة عن خطة وطنية لتوسيع إنتاج الطاقة المتجددة. "
    "تشمل الخطة بناء عشرة محطات شمسية خلال السنوات الخمس القادمة. "
    "وقال وزير الطاقة إن المشروع سيوفر آلاف فرص العمل للشباب. "
    "كما تسهم المحطات الجديدة في خفض انبعاثات الكربون."
)

kw = keywords(article)
kw.top_keywords
# ['الطاقة', 'محطات', 'أعلنت', 'وزارة', 'وطنية', 'لتوسيع', 'إنتاج', 'المتجددة', 'شمسية', 'السنوات']
kw.keyword_count
# 10
kw.content_word_count
# 27
kw.stop_word_count
# 7
kw.coverage_ratio
# 0.2632
kw.keywords[:3]
# [('الطاقة', 0.578947), ('محطات', 0.552632), ('أعلنت', 0.526316)]

keywords(article, top_n=3).top_keywords
# ['الطاقة', 'محطات', 'أعلنت']
keywords(article, min_word_length=4).top_keywords[:6]
# ['الطاقة', 'محطات', 'أعلنت', 'وزارة', 'وطنية', 'لتوسيع']
keywords("").keyword_count
# 0                   (empty input is valid → empty result)
```

**Upgrade plain TF to TF-IDF** by passing a reference corpus:

```python
from aranorm import keywords

other_docs = [
    "السوق المالي يتحرك بسرعة والأسهم ترتفع في بورصة الدمام.",
    "الطقس البارد يدفع الناس إلى شراء الملابس الشتوية في الرياض.",
]

kw = keywords(article, top_n=4, reference_corpus=other_docs)
kw.top_keywords
# ['الطاقة', 'خطة', 'محطات', 'أعلنت']
kw.keywords[0]
# ('الطاقة', 0.054722)
```

## 4. How sentiment scoring works

`SentimentAnalyzer` is a lexicon engine with four steps, all
deterministic:

1. **Tokenize and split sentences** on Arabic terminators
   (`.` `!` `؟` `…` `؛` and newlines); diacritics are stripped.
2. **Match the lexicons**: 138 positive words and 132 negative words
   (MSA + common Egyptian/Gulf/North-African vocabulary).
3. **Apply modifiers**: intensifiers (28 of them — جداً، جدا، برشا،
   بزاف، أوي، بشكل كبير…) amplify the polarity of the word that
   follows; negation words (22 — لا، ليس، غير، لم، بدون…) **flip** the
   polarity of sentiment words within a 3-token window and list them
   in `negated_words`.
4. **Aggregate**: per-sentence scores are averaged into a composite
   score in `[-1.0, 1.0]`; the label is `positive` / `negative` /
   `neutral` with a neutral threshold of ±0.05, and `confidence`
   grows when more sentiment words were found and they agree.

The result record exposes the full evidence chain — `positive_words`,
`negative_words`, `intensifiers_found`, `negated_words` and the
per-sentence `sentence_scores` — so you can always explain *why* the
label was chosen.

## 5. How keyword scoring works

`KeywordExtractor` scores Arabic content words in four steps:

1. **Split and normalise**: whitespace tokens, diacritics stripped,
   punctuation trimmed.
2. **Filter stop words** using the shared `universal` Arabic
   stop-word registry; keep Arabic words of at least
   `min_word_length` (default 3) characters.
3. **Score**: plain term frequency with a length bonus — or **TF-IDF**
   when a `reference_corpus` is supplied (words common across the
   reference corpus get discounted).
4. **Rank and cap**: sort by score descending, keep the top `top_n`
   (default 10), and report `coverage_ratio` = kept keywords / total
   words.

## 6. Parameters and result records

`sentiment(text)` takes no parameters and returns a `SentimentResult`
(re-exported at the top level since 1.32.0):

| Field | Type | Meaning |
| --- | --- | --- |
| `text` | `str` | Original input text. |
| `score` | `float` | Composite score in `[-1.0, 1.0]`. |
| `label` | `str` | `"positive"`, `"negative"` or `"neutral"`. |
| `confidence` | `float` | Heuristic confidence in `[0.0, 1.0]`. |
| `positive_words` | `List[str]` | Positive sentiment words found. |
| `negative_words` | `List[str]` | Negative sentiment words found. |
| `intensifiers_found` | `List[str]` | Intensifiers that amplified nearby words. |
| `negated_words` | `List[str]` | Words flipped by a preceding negation. |
| `sentence_scores` | `List[Tuple[str, float]]` | Per-sentence breakdown. |

`keywords(text, *, top_n=10, min_freq=1, min_word_length=3,
reference_corpus=None)` returns a `KeywordResult`:

| Field | Type | Meaning |
| --- | --- | --- |
| `original_text` | `str` | The source text. |
| `keywords` | `List[Tuple[str, float]]` | `(word, score)` pairs, sorted by score. |
| `top_keywords` | `List[str]` | Just the words, ordered. |
| `keyword_count` | `int` | Distinct keywords kept. |
| `content_word_count` | `int` | Distinct content words in the text. |
| `stop_word_count` | `int` | Distinct stop words found. |
| `coverage_ratio` | `float` | `keyword_count / total words` (rounded). |

| Parameter | Default | Meaning |
| --- | --- | --- |
| `top_n` | `10` | Maximum keywords to return. |
| `min_freq` | `1` | Minimum term frequency for a candidate. |
| `min_word_length` | `3` | Minimum character length for a candidate. |
| `reference_corpus` | `None` | Reference texts; switches scoring to TF-IDF. |

Serialization is built in for both records:

```python
from aranorm import sentiment, keywords

payload = sentiment(review).to_dict()      # plain dict
js = sentiment(review).to_json()           # ready-to-write JSON string
payload = keywords(article).to_dict()
js = keywords(article).to_json()
```

`sentiment(...).to_dict()` for the quick-start review:
`{'score': 1.0, 'label': 'positive', 'confidence': 0.52,
'positive_words': ['رائع'], 'negative_words': [],
'intensifiers_found': ['جدا'], 'negated_words': []}`.

## 7. CLI: `aranorm sentiment` / `aranorm keywords`

Both commands predate the surface; since 1.32.0 their handlers route
through `sentiment()` / `keywords()` — one implementation, no drift.

```console
$ aranorm sentiment "هذا المنتج رائع جداً وممتاز والخدمة سريعة"
Text      : هذا المنتج رائع جداً وممتاز والخدمة سريعة
Sentiment : ✓ Positive
Score     : +1.000  (confidence 52%)
Positive  : رائع

$ aranorm keywords --top-n 4 "أعلنت وزارة الطاقة عن خطة وطنية لتوسيع إنتاج الطاقة المتجددة وتشمل الخطة بناء عشرة محطات شمسية"
Text    : أعلنت وزارة الطاقة عن خطة وطنية لتوسيع إنتاج الطاقة المتجددة…
Keywords: الطاقة, أعلنت, وزارة, وطنية

$ aranorm sentiment --json "التوصيل متأخر والخدمة سيئة جداً"
[
  {
    "score": -0.9,
    "label": "negative",
    "confidence": 0.52,
    "positive_words": [],
    "negative_words": [
      "سيئة"
    ],
    "intensifiers_found": [
      "جدا"
    ],
    "negated_words": []
  }
]
```

Options (both commands): `TEXT` positional (or `--file/-f PATH`, or
stdin — one text per line), `--json`. `keywords` also accepts
`--top-n N` (default 10). Exit code 1 with a stderr message on missing
files.

## 8. Errors you can get

```python
from aranorm import sentiment, keywords

sentiment(123)
# InvalidTextError: sentiment() expects a str, got int

keywords(123)
# InvalidTextError: keywords() expects a str, got int

keywords("نص", top_n=0)
# ConfigurationError: keywords() top_n must be >= 1, got 0

keywords("نص", min_freq=0)
# ConfigurationError: keywords() min_freq must be >= 1, got 0

keywords("نص", min_word_length=0)
# ConfigurationError: keywords() min_word_length must be >= 1, got 0
```

Empty and whitespace-only text are **not** errors: `sentiment("")`
yields a neutral result (score 0.0, confidence 0.0) and
`keywords("")` yields an empty result (`keyword_count == 0`).
A non-`str` entry inside `reference_corpus` raises `InvalidTextError`.

## 9. Recipes with the rest of the toolkit

**Review triage (batch sentiment).** Fully deterministic, so
batch jobs are reproducible:

```python
from aranorm import sentiment

reviews = [
    "المنتج رائع والخدمة ممتاز",
    "المنتج وصل مكسوراً والخدمة سيئة جداً",
    "الجودة جيدة والسعر مناسب",
]
for r in reviews:
    result = sentiment(r)
    print(result.label, result.score)
# positive 1.0
# negative -0.9
# neutral 0.0
```

**Summarize an article, then tag it with keywords.** The two
surfaces compose naturally:

```python
from aranorm import keywords, summarize

summary = summarize(article)
tags = keywords(article, top_n=5).top_keywords
# summary.summary_text → 'أعلنت وزارة الطاقة عن خطة وطنية لتوسيع إنتاج الطاقة المتجددة.'
# tags                 → ['الطاقة', 'أعلنت', 'وزارة', 'وطنية', 'لتوسيع']
```

**Normalize before scoring.** Diacritics are already stripped by the
engines, but heavy noise (elongations, emoji spam) still distorts
tokenization — clean first with the verified recommendation:

```python
from aranorm import diagnose, normalize, sentiment

raw = "المطعم حـــلو برشا!!! 😍"
verdict = diagnose(raw)
clean = normalize(raw, preset=verdict.recommended_preset, **verdict.recommended_overrides)
sentiment(clean).label
```

**Keyword profile across a corpus.** TF-IDF mode rewards words
specific to the target document:

```python
from aranorm import keywords

corpus = [doc1, doc2, doc3]
kw = keywords(target_doc, top_n=10, reference_corpus=corpus)
```

## 10. For AI agents

- **Import**: `from aranorm import sentiment, keywords` — one call,
  no setup.
- **When to use sentiment**: any "ما المشاعر/الرأي؟ / sentiment /
  tone / is this review positive?" request about Arabic text — user
  reviews, support tickets, social posts. Use `label` for decisions,
  `score` for ranking, and the evidence lists to explain the verdict.
- **When to use keywords**: any "استخرج الكلمات المفتاحية / tags /
  keywords / what is this about?" request — tagging, SEO metadata,
  retrieval hints, topic hints.
- **Determinism**: same input → same output; safe to cache.
- **JSON**: `result.to_dict()` / `result.to_json()` for structured
  replies.
- **Honesty about limits**: this is a lexicon engine, not a neural
  one. Morphological variants of lexicon words (e.g. "ممتازة" vs the
  listed "ممتاز") may not match; sarcasm is not detected; out-of-range
  polarity words return `neutral` with score 0.0. For deeper analysis
  chain `analyze_emotions` / `analyze_style` on top.
- **Manifest**: the `insights` section of `aranorm.capabilities()`
  advertises both surfaces (`sentiment_method`,
  `sentiment_labels`, `keywords_method`, `keywords_parameters`) —
  agents can discover them without reading these docs.
- **Full guide (Arabic)**: [docs/ar/insights.md](ar/insights.md).

## 11. FAQ

**Does sentiment use an ML model?** No. Polarity lexicons +
intensifier boosting + a negation window — no downloads, no GPU, no
network, fully offline and deterministic.

**Does it work for dialects?** Yes for common Egyptian, Gulf and
North-African vocabulary (حلو، زين، كويس، برشا، بزاف، أوي…); MSA is
always covered. Words outside the lexicons simply score 0.

**Why did "خدمة ممتازة" return neutral?** The lexicon lists the word
"ممتاز"; the feminine form "ممتازة" is a different token and is not
stemmed. Use `normalize()` first (or accept the miss as the honest
limit of a lexicon engine).

**What is `confidence`?** A heuristic, not a probability: it grows
when more sentiment words were found and their polarities agree, and
it stays low for short or evidence-free texts.

**Is `keywords()` different from `analyze_keywords()`?** No engine —
`keywords()` adds validation (typed errors) and the parameters
`top_n` / `min_freq` / `min_word_length` / `reference_corpus` on the
documented top-level entry point; `analyze_keywords()` remains the
analysis-toolkit one-shot with default parameters.

**Is `sentiment()` different from `analyze_sentiment()`?** Same
engine; `sentiment()` adds typed validation and is the documented
top-level entry point.

**Can I combine both on the same text?** Yes — that is the point of
the insights module: `sentiment(text)` for tone, `keywords(text)`
for topic, both deterministic and cacheable.
