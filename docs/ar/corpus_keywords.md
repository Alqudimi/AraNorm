# كلمات المفتاح للمجموعة في استدعاء واحد — `corpus_keywords()`

> **منذ 1.60.0.** استدعاء واحد يجيب عن سؤال الكلمات المفتاحية الذي يطرحه كل باني مجموعات عربية وكل أمين محتوى وكل خط واعٍ بالموضوع عن أي مجموعة واردة: **أي الكلمات تسود في كل مستند، أي المصطلحات تميز المجموعة كلها، وأي المستندات لا تنتج أي دليل كلمات مفتاحية على الإطلاق؟**

يعيد السطح استخدام المحرّك نفسه الذي عرّفته واجهة الكلمات المفتاحية المفردة دائماً — `KeywordExtractor`، مُسجّل التكرار المعتم على ترشيح كلمات الوقف مع التجميع المحافظ للسبائك الصرفية — بلا **انحراف (zero drift)**: الأحكام لكل مستند داخل التقرير متطابقة حقلاً بحقل مع `analyze_keywords(t).to_dict()` (جدول الكلمات مع نقطها، `top_keywords`، `keyword_count`، `content_word_count`، `stop_word_count`، `coverage_ratio`). وفوق هذا الدليل يضيف السطح تجميعات المجموعة التي لم تحسبها الواجهة المفردة قط في تقرير واحد: جدول المفردات المرتَّب على مستوى المجموعة `[مصطلح، التكرار الكلي، تكرار المستندات]` فوق المفاتيح القانونية للمحرك نفسه (الأشكال الملتحمة كـ`والطاقة`/`للطاقة`/`الطاقة` مصطلح واحد على مستوى المجموعة تماماً كما داخل المستند الواحد)، وجدول المصطلحات المشتركة الذي يسمّي الغراء الموضوعي، ومجموعي المفردات والرموز المحتوى، ومتوسط التغطية، وأكثر المستندات كثافة وأقلها كنقطتي فرز، والانقسام الصادق بين ذوي دليل الكلمات وغير ذويه، وتوصيات حتمية.

## المحتويات

- [1. لماذا سطح كلمات مفتاحية للمجموعة](#1-لماذا-سطح-كلمات-مفتاحية-للمجموعة)
- [2. البدء السريع](#2-البدء-السريع)
- [3. قراءة التقرير](#3-قراءة-التقرير)
- [4. عدم الانحراف عن واجهة الكلمات المفتاحية](#4-عدم-الانحراف-عن-واجهة-الكلمات-المفتاحية)
- [5. الترتيب والمصطلحات المشتركة وقواعد التعادل وقاعدة الصدق](#5-الترتيب-والمصطلحات-المشتركة-وقواعد-التعادل-وقاعدة-الصدق)
- [6. corpus_keywords() مقابل analyze_keywords() مقابل cluster() مقابل search()](#6-corpus_keywords-مقابل-analyze_keywords-مقابل-cluster-مقابل-search)
- [7. التحقق والمدخلات الفارغة](#7-التحقق-والمدخلات-الفارغة)
- [8. تسلسل JSON](#8-تسلسل-json)
- [9. جلسة CLI](#9-جلسة-cli)
- [10. وصفات](#10-وصفات)
- [11. ملاحظات لوكلاء الذكاء الاصطناعي](#11-ملاحظات-لوكلاء-الذكاء-الاصطناعي)
- [12. أسئلة شائعة](#12-أسئلة-شائعة)

## 1. لماذا سطح كلمات مفتاحية للمجموعة

حزمة الكلمات المفتاحية (`analyze_keywords()` و`KeywordExtractor`) تجيب عن سؤال واحد لكل **نص مفرد**: *ما أكثر الكلمات المحتوى العربية دلالة في هذا النص؟* وهي لم تحسب قط شيئاً عن **المجموعة**. ومع ذلك يحتاج كل باني مجموعات عربية وكل أمين محتوى وكل خط واعٍ بالموضوع الجواب على مستوى المجموعة في تقرير واحد حتمي:

- ما كلمات كل مستند المفتاحية مع نقطها وعدّاداتها (الأحكام لكل مستند بترتيب الإدخال)؟
- أي المصطلحات تسود في المجموعة كلها (جدول المفردات المرتَّب `[مصطلح، التكرار الكلي، تكرار المستندات]`)؟
- أي المصطلحات يحملها مستندان فأكثر (جدول المصطلحات المشتركة — الغراء الموضوعي)؟
- أي المستندات لا تنتج **أي كلمة مفتاحية** (الانقسام الصادق)؟
- ما حجم مفردات المجموعة ومجموع الرموز المحتوى ومتوسط التغطية؟
- أي المستندات الأكثر كثافة وأقلها (نقطتا الفرز)؟

`corpus_keywords(texts)` تحسب الطبقات كلها في استدعاء واحد — أحكام لكل مستند، جدول المفردات، المصطلحات المشتركة، المجاميع، نقطتا الفرز، الانقسام الصادق، وقائمة توصيات توجيه حتمية — بلا نماذج ولا شبكة ولا عشوائية.

## 2. البدء السريع

```python
from aranorm import corpus_keywords

corpus = [
    "الطاقة الشمسية مصدر مهم للطاقة النظيفة",
    "طاقة الرياح طاقة نظيفة ومتجددة",
    "الطاقة المتجددة تطوير مهم للمستقبل",
    "أهلاً يا صديقي شلونك اليوم",
    "",
    "... !!! ؟؟؟",
]

report = corpus_keywords(corpus)          # استدعاء واحد فوق المجموعة كلها
report.texts_count                        # 6
report.vocabulary_size                    # 12 — عدد المفاتيح القانونية المميزة في المجموعة
report.total_content_tokens               # 19 — مجموع وقوعات الكلمات المحتوى
report.mean_coverage                      # 0.5389 — متوسط التغطية فوق كل المستندات
report.most_dense                         # 2 — نقطة الفرز (الأعلى تغطية)
report.least_dense                        # 3 — نقطة الفرز (الأدنى تغطية)
(report.evidenced, report.unevidenced)    # (4, 2)
report.corpus_top_terms[:4]
# [('الطاقة', 5, 3), ('مهم', 2, 2), ('النظيفة', 2, 2), ('ومتجددة', 2, 2)]
report.shared_terms
# [('الطاقة', 5, 3), ('مهم', 2, 2), ('النظيفة', 2, 2), ('ومتجددة', 2, 2)]
report.summary()
# 'Keywords: 6 text(s) — 12 distinct term(s) (19 content token(s)), 4 shared across 2+ document(s); 4 with keyword evidence + 2 without.'
```

## 3. قراءة التقرير

**طبقة المستندات** — `report.documents` تحفظ ترتيب الإدخال؛ كل `KeywordDoc` يحمل جدول الكلمات مع نقطها و`top_keywords` و`keyword_count` و`content_word_count` و`stop_word_count` و`coverage_ratio` — متطابق حقلاً بحقل مع `analyze_keywords(t).to_dict()` (النص المرجع مُسقَط) زائد `index`:

```python
doc = report.documents[0]
doc.index                                 # 0
doc.top_keywords                          # ['الطاقة', 'الشمسية', 'النظيفة', 'مصدر', 'مهم']
doc.keyword_count                         # 5
doc.content_word_count                    # 5
doc.stop_word_count                       # 0
doc.coverage_ratio                        # 0.8333
report.documents[0].to_dict()
# {'index': 0,
#  'keywords': [['الطاقة', 0.833333], ['الشمسية', 0.666667], ['النظيفة', 0.666667],
#               ['مصدر', 0.566667], ['مهم', 0.466667]],
#  'top_keywords': ['الطاقة', 'الشمسية', 'النظيفة', 'مصدر', 'مهم'],
#  'keyword_count': 5, 'content_word_count': 5, 'stop_word_count': 0,
#  'coverage_ratio': 0.8333}
report.documents[3].to_dict()
# {'index': 3,
#  'keywords': [['صديقي', 0.7], ['شلونك', 0.7], ['أهلا', 0.6]],
#  'top_keywords': ['صديقي', 'شلونك', 'أهلا'],
#  'keyword_count': 3, 'content_word_count': 3, 'stop_word_count': 2,
#  'coverage_ratio': 0.6}
```

**طبقة المجموعة** — التجميعات التي لم تحسبها الواجهة المفردة قط في تقرير واحد:

```python
report.corpus_top_terms[:6]
# [('الطاقة', 5, 3), ('مهم', 2, 2), ('النظيفة', 2, 2), ('ومتجددة', 2, 2),
#  ('الشمسية', 1, 1), ('مصدر', 1, 1)]
```

كل قيد هو `[مصطلح، التكرار الكلي، تكرار المستندات]`: الشكل المُبلَّغ عنه هو أكثر أشكال المصطلح تكراراً في المجموعة (التعادل يُحسم لأول موقع في المجموعة)، و`total_freq` يحصي كل وقوعة للمفتاح القانوني عبر المجموعة كلها (`والطاقة` + `للطاقة` + `الطاقة` في ثلاثة مستندات = مصطلح واحد، إجمالي 5 في 3 مستندات)، و`doc_freq` يحصي كم مستنداً يحمله. دائماً `vocabulary_size == len(corpus_top_terms)` ودائماً `total_content_tokens == sum(total_freq)`.

## 4. عدم الانحراف عن واجهة الكلمات المفتاحية

طبقة المجموعة تعيد استخدام المحرّك الدقيق الذي عرّفته الواجهة المفردة دائماً — مُسجّل التكرار المعتم على ترشيح كلمات الوقف مع التجميع المحافظ للسبائك الصرفية فوق نسخة `StopWordsProcessor` المشتركة نفسها — بلا انحراف: كل حكم لكل مستند متطابق حقلاً بحقل مع `analyze_keywords(t).to_dict()`:

```python
from aranorm import corpus_keywords, analyze_keywords

corpus = [
    "الطاقة الشمسية مصدر مهم للطاقة النظيفة",
    "طاقة الرياح طاقة نظيفة ومتجددة",
    "الطاقة المتجددة تطوير مهم للمستقبل",
    "أهلاً يا صديقي شلونك اليوم",
]
report = corpus_keywords(corpus)
all(
    {k: v for k, v in analyze_keywords(t).to_dict().items() if k != "original_text"}
    == {k: v for k, v in report.documents[i].to_dict().items() if k != "index"}
    for i, t in enumerate(corpus)
)
# True
```

جولة الجرد (التي تبني `corpus_top_terms`) تحاكي قواعد الترشيح والتجميع الدقيقة للمحرك — نسخة معالج كلمات الوقف نفسها، والتطبيع نفسه، والمفتاح القانوني نفسه، والحد الأدنى لطول الكلمة نفسه — فكل إجمالي على مستوى المفتاح يوافق الأحكام لكل مستند.

## 5. الترتيب والمصطلحات المشتركة وقواعد التعادل وقاعدة الصدق

**شلال الترتيب** — `corpus_top_terms` يُرتَّب بالتكرار الكلي تنازلياً، ثم بتكرار المستندات تنازلياً، ثم بأول ظهور:

```python
from aranorm import corpus_keywords

rank = corpus_keywords([
    "طاقة طاقة طاقة طاقة شمس",   # طاقة: إجمالي 4 في مستند واحد
    "الماء الماء",               # الماء: إجمالي 2 في مستند واحد
    "نظيفة هواء",                # نظيفة: 1 هنا
    "نظيفة أرض",                 # نظيفة: إجمالي 2 في مستندين
])
rank.corpus_top_terms
# [('طاقة', 4, 1), ('نظيفة', 2, 2), ('الماء', 2, 1), ('شمس', 1, 1), ('هواء', 1, 1), ('أرض', 1, 1)]
```

`طاقة` (إجمالي 4) تسبق `نظيفة` (إجمالي 2)؛ و`نظيفة` (2 في مستندين) تسبق `الماء` (2 في مستند واحد)؛ ومصطلحات الوقوعة الواحدة ترجع إلى ترتيب الظهور.

**انهيار التعادل الكامل** — حين يكون كل مصطلح بتكرار 1 وتكرار مستندات 1 ينحسر الترتيب إلى ترتيب الظهور الصرف:

```python
tie = corpus_keywords(["ثمرة التفاح حلوة", "الموز لذيذ وسريع"])
tie.corpus_top_terms
# [('ثمرة', 1, 1), ('التفاح', 1, 1), ('حلوة', 1, 1), ('الموز', 1, 1), ('لذيذ', 1, 1), ('وسريع', 1, 1)]
```

**المصطلحات المشتركة** — `shared_terms` هو `corpus_top_terms` محصوراً بالمصطلحات التي يحملها مستندان فأكثر: الغراء الموضوعي الذي يسمّي موضوع المجموعة. الكلمة المكررة أربع مرات داخل مستند **واحد** ليست مشتركة (`("طاقة", 4, 1) not in shared_terms`).

**نقطتا الفرز** — `most_dense` / `least_dense` تنتقي المستندات ذوي الدليل ذاتي الأعلى/الأدنى `coverage_ratio` (التعادل يُحسم للفهرس الأسبق في الاتجاهين)؛ المجموعات كلها بلا دليل تُبلِّغ `None` في الاثنين؛ والمستندات ذات التغطيات المتطابقة تجعل النقطتين متطابقتين (`most_dense == least_dense` → لا توصية مثلثية للكثافة).

**قاعدة الصدق لغير ذوي الدليل** — المستند الذي لا ينتج أي كلمة مفتاحية (فارغ أو ترقيم فقط أو كلمات وقف فقط أو أقصر من الحد الأدنى للمحرك) يُبلَّغ *بلا دليل كلمات مفتاحية* ولا يُخترع له حكم؛ ومستندات `unevidenced` تساهم بـ0.0 في `mean_coverage` وتُستثنى من نقطتا الفرز:

```python
sw = corpus_keywords(["في من على", "الطاقة نظيفة اليوم غدا"])
sw.evidenced, sw.unevidenced     # (1, 1)
sw.documents[0].keyword_count    # 0
sw.mean_coverage                 # 0.25 — (0.0 + 0.5) / 2
sw.most_dense, sw.least_dense    # (1, 1)
```

## 6. corpus_keywords() مقابل analyze_keywords() مقابل cluster() مقابل search()

| الحاجة | استخدم |
| --- | --- |
| كلمات مفتاحية لنص **واحد** | `analyze_keywords(text)` — الواجهة المفردة |
| سؤال المجموعة: أحكام لكل مستند + جدول مفردات المجموعة + المصطلحات المشتركة في تقرير واحد | `corpus_keywords(texts)` |
| تجميع المستندات المتشابهة موضوعياً | `cluster(texts)` — تقسيم بتداخل المفردات (بلا أحكام كلمات مفتاحية) |
| ترتيب المستندات ضد استعلام واحد | `search(texts, query)` — BM25 (بلا جدول مفردات للمجموعة) |
| وسم مجموعة بمصطلحاتها المسيطرة | `corpus_keywords(texts).shared_terms` / `.corpus_top_terms` |

## 7. التحقق والمدخلات الفارغة

عقد التحقق يطابق كل أسطح المجموعات: النص المفرد `str` مرفوض (مرر قائمة بعنصر واحد) والأعضاء غير النصية ترفع `InvalidTextError` مع فهرس المخالف؛ والمتكرر الفارغ تقرير صفري صالح.

```python
from aranorm import corpus_keywords
from aranorm.exceptions import InvalidTextError

try:
    corpus_keywords("نص مفرد")
except InvalidTextError as e:
    print(type(e).__name__, "-", e)
# InvalidTextError - corpus_keywords() expects an iterable of str documents, got a single str

try:
    corpus_keywords(["نص", 42])
except InvalidTextError as e:
    print(type(e).__name__, "-", e)
# InvalidTextError - document at index 1 is int, expected str

empty = corpus_keywords([])
empty.texts_count        # 0
empty.corpus_top_terms   # []
empty.vocabulary_size    # 0
empty.most_dense         # None
empty.summary()          # 'Empty corpus.'
```

## 8. تسلسل JSON

`to_dict()` / `to_json()` تحملان الطبقتين (المستندات + تجميعات المجموعة)؛ والمجموعة نفسها تعيد JSON متطابقاً بايت-بايت في كل العمليات (مقفل بالاختبارات تحت ثلاث قيم `PYTHONHASHSEED`):

```python
import json
from aranorm import corpus_keywords

report = corpus_keywords(["الطاقة الشمسية مصدر مهم للطاقة النظيفة", "طاقة الرياح طاقة نظيفة ومتجددة"])
payload = json.loads(report.to_json())
sorted(payload.keys())
# ['corpus_top_terms', 'documents', 'evidenced', 'least_dense', 'mean_coverage',
#  'most_dense', 'recommendations', 'shared_terms', 'texts_count',
#  'total_content_tokens', 'unevidenced', 'vocabulary_size']
```

## 9. جلسة CLI

أمر `keywordreport` يمر عبر السطح نفسه (76 أمراً):

```bash
$ aranorm keywordreport -f corpus.txt
Documents        : 4
Vocabulary       : 12 distinct term(s), 19 content token(s)
Shared terms     : 4 across 2+ document(s)
Mean coverage    : 0.8083
Triage entry     : most dense #2 / least dense #3
Evidenced        : 4 + 0 without keyword evidence
Top corpus terms :
  الطاقة — total freq 5 in 3 doc(s)
  مهم — total freq 2 in 2 doc(s)
  النظيفة — total freq 2 in 2 doc(s)
  ومتجددة — total freq 2 in 2 doc(s)
  الشمسية — total freq 1 in 1 doc(s)
  مصدر — total freq 1 in 1 doc(s)
  الرياح — total freq 1 in 1 doc(s)
  تطوير — total freq 1 in 1 doc(s)
  للمستقبل — total freq 1 in 1 doc(s)
  أهلا — total freq 1 in 1 doc(s)
Documents        :
  #0 — 5 keyword(s), coverage 0.83 (الطاقة, الشمسية, النظيفة)
  #1 — 4 keyword(s), coverage 0.80 (طاقة, الرياح, نظيفة)
  #2 — 5 keyword(s), coverage 1.00 (الطاقة, المتجددة, تطوير)
  #3 — 3 keyword(s), coverage 0.60 (صديقي, شلونك, أهلا)
Recommendations  :
  - Thematically scattered corpus (12 distinct term(s), only 4 shared across 2+ documents) — group thematically-similar documents with cluster() before tagging.
  - The term "الطاقة" dominates the corpus (total frequency 5 across 3 document(s)) — inspect its contexts with search(texts, "الطاقة").
  - Triangulate keyword density at document #2 (most dense, coverage 1.00) and #3 (least dense, coverage 0.60).
Summary          : Keywords: 4 text(s) — 12 distinct term(s) (19 content token(s)), 4 shared across 2+ document(s); 4 with keyword evidence + 0 without.
```

و`--json` يضيف صدى `texts` إلى حمولة التقرير:

```bash
$ aranorm keywordreport -f corpus.txt --json | python -c "import json,sys; d=json.load(sys.stdin); print(d['texts_count'], d['shared_terms'])"
4 [['الطاقة', 5, 3], ['مهم', 2, 2], ['النظيفة', 2, 2], ['ومتجددة', 2, 2]]
```

## 10. وصفات

**وجِّه ثم رتِّب** — استخرج مفردات المجموعة، ثم رتّب المستندات ضد المصطلح المسيطر ببحث BM25:

```python
from aranorm import corpus_keywords, search

corpus = [
    "الطاقة الشمسية مصدر مهم للطاقة النظيفة",
    "طاقة الرياح طاقة نظيفة ومتجددة",
    "الطاقة المتجددة تطوير مهم للمستقبل",
    "أهلاً يا صديقي شلونك اليوم",
]
report = corpus_keywords(corpus)
lead = report.corpus_top_terms[0][0]      # 'الطاقة'
result = search(corpus, lead)
result.matched_docs                       # 2
[(h.index, round(h.score, 4)) for h in result.hits]
# [(2, 0.7083), (0, 0.6513)]
```

**الوسم الموضوعي** — المجموعة الغنيّة بالغراء توسم نفسها؛ والمتفرقة تحتاج `cluster()` أولاً:

```python
from aranorm import corpus_keywords, cluster

glue = corpus_keywords(["الطاقة الشمسية مصدر مهم"] * 3)
glue.shared_terms
# [('الطاقة', 3, 3), ('الشمسية', 3, 3), ('مصدر', 3, 3), ('مهم', 3, 3)]
glue.recommendations[0]
# 'The corpus shares 4 term(s) across 2+ documents — a thematic glue; tag the collection by shared_terms or rank its vocabulary with corpus_top_terms.'

scattered = corpus_keywords(["ثمرة التفاح حلوة", "الموز لذيذ وسريع"])
scattered.recommendations[0]
# 'Thematically scattered corpus (6 distinct term(s), only 0 shared across 2+ documents) — group thematically-similar documents with cluster() before tagging.'
clusters = cluster(["ثمرة التفاح حلوة", "الموز لذيذ وسريع"])
```

**تجزئات تدريب حسب كثافة الكلمات** — أبقِ المستندات الأكثر كثافة نواةً غنية بالموضوع وراجع الشحيحة:

```python
from aranorm import corpus_keywords

report = corpus_keywords(corpus)
core = [corpus[i] for i in range(report.texts_count) if report.documents[i].coverage_ratio >= 0.8]
review = [corpus[report.least_dense]]
len(core), review                        # (3, ['أهلاً يا صديقي شلونك اليوم'])
```

**تدقيق غير ذوي الدليل** — وجِّه المستندات الصامتة كلماتياً إلى مراجعة يدوية قبل التدريب أو الفهرسة:

```python
from aranorm import corpus_keywords

report = corpus_keywords(["في من على", "الطاقة نظيفة", "", "???"])
audit = [(i, report.documents[i].coverage_ratio) for i in range(report.texts_count)
         if report.documents[i].keyword_count == 0]
audit                                    # [(0, 0.0), (2, 0.0), (3, 0.0)]
```

## 11. ملاحظات لوكلاء الذكاء الاصطناعي

- استيراد واحد: `from aranorm import corpus_keywords` — استدعاء واحد فوق أي متكرر من مستندات `str` (قائمة أو مولّد أو أسطر ملف).
- الأحكام لكل مستند **متطابقة حقلاً بحقل** مع `analyze_keywords(t).to_dict()` (النص المرجع مُسقَط و`index` مضاف) — لا تحسب الكلمات المفتاحية بنفسك أبداً؛ نادِ السطح.
- قيود `corpus_top_terms` هي `[مصطلح، التكرار الكلي، تكرار المستندات]` — الرتبة 1 هي المصطلح المسيطر في المجموعة؛ و`shared_terms` = القيود ذات `doc_freq >= 2`. الجدولان حتميان؛ والمجموعة نفسها تعيد `to_json()` متطابقاً بايت-بايت في كل العمليات.
- المجموعة الفارغة تقرير صفري صالح (`texts_count == 0` و`corpus_top_terms == []` و`summary() == "Empty corpus."`)؛ والنص المفرد `str` أو الأعضاء غير النصية ترفع `InvalidTextError`.
- مستندات `unevidenced` (فارغ/ترقيم فقط/كلمات وقف فقط/قصير جداً) تحمل `keyword_count == 0` — انعدامات صادقة لا مستندات صفرية النقطة؛ استثنِها من الوسم.
- أمر CLI ‏`aranorm keywordreport -f FILE [--json]` يمر عبر السطح نفسه — فضّله في خطوط الأوامر؛ ومفاتيح JSON تطابق `to_dict()` تماماً.
- مميز عن `cluster()` (تقسيم بتداخل المفردات بلا أحكام كلمات) وعن `search()` (ترتيب BM25 بلا جدول مفردات).

## 12. أسئلة شائعة

**ما الفرق عن استدعاء `analyze_keywords()` على كل نص؟**
`analyze_keywords()` تجيب عن نص واحد؛ وستبقى مجمعات المجموعة على عاتقك. `corpus_keywords()` تعيد الأحكام لكل مستند (بلا انحراف) **زائد** جدول مفردات المجموعة، وجدول المصطلحات المشتركة، والمجاميع، ونقطتا الفرز، والتوصيات — في استدعاء حتمي واحد.

**لماذا تُحسب `والطاقة` / `للطاقة` / `الطاقة` مصطلحاً واحداً؟**
التجميع المحافظ للسبائك الصرفية يُطبَّق على مستوى المجموعة: المفتاح القانوني يجرّد حتى ثلاث طبقات سوابق (أداة التعريف `ال`، والمدمج `لل`، والعطف `و`/`ف`، وحروف الجر `ب`/`ل`/`ك`) بضمانات طول، فتتشارك الأشكال الملتحمة للكلمة الواحدة إجمالها في المجموعة. والشكل المُبلَّغ هو أكثر الأشكال تكراراً في المجموعة كلها.

**لماذا الكلمة المكررة داخل مستند واحد ليست «مشتركة»؟**
`shared_terms` يقيس الانتشار على مستوى **المستندات** (`doc_freq >= 2`) لا التكرار الصرف — الكلمة المكررة أربع مرات في مستند واحد تكرار مستنداتها 1 وتبقى خارج جدول الغراء الموضوعي.

**ما معنى التغطية هنا؟**
`coverage_ratio` = `keyword_count / total_words` لكل مستند — نصيب المستند الذي نجى من ترشيح كلمات الوقف ككلمات مفتاحية. و`mean_coverage` على مستوى المجموعة يوسطّها فوق **كل** المستندات (غير ذوي الدليل يساهمون بـ0.0).

**هل هي حتمية؟**
نعم — تسجيل قائم على القواعد، بلا نماذج ولا شبكة ولا عشوائية؛ والمجموعة نفسها تعيد `to_json()` متطابقاً بايت-بايت في كل العمليات (مقفل باختبارات انحدار تحت ثلاث قيم `PYTHONHASHSEED`).

**هل تعمل على المستندات الفارغة أو الترقيمية فقط؟**
نعم — مستندات صالحة لا تنتج كلمات وتُبلَّغ *بلا دليل كلمات مفتاحية*؛ والمتكرر الفارغ يعيد تقريراً فارغاً بـ`summary() == "Empty corpus."`.
