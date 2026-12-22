# One-call corpus sentiment — `corpus_sentiment()`

> **Since 1.54.0.** One call that answers the tone question every review inbox, feedback queue and RAG-triage pipeline asks about an incoming collection: **how does every document feel, what tone does the corpus lean towards, and which documents carry no tone evidence at all?**

The surface reuses the exact engine the insights toolkit has always exposed — `SentimentAnalyzer` with its built-in lexicons, intensifiers and negation window — with **zero drift**: the per-document verdicts inside the report are field-identical to `analyze_sentiment(text)` for every document. On top of that evidence it adds the corpus aggregates the toolkit never computed as one report: the label distribution, the dominant label, the mean score, the most positive / most negative triage entry points, and the honest toned / toneless split.

## Contents

- [1. Why a corpus sentiment surface](#1-why-a-corpus-sentiment-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the insights toolkit](#4-zero-drift-with-the-insights-toolkit)
- [5. Dominant label, ties and the toneless honesty rule](#5-dominant-label-ties-and-the-toneless-honesty-rule)
- [6. corpus_sentiment() vs sentiment() vs emotions() vs cluster()](#6-corpus_sentiment-vs-sentiment-vs-emotions-vs-cluster)
- [7. Validation and empty input](#7-validation-and-empty-input)
- [8. JSON serialization](#8-json-serialization)
- [9. CLI session](#9-cli-session)
- [10. Recipes](#10-recipes)
- [11. Notes for AI agents](#11-notes-for-ai-agents)
- [12. FAQ](#12-faq)

## 1. Why a corpus sentiment surface

The insights toolkit (`sentiment()`, `analyze_sentiment()`, `SentimentAnalyzer.analyze_batch()`) answers one question per **single text**: *how does this text feel?* It never computed anything about the **collection**. Yet every review-triage pipeline needs the corpus-level answer in one deterministic report:

- What tone does this collection lean towards (dominant label + mean score)?
- Which documents are the most positive / most negative (where should triage start)?
- Which documents carry **no tone evidence at all** (the honest split)?

`corpus_sentiment(texts)` computes all three layers in one call — per-document verdicts, corpus aggregates and a deterministic routing recommendation list — with no models, no network and no randomness.

## 2. Quick start

```python
from aranorm import corpus_sentiment

corpus = [
    "المنتج ممتاز جداً وخدمة العملاء رائعة",
    "وصل الطلب متأخراً والتغليف كان سيئاً",
    "أنا سعيد بالتجربة والفريق متعاون",
    "الجهاز فشل بعد يومين من الاستخدام",
    "الشحنة وصلت يوم الثلاثاء",
    "شكراً لكم على المتابعة",
]

report = corpus_sentiment(corpus)
report.texts_count            # 6
report.label_counts           # {'positive': 3, 'negative': 2, 'neutral': 1}
report.dominant_label         # 'positive'
report.dominant_count         # 3
report.mean_score             # 0.175
report.most_positive          # 0
report.most_negative          # 3
report.toned, report.toneless # (5, 1)
report.summary()
# 'Sentiment: 6 text(s) — dominant "positive" (3 doc(s)), mean score +0.17; 5 toned + 1 without tone evidence.'
```

Every value above is captured from a real execution on 1.54.0.

## 3. Reading the report

| Attribute | Meaning |
| --- | --- |
| `texts_count` | Number of documents in the input |
| `documents` | One `SentimentDoc` per document, in input order |
| `label_counts` | `label -> count` over the documents, keys in **first-occurrence order** |
| `dominant_label` | The most frequent label (`None` for an empty corpus); ties resolve to the **earlier first occurrence** |
| `dominant_count` | How many documents carry the dominant label |
| `mean_score` | Average sentiment score over all documents, rounded to 4 decimals |
| `most_positive` | Index of the highest-scoring toned document (`None` when no document carries tone evidence); ties → earlier index |
| `most_negative` | Index of the lowest-scoring toned document (`None` when no document carries tone evidence); ties → earlier index |
| `toned` / `toneless` | Documents with ≥1 polarity word vs documents with zero polarity words (honest split) |
| `recommendations` | Deterministic, actionable next steps |

Each `SentimentDoc` carries: `index`, `score`, `label`, `confidence`, `positive_words`, `negative_words`, `intensifiers_found` and `negated_words` — field-identical to `SentimentResult.to_dict()` plus the position.

**Tone evidence vs label.** A document is *toned* when at least one polarity word was found (positive **or** negative — including negation-flipped words). A neutral document can still be toned (balanced evidence):

```python
bal = corpus_sentiment(["المطعم ممتاز والطعام فظيع"])
bal.documents[0].label        # 'neutral' — score 0.0
bal.documents[0].positive_words  # ['ممتاز']
bal.documents[0].negative_words  # ['فظيع']
bal.toned, bal.toneless       # (1, 0) — evidence exists, it just cancels out
```

## 4. Zero drift with the insights toolkit

The surface routes every document through the exact default `SentimentAnalyzer` engine — the same engine behind `sentiment()`, `analyze_sentiment()` and the `sentiment` CLI command. The per-document fields are **field-identical** to the toolkit's output:

```python
from aranorm import corpus_sentiment, analyze_sentiment

doc = corpus_sentiment(corpus).documents[0]
engine = analyze_sentiment(corpus[0])
{k: v for k, v in doc.to_dict().items() if k != "index"} == engine.to_dict()
# True — score, label, confidence and the full evidence chain agree field-for-field
```

Zero drift is regression-locked in the test suite (`tests/test_corpus_sentiment.py::TestCorpusSentimentZeroDrift`).

## 5. Dominant label, ties and the toneless honesty rule

**Tie rule.** When two labels carry the same document count, `dominant_label` resolves to the **earlier first occurrence** — the distribution is built in input order and the scan keeps the first maximum:

```python
tie = corpus_sentiment([
    "المنتج ممتاز والطعام رائع",          # positive first
    "الخدمة سيئة والتأخير مزعج",
    "التجربة فظيعة والتعامل مخيب للأسف",
    "التصميم جميل والاستخدام سهل ومريح",
])
tie.label_counts       # {'positive': 2, 'negative': 2}
tie.dominant_label     # 'positive' — first occurrence wins the 2-2 tie
tie.dominant_count     # 2
```

**Honest toneless split.** A document with zero polarity words is reported as *without tone evidence* — its `neutral` label is the honest absence of evidence, never a confident verdict, and it is never defaulted to the corpus mean:

```python
report.toneless  # 1 — document #4 ("الشحنة وصلت يوم الثلاثاء") carries no tone evidence
```

The recommendations route the next step deterministically:

```python
corpus_sentiment(corpus).recommendations
# ['1 document(s) carry no tone evidence — review them individually with analyze_sentiment().',
#  'Mixed-tone corpus — route documents by their label from label_counts, group same-tone documents with cluster(), or rank matches with search().']
```

A uniform-tone corpus gets the opposite routing:

```python
uni = corpus_sentiment([
    "المنتج ممتاز جداً",
    "الخدمة رائعة جداً والفريق متعاون",
    "تجربة ممتازة للغاية",
])
uni.label_counts   # {'positive': 3}
uni.mean_score     # 1.0
uni.recommendations
# ['The whole corpus leans "positive" — route it as a uniform-tone collection or drill into the emotion mix with analyze_emotions().']
```

And a negative-leaning corpus gets a concrete triage entry point:

```python
neg = corpus_sentiment([
    "الخدمة سيئة جداً",
    "الجهاز فشل والتجربة كارثة",
    "التوصيل متأخر والتعامل مزعج",
    "المنتج ممتاز",
])
neg.label_counts     # {'negative': 3, 'positive': 1}
neg.mean_score       # -0.375
neg.most_negative    # 1  ("الجهاز فشل والتجربة كارثة", score -0.95)
neg.recommendations[-1]
# 'The corpus leans negative on average (mean score -0.375) — start triage at the most negative document (index 1).'
```

**Negation is part of the evidence.** A negation-flipped word counts as tone evidence and flips the verdict transparently:

```python
nf = corpus_sentiment(["المنتج ليس سيئاً على الإطلاق", "الجهاز فشل والتجربة مخيبة"])
nf.documents[0].label       # 'positive' (score 0.72)
nf.documents[0].negated_words  # ['سيئا'] — the flipped word is on the record
nf.mean_score               # -0.09
```

## 6. corpus_sentiment() vs sentiment() vs emotions() vs cluster()

| Surface | Question | Scope |
| --- | --- | --- |
| `sentiment()` / `analyze_sentiment()` | How does this one text feel? | one text |
| **`corpus_sentiment()`** | How does every document feel, what does the corpus lean towards, who is toneless? | whole collection |
| `emotions()` / `analyze_emotions()` | Which of the eight Plutchik buckets does this text express? | one text |
| `cluster()` | Which distinct groups does this collection fall into? | whole collection |
| `search()` | Which documents match this query, best first? | collection + query |

The surfaces compose: `corpus_sentiment()` routes by **tone**, `emotions()` explains **which feelings** drive the tone, `cluster()` groups same-tone documents, `search()` ranks inside the route.

## 7. Validation and empty input

The validation contract is identical to `batch()`, `dedupe()`, `search()`, `cluster()`, `corpus_topics()` and `timeline()`:

```python
corpus_sentiment([])            # valid — empty report, summary() == 'Empty corpus.'
corpus_sentiment(iter([]))      # generators accepted
corpus_sentiment("نص واحد")     # InvalidTextError: corpus_sentiment() expects an iterable of str documents, got a single str
corpus_sentiment(["نص", 5])     # InvalidTextError: document at index 1 is int, expected str
```

```python
empty = corpus_sentiment([])
empty.texts_count       # 0
empty.label_counts      # {}
empty.dominant_label    # None
empty.mean_score        # 0.0
empty.most_positive     # None
empty.most_negative     # None
empty.recommendations   # []
empty.summary()         # 'Empty corpus.'
```

## 8. JSON serialization

`to_dict()` returns a plain JSON-serializable mapping; `to_json()` is byte-identical per corpus across processes (regression-locked under three `PYTHONHASHSEED` values):

```python
import json
payload = json.loads(corpus_sentiment(corpus).to_json())
sorted(payload)
# ['documents', 'dominant_count', 'dominant_label', 'label_counts', 'mean_score',
#  'most_negative', 'most_positive', 'recommendations', 'texts_count', 'toned', 'toneless']
payload["dominant_label"] == corpus_sentiment(corpus).dominant_label   # True
```

## 9. CLI session

```console
$ cat reviews.txt
المنتج ممتاز جداً وخدمة العملاء رائعة
وصل الطلب متأخراً والتغليف كان سيئاً
أنا سعيد بالتجربة والفريق متعاون
الجهاز فشل بعد يومين من الاستخدام
الشحنة وصلت يوم الثلاثاء
شكراً لكم على المتابعة

$ aranorm sentimentreport -f reviews.txt
Documents        : 6
Dominant label   : positive (3 doc(s))
Mean score       : +0.1750
Triage entry     : most positive #0, most negative #3
Toned            : 5 + 1 without tone evidence
Label counts     :
  positive    : 3
  negative    : 2
  neutral     : 1
Documents        :
  #0 — positive   score +1.00 confidence 0.64 evidence: رائعة, ممتاز
  #1 — negative   score -0.75 confidence 0.64 evidence: سيئا, متأخرا
  #2 — positive   score +0.80 confidence 0.64 evidence: سعيد, متعاون
  #3 — negative   score -0.90 confidence 0.52 evidence: فشل
  #4 — neutral    score +0.00 confidence 0.00
  #5 — positive   score +0.90 confidence 0.52 evidence: شكرا
Recommendations  :
  - 1 document(s) carry no tone evidence — review them individually with analyze_sentiment().
  - Mixed-tone corpus — route documents by their label from label_counts, group same-tone documents with cluster(), or rank matches with search().
Summary          : Sentiment: 6 text(s) — dominant "positive" (3 doc(s)), mean score +0.17; 5 toned + 1 without tone evidence.
```

`--json` prints the full payload plus a `"texts"` echo of the input documents (zero drift with the API). A missing file exits 1 with the reason on stderr; blank lines are skipped.

## 10. Recipes

**Tone-routed RAG.** Bucket the corpus by dominant label, then rank inside each bucket with `search()`:

```python
from aranorm import corpus_sentiment, search

report = corpus_sentiment(corpus)
by_label = {}
for doc, text in zip(report.documents, corpus):
    by_label.setdefault(doc.label, []).append(text)
sorted(by_label)                       # ['negative', 'neutral', 'positive']

hits = search(by_label["negative"], "الجهاز")
[(h.index, round(h.score, 4)) for h in hits.hits]   # [(1, 0.6931)]
hits.matched_docs                      # 1
hits.hits[0].snippet                   # 'الجهاز فشل بعد يومين من الاستخدام'
```

**Triage queue before support routing.** A negative `mean_score` plus `most_negative` gives the support queue a deterministic starting point — read the evidence words of that document first.

**Quality gate before ingestion.** A high `toneless` share signals factual or off-lexicon documents — review them with `analyze_sentiment()` or extend the evidence before acting on the distribution.

**Tone × emotion drill-down.** `corpus_sentiment()` finds the angry documents; `emotions()` on each of them tells you *which* feeling (anger, fear, sadness…) drives it.

## 11. Notes for AI agents

- Import once: `from aranorm import corpus_sentiment` — one call over any iterable of `str` documents (list, generator, file lines).
- Zero drift: the per-document fields equal `analyze_sentiment(doc).to_dict()` field-for-field; do not re-implement aggregation on top of `analyze_sentiment` loops — the corpus aggregates (`label_counts`, `dominant_label`, `mean_score`, `most_positive`/`most_negative`, `toned`/`toneless`) are already computed deterministically.
- `label_counts` is a dictionary in first-occurrence order; treat `dominant_label` as a leaning, not a truth — check `dominant_count` and `mean_score` before acting.
- `most_positive` / `most_negative` are **indices into the input list** (or `None` when no document carries tone evidence) — resolve them against `report.documents[idx]`.
- `toned` / `toneless` split on polarity-word evidence, not on the label: a `neutral` document may still be toned (balanced evidence) and a `positive` document with zero polarity words cannot exist.
- `InvalidTextError` for a bare `str` (pass a one-element list) or non-`str` members (the error names the index).
- Empty iterables are valid and produce the honest zero report; there is no exception to catch around empty input.
- `report.summary()` is a one-line deterministic description safe for logs and agent traces.
- The CLI command `aranorm sentimentreport -f FILE [--json]` routes through the same surface — JSON output equals `to_dict()` plus the `"texts"` echo.

## 12. FAQ

**Does corpus_sentiment() use a model?**
No. It runs the built-in lexicon engine (`SentimentAnalyzer`, 205 positive / 191 negative words after the 1.54.0 recall fix, 28 intensifiers, a 3-token negation window) over every document — no models, no network, fully deterministic.

**Why did my neutral document show up with evidence words?**
`neutral` is the *label* (score between -0.05 and 0.05); `toned` is about *evidence*. A balanced text that contains both a positive and a negative word is neutral **and** toned — the evidence cancelled out, which is exactly what you want to know before acting.

**What counts toward dominant_label — evidence or labels?**
Labels. Every document gets exactly one label from its score; `label_counts` counts labels, and the tie goes to the earlier first occurrence.

**Why is mean_score not the mean of the per-document scores I compute myself?**
It is — over **all** documents (toneless ones contribute 0.0), rounded to 4 decimals. If you computed a different mean you likely skipped toneless documents or un-rounded intermediate scores.

**Is the report deterministic?**
Yes — no models, no randomness; the same corpus yields byte-identical `to_json()` in every process (regression-locked under three `PYTHONHASHSEED` values).

**How does it differ from batch()?**
`batch()` normalizes and profiles each document (quality, readability, language mix) with no tone layer; `corpus_sentiment()` is the corpus-wide tone view over the exact sentiment engine.
