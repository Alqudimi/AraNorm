# صندوق أدوات `aranorm.utils`

تجمع `aranorm.utils` كل الأدوات السيناريوية: التقسيم (tokenization)،
التجذيع واستخراج الجذور، كشف اللغة، دوال التطبيع السريعة، إحصاءات النص،
التقسيم الجاهز للنماذج اللغوية (chunking)، الأغرام (n-grams)، المطابقة
الغامضة، إصلاح انزلاق لوحة المفاتيح، التخزين المؤقت، التصدير، مراقبات
التقدم، التحقق من المدخلات، تحليل عمق اللهجة، إضافة إلى أنماط التعبيرات
النمطية والثوابت المشتركة. يشرح هذا الدليل متى وكيف تستخدم كل أداة، مع
مخرجات نُفِّذت فعلياً على الحزمة المنشورة.

كل الاستيرادات أدناه حقيقية. الاستيراد العلوي مباشر من
`from aranorm.utils import ...`؛ والرموز القليلة التي تعيش داخل وحدة
فرعية فقط نذكرها صراحة بمسارها الكامل.

```python
from aranorm.utils import word_tokenize, compute_stats, chunk_text
# رموز الوحدات الفرعية بمسارها الكامل:
from aranorm.utils.keyboard_fixer import ArabicKeyboardFixer
from aranorm.utils.validators import validate_text, InvalidTextError
from aranorm.utils.exporters import export_jsonl
from aranorm.utils.progress import ProgressCallback
from aranorm.utils.dialect_depth import analyze_dialect
from aranorm.utils.fuzzy_matcher import FuzzyArabicMatcher, fuzzy_search
```

---

## 1. خريطة الاستيراد — ماذا يسكن أين

**مُعاد تصديره في المستوى العلوي** (`from aranorm.utils import X`) — 60 اسماً:

- المقطِّعات: `word_tokenize`، `sent_tokenize`، `ArabicTokenizer`، `Token`، `Sentence`
- التجذيع والجذور: `stem`، `stem_sentence`، `ArabicStemmer`، `extract_root`، `RootExtractor`
- الكشف: `detect_language`، `LanguageDetector`، `DetectionResult`، `is_arabic`، `is_arabic_char`، `is_arabic_text`، `contains_arabic`، `count_arabic_words`، `extract_arabic_words`
- الدوال السريعة: `normalize_alef`، `remove_diacritics`، `normalize_unicode`، `collapse_whitespace`، `strip_punctuation`، `truncate_repeated_chars`، `join_nonempty`
- الإحصاءات: `compute_stats`، `TextStats`، `compare_stats`
- التقسيم: `chunk_text`، `TextChunker`، `TextChunk`
- الأغرام: `word_ngrams`، `char_ngrams`
- المطابقة الغامضة: `levenshtein`، `fuzzy_match`
- التخزين المؤقت: `NormalizationCache`
- التصدير: `BatchExporter`، `StreamingBatchExporter`
- مراقبات التقدم: `ProgressCallback`، `ConsoleProgressCallback`، `NoOpProgressCallback`، `TqdmProgressCallback`
- مقابض الوحدات الفرعية: `patterns`، `constants`، `cache`، `tokenizer`، `stemmer`، `root_extractor`، `chunker`، `text_stats`، `language_detector`، `helpers`، `normalizer_utils`، `validators`، `exporters`، `progress`، `fuzzy_matcher`، `keyboard_fixer`، `dialect_depth`

**داخل الوحدات الفرعية فقط** — استوردها بمسارها الكامل:

| الرمز | الاستيراد |
|---|---|
| `validate_text`، `InvalidTextError` | `from aranorm.utils.validators import ...` |
| `export_jsonl`، `CsvQuoting` | `from aranorm.utils.exporters import ...` |
| `ArabicKeyboardFixer`، `fix_keyboard_text`، `fix_arabic_layout_to_english`، `fix_keyboard_file`، `LayoutFixReport`، `WordFix` | `from aranorm.utils.keyboard_fixer import ...` |
| `analyze_dialect`، `DialectResult` | `from aranorm.utils.dialect_depth import ...` |
| `FuzzyArabicMatcher`، `FuzzyMatchResult`، `fuzzy_search`، `blended_similarity`، `canonical_form`، `jaccard_ngrams` | `from aranorm.utils.fuzzy_matcher import ...` |

كلتا الطريقتين تعملان؛ ويفضَّل الشكل العلوي عند توفره.

---

## 2. التقسيم (Tokenization)

### 2.1 `word_tokenize` / `sent_tokenize`

```python
from aranorm.utils import word_tokenize, sent_tokenize

word_tokenize("السلام عليكم ورحمة الله وبركاته")
# ['السلام', 'عليكم', 'ورحمة', 'الله', 'وبركاته']

# فصل الزوائد: السوابق واللواحق الملتصقة بالكلمة (بـ، فـ، كـ، هـ ...)
word_tokenize("بالكتاب", split_clitics=False)
# ['بالكتاب']
word_tokenize("بالكتاب", split_clitics=True)
# ['ب', 'الكتاب']
word_tokenize("بيته", split_clitics=True)
# ['ب', 'يته']

sent_tokenize("مرحباً بالعالم. كيف حالك اليوم؟ هذا اختبار.")
# ['مرحباً بالعالم.', 'كيف حالك اليوم؟', 'هذا اختبار.']
```

استخدم `split_clitics=True` للأعمال الصرفية (البحث، الاسترجاع، خطوط
التجذيع)؛ وأبقِ الافتراضي للعدّ أو العرض.

### 2.2 `ArabicTokenizer` — المقطعِع الكامل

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

### 2.3 `tokenize_detailed` وفئة `Token`

حقول `Token`: `text`، `start`، `end` (إحداثيات الأحرف)، `is_arabic`،
`is_punctuation`، `normalized` (تطبيع خفيف لكل رمز؛ اللاتينية تُصغَّر).

```python
for t in ArabicTokenizer().tokenize_detailed("مرحباً Hello!"):
    print(repr(t.text), t.start, t.end, t.is_arabic, t.is_punctuation, t.normalized)
# 'مرحباً' 0 6 True False مرحباً
# 'Hello!' 7 13 False False hello!
```

تتيح لك الإحداثيات تظليل المقاطع في الواجهات أو تغذية المحللات
القاعدية التي تحتاج مواضع الأحرف.

---

## 3. التجذيع واستخراج الجذور

### 3.1 التجذيع الخفيف

```python
from aranorm.utils import stem, stem_sentence, ArabicStemmer

stem("والطالبات")
# 'طالب'

stem_sentence("الطالبات يدرسن في المدارس")
# 'طالب يدرسن في مدارس'

# الخيارات:
ArabicStemmer().stem("بالمكتبات")
# 'مكتب'
ArabicStemmer(strip_definite_article=True).stem("الكتاب")
# 'كتاب'
ArabicStemmer(strip_prefixes=False).stem("بالمكتبات")
# 'بالمكتب'
```

`ArabicStemmer(strip_prefixes=True, strip_suffixes=True,
strip_definite_article=True, normalize_fn=None)` — التجذيع الخفيف نازع
للوائق وليس محللاً صرفياً: لا يحتاج بيانات خارجية أبداً وسريع بما يكفي
لملايين الرموز.

### 3.2 الجذور

```python
from aranorm.utils import extract_root, RootExtractor

extract_root("يكتبون")
# 'كتب'
extract_root("المكتبة")
# None          ← متحفظ: يعيد None عندما لا يكون النمط مؤكداً
RootExtractor().extract("المعلمون")
# None
extract_root("كمبيوتر")
# None          ← الكلمات المستعارة بلا جذور عربية
```

تعيد `extract_root` / `RootExtractor.extract` قيمة اختيارية: جذر حين
يكون الكاشف واثقاً، و`None` خلاف ذلك. استخدمها **إشارة** (تجميع، إزالة
تكرار، مطابقة غامضة) لا كحقيقة مطلقة.

---

## 4. كشف اللغة والنظام الكتابي

### 4.1 `detect_language` — تسميات بسطر واحد

```python
from aranorm.utils import detect_language

detect_language("مرحباً بالعالم")   # 'arabic'
detect_language("Hello world")      # 'latin'
detect_language("mar7aba")          # 'arabizi'
detect_language("مرحبا hello")      # 'mixed'
```

أربع تسميات فقط: `arabic`، `latin`، `arabizi`، `mixed`.

### 4.2 `LanguageDetector` — النسب والتفاصيل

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

حقول `DetectionResult`: `label`، `arabic_ratio`، `latin_ratio`،
`arabizi_score`، `confidence`، `char_count`. مفاتيح الباني:
`arabic_threshold=0.55, latin_threshold=0.55, arabizi_threshold=0.3,
mixed_min=0.15`.

### 4.3 مسندات النص العربي

```python
from aranorm.utils import is_arabic, is_arabic_text, contains_arabic, count_arabic_words, extract_arabic_words

is_arabic("مرحبا")                        # True  (كل الأحرف عربية)
is_arabic_text("مرحبا hello", 0.5)        # True  (نسبة العربية >= العتبة)
contains_arabic("Hello مرحبا")            # True
count_arabic_words("مرحبا Hello عالم")    # 2
extract_arabic_words("مرحبا Hello عالم123")
# ['مرحبا', 'عالم123']
```

---

## 5. دوال التطبيع السريعة

دوال صغيرة بلا تبعيات للإصلاحات الفورية — حين تكون الخط الكامل أثقل من
اللازم:

```python
from aranorm.utils import (
    normalize_alef, remove_diacritics, normalize_unicode, collapse_whitespace,
    strip_punctuation, truncate_repeated_chars, join_nonempty,
)

normalize_alef("أإآا")                    # 'اااا'
remove_diacritics("سَلَامٌ عَلَيْكُمْ")     # 'سلام عليكم'
normalize_unicode("ﺱﻼﻡ")                  # 'سلام'   (أشكال العرض → المعيارية)
collapse_whitespace("سلام   عليكم\n\tورحمة")  # 'سلام عليكم ورحمة'
strip_punctuation("مرحباً، بالعالم!")     # 'مرحباً، بالعالم'
truncate_repeated_chars("سلاااااام")       # 'سلاام'  (max_run=2 افتراضياً)
truncate_repeated_chars("سلاااااام", max_run=1)  # 'سلام'
join_nonempty(["a", "", "b"])              # 'a b'
join_nonempty(["مرحبا", ""], " - ")        # 'مرحبا'
```

ملاحظات دقيقة من السلوك الحقيقي:

- `strip_punctuation` تقتط علامات الترقيم من **أطراف السلسلة**
  (`"(مرحبا)"` → `"مرحبا"`, `"«مرحبا»"` → `"مرحبا"`)؛ والترقيم داخل النص
  (كالفاصلة في `مرحباً،`) يبقى.
- `truncate_repeated_chars` تحدّد **تكرار الأحرف المتتالية**؛ و
  `max_run=1` تضغط كل تكرار إلى حرف واحد.
- هذه الدوال **لا** تحل محل الـpipeline: كل واحدة تصلح بُعداً واحداً ولا
  تكشف اللهجة ولا تعدّ الكلمات الوقفية ولا تتبع الخطوات. القاعدة
  الإرشادية: السكربتات لمرة واحدة تستخدم الدوال؛ ومسارات الإنتاج تستخدم
  `ArabicNormalizationPipeline` (انظر §16).

---

## 6. إحصاءات النص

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

يكشف `TextStats` 19 حقلاً: `char_count`، `char_count_no_spaces`،
`arabic_char_count`، `latin_char_count`، `digit_count`،
`diacritic_count`، `word_count`، `arabic_word_count`، `sentence_count`،
`avg_word_length`، `avg_sentence_length`، `vocabulary_size`،
`type_token_ratio`، `diacritic_ratio`، `arabic_ratio`،
`readability_score`، `readability_label`، `word_frequency`، `top_words`.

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

مفيدة لمقارنات A/B قبل التنظيف وبعده: قاموس `delta` يحمل الفروق
الإشارية.

---

## 7. التقسيم للنماذج اللغوية و RAG

يقسّم المقطّع النص العربي الطويل إلى قطع بميزانية رموز — الحلقة المفقودة
بين المستند ونموذج التمثيل (embedding).

### 7.1 `chunk_text` — سلاسل نصية مع دعم التراكب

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

### 7.2 `TextChunker` → `TextChunk` (مع الإحداثيات)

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

حقول `TextChunk`: `text`، `index`، `char_start`، `char_end`،
`token_count`، `is_last`. مساعد الدفعات: `TextChunker.chunk_texts([...])`
يعيد قائمة قطع لكل نص مدخل.

ومنذ 1.45.0 كل قطعة هي **الشريحة المصدرية الحرفية** —
`source[c.char_start:c.char_end] == c.text` متحققة لكل قطعة، حتى في
الوثائق المفصولة بأسطر فارغة (كان المحرك سابقاً يعيد بناء نص القطعة
بوصل الرموز بمسافات مفردة، فيفسد الشريحة كلما احتوت الفترة أسطراً
جديدة)، وكل سجل يحمل `to_dict()`/`to_json()`. ولسطح النداء الواحد في
المستوى الأعلى راجع [دليل التقسيم](chunking.md) — المحرك نفسه، صفر
انحراف.

### 7.3 سلوك التراكب (overlap)

- **وضع الجمل** (`respect_sentences=True`، الافتراضي): تُحشى الجمل
  الكاملة حتى `max_tokens`؛ والجملة الأطول من الميزانية تُقسم قسماً
  قاسياً بلا تراكب. عندما يزيد ذيل التراكب من الجزء السابق مع الجملة
  التالية عن الميزانية، يُهمل الذيل وتُقسم الجملة قسماً قاسياً — ينهي
  المقطّع عمله بدل الدوران بلا نهاية، ولا يُفقد أي رمز (كل رمز يقع في
  قطعة واحدة على الأقل).
- **وضع الكلمات** (`respect_sentences=False`): نوافذ منزلقة بحجم
  `max_tokens` رمزاً مع حمل `overlap_tokens` بين النوافذ — مفيد للنصوص
  بلا ترقيم:

```python
long_sent = "واحد اثنان ثلاثة أربعة خمسة ستة سبعة ثمانية تسعة عشرة أحد عشر"
TextChunker(max_tokens=5, overlap_tokens=2, respect_sentences=False).chunk(long_sent)
# [TextChunk(text='واحد اثنان ثلاثة أربعة خمسة', index=0, char_start=0,   char_end=27, token_count=5, is_last=False),
#  TextChunk(text='أربعة خمسة ستة سبعة ثمانية', index=1, char_start=17,  char_end=43, token_count=5, is_last=False),
#  TextChunk(text='سبعة ثمانية تسعة عشرة أحد',  index=2, char_start=32,  char_end=57, token_count=5, is_last=False),
#  TextChunk(text='عشرة أحد عشر',               index=3, char_start=49,  char_end=61, token_count=3, is_last=True)]
```

### 7.4 وصفة RAG — طبّع ثم قسّم بحجم التمثيل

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

القطعة 2 تبدأ بـ`لفهم النصوص العربية` — التراكب المحمول من القطعة
السابقة، فتتشارك التمثيلات المتتالية السياق. طبّع أولاً (هنا `light`)
ثم قسّم: يرى التمثيل صيغة حروف واحدة متسقة. وللميزانيات الخاصة بكل
نموذج، اجعل `max_tokens` بحجم نافذة نموذج التمثيل (مثلاً 128–512) مع
تراكب صغير (10–20 %).

---

## 8. الأغرام (N-grams)

```python
from aranorm.utils import word_ngrams, char_ngrams, word_tokenize

word_ngrams(word_tokenize("ذهب الطالب إلى المدرسة"), 2)
# ['ذهب الطالب', 'الطالب إلى', 'إلى المدرسة']
char_ngrams("سلام", 3)
# ['سلا', 'لام']
```

تأخذ `word_ngrams` قائمة رموز (ركّبها مع `word_tokenize`)؛ وتأخذ
`char_ngrams` السلسلة الخام. وكلاهما يغذي مقياس جاكارد في المطابقة
الغامضة أدناه.

---

## 9. المطابقة الغامضة

### 9.1 المسافات والمطابقة السريعة

```python
from aranorm.utils import levenshtein, fuzzy_match

levenshtein("سلام", "سالم")
# 2
fuzzy_match("مدرسه", ["مدرسة", "مسجد", "مدرسات"], max_distance=2)
# ['مدرسة', 'مدرسات']
```

تعيد `fuzzy_match` المرشحين ضمن `max_distance` تعديل ليفنشتاين من
الاستعلام.

### 9.2 `fuzzy_search` — نقّاط ووعي بالعربية

```python
from aranorm.utils.fuzzy_matcher import fuzzy_search

for r in fuzzy_search("مدرسه", ["مدرسة", "مسجد", "مدرسات"], threshold=0.5):
    print(r.candidate, round(r.score, 4), r.stemmed, r.root)
# مدرسة 1.0 مدرس None
# مدرسات 0.8 مدرس None
```

حقول `FuzzyMatchResult`: `candidate`، `score` (0–1)، `stemmed`، `root`.
تمزج النقاط ليفنشتاين بعد تطبيع الحروف مع التجذيع والجذر، فتطابق
`مدرسه` كلمة `مدرسة` تماماً (فرق الهاء/التاء المربوطة يُطبَّع).

### 9.3 `FuzzyArabicMatcher` — فهرس قابل لإعادة الاستخدام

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

ابنِ مرة واستعلم مرات — `add`/`add_many` توسّع فهرس المرشحين؛ و
`search`/`best_match` تعيدان استخدامه.

### 9.4 مقاييس التشابه

```python
from aranorm.utils.fuzzy_matcher import canonical_form, blended_similarity, jaccard_ngrams

canonical_form("مدرسة")
# 'مدرسه'
blended_similarity(canonical_form("مدرسة"), canonical_form("مدرسه"))
# 1.0
jaccard_ngrams("سلام", "سالم")
# 0.0
```

تطوي `canonical_form` تنويعات الألف والهمزة والتاء المربوطة والياء في
شكل واحد قابل للمقارنة؛ وتقارن `blended_similarity` الأشكال المعيارية
(1.0 = متطابقة بعد التطبيع)؛ و`jaccard_ngrams(a, b, n=2)` تداخل
الثنائيات الحرفية — مقياس شكل لا مقياس إملاء.

---

## 10. إصلاح انزلاق لوحة المفاتيح

النص المكتوب بينما لوحة مفاتيح النظام لا تزال إنجليزية (QWERTY) يصير
ثرثرة عربية مثل `a;v hgp]de` (المقصود: `شكر الحديث`). يصلح مصحح اللوحة
الاتجاهين قطعياً.

```python
from aranorm.utils.keyboard_fixer import ArabicKeyboardFixer, fix_keyboard_text, fix_arabic_layout_to_english

fixer = ArabicKeyboardFixer()

fixer.fix_text("a;v hgp]de")
# 'شكر الحديث'
fixer.fix_text(";d4 hg9hg")
# 'كي4 ال9ال'          ← الأرقام محفوظة افتراضياً (preserve_numbers=True)
ArabicKeyboardFixer(preserve_numbers=False).fix_text(";d4 hg9hg")
# 'كيف الحال'          ← الأرقام كُتبت على صف أرقام اللوحة العربية

fix_keyboard_text("hgsfhl")
# 'السبام'             ← اختصار الدالة الفورية
```

مع تقرير لكل كلمة:

```python
rep = fixer.fix_report("a;v hgp]de")
rep.fixed_count, rep.original, rep.fixed
# (2, 'a;v hgp]de', 'شكر الحديث')
[(w.original, w.fixed, w.was_fixed) for w in rep.words]
# [('a;v', 'شكر', True), ('hgp]de', 'الحديث', True)]
```

الاتجاه المعاكس (عربي كُتب والتطبيق ينتظر لاتيني):

```python
fix_arabic_layout_to_english("ضصثق")
# 'q231'
fix_arabic_layout_to_english("شيس")
# 'ads'
```

متاح أيضاً: `fixer.fix_file(path)` / `fix_keyboard_file(path)` للملفات
النصية، و`fixer.to_file(path)` لحفظ جدول التحويل، وفئتا
`LayoutFixReport`/`WordFix` خلف `fix_report`. استخدم المصحح **قبل**
التطبيع عند الشك بانزلاق اللوحة (تذاكر الدعم، مكالمات الدردشة)؛ ثم يجري
النص المصلح في الـpipeline الطبيعي.

---

## 11. تخزين العمل المتكرر مؤقتاً — `NormalizationCache`

```python
from aranorm import ArabicNormalizationPipeline
from aranorm.utils import NormalizationCache

pipeline = ArabicNormalizationPipeline.from_preset("light")
cache = NormalizationCache(pipeline, maxsize=1024)

cache.process("الســلام عليكم").normalized_text
# 'السلام عليكم'
cache.process("الســلام عليكم")            # ← إصابة كاش، بلا إعادة معالجة
cache.stats()
# {'hits': 1, 'misses': 1, 'size': 1, 'maxsize': 1024, 'hit_rate': 0.5}

[x.normalized_text for x in cache.process_batch(["سلام", "سلام", "مرحبا"])]
# ['سلام', 'سلام', 'مرحبا']
cache.stats()
# {'hits': 1, 'misses': 4, 'size': 3, 'maxsize': 1024, 'hit_rate': 0.2}

cache.invalidate("الســلام عليكم")          # إسقاط مدخل واحد
cache.stats()["size"]
# 2
cache.clear()                               # إسقاط كل شيء
```

يغلف الكاش خطاً حقيقياً: `process` و`process_batch` و`process_iter`
تعكس واجهة الـpipeline، و`stats()` تبلّغ عن `hits` و`misses` و`size`
و`maxsize` و`hit_rate`. ويُطبق الطرد LRU عند `maxsize`. استخدمه للحلقات
الساخنة التي تعيد رؤية السلاسل نفسها (webhooks، رسائل الدردشة، الحقول
المتكررة في السجلات).

---

## 12. تصدير كائنات `NormalizationResult`

### 12.1 `BatchExporter` — دفعات مُجسّدة

```python
from aranorm import ArabicNormalizationPipeline
from aranorm.utils import BatchExporter

pipeline = ArabicNormalizationPipeline.from_preset("light")
results = pipeline.process_batch(["مرحباً بالعالم!", "الســلامُ عليكم"])
exp = BatchExporter(results)

exp.to_json_string()   # مصفوفة JSON منسقة (الحقول الافتراضية)
exp.to_csv_string()    # سلسلة CSV — applied_steps مضمومة بـ'|'
exp.to_jsonl_string()  # كائن JSON كامل لكل سطر
exp.to_csv("out.csv")          # utf-8-sig حتى يعرض Excel العربية صحيحاً
exp.to_json("out.json")
exp.to_jsonl("out.jsonl")
exp.to_dataframe()             # تحتاج pandas (اختياري)
```

الحقول المصدَّرة افتراضياً: `original_text`، `normalized_text`،
`dialect`، `dialect_confidence`، `applied_steps`، `stop_words_removed`،
`stop_words_found`. ويقيّد وسيط `fields=[...]` مخرجات **CSV وJSON و
DataFrame**:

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

ملاحظة: `to_jsonl` / `to_jsonl_string` تصدران دائماً كامل
`result.to_dict()` بغض النظر عن `fields` — استخدم `export_jsonl`
(أدناه) عندما تحتاج JSONL مُسقَطة.

### 12.2 `StreamingBatchExporter` — كتابة تدريجية

```python
from aranorm.utils import StreamingBatchExporter

sx = StreamingBatchExporter(fields=["original_text", "normalized_text", "dialect"])
sx.write_jsonl(pipeline.process_iter(texts), "stream.jsonl")   # تعيد عدد الأسطر
sx.write_csv(results, "stream.csv")
sx.write_json(results, "stream.json")
sx.write(results, "out.jsonl", format="jsonl")                 # موجهة الصيغ
```

كل دالة تعيد عدد الأسطر المكتوبة وتقبل مساراً أو أي تدفق نص مفتوح —
اقترنها بـ`pipeline.process_iter(...)` لتقييد الذاكرة في وظائف الملايين.

### 12.3 `export_jsonl` — نداء واحد وJSONL مُسقَطة

```python
from aranorm.utils.exporters import export_jsonl

count = export_jsonl(results, "out.jsonl", fields=["original_text", "normalized_text", "dialect"])
count
# 2
open("out.jsonl", encoding="utf-8").read()
# '{"original_text": "مرحباً بالعالم!", "normalized_text": "مرحبا بالعالم!", "dialect": "MSA"}
#  {"original_text": "الســلامُ عليكم", "normalized_text": "السلام عليكم", "dialect": "MSA"}'
```

`export_jsonl(results, target, fields=None, ensure_ascii=False)` تعيد
عدد الأسطر؛ و`target` مسار أو تدفق قابل للكتابة.

---

## 13. مراقبات التقدم

تقبل واجهات الدفعات `progress_callback=`. ورِّث `ProgressCallback`
ونفّذ `on_start(total)` و`on_item(index, text, success)` و`on_finish()`:

```python
from aranorm import ArabicNormalizationPipeline
from aranorm.utils.progress import ProgressCallback

class Collect(ProgressCallback):
    def on_start(self, total): ...
    def on_item(self, index, text, success): ...
    def on_finish(self): ...

pipeline = ArabicNormalizationPipeline.from_preset("light")
pipeline.process_batch(["سلام", "مرحبا", "أهلاً"], progress_callback=Collect())
```

المدمجات: `NoOpProgressCallback()` (صامت)، `ConsoleProgressCallback(total=3)`
(شريط تقدم نصي)، `TqdmProgressCallback(desc="...")` (يحتاج حزمة `tqdm`
الاختيارية). الأحداث المرصودة للدُفعة أعلاه: `start(3)` →
`item(0, True)` … `finish()`.

---

## 14. التحقق من المدخلات — `validate_text`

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

تعيد `validate_text(text, max_length=None, reject_null_bytes=False)`
المدخل دون تغيير عندما يكون صالحاً — غلف كل سلسلة غير موثوقة عند حد
النظام (معالجات HTTP، وسائط CLI، قراءة الملفات) ليعمل المتصلون بنوع
استثناء واحد واضح بدل تتبع عميق.

---

## 15. عمق اللهجة — `analyze_dialect`

إشارة لهجة مستقلة بلا pipeline:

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

حقول `DialectResult`: `dominant_region`، `region_scores`،
`region_hits`، `marker_words`، `word_count`، `is_dialectal`،
`dialect_strength`، `traces`. وللتعريف الكامل (9 مناطق + الثقة + إعادة
الكتابة CODA/MSA) استخدم الـpipeline — هذا المساعد هو الإشارة السريعة.

---

## 16. الاختيار بين الدوال والـpipeline

| الحاجة | استخدم |
|---|---|
| إصلاح بُعد واحد في سكربت لمرة واحدة | الدوال السريعة (§5) |
| تطبيع إنتاجي متسق مع الخطوات/اللهجة/الوقفية | `ArabicNormalizationPipeline` |
| تقسيم / عدّ / فصل جمل | المقطِّعات (§2) |
| تغذية نموذج تمثيل | pipeline → `chunk_text` (§7) |
| تجميع أو إزالة تكرار تنويعات الكلمات | المجذّع / الجذور / `canonical_form` (§3، §9) |
| إصلاح ثرثرة اللوحة | مصحح لوحة المفاتيح (§10) → pipeline |
| السلاسل نفسها مرة بعد مرة | `NormalizationCache` (§11) |
| حفظ النتائج | المصدّرات (§12) |
| مراقبة دفعة طويلة | مراقبات التقدم (§13) |
| مدخل غير موثوق عند حد النظام | `validate_text` (§14) |

---

## 17. الأنماط النمطية والثوابت

تحتفظ `aranorm.utils.patterns` بتعبيرات نمطية مُجمّعة وواعية بالعربية
تستخدمها المكتبة — أعد استخدامها بدل اختراعها:

```python
from aranorm.utils import patterns

patterns.URL_PATTERN.findall("زورنا على https://example.com/x أو www.test.org")
# ['https://example.com/x', 'www.test.org']
patterns.MENTION_PATTERN.findall("اكتب لي @user1 و @user_2")
# ['@user1', '@user_2']
patterns.HASHTAG_PATTERN.findall("شكراً #الذكاء_الاصطناعي")
# ['الذكاء_الاصطناعي']
```

معرّفة أيضاً: `EMAIL_PATTERN`، `HTML_PATTERN`، `ARABIZI_WORD_PATTERN`،
`MULTI_SPACE_PATTERN`، `REPEATED_PUNCTUATION_PATTERN`،
`SPACES_AROUND_PUNCTUATION_PATTERN`.

وتحتفظ `aranorm.utils.constants` بمجموعات الحروف وجداول الاستبدال:

```python
from aranorm.utils import constants

constants.ALEF_VARIANTS       # frozenset({'ٱ', 'إ', 'أ', 'آ'})
constants.TAA_MARBUTA         # 'ة'  → تُطبَّع إلى constants.HAA ('ه')
constants.KNOWN_DIALECT_LABELS
# frozenset({'EGY', 'GLF', 'IRQ', 'LEV', 'MSA', 'MTN', 'NOR', 'SDN', 'TUN', 'YEM', 'UNK'})
```

معرّفة أيضاً: `ARABIC_LETTERS`، `DIACRITICS`، `TATWEEL`، `HAMZA`،
`ALEF_MAQSURA`، `YA`، `LIGATURE_REPLACEMENTS`،
`PUNCTUATION_REPLACEMENTS`، `ARABIC_INDIC_DIGITS`، `PERSIAN_DIGITS`،
`WESTERN_DIGITS`، `DEFAULT_REPEATED_CHAR_LIMIT`.

---

## 18. أين يذهب مساعدو الذكاء الاصطناعي بعد ذلك

- الاستيعاب بملف واحد للنماذج اللغوية: [`llms.txt`](../../llms.txt) و
  [`llms-full.txt`](../../llms-full.txt) (جذر المستودع).
- أنماط التكامل للوكلاء و RAG: [الذكاء الاصطناعي والوكلاء](ai-assistants.md).
- سلوك الـpipeline الكامل خلف هذه الأدوات: [البدء](getting-started.md)،
  [مرجع المعالجات](processors-reference.md)، [صندوق التحليل](analysis.md).
- مرجع التوقيعات لكل تصدير: [المرجع البرمجي](api.md).
