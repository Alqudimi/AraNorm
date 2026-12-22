# مشاعر المجموعة في استدعاء واحد — `corpus_emotions()`

> **منذ 1.55.0.** استدعاء واحد يجيب عن سؤال المشاعر الذي تطرحه كل عملية تجريخ لصندوق مراجعات وموجِّه طوابير الدعم ووصفات RAG عن أي مجموعة واردة: **أي شعور يحمله كل مستند، إلى أي شعور تميل المجموعة، وأي المستندات لا تحمل أي دليل شعوري على الإطلاق؟**

يعيد السطح استخدام المحرّك نفسه الذي عرّفته حزمة التقييم دائماً — `EmotionAnalyzer` بدلائه الثمانية بنمط Plutchik (`joy` و`sadness` و`anger` و`fear` و`surprise` و`disgust` و`trust` و`hope`) ومطابقة معجمية واعية بالسوابق — بلا **انحراف (zero drift)**: الأحكام لكل مستند داخل التقرير متطابقة حقلاً بحقل مع `analyze_emotions(text)` لكل مستند (ناقص `text` المعاد، زائد `total_matches` المشتق). وفوق هذا الدليل يضيف السطح تجميعات المجموعة التي لم تحسبها الحزمة قط في تقرير واحد: مجاميع الدلاء على مستوى المجموعة، توزيع الأحكام، الشعور المسيطر، نقطة الفرز الأكثر شعورية، والانقسام الصادق بين ذوي الدليل الشعوري وغير ذويه.

## المحتويات

- [1. لماذا سطح مشاعر المجموعة](#1-لماذا-سطح-مشاعر-المجموعة)
- [2. البدء السريع](#2-البدء-السريع)
- [3. قراءة التقرير](#3-قراءة-التقرير)
- [4. عدم الانحراف عن حزمة التقييم](#4-عدم-الانحراف-عن-حزمة-التقييم)
- [5. الشعور المسيطر وقاعدة التكافؤ وقاعدة الصدق](#5-الشعور-المسيطر-وقاعدة-التكافؤ-وقاعدة-الصدق)
- [6. corpus_emotions() مقابل emotions() مقابل corpus_sentiment() مقابل cluster()](#6-corpus_emotions-مقابل-emotions-مقابل-corpus_sentiment-مقابل-cluster)
- [7. التحقق والمدخلات الفارغة](#7-التحقق-والمدخلات-الفارغة)
- [8. تسلسل JSON](#8-تسلسل-json)
- [9. جلسة CLI](#9-جلسة-cli)
- [10. وصفات](#10-وصفات)
- [11. ملاحظات لوكلاء الذكاء الاصطناعي](#11-ملاحظات-لوكلاء-الذكاء-الاصطناعي)
- [12. أسئلة شائعة](#12-أسئلة-شائعة)

## 1. لماذا سطح مشاعر المجموعة

حزمة التقييم (`emotions()` و`analyze_emotions()` و`EmotionAnalyzer.analyze_batch()`) تجيب عن سؤال واحد لكل **نص مفرد**: *أي الدلاء الثمانية يعبره هذا النص؟* وهي لم تحسب قط شيئاً عن **المجموعة**. ومع ذلك يحتاج كل خط تجريخ للدعم وكل خط توجيه RAG الجواب على مستوى المجموعة في تقرير واحد حتمي:

- إلى أي شعور تميل هذه المجموعة (الحكم المسيطر + مجاميع الدلاء)؟
- أي مستند هو الأكثر شعورية (من أين يبدأ الفرز)؟
- أي المستندات لا تحمل **أي دليل شعوري** (الانقسام الصادق)؟

`corpus_emotions(texts)` تحسب الطبقات الثلاث في استدعاء واحد — أحكام لكل مستند، تجميعات المجموعة، وقائمة توصيات توجيه حتمية — بلا نماذج ولا شبكة ولا عشوائية.

## 2. البدء السريع

```python
from aranorm import corpus_emotions

corpus = [
    "نجاح رائع وممتاز وفرحة كبيرة بالفوز",
    "تجربة جميلة وسعادة كبيرة بالمكان",
    "مبروك على النجاح والحب يزدهر",
    "حزن ودموع على الخسارة الكبيرة",
    "ألم ووفاة في العائلة",
    "الاجتماع يوم الاثنين في المكتب",
]

report = corpus_emotions(corpus)
report.texts_count                    # 6
report.verdict_counts                 # {'joy': 3, 'sadness': 2, 'neutral': 1}
report.dominant_emotion               # 'joy'
report.dominant_count                 # 3
report.most_emotional                 # 0
report.emotional, report.unevidenced  # (5, 1)
report.summary()
# 'Emotions: 6 text(s) — dominant "joy" (3 doc(s)); 5 emotional + 1 without emotion evidence.'
```

كل القيم أعلاه مُلتقطة من تنفيذ حقيقي على 1.55.0.

## 3. قراءة التقرير

| الخاصية | المعنى |
| --- | --- |
| `texts_count` | عدد المستندات في المدخل |
| `documents` | `EmotionDoc` واحد لكل مستند، بترتيب الإدخال |
| `emotion_counts` | مجاميع الدلاء على مستوى المجموعة — مجموع إحصاءات كل مستند، بترتيب **الدلاء القانوني** (`joy` و`sadness` و`anger` و`fear` و`surprise` و`disgust` و`trust` و`hope`) |
| `verdict_counts` | `الشعور المسيطر -> عدد المستندات` على المستندات، المفاتيح بترتيب **أول ظهور** |
| `dominant_emotion` | الحكم الأكثر تكراراً (`None` لمجموعة فارغة)؛ التكافؤ يُحسم لـ**أول ظهور** |
| `dominant_count` | كم مستنداً يحمل الحكم المسيطر |
| `most_emotional` | فهرس المستند صاحب أعلى `total_matches` بين ذوي الدليل (`None` بلا دليل شعوري)؛ التكافؤ → الفهرس الأسبق |
| `emotional` / `unevidenced` | المستندات ذات مطابقة معجمية واحدة فأكثر مقابل المستندات بلا أي مطابقة (الانقسام الصادق) |
| `recommendations` | توصيات حتمية قابلة للتنفيذ |

كل `EmotionDoc` يحمل: `index` و`dominant_emotion` و`confidence` و`counts` (لكل دلو، بالترتيب القانوني) و`matched_words` (سلسلة الدليل) و`total_matches` — متطابقة حقلاً بحقل مع `EmotionAnalysisResult.to_dict()` ناقص `text` المعاد، زائد الموضع.

المجاميع القانونية `emotion_counts` لكوربوس البدء السريع:

```python
report.emotion_counts
# {'joy': 7, 'sadness': 5, 'anger': 0, 'fear': 0, 'surprise': 0, 'disgust': 0, 'trust': 0, 'hope': 0}
```

**عدة دلاء في مستند واحد.** يمكن للمستند أن يحمل عدة مشاعر؛ المسيطر يفوز بالعدّ وتبقى التوزيعة كاملة على السجل:

```python
mixed = corpus_emotions(["خوف وقلق من التأخير المتوقع"])
mixed.documents[0].dominant_emotion    # 'fear' — مطابقتا خوف تتفوقان على مفاجأة واحدة
mixed.documents[0].counts["fear"]      # 2
mixed.documents[0].counts["surprise"]  # 1  ("المتوقع")
mixed.documents[0].total_matches       # 3
mixed.documents[0].matched_words["fear"]  # ['خوف', 'وقلق']
```

## 4. عدم الانحراف عن حزمة التقييم

يمرّ السطح كل مستند عبر محرّك `EmotionAnalyzer` الافتراضي الدقيق — المحرّك نفسه خلف `emotions()` و`analyze_emotions()` وأمر `emotions` في CLI. حقول المستند **متطابقة حقلاً بحقل** مع مخرجات الحزمة (المحرّك يعيد `text`؛ والتقرير يستبدلها بـ`index` ويضيف `total_matches` المشتق):

```python
from aranorm import corpus_emotions, analyze_emotions

doc = corpus_emotions(corpus).documents[0]
engine = analyze_emotions(corpus[0])
{k: v for k, v in doc.to_dict().items() if k not in ("index", "total_matches")} == {k: v for k, v in engine.to_dict().items() if k != "text"}
# True — الشعور المسيطر والثقة والإحصاءات وسلسلة الدليل كلها متطابقة حقلاً بحقل
```

عدم الانحراف مقفول ضد الانحدار في مجموعة الاختبارات (`tests/test_corpus_emotions.py::TestCorpusEmotionsZeroDrift`).

## 5. الشعور المسيطر وقاعدة التكافؤ وقاعدة الصدق

**قاعدة التكافؤ.** عندما يحمل حكمان العدد نفسه من المستندات، يُحسم `dominant_emotion` لـ**أول ظهور** — التوزيعة تبنى بترتيب الإدخال والمسح يبقي الأعظم الأول:

```python
tie = corpus_emotions([
    "نجاح رائع",       # فرح أولاً
    "حزن ودموع",
    "فرح وبهجة",
    "ألم وكسر قلب",
])
tie.verdict_counts      # {'joy': 2, 'sadness': 2}
tie.dominant_emotion    # 'joy' — أول ظهور يفوز بتكافؤ 2-2
tie.dominant_count      # 2
```

**تكافؤ الأكثر شعورية.** نقطة الفرز لها القاعدة نفسها — المستندات المتساوية في `total_matches` تُحسم للفهرس الأسبق:

```python
me = corpus_emotions(["نجاح رائع", "فرح وبهجة"])
[(d.index, d.total_matches) for d in me.documents]  # [(0, 2), (1, 2)]
me.most_emotional       # 0 — كلاهما يحمل مطابقتين، والفهرس الأسبق يفوز
```

**الانقسام الصادق لغير ذوي الدليل.** المستند بلا أي مطابقة معجمية يُبلَّغ كـ*بلا دليل شعوري* — حكمه `neutral` هو الغياب الصادق للدليل، لا حكم واثق، ولا يُستبدل أبداً بسائد المجموعة:

```python
report.unevidenced  # 1 — المستند رقم 5 ("الاجتماع يوم الاثنين في المكتب") بلا أي دليل شعوري
```

التوصيات توجّه الخطوة التالية حتمياً:

```python
corpus_emotions(corpus).recommendations
# ['1 document(s) carry no emotion evidence — review them individually with analyze_emotions().',
#  'Mixed-emotion corpus — route documents by their verdict from verdict_counts, group same-emotion documents with cluster(), or rank matches with search().']
```

ومجموعة الشعور الموحّد تحصل على التوجيه المعاكس:

```python
uni = corpus_emotions([
    "نجاح رائع وممتاز",
    "فرحة كبيرة ونجاح آخر",
    "نجاح وبهجة عظيمة",
])
uni.verdict_counts  # {'joy': 3}
uni.recommendations
# ['The whole corpus leans "joy" — route it as a uniform-emotion collection or check the tone with analyze_sentiment().']
```

ومجموعة بلا دليل إطلاقاً تحصل على توجيه انعدام الدليل:

```python
punct = corpus_emotions(["...", "!!! ؟؟؟"])
punct.emotional, punct.unevidenced  # (0, 2)
punct.verdict_counts  # {'neutral': 2}
punct.recommendations
# ['No emotion-bearing words found in any document — the texts may be factual content or use vocabulary outside the built-in emotion lexicon; verify with analyze_emotions() on individual documents.']
```

ومجموعة تميل لشعور سالب القيمة تحصل على فحص تقاطعي للقطبية قبل الفرز:

```python
neg = corpus_emotions(["حزن ودموع", "ألم وخسارة كبيرة", "كآبة وحزن عميق"])
neg.dominant_emotion    # 'sadness'
neg.dominant_count      # 3
neg.recommendations
# ['The whole corpus leans "sadness" — route it as a uniform-emotion collection or check the tone with analyze_sentiment().',
#  'The corpus leans toward a negative-valence emotion ("sadness") — check the polarity with corpus_sentiment() before triage.']
```

## 6. corpus_emotions() مقابل emotions() مقابل corpus_sentiment() مقابل cluster()

| السطح | السؤال | النطاق |
| --- | --- | --- |
| `emotions()` / `analyze_emotions()` | أي الدلاء الثمانية يعبره هذا النص المفرد؟ | نص واحد |
| **`corpus_emotions()`** | أي شعور يحمله كل مستند، إلى ماذا تميل المجموعة، من بلا دليل؟ | المجموعة كاملة |
| `corpus_sentiment()` | كيف يشعر كل مستند (القطبية)، وإلى أي نبرة تميل المجموعة؟ | المجموعة كاملة |
| `cluster()` | إلى أي مجموعات متمايزة تقع هذه المجموعة؟ | المجموعة كاملة |
| `search()` | أي المستندات تطابق هذا الاستعلام، الأفضل أولاً؟ | مجموعة + استعلام |

الأسطح تتراكب: `corpus_emotions()` توجّه بحسب **الشعور**، و`corpus_sentiment()` تفحص **القطبية** خلف الأحكام سالبة القيمة، و`cluster()` تجمع المستندات المتشاعرة، و`search()` ترتّب داخل المسار.

## 7. التحقق والمدخلات الفارغة

عقد التحقق مطابق لـ`batch()` و`dedupe()` و`search()` و`cluster()` و`corpus_topics()` و`timeline()` و`corpus_sentiment()`:

```python
corpus_emotions([])            # صالح — تقرير فارغ، وsummary() == 'Empty corpus.'
corpus_emotions(iter([]))      # المولدات مقبولة
corpus_emotions("نص واحد")     # InvalidTextError: corpus_emotions() expects an iterable of str documents, got a single str
corpus_emotions(["نص", 5])     # InvalidTextError: document at index 1 is int, expected str
```

```python
empty = corpus_emotions([])
empty.texts_count       # 0
empty.verdict_counts    # {}
empty.dominant_emotion  # None
empty.most_emotional    # None
empty.emotion_counts    # {'joy': 0, 'sadness': 0, 'anger': 0, 'fear': 0, 'surprise': 0, 'disgust': 0, 'trust': 0, 'hope': 0}
empty.recommendations   # []
empty.summary()         # 'Empty corpus.'
```

المجموعة الفارغة تُبلّغ الهيكل القانوني الكامل للدلاء بصفر — شكل `emotion_counts` لا يعتمد على المدخل أبداً.

## 8. تسلسل JSON

`to_dict()` تعيد مظهراً قابلاً للتسلسل إلى JSON بالكامل؛ و`to_json()` متطابقة بايت-بايت لكل مجموعة عبر العمليات (مقفولة ضد الانحدار تحت ثلاث قيم `PYTHONHASHSEED`):

```python
import json
payload = json.loads(corpus_emotions(corpus).to_json())
sorted(payload)
# ['documents', 'dominant_count', 'dominant_emotion', 'emotion_counts',
#  'emotional', 'most_emotional', 'recommendations', 'texts_count', 'unevidenced', 'verdict_counts']
payload["dominant_emotion"] == corpus_emotions(corpus).dominant_emotion   # True
```

المستند الأول يتسلسل هكذا:

```python
corpus_emotions(corpus).documents[0].to_dict()
# {'index': 0, 'dominant_emotion': 'joy', 'confidence': 1.0,
#  'counts': {'joy': 4, 'sadness': 0, 'anger': 0, 'fear': 0, 'surprise': 0, 'disgust': 0, 'trust': 0, 'hope': 0},
#  'matched_words': {'joy': ['نجاح', 'رائع', 'وممتاز', 'وفرحة'], 'sadness': [], 'anger': [], 'fear': [], 'surprise': [], 'disgust': [], 'trust': [], 'hope': []},
#  'total_matches': 4}
```

## 9. جلسة CLI

```console
$ cat feedback.txt
نجاح رائع وممتاز وفرحة كبيرة بالفوز
تجربة جميلة وسعادة كبيرة بالمكان
مبروك على النجاح والحب يزدهر
حزن ودموع على الخسارة الكبيرة
ألم ووفاة في العائلة
الاجتماع يوم الاثنين في المكتب

$ aranorm emotionsreport -f feedback.txt
Documents        : 6
Dominant emotion : joy (3 doc(s))
Triage entry     : most emotional #0
Emotional        : 5 + 1 without emotion evidence
Emotion totals   :
  joy       : 7
  sadness   : 5
  anger     : 0
  fear      : 0
  surprise  : 0
  disgust   : 0
  trust     : 0
  hope      : 0
Documents        :
  #0 — joy        matches 4 confidence 1.00 evidence: نجاح, رائع, وممتاز, وفرحة
  #1 — joy        matches 2 confidence 1.00 evidence: جميلة, وسعادة
  #2 — joy        matches 1 confidence 1.00 evidence: النجاح
  #3 — sadness    matches 3 confidence 1.00 evidence: حزن, ودموع, الخسارة
  #4 — sadness    matches 2 confidence 1.00 evidence: ألم, ووفاة
  #5 — neutral    matches 0 confidence 0.00
Recommendations  :
  - 1 document(s) carry no emotion evidence — review them individually with analyze_emotions().
  - Mixed-emotion corpus — route documents by their verdict from verdict_counts, group same-emotion documents with cluster(), or rank matches with search().
Summary          : Emotions: 6 text(s) — dominant "joy" (3 doc(s)); 5 emotional + 1 without emotion evidence.
```

`--json` يطبع الحمولة الكاملة مع صدى `"texts"` لمستندات الإدخال (صفر انحراف مع الواجهة البرمجية). والملف المفقود يخرج برمز 1 والسبب على stderr؛ والأسطر الفارغة تُتخطى.

## 10. وصفات

**RAG موجّه بالشعور.** قسّم المجموعة بحسب الحكم المسيطر، ثم رتّب داخل كل دلو بـ`search()`:

```python
from aranorm import corpus_emotions, search

report = corpus_emotions(corpus)
by_verdict = {}
for doc, text in zip(report.documents, corpus):
    by_verdict.setdefault(doc.dominant_emotion, []).append(text)
sorted(by_verdict)                    # ['joy', 'neutral', 'sadness']
len(by_verdict["joy"])                # 3

hits = search(by_verdict["joy"], "النجاح")
[(h.index, round(h.score, 4)) for h in hits.hits]   # [(2, 1.0092)]
hits.matched_docs                     # 1
hits.hits[0].snippet                  # 'مبروك على النجاح والحب يزدهر'
```

**تقاطع الشعور × القطبية.** الشعور المسيطر سالب القيمة لا يعني قطبية سالبة دائماً — افحص نبرة الدلو الموجَّه بـ`corpus_sentiment()` قبل التصعيد:

```python
from aranorm import corpus_sentiment

tone = corpus_sentiment(by_verdict["sadness"])
[(d.index, d.label) for d in tone.documents]   # [(0, 'negative'), (1, 'negative')]
tone.mean_score                                # -0.8
```

**طابور الفرز قبل توجيه الدعم.** `most_emotional` يعطي طابور الدعم نقطة بداية حتمية — اقرأ سلسلة دليل `matched_words` لذلك المستند أولاً.

**بوابة الجودة قبل الاستيعاب.** حصة `unevidenced` المرتفعة إشارة لمستندات واقعية أو خارج المعجم — راجعها بـ`analyze_emotions()` أو وسّع الدليل قبل الاعتماد على التوزيعة.

## 11. ملاحظات لوكلاء الذكاء الاصطناعي

- استيراد واحد: `from aranorm import corpus_emotions` — نداء واحد على أي iterable من نصوص `str` (قائمة، مولد، أسطر ملف).
- صفر انحراف: حقول المستند تساوي `analyze_emotions(doc).to_dict()` حقلاً بحقل (ناقص `text` المعاد، زائد `index` و`total_matches` المشتق)؛ لا تعِد بناء التجميع فوق حلقات `analyze_emotions` — تجميعات المجموعة (`emotion_counts` و`verdict_counts` و`dominant_emotion` و`most_emotional` و`emotional`/`unevidenced`) محسوبة حتمياً مسبقاً.
- `emotion_counts` بترتيب الدلاء القانوني الثابت بغضّ النظر عن المدخل؛ و`verdict_counts` قاموس بترتيب أول ظهور. عامل `dominant_emotion` كميلاً لا كحقيقة — افحص `dominant_count` ومجاميع الدلاء قبل التصرف.
- `most_emotional` **فهرس في قائمة الإدخال** (أو `None` بلا دليل) — حلّه على `report.documents[idx]`.
- الانقسام `emotional`/`unevidenced` على دليل المطابقة المعجمية، لا على الحكم: مستند `neutral` قد يكون بلا أي دليل، وهذا الغياب يُبلَّغ بصدق (`unevidenced`) ولا يُسوَّى فوقه.
- الحكم المسيطر في (`sadness` أو `anger` أو `fear` أو `disgust`) يضيف توصية التوجيه التقاطعي إلى `corpus_sentiment()` — المشاعر والقطبية سؤالان مختلفان؛ تحقق من كليهما قبل التصعيد.
- `InvalidTextError` لنص `str` مفرد (مرر قائمة بعنصر واحد) أو أعضاء غير نصيين (الخطأ يسمّي الفهرس).
- الـ iterables الفارغة صالحة وتنتج التقرير الصفري الصادق (مع الهيكل القانوني الصفري الكامل في `emotion_counts`)؛ لا استثناء يُلتقط حول المدخل الفارغ.
- `report.summary()` وصف حتمي بسطر واحد آمن للسجلات وآثار الوكلاء.
- أمر CLI `aranorm emotionsreport -f FILE [--json]` يمر عبر السطح نفسه — مخرج JSON يساوي `to_dict()` زائد صدى `"texts"`.

## 12. أسئلة شائعة

**هل تستخدم corpus_emotions() نموذجاً؟**
لا. تشغّل محرّك معجم Plutchik المدمج (`EmotionAnalyzer`، ثمانية دلاء، مطابقة واعية بالسوابق فتطابق الأشكال الملتحمة بالسوابق مثل `النجاح`/`وفرحان`/`بالخوف` جذورها العارية) على كل مستند — بلا نماذج ولا شبكة، حتمي بالكامل.

**لماذا ظهر مستندي المتعادل كحكم أصلاً؟**
`neutral` تعني صفر مطابقات معجمية شعورية؛ وتُبلَّغ بصدق كـ*بلا دليل شعوري* (`unevidenced`)، لا كحكم شعوري واثق. والمستند ذو المطابقات لا يمكن أن يكون `neutral` أبداً.

**ما الذي يُحسب في dominant_emotion — المطابقات أم الأحكام؟**
الأحكام. كل مستند يحصل على حكم مسيطر واحد (دلوه الأعلى، والأول معجمياً عند التكافؤ)؛ و`verdict_counts` تحصي الأحكام، والتكافؤ لأول ظهور. أما مجاميع المطابقات الخام فتعيش في `emotion_counts`.

**لماذا الشعور المسيطر لمستند مختلف عن مسيطر المجموعة؟**
طبقتان مختلفتان: `dominant_emotion` في التقرير هو أكثر *حكم لكل مستند* تكراراً؛ و`emotion_counts` تجمع إحصاءات المطابقات الخام، حيث يمكن لوثائق قليلة عالية الكثافة أن تسيطر على المجاميع دون أن تفوز بتوزيعة الأحكام. اقرأ كليهما.

**هل التقرير حتمي؟**
نعم — بلا نماذج ولا عشوائية؛ المجموعة نفسها تنتج `to_json()` متطابقة بايت-بايت في كل عملية (مقفولة ضد الانحدار تحت ثلاث قيم `PYTHONHASHSEED`).

**ما الفرق عن batch()؟**
`batch()` تطبّع وتنمّط كل مستند (الجودة والقرائية ومزيج اللغة) بلا طبقة مشاعر؛ و`corpus_emotions()` هي الرؤية الشعورية على مستوى المجموعة فوق محرّك المشاعر الدقيق.
