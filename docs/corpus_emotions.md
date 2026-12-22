# One-call corpus emotions — `corpus_emotions()`

> **Since 1.55.0.** One call that answers the emotion question every review-inbox triage, support-queue router and RAG recipe asks about an incoming collection: **which emotion does every document carry, what emotion does the corpus lean towards, and which documents carry no emotion evidence at all?**

The surface reuses the exact engine the assessment toolkit has always exposed — `EmotionAnalyzer` with its eight Plutchik buckets (`joy`, `sadness`, `anger`, `fear`, `surprise`, `disgust`, `trust`, `hope`) and prefix-aware lexicon matching — with **zero drift**: the per-document verdicts inside the report are field-identical to `analyze_emotions(text)` for every document (minus the echoed `text`, plus the derived `total_matches`). On top of that evidence it adds the corpus aggregates the toolkit never computed as one report: the corpus-wide per-bucket totals, the verdict distribution, the dominant emotion, the most emotional triage entry point, and the honest emotional / unevidenced split.

## Contents

- [1. Why a corpus emotions surface](#1-why-a-corpus-emotions-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the assessment toolkit](#4-zero-drift-with-the-assessment-toolkit)
- [5. Dominant emotion, ties and the unevidenced honesty rule](#5-dominant-emotion-ties-and-the-unevidenced-honesty-rule)
- [6. corpus_emotions() vs emotions() vs corpus_sentiment() vs cluster()](#6-corpus_emotions-vs-emotions-vs-corpus_sentiment-vs-cluster)
- [7. Validation and empty input](#7-validation-and-empty-input)
- [8. JSON serialization](#8-json-serialization)
- [9. CLI session](#9-cli-session)
- [10. Recipes](#10-recipes)
- [11. Notes for AI agents](#11-notes-for-ai-agents)
- [12. FAQ](#12-faq)

## 1. Why a corpus emotions surface

The assessment toolkit (`emotions()`, `analyze_emotions()`, `EmotionAnalyzer.analyze_batch()`) answers one question per **single text**: *which of the eight buckets does this text express?* It never computed anything about the **collection**. Yet every support-triage and RAG-routing pipeline needs the corpus-level answer in one deterministic report:

- What emotion does this collection lean towards (dominant verdict + per-bucket totals)?
- Which document is the most emotional (where should triage start)?
- Which documents carry **no emotion evidence at all** (the honest split)?

`corpus_emotions(texts)` computes all three layers in one call — per-document verdicts, corpus aggregates and a deterministic routing recommendation list — with no models, no network and no randomness.

## 2. Quick start

```python
from aranorm import corpus_emotions

corpus = [
    "نجاح رائع وممتاز وفرحة كبيرة بالفوز",
    "تجربة جميلة وسعادة كبيرة بالمكان",
    "مبروك على النجاح والحب يزدهر",
    "حزن ودموع على الخسارة الكبيرة",
    "ألم ووفاة في العائلة",
    "الاجتماع يوم الاثنين في المكتب",
]

report = corpus_emotions(corpus)
report.texts_count              # 6
report.verdict_counts           # {'joy': 3, 'sadness': 2, 'neutral': 1}
report.dominant_emotion         # 'joy'
report.dominant_count           # 3
report.most_emotional           # 0
report.emotional, report.unevidenced  # (5, 1)
report.summary()
# 'Emotions: 6 text(s) — dominant "joy" (3 doc(s)); 5 emotional + 1 without emotion evidence.'
```

Every value above is captured from a real execution on 1.55.0.

## 3. Reading the report

| Attribute | Meaning |
| --- | --- |
| `texts_count` | Number of documents in the input |
| `documents` | One `EmotionDoc` per document, in input order |
| `emotion_counts` | Corpus-wide per-bucket totals — the sum of every document's bucket counts, in the **canonical bucket order** (`joy`, `sadness`, `anger`, `fear`, `surprise`, `disgust`, `trust`, `hope`) |
| `verdict_counts` | `dominant emotion -> document count` over the documents, keys in **first-occurrence order** |
| `dominant_emotion` | The most frequent verdict (`None` for an empty corpus); ties resolve to the **earlier first occurrence** |
| `dominant_count` | How many documents carry the dominant verdict |
| `most_emotional` | Index of the document with the highest `total_matches` among documents with evidence (`None` when no document carries evidence); ties → earlier index |
| `emotional` / `unevidenced` | Documents with ≥1 emotion match vs documents with zero emotion matches (honest split) |
| `recommendations` | Deterministic, actionable next steps |

Each `EmotionDoc` carries: `index`, `dominant_emotion`, `confidence`, `counts` (per-bucket, canonical order), `matched_words` (the evidence chain) and `total_matches` — field-identical to `EmotionAnalysisResult.to_dict()` minus the echoed `text`, plus the position.

The canonical `emotion_counts` for the quick-start corpus:

```python
report.emotion_counts
# {'joy': 7, 'sadness': 5, 'anger': 0, 'fear': 0, 'surprise': 0, 'disgust': 0, 'trust': 0, 'hope': 0}
```

**Several buckets in one document.** A document can carry several emotions; the dominant one wins by count, and the full distribution stays on the record:

```python
mixed = corpus_emotions(["خوف وقلق من التأخير المتوقع"])
mixed.documents[0].dominant_emotion   # 'fear' — 2 fear matches beat 1 surprise
mixed.documents[0].counts["fear"]     # 2
mixed.documents[0].counts["surprise"] # 1  ("المتوقع")
mixed.documents[0].total_matches      # 3
mixed.documents[0].matched_words["fear"]  # ['خوف', 'وقلق']
```

## 4. Zero drift with the assessment toolkit

The surface routes every document through the exact default `EmotionAnalyzer` engine — the same engine behind `emotions()`, `analyze_emotions()` and the `emotions` CLI command. The per-document fields are **field-identical** to the toolkit's output (the engine echoes `text`; the report replaces it with `index` and adds the derived `total_matches`):

```python
from aranorm import corpus_emotions, analyze_emotions

doc = corpus_emotions(corpus).documents[0]
engine = analyze_emotions(corpus[0])
{k: v for k, v in doc.to_dict().items() if k not in ("index", "total_matches")} == {k: v for k, v in engine.to_dict().items() if k != "text"}
# True — dominant emotion, confidence, counts and the full evidence chain agree field-for-field
```

Zero drift is regression-locked in the test suite (`tests/test_corpus_emotions.py::TestCorpusEmotionsZeroDrift`).

## 5. Dominant emotion, ties and the unevidenced honesty rule

**Tie rule.** When two verdicts carry the same document count, `dominant_emotion` resolves to the **earlier first occurrence** — the distribution is built in input order and the scan keeps the first maximum:

```python
tie = corpus_emotions([
    "نجاح رائع",       # joy first
    "حزن ودموع",
    "فرح وبهجة",
    "ألم وكسر قلب",
])
tie.verdict_counts     # {'joy': 2, 'sadness': 2}
tie.dominant_emotion   # 'joy' — first occurrence wins the 2-2 tie
tie.dominant_count     # 2
```

**Most-emotional tie.** The triage entry point has the same earlier-index rule — documents with equal `total_matches` resolve to the earlier position:

```python
me = corpus_emotions(["نجاح رائع", "فرح وبهجة"])
[(d.index, d.total_matches) for d in me.documents]  # [(0, 2), (1, 2)]
me.most_emotional      # 0 — both carry 2 matches, the earlier index wins
```

**Honest unevidenced split.** A document with zero emotion matches is reported as *without emotion evidence* — its `neutral` verdict is the honest absence of evidence, never a confident one, and it is never defaulted to the corpus dominant:

```python
report.unevidenced  # 1 — document #5 ("الاجتماع يوم الاثنين في المكتب") carries no emotion evidence
```

The recommendations route the next step deterministically:

```python
corpus_emotions(corpus).recommendations
# ['1 document(s) carry no emotion evidence — review them individually with analyze_emotions().',
#  'Mixed-emotion corpus — route documents by their verdict from verdict_counts, group same-emotion documents with cluster(), or rank matches with search().']
```

A uniform-emotion corpus gets the opposite routing:

```python
uni = corpus_emotions([
    "نجاح رائع وممتاز",
    "فرحة كبيرة ونجاح آخر",
    "نجاح وبهجة عظيمة",
])
uni.verdict_counts  # {'joy': 3}
uni.recommendations
# ['The whole corpus leans "joy" — route it as a uniform-emotion collection or check the tone with analyze_sentiment().']
```

A corpus with zero evidence anywhere gets the no-evidence routing:

```python
punct = corpus_emotions(["...", "!!! ؟؟؟"])
punct.emotional, punct.unevidenced  # (0, 2)
punct.verdict_counts  # {'neutral': 2}
punct.recommendations
# ['No emotion-bearing words found in any document — the texts may be factual content or use vocabulary outside the built-in emotion lexicon; verify with analyze_emotions() on individual documents.']
```

And a corpus leaning toward a negative-valence emotion gets a polarity cross-check before triage:

```python
neg = corpus_emotions(["حزن ودموع", "ألم وخسارة كبيرة", "كآبة وحزن عميق"])
neg.dominant_emotion   # 'sadness'
neg.dominant_count     # 3
neg.recommendations
# ['The whole corpus leans "sadness" — route it as a uniform-emotion collection or check the tone with analyze_sentiment().',
#  'The corpus leans toward a negative-valence emotion ("sadness") — check the polarity with corpus_sentiment() before triage.']
```

## 6. corpus_emotions() vs emotions() vs corpus_sentiment() vs cluster()

| Surface | Question | Scope |
| --- | --- | --- |
| `emotions()` / `analyze_emotions()` | Which of the eight Plutchik buckets does this one text express? | one text |
| **`corpus_emotions()`** | Which emotion does every document carry, what does the corpus lean towards, who is unevidenced? | whole collection |
| `corpus_sentiment()` | How does every document feel (polarity), what tone does the corpus lean towards? | whole collection |
| `cluster()` | Which distinct groups does this collection fall into? | whole collection |
| `search()` | Which documents match this query, best first? | collection + query |

The surfaces compose: `corpus_emotions()` routes by **feeling**, `corpus_sentiment()` checks the **polarity** behind negative-valence verdicts, `cluster()` groups same-emotion documents, `search()` ranks inside the route.

## 7. Validation and empty input

The validation contract is identical to `batch()`, `dedupe()`, `search()`, `cluster()`, `corpus_topics()`, `timeline()` and `corpus_sentiment()`:

```python
corpus_emotions([])            # valid — empty report, summary() == 'Empty corpus.'
corpus_emotions(iter([]))      # generators accepted
corpus_emotions("نص واحد")     # InvalidTextError: corpus_emotions() expects an iterable of str documents, got a single str
corpus_emotions(["نص", 5])     # InvalidTextError: document at index 1 is int, expected str
```

```python
empty = corpus_emotions([])
empty.texts_count       # 0
empty.verdict_counts    # {}
empty.dominant_emotion  # None
empty.most_emotional    # None
empty.emotion_counts    # {'joy': 0, 'sadness': 0, 'anger': 0, 'fear': 0, 'surprise': 0, 'disgust': 0, 'trust': 0, 'hope': 0}
empty.recommendations   # []
empty.summary()         # 'Empty corpus.'
```

The empty corpus still reports the canonical per-bucket skeleton with zeros — the shape of `emotion_counts` never depends on the input.

## 8. JSON serialization

`to_dict()` returns a plain JSON-serializable mapping; `to_json()` is byte-identical per corpus across processes (regression-locked under three `PYTHONHASHSEED` values):

```python
import json
payload = json.loads(corpus_emotions(corpus).to_json())
sorted(payload)
# ['documents', 'dominant_count', 'dominant_emotion', 'emotion_counts',
#  'emotional', 'most_emotional', 'recommendations', 'texts_count', 'unevidenced', 'verdict_counts']
payload["dominant_emotion"] == corpus_emotions(corpus).dominant_emotion   # True
```

The first document serializes as:

```python
corpus_emotions(corpus).documents[0].to_dict()
# {'index': 0, 'dominant_emotion': 'joy', 'confidence': 1.0,
#  'counts': {'joy': 4, 'sadness': 0, 'anger': 0, 'fear': 0, 'surprise': 0, 'disgust': 0, 'trust': 0, 'hope': 0},
#  'matched_words': {'joy': ['نجاح', 'رائع', 'وممتاز', 'وفرحة'], 'sadness': [], 'anger': [], 'fear': [], 'surprise': [], 'disgust': [], 'trust': [], 'hope': []},
#  'total_matches': 4}
```

## 9. CLI session

```console
$ cat feedback.txt
نجاح رائع وممتاز وفرحة كبيرة بالفوز
تجربة جميلة وسعادة كبيرة بالمكان
مبروك على النجاح والحب يزدهر
حزن ودموع على الخسارة الكبيرة
ألم ووفاة في العائلة
الاجتماع يوم الاثنين في المكتب

$ aranorm emotionsreport -f feedback.txt
Documents        : 6
Dominant emotion : joy (3 doc(s))
Triage entry     : most emotional #0
Emotional        : 5 + 1 without emotion evidence
Emotion totals   :
  joy       : 7
  sadness   : 5
  anger     : 0
  fear      : 0
  surprise  : 0
  disgust   : 0
  trust     : 0
  hope      : 0
Documents        :
  #0 — joy        matches 4 confidence 1.00 evidence: نجاح, رائع, وممتاز, وفرحة
  #1 — joy        matches 2 confidence 1.00 evidence: جميلة, وسعادة
  #2 — joy        matches 1 confidence 1.00 evidence: النجاح
  #3 — sadness    matches 3 confidence 1.00 evidence: حزن, ودموع, الخسارة
  #4 — sadness    matches 2 confidence 1.00 evidence: ألم, ووفاة
  #5 — neutral    matches 0 confidence 0.00
Recommendations  :
  - 1 document(s) carry no emotion evidence — review them individually with analyze_emotions().
  - Mixed-emotion corpus — route documents by their verdict from verdict_counts, group same-emotion documents with cluster(), or rank matches with search().
Summary          : Emotions: 6 text(s) — dominant "joy" (3 doc(s)); 5 emotional + 1 without emotion evidence.
```

`--json` prints the full payload plus a `"texts"` echo of the input documents (zero drift with the API). A missing file exits 1 with the reason on stderr; blank lines are skipped.

## 10. Recipes

**Emotion-routed RAG.** Bucket the corpus by dominant verdict, then rank inside each bucket with `search()`:

```python
from aranorm import corpus_emotions, search

report = corpus_emotions(corpus)
by_verdict = {}
for doc, text in zip(report.documents, corpus):
    by_verdict.setdefault(doc.dominant_emotion, []).append(text)
sorted(by_verdict)                    # ['joy', 'neutral', 'sadness']
len(by_verdict["joy"])                # 3

hits = search(by_verdict["joy"], "النجاح")
[(h.index, round(h.score, 4)) for h in hits.hits]   # [(2, 1.0092)]
hits.matched_docs                     # 1
hits.hits[0].snippet                  # 'مبروك على النجاح والحب يزدهر'
```

**Emotion × polarity cross-check.** A dominant negative-valence emotion does not always mean negative polarity — check the tone of the routed bucket with `corpus_sentiment()` before escalating:

```python
from aranorm import corpus_sentiment

tone = corpus_sentiment(by_verdict["sadness"])
[(d.index, d.label) for d in tone.documents]   # [(0, 'negative'), (1, 'negative')]
tone.mean_score                                # -0.8
```

**Triage queue before support routing.** `most_emotional` gives the support queue a deterministic starting point — read the `matched_words` evidence chain of that document first.

**Quality gate before ingestion.** A high `unevidenced` share signals factual or off-lexicon documents — review them with `analyze_emotions()` or extend the evidence before acting on the distribution.

## 11. Notes for AI agents

- Import once: `from aranorm import corpus_emotions` — one call over any iterable of `str` documents (list, generator, file lines).
- Zero drift: the per-document fields equal `analyze_emotions(doc).to_dict()` field-for-field (minus the echoed `text`, plus `index` and the derived `total_matches`); do not re-implement aggregation on top of `analyze_emotions` loops — the corpus aggregates (`emotion_counts`, `verdict_counts`, `dominant_emotion`, `most_emotional`, `emotional`/`unevidenced`) are already computed deterministically.
- `emotion_counts` is in the fixed canonical bucket order regardless of input; `verdict_counts` is a dictionary in first-occurrence order. Treat `dominant_emotion` as a leaning, not a truth — check `dominant_count` and the per-bucket totals before acting.
- `most_emotional` is an **index into the input list** (or `None` when no document carries evidence) — resolve it against `report.documents[idx]`.
- `emotional` / `unevidenced` split on lexicon-match evidence, not on the verdict: a `neutral` document may carry no evidence at all, and that absence is reported honestly (`unevidenced`), never smoothed over.
- A dominant verdict in (`sadness`, `anger`, `fear`, `disgust`) adds the negative-valence recommendation routing to `corpus_sentiment()` — emotions and polarity are different questions; verify both before escalation.
- `InvalidTextError` for a bare `str` (pass a one-element list) or non-`str` members (the error names the index).
- Empty iterables are valid and produce the honest zero report (with the canonical all-zero `emotion_counts` skeleton); there is no exception to catch around empty input.
- `report.summary()` is a one-line deterministic description safe for logs and agent traces.
- The CLI command `aranorm emotionsreport -f FILE [--json]` routes through the same surface — JSON output equals `to_dict()` plus the `"texts"` echo.

## 12. FAQ

**Does corpus_emotions() use a model?**
No. It runs the built-in Plutchik lexicon engine (`EmotionAnalyzer`, eight buckets, prefix-aware matching so clitic-glued forms like `النجاح`/`وفرحان`/`بالخوف` match their bare stems) over every document — no models, no network, fully deterministic.

**Why did my neutral document show up as a verdict at all?**
`neutral` means zero emotion-lexicon matches; it is reported honestly as *without emotion evidence* (`unevidenced`), never as a confident emotional verdict. A document with matches can never be `neutral`.

**What counts toward dominant_emotion — matches or verdicts?**
Verdicts. Every document gets exactly one dominant verdict (its highest bucket, first in lexical order on ties); `verdict_counts` counts verdicts, and the tie goes to the earlier first occurrence. The raw per-bucket totals live in `emotion_counts`.

**Why is my document's dominant emotion not the corpus dominant?**
They are different layers: `dominant_emotion` on the report is the most frequent *per-document verdict*; `emotion_counts` aggregates raw match counts, where a few high-intensity documents can dominate the totals without winning the verdict distribution. Read both.

**Is the report deterministic?**
Yes — no models, no randomness; the same corpus yields byte-identical `to_json()` in every process (regression-locked under three `PYTHONHASHSEED` values).

**How does it differ from batch()?**
`batch()` normalizes and profiles each document (quality, readability, language mix) with no emotion layer; `corpus_emotions()` is the corpus-wide emotion view over the exact emotion engine.
