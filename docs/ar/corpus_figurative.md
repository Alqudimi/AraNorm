# البلاغة والصور البيانية للمجموعة النصية في استدعاء واحد — `corpus_figurative()`

> **منذ 1.68.0.** استدعاء واحد يجيب عن سؤال الملمس البلاغي الذي يطرحه كل مكتب أدبي وكل خط تدقيق أسلوبي وكل بوابة تقييم محتوى عن أي مجموعة عربية واردة: **أي المستندات يميل إلى الصور البلاغية (التشبيه والطباق والترادف والتكرار)، وكم يحمل المجموع من ملمس بلاغي، وأي المستندات يُقرأ مُجرداً وإيحائياً؟**

يعيد السطح استخدام الكاشف القواعدي نفسه الذي عرّفته واجهة البلاغة دائماً — `FigurateAnalyzer` بكشفه للتشبيه والطباق والترادف والتكرار — بلا **انحراف (zero drift)**: الأحكام لكل مستند داخل التقرير متطابقة حقلاً بحقل مع `figurate(t)` / `analyze_figurative(t)` (السطح موجه بالمواضع لا بالنصوص: صدى `traces` يبقى خارجاً — فهو يعيد إذن أوزان الكاشف نفسها — بينما `occurrences` الموفَّقة بالإزاحات تبقى صادقة المصدر). وفوق هذا الدليل يضيف السطح تجميعات المجموعة التي لم تحسبها الواجهة المفردة قط في تقرير واحد: الإجمالي المجموعاتي `total_figures` فوق `docs_with_figures`، ومتوسط `figure_index` مع مداه population فوق ذوي الدليل، والتوزيع المجمّع `figure_distribution` (simile / tibaq / taraduf / takrir) بترتيب العدّ تنازلياً والتعادل المعجمي، والتوزيع المجمّع `label_distribution` بالترتيب الثرائي الثابت (plain / moderate / rich)، ونقطتا الفرز الأكثر بلاغة / الأكثر تجريداً بقاعدة الفهرس الأسبق، والانقسام الصادق بين ذوي الدليل وغير ذويه — البوابة أصلية للمحرّك: يعيد الكاشف قيمته الافتراضية الصفرية للمستندات الفارغة (الفارغة أو المسافات فقط)، فتُغطّى بـ`unevidenced` بينما كل مستند غير فارغ **يُقاس** فعلاً — وصفر `figure_index` قراءة صفرية حقيقية (مستند مُجرد وإيحائي) لا قيمة افتراضية — وتوصيات توجيه حتمية.

كل شيء **قواعدي وحتمي بالكامل**: لا نماذج، لا شبكة، لا عشوائية. المستندات تحفظ ترتيب الإدخال والمجموعة نفسها تنتج JSON متطابقاً بايت-ببايت في كل عملية.

عقد التحقق: `str` مفردة مرفوضة (مرّر قائمة بعنصر واحد) والعناصر غير النصية ترفع `InvalidTextError` — مطابق لعقود `batch()` و`dedupe()` و`search()` و`cluster()` و`corpus_topics()` و`timeline()` و`corpus_sentiment()` و`corpus_emotions()` و`corpus_entities()` و`corpus_readability()` و`corpus_dialects()` و`corpus_style()` و`corpus_keywords()` و`corpus_complexity()` و`corpus_quality()` و`corpus_summarize()` و`corpus_spelling()` و`corpus_fillers()` و`corpus_loanwords()` و`corpus_roots()` و`corpus_idioms()` و`corpus_dates()`. المجموعة الفارغة صالحة وتعيد تقريراً فارغاً (`texts_count == 0` و`most_figurative is None` و`summary() == "Empty corpus."`).

## المحتويات

- [1. لماذا سطح بلاغة للمجموعة](#1-لماذا-سطح-بلاغة-للمجموعة)
- [2. البدء السريع](#2-البدء-السريع)
- [3. قراءة التقرير](#3-قراءة-التقرير)
- [4. عدم الانحراف عن واجهة البلاغة](#4-عدم-الانحراف-عن-واجهة-البلاغة)
- [5. تسميات الثراء وقواعد التعادل وقاعدة الصدق](#5-تسميات-الثراء-وقواعد-التعادل-وقاعدة-الصدق)
- [6. corpus_figurative() مقابل figurate() مقابل corpus_idioms() مقابل corpus_style()](#6-corpus_figurative-مقابل-figurate-مقابل-corpus_idioms-مقابل-corpus_style)
- [7. التحقق والمدخلات الفارغة](#7-التحقق-والمدخلات-الفارغة)
- [8. تسلسل JSON](#8-تسلسل-json)
- [9. جلسة CLI](#9-جلسة-cli)
- [10. وصفات](#10-وصفات)
- [11. ملاحظات لوكلاء الذكاء الاصطناعي](#11-ملاحظات-لوكلاء-الذكاء-الاصطناعي)
- [12. أسئلة شائعة](#12-أسئلة-شائعة)

## 1. لماذا سطح بلاغة للمجموعة

أداة البلاغة (`figurate()` و`analyze_figurative()`) تجيب عن سؤال واحد لكل **نص مفرد**: *ما الصور البلاغية في هذا النص؟* — تقرير حتمي بمؤشر الصور والتسمية (plain / moderate / rich) والوقائع الموفَّقة بالإزاحات لأربع عائلات (التشبيه والطباق والترادف والتكرار). وهي لم تحسب قط شيئاً عن **المجموعة**. ومع ذلك يحتاج كل مكتب أدبي وكل خط تدقيق أسلوبي وكل بوابة تقييم محتوى الجواب على مستوى المجموعة في تقرير واحد حتمي:

- ما حكم كل مستند البلاغي بترتيب الإدخال (`documents` — صفر انحراف عن `figurate(t)`)؟
- ما الحمل البلاغي للمجموعة كلها (`total_figures` فوق `docs_with_figures`)؟
- ما مزيج أنواع الصور (`figure_distribution` — simile | tibaq | taraduf | takrir بترتيب العدّ تنازلياً والتعادل المعجمي)؟
- كيف تتوزع تسميات الثراء (`label_distribution` — plain | moderate | rich بالترتيب الثرائي الثابت)؟
- أي المستندات الأكثر بلاغة وأيها الأكثر تجريداً (نقطتا الفرز `most_figurative`/`most_literal` بقاعدة الفهرس الأسبق)؟
- أي المستندات لا تحمل **أي دليل بلاغي** (الانقسام الصادق — فارغ أو مسافات فقط، وكلها تحت بوابة المحرّك)؟

`corpus_figurative(texts)` تحسب الطبقات كلها في استدعاء واحد — أحكام لكل مستند، الحمل البلاغي، المزيج، توزيع التسميات، نقطتا الفرز، الانقسام الصادق، وقائمة توصيات توجيه حتمية — بلا نماذج ولا شبكة ولا عشوائية.

## 2. البدء السريع

```python
from aranorm import corpus_figurative

texts = [
    "كالسهم ينطلق الصبر عناد البعوض والعلم نور والجهل ظلام",
    "العلم نور والعمل ثمرة النجاح.",
    "البيت منزل واسع وطريق السبل قريب قرب الحديقة.",
    "الكريم كريم كريم، نعم الكريم كريم في كل حال",
]

report = corpus_figurative(texts)        # استدعاء واحد فوق المجموعة كلها
report.texts_count                       # 4
(report.evidenced, report.unevidenced)   # (4, 0)
report.total_figures                     # 4 صور عبر المجموعة
report.docs_with_figures                 # 3 مستندات تحملها
report.mean_figure_index                 # 0.1575 — المتوسط فوق المستندات ذات الدليل
report.figure_index_std                  # 0.1121 — المدى population فوق المستندات نفسها
report.figure_distribution               # {'simile': 1, 'takrir': 1, 'taraduf': 1, 'tibaq': 1}
report.label_distribution                # {'plain': 1, 'moderate': 3} — الترتيب الثرائي الثابت
report.most_figurative                   # 0 — أعلى مؤشر صور (التعادل للفهرس الأسبق)
report.most_literal                      # 1 — أدنى مؤشر صور (التعادل للفهرس الأسبق)
report.documents[0].figure_index         # 0.315
report.documents[0].label                # 'moderate'
report.documents[0].figures              # ['tashbih', 'tibaq']
report.documents[0].occurrences[0].figure    # 'tashbih'
report.documents[0].occurrences[0].start     # 0
report.documents[0].occurrences[0].end       # 30
```

كل قيمة أعلاه نُفِّذت على المحرّك الحقيقي قبل تدوينها هنا.

## 3. قراءة التقرير

- `documents` — حكم `FigurativeDoc` واحد لكل مستند **بترتيب الإدخال**، يحمل حقول قياس `figurate(t)` نفسها: `figure_index`، و`label`، و`figures` (ترتيب الظهور الأول لأنواع الصور)، و`occurrences` (سجلات `FigureOccurrence` الموفَّقة بالإزاحات — `figure` و`words` و`start` و`end`)، و`simile_count`، و`tibaq_count`، و`taraduf_count`، و`takrir_count`، و`takrir_words`، و`word_count` — مع مساعد `headline()` (أول نوع صور مكتشف لعروض CLI)، و`figure_count()` (مجموع العدّادات الأربعة) و`to_dict()`. وصدى `traces` للمحرّك يبقى خارجاً — إنه يعيد إذن أوزان الكاشف نفسها، وهي دائماً ظاهرة في السطح المفرد.
- `evidenced` / `unevidenced` — الانقسام الصادق (انظر القسم 5).
- `total_figures` — مجموع عدّادات الصور لكل مستند (تشبيه + طباق + ترادف + تكرار) فوق المستندات ذات الدليل.
- `docs_with_figures` — المستندات ذات الدليل الحاملة لصورة واحدة على الأقل.
- `mean_figure_index` / `figure_index_std` — متوسط وانحراف **population** فوق المستندات **ذات الدليل**؛ غير ذوي الدليل مستبعدون (أصفارهم قيم المحرّك الافتراضية للمدخلات الفارغة لا قياسات). المجموعة غير ذات الدليل كلها تعطي `0.0`.
- `figure_distribution` — العدّادات المجمّعة لكل نوع صورة (`simile` / `tibaq` / `taraduf` / `takrir`) بترتيب العدّ تنازلياً والتعادل المعجمي؛ فارغة حين لا مستند يحمل صورة.
- `label_distribution` — عدّادات التسميات المجمّعة (`plain` / `moderate` / `rich`) **بالترتيب الثرائي الثابت** ومجموعها دائماً `evidenced`؛ والتسميات الغائبة عن المجموعة تُحذف.
- `most_figurative` / `most_literal` — فهرسا أعلى/أدنى `figure_index` بين ذوي الدليل؛ التعادل للفهرس **الأسبق**؛ و`None` حين لا مستند ذا دليل.
- `recommendations` — خطوات تالية حتمية قابلة للتنفيذ.
- `summary()` — حكم سطر واحد؛ و`to_dict()`/`to_json()` للتسلسل.

## 4. عدم الانحراف عن واجهة البلاغة

يشغّل محرّك المجموعة **الكاشف الافتراضي الدقيق نفسه** خلف `figurate()` العلنية، وكل حقل منقول لكل مستند متطابق حقلاً بحقل مع `figurate(t)`:

```python
from aranorm import corpus_figurative, figurate

text = "كالسهم ينطلق الصبر عناد البعوض والعلم نور والجهل ظلام"
single = figurate(text).to_dict()
doc = corpus_figurative([text]).documents[0].to_dict()
assert doc["figure_index"] == single["figure_index"] == 0.315
assert doc["label"] == single["label"] == "moderate"
assert doc["figures"] == single["figures"] == ["tashbih", "tibaq"]
assert doc["simile_count"] == single["simile_count"] == 1
assert doc["tibaq_count"] == single["tibaq_count"] == 1
assert [o.to_dict() for o in doc["occurrences"]] == [o.to_dict() for o in single["occurrences"]]
```

والوقائع تبقى صادقة المصدر: `text[occ.start:occ.end]` يقع داخل نطاق كلمات الصورة لكل واقعة منقولة.

## 5. تسميات الثراء وقواعد التعادل وقاعدة الصدق

**البوابة أصلية للمحرّك.** يعيد الكاشف قيمته الافتراضية الصفرية للمستندات الفارغة — الفارغة أو المسافات فقط (`""`، `"   "`). المستند الفارغ يُغطّى بـ`unevidenced`: أصفاره قيم المحرّك الافتراضية للمدخلات الفارغة، **ليست قياساً**. وكل مستند غير فارغ **يُقاس** فعلاً — وصفر `figure_index` قراءة صفرية حقيقية (مستند مُجرد وإيحائي).

**أنواع الصور.** يكشف المحرّك أربع عائلات قواعدية: `tashbih` (التشبيه — أنماط `كالسهم`)، و`tibaq` (الطباق — أزواج متضادة مثل `نور`/`ظلام` في جملة واحدة)، و`taraduf` (الترادف — أزواج مرادفات مقننة مثل `بيت`/`منزل` في جملة واحدة)، و`takrir` (التكرار — كلمة محتوى تتكرر 3+ مرات). و`figure_distribution` المجمّع يحمل رموز الأنواع الإنجليزية التي يصدرها المحرّك نفسه.

**تسميات الثراء.** يسمي المحرّك كل مستند `plain` / `moderate` / `rich` من مؤشر الصور الموزون (`rich` عند >= 0.35 و`moderate` عند >= 0.13)؛ و`label_distribution` المجموعي يبلّغ العدّادات بالترتيب الثابت plain → moderate → rich.

**قاعدة التعادل.** مسح الفرز يمشي على المستندات بترتيب الإدخال ولا يستبدل الأفضل إلا بقيمة أفضل تماماً — فتساوي المؤشرات يحفظ **الفهرس الأسبق** لكلا `most_figurative` و`most_literal`.

**التوصيات** (كلها حتمية):

- لا مستندات ذات دليل → تحقق فردياً بـ`figurate()`؛
- بعض المستندات غير ذوية الدليل → راجعها فردياً بـ`figurate()`؛
- مستند يحمل **3+ صور** (`HEAVY_FIGURE_DOC_THRESHOLD`) يوجَّه لمراجعة أسلوبية — اللغة البلاغية الكثيفة إشارة سجل أدبي أو رفيع؛
- يُسمّى نوع الصورة المهيمن على المجموعة — وجّه التدقيق الأسلوبي إلى هناك أولاً؛
- مجموعة **بلا صور** تنال ملاحظة تأكيد («سجل مُجرد وإيحائي مُؤكَّد؛ أبقِ `figurate()` في الخط للاستقبالات القادمة»)؛
- المستندات `rich` تنال مدخلاً للمراجعة الأدبية الشمولية (تبدأ عند `most_figurative`).

## 6. corpus_figurative() مقابل figurate() مقابل corpus_idioms() مقابل corpus_style()

| السطح | السؤال | النطاق |
| --- | --- | --- |
| `figurate(text)` | صور مستند واحد بالإزاحات | نص مفرد |
| `corpus_figurative(texts)` | أي المستندات كثيف الصور، مزيج الأنواع، توزيع الثراء | مجموعة |
| `corpus_idioms(texts)` | أي المستندات يميل إلى التعابير الثابتة | مجموعة |
| `corpus_style(texts)` | أي المستندات يُقرأ رسمياً / غير رسمي | مجموعة |

التعابير ليست صوراً بلاغية: `corpus_idioms()` يدقق التعابير الثابتة (إن شاء الله / على أي حال) — ونطاقات كاشفها هي بالضبط ما يجب أن يتخطاه فحص الإملاء — بينما `corpus_figurative()` يدقق الملمس البلاغي (تشبيه وطباق وترادف وتكرار). تدقيق المجموعة الأدبية يقرأ كليهما: حمل التعابير للسجل، وحمل الصور للرفعة.

## 7. التحقق والمدخلات الفارغة

```python
from aranorm import corpus_figurative
from aranorm.exceptions import InvalidTextError

corpus_figurative("العلم نور")   # InvalidTextError — النص المفرد مرفوض (مرّر [text])
corpus_figurative(["نص", 42])    # InvalidTextError: document at index 1 is int, expected str
corpus_figurative([])            # صالح: تقرير فارغ، summary() == "Empty corpus."
corpus_figurative(t for t in texts)   # المولدات وأسطر الملفات مقبولة
```

عقد التحقق مطابق لـ`batch()` و`dedupe()` و`search()` و`cluster()` و`corpus_topics()` و`timeline()` و`corpus_sentiment()` و`corpus_emotions()` و`corpus_entities()` و`corpus_readability()` و`corpus_dialects()` و`corpus_style()` و`corpus_keywords()` و`corpus_complexity()` و`corpus_quality()` و`corpus_summarize()` و`corpus_spelling()` و`corpus_fillers()` و`corpus_loanwords()` و`corpus_roots()` و`corpus_idioms()` و`corpus_dates()`.

## 8. تسلسل JSON

`to_dict()` تعيد قاموساً قابلاً للتسلسل JSON؛ و`to_json()` تسلسل بـ`ensure_ascii=False, indent=2` (العربية تبقى مقروءة). المجموعة نفسها تنتج JSON **متطابقاً بايت-ببايت** في كل عملية (تم التحقق عبر ثلاث قيم `PYTHONHASHSEED`) — المستندات تحفظ ترتيب الإدخال وكل ترتيب يحمل قاعدة تعادل صريحة.

```python
from aranorm import corpus_figurative

texts = [
    "كالسهم ينطلق الصبر عناد البعوض والعلم نور والجهل ظلام",
    "العلم نور والعمل ثمرة النجاح.",
]
payload = corpus_figurative(texts).to_dict()
payload["texts_count"]            # 2
payload["evidenced"]              # 2
payload["total_figures"]          # 2
payload["figure_distribution"]    # {'simile': 1, 'tibaq': 1}
payload["label_distribution"]     # {'plain': 1, 'moderate': 1}
payload["documents"][0]           # {'index': 0, 'figure_index': 0.315, 'label': 'moderate',
                                  #  'figures': ['tashbih', 'tibaq'], 'occurrences': [...],
                                  #  'simile_count': 1, 'tibaq_count': 1, 'taraduf_count': 0,
                                  #  'takrir_count': 0, 'takrir_words': [], 'word_count': 9}
```

## 9. جلسة CLI

```console
$ cat texts.txt
كالسهم ينطلق الصبر عناد البعوض والعلم نور والجهل ظلام
العلم نور والعمل ثمرة النجاح.
البيت منزل واسع وطريق السبل قريب قرب الحديقة.
الكريم كريم كريم، نعم الكريم كريم في كل حال

$ aranorm figuratereport -f texts.txt
Documents        : 4
Figure load      : 4 figure(s) over 3 document(s) — mean index 0.1575 (spread 0.1121)
Triage entry     : most figurative #0 / most literal #1
Figure types     : simile=1, takrir=1, taraduf=1, tibaq=1
Labels           : plain=1, moderate=3
Evidenced        : 4 + 0 without figure evidence
Documents        :
  #0 — index 0.3150 (moderate), figures: tashbih, tibaq: tashbih
  #1 — index 0.0000 (plain), figures: -: -
  #2 — index 0.1400 (moderate), figures: taraduf: taraduf
  #3 — index 0.1750 (moderate), figures: takrir: takrir
Recommendations  :
  - The corpus leans on simile (1 occurrence(s)) — route the style audit there first.
Summary          : Figurative: 4 text(s) — 4 with figure evidence + 0 without; 4 figure(s) over 3 document(s); mean figure index 0.1575; most figurative at index 0.

$ aranorm figuratereport -f texts.txt --json   # حِمل FigurativeCorpusReport.to_dict() الكامل + صدى "texts"
```

وCLI يمر عبر سطح النداء الواحد `corpus_figurative()` — صفر انحراف؛ والأسطر الفارغة تُتخطى.

## 10. وصفات

**فرز أدبي-إيحائي عبر استقبال ما** — شغّل `corpus_figurative()` أولاً: `most_figurative` هو حيث يسكن السجل الرفيع؛ و`label_distribution` يخبرك بنظرة واحدة هل المجموعة ديوان شعر (كثيف `rich`) أم تغذية إخبارية (كثيف `plain`).

**توجيه التدقيق الأسلوبي** — `figure_distribution` يسمّي عائلة الصور المهيمنة؛ والمجموعة الكثيفة `takrir` مدفوعة بالتكرار (اقرأها مع `corpus_fillers()` — التكرار الناقص يتداخل)، والكثيفة `tashbih` مدفوعة بالتشبيه (اقرأها مع `corpus_idioms()` لطبقة التعابير الثابتة).

**بوابة تقييم المحتوى** — ادمج مع أدوات المجموعة: `corpus_figurative()` للرفعة، و`corpus_style()` للسجل، و`corpus_quality()` للنظافة — مجموعة تُقيَّم ثرائية ورسمية ونظيفة هي جاهزة للنشر من طرف إلى طرف.

**فحص اتساق السجل** — مجموعة توزيع تسمياتها `plain` كله بينما تبلّغ `corpus_idioms()` بحمل تعابير ثقيل هي قالبية لا أدبية: السطحان معاً يفصلان القالبية عن الحرفة البلاغية الحقيقية.

## 11. ملاحظات لوكلاء الذكاء الاصطناعي

- استدعاء واحد: `corpus_figurative(texts)` حيث `texts` أي مكرّر من `str` (قائمة، مولّد، أسطر ملف). `str` مفردة ترفع `InvalidTextError` — مرّر `[text]`.
- صفر انحراف مع `figurate()`: كل حقل منقول لكل مستند متطابق حقلاً بحقل مع `figurate(t)`؛ وصدى `traces` وحده يبقى خارجاً (عقيدة التقرير الموجه بالمواضع).
- المجموعة الفارغة صالحة: `texts_count == 0` و`most_figurative is None` و`summary() == "Empty corpus."`.
- المستندات `unevidenced` هي **بلا دليل بلاغي** — فارغة/مسافات فقط — لا قياسات؛ وصفر `figure_index` على مستند غير فارغ قراءة صفرية حقيقية.
- تجميعات `mean_*` تُحسب فوق المستندات **ذات الدليل**؛ مدايا population؛ مقربة إلى 4 منازل.
- `figure_distribution` بترتيب العدّ تنازلياً والتعادل المعجمي؛ و`label_distribution` يحفظ الترتيب الثابت plain → moderate → rich.
- قاعدة تعادل الفرز: الفهرس الأسبق في الإدخال يفوز.
- حتمي: JSON متطابق بايت-ببايت لكل مجموعة في كل عملية؛ لا نماذج ولا شبكة ولا عشوائية.
- CLI: `aranorm figuratereport -f FILE [--json]` — السطح نفسه، صفر انحراف.
- بيان القدرات القابل للقراءة الآلية: `aranorm capabilities --json` يحمل قسماً مخصصاً `corpus_figurative` (المحرّكات، الافتراضات، المنهج، حقول لكل مستند، التجميعات).

## 12. أسئلة شائعة

**س: ما الفرق عن `figurate()`؟**
`figurate(text)` يصوّر مستنداً واحداً. `corpus_figurative(texts)` يشغّل الكاشف نفسه فوق المجموعة كلها ويضيف ما لا يحمله تقرير مفرد: الحمل البلاغي المجموعاتي، ومزيج أنواع الصور، وتوزيع الثراء، ونقطتا الفرز، وتوصيات حتمية.

**س: لماذا مستندي الفارغ "بلا دليل" ومقالتي العادية "ذات دليل بمؤشر 0.0"؟**
الكاشف يعيد قيمته الافتراضية الصفرية للمستندات الفارغة (الفارغة أو المسافات فقط) — ويعلنها التقرير بصدق *بلا دليل بلاغي* بدل تقديم القيمة الافتراضية للمدخلات الفارغة كقياس. والمستند غير الفارغ **يُقاس** فعلاً: صفر مؤشر صور قراءة صفرية حقيقية (مستند مُجرد وإيحائي).

**س: أين ذهب حقل `traces`؟**
إنه صدى إذن أوزان الكاشف، محذوف عمداً من التقرير المجموعي (التقرير موجه بالمواضع لا بالنصوص). والأوزان تبقى ظاهرة في السطح المفرد `figurate(t).to_dict()["traces"]`.

**س: هل يعني `figure_index` المرتفع كتابةً أفضل؟**
لا — يعني كثافة صور بلاغية أعلى، أي سجلاً أدبياً أو رفيعاً أكثر. تغذية إخبارية *ينبغي* أن تُقرأ مُجردة؛ وديوان شعر *ينبغي* أن يُقرأ ثرياً. السطح يفرز؛ ومكتب التحرير يقرر.

**س: مستندان لهما المؤشر نفسه — من يفوز بالفرز؟**
الفهرس الأسبق في الإدخال (المسح لا يستبدل إلا بقيمة أفضل تماماً).

**س: هل يحتاج نماذج أو وصولاً للشبكة؟**
لا — قواعدي وحتمي بالكامل، مثل كل محللات AraNorm.
