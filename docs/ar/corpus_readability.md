# قراءة المجموعة في استدعاء واحد — `corpus_readability()`

> **منذ 1.57.0.** استدعاء واحد يجيب عن سؤال القراءة الذي تطرحه كل عملية تجريخ لصحيفة محتوى وكل باني منهج تعليمي وكل خط تبسيط عن أي مجموعة واردة: **ما مدى صعوبة قراءة كل مستند، نحو أي مستوى صعوبة تميل المجموعة، وأي المستندات لا تحمل أي دليل قراءة على الإطلاق؟**

يعيد السطح استخدام المحرّك نفسه الذي عرّفته حزمة التقييم دائماً — `ArabicReadabilityAnalyzer` بمكوناته الخمسة الموزونة (طول الجملة 30%، طول الكلمة 20%، ثراء المفردات 20%، علامات التعقيد 20%، كثافة التشكيل 10%) وبدرجة القراءة العربية المستوحاة من Flesch من 0 إلى 100 حيث الأعلى أسهل — بلا **انحراف (zero drift)**: الأحكام لكل مستند داخل التقرير متطابقة حقلاً بحقل مع `analyze_readability(text)` لكل مستند (ناقص `text_preview` المعاد). وفوق هذا الدليل يضيف السطح تجميعات المجموعة التي لم تحسبها الحزمة قط في تقرير واحد: مجاميع التسميات على مستوى المجموعة بترتيب قانوني، المتوسط مع مداه، التسمية المسيطرة بعدد مستنداتها، أسهل وأصعب مستند كنقاط فرز، والانقسام الصادق بين ذوي دليل القراءة وغير ذويه — المستند الفارغ أو عديم الكلمات (تسمية `unknown`، الدرجة 0.0) يُبلَّغ *بلا دليل قراءة* ولا يُخترع له حكم واثق.

## المحتويات

- [1. لماذا سطح قراءة المجموعة](#1-لماذا-سطح-قراءة-المجموعة)
- [2. البدء السريع](#2-البدء-السريع)
- [3. قراءة التقرير](#3-قراءة-التقرير)
- [4. عدم الانحراف عن حزمة التقييم](#4-عدم-الانحراف-عن-حزمة-التقييم)
- [5. التسمية المسيطرة وقاعدة التكافؤ وقاعدة الصدق](#5-التسمية-المسيطرة-وقاعدة-التكافؤ-وقاعدة-الصدق)
- [6. corpus_readability() مقابل analyze_readability() مقابل quality() مقابل batch()](#6-corpus_readability-مقابل-analyze_readability-مقابل-quality-مقابل-batch)
- [7. التحقق والمدخلات الفارغة](#7-التحقق-والمدخلات-الفارغة)
- [8. تسلسل JSON](#8-تسلسل-json)
- [9. جلسة CLI](#9-جلسة-cli)
- [10. وصفات](#10-وصفات)
- [11. ملاحظات لوكلاء الذكاء الاصطناعي](#11-ملاحظات-لوكلاء-الذكاء-الاصطناعي)
- [12. أسئلة شائعة](#12-أسئلة-شائعة)

## 1. لماذا سطح قراءة المجموعة

حزمة التقييم (`analyze_readability()` و`ArabicReadabilityAnalyzer`) تجيب عن سؤال واحد لكل **نص مفرد**: *ما درجة صعوبة قراءة هذا النص؟* وهي لم تحسب قط شيئاً عن **المجموعة**. ومع ذلك يحتاج كل تجريخ محتوى وكل بناء منهج تعليمي وكل خط تبسيط الجواب على مستوى المجموعة في تقرير واحد حتمي:

- ما درجة كل مستند وتسميته (الأحكام لكل مستند بكل مقاييس الجملة والكلمة والمفردات والتعقيد)؟
- نحو أي تسمية صعوبة تميل المجموعة (التسمية المسيطرة + المتوسط ومداه + مجاميع التسميات)؟
- أي المستندات لا تحمل **أي دليل قراءة** (الانقسام الصادق)؟

`corpus_readability(texts)` تحسب الطبقات الثلاث في استدعاء واحد — أحكام لكل مستند، تجميعات المجموعة، وقائمة توصيات توجيه حتمية — بلا نماذج ولا شبكة ولا عشوائية.

## 2. البدء السريع

```python
from aranorm import corpus_readability

corpus = [
    "ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.",
    "أعلنت الوزارة عن خطة إصلاح شاملة تستهدف إعادة هيكلة القطاع بما يخدم التنمية المستدامة عبر سنوات قادمة.",
    "...",
    "سُئل الوزيرُ عن قرارِ المجلسِ الذي اعتُمد بالأمسَ فأجابَ بأن التنسيقَ يجري بين الجهاتِ المعنية كافةً لضمان التنفيذ.",
    "سعيدة جداً بالنجاح اليوم.",
    "الكتاب الكتاب الكتاب الكتاب الكتاب الكتاب الكتاب الكتاب.",
]

report = corpus_readability(corpus)       # استدعاء واحد فوق المجموعة كاملة
report.texts_count                        # 6
report.dominant_label                     # 'easy'
report.dominant_count                     # 2
report.mean_score                         # 53.9783
report.score_std                          # 27.6717
report.easiest                            # 5 — نقطة فرز
report.hardest                            # 3 — نقطة فرز
(report.evidenced, report.unevidenced)    # (5, 1)
report.summary()
# 'Readability: 6 text(s) — dominant label "easy" (2 doc(s)); mean score 53.98; 5 with readability evidence + 1 without.'
```

## 3. قراءة التقرير

**طبقة المستند** — `report.documents` تحفظ ترتيب الإدخال؛ كل `ReadabilityDoc` يحمل درجة FARS من 0 إلى 100 وتسمية الصعوبة وكل مقياس جملة/كلمة/مفردات/تعقيد — متطابقاً حقلاً بحقل مع `analyze_readability(t)` ناقص `text_preview` المعاد:

```python
doc = report.documents[0]
doc.score                                 # 72.22
doc.readability_label                     # 'easy'
doc.sentence_count                        # 1
doc.word_count                            # 9
doc.avg_sentence_length                   # 9.0
doc.max_sentence_length                   # 9
doc.type_token_ratio                      # 0.8889
doc.hapax_ratio                           # 0.875
doc.diacritic_ratio                       # 0.0
doc.detail
# {'sentence_length_score': 100.0, 'word_length_score': 100.0, 'vocabulary_score': 11.11,
#  'complexity_score': 100.0, 'diacritic_score': 0.0}
```

**طبقة المجموعة** — التجميعات التي لم تحسبها الحزمة قط في تقرير واحد:

```python
report.label_counts
# {'very_easy': 1, 'easy': 2, 'moderate': 2, 'complex': 0, 'very_complex': 0}
```

`label_counts` دائماً بالترتيب القانوني للتسميات (`very_easy` ثم `easy` ثم `moderate` ثم `complex` ثم `very_complex`) — الشكل لا يعتمد على الإدخال قط، ومجموع الحاويات الخمس يساوي `evidenced` دائماً. المستندات بلا دليل قراءة (تسمية `unknown`) ليست حاويات هنا؛ عدّاد `unevidenced` يغطيها. و`mean_score` تُحسب فوق **كل** المستندات (غير ذوو الدليل يساهمون بـ0.0)؛ بينما `mean_sentence_length` و`mean_type_token_ratio` تُحسبان فوق المستندات **ذات** الدليل فقط.

## 4. عدم الانحراف عن حزمة التقييم

يعيد السطح استخدام محرّك `ArabicReadabilityAnalyzer` نفسه الذي عرّفته حزمة التقييم دائماً — حقول كل مستند متطابقة حقلاً بحقل مع `analyze_readability(t)` (ناقص `text_preview` المعاد، زائد `index`):

```python
from aranorm import analyze_readability

doc = report.documents[3]
engine = analyze_readability(corpus[3])
{key: value for key, value in doc.to_dict().items() if key != "index"} == engine.to_dict()
# True — الدرجة والتسمية وكل المقاييس والتفاصيل الفرعية متطابقة
```

## 5. التسمية المسيطرة وقاعدة التكافؤ وقاعدة الصدق

`dominant_label` هي التسمية التي تحملها أكثر المستندات؛ التعادلات تُحل لصالح **التسمية القانونية الأسبق** (`very_easy` قبل `easy` قبل `moderate` قبل `complex` قبل `very_complex`) — التعادل بين `easy` و`moderate` يميل إذن نحو *الأسهل*:

```python
tie = corpus_readability(corpus)
tie.label_counts["easy"]                  # 2
tie.label_counts["moderate"]              # 2
tie.dominant_label                        # 'easy' — التسمية القانونية الأسبق تفوز بتكافؤ 2-2
```

`easiest` / `hardest` هما أعلى وأدنى مستند ذي دليل بالدرجة (الفهرس الأسبق يفوز بالتعادل؛ `None` عندما لا يوجد أي دليل):

```python
twin = corpus_readability([
    "ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.",
    "ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.",
])
twin.easiest                              # 0 — الدرجة نفسها مرتين، الفهرس الأسبق يفوز
twin.hardest                              # 0
```

المستند الفارغ أو عديم الكلمات (تسمية `unknown`، درجة 0.0) يُبلَّغ **بلا دليل قراءة** — لا يُخترع له شيء، والتوصيات توجّه حتمياً:

```python
corpus_readability(["الاجتماع يوم الاثنين", "...", "!!! ؟؟؟"]).recommendations
# ['2 document(s) carry no readability evidence — review them individually with analyze_readability().',
#  'The corpus reads uniformly "easy" — route it as a uniform-difficulty collection or inspect the wording with search().',
#  'The corpus leans easy — ready for a broad audience; keep an eye on the hardest document (index 0).']
```

كتالوج التوصيات الكامل (كل قاعدة حتمية):

```python
corpus_readability([
    "الكتاب مفيد للجميع.",
    "ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.",
    "سعيدة جداً بالنجاح اليوم.",
]).recommendations
# ['The corpus reads uniformly "easy" — route it as a uniform-difficulty collection or inspect the wording with search().',
#  'The corpus leans easy — ready for a broad audience; keep an eye on the hardest document (index 0).']

corpus_readability([
    "استطاعت اللجنةُ التي شُكّلت من أجل صياغة التوصياتِ التي أقرها المجلسُ أن تنهي عملها الذي استغرق شهوراً طويلة قبل أن يُعلن عن النتائج التي وصلت إليها لأن كل الأعضاء الذين شاركوا كانوا متفانين في أداء مهامهم.",
    "تشير الدراساتُ التي أجرتها المؤسسةُ إلى أن الطلابَ الذين يواجهون صعوباتٍ في القراءةِ عندما تكون النصوصُ التي تُعرض عليهم معقدةً يحتاجون إلى تدخلاتٍ تعليميةٍ مُصممةٍ بعنايةٍ لأن التطورَ الذي يحدث للطالبَ يعتمد على الطريقةِ التي يُقدَّم بها المحتوىُ وتفاعلِ المعلمين معه.",
]).recommendations
# ['The corpus reads uniformly "complex" — route it as a uniform-difficulty collection or inspect the wording with search().',
#  'The corpus leans complex — simplify the hardest documents first (start at index 0) or condense them with summarize().']

corpus_readability(["...", "!!! ؟؟؟", ""]).recommendations
# ['No readability evidence in any document — the texts may be empty or wordless; verify with analyze_readability() on individual documents.']
```

## 6. corpus_readability() مقابل analyze_readability() مقابل quality() مقابل batch()

| السطح | النطاق | السؤال |
| --- | --- | --- |
| `analyze_readability(text)` | نص واحد | درجة FARS من 0 إلى 100 وتسمية الصعوبة لمستند مفرد |
| `corpus_readability(texts)` | مجموعة | درجات كل مستند + مجاميع التسميات على مستوى المجموعة والمتوسط مع مداه والتسمية المسيطرة ونقاط فرز الأسهل/الأصعب |
| `quality(text)` | نص واحد | ملف جودة منفصل (الترميز، المسافات، سلامة الرموز) — *الصحة* لا *الصعوبة* |
| `batch(texts)` | مجموعة | تطبيع + ملف جودة لكل مستند بلا طبقة صعوبة على مستوى المجموعة |

اضمِرها: `corpus_readability()` توجّه، و`analyze_readability()` تفحص مستنداً واحداً، و`summarize()` تختصر الأصعب، و`cluster()` تجمّع بالمفردات، و`search()` ترتب داخل المسار.

## 7. التحقق والمدخلات الفارغة

العقد نفسه الذي في بقية نداءات المجموعة — النص المفرد مرفوض، والأعضاء غير النصية ترفع استثناءً مع الفهرس، والمجموعة الفارغة تقرير صفري صالح:

```python
corpus_readability("نص واحد مفرد")
# InvalidTextError: corpus_readability() expects an iterable of str documents, got a single str

corpus_readability(["نص سليم", 123])
# InvalidTextError: document at index 1 is int, expected str

empty = corpus_readability([])
empty.texts_count                         # 0
empty.label_counts
# {'very_easy': 0, 'easy': 0, 'moderate': 0, 'complex': 0, 'very_complex': 0}
empty.dominant_label                      # None
empty.easiest                             # None
empty.hardest                             # None
empty.summary()                           # 'Empty corpus.'
```

## 8. تسلسل JSON

```python
payload = report.to_dict()
sorted(payload)
# ['documents', 'dominant_count', 'dominant_label', 'easiest', 'evidenced', 'hardest',
#  'label_counts', 'mean_score', 'mean_sentence_length', 'mean_type_token_ratio',
#  'recommendations', 'score_std', 'texts_count', 'unevidenced']
report.to_json()                          # سلسلة JSON متطابقة بايت-بايت لكل مجموعة في كل عمليات التشغيل
report.documents[0].to_dict()
# {'index': 0, 'score': 72.22, 'readability_label': 'easy',
#  'sentence_count': 1, 'word_count': 9, 'unique_words': 8,
#  'avg_sentence_length': 9.0, 'max_sentence_length': 9,
#  'sentence_length_variance': 0.0, 'avg_word_length': 4.33,
#  'long_word_ratio': 0.2222, 'type_token_ratio': 0.8889,
#  'hapax_ratio': 0.875, 'diacritic_ratio': 0.0,
#  'complexity_marker_count': 0, 'connector_count': 0,
#  'detail': {'sentence_length_score': 100.0, 'word_length_score': 100.0,
#             'vocabulary_score': 11.11, 'complexity_score': 100.0,
#             'diacritic_score': 0.0}}
```

## 9. جلسة CLI

```console
$ cat readers.txt
ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.
أعلنت الوزارة عن خطة إصلاح شاملة تستهدف إعادة هيكلة القطاع بما يخدم التنمية المستدامة عبر سنوات قادمة.
...
سُئل الوزيرُ عن قرارِ المجلسِ الذي اعتُمد بالأمسَ فأجابَ بأن التنسيقَ يجري بين الجهاتِ المعنية كافةً لضمان التنفيذ.
سعيدة جداً بالنجاح اليوم.
الكتاب الكتاب الكتاب الكتاب الكتاب الكتاب الكتاب الكتاب.

$ aranorm readabilityreport -f readers.txt
Documents        : 6
Dominant label   : easy (2 doc(s))
Mean score       : 53.98 (std 27.67)
Triage entry     : easiest #5 / hardest #3
Evidenced        : 5 + 1 without readability evidence
Label totals     :
  very_easy   : 1
  easy        : 2
  moderate    : 2
  complex     : 0
  very_complex: 0
Documents        :
  #0 — 72.22 easy — 1 sentence(s) 9 word(s)
  #1 — 49.50 moderate — 1 sentence(s) 17 word(s)
  #2 — 0.00 unknown — 0 sentence(s) 0 word(s)
  #3 — 46.15 moderate — 1 sentence(s) 20 word(s)
  #4 — 70.50 easy — 1 sentence(s) 4 word(s)
  #5 — 85.50 very_easy — 1 sentence(s) 8 word(s)
Recommendations  :
  - 1 document(s) carry no readability evidence — review them individually with analyze_readability().
  - Mixed-difficulty corpus — route documents by their label_counts, group same-difficulty documents with cluster(), or rank sentences with search().
  - The corpus leans easy — ready for a broad audience; keep an eye on the hardest document (index 3).
Summary          : Readability: 6 text(s) — dominant label "easy" (2 doc(s)); mean score 53.98; 5 with readability evidence + 1 without.
```

و`--json` يطبع الحمولة كاملة مع صدى `"texts"` لمستندات الإدخال (صفر انحراف مع واجهة API). الملف المفقود يخرج برمز 1 والسبب على stderr؛ والأسطر الفارغة تُتخطى.

## 10. وصفات

**الفرز بالتبسيط أولاً.** وجّه أصعب مستند للتبسيط قبل أي شيء آخر:

```python
hardest_doc = report.hardest              # 3
hardest_text = corpus[hardest_doc]
report.documents[hardest_doc].detail
# {'sentence_length_score': 50.0, 'word_length_score': 100.0, 'vocabulary_score': 0.0,
#  'complexity_score': 50.0, 'diacritic_score': 11.49}
```

`summarize()` تختصره؛ و`analyze_readability()` تحدد أي المكونات الخمسة يسحب الدرجة نزولاً (هنا: طول الجملة والمفردات).

**الترتيب داخل مسار صعوبة.** قسّم المجموعة بالتسمية ثم رتّب داخل كل مسار بـ`search()`:

```python
from aranorm import search

hard_bucket = [corpus[3]]
easy_bucket = [corpus[0], corpus[4], corpus[5]]
hits = search([corpus[3], corpus[4], corpus[5]], "الوزير المجلس التنسيق")
[(h.index, round(h.score, 4)) for h in hits.hits]   # [(0, 2.1636)]
hits.matched_docs                         # 1
```

**تسلسل المنهج التعليمي.** `label_counts` و`easiest`/`hardest` تعطي ترتيب القراءة للمتعلمين: ابدأ قرب `easiest` وأنهِ قرب `hardest`.

**بوابة الجمهور قبل النشر.** المجموعة المائلة للسهولة جاهزة لجمهور واسع؛ ومع ذلك تسمّي التوصية مستند المتابعة (`hardest`) حتى لا تُنشر شاذّة كثيفة واحدة دون ملاحظة.

## 11. ملاحظات لوكلاء الذكاء الاصطناعي

- استيراد واحد: `from aranorm import corpus_readability` — استدعاء واحد فوق أي iterable من مستندات `str` (قائمة، مولّد، أسطر ملف).
- صفر انحراف: حقول كل مستند تساوي `analyze_readability(doc).to_dict()` حقلاً بحقل (ناقص `text_preview` المعاد، زائد `index`)؛ لا تعِد تنفيذ التجميع فوق حلقات `analyze_readability` — تجميعات المجموعة (`label_counts` و`mean_score` و`score_std` و`dominant_label` و`easiest` و`hardest` و`evidenced`/`unevidenced`) محسوبة حتمياً بالفعل.
- `label_counts` بالترتيب القانوني الثابت مهما كان الإدخال ومجموعها دائماً `evidenced`؛ تعامل مع `dominant_label` كميّل لا كحقيقة — افحص `dominant_count` و`mean_score` قبل الفعل.
- `easiest` و`hardest` **فهرسان في قائمة الإدخال** (أو `None` عندما لا يوجد أي دليل) — احلهما على `report.documents[idx]`.
- انقسام `evidenced` / `unevidenced` على دليل القراءة: المستند الفارغ أو عديم الكلمات (تسمية `unknown`، درجة 0.0) هو *بلا دليل قراءة*، وليس حكماً واثقاً.
- المجموعة المسيطرة على complex/very_complex تضيف توصية التبسيط أولاً الموجِّهة إلى `summarize()`؛ والمسيطرة على easy تضيف توصية الجمهور الواسع مع تسمية مستند المتابعة.
- `InvalidTextError` للنص المفرد (مرّر قائمة بعنصر واحد) أو الأعضاء غير النصية (الخطأ يسمّي الفهرس).
- المجموعات الفارغة صالحة وتنتج التقرير الصفري الصادق (بمعجم `label_counts` الصفري القانوني)؛ لا استثناء يُلتقط حول الإدخال الفارغ.
- `report.summary()` وصف سطر واحد حتمي آمن للسجلات وآثار الوكلاء.
- أمر CLI `aranorm readabilityreport -f FILE [--json]` يمر عبر السطح نفسه — مخرجات JSON تساوي `to_dict()` زائد صدى `"texts"`.

## 12. أسئلة شائعة

**هل تستخدم corpus_readability() نموذجاً؟**
لا. تشغّل محرّك القراءة الاستدلالي المدمج (`ArabicReadabilityAnalyzer` بخمسة مكونات موزونة — طول الجملة 30%، طول الكلمة 20%، ثراء المفردات 20%، علامات التعقيد 20%، كثافة التشكيل 10%) فوق كل مستند — بلا نماذج ولا شبكة، حتمي تماماً.

**لماذا حصل مستندي على 0.0 وتسمية "unknown"؟**
لم يجد المحرّك أي كلمات عربية (نص فارغ، علامات ترقيم فقط، أو نظام كتابة خارج المدى العربي). هكذا مستند يُبلَّغ *بلا دليل قراءة* — لا يُحسب قط في `label_counts` أو `dominant_label` أو `easiest` أو `hardest`، ويساهم بـ0.0 في `mean_score`.

**ما الذي يُحسب في dominant_label — الدرجات أم المستندات؟**
المستندات. `label_counts` و`dominant_count` تحسبان المستندات لكل تسمية؛ و`evidenced`/`unevidenced` تحسبان المستندات أيضاً؛ بينما `mean_score` تجمّع الدرجات. بضعة مستندات متطرفة قد تبعد عن التسمية المسيطرة — اقرأ `score_std` للحكم على المدى.

**لماذا تسمية أسهل مستند ليست "very_easy"؟**
التسميات حاويات لكل مستند؛ و`easiest` هو المستند ذو الدليل ذو *أعلى درجة* مهما كانت حاويتها. مجموعة كل مستنداتها بين 60 و79 ما زال لها `easiest` بتسمية `easy`.

**هل التقرير حتمي؟**
نعم — بلا نماذج ولا عشوائية؛ المجموعة نفسها تعطي `to_json()` متطابقاً بايت-بايت في كل عمليات التشغيل (مقفل الانحدار تحت ثلاث قيم `PYTHONHASHSEED`).

**ما الفرق عن quality()؟**
`quality()` تملّف *الصحة* (الترميز والمسافات ونظافة الرموز) لكل مستند؛ بينما `corpus_readability()` تملّف *الصعوبة* (مدى صعوبة قراءة اللغة) لكل مستند وتضيف طبقة صعوبة المجموعة.
