# اشتقاق الجذور على المجموعة النصية في استدعاء واحد — `corpus_roots()`

> **منذ 1.67.0.** استدعاء واحد يجيب عن سؤال الاشتقاق الذي يطرحه كل مكتب لغوي وكل خط تحرير وكل بوابة ما قبل النشر عن أي مجموعة عربية واردة: **أي المستندات تُشتق مفرداتها غنىً من الجذور الثلاثية المتميزة، وكم يحمل المجموع من ملمس الاشتقاق، وأي المستندات يُقرأ قولبياً؟**

يعيد السطح استخدام المحرّك نفسه الذي عرّفته واجهة الجذور دائماً — `RootDensityAnalyzer` فوق المستخرج الجذري الحتمي المطابِق للأنماط المدمج في `aranorm.utils.root_extractor` — بلا **انحراف (zero drift)**: الأحكام لكل مستند داخل التقرير متطابقة حقلاً بحقل مع `roots(t).to_dict()` (`root_count` و`unique_roots` و`hapax_ratio` و`top_root` و`diversity_index` و`label`). وفوق هذا الدليل يضيف السطح تجميعات المجموعة التي لم تحسبها الواجهة المفردة قط في تقرير واحد: المفردات الاشتقاقية على مستوى المجموعة (`corpus_unique_roots` — عدد الجذور **المتميزة** المستخرجة عبر المستندات ذات الدليل)، والمتوسطات `mean_unique_roots` و`mean_hapax_ratio` و`mean_diversity` مع مداها population فوق ذوي الدليل، وجدول الجذور المهيمنة `dominant_roots` (`root`/`occurrences`/`documents`) بترتيب الحدوث على مستوى المجموعة والتعادل المعجمي والسقف 10، وتوزيع التسميات المجمّع بالترتيب الشديد الثابت (`root_rich` / `moderate` / `sparse`)، ونقطتا الفرز الأغنى / الأكثر قالبية بقاعدة الفهرس الأسبق، والانقسام الصادق بين ذوي الدليل وغير ذويه — البوابة أصلية للمحرّك: يُرجع المحلل قيمته الافتراضية الصفرية عندما يفحص أقل من `ROOT_MIN_WORDS == 3` كلمة محتوى، فتُغطّى المستندات الفارغة والستوب-ووردية والأرقام فقط واللاتينية فقط بـ`unevidenced` — وتوصيات توجيه حتمية.

## المحتويات

- [1. لماذا سطح جذور للمجموعة](#1-لماذا-سطح-جذور-للمجموعة)
- [2. البدء السريع](#2-البدء-السريع)
- [3. قراءة التقرير](#3-قراءة-التقرير)
- [4. عدم الانحراف عن واجهة الجذور](#4-عدم-الانحراف-عن-واجهة-الجذور)
- [5. دلالات التنوع وقواعد التعادل وقاعدة الصدق](#5-دلالات-التنوع-وقواعد-التعادل-وقاعدة-الصدق)
- [6. corpus_roots() مقابل roots() مقابل corpus_keywords() مقابل cluster()](#6-corpus_roots-مقابل-roots-مقابل-corpus_keywords-مقابل-cluster)
- [7. التحقق والمدخلات الفارغة](#7-التحقق-والمدخلات-الفارغة)
- [8. تسلسل JSON](#8-تسلسل-json)
- [9. جلسة CLI](#9-جلسة-cli)
- [10. وصفات](#10-وصفات)
- [11. ملاحظات لوكلاء الذكاء الاصطناعي](#11-ملاحظات-لوكلاء-الذكاء-الاصطناعي)
- [12. أسئلة شائعة](#12-أسئلة-شائعة)

## 1. لماذا سطح جذور للمجموعة

أداة الجذور (`roots()` و`analyze_root_density()`) تجيب عن سؤال واحد لكل **نص مفرد**: *ما كثافة الاشتقاق الجذري في هذا النص؟* — تقرير حتمي بعدد الكلمات المفحوصة والجذور الفريدة ونسبة الهاباكس والجذر الأول ومؤشر التنوع والتسمية. وهي لم تحسب قط شيئاً عن **المجموعة**. ومع ذلك يحتاج كل مكتب لغوي وكل خط تحرير وكل بوابة ما قبل النشر الجواب على مستوى المجموعة في تقرير واحد حتمي:

- ما حكم كل مستند الاشتقاقي بترتيب الإدخال (`documents` — صفر انحراف عن `roots(t)`)؟
- ما المفردات الاشتقاقية للمجموعة كلها (`corpus_unique_roots` فوق `total_examined`)؟
- ما المتوسطات ومداها population فوق ذوي الدليل (`mean_unique_roots`/`unique_roots_std` و`mean_hapax_ratio`/`hapax_ratio_std` و`mean_diversity`/`diversity_std`)؟
- أي الجذور تقود المجموعة (`dominant_roots` — جدول `root`/`occurrences`/`documents` بترتيب الحدوث والتعادل المعجمي والسقف `ROOT_REPORT_LIMIT == 10`)؟
- أي المستندات الأغنى اشتقاقاً وأيها الأكثر قالبية (نقطتا الفرز `richest`/`most_repetitive` بقاعدة الفهرس الأسبق)؟
- كيف تتوزع التسميات الثلاث (`label_distribution` — root_rich | moderate | sparse بالترتيب الشديد الثابت)؟
- أي المستندات لا تحمل **أي دليل اشتقاق** (الانقسام الصادق — فارغ أو مسافات فقط أو ستوب-وورد فقط أو أرقام فقط أو لاتيني فقط، وكلها تحت بوابة المحرّك)؟

`corpus_roots(texts)` تحسب الطبقات كلها في استدعاء واحد — أحكام لكل مستند، المفردات الاشتقاقية، المتوسطات، الجذور المهيمنة، نقطتا الفرز، توزيع التسميات، الانقسام الصادق، وقائمة توصيات توجيه حتمية — بلا نماذج ولا شبكة ولا عشوائية.

## 2. البدء السريع

```python
from aranorm import corpus_roots

texts = [
    "يكتب الكاتب كتاباً ويقرأ القارئ قراءة",
    "العلم نور والعمل ثمرة النجاح.",
    "المدرسة نظيفة والحديقة واسعة",
]

report = corpus_roots(texts)             # استدعاء واحد فوق المجموعة كلها
report.texts_count                       # 3
(report.evidenced, report.unevidenced)   # (3, 0)
report.documents[0].label                # 'root_rich'
report.corpus_unique_roots               # 11 — المفردات الاشتقاقية على مستوى المجموعة
report.total_examined                    # 15 — إجمالي كلمات المحتوى المفحوصة
report.mean_diversity                    # 0.9283 — المتوسط فوق المستندات ذات الدليل
report.diversity_std                     # 0.1014 — المدى population فوق المستندات نفسها
report.mean_unique_roots                 # 3.6667
report.unique_roots_std                  # 1.2472
report.mean_hapax_ratio                  # 0.9167
report.hapax_ratio_std                   # 0.1179
report.richest                           # 1 — أعلى مؤشر تنوع (التعادل للفهرس الأسبق)
report.most_repetitive                   # 0 — أدنى مؤشر تنوع (التعادل للفهرس الأسبق)
report.dominant_roots[0]                 # {'root': 'كتب', 'occurrences': 2, 'documents': 1}
report.label_distribution                # {'root_rich': 3}
```

كل قيمة أعلاه نُفِّذت على المحرّك الحقيقي قبل تدوينها هنا.

## 3. قراءة التقرير

- `documents` — حكم `RootDoc` واحد لكل مستند **بترتيب الإدخال**، يحمل حقول `roots(t)` نفسها: `root_count` (كلمات المحتوى المفحوصة)، و`unique_roots`، و`hapax_ratio`، و`top_root` (`{"root": ..., "frequency": ...}` أو `None`)، و`diversity_index`، و`label` — مع مساعد `headline()` (الجذر الأول لعروض CLI) و`to_dict()`.
- `evidenced` / `unevidenced` — الانقسام الصادق (انظر القسم 5).
- `total_examined` — مجموع `root_count` فوق المستندات ذات الدليل.
- `corpus_unique_roots` — عدد الجذور **المتميزة** المستخرجة عبر المستندات ذات الدليل: المفردات الاشتقاقية للمجموعة (جذور لا occurrences).
- `mean_unique_roots` / `unique_roots_std` و`mean_hapax_ratio` / `hapax_ratio_std` و`mean_diversity` / `diversity_std` — متوسطات وانحرافات **population** فوق المستندات **ذات الدليل**؛ غير ذوي الدليل مستبعدون (أصفارهم قيم المحرّك الافتراضية الصفرية لا قياسات). المجموعة غير ذات الدليل كلها تعطي `0.0`.
- `dominant_roots` — الجذور المتميزة المجمّعة عبر المجموعة، كل عنصر `{"root": ..., "occurrences": ..., "documents": ...}` حيث `occurrences` عدد الاستخراجات عبر المجموعة و`documents` عدد المستندات الحاملة للجذر؛ بترتيب الحدوث تنازلياً والتعادل معجمياً والسقف `ROOT_REPORT_LIMIT == 10` (الحجم الكامل للمفردات في `corpus_unique_roots`).
- `label_distribution` — عدّادات التسميات المجمّعة بالترتيب الشديد الثابت (`root_rich` / `moderate` / `sparse`) ومجموعها دائماً `evidenced`؛ والتسميات الغائبة عن المجموعة تُحذف.
- `richest` / `most_repetitive` — فهرسا أعلى/أدنى `diversity_index` بين ذوي الدليل؛ التعادل للفهرس **الأسبق**؛ و`None` حين لا مستند ذا دليل.
- `recommendations` — خطوات تالية حتمية قابلة للتنفيذ.
- `summary()` — حكم سطر واحد؛ و`to_dict()`/`to_json()` للتسلسل.

## 4. عدم الانحراف عن واجهة الجذور

يشغّل محرّك المجموعة **المحلل الافتراضي الدقيق نفسه** خلف `roots()` العلنية، وكل حقل منقول لكل مستند متطابق حقلاً بحقل مع `roots(t).to_dict()`:

```python
from aranorm import corpus_roots, roots

text = "يكتب الكاتب كتاباً ويقرأ القارئ قراءة"
assert roots(text).to_dict()["top_root"] == {"root": "كتب", "frequency": 2}
doc = corpus_roots([text]).documents[0].to_dict()
assert doc["root_count"] == 6 and doc["unique_roots"] == 4
assert doc["hapax_ratio"] == 0.75 and doc["label"] == "root_rich"
```

وجدول `dominant_roots` يعيد تشغيل **خط أنابيب المحرّك نفسه** (النفس regex للكلمات، وقائمة التجاوز نفسها، وحواجز الطول والحرف العربي نفسها، وعرية البوادق و«ال» و`extract_root` الحتمي) عبر عونات المحرّك الخاصة، فلا يمكن للجدول أن يخالف الأحكام الفردية أبداً.

## 5. دلالات التنوع وقواعد التعادل وقاعدة الصدق

**بوابة الدليل أصلية للمحرّك.** يُرجع المحلل قيمته الافتراضية الصفرية عندما يفحص أقل من `ROOT_MIN_WORDS == 3` كلمة محتوى (`ROOT_MIN_WORDS` مربوطة بـ`RootDensityAnalyzer().minimum_words` فتتبع المحرّك). المستند دون البوابة — فارغ أو مسافات فقط أو ستوب-وورد فقط أو أرقام فقط (`"123 456"`) أو لاتيني فقط (`"hello world"`) — مغطى بـ`unevidenced`: أصفاره قيم افتراضية صفرية للمحرّك **ليست قياساً أبداً**.

**مؤشر التنوع.** يمزج المحرّك تغطية الجذور الفريدة (`unique_roots / extractable_words`) مع اتساع الهاباكس (`0.7 * coverage + 0.3 * hapax_ratio`) في `[0, 1]`؛ `root_rich` عند `>= 0.6`، و`sparse` دون بوابة `root_sparse_threshold == 0.3` (مربوطة كـ`REPETITIVE_DIVERSITY_THRESHOLD`)، و`moderate` بينهما.

**قاعدة التعادل.** يمسح الفرز المستندات بترتيب الإدخال ولا يستبدل الأفضل الجاري إلا على قيمة **أفضل شدة** — فالتنوع المتساوي يُبقي **الفهرس الأسبق** لكل من `richest` و`most_repetitive`.

**التوصيات** (كلها حتمية):

- لا مستندات ذات دليل → تحقق فردياً بـ`roots()`؛
- بعض المستندات غير ذات الدليل → راجعها فردياً بـ`roots()`؛
- المستند الأغنى يُسمى دائماً (في المجموعات متعددة المستندات) — نقطة البداية للاتساع الأدبي؛
- المستند الأكثر قالبية **دون** `REPETITIVE_DIVERSITY_THRESHOLD` (0.3) يوجَّه إلى فحص قالبية لعائلته الاشتقاقية المتكررة؛
- جذر يحمل **مرتين+** عبر المجموعة يوجَّه إلى فحص العائلة الاشتقاقية («مقصودة أم عادة صياغة؟»)؛
- مجموعة غنية اشتقاقاً (`mean_diversity >= 0.6`) تأخذ إشارة جاهزية للنشر.

## 6. corpus_roots() مقابل roots() مقابل corpus_keywords() مقابل cluster()

| السطح | السؤال | النطاق |
| --- | --- | --- |
| `roots(text)` | كثافة الاشتقاق في مستند واحد | نص مفرد |
| `corpus_roots(texts)` | أي المستندات غنية الجذور، والمفردات الاشتقاقية للمجموعة، وتوجيه القالبية | مجموعة |
| `corpus_keywords(texts)` | أي **الكلمات** السائدة (صيغ سطحية) | مجموعة |
| `cluster(texts)` | أي المستندات تتجمع بمفردات مشتركة | مجموعة |

تقيس `corpus_roots()` **الملمس الاشتقاقي** (جذور لا كلمات سطحية): مستندان قد لا يتشاركا كلمة مفتاحية سائدة ومع ذلك كلاهما يميل إلى العائلة الجذرية نفسها — وهذا بالضبط ما يظهره جدول `dominant_roots`.

## 7. التحقق والمدخلات الفارغة

```python
from aranorm import corpus_roots
from aranorm.exceptions import InvalidTextError

corpus_roots("العلم نور")        # InvalidTextError — النص المفرد مرفوض (مرّر [نص])
corpus_roots(["نص", 42])         # InvalidTextError: document at index 1 is int, expected str
corpus_roots([])                 # صالح: تقرير فارغ وsummary() == "Empty corpus."
corpus_roots(t for t in texts)   # المولدات وأسطر الملفات مقبولة
```

عقد التحقق مطابق لـ`batch()` و`dedupe()` و`search()` و`cluster()` و`corpus_topics()` و`timeline()` و`corpus_sentiment()` و`corpus_emotions()` و`corpus_entities()` و`corpus_readability()` و`corpus_dialects()` و`corpus_style()` و`corpus_keywords()` و`corpus_complexity()` و`corpus_quality()` و`corpus_summarize()` و`corpus_spelling()` و`corpus_fillers()` و`corpus_loanwords()` و`corpus_idioms()`.

## 8. تسلسل JSON

`to_dict()` يعيد قاموساً قابلاً للتسلسل؛ و`to_json()` يسلسل بـ`ensure_ascii=False, indent=2` (العربية تبقى مقروءة). المجموعة نفسها تنتج JSON **مطابقاً بايت-بايت** في كل العمليات (مُتحقَّق عبر ثلاث قيم `PYTHONHASHSEED`) — المستندات تحفظ ترتيب الإدخال وكل ترتيب يحمل قاعدة تعادل صريحة.

```python
from aranorm import corpus_roots

texts = [
    "يكتب الكاتب كتاباً ويقرأ القارئ قراءة",
    "العلم نور والعمل ثمرة النجاح.",
    "المدرسة نظيفة والحديقة واسعة",
]
payload = corpus_roots(texts).to_dict()
payload["texts_count"]          # 3
payload["evidenced"]            # 3
payload["corpus_unique_roots"]  # 11
payload["documents"][0]         # {'index': 0, 'root_count': 6, 'unique_roots': 4,
                                #  'hapax_ratio': 0.75, 'top_root': {'root': 'كتب', 'frequency': 2},
                                #  'diversity_index': 0.785, 'label': 'root_rich'}
payload["dominant_roots"][:3]   # [{'root': 'كتب', 'occurrences': 2, 'documents': 1},
                                #  {'root': 'ابا', 'occurrences': 1, 'documents': 1},
                                #  {'root': 'اسع', 'occurrences': 1, 'documents': 1}]
```

## 9. جلسة CLI

```console
$ cat texts.txt
يكتب الكاتب كتاباً ويقرأ القارئ قراءة
العلم نور والعمل ثمرة النجاح.
المدرسة نظيفة والحديقة واسعة

$ aranorm rootsreport -f texts.txt
Documents        : 3
Derivation texture: 11 distinct root(s) over 15 examined token(s) — mean diversity 0.9283
Mean per document : unique roots 3.6667 (spread 1.2472) / hapax 0.9167 (spread 0.1179)
Triage entry      : richest #1 / most repetitive #0
Dominant roots    : كتب x2, ابا x1, اسع x1, ثمر x1, جاح x1, درس x1, علم x1, عمل x1
Labels            : root_rich=3
Evidenced         : 3 + 0 without root-derivation evidence
Documents        :
  #0 — 4 unique root(s) over 6 examined token(s), diversity 0.7850, root_rich: كتب
  #1 — 5 unique root(s) over 5 examined token(s), diversity 1.0000, root_rich: علم
  #2 — 2 unique root(s) over 4 examined token(s), diversity 1.0000, root_rich: درس
Recommendations  :
  - Document at index 1 is the most root-rich (diversity 1.00) — the corpus' literary breadth lives there; its top root is the entry point.
  - Root "كتب" drives 2 occurrence(s) across 1 document(s) — inspect whether the derivational family is intended or a phrasing habit.
  - The corpus leans root-rich (mean diversity 0.9283) — treat the derivation texture as publication-grade; keep the per-document verdicts for audit.
Summary          : Roots: 3 text(s) — 3 with root-derivation evidence + 0 without; 11 distinct roots; mean diversity 0.9283; richest at index 1.

$ aranorm rootsreport -f texts.txt --json   # حمولة RootCorpusReport.to_dict() الكاملة + صدى "texts"
```

يمر أمر CLI عبر سطح النداء الواحد `corpus_roots()` — صفر انحراف؛ والأسطر الفارغة تُتخطى.

## 10. وصفات

**فرز أدبي مقابل قولبي عند استقبال تحريري** — شغّل `corpus_roots()` أولاً: فهرس `richest` هو حيث يسكن الاتساع الأدبي؛ وأي مستند دون بوابة التنوع 0.3 يُعلَّم لفحص قالبية قبل النشر.

**تدقيق العائلة الاشتقاقية** — `dominant_roots[0]` بـ`occurrences >= 2` يسمي العائلة الجذرية القائدة للمجموعة؛ اسحب اشتقاقاتها (كتب → كتاب/كاتب/مكتبة/كتابة) وقرر هل التكرار تشديد مقصود أم عادة صياغة.

**بوابة ما قبل النشر** — اجمعها مع حزمة المجموعات: `corpus_roots()` للملمس و`corpus_quality()` للنظافة و`corpus_spelling()` للإملاء — مجموعة غنية الجذور نظيفة سليمة الإملاء جاهزة للنشر من الطرف للطرف.

**تقاطع مع الكلمات المفتاحية** — `corpus_keywords()` تسمي المصطلحات السطحية؛ و`corpus_roots()` تسمي العائلات الاشتقاقية خلفها؛ وقراءة كلتيهما تجيب «هل المجموعة متنوعة معجمياً فعلاً أم على السطح فقط؟»

## 11. ملاحظات لوكلاء الذكاء الاصطناعي

- استدعاء واحد: `corpus_roots(texts)` حيث `texts` أي مكرر من `str` (قائمة أو مولد أو أسطر ملف). النص المفرد يرفع `InvalidTextError` — مرّر `[نص]`.
- صفر انحراف مع `roots()`: كل حقل منقول لكل مستند متطابق مع `roots(t).to_dict()`.
- المجموعة الفارغة صالحة: `texts_count == 0` و`richest is None` و`summary() == "Empty corpus."`.
- المستندات في `unevidenced` هي **بلا دليل اشتقاق** — فارغة/مسافات/ستوب-وورد/أرقام/لاتيني دون بوابة المحرّك — ليست قياساً أبداً.
- متوسطات `mean_*` تُحسب فوق المستندات **ذات الدليل**؛ مدى population؛ مقرّبة لأربعة منازل.
- `dominant_roots` بسقف 10 عنصراً؛ والحجم الحقيقي للمفردات في `corpus_unique_roots`.
- قاعدة تعادل الفرز: الفهرس الأسبق في الإدخال يفوز.
- حتمية: JSON مطابق بايت-بايت لكل مجموعة في كل عملية؛ لا نماذج ولا شبكة ولا عشوائية.
- CLI: `aranorm rootsreport -f FILE [--json]` — السطح نفسه بصفر انحراف.
- بيان القدرات المقروء آلياً: `aranorm capabilities --json` يحمل قسماً مخصصاً `corpus_roots` (المحرّكات، الافتراضيات، الطريقة، حقول المستند، التجميعات).

## 12. أسئلة شائعة

**س: ما الفرق عن `roots()`؟**
`roots(text)` تصف مستنداً واحداً. `corpus_roots(texts)` تشغّل المحرّك نفسه فوق المجموعة كلها وتضيف ما لا يحمله تقرير مفرد: المفردات الاشتقاقية على مستوى المجموعة، عائلة المتوسط/المدى، الجذور المهيمنة بترتيب الحدوث، توزيع التسميات المجمّع، فرز الأغنى/الأكثر قالبية، وتوصيات حتمية.

**س: لماذا مستندي القصير «بلا دليل»؟**
بوابة المحرّك هي `ROOT_MIN_WORDS == 3` كلمة محتوى مفحوصة — البوابة نفسها التي تطبقها الواجهة المفردة قبل إصدار أي حكم. دونها يُرجع المحرّك قيمته الافتراضية الصفرية، ويسجّل تقرير المجموعة ذلك بصدق كـ*بلا دليل اشتقاق* بدل تقديم قيمة افتراضية كأنها قياس.

**س: لماذا يتوقف `dominant_roots` عند 10 عناصر؟**
`ROOT_REPORT_LIMIT == 10` يبقي مخرجات CLI/JSON مركزة على القادة المرتبين؛ والحجم الكامل للمفردات هو `corpus_unique_roots` (يعد الجذور لا الحدوثات).

**س: مستندان بنفس قيمة التنوع — من يفوز بالفرز؟**
الفهرس الأسبق في الإدخال (المسح لا يستبدل إلا على قيمة أفضل شدة).

**س: هل يحتاج نماذج أو شبكة؟**
لا — قائم على القواعد وحتمي بالكامل، مثل كل محللات AraNorm.
