# التشخيص من نداء واحد — ‏`diagnose()`

**AraNorm الإصدار 1.27.0** · `diagnose()` · `Finding` · `DiagnoseResult` · سطر الأوامر `aranorm diagnose`

كل مسار عمل مع النصوص العربية يبدأ بالسؤال نفسه: *"ما الخلل في هذا النص، وماذا يجب أن أشغّل عليه؟"*. قبل الإصدار 1.27.0 كانت الإجابة تتطلب قراءة التوثيق واختيار الـ preset من بين أكثر من 20 حقلاً إعدادياً يدوياً. واجهة التشخيص من نداء واحد تجيب بدالة واحدة: ‏`diagnose(text)` تفحص النص الخام، تسرِد كل مشكلة تجدها كـ `Finding`، وتعيد نداء `normalize(...)` جاهزاً للّصق — **مُتحقَّقاً منه على المحرك الحقيقي قبل إعادته**.

> **133 تصديراً عاماً مسمى** · 20 نوعاً من المشاكل · كشف نقي + توصية مُتحقَّقة · حلقة *تشخيص ← تطبيع ← إعادة تشخيص نظيفة* صادقة في كل نداء · التكلفة النموذجية ≈ 0.54 ملّي ثانية

---

## المحتويات

1. [لماذا واجهة تشخيص](#1-لماذا-واجهة-تشخيص)
2. [البدء السريع](#2-البدء-السريع)
3. [أنواع المشاكل العشرون](#3-أنواع-المشاكل-العشرون)
4. [سجلّ Finding](#4-سجل-finding)
5. [سجلّ DiagnoseResult](#5-سجل-diagnoseresult)
6. [عقد التوصية المُتحقَّقة](#6-عقد-التوصية-المتحقق-ة)
7. [استثناء العربيزي](#7-استثناء-العربيزي)
8. [سطر الأوامر: ‏`aranorm diagnose`](#8-سطر-الأوامر-aranorm-diagnose)
9. [الأخطاء المحتملة](#9-الأخطاء-المحتملة)
10. [لوكلاء الذكاء الاصطناعي](#10-لوكلاء-الذكاء-الاصطناعي)
11. [حالات الاستخدام](#11-حالات-الاستخدام)
12. [الأسئلة الشائعة](#12-الأسئلة-الشائعة)

---

## 1. لماذا واجهة تشخيص

- **السؤال الأول البديهي.** المطوّر (وأي مساعد ذكاء اصطناعي) الذي يستلم نصاً عربياً فوضوياً لا يعرف بعدُ: هل يحتاج `deep` أم `social_media` أم `handle_arabizi` أم لا شيء؟ التخمين الخاطئ يعني إما معالجة زائدة (تدمير رموز إنجليزية مقصودة) أو ناقصة (بقاء التطويل والتشكيل). ‏`diagnose()` تستبدل التخمين بقياس.
- **الكشف يعيد استخدام أنماط المحرك نفسها.** كل كاشف يستورد التعبير النمطي/طابع المحارف الذي يستخدمه المعالج المقابل (`URL_PATTERN` و`DIACRITICS` و`ALEF_VARIANTS` …)، فلا يمكن للتشخيص أن ينحرف عمّا يُصلحه التطبيع فعلاً.
- **التوصية مُتحقَّقة لا مقترَحة.** تُنفّذ `diagnose()` النداء الموصى به على النص ولا تعيد سوى توصية تُنتج نصاً نظيفاً عند إعادة التشخيص (`recommendation_verified=True`) — أو تُعلن بصدق أنها "أفضل جهد" عند انطباق الاستثناء الموثّق الوحيد (انظر [§7](#7-استثناء-العربيزي)).
- **تُكمل دورة الحياة.** ‏`diagnose` (ماذا أفعل؟) ← `normalize` (نفّذ) ← `explain` (ماذا حدث بالضبط؟) ← `compare`/`similarity` (هل تغيّر المعنى؟) — كل خطوة الآن واجهة نداء واحد.

## 2. البدء السريع

```python
from aranorm import diagnose

result = diagnose("أهـــلاً شلونك حبيبي؟ 😊")
result.is_clean
# False
result.recommendation
# 'normalize(text, preset="standard", clean_emojis=True)'
result.recommendation_verified
# True

for finding in result.findings:
    print(finding.kind, "x%d" % finding.count, "→", finding.remedy)
# diacritics x1 → preset=standard
# tatweel x3 → preset=standard
# alef_variants x1 → preset=standard
# emojis x1 → clean_emojis=True
```

تطبيق التوصية يزيل كل مشكلة قابلة للإصلاح:

```python
from aranorm import normalize

out = normalize("أهـــلاً شلونك حبيبي؟ 😊", preset="standard", clean_emojis=True)
out
# 'اهلا شلونك حبيبي?'

diagnose(out).is_clean
# True
```

والنص النظيف يُكتشف كذلك:

```python
result = diagnose("نص نظيف تماما")
result.is_clean
# True
result.recommendation
# 'text is already clean — no normalization changes flagged'
```

نُفِّذت المثال أعلاه على الحزمة المنشورة (1.27.0).

## 3. أنواع المشاكل العشرون

الأنواع القابلة للإصلاح (النداء الموصى به يزيلها):

| النوع | يكشف | العلاج |
| --- | --- | --- |
| `diacritics` | الحركات، التنوين، الشدة، علامات الضبط القرآنية | `preset=standard` |
| `tatweel` | محارف التطويل ـ | `preset=standard` |
| `alef_variants` | أ إ آ ٱ | `preset=standard` |
| `hamza_carriers` | مقاعد الهمزة ؤ ئ | `preset=standard` |
| `alef_maqsura` | الألف المقصورة ى | `preset=standard` |
| `non_ascii_digits` | الأرقام الهندية ٠-٩ والفارسية ۰-۹ | `preset=standard` |
| `presentation_forms` | محارف العرض/الليغاتشر (مثل ﷲ) | `preset=standard` |
| `repeated_chars` | تكرار حرف واحد 3 مرات فأكثر (تووووب) | `preset=deep` |
| `repeated_punctuation` | تكرار ترقيم مثل `!!!` و`؟؟` | `remove_extra_punctuation=True` |
| `urls` | روابط `https?://` و`www.` | `preset=standard` |
| `emails` | عناوين البريد الإلكتروني | `preset=standard` |
| `html` | شظايا الترميز `<tag>` | `preset=standard` |
| `mentions` | الإشارات `@user` | `clean_mentions=True` |
| `hashtags` | الوسوم `#hashtag` | `clean_hashtags=True` |
| `emojis` | محارف الإيموجي والرموز التصويرية | `clean_emojis=True` |
| `arabizi` | رموز لاتينية داخل نص عربي | `handle_arabizi=True` |
| `extra_whitespace` | مسافات مزدوجة، أسطر جديدة، جدولة، مسافات حدّية | `preset=standard` |

الأنواع الإخبارية (سياق لا عيوب — لا تُحتسب ضد `is_clean`):

| النوع | يكشف | ملاحظة |
| --- | --- | --- |
| `taa_marbuta` | حرف ة | الإعداد القياسي يحفظها؛ و`normalize_taa_marbuta=True` يطويها لأسلوب الفهرسة فقط |
| `latin_only` | نص بلا أي كتابة عربية | المكتبة تستهدف العربية؛ والكلمات اللاتينية تمرّ دون تغيير |
| `empty` | نص فارغ أو مسافات فقط | التطبيع يعيد نصاً فارغاً |

قاعدتا تفاعل تحفظان صدق النتائج:

- **تشغيلات التطويل لا تُطلق `repeated_chars`.** معالج التطويل يزيل التشغيلة كاملة قبل أن يراها معالج تقليل التكرار، فتُبلَّغ تشغيلة ـ كمشكلة `tatweel` وحدها.
- **الرموز اللاتينية داخل الروابط والبريد والإشارات والوسوم وHTML يعود ملكيتها لأنواعها الخاصة.** ‏`diagnose("زوروا https://example.com أو")` تُبلِّغ `urls` — لا `arabizi` لاسم النطاق.

## 4. سجلّ Finding

كل مشكلة هي dataclass مجمّدة بستة حقول مستقرة:

```python
from aranorm import diagnose

result = diagnose("أهـــلاً شلونك حبيبي؟ 😊")
f = result.findings[1]
f.kind
# 'tatweel'
f.fixable
# True
f.count
# 3
f.example
# 'أهـــلاً شلون'
f.detail
# '3 tatweel/kashida elongation character(s) (ـ); the standard preset removes them'
f.remedy
# 'preset=standard'
f.to_dict()
# {'kind': 'tatweel', 'fixable': True, 'count': 3, 'example': 'أهـــلاً شلون',
#  'detail': '3 tatweel/kashida elongation character(s) (ـ); the standard preset removes them',
#  'remedy': 'preset=standard'}
```

- ‏`example` هو أول ظهور مع 10 محارف سياق من كل جهة — حتمي عبر التشغيلات.
- ‏`detail` جملة إنجليزية مقروءة تتضمن أي تحذير (تحذير العربيزي يسكن هنا، انظر [§7](#7-استثناء-العربيزي)).
- ‏`remedy` هو علم/الـ preset المعالج بدقة؛ سلسلة فارغة للأنواع الإخبارية.

## 5. سجلّ DiagnoseResult

```python
from aranorm import diagnose

result = diagnose("أهـــلاً شلونك حبيبي؟ 😊")
result.text                       # المُدخل دون تغيير
result.findings                   # tuple من Finding بترتيب مستقر
result.has_arabic                 # True
result.is_clean                   # False — لا مشاكل قابلة للإصلاح؟
result.fixable_findings           # tuple بمشاكل الإصلاح الأربع
result.informational_findings     # tuple (هنا: فارغ)
result.recommended_preset         # 'standard'
result.recommended_overrides      # {'clean_emojis': True}
result.recommendation             # 'normalize(text, preset="standard", clean_emojis=True)'
result.recommendation_verified    # True
result.to_json()
# '{"text": "أهـــلاً شلونك حبيبي؟ 😊", "has_arabic": true, ...}'
```

‏`to_dict()` / `to_json()` صديقتان للوكلاء: ترتيب مفاتيح مستقر، JSON بـ `ensure_ascii=False`، وكل حقل قيمة JSON خام.

## 6. عقد التوصية المُتحقَّقة

التوصية **عقد مُتحقَّق في كل نداء**:

1. تُجري `diagnose()` الكشف وتحسب التوصية (preset أساس + تجاوزات للأنواع التي تتركها الـ presets المدمجة موطَّنة).
2. تُنفِّذ نداء `normalize(...)` الموصى به على المحرك الحقيقي لهذا المُدخل بالذات.
3. تُعيد الكشف النقي على المُخرَج. إن بقيت مشاكل قابلة للإصلاح وكان الـ preset هو `standard`، تصعَّد إلى `preset="deep"` (الحالة الوحيدة: طيّ متغيرات الألف/مقاعد الهمزة المتجاورة إلى تشغيلات حرفية تحتاج معالج تقليل التكرار) وتتحقق مرة أخرى.
4. تُبلِّغ النتيجة `recommendation_verified=True` فقط عندما يعيد المُخرَج النهائي تشخيصاً نظيفاً.

```python
from aranorm import diagnose, normalize

result = diagnose("أإآٱ ى ؤئ")
result.recommended_preset
# 'deep'   ← تصعيد: طيّ أ إ آ ٱ ينتج اااا ويحتاج deep
result.recommendation
# 'normalize(text, preset="deep")'
result.recommendation_verified
# True

normalize("أإآٱ ى ؤئ", preset="deep")
# 'اا ي ءء'
diagnose("اا ي ءء").is_clean
# True
```

بذلك يستطيع الوكيل السلسلة دون إعادة فحص:

```python
result = diagnose(text)
if result.recommendation_verified:
    clean = normalize(text, preset=result.recommended_preset, **result.recommended_overrides)
    # diagnose(clean).is_clean مضمونة True
```

بطارية العقد (كل نوع مشكلة، النص الفارغ/المسافات، النص اللاتيني، منشور التواصل الكامل) مقفولة في مجموعة الاختبارات: ‏`diagnose(normalize(text, **rec)).is_clean == recommendation_verified` لكل حالة.

## 7. استثناء العربيزي

معالج العربيزي يُرحِّل الرموز اللاتينية محرفاً محرفاً؛ والحروف خارج جدوله (`o` و`u` و`g` و`p` و`c` و`v` و`q` و`x` و`z` …) تنجو من الترحيل، والأرقام اللاتينية 2-9 تُحوَّل إلى حروف عربية. للنصوص الحاوية لهذه الرموز لا تستطيع التوصية ضمان تشخيص نظيف — فتقولها `diagnose()` بصراحة:

```python
from aranorm import diagnose, normalize

result = diagnose("أهلاً شلونك 2na bsokra حبيبي")
result.recommendation
# 'normalize(text, preset="standard", handle_arabizi=True)'
result.recommendation_verified
# False          ← بصراحة: 'bsokra' تحوي 'o' التي تنجو

normalize("أهلاً شلونك 2na bsokra حبيبي", handle_arabizi=True)
# 'اهلا شلونك ءنا بسoكرا حبيبي'     ← 'o' نجت
```

حقل `detail` لمشكلة `arabizi` يحذّر من السلوكين معاً *قبل* تنفيذ النداء. ومن أراد التخلص من البقايا عليه إضافة `remove_english=True` بوعي — خيار مدمِّر موثَّق لن يجريه المحرك بصمت بالنيابة عنك.

## 8. سطر الأوامر: ‏`aranorm diagnose`

```console
$ aranorm diagnose "أهلاً 7abibi شلونك 😄"
Findings       : 4 total (4 fixable, 0 informational)
Clean          : no
Arabic content : yes
Recommendation : normalize(text, preset="standard", handle_arabizi=True, clean_emojis=True)
  - [fixable] diacritics x1: 1 diacritical mark(s) — harakat, tanwin, shadda, Quranic annotation; the standard preset removes them (remove_diacritics=True is the default)
      example: 'أهلاً 7abibi شل'
      remedy : preset=standard
  - [fixable] alef_variants x1: 1 alef variant(s) among أ إ آ ٱ; the standard preset folds them to bare alef (ا)
      example: 'أهلاً 7abib'
      remedy : preset=standard
  - [fixable] emojis x1: 1 emoji/pictograph code point(s); the standard preset keeps them — pass clean_emojis=True to remove
      example: 'ibi شلونك 😄'
      remedy : clean_emojis=True
  - [fixable] arabizi x1: 1 Latin/Arabizi token(s) inside Arabic text (e.g. 7abibi); handle_arabizi=True transliterates them to Arabic — designed for chat Arabizi: it also maps Latin digits 2-9 to Arabic letters, so review digit-bearing text first
      example: '7abibi'
      remedy : handle_arabizi=True
```

والمخرج الآلي للوكلاء:

```console
$ aranorm diagnose "جميلة المدينة" --json
{
  "text": "جميلة المدينة",
  "has_arabic": true,
  "is_clean": true,
  "finding_count": 1,
  "fixable_count": 0,
  "informational_count": 1,
  "findings": [
    {
      "kind": "taa_marbuta",
      "fixable": false,
      "count": 2,
      "example": "جميلة المدينة",
      "detail": "2 taa marbuta character(s) (ة); the standard preset keeps them — pass normalize_taa_marbuta=True only for search/index-style folding (ة→ه)",
      "remedy": ""
    }
  ],
  "recommended_preset": "standard",
  "recommended_overrides": {},
  "recommendation": "text is already clean — no normalization changes flagged",
  "recommendation_verified": true
}
```

مصادر المُدخل وفق عُرف المكتبة: نص موضعي، أو `--file/-f` (الملفات المفقودة تُبلَّغ `Error: file not found: …` على stderr مع مخرج 1)، أو stdin عند غياب النص.

## 9. الأخطاء المحتملة

| الحالة | الاستثناء | الرسالة |
| --- | --- | --- |
| `diagnose(123)` | `InvalidTextError` | `text must be str, got int` |
| `diagnose(None)` | `InvalidTextError` | `text must be str, got NoneType` |
| `--file` مفقود | مخرج 1 | `Error: file not found: …` (stderr) |

السلاسل الفارغة مُدخل صالح وتُشخَّص بمشكلة إخبارية واحدة `empty`. لا توجد حالة "فشل تشخيص": كل مُدخل `str` يُنتج `DiagnoseResult`.

## 10. لوكلاء الذكاء الاصطناعي

واجهة التشخيص مصمَّمة كخطوة *التوجيه* في عدّة الوكيل:

```python
from aranorm import diagnose, normalize, explain_normalization

def clean_arabic(text: str) -> str:
    """الموجِّه: تشخيص ← تطبيق ← شرح في مسار واحد."""
    report = diagnose(text)
    if not report.recommendation_verified and report.findings:
        # فقط استثناء العربيزي الموثَّق يصل هنا.
        pass  # اعرض تفاصيل المشاكل على المستخدم ودعه يختار
    out = normalize(text, preset=report.recommended_preset, **report.recommended_overrides)
    trace = explain_normalization(out, preset=report.recommended_preset)
    return trace.final_text
```

JSON وجهاً للوكلاء بنداء واحد: ‏`diagnose(text).to_json()` أو `aranorm diagnose --json`. ويُدرج بيان القدرات الواجهة:

```python
from aranorm import capabilities
[c.summary for c in capabilities().cli if c.name == "diagnose"]
# ['Diagnose Arabic text: flag issues and recommend a normalization call']
```

قواعد قرار يمكن للوكيل اتباعها:

- ‏`is_clean=True` ← لا يحتاج النص شيئاً؛ مُرِّره كما هو.
- ‏`recommendation_verified=True` ← طبِّق التوصية حرفياً؛ المُخرَج مضمون التشخيص النظيف.
- ‏`recommendation_verified=False` ← استثناء العربيزي فقط؛ اقرأ حقل `detail` لمشكلة `arabizi` وقرّر (ترجمة أولى، أو إضافة `remove_english=True`، أو إبقاء الرموز اللاتينية).

## 11. حالات الاستخدام

- **بوابة جودة قبل الإدخال.** شغّل `diagnose()` على عيّنة من المجموعة؛ أنواع المشاكل تقرير توزيع رخيص (كم تطويلاً؟ كم رابطاً؟ كم عربيزياً؟).
- **إدخال محادثات/تواصل اجتماعي.** نصوص التواصل تُشخَّص إلى mentions + hashtags + emojis + arabizi؛ والتوصية تجمِّع طقم التجاوزات الدقيق بدل التخمين.
- **فهرسة البحث.** عندما تسيطر مشاكل `taa_marbuta` و`alef_variants` يريد مسار الفهرسة طيّ `normalize_taa_marbuta=True` — والمشكلة الإخبارية تسمّي ذلك العلم صراحةً.
- **تدقيق CI للمحتوى العربي.** ‏`aranorm diagnose --file page.txt --json` في CI يُسقط البناء عندما `fixable_count > 0` لمحتوى يجب أن يكون مُطبَّعاً مسبقاً.

## 12. الأسئلة الشائعة

**س: هل تعدّل `diagnose()` النص؟**
لا. الكشف نقي؛ والتحقق الداخلي وحده يشغّل المحرك على نسخة من المُدخل، ويُعاد المُدخل بلا مساس في `result.text`.

**س: لماذا يوصي النص الحاوي `أهـــلاً` بـ `standard` بينما `أإآٱ ى ؤئ` بـ `deep`؟**
طيّ متغيرات الألف المتجاورة ينتج `اااا` — تشغيلة يحتاج معالج تقليل التكرار لتقليصها، وهو ضمن `deep`. يلتقط التحقق في كل نداء هذه الحالة ويصعّد تلقائياً.

**س: لماذا تُبلَّغ `ة` دون إزالتها؟**
التاء المربوطة إملاءً صحيحاً؛ وطيّها إلى `ه` خيار بأسلوب الفهرسة. المشكلة إخبارية وتسمّي العلم الدقيق (`normalize_taa_marbuta=True`) لمن يريد الطي.

**س: هل `diagnose()` حتمية؟**
نعم — المُدخل نفسه يعطي المشاكل نفسها، والتوصية نفسها، وعلامة التحقق نفسها، وJSON متطابقاً بايتياً.

**س: ما علاقة هذا بـ `explain`؟**
‏`diagnose` تعمل *قبل* التطبيع (ماذا أفعل؟)؛ و`explain` تعيد التشغيل *بعد* (ماذا فعل كل معالج بالضبط؟). تشتركان في المحرك نفسه، فلا يمكن لمخرجاتهما الاختلاف.

**س: ما كلفة الأداء؟**
الكشف مسوحات regex/طوابع على المُدخل؛ والتحقق يضيف تشغيلة pipeline واحدة. قياساً على العجلة المنشورة: ≈0.54 ملّي ثانية للنداء على جملة تواصل مختلطة (متوسط 50 تشغيلة).
