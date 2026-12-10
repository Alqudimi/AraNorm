# أدوات التحليل — الدليل الكامل
> **النسخة الإنجليزية:** [Analysis Toolkit](../analysis.md)

**أرَنورم v1.23.0** · 45+ مُحلِّلاً · بلا اعتماديات خارجية بنسبة 100% · الفصحى المعاصرة (MSA) + اللهجات

حزمة `aranorm.analysis` هي طبقة القياس في أرَنورم. فبينما يقوم
[المُعالِجات](processors.md) و[نظام كلمات الوقف](stopwords.md) بتغيير النص،
فإن المُحلِّلات *تفهمه*: فهي تقيس كمياً الجودة والقطبية (polarity)
والمقروئية (readability) والبلاغة والبنية والتشابه والإحصاءات على مستوى
المجموعة النصية (corpus) للنصوص العربية — بصفر اعتماديات خارجية، وبلا
تنزيل نماذج، وبلا وحدة معالجة رسومية (GPU).

يتبع كل مُحلِّل في هذا الدليل ثلاث قواعد متّفق عليها:

1. **المُنشِئ (Constructor) يستقبل العتبات** — كل شيء يعمل مباشرةً مع
   `ClassName()`، وكل مقبض قابل للضبط (النوافذ، العتبات، الأوزان، top-N)
   وسيطٌ في المُنشِئ له قيمة افتراضية معقولة.
2. **دالة رئيسية واحدة** — `analyze(text)` لمعظم المُحلِّلات، أو `extract`
   و`summarize` و`profile` و`compare` و`classify` و`diff` للمتخصصة منها.
3. **نتائج على هيئة أصناف بيانات (dataclass)** — المُخرَج صنف بيانات
   موثَّق، مع `to_dict()` / `to_json()` في **جميع** نتائج التحليل دون استثناء.

## التحليل والتطبيع: كيف يتكاملان

بُنيت المُحلِّلات فوق سجلّ كلمات الوقف نفسه وقواعد التطبيع التي تُشغِّل
خط المعالجة (pipeline)، ومن ثمّ:

- **تقبل المُحلِّلات النص الخام أو المطبَّع.** فهي تنظّف داخلياً (تجريد
  التشكيل، وتجاهل علامات الترقيم، وتوحيد صور الألف) — وجِّهها مباشرةً إلى
  نصوص وسائل التواصل الصاخبة أو إلى نثر فصيح نظيف دون أي معالجة مسبقة.
- **التطبيع قابل للقياس.** شغّل مُحلِّلاً قبل خط المعالجة وبعده لتقيس
  كمياً ما الذي تغيّر — مقروئية مكتسبة، وعلامات لهجة أُزيلت، ومشكلات
  إملائية صُحّحت. الدالة `TextDiffReport.from_normalization()` مبنية
  خصيصاً لهذا الغرض.

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
from aranorm.analysis import ArabicReadabilityAnalyzer, TextDiffReport

raw = "هذا النص يحتوى على اخطاء املئية كثيرة  !!!!"
pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard"))
norm = pipeline.process(raw)

# Diff: what did normalization change, token by token?
diff = TextDiffReport.from_normalization(raw, norm)
print(diff.similarity_ratio, diff.changed_count)

# Measure: did readability improve?
read = ArabicReadabilityAnalyzer()
print(read.analyze(raw).score)                  # before
print(read.analyze(norm.normalized_text).score) # after
```

سير العمل النموذجي هو **التطبيع ← التحليل** للحصول على مقاييس نظيفة، أو
**تحليل النص الخام** عندما تريد قياس ضجيج المصدر (علامات اللهجة،
والإطالات، وأنظمة الأرقام المختلطة). وكلاهما حالة استخدام من الدرجة
الأولى.

---

## جدول المحتويات

1. [جولة سريعة](#1-quick-tour)
2. [التحليل النصي الأساسي](#2-core-text-analysis) — `TextAnalyzer`، و`WordFrequencyProfiler`، و`ComplexityAnalyzer`
3. [الجودة والصحة](#3-quality--correctness) — `QualityScoreAnalyzer`، و`SpellingAnalyzer`، و`ArabicReadabilityAnalyzer`
4. [التحليل الوجداني والمشاعر](#4-sentiment--emotion) — `SentimentAnalyzer`، و`EmotionAnalyzer`
5. [استخلاص المحتوى](#5-content-extraction) — `KeywordExtractor`، و`ArabicTextSummarizer`، و`EntityAnalyzer`، و`TopicClassifier`، و`NumericAnalyzer`، و`DateAnalyzer`
6. [المقارنة والفروق](#6-comparison--diff) — `TextComparator`، و`TextSimilarityMatrix`، و`TextDiffReport`
7. [تحليل المجموعات النصية](#7-corpus-analysis) — `CorpusAnalyzer`، و`CorpusStopWordsBuilder`، و`BatchAnalyzer`
8. [البنية اللغوية](#8-linguistic-structure) — `PronounAnalyzer`، و`IdiomAnalyzer`، و`CoherenceAnalyzer`
9. [الأسلوب والسجل اللغوي](#9-style--register) — `StyleAnalyzer`، و`LoanwordAnalyzer`، و`QuotationAnalyzer`
10. [التحليل البلاغي](#10-rhetorical-analysis) — 8 مُحلِّلات محاور (الأسئلة البلاغية، الإحالة، التلاعب اللفظي، التضاد، الحشو، الإيقاع، الصور البلاغية، الجذور)
11. [المُوصِّف الموحّد](#11-the-unified-profiler) — `AnalysisProfiler`، و`profile_text` (22 محوراً)
12. [اختيار المُحلِّل المناسب](#12-choosing-the-right-analyzer)
13. [ما يقابلها في واجهة سطر الأوامر (CLI)](#13-cli-equivalents)
14. [إلى أين تتوجه بعد ذلك](#14-where-to-go-next)

---

## 1. جولة سريعة

أربعة أمثلة تغطي 90% من احتياجات اليوم الأول. تعمل جميعها كما هي.

### 1.1 قياس جودة النص (0–100 مع تفصيل المكونات)

```python
from aranorm.analysis import analyze_quality

result = analyze_quality("هذا نص عربي واضح ومفهوم.")
print(result.score)                  # e.g. 84.1
print(result.label)                  # excellent | good | fair | poor
print(result.summary())              # one-line human summary

for component in result.components:  # 8 weighted components
    print(f"{component.name:22} {component.score:6.1f} (weight {component.weight})")
```

### 1.2 التحليل الوجداني مع معالجة النفي

```python
from aranorm.analysis import SentimentAnalyzer

result = SentimentAnalyzer().analyze("هذا الفيلم ليس جيد")
print(result.label)            # negative — negation flipped "جيد"
print(result.score)            # e.g. -0.56
print(result.negated_words)    # words whose polarity was inverted
```

### 1.3 توصيف كامل بتمريرة واحدة (22 محوراً)

```python
from aranorm.analysis import profile_text

profile = profile_text("أليس العلم نوراً يهدي العقول؟ نعم، وهو سلاح الأمم في صعودها.")
print(profile.axes["sentiment"]["label"])
print(profile.axes["rquestions"]["label"])
print(profile.axes["coherence"]["score"])

for insight in profile.insights:      # cross-signal notes
    print(f"[{insight.rule}] {insight.message}")
```

### 1.4 تقرير على مستوى المجموعة النصية

```python
from aranorm.analysis import analyze_batch

texts = [
    "أعلنت الشركة عن أرباح قياسية هذا الربع.",
    "شو هالزحمة بالشارع اليوم، مو معقول!",
    "The quarterly report is attached.",
]
report = analyze_batch(texts)
print(report.summary())
print(report.quality_distribution.to_dict())   # {"excellent": 1, ...}
print(report.language_distribution)            # {"arabic": 2, "latin": 1}
print(report.recommendations)
```

---

## 2. التحليل النصي الأساسي

### 2.1 TextAnalyzer — تفصيل لغوي كامل

هو أداة العمل الأساسية في هذه الحزمة. يشغّل تحليلاً كاملاً لكلمات الوقف
ويعيد 27 حقلاً: أعداد، ونسباً، وتكرارات، وتعقيداً، وتلميحاً للهجة.

```python
from aranorm.analysis import TextAnalyzer
```

**المُنشِئ:** `TextAnalyzer(config=None, registry=None, top_n=10)` —
`config` هو `StopWordsConfig` (يحدد أي الكلمات تُحتسب كلمات وقف)،
و`registry` سجلّ `StopWordsRegistry` مشترك، و`top_n` عدد كلمات المحتوى
العليا التي يُحتفظ بها.

**الدوال:** `analyze(text) -> TextAnalysisResult`، و`analyze_batch(texts)`،
و`compare_complexity(texts)` (ملخصات مرتبة حسب التنوع المعجمي، الأكثر
تنوعاً أولاً).

**حقول `TextAnalysisResult`:**

| الحقل | المعنى | الحقل | المعنى |
|---|---|---|---|
| `total_tokens` / `total_words` / `total_chars` | عدّادات (خام / عربية فقط / أحرف) | `stop_words_count` / `stop_words_ratio` | كلمات الوقف المميزة / نسبتها |
| `unique_words` | حجم المعجم | `content_words_count` / `content_words_ratio` | الرموز (tokens) غير الوقفية / نسبتها |
| `content_words` | رموز المحتوى بترتيبها | `stop_words_found` | مجموعة كلمات الوقف الموجودة |
| `stop_words_by_category` | فئات السجلّ | `word_frequency` / `content_word_frequency` | قاموسا التكرار |
| `top_content_words` | أزواج `(word, count)` العليا | `avg_word_length` | متوسط الأحرف لكل كلمة |
| `lexical_diversity` | الفريدة / إجمالي الكلمات | `stop_word_density` | كلمات الوقف لكل جملة |
| `estimated_complexity` | `simple` \| `moderate` \| `complex` | `sentence_count` / `avg_sentence_length` | إحصاءات الجمل |
| `dialect_hint` | `EGY`/`GLF`/`LEV`/`IRQ`/`NOR` أو `None` | `extra` | بيانات وصفية محفوظة |

```python
from aranorm.analysis import TextAnalyzer

analyzer = TextAnalyzer(top_n=5)
result = analyzer.analyze("أنا والله سعيد جداً بهذا النتيجة الرائعة")

print(result.total_words)          # 7
print(result.content_words)        # content tokens, order preserved
print(result.stop_words_ratio)
print(result.estimated_complexity) # 'simple' | 'moderate' | 'complex'
print(result.top_content_words)

# Compare several texts by complexity
for s in analyzer.compare_complexity([
    "الكتاب جيد.",
    "أعلن الرئيس عن خطة اقتصادية شاملة تستهدف تحقيق نمو مستدام.",
]):
    print(s["complexity"], s["lexical_diversity"], s["text_preview"])
```

**تلميحات اللهجة.** تُطابَق كلمات الوقف التي عُثر عليها مع مجموعات مؤشرات
اللهجات: المصرية (كده، إيه، بقى)، والخليجية (الحين، شلون، وايد)،
والشامية (هيك، شو، هلق)، والعراقية (هسة، شنو، مو)، وشمال أفريقيا
(بزاف، مزيان، دابا). لا تطابق ← `None`.

### 2.2 WordFrequencyProfiler — المعجم وإحصاءات قانون زيف (Zipf)

مُوصِّف تكرار بمستوى اللسانيات الخاصة بالمجموعات النصية: جدول مرتَّب،
وصيغ من نسبة النوع إلى الرمز (TTR) تصحّح اختلاف طول النص، وكثافة معجمية،
وأُسّ زيف مقدَّر بالمطابقة.

```python
from aranorm.analysis import WordFrequencyProfiler
```

**المُنشِئ:** `WordFrequencyProfiler(top_n=20, min_word_length=2)`.

**الدالة:** `profile(text) -> WordFrequencyResult`.

**حقول `WordFrequencyResult`:** `total_tokens`، و`unique_types`، و`frequency_table` (قائمة من `FrequencyEntry(word, count, rank, relative_frequency, first_positions)`)، و`type_token_ratio`، و`corrected_ttr` (مصحَّح بحسب الحجم)، و`root_ttr` (الفريدة/√الإجمالي — متين تجاه اختلاف الطول)، و`lexical_density` (كلمات المحتوى / الإجمالي)، و`zipf_exponent` (ميل قانون القوة المقدَّر بالمطابقة، و`None` للمدخلات الصغيرة جداً)، و`top_n`.

```python
from aranorm.analysis import WordFrequencyProfiler

result = WordFrequencyProfiler(top_n=5).profile(
    "التعليم التعليم أساس النهضة، والتعليم يحتاج استثماراً كبيراً وصبراً طويلاً"
)
print(result.total_tokens, result.unique_types)
print(result.type_token_ratio)   # shrinks as text repeats vocabulary
print(result.root_ttr)           # comparable across different text lengths
print(result.zipf_exponent)      # ~1.0 → classic Zipfian decay

for entry in result.frequency_table:
    print(f"#{entry.rank} {entry.word} ×{entry.count} ({entry.relative_frequency:.3f})")
```

**أي مقياس تنوع تختار؟** تنمو `type_token_ratio` البسيطة مع طول النص —
استخدم `corrected_ttr` أو `root_ttr` عند مقارنة نصوص ذات أحجام مختلفة.

### 2.3 ComplexityAnalyzer — ملامح طول الكلمات والالتصاق

مسبار مركّز للتعقيد الصرفي: ما طول الكلمات؟ وكم من النص «مُلتصِق» (رموز
طويلة مثقلة بالكليتيكات (clitics) — النمط المعتاد للعربية المكتوبة بلا
تشكيل)؟

```python
from aranorm.analysis import ComplexityAnalyzer, analyze_complexity
```

**المُنشِئ:** `ComplexityAnalyzer(complex_threshold=5.0, simple_threshold=4.0, fused_length=6)` — متوسط طول الكلمة فوق 5.0 ← `complex`، وتحت 4.0 ← `simple`؛ والرموز التي طولها `fused_length` حرفاً فأكثر تُحتسب ملتصقة.

**الدوال:** `analyze(text) -> ComplexityResult`، و`analyze_batch(texts)`،
والاختصار `analyze_complexity(text)`.

**حقول `ComplexityResult`:** `avg_word_length`، و`max_word_length`،
و`fused_ratio`، و`length_distribution` (مدرّج تكراري: طول الكلمة ←
العدد)، و`word_count`، و`label` (`simple` | `moderate` | `complex`).

```python
from aranorm.analysis import analyze_complexity

result = analyze_complexity("وبالرغم من الصعوبات، استطاعت المؤسسات تحقيق أهدافها")
print(result.avg_word_length)      # e.g. 6.3
print(result.fused_ratio)          # share of 6+ character tokens
print(result.label)                # 'complex'
print(result.length_distribution)
```

---

## 3. الجودة والصحة

### 3.1 QualityScoreAnalyzer — درجة جودة مركّبة من 0 إلى 100

يدمج ثماني إشارات متعامدة في درجة واحدة مرجَّحة — وهو المُحلِّل الذي يقف
خلف أمر `quality` في واجهة سطر الأوامر (CLI)، والمقياس الرئيسي في تقارير
`BatchAnalyzer`.

```python
from aranorm.analysis import QualityScoreAnalyzer, analyze_quality
```

**المُنشِئ:** `QualityScoreAnalyzer()` — بلا خيارات؛ الترجيح ثابت
ومعايَر.

**الدالة:** `analyze(text) -> TextQualityScore` (الاختصار:
`analyze_quality(text)`).

**المكونات الثمانية** — `spelling` بواقع 0.26، و`consistency` بواقع
0.22، و`lexical_balance` بواقع 0.19، و`readability` بواقع 0.10،
و`rhetorical_richness` بواقع 0.08، و`structural_balance` بواقع 0.07،
و`diacritics` بواقع 0.05، و`rhetorical_depth` بواقع 0.03.

**حقول `TextQualityScore`:** `score` (0–100)، و`label` (`excellent` عند
≥ 90، و`good` عند ≥ 75، و`fair` عند ≥ 55، وإلا `poor`)، و`components` —
كل مكوّن هو `ComponentScore(name, score, weight, issues)` — إضافة إلى
قيم مجمَّعة: `issues` و`suggestions` و`analyzed_text_length`. تتوفر
`to_dict()` و`to_json()` و`summary()`.

```python
from aranorm.analysis import QualityScoreAnalyzer

result = QualityScoreAnalyzer().analyze(
    "هذا تقرير رسمي واضح، يعرض النتائج بدقة ويختم بتوصيات محددة."
)
print(f"{result.score:.1f}/100 — {result.label}")

weakest = min(result.components, key=lambda c: c.score)
print(f"weakest: {weakest.name} = {weakest.score}")
for issue in weakest.issues:
    print(" -", issue)
for suggestion in result.suggestions:
    print("→", suggestion)
```

### 3.2 SpellingAnalyzer — تقرير إملائي على مستوى كل كلمة

يغلّف محرك القواعد الحتمي `SpellingProcessor` (صور الهمزة، والألف المقصورة
في الآخر، والأخطاء المطبعية الشائعة) ويحوّل مخرجاته إلى تقرير قابل
للفحص.

```python
from aranorm.analysis import SpellingAnalyzer, analyze_spelling
```

**المُنشِئ:** `SpellingAnalyzer(processor=None, idiom_exclusion=True)`.
استبعاد التعابير الاصطلاحية مهم: فـ«انشاء الله» داخل نطاق تعبير اصطلاحي
معروف هي صيغة ثابتة لا خطأ إملائياً، ولذلك لا تُعلَّم افتراضياً.

**الدالة:** `analyze(text) -> SpellingReport` (الاختصار:
`analyze_spelling(text)`).

**حقول `SpellingReport`:** `original_text`، و`corrected_text`،
و`total_words`، و`spelling_issues_found` (جميع التصحيحات بما فيها
المكررة)، و`unique_issues`، و`correct_ratio` (0–1)، و`corrections` — كل
تصحيح هو `SpellingCorrection(word, replacement, count, category, suggestions)`
بفئة `hamza` | `waw` | `alef` | `typo` — و`category_distribution`،
و`confidence`. تتوفر `to_dict()` / `to_json()` / `summary()`.

```python
from aranorm.analysis import analyze_spelling

report = analyze_spelling("مسئول الاعلان عن الحدث الاهمية سيتولى المهام")
print(report.summary())
print(report.correct_ratio)

for correction in report.corrections:
    print(f"{correction.word} → {correction.replacement}  "
          f"(×{correction.count}, {correction.category})")

print(report.corrected_text)   # corrected text, ready to use
```

### 3.3 ArabicReadabilityAnalyzer — درجة مقروئية عربية مستوحاة من Flesch

درجة مقروئية مركّبة من 0 إلى 100 معايَرة للعربية، **والأعلى يعني
الأسهل**. تمزج خمسة مكونات: طول الجملة (30%)، وطول الكلمة (20%)، وثراء
المعجم (20%)، ومؤشرات الجمل التابعة (20%)، وكثافة التشكيل (10%).

```python
from aranorm.analysis import ArabicReadabilityAnalyzer
```

**المُنشِئ:** `ArabicReadabilityAnalyzer(max_easy_sentence=10, max_easy_word=5)` — الجمل المكوّنة من 10 كلمات فأقل والكلمات المكوّنة من 5 أحرف فأقل تنال الدرجة الكاملة في مكوّنها.

**الدوال:** `analyze(text) -> ReadabilityResult`، و`analyze_batch(texts)`،
و`corpus_summary(texts)` (قاموس يضم `text_count` و`mean_score` و`score_std`
و`label_distribution` و`easiest_index` و`hardest_index` و
`mean_sentence_length` و`mean_type_token_ratio`)، و
`compare(texts, sort_by='score')` — أزواج `(text, result)` مرتبة من
الأسهل أولاً (`"score_desc"` للأصعب أولاً).

**حقول `ReadabilityResult`:** `score`، و`readability_label` (`very_easy`
عند ≥ 80، و`easy` عند ≥ 60، و`moderate` عند ≥ 40، و`complex` عند ≥ 20،
و`very_complex`)، و`sentence_count`، و`word_count`، و`unique_words`،
و`avg_sentence_length`، و`max_sentence_length`، و
`sentence_length_variance`، و`avg_word_length`، و`long_word_ratio`،
و`type_token_ratio`، و`hapax_ratio` (الكلمات التي تظهر مرة واحدة
بالضبط)، و`diacritic_ratio`، و`complexity_marker_count` (أدوات التبعية
مثل الذي، حيث، لأن)، و`connector_count`، و`detail` (درجات فرعية
للمكونات). تتوفر `to_dict()` / `to_json()`.

```python
from aranorm.analysis import ArabicReadabilityAnalyzer

analyzer = ArabicReadabilityAnalyzer()
simple = analyzer.analyze("الكتاب جيد. أحببته كثيراً.")
formal = analyzer.analyze(
    "أعلن الرئيس عن خطة اقتصادية شاملة تستهدف تطوير البنية التحتية وتحسين مستوى المعيشة "
    "للمواطنين في ظل التحولات العالمية التي تشهدها الأسواق، حيث تشير التوقعات إلى أن "
    "الإصلاحات الهيكلية ستساهم في تعزيز النمو المستدام."
)
print(simple.readability_label)   # 'easy'
print(formal.readability_label)   # 'complex'
print(formal.score)               # e.g. 20.15
print(formal.detail)              # component sub-scores

summary = analyzer.corpus_summary([
    "الكتاب جيد. أحببته كثيراً.",
    "أعلن الرئيس عن خطة اقتصادية شاملة.",
])
print(summary["hardest_index"], summary["label_distribution"])
```

---

## 4. التحليل الوجداني والمشاعر

### 4.1 SentimentAnalyzer — القطبية مع نوافذ النفي

يقيّم النص على مقياس يمتد من **−1.0 (سلبي جداً) إلى +1.0 (إيجابي جداً)**
باستخدام معجم مُنتقى بعناية يغطي الفصحى المعاصرة واللهجات الرئيسية. والسمة
المميزة هي **نافذة النفي (negation window)**: كلمة نفي (ليس، لا، ما، لم…)
تقلب قطبية رموز *N* التالية لها، فتقيَّم عبارة «ليس جيداً» سلباً بشكل
صحيح.

```python
from aranorm.analysis import SentimentAnalyzer
```

**المُنشِئ:** `SentimentAnalyzer(negation_window=3, neutral_threshold=0.05, sentence_level=True)`
— عدد الرموز التي تنقلب قطبيتها بعد النافي؛ وحدّ |score| الذي دونَه تكون التسمية
`neutral`؛ وهل تُملأ `sentence_scores`.

**الدوال:** `analyze(text) -> SentimentResult`، و`analyze_batch(texts)`،
و`get_lexicon_stats()` (أحجام معاجم الإيجاب والسلب والمؤكِّدات والنفي).

**حقول `SentimentResult`:**

| الحقل | المعنى |
|---|---|
| `score` | −1.0 … +1.0 |
| `label` | `positive` \| `negative` \| `neutral` |
| `confidence` | من 0 إلى 1، مشتقة من قوة الأدلة |
| `positive_words` / `negative_words` | مفردات القطبية المطابَقة |
| `intensifiers_found` | مثل جداً، للغاية |
| `negated_words` | كلمات قُلبت قطبيتها بالنفي |
| `sentence_scores` | `(sentence, score)` لكل جملة |

تتوفر `to_dict()` / `to_json()`.

```python
from aranorm.analysis import SentimentAnalyzer

analyzer = SentimentAnalyzer()
print(analyzer.analyze("هذا الفيلم ليس جيد").label)    # negative
print(analyzer.analyze("هذا الفيلم جيد جداً").label)    # positive
print(analyzer.analyze("الطقس اليوم معتدل").label)      # neutral

result = analyzer.analyze("الخدمة ممتاز والأسعار سيئة")
print(f"{result.score:+.2f} ({result.label})")
print("positive:", result.positive_words)
print("negative:", result.negative_words)
print("intensifiers:", result.intensifiers_found)

for sentence, score in result.sentence_scores:
    print(f"  {score:+.2f}  {sentence}")

print(analyzer.get_lexicon_stats())
```

**نصائح للضبط.** وسِّع `negation_window` للنصوص الفصيحة المطوّلة («ليس من
المستغرب أن يكون الأمر جيداً»)، وضيِّقها لمنشورات التواصل المختصرة. ارفع
`neutral_threshold` (مثل 0.1) إذا أُسيء وسم النصوص الحدّية. ولاحظ أن
المعاجم تطابق الصور السطحية الدقيقة بعد تطبيع التشكيل والهمزة — فالصيغ
المصرَّفة (ممتازة مقابل ممتاز) أو الصيغ المتصلة بسوابق (ونجاح) قد لا
تطابق، لذا تعطي النصوص شبه المتوازنة درجات منخفضة القيمة المطلقة. شغّل
تمريرة تطبيع أولاً إذا احتجت تغطية أوسع.

### 4.2 EmotionAnalyzer — ثمانية صناديق انفعالية على طراز Plutchik

في حين يختزل التحليل الوجداني كل شيء في محور واحد، يجيب `EmotionAnalyzer`
عن سؤال: *أيُّ* انفعال؟ **الفرح (joy)، والحزن (sadness)، والغضب (anger)،
والخوف (fear)، والمفاجأة (surprise)، والاشمئزاز (disgust)، والثقة
(trust)، والأمل (hope)**. الانفعال المسيطر هو الصندوق صاحب العدد الأكبر
من التطابقات؛ وحالات التعادل تُحسم بالترتيب المعجمي؛ والنص الفارغ يعيد
`"neutral"` مع توزيع معدوم.

```python
from aranorm.analysis import EmotionAnalyzer, EmotionCounts, analyze_emotions
```

**المُنشِئ:** `EmotionAnalyzer()` — بلا خيارات.

**الدوال:** `analyze(text) -> EmotionAnalysisResult`، و
`analyze_batch(texts)`، والاختصار `analyze_emotions(text)`.

**حقول `EmotionAnalysisResult`:** `text`، و`dominant_emotion` (اسم الصندوق
أو `"neutral"`)، و`counts` — وهو `EmotionCounts` يضم عدداً صحيحاً واحداً
لكل صندوق (`joy`، و`sadness`، و`anger`، و`fear`، و`surprise`،
و`disgust`، و`trust`، و`hope`) مع `total()` — و`matched_words`
(`{bucket: [words]}`)، وخاصية (property) `confidence` (حصة الصندوق
المسيطر من مجموع التطابقات). تتوفر `to_dict()` / `to_json()`.

```python
from aranorm.analysis import analyze_emotions

result = analyze_emotions("حضرت فرحة كبيرة ونجاح رائع")
print(result.dominant_emotion)   # 'joy'
print(result.confidence)         # dominant bucket's share of all matches
print(result.matched_words["joy"])

mixed = analyze_emotions("فرحة عارمة ثم خوف شديد")
print(mixed.counts.joy, mixed.counts.fear)   # 1 1
print(mixed.counts.total())
```

---

## 5. استخلاص المحتوى

### 5.1 KeywordExtractor — كلمات مفتاحية بتقنيتي TF وTF-IDF

يقيّم كلمات المحتوى (بعد إزالة كلمات الوقف) حسب تكرار المصطلح (TF) مع
مكافأة للطول — أو بتقنية **TF-IDF** الحقيقية عندما تزوّده بمجموعة نصية
مرجعية.

```python
from aranorm.analysis import KeywordExtractor
```

**المُنشِئ:** `KeywordExtractor(config=None, registry=None, top_n=10, min_freq=1, min_word_length=3, reference_corpus=None)` — `reference_corpus` (قائمة نصوص) تحوّل دالة التقييم من TF إلى TF-IDF.

**الدوال:** `extract(text) -> KeywordResult`، و`extract_batch(texts)`،
و`extract_common_keywords(texts, min_text_occurrences=2)` — أزواج
`(word, count)` للكلمات المفتاحية التي تظهر في N نصاً على الأقل.

**حقول `KeywordResult`:** `original_text`، و`keywords` (`[(word, score)]`
مرتبة تنازلياً حسب الدرجة)، و`top_keywords` (الكلمات فقط)، و
`keyword_count`، و`content_word_count`، و`stop_word_count`، و
`coverage_ratio` (الكلمات المفتاحية / إجمالي الكلمات).

```python
from aranorm.analysis import KeywordExtractor

extractor = KeywordExtractor(top_n=5)
result = extractor.extract(
    "الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات، والاقتصاد الرقمي يتصدر التحولات"
)
print(result.top_keywords)
for word, score in result.keywords:
    print(f"{word:12} {score:.4f}")

# TF-IDF: penalize words common across a reference corpus
background = [
    "قال المسؤول إن الحكومة تدرس الخطة",
    "أعلنت الحكومة عن خطة تنموية جديدة",
    "درس المجلس الخطة ووافق عليها",
]
tfidf = KeywordExtractor(top_n=5, reference_corpus=background)
print(tfidf.extract("أعلنت الحكومة عن خطة اقتصادية").top_keywords)

# Across documents: which keywords keep coming back?
docs = ["الذكاء الاصطناعي يغير الصناعة", "تطبيقات الذكاء الاصطناعي في الطب"]
print(extractor.extract_common_keywords(docs, min_text_occurrences=2))
```

### 5.2 ArabicTextSummarizer — تلخيص استخلاصي بتقنية TF-IDF

يختار الجمل الأكثر بروزاً عبر تقييم الجمل بـ TF-IDF مع **مكافأة الموضع
(position bonus)**: الجمل الواقعة في أول ~20% من المستند تحصل على تعزيز
عبر `position_weight`، محاكاةً للعُرف الصحفي العربي.

```python
from aranorm.analysis import ArabicTextSummarizer
```

**المُنشِئ:** `ArabicTextSummarizer(ratio=0.3, max_sentences=None, min_sentences=1, position_weight=1.2)` — تتقدّم `max_sentences` على `ratio` عند ضبطها؛ و`min_sentences` حدّ أدنى للمستندات القصيرة جداً.

**الدوال:** `summarize(text) -> SummaryResult`، و
`summarize_batch(texts)`.

**حقول `SummaryResult`:** `original_text` (أول 200 حرف)، و
`summary_text`، و`summary_sentences` (الجمل المستخلصة بترتيب ورودها في
المستند)، و`sentence_scores` (`{sentence: score}` لجميع الجمل المرشَّحة)،
و`original_sentence_count`، و`summary_sentence_count`، و
`compression_ratio` (كلمات الملخص / كلمات النص الأصلي)، و`top_keywords`
(الكلمات التي قادت الاختيار). تتوفر `to_dict()` / `from_dict()`.

```python
from aranorm.analysis import ArabicTextSummarizer

article = (
    "أعلن الرئيس عن خطة اقتصادية شاملة تستهدف تطوير البنية التحتية. "
    "وتشمل الخطة الاستثمار في قطاعات التعليم والصحة والتكنولوجيا. "
    "وقال المسؤولون إن الإصلاحات ستساهم في تعزيز النمو الاقتصادي. "
    "يذكر أن الخطة واجهت انتقادات من بعض الخبراء الاقتصاديين. "
    "وتبدأ الحكومة تنفيذ المرحلة الأولى مطلع العام القادم."
)

result = ArabicTextSummarizer(max_sentences=2).summarize(article)
print(result.summary_text)
print(f"{result.summary_sentence_count}/{result.original_sentence_count} sentences, "
      f"compression {result.compression_ratio:.0%}")
print("driven by:", result.top_keywords)
```

### 5.3 EntityAnalyzer — استخراج كيانات مسمّاة (NER) قائم على القواعد مع الإزاحات

يكشف ست فئات من الكيانات مع الإزاحات (offsets) الحرفية — بلا نماذج ولا
تنزيلات: `person` (علامات الألقاب مثل السيد والدكتور، إضافة إلى أسماء
متكررة)، و`location` (قاموس مدمج إضافة إلى سوابق جغرافية مثل مدينة
وجبل)، و`organization` (وزارات وجامعات وشركات)، و`money` (مبالغ مقترنة
بكلمات العملات)، و`date` (ميلادية وهجرية)، و`phone` (أنماط دولية
ومحلية).

```python
from aranorm.analysis import EntityAnalyzer
```

**المُنشِئ:** `EntityAnalyzer(detect_types=None, name_threshold=1, location_override=None, organization_override=None)` — حصر الكشف في مجموعة فرعية من الأنواع الستة، أو توسيع قاموسَي المواقع والمؤسسات.

**الدوال:** `analyze(text) -> EntityAnalysisResult`، و
`analyze_batch(texts)`.

**حقول `EntityAnalysisResult`:** `original_text`، و`entities` — كل كيان هو
`EntitySpan(text, start, end, entity_type, confidence)`؛ استخدم الإزاحات
للتظليل أو الحجب — و`by_type`، و`entity_count`، و`person_count`، و
`location_count`، و`organization_count`، و`money_count`، و`date_count`،
و`phone_count`، و`coverage_ratio` (كلمات الكيانات / إجمالي الكلمات).
تتوفر `to_dict()` / `to_json()`.

```python
from aranorm.analysis import EntityAnalyzer

analyzer = EntityAnalyzer()
result = analyzer.analyze(
    "قال الدكتور أحمد حسن إن شركة أرامكو ستستثمر 5 مليارات ريال في الرياض عام 2025."
)
print(result.entity_count)
for entity in result.entities:
    print(f"{entity.entity_type:12} {entity.text!r} [{entity.start}:{entity.end}]")
print(result.person_count, result.location_count, result.money_count)

# Restrict detection, extend the dictionary
only_places = EntityAnalyzer(detect_types=["location"])
custom = EntityAnalyzer(location_override=["الخرطوم", "تونس العاصمة"])
```

### 5.4 TopicClassifier — وسم المواضيع القائم على المعاجم

يقيّم النص مقابل **13 معجماً موضوعياً مزوَّداً بمفردات أولية**: `news`،
و`social`، و`legal`، و`medical`، و`religious`، و`sport`، و`technology`،
و`economy`، و`education`، و`history`، و`environment`، و`culture`،
و`community`. والثقة هي الفجوة المُطبَّعة بين أفضل درجة ودرجة الوصيف —
النصوص الحاسمة تعطي ثقة عالية، والنصوص الملتبسة تعطي ثقة منخفضة.

```python
from aranorm.analysis import TopicClassifier
```

**المُنشِئ:** `TopicClassifier(topics=None, min_word_length=3)` — حصر في
مجموعة فرعية من المعاجم الـ 13 المدمجة؛ والكلمات الأقصر من
`min_word_length` لا تُحتسب دليلاً أبداً.

**الدوال:** `classify(text) -> TopicClassificationResult`، و
`classify_batch(texts)`، و`distribution(texts)` (الموضوع ← عدد
المستندات)، و`add_terms(topic, terms)` (توسيع معجم أثناء التشغيل).

**حقول `TopicClassificationResult`:** `original_text`، و`primary_topic`،
و`primary_score`، و`confidence`، و`scores` — كل عنصر هو
`TopicScore(topic, score, matched_terms, coverage)` — و`top_topics`
(أسماء أفضل ثلاثة مواضيع)، و`word_count`، و`topic_word_count`. تتوفر
`to_dict()` / `to_json()`.

```python
from aranorm.analysis import TopicClassifier

classifier = TopicClassifier()
result = classifier.classify("المحامي حضر جلسة المحكمة بعد الاطلاع على القانون")
print(result.primary_topic)   # 'legal'
print(result.confidence)

for topic_score in result.scores[:3]:
    print(f"{topic_score.topic:12} {topic_score.score:.2f}  matched: {topic_score.matched_terms}")

# Adapt to your domain, then profile a corpus
classifier.add_terms("medical", ["الأشعة المقطعية", "الجراحة الدقيقة"])
docs = ["فاز المنتخب بالمباراة", "ارتفعت أسعار النفط", "صدور أحكام قضائية جديدة"]
print(classifier.distribution(docs))
```

### 5.5 NumericAnalyzer — الأرقام والعملات والتواريخ والأعداد الترتيبية

يجد كل تعبير رقمي ويصنّفه — بما في ذلك الفخ الكلاسيكي في تنظيف البيانات
العربية: **أنظمة الأرقام المختلطة** (الأرقام الغربية `123` مقابل الأرقام
العربية الشرقية `١٢٣` في المستند نفسه).

```python
from aranorm.analysis import NumericAnalyzer, analyze_numeric
```

**المُنشِئ:** `NumericAnalyzer()` — بلا خيارات.

**الدوال:** `analyze(text) -> NumericResult`، و`analyze_batch(texts)`،
والاختصار `analyze_numeric(text)`.

**حقول `NumericResult`:** `digit_system_mix` (`True` عند ظهور نظامي
الأرقام معاً)، و`western_count`، و`arabic_indic_count`، و`written_count`
(الأعداد المكتوبة بالحروف)، و`percentage_count`، و`currency_count`، و
`time_count`، و`ordinal_count`، و`numeric_density` (الرموز الرقمية /
الكلمات)، و`spans` — كل نطاق هو `NumericSpan(text, category, start, end)`
— و`word_count`، و`traces`. تتوفر `to_dict()` / `to_json()`.

```python
from aranorm.analysis import analyze_numeric

result = analyze_numeric(
    "بلغت الأرباح 1.5 مليون دولار أي ٢٥٪ من الإيرادات، ويعمل بالشركة 300 موظف منذ 2010."
)
print(result.digit_system_mix)   # True → a normalization candidate
print(result.currency_count, result.percentage_count)

for span in result.spans:
    print(f"{span.category:12} {span.text!r}")
```

اقرن هذا بمطبِّع الأرقام عندما تكون `digit_system_mix` بقيمة `True` —
انظر [processors.md](processors.md).

---

### 5.6 DateAnalyzer — تواريخ هجرية وميلادية مع تحويل ISO

يستخرج كل تاريخ تقويمي مكتوب بالعربية — التواريخ الهجرية بعلامة `هـ`،
والتواريخ الميلادية بأسماء الشهور العربية (أسماء الفصحى *والشامية معاً)،
والمجموعات الرقمية بترتيبَيها — ويحوِّل كل تاريخ إلى صيغة ISO للتقويم
الآخر بالتقويم الهجري الجدولي المدني الحتمي (خوارزمية الكويت، بفارق ±1 يوم
عن التقويمات الرصدية، ومُذكَر على كل نطاق).

```python
from aranorm.analysis import DateAnalyzer, analyze_dates
```

**المُنشِئ:** `DateAnalyzer()` — بلا خيارات.

**الطرائق:** `analyze(text) -> DateResult`، و`analyze_batch(texts)`،
والاختصار `analyze_dates(text)`. ومحوِّلات مستقلة (تُستورد من
`aranorm.analysis.date_analyzer`): `hijri_to_gregorian(y, m, d)` /
`gregorian_to_hijri(y, m, d)` (تعيدان `None` خارج نافذتَي 1300–1500هـ /
1900–2100م).

**حقول `DateResult`:** `date_count`، و`hijri_count`، و`gregorian_count`،
و`numeric_count`، و`calendars` (الأنواع مرتبة)، و`years` (السنوات المحددة
مرتبة)، و`iso_dates` (ميلادي ISO بترتيب الموضع)، و`dates` — كل عنصر
`DateSpan(raw, kind, day, month, year, month_name, gregorian_iso,
hijri_iso, note, start, end)` — و`word_count`. و`to_dict()` / `to_json()`
متاحان.

```python
from aranorm.analysis import analyze_dates

result = analyze_dates(
    "اجتمع المجلس يوم ١٥ رمضان ١٤٤٧هـ الموافق 2026-03-05، ثم أُجّل إلى 15 رمضان ١٤٤٨هـ."
)
print(result.date_count)              # 3
print(result.calendars)               # ['hijri', 'numeric']
print(result.years)                   # [1447, 1448, 2026]

for span in result.dates:
    print(f"{span.kind:10} {span.raw!r} greg={span.gregorian_iso} hijri={span.hijri_iso}")
# hijri      '١٥ رمضان ١٤٤٧هـ' greg=2026-03-04 hijri=1447-09-15
# numeric    '2026-03-05' greg=2026-03-05 hijri=1447-09-16
# hijri      '15 رمضان ١٤٤٨هـ' greg=2027-02-22 hijri=1448-09-15
```

انظر [دليل التواريخ المخصص](dates.md) لنوافذ التحويل وحالات الطرفية
واستخدام سطر الأوامر.

---

## 6. المقارنة والفروق

### 6.1 TextComparator — تشابه متعدد الأبعاد

يقارن نصين عبر **أربعة أبعاد للتشابه** — معامل جاكار (Jaccard) وجيب
التمام (cosine) على النص كاملاً، إضافة إلى المقياسين نفسيهما على كلمات
المحتوى فقط (مع استبعاد كلمات الوقف) — مدموجةً في `overall_similarity`
واحدة (`0.50 × content_cosine + 0.30 × content_jaccard + 0.20 × jaccard`)
مع حكم لفظي وصفي.

```python
from aranorm.analysis import TextComparator
```

**المُنشِئ:** `TextComparator(config=None, registry=None)` — تحكّم فيما
يُحتسب كلمة وقف عبر `StopWordsConfig`.

**الدوال:** `compare(text_a, text_b) -> SimilarityResult`، و
`compare_batch(pairs)`، و`rank_by_similarity(query, candidates, top_n=None)`
(ترتيب على طريقة محركات البحث)، و`find_duplicates(texts, threshold=0.8)`.

**حقول `SimilarityResult`:** `text_a`، و`text_b`، و`jaccard_similarity`،
و`cosine_similarity`، و`content_jaccard`، و`content_cosine`، و
`stop_word_overlap`، و`shared_stop_words`، و`shared_tokens`، و
`shared_content_words`، و`unique_to_a`، و`unique_to_b`، و
`overall_similarity`، و`verdict`، و`token_count_a`/`token_count_b`، و
`content_word_count_a`/`content_word_count_b`. تتوفر `to_dict()` / `to_json()`.

```python
from aranorm.analysis import TextComparator

comparator = TextComparator()
result = comparator.compare(
    "أنا أحب اللغة العربية وأدرسها كل يوم",
    "أنا أعشق اللغة العربية وأتعلمها باستمرار",
)
print(f"{result.overall_similarity:.2f} — {result.verdict}")
print("shared content:", sorted(result.shared_content_words))
print("unique to A:", sorted(result.unique_to_a))

# Ranking: which candidate best matches a query?
query = "خطة التنمية الاقتصادية"
candidates = [
    "الخطة الاقتصادية الجديدة",
    "مباراة كرة قدم ممتعة",
    "التنمية الاقتصادية في الخطة",
]
for text, similarity in comparator.rank_by_similarity(query, candidates, top_n=2):
    print(f"{similarity.overall_similarity:.2f}  {text}")

# Deduplication
dupes = comparator.find_duplicates(
    ["نص متطابق تماماً", "نص متطابق تماماً", "نص مختلف"], threshold=0.8
)
```

### 6.2 TextSimilarityMatrix — تشابه كل الأزواج

يشغّل `TextComparator` على كل زوج في مجموعة من النصوص ويعيد مصفوفة
التشابه الكاملة مع ترتيب الأزواج الأقرب.

```python
from aranorm.analysis import TextSimilarityMatrix
```

**المُنشِئ:** `TextSimilarityMatrix(comparator=None, score_key='overall_similarity')` — يمكن أن يكون `score_key` أي حقل تشابه
(`jaccard_similarity`، و`cosine_similarity`، و`content_jaccard`، و
`content_cosine`، …).

**الدالة:** `analyze(texts) -> SimilarityMatrixResult`.

**حقول `SimilarityMatrixResult`:** `text_count`، و`pair_count`، و`matrix`
(قائمة قوائم بترتيب `n × n`، بقيمة 1.0 على القطر)، و`pairs` — كل زوج هو
`ClosestPair(index_a, index_b, similarity, verdict, result)` — و`closest`
(مرتبة تنازلياً حسب التشابه)، و`duplicate_pairs` (تشابه ≥ 1.0). وتوفر
النتيجة نفسها الدالة `find_closest_pairs(threshold=0.8, top_n=None)`.

```python
from aranorm.analysis import TextSimilarityMatrix

result = TextSimilarityMatrix().analyze([
    "أعلنت الوزارة عن خطة إسكانية جديدة",
    "الخطة الإسكانية أعلنت عنها الوزارة",
    "فاز الفريق بالبطولة بعد مباراة قوية",
])

print(result.matrix)
for pair in result.closest:
    print(f"({pair.index_a}, {pair.index_b}) → {pair.similarity:.2f} [{pair.verdict}]")

near = result.find_closest_pairs(threshold=0.3, top_n=2)
print(f"{len(near)} pair(s) above 0.3")
```

### 6.3 TextDiffReport — فروق على مستوى الرموز

فروق على مستوى الرموز بين نصين مدعومة بـ`difflib` — صُممت أساساً
**لتدقيق التطبيع**: مرِّر النص الأصلي و`NormalizationResult` لتشاهد بدقة
ما الذي غيّره خط المعالجة.

```python
from aranorm.analysis import TextDiffReport
```

**المُنشِئ:** `TextDiffReport()` — بلا خيارات.

**الدوال:** `diff(source, target) -> TextDiffResult`، والدالة الصنفية
(classmethod) `from_normalization(source, result)` حيث `result` هي
`NormalizationResult` ناتجة عن خط معالجة.

**حقول `TextDiffResult`:** `source` و`target` و`tokens_source` و
`tokens_target` و`diff` — كل عنصر منها `DiffToken(op, before, after)` حيث `op`
∈ `equal | insert | delete | replace` — و`similarity_ratio` (0–1)، و
`inserted_count` و`deleted_count` و`changed_count` و`unchanged_count`، إضافة
إلى خاصية `is_identical` (تكون `True` عندما يُقطَّع النصان (tokenize) إلى
التسلسل نفسه). تتوفر `to_dict()` / `to_json()`.

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
from aranorm.analysis import TextDiffReport

report = TextDiffReport()
result = report.diff("الاله الجديده تعمل بشكل ممتاز", "الآلة الجديدة تعمل بشكل ممتاز")
print(f"similarity {result.similarity_ratio:.2f}, changed {result.changed_count}")
for token in result.diff:
    if token.op != "equal":
        print(f"{token.op:8} {token.before} → {token.after}")

# The normalization-audit form
pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="light"))
original = "مسئول الاعلان سيتولى المهام"
audit = TextDiffReport.from_normalization(original, pipeline.process(original))
print(audit.is_identical, audit.changed_count)
```

---

## 7. تحليل المجموعة النصية

### 7.1 CorpusAnalyzer — إحصاءات مجمّعة لكلمات الوقف وكلمات المحتوى

يجمع تحليل كلمات الوقف على مستوى كل نص عبر المجموعة النصية (corpus) كاملة:
التكرارات، وتكرارات المستندات، وإحصاءات كل مستند، وتنوّع المفردات.

```python
from aranorm.analysis import CorpusAnalyzer
```

**المُنشئ (constructor):** `CorpusAnalyzer(config=None, registry=None, top_n=20)`.

**التوابع (methods):**

| التابع | يعيد |
|---|---|
| `analyze(texts)` | `CorpusAnalysisResult` — إحصاءات كاملة للمجموعة النصية |
| `overlap_analysis(texts)` | `OverlapAnalysisResult` — تداخل زوجي + تمايز |
| `compare(corpus_a, corpus_b)` | `dict` — مقارنة ملف كلمات الوقف بين مجموعتين نصيتين |

**حقول `CorpusAnalysisResult`:** `document_count` و`total_tokens` و
`total_stop_words` و`total_content_words` و`corpus_stop_word_ratio` و
`stop_word_frequency` و`content_word_frequency` و`document_frequency` (يربط
كل كلمة بعدد المستندات التي تحتويها) و`top_stop_words` و`top_content_words`
و`documents` (إحصاءات لكل نص عبر `DocumentStats`) و
`stop_word_vocabulary_size` و`content_word_vocabulary_size` و
`average_stop_word_ratio` و`lexical_diversity`.

**حقول `OverlapAnalysisResult`:** `document_count` و`overlap_matrix`
(`{"i-j": score}`) و`most_similar_pair` / `least_similar_pair` (`(i, j, score)`)
و`average_similarity` و`distinctiveness` — لكل مستند سجل
`DocumentDistinctiveness(index, only_in_this_document, shared_vocabulary, distinctiveness)`.

```python
from aranorm.analysis import CorpusAnalyzer

corpus = [
    "أعلنت الوزارة عن نتائج الامتحانات اليوم",
    "أعلنت الشركة عن نتائج الأعمال الربعية",
    "ناقش المجلس نتائج اللجنة أمس",
]

analyzer = CorpusAnalyzer(top_n=5)
result = analyzer.analyze(corpus)
print(result.document_count, result.total_tokens)
print("top content words:", result.top_content_words)
print("corpus lexical diversity:", result.lexical_diversity)

overlap = analyzer.overlap_analysis(corpus)
print("most similar pair:", overlap.most_similar_pair)
for doc in overlap.distinctiveness:
    print(f"doc {doc.index}: distinctiveness {doc.distinctiveness:.2f}, "
          f"unique words: {doc.only_in_this_document}")

comparison = analyzer.compare(corpus[:2], corpus[2:])
print("shared stop words:", comparison["shared_stop_words"])
```

### 7.2 CorpusStopWordsBuilder — استخلاص كلمات وقف المجال

ليست كل كلمة متكررة موجودة في القائمة العامة. يستخرج `CorpusStopWordsBuilder`
من مجموعتك النصية الكلمات عالية تكرار المستندات ومنخفضة المعلومات، ويقترحها
**ككلمات وقف للمجال (domain stop words)**.

```python
from aranorm.analysis import CorpusStopWordsBuilder
```

**المُنشئ:** `CorpusStopWordsBuilder(min_doc_frequency=2, max_doc_frequency_ratio=0.85, min_word_length=2, top_n=100, exclude_known_stop_words=False, registry=None)` — يجب أن ترد الكلمة في `min_doc_frequency` مستنداً على الأقل من دون أن تتجاوز نسبة `max_doc_frequency_ratio` من المستندات؛ أما `exclude_known_stop_words` فيتخطى الكلمات الموجودة أصلاً في القائمة العامة.

**التابع:** `build(texts) -> CorpusStopWordsResult` ويتضمن `extracted_stop_words`
(وهي `frozenset`)، و`candidate_scores` (قائمة `(word, score)` مرتبة تنازلياً)،
و`corpus_size`، و`vocabulary_size`، و`threshold_used`.

```python
from aranorm.analysis import CorpusStopWordsBuilder

corpus = [
    "أعلنت الوزارة عن نتائج الامتحانات اليوم",
    "أعلنت الشركة عن نتائج الأعمال الربعية",
    "ناقش المجلس نتائج اللجنة أمس",
]

builder = CorpusStopWordsBuilder(min_doc_frequency=3, top_n=25)
result = builder.build(corpus + corpus)   # doubled so words reach doc-frequency 3

print(len(result.extracted_stop_words), "proposed domain stop words")
for word, score in result.candidate_scores[:5]:
    print(f"{word:12} {score:.3f}")
```

مرّر المجموعة الناتجة إلى القوائم المخصصة في `StopWordsConfig` — راجع
[stopwords.md](stopwords.md).

### 7.3 BatchAnalyzer — تقرير المجموعة النصية بنداء واحد

الخلاصة التنفيذية. يشغّل كشف اللغة، وتوصيف اللهجة، وتقييم الجودة، وتحليل
الإملاء، وإحصاءات المجموعة النصية على مجموعة من النصوص، ثم يدمج كل ذلك في
تقرير واحد مع توصيات.

```python
from aranorm.analysis import BatchAnalyzer, analyze_batch
```

**المُنشئ:** `BatchAnalyzer()` — بلا خيارات.

**التوابع:** `analyze(texts) -> BatchAnalysisReport` (الاختصار:
`analyze_batch(texts)`).

**حقول `BatchAnalysisReport`:**

| الحقل | المعنى |
|---|---|
| `texts_count` / `total_tokens` / `total_chars` | حجم المجموعة النصية |
| `avg_quality_score` | متوسط الجودة المركّبة (0–100) |
| `quality_distribution` | أعداد `QualityDistribution(excellent, good, fair, poor)` |
| `language_distribution` | مثل `{"arabic": 8, "mixed": 2, "latin": 1}` |
| `dialect_distribution` | مثل `{"MSA": 5, "GLF": 3}` |
| `avg_readability` | متوسط مكوّن المقروئية |
| `spelling_issues_total` | جميع تصحيحات الإملاء المطبَّقة |
| `unique_words` | حجم اتحاد المفردات |
| `top_issues` | التصحيحات الأكثر تكراراً على مستوى المجموعة النصية |
| `recommendations` | نصائح قابلة للتنفيذ على مستوى المجموعة النصية |
| `corpus_lexical_diversity` | الكلمات الفريدة / إجمالي الكلمات |

متوفرة `to_dict()` و`to_json()` و`summary()`.

```python
from aranorm.analysis import BatchAnalyzer

texts = [
    "أعلنت الشركة عن أرباح قياسية هذا الربع بفضل نمو المبيعات.",
    "شو هالزحمة بالشارع اليوم، مو معقول!",
    "شكرا جزيلا على المجهود الرائع، ما شاء الله",
]

report = BatchAnalyzer().analyze(texts)
print(report.summary())
print("quality:", report.quality_distribution.to_dict())
print("dialects:", report.dialect_distribution)
print("languages:", report.language_distribution)

for issue in report.top_issues:
    print(f"  {issue['correction']} ×{issue['count']}")
for recommendation in report.recommendations:
    print("→", recommendation)
```

---

## 8. البنية اللغوية

### 8.1 PronounAnalyzer — تفكيك السوابق واللواحق التصاقية (clitics)

تُلصق العربية حروف الجر والعطف والضمائر بالكلمات في صورة سوابق ولواحق
(clitics). يفكّك `PronounAnalyzer` **رمزاً واحداً (token)** إلى مقاطع سابقة /
جذع / لاحقة عبر المطابقة الأطول الجشعة في الاتجاهين، من دون أن يقلّص الجذع
إلى ما دون الحد الأدنى المُعدّ.

```python
from aranorm.analysis import PronounAnalyzer
```

**المُنشئ:** `PronounAnalyzer(min_stem_length=2)`.

**التوابع:** `analyze(token)` — انتبه: **رمز واحد** وليس نصاً — و
`analyze_tokens(tokens)` و`pronoun_statistics(texts)` (قاموس مجمّع:
`total_tokens` و`tokens_with_pronouns` و`pronoun_ratio` و`by_role`).

**حقول `PronounAnalysisResult`:** `original_token` و`segments` — كل عنصر
منها `CliticSegment(text, role, grammar)` حيث `role` ∈ `prefix | stem | suffix`
مع وسم نحوي عربي — و`stem` و`prefixes` و`suffixes` و`has_pronoun`
(يكون `True` عند اتصال الضمائر) و`pronoun_role` (الوسم النحوي للّاحقة
الخارجية)، إضافة إلى `is_simple()`.

```python
from aranorm.analysis import PronounAnalyzer

analyzer = PronounAnalyzer()
result = analyzer.analyze("وكتابهم")

print(result.prefixes)     # ['و']
print(result.stem)         # 'كتاب'
print(result.suffixes)     # ['هم']
print(result.has_pronoun)  # True

for segment in result.segments:
    print(f"{segment.role:7} {segment.text:6} {segment.grammar}")

# Corpus-wide: how pronoun-heavy is the writing?
stats = analyzer.pronoun_statistics(["كتابهم كبير", "قرأت كتبهم الجديدة"])
print(stats["pronoun_ratio"], stats["by_role"])
```

### 8.2 IdiomAnalyzer — التعابير الاصطلاحية الثابتة

يكشف **35 تعبيراً اصطلاحياً (idiom) عربياً مدمجاً** مع صيغه الإملائية
الشائعة — بما فيها الصيغ التي "يصحّحها" مدقق إملائي — وكل تعبير موسوم بفئة
(دعاء، توكيد، استدراك، زمن…). تتيح إزاحات المدى (span offsets) للأدوات
اللاحقة حماية التعابير الاصطلاحية من التطبيع العنيف.

```python
from aranorm.analysis import IdiomAnalyzer
```

**المُنشئ:** `IdiomAnalyzer(idioms=None)` — مرّر قاموساً مخصصاً بالشكل
`{canonical: (category, [variants])}` لاستبدال المدمجات.

**التوابع:** `analyze(text) -> IdiomAnalysisResult` و`analyze_batch(texts)`
و`add_idiom(canonical, category, variants)` (لتسجيل تعبيراتك الخاصة في وقت
التشغيل)، إضافة إلى الدوال المساعدة `canonical_forms` و`is_idiom_covered(...)`
و`idiom_words(text)` (يستخدمها محلل الإملاء).

**حقول `IdiomAnalysisResult`:** `original_text` و`idioms` — كل عنصر منها
`IdiomSpan(text, canonical, category, start, end)` — و`idiom_count` و
`by_category` و`unique_idioms` (الصيغ المعيارية). تتوفر `to_dict()` /
`to_json()`.

```python
from aranorm.analysis import IdiomAnalyzer

analyzer = IdiomAnalyzer()
result = analyzer.analyze("انشاء الله سنتقابل مرة أخرى على أي حال")

print(result.idiom_count)
for idiom in result.idioms:
    print(f"{idiom.text!r} → canonical {idiom.canonical!r} ({idiom.category})")

print(result.unique_idioms)
print(result.by_category.keys())

# Register a domain expression
analyzer.add_idiom("في حدود العلم", "تخصيص", ["في حدود علمي"])
```

**لماذا يهم هذا في التطبيع:** يستثني `SpellingAnalyzer` مدى التعابير
الاصطلاحية افتراضياً (`idiom_exclusion=True`) بحيث لا يُعلَّم "انشاء الله" —
وهو تعبير ثابت — بوصفه خطأً إملائياً في "إن شاء الله".

### 8.3 CoherenceAnalyzer — تماسك النص على أربعة محاور

يقيّم مدى *تماسك* النص عند قراءته (0.0–1.0) وفق أربعة محاور موزونة:

| المحور | الوزن | الإشارة |
|---|---|---|
| `lexical_repeat` | 0.35 | جمل متجاورة تتشارك مفردات المحتوى (سلاسل موضوعية) |
| `connectors` | 0.25 | أدوات الربط الخطابية (ثم، لذلك، بالإضافة…) لكل كلمة محتوى |
| `topic_consistency` | 0.25 | كلمات محتوى تتكرر عبر الجمل |
| `sentence_balance` | 0.15 | 1 − تشتت أطوال الجمل المُطبَّع |

```python
from aranorm.analysis import CoherenceAnalyzer, analyze_coherence
```

**المُنشئ:** `CoherenceAnalyzer(weights=None)` — تجاوز أوزان المحاور بقاموس
`dict` (الشعر مثلاً: التوازن أهم).

**التوابع:** `analyze(text) -> CoherenceScore` (الاختصار:
`analyze_coherence(text)`).

**حقول `CoherenceScore`:** `text` و`score` (0–1) و`label` (`strong` عند
≥ 0.7، و`moderate` عند ≥ 0.5، و`weak` عند ≥ 0.3، وإلا `fragmented`) و
`sentence_count` و`content_word_count` و`breakdown` — كل عنصر منها
`CoherenceBreakdown(axis, value, weight, contribution)` — و`connective_count`
و`axes` (قاموس مسطّح `{axis: value}`). تتوفر `to_dict()` / `to_json()` /
`summary()`.

```python
from aranorm.analysis import analyze_coherence

coherent = analyze_coherence(
    "افتتح الاجتماع رئيس اللجنة التحضيرية. ثم ناقش الاجتماع تقرير اللجنة المالي. "
    "لذلك اعتمد الاجتماع توصيات اللجنة النهائية."
)
fragmented = analyze_coherence("الجو جميل. اشتريت سيارة. الرياضة مفيدة.")

print(coherent.label)      # 'moderate' — chained vocabulary + connectors
print(coherent.connective_count)
for part in coherent.breakdown:
    print(f"{part.axis:18} value={part.value:.2f} × weight={part.weight} = {part.contribution:.2f}")
print(fragmented.label)    # 'fragmented'
```

---

## 9. الأسلوب والسجل اللغوي

### 9.1 StyleAnalyzer — السجل الرسمي / العامي / الرقمي

يحسب `style_index` ذا إشارة: مؤشرات الرسمية ترفعه، بينما مؤشرات العامية
والإشارات الرقمية (الإيموجي، والإطالات، وعامية الدردشة) تخفضه. ويُقرأ الوسم
من قيمة المؤشر.

```python
from aranorm.analysis import StyleAnalyzer, analyze_style
```

**المُنشئ:** `StyleAnalyzer(formal_weight=0.45, colloquial_weight=0.40, digital_weight=0.35)` — أوزان الإشارات الثلاث.

**التوابع:** `analyze(text) -> StyleAnalysisResult` و`analyze_batch(texts)`،
والاختصار `analyze_style(text)`.

**حقول `StyleAnalysisResult`:** `text` و`style_index` (القيم الموجبة تعني
أسلوباً رسمياً) و`label` ∈ `formal` | `semi_formal` | `mixed` | `digital` |
`informal` و`signals` — وهي `StyleSignals(formal_markers, colloquial_markers, digital_signals)` بكثافات بين 0 و1 — و`formal_words` و`colloquial_words`
(المفردات المطابَقة) و`elongations` (السلاسل المطابَقة) و`emoji_count`.
تتوفر `to_dict()` / `to_json()`.

```python
from aranorm.analysis import analyze_style

result = analyze_style("علاوة على ذلك فإن النتائج مؤكدة، حيثما نظرت، لذا كي نستنتج")
print(result.label)          # 'formal'
print(result.formal_words)

casual = analyze_style("يلا حبيبي شو الجديد 😍👍")
print(casual.label)          # 'informal'
print(casual.emoji_count, casual.elongations)
print(casual.signals.colloquial_markers)
```

### 9.2 LoanwordAnalyzer — الكلمات المعربة والمقاطع اللاتينية

يكشف الكلمات المعربة (تلفزيون، إنترنت، كمبيوتر…) والمقاطع اللاتينية الخام،
ويعرض العدادات مع كثافة أجنبية مدمجة `foreign_density`.

```python
from aranorm.analysis import LoanwordAnalyzer, analyze_loanwords
```

**المُنشئ:** `LoanwordAnalyzer(loanword_label_threshold=0.1, latin_label_threshold=0.05, mixed_label_threshold=0.15)` — حدود النسب لفصل الوسوم.

**التوابع:** `analyze(text) -> LoanwordResult` و`analyze_batch(texts)`،
والاختصار `analyze_loanwords(text)`.

**حقول `LoanwordResult`:** `loanword_count` و`loanword_ratio` و`latin_count`
و`latin_ratio` و`foreign_density` و`spans` — كل عنصر منها
`LoanwordSpan(text, category, start, end)` — و`samples` (الكلمات المطابَقة)
و`word_count` و`label` ∈ `mixed` | `loanwords` | `pure_arabic`. تتوفر
`to_dict()` / `to_json()`.

```python
from aranorm.analysis import analyze_loanwords

result = analyze_loanwords("شاهدت المباراة في تلفزيون قديم ثم ركبت باص وفتحت الـ laptop")
print(result.loanword_count, result.latin_count)   # 2 1
print(result.label)                                # 'mixed'
print(result.samples)                              # ['تلفزيون', 'باص']
for span in result.spans:
    print(f"{span.category:10} {span.text!r}")
```

### 9.3 QuotationAnalyzer — الكلام المباشر وسياقات النقل

يعثر على المدى المقتبَسة — «علامات التنصيص الفرنسية» وعلامات الاقتباس
المستقيمة/المنحنية — ويعُدّ أفعال النقل (قال، ذكر، أكد…)، ويحسب نسبة النص
الواقعة داخل الاقتباس.

```python
from aranorm.analysis import QuotationAnalyzer, analyze_quotations
```

**المُنشئ:** `QuotationAnalyzer(quoted_label_threshold=0.5, partially_quoted_label_threshold=0.1)` — حدود النسب للوسمين `quoted` و`partially_quoted`.

**التوابع:** `analyze(text) -> QuotationResult` و`analyze_batch(texts)`،
والاختصار `analyze_quotations(text)`.

**حقول `QuotationResult`:** `quotation_ratio` (الكلمات المقتبسة / الإجمالي)
و`quotation_types` (`{category: count}`) و`spans` — كل عنصر منها
`QuotationSpan(text, category, start, end)` — و`partial_count` (الاقتباسات
غير المتوازنة) و`word_count` و`label` ∈ `quoted` | `partially_quoted` |
`plain`. تتوفر `to_dict()` / `to_json()`.

```python
from aranorm.analysis import analyze_quotations

result = analyze_quotations(
    'قال المتحدث: «سنعلن عن النتائج قريباً»، وأضاف أن "التأخير غير مبرر".'
)
print(result.quotation_ratio)
print(result.quotation_types)
print(result.label)
for span in result.spans:
    print(f"{span.category:10} {span.text!r} [{span.start}:{span.end}]")
print("unbalanced:", result.partial_count)
```

---

## 10. التحليل البلاغي

عائلة المحاور: محللات موحّدة النمط لبلاغة العربية الكلاسيكية (balāgha)
وإشارات الأسلوب الحديث. **جميعها تتشارك النمط نفسه:**

```python
from aranorm.analysis import <AnalyzerClass>, analyze_<axis>

analyzer = <AnalyzerClass>()              # thresholds in the constructor
result = analyzer.analyze(text)           # or analyze_<axis>(text) one-shot
results = analyzer.analyze_batch(texts)    # batch form on every analyzer
result.to_dict()                           # JSON-serializable
result.to_json()                           # ready to write to disk
```

كل نتيجة هي صنف بيانات (dataclass) تنتهي حقوله بوسم مقروء `label`. استورد
من مساحة `aranorm.analysis` مباشرةً (مثل `from aranorm.analysis import ContrastAnalyzer, analyze_contrast`) أو شغّلها جميعاً دفعة واحدة عبر
`analyze_profile` (§11). منذ الإصدار 1.20.0 أصبحت **سطح الدوال الفورية
مكتملاً: 33 دالة `analyze_*` — لكل محرّك واحدة منها**؛ والجدول المرجعي
الكامل بمخرجاته المتحقَّق منها في [one-shots.md](one-shots.md).

### 10.1 RhetoricalQuestionAnalyzer

يكشف الأسئلة البلاغية: **صيغ الاستفهام الإنكاري** (أليس، ألم، ألست…) التي
تقرّر ولا تستفهم، و**الأسئلة المباشرة** بأدوات الاستفهام (هل، ماذا، كيف…)،
و**المؤشرات البلاغية** (من ذا، بأي معنى، أفلا، وهل…). و`question_density`
محسوبة لكل 100 كلمة.

المُنشئ: `RhetoricalQuestionAnalyzer(rich_threshold=10.0, moderate_threshold=3.0)` — حدود الكثافة. النتيجة `RhetoricalQuestionsResult`
وحقولها: `questions` — كل عنصر منها `RhetoricalQuestion(text, question_type, start, end)` حيث `question_type` ∈ `inversion | direct | marker` — و
`inversion_questions` و`direct_questions` و`rhetorical_markers` و
`question_density` و`label` ∈ `interrogative-rich` | `moderate` | `plain`.

```python
from aranorm.analysis import analyze_rquestions

result = analyze_rquestions("أليس الوقت قد حان؟ أليست الحقيقة واضحة؟")
print(result.inversion_questions)   # 2
print(result.question_density)
print(result.label)                 # 'interrogative-rich'

for question in result.questions:
    print(f"{question.question_type:9} {question.text!r}")
```

### 10.2 AnaphoraAnalyzer

يقيس كثافة الإحالة (anaphora) والتماسك بين الجمل: **الضمائر المتصلة** (ـه،
ـهم، ـها…)، و**الضمائر المستقلة** (هو، هم…)، و**أسماء الإشارة** (هذا،
تلك…)، و**الإحالات الموصولة** (الذي، التي…)، و**إعادة الذكر المعجمية**
(كلمات محتوى تتكرر عبر الجمل).

المُنشئ: `AnaphoraAnalyzer(dense_threshold=0.45, moderate_threshold=0.15)`.
النتيجة `AnaphoraResult` وحقولها: `attached_pronouns` و`independent_pronouns`
و`demonstratives` و`relative_references` — كل منها قائمة من
`AnaphoraMention(text, mention_type, start, end)` — و`lexical_rementions` و
`reference_density` و`cohesion_score` و`word_count` و`sentence_count` و
`label` ∈ `tightly-cohesive` | `moderate` | `loose`. خصائص العد:
`attached_pronoun_count` و`independent_pronoun_count` و`demonstrative_count`
و`relative_reference_count` و`lexical_remention_count` و`mention_count`.

```python
from aranorm.analysis import analyze_anaphora

result = analyze_anaphora("كتب محمد رسالته، وأرسلها إلى صديقه الذي ساعده.")
print(result.reference_density)
print(result.label)
print(result.attached_pronoun_count, "attached pronouns")

for mention in result.relative_references:
    print(mention.mention_type, mention.text)
```

### 10.3 WordPlayAnalyzer — الجناس والسجع

يكشف **الجناس (jinās)**: أزواج كلمات تختلف بحرف واحد (`paronomasia_pairs`،
تشابه ≥ العتبة) أو تتطابق بنيتها (`tamm_pairs`، الجناس التام)، إضافة إلى
**السجع (sajʿ)** (نهايات جمل متقافية) و**التلاعب اللفظي (puns)**.

المُنشئ: `WordPlayAnalyzer(similarity_threshold=0.8, saj_threshold=2)`.
النتيجة `WordplayResult` وحقولها: `mentions` — كل عنصر منها
`WordplayMention(text, kind, pair, start, end)` حيث `kind` ∈
`paronomasia | jinās_tām | saj | pun` — و`paronomasia_pairs` و`tamm_pairs`
و`saj_lines` و`pun_words` و`wordplay_density` و`word_count` و`label` ∈
`playful` | `moderate` | `literal`.

```python
from aranorm.analysis import analyze_wordplay

result = analyze_wordplay("العلم يبني صاحبه، والعمل يرفع صاحبه")
print(result.label)                  # 'moderate'
print("perfect jinās:", result.tamm_pairs)   # [('العلم', 'والعمل')]
print("jinās pairs:", result.paronomasia_pairs)

for mention in result.mentions:
    print(f"{mention.kind:12} {mention.pair}")
```

**سطر الأوامر:** `aranorm wordplay "العلم يبني صاحبه، والعمل يرفع صاحبه"` يطبع
التقرير نفسه في الطرفية (`--json` للاستجابة المهيكلة) — راجع [قسم
wordplay](cli.md#wordplay) في مرجع الواجهة السطرية.

### 10.4 ContrastAnalyzer — أزواج الأضداد (الطباق / التضاد)

يكشف بنية التقابل عبر معجم مدمج من **158 زوجاً من الأضداد** (الليل/النهار،
الحياة/الموت، الخير/الشر…). و**الطباق (ṭibāq)** (التضاد/antithesis) هو الصورة
البلاغية الكلاسيكية حيث يُوظَّف التقابل عمداً.

المُنشئ: `ContrastAnalyzer(contrastive_threshold=0.05, moderate_threshold=0.01)` — حدود الكثافة. النتيجة `ContrastResult` وحقولها:
`contrast_pairs` — كل عنصر منها `ContrastPair(member_a, member_b, second_start, second_end, normalised_key)` — و`contrast_density` و`unique_pairs` و
`word_count` و`label` ∈ `contrastive` | `moderate` | `neutral`. وكذلك
`contrast_pairs_count` (خاصية وليست دالة).

```python
from aranorm.analysis import analyze_contrast

result = analyze_contrast(
    "يأخذ الخير من الحياة ويرفض الشر، يفرح بالنهار ويتأمل الليل"
)
print(result.label)               # 'contrastive'
print(result.contrast_density)

for pair in result.contrast_pairs:
    print(f"{pair.member_a} ↔ {pair.member_b}")
```

### 10.5 FillerAnalyzer — عبارات الحشو والتكرار

يُعلِّم الحشو (filler) الخطابي (في الحقيقة، بصراحة، جدير بالذكر، لا شك أن…)
و**التكرار الفوري للكلمة** (ضمن نافذة صغيرة) — وهما العادتان اللتان تنفخان
النص من دون إضافة محتوى.

المُنشئ: `FillerAnalyzer(filler_threshold=0.10, repetition_threshold=0.05, repetition_window=5)`. النتيجة `FillerResult` وحقولها: `filler_spans` — كل
عنصر منها `FillerSpan(text, start, end)` — و`repetition_spans` — كل عنصر
منها `RepetitionSpan(word, first_start, second_start, second_end)` — و
`filler_count` و`repetition_count` و`filler_density` و`repetition_density`
و`word_count` و`label` ∈ `filler_heavy` | `repetitive` | `clean`.

```python
from aranorm.analysis import analyze_fillers

result = analyze_fillers("في الحقيقة الأمر صعب صعب جداً في الواقع")
print(result.label)               # 'filler_heavy'
print(result.filler_count, result.repetition_count)

for span in result.filler_spans:
    print("filler:", span.text)
for span in result.repetition_spans:
    print("repeated:", span.word)
```

### 10.6 RhythmAnalyzer — السجع والتوازن وبنية السطر الشعري

يقيّم الإحساس العروضي: **أزواج السجع** (نهايات جمل تتشارك الجذع — الوزن
0.40)، و**التوازن التوازي** بين شطري الجملة (0.25)، و**كثافة التكرار**
(0.20)، و**نسبة السطر الشعري** (0.15).

المُنشئ: `RhythmAnalyzer(saj_weight=0.40, balance_weight=0.25, repetition_weight=0.20, line_weight=0.15)`. النتيجة `RhythmResult` وحقولها:
`rhythm_index` و`label` ∈ `rhythmic` | `semi_rhythmic` | `flat` و
`saj_signals` و`saj_pairs` — كل عنصر منها `SajPair(clause_a, clause_b, shared_stem, start, end)` — و`parallel_balance` و`repetition_density` و
`poetic_line_ratio` و`sentence_count` و`word_count` و`traces`.

```python
from aranorm.analysis import analyze_rhythm

result = analyze_rhythm("فأما اليتيم فلا تقهر، وأما السائل فلا تنهر")
print(result.rhythm_index)         # e.g. 0.5
print(result.label)                # 'rhythmic'
for pair in result.saj_pairs:
    print(f"{pair.clause_a} ~ {pair.clause_b} (shared stem: {pair.shared_stem})")
```

### 10.7 FigurateAnalyzer — التشبيه والطباق والترادف والتكرار

يكشف أربع صور بلاغية كلاسيكية: **التشبيه (tashbīh)** (بكى كالغيث)، و
**الطباق (ṭibāq)** (التضاد)، و**الترادف (tarāduf)** (التنويع بالمترادفات)،
و**التكرار (takrīr)** (الإعادة المتعمدة للتوكيد).

المُنشئ: `FigurateAnalyzer(simile_weight=0.35, tibaq_weight=0.35, taraduf_weight=0.35, takrir_weight=0.35)`. النتيجة `FigurativeResult` وحقولها:
`figure_index` و`label` ∈ `rich` | `moderate` | `plain` و`figures` (أسماء
الصور البلاغية المكتشفة) و`occurrences` — كل عنصر منها
`FigureOccurrence(figure, words, start, end)` — و`simile_count` و
`tibaq_count` و`taraduf_count` و`takrir_count` و`takrir_words` و`word_count`
و`traces`.

```python
from aranorm.analysis import analyze_figurative

result = analyze_figurative("الطفل بكى كالغيث، والعلم نور والحياة ظلام لمن هجره")
print(result.figure_index)
print(result.label)               # 'moderate'
print(result.simile_count, result.tibaq_count)   # 1 1

for occurrence in result.occurrences:
    print(f"{occurrence.figure:8} {occurrence.words}")
```

### 10.8 RootDensityAnalyzer — كثافة الاشتقاق من الجذور الثلاثية

يستخرج الجذر الثلاثي لكل كلمة محتوى (عبر مستخرج الجذور في أرَنورم) ويصوّر
كيفية توزيع المفردات على الجذور: عدد الجذور المميزة، ونسبة الجذور الواردة
مرة واحدة (hapax)، والجذر المسيطر، ومؤشر التنوع.

المُنشئ: `RootDensityAnalyzer(root_diversity_threshold=0.6, root_sparse_threshold=0.3, minimum_words=3)` — تُتخطى النصوص الأقصر من
`minimum_words` كلمة. النتيجة `RootDensityResult` وحقولها: `root_count`
(رموز الجذور) و`unique_roots` و`hapax_ratio` (الجذور الواردة مرة واحدة) و
`top_root` (الجذر المسيطر كقاموس) و`diversity_index` و`label` ∈ `root_rich`
| `moderate` | `sparse`.

```python
from aranorm.analysis import analyze_root_density

result = analyze_root_density("الكاتب كتب كتاباً عن الكتابة، والقارئ يقرأ قراءة متأنية")
print(result.unique_roots)
print(result.top_root)
print(result.label)
# Classical texts cluster on few roots (low diversity); technical prose spreads out.
```

---

## 11. المُوصِّف الموحّد

يشغّل `AnalysisProfiler` **22 محور تحليل في تمريرة واحدة** ويعيد حمولة
موحّدة واحدة إضافة إلى *رؤى عابرة للإشارات (cross-signal insights)* —
ملاحظات قصيرة تربط إشارات من محللات مختلفة (مثلاً: نص متماسك يحمل نبرة
سلبية).

**المحاور الافتراضية الـ 22**

| المجموعة | المحاور |
|---|---|
| النبرة | `sentiment`, `emotions` |
| البنية | `coherence`, `readability`, `complexity`, `rquestions`, `anaphora` |
| الجودة | `quality`, `fillers` |
| المفردات | `word_frequency`, `root_density`, `loanwords` |
| الأسلوب | `style`, `dialect`, `quotation`, `wordplay` |
| البلاغة | `rhythm`, `figurate`, `contrast` |
| المحتوى | `topics`, `entities`, `numeric` |

```python
from aranorm.analysis import AnalysisProfiler, profile_text
```

**المُنشئ:** `AnalysisProfiler(axes=None, topic_fields=None)` — يحصر `axes`
التشغيل في مجموعة فرعية (الافتراضي: المحاور الـ 22 كلها)؛ ويقصر
`topic_fields` محور المواضيع على مواضيع محددة.

**التوابع:** `profile(text) -> ProfilerResult` و`profile_batch(texts)`،
والاختصار `profile_text(text)` (أو توأمه بنمط `analyze_*` وهو
`analyze_profile(text)`).

**حقول `ProfilerResult`:** `text` و`axes` (`{axis_name: dict}` — كل قيمة هي
`to_dict()` للنتيجة الكامنة) و`insights` — كل عنصر منها
`ProfilerInsight(rule, message)`. تتوفر `to_dict()` / `to_json()`.

```python
from aranorm.analysis import profile_text

result = profile_text("أليس العلم نوراً يهدي العقول؟ نعم، والجهل ظلام يعمي البصائر.")

# Every axis, as a plain dict
print(result.axes["sentiment"]["label"])
print(result.axes["rquestions"]["label"])
print(result.axes["contrast"]["label"])
print(result.axes["coherence"]["score"])

# Cross-signal insights
for insight in result.insights:
    print(f"[{insight.rule}] {insight.message}")
```

```python
from aranorm.analysis import AnalysisProfiler

# Only the axes you need — faster, smaller payload; restrict topics too
profiler = AnalysisProfiler(axes=["sentiment", "quality", "topics"],
                            topic_fields=["legal", "news"])
result = profiler.profile("خدمة العملاء ممتازة والأسعار مناسبة")
print(result.axes["quality"]["score"])
```

**المُوصِّف مقابل المحللات الفردية.** استخدم المُوصِّف عندما تحتاج إشارات
كثيرة دفعة واحدة (لوحات المعلومات، وفرز المجموعات النصية، ومساعدو الكتابة)
— فهو يتجنب التقطيع المتكرر ويضيف الرؤى العابرة للإشارات مجاناً. واستخدم
المحللات الفردية عندما تحتاج نتائج غنية الأنواع (كائنات dataclass وليست
قواميس)، أو عتبات مخصصة، أو أقصى سرعة على محور واحد.

---

## 12. اختيار المحلل المناسب

> **المرجع السريع للدوال الفورية.** لكل محرّك أعلاه غلاف على مستوى الوحدة
> بنمط `analyze_*` — 33 دالة إجمالاً اعتباراً من الإصدار 1.20.0 (الأصلية
> الـ 19 + `analyze_sentiment` و`analyze_entities` و`analyze_idioms`
> و`analyze_pronoun` و`analyze_keywords` و`analyze_topics`
> و`analyze_readability` و`analyze_summary` و`analyze_word_frequency`
> و`analyze_profile` و`analyze_corpus` و`analyze_similarity`
> و`analyze_similarity_matrix` و`analyze_diff` المضافة في 1.20.0). راجع
> [one-shots.md](one-shots.md) للجدول المتحقَّق منه بالكامل.

| حالة الاستخدام | ابدأ بـ | فكّر أيضاً في |
|---|---|---|
| «هل هذا النص جيد؟» | `QualityScoreAnalyzer` | `SpellingAnalyzer` (التفاصيل)، `BatchAnalyzer` (المجموعة النصية) |
| قطبية ملاحظات المستخدمين / المراجعات | `SentimentAnalyzer` | `EmotionAnalyzer` (أي انفعال) |
| وسم تذاكر الدعم | `TopicClassifier` | `KeywordExtractor` (وسوم حرة) |
| إزالة التكرار من مجموعة بيانات | `TextComparator.find_duplicates` | `TextSimilarityMatrix` (كل الأزواج) |
| تدقيق ما غيّره التطبيع | `TextDiffReport.from_normalization` | `ArabicReadabilityAnalyzer` (قبل/بعد) |
| تلخيص المقالات الطويلة | `ArabicTextSummarizer` | `KeywordExtractor` (وسوم للتلخيص) |
| استخراج الأسماء/الأماكن/النقود/التواريخ | `EntityAnalyzer` | `NumericAnalyzer` (تفاصيل الأرقام) |
| إيجاد كلمات وقف المجال | `CorpusStopWordsBuilder` | `CorpusAnalyzer` (إحصاءات عامة للمجموعة النصية) |
| تقرير صحة المجموعة النصية | `BatchAnalyzer` | `CorpusAnalyzer.overlap_analysis` |
| كشف لغة الدردشة مقابل الرسمية | `StyleAnalyzer` | `LoanwordAnalyzer`، `TextAnalyzer.dialect_hint` |
| هل النص متماسك؟ | `CoherenceAnalyzer` | `AnaphoraAnalyzer` (تفاصيل الإحالة) |
| تقييم الأدبية / البلاغة | `FigurateAnalyzer` + `RhythmAnalyzer` | `WordPlayAnalyzer`، `ContrastAnalyzer` |
| المساعدة في التحرير (تهذيب الحشو) | `FillerAnalyzer` | `ComplexityAnalyzer`، `WordFrequencyProfiler` |
| تجهيز النص لخصائص تعلم الآلة | `WordFrequencyProfiler` | `TextAnalyzer`، `PronounAnalyzer` |
| صورة شاملة بنداء واحد | `AnalysisProfiler` / `profile_text` | — |

**ملاحظات الأداء.** جميع المحللات مكتوبة ببايثون الخالص من دون أي اعتماديات؛
وتعمل معظمها في تمريرة واحدة على الرموز. للمجموعات النصية الكبيرة، أعد
استخدام نسخة محلل واحدة عبر النصوص (فهي عديمة الحالة بين النداءات)، وشارك
`StopWordsRegistry` بين المحللات المدركة لكلمات الوقف، وفضّل
`AnalysisProfiler` عندما تحتاج معظم المحاور دفعة واحدة.

---

## 13. المقابلات في واجهة سطر الأوامر

معظم المحللات متاحة كأوامر فرعية لواجهة سطر الأوامر (CLI) الخاصة بـ
`aranorm`، إذ تستقبل نصاً أو ملفاً وتطبع تقريراً منسّقاً (أضف `--json`
للحصول على مخرجات آلية). يوثّق [مرجع واجهة سطر الأوامر](cli.md) كل علم؛
والمطابقة كالتالي:

| محلل بايثون | أمر واجهة سطر الأوامر |
|---|---|
| `QualityScoreAnalyzer` / `analyze_quality` | `aranorm quality` |
| `SpellingAnalyzer` / `analyze_spelling` | `aranorm spelling` |
| `SentimentAnalyzer` | `aranorm sentiment` |
| `EmotionAnalyzer` / `analyze_emotions` | `aranorm emotions` |
| `KeywordExtractor` | `aranorm keywords` |
| `ArabicTextSummarizer` | `aranorm summarize` |
| `EntityAnalyzer` | `aranorm entities` |
| `TopicClassifier` | `aranorm topics` |
| `NumericAnalyzer` / `analyze_numeric` | `aranorm numbers` |
| `DateAnalyzer` / `analyze_dates` | `aranorm dates` |
| `CoherenceAnalyzer` / `analyze_coherence` | `aranorm coherence` |
| `StyleAnalyzer` / `analyze_style` | `aranorm style` |
| `RhythmAnalyzer` / `analyze_rhythm` | `aranorm rhythm` |
| `FigurateAnalyzer` / `analyze_figurative` | `aranorm figurate` |
| `QuotationAnalyzer` / `analyze_quotations` | `aranorm quotation` |
| `LoanwordAnalyzer` / `analyze_loanwords` | `aranorm loans` |
| `RootDensityAnalyzer` / `analyze_root_density` | `aranorm roots` |
| `ContrastAnalyzer` / `analyze_contrast` | `aranorm contrast` |
| `FillerAnalyzer` / `analyze_fillers` | `aranorm fillers` |
| `ComplexityAnalyzer` / `analyze_complexity` | `aranorm complexity` |
| `RhetoricalQuestionAnalyzer` / `analyze_rquestions` | `aranorm rquestions` |
| `AnaphoraAnalyzer` / `analyze_anaphora` | `aranorm anaphora` |
| `AnalysisProfiler` / `profile_text` | `aranorm textprofile` |
| `WordFrequencyProfiler` | `aranorm freqprofile` |
| `BatchAnalyzer` / `analyze_batch` | `aranorm profile` |

أوامر ذات صلة: `aranorm analyze` (إحصاءات النص)، و`aranorm readability`، و
`aranorm corpus` (إحصاءات المجموعة النصية)، و`aranorm compare` (نصان)، و
`aranorm similar` (مصفوفة زوجية على N نصوص)، و`aranorm diff` (فرق على
مستوى الرموز)، و`aranorm dialect`، و`aranorm pronouns`، و`aranorm idioms`،
و`aranorm detect`.

```bash
# Quality score of a file, as JSON
aranorm quality --file article.txt --json

# Sentiment of a string
aranorm sentiment "الخدمة ممتازة والأسعار مناسبة"

# Full 22-axis profile
aranorm textprofile --file essay.txt

# Corpus-level batch report
aranorm profile --file corpus.jsonl
```

---

## 14. إلى أين تتوجه بعد ذلك

- [البدء السريع](getting-started.md) — التثبيت وأول خط معالجة
- [الإعدادات](configuration.md) — كل حقل في `PipelineConfig`
- [الإعدادات المسبقة والمُعالِجات](processors.md) — معالجات التطبيع الـ 48
- [كلمات الوقف](stopwords.md) — الأوضاع والنطاقات واللهجات والقوائم المجالية
- [مرجع واجهة سطر الأوامر](cli.md) — الأوامر الـ 43 وأعلامها كلها
- [التكاملات](integrations.md) — pandas، وscikit-learn، وspaCy، وNLTK، وHF
- [مرجع الواجهة البرمجية](api.md) — الواجهة البرمجية الكاملة
- [المعمارية](architecture.md) — المراحل والسجل والعقود
- [الأداء](performance.md) — أرقام الإنتاجية والممارسات

نتمنى لك تحليلاً موفقاً!
