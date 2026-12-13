# الإخفاء من نداء واحد — ‏`redact()`

**AraNorm الإصدار 1.29.0** · `redact()` · `RedactResult` · `RedactedToken` · سطر الأوامر `aranorm redact`

كل خط معالجة يشارك نصوصه مع أطراف خارجية يحتاج التوأم الخصوصي للاستخراج: ليس *إيجاد* البريد والروابط والإشارات والوسوم، بل *حجبها* قبل وصول النص إلى مخزن سجلات أو متجر تدريب أو مطالبة نموذج لغوي. قبل الإصدار 1.29.0 كان ذلك يعني تركيب `re.sub` بعد منطق كشف مكتوب يدوياً والأمل في اتفاق الاثنين. واجهة الإخفاء من نداء واحد تسدّ الفجوة بدالة واحدة **تفوّض الكشف إلى `extract()` — أنماط المحرك نفسها — وتزرع وسوماً مستقرة صديقة للذكاء الاصطناعي فوق كل مطابقة**::

    from aranorm import redact

    result = redact("راسلني على info@site.com أو زر https://site.com #تقنية 😊")
    result.redacted      # 'راسلني على [EMAIL] أو زر [URL] [HASHTAG] [EMOJI]'
    result.count         # 4
    result.tokens[0].original   # 'info@site.com'
    result.tokens[0].token      # '[EMAIL]'

> **141 تصديراً عاماً مسمى** · 8 أنواع قابلة للحجب · صفر انحراف عن `extract()` بالبناء · لحاف حتمي بتمريرة واحدة · قابل للاسترداد من قائمة الوسوم · التكلفة النموذجية أقل من 1 ملّي ثانية

---

## المحتويات

1. [لماذا واجهة إخفاء](#1-لماذا-واجهة-إخفاء)
2. [البدء السريع](#2-البدء-السريع)
3. [قاموس الوسوم الافتراضي](#3-قاموس-الوسوم-الافتراضي)
4. [لماذا وسوم أنواع بدل التمحيص](#4-لماذا-وسوم-أنواع-بدل-التمحيص)
5. [مفتاحا التحكم: ‏`replacement` و`tokens`](#5-مفتاحا-التحكم-replacement-وtokens)
6. [سجلّا RedactedToken وRedactResult](#6-سجل-redactedtoken-وسجل-redactresult)
7. [التصفية حسب النوع](#7-التصفية-حسب-النوع)
8. [‏`extract(...).redact()` — الشكل المنهجي](#8-extractredact--الشكل-المنهجي)
9. [سطر الأوامر: ‏`aranorm redact`](#9-سطر-الأوامر-aranorm-redact)
10. [الأخطاء المحتملة](#10-الأخطاء-المحتملة)
11. [عقد قابلية الاسترداد](#11-عقد-قابلية-الاسترداد)
12. [لوكلاء الذكاء الاصطناعي](#12-لوكلاء-الذكاء-الاصطناعي)
13. [حالات الاستخدام](#13-حالات-الاستخدام)
14. [الأسئلة الشائعة](#14-الأسئلة-الشائعة)

---

## 1. لماذا واجهة إخفاء

- **الحجب هو الصورة المرآتية للاستخراج.** خطوط تذاكر الدعم ومحادثات مفرّغة ومجموعات مراجعات وأرشيفات سجلات تحتاج كلها الكشف نفسه الذي يوفره `extract()`، لكن للغرض المعاكس: إبقاء النص وإسقاط المقاطع الحساسة. حتى 1.29.0 كان على المستدعي أن يعيد بناء هذه العملية بنفسه.
- **صفر انحراف بالبناء.** ‏`redact()` تستدعي `extract()` داخلياً — الأنماط نفسها التي تستخدمها المعالجات (`URL_PATTERN` و`EMAIL_PATTERN` و`HTML_PATTERN` و`MENTION_PATTERN` و`HASHTAG_PATTERN` و`ARABIZI_WORD_PATTERN` مع مصنّف `EmojiProcessor`). إن تغيّر تعريف المحرك لـ«الرابط» يوماً ما، تغيّر الإخفاء معه. لا يوجد مسار كشف ثانٍ يخالف الأول.
- **مقاطع متمايزة وتمريرة حتمية واحدة.** الكيانات تخرج من `extract()` مرتبة وغير متقاطعة (كل محرف يُطالب به نوع واحد على الأكثر — الأرقام داخل رابط تُنسب للرابط؛ و`7abibi` وسم عربيزي واحد لا رقم مع كلمة)، فاللحاف تمريرة واحدة من اليسار إلى اليمين بحساب إزاحات دقيق.
- **إخفاء صديق للذكاء الاصطناعي.** الوسوم الافتراضية (`[EMAIL]` و`[URL]` وغيرها) تحفظ *نوع* ما أُزيل، فترى النماذج والتحليلات اللاحقة «بريد واحد ورابط واحد» — المعنى يبقى والقيم لا.

## 2. البدء السريع

```python
from aranorm import redact

# حجب كل ما يكشفه المحرك (الأنواع الثمانية كلها):
result = redact("راسلني على info@site.com أو زر https://site.com #تقنية 😊")
print(result.redacted)
# راسلني على [EMAIL] أو زر [URL] [HASHTAG] [EMOJI]
print(result.count)
# 4
print(result.kinds_redacted)
# ('urls', 'emails', 'hashtags', 'emojis')
for token in result.tokens:
    print(token.kind, "|", repr(token.original), "->", token.token, "| [", token.start, ":", token.end, "]")
# emails | 'info@site.com' -> [EMAIL] | [ 11 : 24 ]
# urls | 'https://site.com' -> [URL] | [ 31 : 47 ]
# hashtags | '#تقنية' -> [HASHTAG] | [ 48 : 54 ]
# emojis | '😊' -> [EMOJI] | [ 55 : 56 ]
```

كل إزاحة تحقق `result.text[token.start:token.end] == token.original` — القناع قابل للتدقيق بالكامل.

## 3. قاموس الوسوم الافتراضي

‏`REDACT_TOKENS` (مُصدَّرة في الطبقة العليا) تربط كل نوع من أنواع `EXTRACT_KINDS` الثمانية بوسمها الافتراضي المستقر:

| النوع | الوسم |
| --- | --- |
| `urls` | `[URL]` |
| `emails` | `[EMAIL]` |
| `html` | `[HTML]` |
| `mentions` | `[MENTION]` |
| `hashtags` | `[HASHTAG]` |
| `emojis` | `[EMOJI]` |
| `arabizi` | `[ARABIZI]` |
| `numbers` | `[NUMBER]` |

القاموس حتمي ومغطى بالاختبارات؛ كما ينشره ملف القدرات (`aranorm.capabilities().redaction`) للمستهلكين الآليين.

## 4. لماذا وسوم أنواع بدل التمحيص

التمحيص (`▇▇▇`) يخفي *أن شيئاً كان موجوداً*؛ وسوم الأنواع تخفي *القيمة* مع إبقاء الجملة مقروءة وغنية بالمعلومات:

```python
from aranorm import redact

# تذكرة دعم قبل تسليمها لنموذج لغوي:
ticket = "مرحبا، اسمي أحمد وبريدي ahmed@example.com. لا يعمل الرابط http://site.com/login 😡"
result = redact(ticket)
print(result.redacted)
# مرحبا، اسمي أحمد وبريدي [EMAIL]. لا يعمل الرابط [URL] [EMOJI]
print("masked chars:", result.original_chars)
# masked chars: 39
```

التذكرة المخفاة ما تزال تُقرأ كجملة، وما تزال تقول *ذُكر بريد* و*رابط لا يعمل* — نموذج لغوي يُسأل «ما المتعطل؟» يملك كل ما يحتاجه دون أن يرى العنوان الخام أبداً. النص المحيص يفقد تلك الإشارة.

## 5. مفتاحا التحكم: ‏`replacement` و`tokens`

مفتاحان متنافيان يغطيان الأسلوبين الآخرين:

```python
from aranorm import redact

# قناع موحّد — لا تتسرب أي معلومة عن النوع إلى المخرج:
result = redact("تواصل @admin على a@b.com", replacement="█")
print(result.redacted)
# تواصل █ على █

# تجاوزات لكل نوع (وسوم عربية تعمل تماماً)؛ الأنواع غير المذكورة تحتفظ باقتراضياتها:
result = redact("راسل a@b.com أو زر https://x.com", tokens={"emails": "[بريد]", "urls": "[رابط]"})
print(result.redacted)
# راسل [بريد] أو زر [رابط]
```

- يجب أن يكون `replacement` من نوع `str` أو `None`؛ أي قيمة أخرى ترفع `ConfigurationError`.
- يجب أن تكون `tokens` ربطاً من نوع النوع إلى `str`؛ مفاتيح أنواع مجهولة أو قيم غير نصية أو ربطٌ غير قاموسي يرفع `ConfigurationError`.
- تمرير **الاثنين معاً** `replacement` و`tokens` يرفع `ConfigurationError` — القصد سيكون ملتبساً.

## 6. سجلّا RedactedToken وRedactResult

‏`RedactedToken` (بيانات مجمّدة): `kind` و`original` (النص المصدر المقصوص حرفياً) و`token` (ما حلّ محله) و`start`/`end` (إزاحات في نص *المصدر*، و`text[start:end] == original`) مع `to_dict()`.

‏`RedactResult` (بيانات مجمّدة):

| العضو | المعنى |
| --- | --- |
| `text` | النص المصدر دون تغيير |
| `redacted` | النص المقنَّع — مقاطع الكيانات مستبدلة وكل ما عداه مطابق بايتاً ببايت |
| `tokens` | الاستبدالات المطبقة بترتيب المستند |
| `count` / `__len__` | عدد الوسوم المطبقة |
| `is_empty` | لم يُحجب شيء (`redacted == text`) |
| `kinds_redacted` | الأنواع المحجوبة فعلاً بترتيب `EXTRACT_KINDS` المستقر |
| `original_chars` | مجموع محارف المصدر التي تغطيها الوسوم |
| `filter(kind)` | وسوم نوع واحد (نوع مجهول ← `ConfigurationError`) |
| `by_kind()` | قاموس مجمّع حسب النوع بمفاتيح بترتيب مستقر |
| التكرار و`[0]` | تكرار الوسوم وفهرستها |
| `["emails"]` | سكّر اسم النوع (بمعنى `filter`) |
| `"emails" in result` | هل يوجد وسم واحد على الأقل من هذا النوع |
| `to_dict()` / `to_json()` | حمولة قابلة للتسلسل JSON ‏(`ensure_ascii=False`) |

```python
import json
from aranorm import redact

result = redact("راسل a@b.com")
print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
# {
#   "text": "راسل a@b.com",
#   "redacted": "راسل [EMAIL]",
#   "count": 1,
#   "kinds_redacted": [
#     "emails"
#   ],
#   "tokens": [
#     {
#       "kind": "emails",
#       "original": "a@b.com",
#       "token": "[EMAIL]",
#       "start": 5,
#       "end": 12
#     }
#   ]
# }
```

## 7. التصفية حسب النوع

تماماً مثل `extract()`: مرّر أسماء الأنواع موضعياً لتحجب تلك الأنواع فقط — وكل ما عداها يبقى مكشوفاً.

```python
from aranorm import redact

result = redact("زر https://x.com أو راسل a@b.com", "emails")
print(result.redacted)
# زر https://x.com أو راسل [EMAIL]
```

وسوم العربيزي تحفظ أرقامها (`7abibi` كيان عربيزي واحد لا رقم مع كلمة):

```python
from aranorm import redact

result = redact("مرحبا يا 7abibi و رقمي ٠٥٥")
print(result.redacted)
# مرحبا يا [ARABIZI] و رقمي [NUMBER]
print(repr(result["arabizi"][0].original))
# '7abibi'
```

## 8. ‏`extract(...).redact()` — الشكل المنهجي

اكتسب `ExtractResult` منهج `redact()` الذي يطبق اللحاف نفسه على كيانات **كُشفت أصلاً — بلا كشف ثانٍ**، فلا يمكن للواجهتين أن تختلفا أبداً:

```python
from aranorm import extract

result = extract("راسلني على info@site.com أو زر https://site.com").redact()
print(result.redacted)
# راسلني على [EMAIL] أو زر [URL]
```

المنهج يقبل `*kinds` و`replacement` و`tokens` ذاتها ويرفع الأخطاء ذاتها كالدالة على مستوى الوحدة.

## 9. سطر الأوامر: ‏`aranorm redact`

الأمر رقم 56 من أوامر CLI يعكس واجهة بايثون: نص موضعي (أو `--file/-f` أو stdin) و`--kinds` (مفصولة بفواصل) و`--replacement/-r` و`--json`.

```console
$ aranorm redact "راسلني على info@site.com أو زر https://site.com #تقنية 😊"
Redacted : 4
راسلني على [EMAIL] أو زر [URL] [HASHTAG] [EMOJI]
Replacements:
  emails: 'info@site.com' -> [EMAIL] @ [11:24]
  urls: 'https://site.com' -> [URL] @ [31:47]
  hashtags: '#تقنية' -> [HASHTAG] @ [48:54]
  emojis: '😊' -> [EMOJI] @ [55:56]

$ aranorm redact "مرحبا يا 7abibi و رقمي ٠٥٥" --kinds numbers
Redacted : 1
مرحبا يا 7abibi و رقمي [NUMBER]
Replacements:
  numbers: '٠٥٥' -> [NUMBER] @ [23:26]

$ aranorm redact "تواصل @admin على a@b.com" -r █
Redacted : 2
تواصل █ على █
Replacements:
  mentions: '@admin' -> █ @ [6:12]
  emails: 'a@b.com' -> █ @ [17:24]

$ aranorm redact "راسل a@b.com" --json
{
  "text": "راسل a@b.com",
  "redacted": "راسل [EMAIL]",
  "count": 1,
  "kinds_redacted": [
    "emails"
  ],
  "tokens": [
    {
      "kind": "emails",
      "original": "a@b.com",
      "token": "[EMAIL]",
      "start": 5,
      "end": 12
    }
  ]
}
```

## 10. الأخطاء المحتملة

| الحالة | الاستثناء |
| --- | --- |
| `text` ليس `str` (رقم أو `None` أو قائمة أو bytes…) | `InvalidTextError` |
| نوع مجهول في `*kinds` (مثل `"bogus"`) | `ConfigurationError` (الرسالة تعدد الأنواع الثمانية الصحيحة) |
| نوع مجهول كمفتاح في `tokens` | `ConfigurationError` |
| `replacement` ليس `str` | `ConfigurationError` |
| `tokens` ليس ربطاً أو قيمة وسم ليست `str` | `ConfigurationError` |
| تمرير `replacement` و`tokens` معاً | `ConfigurationError` |

النص الفارغ صالح ويعطي نتيجة فارغة؛ والنص العربي الصافي يعطي `is_empty == True` و`redacted == text`.

## 11. عقد قابلية الاسترداد

‏`redact()` قناع قابل للتدقيق لا تدمير: مع الإبقاء على قائمة الوسوم يمكن استرداد الأصل برضم `original` موضعاً بموضع عند كل `start` مسجل بترتيب المستند (كل بادئة مستعادة بالكامل قبل بلوغ الوسم التالي، فيبقى `token.start` صحيحاً). أبقِ `tokens` خارج سجلاتك إن أردت قناعاً أحادي الاتجاه — وتذكر أن نمط `replacement` الموحّد موجود خصيصاً للمخرجات التي يجب ألا تنجو منها حتى أسماء الأنواع.

الاختبارات تقفل العقد من طرفه إلى طرفه: المدخل ذاته ← المخرج ذاته (الحتمية)، و`text[start:end] == original` لكل وسم (قابلية التدقيق)، واسترداد كامل عبر إعادة الرضم (قابلية الاسترداد).

## 12. لوكلاء الذكاء الاصطناعي

- سطح الاستيراد: `from aranorm import redact, RedactResult, RedactedToken, REDACT_TOKENS` — الأربعة كلها في `aranorm.__all__` (141 تصديراً مسمى في المجموع).
- نداء واحد بلا تهيئة: `redact(text)` يحجب الأنواع الثمانية كلها؛ و`redact(text, "emails", "mentions")` يضيّق النطاق؛ و`redact(text, replacement="█")` يمحّص؛ و`redact(text, tokens={"emails": "[بريد]"})` يعرب.
- ملف القدرات (`aranorm.capabilities().to_dict()["redaction"]`) ينشر `{"kinds": [...], "function": "redact", "default_tokens": {...}}`.
- حمولات JSON عبر `result.to_dict()` / `result.to_json()` و`aranorm redact --json` تسقط مباشرة في مخططات أدوات الوكلاء.
- الكشف مطابق لـ`aranorm extract` — كل ما يجده `extract` يحجبه `redact`؛ استخدما معاً (استخرج ل*تسجيل* الجرد، واحجب ل*شحن* النص).

## 13. حالات الاستخدام

- **التسليم لنماذج اللغة**: احجب تذاكر الدعم والمراجعات ومفرّغات المحادثات قبل دخولها مطالبةً، مع حفظ دلالات `[EMAIL]`/`[URL]` للنموذج.
- **نظافة السجلات**: ‏`redact --file` فوق سجلات التطبيقات قبل شحنها لمجمّعات خارجية.
- **تهيئة المجموعات البيانية**: نظّف المدونات من البريد والروابط والإشارات مع حفظ جرد مقروء آلياً (`tokens`) للتدقيق.
- **تحليلات بلا بيانات هوية**: عُدّ «كم بريداً ذُكر» من `result.count` دون أن تغادر القيمُ العمليةَ أبداً.
- **إخفاء عربي أولاً**: وسوم العربيزي (`7abibi`) والأرقام العربية-الهندية (`٠٥٥`) والوسوم والإيموجي العربية كلها تُكشف بقواعد المحرك نفسها.

## 14. الأسئلة الشائعة

**هل يطبّق `redact()` التطبيع أيضاً؟** لا — إنه تحويل نقي للكشف والرضم؛ كل ما خارج مقاطع الكيانات مطابق بايتاً ببايت للمدخل. اربطه بـ`normalize()` بنفسك: `normalize(redact(text).redacted)` عندما تريد الاثنين.

**هل تُحسب الوسوم كلمات في `word_tokenize`؟** هي وسوم ASCII عادية بين قوسين؛ شغّل التقطيع على `result.redacted` كما على أي نص.

**أريد حجب الأرقام مع إبقاء الأسعار؟** التصفية بالنوع كلية لكل نوع؛ استخدم `redact(text, "numbers")` ثم عالج بعدها إن احتجت منطق عتبات.

**ماذا عن الكيانات المتقاطعة؟** مستحيل بالبناء — `extract()` يضمن مقاطع غير متقاطعة (قواعد الملكية في [دليل الاستخراج](extract.md))، فكل محرف يُحجب مرة واحدة على الأكثر.

**هل هو سريع؟** الكشف هو التمريرة النقية نفسها التي يؤديها `extract()` (أقل من 1 ملّي ثانية نموذجياً)، واللحاف تمريرة واحدة من اليسار إلى اليمين فوق المقاطع المتمايزة. لا يُبنى أي خط معالجة.

---

*دليل أُضيف في AraNorm 1.29.0. التوأم الإنجليزي: `docs/redact.md`؛ التوأم العربي: `docs/ar/redact.md`. جزء من دورة النداء الواحد: `diagnose()` ← `extract()` ← `redact()` ← `normalize()` ← `explain()` ← `compare`.*
