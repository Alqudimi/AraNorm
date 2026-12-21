# One-call corpus clustering — `cluster()`

*Since 1.51.0 — `aranorm.cluster` re-exports `cluster`, `ClusterReport`, `ClusterAnalyzer`, `ClusterLink` and `TextCluster` (281 public exports, 67 CLI commands).*

One call that answers the question every corpus-organization, topic-routing
and RAG-curation pipeline asks after deduplication: **which distinct
groups does this collection fall into?**  The engine reduces every text
to its canonical content-word set (stop words dropped, the definite
article and attached prepositions folded off the vocabulary view), scores
every pair with exact Jaccard similarity between those word sets, and
groups the hits with a union-find into a **full partition** — every text
assigned, singletons included and honestly reported.  No models, no
network, no randomness — the same corpus produces byte-identical JSON in
every process.

## Contents

- [1. Why a clustering surface](#1-why-a-clustering-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. The vocabulary view](#4-the-vocabulary-view)
- [5. Thresholds and the singleton contract](#5-thresholds-and-the-singleton-contract)
- [6. cluster() vs dedupe() vs search()](#6-cluster-vs-dedupe-vs-search)
- [7. Validation and empty input](#7-validation-and-empty-input)
- [8. JSON serialization](#8-json-serialization)
- [9. CLI session](#9-cli-session)
- [10. Recipes](#10-recipes)
- [11. Notes for AI agents](#11-notes-for-ai-agents)
- [12. FAQ](#12-faq)

## 1. Why a clustering surface

After you dedupe a collection you know which copies to drop — but you
still do not know how the surviving documents **relate**.  Before 1.51.0
you could grade two texts (`compare_texts`), inspect a full similarity
matrix (`matrix`), or rank a corpus against one query (`search`) — but
there was no single call that took a whole collection and returned a
**partition**: every group with its member indices, its most
characteristic shared terms, a short label you can show a user, and
concrete routing advice.  `cluster()` is that partition.

The grouping is **lexical and exact, not semantic**: two texts group
together when they share enough of their content vocabulary.  That is a
feature, not a limitation — every decision is a transparent Jaccard
number you can recompute by hand, and the same corpus always produces
the same groups.

## 2. Quick start

```python
from aranorm import cluster

texts = [
    "فاز الفريق بالمباراة النهائية بعد هدف رائع في الشوط الأخير",
    "سجل الفريق هدفاً ثم حسم المباراة النهائية بالفوز المستحق",
    "ارتفعت أسعار النفط في الأسواق العالمية هذا الأسبوع بشكل ملحوظ",
    "شهدت أسواق النفط ارتفاعاً في الأسعار خلال هذا الأسبوع",
]
report = cluster(texts)
report.clusters_count          # 2
[(c.members, c.size) for c in report.clusters]
# [([0, 1], 2), ([2, 3], 2)]
[c.label for c in report.clusters]
# ['فريق, مباراه, نهاييه', 'اسبوع, اسعار, اسواق, نفط']
report.summary()
# 'Cluster: 4 text(s) into 2 group(s) at threshold 0.2 — 4 grouped + 0 singleton(s), largest 2.'
```

Two sports texts and two oil-market texts, every sentence different —
and the partition finds both groups in one call, with the shared
vocabulary as the label.

## 3. Reading the report

`cluster(texts)` returns a `ClusterReport`:

| Field | Meaning |
| --- | --- |
| `clusters` | The full partition, best-organized first (descending size, ascending representative ties). Singletons included. |
| `clusters[i].members` | Indices into the input, sorted ascending — `representative` first. |
| `clusters[i].terms` | Up to five characteristic canonical terms. Multi-member clusters: terms present in **every** member, ranked by total frequency, alphabetical ties. Singletons: the text's own top terms. |
| `clusters[i].label` | `", ".join(terms)` — empty string for texts with no content words. |
| `links` | Every above-threshold pair, best first (`score` descending, `(i, j)` ascending ties) with the sorted `shared_terms`. |
| `clustered_texts` / `singleton_texts` | How many texts found partners vs. stand alone. |
| `largest_cluster_size` | Size of the biggest group (`0` for an empty corpus). |
| `recommendations` | Fixed-order, actionable advice. |
| `deterministic` | Always `True` — documented contract for agents and CI. |

```python
report.links[0].score, report.links[0].shared_terms
# (0.4444..., ['اسبوع', 'اسعار', 'اسواق', 'نفط'])
report.links[1].score, report.links[1].shared_terms
# (0.2307..., ['فريق', 'مباراه', 'نهاييه'])
```

The oil pair shares a larger fraction of its vocabulary than the sports
pair — both clear the default threshold `0.2`, and the links list is
exactly the evidence behind each group.

## 4. The vocabulary view

The engine compares **content vocabularies**, and three rules make that
view honest:

1. **Shared canonical key** — diacritics removed, hamza variants folded,
   alef normalized, taa-marbuta folded, punctuation stripped; the same
   key `dedupe()`, `search()` and the n-gram engine use.  `العِلْم` and
   `العلم` are one entry.
2. **Stop words dropped by default** — pronouns, prepositions, particles
   and relatives come from the same registry the search engine consults,
   so similarity measures content, not function-word noise.  Pass
   `keep_stopwords=True` to compare raw bags (stricter: function words
   dilute the shared fraction).
3. **Definite-article prefixes folded** — `وال فال بال كال لل ال` are
   stripped repeatedly from the vocabulary view (never bare
   single-letter prefixes), so `بالمباراة` and `المباراة` are one entry
   while `فريق` and `هدف` keep their identity.

```python
from aranorm.analysis.cluster_analyzer import ClusterAnalyzer

analyzer = ClusterAnalyzer()
analyzer._vocab_key("بالمباراة")   # 'مباراة'
analyzer._vocab_key("الأسعار")     # 'أسعار'
analyzer._vocab_key("فريق")        # 'فريق'
analyzer._vocab_key("هدف")         # 'هدف'
```

## 5. Thresholds and the singleton contract

`threshold` (default `0.2`) is the Jaccard similarity a pair needs to
link.  Raise it toward `1.0` to group only near-identical vocabularies;
lower it to merge loosely related texts.

```python
cluster(texts, threshold=1.0).singleton_texts   # 4 — nothing links
cluster(texts, keep_stopwords=True).clusters_count  # 3 — sports pair breaks
```

The **singleton contract**: every text is assigned.  A text that links
to nothing is reported as its own one-member cluster — with its own top
terms as the label — never dropped, never an error.  Texts with no
canonical content words at all (pure punctuation, all-stop-word lines)
become singletons with an **empty label**.  Singletons are valid groups:
a corpus of ten unrelated sentences is ten honest clusters.

## 6. cluster() vs dedupe() vs search()

| Call | Question | Method | Groups singletons? |
| --- | --- | --- | --- |
| `dedupe(texts)` | Which documents are copies? | Jaccard over ordered word shingles, threshold 0.85 | No — only size ≥ 2 clusters reported |
| `search(texts, query)` | Which documents answer this query? | Okapi BM25 over canonical tokens | — ranking, not grouping |
| `cluster(texts)` | Which groups does the collection fall into? | Jaccard over unordered content-word sets, threshold 0.2 | **Yes — full partition** |

Pipeline order: `dedupe` first (drop copies), then `cluster` (organize
what survived), then `search` per cluster (retrieve within a theme).

## 7. Validation and empty input

```python
cluster([]).summary()          # 'Empty corpus.'
cluster("نص واحد")             # InvalidTextError — pass a list
cluster(["نص", 42])            # InvalidTextError — non-str member
cluster(["نص", "نص"], threshold=0)     # InvalidTextError — (0, 1] only
cluster(["نص", "نص"], threshold=1.0)   # valid — nothing links
```

The contract matches `dedupe()` / `batch()`: a bare `str` is rejected
(pass a one-element list), non-`str` members raise
`InvalidTextError`, and `threshold` must be inside `(0, 1]`.

## 8. JSON serialization

`to_dict()` returns plain JSON-serializable data; `to_json()` is
byte-identical across processes (locked by tests under three
`PYTHONHASHSEED` values).

```python
payload = report.to_dict()
payload["clusters"][0]
# {'representative': 0, 'members': [0, 1], 'size': 2,
#  'terms': ['فريق', 'مباراه', 'نهاييه'], 'label': 'فريق, مباراه, نهاييه'}
payload["links"][0]
# {'i': 2, 'j': 3, 'score': 0.4444..., 'shared_terms': ['اسبوع', 'اسعار', 'اسواق', 'نفط']}
```

## 9. CLI session

```console
$ cat docs.txt
فاز الفريق بالمباراة النهائية بعد هدف رائع في الشوط الأخير
سجل الفريق هدفاً ثم حسم المباراة النهائية بالفوز المستحق
ارتفعت أسعار النفط في الأسواق العالمية هذا الأسبوع بشكل ملحوظ
شهدت أسواق النفط ارتفاعاً في الأسعار خلال هذا الأسبوع

$ aranorm cluster -f docs.txt
Documents        : 4
Threshold        : 0.2
Clusters         : 2 (4 grouped + 0 singleton(s), largest 2)
Links            :
  #2 <-> #3 : score 0.4444
  #0 <-> #1 : score 0.2308
Groups           :
  keep #0 — members: #0, #1 — فريق, مباراه, نهاييه
  keep #2 — members: #2, #3 — اسبوع, اسعار, اسواق, نفط
Recommendations  :
  - 2 multi-member cluster(s) cover 4 of 4 text(s) — route or index them by cluster for coherent retrieval.
  - Largest cluster (#2, 2 texts) is about: اسبوع, اسعار, اسواق, نفط.
Summary          : Cluster: 4 text(s) into 2 group(s) at threshold 0.2 — 4 grouped + 0 singleton(s), largest 2.

$ aranorm cluster -f docs.txt --json     # report + texts echo, CI-friendly
```

## 10. Recipes

**Theme-routed RAG** — dedupe, cluster, then search inside the winning
cluster:

```python
from aranorm import dedupe, cluster, search

report = dedupe(docs, threshold=0.85)
drop = {m for c in report.clusters for m in c.members} - {c.representative for c in report.clusters}
clean = [d for i, d in enumerate(docs) if i not in drop]

groups = cluster(clean)
biggest = max(groups.clusters, key=lambda c: (c.size, -c.representative))
subset = [clean[i] for i in biggest.members]
hits = search(subset, query, top_n=3)
```

**Topic routing** — `clusters[i].label` is a ready-made route name; feed
`label` + `members` into a queue so each theme is processed together.

**Crawl curation** — cluster a scraped collection; `singleton_texts`
tells you how much of the crawl is unique material worth indexing.

**Dashboard** — `report.to_dict()` renders directly; the
`deterministic: true` flag means the same corpus always renders the same
dashboard.

## 11. Notes for AI agents

- One call answers the whole grouping question: `cluster(texts)` — no
  matrix to interpret, no clustering algorithm to pick.
- `report.clusters[0]` is the largest group; `members` are indices into
  the input, `label` is a short human-readable name.
- `links` carries the evidence (pair + Jaccard score + shared terms);
  cite a link when explaining why two texts grouped.
- Singletons are valid outcomes, not failures — check
  `singleton_texts`, not "errors".
- Scores are exact rational Jaccard values — identical inputs always
  give identical outputs in every process.
- `capabilities` (CLI or `aranorm.capabilities`) exposes a `cluster`
  section with defaults (`threshold 0.2`, `keep_stopwords False`) for
  machine discovery.
- Empty input is a valid empty report — check `texts_count == 0` before
  reporting "no groups".

## 12. FAQ

**Is this semantic clustering (embeddings)?**  No — exact Jaccard over
canonical content-word sets.  Two texts about the same subject in
completely different words may stay apart; that limitation is the price
of full determinism and zero model dependencies.  Use `matrix()` or
`compare_texts()` for graded similarity between known pairs.

**Why did two same-topic texts not group?**  With default `0.2` they
share less than a fifth of their content vocabulary.  Lower the
threshold, or check `links` first — it shows every pair that came close.

**Why did an unrelated pair group?**  Lower the threshold too far and
two texts sharing two frequent content words can clear it.  Raise
`threshold` (try `0.3`) and inspect `links[0].shared_terms` to judge.

**Does word order matter?**  No — the comparison is over unordered word
sets (`القمر يضيء في السماء ليلاً` and `القمر يضيء ليلاً في السماء` are
one cluster), which is exactly the difference from the order-sensitive
duplicate detector.

**Can I cluster 100k documents?**  Pair scoring is O(n²) — fine to
thousands.  For very large crawls, chunk the run (the CLI reads one
document per line, so stream lines through it) or pre-group by a cheap
key (e.g. top term) before clustering.

**Does it work on Arabizi or Latin text?**  Yes — the same tokenizer and
Jaccard apply; the Arabic-specific folds simply never fire.  Latin-script
documents cluster by their shared vocabulary the same way.
