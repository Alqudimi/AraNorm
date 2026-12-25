# تدقيق إملائي للمجموعة في استدعاء واحد — `corpus_spelling()`

> **منذ 1.64.0.** استدعاء واحد يجيب عن سؤال التدقيق الإملائي الذي يطرحه كل مكتب محتوى وكل خط تنظيف بيانات وكل بوابة معالجة مسبقة عن أي مجموعة واردة: **أي المستندات تحمل أخطاء إملائية، وكم هو حمل الأخطاء على مستوى المجموعة، وأي المستندات يحتاج تمريرة تصحيح أولاً؟**

يعيد السطح استخدام المحرّك نفسه الذي عرّفته واجهة التدقيق الإملائي دائماً — `SpellingAnalyzer` فوق جدول قواعد `SpellingProcessor` الحتمي عالي الدقة — بلا **انحراف (zero drift)**: الأحكام لكل مستند داخل التقرير متطابقة حقلاً بحقل مع `analyze_spelling(t).to_dict()` لكل الحقول المنقولة. وفوق هذا الدليل يضيف السطح تجميعات المجموعة التي لم تحسبها الواجهة المفردة قط في تقرير واحد: معدل الخطأ على مستوى المجموعة (إجمالي التصحيحات المطبَّقة / إجمالي الكلمات العربية فوق المستندات ذات الدليل)، ومتوسط `correct_ratio` مع مداه population، وإجماليات القضايا والكلمات والقواعد وعدد الأزواج المميزة، والتصحيحات المهيمنة مرتبة بتواتر الحدوث على مستوى المجموعة، وتوزيع فئات التصحيح المجمّع، ونقطتا الفرز الأكثر عرضة للخطأ / الأنظف بقاعدة الفهرس الأسبق في التعادل، والانقسام الصادق بين ذوي دليل الإملاء وغير ذويه، وتوصيات توجيه حتمية.

## المحتويات

- [1. لماذا سطح إملائي للمجموعة](#1-لماذا-سطح-إملائي-للمجموعة)
- [2. البدء السريع](#2-البدء-السريع)
- [3. قراءة التقرير](#3-قراءة-التقرير)
- [4. عدم الانحراف عن واجهة الإملاء](#4-عدم-الانحراف-عن-واجهة-الإملاء)
- [5. دلالات معدل الخطأ وقواعد التعادل وقاعدة الصدق](#5-دلالات-معدل-الخطأ-وقواعد-التعادل-وقاعدة-الصدق)
- [6. corpus_spelling() مقابل analyze_spelling() مقابل normalize() مقابل corpus_quality()](#6-corpus_spelling-مقابل-analyze_spelling-مقابل-normalize-مقابل-corpus_quality)
- [7. التحقق والمدخلات الفارغة](#7-التحقق-والمدخلات-الفارغة)
- [8. تسلسل JSON](#8-تسلسل-json)
- [9. جلسة CLI](#9-جلسة-cli)
- [10. وصفات](#10-وصفات)
- [11. ملاحظات لوكلاء الذكاء الاصطناعي](#11-ملاحظات-لوكلاء-الذكاء-الاصطناعي)
- [12. أسئلة شائعة](#12-أسئلة-شائعة)

## 1. لماذا سطح إملائي للمجموعة

أداة الإملاء (`analyze_spelling()` و`SpellingAnalyzer`) تجيب عن سؤال واحد لكل **نص مفرد**: *ما الأخطاء الإملائية في هذا النص العربي وما تصحيحه؟* — التقرير الحتمي القائم على القواعد بالنص المصحَّح والتصحيحات المطبَّقة وفئاتها ونسبة سلامته ودرجة ثقته. وهي لم تحسب قط شيئاً عن **المجموعة**. ومع ذلك يحتاج كل مكتب محتوى وكل خط تنظيف بيانات وكل بوابة معالجة مسبقة الجواب على مستوى المجموعة في تقرير واحد حتمي:

- ما النص المصحَّح لكل مستند وما تصحيحاته وفئاتها ونسبة سلامته (الأحكام لكل مستند بترتيب الإدخال)؟
- كم هو حمل الأخطاء على المجموعة كلها (`error_rate` — إجمالي التصحيحات / إجمالي الكلمات)؟
- ما متوسط السلامة فوق ذوي الدليل ومداه population (`mean_correct_ratio` و`correct_ratio_std`)؟
- أي المستندات أكثرها عرضة للخطأ وأيها أنظف (نقطتا الفرز `most_error_prone` / `cleanest` بقاعدة الفهرس الأسبق)؟
- ما التصحيحات المهيمنة عبر المجموعة (`dominant_corrections` بتواتر الحدوث)؟
- كيف تتوزع فئات التصحيح (`dominant_categories` — hamza | waw | alef | typo)؟
- أي المستندات لا تحمل **أي دليل إملائي** (الانقسام الصادق — فراغ أو مسافات فقط أو ترقيم فقط أو أرقام فقط أو لاتينية فقط)؟

`corpus_spelling(texts)` تحسب الطبقات كلها في استدعاء واحد — أحكام لكل مستند، معدل الخطأ، المتوسطات، نقطتا الفرز، التصحيحات المهيمنة، فئات التصحيح، الانقسام الصادق، وقائمة توصيات توجيه حتمية — بلا نماذج ولا شبكة ولا عشوائية.

## 2. البدء السريع

```python
from aranorm import corpus_spelling

texts = [
    "بالزبط الاعلام مسئول مسئولية المشروع.",
    "الاقتصاد يدفع التنمية والافراد يستفيدون.",
    "انسان يتعلم من اخطائه علي مدار الرحله",
    "",
    "...",
]

report = corpus_spelling(texts)           # استدعاء واحد فوق المجموعة كلها
report.texts_count                        # 5
(report.evidenced, report.unevidenced)    # (3, 2)
report.documents[0].corrected_text        # 'بالضبط الإعلام مسؤول مسؤولية المشروع.'
report.error_rate                         # 0.4118 — إجمالي القضايا / إجمالي الكلمات فوق ذوي الدليل
report.mean_correct_ratio                 # 0.5714 — المتوسط فوق المستندات ذات الدليل فقط
report.correct_ratio_std                  # 0.265 — المدى population فوق المستندات نفسها
report.total_words                        # 17
report.total_issues                       # 7
report.total_unique_rules                 # 7
report.distinct_corrections               # 7
report.most_error_prone                   # 0 — نقطة الفرز (أدنى نسبة سلامة)
report.cleanest                           # 1 — نقطة الفرز (أعلى نسبة سلامة)
report.dominant_corrections
# ['الاعلام->الإعلام', 'انسان->إنسان', 'بالزبط->بالضبط', 'علي->على',
#  'مسئول->مسؤول', 'مسئولية->مسؤولية', 'والافراد->والأفراد']
report.dominant_categories                # {'typo': 3, 'waw': 2, 'alef': 1, 'hamza': 1}
report.summary()
# 'Spelling: 5 text(s) — 3 with spelling evidence + 2 without; error rate 0.4118; most error prone at index 0.'
```

## 3. قراءة التقرير

**طبقة المستندات** — `report.documents` تحفظ ترتيب الإدخال؛ كل `SpellingDoc` يحمل النص المصحَّح `corrected_text` وعددي القضايا والقواعد ونسبة السلامة `correct_ratio` والتصحيحات `corrections` (كل واحدة بكلمتها وبديلها وعددها وفئتها واقتراحاتها) وتوزيع الفئات `category_distribution` — بلا انحراف مع `analyze_spelling(t)` لكل حقل منقول. النص الأصلي المرجَع `original_text` **غير منقول** عمداً — التقرير موجه بالمواضع لا بالنصوص (العقيدة نفسها في `SummaryDoc`):

```python
doc = report.documents[0]
doc.index                                 # 0
doc.corrected_text                        # 'بالضبط الإعلام مسؤول مسؤولية المشروع.'
doc.total_words                           # 5
doc.spelling_issues_found                 # 4
doc.unique_issues                         # 4
doc.correct_ratio                         # 0.2
doc.confidence                            # 0.88
doc.category_distribution                 # {'typo': 2, 'waw': 2}
doc.corrections[1].word                   # 'بالزبط'
doc.corrections[1].replacement            # 'بالضبط'
doc.corrections[1].category               # 'typo'
doc.corrections[3].category               # 'waw' — مسئولية → مسؤولية
"original_text" in doc.to_dict()          # False — توجيه بالمواضع بالتصميم
```

**طبقة المجموعة** — التجميعات المحسوبة مرة واحدة فوق المجموعة:

- `evidenced` / `unevidenced` — الانقسام الصادق (المستندات ذات / بلا حرف عربي واحد).
- `total_words` / `total_issues` / `total_unique_rules` — إجماليات الكلمات وحدوث التصحيحات والقواعس المميزة فوق المستندات ذات الدليل.
- `distinct_corrections` — عدد أزواج `word->replacement` المميزة عبر المستندات ذات الدليل.
- `error_rate` — حمل الأخطاء على مستوى المجموعة: `total_issues / total_words` فوق المستندات ذات الدليل. هذا الوجه الموزون بالطول لنظيره لكل مستند `1 - correct_ratio` — المستندات الطويلة ترجح بنسبة حجمها.
- `mean_correct_ratio` — متوسط `correct_ratio` فوق المستندات **ذات الدليل**؛ غير ذوو الدليل مستثنون (قيمة 1.0 الممدّحة عندهم هي قيمة المحتوى الصفري الافتراضية للمحرّك، ليست قياساً).
- `correct_ratio_std` — الانحراف المعياري population فوق المستندات نفسها.
- `dominant_corrections` — الأزواج المميزة المجمّعة عبر المستندات ذات الدليل، مرتبة بتواتر الحدوث على مستوى المجموعة (زوج طُبِّق N مرات في مستند واحد يُحسب N مرات)؛ التعادلات تُحل للزوج الأسبق معجمياً؛ السقف 10 مدخلات.
- `dominant_categories` — توزيع فئات التصحيح المجمّع (`hamza` | `waw` | `alef` | `typo`)، مرتباً بالعدد تنازلياً ثم معجمياً.
- `most_error_prone` / `cleanest` — نقطتا الفرز (أدنى / أعلى `correct_ratio` بين ذوي الدليل)؛ التعادلات تُحل للفهرس الأسبق.
- `recommendations` — توصيات توجيه حتمية قابلة للتنفيذ.

## 4. عدم الانحراف عن واجهة الإملاء

طبقة المجموعة تشغّل `SpellingAnalyzer` الافتراضي نفسه — لا نسخة مضبوطة ولا وكيل مبسّط. كل حكم لكل مستند متطابق حقلاً بحقل مع `analyze_spelling(t)`:

```python
from aranorm import analyze_spelling

texts = ["بالزبط الاعلام مسئول مسئولية المشروع.", "الاقتصاد يدفع التنمية."]
report = corpus_spelling(texts)
for i, text in enumerate(texts):
    expected = {
        "index": i,
        **{k: v for k, v in analyze_spelling(text).to_dict().items() if k != "original_text"},
    }
    assert report.documents[i].to_dict() == expected      # ينجح
```

هذا يعني أن أي تمريرة تصحيح تبنيها من تقرير المجموعة مسنودة بالأرقام نفسها التي تبلّغها الواجهة المفردة — لا انحراف بين الطبقتين.

## 5. دلالات معدل الخطأ وقواعد التعادل وقاعدة الصدق

**معنى معدل الخطأ** — `error_rate` على مستوى المجموعة هو `total_issues / total_words` فوق المستندات ذات الدليل، أي النسبة الموزونة بالطول للكلمات التي تحمل تصحيحاً. المجموعة القياسية أعلاه طبّقت 7 تصحيحات على 17 كلمة عربية (0.4118). أما `correct_ratio` لكل مستند فهو `(total_words - الملموسة) / total_words`؛ والتجميعة تجيب عن سؤال *الكلمة النموذجية*، و`mean_correct_ratio` يجيب عن سؤال *المستند النموذجي* — وكلاهما مبلَّغ لأنهما يرتبان المجموعات ترتيباً مختلفاً حين تختلف أطوال المستندات.

**فئات التصحيح** — المحرّك يصنّف كل تصحيح مطبَّق في أربع فئات: `hamza` (همزة أولى أ/إ كان المصدر ينقصها، مثل `انسان → إنسان`)، و`waw` (همزة على الواو، مثل `مسئولية → مسؤولية`)، و`alef` (تبديل ي/ى في آخر الكلمة، مثل `علي → على`)، و`typo` (كل ما عدا ذلك، مثل `بالزبط → بالضبط`). جدول القواعد متحفّظ عمداً — تنطلق التصحيحات الواضحة عالية الدقة فقط، والصيغ المسبوقة تُعالَج (`والافراد → والأفراد`).

**تعادلات الفرز** — `most_error_prone` و`cleanest` يقارنان نسب السلامة فوق المستندات ذات الدليل بترتيب الإدخال، ف**الفهرس الأسبق يفوز** بأي تعادل؛ حين تتطابق سلامة كل المستندات تتطابق النقطتان.

**تعادلات التصحيحات المهيمنة** — الأزواج المتعادلة في عدد الحدوث على مستوى المجموعة تُحل للزوج الأسبق معجمياً (حتمي تحت أي `PYTHONHASHSEED`)؛ والقائمة مسقوفة عند `SPELLING_CORRECTION_LIMIT == 10`.

**قاعدة الصدق** — جدول القواعد لا ينطلق إلا على الكلمات العربية. المستند عديم أي حرف عربي (فارغ أو مسافات فقط أو ترقيم فقط أو أرقام فقط أو لاتينية فقط) يعطي قيم المحتوى الصفرية الافتراضية للمحرّك — صفر قضايا ونسبة السلامة الممدّحة `correct_ratio == 1.0`. وطبقة المجموعة ترفض أن تعامل ذلك الافتراض كقياس: هذا المستند مستثنى من كل تجميعة ومبلَّغ عنه بأنه *بلا دليل إملائي*:

```python
report = corpus_spelling(["نص عربي واضح للقارئ.", "hello world", "", "123 456"])
report.documents[1].correct_ratio         # 1.0 (قيمة المحتوى الصفري الافتراضية للمحرّك)
report.evidenced                          # 1
report.unevidenced                        # 3
report.mean_correct_ratio                 # 1.0 — فوق المستند الوحيد ذي الدليل
```

المستند الذي يحمل حرفاً عربياً واحداً على الأقل يحمل دليلاً دائماً — `"ok hello world الاعلام"` ذو دليل (و`الاعلام` فيه تُحسب)؛ أما `"123 456"` و`"hello world"` فلا.

## 6. corpus_spelling() مقابل analyze_spelling() مقابل normalize() مقابل corpus_quality()

- `analyze_spelling(text)` — نص واحد داخل، تقرير إملائي واحد خارج. استخدمه لتصحيح مستند مفرَد رصده طبقة المجموعة.
- `corpus_spelling(texts)` — سؤال المجموعة: أحكام لكل مستند + تجميعات + فرز + توصيات في استدعاء واحد.
- `normalize(text)` — خط التطبيع الكامل (التشكيل وعلامات الترقيم وأشكال الحروف). سطح الإملاء يكمّله: فرّز المجموعة بـ`corpus_spelling` ثم مرّر خط التطبيع على المستندات المرسومة — و`corrected_text` لكل مستند يصلح أثراً تدقيقياً.
- `corpus_quality(texts)` — منظور النظافة المركّب (ثمانية مكوّنات موزونة)؛ `corpus_spelling()` تجيب عن سؤال الإملاء الأضيق (أي الكلمات خاطئة، وأين، وكم مرة). وكلاهما يعمل على المجموعة نفسها بعقد عدم الانحراف نفسه.
- `search(texts, query)` — يرتب الجمل مقابل استعلام؛ اقرنه مع `dominant_corrections` لتحديد كل موضع خطأ إملائي منهجي قبل إصلاحه في المصدر.
- `cluster(texts)` — يجمع المستندات بتداخل المفردات؛ اقرنه مع `corpus_spelling` لتوجيه عناقيد كاملة عبر تمريرة التصحيح.

## 7. التحقق والمدخلات الفارغة

مطابق لكل سطح مجموعة بنداء واحد: المكرّر الفارغ صالح ويعيد تقريراً فارغاً؛ والنص المفرد والأعضاء غير النصية ترفع `InvalidTextError`:

```python
from aranorm.exceptions import InvalidTextError

corpus_spelling([]).texts_count           # 0
corpus_spelling([]).summary()             # 'Empty corpus.'
corpus_spelling([]).most_error_prone      # None

try:
    corpus_spelling("نص مفرد")
except InvalidTextError:
    ...                                   # النص المفرد ليس مجموعة

corpus_spelling(["نص عربي", 42])          # InvalidTextError: document at index 1 is int, expected str
```

## 8. تسلسل JSON

`to_dict()` / `to_json()` حتميان ومتطابقان بايت-بايت عبر العمليات للمجموعة نفسها:

```python
import json
from aranorm import corpus_spelling

report = corpus_spelling(["الكتاب جميل والمحتوى مفيد للقارئ العربي في كل مكان.", ""])
payload = json.loads(report.to_json())
list(payload.keys())
# ['texts_count', 'documents', 'evidenced', 'unevidenced', 'total_words',
#  'total_issues', 'total_unique_rules', 'distinct_corrections', 'error_rate',
#  'mean_correct_ratio', 'correct_ratio_std', 'dominant_corrections',
#  'dominant_categories', 'most_error_prone', 'cleanest', 'recommendations']
payload["error_rate"]                     # 0.0
payload["evidenced"]                      # 1
```

أعد بناء التقرير من JSON بفئات البيانات المصدَّرة —
`SpellingCorpusReport(**{k: v for k, v in payload.items() if k !=
"documents"})` مع `SpellingDoc(...)` لكل مدخل من
`payload["documents"]` (لفّ قواميس `corrections` في كل مدخل بـ`SpellingCorrection(**c)`).

## 9. جلسة CLI

أمر `spellingreport` يقرأ ملفاً (مستند في كل سطر؛ والأسطر الفارغة تُتخطى) ويطبع تقرير المجموعة:

```bash
cat texts.txt
# بالزبط الاعلام مسئول مسئولية المشروع.
# الاقتصاد يدفع التنمية والافراد يستفيدون.
# انسان يتعلم من اخطائه علي مدار الرحله
# ...

python -m aranorm.cli spellingreport -f texts.txt
# Documents        : 4
# Error load       : 7 issue(s) over 17 word(s) — error rate 0.4118
# Mean correct     : 0.5714 (spread 0.2650)
# Triage entry     : most error prone #0 / cleanest #1
# Corrections      : الاعلام->الإعلام, انسان->إنسان, بالزبط->بالضبط, علي->على, مسئول->مسؤول, مسئولية->مسؤولية, والافراد->والأفراد
# Categories       : typo=3, waw=2, alef=1, hamza=1
# Evidenced        : 3 + 1 without spelling evidence
# Documents        :
#   #0 — 4 issue(s) over 5 word(s), correct 0.20: بالضبط الإعلام مسؤول مسؤولية المشروع.
#   #1 — 1 issue(s) over 5 word(s), correct 0.80: الاقتصاد يدفع التنمية والأفراد يستفيدون.
#   #2 — 2 issue(s) over 7 word(s), correct 0.71: إنسان يتعلم من اخطائه على مدار الرحله
#   #3 — 0 issue(s) over 0 word(s), correct 1.00: ...
# Recommendations  :
#   - 1 document(s) carry no spelling evidence — review them individually with analyze_spelling().
#   - Document at index 0 is the most error prone (correct ratio 0.20) — more than half of its words carry a correction; run the spelling pass and keep its corrected_text before downstream modeling.
# Summary          : Spelling: 4 text(s) — 3 with spelling evidence + 1 without; error rate 0.4118; most error prone at index 0.

python -m aranorm.cli spellingreport -f texts.txt --json   # مقروء آلياً، ويُرجع "texts"
```

## 10. وصفات

**فرز تمريرة التصحيح** — وجّه المجموعة عبر تمريرة التصحيح بدءاً من المستند الأكثر احتياجاً، مع إبقاء `corrected_text` أثراً تدقيقياً:

```python
from aranorm import corpus_spelling

texts = [
    "بالزبط الاعلام مسئول مسئولية المشروع.",
    "الاقتصاد يدفع التنمية والافراد يستفيدون.",
    "انسان يتعلم من اخطائه علي مدار الرحله",
]
report = corpus_spelling(texts)
report.most_error_prone                   # 0 — صحّح هذا أولاً
report.documents[0].corrected_text        # 'بالضبط الإعلام مسؤول مسؤولية المشروع.'
report.dominant_categories                # {'typo': 2, 'waw': 2} — أين يذهب الجهد
```

**تدقيق المصدر المنهجي** — خطأ واحد متكرر عبر المستندات مشكلة مصدر لا مشكلة نص؛ والتقرير يسمّيه:

```python
report = corpus_spelling(["مسئول الامر", "مسئولية الوزير", "مسئولية الطبيب"])
report.dominant_corrections[0]            # 'مسئولية->مسؤولية' — حاملته مستندان
report.recommendations[0]
# '"مسئولية" is corrected to "مسؤولية" 2 time(s) across the corpus — if the misspelling is systematic, fix it at the source before re-ingesting.'
```

**بوابة المعالجة المسبقة** — المجموعة النظيفة تتغذى على النمذجة مباشرة؛ والمتسخة تمر عبر مرحلة التصحيح أولاً:

```python
gate = corpus_spelling(["الاقتصاد يدفع التنمية", "العلم نور والعمل ثمرة"])
gate.error_rate                           # 0.0
gate.recommendations[0]
# 'The corpus is already clean (error rate 0.0000) — treat it as publication-ready; keep the per-document corrected_text for audit purposes.'
```

**تدقيق غير ذوي الدليل** — المستندات عديمة أي حرف عربي لا تحمل دليلاً إملائياً؛ والتقرير يبقيها خارج كل تجميعة ويشير إليها لمراجعة يدوية:

```python
report = corpus_spelling(["...", "hello world", "", "123 456"])
report.evidenced                          # 0
report.unevidenced                        # 4
report.recommendations[0]
# 'No spelling evidence in any document — the texts may be empty or wordless; verify with analyze_spelling() on individual documents.'
```

## 11. ملاحظات لوكلاء الذكاء الاصطناعي

- مسار الاستيراد: `from aranorm import corpus_spelling` (مساحة analysis تعرض `analyze_corpus_spelling` و`SpellingCorpusAnalyzer` و`SpellingCorpusReport` و`SpellingDoc` و`SPELLING_CORRECTION_LIMIT` و`ERROR_PRONE_DOC_THRESHOLD` و`CLEAN_CORPUS_THRESHOLD`).
- استدعاء واحد، بلا إعداد، بلا نماذج: `corpus_spelling(texts)` تقبل أي مكرّر من `str` (قائمة أو مولّد أو أسطر ملف) وتعيد `SpellingCorpusReport` يحمل `to_dict()` / `to_json()` / `summary()`.
- التقرير **موجَّه بالمواضع**: الدليل لكل مستند في `report.documents[i]` (مع `index`)؛ والنص المرجَع `original_text` غير منقول عمداً — وكل حقل آخر من `SpellingReport` منقول متطابقاً مع `analyze_spelling(t)`.
- دلالات معدل الخطأ: `total_issues / total_words` فوق المستندات ذات الدليل؛ و`mean_correct_ratio` و`correct_ratio_std` فوق المستندات **ذات الدليل** فقط؛ وغير ذوو الدليل (بلا حرف عربي إطلاقاً) مستثنون من كل تجميعة ومعدودون في `unevidenced`.
- التعادلات: نقطتا الفرز → الفهرس الأسبق في الإدخال؛ التصحيحات المهيمنة → الزوج الأسبق معجمياً. كل التجميعات حتمية؛ والمجموعة نفسها تعيد JSON متطابقاً بايت-بايت في كل العمليات.
- بيان القدرات: `aranorm.capabilities()["corpus_spelling"]` يحمل القسم (المحرّكات والافتراضيات والتجميعات وقاعدة عدم الدليل).
- CLI: ‏`python -m aranorm.cli spellingreport -f FILE [--json]`.
- حقائق ثابتة (1.64.0): 333 تصديراً مسمى في الطبقة العليا، 80 أمر CLI، 202 اسماً في مساحة analysis، 33 دالة `analyze_*` أحادية في الطبقة العليا.

## 12. أسئلة شائعة

**هل تعيد طبقة المجموعة ضبط المدقق؟** لا — إنها تشغّل `SpellingAnalyzer` الافتراضي نفسه فوق جدول قواعد `SpellingProcessor` نفسه (تصحيحات كلمة-بكلمة واضحة عالية الدقة)؛ وعدم الانحراف مع `analyze_spelling()` مثبَّت بالاختبارات.

**لماذا المستند الفارغ ليس بنسبة سلامة 1.0 في تجميعات المجموعة؟** قيمة المحتوى الصفري الافتراضية للمدقق (صفر قضايا فوق صفر كلمات مع نسبة السلامة الممدّحة `correct_ratio == 1.0`) ليست قياساً. المستند عديم أي حرف عربي لا يحمل دليلاً إملائياً؛ وطبقة المجموعة تبلغ عنه بلا دليل بدل طيّ 1.0 زائفة في المتوسط.

**لماذا قد يختلف `mean_correct_ratio` عن `1 - error_rate`؟** ‏`mean_correct_ratio` يوسط نسب كل مستند (كل مستند يزن بالتساوي)؛ و`1 - error_rate` هي إجمالي الكلمات النظيفة / إجمالي الكلمات (المستندات الطويلة ترجح بنسبة حجمها). وكلاهما مبلَّغ لأنهما يجيبان عن سؤالين مختلفين: المستند النموذجي مقابل الكلمة النموذجية.

**هل تحسب طبقة المجموعة التصحيحات المكررة؟** نعم — `total_issues` تعدّ كل حدث مطبَّق (زوج طُبِّق مرتين في مستند واحد يُحسب مرتين)، بينما `distinct_corrections` تعدّ أزواج `word->replacement` المميزة. و`dominant_corrections` ترتب بتواتر الحدوث، فيصعد الخطأ المنهجي إلى القمة طبيعياً.

**هل هي حتمية؟** نعم — قواعد بلا عشوائية؛ والاستدعاءات المكررة والتشغيلات عبر العمليات تعيد JSON متطابقاً بايت-بايت.

**ما الفرق عن corpus_quality()؟**
`corpus_quality()` تجيب «كم تُكتب كل مستندات جيداً» (منظور النظافة المركّب بثمانية مكوّنات موزونة)؛ و`corpus_spelling()` تجيب عن سؤال الإملاء الأضيق (أي الكلمات خاطئة، وأين، وكم مرة، وأي فئة). وكلاهما يعمل على المجموعة نفسها بعقد عدم الانحراف نفسه.
