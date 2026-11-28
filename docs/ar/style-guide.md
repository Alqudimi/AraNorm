# دليل الأسلوب

> **النسخة الإنجليزية:** [Style Guide](../style-guide.md)

يحدد هذا المستند أسلوب البرمجة (coding style) لمكتبة AraNorm. وهو يكمّل PEP 8 وPEP 257 وPEP 484.

---

## التنسيق

- **طول السطر**: 120 حرفاً (مضبوط في `pyproject.toml`)
- **المُنسِّق (formatter)**: [black](https://github.com/psf/black) — شغّل `make format` قبل الالتزام (commit)
- **مرتِّب الاستيرادات**: [isort](https://pycqa.github.io/isort/) مع `profile = "black"`
- **الترميز**: UTF-8 في كل مكان؛ صادرات CSV تستخدم UTF-8-BOM (`utf-8-sig`) للتوافق مع Excel

---

## تلميحات الأنواع

يجب أن تحمل جميع الدوال العمومية والوسائل وسمات الأصناف تلميحات الأنواع (type hints) **إلزاماً**.

```python
# ✅ Correct
def normalize(self, text: str, max_length: Optional[int] = None) -> str:
    ...

# ❌ Missing annotations
def normalize(self, text, max_length=None):
    ...
```

استخدم `from __future__ import annotations` أعلى كل ملف مصدري لدعم المراجع الأمامية (forward references).

استخدم `Optional[X]` (وليس `X | None`) للتوافق مع بايثون 3.9.

---

## سلاسل التوثيق

استخدم سلاسل توثيق (docstring) بأسلوب **Google** لجميع الدوال والأصناف والوحدات العمومية.

```python
def process(self, text: str) -> str:
    """Normalize Arabic text.

    Applies all configured processors in sequence.

    Parameters
    ----------
    text:
        Input Arabic string. Must be a non-empty string.

    Returns
    -------
    str
        Normalized text.

    Raises
    ------
    InvalidTextError
        When *text* is not a string.

    Example
    -------
    >>> processor.process("أحمـد")
    'احمد'
    """
```

> **ملاحظة**: تستخدم AraNorm ترويسات أقسام بأسلوب NumPy (شرطات) لتحسين المقروئية في سلاسل التوثيق الطويلة.

- كل **صنف عمومي** يحتاج إلى سلسلة توثيق على مستوى الوحدة.
- كل **وسيلة عمومية** تحتاج إلى سلسلة توثيق تتضمن `Example` واحداً على الأقل.
- الوسائل الخاصة (`_name`) تحتاج فقط إلى سلسلة توثيق موجزة من سطر واحد.

---

## قواعد التسمية

| الكيان | القاعدة | مثال |
|--------|-----------|---------|
| الوحدة | `snake_case` | `alef_processor.py` |
| الصنف | `PascalCase` | `ALEFProcessor` |
| الدالة / الوسيلة | `snake_case` | `normalize_alef()` |
| الثابت | `UPPER_SNAKE` | `_ALEF_VARIANTS` |
| الخاص | `_leading_underscore` | `_build_processors()` |
| متغير النوع | `PascalCase` | `T` |

---

## قواعد المُعالِجات

- يجب على كل مُعالِج (processor) تعريف سمة صنف `name: str`.
- ينبغي أن ترث المُعالِجات من `TextProcessor` (الذي يوفر الكود النمطي (boilerplate) الخاص بـ `_record()`) أو أن تطبّق `Processor` مباشرة.
- يجب أن تكون المُعالِجات **عديمة الحالة (stateless)** بالنسبة للنص قيد المعالجة — أي حالة (تعبيرات نمطية مُجمَّعة، بيانات محمَّلة) يجب أن تكون في `__init__` أو في ثوابت على مستوى الوحدة.
- يجب أن تكون المُعالِجات **آمنة للخيوط (thread-safe)**.

---

## معالجة الأخطاء

- ارفع استثناءات (exceptions) خاصة بالنطاق من `aranorm.exceptions`، وليس `Exception` الخام أبداً.
- استخدم `raise XxxError("message") from original_exc` للحفاظ على سلاسل الاستثناءات.
- التقط فقط الاستثناءات التي يمكنك التعامل معها بجدوى؛ ودع البقية تنتشر.
- لا تبتلع الاستثناءات بصمت — سجّلها عبر `LOGGER.warning(...)` على الأقل.

---

## الاستيرادات

الترتيب (تفرضه أداة isort):
1. المكتبة القياسية
2. مكتبات الأطراف الخارجية
3. الاستيرادات المحلية (`from aranorm.xxx import ...`)

استخدم حواجز `TYPE_CHECKING` للاستيرادات التي لا تلزم إلا وقت فحص الأنواع:

```python
from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from aranorm.core.pipeline import NormalizationResult
```

---

## ملفات البيانات

- يجب أن تستخدم ملفات بيانات JSON ترميز UTF-8 ومسافة بادئة بمقدار مسافتين.
- قوائم كلمات الوقف (`.txt`) يجب أن تكون كلمة واحدة في كل سطر، بترميز UTF-8، دون BOM.
- يجب أن يتم تحميل البيانات باستخدام `pathlib.Path` (وليس `os.path`).
- يجب لف جميع عمليات تحميل البيانات في `try/except` يرفع `DataLoadError`.
