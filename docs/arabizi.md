# Arabizi (Latin-Script Arabic) Guide — العربيزي

**Arabizi** is Arabic written with Latin letters and digits: `2na 3ndi 7aga` for أنا عندي حاجة, `7abibi` for حبيبي. Born in the 1990s SMS/IRC era among Arabic speakers stuck with English keyboards or phones that couldn't render Arabic script, it is still everywhere — WhatsApp, X/Twitter, Instagram comments, gaming chats. AraNorm detects it, scores it, transliterates it to Arabic script, expands its chat abbreviations, and treats its function words as stop words — all with zero dependencies.

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
from aranorm.utils.language_detector import LanguageDetector

# Detect: is this Arabizi at all?
detector = LanguageDetector()
detector.detect_detailed("2na 3ndi 7aga").label  # "arabizi"

# Convert: turn Latin-script Arabic into Arabic script
pipeline = ArabicNormalizationPipeline(PipelineConfig(handle_arabizi=True))
result = pipeline.process("صباح الخير 7abibi kifak")
result.normalized_text  # صباح الخير حابيبي كيفاك
```

---

## What is Arabizi?

Arabizi (also called *Arabish*, *Arabizi/Franco-Arabic*, or *Arabic chat alphabet*) emerged when Arabic speakers needed to type Arabic on hardware and software that only supported the Latin alphabet. Since Latin has fewer letters than Arabic's 28 consonants, writers borrowed **digits** to stand for Arabic sounds that have no Latin equivalent — chosen because the digit's *shape* resembles the Arabic letter.

| Digit | Arabic letter | Sound | Why |
|:-----:|:-------------:|:------:|-----|
| `2` | ء | ʾ (hamza) | Shape resembles hamza-on-alef أ |
| `3` | ع | ʿ (ʿayn) | Mirrored shape of ع |
| `4` | ش | sh | Levantine usage (shape of ش with dots) |
| `5` | خ | kh | Shape resembles خ |
| `6` | ط | ṭ | Shape resembles ط |
| `7` | ح | ḥ | Shape resembles ح |
| `8` | ق | q | Shape of ق in some fonts |
| `9` | ص | ṣ | Shape resembles ص |

The remaining Latin letters map one-to-one (`b` → ب, `t` → ت, ...) and digraphs cover sounds a single letter can't (`sh` → ش, `kh` → خ, `gh` → غ).

### Why it matters for NLP

- **Volume**: enormous amounts of dialectal Arabic on social media are written in Latin script — corpora that only handle Arabic script silently lose them.
- **Divergence**: Arabizi spelling is unstandardized (`7aga` / `7agah` / `haga` / `حاجة` may all appear in one thread), which breaks vocabulary matching, stop-word lists, and search.
- **Mixed script**: real posts freely mix `شلونك 7abibi kifak` — pipelines must handle both scripts in one token stream.

## Arabizi support in AraNorm at a glance

| Component | Module | What it does |
|---|---|---|
| `ArabiziProcessor` | `aranorm.processors.arabizi_processor` | Rule-based transliteration Arabizi → Arabic script |
| `LanguageDetector` | `aranorm.utils.language_detector` | Labels text `arabic` / `arabizi` / `latin` / `mixed` with an `arabizi_score` |
| `ArabiziStopProcessor` | `aranorm.processors.arabizi_stop_processor` | Removes Arabizi stop-word tokens from raw Latin text |
| `StopWordsConfig(remove_arabizi=True)` | `aranorm.core.stop_words_config` | Merges the Arabizi stop-word list into stop-word removal |
| `ChatNormalizer` / `WhatsAppNormalizer` / `TwitterNormalizer` | `aranorm.processors.platform_processors` | Expand chat abbreviations (`plz` → من فضلك) from `chat_abbreviations.json`; strip RT/mentions/formatting |
| `data/stopwords/arabizi.txt` | data file | 22 Arabizi stop-word tokens |
| `data/chat_abbreviations.json` | data file | 38 chat abbreviation pairs |
| `data/arabizi_mappings.json` | data file | **Dead data** — not loaded by any code (see below) |

> **Tip:** everything in this guide is verified against AraNorm v1.16.2. The mapping tables below are copied from the *inline tables in the source code*, which are the ones actually applied at runtime.

## The active mapping tables

`ArabiziProcessor` does **not** read `data/arabizi_mappings.json`. Its mappings are two inline dictionaries defined directly in `src/aranorm/processors/arabizi_processor.py` — those are the tables below, and they are the only ones applied.

### Digits and symbols (`_mapping`)

| Input | Output | | Input | Output |
|:-----:|:------:|---|:-----:|:------:|
| `2` | ء | | `7` | ح |
| `3` | ع | | `8` | ق |
| `4` | ش | | `9` | ص |
| `5` | خ | | `@` | ع |
| `6` | ط | | `$` | ش |

### Digraphs — applied before single letters

Inside each token, the processor first replaces (in this exact order) `sh` → ش, `kh` → خ, `gh` → غ, then maps remaining characters one by one. There is one special-cased token: the whole token `eh` maps to ه (Egyptian "what").

| Digraph | Output | | Digraph | Output |
|:-------:|:------:|---|:-------:|:------:|
| `sh` | ش | | `gh` | غ |
| `kh` | خ | | `eh` (whole token) | ه |

### Latin letters (`_letter_mapping`)

| Letter | Output | | Letter | Output | | Letter | Output |
|:------:|:------:|---|:------:|:------:|---|:------:|:------:|
| `a` | ا | | `k` | ك | | `w` | و |
| `b` | ب | | `l` | ل | | `y` | ي |
| `t` | ت | | `m` | م | | `i` | ي |
| `j` | ج | | `n` | ن | | `e` | ي |
| `d` | د | | `h` | ه | | | |
| `r` | ر | | `f` | ف | | | |
| `s` | س | | | | | | |

### Latin letters that pass through untranslated

The inline letter table covers 17 of the 26 Latin letters. These **pass through unchanged**: `c`, `g`, `o`, `p`, `q`, `u`, `v`, `x`, `z`, plus the digits `0` and `1` (no mapping exists for them).

```python
from aranorm.processors import ArabiziProcessor

proc = ArabiziProcessor()
proc.transform("7aga")     # 'حاgا'   — g survives
proc.transform("shukran")  # 'شuكران' — sh resolved, u survives
proc.transform("9adiq")    # 'صاديq'  — q survives
proc.transform("omg")      # 'oمg'    — o and g survive
```

> **Why:** `data/arabizi_mappings.json` *does* contain fuller tables — letters `g` → ج, `o` → و, `u` → و, `c` → ك, `p` → ب, `q` → ق, `v` → ف, `x` → كس, `z` → ز, extra digraphs (`dh`, `th`, `zh`, `3'`, `7'`, `2'`, `ch`, `2a`, `2e`), and a `common_words` dictionary (`7abibi` → حبيبي, `ana` → أنا, `shukran` → شكراً, ...). **No module in the library loads that file**, so none of it is applied. This is a known limitation — see [Data files](data-files.md) for details. Consequences: `7aga` → `حاgا` (not حاجة), `7abibi` → `حابيبي` (not حبيبي), and English words mixed into the text keep their untranslated letters.

Two more behaviors worth knowing: tokens are **lowercased before mapping** (`MARHABA` → مارهابا), and conversion only fires on tokens matching `ARABIZI_WORD_PATTERN` (`[A-Za-z0-9@3'7'8'9$]+` from `aranorm.utils.patterns`) — everything else is left alone.

## Enabling Arabizi conversion

Arabizi handling is **off by default**. The relevant flags:

| Flag | Lives on | Default | Effect |
|---|---|:---:|---|
| `handle_arabizi` | `PipelineConfig` | `False` | Adds `ArabiziProcessor` as the **first** orthographic processor |
| `remove_arabizi` | `StopWordsConfig` | `False` | Merges `stopwords/arabizi.txt` (22 tokens) into the stop-word set |
| `preset="social_media"` | `PipelineConfig` | — | Enables URL/email/mention/emoji cleaning, repeated-char normalization, and a stop-word config with `remove_filler=True`, `remove_internet=True`, `remove_arabizi=True` — but **not** `handle_arabizi` |

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
from aranorm.core.stop_words_config import StopWordsConfig

# Transliteration only
pipe = ArabicNormalizationPipeline(PipelineConfig(handle_arabizi=True))

# Transliteration + stop-word removal that also knows Arabizi tokens
sw = StopWordsConfig(mode="remove", scope="universal", remove_arabizi=True)
pipe = ArabicNormalizationPipeline(PipelineConfig(handle_arabizi=True, stop_words_config=sw))
```

> **Warning:** `PipelineConfig.validate()` (called by the pipeline constructor) emits a `UserWarning` if you set both `remove_non_arabic=True` and `handle_arabizi=True` — the cleaner would strip Latin-script Arabizi *before* the converter can see it. Set `remove_non_arabic=False` when transliterating.

Configs round-trip through JSON (`PipelineConfig.from_json(cfg.to_json())` restores `handle_arabizi=True`), which is handy for sharing a setup — see [Configuration](configuration.md).

### Where Arabizi sits in the pipeline

```
ContentCleaner                     → OrthographicNormalizer → DialectID → DialectNorm → StopWordsStage
(html, urls, emails, mentions,       1. normalize_arabizi ←    (label)     (optional)     LAST
 hashtags, emojis, non-Arabic,       2. normalize_unicode ...
 english, whitespace)                (15 orthographic steps)
```

Because `ArabiziProcessor` runs first among the orthographic steps, its output is then polished by Unicode, ligature, alef, hamza, diacritics, digits, punctuation, spacing, and whitespace processors. The **stop-words stage runs last** — which leads to the ordering caveat below.

## ArabiziProcessor API

| Member | Kind | Description |
|---|---|---|
| `name` | class attribute | `"normalize_arabizi"` (recorded in `applied_steps`) |
| `_mapping` | class attribute | Digit/symbol table (shown above) |
| `_letter_mapping` | class attribute | Letter table (shown above) |
| `transform(text)` | method | Transliterate every Arabizi token; returns the full string |
| `process(text, context=None)` | inherited | `TextProcessor.process` — validates input, transforms, records the step |

```python
from aranorm.processors import ArabiziProcessor

proc = ArabiziProcessor()
proc.transform("7abibi kifak")          # 'حابيبي كيفاك'
proc.transform("2na mabsot 3ndi 7aga")  # 'ءنا مابسوت عندي حاgا'
proc.transform("eh")                    # 'ه'  (special-cased token)
proc.transform("MARHABA")               # 'مارهابا' (lowercased first)
```

The class is a plain `TextProcessor` subclass (`aranorm.processors._base`), so you can drop it into any custom processor chain — see [Processors](processors.md).

## Detecting Arabizi text

`LanguageDetector` (in `aranorm.utils.language_detector`) classifies a string and returns a `DetectionResult` with `label`, `arabic_ratio`, `latin_ratio`, `arabizi_score`, `confidence`, and `char_count`. Labels are `arabic`, `arabizi`, `latin`, `mixed`, `numeric`, or `unknown`.

The Arabizi score requires at least 30% Latin characters **and** tokens containing characteristic digits (`2`–`8`):

```
arabizi_score = 0.6 × latin_ratio + 0.4 × min(digit_token_ratio, 1.0)
```

```python
from aranorm.utils.language_detector import LanguageDetector

detector = LanguageDetector()
r = detector.detect_detailed("2na 3ndi 7aga")
r.label          # 'arabizi'
r.arabizi_score  # 0.8364

detector.detect_detailed("شلونك حبيبي 7abibi").label   # 'arabizi' (mixed scripts)
detector.detect_detailed("مرحبا بالعالم").label          # 'arabic'  (score 0.0)
```

Use `detector.is_arabic(text)` for a quick boolean — note it checks Arabic *script*, so pure Arabizi returns `False` (check `label == "arabizi"` or the score instead); `detector.filter_arabic(list_of_texts)` keeps only predominantly Arabic-script items, dropping pure-Arabizi strings.

## Chat abbreviations

`data/chat_abbreviations.json` holds **38 abbreviation → expansion pairs** (Arabic religious formulas, politeness formulas, and English internet slang). They are expanded by `WhatsAppNormalizer` and `ChatNormalizer` — **not** by `ArabiziProcessor` and **not** by the standard pipeline. Replacement is whole-word only (word-boundary regex), and pairs are applied longest-first so `tmrw` is not clobbered by `tmr`.

The real entries:

| Abbreviation | Expansion | | Abbreviation | Expansion | | Abbreviation | Expansion |
|---|---|---|---|---|---|---|---|
| `انشاءالله` | إن شاء الله | | `ok` | حسناً | | `nvm` | لا بأس |
| `انشالله` | إن شاء الله | | `okay` | حسناً | | `idk` | لا أعرف |
| `إنشالله` | إن شاء الله | | `lol` | هه | | `tbh` | بصراحة |
| `ان شاء الله` | إن شاء الله | | `haha` | هه | | `rn` | الآن |
| `ماشاءالله` | ما شاء الله | | `hahaha` | هه | | `tmr` | غداً |
| `ماشاء الله` | ما شاء الله | | `omg` | واو | | `tmrw` | غداً |
| `جزاك الله خير` | جزاك الله خيراً | | `btw` | بالمناسبة | | `gm` | صباح الخير |
| `جزاك الله خيرا` | جزاك الله خيراً | | `asap` | في أقرب وقت | | `gn` | مساء الخير |
| `جزاكم الله خيرا` | جزاكم الله خيراً | | `fyi` | للعلم | | `smh` | أهز رأسي |
| `اللة` | الله | | `plz` | من فضلك | | `dm` | رسالة خاصة |
| `يسلموا` | شكراً | | `pls` | من فضلك | | `pm` | رسالة خاصة |
| `تسلمو` | شكراً | | `thx` | شكراً | | | |
| `تسلمي` | شكراً لك | | `ty` | شكراً | | | |
| `يعطيك العافية` | بارك الله فيك | | | | | | |

Beyond abbreviations, `ChatNormalizer` collapses Arabic laughter `هههه…` to `هه`, removes English laughter (`hahaha`, `lol`, `lool`), fixes `اللة` → `الله`, and collapses `....` to `...`; `WhatsAppNormalizer` removes media markers (`[صوت]`, `[صورة]`, `[فيديو]`, `[ملصق]` plus English equivalents) and strips `*bold*`, `_italic_`, `~strikethrough~` formatting. Both accept constructor flags (`expand_abbreviations`, `normalize_laughter`, `fix_common_errors`, `remove_media_markers`, `remove_formatting`) to switch each behavior off. `TwitterNormalizer` does **not** expand abbreviations — it handles RT prefixes, `via @user`, thread markers, hashtag expansion, and mention removal.

## Arabizi stop words

`data/stopwords/arabizi.txt` contains **22 tokens** — the bare digits `2 3 5 6 7 8 9` plus function words written in Arabizi: `2na 2ny 3la 3nd 3ndy 9a7 fkr kda kida l7n m3 m3ak t3ala wla zay`.

Two ways to consume them:

**1. `ArabiziStopProcessor` — standalone, works on raw Latin text.** Splits on whitespace, strips surrounding punctuation (`.,،؟!؛:`), lowercases, and drops any token that is in the stop set **or consists only of digits** (`^\d+$` — so `100` is dropped as a stand-alone numeric token):

```python
from aranorm.processors import ArabiziStopProcessor

proc = ArabiziStopProcessor()          # name = "arabizi_stop_processor"
proc.process("2na 3ndy 7aga")          # '7aga'
proc.process("2na 3ndy 7aga kida t3ala wla 9a7")  # '7aga'
proc.process("2na ra7 3nd 8albi 100")  # 'ra7 8albi' — 100 is digit-only
```

The constructor accepts an optional shared `StopWordsRegistry`; by default it creates its own and loads the `arabizi` scope via `registry.get_words("arabizi")`.

**2. `StopWordsConfig(remove_arabizi=True)` — the pipeline path.** `StopWordsProcessor` merges the Arabizi list into its active set:

```python
from aranorm.core.stop_words_config import StopWordsConfig
from aranorm.processors import StopWordsProcessor

sw = StopWordsProcessor(StopWordsConfig(mode="remove", scope="universal", remove_arabizi=True))
sw.process("2na 3ndy 7aga kida t3ala")  # '7aga'
```

The registry also exposes `is_stop(word, is_arabizi=True)` and `get_words("arabizi")` for direct queries — see [Stop words](stopwords.md).

## The ordering caveat: stop-words run *after* conversion

In the pipeline, `handle_arabizi` converts tokens **before** the stop-words stage runs. So `2na` reaches the stop-word stage already transliterated as `ءنا` — a token that is not in the Arabizi list (and not in the universal list either, which stores أنا). `remove_arabizi=True` therefore **never catches `2na`-style tokens when `handle_arabizi=True`**:

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
from aranorm.core.stop_words_config import StopWordsConfig

sw = StopWordsConfig(mode="remove", scope="universal", remove_arabizi=True)

# Conversion happens first: 2na → ءنا, which is NOT a known stop word
pipe = ArabicNormalizationPipeline(PipelineConfig(handle_arabizi=True, stop_words_config=sw))
r = pipe.process("2na 3ndy 7aga")
r.normalized_text     # 'ءنا عندي حاgا'   (stop-words stage runs on this)
r.stop_words_removed  # 'ءنا حاgا'        (عندي was removed — it is in the universal list)
r.stop_words_found    # {'عندي'}          (ءنا survived!)

# Without conversion, the Arabizi stop list catches the raw tokens
pipe = ArabicNormalizationPipeline(PipelineConfig(stop_words_config=sw))
r = pipe.process("2na 3ndy 7aga")
r.stop_words_removed  # '7aga'  — 2na and 3ndy were removed
```

**Recommendations:**

- If your goal is *cleaner Arabic output*: keep `handle_arabizi=True` and accept that transliterated pronouns remain (or add them to `custom_stop_words` / universal list — they are now Arabic-script tokens).
- If your goal is *filtering noise from raw Latin text*: use `remove_arabizi=True` **without** `handle_arabizi`, or run `ArabiziStopProcessor` standalone.
- To do both in a sensible order, run two passes: stop-word removal first (raw Latin), then conversion — see the [Cookbook](cookbook.md) for a two-pass recipe.

## Scenario walkthroughs

### 1. Pure Arabizi

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig

pipe = ArabicNormalizationPipeline(PipelineConfig(handle_arabizi=True))
r = pipe.process("7abibi kifak 2na mabsot 3ndi 7aga")
r.normalized_text  # 'حابيبي كيفاك ءنا مابسوت عندي حاgا'
r.applied_steps    # ['remove_html_tags', 'remove_urls', ..., 'normalize_arabizi', 'normalize_unicode', ...]
```

Note `normalize_arabizi` appears right after the cleaning steps — it is the first orthographic processor, so every later step (alef, hamza, digits, spacing, ...) polishes its output.

### 2. Mixed Arabizi + Arabic script

```python
r = ArabicNormalizationPipeline(PipelineConfig(handle_arabizi=True)).process("صباح الخير 7abibi kifak")
r.normalized_text  # 'صباح الخير حابيبي كيفاك'
```

Arabic-script tokens are untouched by the Arabizi step (the token pattern only matches Latin/digit tokens); only the Latin run `7abibi kifak` is converted.

### 3. Social media text with mentions, hashtags, and URLs

`TwitterNormalizer` strips RT prefixes, mentions, and thread markers, and expands `#hashtags` to bare words (URLs are left to the pipeline's cleaner, where `clean_urls=True` by default removes them):

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
from aranorm.processors import TwitterNormalizer

tweet = "RT @user: 3ndi 7aga jdeeda #maghribi https://t.co/xyz (1/2)"
clean = TwitterNormalizer().transform(tweet)
# '3ndi 7aga jdeeda maghribi https://t.co/xyz'

pipe = ArabicNormalizationPipeline(PipelineConfig(handle_arabizi=True))
pipe.process(clean).normalized_text  # 'عندي حاgا جدييدا ماغريبي'  (URL removed by cleaner)
```

### 4. Unknown tokens pass through

Anything the tables cannot resolve is left as-is rather than guessed — safer than producing wrong Arabic:

```python
from aranorm.processors import ArabiziProcessor

proc = ArabiziProcessor()
proc.transform("shukran ghali")   # 'شuكران غالي'  — sh/gh digraphs resolved, u survives
proc.transform("omg 8albi")       # 'oمg قالبي'    — 8 → ق, o/g survive
proc.transform("2023")            # 'ء0ءع'         — 2→ء, 3→ع; 0 and 1 have no mapping
```

> **Tip:** if your corpus is full of pure numbers (prices, years), keep `handle_arabizi` off and rely on `StopWordsConfig(remove_numbers=True)` or run `ArabiziStopProcessor`, whose digit-only rule drops stand-alone numbers cleanly.

### 5. Chat abbreviation expansion as a pre-pass

Platform normalizers are standalone processors — they are not wired into the pipeline automatically. Chain them manually:

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
from aranorm.processors import ChatNormalizer

pre = ChatNormalizer().transform("plz 3ndi 7aga tmrw")
# 'من فضلك 3ndi 7aga غداً'   — plz and tmrw expanded, Arabizi left alone

pipe = ArabicNormalizationPipeline(PipelineConfig(handle_arabizi=True))
pipe.process(pre).normalized_text  # 'من فضلك عندي حاgا غدا'
```

### 6. Extending the mapping tables (subclass)

The tables are plain class attributes, so the supported way to add missing letters is a subclass — the inherited `transform` keeps digraph and `eh` handling:

```python
from aranorm.processors import ArabiziProcessor

class ExtendedArabiziProcessor(ArabiziProcessor):
    _mapping = {**ArabiziProcessor._mapping}
    _letter_mapping = {
        **ArabiziProcessor._letter_mapping,
        "g": "ج", "o": "و", "u": "و", "z": "ز",
        "c": "ك", "p": "ب", "q": "ق", "v": "ف",
    }

proc = ExtendedArabiziProcessor()
proc.transform("7aga shukran ghali")   # 'حاجا شوكران غالي'
proc.transform("7abibi gamed")         # 'حابيبي جاميد'
```

See [Extending & overriding](#extending--overriding) below for the registry pattern, and [Processors](processors.md) for the processor contract.

## CLI usage

The `detect` sub-command reports the Arabizi score (the `arabizi_score` heuristic from `LanguageDetector`):

```console
$ aranorm detect "2na 3ndi 7aga"
Label     : arabizi
Arabic    : 0%
Latin     : 73%
Arabizi   : 0.84
```

`normalize --preset social_media` cleans platform noise and removes Arabizi/internet/filler stop words (but does not transliterate — there is no `--handle-arabizi` flag; enable conversion via the Python API or a config file with `PipelineConfig.from_file`):

```console
$ aranorm normalize --preset social_media "@user 3ndi 7aga jdeeda #maghribi https://t.co/xyz lol"
3ndi 7aga jdeeda #maghribi lol
```

Other useful commands:

```console
$ aranorm stopwords "2na 3ndy 7aga" --mode remove   # universal scope: 0/3 found (see caveat above)
$ aranorm info                                      # registry stats, includes:  arabizi : 22
```

> **Tip:** use `python -m aranorm.cli` if the `aranorm` console script is not on your `PATH`. The full command surface is documented in [CLI](cli.md).

## Extending & overriding

There is no plugin hook that swaps the Arabizi tables globally; today you extend by subclassing and (optionally) registering:

```python
from aranorm.core.registry import ProcessorRegistry
from aranorm.processors import ArabiziProcessor

class GulfArabiziProcessor(ArabiziProcessor):
    _mapping = {**ArabiziProcessor._mapping, "9": "ث"}          # override a digit
    _letter_mapping = {**ArabiziProcessor._letter_mapping, "g": "ج", "o": "و", "u": "و"}

registry = ProcessorRegistry()
registry.register("gulf_arabizi", GulfArabiziProcessor)
registry.contains("gulf_arabizi")  # True
registry.get("gulf_arabizi")       # <class 'GulfArabiziProcessor'>
```

`ProcessorRegistry` also supports `unregister(name)`, `names()`, `snapshot()`, and `discover()` for entry-point plugins under the `aranorm.processors` group (installable packages exposing `Processor` subclasses). To use a custom processor inside the standard pipeline, compose stages yourself — see the custom-pipeline recipes in [Processors](processors.md) and [Cookbook](cookbook.md).

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `7aga` comes out as `حاgا` | `g` has no mapping in the inline letter table; the fuller tables in `arabizi_mappings.json` are dead data | Subclass `ArabiziProcessor` and extend `_letter_mapping` (recipe above) |
| `shukran` → `شuكران` | `u` (like `c`, `o`, `p`, `q`, `v`, `x`, `z`) is not in the inline letter table | Same subclass pattern |
| `2na` survives stop-word removal despite `remove_arabizi=True` | Ordering: `handle_arabizi` converts `2na` → `ءنا` before the stop-words stage; `ءنا` is not in any list | Run stop-word removal first (or standalone `ArabiziStopProcessor`), then convert; or add `ءنا` to `custom_stop_words` |
| Capital letters appear in output | Tokens are lowercased *before* mapping, so capitals convert fine — but unmapped capitals (`O`, `G`) pass through visibly | Same subclass pattern; or lowercase upstream |
| A number like `2023` becomes `ء0ءع` | `2` and `3` are Arabizi letters; `0`/`1` have no mapping | Disable `handle_arabizi` for numeric corpora, or drop digit-only tokens with `ArabiziStopProcessor` / `remove_numbers=True` |
| `remove_non_arabic` ate my Arabizi | Cleaner strips Latin script before conversion (a `UserWarning` fires at pipeline construction) | Set `remove_non_arabic=False` when `handle_arabizi=True` |
| `plz`/`tmrw` are not expanded in the pipeline | Chat abbreviation expansion lives in `ChatNormalizer`/`WhatsAppNormalizer`, which are standalone | Run one of them as a pre-pass before the pipeline |
| `aranorm stopwords` finds 0 Arabizi tokens | The CLI's scopes are `universal`/`msa_only`/`dialect_aware`/`custom`; the Arabizi list is merged only via `remove_arabizi=True` in Python | Use the Python API with `StopWordsConfig(remove_arabizi=True)` |
| Arabic laughter `هههه` stays long | Not Arabizi — that is `ChatNormalizer`'s `normalize_laughter` job | Pre-pass with `ChatNormalizer()` |

## See also

- [Getting started](getting-started.md) — first pipeline, core concepts
- [Configuration](configuration.md) — every `PipelineConfig` field
- [Processors](processors.md) — all 41 processors and the `TextProcessor` contract
- [Stop words](stopwords.md) — modes, scopes, dialect lists, the registry
- [Dialects](dialects.md) — Arabizi is mostly dialectal; how dialect data interacts
- [Data files](data-files.md) — what each shipped data file contains (and which are dead)
- [CLI](cli.md) — the full command reference
- [Cookbook](cookbook.md) — two-pass and custom-pipeline recipes
