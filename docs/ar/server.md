# خادم HTTP وواجهة REST

> **النسخة الإنجليزية:** [HTTP Server & REST API — الخادم وواجهة REST](../server.md)

يأتي AraNorm بـ**خدمة HTTP اختيارية التفعيل (opt-in)** مبنية بالكامل على مكتبة Python القياسية — لا Flask ولا FastAPI ولا uvicorn. أمر واحد `aranorm serve` يحوّل أي إعداد لخط المعالجة إلى واجهة REST تعيد JSON مع فحوص صحة، وإنتاجية دفعية، ونقطة نهاية (endpoint) متدفقة اختيارية التفعيل، وإعادة تحميل حي ذرّية (atomic hot reload). استيراد `aranorm` لا يبدأ مستمعاً (listener) أبداً؛ الخادم موجود فقط حين تطلبه.

هذا الدليل هو المرجع الكامل لواجهة REST: كل علم، وكل نقطة نهاية، وكل مخطط JSON (JSON schema) للطلبات/الاستجابات، وكل شكل من أشكال الأخطاء — كلها مستخرجة من `src/aranorm/server.py` ومتحقق منها مقابل اختبارات عقد الخادم. أما الوكلاء العكسيون (reverse proxies) والحاويات والتوسع والمراقبة فتابع إلى [دليل النشر](deployment.md).

---

## جدول المحتويات

1. [بدء تشغيل الخادم](#بدء-تشغيل-الخادم)
2. [نظرة عامة على نقاط النهاية](#نظرة-عامة-على-نقاط-النهاية)
3. [مرجع نقاط النهاية](#مرجع-نقاط-النهاية)
4. [نقطة النهاية المتدفقة](#نقطة-النهاية-المتدفقة)
5. [نموذج التزامن والخيوط](#نموذج-التزامن-والخيوط)
6. [إعادة التحميل الحي للإعدادات](#إعادة-التحميل-الحي-للإعدادات)
7. [ملاحظات الأمان](#ملاحظات-الأمان)
8. [عميل Python كامل (المكتبة القياسية فقط)](#عميل-python-كامل-المكتبة-القياسية-فقط)
9. [جولات السيناريوهات](#جولات-السيناريوهات)
10. [استكشاف الأخطاء وإصلاحها](#استكشاف-الأخطاء-وإصلاحها)

---

## بدء تشغيل الخادم

أسرع بداية — الافتراضيات هي `127.0.0.1:8765` مع الإعداد المسبق `standard`:

```console
$ aranorm serve
AraNorm server listening on http://127.0.0.1:8765
```

تذهب اللافتة إلى **stderr**؛ وتخدم العملية حتى تُقاطَع (`Ctrl-C`)، ثم توقف مراقب إعادة التحميل وتغلق المقبس بشكل نظيف. مجموعة الأعلام الكاملة (من الأمر الفرعي `serve` في `src/aranorm/cli.py`):

| العلم | الافتراضي | الوصف |
|------|---------|-------------|
| `--host H` | `127.0.0.1` | عنوان الربط. loopback افتراضياً — انظر [ملاحظات الأمان](#ملاحظات-الأمان). |
| `--port P` | `8765` | منفذ الربط. |
| `--config PATH` | — | ملف `PipelineConfig` بصيغة JSON/YAML لخط المعالجة الأولي ([الإعدادات](configuration.md)). |
| `--spec PATH` | — | ملف `PipelineSpec` JSON متحقَّق منه. متبادل الحصر مع `--config`. |
| `--preset {light,standard,deep,social_media}` | `standard` | الإعداد المسبق المستخدم عند حذف `--config`/`--spec`. |
| `--max-body-bytes N` | `2000000` | سقف جسم الطلب (`DEFAULT_MAX_BODY_BYTES`)؛ الأجسام الأكبر تحصل على `413`. |
| `--reload-interval SECONDS` | `0.0` (معطل) | استطلاع ملف `--config`/`--spec` وإعادة التحميل الحي عند التغيير ([أدناه](#إعادة-التحميل-الحي-للإعدادات)). |
| `--streaming-enabled` | معطل | تفعيل `POST /v1/stream` (اختياري التفعيل). |
| `--streaming-root PATH` | — | حصر مسارات `/v1/stream` في هذا الدليل الموجود (يتطلب `--streaming-enabled`). |

أمثلة:

```bash
# Deep-cleaning preset on port 9000
aranorm serve --preset deep --port 9000

# Initial config from a file, hot-reload every 2 seconds
aranorm serve --config pipeline.json --reload-interval 2.0

# Opt-in file-to-file streaming, confined to /data
aranorm serve --streaming-enabled --streaming-root /data

# Configuration errors are reported on stderr with exit code 1
$ aranorm serve --config missing.json
Error: could not load configuration: [Errno 2] No such file or directory: 'missing.json'
```

يُرفض تمرير `--streaming-root` دون `--streaming-enabled` عند الإقلاع (`Error: could not start server: --streaming-root requires --streaming-enabled`)، وكذلك تمرير `--config` و `--spec` معاً.

> **ملاحظة (أُصلحت في 1.15.1):** خطوط المعالجة التي تفعّل كلمات الوقف (بما في ذلك الإعداد المسبق `social_media`) تُسلسَل الآن بشكل صحيح عبر HTTP. في الإصدار 1.15.0 كانت تجيب بـ `422` (`Object of type StopWordsResult is not JSON serializable`)؛ والترقية إلى ≥ 1.15.1 تصلح `/v1/normalize` و `/v1/batch` و `/v1/stream` و `result.to_json()`. انظر [السيناريو 7](#7-كلمات-الوقف-عبر-الخادم).

### التشغيل برمجيا

تعكس واجهة Python واجهة سطر الأوامر. `create_server()` تبني دون تشغيل (مفيد للتضمين والاختبارات)؛ و `serve()` تحجب حتى تُقاطَع:

```python
from aranorm import PipelineConfig, PipelineRuntime
from aranorm.server import create_server, serve

runtime = PipelineRuntime(PipelineConfig(preset="deep"))

server = create_server(runtime, "127.0.0.1", 8765)   # created, not started
server.serve_forever()                                # your responsibility to shutdown()

# …or the one-shot form with hot reload:
# serve(runtime, "127.0.0.1", 8765,
#       config_path="pipeline.json", reload_interval=2.0)
```

كلاهما يقبل `max_body_bytes` (يجب أن يكون `int` موجباً — القيم `0` والسالبة والمنطقية ترفع `ValueError`)، و `streaming_enabled` (قيمة منطقية)، و `streaming_root` (دليلاً **موجوداً**؛ المسار غير الموجود يرفع `ValueError`).

---

## نظرة عامة على نقاط النهاية

| الطريقة | المسار | الغرض | التوفر |
|--------|------|---------|--------------|
| `GET` | `/health/live` | الحيوية (liveness) — هل العملية قائمة؟ | دائماً |
| `GET` | `/health/ready` | الجاهزية (readiness) — لقطة صحة بيئة التشغيل | دائماً |
| `GET` | `/v1/describe` | بيانات خط المعالجة الوصفية بصيغة قابلة للقراءة آلياً | دائماً |
| `POST` | `/v1/normalize` | تطبيع نص واحد | دائماً |
| `POST` | `/v1/batch` | تطبيع نصوص متعددة | دائماً |
| `POST` | `/v1/stream` | تشغيل جلسة معالجة متدفقة (streaming) مقفلة من ملف إلى ملف | اختياري التفعيل (`--streaming-enabled`) |

قواعد تنطبق على كل طلب:

- **جميع نقاط النهاية POST تتطلب `Content-Type: application/json`** (أي شيء آخر ← `415 unsupported_media_type`) **وترويسة `Content-Length` صالحة** (المفقودة أو غير الرقمية ← `411 length_required`). ترميز النقل المجزأ (chunked transfer encoding) غير مدعوم.
- **الأجسام الأكبر من `--max-body-bytes` تُرفض بـ `413`** *قبل* قراءتها. **كل استجابة هي JSON بترميز UTF-8** مع `Content-Type: application/json; charset=utf-8`، و `Content-Length` صريح، و `Cache-Control: no-store`.
- **المسارات المجهولة — أو الطريقة الخاطئة على مسار معروف — تعيد `404`**، مثل `GET /v1/normalize` أو `POST /health/live`.
- يتحدث الخادم بـ **HTTP/1.0** (`Server: AraNormHTTP/1.0`) — طلب واحد لكل اتصال؛ لا يوجد keep-alive. عملاء المكتبة القياسية يتعاملون مع ذلك بشفافية.
- يبدأ كل جسم استجابة ناجحة بـ `"schema_version": 1`؛ وكل جسم فاشل هو غلاف الخطأ (error envelope) `{"schema_version": 1, "error": {"code": "...", "message": "..."}}`.

---

## مرجع نقاط النهاية

### `GET /health/live` — الحيوية

استجابة ثابتة دون أي إشراك لخط المعالجة — اربطها بمجسات *الحيوية* في الحاويات/Kubernetes.

```console
$ curl -s http://127.0.0.1:8765/health/live
{"schema_version":1,"status":"live"}
```

| الحقل | النوع | القيمة |
|---|---|---|
| `schema_version` | int | `1` |
| `status` | string | `"live"` |

### `GET /health/ready` — الجاهزية

تُبلغ عن لقطة صحة `PipelineRuntime`: قيمة `status` هي `"ready"` أو `"degraded"` (`degraded` = فشلت آخر محاولة إعادة تحميل، لكن خط المعالجة الجيد السابق ما يزال يخدم)، و `generation` يعدّ الإعدادات المنشورة حتى الآن، و `config_fingerprint` يحدد خط المعالجة النشط، و `last_reload_error` يحمل `{"error_type", "message"}` بعد فشل إعادة التحميل (وإلا `null`).

```console
$ curl -s http://127.0.0.1:8765/health/ready
{"schema_version":1,"status":"ready","ready":true,"generation":0,
 "config_fingerprint":"e5144fa23504f33e7cc430627ba0ac536ba70e8690787250a19763d51628b3ed",
 "last_reload_error":null}
```

| الحقل | النوع | ملاحظات |
|---|---|---|
| `schema_version` | int | `1` |
| `status` | string | `"ready"` أو `"degraded"` |
| `ready` | bool | فيما إذا كانت لقطة خط معالجة قابلة للاستخدام متاحة |
| `generation` | int | يزداد مع كل إعادة تحميل ناجحة |
| `config_fingerprint` | string | بصمة على نمط SHA-256 للإعداد النشط |
| `last_reload_error` | object \| null | `{"error_type": ..., "message": ...}` أو `null` |

رمز الحالة: `200` عندما تكون `ready` بقيمة true، وإلا `503`.

### `GET /v1/describe` — البيانات الوصفية لخط المعالجة

الوصف التشغيلي لخط المعالجة النشط مع جيل بيئة التشغيل — مفيد لتثبيت أي إعداد تشغله نسخة خدمة بعينها.

```console
$ curl -s http://127.0.0.1:8765/v1/describe | python -m json.tool
```

```json
{
  "schema_version": 1,
  "pipeline_class": "ArabicNormalizationPipeline",
  "config_fingerprint": "e5144fa23504f33e7cc430627ba0ac536ba70e8690787250a19763d51628b3ed",
  "config": {
    "preset": "standard", "dialect_target": "none",
    "cleaning": {"clean_urls": true, "clean_emails": true, "clean_html": true, "...": "..."},
    "normalization": {"remove_diacritics": true, "normalize_alef": true, "...": "..."}
  },
  "runtime": {"generation": 0, "status": "ready"}
}
```

### `POST /v1/normalize` — نص واحد

**جسم الطلب (request body)**

| الحقل | النوع | مطلوب | ملاحظات |
|---|---|---|---|
| `text` | string | نعم | النص العربي المراد تطبيعه. القيم غير النصية (مثل `{"text": 123}`) تُرفض بـ `422 invalid_text`. |

**مثال**

```console
$ curl -s -X POST http://127.0.0.1:8765/v1/normalize \
       -H "Content-Type: application/json" \
       -d '{"text": "أَهـــلاً شلونك؟"}'
```

**الاستجابة** (مختصرة؛ `result` هي بالضبط `NormalizationResult.to_dict()` — [دليل البدء](getting-started.md) يوثق كل حقل):

```json
{
  "schema_version": 1,
  "result": {
    "original_text": "أَهـــلاً شلونك؟",
    "normalized_text": "اهلا شلونك?",
    "dialect": "GLF",
    "dialect_confidence": 0.66,
    "coda_text": null,
    "msa_text": null,
    "processing_metadata": {"is_msa": false},
    "applied_steps": ["remove_html_tags", "remove_urls", "remove_emails",
                      "normalize_whitespace", "normalize_unicode", "normalize_ligatures",
                      "normalize_alef", "normalize_alef_maqsura", "normalize_hamza",
                      "normalize_diacritics", "normalize_tatweel", "normalize_digits",
                      "normalize_punctuation", "fix_spacing"],
    "processing_time_ms": 11.079,
    "stop_words_removed": null,
    "stop_words_found": null,
    "stop_words_stats": null
  }
}
```

غياب `text` ← `400 missing_text`: `{"schema_version":1,"error":{"code":"missing_text","message":"field 'text' is required"}}`.

### `POST /v1/batch` — نصوص متعددة

**جسم الطلب**

| الحقل | النوع | مطلوب | الافتراضي | ملاحظات |
|---|---|---|---|---|
| `texts` | list[string] | نعم | — | قائمة غير فارغة من السلاسل النصية؛ أي شيء آخر ← `400` |
| `batch_size` | int | لا | `32` | يجب أن يكون عدداً صحيحاً (القيم المنطقية تُرفض ← `422`) |
| `workers` | int | لا | `1` | عدد الخيوط للمعالجة المتوازية؛ يجب أن يكون عدداً صحيحاً (القيم المنطقية تُرفض ← `422`) |

**مثال**

```console
$ curl -s -X POST http://127.0.0.1:8765/v1/batch \
       -H "Content-Type: application/json" \
       -d '{"texts": ["الأول", "الثاني"], "batch_size": 2, "workers": 1}'
```

**الاستجابة** — كل عنصر في `results` له الشكل نفسه الذي لـ `result` في `/v1/normalize`:

```json
{
  "schema_version": 1,
  "count": 2,
  "results": [
    {"original_text": "الأول", "normalized_text": "الاول", "dialect": "MSA", "...": "..."},
    {"original_text": "الثاني", "normalized_text": "الثاني", "dialect": "MSA", "...": "..."}
  ]
}
```

حالات الرفض: `texts` ليست قائمة سلاسل نصية ← `400 invalid_texts` (بالرسالة `field 'texts' must be a list of strings`)؛ القائمة الفارغة ← `400 empty_batch` (`field 'texts' cannot be empty`)؛ القيم المنطقية في `batch_size`/`workers` ← `422 invalid_request` (`batch_size must be an integer`).

### استجابات الأخطاء (جميع نقاط النهاية)

كل فشل يستخدم الغلاف نفسه — رمز `code` ثابت، ورسالة `message` مقروءة بشرياً، ولا يُعاد أبداً نص مدخل ولا تتبعات مكدس (جسم `500` ثابت؛ والاستثناء يُسجَّل على جانب الخادم):

```json
{"schema_version": 1, "error": {"code": "invalid_json", "message": "request body is not valid UTF-8 JSON"}}
```

| رمز الحالة | الرمز | المُحفِّز |
|--------|------|---------|
| `400` | `invalid_json` | الجسم ليس JSON صالحاً بترميز UTF-8. |
| `400` | `invalid_payload` | الجسم JSON صالح لكنه ليس كائناً (مثل `[1,2,3]`). |
| `400` | `missing_text` | `/v1/normalize` دون حقل `text`. |
| `400` | `invalid_texts` / `empty_batch` | `/v1/batch` بقيمة `texts` ليست قائمة، أو ليست سلاسل نصية، أو فارغة. |
| `400` | `invalid_stream_paths` | ينقص `/v1/stream` أيٌّ من سلاسل المسارات الثلاث. |
| `403` | `stream_path_forbidden` | مسار `/v1/stream` يُحل إلى خارج `--streaming-root`. |
| `404` | `not_found` | مسار أو طريقة مجهولة (وأيضاً: `/v1/stream` عندما تكون المعالجة المتدفقة غير مفعلة). |
| `409` | `stream_conflict` | طلب/عملية أخرى تمسك قفل جلسة المعالجة المتدفقة. |
| `409` | `stream_source_changed` | تغيّر ملف المصدر أثناء التشغيل المتدفق. |
| `411` | `length_required` | `Content-Length` مفقودة أو غير رقمية. |
| `413` | `request_too_large` | حجم الجسم المُعلن يتجاوز `--max-body-bytes`. |
| `415` | `unsupported_media_type` | `Content-Type` ليست `application/json`. |
| `422` | `invalid_text` | نوع مدخل خاطئ، مثل `{"text": 123}` ← `text must be str, got int`. |
| `422` | `invalid_request` | قيم غير صالحة أخرى (`batch_size`/`workers`/`resume` غير صحيحة أو منطقية، خيارات تدفق غير موجبة …). |
| `500` | `internal_error` | استثناء غير متوقع؛ التفاصيل تذهب إلى سجل الخادم فقط. |

---

## نقطة النهاية المتدفقة

`POST /v1/stream` **معطل افتراضياً**. فعّله بـ `--streaming-enabled` (يشغّل حينها `StreamingSession` — المحرك القابل للاستئناف (resumable) نفسه الذي يستخدمه أمر `aranorm stream` في واجهة سطر الأوامر، والموصوف بعمق في [دليل المعالجة المتدفقة](streaming.md)). وخلافاً عن نقاط النهاية POST الأخرى فهو يعمل على **ملفات محلية**، ولهذا فهو اختياري التفعيل وقابل للحصر بـ `--streaming-root`.

**جسم الطلب**

| الحقل | النوع | مطلوب | الافتراضي | ملاحظات |
|---|---|---|---|---|
| `source_path` | string | نعم | — | ملف المدخل: نص واحد لكل سطر، بترميز UTF-8 |
| `output_path` | string | نعم | — | مخرج JSONL (كائن `NormalizationResult` واحد لكل سطر)؛ تُنشأ الأدلة الأصل |
| `checkpoint_path` | string | نعم | — | ملف نقطة التفتيش (checkpoint) الذي يتيح الاستئناف بعد الأعطال |
| `resume` | bool | لا | `true` | المتابعة من نقطة التفتيش عند وجودها |
| `batch_size` | int | لا | `32` | عدد صحيح موجب (القيم المنطقية تُرفض) |
| `workers` | int | لا | `1` | عدد صحيح موجب (القيم المنطقية تُرفض) |
| `max_input_bytes` | int | لا | `1073741824` (1 GiB) | عدد صحيح موجب — حارس ضد المدخلات الضخمة |

يجب أن تكون قيم `*_path` الثلاث سلاسل غير فارغة، وتُحل بـ `os.path.realpath`، و— عندما يكون `--streaming-root` مضبوطاً — يجب أن تُحل **داخل** ذلك الدليل (الروابط الرمزية التي تُحل داخله مسموحة؛ وأي شيء آخر ← `403 stream_path_forbidden`).

**مثال**

```console
$ printf 'الأول\nالثاني\n' > /data/in.txt
$ curl -s -X POST http://127.0.0.1:8765/v1/stream \
       -H "Content-Type: application/json" \
       -d '{"source_path": "/data/in.txt",
            "output_path": "/data/out.jsonl",
            "checkpoint_path": "/data/cp.json",
            "resume": false, "batch_size": 8, "workers": 1}'
```

**الاستجابة** — `report` هي `StreamingSessionReport.to_dict()`:

```json
{
  "schema_version": 1,
  "report": {
    "source_path": "/data/in.txt",
    "output_path": "/data/out.jsonl",
    "checkpoint_path": "/data/cp.json",
    "source_fingerprint": "d97df07114abfb7adbeeec168d3248513bf3cc4ccca6dc8b68492c6367ecaa72",
    "pipeline_fingerprint": "e5144fa23504f33e7cc430627ba0ac536ba70e8690787250a19763d51628b3ed",
    "processed_count": 2,
    "next_index": 2,
    "resumed": false,
    "completed": true,
    "cancelled": false
  }
}
```

سلوكيات يجب معرفتها:

- تعمل الجلسة بـ `lock_enabled=True` — الطلب المتزامن على نقطة التفتيش نفسها يحصل على `409 stream_conflict`.
- الاستئناف بـ `resume: true` بعد تشغيل مكتمل أو مقاطَع يعيد `resumed: true` ويتخطى الأسطر المُثبتة سلفاً؛ وإذا لم يعد SHA-256 لملف المصدر مطابقاً لنقطة التفتيش تحصل على `409 stream_source_changed`.
- عندما تكون المعالجة المتدفقة **غير** مفعلة، يعيد `/v1/stream` خطأ `404 not_found` العادي — نقطة النهاية غير موجودة.

---

## نموذج التزامن والخيوط

التنفيذ في `src/aranorm/server.py` صغير عمداً:

- **`AraNormHTTPServer` يوسّع `ThreadingHTTPServer`** بـ `daemon_threads = True` (خيوط العمال لا تحجب الإيقاف أبداً) و `allow_reuse_address = True` (إعادة التشغيل السريعة لا تصطدم بسباقات `TIME_WAIT`). **كل طلب يُخدم على خيطه الخاص.**
- يُصنَع صنف المُعالِج لكل خادم على هيئة صنف فرعي من `AraNormRequestHandler` يحمل `runtime` و `max_body_bytes` و `streaming_enabled` و `streaming_root` كخصائص صنف — لا متغيرات عامة، فيستطيع عدة خوادم التعايش في عملية واحدة (وحزمة الاختبارات تفعل ذلك بالضبط).
- **`PipelineRuntime` هو حدّ سلامة الخيوط.** يحرس لقطة خط معالجة *غير قابلة للتغيير* بقفل `RLock`: خيوط الطلبات تقرأ اللقطة الحالية؛ وإعادة التحميل الحي تبني خط معالجة بديلاً كاملاً وتنشره ذرّياً. لا يرى أي طلب قط خط معالجة نصف مبني، وتواصل الطلبات الجارية استخدام اللقطة التي بدأت بها.
- خط المعالجة `ArabicNormalizationPipeline` الكامن آمن لاستدعاءات `process()` / `process_batch()` المتزامنة — عداداته التشغيلية محمية بأقفال، وهو بالضبط ما يسمح لخط معالجة مشترك واحد بخدمة طلبات متوازية.
- **`ConfigReloadWatcher`** (إعادة التحميل الحي) يعمل خيطاً خفياً وحيداً باسم `aranorm-config-reloader`.
- تمرّ التسجيلات عبر وحدة `logging` القياسية (المسجِّل `aranorm.server`) بدلاً من stderr الخام — سطر INFO واحد لكل طلب، وتحذيرات للطلبات المرفوضة، وتتبعات كاملة للإخفاقات غير المتوقعة.

---

## إعادة التحميل الحي للإعدادات

مع `--config` (أو `--spec`) إضافة إلى `--reload-interval` موجب، يستطلع مراقبٌ خفي الملفَ كل N ثانية ويقارن `(st_mtime_ns, st_size)` — ومكوّن الحجم يلتقط إعادات الكتابة في اللحظة نفسها على أنظمة الملفات ذات حبيبات mtime الخشنة. عند التغيير:

1. يُحلَّل الإعداد الجديد ويُتحقق منه **بالكامل** — يُبنى خط معالجة جديد قبل نشر أي شيء.
2. عند النجاح، تُنشر اللقطة الجديدة ذرّياً؛ ويزداد `generation`؛ والطلبات من الاستدعاء التالي فصاعداً تستخدم خط المعالجة الجديد.
3. عند الفشل (JSON تالف، أو حقل غير صالح، أو ملف مفقود)، **يواصل خط المعالجة السابق الخدمة**، ويُسجَّل الفشل (`configuration reload failed: ...`)، ويُبلغ `/health/ready` عن `"status": "degraded"` مع الخطأ في `last_reload_error`، ويواصل المراقب الاستطلاع — أصلح الملف وستتعافى دورة الاستطلاع التالية تلقائياً.

`--config` و `--spec` متبادلان الحصر في واجهة سطر الأوامر وفي `serve()` على السواء؛ ومتغير المواصفة يعيد التحميل عبر `runtime.reload_from_spec_file`، ومتغير الإعداد عبر `runtime.reload_from_file`. التغطية التشغيلية الكاملة — التدهور والبصمات وأدلة التشغيل — في [دليل النشر](deployment.md).

---

## ملاحظات الأمان

- **عنوان الربط الافتراضي هو `127.0.0.1`** — لا يمكن الوصول إلى الخادم من الشبكة حتى تمرر `--host 0.0.0.0` صراحةً. صُمم ليعمل *خلف وكيل عكسي* (nginx أو Caddy أو شبكة خدمات) يملك TLS والمصادقة وتحديد المعدل؛ وهو لا يؤدي أياً من تلك المهام بنفسه.
- **لا تُرسل ترويسات CORS.** الاستجابات لا تحمل سوى `Content-Type` و `Content-Length` و `Cache-Control: no-store` — ستفشل جلبات المتصفح عبر الأصول ما لم يضف وكيلك الترويسات. الاستخدام من الأصل نفسه أو من خادم إلى خادم لا يحتاج شيئاً.
- **أجسام الطلبات مسقوفة** (`--max-body-bytes`، والافتراضي 2,000,000 بايت) وتُرفض *قبل قراءتها* — لا يمكن للرفعات الضخمة استنزاف الذاكرة.
- **استجابات الخطأ لا تسرّب شيئاً**: لا نص مدخل ولا تتبعات؛ جسم `500` سلسلة ثابتة بينما يذهب التتبع إلى سجل الخادم.
- **`/v1/stream` يلامس نظام الملفات**، لذا فهو اختياري التفعيل وقابل للحصر: `--streaming-root` يقصر كل مسار طلب (المصدر والمخرج ونقطة التفتيش — بعد حل `realpath`) على دليل واحد، مع `403` لأي شيء خارجه. لا تفعّله على مضيفين لا ينبغي للعملاء فيها قراءة/كتابة ملفات محلية.
- **لا توجد طبقة مصادقة** — أي من يستطيع بلوغ المنفذ يستطيع تطبيع النص. أبقه على loopback أو خلف وكيل.

---

## عميل Python كامل (المكتبة القياسية فقط)

لا حاجة إلى SDK — يكفي `urllib.request`. يغطي هذا العميل كل نقطة نهاية ويفكّ ترميز غلاف الخطأ عند الفشل:

```python
"""Minimal AraNorm REST client using only the Python standard library."""
import json
import urllib.error
import urllib.request


class AraNormClient:
    def __init__(self, base_url: str = "http://127.0.0.1:8765", timeout: float = 30.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _request(self, path: str, payload=None):
        """GET when payload is None, JSON POST otherwise. Returns (status, body)."""
        if payload is None:
            request = urllib.request.Request(self.base_url + path, method="GET")
        else:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            request = urllib.request.Request(
                self.base_url + path,
                data=body,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return response.status, json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:                 # 4xx/5xx bodies are JSON too
            return error.code, json.loads(error.read().decode("utf-8"))

    # ── endpoints ────────────────────────────────────────────────
    def health_live(self):
        return self._request("/health/live")

    def health_ready(self):
        return self._request("/health/ready")

    def describe(self):
        return self._request("/v1/describe")

    def normalize(self, text: str):
        return self._request("/v1/normalize", {"text": text})

    def batch(self, texts, batch_size: int = 32, workers: int = 1):
        return self._request("/v1/batch",
            {"texts": list(texts), "batch_size": batch_size, "workers": workers})

    def stream(self, source_path: str, output_path: str, checkpoint_path: str, **options):
        # **options: resume, batch_size, workers, max_input_bytes
        return self._request("/v1/stream", {
            "source_path": source_path,
            "output_path": output_path,
            "checkpoint_path": checkpoint_path,
            **options,
        })


if __name__ == "__main__":
    client = AraNormClient()

    print(client.health_live())    # (200, {'schema_version': 1, 'status': 'live'})
    print(client.health_ready())   # (200, {'schema_version': 1, 'status': 'ready', ...})

    status, body = client.normalize("أَهـــلاً شلونك؟")
    print(status, body["result"]["normalized_text"])    # 200 اهلا شلونك?
    print(client.batch(["الأول", "الثاني"], batch_size=2)[1]["count"])   # 2

    status, body = client._request("/v1/normalize", {"text": 123})
    print(status, body["error"]["code"])                 # 422 invalid_text
```

> **تلميح:** تعامل مع الحالات غير-200 كنتائج من الدرجة الأولى لا كاستثناءات — حقل `code` في غلاف الخطأ ثابت ومصمم للتفرع البرمجي (`invalid_json` ← أصلح الحِمل؛ `request_too_large` ← قسّم الدفعة؛ جاهزية `degraded` ← نبِّه).

---

## جولات السيناريوهات

### 1. فحص الصحة قبل خدمة حركة المرور

```bash
$ curl -s -w "\n%{http_code}\n" http://127.0.0.1:8765/health/live
{"schema_version":1,"status":"live"}
200
```

لموزعات الأحمال، استخدم `/health/ready` وعامِل `"status": "degraded"` (ما تزال `200`) على أنها «تُقدَّم إعدادات قديمة — استدعِ بشرياً»، وعامِل `503` الحقيقية على أنها «أخرِجه من التوزيع».

### 2. تطبيع نص واحد

```bash
$ curl -s -X POST http://127.0.0.1:8765/v1/normalize \
       -H "Content-Type: application/json" \
       -d '{"text": "السَّلامُ عَلَيْكُم، شلونك اليوم؟"}' | python -m json.tool
```

يحمل `result` في الاستجابة النص المطبَّع واللهجة المكتشفة ودرجة ثقتها والخطوات المطبقة والتوقيت (انظر [مرجع نقاط النهاية](#مرجع-نقاط-النهاية) للمخطط).

### 3. التطبيع الدفعي

```bash
$ curl -s -X POST http://127.0.0.1:8765/v1/batch \
       -H "Content-Type: application/json" \
       -d '{"texts": ["كيف حالك؟", "وين تروح؟"], "batch_size": 2, "workers": 1}'
```

`count` و `len(results)` متطابقان دائماً؛ وكل نتيجة تحفظ ترتيب المدخلات. لعشرات آلاف النصوص فضِّل `/v1/stream` أو أدوات المعالجة الدفعية دون اتصال في [واجهة سطر الأوامر](cli.md).

### 4. تدفق ملف (اختياري التفعيل)

ابدأ بـ `aranorm serve --streaming-enabled --streaming-root /data`، ثم أرسل POST واحدة بـ `resume: false` وأعد POST بـ `resume: true` بعد أي مقاطعة — الاستجابة الثانية تُبلغ عن `"resumed": true` ولا تعالج إلا الأسطر المتبقية. التفاصيل في [نقطة النهاية المتدفقة](#نقطة-النهاية-المتدفقة) و[دليل المعالجة المتدفقة](streaming.md).

### 5. فحص الإعدادات الجارية

```bash
$ curl -s http://127.0.0.1:8765/v1/describe | python -m json.tool
```

استخدم `runtime.generation` للتأكد من أن إعادة تحميل حي قد هبطت، و `config_fingerprint` لربط النسخ بإصدارات الإعدادات في سجلاتك.

### 6. حالات الأخطاء

```bash
# Bad JSON → 400 invalid_json
$ curl -s -X POST http://127.0.0.1:8765/v1/normalize -H "Content-Type: application/json" -d '{not-json}'
{"schema_version":1,"error":{"code":"invalid_json","message":"request body is not valid UTF-8 JSON"}}

# Missing field → 400 missing_text
$ curl -s -X POST http://127.0.0.1:8765/v1/normalize -H "Content-Type: application/json" -d '{}'
{"schema_version":1,"error":{"code":"missing_text","message":"field 'text' is required"}}

# Oversized input → 413 request_too_large (body larger than --max-body-bytes)
$ python -c "import json; print(json.dumps({'text': 'ا' * 3_000_000}, ensure_ascii=False))" > big.json
$ curl -s -X POST http://127.0.0.1:8765/v1/normalize \
       -H "Content-Type: application/json" --data-binary @big.json
{"schema_version":1,"error":{"code":"request_too_large","message":"request body exceeds the configured limit"}}

# Wrong content type → 415; missing Content-Length → 411; wrong method → 404 not_found
$ curl -s -X POST http://127.0.0.1:8765/v1/normalize -H "Content-Type: text/plain" -d 'x'
{"schema_version":1,"error":{"code":"unsupported_media_type","message":"Content-Type must be application/json"}}
```

### 7. كلمات الوقف عبر الخادم

لا يوجد في الخادم **نقاط نهاية مخصصة لكلمات الوقف أو التحليل** — سلوك كلمات الوقف يأتي من إعداد خط المعالجة الذي بدأته به. منذ الإصدار 1.15.1 أصبحت نتيجة كلمات الوقف قابلة للتسلسل إلى JSON بالكامل، فيعمل الإعداد المسبق `social_media` (وأي `stop_words_config` صريح) عبر HTTP:

```console
$ aranorm serve --preset social_media
$ curl -s -X POST http://127.0.0.1:8765/v1/normalize \
       -H "Content-Type: application/json" -d '{"text": "شفت هالفديو 😂 https://youtube.com/x"}'
```

```json
{
 "schema_version": 1,
 "result": {
  "original_text": "شفت هالفديو 😂 https://youtube.com/x",
  "normalized_text": "شفت هالفديو",
  "processing_metadata": {
   "is_msa": true,
   "stop_words_result": {
    "stop_words_found": [],
    "stop_words_stats": {"count": 0, "total_tokens": 2, "percentage": 0.0, "by_category": {}},
    "applied_stop_words_steps": ["scope:universal", "mode:remove"]
   }
  },
  "dialect": "MSA",
  "stop_words_removed": "شفت هالفديو"
 }
}
```

تخزّن مرحلة كلمات الوقف نتيجتها الغنية `StopWordsResult` داخل `NormalizationResult.processing_metadata`؛ ويحوّلها `to_dict()` إلى كائن JSON عادي (تتحول المجموعات إلى قوائم مرتّبة)، فيعمل `json.dumps` و `result.to_json()` و `/v1/normalize` و `/v1/batch` و `/v1/stream` جميعها مع خطوط المعالجة المفعّلة بها كلمات الوقف. (في الإصدار 1.15.0 كان هذا يرفع الخطأ `Object of type StopWordsResult is not JSON serializable`؛ والترقية تصلحه.)

---

## استكشاف الأخطاء وإصلاحها

| العَرَض | السبب | الحل |
|---|---|---|
| `Error: could not start server: [Errno 98] Address already in use` | عملية أخرى تمسك المنفذ (أو نسخة سابقة لم تخرج) | اختر `--port` آخر، أو أوقف العملية القديمة؛ `allow_reuse_address` يساعد إعادة التشغيل لكنه لا يستطيع مشاركة مقبس حي |
| `Error: could not start server: --streaming-root requires --streaming-enabled` | قيد ترتيب الأعلام | أضف `--streaming-enabled`، أو احذف `--streaming-root` |
| `Error: could not start server: streaming_root must be an existing directory` | مسار الجذر غير موجود | أنشئ الدليل أولاً — الخادم يتحقق عند الإقلاع |
| فشل جلب المتصفح بخطأ CORS | الخادم لا يرسل ترويسات CORS عمداً | أضف `Access-Control-Allow-Origin` (وما يلزم) في وكيلك العكسي، أو نادِ من الأصل نفسه/من جانب الخادم |
| تعليق العميل حتى المهلة على الدفعات الكبيرة | الدفعة ما تزال تُعالج (الخيوط + مهلة HTTP لديك) | ارفع مهلة العميل، أو اخفض `batch_size`، أو قسّم الطلب، أو انتقل إلى `/v1/stream` |
| `400 invalid_json` عشوائي من عميل مخصص | الجسم ليس UTF-8 أو `Content-Length` مفقودة (الترميز المجزأ غير مدعوم) | أرسل `Content-Length` صراحةً ورمّز الجسم بـ UTF-8 — انظر مثال العميل أعلاه |
| `404 not_found` على `/v1/stream` | المعالجة المتدفقة غير مفعلة على هذه النسخة | أعد التشغيل بـ `--streaming-enabled` |
| `409 stream_conflict` | طلب معالجة متدفقة سابق ما يزال يعمل لنقطة التفتيش تلك | دعه يكتمل، أو استخدم `checkpoint_path` مختلفاً |
| `413 request_too_large` على طلبات مشروعة | الجسم يتجاوز `--max-body-bytes` (الافتراضي 2,000,000) | ارفع قيمة العلم عند الإقلاع، أو أرسل دفعات أصغر |
| `422 invalid_request: Object of type StopWordsResult is not JSON serializable` | تشغيل AraNorm 1.15.0 مع خط معالجة تفعّل كلمات الوقف (الإعداد المسبق `social_media` أو إعداد صريح) — أُصلح في 1.15.1 | رقِّ إلى ≥ 1.15.1؛ انظر [السيناريو 7](#7-كلمات-الوقف-عبر-الخادم) |
| `/health/ready` يقول `"degraded"` | فشلت آخر محاولة إعادة تحميل حي (ملف إعداد تالف) | افحص `last_reload_error` وأصلح ملف الإعداد — يتعافى المراقب في دورة الاستطلاع التالية؛ ويواصل خط المعالجة القديم الخدمة في الأثناء |
| بطء الطلبات بعد إعادة تحميل | أُعيد بناء خط معالجة جديد (عدادات باردة) | أمر متوقع؛ خطوط المعالجة رخيصة — قِس بـ `/v1/describe` ولقطة المقاييس |

لما هو أعمق في السيناريوهات التشغيلية — وصفات Docker، ووحدات systemd، وإعادة التحميل دون توقف، والمراقبة، ودليل التشغيل — انظر [دليل النشر](deployment.md). وللمحرك المتدفق الكامن، ونقاط التفتيش، والإلغاء، انظر [دليل المعالجة المتدفقة](streaming.md).
