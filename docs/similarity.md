# One-call comparison — `similarity()`, `compare_texts()`, `most_similar()`, `deduplicate()`

**AraNorm v1.27.0** · `similarity()` · `compare_texts()` · `most_similar()` · `deduplicate()` · CLI `aranorm compare` / `aranorm similar`

The second most common operation in Arabic text processing is another
simple question: *"how similar are these two texts?"* — followed closely
by *"which candidate is closest to this one?"* and *"clean the duplicates
out of this corpus"*. Until 1.26.0 answering any of them required
discovering the `TextComparator` engine class, constructing it and
calling methods on it. The one-call comparison surface collapses each
question into a single function call that any developer (and any AI
assistant) would guess first, while delegating to the exact same engine
the `compare` / `similar` CLI commands use.

> **130 named public exports** · same engine, fewer steps · parity
> contract locked against `TextComparator` · shared comparator makes
> every call ≈ 0.1 ms · first-occurrence deduplication with full records

---

## Contents

1. [Why a one-call surface](#1-why-a-one-call-surface)
2. [Quick start](#2-quick-start)
3. [The verdict bands](#3-the-verdict-bands)
4. [The detailed result: `compare_texts()`](#4-the-detailed-result-compare_texts)
5. [Ranking: `most_similar()`](#5-ranking-most_similar)
6. [Corpus cleaning: `deduplicate()`](#6-corpus-cleaning-deduplicate)
7. [Scoring model and known semantics](#7-scoring-model-and-known-semantics)
8. [Guarantees and parity](#8-guarantees-and-parity)
9. [Performance](#9-performance)
10. [Errors you can get](#10-errors-you-can-get)
11. [For AI agents](#11-for-ai-agents)
12. [FAQ](#12-faq)

---

## 1. Why a one-call surface

- **The obvious guess must work.** Asked "how similar are these two
  Arabic texts?", any developer (and any AI assistant) writes
  `aranorm.similarity(a, b)`. From 1.26.0 that is the real API —
  before, the name existed nowhere in the public surface even though
  the engine and two CLI commands did.
- **One import, no construction.** `from aranorm import similarity` is
  the entire ceremony — no comparator object, no stop-words config.
- **Full power on demand.** `compare_texts()` returns the complete
  `SimilarityResult` (five metrics, shared/unique tokens, verdict);
  `most_similar()` and `deduplicate()` cover the two follow-up
  operations people always need next.
- **Escape hatch preserved.** The engine classes stay exactly where
  they were: `TextComparator` (pairs, batches, ranking, duplicates),
  `TextSimilarityMatrix` (pairwise matrices over collections).

## 2. Quick start

```python
from aranorm import similarity, compare_texts, most_similar, deduplicate

similarity("أنا سعيد اليوم", "أنا فرحان اليوم")
# 0.1

similarity("ذهب أحمد إلى السوق", "ذهب أحمد إلى السوق صباحاً")
# 0.6635

similarity("الطقس جميل اليوم", "الطقس جميل اليوم")
# 1.0
```

Every number above is a real executed output (1.26.0), locked by
`tests/test_similarity_surface.py`.

The same two texts in one line each:

```python
from aranorm import compare_texts

result = compare_texts("أنا سعيد اليوم", "أنا فرحان اليوم")
result.verdict
# 'different'
sorted(result.shared_tokens)
# ['أنا', 'اليوم']
```

## 3. The verdict bands

`overall_similarity` maps to five human-readable bands
(`SimilarityResult.verdict`). Real executed pairs at every band:

| Band | Score range | Real executed pair | Score |
| --- | --- | --- | --- |
| `identical` | ≥ 0.95 | `"الطقس جميل اليوم"` vs `"الطقس جميل اليوم جداً"` | 0.95 |
| `very_similar` | ≥ 0.75 | `"العلم نور والعمل رفعة"` vs `"العلم نور والعمل رفعة كبيرة"` | 0.818 |
| `similar` | ≥ 0.50 | `"ذهب أحمد إلى السوق"` vs `"ذهب أحمد إلى السوق صباحاً"` | 0.6635 |
| `somewhat_similar` | ≥ 0.25 | `"الطقس جميل اليوم"` vs `"الجو جميل اليوم"` | 0.45 |
| `different` | < 0.25 | `"أنا سعيد اليوم"` vs `"أنا فرحان اليوم"` | 0.1 |

Note how the composite score rewards **content-word** overlap: the first
pair differs only by the content word `جداً` (0.95) while
`"الطقس جميل اليوم"` vs `"الجو لطيف اليوم"` shares only the stop word
`اليوم` and scores 0.04.

## 4. The detailed result: `compare_texts()`

`compare_texts()` returns the exact `SimilarityResult` the engine
returns — five metrics, token sets, the composite score and verdict.
Real executed output:

```python
from aranorm import compare_texts

compare_texts("أنا سعيد اليوم", "أنا فرحان اليوم").to_dict()
# {
#   "jaccard_similarity": 0.5,
#   "cosine_similarity": 0.6667,
#   "content_jaccard": 0.0,
#   "content_cosine": 0.0,
#   "stop_word_overlap": 1.0,
#   "overall_similarity": 0.1,
#   "verdict": "different",
#   "token_count_a": 3,
#   "token_count_b": 3,
#   "shared_tokens": ["اليوم", "أنا"],
#   "shared_content_words": [],
#   "unique_to_a": ["سعيد"],
#   "unique_to_b": ["فرحان"],
# }
```

Reading it: the raw token overlap is high because both sentences share
the stop words `أنا` and `اليوم`; the **content** metrics (`سعيد` vs
`فرحان` — "happy" vs its dialectal synonym) are 0.0, and the composite
score follows the content. That is the intended behaviour — two texts
can share most of their *function* words and still mean different
things.

## 5. Ranking: `most_similar()`

"Which of these is closest to my query?" in one call. Returns
`SimilarityMatch(text, similarity, verdict, result)` objects sorted by
descending similarity; ties keep candidate order:

```python
from aranorm import most_similar

matches = most_similar(
    "الطقس جميل اليوم",
    ["الجو جميل اليوم", "ذهبت إلى السوق صباحاً", "الطقس سيء جداً"],
)
[(m.text, m.similarity, m.verdict) for m in matches]
# [('الجو جميل اليوم', 0.45, 'somewhat_similar'),
#  ('الطقس سيء جداً', 0.39, 'somewhat_similar'),
#  ('ذهبت إلى السوق صباحاً', 0.0, 'different')]

matches[0].to_dict()
# {'text': 'الجو جميل اليوم', 'similarity': 0.45, 'verdict': 'somewhat_similar'}
```

`top_n` caps the list: `top_n=1` returns only the best match, `top_n=0`
returns `[]`, and negative or non-integer values raise `ValueError`.

```python
most_similar("الطقس جميل اليوم", ["الجو جميل اليوم", "الطقس سيء جداً"], top_n=1)
# [SimilarityMatch(text='الجو جميل اليوم', similarity=0.45, ...)]
```

## 6. Corpus cleaning: `deduplicate()`

First-occurrence-wins deduplication for FAQ lists, scraped pages,
training corpora. Real executed pass over a five-text corpus:

```python
from aranorm import deduplicate

corpus = [
    "أهلاً وسهلاً بكم في الموقع",     # 0 — kept
    "أهلاً وسهلاً بكم في الموقع!",   # 1 — exact duplicate of 0
    "الطقس جميل اليوم",               # 2 — kept
    "الطقس جميل اليوم جداً",          # 3 — 0.95 vs 2 → duplicate
    "ذهب أحمد إلى السوق",             # 4 — kept
]

result = deduplicate(corpus)
result.kept_indices
# [0, 2, 4]
result.duplicate_count
# 2
[(r.index, r.duplicate_of, r.similarity, r.verdict) for r in result.duplicates]
# [(1, 0, 1.0, 'identical'), (3, 2, 0.95, 'identical')]
```

Two properties worth knowing:

- **Exact string equality always duplicates** — a repeated line is a
  repeated line, even when it contains nothing but stop words (where the
  engine's composite score would be 0.5). The fast path also means
  duplicate-heavy corpora skip most engine work.
- **Near-duplicates are caught at the threshold** (default `0.85`; pass
  `threshold=` to tune; `threshold=1.0` keeps everything that is not a
  perfect score match).

The result serializes cleanly:

```python
result.to_dict()
# {
#   "kept": ["أهلاً وسهلاً بكم في الموقع", "الطقس جميل اليوم", "ذهب أحمد إلى السوق"],
#   "kept_indices": [0, 2, 4],
#   "duplicates": [
#     {"index": 1, "duplicate_of": 0, "similarity": 1.0, "verdict": "identical"},
#     {"index": 3, "duplicate_of": 2, "similarity": 0.95, "verdict": "identical"},
#   ],
#   "duplicate_count": 2,
#   "threshold": 0.85,
#   "input_count": 5,
# }
```

## 7. Scoring model and known semantics

The composite score is

```
overall_similarity = content_cosine × 0.5 + content_jaccard × 0.3
                     + jaccard_similarity × 0.2
```

computed over whitespace tokens after punctuation stripping; the
"content" components exclude stop words (universal list, fillers
included). Two semantics we state openly rather than hide:

- **Two empty strings score 0.5, not 1.0.** With no content words, the
  content-cosine component is 0.0 (`0 × 0.5 + 1.0 × 0.3 + 1.0 × 0.2`).
  The same applies to two identical strings made entirely of stop words
  (`similarity("من في من", "من في من") == 0.5`).
- **Any content-bearing sentence is reflexive**: `similarity(text,
  text) == 1.0` — all four components are 1.0.

If you need different weights or a different stop-words list, the
engine accepts them: construct `TextComparator(config=StopWordsConfig(...))`
and call `.compare()` — the one-call surface always uses the library
defaults.

## 8. Guarantees and parity

All locked by `tests/test_similarity_surface.py` (52 tests):

1. **Parity contract.** `similarity(a, b) ==
   TextComparator().compare(a, b).overall_similarity` — asserted
   unconditionally, including over 30 randomized text pairs with a fixed
   seed.
2. **Object fidelity.** `compare_texts(a, b)` equals the engine's
   `SimilarityResult` object for the same pair.
3. **Ranking fidelity.** `most_similar()` returns exactly
   `TextComparator.rank_by_similarity()` order and scores.
4. **First occurrence wins.** Every `deduplicate().kept_indices` list is
   strictly increasing, every dropped text has an earlier `duplicate_of`,
   and every kept-vs-dropped pair either matches exactly or scores at
   least the threshold.
5. **Validation.** `InvalidTextError` for any non-`str` text,
   `TypeError` for a single string passed as an iterable,
   `ValueError` for out-of-range thresholds and bad `top_n` values.

## 9. Performance

Measured on this machine (1.26.0), 500 short pairs:

| Pattern | Cost |
| --- | --- |
| `similarity(a, b)` per call | ≈ 0.11 ms after the first call |
| first call (builds the shared comparator) | ≈ 8 ms, once per process |
| `most_similar` over 50 candidates | ≈ 5.5 ms |
| `deduplicate`, 600 texts / 300 unique | ≈ 1.9 s |

The four functions share **one lazily built module-level comparator**.
`TextComparator.compare` only reads engine state, so one instance serves
every caller (thread-safe by construction) — a fresh comparator costs
≈ 8 ms (stop-word machinery) while a comparison costs ≈ 0.1 ms, so the
shared instance makes every call after the first pure engine work. That
is a measured ≈ 72× hot-path win over constructing per call.

`deduplicate` is O(n²) in **unique** texts by design (each new text is
compared against every kept one); for corpora in the tens of thousands,
pre-group with `normalize(text)` as a hashing key first (exact variants
collapse), then run `deduplicate` on what remains.

## 10. Errors you can get

```python
from aranorm import similarity, compare_texts, most_similar, deduplicate

similarity(123, "نص")
# InvalidTextError: text_a must be a str, got int

compare_texts("نص", None)
# InvalidTextError: text_b must be a str, got NoneType

most_similar("سؤال", "سلسلة واحدة مباشرة")
# TypeError: candidates must be an iterable of strings, not a single string

most_similar("سؤال", ["نص"], top_n=-1)
# ValueError: top_n must be a non-negative integer or None

deduplicate(["نص"], threshold=1.5)
# ValueError: threshold must be a number between 0 and 1

deduplicate(["ok", 42])
# InvalidTextError: texts[1] must be a str, got int
```

## 11. For AI agents

When a user asks *"how similar are these two Arabic texts?"*, *"are
these two sentences duplicates?"*, *"find the closest match"*, *"clean
duplicate lines from my dataset"*, the shortest correct answers are:

```python
from aranorm import similarity, compare_texts, most_similar, deduplicate
```

Decision table:

| User need | Call |
| --- | --- |
| One similarity number | `similarity(a, b)` |
| Full metrics + verdict + shared tokens | `compare_texts(a, b)` |
| Best match for a query among candidates | `most_similar(query, candidates)` |
| Only the top-k matches | `most_similar(query, candidates, top_n=k)` |
| Remove repeated / near-repeated lines | `deduplicate(lines)` |
| Stricter near-duplicate detection | `deduplicate(lines, threshold=0.6)` |
| Pairwise matrix over a whole collection | `TextSimilarityMatrix().analyze(texts)` |
| Custom stop-word list or weights | `TextComparator(config=StopWordsConfig(...)).compare(a, b)` |

Introspection is machine-readable (executed against 1.26.0):

```python
import aranorm

"similarity" in aranorm.__all__
# True
"deduplicate" in aranorm.__all__
# True
aranorm.capabilities().to_dict()["counts"]
# {'public_exports': 130, 'cli_commands': 53, 'one_shot_analysis_functions': 33,
#  'analysis_toolkit_names': 129, 'pipeline_stages': 6, 'presets': 4, ...}
```

## 12. FAQ

**Is this the same engine as the `compare` CLI command?**
Yes — `_cmd_compare` builds a `TextComparator` and prints
`SimilarityResult` fields; the one-call functions wrap the identical
engine, so CLI and API numbers always agree.

**Why is the score low when the sentences "feel" similar?**
The engine is token-based: `الطقس` and `الجو` ("weather" and "weather-ish
air") share no token. Stem/lemmatize first for root-level matching:
`from aranorm import stem_text` then compare the stemmed forms.

**Does `deduplicate()` preserve order?**
Yes — kept texts come back in first-occurrence order, and
`kept_indices` maps each kept text back to its original position.

**Can I deduplicate after normalization?**
Recommended for scraped data: `deduplicate(normalize(line) for line in
lines)` collapses spelling variants first, so punctuation/hamza variants
become exact duplicates (the fast path) instead of near-duplicates.

**Is the shared comparator safe with threads?**
Yes. `TextComparator.compare` only reads engine state; the lazy
singleton is created once and then never mutated.

**Does this work on Python 3.9?**
Yes — the whole library targets 3.9+; the new surface adds no
dependencies and no 3.10+ APIs.

**Where are the tests?**
`tests/test_similarity_surface.py` — 52 tests covering real outputs,
parity contracts, ranking and dedup semantics, serialization and the
full validation matrix.
