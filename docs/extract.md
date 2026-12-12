# One-call extraction — `extract()`

**AraNorm v1.28.0** · `extract()` · `ExtractResult` · `ExtractedEntity` · CLI `aranorm extract`

Every pipeline that feeds downstream tools needs the opposite of
normalization: not *remove* the URLs, emojis, hashtags and Arabizi
tokens — *pull them out* as structured records. Before 1.28.0 that
required hand-writing regexes and hoping they matched what the engine
actually removes. The one-call extraction surface closes the gap with
one function that reuses the **exact patterns the processors and
`diagnose()` use**, so what `extract()` finds is by construction what
the engine would strip::

    from aranorm import extract

    result = extract("راسلني على info@site.com أو زر https://site.com #تقنية")
    result.count          # 3
    for entity in result.entities:
        print(entity.kind, entity.value, entity.start, entity.end)

> **137 named public exports** · 8 entity kinds · pure deterministic
> detection (no pipeline state) · disjoint by construction — every
> character claimed by at most one kind · typical cost < 1 ms

---

## Contents

1. [Why an extraction surface](#1-why-an-extraction-surface)
2. [Quick start](#2-quick-start)
3. [The 8 entity kinds and ownership rules](#3-the-8-entity-kinds-and-ownership-rules)
4. [The ExtractedEntity record](#4-the-extractedentity-record)
5. [The ExtractResult record](#5-the-extractresult-record)
6. [Filtering by kind](#6-filtering-by-kind)
7. [CLI: `aranorm extract`](#7-cli-aranorm-extract)
8. [Errors you can get](#8-errors-you-can-get)
9. [extract() vs diagnose() vs processors](#9-extract-vs-diagnose-vs-processors)
10. [For AI agents](#10-for-ai-agents)
11. [Use cases](#11-use-cases)
12. [FAQ](#12-faq)

---

## 1. Why an extraction surface

- **Extraction is the other half of cleaning.** Social-media and
  support-ticket pipelines constantly need both directions: keep the
  text but *keep the URLs too* (for link shorteners, analytics,
  replies). Until now the patterns lived inside the processors —
  correct but not exposed as data.
- **The patterns are the engine's own.** Every detector imports the
  exact regex the corresponding processor uses (`URL_PATTERN`,
  `EMAIL_PATTERN`, `HTML_PATTERN`, `MENTION_PATTERN`,
  `HASHTAG_PATTERN`, `ARABIZI_WORD_PATTERN` from
  `aranorm.utils.patterns`) and the emoji classifier from
  `EmojiProcessor` itself. If the engine's definition of "URL" ever
  changes, extraction changes with it — no drift, ever.
- **Disjoint by construction.** Ownership rules (§3) guarantee every
  character is claimed by at most one entity kind, so `len()` sums and
  offset math are always exact — and results are deterministic:
  identical input, identical output, no timestamps, no randomness.
- **Completes the one-call lifecycle.** `diagnose` (what is wrong?) →
  `extract` (what is inside?) → `normalize` (do it) → `explain` (what
  happened?) → `compare`/`similarity` (did meaning shift?).

## 2. Quick start

```python
from aranorm import extract

result = extract("راسلني على info@site.com أو زر https://site.com #تقنية")
result.count
# 3
result.kinds_found
# ('urls', 'emails', 'hashtags')

for entity in result.entities:
    print(entity.kind, repr(entity.value), entity.start, entity.end)
# emails 'info@site.com' 11 24
# urls 'https://site.com' 31 47
# hashtags '#تقنية' 48 54
```

Digits come back foldable to ASCII via `ascii_value`, and Arabizi
tokens are first-class entities:

```python
from aranorm import extract

extract("السعر ٥٦ ريالاً")["numbers"][0].ascii_value
# '56'
extract("تواصل @admin يا 7abibi").filter("arabizi")[0].value
# '7abibi'
```

Empty text (or text with nothing extractable) is valid and yields an
empty result — never an error:

```python
from aranorm import extract

extract("نص عربي صافٍ").is_empty
# True
extract("").count
# 0
```

## 3. The 8 entity kinds and ownership rules

`EXTRACT_KINDS` is the stable tuple of the eight kinds, in detection
priority order:

```python
from aranorm import EXTRACT_KINDS

EXTRACT_KINDS
# ('urls', 'emails', 'html', 'mentions', 'hashtags', 'emojis', 'arabizi', 'numbers')
```

Detection runs in four priority tiers; each tier only claims characters
not already claimed:

1. **Structural kinds own their pattern spans** — `urls`, `emails`,
   `html`, `mentions`, `hashtags` scan with the processor regexes and
   claim every match, whatever it contains (so the digits inside
   `http://a.io/2026` belong to the URL, not to `numbers`).
2. **`emojis`** — emoji code points outside all structural spans.
3. **`arabizi`** — Latin-script tokens *inside Arabic text*, outside
   all claimed spans (the same definition the diagnose surface uses).
   The token keeps its own digits: `7abibi` is one Arabizi entity, not
   a number plus a word.
4. **`numbers`** — digit runs (ASCII, Arabic-Indic or Persian) outside
   every claimed span.

Two consequences worth knowing:

```python
from aranorm import extract

# digits inside a URL belong to the URL — one entity, not two
extract("زر http://a.io/2026 اليوم").count
# 1

# a hashtag with an emoji inside is claimed by the hashtag first
extract("الوسم #تقنية😊 اليوم").kinds_found
# ('hashtags',)
```

## 4. The ExtractedEntity record

Every entity is a frozen dataclass:

| Field | Meaning |
|---|---|
| `kind` | One of `EXTRACT_KINDS` — stable identifier |
| `value` | The exact matched text (hashtags include the leading `#`, mentions the leading `@`) |
| `start` | Offset of the first character in the original text |
| `end` | Offset one past the last character — `text[start:end] == value` always holds |
| `context` | Deterministic ±10-character snippet of the original text |

`ascii_value` is a convenience that folds every Arabic-Indic/Persian
digit to ASCII (`٥٦` → `56`); number entities therefore always
serialize to plain ASCII through it. Each record has `to_dict()` for
JSON-serializable output:

```python
from aranorm import extract

entity = extract("سجل: user@corp.net")["emails"][0]
entity.to_dict()
# {'kind': 'emails', 'value': 'user@corp.net', 'start': 5, 'end': 18,
#  'context': 'سجل: user@corp.net'}
```

## 5. The ExtractResult record

`extract()` returns a frozen `ExtractResult`:

| Member | Meaning |
|---|---|
| `text` | The source text, unchanged |
| `entities` | Every entity, sorted by `start` (ties by `end`, then `kind`) |
| `count` | `len(entities)` |
| `is_empty` | `True` when nothing was found |
| `kinds_found` | Kinds that occurred, in stable `EXTRACT_KINDS` order |
| `filter(kind)` | Entities of one kind in document order |
| `by_kind()` | `{kind: entities}` grouped dict, keys in stable order |
| `result[i]` | Integer indexing — `result[0]` is the first entity |
| `result["emails"]` | Kind-name sugar — same as `filter("emails")` |
| `iter(result)` | Iterates every entity in document order; `len(result)` is the count |
| `"emails" in result` | `True` when at least one entity of that kind exists |
| `to_dict()` / `to_json()` | Plain dict / JSON string (`ensure_ascii=False`) |

```python
from aranorm import extract

result = extract("النص <b>عريض</b> جداً 😊")
len(result)
# 3
result[0].kind
# 'html'
result.by_kind().keys()
# dict_keys(['html', 'emojis'])
```

## 6. Filtering by kind

Pass kind names positionally to extract only what you need. Unknown
names raise `ConfigurationError`; duplicated names are deduplicated;
passing all eight kinds equals the default call exactly:

```python
from aranorm import extract

emails_and_numbers = extract("راسل a@b.com أو زر https://x.y في 2026", "emails", "numbers")
[(e.kind, e.value) for e in emails_and_numbers]
# [('emails', 'a@b.com'), ('numbers', '2026')]
```

```python
from aranorm import extract, EXTRACT_KINDS

a = extract("راسل a@b.com في 2026")
b = extract("راسل a@b.com في 2026", *EXTRACT_KINDS)
a.to_dict() == b.to_dict()
# True
```

## 7. CLI: `aranorm extract`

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

- `--file` / `-f PATH` — read the text from a file (file not found →
  error on stderr, exit code 1); with no text and no file the command
  reads stdin.
- `--kinds` / `-k urls,emails` — comma-separated filter (same kinds,
  same `ConfigurationError` message as the API on an unknown name).
- `--json` — machine-readable output (`to_dict()`), for agents and
  shell pipelines.

```console
$ aranorm extract "السعر ٥٦ ريالاً والوزن ٧٥ كغم" -k numbers
Entities : 2
  numbers:
    '٥٦' @ [6:8]
      context: 'السعر ٥٦ ريالاً وا'
    '٧٥' @ [23:25]
      context: 'اً والوزن ٧٥ كغم'
```

```console
$ echo "سجل: user@corp.net — http://a.io/x" | aranorm extract
Entities : 2
  urls:
    'http://a.io/x' @ [21:34]
      context: 'orp.net — http://a.io/x'
  emails:
    'user@corp.net' @ [5:18]
      context: 'سجل: user@corp.net — http://'
```

## 8. Errors you can get

| Situation | Exception | Message |
|---|---|---|
| `text` is not a `str` | `InvalidTextError` | names the received type |
| Unknown kind in `*kinds` or in `filter()` | `ConfigurationError` | lists all valid kinds |
| Empty text | — | valid; empty result, never an error |
| CLI file not found | exit code 1 | `Error: file not found: …` on stderr |

```python
from aranorm import extract
from aranorm.exceptions import ConfigurationError, InvalidTextError

extract(42)
# InvalidTextError: text must be a str, got int
extract("نص", "bogus")
# ConfigurationError: unknown extraction kind: 'bogus' (valid kinds: urls, emails, html, mentions, hashtags, emojis, arabizi, numbers)
```

## 9. extract() vs diagnose() vs processors

| | `diagnose()` | `extract()` | processors |
|---|---|---|---|
| Question answered | What is wrong with this text? | What structured things are inside? | What should the text become? |
| Returns | `Finding` kinds + verified `normalize(...)` recommendation | disjoint `ExtractedEntity` records with offsets | new text + `NormalizationResult` |
| Shares | the same patterns/charsets | the same patterns/charsets | own the patterns |
| Since | 1.27.0 | 1.28.0 | 1.0.0 |

The three surfaces cannot disagree: `diagnose` flags a URL because the
processor would remove it; `extract` returns that URL because the same
`URL_PATTERN` found it; `normalize(preset="social_media")` removes it.
If you ever need "clean text + the removed items", that is
`extract(text)` + `normalize(text, preset="social_media")` — two calls,
zero drift between them.

## 10. For AI agents

- **One import, one call:** `from aranorm import extract` →
  `extract(text, *kinds)`. Kinds you can pass: `urls`, `emails`,
  `html`, `mentions`, `hashtags`, `emojis`, `arabizi`, `numbers`
  (`EXTRACT_KINDS` is the authoritative tuple).
- **Offsets are real:** `text[start:end] == value` for every entity;
  build highlighters and annotation overlays without re-matching.
- **JSON everywhere:** `result.to_json()` in Python,
  `aranorm extract "…" --json` in the shell — both emit the same
  structure (`text`, `count`, `kinds_found`, `entities[]`).
- **Deterministic:** same input → same output, every time; safe to
  snapshot in tests.
- **Discoverability:** `aranorm capabilities --json` lists the
  extraction kinds and this guide; `llms-full.txt` contains the full
  text of this page.

## 11. Use cases

- **Social-media analytics:** keep the post text *and* the hashtags,
  mentions, emojis and links as structured columns for the dashboard.
- **Support tickets:** pull emails and order numbers (Arabic-Indic
  `٥٦` → `56` via `ascii_value`) before routing the ticket.
- **RAG preprocessing:** extract `arabizi` and `numbers` to decide per
  chunk whether transliteration or digit folding is needed.
- **Moderation pre-pass:** HTML and URL spans are claimed first, so
  entity counts cannot double-count content inside links.
- **Dataset hygiene:** verify a corpus is truly Arabic-only by
  asserting `extract(line, "arabizi").is_empty` — `arabizi` *is* the
  Latin-in-Arabic kind; fully-Latin documents are reported by
  `diagnose()`'s informational `latin_only` finding instead.

## 12. FAQ

**Does `extract` modify the text?** Never — `result.text` is the input,
unchanged; extraction is pure detection.

**Why is `7abibi` Arabizi but `2026` a number?** Ownership rules (§3):
Arabizi tokens claim their own digits; standalone digit runs are
`numbers`.

**Are hashtags returned with `#`?** Yes — `value` includes the leading
`#` (and mentions the leading `@`), exactly the span the processor
would remove.

**Does it work on pure-Latin or pure-English text?** Structural kinds,
emojis and numbers do. `arabizi` requires Arabic context by definition
(Latin *inside Arabic text*) — use `diagnose()`'s `latin_only` finding
to detect fully-Latin documents.

**Can the same character appear in two entities?** No — disjoint by
construction (§3); every character is claimed by at most one kind.

**Where do the patterns come from?** `aranorm.utils.patterns` and
`EmojiProcessor` — the same objects the processors and `diagnose()`
use, so extraction can never drift from what the engine removes.

**Is it fast?** Detection is pure regex/charset scanning with no
pipeline construction — well under a millisecond for typical social
texts.
