# One-call composite reporting — `report()`

> **Version: 1.44.0** — the function documented here shipped in 1.44.0
> and is stable public API. This page contains only values captured from
> real executions against this exact version.

"Give me the whole picture of this text" has always meant nine separate
calls — statistics, sentiment, emotions, entities, topics, keywords,
readability, style and a summary. Since 1.44.0 it is one call::

    from aranorm import report

    r = report(text)

`report()` does not reimplement anything: it composes the nine
established one-call surfaces, so every field is bit-identical to
calling that surface directly — one implementation, ten entry points,
no drift. Everything is rule-based and fully deterministic: no models,
no network, no randomness.

## Contents

- [1. Why a reporting surface](#1-why-a-reporting-surface)
- [2. Quick start](#2-quick-start)
- [3. The `TextReport` record](#3-the-textreport-record)
- [4. The `overview` digest](#4-the-overview-digest)
- [5. Parameters and validation](#5-parameters-and-validation)
- [6. Empty input is valid](#6-empty-input-is-valid)
- [7. JSON and the CLI](#7-json-and-the-cli)
- [8. Engine fix in 1.44.0: keyword clitic merging](#8-engine-fix-in-1440-keyword-clitic-merging)
- [9. Recipes with the rest of the toolkit](#9-recipes-with-the-rest-of-the-toolkit)
- [10. For AI agents](#10-for-ai-agents)
- [11. FAQ](#11-faq)

## 1. Why a reporting surface

Every analytical question AraNorm answers already had a dedicated
one-call surface — `textanalysis()` for statistics, `sentiment()` for
polarity, `emotions()` for Plutchik buckets, `entities()` for named
entities, `topics()` for subject classification, `keywords()` for salient
content words, `readability()` for the 0–100 score, `style()` for the
register and `summarize()` for the extractive summary. That is the right
design for focused questions — but the most common real request is
simply **"analyze this text for me"**, and answering it meant wiring
nine calls and nine result records by hand.

`report()` closes that gap for AI agents, dashboards and pipelines that
want the full picture first and the drill-downs later. Each engine runs
exactly once; the composite record copies each verdict verbatim, so
drilling down into `sentiment()` later can never disagree with the
report you already showed.

## 2. Quick start

```python
from aranorm import report

r = report(
    "فاز المنتخب الوطني بالمباراة النهائية في الرياض مساء أمس وسط فرحة "
    "كبيرة جماهيره. وقال المدرب إن الفريق حقق إنجازاً رائعاً بعد عمل "
    "طويل، وأشاد الجماهير باللاعبين."
)

r.word_count             # 26
r.sentence_count         # 2
r.estimated_complexity   # 'moderate'
r.sentiment_label        # 'positive'
r.sentiment_score        # 0.425
r.dominant_emotion       # 'joy'
r.primary_topic          # 'sport'
r.topic_confidence       # 1.0
r.entity_count           # 2
r.entities_by_type       # {'person': 1, 'location': 1}
r.keywords               # ['المنتخب', 'الوطني', 'بالمباراة', 'النهائية', 'الرياض']
r.readability_label      # 'easy'
r.style_label            # 'digital'
r.summary_sentence_count # 2
```

## 3. The `TextReport` record

`TextReport` is a frozen dataclass — every field is copied verbatim from
the corresponding surface result (all values below executed on 1.44.0):

| Field | Composed from | Value on the sport text |
| --- | --- | --- |
| `original_text` | — | the input string, unchanged |
| `word_count` | `textanalysis().total_words` | `26` |
| `sentence_count` | `textanalysis().sentence_count` | `2` |
| `avg_sentence_length` | `textanalysis().avg_sentence_length` | `13.0` |
| `lexical_diversity` | `textanalysis().lexical_diversity` | `1.0` |
| `estimated_complexity` | `textanalysis().estimated_complexity` | `'moderate'` |
| `dialect_hint` | `textanalysis().dialect_hint` | `None` |
| `sentiment_label` | `sentiment().label` | `'positive'` |
| `sentiment_score` | `sentiment().score` | `0.425` |
| `dominant_emotion` | `emotions().dominant_emotion` | `'joy'` |
| `emotion_confidence` | `emotions().confidence` | `1.0` |
| `primary_topic` | `topics().primary_topic` | `'sport'` |
| `topic_confidence` | `topics().confidence` | `1.0` |
| `top_topics` | `topics().top_topics` | `['sport', 'community', 'culture']` |
| `entity_count` | `entities().entity_count` | `2` |
| `entities_by_type` | `entities().by_type` (counted) | `{'person': 1, 'location': 1}` |
| `keywords` | `keywords(top_n=…).top_keywords` | `['المنتخب', 'الوطني', 'بالمباراة', 'النهائية', 'الرياض']` |
| `keyword_count` | `keywords().keyword_count` | `5` |
| `readability_score` | `readability().score` | `65.58` |
| `readability_label` | `readability().readability_label` | `'easy'` |
| `style_label` | `style().label` | `'digital'` |
| `summary_text` | `summarize(max_sentences=…).summary_text` | both sentences ranked first (equals the input here) |
| `summary_sentence_count` | `summarize().summary_sentence_count` | `2` |

Zero-drift by construction — the composition is exactly these calls:

```python
from aranorm import sentiment

# executed equivalence check:
r = report("فاز المنتخب الوطني بالمباراة النهائية في الرياض مساء أمس.")
sentiment("فاز المنتخب الوطني بالمباراة النهائية في الرياض مساء أمس.").label == r.sentiment_label
# True
```

## 4. The `overview` digest

`overview` is a computed one-line digest, deterministic and stable for
JSON consumers:

```python
r = report("فاز المنتخب")
r.overview
# 'words=2 sentences=1 complexity=moderate sentiment=positive(0.9000) emotion=neutral(0.0000) '
#  'topic=sport(1.0000) entities=0[] keywords=[المنتخب، فاز] readability=easy(70.00) '
#  'style=digital summary_sentences=1'
```

It is included in `to_dict()` / `to_json()` under the key `"overview"`.

## 5. Parameters and validation

```python
report(text, *, top_n=5, max_sentences=2)
```

- `top_n` — how many keywords to keep (default 5, mirrors
  `keywords(top_n=…)`). Values `< 1` raise `ConfigurationError`.
- `max_sentences` — maximum sentences in the extractive summary
  (default 2, mirrors `summarize(max_sentences=…)`). Values `< 1`
  raise `ConfigurationError`.

```python
from aranorm import report

report("", top_n=0)
# ConfigurationError: report() top_n must be >= 1, got 0
report("", max_sentences=0)
# ConfigurationError: report() max_sentences must be >= 1, got 0
report(12345)
# InvalidTextError: report() expects a str, got int
```

## 6. Empty input is valid

Empty or whitespace-only text is not an error — each sub-verdict falls
back to its documented empty contract:

```python
r = report("")
r.word_count             # 0
r.estimated_complexity   # 'simple'
r.sentiment_label        # 'neutral'
r.dominant_emotion       # 'neutral'
r.primary_topic          # 'general'
r.entity_count           # 0
r.entities_by_type       # {}
r.keywords               # []
r.readability_label      # 'unknown'
r.style_label            # 'digital'
r.summary_text           # ''
```

## 7. JSON and the CLI

The record serializes with `to_dict()` / `to_json()`; the CLI command
routes through the same surface (zero drift):

```console
$ aranorm report "فاز المنتخب"
Words            : 2
Sentences        : 1
Complexity       : moderate
Sentiment        : positive (0.9000)
Dominant emotion : neutral (0.0000)
Topic            : sport (1.0000)
Entities         : 0
Keywords         : ['المنتخب', 'فاز']
Readability      : easy (70.00)
Style            : digital
Summary          : فاز المنتخب
```

Options: positional text or `--file/-f` (a missing file prints
`Error: file not found: …` to stderr and exits 1), `--top-n N`,
`--max-sentences N`, and `--json` for the exact `to_dict()` payload.

## 8. Engine fix in 1.44.0: keyword clitic merging

`report()` composes `keywords()`, so it inherits 1.44.0's real engine
fix: **`KeywordExtractor` used to report clitic-glued surface forms of
one word as unrelated keywords.** The solar text
"الطاقة الشمسية مصدر مهم للطاقة النظيفة والطاقة المتجددة" reported
`والطاقة` / `للطاقة` / `الطاقة` as three separate keywords with
frequency 1 each — the true frequency 3 of `الطاقة` (37.5% of that
text) was split across three entries and the real top keyword was
buried at score 0.625.

Candidates are now grouped by a conservative proclitic-stripped
canonical key, frequencies merged, and the representative surface form
(highest frequency, earliest-occurrence tie-break) kept:

```python
from aranorm import keywords

# executed on 1.44.0:
kw = keywords("الطاقة الشمسية مصدر مهم للطاقة النظيفة والطاقة المتجددة")
kw.keywords[0]           # ('الطاقة', 0.875)   — was ('الطاقة', 0.625)
kw.keyword_count         # 6                   — was 8
kw.top_keywords          # ['الطاقة', 'الشمسية', 'النظيفة', 'المتجددة', 'مصدر', 'مهم']
```

The stripping rules are deliberately conservative so root letters are
never eaten: `ال` needs ≥ 4 characters, the merged `لل` (لِ + ال drops
the alef) needs ≥ 5, the conjunction `و`/`ف` needs ≥ 5, and the
prepositions `ب`/`ل`/`ك` need ≥ 6 — so كتاب، لسان، لعبة، كريم، ولد، لكن
keep their leading letter. On a real news article the merged
`محطات`+`المحطات` (true frequency 2) now correctly outranks the
singletons:

```python
news = ("أعلنت وزارة الطاقة عن خطة وطنية لتوسيع إنتاج الطاقة المتجددة. "
        "تشمل الخطة بناء عشرة محطات شمسية خلال السنوات الخمس القادمة. "
        "وقال وزير الطاقة إن المشروع سيوفر آلاف فرص العمل للشباب. "
        "كما تسهم المحطات الجديدة في خفض انبعاثات الكربون.")
kw = keywords(news)
kw.top_keywords[:3]      # ['الطاقة', 'محطات', 'أعلنت']  — محطات now #2
```

The TF-IDF reference corpus is keyed canonically too, so merged
keywords still find their document frequency.

## 9. Recipes with the rest of the toolkit

```python
from aranorm import report, textanalysis

# Full picture first, then drill into the statistics you care about:
r = report(article)
if r.sentiment_label == "negative":
    stats = textanalysis(article)      # one engine, same numbers
    print(stats.top_content_words)

# Filter reports to the engines that matter for triage:
triage = {
    "topic": r.primary_topic,
    "sentiment": r.sentiment_label,
    "emotion": r.dominant_emotion,
    "readability": r.readability_label,
}
```

## 10. For AI agents

- Import: `from aranorm import report` — or call `aranorm.report(text)`
  directly on the package.
- One call returns statistics + sentiment + emotion + topic + entities +
  keywords + readability + style + summary; drill down with the dedicated
  surfaces (`sentiment(text)`, `topics(text)`, …) when a single verdict
  needs its evidence chain — the values are guaranteed to agree.
- `to_dict()` / `to_json()` are stable for programmatic consumption;
  `overview` is a compact deterministic digest.
- Empty text is valid (documented empty contracts per sub-verdict);
  non-`str` input raises `InvalidTextError`; `top_n`/`max_sentences < 1`
  raise `ConfigurationError`.
- The CLI is `aranorm report [TEXT] [--file FILE] [--top-n N]
  [--max-sentences N] [--json]`.
- Everything is deterministic: same input, same output, every run.

## 11. FAQ

**Q: Is `report()` slower than calling the nine surfaces?**
A: No — it calls each engine exactly once, which is precisely what you
would do by hand; there is no extra overhead beyond the record copy.

**Q: Does `report()` include the evidence chains (matched words,
entity spans, sentence scores)?**
A: No — the report carries the verdicts; call the dedicated surface
(`sentiment(text)`, `entities(text)`, `summarize(text)`, …) when you
need the evidence. The verdicts are guaranteed identical.

**Q: What is the difference between `report()` and `textanalysis()`?**
A: `textanalysis()` is the statistical anatomy only (counts, stop/content
split, frequency tables, complexity, dialect hint). `report()` starts
from that anatomy and adds sentiment, emotion, topic, entities,
keywords, readability, style and the summary.

**Q: Can I restrict which entity classes or topics are scanned?**
A: Not through `report()` — it runs the default full scans. Call
`entities(text, detect_types=[...])` / `topics(text, topics=[...])`
directly for the restricted variants.
