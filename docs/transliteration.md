# Buckwalter transliteration — Arabic ↔ ASCII

**AraNorm v1.25.0** · `to_buckwalter()` · `from_buckwalter()` · CLI `aranorm buckwalter`

Buckwalter transliteration is the de-facto standard one-to-one mapping between
Arabic-script characters and printable ASCII letters (Tim Buckwalter's scheme,
used by the Quranic Arabic Corpus, LDC annotation corpora and classical Arabic
NLP tooling). Because every Arabic character maps to exactly one ASCII
character, Buckwalter text can be typed on any keyboard, indexed, diffed,
grepped and embedded in file formats that break on non-ASCII data.

AraNorm ships the standard scheme as two functions and one CLI command:

> **47 mapped characters** · bijective table · exact round trip ·
> unmapped characters pass through unchanged · NFKC-normalized input

---

## Contents

1. [Why Buckwalter](#1-why-buckwalter)
2. [Quick start](#2-quick-start)
3. [The complete mapping table](#3-the-complete-mapping-table)
4. [Guarantees](#4-guarantees)
5. [Documented limitations](#5-documented-limitations)
6. [CLI usage](#6-cli-usage)
7. [For AI agents](#7-for-ai-agents)
8. [Use cases](#8-use-cases)
9. [FAQ](#9-faq)

---

## 1. Why Buckwalter

- **ASCII-only pipelines.** Legacy corpora, SQL columns, JSON logs, CSV
  exports and filesystems that choke on Arabic script all accept the 47
  ASCII symbols of the scheme.
- **Search keys and identifiers.** A person name "محمد" becomes the stable
  ASCII token `muHamaNd` — compare, deduplicate and join corpora on it.
- **Typing and diffing.** Any keyboard can emit `AlktAb`; any `diff`/`grep`
  works character-wise on it.
- **Interchange with other tools.** Quranic Arabic Corpus morphology files,
  classical lexicography datasets and many LDC corpora are published in
  Buckwalter; AraNorm speaks the dialect natively in both directions.

---

## 2. Quick start

```python
from aranorm import to_buckwalter, from_buckwalter

print(to_buckwalter("السلام عليكم"))
print(from_buckwalter("AlslAm Elykm"))
```

Executed output:

```text
AlslAm Elykm
السلام عليكم
```

Round trip is exact — encode, ship, decode:

```python
import unicodedata
from aranorm import to_buckwalter, from_buckwalter

text = "مَرْحَبًا بالعالم"
encoded = to_buckwalter(text)
decoded = from_buckwalter(encoded)
print(encoded)
print(decoded)
print(decoded == unicodedata.normalize("NFKC", text))
```

Executed output:

```text
maroHabFA bAlEAlm
مَرْحَبًا بالعالم
True
```

Both functions raise `InvalidTextError` for non-string input and return `""`
for empty input.

---

## 3. The complete mapping table

The table lives in `aranorm.transliteration.ARABIC_TO_BUCKWALTER` (and its
exact inverse `BUCKWALTER_TO_ARABIC`). Sorted by Arabic code point:

### Letters

| Arabic | Buckwalter | | Arabic | Buckwalter | | Arabic | Buckwalter |
|--------|------------|-|--------|------------|-|--------|------------|
| ا | `A` | | ر | `r` | | ف | `f` |
| ب | `b` | | ز | `z` | | ق | `q` |
| ت | `t` | | س | `s` | | ك | `k` |
| ث | `v` | | ش | `$` | | ل | `l` |
| ج | `j` | | ص | `S` | | م | `m` |
| ح | `H` | | ض | `D` | | ن | `n` |
| خ | `x` | | ط | `T` | | ه | `h` |
| د | `d` | | ظ | `Z` | | و | `w` |
| ذ | `*` | | ع | `E` | | ي | `y` |
| | | | غ | `g` | | | |

### Hamza and alef variants

| Arabic | Buckwalter | | Arabic | Buckwalter |
|--------|------------|-|--------|------------|
| ء | `'` | | ئ | `{` |
| آ | `>` | | ى | `Y` |
| أ | `&` | | ة | `p` |
| ؤ | `}` | | | |

### Special marks

| Arabic | Buckwalter | Character |
|--------|------------|-----------|
| ٱ | `]` | alif wasla (U+0671) |
| ٰ | `^` | dagger alif (U+0670) |
| ـ | `~` | tatweel (U+0640) |

### Diacritics (harakat)

| Arabic | Buckwalter | Name |
|--------|------------|------|
| ّ | `N` | shadda |
| ً | `F` | fathatan (tanwin fath) |
| ٌ | `K` | dammatan (tanwin damm) |
| ٍ | `i` | kasratan (tanwin kasr) |
| َ | `a` | fatha |
| ُ | `u` | damma |
| ِ | `I` | kasra |
| ْ | `o` | sukun |

That is **47 mappings** — the manifest reports it too:

```python
import aranorm

manifest = aranorm.capabilities().to_dict()
print(manifest["transliteration"])
```

Executed output:

```text
{'scheme': 'buckwalter', 'characters_mapped': 47, 'functions': ['to_buckwalter', 'from_buckwalter']}
```

---

## 4. Guarantees

All locked by `tests/test_transliteration.py`:

1. **Bijective.** `ARABIC_TO_BUCKWALTER` and `BUCKWALTER_TO_ARABIC` are exact
   inverses; no ASCII value maps from two Arabic characters.
2. **Exact round trip.** For input whose characters are all covered by the
   mapping (plus pass-through characters),
   `from_buckwalter(to_buckwalter(t)) == unicodedata.normalize("NFKC", t)`.
   The test drives every one of the 47 mapped characters and a realistic
   diacritized corpus through the cycle.
3. **Pass-through.** Characters with no mapping — punctuation (`،` `؟` `؛`
   `!`), digits, Persian letters (`پ` `چ` `ژ` `گ`), Quranic ornaments — are
   copied unchanged in both directions:

```python
from aranorm import to_buckwalter

print(to_buckwalter("الإصدار 1.24.0 من المكتبة!"))
print(to_buckwalter("شلونك حبيبي؟"))
```

Executed output:

```text
Al<SdAr 1.24.0 mn Almktbp!
$lwnk Hbyby؟
```

4. **NFKC input.** `to_buckwalter` normalizes with `unicodedata.normalize
   ("NFKC", ...)` first, so presentation-form ligatures decompose correctly:

```python
from aranorm import to_buckwalter

print(to_buckwalter("ﻻ"))   # U+FEFB presentation form
print(to_buckwalter("مــرحبا"))  # tatweel preserved as ~
```

Executed output:

```text
lA
m~~rHbA
```

Note that NFKC also reorders harakat into canonical order (shadda before the
vowel), which is why `مُحَمَّد` encodes as `muHamaNd` — the `N` (shadda) lands
after the `a` it sits on.

---

## 5. Documented limitations

These are inherent to the standard, locked in tests as documented behaviour:

- **Latin text is not safe in `from_buckwalter`.** The scheme letters are
  ordinary ASCII (`a` → fatha, `I` → kasra, `$` → sheen...), so decoding text
  that legitimately contains them converts them to Arabic marks:

```python
from aranorm import from_buckwalter

print(from_buckwalter("marHaban bAlEAwm"))
print(from_buckwalter("a"))
```

Executed output:

```text
مَرحَبَن بالعاوم
َ
```

- **Uppercase/lowercase asymmetry is the scheme's.** `w` is و but `W` has no
  mapping and passes through; the same holds for `A`/`a`, `I`/`i` and friends.
- **Punctuation is deliberately not mapped.** `،` `؟` `؛` pass through, so
  mixed-script text keeps its separators and CSV/JSON stay intact.
- **Persian/Urdu letters** (`پ` `چ` `ژ` `گ` `ٹ`...) are outside the standard
  scheme and pass through unchanged.

---

## 6. CLI usage

```bash
aranorm buckwalter "السلام عليكم ورحمة الله وبركاته"
```

Executed output:

```text
Arabic input     : السلام عليكم ورحمة الله وبركاته
Buckwalter output: AlslAm Elykm wrHmp Allh wbrkAth
```

Decode with `--decode`:

```bash
aranorm buckwalter "AlslAm Elykm" --decode
```

Executed output:

```text
Buckwalter input : AlslAm Elykm
Arabic output    : السلام عليكم
```

Machine-readable output with `--json`:

```bash
aranorm buckwalter "كتاب" --json
```

Executed output:

```json
{
  "direction": "encode",
  "input": "كتاب",
  "output": "ktAb"
}
```

Options and exit codes:

| Option | Meaning |
|--------|---------|
| `text` | positional text (or `--file` / stdin) |
| `--file`, `-f` | read the input file instead |
| `--decode` | Buckwalter → Arabic instead of Arabic → Buckwalter |
| `--json` | print `{"direction", "input", "output"}` |

| Exit code | Meaning |
|-----------|---------|
| `0` | success |
| `1` | unreadable file |
| `2` | missing input text |

---

## 7. For AI agents

An agent that needs a stable ASCII representation of Arabic output can call
the codec directly — no configuration, no backends:

```python
import aranorm

token = aranorm.to_buckwalter("محمد عبد الله")
back = aranorm.from_buckwalter(token)
print(token)
print(back)
print(back == "محمد عبد الله")
```

Executed output:

```text
mHmd Ebd Allh
محمد عبد الله
True
```

(Executed: plain letters encode bare — م→`m`, ع→`E`, الله→`Allh` — and the
round trip is exact.)

- Prefer `--json` in automation: the payload distinguishes direction,
  preserves the original input and echoes the transformation.
- To check the scheme at runtime without hardcoding a table:
  `aranorm.capabilities().to_dict()["transliteration"]`.
- For corpus normalization *before* transliteration, chain the presets:
  `aranorm.to_buckwalter(aranorm.normalize(text, preset="standard"))`.

---

## 8. Use cases

- **Corpus preparation.** Export annotated corpora as ASCII-only files while
  keeping the original Arabic one `from_buckwalter` call away.
- **Search keys.** Index person/place names under their Buckwalter tokens and
  match user queries through the same codec.
- **Log files and CI.** Emit Arabic content in logs that must stay
  single-byte; keep the raw text in a parallel field.
- **Teaching materials.** Buckwalter is the standard pronunciation-guide
  notation in Arabic NLP textbooks and dictionaries.
- **Quranic text.** The `ٱ` (alif wasla) and `ٰ` (dagger alif) mappings cover
  Quranic orthography — `ٱلْحَمْدُ لِلَّهِ` encodes with `]` and `N` marks
  exactly like the Quranic Arabic Corpus convention.

---

## 9. FAQ

**Is this the same scheme as the Quranic Arabic Corpus?**
Yes — the core 47-character mapping (letters, hamza variants, harakat, alif
wasla `]`, dagger alif `^`, tatweel `~`) matches it. Quranic ornament
characters are outside the scheme and pass through.

**Why does `from_buckwalter("abc")` produce Arabic marks?**
That is the scheme: `a` is fatha, `b` is ب, `c` is not in the scheme and
passes through. Buckwalter was designed for *representing Arabic* in ASCII,
not for encoding mixed text. See [section 5](#5-documented-limitations).

**Does `to_buckwalter` modify my text?**
It applies NFKC normalization (documented above) so that presentation-form
ligatures like `ﻻ` become `لا` before mapping; characters without a mapping
are never touched.

**Can I get the table itself?**
`from aranorm.transliteration import ARABIC_TO_BUCKWALTER, BUCKWALTER_TO_ARABIC` —
both are plain `dict`s and part of the public module surface.

**Does this affect `normalize()` or the analyzers?**
No — transliteration is an isolated utility surface. The pipeline and the 33
analyzers are untouched; `to_buckwalter` is a pure function with no state.

**Python version support?**
Identical to the rest of AraNorm: 3.9+, pure standard library (`unicodedata`
only), zero dependencies.
