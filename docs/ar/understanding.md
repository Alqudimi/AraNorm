# سطح الفهم الأحادي — `entities()` و `topics()`

**AraNorm الإصدار 1.36.0** · `entities()` · `topics()` · `EntityAnalysisResult` · `EntitySpan` · `TopicClassificationResult` · `TopicScore` · `analyze_entities()` / `analyze_topics()` · أوامر السطر `aranorm entities` / `aranorm topics`

أشهر سؤالين للفهم عن أي نص عربي — «مَن ذُكر؟ وأين؟ ومتى؟ كم؟» و«ما موضوع هذا النص؟» — أصبح لهما جوابان باستدعاء واحد. المحركان موجودان في AraNorm منذ إصدارات طويلة (`EntityAnalyzer` و`TopicClassifier` وأمرا السطر `entities` / `topics` واللقطتان الأحاديتان `analyze_entities` / `analyze_topics`) — لكن حتى الإصدار 1.36.0 لم يكن ثمة استيراد أحادي على المستوى العليا. سطح الفهم يسد هذه الفجوة:

```python
from aranorm import entities, topics

r = entities(text)
r.entities            # سجلات كيانات قابلة للعنونة بالإزاحات
r.by_type["person"]   # عروض مجمّعة لكل صف
r.person_count        # عدّادات لكل صف (6 صفوف)

t = topics(text)
t.primary_topic       # "sport" / "legal" / "economy" / ...
t.confidence          # فجوة أعلى نتيجتين مطبّعة في [0.0, 1.0]
t.top_topics          # أسماء أفضل ثلاثة مواضيع
```

> **173 تصديراً عاماً مسمىً** · حتمي وبلا اتصال · بلا نماذج ولا شبكة ولا
> عشوائية · المدخل نفسه → النتيجة نفسها · التكلفة النموذجية أقل من
> ملّي ثانية لشاشة نص

**تنفيذ واحد، ثلاث بوابات، صفر انحراف.** يمرّر الإصدار 1.36.0 معالجَي
أمرَي السطر `entities` و`topics` عبر السطح الجديد: `entities()` /
`topics()` (استيراد علوي)، و`analyze_entities()` / `analyze_topics()`
(لقطتان أحاديتان)، و`aranorm entities` / `aranorm topics` (سطر الأوامر)
— الجميع يستدعي المحركين نفسهما بالضبط ولا يمكن أن يختلفوا.

---

## المحتويات

1. [لماذا سطح الفهم](#1-لماذا-سطح-الفهم)
2. [بداية سريعة](#2-بداية-سريعة)
3. [كشف الكيانات: ستة صفوف](#3-كشف-الكيانات-ستة-صفوف)
4. [الإزاحات وby_type والتغطية](#4-الإزاحات-وby_type-والتغطية)
5. [تصنيف الموضوعات والثقة](#5-تصنيف-الموضوعات-والثقة)
6. [سجلات النتيجة و JSON](#6-سجلات-النتيجة-و-json)
7. [سطر الأوامر `aranorm entities` / `aranorm topics`](#7-سطر-الأوامر-aranorm-entities--aranorm-topics)
8. [الأخطاء المحتملة](#8-الأخطاء-المحتملة)
9. [وصفات مع بقية العدة](#9-وصفات-مع-بقية-العدة)
10. [لوكلاء الذكاء الاصطناعي](#10-لوكلاء-الذكاء-الاصطناعي)
11. [أسئلة متكررة](#11-أسئلة-متكررة)

---

## 1. لماذا سطح الفهم

- **«مَن/ماذا/أين» و«في ماذا» أسئلة منتجات حقيقية.** خطوط أخبار
  الجهات الإعلامية، وإثراء أنظمة إدارة العملاء، وفهرسة أنظمة RAG،
  وفحوص الامتثال — كلها تحتاج إلى *إيجاد* الأشخاص والأماكن والمبالغ
  وأرقام الهواتف في النص، وتمرير كل مستند حسب موضعه — دون بناء منظومة
  NER من الصفر.
- **حتمي بالبناء.** قواعد وقواميس فقط: لا نماذج عصبية ولا نداءات
  شبكية ولا عشوائية. المقاطع والعدّادات ودرجات الموضوعات دوال خالصة
  للنص المدخل، فالنتائج قابلة للتكرار والتخزين المؤقت وآمنة في البيئات
  بلا شبكة وفي CI.
- **مخرجات كيانات قابلة للعنونة بالإزاحات.** كل كيان يحمل إزاحتي
  `start`/`end` حرفيتين داخل *النص الأصلي*، فتستطيع الأدوات اللاحقة
  تظليل المقاطع أو إخفاؤها دون إعادة كشف.
- **تحقق مُنمّط.** أسماء صفوف كيانات أو موضوعات غير معروفة، ومدخلات
  غير `str`، ومعاملات خارج النطاق — كلها ترفع استثناءات المكتبة
  المُنمّطة (`InvalidTextError` / `ConfigurationError`) — فشل سريع،
  فشل واضح.
- **ثلاث بوابات، محرك واحد.** السطح الأحادي واللقطتان الأحاديتان
  وأمرا السطر يتشاركان `EntityAnalyzer` / `TopicClassifier` — تغيير
  توجيه السطر في 1.36.0 يجعل الانحراف مستحيلاً بنيوياً.

## 2. بداية سريعة

منفَّذ فعلياً على `pip install aranorm` (الإصدار 1.36.0):

```python
>>> from aranorm import entities
>>> r = entities("زار الرئيس القاهرة صباح اليوم والتقى وزير الخارجية "
...              "لبحث استثمارات تتجاوز مليون دولار في مشروع شركة البترول")
>>> r.location_count
1
>>> r.entities[0].text
'القاهرة'
>>> r.entities[0].entity_type
'location'
>>> r.entities[0].confidence
0.8
```

الألقاب + الأسماء وأرقام الهواتف تُستخرج بالطريقة نفسها:

```python
>>> p = entities("أتصل بالدكتور أحمد محمود على الرقم ٠٩٦٦٥٠١٢٣٤٥٦٧ أو عبر البريد")
>>> p.person_count, p.phone_count
(1, 1)
>>> p.entities[0].text
'أحمد محمود'
>>> p.entities[1].text
'٠٩٦٦٥٠١٢٣٤٥٦٧'
```

تصنيف الموضوعات يجيب «في ماذا هذا النص؟» باستدعاء واحد:

```python
>>> from aranorm import topics
>>> t = topics("فاز المنتخب بالمباراة النهائية بعد هدف رائع في الدقيقة الأخيرة")
>>> t.primary_topic
'sport'
>>> t.confidence
1.0
>>> topics("المحامي حضر جلسة المحكمة بعد الاطلاع على القانون والمرافعة أمام القاضي").primary_topic
'legal'
```

المدخل الفارغ حكم صالح لا خطأ:

```python
>>> entities("").entity_count
0
>>> topics("").primary_topic
'general'
>>> topics("").confidence
0.0
```

## 3. كشف الكيانات: ستة صفوف

يكشف `entities()` ستة صفوف من الكيانات (المجموعة العامة
`aranorm.ENTITY_TYPES`):

| الصف | ما يجده | الإشارات النموذجية |
| --- | --- | --- |
| `person` | الأشخاص | علامات الألقاب (السيد، الدكتور، الوزير…) متبوعة برموز أسماء؛ الأسماء الشخصية العربية الشائعة (أحمد، محمد…) |
| `location` | الأماكن | قاموس أولي لمدن ودول معروفة (القاهرة، الرياض…) + امتصاص السوابق الجغرافية (مدينة، جبل، خليج…) |
| `organization` | المؤسسات | قاموس أولي للوزارات والشركات والهيئات الشائعة في النص الإعلامي الفصيح |
| `money` | المبالغ | مبالغ رقمية اختيارياً محاطة بكلمات عملة (ريال، دولار…) |
| `date` | التواريخ | أنماط التقويمين الميلادي والهجري |
| `phone` | الأرقام | أنماط الهواتف الدولية والوطنية |

كل نتيجة هي سجل `EntitySpan` مجمد بحقول `text` و`start` و`end`
و`entity_type` و`confidence` حتمي في `[0.0, 1.0]`. كما يحمل سجل
النتيجة `EntityAnalysisResult` عدّادات لكل صف (`person_count` و
`location_count` و`organization_count` و`money_count` و`date_count`
و`phone_count`) و`coverage_ratio`.

المعاملات:

| المعامل | الافتراضي | المعنى |
| --- | --- | --- |
| `detect_types` | الصفوف الستة كلها | تقييد الكشف إلى مجموعة جزئية؛ الاسم المجهول يرفع `ConfigurationError`. |
| `name_threshold` | `1` | أدنى طول لسلسلة علامة اللقب (بعدد الرموز) لقبول مقطع شخص. |
| `location_override` | `None` | أسماء أماكن إضافية تُدمج في القاموس المدمج. |
| `organization_override` | `None` | أسماء مؤسسات إضافية تُدمج في القاموس المدمج. |

```python
>>> r = entities("أتصل بالدكتور أحمد محمود على الرقم ٠٩٦٦٥٠١٢٣٤٥٦٧ أو زر القاهرة",
...              detect_types=["person", "location"])
>>> r.phone_count
0
>>> r.person_count, r.location_count
(1, 1)
```

## 4. الإزاحات وby_type والتغطية

الإزاحات تعنون *المدخل الأصلي* — تقطيع النص بها يعطي نص المقطع دائماً:

```python
>>> text = "أتصل بالدكتور أحمد محمود على الرقم ٠٩٦٦٥٠١٢٣٤٥٦٧ أو عبر البريد"
>>> m = entities(text).entities[0]
>>> m.start, m.end
(14, 24)
>>> text[m.start : m.end]
'أحمد محمود'
```

يجمّع `by_type` المقاطع نفسها لكل صف، و`coverage_ratio` هو نصيب أحرف
النص المغطاة بالكيانات المكتشفة — إشارة «ما مدى كثافة هذا المستند
بالكيانات» لقرارات الفهرسة.

## 5. تصنيف الموضوعات والثقة

يقيّم `topics()` معجم كل موضوع مدمج مقابل المستند ويرتب الموضوعات
حسب الأدلة المتراكمة. تسرد المجموعة العامة `aranorm.ALL_TOPICS`
الثلاثةَ عشرَ عنواناً المُقيَّماً:

```
community, culture, economy, education, environment, history, legal,
medical, news, religious, social, sport, technology
```

(`general` حكم احتياطي بلا علامات، ليس معجماً مُقيَّماً.)

| الحقل | المعنى |
| --- | --- |
| `primary_topic` | الموضوع الأعلى درجة (أو `general` إذا لم يطابق شيء). |
| `primary_score` | درجة الأدلة الخام (`0.0+`)؛ المصطلحات المطابقة الأطول وزنها أعلى قليلاً، والمتكررة تراكمية. |
| `confidence` | الفجوة المطبّعة بين أفضل نتيجة وتلتها في `[0.0, 1.0]` — النص الذي يسبق موضوعه الأول بوضوح يحصل على ثقة عالية. |
| `scores` | سجلات `TopicScore` لكل موضوع بحقول `topic` و`score` و`matched_terms` (سلسلة الأدلة، حتى 20) و`coverage`. |
| `top_topics` | أسماء أفضل ثلاثة مواضيع بالترتيب. |
| `word_count` / `topic_word_count` | كلمات المستند مقابل الكلمات المطابقة لأي معجم موضوع. |

```python
>>> t = topics("فاز المنتخب بالمباراة النهائية بعد هدف رائع في الدقيقة الأخيرة",
...            topics=["sport", "economy", "technology"])
>>> t.primary_topic
'sport'
>>> t.top_topics
['sport', 'economy', 'technology']
>>> t.scores[0].matched_terms
['المنتخب']
```

## 6. سجلات النتيجة و JSON

يطابق `to_dict()` مفاتيح JSON لسطر الأوامر بالضبط؛ و`to_json()`
يسلسل الحمولة نفسها. سجلات `EntityAnalysisResult` و`EntitySpan`
و`TopicClassificationResult` و`TopicScore` مُعاد تصديرها على المستوى
العلوي، فيمكن للكود المُنمّط استيرادها مباشرة:

```python
>>> entities("أتصل بالدكتور أحمد محمود على الرقم ٠٩٦٦٥٠١٢٣٤٥٦٧ أو عبر البريد").to_dict()
{'original_text': 'أتصل بالدكتور أحمد محمود على الرقم ٠٩٦٦٥٠١٢٣٤٥٦٧ أو عبر البريد', 'entities': [{'text': 'أحمد محمود', 'start': 14, 'end': 24, 'entity_type': 'person', 'confidence': 0.85}, {'text': '٠٩٦٦٥٠١٢٣٤٥٦٧', 'start': 35, 'end': 48, 'entity_type': 'phone', 'confidence': 0.9}], 'by_type': {'person': [{'text': 'أحمد محمود', 'start': 14, 'end': 24, 'entity_type': 'person', 'confidence': 0.85}], 'phone': [{'text': '٠٩٦٦٥٠١٢٣٤٥٦٧', 'start': 35, 'end': 48, 'entity_type': 'phone', 'confidence': 0.9}]}, 'entity_count': 2, 'person_count': 1, 'location_count': 0, 'organization_count': 0, 'money_count': 0, 'date_count': 0, 'phone_count': 1, 'coverage_ratio': 0.3709677419354839}
```

```python
>>> topics("فاز المنتخب بالمباراة النهائية بعد هدف رائع في الدقيقة الأخيرة").to_dict()
{'original_text': 'فاز المنتخب بالمباراة النهائية بعد هدف رائع في الدقيقة الأخيرة', 'primary_topic': 'sport', 'primary_score': 1.35, 'confidence': 1.0, 'scores': [{'topic': 'sport', 'score': 1.35, 'matched_terms': ['المنتخب'], 'coverage': 0.03571428571428571}, {'topic': 'community', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}, {'topic': 'culture', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}, {'topic': 'economy', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}, {'topic': 'education', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}, {'topic': 'environment', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}, {'topic': 'history', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}, {'topic': 'legal', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}, {'topic': 'medical', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}, {'topic': 'news', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}, {'topic': 'religious', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}, {'topic': 'social', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}, {'topic': 'technology', 'score': 0.0, 'matched_terms': [], 'coverage': 0.0}], 'top_topics': ['sport', 'community', 'culture'], 'word_count': 9, 'topic_word_count': 1}
```

## 7. سطر الأوامر `aranorm entities` / `aranorm topics`

```
$ aranorm entities "أتصل بالدكتور أحمد محمود على الرقم ٠٩٦٦٥٠١٢٣٤٥٦٧ أو عبر البريد"
Text        : أتصل بالدكتور أحمد محمود على الرقم ٠٩٦٦٥٠١٢٣٤٥٦٧ أو عبر البريد
Entities    : 2
Persons     : 1
Locations   : 0
Orgs        : 0
Money       : 0
Dates       : 0
Phones      : 1

Detected entities:
  [person] أحمد محمود (14:24)
  [phone] ٠٩٦٦٥٠١٢٣٤٥٦٧ (35:48)
```

```
$ aranorm topics "فاز المنتخب بالمباراة النهائية بعد هدف رائع في الدقيقة الأخيرة"
Text          : فاز المنتخب بالمباراة النهائية بعد هدف رائع في الدقيقة الأخيرة
Primary topic : sport
Score         : 1.4
Confidence    : 100%
Topic words   : 1 / 9

Top topics:
  sport: 1.4 (coverage 4%)
  community: 0.0 (coverage 0%)
  culture: 0.0 (coverage 0%)
```

وضع JSON (`--json`) يطبع `to_dict()` بالضبط؛ و`--file FILE, -f FILE`
يقرأ محتوى الملف، وstdin هو الاحتياط حين لا يُعطى نص ولا ملف. رمز
الخروج `1` مع رسالة على stderr حين لا يوجد الملف.

## 8. الأخطاء المحتملة

| الخطأ | متى |
| --- | --- |
| `InvalidTextError` | مدخل غير `str` (`entities(12345)` أو `topics(None)`)، ومدخلات غير `str` في `detect_types` / `topics` / القوائم الإضافية — الرسالة تتضمن النوع المستلم. |
| `ConfigurationError` | اسم `detect_types` مجهول، أو عنوان موضوع مجهول، أو قائمة تقييد فارغة، أو `name_threshold < 1`، أو `min_word_length < 2`. |
| ملف غير موجود (سطر الأوامر) | مسار `--file` غير موجود → رسالة على stderr + رمز خروج 1. |

النص الفارغ أو اليسير من الفراغات لا يرفع خطأً أبداً — يعطي نتيجة
صفر كيانات / حكم الموضوع `general`.

## 9. وصفات مع بقية العدة

```python
from aranorm import entities, topics, redact, normalize

# 1. إخفاء البيانات الشخصية قبل إرسال النص إلى نموذج خارجي.
r = entities(text)
if r.phone_count or r.person_count:
    safe = redact(text, "numbers", "emails")

# 2. تمرير تدفق التذاكر الواردة حسب الموضوع والأولوية.
for ticket in tickets:
    t = topics(ticket)
    route(ticket, bucket=t.primary_topic, urgent=(t.primary_topic == "legal"))

# 3. بناء فهرس مَن/أين لأرشيف إخباري.
for article in archive:
    e = entities(normalize(article, preset="standard"))
    index[article_id] = [(s.entity_type, s.text, s.start) for s in e.entities]

# 4. تدقيق تغطية الاستخراج قبل الثقة بالفهرس.
e = entities(text)
if e.coverage_ratio < 0.05:
    flag_for_manual_review(text)
```

## 10. لوكلاء الذكاء الاصطناعي

- استيراد واحد: `from aranorm import entities, topics` — كلتا الدالتين
  تعيدان سجلات مجمدة مع `to_dict()` / `to_json()`؛ وأمرا السطر
  `aranorm entities [--json] [-f FILE]` / `aranorm topics [--json]
  [-f FILE]` يطبعان الحمولات المطابقة بالضبط.
- ثق بالإزاحات: `text[span.start : span.end]` يقطع دائماً أحرفاً حقيقية
  من المدخل؛ ظلّل أو أخفِ ولا تُعد الكشف.
- معنى `confidence` يختلف: للكيانات هي الدرجة الحتمية لكل مقطع؛
  وللموضوعات هي الفجوة المطبّعة بين أعلى نتيجتين — راجع `scores` حين
  تكون ثقة الموضوع منخفضة.
- عالمتا العناوين عامتان: `aranorm.ENTITY_TYPES` (6 صفوف كيانات)
  و`aranorm.ALL_TOPICS` (13 عنوان موضوع مُقيَّماً)؛ و`general` حكم
  احتياطي فقط.
- حتمي وبلا اتصال: المدخل نفسه → الحمولة نفسها، آمن للتخزين المؤقت؛
  لا تنزيل نماذج ولا شبكة.
- الـ manifest القابل للقراءة آلياً (`aranorm capabilities --json`)
  فيه قسم `understanding` بالدوال وصفوف الكيانات وعناوين الموضوعات.
- التوثيق القابل للقراءة آلياً: `llms.txt` و`llms-full.txt` يُشحنان
  داخل الحزمة وعلى GitHub؛ وهذا الدليل مضمَّن في `llms-full.txt`.

## 11. أسئلة متكررة

**هل يحتاج كشف الكيانات أو تصنيف الموضوعات إلى نماذج؟** لا — المحركان
قائمان على القواعد والمعاجم، حتميان بالكامل، بلا تبعيات، Python >= 3.9.

**هل الإزاحات المكتشفة مستقرة؟** نعم. الإزاحات تعنون نص المدخل الأصلي
حرفاً بحرف.

**هل أستطيع إضافة أماكني أو مؤسساتي؟** نعم — مرّر
`location_override=[...]` / `organization_override=[...]` إلى
`entities()`؛ وتُدمج الأسماء في القواميس المدمجة لذلك الاستدعاء.

**لماذا فوّت `entities()` كياناً؟** المحرك كاشف قواعد وقواميس متحفظ،
ليس NER عصبياً: يفضّل الدقة على الاستدعاء. ادمج أسماء مجالك عبر معاملات
الـ override، أو ادمج `extract()` (روابط، بريد، إشارات…) مع
`entities()` لشبكة أوسع.

**ما الفرق بين `extract()` و`entities()`؟** يسحب `extract()` الأنماط
*الشكلية* (روابط، بريد، HTML، إشارات، وسم، رموز تعبيرية، عربيزي،
أرقام)؛ ويسحب `entities()` الكيانات *الدلالية* العربية (أشخاص، أماكن،
مؤسسات، مبالغ، تواريخ، هواتف). يتكاملان: أخفِ بأنواع `extract()`
وفهرس بمقاطع `entities()`.

**لماذا تكون ثقة الموضوع 1.0 غالباً؟** مع مصطلح معجمي واحد مطابق تكون
فجوة الوصيف هي الدرجة كلها، فتتشبع الثقة. اقرأ `confidence` مع
`primary_score` و`coverage` — ثقة 1.0 على درجة 1.35 من مصطلح واحد
مطابق هي حكم *ضعيف لكنه بلا منازع*.

**هل `topics("")` خطأ؟** لا. المدخل الفارغ حكم `general` صالح بثقة
`0.0`.

**ما الجديد في 1.36.0؟** السطح الأحادي على المستوى العليا (`entities()`
و`topics()`، مع الثابتين العامين `ENTITY_TYPES` / `ALL_TOPICS` وسجلات
النتائج الأربعة)، ومعالجا السطر يمرّران الآن عبر السطح نفسه — المحركات
واللقطتان ومفاتيح JSON لسطر الأوامر دون تغيير.
