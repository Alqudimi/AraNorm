# دليل الأداء

> **النسخة الإنجليزية:** [Performance Guide](../performance.md)

يغطي هذا المستند التنميط (profiling)، والقياس المعياري (benchmarking)، ونصائح التحسين في AraNorm.

---

## القياسات المعيارية

شغِّل نص القياس المعياري المضمَّن:

```bash
python scripts/benchmark.py
```

### الأرقام المرجعية (Python 3.11، معالج حديث، خيط واحد)

| الإعداد | نصوص/ثانية | مللي ثانية/نص |
|---------------|-----------|---------|
| الإعداد المسبق (preset) `light` | ~50 000 | ~0.02 |
| الإعداد المسبق `standard` | ~15 000 | ~0.07 |
| الإعداد المسبق `deep` | ~8 000 | ~0.12 |
| الإعداد المسبق `social_media` | ~6 000 | ~0.17 |
| `standard` + كلمات الوقف | ~12 000 | ~0.08 |
| `standard` + المشاعر | ~5 000 | ~0.20 |

---

## نصائح التحسين

### 1. استخدم أخفَّ إعداد مسبق يلبي احتياجاتك

```python
# If you only need alef/hamza/diacritics normalization:
config = PipelineConfig(preset="light")

# Only use "deep" when normalized-form quality is critical
```

### 2. خزِّن النصوص المتكررة في الذاكرة المؤقتة (cache)

```python
from aranorm.utils.cache import NormalizationCache

cache = NormalizationCache(pipeline, maxsize=100_000)
# First call processes; subsequent identical texts return instantly
result = cache.process(text)

# For large files, keep memory bounded and preserve input order
with open("texts.txt", encoding="utf-8") as source:
    for result in cache.process_iter(source, batch_size=256, n_workers=4):
        consume(result)
```

يجمع `NormalizationCache.process_iter()` بين إعادة الاستخدام وفق LRU والدفعات المحدودة في خط المعالجة. اختر `maxsize` وفقاً لمعدل التكرار المتوقع؛ فالذاكرة المؤقتة الكبيرة جداً بلا جدوى حين تكون معظم المدخلات فريدة.

### 3. معالجة الدفعات متعددة الخيوط

```python
# Use n_workers > 1 for I/O-bound workloads or when optional ML models are used
results = pipeline.process_batch(texts, n_workers=4, batch_size=64)

# Streaming equivalent for generators/files; does not materialize all results
for result in pipeline.process_iter(texts, n_workers=4, batch_size=64):
    consume(result)
```

يبقى `process_batch()` ملائماً حين تحتاج إلى قائمة النتائج. فضِّل `process_iter()` للمتتاليات (iterables) غير المحدودة أو الملفات الكبيرة لأن الجزء المحدود الحالي فقط هو ما يُجسَّد في الذاكرة. وبسبب GIL، يستفيد تعدد الخيوط أكثر ما يستفيد حين تتضمن مراحل خط المعالجة إدخالاً/إخراجاً أو استدلال نماذج اختيارية؛ أجرِ القياس المعياري على عبء العمل المستهدف قبل زيادة عدد العمال.

### 4. عطِّل مراحل خط المعالجة غير المستخدمة

```python
config = PipelineConfig(
    preset="standard",
    # Disable what you don't need
    clean_html=False,
    clean_emails=False,
    normalize_digits=False,
)
```

### 5. أعد استخدام كائن خط المعالجة

إنشاء خط المعالجة يحمِّل ملفات البيانات ويجمِّع أنماط التعبيرات النمطية (regex). أنشئه مرة واحدة:

```python
# ❌ Don't do this in a loop
for text in texts:
    pipeline = ArabicNormalizationPipeline()  # expensive!
    result = pipeline.process(text)

# ✅ Do this
pipeline = ArabicNormalizationPipeline()
for text in texts:
    result = pipeline.process(text)
```

### 6. تجميع التعبيرات النمطية مسبقاً (تم بالفعل)

تجمِّع جميع معالجات AraNorm أنماط تعبيراتها النمطية وقت إنشاء الصنف (لا عند كل استدعاء). وتحصل على هذا مجاناً بإعادة استخدام نسخ المعالجات.

### 7. المعالجة المتدفقة للملفات الكبيرة

للمدخلات المفصولة بأسطر جديدة، استخدم مسار المعالجة المتدفقة في واجهة سطر الأوامر (CLI) بحيث يُعالَج المصدر والمخرجات تدريجياً:

```bash
aranorm batch --file texts.txt --stream --batch-size 256 \\
  --workers 4 --format jsonl --output normalized.jsonl
```

`--skip-errors` مفيد للمجموعات النصية الإنتاجية الصاخبة: يُبلَّغ عن السجلات الفاشلة وتُتخطى بينما تواصل السجلات الناجحة المعالجة. استخدم JSONL حين يستطيع المستهلكون اللاحقون معالجة كائن واحد في كل مرة؛ واستخدم CSV لسير عمل جداول البيانات وJSON حين تلزم مصفوفة صالحة واحدة.

### 8. التقسيم إلى أجزاء (chunking) للمستندات الكبيرة

```python
from aranorm.utils.chunker import TextChunker

chunker = TextChunker(max_tokens=512, overlap_tokens=32)
for chunk in chunker.chunk(large_document):
    result = pipeline.process(chunk.text)
```

---

## استهلاك الذاكرة

| المكوِّن | البصمة الذاكية (memory footprint) |
|-----------|-----------------|
| `ArabicNormalizationPipeline` (standard) | ~2–5 MB |
| `StopWordsRegistry` (كل اللهجات) | ~5–10 MB |
| `NormalizationCache(maxsize=10000)` | ~50–100 MB |
| نموذج CAMeL Tools | ~300–500 MB |
| نموذج Transformers (CODA/MSA) | ~500 MB – 2 GB |

---

## التنميط

```python
import cProfile
import pstats

profiler = cProfile.Profile()
profiler.enable()

pipeline.process_batch(BATCH_1000)

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats("cumulative")
stats.print_stats(20)
```

عناقات الزجاجة (bottlenecks) الشائعة التي يكشفها التنميط:
1. تجميع التعبيرات النمطية (خُفِّف الأثر: تُجمَّع مرة واحدة عند الإقلاع)
2. البحث في بنية Trie ضمن `StopWordsRegistry` (O(k) حيث k = طول الكلمة)
3. مسح وسوم اللهجة (خطي مع طول النص)

---

## الاستخدام غير المتزامن

للتكامل مع خوادم الويب العاملة بـ `asyncio` (FastAPI وaiohttp):

```python
@app.post("/normalize")
async def normalize(request: NormalizeRequest):
    result = await pipeline.process_async(request.text)
    return result.to_dict()
```

يشغِّل `process_async()` الدالةَ المتزامنة `process()` داخل منفِّذ تجمع الخيوط (thread-pool executor)، ما يمنع حجب حلقة الأحداث (event loop).
