# الاقتباسات للمجموعة بنداء واحد — `corpus_quotations()`

**منذ 1.72.0** · بلا تبعيات · حتمية · صفر انحراف مع `quotation()` / `analyze_quotations()`

## المحتويات

- [1. لماذا سطح اقتباسات للمجموعة](#1-لماذا-سطح-اقتباسات-للمجموعة)
- [2. البدء السريع](#2-البدء-السريع)
- [3. قراءة التقرير](#3-قراءة-التقرير)
- [4. صفر انحراف مع سطح الاقتباسات](#4-صفر-انحراف-مع-سطح-الاقتباسات)
- [5. المقاطع المقتبَسة وقاعدة الصدق بلا دليل](#5-المقاطع-المقتبسة-وقاعدة-الصدق-بلا-دليل)
- [6. عائلة وسوم المحرّك](#6-عائلة-وسوم-المحرك)
- [7. corpus_quotations() مقابل quotation() مقابل corpus_rhythm() مقابل corpus_numbers()](#7-corpus_quotations-مقابل-quotation-مقابل-corpus_rhythm-مقابل-corpus_numbers)
- [8. التحقق من الصحة والإدخال الفارغ](#8-التحقق-من-الصحة-والإدخال-الفارغ)
- [9. تسلسل JSON](#9-تسلسل-json)
- [10. جلسة CLI](#10-جلسة-cli)
- [11. وصفات](#11-وصفات)
- [12. ملاحظات لوكلاء الذكاء الاصطناعي](#12-ملاحظات-لوكلاء-الذكاء-الاصطناعي)
- [13. أسئلة شائعة](#13-أسئلة-شائعة)

## 1. لماذا سطح اقتباسات للمجموعة

أجاب صندوق الخطاب دائماً على سؤال المستند المفرد — `quotation(text)`
يعيد تقرير الاقتباسات الحتمي لـ**نص** عربي واحد (تغطية كاملة لعلامات
الاقتباس: علامتي الاقتباس المزدوجتين `«..."»` القياسيتين والذكيتين
`“...”`، وعلامات الزاوية `«...»`، وعلامات الاقتباس المفردة
`'...'` / `'...'`، وجدول `QuotationSpan` صحيح الإزاحات، ونسبة
`quotation_ratio` لحصة الكلمات المقتبَسة من المحتوى، وعدّ
`partial_count` للعلامات غير المغلقة، ووسم `quoted` /
`partially_quoted` / `plain`). لكن كل محرر ومكتب مصادر ومحلل حوار
يسأل سؤال **المجموعة**، وكان عليك تركيبه يدوياً حتى الآن:

> *أي المستندات يُقرأ الأكثر اقتباساً (ثقيل التقرير والمقابلة)، وأيها
> يُقرأ ساكناً، وأي علامات الاقتباس تهيمن على صوت المجموعة، وأي المقاطع
> المقتبَسة يتكرر عبر المستندات، وأين تبدأ مراجعة الحوار والمصادر؟*

يجيب `corpus_quotations(texts)` في **نداء واحد** فوق محرّك الاقتباسات
نفسه الذي خلف `quotation()` تماماً: أحكام لكل مستند بصفر انحراف، زائد
التجميعات التي لم يحسبها السطح المفرد يوماً كتقرير واحد — الإجمالي
`total_spans` فوق `docs_with_quotes`، وتدقيق العلامات غير المغلقة
الصادق `total_partial_count` / `docs_with_partial`، ومتوسط
`quotation_ratio` مع مداه السكاني فوق المستندات ذوي الدليل، والتوزيع
المجمّع `label_distribution` (مفردات وسوم المحرّك نفسها)، وجدول
`dominant_conventions` بترتيب الحدوث، وجدول `dominant_quotes`
للاقتباسات المعاد تدويرها، ونقطتا فرز `most_quoted` / `least_quoted`،
وعدّ المستندات الثقيلة الاقتباس على وسم المحرّك نفسه، والانقسام الصادق
`evidenced` / `unevidenced`، وتوصيات حتمية.

## 2. البدء السريع

```python
from aranorm import corpus_quotations

texts = [
    'قال المدير: «سنحقق النمو المستهدف هذا العام» أمام المجلس.',
    'صرح المتحدث: "العمل ركيزة التقدم" في المؤتمر.',
    'العلم نور والعمل ثمرة النجاح.',
]

report = corpus_quotations(texts)            # نداء واحد فوق المجموعة كلها
report.texts_count                           # 3
(report.evidenced, report.unevidenced)       # (3, 0)
report.total_spans                           # بيئة اقتباس في المجموعة كلها
report.docs_with_quotes                      # مستندان يحملانها
report.mean_quotation_ratio                  # 0.328 — المتوسط فوق المستندات ذوي الدليل
report.quotation_ratio_std                   # 0.2377 — المدى السكاني فوق المستندات نفسها
report.label_distribution                    # {'partially_quoted': 1, 'plain': 1, 'quoted': 1}
report.dominant_conventions                  # [{'convention': 'angle_quotes', 'occurrences': 1},
                                             #  {'convention': 'standard_quotes', 'occurrences': 1}]
report.dominant_quotes                       # [{'quote': '"العمل ركيزة التقدم"', 'occurrences': 1, 'documents': 1},
                                             #  {'quote': '«سنحقق النمو المستهدف هذا العام»', 'occurrences': 1, 'documents': 1}]
report.most_quoted                           # 0 — أعلى نسبة (التعادل للفهرس الأسبق)
report.least_quoted                          # 2 — أدنى نسبة (التعادل للفهرس الأسبق)
report.quoted_docs                           # 1 — مستندات مقتبَسة على وسم المحرّك
report.documents[0].quotation_ratio          # 0.5555555555555556
report.documents[0].span_texts               # ['«سنحقق النمو المستهدف هذا العام»']
report.documents[0].headline()               # '«سنحقق النمو المستهدف هذا العام»'
report.documents[1].label                    # 'partially_quoted' — مُقاس على نسبته هو
report.documents[2].carries_quotes()         # False — المثل مُقاس، وصفر حقيقي
```

كل قيمة أعلاه نُفّذت على المحرّك الحقيقي قبل كتابتها هنا.

## 3. قراءة التقرير

- `documents` — `QuotationDoc` واحد لكل مستند بترتيب **الإدخال**، يحمل
  كل سطح قياس `quotation(t)` بدقة: `quotation_ratio` و`label` و
  `quotation_types` (عدّادات `standard_quotes` / `angle_quotes` /
  `single_quotes` لكل مستند) وقائمة الأدلة المختصرة `span_texts`
  (نصوص بيئات الاقتباس حرفياً بترتيب الكشف) و`partial_count`
  و`word_count` وعدّ `quoted_words` خلف النسبة، زائد مساعد
  `headline()` (نص أول بيئة اقتباس مسقوفاً عند 48 محرفاً بعلامة حذف
  لاتينية، للأوامر النصية)، و`carries_quotes()` (صحيح إذا حمل المستند
  بيئة اقتباس واحدة على الأقل)، و`carries_partial()` (صحيح إذا حمل
  علامة اقتباس غير مغلقة واحدة على الأقل)، و`is_reportage()` (صحيح إذا
  قرأ وسم المحرّك `"quoted"`)، و`to_dict()`. جدول المسافات صحيح
  الإزاحات (كل `QuotationSpan` بإزاحتيه وفئته) يبقى على السطح المفرد
  (`quotation(t).spans`).
- `evidenced` / `unevidenced` — الانقسام الصادق (انظر القسم 5).
- `total_spans` — مجموع بيئات الاقتباس فوق المستندات ذوي الدليل.
- `docs_with_quotes` — المستندات ذوو الدليل الحاملون بيئة اقتباس واحدة
  على الأقل.
- `docs_with_partial` / `total_partial_count` — تدقيق العلامات غير
  المغلقة: المستندات ذوو الدليل الحاملون علامة غير مغلقة واحدة على
  الأقل، ومجموع تلك العلامات. يحدد إصلاح الإزاحات عبر
  `quotation(texts[i]).spans` مع مسح `_OPEN_MARKERS` للمحرّك — كل
  علامة جزئية مشتقة من علامة فتح لم تستهلكها أنماط الأزواج.
- `total_quoted_words` — مجموع الكلمات المقتبَسة فوق المستندات ذوي
  الدليل.
- `mean_quotation_ratio` / `quotation_ratio_std` — المتوسط والانحراف
  المعياري **السكاني** لـ`quotation_ratio` لكل مستند فوق المستندات
  **ذوي الدليل**؛ المستندات بلا دليل مستبعدة (أصفارها افتراضات إدخال
  فارغ لدى المحرّك، لا قياسات). المجموعة العديمة الدليل كلها تعيد
  `0.0`.
- `label_distribution` — عدّادات الوسوم المجمّعة (مفردات المحرّك
  `quoted` / `partially_quoted` / `plain`) فوق ذوي الدليل، مرتبة عدّاً
  تنازلياً بتعادل معجمي؛ المدخلات الصفرية تُحذف؛ فارغة حين لا مستند ذا
  دليل.
- `dominant_conventions` — **علامات الاقتباس** المميزة (فئات المحرّك
  نفسها: `standard_quotes`، `angle_quotes`، `single_quotes`) مجمّعة
  فوق المجموعة، كل مدخل `{"convention": ..., "occurrences": ...}`،
  مرتبة تنازلياً بالحدوث وتعادله للفئة المعجمية الأسبق، بسقف
  `QUOTATION_REPORT_LIMIT == 10`.
- `dominant_quotes` — **المقاطع المقتبَسة** المميزة (نصوص بيئات
  الاقتباس حرفياً) مجمّعة فوق المجموعة، كل مدخل
  `{"quote": ..., "occurrences": ..., "documents": ...}` — كاشف
  الاقتباسات المعاد تدويرها؛ مرتبة تنازلياً بالحدوث وتعادله للمقطع
  المعجمي الأسبق، بسقف `QUOTATION_REPORT_LIMIT == 10`. يعدّ
  `occurrences` كل نسخة بيئة مكتشفة؛ ويعدي `documents` المستندات
  المميزة الحاملة له.
- `most_quoted` / `least_quoted` — فهذا المستند ذي أعلى / أدنى
  `quotation_ratio` بين ذوي الدليل؛ التعادل للفهرس **الأسبق**؛ `None`
  حين لا مستند ذا دليل.
- `quoted_docs` — عدد المستندات ذوي الدليل الذين يقرأ وسمهم `"quoted"`
  (`quotation_ratio >= QUOTATION_ROUTING_RATIO == 0.5`).
- `recommendations` — خطوات تالية حتمية وقابلة للتنفيذ (كل قاعدة
  تشتغل بترتيب ثابت، فالقائمة مستقرة عبر التشغيلات).

## 4. صفر انحراف مع سطح الاقتباسات

يشغّل محرّك المجموعة **محرك الاقتباسات نفسه** خلف النداء الواحد
`quotation()` — بلا تنفيذ ثانٍ وبلا إعادة معايرة. أحكام المستندات
تطابق حقل-بحقل:

```python
from aranorm import corpus_quotations, quotation

texts = ['قال المدير: «سنحقق النمو المستهدف هذا العام» أمام المجلس.',
         'صرح المتحدث: "العمل ركيزة التقدم" في المؤتمر.']
report = corpus_quotations(texts)

doc = report.documents[0]
single = quotation(texts[0])
doc.quotation_ratio == single.quotation_ratio      # True
doc.label == single.label                          # True — وسم المحرّك نفسه
doc.quotation_types == single.quotation_types      # True
doc.partial_count == single.partial_count          # True
doc.word_count == single.word_count                # True
doc.span_texts == [s.text for s in single.spans]   # True — بيئات الاقتباس نفسها
single.spans[0].start, single.spans[0].end         # 12, 44 — صحيح الإزاحات على السطح المفرد
single.spans[0].category                           # 'angle_quotes'
```

الفرق الوحيد المتعمَّد: يحمل `QuotationResult` للمحرك جدول `spans`
الكامل (نصوص بيئات الاقتباس مع الإزاحات والفئات)، فحمل تقرير المجموعة
**حقول القياس** زائد نصوص الدليل المختصرة فقط — المستندات تُعرَّف بفهرس
`index` في قائمة الإدخال التي تملكها أصلاً، وجدول المسافات صحيح
الإزاحات على بعد نداء واحد `quotation(texts[i])`.

## 5. المقاطع المقتبَسة وقاعدة الصدق بلا دليل

بوابة الدليل **محرّكية الأصل**: يعيد محرّك الاقتباسات افتراضاته
الصفرية على المستندات الفارغة (الفارغة أو أبيض-الفراغات فقط —
`quotation_ratio == 0.0` و`label == "plain"`)، فتغطيها
`unevidenced`، بينما كل مستند غير فارغ مُقاس فعلاً —
`quotation_ratio` بـ`0.0` قراءة صفر حقيقية (نثر ساكن)، لا افتراض
يوم ما. المستند العبَثي بالترقيم مُقاس أيضاً (لا كلمات لديه، hence
قراءة صفر على كل مؤشر):

```python
report = corpus_quotations([
    'قال المدير: «سنحقق النمو المستهدف هذا العام» أمام المجلس.',
    'العلم نور.',
    '!!!!',
    '   ',
])
(report.evidenced, report.unevidenced)   # (3, 1)
report.documents[1].quotation_ratio      # 0.0 — قراءة صفر حقيقية، مُقاس
report.documents[2].word_count           # 0 — عبَثي بالترقيم، ما يزال مُقاساً
report.documents[3].label                # 'plain' — افتراضات الصفر للمستند الفارغ
report.most_quoted                       # 0
```

المقاطع المقتبَسة تأتي من أنماط أزواج المحرك (النص الدقيق داخل كل
بيئة اقتباس — سلاسل `span.text` نفسها التي يحملها
`quotation(t).spans`). يرتب `dominant_quotes` بالمجمّع حدوثاً بقاعدة
التعادل المعجمي، بسقف 10 مدخلات.

نقطتا الفرز تتبعان قاعدة التعادل للفهرس الأسبق: مستندان متعادلان في
النسبة يحلان للأسبق في `most_quoted` و`least_quoted` معاً.

## 6. عائلة وسوم المحرّك

يوسم المحرك كل مستند على عتبات نسبته هو — الوسوم نفسها التي يحملها
`quotation(t).label`:

| الوسم | القاعدة | القراءة |
| --- | --- | --- |
| `"quoted"` | `quotation_ratio >= 0.5` | ثقيل الاقتباس — تقرير، مقابلات، كتابة نقلية |
| `"partially_quoted"` | `0.1 <= ratio < 0.5`، أو علامة غير مغلقة | بعض ملمس الاقتباس |
| `"plain"` | `ratio < 0.1` ولا علامة غير مغلقة (أو فارغ) | نثر بلا بيئات اقتباس |

يسلّط تقرير المجموعة هذا أصلياً عبر `quoted_docs` (عدّ المستندات ذوي
الدليل على `"quoted"`) ومساعد `QuotationDoc.is_reportage()` لكل
مستند، فيوجه مراجعة الحوار والمصادر مباشرة إلى المستندات الثقيلة
الاقتباس دون إعادة حساب العتبات. يعطي `label_distribution` المزيج
الكامل في قاموس واحد.

## 7. corpus_quotations() مقابل quotation() مقابل corpus_rhythm() مقابل corpus_numbers()

| السطح | النطاق | السؤال الذي يجيبه في نداء واحد |
| --- | --- | --- |
| `quotation(text)` | مستند واحد | جدول المسافات صحيح الإزاحات، النسبة، العلامات، الأقفال الناقصة، والوسم لـ**نص** واحد |
| `corpus_quotations(texts)` | مجموعة | أي المستندات ثقيل الاقتباس، أي العلامات والمقاطع تهيمن، أين تبدأ مراجعة المصادر |
| `corpus_rhythm(texts)` | مجموعة | أي المستندات إيقاعية، أي قوافي السجع تهيمن |
| `corpus_numbers(texts)` | مجموعة | أي المستندات مُرقّمة، أي فئات الأرقام تهيمن |

الأسطح الأربعة قواعدية وحتمية وصفر الانحراف مع محركاتها المفردة.

## 8. التحقق من الصحة والإدخال الفارغ

```python
corpus_quotations("نص واحد فقط")
# InvalidTextError: corpus_quotations() expects an iterable of str documents, got a single str

corpus_quotations(["نص صحيح", 42])
# InvalidTextError: document at index 1 is int, expected str

corpus_quotations([])              # صالح — تقرير فارغ
corpus_quotations([]).texts_count  # 0
corpus_quotations([]).summary()    # 'Empty corpus.'
```

مطابقة لـ`batch()` و`dedupe()` و`search()` و`cluster()`
و`corpus_topics()` و`timeline()` و`corpus_sentiment()`
و`corpus_emotions()` و`corpus_entities()` و`corpus_readability()`
و`corpus_dialects()` و`corpus_style()` و`corpus_keywords()`
و`corpus_complexity()` و`corpus_quality()` و`corpus_summarize()`
و`corpus_spelling()` و`corpus_fillers()` و`corpus_loanwords()`
و`corpus_roots()` و`corpus_idioms()` و`corpus_dates()`
و`corpus_figurative()` و`corpus_numbers()` و`corpus_pronouns()`
و`corpus_rhythm()`.

## 9. تسلسل JSON

```python
import json

texts = ['قال المدير: «سنحقق النمو المستهدف هذا العام» أمام المجلس.',
         'صرح المتحدث: "العمل ركيزة التقدم" في المؤتمر.',
         'العلم نور والعمل ثمرة النجاح.']
payload = json.loads(corpus_quotations(texts).to_json())
list(payload.keys())
# ['texts_count', 'documents', 'evidenced', 'unevidenced', 'total_spans',
#  'docs_with_quotes', 'docs_with_partial', 'total_partial_count',
#  'total_quoted_words', 'mean_quotation_ratio', 'quotation_ratio_std',
#  'label_distribution', 'dominant_conventions', 'dominant_quotes',
#  'most_quoted', 'least_quoted', 'quoted_docs', 'recommendations']
payload["total_spans"]             # 2
payload["mean_quotation_ratio"]    # 0.328
payload["label_distribution"]      # {'partially_quoted': 1, 'plain': 1, 'quoted': 1}
```

المجموعة نفسها تنتج **JSON متطابقاً بالبايت** في كل عملية (مُتحقق تحت
ثلاث قيم مختلفة من `PYTHONHASHSEED` في مجموعة الاختبارات) — آمن
للتخزين المؤقت والمقارنات واختبارات الملفات الذهبية.

## 10. جلسة CLI

```console
$ aranorm quotreport -f corpus.txt
Documents        : 3
Quote load       : 2 quotation environment(s) over 2 document(s) — mean ratio 0.3280 (spread 0.2377)
Label mix        : partially_quoted=1, plain=1, quoted=1
Conventions      : angle_quotes (x1), standard_quotes (x1)
Recurring quotes : '"العمل ركيزة التقدم"' (x1), '«سنحقق النمو المستهدف هذا العام»' (x1)
Triage entry     : most quoted #0 / least quoted #2
Quote-heavy      : 1 document(s) at ratio >= 0.5
Partial marks    : 0 document(s) carrying 0 unclosed mark(s)
Evidenced        : 3 + 0 without quotation evidence
Documents        :
  #0 — 1 quotation environment(s), ratio 0.5556 (quoted): «سنحقق النمو المستهدف هذا العام»
  #1 — 1 quotation environment(s), ratio 0.4286 (-): "العمل ركيزة التقدم"
  #2 — 0 quotation environment(s), ratio 0.0000 (-): -
Recommendations  :
  - Document at index 0 is the most quoted (quotation ratio 0.5556, 1 quotation environment(s)) — route it to the dialogue / sourcing review first: verify its spans with quotation().
Summary          : Quotations: 3 text(s) — 3 with quotation evidence + 0 without; 2 quotation environment(s) over 2 document(s); mean ratio 0.3280; most quoted at index 0.

$ aranorm quotreport -f corpus.txt --json | jq .total_spans
2
```

حمولة `--json` تحمل التقرير الكامل زائد `texts` المرتدة (سطور الملف
غير الفارغة بترتيبها) — عقد الصفر-انحراف نفسه للسطح البرمجي.

## 11. وصفات

**تدقيق العلامات فوق مجموعة أخبار** — اعرف أي علامة اقتباس يميل إليها
طقم الوكالات قبل إعادة النشر:

```python
report = corpus_quotations(articles)
if report.dominant_conventions:
    convention = report.dominant_conventions[0]["convention"]
    hits = report.dominant_conventions[0]["occurrences"]
```

**فرز المصادر** — وجّه المستندات الثقيلة الاقتباس إلى مراجعة الحوار
والمصادر أولاً:

```python
reportage = [d.index for d in report.documents if d.is_reportage()]
# e.g. [0] — تحقق من إزاحات المسافات عبر quotation(texts[i])
```

**كشف الاقتباس المعاد تدويره** — اقتباس يتكرر عبر المستندات اقتباس
معاد تدويره؛ قرر سياسة تحريرية قبل إعادة الإدخال:

```python
recycled = [e for e in report.dominant_quotes if e["occurrences"] >= 2]
# [{'quote': '«العلم نور»', 'occurrences': 2, 'documents': 2}]
```

**جولة إصلاح الأقفال الناقصة** — شغّل التدقيق قبل النشر وأصلح البيئات
الجزئية:

```python
report = corpus_quotations(docs)
report.docs_with_partial       # e.g. 1 — مستندات تحتاج إصلاحاً
report.total_partial_count     # e.g. 1 — علامات غير مغلقة للإصلاح
# حدد الإزاحات: quotation(docs[i]).spans + مسح العلامات الجزئية للمحرك
```

**توازن صوت المجموعة** — أبقِ مدى النسب تحت هدف قبل خلط المستندات في
صوت واحد:

```python
report = corpus_quotations(docs)
report.quotation_ratio_std     # e.g. 0.2377 — قرر عتبة الخلط من المدى
```

**تأكيد خلو المجموعة** — مجموعة بـ`total_spans == 0` وكل مستند مُقاس
مجموعة مؤكدة خالية الاقتباس؛ أبقِ `quotation()` في خط المعالجة
للإدخالات القادمة بدل إعادة دورة المراجعة.

## 12. ملاحظات لوكلاء الذكاء الاصطناعي

- استورد مرة واحدة: `from aranorm import corpus_quotations` — تصدير
  عام علوي (منذ 1.72.0)، قابل للاستيراد أيضاً من `aranorm.analysis`
  باسم `analyze_corpus_quotations`.
- المحرك خلفه `QuotationCorpusAnalyzer`
  (`aranorm.analysis.quotation_corpus`) فوق `analyze_quotations` —
  المحرك نفسه خلف `quotation()`.
- صفر الانحراف **عقد مُختبر**: كل حقل محمول مُؤكَّد مقابل `quotation(t)`
  لكل مستند في مجموعة الاختبارات.
- حتمية: لا نماذج، لا شبكة، لا عشوائية. المجموعة نفسها → JSON متطابق
  بالبايت. آمن في خطوط التخزين المؤقت واختبارات الذهب.
- أمر CLI هو `aranorm quotreport -f FILE [--json]` (مستند واحد لكل
  سطر؛ الأسطر الفارغة تُتخطى).
- مظهر القدرات: `aranorm.capabilities()["corpus_quotations"]` يحمل
  القسم المقروء آلياً (الوظائف، المحركات، الافتراضات، الطريقة، القياس
  لكل مستند، التجميعات، الحتمية).
- لمستند مفرد استخدم `quotation(text)` — سطح المجموعة لا يضيف جدول
  مسافات صحيح الإزاحات عمداً؛ انزل للسطح المفرد حين تحتاج الإزاحات
  والفئات.
- الثوابت: `QUOTATION_REPORT_LIMIT == 10` (سقف الجداول المهيمنة)
  و`QUOTATION_ROUTING_RATIO == 0.5` (عتبة وسم `"quoted"` للمحرك نفسه).

## 13. أسئلة شائعة

**هل يردّ `corpus_quotations()` نصوصي؟**
لا — `QuotationCorpusReport` لا يحمل نصاً مرتَداً؛ المستندات تُعرَّف
بـ`index` في قائمة الإدخال التي تملكها أصلاً. حمولة `--json` للأمر
النصي تردّ `texts` (سطور الإدخال غير الفارغة) ليكون التقرير مكتفياً
بذاته. قائمة الدليل `span_texts` تحمل نصوص بيئات الاقتباس حرفياً —
هذا دليل اقتباس، ليس ردّاً لمستندات الإدخال.

**لماذا `mean_quotation_ratio` لا يطابق ما أحصل عليه بقسمة
الإجماليات؟**
المتوسط فوق المستندات **ذوي الدليل**؛ المستندات الفارغة مستبعدة
(أصفارها افتراضات إدخال فارغ، لا قياسات). لا كثافة موزونة بالطول هنا
عمداً: نسبة الاقتباس حصة 0–1 لكل مستند أصلاً، فمنظر المجموعة هو
المتوسط ومداه، لا معدل لكل كلمة.

**لماذا لا يحمل التقرير إزاحات المسافات؟**
جدول المسافات صحيح الإزاحات (نصوص البيئات + الإزاحات + الفئات) عمل
السطح المفرد — `quotation(texts[i]).spans`. يحمل تقرير المجموعة دليل
المستوى الاقتباسي (`span_texts` و`quotation_types` و`partial_count`)
الذي تحتاجه قرارات المجموعة، فتبقى الحمولة مضغوطة على محافظ 100 ألف
مستند.

**هل مفاتيح `label_distribution` إنجليزية؟**
نعم — هي سلاسل وسوم المحرك نفسها (`quoted` و`partially_quoted` و
`plain`)، نفس السلاسل التي يحملها `quotation(t).label`. ترتيبها عدّاً
تنازلياً بتعادل معجمي.

**ماذا لو تعادل مستندان في النسبة؟**
نقطتا الفرز تحلان للفهرس الأسبق (حتمية).

**هل النسبة 0.0 قياس ناقص؟**
لا — البوابة محرّكية الأصل: المستندات الفارغة (الفارغة أو
أبيض-الفراغات فقط) هي `unevidenced`؛ وكل مستند غير فارغ مُقاس فعلاً،
فالنسبة الصفرية قراءة صفر حقيقية (نثر ساكن، أو عبَثي بالترقيم —
مُقاس، بلا كلمات للتقييم).

**ما الفرق بين `dominant_quotes` و`dominant_conventions`؟**
يجمع `dominant_conventions` **فئات** الاقتباس (عدّادات المحرك
`standard_quotes` / `angle_quotes` / `single_quotes`) — منظر السياسة
الأسلوبية. ويجمع `dominant_quotes` **المقاطع المقتبَسة حرفياً**
مرتبةً بالمجمّع حدوثاً — منظر إعادة التدوير. قد تميل مجموعة إلى علامة
واحدة وتعيد تدوير عدة مقاطع عبرها، والعكس صحيح.
