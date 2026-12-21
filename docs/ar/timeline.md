# الخط الزمني للمجموعات النصية بنداء واحد — `timeline()`

> **منذ 1.53.0.** نداء واحد يجيب عن السؤال الزمني الذي يطرحه كل أرشيف إخباري وطابور تذاكر وخط أنابيب توجيه RAG عن أي مجموعة واردة: **من أي فترة زمنية جاء كل مستند، وما المدى الزمني الذي تغطيه المجموعة، وأي المستندات بلا دليل تاريخي إطلاقاً؟**

يعيد السطح استخدام المحرك الدقيق الذي كشفته حزمة التواريخ دائماً — `DateAnalyzer` بأنماطه الهجرية والميلادية والرقمية — بـ**صفر انحراف**: الأدلة لكل مستند داخل التقرير مطابقة حقلاً بحقل لخرج `analyze_dates(text)` لكل مستند. وفوق تلك الأدلة يضيف ما لم تحسبه الحزمة يوماً في تقرير واحد: توزيعات السنوات والشهور بترتيب زمني تصاعدي، ومدى أقدم/أحدث تاريخ ميلادي بصيغة ISO، وسنة الذروة، والتقسيم الصادق بين الموثَّق بتاريخ وبلا دليل تاريخي.

## المحتويات

- [1. لماذا سطح خط زمني للمجموعات](#1-لماذا-سطح-خط-زمني-للمجموعات)
- [2. البدء السريع](#2-البدء-السريع)
- [3. قراءة التقرير](#3-قراءة-التقرير)
- [4. صفر انحراف مع حزمة التواريخ](#4-صفر-انحراف-مع-حزمة-التواريخ)
- [5. سنة الذروة وقاعدة التعادل وقاعدة الصدق](#5-سنة-الذروة-وقاعدة-التعادل-وقاعدة-الصدق)
- [6. timeline() مقابل dates() وcorpus_topics() وcluster()](#6-timeline-مقابل-dates-وcorpus_topics-وcluster)
- [7. التحقق والمدخلات الفارغة](#7-التحقق-والمدخلات-الفارغة)
- [8. تسلسل JSON](#8-تسلسل-json)
- [9. جلسة سطر الأوامر](#9-جلسة-سطر-الأوامر)
- [10. وصفات](#10-وصفات)
- [11. ملاحظات لوكلاء الذكاء الاصطناعي](#11-ملاحظات-لوكلاء-الذكاء-الاصطناعي)
- [12. أسئلة شائعة](#12-أسئلة-شائعة)

## 1. لماذا سطح خط زمني للمجموعات

حزمة التواريخ (`dates()` و`analyze_dates()` و`DateAnalyzer.analyze_batch()`) تجيب عن سؤال واحد لكل **نص مفرد**: ما التواريخ التي يحويها هذا النص؟ ولم تحسب يوماً أي شيء عن **المجموعة**. ومع ذلك يحتاج كل خط استيعاب أرشيفي الإجابة على مستوى الكوربوس في تقرير واحد حتمي:

- ما الفترة الزمنية التي تغطيها هذه المجموعة (الأقدم ← الأحدث)؟
- أي السنوات والشهور تحمل أكثر المحتوى المؤرَّخ (أين يجب أن يتركز الاسترجاع)؟
- أي المستندات **بلا دليل تاريخي إطلاقاً** (التقسيم الصادق)؟

يحسب `timeline(texts)` الطبقات الثلاث في نداء واحد — أدلة لكل مستند، وتوزيعات للمجموعة، وقائمة توصيات توجيه حتمية — بلا نماذج ولا شبكة ولا عشوائية.

## 2. البدء السريع

```python
from aranorm import timeline

corpus = [
    "أعلنت الوزارة في 15 مارس 2024 عن خطة جديدة للطاقة المتجددة",
    "وصل الحجاج في 10 محرم 1446هـ إلى المدينة المنورة",
    "أقيم المؤتمر في 2023/11/02 بحضور رسمي واسع",
    "انطلقت البطولة يوم 5 يناير 2025 على الملاعب المحلية",
    "نشر التقرير السنوي في 2024/06/18 بعد مراجعة شاملة",
    "شكراً لكم على المتابعة",
]

report = timeline(corpus)
report.texts_count          # 6
report.total_dates          # 5
report.year_counts          # {'1446': 1, '2023': 1, '2024': 2, '2025': 1}
report.month_counts         # {'2023-11': 1, '2024-03': 1, '2024-06': 1, '2024-07': 1, '2025-01': 1}
report.earliest             # '2023-11-02'
report.latest               # '2025-01-05'
report.peak_year            # '2024'
report.peak_count           # 2
report.dated, report.undated  # (5, 1)
report.summary()
# 'Timeline: 6 text(s) — 5 date(s) across 4 year(s), spanning 2023-11-02 to 2025-01-05; peak year 2024 (2); 5 dated + 1 without date evidence.'
```

كل القيم أعلاه ملتقطة من تنفيذ حقيقي على النسخة 1.53.0.

## 3. قراءة التقرير

| الحقل | المعنى |
| --- | --- |
| `texts_count` | عدد المستندات في المدخل |
| `documents` | `TimelineDoc` واحد لكل مستند بترتيب الإدخال |
| `total_dates` | عدد **وقعات** التواريخ عبر الكوربوس (المستند الذي يذكر تاريخين يصوّت مرتين) |
| `year_counts` | `"YYYY" -> عدد الوقعات`، المفاتيح **بترتيب زمني تصاعدي** |
| `month_counts` | `"YYYY-MM" -> عدد الوقعات` من تواريخ ISO الميلادية، المفاتيح تصاعدية |
| `earliest` / `latest` | أقدم/أحدث تاريخ ميلادي بصيغة ISO (`None` إن لم يُحلَّ أي تاريخ) |
| `peak_year` / `peak_count` | السنة الحاملة لأكثر عدد من الوقعات؛ التعادل يُحسم **للسنة الأسبق** |
| `dated` / `undated` | المستندات الموثَّقة بتاريخ واحد على الأقل مقابل بلا أي دليل تاريخي |
| `recommendations` | توصيات توجيه حتمية قابلة للتنفيذ |

كل `TimelineDoc` يحمل: `index` و`date_count` و`hijri_count` و`gregorian_count` و`numeric_count` و`calendars` (الأنواع المميزة مرتبة) و`years` (السنوات المحلولة المميزة مرتبة) و`iso_dates` (سلاسل ISO الميلادية بترتيب الظهور).

**تقويم واحد، منظوران.** التاريخ الهجري في المستند رقم 1 يصوّت **بسنته الهجرية** (`1446`) في `year_counts`، بينما تحويله الميلادي (`2024-07-17`) يغذي `month_counts` و`earliest`/`latest` والمدى. التقرير لا يحول سنة هجرية صامتة إلى ميلادية — كل طبقة تعلن أساسها:

```python
report.year_counts["1446"]      # 1 — السنة الهجرية نفسها
report.month_counts["2024-07"]  # 1 — التحويل الميلادي
report.documents[1].years       # [1446]
report.documents[1].iso_dates   # ['2024-07-17']
```

## 4. صفر انحراف مع حزمة التواريخ

يمرّ كل مستند عبر محرك `DateAnalyzer` الافتراضي الدقيق — المحرك نفسه خلف `analyze_dates()` وأمر `dates` في سطر الأوامر. حقول المستند **مطابقة حقلاً بحقل** لخرج الحزمة:

```python
from aranorm import timeline, analyze_dates

text = corpus[1]
doc = timeline(corpus).documents[1]
engine = analyze_dates(text)
doc.date_count == engine.date_count      # True
doc.years == engine.years                # True
doc.iso_dates == engine.iso_dates        # True
doc.calendars == engine.calendars        # True
```

صفر الانحراف مقفول بانحدار في حزمة الاختبارات (`tests/test_timeline.py::TestTimelineZeroDrift`).

## 5. سنة الذروة وقاعدة التعادل وقاعدة الصدق

**قاعدة التعادل.** حين تحمل سنتان العدد نفسه من الوقعات تُحسم `peak_year` **للسنة الأسبق** — تُبنى التوزيعات بترتيب زمني تصاعدي ويُبقي المسح على أول أقصى:

```python
tie = timeline([
    "بدأ العمل في 2024/01/05",
    "أُغلق المشروع في 2024/12/20",
    "اجتمع الفريق في 2023/06/01",
    "عاد المسار في 2023/07/15",
])
tie.year_counts   # {'2023': 2, '2024': 2}
tie.peak_year     # '2023'
tie.peak_count    # 2
```

**العدّ بالوقعات.** تحسب `year_counts` وقعات التواريخ لا المستندات. المستند الواحد الذي يذكر 2024 مرتين يصوّت مرتين:

```python
one = timeline(["بدأ في 2024/01/05 وأنتهى في 2024/12/20"])
one.year_counts     # {'2024': 2}
one.total_dates     # 2
one.documents[0].years  # [2024] — مميزة لكل مستند
```

**التقسيم الصادق.** المستند بلا أي تاريخ مكتشف يُبلَّغ *بلا دليل تاريخي* — لا يُخترع له تاريخ ولا يُعوَّض بمتوسط المجموعة:

```python
report.undated  # 1 — المستند رقم 5 («شكراً لكم على المتابعة») بلا دليل تاريخي
```

التوصيات توجّه الخطوة التالية بشكل حتمي:

```python
timeline(corpus).recommendations
# ['1 document(s) carry no date evidence — review them individually with analyze_dates().',
#  'Wide temporal span (1446-2025) — bucket documents by year from year_counts, drill into months with month_counts, or group same-period documents with cluster().']
```

والكوربوس ذو الفترة الواحدة يحصل على التوجيه المعاكس:

```python
sp = timeline([corpus[0], corpus[4], corpus[5]])
sp.summary()
# 'Timeline: 3 text(s) — 2 date(s) across 1 year(s), spanning 2024-03-15 to 2024-06-18; peak year 2024 (2); 2 dated + 1 without date evidence.'
sp.recommendations
# ['1 document(s) carry no date evidence — review them individually with analyze_dates().',
#  'The whole corpus sits in one year (2024) — route it as a single-period collection or diversify the corpus.']
```

والتاريخ بلا سنة قابلة للحل (اسم شهر فقط) يُبلَّغ كما هو ولا يُسقط:

```python
m = timeline(["الاجتماع يوم 15 مارس"])
m.total_dates   # 1
m.year_counts   # {}
m.summary()
# 'Timeline: 1 text(s) — 1 date(s) found but no resolvable year; 1 dated + 0 without date evidence.'
```

## 6. timeline() مقابل dates() وcorpus_topics() وcluster()

| السطح | السؤال | النطاق |
| --- | --- | --- |
| `dates()` / `analyze_dates()` | ما التواريخ التي يحويها هذا النص؟ | نص واحد |
| **`timeline()`** | من أي فترة جاء كل مستند، وما مدى المجموعة، ومن بلا تاريخ؟ | المجموعة كاملة |
| `corpus_topics()` | عن ماذا يتحدث كل مستند، وإلى أذا تميل المجموعة؟ | المجموعة كاملة |
| `cluster()` | إلى أي مجموعات مميزة تتقسم هذه المجموعة؟ | المجموعة كاملة |
| `search()` | أي المستندات تطابق هذا الاستعلام، الأفضل أولاً؟ | المجموعة + الاستعلام |

تتكامل الأسطح: `corpus_topics()` يوجّه **بالموضوع**، و`timeline()` يوجّه **بالزمن**، و`cluster()` يوجّه **بالمفردات**، و`search()` يرتّب داخل المسار.

## 7. التحقق والمدخلات الفارغة

عقد التحقق مطابق لـ`batch()` و`dedupe()` و`search()` و`cluster()` و`corpus_topics()`:

```python
timeline([])            # صالح — تقرير فارغ، summary() == 'Empty corpus.'
timeline(iter([]))      # المولدات مقبولة
timeline("نص واحد")     # InvalidTextError: timeline() expects an iterable of str documents, got a single str
timeline(["نص", 5])     # InvalidTextError: document at index 1 is int, expected str
```

```python
empty = timeline([])
empty.texts_count       # 0
empty.year_counts       # {}
empty.peak_year         # None
empty.recommendations   # []
empty.summary()         # 'Empty corpus.'
```

## 8. تسلسل JSON

يعيد `to_dict()` قاموساً بسيطاً قابلاً للتسلسل، ويكون `to_json()` متطابقاً بايت-بايت لكل مجموعة عبر العمليات (مقفول بانحدار تحت ثلاث قيم من `PYTHONHASHSEED`):

```python
import json
payload = json.loads(timeline(corpus).to_json())
sorted(payload)
# ['dated', 'documents', 'earliest', 'latest', 'month_counts', 'peak_count',
#  'peak_year', 'recommendations', 'texts_count', 'total_dates', 'undated', 'year_counts']
payload["peak_year"] == timeline(corpus).peak_year   # True
```

## 9. جلسة سطر الأوامر

```console
$ cat corpus.txt
أعلنت الوزارة في 15 مارس 2024 عن خطة جديدة للطاقة المتجددة
وصل الحجاج في 10 محرم 1446هـ إلى المدينة المنورة
أقيم المؤتمر في 2023/11/02 بحضور رسمي واسع
انطلقت البطولة يوم 5 يناير 2025 على الملاعب المحلية
نشر التقرير السنوي في 2024/06/18 بعد مراجعة شاملة
شكراً لكم على المتابعة

$ aranorm timeline -f corpus.txt
Documents        : 6
Total dates      : 5 (5 dated + 1 without date evidence)
Span             : 2023-11-02 to 2025-01-05
Peak year        : 2024 (2 date(s))
Year counts      :
  1446: 1
  2023: 1
  2024: 2
  2025: 1
Month counts     :
  2023-11: 1
  2024-03: 1
  2024-06: 1
  2024-07: 1
  2025-01: 1
Documents        :
  #0 — 1 date(s) years: [2024] iso: [2024-03-15]
  #1 — 1 date(s) years: [1446] iso: [2024-07-17]
  #2 — 1 date(s) years: [2023] iso: [2023-11-02]
  #3 — 1 date(s) years: [2025] iso: [2025-01-05]
  #4 — 1 date(s) years: [2024] iso: [2024-06-18]
  #5 — 0 date(s) years: - iso: [no date evidence]
Recommendations  :
  - 1 document(s) carry no date evidence — review them individually with analyze_dates().
  - Wide temporal span (1446-2025) — bucket documents by year from year_counts, drill into months with month_counts, or group same-period documents with cluster().
Summary          : Timeline: 6 text(s) — 5 date(s) across 4 year(s), spanning 2023-11-02 to 2025-01-05; peak year 2024 (2); 5 dated + 1 without date evidence.
```

يطبع `--json` الحمولة الكاملة مع صدى `"texts"` لمستندات المدخل (صفر انحراف مع الواجهة البرمجية). الملف المفقود يخرج برمز 1 والسبب على stderr، والأسطر الفارغة تُتخطى.

## 10. وصفات

**استرجاع RAG موجَّه بالزمن.** دلوّ الكوربوس بالسنة من الخط الزمني، ثم رتّب داخل كل فترة بـ`search()`:

```python
from aranorm import timeline, search

report = timeline(corpus)
by_year = {}
for doc, text in zip(report.documents, corpus):
    for iso in doc.iso_dates:
        by_year.setdefault(iso[:4], []).append(text)
sorted(by_year)                      # ['2023', '2024', '2025']

hits = search(by_year["2024"], "خطة الطاقة")
[(h.index, round(h.score, 4)) for h in hits.hits]   # [(0, 0.9079)]
hits.matched_docs                    # 1
```

**بوابة جودة قبل الاستيعاب.** نسبة `undated` المرتفعة إشارة مستندات فقيرة البيانات الوصفية — راجعها بـ`analyze_dates()` أو أغنِها قبل الفهرسة.

**مصفوفة موضوع × زمن.** ادمج `corpus_topics()` و`timeline()` لتجيب «ما الذي كُتب عن *الرياضة* في *2024*؟» بلا أي نموذج خارجي.

## 11. ملاحظات لوكلاء الذكاء الاصطناعي

- استورد مرة واحدة: `from aranorm import timeline` — نداء واحد فوق أي iterable من `str` (قائمة، مولد، أسطر ملف).
- صفر انحراف: حقول كل مستند تساوي `analyze_dates(doc)` حقلاً بحقل؛ لا تعِد بناء التجميع فوق حلقات `analyze_dates` — تجميعات الكوربوس (`year_counts` و`month_counts` و`earliest`/`latest` و`peak_year` و`dated`/`undated`) محسوبة أصلاً بشكل حتمي.
- التوزيعات قواميس بترتيب زمني تصاعدي؛ مفاتيح JSON سلاسل (`"2024"`)، والتاريخ الهجري يصوّت بسنته في `year_counts` بينما `month_counts`/`earliest`/`latest` تستخدم ISO الميلادي.
- `peak_year is None` يعني إما كوربوس فارغاً أو لا سنة محلولة — تحقق من `texts_count` و`total_dates` قبل التفسير.
- `InvalidTextError` عند تمرير `str` مفرد (مرر قائمة بعنصر واحد) أو عناصر غير نصية (يذكر الخطأ الفهرس).
- المدخلات الفارغة صالحة وتنتج تقرير الصفر الصادق؛ لا استثناء يُلتقط حول مدخل فارغ.
- `report.summary()` وصف حتمي بسطر واحد آمن للسجلات وآثار الوكلاء.
- أمر CLI `aranorm timeline -f FILE [--json]` يمر عبر السطح نفسه — خرج JSON يساوي `to_dict()` زائد صدى `"texts"`.

## 12. أسئلة شائعة

**هل يحوّل timeline() السنوات الهجرية إلى ميلادية في التوزيعات؟**
لا. تحسب `year_counts` سنة كل تاريخ بتقويمه الخاص (التاريخ الهجري يصوّت بسنته الهجرية مثل `1446`)؛ بينما تستخدم `month_counts` و`earliest` و`latest` التحويلات الميلادية بصيغة ISO. والطبقتان تُبلَّغان جنباً إلى جنب.

**ما الذي يُحتسب في peak_year — المستندات أم التواريخ؟**
وقعات التواريخ. المستند الذي يذكر تاريخين في 2024 يصوّت مرتين في `year_counts`، بينما تسرد `TimelineDoc.years` كل سنة مرة واحدة.

**لماذا التاريخ بلا سنة (مثل «15 مارس») غائب عن التوزيعات؟**
ما زال محسوباً في `total_dates` ويظهر كدليل تاريخي لمستنده؛ ليس له دلو سنة فحسب. ويلخصه السطر عبر صيغة «بلا سنة قابلة للحل» بدل إسقاطه.

**هل التقرير حتمي؟**
نعم — بلا نماذج ولا عشوائية؛ المجموعة نفسها تنتج `to_json()` متطابقاً بايت-بايت في كل عملية (مقفول بانحدار تحت ثلاث قيم من `PYTHONHASHSEED`).

**ما الفرق عن batch()؟**
يعمل `batch()` على تطبيع وتوصيف كل مستند (الجودة والقراءة ومزيج اللغة) بلا طبقة زمنية؛ و`timeline()` هو المنظور الزمني على مستوى الكوربوس فوق محرك التواريخ الدقيق نفسه.
