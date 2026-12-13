# One-call redaction — `redact()`

**AraNorm v1.29.0** · `redact()` · `RedactResult` · `RedactedToken` · CLI `aranorm redact`

Every pipeline that shares text with third parties needs the privacy
twin of extraction: not *find* the emails, URLs, mentions and
hashtags — *mask them* before the text reaches a log store, a
training corpus or an LLM prompt. Before 1.29.0 that meant bolting a
`re.sub` after your own detection logic and hoping the two agreed.
The one-call redaction surface closes the gap with one function that
**delegates detection to `extract()` — the engine's own patterns —
and splices stable, AI-friendly tokens over every match**::

    from aranorm import redact

    result = redact("راسلني على info@site.com أو زر https://site.com #تقنية 😊")
    result.redacted      # 'راسلني على [EMAIL] أو زر [URL] [HASHTAG] [EMOJI]'
    result.count         # 4
    result.tokens[0].original   # 'info@site.com'
    result.tokens[0].token      # '[EMAIL]'

> **141 named public exports** · 8 redactable kinds · zero drift from
> `extract()` by construction · deterministic single-pass splice ·
> reversible from the token list · typical cost < 1 ms

---

## Contents

1. [Why a redaction surface](#1-why-a-redaction-surface)
2. [Quick start](#2-quick-start)
3. [The default token vocabulary](#3-the-default-token-vocabulary)
4. [Why kind tokens instead of blanking](#4-why-kind-tokens-instead-of-blanking)
5. [Override knobs: `replacement` and `tokens`](#5-override-knobs-replacement-and-tokens)
6. [The RedactedToken and RedactResult records](#6-the-redactedtoken-and-redactresult-records)
7. [Kind filtering](#7-kind-filtering)
8. [`extract(...).redact()` — the method form](#8-extractredact--the-method-form)
9. [CLI: `aranorm redact`](#9-cli-aranorm-redact)
10. [Errors you can get](#10-errors-you-can-get)
11. [Reversibility contract](#11-reversibility-contract)
12. [For AI agents](#12-for-ai-agents)
13. [Use cases](#13-use-cases)
14. [FAQ](#14-faq)

---

## 1. Why a redaction surface

- **Masking is extraction's mirror image.** Support-ticket pipelines,
  chat exports, review dumps and log archives all need the same
  detection `extract()` provides, but for the opposite purpose: keep
  the text, drop the sensitive spans. Until 1.29.0 callers had to
  re-implement that splice themselves.
- **Zero drift, by construction.** `redact()` calls `extract()`
  internally — the exact patterns the processors use (`URL_PATTERN`,
  `EMAIL_PATTERN`, `HTML_PATTERN`, `MENTION_PATTERN`,
  `HASHTAG_PATTERN`, `ARABIZI_WORD_PATTERN` plus the
  `EmojiProcessor` classifier). If the engine's definition of "URL"
  ever changes, redaction changes with it. There is no second
  detection path to disagree with.
- **Disjoint spans, one deterministic pass.** Entities come out of
  `extract()` sorted and non-overlapping (every character claimed by
  at most one kind — digits inside a URL belong to the URL;
  `7abibi` is one Arabizi token, not a number plus a word), so the
  splice is a single left-to-right pass with exact offset math.
- **AI-friendly masking.** The default tokens (`[EMAIL]`, `[URL]`,
  …) preserve the *kind* of what was removed, so downstream models
  and analytics still see "one email, one URL" — semantics survive,
  values do not.

## 2. Quick start

```python
from aranorm import redact

# Mask everything the engine detects (all 8 kinds):
result = redact("راسلني على info@site.com أو زر https://site.com #تقنية 😊")
print(result.redacted)
# راسلني على [EMAIL] أو زر [URL] [HASHTAG] [EMOJI]
print(result.count)
# 4
print(result.kinds_redacted)
# ('urls', 'emails', 'hashtags', 'emojis')
for token in result.tokens:
    print(token.kind, "|", repr(token.original), "->", token.token, "| [", token.start, ":", token.end, "]")
# emails | 'info@site.com' -> [EMAIL] | [ 11 : 24 ]
# urls | 'https://site.com' -> [URL] | [ 31 : 47 ]
# hashtags | '#تقنية' -> [HASHTAG] | [ 48 : 54 ]
# emojis | '😊' -> [EMOJI] | [ 55 : 56 ]
```

Every offset satisfies `result.text[token.start:token.end] ==
token.original` — the mask is fully auditable.

## 3. The default token vocabulary

`REDACT_TOKENS` (exported at the top level) maps each of the 8
`EXTRACT_KINDS` to its stable default token:

| Kind | Token |
| --- | --- |
| `urls` | `[URL]` |
| `emails` | `[EMAIL]` |
| `html` | `[HTML]` |
| `mentions` | `[MENTION]` |
| `hashtags` | `[HASHTAG]` |
| `emojis` | `[EMOJI]` |
| `arabizi` | `[ARABIZI]` |
| `numbers` | `[NUMBER]` |

The vocabulary is deterministic and covered by tests; the capability
manifest (`aranorm.capabilities().redaction`) also publishes it for
machine consumers.

## 4. Why kind tokens instead of blanking

Blanking (`▇▇▇`) hides *that something was there*; kind tokens hide
*the value* while keeping the sentence readable and informative:

```python
from aranorm import redact

# Support ticket before an LLM hand-off:
ticket = "مرحبا، اسمي أحمد وبريدي ahmed@example.com. لا يعمل الرابط http://site.com/login 😡"
result = redact(ticket)
print(result.redacted)
# مرحبا، اسمي أحمد وبريدي [EMAIL]. لا يعمل الرابط [URL] [EMOJI]
print("masked chars:", result.original_chars)
# masked chars: 39
```

The redacted ticket still reads like a sentence, still says *an email
was mentioned* and *a link was broken* — an LLM answering "what is
broken?" has everything it needs without ever seeing the raw address.
Blanked text loses that signal.

## 5. Override knobs: `replacement` and `tokens`

Two mutually exclusive knobs cover the other styles:

```python
from aranorm import redact

# Uniform mask — no kind information leaks into the output:
result = redact("تواصل @admin على a@b.com", replacement="█")
print(result.redacted)
# تواصل █ على █

# Per-kind overrides (Arabic tokens work fine); unmapped kinds keep defaults:
result = redact("راسل a@b.com أو زر https://x.com", tokens={"emails": "[بريد]", "urls": "[رابط]"})
print(result.redacted)
# راسل [بريد] أو زر [رابط]
```

- `replacement` must be `str` or `None`; a non-`str` raises
  `ConfigurationError`.
- `tokens` must be a mapping kind → `str`; unknown kind keys,
  non-`str` values, or a non-mapping raise `ConfigurationError`.
- Passing **both** `replacement` and `tokens` raises
  `ConfigurationError` — the intent would be ambiguous.

## 6. The RedactedToken and RedactResult records

`RedactedToken` (frozen dataclass): `kind`, `original` (the exact
masked source text), `token` (what replaced it), `start`/`end`
(offsets into the *source* text, `text[start:end] == original`), plus
`to_dict()`.

`RedactResult` (frozen dataclass):

| Member | Meaning |
| --- | --- |
| `text` | source text, unchanged |
| `redacted` | masked text — entity spans replaced, everything else byte-identical |
| `tokens` | applied replacements in document order |
| `count` / `__len__` | number of applied tokens |
| `is_empty` | nothing was redacted (`redacted == text`) |
| `kinds_redacted` | kinds actually masked, in stable `EXTRACT_KINDS` order |
| `original_chars` | total source characters covered by tokens |
| `filter(kind)` | tokens of one kind (unknown kind → `ConfigurationError`) |
| `by_kind()` | dict grouped by kind, keys in stable order |
| iteration, `[0]` | token iteration / indexing |
| `["emails"]` | kind-name sugar (same as `filter`) |
| `"emails" in result` | at least one token of that kind |
| `to_dict()` / `to_json()` | JSON-serialisable payload (`ensure_ascii=False`) |

```python
import json
from aranorm import redact

result = redact("راسل a@b.com")
print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
# {
#   "text": "راسل a@b.com",
#   "redacted": "راسل [EMAIL]",
#   "count": 1,
#   "kinds_redacted": [
#     "emails"
#   ],
#   "tokens": [
#     {
#       "kind": "emails",
#       "original": "a@b.com",
#       "token": "[EMAIL]",
#       "start": 5,
#       "end": 12
#     }
#   ]
# }
```

## 7. Kind filtering

Exactly like `extract()`: pass kind names positionally to redact only
those kinds — everything else stays in the clear.

```python
from aranorm import redact

result = redact("زر https://x.com أو راسل a@b.com", "emails")
print(result.redacted)
# زر https://x.com أو راسل [EMAIL]
```

Arabizi tokens keep their digits (`7abibi` is one Arabizi entity, not
a number plus a word) and numbers fold context-free:

```python
from aranorm import redact

result = redact("مرحبا يا 7abibi و رقمي ٠٥٥")
print(result.redacted)
# مرحبا يا [ARABIZI] و رقمي [NUMBER]
print(repr(result["arabizi"][0].original))
# '7abibi'
```

## 8. `extract(...).redact()` — the method form

`ExtractResult` gained a `redact()` method that applies the exact
same splice to entities **already detected — no re-detection**, so the
two surfaces can never disagree:

```python
from aranorm import extract

result = extract("راسلني على info@site.com أو زر https://site.com").redact()
print(result.redacted)
# راسلني على [EMAIL] أو زر [URL]
```

The method accepts the same `*kinds`, `replacement` and `tokens`
parameters and raises the same errors as the module-level function.

## 9. CLI: `aranorm redact`

The 56th sub-command mirrors the Python API: positional text (or
`--file/-f`, or stdin), `--kinds` (comma-separated), `--replacement/-r`
and `--json`.

```console
$ aranorm redact "راسلني على info@site.com أو زر https://site.com #تقنية 😊"
Redacted : 4
راسلني على [EMAIL] أو زر [URL] [HASHTAG] [EMOJI]
Replacements:
  emails: 'info@site.com' -> [EMAIL] @ [11:24]
  urls: 'https://site.com' -> [URL] @ [31:47]
  hashtags: '#تقنية' -> [HASHTAG] @ [48:54]
  emojis: '😊' -> [EMOJI] @ [55:56]

$ aranorm redact "مرحبا يا 7abibi و رقمي ٠٥٥" --kinds numbers
Redacted : 1
مرحبا يا 7abibi و رقمي [NUMBER]
Replacements:
  numbers: '٠٥٥' -> [NUMBER] @ [23:26]

$ aranorm redact "تواصل @admin على a@b.com" -r █
Redacted : 2
تواصل █ على █
Replacements:
  mentions: '@admin' -> █ @ [6:12]
  emails: 'a@b.com' -> █ @ [17:24]

$ aranorm redact "راسل a@b.com" --json
{
  "text": "راسل a@b.com",
  "redacted": "راسل [EMAIL]",
  "count": 1,
  "kinds_redacted": [
    "emails"
  ],
  "tokens": [
    {
      "kind": "emails",
      "original": "a@b.com",
      "token": "[EMAIL]",
      "start": 5,
      "end": 12
    }
  ]
}
```

## 10. Errors you can get

| Situation | Exception |
| --- | --- |
| `text` not a `str` (`42`, `None`, `["نص"]`, bytes…) | `InvalidTextError` |
| unknown kind in `*kinds` (e.g. `"bogus"`) | `ConfigurationError` (message lists the 8 valid kinds) |
| unknown kind key in `tokens` | `ConfigurationError` |
| `replacement` not `str` | `ConfigurationError` |
| `tokens` not a mapping, or a token value not `str` | `ConfigurationError` |
| both `replacement` and `tokens` given | `ConfigurationError` |

Empty text is valid and yields an empty result; clean Arabic text
yields `is_empty == True` and `redacted == text`.

## 11. Reversibility contract

`redact()` is *auditable masking*, not destruction: with the token
list kept, the original is recoverable by splicing `original` back at
each recorded `start`, in document order (each prefix is fully
restored before the next token is reached, so `token.start` stays
valid). Keep `tokens` out of your logs if you want the mask to be
one-way — and remember the flag `replacement` mode exists precisely
for outputs where even the kind names must not survive.

The tests lock the contract end-to-end: same input → same output
(determinism), `text[start:end] == original` for every token
(auditability), and full un-redaction recovery (reversibility).

## 12. For AI agents

- Import surface: `from aranorm import redact, RedactResult, RedactedToken, REDACT_TOKENS` —
  all four are in `aranorm.__all__` (141 named exports total).
- One call, no setup: `redact(text)` masks all 8 kinds;
  `redact(text, "emails", "mentions")` scopes it;
  `redact(text, replacement="█")` blanks;
  `redact(text, tokens={"emails": "[بريد]"})` localises.
- The manifest (`aranorm.capabilities().to_dict()["redaction"]`)
  publishes `{"kinds": [...], "function": "redact", "default_tokens": {...}}`.
- JSON payloads via `result.to_dict()` / `result.to_json()` and
  `aranorm redact --json` drop straight into agent tool schemas.
- Detection is identical to `aranorm extract` — anything `extract`
  finds, `redact` masks; use them together (extract to *log* the
  inventory, redact to *ship* the text).

## 13. Use cases

- **LLM hand-off**: mask support tickets, reviews and chat exports
  before they enter a prompt, keeping `[EMAIL]`/`[URL]` semantics for
  the model.
- **Log hygiene**: redact `--file` over application logs before
  shipping to third-party aggregators.
- **Dataset preparation**: scrub corpora of emails/URLs/mentions
  while preserving a machine-readable inventory (`tokens`) for
  auditing.
- **PII-light analytics**: count "how many emails were mentioned"
  from `result.count` without the values ever leaving the process.
- **Arabic-first redaction**: Arabizi tokens (`7abibi`), Arabic-Indic
  digits (`٠٥٥`), Arabic hashtags and emojis are all detected by the
  same rules the engine uses.

## 14. FAQ

**Does `redact()` normalise the text too?** No — it is a pure
detection-and-splice transform; everything outside entity spans is
byte-identical to the input. Chain it with `normalize()` yourself:
`normalize(redact(text).redacted)` when you want both.

**Are tokens counted as words by `word_tokenize`?** They are plain
ASCII bracket tokens; run tokenisation on `result.redacted` as you
would on any text.

**Can I redact only numbers but keep prices?** Kind filtering is
all-or-nothing per kind; use `redact(text, "numbers")` and post-process
if you need threshold logic.

**What about overlapping entities?** Impossible by construction —
`extract()` guarantees disjoint spans (ownership rules in the
[extraction guide](extract.md#3-the-8-entity-kinds-and-ownership-rules)),
so every character is masked at most once.

**Is it fast?** Detection is the same pure pass `extract()` performs
(typically < 1 ms); the splice is a single left-to-right pass over the
disjoint spans. No pipeline is constructed.

---

*Guide added in AraNorm 1.29.0. English twin: `docs/redact.md`;
Arabic twin: `docs/ar/redact.md`. Part of the one-call lifecycle:
`diagnose()` → `extract()` → `redact()` → `normalize()` → `explain()` → `compare`.*
