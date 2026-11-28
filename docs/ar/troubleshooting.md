# استكشاف الأخطاء وإصلاحها

> **النسخة الإنجليزية:** [Troubleshooting](../troubleshooting.md)

مشكلات شائعة وكيفية إصلاحها.

---

## أخطاء الاستيراد

### `ModuleNotFoundError: No module named 'aranorm'`

الحزمة غير مثبتة في بيئة بايثون النشطة.

```bash
pip install aranorm
# or for development
pip install -e .
```

### `ModuleNotFoundError: No module named 'camel_tools'`

استخدمت `use_camel_tools=True` لكنّ الحزمة الإضافية الاختيارية (optional extra) غير مثبتة.

```bash
pip install "aranorm[camel]"
```

### `ModuleNotFoundError: No module named 'transformers'`

استخدمت `dialect_target="coda"` مع `ModelDialectStrategy` لكن تبعيات تعلّم الآلة (ML) غير موجودة.

```bash
pip install "aranorm[ml]"
```

---

## أخطاء وقت التشغيل

### `InvalidTextError: expected str, got <class 'NoneType'>`

مرّرت `None` بدلاً من سلسلة نصية. تحقق من مُدخلاتك:

```python
text = text or ""  # replace None with empty string
result = pipeline.process(text)
```

### `ConfigurationError: stop_words_config.scope='dialect_aware' requires dialects`

عند استخدام النطاق (scope) `dialect_aware` يجب عليك تحديد رموز اللهجات:

```python
StopWordsConfig(
    scope="dialect_aware",
    dialects=frozenset({"EGY", "GLF"}),
)
```

### `ConfigurationError: scope='custom' requires custom_stop_words`

قدّم كلمة وقف (stop word) مخصصة واحدة على الأقل:

```python
StopWordsConfig(
    scope="custom",
    custom_stop_words=frozenset({"كلمة"}),
)
```

### `DataLoadError: cannot open dialect_mappings.json`

ملفات بيانات الحزمة مفقودة. قد يحدث هذا إذا ثبّتَّ الحزمة من المصدر دون تشغيل `pip install -e .`:

```bash
pip install -e .
# or
python setup.py develop
```

---

## نتائج غير صحيحة

### تطبيع الألف لا يعمل

تأكد من ضبط `normalize_alef=True` (وهو الافتراضي في الإعدادين المسبقين `standard` و`deep`):

```python
config = PipelineConfig(normalize_alef=True)
```

### كلمات الوقف لا تُزال

1. تحقق من أن `stop_words_config` مضبوطة في الإعدادات:
   ```python
   config = PipelineConfig(stop_words_config=StopWordsConfig(mode="remove"))
   ```
2. تحقق من أن الكلمة موجودة فعلاً في السجل (registry):
   ```python
   from aranorm.core.stop_words_registry import StopWordsRegistry
   registry = StopWordsRegistry()
   print("في" in registry.get_words("universal"))
   ```

### اللهجة المكتشفة خاطئة

يعتمد المعرِّف الاستدلالي (heuristic) على علامات على مستوى الكلمة. النصوص القصيرة الخالية من علامات اللهجات تعود افتراضياً إلى الفصحى الحديثة (MSA). استخدم CAMeL Tools للحصول على دقة أعلى على النصوص القصيرة:

```bash
pip install "aranorm[camel]"
```

```python
from aranorm.stages.dialect_id import DialectIdentifier
identifier = DialectIdentifier(use_camel_tools=True)
result = identifier.identify("شلون")
```

---

## مشكلات الأداء

### المعالجة بطيئة للدفعات الكبيرة

استخدم `n_workers > 1`:

```python
results = pipeline.process_batch(texts, n_workers=4)
```

### استهلاك الذاكرة مرتفع

استخدم `NormalizationCache` فقط إذا كانت لديك نصوص **مكررة** كثيرة؛ فهو يهدر الذاكرة مع النصوص الفريدة:

```python
from aranorm.utils.cache import NormalizationCache
cache = NormalizationCache(pipeline, maxsize=1000)  # limit cache size
```

---

## مشكلات البناء / الحزمة

### فشل `twine check dist/*`

تأكد من أن `README.md` يستخدم RST أو Markdown صالحاً:

```bash
python -m build
twine check dist/*
```

### ملفات البيانات مفقودة في الحزمة العجلة (wheel)

تأكد من أن `pyproject.toml` يتضمن إعداد `package-data` الصحيح:

```toml
[tool.setuptools.package-data]
aranorm = ["data/*.json", "data/stopwords/*.txt", "data/stopwords/domains/*.txt", "py.typed"]
```

---

## الحصول على المساعدة

- ابحث في [المشكلات الموجودة](https://github.com/Alqudimi/AraNorm/issues)
- افتح [مشكلة جديدة](https://github.com/Alqudimi/AraNorm/issues/new/choose)
- راجع [الأسئلة الشائعة (FAQ)](faq.md)
