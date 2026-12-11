# دليل الانتقال بين الإصدارات

> **النسخة الإنجليزية:** [Migration Guide](../migration.md)

يصف هذا الدليل كيفية الانتقال (migration) بين إصدارات AraNorm — ما الذي تغيّر، وما الذي يبقى متوافقاً، وما الذي ينبغي تبنّيه.

**السياسة العامة**: الإصدارات الثانوية (1.x) متوافقة مع الخلف (backward compatible). الحقول الجديدة على صفوف بيانات النتائج إضافية؛ والدوال الجديدة إضافية؛ ولا يختفي أي شيء تعتمد عليه إلا مع إصدار رئيسي (major version).

---

## البقاء محدّثاً (1.9 → 1.15)

لا شيء ينكسر عبر هذه الإصدارات — فهي كلها إضافية. أبرز ما يستحق التبنّي:

### البنية التحتية التشغيلية (1.9.0)

- `PipelineSpec` — إعداد خط معالجة محمول ومبصَّم للنشر (`to_spec()` / `from_spec()`، و`aranorm spec export|validate`).
- `PipelineRuntime` — إعادة تحميل الإعدادات ذرّياً للخدمات طويلة العمر مع تتبع الأجيال والصحة.
- خادم HTTP — `aranorm serve` مع `/v1/normalize` و`/v1/batch` ونقاط نهاية الصحة.
- المعالجة المتدفقة القابلة للاستئناف — `StreamingSession` مع نقاط تفتيش ذرّية (`aranorm stream run|resume|status`).
- محللات جديدة: `EntityAnalyzer` و`TopicClassifier` و`PronounAnalyzer` و`IdiomAnalyzer` و`PipelineSnapshot`.

### موثوقية الدفعات (1.7–1.8)

- `process_batch_retry()` / `process_batch_retry_async()` — إعادة محاولات محدودة لكل عنصر مع `BatchRetryReport`.
- `BatchProcessingError.results` — تُحفظ النتائج الجزئية الناجحة عند الفشل.
- `emit_steps_trace=True` — أثر تدقيق `(processor, action)` لكل نص.

### توسيع التحليل (1.10–1.15)

- أكثر من 20 محللاً جديداً: الترابط، والأسلوب، والمشاعر، وتواتر الكلمات، والإيقاع، والبلاغة التصويرية، والاقتباسات، والكلمات المستعارة (loanwords)، والجذور، والتضاد، وكلمات الحشو، والتعقيد، والأسئلة البلاغية، والإحالة (anaphora)، والتلاعب اللفظي (wordplay).
- نما `AnalysisProfiler` من 8 إلى **22 محوراً** — تحقق من أي اختيارات `axes=` تمررها إلى `textprofile`.
- اكتسب `TextQualityScore` مكونات (أصبحت 8 الآن) — أُعيدت موازنة أوزان المكونات في 1.15.0؛ إن كنت تضع عتبة على `quality.score` فأعد التحقق من قيمك الحدية.

## البقاء محدّثاً (1.16 → 1.25)

كلها إضافية — لا شيء ينكسر؛ تبنَّ بالسرعة التي تناسبك.

### الصرف والتطبيع من نداء واحد (1.16.0 → 1.25.0)

- **1.16.0** — الطبقة الصرفية: وحدتا `aranorm.lemmatization` و`aranorm.stemming`
  مع ست خلفيات معجمية اختيارية (`get_lemmatizer` / `get_stemmer`،
  `available_lemmatizers()` / `available_stemmers()`)، وعلى المستوى الأعلى
  `lemmatize()` و`stem_text()` و`stem_word()` وأخواتهما. لا تغيير على
  الواجهات القائمة.
- **1.17.0** — ‏`analyze_wordplay()` وأمر `aranorm wordplay` السطري
  (الجناس، الطمّ، السجع، كلمات التورية، الكثافة).
- **1.18.0** — ‏`analyze_dates()` وأمر `aranorm dates` السطري
  (استخراج تواريخ هجرية وميلادية بتحويل ISO ثنائي الاتجاه).
- **1.20.0 / 1.21.0** — نما سطح التحليل إلى 33 دالة فورية `analyze_*`
  **كلها رُقّيت إلى مساحة الأسماء العليا**: ‏
  `import aranorm; aranorm.analyze_sentiment(...)` يعمل مباشرة.
  استيرادات `aranorm.analysis.analyze_*` القائمة تستمر بالعمل (نفس
  الكائنات).
- **1.22.0** — بيان القدرات المقروء آلياً: ‏`aranorm.capabilities()` /
  `CapabilitiesManifest` / `MANIFEST_SCHEMA_VERSION`، وأمر `spec run`
  السطري الذي يكمل دورة حياة الـ pipeline المحمول.
- **1.23.0** — ‏`explain_normalization()` / `ExplainResult` /
  `ExplainStep`: إعادة تشغيل قبل/بعد لكل معالج نصها النهائي مطابق
  بايتياً لمخرج `pipeline.process(...).normalized_text`.
- **1.24.0** — مُشفّر التحويل الصوتي Buckwalter: ‏`to_buckwalter()` /
  `from_buckwalter()` فوق الجدول التقابلي من 47 محرفاً وأمر
  `aranorm buckwalter` السطري.
- **1.25.0** — سطح التطبيع من نداء واحد: ‏`normalize(text,
  preset="standard", **overrides)` و`normalize_detailed(text,
  preset="standard", **overrides)` في الوحدة الجديدة `aranorm.normalize`
  بالتفويض إلى `ArabicNormalizationPipeline.from_preset(...)`.

### ماذا تتبنى أولاً؟

- إن كنت تبني `PipelineConfig(...)` + pipeline لتنظيف سلسلة واحدة فقط،
  استبدلها بـ`normalize(text, preset=...)` (1.25.0).
- إن كنت تستدعي المحللات ببناء الأصناف يدوياً، انتقل إلى الدوال الفورية
  على المستوى الأعلى (1.21.0).
- إن كنت تصف أدوات وكيل ذكاء اصطناعي، وجّهها إلى
  `aranorm.capabilities()` (1.22.0) فلا تتقادم بيانات الأدوات أبداً.

---

## الانتقال من 1.1.x إلى 1.2.x

الإصدار 1.2.0 **متوافق مع الخلف** مع 1.1.x. لم تُدخل أي تغييرات كاسرة (breaking changes).

### ميزات جديدة ينبغي تبنّيها

#### كلمات الوقف

```python
# Before (1.1.x — no stop-words support)
pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard"))
result = pipeline.process("أنا سعيد جداً اليوم")
# result.normalized_text == "أنا سعيد جداً اليوم"

# After (1.2.x — opt-in stop-word removal)
from aranorm import PipelineConfig, StopWordsConfig

config = PipelineConfig(
    preset="standard",
    stop_words_config=StopWordsConfig(mode="remove", scope="universal"),
)
pipeline = ArabicNormalizationPipeline(config)
result = pipeline.process("أنا سعيد جداً اليوم")
# result.stop_words_removed == "سعيد جداً"
# result.stop_words_found == {"أنا", "اليوم"}
```

#### تسلسل الإعدادات

```python
# New in 1.2.x
cfg = PipelineConfig(preset="deep")
json_str = cfg.to_json()       # serialize
cfg2 = PipelineConfig.from_json(json_str)  # deserialize
```

#### المعالجة غير المتزامنة

```python
# New in 1.2.x
import asyncio

async def process():
    result = await pipeline.process_async("مرحبا")
    return result

asyncio.run(process())
```

---

## الانتقال من 1.0.x إلى 1.1.x

### نوع الإرجاع لتحديد اللهجة

تعيد `DialectIdentifier.identify()` الآن صفَّ بيانات (dataclass) `DialectIdentification` بدلاً من صف (tuple) عادي.

```python
# Before (1.0.x)
label, confidence = identifier.identify(text)

# After (1.1.x+)
result = identifier.identify(text)
label = result.dialect_label
confidence = result.confidence_score
is_msa = result.is_msa
```

### حقول `NormalizationResult`

حقول جديدة أضيفت في 1.1.x:
- `processing_time_ms` — مدة المعالجة بالمللي ثانية
- `is_msa` — خاصية: `True` عندما يكون `dialect == "MSA"`
- `dialect_label` — اسم بديل لـ `dialect`
- `confidence_score` — اسم بديل لـ `dialect_confidence`

هذه الحقول إضافية ولا تكسر الكود القائم.

---

## التغييرات الكاسرة المخطط لها (v2.0.0)

التغييرات التالية مخطط لها في v2.0.0 وسيُعلن عنها قبل 6 أشهر:

1. **إسقاط Python 3.9**: سيصبح الحد الأدنى لـ Python هو 3.10.
2. **تعداد `Preset` صارم**: سيواصل `PipelineConfig(preset="standard")` العمل، لكن `PipelineConfig.preset` سيكون دائماً تعداد (enum) من نوع `Preset` لا `Union[Preset, str]`.
3. **إعادة تسمية `handle_arabizi`**: ستصبح `convert_arabizi`.
4. **`NormalizationResult` غير قابل للتغيير**: قد يصبح صف بيانات النتيجة مجمداً.

للاستعداد لـ v2.0.0 يمكنك:
- تجنُّب الاعتماد على كون `config.preset` سلسلة نصية بعد الإنشاء
- استخدام `config.preset.value` بدلاً من `str(config.preset)`
