# One-call corpus topic classification — `corpus_topics()`

*Since 1.52.0 — `aranorm.corpus_topics` re-exports `corpus_topics`, `TopicCorpusReport`, `TopicCorpusAnalyzer` and `TopicDoc` (285 public exports, 68 CLI commands).*

One call that answers the question every news feed, ticketing queue and
RAG-routing pipeline asks about an incoming collection: **what is each
document about, what does the corpus lean towards, and which documents
carry no topic evidence at all?**  The surface reuses the exact engine
the topic toolkit has always exposed — `TopicClassifier` with its
default lexicons and all 13 built-in topics — with zero drift, then
adds the corpus aggregates the toolkit never computed as one report:
the primary-topic distribution in first-occurrence order, the dominant
topic with its count and share, and the honest classified /
unclassified split.  No models, no network, no randomness — the same
corpus produces byte-identical JSON in every process.

## Contents

- [1. Why a corpus topic surface](#1-why-a-corpus-topic-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the topic toolkit](#4-zero-drift-with-the-topic-toolkit)
- [5. Dominant topic, ties and the unclassified honesty rule](#5-dominant-topic-ties-and-the-unclassified-honesty-rule)
- [6. corpus_topics() vs topics() vs cluster() vs batch()](#6-corpus_topics-vs-topics-vs-cluster-vs-batch)
- [7. Validation and empty input](#7-validation-and-empty-input)
- [8. JSON serialization](#8-json-serialization)
- [9. CLI session](#9-cli-session)
- [10. Recipes](#10-recipes)
- [11. Notes for AI agents](#11-notes-for-ai-agents)
- [12. FAQ](#12-faq)

## 1. Why a corpus topic surface

The toolkit has classified single texts by topic since 1.36.0
(`topics(text)` / `analyze_topics(text)`), but a collection always
needed a loop plus your own aggregation code: which document got which
label, how do the labels distribute, what is the corpus' leaning, and
— critically — which documents came back as the `general` fallback
with **zero** evidence, i.e. were never really classified at all.
`corpus_topics()` collapses that loop into one call that returns both
layers: the per-document verdicts **and** the corpus aggregates, in one
deterministic, serializable report.

The single-text surface keeps its name and meaning: `topics(text)`
classifies **one** text; `corpus_topics(texts)` classifies **every**
text in a collection and aggregates.

## 2. Quick start

```python
>>> from aranorm import corpus_topics
>>> texts = [
...     "سجل اللاعب الهدف الحاسم في مباراة الأمس وفاز الفريق",
...     "تأهل النادي إلى نهائي الدوري بعد فوز مهم أمام الجمهور",
...     "ارتفعت أسهم البورصة هذا الأسبوع وأعلنت الشركات أرباحاً قياسية",
...     "المحكمة أصدرت حكماً بالبراءة بعد الاستماع لشهادة الشاهد",
...     "شكراً لكم على المتابعة",
... ]
>>> report = corpus_topics(texts)
>>> report.texts_count
5
>>> report.dominant_topic
'sport'
>>> report.dominant_count
2
>>> report.distribution
{'sport': 2, 'economy': 1, 'legal': 1, 'general': 1}
>>> [(d.index, d.primary_topic) for d in report.documents]
[(0, 'sport'), (1, 'sport'), (2, 'economy'), (3, 'legal'), (4, 'general')]
>>> (report.classified, report.unclassified)
(4, 1)
>>> report.summary()
'Topics: 5 text(s) — dominant "sport" (2 doc(s), 40%), 4 classified + 1 without topic evidence.'
```

*(Every value above is captured from a real execution on 1.52.0.)*

## 3. Reading the report

`TopicCorpusReport` carries both layers:

- **`documents`** — one `TopicDoc` per input document, in input order.
  Each `TopicDoc` holds `index`, `primary_topic`, `primary_score`
  (raw lexicon evidence), `confidence` (normalised top-2 gap), the
  `top_topics` top-3 ranking and `topic_word_count` (distinct lexicon
  words that matched the document):

  ```python
  >>> report.documents[0].primary_topic
  'sport'
  >>> report.documents[0].primary_score
  2.55
  >>> report.documents[0].confidence
  1.0
  >>> report.documents[0].top_topics
  ['sport', 'community', 'culture']
  >>> report.documents[0].topic_word_count
  2
  ```

- **`distribution`** — `primary_topic -> count` over the documents.
  Keys follow **first-occurrence order** (the order the topics first
  appear in the input), so the report is deterministic:

  ```python
  >>> report.distribution
  {'sport': 2, 'economy': 1, 'legal': 1, 'general': 1}
  ```

- **`dominant_topic` / `dominant_count`** — the most frequent primary
  topic and how many documents carry it (`None` / `0` for an empty
  corpus).

- **`classified` / `unclassified`** — the honest split. A document
  whose primary topic is `general` with a **zero score** counts as
  *without topic evidence* (empty, punctuation-only or off-lexicon
  text), not as a confident "general" verdict.

- **`recommendations`** — deterministic, actionable next steps.

- **`to_dict()` / `to_json()` / `summary()`** — serialization and a
  one-line digest. `to_dict()` keys:
  `texts_count`, `documents`, `distribution`, `dominant_topic`,
  `dominant_count`, `classified`, `unclassified`, `recommendations`;
  `TopicDoc.to_dict()` keys: `index`, `primary_topic`,
  `primary_score`, `confidence`, `top_topics`, `topic_word_count`.

## 4. Zero drift with the topic toolkit

`corpus_topics()` runs the exact default `TopicClassifier` engine per
document — the per-document verdicts are identical to the single-text
surface, field for field:

```python
>>> from aranorm import analyze_topics
>>> doc = report.documents[0]
>>> single = analyze_topics(texts[doc.index])
>>> (doc.primary_topic == single.primary_topic,
...  doc.primary_score == single.primary_score,
...  doc.confidence == single.confidence,
...  doc.top_topics == single.top_topics,
...  doc.topic_word_count == single.topic_word_count)
(True, True, True, True, True)
```

The engine is also reachable directly — zero drift both ways:

```python
>>> from aranorm import TopicCorpusAnalyzer
>>> corpus_topics(texts).to_dict() == TopicCorpusAnalyzer().analyze(texts).to_dict()
True
```

## 5. Dominant topic, ties and the unclassified honesty rule

**Tie rule.** Several topics can share the top count. The dominant
topic resolves to the **earlier first occurrence** in the input —
deterministic, no hash-order luck:

```python
>>> tie = corpus_topics([
...     "سجل اللاعب الهدف الحاسم في مباراة الأمس وفاز الفريق",
...     "المحكمة أصدرت حكماً بالبراءة بعد الاستماع لشهادة الشاهد",
... ])
>>> tie.dominant_topic
'sport'
>>> tie.distribution
{'sport': 1, 'legal': 1}
```

**Homogeneous corpus.** When every classified document lands on one
topic, the recommendation says to route it as a single-topic
collection:

```python
>>> sport_only = corpus_topics(texts[:2])
>>> sport_only.dominant_topic
'sport'
>>> sport_only.dominant_count
2
>>> sport_only.recommendations
['The whole corpus maps to one topic ("sport") — route it as a single-topic collection or verify diversity with cluster().']
```

**No evidence at all.** Punctuation-only or off-lexicon documents are
`general` with a zero score — `classified == 0` and the
recommendation points at lexicon extension and spelling:

```python
>>> punct = corpus_topics(["...", "!!! ؟؟؟"])
>>> punct.summary()
'Topics: 2 text(s) — dominant "general" (2 doc(s), 100%), 0 classified + 2 without topic evidence.'
>>> (punct.classified, punct.unclassified)
(0, 2)
>>> punct.recommendations[0][:60]
'No topic evidence in any document — the texts may be too sho'
```

## 6. corpus_topics() vs topics() vs cluster() vs batch()

| Surface | Question | Input | Answer |
|---|---|---|---|
| `topics(text)` | What is **this one text** about? | one `str` | `TopicClassificationResult` with per-topic `TopicScore` evidence |
| `corpus_topics(texts)` | What is **every document** about, and what does the corpus lean towards? | iterable of `str` | `TopicCorpusReport` — verdicts + distribution + dominant + honest split |
| `cluster(texts)` | Which documents **share vocabulary** (regardless of topic labels)? | iterable of `str` | full partition with labels and links |
| `batch(texts)` | **How good** is each document (quality, language, spelling)? | iterable of `str` | corpus quality verdict |

`corpus_topics()` and `cluster()` are complementary: the topic surface
uses **curated lexicons** (a document is `sport` because it contains
sport vocabulary), the cluster surface uses **measured vocabulary
overlap** (documents group because they actually share content words).
A mixed-topic corpus recommendation chains both.

## 7. Validation and empty input

The contract matches the other one-call corpus surfaces (`batch`,
`dedupe`, `search`, `cluster`):

```python
>>> corpus_topics("نص واحد")
Traceback (most recent call last):
    ...
aranorm.exceptions.errors.InvalidTextError: corpus_topics() expects an iterable of str documents, got a single str
>>> corpus_topics(["نص", 123, "ثالث"])
Traceback (most recent call last):
    ...
aranorm.exceptions.errors.InvalidTextError: document at index 1 is int, expected str
>>> empty = corpus_topics([])
>>> (empty.texts_count, empty.dominant_topic, empty.summary())
(0, None, 'Empty corpus.')
```

An empty iterable is a valid zero report — `documents == []`,
`distribution == {}`, `dominant_topic is None`, no recommendations.

## 8. JSON serialization

```python
>>> import json
>>> json.loads(report.to_json()) == report.to_dict()
True
```

Deterministic: repeat calls are byte-identical, and the JSON of the
same corpus is byte-identical across processes (regression-locked
under three `PYTHONHASHSEED` values in the test suite).

## 9. CLI session

```console
$ cat feed.txt
سجل اللاعب الهدف الحاسم في مباراة الأمس وفاز الفريق
تأهل النادي إلى نهائي الدوري بعد فوز مهم أمام الجمهور
ارتفعت أسهم البورصة هذا الأسبوع وأعلنت الشركات أرباحاً قياسية
المحكمة أصدرت حكماً بالبراءة بعد الاستماع لشهادة الشاهد
شكراً لكم على المتابعة

$ aranorm topicsreport -f feed.txt
Documents        : 5
Dominant topic   : sport (2 doc(s))
Classified       : 4 + 1 without topic evidence
Distribution     :
  sport       : 2
  economy     : 1
  legal       : 1
  general     : 1
Documents        :
  #0 — sport        score 2.55 confidence 1.00 top: sport, community, culture
  #1 — sport        score 3.95 confidence 1.00 top: sport, community, culture
  #2 — economy      score 2.70 confidence 1.00 top: economy, community, culture
  #3 — legal        score 1.35 confidence 1.00 top: legal, community, culture
  #4 — general      score 0.00 confidence 0.00 top: community, culture, economy
Recommendations  :
  - 1 document(s) showed no topic evidence — review them individually with analyze_topics() or seed domain terms via TopicClassifier.add_terms().
  - Mixed-topic corpus — route documents by their primary_topic, or group same-subject documents with cluster() and rank matches with search().
Summary          : Topics: 5 text(s) — dominant "sport" (2 doc(s), 40%), 4 classified + 1 without topic evidence.
```

`--json` echoes the input texts alongside the full report payload —
zero drift with `corpus_topics()`. A missing file exits 1 with the
reason on stderr; blank lines are skipped.

## 10. Recipes

**RAG routing.** Classify the ingest, route by label, verify the
topic-pure groups with `cluster()`:

```python
>>> report = corpus_topics(texts)
>>> by_topic = {}
>>> for doc in report.documents:
...     by_topic.setdefault(doc.primary_topic, []).append(doc.index)
>>> by_topic['sport']
[0, 1]
```

**Quality gate before classification.** `batch(texts)` flags the
broken documents first; `corpus_topics(texts)` then routes the
survivors; `search(corpus, query)` retrieves within a topic.

**Lexicon extension.** Off-lexicon documents come back unclassified.
Seed domain terms and re-run: `TopicClassifier().add_terms("economy",
[...])` — the engine accepts custom terms at runtime (see
[understanding.md](understanding.md) for the single-text surface).

## 11. Notes for AI agents

- `corpus_topics(texts)` is the **only** call needed for "classify
  this collection of Arabic documents by topic and tell me the
  dominant theme".
- `distribution` keys are in first-occurrence order; `dominant_topic`
  resolves ties by first occurrence — both are deterministic and
  byte-identical across processes.
- A `general` primary with `primary_score == 0.0` means **no lexicon
  evidence** — treat it as "unknown", not as a negative verdict;
  `report.unclassified` counts them.
- The per-document verdicts are field-identical to
  `analyze_topics(text)` — you can mix both surfaces freely.
- JSON: `to_json()` / `to_dict()` match the CLI `--json` payload keys
  (plus the `"texts"` echo in CLI mode).
- Validation mirrors `batch()`/`dedupe()`/`search()`/`cluster()`:
  bare `str` and non-`str` members raise `InvalidTextError`; an empty
  iterable is a valid zero report.

## 12. FAQ

**Does it use a model or the network?** No — curated topic lexicons
over 13 built-in labels, fully rule-based and deterministic.

**What are the 13 topics?** `ALL_TOPICS` from
`aranorm.analysis.topic_classifier`: community, culture, economy,
education, environment, history, legal, medical, news, religious,
social, sport, technology — 13 scored lexicons; `general` is the
marker-free fallback verdict, not a scored lexicon.

**Why did my document come back `general`?** Either it is empty or
punctuation-only, or none of its words (min length 3) appear in any
topic lexicon — `topic_word_count == 0` and the report counts it as
unclassified.

**Does it fold hamza/diacritics like the other engines?** The topic
engine strips diacritics but matches lexicon spellings otherwise
exactly — write documents with the standard lexicon spellings
(`الأسهم`, not `الاسهم`) or seed `add_terms()` variants.

**Is it deterministic?** Yes — same corpus, byte-identical JSON in
every process, locked by tests under three `PYTHONHASHSEED` values.
