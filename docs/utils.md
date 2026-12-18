# The Utilities Toolbox (`aranorm.utils`)

Every scenario-oriented utility ships in `aranorm.utils`: tokenization,
stemming and root extraction, language detection, quick normalization
helpers, text statistics, LLM-ready chunking, n-grams, fuzzy matching,
keyboard-layout repair, caching, exporting, progress callbacks, input
validation, dialect-depth analysis, plus shared regex patterns and
constants. This guide teaches when and how to use each one, with outputs
that were executed against the release.

All imports below are real. Top-level imports come straight from
`from aranorm.utils import ...`; the few symbols that live only inside a
submodule are called out explicitly.

```python
from aranorm.utils import word_tokenize, compute_stats, chunk_text
# Submodule-only symbols use their full path:
from aranorm.utils.keyboard_fixer import ArabicKeyboardFixer
from aranorm.utils.validators import validate_text, InvalidTextError
from aranorm.utils.exporters import export_jsonl
from aranorm.utils.progress import ProgressCallback
from aranorm.utils.dialect_depth import analyze_dialect
from aranorm.utils.fuzzy_matcher import FuzzyArabicMatcher, fuzzy_search
```

---

## 1. Import map — what lives where

**Re-exported at the top level** (`from aranorm.utils import X`) — 60 names:

- Tokenizers: `word_tokenize`, `sent_tokenize`, `ArabicTokenizer`, `Token`, `Sentence`
- Stemming & roots: `stem`, `stem_sentence`, `ArabicStemmer`, `extract_root`, `RootExtractor`
- Detection: `detect_language`, `LanguageDetector`, `DetectionResult`, `is_arabic`, `is_arabic_char`, `is_arabic_text`, `contains_arabic`, `count_arabic_words`, `extract_arabic_words`
- Quick helpers: `normalize_alef`, `remove_diacritics`, `normalize_unicode`, `collapse_whitespace`, `strip_punctuation`, `truncate_repeated_chars`, `join_nonempty`
- Statistics: `compute_stats`, `TextStats`, `compare_stats`
- Chunking: `chunk_text`, `TextChunker`, `TextChunk`
- N-grams: `word_ngrams`, `char_ngrams`
- Fuzzy: `levenshtein`, `fuzzy_match`
- Caching: `NormalizationCache`
- Exporting: `BatchExporter`, `StreamingBatchExporter`
- Progress: `ProgressCallback`, `ConsoleProgressCallback`, `NoOpProgressCallback`, `TqdmProgressCallback`
- Submodule handles: `patterns`, `constants`, `cache`, `tokenizer`, `stemmer`, `root_extractor`, `chunker`, `text_stats`, `language_detector`, `helpers`, `normalizer_utils`, `validators`, `exporters`, `progress`, `fuzzy_matcher`, `keyboard_fixer`, `dialect_depth`

**Submodule-only** — import from the full path:

| Symbol | Import |
|---|---|
| `validate_text`, `InvalidTextError` | `from aranorm.utils.validators import ...` |
| `export_jsonl`, `CsvQuoting` | `from aranorm.utils.exporters import ...` |
| `ArabicKeyboardFixer`, `fix_keyboard_text`, `fix_arabic_layout_to_english`, `fix_keyboard_file`, `LayoutFixReport`, `WordFix` | `from aranorm.utils.keyboard_fixer import ...` |
| `analyze_dialect`, `DialectResult` | `from aranorm.utils.dialect_depth import ...` |
| `FuzzyArabicMatcher`, `FuzzyMatchResult`, `fuzzy_search`, `blended_similarity`, `canonical_form`, `jaccard_ngrams` | `from aranorm.utils.fuzzy_matcher import ...` |

Both forms work; the top-level form is preferred when available.

---

## 2. Tokenization

### 2.1 `word_tokenize` / `sent_tokenize`

```python
from aranorm.utils import word_tokenize, sent_tokenize

word_tokenize("السلام عليكم ورحمة الله وبركاته")
# ['السلام', 'عليكم', 'ورحمة', 'الله', 'وبركاته']

# Clitic splitting: prefixes/suffixes glued to the word (بـ، فـ، كـ، هـ ...)
word_tokenize("بالكتاب", split_clitics=False)
# ['بالكتاب']
word_tokenize("بالكتاب", split_clitics=True)
# ['ب', 'الكتاب']
word_tokenize("بيته", split_clitics=True)
# ['ب', 'يته']

sent_tokenize("مرحباً بالعالم. كيف حالك اليوم؟ هذا اختبار.")
# ['مرحباً بالعالم.', 'كيف حالك اليوم؟', 'هذا اختبار.']
```

Use `split_clitics=True` for morphological work (search, IR, stemming
pipelines); keep the default for counting or display.

### 2.2 `ArabicTokenizer` — the full tokenizer

```python
from aranorm.utils import ArabicTokenizer

tok = ArabicTokenizer()
tok.tokenize("ذهب الطالب إلى المدرسة.")
# ['ذهب', 'الطالب', 'إلى', 'المدرسة.']

tok.split_sentences("جاء الولد. ثم ذهب. هل قرأت؟")
# [Sentence(text='جاء الولد.', tokens=[], index=0),
#  Sentence(text='ثم ذهب.', tokens=[], index=1),
#  Sentence(text='هل قرأت؟', tokens=[], index=2)]

tok.split_into_chunks("أحب القراءة كثيرا. أقرأ كل يوم كتابا جديدا.", max_tokens=4)
# ['أحب القراءة كثيرا.', 'أقرأ كل يوم كتابا', 'جديدا.']
```

### 2.3 `tokenize_detailed` and the `Token` dataclass

`Token` fields: `text`, `start`, `end` (character offsets), `is_arabic`,
`is_punctuation`, `normalized` (a light per-token normalization; Latin is
lowercased).

```python
for t in ArabicTokenizer().tokenize_detailed("مرحباً Hello!"):
    print(repr(t.text), t.start, t.end, t.is_arabic, t.is_punctuation, t.normalized)
# 'مرحباً' 0 6 True False مرحباً
# 'Hello!' 7 13 False False hello!
```

The offsets let you highlight spans in UIs or feed rule-based analyzers
that need character positions.

---

## 3. Stemming and root extraction

### 3.1 Light stemming

```python
from aranorm.utils import stem, stem_sentence, ArabicStemmer

stem("والطالبات")
# 'طالب'

stem_sentence("الطالبات يدرسن في المدارس")
# 'طالب يدرسن في مدارس'

# Options:
ArabicStemmer().stem("بالمكتبات")
# 'مكتب'
ArabicStemmer(strip_definite_article=True).stem("الكتاب")
# 'كتاب'
ArabicStemmer(strip_prefixes=False).stem("بالمكتبات")
# 'بالمكتب'
```

`ArabicStemmer(strip_prefixes=True, strip_suffixes=True,
strip_definite_article=True, normalize_fn=None)` — the light stemmer is a
deterministic affix stripper, not a morphological analyzer: it never needs
external data and is fast enough to run over millions of tokens.

### 3.2 Roots

```python
from aranorm.utils import extract_root, RootExtractor

extract_root("يكتبون")
# 'كتب'
extract_root("المكتبة")
# None          ← conservative: returns None when the pattern is not certain
RootExtractor().extract("المعلمون")
# None
extract_root("كمبيوتر")
# None          ← borrowed words have no Arabic root
```

`extract_root` / `RootExtractor.extract` return `Optional[str]`: a root
string when confident, `None` otherwise. Use it as a *signal* (grouping,
deduplication, fuzzy matching) rather than as ground truth.

---

## 4. Language and script detection

### 4.1 `detect_language` — one-line labels

```python
from aranorm.utils import detect_language

detect_language("مرحباً بالعالم")   # 'arabic'
detect_language("Hello world")      # 'latin'
detect_language("mar7aba")          # 'arabizi'
detect_language("مرحبا hello")      # 'mixed'
```

Four labels only: `arabic`, `latin`, `arabizi`, `mixed`.

### 4.2 `LanguageDetector` — ratios and details

```python
from aranorm.utils import LanguageDetector

det = LanguageDetector()

d = det.detect_detailed("مرحباً بالعالم الجميل")
d.label, d.arabic_ratio, d.latin_ratio, d.arabizi_score, d.confidence, d.char_count
# ('arabic', 1.0, 0.0, 0.0, 1.0, 19)

d2 = det.detect_detailed("nice cv ha2oli")
d2.label, d2.arabizi_score, d2.confidence
# ('arabizi', 0.6833, 0.6833)

det.is_arabizi("ana bacol da2iman")   # True
det.is_mixed("مرحبا hello")           # True
det.arabic_ratio("مرحبا hello")       # 0.5
det.filter_arabic(["مرحبا", "hello", "عالمان"])
# ['مرحبا', 'عالمان']
```

`DetectionResult` fields: `label`, `arabic_ratio`, `latin_ratio`,
`arabizi_score`, `confidence`, `char_count`. Constructor knobs:
`arabic_threshold=0.55, latin_threshold=0.55, arabizi_threshold=0.3,
mixed_min=0.15`.

### 4.3 Script predicates

```python
from aranorm.utils import is_arabic, is_arabic_text, contains_arabic, count_arabic_words, extract_arabic_words

is_arabic("مرحبا")                        # True  (all chars Arabic)
is_arabic_text("مرحبا hello", 0.5)        # True  (Arabic ratio >= threshold)
contains_arabic("Hello مرحبا")            # True
count_arabic_words("مرحبا Hello عالم")    # 2
extract_arabic_words("مرحبا Hello عالم123")
# ['مرحبا', 'عالم123']
```

---

## 5. One-line normalization helpers

Small, dependency-free functions for quick fixes — when the full pipeline
is too heavy:

```python
from aranorm.utils import (
    normalize_alef, remove_diacritics, normalize_unicode, collapse_whitespace,
    strip_punctuation, truncate_repeated_chars, join_nonempty,
)

normalize_alef("أإآا")                    # 'اااا'
remove_diacritics("سَلَامٌ عَلَيْكُمْ")     # 'سلام عليكم'
normalize_unicode("ﺱﻼﻡ")                  # 'سلام'   (presentation forms → standard)
collapse_whitespace("سلام   عليكم\n\tورحمة")  # 'سلام عليكم ورحمة'
strip_punctuation("مرحباً، بالعالم!")     # 'مرحباً، بالعالم'
truncate_repeated_chars("سلاااااام")       # 'سلاام'  (max_run=2 default)
truncate_repeated_chars("سلاااااام", max_run=1)  # 'سلام'
join_nonempty(["a", "", "b"])              # 'a b'
join_nonempty(["مرحبا", ""], " - ")        # 'مرحبا'
```

Precision notes, from the real behaviour:

- `strip_punctuation` trims punctuation from the **edges of the string**
  (`"(مرحبا)"` → `"مرحبا"`, `"«مرحبا»"` → `"مرحبا"`); punctuation inside
  the text (like the comma in `مرحباً،`) is kept.
- `truncate_repeated_chars` caps *repeated character runs*; `max_run=1`
  collapses every run to a single letter.
- These helpers do **not** replace the pipeline: they fix one dimension
  each and never detect dialect, count stop words, or track steps. Rule of
  thumb — one-off scripts use helpers; production paths use
  `ArabicNormalizationPipeline` (see §16).

---

## 6. Text statistics

### 6.1 `compute_stats` → `TextStats`

```python
from aranorm.utils import compute_stats

text = ("اللغة العربية من أغنى لغات العالم. تحتوي على أكثر من اثني عشر مليون كلمة. "
        "وتعد القرآن الكريم من أشهر نصوصها، ولها جذور سامية قديمة.")
stats = compute_stats(text, top_n=3)

stats.word_count, stats.arabic_word_count, stats.sentence_count
# (24, 24, 3)
stats.char_count, stats.char_count_no_spaces
# (131, 108)
stats.vocabulary_size, stats.type_token_ratio
# (22, 0.9167)
stats.avg_word_length, stats.avg_sentence_length
# (4.5, 8.0)
stats.readability_score, stats.readability_label
# (96.0, 'very_easy')
stats.top_words
# [('من', 3), ('اللغة', 1), ('العربية', 1)]
```

`TextStats` exposes 19 fields: `char_count`, `char_count_no_spaces`,
`arabic_char_count`, `latin_char_count`, `digit_count`, `diacritic_count`,
`word_count`, `arabic_word_count`, `sentence_count`, `avg_word_length`,
`avg_sentence_length`, `vocabulary_size`, `type_token_ratio`,
`diacritic_ratio`, `arabic_ratio`, `readability_score`,
`readability_label`, `word_frequency`, `top_words`.

### 6.2 `compare_stats`

```python
from aranorm.utils import compare_stats

compare_stats("نص قصير", "نص أطول قليلاً يحتوي على عدة كلمات إضافية")
# {'text_a': {'word_count': 2, 'avg_word_length': 3.0, 'readability_score': 100.0,
#             'readability_label': 'very_easy', 'type_token_ratio': 1.0, 'arabic_ratio': 1.0},
#  'text_b': {'word_count': 8, 'avg_word_length': 4.12, 'readability_score': 98.7,
#             'readability_label': 'very_easy', 'type_token_ratio': 1.0, 'arabic_ratio': 0.9706},
#  'delta': {'word_count': 6, 'avg_word_length': 1.12, 'readability_score': -1.3,
#            'type_token_ratio': 0.0}}
```

Handy for A/B checks before/after cleaning: the `delta` dict carries the
signed differences.

---

## 7. Chunking for LLMs and RAG

The chunker splits long Arabic text into token-budgeted pieces — the
missing piece between a document and an embedding model.

### 7.1 `chunk_text` — strings out, overlap supported

```python
from aranorm.utils import chunk_text

para = ("تعتبر لغة العربية واحدة من أقدم اللغات الحية في العالم اليوم. "
        "يتحدث بها مئات الملايين من البشر في مختلف القارات. "
        "وتتوزع اللهجات فيها من المحيط إلى الخليج.")
chunk_text(para, max_tokens=8, overlap_tokens=2)
# ['تعتبر لغة العربية واحدة من أقدم اللغات الحية',
#  'في العالم اليوم',
#  'يتحدث بها مئات الملايين من البشر في مختلف',
#  'القارات',
#  'وتتوزع اللهجات فيها من المحيط إلى الخليج']
```

### 7.2 `TextChunker` → `TextChunk` (with offsets)

```python
from aranorm.utils import TextChunker

chunks = TextChunker(max_tokens=8, overlap_tokens=2, respect_sentences=True).chunk(para)
for c in chunks:
    print(f"index={c.index} chars=[{c.char_start}:{c.char_end}] tokens={c.token_count} last={c.is_last}")
# index=0 chars=[0:44] tokens=8 last=False
# index=1 chars=[45:60] tokens=3 last=False
# index=2 chars=[62:103] tokens=8 last=False
# index=3 chars=[104:111] tokens=1 last=False
# index=4 chars=[113:153] tokens=7 last=True
```

`TextChunk` fields: `text`, `index`, `char_start`, `char_end`,
`token_count`, `is_last`. Batch helper: `TextChunker.chunk_texts([...])`
returns one list of chunks per input text.

Since 1.45.0 every chunk is the **exact source slice** —
`source[c.char_start:c.char_end] == c.text` holds for every chunk,
even on blank-line-separated documents (the engine previously rebuilt
chunk text by joining tokens with single spaces, which corrupted the
slice whenever the span contained newlines), and each record carries
`to_dict()`/`to_json()`. For the top-level one-call surface see the
[chunking guide](chunking.md) — same engine, zero drift.

### 7.3 How overlap behaves

- **Sentence mode** (`respect_sentences=True`, default): whole sentences
  are packed up to `max_tokens`; a sentence longer than the budget is
  hard-split without overlap. When the overlap tail from the previous
  chunk *plus* the next sentence still exceeds the budget, the tail is
  dropped and the sentence is hard-split — the chunker terminates instead
  of looping, and no token is lost (each token lands in at least one
  chunk).
- **Word mode** (`respect_sentences=False`): pure sliding windows of
  `max_tokens` tokens with `overlap_tokens` carried between windows —
  useful for punctuation-free transcripts:

```python
long_sent = "واحد اثنان ثلاثة أربعة خمسة ستة سبعة ثمانية تسعة عشرة أحد عشر"
TextChunker(max_tokens=5, overlap_tokens=2, respect_sentences=False).chunk(long_sent)
# [TextChunk(text='واحد اثنان ثلاثة أربعة خمسة', index=0, char_start=0,   char_end=27, token_count=5, is_last=False),
#  TextChunk(text='أربعة خمسة ستة سبعة ثمانية', index=1, char_start=17,  char_end=43, token_count=5, is_last=False),
#  TextChunk(text='سبعة ثمانية تسعة عشرة أحد',  index=2, char_start=32,  char_end=57, token_count=5, is_last=False),
#  TextChunk(text='عشرة أحد عشر',               index=3, char_start=49,  char_end=61, token_count=3, is_last=True)]
```

### 7.4 The RAG recipe — normalize, then chunk at embedding size

```python
from aranorm import ArabicNormalizationPipeline
from aranorm.utils import chunk_text

pipeline = ArabicNormalizationPipeline.from_preset("light")
document = ("يستخدم الذكاء الاصطناعي معالجة اللغة الطبيعية لفهم النصوص العربية. "
            "التطبيع اللغوي يحسن دقة النماذج بشكل ملحوظ. "
            "توحيد الحروف يقلل من تنوع المدخلات ويقوي التمثيل الدلالي.")
clean = pipeline.process(document).normalized_text
for chunk in chunk_text(clean, max_tokens=10, overlap_tokens=3):
    print(repr(chunk))
# 'يستخدم الذكاء الاصطناعي معالجة اللغة الطبيعية لفهم النصوص العربية'
# 'لفهم النصوص العربية التطبيع اللغوي يحسن دقة النماذج بشكل ملحوظ'
# 'توحيد الحروف يقلل من تنوع المدخلات ويقوي التمثيل الدلالي'
```

Chunk 2 starts with `لفهم النصوص العربية` — the overlap carried from the
previous chunk, so consecutive embeddings share context. Normalize first
(here `light`), then chunk: embeddings see one consistent letter form.
For model-specific budgets, set `max_tokens` to your embedding model's
input window (e.g. 128–512) and keep a small overlap (10–20 %).

---

## 8. N-grams

```python
from aranorm.utils import word_ngrams, char_ngrams, word_tokenize

word_ngrams(word_tokenize("ذهب الطالب إلى المدرسة"), 2)
# ['ذهب الطالب', 'الطالب إلى', 'إلى المدرسة']
char_ngrams("سلام", 3)
# ['سلا', 'لام']
```

`word_ngrams` takes a token list (compose it with `word_tokenize`);
`char_ngrams` takes the raw string. Both feed the fuzzy matcher's Jaccard
metric below.

---

## 9. Fuzzy matching

### 9.1 Distances and quick matching

```python
from aranorm.utils import levenshtein, fuzzy_match

levenshtein("سلام", "سالم")
# 2
fuzzy_match("مدرسه", ["مدرسة", "مسجد", "مدرسات"], max_distance=2)
# ['مدرسة', 'مدرسات']
```

`fuzzy_match` returns candidates within `max_distance` Levenshtein edits
of the query.

### 9.2 `fuzzy_search` — scored, Arabic-aware

```python
from aranorm.utils.fuzzy_matcher import fuzzy_search

for r in fuzzy_search("مدرسه", ["مدرسة", "مسجد", "مدرسات"], threshold=0.5):
    print(r.candidate, round(r.score, 4), r.stemmed, r.root)
# مدرسة 1.0 مدرس None
# مدرسات 0.8 مدرس None
```

`FuzzyMatchResult` fields: `candidate`, `score` (0–1), `stemmed`,
`root`. Scores blend letter-normalized Levenshtein, stemming, and root
signals, so `مدرسه` matches `مدرسة` exactly (the final ha/taa marbuta
difference is normalized away).

### 9.3 `FuzzyArabicMatcher` — reusable index

```python
from aranorm.utils.fuzzy_matcher import FuzzyArabicMatcher

m = FuzzyArabicMatcher(use_stem=True, use_root=True)
m.add_many(["طالب", "طلاب", "معلم", "كتاب"])
m.best_match("طالبات")
# FuzzyMatchResult(candidate='طالب', score=0.84, stemmed=None, root='طلب')
for r in m.search("كتابات", limit=2):
    print(r.candidate, round(r.score, 4))
# كتاب 0.84
# طلاب 0.2571
```

Build once, query many times — `add`/`add_many` extend the candidate
index; `search`/`best_match` reuse it.

### 9.4 Similarity metrics

```python
from aranorm.utils.fuzzy_matcher import canonical_form, blended_similarity, jaccard_ngrams

canonical_form("مدرسة")
# 'مدرسه'
blended_similarity(canonical_form("مدرسة"), canonical_form("مدرسه"))
# 1.0
jaccard_ngrams("سلام", "سالم")
# 0.0
```

`canonical_form` folds alef/hamza/taa-marbuta/ya variants into one
comparable shape; `blended_similarity` compares canonical forms
(1.0 = identical after normalization); `jaccard_ngrams(a, b, n=2)` is the
character-bigram overlap — a shape metric, not a spelling metric.

---

## 10. Keyboard-layout repair

Text typed while the OS keyboard was still on English (QWERTY) becomes
Arabic gibberish such as `a;v hgp]de` (intended: `شكر الحديث`). The
keyboard fixer repairs both directions deterministically.

```python
from aranorm.utils.keyboard_fixer import ArabicKeyboardFixer, fix_keyboard_text, fix_arabic_layout_to_english

fixer = ArabicKeyboardFixer()

fixer.fix_text("a;v hgp]de")
# 'شكر الحديث'
fixer.fix_text(";d4 hg9hg")
# 'كي4 ال9ال'          ← digits preserved by default (preserve_numbers=True)
ArabicKeyboardFixer(preserve_numbers=False).fix_text(";d4 hg9hg")
# 'كيف الحال'          ← digits were typed on the Arabic number row

fix_keyboard_text("hgsfhl")
# 'السبام'             ← one-shot function shortcut
```

With a per-word report:

```python
rep = fixer.fix_report("a;v hgp]de")
rep.fixed_count, rep.original, rep.fixed
# (2, 'a;v hgp]de', 'شكر الحديث')
[(w.original, w.fixed, w.was_fixed) for w in rep.words]
# [('a;v', 'شكر', True), ('hgp]de', 'الحديث', True)]
```

Reverse direction (Arabic typed while the app expected Latin):

```python
fix_arabic_layout_to_english("ضصثق")
# 'q231'                ← (rough transliteration of the physical keys pressed)
fix_arabic_layout_to_english("شيس")
# 'ads'
```

Also available: `fixer.fix_file(path)` / `fix_keyboard_file(path)` for
text files, `fixer.to_file(path)` to persist the mapping table, and the
`LayoutFixReport`/`WordFix` dataclasses behind `fix_report`. Use the
fixer *before* normalization when you suspect layout slips (support
tickets, chat dumps); the repaired text then flows through the normal
pipeline.

---

## 11. Caching repeated work — `NormalizationCache`

```python
from aranorm import ArabicNormalizationPipeline
from aranorm.utils import NormalizationCache

pipeline = ArabicNormalizationPipeline.from_preset("light")
cache = NormalizationCache(pipeline, maxsize=1024)

cache.process("الســلام عليكم").normalized_text
# 'السلام عليكم'
cache.process("الســلام عليكم")            # ← cache hit, no re-processing
cache.stats()
# {'hits': 1, 'misses': 1, 'size': 1, 'maxsize': 1024, 'hit_rate': 0.5}

[x.normalized_text for x in cache.process_batch(["سلام", "سلام", "مرحبا"])]
# ['سلام', 'سلام', 'مرحبا']
cache.stats()
# {'hits': 1, 'misses': 4, 'size': 3, 'maxsize': 1024, 'hit_rate': 0.2}

cache.invalidate("الســلام عليكم")          # drop one entry
cache.stats()["size"]
# 2
cache.clear()                               # drop everything
```

The cache wraps a real pipeline: `process`, `process_batch`, `process_iter`
mirror the pipeline API, and `stats()` reports `hits`, `misses`, `size`,
`maxsize`, `hit_rate`. LRU eviction applies at `maxsize`. Use it for hot
loops that re-see the same strings (webhooks, chat messages, repeated
fields in records).

---

## 12. Exporting `NormalizationResult` objects

### 12.1 `BatchExporter` — materialized batches

```python
from aranorm import ArabicNormalizationPipeline
from aranorm.utils import BatchExporter

pipeline = ArabicNormalizationPipeline.from_preset("light")
results = pipeline.process_batch(["مرحباً بالعالم!", "الســلامُ عليكم"])
exp = BatchExporter(results)

exp.to_json_string()   # pretty JSON array (default fields)
exp.to_csv_string()    # CSV string — applied_steps joined with '|'
exp.to_jsonl_string()  # one full JSON object per line
exp.to_csv("out.csv")          # utf-8-sig so Excel renders Arabic correctly
exp.to_json("out.json")
exp.to_jsonl("out.jsonl")
exp.to_dataframe()             # needs pandas (optional)
```

Default exported fields: `original_text`, `normalized_text`, `dialect`,
`dialect_confidence`, `applied_steps`, `stop_words_removed`,
`stop_words_found`. The `fields=[...]` argument restricts **CSV, JSON and
DataFrame** output:

```python
subset = BatchExporter(results, fields=["original_text", "normalized_text", "dialect"])
subset.to_json_string()
# [
#   {
#     "original_text": "مرحباً بالعالم!",
#     "normalized_text": "مرحبا بالعالم!",
#     "dialect": "MSA"
#   },
#   {
#     "original_text": "الســلامُ عليكم",
#     "normalized_text": "السلام عليكم",
#     "dialect": "MSA"
#   }
# ]
```

Note: `to_jsonl` / `to_jsonl_string` always emit the **full**
`result.to_dict()` regardless of `fields` — use `export_jsonl` (below)
when you need a projected JSONL.

### 12.2 `StreamingBatchExporter` — write incrementally

```python
from aranorm.utils import StreamingBatchExporter

sx = StreamingBatchExporter(fields=["original_text", "normalized_text", "dialect"])
sx.write_jsonl(pipeline.process_iter(texts), "stream.jsonl")   # returns rows written
sx.write_csv(results, "stream.csv")
sx.write_json(results, "stream.json")
sx.write(results, "out.jsonl", format="jsonl")                 # dispatcher
```

Each method returns the number of rows written and accepts either a path
or any open text stream — pair it with `pipeline.process_iter(...)` to
bound memory on million-row jobs.

### 12.3 `export_jsonl` — one call, projected JSONL

```python
from aranorm.utils.exporters import export_jsonl

count = export_jsonl(results, "out.jsonl", fields=["original_text", "normalized_text", "dialect"])
count
# 2
open("out.jsonl", encoding="utf-8").read()
# '{"original_text": "مرحباً بالعالم!", "normalized_text": "مرحبا بالعالم!", "dialect": "MSA"}
#  {"original_text": "الســلامُ عليكم", "normalized_text": "السلام عليكم", "dialect": "MSA"}'
```

`export_jsonl(results, target, fields=None, ensure_ascii=False)` returns
the line count; `target` is a path or a writable stream.

---

## 13. Progress callbacks

Batch APIs accept `progress_callback=`. Subclass `ProgressCallback` and
implement `on_start(total)`, `on_item(index, text, success)`,
`on_finish()`:

```python
from aranorm import ArabicNormalizationPipeline
from aranorm.utils.progress import ProgressCallback

class Collect(ProgressCallback):
    def on_start(self, total): ...
    def on_item(self, index, text, success): ...
    def on_finish(): ...

pipeline = ArabicNormalizationPipeline.from_preset("light")
pipeline.process_batch(["سلام", "مرحبا", "أهلاً"], progress_callback=Collect())
```

Built-ins: `NoOpProgressCallback()` (silent), `ConsoleProgressCallback(total=3)`
(ASCII progress bar), `TqdmProgressCallback(desc="...")` (needs the
optional `tqdm` package). Events seen for the batch above: `start(3)` →
`item(0, True)` … `finish()`.

---

## 14. Input validation — `validate_text`

```python
from aranorm.utils.validators import validate_text, InvalidTextError

validate_text("سلام")
# 'سلام'
validate_text(None)
# InvalidTextError: text must be str, got NoneType
validate_text(123)
# InvalidTextError: text must be str, got int
validate_text("سلام", max_length=2)
# InvalidTextError: text length 4 exceeds maximum allowed length 2
```

`validate_text(text, max_length=None, reject_null_bytes=False)` returns
the input unchanged when valid — wrap every untrusted string at a system
boundary (HTTP handlers, CLI args, file reads) so callers get one clear
exception type instead of a deep traceback.

---

## 15. Dialect depth — `analyze_dialect`

A standalone, pipeline-free dialect signal:

```python
from aranorm.utils.dialect_depth import analyze_dialect

dr = analyze_dialect("شلونك اليوم؟ وين رايح باجر")
dr.dominant_region, dr.is_dialectal
# ('levant', True)
dr.dialect_strength, dr.marker_words[:4]
# (0.4, ['شلونك', 'وين'])
dr.region_scores
# {'gulf': 0.0, 'levant': 0.4, 'egyptian': 0.0, 'maghrebi': 0.0}
```

`DialectResult` fields: `dominant_region`, `region_scores`,
`region_hits`, `marker_words`, `word_count`, `is_dialectal`,
`dialect_strength`, `traces`. For full identification (9 regions +
confidence + CODA/MSA rewriting) use the pipeline instead — this helper
is the quick signal.

---

## 16. Choosing between helpers and the pipeline

| Need | Use |
|---|---|
| Fix one dimension in a one-off script | quick helpers (§5) |
| Consistent production normalization with steps/dialect/stop words | `ArabicNormalizationPipeline` |
| Tokenize / count / split sentences | tokenizers (§2) |
| Feed an embedding model | pipeline → `chunk_text` (§7) |
| Group or dedupe word variants | stemmer / roots / `canonical_form` (§3, §9) |
| Repair layout gibberish | keyboard fixer (§10) → pipeline |
| Same strings over and over | `NormalizationCache` (§11) |
| Persist results | exporters (§12) |
| Watch a long batch | progress callbacks (§13) |
| Untrusted input at a boundary | `validate_text` (§14) |

---

## 17. Regex patterns and constants

`aranorm.utils.patterns` holds compiled, Arabic-aware regexes used across
the library — reuse them instead of re-inventing:

```python
from aranorm.utils import patterns

patterns.URL_PATTERN.findall("زورنا على https://example.com/x أو www.test.org")
# ['https://example.com/x', 'www.test.org']
patterns.MENTION_PATTERN.findall("اكتب لي @user1 و @user_2")
# ['@user1', '@user_2']
patterns.HASHTAG_PATTERN.findall("شكراً #الذكاء_الاصطناعي")
# ['الذكاء_الاصطناعي']
```

Also defined: `EMAIL_PATTERN`, `HTML_PATTERN`, `ARABIZI_WORD_PATTERN`,
`MULTI_SPACE_PATTERN`, `REPEATED_PUNCTUATION_PATTERN`,
`SPACES_AROUND_PUNCTUATION_PATTERN`.

`aranorm.utils.constants` holds the letter sets and replacement tables:

```python
from aranorm.utils import constants

constants.ALEF_VARIANTS       # frozenset({'ٱ', 'إ', 'أ', 'آ'})
constants.TAA_MARBUTA         # 'ة'  → normalized to constants.HAA ('ه')
constants.KNOWN_DIALECT_LABELS
# frozenset({'EGY', 'GLF', 'IRQ', 'LEV', 'MSA', 'MTN', 'NOR', 'SDN', 'TUN', 'YEM', 'UNK'})
```

Also defined: `ARABIC_LETTERS`, `DIACRITICS`, `TATWEEL`, `HAMZA`,
`ALEF_MAQSURA`, `YA`, `LIGATURE_REPLACEMENTS`, `PUNCTUATION_REPLACEMENTS`,
`ARABIC_INDIC_DIGITS`, `PERSIAN_DIGITS`, `WESTERN_DIGITS`,
`DEFAULT_REPEATED_CHAR_LIMIT`.

---

## 18. Where AI assistants should go next

- Single-file ingestion for LLMs: [`llms.txt`](../llms.txt) and
  [`llms-full.txt`](../llms-full.txt) (repo root).
- Integration patterns for agents and RAG: [AI Assistants & Agents](ai-assistants.md).
- Full pipeline behaviour behind these utilities:
  [Getting Started](getting-started.md), [Processors Reference](processors-reference.md),
  [Analysis Toolkit](analysis.md).
- Signature-level reference for every export: [API Reference](api.md).
