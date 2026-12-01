# دليل النشر الإنتاجي

> **النسخة الإنجليزية:** [Production Deployment Guide](../deployment.md)

**AraNorm v1.17.0** · خدمة HTTP · `PipelineRuntime` · إعادة التحميل الحي (hot reload) · الحاويات

يأتي AraNorm بكل ما يلزم لتقديم التطبيع العربي في الإنتاج باستخدام مكتبة
Python القياسية فقط — دون إطار عمل ويب، ودون وسيط رسائل، ودون قاعدة
بيانات. يغطي هذا الدليل مستويات النشر (deployment) الثلاث، بترتيب تصاعدي
في التعقيد التشغيلي:

1. **التضمين (Embed)** — استورد خط المعالجة (pipeline) إلى تطبيقك أو
   عامل (worker) خاص بك.
2. **التقديم (Serve)** — شغِّل خدمة HTTP المدمجة (`aranorm serve`) خلف
   خادم وكيل عكسي (reverse proxy).
3. **إدارة الإعدادات** — قُد خدمة طويلة العمر بملفات `PipelineConfig` /
   `PipelineSpec` مسنَدة الإصدار، مع إعادة تحميل حي ذرّية (atomic hot
   reload)، وتقارير صحة واعية بالتدهور.

يغطي الدليلُ المرافق [دليل المعالجة المتدفقة (streaming)](streaming.md)
اهتماماً رابعاً — المعالجة الدفعية المقاومة للأعطال للملفات الكبيرة —
بما في ذلك نقطة النهاية (endpoint) الاختيارية التفعيل
`POST /v1/stream`.

---

## جدول المحتويات

1. [المستوى 1 — التضمين داخل تطبيق](#المستوى-1--التضمين-داخل-تطبيق)
2. [المستوى 2 — خدمة HTTP](#المستوى-2--خدمة-http)
   - [تشغيل الخادم](#تشغيل-الخادم)
   - [مرجع نقاط النهاية](#مرجع-نقاط-النهاية)
   - [جولة موثقة عبر curl](#جولة-موثقة-عبر-curl)
   - [خريطة الأخطاء](#خريطة-الأخطاء)
   - [فحوص الصحة لأدوات التنسيق](#فحوص-الصحة-لأدوات-التنسيق)
   - [التدهور الرشيق](#التدهور-الرشيق)
3. [المستوى 3 — إدارة الإعدادات](#المستوى-3--إدارة-الإعدادات)
   - [ملفات `PipelineConfig`](#ملفات-pipelineconfig)
   - [`PipelineSpec` — خطوط معالجة محمولة ومبصمة](#pipelinespec--خطوط-معالجة-محمولة-ومبصمة)
   - [اللقطات](#اللقطات)
   - [إعادة التحميل الحي الذرية](#إعادة-التحميل-الحي-الذرية)
4. [التوسع](#التوسع)
5. [تحصين الأمان](#تحصين-الأمان)
6. [وصفة Docker](#وصفة-docker)
7. [المراقبة](#المراقبة)
8. [دليل التشغيل](#دليل-التشغيل)

---

## المستوى 1 — التضمين داخل تطبيق

للعاملين بالدفعات، ودفاتر الملاحظات (notebooks)، والتطبيقات التي تطبِّع
النصَّ داخلها، يمثل كائن خط المعالجة نفسه وحدةَ النشر. القاعدة الأهم على
الإطلاق: **ابنِ خط المعالجة مرة واحدة، وأعد استخدامه في كل مكان.**

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig

pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard"))

result = pipeline.process("السَّلامُ عَلَيْكُم، كيف حالك؟")          # one item
results = pipeline.process_batch(["كيف حالك؟", "وين تروح؟"], batch_size=32)
```

إعداد خط المعالجة غير قابل للتغيير بعد البناء، وعداداته التشغيلية
الداخلية محمية بالأقفال، لذا يمكن مشاركة نسخة واحدة بين الخيوط لاستدعاءات
`process()` / `process_batch()` — وهذه بالضبط الطريقة التي يقدِّم بها خادم
HTTP المدمج الطلبات المتزامنة. أعباء العمل التي تحتاج إلى *تغيير* سلوك
خط المعالجة بين الاستدعاءات ينبغي أن تصعد إلى `PipelineRuntime` (أدناه)،
الذي ينشر لقطات غير قابلة للتغيير بدلاً من ذلك.

**التجميع في دفعات يغلب التكرار الحلقي.**
`process_batch(texts, batch_size=..., n_workers=...)` يوزِّع الكلفة
الثابتة لكل استدعاء ويتيح التوازي بين العمال:

```python
results = pipeline.process_batch(
    ["سطر رقم %d" % i for i in range(1000)], batch_size=64, n_workers=2)
```

**خزِّن النصوص الساخنة في الذاكرة المؤقتة (cache).** المدخلات المكررة
(القوالب الجاهزة، والتحيات، وقوالب الرسائل المزعجة) تُقدَّم من غلاف LRU
آمن للخيوط — يخبرك `hit_rate` عمّا إذا كانت الذاكرة المؤقتة تساوي
كلفتها:

```python
from aranorm.utils import NormalizationCache

cache = NormalizationCache(pipeline, maxsize=10_000)
cache.process("مرحباً بكم في المكتبة")   # computed on first call
cache.process("مرحباً بكم في المكتبة")   # served from cache
cache.stats()  # {'hits': 1, 'misses': 1, 'size': 1, 'maxsize': 10000, 'hit_rate': 0.5}
```

**قِس أولاً ثم اضبط عدد العمال.** يكشف كل خط معالجة لقطة مقاييس
(metrics) غير قابلة للتغيير — مفيدة لحسابات السعة ولرصد التراجعات:

```python
pipeline.metrics_snapshot().to_dict()
# {'total_items': 51, 'succeeded': 51, 'failed': 0,
#  'total_time_ms': 17.701, 'average_time_ms': 0.347,
#  'throughput_per_second': 2881.193}
```

---

## المستوى 2 — خدمة HTTP

يحوِّل `aranorm serve` خطَ معالجة إلى خدمة JSON HTTP مبنية على
`ThreadingHTTPServer` من المكتبة القياسية. الخدمة **اختيارية التفعيل
(opt-in)**: استيراد `aranorm` لا يبدأ مستمعاً أبداً، ولا تُستورد وحدة
الخادم إلا بأمر `serve` (أو صراحةً عبر `from aranorm.server import ...`).

### تشغيل الخادم

```console
$ aranorm serve --host 127.0.0.1 --port 8765 --preset standard
AraNorm server listening on http://127.0.0.1:8765
```

تذهب اللافتة إلى stderr؛ وتخدم العملية حتى تُقاطَع (`Ctrl-C`)، ثم توقف
مراقب إعادة التحميل وتغلق المقبس بنظافة. مجموعة الأعلام الكاملة:

| العلم | الافتراضي | الوصف |
|------|---------|-------------|
| `--host H` | `127.0.0.1` | عنوان الربط. استخدم `0.0.0.0` فقط خلف وكيل أو على شبكة موثوقة. |
| `--port P` | `8765` | منفذ الربط. |
| `--config PATH` | — | ملف `PipelineConfig` بصيغة JSON/YAML لخط المعالجة الأولي. |
| `--spec PATH` | — | ملف `PipelineSpec` JSON متحقَّق منه (لا يجتمع مع `--config`). |
| `--preset {light,standard,deep,social_media}` | `standard` | الإعداد المسبق المستخدم عند حذف `--config`/`--spec`. |
| `--max-body-bytes N` | `2000000` | سقف جسم الطلب (`DEFAULT_MAX_BODY_BYTES`)؛ الأجسام الأكبر تحصل على `413`. |
| `--reload-interval SECONDS` | `0.0` (معطل) | استطلاع ملف `--config`/`--spec` عن تغييرات mtime وإعادة تحميل حية. |
| `--streaming-enabled` | معطل | تفعيل `POST /v1/stream` (انظر [streaming.md](streaming.md)). |
| `--streaming-root PATH` | — | حصر مسارات `/v1/stream` داخل هذا الدليل الموجود (يتطلب `--streaming-enabled`). |

مع `--config`/`--spec` بالإضافة إلى `--reload-interval 2.0`، يراقب خيطٌ
خفي (daemon thread) الملف؛ وتحريره يعيد ضبط الخدمة الحية دون أي توقف
([إعادة التحميل الحي الذرية](#إعادة-التحميل-الحي-الذرية)).

### مرجع نقاط النهاية

| الطريقة | المسار | الغرض | جسم النجاح |
|--------|------|---------|--------------|
| `GET` | `/health/live` | الحيوية (liveness) — العملية قائمة. | `{"schema_version":1,"status":"live"}` |
| `GET` | `/health/ready` | الجاهزية (readiness) — صحة بيئة التشغيل. | حمولة الصحة (أدناه) |
| `GET` | `/v1/describe` | بيانات خط المعالجة الوصفية القابلة للقراءة آلياً. | حمولة describe |
| `POST` | `/v1/normalize` | تطبيع نص واحد. `{"text": "..."}` | `{"schema_version":1,"result":{...}}` |
| `POST` | `/v1/batch` | تطبيع نصوص عدة. `{"texts":[...],"batch_size":32,"workers":1}` | `{"schema_version":1,"count":N,"results":[...]}` |
| `POST` | `/v1/stream` | تشغيل جلسة معالجة متدفقة مقفلة (اختيارية التفعيل). | `{"schema_version":1,"report":{...}}` |

تتطلب جميع نقاط النهاية POST ترويسة `Content-Type: application/json`
وترويسة `Content-Length` (لا رفع مجزأ)، مع جسمٍ عند حد `--max-body-bytes`
أو دونه. الردود JSON بترميز UTF-8 مع `Cache-Control: no-store`.
المسارات المجهولة — أو طلبات GET على مسارات POST فقط — تعيد خطأ `404`
بصيغة JSON.

### جولة موثقة عبر curl

الحيوية والجاهزية:

```console
$ curl -s http://127.0.0.1:8765/health/live
{"schema_version":1,"status":"live"}

$ curl -s http://127.0.0.1:8765/health/ready
{"schema_version":1,"status":"ready","ready":true,"generation":0,
 "config_fingerprint":"e5144fa23504f33e7cc430627ba0ac536ba70e8690787250a19763d51628b3ed",
 "last_reload_error":null}
```

تطبيع عنصر واحد (لاحظ أن المدخل العربي محفوظ حرفياً، وأن كشف اللهجة
جزء من النتيجة):

```console
$ curl -s -X POST http://127.0.0.1:8765/v1/normalize -H "Content-Type: application/json" \
       -d '{"text":"السَّلامُ عَلَيْكُم، شلونك اليوم؟"}'
{"schema_version":1,"result":{"original_text":"السَّلامُ عَلَيْكُم، شلونك اليوم؟",
 "normalized_text":"السلام عليكم, شلونك اليوم?","dialect":"GLF","dialect_confidence":0.66,
 "processing_metadata":{"is_msa":false},"processing_time_ms":11.828,
 "applied_steps":["remove_urls","normalize_unicode","…","fix_spacing"], ...}}
```

التطبيع الدفعي — حصان الإنتاجية:

```console
$ curl -s -X POST http://127.0.0.1:8765/v1/batch \
       -H "Content-Type: application/json" \
       -d '{"texts":["كيف حالك؟","وين تروح؟"],"batch_size":2,"workers":1}'
{"schema_version":1,"count":2,"results":[{"original_text":"كيف حالك؟",
 "normalized_text":"كيف حالك?","dialect":"MSA", ...},
 {"original_text":"وين تروح؟","normalized_text":"وين تروح?","dialect":"GLF", ...}]}
```

يجب أن تكون `texts` قائمةً غير فارغة من السلاسل النصية؛ و`batch_size`
و`workers` عددان صحيحان موجبان اختياريان.

### خريطة الأخطاء

كل فشل كائن خطأ JSON —
`{"schema_version":1,"error":{"code":"...","message":"..."}}` — مع حالة
HTTP مستقرة:

| الحالة | الرمز | المُطلِق (موثَّق) |
|--------|------|--------------------|
| `400` | `invalid_json` | الجسم ليس JSON صالحاً بترميز UTF-8. |
| `400` | `invalid_payload` | الجسم JSON صالح لكنه ليس كائناً. |
| `400` | `missing_text` | استدعاء `/v1/normalize` دون حقل `text`. |
| `400` | `invalid_texts` / `empty_batch` | استدعاء `/v1/batch` مع `texts` ليست قائمة، أو ليست سلاسل نصية، أو فارغة. |
| `400` | `invalid_stream_paths` | ينقص `/v1/stream` أيٌّ من سلاسل المسارات الثلاثة. |
| `403` | `stream_path_forbidden` | مسار `/v1/stream` يُحَلُّ إلى خارج `--streaming-root`. |
| `404` | `not_found` | مسار أو طريقة مجهولة. |
| `409` | `stream_conflict` | طلب/عملية أخرى تمسك قفل الجلسة. |
| `409` | `stream_source_changed` | المصدر تغيَّر أثناء تشغيل الجلسة المتدفقة. |
| `411` | `length_required` | `Content-Length` مفقودة أو غير صالحة. |
| `413` | `request_too_large` | الجسم يتجاوز `--max-body-bytes`. |
| `415` | `unsupported_media_type` | `Content-Type` ليست `application/json`. |
| `422` | `invalid_text` | نوع إدخال خاطئ، مثلاً `{"text": 42}` → `text must be str, got int`. |
| `422` | `invalid_request` | قيم غير صالحة أخرى (مثل `batch_size: -1`)، أو `ValueError`/`TypeError` من AraNorm. |
| `500` | `internal_error` | استثناء غير متوقع؛ التفاصيل تذهب إلى سجل الخادم، لا إلى الرد أبداً. |

ردود الخطأ لا تكشف عمداً أيَّ نص إدخال أو آثار تتبع — جسم `500` ثابت،
والاستثناء يُسجَّل على جانب الخادم.

### فحوص الصحة لأدوات التنسيق

استخدم الفحصين لغرضيهما المخصصين لهما:

- **الحيوية (liveness)** (`GET /health/live`) — «هل العملية حية؟»
  اربطه بفحوص *liveness* في الحاويات/Kubernetes وبكشف الأقران الموتى؛
  الرد ثابت دون أي إشراك لخط المعالجة.
- **الجاهزية (readiness)** (`GET /health/ready`) — «هل تستطيع هذه النسخة
  تقديم حركة المرور *بشكل صحيح* الآن؟» يعرض لقطة صحة بيئة التشغيل:
  `status` (`ready`/`degraded`)، و`generation` (عدد الإعدادات المنشورة
  حتى الآن)، و`config_fingerprint`، و`last_reload_error`.

لأن إعادة التحميل الفاشلة تحفظ دائماً آخر لقطة جيدة لخط المعالجة، يستمر
عملُ AraNorm السليم في الرد على `/health/ready` بـ `200` حتى وهي في
الحالة `degraded`. مسار `503` موجود لبيئات التشغيل التي لا تملك فعلاً أي
لقطة قابلة للاستخدام. بشكل ملموس:

| سلوك الفحص | المستهلك الموصى به |
|----------------|----------------------|
| `/health/live` لا يعيد 200 | أعد تشغيل العملية (انهيار/خروج). |
| `/health/ready` يعيد 503 | أخرِجه من التوزيع — لا خط معالجة قابلاً للاستخدام. |
| `/health/ready` يعيد 200 مع `"status":"degraded"` | أرسل نداءً/تنبيهاً: تُقدَّم *إعدادات قديمة*؛ أصلح ملف الإعداد (انظر [دليل التشغيل](#دليل-التشغيل)). |

حلقة مراقب (watchdog) صغيرة:

```python
import json, time, urllib.request

while True:
    health = json.load(urllib.request.urlopen("http://127.0.0.1:8765/health/ready"))
    if health["status"] == "degraded":
        alert(health["last_reload_error"])   # {"error_type": ..., "message": ...}
    time.sleep(10)
```

### التدهور الرشيق

يعرِّف `RuntimeHealth` (الذي تعيده `PipelineRuntime.health()` و
`/health/ready`) التدهورَ صراحةً: `status` إما `"ready"` أو
`"degraded"`، ويبلِّغ `ready` عمّا إذا كانت توجد لقطة قابلة للاستخدام.
بعد إعادة تحميل فاشلة، ينقلب `status` إلى `"degraded"`، ويمتلئ
`last_reload_error` بتشخيصات محدودة ومعقَّمة (`{"error_type",
"message"}` — لا حمولات إعدادات، ولا نص إدخال)، و— الأهم — يواصل
`process()`/`process_batch()` استخدام **آخر لقطة جيدة**. التدهور لا يوقف
التقديم أبداً؛ إنه فقط يشير إلى أن الإعداد الجاري ليس الذي طلبته.

---

## المستوى 3 — إدارة الإعدادات

تحتاج الخدمات طويلة العمر إلى أن تكون الإعدادات *منتجاً مُداراً*:
مسنَدة الإصدار، ومتحقَّقاً منها، وقابلة للاستبدال دون توقف. يوفر AraNorm
ثلاث طبقات.

### ملفات `PipelineConfig`

يحمِّل `PipelineConfig.from_file(path)` إعداداً من JSON (`.json`) أو YAML
(`.yaml`/`.yml` — يتطلب `pip install PyYAML`؛ المكتبة نفسها بلا تبعيات
إلزامية). صورة JSON قاموسٌ مسطح من الأعلام الموثقة:

```json
{
  "preset": "standard",
  "remove_diacritics": true,
  "handle_arabizi": false,
  "clean_urls": true,
  "dialect_target": "none"
}
```

تُتحقَّق أسماء الحقول بصرامة — المفتاح المجهول يُرفض برسالة `Unknown
PipelineConfig field(s): <name>` بدلاً من تجاهله، فأخطاء الكتابة في
إعدادات الإنتاج تفشل وقت التحميل، لا بصمتٍ وقت الطلب.

### `PipelineSpec` — خطوط معالجة محمولة ومبصمة

`PipelineSpec` *مغلِّفٌ مسنَد الإصدار (versioned envelope)* حول إعداد:
`schema_version`، و`library_version`، و`pipeline_class`، و`config`،
و`config_fingerprint`، و`metadata`. تتيح البصمة (SHA-256 فوق الإعداد
القياسي) أن تتحقق من أن المواصفة تعيد بناء خط المعالجة *الدقيق* الذي
أنتجها:

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig, PipelineSpec

pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard"))

spec = pipeline.to_spec(metadata={"environment": "production"})
spec.write_file("spec.json")              # atomic: temp file + fsync + rename

loaded = PipelineSpec.read_file("spec.json")   # strict, ≤ 1 MiB by default
rebuilt = loaded.to_pipeline()            # raises if fingerprint mismatch
```

تغلق المواصفات الحلقة التي تتركها الإعدادات الخام مفتوحة: الإعداد يقول
*ماذا تريد*، والمواصفة تقول *ماذا كان لديك* — بما في ذلك إثبات إعادة
بنائها بشكل مطابق. تعكس واجهة سطر الأوامر سير العمل هذا (`aranorm spec
export` و`aranorm spec validate`)، و`aranorm serve --spec spec.json`
يشغِّل خادماً من مواصفة.

### اللقطات

لتدقيق «ما الذي تغيَّر بين خطي معالجة»، يلتقط `PipelineSnapshot` الإعدادَ
مع ترتيب المراحل والبيانات الوصفية، ويتنقل ذهاباً وإياباً عبر JSON،
ويعمل الفروق (diff):

```python
from aranorm import PipelineConfig
from aranorm.core.snapshot import snapshot_pipeline, PipelineSnapshot

snap = snapshot_pipeline(PipelineConfig(preset="deep"), metadata={"env": "docs"})
snap.save("pipeline.snapshot.json")
PipelineSnapshot.load("pipeline.snapshot.json") == snap          # True
snap.diff(snapshot_pipeline(PipelineConfig(preset="standard")))   # non-empty
```

### إعادة التحميل الحي الذرية

`PipelineRuntime` هو المحرك الكامن خلف `aranorm serve`. يمسك **لقطة خط
معالجة منشورة** واحدة خلف قفل، ويتبع `reload()` بروتوكول «ابنِ ثم
بدِّل» (build-then-swap): يُستنسخ الإعداد المرشح ويُتحقَّق منه ويُبنى
إلى خط معالجة كامل *قبل* نشر أي شيء. يرى القرّاء إما اللقطة القديمة أو
الجديدة — وليس أبداً خط معالجة نصف مهيأ.

```python
from aranorm import PipelineConfig, PipelineRuntime

runtime = PipelineRuntime(PipelineConfig(preset="standard"))
runtime.generation          # 0
runtime.process("السَّلامُ عَلَيْكُم").normalized_text   # "السلام عليكم"

result = runtime.reload(PipelineConfig.from_dict(
    {**runtime.config.to_dict(), "remove_diacritics": False}
))
result.success, result.generation          # True, 1

# a broken reload preserves the old snapshot and marks degraded
outcome = runtime.reload_from_spec({"schema_version": 1})
outcome.success, outcome.error_type        # False, "ConfigurationError"
runtime.health().status                    # "degraded"
runtime.process("مُحَمَّد")                # still served by generation 1
```

`ReloadResult.to_dict()` جاهزٌ لـ JSON لسجلات التدقيق:

```json
{"schema_version": 1, "success": true, "generation": 1,
 "config_fingerprint": "2a6f7d1305793fa1481085c90deb94c2d40455ff078844f1332e6361a6b4b1e4",
 "error_type": null, "error_message": null}
```

نقاط دخول إعادة التحميل: `reload(config)`، و`reload_from_spec(spec)`،
و`reload_from_spec_file(path)`، و`reload_from_file(path)` لملفات إعداد
JSON/YAML. كلها تتبع بروتوكول «ابنِ ثم بدِّل» نفسه وتعيد `ReloadResult`.

**ربطه بخادم حي.** يستطلع `ConfigReloadWatcher` قيمةَ mtime لملف الإعداد
أو المواصفة على خيط خفي ويطبق التغييرات عبر المسار الذري:

```python
from aranorm import PipelineConfig, PipelineRuntime
from aranorm.server import ConfigReloadWatcher, create_server

runtime = PipelineRuntime(PipelineConfig(preset="standard"))
watcher = ConfigReloadWatcher(runtime, "config.json", interval=2.0)
watcher.start()

server = create_server(runtime, "127.0.0.1", 8765)   # created, not started
try:
    server.serve_forever()
finally:
    watcher.stop()
    server.server_close()
```

تفعل واجهة سطر الأوامر هذا بالضبط مع `--config config.json
--reload-interval 2.0`. لا يعيد المراقب التحميل إلا عند تغيُّر mtime
فعلاً، ويسجِّل النجاحات بمستوى INFO (`configuration reloaded at
generation N`) والفشلات بمستوى ERROR، ولا يعيد تشغيل العملية أبداً.

**جلسة إعادة تحميل موثَّقة**، من خادم حي شُغِّل بـ `--config
reload-config.json --reload-interval 1.0`:

```console
$ curl -s http://127.0.0.1:8767/health/ready
{"status":"ready","generation":0,"config_fingerprint":"e5144fa...","last_reload_error":null}

# edit reload-config.json: "remove_diacritics": false … wait ≥ 1 s …

$ curl -s http://127.0.0.1:8767/health/ready
{"status":"ready","generation":1,"config_fingerprint":"2a6f7d1...","last_reload_error":null}

$ curl -s -X POST localhost:8767/v1/normalize -H "Content-Type: application/json" \
       -d '{"text":"مُحَمَّد يُسافِر غَداً"}' | jq -r .result.normalized_text
مُحَمَّد يُسافِر غَداً          # diacritics now preserved

# now break the file on purpose (an unknown field) …

$ curl -s http://127.0.0.1:8767/health/ready
{"status":"degraded","generation":1,"config_fingerprint":"2a6f7d1...",
 "last_reload_error":{"error_type":"ValueError",
                      "message":"Unknown PipelineConfig field(s): max_batch_size"}}

# … the server keeps serving generation 1 until the file is fixed, then:
{"status":"ready","generation":2,"last_reload_error":null}
```

لاحظ ما لم يفعله وضع التدهور: لم يتوقف عن التقديم، ولم يخرج، ولم يتراجع
إلى الجيل 0 — بل أبقى **آخر لقطة صالحة** حتى ظهر ملف صالح من جديد.

---

## التوسع

**أي نوع من الخوادم هذا؟** يولِّد `ThreadingHTTPServer` خيطاً واحداً لكل
اتصال، مع `daemon_threads = True` فلا تعيق الاتصالاتُ الجارية الإيقافَ
أبداً، و`allow_reuse_address = True` لإعادة تشغيل سريعة. لا توجد حلقة
أحداث غير متزامنة ولا تجميع عمليات: عمل التطبيع في AraNorm بايثونُ regex
صرفٌ فوق نصٍّ يستهلك المعالج، لذا فالـ GIL هو سقف العملية الواحدة.
الخيوط تشتري لك **توازي الإدخال/الإخراج** (عملاء كثيرون بطيئون، وفجوات
keep-alive، ورفعات متزامنة)، لا توازي المعالج.

**نقاط مرجعية مقيسة** (نواة حاوية واحدة، الإعداد المسبق standard، جمل
عربية قصيرة بأسلوب وسائل التواصل — تعامل معها بوصفها حداً أعلى لا SLO):

| المسار | القياس |
|------|-------------|
| `runtime.process()` داخل العملية | ≈ 2,400 عنصر/ث (0.42 مللي ثانية/عنصر) |
| `process_batch()` داخل العملية (100/دفعة) | ≈ 2,600 عنصر/ث |
| `POST /v1/normalize` عبر HTTP، عميل متتابع | ≈ 845 طلب/ث (1.18 مللي ثانية/طلب) |
| `POST /v1/batch` عبر HTTP (99 عنصراً/طلب) | ≈ 2,594 عنصر/ث (26 طلب/ث) |

قراءة الجدول:

- **الدفعي على الفردي كلما سمحت المهلة الزمنية (latency)** — نقطة النهاية
  الدفعية تضاهي إنتاجية داخل العملية تقريباً؛ وطلبات HTTP الفردية تدفع
  نحو 40% كلفة إضافية لكل عنصر.
- **التوسع الأفقي هو جواب المعالج** — العملية الواحدة تشبع عند نواة
  واحدة تقريباً، فشغِّل N عملية (واحدة لكل نواة أو لكل حاوية) خلف
  موزِّع أحمال (load balancer)؛ و`allow_reuse_address` يجعل إعادة ربط
  المنفذ آمنةً عبر إعادة التشغيل.
- **`workers` يساعد باعتدال** — مع عمل regex المقيَّد بالـ GIL توقَّع
  تناقص العوائد بعد 2–4؛ قِس بـ `metrics_snapshot()` قبل الالتزام.

تخطيط سعة متحفظ (خطِّط عند ~⅓ من الذروة المقيسة):

| معدل الاستمرارية المستهدف | شكل النشر |
|-----------------------|------------------|
| ≤ 200 طلب/ث عناصر فردية | 1 نسخة، 1–2 vCPU، خلف nginx |
| ≤ 2,000 عنصر/ث، قابلة للدفعات | 1–2 نسخة، عملاء دفعيون بـ 50–100 عنصر/طلب |
| > 5,000 عنصر/ث | N نسخة (1 vCPU لكل منها) خلف موزِّع أحمال، نقطة النهاية الدفعية، توسع تلقائي على المعالج |

---

## تحصين الأمان

لا يحمل الخادم **مصادقة أو TLS أو تحديد معدل (rate limiting) مدمَجة**.
هذا قرار تصميم لا سهو: الغرضُ الاستخدام المحلي أو الجلوس خلف خادم وكيل
عكسي يملك تلك الشوون. نموذج التهديد والتخفيفات:

- **اربط بالمضيف المحلي افتراضياً.** الافتراضي `--host 127.0.0.1` يبقي
  الخدمة بعيدة المنال عن الشبكة حتى تعرِضها عمداً.
- **أنهِ TLS والمصادقة عند الوكيل.** واجهة nginx أمامية صغيرة:

  ```nginx
  server {
      listen 443 ssl;
      server_name normalize.internal.example.com;
      ssl_certificate     /etc/ssl/certs/normalize.pem;
      ssl_certificate_key /etc/ssl/private/normalize.key;
      client_max_body_size 2m;              # match --max-body-bytes
      limit_req_zone $binary_remote_addr zone=aranorm:10m rate=50r/s;
      location / {
          limit_req zone=aranorm burst=100;
          proxy_pass http://127.0.0.1:8765;
          proxy_set_header Host $host;
      }
  }
  ```

- **أبقِ `--max-body-bytes` منخفضاً بقدر ما تسمح به حمولاتك.** الافتراضي
  2,000,000 بايت يقيِّد أصلاً الذاكرة لكل طلب؛ والعميل الدفعي الذي يحتاج
  100 جملة نادراً ما يحتاج أكثر من بضع مئات من الكيلوبايتات.
- **`/v1/stream` معطلة افتراضياً — أبقها كذلك إلا إذا احتجتها.** عند
  تفعيلها، اضبط دائماً `--streaming-root` حتى لا تستطيع الطلبات تسمية
  مسارات ملفات اعتباطية، وتذكَّر أن نقطة النهاية تفرض قفل الجلسة
  (التكرارات المتزامنة تحصل على `409`)، وفضِّل المسارات المطلقة
  (المسارات النسبية تُحَلُّ مقابل دليل عمل الخادم). انظر
  [streaming.md](streaming.md#الجلسات-المطلقة-عبر-http).
- **ردود الخطأ لا تسرب شيئاً.** نص الإدخال وحمولات الإعدادات وآثار
  التتبع تبقى في سجلات الخادم؛ ويستلم العملاء رموزاً مستقرة وأجسام `500`
  ثابتة.
- **قائمة عدم التعريض أبداً:**
  - [ ] الخدمة مرتبطة بـ `127.0.0.1`، والوكيل وحده يستمع علناً.
  - [ ] TLS + المصادقة مفروضان عند الوكيل.
  - [ ] تحديد المعدل مضبوط عند الوكيل.
  - [ ] `--max-body-bytes` موقَّع على حمولاتك الفعلية.
  - [ ] `/v1/stream` مطفأة، أو محصورة بـ `--streaming-root` على دليل لا
        يحوي شيئاً سوى مهمات المعالجة المتدفقة.
  - [ ] الحاوية (container) تعمل بمستخدم غير جذري مع نظام ملفات جذري
        للقراءة فقط (انظر [وصفة Docker](#وصفة-docker)).

---

## وصفة Docker

AraNorm حزمة Python صرفة بلا تبعيات — الصورة (image) صغيرة:

```dockerfile
FROM python:3.12-slim

# Non-root runtime user
RUN useradd --create-home --shell /usr/sbin/nologin aranorm

WORKDIR /app

# Pin the version you validated
RUN pip install --no-cache-dir aranorm==1.17.0

COPY config.json /app/config.json

USER aranorm

EXPOSE 8765

# Probe /health/live with the stdlib (slim images have no curl)
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python3 -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8765/health/live', timeout=2).status==200 else 1)"

CMD ["aranorm", "serve", "--host", "0.0.0.0", "--port", "8765", \
     "--config", "/app/config.json", "--reload-interval", "2.0"]
```

شغِّلها:

```console
$ docker build -t aranorm:1.17.0 .
$ docker run -d --name aranorm \
    -p 127.0.0.1:8765:8765 \
    -v $PWD/config.json:/app/config.json:ro \
    aranorm:1.17.0
```

ملاحظات:

- `--host 0.0.0.0` داخل الحاوية صحيح — تخطيط المنفذ يثبِّت التعريض على
  المضيف المحلي للمضيف؛ ضع وكيلك هناك.
- ملف `config.json` المثبَّت مع `--reload-interval` يمنحك طرحَ الإعدادات
  عبر `docker cp`/تحديثات config-map **دون أي إعادة تشغيل للحاويات**.
- يستخدم `HEALTHCHECK` سطرَ المكتبة القياسية الموثَّق (صور slim لا تحوي
  curl)؛ اربط الفحص نفسه بـ `livenessProbe`/`readinessProbe` في
  Kubernetes ونبِّه على `"status":"degraded"` بمعزل عن إعادات التشغيل.
- نمط Kubernetes: نشر (`Deployment`) بنسخة واحدة لكل نواة، وفحوص على
  `/health/live` و`/health/ready`، والإعداد في `ConfigMap` مثبَّت عند
  `/app/config.json`، وHPA على المعالج. لا حالة تعيش داخل الحاوية — كل
  نسخة قابلة للاستبدال.

---

## المراقبة

أربعة أسطح رصد، كلها JSON:

1. **استطلاع الصحة.** يكشف `/health/ready` عن `generation` و
   `config_fingerprint` و`status` و`last_reload_error`. قواعد التنبيه:
   - `status == "degraded"` لأكثر من 5 دقائق → طرح الإعدادات عالق؛ انظر
     [دليل التشغيل](#دليل-التشغيل).
   - `generation` تغيَّرت بشكل غير متوقع → أحدهم أعاد تحميل الإعداد؛
     راجع سجلات التدقيق.
   - `config_fingerprint` يختلف بين النسخ خلف موزِّع أحمال واحد → انحراف
     إعدادات؛ النسخ تطبِّع بشكل مختلف.

2. **مقاييس خط المعالجة.** يعطي `pipeline.metrics_snapshot()` (أو
   `runtime.get_pipeline().metrics_snapshot()` عند التضمين) `total_items`
   و`succeeded` و`failed` و`total_time_ms` و`average_time_ms` و
   `throughput_per_second` — قابلة للكش (scrapeable) للوحات زمن
   الاستجابة/الإنتاجية. يضيف `to_json()` مغلِّفاً مستقراً بـ
   `schema_version` للمستهلكين الآليين.

3. **بيانات `describe` الوصفية.** يعيد `GET /v1/describe` (أو
   `runtime.describe()`) الوصف التشغيلي — إصدار المخطط، وصنف خط المعالجة،
   و`config_fingerprint`، والإعداد المطبَّع الكامل — بالإضافة إلى قسم
   `runtime` (`{"generation": N, "status": "ready"}`). استخدمه للتحقق
   *ممّا* تشغِّله نسخةٌ ما، مثلاً بعد نشر.

4. **سجلات الطلبات.** تنبعث سجلات الوصول عبر مسجِّل `aranorm.server`
   القياسي بمستوى INFO. لا تضبط واجهة سطر الأوامر التسجيلَ (logging)،
   لذا فعِّله صراحةً لالتقاط الطلبات (مفيد في الحاويات):

   ```python
   # serve_app.py — a tiny wrapper for production logging
   import logging
   logging.basicConfig(level=logging.INFO,
                       format="%(asctime)s %(levelname)s %(name)s %(message)s")
   from aranorm import PipelineConfig, PipelineRuntime
   from aranorm.server import serve

   serve(PipelineRuntime(PipelineConfig.from_file("config.json")), "127.0.0.1", 8765)
   ```

   ```text
   2026-11-27 19:36:59,914 INFO aranorm.server 127.0.0.1 - "POST /v1/normalize HTTP/1.1" 200 -
   ```

   تُسجَّل فشلات إعادة التحميل بمستوى ERROR (`configuration reload
   failed: ...`) — وجِّه سجلات `aranorm.server` إلى مجمِّع سجلاتك
   ونبِّه على ERROR.

للعمليات الدفعية/واجهة سطر الأوامر، فضِّل مخرجات `--json` (مستقرة، و
`ensure_ascii=False`) موجهةً إلى `jq`، ما يبقي النص العربي مقروءاً
والتحليل حتمياً.

---

## دليل التشغيل

| العَرَض | السبب المرجح | التشخيص | الاسترداد |
|---------|--------------|-----------|----------|
| يعرض `/health/ready` الحالة `"status":"degraded"` | فشلت إعادة التحميل الحي: ملف الإعداد غير صالح (حقل مجهول، نوع خاطئ)، أو مفقود، أو غير قابل للقراءة | اقرأ `last_reload_error` (`{"error_type","message"}`) وسطر `configuration reload failed:` في سجل الخادم | أصلح ملف الإعداد أو تراجع عنه؛ يلتقط المراقب mtime الجديد تلقائياً، وينشر الجيل N+1، وتعود `status` إلى `ready`. لا حاجة لإعادة تشغيل. |
| للنسخ خلف موزِّع الأحمال بصمات `config_fingerprint` مختلفة | انحراف إعدادات — بعض النسخ أعادت التحميل وبعضها لا (أو من ملفات مختلفة) | قارن `GET /v1/describe` عبر النسخ | افرض طرحاً متسقاً (أعد نشر الإعداد في كل مكان)، ثم تحقق من تطابق البصمات قبل إعادة حركة المرور. |
| `Error: could not start server: … Address already in use` | تعارض منافذ — نسخة سابقة لا تزال مرتبطة | `ss -ltnp \| grep 8765` | أوقف العملية/الحاوية القديمة؛ `allow_reuse_address` يعالج TIME_WAIT أصلاً. فكِّر في مقبس systemd أو طرحاً مقيَّداً بفحوص الصحة في أداة التنسيق. |
| `409 stream_conflict` من `/v1/stream` أو `StreamingSessionConflictError` | عملية أخرى تمسك `.lock` لمجموعة نقطة التفتيش تلك | `aranorm stream status --checkpoint C`؛ وابحث عن مالك قيد التشغيل | انتظر انتهاء المالك، أو شغِّل المهمة المكررة بمجموعة نقطة تفتيش جديدة. الأقفال تُحرَّر تلقائياً عند موت مالكيها — لا جراحة أقفال عالقة. |
| `CheckpointError` عند الاستئناف | ملف المصدر أو إعداد خط المعالجة أو المسارات تغيَّرت منذ نقطة التفتيش | `aranorm stream status --checkpoint C` ومقارنة البصمات | استعد المصدر/الإعداد المطابق للاستئناف، أو احذف نقطة التفتيش + المخرجات للبدء من جديد. لا تحرِّر نقاط التفتيش يدوياً أبداً. |
| اندفاعات `413 request_too_large` في السجلات | عملاء يتجاوزون `--max-body-bytes` | تحقق من أحجام دفعات العملاء مقابل الحد | قسِّم دفعات العملاء أو ارفع `--max-body-bytes` (و`client_max_body_size` للوكيل) معاً. |
| زمن الاستجابة يزحف صعوداً، والذاكرة تنمو | ضغط الذاكرة المؤقتة أو نصوص مفرطة الحجم | `NormalizationCache.stats()`، و`metrics_snapshot().average_time_ms`، وتوزيع أطوال المدخلات | غيِّر حجم الذاكرة المؤقتة أو `clear()`؛ وسقِّف طول الإدخال من المنبع؛ وتوسَّع أفقياً (انظر [التوسع](#التوسع)). |
| أعيد تشغيل العملية (الحيوية تفشل) | انهيار أو OOM — ليست مشكلة إعدادات (فشل الإعدادات لا يخرج العملية أبداً) | رمز خروج الحاوية، وأحداث OOM، وسجلات `aranorm.server` | عالج سبب الموارد؛ ارفع حدود الذاكرة/المعالج؛ وتحقق عبر فحوص `/health/live`. |

ثابتان يستحقان الحفظ للحوادث: **الإعداد السيئ لا يوقف التقديم أبداً**
(آخر لقطة جيدة تفوز، ويُرفع علم التدهور)، و**مهمة المعالجة المتدفقة
المقتولة لا تفقد عملاً مثبَّتاً أبداً** (استأنف من نقطة التفتيش). معظم
حوادث «AraNorm متوقف» تكون في الحقيقة مشكلات وكيل أو DNS أو سعة أمام
عملية ما تزال سليمة — تحقق أولاً من `/health/live` على النسخة نفسها.

---

*انظر أيضاً: [streaming.md](streaming.md) لجلسات المعالجة المتدفقة القابلة
للاستئناف، و[cli.md](cli.md) للمرجع الكامل للأوامر، وREADME المشروع
لبدايات سريعة على مستوى المكتبة.*
