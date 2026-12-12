# الاستخراج من نداء واحد — ‏`extract()`

**AraNorm الإصدار 1.28.0** · `extract()` · `ExtractResult` · `ExtractedEntity` · سطر الأوامر `aranorm extract`

كل خط معالجة يغذّي أدواتاً لاحقة يحتاج عكس التطبيع: ليس *إزالة* الروابط والإيموجي والوسوم ورموز العربيزي، بل *سحبها خارجاً* كسجلات مهيكلة. قبل الإصدار 1.28.0 كان ذلك يتطلب كتابة تعابير نمطية يدوياً والأمل في تطابقها مع ما يزيله المحرك فعلاً. واجهة الاستخراج من نداء واحد تسدّ الفجوة بدالة واحدة تعيد استخدام **الأنماط نفسها التي تستخدمها المعالجات و`diagnose()`**، فما يجده `extract()` هو بالبناء ما كان المحرك سيزيله::

    from aranorm import extract

    result = extract("راسلني على info@site.com أو زر https://site.com #تقنية")
    result.count          # 3
    for entity in result.entities:
        print(entity.kind, entity.value, entity.start, entity.end)

> **137 تصديراً عاماً مسمى** · 8 أنواع كيانات · كشف نقي حتمي (بلا حالة خط) · متمايز بالبناء — كل محرف يُطالب به نوع واحد على الأكثر · التكلفة النموذجية أقل من 1 ملّي ثانية

---

## المحتويات

1. [لماذا واجهة استخراج](#1-لماذا-واجهة-استخراج)
2. [البدء السريع](#2-البدء-السريع)
3. [الأنواع الثمانية وقواعد الملكية](#3-الأنواع-الثمانية-وقواعد-الملكية)
4. [سجلّ ExtractedEntity](#4-سجل-extractedentity)
5. [سجلّ ExtractResult](#5-سجل-extractresult)
6. [التصفية حسب النوع](#6-التصفية-حسب-النوع)
7. [سطر الأوامر: ‏`aranorm extract`](#7-سطر-الأوامر-aranorm-extract)
8. [الأخطاء المحتملة](#8-الأخطاء-المحتملة)
9. [‏extract() مقابل diagnose() مقابل المعالجات](#9-extract-مقابل-diagnose-مقابل-المعالجات)
10. [لوكلاء الذكاء الاصطناعي](#10-لوكلاء-الذكاء-الاصطناعي)
11. [حالات الاستخدام](#11-حالات-الاستخدام)
12. [الأسئلة الشائعة](#12-الأسئلة-الشائعة)

---

## 1. لماذا واجهة استخراج

- **الاستخراج هو النصف الآخر من التنظيف.** خطوط معالجة وسائل التواصل وتذاكر الدعم تحتاج الاتجاهين باستمرار: إبقاء النص *مع* إبقاء الروابط أيضاً (لمختصرات الروابط، والتحليلات، والردود). حتى الآن كانت الأنماط تعيش داخل المعالجات — صحيحة لكن غير مكشوفة كبيانات.
- **الأنماط هي أنماط المحرك نفسها.** كل كاشف يستورد التعبير النمطي نفسه الذي يستخدمه المعالج المقابل (`URL_PATTERN` و`EMAIL_PATTERN` و`HTML_PATTERN` و`MENTION_PATTERN` و`HASHTAG_PATTERN` و`ARABIZI_WORD_PATTERN` من `aranorm.utils.patterns`) ومصنّف الإيموجي من `EmojiProcessor` نفسه. إن تغيّر تعريف المحرك لـ«الرابط» يوماً ما، تغيّر الاستخراج معه — بلا انحراف أبداً.
- **متمايز بالبناء.** قواعد الملكية (§3) تضمن أن كل محرف يُطالب به نوع واحد على الأكثر، فمجاميع `len()` وحسابات الإزاحات دقيقة دائماً — والنتائج حتمية: مدخل واحد مخرج واحد، بلا أختام زمنية ولا عشوائية.
- **تُكمل دورة النداء الواحد.** ‏`diagnose` (ما الخلل؟) ← `extract` (ما الذي بداخله؟) ← `normalize` (نفّذ) ← `explain` (ماذا حدث؟) ← `compare`/`similarity` (هل تغيّر المعنى؟).

## 2. البدء السريع

```python
from aranorm import extract

result = extract("راسلني على info@site.com أو زر https://site.com #تقنية")
result.count
# 3
result.kinds_found
# ('urls', 'emails', 'hashtags')

for entity in result.entities:
    print(entity.kind, repr(entity.value), entity.start, entity.end)
# emails 'info@site.com' 11 24
# urls 'https://site.com' 31 47
# hashtags '#تقنية' 48 54
```

الأرقام تعود قابلة للطي إلى ASCII عبر `ascii_value`، ورموز العربيزي كيانات من الدرجة الأولى:

```python
from aranorm import extract

extract("السعر ٥٦ ريالاً")["numbers"][0].ascii_value
# '56'
extract("تواصل @admin يا 7abibi").filter("arabizi")[0].value
# '7abibi'
```

النص الفارغ (أو النص الخاوٍ من كل ما يمكن استخراجه) صالح ويعطي نتيجة فارغة — ليس خطأ أبداً:

```python
from aranorm import extract

extract("نص عربي صافٍ").is_empty
# True
extract("").count
# 0
```

## 3. الأنواع الثمانية وقواعد الملكية

‏`EXTRACT_KINDS` هو الصف الثابت للأنواع الثمانية بترتيب أولوية الكشف:

```python
from aranorm import EXTRACT_KINDS

EXTRACT_KINDS
# ('urls', 'emails', 'html', 'mentions', 'hashtags', 'emojis', 'arabizi', 'numbers')
```

يجري الكشف في أربع طبقات أولوية؛ وكل طبقة لا تطالب إلا بالمحارف غير المطالب بها:

1. **الأنواع البنيوية تملك نطاقات أنماطها** — ‏`urls` و`emails` و`html` و`mentions` و`hashtags` تمسح بأنماط المعالجات وتطالب بكل تطابق بما يحتويه (فالأرقام داخل `http://a.io/2026` ملك للرابط لا لـ`numbers`).
2. **`emojis`** — محارف الإيموجي خارج كل النطاقات البنيوية.
3. **`arabizi`** — رموز لاتينية *داخل نص عربي* خارج كل النطاقات المطالب بها (التعريف نفسه الذي تستخدمه واجهة التشخيص). والرمز يحفظ أرقامه: ‏`7abibi` كيان عربيزي واحد، لا رقم مع كلمة.
4. **`numbers`** — سلاسل أرقام (ASCII أو هندية-عربية أو فارسية) خارج كل النطاقات المطالب بها.

نتيجتان تستحقان المعرفة:

```python
from aranorm import extract

# الأرقام داخل الرابط تتبع الرابط — كيان واحد لا اثنان
extract("زر http://a.io/2026 اليوم").count
# 1

# الوسم المحتوي إيموجياً يطالب به الوسم أولاً
extract("الوسم #تقنية😊 اليوم").kinds_found
# ('hashtags',)
```

## 4. سجلّ ExtractedEntity

كل كيان سجلّ dataclass جامد:

| الحقل | المعنى |
|---|---|
| `kind` | أحد `EXTRACT_KINDS` — معرّف ثابت |
| `value` | النص المتطابق تماماً (الوسوم تتضمن `#` الافتتاحية، والإشارات `@`) |
| `start` | إزاحة أول محرف في النص الأصلي |
| `end` | إزاحة ما بعد آخر محرف — `text[start:end] == value` صادقة دائماً |
| `context` | مقتطف حتمي ±10 محارف من النص الأصلي |

‏`ascii_value` راحةُ طيّ كل رقم هندي-عربي/فارسي إلى ASCII (‏`٥٦` ← `56`)؛ فكيانات الأرقام تُسلطَل دائماً إلى ASCII عبره. وكل سجل له `to_dict()` لمخرج قابل للتحويل إلى JSON:

```python
from aranorm import extract

entity = extract("سجل: user@corp.net")["emails"][0]
entity.to_dict()
# {'kind': 'emails', 'value': 'user@corp.net', 'start': 5, 'end': 18,
#  'context': 'سجل: user@corp.net'}
```

## 5. سجلّ ExtractResult

يعيد `extract()` سجلّ `ExtractResult` جامداً:

| العضو | المعنى |
|---|---|
| `text` | النص المصدر دون تغيير |
| `entities` | كل كيان، مرتّباً بـ`start` (والتعادل بـ`end` ثم `kind`) |
| `count` | ‏`len(entities)` |
| `is_empty` | ‏`True` عندما لا شيء يُوجد |
| `kinds_found` | الأنواع الواقعة فعلاً بترتيب `EXTRACT_KINDS` الثابت |
| `filter(kind)` | كيانات نوع واحد بترتيب المستند |
| `by_kind()` | قاموس `{kind: entities}` مجمّع، بمفاتيح بترتيب ثابت |
| `result[i]` | فهرسة عددية — ‏`result[0]` أول كيان |
| `result["emails"]` | سكر اسم النوع — بمثابة `filter("emails")` |
| `iter(result)` | يكرر كل كيان بترتيب المستند؛ و`len(result)` هو العدد |
| `"emails" in result` | ‏`True` عند وجود كيان واحد على الأقل من ذلك النوع |
| `to_dict()` / `to_json()` | قاموس بسيط / سلسلة JSON (‏`ensure_ascii=False`) |

```python
from aranorm import extract

result = extract("النص <b>عريض</b> جداً 😊")
len(result)
# 3
result[0].kind
# 'html'
result.by_kind().keys()
# dict_keys(['html', 'emojis'])
```

## 6. التصفية حسب النوع

مرّر أسماء الأنواع موضعياً لاستخراج ما تحتاجه فقط. الأسماء المجهولة ترفع `ConfigurationError`؛ والأسماء المكررة تُجدَّد؛ وتمرير الأنواع الثمانية كلها يعادل النداء الافتراضي تماماً:

```python
from aranorm import extract

emails_and_numbers = extract("راسل a@b.com أو زر https://x.y في 2026", "emails", "numbers")
[(e.kind, e.value) for e in emails_and_numbers]
# [('emails', 'a@b.com'), ('numbers', '2026')]
```

```python
from aranorm import extract, EXTRACT_KINDS

a = extract("راسل a@b.com في 2026")
b = extract("راسل a@b.com في 2026", *EXTRACT_KINDS)
a.to_dict() == b.to_dict()
# True
```

## 7. سطر الأوامر: ‏`aranorm extract`

```console
$ aranorm extract "راسلني على info@site.com أو زر https://site.com #تقنية"
Entities : 3
  urls:
    'https://site.com' @ [31:47]
      context: 'com أو زر https://site.com #تقنية'
  emails:
    'info@site.com' @ [11:24]
      context: 'اسلني على info@site.com أو زر htt'
  hashtags:
    '#تقنية' @ [48:54]
      context: '/site.com #تقنية'
```

- `--file` / ‏`-f PATH` — قراءة النص من ملف (ملف مفقود ← خطأ على stderr وكود خروج 1)؛ وبلا نص ولا ملف يقرأ الأمر stdin.
- `--kinds` / ‏`-k urls,emails` — تصفية بفواصل (الأنواع نفسها ورسالة `ConfigurationError` نفسها كالواجهة البرمجية عند اسم مجهول).
- `--json` — مخرج قابل للقراءة آلياً (‏`to_dict()`)، للوكلاء ولأنابيب الصدفة.

```console
$ aranorm extract "السعر ٥٦ ريالاً والوزن ٧٥ كغم" -k numbers
Entities : 2
  numbers:
    '٥٦' @ [6:8]
      context: 'السعر ٥٦ ريالاً وا'
    '٧٥' @ [23:25]
      context: 'اً والوزن ٧٥ كغم'
```

```console
$ echo "سجل: user@corp.net — http://a.io/x" | aranorm extract
Entities : 2
  urls:
    'http://a.io/x' @ [21:34]
      context: 'orp.net — http://a.io/x'
  emails:
    'user@corp.net' @ [5:18]
      context: 'سجل: user@corp.net — http://'
```

## 8. الأخطاء المحتملة

| الحالة | الاستثناء | الرسالة |
|---|---|---|
| ‏`text` ليس `str` | `InvalidTextError` | يسمّي النوع المستلم |
| نوع مجهول في `*kinds` أو في `filter()` | `ConfigurationError` | يسرد الأنواع الصالحة كلها |
| نص فارغ | — | صالح؛ نتيجة فارغة، ليس خطأ أبداً |
| ملف CLI غير موجود | كود خروج 1 | ‏`Error: file not found: …` على stderr |

```python
from aranorm import extract
from aranorm.exceptions import ConfigurationError, InvalidTextError

extract(42)
# InvalidTextError: text must be a str, got int
extract("نص", "bogus")
# ConfigurationError: unknown extraction kind: 'bogus' (valid kinds: urls, emails, html, mentions, hashtags, emojis, arabizi, numbers)
```

## 9. ‏extract() مقابل diagnose() مقابل المعالجات

| | `diagnose()` | `extract()` | المعالجات |
|---|---|---|---|
| السؤال المجاب | ما الخلل في هذا النص؟ | ما المُهيكل الموجود بداخله؟ | ماذا سيصبح النص؟ |
| يعيد | أنواع `Finding` + توصية `normalize(...)` مُتحقَّقة | سجلات `ExtractedEntity` متمايزة بإزاحات | نصاً جديداً + ‏`NormalizationResult` |
| يشارك | الأنماط/طوابع المحارف نفسها | الأنماط/طوابع المحارف نفسها | تملك الأنماط |
| منذ | 1.27.0 | 1.28.0 | 1.0.0 |

لا يمكن للأسطح الثلاثة أن تختلف: ‏`diagnose` يعلّم رابطاً لأن المعالج سيزيله؛ و`extract` يعيد ذلك الرابط لأن `URL_PATTERN` نفسه وجده؛ و`normalize(preset="social_media")` يزيله. وإن احتجت «نصاً نظيفاً + المُزالَيات» فهذا `extract(text)` + ‏`normalize(text, preset="social_media")` — نداءان، صفر انحراف بينهما.

## 10. لوكلاء الذكاء الاصطناعي

- **استيراد واحد ونداء واحد:** ‏`from aranorm import extract` ← ‏`extract(text, *kinds)`. الأنواع الممكنة: `urls` و`emails` و`html` و`mentions` و`hashtags` و`emojis` و`arabizi` و`numbers` (و`EXTRACT_KINDS` هو الصف المرجعي).
- **الإزاحات حقيقية:** ‏`text[start:end] == value` لكل كيان؛ ابنِ المُبرِزات وطبقات التعليق دون إعادة مطابقة.
- **JSON في كل مكان:** ‏`result.to_json()` في بايثون، و`aranorm extract "…" --json` في الصدفة — كلاهما يصدر البنية نفسها (`text` و`count` و`kinds_found` و`entities[]`).
- **حتمي:** مدخل واحد ← مخرج واحد في كل مرة؛ آمن للتثبيت في الاختبارات.
- **قابلية الاكتشاف:** ‏`aranorm capabilities --json` يسرد أنواع الاستخراج وهذا الدليل؛ و`llms-full.txt` يحتوي النص الكامل لهذه الصفحة.

## 11. حالات الاستخدام

- **تحليلات وسائل التواصل:** احفظ نص المنشور *و* الوسوم والإشارات والإيموجي والروابط كأعمدة مهيكلة للوحة التحكم.
- **تذاكر الدعم:** اسحب الإيميلات وأرقام الطلبات (‏`٥٦` ← `56` عبر `ascii_value`) قبل توجيه التذكرة.
- **تهيئة RAG:** استخرج `arabizi` و`numbers` لتقرير الترحيل أو طيّ الأرقام لكل مقطع.
- **تمهيد للإشراف:** نطاقات HTML والروابط تُطالَب أولاً، فلا يمكن لعدّ الكيانات أن يحتسب مرتين محتوى داخل الروابط.
- **نظافة مجموعات البيانات:** تحقق أن المدون عربي خالص بالتأكيد من `extract(line, "arabizi").is_empty` — ‏`arabizi` هو نوع اللاتيني-داخل-العربي؛ أما المستندات اللاتينية الخالصة فيبلّغ عنها اكتشاف `latin_only` الاستشاري في `diagnose()`.

## 12. الأسئلة الشائعة

**هل يعدّل `extract` النص؟** أبداً — ‏`result.text` هو المدخل دون تغيير؛ الاستخراج كشف نقي.

**لماذا `7abibi` عربيزي و`2026` رقم؟** قواعد الملكية (§3): رموز العربيزي تطالب بأرقامها؛ وسلاسل الأرقام المستقلة هي `numbers`.

**هل تعود الوسوم مع `#`؟** نعم — ‏`value` يتضمن `#` الافتتاحية (والإشارات `@`)، وهو بالضبط النطاق الذي يزيله المعالج.

**هل يعمل على نص لاتيني أو إنجليزي خالص؟** الأنواع البنيوية والإيموجي والأرقام نعم. أما `arabizi` فيتطلب سياقاً عربياً بالتعريف (لاتيني *داخل* نص عربي) — استخدم اكتشاف `latin_only` في `diagnose()` لكشف المستندات اللاتينية كلياً.

**هل يمكن لمحرف واحد أن يظهر في كيانين؟** لا — متمايز بالبناء (§3)؛ كل محرف يُطالب به نوع واحد على الأكثر.

**من أين تأتي الأنماط؟** من `aranorm.utils.patterns` و`EmojiProcessor` — الكائنات نفسها التي تستخدمها المعالجات و`diagnose()`، فلا يمكن للاستخراج أن ينحرف عمّا يزيله المحرك.

**هل هو سريع؟** الكشف مسح نقي بأنماط/طوابع محارف بلا بناء خط — أقل بكثير من ملّي ثانية للنصوص الاجتماعية النموذجية.
