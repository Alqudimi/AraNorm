# الضمير الإيقاعي للمجموعة بنداء واحد — `corpus_rhythm()`

**منذ 1.71.0** · بلا تبعيات · حتمية · صفر انحراف مع `rhythm()` / `analyze_rhythm()`

## المحتويات

- [1. لماذا سطح إيقاع للمجموعة](#1-لماذا-سطح-إيقاع-للمجموعة)
- [2. البدء السريع](#2-البدء-السريع)
- [3. قراءة التقرير](#3-قراءة-التقرير)
- [4. صفر انحراف مع سطح الإيقاع](#4-صفر-انحراف-مع-سطح-الإيقاع)
- [5. قوافي السجع وقاعدة الصدق بلا دليل](#5-قوافي-السجع-وقاعدة-الصدق-بلا-دليل)
- [6. عائلة وسوم المحرّك](#6-عائلة-وسوم-المحرك)
- [7. corpus_rhythm() مقابل rhythm() مقابل corpus_style() مقابل corpus_pronouns()](#7-corpus_rhythm-مقابل-rhythm-مقابل-corpus_style-مقابل-corpus_pronouns)
- [8. التحقق من الصحة والإدخال الفارغ](#8-التحقق-من-الصحة-والإدخال-الفارغ)
- [9. تسلسل JSON](#9-تسلسل-json)
- [10. جلسة CLI](#10-جلسة-cli)
- [11. وصفات](#11-وصفات)
- [12. ملاحظات لوكلاء الذكاء الاصطناعي](#12-ملاحظات-لوكلاء-الذكاء-الاصطناعي)
- [13. أسئلة شائعة](#13-أسئلة-شائعة)

## 1. لماذا سطح إيقاع للمجموعة

أجاب صندوق البلاغة دائماً على سؤال المستند المفرد — `rhythm(text)`
يعيد تقرير الإيقاع الحتمي لـ**نص** عربي واحد (كشف أزواج السجع فوق
الجذور الختامية للشطرين، وتوازن أطوال الجمل المتوازية، وكثافة تكرار
الكلمات المحتوى، ونسبة الأسطر الشعرية، ومؤشر `rhythm_index` المركّب
بوسومه `rhythmic` / `semi_rhythmic` / `flat`). لكن كل محرر ومكتب
أسلوب ومحلل سردي يسأل سؤال **المجموعة**، وكان عليك تركيبه يدوياً حتى
الآن:

> *أي المستندات يحمل ملمساً إيقاعياً (وكم قوي)، وأيها يُقرأ ساكناً، وأي
> قوافي السجع تهيمن على صوت المجموعة، وأين تبدأ مراجعة الإلقاء
> والكاديِنس؟*

يجيب `corpus_rhythm(texts)` في **نداء واحد** فوق محرّك الإيقاع نفسه
الذي خلف `rhythm()` تماماً: أحكام لكل مستند بصفر انحراف، زائد
التجميعات التي لم يحسبها السطح المفرد يوماً كتقرير واحد — الإجمالي
`total_saj_signals` فوق `docs_with_saj`، ومتوسط `rhythm_index` مع
مداه السكاني فوق المستندات ذوي الدليل، والتوزيع المجمّع
`label_distribution` (مفردات وسوم المحرّك نفسها)، وجدول
`dominant_saj_stems` للقوافي المميزة بترتيب الحدوث، ونقطتا فرز
`most_rhythmic` / `least_rhythmic`، وعدّ المستندات الإيقاعية على وسم
المحرّك نفسه، والانقسام الصادق `evidenced` / `unevidenced`، وتوصيات
حتمية.

## 2. البدء السريع

```python
from aranorm import corpus_rhythm

texts = [
    "الفهم نفع، والعلم منفعه.",
    "طلبنا الفهم فنالنا الفهم، وسعينا العطاء فنلنا العطاء.",
    "العلم نور والعمل ثمرة النجاح.",
]

report = corpus_rhythm(texts)              # نداء واحد فوق المجموعة كلها
report.texts_count                         # 3
(report.evidenced, report.unevidenced)     # (3, 0)
report.total_saj_signals                   # 1 زوج سجع في المجموعة كلها
report.docs_with_saj                       # مستند واحد يحمله
report.mean_rhythm_index                   # 0.2 — المتوسط فوق المستندات ذوي الدليل
report.rhythm_index_std                    # 0.1633 — المدى السكاني فوق المستندات نفسها
report.label_distribution                  # {'flat': 1, 'rhythmic': 1, 'semi_rhythmic': 1}
report.dominant_saj_stems                  # [{'stem': 'نفع', 'occurrences': 1}]
report.most_rhythmic                       # 0 — أعلى مؤشر (التعادل للفهرس الأسبق)
report.least_rhythmic                      # 2 — أدنى مؤشر (التعادل للفهرس الأسبق)
report.rhythmic_docs                       # 1 — مستندات إيقاعية على وسم المحرّك
report.documents[0].rhythm_index           # 0.4
report.documents[0].saj_stems              # ['نفع']
report.documents[0].headline()             # 'نفع'
report.documents[1].label                  # 'semi_rhythmic' — مُقاس على تكراره هو
report.documents[2].carries_saj()          # False — المثل مُقاس، وصفر حقيقي
```

كل قيمة أعلاه نُفّذت على المحرّك الحقيقي قبل كتابتها هنا.

## 3. قراءة التقرير

- `documents` — `RhythmDoc` واحد لكل مستند بترتيب **الإدخال**، يحمل
  كل سطح قياس `rhythm(t)` بدقة: `rhythm_index` و`label` و
  `saj_signals` وقائمة الأدلة المختصرة `saj_stems` (قيم
  `shared_stem` للمحرّك بترتيب الكشف) و`parallel_balance`
  و`repetition_density` و`poetic_line_ratio` و`sentence_count`
  و`word_count`، زائد مساعد `headline()` (أول قافية سجع تكشف للأوامر
  النصية)، و`carries_saj()` (صحيح إذا حمل المستند زوج سجع واحد على
  الأقل)، و`is_rhythmic()` (صحيح إذا قرأ وسم المحرّك `"rhythmic"`)،
  و`to_dict()`. جدول أزواج السجع الكامل (نصّا الشطرين مع إزاحتيهما)
  يبقى على السطح المفرد (`rhythm(t).saj_pairs`).
- `evidenced` / `unevidenced` — الانقسام الصادق (انظر القسم 5).
- `total_saj_signals` — مجموع `saj_signals` فوق المستندات ذوي الدليل.
- `docs_with_saj` — المستندات ذوو الدليل الحاملون زوج سجع واحد على
  الأقل.
- `mean_rhythm_index` / `rhythm_index_std` — المتوسط والانحراف
  المعياري **السكاني** لـ`rhythm_index` لكل مستند فوق المستندات **ذوي
  الدليل**؛ المستندات بلا دليل مستبعدة (أصفارها افتراضات إدخال فارغ
  لدى المحرّك، لا قياسات). المجموعة العديمة الدليل كلها تعيد `0.0`.
- `label_distribution` — عدّادات الوسوم المجمّعة (مفردات المحرّك
  `rhythmic` / `semi_rhythmic` / `flat`) فوق ذوي الدليل، مرتبة عدّاً
  تنازلياً بتعادل معجمي؛ المدخلات الصفرية تُحذف؛ فارغة حين لا مستند
  ذا دليل.
- `dominant_saj_stems` — **قوافي السجع** المميزة (جذور الختام التي
  حلّها المحرّك: `نفع`، `نف`، `ال`، ...) مجمّعة فوق المجموعة، كل مدخل
  `{"stem": ..., "occurrences": ...}`، مرتبة تنازلياً بالحدوث وتعادله
  للجذر المعجمي الأسبق، بسقف `RHYTHM_REPORT_LIMIT == 10`.
- `most_rhythmic` / `least_rhythmic` — فهذا المستند ذي أعلى / أدنى
  `rhythm_index` بين ذوي الدليل؛ التعادل للفهرس **الأسبق**؛ `None`
  حين لا مستند ذا دليل.
- `rhythmic_docs` — عدد المستندات ذوي الدليل الذين يقرأ وسمهم
  `"rhythmic"` (`rhythm_index >= RHYTHM_ROUTING_INDEX == 0.35`).
- `recommendations` — خطوات تالية حتمية وقابلة للتنفيذ (كل قاعدة
  تشتغل بترتيب ثابت، فالقائمة مستقرة عبر التشغيلات).

## 4. صفر انحراف مع سطح الإيقاع

يشغّل محرّك المجموعة **محرك الإيقاع نفسه** خلف النداء الواحد
`rhythm()` — بلا تنفيذ ثانٍ وبلا إعادة معايرة. أحكام المستندات
تطابق حقل-بحقل:

```python
from aranorm import corpus_rhythm, rhythm

texts = ["الفهم نفع، والعلم منفعه.", "طلبنا الفهم فنالنا الفهم، وسعينا العطاء فنلنا العطاء."]
report = corpus_rhythm(texts)

doc = report.documents[0]
single = rhythm(texts[0])
doc.rhythm_index == single.rhythm_index              # True
doc.label == single.label                            # True — وسم المحرّك نفسه
doc.saj_signals == single.saj_signals                # True
doc.parallel_balance == single.parallel_balance      # True
doc.repetition_density == single.repetition_density  # True
doc.poetic_line_ratio == single.poetic_line_ratio    # True
doc.sentence_count == single.sentence_count          # True
doc.word_count == single.word_count                  # True
doc.saj_stems == [p.shared_stem for p in single.saj_pairs]  # True — القوافي نفسها
```

الفرق الوحيد المتعمّد: يحمل ناتج المحرّك جدول `saj_pairs` الكامل
(نصّا الشطرين مع الإزاحتين)، فيحمل تقرير المجموعة **حقول القياس**
زائد دليل القوافي المختصر فقط — المستندات تعرّف بـ`index` داخل قائمة
الإدخال التي تحملها أنت، وجدول الأزواج الموفَّق بالإزاحات على بُعد
نداء واحد `rhythm(texts[i])`.

## 5. قوافي السجع وقاعدة الصدق بلا دليل

بوابة الدليل **أصلية-من-المحرّك**: يمرّر محرّك الإيقاع قيمه الصفرية
الافتراضية على المستندات الفارغة (الخالية أو الفضاء-فقط —
`rhythm_index == 0.0` و`label == "flat"`)، فتغطّى في `unevidenced`،
بينما كل مستند غير فارغ **مُقاس** — `rhythm_index` بقيمة `0.0`
قراءة صفرية حقيقية (مستند ساكن)، لا افتراضية. المستند عديم الكلام
(علامات ترقيم فقط) مُقاس كذلك (لا كلمات له، فقراءة صفرية حقيقية على
كل مؤشر):

```python
report = corpus_rhythm(["الفهم نفع، والعلم منفعه.", "العلم نور.", "!!!!", "   "])
(report.evidenced, report.unevidenced)   # (3, 1)
report.documents[1].rhythm_index         # 0.0 — قراءة صفرية حقيقية، مُقاسة
report.documents[2].word_count           # 0 — ترقيم فقط، ومع ذلك مُقاس
report.documents[3].label                # 'flat' — القيم الصفرية الافتراضية للفارغ
report.most_rhythmic                     # 0
```

القوافي تأتي من كشف السجع لدى المحرّك (الجذور الختامية للشطرين
المتقاطعين بالفاصلة بعد نزع اللواحق — نفس قيم `shared_stem` التي
يحملها `rhythm(t).saj_pairs`). يرتّبها `dominant_saj_stems` بحسّ
الحدوث في المجموعة مع قاعدة التعادل المعجمي، بسقف 10 مدخلات.

نقطتا الفرز تتبعان قاعدة الفهرس الأسبق: مستندان بمؤشر إيقاع متطابق
يحلّان إلى الأسبق في `most_rhythmic` و`least_rhythmic` معاً.

## 6. عائلة وسوم المحرّك

وسم المحرّك كل مستند على عتبات مزجه الموزون — نفس الوسوم التي يحملها
`rhythm(t).label`:

| الوسم | القاعدة | القراءة |
| --- | --- | --- |
| `"rhythmic"` | `rhythm_index >= 0.35` | كاديِنس متعمّد — سجع أو توازن أو ترديد أو أسطر شعرية |
| `"semi_rhythmic"` | `0.18 <= index < 0.35` | همس إيقاع |
| `"flat"` | `index < 0.18` (أو فارغ) | نثر بلا ملمس إيقاعي |

يبرز التقرير ذلك أصلياً عبر `rhythmic_docs` (عدّ المستندات ذوي الدليل
على `"rhythmic"`) ومساعد `RhythmDoc.is_rhythmic()` لكل مستند، فتوجه
مراجعة الإلقاء مباشرة إلى المستندات الإيقاعية دون إعادة حساب العتبات.
و`label_distribution` يعطي الخلطة كاملة في قاموس واحد.

## 7. corpus_rhythm() مقابل rhythm() مقابل corpus_style() مقابل corpus_pronouns()

| السطح | النطاق | السؤال الذي يجيبه في نداء واحد |
| --- | --- | --- |
| `rhythm(text)` | مستند واحد | أزواج السجع والتوازن والترديد ونسبة الأسطر والمؤشر والوسم **لنص واحد** |
| `corpus_rhythm(texts)` | مجموعة | أي المستندات إيقاعية، وأي قوافي تهيمن، وأين تبدأ مراجعة الكاديِنس |
| `corpus_style(texts)` | مجموعة | أي المستندات فصحى وعامية، وأي وسوم الأسلوب تهيمن |
| `corpus_pronouns(texts)` | مجموعة | أي المستندات يحمل ملمساً ضمائرياً، وأي الأدوار والصيغ تهيمن |

الأربعة كلها قواعد-فقط، حتمية، وصفر انحراف مع محرّكاتها المفردة.

## 8. التحقق من الصحة والإدخال الفارغ

```python
corpus_rhythm("نص واحد فقط")
# InvalidTextError: corpus_rhythm() expects an iterable of str documents, got a single str

corpus_rhythm(["نص صحيح", 42])
# InvalidTextError: document at index 1 is int, expected str

corpus_rhythm([])          # صالح — تقرير فارغ
corpus_rhythm([]).texts_count   # 0
corpus_rhythm([]).summary()     # 'Empty corpus.'
```

مطابق لـ`batch()` و`dedupe()` و`search()` و`cluster()`
و`corpus_topics()` و`timeline()` و`corpus_sentiment()`
و`corpus_emotions()` و`corpus_entities()` و`corpus_readability()`
و`corpus_dialects()` و`corpus_style()` و`corpus_keywords()`
و`corpus_complexity()` و`corpus_quality()` و`corpus_summarize()`
و`corpus_spelling()` و`corpus_fillers()` و`corpus_loanwords()`
و`corpus_roots()` و`corpus_idioms()` و`corpus_dates()`
و`corpus_figurative()` و`corpus_numbers()` و`corpus_pronouns()`.

## 9. تسلسل JSON

```python
import json

texts = ["الفهم نفع، والعلم منفعه.", "طلبنا الفهم فنالنا الفهم، وسعينا العطاء فنلنا العطاء.", "العلم نور والعمل ثمرة النجاح."]
payload = json.loads(corpus_rhythm(texts).to_json())
list(payload.keys())
# ['texts_count', 'documents', 'evidenced', 'unevidenced', 'total_saj_signals',
#  'docs_with_saj', 'mean_rhythm_index', 'rhythm_index_std', 'label_distribution',
#  'dominant_saj_stems', 'most_rhythmic', 'least_rhythmic', 'rhythmic_docs',
#  'recommendations']
payload["total_saj_signals"]        # 1
payload["mean_rhythm_index"]        # 0.2
payload["label_distribution"]       # {'flat': 1, 'rhythmic': 1, 'semi_rhythmic': 1}
```

المجموعة نفسها تنتج **JSON متطابقاً بايت-ببايت** في كل عملية
(مُتحقق تحت ثلاث قيم مختلفة لـ`PYTHONHASHSEED` في مجموعة الاختبارات)
— آمن للتخزين المؤقت والفرق والاختبارات الذهبية.

## 10. جلسة CLI

```console
$ aranorm rhythmreport -f corpus.txt
Documents        : 3
Saj load         : 1 saj signal(s) over 1 document(s) — mean index 0.2000 (spread 0.1633)
Label mix        : flat=1, rhythmic=1, semi_rhythmic=1
Dominant rhymes  : 'نفع' (x1)
Triage entry     : most rhythmic #0 / least rhythmic #2
Rhythmic         : 1 document(s) at index >= 0.35
Evidenced        : 3 + 0 without rhythm evidence
Documents        :
  #0 — 1 saj signal(s), index 0.4000 (rhythmic): نفع
  #1 — 0 saj signal(s), index 0.2000 (-): -
  #2 — 0 saj signal(s), index 0.0000 (-): -
Recommendations  :
  - Document at index 0 is the most rhythmic (rhythm index 0.4000, 1 saj signal(s)) — route it to the cadence / delivery review first: verify its saj pairs with rhythm().
Summary          : Rhythm: 3 text(s) — 3 with rhythm evidence + 0 without; 1 saj signal(s) over 1 document(s); mean index 0.2000; most rhythmic at index 0.

$ aranorm rhythmreport -f corpus.txt --json | jq .total_saj_signals
1
```

حمولة `--json` تحمل التقرير كاملاً زائد `texts` المعادة (الأسطر
غير الفارغة للملف بترتيبها) — عقد الصفر-انحراف نفسه للسطح البايثوني.

## 11. وصفات

**تدقيق بصمة الكاديِنس فوق مجموعة دعائية** — اعرف أي قافية يرتكز
عليها نص إعلاني قبل إعادة نشره:

```python
report = corpus_rhythm(copies)
if report.dominant_saj_stems:
    rhyme = report.dominant_saj_stems[0]["stem"]
    hits = report.dominant_saj_stems[0]["occurrences"]
```

**فرز ملاءمة الإلقاء** — وجّه المستندات الإيقاعية إلى تمريرة قراءة
بصوت عالٍ أولاً:

```python
rhythmic = [d.index for d in report.documents if d.is_rhythmic()]
# مثلاً [0] — تحقق من إزاحات الأزواج مع rhythm(texts[i])
```

**توازن صوت المجموعة** — أبقِ مدى مؤشر الإيقاع تحت هدف قبل خلط
مستندات في صوت واحد:

```python
report = corpus_rhythm(docs)
report.rhythm_index_std   # مثلاً 0.1633 — قرر عتبة الخلط من المدى
```

**تأكيد خلو المجموعة من السجع** — مجموعة بـ`total_saj_signals == 0`
وكل مستند مُقاس هي مجموعة مؤكدة الخلوّ من السجع؛ أبقِ `rhythm()` في
الخط بدل إعادة لفة مراجعة المكتب.

## 12. ملاحظات لوكلاء الذكاء الاصطناعي

- استورد مرة واحدة: `from aranorm import corpus_rhythm` — تصدير عام
  في المستوى الأعلى (منذ 1.71.0)، وقابل للاستيراد من `aranorm.analysis`
  باسم `analyze_corpus_rhythm`.
- المحرّك خلفه هو `RhythmCorpusAnalyzer`
  (`aranorm.analysis.rhythm_corpus`) فوق
  `analyze_rhythm` — المحرك نفسه خلف `rhythm()`.
- صفر الانحراف **عقد مُختبر**: كل حقل منقول مُطالَق مقابل `rhythm(t)`
  لكل مستند في مجموعة الاختبارات.
- حتمية: بلا نماذج، بلا شبكة، بلا عشوائية. نفس المجموعة → JSON
  متطابق بايت-ببايت. آمن في الخطوط المُخزَّنة والاختبارات الذهبية.
- أمر CLI هو `aranorm rhythmreport -f FILE [--json]` (مستند لكل سطر؛
  الأسطر الفارغة تُتخطى).
- بيان القدرات: `aranorm.capabilities()["corpus_rhythm"]` يحمل القسم
  المقروء آلياً (الدوال، المحرّكات، الافتراضات، الطريقة، القياس لكل
  مستند، التجميعات، الحتمية).
- لمستند واحد استخدم `rhythm(text)` — سطح المجموعة لا يضيف جدول
  أزواج السجع بالتصميم؛ انزل إلى السطح المفرد حين تحتاج نصّي
  الشطرين مع الإزاحات.

## 13. أسئلة شائعة

**هل يعيد `corpus_rhythm()` نصوصي معادة؟**
لا — `RhythmCorpusReport` لا يحمل نصاً معاداً؛ المستندات تعرّف بـ
`index` داخل قائمة الإدخال التي تحملها أنت. حمولة `--json` في CLI
تعيد `texts` (الأسطر غير الفارغة) ليكون التقرير مكتفي الذات.

**لماذا `mean_rhythm_index` ليس ناتج القسمة التي أحسبها؟**
المتوسط فوق المستندات **ذوي الدليل**؛ الفارغة مستبعدة (أصفارها
افتراضات إدخال فارغ، لا قياسات). لا كثافة مرجّحة بالطول هنا بالتصميم:
مؤشر الإيقاع مركّب 0–1 لكل مستند أصلان، فمنظر المجموعة هو المتوسط
ومداه، لا معدل لكل كلمة.

**لماذا لا يحمل التقرير نصوص أزواج السجع؟**
جدول الأزواج (نصّا الشطرين + الإزاحتان) عمل السطح المفرد —
`rhythm(texts[i]).saj_pairs`. تقرير المجموعة يحمل دليل مستوى القافية
(`saj_signals` و`saj_stems`) الذي تحتاجه قرارات المجموعة، فيبقى
الحمولة مختصرة على مجموعات بمئة ألف مستند.

**هل مفاتيح `label_distribution` عربية؟**
لا — هي وسوم المحرّك نفسها (`rhythmic` و`semi_rhythmic` و`flat`)،
نفس السلاسل التي يحملها `rhythm(t).label`. الترتيب عدّ-تنازلي بتعادل
معجمي.

**ماذا لو تعادل مستندان في مؤشر الإيقاع؟**
نقطتا الفرز كلاهما تحلّان إلى الفهرس الأسبق (حتمي).

**هل `rhythm_index` بقيمة 0.0 قياس ناقص؟**
لا — البوابة أصلية-من-المحرّك: المستندات الفارغة (الخالية أو
الفضاء-فقط) هي `unevidenced`؛ وكل مستند غير فارغ **مُقاس**، فالمؤشر
الصفري قراءة صفرية حقيقية (مستند ساكن، أو عديم الكلام — مُقاس، بلا
كلمات لتسجيلها).
