# حشو المجموعة النصية في استدعاء واحد — `corpus_fillers()`

> **منذ 1.65.0.** استدعاء واحد يجيب عن سؤال الحشو الذي يطرحه كل مكتب تحرير وكل خط تحرير وكل بوابة ما قبل النشر عن أي مجموعة واردة: **أي المستندات محشوّة بعبارات الحشو والتكرارات المعيبة، وكم هو حمل الضوضاء على مستوى المجموعة، وأي المستندات يحتاج تمريرة تقليم أولاً؟**

يعيد السطح استخدام المحرّك نفسه الذي عرّفته واجهة الحشو دائماً — `FillerAnalyzer` بمعجمه العربي الذي يتجاوز 40 عبارة حشو ونافذة التكرار المعيب ذات الخمس كلمات — بلا **انحراف (zero drift)**: الأحكام لكل مستند داخل التقرير متطابقة حقلاً بحقل مع `fillers(t).to_dict()` لكل الحقول المنقولة (نتيجة المحرّك لا تحمل نصاً معاداً، فلا يُسقط شيء — والنطاقات تبقى صادقة المصدر: `text[span.start:span.end] == span.text`). وفوق هذا الدليل يضيف السطح تجميعات المجموعة التي لم تحسبها الواجهة المفردة قط في تقرير واحد: معدل الضوضاء على مستوى المجموعة (إجمالي إصابات الحشو + إجمالي التكرارات المعيبة / إجمالي الكلمات فوق المستندات ذات الدليل)، ومتوسطي الكثافتين مع مداهما population، وإجماليات الكلمات والحشو والتكرار، والحشو المهيمن والتكرارات المهيمنة مرتبة بتواتر الحدوث على مستوى المجموعة، وتوزيع التسميات المجمّع بترتيبها الشديد الثابت، ونقطتا الفرز الأكثر حشواً / الأنظف بقاعدة الفهرس الأسبق في التعادل، والانقسام الصادق بين ذوي دليل الحشو وغير ذويه، وتوصيات توجيه حتمية.

## المحتويات

- [1. لماذا سطح حشو للمجموعة](#1-لماذا-سطح-حشو-للمجموعة)
- [2. البدء السريع](#2-البدء-السريع)
- [3. قراءة التقرير](#3-قراءة-التقرير)
- [4. عدم الانحراف عن واجهة الحشو](#4-عدم-الانحراف-عن-واجهة-الحشو)
- [5. دلالات معدل الضوضاء وقواعد التعادل وقاعدة الصدق](#5-دلالات-معدل-الضوضاء-وقواعد-التعادل-وقاعدة-الصدق)
- [6. corpus_fillers() مقابل fillers() مقابل style() مقابل corpus_quality()](#6-corpus_fillers-مقابل-fillers-مقابل-style-مقابل-corpus_quality)
- [7. التحقق والمدخلات الفارغة](#7-التحقق-والمدخلات-الفارغة)
- [8. تسلسل JSON](#8-تسلسل-json)
- [9. جلسة CLI](#9-جلسة-cli)
- [10. وصفات](#10-وصفات)
- [11. ملاحظات لوكلاء الذكاء الاصطناعي](#11-ملاحظات-لوكلاء-الذكاء-الاصطناعي)
- [12. أسئلة شائعة](#12-أسئلة-شائعة)

## 1. لماذا سطح حشو للمجموعة

أداة الحشو (`fillers()` و`analyze_fillers()`) تجيب عن سؤال واحد لكل **نص مفرد**: *أين عبارات الحشو والتكرارات المعيبة في هذا النص وما كثافتهما؟* — التقرير الحتمي القائم على القواعد بالنطاقات القابلة للعنونة بالإزاحة والكثافتين والتسمية. وهي لم تحسب قط شيئاً عن **المجموعة**. ومع ذلك يحتاج كل مكتب تحرير وكل خط تحرير وكل بوابة ما قبل النشر الجواب على مستوى المجموعة في تقرير واحد حتمي:

- ما نطاقات الحشو والتكرار لكل مستند وكثافته وتسميته (الأحكام لكل مستند بترتيب الإدخال)؟
- كم هو حمل الضوضاء على المجموعة كلها (`noise_rate` — إجمالي الحشو + إجمالي التكرار / إجمالي الكلمات)؟
- ما متوسط الكثافتين فوق ذوي الدليل ومداهما population (`mean_filler_density` و`filler_density_std` و`mean_repetition_density` و`repetition_density_std`)؟
- أي المستندات الأكثر حشواً وأيها الأنظف (نقطتا الفرز `most_padded` / `cleanest` بقاعدة الفهرس الأسبق)؟
- ما عبارات الحشو المهيمنة وما الكلمات المتكررة عبر المجموعة (`dominant_fillers` و`dominant_repetitions` بتواتر الحدوث)؟
- كيف تتوزع التسميات الثلاث (`label_distribution` — clean | repetitive | filler_heavy بالترتيب الشديد الثابت)؟
- أي المستندات لا تحمل **أي دليل حشو** (الانقسام الصادق — فراغ أو مسافات فقط أو ترقيم فقط؛ بينما الأرقام واللاتينية **تُقاس** فعلاً)؟

`corpus_fillers(texts)` تحسب الطبقات كلها في استدعاء واحد — أحكام لكل مستند، معدل الضوضاء، المتوسطات، نقطتا الفرز، المهيمنون، توزيع التسميات، الانقسام الصادق، وقائمة توصيات توجيه حتمية — بلا نماذج ولا شبكة ولا عشوائية.

## 2. البدء السريع

```python
from aranorm import corpus_fillers

texts = [
    "في الحقيقة هذا الموضوع في الحقيقة ضعيف.",
    "أعجبني الكتاب كثير كثير.",
    "العلم نور والعمل ثمرة النجاح.",
    "",
    "...",
]

report = corpus_fillers(texts)            # استدعاء واحد فوق المجموعة كلها
report.texts_count                        # 5
(report.evidenced, report.unevidenced)    # (3, 2)
report.documents[0].label                 # 'filler_heavy'
report.noise_rate                         # 0.1875 — (2 حشو + 1 تكرار) / 16 كلمة فوق ذوي الدليل
report.mean_filler_density                # 0.0952 — المتوسط فوق المستندات ذات الدليل فقط
report.filler_density_std                 # 0.1347 — المدى population فوق المستندات نفسها
report.mean_repetition_density            # 0.0833
report.repetition_density_std             # 0.1179
report.total_words                        # 16
report.total_fillers                      # 2
report.total_repetitions                  # 1
report.most_padded                        # 0 — نقطة الفرز (أعلى كثافة ضوضاء مركّبة)
report.cleanest                           # 2 — نقطة الفرز (أدنى كثافة ضوضاء مركّبة)
report.dominant_fillers                   # ['في الحقيقة']
report.dominant_repetitions               # ['كثير']
report.label_distribution                 # {'clean': 1, 'repetitive': 1, 'filler_heavy': 1}
report.summary()
# 'Fillers: 5 text(s) — 3 with filler evidence + 2 without; noise rate 0.1875; most padded at index 0.'
```

## 3. قراءة التقرير

**طبقة المستند** — `report.documents` تحفظ ترتيب الإدخال؛ وكل `FillerDoc` تحمل `filler_spans` و`repetition_spans` القابلتين للعنونة بالإزاحة، و`filler_count`/`repetition_count`، و`filler_density`/`repetition_density`، و`word_count`، و`label` — بلا انحراف مع `fillers(t)` لكل حقل منقول (لا يُسقط شيء لأن المحرّك لا يُعيد النص):

```python
doc = report.documents[0]
doc.index                                 # 0
doc.filler_count                          # 2
doc.repetition_count                      # 0
doc.filler_density                        # 0.2857
doc.repetition_density                    # 0.0
doc.word_count                            # 7
doc.label                                 # 'filler_heavy'
doc.filler_spans[0].text                  # 'في الحقيقة'
doc.filler_spans[0].start                 # 0
doc.filler_spans[0].end                   # 10
doc.repetition_spans                      # [] — صدى الحقيقة داخل الحشو نفسه، مُستبعد
report.documents[1].repetition_spans[0]
# RepetitionSpan(word='كثير', first_start=14, second_start=19, second_end=23)
"original_text" in doc.to_dict()          # False — عنوان بالموضع بحسب التصميم
doc.label_headline()                      # 'في الحقيقة' — عنوان السطر الواحد في CLI
```

**طبقة المجموعة** — التجميعات المحسوبة مرة واحدة فوق المجموعة:

- `evidenced` / `unevidenced` — الانقسام الصادق (المستندات ذات / بلا كلمة واحدة على الأقل في تدفق المحرّك).
- `total_words` / `total_fillers` / `total_repetitions` — إجماليات الكلمات وإصابات الحشو والتكرارات فوق المستندات ذات الدليل.
- `noise_rate` — حمل الضوضاء على المجموعة: `(total_fillers + total_repetitions) / total_words` فوق المستندات ذات الدليل — نظير مُرجّح بالطول للكثافة المركّبة لكل مستند (`filler_density + repetition_density`)، فالمستندات الطويلة تُرجَّح نسبياً.
- `mean_filler_density` / `mean_repetition_density` — متوسط الكثافتين فوق المستندات **ذات الدليل** فقط؛ غير ذوو الدليل مستبعدون (صفرهم هو الافتراض الصفري للمحرّك، وليس قياساً).
- `filler_density_std` / `repetition_density_std` — المدى population فوق المستندات نفسها.
- `dominant_fillers` — عبارات الحشو المميزة مجمّعة عبر المستندات ذات الدليل **بصيغتها المُوحَّدة لدى المحرّك** (الحركات مجرّدة ومتنوّعات الألف موحّدة — التطبيع نفسه الذي يجرّيه المطابق، فـ«في الحقيقةِ» و«في الحقيقة» تُحسبان معاً)، مرتبة بتواتر الحدوث على مستوى المجموعة؛ التعادلات تُحسم للعبارة المعجمية الأسبق؛ السقف 10 مداخل (`FILLER_REPORT_LIMIT`).
- `dominant_repetitions` — الكلمات المتكررة المميزة مجمّعة بالطريقة نفسها، بسقف 10 مداخل.
- `label_distribution` — عدّادات التسمية المجمّعة فوق المستندات ذات الدليل بالترتيب الشديد الثابت (`clean` / `repetitive` / `filler_heavy`)، ومجموعها دائماً `evidenced`؛ والتسميات الغائبة عن المجموعة تُحذف.
- `most_padded` / `cleanest` — نقطتا الفرز (أعلى / أدنى كثافة ضوضاء مركّبة `filler_density + repetition_density` بين ذوي الدليل)؛ التعادل يُحسم للفهرس الأسبق.
- `recommendations` — خطوات تالية حتمية قابلة للتنفيذ.

## 4. عدم الانحراف عن واجهة الحشو

طبقة المجموعة تجري المحرّك الافتراضي `FillerAnalyzer` نفسه — لا نسخة مضبوطة ولا بديل مبسّط. وكل حكم لكل مستند متطابق حقلاً بحقل مع `fillers(t)` / `analyze_fillers(t)`:

```python
from aranorm import analyze_fillers

texts = ["في الحقيقة هذا الموضوع في الحقيقة ضعيف.", "العلم نور والعمل ثمرة النجاح."]
report = corpus_fillers(texts)
for i, text in enumerate(texts):
    expected = {"index": i, **analyze_fillers(text).to_dict()}
    assert report.documents[i].to_dict() == expected      # ينجح
```

هذا يعني أن أي تمريرة تقليم تبنيها من تقرير المجموعة مدعومة بالنطاقات والكثافات نفسها التي تُبلغها الواجهة المفردة — لا انحراف بين الطبقتين، وكل نطاق يبقى صادق المصدر (`text[span.start:span.end] == span.text`).

## 5. دلالات معدل الضوضاء وقواعد التعادل وقاعدة الصدق

**ماذا يعني معدل الضوضاء** — معدل الضوضاء في المجموعة هو `(total_fillers + total_repetitions) / total_words` فوق المستندات ذات الدليل، أي الحصة المُرجّحة بالطول من الكلمات التي تحمل ضوضاء. المجموعة القياسية أعلاه تحمل إصابتي حشو + تكراراً معيباً واحداً فوق 16 كلمة (0.1875). الكثافتان لكل مستند تجيبان عن سؤال *المستند*، و`mean_*_density` تجيبان عن سؤال *المستند النمطي*، و`noise_rate` يجيب عن سؤال *الكلمة النمطية* — وكلا العرضين على مستوى المجموعة موجود لأنهما يرتّبان المجموعات اختلافاً عندما تختلف أطوال المستندات.

**محورا الضوضاء** — المحرّك يرصد (1) عبارات الحشو من معجمه الذي يتجاوز 40 عبارة (`في الحقيقة`، `جدير بالذكر`، `لا شك أن`، `عمليا`، `يعني`، ...) مطابقةً حرفياً مع تجاهل الحركات ومتنوّعات الألف، و(2) التكرارات المعيبة — كلمة محتوى متطابقة (أطول من حرفين) متكررة داخل نافذة خمس كلمات، مع استبعاد التكرارات التي يقع أول حدث لها داخل نطاق حشو (الكلمة المتكررة تعود للحشو نفسه، كصدى `الحقيقة` داخل `في الحقيقة ... في الحقيقة`).

**تعادلات الفرز** — `most_padded` و`cleanest` تقارنان الكثافة المركّبة فوق المستندات ذات الدليل بترتيب الإدخال، فالفهرس **الأسبق يفوز** بأي تعادل؛ وإذا حشو جميع ذوي الدليل بالمقدار نفسه فقدت النقطتان تميّزهما وتتطابقا.

**تعادلات المهيمنين** — العبارات والكلمات المتعادلة بتواتر الحدوث تُحسم للمدخل المعجمي الأسبق (حتمي تحت أي `PYTHONHASHSEED`)؛ وكل قائمة مسقوفة عند `FILLER_REPORT_LIMIT == 10`.

**قاعدة صدق غير ذوي الدليل — ولماذا تختلف عن بوابة الإملاء** — مقام الكثافات هو تدفق الكلمات الخاص بالمحرّك نفسه (كلمات عربية وكلمات لاتينية ومجموعات أرقام)، فالبوابة أصلية للمحرّك:

- المستند بلا **كلمة واحدة** (فراغ أو مسافات فقط أو ترقيم فقط) يُعيد افتراضات المحرّك الصفرية — صفر ضوضاء وتسمية `clean` المفيدة. وطبقة المجموعة ترفض اعتبار ذلك الافتراض قياساً: يُستبعد من كل التجميعات ويُبلَّغ بـ*بلا دليل حشو*:

```python
report = corpus_fillers(["نص عربي واضح للقارئ.", "", "..."])
report.evidenced                          # 1
report.unevidenced                        # 2
report.mean_filler_density                # 0.0 — فوق المستند الواحد ذي الدليل فقط
```

- مستندات الأرقام فقط واللاتينية فقط **تُقاس فعلاً** — كلماتها تدخل محرك التكرار إلزاماً (اسم علامة أو رقم متكرر يُرصد تكراره معيباً)، فكثافاتها قراءات صفرية حقيقية لا افتراضات. وهذا يختلف عن `corpus_spelling()` التي لا يُطلق جدول قواعدها إلا على الحروف العربية، وهو الخيار الصادق لهذا المحرّك:

```python
latin = corpus_fillers(["hello world hello world hello world"])
latin.evidenced                           # 1 — قياس، لا افتراض
latin.documents[0].repetition_count       # 4 — تكرارات معيبة حقيقية
latin.documents[0].label                  # 'repetitive'
corpus_fillers(["11111 22222 11111"]).documents[0].repetition_count
# 1 — مجموعات الأرقام تتكرر أيضاً
```

## 6. corpus_fillers() مقابل fillers() مقابل style() مقابل corpus_quality()

- `fillers(text)` — نص واحد يدخل وتقرير ضوضاء واحد يخرج (سطح الملمس المعجمي). استخدمه لفحص مستند مفرد علّمه تقرير المجموعة؛ ونطاقاته هي الإزاحات الصادقة المصدر نفسها التي يحملها تقرير المجموعة.
- `corpus_fillers(texts)` — سؤال المجموعة: أحكام لكل مستند + تجميعات المجموعة + الفرز + التوصيات في استدعاء واحد.
- `style(text)` — عرض السجل (الفصحى الرسمية مقابل العامية مقابل الإشارات الرقمية). ضوضاء الحشو محور جودة تحريرية لا محور سجل: وثيقة رسمية قد تبقى محشوّة. اجمعهما عند فصل السجلات عن الضوضاء.
- `corpus_quality(texts)` — عرض النظافة المركّب (ثمانية مكوّنات موزونة)؛ و`corpus_fillers()` تجيب عن سؤال الحشو الأضيق (أي العبارات تحشو وأي الكلمات تتكرر وأين وكم مرة). وكلتاهما تجريان فوق المجموعة نفسها بعقد عدم الانحراف نفسه.
- `corpus_style(texts)` — انقسام السجل على مستوى المجموعة؛ المجموعة المهيمنة عليها `digital` تحشو عادةً بشكل يخالف الرسمية — قارن `label_distribution` في التقريرين قبل توجيه تمريرة التقليم.
- `search(texts, query)` — تُرتّب الجمل مقابل استعلام؛ اجمعها مع `dominant_fillers` لتحديد موقع كل حدوث لعبارة حشو نظامية قبل تقليمها من المصدر.

## 7. التحقق والمدخلات الفارغة

مطابقة لكل سطح مجموعات بنداء واحد: المكرّر الفارغ صالح ويعيد تقريراً فارغاً؛ والنص المفرد والأعضاء غير النصية ترفع `InvalidTextError`:

```python
from aranorm.exceptions import InvalidTextError

corpus_fillers([]).texts_count            # 0
corpus_fillers([]).summary()              # 'Empty corpus.'
corpus_fillers([]).most_padded            # None

try:
    corpus_fillers("نص مفرد")
except InvalidTextError:
    ...                                   # النص المفرد ليس مجموعة

corpus_fillers(["نص عربي", 42])           # InvalidTextError: document at index 1 is int, expected str
```

## 8. تسلسل JSON

`to_dict()` / `to_json()` حتميتان ومتطابقتان بايت-ببايت عبر العمليات للمجموعة نفسها:

```python
import json
from aranorm import corpus_fillers

report = corpus_fillers(["الكتاب جميل والمحتوى مفيد للقارئ العربي في كل مكان.", ""])
payload = json.loads(report.to_json())
list(payload.keys())
# ['texts_count', 'documents', 'evidenced', 'unevidenced', 'total_words',
#  'total_fillers', 'total_repetitions', 'noise_rate', 'mean_filler_density',
#  'filler_density_std', 'mean_repetition_density', 'repetition_density_std',
#  'dominant_fillers', 'dominant_repetitions', 'label_distribution',
#  'most_padded', 'cleanest', 'recommendations']
payload["noise_rate"]                     # 0.0
payload["evidenced"]                      # 1
```

أعد بناء التقرير من JSON مع سجلات البيانات المصدَّرة —
`FillerCorpusReport(**{k: v for k, v in payload.items() if k !=
"documents"})` مع `FillerDoc(...)` واحدة لكل عنصر من
`payload["documents"]` (لفّ نطاقات كل عنصر في
`FillerSpan(**s)` / `RepetitionSpan(**s)`).

## 9. جلسة CLI

أمر `fillersreport` يقرأ ملفاً (مستند واحد لكل سطر؛ والأسطر الفارغة تُتخطى) ويطبع تقرير المجموعة:

```bash
cat texts.txt
# في الحقيقة هذا الموضوع في الحقيقة ضعيف.
# أعجبني الكتاب كثير كثير.
# العلم نور والعمل ثمرة النجاح.
# ...

python -m aranorm.cli fillersreport -f texts.txt
# Documents        : 4
# Noise load       : 2 filler(s) + 1 repetition(s) over 16 token(s) — noise rate 0.1875
# Mean densities   : filler 0.0952 (spread 0.1347) / repetition 0.0833 (spread 0.1179)
# Triage entry     : most padded #0 / cleanest #2
# Dominant fillers : في الحقيقة
# Dominant reps    : كثير
# Labels           : clean=1, repetitive=1, filler_heavy=1
# Evidenced        : 3 + 1 without filler evidence
# Documents        :
#   #0 — 2 filler(s) + 0 repetition(s) over 7 token(s), filler_heavy: في الحقيقة
#   #1 — 0 filler(s) + 1 repetition(s) over 4 token(s), repetitive: كثير
#   #2 — 0 filler(s) + 0 repetition(s) over 5 token(s), clean: -
#   #3 — 0 filler(s) + 0 repetition(s) over 0 token(s), clean: -
# Recommendations  :
#   - 1 document(s) carry no filler evidence — review them individually with fillers().
#   - Document at index 0 is the most padded (noise density 0.29) — trim its filler phrases and defective repetitions first; its filler_spans and repetition_spans are the audit trail.
#   - "في الحقيقة" appears 2 time(s) across the corpus — if the padding is systematic, trim it at the source before re-ingesting.
# Summary          : Fillers: 4 text(s) — 3 with filler evidence + 1 without; noise rate 0.1875; most padded at index 0.

python -m aranorm.cli fillersreport -f texts.txt --json   # مقروء آلياً، ويُعيد "texts"
```

## 10. وصفات

**فرز تمريرة التقليم** — وجّه المجموعة عبر تمريرة التقليم بدءاً من المستند الأكثر حاجة، مع النطاقات كسجل تدقيق:

```python
from aranorm import corpus_fillers

texts = [
    "في الحقيقة هذا الموضوع في الحقيقة ضعيف.",
    "أعجبني الكتاب كثير كثير.",
    "العلم نور والعمل ثمرة النجاح.",
]
report = corpus_fillers(texts)
report.most_padded                        # 0 — قلّم هذا أولاً
report.documents[0].filler_spans[0]
# FillerSpan(text='في الحقيقة', start=0, end=10) — سجل التدقيق
report.dominant_fillers                   # ['في الحقيقة'] — أين يذهب الجهد
```

**تدقيق المصدر النظامي** — عبارة حشو واحدة متكررة عبر المستندات مشكلة مصدر لا مشكلة نص؛ والتقرير يسمّيها:

```python
report = corpus_fillers(["في الحقيقة الأول.", "في الحقيقة الثاني.", "في الحقيقة الثالث."])
report.dominant_fillers[0]                # 'في الحقيقة' — محمولة على ثلاثة مستندات
report.recommendations[1]
# '"في الحقيقة" appears 3 time(s) across the corpus — if the padding is systematic, trim it at the source before re-ingesting.'
```

**بوابة ما قبل النشر** — المجموعة النظيفة تغذي النمذجة مباشرة؛ والمحشوّة تمرّ عبر مرحلة التقليم أولاً:

```python
gate = corpus_fillers(["العلم نور والعمل ثمرة.", "الجهل ظلام والكسل عائق."])
gate.noise_rate                           # 0.0
gate.recommendations[0]
# 'The corpus is already clean (noise rate 0.0000) — treat it as publication-ready; keep the per-document spans for audit purposes.'
```

**تدقيق غير ذوي الدليل** — المستندات بلا كلمة واحدة لا تحمل دليل حشو؛ والتقرير يُبقيها خارج كل التجميعات ويشير إليها لمراجعة يدوية:

```python
report = corpus_fillers(["", "   ", "...", "!!! ؟؟؟"])
report.evidenced                          # 0
report.unevidenced                        # 4
report.recommendations[0]
# 'No filler evidence in any document — the texts may be empty or tokenless; verify with fillers() on individual documents.'
```

## 11. ملاحظات لوكلاء الذكاء الاصطناعي

- مسار الاستيراد: `from aranorm import corpus_fillers` (ومساحة التحليل expose كل من `analyze_corpus_fillers` و`FillerCorpusAnalyzer` و`FillerCorpusReport` و`FillerDoc` و`FILLER_REPORT_LIMIT` و`PADDED_DOC_THRESHOLD` و`LABEL_ORDER` والثابت المشترك `CLEAN_CORPUS_THRESHOLD`).
- استدعاء واحد، بلا إعداد، بلا نماذج: `corpus_fillers(texts)` تقبل أي مكرّر من `str` (قائمة أو مولّد أو أسطر ملف) وتعيد `FillerCorpusReport` تحمل `to_dict()` / `to_json()` / `summary()`.
- التقرير **معنون بالموضع**: دليل كل مستند في `report.documents[i]` (مع `index`)؛ ونتيجة المحرّك لا تحمل نصاً معاداً فكل حقول `FillerResult` تُنقل متطابقة مع `fillers(t)` — النطاقات مشمولة وصادقة المصدر دائماً.
- بوابة الدليل (أصلية للمحرّك، وتختلف عن الإملاء): المستندات بلا كلمة واحدة (فراغ / مسافات فقط / ترقيم فقط) بلا دليل؛ ومستندات الأرقام فقط واللاتينية فقط تُقاس.
- دلالات معدل الضوضاء: `(total_fillers + total_repetitions) / total_words` فوق المستندات ذات الدليل؛ و`mean_filler_density` و`mean_repetition_density` والمدّيان يجريان فوق المستندات **ذات الدليل** فقط؛ وغير ذوي الدليل مستبعدون من كل التجميعات ويُعدّون في `unevidenced`.
- التعادلات: نقطتا الفرز ← فهرس الإدخال الأسبق؛ والحشو المهيمن والتكرارات المهيمنة ← المدخل المعجمي الأسبق (على الصيغة المُوحَّدة لدى المحرّك). كل التجميعات حتمية؛ والمجموعة نفسها تعيد JSON متطابقاً بايت-ببايت في كل عملية.
- بيان القدرات: `aranorm.capabilities()["corpus_fillers"]` يحمل القسم (المحركات، الافتراضات، التجميعات، قاعدة عدم الدليل).
- CLI: `python -m aranorm.cli fillersreport -f FILE [--json]`.
- الحقائق الثابتة (1.65.0): 337 تصديراً عاماً في المستوى الأعلى، 81 أمر CLI، 209 اسماً في مساحة التحليل، 33 دالة `analyze_*` فورية في المستوى الأعلى.

## 12. أسئلة شائعة

**هل يعيد مستوى المجموعة ضبط كاشف الحشو؟** لا — إنه يجري المحرّك الافتراضي `FillerAnalyzer` فوق معجم الحشو نفسه الذي يتجاوز 40 عبارة وفوق نافذة التكرار ذات الخمس كلمات؛ وعدم الانحراف مع `fillers()` مثبَّت باختبار.

**لماذا المستند الفارغ ليس "دليلاً نظيفاً" في تجميعات المجموعة؟** الافتراض الصفري للكاشف (صفر ضوضاء فوق صفر كلمات بتسمية `clean` المفيدة) ليس قياساً. المستند بلا كلمة واحدة لا يحمل دليل حشو؛ وطبقة المجموعة تبلّغه بـغير ذي دليل بدل طي صفر زائف في المتوسطات.

**لماذا تُقاس مستندات الأرقام فقط واللاتينية فقط بينما تعتبرها `corpus_spelling()` بلا دليل؟** كل بوابة تتبع محرّكها: جدول قواعد الإملاء لا يُطلق إلا على الحروف العربية، فالمستند الخالي من الإملاء يعيد الافتراضات هناك؛ ومحرّك الحشو يقيس كل كلمة في تدفقه، والتكرار الحقيقي لاسم علامة أو رقم هو تكرار معيب حقيقي. الصدق يعني الأصلية للمحرّك.

**لماذا يطبع المهيمنون صيغاً مُوحَّدة؟** التجميع يفتّح على الصيغة المُوحَّدة لدى المحرّك (الحركات مجرّدة ومتنوّعات الألف موحّدة) حتى تُحسب متنوّعات العبارة نفسها معاً — «بمعنى اخر» هي الصيغة المُوحَّدة للنطاق الصادق المصدر «بمعنى آخر» الذي تحمله النطاقات لكل مستند كما هي حرفياً.

**لماذا قد يختلف `noise_rate` عن `mean_filler_density + mean_repetition_density`؟** المتوسطان يُوسطنان قيماً لكل مستند (كل مستند يُرجَّح بالتساوي)؛ و`noise_rate` هو إجمالي الضوضاء / إجمالي الكلمات (المستندات الطويلة تُرجَّح نسبياً). وكلاهما مُبلَّغ لأنهما يجيبان عن سؤالين مختلفين: المستند النمطي مقابل الكلمة النمطية.

**هل يعدّ مستوى المجموعة الحشو المكرر؟** نعم — `total_fillers` يعدّ كل حدوث مطابق (عبارة مطابقة مرتين في مستند واحد تعدّ مرتين)، و`dominant_fillers` تُرتّب بالتواتر، فعبارة الحشو النظامية تتصدر طبيعياً.

**هل هو حتمي؟** نعم — قائم على القواعد بلا عشوائية؛ والاستدعاءات المتكررة والتشغيلات عبر العمليات تعيد JSON متطابقاً بايت-ببايت.
