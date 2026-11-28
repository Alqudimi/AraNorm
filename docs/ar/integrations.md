# التكاملات والنماذج الاختيارية لتعلم الآلة — الدليل الكامل

> **النسخة الإنجليزية:** [Integrations & Optional ML Models — The Complete Guide](../integrations.md)

**AraNorm v1.15.1** · نواة بصفر تبعيات إلزامية · كل تكامل اختياري التفعيل

تعمل نواة AraNorm — خط المعالجة (pipeline)، وأكثر من 40 معالجاً، ومحرك كلمات الوقف (stop words)، وأكثر من 45 محللاً، وواجهة سطر الأوامر (CLI)، وخادم HTTP — على **مكتبة Python القياسية وحدها** (`dependencies = []` في `pyproject.toml`). لا تُستورد مكتبات الطرف الثالث أبداً وقتَ تحميل الحزمة. يعيش كل تكامل (integration) خلف مُكيِّف (adapter) رقيقٍ كسول (lazy) لا يلمس استيراد الطرف الثالث إلا **في اللحظة التي تستخدمه فيها فعلاً**. ثلاث نتائج عملية:

1. **`import aranorm` لا يفشل أبداً** بسبب حزمة اختيارية مفقودة، ولا تدفع عمليات البدء البارد كلفة pandas أو torch أو spaCy أبداً.
2. **لا شيء يتدهور بصمت.** اطلب قدرةً مكتبتها مفقودة وسيطلق AraNorm استثناءً واحداً بعينه — `IntegrationUnavailableError` — تسمّي رسالته أمر `pip` المطلوب تشغيله بالضبط.
3. **الخلط آمن.** أطلق مساراً برمجياً واحداً على المحرك الاستدلالي (heuristic) الخالي من التبعيات وآخر يترقّى إلى نموذج عصبي متى صادف وجود الملحق (extra) `[ml]` مثبتاً (انظر [§9](#9-معالجة-الأخطاء-وصفة-قابلة-لإعادة-الاستخدام)).

يغطي هذا الدليل التكاملات الخمس مع المكتبات (scikit-learn وpandas وspaCy وNLTK وHuggingFace `datasets`)، والنماذج العصبية (الملحق `[ml]`)، وتكامل CAMeL Tools (الملحق `[camel]`)، ونظام إضافات (plugin) المعالجات، ونمط معالجة الأخطاء الذي يربط ذلك كله معاً. الشرح بالعربية، وجميع بيانات الأمثلة عربية حقيقية، والتُقطت تعليقات المخرجات بتشغيل كل مثال على AraNorm 1.15.1.

---

## جدول المحتويات

1. [جدول القرار السريع](#1-جدول-القرار-السريع)
2. [scikit-learn — المتجهمات وخطوط تعلم الآلة](#2-scikit-learn--المتجهمات-وخطوط-تعلم-الآلة)
3. [pandas — إطارات البيانات على نطاق واسع](#3-pandas--إطارات-البيانات-على-نطاق-واسع)
4. [spaCy — كلمات الوقف داخل كائن Language](#4-spacy--كلمات-الوقف-داخل-كائن-language)
5. [NLTK — القوائم والدمج والتشغيل البيني مع المجموعات النصية](#5-nltk--القوائم-والدمج-والتشغيل-البيني-مع-المجموعات-النصية)
6. [HuggingFace `datasets` — تطبيع المجموعات النصية الكبيرة](#6-huggingface-datasets--تطبيع-المجموعات-النصية-الكبيرة)
7. [النماذج العصبية مع الملحق `[ml]`](#7-النماذج-العصبية-مع-الملحق-ml)
8. [CAMeL Tools مع الملحق `[camel]`](#8-camel-tools-مع-الملحق-camel)
9. [معالجة الأخطاء: وصفة قابلة لإعادة الاستخدام](#9-معالجة-الأخطاء-وصفة-قابلة-لإعادة-الاستخدام)
10. [نظام الإضافات — معالجات مخصصة](#10-نظام-الإضافات--معالجات-مخصصة)
11. [الخلاصة والروابط](#11-الخلاصة-والروابط)

### ملحقات التثبيت بنظرة سريعة

| الملحق | الأمر | ما تحصل عليه |
|---|---|---|
| *(بلا)* | `pip install aranorm` | النواة الكاملة: خطوط المعالجة، كلمات الوقف، المحللات، CLI، الخادم |
| `camel` | `pip install "aranorm[camel]"` | `camel-tools>=1.5.0` — تحديد لهجة قائم على نموذج (مجموعة MADAR النصية، دقة >90%) |
| `ml` | `pip install "aranorm[ml]"` | `transformers>=4.30.0` و`torch>=2.0.0` و`sentencepiece>=0.1.99` — تطبيع عصبي CODA/MSA |
| `full` | `pip install "aranorm[full]"` | كل ما سبق إضافةً إلى `pyarabic` و`tnkeeh` و`tahdheeb` و`emoji` و`regex` و`tqdm` |

تكاملات المكتبات (pandas وscikit-learn وspaCy وNLTK و`datasets`) لا تُضمَّن في أي ملحق — ثبِّت المكتبة نفسها وستلتقطها مُكيِّفات AraNorm.

---

## 1. جدول القرار السريع

| حالتك | ماذا تفعل |
|---|---|
| "أبني نموذج TF-IDF / BoW" | [`SklearnStopWordsAdapter.to_sklearn_list()`](#2-scikit-learn--المتجهمات-وخطوط-تعلم-الآلة) → `TfidfVectorizer(stop_words=...)` |
| "نصوصي في إطار بيانات (DataFrame)" | [`PandasNormalizer.normalize_dataframe()`](#3-pandas--إطارات-البيانات-على-نطاق-واسع)؛ أضف [`expand_results()`](#3-pandas--إطارات-البيانات-على-نطاق-واسع) لعمودَي اللهجة والثقة |
| "لديّ خط معالجة spaCy جاهز" | [`SpacyStopWordsAdapter.enrich_spacy(nlp)`](#4-spacy--كلمات-الوقف-داخل-كائن-language) — يعدِّل كائن `Language` في مكانه |
| "أقطِّع النصوص بـ NLTK" | [`NLTKStopWordsAdapter.filter_tokens()`](#5-nltk--القوائم-والدمج-والتشغيل-البيني-مع-المجموعات-النصية) — يعمل *دون* تثبيت NLTK |
| "أريد دمج كلمات وقف AraNorm مع NLTK" | [`merge_with_nltk()`](#5-nltk--القوائم-والدمج-والتشغيل-البيني-مع-المجموعات-النصية) (يحتاج `nltk.download('stopwords')` مرة واحدة) |
| "مجموعتي النصية (corpus) هي `Dataset` / `DatasetDict` من HF" | [`HuggingFaceNormalizer.normalize_dataset()`](#6-huggingface-datasets--تطبيع-المجموعات-النصية-الكبيرة) — `map` بالدفعات |
| "القواعد كافية للتحويل من اللهجة إلى الفصحى" | [`DialectNormalizer("msa")`](#8-camel-tools-مع-الملحق-camel) — بلا تبعيات، حتمي |
| "أحتاج إعادة كتابة لهجة→MSA/CODA بجودة النشر" | `pip install "aranorm[ml]"` → [`MSAModel` / `CODAModel`](#7-النماذج-العصبية-مع-الملحق-ml) |
| "أحتاج دقة تحديد لهجة تفوق 90%" | `pip install "aranorm[camel]"` → [`DialectIDModel`](#8-camel-tools-مع-الملحق-camel) أو `DialectIdentifier(use_camel_tools=True)` |
| "أريد خطوة تنظيف خاصة بي في خطوط المعالجة" | [سجِّل `Processor` مخصصاً](#10-نظام-الإضافات--معالجات-مخصصة) |
| "يجب أن يعمل تطبيقي مع الملحقات أو بدونها" | [وصفة `IntegrationUnavailableError`](#9-معالجة-الأخطاء-وصفة-قابلة-لإعادة-الاستخدام) |

---

## 2. scikit-learn — المتجهمات وخطوط تعلم الآلة

**يتطلب:** `pip install scikit-learn` (للمُتجهِم (vectorizer) نفسه — أما المُكيِّف فلا يحتاج شيئاً سوى AraNorm).

### 2.1 كلمات الوقف لـ `TfidfVectorizer` / `CountVectorizer`

يحوِّل `SklearnStopWordsAdapter` أي نطاق (scope) من نطاقات كلمات الوقف في AraNorm إلى الحاوية التي يتوقعها scikit-learn. وهو لا يستورد scikit-learn أبداً، لذا يصلح أيضاً للمشاريع التي تكتفي *بتصدير* كلمات الوقف لمهمة sklearn تعمل في مكان آخر.

```python
from aranorm.integrations import SklearnStopWordsAdapter

adapter = SklearnStopWordsAdapter()               # optional: pass a StopWordsRegistry()
stop_words = adapter.to_sklearn_list("universal") # sorted list — pass this to vectorizers
probe_set  = adapter.to_sklearn_set("universal")  # frozenset — O(1) membership in your code
```

> **أيُّ دالة تُمرَّر إلى `stop_words=`؟** استخدم `to_sklearn_list()`. تتحقق إصدارات scikit-learn الحديثة من أن `stop_words` **قائمة (list)** (أو `"english"`/`None`) وترفض الحاويات الأخرى، بينما كانت الإصدارات الأقدم تقبل أي كائن شبيه بالمجموعة — والقائمة المرتبة مقبولة في كل مكان. احتفظ بـ `to_sklearn_set()` لعمليات البحث الخاصة بك.

تقبل الدالتان النطاقات القياسية — `universal` (2,449 كلمة في v1.15.1)، و`msa` (715)، و`filler` (98)، و`social` (58)، و`arabizi` (22)، و`internet` (131)، و`numbers` (10):

```python
from sklearn.feature_extraction.text import TfidfVectorizer

vec = TfidfVectorizer(stop_words=adapter.to_sklearn_list("universal"), ngram_range=(1, 2))
X = vec.fit_transform(["أنا أحب القراءة كثيراً", "الخدمة كانت سيئة للغاية"])
```

### 2.2 خط معالجة كامل: التطبيع ثم التجهيم ثم التصنيف

التخطيط الإنتاجي الموصى به: يحدث التطبيع *داخل* `Pipeline` الخاصة بـ sklearn عبر `FunctionTransformer`، بحيث لا يمكن للتدريب والاستدلال أن يتباعدا أبداً، ويقيس التحقق المتقاطع (cross-validation) النظامَ الحقيقي.

```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer

from aranorm import ArabicNormalizationPipeline, PipelineConfig
from aranorm.integrations import SklearnStopWordsAdapter

normalizer = ArabicNormalizationPipeline(PipelineConfig())   # one shared instance

def normalize_series(texts):
    """Normalize a batch of raw Arabic strings for scikit-learn."""
    return [r.normalized_text for r in normalizer.process_batch(list(texts))]

stop_words = SklearnStopWordsAdapter().to_sklearn_list("universal")

clf = Pipeline([
    ("normalize", FunctionTransformer(normalize_series, validate=False)),
    ("tfidf",     TfidfVectorizer(stop_words=stop_words, ngram_range=(1, 2))),
    ("clf",       LogisticRegression(max_iter=1000)),
])

texts = [
    "هذا المنتج رائع جداً وأنا سعيد به", "الخدمة كانت سيئة للغاية ولن أعود",
    "أحب هذا المطعم كثيراً والطعام لذيذ", "التجربة كانت مملة ولا أنصح بها",
]
labels = [1, 0, 1, 0]

clf.fit(texts, labels)
print(clf.predict(["المنتج جيد جداً وسأشتريه مرة أخرى", "خدمة سيئة جداً"]))
# → [1 0]
```

ملاحظتان عمليتان: استخدم **دالة مسماة** (كما في الأعلى) بدلاً من `lambda` إن كنت تنوي حفظ خط المعالجة المدرَّب عبر `joblib` بين العمليات؛ ولنصوص وسائل التواصل بدِّل إلى `PipelineConfig(preset="social_media")` وأسقِط النطاقات الصاخبة ككلمات وقف (`"social"` و`"internet"` و`"arabizi"`).

---

## 3. pandas — إطارات البيانات على نطاق واسع

**يتطلب:** `pip install pandas`. يتحقق المُنشئ (constructor) فوراً ويطلق `IntegrationUnavailableError("pandas is not installed. Run: pip install pandas")` عند غيابه — فتكتشف المشكلة وقت الإنشاء لا في منتصف الدفعة.

يغلِّف `PandasNormalizer(pipeline=None, n_workers=1)` خطَّ معالجة `ArabicNormalizationPipeline` (يُنشأ خط `standard` افتراضي عند حذف الوسيطة؛ وتُمرَّر `n_workers` إلى `process_batch` لمعالجة الصفوف بالتوازي) ويكشف أربع عمليات:

| الدالة | ما تعيده | ماذا تفعل |
|---|---|---|
| `normalize_column(series)` | `pd.Series` | سلاسل نصية مطبَّعة؛ `NaN` → `""` |
| `normalize_dataframe(df, column, output_column=None)` | `pd.DataFrame` | نسخة من `df` زائد عمود `"{column}_normalized"` |
| `expand_results(series, fields=None)` | `pd.DataFrame` | عمود واحد لكل حقل من حقول `NormalizationResult` |
| `apply_stop_words(series, stop_words_field="stop_words_removed")` | `pd.Series` | نص بعد إزالة كلمات الوقف (يحتاج خط معالجة مفعَّل الكلمات الوقفية) |

### 3.1 سير عمل واقعي مع إطار البيانات

```python
import pandas as pd

from aranorm import ArabicNormalizationPipeline, PipelineConfig, StopWordsConfig
from aranorm.integrations import PandasNormalizer

df = pd.DataFrame({
    "tweet": [
        "أنا أحب القراءة كثيراً 😍",        # MSA, clean
        "شلونك اليوم؟ شخبارك",              # Gulf dialect
        None,                               # missing value
        "EL 7amdulillah 3la kol 7al",      # Arabizi (Latin script)
    ],
    "likes": [120, 45, 3, 87],
})

# A) One normalized column, added to a copy of df
normalizer = PandasNormalizer()                     # default standard pipeline
df = normalizer.normalize_dataframe(df, "tweet")
print(df["tweet_normalized"].tolist())
# ['انا احب القراءة كثيرا 😍', 'شلونك اليوم? شخبارك', '', 'EL 7amdulillah 3la kol 7al']
# B) Full result fields: dialect, confidence, applied steps
details = normalizer.expand_results(df["tweet"])
print(details[["dialect", "dialect_confidence"]].to_dict("records"))
# [{'dialect': 'MSA', 'dialect_confidence': 0.4},
#  {'dialect': 'GLF', 'dialect_confidence': 0.66},
#  {'dialect': 'UNK', 'dialect_confidence': 0.0},
#  {'dialect': 'UNK', 'dialect_confidence': 0.0}]
```

يستخدم `expand_results` افتراضياً الحقول `normalized_text` و`dialect` و`dialect_confidence` و`applied_steps`؛ مرِّر أي مجموعة جزئية من أسماء حقول `NormalizationResult` عبر `fields=[...]` (مثل `fields=["normalized_text", "processing_time_ms", "stop_words_found"]`).

### 3.2 إحصاءات اللهجات فوق الأعمدة الموسَّعة

لأن `expand_results` يعيد أعمدة عادية، يصبح التحليل اللاحق مجرد pandas عادي:

```python
df = pd.concat([df, details], axis=1)
print(df["dialect"].value_counts())                       # dialect distribution
print(df.groupby("dialect")["dialect_confidence"].mean()) # confidence per dialect

# Rows the pipeline was least certain about — a ready-made manual-review queue:
print(df.nsmallest(10, "dialect_confidence")[["tweet", "dialect"]])
```

### 3.3 إزالة كلمات الوقف من متتالية (Series)

يتطلب `apply_stop_words` خط معالجة مبنيّاً بـ `StopWordsConfig` — فهو يكشف مخرجات كلمات الوقف التي أنتجها خط المعالجة أصلاً. وتحدد الوسيطة `stop_words_field` المخرَج المطلوب: `"stop_words_removed"` (الافتراضي) للنص بعد الإزالة، أو `"processed_text"` للنص المعالَج بالكامل في مرحلة كلمات الوقف.

```python
cfg = PipelineConfig(stop_words_config=StopWordsConfig(mode="remove"))
stop_normalizer = PandasNormalizer(pipeline=ArabicNormalizationPipeline(cfg))

clean = stop_normalizer.apply_stop_words(pd.Series(["أنا أحب القراءة كثيراً", "شلونك اليوم؟"]))
print(clean.tolist())
# ['القراءة', 'شلونك اليوم?']      # function words أنا/أحب dropped
```

أبقِ القيمة الافتراضية `n_workers=1` للتشغيلات الحتمية؛ وارفعها للأعمدة التي تبلغ عشرات آلاف الصفوف فأكثر.

---

## 4. spaCy — كلمات الوقف داخل كائن Language

**يتطلب:** `pip install spacy`. يضم `SpacyStopWordsAdapter` دالتين:

- `to_spacy_set(scope="universal")` — كلمات وقف AraNorm كمجموعة `set` عادية (2,449 كلمة للنطاق `universal`).
- `enrich_spacy(nlp, scope="universal")` — **يعدِّل كائن `Language` محمَّلاً من spaCy في مكانه**: يوحِّد كلمات النطاق داخل `nlp.Defaults.stop_words` ويضبط `nlp.vocab[word].is_stop = True` للكلمات الموجودة أصلاً في المفردات. ويعيد كائن `nlp` نفسه حتى يمكن تسلسل الاستدعاءات عليه.

إذا غاب spaCy، أو لم يكن الكائن الذي مررته كائن `Language` من spaCy، أطلق `enrich_spacy` استثناء `IntegrationUnavailableError` برسالة واضحة.

### 4.1 خط معالجة `ar` فارغ مع كلمات وقف AraNorm

إعداد عربي شائع — خط معالجة مقطِّع (tokenizer) فارغ (دون نموذج إحصائي ثقيل) مُثرى بكلمات وقف واعية باللهجات:

```python
import spacy
from aranorm.integrations import SpacyStopWordsAdapter

nlp = spacy.blank("ar")                                # tokenizer-only Arabic pipeline
nlp = SpacyStopWordsAdapter().enrich_spacy(nlp, scope="universal")   # in place

doc = nlp("أنا سعيد اليوم بالنجاح")
print([(token.text, token.is_stop) for token in doc])
# [('أنا', True), ('سعيد', False), ('اليوم', True), ('بالنجاح', False)]
print([token.text for token in doc if not token.is_stop])
# ['سعيد', 'بالنجاح']
```

### 4.2 التطبيع *قبل* spaCy

يتولى `enrich_spacy` كلمات الوقف؛ ولتطبيع الإملاء أيضاً (تنويعات الألف، والتشكيل، والتطويل…) قبل أن يرى spaCy النص، شغِّل خط معالجة AraNorm أولاً:

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig

pipeline = ArabicNormalizationPipeline(PipelineConfig())
for text in ["إِنَّ اللّٰهَ غَفُورٌ رَحِيمٌ", "شـكراً جزيلاً 🌸"]:
    doc = nlp(pipeline.process(text).normalized_text)   # clean, canonical text
    print([t.text for t in doc if not t.is_stop])
```

هذا الفصل — **AraNorm يملك التطبيع وspaCy يملك التقطيع** — يجنِّب ترقيع دواخل spaCy بمكونات مخصصة ويُبقي المكتبتين قابلتين للترقية كلٍّ منهما على حدة.

---

## 5. NLTK — القوائم والدمج والتشغيل البيني مع المجموعات النصية

`NLTKStopWordsAdapter` هو أغنى المُكيِّفات بالدوال لأن سير عمل NLTK يتباين كثيراً:

| الدالة | هل يلزم NLTK؟ | ما تعيده |
|---|---|---|
| `to_nltk_list(scope="universal")` | لا | `List[str]` مرتبة |
| `to_frozenset(scope)` | لا | `FrozenSet[str]` لاختبارات انتماء بزمن O(1) |
| `filter_tokens(tokens, scope="universal")` | **لا** | الرموز بعد إزالة كلمات الوقف مع حفظ الترتيب |
| `merge_with_nltk(scope)` | **نعم** + المجموعة النصية | اتحاد مرتب لكلمات وقف AraNorm وكلمات NLTK العربية |
| `register_with_nltk(scope)` | **نعم** + المجموعة النصية | الاتحاد نفسه محفوظاً في الذاكرة المؤقتة على المُكيِّف |

النطاقات الصحيحة هي `universal` و`msa` و`filler` و`social` و`arabizi` و`internet` و`numbers`.

### 5.1 ترشيح رموز مستقل (دون الحاجة إلى NLTK)

صُمِّم `filter_tokens` خالياً من التبعيات عن قصد — فهو يقبل الرموز من *أي* مقطِّع (`word_tokenize` من NLTK، أو مقطِّع AraNorm نفسه، أو `str.split()` عادية):

```python
from aranorm.integrations import NLTKStopWordsAdapter

adapter = NLTKStopWordsAdapter()
print(adapter.filter_tokens(["أنا", "سعيد", "جداً", "اليوم"]))
# ['سعيد']

# Dialectal / social scopes work exactly the same way:
print(adapter.filter_tokens(["يعني", "خلاص", "المشروع", "تقدم"], scope="filler"))
# ['المشروع', 'تقدم']
```

### 5.2 الدمج مع قائمة كلمات الوقف العربية في NLTK

يعيد `merge_with_nltk` الاتحاد المرتب للنطاق المختار من AraNorm مع `nltk.corpus.stopwords.words("arabic")`. جهِّز المجموعة النصية مرة واحدة لكل جهاز:

```python
import nltk
nltk.download("stopwords")        # one-time; both NLTK and this corpus are required

from aranorm.integrations import NLTKStopWordsAdapter

adapter = NLTKStopWordsAdapter()
merged = adapter.merge_with_nltk("universal")
print(len(merged))
# 2696      # AraNorm's 2,449 universal words ∪ NLTK's Arabic list

stop_set = set(merged)                                        # use anywhere a custom
content_words = [t for t in tokens if t not in stop_set]      # collection fits
```

تستدعي `register_with_nltk(scope)` الدالةَ `merge_with_nltk` وتحفظ النتيجة في الذاكرة المؤقتة على المُكيِّف (`adapter._registered_words`) بحيث تعيد عمليات البحث المتكررة استخدام قائمة موحَّدة واحدة. ولأن قارئ المجموعات النصية في NLTK لا يقدِّم واجهة مدعومة لحقن الكلمات وقت التشغيل، يعيد المُكيِّف القائمة المدمجة عمداً بدلاً من ترقيع دواخل NLTK — مرِّرها إلى أي دالة NLTK تقبل مجموعة كلمات وقف مخصصة. وإذا لم يكن NLTK مثبتاً، أطلقت الدالتان `IntegrationUnavailableError("NLTK is not installed. Run: pip install nltk")`.

---

## 6. HuggingFace `datasets` — تطبيع المجموعات النصية الكبيرة

**يتطلب:** `pip install datasets`. وكما مع pandas، يتحقق المُنشئ من التوفر مقدماً. يركب `HuggingFaceNormalizer(pipeline=None, batch_size=512, num_proc=None)` على `Dataset.map()` الأصلية في `datasets` — فتحصل مجاناً على ذاكرة مؤقتة مدعومة بـ Arrow، وأشرطة تقدم، وتعدد عمليات:

```python
from datasets import Dataset
from aranorm.integrations import HuggingFaceNormalizer

ds = Dataset.from_dict({
    "text": ["هذا المنتج رائع جداً 😍", "شلونك اليوم؟ ما أحوالك", "وصلنا متأخرين بسبب الزحمة"],
    "label": [1, 0, 1],
})

norm = HuggingFaceNormalizer()                       # batch_size=512 by default
ds = norm.normalize_dataset(ds, text_column="text")  # adds "text_normalized"
print(ds.column_names)
# ['text', 'label', 'text_normalized']
```

المعاملات الرئيسية لـ `normalize_dataset(dataset, text_column="text", output_column=None, remove_original=False)`:

- `text_column` — العمود المراد تطبيعه (الافتراضي `"text"`)؛ `output_column` — مكان هبوط النتائج، وافتراضه `f"{text_column}_normalized"`.
- `remove_original=True` — إسقاط العمود الأصلي بعد التطبيع (يخفض التخزين إلى النصف عند تجهيز مجموعة تدريب نهائية).
- **دعم `DatasetDict`** — تمرير `DatasetDict` (مثلاً مباشرةً من `load_dataset(...)`) يطبِّق التطبيع على كل تقسيم (split).

### 6.1 وصفة المجموعات الكبيرة مع عمال متوازيين

```python
from datasets import load_dataset
from aranorm.integrations import HuggingFaceNormalizer

corpus = load_dataset("arabic_speech_corpus", split="train")   # your dataset

norm = HuggingFaceNormalizer(batch_size=1024, num_proc=8)  # forwarded to dataset.map
normalized = norm.normalize_dataset(corpus, text_column="text", remove_original=False)
```

يذهب `num_proc` مباشرةً إلى `dataset.map()`، لذا تنطبق التحفظات المعتادة (التخليل (pickling) لدالة map، وذاكرة كل عامل، وإبطال بصمة الذاكرة المؤقتة).

### 6.2 توسيع حقول النتائج إلى أعمدة

يضيف `expand_dataset(dataset, text_column="text", fields=None)` عموداً واحداً لكل حقل مطلوب من حقول `NormalizationResult` — وهو مفيد للتدريب الطبقي حسب اللهجة أو لترشيح المجموعة النصية. والافتراضات هي `normalized_text` و`dialect` و`dialect_confidence`؛ مرِّر أي أسماء حقول عبر `fields=[...]`.

```python
ds = norm.expand_dataset(ds, text_column="text")
print(ds.column_names)
# ['text', 'label', 'text_normalized', 'normalized_text', 'dialect', 'dialect_confidence']

msa = ds.filter(lambda ex: ex["dialect"] == "MSA" and ex["dialect_confidence"] >= 0.8)
```

---

## 7. النماذج العصبية مع الملحق `[ml]`

**يتطلب:** `pip install "aranorm[ml]"` (`transformers>=4.30.0` و`torch>=2.0.0` و`sentencepiece>=0.1.99`).

حين لا يكفي التطبيع القائم على القواعد للهجات — تبديل لغوي (code-switching) كثيف، وإملاءات غير قياسية، وإعادة كتابة جمل كاملة — يغلِّف AraNorm نماذج Seq2Seq من Hugging Face خلف واجهتين زائد أساس واحد مشترك:

| الصنف | الهدف | مثال معرف نموذج | الدوال الرئيسية |
|---|---|---|---|
| `TransformersSeq2SeqModel` | أساس عام | أي Seq2Seq (مثل `Helsinki-NLP/opus-mt-ar-en`) | `predict`، `predict_batch`، `is_loaded`، `unload` |
| `CODAModel` | من اللهجة إلى إملاء CODA | يقدِّمه المستخدم، مثل `CAMeL-Lab/arabart` | `normalize`، `normalize_batch` |
| `MSAModel` | من اللهجة إلى MSA | مثل `Helsinki-NLP/opus-mt-ar-ar` | `normalize`، `normalize_batch` |

تشترك الثلاثة في عقد التحميل الكسول (lazy loading) نفسه:

- **لا شيء يُنزَّل وقت الإنشاء.** يُجلب النموذج والمقطِّع (عبر `AutoModelForSeq2SeqLM` + `AutoTokenizer`) عند *أول* استدعاء `predict`/`normalize`؛ فبناء الكائن رخيص دائماً وآمن دون اتصال. **لذلك يتطلب الاستخدام الأول اتصالاً بالشبكة للوصول إلى Hugging Face Hub.**
- **`predict_batch` مرور أمامي واحد مبطَّن** — تُجمَّع المدخلات في دفعة (batch) وتُبطَّن معاً وتُقتطع عند `max_length=512` رمزاً، وهو أسرع بكثير من تكرار `predict` في حلقة. وقوائم المدخلات الفارغة تعيد `[]` دون تحميل أي شيء.
- **`device`** يقبل سلاسل أجهزة torch القياسية (`"cpu"`، `"cuda:0"`)؛ وعند حذفه يبقى النموذج على جهازه الافتراضي. و**`max_new_tokens`** (الافتراضي 128) يسقِّف طول التوليد لكل مدخل. و**`is_loaded()`** يخبرك إن كانت الأوزان مقيمة، و**`unload()`** يحررها لتتمكن من تحرير ذاكرة GPU بين المراحل.
- إذا غاب `transformers`، أطلق أيُّ محاولة تنبؤ `IntegrationUnavailableError` تشير إلى `pip install aranorm[ml]`؛ وأعطال تحميل النموذج/التوليد تطلق `NormalizationError` مع اسم النموذج.

### 7.1 من العربية اللهجية إلى الفصحى MSA

```python
# pip install "aranorm[ml]"
import torch
from aranorm.models import MSAModel

device = "cuda:0" if torch.cuda.is_available() else "cpu"
model = MSAModel("Helsinki-NLP/opus-mt-ar-ar", device=device, max_new_tokens=128)

# First call downloads the model from the Hugging Face Hub (network required):
print(model.normalize("شلونك؟"))
# → 'كيف حالك؟'          (illustrative; output depends on the chosen model)

# Batch mode — one padded forward pass for all inputs:
msa_batch = model.normalize_batch(["شلونك اليوم؟", "إزاي بقى كده؟", "شو بتعمل هلق؟"])
model.is_loaded()   # True — weights cached on the instance
model.unload()      # release memory when done
```

### 7.2 تطبيع CODA

يحافظ CODA (الإملاء التقليدي للعربية اللهجية — Conventional Orthography for Dialectal Arabic) على *اللهجة* لكنه يكتبها بشكل متسق — وهو الهدف القياسي للمجموعات النصية اللهجية. ولأن نموذج CODA المناسب مرتبط بالمجال ويتغير مع الوقت، يأتي `CODAModel` **بلا معرف افتراضي**: أنت تمرر معرف نموذج Hugging Face الذي تختاره (عائلة `arabart` من CAMeL-Lab نقطة بداية شائعة).

```python
# pip install "aranorm[ml]"
from aranorm.models import CODAModel

model = CODAModel("CAMeL-Lab/arabart")   # your chosen Seq2Seq CODA model

# The dialect stays dialectal — only the orthography becomes consistent:
print(model.normalize("شلونك وايد مبسوط"))   # model-dependent CODA spelling
coda_corpus = model.normalize_batch(["شلونك", "خوش حيل", "زين زين"])
```

### 7.3 القائم على القواعد مقابل العصبي: اختيار الطبقة المناسبة

| | القائم على القواعد (النواة) | العصبي (الملحق `[ml]`) |
|---|---|---|
| **السرعة** | ميكروثوانٍ لكل نص؛ ~100k+ نص/دقيقة في الدفعات | يعتمد على العتاد؛ يوصى بقوة بـ GPU للمجموعات النصية |
| **الجودة** | حتمي، إعادة كتابة متحفظة على مستوى الكلمة | إعادة كتابة طليقة على مستوى الجملة |
| **العمل دون اتصال** | يعمل دون اتصال بالكامل | الاستخدام الأول ينزِّل من HF Hub |
| **التبعيات** | لا شيء | `transformers`، `torch`، `sentencepiece` |
| **الحتمية** | مخرجات متطابقة في كل تشغيلة | تعتمد على النموذج (إعدادات فك الترميز) |
| **الأفضل لـ** | ETL، وفهرسة البحث، واستخراج الميزات، والخدمات الحساسة لزمن الاستجابة (latency) | تجهيز المجموعات النصية، ومجموعات بيانات القياس المعياري (benchmark)، وإعادة الكتابة الحساسة للجودة |

مزيج عملي: شغِّل `DialectNormalizer` القائم على القواعد في كل مكان افتراضياً، واحتفظ بالنماذج العصبية للمجموعة الفرعية التي يحددها نظامك ذاتَ ثقة منخفضة (انظر عمود `dialect_confidence` في §3.2).

---

## 8. CAMeL Tools مع الملحق `[camel]`

**يتطلب:** `pip install "aranorm[camel]"` (`camel-tools>=1.5.0`). يدمج AraNorm أدوات CAMeL Tools في موضعين: الغلاف المستقل `DialectIDModel`، ومرحلة `DialectIdentifier`.

### 8.1 `DialectIDModel` — التنبؤ باللهجة القائم على نموذج

يغلِّف `DialectIDModel(supported_dialects=None)` بشكل كسول `camel_tools.dialectid.DialectIdentifier.pretrained()` — يُحمَّل النموذج عند أول `predict` لا عند الإنشاء:

```python
# pip install "aranorm[camel]"
from aranorm.models import DialectIDModel

did = DialectIDModel(supported_dialects=["EGY", "GLF", "LEV"])

label, confidence = did.predict("شلونك اليوم؟ شخبارك")
print(label, confidence)          # e.g. 'GLF' 0.93 (model output)
```

العقد السلوكي:

- يعيد صفّاً `(label, confidence)` بوسوم بأحرف كبيرة (`"GLF"`، `"EGY"`، `"MSA"`، …). وإذا مرِّرت `supported_dialects` ولم يكن الوسم المتنبأ به **بينها**، يعيد النموذج `("UNK", 0.0)` بدلاً من وسم خارج المجال — وهو مثالي لتوجيه اللهجات التي تدعمها معالجاتك اللاحقة وحدها.
- بدون `camel_tools` يطلق الاستدعاء `predict` استثناء `IntegrationUnavailableError` مقترحاً `pip install aranorm[camel]`؛ وتظهر الأعطال داخل CAMeL Tools كـ `DialectDetectionError`.

### 8.2 مرحلة `DialectIdentifier`: الاستدلال مقابل النموذج

تغذي المرحلةُ (من `aranorm.stages.dialect_id`) وسمَ اللهجة المدمج في خط المعالجة، وتدعم **المحركين خلف واجهة واحدة**:

```python
from aranorm.stages.dialect_id import DialectIdentifier

# A) Heuristic engine — default, dependency-free
#    (10 labels: EGY GLF LEV IRQ NOR TUN MSA YEM SDN MTN)
heuristic = DialectIdentifier()

# B) Model engine — CAMeL Tools, >90% accuracy on the MADAR corpus
model_based = DialectIdentifier(use_camel_tools=True)

# Both return the same DialectIdentification dataclass:
result = heuristic.identify("شلونك اليوم؟ شخبارك")
print(result.dialect_label, round(result.confidence_score, 2), result.is_msa)
# GLF 0.87 False
print(result.dialect)            # backward-compatible alias → 'GLF'
print(heuristic.identify("إزاي كده يا باشا").dialect_label)    # EGY
print(heuristic.identify("هذا المنتج جيد").dialect_label)      # MSA
print(heuristic.identify("كيفك اليوم شو بتعمل").dialect_label) # LEV
```

| | الاستدلالي (الافتراضي) | `use_camel_tools=True` |
|---|---|---|
| **التبعيات** | لا شيء | `aranorm[camel]` |
| **الدقة** | متينة على النصوص الاجتماعية الغنية بالوسوم | >90% على مجموعة MADAR النصية |
| **زمن الاستجابة** | شبه مجاني (وسوم معجمية موزونة، مطابقة الرمز الكامل) | استدلال نموذج تعلم آلي |
| **الثقة** | درجة ناعمة (0.40 افتراضياً للفصحى، بسقف 0.95) | معايرة بالنموذج |
| **وضع الفشل** | نص غير عربي/فارغ → `("UNK", 0.0)` | `IntegrationUnavailableError` إذا غاب `[camel]`؛ و`DialectDetectionError` عند فشل النموذج |

يحدّ `supported_dialects` المحركَ الاستدلالي بمجموعة فرعية من الوسوم (مثل `DialectIdentifier(supported_dialects=["EGY", "GLF"])`)، على غرار وسيطة `DialectIDModel`.

### 8.3 `DialectNormalizer` واستراتيجياته

من `aranorm.stages.dialect_norm`، يمرِّر `DialectNormalizer(target, coda_strategy=None, msa_strategy=None)` النصَّ عبر استراتيجية قابلة للتبديل (pluggable) (`target` إما `"coda"` أو `"msa"`؛ وأي قيمة أخرى تطلق `ValueError`):

```python
from aranorm.stages.dialect_norm import (
    DialectNormalizer,
    RuleBasedCODAStrategy,     # dependency-free, bundled replacements
    RuleBasedMSAStrategy,      # dialect_mappings.json, whole-word
    ModelDialectStrategy,      # Transformers Seq2Seq — needs [ml]
)

# Rule-based MSA: dialectal → فصحى
msa = DialectNormalizer("msa")
print(msa.process("شلونك وايد زين اليوم"))
# كيف حالك كثير جيد اليوم

# Rule-based CODA: conservative orthographic repairs only
coda = DialectNormalizer("coda")
print(coda.process("هاذا الشي انشاءالله زين"))
# هذا الشي إن شاء الله زين
```

كيف تعمل الاستراتيجيات القائمة على القواعد — ولماذا هي آمنة:

- **استبدال الكلمة الكاملة فقط.** تطابق المصادرُ حين يحفّها فراغ أبيض أو طرفا السلسلة (`(?<!\S)…(?!\S)`)، فلا يُفسد وسمُ اللهجة كلمةً أطول لمجرد احتوائها عليه أبداً.
- **الترتيب بالأطول أولاً.** يدمج `RuleBasedMSAStrategy` كل جداول اللهجات من `dialect_mappings.json` المضمَّن ويطبق المصادر الأطول قبل الأقصر، ما يمنع حجب السوابق.
- **`RuleBasedCODAStrategy`** يطبق قائمة منقّاة من الإصلاحات غير الملتبسة — استعادة الهمزات المحذوفة (`اكل → أكل`)، وفكّ المختصرات (`انشاءالله → إن شاء الله`) — مع ترك مفردات اللهجة سليمة عن قصد.

حين لا تكفي القواعد، احقن الاستراتيجية العصبية. يتبع `ModelDialectStrategy(model_name, device=None, max_new_tokens=128)` نمط الكسل نفسه في §7 — لا شيء يُنزَّل قبل أول استدعاء `normalize`، وغياب `transformers` يطلق `IntegrationUnavailableError` مقترحاً `pip install aranorm[ml]`. وأي صنف مخصص ينفذ `normalize(text) -> str` يمكن تمريره كـ `coda_strategy` / `msa_strategy` — وهذه نقطة الامتداد الطبيعية للنماذج الداخلية:

```python
# pip install "aranorm[ml]"
neural_msa = DialectNormalizer(
    "msa",
    msa_strategy=ModelDialectStrategy("Helsinki-NLP/opus-mt-ar-ar", device="cuda:0"),
)
print(neural_msa.process("شلونك؟"))
```

---

## 9. معالجة الأخطاء: وصفة قابلة لإعادة الاستخدام

تَصُبّ كل قدرة اختيارية في AraNorm في **استثناء واحد**: `IntegrationUnavailableError` (صنف فرعي من `AraNormError` و`RuntimeError` معاً). تسمّي رسالتُه دائماً التكاملَ المفقود وطريقةَ الإصلاح، ما يجعل التدهور الرشيق (graceful degradation) نمطاً من خمسة أسطر:

```python
from aranorm.exceptions import IntegrationUnavailableError

def normalize_dialectal(text: str) -> str:
    """Best-effort dialect→MSA: neural if available, rules otherwise."""
    try:
        from aranorm.stages.dialect_norm import DialectNormalizer, ModelDialectStrategy
        normalizer = DialectNormalizer("msa", msa_strategy=ModelDialectStrategy("Helsinki-NLP/opus-mt-ar-ar"))
        return normalizer.process(text)
    except IntegrationUnavailableError:
        # [ml] extra not installed — fall back to the dependency-free tier
        from aranorm.stages.dialect_norm import DialectNormalizer
        return DialectNormalizer("msa").process(text)
```

### 9.1 كشف الميزات عند الإقلاع

للخدمات، افحص مرة واحدة عند الإقلاع بدل الالتقاط عند كل طلب. وهذا آمن تحديداً لأن الأغلفة كسولة — الإنشاء لا ينزِّل شيئاً أبداً:

```python
def detect_capabilities() -> dict:
    caps = {}
    for key, module in [("pandas", "pandas"), ("neural", "transformers"), ("camel", "camel_tools")]:
        try:
            __import__(module)
            caps[key] = True
        except ImportError:
            caps[key] = False
    return caps

CAPS = detect_capabilities()
# Route accordingly: CAPS["camel"] → DialectIDModel.predict(...) else → heuristic stage
```

### 9.2 ما ستشاهده فعلاً

رسائل موثقة يطلقها كل تكامل عند غياب مكتبته:

| الاستدعاء | الرسالة (مختصرة) |
|---|---|
| `PandasNormalizer()` | `pandas is not installed. Run: pip install pandas` |
| `HuggingFaceNormalizer()` | ``HuggingFace `datasets` is not installed. Run: pip install datasets`` |
| `MSAModel(...).normalize(...)` | `Transformers is not installed; use 'pip install aranorm[ml]'` |
| `DialectIDModel().predict(...)` | `CAMeL Tools is not installed; use 'pip install aranorm[camel]'` |
| `DialectIdentifier(use_camel_tools=True).identify(...)` | `CAMeL Tools is required for model-based dialect identification; install with: pip install aranorm[camel]` |

يُكمل الصورةَ استثناءان مرتبطان: نموذج *مثبت* لكنه يفشل (معرف نموذج خاطئ، أو تنزيل تالف، أو نفاد ذاكرة أثناء التوليد) يطلق **`NormalizationError`**، وأعطال تحديد الهوية داخل CAMeL Tools تطلق **`DialectDetectionError`** — التقط `IntegrationUnavailableError` لحالة «القدرة مفقودة» ودَع الاستثناءين الآخرين يطفوان كأخطاء حقيقية.

---

## 10. نظام الإضافات — معالجات مخصصة

تُركَّب خطوط معالجة AraNorm من أصناف `Processor`، والسجل (registry) الذي يديرها واجهة برمجية عمومية (`aranorm.ProcessorRegistry`). يحتاج المعالج المخصص شيئين اثنين بالضبط: خاصية صنف `name`، ودالة `process(text, context)`:

```python
from aranorm import Processor, ProcessorContext, ProcessorRegistry

class HonorificCleaner(Processor):
    """Strip honorifics before further processing."""

    name = "honorific_cleaner"

    def process(self, text: str, context: ProcessorContext = None) -> str:
        cleaned = text.replace("حفظه الله", "").strip()
        if context is not None:
            context.record(self.name)   # shows up in applied_steps
        return cleaned

registry = ProcessorRegistry()
registry.register("honorific", HonorificCleaner)

cleaner = registry.get("honorific")()
ctx = ProcessorContext()
print(cleaner.process("الملك عبدالله حفظه الله افتتح المؤتمر", ctx))
# الملك عبدالله  افتتح المؤتمر
print(ctx.applied_steps)                # ['honorific_cleaner']
```

يفرض السجل عقوده بأخطاء واضحة: تسجيل اسم فارغ يطلق `ValueError`، وتسجيل صنف ليس `Processor` يطلق `TypeError`، و`get("unknown")` يطلق `ProcessorNotFoundError` يسرد كل الأسماء المتاحة. ويضيف `ProcessorFactory(registry)` إنشاءً عبر `create(name, **kwargs)`، و`snapshot()` يعيد خريطة الأسماء إلى الأصناف كاملةً.

### 10.1 توزيع المعالجات كإضافات نقاط دخول

يمكن للحزم الخارجية أن تتكامل مع AraNorm تعريفياً عبر مجموعة نقاط الدخول (entry points) **`aranorm.processors`** — دون أي تغيير في AraNorm:

```toml
# pyproject.toml of your plugin package
[project.entry-points."aranorm.processors"]
honorific = "my_aranorm_plugins.honorific:HonorificCleaner"
```

يكتشف المستهلكون الإضافات المثبتة عبر السجل:

```python
report = registry.discover_report("aranorm.processors")   # strict=False default
print(report.to_dict())
# {'group': 'aranorm.processors', 'ok': True, 'discovered': [...], 'failures': []}
```

يرتِّب `discover_report` المرشحين بترتيب حتمي حسب اسم نقطة الدخول وقيمتها، ويتجاهل التكرارات بعد المرشح الأول، و— افتراضياً — **يجمع** كل فشل تحميل في `PluginDiscoveryFailure` (الاسم، والمجموعة، ونوع الخطأ، والرسالة) بدلاً من إطلاقه. لذا فهو مثالي للوحات متابعة التشغيل: `report.ok` يساوي `True` فقط حين تُحمَّل كل إضافة. مرِّر `strict=True` لقلب العقد — أول إضافة معطوبة أو مكررة تطلق الخطأ فوراً، وهو ما تريده في CI. أما `discover(group="aranorm.processors")` الأقدم فيعيد القائمة العادية للأسماء المكتشفة حديثاً بالدلالات نفسها.

---

## 11. الخلاصة والروابط

| القدرة | الاستيراد | يحتاج | يفشل بـ |
|---|---|---|---|
| كلمات وقف sklearn | `aranorm.integrations.SklearnStopWordsAdapter` | لا شيء (مُكيِّف) | — |
| إطارات بيانات pandas | `aranorm.integrations.PandasNormalizer` | `pandas` | `IntegrationUnavailableError` |
| إثراء spaCy | `aranorm.integrations.SpacyStopWordsAdapter` | `spacy` | `IntegrationUnavailableError` |
| دمج NLTK | `aranorm.integrations.NLTKStopWordsAdapter` | `nltk` + المجموعة النصية | `IntegrationUnavailableError` |
| HF datasets | `aranorm.integrations.HuggingFaceNormalizer` | `datasets` | `IntegrationUnavailableError` |
| نماذج CODA/MSA العصبية | `aranorm.models.CODAModel` / `MSAModel` | `aranorm[ml]` | `IntegrationUnavailableError` |
| تحديد اللهجة (نموذج / مرحلة) | `aranorm.models.DialectIDModel` / `aranorm.stages.dialect_id.DialectIdentifier` | لا شيء / `aranorm[camel]` | `IntegrationUnavailableError` / `DialectDetectionError` |
| تطبيع اللهجات | `aranorm.stages.dialect_norm.DialectNormalizer` | لا شيء / `aranorm[ml]` | `IntegrationUnavailableError` |
| سجل الإضافات | `aranorm.ProcessorRegistry` | لا شيء | `ProcessorNotFoundError` / `ValueError` / `TypeError` |

الخيط الناظم: **النواة لا تتطلب أياً من هذا أبداً.** ثبِّت ملحقاً أو مكتبة طرف ثالث فقط حين يستحق القسم المقابل من هذا الدليل كلفته في عبء عملك، ودَع `IntegrationUnavailableError` يكون العقد الذي يُبقي الاختياري اختيارياً حقاً.

### قراءات إضافية

- [README](../../README.md) · [دليل التحليل](analysis.md) · [دليل واجهة سطر الأوامر](cli.md) · [CHANGELOG](../../CHANGELOG.md)
- [PyPI: aranorm](https://pypi.org/project/aranorm/) · [GitHub: Alqudimi/AraNorm](https://github.com/Alqudimi/AraNorm) · [متتبع المشكلات](https://github.com/Alqudimi/AraNorm/issues)
- مراجع النماذج: [CAMeL Tools](https://github.com/CAMeL-Lab/camel_tools) · [Helsinki-NLP opus-mt](https://huggingface.co/Helsinki-NLP) · [CAMeL-Lab على HF Hub](https://huggingface.co/CAMeL-Lab)
