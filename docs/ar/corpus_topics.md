# تصنيف المجموعة موضوعياً بنداء واحد — `corpus_topics()`

*منذ 1.52.0 — ‏`aranorm.corpus_topics` يعيد تصدير `corpus_topics` و`TopicCorpusReport` و`TopicCorpusAnalyzer` و`TopicDoc` (285 تصديراً عاماً، 68 أمر CLI).*

نداء واحد يجيب عن السؤال الذي يطرحه كل موجز أخبار وكل طابور تذاكر وكل
خط توجيه RAG عن مجموعة واردة: **عن ماذا يتحدث كل مستند، وإلى أذا تميل
المجموعة، وأي المستندات بلا دليل موضوعي إطلاقاً؟**  يعيد هذا السطح
استخدام المحرك نفسه الذي يعرضه صندوق أدوات المواضيع دائماً —
`TopicClassifier` بقواميسه الافتراضية ومواضيعه المدمجة الـ13 كلها —
بلا أي انحراف، ثم يضيف تجميعات المجموعة التي لم يحسبها صندوق الأدوات
قط كتقرير واحد: توزيع الموضوع الرئيسي بترتيب أول ظهور، والموضوع
المهيمن بعدده ونسبته، والتقسيم الصادق بين المصنَّف وغير المصنَّف.  لا
نماذج ولا شبكة ولا عشوائية — المجموعة نفسها تنتج JSON متطابقاً
بايت-بايت في كل عملية.

## المحتويات

- [1. لماذا سطح موضوعي للمجموعة](#1-لماذا-سطح-موضوعي-للمجموعة)
- [2. البداية السريعة](#2-البداية-السريعة)
- [3. قراءة التقرير](#3-قراءة-التقرير)
- [4. صفر انحراف مع صندوق أدوات المواضيع](#4-صفر-انحراف-مع-صندوق-أدوات-المواضيع)
- [5. الموضوع المهيمن وقاعدة التعادل وقاعدة الصدق](#5-الموضوع-المهيمن-وقاعدة-التعادل-وقاعدة-الصدق)
- [6. ‏corpus_topics() مقابل topics() مقابل cluster() مقابل batch()](#6-corpus_topics-مقابل-topics-مقابل-cluster-مقابل-batch)
- [7. التحقق والمدخل الفارغ](#7-التحقق-والمدخل-الفارغ)
- [8. تسلسل JSON](#8-تسلسل-json)
- [9. جلسة سطر الأوامر](#9-جلسة-سطر-الأوامر)
- [10. وصفات](#10-وصفات)
- [11. ملاحظات لوكلاء الذكاء الاصطناعي](#11-ملاحظات-لوكلاء-الذكاء-الاصطناعي)
- [12. أسئلة شائعة](#12-أسئلة-شائعة)

## 1. لماذا سطح موضوعي للمجموعة

يصنّف صندوق الأدوات النص المفرد موضوعياً منذ 1.36.0
(`topics(text)` / `analyze_topics(text)`)، لكن أي مجموعة احتاجت دائماً
حلقة تكرار وكود تجميع من عندك: أي مستند أخذ أي بطاقة، كيف تتوزع
البطاقات، إلى أذا تميل المجموعة، والأهم — أي المستندات عادت ببطاقة
`general` الاحتياطية **بلا أي دليل**، أي لم تُصنَّف أصلاً.  ‏
`corpus_topics()` يطوي تلك الحلقة في نداء واحد يعيد الطبقتين معاً:
أحكام المستندات **وتجميعات المجموعة**، في تقرير واحد حتمي وقابل
للتسلسل.

السطح المفرد يحتفظ باسمه ومعناه: `topics(text)` يصنّف **نصاً واحداً**؛
و`corpus_topics(texts)` يصنّف **كل** مستند في المجموعة ويجمع.

## 2. البداية السريعة

```python
>>> from aranorm import corpus_topics
>>> texts = [
...     "سجل اللاعب الهدف الحاسم في مباراة الأمس وفاز الفريق",
...     "تأهل النادي إلى نهائي الدوري بعد فوز مهم أمام الجمهور",
...     "ارتفعت أسهم البورصة هذا الأسبوع وأعلنت الشركات أرباحاً قياسية",
...     "المحكمة أصدرت حكماً بالبراءة بعد الاستماع لشهادة الشاهد",
...     "شكراً لكم على المتابعة",
... ]
>>> report = corpus_topics(texts)
>>> report.texts_count
5
>>> report.dominant_topic
'sport'
>>> report.dominant_count
2
>>> report.distribution
{'sport': 2, 'economy': 1, 'legal': 1, 'general': 1}
>>> [(d.index, d.primary_topic) for d in report.documents]
[(0, 'sport'), (1, 'sport'), (2, 'economy'), (3, 'legal'), (4, 'general')]
>>> (report.classified, report.unclassified)
(4, 1)
>>> report.summary()
'Topics: 5 text(s) — dominant "sport" (2 doc(s), 40%), 4 classified + 1 without topic evidence.'
```

*(كل القيم أعلاه ملتقطة من تنفيذ حقيقي على 1.52.0.)*

## 3. قراءة التقرير

يحمل `TopicCorpusReport` الطبقتين:

- **`documents`** — مستند `TopicDoc` واحد لكل مستند مدخل، بترتيب
  الإدخال.  يحمل كل `TopicDoc` كلّ من `index` و`primary_topic`
  و`primary_score` (الدليل المعجمي الخام) و`confidence` (الفجوة
  المُعايَرة بين أفضل موضوعين) وترتيب أعلى ثلاثة `top_topics`
  و`topic_word_count` (عدد كلمات المعجم المميزة التي طابقت المستند):

  ```python
  >>> report.documents[0].primary_topic
  'sport'
  >>> report.documents[0].primary_score
  2.55
  >>> report.documents[0].confidence
  1.0
  >>> report.documents[0].top_topics
  ['sport', 'community', 'culture']
  >>> report.documents[0].topic_word_count
  2
  ```

- **`distribution`** — ‏`primary_topic -> count` عبر المستندات.
  المفاتيح بترتيب **أول ظهور** (ترتيب أول ظهور للموضوع في الإدخال)،
  فالتقرير حتمي:

  ```python
  >>> report.distribution
  {'sport': 2, 'economy': 1, 'legal': 1, 'general': 1}
  ```

- **`dominant_topic` / `dominant_count`** — الموضوع الرئيسي الأكثر
  تكراراً وعدد المستندات التي تحمله (`None` / `0` للمجموعة الفارغة).

- **`classified` / `unclassified`** — التقسيم الصادق.  المستند الذي
  موضوعه الرئيسي `general` بدرجة **صفر** يُحسب *بلا دليل موضوعي*
  (نص فارغ أو ترقيم فقط أو خارج المعاجم)، لا كحكم واثق على "general".

- **`recommendations`** — خطوات تالية قابلة للتنفيذ وحتمية.

- **`to_dict()` / `to_json()` / `summary()`** — التسلسل وملخص سطر
  واحد.  مفاتيح `to_dict()`: ‏`texts_count` و`documents`
  و`distribution` و`dominant_topic` و`dominant_count` و`classified`
  و`unclassified` و`recommendations`؛ ومفاتيح `TopicDoc.to_dict()`:
  ‏`index` و`primary_topic` و`primary_score` و`confidence`
  و`top_topics` و`topic_word_count`.

## 4. صفر انحراف مع صندوق أدوات المواضيع

يشغّل `corpus_topics()` محرك `TopicClassifier` الافتراضي الدقيق على كل
مستند — أحكام المستندات مطابقة حقل-بحقل للسطح المفرد:

```python
>>> from aranorm import analyze_topics
>>> doc = report.documents[0]
>>> single = analyze_topics(texts[doc.index])
>>> (doc.primary_topic == single.primary_topic,
...  doc.primary_score == single.primary_score,
...  doc.confidence == single.confidence,
...  doc.top_topics == single.top_topics,
...  doc.topic_word_count == single.topic_word_count)
(True, True, True, True, True)
```

والمحرك متاح مباشرة — صفر انحراف في الاتجاهين:

```python
>>> from aranorm import TopicCorpusAnalyzer
>>> corpus_topics(texts).to_dict() == TopicCorpusAnalyzer().analyze(texts).to_dict()
True
```

## 5. الموضوع المهيمن وقاعدة التعادل وقاعدة الصدق

**قاعدة التعادل.** قد تتساوى مواضيع عديدة في العدد الأعلى.  الموضوع
المهيمن يُحل إلى **أول ظهور** في الإدخال — حتمي، بلا حظ ترتيب-هاش:

```python
>>> tie = corpus_topics([
...     "سجل اللاعب الهدف الحاسم في مباراة الأمس وفاز الفريق",
...     "المحكمة أصدرت حكماً بالبراءة بعد الاستماع لشهادة الشاهد",
... ])
>>> tie.dominant_topic
'sport'
>>> tie.distribution
{'sport': 1, 'legal': 1}
```

**مجموعة متجانسة.** حين يهبط كل مستند مصنَّف على موضوع واحد، تقول
التوصية وجّهها كمجموعة أحادية الموضوع:

```python
>>> sport_only = corpus_topics(texts[:2])
>>> sport_only.dominant_topic
'sport'
>>> sport_only.dominant_count
2
>>> sport_only.recommendations
['The whole corpus maps to one topic ("sport") — route it as a single-topic collection or verify diversity with cluster().']
```

**لا دليل إطلاقاً.** المستندات الترقيمية فقط أو الخارجة عن المعاجم
تعود `general` بدرجة صفر — ‏`classified == 0` والتوصية تشير إلى توسعة
المعجم والتهجئة:

```python
>>> punct = corpus_topics(["...", "!!! ؟؟؟"])
>>> punct.summary()
'Topics: 2 text(s) — dominant "general" (2 doc(s), 100%), 0 classified + 2 without topic evidence.'
>>> (punct.classified, punct.unclassified)
(0, 2)
>>> punct.recommendations[0][:60]
'No topic evidence in any document — the texts may be too sho'
```

## 6. ‏corpus_topics() مقابل topics() مقابل cluster() مقابل batch()

| السطح | السؤال | المدخل | الجواب |
|---|---|---|---|
| `topics(text)` | عن ماذا يتحدث **هذا النص الواحد**؟ | ‏`str` واحد | ‏`TopicClassificationResult` بسلاسل أدلة `TopicScore` لكل موضوع |
| `corpus_topics(texts)` | عن ماذا يتحدث **كل مستند**، وإلى أذا تميل المجموعة؟ | متكرر من `str` | ‏`TopicCorpusReport` — الأحكام + التوزيع + المهيمن + التقسيم الصادق |
| `cluster(texts)` | أي المستندات **تتشارك المفردات** (بغضّ النظر عن بطاقات المواضيع)؟ | متكرر من `str` | تقسيم كامل بعناوين وروابط |
| `batch(texts)` | **ما مدى جودة** كل مستند (جودة، لغة، تهجئة)؟ | متكرر من `str` | حكم جودة المجموعة |

‏`corpus_topics()` و`cluster()` متكاملان: السطح الموضوعي يستخدم
**معاجم منتقاة** (المستند رياضي لأنه يحوي مفردات رياضية)، وسطح التجميع
يستخدم **تداخل مفردات مقيساً** (المستندات تتجمع لأنها تتشارك كلمات
محتوية فعلاً).  توصية المجموعة متعددة المواضيع تربط الاثنين.

## 7. التحقق والمدخل الفارغ

العقد يطابق بقية الأسطح المجموعية بنداء واحد (`batch` و`dedupe`
و`search` و`cluster`):

```python
>>> corpus_topics("نص واحد")
Traceback (most recent call last):
    ...
aranorm.exceptions.errors.InvalidTextError: corpus_topics() expects an iterable of str documents, got a single str
>>> corpus_topics(["نص", 123, "ثالث"])
Traceback (most recent call last):
    ...
aranorm.exceptions.errors.InvalidTextError: document at index 1 is int, expected str
>>> empty = corpus_topics([])
>>> (empty.texts_count, empty.dominant_topic, empty.summary())
(0, None, 'Empty corpus.')
```

المتكرر الفارغ تقرير صفري صالح — ‏`documents == []` و
`distribution == {}` و`dominant_topic is None` وبلا توصيات.

## 8. تسلسل JSON

```python
>>> import json
>>> json.loads(report.to_json()) == report.to_dict()
True
```

حتمي: النداءات المتكررة متطابقة بايت-بايت، وJSON للمجموعة نفسها متطابق
بايت-بايت عبر العمليات (مقفل بالاختبارات تحت ثلاث قيم `PYTHONHASHSEED`).

## 9. جلسة سطر الأوامر

```console
$ cat feed.txt
سجل اللاعب الهدف الحاسم في مباراة الأمس وفاز الفريق
تأهل النادي إلى نهائي الدوري بعد فوز مهم أمام الجمهور
ارتفعت أسهم البورصة هذا الأسبوع وأعلنت الشركات أرباحاً قياسية
المحكمة أصدرت حكماً بالبراءة بعد الاستماع لشهادة الشاهد
شكراً لكم على المتابعة

$ aranorm topicsreport -f feed.txt
Documents        : 5
Dominant topic   : sport (2 doc(s))
Classified       : 4 + 1 without topic evidence
Distribution     :
  sport       : 2
  economy     : 1
  legal       : 1
  general     : 1
Documents        :
  #0 — sport        score 2.55 confidence 1.00 top: sport, community, culture
  #1 — sport        score 3.95 confidence 1.00 top: sport, community, culture
  #2 — economy      score 2.70 confidence 1.00 top: economy, community, culture
  #3 — legal        score 1.35 confidence 1.00 top: legal, community, culture
  #4 — general      score 0.00 confidence 0.00 top: community, culture, economy
Recommendations  :
  - 1 document(s) showed no topic evidence — review them individually with analyze_topics() or seed domain terms via TopicClassifier.add_terms().
  - Mixed-topic corpus — route documents by their primary_topic, or group same-subject documents with cluster() and rank matches with search().
Summary          : Topics: 5 text(s) — dominant "sport" (2 doc(s), 40%), 4 classified + 1 without topic evidence.
```

‏`--json` يردد النصوص المدخلة مع حمولة التقرير الكاملة — صفر انحراف
مع `corpus_topics()`.  الملف المفقود يخرج بـ1 والسبب على stderr؛
والأسطر الفارغة تُتخطى.

## 10. وصفات

**توجيه RAG.** صنّف المدخل، وجّه حسب البطاقة، وتحقق من المجموعات
النقية موضوعياً بـ`cluster()`:

```python
>>> report = corpus_topics(texts)
>>> by_topic = {}
>>> for doc in report.documents:
...     by_topic.setdefault(doc.primary_topic, []).append(doc.index)
>>> by_topic['sport']
[0, 1]
```

**بوابة جودة قبل التصنيف.** ‏`batch(texts)` يعلّم المستندات المعطوبة
أولاً؛ ثم `corpus_topics(texts)` يوجّه الناجين؛ ثم
`search(corpus, query)` يسترجع داخل موضوع.

**توسعة المعجم.** المستندات الخارجة عن المعاجم تعود غير مصنفة.  زرع
مصطلحات المجال وإعادة التشغيل:
`TopicClassifier().add_terms("economy", [...])` — المحرك يقبل
مصطلحات مخصصة وقت التشغيل (انظر [understanding.md](understanding.md)
للسطح المفرد).

## 11. ملاحظات لوكلاء الذكاء الاصطناعي

- ‏`corpus_topics(texts)` هو النداء **الوحيد** المطلوب لسؤال "صنّف
  هذه المجموعة من المستندات العربية موضوعياً وقل لي الموضوع المهيمن".
- مفاتيح `distribution` بترتيب أول ظهور؛ و`dominant_topic` يحل
  التعادل بأول ظهور — كلاهما حتمي ومتطابق بايت-بايت عبر العمليات.
- البطاقة `general` مع `primary_score == 0.0` تعني **لا دليل معجمي**
  — عاملها كـ"مجهول" لا كحكم سلبي؛ و`report.unclassified` يعدّها.
- أحكام المستندات مطابقة حقل-بحقل لـ`analyze_topics(text)` — يمكنك
  خلط السطحين بحرية.
- ‏JSON: ‏`to_json()` / `to_dict()` يطابقان مفاتيح حمولة CLI
  `--json` (مع ردّ `"texts"` في وضع CLI).
- التحقق يطابق `batch()`/`dedupe()`/`search()`/`cluster()`: الـ`str`
  المفرد والأعضاء غير الـ`str` يرفعون `InvalidTextError`؛ والمتكرر
  الفارغ تقرير صفري صالح.

## 12. أسئلة شائعة

**هل يستخدم نموذجاً أو الشبكة؟** لا — معاجم مواضيع منتقاة فوق 13
بطاقة مدمجة، قائم على القواعد بالكامل وحتمي.

**ما المواضيع الـ13؟** ‏`ALL_TOPICS` من
`aranorm.analysis.topic_classifier`: community وculture وeconomy
وeducation وenvironment وhistory وlegal وmedical وnews وreligious
وsocial وsport وtechnology — ‏13 معجماً نقاطياً؛ و`general` حكم
الاحتياط بلا علامات، ليس معجماً نقاطياً.

**لماذا عاد مستندي `general`؟** إما أنه فارغ أو ترقيمي فقط، أو أن لا
كلمة من كلماته (الحد الأدنى للطول 3) تظهر في أي معجم موضوع —
`topic_word_count == 0` والتقرير يعدّه غير مصنف.

**هل يطوي الهمزات/التشكيل مثل بقية المحركات؟** محرك المواضيع يزيل
التشكيل لكنه يطابق تهجئات المعجم بخلاف ذلك حرفياً — اكتب المستندات
بتهجئات المعجم القياسية (`الأسهم` لا `الاسهم`) أو ازرع بدائل عبر
`add_terms()`.

**هل هو حتمي؟** نعم — المجموعة نفسها تنتج JSON متطابقاً بايت-بايت في
كل عملية، مقفل بالاختبارات تحت ثلاث قيم `PYTHONHASHSEED`.
