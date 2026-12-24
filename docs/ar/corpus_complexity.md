# تعقيد المجموعة في استدعاء واحد — `corpus_complexity()`

> **منذ 1.61.0.** استدعاء واحد يجيب عن سؤال التعقيد الصرفي الذي يطرحه كل أمين مجموعات عربية وكل فرز مكتب محتوى وكل خط تجهيز مسبق عن أي مجموعة واردة: **ما كثافة كل مستند صرفياً، إلى أي تعقيد تميل المجموعة كلها، وأي المستندات لا تحمل أي دليل تعقيد على الإطلاق؟**

يعيد السطح استخدام المحرّك نفسه الذي عرّفته واجهة الملمس المعجمي دائماً — `ComplexityAnalyzer` بمتوسط طول الكلمة غير الحساس للتشكيل، وحصة الأشكال الملتحمة (الوحول بطول ستة أحرف فأكثر الحاملة لعدة سوابق وزوائد ولاحقات دفعة واحدة)، وتوزيع الأطوال لكل كلمة، والوسم `simple` / `moderate` / `complex` — بلا **انحراف (zero drift)**: الأحكام لكل مستند داخل التقرير متطابقة حقلاً بحقل مع `analyze_complexity(t).to_dict()`. وفوق هذا الدليل يضيف السطح تجميعات المجموعة التي لم تحسبها الواجهة المفردة قط في تقرير واحد: مجاميع الأوسمة على مستوى المجموعة بالترتيب القانوني (`simple` ثم `moderate` ثم `complex`)، ومتوسط طول الكلمة فوق كل المستندات، ومتوسط حصة الالتحام فوق المستندات ذات الدليل، والوسم المهيمن مع عدد مستنداته (التعادلات تُحل للوسم القانوني الأسبق)، وأكثر المستندات تعقيداً وأقلها كنقطتي فرز مع قاعدة الأسبقية في التعادل، والانقسام الصادق بين ذوي دليل التعقيد وغير ذويه، وتوصيات توجيه حتمية.

## المحتويات

- [1. لماذا سطح تعقيد للمجموعة](#1-لماذا-سطح-تعقيد-للمجموعة)
- [2. البدء السريع](#2-البدء-السريع)
- [3. قراءة التقرير](#3-قراءة-التقرير)
- [4. عدم الانحراف عن واجهة التعقيد](#4-عدم-الانحراف-عن-واجهة-التعقيد)
- [5. الأوسمة وقواعد التعادل وقاعدة الصدق](#5-الأوسمة-وقواعد-التعادل-وقاعدة-الصدق)
- [6. corpus_complexity() مقابل analyze_complexity() مقابل cluster() مقابل summarize()](#6-corpus_complexity-مقابل-analyze_complexity-مقابل-cluster-مقابل-summarize)
- [7. التحقق والمدخلات الفارغة](#7-التحقق-والمدخلات-الفارغة)
- [8. تسلسل JSON](#8-تسلسل-json)
- [9. جلسة CLI](#9-جلسة-cli)
- [10. وصفات](#10-وصفات)
- [11. ملاحظات لوكلاء الذكاء الاصطناعي](#11-ملاحظات-لوكلاء-الذكاء-الاصطناعي)
- [12. أسئلة شائعة](#12-أسئلة-شائعة)

## 1. لماذا سطح تعقيد للمجموعة

أداة التعقيد (`analyze_complexity()` و`ComplexityAnalyzer`) تجيب عن سؤال واحد لكل **نص مفرد**: *ما الكثافة الصرفية لهذا النص العربي؟* — متوسط طول الكلمة غير الحساس للتشكيل، وحصة الأشكال الملتحمة، وتوزيع الأطوال، والوسم. وهي لم تحسب قط شيئاً عن **المجموعة**. ومع ذلك يحتاج كل أمين مجموعات وكل فرز مكتب محتوى وكل خط تجهيز مسبق الجواب على مستوى المجموعة في تقرير واحد حتمي:

- ما وسم التعقيد لكل مستند مع مقاييسه كلها (الأحكام لكل مستند بترتيب الإدخال)؟
- إلى أي وسم تميل المجموعة (`dominant_label` مع `dominant_count` وقاعدة الوسم الأسبق)؟
- ما مجاميع الأوسمة الثلاثة بالترتيب القانوني (`label_counts` — الشكل لا يعتمد على الإدخال والمجموع يساوي `evidenced` دائماً)؟
- ما متوسط طول الكلمة فوق كل المستندات ومتوسط حصة الالتحام فوق ذوي الدليل؟
- أي المستندات الأكثر تعقيداً وأقلها (نقطتا الفرز `most_complex` / `least_complex` بقاعدة الفهرس الأسبق)؟
- أي المستندات لا تحمل **أي دليل تعقيد** (الانقسام الصادق — فراغ أو ترقيم فقط أو لاتينية فقط)؟

`corpus_complexity(texts)` تحسب الطبقات كلها في استدعاء واحد — أحكام لكل مستند، مجاميع الأوسمة، المتوسطان، الوسم المهيمن، نقطتا الفرز، الانقسام الصادق، وقائمة توصيات توجيه حتمية — بلا نماذج ولا شبكة ولا عشوائية.

## 2. البدء السريع

```python
from aranorm import corpus_complexity

corpus = [
    "الطاقة الشمسية مصدر مهم للطاقة النظيفة",
    "طاقة الرياح طاقة نظيفة ومتجددة",
    "الطاقة المتجددة تطوير مهم للمستقبل",
    "أهلاً يا صديقي شلونك اليوم",
    "",
    "... !!! ؟؟؟",
]

report = corpus_complexity(corpus)        # استدعاء واحد فوق المجموعة كلها
report.texts_count                        # 6
report.label_counts                       # {'simple': 0, 'moderate': 1, 'complex': 3}
report.mean_avg_word_length               # 3.4833 — المتوسط فوق كل المستندات
report.mean_fused_ratio                   # 0.4167 — المتوسط فوق ذوي الدليل
report.dominant_label                     # 'complex' — ميل المجموعة
report.dominant_count                     # 3
report.most_complex                       # 2 — نقطة الفرز (الأعلى متوسط طول)
report.least_complex                      # 3 — نقطة الفرز (الأدنى متوسط بين ذوي الدليل)
(report.evidenced, report.unevidenced)    # (4, 2)
report.summary()
# 'Complexity: 6 text(s) — dominant label "complex" (3 doc(s)); mean word length 3.48; 4 with complexity evidence + 2 without.'
```

## 3. قراءة التقرير

**الطبقة لكل مستند** — `report.documents` تحفظ ترتيب الإدخال؛ كل `ComplexityDoc` يحمل `avg_word_length` غير الحساس للتشكيل، و`max_word_length`، وحصة `fused_ratio`، وتوزيع `length_distribution` لكل طول، وعدد كلمات المحتوى `word_count`، ووسم التعقيد `label` — متطابقة حقلاً بحقل مع `analyze_complexity(t).to_dict()` زائد `index`:

```python
doc = report.documents[0]
doc.index                                 # 0
doc.avg_word_length                       # 5.5
doc.max_word_length                       # 7
doc.fused_ratio                           # 0.6666666666666666
doc.length_distribution                   # {6: 2, 7: 2, 4: 1, 3: 1}
doc.word_count                            # 6
doc.label                                 # 'complex'
report.documents[0].to_dict()
# {'index': 0, 'avg_word_length': 5.5, 'max_word_length': 7,
#  'fused_ratio': 0.6667,
#  'length_distribution': {'6': 2, '7': 2, '4': 1, '3': 1},
#  'word_count': 6, 'label': 'complex'}
report.documents[3].to_dict()
# {'index': 3, 'avg_word_length': 4.2, 'max_word_length': 5,
#  'fused_ratio': 0.0,
#  'length_distribution': {'4': 1, '2': 1, '5': 3},
#  'word_count': 5, 'label': 'moderate'}
```

**طبقة المجموعة** — التجميعات المحسوبة مرة واحدة فوق المجموعة:

- `label_counts` — مجاميع الأوسمة على مستوى المجموعة بالترتيب القانوني؛ الشكل لا يعتمد على الإدخال والمجموع الثلاثي يساوي `evidenced` دائماً.
- `mean_avg_word_length` — متوسط طول الكلمة فوق **كل** المستندات؛ غير ذوو الدليل يسهمون صفراً.
- `mean_fused_ratio` — متوسط حصة الالتحام فوق المستندات ذات الدليل.
- `dominant_label` / `dominant_count` — الوسم الذي يحمله أكثر المستندات؛ التعادلات تُحل للوسم القانوني الأسبق.
- `most_complex` / `least_complex` — نقطتا الفرز (الأعلى/الأدنى متوسط طول بين ذوي الدليل)؛ التعادلات تُحل للفهرس الأسبق.
- `evidenced` / `unevidenced` — الانقسام الصادق.
- `recommendations` — خطوات تالية حتمية قابلة للتنفيذ.

## 4. عدم الانحراف عن واجهة التعقيد

طبقة المجموعة تشغّل محرّك `ComplexityAnalyzer` الافتراضي بدقة — بلا نسخة معدلة وبلا وكيل مبسط. كل حكم لكل مستند متطابق حقلاً بحقل مع `analyze_complexity(t)`:

```python
from aranorm.analysis.complexity_analyzer import analyze_complexity

corpus = ["الطاقة الشمسية مصدر مهم للطاقة النظيفة", "مرحبا"]
report = corpus_complexity(corpus)
for i, text in enumerate(corpus):
    expected = {"index": i, **analyze_complexity(text).to_dict()}
    assert report.documents[i].to_dict() == expected      # ينجح
```

أي قرار توجيه تاتخذه من تقرير المجموعة مسند إلى الأرقام نفسها التي يقرها السطح المفرد — لا انحراف بين الطبقتين.

## 5. الأوسمة وقواعد التعادل وقاعدة الصدق

**الترتيب القانوني للأوسمة** — `COMPLEXITY_LABELS == ("simple", "moderate", "complex")`. قاموس `label_counts` يحمل المفاتيح الثلاثة دائماً بهذا الترتيب (والأصفار داخله)، فتصبح التقارير قابلة للمقارنة عبر المجموعات ولا يعتمد شكلها على الإدخال.

**تعادل الوسم المهيمن** — التعادل في عدد المستندات يُحل للوسم القانوني الأسبق: تعادل 1-1 بين simple وmoderate يميل إلى **simple**.

**تعادل الفرز** — تقارن `most_complex` و`least_complex` متوسطات الطول فوق ذوي الدليل بترتيب الإدخال، فـ**الفهرس الأسبق يفوز** بأي تعادل؛ وإذا تساوت كل الأطوال المتوسطة تتطابق النقطتان.

**قاعدة الصدق لغير ذوي الدليل** — المحرك يُرجع للمستند عديم كلمات المحتوى وسم `"simple"` الافتراضي بصفر مقاييس، وترفض طبقة المجموعة معاملة ذلك الافتراض حكماً واثقاً: المستند ذو `word_count == 0` (فراغ أو ترقيم فقط أو لاتينية فقط — المحرك يسقط الشظايا اللاتينية الصرفة) **لا يُدخل** في `label_counts` ويُقرأ *بلا دليل تعقيد*:

```python
report = corpus_complexity(["الطاقة الشمسية مصدر مهم", "hello world", ""])
report.documents[1].word_count             # 0
report.documents[1].label                  # 'simple' (الافتراض الافتراضي للمحرك للنص الصفري)
report.label_counts["simple"]              # 0 — لم يُحسب دليلاً
report.evidenced                           # 1
report.unevidenced                         # 2
```

والقاعدة نفسها تحمي المستند المختلط الخطوط: تسقط الشظايا اللاتينية قبل إحصاءات الأطوال، فيُقاس `"هذا نص عربي hello"` فوق كلماته العربية المحتوى وحدها.

## 6. corpus_complexity() مقابل analyze_complexity() مقابل cluster() مقابل summarize()

- `analyze_complexity(text)` — نص واحد داخل، حكم واحد خارج. استخدمه للتحقق من مستند مفرد رفعته طبقة المجموعة.
- `corpus_complexity(texts)` — سؤال المجموعة: أحكام لكل مستند + تجميعات + فرز + توصيات في استدعاء واحد.
- `cluster(texts)` — يجمع المستندات بحسب تداخل المفردات؛ لا يقيس الكثافة الصرفية. وجّه بحسب `label_counts` ثم اجمع المتشابهات بـ`cluster()` عند الحاجة.
- `summarize(text)` — ينضغط المستند؛ الخطوة الطبيعية التالية لنقطة `most_complex` حين تميل المجموعة إلى التعقيد.
- `search(texts, query)` — يرتب الجمل مقابل استعلام؛ استخدمه لتفحص الصياغة داخل مجموعة متجانسة أو مائلة.

## 7. التحقق والمدخلات الفارغة

مطابق لكل أسطح النداء الواحد للمجموعة: المكرر الفارغ صالح ويعيد تقريراً فارغاً؛ النص المفرد `str` والأعضاء غير النصية يرفعون `InvalidTextError`:

```python
from aranorm.exceptions import InvalidTextError

corpus_complexity([]).texts_count          # 0
corpus_complexity([]).summary()            # 'Empty corpus.'
corpus_complexity([]).dominant_label       # None

try:
    corpus_complexity("نص مفرد")
except InvalidTextError:
    ...                                    # النص المفرد ليس مجموعة

corpus_complexity(["نص عربي", 42])         # InvalidTextError: document at index 1 is int, expected str
```

## 8. تسلسل JSON

`to_dict()` / `to_json()` حتميتان ومتطابقتان بايتاً بايتاً عبر العمليات للمجموعة نفسها:

```python
import json
from aranorm import corpus_complexity

report = corpus_complexity(["طاقة نظيفة ومتجددة", ""])
payload = json.loads(report.to_json())
payload["label_counts"]                    # {'simple': 0, 'moderate': 0, 'complex': 1}
payload["mean_avg_word_length"]            # 2.6667
payload["documents"][0]["length_distribution"]
# {'4': 1, '5': 1, '7': 1}
```

أعد بناء التقرير من JSON بالفئات المصدرة — `ComplexityCorpusReport(**{k: v for k, v in payload.items() if k != "documents"})` مع `ComplexityDoc` واحد لكل عنصر في `payload["documents"]` (انتبه: مفاتيح `length_distribution` تعود سلاسل من JSON؛ أعد بناءها بـ`int`).

## 9. جلسة CLI

الأمر `complexityreport` يقرأ ملفاً (مستند في كل سطر) ويطبع تقرير المجموعة:

```bash
cat texts.txt
# الطاقة الشمسية مصدر مهم للطاقة النظيفة
# طاقة الرياح طاقة نظيفة ومتجددة
# الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات
# مرحبا

python -m aranorm.cli complexityreport -f texts.txt
# Documents        : 4
# Labels           : simple 0 / moderate 1 / complex 3
# Mean word length : 5.2062
# Mean fused ratio : 0.3917
# Triage entry     : most complex #0 / least complex #3
# Evidenced        : 4 + 0 without complexity evidence
# Documents        :
#   #0 — complex, avg len 5.50, fused 0.67 (6 word(s))
#   #1 — complex, avg len 5.20, fused 0.40 (5 word(s))
#   #2 — complex, avg len 5.12, fused 0.50 (8 word(s))
#   #3 — moderate, avg len 5.00, fused 0.00 (1 word(s))
# Recommendations  :
#   - Mixed-complexity corpus — route documents by their label_counts, group similar documents with cluster(), or rank sentences with search().
#   - The corpus leans complex — simplify the densest documents first (start at index 0) or condense them with summarize().
# Summary          : Complexity: 4 text(s) — dominant label "complex" (3 doc(s)); mean word length 5.21; 4 with complexity evidence + 0 without.

python -m aranorm.cli complexityreport -f texts.txt --json   # قراءة آلية مع صدى "texts"
```

## 10. وصفات

**الفرز بالتبسيط أولاً** — وجّه المجموعة ثم اعمل على أكثر مستند كثافة أولاً:

```python
from aranorm import corpus_complexity

corpus = [
    "استفاد المستثمرون من التطورات التقنية المتسارعة التي أعادت تشكيل أسواق الطاقة المتجددة على مستوى العالم خلال العقد الأخير",
    "ذهب الولد إلى المدرسة ورجع إلى البيت قبل الظهر",
    "أعلنت الوزارة عن خطة إصلاح شاملة تستهدف إعادة هيكلة القطاع بما يخدم التنمية المستدامة",
    "أكل أحمد خبزا",
]
report = corpus_complexity(corpus)
report.label_counts                        # {'simple': 1, 'moderate': 1, 'complex': 2}
report.most_complex                        # 0 — أكثر المستندات كثافة
report.dominant_label                      # 'complex'
# report.recommendations[1]
# 'The corpus leans complex — simplify the densest documents first (start at index 0) or condense them with summarize().'
```

**تدقيق غير ذوي الدليل** — دقق المستندات التي لم تستطع المجموعة قياسها قبل أي استنتاج:

```python
unevidenced = [i for i, d in enumerate(report.documents) if d.word_count == 0]
```

**بوابة ما قبل التضمين** — المجموعة المائلة إلى التعقيد تستفيد غالباً من تمريرة تطبيع وتلخيص قبل تخزين المتجهات؛ استخدم `report.most_complex` فهرس بداية و`label_counts` خريطة توجيه.

**تسلسل منهج تعليمي** — رتّب المستندات من `least_complex` إلى `most_complex` لبناء مسار قراءة متدرج فوق المجموعة.

## 11. ملاحظات لوكلاء الذكاء الاصطناعي

- مسار الاستيراد: `from aranorm import corpus_complexity` (مساحة `analysis` تكشف `analyze_corpus_complexity` و`COMPLEXITY_LABELS`).
- استدعاء واحد بلا تجهيز وبلا نماذج: `corpus_complexity(texts)` تقبل أي مكرر من `str` (قائمة، مولد، أسطر ملف) وتعيد `ComplexityCorpusReport` حاملة `to_dict()` / `to_json()` / `summary()`.
- التقرير **معنون بالموضع**: الدليل لكل مستند في `report.documents[i]` (مع `index`)، والنص المصدى غير محمول.
- دلالة الوسم: الافتراض الافتراضي للمحرك للنص الصفري هو `"simple"`، لكن طبقة المجموعة تُدخل في الحساب المستندات ذات `word_count > 0` فقط — `label_counts` مجموعها `evidenced` دائماً، و`unevidenced` يغطي الفراغ والترقيم فقط واللاتينية فقط.
- التعادلات: الوسم المهيمن → الوسم القانوني الأسبق؛ نقطتا الفرز → فهرس الإدخال الأسبق. كل التجميعات حتمية؛ المجموعة نفسها تعطي JSON متطابقاً بايتاً بايتاً في كل العمليات.
- بيان القدرات: `aranorm.capabilities()["corpus_complexity"]` يحمل القسم (المحركات، الافتراضات، التجميعات، قاعدة عدم الدليل).
- CLI: `python -m aranorm.cli complexityreport -f FILE [--json]`.
- حقائق ثابتة (1.61.0): 321 تصديراً مسمى في المستوى الأعلى، 77 أمر CLI، 182 اسماً في مساحة `analysis`، 33 دالة `analyze_*` فورية في المستوى الأعلى.

## 12. أسئلة شائعة

**هل تعيد طبقة المجموعة ضبط المحرك؟** لا — تشغّل `ComplexityAnalyzer` الافتراضي بدقة (`complex_threshold=5.0` و`simple_threshold=4.0` و`fused_length=6`)؛ انعدام الانحراف مع `analyze_complexity()` مثبّت باختبار.

**لماذا لا يُحسب المستند الفارغ "بسيطاً" في مجاميع المجموعة؟** وسم المحرك الافتراضي للنص الصفري هو `"simple"`، لكن المستند عديم كلمات المحتوى لا يحمل قياساً أصلاً. تعيد طبقة المجموعة قراءته بلا دليل تعقيد لا حكماً واثقاً.

**كيف آخذ التوزيعات الخام لكل مستند؟** `report.documents[i].length_distribution` — المفاتيح أطوال أحرف مقيدة بـ8 والقيم تكرارات، تماماً كما يقره المحرك.

**هل هي حتمية؟** نعم — قواعد، بلا عشوائية؛ الاستدعاءات المكررة والتشغيلات عبر العمليات تعطي JSON متطابقاً بايتاً بايتاً.

**هل يعالج النص المختلط العربي/اللاتيني؟** تسقط الشظايا اللاتينية الصرفة قبل الإحصاءات؛ يُقاس المحتوى العربي وحده. والمستند اللاتيني الصرف بلا دليل.

**أين تعود مفاتيح التوزيع سلاسل في JSON؟** مفاتيح كائنات JSON سلاسل دائماً؛ أعد بناء `length_distribution` بـ`{int(k): v for k, v in payload.items()}` عند إعادة التركيب.
