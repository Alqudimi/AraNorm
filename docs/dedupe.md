# One-call duplicate detection — `dedupe()`

*Since 1.49.0 — `aranorm.dedupe` re-exports `dedupe`, `DedupeReport`, `DedupeAnalyzer`, `DuplicatePair` and `DedupeCluster` (272 public exports, 65 CLI commands).*

One call that answers the question every RAG ingest, crawl-cleaning and
corpus-curation pipeline asks before it embeds or indexes anything:
**which documents in this collection are duplicates — exact or near — and
which copy should survive?**  The engine reduces every text to canonical
tokens, scores every candidate pair with exact Jaccard similarity over
word shingles (an identical-sequence shortcut, a loss-free length prune,
union-find clustering), and returns pairs, clusters with representatives,
redundancy aggregates and actionable recommendations.  No models, no
network, no randomness — the same corpus produces byte-identical JSON in
every process.

## Contents

- [1. Why a dedupe surface](#1-why-a-dedupe-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Exact vs near and the canonical key](#4-exact-vs-near-and-the-canonical-key)
- [5. Thresholds and shingle size](#5-thresholds-and-shingle-size)
- [6. dedupe() vs deduplicate()](#6-dedupe-vs-deduplicate)
- [7. Validation and empty input](#7-validation-and-empty-input)
- [8. JSON serialization](#8-json-serialization)
- [9. CLI session](#9-cli-session)
- [10. Recipes](#10-recipes)
- [11. Notes for AI agents](#11-notes-for-ai-agents)
- [12. FAQ](#12-faq)

## 1. Why a dedupe surface

Duplicate documents are the quiet killer of every corpus pipeline: they
waste embedding cost, skew retrieval toward repeated content and inflate
quality aggregates.  Before 1.49.0 you could compare two texts
(`compare_texts`), drop near-duplicates while streaming (`deduplicate`),
or inspect a full similarity matrix (`matrix`) — but there was no single
call that took a whole collection and returned a **duplicate verdict**:
every pair at or above a threshold, every cluster with a natural
representative, and concrete cleanup advice.  `dedupe()` is that verdict.

The comparison is **exact, not approximate**: true Jaccard over the same
canonical word shingles the n-gram engine uses, with a loss-free length
prune that only skips pairs which provably cannot reach the threshold —
the reported pairs are identical to a brute-force all-pairs comparison.

## 2. Quick start

```python
from aranorm import dedupe

texts = [
    "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة",
    "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة",
    "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته",
    "احتفلت المدينة بعيدها الوطني بحضور آلاف الزوار وفعاليات ثقافية متنوعة",
]

report = dedupe(texts)
report.texts_count             # 4
report.exact_duplicate_pairs   # 1
report.near_duplicate_pairs    # 0
report.summary()
```

Executed on 1.49.0:

```python
>>> from aranorm import dedupe
>>> texts = [
...     "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة",
...     "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة",
...     "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته",
...     "احتفلت المدينة بعيدها الوطني بحضور آلاف الزوار وفعاليات ثقافية متنوعة",
... ]
>>> report = dedupe(texts)
>>> report.texts_count
4
>>> report.exact_duplicate_pairs
1
>>> report.near_duplicate_pairs
0
>>> [(pair.i, pair.j, pair.kind, pair.score) for pair in report.pairs]
[(0, 1, 'exact', 1.0)]
>>> [(c.representative, c.members, c.size) for c in report.clusters]
[(0, [0, 1], 2)]
>>> (report.duplicate_texts, report.unique_texts)
(2, 2)
>>> report.summary()
'Dedupe: 4 text(s), 1 exact + 0 near duplicate pair(s) at threshold 0.85, 1 cluster(s), 2 redundant text(s).'
```

## 3. Reading the report

`dedupe(texts, *, threshold=0.85, ngram_size=3)` returns a
`DedupeReport` with:

| Field | Meaning |
| --- | --- |
| `texts_count` | Number of texts compared |
| `threshold` | The similarity threshold that decided pair membership |
| `shingle_size` | Word-shingle size *n* used in the comparison |
| `pairs` | Duplicate pairs, best first (`DuplicatePair`: `i`, `j`, `score`, `kind`, `shared_shingles`) |
| `clusters` | Union-find groups sorted by representative (`DedupeCluster`: `representative`, `members`, `size`) |
| `exact_duplicate_pairs` | Pairs scoring 1.0 — identical canonical content |
| `near_duplicate_pairs` | Pairs with `threshold <= score < 1.0` |
| `duplicate_texts` | Texts belonging to a cluster of size >= 2 |
| `unique_texts` | `texts_count - duplicate_texts` |
| `recommendations` | Fixed-order actionable advice |
| `deterministic` | Always `True` — documented contract |

Pair order is canonical (descending score, `(i, j)` ascending ties), so
`pairs[0]` is always the strongest duplicate.  The cluster
`representative` is the smallest member index — the natural "keep this
one" candidate; `members` lists the redundant copies to drop.

```python
>>> report.recommendations
['Remove 1 exact duplicate pair(s) — keep one copy of each identical text.', '1 cluster(s) hold 2 of 4 texts — deduplicate before indexing to save embedding cost and retrieval noise.']
```

## 4. Exact vs near and the canonical key

Every token is reduced to the same canonical key the word-frequency
profiler and the n-gram engine use: diacritics removed, hamza variants
folded (أ إ آ → ا، ؤ → و، ئ → ي), alef normalized, taa-marbuta folded to
heh, punctuation stripped.  Two texts whose canonical token sequences are
identical therefore score **1.0 (`exact`)** even when their surface forms
differ only in vocalization:

```python
>>> from aranorm import dedupe
>>> report = dedupe([
...     "العلم نور والجهل ظلام في المدرسة",
...     "العِلْم نُور والجَهْل ظُلام في المَدرسة",
...     "المدينة احتفلت بعيدها الوطني",
... ])
>>> [(pair.i, pair.j, pair.kind, pair.score) for pair in report.pairs]
[(0, 1, 'exact', 1.0)]
```

Pairs scoring at or above the threshold but below 1.0 are `near` —
re-encodings, reposts and light rewordings.  A single word swapped near
the end of an 18-word document changes only the shingles that word
participates in:

```python
>>> a = "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته إلى المتجر الكبير في وسط المدينة القديمة"
>>> b = "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته إلى المتجر الكبير في وسط المدينة الحديثة"
>>> [(p.i, p.j, p.kind, round(p.score, 4), p.shared_shingles) for p in dedupe([a, b]).pairs]
[(0, 1, 'near', 0.8824, 15)]
```

Clustering is **transitive** through union-find: A~B and B~C land in one
cluster even when A~C scores below the threshold — the whole family is
reported as one deduplication unit with one representative.

## 5. Thresholds and shingle size

- `threshold=0.85` (default) — near-verbatim reposts and scrape
  re-encodings cluster together, genuinely different texts on the same
  topic stay apart.
- `threshold=1.0` — only exact duplicates (the canonical-sequence
  shortcut).  The near pair above is not reported:

```python
>>> dedupe([a, b], threshold=1.0).pairs
[]
```

- Lower it (e.g. `0.7`) to surface heavily reworded variants — the same
  pair still scores 0.8824:

```python
>>> [(p.i, p.j, round(p.score, 4)) for p in dedupe([a, b], threshold=0.7).pairs]
[(0, 1, 0.8824)]
```

- `ngram_size` (default `3`) is the word-shingle length.  Texts with
  fewer canonical tokens than *n* use their whole canonical token
  sequence as a single shingle, so short headlines are still comparable.
  `ngram_size=1` compares canonical word **bags** — word order becomes
  irrelevant and any two texts with the same vocabulary score 1.0:

```python
>>> bag = dedupe(
...     ["العلم نور والجهل ظلام", "نور العلم والجهل ظلام", "المدرسة باب التعليم الكبير"],
...     ngram_size=1,
... )
>>> [(p.i, p.j, p.kind, p.score) for p in bag.pairs]
[(0, 1, 'exact', 1.0)]
```

## 6. dedupe() vs deduplicate()

Both ship with the library and answer different questions:

| | `dedupe()` (1.49.0) | `deduplicate()` (since 1.26.0, `aranorm.similarity`) |
| --- | --- | --- |
| Question | "Which documents are duplicates of which, and how similar?" | "Give me one clean copy of each text" |
| Output | Full report: all pairs, clusters, representatives, counts, recommendations | `DeduplicationResult` with kept texts + dropped records |
| Comparison | Exact Jaccard over canonical word shingles (n-gram level) | Composite similarity over the similarity engine |
| Clustering | Union-find with representatives | Sequential first-occurrence-wins filtering |
| Use it for | Auditing, cluster review, threshold tuning, dashboards | One-shot corpus cleaning before ingestion |

Call `dedupe()` when you need to **see and justify** the duplicates; call
`deduplicate()` when you just need them **gone**.

## 7. Validation and empty input

The contract matches `batch()` and `corpus()`: a single `str` is
rejected (pass a one-element list), non-`str` members raise
`InvalidTextError`, and `threshold` must be inside `(0, 1]`.
An empty iterable is valid and returns an empty report.  Texts with no
canonical tokens (pure punctuation / whitespace) never match anything.

```python
>>> dedupe("نص واحد")
Traceback (most recent call last):
    ...
aranorm.exceptions.errors.InvalidTextError: dedupe() expects an iterable of str documents, got a single str
>>> dedupe(["نص", 42])
Traceback (most recent call last):
    ...
aranorm.exceptions.errors.InvalidTextError: dedupe() expects str documents, got int
>>> dedupe(["نص", "نص آخر"], threshold=1.5)
Traceback (most recent call last):
    ...
aranorm.exceptions.errors.InvalidTextError: dedupe() threshold must be inside (0, 1], got 1.5
>>> empty = dedupe([])
>>> (empty.texts_count, empty.summary(), empty.pairs, empty.clusters, empty.recommendations)
(0, 'Empty corpus.', [], [], [])
>>> punct = dedupe(["نص عربي واضح.", "   !!! ،،،   "])
>>> (punct.pairs, punct.duplicate_texts, punct.unique_texts)
([], 0, 2)
```

## 8. JSON serialization

`DedupeReport.to_dict()` / `to_json()` round-trip cleanly and are stable
across processes:

```python
>>> import json
>>> texts3 = [
...     "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة",
...     "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة",
...     "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته",
... ]
>>> payload = dedupe(texts3).to_dict()
>>> payload["pairs"]
[{'i': 0, 'j': 1, 'score': 1.0, 'kind': 'exact', 'shared_shingles': 11}]
>>> payload["clusters"]
[{'representative': 0, 'members': [0, 1], 'size': 2}]
>>> (payload["exact_duplicate_pairs"], payload["near_duplicate_pairs"], payload["duplicate_texts"], payload["unique_texts"])
(1, 0, 2, 1)
>>> payload["deterministic"]
True
>>> json.loads(dedupe(texts3).to_json()) == dedupe(texts3).to_dict()
True
```

## 9. CLI session

The `dedupe` command reads one document per line (`-f/--file`), with
`--threshold/-t`, `--shingles/-n` and `--json`:

```console
$ cat docs.txt
العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة
العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة
ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته

$ python -m aranorm.cli dedupe -f docs.txt
Documents        : 3
Threshold        : 0.85 (word 3-shingles)
Duplicate pairs  : 1 exact + 0 near
Pairs            :
  #0 <-> #1 : score 1.0000 (exact)
Clusters         :
  keep #0 — members: #0, #1
Redundant texts  : 2 of 3
Recommendations  :
  - Remove 1 exact duplicate pair(s) — keep one copy of each identical text.
  - 1 cluster(s) hold 2 of 3 texts — deduplicate before indexing to save embedding cost and retrieval noise.
Summary          : Dedupe: 3 text(s), 1 exact + 0 near duplicate pair(s) at threshold 0.85, 1 cluster(s), 2 redundant text(s).

$ python -m aranorm.cli dedupe -f docs.txt -t 1.0
Documents        : 3
Threshold        : 1.0 (word 3-shingles)
Duplicate pairs  : 1 exact + 0 near
Pairs            :
  #0 <-> #1 : score 1.0000 (exact)
Clusters         :
  keep #0 — members: #0, #1
Redundant texts  : 2 of 3
Recommendations  :
  - Remove 1 exact duplicate pair(s) — keep one copy of each identical text.
  - 1 cluster(s) hold 2 of 3 texts — deduplicate before indexing to save embedding cost and retrieval noise.
Summary          : Dedupe: 3 text(s), 1 exact + 0 near duplicate pair(s) at threshold 1.0, 1 cluster(s), 2 redundant text(s).
```

Blank lines are skipped; a missing file or an out-of-range threshold
exits 1 with the reason on stderr.  `--json` prints the full report with
a `texts` echo so every session is reproducible:

```console
$ python -m aranorm.cli dedupe -f docs.txt --json | python -c "import json,sys; p=json.load(sys.stdin); print(p['texts_count'], p['pairs'][0]['kind'], p['clusters'][0]['members'])"
3 exact [0, 1]
```

## 10. Recipes

**RAG ingest guard** — dedupe before chunking/embedding so the vector
store holds one copy per document family:

```python
from aranorm import dedupe, chunk

report = dedupe(docs, threshold=0.85)
drop = {m for c in report.clusters for m in c.members} - {c.representative for c in report.clusters}
clean_docs = [d for i, d in enumerate(docs) if i not in drop]
chunks = [chunk(d) for d in clean_docs]
```

**Crawl re-encoding sweep** — scraped pages re-encoded through different
sites fold to the same canonical sequence; hunt only true copies with
`threshold=1.0`, then a second pass at `0.85` for near-verbatim reposts.

**Dashboard / audit** — `pairs[0]` is always the strongest duplicate;
feed `report.to_dict()` straight into JSON tooling.  The
`deterministic: true` flag means the same corpus always renders the same
dashboard.

## 11. Notes for AI agents

- One call answers the whole duplicate question: `dedupe(texts)` — no
  matrix to interpret, no clustering to build.
- `report.clusters[0].representative` is the index to keep; the other
  members are the redundant copies.
- `kind` distinguishes `exact` (identical canonical sequences — safe to
  auto-drop) from `near` (review before merging).
- Scores are exact rational Jaccard values, not model outputs — identical
  inputs always give identical scores in every process.
- `capabilities` (CLI or `aranorm.capabilities`) exposes a `dedupe`
  section with defaults (`threshold 0.85`, `ngram_size 3`) for
  machine discovery.
- Empty input is a valid empty report, not an error — check
  `texts_count == 0` before reporting "no duplicates".

## 12. FAQ

**Why is a vocalized copy "exact"?**  The canonical key folds diacritics
and hamza variants, so `العِلْم` and `العلم` are one token — a
vocalization-only difference carries no content, and the report says so
honestly with `kind: exact`.

**Is the score an approximation (MinHash/simhash)?**  No — exact Jaccard
over the shingle sets.  The length prune only skips pairs whose sets
provably cannot reach the threshold (`min/max < threshold`), so results
equal brute force.

**Why did two long documents on the same topic score below the
threshold?**  Topic similarity is not lexical identity.  Raise coverage
by lowering `threshold` (e.g. 0.7) or switch to `compare_texts()` /
`matrix()` for graded similarity.

**Can I dedupe a 100k-document crawl?**  Yes — the exact shortcut +
loss-free length pruning keep the comparison cheap on skewed corpora;
pair scoring itself is exact.  For very large corpora, chunk the run by
batch (the CLI reads one document per line, so stream lines through it).

**Does it work on Arabizi or Latin text?**  Canonical keys fold Arabic
orthography; Latin-script Arabizi documents are compared the same way
(word shingles over the tokenized text), so exact copies still match.
