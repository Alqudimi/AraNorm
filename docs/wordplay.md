# One-call wordplay — `wordplay()`

**AraNorm v1.35.0** · `wordplay()` · `WordplayResult` · `WordplayMention` · `analyze_wordplay()` · CLI `aranorm wordplay`

The classical question *"هل هذا النص فيه تورية أو جناس أو سجع؟"* ("does this
text play with words?") now has a one-call answer. The engine has been in
AraNorm since 1.17.0 (`WordPlayAnalyzer`, the `wordplay` CLI command and the
`analyze_wordplay` one-shot) — but until 1.35.0 there was no top-level
one-call import. The one-call wordplay surface closes that gap::

    from aranorm import wordplay

    r = wordplay(text)
    r.label               # "playful" / "moderate" / "literal"
    r.paronomasia_pairs   # near-homophone word pairs (jinās, tām + nāqiṣ)
    r.tamm_pairs          # exact-skeleton jinās pairs (jinās tām)
    r.saj_lines           # count of rhymed sentence-final words (saj')
    r.pun_words           # words punning over two distinct neighbours
    r.wordplay_density    # wordplay mentions per 100 words
    r.word_count          # total words used for the density computation
    r.mentions            # every hit with exact character offsets

> **165 named public exports** · deterministic, offline · no models, no
> network, no randomness · same input → same result · typical cost < 1 ms
> for a screenful of text

**One implementation, three entry points, zero drift.** 1.35.0 routes the
`wordplay` CLI handler through the new surface: `wordplay()` (top-level
import), `analyze_wordplay()` (analysis one-shot) and `aranorm wordplay`
(CLI) all call the exact same engine and can never disagree.

---

## Contents

1. [Why a wordplay surface](#1-why-a-wordplay-surface)
2. [Quick start](#2-quick-start)
3. [What each field detects](#3-what-each-field-detects)
4. [Mentions and exact offsets](#4-mentions-and-exact-offsets)
5. [Labels and density](#5-labels-and-density)
6. [Result record and JSON](#6-result-record-and-json)
7. [CLI: `aranorm wordplay`](#7-cli-aranorm-wordplay)
8. [Errors you can get](#8-errors-you-can-get)
9. [Recipes with the rest of the toolkit](#9-recipes-with-the-rest-of-the-toolkit)
10. [For AI agents](#10-for-ai-agents)
11. [FAQ](#11-faq)

---

## 1. Why a wordplay surface

- **"Is this text playful?" is a real product question.** Advertising
  copywriters, speech-writers, comedy platforms and literary datasets all
  need to *find* wordplay, not just normalize it away. Detection was
  buried inside the `analysis` namespace; now it is one import away.
- **Deterministic by construction.** No neural models, no API calls, no
  RNG. The label, the pairs and every offset are pure functions of the
  input text, so results are reproducible, cacheable and safe for
  offline environments and CI.
- **Offset-addressable output.** Every mention carries exact
  `start`/`end` character offsets into the *original* string, so
  downstream tools can highlight the played words without re-detecting.
- **Three entry points, one engine.** The one-call surface, the
  `analyze_wordplay` one-shot and the CLI command share
  `WordPlayAnalyzer` — the 1.35.0 CLI routing change makes drift
  structurally impossible.

## 2. Quick start

Executed against `pip install aranorm` (1.35.0):

```python
>>> from aranorm import wordplay
>>> r = wordplay("العلم يبني صاحبه، والعمل يرفع صاحبه")
>>> r.label
'moderate'
>>> r.paronomasia_pairs
[('العلم', 'والعمل')]
>>> r.wordplay_density
16.666666666666664
>>> r.word_count
6
```

A saj'-heavy text flips the label to `playful`:

```python
>>> saj = wordplay("مرّت السنون ورد. ثم جاءت الأخبار وسرد. ولم يبقَ إلا الفرد.")
>>> saj.label
'playful'
>>> saj.saj_lines
3
>>> saj.wordplay_density
8.333333333333332
```

Plain prose stays `literal` — and empty input is a valid verdict, not an
error:

```python
>>> wordplay("القمر يضيء الليل").label
'literal'
>>> wordplay("").label
'literal'
>>> wordplay("").wordplay_density
0.0
```

## 3. What each field detects

| Field | Figure | Meaning |
| --- | --- | --- |
| `paronomasia_pairs` | jinās (tām + nāqiṣ) | Distinct near-homophone word pairs that share a skeleton but differ in one or two radicals — e.g. `العلم / والعمل`. |
| `tamm_pairs` | jinās tām | The *exact*-skeleton subset of the pairs above. |
| `saj_lines` | saj' | Number of sentence-final words that rhyme into rhythmic runs — the signature of oratory, proverbs and advertising. |
| `pun_words` | pun | Single words that play over two distinct neighbours at once. |
| `wordplay_density` | — | Mentions per 100 words (`0.0` when there are no words). |
| `label` | — | `"playful"` (dense wordplay), `"moderate"` (some wordplay), `"literal"` (none). |
| `word_count` | — | Total words used for the density computation. |
| `mentions` | — | Every detected unit with `kind` (`"paronomasia"`, `"jinās_tām"`, `"saj"`, `"pun"`), the involved `pair` and exact offsets. |

## 4. Mentions and exact offsets

Each mention is a frozen `WordplayMention` record with `text`, `kind`,
`pair`, `start` and `end`. Offsets index the *original* input:

```python
>>> text = "العلم يبني صاحبه، والعمل يرفع صاحبه"
>>> m = wordplay(text).mentions[0]
>>> m.text
'العلم / والعمل'
>>> m.kind
'jinās_tām'
>>> m.pair
('العلم', 'والعمل')
>>> m.start, m.end
(0, 24)
>>> text[m.start:m.end] == text[:24]
True
```

The saj' mention in the three-line example is a single span covering the
rhymed run (`kind == "saj"`, `start == 0`, `end == 58` for that text).

## 5. Labels and density

- **`playful`** — wordplay is dense relative to length; expect jinās
  chains, saj' runs or repeated puns (poetry, proverbs, ad copy).
- **`moderate`** — real but sparse wordplay (a single jinās pair in a
  sentence, one saj' couplet). The six-word example above lands here.
- **`literal`** — no wordplay detected. Empty and whitespace-only input
  are also `literal` with density `0.0`; this is a valid verdict, not an
  error.
- `wordplay_density` is computed per 100 words and is stable across
  texts of different lengths — use it as a threshold for "how much does
  this document lean on wordplay" analytics (e.g. `density >= 10`
  ≈ playful-leaning corpus slice).

## 6. Result record and JSON

`WordplayResult` is a frozen dataclass; `to_dict()` rounds the density to
four decimals and matches the CLI JSON keys exactly:

```python
>>> wordplay("العلم يبني صاحبه، والعمل يرفع صاحبه").to_dict()
{'mentions': [{'text': 'العلم / والعمل', 'kind': 'jinās_tām', 'pair': ['العلم', 'والعمل'], 'start': 0, 'end': 24}], 'paronomasia_pairs': [['العلم', 'والعمل']], 'tamm_pairs': [['العلم', 'والعمل']], 'saj_lines': 0, 'pun_words': [], 'wordplay_density': 16.6667, 'label': 'moderate', 'word_count': 6}
```

`to_json(indent=2, ensure_ascii=False)` serializes the same payload;
`WordplayResult` and `WordplayMention` are re-exported at the top level,
so typed code can import them directly.

## 7. CLI: `aranorm wordplay`

```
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

JSON mode (`--json`) prints exactly `to_dict()`; `--file FILE, -f FILE`
reads the full file content and stdin is the fallback when no text or
file is given. Exit code `1` with a stderr message when the file does
not exist.

## 8. Errors you can get

| Error | When |
| --- | --- |
| `InvalidTextError` | non-`str` input, e.g. `wordplay(12345)` — the message includes the received type. |
| file-not-found (CLI) | `--file` path does not exist → stderr message + exit code 1. |

Empty and whitespace-only text never raise — they yield a `literal`
verdict.

## 9. Recipes with the rest of the toolkit

```python
from aranorm import wordplay, sentiment, normalize

# 1. Guard against wordplay before machine translation: heavy wordplay
#    degrades MT and TTS; route it to human review instead.
r = wordplay(advert)
if r.label == "playful" or r.wordplay_density >= 10:
    queue_human_review(advert)

# 2. Find quotable, punchy lines in a long speech transcript.
for line in transcript.split("."):
    if wordplay(line).saj_lines >= 2:
        highlights.append(line)

# 3. Normalize first, detect second, when diacritics vary across the corpus.
r = wordplay(normalize(raw_text, preset="standard"))
```

## 10. For AI agents

- Import once: `from aranorm import wordplay` — returns a frozen
  `WordplayResult` with `to_dict()` / `to_json()`; the CLI
  `aranorm wordplay [--json] [-f FILE]` prints the identical payload.
- Trust the offsets: `text[mention.start:mention.end]` always slices real
  characters of the input; highlight, don't re-detect.
- `label` is a verdict, not a score: use `wordplay_density` for ranking
  and thresholds, `label` for display.
- Deterministic and offline: identical input → identical payload, safe
  to cache; no model downloads, no network.
- The machine-readable capability manifest (`aranorm capabilities --json`)
  has a `wordplay` section with the labels, kinds and density unit.
- AI-readable docs: `llms.txt` and `llms-full.txt` ship in the package
  and on GitHub; this guide is included in `llms-full.txt`.

## 11. FAQ

**Does wordplay detection need models or dictionaries?** No — the engine
is lexicon- and pattern-based, fully deterministic, zero dependencies.

**Are the detected offsets stable?** Yes. Offsets index the original
input string byte-for-byte (character-for-character in Python terms).

**What is the difference between `paronomasia_pairs` and `tamm_pairs`?**
`tamm_pairs` is the exact-skeleton subset of `paronomasia_pairs` — the
strongest form of jinās, where the two words share every radical except
the point of variation.

**Why does a saj' mention have an empty `pair`?** Saj' is a run of
rhymed sentence-final words, not a pair — the `pair` fields are empty by
design and the span covers the run.

**Is `wordplay("")` an error?** No. Empty input is a valid `literal`
verdict with density `0.0`.

**Python version support?** Python >= 3.9, zero required dependencies,
MIT license.
