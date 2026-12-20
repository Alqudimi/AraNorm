# تحليل الدفعات بأمر واحد — `batch()`

> **الإصدار: 1.48.0** — الدالة الموثّقة هنا صدرت في 1.48.0 وهي واجهة عامة
> مستقرة. هذه الصفحة لا تحتوي إلا على قيم مُلتقطة من تنفيذات حقيقية على
> هذا الإصدار بالضبط.

قبل نشر أي مجموعة نصوص عربية أو فهرستها أو تغذيتها لنموذج لاحق، لا بد من
الجواب عن الأسئلة على مستوى المجموعة كاملة: ما حجمها؟ ما مستوى جودتها؟
أي السكربتات واللغات تهيمن عليها؟ كم تحمل من مفردات؟ وما الذي يجب إصلاحه
أولاً؟ وقبل 1.48.0 كانت الأجوبة موزّعة على خمسة محركات (`CorpusAnalyzer`
و`QualityScoreAnalyzer` و`SpellingAnalyzer` و`LanguageDetector` والمحرك
المجمِّع `BatchAnalyzer`). ومنذ 1.48.0 صار الجواب نداءً واحداً::

    from aranorm import batch

    report = batch(texts)   # المجموعة كاملة، نداء واحد

السطح يشغّل محرك `BatchAnalyzer` نفسه الذي تكشفه حزمة التحليل دائماً عبر
`analyze_batch` — تنفيذ واحد، ونقطتا دخول، ولا انحراف. وكل شيء قائم على
القواعد ومحدَّد تماماً: بلا نماذج، وبلا شبكة، وبلا عشوائية، وJSON متطابق
بايت-بايت لنفس المجموعة في كل العمليات.

## المحتويات

- [1. لماذا سطح الدفعات](#1-لماذا-سطح-الدفعات)
- [2. البداية السريعة](#2-البداية-السريعة)
- [3. قراءة التقرير](#3-قراءة-التقرير)
- [4. التوزيعان (لغة مقابل وسم لهجة)](#4-التوزيعان)
- [5. تجميعات الإملاء والتوصيات](#5-تجميعات-الإملاء-والتوصيات)
- [6. التحقق والإدخال الفارغ](#6-التحقق-والإدخال-الفارغ)
- [7. التسلسل وسطر الأوامر](#7-التسلسل-وسطر-الأوامر)
- [8. وصفات](#8-وصفات)
- [9. لوكلاء الذكاء الاصطناعي](#9-لوكلاء-الذكاء-الاصطناعي)
- [10. الأسئلة الشائعة](#10-الأسئلة-الشائعة)

## 1. لماذا سطح الدفعات

كل سطح في هذه المكتبة يجيب عن سؤال حول **نص واحد**. لكن خطوط المعالجة
نادراً ما تملك نصاً واحداً: متجر RAG يحوي مئات المقاطع، أرشيف أخبار يحوي
آلاف المقالات، مجموعة صفية تحوي مقالات فصل دراسي كامل. ما يحتاجه خط
المعالجة أولاً ليس تفاصيل كل نص بل **حكم على المجموعة**: هل تستحق هذه
البيانات الفهرسة كما هي، أم تحتاج تطبيعاً أو تصحيحاً إملائياً أو تحسين
قراءة أولاً — وأين؟

يجمع `batch()` المحركات الخمسة في تقرير واحد فيُعطي النداء الواحد الحكم
الكامل: الحجم (نصوص/كلمات/أحرف)، والجودة المركّبة مع عدّ الفئات، وتوزيعاً
السكربت ووسم الكاشف، ومتوسط القراءة، وإجماليات الإملاء مع التصحيحات
الأكثر شيوعاً، وحجم المفردات والتنوع اللغوي، وقائمة توصيات عملية قصيرة.

## 2. البداية السريعة

```python
from aranorm import batch

texts = [
    "العلم نور والجهل ظلام. في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة.",
    "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته.",
    "أعلنت الشركة عن نتائجها المالية الربعية أمام المستثمرين في الرياض أمس.",
    "احتفلت المدينة بعيدها الوطني بحضور آلاف الزوار وفعاليات ثقافية متنوعة.",
    "كتب الكاتب رواية جديدة تحكي قصة القرية قبل خمسين عاماً بأسلوب بسيط.",
]

report = batch(texts)

print(report.texts_count)            # 5
print(report.summary())
# Corpus: 5 text(s), 57 words, avg quality 85.2/100 (0 spelling issue(s)).
print(report.quality_distribution.to_dict())
# {'excellent': 0, 'good': 5, 'fair': 0, 'poor': 0}
print(report.language_distribution)  # {'arabic': 5}
print(report.total_tokens, report.total_chars, report.unique_words)  # 57 342 55
print(report.avg_quality_score)      # 85.22
print(report.avg_readability)        # 68.29
print(round(report.corpus_lexical_diversity, 4))  # 0.9767
print(report.recommendations)
# ['A significant share of texts is hard to read — shorten sentences and simplify vocabulary.']
```

كل قيمة أعلاه مُلتقطة من تنفيذ حقيقي على 1.48.0.

## 3. قراءة التقرير

حقول `BatchAnalysisReport`:

| الحقل | المعنى |
| --- | --- |
| `texts_count` | عدد النصوص المحلَّلة |
| `total_tokens` | إجمالي رموز الكلمات العربية |
| `total_chars` | إجمالي الأحرف |
| `avg_quality_score` | متوسط الجودة المركّبة (0–100)، مقرّباً لخانتين |
| `quality_distribution` | عدّ الفئات: `excellent` ‏≥ 90، `good` ‏≥ 75، `fair` ‏≥ 55، `poor` < 55 |
| `language_distribution` | أوسام مستوى السكربت لكل نص (`arabic` / `latin` / `mixed`) |
| `dialect_distribution` | أوسام الكاشف الخام لكل نص (`arabic` / `arabizi` / `latin` / `mixed` / `numeric` / `unknown`) |
| `avg_readability` | متوسط درجة مكوّن القراءة عبر النصوص |
| `spelling_issues_total` | إجمالي مشكلات الإملاء في كل النصوص |
| `unique_words` | حجم اتحاد مفردات المجموعة |
| `top_issues` | التصحيحات الأكثر شيوعاً أولاً، والتعادل أبجدياً |
| `corpus_lexical_diversity` | التنوع اللغوي على مستوى المجموعة (مفردات فريدة / إجمالي الكلمات) |
| `recommendations` | توصيات عملية على مستوى المجموعة (انظر القسم 5) |

ودالة `summary()` تعرض السطر البشري المختصر:

```python
report.summary()
# 'Corpus: 5 text(s), 57 words, avg quality 85.2/100 (0 spelling issue(s)).'
```

## 4. التوزيعان

‏`language_distribution` و`dialect_distribution` هما عرضان مختلفان عمداً
لنفس الكشف لكل نص:

- ‏`language_distribution` يستخدم **تصنيف مستوى السكربت**: النص `arabic`
  عندما تتجاوز نسبة الأحرف العربية 0.5، و`latin` عندما تتجاوز نسبة
  اللاتينية 0.5، و`mixed` خلاف ذلك (مع وسم الكاشف كبديل حين لا يوجد أي
  سكربت).
- أما `dialect_distribution` فيستخدم **وسم الكاشف الخام** الذي يميّز
  `arabizi` (عربية بحروف لاتينية في أبجدية الدردشة) عن `latin` الصافية،
  ويعطي `numeric`/`unknown` للنصوص المنحلة.

لذا تسقط النصوص الثلاثة نفسها في دلاء مختلفة:

```python
mixed = batch(["enta tayeb w ana kaman tayez", "hello أهلا ومرحبا", texts[0]])
print(mixed.language_distribution)   # {'latin': 1, 'arabic': 2}
print(mixed.dialect_distribution)    # {'latin': 1, 'mixed': 1, 'arabic': 1}
```

النص العربيزي يُعدّ `latin` على مستوى السكربت بينما ‏`hello أهلا ومرحبا`
(نصفها عربي بالضبط) يُعدّ `mixed` عند الكاشف لكن ليس على مستوى السكربت
(كل سكربت عند 0.5 بالضبط فلا يتجاوز أحدهما الآخر). إن كنت تريد فقط «كم
من مجموعتي عربي السكربت فعلاً» فاقرأ `language_distribution`؛ وإن أردت
حكم الكاشف الأدق لكل نص فاقرأ `dialect_distribution`.

## 5. تجميعات الإملاء والتوصيات

تُجمَّع تصحيحات الإملاء على مستوى المجموعة كاملة: كل تصحيح لكل نص
(`كلمة -> بديل`) يتراكم تردده عبر النصوص، وتصدر القائمة الأكثر تكراراً
أولاً مع كسر التعادل أبجدياً — ترتيب مستقر لا يتغير بين العمليات:

```python
misspelled = batch([
    "مسئول الاعلان عن الحدث الاهمية.",
    "مسئول الاعلان عن الحدث.",
    "الاعلان الاهمية عن الحدث.",
])
print(misspelled.summary())
# 'Corpus: 3 text(s), 13 words, avg quality 69.4/100 (6 spelling issue(s)).'
print(misspelled.top_issues)
# [{'correction': 'الاعلان->الإعلان', 'count': 3},
#  {'correction': 'مسئول->مسؤول', 'count': 2},
#  {'correction': 'الاهمية->الأهمية', 'count': 1}]
print(misspelled.quality_distribution.to_dict())
# {'excellent': 0, 'good': 0, 'fair': 3, 'poor': 0}
print(misspelled.recommendations)
# ['Over half of the corpus scored fair or poor — consider running bulk normalization and spelling correction first.',
#  'Address 6 spelling issue(s) before publishing or feeding the corpus to downstream models.',
#  'A significant share of texts is hard to read — shorten sentences and simplify vocabulary.']
```

قواعد التوصيات (تُقيَّم بهذا الترتيب، ويُضاف كل ما ينطبق):

1. **التطبيع الجماعي** — عندما تسجل ‏≥ 50% من النصوص فئة fair أو poor.
2. **تنظيف إملائي** — عند وجود أي مشكلة إملاء.
3. **تبسيط القراءة** — عندما تسجل ‏≥ ثلث النصوص أقل من 70.
4. وإلا فالمجموعة سليمة: `"Corpus quality looks healthy overall."`

## 6. التحقق والإدخال الفارغ

عقد التحقق مطابق لـ `corpus()`:

```python
batch("نص واحد فقط")
# InvalidTextError: batch() expects an iterable of str documents, got a single str
batch([123])
# InvalidTextError: batch() expects str documents, got int
```

والمكرّر الفارغ صالح ويعيد تقريراً فارغاً — «لا بيانات» حكمٌ صحيح لا خطأ:

```python
empty = batch([])
print(empty.texts_count)  # 0
print(empty.summary())    # 'Empty corpus.'
print(empty.to_dict())
# {'texts_count': 0, 'total_tokens': 0, 'total_chars': 0, 'avg_quality_score': 0.0,
#  'quality_distribution': {'excellent': 0, 'good': 0, 'fair': 0, 'poor': 0},
#  'language_distribution': {}, 'dialect_distribution': {}, 'avg_readability': 0.0,
#  'spelling_issues_total': 0, 'unique_words': 0, 'top_issues': [],
#  'recommendations': [], 'corpus_lexical_diversity': 0.0}
```

وأي مكرّر يعمل — قوائم وأصفاد ومولّدات:

```python
batch(t for t in texts[:2]).texts_count  # 2
```

## 7. التسلسل وسطر الأوامر

يتسلسل التقرير إلى JSON صافٍ (`to_dict()` / `to_json()`، آمن للدورة
الكاملة):

```python
import json
same = json.loads(report.to_json())
print(same["texts_count"])  # 5
```

وأمر `batchreport` في سطر الأوامر يمرّ عبر السطح نفسه — تنفيذ واحد ولا
انحراف. اكتب مستنداً واحداً في كل سطر:

```console
$ cat corpus.txt
العلم نور والجهل ظلام. في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة.
ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته.
أعلنت الشركة عن نتائجها المالية الربعية أمام المستثمرين في الرياض أمس.
احتفلت المدينة بعيدها الوطني بحضور آلاف الزوار وفعاليات ثقافية متنوعة.
كتب الكاتب رواية جديدة تحكي قصة القرية قبل خمسين عاماً بأسلوب بسيط.

$ aranorm batchreport -f corpus.txt
Documents        : 5
Words / chars    : 57 / 342
Avg quality      : 85.22/100
Quality bands    : excellent 0 · good 5 · fair 0 · poor 0
Languages        : {'arabic': 5}
Dialect labels   : {'arabic': 5}
Avg readability  : 68.29
Spelling issues  : 0 (unique words: 55)
Recommendations  :
  - A significant share of texts is hard to read — shorten sentences and simplify vocabulary.
Summary          : Corpus: 5 text(s), 57 words, avg quality 85.2/100 (0 spelling issue(s)).

$ aranorm batchreport -f corpus.txt --json   # التقرير الكامل + صدى "texts"، للوكلاء
```

ملاحظة: أمر `aranorm batch` القائم مسبقاً هو **المطبّع الجماعي**
(تصدير CSV/JSON/JSONL) ويحتفظ بمعناه؛ وتقرير التحليل الشامل للمجموعة هو
`batchreport`.

## 8. وصفات

**بوابة استيعاب RAG.** ارفض المقاطع الرديئة قبل أن تلوّث المخزن:

```python
report = batch(chunks)
if report.quality_distribution.poor > 0 or report.spelling_issues_total > 0:
    print("run normalization + spelling pass first:", report.recommendations)
```

**مراقبة زحف.** مزيج السكربت لكل دفعة يخبرك متى انحرف مصدرٌ ما:

```python
print(batch(new_pages).language_distribution)  # {'arabic': 480, 'latin': 20}
```

**فضّل المكررات النظيفة.** ادمج مع حزمة المجموعة: `corpus()` للترددات،
و`batch()` لحكم الجودة، و`overlap()` لمرشّحي إزالة التكرار — الثلاثة
تقبل قائمة المستندات نفسها.

**حصة العربيزي.** ‏`dialect_distribution.get("arabizi", 0)` يعدّ نصوص
العربية اللاتينية حتى لو سمّاها `language_distribution` بعدها `latin`.

## 9. لوكلاء الذكاء الاصطناعي

- نداء واحد: `from aranorm import batch; report = batch(texts)`.
- ‏`report.to_json()` JSON مستقر — آمن للحفظ أو الإخراج.
- تطابق المحرك: `batch(texts).to_dict() == analyze_batch(texts).to_dict()`
  تعطي `True` — السطح والاختصار التحليلي القديم يتفقان تماماً.
- التحديد: نداءان لـ `batch()` على نفس المجموعة ينتجان `to_json()` متطابقاً
  بايت-بايت في أي عملية.
- مقابل سطر الأوامر: `aranorm batchreport -f file.txt --json` (مستند لكل
  سطر) يصدر الحمولة نفسها مع صدى `"texts"`.
- المجموعة الفارغة حكم صحيح (`texts_count == 0`) وليست استثناءً.
- الأخطاء مطبوعة النوع: `InvalidTextError` لنص مفرد أو عضو غير نصي.

## 10. الأسئلة الشائعة

**ما الفرق عن `corpus()`؟** ‏`corpus()` تستخرج إحصاءات مستوى الكلمات
(كثافة كلمات التوقف، جداول التردد، التفصيل لكل مستند). أما `batch()` فهي
حكم الجودة/الصحة: فئات الجودة المركّبة، مزيج السكربت، إجماليات الإملاء،
والتوصيات. استخدم كليهما على المجموعة نفسها — فهما تتشاركان أساس
`CorpusAnalyzer`.

**لماذا لا يظهر النص العربيزي `arabizi` في `language_distribution`؟**
لأن `language_distribution` بمستوى السكربت عمداً
(`arabic`/`latin`/`mixed`)؛ أما أوسام الكاشف الأدق (`arabizi` و`numeric`
و`unknown`) فتعيش في `dialect_distribution`.

**هل أمرر نصاً واحداً؟** نعم — لفّه: `batch([text])`. والنص المفرد مرفوض
لتفادي خطأ «التكرار على الأحرف» الكلاسيكي.

**هل هي محدَّدة؟** نعم. مفاتيح التوزيع تتبع ترتيب أول ظهور في النصوص،
و`top_issues` تُفرز بالنزول في العدد ثم أبجدياً، والأعداد العشرية
تُقرَّب بالطريقة نفسها في كل تشغيل.

**وماذا عن المجموعات الضخمة؟** المحرك خطي في حجم النص الكلي ويخصص فقط
التجميعات لكل نص؛ ومرحلة الإملاء تسيطر على زمن التشغيل للمجموعات الطويلة.
قسّم إلى دفعات من آلاف النصوص إن احتجت تقدماً بين النداءات.
