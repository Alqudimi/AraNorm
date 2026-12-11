# الدوال التحليلية الفورية `analyze_*`

> **33 دالة فورية من نمط `analyze_*`** — واحدة لكل محرّك تحليل، قابلة للاستيراد
> من `aranorm.analysis` **ومن المستوى الأعلى `aranorm` مباشرة منذ الإصدار 1.22.0**
> (`import aranorm; aranorm.analyze_sentiment(...)`)، كلها بلا اعتماديات خارجية،
> وكلها حتمية المخرجات، وكل مثال أدناه مُنفَّذ فعلياً على الحزمة المُصدَّرة (الإصدار 1.24.0).

الدوال الفورية هي أسرع طريق للحصول على النتيجة:

```python
from aranorm.analysis import analyze_sentiment

result = analyze_sentiment("أنا سعيد جداً بالنتيجة")
result.label          # 'positive'
result.to_dict()      # قاموس عادي
result.to_json()      # سلسلة JSON
```

كل دالة فورية تغلّف محرّكاً واحداً بالضبط (`analyze_sentiment` →
`SentimentAnalyzer`، و`analyze_topics` → `TopicClassifier`، …). وعندما تحتاج
إعداداً مخصصاً أو مساعدات الدفعات، أنشئ الصنف مباشرة — كل قسم أدناه يذكر صنف
المحرّك التابع له.

---

## الوصول من المستوى الأعلى (منذ 1.21.0)

كل الدوال الـ33 مُرقّاة إلى المستوى الأعلى للحزمة — استيراد واحد يكفي:

```python
import aranorm

sentiment = aranorm.analyze_sentiment("أنا سعيد جداً بالنتيجة")
sentiment.label                        # 'positive'
sentiment.score                        # 0.9

readability = aranorm.analyze_readability("الشمس نجم كبير يشرق كل صباح ويغيب كل مساء")
readability.readability_label          # 'easy'
readability.score                      # 72.22
readability.word_count                 # 9

topics = aranorm.analyze_topics("فاز المنتخب بالمباراة النهائية بعد هدف رائع في الدقيقة الأخيرة")
topics.primary_topic                   # 'sport'
topics.confidence                      # 1.0

diff = aranorm.analyze_diff("ذهب أحمد إلى السوق صباحاً", "ذهب أحمد إلى المكتبة صباحاً")
diff.similarity_ratio                  # 0.8
diff.changed_count                     # 1

report = aranorm.analyze_batch(["أنا سعيد بالنجاح", "أنا حزين من الخبر"])
sorted(report.to_dict())
# ['avg_quality_score', 'avg_readability', 'corpus_lexical_diversity',
#  'dialect_distribution', 'language_distribution', 'quality_distribution',
#  'recommendations', 'spelling_issues_total', 'texts_count', 'top_issues',
#  'total_chars', 'total_tokens', 'unique_words']
```

`aranorm.analyze_*` و`aranorm.analysis.analyze_*` هما نفس الكائنات بالضبط
(متحقَّق وقت الاختبارات في `test_top_level_oneshots.py`)، فأي مسار استيراد
يعطي النتائج ذاتها. أما أصناف المحرّكات وأنواع النتائج فتبقى في
`aranorm.analysis`.

---

## المرجع السريع

| الدالة الفورية | المحرّك | نوع النتيجة |
|---|---|---|
| `analyze_sentiment(text)` | `SentimentAnalyzer` | `SentimentResult` |
| `analyze_emotions(text)` | `EmotionAnalyzer` | `EmotionAnalysisResult` |
| `analyze_quality(text)` | `QualityScoreAnalyzer` | `TextQualityScore` |
| `analyze_spelling(text)` | `SpellingAnalyzer` | `SpellingReport` |
| `analyze_readability(text)` | `ArabicReadabilityAnalyzer` | `ReadabilityResult` |
| `analyze_entities(text)` | `EntityAnalyzer` | `EntityAnalysisResult` |
| `analyze_idioms(text)` | `IdiomAnalyzer` | `IdiomAnalysisResult` |
| `analyze_pronoun(token)` | `PronounAnalyzer` | `PronounAnalysisResult` |
| `analyze_keywords(text)` | `KeywordExtractor` | `KeywordResult` |
| `analyze_topics(text)` | `TopicClassifier` | `TopicClassificationResult` |
| `analyze_word_frequency(text)` | `WordFrequencyProfiler` | `WordFrequencyResult` |
| `analyze_complexity(text)` | `ComplexityAnalyzer` | `ComplexityResult` |
| `analyze_style(text)` | `StyleAnalyzer` | `StyleAnalysisResult` |
| `analyze_coherence(text)` | `CoherenceAnalyzer` | `CoherenceScore` |
| `analyze_summary(text)` | `ArabicTextSummarizer` | `SummaryResult` |
| `analyze_profile(text)` | `AnalysisProfiler` | `ProfilerResult` |
| `analyze_similarity(a, b)` | `TextComparator` | `SimilarityResult` |
| `analyze_similarity_matrix(texts)` | `TextSimilarityMatrix` | `SimilarityMatrixResult` |
| `analyze_diff(source, target)` | `TextDiffReport` | `TextDiffResult` |
| `analyze_corpus(texts)` | `CorpusAnalyzer` | `CorpusAnalysisResult` |
| `analyze_batch(texts)` | `BatchAnalyzer` | `BatchAnalysisReport` |
| `analyze_dates(text)` | `DateAnalyzer` | `DateResult` |
| `analyze_numeric(text)` | `NumericAnalyzer` | `NumericResult` |
| `analyze_figurative(text)` | `FigurateAnalyzer` | `FigurativeResult` |
| `analyze_wordplay(text)` | `WordPlayAnalyzer` | `WordplayResult` |
| `analyze_rhythm(text)` | `RhythmAnalyzer` | `RhythmResult` |
| `analyze_rquestions(text)` | `RhetoricalQuestionAnalyzer` | `RhetoricalQuestionsResult` |
| `analyze_contrast(text)` | `ContrastAnalyzer` | `ContrastResult` |
| `analyze_anaphora(text)` | `AnaphoraAnalyzer` | `AnaphoraResult` |
| `analyze_root_density(text)` | `RootDensityAnalyzer` | `RootDensityResult` |
| `analyze_fillers(text)` | `FillerAnalyzer` | `FillerResult` |
| `analyze_loanwords(text)` | `LoanwordAnalyzer` | `LoanwordResult` |
| `analyze_quotations(text)` | `QuotationAnalyzer` | `QuotationResult` |

---

## الجديد في 1.20.0 (14 دالة)

### `analyze_sentiment(text)`

درجة القطبية بين `[-1, 1]` مع وسم `positive` / `neutral` / `negative` وثقة من 0
إلى 1. المحرّك: `SentimentAnalyzer(negation_window=3, neutral_threshold=0.05,
sentence_level=True)` — خصّصها عندما تحتاج سلوكاً مختلفاً للنفي أو التقييم على
مستوى الجملة.

```python
from aranorm.analysis import analyze_sentiment

analyze_sentiment("أنا سعيد جداً بالنتيجة").score     # 0.9
analyze_sentiment("أنا سعيد جداً بالنتيجة").label     # 'positive'
analyze_sentiment("أنا سعيد جداً بالنتيجة").confidence  # 0.52
analyze_sentiment("هذا عمل سيء جداً ومزعج").score     # -0.9
```

### `analyze_entities(text)`

كيانات مسماة مع نطاقات إزاحة حرفية: `person` و`location` و`organization`
و`money` و`date` و`phone`. المحرّك: `EntityAnalyzer`.

```python
from aranorm.analysis import analyze_entities

result = analyze_entities("التقى الدكتور أحمد علي بسميرة في القاهرة صباح أمس")
[(s.text, s.entity_type) for s in result.entities]
# [('أحمد علي بسميرة', 'person'), ('القاهرة', 'location')]
result.person_count    # 1
result.entity_count    # 2
```

### `analyze_idioms(text)`

التعبيرات الاصطلاحية المتصلة بالنص مع تصنيف دلالي (دعاء، استدراك، زمن، …).
المحرّك: `IdiomAnalyzer`.

```python
from aranorm.analysis import analyze_idioms

result = analyze_idioms("إن شاء الله سافر غداً على أي حال")
[(s.canonical, s.category) for s in result.idioms]
# [('إن شاء الله', 'دعاء'), ('على أي حال', 'استدراك')]
result.idiom_count     # 2
```

### `analyze_pronoun(token)`

تفكيك **رمز واحد** إلى مقاطع: بادئة / جذع / لاحقة مع وصف نحوي لكل مقطع.
المحرّك: `PronounAnalyzer`.

```python
from aranorm.analysis import analyze_pronoun

result = analyze_pronoun("كتابهم")
[(s.text, s.role) for s in result.segments]   # [('كتاب', 'stem'), ('هم', 'suffix')]
result.stem                                   # 'كتاب'
```

### `analyze_keywords(text)`

أهم الكلمات المفتاحية مرتّبة بحسب التكرار (أو TF-IDF عند تمرير مرجع نصي).
المحرّك: `KeywordExtractor(top_n=10, min_freq=1, min_word_length=3)`.

```python
from aranorm.analysis import analyze_keywords

result = analyze_keywords("الطاقة الشمسية مصدر مهم للطاقة النظيفة والطاقة المتجددة")
result.keywords[0]    # ('الطاقة', 0.625)
result.keyword_count  # 8
```

### `analyze_topics(text)`

تصنيف موضوعي معجمي عبر 14 موضوعاً مدمجاً (`legal` و`sport` و`medical` و…).
المحرّك: `TopicClassifier(topics=None, min_word_length=3)`.

```python
from aranorm.analysis import analyze_topics

result = analyze_topics("المحامي حضر جلسة المحكمة بعد الاطلاع على القانون")
result.primary_topic   # 'legal'
result.confidence      # 1.0
```

### `analyze_readability(text)`

درجة مقروئية عربية من 0 إلى 100 مع سلم وسوم `very_easy → easy → moderate →
complex → very_complex`. المحرّك: `ArabicReadabilityAnalyzer`.

```python
from aranorm.analysis import analyze_readability

result = analyze_readability("ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.")
result.score             # 72.22
result.readability_label  # 'easy'
result.word_count         # 9
```

### `analyze_summary(text)`

تلخيص استخراجي تُقيَّم فيه الجمل بكثافة الكلمات المفتاحية مع عزوة موضعية
للجمل الافتتاحية. المحرّك: `ArabicTextSummarizer(ratio=0.3)` — أو مرّر
`max_sentences=3` لميزانية ثابتة.

```python
from aranorm.analysis import analyze_summary

text = "العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. من جد وجد. ومن زرع حصد. النجاح يحتاج صبراً."
result = analyze_summary(text)
result.summary_text             # 'العلم نور. يفتح العقل أبواب الفهم.'
result.compression_ratio        # 0.3333
result.summary_sentence_count   # 2
```

### `analyze_word_frequency(text)`

إحصاءات الرموز والأنواع، وجدول تكرار مرتّب، ومقاييس الكثافة المعجمية (TTR
المصحح، أُس زيّف). المحرّك: `WordFrequencyProfiler(top_n=20)`.

```python
from aranorm.analysis import analyze_word_frequency

result = analyze_word_frequency("العلم نور والعلم حياة. العلم يرفع صاحبه.")
(result.frequency_table[0].word, result.frequency_table[0].count)   # ('العلم', 2)
result.frequency_table[0].rank                                      # 1
result.total_tokens                                                 # 7
result.unique_types                                                 # 6
```

### `analyze_profile(text)`

بطاقة التقرير الكاملة: استدعاء واحد يشغّل **22 محور تحليل** كافّة (الوجدان،
التماسك، الجودة، المقروئية، الأسلوب، المشاعر، تكرار الكلمات، الموضوعات،
الإيقاع، الصور البلاغية، الأرقام، اللهجة، الكيانات، الاقتباس، الأجنمية،
كثافة الجذور، الطباق، الحشو، التعقيد، الاستفهام البلاغي، الإحالة، البديع)
مع مخرجات لكل محور ورؤى تلقائية بالعربية. المحرّك: `AnalysisProfiler`
(بديل الاسم: `profile_text`).

```python
from aranorm.analysis import analyze_profile

result = analyze_profile("شكراً لك على المساعدة السريعة. لكن هناك مشكلة صغيرة في التوقيت.")
len(result.axes)                        # 22
result.axes["sentiment"]["label"]       # 'negative'
result.axes["sentiment"]["score"]       # -0.3273
result.insights[0].message              # 'النص يوظف تنوعًا جذريًا واسعًا — معجم لغوي ثري.'
```

### `analyze_corpus(texts)`

إحصاءات وقف التوقف مقابل كلمات المحتوى على مستوى المنظومة الكاملة: النسب،
أهم كلمات المحتوى، أحجام المعجم، وتواتر المستندات. تقبل أي كائن قابل للتكرار
من السلاسل (قائمة، مولّد، أسطر ملف). المحرّك: `CorpusAnalyzer(top_n=20)`.

```python
from aranorm.analysis import analyze_corpus

result = analyze_corpus(["أنا سعيد اليوم", "هو يعمل بجد"])
result.document_count           # 2
result.corpus_stop_word_ratio   # 0.6667
result.total_content_words      # 2
result.top_content_words[:2]    # [('سعيد', 1), ('يعمل', 1)]
```

### `analyze_similarity(text_a, text_b)`

تشابه بين نصين عبر أربعة أبعاد (جاكارد الرموز، التشابه الجيبي، جاكارد
المحتوى، تداخل كلمات الوقف) تُدمج في `overall_similarity` مع حكم نهائي
(`identical` / `very_similar` / `similar` / `somewhat_similar` / `different`).
المحرّك: `TextComparator`.

```python
from aranorm.analysis import analyze_similarity

result = analyze_similarity("أنا سعيد اليوم", "أنا فرحان اليوم")
(result.overall_similarity, result.verdict)   # (0.1, 'different')
result.jaccard_similarity                     # 0.5
result.shared_tokens                          # frozenset({'اليوم', 'أنا'})
```

### `analyze_similarity_matrix(texts)`

كل التشابهات الثنائية في مجموعة نصوص مع قائمة `closest` مرتّبة تنازلياً.
المحرّك: `TextSimilarityMatrix`.

```python
from aranorm.analysis import analyze_similarity_matrix

result = analyze_similarity_matrix(["نص واحد", "نص واحد آخر", "مختلف تماما"])
(result.text_count, result.pair_count)                          # (3, 3)
(result.closest[0].index_a, result.closest[0].index_b)          # (0, 1)
result.closest[0].similarity                                    # 0.6369
result.closest[0].verdict                                       # 'similar'
```

### `analyze_diff(source, target)`

فرق على مستوى الرموز مع عدّادات الإدراج والحذف والتغيير ونسبة تشابه.
المحرّك: `TextDiffReport` (والمساعد
`TextDiffReport.from_normalization(source, normalization_result)` يقارن النص
بمخرجات تطبيعها).

```python
from aranorm.analysis import analyze_diff

result = analyze_diff("أنا سعيد", "أنا فرحان")
(result.is_identical, result.changed_count, result.similarity_ratio)  # (False, 1, 0.5)
result.inserted_count                                                 # 0
result.deleted_count                                                  # 0
```

---

## الدوال الفورية القديمة (19 دالة)

```python
from aranorm.analysis import (
    analyze_quality, analyze_spelling, analyze_emotions, analyze_style,
    analyze_coherence, analyze_complexity, analyze_figurative,
    analyze_wordplay, analyze_rhythm, analyze_rquestions, analyze_contrast,
    analyze_anaphora, analyze_root_density, analyze_fillers,
    analyze_loanwords, analyze_numeric, analyze_quotations, analyze_dates,
    analyze_batch,
)
```

ولكل واحدة مثال مُنفَّذ:

```python
analyze_quality("هذا نص عربي واضح ومفهوم.").score            # 84.1
analyze_spelling("مسئول الاعلان عن الحدث الاهمية").corrections  # 3 تصحيحات
analyze_emotions("هذا نجاح رائع وممتاز").dominant_emotion     # 'joy'
analyze_style("كي ننجز لذا نبني وبالتالي نستمر").label         # 'formal'
analyze_complexity("وبالرغم من الصعوبات، استطاعت المؤسسات تحقيق أهدافها").avg_word_length  # 6.285714285714286
analyze_figurative("شجاع كالأسد، والجبال ثابتة والرمال تزول").label  # 'moderate'
analyze_wordplay("العلم يبني صاحبه، والعمل يرفع صاحبه").label  # 'moderate'
analyze_rhythm("مرّت السنون ورد. ثم جاءت الأخبار وسرد. ولم يبقَ إلا الفرد.").label  # 'semi_rhythmic'
analyze_rquestions("أليس الوقت قد حان؟ ألم نقل لكم؟ هل تدري؟").inversion_questions  # 1
analyze_contrast("العلم نور والجهل ظلام").unique_pairs        # 2
analyze_anaphora("جاء الرجل. هو يمشي بسرعة. كتابه مفيد.").label  # 'moderate'
analyze_root_density("كتب الطالب دروسه وكتب واجبه").unique_roots  # 3
analyze_fillers("يعني الموضوع ده يعني حلو يعني").filler_count  # 3
analyze_loanwords("استخدمت الـlaptop في المكتب ودخلت على الinternet").latin_count  # 2
analyze_numeric("ارتفع السعر 20% إلى 50 ريال").currency_count  # 1
analyze_quotations("قال المدير: «سنحقق النمو المستهدف هذا العام»").label  # 'quoted'
analyze_dates("اجتماع يوم 1447/04/15 هـ").years               # [1447]
analyze_coherence("المجتمع الذي يحترم العلم يتقدم. والعلم أساس كل تطور حقيقي.").label  # 'fragmented'
analyze_batch(["نص أول قصير", "نص ثانٍ قصير"]).texts_count     # 2
```

التوثيق الكامل لكل محرّك: [مجموعة التحليل](analysis.md). المقابل في سطر
الأوامر: [مرجع CLI](cli.md).

---

## تصدير JSON والتكامل

كل نتيجة توفّر `to_dict()` و`to_json(indent=2, ensure_ascii=False)`، لذلك
تُدرَج مخرجات الدوال الفورية مباشرة في السجلات أو استجابات HTTP أو إطارات
pandas:

```python
import json
import aranorm.analysis as A

payload = json.loads(A.analyze_readability("ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.").to_json())
payload["readability_label"]     # 'easy'
```

واربطها بخط التطبيع — طبّع أولاً ثم حلّل، أو قارن أحدهما بالآخر:

```python
import aranorm
from aranorm.analysis import TextDiffReport

pipeline = aranorm.ArabicNormalizationPipeline.from_preset("standard")
result = pipeline.process("الســـلامُ عليكم")
report = TextDiffReport.from_normalization("السلام عليكم", result)
report.is_identical     # True
```

متوافق مع Python 3.9+، بلا اعتماديات، مخرجات حتمية — النص نفسه يعيد الأرقام
نفسها دائماً.
