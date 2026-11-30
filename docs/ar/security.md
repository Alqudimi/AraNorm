# دليل الأمان والتحصين

> **النسخة الإنجليزية:** [Security & Hardening Guide](../security.md)

يعالج AraNorm **نصوصاً غير موثوقة بحكم التصميم** — منشورات وسائل التواصل، وتعليقات المستخدمين، ومستندات مجمَّعة من الويب. يشرح هذا الدليل نموذج التهديد (threat model) لمكتبة تطبيع النصوص، والحمايات الموجودة فعلاً في الشيفرة (مع الاختبارات التي تثبتها)، وهرمية الاستثناءات التي ينبغي أن تعالجها، وكيف تنشر خدمة HTTP الاختيارية بأمان.

إذا وجدت ثغرة (vulnerability)، فانتقل مباشرة إلى [الإبلاغ عن الثغرات](#الإبلاغ-عن-الثغرات) — لا تفتح مسألة عامة.

---

## جدول المحتويات

1. [نموذج التهديد](#نموذج-التهديد)
2. [الحمايات في المكتبة](#الحمايات-في-المكتبة)
3. [هرمية الاستثناءات](#هرمية-الاستثناءات)
4. [تحصين الخادم](#تحصين-الخادم)
5. [سياسة التبعيات](#سياسة-التبعيات)
6. [نظافة الأسرار في التكامل المستمر](#نظافة-الأسرار-في-التكامل-المستمر)
7. [الإبلاغ عن الثغرات](#الإبلاغ-عن-الثغرات)
8. [قائمة تحقق أمان النشر](#قائمة-تحقق-أمان-النشر)

---

## نموذج التهديد

تجلس مكتبة التطبيع في مطلع مسار البيانات، وتُغذَّى عادة مباشرة بمحتوى المستخدمين النهائيين: التغريدات، والتعليقات، ورسائل المحادثة، والمستندات المجمَّعة. لا يحتاج المهاجمون إلى «استغلال» مكتبة كهذه بالمعنى الكلاسيكي — يكفي أن تُسلَّم مدخلاً يجعلها تستهلك ذاكرة غير محدودة، أو تحرق المعالج، أو تسرِّب النص نفسه الذي ائتُمنت على معالجته. لذا يتركز وضع الأمان لدى AraNorm على أربعة أسئلة: *أي شكل من المدخلات مقبول*، و*كم تكلفة الطلب الواحد على الأكثر*، و*ما الذي يغادر العملية في السجلات والقياسات*، و*ما الملفات التي يُسمح للطبقات طويلة العمر بلمسها*.

وبشكل ملموس:

| التهديد | ناقل الهجوم | جواب AraNorm |
|---|---|---|
| شكل المدخل غير الموثوق | مدخلات غير نصية، محارف صفرية (null)، أطوال عبثية | `validate_text()` + `ResourceLimits` يرفضان قبل المعالجة (انظر أدناه) |
| ReDoS (حرمان الخدمة بالتعبيرات النمطية) | سلاسل عدائية تُطلق تراجعاً كارثياً | أنماط مجمَّعة مسبقاً زمنها خطي فقط؛ اختبارات انحدار عدائية |
| استنزاف الموارد | نصوص ضخمة، دفعات ضخمة، مجموعات خيوط غير محدودة | حدود صارمة على طول النص وحجم الدفعة وعدد العمال، مفروضة **قبل** إنشاء المنفِّذ (executor) |
| تسرب البيانات إلى السجلات/القياسات | نص يحمل أسراراً يردده القياس أو الوصف التشغيلي | القياسات لا تحوي سوى عدادات/إعدادات — بعقد اختبار تضمن عدم تضمين النص المصدر أبداً |
| اجتياز المسارات / هجمات الملفات | `source_path`/`output_path` خبيثة في طلبات المعالجة المتدفقة | حصر ضمن `streaming_root`، ورفض التناصر عبر symlinks، وكتابة نقاط تفتيش ذرّية |
| ملفات إعدادات/مواصفات/نقاط تفتيش خبيثة | JSON عبثي يُسلَّم إلى `from_file()` أو `PipelineSpec` أو استئناف | إصدارات مخططات صارمة، ورفض الحقول المجهولة، وقيود أحجام ملفات، والتحقق بالبصمات |
| سلسلة التوريد | تبعيات مخترقة | صفر تبعيات إلزامية؛ حزم إضافية اختيارية مثبَّتة عند أدنى إصدارات؛ Dependabot أسبوعي |
| تنفيذ الشيفرة | نص يصبح شيفرة بطريقة ما | لا `eval()`/`exec()`/`subprocess`/`os.system` في أي مكان من `src/` (متحقق منه بـ grep) |

## الحمايات في المكتبة

### حدود حجم المدخلات (ResourceLimits)

يحمل كل خط معالجة صنف بيانات `ResourceLimits` (`src/aranorm/core/config.py`) بقيم **افتراضية منتهية**، بحيث لا يمكن للمدخل غير الموثوق أن يخلق بصمت ضغط معالج أو ذاكرة أو خيوط غير محدود:

| الحد | الافتراضي | المعنى |
|---|---|---|
| `max_text_length` | `1_000_000` نقطة ترميز | الحد الأقصى لطول النص المقبول (`None` فقط لأعباء العمل الموثوقة المُدارة صراحةً) |
| `max_batch_size` | `10_000` عنصراً | الحد الأقصى لحجم الدفعة لـ `process_batch` / `process_iter` |
| `max_workers` | `64` | الحد الأقصى لعمال مجموعة الخيوط |
| `reject_null_bytes` | `True` | رفض محارف `\x00` المضمَّنة |

يُتحقق من الأربعة كلها عند البناء (`__post_init__` يرفض الصفر والسوالب والقيم المنطقية المتنكرة في هيئة أعداد صحيحة والأعلام غير المنطقية)، وترفض `ResourceLimits.from_dict()` المفاتيح المجهولة حتى لا يستطيع خطأ كتابي في ملف إعدادات تعطيل حد بصمت. تحوِّل `validate_text()` في `src/aranorm/utils/validators.py` الانتهاكات إلى `InvalidTextError` **قبل** تشغيل أي معالج:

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

تُفرض حدود الدفعات والعمال *قبل* إنشاء منفِّذ الخيوط — رسالتا الخطأ هما `batch_size cannot exceed configured maximum N` و`n_workers cannot exceed configured maximum N`، وتفرض الواجهة اللامترابطة (`process_batch_async`) الحد نفسه. يثبِّت `tests/test_security_hardening.py` و`tests/test_round5_security.py` كل ذلك عقوداً قابلة للتنفيذ.

### سلوك محدود للتعبيرات النمطية (الدفاع ضد ReDoS)

تعيش جميع أنماط التنظيف في `src/aranorm/utils/patterns.py` كثوابت `re.compile` على مستوى الوحدة — الروابط، والبريد، والإشارات، والوسوم، وHTML، والترقيم المكرر، والمسافات، والعربيزي. وهي عمداً استبدالات خطية بسيطة بلا مكمِّمات متداخلة يمكن أن تتراجع تراجعاً كارثياً.

يُجري اختبار الانحدار `test_security_sensitive_regexes_finish_on_adversarial_inputs` الأنماط الخمسة جميعها على سلسلة عدائية من 80,000 محرف (`<`×20k + `@`×20k + `#`×20k + `a`×20k) ويؤكد الاكتمال ضمن حد سخي لـ 2 ثانية في التكامل المستمر. يوسِّع `scripts/security_audit.py` القياس نفسه إلى أحجام 1k/5k/10k/20k لجميع الأنماط الستة ويطبع تقرير أزمنة بصيغة JSON — شغِّله بعد لمس أي نمط:

```bash
python scripts/security_audit.py
```

### الإلغاء لا الإنهاء

يمكن إيقاف مهام الدفعات الطويلة **تعاونياً** باستخدام `CancellationToken` (`src/aranorm/core/contracts.py`). يُراعى الإلغاء بين عناصر المدخلات وعند حدود دفعات آمنة؛ ولا يقاطع AraNorm أبداً خيط عامل بالقوة في منتصف معالج:

```python
from aranorm import CancellationToken

token = CancellationToken()
token.cancel()                      # from another thread, or on a signal
token.is_cancelled                  # True
token.raise_if_cancelled()          # raises ProcessingCancelledError
```

### لا تنفيذ ديناميكي، لا شبكة، لا أسرار

خصائص متحقَّق منها للمكتبة النواة (مؤكدة في `SECURITY.md` وقابلة لإعادة التحقق بأمر `grep -rE "eval\(|exec\(|subprocess|os\.system" src/` الذي لا يعيد شيئاً):

- **لا `eval()` ولا `exec()` ولا توليد شيفرة ديناميكي.**
- **لا استدعاءات شبكية** — كل المعالجة في الذاكرة بحتة.
- **لا كتابة ملفات** في خط المعالجة النووي (طبقة المعالجة المتدفقة لا تكتب إلا الملفات التي تشير إليها صراحةً).
- **لا أسرار** — لا يتعامل AraNorm نفسه مع بيانات اعتماد أو رموز أو بيانات حساسة أبداً.
- **مسارات البيانات المدمجة غير قابلة للتحكم من المستخدم** — ملفات الكلمات الوقفية والخرائط تُحل نسبياً إلى مجلد الحزمة المثبَّت، لا إلى مدخل المستدعي.

### القياسات لا تحمل نصك أبداً

تُبنى لقطات القياسات والأوصاف التشغيلية من العدادات والإعدادات فقط. يعالج `test_round5_security.py` نصاً عدائياً (يحتوي `</script>` وعلامات اقتباس وسلسلة علامة مزروعة) ويؤكد أن العلامة لا تظهر في **أي** تسلسل للقياسات، وأن `configuration_fingerprint()` بصمة SHA-256 ثابتة من 64 محرفاً سداسياً عشرياً لا تتغير بحسب النص المعالَج — البصمات تُعرِّف *الإعدادات*، لا المحتوى أبداً.

### استمرارية محدودة ومتحقق منها (المعالجة المتدفقة والمواصفات)

تضيف طبقتا المعالجة المتدفقة القابلة للاستئناف والنشر دفاعاتهما الخاصة:

- تحمل **نقاط التفتيش** إصدار مخطط (`CHECKPOINT_SCHEMA_VERSION = 1`) وسقف حجم (`DEFAULT_CHECKPOINT_MAX_BYTES` = 1 MiB)؛ وتُكتب ذرّياً (ملف مؤقت → fsync → `os.replace`) ويُتحقق من إصدارها ومساراتها وبصمة SHA-256 للمصدر وبصمة الإعداد وإزاحة المخرج قبل قبول أي استئناف.
- **كشف تغيّر المصدر**: تُتحقق بصمة خفيفة عند حدود الدفعات الآمنة؛ والمصدر المتغيّر يرفع `StreamingSourceChangedError` بدلاً من إفساد المخرج بصمت.
- **قفل الكاتب الواحد**: مع `lock_enabled=True` يحرس قفلٌ استشاري غير حاجب نقطةَ التفتيش؛ والمالك المنافس يحصل على `StreamingSessionConflictError`.
- **تناغم المُنتَجات**: المسارات المتطابقة للمصدر/المخرج/نقطة التفتيش — بما في ذلك عبر symlinks — تُرفض قبل فتح أي ملف للكتابة، بحيث لا تستطيع `output_path` سيئة اقتطاع المصدر أو تدمير التقدم.
- **سقف حجم المدخل**: `max_input_bytes` (الافتراضي 1 GiB، قابل للضبط عبر `--max-input-bytes` في الواجهة) يحد مصدر المعالجة المتدفقة.
- **مواصفات خط المعالجة** (`PipelineSpec`) مسنَدة الإصدار (`PIPELINE_SPEC_SCHEMA_VERSION = 1`)، ومسقوفة عند `DEFAULT_MAX_SPEC_BYTES` = 1 MiB، وترفض الحقول المجهولة، ويُتحقق منها مقابل بصمة إعداد SHA-256 قونونية بعد إعادة البناء — المواصفة العبثية تفشل في التحقق بدلاً من إنتاج خط معالجة غامض. ولا تُعاد أبداً بناء الإضافات المثبَّتة بصمت من البيانات الوصفية للمواصفة.

### نظافة ملفات الإعدادات

تقبل `PipelineConfig.from_file()` الامتدادات `.json` و`.yaml` و`.yml` فقط — أي شيء آخر يرفع `ValueError` قبل تحليل أي بايت. وبعد التحليل، ترفض `from_dict()` أسماء الحقول المجهولة ("Unknown PipelineConfig field(s): …")، لذا لا يستطيع خطأ كتابي في الإعدادات قلب علم ذي صلة بالأمان بصمت: إما أن المفتاح موجود أو أن التحميل يفشل بصوت عالٍ. القواعد التشغيلية المترتبة على ذلك:

- اجعل ملفات الإعدادات والمواصفات **مملوكة وقابلة للكتابة لحساب الخدمة وحده** — أي قادر على تحريرها يستطيع إعادة ضبط حدود الموارد أو تفعيل نقاط نهاية المعالجة المتدفقة.
- فضِّل `PipelineSpec` المسنَد الإصدار والمتحقق بالبصمة على ملفات الإعدادات الخام عند ترقية الإعدادات بين البيئات؛ فمسار إعادة البناء لديه يعيد التحقق من كل شيء.

### الإلغاء وسياسات الفشل عملياً

تحدد حدود الموارد *ما* يدخل خط المعالجة؛ وتحدد واجهات الدفعات *ما يحدث حين تسوء الأمور* داخله. اجمعهما في حلقة معالجة دفاعية:

```python
from aranorm import (
    ArabicNormalizationPipeline,
    BatchProcessingPolicy,
    CancellationToken,
    PipelineConfig,
    ResourceLimits,
)
from aranorm.exceptions import BatchProcessingError, ProcessingCancelledError

pipeline = ArabicNormalizationPipeline(
    PipelineConfig(
        preset="standard",
        resource_limits=ResourceLimits(
            max_text_length=100_000,   # per-item ceiling
            max_batch_size=1_000,      # per-call ceiling
            max_workers=8,             # thread ceiling
            reject_null_bytes=True,    # drop embedded NULs loudly
        ),
    )
)

# fail_fast (default): first error aborts the batch
# collect: process everything, then raise once with .failed_indices / .errors
# skip: tolerate failures, yield successes and fallbacks
results = pipeline.process_batch(texts, batch_size=500, n_workers=8)

try:
    for result in pipeline.process_iter(texts, batch_size=100, cancellation_token=token):
        handle(result)
except ProcessingCancelledError:
    pass  # clean cooperative stop — safe to checkpoint and exit
except BatchProcessingError as error:
    retry_only(error.failed_indices, error.errors)
```

يُتحقق من الإلغاء بين العناصر وعند حدود الدفعات الآمنة، فلا يترك تشغيل ملغى دفعة نصف مكتوبة خلفه أبداً — وهو الرفيق الطبيعي لنقاط تفتيش `StreamingSession`.

### تحقَّق من الادعاءات بنفسك

الضمانات أعلاه ليست نثراً — إنها مثبتة باختبارات وقابلة للـ grep في المصدر:

```bash
# No dynamic code execution anywhere in the package
rg -n "eval\(|exec\(|subprocess|os\.system" src/     # → no matches

# The resource-boundary and telemetry contracts
python -m pytest tests/test_security_hardening.py tests/test_round5_security.py -v

# Adversarial regex timing report (1k/5k/10k/20k sizes × six patterns)
python scripts/security_audit.py

# ReDoS regression bound: all cleaning patterns over 80,000 hostile chars
python -m pytest tests/test_security_hardening.py -k adversarial
```

## هرمية الاستثناءات

تشتق جميع الأخطاء من `AraNormError` (`src/aranorm/exceptions/errors.py`) وتُصدَّر من `aranorm.exceptions` ومن حزمة `aranorm` العلوية معاً. امسك `AraNormError` لحد واحد جامع، أو الأصناف المحددة للمعالجة الدقيقة:

| الاستثناء | يرث من | متى يُطلق | كيف تعالجه |
|---|---|---|
| `AraNormError` | `Exception` | لا يُرفع مباشرة أبداً — جذر الهرمية | حد واحد جامع |
| `InvalidTextError` | `AraNormError`، `ValueError` | المدخل ليس `str`، أو يتجاوز `max_text_length`، أو يحوي محرفاً صفرياً بينما `reject_null_bytes=True` | ارفض الطلب (HTTP 422 في الخادم المدمج) |
| `ConfigurationError` | `AraNormError`، `ValueError` | إعداد خط معالجة غير صالح/غير متسق (مثلاً نطاق `dialect_aware` بلا رموز لهجات) | أصلح الإعداد؛ يكشفه `PipelineConfig.validate()` |
| `NormalizationError` | `AraNormError` | معالج لا يستطيع تطبيع مدخله | غلِّف لكل عنصر؛ استخدم سياسات فشل الدفعات |
| `DialectDetectionError` | `AraNormError` | فشل تحديد اللهجة | ارجع إلى تصنيف افتراضي |
| `ProcessorNotFoundError` | `AraNormError`، `LookupError` | اسم معالج مطلوب غير مسجل | تحقق من `registry.names()`؛ الرسالة تعدّد المعالجات المتاحة |
| `IntegrationUnavailableError` | `AraNormError`، `RuntimeError` | طُلب تكامل اختياري (pandas أو spaCy أو NLTK أو HuggingFace) ومكتبته غائبة | ثبِّت الحزمة الإضافية المقابلة أو تتدهور برشاقة |
| `ProcessingTimeoutError` | `AraNormError`، `RuntimeError` | عملية معالجة تتجاوز ميزانية زمنها | جزء من عقد الميزانية الزمنية العام؛ أعد المحاولة أو تخلَّ من الحمل |
| `ProcessingCancelledError` | `AraNormError`، `RuntimeError` | إلغاء تعاوني أوقف دفعة (`CancellationToken`) | تعامل معه كإيقاف نظيف لا كفشل |
| `DataLoadError` | `AraNormError`، `IOError` | تعذر تحميل ملف بيانات مدمج مطلوب | أعد تثبيت الحزمة؛ تحقق من سلامة التثبيت |
| `BatchProcessingError` | `AraNormError` | فشل عنصر دفعة أو أكثر؛ يحمل `failed_indices` و`errors` و(في ظل سياسة `collect`) `results` جزئية | افحص `.failed_indices` / `.errors`؛ أعد المحاولة للفشلات فقط |
| `StreamingSessionError` | `AraNormError`، `RuntimeError` | جلسة قابلة للاستئناف لا يمكن أن تكمل بأمان | افحص نقطة التفتيش؛ عادة أعد التشغيل أو الاستئناف |
| `CheckpointError` | `StreamingSessionError`، `ValueError` | البيانات الوصفية لنقطة التفتيش ناقصة أو مشوهة أو غير متوافقة | ارمِ نقطة التفتيش وأعد التشغيل |
| `StreamingSessionConflictError` | `StreamingSessionError` | عملية أخرى تملك قفل الجلسة | أوقف المالك الآخر، أو انتظر |
| `StreamingSourceChangedError` | `StreamingSessionError` | تغيّر ملف المصدر أثناء التشغيل | أعد التحقق من المصدر؛ أعد تشغيل الجلسة |

## تحصين الخادم

`aranorm.server` خدمة HTTP صغيرة من المكتبة القياسية (`ThreadingHTTPServer`). وهي **اختيارية التفعيل (opt-in)**: استيراد AraNorm لا يبدأ مستمعاً أبداً، والوحدة مصممة للجلوس خلف وكيل عكسي (reverse proxy) إنتاجي يملك TLS والمصادقة وتحديد المعدل (rate limiting).

الافتراضيات المهمة:

| الضابط | الافتراضي | ملاحظات |
|---|---|---|
| عنوان الربط | `127.0.0.1` (المنفذ `8765`) | استرجاع (loopback) فقط فور التثبيت؛ لا يُوصل إليه إلا محلياً |
| الحد الأقصى لجسم الطلب | `DEFAULT_MAX_BODY_BYTES = 2_000_000` | الأجسام الأكبر تحصل على `413 request_too_large` |
| Content-Type | يجب أن يكون `application/json` | أي شيء آخر يحصل على `415 unsupported_media_type` |
| Content-Length | مطلوب | المفقود/غير الصالح يحصل على `411 length_required` |
| فك ترميز الجسم | كائن JSON صارم بترميز UTF-8 | الحمولات السيئة تحصل على `400 invalid_json` / `invalid_payload` |
| `/v1/stream` | **معطَّلة** | اختيارية التفعيل فقط (`--streaming-enabled`)، لأن حمولتها تُسمّي مسارات نظام ملفات محلية |
| الاستجابات | `Cache-Control: no-store` | النص المطبَّع لا يُخزَّن مؤقتاً لدى الوسطاء أبداً |

نقاط النهاية: `GET /health/live` و`GET /health/ready` و`GET /v1/describe` و`POST /v1/normalize` و`POST /v1/batch`، والاختيارية التفعيل `POST /v1/stream`.

عندما تفعِّل `/v1/stream`، اضبط **دائماً** `--streaming-root` (أو `streaming_root=`): عندئذ يحل الخادم كل مسار مطلوب بـ `realpath` ويحصره تحت ذلك المجلد الموجود، رافضاً الاجتياز والإفلات عبر symlinks بخطأ `403 stream_path_forbidden`. وترجع حالات التعارض وتغيّر المصدر باستجابات `409` محدودة (`stream_conflict` و`stream_source_changed`) بدلاً من آثار تكديس؛ وتنهار بقية أخطاء النطاق إلى `422 invalid_request`، والفشلات غير المتوقعة إلى `500 internal_error` عام لا يردد الدواخل أبداً.

```bash
# Safe local serving pattern
aranorm serve --host 127.0.0.1 --port 8765 \
  --max-body-bytes 2000000

# If you expose the streaming endpoint, jail it:
aranorm serve --streaming-enabled --streaming-root /srv/aranorm-streams
```

**توصيات الوكيل العكسي.** أنهِ TLS عند الوكيل؛ وأضف المصادقة والتفويض هناك (الخادم المدمج لا يملكهما)؛ وطبِّق تحديد المعدل لكل عميل؛ وسقِّف أحجام الأجسام مجدداً عند الوكيل (`client_max_body_size` في nginx مثلاً) كدفاع في العمق؛ وقيِّد مجلدات المصدر/المخرج التي يجوز للخدمة لمسها. يغطي [دليل النشر](deployment.md) الطوبولوجيا الكاملة، ويوثق دليل [الخادم](server.md) عقود الواجهة البرمجية.

## سياسة التبعيات

تثبيت الحزمة النواة يتم **بصفر تبعيات إلزامية** (`dependencies = []` في `pyproject.toml`) — أصغر سطح سلسلة توريد ممكن. الحزم الإضافية الاختيارية لا توجد إلا عندما تختارها:

| الحزمة الإضافية | ما تضيفه |
|---|---|
| `camel` | `camel-tools>=1.5.0` (تحديد لهجة قائم على النماذج) |
| `ml` | `transformers>=4.30.0`، `torch>=2.0.0`، `sentencepiece>=0.1.99` |
| `full` | camel-tools وpyarabic وtnkeeh وtahdheeb وtransformers وtorch وsentencepiece وemoji وregex وtqdm (كلها بإصدارات دنيا) |
| `quality` / `dev` | حزم اختبار وأدوات فقط — لا تثبَّت في الإنتاج أبداً |

كما يوجّه `SECURITY.md` لبيئات التبعيات الاختيارية: ثبِّت إصدارات التبعيات في الإنتاج، وراجع التحذيرات الأمنية لتلك الحزم باستقلال، وشغِّل `pip audit` أو `safety check` في التكامل المستمر لديك. لا يشحن AraNorm نفسه ملف قفل (lockfile) لأنه لا توجد تبعيات إلزامية ليقفلها.

**Dependabot** (`.github/dependabot.yml`، إصدار الضبط 2) يفحص منظومة `github-actions` وتبعيات `pip` معاً أسبوعياً، بتحديثات مجمَّعة تبقى طلبات الدمج قابلة للمراجعة.

## نظافة الأسرار في التكامل المستمر

ينشر خط أنابيب الإصدار بـ**رمز PyPI API محصور بالمشروع مخزَّن كسر GitHub Actions باسم `PYPI_API_TOKEN`** — مشفَّر في التخزين لدى GitHub، ولا يُطبع في السجلات أبداً (تُحجب الأسرار تلقائياً)، ويمكن استبداله من إعدادات المستودع في أي وقت:

- كل عملية سحب (checkout) في `release.yml` تستخدم `persist-credentials: false`، فلا يرى البناء بيانات اعتماد git للمستودع أبداً.
- الإذن على مستوى سير العمل هو الامتياز الأدنى `contents: read`.
- مهمة `publish-to-pypi` وحدها — داخل بيئة `pypi` المحمية، التي يمكن ضبطها لاشتراط موافقة يدوية — تقرأ السر، ولا يُمرَّر أبداً إلى أي مهمة أخرى.
- لا يجري النشر إلا عند دفع الوسوم (tag) (`if: startsWith(github.ref, 'refs/tags/')`) وفقط بعد بناء المُنتَجات وفحصها بـ `twine check` واختبار دخانها من تثبيت معزول.

الانضباط نفسه ينطبق على سير عمل `Quality`: أذونات للقراءة فقط، بلا أسرار، بلا رموز. يمر بك [دليل المطور](development.md#عملية-الإصدار) عبر خط الأنابيب الكامل.

## الإبلاغ عن الثغرات

من [SECURITY.md](../../SECURITY.md) الخاص بالمشروع:

- **لا تفتح مسألة GitHub عامة للثغرات الأمنية.**
- أبلغ سراً عبر زر **"Report a vulnerability"** في GitHub على [تبويب الأمان](https://github.com/Alqudimi/AraNorm/security) الخاص بالمستودع، أو بمراسلة المشرف مباشرة بالبريد. أدرج وصفاً، وخطوات إعادة الإنتاج، وتقييماً للأثر، وأي تخفيفات مقترحة.
- ستتلقى **إقراراً خلال 48 ساعة** و**رداً كاملاً خلال 7 أيام**.

الجدول الزمني للإفصاح:

| اليوم | الإجراء |
|---|---|
| 0 | استلام التقرير |
| 1–2 | إرسال الإقرار إلى المبلِّغ |
| 3–7 | التقييم الأولي والفرز |
| 7–30 | تطوير الإصلاح واختباره |
| 30 | إصدار الإصلاح وطلب CVE (إن انطبق) |
| 30+ | الإفصاح العام، بتنسيق مع المبلِّغ |

الإصدار المُنشر الأخير وحده يتلقى تحديثات الأمان — أبقِ عمليات النشر محدثة.

## قائمة تحقق أمان النشر

راجع هذه القائمة قبل كشف أي خدمة مدعومة بـ AraNorm:

- [ ] تثبيت النواة وحدها (`pip install aranorm`) إلا إذا لزمت حزمة إضافية فعلاً
- [ ] مراجعة `ResourceLimits` لعبء عملك (`max_text_length` و`max_batch_size` و`max_workers` و`reject_null_bytes`)
- [ ] ربط الخادم بـ loopback خلف وكيل عكسي يملك TLS
- [ ] فرض المصادقة + التفويض عند الوكيل
- [ ] ضبط تحديد المعدل وسقوف حجم الطلبات عند الوكيل
- [ ] ضبط `--max-body-bytes` بما لا يتجاوز الحاجة (الافتراضي 2,000,000)
- [ ] ترك `/v1/stream` معطلة، أو حصرها بـ `--streaming-root` في مجلد مخصص
- [ ] ملفات الإعدادات/المواصفات (`--config` و`--spec`) مملوكة وقابلة للكتابة لحساب الخدمة وحده
- [ ] حماية مصادر المعالجة المتدفقة من التغيّر أثناء التشغيل والكتابة المتزامنة (تفعيل قفل الجلسة)
- [ ] توصيل `CancellationToken` بمسار الإيقاف لديك للدفعات الطويلة
- [ ] تثبيت التبعيات الاختيارية عند إصدارات محددة؛ تشغيل `pip audit` (أو `safety check`) في التكامل المستمر
- [ ] التحقق من أن السجلات والقياسات لا تحمل سوى عدادات/إعدادات — لا النص المصدر أبداً
- [ ] تحديث النشر إلى أحدث إصدار منشور

أدلة ذات صلة: [النشر](deployment.md) للطوبولوجيا الكاملة للتقديم، و[الخادم](server.md) لواجهة HTTP، و[المعالجة المتدفقة](streaming.md) للجلسات بنقاط التفتيش، و[استكشاف الأخطاء وإصلاحها](troubleshooting.md) لتشخيص الأخطاء أعلاه.
