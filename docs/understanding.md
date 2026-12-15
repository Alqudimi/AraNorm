# One-call understanding — `entities()` and `topics()`

**AraNorm v1.36.0** · `entities()` · `topics()` · `EntityAnalysisResult` · `EntitySpan` · `TopicClassificationResult` · `TopicScore` · `analyze_entities()` / `analyze_topics()` · CLI `aranorm entities` / `aranorm topics`

The two most-asked comprehension questions about any Arabic document — *"من أين متى؟ مَن ذُكر في هذا النص؟"* ("who is mentioned, where, when?") and *"ما موضوع هذا النص؟"* ("what is this text about?") — now have one-call answers. Both engines have been in AraNorm for many releases (`EntityAnalyzer`, `TopicClassifier`, the `entities` / `topics` CLI commands and the `analyze_entities` / `analyze_topics` one-shots) — but until 1.36.0 there was no top-level one-call import. The understanding surface closes that gap:

```python
from aranorm import entities, topics

r = entities(text)
r.entities            # offset-addressable EntitySpan records
r.by_type["person"]   # per-class grouped views
r.person_count        # per-class counters (6 classes)

t = topics(text)
t.primary_topic       # "sport" / "legal" / "economy" / ...
t.confidence          # normalised top-2 gap in [0.0, 1.0]
t.top_topics          # top-3 topic names
```

> **173 named public exports** · deterministic, offline · no models, no
> network, no randomness · same input → same result · typical cost < 1 ms
> for a screenful of text

**One implementation, three entry points, zero drift.** 1.36.0 routes the
`entities` and `topics` CLI handlers through the new surface: `entities()` /
`topics()` (top-level import), `analyze_entities()` / `analyze_topics()`
(analysis one-shots) and `aranorm entities` / `aranorm topics` (CLI) all call
the exact same engines and can never disagree.

---

## Contents

1. [Why an understanding surface](#1-why-an-understanding-surface)
2. [Quick start](#2-quick-start)
3. [Entity detection: six classes](#3-entity-detection-six-classes)
4. [Offsets, by_type and coverage](#4-offsets-by_type-and-coverage)
5. [Topic classification and confidence](#5-topic-classification-and-confidence)
6. [Result records and JSON](#6-result-records-and-json)
7. [CLI: `aranorm entities` / `aranorm topics`](#7-cli-aranorm-entities--aranorm-topics)
8. [Errors you can get](#8-errors-you-can-get)
9. [Recipes with the rest of the toolkit](#9-recipes-with-the-rest-of-the-toolkit)
10. [For AI agents](#10-for-ai-agents)
11. [FAQ](#11-faq)

---

## 1. Why an understanding surface

- **"Who/what/where" and "about what" are product questions.** Newsroom
  pipelines, CRM enrichment, RAG indexers and compliance screens all need
  to *find* the people, places, amounts and phone numbers in a text, and
  to route each document by topic — without spinning up an NER stack.
- **Deterministic by construction.** Rules and lexicons only: no neural
  models, no API calls, no RNG. The spans, the counters and the topic
  scores are pure functions of the input text, so results are
  reproducible, cacheable and safe for offline environments and CI.
- **Offset-addressable entity output.** Every entity carries exact
  `start`/`end` character offsets into the *original* string, so
  downstream tools can highlight or redact spans without re-detecting.
- **Typed validation.** Unknown entity types or topic labels, non-`str`
  inputs and out-of-range parameters raise the library's typed exceptions
  (`InvalidTextError` / `ConfigurationError`) — fail fast, fail clearly.
- **Three entry points, one engine.** The one-call surface, the
  `analyze_entities` / `analyze_topics` one-shots and the CLI commands
  share `EntityAnalyzer` / `TopicClassifier` — the 1.36.0 CLI routing
  change makes drift structurally impossible.

## 2. Quick start

Executed against `pip install aranorm` (1.36.0):

```python
>>> from aranorm import entities
>>> r = entities("زار الرئيس القاهرة صباح اليوم والتقى وزير الخارجية "
...              "لبحث استثمارات تتجاوز مليون دولار في مشروع شركة البترول")
>>> r.location_count
1
>>> r.entities[0].text
'القاهرة'
>>> r.entities[0].entity_type
'location'
>>> r.entities[0].confidence
0.8
```

Titles + names and phone numbers come out the same way:

```python
>>> p = entities("أتصل بالدكتور أحمد محمود على الرقم ٠٩٦٦٥٠١٢٣٤٥٦٧ أو عبر البريد")
>>> p.person_count, p.phone_count
(1, 1)
>>> p.entities[0].text
'أحمد محمود'
>>> p.entities[1].text
'٠٩٦٦٥٠١٢٣٤٥٦٧'
```

Topic classification answers "what is this about?" in one call:

```python
>>> from aranorm import topics
>>> t = topics("فاز المنتخب بالمباراة النهائية بعد هدف رائع في الدقيقة الأخيرة")
>>> t.primary_topic
'sport'
>>> t.confidence
1.0
>>> topics("المحامي حضر جلسة المحكمة بعد الاطلاع على القانون والمرافعة أمام القاضي").primary_topic
'legal'
```

Empty input is a valid verdict, not an error:

```python
>>> entities("").entity_count
0
>>> topics("").primary_topic
'general'
>>> topics("").confidence
0.0
```

## 3. Entity detection: six classes

`entities()` detects six entity classes (the public tuple
`aranorm.ENTITY_TYPES`):

| Class | What it finds | Typical signals |
| --- | --- | --- |
| `person` | People | Title markers (السيد، الدكتور، الوزير…) followed by name tokens; frequent Arabic personal names (أحمد، محمد…) |
| `location` | Places | Seed dictionary of well-known cities/countries (القاهرة، الرياض…) + geo-prefix absorption (مدينة، جبل، خليج…) |
| `organization` | Institutions | Seed dictionary of ministries, companies and bodies common in MSA media text |
| `money` | Amounts | Numeric amounts optionally bracketed by currency words (ريال، دولار…) |
| `date` | Dates | Gregorian and Hijri calendar patterns |
| `phone` | Numbers | International and national phone patterns |

Each result is a frozen `EntitySpan` with `text`, `start`, `end`,
`entity_type` and a deterministic `confidence` in `[0.0, 1.0]`. The result
record `EntityAnalysisResult` also carries per-class counters
(`person_count`, `location_count`, `organization_count`, `money_count`,
`date_count`, `phone_count`) and `coverage_ratio`.

Parameters:

| Parameter | Default | Meaning |
| --- | --- | --- |
| `detect_types` | all six | Restrict detection to a subset; unknown names raise `ConfigurationError`. |
| `name_threshold` | `1` | Minimum title-marker run length (in tokens) to accept a person span. |
| `location_override` | `None` | Extra location names merged into the built-in dictionary. |
| `organization_override` | `None` | Extra organization names merged into the built-in dictionary. |

```python
>>> r = entities("أتصل بالدكتور أحمد محمود على الرقم ٠٩٦٦٥٠١٢٣٤٥٦٧ أو زر القاهرة",
...              detect_types=["person", "location"])
>>> r.phone_count
0
>>> r.person_count, r.location_count
(1, 1)
```

## 4. Offsets, by_type and coverage

Offsets index the *original* input — slicing the text with them always
yields the span text:

```python
>>> text = "أتصل بالدكتور أحمد محمود على الرقم ٠٩٦٦٥٠١٢٣٤٥٦٧ أو عبر البريد"
>>> m = entities(text).entities[0]
>>> m.start, m.end
(14, 24)
>>> text[m.start : m.end]
'أحمد محمود'
```

`by_type` groups the same spans per class, and `coverage_ratio` is the
share of the text's characters covered by detected entities — useful as a
"how entity-dense is this document" signal for indexing decisions.

## 5. Topic classification and confidence

`topics()` scores every built-in topic lexicon against the document and
ranks topics by accumulated evidence. The public tuple
`aranorm.ALL_TOPICS` lists the thirteen scored labels:

```
community, culture, economy, education, environment, history, legal,
medical, news, religious, social, sport, technology
```

(`general` is the marker-free fallback verdict, not a scored lexicon.)

| Field | Meaning |
| --- | --- |
| `primary_topic` | The highest-scoring topic (or `general` when nothing matched). |
| `primary_score` | Raw evidence score (`0.0+`); longer matched terms weigh slightly more, repeated terms accumulate. |
| `confidence` | Normalised gap between the best and the runner-up score in `[0.0, 1.0]` — a text whose best topic clearly outruns the rest gets high confidence. |
| `scores` | Per-topic `TopicScore` records with `topic`, `score`, `matched_terms` (evidence chain, up to 20) and `coverage`. |
| `top_topics` | Top-3 topic names, ordered. |
| `word_count` / `topic_word_count` | Document words vs words that matched any topic lexicon. |

```python
>>> t = topics("فاز المنتخب بالمباراة النهائية بعد هدف رائع في الدقيقة الأخيرة",
...            topics=["sport", "economy", "technology"])
>>> t.primary_topic
'sport'
>>> t.top_topics
['sport', 'economy', 'technology']
>>> t.scores[0].matched_terms
['المنتخب']
```

## 6. Result records and JSON

`to_dict()` matches the CLI JSON keys exactly; `to_json()` serializes the
same payload. `EntityAnalysisResult`, `EntitySpan`,
`TopicClassificationResult` and `TopicScore` are re-exported at the top
level, so typed code can import them directly:

```python
>>> entities("أتصل بالدكتور أحمد محمود على الرقم ٠٩٦٦٥٠١٢٣٤٥٦٧ أو عبر البريد").to_dict()
{'original_text': 'أتصل بالدكتور أحمد محمود على الرقم ٠٩٦٦٥٠١٢٣٤٥٦٧ أو عبر البريد', 'entities': [{'text': 'أحمد محمود', 'start': 14, 'end': 24, 'entity_type': 'person', 'confidence': 0.85}, {'text': '٠٩٦٦٥٠١٢٣٤٥٦٧', 'start': 35, 'end': 48, 'entity_type': 'phone', 'confidence': 0.9}], 'by_type': {'person': [{'text': 'أحمد محمود', 'start': 14, 'end': 24, 'entity_type': 'person', 'confidence': 0.85}], 'phone': [{'text': '٠٩٦٦٥٠١٢٣٤٥٦٧', 'start': 35, 'end': 48, 'entity_type': 'phone', 'confidence': 0.9}]}, 'entity_count': 2, 'person_count': 1, 'location_count': 0, 'organization_count': 0, 'money_count': 0, 'date_count': 0, 'phone_count': 1, 'coverage_ratio': 0.3709677419354839}
```

```python
>>> topics("فاز المنتخب بالمباراة النهائية بعد هدف رائع في الدقيقة الأخيرة").to_dict()
{'original_text': 'فاز المنتخب بالمباراة النهائية بعد هدف رائع في الدقيقة الأخيرة', 'primary_topic': 'sport', 'primary_score': 1.35, 'confidence': 1.0, 'scores': [{'topic': 'sport', 'score': 1.35, 'matched_terms': ['المنتخب'], 'coverage': 0.03571428571428571}, {'topic': 'community', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}, {'topic': 'culture', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}, {'topic': 'economy', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}, {'topic': 'education', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}, {'topic': 'environment', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}, {'topic': 'history', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}, {'topic': 'legal', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}, {'topic': 'medical', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}, {'topic': 'news', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}, {'topic': 'religious', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}, {'topic': 'social', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}, {'topic': 'technology', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}], 'top_topics': ['sport', 'community', 'culture'], 'word_count': 9, 'topic_word_count': 1}
```

## 7. CLI: `aranorm entities` / `aranorm topics`

```
$ aranorm entities "أتصل بالدكتور أحمد محمود على الرقم ٠٩٦٦٥٠١٢٣٤٥٦٧ أو عبر البريد"
Text        : أتصل بالدكتور أحمد محمود على الرقم ٠٩٦٦٥٠١٢٣٤٥٦٧ أو عبر البريد
Entities    : 2
Persons     : 1
Locations   : 0
Orgs        : 0
Money       : 0
Dates       : 0
Phones      : 1

Detected entities:
  [person] أحمد محمود (14:24)
  [phone] ٠٩٦٦٥٠١٢٣٤٥٦٧ (35:48)
```

```
$ aranorm topics "فاز المنتخب بالمباراة النهائية بعد هدف رائع في الدقيقة الأخيرة"
Text          : فاز المنتخب بالمباراة النهائية بعد هدف رائع في الدقيقة الأخيرة
Primary topic : sport
Score         : 1.4
Confidence    : 100%
Topic words   : 1 / 9

Top topics:
  sport: 1.4 (coverage 4%)
  community: 0.0 (coverage 0%)
  culture: 0.0 (coverage 0%)
```

JSON mode (`--json`) prints exactly `to_dict()`; `--file FILE, -f FILE`
reads the file content and stdin is the fallback when no text or file is
given. Exit code `1` with a stderr message when the file does not exist.

## 8. Errors you can get

| Error | When |
| --- | --- |
| `InvalidTextError` | non-`str` input (`entities(12345)`, `topics(None)`), non-`str` entries in `detect_types` / `topics` / overrides — the message includes the received type. |
| `ConfigurationError` | unknown `detect_types` name, unknown topic label, empty restriction list, `name_threshold < 1`, `min_word_length < 2`. |
| file-not-found (CLI) | `--file` path does not exist → stderr message + exit code 1. |

Empty and whitespace-only text never raise — they yield a zero-entity
result / the `general` topic verdict.

## 9. Recipes with the rest of the toolkit

```python
from aranorm import entities, topics, redact, normalize

# 1. Redact personal data before sending text to a third-party model.
r = entities(text)
if r.phone_count or r.person_count:
    safe = redact(text, "numbers", "emails")

# 2. Route an incoming ticket feed by topic and priority.
for ticket in tickets:
    t = topics(ticket)
    route(ticket, bucket=t.primary_topic, urgent=(t.primary_topic == "legal"))

# 3. Build a who/where index for a news archive.
for article in archive:
    e = entities(normalize(article, preset="standard"))
    index[article_id] = [(s.entity_type, s.text, s.start) for s in e.entities]

# 4. Audit extraction coverage before trusting an index.
e = entities(text)
if e.coverage_ratio < 0.05:
    flag_for_manual_review(text)
```

## 10. For AI agents

- Import once: `from aranorm import entities, topics` — both return
  frozen records with `to_dict()` / `to_json()`; the CLI
  `aranorm entities [--json] [-f FILE]` / `aranorm topics [--json]
  [-f FILE]` print the identical payloads.
- Trust the offsets: `text[span.start : span.end]` always slices real
  characters of the input; highlight or redact, don't re-detect.
- `confidence` means two different things: for entities it is the
  deterministic per-span score; for topics it is the normalised top-2
  gap — check `scores` when topic confidence is low.
- The label universes are public: `aranorm.ENTITY_TYPES` (6 entity
  classes) and `aranorm.ALL_TOPICS` (13 scored topic labels); `general`
  is only a fallback verdict.
- Deterministic and offline: identical input → identical payload, safe
  to cache; no model downloads, no network.
- The machine-readable capability manifest (`aranorm capabilities
  --json`) has an `understanding` section with the functions, the entity
  types and the topic labels.
- AI-readable docs: `llms.txt` and `llms-full.txt` ship in the package
  and on GitHub; this guide is included in `llms-full.txt`.

## 11. FAQ

**Do entity extraction or topic classification need models?** No — both
engines are rule- and lexicon-based, fully deterministic, zero
dependencies, Python >= 3.9.

**Are the detected offsets stable?** Yes. Offsets index the original
input string byte-for-byte (character-for-character in Python terms).

**Can I add my own locations or organizations?** Yes — pass
`location_override=[...]` / `organization_override=[...]` to
`entities()`; the names are merged into the built-in dictionaries for
that call.

**Why did `entities()` miss an entity?** The engine is a conservative
rules-and-dictionary detector, not a neural NER: it prefers precision
over recall. Merge domain names through the override parameters, or
combine `extract()` (urls, emails, mentions…) with `entities()` for a
wider net.

**What is the difference between `extract()` and `entities()`?**
`extract()` pulls *formal* patterns (urls, emails, html, mentions,
hashtags, emojis, arabizi, numbers); `entities()` pulls *semantic*
Arabic entities (persons, locations, organizations, money, dates,
phones). They compose: redact with `extract()` kinds, index with
`entities()` spans.

**Why is topic confidence 1.0 so often?** With a single matched lexicon
term the runner-up gap is the whole score, so confidence saturates. Read
`confidence` together with `primary_score` and `coverage` — a 1.0
confidence on a 1.35 score from one matched term is a *weak but
uncontested* verdict.

**Is `topics("")` an error?** No. Empty input is a valid `general`
verdict with confidence `0.0`.

**What changed in 1.36.0?** The top-level one-call surface
(`entities()`, `topics()`, plus the public constants `ENTITY_TYPES` /
`ALL_TOPICS` and the four result records) and the CLI handlers now route
through the same surface — the engines, the one-shots and the CLI JSON
keys are unchanged.
