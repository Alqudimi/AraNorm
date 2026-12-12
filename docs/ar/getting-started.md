# البدء مع AraNorm

> **النسخة الإنجليزية:** [Getting Started — البدء مع AraNorm](../getting-started.md)

**خمس دقائق من أمر `pip install` إلى نص عربي مطبَّع.**

يأخذك هذا الدليل من الصفر إلى خط معالجة (pipeline) للتطبيع (normalization) يعمل فعلياً، ثم يجول بك في الميزات التي ستستخدمها أكثر من غيرها. لا تُشترط أي خلفية في معالجة اللغات الطبيعية (NLP) أو التعلم الآلي (ML) — فنواة AraNorm حتمية (deterministic) وفورية وخالية من التبعيات.

---

## جدول المحتويات

1. [ما هو التطبيع؟](#ما-هو-التطبيع)
2. [التثبيت](#التثبيت)
3. [الاختصار من نداء واحد (منذ 1.25.0)](#الاختصار-من-نداء-واحد-منذ-1250)
4. [أول خط معالجة لك](#أول-خط-معالجة-لك)
5. [الإعدادات المسبقة: اختيار نقطة بداية](#الإعدادات-المسبقة-اختيار-نقطة-بداية)
6. [قراءة النتيجة](#قراءة-النتيجة)
7. [تنظيف نصوص التواصل الاجتماعي](#تنظيف-نصوص-التواصل-الاجتماعي)
8. [إزالة كلمات الوقف](#إزالة-كلمات-الوقف)
9. [تحديد اللهجات](#تحديد-اللهجات)
10. [معالجة نصوص كثيرة](#معالجة-نصوص-كثيرة)
11. [تحليل جودة النص](#تحليل-جودة-النص)
12. [استخدام سطر الأوامر](#استخدام-سطر-الأوامر)
13. [إلى أين تتوجه بعد ذلك](#إلى-أين-تتوجه-بعد-ذلك)

---

## ما هو التطبيع؟

النص العربي في الواقع فوضوي. يمكن كتابة الكلمة الواحدة بطرق كثيرة:

| المشكلة | المثال | لماذا يهم |
|---|---|---|
| التشكيل (diacritics) | مُحَمَّد مقابل محمد | الكلمة نفسها بتسلسلات بايتات مختلفة |
| صور الألف المختلفة | أحمد، إحمد، آحمد | تفويت مطابقات في البحث |
| حوامل الهمزة (hamza carriers) | مؤمن، مومن | تهجئة غير متسقة |
| التطويل/الكشيدة (tatweel) | ممـــتاز | تمدد زخرفي |
| أنظمة الأرقام | ٢٠٢٥ مقابل 2025 | نظامان متوازيان |
| الترقيم العربي-الهندي | ؟ ، ؛ | يكسر الأدوات اللاحقة |
| ضجيج التواصل الاجتماعي | روابط URL، إشارات @mentions، رموز تعبيرية (emojis) | يلوث التحليل |
| العربيزي (Arabizi) | 2na 3ndi 7aga | عربية بحروف لاتينية |

يُحوِّل **التطبيع** كل هذه الصور المتباينة إلى شكل واحد متوقع، بحيث يرى البحث والتصنيف وإزالة التكرار وخطوط معالجة التعلم الآلي كلمة *واحدة* بدلاً من كلمات كثيرة.

يفعل AraNorm ذلك عبر **خط معالجة قابل للتركيب (composable pipeline)**: تُفعِّل المُعالِجات (processors) التي تريدها، ويتدفق كل نص عبرها بترتيب حتمي.

## التثبيت

```bash
pip install aranorm
```

هذا كل شيء — تعمل المكتبة الأساسية بأكملها بـ**صفر تبعيات من طرف ثالث**، على Python من الإصدار 3.9 حتى 3.13.

إضافات اختيارية (فقط إن احتجتها):

```bash
pip install "aranorm[camel]"   # CAMeL Tools: model-based dialect ID (>90% accuracy)
pip install "aranorm[ml]"      # Transformers + PyTorch: neural CODA/MSA normalization
pip install "aranorm[full]"    # Everything
```

تحقَّق من التثبيت:

```bash
$ aranorm version
aranorm 1.27.0
```

## أول خط معالجة لك

إذا كنت تريد نصاً نظيفاً فقط، فالطريق الأقصر هو واجهة النداء الواحد (منذ 1.25.0):

```python
from aranorm import normalize

normalize("أَهـــلاً وَسَهْلاً بِكُم فِي مَرَّاكُش")
# 'اهلا وسهلا بكم في مراكش'
```

يقبل النداء الـ presets نفسها وكل حقل من `PipelineConfig` كتجاوز بالكلمة المفتاحية — راجع [دليل التطبيع من نداء واحد](normalize.md). وعندما تحتاج الصورة الكاملة (تسمية اللهجة، الخطوات المطبَّقة، إحصاءات كلمات الوقف) ابنِ الـ pipeline كما في الأسفل.

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig

# 1. Describe what you want
config = PipelineConfig(preset="standard")

# 2. Build the pipeline once
pipeline = ArabicNormalizationPipeline(config)

# 3. Process as much text as you like
result = pipeline.process("أَهـــلاً وَسَهْلاً بِكُم فِي مَرَّاكُش")

print(result.normalized_text)
# اهلا وسهلا بكم في مراكش
```

ثلاثة أمور حدثت للتو:

1. **أُزيل التشكيل (diacritics)** — التشكيل اختفى
2. **أُزيل التطويل (tatweel)** — الكشيدة (ـ) اختفت
3. **لم يتغيّر أي شيء آخر** — الإعداد المسبق (preset) `standard` متحفظ بالتصميم

خط المعالجة **قابل لإعادة الاستخدام وسريع**: ابنِه مرة واحدة، ثم نادِ `process()` آلاف المرات (نحو 1,600 نص في الثانية للإعداد المسبق `standard`).

## الإعدادات المسبقة: اختيار نقطة بداية

الإعداد المسبق هو حزمة من القيم الافتراضية (defaults) المدروسة. اختر الأقرب إلى حاجتك، ثم عدِّل الأعلام (flags) الفردية عند اللزوم.

```python
from aranorm import ArabicNormalizationPipeline

# light: orthography only, nothing is ever removed
ArabicNormalizationPipeline.from_preset("light")

# standard: default balance — cleans URLs/emails/HTML, normalizes everything
ArabicNormalizationPipeline.from_preset("standard")

# deep: maximum cleaning + collapses expressive repeats (ياااا → يا)
ArabicNormalizationPipeline.from_preset("deep")

# social_media: built for X/WhatsApp/Instagram noise
ArabicNormalizationPipeline.from_preset("social_media")
```

| الإعداد المسبق | ما يزيله | الأنسب لـ |
|---|---|---|
| `light` | لا شيء | عندما تريد فقط توحيد التهجئة |
| `standard` | روابط URL ورسائل البريد الإلكتروني ووسوم HTML | الاستخدام العام والأخبار والمستندات |
| `deep` | + الحروف المكررة والمسافات الزائدة | فهرسة البحث وإزالة التكرار |
| `social_media` | + الإشارات والرموز التعبيرية والحشويات وعامية الإنترنت | X/Twitter وWhatsApp والتعليقات |

يمكن تجاوز سلوك كل إعداد مسبق حقلاً بحقل:

```python
config = PipelineConfig(
    preset="social_media",
    clean_emojis=False,        # keep emojis after all
    normalize_taa_marbuta=True, # ة → ه (dialect-friendly)
)
```

## قراءة النتيجة

يُعيد `process()` كائن `NormalizationResult` — أكثر بكثير من مجرد سلسلة نصية:

```python
result = pipeline.process("أهـــلاً شلونك حبيبي؟ https://t.co/abc 😊")

result.original_text       # the exact input
result.normalized_text     # the cleaned output
result.dialect             # "GLF" — detected dialect label
result.dialect_confidence  # 0.87 — confidence score
result.applied_steps       # ["remove_html", "remove_urls", ..., "normalize_alef"]
result.processing_time_ms  # 1.8
```

طبِّق التسلسل (serialization) على النتيجة أينما شئت:

```python
result.to_dict()          # JSON-ready Python dict
result.to_json()          # pretty JSON string
result.to_csv_row()       # flat dict for CSV export
```

## تنظيف نصوص التواصل الاجتماعي

تحتوي المنشورات الحقيقية على روابط وإشارات ووسوم ورموز تعبيرية وعربيزي. شاهد الإعداد المسبق `social_media` يتعامل مع تغريدة حقيقية:

```python
from aranorm import ArabicNormalizationPipeline

pipeline = ArabicNormalizationPipeline.from_preset("social_media")

tweet = "شفت هالفديو 😂😂 https://youtube.com/watch?v=xyz @user123 #جميل 2na mabsot"
result = pipeline.process(tweet)

print(result.normalized_text)
# شفت هالفديو جميل
```

ما أُزيل: رابط URL ✂️ الإشارات ✂️ الرموز التعبيرية ✂️ العربيزي ✂️ — بينما حُفظت **كلمة** الوسم (`#جميل` → `جميل`).

فك ترميز العربيزي (يحتاج `handle_arabizi=True`):

```python
from aranorm import PipelineConfig, ArabicNormalizationPipeline

config = PipelineConfig(preset="standard", handle_arabizi=True)
pipeline = ArabicNormalizationPipeline(config)

print(pipeline.process("2na 3ndi 7aga gameda").normalized_text)
# انا عندي حاجه جديده
```

## إزالة كلمات الوقف

كلمات الوقف (stop words) (أنا، في، على، الذي...) كثيراً ما تحتاج إلى إزالة قبل البحث أو التعلم الآلي. فعِّل مرحلة (stage) كلمات الوقف:

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig, StopWordsConfig

config = PipelineConfig(
    preset="standard",
    stop_words_config=StopWordsConfig(mode="remove", scope="universal"),
)
pipeline = ArabicNormalizationPipeline(config)

result = pipeline.process("أنا ذهبت إلى السوق لكي أشتري بعض الفواكه")

print(result.stop_words_removed)   # ذهبت السوق أشتري الفواكه
print(result.stop_words_found)     # {'أنا', 'إلى', 'لكي', 'بعض'}
print(result.stop_words_stats)     # counts, percentage, per-category breakdown
```

أربعة أوضاع، حقل إعدادات واحد:

| الوضع | الأثر |
|---|---|
| `remove` | إزالة كلمات الوقف من النص |
| `extract` | إرجاع كلمات الوقف **فقط** |
| `highlight` | تغليفها: `[[أنا]] ذهبت [[إلى]] السوق` |
| `count` | النص دون تغيير؛ إحصاءات فقط |

الإزالة الواعية باللهجات تضيف كلمات وقف إقليمية:

```python
StopWordsConfig(mode="remove", scope="dialect_aware", dialects={"EGY", "GLF"})
```

التفاصيل الكاملة في [دليل كلمات الوقف](stopwords.md).

## تحديد اللهجات

يستطيع كل خط معالجة أن يخبرك بأي لهجة كُتب النص:

```python
from aranorm.stages.dialect_id import DialectIdentifier

identifier = DialectIdentifier()

identification = identifier.identify("إزيك عامل إيه النهاردة؟")
print(identification.dialect_label)      # EGY
print(identification.confidence_score)   # 0.85
print(identification.is_msa)             # False
```

تُدعم عشرة رموز: `EGY, GLF, LEV, IRQ, NOR, TUN, YEM, SDN, MTN, MSA`. للتحديد المعتمد على النماذج (دقة تتجاوز 90% على MADAR)، ثبِّت `aranorm[camel]` ومرِّر `use_camel_tools=True`.

يمكنك أيضاً **تحويل** نص اللهجة نحو الفصحى الحديثة (MSA) أو CODA عبر `dialect_target="msa"` أو `"coda"`:

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig

pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard", dialect_target="msa"))
result = pipeline.process("شلونك وايد زين اليوم")

print(result.normalized_text)   # rule-based normalization
print(result.msa_text)          # كيف حالك كثير جيد اليوم (dialect → MSA mapping)
```

## معالجة نصوص كثيرة

لأكثر من حفنة من النصوص، استخدم واجهة الدفعات (batch API):

```python
texts = [
    "النص الأول",
    "النص الثاني",
    "شلونك اليوم؟",   # dialect
    "أهلاً وسهلاً",    # MSA
] * 100

# Sequential — simple and predictable
results = pipeline.process_batch(texts)

# Parallel — uses threads, ~2-4x faster on multi-core
results = pipeline.process_batch(texts, n_workers=4, batch_size=64)

# Streaming — constant memory for millions of texts
for result in pipeline.process_iter(texts, batch_size=100):
    print(result.normalized_text)
```

صدِّر إلى أي صيغة:

```python
from aranorm.utils import BatchExporter

exporter = BatchExporter(results)
exporter.to_csv("normalized.csv")      # opens cleanly in Excel (utf-8-sig)
exporter.to_jsonl("normalized.jsonl")  # one JSON object per line
exporter.to_json("normalized.json")    # one JSON array
```

## تحليل جودة النص

يأتي AraNorm بمجموعة أدوات تحليل كاملة — دون أي تثبيتات إضافية:

```python
from aranorm.analysis import analyze_quality
from aranorm.analysis import SentimentAnalyzer, KeywordExtractor

# Composite 0-100 quality score with 8 weighted components
quality = analyze_quality("النص العربي المراد تقييمه")
print(quality.score)         # 82.5
print(quality.label)         # "good"
print(quality.suggestions)   # actionable improvement hints

# Sentiment
sentiment = SentimentAnalyzer().analyze("هذا المنتج رائع جداً")
print(sentiment.label)       # positive

# Keywords
keywords = KeywordExtractor(top_n=5).extract("نص طويل عن موضوع معين...")
print(keywords.top_keywords)
```

يتوفر أكثر من 45 محللاً (analyzer) — الجودة وقابلية القراءة والتماسك والمشاعر والكيانات والمواضيع والبلاغة وغيرها. انظر [دليل مجموعة أدوات التحليل](analysis.md).

## استخدام سطر الأوامر

أمر `aranorm` يفعل كل ما تفعله واجهة Python البرمجية:

```bash
# Normalize a single text
$ aranorm normalize "أهـــلاً شلونك؟" --preset social_media

# Normalize a file, one text per line
$ aranorm normalize --file posts.txt --output clean.txt --preset deep

# Sentiment from stdin
$ echo "هذا المنتج رائع" | aranorm sentiment --json

# Quality report
$ aranorm quality "النص المراد تقييمه" --json

# Bulk process with JSONL output and 8 workers
$ aranorm batch --file corpus.txt --output out.jsonl --workers 8 --progress
```

المرجع الكامل للأوامر الـ48 موجود في [دليل واجهة سطر الأوامر (CLI)](cli.md).

## إلى أين تتوجه بعد ذلك

- **[الإعدادات](configuration.md)** — افهم كل خيار يمكنك تبديله
- **[المعالجات](processors.md)** — شاهد لبنات البناء الـ48 كلها مع الأمثلة
- **[كلمات الوقف](stopwords.md)** — أتقن محرك كلمات الوقف
- **[مجموعة أدوات التحليل](analysis.md)** — استكشف أكثر من 45 محللاً
- **[معرض الأمثلة](examples.md)** — نصوص برمجية كاملة قابلة للتشغيل
- **[الأداء](performance.md)** — ارفع عدد النصوص المعالجة في الثانية
- **[الأسئلة الشائعة](faq.md)** — إجابات سريعة
