# تحديد لهجات المجموعة في استدعاء واحد — `corpus_dialects()`

> **منذ 1.58.0.** استدعاء واحد يجيب عن سؤال اللهجات الذي يطرحه كل باني مجموعات عربية وكل أمين بيانات لهجية وكل خط واعٍ بالسجل عن أي مجموعة واردة: **أي تنويع من العربية يحمله كل مستند، نحو أي تنويع تميل المجموعة، وأي المستندات لا تحمل أي دليل لهجة على الإطلاق؟**

يعيد السطح استخدام المحرّك نفسه الذي عرّفته واجهة اللهجة المفردة دائماً — `DialectIdentifier`، مصنّف العلامات المعجمية الموزون على مستوى الكلمة فوق عشر تسميات من مخطط CAMeL — بلا **انحراف (zero drift)**: الأحكام لكل مستند داخل التقرير متطابقة حقلاً بحقل مع `dialect(t).to_dict()` (لغة، ثقة، علامة الفصحى). وفوق هذا الدليل يضيف السطح تجميعات المجموعة التي لم تحسبها الواجهة المفردة قط في تقرير واحد: مجاميع التسميات على مستوى المجموعة بترتيب قانوني، انقسام السجل الفصحى/اللَّهجة مع علم الفصحى المفترض الصادق، متوسط الثقة، التسمية المسيطرة، أكثر المستندات ثقة كنقطة فرز، والانقسام الصادق بين ذوي دليل اللهجة وغير ذويه — المستند الفارغ أو غير العربي (تسمية `UNK`، الثقة 0.0) يُبلَّغ *بلا دليل لهجة* ولا يُخترع له حكم واثق.

## المحتويات

- [1. لماذا سطح لهجات المجموعة](#1-لماذا-سطح-لهجات-المجموعة)
- [2. البدء السريع](#2-البدء-السريع)
- [3. قراءة التقرير](#3-قراءة-التقرير)
- [4. عدم الانحراف عن واجهة اللهجة](#4-عدم-الانحراف-عن-واجهة-اللهجة)
- [5. التسمية المسيطرة وقاعدة التكافؤ والفصحى المفترضة وقاعدة الصدق](#5-التسمية-المسيطرة-وقاعدة-التكافؤ-والفصحى-المفترضة-وقاعدة-الصدق)
- [6. corpus_dialects() مقابل dialect() مقابل cluster() مقابل style()](#6-corpus_dialects-مقابل-dialect-مقابل-cluster-مقابل-style)
- [7. التحقق والمدخلات الفارغة](#7-التحقق-والمدخلات-الفارغة)
- [8. تسلسل JSON](#8-تسلسل-json)
- [9. جلسة CLI](#9-جلسة-cli)
- [10. وصفات](#10-وصفات)
- [11. ملاحظات لوكلاء الذكاء الاصطناعي](#11-ملاحظات-لوكلاء-الذكاء-الاصطناعي)
- [12. أسئلة شائعة](#12-أسئلة-شائعة)

## 1. لماذا سطح لهجات المجموعة

حزمة اللهجات (`dialect()` و`DialectIdentifier`) تجيب عن سؤال واحد لكل **نص مفرد**: *ما لهجة هذا النص؟* وهي لم تحسب قط شيئاً عن **المجموعة**. ومع ذلك يحتاج كل باني مجموعات عربية وكل أمين بيانات لهجية وكل خط واعٍ بالسجل الجواب على مستوى المجموعة في تقرير واحد حتمي:

- ما لهجة كل مستند بثقته وعلامة الفصحى (الأحكام لكل مستند بترتيب الإدخال)؟
- نحو أي تسمية لهجية تميل المجموعة (التسمية المسيطرة + انقسام السجل + متوسط الثقة + مجاميع التسميات)؟
- أي المستندات لا تحمل **أي دليل لهجة** (الانقسام الصادق)؟
- أي الأحكام الفصحى **مفترضة** لا مقيسة (علم الفصحى المفترض)؟

`corpus_dialects(texts)` تحسب الطبقات الأربع في استدعاء واحد — أحكام لكل مستند، تجميعات المجموعة، علم الفصحى المفترض، وقائمة توصيات توجيه حتمية — بلا نماذج ولا شبكة ولا عشوائية.

## 2. البدء السريع

```python
from aranorm import corpus_dialects

corpus = [
    "إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق",
    "شخبارك؟ ابغى أروح السوق الحين",
    "هذا نص فصيح واضح في اللغة العربية الفصحى والكتاب دليل العلم",
    "بزاف ديال الشغل واش راك داير اليوم؟",
    "مرحبا",
    "",
    "Hello world",
]

report = corpus_dialects(corpus)          # استدعاء واحد فوق المجموعة كاملة
report.texts_count                        # 7
report.dominant_label                     # 'MSA'
report.dominant_count                     # 2
report.msa_count                          # 2
report.dialectal_count                    # 3
report.assumed_msa_count                  # 1 — الافتراض بلا علامات
report.mean_confidence                    # 0.5529
report.most_confident                     # 0 — نقطة فرز
(report.evidenced, report.unevidenced)    # (5, 2)
report.summary()
# 'Dialects: 7 text(s) — dominant label "MSA" (2 doc(s)); 2 MSA + 3 dialectal; 5 with dialect evidence + 2 without.'
```

## 3. قراءة التقرير

**طبقة المستند** — `report.documents` تحفظ ترتيب الإدخال؛ كل `DialectDoc` يحمل تسمية التنويع والثقة وعلامة الفصحى — متطابقاً حقلاً بحقل مع `dialect(t).to_dict()` زائد `index`:

```python
doc = report.documents[0]
doc.index                                 # 0
doc.dialect_label                         # 'EGY'
doc.confidence                            # 0.95
doc.is_msa                                # False
report.documents[2].to_dict()
# {'index': 2, 'dialect': 'MSA', 'confidence': 0.6200000000000001, 'is_msa': True}
report.documents[4].to_dict()
# {'index': 4, 'dialect': 'MSA', 'confidence': 0.4, 'is_msa': True}
```

**طبقة المجموعة** — التجميعات التي لم تحسبها الواجهة المفردة قط في تقرير واحد:

```python
report.label_counts
# {'EGY': 1, 'GLF': 1, 'LEV': 0, 'IRQ': 0, 'NOR': 1, 'TUN': 0, 'MSA': 2, 'YEM': 0, 'SDN': 0, 'MTN': 0}
```

`label_counts` دائماً بترتيب التسميات القانوني (`EGY` ثم `GLF` ثم `LEV` ثم `IRQ` ثم `NOR` ثم `TUN` ثم `MSA` ثم `YEM` ثم `SDN` ثم `MTN`) — الشكل لا يعتمد على الإدخال أبداً، والدلاء العشرة مجموعها دائماً `evidenced`. المستندات بلا دليل لهجة (تسمية `UNK`) ليست دلواً هنا؛ عدّاد `unevidenced` يغطيها. و`mean_confidence` يجري فوق **كل** المستندات (غير ذات الدليل تساهم بـ0.0).

## 4. عدم الانحراف عن واجهة اللهجة

يعيد السطح استخدام محرّك `DialectIdentifier` نفسه الذي عرّفته واجهة `dialect()` المفردة دائماً — الحقول لكل مستند متطابقة حقلاً بحقل مع `dialect(t).to_dict()` (زائد `index`):

```python
from aranorm import dialect

doc = report.documents[3]
engine = dialect(corpus[3])
{key: value for key, value in doc.to_dict().items() if key != "index"} == engine.to_dict()
# True — التسمية والثقة وعلامة الفصحى متطابقة
```

## 5. التسمية المسيطرة وقاعدة التكافؤ والفصحى المفترضة وقاعدة الصدق

`dominant_label` هي التسمية التي تحملها أكثر المستندات؛ وتكافؤات تُحلّ **بالتسمية القانونية الأسبق** (`EGY` قبل `GLF` قبل `LEV` قبل `IRQ` قبل `NOR` قبل `TUN` قبل `MSA` قبل `YEM` قبل `SDN` قبل `MTN`) — تعادل `EGY` مع `GLF` يميل إذن مصرياً:

```python
tie = corpus_dialects([
    "إزاي الحال؟ عايز أروح السوق",
    "شخبارك؟ ابغى أروح السوق",
])
tie.label_counts["EGY"]                   # 1
tie.label_counts["GLF"]                   # 1
tie.dominant_label                        # 'EGY' — التسمية القانونية الأسبق تربح التعادل 1-1
```

`most_confident` هو أعلى المستندات ذات الدليل ثقة (الفهرس الأسبق يربح التعادل؛ و`None` حين لا يحمل مستند دليلاً) — أنقى نموذج لصوت المجموعة:

```python
twin = corpus_dialects([
    "شخبارك؟ ابغى أروح السوق الحين",
    "شخبارك؟ ابغى أروح السوق الحين",
])
twin.most_confident                       # 0 — الثقة نفسها مرتين، فالفهرس الأسبق يربح
```

انقسام السجل يحمل علماً صدقاً لا تستطيع الواجهة المفردة التعبير عنه: حكم `MSA` بثقة `0.40` بالضبط هو **الافتراض بلا علامات** للمحرّك — مفترض لا مقيس. و`assumed_msa_count` يحصي تلك الأحكام منفصلة عن دليل علامات الفصحى الإيجابي:

```python
report.assumed_msa_count                  # 1 — "مرحبا" (لم تطابق أي علامة لهجية)
report.documents[4].confidence            # 0.4 — الافتراض بلا علامات
report.documents[2].confidence            # 0.62 — دليل علامات فصحى إيجابي (هذا + كان)
```

المستند الفارغ أو غير العربي (تسمية `UNK`، الثقة 0.0) يُبلَّغ **بلا دليل لهجة** — لا يُخترع له شيء، والتوصيات توجّه حتمياً:

```python
corpus_dialects(["الاجتماع يوم الاثنين", "...", "!!! ؟؟؟"]).recommendations
# ['2 document(s) carry no dialect evidence (UNK) — review them individually with dialect().',
#  "1 document(s) read as MSA only because no dialect marker matched (the engine's no-marker default) — confirm with dialect(supported=[...]) or use_camel_tools=True for model-level accuracy.",
#  'The corpus reads uniformly "MSA" — route it as a uniform-variety collection or inspect the wording with search().']
```

كتالوج التوصيات الكامل (كل قاعدة حتمية):

```python
corpus_dialects([
    "إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق",
    "ليه مش عايز تكمل؟ ياعني بقى كفاية",
    "إيه الأخبار؟ إمتى هتجي؟",
]).recommendations
# ['The corpus reads uniformly "EGY" — route it as a uniform-variety collection or inspect the wording with search().',
#  'The corpus leans EGY dialectal — run normalize() on the dialectal documents before feeding MSA-trained models.']

corpus_dialects([
    "هذا نص فصيح واضح في اللغة العربية الفصحى والكتاب دليل العلم",
    "إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق",
]).recommendations
# ['Mixed-variety corpus — route documents by their label_counts, group same-variety documents with cluster(), or rank sentences with search().',
#  'The corpus leans EGY dialectal — run normalize() on the dialectal documents before feeding MSA-trained models.',
#  "The corpus mixes registers (1 MSA + 1 dialectal) — keep the two registers separate for MSA-trained models or route the dialectal documents through the pipeline's dialect_id stage."]

corpus_dialects(["...", "!!! ؟؟؟", ""]).recommendations
# ['No dialect evidence in any document — the texts may be empty or non-Arabic; verify with dialect() on individual documents.']
```

## 6. corpus_dialects() مقابل dialect() مقابل cluster() مقابل style()

| السطح | النطاق | السؤال |
| --- | --- | --- |
| `dialect(text)` | نص واحد | تسمية التنويع والثقة وعلامة الفصحى لمستند مفرد |
| `corpus_dialects(texts)` | مجموعة | أحكام لكل مستند + مجاميع التسميات على مستوى المجموعة، انقسام السجل مع علم الفصحى المفترضة، متوسط الثقة، التسمية المسيطرة، أكثر المستندات ثقة كنقطة فرز |
| `cluster(texts)` | مجموعة | تجميع بتداخل المفردات — يجمّع بالكلمات المشتركة لا بالتنويع |
| `style(text)` | نص واحد | تقييم **السجل المتصل** (فصحى ↔ لهجة ↔ دردشة) لمستند مفرد — متصل لا تسمية تنويع |

اربطها: `corpus_dialects()` توجّه، `dialect()` تفحص مستنداً واحداً، `normalize()` تنظف المستندات اللهجية قبل النماذج المدرّبة على الفصحى، `cluster()` تجمّع بالمفردات، و`search()` ترتّب داخل مسار.

## 7. التحقق والمدخلات الفارغة

العقد نفسه الذي في بقية استدعاءات المجموعة — يُرفض `str` المفرد، ويُرفع الخطأ مع الفهرس للعناصر غير النصية، والقائمة الفارغة تقرير صفر صحيح:

```python
corpus_dialects("نص واحد مفرد")
# InvalidTextError: corpus_dialects() expects an iterable of str documents, got a single str

corpus_dialects(["نص سليم", 123])
# InvalidTextError: document at index 1 is int, expected str

empty = corpus_dialects([])
empty.texts_count                         # 0
empty.label_counts
# {'EGY': 0, 'GLF': 0, 'LEV': 0, 'IRQ': 0, 'NOR': 0, 'TUN': 0, 'MSA': 0, 'YEM': 0, 'SDN': 0, 'MTN': 0}
empty.dominant_label                      # None
empty.most_confident                      # None
empty.summary()                           # 'Empty corpus.'
```

## 8. تسلسل JSON

```python
payload = report.to_dict()
sorted(payload)
# ['assumed_msa_count', 'dialectal_count', 'documents', 'dominant_count', 'dominant_label',
#  'evidenced', 'label_counts', 'mean_confidence', 'most_confident', 'msa_count',
#  'recommendations', 'texts_count', 'unevidenced']
report.to_json()                          # نص JSON متطابق بايت-بايت لكل مجموعة في كل عملية
report.documents[0].to_dict()
# {'index': 0, 'dialect': 'EGY', 'confidence': 0.95, 'is_msa': False}
```

## 9. جلسة CLI

```console
$ cat texts.txt
إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق
شخبارك؟ ابغى أروح السوق الحين
هذا نص فصيح واضح في اللغة العربية الفصحى والكتاب دليل العلم

بزاف ديال الشغل واش راك داير اليوم؟

$ aranorm dialectreport -f texts.txt
Documents        : 4
Dominant label   : EGY (1 doc(s))
Register split   : 1 MSA + 3 dialectal
Assumed MSA      : 0 (no-marker default, not measured)
Mean confidence  : 0.87
Triage entry     : most confident #0
Evidenced        : 4 + 0 without dialect evidence
Label totals     :
  EGY : 1
  GLF : 1
  LEV : 0
  IRQ : 0
  NOR : 1
  TUN : 0
  MSA : 1
  YEM : 0
  SDN : 0
  MTN : 0
Documents        :
  #0 — EGY 0.95
  #1 — GLF 0.95
  #2 — MSA 0.62 (MSA)
  #3 — NOR 0.95
Recommendations  :
  - Mixed-variety corpus — route documents by their label_counts, group same-variety documents with cluster(), or rank sentences with search().
  - The corpus leans EGY dialectal — run normalize() on the dialectal documents before feeding MSA-trained models.
  - The corpus mixes registers (1 MSA + 3 dialectal) — keep the two registers separate for MSA-trained models or route the dialectal documents through the pipeline's dialect_id stage.
Summary          : Dialects: 4 text(s) — dominant label "EGY" (1 doc(s)); 1 MSA + 3 dialectal; 4 with dialect evidence + 0 without.
```

يطبع `--json` الحمولة الكاملة زائد صدى `"texts"` لمستندات الإدخال (بلا انحراف عن الواجهة البرمجية). الملف المفقود يخرج برمز 1 والسبب على stderr؛ والأسطر الفارغة تُتخطى.

## 10. وصفات

**فرز التطبيع قبل النماذج.** المجموعة المسيطرة لهجياً توجّه إلى `normalize()` أولاً — التسمية المسيطرة تسمّي التنويع، و`most_confident` يعطيك أنقى مثال لعرضه على أصحاب القرار:

```python
corpus[report.most_confident]             # أنقى صوت في المجموعة
```

**الترتيب داخل مسار لهجي.** قسّم المجموعة بالتسمية ثم رتّب داخل كل دلو بـ`search()`:

```python
from aranorm import search

hits = search([corpus[3], corpus[0], corpus[1]], "السوق")
[(h.index, round(h.score, 4)) for h in hits.hits]   # [(2, 0.5485), (1, 0.4039)]
hits.matched_docs                         # 2
```

**تقسيمات تدريب واعية بالسجل.** `msa_count` + `dialectal_count` يعطيان تقسيم السجل للنماذج المدرّبة على الفصحى: افصل السجلين، أو وجّه المستندات اللهجية عبر مرحلة `dialect_id` في خط المعالجة.

**تحقق من الفصحى المفترضة المتخلفة.** المستندات خلف `assumed_msa_count` لا تحمل أي دليل علامات لهجية — أكّدها بـ`dialect(supported=["EGY", "GLF", ...])` لتقييد المرشحين، أو بفعّل `use_camel_tools=True` لدقة على مستوى النموذج (فوق 90% على MADAR).

## 11. ملاحظات لوكلاء الذكاء الاصطناعي

- استيراد واحد: `from aranorm import corpus_dialects` — استدعاء واحد فوق أي قابل للتكرار من `str` (قائمة، مولّد، أسطر ملف).
- بلا انحراف: حقول كل مستند تساوي `dialect(doc).to_dict()` حقلاً بحقل (زائد `index`)؛ لا تعيد بناء التجميع فوق حلقات `dialect()` — تجميعات المجموعة (`label_counts` و`msa_count` و`dialectal_count` و`assumed_msa_count` و`mean_confidence` و`dominant_label` و`most_confident` و`evidenced`/`unevidenced`) محسوبة أصلاً حتمياً.
- `label_counts` بترتيب التسميات القانوني الثابت (`EGY`، `GLF`، `LEV`، `IRQ`، `NOR`، `TUN`، `MSA`، `YEM`، `SDN`، `MTN`) بغض النظر عن الإدخال ومجموعها دائماً `evidenced`؛ عامل `dominant_label` كميلاً لا كحقيقة — افحص `dominant_count` و`mean_confidence` قبل التصرف.
- `most_confident` **فهرس في قائمة الإدخال** (أو `None` حين لا يحمل مستند دليلاً) — حُلّه على `report.documents[idx]`.
- علم `assumed_msa_count`: حكم `MSA` بثقة `0.40` بالضبط هو افتراض المحرّك بلا علامات — مفترض لا مقيس؛ ودليل علامات الفصحى الإيجابي يجلس فوقه (0.62 فأكثر).
- انقسام `evidenced` / `unevidenced` على دليل اللهجة: المستند الفارغ أو غير العربي (تسمية `UNK`، الثقة 0.0) *بلا دليل لهجة* ولا حكم واثق.
- المجموعة المسيطرة لهجياً تضيف توصية التطبيع قبل النماذج الفصحى؛ والمجموعة المختلطة السجل تضيف توصية فصل السجلات توجّه إلى مرحلة `dialect_id` في خط المعالجة.
- `InvalidTextError` لـ`str` مفرد (مرّر قائمة بعنصر واحد) أو لعناصر غير `str` (الخطأ يسمّي الفهرس).
- القوائم الفارغة صحيحة وتنتج تقرير الصفر الصادق (بهيكل `label_counts` القانوني الصفري كله)؛ لا استثناء يُلتقط حول الإدخال الفارغ.
- `report.summary()` وصف حتمي بسطر واحد آمن للسجلات وآثار الوكلاء.
- أمر CLI ‏`aranorm dialectreport -f FILE [--json]` يمر عبر السطح نفسه — مخرجات JSON تساوي `to_dict()` زائد صدى `"texts"`.

## 12. أسئلة شائعة

**هل يستخدم corpus_dialects() نموذجاً؟**
لا. يشغّل المصنّف الاستدلالي الحتمي المدمج (`DialectIdentifier`، علامات معجمية موزونة على مستوى الكلمة فوق عشر تسميات من مخطط CAMeL، مطابقة كاملة الرمز واعية بالحدود، ثقة مقصوصة عند 0.95) فوق كل مستند — بلا نماذج ولا شبكة، حتمي بالكامل. لدقة على مستوى النموذج (فوق 90% على MADAR) ثبّت CAMeL Tools ومرّر `use_camel_tools=True` إلى `dialect()` المفردة؛ وسطح المجموعة يشغّل دائماً الاستدلالي الخالي من التبعيات.

**لماذا حصل مستندي على تسمية "UNK" بثقة 0.0؟**
لم يجد المحرّك محتوى عربياً (نص فارغ أو نظام كتابة خارج المدى العربي). يُبلَّغ مستند كهذا *بلا دليل لهجة* — لا يحصى قط في `label_counts` أو `dominant_label` أو `most_confident`، ويساهم بـ0.0 في `mean_confidence`.

**ما هو assumed_msa_count؟**
افتراض المحرّك بلا علامات: نص عربي لم تطابق فيه علامة لهجية واحدة يُقرأ `MSA` بثقة `0.40` بالضبط. حكم كهذا *مفترض لا مقيس* — يحصيه تقرير المجموعة منفصلاً لتؤكده بـ`dialect(supported=[...])` أو بأدوات CAMeL قبل الوثوق بانقسام السجل.

**ما الذي يحصى في dominant_label — الثقات أم المستندات؟**
المستندات. `label_counts` و`dominant_count` تحصيان المستندات لكل تسمية؛ و`mean_confidence` يجمع الثقات. قد تميل مجموعة إلى `MSA` بعدد المستندات بينما مستنداتها اللهجية تحمل الثقات الأعلى — اقرأ الطبقتين قبل التصرف.

**لماذا حصل مستند لهجي على ثقة 0.76 بعلامة واحدة؟**
الثقة الاستدلالية الناعمة هي `0.55 + gap·0.05 + top_score·0.02` مقصوصة عند 0.95 — مطابقة علامة واحدة تهبط إذن بين 0.62 و0.76 حسب الفجوة. الثقة قوة ميل لا احتمال.

**هل التقرير حتمي؟**
نعم — بلا نماذج ولا عشوائية؛ المجموعة نفسها تعطي `to_json()` متطابقاً بايت-بايت في كل عملية (مقفل انحدارياً تحت ثلاث قيم `PYTHONHASHSEED`).

**ما الفرق عن style()؟**
تقييم `style()` يقيس **متصل السجل** لنص مفرد (فصحى ↔ لهجة ↔ إشارات الدردشة الرقمية) في مؤشر واحد؛ بينما تُسند `corpus_dialects()` لكل مستند **تسمية تنويع** (عشر تسميات من مخطط CAMeL) وتضيف طبقة تنويع المجموعة. النص الرسمي ومقال الأخبار الفصحى كلاهما "رسمي" على `style()`، لكن `corpus_dialects()` تفصل تنويعيهما.
