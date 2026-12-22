# كيانات المجموعة في استدعاء واحد — `corpus_entities()`

> **منذ 1.56.0.** استدعاء واحد يجيب عن سؤال الكيانات الذي تطرحه كل عملية تجريخ لمكتب أخبار وكل باني رسم معرفي وكل وصفة RAG عن أي مجموعة واردة: **أي كيانات يحمل كل مستند، على أي نوع كيان تميل المجموعة، وأي المستندات لا تحمل أي دليل كياني على الإطلاق؟**

يعيد السطح استخدام المحرّك نفسه الذي عرّفته حزمة الاستخراج دائماً — `EntityAnalyzer` بكواشفه الستة المطبوعة (`person` و`location` و`organization` و`money` و`date` و`phone`) فوق علامات الألقاب والقواميس البذرية والأنماط النظامية بإزاحات حرفية — بلا **انحراف (zero drift)**: الأحكام لكل مستند داخل التقرير متطابقة حقلاً بحقل مع `analyze_entities(text)` لكل مستند (ناقص `original_text` المعاد). وفوق هذا الدليل يضيف السطح تجميعات المجموعة التي لم تحسبها الحزمة قط في تقرير واحد: مجاميع الأنواع على مستوى المجموعة بترتيب قانوني، جدول الإشارات المراتب `(الشكل، النوع)` مع فهارس المستندات، النوع المسيطر بعدد إشاراته، أغنى مستند كنقطة فرز، والانقسام الصادق بين ذوي الدليل الكياني وغير ذويه.

## المحتويات

- [1. لماذا سطح كيانات المجموعة](#1-لماذا-سطح-كيانات-المجموعة)
- [2. البدء السريع](#2-البدء-السريع)
- [3. قراءة التقرير](#3-قراءة-التقرير)
- [4. عدم الانحراف عن حزمة الاستخراج](#4-عدم-الانحراف-عن-حزمة-الاستخراج)
- [5. النوع المسيطر وقاعدة التكافؤ وقاعدة الصدق](#5-النوع-المسيطر-وقاعدة-التكافؤ-وقاعدة-الصدق)
- [6. corpus_entities() مقابل entities() مقابل extract() مقابل cluster()](#6-corpus_entities-مقابل-entities-مقابل-extract-مقابل-cluster)
- [7. التحقق والمدخلات الفارغة](#7-التحقق-والمدخلات-الفارغة)
- [8. تسلسل JSON](#8-تسلسل-json)
- [9. جلسة CLI](#9-جلسة-cli)
- [10. وصفات](#10-وصفات)
- [11. ملاحظات لوكلاء الذكاء الاصطناعي](#11-ملاحظات-لوكلاء-الذكاء-الاصطناعي)
- [12. أسئلة شائعة](#12-أسئلة-شائعة)

## 1. لماذا سطح كيانات المجموعة

حزمة الاستخراج (`entities()` و`analyze_entities()` و`EntityAnalyzer.analyze_batch()`) تجيب عن سؤال واحد لكل **نص مفرد**: *ما هي المدعومة المطبوعة في هذا النص؟* وهي لم تحسب قط شيئاً عن **المجموعة**. ومع ذلك يحتاج كل تجريخ أخبار وكل بناء رسم معرفي وكل توجيه RAG الجواب على مستوى المجموعة في تقرير واحد حتمي:

- أي كيانات يحملها كل مستند (الأحكام لكل مستند بإزاحات حرفية)؟
- على أي نوع كيان تميل المجموعة (النوع المسيطر + مجاميع الأنواع)؟
- أي المستندات لا تحمل **أي دليل كياني** (الانقسام الصادق)؟

`corpus_entities(texts)` تحسب الطبقات الثلاث في استدعاء واحد — أحكام لكل مستند، تجميعات المجموعة، وقائمة توصيات توجيه حتمية — بلا نماذج ولا شبكة ولا عشوائية.

## 2. البدء السريع

```python
from aranorm import corpus_entities

corpus = [
    "اجتمع المدير أحمد محمود مع وفد المنظمة في القاهرة لمناقشة 10 مليون دولار دعم",
    "أعلنت وزارة الصحة عن خطة طوارئ جديدة بالتعاون مع منظمة الصحة العالمية",
    "زار الوفد القاهرة صباح أمس والتقى وزير الخارجية",
    "استثمرت الشركة 5 مليون دولار في مشروع جديد بالدوحة",
    "تواصل معنا على الرقم ٠٥٥٥١٢٣٤٥٦ لأي استفسار",
    "الاجتماع الدوري يوم الاثنين القادم",
]

report = corpus_entities(corpus)          # استدعاء واحد فوق المجموعة كاملة
report.texts_count                        # 6
report.dominant_type                      # 'location'
report.dominant_type_count                # 3
report.most_entities                      # 0 — نقطة الفرز
(report.evidenced, report.unevidenced)    # (5, 1)
report.summary()
# 'Entities: 6 text(s) — dominant type "location" (3 mention(s)); 5 with entities + 1 without entity evidence.'
```

كل القيم أعلاه مُلتقطة من تنفيذ حقيقي على 1.56.0.

## 3. قراءة التقرير

| الخاصية | المعنى |
| --- | --- |
| `texts_count` | عدد المستندات في المدخل |
| `documents` | `EntityDoc` واحد لكل مستند، بترتيب الإدخال |
| `type_counts` | مجاميع الأنواع على مستوى المجموعة — مجموع إحصاءات كل مستند، بترتيب **الأنواع القانوني** (`person` و`location` و`organization` و`money` و`date` و`phone`)؛ الشكل لا يعتمد على المدخل أبداً |
| `top_entities` | جدول الإشارات المميزة `(الشكل، النوع)` مرتَباً تنازلياً بعدد الإشارات؛ التعادل يحفظ ترتيب أول ظهور، وكل مدخل يحمل `documents` بفهارس صاعدة |
| `dominant_type` | النوع صاحب أكثر الإشارات على مستوى المجموعة (`None` لمجموعة فارغة أو بلا دليل)؛ التكافؤ يُحسم لـ**النوع القانوني الأسبق** |
| `dominant_type_count` | كم إشارة تحمل النوع المسيطر |
| `most_entities` | فهرس المستند صاحب أعلى `entity_count` بين ذوي الدليل (`None` بلا دليل كياني)؛ التكافؤ → الفهرس الأسبق |
| `evidenced` / `unevidenced` | المستندات بكيان واحد مكتشف فأكثر مقابل المستندات بلا أي كيان (الانقسام الصادق) |
| `recommendations` | توصيات حتمية قابلة للتنفيذ |

كل `EntityDoc` يحمل: `index` و`entities` (المدعومة المطبوعة بإزاحات حرفية) و`by_type` (التجميع حسب النوع) و`entity_count` والإحصاءات الست لكل نوع (`person_count` و`location_count` و`organization_count` و`money_count` و`date_count` و`phone_count`) و`coverage_ratio` — متطابقة حقلاً بحقل مع `EntityAnalysisResult.to_dict()` ناقص `original_text` المعاد، زائد الموضع.

طبقة المستند الأول من كوربوس البدء السريع:

```python
doc = report.documents[0]
doc.entity_count                          # 3
[(s["text"], s["entity_type"]) for s in doc.entities]
# [('أحمد محمود', 'person'), ('القاهرة', 'location'), ('10 مليون دولار', 'money')]
doc.person_count                          # 1
doc.location_count                        # 1
doc.money_count                           # 1
doc.coverage_ratio                        # 0.40789473684210525
```

طبقة المجموعة — مجاميع الأنواع وجدول الإشارات:

```python
report.type_counts
# {'person': 1, 'location': 3, 'organization': 2, 'money': 2, 'date': 0, 'phone': 1}
report.top_entities
# [{'text': 'القاهرة', 'entity_type': 'location', 'count': 2, 'documents': [0, 2]},
#  {'text': 'أحمد محمود', 'entity_type': 'person', 'count': 1, 'documents': [0]},
#  {'text': '10 مليون دولار', 'entity_type': 'money', 'count': 1, 'documents': [0]},
#  {'text': 'وزارة الصحة', 'entity_type': 'organization', 'count': 1, 'documents': [1]},
#  {'text': 'منظمة الصحة العالمية', 'entity_type': 'organization', 'count': 1, 'documents': [1]},
#  {'text': '5 مليون دولار', 'entity_type': 'money', 'count': 1, 'documents': [3]},
#  {'text': 'الدوحة', 'entity_type': 'location', 'count': 1, 'documents': [3]},
#  {'text': '٠٥٥٥١٢٣٤٥٦', 'entity_type': 'phone', 'count': 1, 'documents': [4]}]
```

**عدة أنواع في مستند واحد.** يمكن للمستند أن يحمل كيانات من عدة أنواع؛ كل نوع يبقى على السجل:

```python
mixed = corpus_entities(["اجتمع المدير أحمد محمود مع وفد المنظمة في القاهرة لمناقشة 10 مليون دولار دعم"])
mixed.documents[0].person_count           # 1
mixed.documents[0].location_count         # 1
mixed.documents[0].money_count            # 1
mixed.documents[0].entity_count           # 3
mixed.documents[0].coverage_ratio         # 0.40789473684210525
```

## 4. عدم الانحراف عن حزمة الاستخراج

يمرّ السطح كل مستند عبر محرّك `EntityAnalyzer` الافتراضي الدقيق — المحرّك نفسه خلف `entities()` و`analyze_entities()` وأمر `entities` في CLI. حقول المستند **متطابقة حقلاً بحقل** مع مخرجات الحزمة (المحرّك يعيد `original_text`؛ والتقرير يستبدله بـ`index`):

```python
from aranorm import corpus_entities, analyze_entities

doc = corpus_entities(corpus).documents[2]
engine = analyze_entities(corpus[2])
{k: v for k, v in doc.to_dict().items() if k != "index"} == {k: v for k, v in engine.to_dict().items() if k != "original_text"}
# True — المدعومة وby_type وentity_count وكل إحصاءات الأنواع وcoverage_ratio متطابقة حقلاً بحقل
```

عدم الانحراف مقفول ضد الانحدار في مجموعة الاختبارات (`tests/test_corpus_entities.py::TestCorpusEntitiesZeroDrift`).

## 5. النوع المسيطر وقاعدة التكافؤ وقاعدة الصدق

**قاعدة التكافؤ القانونية.** عندما تحمل عدة أنواع العدد نفسه من الإشارات، يُحسم `dominant_type` لـ**النوع القانوني الأسبق** (`person` قبل `location` قبل `organization` قبل `money` قبل `date` قبل `phone`):

```python
tie = corpus_entities([
    "اجتمع المدير أحمد محمود مع الوفد",      # person
    "زار الوفد القاهرة صباح أمس",            # location
    "أعلنت وزارة الصحة عن الخطة",            # organization
    "الاجتماع يوم الاثنين",                  # بلا دليل
])
tie.type_counts
# {'person': 1, 'location': 1, 'organization': 1, 'money': 0, 'date': 0, 'phone': 0}
tie.dominant_type                         # 'person' — النوع القانوني الأسبق يفوز بتكافؤ 1-1-1
```

`most_entities` هو أغنى مستند ذي دليل (الفهرس الأسبق يفوز بالتعادل؛ و`None` حين لا يحمل أي مستند دليلاً). والمستند بلا أي كيان يُبلَّغ **بلا دليل كياني** — لا يُخترع له شيء، والتوصيات توجِّه حتمياً:

```python
tie.recommendations
# ['1 document(s) carry no entity evidence — review them individually with analyze_entities().',
#  'Mixed-type corpus — route documents by their type_counts, group same-theme documents with cluster(), or rank mentions with search().']
```

كتالوج التوصيات الكامل (كل قاعدة حتمية):

```python
corpus_entities(["زار الوفد الرياض اليوم", "التقى الوزير الدوحة صباح أمس", "اجتماع القاهرة الشهر القادم"]).recommendations
# ['The corpus carries only "location" entities — route it as a uniform-type collection or inspect the spans with search().']

corpus_entities(["اجتمع أحمد محمود مع فريق التطوير", "أرسل أحمد محمود التقرير أمس", "الاجتماع يوم الاثنين"]).recommendations
# ['1 document(s) carry no entity evidence — review them individually with analyze_entities().',
#  'The corpus carries only "person" entities — route it as a uniform-type collection or inspect the spans with search().',
#  'The corpus centers on person entities — consider redact() to scrub personal names before publishing or sharing the corpus.']

corpus_entities(["استثمرت الشركة 5 مليون دولار في المشروع", "كانت الخسائر 2 مليون دولار الشهر الماضي"]).recommendations
# ['The corpus carries only "money" entities — route it as a uniform-type collection or inspect the spans with search().',
#  'The corpus centers on monetary amounts — cross-check the reporting period with timeline() before drawing conclusions.']

corpus_entities(["الاجتماع يوم الاثنين", "لا شيء جديد اليوم"]).recommendations
# ['No entities found in any document — the texts may be generic prose or mention names, places and organizations outside the built-in dictionaries; verify with analyze_entities() on individual documents.']
```

## 6. corpus_entities() مقابل entities() مقابل extract() مقابل cluster()

| السطح | النطاق | السؤال |
| --- | --- | --- |
| `entities(text)` / `analyze_entities(text)` | نص واحد | المدعومة المطبوعة في مستند واحد |
| `corpus_entities(texts)` | مجموعة | مدعومة كل مستند + مجاميع الأنواع على مستوى المجموعة، ترتيب الإشارات، النوع المسيطر، نقطة الفرز |
| `extract(text, *kinds)` | نص واحد | الأنواع السطحية الثمانية (`urls` و`emails` و`html` و`mentions` و`hashtags` و`emojis` و`arabizi` و`numbers`) كسجلات منفصلة |
| `cluster(texts)` | مجموعة | مجموعات مفرداتية فوق كلمات الموضوع القانونية — موضوعية لا كيانية |

اربطها: `corpus_entities()` توجِّه، و`entities()`/`extract()` تفحص مستنداً واحداً، و`redact()` يخفي، و`cluster()` تجمع موضوعياً، و`search()` ترتب داخل المسار.

## 7. التحقق والمدخلات الفارغة

العقد نفسه المعتمد في نداءات المجموعة الأخرى — النص المفرد مرفوض، والأعضاء غير النصية ترفع خطأ باسم الفهرس، والمتكرر الفارغ تقرير صفري صالح:

```python
corpus_entities("نص واحد مفرد")
# InvalidTextError: corpus_entities() expects an iterable of str documents, got a single str

corpus_entities(["نص سليم", 123])
# InvalidTextError: document at index 1 is int, expected str

empty = corpus_entities([])
empty.texts_count                         # 0
empty.type_counts
# {'person': 0, 'location': 0, 'organization': 0, 'money': 0, 'date': 0, 'phone': 0}
empty.dominant_type                       # None
empty.most_entities                       # None
empty.summary()                           # 'Empty corpus.'
```

## 8. تسلسل JSON

```python
payload = report.to_dict()
sorted(payload)
# ['documents', 'dominant_type', 'dominant_type_count', 'evidenced', 'most_entities',
#  'recommendations', 'texts_count', 'top_entities', 'type_counts', 'unevidenced']
report.to_json()                          # سلسلة JSON متطابقة بايت-بايت لكل مجموعة في كل العمليات
report.documents[0].to_dict()
# {'index': 0,
#  'entities': [{'text': 'أحمد محمود', 'start': 13, 'end': 23, 'entity_type': 'person', 'confidence': 0.75},
#               {'text': 'القاهرة', 'start': 42, 'end': 49, 'entity_type': 'location', 'confidence': 0.8},
#               {'text': '10 مليون دولار', 'start': 58, 'end': 72, 'entity_type': 'money', 'confidence': 0.9}],
#  'by_type': {'person': [...], 'location': [...], 'money': [...]},
#  'entity_count': 3, 'person_count': 1, 'location_count': 1, 'organization_count': 0,
#  'money_count': 1, 'date_count': 0, 'phone_count': 0,
#  'coverage_ratio': 0.40789473684210525}
```

## 9. جلسة CLI

```console
$ cat news.txt
اجتمع المدير أحمد محمود مع وفد المنظمة في القاهرة لمناقشة 10 مليون دولار دعم
أعلنت وزارة الصحة عن خطة طوارئ جديدة بالتعاون مع منظمة الصحة العالمية
زار الوفد القاهرة صباح أمس والتقى وزير الخارجية
استثمرت الشركة 5 مليون دولار في مشروع جديد بالدوحة
تواصل معنا على الرقم ٠٥٥٥١٢٣٤٥٦ لأي استفسار
الاجتماع الدوري يوم الاثنين القادم

$ aranorm entitiesreport -f news.txt
Documents        : 6
Dominant type    : location (3 mention(s))
Triage entry     : most entities #0
Evidenced        : 5 + 1 without entity evidence
Type totals      :
  person      : 1
  location    : 3
  organization: 2
  money       : 2
  date        : 0
  phone       : 1
Top entities     :
  القاهرة                        [location] x2 docs: [0, 2]
  أحمد محمود                     [person] x1 docs: [0]
  10 مليون دولار                 [money] x1 docs: [0]
  وزارة الصحة                    [organization] x1 docs: [1]
  منظمة الصحة العالمية           [organization] x1 docs: [1]
  5 مليون دولار                  [money] x1 docs: [3]
  الدوحة                         [location] x1 docs: [3]
  ٠٥٥٥١٢٣٤٥٦                    [phone] x1 docs: [4]
Documents        :
  #0 — 3 entity(ies): أحمد محمود [person], القاهرة [location], 10 مليون دولار [money]
  #1 — 2 entity(ies): وزارة الصحة [organization], منظمة الصحة العالمية [organization]
  #2 — 1 entity(ies): القاهرة [location]
  #3 — 2 entity(ies): 5 مليون دولار [money], الدوحة [location]
  #4 — 1 entity(ies): ٠٥٥٥١٢٣٤٥٦ [phone]
  #5 — 0 entity(ies)
Recommendations  :
  - 1 document(s) carry no entity evidence — review them individually with analyze_entities().
  - Mixed-type corpus — route documents by their type_counts, group same-theme documents with cluster(), or rank mentions with search().
Summary          : Entities: 6 text(s) — dominant type "location" (3 mention(s)); 5 with entities + 1 without entity evidence.
```

`--json` يطبع الحمولة كاملة مع صدى `"texts"` لمستندات المدخل (لا انحراف مع API). الملف المفقود يخرج برمز 1 والسبب على stderr؛ والأسطر الفارغة تُتخطى.

## 10. وصفات

**RAG موجَّه بالكيانات.** وزّع المجموعة على أنواع الكيانات ثم رتّب داخل كل مسار بـ`search()`:

```python
from aranorm import corpus_entities, search

by_type = {}
for doc, text in zip(report.documents, corpus):
    for span in doc.entities:
        by_type.setdefault(span["entity_type"], set()).add(text)
sorted(by_type)                           # ['location', 'money', 'organization', 'person', 'phone']
locs = list(by_type["location"])
len(locs)                                 # 3

hits = search(locs, "القاهرة")
[(h.index, round(h.score, 4)) for h in hits.hits]   # [(2, 0.5232), (1, 0.4053)]
hits.matched_docs                         # 2
hits.hits[0].snippet                      # 'زار الوفد القاهرة صباح أمس والتقى وزير الخارجية'
```

**بوابة الخصوصية قبل النشر.** المجموعة المسيطرة على أشخاص خطر نشر — التوصية تسمّي الأداة التالية؛ و`redact()` يخفي الأنواع السطحية (`numbers` و`mentions` و`emails` و`urls`) بينما `analyze_entities()` تحدد مدعومة الأشخاص للمراجعة اليدوية:

```python
person_docs = [t for doc, t in zip(report.documents, corpus) if doc.person_count > 0]
person_docs                               # ['اجتمع المدير أحمد محمود مع وفد المنظمة في القاهرة لمناقشة 10 مليون دولار دعم']
```

**بذرة الرسم المعرفي.** `top_entities` جدول عُقد جاهز: أزواج `(الشكل، النوع)` مع عدّ إشاراتها وفهارس مستنداتها هي بالضبط الكيانات المرشحة للرسم ومستنداتها الداعمة.

**فحص تقاطعي: المال × الفترة.** المجموعة المسيطرة على المال تُقرأ مقابل فترة التغطية — التوصية توجِّه إلى `timeline()` التي تبني المدى الزمني للمجموعة في استدعاء واحد.

## 11. ملاحظات لوكلاء الذكاء الاصطناعي

- الاستيراد مرة واحدة: `from aranorm import corpus_entities` — استدعاء واحد على أي مكرّر من مستندات `str` (قائمة أو مولّد أو أسطر ملف).
- لا انحراف: حقول كل مستند مطابقة حقلاً بحقل مع `analyze_entities(doc).to_dict()` (ناقص `original_text` المعاد، زائد `index`)؛ لا تعِد بناء التجميع بحلقات `analyze_entities` يدوياً — تجميعات المجموعة (`type_counts` و`top_entities` و`dominant_type` و`most_entities` و`evidenced`/`unevidenced`) محسوبة حتمياً سلفاً.
- `type_counts` بترتيب الأنواع القانوني الثابت بغض النظر عن المدخل؛ و`top_entities` تنازلياً بالعدّ مع تعادلات أول ظهور. عامل `dominant_type` كميل لا كحقيقة — افحص `dominant_type_count` ومجاميع الأنواع قبل التصرف.
- `most_entities` **فهرس في قائمة المدخل** (أو `None` حين لا يحمل أي مستند دليلاً) — اربطه بـ`report.documents[idx]`.
- الانقسام `evidenced` / `unevidenced` على دليل المدعومة المكتشفة: المستند بلا كيانات *بلا دليل كياني*، لا يُخترع له شيء.
- المجموعة المسيطرة على أشخاص تضيف توصية إخفاء PII بـ`redact()`؛ والمسيطرة على المال توجِّه إلى فحص تقاطعي للفترة بـ`timeline()`.
- `InvalidTextError` للنص المفرد (مرِّر قائمة بعنصر واحد) أو للأعضاء غير النصية (الخطأ يسمّي الفهرس).
- المتكررات الفارغة صالحة وتنتج التقرير الصفري الصادق (مع هيكل `type_counts` القانوني الصفري)؛ لا استثناء يجب اصطياده حول المدخلات الفارغة.
- `report.summary()` وصف حتمي بسطر واحد آمن للسجلات وآثار الوكلاء.
- أمر CLI ‏`aranorm entitiesreport -f FILE [--json]` يمر عبر السطح نفسه — مخرج JSON يساوي `to_dict()` مع صدى `"texts"`.

## 12. أسئلة شائعة

**هل تستخدم corpus_entities() نموذجاً؟**
لا. تشغّل محرك NER القاعدي المدمج (`EntityAnalyzer` بكواشفه الستة — `person` و`location` و`organization` و`money` و`date` و`phone` — فوق علامات الألقاب والقواميس البذرية والأنماط النظامية) على كل مستند — بلا نماذج ولا شبكة، حتمي بالكامل.

**لماذا لم يظهر اسم الشخص؟**
كشف الأشخاص قاعدي: يطابق علامات الألقاب (`الوزير` و`الدكتور`...) متبوعة بـ1–6 رموز اسم تنتهي عند أداة ربط أو ترقيم جملة، واسمنَيْن معروفين متتاليين، وقاموساً بذرياً. الاسم المجرّد بلا لقب واسم أول معروف قد يمرّ دون كشف — وسّع عبر `entities(text, location_override=…, organization_override=…)` لكل مستند أو تحقق بـ`analyze_entities()`.

**ما الذي يُحتسب في dominant_type — المدعومة أم المستندات؟**
الإشارات. `type_counts` و`dominant_type_count` تُحسبان على إشارات الكيانات عبر المجموعة؛ أما `evidenced`/`unevidenced` فتُحسبان على المستندات. بضعة مستندات غنية بالكيانات يمكنها أن تسيطر على مجاميع الإشارات دون أن تفوز انقسام المستندات — اقرأ الطبقتين.

**لماذا النوع المسيطر في مستندي ليس المسيطر في المجموعة؟**
طبقتان مختلفتان: `dominant_type` على التقرير هو أكثر *نوع كيان تكراراً عبر كل الإشارات*؛ والإحصاءات لكل مستند في `documents[i]`. اقرأ الطبقتين.

**هل التقرير حتمي؟**
نعم — بلا نماذج ولا عشوائية؛ المجموعة نفسها تعيد `to_json()` متطابقاً بايت-بايت في كل العمليات (مقفل بالاختبارات تحت ثلاث قيم `PYTHONHASHSEED`).

**كيف تختلف عن batch()؟**
`batch()` تطبّع وتشخّص كل مستند (الجودة والقراءة ومزج اللغة) بلا طبقة كيانات؛ و`corpus_entities()` هي الرؤية الكيانية للمجموعة فوق محرك الكيانات الدقيق.
