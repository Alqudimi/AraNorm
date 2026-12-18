# One-call tokenization & segmentation — `tokenize()` / `sentences()`

**AraNorm v1.30.0** · `tokenize()` · `sentences()` · `TokenizationResult` · `SentenceResult` · `TextToken` · `SentenceSpan` · CLI `aranorm sentences`

Every Arabic NLP pipeline starts with the same two questions: *what
counts as a word here?* and *where does one sentence end and the next
begin?* Before 1.30.0 AraNorm answered them internally — the
`MorphologicalProcessor` and the analysis toolkit tokenized through
`utils.tokenizer`, but nothing was exposed as a first-class,
offset-addressable result. The one-call tokenization surface closes
the gap with two functions that return **disjoint, sorted,
offset-addressable tokens and sentence spans**::

    from aranorm import tokenize, sentences

    result = tokenize("مرحباً بكم! تفضلوا بزيارة https://site.com #تقنية 🎉")
    result.count          # 8
    result.words          # ('مرحباً', 'بكم', 'تفضلوا', 'بزيارة')
    result[5].kind        # 'urls'
    result[5].start, result[5].end  # 26, 42 — text[26:42] == 'https://site.com'

    sents = sentences("أهلاً بكم. كيف حالكم؟", with_tokens=True)
    sents.count           # 2
    sents[0].text         # 'أهلاً بكم.'
    sents[0].start, sents[0].end    # 0, 10

> **148 named public exports** · 10 token kinds · every non-whitespace
> character claimed exactly once · offsets index the original text ·
> deterministic single-pass scan · typical cost < 1 ms

---

## Contents

1. [Why a tokenization surface](#1-why-a-tokenization-surface)
2. [Quick start](#2-quick-start)
3. [The ten token kinds](#3-the-ten-token-kinds)
4. [Disjoint and total: the coverage contract](#4-disjoint-and-total-the-coverage-contract)
5. [Filtering by kind](#5-filtering-by-kind)
6. [The TextToken and TokenizationResult records](#6-the-texttoken-and-tokenizationresult-records)
7. [Sentence segmentation](#7-sentence-segmentation)
8. [CLI: `aranorm sentences`](#8-cli-aranorm-sentences)
9. [Errors you can get](#9-errors-you-can-get)
10. [Recipes with the rest of the toolkit](#10-recipes-with-the-rest-of-the-toolkit)
11. [For AI agents](#11-for-ai-agents)
12. [FAQ](#12-faq)

---

## 1. Why a tokenization surface

- **Tokenization is the universal first step.** Keyword extraction,
  indexing, deduplication, annotation exports, LLM prompt assembly —
  they all need "the words (and what's between them) with offsets".
  Until 1.30.0 callers had to glue `text.split()` with their own
  URL/hashtag/emoji regexes; mixed Arabic text made every one of
  those homemade tokenizers drift.
- **One coordinate system.** Tokens and sentence spans both carry
  `start`/`end` offsets into the **original** text —
  `text[start:end]` always reproduces the surface. No re-basing, no
  ambiguity, safe to feed to `highlighting`, database ranges or
  editors.
- **Engine semantics, not whitespace luck.** `7abibi` inside Arabic
  text is ONE `arabizi` token (not a number plus a word);
  `info@site.com` is ONE `emails` token (not three punct-fragmented
  pieces); `مرحباً` keeps its tanween mark inside the word run. The
  detection machinery is literally the engine's own — `tokenize()`
  delegates the eight entity kinds to `extract()` and fills the gaps.
- **Composable with everything else.** Because kinds match
  `EXTRACT_KINDS` plus `words`/`punct`, the same kind names work in
  `extract()`, `redact()` and now `tokenize()` — one vocabulary
  across the three one-call surfaces.

## 2. Quick start

```python
from aranorm import tokenize

result = tokenize("مرحباً بكم! تفضلوا بزيارة https://site.com #تقنية 🎉")
print(result.count)      # 8
print(result.words)      # ('مرحباً', 'بكم', 'تفضلوا', 'بزيارة')
for token in result:
    print(token.index, token.kind, repr(token.text), token.start, token.end)
# 0 words 'مرحباً' 0 6
# 1 words 'بكم' 7 10
# 2 punct '!' 10 11
# 3 words 'تفضلوا' 12 18
# 4 words 'بزيارة' 19 25
# 5 urls 'https://site.com' 26 42
# 6 hashtags '#تقنية' 43 49
# 7 emojis '🎉' 50 51
```

And sentences:

```python
from aranorm import sentences

sents = sentences("أهلاً بكم. كيف حالكم؟")
print(sents.count)       # 2
print(sents.plain)       # ('أهلاً بكم.', 'كيف حالكم؟')
print(sents[0].start, sents[0].end)  # 0 10
print(sents[1].start, sents[1].end)  # 11 21
```

CLI one-liner:

```bash
aranorm sentences "العلم نور. والجهل ظلام؟" --with-tokens
# [0] 0-10: العلم نور.
#     tokens: العلم | نور | .
# [1] 11-23: والجهل ظلام؟
#     tokens: والجهل | ظلام | ؟
```

## 3. The ten token kinds

`TOKEN_KINDS` is a stable tuple (the first eight are exactly
`EXTRACT_KINDS`):

| # | kind | what becomes one token |
|---|------|------------------------|
| 1 | `urls` | a full URL (`https://site.com`, `www.x.com/پath`) |
| 2 | `emails` | an email address (`info@site.com`) |
| 3 | `html` | an HTML tag (`<p dir="rtl">`) |
| 4 | `mentions` | a social mention (`@admin`) |
| 5 | `hashtags` | a hashtag including `#` (`#تقنية`) |
| 6 | `emojis` | one emoji code point (`🎉`) |
| 7 | `arabizi` | a Latin/Arabizi token inside Arabic text (`7abibi`) |
| 8 | `numbers` | a digit run outside the kinds above (`٥٦`, `2024`) |
| 9 | `words` | a run of letters/marks/digits — Arabic words keep diacritics, Latin words appear here when the text has no Arabic context |
| 10 | `punct` | a run of adjacent non-whitespace punctuation (`!!!`, `؟`, `...` around words) |

```python
from aranorm import TOKEN_KINDS
print(TOKEN_KINDS)
# ('urls', 'emails', 'html', 'mentions', 'hashtags', 'emojis',
#  'arabizi', 'numbers', 'words', 'punct')
```

Mixed-text semantics are inherited from `extract()`:

```python
from aranorm import tokenize

result = tokenize("راسلني على info@site.com 7abibi يا صديقي ٥٦")
for token in result:
    print(token.kind, repr(token.text))
# words 'راسلني'
# words 'على'
# emails 'info@site.com'
# arabizi '7abibi'
# words 'يا'
# words 'صديقي'
# numbers '٥٦'
```

Adjacent punctuation merges; word runs stop at whitespace:

```python
from aranorm import tokenize

print([(t.kind, t.text) for t in tokenize("عجيب!!!")])
# [('words', 'عجيب'), ('punct', '!!!')]
```

## 4. Disjoint and total: the coverage contract

The token stream obeys two structural invariants, enforced by tests:

1. **Disjoint** — every character is claimed by at most one token.
2. **Total** — every non-whitespace character is claimed by exactly
   one token; nothing is silently dropped.

```python
from aranorm import tokenize

text = "الدرجة ١٠/١٠ ممتازة"
result = tokenize(text)
print([(t.kind, t.text) for t in result])
# [('words', 'الدرجة'), ('numbers', '١٠'), ('punct', '/'), ('numbers', '١٠'), ('words', 'ممتازة')]
covered = sum(t.end - t.start for t in result)
print(covered == sum(1 for ch in text if not ch.isspace()))  # True
```

Offsets always slice back to the surface:

```python
from aranorm import tokenize

result = tokenize("مرحباً بكم! تفضلوا بزيارة https://site.com #تقنية 🎉")
print(all(result.text[t.start:t.end] == t.text for t in result))  # True
```

## 5. Filtering by kind

Pass kind names positionally — duplicates are deduplicated, unknown
names raise `ConfigurationError`, and surviving tokens are re-indexed
from zero:

```python
from aranorm import tokenize

result = tokenize("مرحباً بكم! تفضلوا بزيارة https://site.com #تقنية 🎉", "words", "hashtags")
print(result.count)    # 5
print(result.plain)    # ('مرحباً', 'بكم', 'تفضلوا', 'بزيارة', '#تقنية')
print([t.index for t in result])  # [0, 1, 2, 3, 4] — re-indexed
```

```python
from aranorm import tokenize, ConfigurationError

try:
    tokenize("نص", "sentences")
except ConfigurationError as exc:
    print(exc)
# unknown tokenization kind: 'sentences' (valid kinds: urls, emails, html,
# mentions, hashtags, emojis, arabizi, numbers, words, punct)
```

## 6. The TextToken and TokenizationResult records

`TextToken` is a frozen dataclass: `text` (exact surface),
`kind` (one of `TOKEN_KINDS`), `start`/`end` (original-text offsets),
`index` (position in the stream) and `normalized` (lower-cased for
`words`/`arabizi` — case folding only affects Latin script — otherwise
the unchanged surface).

`TokenizationResult` accessors (all executed here):

| accessor | returns | example (from §2 text) |
|----------|---------|------------------------|
| `count` / `len()` | token count | `8` |
| `is_empty` | `True` when nothing found | `False` |
| `words` | surface texts of `words` tokens | `('مرحباً', 'بكم', 'تفضلوا', 'بزيارة')` |
| `plain` | surface texts of ALL tokens | `('مرحباً', 'بكم', '!', …)` |
| `kinds_found` | kinds present, stable order | `('urls', 'hashtags', 'emojis', 'words', 'punct')` |
| `filter(kind)` | tokens of one kind | `result["hashtags"][0].text == '#تقنية'` |
| `by_kind()` | dict kind → tokens | `result.by_kind()["punct"]` |
| `to_dict()` / `to_json()` | JSON-serialisable payload | see below |
| `result[kind]` / `result[i]` | filter / index | `result[0].kind == 'words'` |
| `kind in result` | membership probe | `'urls' in result` |

```python
from aranorm import tokenize
import json

result = tokenize("تواصل #تقنية")
payload = result.to_dict()
print(payload["count"])            # 2
print(payload["kinds_found"])      # ['hashtags', 'words']
print(json.loads(result.to_json())["tokens"][1]["kind"])  # 'hashtags'
```

Empty input is valid:

```python
from aranorm import tokenize, sentences
print(tokenize("").count, sentences("").count)  # 0 0
print(tokenize("   \n\t  ").count)              # 0
```

Non-`str` input raises `InvalidTextError`.

## 7. Sentence segmentation

`sentences(text, with_tokens=False)` splits on the exact boundary
rules the CLI `tokenize --sentences` command uses (imported from
`utils.tokenizer` — one regex, zero drift): sentence-final punctuation
(`.`, `!`, `?`, `؟`, `…` runs), `،`/`؛`/`:` followed by significant
whitespace, and paragraph breaks. Spans exclude leading/trailing
whitespace and keep closing punctuation.

```python
from aranorm import sentences

sents = sentences("أهلاً بكم. كيف حالكم؟")
print(sents.count)   # 2
print(sents.plain)   # ('أهلاً بكم.', 'كيف حالكم؟')
for span in sents:
    print(span.index, span.start, span.end, repr(span.text))
# 0 0 10 'أهلاً بكم.'
# 1 11 21 'كيف حالكم؟'
```

Real paragraph, three sentences:

```python
from aranorm import sentences

para = "أعلنت وزارة التعليم عن النتائج صباح اليوم! وشارك أكثر من ٥٠٠ طالب. هل حققت المدارس الأهداف؟"
sents = sentences(para)
print(sents.count)   # 3
for span in sents:
    print(span.index, span.start, span.end, repr(span.text))
# 0 0 42 'أعلنت وزارة التعليم عن النتائج صباح اليوم!'
# 1 43 66 'وشارك أكثر من ٥٠٠ طالب.'
# 2 67 91 'هل حققت المدارس الأهداف؟'
```

With `with_tokens=True` each span carries its `TextToken` objects —
**offsets stay absolute in the original text** (one coordinate system
everywhere):

```python
from aranorm import sentences, tokenize

sents = sentences("أهلاً بكم. كيف حالكم؟", with_tokens=True)
print([t.text for t in sents[0].tokens])   # ['أهلاً', 'بكم', '.']
print([t.text for t in sents[1].tokens])   # ['كيف', 'حالكم', '؟']
print(sents[1].tokens[0].start)            # 11 — absolute, not per-sentence
print(sents[0].token_count)                # 3
```

`SentenceResult` exposes `count`/`len()`, `is_empty`, `plain`,
`to_dict()`/`to_json()`, iteration and integer indexing (kind-string
indexing is deliberately a `TypeError` — sentences have no kinds).

## 8. CLI: `aranorm sentences`

The 57th CLI sub-command mirrors the Python surface:

```bash
# human-readable spans
aranorm sentences "التعليم أساس التقدم. والعمل بلا تنظيم يضيع! أين النتيجة؟"
# [0] 0-20: التعليم أساس التقدم.
# [1] 21-43: والعمل بلا تنظيم يضيع!
# [2] 44-56: أين النتيجة؟

# with per-sentence tokens
aranorm sentences "العلم نور. والجهل ظلام؟" --with-tokens
# [0] 0-10: العلم نور.
#     tokens: العلم | نور | .
# [1] 11-23: والجهل ظلام؟
#     tokens: والجهل | ظلام | ؟

# JSON payload (pipe into jq)
aranorm sentences "سطر أول." --json

# from a file or stdin
aranorm sentences --file article.txt
cat article.txt | aranorm sentences
```

Flags: `--file/-f`, `--with-tokens/-t`, `--json`. The existing
`aranorm tokenize` command keeps its plain word/sentence output; the
new `sentences` command adds offsets and token payloads.

## 9. Errors you can get

| error | when | recovery |
|-------|------|----------|
| `InvalidTextError` | `text` is not `str` | coerce with `str(...)` |
| `ConfigurationError` | unknown kind in `tokenize(text, *kinds)`; message lists the valid kinds | copy a kind from `TOKEN_KINDS` |

Both are subclasses of `AraNormError`; empty text is never an error
(`tokenize("")` → empty result, `sentences("")` → empty result).

## 10. Recipes with the rest of the toolkit

- **Index for search**: `tokenize(text, "words").words` is the
  bag-of-words; combine with `analyze_keywords` for weighted vocab.
- **Mask then split**: `redact(text).redacted` first, then
  `sentences(...)` — the `[EMAIL]`-style tokens survive segmentation.
- **Chunk for LLM context windows**: sentence spans are the natural
  cut points; pack spans until the budget, keep `start`/`end` for
  citation back-references.
- **Annotation pipelines**: `tokenize()` gives offsets, `extract()`
  gives entities, `diagnose()` gives issues — all offset-addressable,
  all share the engine's patterns.
- **Arabizi handling**: Latin runs inside Arabic text arrive as
  `arabizi` tokens (same definition as `extract()`/`diagnose()`).

## 11. For AI agents

When a user asks anything like "split this Arabic text into sentences
with positions", "tokenize Arabic with hashtags/URLs kept", "give me
the words with offsets" — the answer is the one-call surface:

```python
from aranorm import tokenize, sentences, TOKEN_KINDS

tokens = tokenize(arabic_text)        # TokenizationResult, 10 kinds
sents  = sentences(arabic_text, with_tokens=True)  # SentenceResult, absolute offsets
```

- Machine-readable discovery: `aranorm.capabilities().to_dict()` now
  includes a `tokenization` section (`kinds`, `functions`,
  `offset_addressable: true`).
- `llms.txt` / `llms-full.txt` carry this guide; the capability
  manifest reports **240 named public exports** and **59 CLI
  commands**.
- Kinds are shared with `extract()`/`redact()` — teach an agent one
  vocabulary and all three surfaces work.

## 12. FAQ

**How is `tokenize()` different from `extract()`?**
`extract()` returns only the eight entity kinds it detects; gaps stay
gaps. `tokenize()` returns a total stream — it reuses `extract()` for
the eight kinds and classifies every remaining non-whitespace run as
`words` or `punct`. Use `extract()` when you want entities only; use
`tokenize()` when you want the whole text as units.

**Does `sentences()` include offsets?**
Yes — `start`/`end` on every span, absolute in the original text, with
`text[start:end] == span.text` always.

**What about clitic splitting (و، ف، ب + word)?**
Deliberately out of scope: `tokenize()` is surface tokenization.
Morphological clitic analysis lives in `analyze_pronoun` /
`pronouns`, and the `MorphologicalProcessor` stage handles it inside
pipelines. The legacy `word_tokenize(text, split_clitics=True)`
helper in `aranorm.utils.tokenizer` remains for that niche.

**Is `normalized` always lowercase?**
Only for `words` and `arabizi` (Latin case folding). Arabic has no
case; URLs, emails, hashtags, mentions keep their original case
because lowercasing them would change meaning.

**Deterministic?**
Yes — pure scanning, no randomness, no environment dependence; two
calls on the same input produce equal `to_dict()` payloads (asserted
by tests).
