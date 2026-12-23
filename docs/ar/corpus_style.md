# تحليل أسلوب المجموعة في استدعاء واحد — `corpus_style()`

> **منذ 1.59.0.** استدعاء واحد يجيب عن سؤال السجل الذي يطرحه كل باني مجموعات عربية وكل أمين محتوى وكل خط واعٍ بالسجل عن أي مجموعة واردة: **بأي سجل مكتوب كل مستند، نحو أي سجل تميل المجموعة، وأي المستندات لا تحمل أي دليل سجل على الإطلاق؟**

يعيد السطح استخدام المحرّك نفسه الذي عرّفته واجهة الأسلوب المفردة دائماً — `StyleAnalyzer`، مُسجّل السجل المعجمي والنمطي الحتمي فوق عائلات الإشارات الثلاث (العلامات الفصيحة، العلامات العامية، الإشارات الرقمية) — بلا **انحراف (zero drift)**: الأحكام لكل مستند داخل التقرير متطابقة حقلاً بحقل مع `style(t).to_dict()` (التسمية، مؤشر الأسلوب، الإشارات، عدد الإيموجي). وفوق هذا الدليل يضيف السطح تجميعات المجموعة التي لم تحسبها الواجهة المفردة قط في تقرير واحد: مجاميع التسميات على مستوى المجموعة بالترتيب القانوني (خمس تسميات سجل)، انقسام السجل فصيح/عامي/مختلط مع علم الرقمي المفترض الصادق، متوسط المؤشر، التسمية المسيطرة، أكثر المستندات فصاحة وعامية كنقطتي فرز، والانقسام الصادق بين ذوي دليل السجل وغير ذويه — المستند الذي لا يطابقه أي علامة أو إشارة يُبلَّغ *بلا دليل سجل* ولا يُخترع له حكم واثق.

## المحتويات

- [1. لماذا سطح أسلوب المجموعة](#1-لماذا-سطح-أسلوب-المجموعة)
- [2. البدء السريع](#2-البدء-السريع)
- [3. قراءة التقرير](#3-قراءة-التقرير)
- [4. عدم الانحراف عن واجهة الأسلوب](#4-عدم-الانحراف-عن-واجهة-الأسلوب)
- [5. التسمية المسيطرة وقاعدة التكافؤ والرقمي المفترض وقاعدة الصدق](#5-التسمية-المسيطرة-وقاعدة-التكافؤ-والرقمي-المفترض-وقاعدة-الصدق)
- [6. corpus_style() مقابل style() مقابل cluster() مقابل dialects()](#6-corpus_style-مقابل-style-مقابل-cluster-مقابل-dialects)
- [7. التحقق والمدخلات الفارغة](#7-التحقق-والمدخلات-الفارغة)
- [8. تسلسل JSON](#8-تسلسل-json)
- [9. جلسة CLI](#9-جلسة-cli)
- [10. وصفات](#10-وصفات)
- [11. ملاحظات لوكلاء الذكاء الاصطناعي](#11-ملاحظات-لوكلاء-الذكاء-الاصطناعي)
- [12. أسئلة شائعة](#12-أسئلة-شائعة)

## 1. لماذا سطح أسلوب المجموعة

حزمة السجل (`style()` و`StyleAnalyzer`) تجيب عن سؤال واحد لكل **نص مفرد**: *ما مؤشر السجل الرسمي ↔ العامي ↔ الرقمي لهذا النص؟* وهي لم تحسب قط شيئاً عن **المجموعة**. ومع ذلك يحتاج كل باني مجموعات عربية وكل أمين محتوى وكل خط واعٍ بالسجل الجواب على مستوى المجموعة في تقرير واحد حتمي:

- ما سجل كل مستند بمؤشره وشاراته الثلاث وعدّادات أدلته (الأحكام لكل مستند بترتيب الإدخال)؟
- نحو أي تسمية سجل تميل المجموعة (التسمية المسيطرة + انقسام السجل + متوسط المؤشر + مجاميع التسميات)؟
- أي المستندات لا تحمل **أي دليل سجل** (الانقسام الصادق)؟
- أي الأحكام الرقمية **مفترضة** لا مقيسة (علم الرقمي المفترض)؟

`corpus_style(texts)` تحسب الطبقات الأربع في استدعاء واحد — أحكام لكل مستند، تجميعات المجموعة، علم الرقمي المفترض، وقائمة توصيات توجيه حتمية — بلا نماذج ولا شبكة ولا عشوائية.

## 2. البدء السريع

```python
from aranorm import corpus_style

corpus = [
    "كي ننجز لذا نبني وبالتالي نستمر في تنفيذ التوصيات",
    "يلا حبيبي شو الجديد ممتااااااز 😂🔥",
    "لدي هنا خطة العمل والتي تنظم المهام لذا نبدأ بها صباح كل يوم من أيام الأسبوع",
    "هذه رحلة طويلة جداً عبر البحار يعني مغامرة لا تنسى مع الأصدقاء",
    "مرحبا",
    "",
    "Hello world",
]

report = corpus_style(corpus)             # استدعاء واحد فوق المجموعة كاملة
report.texts_count                        # 7
report.dominant_label                     # 'formal'
report.dominant_count                     # 1
report.formal_side                        # 2 — formal + semi_formal
report.casual_side                        # 1 — informal + الرقمي الموثق
report.mixed_count                        # 1
report.assumed_digital_count              # 3 — الافتراضي المحايد لم يقس
report.mean_index                         # -0.0596
report.most_formal                        # 0 — نقطة فرز
report.most_casual                        # 1 — نقطة فرز
(report.evidenced, report.unevidenced)    # (4, 3)
report.summary()
# 'Style: 7 text(s) — dominant label "formal" (1 doc(s)); 2 formal-side + 1 casual-side + 1 mixed; 4 with register evidence + 3 without.'
```

## 3. قراءة التقرير

**طبقة المستند** — `report.documents` تحفظ ترتيب الإدخال؛ كل `StyleDoc` يحمل تسمية السجل ومؤشر الأسلوب وشارات الإشارات الثلاث وعدّادات الأدلة — متطابقاً حقلاً بحقل مع `style(t).to_dict()` (قوائم الأدلة مطوية في عدّادات) زائد `index`:

```python
doc = report.documents[0]
doc.index                                 # 0
doc.label                                 # 'formal'
doc.style_index                           # 0.15
doc.formal_count                          # 3
doc.colloquial_count                      # 0
doc.digital_hits                          # 0
report.documents[1].to_dict()
# {'index': 1, 'label': 'informal', 'style_index': -0.59,
#  'signals': {'formal_markers': 0.0, 'colloquial_markers': 0.6, 'digital_signals': 1.0},
#  'formal_count': 0, 'colloquial_count': 3, 'digital_hits': 2, 'emoji_count': 2}
report.documents[2].to_dict()
# {'index': 2, 'label': 'semi_formal', 'style_index': 0.05625,
#  'signals': {'formal_markers': 0.125, 'colloquial_markers': 0.0, 'digital_signals': 0.0},
#  'formal_count': 2, 'colloquial_count': 0, 'digital_hits': 0, 'emoji_count': 0}
```

**طبقة المجموعة** — التجميعات التي لم تحسبها الواجهة المفردة قط في تقرير واحد:

```python
report.label_counts
# {'formal': 1, 'semi_formal': 1, 'informal': 1, 'mixed': 1, 'digital': 0}
```

`label_counts` دائماً بالترتيب القانوني للتسميات (`formal`، `semi_formal`، `informal`، `mixed`، `digital`) — الشكل لا يعتمد أبداً على الإدخال، والدلاء الخمسة تجمع دائماً إلى `evidenced`. المستندات بلا دليل سجل *لا تدلَّج هنا*؛ عدّاد `unevidenced` يغطيها. و`mean_index` يجري فوق **كل** المستندات (غير الموثقة تساهم 0.0). ودلاء الانقسام تجمع إلى المجموع نفسه: `formal_side + casual_side + mixed_count == evidenced`.

## 4. عدم الانحراف عن واجهة الأسلوب

السطح يعيد استخدام محرّك `StyleAnalyzer` نفسه الذي عرّفته واجهة `style()` المفردة دائماً — حقول كل مستند متطابقة حقلاً بحقل مع `style(t).to_dict()` (زائد `index`):

```python
from aranorm import style

doc = report.documents[0]
engine = style(corpus[0])
d = {k: v for k, v in doc.to_dict().items() if k != "index"}
d["label"] == engine.to_dict()["label"] and d["style_index"] == engine.to_dict()["style_index"]
# True — التسمية والمؤشر والإشارات وعدد الإيموجي متطابقة؛ وعدّادات الأدلة تساوي أطوال
# قوائم formal_words / colloquial_words / elongations في style()
```

## 5. التسمية المسيطرة وقاعدة التكافؤ والرقمي المفترض وقاعدة الصدق

`dominant_label` هي التسمية التي يحملها أكثر المستندات؛ التعادلات تُحل لـ**التسمية القانونية الأسبق** (`formal` قبل `semi_formal` قبل `informal` قبل `mixed` قبل `digital`) — التعادل بين `formal` و`informal` يميل إذن فصاحة:

```python
tie = corpus_style([
    "كي ننجز لذا نبني وبالتالي نستمر في تنفيذ التوصيات",
    "يلا حبيبي شو الجديد ممتااااااز 😂🔥",
])
tie.label_counts["formal"]                # 1
tie.label_counts["informal"]              # 1
tie.dominant_label                        # 'formal' — التسمية القانونية الأسبق تكسب التعادل 1-1
```

`most_formal` و`most_casual` نقطتا الفرز — المستندان الموثقان بأعلى وأدنى `style_index` (الفهرس الأسبق يكسب التعادل؛ `None` عندما لا يحمل أي مستند دليلاً):

```python
twin = corpus_style(["يلا حبيبي شو الجديد", "يلا حبيبي شو الجديد"])
twin.most_formal                          # 0 — المؤشر نفسه مرتين، الفهرس الأسبق يكسب
twin.most_casual                          # 0 — المستند نفسه الطرفان
```

انقسام السجل يحمل علماً صدقاً لا تستطيع الواجهة المفردة التعبير عنه: المستند الذي يطابقه **صفر** دليل (لا كلمة فصيحة، لا كلمة عامية، لا إشارة رقمية، لا إيموجي) يقرأ `digital` عند المؤشر `0.0` — **الافتراضي المحايد** للمحرك، مفترضاً لا مقيساً. و`assumed_digital_count` يعدّ تلك المستندات منفصلة عن المستندات الرقمية الموثقة (النصوص الحاملة لإيموجي أو عامية الشبكة التي تهبط فعلاً في نطاق digital):

```python
report.assumed_digital_count              # 3 — "مرحبا" و"" و"Hello world" (صفر دليل)
report.label_counts["digital"]            # 0 — لا مستند رقمي موثق في هذه المجموعة
```

المستند الذي لا يطابقه أي علامة أو إشارة يُبلَّغ **بلا دليل سجل** — لا يُخترع له شيء، والتوصيات توجّه حتمياً:

```python
corpus_style(["الاجتماع يوم الاثنين", "...", "!!! ؟؟؟"]).recommendations
# ['1 document(s) carry no register evidence (the engine's neutral digital default at index 0.0) — assumed, not measured; review them individually with style().',
#  'The corpus reads uniformly "digital" — route it as a uniform-register collection or inspect the wording with search().']
```

كتالوج التوصيات الكامل (كل قاعدة حتمية):

```python
corpus_style([
    "يلا حبيبي شو الجديد",
    "يلا حبيبي شو الجديد",
    "يعني ماشي بس خلاص ونشوف",
]).recommendations
# ['The corpus reads uniformly "informal" — route it as a uniform-register collection or inspect the wording with search().',
#  'The corpus leans informal dialectal — run normalize() on the informal documents before feeding MSA-trained models.',
#  'Triangulate the register spread at document #0 (most formal, index -0.30) and #2 (most casual, index -0.32).']

corpus_style([
    "كي ننجز لذا نبني وبالتالي نستمر في تنفيذ التوصيات",
    "يلا حبيبي شو الجديد ممتااااااز 😂🔥",
]).recommendations
# ['Mixed-register corpus — route documents by their label_counts, group same-register documents with cluster(), or rank sentences with search().',
#  'The corpus mixes registers (1 formal-side + 1 casual-side + 0 mixed) — keep the two registers separate for MSA-trained models or normalize the casual documents first.',
#  'Triangulate the register spread at document #0 (most formal, index +0.15) and #1 (most casual, index -0.59).']

corpus_style(["...", "!!! ؟؟؟", ""]).recommendations
# ['No register evidence in any document — the texts may be empty, neutral prose or non-Arabic; verify with style() on individual documents.']
```

## 6. corpus_style() مقابل style() مقابل cluster() مقابل dialects()

| السطح | النطاق | السؤال |
| --- | --- | --- |
| `style(text)` | نص واحد | درجة السجل الرسمي ↔ العامي ↔ الرقمي لمستند واحد |
| `corpus_style(texts)` | مجموعة | أحكام لكل مستند + مجاميع التسميات على مستوى المجموعة، انقسام السجل مع علم الرقمي المفترض، متوسط المؤشر، التسمية المسيطرة، نقطتا فرز most-formal / most-casual |
| `cluster(texts)` | مجموعة | تجميع بتداخل المفردات — يجمّع بالكلمات المشتركة لا بالسجل |
| `corpus_dialects(texts)` | مجموعة | تسميات **التنويع** لكل مستند (عشر تسميات لهجية من مخطط CAMeL) — سؤال متعامد مع السجل |

اربطها: `corpus_style()` توجّه بالسجل، `style()` تفحص مستنداً واحداً، `normalize()` تنظّف المستندات العامية قبل نماذج الفصحى، `cluster()` تجمّع بالمفردات، `corpus_dialects()` تجيب عن سؤال التنويع، `search()` تُرتب داخل كل دلو.

## 7. التحقق والمدخلات الفارغة

العقد نفسه الذي تعهده باقي استدعاءات المجموعة — `str` مفرد مرفوض، الأعضاء غير النصية ترفع مع الفهرس، والمتكرر الفارغ تقرير صفرية صالحة:

```python
corpus_style("نص واحد مفرد")
# InvalidTextError: corpus_style() expects an iterable of str documents, got a single str

corpus_style(["نص سليم", 123])
# InvalidTextError: document at index 1 is int, expected str

empty = corpus_style([])
empty.texts_count                         # 0
empty.label_counts
# {'formal': 0, 'semi_formal': 0, 'informal': 0, 'mixed': 0, 'digital': 0}
empty.dominant_label                      # None
empty.most_formal                         # None
empty.most_casual                         # None
empty.summary()                           # 'Empty corpus.'
```

## 8. تسلسل JSON

```python
payload = report.to_dict()
sorted(payload)
# ['assumed_digital_count', 'casual_side', 'documents', 'dominant_count', 'dominant_label',
#  'evidenced', 'formal_side', 'label_counts', 'mean_index', 'mixed_count', 'most_casual',
#  'most_formal', 'recommendations', 'texts_count', 'unevidenced']
report.to_json()                          # سلسلة JSON متطابقة بايتياً لكل مجموعة في كل عملية
report.documents[0].to_dict()
# {'index': 0, 'label': 'formal', 'style_index': 0.15,
#  'signals': {'formal_markers': 0.3333333333333333, 'colloquial_markers': 0.0, 'digital_signals': 0.0},
#  'formal_count': 3, 'colloquial_count': 0, 'digital_hits': 0, 'emoji_count': 0}
```

## 9. جلسة CLI

```console
$ cat texts.txt
كي ننجز لذا نبني وبالتالي نستمر في تنفيذ التوصيات
يلا حبيبي شو الجديد ممتااااااز 😂🔥
لدي هنا خطة العمل والتي تنظم المهام لذا نبدأ بها صباح كل يوم
هذه رحلة طويلة جداً عبر البحار يعني مغامرة لا تنسى مع الأصدقاء
مرحبا

$ aranorm stylereport -f texts.txt
Documents        : 5
Dominant label   : formal (1 doc(s))
Register split   : 2 formal-side + 1 casual-side + 1 mixed
Assumed digital  : 1 (neutral-band default, not measured)
Mean index       : -0.08
Triage entry     : most formal #0 / most casual #1
Evidenced        : 4 + 1 without register evidence
Label totals     :
  formal      : 1
  semi_formal : 1
  informal    : 1
  mixed       : 1
  digital     : 0
Documents        :
  #0 — formal +0.15
  #1 — informal -0.59
  #2 — semi_formal +0.07
  #3 — mixed -0.03
  #4 — digital +0.00
Recommendations  :
  - 1 document(s) carry no register evidence (the engine's neutral digital default at index 0.0) — assumed, not measured; review them individually with style().
  - Mixed-register corpus — route documents by their label_counts, group same-register documents with cluster(), or rank sentences with search().
  - The corpus mixes registers (2 formal-side + 1 casual-side + 1 mixed) — keep the two registers separate for MSA-trained models or normalize the casual documents first.
  - Triangulate the register spread at document #0 (most formal, index +0.15) and #1 (most casual, index -0.59).
Summary          : Style: 5 text(s) — dominant label "formal" (1 doc(s)); 2 formal-side + 1 casual-side + 1 mixed; 4 with register evidence + 1 without.
```

`--json` يطبع الحمولة الكاملة مع صدى `"texts"` لمستندات الإدخال (بلا انحراف عن الـAPI). ملف مفقود يخرج برمز 1 والسبب على stderr؛ والأسطر الفارغة تُتخطى.

## 10. وصفات

**وجّه بالسجل ثم رتّب داخل الدلو.** دلّج المجموعة بالتسمية، ثم رتّب داخل كل دلو بـ`search()`:

```python
from aranorm import corpus_style, search

corpus = [
    "كي ننجز لذا نبني وبالتالي نستمر في تنفيذ التوصيات",
    "التوصيات الجديدة تعزز جودة التعليم في المدارس",
    "لدي هنا خطة العمل والتي تنظم المهام لذا نبدأ بها صباح كل يوم",
    "يلا حبيبي شو الجديد ممتااااااز",
    "شخبارك؟ ابغى أروح السوق الحين",
    "مرحبا",
]
report = corpus_style(corpus)
formal_bucket = [i for i, d in enumerate(report.documents) if d.label in ("formal", "semi_formal")]
formal_bucket                             # [0, 1, 2]

hits = search([corpus[i] for i in formal_bucket], "التوصيات")
[(h.index, round(h.score, 4)) for h in hits.hits]
# [(1, 0.5366), (0, 0.4851)] — المستند #1 يتصدر داخل الدلو الفصيح
```

**نظّف الجانب العامي قبل نماذج الفصحى.** عدّاد `casual_side` يسمّي المستندات التي تُنظف أولاً؛ وانتبه لعلم الصدق — المستند الرقمي المفترض (صفر دليل) لا يحمل أي إشارة سجل أصلاً، فوجّه على المستندات الموثقة فقط:

```python
casual = [
    i for i, d in enumerate(report.documents)
    if d.label in ("informal", "digital") and (d.colloquial_count or d.digital_hits or d.emoji_count)
]
casual                                    # [3] — المستندات العامية الموثقة
```

**تقسيمات تدريب واعية بالسجل.** `formal_side` + `casual_side` + `mixed_count` تعطي الانقسام الثلاثي لنماذج الفصحى: أبقِ الجانب الفصيح كما هو، نظّف الجانب العامي، وراجع المستندات المختلطة فرادى.

**تحقق من المتخلفات الرقمية المفترضة.** المستندات وراء `assumed_digital_count` لا تحمل أي دليل سجل — قد تكون نثراً فصيحاً محايداً لم يطابقه أي علامة ببساطة. أكّدها بـ`style()` على المستند المفرد (قوائم `formal_words` / `colloquial_words` / `elongations` فيه تُظهر بالضبط ما طابق وما لم يطابق).

## 11. ملاحظات لوكلاء الذكاء الاصطناعي

- استيراد واحد: `from aranorm import corpus_style` — استدعاء واحد فوق أي متكرر من مستندات `str` (قائمة، مولد، أسطر ملف).
- بلا انحراف: حقول كل مستند تساوي `style(doc).to_dict()` حقلاً بحقل (زائد `index`؛ قوائم الأدلة مطوية في عدّادات) — لا تعيد تنفيذ التجميع فوق حلقات `style()`؛ تجميعات المجموعة (`label_counts`، `formal_side`، `casual_side`، `mixed_count`، `assumed_digital_count`، `mean_index`، `dominant_label`، `most_formal`، `most_casual`، `evidenced`/`unevidenced`) محسوبة حتمياً بالفعل.
- `label_counts` بالترتيب القانوني الثابت للتسميات (`formal`، `semi_formal`، `informal`، `mixed`، `digital`) بغض النظر عن الإدخال وتجمع دائماً إلى `evidenced`؛ عامل `dominant_label` كميل لا كحقيقة — افحص `dominant_count` و`mean_index` قبل الفعل.
- `most_formal` و`most_casual` **فهرسان في قائمة الإدخال** (أو `None` عندما لا يحمل أي مستند دليلاً) — حلهما مقابل `report.documents[idx]`.
- علم `assumed_digital_count`: المستند صفر الدليل يقرأ `digital` عند المؤشر `0.0` — الافتراضي المحايد للمحرك، مفترض لا مقيس؛ والمستندات الرقمية الموثقة (النصوص الحاملة لإيموجي/عامية الشبكة التي تهبط فعلاً في نطاق digital) تدلَّج في `label_counts["digital"]`.
- الانقسام الصادق `evidenced` / `unevidenced` على دليل السجل: المستند الذي لا يطابقه أي علامة أو إشارة *بلا دليل سجل* ولا حكم واثق قط.
- المجموعة العامية المسيطرة تضيف توصية التنظيف قبل نماذج الفصحى؛ والمجموعة مختلطة السجل تضيف توصية فصل السجل؛ وعندما تختلف نقطتا الفرز تُسمَّى الفتحة عند `most_formal` و`most_casual`.
- `InvalidTextError` لـ`str` مفرد (مرّر قائمة بعنصر واحد) أو أعضاء غير نصيين (الخطأ يسمّي الفهرس).
- المتكررات الفارغة صالحة وتنتج التقرير الصفري الصادق (بهيكل `label_counts` الصفري القانوني)؛ لا استثناء يُلتقط حول الإدخال الفارغ.
- `report.summary()` وصف حتمي من سطر واحد آمن للسجلات وآثار الوكلاء.
- أمر CLI `aranorm stylereport -f FILE [--json]` يمر عبر السطح نفسه — خرج JSON يساوي `to_dict()` زائد صدى `"texts"`.

## 12. أسئلة شائعة

**هل تستخدم corpus_style() نموذجاً؟**
لا. تجري مُسجّل السجل الحتمي المدمج (`StyleAnalyzer`، معجمي ونمطي فوق عائلات الإشارات الثلاث — العلامات الفصيحة للفصحى، العلامات العامية، الإشارات الرقمية) فوق كل مستند — بلا نماذج ولا شبكة، حتمية بالكامل.

**لماذا حصل مستندي على تسمية "digital" ومؤشر 0.0؟**
لم يجد المحرك أي دليل سجل إطلاقاً (نص فارغ، أو نص علامات ترقيم فقط، أو نثر عربي محايد لم يطابقه أي علامة فصيحة أو عامية ولا يحمل إيموجي أو استطالة). النطاق المحايد `(-0.03, 0.03]` يُسند إلى `digital` — ومثل هذا المستند يُبلَّغ *بلا دليل سجل* (يُعدّ في `unevidenced` و`assumed_digital_count`)؛ ولا يُحتسب قط نحو `label_counts` أو `dominant_label` أو نقطتي الفرز، ويساهم 0.0 في `mean_index`.

**ما هو assumed_digital_count؟**
عدّ المستندات صفر الدليل التي تقرأ `digital` عند المؤشر `0.0` — الافتراضي المحايد للمحرك. ذلك الحكم *مفترض لا مقيس*: تقرير المجموعة يعدّ تلك المستندات منفصلة لتستطيع مراجعتها بـ`style()` قبل الوثوق بانقسام السجل. ويساوي `unevidenced` دائماً.

**لماذا جاء نصي الحامل للإيموجي "informal" لا "digital"؟**
الإشارات الرقمية تدخل المؤشر بوزن `0.35`: التكثيف الرقمي القوي (إيموجي متعددة فوق نص قصير) يدفع المؤشر إلى `-0.35`، وهو يعبر عتبة العامية `-0.25`. ونطاق `digital` `(-0.03, 0.03]` يُبلغ إما بتكثيف رقمي *ضعيف* فوق نص طويل (رقمي موثق) أو بصفر دليل (رقمي مفترض). وكلا الطبقتين يُبلَّغ عنهما بصدق.

**ما الذي يُحتسب نحو dominant_label — المؤشرات أم المستندات؟**
المستندات. `label_counts` و`dominant_count` تعدّ المستندات لكل تسمية؛ و`mean_index` يجمع المؤشرات. قد تميل مجموعة `formal` بعدد المستندات بينما مستنداتها العامية تحمل المؤشرات الأشد تطرفاً — اقرأ الطبقتين قبل الفعل.

**هل التقرير حتمي؟**
نعم — بلا نماذج ولا عشوائية؛ المجموعة نفسها تنتج `to_json()` متطابقاً بايتياً في كل عملية (مقفل انحدارياً تحت ثلاث قيم `PYTHONHASHSEED`).

**كيف تختلف عن dialects()/corpus_dialects()؟**
السجل والتنويع سؤالان متعامدان. `corpus_style()` تسأل *كيف* كُتب المستند (نثر فصيح للفصحى أم دردشة لهجية أم دردشة رقمية)؛ و`corpus_dialects()` تسأل *أي تنويع* يحمله (EGY، GLF، LEV، ... MSA). تغريدة بلهجة خليجية وتغريدة بلهجة مصرية تضع كلتاهما "informal" على `corpus_style()`، لكن `corpus_dialects()` تفصل GLF عن EGY.
