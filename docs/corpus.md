# The One-Call Corpus Toolkit (`corpus`, `overlap`, `corpus_compare`, `corpus_stopwords`, `diff`, `diff_from_normalization`, `matrix`)

> **العربية:** [أدوات المجموعات النصية بالاستدعاء الواحد](ar/corpus.md)

> **Version note:** introduced in **1.46.0** on top of the engines the
> `analysis` subpackage has always shipped (`CorpusAnalyzer`,
> `CorpusStopWordsBuilder`, `TextDiffReport`, `TextSimilarityMatrix`) —
> one implementation, every entry point, no drift.

Seven functions that answer "what does this *collection* of Arabic texts
look like — and how do two texts differ?" in a single call. Corpus
statistics, pairwise overlap, two-corpus comparison, domain stop-word
mining, token-level diffs and full similarity matrices — all fully
deterministic: no models, no network, no randomness.

```python
from aranorm import corpus, diff, overlap, matrix

docs = [
    "الطالب في المدرسة يكتب الدرس",
    "الطالب في الصف يقرأ الكتاب",
    "المهندس يصمم الجسر الحديدي",
]

stats = corpus(docs)
stats.document_count         # 3
stats.corpus_stop_word_ratio # 0.1429
stats.lexical_diversity      # 0.9167

pair = diff("أنا سعيد", "أنا فرحان")
pair.changed_count           # 1

mx = matrix(["نص واحد", "نص واحد آخر", "مختلف تماما"])
mx.closest[0].index_a        # 0
```

---

## 1. Quick start: `corpus`

Aggregate stop-word and content-word statistics across a corpus —
corpus-wide totals, frequency tables, per-document breakdowns and
diversity metrics in one record.

```python
from aranorm import corpus

docs = [
    "الطالب في المدرسة يكتب الدرس",
    "الطالب في الصف يقرأ الكتاب",
    "المهندس يصمم الجسر الحديدي",
]

stats = corpus(docs)
stats.document_count          # 3
stats.total_tokens            # 14
stats.total_stop_words        # 2
stats.total_content_words     # 12
stats.corpus_stop_word_ratio  # 0.1429
stats.lexical_diversity       # 0.9167
stats.stop_word_vocabulary_size   # 1
stats.content_word_vocabulary_size  # 11
stats.average_stop_word_ratio     # 0.1333

stats.top_content_words[:2]   # [('الطالب', 2), ('المدرسة', 1)]
stats.top_stop_words[:1]      # [('في', 2)]

doc0 = stats.documents[0]
doc0.total_tokens             # 5
doc0.stop_word_count          # 1
doc0.content_word_count       # 4
doc0.content_words            # ['الطالب', 'المدرسة', 'يكتب', 'الدرس']
doc0.stop_words_found         # {'في'}
```

**Parameters:** `corpus(texts, top_n=20)` — `top_n` caps the
`top_stop_words` / `top_content_words` tables.

**Input contract.** Any iterable of `str` documents (list, generator,
file lines). Empty and whitespace-only documents are skipped by the
engine; `corpus([])` is valid and returns a zero-document result.
Non-`str` members and a single bare `str` raise `InvalidTextError`.

## 2. Quick start: `overlap`

Pairwise lexical overlap and per-document distinctiveness. Documents are
compared by the Jaccard similarity of their content vocabulary (after
stop-word removal). Since 1.46.0 the reported most/least pairs are
guaranteed to match the `"i,j"` keys of `overlap_matrix` — the
pre-1.46.0 engine decoded the pair from the flat index with a fixed
row-width division and could report a document paired with *itself*
(e.g. `(1, 1)` instead of the true `(1, 2)` on a three-document corpus).

```python
from aranorm import overlap

res = overlap([
    "الطالب في المدرسة يكتب الدرس",
    "الطالب في الصف يقرأ الكتاب",
    "المهندس يصمم الجسر الحديدي",
])

res.document_count          # 3
res.overlap_matrix          # {'0,1': 0.1429, '0,2': 0.0, '1,2': 0.0}
res.average_similarity      # 0.0476
res.most_similar_pair       # (0, 1, 0.1429)
res.least_similar_pair      # (0, 2, 0.0)

res.distinctiveness[0].only_in_this_document  # ['الدرس', 'المدرسة', 'يكتب']
res.distinctiveness[0].shared_vocabulary      # ['الطالب']
res.distinctiveness[0].distinctiveness        # 0.75
res.distinctiveness[2].distinctiveness        # 1.0  (fully unique vocabulary)
```

Fewer than two non-empty documents yield an empty matrix with `None`
pairs — "not enough to compare" is a valid verdict, not an error.

## 3. Quick start: `corpus_compare` and `corpus_stopwords`

```python
from aranorm import corpus_compare, corpus_stopwords

report = corpus_compare(
    ["أنا سعيد اليوم", "أنا سعيد جدا"],
    ["هو يعمل بجد", "هو يعمل دائما"],
)
report["jaccard_similarity"]   # 0.0   (disjoint stop-word vocabularies)
report["shared_stop_words"]    # set()
"أنا" in report["unique_to_a"] # True
"هو" in report["unique_to_b"]  # True

res = corpus_stopwords(
    ["الطالب في المدرسة", "الطالب في الصف", "المدرسة نظيفة"],
    min_doc_frequency=2,
)
sorted(res.extracted_stop_words)  # ['الطالب', 'المدرسة', 'في']
res.corpus_size                   # 3
res.vocabulary_size               # 5
res.threshold_used                # 0.85
res.candidate_scores[:3]          # [('في', 2.317373), ('الطالب', 2.317373), ('المدرسة', 2.317373)]
```

`corpus_compare(corpus_a, corpus_b, top_n=20)` returns the engine's
dict contract unchanged (`corpus_a`, `corpus_b`, `shared_stop_words`,
`unique_to_a`, `unique_to_b`, `jaccard_similarity`).
`corpus_stopwords(texts, min_doc_frequency=2, max_doc_frequency_ratio=0.85,
min_word_length=2, top_n=100, exclude_known_stop_words=False)` ranks words
by document frequency normalised by inverse content value — see the
`CorpusStopWordsBuilder` docs for the scoring details.

## 4. Quick start: `diff` and `diff_from_normalization`

Token-level diff between two texts — the ordered
equal/insert/delete/replace operations, the `SequenceMatcher` similarity
ratio and the inserted/deleted/replaced/unchanged counts. Ideal for
explaining what a normalization pipeline actually changed.

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig, diff, diff_from_normalization

pair = diff("أنا سعيد", "أنا فرحان")
(pair.is_identical, pair.changed_count, pair.similarity_ratio)  # (False, 1, 0.5)
pair.unchanged_count      # 1

pair2 = diff("أنا سعيد", "أنا سعيد جداً اليوم")
pair2.inserted_count      # 2

pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard"))
normalized = pipeline.process("مُحَمَّد")
pair3 = diff_from_normalization("مُحَمَّد", normalized)
pair3.source              # 'مُحَمَّد'
pair3.target              # 'محمد'
pair3.is_identical        # False
```

## 5. Quick start: `matrix`

Full pairwise similarity across a collection — composes the token-based
metrics of `TextComparator`, so every pair inherits stop-word filtering
and the composite `overall_similarity` verdict.

```python
from aranorm import matrix

mx = matrix(["نص واحد", "نص واحد آخر", "مختلف تماما"])
(mx.text_count, mx.pair_count)     # (3, 3)
mx.matrix[0][1] == mx.matrix[1][0] # True  (symmetric)
mx.closest[0].index_a              # 0
mx.closest[0].index_b              # 1
mx.closest[0].similarity           # 0.6369
mx.closest[0].verdict              # 'similar'

mx.find_closest_pairs(threshold=0.5, top_n=1)   # ranked pairs meeting a bar
```

`matrix(texts, score_key="overall_similarity")` — `score_key` also
accepts `"jaccard_similarity"`, `"cosine_similarity"`, `"content_jaccard"`
and `"content_cosine"`; anything else raises `ValueError`.

## 6. Serialization: `to_dict()` / `to_json()` everywhere

Every result record serializes. Set-valued fields
(`DocumentStats.stop_words_found`, `CorpusStopWordsResult.extracted_stop_words`)
are emitted as **sorted** lists so JSON output is byte-identical across
processes — the same determinism contract the 1.42.0 release applied to
its own surfaces.

```python
from aranorm import corpus, corpus_stopwords
import json

stats = corpus(["الطالب في المدرسة يكتب الدرس", "الطالب في الصف يقرأ الكتاب", "المهندس يصمم الجسر الحديدي"])
payload = json.loads(stats.to_json())
payload["document_count"]                      # 3
payload["documents"][0]["stop_words_found"]    # ['في']  (sorted list)

res = corpus_stopwords(["الطالب في المدرسة", "الطالب في الصف", "المدرسة نظيفة"], min_doc_frequency=2)
json.loads(res.to_json())["extracted_stop_words"]  # sorted list
```

## 7. The CLI

The toolkit is fully command-driven; `corpus`, `diff` and `similar` route
through the same one-call surface (zero drift), and `overlap` is new in
1.46.0:

```text
aranorm corpus  -f FILE [--top-n N] [--json]   # corpus statistics
aranorm overlap -f FILE [--json]               # pairwise overlap + distinctiveness
aranorm diff SOURCE TARGET [--files A B] [--json]
aranorm similar [texts...] [-f FILE] [--score KEY] [--matrix]
```

`corpus`/`overlap` read **one document per line** from `--file`. Executed
output on the three-document corpus above:

```console
$ aranorm overlap -f docs.txt
Documents        : 3
Average overlap  : 0.0667
Most similar     : #0 ⬌ #1 : 0.2000
Least similar    : #0 ⬌ #2 : 0.0000
Overlap matrix   :
  0,1 : 0.2000
  0,2 : 0.0000
  1,2 : 0.0000
Distinctiveness  :
  #0: 0.6667 (unique: المدرسة, يكتب)
  #1: 0.6667 (unique: الصف, يقرأ)
  #2: 1.0000 (unique: الجسر, المهندس, يصمم)
```

(`docs.txt` holds one document per line:
`الطالب في المدرسة يكتب` / `الطالب في الصف يقرأ` / `المهندس يصمم الجسر`.)
JSON mode returns the full `to_dict()` payload plus the `texts` array.

## 8. Determinism and complexity

Every function is a pure function of its inputs: same corpus in, same
JSON out, across processes. The statistics path is linear in corpus
size; the pairwise paths (`overlap`, `matrix`) are quadratic in
document count — the tens-to-hundreds-of-documents collections they
target. Pairwise similarity reuses the stop-word-filtered comparator, so
results align with the `similarity` surface (see [Similarity](similarity.md)).

## 9. Where this fits

- Preprocessing corpora for ML: `corpus` for audits, `corpus_stopwords`
  to mint domain stop-word lists, then `normalize` with a
  `custom_stop_words` config (see [Stop Words](stopwords.md)).
- Explaining pipelines: `diff(text, normalize(text).normalized_text)`
  or `diff_from_normalization` (see [Cookbook](cookbook.md)).
- Deduplication and near-duplicate hunting: `matrix` +
  `find_closest_pairs`, or the streaming-friendly `deduplicate` surface.
