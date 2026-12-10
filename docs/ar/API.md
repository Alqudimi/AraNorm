<div dir="rtl">

# مرجع الواجهات — AraNorm

توفّر AraNorm **ثلاث واجهات حقيقية موثّقة** فوق محرك التطبيع نفسه:

| الواجهة | نقطة الدخول | المرجع |
|---|---|---|
| **واجهة بايثون** | `import aranorm` — 116 تصديراً عاماً في الطبقة العليا + 163 اسماً في `aranorm.analysis` | [api.md](api.md) (كامل، أكثر من 800 سطر) |
| **سطر الأوامر** | `aranorm <أمر>` — 51 أمراً فرعياً (أو `python -m aranorm.cli <أمر>`) | [cli.md](cli.md) |
| **خادم HTTP** | `aranorm serve` — `/v1/normalize`، `/v1/batch`، `/v1/stream` اختياري، `/health/live`، `/health/ready` | [server.md](server.md) |

المشروع **منشور فعلاً** كمكتبة على [PyPI](https://pypi.org/project/aranorm/) (`pip install aranorm`) ويكشف **فعلاً** واجهة HTTP عامة عبر خادمه المدمج — وكلا الادعاءين مُتحقَّق منه أدناه بمخرجات منفَّذة.

---

## واجهة بايثون — بداية سريعة

```python
from aranorm import ArabicNormalizationPipeline

pipeline = ArabicNormalizationPipeline.from_preset("standard")
result = pipeline.process("أَهلاً بكم ٢٠٢٥!!")
print(result.normalized_text)   # 'اهلا بكم 2025!!'
```

الإشتقاق والتجذيع (الخلفيات المدمجة، صفر اعتماديات):

```python
from aranorm import AraNormLemmatizer, AraNormLightStemmer

print(AraNormLemmatizer().lemmatize("المدارس"))   # 'مدرسة'
print(AraNormLightStemmer().stem("والمدارس"))     # 'مدارس'
```

التحليل (27 محرك محلل + 33 دالة تحليل فورية `analyze_*` في `aranorm.analysis`):

```python
from aranorm.analysis import SentimentAnalyzer, analyze_wordplay

print(SentimentAnalyzer().analyze("هذا المنتج رائع جداً").label)   # 'positive'
print(analyze_wordplay("العلم يبني صاحبه، والعمل يرفع صاحبه").tamm_pairs)
# [('العلم', 'والعمل')]
```

جميع المخرجات أعلاه نُفِّذت فعلياً على AraNorm 1.20.0. السطح البرمجي الكامل الموصوف بالأنواع — خط المعالجة، المعالجات، المحللات، إعادة محاولة الدفعات، جلسات البث، اللقطات، المواصفات، الاستثناءات — موثّق رمزاً برمزٍ في [api.md](api.md).

## خادم HTTP — بداية سريعة

```console
$ aranorm serve --port 8765 &
$ curl -s http://127.0.0.1:8765/health/ready
{"schema_version":1,"status":"ready","ready":true, …}

$ curl -s -X POST http://127.0.0.1:8765/v1/normalize \
    -H "Content-Type: application/json" \
    -d '{"text": "أَهلاً بكم", "preset": "standard"}'
{"schema_version":1,"result":{"original_text":"أَهلاً بكم","normalized_text":"اهلا بكم", …}}
```

- `POST /v1/normalize` — تطبيع نص واحد بخط معالجة الخادم
- `POST /v1/batch` — تطبيع قائمة نصوص في استدعاء واحد
- `GET /v1/stream` — تطبيع ملف-إلى-ملف قابل للاستئناف؛ **اختياري (opt-in)**، شغّل الخادم مع `--streaming-enabled`
- `GET /health/live` و`GET /health/ready` — فحوص الحياة والجاهزية

مخططات الطلب/الاستجابة، وأكواد الأخطاء (400/404/413/422/500)، وسير إعادة التحميل الحي: [server.md](server.md).

## أين تنظر

1. **التكامل البرمجي:** [api.md](api.md) — كل رمز عام، موصوف الأنواع ومغطى بالاختبارات.
2. **سير العمل في الطرفية:** [cli.md](cli.md) — جميع الأوامر الخمسين مع الخيارات ومخرجات JSON.
3. **التصميم الداخلي:** [ARCHITECTURE.md](ARCHITECTURE.md) لخريطة النظام، ثم [architecture.md](architecture.md) للتعمق.
4. تحتاج سطحاً برمجياً مستقراً غير موجود بعد؟ افتح مشكلة (issue) — الطلبات ترسم خارطة الطريق.

---

صيانة وتطوير [Abdulaziz Mohammed Alqudimi](https://github.com/Alqudimi) · Alqudimi Technology

</div>
