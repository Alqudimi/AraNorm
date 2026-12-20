# One-call BM25 corpus search — `search()`

*Since 1.50.0 — `aranorm.search` re-exports `search`, `SearchResult`, `SearchAnalyzer` and `SearchHit` (276 public exports, 66 CLI commands).*

One call that answers the question every RAG pipeline, documentation bot
and "find me the document that ..." workflow asks right after dedupe:
**which documents in this collection are relevant to a query — best
first — and what do they actually say there?**  The engine reduces the
query and every document to the same canonical tokens the rest of the
library shares, scores every document with classic Okapi BM25, and
returns ranked hits with scores, matched terms, real-text snippets, the
full match count and actionable recommendations.  No models, no network,
no randomness — the same corpus and query produce byte-identical JSON in
every process.

## Contents

- [1. Why a search surface](#1-why-a-search-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the result](#3-reading-the-result)
- [4. The canonical key and transparent matching](#4-the-canonical-key-and-transparent-matching)
- [5. The BM25 math, k1 and b](#5-the-bm25-math-k1-and-b)
- [6. Stop words, top_n and recommendations](#6-stop-words-top_n-and-recommendations)
- [7. search() vs corpus / matrix / dedupe](#7-search-vs-corpus--matrix--dedupe)
- [8. Validation and empty input](#8-validation-and-empty-input)
- [9. JSON serialization](#9-json-serialization)
- [10. CLI session](#10-cli-session)
- [11. Recipes](#11-recipes)
- [12. Notes for AI agents](#12-notes-for-ai-agents)
- [13. FAQ](#13-faq)

## 1. Why a search surface

Retrieval is the half of RAG the library never exposed: it had
document-vs-document comparison (`compare_texts`, `matrix`,
`corpus_compare`), duplicate detection (`dedupe`) and corpus profiling
(`corpus`, `batch`) — but nothing that took a **query** and ranked a
collection against it.  Before 1.50.0 an agent had to hand-roll token
matching and scoring on top of `analyze_word_frequency` outputs.
`search()` is that missing one-call: BM25 relevance over the canonical
keys, best-first hits with snippets, and an honest `matched_docs` count
that never lies about what `top_n` hid.

The ranking is **exact and transparent**: the classic Okapi BM25 formula
(the always-positive Lucene idf variant), the same canonical token key
the word-frequency profiler, the n-gram engine and the duplicate
detector use, and a deterministic best-first order with ascending-index
tie breaks.  You can recompute every score by hand — and the test suite
does exactly that.

## 2. Quick start

```python
from aranorm import search

texts = [
    "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة",
    "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته",
    "احتفلت المدينة بعيدها الوطني بحضور آلاف الزوار وفعاليات ثقافية متنوعة",
    "يتعلم الطلاب في المدرسة كل يوم دروسا جديدة مفيدة مع معلميهم",
]

result = search(texts, "المدرسة يتعلم الطلاب")
result.texts_count          # 4
result.matched_docs         # 2
result.hits[0].index        # 3  (shorter document, better BM25 score)
result.hits[0].score        # 2.1004...
result.hits[0].snippet      # real text window from document #3
result.summary()
```

Executed on 1.50.0:

```python
>>> from aranorm import search
>>> texts = [
...     "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة",
...     "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته",
...     "احتفلت المدينة بعيدها الوطني بحضور آلاف الزوار وفعاليات ثقافية متنوعة",
...     "يتعلم الطلاب في المدرسة كل يوم دروسا جديدة مفيدة مع معلميهم",
... ]
>>> result = search(texts, "المدرسة يتعلم الطلاب")
>>> result.texts_count
4
>>> result.query_terms
['الطلاب', 'المدرسه', 'يتعلم']
>>> result.matched_docs
2
>>> [(hit.index, hit.term_count) for hit in result.hits]
[(3, 3), (0, 3)]
>>> round(result.hits[0].score, 4)
2.1004
>>> round(result.hits[1].score, 4)
1.9434
>>> result.hits[0].matched_terms
['الطلاب', 'المدرسه', 'يتعلم']
>>> result.hits[0].snippet
'يتعلم الطلاب في المدرسة كل يوم دروسا جديدة مفيدة مع '
>>> result.summary()
'Search: 4 document(s), 2 matched 3 query term(s), top hit #3 score 2.1004.'

```

Why does document #3 beat document #0 when both contain all three query
terms?  BM25 length normalization: #3 is shorter, so its per-term
density is higher.  This is the classic BM25 behavior — and the reason
`b` exists (see section 5).

## 3. Reading the result

`search()` returns a `SearchResult` with:

- **`query`** — the query string, verbatim.
- **`query_terms`** — the canonical, deduplicated, stop-word-filtered
  terms actually searched (sorted).  `المُعَلِّمُ` becomes `المعلم`;
  stop words like `في` are dropped unless `include_stopwords=True`.
- **`texts_count`** — number of documents in the corpus.
- **`matched_docs`** — number of documents with a positive score.  This
  is the *total*, never truncated by `top_n`.
- **`hits`** — the best `top_n` documents as `SearchHit` records:
  - **`index`** — position in the input collection.
  - **`score`** — BM25 relevance, `> 0`, higher is better.
  - **`matched_terms`** — the canonical query terms this document
    contains, sorted; **`term_count`** = `len(matched_terms)`.
  - **`snippet`** — a window of the *original* text around the first
    occurrence of the document's best-matching term (highest term
    frequency, lexicographically smallest on ties).
- **`top_n` / `k1` / `b` / `include_stopwords`** — echoed parameters.
- **`recommendations`** — deterministic, actionable follow-ups.
- **`summary()`** — one-line verdict; **`to_dict()` / `to_json()`** —
  serialization.

## 4. The canonical key and transparent matching

Every document token and query term is reduced to the same **canonical
key** used across the library (diacritics removal, hamza-variant folding,
alef normalization, taa-marbuta -> heh, punctuation stripped with offsets
re-anchored).  Matching is therefore transparent in both directions:

Executed on 1.50.0 (a fully vocalized query hits the plain text):

```python
>>> vocalized = [
...     "العلم نور والجهل ظلام يشرح المعلم درسا جديدا عن الفيزياء في الصف",
...     "قامت الأم بتحضير الطعام في المطبخ ثم خرجت إلى السوق لشراء الخضراوات",
...     "شاهدنا السماء صافية والنجوم تتلألأ فوق الجبال في الليل البارد",
... ]
>>> result = search(vocalized, "المُعَلِّمُ يَشْرَحُ الفِيزِيَاء")
>>> result.query_terms
['الفيزياء', 'المعلم', 'يشرح']
>>> result.matched_docs
1
>>> [(hit.index, hit.term_count, round(hit.score, 4)) for hit in result.hits]
[(0, 3, 2.8666)]
>>> result.hits[0].snippet
'ر والجهل ظلام يشرح المعلم درسا جديدا عن الفيزياء في الصف'

```

Two honest boundaries to know:

1. **No stemming** — `يتعلم` and `التعلم` are different keys; only
   diacritics/hamza/alef/taa-marbuta fold, prefixes stay attached
   (`والجهل` never matches `الجهل`).
2. **Registered stop words are dropped from the query** by default —
   `العلم` (in the registry as a stop word) is dropped, `المعلم` is not.
   The `query_terms` list always shows exactly what was searched, and a
   query whose every term is a stop word simply matches nothing, with a
   recommendation telling you what to do.

## 5. The BM25 math, k1 and b

For every document *D* and query term *t*:

```text
score(D, t) = idf(t) * tf(t, D) * (k1 + 1)
              -----------------------------
              tf + k1 * (1 - b + b * |D| / avgdl)

idf(t) = ln(1 + (N - df + 0.5) / (df + 0.5))
```

- `k1 = 1.5` — term-frequency saturation (a doubled mention helps, but
  less than twice as much).
- `b = 0.75` — length normalization against the corpus average `avgdl`.
- The Lucene idf variant is always positive, so a term present in every
  document still contributes.

The parameters are real levers — executed on 1.50.0:

```python
>>> result = search(texts, "المدرسة يتعلم الطلاب", b=0.0)
>>> [(hit.index, round(hit.score, 4)) for hit in result.hits]
[(0, 2.0794), (3, 2.0794)]
>>> result.hits[0].score - result.hits[1].score
0.0

```

With `b = 0.0` there is no length normalization and the two school
documents tie **exactly** — the ascending-index tie-break decides.
With `k1 = 0.5` the winners stay the same but every score compresses:

```python
>>> result = search(texts, "المدرسة يتعلم الطلاب", k1=0.5)
>>> [(hit.index, round(hit.score, 4)) for hit in result.hits]
[(3, 2.0911), (0, 2.0016)]

```

## 6. Stop words, top_n and recommendations

`top_n` truncates the hits but **never the count**: `matched_docs`
always reports the total number of matching documents, and a
recommendation says exactly that when the limit hid something.

Executed on 1.50.0:

```python
>>> doubled = texts * 3
>>> result = search(doubled, "المدرسة يتعلم الطلاب", top_n=1)
>>> (result.texts_count, result.matched_docs, len(result.hits))
(12, 6, 1)
>>> result.recommendations
['6 documents matched but only 1 are reported — raise top_n to see more.']
>>> search(texts, "في على من").recommendations
['The query contains only stop words — pass include_stopwords=True or add content words.']
>>> search(texts, "الحاسوب والبرمجة").summary()
'Search: 4 document(s), 0 matched 2 query term(s).'

```

With `include_stopwords=True` the stop-word terms stay in and can even
rank documents (here only `في` appears in the corpus):

```python
>>> result = search(texts, "في على من", include_stopwords=True)
>>> result.query_terms
['على', 'في', 'من']
>>> [(hit.index, hit.matched_terms, round(hit.score, 4)) for hit in result.hits]
[(3, ['في'], 0.7001), (0, ['في'], 0.6478)]

```

## 7. search() vs corpus / matrix / dedupe

The retrieval family answers different questions:

| Need | One-call | Answers |
| --- | --- | --- |
| Which documents match a query? | `search(texts, query)` | Ranked BM25 hits with snippets (since 1.50.0) |
| Which documents are duplicates? | `dedupe(texts)` | Exact/near pairs, clusters, keep-representative (since 1.49.0) |
| Corpus-wide statistics? | `corpus(texts)` | Stop words, doc frequency, distinctiveness (since 1.46.0) |
| Pairwise similarity grid? | `matrix(texts)` | Full similarity matrix (since 1.46.0) |
| Two documents similar? | `compare_texts(a, b)` | Shared tokens and score (since 1.26.0) |
| Corpus verdict for quality bands? | `batch(texts)` | Quality/language/spelling distributions (since 1.48.0) |

A typical RAG ingest chains them: `dedupe()` first (drop redundant
copies), then `search()` on the survivors at answer time.

## 8. Validation and empty input

Same contract as `dedupe()` / `batch()` — executed on 1.50.0:

```python
>>> from aranorm.exceptions import InvalidTextError
>>> search(texts[0], "المدرسة")
Traceback (most recent call last):
    ...
aranorm.exceptions.errors.InvalidTextError: search() expects an iterable of str documents, got a single str
>>> search(["نص", 5], "المدرسة")
Traceback (most recent call last):
    ...
aranorm.exceptions.errors.InvalidTextError: every document must be a str
>>> search(texts, "")
Traceback (most recent call last):
    ...
aranorm.exceptions.errors.InvalidTextError: query must not be empty
>>> search(texts, "المدرسة", top_n=0)
Traceback (most recent call last):
    ...
aranorm.exceptions.errors.InvalidTextError: top_n must be an int >= 1
>>> search(texts, "المدرسة", k1=0.0)
Traceback (most recent call last):
    ...
aranorm.exceptions.errors.InvalidTextError: k1 must be a number > 0
>>> search(texts, "المدرسة", b=1.5)
Traceback (most recent call last):
    ...
aranorm.exceptions.errors.InvalidTextError: b must be a number in [0, 1]
>>> search([], "المدرسة").summary()
'Empty corpus.'

```

Valid edge cases: a pure-punctuation document (`"،؛؟!"`) has no
canonical tokens, never matches and still counts toward `texts_count`
and the corpus statistics; a generator works as the corpus; a
single-document corpus works.

## 9. JSON serialization

`to_dict()` / `to_json()` are byte-identical across processes — executed
on 1.50.0:

```json
{
  "query": "المدرسة يتعلم الطلاب",
  "query_terms": [
    "الطلاب",
    "المدرسه",
    "يتعلم"
  ],
  "texts_count": 4,
  "matched_docs": 2,
  "hits": [
    {
      "index": 3,
      "score": 2.1004460016968043,
      "matched_terms": [
        "الطلاب",
        "المدرسه",
        "يتعلم"
      ],
      "term_count": 3,
      "snippet": "يتعلم الطلاب في المدرسة كل يوم دروسا جديدة مفيدة مع "
    },
    {
      "index": 0,
      "score": 1.9434033099811554,
      "matched_terms": [
        "الطلاب",
        "المدرسه",
        "يتعلم"
      ],
      "term_count": 3,
      "snippet": "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة"
    }
  ],
  "top_n": 5,
  "k1": 1.5,
  "b": 0.75,
  "include_stopwords": false,
  "recommendations": []
}
```

## 10. CLI session

The `search` command reads a corpus file (one document per line) —
executed on 1.50.0:

```console
$ cat docs.txt
العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة
ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته
احتفلت المدينة بعيدها الوطني بحضور آلاف الزوار وفعاليات ثقافية متنوعة
يتعلم الطلاب في المدرسة كل يوم دروسا جديدة مفيدة مع معلميهم
$ aranorm search "المدرسة يتعلم الطلاب" -f docs.txt
Documents        : 4
Query            : المدرسة يتعلم الطلاب
Query terms      : الطلاب, المدرسه, يتعلم
Parameters       : top_n 5, k1 1.5, b 0.75
Matched documents: 2 of 4
Hits             :
  #3 : score 2.1004 (3 term(s))
      matched: الطلاب, المدرسه, يتعلم
      snippet: يتعلم الطلاب في المدرسة كل يوم دروسا جديدة مفيدة مع 
  #0 : score 1.9434 (3 term(s))
      matched: الطلاب, المدرسه, يتعلم
      snippet: العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة
Summary          : Search: 4 document(s), 2 matched 3 query term(s), top hit #3 score 2.1004.
```

Flags: `--top-n N` (maximum hits), `--k1 X`, `--b Y`, `--keep-stopwords`
and `--json` (adds a `texts` echo of the documents to the payload):

```console
$ aranorm search "المُعَلِّمُ يَشْرَحُ الفِيزِيَاء" -f docs.txt --top-n 2 --json
{
  "query": "المُعَلِّمُ يَشْرَحُ الفِيزِيَاء",
  "query_terms": [
    "الفيزياء",
    "المعلم",
    "يشرح"
  ],
  "texts_count": 4,
  "matched_docs": 0,
  "hits": [],
  "top_n": 2,
  "k1": 1.5,
  "b": 0.75,
  "include_stopwords": false,
  "recommendations": [
    "No document matched the query — check spelling with analyze_spelling or broaden the query terms."
  ],
  "texts": [
    "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة",
    "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته",
    "احتفلت المدينة بعيدها الوطني بحضور آلاف الزوار وفعاليات ثقافية متنوعة",
    "يتعلم الطلاب في المدرسة كل يوم دروسا جديدة مفيدة مع معلميهم"
  ]
}
```

## 11. Recipes

**RAG ingest + answer-time retrieval.** Drop redundant copies first,
then rank the survivors at question time (executed on 1.50.0):

```python
>>> from aranorm import dedupe, search
>>> corpus = texts + [texts[0]]          # a corpus with one exact duplicate
>>> report = dedupe(corpus)
>>> redundant = {m for c in report.clusters for m in c.members[1:]}
>>> survivors = [t for i, t in enumerate(corpus) if i not in redundant]
>>> (len(corpus), len(survivors))
(5, 4)
>>> result = search(survivors, "المدرسة يتعلم الطلاب")
>>> [hit.index for hit in result.hits]
[3, 0]

```

**Diacritics-proof documentation search.** Vocalized and plain text
match the same keys, so users can query either way (executed above):

```python
>>> search(vocalized, "المُعَلِّمُ").query_terms == search(vocalized, "المعلم").query_terms
True

```

**Tuning for short headlines.** Short corpora suffer under aggressive
length normalization; flatten it (executed above):

```python
>>> len(search(texts, "المدرسة يتعلم الطلاب", b=0.0).hits)
2

```

**Requiring multiple terms.** `term_count` tells you how many query
terms a hit covered — filter client-side for AND-like behavior (executed above):

```python
>>> result = search(texts, "المدرسة يتعلم الطلاب", top_n=50)
>>> strict = [hit for hit in result.hits if hit.term_count == len(result.query_terms)]
>>> [hit.index for hit in strict]
[3, 0]

```

## 12. Notes for AI agents

- One call answers "which documents are about X": `search(texts, query)`
  → read `hits[0].index`, `hits[0].snippet` — no token plumbing needed.
- `query_terms` is the ground truth of what was actually searched
  (canonical + stop-filtered).  If it is empty, the query was all stop
  words — either pass `include_stopwords=True` or add content words.
- `matched_docs` is the honest total; `hits` is capped at `top_n`
  (default 5).  A recommendation fires whenever the cap hid matches.
- Snippets come from the original text — safe to quote verbatim.
- No stemming: match is by canonical key (diacritics/hamza/alef/
  taa-marbuta only).  Prefix-carrying forms (`والجهل`) are distinct keys.
- Deterministic: byte-identical JSON across processes; tie order is
  ascending index.  Safe for golden tests.
- Validation: bare `str` corpus, non-`str` members, empty query,
  `top_n < 1`, `k1 <= 0`, `b` outside `[0, 1]` all raise
  `InvalidTextError` — catch it and surface the message verbatim.

## 13. FAQ

**Q: Why BM25 and not embeddings?**
Deterministic, dependency-free, explainable — every score recomputable
by hand, no model download, no network.  For Arabic corpora where
canonical keys already normalize spelling variation, BM25 is a strong
first-stage ranker; combine it with `compare_texts()` for re-ranking.

**Q: Does `search()` stem words?**
No — canonical keys only fold diacritics, hamza variants, alef and
taa-marbuta.  `يتعلم` and `التعلم` are different keys by design.

**Q: Is the score comparable across corpora?**
Within one call yes (same `avgdl`, same idf).  Across corpora, only
loosely — idf depends on the corpus statistics.

**Q: Can I search Arabic-Mixed (Arabizi) text?**
Yes — every token goes through the same tokenizer; Latin tokens keep
their lowercased surface form, so `Code` and `code` match.

**Q: What happens with an empty corpus?**
A valid zero result: `texts_count == 0`, `matched_docs == 0`,
`summary() == "Empty corpus."` — no exception.
