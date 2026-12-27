# التكميم العددي للمجموعة النصية في استدعاء واحد — `corpus_numbers()`

> **منذ 1.69.0.** استدعاء واحد يجيب عن سؤال التكميم الذي يطرحه كل تحرير إخباري وكل مكتب بيانات وكل خط تدقيق حقائق عن أي مجموعة عربية واردة: **أي المستندات مسندة بالأرقام وأيها يُقرأ غامضاً بلا أرقام، وكم يحمل المجموع من ملمس عددي إجمالاً، وأي أنظمة الترقيم وأي فئات عددية يميل إليها، وأي التعبيرات العددية تهيمن؟**

يعيد السطح استخدام المستخرج الحتمي نفسه الذي عرّفته واجهة الأرقام دائماً — `NumericAnalyzer` بكشفه للرقم الغربي والعربي-الهندي والمكتوب والنسبي والعملة والزمن والترتيبي — بلا **انحراف (zero drift)**: الأحكام لكل مستند داخل التقرير متطابقة حقلاً بحقل مع `numbers(t)` / `analyze_numeric(t)` (السطح موجه بالمواضع لا بالنصوص، لكن `NumericResult` لا يحمل نصاً معاداً أصلاً — كل حقوله قياسات، فانتقل السطح كاملاً: الامتدادات العددية الموفَّقة بالإزاحات `text[span.start:span.end] == span.text`، والعدّادات لكل فئة، وإشارة `digit_system_mix`، والكثافة `numeric_density` لكل مستند، و`word_count`). وفوق هذا الدليل يضيف السطح تجميعات المجموعة التي لم تحسبها الواجهة المفردة قط في تقرير واحد: الإجمالي المجموعاتي `total_numbers` فوق `docs_with_numbers`، والمتوسط `mean_number_count` مع مداه population فوق ذوي الدليل، والكثافة المجموعاتية المرجّحة بالطول `corpus_numeric_density` فوق `total_words`، والتوزيع المجمّع `category_distribution` بترتيب العدّ تنازلياً والتعادل المعجمي، وجدول التعبيرات المهيمنة `dominant_numbers` بترتيب الحدوث على مستوى المجموعة، ونقطتا الفرز الأكثر تكميماً / الأقل تكميماً بقاعدة الفهرس الأسبق، والانقسام الصادق بين ذوي الدليل وغير ذويه — البوابة أصلية للمحرّك: يعطي المستخرج قيمه الصفرية الافتراضية للمستندات الفارغة (الفارغة أو المسافات فقط)، فتُغطّى بـ`unevidenced` بينما كل مستند غير فارغ **يُقاس** فعلاً — وصفر `number_count` قراءة صفرية حقيقية (مستند غامض بلا أرقام) لا قيمة افتراضية — وتوصيات توجيه حتمية.

كل شيء **قواعدي وحتمي بالكامل**: لا نماذج، لا شبكة، لا عشوائية. المستندات تحفظ ترتيب الإدخال والمجموعة نفسها تنتج JSON متطابقاً بايت-ببايت في كل عملية.

عقد التحقق: `str` مفردة مرفوضة (مرّر قائمة بعنصر واحد) والعناصر غير النصية ترفع `InvalidTextError` — مطابق لعقود `batch()` و`dedupe()` و`search()` و`cluster()` و`corpus_topics()` و`timeline()` و`corpus_sentiment()` و`corpus_emotions()` و`corpus_entities()` و`corpus_readability()` و`corpus_dialects()` و`corpus_style()` و`corpus_keywords()` و`corpus_complexity()` و`corpus_quality()` و`corpus_summarize()` و`corpus_spelling()` و`corpus_fillers()` و`corpus_loanwords()` و`corpus_roots()` و`corpus_idioms()` و`corpus_dates()` و`corpus_figurative()`. المجموعة الفارغة صالحة وتعيد تقريراً فارغاً (`texts_count == 0` و`most_quantified is None` و`summary() == "Empty corpus."`).

## المحتويات

- [1. لماذا سطح أرقام للمجموعة](#1-لماذا-سطح-أرقام-للمجموعة)
- [2. البدء السريع](#2-البدء-السريع)
- [3. قراءة التقرير](#3-قراءة-التقرير)
- [4. عدم الانحراف عن واجهة الأرقام](#4-عدم-الانحراف-عن-واجهة-الأرقام)
- [5. الفئات وقواعد التعادل وقاعدة الصدق](#5-الفئات-وقواعد-التعادل-وقاعدة-الصدق)
- [6. إصلاح صدق الامتدادات الرقمية في 1.69.0](#6-إصلاح-صدق-الامتدادات-الرقمية-في-1690)
- [7. corpus_numbers() مقابل numbers() مقابل corpus_dates() مقابل corpus_quality()](#7-corpus_numbers-مقابل-numbers-مقابل-corpus_dates-مقابل-corpus_quality)
- [8. التحقق والمدخلات الفارغة](#8-التحقق-والمدخلات-الفارغة)
- [9. تسلسل JSON](#9-تسلسل-json)
- [10. جلسة CLI](#10-جلسة-cli)
- [11. وصفات](#11-وصفات)
- [12. ملاحظات لوكلاء الذكاء الاصطناعي](#12-ملاحظات-لوكلاء-الذكاء-الاصطناعي)
- [13. أسئلة شائعة](#13-أسئلة-شائعة)

## 1. لماذا سطح أرقام للمجموعة

أداة الإشارات الملموسة (`numbers()` / `analyze_numeric()`) تجيب عن سؤال واحد لكل **نص مفرد**: *ما التعبيرات العددية في هذا النص؟* — تقرير حتمي بالامتدادات الموفَّقة بالإزاحات عبر سبع فئات (غربي، عربي-هندي، مكتوب، نسبي، عملة، زمن، ترتيبي). وهي لم تحسب قط شيئاً عن **المجموعة**. ومع ذلك يحتاج كل تحرير إخباري وكل مكتب بيانات وكل خط تدقيق حقائق الجواب على مستوى المجموعة في تقرير واحد حتمي:

- ما حكم كل مستند العددي بترتيب الإدخال (`documents` — صفر انحراف عن `numbers(t)`)؟
- ما الحمل العددي للمجموعة كلها (`total_numbers` فوق `docs_with_numbers`)؟
- ما الكثافة المرجّحة بالطول (`corpus_numeric_density` — إجمالي الأرقام فوق إجمالي الكلمات)؟
- ما مزيج الفئات (`category_distribution` — western_digits | arabic_indic_digits | written | percentage | currency | time_expression | ordinal بترتيب العدّ تنازلياً والتعادل المعجمي)؟
- أي التعبيرات تهيمن (`dominant_numbers` — جدول `text`/`occurrences` بترتيب الحدوث والسقف `NUMBERS_REPORT_LIMIT == 10`)؟
- أي المستندات الأكثر تكميماً وأيها الأقل (نقطتا الفرز `most_quantified`/`least_quantified` بقاعدة الفهرس الأسبق)؟
- أي المستندات لا تحمل **أي دليل عددي** (الانقسام الصادق — فارغ أو مسافات فقط، وكلها تحت بوابة المحرّك)؟

`corpus_numbers(texts)` تحسب الطبقات كلها في استدعاء واحد — أحكام لكل مستند، الحمل العددي، المزيج، التعبيرات المهيمنة، الكثافة، نقطتا الفرز، الانقسام الصادق، وقائمة توصيات توجيه حتمية — بلا نماذج ولا شبكة ولا عشوائية.

## 2. البدء السريع

```python
from aranorm import corpus_numbers

texts = [
    "في عام 2023 بلغ عدد السكان 10 ملايين بنسبة 25%.",
    "العلم نور والعمل ثمرة النجاح.",
    "بلغت الميزانية ٢٥٠ ألف ريال في ٢٠٢٤.",
]

report = corpus_numbers(texts)               # استدعاء واحد فوق المجموعة كلها
report.texts_count                           # 3
(report.evidenced, report.unevidenced)       # (3, 0)
report.total_numbers                         # 7 أرقام معدودة عبر المجموعة
report.docs_with_numbers                     # 2 مستند يحملها
report.mean_number_count                     # 2.3333 — المتوسط فوق المستندات ذات الدليل
report.number_count_std                      # 2.0548 — المدى population فوق المستندات نفسها
report.total_words                           # 17 — الكلمات العربية فوق ذوي الدليل
report.corpus_numeric_density                # 0.4118 — 7 أرقام / 17 كلمة
report.category_distribution                 # {'western_digits': 3, 'arabic_indic_digits': 2, 'written': 2, 'currency': 1, 'percentage': 1}
report.dominant_numbers                      # [{'text': '10', 'occurrences': 1}, {'text': '2023', 'occurrences': 1}, ...]
report.most_quantified                       # 0 — أعلى عدّ أرقام (التعادل للفهرس الأسبق)
report.least_quantified                      # 1 — أدنى عدّ أرقام (التعادل للفهرس الأسبق)
report.documents[0].number_count             # 5
report.documents[0].headline()               # '2023'
report.documents[1].quantified()             # False — المثل يُقاس فعلاً وصفره قراءة حقيقية
```

كل قيمة أعلاه نُفِّذت على المحرّك الحقيقي قبل تدوينها هنا.

## 3. قراءة التقرير

- `documents` — حكم `NumberDoc` واحد لكل مستند **بترتيب الإدخال**، يحمل سطح قياس `numbers(t)` نفسه: `spans` (الامتدادات العددية الموفَّقة بالإزاحات — `text` و`category` و`start` و`end`)، و`number_count` (بسط الكثافة الأصلي للمحرّك: `western_count + arabic_indic_count + written_count`)، و`western_count`، و`arabic_indic_count`، و`written_count`، و`percentage_count`، و`currency_count`، و`time_count`، و`ordinal_count`، و`digit_system_mix`، و`numeric_density`، و`word_count` — مع مساعد `headline()` (الشكل الخام لأول امتداد لعروض CLI)، و`quantified()` (صحيح حين يحمل المستند رقماً معدوداً واحداً على الأقل) و`to_dict()`.
- `evidenced` / `unevidenced` — الانقسام الصادق (انظر القسم 5).
- `total_numbers` — مجموع `number_count` فوق المستندات ذات الدليل.
- `docs_with_numbers` — المستندات ذات الدليل الحاملة لرقم معدود واحد على الأقل.
- `mean_number_count` / `number_count_std` — متوسط وانحراف **population** فوق المستندات **ذات الدليل**؛ غير ذوي الدليل مستبعدون (أصفارهم قيم المحرّك الافتراضية للمدخلات الفارغة لا قياسات). المجموعة غير ذات الدليل كلها تعطي `0.0`.
- `total_words` — مجموع `word_count` فوق المستندات ذات الدليل.
- `corpus_numeric_density` — `total_numbers / total_words`؛ نظير الكثافة الفردية `numeric_density` المرجّح بالطول.
- `category_distribution` — العدّادات المجمّعة لكل فئة (`western_digits` / `arabic_indic_digits` / `written` / `percentage` / `currency` / `time_expression` / `ordinal`) بترتيب العدّ تنازلياً والتعادل المعجمي؛ الأصفار مُسقَطة؛ فارغة حين لا مستند يحمل رقماً. الفئة `written` هي عدّ كلمات الأرقام المكتوبة (يعدّها المحرّك دون إصدار امتدادات بإزاحات)؛ كل مفتاح آخر فئة موفَّقة بالإزاحات باسم المحرّك الدقيق.
- `dominant_numbers` — التعبيرات العددية **الموفَّقة بالإزاحات** المتميزة المجمّعة عبر المجموعة، كل عنصر `{"text": ..., "occurrences": ...}` بترتيب الحدوث تنازلياً والتعادل للنص المعجمي الأسبق والسقف `NUMBERS_REPORT_LIMIT == 10`. كلمات الأرقام المكتوبة تحمل عدّاً بلا امتداد فتظهر في `category_distribution` فقط.
- `most_quantified` / `least_quantified` — فهرسا أعلى/أدنى `number_count` بين ذوي الدليل؛ التعادل للفهرس **الأسبق**؛ و`None` حين لا مستند ذا دليل.
- `recommendations` — خطوات تالية حتمية قابلة للتنفيذ.
- `summary()` — حكم سطر واحد؛ و`to_dict()`/`to_json()` للتسلسل.

## 4. عدم الانحراف عن واجهة الأرقام

يشغّل محرّك المجموعة **المستخرج الافتراضي الدقيق نفسه** خلف `numbers()` العلنية، وكل حقل منقول لكل مستند متطابق حقلاً بحقل مع `numbers(t)`:

```python
from aranorm import corpus_numbers, numbers

text = "في عام 2023 بلغ عدد السكان 10 ملايين بنسبة 25%."
single = numbers(text).to_dict()
doc = corpus_numbers([text]).documents[0].to_dict()
assert doc["western_count"] == single["western_count"] == 3
assert doc["written_count"] == single["written_count"] == 2
assert doc["percentage_count"] == single["percentage_count"] == 1
assert doc["word_count"] == single["word_count"] == 7
```

و`NumericResult` لا يحمل نصاً معاداً، فانتقل سطح القياس كاملاً إلى التقرير — والامتدادات العددية موفَّقة بالإزاحات: `text[span.start:span.end] == span.text` لكل امتداد منقول (الامتداد `2023` امتداد واحد بالإزاحتين 7–11 في الجملة أعلاه).

## 5. الفئات وقواعد التعادل وقاعدة الصدق

**البوابة أصلية للمحرّك.** يعطي المستخرج قيمه الصفرية الافتراضية للمستندات الفارغة — الفارغة أو المسافات فقط (`""` و`"   "`). المستند الفارغ يُغطّى بـ`unevidenced`: أصفاره قيم المحرّك الافتراضية للمدخلات الفارغة **لا قياس**. وكل مستند غير فارغ **يُقاس** فعلاً — وصفر `number_count` قراءة صفرية حقيقية (مستند غامض بلا أرقام). والمستندات الحاملة للترقيم فقط تُقاس أيضاً (لا كلمات عربية فيها فتبقى كثافتها `0.0`، لكنها تُعدّ حاملة دليل).

**الفئات.** يكشف المحرّك سبع فئات والتقرير يجمعها كلها:

| الفئة | ما الذي يشعلها | موفَّقة بالإزاحات؟ |
| --- | --- | --- |
| `western_digits` | `2023` و`1,234.56` | نعم |
| `arabic_indic_digits` | `٢٥٠` و`١٬٢٣٤` | نعم |
| `written` | `ملايين` و`ألف` | عدّ فقط |
| `percentage` | `25%` و`٢٥٪` | نعم |
| `currency` | `٢٥٠ ألف ريال` | نعم |
| `time_expression` | `الساعة ٣:٣٠` و`اليوم` | نعم |
| `ordinal` | `الأول` و`العشرون` | نعم |

دلالات التراكب الخاصة بالمحرّك محفوظة كما هي: `25%` يشعل امتداد `western_digits` (`25`) وامتداد `percentage` (`25%`) بالإزاحتين نفسهما — وعدّادات كل مستند تبقى متطابقة حقلاً بحقل مع `numbers(t)` بحكم البناء.

**قاعدة التعادل.** مسح الفرز يمشي بترتيب الإدخال ولا يستبدل الأفضل الجاري إلا على قيمة أفضل بشكل صارم — فتساوي الأعداد يحفظ **الفهرس الأسبق** لكلا `most_quantified` و`least_quantified` (المجموعة ذات الأصفار كلها تجعل النقطتين تتطابقان).

**التوصيات** (كلها حتمية):

- لا مستندات ذات دليل → تحقق بـ`numbers()` فرادى؛
- بعض المستندات غير ذات الدليل → راجعها فرادى بـ`numbers()`؛
- المستند الحامل **3+ أرقام معدودة** (`HEAVY_NUMBER_DOC_THRESHOLD`) يُوجَّه إلى مراجعة التدقيق والبيانات — امتداداته تحمل الإزاحات؛
- المستندات **الممزجة للرقم الغربي والعربي-الهندي** تُوجَّه إلى تمريرة توحيد أنظمة الترقيم قبل النشر؛
- الفئة المهيمنة على المجموعة تُسمّى — وجّه التدقيق العددي إليها أولاً؛
- المجموعة **الخالية من الأرقام** تأخذ ملاحظة تأكيد («أبقِ `numbers()` في الخط لدفاتر الاستقبال القادمة»)؛
- تعبير موفَّق بالإزاحات يظهر **مرتين فأكثر** عبر المجموعة يُوجَّه إلى قرار سياسة تحريرية للرقم الثابت؛
- المجموعة عند **كثافة ≤ 0.02** (`CLEAN_CORPUS_THRESHOLD`) مع رقم واحد على الأقل تأخذ تحذير كفاية البيانات — إن كان المكتب يتوقع تقارير مسندة بالبيانات فراجع مسار الأدلة بـ`numbers()` لكل مستند.

## 6. إصلاح صدق الامتدادات الرقمية في 1.69.0

يأتي `corpus_numbers()` معه إصلاح دقة في المحرّك: كان مستخرج الرقم الغربي يقسّم كل سلسلة أرقام أطول من ثلاثة أرقام إلى كتل من ثلاثة (`2023` → `202` + `3`، و`123456` → `123` + `456`)، فيفسد الإزاحات ويضخّم `western_count` ويشوّه `numeric_density`. النمط المصلَح يصدر **امتداداً واحداً لكل سلسلة**:

```python
from aranorm import numbers

numbers("عام 2023 انتهى").western_count        # 1 — كانت 2 قبل 1.69.0
numbers("الرقم 123456").western_count          # 1 — كانت 2 قبل 1.69.0
[(s.text, s.start, s.end) for s in numbers("الأرقام 1234 و 5678").spans]
# [('1234', 8, 12), ('5678', 15, 19)] — سلسلتان وامتدادان
[(s.text, s.start, s.end) for s in numbers("السعر 1,234.56 ريال").spans if s.category == "western_digits"]
# [('1,234.56', 6, 14, ...)] — التجميع والعشريات بلا تغيير
[(s.text, s.start, s.end) for s in numbers("الرقم ١٢٣٤٥٦").spans]
# [('١٢٣٤٥٦', 6, 12, ...)] — السلاسل العربية-الهندية كانت دائماً كاملة
```

الأشكال المجمّعة (`1,234`) والعشرية (`3.5`) ومركّباتها (`1,234.56`) بلا تغيير؛ والسلاسل العربية-الهندية لم تُقسَّم قط وتبقى بلا مساس. وواجهة `numbers()` ومحور `numeric` في `analyze_profile()` وأمر CLI `numeric` و`corpus_numbers()` كلها تقرأ المحرّك المصلَح نفسه.

## 7. corpus_numbers() مقابل numbers() مقابل corpus_dates() مقابل corpus_quality()

| السطح | السؤال | النطاق |
| --- | --- | --- |
| `numbers(text)` | التعبيرات العددية لنص واحد بالإزاحات | نص مفرد |
| `corpus_numbers(texts)` | أي المستندات مكمَّمة، مزيج الفئات، التعبيرات المهيمنة، الكثافة المجموعاتية | المجموعة |
| `corpus_dates(texts)` | أي المستندات محمّلة بتواريخ تقويمية، مزيج التقويمات، نافذة التغطية | المجموعة |
| `corpus_quality(texts)` | مدى نظافة كل مستند (إملاء وتشكيل وتوازن) | المجموعة |

`corpus_numbers()` تقيس **الدليل العددي** — مدى اعتماد كل مستند على أرقام من أي فئة، لا صحة تلك الأرقام: `corpus_dates()` تضيّق إلى التواريخ التقويمية بتحويلات ISO؛ و`corpus_numbers()` تحفظ الملمس العددي السبعي كاملاً وإشارة مزيج أنظمة الترقيم. والسطحان يقرآن معاً جيداً في استقبال تدقيق الحقائق: التواريخ تسمّي الادعاءات الزمنية والأرقام تسمّي الكمية.

## 8. التحقق والمدخلات الفارغة

```python
from aranorm import corpus_numbers
from aranorm.exceptions import InvalidTextError

corpus_numbers("في عام 2023")    # InvalidTextError — النص المفرد مرفوض (مرّر [text])
corpus_numbers(["نص", 42])       # InvalidTextError: document at index 1 is int, expected str
corpus_numbers([])               # صالح: تقرير فارغ وsummary() == "Empty corpus."
corpus_numbers(t for t in texts) # المولدات وأسطر الملفات مقبولة
```

عقد التحقق مطابق لـ`batch()` و`dedupe()` و`search()` و`cluster()` و`corpus_topics()` و`timeline()` و`corpus_sentiment()` و`corpus_emotions()` و`corpus_entities()` و`corpus_readability()` و`corpus_dialects()` و`corpus_style()` و`corpus_keywords()` و`corpus_complexity()` و`corpus_quality()` و`corpus_summarize()` و`corpus_spelling()` و`corpus_fillers()` و`corpus_loanwords()` و`corpus_roots()` و`corpus_idioms()` و`corpus_dates()` و`corpus_figurative()`.

## 9. تسلسل JSON

`to_dict()` يعيد قاموساً قابلاً للتسلسل JSON؛ و`to_json()` يسلسل بـ`ensure_ascii=False, indent=2` (العربية تبقى مقروءة). المجموعة نفسها تنتج JSON **متطابقاً بايت-ببايت** في كل عملية (متحقق منه عبر ثلاث قيم `PYTHONHASHSEED`) — المستندات تحفظ ترتيب الإدخال وكل ترتيب يحمل قاعدة تعادل صريحة.

```python
from aranorm import corpus_numbers

texts = [
    "في عام 2023 بلغ عدد السكان 10 ملايين بنسبة 25%.",
    "العلم نور والعمل ثمرة النجاح.",
    "بلغت الميزانية ٢٥٠ ألف ريال في ٢٠٢٤.",
]
payload = corpus_numbers(texts).to_dict()
payload["texts_count"]             # 3
payload["evidenced"]               # 3
payload["total_numbers"]           # 7
payload["corpus_numeric_density"]  # 0.4118
payload["category_distribution"]   # {'western_digits': 3, 'arabic_indic_digits': 2, 'written': 2, 'currency': 1, 'percentage': 1}
payload["documents"][0]["spans"]   # [{'text': '2023', 'category': 'western_digits', 'start': 7, 'end': 11},
                                   #  {'text': '10', 'category': 'western_digits', 'start': 27, 'end': 29},
                                   #  {'text': '25', 'category': 'western_digits', 'start': 43, 'end': 45},
                                   #  {'text': '25%', 'category': 'percentage', 'start': 43, 'end': 46}]
```

## 10. جلسة CLI

```console
$ cat texts.txt
في عام 2023 بلغ عدد السكان 10 ملايين بنسبة 25%.
العلم نور والعمل ثمرة النجاح.
بلغت الميزانية ٢٥٠ ألف ريال في ٢٠٢٤.

$ aranorm numbersreport -f texts.txt
Documents        : 3
Number load      : 7 number(s) over 2 document(s) — mean 2.3333 (spread 2.0548)
Corpus density   : 0.4118 over 17 word(s)
Triage entry     : most quantified #0 / least quantified #1
Dominant numbers : '10' (x1), '2023' (x1), '25' (x1), '25%' (x1), 'ألف ريال' (x1), '٢٠٢٤' (x1), '٢٥٠' (x1)
Categories       : western_digits=3, arabic_indic_digits=2, written=2, currency=1, percentage=1
Evidenced        : 3 + 0 without number evidence
Documents        :
  #0 — 5 number(s), density 0.7143 (single): 2023
  #1 — 0 number(s), density 0.0000 (single): -
  #2 — 2 number(s), density 0.4000 (single): ٢٥٠
Recommendations  :
  - Document at index 0 is the most quantified (5 number(s)) — route it to the fact-check / data review first: its numeric spans carry the offsets.
  - The corpus leans on western_digits expressions (3 occurrence(s)) — route the numeric audit there first.
Summary          : Numbers: 3 text(s) — 3 with number evidence + 0 without; 7 number(s) over 2 document(s); corpus density 0.4118; most quantified at index 0.

$ aranorm numbersreport -f texts.txt --json   # حِمل NumbersCorpusReport.to_dict() كاملاً + صدى "texts"
```

يمرّ CLI عبر سطح `corpus_numbers()` النداء-الواحد — صفر انحراف؛ أسطر الإدخال الفارغة تُتخطى.

## 11. وصفات

**تدقيق استقبال مكتب البيانات** — شغّل `corpus_numbers()` أولاً: `category_distribution` يخبرك إن كانت المجموعة مكمَّمة بالأرقام الغربية أم بالخط العربي-الهندي أم بكلمات الأرقام؛ و`corpus_numeric_density` مقياس الحمل برقم واحد (7 أرقام / 17 كلمة = 0.4118 في العينة أعلاه).

**توجيه تدقيق الحقائق** — `most_quantified` حيث تتكاثر الادعاءات الكمية القابلة للتحقق: 3+ أرقام معدودة في مستند واحد هي بوابة المحرّك للوثائق الثقيلة بالبيانات. اسحب `spans` الخاصة بالمستند — كل امتداد يحمل `text` و`category` والإزاحات الدقيقة.

**تدقيق توحيد أنظمة الترقيم** — `documents[i].mixed_numeral_systems()` تلوّح بكل مستند يمزج الرقم الغربي والعربي-الهندي؛ وجّهها إلى تمريرة توحيد الأرقام (كمعالجات أرقام AraNorm) قبل النشر حتى يرى البحث والتحليلات نظام ترقيم واحد متسقاً.

**تدقيق الغموض** — `least_quantified` (مع تحذير الكثافة عند ≤ 0.02) تسمّي المستندات التي تُقرأ غامضة؛ إن كان المكتب يتوقع تقارير مسندة بالبيانات فهذه هي حيث يصقل مسار الأدلة.

**سياسة الرقم الثابت تحريرياً** — `dominant_numbers[0]` بحدوثين فأكثر تسمّي رقماً ثابتاً يميل إليه المجموع (بند موازنة أو نسبة مستهدفة)؛ قرر إن كان ذلك الرقم يحتاج مصدراً أو ملاحظة دائمة.

## 12. ملاحظات لوكلاء الذكاء الاصطناعي

- استدعاء واحد: `corpus_numbers(texts)` حيث `texts` أي مكرر من `str` (قائمة أو مولد أو أسطر ملف). النص المفرد يرفع `InvalidTextError` — مرّر `[text]`.
- صفر انحراف مع `numbers()`: كل حقل منقول لكل مستند متطابق حقلاً بحقل مع `numbers(t)` (`NumericResult` لا يحمل نصاً معاداً فانتقل سطح القياس كاملاً).
- المجموعة الفارغة صالحة: `texts_count == 0` و`most_quantified is None` و`summary() == "Empty corpus."`.
- المستندات `unevidenced` **بلا دليل عددي** — فارغة أو مسافات فقط — لا قياس أبداً؛ وصفر `number_count` على مستند غير فارغ قراءة صفرية حقيقية.
- `mean_number_count` / `number_count_std` تُحسب فوق المستندات **ذات الدليل**؛ مدى population؛ مقربة إلى 4 منازل. و`corpus_numeric_density` هي `total_numbers / total_words` فوق المستندات نفسها مقربة إلى 4 منازل.
- `number_count` هو بسط الكثافة الأصلي للمحرّك: `western_count + arabic_indic_count + written_count` — النسب والعملات والأزمنة والترتيبيات لا تُضاف فوقه (هي مناظر موفَّقة بالإزاحات لنفس السلاسل أو ذويها).
- `dominant_numbers` مقيّد بـ10 عناصر (`NUMBERS_REPORT_LIMIT`)؛ التعادل للنص المعجمي الأسبق؛ وكلمات الأرقام المكتوبة تظهر في `category_distribution` فقط (بلا امتدادات).
- قاعدة تعادل الفرز: الفهرس الأسبق في الإدخال يفوز.
- حتمية: JSON متطابق بايت-ببايت لكل مجموعة في كل عملية؛ لا نماذج ولا شبكة ولا عشوائية.
- CLI: `aranorm numbersreport -f FILE [--json]` — السطح نفسه بصفر انحراف.
- بيان القدرات المقروء آلياً: `aranorm capabilities --json` يحمل قسماً مخصصاً `corpus_numbers` (المحرّكات، الافتراضيات، الطريقة، حقول كل مستند، التجميعات).

## 13. أسئلة شائعة

**س: ما الفرق عن `numbers()`؟**
`numbers(text)` تحلل مستنداً واحداً. `corpus_numbers(texts)` تشغّل المحرّك نفسه على المجموعة كلها وتضيف ما لا يحمله تقرير مفرد: الحمل العددي المجموعاتي، ومزيج الفئات، والتعبيرات المهيمنة، والكثافة المرجّحة بالطول، ونقطتا الفرز الأكثر/الأقل تكميماً، وتوصيات حتمية.

**س: لماذا مستندي الفارغ «بلا دليل» بينما مقالي الخالي من الأرقام «ذو دليل بصفر»؟**
المستخرج يعطي قيمه الصفرية الافتراضية للمستندات الفارغة (الفارغة أو المسافات فقط) — فيُدرجها تقرير المجموعة بصدق كـ*بلا دليل عددي* بدل تقديم قيمة المحرّك الافتراضية للمدخلات الفارغة كقياس. والمستند غير الفارغ **يُقاس**: صفر أرقام قراءة صفرية حقيقية (مستند غامض).

**س: ما الذي يُعدّ رقماً واحداً بالضبط؟**
`number_count = western_count + arabic_indic_count + written_count` — البسط نفسه الذي تستخدمه كثافة المحرّك `numeric_density`. النسبة `25%` تشعل امتداد `western_digits` وامتداد `percentage` لكن `number_count` تعدّ سلسلة الأرقام مرة واحدة؛ وكلمات الأرقام المكتوبة تعدّ مرة واحدة لكل كلمة حتى بلا امتداد إزاحة.

**س: لماذا يظهر `25%` مرتين في الامتدادات؟**
دلالات التراكب الخاصة بالمحرّك نفسه: الأرقام `25` امتداد `western_digits` والتعبير الكامل `25%` امتداد `percentage` بالإزاحتين نفسهما. وعدّادات كل مستند تبقى متطابقة حقلاً بحقل مع `numbers(t)` بحكم البناء — التقرير لا يعيد تفسير المحرّك أبداً.

**س: هل تغيّر شيء في محرّك `numbers()` الأساسي في 1.69.0؟**
نعم — إصلاح صدق السلاسل الرقمية: سلاسل الرقم الغربي الأطول من ثلاثة أرقام أصبحت امتداداً واحداً لكل منها (`2023` كانت `202` + `3` قبل ذلك). العدّادات والإزاحات والكثافات أصبحت صادقة للسنوات والأرقام التسلسلية والمعرفات. والأشكال المجمّعة (`1,234`) والعشرية (`3.5`) والعربية-الهندية بلا تغيير.

**س: مستندان لهما العدد نفسه من الأرقام — من يفوز بالفرز؟**
الفهرس الأسبق في الإدخال (المسح لا يستبدل إلا على قيمة أفضل بشكل صارم).

**س: هل يحتاج نماذج أو شبكة؟**
لا — قواعدي وحتمي بالكامل، ككل محللات AraNorm.
