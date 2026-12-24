# جودة المجموعة في استدعاء واحد — `corpus_quality()`

> **منذ 1.62.0.** استدعاء واحد يجيب عن سؤال الجودة الذي يطرحه كل أمين مجموعات عربية وكل فرز مكتب محتوى وكل خط تجهيز مسبق عن أي مجموعة واردة: **ما مدى نظافة كل مستند، إلى أي نطاق جودة تميل المجموعة كلها، وأي المستندات لا تحمل أي دليل جودة على الإطلاق؟**

يعيد السطح استخدام المُدرِّك نفسه الذي عرّفته واجهة التقييم دائماً — `QualityScoreAnalyzer` بمكوناته الثمانية الموزونة (spelling وconsistency وlexical_balance وreadability وdiacritics وrhetorical_richness وstructural_balance وrhetorical_depth)، والقضايا والاقتراحات المجمعة، والنطاق `excellent` / `good` / `fair` / `poor` — بلا **انحراف (zero drift)**: الأحكام لكل مستند داخل التقرير متطابقة حقلاً بحقل مع `quality(t).to_dict()`. وفوق هذا الدليل يضيف السطح تجميعات المجموعة التي لم تحسبها الواجهة المفردة قط في تقرير واحد: مجاميع النطاقات على مستوى المجموعة بالترتيب القانوني (`excellent` ثم `good` ثم `fair` ثم `poor`)، ومتوسط الدرجة فوق كل المستندات مع مداه population، ومتوسطات المكونات فوق المستندات ذات الدليل مع تسمية أضعفها وأقواها، والنطاق المهيمن مع عدد مستنداته (التعادلات تُحل للنطاق القانوني الأسبق)، وأفضل المستندات جودةً وأسوأها كنقطتي فرز مع قاعدة الأسبقية في التعادل، والانقسام الصادق بين ذوي دليل الجودة وغير ذويه، وتوصيات توجيه حتمية.

## المحتويات

- [1. لماذا سطح جودة للمجموعة](#1-لماذا-سطح-جودة-للمجموعة)
- [2. البدء السريع](#2-البدء-السريع)
- [3. قراءة التقرير](#3-قراءة-التقرير)
- [4. عدم الانحراف عن واجهة الجودة](#4-عدم-الانحراف-عن-واجهة-الجودة)
- [5. النطاقات وقواعد التعادل وقاعدة الصدق](#5-النطاقات-وقواعد-التعادل-وقاعدة-الصدق)
- [6. corpus_quality() مقابل quality() مقابل cluster() مقابل normalize()](#6-corpus_quality-مقابل-quality-مقابل-cluster-مقابل-normalize)
- [7. التحقق والمدخلات الفارغة](#7-التحقق-والمدخلات-الفارغة)
- [8. تسلسل JSON](#8-تسلسل-json)
- [9. جلسة CLI](#9-جلسة-cli)
- [10. وصفات](#10-وصفات)
- [11. ملاحظات لوكلاء الذكاء الاصطناعي](#11-ملاحظات-لوكلاء-الذكاء-الاصطناعي)
- [12. أسئلة شائعة](#12-أسئلة-شائعة)

## 1. لماذا سطح جودة للمجموعة

أداة الجودة (`quality()` و`QualityScoreAnalyzer`) تجيب عن سؤال واحد لكل **نص مفرد**: *ما مدى نظافة هذا النص العربي؟* — الدرجة المركبة 0-100 فوق المكونات الثمانية الموزونة، والقضايا والاقتراحات المجمعة، والنطاق. وهي لم تحسب قط شيئاً عن **المجموعة**. ومع ذلك يحتاج كل أمين مجموعات وكل فرز مكتب محتوى وكل خط تجهيز مسبق الجواب على مستوى المجموعة في تقرير واحد حتمي:

- ما درجة ونطاق جودة كل مستند مع مكوناته الثمانية وقضاياه واقتراحاته (الأحكام لكل مستند بترتيب الإدخال)؟
- إلى أي نطاق تميل المجموعة (`dominant_label` مع `dominant_count` وقاعدة النطاق الأسبق)؟
- ما مجاميع النطاقات الأربعة بالترتيب القانوني (`label_counts` — الشكل لا يعتمد على الإدخال والمجموع يساوي `evidenced` دائماً)؟
- ما متوسط الدرجة فوق كل المستندات ومداه population (`mean_score` و`score_std`)؟
- ما متوسطات المكونات الثمانية فوق ذوي الدليل، وأيها أضعف المكونات وأيها أقواها (`mean_component_scores` و`weakest_component` و`strongest_component`)؟
- أي المستندات أفضل جودةً وأسوأها (نقطتا الفرز `best_quality` / `worst_quality` بقاعدة الفهرس الأسبق)؟
- أي المستندات لا تحمل **أي دليل جودة** (الانقسام الصادق — فراغ أو مسافات فقط أو ترقيم فقط أو أرقام فقط أو لاتينية فقط)؟

`corpus_quality(texts)` تحسب الطبقات كلها في استدعاء واحد — أحكام لكل مستند، مجاميع النطاقات، المتوسطات، أضعف المكونات وأقواها، النطاق المهيمن، نقطتا الفرز، الانقسام الصادق، وقائمة توصيات توجيه حتمية — بلا نماذج ولا شبكة ولا عشوائية.

## 2. البدء السريع

```python
from aranorm import corpus_quality

texts = [
    "هذا نص عربي خالٍ من الأخطاء الإملائية، مكتوب بجُمل قصيرة واضحة ومرتبة.",
    "الكتاب جميل والمحتوى مفيد للقارئ العربي.",
    "ok hello world okay hello world fine hello world نص",
    "",
]

report = corpus_quality(texts)            # استدعاء واحد فوق المجموعة كلها
report.texts_count                        # 4
report.label_counts                       # {'excellent': 0, 'good': 2, 'fair': 1, 'poor': 0}
report.mean_score                         # 79.97 — المتوسط فوق كل المستندات
report.score_std                          # 4.4555 — المدى population فوق كل المستندات
report.weakest_component                  # 'diacritics' — ضعف المجموعة المسيطر
report.strongest_component                # 'spelling'
report.dominant_label                     # 'good' — ميل المجموعة
report.dominant_count                     # 2
report.best_quality                       # 0 — نقطة الفرز (الأعلى درجة)
report.worst_quality                      # 2 — نقطة الفرز (الأدنى درجة بين ذوي الدليل)
(report.evidenced, report.unevidenced)    # (3, 1)
report.mean_component_scores
# {'spelling': 100.0, 'consistency': 86.6667, 'lexical_balance': 85.5567,
#  'readability': 68.1767, 'diacritics': 33.3333, 'rhetorical_richness': 50.0,
#  'structural_balance': 62.5, 'rhetorical_depth': 45.0}
report.summary()
# 'Quality: 4 text(s) — dominant band "good" (2 doc(s)); mean score 79.97; 3 with quality evidence + 1 without.'
```

## 3. قراءة التقرير

**الطبقة لكل مستند** — `report.documents` تحفظ ترتيب الإدخال؛ كل `QualityDoc` يحمل الدرجة المركبة `score`، ونطاق الجودة `label`، والمكونات الثمانية الموزونة `components` (كل واحد بـ`name` و`score` و`weight` و`issues` الخاصة به)، والقضايا المجمعة `issues` والاقتراحات المجمعة `suggestions`، وطول النص المحلل `analyzed_text_length` — متطابقة حقلاً بحقل مع `quality(t).to_dict()` زائد `index`:

```python
doc = report.documents[2]
doc.index                                 # 2
doc.score                                 # 73.03
doc.label                                 # 'fair'
doc.components[0]
# {'name': 'spelling', 'score': 100.0, 'weight': 0.26, 'issues': []}
doc.issues                                # ['Some quality components scored below 75.']
doc.suggestions[:2]
# ['Consider separating Latin fragments from Arabic prose.',
#  'Reduce code-switching for formal Arabic documents.']
doc.analyzed_text_length                  # 51
doc.to_dict() == {'index': 2, **quality(texts[2]).to_dict()}   # True
```

**طبقة المجموعة** — التجميعات المحسوبة مرة واحدة فوق المجموعة:

- `label_counts` — مجاميع النطاقات على مستوى المجموعة بالترتيب القانوني؛ الشكل لا يعتمد على الإدخال والمجموع الرباعي يساوي `evidenced` دائماً.
- `mean_score` — متوسط الدرجة المركبة فوق **كل** المستندات؛ غير ذوو الدليل يسهمون صفراً.
- `score_std` — الانحراف المعياري population للدرجات فوق كل المستندات.
- `mean_component_scores` — متوسط كل مكوّن فوق المستندات ذات الدليل، بالترتيب القانوني للمكونات (`spelling` و`consistency` و`lexical_balance` و`readability` و`diacritics` و`rhetorical_richness` و`structural_balance` و`rhetorical_depth`)؛ الشكل لا يعتمد على الإدخال والمجموعة عديمة الدليل تعطي الهيكل القانوني الصفري.
- `weakest_component` / `strongest_component` — المكوّنان الأدنى والأعلى متوسطاً؛ التعادلات تُحل للترتيب القانوني الأسبق. أضعف مكوّن هو ضعف المجموعة المسيطر — التمريرة الواحدة الأجدى أولاً.
- `dominant_label` / `dominant_count` — النطاق الذي يحمله أكثر المستندات؛ التعادلات تُحل للنطاق القانوني الأسبق.
- `best_quality` / `worst_quality` — نقطتا الفرز (الأعلى/الأدنى درجة بين ذوي الدليل)؛ التعادلات تُحل للفهرس الأسبق.
- `evidenced` / `unevidenced` — الانقسام الصادق.
- `recommendations` — خطوات تالية حتمية قابلة للتنفيذ.

## 4. عدم الانحراف عن واجهة الجودة

طبقة المجموعة تشغّل مُدرِّك `QualityScoreAnalyzer` الافتراضي بدقة — بلا نسخة معدلة وبلا وكيل مبسط. كل حكم لكل مستند متطابق حقلاً بحقل مع `quality(t)`:

```python
from aranorm import quality

texts = ["الكتاب جميل والمحتوى مفيد للقارئ العربي.", "مرحبا"]
report = corpus_quality(texts)
for i, text in enumerate(texts):
    expected = {"index": i, **quality(text).to_dict()}
    assert report.documents[i].to_dict() == expected      # ينجح
```

أي قرار توجيه تتخذه من تقرير المجموعة مسند إلى الأرقام نفسها التي يقرها السطح المفرد — لا انحراف بين الطبقتين.

## 5. النطاقات وقواعد التعادل وقاعدة الصدق

**الترتيب القانوني للنطاقات** — `QUALITY_LABELS == ("excellent", "good", "fair", "poor")`، وهي نطاقات المُدرِّك نفسها (`excellent` ≥ 90 و`good` ≥ 75 و`fair` ≥ 55 و`poor` دون 55). قاموس `label_counts` يحمل المفاتيح الأربعة دائماً بهذا الترتيب (والأصفار داخله)، فتصبح التقارير قابلة للمقارنة عبر المجموعات ولا يعتمد شكلها على الإدخال. والترتيب القانوني للمكونات — `QUALITY_COMPONENTS == ("spelling", "consistency", "lexical_balance", "readability", "diacritics", "rhetorical_richness", "structural_balance", "rhetorical_depth")` — يطابق ترتيب إصدار المُدرِّك الثابت ومثبّت باختبار.

**تعادل النطاق المهيمن** — التعادل في عدد المستندات يُحل للنطاق القانوني الأسبق: تعادل 1-1 بين good وfair يميل إلى **good**.

**تعادل المكونات** — تقارن `weakest_component` و`strongest_component` المتوسطات بترتيب المكونات القانوني، فـ**المكوّن الأسبق يفوز** بأي تعادل: ثلاثة مكونات عند 100.0 تسمّي `spelling` أقواها.

**تعادل الفرز** — تقارن `best_quality` و`worst_quality` الدرجات المركبة فوق ذوي الدليل بترتيب الإدخال، فـ**الفهرس الأسبق يفوز** بأي تعادل؛ وإذا تساوت كل الدرجات تتطابق النقطتان.

**قاعدة الصدق لغير ذوي الدليل** — المُدرِّك يُرجع للمستند عديم أي حرف عربي (فراغ أو مسافات فقط أو ترقيم فقط أو أرقام فقط أو لاتينية فقط) درجته المركبة الافتراضية للمحتوى الصفري (81.28 / `"good"`)، وترفض طبقة المجموعة معاملة ذلك الافتراض حكماً واثقاً: مثل هذا المستند **لا يُدخل** في `label_counts` ويُقرأ *بلا دليل جودة*:

```python
from aranorm.utils.constants import ARABIC_LETTERS

report = corpus_quality(["نص عربي واضح للقارئ.", "hello world", "", "123 456"])
report.documents[1].score                 # 81.28 (الافتراضي للمحتوى الصفري)
report.documents[1].label                 # 'good' — لكنه غير مُدخل أدناه
report.label_counts["good"]               # 1 — المستند ذو الدليل وحده
report.evidenced                          # 1
report.unevidenced                        # 3
```

المستند الحامل لحرف عربي واحد على الأقل يحمل دليلاً دائماً — `"نص 123"` ذو دليل (حروفه العربية تهيمن على الحكم)؛ أما `"123 456"` و`"hello world"` فبلا دليل.

## 6. corpus_quality() مقابل quality() مقابل cluster() مقابل normalize()

- `quality(text)` — نص واحد داخل، حكم واحد خارج. استخدمه للتحقق من مستند مفرد رفعته طبقة المجموعة.
- `corpus_quality(texts)` — سؤال المجموعة: أحكام لكل مستند + تجميعات + فرز + توصيات في استدعاء واحد.
- `cluster(texts)` — يجمع المستندات بحسب تداخل المفردات؛ لا يقيس النظافة. وجّه بحسب `label_counts` ثم اجمع المتشابهات بـ`cluster()` عند الحاجة.
- `normalize(text)` — خط التطبيع (الإملاء والهمزات والترقيم)؛ الخطوة الطبيعية التالية لنقطة `worst_quality` حين تميل المجموعة إلى fair/poor — ثم أعد التدريج بـ`quality()` لتأكيد التحسن.
- `search(texts, query)` — يرتب الجمل مقابل استعلام؛ استخدمه لتفحص الصياغة داخل مجموعة متجانسة أو مائلة.
- `analyze_readability(text)` / `corpus_readability(texts)` — منظور الصعوبة (ما مدى صعوبة القراءة)، سؤال مختلف عن منظور النظافة (ما مدى جودة الكتابة).

## 7. التحقق والمدخلات الفارغة

مطابق لكل أسطح النداء الواحد للمجموعة: المكرر الفارغ صالح ويعيد تقريراً فارغاً؛ النص المفرد `str` والأعضاء غير النصية يرفعون `InvalidTextError`:

```python
from aranorm.exceptions import InvalidTextError

corpus_quality([]).texts_count            # 0
corpus_quality([]).summary()              # 'Empty corpus.'
corpus_quality([]).dominant_label         # None

try:
    corpus_quality("نص مفرد")
except InvalidTextError:
    ...                                   # النص المفرد ليس مجموعة

corpus_quality(["نص عربي", 42])           # InvalidTextError: document at index 1 is int, expected str
```

## 8. تسلسل JSON

`to_dict()` / `to_json()` حتميتان ومتطابقتان بايتاً بايتاً عبر العمليات للمجموعة نفسها:

```python
import json
from aranorm import corpus_quality

report = corpus_quality(["الكتاب جميل والمحتوى مفيد للقارئ العربي.", ""])
payload = json.loads(report.to_json())
list(payload.keys())
# ['texts_count', 'documents', 'label_counts', 'mean_score', 'score_std',
#  'mean_component_scores', 'weakest_component', 'strongest_component',
#  'dominant_label', 'dominant_count', 'best_quality', 'worst_quality',
#  'evidenced', 'unevidenced', 'recommendations']
payload["dominant_label"]                 # 'good'
payload["evidenced"]                      # 1
```

أعد بناء التقرير من JSON بالفئات المصدرة — `QualityCorpusReport(**{k: v for k, v in payload.items() if k != "documents"})` مع `QualityDoc` واحد لكل عنصر في `payload["documents"]`.

## 9. جلسة CLI

الأمر `qualityreport` يقرأ ملفاً (مستند في كل سطر) ويطبع تقرير المجموعة:

```bash
cat texts.txt
# هذا نص عربي خالٍ من الأخطاء الإملائية، مكتوب بجُمل قصيرة واضحة ومرتبة.
# الكتاب جميل والمحتوى مفيد للقارئ العربي.
# ok hello world okay hello world fine hello world نص
# ...

python -m aranorm.cli qualityreport -f texts.txt
# Documents        : 4
# Bands            : excellent 0 / good 2 / fair 1 / poor 0
# Mean score       : 79.9700
# Score spread     : 4.4555
# Components       : weakest diacritics / strongest spelling
# Triage entry     : best #0 / worst #2
# Evidenced        : 3 + 1 without quality evidence
# Documents        :
#   #0 — good, 85.40/100 (8 component(s))
#   #1 — good, 80.17/100 (8 component(s))
#   #2 — fair, 73.03/100 (8 component(s))
#   #3 — good, 81.28/100 (8 component(s))
# Recommendations  :
#   - 1 document(s) carry no quality evidence — review them individually with quality().
#   - Mixed-quality corpus — route documents by their label_counts, group same-band documents with cluster(), or rank sentences with search().
#   - diacritics is the corpus' weakest quality component (mean 33.3333/100) — address it with the matching normalize() pass before downstream modeling.
# Summary          : Quality: 4 text(s) — dominant band "good" (2 doc(s)); mean score 79.97; 3 with quality evidence + 1 without.

python -m aranorm.cli qualityreport -f texts.txt --json   # قراءة آلية مع صدى "texts"
```

## 10. وصفات

**الفرز بالتنظيف أولاً** — وجّه المجموعة ثم اعمل على أضعف مستند أولاً باقتراحاته الخاصة قائمة عمل:

```python
from aranorm import corpus_quality, quality

texts = [
    "هذا نص عربي سليم مكتوب بعناية للقارئ.",
    "ok hello world okay hello world fine hello world نص",
    "الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المستمرة على مر العصور.",
]
report = corpus_quality(texts)
report.worst_quality                      # 1 — أضعف المستندات ذوي الدليل
report.documents[1].score                 # 73.03
report.documents[1].label                 # 'fair'
report.documents[1].suggestions[:2]
# ['Consider separating Latin fragments from Arabic prose.',
#  'Reduce code-switching for formal Arabic documents.']
quality(texts[1]).summary()               # 'Quality: 73.0/100 (fair) — 1 issue(s).'
```

ملاحظة: `normalize()` ينظف الإملاء والهمزات والترقيم لكنه لا يترجم الخلط اللاتيني — قائمة `suggestions` الخاصة بالمستند هي قائمة العمل الصادقة لتلك الحالة.

**تدقيق غير ذوي الدليل** — دقق المستندات التي لم تستطع المجموعة تدرّيجها قبل أي استنتاج:

```python
from aranorm.utils.constants import ARABIC_LETTERS

mixed = ["نص عربي واضح للقارئ.", "...", "hello world", ""]
report = corpus_quality(mixed)
report.unevidenced                        # 3
for i, doc in enumerate(report.documents):
    if not any(ch in ARABIC_LETTERS for ch in mixed[i]):
        print(i, "— no quality evidence")
# 1 — no quality evidence
# 2 — no quality evidence
# 3 — no quality evidence
```

**بوابة ما قبل المعالجة** — المجموعة المائلة إلى good/excellent جاهزة للنمذجة اللاحقة؛ والمجموعة المهيمن عليها poor/fair يجب تنظيفها أولاً. استخدم `dominant_label` بوابة، و`worst_quality` فهرس بداية، و`label_counts` خريطة توجيه:

```python
gate = ["نص جاهز للنمذجة بجمل قصيرة واضحة.", "نص آخر سليم ومكتوب بعناية للقارئ العربي."]
gate_report = corpus_quality(gate)
gate_report.dominant_label                # 'good'
all(d.score >= 75 for d in gate_report.documents)   # True — تابع
```

**التحسين الموجّه بالمكونات** — `weakest_component` يسمّي التمريرة الواحدة الأجدى أولاً؛ وحين ينخفض متوسطه دون 50 تسمّيه التوصيات صراحةً بتمريرة `normalize()` المطابقة.

## 11. ملاحظات لوكلاء الذكاء الاصطناعي

- مسار الاستيراد: `from aranorm import corpus_quality` (مساحة `analysis` تكشف `analyze_corpus_quality` و`QUALITY_LABELS` و`QUALITY_COMPONENTS`).
- استدعاء واحد بلا تجهيز وبلا نماذج: `corpus_quality(texts)` تقبل أي مكرر من `str` (قائمة، مولد، أسطر ملف) وتعيد `QualityCorpusReport` حاملة `to_dict()` / `to_json()` / `summary()`.
- التقرير **معنون بالموضع**: الدليل لكل مستند في `report.documents[i]` (مع `index`)، والنص المصدى غير محمول.
- دلالة النطاق: الافتراضي للمُدرِّك للمحتوى الصفري هو الدرجة المركبة 81.28 / `"good"`، لكن طبقة المجموعة تُدخل في الحساب المستندات الحاملة لحرف عربي واحد على الأقل فقط — `label_counts` مجموعها `evidenced` دائماً، و`unevidenced` يغطي الفراغ والمسافات فقط والترقيم فقط والأرقام فقط واللاتينية فقط.
- التعادلات: النطاق المهيمن → النطاق القانوني الأسبق؛ طرفا المكونات → المكوّن القانوني الأسبق؛ نقطتا الفرز → فهرس الإدخال الأسبق. كل التجميعات حتمية؛ المجموعة نفسها تعطي JSON متطابقاً بايتاً بايتاً في كل العمليات.
- بيان القدرات: `aranorm.capabilities()["corpus_quality"]` يحمل القسم (المحركات، الافتراضات، التجميعات، قاعدة عدم الدليل).
- CLI: `python -m aranorm.cli qualityreport -f FILE [--json]`.
- حقائق ثابتة (1.62.0): 325 تصديراً مسمى في المستوى الأعلى، 78 أمر CLI، 188 اسماً في مساحة `analysis`، 33 دالة `analyze_*` فورية في المستوى الأعلى.

## 12. أسئلة شائعة

**هل تعيد طبقة المجموعة ضبط المُدرِّك؟** لا — تشغّل `QualityScoreAnalyzer` الافتراضي بدقة (الأوزان: spelling 0.26 وconsistency 0.22 وlexical_balance 0.19 وreadability 0.10 وdiacritics 0.05 وrhetorical_richness 0.08 وstructural_balance 0.07 وrhetorical_depth 0.03)؛ انعدام الانحراف مع `quality()` مثبّت باختبار.

**لماذا لا يُحسب المستند الفارغ "جيداً" في مجاميع المجموعة؟** الدرجة الافتراضية للمُدرِّك للمحتوى الصفري (81.28) ليست قياساً. المستند عديم أي حرف عربي لا يحمل دليل جودة أصلاً؛ تعيد طبقة المجموعة قراءته بلا دليل لا حكماً واثقاً.

**كيف آخذ تفاصيل المكونات الخام لكل مستند؟** `report.documents[i].components` — كل عنصر يحمل `name` و`score` و`weight` و`issues` الخاصة بالمكوّن، تماماً كما يقرها المُدرِّك.

**هل هي حتمية؟** نعم — قواعد، بلا عشوائية؛ الاستدعاءات المكررة والتشغيلات عبر العمليات تعطي JSON متطابقاً بايتاً بايتاً.

**هل يعالج النص المختلط العربي/اللاتيني؟** المستند الحامل لأي حرف عربي ذو دليل ويُدرَّج فوق محتواه كله (الخلط اللاتيني يؤثر على مكوّن الاتساق)؛ والمستند اللاتيني الصرف بلا دليل.

**ما الفرق عن corpus_readability()؟** `corpus_readability()` تجيب "ما مدى صعوبة قراءة كل مستند" (منظور الصعوبة)؛ و`corpus_quality()` تجيب "ما مدى جودة كتابة كل مستند" (منظور النظافة — الإملاء والاتساق والتوازن والتغطية البلاغية). كلتاهما تعملان فوق المجموعة نفسها بعقد انعدام الانحراف نفسه.
