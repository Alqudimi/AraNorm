# One-call chunking — `chunk()`

> **Version: 1.45.0** — the function documented here shipped in 1.45.0
> and is stable public API. This page contains only values captured from
> real executions against this exact version.

Feeding a long Arabic document to an embedding model, an LLM context
window or a batch pipeline has always meant finding the chunker buried
in the utils toolbox (`aranorm.utils.TextChunker`) and wiring it by
hand. Since 1.45.0 it is one call::

    from aranorm import chunk

    parts = chunk(text, max_tokens=512, overlap_tokens=0)

`chunk()` does not reimplement anything: it is the exact
`TextChunker` engine the utils toolbox has always exposed — one
implementation, every entry point, no drift. Everything is
boundary-aware and fully deterministic: no models, no network, no
randomness.

## Contents

- [1. Why a chunking surface](#1-why-a-chunking-surface)
- [2. Quick start](#2-quick-start)
- [3. The `TextChunk` record](#3-the-textchunk-record)
- [4. Exact source spans (the 1.45.0 engine fix)](#4-exact-source-spans-the-1450-engine-fix)
- [5. Parameters and validation](#5-parameters-and-validation)
- [6. Overlap and word mode](#6-overlap-and-word-mode)
- [7. Empty input is valid](#7-empty-input-is-valid)
- [8. JSON and the CLI](#8-json-and-the-cli)
- [9. Recipes for RAG pipelines](#9-recipes-for-rag-pipelines)
- [10. For AI agents](#10-for-ai-agents)
- [11. FAQ](#11-faq)

## 1. Why a chunking surface

Embedding models cap their input at a few hundred tokens; LLM context
windows reward well-shaped, sentence-aligned pieces; batch NLP pipelines
need offset-addressable slices so a match found inside a chunk can be
re-anchored in the original document. Arabic makes this harder than
English: sentence punctuation varies (``.`` ``!`` ``؟`` ``…``), blank
lines separate paragraphs, and hard character cuts tear words and
clitics apart.

`chunk()` closes that gap for AI agents and RAG pipelines that used to
reach for `aranorm.utils.chunker` and re-learn its API. The engine is
the same one the utils toolbox has shipped all along; the one-call
surface just puts it where `normalize()`, `summarize()` and the other
30 one-shot surfaces already live.

## 2. Quick start

```python
from aranorm import chunk

doc = "العلم نور والجهل ظلام. الكتب جداول الغرباء فإذا قرأتها صارت صديقاً. المعجم خزانة الأمة."
parts = chunk(doc, max_tokens=6)
len(parts)
# 4
for c in parts:
    print(c.index, c.text, f"[{c.char_start}:{c.char_end}]", c.token_count, c.is_last)
# 0 العلم نور والجهل ظلام [0:21] 4 False
# 1 الكتب جداول الغرباء فإذا قرأتها صارت [23:59] 6 False
# 2 صديقاً [60:66] 1 False
# 3 المعجم خزانة الأمة [68:86] 3 True
```

Every chunk packs at most ``max_tokens`` whitespace-separated tokens,
never splits a sentence that fits whole, and never invents or drops a
word. The last chunk always carries ``is_last=True``.

## 3. The `TextChunk` record

Each chunk is a `TextChunk` with six fields:

```python
c = parts[0]
c.text          # 'العلم نور والجهل ظلام'
c.index         # 0
c.char_start    # 0
c.char_end      # 21
c.token_count   # 4
c.is_last       # False
```

Serialization contracts matching the CLI JSON keys:

```python
c.to_dict()
# {"text": "العلم نور والجهل ظلام", "index": 0, "char_start": 0,
#  "char_end": 21, "token_count": 4, "is_last": false}
json.loads(c.to_json()) == c.to_dict()
# True
```

Batch helpers, unchanged from the engine:

```python
from aranorm import chunk_text, TextChunker

chunk_text(doc, max_tokens=6)
# ['العلم نور والجهل ظلام', 'الكتب جداول الغرباء فإذا قرأتها صارت',
#  'صديقاً', 'المعجم خزانة الأمة']

TextChunker(max_tokens=4).chunk_texts(["أحمد ذهب إلى السوق. اشترى خبزاً.", "اللغة جميلة"])
# [[TextChunk('أحمد ذهب إلى السوق'), TextChunk('اشترى خبزاً')], [TextChunk('اللغة جميلة')]]
```

## 4. Exact source spans (the 1.45.0 engine fix)

The single strongest contract of this release: **every chunk is the
verbatim source slice** —

```
text[c.char_start : c.char_end] == c.text      # for every chunk
```

The pre-1.45.0 engine violated this on any document whose chunk spans
contained newlines or repeated whitespace: it rebuilt chunk text by
joining tokens with single spaces, so a blank-line-separated document
misaddressed every chunk after the first (the slice
`text[char_start:char_end]` still contained the real newlines while
`.text` held a space-joined reconstruction — the two disagreed). The
engine now tracks exact per-token spans and slices the source, so the
invariant holds *by construction* and is regression-tested on
blank-line, vocalized and overlap inputs:

```python
doc2 = "أحمد شرب القهوة هذا الصباح.\n\nثم قرأ الصحيفة في الحديقة.\n\nوكان الجو دافئاً."
p2 = chunk(doc2, max_tokens=5)
len(p2)
# 3
p2[0].text
# 'أحمد شرب القهوة هذا الصباح'
all(doc2[c.char_start:c.char_end] == c.text for c in p2)
# True
```

One documented consequence of the boundary model: sentence-final
punctuation (`.`, `؟`, `!`, `…`) and the whitespace between sentences
sit *between* chunks, so chunk texts exclude them — exactly what the
utils toolbox has always returned (see `docs/utils.md` §7), unchanged.

## 5. Parameters and validation

```python
chunk(text, max_tokens=512, overlap_tokens=0, respect_sentences=True)
```

- `max_tokens` — maximum whitespace tokens per chunk (default 512).
- `overlap_tokens` — tokens repeated at the start of the next chunk
  (default 0).
- `respect_sentences` — avoid mid-sentence splits when a sentence fits
  (default True).

Validation contract:

```python
from aranorm.exceptions import InvalidTextError

chunk(42)
# InvalidTextError: chunk() expects a str, got int
chunk(doc, max_tokens=0)
# ValueError: max_tokens must be >= 1
chunk(doc, max_tokens=2, overlap_tokens=2)
# ValueError: overlap_tokens must be >= 0 and < max_tokens
```

Empty and whitespace-only input is valid and returns `[]`:

```python
chunk("") == []        # True
chunk("   ") == []     # True
```

## 6. Overlap and word mode

Sliding-window overlap keeps context continuity between consecutive
chunks — the RAG pattern that prevents answers from losing a sentence
that straddles a boundary:

```python
words = " ".join(f"كلمة{i}" for i in range(8))
chunk(words, max_tokens=4, overlap_tokens=2, respect_sentences=False)
# ['كلمة0 كلمة1 كلمة2 كلمة3',
#  'كلمة2 كلمة3 كلمة4 كلمة5',
#  'كلمة4 كلمة5 كلمة6 كلمة7']
```

Word mode (`respect_sentences=False`) hard-splits at word boundaries
with no sentence logic:

```python
chunk("واحد اثنين ثلاثة أربعة خمسة ستة", max_tokens=2, respect_sentences=False)
# ['واحد اثنين', 'ثلاثة أربعة', 'خمسة ستة']
```

When the overlap tail plus the next sentence still exceeds the budget,
the tail is dropped and the sentence is hard-split — the chunker
terminates instead of looping, and no token is lost (each token lands
in at least one chunk).

## 7. Empty input is valid

`chunk("")` returns `[]` — nothing to chunk is a valid verdict, not an
error. Whitespace-only text behaves the same. Non-`str` input raises
`InvalidTextError`.

## 8. JSON and the CLI

The new `chunk` CLI command routes through the same surface (zero
drift: the handler calls `chunk()` itself):

```console
$ aranorm chunk "العلم نور والجهل ظلام. الكتب جداول الغرباء فإذا قرأتها صارت صديقاً. المعجم خزانة الأمة." --max-tokens 6
Chunks           : 4
Max tokens       : 6
Overlap tokens   : 0
Respect sentences: True
[0] chars=[0:21] tokens=4 last=False
    العلم نور والجهل ظلام
[1] chars=[23:59] tokens=6 last=False
    الكتب جداول الغرباء فإذا قرأتها صارت
[2] chars=[60:66] tokens=1 last=False
    صديقاً
[3] chars=[68:86] tokens=3 last=True
    المعجم خزانة الأمة
```

`--json` emits the exact list of `to_dict()` payloads:

```console
$ aranorm chunk "أحمد ذهب إلى السوق. اشترى خبزاً وطعاماً." --max-tokens 4 --json
[
  {
    "text": "أحمد ذهب إلى السوق",
    "index": 0,
    "char_start": 0,
    "char_end": 18,
    "token_count": 4,
    "is_last": false
  },
  {
    "text": "اشترى خبزاً وطعاماً",
    "index": 1,
    "char_start": 20,
    "char_end": 39,
    "token_count": 3,
    "is_last": true
  }
]
```

Other flags: `--file/-f` (read the document from a file), `--overlap-tokens N`
(sliding window), `--no-sentences` (word mode). A missing file prints
`Error: file not found: <path>` to stderr and exits 1; an empty
document prints `Chunks           : 0`.

## 9. Recipes for RAG pipelines

Chunk → normalize → embed, the whole loop deterministic:

```python
from aranorm import chunk, normalize

recipe = ("تعتبر لغة العربية واحدة من أقدم اللغات الحية في العالم اليوم. "
          "يتحدث بها مئات الملايين من البشر في مختلف القارات. "
          "وتتوزع اللهجات فيها من المحيط إلى الخليج.")
for i, c in enumerate(chunk(recipe, max_tokens=12, overlap_tokens=0)):
    piece = normalize(c.text, preset="light")
    print(f"chunk {i}: tokens={c.token_count} chars={c.char_start}:{c.char_end}")
    print(f"  {piece}")
# chunk 0: tokens=11 chars=0:60
#  تعتبر لغة العربية واحدة من اقدم اللغات الحية في العالم اليوم
# chunk 1: tokens=9 chars=62:111
#  يتحدث بها مءات الملايين من البشر في مختلف القارات
# chunk 2: tokens=7 chars=113:153
#  وتتوزع اللهجات فيها من المحيط الي الخليج
```

Because every chunk carries its source offsets, a hit found inside a
chunk re-anchors in the original document in O(1) —
`recipe[c.char_start:c.char_end] == c.text` is the contract that makes
highlighting and citation trivial.

## 10. For AI agents

- Import: `from aranorm import chunk` (also `chunk_text`, `TextChunk`,
  `TextChunker`) — top-level, no submodule import needed.
- One call: `chunk(text, max_tokens=..., overlap_tokens=...)` →
  `List[TextChunk]`; each record has `to_dict()`/`to_json()`.
- Deterministic: same input → same chunks, always. No models, no
  network.
- The manifest section `aranorm.capabilities().chunking` documents the
  defaults and flags; `counts["public_exports"] == 240`,
  `counts["cli_commands"] == 59`.
- CLI: `aranorm chunk TEXT [--max-tokens N] [--overlap-tokens N]
  [--no-sentences] [--file FILE] [--json]`.
- Errors: non-`str` → `InvalidTextError`; `max_tokens < 1` or
  `overlap_tokens` outside `[0, max_tokens)` → `ValueError`; empty text
  → `[]`.

## 11. FAQ

**Do chunks lose words?** No. Every token lands in at least one chunk;
without overlap the chunk sequence is a partition (plus the sentence
separators between chunks), and with overlap the tail tokens repeat on
purpose.

**Where did the sentence punctuation go?** Sentence-final punctuation
and inter-sentence whitespace are the boundary separators — they sit
between chunks, as they always have in the utils engine. Normalize
first (`preset="light"`) if your pipeline prefers punctuation-free
pieces.

**How is this different from `aranorm.utils.TextChunker`?** It is the
same engine — `chunk()` *is* `TextChunker(...).chunk(text)` with the
validation contract of every other one-call surface. No drift, one
implementation.

**Does the tokenizer matter here?** Tokens are whitespace-delimited
words, deliberately — matching the engine's contract and keeping the
cost sub-millisecond for a screenful of text.
