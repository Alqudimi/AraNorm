# دليل معالجة الأخطاء

كل استثناء يمكن أن ترفعه AraNorm، وكل رسالة خطأ يمكن أن تطبعها، وكل نمط استرداد يستحق المعرفة — كلها مُلتقطة من تنفيذات حقيقية على الإصدار 1.16.2، لا من التخيّل. أيها وكلاء الذكاء الاصطناعي: الأنماط في هذا الدليل هي الأنماط *الصحيحة* التي ينبغي توليدها؛ كل ناتج معروض أُنتج بتنفيذ فعلي للشيفرة.

تصميم الأخطاء في AraNorm يتبع ثلاث قواعد:

1. **جذر واحد.** كل استثناء في المكتبة يرث من `AraNormError`، لذا فإن `except AraNormError` شبكة أمان كاملة لأخطاء المكتبة.
2. **خلط قواعد المكتبة القياسية.** كل خطأ يرث أيضاً قاعدة طبيعية من بايثون (`ValueError` أو `LookupError` أو `RuntimeError` أو `IOError`)، لذا تستمر المعالجات العامة في الشيفرات القائمة بالعمل دون تعديل.
3. **لا فشل خفي.** المدخلات غير الصالحة تُرفض *قبل* بدء المعالجة؛ إخفاقات الدفعات تُجمع مع بيانات وصفية كاملة؛ نقاط حفظ البث تفشل بصوت مسموع عند أي عدم تطابق.

---

## الفهرس

1. [التسلسل الهرمي في لمحة](#التسلسل-الهرمي-في-لمحة)
2. [المظلة: التقاط AraNormError](#المظلة-التقاط-aranormerror)
3. [InvalidTextError — شكل مدخل خاطئ](#invalidtexterror--شكل-مدخل-خاطئ)
4. [ConfigurationError — المواصفات والإعداد التشغيلي](#configurationerror--المواصفات-والإعداد-التشغيلي)
5. [حالات ValueError العادي — تحقق يجب توقعه](#حالات-valueerror-العادي--تحقق-يجب-توقعه)
6. [ProcessorNotFoundError والسجل](#processornotfounderror-والسجل)
7. [أخطاء الدفعات والسياسات الثلاث](#أخطاء-الدفعات-والسياسات-الثلاث)
8. [أنماط الاسترداد: on_error وتقرير إعادة المحاولة والتخطي](#أنماط-الاسترداد-on_error-وتقرير-إعادة-المحاولة-والتخطي)
9. [الإلغاء: ProcessingCancelledError](#الإلغاء-processingcancellederror)
10. [أخطاء جلسات البث](#أخطاء-جلسات-البث)
11. [IntegrationUnavailableError — الإضافات الاختيارية](#integrationunavailableerror--الإضافات-الاختيارية)
12. [أخطاء المسارات المدعومة بالنماذج: NormalizationError وDialectDetectionError](#أخطاء-المسارات-المدعومة-بالنماذج-normalizationerror-وdialectdetectionerror)
13. [الاستثناءات المحجوزة: DataLoadError وProcessingTimeoutError](#الاستثناءات-المحجوزة-dataloaderror-وprocessingtimeouterror)
14. [أسطح أخطاء واجهة السطر](#أسطح-أخطاء-واجهة-السطر)
15. [أسطح أخطاء خادم HTTP](#أسطح-أخطاء-خادم-http)
16. [جدول القرار: الرسالة ← المعنى ← الإجراء](#جدول-القرار-الرسالة-والمعنى-والإجراء)
17. [الممارسات المضادة](#الممارسات-المضادة)

---

## التسلسل الهرمي في لمحة

مُتحقَّق وقت التشغيل مع `aranorm 1.16.2` (الوحدة `aranorm.exceptions.errors`):

```text
AraNormError (Exception)
├── NormalizationError                  # فشل معالج أو عملية نموذج
├── DialectDetectionError               # فشل تحديد لهجة قائم على نموذج
├── InvalidTextError (ValueError)       # مدخل خاطئ: النوع، البايتات الصفرية، الطول
├── ProcessorNotFoundError (LookupError)
├── IntegrationUnavailableError (RuntimeError)   # إضافة اختيارية غير مثبتة
├── ConfigurationError (ValueError)     # PipelineSpec / إعداد تشغيلي غير صالح
├── ProcessingTimeoutError (RuntimeError)          # محجوز، راجع §13
├── ProcessingCancelledError (RuntimeError)        # إلغاء تعاوني
├── DataLoadError (IOError)                        # محجوز، راجع §13
├── BatchProcessingError                # يحمل failed_indices وerrors وresults
└── StreamingSessionError (RuntimeError)
    ├── CheckpointError (ValueError)    # نقطة حفظ مفقودة/تالفة/غير مطابقة
    ├── StreamingSessionConflictError   # القفل محتفَظ به من عملية أخرى
    └── StreamingSourceChangedError     # المصدر تغيّر أثناء التشغيل
```

مثال تعريف صنف، مُتحقَّق من المصدر (`exceptions/errors.py`):

```python
class ProcessingTimeoutError(AraNormError, RuntimeError):
    """Raised when a processing operation exceeds its time budget."""
```

الوراثة المزدوجة مقصودة: `except ValueError` في الشيفرات القديمة ما زلت تلتقط `InvalidTextError`، و`except OSError` ما زلت تلتقط `DataLoadError`. لاحظ أيضاً أن `PluginDiscoveryFailure` **كائن تقرير** يعيده اكتشاف الإضافات وليس استثناء — لا تحاول التقاطه أبداً.

---

## المظلة: التقاط AraNormError

عبارة `except` واحدة تغطي كل فشل ترفعه المكتبة بنفسها. مُتحقَّق:

```python
import aranorm

pipeline = aranorm.ArabicNormalizationPipeline.from_preset("standard")

try:
    pipeline.process(123)
except aranorm.AraNormError as error:
    print(type(error).__name__, "-", error)
```

الناتج (حقيقي):

```text
InvalidTextError - text must be str, got int
```

استخدم المظلّة عند حدود الخدمة (معالجات الويب، مستهلكات الطوابير)؛ واستخدم الأصناف المحددة أدناه داخل منطقك، حيث يكون الرد الموجَّه ممكناً.

---

## InvalidTextError — شكل مدخل خاطئ

يُرفع من `validate_text()` (`src/aranorm/utils/validators.py`) **قبل تشغيل أي معالج**. كل الرسائل أدناه حقيقية:

| المُحفِّز | الرسالة |
|---|---|
| `pipeline.process(123)` | `text must be str, got int` |
| `pipeline.process(None)` | `text must be str, got NoneType` |
| `pipeline.process("hi\x00")` | `text contains a null byte` |
| نص أطول من `max_text_length` | `text length 33 exceeds maximum allowed length 32` |

حالة الطول، مُتحقَّقة بمخطوطة مقيَّدة:

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig, ResourceLimits
from aranorm.exceptions import InvalidTextError

pipeline = ArabicNormalizationPipeline(
    PipelineConfig(resource_limits=ResourceLimits(max_text_length=32))
)

try:
    pipeline.process("أ" * 33)
except InvalidTextError as error:
    print(error)   # text length 33 exceeds maximum allowed length 32
```

لأن `InvalidTextError` يرث أيضاً `ValueError`، فإن `except (ValueError, TypeError)` في المخطوطات القائمة يستمر بالعمل دون تغيير. القيم الافتراضية للحدود تعيش على `ResourceLimits`: ‏`max_text_length=1_000_000` و`max_batch_size=10_000` و`max_workers=64` و`reject_null_bytes=True`.

---

## ConfigurationError — المواصفات والإعداد التشغيلي

`ConfigurationError` يحرس سطح الإعداد *القابل للتسلسل*: جولات `PipelineSpec` ذهاباً وإياباً، إعادة التحميل التشغيلية، وإساءة استخدام سياسات إعادة المحاولة. كل رسالة أدناه مُفعَّلة فعلياً:

| المُحفِّز | الرسالة |
|---|---|
| `PipelineSpec.from_json("{ broken")` | `Invalid PipelineSpec JSON: Expecting property name enclosed in double quotes` |
| حقل مجهول في مواصفات JSON | `Unknown PipelineSpec field(s): unknown_x` |
| `"schema_version": 999` | `Unsupported PipelineSpec schema version: 999` |
| بصمة ليست 64 محرفاً سدسياً عشرياً | `config_fingerprint must be a 64-character SHA-256 hex string` |
| تعديل `config` بعد البصمة | `config_fingerprint does not match config` |
| نص مواصفات أكبر من حد البايتات | `PipelineSpec exceeds the 1048576-byte limit` |
| قيمة غير قابلة لـ JSON داخل المواصفات | `PipelineSpec contains a non-JSON value` |
| قيمة غير قابلة لـ JSON في حقل مواصفات | `metadata must be JSON-compatible` |
| `process_batch_retry(policy=fail_fast)` | `process_batch_retry requires BatchProcessingPolicy(mode='collect' or 'skip'); fail_fast aborts the batch before all failures are known.` |
| حقول مواصفات ناقصة | `Missing PipelineSpec field(s): config, pipeline_class, schema_version` |
| حقول مواصفات زائدة | `Unknown PipelineSpec field(s): unknown_x` |

كشف العبث مُتحقَّق في جولة ذهاب وإياب — AraNorm يرفض المواصفات التي عُدّل إعدادها بعد البصمة:

```python
import json
import aranorm
from aranorm import PipelineSpec

spec = aranorm.ArabicNormalizationPipeline.from_preset("standard").to_spec()
data = json.loads(spec.to_json())
data["config"]["remove_diacritics"] = "yes-not-bool"   # عبث

try:
    PipelineSpec.from_json(json.dumps(data))
except aranorm.ConfigurationError as error:
    print(error)
```

الناتج (حقيقي):

```text
config_fingerprint does not match config
```

الصنف نفسه يتحقق من ثوابت `stop_words_config` عند بناء المخطوطة — الرسالتان مُتحقَّقتان حياً:

- ‏`scope='dialect_aware'` بلا لهجات ← `stop_words_config.scope='dialect_aware' requires at least one dialect code in stop_words_config.dialects.`
- ‏`scope='custom'` بلا كلمات ← `stop_words_config.scope='custom' requires stop_words_config.custom_stop_words to be non-empty.`

(انظر [configuration.md](configuration.md) للقواعد الكاملة.)

ملاحظة مهمة للوكلاء: **إعادة التحميل التشغيلية لا ترفع.** ‏`PipelineRuntime.reload_from_spec_file(path)` يعيد `ReloadResult` بدل الرمي، فملف مواصفات سيئ لا يُسقط الخادم أبداً:

```python
from aranorm.core.runtime import PipelineRuntime

runtime = PipelineRuntime()
result = runtime.reload_from_spec_file("/nonexistent.json")
print(result.success)        # False
print(result.error_type)     # ConfigurationError
print(result.error_message)  # Cannot inspect PipelineSpec file: [Errno 2] No such file or directory: '/nonexistent.json'
print(result.generation)     # 0 - دون تغيير؛ زمن التشغيل يواصل خدمة الإعداد القديم
```

القيم الأربع أعلاه حقيقية. افحص `result.success` قبل الوثوق بإعادة تحميل؛ والنمط لاستدعاء *الباني* (`PipelineSpec.from_json`) عكسه — يرفع `ConfigurationError` مباشرة كما يوضح الجدول أعلاه. حد البايتات يسري على `from_json(text, max_bytes=1_048_576)` وعلى الملفات التي تفحصها `reload_from_spec_file` (افتراضي 1 ميبابايت)؛ وحد متن الخادم المنفصل البالغ 2 ميغابايت هو `DEFAULT_MAX_BODY_BYTES` (راجع §15).

---

## حالات ValueError العادي — تحقق يجب توقعه

ملاحظة صادقة، لأن أدوات الذكاء الاصطناعي تخطئ هنا كثيراً: عدة عمليات تحقق *وقت البناء* ترفع **`ValueError` عادياً** لا `ConfigurationError`. هذه عمليات بحث في تعدادات وتحققات بناة صنوف تحدث قبل تغليف أخطاء AraNorm الخاص. كلها مُتحقَّقة:

| المُحفِّز | المرفوع | الرسالة |
|---|---|---|
| `PipelineConfig.from_preset("nope")` | `ValueError` | `'nope' is not a valid Preset` |
| `PipelineConfig.from_preset("standard", dialect_target="klingon")` | `ValueError` | `'klingon' is not a valid DialectTarget` |
| `StopWordsConfig(mode="bogus")` | `ValueError` | `Invalid mode 'bogus'. Choose from ['count', 'extract', 'highlight', 'remove'].` |
| `PipelineBuilder().add_cleaner(bogus_option=True).build()` | `ValueError` | `Unknown cleaner option: bogus_option` |
| `process_batch(batch_size=0)` | `ValueError` | `batch_size must be positive` |
| `process_batch(n_workers=99)` | `ValueError` | `n_workers cannot exceed configured maximum 64` |
| `ResourceLimits(max_text_length=0)` | `ValueError` | `max_text_length must be a positive integer or None` |
| `ResourceLimits(max_batch_size=-1)` | `ValueError` | `max_batch_size must be a positive integer` |
| `ResourceLimits(max_workers=True)` | `ValueError` | `max_workers must be a positive integer` |
| `ResourceLimits.from_dict({"bogus_key": 1})` | `ValueError` | `Unknown ResourceLimits field(s): bogus_key` |
| `StreamingSession(...)` بمسارات متطابقة | `ValueError` | `source, output, and checkpoint paths must be distinct` |
| الإسناد إلى حد مجمد | `FrozenInstanceError` | `cannot assign to field 'max_text_length'` |

النتيجة العملية: للقيم المقدَّمة من المستخدم (القوالب الجاهزة، أهداف اللهجة، أوضاع كلمات التوقف) تحقق من السلسلة بنفسك أو التقط `ValueError` — لا `AraNormError`:

```python
import aranorm

def build_config(preset_name: str) -> aranorm.PipelineConfig:
    try:
        return aranorm.PipelineConfig.from_preset(preset_name)
    except ValueError as error:          # لاحظ: ValueError وليس AraNormError
        print("bad preset:", error)
        return aranorm.PipelineConfig.from_preset("standard")
```

القيم الصالحة، مُتحقَّقة من وقت التشغيل: القوالب هي `light` و`standard` و`deep` و`social_media`؛ أهداف اللهجة أعضاء `aranorm.DialectTarget`؛ أوضاع كلمات التوقف هي `count` و`extract` و`highlight` و`remove`؛ النطاقات هي `universal` و`msa_only` و`dialect_aware` و`custom`.

---

## ProcessorNotFoundError والسجل

يُرفع من `ProcessorRegistry.get()` و`unregister()` عند غياب الاسم، مع قائمة بما *متوفر* فعلاً:

```python
from aranorm import ProcessorRegistry, ProcessorNotFoundError

registry = ProcessorRegistry()
try:
    registry.get("does_not_exist")
except ProcessorNotFoundError as error:
    print(error)
```

الناتج (حقيقي):

```text
processor 'does_not_exist' is not registered. Available: <none>
```

بعد تسجيل معالج باسم `boom`، يبلغ فشل البحث نفسه عن `Available: boom`. السجل يخزّن **الأصناف** لا الكائنات — ‏`register(name, processor_class)` ثم `get(name)` يليه استدعاء الصنف للإنشاء. لمش إيضاح كامل انظر [development.md](development.md).

`NormalizationError` هو الشقيق الذي يُظهر فشل المعالجات *وقت التشغيل*. في الإصدار الحالي مواضع رفعه الداخلية هي المراحل المدعومة بالنماذج ([models.md](models.md)): فشل تحميل نموذج HuggingFace أو توليده يغلّف الاستثناء الأصلي بـ `raise ... from error`، فتحفظ سلسلة `__cause__` السبب الجذري للتسجيل.

---

## أخطاء الدفعات والسياسات الثلاث

هذه أكثر مساحة سوء فهم في المكتبة. ‏`BatchProcessingPolicy` لديها **ثلاثة أوضاع** والافتراضي هو `fail_fast`:

| الوضع | عند فشل عنصر | ما تحصل عليه |
|---|---|---|
| `fail_fast` (**الافتراضي**) | الاستثناء الأصلي ينتشر فوراً؛ بلا غلاف `BatchProcessingError` | الاستثناء الخام، مثل `InvalidTextError` |
| `collect` | الفشل يُسجَّل؛ المعالجة تستمر | في النهاية: `BatchProcessingError` مع بيانات وصفية كاملة |
| `skip` | الفشل يُسجَّل؛ المعالجة تستمر | قائمة نتائج **بدون** العناصر الفاشلة؛ بلا استثناء |

مُتحقَّق بدفعة تحتوي عنصراً خاطئاً (`123`):

```python
import aranorm

pipeline = aranorm.ArabicNormalizationPipeline.from_preset("standard")
texts = ["الســلام عليكم", 123, "كيف حالك"]

# 1. الافتراضي (fail_fast): استثناء خام يهرب
try:
    pipeline.process_batch(texts)
except aranorm.InvalidTextError as error:
    print(error)                              # text must be str, got int

# 2. collect: BatchProcessingError مع بيانات وصفية
try:
    pipeline.process_batch(texts, policy=aranorm.BatchProcessingPolicy(mode="collect"))
except aranorm.BatchProcessingError as error:
    print(error)                              # 1 item(s) failed during batch processing
    print(error.failed_indices)               # [1]
    print(error.errors)                       # {1: InvalidTextError('text must be str, got int')}
    print([r.normalized_text for r in error.results])   # ['السلام عليكم', 'كيف حالك']

# 3. skip: العناصر الفاشلة تُحذف بصمت
results = pipeline.process_batch(texts, policy=aranorm.BatchProcessingPolicy(mode="skip"))
print(len(results))                           # 2
```

ناتج `collect` حقيقي؛ الاستثناء يحمل ثلاثة حقول:

| الخاصية | النوع | المعنى |
|---|---|---|
| `failed_indices` | `list[int]` | فهارس المدخلات الفاشلة بصفر أساس، مرتبة |
| `errors` | `dict[int, Exception]` | الاستثناء الأصلي لكل فهرس فاشل |
| `results` | `list[NormalizationResult]` | نتائج العناصر التي نجحت |

`BatchProcessingError` *لا* يُرفع من `process_batch_retry` — تلك الطريقة لا ترفع أبداً عند فشل العناصر؛ بل تعيد `BatchRetryReport` (القسم التالي). ولا يُرفع من وضع `skip` في `process_iter` أيضاً. ولاحظ أن `process_batch_retry` يرفض `fail_fast` جذرياً برفع `ConfigurationError` (راجع §4).

---

## أنماط الاسترداد: on_error وتقرير إعادة المحاولة والتخطي

ثلاثة أنماط استرداد مُتحقَّقة. **النمط 1 — بديل `on_error`:** يستقبل رد النداء الثلاثية `(index, text, exception)`؛ أعِد *سلسلة* لإعادة محاولة العنصر بالنص البديل، أو `None` لتخطيه:

```python
import aranorm

pipeline = aranorm.ArabicNormalizationPipeline.from_preset("standard")

def coerce(index, text, exc):
    print(f"item {index} failed: {type(exc).__name__}: {exc}")
    return str(text) if text is not None else "بديل"

results = pipeline.process_batch(
    ["الســلامُ عليكم", None, "كيف حالك"], on_error=coerce
)
print([r.normalized_text for r in results])
```

الناتج (حقيقي):

```text
item 1 failed: InvalidTextError: text must be str, got NoneType
['السلام عليكم', 'بديل', 'كيف حالك']
```

**النمط 2 — إعادة محاولة مقيَّدة مع تقرير.** ‏`process_batch_retry` يعيد معالجة العناصر الفاشلة حتى `max_retries` مرة (0–10) ويعيد تقريراً بدل الرفع:

```python
report = pipeline.process_batch_retry(
    ["الســلامُ عليكم", 42, "كيف حالك"], max_retries=3
)
print([r.normalized_text for r in report.results])   # ['السلام عليكم', 'كيف حالك']
print(report.failed_indices)                          # [1]
print(report.retry_report)
```

الناتج (حقيقي):

```python
{'total_inputs': 3, 'max_retries': 3, 'retry_attempts': 3, 'recovered_count': 0}
```

`retry_attempts` يعد كل محاولة إعادة أُجريت فعلاً؛ `recovered_count` يعد العناصر التي نجحت في النهاية. خزّن `failed_indices` + `retry_report` في مخزن مهامك — الثنائي هو سجل التدقيق لـ«ما تعذرت معالجته ولماذا».

**النمط 3 — التخطي والمطابقة.** لمخطوطات تنظيف البيانات حيث فقدان 0.1% من الصفوف مقبول:

```python
results = pipeline.process_batch(texts, policy=aranorm.BatchProcessingPolicy(mode="skip"))
assert len(results) <= len(texts)   # العناصر الفاشلة محذوفة، والترتيب محفوظ
```

---

## الإلغاء: ProcessingCancelledError

إلغاء تعاوني عبر `CancellationToken` — يُفحص عند حدود الدفعات، أبداً في منتصف معالج. مُتحقَّق:

```python
import aranorm

pipeline = aranorm.ArabicNormalizationPipeline.from_preset("standard")
token = aranorm.CancellationToken()
token.cancel()
print(token.is_cancelled)         # True

try:
    pipeline.process_batch(["مرحبا", "سلام"], cancellation_token=token)
except aranorm.ProcessingCancelledError as error:
    print(error)                  # Processing was cancelled cooperatively
```

‏`token.raise_if_cancelled()` لا يفعل شيئاً حتى يُستدعى `cancel()`، ثم يرفع الاستثناء نفسه `ProcessingCancelledError("Processing was cancelled cooperatively")`. اربط معالج الإيقاف (SIGTERM أو إلغاء المهام) بـ `token.cancel()` وستتوقف الدفعات الجارية عند أول حد آمن؛ والنتائج المُسلَّمة مسبقاً محفوظة.

---

## أخطاء جلسات البث

طبقة البث القابلة للاستئناف ([streaming.md](streaming.md)) تفشل *بصوت مسموع* بدل الاستئناف على حالة خاطئة. الرسائل الأربع كلها حقيقية، مُفعَّلة بالتجربة:

| الحالة | الاستثناء | الرسالة |
|---|---|---|
| عملية أخرى تحمل القفل | `StreamingSessionConflictError` | `another process owns this streaming session` |
| JSON نقطة الحفظ تالف | `CheckpointError` | `cannot load checkpoint: Expecting property name enclosed in double quotes: line 1 column 3 (char 2)` |
| ملف المصدر عُدّل بين التشغيلات | `CheckpointError` | `source fingerprint does not match checkpoint` |
| إعداد المخطوطة تغيّر بين التشغيلات | `CheckpointError` | `pipeline fingerprint does not match checkpoint` |
| المصدر عُدّل **أثناء** التشغيل | `StreamingSourceChangedError` | `source file changed during streaming` |
| المصدر == الناتج == نقطة الحفظ | `ValueError` | `source, output, and checkpoint paths must be distinct` |

وصفة الاسترداد لكل حالة:

- **`StreamingSessionConflictError`** — مالك آخر حي. إما انتظر انتهاءه (يُفرج عن القفل عند الإغلاق) أو احذف ملف `.lock` متقادماً بعد التأكد من موت عملية المالك. لا تعطّل `lock_enabled` «لإصلاح» هذا أبداً.
- **`CheckpointError` (عدم تطابق البصمات)** — نقطة الحفظ سليمة لكنها تصف *مهمة مختلفة*. ابدأ من جديد: احذف نقطة الحفظ وملفات الناتج، ثم شغّل بلا `resume`. لا تعدّل JSON نقطة الحفظ يدوياً أبداً.
- **`CheckpointError` (JSON تالف)** — ملف نقطة الحفظ قُطّع أو عُدّل يدوياً. العلاج نفسه: احذف وأعد التشغيل؛ الصفوف المكتملة موجودة أصلاً في JSONL الناتج.
- **`StreamingSourceChangedError`** — التشغيل أُجهض؛ آخر نقطة حفظ ذرّية هي نقطة الاسترداد. أصلح المصدر أو استعده، ثم `run(resume=True)`.

مُحفِّز التعارض مُتحقَّق (القفل `flock` استشاري حقيقي بجوار نقطة الحفظ):

```python
import fcntl
import aranorm

lock_file = open(checkpoint_path + ".lock", "w")
fcntl.flock(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)   # محاكاة مالك آخر

session = aranorm.StreamingSession(
    pipeline=pipeline, source_path=src, output_path=out,
    checkpoint_path=cp, lock_enabled=True,
)
session.run()
# aranorm.exceptions.errors.StreamingSessionConflictError:
#   another process owns this streaming session
```

---

## IntegrationUnavailableError — الإضافات الاختيارية

يُرفع لحظة طلب خلفية اختيارية وحزمتها غير مثبتة. كل رسالة تتضمن أمر `pip install` الدقيق. الرسائل الست كلها مُتحقَّقة حياً: الأوليان لأن transformers/CAMeL مفقودتان فعلاً هنا، ورسائل pandas/nltk/spacy/datasets بتنفيذ مسارات الحراسة مباشرة (بمنع الاستيراد للحزم المثبتة في هذه البيئة):

| الاستدعاء | الرسالة |
|---|---|
| `aranorm.models.DialectIDModel().predict(...)` | `CAMeL Tools is not installed; use 'pip install aranorm[camel]'` |
| `aranorm.models.MSAModel("ac").predict(...)` | `Transformers is not installed; use 'pip install aranorm[ml]'` |
| تكامل pandas بلا pandas | `pandas is not installed. Run: pip install pandas` |
| تكامل كلمات توقف NLTK بلا nltk | `NLTK is not installed. Run: pip install nltk` |
| تكامل spaCy بلا spacy | `spaCy is not installed. Run: pip install spacy` |
| تصدير مجموعات HF بلا datasets | `HuggingFace `datasets` is not installed. Run: pip install datasets` |

```python
import aranorm
from aranorm import models

try:
    models.DialectIDModel().predict("شلونك")
except aranorm.IntegrationUnavailableError as error:
    print(error)   # CAMeL Tools is not installed; use 'pip install aranorm[camel]'
```

يرث أيضاً `RuntimeError`، ويُرفع **فقط عند الاستخدام الصريح** — استيراد `aranorm` لا يتطلب أي إضافة أبداً. لاحظ نقاط التفعيل: ‏`HuggingFaceNormalizer()` و`PandasNormalizer()` يرفعان عند البناء، ‏`DialectIDModel().predict()` / ‏`MSAModel().predict()` يرفعان عند أول استدعاء، ومهايئا NLTK/spaCy يرفعان عند طرق الدمج/الإثراء. وإن كانت الحزمة مثبتة لكن *بياناتها* مفقودة تحصل على خطأ الحزمة نفسها بدلاً من ذلك (مثلاً NLTK يرفع `LookupError: Resource stopwords not found` حتى تشغّل `nltk.download('stopwords')`). اكشف الميزات بمساعد صغير:

```python
def has_extra(name: str) -> bool:
    try:
        importlib.import_module(name)
        return True
    except ModuleNotFoundError:
        return False
```

---

## أخطاء المسارات المدعومة بالنماذج: NormalizationError وDialectDetectionError

استثناءان يُرفعان حصراً داخل المسارات المدعومة بالنماذج (HuggingFace / CAMeL Tools). مواضع رفعهما مُتحقَّقة في المصدر؛ وتفعيلهما حياً يتطلب تثبيت الإضافة المقابلة مع تنزيل نموذج حقيقي، لذا الرسائل أدناه مقتبسة من مسارات الشيفرة (`stages/dialect_norm.py` و`models/_transformers_model.py` و`stages/dialect_id.py` و`models/dialect_id_model.py`):

| الحالة | الاستثناء | نمط الرسالة |
|---|---|---|
| فشل تحميل نموذج transformers | `NormalizationError` | `failed to load model '<model_name>'` |
| فشل نموذج transformers وقت التوليد | `NormalizationError` | `failed to generate output with model '<model_name>'` |
| فشل تطبيع لهجي مدعوم بنموذج | `NormalizationError` | `model normalization failed for '<model_name>'` |
| فشل توقع لهجة CAMeL | `DialectDetectionError` | `CAMeL Tools could not identify the dialect` |
| رفع خطأ داخل توقع CAMeL في `DialectIDModel` | `DialectDetectionError` | `CAMeL Tools dialect prediction failed` |

كلاهما يغلّف الاستثناء الأصلي عبر `raise ... from error` — سجّل دائماً `traceback.print_exc()` أو `error.__cause__` لرؤية خطأ النموذج/PyTorch الأساسي. قاعدة سريعة: إن ذكرت الرسالة نموذجاً فهي `NormalizationError` أو `DialectDetectionError`؛ وإن ذكرت *حزمة مفقودة* فهي `IntegrationUnavailableError`.

---

## الاستثناءات المحجوزة: DataLoadError وProcessingTimeoutError

استثناءان مُصدَّران لا يملكان حالياً **أي موضع رفع داخلي** في الإصدار 1.16.2 — مُتحقَّق بفحص شجرة `src/` كاملة:

- `DataLoadError(AraNormError, IOError)` — مُعرَّف لإخفاقات تحميل ملفات البيانات. في الإصدار الحالي، ملفات البيانات المفقودة تظهر كـ `FileNotFoundError`/`OSError` عادية (وتلتقطها `except OSError` أيضاً، لأن `DataLoadError` يشارك تلك القاعدة عمداً).
- `ProcessingTimeoutError(AraNormError, RuntimeError)` — مُعرَّف لفرض ميزانيات الوقت. الشيفرات الحالية ترفع أخطاء عائلة `RuntimeError` العادية من طبقة HTTP بدلاً منه؛ ويبقى الصنف جزءاً من السطح القابل للالتقاط والثابت لشيفرات التغليف التي تريد فرض مواعيد نهائية:

```python
from aranorm.exceptions import ProcessingTimeoutError

class Deadline:
    """Wrap any call and translate wall-clock overruns into AraNorm's API."""
    def __init__(self, seconds: float) -> None:
        self._budget = seconds
    def guard(self, fn, *args, **kwargs):
        import signal
        def _timeout(signum, frame):
            raise ProcessingTimeoutError(f"processing exceeded {self._budget}s")
        old = signal.signal(signal.SIGALRM, _timeout)
        signal.alarm(int(self._budget))
        try:
            return fn(*args, **kwargs)
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, old)
```

موثَّق هنا لتبقى الشيفرات المولَّدة من أدوات الذكاء الاصطناعي *صحيحة* حتى معهما — كلاهما قابل للاستيراد، يرث القواعد الصحيحة، وقد يكتسب مواضع رفع في إصدارات قادمة دون أن يكون ذلك تغييراً جاسراً.

---

## أسطح أخطاء واجهة السطر

أوامر CLI الـ 44 تُبلّغ عن الإخفاقات على **stderr** بثلاثة شيفرات خروج. كلها مُتحقَّقة:

| شيفرة الخروج | المعنى | أمثلة حقيقية |
|---|---|---|
| `0` | نجاح | `aranorm normalize "الســلامُ عليكم"` ← على stdout ‏`السلام عليكم` |
| `1` | فشل تشغيلي | `Error: file not found: /nonexistent.txt` |
| `2` | خطأ استخدام/وسائط | `aranorm: error: argument command: invalid choice: 'bogus-command' (choose from normalize, stopwords, ...)` |

رسائل حقيقية أخرى، حرفياً:

```text
Error: file not found: /nonexistent.jsonl                     # batch --file مفقود، خروج 1
Error: streaming session failed: source file does not exist: /nonexistent.txt   # خروج 1
Error: invalid PipelineSpec: Invalid PipelineSpec JSON: Expecting value          # spec validate، خروج 1
Error: invalid PipelineSpec: Cannot inspect PipelineSpec file: [Errno 2] No such file or directory: '/nonexistent.json'   # خروج 1
```

أخطاء الاستخدام تطبع كتلة الاستخدام الكاملة من argparse أولاً، ثم الشكوى المحددة (`invalid choice: 'bogus'`، `the following arguments are required: --file/-f`، `unrecognized arguments: --analyzer`). تذكّر أن `version` **أمر فرعي** (`aranorm version` يطبع `aranorm 1.24.0`) وليس خيار `--version`. في السكربتات، تفرّع على شيفرات الخروج — نص stderr للبشر وقد يتغير بين الإصدارات الصغرى:

```bash
if ! aranorm batch --file "$INPUT" --output "$OUT"; then
  code=$?
  if [ "$code" -eq 2 ]; then echo "usage error - check flags"; else echo "runtime failure"; fi
  exit "$code"
fi
```

---

## أسطح أخطاء خادم HTTP

‏`aranorm serve` (و`create_server()`) يعيد كل فشل كمغلّف JSON موحّد — مُتحقَّق ضد خادم حي:

```json
{"schema_version": 1, "error": {"code": "<قابل للقراءة آلياً>", "message": "<مقروء بشرياً>"}}
```

| حالة HTTP | ‏`code` | المُحفِّز (مُتحقَّق) |
|---|---|---|
| `400` | `invalid_json` | المتن ليس UTF-8 JSON صالحاً |
| `400` | `missing_text` | `{"nope": 1}` — لا حقل `text` |
| `400` | `invalid_texts` | ‏`/v1/batch` بعنصر غير سلسلة في `texts` |
| `413` | `request_too_large` | متن يتجاوز الافتراضي 2 ميغابايت (`max_body_bytes`) |
| `415` | `unsupported_media_type` | ‏`Content-Type` ليس `application/json` |
| `422` | `invalid_text` | ‏`{"text": 123}` / ‏`{"text": "hi\u0000"}` (الرسالة نص `InvalidTextError`) |
| `404` | `not_found` | مسار مجهول |
| `200` | — | ‏`/health/live` ← `{"status":"live"}` |
| `200` | — | ‏`/health/ready` ← `{"status":"ready","ready":true,"generation":0,"config_fingerprint":"...","last_reload_error":null}` |

استجابة 422 مُتحقَّقة لبهايت صفرية:

```json
{"schema_version": 1, "error": {"code": "invalid_text", "message": "text contains a null byte"}}
```

قاعدة العميل: عامل شيفرات `4xx` كخطأ *منك* (شكل الحمولة) و`5xx` كفشل معالجة *على الخادم*؛ حقل `code` واجهة ثابتة، وحقل `message` ليس كذلك. فحوص صحة موازن الأحمال يجب أن تستخدم `/health/ready` — تتحول إلى `503` (بنفس المغلّف) أثناء إعادة تحميل زمن التشغيل.

---

## جدول القرار: الرسالة والمعنى والإجراء

| رأيت | تعني | افعل |
|---|---|---|
| `text must be str, got X` | سلسلة غير نصية وصلت إلى `process()` | اكتب/تحقق قبل المخطوطة؛ للدفعات استخدم `on_error` أو `skip` |
| `text contains a null byte` | ‏`\x00` داخل الحمولة | نظّف عند الاستقبال: `text.replace("\x00", "")` |
| `text length N exceeds maximum allowed length M` | تجاوز `ResourceLimits.max_text_length` | قسّم النص (انظر `utils.chunk_text`) أو ارفع الحد بوعي |
| `'x' is not a valid Preset/DialectTarget` | خطأ إملائي في سلسلة بناء | استخدم القوائم المُتحقَّقة في §5 |
| `Invalid mode 'x'. Choose from [...]` | خطأ إملائي في وضع كلمات التوقف | نفس الشيء — الرسالة تسرد القيم الصالحة |
| `processor 'x' is not registered. Available: ...` | خطأ إملائي أو إضافة غير محمّلة | راجع قائمة Available؛ تحقق من نقاط دخول الإضافات |
| `N item(s) failed during batch processing` | استخدمت سياسة `collect` | افحص `failed_indices` / `errors`؛ أعِد تشغيل الفاشل عبر `process_batch_retry` |
| `Processing was cancelled cooperatively` | رمزك أُلغي | مسار إيقاف متوقع — احفظ حالة نقطة الحفظ |
| `another process owns this streaming session` | جلسة متزامنة على نفس المسارات | انتظر المالك، أو نظّف `.lock` متقدماً |
| `source fingerprint does not match checkpoint` | المصدر عُدّل بين التشغيلات | احذف نقطة الحفظ والناتج، وأعد التشغيل من جديد |
| `pipeline fingerprint does not match checkpoint` | الإعداد تغيّر بين التشغيلات | نفس الشيء، أو ثبّت الإعداد |
| `source file changed during streaming` | تعديل أثناء التشغيل | استعد المصدر، ثم `run(resume=True)` من آخر نقطة حفظ |
| `... is not installed; use 'pip install aranorm[...]'` | إضافة اختيارية مفقودة | ثبّت الإضافة المقتبسة |
| `failed to load model 'x'` / `failed to generate output` | فشل خلفية النموذج | سجّل `__cause__`؛ افحص القرص/الشبكة/اسم النموذج |
| `Invalid PipelineSpec JSON` / `Unknown PipelineSpec field(s)` | ملف مواصفات تالف أو معدّل يدوياً | أعد التصدير بـ `pipeline.to_spec()` |
| `config_fingerprint does not match config` | إعداد عُدّل بعد البصمة | أعد توليد المواصفات؛ لا تعدّل البصمات أبداً |
| خروج CLI برمز 2 | خطأ استخدام | اقرأ كتلة argparse؛ أصلح الخيارات |
| مغلّف HTTP ‏4xx | خطأ في شكل الحمولة | أصلح الطلب؛ حقل `code` مفتاحك |
| مغلّف HTTP ‏5xx | فشل على الخادم | أعد المحاولة بتراجع متزايد؛ افحص سجلات الخادم |

---

## الممارسات المضادة

أنماط يجب ألا تولّدها أدوات الذكاء الاصطناعي أبداً:

1. **`except: pass` حول `process()`** — ابتلاع `AraNormError` يخفي فقدان البيانات في الدفعات. على الأقل سجّل `type(error).__name__` والرسالة.
2. **التقاط `ValueError` حين تقصد `InvalidTextError`** — الالتقاط الواسع يبتلع أيضاً أخطاء `ValueError` العادية من §5 التي تدل على مشاكل إعداد. التقط الصنف المحدد حيث يوجد رد موجَّه.
3. **افتراض أن سياسة الدفعات الافتراضية تجمع الإخفاقات** — الافتراضي `fail_fast`؛ عنصر خاطئ واحد يُجهض الدفعة كلها. مرّر `BatchProcessingPolicy` صريحاً في الشيفرات الإنتاجية.
4. **تغليف كل استدعاء بـ `try` عارٍ داخل رد نداء `on_error`** — استثناء داخل `on_error` نفسه ينتشر ويقتل الدفعة. أبقِ رد النداء بسيطاً.
5. **تعديل JSON نقاط الحفظ أو المواصفات يدوياً** — التحقق بالبصمات سيرفضه (`CheckpointError`/`ConfigurationError`)؛ أعد التوليد برمجياً بدلاً من ذلك.
6. **إعادة محاولة `IntegrationUnavailableError`** — تثبيت الحزم وقت التشغيل فعل نشر لا إعادة محاولة. أفشل الحاوية وأصلح الصورة.
7. **تحليل نص stderr للتحكم بالتدفق** — الرسائل موجهة للبشر؛ استخدم شيفرات الخروج (0/1/2).
8. **معاملة `PluginDiscoveryFailure` كاستثناء** — إنه كائن تقرير؛ مشاكل الاكتشاف لا ترفع استثناءات.
9. **افتراض أن `DataLoadError`/`ProcessingTimeoutError` شيفرة ميتة** — كلاهما مُصدَّر وقابل للالتقاط ومحجوز؛ التقاطهما يبقي شيفرات التغليف متوافقة مستقبلاً (راجع §13).

---

## أين تذهب بعد ذلك

- [الأمان والتصلّب](security.md) — نموذج التهديد خلف هذه الأخطاء، بما فيه ضمانات عدم تسرّب السجلات
- [البث](streaming.md) — الجلسات القابلة للاستئناف ونقاط الحفظ والبصمات بتفصيل
- [الإعداد](configuration.md) — كل حقل وقالب وقاعدة تحقق
- [الخادم](server.md) — واجهة HTTP التي ينتمي إليها مغلّفات الأخطاء هذه
- [docs/error-handling.md](../error-handling.md) — هذا الدليل بالإنجليزية
