# جلسات المعالجة المتدفقة القابلة للاستئناف

> **النسخة الإنجليزية:** [Resumable Streaming Sessions](../streaming.md)

**AraNorm v1.19.0** · تطبيع من ملف إلى ملف مقاوم للأعطال مع نقاط تفتيش

لتطبيع الدفعات في المجموعات النصية الكبيرة (corpora) وضعُ فشلٍ لا يرحم:
مهمة تنهار عند السطر 900,000 من أصل 1,000,000 ستبدأ إما من الصفر أو —
وهو الأسوأ — تبدأ من الصفر *وتنتج* مخرجات مكررة جزئياً. طبقة المعالجة
المتدفقة (streaming) في AraNorm تزيل وضع الفشل هذا؛ فالجلسة (session)
`StreamingSession` تقرأ ملف مصدر بترميز UTF-8 سطراً واحداً في كل مرة،
وتُلحق النتائج المطبَّعة بمخرجات JSONL، وتكتب **نقطة تفتيش (checkpoint)
دائمة بعد كل دفعة مثبَّتة (committed batch)**. عندما تُقتل العملية —
بسبب نشر (deploy)، أو قاتل OOM، أو استرداد مثيل spot، أو مجرد `Ctrl-C`
— تستأنف التشغيلةُ التالية الاستئنافَ (resume) من السطر الدقيق الذي
ثُبِّتت عنده آخر نقطة تفتيش: **دون تكرار أي سطر قط، ودون تخطي أي سطر
قط**. الطبقة صغيرة عن قصد — صنف واحد، وصفّا بيانات (dataclasses)
مجمّدان، ودالة مساعدة واحدة، وأربعة استثناءات — وتعمل بالكامل على
المكتبة القياسية: لا وسيط رسائل، ولا قاعدة بيانات، ولا منسِّق خارجي.

---

## جدول المحتويات

1. [البدء السريع](#البدء-السريع)
2. [كيف تعمل](#كيف-تعمل)
   - [تشريح نقطة التفتيش](#تشريح-نقطة-التفتيش)
   - [ضمانات الذرية](#ضمانات-الذرية)
   - [البصمات الثلاث](#البصمات-الثلاث)
   - [دورة التثبيت](#دورة-التثبيت)
3. [الاستئناف بعد الانهيار](#الاستئناف-بعد-الانهيار)
   - [ما الذي يتحقق منه `resume=True`](#ما-الذي-يتحقق-منه-resumetrue)
   - [دلالات إعادة المعالجة](#دلالات-إعادة-المعالجة)
4. [أوضاع الفشل والأخطاء](#أوضاع-الفشل-والأخطاء)
5. [التزامن والقفل](#التزامن-والقفل)
6. [سلامة المصدر](#سلامة-المصدر)
7. [الإلغاء](#الإلغاء)
8. [سير عمل واجهة سطر الأوامر](#سير-عمل-واجهة-سطر-الأوامر)
9. [الجلسات المطلقة عبر HTTP](#الجلسات-المطلقة-عبر-http)
10. [الحدود والضبط](#الحدود-والضبط)
11. [قائمة أفضل الممارسات](#قائمة-أفضل-الممارسات)

---

## البدء السريع

تحتاج جلسة المعالجة المتدفقة إلى ثلاثة مسارات مختلفة: **المصدر** (نص
UTF-8، عنصر واحد في كل سطر)، و**المخرجات** (JSONL)، و**نقطة التفتيش**
(JSON). باعتبار هذا الملف `corpus.txt`:

```text
السَّلامُ عَلَيْكُم وَرَحْمَةُ اللّٰهِ
كيف حالك يا صديقي؟
شلونك اخبارك؟
انا رايح للسوق اليوم
يوجد ١٢٣ طالب في المدرسة
هذا رابط https://example.com/article
ولكن، ماذا حدث بعد ذلك؟!
كتبتُ رسالةً طويلة جداً
```

…شغِّل الجلسة:

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig, StreamingSession

pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard"))

session = StreamingSession(
    pipeline,
    source_path="corpus.txt",
    output_path="corpus.normalized.jsonl",
    checkpoint_path="corpus.checkpoint.json",
    batch_size=4,
)
report = session.run()
```

يعيد `run()` كائن `StreamingSessionReport` مجمداً. خرجُ `to_dict()` الخاص
به عند الملف أعلاه:

```json
{
  "cancelled": false,
  "checkpoint_path": "/srv/streaming/corpus.checkpoint.json",
  "completed": true,
  "next_index": 8,
  "output_path": "/srv/streaming/corpus.normalized.jsonl",
  "pipeline_fingerprint": "e5144fa23504f33e7cc430627ba0ac536ba70e8690787250a19763d51628b3ed",
  "processed_count": 8,
  "resumed": false,
  "source_fingerprint": "117a9a5858ccb8835efdd04dda8aded2c4978d903211f8c2c822d1589d96e738",
  "source_path": "/srv/streaming/corpus.txt"
}
```

المخرجات بصيغة JSONL — كائن `NormalizationResult` كامل واحد لكل سطر
إدخال، مع حفظ النص الأصلي إلى جانب التطبيع:

```json
{"original_text": "السَّلامُ عَلَيْكُم وَرَحْمَةُ اللّٰهِ", "normalized_text": "السلام عليكم ورحمة الله", "dialect": "MSA", "applied_steps": ["remove_urls", "…", "normalize_diacritics", "normalize_digits", "fix_spacing"], "processing_time_ms": 10.887, "...": "..."}
```

كل ما تبقى من هذا الدليل يشرح ما تفعله الجلسة *نيابةً عنك* خلف الكواليس،
وأيُّ المقابض تُغيِّر هذا السلوك.

---

## كيف تعمل

تفسِّر `StreamingSession` المصدرَ بوصفه **عنصراً نصياً واحداً في كل سطر**
والمخرجاتِ بوصفها **JSONL بالإلحاق فقط (append-only)**. قبل أي إدخال/
إخراج، يتحقق المُنشئ من المسارات الثلاثة: يجب أن تكون سلاسل نصية
*مختلفة* (`ValueError: source, output, and checkpoint paths must be
distinct`)، وألا تُحيل إلى الملف نفسه عبر الوصلات إن كانت موجودة أصلاً
(`…must not alias the same file`)، وأن يكون كلٌّ من `batch_size` /
`n_workers` / `max_input_bytes` عدداً صحيحاً موجباً مع كون `lock_enabled`
قيمةً منطقية. تُخزَّن المسارات بصيغتها المطلقة وتُسجَّل في نقطة التفتيش
— فلا يمكن استئناف نقطة تفتيش إلا بجلسة تستخدم مواقع الملفات *نفسها*.

### تشريح نقطة التفتيش

نقطة التفتيش مستند JSON صغير مقروء بشرياً وخاضع للتحقق بشكل صارم. كل
حقل من حقوله:

| الحقل | النوع | المعنى |
|-------|------|---------|
| `schema_version` | `int` | دائماً `1` (`CHECKPOINT_SCHEMA_VERSION`). تحميل نقطة تفتيش بأي قيمة أخرى يرفع `CheckpointError` — التوافق الأمامي صريح لا عرضي. |
| `source_path` | `str` | المسار المطلق لملف الإدخال الذي تنتمي إليه نقطة التفتيش. |
| `output_path` | `str` | المسار المطلق لمخرجات JSONL المرتبطة بنقطة التفتيش. |
| `source_fingerprint` | `str` (64 hex) | بصمة SHA-256 للبايتات الدقيقة للملف المصدر. |
| `pipeline_fingerprint` | `str` (64 hex) | بصمة SHA-256 للإعداد القياسي لخط المعالجة (من `pipeline.configuration_fingerprint()`). |
| `next_index` | `int ≥ 0` | الفهرس الصفري لـ**سطر الإدخال التالي الذي سيُقرأ**. القيمة `0` تعني «لم يُعالَج شيء بعد». |
| `output_bytes` | `int ≥ 0` | إزاحة البايت داخل ملف المخرجات حتى آخر دفعة مثبَّتة. تُستخدم لاقتطاع أي ذيل غير مثبَّت عند الاستئناف. |
| `input_count` | `int ≥ 0` | عدد أسطر الإدخال المعالَجة والمثبَّتة بالكامل. |
| `completed` | `bool` | `True` بمجرد استهلاك المصدر بالكامل. |

`StreamCheckpoint` صفُّ بيانات (dataclass) مجمَّد مع تحقق صارم داخل
`__post_init__`: يجب أن تكون البصمات 64 محرفاً سداسياً عشرياً بالضبط،
وأن تكون العدادات غير سالبة، وألا يكون `next_index` أصغر من
`input_count`، ويرفض `from_dict()` الحقول المجهولة والمفقودة معاً —
نقطة التفتيش المحرَّرة يدوياً أو المقتطعة تفشل بصوتٍ عالٍ بدلاً من
الاستئناف من بيانات عديمة القيمة:

```python
StreamCheckpoint.from_dict({"schema_version": 1, "surprise": True})
# CheckpointError: unknown checkpoint fields: ['surprise']
StreamCheckpoint.from_dict({"schema_version": 1})
# CheckpointError: missing checkpoint fields: ['completed', 'input_count', ...]
```

يقرأ `StreamCheckpoint.load(path, *, max_bytes=...)` نقطة تفتيش مع سقفٍ
للحجم (الافتراضي 1 MiB، والحد الأدنى 256 بايت) — «نقطة تفتيش» بحجم
غيغابايتات متعددة تُعامَل بوصفها فساداً أو إساءة استخدام، لا بوصفها
حالة.

### ضمانات الذرية

يُكتَب الأثران الدائمان كلاهما بطريقة تجعل انهياراً عند *أي* تعليمة
يترك على القرص سابقاً متسقاً:

- **كتابات نقطة التفتيش** (`write_atomic`) تذهب إلى ملف مؤقت في *نفس
  الدليل* الذي فيه الهدف، ثم تُمرَّر عبر `flush()` + `os.fsync()`، ثم
  يُكتب بها فوق مسار نقطة التفتيش عبر `os.replace()`. عملية
  `os.replace` ذرّية (atomic)، لذا يرى القرّاء إما نقطة التفتيش القديمة
  أو الجديدة — وليس أبداً نقطة جزئية.
- **كتابات المخرجات** تُلحَق وتُزامَن مع القرص عبر fsync *قبل* كتابة
  نقطة التفتيش، فلا يُعلِن `output_bytes` أبداً عن بايتات لا تزال قيد
  النقل.
- عند الاستئناف، تُفتَح المخرجات بالوضع `r+`، ويُنقَل المؤشر إلى
  `checkpoint.output_bytes`، ثم **تُقتطَع** — الدفعة التي أُلحقت لكنها
  لم تُثبَّت أبداً (انهيار بين fsync للمخرجات وإعادة تسمية نقطة
  التفتيش) تُهمَل ويُعاد معالجتها مرة واحدة بالضبط.

### البصمات الثلاث

تربط نقطة التفتيش ثلاثة أشياء معاً، لكلٍّ منها بصمة SHA-256 خاصة به:

1. **بصمة المصدر** — تجزِّئ `fingerprint_file(path)` بايتات المصدر الخام
   في أجزاء (chunks) بحجم 1 MiB (`DEFAULT_FINGERPRINT_CHUNK_BYTES`).
   المحتوى المتطابق ينتج بصمات متطابقة؛ وأي تعديل، ولو بايتاً واحداً،
   يغيِّرها.
2. **بصمة خط المعالجة (pipeline)** — تجزِّئ
   `pipeline.configuration_fingerprint()` الإعدادَ القياسي فقط (يُستبعد
   نصُّ الإدخال وحالة التشغيل). قلبُ علمٍ واحد — `remove_diacritics`،
   أو إعداد مسبق (preset) مختلف، أو إعدادات الكلمات الوقفية — ينتج بصمة
   مختلفة.
3. **ربط المخرجات** — زوج `source_path`/`output_path` في نقطة التفتيش
   بالإضافة إلى إزاحة `output_bytes`. ترفض نقطة التفتيش أن تُعاد مقابل
   ملف مخرجات مختلف أو ملف تقلَّص إلى ما دون تلك الإزاحة.

إذا اختلف أيٌّ من الثلاثة مع الاستدعاء الحالي، ترفع الجلسة
`CheckpointError` **قبل كتابة أي شيء** — لا يُعاد تفسير نقطة التفتيش
بصمتٍ أبداً.

### دورة التثبيت

لكل دفعة من `batch_size` سطراً، تنفِّذ الجلسة دورة تثبيت (commit) واحدة.
توجد على القرص نقطة تفتيش تصف الحالة *N*؛ وتنقلها الدورة ذرّياً إلى
الحالة *N + batch_size*:

```text
   checkpoint (state N)                        source file
   next_index = i          ┌──────────────▶  line i, i+1, … i+b-1
   output_bytes = o        │                 (read from next_index)
   input_count  = n        │
        │                 │
        ▼                 │
   ┌──────────────────────────────────────────────────────────┐
   │  1. read next batch (≤ batch_size lines) from source     │
   │  2. pipeline.process_iter(batch)  → NormalizationResults │
   │  3. exporter.write_jsonl(results, output)  → append JSONL│
   │  4. output.flush() + os.fsync(output)                    │
   │  5. StreamCheckpoint(                                   │
   │        next_index  = i + len(batch),                    │
   │        output_bytes = output.tell(),                    │
   │        input_count  = n + len(batch))                   │
   │     .write_atomic(checkpoint)  → temp + fsync + replace │
   └──────────────────────────────────────────────────────────┘
        │
        ▼
   checkpoint (state N+1)  — steps 4 and 5 both durable before continuing
```

تفصيلان يجعلان الدورة مقاومةً للأعطال (crash-safe). تُزامَن المخرجات مع
القرص *قبل* استبدال نقطة التفتيش، فلا تدَّعي نقطة التفتيش أبداً
تقدُّماً ليس على القرص؛ ويقتطع مسار الاستئناف المخرجات إلى
`output_bytes`، لذا تكلِّف النافذةُ بين الخطوتين 4 و5 إعادةَ معالجة
دفعة واحدة على الأكثر — وليس أبداً سطراً مكرراً في المخرجات المثبَّتة.

---

## الاستئناف بعد الانهيار

`run(resume=True)` هو الخيار الافتراضي. السجل التالي حقيقي: عولجت مجموعة
نصية من 20,000 سطر مع `batch_size=32`، وقُتلت العملية بأمر `kill -9` بعد
نحو ثلاث ثوانٍ من بدئها. نقطة التفتيش المتروكة على القرص:

```json
{
  "schema_version": 1,
  "source_path": "/srv/streaming/big-corpus.txt",
  "output_path": "/srv/streaming/big-corpus.normalized.jsonl",
  "source_fingerprint": "8863a9ec3e38b381d7bd1ec80deb76ec5bde8b5a2314e3f424d988c835cac14e",
  "pipeline_fingerprint": "e5144fa23504f33e7cc430627ba0ac536ba70e8690787250a19763d51628b3ed",
  "next_index": 7232,
  "output_bytes": 5652453,
  "input_count": 7232,
  "completed": false
}
```

نجا 7,232 من أصل 20,000 سطر من القتل. الاستئناف بنفس خط المعالجة
والمسارات نفسها أنهى المهمة:

```python
report = StreamingSession(
    pipeline, "big-corpus.txt", "big-corpus.normalized.jsonl",
    "big-corpus.checkpoint.json", batch_size=32,
).run(resume=True)

print(report.resumed, report.processed_count, report.completed)
# True 20000 True
```

يؤكد فحصٌ بعد التنفيذ الضمانَ: تحتوي المخرجات على 20,000 سطر بالضبط،
و`original_text` في كل سطر من المخرجات يطابق سطر المصدر في الموضع نفسه —
الترتيب محفوظ، وصفر تكرارات، وصفر أسطر متخطاة.

### ما الذي يتحقق منه `resume=True`

قبل إلحاق بايت واحد، تعيد الجلسة اشتقاق كل ما تدَّعيه نقطة التفتيش ثم
تقارن:

| التحقق | رسالة الفشل (`CheckpointError`) | ما الذي يحميه |
|--------|--------------------------------------|------------------|
| تساوي `checkpoint.source_path` / `output_path` مع مسارات هذه الجلسة | `checkpoint paths do not match this session` | إعادة تشغيل نقطة تفتيش مقابل ملفات مختلفة (حتى نسخة مطابقة من المصدر في مسار مختلف). |
| تساوي `fingerprint_file(source)` مع `source_fingerprint` | `source fingerprint does not match checkpoint` | المصدر تغيَّر بعد كتابة نقطة التفتيش — كان الاستئناف سيتخطى بصمتٍ المنطقةَ المتغيرة أو يكررها. |
| تساوي `pipeline.configuration_fingerprint()` مع `pipeline_fingerprint` | `pipeline fingerprint does not match checkpoint` | إعداد خط المعالجة تغيَّر — كانت الأسطر المتبقية ستُطبَّع بقواعد مختلفة عن قواعد الأسطر المثبَّتة. |
| تحقق `os.path.getsize(output) >= checkpoint.output_bytes` | `checkpoint output offset exceeds output size` | المخرجات اقتُطعت أو استُبدلت؛ الإزاحة المسجلة لم تعد تشير إلى بادئة صالحة. |
| تحليل نقطة التفتيش بصرامة (`schema_version`، مجموعة الحقول، الأنواع) | مثلاً `unknown checkpoint fields: ['surprise']` | نقاط تفتيش محرَّرة يدوياً أو تالفة أو من إصدار مختلف. |

إذا كانت نقطة التفتيش موسومةً بـ `completed`، تعود الجلسة فوراً مع
`resumed=True, completed=True` — إعادة تشغيل جلسة منتهية عمليةٌ ذات نتيجة
واحدة (idempotent) عديمة الأثر ورخيصة، آمنةٌ للربط في حلقة إعادة محاولة
(retry loop).

### دلالات إعادة المعالجة

وحدة المعالجة «مرة واحدة بالضبط» هي **الدفعة المثبَّتة**:

- تُقرأ الأسطر بدءاً من `checkpoint.next_index`؛ وكل ما سبقه يُتخطى دون
  فك ترميز أو تطبيع.
- البايتات المُلحقة بعد `checkpoint.output_bytes` تُقتطَع عند الاستئناف،
  فالدفعة التي انهارت بين fsync للمخرجات وإعادة تسمية نقطة التفتيش
  يُعاد معالجتها — مخرجاتها نصف المكتوبة تُهمَل ولا تتكرر.
- يتجاهل `resume=False` (أمر `stream run` في واجهة سطر الأوامر) أيَّ
  نقطة تفتيش موجودة، ويقتطع المخرجات، ويبدأ من السطر 0 — لإعادة عمل
  مهمة عمداً، وليس أبداً لمواصلتها.

---

## أوضاع الفشل والأخطاء

تُصدَّر استثناءات المعالجة المتدفقة الأربعة كلها من حزمة `aranorm`
العلوية. يرث `StreamingSessionError` من `AraNormError` و`RuntimeError`
معاً؛ ويرث `CheckpointError` فوق ذلك من `ValueError`، لذا تلتقطه
معالجات `except ValueError` العامة.

| الاستثناء | يُرفع عندما | السبب النمطي | الاسترداد |
|-----------|-------------|---------------|----------|
| `StreamingSessionError` | لا تستطيع الجلسة العمل بأمان لسببٍ ليس متعلقاً بنقطة التفتيش. | المصدر مفقود (`source file does not exist: …`)، أو المصدر أكبر من `max_input_bytes`، أو دليل المخرجات غير قابل للكتابة، أو فشل إدخال/إخراج أو فك ترميز في منتصف التشغيل. | أصلح مشكلة نظام الملفات (استعد المصدر، ارفع الحد، صحِّح الأذونات)، ثم أعد التشغيل مع `resume=True`. |
| `CheckpointError` | البيانات الوصفية لنقطة التفتيش مفقودة أو مشوهة أو غير متوافقة مع هذا الاستدعاء. | عدم تطابق بصمة المصدر أو خط المعالجة، عدم تطابق المسارات، تقلُّص المخرجات، JSON محرَّر يدوياً، `schema_version` مجهول، نقطة تفتيش أكبر من سقف الحجم. | حدِّد القصد: استعد المصدر/خط المعالجة المطابق للاستئناف، أو احذف نقطة التفتيش (والمخرجات) للبدء من جديد. لا تحرِّر نقطة تفتيش يدوياً أبداً. |
| `StreamingSessionConflictError` | عملية أخرى تمسك القفل الاستشاري لنقطة التفتيش هذه. | عامل (worker) ثانٍ بدأ بـ `lock_enabled=True` بينما الجلسة لا تزال تعمل. | انتظر انتهاء المالك، أو وجِّه العامل الثاني إلى مجموعة نقطة تفتيش مختلفة. يُحرَّر القفل تلقائياً عند خروج المالك. |
| `StreamingSourceChangedError` | المصدر تغيَّر أثناء عمل الجلسة. | منتج ألحق بالمصدر أو أعاد كتابته في منتصف التشغيل. | عامل المصدر بوصفه غير قابل للتغيير: جهِّز ملف لقطة جديد، ووجِّه جلسة *جديدة* (بنقطة تفتيش جديدة) إليه، وأرشِف القديم. |

يجلس استثناءٌ واحد ذو صلة خارج التسلسل الهرمي للمعالجة المتدفقة: رمز
`CancellationToken` يُطلَق *بينما دفعةٌ في منتصف المعالجة* يجعل
`process_iter()` يرفع `ProcessingCancelledError`، الذي تعيد الجلسة رفعه
(انظر [الإلغاء](#الإلغاء)).

---

## التزامن والقفل

افتراضياً لا تأخذ الجلسة أي أقفال — فالمهمة أحادية العملية لا تدفع أي
كلفة إضافية. للتخزين المشترك (مساحة scratch مثبتة عبر NFS، أو وحدة تخزين
مثبتة قد يتقاطع فيها عمل cron مع إصلاح يدوي)، فعِّل **قفل Unix
استشارياً (advisory lock)**:

```python
session = StreamingSession(
    pipeline, "corpus.txt", "corpus.normalized.jsonl", "corpus.checkpoint.json",
    lock_enabled=True,   # flock on corpus.checkpoint.json.lock
)
```

الدلالات:

- ملف القفل هو `<checkpoint_path>` + `DEFAULT_SESSION_LOCK_SUFFIX`
  (`.lock`)، يُنشأ بجوار نقطة التفتيش ويُمسَك عبر
  `fcntl.flock(LOCK_EX | LOCK_NB)` طوال `run()` بأكمله — بتمريرة البصمات
  وكل دورة تثبيت متضمنةً.
- إذا كان القفل ممسوكاً بالفعل، يرفع `run()` فوراً استثناء
  `StreamingSessionConflictError: another process owns this streaming
  session`، دون لمس المخرجات أو نقطة التفتيش.
- القفل **استشاري**: ينسِّق العمليات التي تفعِّله هي أيضاً، ولا يحمي من
  كاتب عطَّل القفل لديه، وغير متاح على المنصات غير Unix (يرفع هناك
  `StreamingSessionError` عند طلبه).
- تُحرَّر الأقفال عندما تعود `run()` أو تموت العملية — `flock` مرتبط
  بوصف الملف المفتوح، لذا لا يترك مالكٌ مقتول قفلاً عالقاً أبداً. قد
  يبقى ملف `.lock` الفارغ؛ وهذا غير ضار.

تكشف واجهة سطر الأوامر هذا بالخيار `--lock`، وتفعِّل نقطة النهاية
(endpoint) `/v1/stream` عبر HTTP القفل **بشكل غير مشروط** (انظر أدناه).

---

## سلامة المصدر

تفترض جلسة المعالجة المتدفقة أن المصدر **لقطة غير قابلة للتغيير
(immutable snapshot)**، وتفرض هذا الافتراض إيجابياً: قبل القراءة الأولى
وقبل *كل* دفعة، تقارن الجلسة توقيع `stat` للمصدر (الجهاز، وinode،
والحجم، وmtime) بالتوقيع الملتقَط عند بدء التشغيل. إذا تغيَّر التوقيع،
تعيد الجلسة تجزئة الملف؛ وإذا تغيَّرت SHA-256 أيضاً، تُجهِض الجلسة عملها
باستثناء `StreamingSourceChangedError: source file changed during
streaming` (الملف المختفي ينتج `source file became unavailable during
streaming`).

هذا تصميم **مغلق عند الفشل (fail-closed)** متعمَّد: مصدر ينمو أثناء
التشغيل سيُزيح ترقيم الأسطر الذي يعتمد عليه `next_index`، فاسداً بصمتٍ
دلالات «مرة واحدة بالضبط». يكلِّف الفحص استدعاء `stat()` واحداً لكل
دفعة، زائد إعادة تجزئة كاملة فقط عند اكتشاف تغيير فعلي. سير العمل
العملي للبيانات الحية هو اللقطات المؤرَّخة — يكتب المنتجون إلى
`corpus-2025-01-08.txt`، وتستهلك الجلسة ذلك الملف، وتذهب البيانات
الجديدة إلى `corpus-2025-01-09.txt` مع زوج مخرجات/نقطة تفتيش خاص به.
إن كان لا بد من الإلحاق إلى اسم الملف نفسه، فأنهِ الجلسة الحالية أولاً،
ثم ابدأ جلسة جديدة بنقطة تفتيش جديدة.

---

## الإلغاء

يقبل `StreamingSession` رمز `CancellationToken` اختيارياً للإيقاف الرشيق
(graceful shutdown) التعاوني (مثلاً، معالج إشارة في عملية عامل):

```python
import signal
from aranorm import CancellationToken, StreamingSession

token = CancellationToken()
signal.signal(signal.SIGTERM, lambda signum, frame: token.cancel())

report = StreamingSession(
    pipeline,
    source_path="big-corpus.txt",
    output_path="big-corpus.normalized.jsonl",
    checkpoint_path="big-corpus.checkpoint.json",
    cancellation_token=token,
).run()
```

نتيجتان ممكنتان، وكلتاهما آمنتان:

1. **إلغاء ملحوظ عند حد الدفعة** (يُفحص قبل كل دفعة وبعد كل
   `process_iter`): تعيد `run()` تقريراً مع `cancelled=True,
   completed=False` وعدادات آخر دفعة *مثبَّتة* — مثلاً `cancelled=True,
   processed=0, next_index=0` لرمزٍ أُلغي قبل التشغيل.
2. **إلغاء يقع في منتصف الدفعة**: الفحوصات التعاونية في خط المعالجة
   ترفع `ProcessingCancelledError`، الذي تعيد الجلسة رفعه بدل ابتلاعه.
   في تشغيلة موثقة أُطلق الرمز عند 0.35 ثانية؛ وكانت نقطة التفتيش على
   القرص لا تزال تصف آخر دفعة مثبَّتة (`next_index: 928`)، وأنهى
   تشغيلُ `run(resume=True)` لاحقاً جميع الأسطر المتبقية.

في الحالتين الحالة الدائمة متطابقة: نقطة التفتيش تعكس آخر دفعة مثبَّتة
بالكامل، والمخرجات تحوي أسطر تلك الدفعة بالضبط، و`resume=True` يواصل من
هناك. لا تعامل `ProcessingCancelledError` أبداً بوصفه فقداناً للبيانات —
تحقق من `aranorm stream status` واستأنف.

---

## سير عمل واجهة سطر الأوامر

يلف الأمر `aranorm stream` الجلسة نفسها: يبدأ `run` من جديد
(`resume=False`)، ويواصل `resume` من نقطة التفتيش، ويفحص `status` نقطة
تفتيش دون تشغيل أي شيء. يحوِّل `--json` أيَّاً منها إلى مخرجات قابلة
للقراءة آلياً (`status --json` يطبع `to_dict()` الدقيق لنقطة التفتيش؛
و`run --json` يطبع `{"ok": true, "report": {...}}`):

```console
$ aranorm stream run --source sample.txt --output sample.normalized.jsonl \
                     --checkpoint sample.ckpt.json --preset standard --batch-size 2
Processed streaming session
Source     : /srv/streaming/sample.txt
Output     : /srv/streaming/sample.normalized.jsonl
Checkpoint : /srv/streaming/sample.ckpt.json
Processed  : 5
Next index : 5
Completed  : yes
```

```console
$ aranorm stream status --checkpoint sample.ckpt.json --json
{
  "completed": true,
  "input_count": 5,
  "next_index": 5,
  "output_bytes": 3900,
  "output_path": "/srv/streaming/sample.normalized.jsonl",
  "pipeline_fingerprint": "e5144fa23504f33e7cc430627ba0ac536ba70e8690787250a19763d51628b3ed",
  "schema_version": 1,
  "source_fingerprint": "19ba3484a5bd7092fc2ccf23d70e1c3e2f36e90a1c6cb529f8072d890787ef1c",
  "source_path": "/srv/streaming/sample.txt"
}
```

تذهب إخفاقات الطباعة إلى stderr وتخرج بالرمز `1`، فتتفرع عليها خطوط
أنابيب الصدفة:

```console
$ aranorm stream resume --source mutated.txt --output r.normalized.jsonl \
                        --checkpoint r.ckpt.json
Error: streaming session failed: checkpoint paths do not match this session
```

يعيش المرجع الكامل للأعلام في [cli.md](cli.md)؛ والأعلام الأهم هنا هي
`--preset` (يجب أن يطابق نقطة التفتيش عند الاستئناف)، و`--lock`،
و`--batch-size`، و`--workers`، و`--max-input-bytes` (الافتراضي 1 GiB).
لاحظ أن واجهة سطر الأوامر تبني خط المعالجة من `--preset` فقط — المهمات
التي تحتاج `PipelineConfig` مخصصاً (أهداف اللهجات، الكلمات الوقفية،
تجاوزات الأعلام الفردية) ينبغي أن تستخدم واجهة Python البرمجية أو غلافاً
صغيراً حول `PipelineConfig.from_file`، لأن الإعداد غير المطابق يرفضه فحص
بصمة خط المعالجة عند الاستئناف.

---

## الجلسات المطلقة عبر HTTP

عندما يعمل AraNorm كخدمة (`aranorm serve`)، تكشف نقطة النهاية
`POST /v1/stream` المعالجةَ المتدفقة لأدوات التنسيق — **معطلة
افتراضياً**. فعِّلها بـ `--streaming-enabled` وحُدَّها بـ
`--streaming-root`:

```console
$ aranorm serve --host 127.0.0.1 --port 8765 \
                --streaming-enabled \
                --streaming-root /srv/streaming
```

يذكر الطلب مسارات الجلسة الثلاثة زائد ضبطٍ اختياري؛ و`resume` افتراضياً
`true`:

```console
$ curl -s -X POST http://127.0.0.1:8765/v1/stream -H "Content-Type: application/json" \
       -d '{"source_path": "/srv/streaming/job1.txt",
             "output_path": "/srv/streaming/job1.normalized.jsonl",
             "checkpoint_path": "/srv/streaming/job1.ckpt.json", "batch_size": 32}'
```

```json
{
  "schema_version": 1,
  "report": {
    "source_fingerprint": "19ba3484a5bd7092fc2ccf23d70e1c3e2f36e90a1c6cb529f8072d890787ef1c",
    "pipeline_fingerprint": "e5144fa23504f33e7cc430627ba0ac536ba70e8690787250a19763d51628b3ed",
    "processed_count": 5, "next_index": 5,
    "resumed": false, "completed": true, "cancelled": false
  }
}
```

سلوكيات تختلف عن واجهة Python البرمجية:

- **القفل مفروض التفعيل** — يبني المعالج الجلسة مع `lock_enabled=True`،
  فلا تستطيع الطلبات المتزامنة على مجموعة نقطة التفتيش نفسها أن تتداخل
  كتاباتها؛ الخاسر يحصل على `409 {"code": "stream_conflict"}`.
- **المسارات محدودة.** مع ضبط `--streaming-root`، يُحَلُّ كل مسار
  (`realpath`) ويجب أن يقيم داخل ذلك الدليل، وإلا فشل الطلب بـ
  `403 {"code": "stream_path_forbidden"}`. من دون جذر، تقبل نقطة النهاية
  أي مسار قابل للقراءة — لا تشغّلها أبداً بهذه الطريقة خارج جهاز محكوم
  بإحكام. تُحَلُّ المسارات النسبية مقابل دليل عمل *الخادم* نفسه، لذا
  فضِّل المسارات المطلقة.
- يجب أن تكون `batch_size` و`workers` و`max_input_bytes` أعداداً صحيحة
  موجبة وأن يكون `resume` قيمةً منطقية؛ المخالفات تعيد `422
  invalid_request`.
- تعمل الجلسة بشكل متزامن — يصل الرد عند انتهائها. احفظ نقطة النهاية
  لمشغلات التنسيق؛ وأدر المهمات الكبيرة عبر واجهة سطر الأوامر أو واجهة
  Python البرمجية.

يغطي [دليل النشر](deployment.md) كاملَ سطح نقاط النهاية وقائمةَ تحصين
الأمان.

---

## الحدود والضبط

| المعامل | الافتراضي | الإرشاد |
|-----------|---------|----------|
| `max_input_bytes` | `1024**3` (1 GiB) | سقف صارم لحجم الملف المصدر، يُفحص قبل المعالجة. ارفعه عن قصد للقطات الكبيرة؛ وأبقه ضيقاً عندما تأتي الطلبات من عملاء HTTP. |
| `batch_size` | `32` | حبيبية التثبيت. الدفعات الأكبر توزِّع كلفة fsync لنقاط التفتيش (أسرع) لكنها تخسر عملاً أكثر عند الانهيار وتحجب أطول بين فحوص الإلغاء. المدى 32–256 معقول لمجموعات «سطر لكل عنصر». |
| `n_workers` | `1` | الخيوط التي يستخدمها `process_iter` لكل دفعة. التطبيع عمل بايثوني بـ regex يستهلك المعالج، فالمكاسب متواضعة وسرعان ما تستوي؛ قِس قبل التوسع. |
| `DEFAULT_CHECKPOINT_MAX_BYTES` | `1024**2` (1 MiB) | السقف الذي يفرضه `StreamCheckpoint.load`. نقاط التفتيش بضع مئات من البايتات؛ بلوغ هذا السقف يعني أن الملف ليس نقطة تفتيش. |
| `DEFAULT_FINGERPRINT_CHUNK_BYTES` | `1024**2` (1 MiB) | حجم تخصيص القراءة لتمريرات SHA-256 (`fingerprint_file(..., chunk_bytes=...)`، الحد الأدنى 1024). |
| `CHECKPOINT_SCHEMA_VERSION` | `1` | ارفع هذا إن صغتَ يوماً صيغَ نقاط تفتيش مستقبلية يدوياً؛ أداة التحميل ترفض القيم الأخرى. |

نقطة مرجعية للإنتاجية: مجموعة نصية من 20,000 سطر من جمل قصيرة بأسلوب
وسائل التواصل (الإعداد المسبق standard، و`batch_size=32`، وعامل واحد)
اكتملت في ≈7.6 ث على نواة حاوية واحدة — نحو 2,600 سطر/ث، يهيمن عليها
عمل التطبيع نفسه لا إدخال/إخراج نقاط التفتيش. تجزئة الملف نفسه تكلِّف
تمريرة تدفق واحدة فوق بايتاته.

---

## قائمة أفضل الممارسات

- [ ] **عامل المصدر بوصفه غير قابل للتغيير** — جهِّز ملفات لقطات
  مؤرَّخة؛ لا تُلحق أبداً بملف تقرأه جلسة نشطة.
- [ ] **مجموعة نقطة تفتيش واحدة لكل زوج (مصدر، خط معالجة)** — اسم نقطة
  التفتيش هو هوية المهمة؛ أدرج تاريخ اللقطة إن كانت المصادر تتناوب.
- [ ] **أبقِ المسارات الثلاثة على نظام ملفات دائم واحد** (لا `/tmp`
  المؤقت على أجهزة التشغيل) — الذرية تفترض دلالات fsync حقيقية.
- [ ] **فعِّل `--lock` كلما أمكن أن تمسَّ عملية ثانية نقطة التفتيش** —
  cron، وإعادات محاولة CI، والبشر، كلهم يُحتسبون.
- [ ] **لفَّ المهمات في حلقة إعادة محاولة** — الجلسة المنتهية عملية
  عديمة الأثر؛ والمنهارة تستأنف في ثوانٍ.
- [ ] **عالج الاستثناءات الأربعة كلَّ واحد بطريقته** — تعارض: انتظر؛
  نقطة تفتيش: قرِّر؛ تغيَّر المصدر: أعد التجهيز؛ خطأ جلسة: حقِّق.
- [ ] **فضِّل `resume=True`** — `resume=False` لإعادة عمل مهمة عمداً من
  الصفر فقط.
- [ ] **احكم على الاكتمال بـ `report.completed` / `report.cancelled`**،
  لا بمجرد غياب الاستثناءات.
- [ ] **أبقِ `batch_size` معتدلاً (32–256)** لتبقى خسائر الانهيار وزمن
  استجابة الإلغاء صغيرين نسبةً إلى طول المهمة.
- [ ] **بعد تغيير خط المعالجة، ابدأ نقطة تفتيش جديدة** وقارن المخرجات
  بدل محاربة حارس البصمة.

---

*انظر أيضاً: [deployment.md](deployment.md) لتقديم AraNorm في الإنتاج
(بما في ذلك الجلسات المطلقة عبر HTTP)، و[cli.md](cli.md) للمرجع الكامل
لأوامر سطر الأوامر.*
