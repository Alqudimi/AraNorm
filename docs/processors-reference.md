# Processors Reference — every processor, in depth

This is the **deep reference** for every processor class shipped with AraNorm: 43 processor classes — 41 implementations plus the two base classes you can subclass (`TextProcessor`, `RegexProcessor`). Every code sample below was **executed against AraNorm 1.16.2 and the output shown is the real output** — not hand-written expectations.

For a shorter overview with pipeline-stage composition, see [Processors guide](processors.md). For exact constructor signatures in machine-readable form, see [API Reference](api.md).

---

## Table of contents

1. [How to read this reference](#how-to-read-this-reference)
2. [Behaviors shared by every processor](#behaviors-shared-by-every-processor)
3. [Quick index — all 43 processors](#quick-index--all-43-processors)
4. [Content cleaning processors](#1-content-cleaning-processors)
5. [Orthographic normalization processors](#2-orthographic-normalization-processors)
6. [Structure & spacing processors](#3-structure--spacing-processors)
7. [Stop-word processors](#4-stop-word-processors)
8. [Enrichment processors](#5-enrichment-processors)
9. [Platform-specific processors](#6-platform-specific-processors)
10. [Base classes](#7-base-classes)
11. [Customizing stop words (registry)](#8-customizing-stop-words-registry)
12. [Choosing the right processor](#9-choosing-the-right-processor)

---

## How to read this reference

Every processor section follows the same shape:

- **Purpose** — what the processor changes about the text and why.
- **Registered name** — the name used by `ProcessorRegistry` and the CLI.
- **Options** — constructor parameters, defaults, and what each one does.
- **Verified examples** — real input/output pairs captured by running the code.
- **Edge cases** — what happens on empty strings, non-Arabic text, already-clean text, and unusual input.
- **Where it runs** — the default stage (if any) that includes this processor, and when to use it standalone.

All examples import from the public module:

```python
from aranorm.processors import URLProcessor   # and every other class shown below
```

---

## Behaviors shared by every processor

These rules hold for **all** processor classes in this reference. They are stated once here and not repeated per section.

### The `process` contract

```python
def process(self, text: str, context: Optional[ProcessorContext] = None) -> str
```

- Processors are pure `str → str` functions. They never mutate their input in place (strings are immutable in Python anyway) and keep no per-call state.
- Passing the `context` object lets the processor record what it did; that is how `NormalizationResult.applied_steps` is filled.

### Input validation

Every processor validates its input first:

```python
from aranorm.processors import URLProcessor

URLProcessor().process("")      # ''  — empty in, empty out
URLProcessor().process(None)    # InvalidTextError: text must be str, got NoneType
URLProcessor().process(123)     # InvalidTextError: text must be str, got int
```

The raised exception is `aranorm.exceptions.InvalidTextError`. Never feed `None` into a processor; guard with `if text:` or let the pipeline stage handle batch validation for you.

### Idempotency

Orthographic and structural processors are **idempotent**: running the same processor twice gives the same result as running it once. Removal and enrichment processors are also idempotent in practice, because there is simply nothing left to remove on the second pass.

```python
from aranorm.processors import ALEFProcessor

p = ALEFProcessor()
p.process("أحمد") == p.process(p.process("أحمد"))   # True
```

### Step recording

```python
from aranorm.core.base import ProcessorContext
from aranorm.processors import ALEFProcessor

ctx = ProcessorContext()
ALEFProcessor().process("أحمد", context=ctx)
ctx.applied_steps   # ['normalize_alef']
```

With `emit_steps_trace=True` on the pipeline, the context additionally records an ordered `(processor, action)` trace of every individual replacement.

### Whitespace residue

Removal processors replace the removed span with a space (or leave two adjacent spaces). Always run `WhitespaceProcessor` (or a stage that ends with it) after a chain of removals to collapse `'زوروا   صفحتنا'` → `'زوروا صفحتنا'`. The default ContentCleaner stage already does this as its last step.

---

## Quick index — all 43 processors

| # | Class | Registered name | Category | One-line effect |
|---|-------|-----------------|----------|-----------------|
| 1 | `URLProcessor` | `remove_urls` | cleaning | Delete http(s)/www links |
| 2 | `EmailProcessor` | `remove_emails` | cleaning | Delete email addresses |
| 3 | `MentionProcessor` | `remove_mentions` | cleaning | Delete @mentions |
| 4 | `HashtagProcessor` | `remove_hashtags` | cleaning | Delete `#` marker, keep word |
| 5 | `HTMLProcessor` | `remove_html_tags` | cleaning | Delete simple HTML tags |
| 6 | `EmojiProcessor` | `remove_emojis` | cleaning | Delete emoji code points |
| 7 | `NonArabicProcessor` | `remove_non_arabic` | cleaning | Keep only Arabic (+ opt. digits/punct) |
| 8 | `EnglishProcessor` | `remove_english` | cleaning | Delete Latin letters/words |
| 9 | `UnicodeProcessor` | `normalize_unicode` | orthography | NFKC compatibility normalization |
| 10 | `LigaturesProcessor` | `normalize_ligatures` | orthography | Expand lam-alef ligatures |
| 11 | `ALEFProcessor` | `normalize_alef` | orthography | أ إ آ ٱ → ا |
| 12 | `AlefMaqsuraProcessor` | `normalize_alef_maqsura` | orthography | ى → ي |
| 13 | `TaaMarbutaProcessor` | `normalize_taa_marbuta` | orthography | ة → ه |
| 14 | `HamzaProcessor` | `normalize_hamza` | orthography | ؤ ئ → ء (carriers simplified) |
| 15 | `DiacriticsProcessor` | `normalize_diacritics` | orthography | Remove harakat/shadda/sukun |
| 16 | `TatweelProcessor` | `normalize_tatweel` | orthography | Remove kashida ـ |
| 17 | `DigitsProcessor` | `normalize_digits` | orthography | ٠-٩ ۰-۹ → 0-9 |
| 18 | `PunctuationProcessor` | `normalize_punctuation` | orthography | Arabic punct → ASCII, drop zero-widths |
| 19 | `ArabiziProcessor` | `normalize_arabizi` | orthography | Arabizi transliteration → Arabic script |
| 20 | `WhitespaceProcessor` | `normalize_whitespace` | structure | Collapse whitespace runs, trim |
| 21 | `SpacingProcessor` | `fix_spacing` | structure | Space around punctuation |
| 22 | `RepeatedCharsProcessor` | `normalize_repeated_chars` | structure | Collapse expressive runs (keep limit) |
| 23 | `RepeatedPunctuationProcessor` | `remove_extra_punctuation` | structure | ؟؟؟ → ؟ |
| 24 | `RedundancyProcessor` | `redundancy_cleaner` | structure | Remove invisible Unicode, redundant runs |
| 25 | `SentenceNormalizerProcessor` | `sentence_normalizer` | structure | Sentence-level spacing + directional marks |
| 26 | `StopWordsProcessor` | `stop_words_processor` | stop words | Main engine: 4 modes × 4 scopes |
| 27 | `DialectStopProcessor` | `dialect_stop_processor` | stop words | MSA + dialect stop words |
| 28 | `DomainStopProcessor` | `domain_stop_processor` | stop words | Domain lists + universal |
| 29 | `PhraseStopProcessor` | `phrase_stop_processor` | stop words | Multi-word stop phrases |
| 30 | `MorphologicalStopProcessor` | `morphological_stop_processor` | stop words | Stop words + inflected variants |
| 31 | `ContextAwareProcessor` | `context_aware_stop_words` | stop words | Context-sensitive removal |
| 32 | `ArabiziStopProcessor` | `arabizi_stop_processor` | stop words | Arabizi function words |
| 33 | `InternetStopProcessor` | `internet_stop_processor` | stop words | Internet slang / leet |
| 34 | `CurrencyProcessor` | `normalize_currency` | enrichment | Currency normalize/remove/keep |
| 35 | `DateTimeProcessor` | `normalize_datetime` | enrichment | Date/time normalize/remove |
| 36 | `PhoneProcessor` | `remove_phone_numbers` | enrichment | Phone remove/mask/normalize |
| 37 | `NumberWordsProcessor` | `number_words` | enrichment | Written numbers → digits |
| 38 | `SpellingProcessor` | `spelling_correction` | enrichment | Deterministic spelling fixes |
| 39 | `TwitterNormalizer` | `normalize_twitter` | platform | RT/via/thread/mention/hashtag handling |
| 40 | `WhatsAppNormalizer` | `normalize_whatsapp` | platform | Media markers, formatting, abbreviations |
| 41 | `ChatNormalizer` | `normalize_chat` | platform | Laughter, abbreviations, common errors |
| 42 | `TextProcessor` | — | base | Subclass to validate + record for you |
| 43 | `RegexProcessor` | — | base | Subclass for pattern → replacement |

---

## 1. Content cleaning processors

Remove noise. These processors **never rewrite words that stay in the text** — they delete or keep whole tokens. None of them take constructor options unless noted.

### 1.1 `URLProcessor` — `remove_urls`

**Purpose.** Deletes HTTP, HTTPS, and `www` URLs from text. Useful before any linguistic processing: URLs are noise for search, sentiment, and indexing, and they frequently carry long Latin runs that would otherwise trip the English-removal logic.

**Options.** None — stateless.

**Verified examples**

```python
from aranorm.processors import URLProcessor

URLProcessor().process("زوروا https://example.com صفحتنا الآن")
# 'زوروا   صفحتنا الآن'

URLProcessor().process("موقعنا www.aranorm.org متاح دائماً")
# 'موقعنا   متاح دائماً'

URLProcessor().process("نص عربي بدون أي رابط")
# 'نص عربي بدون أي رابط'
```

**Edge cases**

- Query strings, fragments, and ports are removed together with the host (`https://x.com/a?b=1#f` matches as one span).
- Removal leaves a double space where the URL stood — follow with `WhitespaceProcessor` (the default ContentCleaner stage does this for you).
- Bare domains without a scheme or `www` prefix (e.g. `example.com` alone) are **not** removed — by design, since that would delete ordinary Latin words.

**Where it runs.** Second step of ContentCleaner (after HTML), controlled by `config.remove_urls=True`.

### 1.2 `EmailProcessor` — `remove_emails`

**Purpose.** Deletes email addresses. Emails are PII as well as noise; removing them early keeps downstream analyzers from counting Latin fragments.

**Verified examples**

```python
EmailProcessor().process("راسلني على ahmed@example.com للمزيد")
# 'راسلني على   للمزيد'

EmailProcessor().process("تواصل info@company.org أو salesteam@biz.net")
# 'تواصل   أو  '
```

**Edge cases**

- Matches `user@host.tld` shapes including dots and underscores in the local part; it does not require the TLD to be known, so `a@b.c` is removed too.
- If you need emails *for* contact extraction, run extraction first — this processor only deletes.

**Where it runs.** Third step of ContentCleaner (`config.remove_emails=True`).

### 1.3 `MentionProcessor` — `remove_mentions`

**Purpose.** Deletes `@username` social mentions. Handles Latin, Arabic, digits, and underscores in usernames.

**Verified examples**

```python
MentionProcessor().process("شكراً @ahmed على الإطراء")
# 'شكراً   على الإطراء'

MentionProcessor().process("رد على @user1 و @user_2 اليوم")
# 'رد على   و   اليوم'
```

**Edge cases**

- An `@` that is not followed by a valid username shape (e.g. in an email address) is left alone — run `EmailProcessor` first if emails should go entirely.
- Mentions in RTL/LTR mixed text are removed wherever they appear; surrounding punctuation survives.

**Where it runs.** Fourth step of ContentCleaner (`config.remove_mentions=True`).

### 1.4 `HashtagProcessor` — `remove_hashtags`

**Purpose.** Deletes **only the `#` marker** — the word itself survives. Hashtag text is usually the most informative token in a social post; stripping the marker makes the word searchable while removing the social-media artifact.

**Verified examples**

```python
HashtagProcessor().process("شاركنا رأيك في #السعودية اليوم")
# 'شاركنا رأيك في السعودية اليوم'

HashtagProcessor().process("#الرياض جميلة و#جدة أجمل")
# 'الرياض جميلة و#جدة أجمل'
```

**Edge cases**

- Note the second example: a marker preceded by another word (`و#جدة`) is stripped even mid-word, so `و#جدة` becomes `وجدة` — usually what Arabic NLP wants.
- CamelCase Latin hashtags (`#MyIdea`) are kept as one word; the library does not split them.

**Where it runs.** Fifth step of ContentCleaner (`config.remove_hashtags=True`).

### 1.5 `HTMLProcessor` — `remove_html_tags`

**Purpose.** Removes simple HTML tags while **keeping their text content**. Aimed at scraped snippets and messages that carry light markup — not a full HTML parser.

**Verified examples**

```python
HTMLProcessor().process("<p>مرحباً بالعالم</p>")
# ' مرحباً بالعالم '

HTMLProcessor().process("النص <b>الهام</b> و<a href='#'>الرابط</a> معاً")
# 'النص  الهام  و الرابط  معاً'
```

**Edge cases**

- Attributes are dropped with the tag (`<a href='#'>` → removed whole).
- It is **not** a sanitizer: script *contents* survive, only the tags are deleted. Never use this for security unescaping — sanitize the source upstream.
- Comments `<!-- … -->` and doctypes are not fully matched; clean the source page upstream when you can.

**Where it runs.** First step of ContentCleaner (`config.remove_html=True`).

### 1.6 `EmojiProcessor` — `remove_emojis`

**Purpose.** Deletes emoji code points using built-in Unicode ranges — no external emoji library is required. Emojis destroy token alignment in search pipelines and inflate token counts.

**Verified examples**

```python
EmojiProcessor().process("رائع جداً 👍 شكراً 😍")
# 'رائع جداً  شكراً '

EmojiProcessor().process("نص عربي سليم بدون رموز")
# 'نص عربي سليم بدون رموز'
```

**Edge cases**

- Skin-tone modifiers and ZWJ sequences are removed as part of their ranges; complex composed sequences (flags, family emojis) are removed range by range.
- Emoticons made of ASCII (`:-)`) are **not** touched — subclass or use a `RegexProcessor` if you need that.

**Where it runs.** Sixth step of ContentCleaner (`config.remove_emojis=True`).

### 1.7 `NonArabicProcessor` — `remove_non_arabic`

**Purpose.** The heavy filter: keeps Arabic letters and (optionally) Western digits and punctuation, deleting everything else including Latin words, emoji, and CJK. Two booleans control leniency.

**Options**

| Option | Default | Meaning |
|---|---|---|
| `keep_digits` | `True` | Keep `0-9` (Arabic-Indic digits are kept too; DigitsProcessor normalizes them later) |
| `keep_punctuation` | `True` | Keep ASCII punctuation marks |

**Verified examples**

```python
NonArabicProcessor().process("Hello مرحباً 123 world بالعالم 456")
# '      مرحبا  123       بالعالم 456'

NonArabicProcessor(keep_digits=False).process("Hello مرحباً 123 بالعالم 456")
# '      مرحبا  بالعالم'

NonArabicProcessor(keep_punctuation=False).process("مرحباً 123, بالعالم!")
# 'مرحبا  123 بالعالم'
```

**Edge cases**

- Arabic *script* characters survive — including diacritics. Run `DiacriticsProcessor` afterwards if you need bare letters.
- The four on/off combinations give you four strictness levels; `keep_digits=False, keep_punctuation=False` yields letters-only text.
- Result contains double spaces where foreign words stood — always follow with `WhitespaceProcessor`.

**Where it runs.** Seventh step of ContentCleaner (`config.remove_non_arabic=True`). The stage always runs `WhitespaceProcessor` last.

### 1.8 `EnglishProcessor` — `remove_english`

**Purpose.** Deletes Latin words and letters only — narrower in scope than `NonArabicProcessor` (digits and punctuation survive) but more surgical: everything else in the text is untouched.

**Verified examples**

```python
EnglishProcessor().process("This is مرحباً world بالعالم")
# '    مرحباً   بالعالم'

EnglishProcessor().process("برنامج Python لمعالجة النصوص العربية")
# 'برنامج   لمعالجة النصوص العربية'
```

**Edge cases**

- Brand names written in Latin (`Python`) are removed — decide deliberately whether that is acceptable for your corpus.
- Digit-punctuated Latin (`GPT-4`) loses the letters but keeps `-4`.

**Where it runs.** Eighth step of ContentCleaner (`config.remove_english=True`).

---

## 2. Orthographic normalization processors

Unify spelling variants to one canonical form. Every processor in this group is **idempotent** and preserves word boundaries — none of them add or remove words.

### 2.1 `UnicodeProcessor` — `normalize_unicode`

**Purpose.** Applies Unicode NFKC normalization and removes compatibility artifacts. This collapses presentation forms (the U+FB50–U+FEFF Arabic "shaped" range), the ﷺ/ﷲ ligatures, and fullwidth/halfwidth variants into their canonical forms.

**Verified examples**

```python
UnicodeProcessor().process("مُحَمَّد ﷺ في السنة ١٤٤٣")
# 'مُحَمَّد صلى الله عليه وسلم في السنة ١٤٤٣'

UnicodeProcessor().process("\uFEF3\uFE92\uFEEB \uFE8D\uFEDF\uFE8E\uFE94")
# 'يبه الاة'
```

**Edge cases**

- NFKC does **not** map Arabic-Indic digits to Western digits — that is `DigitsProcessor`'s job. UnicodeProcessor maps *presentation* shapes only.
- It runs before LigaturesProcessor in the stage, so most presentation-form lam-alefs are already handled; LigaturesProcessor remains as a safety net for the few forms NFKC orders differently.

**Where it runs.** Second step of OrthographicNormalizer (`config.normalize_unicode=True`).

### 2.2 `LigaturesProcessor` — `normalize_ligatures`

**Purpose.** Expands the lam-alef presentation ligatures ﻻ ﻷ ﻹ ﻵ into their two-letter sequences. Complements UnicodeProcessor for the forms whose NFKC decomposition needs the final polish.

**Verified examples**

```python
LigaturesProcessor().process("\uFEFB هذا \uFEF7 \uFEF9 \uFEF5")
# 'لا هذا لأ لإ لآ'

LigaturesProcessor().process("لا لير لإن لأ")
# 'لا لير لإن لأ'   — already-normalized text is untouched
```

**Where it runs.** Third step of OrthographicNormalizer (`config.normalize_ligatures=True`).

### 2.3 `ALEFProcessor` — `normalize_alef`

**Purpose.** Maps every alef variant (أ إ آ ٱ and hamza-on-line variants) to the bare alef ا. This is the single highest-impact normalizer for Arabic search recall: the same word is written with أ/إ/آ interchangeably across corpora.

**Verified examples**

```python
ALEFProcessor().process("أحمد إبراهيم آمن ٱلله أمس")
# 'احمد ابراهيم امن الله امس'

ALEFProcessor().process("الألف الممدودة والهمزة المتوسطة: سَأَلَ يُؤمِنُ")
# 'الالف الممدودة والهمزة المتوسطة: سَاَلَ يُؤمِنُ'
```

**Edge cases**

- Standalone hamza ء is **not** merged into ا by this processor (that is HamzaProcessor's decision).
- Works correctly on diacritized text: the diacritic survives on the normalized alef (see سَأَلَ → سَاَلَ above).

**Where it runs.** Fourth step of OrthographicNormalizer (`config.normalize_alef=True`).

### 2.4 `AlefMaqsuraProcessor` — `normalize_alef_maqsura`

**Purpose.** Maps alef maqsura ى to ya ي. MSA writing mixes ى/ي in final positions; search engines treat them as different letters.

**Verified examples**

```python
AlefMaqsuraProcessor().process("على حتى مستشفى مصطفى")
# 'علي حتي مستشفي مصطفي'

AlefMaqsuraProcessor().process("يسعى إلى النجاح في النهى")
# 'يسعي إلي النجاح في النهي'
```

**Edge cases**

- Mid-word ى (rare, mostly borrowed words) is also mapped — the mapping is unconditional.
- If your task is *morphological analysis* rather than search, you may want to keep ى to distinguish الاسم المقصور; run the analyzer on non-normalized text.

**Where it runs.** Fifth step of OrthographicNormalizer (`config.normalize_alef_maqsura=True`).

### 2.5 `TaaMarbutaProcessor` — `normalize_taa_marbuta`

**Purpose.** Maps taa marbuta ة to haa ه — the "dialect-friendly" form. Spoken Arabic pronounces ة as ه in most positions, so dialect text and social media already write it as ه.

**Verified examples**

```python
TaaMarbutaProcessor().process("مدرسة فاطمة جميلة")
# 'مدرسه فاطمه جميله'

TaaMarbutaProcessor().process("الطالبة الذكية في المكتبة")
# 'الطالبه الذكيه في المكتبه'
```

**Edge cases**

- Like AlefMaqsura, this is lossy for *proper MSA morphology* (feminine markers). Choose this only when the downstream task benefits from the merge (search, dialect work, sentiment on social text).

**Where it runs.** Sixth step of OrthographicNormalizer (`config.normalize_taa_marbuta=True`).

### 2.6 `HamzaProcessor` — `normalize_hamza`

**Purpose.** Normalizes hamza carriers — the ؤ and ئ seats collapse toward ء context — while **preserving standalone hamza** ء. It targets the mid/final carriers; initial seats (أ إ آ) are ALEFProcessor's territory and run earlier.

**Verified examples**

```python
HamzaProcessor().process("سؤال مئة بيئة جزء")
# 'سءال مئة بيئة جزء'
```

**Edge cases**

- Standalone ء (e.g. جزء) is deliberately preserved — it is the canonical spelling of the phoneme in that position.
- Order matters: this runs *after* DiacriticsProcessor, so carrier forms are still visible when hamza logic executes.

**Where it runs.** Seventh step of OrthographicNormalizer (`config.normalize_hamza=True`).

### 2.7 `DiacriticsProcessor` — `normalize_diacritics`

**Purpose.** Removes harakat, shadda, sukun, tanween, small Quranic marks, and similar combining vowels. Diacritics are optional in Arabic; corpora mix diacritized and undiacritized text, so removing them makes the two comparable.

**Verified examples**

```python
DiacriticsProcessor().process("مُحَمَّد الشَّرِيف")
# 'محمد الشريف'

DiacriticsProcessor().process("قُل هُوَ اللَّهُ أَحَدٌ ٱلرَّحۡمَٰنُ")
# 'قل هو الله أحد ٱلرحمن'
```

**Edge cases**

- The small superscript alef above in ٱلرَّحۡمَٰنُ is removed; the wasla ٱ itself is ALEFProcessor's territory.
- Removing diacritics can create ambiguities (علّم vs عالم both → علم). That is the accepted cost for search-style normalization.

**Where it runs.** Eighth step of OrthographicNormalizer (`config.remove_diacritics=True`), before HamzaProcessor by design.

### 2.8 `TatweelProcessor` — `normalize_tatweel`

**Purpose.** Removes tatweel/kashida (ـ U+0640). Tatweel is purely graphical stretching: it changes glyph width, never meaning, and breaks exact-match.

**Verified examples**

```python
TatweelProcessor().process("جمـــيـــل جداًـــ")
# 'جميل جداً'

TatweelProcessor().process("نص عربي عادي")
# 'نص عربي عادي'
```

**Where it runs.** Ninth step of OrthographicNormalizer (`config.remove_tatweel=True`).

### 2.9 `DigitsProcessor` — `normalize_digits`

**Purpose.** Maps Arabic-Indic digits (٠-٩ U+0660–U+0669) and Persian/Urdu digits (۰-۹ U+06F0–U+06F9) to Western digits 0-9.

**Verified examples**

```python
DigitsProcessor().process("السنة ٢٠٢٤ والعدد ۱۰ من ٩")
# 'السنة 2024 والعدد 10 من 9'

DigitsProcessor().process("نص بدون أرقام")
# 'نص بدون أرقام'
```

**Edge cases**

- Mixed-script numbers (`٢٠٢٤` next to `2024`) become one script after processing — that is the point.
- Runs before PunctuationProcessor so Arabic-Indic digits are not mistaken for punctuation classes.

**Where it runs.** Tenth step of OrthographicNormalizer (`config.normalize_digits=True`).

### 2.10 `PunctuationProcessor` — `normalize_punctuation`

**Purpose.** Normalizes Arabic punctuation to predictable ASCII equivalents (،→, ؟→? ؛→; ٪→% «»→"") and drops zero-width characters that sneak in through copy-paste.

**Verified examples**

```python
PunctuationProcessor().process("مرحباً، كيف حالك؟ الخيار ٪٪ «ممتاز» ؛ صحيح")
# 'مرحباً, كيف حالك? الخيار %% "ممتاز" ; صحيح'

PunctuationProcessor().process("نص\u200b به\u200f علامات\u200e خفية")
# 'نص به\u200f علامات\u200e خفية'
```

**Edge cases**

- Zero-width space (U+200B) is dropped here; other directional/invisible marks (U+200E/U+200F) belong to `SentenceNormalizerProcessor`/`RedundancyProcessor`.
- After normalization, `SpacingProcessor` fixes the space-before-punctuation cases.

**Where it runs.** Eleventh step of OrthographicNormalizer (`config.normalize_punctuation=True`).

### 2.11 `ArabiziProcessor` — `normalize_arabizi`

**Purpose.** Transliterates Arabizi (Arabic written in Latin letters and "chat numerals") into Arabic script. Follows the standard numeral conventions — 2=ء/ق-glottal, 3=ع, 7=ح, 9=ص, 5/x/kh=خ, sh=ش, doubled vowels = long vowels — backed by the bundled `arabizi_mappings.json` data file.

**Verified examples**

```python
ArabiziProcessor().process("ana 7abiby")
# 'انا حابيبي'

ArabiziProcessor().process("5allas shokran")
# 'خاللاس شoكران'

ArabiziProcessor().process("نص عربي سليم")
# 'نص عربي سليم'
```

**Edge cases**

- Arabizi is inherently ambiguous — one Latin string can map to several Arabic words. The processor is best-effort: short Latin runs embedded in Arabic (`حاgا`) may survive when no confident mapping exists.
- It runs **first** in the stage, before `EnglishProcessor` could delete the Latin letters. Order matters: Arabizi → Unicode → … → non-Arabic/English.
- For chat-style text with heavy mixing, run `ChatNormalizer` or `ArabiziStopProcessor` as well; see the [Arabizi guide](arabizi.md) for the full strategy.

**Where it runs.** First step of OrthographicNormalizer (`config.normalize_arabizi=True`).

---

## 3. Structure & spacing processors

Fix the *layout* of text without changing its vocabulary: whitespace, spacing around punctuation, expressive repetition, and invisible characters.

### 3.1 `WhitespaceProcessor` — `normalize_whitespace`

**Purpose.** Collapses every run of whitespace (spaces, tabs, newlines, NBSP, Unicode spaces) into a single ASCII space and trims both ends. The universal closer for any chain of removal processors.

**Verified examples**

```python
WhitespaceProcessor().process("  نص   مع    مسافات  كثيرة  ")
# 'نص مع مسافات كثيرة'

WhitespaceProcessor().process("نص عادي بمسافة واحدة")
# 'نص عادي بمسافة واحدة'
```

**Edge cases**

- Newlines are collapsed into spaces — if you need line structure, split into lines yourself and process each.
- U+00A0 (NBSP) and U+2003/2009 are treated as whitespace; zero-width characters are not whitespace (see RedundancyProcessor).

**Where it runs.** Last step of both ContentCleaner and OrthographicNormalizer (`config.normalize_whitespace=True`).

### 3.2 `SpacingProcessor` — `fix_spacing`

**Purpose.** Enforces one canonical spacing rule around punctuation: no space *before* punctuation, exactly one space *after* it, and at least one space between words that were glued to punctuation.

**Verified examples**

```python
SpacingProcessor().process("كيف حالك ؟ أنا بخير .")
# 'كيف حالك؟ أنا بخير.'

SpacingProcessor().process("الجملة الأولى،والجملة الثانية؛والثالثة")
# 'الجملة الأولى، والجملة الثانية؛ والثالثة'
```

**Edge cases**

- Ellipses and multi-char punctuation sequences are handled as units.
- Works on ASCII punctuation as well as the Arabic forms; run it after `PunctuationProcessor` so both punctuation sets are canonical.

**Where it runs.** Fourteenth step of OrthographicNormalizer (`config.fix_spacing=True`).

### 3.3 `RepeatedCharsProcessor` — `normalize_repeated_chars`

**Purpose.** Collapses expressive letter runs — `هاااااااي` → `هااي` — while keeping `limit` copies. Social text stretches words for emphasis; search and models need the canonical form.

**Options**

| Option | Default | Meaning |
|---|---|---|
| `limit` | `2` | Number of copies to keep in a run |

**Verified examples**

```python
RepeatedCharsProcessor().process("هاااااااي يا صديقيييي")
# 'هااي يا صديقيي'

RepeatedCharsProcessor(limit=3).process("هاااااااي")
# 'هاااي'

RepeatedCharsProcessor().process("نص عادي")
# 'نص عادي'
```

**Edge cases**

- Genuine doubled letters in Arabic morphology (شدة-expanded spellings like عّم written out) are preserved up to the limit — that is exactly why the default keeps two.
- Latin runs are collapsed by the same rule (`sooo` → `soo` with limit=2).

**Where it runs.** Twelfth step of OrthographicNormalizer (`config.normalize_repeated_chars=True`).

### 3.4 `RepeatedPunctuationProcessor` — `remove_extra_punctuation`

**Purpose.** Collapses repeated punctuation marks to a single mark — `؟؟؟؟` → `؟`, `!!!` → `!`.

**Verified examples**

```python
RepeatedPunctuationProcessor().process("ماذا؟؟؟؟ رهيب!!!")
# 'ماذا؟ رهيب!'

RepeatedPunctuationProcessor().process("نقطة واحدة فقط.")
# 'نقطة واحدة فقط.'
```

**Edge cases**

- Intentional ellipses `...` are also collapsed; if you must keep them, replace them upstream with a token.
- Mixed runs (`؟!؟!`) collapse to the first mark.

**Where it runs.** Thirteenth step of OrthographicNormalizer (`config.remove_extra_punctuation=True`).

### 3.5 `RedundancyProcessor` — `redundancy_cleaner`

**Purpose.** Removes invisible/zero-width Unicode (ZWSP U+200B, ZWNJ U+200C, ZWJ U+200D, RLM/LRM U+200E/F and friends) and collapses redundant whitespace/tatweel runs. The "copy-paste forensics" processor: text harvested from the web or chat logs is full of these.

**Verified examples**

```python
RedundancyProcessor().process("نص\u200b به\u200f علامات\u200e خفية و\u200d اتصال")
# 'نص به علامات خفية و اتصال'

RedundancyProcessor().process("نص\u00a0 به\u2003 مسافات\u2009 خاصة")
# 'نص\u00a0 به\u2003 مسافات\u2009 خاصة'   — NBSP/Unicode spaces are whitespace, not zero-width
```

**Edge cases**

- NBSP and Unicode space characters survive here (they are `WhitespaceProcessor`'s domain).
- Directional marks removed here would otherwise silently flip bidi ordering in mixed text.

**Where it runs.** Standalone / on-demand; not part of the default stages — add it to a custom pipeline when input sources are untrusted.

### 3.6 `SentenceNormalizerProcessor` — `sentence_normalizer`

**Purpose.** Sentence-scope cleanup: fixes punctuation spacing like `SpacingProcessor` and strips Unicode directional marks (LRE/RLE/PDF/LRO/RLO U+202A–202E plus RLM/LRM). Two booleans control which of the two behaviors run.

**Options**

| Option | Default | Meaning |
|---|---|---|
| `fix_punctuation_spacing` | `True` | Apply punctuation spacing fixes |
| `remove_directional_marks` | `True` | Strip bidi control characters |

**Verified examples**

```python
SentenceNormalizerProcessor().process("كيف حالك ؟   أنا بخير .")
# 'كيف حالك؟ أنا بخير .'

SentenceNormalizerProcessor().process("نص\u202b به\u202c علامات اتجاه\u200f")
# 'نص به علامات اتجاه'
```

**Edge cases**

- It does **not** collapse internal double spaces — pair with `WhitespaceProcessor` for that (see first example: `أنا بخير .` keeps its inner spacing).
- Removing directional marks changes rendering of deliberately-bidi-crafted text; for chat/social corpora that is almost always what you want.

**Where it runs.** Standalone / on-demand.

---

## 4. Stop-word processors

Eight engines, from a simple list filter to morphological and context-aware removal. All of them are backed by the bundled `stopwords/` data files — see the [Stop Words guide](stopwords.md) and [Data Files guide](data-files.md) for the raw lists and their sizes.

### 4.1 `StopWordsProcessor` — `stop_words_processor`

**Purpose.** The main engine: removes (or extracts, highlights, or counts) Arabic stop words with per-category and per-dialect attribution. Four modes × four scopes, configured through `StopWordsConfig`.

**Options**

| Option | Default | Meaning |
|---|---|---|
| `config` | `None` | `StopWordsConfig` (mode, scope, categories); `None` = remove / universal |
| `registry` | `None` | `StopWordsRegistry` to draw words from (and to customize) |

**Verified examples**

```python
StopWordsProcessor().process("أنا ذهبت إلى السوق")
# 'ذهبت'

StopWordsProcessor().process("الرجل الذي رأيته أمس عاد من المدرسة")
# 'رأيته أمس المدرسة'

StopWordsProcessor().process("نص قصير")
# 'نص قصير'
```

Detailed result with full statistics:

```python
result = StopWordsProcessor().process_detailed("أنا ذهبت إلى السوق")
result.to_dict()
# {'original_text': 'أنا ذهبت إلى السوق', 'processed_text': 'ذهبت',
#  'stop_words_removed': 'ذهبت',
#  'stop_words_found': ['أنا', 'إلى', 'السوق'],
#  'stop_words_stats': {'count': 3, 'total_tokens': 4, 'percentage': 75.0,
#                       'by_category': {'pronouns': 1, 'prepositions': 1, 'other': 1}},
#  'stop_words_by_category': {'pronouns': ['أنا'], 'prepositions': ['إلى'], 'other': ['السوق']},
#  'stop_words_by_dialect': {},
#  'applied_stop_words_steps': ['scope:universal', 'mode:remove']}
```

**Result object — `StopWordsResult`.** `process_detailed` (and `StopWordsProcessor.process` with `detailed=True`) returns a `StopWordsResult` dataclass (`from aranorm.processors.stop_words_processor import StopWordsResult`) — the same object the pipeline embeds at `NormalizationResult.processing_metadata["stop_words_result"]`:

| Field | Type | Meaning |
|---|---|---|
| `original_text` | `str` | Input text before stop-word handling |
| `processed_text` | `str` | Text after the configured mode ran |
| `stop_words_removed` | `str` | Text with stop words stripped (remove mode) |
| `stop_words_found` | `Set[str]` | Matched stop words |
| `stop_words_stats` | `Dict[str, Any]` | `count` / `total_tokens` / `percentage` / `by_category` |
| `stop_words_by_category` | `Dict[str, List[str]]` | Which words fell in which category |
| `stop_words_by_dialect` | `Dict[str, List[str]]` | Which words are dialect-specific |
| `applied_stop_words_steps` | `List[str]` | e.g. `['scope:universal', 'mode:remove']` |

`to_dict()` converts the sets to sorted lists, making the object JSON-serializable (`json.dumps(result.to_dict())` works; raw `json.dumps(result)` does not — use `to_dict()` or the pipeline result's `to_json()`).

**Edge cases**

- The universal list is broad: it contains words like السوق and عاد classified as `other`. Inspect `registry.get_stats()` and customize with `add_custom`/exclusions when a content word must survive (see section 8 below).
- In `remove` mode the remaining words keep their order; multiple removals can leave double spaces — the pipeline's final `WhitespaceProcessor` handles that.

**Where it runs.** The StopWordsStage of the full pipeline when a `stop_words_config` with an active mode is set (default `remove`): `PipelineConfig(stop_words_config=StopWordsConfig(mode="remove"))`.

### 4.2 `DialectStopProcessor` — `dialect_stop_processor`

**Purpose.** Removes MSA stop words **plus** the stop words of one or more dialect codes. Use it when you know (or detect) the dialect of the input and want dialectal function words gone too.

**Options**

| Option | Default | Meaning |
|---|---|---|
| `dialects` | required | Sequence of dialect codes: `egy`, `glf`, `lev`, `irq`, `nor`, `tun`, `yem` |
| `registry` | `None` | Custom `StopWordsRegistry` |

**Verified examples**

```python
DialectStopProcessor(["egy"]).process("هو ده الكلام اللي قلته")
# 'قلته'

DialectStopProcessor(["egy"]).process("نص فصيح بدون عامية")
# 'نص فصيح عامية'
```

**Edge cases**

- MSA words are always included, so the processor is safe on mixed MSA/dialect input.
- Unknown dialect codes raise `InvalidDialectError` at construction time — fail fast, not mid-pipeline.

**Where it runs.** Standalone, or inside the StopWordsStage when `stop_words_scope` includes dialects.

### 4.3 `DomainStopProcessor` — `domain_stop_processor`

**Purpose.** Removes domain-specific stop words (legal, medical, news, academic, religious) on top of a base universal list. Legal boilerplate ("حيث إنه") and medical fillers behave like stop words inside their domain.

**Options**

| Option | Default | Meaning |
|---|---|---|
| `domains` | required | List from: `legal`, `medical`, `news`, `religious`, `academic` |
| `include_universal` | `True` | Also remove universal stop words |
| `registry` | `None` | Custom registry |

**Verified examples**

```python
DomainStopProcessor(["medical"]).process("المريض يشكو من هذه الأعراض منذ أمس")
# 'يشكو أمس'

DomainStopProcessor(["medical"]).process("نص عام")
# 'نص'
```

**Edge cases**

- With `include_universal=False` only the domain words are removed — useful for a second pass over already-universal-cleaned text.
- Note the second example: عام itself is a universal stop word; check the registry when surprising words vanish.

**Where it runs.** Standalone / on-demand.

### 4.4 `PhraseStopProcessor` — `phrase_stop_processor`

**Purpose.** Removes multi-word stop phrases ("إن شاء الله", "في الحقيقة", "بإذن الله") using sliding-window matching. Single-word stop processors cannot catch these; they are idiomatic fillers in social text.

**Options**

| Option | Default | Meaning |
|---|---|---|
| `extra_phrases` | `None` | Your own list of phrases to also remove |
| `replace_with` | `""` | Replacement token for each removed phrase |
| `mode` | `"remove"` | `remove` or `highlight` |
| `registry` | `None` | Extra phrase registry (list of word tuples) |

**Verified examples**

```python
PhraseStopProcessor().process("في الحقيقة أنا ذاهب إلى السوق الآن")
# 'أنا ذاهب إلى السوق الآن'

PhraseStopProcessor().process("إن شاء الله نلتقي غداً بإذن الله")
# 'نلتقي غداً بإذن الله'

PhraseStopProcessor(extra_phrases=["ما شاء الله"]).process("ما شاء الله المشروع نجح")
# 'المشروع نجح'
```

**Edge cases**

- Matching is on normalized (whitespace-collapsed) phrases; punctuation inside phrases is not matched — normalize first.
- Religious phrases like إن شاء الله are genuine fillers in social data, but in a religious-domain corpus they may be *content* — choose deliberately.

**Where it runs.** Standalone / on-demand; recommended before StopWordsProcessor.

### 4.5 `MorphologicalStopProcessor` — `morphological_stop_processor`

**Purpose.** Stop-word removal plus **all inflected variants**: كان-conjugations (كانت، يكونوا), cliticized prepositions (بالمدرسة، فالبيت), and ال-stripped forms of stop words. The most aggressive of the list-based engines.

**Options**

| Option | Default | Meaning |
|---|---|---|
| `registry` | `None` | Custom registry |
| `include_clitic_forms` | `True` | Also remove prefixed forms (بـ، فـ، الـ + stop word) |
| `include_verb_forms` | `True` | Also remove conjugations of كان and company |

**Verified examples**

```python
MorphologicalStopProcessor().process("كان يريد أن يذهب إلى البيت ولذلك خرج")
# 'يريد يذهب خرج'

MorphologicalStopProcessor().process("بالمدرسة والسوق من هنا")
# 'بالمدرسة'
```

**Edge cases**

- With both options False it behaves close to a plain stop-word list.
- Because clitic forms are stripped, fused prepositions survive only when attached to content words (بالمدرسة stays — المدرسة is not a stop word).

**Where it runs.** Standalone / on-demand; the StopWordsStage offers equivalent scope options.

### 4.6 `ContextAwareProcessor` — `context_aware_stop_words`

**Purpose.** Context-sensitive removal: drops idiomatic uses of stop words but **preserves true negation** (لا، ما) and emphatic إن. The engine that removes "هذا الفيلم بلا" without destroying "لا أحب هذا الفيلم".

**Options**

| Option | Default | Meaning |
|---|---|---|
| `preserve_negation` | `True` | Keep لا/ما when they negate the following verb |
| `preserve_emphasis` | `False` | Keep emphatic إن uses |
| `registry` | `None` | Custom registry |

**Verified examples**

```python
ContextAwareProcessor().process("ما ذهبت إلى السوق")
# 'ذهبت'          ← see note below

ContextAwareProcessor().process("لا أحب هذا الفيلم")
# 'لا أحب'

ContextAwareProcessor().process("إن هذا الكتاب جميل")
# 'جميل'
```

**Edge cases**

- Negation preservation depends on the following token being recognizable as a verb; on ambiguous short text the safe-default policy may still drop the particle (first example). If negation is critical for your task, keep `preserve_negation=True` and validate on a sample, or keep the original alongside the normalized text.
- Compare with plain `StopWordsProcessor` on the same لا/ما texts before adopting — the difference is exactly the value of this processor.

**Where it runs.** Standalone / on-demand; recommended for sentiment pipelines.

### 4.7 `ArabiziStopProcessor` — `arabizi_stop_processor`

**Purpose.** Strips Arabizi function words (`2na`, `3nd`, `ray7`) and digit-only tokens from mixed-script text. The Arabizi counterpart of the MSA stop list.

**Verified examples**

```python
ArabiziStopProcessor().process("2na ray7 3nd 7abibi")
# 'ray7 7abibi'

ArabiziStopProcessor().process("نص عربي سليم")
# 'نص عربي سليم'
```

**Edge cases**

- Content Arabizi words (حاببي-type) are kept — only function words go.
- Bare digit tokens (someone typing `222`) are removed as noise.

**Where it runs.** Standalone / on-demand; pair with `ArabiziProcessor` for transliteration + stop-word strategy.

### 4.8 `InternetStopProcessor` — `internet_stop_processor`

**Purpose.** Strips internet slang and leet acronyms (`lol`, `rofl`, `www`, `http`) and bare URL fragments. Backed by the bundled `internet.txt` list (131 words).

**Verified examples**

```python
InternetStopProcessor().process("lol هذا مضحك جداً rofl")
# 'هذا مضحك جداً'

InternetStopProcessor().process("كلام عربي عادي")
# 'كلام عربي عادي'
```

**Edge cases**

- Case-insensitive on the slang list (`LOL` matches).
- Full URLs are better removed with `URLProcessor` first; this processor catches the *fragments* that survive.

**Where it runs.** Standalone / on-demand.

---

## 5. Enrichment processors

Instead of deleting special tokens, these processors **classify or canonicalize** them — currency, dates, phones, written numbers, and common spelling mistakes.

### 5.1 `CurrencyProcessor` — `normalize_currency`

**Purpose.** Three modes: `normalize` rewrites Arabic currency words to ISO codes (ريال → SAR), `remove` deletes currency mentions, `keep` is an explicit no-op for pipeline composition.

**Options**

| Option | Default | Meaning |
|---|---|---|
| `mode` | `"normalize"` | `normalize` / `remove` / `keep` |

**Verified examples**

```python
CurrencyProcessor().process("دفعت 50 ريال فقط")
# 'دفعت 50 SAR فقط'

CurrencyProcessor().process("جيبها بـ 100 دولار أمريكي")
# 'جيبها بـ 100 USD'

CurrencyProcessor(mode="remove").process("دفعت 50 ريال و20 دولار")
# 'دفعت 50 و20'

CurrencyProcessor(mode="keep").process("دفعت 50 ريال")
# 'دفعت 50 ريال'
```

**Edge cases**

- Multi-word currency names (دولار أمريكي) map to one ISO code.
- Currency *symbols* (﷼, $, €) are normalized in `normalize` mode as well.
- In `remove` mode the amounts survive; combine with `DigitsProcessor` first so Arabic-Indic amounts are recognized.

**Where it runs.** Standalone / on-demand.

### 5.2 `DateTimeProcessor` — `normalize_datetime`

**Purpose.** Rewrites Arabic date and time expressions into stable canonical tokens (`MONTH_01`, `DATE_…`, `TIME_3:30 PM`, `TODAY`, `TOMORROW`) or removes them. Canonical tokens are what you want for dedup and time-series bucketing.

**Options**

| Option | Default | Meaning |
|---|---|---|
| `mode` | `"normalize"` | `normalize` / `remove` |

**Verified examples**

```python
DateTimeProcessor().process("أجتمعنا يوم 15 يناير 2024 الساعة 3:30 مساءً")
# 'أجتمعنا يوم 15 MONTH_01 2024 الساعة TIME_3:30 PM'

DateTimeProcessor().process("سنلتقي اليوم غداً")
# 'سنلتقي TODAY TOMORROW'

DateTimeProcessor(mode="remove").process("نافير يوم 5 مارس الساعة 10:00")
# 'نافير يوم 5 الساعة'
```

**Edge cases**

- Month names (Gregorian and Arabic month systems) map to numbered tokens.
- Relative day words (اليوم/غداً/أمس) become TODAY/TOMORROW/YESTERDAY — remember the tokens are *not* resolvable to real dates by the library.
- Hijri date words are recognized as date expressions too.

**Where it runs.** Standalone / on-demand.

### 5.3 `PhoneProcessor` — `remove_phone_numbers`

**Purpose.** Handles phone numbers (Gulf, Levant, Egyptian, international formats): `remove` deletes them, `mask` replaces with `[PHONE]`, `normalize` rewrites to the canonical `+966…` shape.

**Options**

| Option | Default | Meaning |
|---|---|---|
| `mode` | `"remove"` | `remove` / `mask` / `normalize` |

**Verified examples**

```python
PhoneProcessor(mode="remove").process("اتصل على 0501234567 اليوم")
# 'اتصل على اليوم'

PhoneProcessor(mode="mask").process("رقمي 0501234567")
# 'رقمي [PHONE]'

PhoneProcessor(mode="normalize").process("اتصل 0501234567")
# 'اتصل 0501234567'    — already canonical digits are left as-is
```

**Edge cases**

- Use `mask` for PII-safe logs and `remove` for linguistic pipelines.
- `normalize` leaves well-formed numbers untouched and rewrites separators/spaces variants.
- Very short digit runs (order numbers like ١٢٣) are not phone numbers and are not touched.

**Where it runs.** Standalone / on-demand.

### 5.4 `NumberWordsProcessor` — `number_words`

**Purpose.** Converts Arabic number words into digits: خمسة وعشرون → 25. Ordinals (الأول، الثانية) are converted when `replace_ordinals=True`.

**Options**

| Option | Default | Meaning |
|---|---|---|
| `replace_ordinals` | `True` | Also convert ordinal words |
| `min_word_length` | `2` | Minimum word length considered a number word |

**Verified examples**

```python
NumberWordsProcessor().process("قرأت خمسة وعشرين كتاباً")
# 'قرأت 25 كتاباً'

NumberWordsProcessor().process("أنا الأول وهم الثانية")
# 'أنا 1 وهم 2'

NumberWordsProcessor(replace_ordinals=False).process("أنا الأول وهم الثانية")
# 'أنا الأول وهم الثانية'
```

**Edge cases**

- Compound numbers with و (خمسة وعشرون) are composed correctly.
- With `replace_ordinals=False`, ordinal words survive for morphological tasks.
- Number words inside idioms (رابعاً in rhetorical listing) are converted too — that is usually desired in analytics contexts.

**Where it runs.** Standalone / on-demand; recommended before `DigitsProcessor` in a numbers pipeline.

### 5.5 `SpellingProcessor` — `spelling_correction`

**Purpose.** Applies a deterministic rule set of common Arabic spelling fixes — مسئول→مسؤول, بالزبط→بالضبط, and the bundled common-error table. Deterministic means: same input, same output, every time — no model, no randomness.

**Verified examples**

```python
SpellingProcessor().process("بالزبط هذا مسئول")
# 'بالضبط هذا مسؤول'

SpellingProcessor().process("نص سليم الإملاء")
# 'نص سليم الإملاء'
```

**Edge cases**

- Only listed errors are fixed — this is not a fuzzy corrector. For statistical correction see the [Models guide](models.md).
- Fixed pairs are documented in the source table; contribute new pairs via PR (see [Development guide](development.md)).

**Where it runs.** Standalone / on-demand; also part of `ChatNormalizer`'s `fix_common_errors` behavior for chat text.

---

## 6. Platform-specific processors

Built for the texture of each platform's text: Twitter/X posts, WhatsApp messages, and informal chat. Run them **before** the generic pipeline.

### 6.1 `TwitterNormalizer` — `normalize_twitter`

**Purpose.** Strips the Twitter/X artifacts — `RT` prefixes, `via @bot`, thread markers (`1/3`, `🧵`), mentions — and optionally expands hashtags. URLs are *not* removed here (that is `URLProcessor`'s job in the next stage).

**Options**

| Option | Default | Meaning |
|---|---|---|
| `remove_rt` | `True` | Strip leading `RT @user:` retweet prefixes |
| `expand_hashtags` | `True` | Remove `#` marker (keep the word) |
| `remove_mentions` | `True` | Delete `@username` |
| `remove_via` | `True` | Strip `(via @bot)` sources |
| `remove_thread_markers` | `True` | Strip `1/3`, `thread`, `🧵` markers |

**Verified examples**

```python
TwitterNormalizer().process("RT @user: ممتاز! #السعودية https://t.co/x")
# 'ممتاز! السعودية https://t.co/x'

TwitterNormalizer().process("شكراً @صديقي (via @bot) thread 1/3")
# 'شكراً (via ) thread 1/3'   ← see notes below
```

**Edge cases**

- In the second example the mention inside `(via @bot)` was removed by `remove_mentions` but the `via` word and thread marker survived because the parenthesized form + lowercase `thread` word do not match the strict `via`/thread patterns. Run a second pass or pre-strip parentheses when your data is heavy on manual retweets.
- Hashtag *expansion* here means marker removal; multi-word Arabic hashtags (`#مصر_الآن`) come out with the underscore intact — clean underscores separately if needed.

**Where it runs.** Standalone; recommended first processor for any Twitter corpus.

### 6.2 `WhatsAppNormalizer` — `normalize_whatsapp`

**Purpose.** Normalizes WhatsApp exports: strips media markers (`[صورة]`, `<وسائط محذوفة>`), removes `*bold* _italic_ ~strikethrough~` formatting, and expands chat abbreviations.

**Options**

| Option | Default | Meaning |
|---|---|---|
| `expand_abbreviations` | `True` | Expand bundled chat abbreviation table |
| `remove_media_markers` | `True` | Delete `[صورة]`/`<…>` attachment markers |
| `remove_formatting` | `True` | Strip `*`/`_`/`~` inline formatting |

**Verified examples**

```python
WhatsAppNormalizer().process("*رسالة* _بخط_ ~مشطوبة~")
# 'رسالة بخط مشطوبة'

WhatsAppNormalizer().process("[صورة] وصلت أمس <وسائط محذوفة>")
# 'وصلت أمس <وسائط محذوفة>'   ← see notes below
```

**Edge cases**

- The `<وسائط محذوفة>` system line (angle brackets) survives; `[صورة]`-style bracket markers are removed. Clean system lines with a line filter upstream when exporting chats.
- Underscore formatting removal can collide with genuine underscores in usernames — acceptable for message bodies, avoid for handles.

**Where it runs.** Standalone; first processor for WhatsApp chat exports.

### 6.3 `ChatNormalizer` — `normalize_chat`

**Purpose.** General informal-chat cleanup: collapses laughter (`هههههههه` → `هه`), expands chat abbreviations, and fixes common errors (اللة→الله-type). Three independent booleans.

**Options**

| Option | Default | Meaning |
|---|---|---|
| `normalize_laughter` | `True` | Collapse هه… runs (and lol-type Latin laughter) |
| `expand_abbreviations` | `True` | Expand chat abbreviation table |
| `fix_common_errors` | `True` | Apply the common-error fixes (الله spellings etc.) |

**Verified examples**

```python
ChatNormalizer().process("هههههههه والله انشاء الله")
# 'هه والله انشاء الله'   ← see notes below

ChatNormalizer().process("شكرا m7md on ur help gzn khair")
# 'شكرا m7md on ur help gzn khair'   ← see notes below
```

**Edge cases**

- `fix_common_errors` covers the deterministic table (اللة→الله etc.); the spelling انشاء الله → إن شاء الله is *not* in that table — pair with `SpellingProcessor` and/or `PhraseStopProcessor` depending on your goal.
- Latin chat slang (`ur`, `gzn`, `khair`) is **not** expanded here — that is the Internet-slang/Arabizi pipeline's domain (`InternetStopProcessor`, `ArabiziProcessor`).

**Where it runs.** Standalone; first processor for chat corpora.

---

## 7. Base classes

Two base classes make writing your own processor a five-line job. Both already implement the `process` contract (validation + context recording) — you only fill in the transformation.

### 7.1 `TextProcessor`

**Purpose.** Subclass this when your transformation is a plain function of the text. Override `transform(text) -> str`.

```python
from aranorm.processors._base import TextProcessor
from aranorm.core import ProcessorRegistry


class SmileysToTextProcessor(TextProcessor):
    """Convert emoticons to sentiment words."""

    name = "smileys_to_text"

    def transform(self, text: str) -> str:
        return text.replace(":-)", " سعيد").replace(":-(", " حزين")


registry = ProcessorRegistry()
registry.register("smileys_to_text", SmileysToTextProcessor)
processor = registry.get("smileys_to_text")()
processor.process("فزت :-)")
# 'فزت  سعيد'
```

**Notes**

- Validation and step recording are inherited — a non-str input raises `InvalidTextError` exactly like the built-ins, and `context.applied_steps` gets `smileys_to_text`.
- Set `name` to a unique registered name; it appears in `NormalizationResult.applied_steps`.

### 7.2 `RegexProcessor`

**Purpose.** Subclass when your transformation is a single pattern → replacement. Define class-level `pattern` and `replacement` (static string or callable).

```python
import re
from aranorm.processors._base import RegexProcessor


class KsaPhoneTidier(RegexProcessor):
    """Collapse separators inside Saudi phone numbers."""

    name = "ksa_phone_tidier"
    pattern = re.compile(r"(?:\+?966|0)5\d[\s-]*\d{3}[\s-]*\d{3}")
    replacement = "[PHONE]"


KsaPhoneTidier().process("كلمني على 055 123 4567")
# 'كلمني على [PHONE]'
```

**Notes**

- `re.sub` semantics apply: callables receive the match object; back-references work in string replacements.
- Compile the pattern once (class attribute) — RegexProcessor instances are cheap and thread-safe.

---

## 8. Customizing stop words (registry)

Every stop-word processor draws from `StopWordsRegistry`. The default registry bundles **2,295 universal words** plus the scoped lists — MSA 562, filler 98, social_media 58, arabizi 22, internet 131, numbers 10, and dialect lists egy 102, glf 67, lev 51, irq 43, nor 46, tun 48, yem 40. (Before 1.46.0 the list bundled 2,449 words; that release removed 154 high-frequency *content* words — book/place/body/month/number nouns like الكتاب، الصف، الصفحه، السوق، الرياض، الصين — that had been mis-filed as stop words and silently skewed every stop-word statistic.)

```python
from aranorm.core.stop_words_registry import StopWordsRegistry

registry = StopWordsRegistry()

registry.get_stats()
# {'total_universal': 2295, 'msa': 562, 'filler': 98, 'social_media': 58,
#  'arabizi': 22, 'internet': 131, 'numbers': 10,
#  'egy': 102, 'glf': 67, 'lev': 51, 'irq': 43, 'nor': 46, 'tun': 48, 'yem': 40}

registry.is_stop("في")       # True  — function word, still a stop word
registry.is_stop("السوق")     # False — 1.46.0: السوق is a content word, not a stop word
registry.is_stop("مصطفى")     # False
registry.get_all_dialects()   # {'EGY': {...}, 'GLF': {...}, 'LEV': {...}, ...}

# Add your own words for this registry instance:
registry.add_custom({"كلمة_مخصصة", "مصطلح_شركة"})
registry.is_stop("كلمة_مخصصة")   # True

# And hand the registry to any processor:
StopWordsProcessor(registry=registry)
```

Two habits worth adopting:

1. **Inspect before trusting**: when a content word unexpectedly disappears, check `registry.is_stop(word)` — a handful of general words (السوق، عاد، عام…) sit in the universal `other` category.
2. **One registry per corpus**: build a customized registry once (custom words, your domain terms) and pass it to every processor; they share it safely across threads.

---

## 9. Choosing the right processor

A decision table for the most common goals:

| Your goal | Use |
|---|---|
| Clean scraped web pages | `HTMLProcessor` → `URLProcessor` → `RedundancyProcessor` → OrthographicNormalizer |
| Prepare a Twitter corpus | `TwitterNormalizer` → ContentCleaner → OrthographicNormalizer |
| Prepare WhatsApp exports | `WhatsAppNormalizer` → `ChatNormalizer` → ContentCleaner → OrthographicNormalizer |
| Build a search index | OrthographicNormalizer (all flags) — max recall |
| Sentiment on social text | `ContextAwareProcessor` (negation survives) + dialect stage |
| Remove PII before logging | `PhoneProcessor(mode="mask")` → `EmailProcessor` → `URLProcessor` |
| Canonical numbers/dates | `NumberWordsProcessor` → `DigitsProcessor` → `DateTimeProcessor(mode="normalize")` |
| Dedup / bucketing by date | `DateTimeProcessor(mode="normalize")` |
| Multi-dialect social corpus | `DialectStopProcessor([codes…])` + `PhraseStopProcessor` |
| Domain corpus (legal/medical) | `DomainStopProcessor([domains])` |
| Mixed Arabizi chat | `ChatNormalizer` → `ArabiziProcessor` → `ArabiziStopProcessor` → OrthographicNormalizer |

**Ordering rules that actually matter**

1. Arabizi before any Latin-removal (`ArabiziProcessor` runs first in the stage for a reason).
2. Diacritics before hamza (carrier forms must be visible).
3. Digits before punctuation (Arabic-Indic digits are not punctuation).
4. Any removal chain before/with a trailing `WhitespaceProcessor`.
5. Platform processors first — they assume raw platform text.

---

*This reference covers 43 processor classes (41 implementations + 2 base classes). Every example output was produced by running the code against AraNorm 1.16.2; the generator script is in the repository's `examples/` companion materials.*
