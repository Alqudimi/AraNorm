# AraNorm CLI Reference

**Version 1.68.0** · Arabic text normalization & analysis toolkit

The `aranorm` command-line interface exposes the complete AraNorm pipeline —
normalization, stop-word handling, and more than 40 Arabic text analyzers — to
your shell and build scripts. Every analyzer available in the Python API is
reachable from the CLI, and every command prints either a human-readable report
or machine-readable JSON.

The CLI is available through two equivalent entry points:

```console
$ aranorm normalize "شلونك حبيبي؟"
$ python -m aranorm.cli normalize "شلونك حبيبي؟"
```

- `aranorm` — the console script installed with the package (`pip install aranorm`).
- `python -m aranorm.cli` — the same program, invoked as a module (useful in
  virtual environments, containers, or when the script is not on `PATH`).

Almost every command accepts the `--json` flag, which switches the output from
a formatted report to a JSON document (serialized with `ensure_ascii=False`
and `indent=2`, so Arabic text stays readable). JSON output is stable and
intended for piping into `jq`, logs, or downstream tools.

> **Tip — `--json` placement:** always place `--json` **after** the sub-command
> name (`aranorm version --json`). A `--json` placed *before* the sub-command
> name is accepted syntactically but is overridden by the sub-command's own
> default, and the report will be printed in human-readable form.

---

## Table of contents

1. [Getting help](#getting-help)
2. [Input & output conventions](#input--output-conventions)
3. [Normalization](#normalization)
   - [`normalize`](#normalize)
   - [`buckwalter`](#buckwalter)
4. [Analysis commands](#analysis-commands)
   - [Text statistics & structure](#text-statistics--structure) — `analyze`, `readability`, `detect`, `tokenize`, `sentences`, `chunk`
   - [Language identification & similarity](#language-identification--similarity) — `dialect`, `compare`, `similar`, `diff`
   - [Sentiment & emotions](#sentiment--emotions) — `sentiment`, `emotions`
   - [Content extraction](#content-extraction) — `keywords`, `summarize`, `entities`, `topics`, `numbers`, `dates`, `extract`, `redact`
   - [Linguistic analysis](#linguistic-analysis) — `pronouns`, `idioms`, `roots`, `complexity`
   - [Rhetoric, style & discourse](#rhetoric-style--discourse) — `rhythm`, `figurate`, `contrast`, `rquestions`, `anaphora`, `wordplay`, `quotation`, `loans`, `fillers`, `coherence`, `style`, `freqprofile`, `textprofile`
   - [Quality & spelling](#quality--spelling) — `quality`, `spelling`
5. [Stop words](#stop-words) — `stopwords`
6. [Batch processing](#batch-processing) — `batch`, `corpus`, `profile`
7. [Pipeline management](#pipeline-management) — `describe`, `explain`, `plugins`, `spec export`, `spec validate`, `spec run`, `snapshot save`, `snapshot restore`
8. [Streaming sessions](#streaming-sessions) — `stream run`, `stream resume`, `stream status`
9. [HTTP server](#http-server) — `serve`
10. [Info & version](#info--version) — `info`, `version`, `capabilities`
11. [Recipes](#recipes)
12. [Shell completion](#shell-completion)

---

## Getting help

```console
$ aranorm --help            # list every sub-command
$ aranorm normalize --help  # flags and defaults for one command
$ aranorm spec --help       # sub-command groups also have help pages
$ aranorm stream run --help # help for nested sub-commands
```

`aranorm --help` prints the full command catalog with one-line descriptions.
Each command's own `--help` page lists its flags, accepted values, and defaults.
Running `aranorm` with no arguments (or with an unknown command) is a usage
error: the parser prints the problem to stderr and exits with code `2`.

---

## Input & output conventions

Most commands follow the same three-way input model. When more than one input
source is supplied, the first available one in this order wins:

| Priority | Input method | Example | Notes |
|:--------:|--------------|---------|-------|
| 1 | Positional `text` argument | `aranorm normalize "السلام عليكم"` | Always quote text on the shell. Optional (`text?`) on most commands; **required** on some (see below). |
| 2 | `--file` / `-f FILE` | `aranorm sentiment -f reviews.txt` | UTF-8 file. Read line-by-line or as full content depending on the command (see below). |
| 3 | Standard input (fallback) | `cat notes.txt \| aranorm quality` | Used only when neither `text` nor `--file` is given, and only on commands whose `text` argument is optional. |

### File modes: line-oriented vs. full content

| Mode | Behavior | Commands |
|------|----------|----------|
| **Line-oriented** | Each non-empty line is one independent input; results are reported per line. | `normalize`, `keywords`, `sentiment`, `pronouns` (one *word* per line), `similar` (one text per line), plus `batch`, `corpus`, `profile` (file required) |
| **Full content** | The whole file is read as a single text and analyzed as one document. | `spelling`, `quality`, `entities`, `topics`, `idioms`, `freqprofile`, `coherence`, `style`, `emotions`, `readability`, `textprofile`, `rhythm`, `figurate`, `numbers`, `dates`, `quotation`, `loans`, `roots`, `contrast`, `fillers`, `complexity`, `rquestions`, `anaphora`, `wordplay`, `tokenize`, `summarize` |

### Commands with special input rules

- **Required positional text — no `--file`/stdin support:** `stopwords`,
  `analyze`, `dialect`, `compare` (two positionals), `detect`.
  (`readability` accepted only positional text before 1.34.0; it now
  follows the `emotions` pattern — text → `--file` → stdin.)
- **Special multi-input rules:** `similar` takes two or more positional texts,
  repeatable `--file` flags (one text per line each) or stdin lines;
  `diff` takes two positional texts, a `--files SOURCE TARGET` pair (full
  content) or two stdin lines.
- **Required `--file`:** `batch`, `corpus`, `profile`.
- **No text input at all:** `info`, `version`, `describe`, `plugins`,
  `spec export`, `spec validate`, `spec run` (takes a spec *file* positional),
  `snapshot save`, `snapshot restore`, `stream *`, `serve`.

### Output behavior

- **Human mode (default).** Formatted, labeled reports designed for terminals.
  For line-oriented commands, one result block per input line.
- **JSON mode (`--json`).** The same data serialized as JSON with
  `ensure_ascii=False` (Arabic characters are not escaped) and `indent=2`.
  Arrays of results are used for line-oriented commands; single objects for
  document commands. A few commands (`version`, server responses) use compact
  or sorted serialization — noted where relevant.
- **Writing files.** `normalize` and `batch` accept `-o/--output` to write
  results to a file instead of stdout. CSV exports are written with a UTF-8
  BOM (`utf-8-sig`) so Excel opens Arabic correctly; JSON/JSONL exports are
  plain UTF-8.
- **Errors go to stderr.** Every failure prints an `Error: …` (or `Warning: …`
  for skipped items) line on stderr; stdout remains clean for piping.

### Exit codes

| Code | Meaning |
|:----:|---------|
| `0` | Success. |
| `1` | Runtime error — missing/unreadable input file, empty input, invalid spec/snapshot file, server startup failure, or any unexpected exception. |
| `2` | Usage error — unknown command, missing required argument, invalid flag value. Also returned by `normalize`/`batch` when some items still fail **after** `--retry` exhausted all attempts. |
| `130` | Interrupted with `Ctrl+C` (SIGINT). |

---

## Normalization

### `normalize`

Normalize one text, or a file of texts line-by-line. This is the CLI front end
of `ArabicNormalizationPipeline`.

**Synopsis**

```text
aranorm normalize [text?] [-f FILE] [-o OUTPUT] [--preset PRESET]
                  [--dialect-target TARGET] [--keep-diacritics] [--keep-urls]
                  [--clean-emojis] [--stop-words] [--sw-scope SCOPE]
                  [--workers N] [--retry] [--max-retries N] [--batch-size N]
                  [--emit-steps-trace] [--json]
```

**Options**

| Flag | Default | Description |
|------|---------|-------------|
| `text` (positional, optional) | — | A single text to normalize. |
| `-f, --file FILE` | — | Input file, **one text per line** (empty lines skipped). |
| `-o, --output FILE` | stdout | Write results to this file instead of stdout. |
| `--preset {light,standard,deep,social_media}` | `standard` | Normalization preset (see table below). |
| `--dialect-target {none,coda,msa}` | `none` | Optional dialect rewriting stage: `coda` maps dialectal orthography toward the CODA conventions, `msa` toward Modern Standard Arabic. |
| `--keep-diacritics` | off | Preserve Arabic diacritics (harakāt) instead of stripping them. |
| `--keep-urls` | off | Keep URLs in the output (default is to clean them). |
| `--clean-emojis` | off | Remove emoji characters. |
| `--stop-words` | off | Remove stop words while normalizing. |
| `--sw-scope {universal,msa_only,dialect_aware}` | `universal` | Which stop-word lists `--stop-words` uses. |
| `--workers N` | `1` | Number of parallel workers for multi-text runs. |
| `--retry` | off | Retry failed items with bounded retries (adds a `retry` report to JSON output). |
| `--max-retries N` | `3` | Maximum retries per item under `--retry`. |
| `--batch-size N` | `32` | Retry batch size (items kept in flight per attempt). |
| `--emit-steps-trace` | off | Include the per-processor `steps_trace` in JSON output (opt-in). |
| `--json` | off | JSON output instead of plain lines. |

**Presets**

| Preset | Use case |
|--------|----------|
| `light` | Orthographic pass only — nothing is removed. |
| `standard` | Default balance: cleans URLs/emails/HTML and applies full normalization. |
| `deep` | Maximum cleaning plus expressive repetition collapse (e.g. `ياااا` → `يا`). |
| `social_media` | Social platforms: strips mentions/emojis and applies automatic stop-word removal. |

Every preset can be fine-tuned with the individual boolean flags above (for
example `--preset standard --clean-emojis`).

**Input.** Positional text → `--file` (line-oriented) → stdin (one text per
line).

**Output.** Human mode prints one normalized text per input line. JSON mode
prints an array of objects with `original`, `normalized`, `dialect`,
`dialect_confidence`, plus `stop_words_removed` (when `--stop-words` is used)
and `steps_trace` (when `--emit-steps-trace` is used). With `--retry`, the
payload becomes `{"results": [...], "retry": {...}, "schema_version": "1.0"}`.

**Examples**

Normalize a single text (note the tatweel removal and punctuation folding):

```console
$ aranorm normalize "شلونـك حبيبي؟؟ 😂👍 يلا نروح"
شلونك حبيبي?? 😂👍 يلا نروح
```

Normalize a stream from stdin, strip emoji, write to a file:

```console
$ cat tweets.txt | aranorm normalize --clean-emojis -o clean.txt
```

Normalize a file line-by-line with the social-media preset and dialect-aware
stop-word removal:

```console
$ aranorm normalize -f tweets.txt -o normalized.txt \
    --preset social_media --stop-words --sw-scope dialect_aware
```

Machine-readable output with dialect tagging:

```console
$ aranorm normalize --json "السلام عليكم ورحمة الله"
[
  {
    "original": "السلام عليكم ورحمة الله",
    "normalized": "السلام عليكم ورحمة الله",
    "dialect": "MSA",
    "dialect_confidence": 0.4
  }
]
```

### `buckwalter`

Transliterate Arabic text to the standard Buckwalter ASCII scheme — or back
(since 1.24.0). Every Arabic character maps to exactly one ASCII character
(47 mappings: letters, hamza variants, alif wasla, dagger alif, tatweel, the
8 harakat); characters without a mapping pass through unchanged. Full guide:
[transliteration.md](transliteration.md).

```text
aranorm buckwalter [TEXT] [--file/-f FILE] [--decode] [--json]
```

**Options.** `--decode` reverses the direction (Buckwalter → Arabic); `--json`
prints `{"direction", "input", "output"}`.

**Exit codes.** `0` success · `1` unreadable file · `2` no input text was
provided.

```console
$ aranorm buckwalter "السلام عليكم ورحمة الله وبركاته"
Arabic input     : السلام عليكم ورحمة الله وبركاته
Buckwalter output: AlslAm Elykm wrHmp Allh wbrkAth
$ aranorm buckwalter "AlslAm Elykm" --decode
Buckwalter input : AlslAm Elykm
Arabic output    : السلام عليكم
$ aranorm buckwalter "كتاب" --json
{
  "direction": "encode",
  "input": "كتاب",
  "output": "ktAb"
}
```

---

## Analysis commands

All analyzers share the input conventions described
[above](#input--output-conventions). Each command below lists its synopsis,
options, input mode, output shape, and an example. Unless noted otherwise,
JSON mode prints a single object (or an array for line-oriented commands).

### Text statistics & structure

#### `analyze`

Text statistics and readability for a single text.

```text
aranorm analyze <text> [--json]
```

**Input.** Required positional `text` — no file or stdin support.

**Output.** Human mode prints word/sentence counts, average lengths,
vocabulary size, type-token ratio, Arabic ratio, readability label and score,
and the top words. JSON mode returns `word_count`, `arabic_word_count`,
`sentence_count`, `avg_word_length`, `avg_sentence_length`, `vocabulary_size`,
`type_token_ratio`, `arabic_ratio`, `diacritic_ratio`, `readability_score`,
`readability_label`, and `top_words`.

```console
$ aranorm analyze "أعلنت وزارة التعليم عن نتائج الامتحانات النهائية للعام الدراسي."
Word count         : 9
Arabic words       : 9
Sentences          : 1
...
Readability        : very_easy (80/100)
```

#### `readability`

A dedicated readability score (0–100) with its drivers. Since 1.34.0 the
handler routes through the top-level `readability()` one-call surface —
same engine, no drift — and follows the `emotions` input pattern.

```text
aranorm readability [text?] [-f FILE] [--json]
```

**Input.** Positional text → `--file` (**full content**) → stdin.
A missing `--file` path prints `Error: file not found: <path>` on stderr
and exits `1`.

**Output.** Human mode prints the score with label, average sentence length,
average word length, long-word ratio, and complexity marker count. JSON mode
returns exactly those fields: `score`, `label`, `avg_sentence_length`,
`avg_word_length`, `long_word_ratio`, `complexity_marker_count`.

```console
$ aranorm readability "اللغة العربية من أغنى لغات العالم بالمفردات والتراكيب."
Readability   : easy (68.5/100)
Avg sent len  : 8.0 words
Avg word len  : 5.8 chars
Long word %   : 50%
Complexity    : 0 markers
```

#### `detect`

Script/language detection. Classifies the dominant script and flags Arabizi.

```text
aranorm detect <text> [--json]
```

**Input.** Required positional `text`.

**Output.** The `label` is one of `arabic`, `arabizi`, `latin`, `mixed`, or
`numeric`. Human mode prints the label plus Arabic/Latin ratios and an
`arabizi_score`. JSON mode adds `is_arabic`.

```console
$ aranorm detect "صباح الخير ya sadiqi"
Label     : mixed
Arabic    : 53%
Latin     : 47%
Arabizi   : 0.00
```

```console
$ aranorm detect --json "صباح الخير ya sadiqi"
{
  "label": "mixed",
  "arabic_ratio": 0.5294,
  "latin_ratio": 0.4706,
  "arabizi_score": 0.0,
  "is_arabic": false
}
```

#### `tokenize`

Word or sentence tokenization.

```text
aranorm tokenize [text?] [-f FILE] [-s|--sentences] [--split-clitics]
                 [--keep-punctuation] [--json]
```

**Options**

| Flag | Default | Description |
|------|---------|-------------|
| `-s, --sentences` | off | Split into sentences instead of words. |
| `--split-clitics` | off | Split common clitic prefixes/suffixes (e.g. `والـ`, `ـكم`). |
| `--keep-punctuation` | off | Keep punctuation as tokens. |

**Input.** Positional text → `--file` (read as **full content**) → stdin
(full content).

**Output.** Word mode: human output joins tokens with ` | `; JSON prints the
token array. Sentence mode: human prints `[index] sentence` lines; JSON prints
an array of `{"index": n, "text": "..."}`.

```console
$ aranorm tokenize "أهلاً بكم. كيف حالكم؟"
أهلاً | بكم. | كيف | حالكم؟

$ aranorm tokenize -s "أهلاً بكم. كيف حالكم؟"
[0] أهلاً بكم.
[1] كيف حالكم؟
```

#### `sentences`

Offset-addressable sentence segmentation — the 57th sub-command (since
1.30.0), the CLI twin of `sentences()`. Every span carries
`start`/`end` offsets into the original text and
`text[start:end] == span.text` always holds; `--with-tokens` attaches
the `TextToken` stream of each sentence (absolute offsets).

```text
aranorm sentences [text?] [-f FILE] [-t|--with-tokens] [--json]
```

**Input.** Positional text → `--file` (**full content**) → stdin.

**Output.** Human mode prints `[index] start-end: text` lines (plus a
`tokens:` line per sentence with `-t`). JSON mode returns the full
`SentenceResult.to_dict()` structure (`text`, `count`, `sentences[]`
with `token_count` and `tokens[]`). Boundary rules are the exact ones
the `tokenize --sentences` command uses — one regex, zero drift.

```console
$ aranorm sentences "التعليم أساس التقدم. والعمل بلا تنظيم يضيع! أين النتيجة؟"
[0] 0-20: التعليم أساس التقدم.
[1] 21-43: والعمل بلا تنظيم يضيع!
[2] 44-56: أين النتيجة؟

$ aranorm sentences "العلم نور. والجهل ظلام؟" --with-tokens
[0] 0-10: العلم نور.
    tokens: العلم | نور | .
[1] 11-23: والجهل ظلام؟
    tokens: والجهل | ظلام | ؟
```

See the [One-call tokenization guide](tokenization.md) for the API
records, kind filtering and FAQ.

#### `chunk`

Split a long Arabic document into LLM/RAG-ready pieces — sentence-aware,
token-budgeted, with an optional sliding-window overlap. Since 1.45.0
this handler routes through the one-call `chunk()` surface (importable
from the top level) — zero drift, and every chunk satisfies
`text[c.char_start:c.char_end] == c.text` (see the
[chunking guide](chunking.md)).

```text
aranorm chunk [text?] [-f FILE] [--max-tokens N] [--overlap-tokens N] [--no-sentences] [--json]
```

Human output: the chunk count, the three parameters in effect, then one
row per chunk with its index, character span, token count and
`is_last` flag, followed by the chunk text.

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

With `--json` the payload is the exact list of `TextChunk.to_dict()`
records (`text`, `index`, `char_start`, `char_end`, `token_count`,
`is_last`). `--overlap-tokens N` repeats N tail tokens at the start of
the next chunk (context continuity for RAG), and `--no-sentences`
hard-splits at word boundaries instead of respecting sentences. A
missing file exits 1 with `Error: file not found: <path>` on stderr; an
empty document prints `Chunks           : 0`.

### Language identification & similarity

#### `dialect`

Identify the Arabic dialect of a text (MSA, GLF, EGY, LEV, …).

```text
aranorm dialect <text> [--supported LABELS] [--camel] [--json]
```

**Input.** Required positional `text`. Optional `--supported` restricts
identification to a comma-separated set of candidate labels (e.g.
`EGY,GLF`; unknown labels exit `1` with a `ConfigurationError`
message). Optional `--camel` uses the CAMeL Tools pretrained model
instead of the deterministic heuristic (requires `pip install
aranorm[camel]`; missing install exits `1` with
`IntegrationUnavailableError`).

**Output.** Human mode prints the dialect label, a confidence percentage, and
whether the text is MSA. JSON mode returns `dialect`, `confidence`, `is_msa`
— identical to `DialectIdentification.to_dict()` from the one-call
`dialect()` surface (since 1.33.0 the CLI routes through that surface).

```console
$ aranorm dialect "شلونك وايد زين"
Dialect    : GLF
Confidence : 95%
Is MSA     : No
```

```console
$ aranorm dialect --json --supported "EGY,GLF" "شخبارك؟ ابغى أروح الدامسة الحين بس ما أدري وين الطريق"
{
  "dialect": "GLF",
  "confidence": 0.95,
  "is_msa": false
}
```

#### `compare`

Similarity comparison of two texts.

```text
aranorm compare <text_a> <text_b> [--json]
```

**Input.** Two required positional texts.

**Output.** Human mode prints both texts (truncated), a verdict, overall
similarity, Jaccard similarity, content-word Jaccard, and up to ten shared
content words. JSON mode returns the comparator's full result object
(`verdict`, `overall_similarity`, `jaccard_similarity`, `content_jaccard`,
`shared_content_words`, …).

```console
$ aranorm compare "أنا أحب العربية" "أنا أعشق اللغة العربية"
Text A    : أنا أحب العربية
Text B    : أنا أعشق اللغة العربية
Verdict   : somewhat_similar
Overall   : 36%
Jaccard   : 40%
Content   : 25%
Shared KW : العربية
```

**Python twin (since 1.26.0).** The same engine is one call away:
`compare_texts(text_a, text_b)` returns the full result object and
`similarity(text_a, text_b)` returns just the composite score — plus
`most_similar()` for ranking candidates and `deduplicate()` for corpus
cleaning. See the [one-call comparison guide](similarity.md).

#### `similar`

Pairwise similarity matrix over a *collection* of texts — ranked pairs and
exact-duplicate detection across N inputs in one pass. Built on
`TextSimilarityMatrix`, which composes the two-text metrics of `compare`.

```text
aranorm similar <text...> [--file TEXTS_FILE ...] [--top N] [--threshold X]
               [--score KEY] [--matrix] [--json]
```

**Input.** Two or more positional texts, one or more `--file`/`-f` files
(each read one text per line; repeat the flag to combine files), or stdin
lines (one text per line). Fewer than two texts is an error.

**Options.** `--top N` caps the ranked-pair list (default 5). `--threshold X`
keeps only pairs scoring at least `X` (0-1). `--score KEY` ranks by another
metric: `jaccard_similarity`, `cosine_similarity`, `content_jaccard` or
`content_cosine`. `--matrix` additionally prints the full symmetric score
grid.

**Output.** Human mode prints the input/pair counts, every duplicate pair
(composite score = 1.0), the closest pair with its verdict band, and the
ranked pairs. Verdict bands: `identical` (≥ 0.95), `very_similar` (≥ 0.75),
`similar` (≥ 0.50), `somewhat_similar` (≥ 0.25), `different`. JSON mode adds
a `texts` array to the analyzer payload (`text_count`, `pair_count`,
`matrix`, `closest_pairs` with both texts and verdicts, `duplicate_pairs`).

```console
$ aranorm similar "العلم يبني صاحبه" "العلم يبني صاحبه" "الذهب يلمع بثمنه"
Texts            : 3
Pairs compared   : 3
Duplicate pairs  : 1
  - #0 ⬌ #1 (identical)
Closest pair     : #0 ⬌ #1 — 100% (identical)
Ranked pairs (top 5, threshold 0):
  1. #0 ⬌ #1 : 1.0000 (identical)
  2. #0 ⬌ #2 : 0.0000 (different)
  3. #1 ⬌ #2 : 0.0000 (different)
```

Partially overlapping texts score mid-band (stop words are filtered before
scoring, exactly like `compare`):

```console
$ aranorm similar "الاقتصاد العالمي يشهد تحولات جذرية كبيرة" \
      "الاقتصاد العالمي يشهد تحولات رقمية هائلة" "الطقس جميل في دمشق اليوم"
Texts            : 3
Pairs compared   : 3
Duplicate pairs  : 0
Closest pair     : #0 ⬌ #1 — 53% (similar)
Ranked pairs (top 5, threshold 0):
  1. #0 ⬌ #1 : 0.5286 (similar)
  2. #0 ⬌ #2 : 0.0000 (different)
  3. #1 ⬌ #2 : 0.0000 (different)
```

#### `diff`

Token-level diff between two texts — explains *what* changed as an ordered
list of `equal` / `insert` / `delete` / `replace` operations.

```text
aranorm diff <source> <target> [--files SOURCE_FILE TARGET_FILE] [--json]
```

**Input.** Two positional texts, `--files SOURCE_FILE TARGET_FILE` (the full
content of each file), or stdin (first line = source, remaining lines =
target).

**Output.** Human mode prints identity, the similarity ratio, source/target
token counts, inserted/deleted/replaced/unchanged counters and every
non-equal edit. JSON mode returns the full report: `diff` operations with
`before`/`after` token lists, `similarity_ratio`, all four counters, and both
token sequences.

```console
$ aranorm diff "أنا سعيد جداً بالنجاح" "أنا فرحان بالنجاح"
Identical        : no
Similarity ratio : 0.5714
Tokens (src/tgt) : 4 / 3
Inserted         : 0
Deleted          : 0
Replaced         : 2
Unchanged        : 2
Edits            :
  - replace: [سعيد جداً] → [فرحان]
```

**Use case.** Diff a text against its normalized form to audit exactly what
a preset changed (here: `deep` strips the tanwīn diacritic):

```console
$ aranorm diff "أهلاً بكم!" "$(echo 'أهلاً بكم!' | aranorm normalize --preset deep)"
Identical        : no
Similarity ratio : 0.5000
Tokens (src/tgt) : 2 / 2
Inserted         : 0
Deleted          : 0
Replaced         : 1
Unchanged        : 1
Edits            :
  - replace: [أهلاً] → [اهلا]
```

### Sentiment & emotions

#### `sentiment`

Polarity analysis (`positive` / `negative` / `neutral`) with matched words.
Since 1.32.0 the handler routes through the top-level `sentiment()`
one-call surface — same engine, no drift.

```text
aranorm sentiment [text?] [-f FILE] [--json]
```

**Input.** Positional text → `--file` (**line-oriented**, one text per line) →
stdin (line-oriented).

**Output.** Human mode prints, per text, a preview, the labeled sentiment, a
signed score with confidence, and the positive/negative words found. JSON mode
prints an array of per-text result objects.

```console
$ aranorm sentiment "هذا المنتج رائع جداً وممتاز"
Text      : هذا المنتج رائع جداً وممتاز
Sentiment : ✓ Positive
Score     : +1.000  (confidence 52%)
Positive  : رائع
```

#### `emotions`

Eight-emotion detection: joy, sadness, anger, fear, surprise, disgust,
trust, hope.

```text
aranorm emotions [text?] [-f FILE] [--json]
```

**Input.** Positional text → `--file` (**full content**) → stdin.

**Output.** Human mode prints the dominant emotion with confidence, per-emotion
counts, and the matched words per emotion. JSON mode returns the full emotion
result object.

```console
$ aranorm emotions "أشعر بالخوف والرعب من هذا الموقف المرعب المخيف"
Dominant emotion : fear (confidence 1.0000)
Counts           : joy=0, sadness=0, anger=0, fear=4, surprise=0, disgust=0, trust=0, hope=0
Matched words    : fear: بالخوف, والرعب, المرعب, المخيف
```

Since 1.34.0 the matching is **prefix-aware**: clitic-glued forms like
`بالخوف` (ب + الخوف), `والرعب` (و + الرعب) and `المخيف` (ال + مخيف) now
match their bare lexicon stems too — before 1.34.0 only the bare form
`المرعب` matched. See the [assessment guide](assessment.md) for the
full contract.

### Content extraction

#### `keywords`

Keyword extraction per text. Since 1.32.0 the handler routes through
the top-level `keywords()` one-call surface — same engine, no drift.

```text
aranorm keywords [text?] [-f FILE] [--top-n N] [--json]
```

**Options.** `--top-n N` — number of keywords to return (default `10`).

**Input.** Positional text → `--file` (**line-oriented**) → stdin.

**Output.** Human mode prints a text preview and its comma-separated keywords
per input line. JSON mode prints an array of objects with `text_preview`,
`keywords`, `keyword_count`, and `coverage_ratio`.

```console
$ aranorm keywords --top-n 3 "الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المتعاقبة"
Text    : الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المتعاقبة
Keywords: الاقتصاد, تحولات, جذرية
```

#### `summarize`

Extractive summarization.

```text
aranorm summarize [text?] [-f FILE] [--max-sentences N] [--ratio F] [--json]
```

**Options.** `--max-sentences N` — maximum sentences in the summary
(default `3`). `--ratio F` — target fraction of the document to keep
in `(0, 1]`; overrides `--max-sentences` (since 1.31.0).

**Input.** Positional text → `--file` (**full content**) → stdin.

**Output.** Human mode prints the compression ratio, top keywords, and the
summary text. JSON mode returns `summary`, `original_sentences`,
`summary_sentences`, `compression_ratio`, and `top_keywords`.

```console
$ aranorm summarize --max-sentences 2 "يعتبر التعليم أساس التقدم في المجتمعات. وبناء عليه تنهض الأمم وتتطور. كما أن التعليم يفتح آفاق المستقبل للشباب. لكن الجهل يؤدي إلى التخلف. لذلك تستثمر الدول في التعليم."
Compression : 5 → 2 sentences (39%)
Keywords    : يعتبر, أساس, التقدم, المجتمعات, وبناء

Summary:
يعتبر التعليم أساس التقدم في المجتمعات. وبناء عليه تنهض الأمم وتتطور.
```

```console
$ aranorm summarize --ratio 0.5 "العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. من جد وجد. ومن زرع حصد. النجاح يحتاج صبراً. الصبر مفتاح الفرج."
Compression : 7 → 4 sentences (57%)
Keywords    : نور, يفتح, العقل, أبواب, الفهم

Summary:
العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. من جد وجد.
```

#### `entities`

Named entity extraction: persons, locations, organizations, money, dates,
phone numbers. Since 1.36.0 the command routes through the one-call
`entities()` surface — same engine as the top-level import and the
`analyze_entities` one-shot, zero drift (see [understanding.md](understanding.md)).

```text
aranorm entities [text?] [-f FILE] [--json]
```

**Input.** Positional text → `--file` (**full content**) → stdin.

**Output.** Human mode prints per-type counts and each entity as
`[type] text (start:end)` character spans. JSON mode returns the full entity
result object.

```console
$ aranorm entities "التقى الرئيس عبد الفتاح السيسي في القاهرة مع وفد سعودي."
Entities    : 2
Persons     : 1
Locations   : 1
...
Detected entities:
  [person] عبد الفتاح السيسي (13:30)
  [location] القاهرة (34:41)
```

#### `topics`

Topic classification across 13 domains: news, social, legal, medical,
religious, sport, technology, economy, education, history, environment,
culture, community. Since 1.36.0 the command routes through the one-call
`topics()` surface — same engine as the top-level import and the
`analyze_topics` one-shot, zero drift (see [understanding.md](understanding.md)).

```text
aranorm topics [text?] [-f FILE] [--json]
```

**Input.** Positional text → `--file` (**full content**) → stdin.

**Output.** Human mode prints the primary topic, its score and confidence, the
topic-word coverage, and the ranked top topics. JSON mode returns the full
classification result.

```console
$ aranorm topics "ارتفعت أسعار النفط في الأسواق العالمية بعد اجتماع أوبك"
Primary topic : economy
Score         : 1.4
...
```

#### `numbers`

Numeric expression extraction & classification — Western and Arabic-Indic
digits, written-out numbers, percentages, and currencies. Since 1.41.0 this
handler routes through the one-call `numbers()` surface — CLI output and
the surface never disagree (full guide: [signals.md](signals.md)).

```text
aranorm numbers [text?] [-f FILE] [--json]
```

**Input.** Positional text → `--file` (**full content**) → stdin.

**Output.** Human mode prints counts per numeric category, whether digit
systems are mixed, the numeric density, and the extracted spans with their
category. JSON mode returns the full numeric result object.

```console
$ aranorm numbers "حققت الشركة أرباحاً بلغت ١٢ مليون دولار بنسبة نمو 15٪"
Western     : 1   Arabic-Indic : 1
Written     : 2   Percentages  : 1
Currency    : 1   Mix systems  : True
Density     : 0.5000
  western_digits   '15'
  arabic_indic_digits '١٢'
  currency         'مليون دولار'
```

#### `dates`

Arabic calendar-date extraction — Hijri and Gregorian dates written in
Arabic plus numeric triplets, each converted to the other calendar's ISO
form via the deterministic tabular (Kuwaiti) civil calendar. Since 1.41.0
this handler routes through the one-call `dates()` surface — CLI output and
the surface never disagree (full guide: [signals.md](signals.md)).

```text
aranorm dates [text?] [-f FILE] [--json]
```

**Input.** Positional text → `--file` (**full content**) → stdin.

**Output.** Human mode prints the date count broken down by calendar kind
(`hijri` / `gregorian` / `numeric`), the distinct years found, and every
date with both ISO conversions and its note (e.g. the ±1-day tabular
caveat). JSON mode returns the full date result object.

```console
$ aranorm dates "بدأ العمل في 15 مارس 2024، وأُعاد الاجتماع في ٢٧ رمضان ١٤٤٧هـ، والموعد النهائي 2027-01-05."
Dates       : 3   (hijri=1  gregorian=1  numeric=1)
Words       : 15
Years       : 1447, 2024, 2027
  gregorian  '15 مارس 2024' → greg 2024-03-15 / hijri 1445-09-05  (tabular conversion ±1 day)
  hijri      '٢٧ رمضان ١٤٤٧هـ' → greg 2026-03-16 / hijri 1447-09-27  (tabular conversion ±1 day)
  numeric    '2027-01-05' → greg 2027-01-05 / hijri 1448-07-26  (tabular conversion ±1 day)
```

Numeric triplets accept both orders: a leading 3–4 digit component is read
as the year (`2026-12-09`), otherwise day-first is assumed (`05/01/2027`)
and flagged in the note. Ambiguous all-small triplets (`15/3/26`) get a
day-first + two-digit-year note. See [Dates guide](dates.md) for the full
analyzer API, conversion windows, and edge-case behaviour.

#### `extract`

Structured entity extraction — the opposite of cleaning: pull URLs,
emails, HTML, mentions, hashtags, emojis, Arabizi tokens and digit runs
out of Arabic text as records with exact offsets. Same patterns as the
processors and `diagnose()`, so what is extracted is what the engine
would remove (since 1.28.0).

```text
aranorm extract [text?] [-f FILE] [-k KINDS] [--json]
```

**Input.** Positional text → `--file` (**full content**) → stdin.

**Output.** Human mode prints the entity count grouped by kind, each
entity as `'value' @ [start:end]` plus its context snippet. JSON mode
returns the full `ExtractResult.to_dict()` structure (`text`, `count`,
`kinds_found`, `entities[]`). Kinds: `urls`, `emails`, `html`,
`mentions`, `hashtags`, `emojis`, `arabizi`, `numbers`; an unknown
`--kinds` name is rejected with the API's `ConfigurationError` message.

```console
$ aranorm extract "راسلني على info@site.com أو زر https://site.com #تقنية"
Entities : 3
  urls:
    'https://site.com' @ [31:47]
      context: 'com أو زر https://site.com #تقنية'
  emails:
    'info@site.com' @ [11:24]
      context: 'اسلني على info@site.com أو زر htt'
  hashtags:
    '#تقنية' @ [48:54]
      context: '/site.com #تقنية'
```

```console
$ aranorm extract "السعر ٥٦ ريالاً والوزن ٧٥ كغم" -k numbers
Entities : 2
  numbers:
    '٥٦' @ [6:8]
      context: 'السعر ٥٦ ريالاً وا'
    '٧٥' @ [23:25]
      context: 'اً والوزن ٧٥ كغم'
```

Entities are disjoint by construction — the digits inside
`http://a.io/2026` belong to the URL, and `7abibi` is one Arabizi
entity, not a number plus a word. See the
[One-call extraction guide](extract.md) for the API record types,
ownership rules and FAQ.

#### `redact`

Privacy masking — the twin of `extract`: mask what the engine detects
instead of returning it. Every entity span is replaced with a stable,
AI-friendly token from `REDACT_TOKENS` (`[URL]`, `[EMAIL]`, `[HTML]`,
`[MENTION]`, `[HASHTAG]`, `[EMOJI]`, `[ARABIZI]`, `[NUMBER]`), so the
redacted text still reads like a sentence and downstream models still
see "one email, one URL" without the raw values (since 1.29.0).

```text
aranorm redact [text?] [-f FILE] [-k KINDS] [-r REPLACEMENT] [--json]
```

**Input.** Positional text → `--file` (**full content**) → stdin.

**Output.** Human mode prints the replacement count, the redacted text
and each token as `kind: 'original' -> token @ [start:end]`. JSON mode
returns the full `RedactResult.to_dict()` structure (`text`,
`redacted`, `count`, `kinds_redacted`, `tokens[]`). Default tokens are
per kind; `-r` replaces *every* entity with one uniform string; kinds
mirror `extract` and an unknown `--kinds` name is rejected with the
API's `ConfigurationError` message.

```console
$ aranorm redact "راسلني على info@site.com أو زر https://site.com #تقنية 😊"
Redacted : 4
راسلني على [EMAIL] أو زر [URL] [HASHTAG] [EMOJI]
Replacements:
  emails: 'info@site.com' -> [EMAIL] @ [11:24]
  urls: 'https://site.com' -> [URL] @ [31:47]
  hashtags: '#تقنية' -> [HASHTAG] @ [48:54]
  emojis: '😊' -> [EMOJI] @ [55:56]
```

```console
$ aranorm redact "تواصل @admin على a@b.com" -r █
Redacted : 2
تواصل █ على █
Replacements:
  mentions: '@admin' -> █ @ [6:12]
  emails: 'a@b.com' -> █ @ [17:24]
```

Detection is delegated to `extract` — no second pattern path, zero
drift; offsets satisfy `text[start:end] == original` so masking is
fully auditable, and keeping the `tokens` list makes it reversible.
See the [One-call redaction guide](redact.md) for the API records,
override knobs and FAQ.

### Linguistic analysis

#### `pronouns`

Clitic & attached-pronoun decomposition. Since 1.41.0 the engine handles
fully-vocalized tokens correctly (the Arabic check runs on the
diacritic-stripped form, so `كتابُهم` decomposes instead of being reported
as non-Arabic); the one-call `pronouns()` surface is the whole-text
counterpart with offset-addressable mentions (full guide:
[signals.md](signals.md)).

```text
aranorm pronouns [text?] [-f FILE] [--json]
```

**Input.** Positional word/text → `--file` (**one word per line**) → stdin
(one word per line).

**Output.** Human mode prints one line per token:
`token -> stem='…' [role] prefix=[…] suffix=[…]`. JSON mode prints an array of
per-token decomposition objects.

```console
$ aranorm pronouns "كتابهم"
كتابهم -> stem='كتاب' [ضمير الغائبين الجمع المتصل]  prefix=[] suffix=['هم']
```

(The bracketed role is the attached pronoun's grammatical description.)

#### `idioms`

Idiom and fixed-expression detection.

```text
aranorm idioms [text?] [-f FILE] [--json]
```

Since 1.42.0 this command routes through the one-call `idioms()` surface — zero drift with the Python API.

**Input.** Positional text → `--file` (**full content**) → stdin.

**Output.** Human mode prints the idiom count and each idiom as
`[category] text -> canonical (start:end)`. JSON mode returns the full idiom
result object.

```console
$ aranorm idioms "الحمد لله هذا من فضل ربي، وسأعود مرة أخرى بإذن الله"
Idioms found : 3 (3 unique)

Detected idioms:
  [دعاء] الحمد لله -> الحمد لله (0:9)
  [تكرار] مرة أخرى -> مرة أخرى (33:41)
  [دعاء] بإذن الله -> بإذن الله (42:51)
```

#### `roots`

Trilateral-root derivation density profile. Since 1.39.0 this handler routes
through the one-call `roots()` surface — CLI output, `roots(text).to_dict()`
and `analyze_root_density(text).to_dict()` can never disagree (full guide:
[lexis.md](lexis.md)).

```text
aranorm roots [text?] [-f FILE] [--json]
```

**Input.** Positional text → `--file` (**full content**) → stdin.

**Output.** Human mode prints the root count, unique roots, a diversity index
with label, the hapax ratio, and the most frequent root. JSON mode returns the
full root-density result object.

```console
$ aranorm roots "الكتاب مكتوب والكاتب يكتب كتابة جميلة"
Unique roots : 2
Diversity    : 0.5000 (moderate)
Top root     : كتب (x3)
```

#### `complexity`

Morphological complexity and word-length profile. Since 1.39.0 this handler
routes through the one-call `complexity()` surface — CLI output,
`complexity(text).to_dict()` and `analyze_complexity(text).to_dict()` can
never disagree (full guide: [lexis.md](lexis.md)).

```text
aranorm complexity [text?] [-f FILE] [--json]
```

**Input.** Positional text → `--file` (**full content**) → stdin.

**Output.** Human mode prints a complexity label, average and maximum word
length, the fused-token ratio (words with attached clitics), the word count,
and the word-length distribution. JSON mode returns the full complexity
result object.

```console
$ aranorm complexity "وبالعمل نحقق أحلامنا الكبيرة"
Label           : complex
Avg word length : 6.25
Fused ratio     : 0.7500
Distribution    : 4 letters→1, 7 letters→3
```

### Rhetoric, style & discourse

All commands in this group take `[text?] [-f FILE] [--json]` and read
`--file` as **full content**, falling back to full-content stdin. Human mode
prints a labeled report; `--json` prints the analyzer's result object.

#### `rhythm`

Rhythmic pattern analysis — sajʿ (rhymed prose), parallel balance, repetition,
and poetic line structure. Since 1.38.0 this handler routes through the
one-call `rhythm()` surface — CLI output, `rhythm(text).to_dict()` and
`analyze_rhythm(text).to_dict()` can never disagree (full guide:
[rhetoric.md](rhetoric.md)).

```text
aranorm rhythm [text?] [-f FILE] [--json]
```

Human output: sentence/word counts, a rhythm index with label, sajʿ signal
count, parallel balance, repetition density, poetic line ratio, and up to five
detected sajʿ pairs with their shared stem.

```console
$ aranorm rhythm "البحرُ هائجٌ، والموجُ لائجٌ، والريحُ عاصفةٌ، والنجمُ طالعٌ"
Rhythm idx  : 0.4000 (rhythmic)
Saj signals : 1
  saj' pair : 'البحرُ هائجٌ' ≈ 'والموجُ لائجٌ' (ائج)
```

#### `figurate`

Rhetorical figure detection — simile (تشبيه), antithesis (طباق), synonymy
(ترادف), and refrain/epizeuxis (تكرار). Since 1.38.0 this handler routes
through the one-call `figurate()` surface — CLI output,
`figurate(text).to_dict()` and `analyze_figurative(text).to_dict()` can
never disagree (full guide: [rhetoric.md](rhetoric.md)). 1.38.0 also fixes
the `tashbih` occurrence `end` offset (used to be bridge end + 80, could
exceed the input length) and makes the `figures` list order deterministic
(first-occurrence order).

```text
aranorm figurate [text?] [-f FILE] [--json]
```

Human output: a figure index with label, detected figure names, per-figure
counts, refrain words, and up to five located occurrences.

```console
$ aranorm figurate "العلم نور والجهل ظلام، وهو كالشمس في السماء"
Figure idx  : 0.3150 (moderate)
Figures     : tashbih, tibaq
Counts      : simile=1 tibaq=1 taraduf=0 takrir=0
  occurrence: tashbih (كالشمس, السماء)
  occurrence: tibaq (نور, ظلام)
```

#### `contrast`

Antonym pair detection (طباق / تضاد). Since 1.43.0 this handler routes
through the one-call `contrast()` surface — CLI output,
`contrast(text).to_dict()` and `analyze_contrast(text).to_dict()` can
never disagree (full guide: [textanalysis.md](textanalysis.md)). 1.43.0
also fixes the digit-glued member miss: `الخير2020` now matches its
lexicon entry like `الخير` always did.

```text
aranorm contrast [text?] [-f FILE] [--json]
```

Human output: a label, the number of contrast pairs (total and unique), the
contrast density, and each pair rendered as `a ⬌ b`.

```console
$ aranorm contrast "الحياة والاختبار، والنور والظلام، والخير والشر"
Label          : contrastive
Contrast pairs : 2
  - والنور ⬌ والظلام @ 25
  - والخير ⬌ والشر @ 41
```

#### `report`

The composite full-picture digest in one command — statistics, sentiment,
emotion, topic, entities, keywords, readability, style and the extractive
summary. Since 1.44.0 this handler routes through the one-call `report()`
surface — CLI output and `report(text).to_dict()` can never disagree
(full guide: [reporting.md](reporting.md)).

```text
aranorm report [text?] [-f FILE] [--top-n N] [--max-sentences N] [--json]
```

Human output: eleven digest rows (words, sentences, complexity,
sentiment, dominant emotion, topic, entities by class, keywords,
readability, style, summary). `--json` emits the exact `to_dict()`
payload including the `overview` digest.

```console
$ aranorm report "فاز المنتخب"
Words            : 2
Sentences        : 1
Complexity       : moderate
Sentiment        : positive (0.9000)
Dominant emotion : neutral (0.0000)
Topic            : sport (1.0000)
Entities         : 0
Keywords         : ['المنتخب', 'فاز']
Readability      : easy (70.00)
Style            : digital
Summary          : فاز المنتخب
```

#### `rquestions`

Rhetorical and interrogative question detection. Since 1.40.0 this handler
routes through the one-call `rquestions()` surface — CLI output,
`rquestions(text).to_dict()` and `analyze_rquestions(text).to_dict()` can
never disagree (full guide: [discourse.md](discourse.md)). 1.40.0 also
confirms the `ألم` / `ألا` inversion heads on any following word, so the
classical forms `ألم تروا` / `ألا ترى` are now detected.

```text
aranorm rquestions [text?] [-f FILE] [--json]
```

Human output: the question count with label, inversion vs. direct question
counts, rhetorical marker count, question density per 100 words, and up to ten
located questions with type and span.

```console
$ aranorm rquestions "أليس العلمَ نوراً؟ وهل يجهل قيمته عاقل؟"
Questions    : 2 (interrogative-rich)
Inversion    : 1   Direct       : 0   Markers      : 1
  [inversion] أليس (0:4)
```

#### `anaphora`

Anaphora and cross-sentence cohesion analysis. Since 1.40.0 this handler
routes through the one-call `anaphora()` surface — CLI output,
`anaphora(text).to_dict()` and `analyze_anaphora(text).to_dict()` can never
disagree (full guide: [discourse.md](discourse.md)).

```text
aranorm anaphora [text?] [-f FILE] [--json]
```

Human output: a label; counts of attached, independent, demonstrative, and
relative references; lexical re-mentions; a cohesion score; reference density
per 100 words; and sentence/word counts.

```console
$ aranorm anaphora "زار أحمد المتحف ثم اشترى تذكرة وعاد إلى بيته مسروراً"
Label        : moderate
Attached     : 1   Independent  : 0
Cohesion     : 0.1500
```

#### `wordplay`

Arabic wordplay detection — jinās (paronomasia), saj' (rhymed prose) and
puns, using normalised phonetic skeletons.

```text
aranorm wordplay [text?] [-f FILE] [--json]
```

Human output: a label (`playful` / `moderate` / `literal`), paronomasia and
jinās tām pair counts, saj' line count, pun-word count, wordplay density per
100 words, and every detected pair.

```console
$ aranorm wordplay "العلم يبني صاحبه، والعمل يرفع صاحبه"
Label            : moderate
Paronomasia pairs: 1
Jinās tām pairs  : 1
Saj' lines       : 0
Pun words        : 0
Wordplay density : 16.6667 per 100 words
Words            : 6
  - العلم ⬌ والعمل
```

Saj' (rhymed prose) is detected across sentence-final repetitions:

```console
$ aranorm wordplay "مرّت السنون ورد. ثم جاءت الأخبار وسرد. ولم يبقَ إلا الفرد."
Label            : playful
Paronomasia pairs: 0
Jinās tām pairs  : 0
Saj' lines       : 3
Pun words        : 0
Wordplay density : 8.3333 per 100 words
Words            : 12
```

With `--json` the payload carries `mentions` (with `kind`, `pair` and
character offsets), `paronomasia_pairs`, `tamm_pairs`, `saj_lines`,
`pun_words`, `wordplay_density`, `label` and `word_count`. Since 1.35.0
the command routes through the one-call surface `wordplay()` (importable
from the top level) — the same engine as the `analyze_wordplay` one-shot
in `aranorm.analysis`, zero drift
(see the [rhetorical section](analysis.md#10-rhetorical-analysis) of the
analysis guide and the [wordplay guide](wordplay.md)).

#### `quotation`

Quotation environment analysis — direct speech, reported speech, citations.
Since 1.40.0 this handler routes through the one-call `quotation()` surface
— CLI output, `quotation(text).to_dict()` and
`analyze_quotations(text).to_dict()` can never disagree (full guide:
[discourse.md](discourse.md)).

```text
aranorm quotation [text?] [-f FILE] [--json]
```

Human output: the quotation ratio with label, per-type counts, partial
quotation count, and up to eight quoted spans with category.

```console
$ aranorm quotation 'قال المدير: "سنطلق المشروع قريباً" ثم غادر القاعة'
Quotation    : 0.3750 (partially_quoted)
Types        : standard_quotes=1
  standard_quotes  '"سنطلق المشروع قريباً"'
```

#### `loans`

Loanword (Arabicised borrowings) and Latin-script fragment detection. Since
1.39.0 this handler routes through the one-call `loans()` surface — CLI
output, `loans(text).to_dict()` and `analyze_loanwords(text).to_dict()` can
never disagree. 1.39.0 also strips the definite article `ال` (and one glued
conjunction on top of it) before dictionary lookup, so `التليفون` /
`التلفزيون` / `والراديو` are detected (full guide: [lexis.md](lexis.md)).

```text
aranorm loans [text?] [-f FILE] [--json]
```

Human output: loanword count and ratio, Latin token count and ratio, a
foreign-density label, sample words, and up to eight spans with category.

```console
$ aranorm loans "الموضوع نورمال تماماً وأوكيه"
Loanwords    : 2 (0.5000)
Latin        : 0 (0.0000)
Density      : 0.5000 (loanwords)
Samples      : نورمال, أوكيه
  transliterated_loan 'نورمال'
  transliterated_loan 'وأوكيه'
```

#### `fillers`

Filler phrase and word-repetition detection. Since 1.39.0 this handler routes
through the one-call `fillers()` surface — CLI output, `fillers(text).to_dict()`
and `analyze_fillers(text).to_dict()` can never disagree. 1.39.0 also fixes
the span offsets: matching maps normalised hits back onto source coordinates,
so every span slices the real text (`text[span.start:span.end] == span.text`)
even when diacritics appear earlier in the input, and the longest lexicon
match at a site wins (الحقيقة أن over the contained الحقيقة) (full guide:
[lexis.md](lexis.md)).

```text
aranorm fillers [text?] [-f FILE] [--json]
```

Human output: a label, filler phrase count, repetition count, both densities,
and the located filler and repetition spans with offsets.

```console
$ aranorm fillers "يعني بصراحة الموضوع يعني بصراحة ممتاز جداً جداً"
Label             : filler_heavy
Filler phrases    : 4
Repetitions       : 2
  filler  : 'يعني' @ 0
  filler  : 'صراحة' @ 6
  repeat  : 'جداً' @ 43
```

#### `coherence`

Deterministic coherence score across four weighted axes: lexical repetition,
connectors, sentence balance, and topic consistency. Since 1.40.0 this
handler routes through the one-call `coherence()` surface — CLI output,
`coherence(text).to_dict()` and `analyze_coherence(text).to_dict()` can
never disagree (full guide: [discourse.md](discourse.md)).

```text
aranorm coherence [text?] [-f FILE] [--json]
```

Human output: the score with label, sentence count, connective count, and a
weighted per-axis breakdown.

```console
$ aranorm coherence "يعتبر التعليم أساس التقدم. وبناء عليه تنهض الأمم. كما أن التعليم يفتح آفاق المستقبل"
Score      : 0.1600 (fragmented)
Sentences  : 3
Connectives: 0

Axis breakdown:
  lexical_repeat       0.0000 (weight 0.35)
  connectors           0.0000 (weight 0.25)
  sentence_balance     0.9275 (weight 0.15)
  topic_consistency    0.0833 (weight 0.25)
```

#### `style`

Register analysis: formal / colloquial / digital signals. Since 1.37.0
this handler routes through the one-call `style()` surface — CLI output,
`style(text).to_dict()` and `analyze_style(text).to_dict()` can never
disagree (full guide: [style.md](style.md)).

```text
aranorm style [text?] [-f FILE] [--json]
```

Human output: the style index with label, the three signal scores, matched
formal and colloquial words, elongations, and the emoji count.

```console
$ aranorm style "علاوةً على ذلك، ينبغي الإشارة إلى أن الوزارة أعلنت في بيان رسمي"
Style index : 0.0375 (semi_formal)
Formal      : 0.0833   Colloquial  : 0.0000   Digital     : 0.0000
Formal words: علاوة
```

#### `freqprofile`

Vocabulary frequency & diversity profile.

```text
aranorm freqprofile [text?] [-f FILE] [--top-n N] [--json]
```

Since 1.42.0 this command routes through the one-call `wordfreq()` surface — zero drift with the Python API.

**Options.** `--top-n N` — number of top words to list (default `10`).

Human output: token and type counts, TTR, corrected TTR, root TTR, lexical
density, the fitted Zipf exponent (when available), and a ranked top-words
table with relative frequencies.

```console
$ aranorm freqprofile --top-n 3 "اللغة العربية لغة غنية واللغة العربية لغة عريقة واللغة جميلة"
Tokens         : 10
Unique types   : 7
TTR            : 0.7000
Corrected TTR  : 2.2136
Root TTR       : 0.8451

Top words:
  #1   العربيه         x2    (20.00%)
```

#### `textprofile`

Composite one-pass profiling across a 22-axis report; by default it runs
sentiment, coherence, quality, readability, style, emotions, word frequency,
and topics axes together.

```text
aranorm textprofile [text?] [-f FILE] [--axes AXIS ...] [--json]
```

Since 1.42.0 the default (no `--axes`) run routes through the one-call `profile()` surface — zero drift with the Python API; `--axes` keeps the subset engine path.

**Options.** `--axes AXIS ...` — restrict the report to a subset of axes,
chosen from: `sentiment`, `coherence`, `quality`, `readability`, `style`,
`emotions`, `word_frequency`, `topics`. Omit the flag for the full report.

Human output: the text preview, one labeled line per axis, and an insights
section with rule-based cross-signal notes (messages are printed in Arabic).

```console
$ aranorm textprofile --axes sentiment style quality "المقال رائع ومكتوب بأسلوب أكاديمي دقيق"
Text     : المقال رائع ومكتوب بأسلوب أكاديمي دقيق
sentiment       positive
style           0.5412 (formal)
quality         good

Insights:
  [high_quality_positive] جودة النص مرتفعة والنبرة محايدة أو إيجابية.
```

### Quality & spelling

#### `quality`

Composite text quality score (0–100) built from 8 weighted components:
spelling, consistency, lexical balance, readability, diacritics, rhetorical
richness, structural balance, and rhetorical depth.

```text
aranorm quality [text?] [-f FILE] [--json]
```

Since 1.42.0 this command routes through the one-call `quality()` surface — zero drift with the Python API.

**Input.** Positional text → `--file` (**full content**) → stdin.

**Output.** Human mode prints the total score out of 100 with a label, each
component's score and weight, detected issues, and suggestions. JSON mode
returns the full quality result object.

```console
$ aranorm quality "شكرا جزيلا علي الحضور ونتمني لكم التوفيق"
Quality score : 77.38/100 (good)

Components:
  spelling: 74.1 (weight 26%)
  consistency: 95.0 (weight 22%)
  ...

Suggestions:
  * Fix 1 spelling issue(s): علي → على
```

#### `spelling`

Arabic spelling report with suggested corrections. Since 1.41.0 this
handler routes through the one-call `spelling()` surface — CLI output and
the surface never disagree (full guide: [signals.md](signals.md)).

```text
aranorm spelling [text?] [-f FILE] [--json]
```

**Input.** Positional text → `--file` (**full content**) → stdin.

**Output.** Human mode prints the original and corrected text, total words,
issue counts (total and unique), the correct ratio, each correction as
`word -> replacement (xcount, category)`, and the category distribution.
JSON mode returns the full spelling report object.

```console
$ aranorm spelling "شكرا جزيلا علي الحضور ونتمني لكم التوفيق"
Original   : شكرا جزيلا علي الحضور ونتمني لكم التوفيق
Corrected  : شكراً جزيلا على الحضور ونتمني لكم التوفيق
Words      : 7
Issues     : 1 (1 unique)
Correct    : 86%

Corrections:
  علي -> على (x1, alef)
```

---

## Stop words

### `stopwords`

Stop-word analysis for a single text, with four modes and four scopes.

```text
aranorm stopwords <text> [--mode {remove,extract,highlight,count}]
                  [--scope {universal,msa_only,dialect_aware,custom}] [--json]
```

**Options**

| Flag | Default | Description |
|------|---------|-------------|
| `--mode` | `remove` | `remove` — return the text without stop words; `extract` — list the stop words found; `highlight` — mark stop words inside the text; `count` — count occurrences. |
| `--scope` | `universal` | `universal` — all built-in lists (2,295 terms); `msa_only` — Modern Standard Arabic lists only; `dialect_aware` — include dialectal stop words (Gulf, Egyptian, Levantine, …); `custom` — user-defined registry lists. |

**Input.** Required positional `text` — no file or stdin support. For bulk
stop-word work, pipe texts through `normalize --stop-words` or use
`corpus`.

**Output.** Human mode prints the original text, the processed text, the
sorted stop words found, and the `count / total (percentage)` line. JSON mode
returns `original`, `processed`, `stop_words_found`, and `stats`.

```console
$ aranorm stopwords "أنا سعيد جداً اليوم لأنني نجحت في الاختبار"
Original  : أنا سعيد جداً اليوم لأنني نجحت في الاختبار
Cleaned   : سعيد لانني نجحت الاختبار
Stop words: اليوم, انا, جدا, في
Count     : 4 / 8 (50.0%)
```

```console
$ aranorm stopwords --mode count --scope msa_only "وفي هذا اليوم من الله" --json
```

The size of every stop-word list (msa, egy, glf, lev, …) can be inspected with
[`aranorm info`](#info).

---

## Batch processing

### `batch`

Bulk normalization with export to CSV, JSON, or JSONL.

```text
aranorm batch -f FILE [-o OUTPUT] [--format {csv,json,jsonl}]
              [--preset PRESET] [--workers N] [--batch-size N] [--stream]
              [--skip-errors] [--progress] [--emit-steps-trace]
              [--retry] [--max-retries N]
```

**Options**

| Flag | Default | Description |
|------|---------|-------------|
| `-f, --file FILE` (required) | — | Input file, **one text per line**; empty lines are skipped. |
| `-o, --output FILE` | stdout | Export file. CSV files are written as UTF-8 with BOM; JSON/JSONL as plain UTF-8. |
| `--format {csv,json,jsonl}` | `jsonl` | Export format. `jsonl` writes one JSON object per input line, `json` a single array, `csv` a spreadsheet. |
| `--preset {light,standard,deep,social_media}` | `standard` | Normalization preset (same meanings as [`normalize`](#normalize)). |
| `--workers N` | `1` | Number of parallel workers. |
| `--batch-size N` | `32` | Maximum inputs kept in flight at once. |
| `--stream` | off | Process and export incrementally without loading the whole file into memory (constant-memory mode). Cannot be combined with `--retry`. |
| `--skip-errors` | off | Skip items that fail normalization (warning to stderr) instead of aborting the run. |
| `--progress` | off | Show progress reporting — a `tqdm` progress bar when installed, otherwise a plain console counter. |
| `--emit-steps-trace` | off | Include the per-processor trace in the export (opt-in). |
| `--retry` | off | Retry failed items with bounded retries. |
| `--max-retries N` | `3` | Maximum retries per item under `--retry`. |

**Output.** Exports one record per input line containing the original and
normalized text plus pipeline metadata (dialect, confidence, applied steps).
When `-o` is used, a `Wrote N results to FILE` confirmation is printed. If
items still fail after `--retry`, an error is printed to stderr and the exit
code is `2`.

**Examples**

Export a corpus to JSONL with 8 workers and a progress bar:

```console
$ aranorm batch -f corpus.txt -o normalized.jsonl --preset deep --workers 8 --progress
Wrote 12500 results to normalized.jsonl
```

Stream a very large file with constant memory, skipping bad lines:

```console
$ aranorm batch -f huge.txt --stream --skip-errors --format jsonl -o out.jsonl
```

CSV export for spreadsheets:

```console
$ aranorm batch -f corpus.txt -o results.csv --format csv --preset social_media
```

### `corpus`

Corpus-level stop-word & keyword analysis. One document per line.

```text
aranorm corpus -f FILE [--top-n N] [--json]
```

**Options.** `-f, --file FILE` (required, one document per line); `--top-n N`
number of top content words to report (default `10`).

**Output.** Human mode prints the document count, corpus stop-word ratio,
lexical diversity, the top content words, and the top stop words. JSON mode
returns `document_count`, `corpus_stop_word_ratio`, `lexical_diversity`,
`top_content_words`, and `top_stop_words`.

```console
$ aranorm corpus -f news.txt --top-n 15
Documents          : 420
Stop-word ratio    : 41.3%
...
```

### `overlap`

Pairwise lexical overlap and per-document distinctiveness (since 1.46.0).

```text
aranorm overlap -f FILE [--json]
```

**Input.** Required `--file`, one document per line (same convention as
`corpus`). Needs at least two non-blank documents.

**Output.** Human mode prints the document count, the average pairwise
overlap, the most/least similar pairs, the upper-triangular overlap
matrix and the per-document distinctiveness lines with each document's
unique words. JSON mode returns the full `to_dict()` payload plus the
`texts` array. Routes through the `overlap()` one-call surface — zero
drift.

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

### `batchreport`

Corpus-wide batch analysis report: quality bands, language/dialect mix,
spelling issues (since 1.48.0).

```text
aranorm batchreport -f FILE [--json]
```

**Input.** Required `--file`, one document per line (same convention as
`corpus`/`overlap`). Needs at least one non-blank document.

**Output.** Human mode prints the document count, word/char totals, the
average composite quality, the four quality bands, the script-level and
detector-level distributions, the readability average, the spelling issue
total with the vocabulary size, the corpus-wide top spelling corrections
(when any) and the recommendation list, then the one-line summary. JSON
mode returns the full `to_dict()` payload plus the `texts` array. Routes
through the `batch()` one-call surface — zero drift. Note: the pre-existing
`aranorm batch` command is the bulk normalizer (CSV/JSON/JSONL) and keeps
its meaning.

```console
$ aranorm batchreport -f corpus.txt
Documents        : 5
Words / chars    : 57 / 342
Avg quality      : 85.22/100
Quality bands    : excellent 0 · good 5 · fair 0 · poor 0
Languages        : {'arabic': 5}
Dialect labels   : {'arabic': 5}
Avg readability  : 68.29
Spelling issues  : 0 (unique words: 55)
Recommendations  :
  - A significant share of texts is hard to read — shorten sentences and simplify vocabulary.
Summary          : Corpus: 5 text(s), 57 words, avg quality 85.2/100 (0 spelling issue(s)).
```

### `dedupe`

Find exact & near-duplicate documents across a collection (since 1.49.0).

```text
aranorm dedupe -f FILE [-t THRESHOLD] [-n SHINGLES] [--json]
```

**Input.** Required `--file`, one document per line (same convention as
`batchreport`/`overlap`). Blank lines are skipped; needs at least one
non-blank document.

**Flags.** `--threshold/-t` sets the Jaccard similarity a pair needs to
be reported (default 0.85; `1.0` reports only exact duplicates).
`--shingles/-n` sets the word-shingle size (default 3). `--json` prints
the full `to_dict()` payload plus the `texts` array so every session is
reproducible.

**Output.** Human mode prints the document count, the threshold with the
shingle size, the exact + near pair totals, the pair list (best first,
top 10), the cluster list with the keep-representative, the redundant
text count, the recommendation list and the one-line summary. Routes
through the `dedupe()` one-call surface — zero drift. A missing file or
an out-of-range threshold exits 1 with the reason on stderr.

```console
$ cat docs.txt
العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة
العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة
ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته

$ aranorm dedupe -f docs.txt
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
```

### `search`

BM25 search: rank a corpus of documents against a query (since 1.50.0).

```text
aranorm search QUERY -f FILE [--top-n N] [--k1 X] [--b Y] [--keep-stopwords] [--json]
```

**Input.** Required positional `QUERY` and required `--file`, one document
per line (same convention as `dedupe`/`batchreport`). Blank lines are
skipped; needs at least one non-blank document.

**Flags.** `--top-n` caps the reported hits (default 5; `matched_docs`
always reports the full count). `--k1` and `--b` tune the BM25
term-frequency saturation and length normalization (defaults 1.5 and
0.75). `--keep-stopwords` keeps stop-word query terms (they are dropped
by default). `--json` prints the full `to_dict()` payload plus the
`texts` array so every session is reproducible.

**Output.** Human mode prints the document count, the verbatim query, the
canonical query terms, the echoed parameters, the total matched count,
the best-first hit list with scores, matched terms and original-text
snippets, the recommendation list and the one-line summary. Routes
through the `search()` one-call surface — zero drift. A missing file, an
empty query or an out-of-range parameter exits 1 with the reason on
stderr.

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

### `cluster`

Group a corpus of documents into deterministic vocabulary clusters (since 1.51.0).

```text
aranorm cluster -f FILE [--threshold T] [--keep-stopwords] [--json]
```

**Input.** `--file/-f` with one document per line (required).

**Output.** Human mode prints the document count, the threshold, the
cluster count with the grouped/singleton split and the largest group,
the above-threshold links with their Jaccard scores, the partition with
a representative, members and the characteristic-term label per group,
the recommendation list and the one-line summary. JSON mode echoes the
input texts alongside the full report payload. Routes through the
`cluster()` one-call surface — zero drift. A missing file or an
out-of-range threshold exits 1 with the reason on stderr.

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
```

### `topicsreport`

Corpus-wide topic classification (since 1.52.0).

```text
aranorm topicsreport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required).

**Output.** Human mode prints the document count, the dominant topic with its document count, the classified/unclassified split, the primary-topic distribution, the per-document verdict table (topic, score, confidence, top-3), the recommendation list and the one-line summary. JSON mode echoes the input texts alongside the full report payload. Routes through the `corpus_topics()` one-call surface — zero drift. A missing file exits 1 with the reason on stderr; blank lines are skipped.

```console
$ cat feed.txt
سجل اللاعب الهدف الحاسم في مباراة الأمس وفاز الفريق
تأهل النادي إلى نهائي الدوري بعد فوز مهم أمام الجمهور
ارتفعت أسهم البورصة هذا الأسبوع وأعلنت الشركات أرباحاً قياسية
المحكمة أصدرت حكماً بالبراءة بعد الاستماع لشهادة الشاهد
شكراً لكم على المتابعة

$ aranorm topicsreport -f feed.txt
Documents        : 5
Dominant topic   : sport (2 doc(s))
Classified       : 4 + 1 without topic evidence
Distribution     :
  sport       : 2
  economy     : 1
  legal       : 1
  general     : 1
Documents        :
  #0 — sport        score 2.55 confidence 1.00 top: sport, community, culture
  #1 — sport        score 3.95 confidence 1.00 top: sport, community, culture
  #2 — economy      score 2.70 confidence 1.00 top: economy, community, culture
  #3 — legal        score 1.35 confidence 1.00 top: legal, community, culture
  #4 — general      score 0.00 confidence 0.00 top: community, culture, economy
Recommendations  :
  - 1 document(s) showed no topic evidence — review them individually with analyze_topics() or seed domain terms via TopicClassifier.add_terms().
  - Mixed-topic corpus — route documents by their primary_topic, or group same-subject documents with cluster() and rank matches with search().
Summary          : Topics: 5 text(s) — dominant "sport" (2 doc(s), 40%), 4 classified + 1 without topic evidence.
```

### `timeline`

Corpus-wide temporal timeline (since 1.53.0).

```text
aranorm timeline -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required).

**Output.** Human mode prints the document count, the total date count with the dated/undated split, the earliest-to-latest Gregorian ISO span, the peak year with its date count, the ascending year distribution, the ascending month distribution, the per-document evidence table (date count, years, ISO dates), the recommendation list and the one-line summary. JSON mode echoes the input texts alongside the full report payload. Routes through the `timeline()` one-call surface — zero drift. A missing file exits 1 with the reason on stderr; blank lines are skipped.

```console
$ cat corpus.txt
أعلنت الوزارة في 15 مارس 2024 عن خطة جديدة للطاقة المتجددة
وصل الحجاج في 10 محرم 1446هـ إلى المدينة المنورة
أقيم المؤتمر في 2023/11/02 بحضور رسمي واسع
انطلقت البطولة يوم 5 يناير 2025 على الملاعب المحلية
نشر التقرير السنوي في 2024/06/18 بعد مراجعة شاملة
شكراً لكم على المتابعة

$ aranorm timeline -f corpus.txt
Documents        : 6
Total dates      : 5 (5 dated + 1 without date evidence)
Span             : 2023-11-02 to 2025-01-05
Peak year        : 2024 (2 date(s))
Year counts      :
  1446: 1
  2023: 1
  2024: 2
  2025: 1
Month counts     :
  2023-11: 1
  2024-03: 1
  2024-06: 1
  2024-07: 1
  2025-01: 1
Documents        :
  #0 — 1 date(s) years: [2024] iso: [2024-03-15]
  #1 — 1 date(s) years: [1446] iso: [2024-07-17]
  #2 — 1 date(s) years: [2023] iso: [2023-11-02]
  #3 — 1 date(s) years: [2025] iso: [2025-01-05]
  #4 — 1 date(s) years: [2024] iso: [2024-06-18]
  #5 — 0 date(s) years: - iso: [no date evidence]
Recommendations  :
  - 1 document(s) carry no date evidence — review them individually with analyze_dates().
  - Wide temporal span (1446-2025) — bucket documents by year from year_counts, drill into months with month_counts, or group same-period documents with cluster().
Summary          : Timeline: 6 text(s) — 5 date(s) across 4 year(s), spanning 2023-11-02 to 2025-01-05; peak year 2024 (2); 5 dated + 1 without date evidence.
```

### `sentimentreport`

Corpus-wide sentiment (since 1.54.0).

```text
aranorm sentimentreport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required).

**Output.** Human mode prints the document count, the dominant label with its count, the mean score, the triage entry points (most positive / most negative indices), the toned/toneless split, the label distribution, the per-document verdict table (label, score, confidence, evidence words), the recommendation list and the one-line summary. JSON mode echoes the input texts alongside the full report payload. Routes through the `corpus_sentiment()` one-call surface — zero drift. A missing file exits 1 with the reason on stderr; blank lines are skipped.

```console
$ cat reviews.txt
المنتج ممتاز جداً وخدمة العملاء رائعة
وصل الطلب متأخراً والتغليف كان سيئاً
أنا سعيد بالتجربة والفريق متعاون
الجهاز فشل بعد يومين من الاستخدام
الشحنة وصلت يوم الثلاثاء
شكراً لكم على المتابعة

$ aranorm sentimentreport -f reviews.txt
Documents        : 6
Dominant label   : positive (3 doc(s))
Mean score       : +0.1750
Triage entry     : most positive #0, most negative #3
Toned            : 5 + 1 without tone evidence
Label counts     :
  positive    : 3
  negative    : 2
  neutral     : 1
Documents        :
  #0 — positive   score +1.00 confidence 0.64 evidence: رائعة, ممتاز
  #1 — negative   score -0.75 confidence 0.64 evidence: سيئا, متأخرا
  #2 — positive   score +0.80 confidence 0.64 evidence: سعيد, متعاون
  #3 — negative   score -0.90 confidence 0.52 evidence: فشل
  #4 — neutral    score +0.00 confidence 0.00
  #5 — positive   score +0.90 confidence 0.52 evidence: شكرا
Recommendations  :
  - 1 document(s) carry no tone evidence — review them individually with analyze_sentiment().
  - Mixed-tone corpus — route documents by their label from label_counts, group same-tone documents with cluster(), or rank matches with search().
Summary          : Sentiment: 6 text(s) — dominant "positive" (3 doc(s)), mean score +0.17; 5 toned + 1 without tone evidence.
```

### `emotionsreport`

Corpus-wide emotions (since 1.55.0).

```text
aranorm emotionsreport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required).

**Output.** Human mode prints the document count, the dominant emotion with its count, the triage entry point (the most emotional document index), the emotional/unevidenced split, the corpus-wide per-bucket totals in canonical bucket order, the per-document verdict table (dominant emotion, match count, confidence, evidence words), the recommendation list and the one-line summary. JSON mode echoes the input texts alongside the full report payload. Routes through the `corpus_emotions()` one-call surface — zero drift. A missing file exits 1 with the reason on stderr; blank lines are skipped.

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

### `entitiesreport`

Corpus-wide entities (since 1.56.0).

```text
aranorm entitiesreport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required).

**Output.** Human mode prints the document count, the dominant entity type with its mention count, the triage entry point (the richest document index), the evidenced/unevidenced split, the corpus-wide per-type totals in canonical type order, the ranked `(surface, type)` mention table with per-entry document indices, the per-document span table, the recommendation list and the one-line summary. JSON mode echoes the input texts alongside the full report payload. Routes through the `corpus_entities()` one-call surface — zero drift. A missing file exits 1 with the reason on stderr; blank lines are skipped.

```console
$ cat news.txt
اجتمع المدير أحمد محمود مع وفد المنظمة في القاهرة لمناقشة 10 مليون دولار دعم
أعلنت وزارة الصحة عن خطة طوارئ جديدة بالتعاون مع منظمة الصحة العالمية
زار الوفد القاهرة صباح أمس والتقى وزير الخارجية
استثمرت الشركة 5 مليون دولار في مشروع جديد بالدوحة
تواصل معنا على الرقم ٠٥٥٥١٢٣٤٥٦ لأي استفسار
الاجتماع الدوري يوم الاثنين القادم

$ aranorm entitiesreport -f news.txt
Documents        : 6
Dominant type    : location (3 mention(s))
Triage entry     : most entities #0
Evidenced        : 5 + 1 without entity evidence
Type totals      :
  person      : 1
  location    : 3
  organization: 2
  money       : 2
  date        : 0
  phone       : 1
Top entities     :
  القاهرة                        [location] x2 docs: [0, 2]
  أحمد محمود                     [person] x1 docs: [0]
  10 مليون دولار                 [money] x1 docs: [0]
  وزارة الصحة                    [organization] x1 docs: [1]
  منظمة الصحة العالمية           [organization] x1 docs: [1]
  5 مليون دولار                  [money] x1 docs: [3]
  الدوحة                         [location] x1 docs: [3]
  ٠٥٥٥١٢٣٤٥٦                    [phone] x1 docs: [4]
Documents        :
  #0 — 3 entity(ies): أحمد محمود [person], القاهرة [location], 10 مليون دولار [money]
  #1 — 2 entity(ies): وزارة الصحة [organization], منظمة الصحة العالمية [organization]
  #2 — 1 entity(ies): القاهرة [location]
  #3 — 2 entity(ies): 5 مليون دولار [money], الدوحة [location]
  #4 — 1 entity(ies): ٠٥٥٥١٢٣٤٥٦ [phone]
  #5 — 0 entity(ies)
Recommendations  :
  - 1 document(s) carry no entity evidence — review them individually with analyze_entities().
  - Mixed-type corpus — route documents by their type_counts, group same-theme documents with cluster(), or rank mentions with search().
Summary          : Entities: 6 text(s) — dominant type "location" (3 mention(s)); 5 with entities + 1 without entity evidence.
```

### `readabilityreport`

Corpus-wide readability (since 1.57.0).

```text
aranorm readabilityreport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required).

**Output.** Human mode prints the document count, the dominant difficulty label with its document count, the corpus mean score with its standard deviation, the triage entry points (easiest/hardest document indices), the evidenced/unevidenced split, the corpus-wide per-label totals in canonical label order, the per-document difficulty table, the recommendation list and the one-line summary. JSON mode echoes the input texts alongside the full report payload. Routes through the `corpus_readability()` one-call surface — zero drift. A missing file exits 1 with the reason on stderr; blank lines are skipped.

```console
$ cat readers.txt
ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.
أعلنت الوزارة عن خطة إصلاح شاملة تستهدف إعادة هيكلة القطاع بما يخدم التنمية المستدامة عبر سنوات قادمة.
...
سُئل الوزيرُ عن قرارِ المجلسِ الذي اعتُمد بالأمسَ فأجابَ بأن التنسيقَ يجري بين الجهاتِ المعنية كافةً لضمان التنفيذ.
سعيدة جداً بالنجاح اليوم.
الكتاب الكتاب الكتاب الكتاب الكتاب الكتاب الكتاب الكتاب.

$ aranorm readabilityreport -f readers.txt
Documents        : 6
Dominant label   : easy (2 doc(s))
Mean score       : 53.98 (std 27.67)
Triage entry     : easiest #5 / hardest #3
Evidenced        : 5 + 1 without readability evidence
Label totals     :
  very_easy   : 1
  easy        : 2
  moderate    : 2
  complex     : 0
  very_complex: 0
Documents        :
  #0 — 72.22 easy — 1 sentence(s) 9 word(s)
  #1 — 49.50 moderate — 1 sentence(s) 17 word(s)
  #2 — 0.00 unknown — 0 sentence(s) 0 word(s)
  #3 — 46.15 moderate — 1 sentence(s) 20 word(s)
  #4 — 70.50 easy — 1 sentence(s) 4 word(s)
  #5 — 85.50 very_easy — 1 sentence(s) 8 word(s)
Recommendations  :
  - 1 document(s) carry no readability evidence — review them individually with analyze_readability().
  - Mixed-difficulty corpus — route documents by their label_counts, group same-difficulty documents with cluster(), or rank sentences with search().
  - The corpus leans easy — ready for a broad audience; keep an eye on the hardest document (index 3).
Summary          : Readability: 6 text(s) — dominant label "easy" (2 doc(s)); mean score 53.98; 5 with readability evidence + 1 without.
```

### `dialectreport`

Corpus-wide dialect identification (since 1.58.0).

```text
aranorm dialectreport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required).

**Output.** Human mode prints the document count, the dominant variety label with its document count, the register split (MSA + dialectal), the assumed-MSA count (the no-marker default, not measured), the mean confidence, the most-confident document index, the evidenced/unevidenced split, the corpus-wide per-label totals in canonical label order, the per-document verdict table, the recommendation list and the one-line summary. JSON mode echoes the input texts alongside the full report payload. Routes through the `corpus_dialects()` one-call surface — zero drift. A missing file exits 1 with the reason on stderr; blank lines are skipped.

```console
$ cat texts.txt
إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق
شخبارك؟ ابغى أروح السوق الحين
هذا نص فصيح واضح في اللغة العربية الفصحى والكتاب دليل العلم

بزاف ديال الشغل واش راك داير اليوم؟

$ aranorm dialectreport -f texts.txt
Documents        : 4
Dominant label   : EGY (1 doc(s))
Register split   : 1 MSA + 3 dialectal
Assumed MSA      : 0 (no-marker default, not measured)
Mean confidence  : 0.87
Triage entry     : most confident #0
Evidenced        : 4 + 0 without dialect evidence
Label totals     :
  EGY : 1
  GLF : 1
  LEV : 0
  IRQ : 0
  NOR : 1
  TUN : 0
  MSA : 1
  YEM : 0
  SDN : 0
  MTN : 0
Documents        :
  #0 — EGY 0.95
  #1 — GLF 0.95
  #2 — MSA 0.62 (MSA)
  #3 — NOR 0.95
Recommendations  :
  - Mixed-variety corpus — route documents by their label_counts, group same-variety documents with cluster(), or rank sentences with search().
  - The corpus leans EGY dialectal — run normalize() on the dialectal documents before feeding MSA-trained models.
  - The corpus mixes registers (1 MSA + 3 dialectal) — keep the two registers separate for MSA-trained models or route the dialectal documents through the pipeline's dialect_id stage.
Summary          : Dialects: 4 text(s) — dominant label "EGY" (1 doc(s)); 1 MSA + 3 dialectal; 4 with dialect evidence + 0 without.
```

### `stylereport`

Corpus-wide register (style) analysis (since 1.59.0).

```text
aranorm stylereport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required).

**Output.** Human mode prints the document count, the dominant register label with its document count, the register split (formal-side + casual-side + mixed), the assumed-digital count (the neutral-band default, not measured), the mean index, the most-formal / most-casual document indices, the evidenced/unevidenced split, the corpus-wide per-label totals in canonical label order, the per-document verdict table, the recommendation list and the one-line summary. JSON mode echoes the input texts alongside the full report payload. Routes through the `corpus_style()` one-call surface — zero drift. A missing file exits 1 with the reason on stderr; blank lines are skipped.

```console
$ cat texts.txt
كي ننجز لذا نبني وبالتالي نستمر في تنفيذ التوصيات
يلا حبيبي شو الجديد ممتااااااز 😂🔥
لدي هنا خطة العمل والتي تنظم المهام لذا نبدأ بها صباح كل يوم
هذه رحلة طويلة جداً عبر البحار يعني مغامرة لا تنسى مع الأصدقاء
مرحبا

$ aranorm stylereport -f texts.txt
Documents        : 5
Dominant label   : formal (1 doc(s))
Register split   : 2 formal-side + 1 casual-side + 1 mixed
Assumed digital  : 1 (neutral-band default, not measured)
Mean index       : -0.08
Triage entry     : most formal #0 / most casual #1
Evidenced        : 4 + 1 without register evidence
Label totals     :
  formal      : 1
  semi_formal : 1
  informal    : 1
  mixed       : 1
  digital     : 0
Documents        :
  #0 — formal +0.15
  #1 — informal -0.59
  #2 — semi_formal +0.07
  #3 — mixed -0.03
  #4 — digital +0.00
Recommendations  :
  - 1 document(s) carry no register evidence (the engine's neutral digital default at index 0.0) — assumed, not measured; review them individually with style().
  - Mixed-register corpus — route documents by their label_counts, group same-register documents with cluster(), or rank sentences with search().
  - The corpus mixes registers (2 formal-side + 1 casual-side + 1 mixed) — keep the two registers separate for MSA-trained models or normalize the casual documents first.
  - Triangulate the register spread at document #0 (most formal, index +0.15) and #1 (most casual, index -0.59).
Summary          : Style: 5 text(s) — dominant label "formal" (1 doc(s)); 2 formal-side + 1 casual-side + 1 mixed; 4 with register evidence + 1 without.
```

### `keywordreport`

Corpus-wide keyword analysis (since 1.60.0).

```text
aranorm keywordreport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required).

**Output.** Human mode prints the document count, the vocabulary totals (distinct terms and content tokens), the shared-term count (terms carried by 2+ documents), the mean coverage, the most-dense / least-dense document indices, the evidenced/unevidenced split, the corpus-wide ranked vocabulary table `[term, total_freq, doc_freq]` over the engine's canonical keys (clitic-glued surface forms share one term), the per-document verdict table, the recommendation list and the one-line summary. JSON mode echoes the input texts alongside the full report payload. Routes through the `corpus_keywords()` one-call surface — zero drift. A missing file exits 1 with the reason on stderr; blank lines are skipped.

```console
$ cat corpus.txt
الطاقة الشمسية مصدر مهم للطاقة النظيفة
طاقة الرياح طاقة نظيفة ومتجددة
الطاقة المتجددة تطوير مهم للمستقبل
أهلاً يا صديقي شلونك اليوم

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

### `complexityreport`

Corpus-wide morphological complexity analysis (since 1.61.0).

```text
aranorm complexityreport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required).

**Output.** Human mode prints the document count, the per-label totals (`simple` / `moderate` / `complex` in canonical order), the mean average word length over all documents, the mean fused ratio over the documents with evidence, the most-complex / least-complex document indices, the evidenced/unevidenced split, the per-document verdict table, the recommendation list and the one-line summary. JSON mode echoes the input texts alongside the full report payload. Routes through the `corpus_complexity()` one-call surface — zero drift. A missing file exits 1 with the reason on stderr; blank lines are skipped.

```console
$ cat texts.txt
الطاقة الشمسية مصدر مهم للطاقة النظيفة
طاقة الرياح طاقة نظيفة ومتجددة
الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات
مرحبا

$ aranorm complexityreport -f texts.txt
Documents        : 4
Labels           : simple 0 / moderate 1 / complex 3
Mean word length : 5.2062
Mean fused ratio : 0.3917
Triage entry     : most complex #0 / least complex #3
Evidenced        : 4 + 0 without complexity evidence
Documents        :
  #0 — complex, avg len 5.50, fused 0.67 (6 word(s))
  #1 — complex, avg len 5.20, fused 0.40 (5 word(s))
  #2 — complex, avg len 5.12, fused 0.50 (8 word(s))
  #3 — moderate, avg len 5.00, fused 0.00 (1 word(s))
Recommendations  :
  - Mixed-complexity corpus — route documents by their label_counts, group similar documents with cluster(), or rank sentences with search().
  - The corpus leans complex — simplify the densest documents first (start at index 0) or condense them with summarize().
Summary          : Complexity: 4 text(s) — dominant label "complex" (3 doc(s)); mean word length 5.21; 4 with complexity evidence + 0 without.
```

### `qualityreport`

Corpus-wide quality assessment (since 1.62.0).

```text
aranorm qualityreport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required).

**Output.** Human mode prints the document count, the per-band totals (`excellent` / `good` / `fair` / `poor` in canonical order), the mean score over all documents, the population score spread, the weakest / strongest component, the best / worst document indices, the evidenced/unevidenced split, the per-document verdict table, the recommendation list and the one-line summary. JSON mode echoes the input texts alongside the full report payload. Routes through the `corpus_quality()` one-call surface — zero drift. A missing file exits 1 with the reason on stderr; blank lines are skipped.

```console
$ cat texts.txt
هذا نص عربي خالٍ من الأخطاء الإملائية، مكتوب بجُمل قصيرة واضحة ومرتبة.
الكتاب جميل والمحتوى مفيد للقارئ العربي.
ok hello world okay hello world fine hello world نص
...

$ aranorm qualityreport -f texts.txt
Documents        : 4
Bands            : excellent 0 / good 2 / fair 1 / poor 0
Mean score       : 79.9700
Score spread     : 4.4555
Components       : weakest diacritics / strongest spelling
Triage entry     : best #0 / worst #2
Evidenced        : 3 + 1 without quality evidence
Documents        :
  #0 — good, 85.40/100 (8 component(s))
  #1 — good, 80.17/100 (8 component(s))
  #2 — fair, 73.03/100 (8 component(s))
  #3 — good, 81.28/100 (8 component(s))
Recommendations  :
  - 1 document(s) carry no quality evidence — review them individually with quality().
  - Mixed-quality corpus — route documents by their label_counts, group same-band documents with cluster(), or rank sentences with search().
  - diacritics is the corpus' weakest quality component (mean 33.3333/100) — address it with the matching normalize() pass before downstream modeling.
Summary          : Quality: 4 text(s) — dominant band "good" (2 doc(s)); mean score 79.97; 3 with quality evidence + 1 without.
```

### `summaryreport`

Corpus-wide extractive summarization (since 1.63.0).

```text
aranorm summaryreport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required; blank lines skipped).

**Output.** Human mode prints the document count, the aggregate cut (kept
sentences of the original total with the corpus compression), the mean
compression with its population spread, the most-verbose / most-succinct
triage entry points, the top dominant keywords, the evidenced split and a
per-document digest (kept/original sentences, compression, summary preview,
first 10 documents). JSON mode returns the full
`SummaryCorpusReport.to_dict()` payload plus a `"texts"` echo. Routes
through the `corpus_summarize()` one-call surface — zero drift.

```console
$ cat texts.txt
العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. من جد وجد. ومن زرع حصد. النجاح يحتاج صبراً. الصبر مفتاح الفرج.
الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المستمرة على مر العصور. وتتقلص الأسواق وترتفع الأسعار. لكن الأمل يبقى راسخاً عند كثير من الباحثين.
مرحبا
...

$ aranorm summaryreport -f texts.txt
Documents        : 4
Aggregate cut    : kept 4 sentence(s) of 11 — compression 0.4130
Mean compression : 0.5952 (spread 0.2993)
Triage entry     : most verbose #0 / most succinct #2
Keywords         : أبواب, الأزمات, الأسواق, الاقتصاد, العالمي, العصور, العقل, العلم
Evidenced        : 3 + 1 without summarization evidence
Documents        :
  #0 — 2/7 sentence(s), compression 0.2857: العلم نور. يفتح العقل أبواب الفهم.
  #1 — 1/3 sentence(s), compression 0.5000: الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المستمرة عل
  #2 — 1/1 sentence(s), compression 1.0000: مرحبا
  #3 — 1/1 sentence(s), compression 0.0000: ...
Recommendations  :
  - 1 document(s) carry no summarization evidence — review them individually with summarize().
  - Document at index 0 is the most verbose (compression ratio 0.29) — the extractor discards most of it; trim or split it before downstream modeling.
Summary          : Summarization: 4 text(s) — 3 with summarization evidence + 1 without; aggregate compression 0.41; most verbose at index 0.
```

### `spellingreport`

Corpus-wide spelling (since 1.64.0).

```text
aranorm spellingreport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required; blank lines skipped).

**Output.** Human mode prints the document count, the error load (total
issues over total words with the corpus error rate), the mean correct ratio
with its population spread, the most-error-prone / cleanest triage entry
points, the top dominant corrections, the aggregated category
distribution, the evidenced split and a per-document digest (issues, words,
correct ratio, corrected-text preview, first 10 documents). JSON mode
returns the full `SpellingCorpusReport.to_dict()` payload plus a `"texts"`
echo. Routes through the `corpus_spelling()` one-call surface — zero drift.

```console
$ cat texts.txt
بالزبط الاعلام مسئول مسئولية المشروع.
الاقتصاد يدفع التنمية والافراد يستفيدون.
انسان يتعلم من اخطائه علي مدار الرحله
...

$ aranorm spellingreport -f texts.txt
Documents        : 4
Error load       : 7 issue(s) over 17 word(s) — error rate 0.4118
Mean correct     : 0.5714 (spread 0.2650)
Triage entry     : most error prone #0 / cleanest #1
Corrections      : الاعلام->الإعلام, انسان->إنسان, بالزبط->بالضبط, علي->على, مسئول->مسؤول, مسئولية->مسؤولية, والافراد->والأفراد
Categories       : typo=3, waw=2, alef=1, hamza=1
Evidenced        : 3 + 1 without spelling evidence
Documents        :
  #0 — 4 issue(s) over 5 word(s), correct 0.20: بالضبط الإعلام مسؤول مسؤولية المشروع.
  #1 — 1 issue(s) over 5 word(s), correct 0.80: الاقتصاد يدفع التنمية والأفراد يستفيدون.
  #2 — 2 issue(s) over 7 word(s), correct 0.71: إنسان يتعلم من اخطائه على مدار الرحله
  #3 — 0 issue(s) over 0 word(s), correct 1.00: ...
Recommendations  :
  - 1 document(s) carry no spelling evidence — review them individually with analyze_spelling().
  - Document at index 0 is the most error prone (correct ratio 0.20) — more than half of its words carry a correction; run the spelling pass and keep its corrected_text before downstream modeling.
Summary          : Spelling: 4 text(s) — 3 with spelling evidence + 1 without; error rate 0.4118; most error prone at index 0.
```

### `fillersreport`

Corpus-wide filler noise (since 1.65.0).

```text
aranorm fillersreport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required; blank lines skipped).

**Output.** Human mode prints the document count, the noise load (total
filler hits + total repetitions over total tokens with the corpus noise
rate), the mean densities with their population spreads, the most-padded /
cleanest triage entry points, the top dominant fillers, the top dominant
repetitions, the aggregated label distribution, the evidenced split and a
per-document digest (fillers, repetitions, tokens, label, headline, first
10 documents). JSON mode returns the full `FillerCorpusReport.to_dict()`
payload plus a `"texts"` echo. Routes through the `corpus_fillers()`
one-call surface — zero drift.

```console
$ cat texts.txt
في الحقيقة هذا الموضوع في الحقيقة ضعيف.
أعجبني الكتاب كثير كثير.
العلم نور والعمل ثمرة النجاح.
...

$ aranorm fillersreport -f texts.txt
Documents        : 4
Noise load       : 2 filler(s) + 1 repetition(s) over 16 token(s) — noise rate 0.1875
Mean densities   : filler 0.0952 (spread 0.1347) / repetition 0.0833 (spread 0.1179)
Triage entry     : most padded #0 / cleanest #2
Dominant fillers : في الحقيقة
Dominant reps    : كثير
Labels           : clean=1, repetitive=1, filler_heavy=1
Evidenced        : 3 + 1 without filler evidence
Documents        :
  #0 — 2 filler(s) + 0 repetition(s) over 7 token(s), filler_heavy: في الحقيقة
  #1 — 0 filler(s) + 1 repetition(s) over 4 token(s), repetitive: كثير
  #2 — 0 filler(s) + 0 repetition(s) over 5 token(s), clean: -
  #3 — 0 filler(s) + 0 repetition(s) over 0 token(s), clean: -
Recommendations  :
  - 1 document(s) carry no filler evidence — review them individually with fillers().
  - Document at index 0 is the most padded (noise density 0.29) — trim its filler phrases and defective repetitions first; its filler_spans and repetition_spans are the audit trail.
  - "في الحقيقة" appears 2 time(s) across the corpus — if the padding is systematic, trim it at the source before re-ingesting.
Summary          : Fillers: 4 text(s) — 3 with filler evidence + 1 without; noise rate 0.1875; most padded at index 0.
```

### `loansreport`

Corpus-wide loanwords & Latin fragments (since 1.66.0).

```text
aranorm loansreport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required; blank lines skipped).

**Output.** Human mode prints the document count, the foreign load (total
loanword hits + total Latin fragments over total tokens with the corpus
foreign load), the mean ratios with their population spreads, the
most-foreign / purest triage entry points, the top dominant loanwords, the
top dominant Latin fragments, the aggregated label distribution, the
evidenced split and a per-document digest (loans, Latin fragments, tokens,
label, headline, first 10 documents). JSON mode returns the full
`LoanwordCorpusReport.to_dict()` payload plus a `"texts"` echo. Routes
through the `corpus_loanwords()` one-call surface — zero drift.

```console
$ cat texts.txt
اتصل بي على التليفون وأرسل الإيميل.
العلم نور والعمل ثمرة النجاح.
زوروا موقعنا على https://example.com مباشرة.

$ aranorm loansreport -f texts.txt
Documents        : 3
Foreign load     : 2 loan(s) + 2 Latin fragment(s) over 18 token(s) — foreign load 0.2222
Mean densities   : loanword 0.1111 (spread 0.1571) / Latin 0.0952 (spread 0.1347)
Triage entry     : most foreign #0 / purest #1
Dominant loans   : ايميل, تليفون
Dominant Latin   : example.com, https
Labels           : pure_arabic=1, loanwords=1, mixed=1
Evidenced        : 3 + 0 without foreign-vocabulary evidence
Documents        :
  #0 — 2 loan(s) + 0 Latin fragment(s) over 6 token(s), loanwords: التليفون
  #1 — 0 loan(s) + 0 Latin fragment(s) over 5 token(s), pure_arabic: -
  #2 — 0 loan(s) + 2 Latin fragment(s) over 7 token(s), mixed: https
Recommendations  :
  - Document at index 0 is the most foreign-laden (foreign density 0.33) — review its Arabicised loanwords and Latin fragments first; its spans are the audit trail.
Summary          : Loanwords: 3 text(s) — 3 with foreign-vocabulary evidence + 0 without; foreign load 0.2222; most foreign at index 0.
```

### `rootsreport`

Corpus-wide root derivation (since 1.67.0).

```text
aranorm rootsreport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required; blank lines skipped).

**Output.** Human mode prints the document count, the derivation texture
(distinct roots over examined tokens with the corpus mean diversity), the
mean per-document unique-roots and hapax ratios with their population
spreads, the richest / most-repetitive triage entry points, the top
dominant roots with their occurrence counts, the aggregated label
distribution, the evidenced split and a per-document digest (unique roots,
examined tokens, diversity, label, headline, first 10 documents). JSON mode
returns the full `RootCorpusReport.to_dict()` payload plus a `"texts"` echo.
Routes through the `corpus_roots()` one-call surface — zero drift.

```console
$ cat texts.txt
يكتب الكاتب كتاباً ويقرأ القارئ قراءة
العلم نور والعمل ثمرة النجاح.
المدرسة نظيفة والحديقة واسعة

$ aranorm rootsreport -f texts.txt
Documents        : 3
Derivation texture: 11 distinct root(s) over 15 examined token(s) — mean diversity 0.9283
Mean per document : unique roots 3.6667 (spread 1.2472) / hapax 0.9167 (spread 0.1179)
Triage entry      : richest #1 / most repetitive #0
Dominant roots    : كتب x2, ابا x1, اسع x1, ثمر x1, جاح x1, درس x1, علم x1, عمل x1
Labels            : root_rich=3
Evidenced         : 3 + 0 without root-derivation evidence
Documents        :
  #0 — 4 unique root(s) over 6 examined token(s), diversity 0.7850, root_rich: كتب
  #1 — 5 unique root(s) over 5 examined token(s), diversity 1.0000, root_rich: علم
  #2 — 2 unique root(s) over 4 examined token(s), diversity 1.0000, root_rich: درس
Recommendations  :
  - Document at index 1 is the most root-rich (diversity 1.00) — the corpus' literary breadth lives there; its top root is the entry point.
  - Root "كتب" drives 2 occurrence(s) across 1 document(s) — inspect whether the derivational family is intended or a phrasing habit.
  - The corpus leans root-rich (mean diversity 0.9283) — treat the derivation texture as publication-grade; keep the per-document verdicts for audit.
Summary          : Roots: 3 text(s) — 3 with root-derivation evidence + 0 without; 11 distinct roots; mean diversity 0.9283; richest at index 1.
```

### `idiomsreport`

Corpus-wide idioms & fixed expressions (since 1.67.0).

```text
aranorm idiomsreport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required; blank lines skipped).

**Output.** Human mode prints the document count, the idiom load (total
fixed expressions over the documents that carry any, with the mean and its
population spread), the most-idiomatic / plainest triage entry points, the
top dominant idioms, the aggregated category distribution, the evidenced
split and a per-document digest (idiom count, categories, headline, first
10 documents). JSON mode returns the full `IdiomCorpusReport.to_dict()`
payload plus a `"texts"` echo. Routes through the `corpus_idioms()` one-call
surface — zero drift.

```console
$ cat texts.txt
إن شاء الله سافر غداً على أي حال
العلم نور والعمل ثمرة النجاح.
إن شاء الله يوفقهم في النهاية

$ aranorm idiomsreport -f texts.txt
Documents        : 3
Idiom load       : 4 fixed expression(s) over 2 document(s) — mean 1.3333 (spread 0.9428)
Triage entry     : most idiomatic #0 / plainest #1
Dominant idioms  : إن شاء الله, على أي حال, في النهاية
Categories       : دعاء=2, استدراك=1, زمن=1
Evidenced        : 3 + 0 without idiom evidence
Documents        :
  #0 — 2 idiom(s), categories: دعاء, استدراك: إن شاء الله
  #1 — 0 idiom(s), categories: -: -
  #2 — 2 idiom(s), categories: دعاء, زمن: إن شاء الله
Recommendations  :
  - "إن شاء الله" appears 2 time(s) across the corpus — if the fixed expression is boilerplate, decide an editorial policy (keep for tone, or normalize at the source) before re-ingesting.
  - The corpus leans on دعاء expressions (2 occurrence(s)) — route the register audit there first.
Summary          : Idioms: 3 text(s) — 3 with idiom evidence + 0 without; 4 fixed expression(s) over 2 document(s); most idiomatic at index 0.
```

### `datesreport`

Corpus-wide temporal coverage (since 1.68.0).

```text
aranorm datesreport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required; blank lines skipped).

**Output.** Human mode prints the document count, the date load (total
dates over the documents that carry any, with the mean and its population
spread), the coverage window (`earliest_year`–`latest_year`), the most-dated
/ least-dated triage entry points, the dominant years with their occurrence
counts, the aggregated calendar distribution (gregorian/hijri/numeric), the
evidenced split and a per-document digest (date count, calendars, headline,
first 10 documents). JSON mode returns the full `DateCorpusReport.to_dict()`
payload plus a `"texts"` echo. Routes through the `corpus_dates()` one-call
surface — zero drift.

```console
$ cat texts.txt
غادر يوم 15/3/2024 إلى الرياض، وعاد في 20 مارس 2024 بعد أسبوع.
العلم نور والعمل ثمرة النجاح.
بدايةً في 1445/9/10 هـ تُفتح التسجيلات، وتنتهي في 30 أبريل 2024.

$ aranorm datesreport -f texts.txt
Documents        : 3
Date load        : 4 date(s) over 2 document(s) — mean 1.3333 (spread 0.9428)
Coverage window  : 1445–2024
Triage entry     : most dated #0 / least dated #1
Dominant years   : 2024 (×3), 1445 (×1)
Calendars        : gregorian=2, numeric=2
Evidenced        : 3 + 0 without date evidence
Documents        :
  #0 — 2 date(s), calendars: gregorian, numeric: 15/3/2024
  #1 — 0 date(s), calendars: -: -
  #2 — 2 date(s), calendars: gregorian, numeric: 1445/9/10
Recommendations  :
  - The corpus leans on gregorian dates (2 occurrence(s)) — route the calendar audit there first.
  - Year 2024 appears 3 time(s) across the corpus — if the coverage is retrospective, decide a temporal-scope policy before re-ingesting.
Summary          : Dates: 3 text(s) — 3 with date evidence + 0 without; 4 date(s) over 2 document(s); coverage window 1445–2024; most dated at index 0.
```

### `figuratereport`

Corpus-wide rhetorical figures (since 1.68.0).

```text
aranorm figuratereport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required; blank lines skipped).

**Output.** Human mode prints the document count, the figure load (total
figures over the documents that carry any, with the mean figure index and
its population spread), the most-figurative / most-literal triage entry
points, the aggregated figure-type distribution (simile/takrir/taraduf/
tibaq), the label distribution in canonical richness order (plain/moderate/
rich), the evidenced split and a per-document digest (figure index, label,
figures, headline, first 10 documents). JSON mode returns the full
`FigurativeCorpusReport.to_dict()` payload plus a `"texts"` echo. Routes
through the `corpus_figurative()` one-call surface — zero drift.

```console
$ cat texts.txt
كالسهم ينطلق الصبر عناد البعوض والعلم نور والجهل ظلام
العلم نور والعمل ثمرة النجاح.
البيت منزل واسع وطريق السبل قريب قرب الحديقة.
الكريم كريم كريم، نعم الكريم كريم في كل حال

$ aranorm figuratereport -f texts.txt
Documents        : 4
Figure load      : 4 figure(s) over 3 document(s) — mean index 0.1575 (spread 0.1121)
Triage entry     : most figurative #0 / most literal #1
Figure types     : simile=1, takrir=1, taraduf=1, tibaq=1
Labels           : plain=1, moderate=3
Evidenced        : 4 + 0 without figure evidence
Documents        :
  #0 — index 0.3150 (moderate), figures: tashbih, tibaq: tashbih
  #1 — index 0.0000 (plain), figures: -: -
  #2 — index 0.1400 (moderate), figures: taraduf: taraduf
  #3 — index 0.1750 (moderate), figures: takrir: takrir
Recommendations  :
  - The corpus leans on simile (1 occurrence(s)) — route the style audit there first.
Summary          : Figurative: 4 text(s) — 4 with figure evidence + 0 without; 4 figure(s) over 3 document(s); mean figure index 0.1575; most figurative at index 0.
```

### `numbersreport`

Corpus-wide quantification (since 1.69.0).

```text
aranorm numbersreport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required; blank lines skipped).

**Output.** Human mode prints the document count, the number load (total
counted numbers over the documents that carry any, with the mean number
count and its population spread), the length-weighted corpus density over
the total words, the most-quantified / least-quantified triage entry
points, the dominant span-backed numeric expressions ranked by corpus-wide
occurrence, the aggregated category distribution (western_digits/
arabic_indic_digits/written/percentage/currency/time_expression/ordinal),
the evidenced split and a per-document digest (number count, density,
numeral-system mix, headline, first 10 documents). JSON mode returns the
full `NumbersCorpusReport.to_dict()` payload plus a `"texts"` echo. Routes
through the `corpus_numbers()` one-call surface — zero drift.

```console
$ cat texts.txt
في عام 2023 بلغ عدد السكان 10 ملايين بنسبة 25%.
العلم نور والعمل ثمرة النجاح.
بلغت الميزانية ٢٥٠ ألف ريال في ٢٠٢٤.

$ aranorm numbersreport -f texts.txt
Documents        : 3
Number load      : 7 number(s) over 2 document(s) — mean 2.3333 (spread 2.0548)
Corpus density   : 0.4118 over 17 word(s)
Triage entry     : most quantified #0 / least quantified #1
Dominant numbers : '10' (x1), '2023' (x1), '25' (x1), '25%' (x1), 'ألف ريال' (x1), '٢٠٢٤' (x1), '٢٥٠' (x1)
Categories       : western_digits=3, arabic_indic_digits=2, written=2, currency=1, percentage=1
Evidenced        : 3 + 0 without number evidence
Documents        :
  #0 — 5 number(s), density 0.7143 (single): 2023
  #1 — 0 number(s), density 0.0000 (single): -
  #2 — 2 number(s), density 0.4000 (single): ٢٥٠
Recommendations  :
  - Document at index 0 is the most quantified (5 number(s)) — route it to the fact-check / data review first: its numeric spans carry the offsets.
  - The corpus leans on western_digits expressions (3 occurrence(s)) — route the numeric audit there first.
Summary          : Numbers: 3 text(s) — 3 with number evidence + 0 without; 7 number(s) over 2 document(s); corpus density 0.4118; most quantified at index 0.
```

### `pronounsreport`

Corpus-wide attached pronouns (since 1.70.0).

```text
aranorm pronounsreport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required; blank lines skipped).

**Output.** Human mode prints the document count, the pronoun load (total
attached pronouns over the documents that carry any, with the mean
pronoun ratio and its population spread), the length-weighted corpus
density over the total words, the most-pronoun-rich / least-pronoun-rich
triage entry points, the dominant attached forms ranked by corpus-wide
occurrence, the aggregated role distribution (the engine's grammatical
role vocabulary), the pronoun-rich document count at ratio >= 0.15, the
evidenced split and a per-document digest (pronoun count, ratio,
pronoun-rich state, headline, first 10 documents). JSON mode returns the
full `PronounsCorpusReport.to_dict()` payload plus a `"texts"` echo.
Routes through the `corpus_pronouns()` one-call surface — zero drift.

```console
$ cat corpus.txt
كتب الطالب مقالته وذكر كتابهم.
العلم نور والعمل ثمرة النجاح.
قالت المعلمة لطلابها إن عملهم ممتاز.

$ aranorm pronounsreport -f corpus.txt
Documents        : 3
Pronoun load     : 4 attached pronoun(s) over 2 document(s) — mean ratio 0.2444 (spread 0.1750)
Corpus density   : 0.2500 over 16 word(s)
Triage entry     : most pronoun-rich #0 / least pronoun-rich #1
Dominant forms   : 'هم' (x2), 'ه' (x1), 'ها' (x1)
Roles            : ضمير الغائبين الجمع المتصل=2, ضمير الغائب المفرد المتصل=1, ضمير الغائبة المفردة المتصل=1
Pronoun-rich     : 2 document(s) at ratio >= 0.15
Evidenced        : 3 + 0 without pronoun evidence
Documents        :
  #0 — 2 attached pronoun(s), ratio 0.4000 (pronoun-rich): مقالته
  #1 — 0 attached pronoun(s), ratio 0.0000 (-): -
  #2 — 2 attached pronoun(s), ratio 0.3333 (pronoun-rich): لطلابها
Recommendations  :
  - The corpus leans on 'ضمير الغائبين الجمع المتصل' (2 occurrence(s)) — route the voice / point-of-view audit there first.
  - The attached form 'هم' occurs 2 time(s) across the corpus — if it is a recurring voice marker, decide an editorial policy before re-ingesting.
  - 2 document(s) read pronoun-rich (ratio >= 0.15) — check audience fit and readability before publication.
Summary          : Pronouns: 3 text(s) — 3 with pronoun evidence + 0 without; 4 attached pronoun(s) over 2 document(s); mean ratio 0.2444; most pronoun-rich at index 0.
```

### `quotreport`

Corpus-wide quotations and direct speech (since 1.72.0).

```text
aranorm quotreport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required; blank lines
are skipped).

**Output.** Human mode prints the document count, the quote load (total
quotation environments over the carrying documents with the mean ratio
and its population spread), the label mix, the dominant conventions
table, the recurring quotes table, the triage entry points, the
quote-heavy count at ratio >= 0.5, the partial-marks audit, the honest
evidenced/unevidenced split, the per-document listing with each
document's headline, and the deterministic recommendations. JSON mode
returns the full `QuotationCorpusReport.to_dict()` payload plus the
echoed `texts`. Routes through the `corpus_quotations()` one-call
surface — zero drift.

```console
$ cat corpus.txt
قال المدير: «سنحقق النمو المستهدف هذا العام» أمام المجلس.
صرح المتحدث: "العمل ركيزة التقدم" في المؤتمر.
العلم نور والعمل ثمرة النجاح.

$ aranorm quotreport -f corpus.txt
Documents        : 3
Quote load       : 2 quotation environment(s) over 2 document(s) — mean ratio 0.3280 (spread 0.2377)
Label mix        : partially_quoted=1, plain=1, quoted=1
Conventions      : angle_quotes (x1), standard_quotes (x1)
Recurring quotes : '"العمل ركيزة التقدم"' (x1), '«سنحقق النمو المستهدف هذا العام»' (x1)
Triage entry     : most quoted #0 / least quoted #2
Quote-heavy      : 1 document(s) at ratio >= 0.5
Partial marks    : 0 document(s) carrying 0 unclosed mark(s)
Evidenced        : 3 + 0 without quotation evidence
Documents        :
  #0 — 1 quotation environment(s), ratio 0.5556 (quoted): «سنحقق النمو المستهدف هذا العام»
  #1 — 1 quotation environment(s), ratio 0.4286 (-): "العمل ركيزة التقدم"
  #2 — 0 quotation environment(s), ratio 0.0000 (-): -
Recommendations  :
  - Document at index 0 is the most quoted (quotation ratio 0.5556, 1 quotation environment(s)) — route it to the dialogue / sourcing review first: verify its spans with quotation().
Summary          : Quotations: 3 text(s) — 3 with quotation evidence + 0 without; 2 quotation environment(s) over 2 document(s); mean ratio 0.3280; most quoted at index 0.
```

### `ngrams`


Recurring content n-gram phrases (since 1.47.0).

```text
aranorm ngrams [text?] [-f FILE] [--n N] [--top-n N] [--raw] [--json]
```

**Input.** Text argument, `--file`, or stdin.

**Output.** Human mode prints the token count, kept/unique n-gram totals,
the stop-word filter state and the rank-ordered top-n table. JSON mode
returns the full `NGramResult.to_dict()` payload. `--raw` keeps stop-word
windows (raw view). Routes through the `ngrams()` one-call surface — zero
drift.

```console
$ aranorm ngrams "تعد الطاقة الشمسية من أهم مصادر الطاقة النظيفة. وتنمو مشاريع الطاقة الشمسية بسرعة. لأن الطاقة الشمسية متوفرة طول العام."
Tokens           : 19
N-grams kept     : 13
Unique n-grams   : 11
Stop-word filter : on

Top n-grams:
  #1   الطاقه الشمسيه               x3    (23.08%)
  #2   تعد الطاقه                   x1    (7.69%)
  #3   اهم مصادر                    x1    (7.69%)
  ...
```

### `collocations`

Statistically significant adjacent word pairs, PMI-scored (since 1.47.0).

```text
aranorm collocations [text?] [-f FILE] [--top-n N] [--min-count N] [--keep-stopwords] [--json]
```

**Output.** Human mode prints the token count, pairs considered/unique,
the min-count and the PMI-ranked table. Default `--min-count 2` — pass
`--min-count 1` on short texts. `--keep-stopwords` disables the
stop-word pair filter. Routes through the `collocations()` surface —
zero drift.

```console
$ aranorm collocations "تعد الطاقة الشمسية من أهم مصادر الطاقة النظيفة. وتنمو مشاريع الطاقة الشمسية بسرعة. لأن الطاقة الشمسية متوفرة طول العام."
Tokens           : 19
Pairs considered : 13
Unique pairs     : 11
Min count        : 2

Top collocations (PMI-ranked):
  #1   الطاقه الشمسيه               x3    pmi=1.9376
```

### `concordance`

Keyword-in-context (KWIC) lines with char offsets (since 1.47.0).

```text
aranorm concordance [text?] KEYWORD [-f FILE] [--width N] [--max-lines N] [--json]
```

**Input.** Text argument (or `--file`/stdin) plus a required keyword.
Matching is whole-word on the canonical key — diacritics-insensitive
(`العِلْم` finds `العلم`), no stemming (`علماء` is not a match).

**Output.** Human mode prints the keyword, matched key, match count, token
total and one `@offset … left ⟦keyword⟧ right …` line per occurrence.
JSON mode returns the full `ConcordanceResult.to_dict()` payload. Routes
through the `concordance()` surface — zero drift.

```console
$ aranorm concordance "تعد الطاقة الشمسية من أهم مصادر الطاقة النظيفة. وتنمو مشاريع الطاقة الشمسية بسرعة كبيرة." الطاقة
Keyword          : الطاقة
Matched key      : الطاقه
Matches          : 3
Tokens           : 14
  @4      … تعد ⟦الطاقة⟧ الشمسية من أهم مصادر الطاقة …
  @32     … الطاقة الشمسية من أهم مصادر ⟦الطاقة⟧ النظيفة وتنمو مشاريع الطاقة الشمسية …
  @61     … مصادر الطاقة النظيفة وتنمو مشاريع ⟦الطاقة⟧ الشمسية بسرعة كبيرة …
```

### `profile`

Corpus-level batch analysis report — the one-command corpus audit.

```text
aranorm profile -f FILE [--json]
```

**Input.** Required `--file`, one document per line.

**Output.** Human mode prints text/token/character totals, average quality
score, corpus lexical diversity, unique words, average readability, spelling
issue totals, quality-band and language/dialect distributions, top spelling
issues, and actionable recommendations. JSON mode returns the full report
object.

```console
$ aranorm profile -f corpus.txt --json > corpus-report.json
```

---

## Pipeline management

### `describe`

Describe the pipeline configuration for a preset.

```text
aranorm describe [--preset {light,standard,deep,social_media}] [--json]
```

**Output.** Human mode prints the pipeline class, schema version, preset, and
config fingerprint. JSON mode prints the full versioned configuration
description (sorted keys) — processor chain, options, and fingerprints.

```console
$ aranorm describe --preset deep
Pipeline: ArabicNormalizationPipeline
Schema version: 1
Preset: deep
Config fingerprint: eaadcfcf680c1e0f…
```

### `explain`

Show the per-processor before/after trace of normalization on real input
(since 1.23.0). The replay runs the same processors in the same order as the
pipeline, and its final text is byte-identical to `aranorm normalize` output
for the same preset — an equality asserted by the test suite.

```text
aranorm explain [TEXT] [--file/-f FILE] [--preset PRESET] [--changed-only] [--json]
```

**Options.** `--preset` selects the pipeline preset (`light`, `standard`
default, `deep`, `social_media`); `--changed-only` prints only processors
that modified the text; `--json` prints the full payload: `input_text`,
`preset`, `final_text`, `dialect`, `dialect_confidence`, `total_step_count`,
`changed_step_count`, `steps` (one object per processor with `stage`, `name`,
`changed`, `before`, `after`, `summary`), `msa_text`, `coda_text`,
`stop_words_summary`.

**Exit codes.** `0` success · `1` unreadable file or runtime error · `2` no
input text was provided.

```console
$ aranorm explain "مَرْحَبًا  بالعالم" --changed-only
Preset : standard
Steps  : 15 total, 2 changed
Dialect: MSA
  [cleaner.normalize_whitespace] changed (edited region: -1 chars, +0 chars (length 18 -> 17))
      before: مَرْحَبًا  بالعالم
      after : مَرْحَبًا بالعالم
  [normalizer.normalize_diacritics] changed (edited region: -7 chars, +3 chars (length 17 -> 13))
      before: مَرْحَبًا بالعالم
      after : مرحبا بالعالم
Final  : مرحبا بالعالم
```

Without `--changed-only` the trace lists every step (`changed` and
`unchanged`) in execution order. Full guide: [explain.md](explain.md).

### `plugins`

Discover third-party processor plugins through Python entry points.

```text
aranorm plugins [--group GROUP] [--strict] [--json]
```

**Options**

| Flag | Default | Description |
|------|---------|-------------|
| `--group` | `aranorm.processors` | Entry-point group to scan. |
| `--strict` | off | Fail (non-zero exit) on the first plugin loading or duplicate error. |

**Output.** Human mode prints the group, an `ok`/`degraded` status, the
discovered processor names, and any per-plugin failures. JSON mode prints the
full discovery report plus `schema_version`.

```console
$ aranorm plugins
Plugin group : aranorm.processors
Status       : ok
Discovered   : <none>
```

### `spec export`

Export a portable `PipelineSpec` JSON document from a preset or config file.

```text
aranorm spec export [--config PATH] [--preset PRESET] [--metadata-json JSON]
                    [-o OUTPUT] [--json]
```

**Options**

| Flag | Default | Description |
|------|---------|-------------|
| `--config PATH` | — | JSON/YAML pipeline configuration file. |
| `--preset {light,standard,deep,social_media}` | `standard` | Preset used when `--config` is omitted. |
| `--metadata-json JSON` | — | A JSON object stored verbatim as non-operational metadata (invalid JSON → exit `1`). |
| `-o, --output FILE` | stdout | Write the spec to a file. Without it, the spec JSON is printed to stdout. |
| `--json` | off | After writing with `-o`, print a JSON result envelope (spec content plus `valid: true`). |

```console
$ aranorm spec export --preset social_media -o spec.json
Wrote PipelineSpec to spec.json

$ aranorm spec export --preset light --metadata-json '{"team": "nlp"}'
```

The exported document pins the full configuration plus a config fingerprint,
so a spec can be diffed, reviewed, and pinned in version control.

### `spec validate`

Validate an existing `PipelineSpec` JSON file.

```text
aranorm spec validate <file> [--json]
```

**Input.** Required positional spec file path.

**Output.** Human mode prints `Valid PipelineSpec`, the schema version, and
the config fingerprint. JSON mode prints the full spec with `valid: true`.
Invalid or unreadable files print `Error: invalid PipelineSpec: …` and exit
with code `1`.

```console
$ aranorm spec validate spec.json
Valid PipelineSpec: spec.json
Schema version: 1
Config fingerprint: 63ab7fbab77b8f0f…
```

### `spec run`

Run normalization from an existing `PipelineSpec` JSON file — the final step
of the portable lifecycle `export → validate → run` (since 1.22.0).

```text
aranorm spec run <file> [text] [--text-file FILE] [--json]
```

**Input.** Required positional spec file path, then the text to normalize as a
positional argument, via `--text-file`, or from stdin when neither is given.

**Output.** Human mode prints only the normalized text (pipeline-friendly).
JSON mode prints an envelope with `ok`, the `spec` block (file, runtime
generation, config fingerprint) and the `result` block (original, normalized,
dialect, dialect confidence). A missing/unreadable spec exits `1`; no input
text exits `2`.

```console
$ aranorm spec export --preset standard -o spec.json
$ aranorm spec run spec.json "شلونك حبيبي؟"
شلونك حبيبي?

$ aranorm spec run spec.json "أنا سعيد جداً اليوم" --json
{
  "ok": true,
  "result": {
    "dialect": "MSA",
    "dialect_confidence": 0.4,
    "normalized": "انا سعيد جدا اليوم",
    "original": "أنا سعيد جداً اليوم"
  },
  "spec": {
    "config_fingerprint": "e5144fa23504f33e7cc430627ba0ac536ba70e8690787250a19763d51628b3ed",
    "file": "spec.json",
    "generation": 1
  }
}
```

Because the runtime reloads the spec's fingerprint before processing, the
output is reproducible across machines: the same spec file plus the same text
yields the same normalized text and the same fingerprint.

### `snapshot save`

Save a pipeline configuration snapshot (config + stage order + version) to a
JSON file.

```text
aranorm snapshot save -o OUTPUT [--preset PRESET] [--json]
```

**Options.** `-o, --output FILE` (required) — snapshot JSON file;
`--preset` (default `standard`); `--json` — print the snapshot JSON after
saving.

```console
$ aranorm snapshot save -o snap.json --preset deep
Saved pipeline snapshot to snap.json
AraNorm version: 1.35.0
Preset: deep
```

The snapshot records the schema version, the AraNorm version, the resolved
config, and the pipeline stage order — everything needed to reproduce the run
later.

### `snapshot restore`

Restore (read and verify) a snapshot file.

```text
aranorm snapshot restore -i INPUT [--json]
```

**Options.** `-i, --input FILE` (required) — snapshot JSON file;
`--json` — print the snapshot as a JSON object.

```console
$ aranorm snapshot restore -i snap.json
Snapshot     : snap.json
AraNorm      : 1.35.0
Preset       : deep
Schema       : 1
```

Human mode also prints the stored stage order and any snapshot metadata.

---

## Streaming sessions

Streaming sessions normalize a line-oriented input file to a JSONL output
with a **durable checkpoint** that survives crashes and can resume exactly
where it stopped.

### `stream run` / `stream resume`

Start a new resumable session, or resume one from its checkpoint. Both
sub-commands take exactly the same arguments:

```text
aranorm stream run     --source PATH --output PATH --checkpoint PATH [OPTIONS]
aranorm stream resume  --source PATH --output PATH --checkpoint PATH [OPTIONS]
```

**Options for `run` / `resume`**

| Flag | Default | Description |
|------|---------|-------------|
| `--source PATH` (required) | — | UTF-8 input file, one text item per line. |
| `--output PATH` (required) | — | JSONL output file, appended safely on resume. |
| `--checkpoint PATH` (required) | — | Durable checkpoint JSON file. |
| `--preset {light,standard,deep,social_media}` | `standard` | Normalization preset. |
| `--batch-size N` | `32` | Inputs processed per checkpoint write. |
| `--workers N` | `1` | Number of workers. |
| `--lock` | off | Acquire a local advisory lock for this source/output/checkpoint tuple, preventing concurrent runs. |
| `--max-input-bytes N` | `1073741824` | Refuse source files larger than this (1 GiB by default). |
| `--json` | off | Print the session report as JSON. |

**Session workflow**

```text
                 ┌──────────────┐
   input.jsonl ─▶│  stream run  │──▶ output.jsonl (JSONL, appended)
                 └──────┬───────┘
                        │ writes after every batch
                        ▼
                 ┌──────────────┐     ┌────────────────┐
                 │ checkpoint   │────▶│ stream status  │ (inspect progress)
                 │ next_index … │     └────────────────┘
                 └──────┬───────┘
                        │ crash / Ctrl+C (exit 130)
                        ▼
                 ┌────────────────┐
                 │ stream resume  │──▶ continues from next_index, no duplicates
                 └────────────────┘
```

**Output.** Human mode prints the session type (Processed/Resumed), source,
output, and checkpoint paths, processed count, next index, completion flag,
and whether the run was cancelled. JSON mode returns
`{"ok": true, "report": {...}}`.

```console
$ aranorm stream run --source input.jsonl --output out.jsonl --checkpoint ckpt.json --workers 4
Processed streaming session
Source     : input.jsonl
Output     : out.jsonl
Checkpoint : ckpt.json
Processed  : 12500
Next index : 12500
Completed  : yes

$ aranorm stream status --checkpoint ckpt.json
Checkpoint : ckpt.json
Source     : input.jsonl
Output     : out.jsonl
Next index : 12500
Processed  : 12500
Completed  : yes
```

`stream resume` picks up from the checkpoint's `next_index` — already-written
output lines are never duplicated. A changed or corrupted checkpoint/source
fails with `Error: streaming session failed: …` and exit code `1`.

### `stream status`

Inspect a checkpoint without running anything:

```text
aranorm stream status --checkpoint PATH [--json]
```

**Options.** `--checkpoint PATH` (required) — the checkpoint JSON file.

**Output.** Human mode prints the checkpoint path, the recorded source and
output paths, the next index to process, the number of processed inputs, and
whether the session completed. JSON mode returns the full checkpoint object
(sorted keys).

---

## HTTP server

### `serve`

Run an opt-in, standard-library-only HTTP normalization service.

```text
aranorm serve [--host HOST] [--port PORT] [--config PATH] [--spec PATH]
              [--preset PRESET] [--max-body-bytes N] [--reload-interval SEC]
              [--streaming-enabled] [--streaming-root PATH]
```

**Options**

| Flag | Default | Description |
|------|---------|-------------|
| `--host` | `127.0.0.1` | Bind address. Keep on localhost unless you put a reverse proxy in front. |
| `--port` | `8765` | Bind port. |
| `--config PATH` | — | JSON/YAML pipeline configuration file. Mutually exclusive with `--spec`. |
| `--spec PATH` | — | A validated `PipelineSpec` JSON file (e.g. from `spec export`). |
| `--preset {light,standard,deep,social_media}` | `standard` | Preset used when neither `--config` nor `--spec` is given. |
| `--max-body-bytes N` | `2000000` | Maximum JSON request body size (2 MB). Larger bodies are rejected. |
| `--reload-interval SEC` | `0.0` | Poll `--config` for changes every N seconds and hot-reload; disabled by default. |
| `--streaming-enabled` | off | Enable the local-files `POST /v1/stream` endpoint (opt-in). |
| `--streaming-root PATH` | — | Restrict `/v1/stream` paths to this existing local directory (requires `--streaming-enabled`; paths outside it get HTTP 403). |

**Behavior.** The server prints `AraNorm server listening on http://HOST:PORT`
to **stderr** and then serves until interrupted (Ctrl+C → exit `130`). All
responses are JSON with `Content-Type: application/json; charset=utf-8` and
`Cache-Control: no-store`. Errors use the envelope
`{"schema_version": 1, "error": {"code": "…", "message": "…"}}`.

**Endpoints**

| Method & path | Purpose | Request body | Success response |
|---------------|---------|--------------|------------------|
| `GET /health/live` | Liveness probe | — | `{"schema_version": 1, "status": "live"}` |
| `GET /health/ready` | Readiness probe | — | Health object (`503` when not ready) |
| `GET /v1/describe` | Pipeline description | — | Runtime description object |
| `POST /v1/normalize` | Normalize one text | `{"text": "…"}` | `{"schema_version": 1, "result": {…}}` |
| `POST /v1/batch` | Normalize many texts | `{"texts": ["…"], "batch_size": 32, "workers": 1}` | `{"schema_version": 1, "count": N, "results": [ … ]}` |
| `POST /v1/stream` | Start/resume a streaming session on server-local files (requires `--streaming-enabled`) | `{"source_path": "…", "output_path": "…", "checkpoint_path": "…", "resume": true, "batch_size": 32, "workers": 1, "max_input_bytes": 1073741824}` | `{"schema_version": 1, "report": {…}}` |

**Examples**

Start the server with a spec and a 10 MB body limit:

```console
$ aranorm serve --spec spec.json --port 9000 --max-body-bytes 10000000
AraNorm server listening on http://127.0.0.1:9000
```

Health checks and pipeline description:

```console
$ curl -s http://127.0.0.1:8765/health/live
{"schema_version":1,"status":"live"}

$ curl -s http://127.0.0.1:8765/v1/describe | jq .
```

Normalize a single text:

```console
$ curl -s -X POST http://127.0.0.1:8765/v1/normalize \
       -H 'Content-Type: application/json' \
       -d '{"text": "شلونـك اليوم؟"}'
{"schema_version":1,"result":{"normalized_text":"شلونك اليوم؟", …}}
```

Normalize a batch:

```console
$ curl -s -X POST http://127.0.0.1:8765/v1/batch \
       -H 'Content-Type: application/json' \
       -d '{"texts": ["أهلا وسهلا", "صباح الخير"], "batch_size": 16, "workers": 2}'
```

---

## Morphology (lemmatization & stemming)

### `lemmatize`

Lemmatize Arabic words — every inflected form collapses to its dictionary
lemma. Backends: `builtin` (default, zero dependencies), `alma` /
`sinatools` (Qabas lexicon — `pip install aranorm[sinatools]`), `camel`
(CAMeL Tools — `pip install aranorm[camel]`), `farasa` (QCRI —
`pip install aranorm[farasa]`).

```console
$ aranorm lemmatize "يكتبون"
كتب

$ aranorm lemmatize "يكتب الولد الدروس في المدارس"
كتب ولد دروس في مدرسة

$ aranorm lemmatize "المدارس يكتبون" --json
[
  {
    "word": "المدارس",
    "lemma": "مدرسة",
    "backend": "builtin",
    "pos": null,
    "root": null
  },
  {
    "word": "يكتبون",
    "lemma": "كتب",
    "backend": "builtin",
    "pos": null,
    "root": null
  }
]

$ aranorm lemmatize "نص من ملف" --file input.txt
$ echo "يكتبون" | aranorm lemmatize
$ aranorm lemmatize --list-backends
builtin    installed
alma       not installed
camel      not installed
farasa     installed
```

*(all outputs executed)*. A single argument is treated as one word; a
multi-word argument (or `--file`, or stdin) lemmatizes every token. Full
guide: [Lemmatization & Stemming](lemmatization-stemming.md).

### `stem`

Light-stem Arabic words — strips clitics and affixes without morphological
analysis. Backends: `builtin` (default), `tashaphyne`
(`pip install aranorm[tashaphyne]`), `arlstem` / `arlstem2` (NLTK —
`pip install aranorm[arlstem]`), `farasa` (`pip install aranorm[farasa]`).

```console
$ aranorm stem "المدارس"
مدارس

$ aranorm stem "يكتبون الدروس بانتظام"
يكتب دروس انتظام

$ aranorm stem "يكتبون المدارس" --backend tashaphyne --detail
يكتبون -> كتب  [tashaphyne]  root=كتب  prefix='ي' suffix='ون'
المدارس -> مدارس  [tashaphyne]  root=درس  prefix='الم' suffix=''

$ aranorm stem "يكتبون" --backend arlstem
يكتب

$ aranorm stem "الكلمة" --json
[
  {
    "word": "الكلمة",
    "stem": "كلم",
    "backend": "builtin",
    "root": null,
    "prefix": null,
    "suffix": null
  }
]

$ aranorm stem --list-backends
builtin    installed
tashaphyne installed
arlstem    installed
arlstem2   installed
farasa     installed
```

*(outputs executed; `--list-backends`/`--detail` reflect the release
environment — `tashaphyne`/`arlstem`/`arlstem2`/`farasa` flags depend on
what you installed)*. `--detail` prints the per-word table with root,
prefix and suffix whenever the backend reports them (Tashaphyne does).

---

## Info & version

### `info`

Print the library version and stop-words registry statistics.

```text
aranorm info [--json]
```

**Output.** Human mode prints `AraNorm v…` followed by the size of every
stop-word list. JSON mode returns `{"version": …, "stop_words": {…}}`.

```console
$ aranorm info
AraNorm v1.35.0

Stop-words registry:
  arabizi             :    22
  egy                 :   102
  ...
  total_universal     :  2295
```

### `version`

Print the package version.

```text
aranorm version [--json]
```

**Output.** Human mode prints `aranorm 1.35.0`. JSON mode prints a compact,
sorted object:

```console
$ aranorm version --json
{"package": "aranorm", "schema_version": "1", "version": "1.35.0"}
```

### `capabilities`

Print the machine-readable capability manifest of the installed library —
one call that describes the whole toolkit for AI agents, integrations, and
capability discovery (since 1.22.0).

```text
aranorm capabilities [--json]
```

**Output.** Human mode prints a summary block (version, license, PyPI URL,
counts) followed by every CLI command and every one-shot analyzer with a
one-line description. JSON mode prints the full manifest: `library` (version,
license, URLs), `counts`, `cli` (63 curated command summaries),
`one_shot_analysis` (33 entries), `pipeline_stages` (6), `presets` (4),
`lemmatization` / `stemming` / `transliteration` (backend availability and
the Buckwalter scheme size), `exceptions`, and `ai`
(pointers to `llms.txt`, `llms-full.txt`, and the AI guide).


```

The manifest is deterministic (no timestamps) and versioned through
`manifest_schema_version`; consumers should tolerate unknown keys. From
Python, call `aranorm.capabilities()` and `manifest.to_dict()`.

---

## Recipes

Practical shell recipes combining the commands above.

### 1. Social-media cleanup pipeline

Route mixed-script posts through detection, then normalize aggressively and
drop dialectal stop words:

```console
$ aranorm detect "wa9fa m3ak ya akhi 💪"          # → arabizi
$ cat posts.txt \
    | aranorm normalize --preset social_media --clean-emojis \
                        --stop-words --sw-scope dialect_aware \
                        -o clean_posts.txt
```

### 2. Corpus quality audit

One report per corpus plus a per-document deep dive:

```console
$ aranorm profile -f corpus.txt --json > corpus_report.json
$ aranorm corpus -f corpus.txt --top-n 25 > top_words.txt
$ aranorm quality -f worst_doc.txt          # full-content mode, per document
```

### 3. JSONL batch with resume

Large corpora get a crash-safe streaming session instead of a plain batch:

```console
$ aranorm stream run --source corpus.jsonl --output normalized.jsonl \
                     --checkpoint ckpt.json --workers 4 --lock
# …interrupted? resume with identical arguments:
$ aranorm stream resume --source corpus.jsonl --output normalized.jsonl \
                        --checkpoint ckpt.json --workers 4 --lock
$ aranorm stream status --checkpoint ckpt.json --json | jq .report.next_index
```

### 4. Sentiment of a file

Line-oriented mode scores every comment (array order matches input line
order), and `jq` pulls out the negatives with their line numbers:

```console
$ aranorm sentiment -f comments.txt --json \
    | jq -r 'to_entries[] | select(.value.label == "negative") | "line \(.key+1): \(.value.score)"'
```

### 5. Entity extraction to JSON

Extract entities from an article and keep only the people:

```console
$ aranorm entities -f article.txt --json > entities.json
$ jq '[.entities[] | select(.entity_type == "person") | .text]' entities.json
```

### 6. Share a pipeline as a spec, then serve it

Freeze an exact configuration, validate it, and run it as a service:

```console
$ aranorm spec export --preset deep --metadata-json '{"team": "search"}' -o spec.json
$ aranorm spec validate spec.json
$ aranorm serve --spec spec.json --port 8765
```

---

## Shell completion

The CLI does not ship its own completion, but because every command is a
simple sub-command name, a lightweight bash completion is enough. Add this to
your `~/.bashrc`:

```bash
_aranorm_completions() {
  local commands="analyze anaphora batch batchreport buckwalter capabilities chunk cluster coherence collocations compare complexity complexityreport concordance contrast corpus dates datesreport dedupe describe detect diagnose dialect dialectreport diff emotions emotionsreport entities entitiesreport explain extract figurate figuratereport numbersreport pronounsreport fillers fillersreport loansreport rootsreport idiomsreport freqprofile idioms info keywordreport keywords lemmatize loans ngrams normalize numbers overlap plugins profile pronouns quality qualityreport quotation readability readabilityreport redact report rhythm roots rquestions search sentences sentiment sentimentreport serve similar snapshot spec spelling spellingreport stem stopwords stream style stylereport summarize summaryreport textprofile timeline tokenize topics topicsreport quotreport version wordplay"
  local cur="${COMP_WORDS[COMP_CWORD]}"
  if [ "$COMP_CWORD" -eq 1 ]; then
    COMPREPLY=( $(compgen -W "$commands" -- "$cur") )
  else
    COMPREPLY=( $(compgen -f -- "$cur") )   # fall back to filename completion
  fi
}
complete -F _aranorm_completions aranorm
```

Zsh users can get the same effect with
`autoload -Uz bashcompinit && bashcompinit` before sourcing the snippet.

---

**See also** — [GitHub repository](https://github.com/Alqudimi/AraNorm) ·
[PyPI package](https://pypi.org/project/aranorm/) ·
Library API and presets: see the project `README.md`.
