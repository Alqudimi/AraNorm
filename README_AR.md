<div dir="rtl">

# AraNorm

[![CI](https://github.com/Alqudimi/AraNorm/actions/workflows/quality.yml/badge.svg)](https://github.com/Alqudimi/AraNorm/actions/workflows/quality.yml)
[![PyPI](https://img.shields.io/pypi/v/aranorm)](https://pypi.org/project/aranorm/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://github.com/Alqudimi/AraNorm/blob/main/LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/downloads/)

**تطبيع نصوص عربية بجودة إنتاجية: فصحى ولهجات وعربيزي و100+ محللاً وواجهة سطر من 90 أمراً**

Production-grade Arabic text normalization: MSA, dialects, Arabizi, 90+ analyzers & a 90-command CLI

> بناء وصيانة [Abdulaziz Mohammed Alqudimi](https://github.com/Alqudimi) — Alqudimi Technology · [صفحة PyPI](https://pypi.org/project/aranorm/)

---

## جدول المحتويات

- [نظرة عامة](#نظرة-عامة)
- [الميزات الرئيسية](#الميزات-الرئيسية)
- [كيف يعمل](#كيف-يعمل)
- [البدء السريع](#البدء-السريع)
- [بنية المشروع](#بنية-المشروع)
- [التوثيق](#التوثيق)
- [المساهمة](#المساهمة)
- [الأمان](#الأمان)
- [الترخيص](#الترخيص)
- [الدعم](#الدعم)

## نظرة عامة

**AraNorm** مكتبة بايثون بجودة إنتاجية لتوحيد النصوص العربية وتحليلها — صفر تبعيات إلزامية في وقت التشغيل، ومدعومة بـ 4,578 اختباراً ناجحاً، ومنشورة على [PyPI](https://pypi.org/project/aranorm/).

**AraNorm** أحد مشاريع مجموعة [Alqudimi](https://github.com/Alqudimi?tab=repositories) — ذكاء اصطناعي، معالجة لغة عربية، أدوات مطورين. هذا المستودع مكتبة (library) في مجال **arabic-nlp**.

**التقنيات المستخدمة:** Python 3.9 – 3.13 · PyPI · صفر تبعيات إلزامية

## الميزات الرئيسية

- **41 معالجاً** للتطبيع: تشكيل، تطويل، همزات، أرقام عربية/هندية، ترقيم وترميز يونيكود، عربيزي، كلمات وقف
- **100+ محللاً**: مشاعر، عواطف، لهجات، قراءة، جودة، كلمات مفتاحية، كيانات، مواضيع، جناس وسجع وتورية، طباق، إحالة، وترميز للتحليلات
- **تحويل العربيزي** (2alb → قلب) وتحديد اللهجة (EGY/GLF/LEV/IRQ/NOR/TUN/YEM/MSA) والتحويل إلى CODA أو فصحى
- **الإشتقاق والتجذيع**: وحدتا `lemmatization` و`stemming` مع ظهورات مدمجة وظرفية (Alma، CAMeL Tools، Farasa، Tashaphyne، ARLSTem)
- **أسطح المجموعات النصية بنداء واحد**: 23 سطحاً تقريرياً من عائلة `corpus_*` للمواضيع والمشاعر والعواطف والكيانات والقراءة واللهجات والأسلوب والكلمات المفتاحية والتعقيد والجودة والتلخيص والإملاء والحشو والمفردات الدخيلة والاشتقاق والتعابير الثابتة والتواريخ والبلاغة والتكميم العددي والضمائر المتصلة والإيقاع (أضيف `corpus_numbers()` في 1.69.0 و`corpus_pronouns()` في 1.70.0 و`corpus_rhythm()` في 1.71.0) — كل سطح يجمع تقرير المجموعة بنداء واحد فوق محرّكه الدقيق مع الصفر انحراف وفرز حتمي وتوصيات
- **واجهة سطر من 90 أمراً** + خادم HTTP مدمج (`aranorm serve`)
- **الإيقاع للمجموعات بنداء واحد (منذ 1.71.0)**: `corpus_rhythm(texts)` يجيب «أي المستندات إيقاعي الصوت وأيها ساكن، وأي قوافي السجع تهيمن على المجموع، وأين تبدأ مراجعة الكاديِنس؟» في نداء واحد فوق محرّك `analyze_rhythm` بلا انحراف عن `rhythm()` — والقيم الحقيقية في [docs/ar/corpus_rhythm.md](docs/ar/corpus_rhythm.md)
- **الاقتباسات للمجموعات بنداء واحد (منذ 1.72.0)**: `corpus_quotations(texts)` يجيب «أي المستندات ثقيل الاقتباس وأيها ساكن، وأي علامات الاقتباس وأي المقاطع المقتبَسة تهيمن على المجموع، وأين تبدأ مراجعة الحوار والمصادر؟» بنداء واحد فوق محرّك `analyze_quotations` نفسه خلف `quotation()` (صفر انحراف: النسبة والوسم وعدّادات العلامات ودليل البيئات `span_texts` والقفل الناقص وعدّ الكلمات تنقل كلها؛ وجدول المسافات الموفَّق بالإزاحات يبقى على السطح المفرد)، مع `total_spans` فوق `docs_with_quotes`، وتدقيق الأقفال الناقصة، ومتوسط النسبة ومداها، و`label_distribution`، و`dominant_conventions`، و`dominant_quotes` للاقتباسات المعاد تدويرها، ونقطتا فرز `most_quoted`/`least_quoted`، وعدّ `quoted_docs` على بوابة وسم المحرّك، والانقسام الصادق ذوي الدليل/بلا دليل، وأمر CLI جديد `aranorm quotreport -f FILE [--json]`
- **4,578 اختباراً ناجحاً** · مصفوفة CI على بايثون 3.9 حتى 3.13 · ترخيص MIT

## كيف يعمل

خط معالجة قابل للتركيب: النص الخام يمر بمراحل مرتبة (يونيكود ← إملاء ← لهجات/عربيزي ← كلمات وقف)، وكل معالج مستقل وقابل للاختبار، والمحللات تعمل فوق الناتج الموحَّد. الواجهة البرمجية والسطرية والخادم كلها تبنى على نفس خط المعالجة.

```python
from aranorm import normalize

normalize("أَهلاً بكم ٢٠٢٥!!  https://example.com")
# 'اهلا بكم 2025!!'
```

وعند الحاجة إلى الصورة الكاملة (اللهجة، الخطوات، كلمات الوقف): `normalize_detailed(text)` تُعيد كائن النتيجة الكامل، و`ArabicNormalizationPipeline` يبقى لمقاييس الدفعات والبث والخُطّاف.

```python
from aranorm import ArabicNormalizationPipeline

pipeline = ArabicNormalizationPipeline.from_preset("standard")
result = pipeline.process("أَهلاً بكم ٢٠٢٥!!  https://example.com")
print(result.normalized_text)  # 'اهلا بكم 2025!!'
```

(المخرج أعلاه ناتج تنفيذ فعلي على الإصدار 1.66.0.)

## البدء السريع

### المتطلبات

- بايثون **3.9 أو أحدث** (مُختبر حتى 3.13)
- أداة pip (تأتي مع بايثون)

### التثبيت

```bash
pip install aranorm
```

### الاستخدام

```bash
# الطباعة الإصدار — أمر فرعي، وليس خيار --version
aranorm version

# تطبيع نص
echo "أَهلاً بكم" | aranorm normalize --preset standard

# إشتقاق (lemma)
aranorm lemmatize "المدارس يكتبون"

# تجذيع
aranorm stem "والمدارس"

# تحديد اللهجة
aranorm dialect "إزيك عامل إيه يا معلم"

# كشف الجناس والسجع
aranorm wordplay "العلم يبني صاحبه، والعمل يرفع صاحبه"

# تشغيل خادم HTTP
aranorm serve --port 8765
```

المرجع الكامل للأوامر الثلاثة والثمانين: [docs/cli.md](docs/cli.md).

## بنية المشروع

| المسار | الغرض |
|---|---|
| `src/aranorm/` | المكتبة: خط المعالجة، المعالجات، المحللات، الإشتقاق والتجذيع، الخادم |
| `tests/` | 4,578 اختباراً ناجحاً |
| `docs/` | التوثيق الكامل ثنائي اللغة (78 دليلاً إنجليزياً عميقاً + 6 مبتدئة + 84 عربياً بمرآة 1:1) |
| `llms.txt` / `llms-full.txt` | فهرس ونص كامل مخصصان لأدوات الذكاء الاصطناعي |

## التوثيق

**مجموعة البدء السريع** (مختصرة، ثنائية اللغة):

| المستند | اللغة | الغرض |
|---|---|---|
| [README_AR.md](README_AR.md) | العربية | هذا الملف — نظرة عامة بالعربية |
| [README.md](README.md) | English | نظرة عامة بالإنجليزية |
| [docs/GUIDE.md](docs/GUIDE.md) | English | الدليل الكامل خطوة بخطوة |
| [docs/GUIDE_AR.md](docs/GUIDE_AR.md) | العربية | الدليل الكامل بالعربية |
| [docs/FAQ.md](docs/FAQ.md) | عربي + English | الأسئلة الشائعة |
| [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | عربي + English | حل المشاكل الشائعة |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | English | تصميم النظام |
| [docs/SETUP.md](docs/SETUP.md) | English | التهيئة التفصيلية |
| [docs/API.md](docs/API.md) | English | خلاصة الواجهات البرمجية |

**الأدلة العميقة الكاملة** (المرجع الأساسي، بالإنجليزية والعربية معاً في `docs/` و`docs/ar/`):

| الدليل | الغرض |
|---|---|
| [docs/getting-started.md](docs/getting-started.md) | البدء التفصيلي |
| [docs/api.md](docs/api.md) | المرجع البرمجي الكامل (383 تصديراً + 268 اسماً في analysis) |
| [docs/cli.md](docs/cli.md) | مرجع 90 أمراً بكل الخيارات |
| [docs/processors-reference.md](docs/processors-reference.md) | مرجع 43 فئة معالج |
| [docs/analysis.md](docs/analysis.md) | دليل أدوات التحليل (42 محركاً + 46 دالة فورية) |
| [docs/one-shots.md](docs/one-shots.md) | المرجع السريع لدوال `analyze_*` الـ 33 بمخرجات متحقَّق منها |
| [docs/lemmatization-stemming.md](docs/lemmatization-stemming.md) | الإشتقاق والتجذيع |
| [docs/server.md](docs/server.md) | خادم HTTP |
| [docs/index.md](docs/index.md) | فهرس كل الأدلة (78 دليلاً عميقاً + 6 أدلة بدء + نظيرها العربي) |

## المساهمة

المساهمات مرحب بها! اقرأ [CONTRIBUTING.md](CONTRIBUTING.md) لمعرفة سير العمل والمعايير. نُقدّر بشكل خاص مساهمات التوثيق بالعربية والإنجليزية معاً.

1. اعمل Fork للمستودع
2. أنشئ فرعاً (`git checkout -b feature/amazing`)
3. ارفع تغييراتك (`git commit -m "إضافة: ميزة رائعة"`)
4. ادفع الفرع (`git push origin feature/amazing`)
5. افتح Pull Request

## الأمان

وجدت مشكلة أمنية؟ اقرأ [SECURITY.md](SECURITY.md) — أبلغ عنها بشكل خاص فقط، وليس عبر المشاكل العامة.

## الترخيص

مرخص بموجب **رخصة MIT** — راجع [LICENSE](LICENSE) للنص الكامل.

## الدعم

- 📖 راجع [التوثيق](#التوثيق) و[الأسئلة الشائعة](docs/FAQ.md) أولاً
- 🐛 [افتح مشكلة](../../issues/new/choose) للأخطاء أو طلبات الميزات
- 📧 راسل المشرف: abodx1234freey@gmail.com
- ⭐ امنح المستودع نجمة إذا ساعدك

---

صُنع بواسطة [Abdulaziz Mohammed Alqudimi](https://github.com/Alqudimi) · [Alqudimi Technology](https://github.com/Alqudimi)

</div>
