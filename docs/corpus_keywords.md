# One-call corpus keywords — `corpus_keywords()`

**Since 1.60.0** · zero dependencies · deterministic · zero drift with `analyze_keywords()`

## Contents

- [1. Why a corpus keyword surface](#1-why-a-corpus-keyword-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the keyword surface](#4-zero-drift-with-the-keyword-surface)
- [5. Ranking, shared terms, ties and the unevidenced honesty rule](#5-ranking-shared-terms-ties-and-the-unevidenced-honesty-rule)
- [6. corpus_keywords() vs analyze_keywords() vs cluster() vs search()](#6-corpus_keywords-vs-analyze_keywords-vs-cluster-vs-search)
- [7. Validation and empty input](#7-validation-and-empty-input)
- [8. JSON serialization](#8-json-serialization)
- [9. CLI session](#9-cli-session)
- [10. Recipes](#10-recipes)
- [11. Notes for AI agents](#11-notes-for-ai-agents)
- [12. FAQ](#12-faq)

## 1. Why a corpus keyword surface

The keyword toolkit has always answered the single-document question —
`analyze_keywords(text)` extracts the most salient Arabic content words of
**one** text with stop-word filtering and conservative clitic grouping. But
every corpus builder, content curator and topic-aware pipeline asks the
**collection** question, and until now you had to hand-roll it:

> *which words dominate every document, which terms characterize the whole
> corpus, and which documents yield no keyword evidence at all?*

`corpus_keywords(texts)` answers it in **one call** over the exact default
`KeywordExtractor` engine: per-document verdicts with zero drift, plus the
corpus aggregates the single-text surface never computed as one report —
the corpus-wide ranked vocabulary table `[term, total_freq, doc_freq]` over
the engine's canonical keys (clitic-glued surface forms like `والطاقة` /
`للطاقة` / `الطاقة` share one term corpus-wide, exactly as they do inside
one document), the shared-term table naming the thematic glue, the
vocabulary and content-token totals, the mean coverage, the most-dense and
least-dense documents as triage entry points, the honest evidenced /
unevidenced split and deterministic recommendations.

## 2. Quick start

```python
from aranorm import corpus_keywords

corpus = [
    "الطاقة الشمسية مصدر مهم للطاقة النظيفة",
    "طاقة الرياح طاقة نظيفة ومتجددة",
    "الطاقة المتجددة تطوير مهم للمستقبل",
    "أهلاً يا صديقي شلونك اليوم",
    "",
    "... !!! ؟؟؟",
]

report = corpus_keywords(corpus)          # one call over the whole collection
report.texts_count                        # 6
report.vocabulary_size                    # 12 — distinct canonical keys corpus-wide
report.total_content_tokens               # 19 — content-word occurrences
report.mean_coverage                      # 0.5389 — mean coverage over ALL documents
report.most_dense                         # 2 — triage entry point (highest coverage)
report.least_dense                        # 3 — triage entry point (lowest coverage)
(report.evidenced, report.unevidenced)    # (4, 2)
report.corpus_top_terms[:4]
# [('الطاقة', 5, 3), ('مهم', 2, 2), ('النظيفة', 2, 2), ('ومتجددة', 2, 2)]
report.shared_terms
# [('الطاقة', 5, 3), ('مهم', 2, 2), ('النظيفة', 2, 2), ('ومتجددة', 2, 2)]
report.summary()
# 'Keywords: 6 text(s) — 12 distinct term(s) (19 content token(s)), 4 shared across 2+ document(s); 4 with keyword evidence + 2 without.'
```

## 3. Reading the report

**Per-document layer** — `report.documents` keeps input order; each
`KeywordDoc` carries the keyword table with scores, `top_keywords`,
`keyword_count`, `content_word_count`, `stop_word_count` and
`coverage_ratio` — field-identical to `analyze_keywords(t).to_dict()`
(the echoed text dropped) plus the `index`:

```python
doc = report.documents[0]
doc.index                                 # 0
doc.top_keywords                          # ['الطاقة', 'الشمسية', 'النظيفة', 'مصدر', 'مهم']
doc.keyword_count                         # 5
doc.content_word_count                    # 5
doc.stop_word_count                       # 0
doc.coverage_ratio                        # 0.8333
report.documents[0].to_dict()
# {'index': 0,
#  'keywords': [['الطاقة', 0.833333], ['الشمسية', 0.666667], ['النظيفة', 0.666667],
#               ['مصدر', 0.566667], ['مهم', 0.466667]],
#  'top_keywords': ['الطاقة', 'الشمسية', 'النظيفة', 'مصدر', 'مهم'],
#  'keyword_count': 5, 'content_word_count': 5, 'stop_word_count': 0,
#  'coverage_ratio': 0.8333}
report.documents[3].to_dict()
# {'index': 3,
#  'keywords': [['صديقي', 0.7], ['شلونك', 0.7], ['أهلا', 0.6]],
#  'top_keywords': ['صديقي', 'شلونك', 'أهلا'],
#  'keyword_count': 3, 'content_word_count': 3, 'stop_word_count': 2,
#  'coverage_ratio': 0.6}
```

**Corpus layer** — the aggregates the single-text surface never computed
as one report:

```python
report.corpus_top_terms[:6]
# [('الطاقة', 5, 3), ('مهم', 2, 2), ('النظيفة', 2, 2), ('ومتجددة', 2, 2),
#  ('الشمسية', 1, 1), ('مصدر', 1, 1)]
```

Each entry is `[term, total_freq, doc_freq]`: the term's reported surface
is its most frequent corpus-wide form (ties resolved to the earliest
corpus position), `total_freq` counts every occurrence of the canonical
key across the whole corpus (`والطاقة` + `للطاقة` + `الطاقة` in three
documents = one term, total 5 in 3 documents) and `doc_freq` counts how
many documents carry it. `vocabulary_size == len(corpus_top_terms)` always,
and `total_content_tokens == sum(total_freq)` always.

## 4. Zero drift with the keyword surface

The corpus layer reuses the exact engine the single-text surface has
always used — the stop-word-filtered TF scorer with conservative clitic
grouping over the shared `StopWordsProcessor` — with zero drift: every
per-document verdict agrees field-for-field with `analyze_keywords(t).to_dict()`:

```python
from aranorm import corpus_keywords, analyze_keywords

corpus = [
    "الطاقة الشمسية مصدر مهم للطاقة النظيفة",
    "طاقة الرياح طاقة نظيفة ومتجددة",
    "الطاقة المتجددة تطوير مهم للمستقبل",
    "أهلاً يا صديقي شلونك اليوم",
]
report = corpus_keywords(corpus)
all(
    {k: v for k, v in analyze_keywords(t).to_dict().items() if k != "original_text"}
    == {k: v for k, v in report.documents[i].to_dict().items() if k != "index"}
    for i, t in enumerate(corpus)
)
# True
```

The inventory pass (which builds `corpus_top_terms`) mirrors the engine's
exact filtering and grouping rules — same stop-word processor instance,
same normalisation, same canonical key, same minimum word length — so
every key-level total agrees with the per-document verdicts.

## 5. Ranking, shared terms, ties and the unevidenced honesty rule

**Ranking cascade** — `corpus_top_terms` is ranked by total frequency
descending, then document frequency descending, then earliest appearance:

```python
from aranorm import corpus_keywords

rank = corpus_keywords([
    "طاقة طاقة طاقة طاقة شمس",   # طاقة: total 4 in 1 document
    "الماء الماء",               # الماء: total 2 in 1 document
    "نظيفة هواء",                # نظيفة: total 1 here
    "نظيفة أرض",                 # نظيفة: total 2 in 2 documents
])
rank.corpus_top_terms
# [('طاقة', 4, 1), ('نظيفة', 2, 2), ('الماء', 2, 1), ('شمس', 1, 1), ('هواء', 1, 1), ('أرض', 1, 1)]
```

`طاقة` (total 4) outranks `نظيفة` (total 2); `نظيفة` (2 in 2 documents)
outranks `الماء` (2 in 1 document); the single-occurrence terms fall back
to appearance order.

**All-tie collapse** — when every term has total 1 and doc_freq 1 the
ranking collapses to pure appearance order:

```python
tie = corpus_keywords(["ثمرة التفاح حلوة", "الموز لذيذ وسريع"])
tie.corpus_top_terms
# [('ثمرة', 1, 1), ('التفاح', 1, 1), ('حلوة', 1, 1), ('الموز', 1, 1), ('لذيذ', 1, 1), ('وسريع', 1, 1)]
```

**Shared terms** — `shared_terms` is `corpus_top_terms` restricted to
terms carried by at least two documents: the thematic glue that names
what the corpus is about. A term repeated four times inside ONE document
is not shared (`("طاقة", 4, 1) not in shared_terms`).

**Triage endpoints** — `most_dense` / `least_dense` pick the evidenced
documents with the highest / lowest `coverage_ratio` (ties resolve to the
earlier index in both directions); all-unevidenced corpora report `None`
for both; documents with identical coverages make both endpoints coincide
(`most_dense == least_dense` → no density triangulation recommendation).

**The unevidenced honesty rule** — a document that yields no keyword at
all (empty, punctuation-only, stop-words-only or shorter than the engine's
minimum word length) is reported as *without keyword evidence*, never an
invented verdict; `unevidenced` documents contribute 0.0 to `mean_coverage`
and are excluded from the triage endpoints:

```python
sw = corpus_keywords(["في من على", "الطاقة نظيفة اليوم غدا"])
sw.evidenced, sw.unevidenced     # (1, 1)
sw.documents[0].keyword_count    # 0
sw.mean_coverage                 # 0.25 — (0.0 + 0.5) / 2
sw.most_dense, sw.least_dense    # (1, 1)
```

## 6. corpus_keywords() vs analyze_keywords() vs cluster() vs search()

| need | use |
| --- | --- |
| keywords of ONE text | `analyze_keywords(text)` — the single-text surface |
| the collection question: per-document verdicts + the corpus vocabulary table + shared terms in one report | `corpus_keywords(texts)` |
| group thematically-similar documents | `cluster(texts)` — vocabulary-overlap partition (no per-document keyword verdicts) |
| rank documents against one query | `search(texts, query)` — BM25 (no corpus-wide vocabulary table) |
| tag a corpus by its dominant terms | `corpus_keywords(texts).shared_terms` / `.corpus_top_terms` |

## 7. Validation and empty input

The validation contract matches every corpus surface: a single `str` is
rejected (pass a one-element list) and non-`str` members raise
`InvalidTextError` with the offending index; an empty iterable is a valid
zero report.

```python
from aranorm import corpus_keywords
from aranorm.exceptions import InvalidTextError

try:
    corpus_keywords("نص مفرد")
except InvalidTextError as e:
    print(type(e).__name__, "-", e)
# InvalidTextError - corpus_keywords() expects an iterable of str documents, got a single str

try:
    corpus_keywords(["نص", 42])
except InvalidTextError as e:
    print(type(e).__name__, "-", e)
# InvalidTextError - document at index 1 is int, expected str

empty = corpus_keywords([])
empty.texts_count        # 0
empty.corpus_top_terms   # []
empty.vocabulary_size    # 0
empty.most_dense         # None
empty.summary()          # 'Empty corpus.'
```

## 8. JSON serialization

`to_dict()` / `to_json()` carry both layers (documents + corpus
aggregates); the same corpus produces byte-identical JSON in every
process (regression-locked under three `PYTHONHASHSEED` values):

```python
import json
from aranorm import corpus_keywords

report = corpus_keywords(["الطاقة الشمسية مصدر مهم للطاقة النظيفة", "طاقة الرياح طاقة نظيفة ومتجددة"])
payload = json.loads(report.to_json())
sorted(payload.keys())
# ['corpus_top_terms', 'documents', 'evidenced', 'least_dense', 'mean_coverage',
#  'most_dense', 'recommendations', 'shared_terms', 'texts_count',
#  'total_content_tokens', 'unevidenced', 'vocabulary_size']
```

## 9. CLI session

The `keywordreport` command routes through the same surface (76 commands):

```bash
$ aranorm keywordreport -f corpus.txt
Documents        : 4
Vocabulary       : 12 distinct term(s), 19 content token(s)
Shared terms     : 4 across 2+ document(s)
Mean coverage    : 0.8083
Triage entry     : most dense #2 / least dense #3
Evidenced        : 4 + 0 without keyword evidence
Top corpus terms :
  الطاقة — total freq 5 in 3 doc(s)
  مهم — total freq 2 in 2 doc(s)
  النظيفة — total freq 2 in 2 doc(s)
  ومتجددة — total freq 2 in 2 doc(s)
  الشمسية — total freq 1 in 1 doc(s)
  مصدر — total freq 1 in 1 doc(s)
  الرياح — total freq 1 in 1 doc(s)
  تطوير — total freq 1 in 1 doc(s)
  للمستقبل — total freq 1 in 1 doc(s)
  أهلا — total freq 1 in 1 doc(s)
Documents        :
  #0 — 5 keyword(s), coverage 0.83 (الطاقة, الشمسية, النظيفة)
  #1 — 4 keyword(s), coverage 0.80 (طاقة, الرياح, نظيفة)
  #2 — 5 keyword(s), coverage 1.00 (الطاقة, المتجددة, تطوير)
  #3 — 3 keyword(s), coverage 0.60 (صديقي, شلونك, أهلا)
Recommendations  :
  - Thematically scattered corpus (12 distinct term(s), only 4 shared across 2+ documents) — group thematically-similar documents with cluster() before tagging.
  - The term "الطاقة" dominates the corpus (total frequency 5 across 3 document(s)) — inspect its contexts with search(texts, "الطاقة").
  - Triangulate keyword density at document #2 (most dense, coverage 1.00) and #3 (least dense, coverage 0.60).
Summary          : Keywords: 4 text(s) — 12 distinct term(s) (19 content token(s)), 4 shared across 2+ document(s); 4 with keyword evidence + 0 without.
```

`--json` adds a `texts` echo to the report payload:

```bash
$ aranorm keywordreport -f corpus.txt --json | python -c "import json,sys; d=json.load(sys.stdin); print(d['texts_count'], d['shared_terms'])"
4 [[u'الطاقة', 5, 3], [u'مهم', 2, 2], [u'النظيفة', 2, 2], [u'ومتجددة', 2, 2]]
```

## 10. Recipes

**Route-then-rank** — extract the corpus vocabulary, then rank documents
against the dominant term with BM25 search:

```python
from aranorm import corpus_keywords, search

corpus = [
    "الطاقة الشمسية مصدر مهم للطاقة النظيفة",
    "طاقة الرياح طاقة نظيفة ومتجددة",
    "الطاقة المتجددة تطوير مهم للمستقبل",
    "أهلاً يا صديقي شلونك اليوم",
]
report = corpus_keywords(corpus)
lead = report.corpus_top_terms[0][0]      # 'الطاقة'
result = search(corpus, lead)
result.matched_docs                       # 2
[(h.index, round(h.score, 4)) for h in result.hits]
# [(2, 0.7083), (0, 0.6513)]
```

**Thematic tagging** — a glue-heavy corpus tags itself; a scattered one
needs `cluster()` first:

```python
from aranorm import corpus_keywords, cluster

glue = corpus_keywords(["الطاقة الشمسية مصدر مهم"] * 3)
glue.shared_terms
# [('الطاقة', 3, 3), ('الشمسية', 3, 3), ('مصدر', 3, 3), ('مهم', 3, 3)]
glue.recommendations[0]
# 'The corpus shares 4 term(s) across 2+ documents — a thematic glue; tag the collection by shared_terms or rank its vocabulary with corpus_top_terms.'

scattered = corpus_keywords(["ثمرة التفاح حلوة", "الموز لذيذ وسريع"])
scattered.recommendations[0]
# 'Thematically scattered corpus (6 distinct term(s), only 0 shared across 2+ documents) — group thematically-similar documents with cluster() before tagging.'
clusters = cluster(["ثمرة التفاح حلوة", "الموز لذيذ وسريع"])
```

**Training splits by keyword density** — keep the densest documents as the
topic-rich core and review the sparse ones:

```python
from aranorm import corpus_keywords

report = corpus_keywords(corpus)
core = [corpus[i] for i in range(report.texts_count) if report.documents[i].coverage_ratio >= 0.8]
review = [corpus[report.least_dense]]
len(core), review                        # (3, ['أهلاً يا صديقي شلونك اليوم'])
```

**Unevidenced audit** — route the keyword-silent documents to a manual
check before training or indexing:

```python
from aranorm import corpus_keywords

report = corpus_keywords(["في من على", "الطاقة نظيفة", "", "???"])
audit = [(i, report.documents[i].coverage_ratio) for i in range(report.texts_count)
         if report.documents[i].keyword_count == 0]
audit                                    # [(0, 0.0), (2, 0.0), (3, 0.0)]
```

## 11. Notes for AI agents

- One import: `from aranorm import corpus_keywords` — one call over any
  iterable of `str` documents (list, generator, file lines).
- The per-document verdicts are **field-identical** to
  `analyze_keywords(t).to_dict()` (echoed text dropped, `index` added) —
  never recompute keywords yourself; call the surface.
- `corpus_top_terms` entries are `[term, total_freq, doc_freq]` — rank 1
  is the corpus' dominant term; `shared_terms` = entries with
  `doc_freq >= 2`. Both tables are deterministic; the same corpus yields
  byte-identical `to_json()` in every process.
- Empty corpus is a valid zero report (`texts_count == 0`,
  `corpus_top_terms == []`, `summary() == "Empty corpus."`); a bare
  `str` or non-`str` members raise `InvalidTextError`.
- `unevidenced` documents (empty / punctuation-only / stop-words-only /
  too short) carry `keyword_count == 0` — they are honest absences, not
  zero-score documents; exclude them from tagging.
- The CLI `aranorm keywordreport -f FILE [--json]` routes through the
  same surface — prefer it in shell pipelines; the JSON keys match
  `to_dict()` exactly.
- Distinct from `cluster()` (vocabulary-overlap partition, no keyword
  verdicts) and `search()` (BM25 ranking, no corpus vocabulary table).

## 12. FAQ

**How is this different from `analyze_keywords()` on each text?**
`analyze_keywords()` answers one text; you would still have to aggregate
the corpus yourself. `corpus_keywords()` returns the per-document
verdicts (zero drift) **plus** the corpus-wide vocabulary table, the
shared-term table, the totals, the triage endpoints and recommendations —
in one deterministic call.

**Why does `والطاقة` / `للطاقة` / `الطاقة` count as one term?**
The engine's conservative clitic grouping is applied corpus-wide: the
canonical key strips up to three proclitic layers (article `ال`, merged
`لل`, conjunctions `و`/`ف`, prepositions `ب`/`ل`/`ك`) with length guards,
so clitic-glued surface forms of one word share their corpus total. The
reported surface is the most frequent corpus-wide form.

**Why is a repeated word inside one document not "shared"?**
`shared_terms` measures **document** spread (`doc_freq >= 2`), not raw
frequency — a word repeated four times in one document has `doc_freq 1`
and stays out of the thematic-glue table.

**What does coverage mean here?**
`coverage_ratio` = `keyword_count / total_words` per document — the share
of the document that survives the stop-word filter as keywords. The
corpus `mean_coverage` averages it over **all** documents (unevidenced
contribute 0.0).

**Is it deterministic?**
Yes — rule-based scoring, no models, no network, no randomness; the same
corpus produces byte-identical `to_json()` in every process (locked by
regression tests under three `PYTHONHASHSEED` values).

**Does it work on empty or punctuation-only documents?**
Yes — they are valid documents that yield no keywords and are reported as
*without keyword evidence*; an empty iterable yields an empty report with
`summary() == "Empty corpus."`.
