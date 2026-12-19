# One-call n-grams, collocations & concordance — `ngrams()`, `collocations()`, `concordance()`

> **Version: 1.47.0** — the functions documented here shipped in 1.47.0
> and are stable public API. This page contains only values captured from
> real executions against this exact version.

Corpus linguistics has three classical questions about the *phrase structure*
of a text: which phrases recur, which word pairs co-occur more than chance
would predict, and where exactly does a keyword appear in its context.
Before 1.47.0 answering them meant hand-rolling a token counter or reaching
for a heavy NLP framework. Since 1.47.0 they are one call each::

    from aranorm import ngrams, collocations, concordance

    top = ngrams(text, n=2)            # recurring content phrases
    collos = collocations(text)        # significant adjacent pairs (PMI)
    kwic = concordance(text, "الطاقة") # keyword-in-context lines

The surfaces run the exact `NGramAnalyzer` engine the `ngrams`/`collocations`/
`concordance` CLI commands route through — one implementation, every entry
point, no drift. Everything is rule-based and fully deterministic: no models,
no network, no randomness.

## Contents

- [1. Why an n-gram surface](#1-why-an-n-gram-surface)
- [2. Quick start](#2-quick-start)
- [3. The canonical key (why `الطاقه` looks folded)](#3-the-canonical-key)
- [4. `ngrams()` in depth](#4-ngrams-in-depth)
- [5. `collocations()` in depth](#5-collocations-in-depth)
- [6. `concordance()` in depth](#6-concordance-in-depth)
- [7. Validation and empty input](#7-validation-and-empty-input)
- [8. Serialization and the CLI](#8-serialization-and-the-cli)
- [9. Recipes](#9-recipes)
- [10. For AI agents](#10-for-ai-agents)
- [11. FAQ](#11-faq)

## 1. Why an n-gram surface

Recurring phrases and statistically significant word pairs are how you
extract a domain's vocabulary without any training data: "الطاقة الشمسية"
shows up as a top bigram and a top collocation of an energy text before any
model has seen it. KWIC lines are how corpus linguists have always read
concordances — every occurrence of a word with its immediate context, so a
researcher can see *how* a term is being used, not just *that* it is used.

Arabic adds two wrinkles the engine handles for you: attached punctuation
("صاحبه،") must not pollute a phrase, and diacritics/hamza variants
("الطاقة"/"الطاقَة"/"الطاقه") must count as one word. The engine strips
leading/trailing punctuation from every token (pure punctuation tokens are
dropped) and reduces each token to a canonical key before counting.

## 2. Quick start

```python
from aranorm import ngrams, collocations, concordance

text = (
    "تعد الطاقة الشمسية من أهم مصادر الطاقة النظيفة في العالم. "
    "وتنمو مشاريع الطاقة الشمسية بسرعة كبيرة في الدول العربية، "
    "لأن الطاقة الشمسية متوفرة طول العام في تلك الدول. "
    "كما تدعم الحكومات أبحاث الطاقة المتجددة لتقليل الاعتماد على النفط."
)

top = ngrams(text, n=2)
(top.total_tokens, top.total_ngrams, top.unique_ngrams)
# (38, 19, 17)
for e in top.entries[:5]:
    print(e.rank, e.ngram, e.count, round(e.relative_frequency, 6), e.first_positions)
# 1 ['الطاقه', 'الشمسيه'] 3 0.157895 [1, 12, 20]
# 2 ['تعد', 'الطاقه'] 1 0.052632 [0]
# 3 ['اهم', 'مصادر'] 1 0.052632 [4]
# 4 ['مصادر', 'الطاقه'] 1 0.052632 [5]
# 5 ['الطاقه', 'النظيفه'] 1 0.052632 [6]

collos = collocations(text)
collos.pairs[0].pair
# ['الطاقه', 'الشمسيه']
collos.pairs[0].count
# 3
round(collos.pairs[0].pmi, 6)
# 2.721295

kwic = concordance(text, "الطاقة")
kwic.match_count
# 5
kwic.lines[0].left
# ['تعد']
kwic.lines[0].right
# ['الشمسية', 'من', 'أهم', 'مصادر', 'الطاقة']
text[kwic.lines[0].char_offset : kwic.lines[0].char_offset + 6]
# 'الطاقة'
```

## 3. The canonical key

Every token is reduced to the same canonical key the word-frequency profiler
uses: diacritics removal, hamza-variant folding (أ إ آ → ا، ؤ → و، ئ → ي),
alef normalization and taa-marbuta folding (ة → ه). The emitted
`ngram`/`pair`/`matched_keyword` values are the canonical keys:

```python
top.entries[0].ngram
# ['الطاقه', 'الشمسيه']        # الطاقة الشمسية, folded
kwic.matched_keyword
# 'الطاقه'
kwic.lines[0].keyword
# 'الطاقة'                      # matched surface form is kept here
```

This is a counting identity, not a loss: the surface form of every KWIC
keyword match is preserved in `ConcordanceLine.keyword`, and every KWIC
`char_offset` addresses the original text exactly.

## 4. `ngrams()` in depth

```python
ngrams(text, n=2, *, top_n=20, ignore_stopwords=True) -> NGramResult
```

- `n` — window size (1 = unigrams, 2 = bigrams, 3 = trigrams, ...). Must be
  `>= 1`; `n` larger than the token count yields an empty result.
- `top_n` — number of top phrases kept (default 20).
- `ignore_stopwords` — `True` (default) reports an *n*-gram only when
  **every** token in it is a content word. The token sequence stays intact —
  no cross-boundary phrases are fabricated. `False` reports raw *n*-grams.

With the filter on, the energy text keeps 19 of its 37 bigram windows; with
it off, raw bigrams include function-word pairs:

```python
raw = ngrams(text, n=2, ignore_stopwords=False)
(raw.total_ngrams, raw.unique_ngrams)
# (37, 35)
[e.ngram for e in raw.entries[:5]]
# [['الطاقه', 'الشمسيه'], ['تعد', 'الطاقه'], ['الشمسيه', 'من'], ['من', 'اهم'], ['اهم', 'مصادر']]
```

Trigrams and unigrams:

```python
tri = ngrams(text, n=3)
(tri.total_ngrams, tri.unique_ngrams)
# (14, 14)
tri.entries[0].ngram
# ['تعد', 'الطاقه', 'الشمسيه']

uni = ngrams(text, n=1)
[(e.ngram, e.count) for e in uni.entries[:5]]
# [(['الطاقه'], 5), (['الشمسيه'], 3), (['الدول'], 2), (['تعد'], 1), (['اهم'], 1)]
```

`NGramEntry` fields: `ngram` (canonical-key list), `count`, `rank`,
`relative_frequency` (share of kept windows, rounded to 6 decimals in
`to_dict`) and `first_positions` (up to 3 token-index positions of the
phrase, in text order).

## 5. `collocations()` in depth

```python
collocations(text, *, top_n=10, min_count=2, exclude_stopwords=True) -> CollocationResult
```

A pair is kept when it occurs at least `min_count` times (default 2 — a
pair seen once is noise, not a collocation) and, with `exclude_stopwords`
on (default), when it does not contain a stop-word token. PMI is the
natural-log pointwise mutual information `log(p(pair) / (p(w1) * p(w2)))`;
ranking is PMI descending, ties broken by count descending, then first
occurrence.

```python
collos = collocations(text)
(collos.total_tokens, collos.total_pairs, collos.unique_pairs)
# (38, 19, 17)
[(p.pair, p.count, round(p.pmi, 6)) for p in collos.pairs[:3]]
# [(['الطاقه', 'الشمسيه'], 3, 2.721295)]
```

`min_count=1` surfaces the adjacent content pairs of a short text (all with
count 1, ranked by PMI):

```python
loose = collocations(text, min_count=1)
[(p.pair, p.count, round(p.pmi, 6)) for p in loose.pairs[:5]]
# [(['اهم', 'مصادر'], 1, 4.330733), (['وتنمو', 'مشاريع'], 1, 4.330733),
#  (['بسرعه', 'كبيره'], 1, 4.330733), (['متوفره', 'طول'], 1, 4.330733),
#  (['تدعم', 'الحكومات'], 1, 4.330733)]
```

With `exclude_stopwords=False`, function-word pairs enter the candidate
pool too:

```python
rawpairs = collocations(text, min_count=1, exclude_stopwords=False)
[p.pair for p in rawpairs.pairs[:4]]
# [['من', 'اهم'], ['اهم', 'مصادر'], ['العالم', 'وتنمو'], ['وتنمو', 'مشاريع']]
```

## 6. `concordance()` in depth

```python
concordance(text, keyword, *, width=5, max_lines=20) -> ConcordanceResult
```

- Matching is whole-word on the canonical key: `العِلْم` finds `العلم`;
  it does **not** match inside longer words (`علماء` is a different word —
  no stemming).
- `width` — context words kept on each side (default 5).
- `max_lines` — maximum lines returned, in text order (default 20).
  `match_count` still reports the full number of occurrences.

```python
kwic = concordance(text, "الشمسية", width=2)
kwic.match_count
# 3
for ln in kwic.lines:
    print(ln.left, "|", ln.keyword, "|", ln.right, "@", ln.char_offset)
# ['تعد', 'الطاقة'] | الشمسية | ['من', 'أهم'] @ 11
# ['مشاريع', 'الطاقة'] | الشمسية | ['بسرعة', 'كبيرة'] @ 78
# ['لأن', 'الطاقة'] | الشمسية | ['متوفرة', 'طول'] @ 127
```

Every `char_offset` addresses the original text:

```python
for ln in kwic.lines:
    text[ln.char_offset : ln.char_offset + len("الشمسية")] == "الشمسية"
# True, True, True
```

Whole-word semantics:

```python
conc = concordance("العلم نور وعلماء العلم يجتهدون", "العلم")
conc.match_count
# 2
```

Diacritics-insensitive search:

```python
sci = "العلم يبني صاحبه، والعمل يرفع صاحبه. العلم نور والعمل حياة."
kd = concordance(sci, "العِلْم")
kd.match_count
# 2
kd.matched_keyword
# 'العلم'
```

A keyword that does not occur is a valid zero-result, not an error:

```python
nf = concordance(text, "الكمبيوتر")
(nf.match_count, nf.total_occurrences, nf.total_tokens)
# (0, 0, 38)
```

## 7. Validation and empty input

Non-`str` input raises `InvalidTextError`; `n < 1` raises `ValueError`
(same contract as `chunk()`). Empty text is valid:

```python
from aranorm import ngrams, collocations, concordance
ngrams("").total_tokens
# 0
collocations("").total_pairs
# 0
concordance("", "الطاقة").match_count
# 0
```

## 8. Serialization and the CLI

All three results carry `to_dict()` / `to_json()` with the exact keys the
CLI `--json` output emits:

```python
import json
from aranorm import ngrams, collocations, concordance

top = ngrams(text, n=2)
json.dumps(top.entries[0].to_dict(), ensure_ascii=False)
# {"ngram": ["الطاقه", "الشمسيه"], "count": 3, "rank": 1,
#  "relative_frequency": 0.157895, "first_positions": [1, 12, 20]}

json.dumps(collos.pairs[0].to_dict(), ensure_ascii=False)
# {"pair": ["الطاقه", "الشمسيه"], "count": 3, "pmi": 2.721295, "rank": 1}

json.dumps(kwic.lines[0].to_dict(), ensure_ascii=False)
# {"keyword": "الطاقة", "left": ["تعد"], "right": ["الشمسية", "من", "أهم", "مصادر", "الطاقة"],
#  "token_index": 1, "char_offset": 4}
```

Three new CLI commands (60 → 63), routing through the same surfaces:

```console
$ aranorm ngrams "تعد الطاقة الشمسية من أهم مصادر الطاقة النظيفة. وتنمو مشاريع الطاقة الشمسية بسرعة. لأن الطاقة الشمسية متوفرة طول العام."
Tokens           : 19
N-grams kept     : 13
Unique n-grams   : 11
Stop-word filter : on

Top n-grams:
  #1   الطاقه الشمسيه               x3    (23.08%)
  #2   تعد الطاقه                   x1    (7.69%)
  ...

$ aranorm collocations --file news.txt --top-n 10
$ aranorm concordance "نص عربي فيه الطاقة عدة مرات" الطاقة --width 2
  @N      … تعد ⟦الطاقة⟧ الشمسية …
```

Flags: `ngrams --n N --top-n N --raw` (raw = keep stop-word windows),
`collocations --min-count N --keep-stopwords`, `concordance --width N
--max-lines N`, and `--json` on all three.

## 9. Recipes

**Domain vocabulary from a document collection.**

```python
from aranorm import ngrams

phrases = ngrams(" ".join(docs), n=2, top_n=50)
for entry in phrases.entries:
    if entry.count >= 3:
        print(" ".join(entry.ngram), entry.count)
```

**Collocations as glossary seeds.**

```python
from aranorm import collocations

collos = collocations(text, top_n=30)
glossary = [" ".join(p.pair) for p in collos.pairs if p.count >= 3]
```

**KWIC report for terminology review.**

```python
from aranorm import concordance

kwic = concordance(report, "الذكاء الاصطناعي".split()[0], width=6, max_lines=100)
for ln in kwic.lines:
    print(f"@{ln.char_offset}", " ".join(ln.left), "⟦" + ln.keyword + "⟧", " ".join(ln.right))
```

**Feed the CLI from a file and get JSON back.**

```python
import subprocess, json
out = subprocess.run(
    ["aranorm", "collocations", "--file", "corpus.txt", "--json"],
    capture_output=True, text=True, check=True,
).stdout
payload = json.loads(out)
payload["pairs"][0]["pair"]
# ['الطاقه', 'الشمسيه']  (for an energy corpus)
```

## 10. For AI agents

- The three functions are importable from the package root:
  `from aranorm import ngrams, collocations, concordance`.
- `ngrams(text, n=2)` answers "which phrases recur?" — read
  `result.entries[i].ngram` (list of canonical-key words) and `.count`.
- `collocations(text)` answers "which word pairs co-occur significantly?" —
  read `result.pairs[i].pair` / `.count` / `.pmi`. Use `min_count=2` (the
  default) for real collocations; `min_count=1` enumerates adjacent pairs.
- `concordance(text, word)` answers "where does this word appear and in
  what context?" — read `result.lines[i].left/right/char_offset`; every
  offset is a verbatim `text[offset:...]` address.
- Matching is diacritics-insensitive and hamza-insensitive; it is NOT
  morphological — `علماء` is not a match for `العلم`.
- Deterministic: same input → same output, safe to snapshot in tests.
- Empty text / absent keyword are valid zero results, not exceptions.

## 11. FAQ

**Why do the emitted words look "folded" (الطاقه, الشمسيه)?**
Canonical keys: diacritics removed, hamza variants folded, taa-marbuta →
heh. One spelling per word, exactly like the word-frequency profiler.
KWIC keyword surface forms are preserved per line.

**Why is `total_ngrams` smaller than `total_tokens` for bigrams?**
With `ignore_stopwords=True`, windows containing a stop word are dropped
from the kept set (the energy text: 38 tokens → 37 bigram windows → 19
kept). Set `ignore_stopwords=False` for the raw view.

**Why does `collocations()` return nothing on my short text?**
Default `min_count=2` requires a pair to repeat. Pass `min_count=1` to
enumerate adjacent content pairs, or analyze a longer text.

**Does `concordance()` do stemming?**
No — whole-word match on the canonical key. Use `lemmatize`/`stem` first if
you need morphological expansion, then run KWIC per form.

**Is this deterministic?**
Yes — ordering is count descending, then PMI (collocations), then first
occurrence. Same input, same output, every process.
