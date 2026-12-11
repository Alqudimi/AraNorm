# Bundled Data Files & Formats — ملفات البيانات المرفقة

AraNorm's heuristic engines are powered by **data shipped inside the package**: dialect→MSA mapping tables, Arabizi transliteration tables, chat abbreviations, and a multi-dialect stop-words corpus. No downloads, no environment variables, no external services — the data travels with the wheel. This guide is the complete inventory: every file, its exact format, its entry counts (computed from the shipped files, not estimated), how the library locates them at runtime, and how you can load, extend, and override them for your own projects.

---

## Table of contents

1. [Inventory: every bundled file](#inventory-every-bundled-file)
2. [JSON data files, field by field](#json-data-files-field-by-field)
3. [Stop-word text lists](#stop-word-text-lists)
4. [How AraNorm locates data at runtime](#how-aranorm-locates-data-at-runtime)
5. [Inspecting and reusing the lists](#inspecting-and-reusing-the-lists)
6. [Extending and overriding](#extending-and-overriding)
7. [Contributing new entries](#contributing-new-entries)
8. [Encoding, format rules, and licensing](#encoding-format-rules-and-licensing)

---

## Inventory: every bundled file

Everything lives under `src/aranorm/data/` in the repository — that is 4 JSON files, 16 word/phrase lists in `stopwords/`, and 5 domain lists in `stopwords/domains/`: **25 files, 4,459 word/phrase entries plus 869 JSON entries**. Counts below are non-comment lines (words/phrases) as shipped in version 1.16.2.

### Mapping / reference files (`data/`)

| File | Format | Entries | Purpose | Loaded by |
|---|---|---|---|---|
| `dialect_mappings.json` | JSON object | 8 dialect tables, 292 mappings | Dialect → MSA whole-word rewrites | `RuleBasedMSAStrategy` (`dialect_target="msa"` pipelines) |
| `arabizi_mappings.json` | JSON object | 5 sections, 110 mappings | Arabizi digits/symbols/digraphs/letters/common words → Arabic | Machine-readable reference for the Arabizi tables (`ArabiziProcessor` embeds an equivalent table in code) |
| `chat_abbreviations.json` | JSON object | 38 abbreviations | Chat/social abbreviations → full Arabic forms | `WhatsAppNormalizer` (`aranorm.processors.platform_processors`) |
| `stopwords_categorized.json` | JSON object | 15 categories, 429 words | Stop words tagged by grammatical category (powers `stop_words_by_category`) | `StopWordsRegistry.get_by_category()` and the stats engine |

### Stop-word lists (`data/stopwords/`)

| File | Entries | Purpose | Registry scope |
|---|---|---|---|
| `universal.txt` | 2,449 | The default broadest list (MSA + dialect + modern tokens) | `universal` |
| `msa.txt` | 715 | Modern Standard Arabic function words (a strict subset of `universal.txt`) | `msa` |
| `egy.txt` | 107 | Egyptian function words | dialect `EGY` |
| `glf.txt` | 70 | Gulf function words | dialect `GLF` |
| `lev.txt` | 51 | Levantine function words | dialect `LEV` |
| `irq.txt` | 43 | Iraqi function words | dialect `IRQ` |
| `nor.txt` | 46 | North African function words | dialect `NOR` |
| `tun.txt` | 48 | Tunisian function words | dialect `TUN` |
| `yem.txt` | 40 | Yemeni function words | dialect `YEM` |
| `sdn.txt` | 97 | Sudanese function words — see [note](#notes-on-two-reserved-files) | — (not yet wired) |
| `filler.txt` | 99 | Spoken fillers (يعني، والله، خلاص…) | `filler` |
| `social_media.txt` | 58 | Social-platform vocabulary (بوست، لايك، فولو…) | `social` |
| `internet.txt` | 146 | Internet/tech tokens (www, http, brb, asap…) | `internet` |
| `arabizi.txt` | 22 | Arabizi function tokens (2na, 3la, 3nd…) | `arabizi` |
| `numbers.txt` | 10 | Bare digit tokens 0–9 | `numbers` |
| `phrases.txt` | 91 lines | Multi-word stop expressions (إن شاء الله، في الحقيقة…) — 2 single-token lines are skipped by the loader, so 89 phrases register | `PhraseStopProcessor` |

### Domain lists (`data/stopwords/domains/`)

| File | Entries | Domain | Loaded by |
|---|---|---|---|
| `legal.txt` | 84 | Legal boilerplate (إعمالاً، الأحكام، نافذ…) | `DomainStopProcessor(domains=["legal"])` |
| `medical.txt` | 72 | Medical chart boilerplate (الأعراض، الأدوية، مستمر…) | `DomainStopProcessor(domains=["medical"])` |
| `news.txt` | 78 | News-report verbs (أشار، أضاف، أعلن، وكشف…) | `DomainStopProcessor(domains=["news"])` |
| `religious.txt` | 78 | Religious-text function words (أخرجه، وسلم، يرحمه…) | `DomainStopProcessor(domains=["religious"])` |
| `academic.txt` | 55 | Academic boilerplate — see [note](#notes-on-two-reserved-files) | — (not yet wired) |

> **Tip:** the fastest way to see the *deduplicated* counts your library actually uses is the CLI: `aranorm info` prints the per-list word counts straight from the live registry (e.g. `msa: 715`, `egy: 102` after set-deduplication, `total_universal: 2449`).

#### Notes on two reserved files

`sdn.txt` and `academic.txt` ship in the package but are not yet consumed by an engine: the stop-words registry's dialect map covers `EGY, GLF, LEV, IRQ, NOR, TUN, YEM` only, and `DomainStopProcessor.get_supported_domains()` returns `{legal, medical, news, religious}`. `SDN` *is* a recognized dialect label for identification (`KNOWN_DIALECT_LABELS`), so the list is ready to be wired in a future release. Until then you can still use both files directly — see [Inspecting and reusing the lists](#inspecting-and-reusing-the-lists).

---

## JSON data files, field by field

### `dialect_mappings.json`

Top level: an object whose keys are dialect labels and whose values are `{dialectal_word: msa_word}` objects. Replacement is *whole-word* only (word-boundary assertions), and the strategy applies **longest source first** so longer phrases are not shadowed by their prefixes.

| Key | Mappings | Sample |
|---|---|---|
| `EGY` | 73 | `دلوقتي → الآن`, `ازاي → كيف` |
| `GLF` | 47 | `شلونك → كيف حالك`, `وايد → كثير` |
| `LEV` | 45 | `شو بدك → ماذا تريد`, `هلق → الآن` |
| `IRQ` | 31 | `أكو → يوجد`, `ماكو → لا يوجد`, `هواية → كثير` |
| `NOR` | 35 | `بزاف → كثير`, `ديال → خاص بـ` |
| `TUN` | 30 | `برشا → كثير`, `شنوة → ماذا` |
| `YEM` | 16 | `إيش → ماذا`, `وشو → ماذا هو` |
| `MSA` | 15 | discourse connectors (`بيد أن → غير أن`) |

### `arabizi_mappings.json`

Five sections, each an object mapping Arabizi → Arabic. (JSON duplicate keys keep the last occurrence — `common_words` resolves to 60 unique entries.)

| Section | Entries | Sample | Meaning |
|---|---|---|---|
| `digits` | 8 | `2 → ء`, `3 → ع`, `7 → ح` | Digits standing for Arabic letters |
| `symbols` | 3 | `@ → ع`, `$ → ش` | Symbol substitutions |
| `digraphs` | 13 | `sh → ش`, `kh → خ`, `3' → غ` | Two-character sequences resolved before single letters |
| `letters` | 26 | `a → ا`, `b → ب` … `z → ز` | One Latin letter → one Arabic letter |
| `common_words` | 60 | `ana → أنا`, `shukran → شكراً`, `yalla → يلا` | Whole-word vocabulary shortcuts |

### `chat_abbreviations.json`

A flat object of 38 `{abbreviation: expansion}` string pairs mixing Arabic-script and Latin-script forms:

```json
{
  "انشاءالله": "إن شاء الله",
  "اللة": "الله",
  "يسلموا": "شكراً",
  "lol": "هه",
  "btw": "بالمناسبة",
  "asap": "في أقرب وقت",
  "gm": "صباح الخير",
  "dm": "رسالة خاصة"
}
```

`WhatsAppNormalizer` applies these as whole-word replacements (case-sensitive as written).

### `stopwords_categorized.json`

An object of 15 categories, each an array of stop words. This powers category-level reporting (`result.stop_words_by_category`) and the category-scoped preserve options (`preserve_negation`, `preserve_emphasis`, `preserve_prepositions`).

| Category | Words | Sample |
|---|---|---|
| `prepositions` | 105 | في، من، إلى، على، عن |
| `pronouns` | 18 | أنا، أنت، أنتِ، أنتم |
| `conjunctions` | 32 | و، أو، ثم، لكن |
| `interrogatives` | 21 | ما، مَن، أين، متى |
| `demonstratives` | 18 | هذا، هذه، ذلك، تلك |
| `relative_pronouns` | 8 | الذي، التي، الذين |
| `negation` | 22 | لا، لم، لن، ليس |
| `emphasis` | 19 | إن، أن، قد، لقد |
| `particles` | 23 | قال، كان، كانت، يكون |
| `adverbs` | 33 | أيضاً، دائماً، فقط |
| `filler` | 32 | يعني، والله، خلاص |
| `social_media` | 29 | بوست، لايك، شير، فولو |
| `internet` | 33 | www، http، https، com |
| `arabizi` | 26 | 2، 3، 5، 6، 7 |
| `numbers` | 10 | 0–9 |

---

## Stop-word text lists

Every list is plain UTF-8 text, **one entry per line**, with:

- `#`-prefixed lines treated as comments and ignored (`egy.txt`, `glf.txt`, `filler.txt`, `internet.txt` use them as section headers),
- blank lines ignored,
- leading/trailing whitespace stripped.

Loaders deduplicate into Python sets, so a few files shrink slightly at load time (`egy.txt`: 107 lines → 102 unique words; `internet.txt`: 146 → 131; `sdn.txt`: 97 → 95; `filler.txt`: 99 → 98; `glf.txt`: 70 → 67). Phrases may contain spaces (`يلا بينا`, `قبل كذا`); `phrases.txt` entries with fewer than two tokens are skipped by the phrase loader — the two shipped single-token lines (`وبالتالي`, `وعليه`) are ignored, leaving **89 registered phrases**.

How the lists combine (verified against the shipped files):

- `msa.txt` is a **strict subset** of `universal.txt` (all 715 MSA words appear in it).
- Each dialect file contains words *not* in `universal.txt` (EGY: 47, GLF: 35, TUN: 24, NOR: 18, IRQ: 14, LEV: 12, YEM: 16) — that is why `scope="dialect_aware"` can remove words that `scope="universal"` leaves behind for a given dialect pairing.
- `universal.txt` additionally contains 1,636 words found in no other bundled list — it is a curated broad list, not a mechanical union.
- Dialect-scoped lookups check **MSA + that dialect** (`is_stop("كده", dialect="EGY")` is `True`; `is_stop("كده", dialect="GLF")` is `False`).

The supported dialect codes for stop-word scopes are exactly `EGY, GLF, LEV, IRQ, NOR, TUN, YEM, MSA` (validated by `StopWordsConfig.__post_init__`). Usage is covered in the [Stop Words guide](stopwords.md).

---

## How AraNorm locates data at runtime

There is no central data-loading service and no `importlib.resources` machinery. Each loader resolves the data directory **relative to its own module file**, which works identically from a wheel install, an sdist, and an editable install:

```python
# core/stop_words_registry.py (os.path form)
_DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "stopwords")

# processors/platform_processors.py and stages/dialect_norm.py (pathlib form)
_DATA_DIR = Path(__file__).resolve().parent.parent / "data"
```

Because `src/aranorm/data/` sits inside the package itself, wherever `aranorm` is importable from, the data is already next to it. Two packaging settings guarantee the files actually travel with builds:

- **Wheel** — `pyproject.toml` ships them as package data:
  ```toml
  [tool.setuptools.package-data]
  aranorm = [
      "data/*.json",
      "data/stopwords/*.txt",
      "data/stopwords/domains/*.txt",
      "py.typed",
  ]
  ```
- **sdist** — `MANIFEST.in` includes `graft src` (plus tests, docs, examples, scripts, and project metadata), so source distributions carry everything needed to develop and test.

Everything is loaded **lazily and cached**: the stop-word tries are built on first access per list; `dialect_mappings.json` and `chat_abbreviations.json` are wrapped in `functools.lru_cache(maxsize=1)`; `is_stop()` itself is LRU-cached (65,536 entries). After the first few calls, lookups cost no disk I/O at all. If a word-list file is missing, its loader degrades gracefully to an empty set; the JSON mapping loaders raise instead (`FileNotFoundError` when the file is absent, `ValueError` when the payload is not an object) — a missing mapping table means the stage cannot honor its contract. Recovery steps for missing data files are in [Troubleshooting](troubleshooting.md).

---

## Inspecting and reusing the lists

### From the command line

```bash
$ aranorm info
AraNorm v1.26.0

Stop-words registry:
  arabizi             :    22
  egy                 :   102
  filler              :    98
  ...
  total_universal     :  2449
```

### Finding the data directory on disk

The practical, install-agnostic recipe (works for wheel installs):

```python
from pathlib import Path
import aranorm

data_dir = Path(aranorm.__file__).resolve().parent / "data"
print(data_dir)                       # .../site-packages/aranorm/data
print(sorted(p.name for p in data_dir.iterdir()))
# ['arabizi_mappings.json', 'chat_abbreviations.json', 'dialect_mappings.json',
#  'stopwords', 'stopwords_categorized.json']
```

### Loading lists through the public API

Prefer the registry over raw file reads — you get the same deduplication, caching, and semantics as the pipeline:

```python
from aranorm import StopWordsRegistry

registry = StopWordsRegistry()

registry.get_stats()                          # per-list counts (dict)
registry.get_words("universal")               # {'آ', 'أ', ...} — 2,449 words
registry.get_words("msa")                     # 715 words
registry.get_words("dialect", dialects={"EGY", "GLF"})   # MSA + those dialects
registry.get_words("filler")
registry.get_all_dialects()                   # {'EGY': {...}, 'GLF': {...}, ...}
registry.get_by_category("pronouns")          # category sets
registry.is_stop("من")                        # True
registry.is_stop("كده", dialect="EGY")        # True
```

Domain and phrase lists have their own class-level helpers:

```python
from aranorm.processors import DomainStopProcessor, PhraseStopProcessor

DomainStopProcessor.get_supported_domains()      # {'legal', 'medical', 'news', 'religious'}
DomainStopProcessor.get_domain_words("medical")  # the raw domain set (72 words)

phrase_proc = PhraseStopProcessor()
phrase_proc.phrase_count                        # 89 registered phrases (91 lines − 2 single-token)
phrase_proc.get_phrases_found("في الحقيقة الأمر بسيط")
# ['في الحقيقة']
```

And the two reserved files are directly readable when you want them anyway:

```python
from pathlib import Path
import aranorm

stopwords_dir = Path(aranorm.__file__).resolve().parent / "data" / "stopwords"

def read_list(path):
    return {line.strip() for line in path.open(encoding="utf-8")
            if line.strip() and not line.startswith("#")}

sdn_words = read_list(stopwords_dir / "sdn.txt")        # 95 unique words (97 non-comment lines)
academic_words = read_list(stopwords_dir / "domains" / "academic.txt")  # 55 words
```

---

## Extending and overriding

AraNorm never mutates the bundled files; every extension mechanism lives in configuration or runtime objects:

**Add words on top of a scope** — the per-pipeline way (see [Stop Words](stopwords.md)):

```python
from aranorm import PipelineConfig, StopWordsConfig

config = PipelineConfig(
    preset="standard",
    stop_words_config=StopWordsConfig(
        mode="remove",
        scope="universal",
        custom_stop_words=frozenset({"شركة", "محدود"}),   # added on top
        excluded_stop_words=frozenset({"لا"}),             # never removed
    ),
)
```

**Replace the list entirely** — `scope="custom"` uses *only* your words (validated to be non-empty by `PipelineConfig.validate()`):

```python
StopWordsConfig(mode="remove", scope="custom",
                custom_stop_words=frozenset(read_list("my_words.txt")))
```

**Extend a live registry** — runtime additions to the universal trie, cache-safe:

```python
registry = StopWordsRegistry()
registry.add_custom({"كلمة", "أخرى"})     # is_stop() cache is invalidated for you
```

**Add stop phrases** — via the processor, no file edits:

```python
from aranorm.processors import PhraseStopProcessor

proc = PhraseStopProcessor(extra_phrases=["على العموم", "بصفة عامة"])
# or supply a complete custom registry instead of the bundled one — each
# phrase is a tuple of whitespace-split tokens:
full_custom = PhraseStopProcessor(
    registry=[("في", "الحقيقة"), ("من", "جهة", "أخرى")],
)
```

**Layer domain lists** — `DomainStopProcessor(domains=["legal", "medical"], include_universal=True)` unions the chosen domain files on top of the universal set; unknown domain names raise a warning listing the supported ones. Load *your own* domain file with the same loader the processor uses (`_load_domain` semantics: one word per line, `#` comments ignored) or pass a custom `StopWordsRegistry` via the `registry` parameter.

**Custom dialect rewriting** — `dialect_mappings.json` has no file-override hook; instead, inject a strategy into the router (see [ML Models & Optional Backends](models.md#plugging-models-into-the-pipeline)):

```python
from aranorm.stages.dialect_norm import DialectNormalizer

class MyMappingsStrategy:
    def normalize(self, text: str) -> str:
        ...  # your own table or model

normalizer = DialectNormalizer("msa", msa_strategy=MyMappingsStrategy())
```

---

## Contributing new entries

The lists are deliberately plain text so that contributions are trivial:

1. **One entry per line**, UTF-8, no duplicate keys; keep files alphabetically sorted where they already are.
2. For dialect lists, add only words that are *function words in that dialect but not in MSA* — content words belong in no stop list.
3. For `dialect_mappings.json`, verify the MSA target is a genuine standard equivalent (mappings are applied whole-word, longest-first).
4. Run the test suite (`pytest` — the registry and mapping files are covered by contract tests) and open a PR following [CONTRIBUTING.md](../CONTRIBUTING.md); documentation standards are in the [Style Guide](style-guide.md).

If you publish a larger curated list, consider proposing it as a *new* domain file rather than growing `universal.txt` — domain lists stay opt-in and keep the default scope fast and conservative.

---

## Encoding, format rules, and licensing

- **Encoding:** every data file is UTF-8, and every loader opens with `encoding="utf-8"` — Arabic text, Arabizi, and mixed-script entries all work on any platform without configuration.
- **Text list format:** one entry per line · `#` starts a comment line · blank lines ignored · surrounding whitespace stripped · multi-word phrases allowed (`phrases.txt`, and phrase entries inside dialect lists).
- **JSON format:** plain objects (no trailing commas), loaded with `json.load`; mapping tables must be objects of string→string; category file must be an object of arrays.
- **Licensing:** the data files are distributed as part of the `aranorm` package under the **MIT license** (see the `LICENSE` file) — you may reuse and redistribute the word lists under the same terms. The lists were compiled for Arabic NLP preprocessing; no third-party corpus license is required to use them.

---

## Next steps

- **[Stop Words](stopwords.md)** — modes, scopes, and the registry in depth
- **[Dialects](dialects.md)** — dialect labels and the mapping tables in use
- **[Arabizi](arabizi.md)** — the transliteration engine these tables feed
- **[ML Models & Optional Backends](models.md)** — what the rule-based tables cannot do, and what to install when you need more
- **[Troubleshooting](troubleshooting.md)** — `DataLoadError` and missing-file diagnostics
