# الضمائر المتصلة للمجموعة النصية في استدعاء واحد — `corpus_pronouns()`

> **منذ 1.70.0.** استدعاء واحد يجيب عن سؤال الصوت الذي يطرحه كل محرر وكل مكتب أسلوب وكل محلل سردي عن أي مجموعة عربية واردة: **أي المستندات يحمل ملمساً ضمائرياً وكم يحمل، وأيها يُقرأ خالياً من الضمائر، وأي الأدوار النحوية وأي الصيغ المتصلة يهيمن على صوت المجموعة، وأين تبدأ مراجعة الصوت والجمهور؟**

يعيد السطح استخدام محرّك التقطيع الصرفي الحتمي نفسه الذي عرّفته واجهة الضمائر دائماً — `analyze_pronouns` بإشاراته الموفَّقة بالإزاحات وإحصاءاته الدلالية ووسوم كثافته — بلا **انحراف (zero drift)**: الأحكام لكل مستند داخل التقرير متطابقة حقلاً بحقل مع `pronouns(t)` (السطح المفرد يحمل نصاً معاداً، لذا يحمل تقرير المجموعة حقول القياس فقط: الإشارات الموفَّقة بالإزاحات `text[mention.start:mention.end] == mention.text`، وعدّ الضمائر `pronoun_count`، والعدّادات `token_count`، والنسبة `pronoun_ratio`، ووسم المحرّك `label`، وأدوار `by_role` لكل مستند). وجدول التفكيك الكامل لكل كلمة يبقى على السطح المفرد (`pronouns(t).tokens`) — تقرير المجموعة يحمل الدليل على مستوى الإشارات الذي تحتاجه قرارات المجموعة. وفوق هذا الدليل يضيف السطح تجميعات المجموعة التي لم تحسبها الواجهة المفردة قط في تقرير واحد: الإجمالي المجموعاتي `total_pronouns` فوق `docs_with_pronouns`، ومتوسط النسبة `mean_pronoun_ratio` مع مداه population فوق ذوي الدليل، والكثافة المجموعاتية المرجّحة بالطول `corpus_pronoun_density` فوق `total_words`، والتوزيع المجمّع `role_distribution` بترتيب العدّ تنازلياً والتعادل المعجمي، وجدول الصيغ المهيمنة `dominant_pronouns` بترتيب الحدوث على مستوى المجموعة، ونقطتا الفرز الأكثر غنى بالضمائر / الأقل غنى بقاعدة الفهرس الأسبق، وعدّ المستندات الغنية بالضمائر على وسم المحرّك، والانقسام الصادق بين ذوي الدليل وغير ذويه — البوابة أصلية للمحرّك: يعطي المحرّك قيمه الصفرية الافتراضية للمستندات الفارغة (الفارغة أو المسافات فقط)، فتُغطّى بـ`unevidenced` بينما كل مستند غير فارغ **يُقاس** فعلاً — وصفر `pronoun_count` قراءة صفرية حقيقية (مستند خالٍ من الضمائر) لا قيمة افتراضية — وتوصيات توجيه حتمية.

كل شيء **قواعدي وحتمي بالكامل**: لا نماذج، لا شبكة، لا عشوائية. المستندات تحفظ ترتيب الإدخال والمجموعة نفسها تنتج JSON متطابقاً بايت-ببايت في كل عملية.

عقد التحقق: `str` مفردة مرفوضة (مرّر قائمة بعنصر واحد) والعناصر غير النصية ترفع `InvalidTextError` — مطابق لعقود `batch()` و`dedupe()` و`search()` و`cluster()` و`corpus_topics()` و`timeline()` و`corpus_sentiment()` و`corpus_emotions()` و`corpus_entities()` و`corpus_readability()` و`corpus_dialects()` و`corpus_style()` و`corpus_keywords()` و`corpus_complexity()` و`corpus_quality()` و`corpus_summarize()` و`corpus_spelling()` و`corpus_fillers()` و`corpus_loanwords()` و`corpus_roots()` و`corpus_idioms()` و`corpus_dates()` و`corpus_figurative()` و`corpus_numbers()`. المجموعة الفارغة صالحة وتعيد تقريراً فارغاً (`texts_count == 0` و`most_pronoun_rich is None` و`summary() == "Empty corpus."`).

## المحتويات

- [1. لماذا سطح ضمائر للمجموعة](#1-لماذا-سطح-ضمائر-للمجموعة)
- [2. البدء السريع](#2-البدء-السريع)
- [3. قراءة التقرير](#3-قراءة-التقرير)
- [4. عدم الانحراف عن واجهة الضمائر](#4-عدم-الانحراف-عن-واجهة-الضمائر)
- [5. الأدوار والصيغ وقاعدة الصدق](#5-الأدوار-والصيغ-وقاعدة-الصدق)
- [6. عائلة وسم المحرّك](#6-عائلة-وسم-المحرّك)
- [7. corpus_pronouns() مقابل pronouns() مقابل corpus_numbers() مقابل corpus_style()](#7-corpus_pronouns-مقابل-pronouns-مقابل-corpus_numbers-مقابل-corpus_style)
- [8. التحقق والمدخلات الفارغة](#8-التحقق-والمدخلات-الفارغة)
- [9. تسلسل JSON](#9-تسلسل-json)
- [10. جلسة CLI](#10-جلسة-cli)
- [11. وصفات](#11-وصفات)
- [12. ملاحظات لوكلاء الذكاء الاصطناعي](#12-ملاحظات-لوكلاء-الذكاء-الاصطناعي)
- [13. أسئلة شائعة](#13-أسئلة-شائعة)

## 1. لماذا سطح ضمائر للمجموعة

أداة الإشارات الملموسة (`pronouns()` / `analyze_pronouns()`) تجيب عن سؤال واحد لكل **نص مفرد**: *ما الضمائر المتصلة في هذا النص؟* — تقرير حتمي بالإشارات الموفَّقة بالإزاحات والتفكيك الصرفي لكل كلمة وإحصاءات الأدوار ووسم الكثافة. وهي لم تحسب قط شيئاً عن **المجموعة**. ومع ذلك يحتاج كل محرر وكل مكتب أسلوب وكل محلل سردي الجواب على مستوى المجموعة في تقرير واحد حتمي:

- ما حكم كل مستند الضميري بترتيب الإدخال (`documents` — صفر انحراف عن `pronouns(t)`)؟
- ما الحمل الضميري للمجموعة كلها (`total_pronouns` فوق `docs_with_pronouns`)؟
- ما الكثافة المرجّحة بالطول (`corpus_pronoun_density` — إجمالي الضمائر فوق إجمالي الكلمات)؟
- ما مزيج الأدوار (`role_distribution` — مفرد غائب، جمع غائبين، متكلمين، مخاطبين… بترتيب العدّ تنازلياً والتعادل المعجمي)؟
- أي الصيغ المتصلة تهيمن (`dominant_pronouns` — جدول `pronoun`/`occurrences` للصيغ `ه` و`ها` و`هم` و`نا`… بترتيب الحدوث والسقف `PRONOUNS_REPORT_LIMIT == 10`)؟
- أي المستندات الأكثر غنى بالضمائر وأيها الأقل (نقطتا الفرز `most_pronoun_rich`/`least_pronoun_rich` بقاعدة الفهرس الأسبق)؟
- كم مستنداً يقرأ غنياً بالضمائر على وسم المحرّك نفسه (`pronoun_rich_docs` — النسبة ≥ 0.15)؟
- أي المستندات لا تحمل **أي دليل ضميري** (الانقسام الصادق — فارغ أو مسافات فقط، وكلها تحت بوابة المحرّك)؟

`corpus_pronouns(texts)` تحسب الطبقات كلها في استدعاء واحد — أحكام لكل مستند، الحمل الضميري، المزيج، الصيغ المهيمنة، الكثافة، نقطتا الفرز، عدّ الغني، الانقسام الصادق، وقائمة توصيات توجيه حتمية — بلا نماذج ولا شبكة ولا عشوائية.

## 2. البدء السريع

```python
from aranorm import corpus_pronouns

texts = [
    "كتب الطالب مقالته وذكر كتابهم.",
    "العلم نور والعمل ثمرة النجاح.",
    "قالت المعلمة لطلابها إن عملهم ممتاز.",
]

report = corpus_pronouns(texts)              # استدعاء واحد على المجموعة كلها
report.texts_count                           # 3
(report.evidenced, report.unevidenced)       # (3, 0)
report.total_pronouns                        # 4 ضمائر متصلة على المجموعة
report.docs_with_pronouns                    # 2 مستندان يحملانها
report.mean_pronoun_ratio                    # 0.2444 — المتوسط فوق ذوي الدليل
report.pronoun_ratio_std                     # 0.175 — المدى population فوقهم
report.total_words                           # 16 — الكلمات العربية فوق المستندات الموثقة
report.corpus_pronoun_density                # 0.25 — 4 ضمائر / 16 كلمة
report.role_distribution                     # {'ضمير الغائبين الجمع المتصل': 2, 'ضمير الغائب المفرد المتصل': 1, 'ضمير الغائبة المفردة المتصل': 1}
report.dominant_pronouns                     # [{'pronoun': 'هم', 'occurrences': 2}, {'pronoun': 'ه', 'occurrences': 1}, {'pronoun': 'ها', 'occurrences': 1}]
report.most_pronoun_rich                     # 0 — الأعلى عدّاً (التعادل للفهرس الأسبق)
report.least_pronoun_rich                    # 1 — الأقل عدّاً (التعادل للفهرس الأسبق)
report.pronoun_rich_docs                     # 2 — المستندات الغنية على وسم المحرّك
report.documents[0].pronoun_count            # 2
report.documents[0].headline()               # 'مقالته'
report.documents[1].carries_pronouns()       # False — المثل مقاس فعلاً، صفر حقيقي
```

كل قيمة أعلاه نُفِّذت على المحرّك الحقيقي قبل كتابتها هنا.

## 3. قراءة التقرير

- `documents` — حكم `PronounDoc` واحد لكل مستند إدخال **بترتيب الإدخال**، يحمل سطح قياس `pronouns(t)` نفسه: `mentions` (الإشارات الموفَّقة بالإزاحات — `text` و`pronoun` و`role` و`stem` و`prefixes` و`suffixes` و`start` و`end`)، و`pronoun_count`، و`token_count`، و`pronoun_ratio`، ووسم الكثافة `label` من المحرّك نفسه، وأدوار `by_role` لكل مستند، مع مساعد `headline()` (أول صيغة إشارة لسرد CLI)، و`carries_pronouns()` (صحيح إذا يحمل المستند ضميراً متصلاً واحداً على الأقل)، و`pronoun_rich()` (صحيح إذا يقرأ الوسم `"pronoun-rich"`) و`to_dict()`.
- `evidenced` / `unevidenced` — الانقسام الصادق (انظر القسم 5).
- `total_pronouns` — مجموع `pronoun_count` فوق المستندات الموثقة.
- `docs_with_pronouns` — المستندات الموثقة الحاملة لضمير متصل واحد على الأقل.
- `mean_pronoun_ratio` / `pronoun_ratio_std` — المتوسط والانحراف **population** لنسب المستندات **الموثقة**؛ غير الموثقة مستثناة (أصفارها قيم فارغ-الإدخال الافتراضية لا قياسات). مجموعة كلها غير موثقة تعطي `0.0`.
- `total_words` — مجموع `token_count` فوق المستندات الموثقة.
- `corpus_pronoun_density` — `total_pronouns / total_words`؛ الوجه المرجّح بالطول لنسبة كل مستند.
- `role_distribution` — عدّ الأدوار المجمّع (مفردات المحرّك النحوية، مثل `ضمير الغائبين الجمع المتصل`) فوق المستندات الموثقة، بترتيب العدّ تنازلياً والتعادل المعجمي؛ الأصفار مسقطة؛ فارغ إن لم يحمل مستند ضميراً.
- `dominant_pronouns` — **الصيغ المتصلة** المميزة (لواحق المحرّك: `ه` و`ها` و`هم` و`نا` و`ك`…) مجمّعة على المجموعة، كل مدخل `{"pronoun": ..., "occurrences": ...}`، بترتيب الحدوث تنازلياً والتعادل للصيغة المعجمية الأسبق، بسقف `PRONOUNS_REPORT_LIMIT == 10`.
- `most_pronoun_rich` / `least_pronoun_rich` — فهرسا الأعلى والأقل `pronoun_count` بين الموثقين؛ التعادل للفهرس **الأسبق**؛ `None` إن لم يحمل مستند دليلاً.
- `pronoun_rich_docs` — عدد المستندات الموثقة التي يقرأ وسم محرّكها `"pronoun-rich"` (النسبة ≥ 0.15).
- `recommendations` — خطوات توجيه حتمية قابلة للتنفيذ (كل قاعدة تشتغل بترتيب ثابت فتستقر القائمة بين التشغيلات).

## 4. عدم الانحراف عن واجهة الضمائر

محرّك المجموعة يشغّل المحرّك **الذي خلف** `pronouns()` تماماً — لا تنفيذ ثانٍ ولا إعادة ضبط. الأحكام لكل مستند متطابقة حقلاً بحقل:

```python
from aranorm import corpus_pronouns, pronouns

texts = ["كتب الطالب مقالته وذكر كتابهم.", "قالت المعلمة لطلابها إن عملهم ممتاز."]
report = corpus_pronouns(texts)

doc = report.documents[0]
single = pronouns(texts[0])
doc.pronoun_count == single.pronoun_count            # True
doc.token_count == single.token_count                # True
doc.pronoun_ratio == single.pronoun_ratio            # True
doc.label == single.label                            # True — وسم المحرّك نفسه
doc.by_role == single.by_role                        # True
for carried, engine_mention in zip(doc.mentions, single.attached_pronouns):
    carried.text == engine_mention.text              # True — الصيغة نفسها
    carried.pronoun == engine_mention.pronoun        # True — الضمير المتصل نفسه
    carried.start == engine_mention.start            # True — المواضع نفسها
    carried.end == engine_mention.end                # True
```

الفرق المقصود الوحيد: `PronounTextResult` يعيد نص الإدخال (`result.text`)، لذا يحمل تقرير المجموعة **حقول القياس** فقط — المستندات تُعرَّف بـ`index` في قائمة الإدخال التي بحوزتك أصلاً.

## 5. الأدوار والصيغ وقاعدة الصدق

بوابة الدليل **أصلية للمحرّك**: يعطي محرّك التقطيع قيمه الصفرية الافتراضية للمستندات الفارغة (الفارغة أو المسافات فقط — `pronoun_count == 0` و`token_count == 0` و`ratio == 0.0` و`label == "sparse"`)، فتُغطّى بـ`unevidenced`، بينما كل مستند غير فارغ **يُقاس** فعلاً — وصفر `pronoun_count` قراءة صفرية حقيقية (مستند خالٍ من الضمائر) لا قيمة افتراضية:

```python
report = corpus_pronouns(["كتب الطالب مقالته.", "العلم نور.", "   "])
(report.evidenced, report.unevidenced)   # (2, 1)
report.documents[1].pronoun_count        # 0 — قراءة صفرية حقيقية، مقاسة
report.documents[2].label                # 'sparse' — قيم الفارغ الافتراضية
report.most_pronoun_rich                 # 0
```

الأدوار تأتي من مفردات المحرّك النحوية (السلاسل نفسها التي يحملها `pronouns(t).by_role`). و`role_distribution` يرتبها العدّ تنازلياً بالتعادل المعجمي — حتمي بين العمليات. و`dominant_pronouns` يرتب **الصيغ** المتصلة بحدوثها على المجموعة بالقاعدة نفسها، بسقف 10 مداخل.

نقطتا الفرز تتبعان قاعدة الفهرس الأسبق: مستندان بعدد متطابق يحلان إلى الأسبق في `most_pronoun_rich` و`least_pronoun_rich` معاً.

## 6. عائلة وسم المحرّك

الوسم يخاطب كل مستند غير فارغ بعتبات كثافة المحرّك نفسها — الوسوم نفسها التي يحملها `pronouns(t).label`:

| الوسم | القاعدة | القراءة |
| --- | --- | --- |
| `"pronoun-rich"` | `ratio >= 0.15` | صوت ثقيل الضمائر |
| `"moderate"` | `0.05 <= ratio < 0.15` | صوت مختلط |
| `"sparse"` | `ratio < 0.05` (أو فارغ) | نثر خالٍ من الضمائر |

يُظهره تقرير المجموعة أصالة عبر `pronoun_rich_docs` (عدّ الموثقين عند `"pronoun-rich"`) ومساعد `pronoun_rich()` على كل `PronounDoc`، فتوجّه مراجعة الصوت والجمهور مباشرة إلى المستندات الثقيلة بلا إعادة حساب عتبات.

## 7. corpus_pronouns() مقابل pronouns() مقابل corpus_numbers() مقابل corpus_style()

| السطح | النطاق | السؤال الذي يجيبه في استدعاء واحد |
| --- | --- | --- |
| `pronouns(text)` | مستند واحد | إشارات الضمائر الموفَّقة بالإزاحات وتفكيكها وأدوارها ووسمها **لنص واحد** |
| `corpus_pronouns(texts)` | مجموعة | أي المستندات يحمل ملمساً ضمائرياً، وأي الأدوار والصيغ يهيمن، وأين تبدأ مراجعة الصوت |
| `corpus_numbers(texts)` | مجموعة | أي المستندات مسندة بالأرقام، وأي أنظمة الترقيم تهيمن |
| `corpus_style(texts)` | مجموعة | أي المستندات رسمية وعامية، وأي وسوم الأسلوب تهيمن |

الأربعة قواعدية وحتمية وصفر انحراف عن محرّكاتها المفردة.

## 8. التحقق والمدخلات الفارغة

```python
corpus_pronouns("نص واحد فقط")
# InvalidTextError: corpus_pronouns() expects an iterable of str documents, got a single str

corpus_pronouns(["نص صحيح", 42])
# InvalidTextError: document at index 1 is int, expected str

corpus_pronouns([])          # صالحة — تقرير فارغ
corpus_pronouns([]).texts_count   # 0
corpus_pronouns([]).summary()     # 'Empty corpus.'
```

مطابق لعقود `batch()` و`dedupe()` و`search()` و`cluster()` و`corpus_topics()` و`timeline()` و`corpus_sentiment()` و`corpus_emotions()` و`corpus_entities()` و`corpus_readability()` و`corpus_dialects()` و`corpus_style()` و`corpus_keywords()` و`corpus_complexity()` و`corpus_quality()` و`corpus_summarize()` و`corpus_spelling()` و`corpus_fillers()` و`corpus_loanwords()` و`corpus_roots()` و`corpus_idioms()` و`corpus_dates()` و`corpus_figurative()` و`corpus_numbers()`.

## 9. تسلسل JSON

```python
import json

texts = ["كتب الطالب مقالته وذكر كتابهم.", "العلم نور والعمل ثمرة النجاح.", "قالت المعلمة لطلابها إن عملهم ممتاز."]
payload = json.loads(corpus_pronouns(texts).to_json())
list(payload.keys())
# ['texts_count', 'documents', 'evidenced', 'unevidenced', 'total_pronouns',
#  'docs_with_pronouns', 'mean_pronoun_ratio', 'pronoun_ratio_std', 'total_words',
#  'corpus_pronoun_density', 'role_distribution', 'dominant_pronouns',
#  'most_pronoun_rich', 'least_pronoun_rich', 'pronoun_rich_docs', 'recommendations']
payload["total_pronouns"]          # 4
payload["corpus_pronoun_density"]  # 0.25
```

المجموعة نفسها تنتج **JSON متطابقاً بايت-ببايت** في كل عملية (متحقق منه تحت ثلاث قيم `PYTHONHASHSEED` مختلفة في جناح الاختبارات) — آمن للتخزين المؤقت والمقارنات واختبارات الملفات الذهبية.

## 10. جلسة CLI

```console
$ aranorm pronounsreport -f corpus.txt
Documents        : 3
Pronoun load     : 4 attached pronoun(s) over 2 document(s) — mean ratio 0.2444 (spread 0.1750)
Corpus density   : 0.2500 over 16 word(s)
Triage entry     : most pronoun-rich #0 / least pronoun-rich #1
Dominant forms   : 'هم' (x2), 'ه' (x1), 'ها' (x1)
Roles            : ضمير الغائبين الجمع المتصل=2, ضمير الغائب المفرد المتصل=1, ضمير الغائبة المفردة المتصل=1
Pronoun-rich     : 2 document(s) at ratio >= 0.15
Evidenced        : 3 + 0 without pronoun evidence
Documents        :
  #0 — 2 attached pronoun(s), ratio 0.4000 (pronoun-rich): مقالته
  #1 — 0 attached pronoun(s), ratio 0.0000 (-): -
  #2 — 2 attached pronoun(s), ratio 0.3333 (pronoun-rich): لطلابها
Recommendations  :
  - The corpus leans on 'ضمير الغائبين الجمع المتصل' (2 occurrence(s)) — route the voice / point-of-view audit there first.
  - The attached form 'هم' occurs 2 time(s) across the corpus — if it is a recurring voice marker, decide an editorial policy before re-ingesting.
  - 2 document(s) read pronoun-rich (ratio >= 0.15) — check audience fit and readability before publication.
Summary          : Pronouns: 3 text(s) — 3 with pronoun evidence + 0 without; 4 attached pronoun(s) over 2 document(s); mean ratio 0.2444; most pronoun-rich at index 0.

$ aranorm pronounsreport -f corpus.txt --json | jq .total_pronouns
4
```

حِمل `--json` يحمل التقرير كاملاً مع `texts` المعاد سطراً السطر (غير الفارغة بترتيبها) — عقد الصفر انحراف نفسه.

## 11. وصفات

**تدقيق وسم الصوت في تغذية إخبارية** — اكتشف أي المقالات تميل إلى علامات الغائب الجمع (`هم`) قبل إعادة نشر التغذية:

```python
report = corpus_pronouns(articles)
form = report.dominant_pronouns[0]["pronoun"]
if form == "هم":
    flagged = report.dominant_pronouns[0]["occurrences"]
```

**فرز ملاءمة الجمهور** — وجّه المستندات الغنية بالضمائر إلى تمريرة القراءة أولاً:

```python
heavy = [d.index for d in report.documents if d.pronoun_rich()]
# مثل [0, 2] — الإشارات تحمل الإزاحات للحاشيات
```

**توازن شرائح التدريب** — أبقِ مدى النسب تحت هدف قبل تقسيم مجموعة إلى تدريب/تحقق:

```python
report = corpus_pronouns(docs)
report.pronoun_ratio_std   # مثل 0.175 — حدد عتبة التقسيم من المدى
```

**كشف المتكلمين الجمع** — هيمنة صيغة `نا` تُقرأ صوتاً دعوياً/جماعياً؛ افحص `role_distribution` لوجود `ضمير المتكلمين الجمع المتصل` قبل اقتباس المجموعة كتغطية محايدة.

## 12. ملاحظات لوكلاء الذكاء الاصطناعي

- استورد مرة واحدة: `from aranorm import corpus_pronouns` — تصدير عام في المستوى الأعلى (منذ 1.70.0)، وقابل للاستيراد من `aranorm.analysis` باسم `analyze_corpus_pronouns`.
- المحرّك الذي خلفه هو `PronounsCorpusAnalyzer` (`aranorm.analysis.pronoun_corpus`) فوق `analyze_pronouns` — المحرّك نفسه الذي خلف `pronouns()`.
- الصفر انحراف **عقد مُختبر**: كل حقل محمول يُدعّس مقابل `pronouns(t)` لكل مستند في جناح الاختبارات.
- حتمي: لا نماذج، لا شبكة، لا عشوائية. المجموعة نفسها ← JSON متطابق بايت-ببايت. آمن في خطوط مخبأة واختبارات ذهبية.
- أمر CLI هو `aranorm pronounsreport -f FILE [--json]` (مستند لكل سطر؛ الفارغ مسقط).
- بيان القدرات: `aranorm.capabilities()["corpus_pronouns"]` يحمل القسم الآلي المقروء (الدوال، المحرّكات، الافتراضيات، الطريقة، الأحكام، التجميعات، الحتمية).
- لمستند واحد استخدم `pronouns(text)` — سطح المجموعة لا يحمل جدول التفكيك لكل كلمة بالتصميم؛ انزل للسطح المفرد عند حاجتك إلى `tokens`.

## 13. أسئلة شائعة

**هل يعيد `corpus_pronouns()` نصوصي؟**
لا — `PronounsCorpusReport` لا يحمل نصاً معاداً؛ المستندات تُعرَّف بـ`index` في قائمة الإدخال التي بحوزتك. حِمل `--json` في CLI يعيد `texts` (الأسطر غير الفارغة) ليكون التقرير مكتفياً بذاته.

**لماذا `mean_pronoun_ratio` لا يطابق قسمة الإجماليات؟**
المتوسط فوق المستندات **الموثقة**؛ الفارغ مستثنى (أصفاره قيم فارغ-الإدخال الافتراضية لا قياسات). الوجه المرجّح بالطول هو `corpus_pronoun_density` = `total_pronouns / total_words`.

**هل مفاتيح `role_distribution` إنجليزية؟**
لا — هي سلاسل الأدوار النحوية من المحرّك نفسه (بالعربية)، السلاسل نفسها التي يحملها `pronouns(t).by_role`. والترتيب عدّ تنازلي بالتعادل المعجمي.

**ماذا لو تعادل مستندان في العدّ؟**
نقطتا الفرز تحلان إلى الفهرس الأسبق (حتمي).

**هل يعدّ الضمائر المنفصلة (هو / هي / أنا)؟**
لا — السطح يعدّ **المتصلة** فقط (لواحق الضمائر التي يحلها المحرّك)، وهي ما كانت `pronouns()` تعدينه دائماً. شغّل `pronouns()` لكل مستند إذا احتجت جدول التفكيك أيضاً.
