# مشاعر المجموعة في استدعاء واحد — `corpus_sentiment()`

> **منذ 1.54.0.** استدعاء واحد يجيب عن سؤال النبرة الذي تطرحه كل صندوق مراجعات وطابور ملاحظات وخط تجريخ RAG عن أي مجموعة واردة: **كيف يشعر كل مستند، إلى أي نبرة تميل المجموعة، وأي المستندات لا تحمل أي دليل نبري على الإطلاق؟**

يعيد السطح استخدام المحرّك نفسه الذي عرّفته حزمة الرؤى دائماً — `SentimentAnalyzer` بمعاجيمه المدمجة ومكثفاته ونافذة النفي — بلا **انحراف (zero drift)**: الأحكام لكل مستند داخل التقرير متطابقة حقلاً بحقل مع `analyze_sentiment(text)` لكل مستند. وفوق هذا الدليل يضيف السطح تجميعات المجموعة التي لم تحسبها الحزمة قط في تقرير واحد: توزيع العلامات، العلامة المسيطرة، متوسط الدرجة، نقطتا الفرز الأكثر إيجابية/سلبية، والانقسام الصادق بين ذوي الدليل النبري وغير ذويه.

## المحتويات

- [1. لماذا سطح مشاعر المجموعة](#1-لماذا-سطح-مشاعر-المجموعة)
- [2. البدء السريع](#2-البدء-السريع)
- [3. قراءة التقرير](#3-قراءة-التقرير)
- [4. عدم الانحراف عن حزمة الرؤى](#4-عدم-الانحراف-عن-حزمة-الرؤى)
- [5. العلامة المسيطرة وقاعدة التكافؤ وقاعدة الصدق](#5-العلامة-المسيطرة-وقاعدة-التكافؤ-وقاعدة-الصدق)
- [6. corpus_sentiment() مقابل sentiment() مقابل emotions() مقابل cluster()](#6-corpus_sentiment-مقابل-sentiment-مقابل-emotions-مقابل-cluster)
- [7. التحقق والمدخلات الفارغة](#7-التحقق-والمدخلات-الفارغة)
- [8. تسلسل JSON](#8-تسلسل-json)
- [9. جلسة CLI](#9-جلسة-cli)
- [10. وصفات](#10-وصفات)
- [11. ملاحظات لوكلاء الذكاء الاصطناعي](#11-ملاحظات-لوكلاء-الذكاء-الاصطناعي)
- [12. أسئلة شائعة](#12-أسئلة-شائعة)

## 1. لماذا سطح مشاعر المجموعة

حزمة الرؤى (`sentiment()` و`analyze_sentiment()` و`SentimentAnalyzer.analyze_batch()`) تجيب عن سؤال واحد لكل **نص مفرد**: *ما شعور هذا النص؟* وهي لم تحسب قط شيئاً عن **المجموعة**. ومع ذلك يحتاج كل خط تجريخ للمراجعات الجواب على مستوى المجموعة في تقرير واحد حتمي:

- إلى أي نبرة تميل هذه المجموعة (العلامة المسيطرة + متوسط الدرجة)؟
- أي المستندات هي الأكثر إيجابية/سلبية (من أين يبدأ الفرز)؟
- أي المستندات لا تحمل **أي دليل نبري** (الانقسام الصادق)؟

`corpus_sentiment(texts)` تحسب الطبقات الثلاث في استدعاء واحد — أحكام لكل مستند، تجميعات المجموعة، وقائمة توصيات توجيه حتمية — بلا نماذج ولا شبكة ولا عشوائية.

## 2. البدء السريع

```python
from aranorm import corpus_sentiment

corpus = [
    "المنتج ممتاز جداً وخدمة العملاء رائعة",
    "وصل الطلب متأخراً والتغليف كان سيئاً",
    "أنا سعيد بالتجربة والفريق متعاون",
    "الجهاز فشل بعد يومين من الاستخدام",
    "الشحنة وصلت يوم الثلاثاء",
    "شكراً لكم على المتابعة",
]

report = corpus_sentiment(corpus)
report.texts_count            # 6
report.label_counts           # {'positive': 3, 'negative': 2, 'neutral': 1}
report.dominant_label         # 'positive'
report.dominant_count         # 3
report.mean_score             # 0.175
report.most_positive          # 0
report.most_negative          # 3
report.toned, report.toneless # (5, 1)
report.summary()
# 'Sentiment: 6 text(s) — dominant "positive" (3 doc(s)), mean score +0.17; 5 toned + 1 without tone evidence.'
```

كل القيم أعلاه مُلتقطة من تنفيذ حقيقي على 1.54.0.

## 3. قراءة التقرير

| الخاصية | المعنى |
| --- | --- |
| `texts_count` | عدد المستندات في المدخل |
| `documents` | `SentimentDoc` واحد لكل مستند، بترتيب الإدخال |
| `label_counts` | `العلامة -> العدد` على المستندات، المفاتيح بترتيب **أول ظهور** |
| `dominant_label` | العلامة الأكثر تكراراً (`None` لمجموعة فارغة)؛ التكافؤ يُحسم لـ**أول ظهور** |
| `dominant_count` | كم مستنداً يحمل العلامة المسيطرة |
| `mean_score` | متوسط درجة المشاعر على كل المستندات، مقرباً إلى 4 منازل |
| `most_positive` | فهرس المستند صاحب أعلى درجة بين ذوي الدليل (`None` بلا دليل نبري)؛ التكافؤ → الفهرس الأسبق |
| `most_negative` | فهرس المستند صاحب أدنى درجة بين ذوي الدليل (`None` بلا دليل نبري)؛ التكافؤ → الفهرس الأسبق |
| `toned` / `toneless` | المستندات ذات كلمة نبرية واحدة فأكثر مقابل المستندات بلا أي كلمة نبرية (الانقسام الصادق) |
| `recommendations` | توصيات حتمية قابلة للتنفيذ |

كل `SentimentDoc` يحمل: `index` و`score` و`label` و`confidence` و`positive_words` و`negative_words` و`intensifiers_found` و`negated_words` — متطابقة حقلاً بحقل مع `SentimentResult.to_dict()` إضافة إلى الموضع.

**الدليل النبري مقابل العلامة.** المستند *ذو نبرة* عندما وُجدت كلمة نبرية واحدة على الأقل (إيجابية **أو** سلبية — بما فيها المقلوبة بالنفي). والمستند المتعادل قد يكون ذا نبرة (دليل متوازن):

```python
bal = corpus_sentiment(["المطعم ممتاز والطعام فظيع"])
bal.documents[0].label        # 'neutral' — الدرجة 0.0
bal.documents[0].positive_words  # ['ممتاز']
bal.documents[0].negative_words  # ['فظيع']
bal.toned, bal.toneless       # (1, 0) — الدليل موجود لكنه تحيّد
```

## 4. عدم الانحراف عن حزمة الرؤى

يوجّه السطح كل مستند عبر محرّك `SentimentAnalyzer` الافتراضي الدقيق — المحرّك نفسه خلف `sentiment()` و`analyze_sentiment()` وأمر CLI `sentiment`. حقول كل مستند **متطابقة حقلاً بحقل** مع مخرجات الحزمة:

```python
from aranorm import corpus_sentiment, analyze_sentiment

doc = corpus_sentiment(corpus).documents[0]
engine = analyze_sentiment(corpus[0])
{k: v for k, v in doc.to_dict().items() if k != "index"} == engine.to_dict()
# True — الدرجة والعلامة والثقة وسلسلة الأدلة كاملة متطابقة حقلاً بحقل
```

عدم الانحراف مقفل انحدارياً في حزمة الاختبارات (`tests/test_corpus_sentiment.py::TestCorpusSentimentZeroDrift`).

## 5. العلامة المسيطرة وقاعدة التكافؤ وقاعدة الصدق

**قاعدة التكافؤ.** عندما تحمل علامتان العدد نفسه من المستندات، تحسم `dominant_label` لـ**أول ظهور** — يُبنى التوزيع بترتيب الإدخال ويحتفظ الفحص بأول قصوى:

```python
tie = corpus_sentiment([
    "المنتج ممتاز والطعام رائع",          # الإيجابية أولاً
    "الخدمة سيئة والتأخير مزعج",
    "التجربة فظيعة والتعامل مخيب للأسف",
    "التصميم جميل والاستخدام سهل ومريح",
])
tie.label_counts       # {'positive': 2, 'negative': 2}
tie.dominant_label     # 'positive' — أول ظهور يكسب تعادل 2-2
tie.dominant_count     # 2
```

**قاعدة الصدق لغير ذوي النبرة.** المستند بلا أي كلمة نبرية يُبلّغ عنه بوصفه *بلا دليل نبري* — علامته `neutral` هي غياب الدليل الصادق، وليست حكماً واثقاً، ولا تُستبدل أبداً بمتوسط المجموعة:

```python
report.toneless  # 1 — المستند #4 («الشحنة وصلت يوم الثلاثاء») لا يحمل دليلاً نبرياً
```

التوصيات توجّه الخطوة التالية بشكل حتمي:

```python
corpus_sentiment(corpus).recommendations
# ['1 document(s) carry no tone evidence — review them individually with analyze_sentiment().',
#  'Mixed-tone corpus — route documents by their label from label_counts, group same-tone documents with cluster(), or rank matches with search().']
```

والمجموعة أحادية النبرة تحصل على توجيه معاكس:

```python
uni = corpus_sentiment([
    "المنتج ممتاز جداً",
    "الخدمة رائعة جداً والفريق متعاون",
    "تجربة ممتازة للغاية",
])
uni.label_counts   # {'positive': 3}
uni.mean_score     # 1.0
uni.recommendations
# ['The whole corpus leans "positive" — route it as a uniform-tone collection or drill into the emotion mix with analyze_emotions().']
```

والمجموعة المائلة سلباً تحصل على نقطة فرز ملموسة:

```python
neg = corpus_sentiment([
    "الخدمة سيئة جداً",
    "الجهاز فشل والتجربة كارثة",
    "التوصيل متأخر والتعامل مزعج",
    "المنتج ممتاز",
])
neg.label_counts     # {'negative': 3, 'positive': 1}
neg.mean_score       # -0.375
neg.most_negative    # 1  («الجهاز فشل والتجربة كارثة»، الدرجة -0.95)
neg.recommendations[-1]
# 'The corpus leans negative on average (mean score -0.375) — start triage at the most negative document (index 1).'
```

**النفي جزء من الدليل.** الكلمة المقلوبة بالنفي تُحسب دليلاً نبرياً وتقلب الحكم بشفافية:

```python
nf = corpus_sentiment(["المنتج ليس سيئاً على الإطلاق", "الجهاز فشل والتجربة مخيبة"])
nf.documents[0].label       # 'positive' (الدرجة 0.72)
nf.documents[0].negated_words  # ['سيئا'] — الكلمة المقلوبة مسجلة على الحجر
nf.mean_score               # -0.09
```

## 6. corpus_sentiment() مقابل sentiment() مقابل emotions() مقابل cluster()

| السطح | السؤال | النطاق |
| --- | --- | --- |
| `sentiment()` / `analyze_sentiment()` | ما شعور هذا النص الواحد؟ | نص واحد |
| **`corpus_sentiment()`** | كيف يشعر كل مستند، إلى أين تميل المجموعة، من هو بلا نبرة؟ | المجموعة كاملة |
| `emotions()` / `analyze_emotions()` | أي الدلاء الثمانية (بلاتشيك) يعبر عنه هذا النص؟ | نص واحد |
| `cluster()` | إلى أي مجموعات متمايزة تقسم هذه المجموعة؟ | المجموعة كاملة |
| `search()` | أي المستندات تطابق هذا السؤال، الأفضل أولاً؟ | المجموعة + سؤال |

تتألف الأسطح: `corpus_sentiment()` توجّه حسب **النبرة**، `emotions()` تشرح **أي المشاعر** تقود النبرة، `cluster()` تجمع المستندات المتماثلة النبرة، `search()` ترتّب داخل المسار.

## 7. التحقق والمدخلات الفارغة

عقد التحقق مطابق تماماً لـ`batch()` و`dedupe()` و`search()` و`cluster()` و`corpus_topics()` و`timeline()`:

```python
corpus_sentiment([])            # صحيح — تقرير فارغ، summary() == 'Empty corpus.'
corpus_sentiment(iter([]))      # المولدات مقبولة
corpus_sentiment("نص واحد")     # InvalidTextError: corpus_sentiment() expects an iterable of str documents, got a single str
corpus_sentiment(["نص", 5])     # InvalidTextError: document at index 1 is int, expected str
```

```python
empty = corpus_sentiment([])
empty.texts_count       # 0
empty.label_counts      # {}
empty.dominant_label    # None
empty.mean_score        # 0.0
empty.most_positive     # None
empty.most_negative     # None
empty.recommendations   # []
empty.summary()         # 'Empty corpus.'
```

## 8. تسلسل JSON

`to_dict()` تعيد قاموساً قابلاً للتسلسل؛ `to_json()` متطابقة بايتياً لكل مجموعة عبر العمليات (مقفلة انحدارياً تحت ثلاث قيم من `PYTHONHASHSEED`):

```python
import json
payload = json.loads(corpus_sentiment(corpus).to_json())
sorted(payload)
# ['documents', 'dominant_count', 'dominant_label', 'label_counts', 'mean_score',
#  'most_negative', 'most_positive', 'recommendations', 'texts_count', 'toned', 'toneless']
payload["dominant_label"] == corpus_sentiment(corpus).dominant_label   # True
```

## 9. جلسة CLI

```console
$ cat reviews.txt
المنتج ممتاز جداً وخدمة العملاء رائعة
وصل الطلب متأخراً والتغليف كان سيئاً
أنا سعيد بالتجربة والفريق متعاون
الجهاز فشل بعد يومين من الاستخدام
الشحنة وصلت يوم الثلاثاء
شكراً لكم على المتابعة

$ aranorm sentimentreport -f reviews.txt
Documents        : 6
Dominant label   : positive (3 doc(s))
Mean score       : +0.1750
Triage entry     : most positive #0, most negative #3
Toned            : 5 + 1 without tone evidence
Label counts     :
  positive    : 3
  negative    : 2
  neutral     : 1
Documents        :
  #0 — positive   score +1.00 confidence 0.64 evidence: رائعة, ممتاز
  #1 — negative   score -0.75 confidence 0.64 evidence: سيئا, متأخرا
  #2 — positive   score +0.80 confidence 0.64 evidence: سعيد, متعاون
  #3 — negative   score -0.90 confidence 0.52 evidence: فشل
  #4 — neutral    score +0.00 confidence 0.00
  #5 — positive   score +0.90 confidence 0.52 evidence: شكرا
Recommendations  :
  - 1 document(s) carry no tone evidence — review them individually with analyze_sentiment().
  - Mixed-tone corpus — route documents by their label from label_counts, group same-tone documents with cluster(), or rank matches with search().
Summary          : Sentiment: 6 text(s) — dominant "positive" (3 doc(s)), mean score +0.17; 5 toned + 1 without tone evidence.
```

`--json` يطبع الحمولة الكاملة مع صدى `"texts"` لمستندات الإدخال (بلا انحراف عن الواجهة البرمجية). الملف المفقود يخرج بالكود 1 مع السبب على stderr؛ السطور الفارغة تُتخطى.

## 10. وصفات

**RAG موجه بالنبرة.** قسّم المجموعة حسب العلامة، ثم رتّب داخل كل دلو بـ`search()`:

```python
from aranorm import corpus_sentiment, search

report = corpus_sentiment(corpus)
by_label = {}
for doc, text in zip(report.documents, corpus):
    by_label.setdefault(doc.label, []).append(text)
sorted(by_label)                       # ['negative', 'neutral', 'positive']

hits = search(by_label["negative"], "الجهاز")
[(h.index, round(h.score, 4)) for h in hits.hits]   # [(1, 0.6931)]
hits.matched_docs                      # 1
hits.hits[0].snippet                   # 'الجهاز فشل بعد يومين من الاستخدام'
```

**طابور فرز قبل توجيه الدعم.** متوسط `mean_score` السالب مع `most_negative` يمنح طابور الدعم نقطة بداية حتمية — اقرأ كلمات الدليل في ذلك المستند أولاً.

**بوابة جودة قبل الفهرسة.** نسبة `toneless` المرتفعة إشارة إلى مستندات واقعية أو خارج المعجم — راجعها بـ`analyze_sentiment()` أو وسّع الدليل قبل التصرف بناءً على التوزيع.

**تنقيب نبرة × مشاعر.** `corpus_sentiment()` تجد المستندات الغاضبة؛ و`emotions()` على كل واحد منها تخبرك *أي* الشعور (غضب، خوف، حزن…) يقود النبرة.

## 11. ملاحظات لوكلاء الذكاء الاصطناعي

- استيراد واحد: `from aranorm import corpus_sentiment` — استدعاء واحد على أي متكرر من مستندات `str` (قائمة، مولد، سطور ملف).
- عدم الانحراف: حقول كل مستند تساوي `analyze_sentiment(doc).to_dict()` حقلاً بحقل؛ لا تعيد تنفيذ التجميع فوق حلقات `analyze_sentiment` — تجميعات المجموعة (`label_counts` و`dominant_label` و`mean_score` و`most_positive`/`most_negative` و`toned`/`toneless`) محسوبة حتمياً مسبقاً.
- `label_counts` قاموس بترتيب أول ظهور؛ عامل `dominant_label` كميلٍ لا كحقيقة — تحقق من `dominant_count` و`mean_score` قبل التصرف.
- `most_positive` / `most_negative` **فهرسان في قائمة الإدخال** (أو `None` بلا دليل نبري) — حُلّهما عبر `report.documents[idx]`.
- انقسام `toned` / `toneless` على دليل الكلمات النبرية لا على العلامة: مستند `neutral` قد يكون ذا نبرة (دليل متوازن)، ومستند `positive` بلا أي كلمة إيجابية لا يمكن أن يوجد.
- `InvalidTextError` لنص `str` مفرد (مرر قائمة بعنصر واحد) أو عناصر غير `str` (الخطأ يذكر الفهرس).
- المتكررات الفارغة صحيحة وتنتج التقرير الصفري الصادق؛ لا استثناء لاصطياده حول مدخل فارغ.
- `report.summary()` وصف حتمي من سطر واحد آمن للسجلات وآثار الوكلاء.
- أمر CLI `aranorm sentimentreport -f FILE [--json]` يمر عبر السطح نفسه — مخرجات JSON تساوي `to_dict()` مع صدى `"texts"`.

## 12. أسئلة شائعة

**هل تستخدم corpus_sentiment() نموذجاً؟**
لا. تعمل بمحرّك المعجم المدمج (`SentimentAnalyzer`، 205 كلمات إيجابية / 191 سلبية بعد إصلاح الاسترجاع في 1.54.0، 28 مكثفاً، نافذة نفي من 3 رموز) على كل مستند — بلا نماذج ولا شبكة، حتمية بالكامل.

**لماذا ظهر مستندي المتعادل معه كلمات دليل؟**
`neutral` هي *العلامة* (الدرجة بين -0.05 و0.05)؛ و`toned` تتعلق *بالدليل*. النص المتوازن الذي يحوي كلمة إيجابية وأخرى سلبية هو متعادل **و** ذو نبرة — الدليل تحيّد، وهذا بالضبط ما تريد معرفته قبل التصرف.

**ما الذي يُحسب لصالح dominant_label — الدليل أم العلامات؟**
العلامات. كل مستند يأخذ علامة واحدة من درجته؛ `label_counts` تعد العلامات، والتعادل يُحسم لأول ظهور.

**لماذا mean_score ليست المتوسط الذي حسبته بنفسي؟**
إنه هو — على **كل** المستندات (غير ذوو النبرة يساهمون بـ0.0)، مقرباً إلى 4 منازل. إن حسبت متوسطاً مختلفاً فغالباً تخطيت غير ذوي النبرة أو لم تقرّب الدرجات الوسيطة.

**هل التقرير حتمي؟**
نعم — بلا نماذج ولا عشوائية؛ المجموعة نفسها تعطي `to_json()` متطابقة بايتياً في كل عملية (مقفلة انحدارياً تحت ثلاث قيم من `PYTHONHASHSEED`).

**كيف تختلف عن batch()؟**
`batch()` تطبّع وتحلل كل مستند (الجودة، القراءة، مزيج اللغة) بلا طبقة نبرة؛ و`corpus_sentiment()` هي النظرة النبرية على مستوى المجموعة فوق محرّك المشاعر الدقيق.
