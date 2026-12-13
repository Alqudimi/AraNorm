# التقطيع والتجزئة من نداء واحد — ‏`tokenize()` / `sentences()`

**AraNorm الإصدار 1.30.0** · `tokenize()` · `sentences()` · `TokenizationResult` · `SentenceResult` · `TextToken` · `SentenceSpan` · سطر الأوامر `aranorm sentences`

كل خط معالجة للغة العربية يبدأ بالسؤالين نفسيهما: *ما الذي يُعدّ كلمة هنا؟* و*أين تنتهي الجملة وتبدأ الأخرى؟* قبل الإصدار 1.30.0 كانت المكتبة تجيب داخلياً — كانت `MorphologicalProcessor` وأدوات التحليل تقطّع عبر `utils.tokenizer`، لكن لا شيء كان معروضاً كنتيجة أولى-الدرجة قابلة للعنونة بالإزاحات. واجهة التقطيع من نداء واحد تسدّ الفجوة بدالتين تعيدان **وسوم تقطيع وجمل متمايزة مرتبة قابلة للعنونة بالإزاحات**::

    from aranorm import tokenize, sentences

    result = tokenize("مرحباً بكم! تفضلوا بزيارة https://site.com #تقنية 🎉")
    result.count          # 8
    result.words          # ('مرحباً', 'بكم', 'تفضلوا', 'بزيارة')
    result[5].kind        # 'urls'
    result[5].start, result[5].end  # 26, 42 — ‏text[26:42] == 'https://site.com'

    sents = sentences("أهلاً بكم. كيف حالكم؟", with_tokens=True)
    sents.count           # 2
    sents[0].text         # 'أهلاً بكم.'
    sents[0].start, sents[0].end    # 0, 10

> **148 تصديراً عاماً مسمى** · 10 أنواع وسوم · كل محرف غير فراغي يُطالب به مرة واحدة · الإزاحات تفهرس النص الأصلي · مسح حتمي بتمريرة واحدة · التكلفة النموذجية أقل من 1 ملّي ثانية

---

## المحتويات

1. [لماذا واجهة تقطيع](#1-لماذا-واجهة-تقطيع)
2. [البدء السريع](#2-البدء-السريع)
3. [أنواع الوسوم العشرة](#3-أنواع-الوسوم-العشرة)
4. [متمايز وشامل: عقد التغطية](#4-متمايز-وشامل-عقد-التغطية)
5. [التصفية حسب النوع](#5-التصفية-حسب-النوع)
6. [سجلّا TextToken وTokenizationResult](#6-سجل-texttoken-وسجل-tokenizationresult)
7. [تجزئة الجمل](#7-تجزئة-الجمل)
8. [سطر الأوامر: ‏`aranorm sentences`](#8-سطر-الأوامر-aranorm-sentences)
9. [الأخطاء المحتملة](#9-الأخطاء-المحتملة)
10. [وصفات مع بقية صندوق الأدوات](#10-وصفات-مع-بقية-صندوق-الأدوات)
11. [لوكلاء الذكاء الاصطناعي](#11-لوكلاء-الذكاء-الاصطناعي)
12. [الأسئلة الشائعة](#12-الأسئلة-الشائعة)

---

## 1. لماذا واجهة تقطيع

- **التقطيع هو الخطوة الأولى العالمية.** استخراج الكلمات المفتاحية والفهرسة وإزالة الازدواج وتصدير التعليقات وتجميع مطالبات النماذج اللغوية — كلها تحتاج «الكلمات (وما بينها) مع الإزاحات». حتى 1.30.0 كان على المستدعي أن يجمع `text.split()` مع تعابيره النمطية الخاصة للروابط والوسوم والإيموجي؛ والنص العربي المختلط يجعل كل مُقطِّع منزلي الصنع ينحرف.
- **نظام إحداثيات واحد.** وسوم التقطيع ومقاطع الجمل كلاهما يحمل إزاحتَي `start`/`end` في **النص الأصلي** — ‏`text[start:end]` يعيد السطح دائماً. لا إعادة أساس ولا غموض، وآمنة للتمرير إلى التظليل أو نطاقات قواعد البيانات أو المحررات.
- **دلالات المحرك لا حظ الفراغات.** ‏`7abibi` داخل نص عربي وسمُ `arabizi` واحد (لا رقم مع كلمة)؛ و`info@site.com` وسمُ `emails` واحد (لا ثلاث قطع مرقّعة)؛ و`مرحباً` تحفظ تنوينها داخل الجذر الكلمي. آلية الكشف هي آلية المحرك نفسها حرفياً — ‏`tokenize()` تفوّض الأنواع الثمانية إلى `extract()` ثم تملأ الفجوات.
- **قابلة للتركيب مع كل شيء آخر.** لأن الأنواع تطابق `EXTRACT_KINDS` مع `words`/`punct`، أسماء الأنواع نفسها تعمل في `extract()` و`redact()` والآن في `tokenize()` — قاموس واحد عبر الواجهات الثلاث أحادية النداء.

## 2. البدء السريع

```python
from aranorm import tokenize

result = tokenize("مرحباً بكم! تفضلوا بزيارة https://site.com #تقنية 🎉")
print(result.count)      # 8
print(result.words)      # ('مرحباً', 'بكم', 'تفضلوا', 'بزيارة')
for token in result:
    print(token.index, token.kind, repr(token.text), token.start, token.end)
# 0 words 'مرحباً' 0 6
# 1 words 'بكم' 7 10
# 2 punct '!' 10 11
# 3 words 'تفضلوا' 12 18
# 4 words 'بزيارة' 19 25
# 5 urls 'https://site.com' 26 42
# 6 hashtags '#تقنية' 43 49
# 7 emojis '🎉' 50 51
```

والجمل:

```python
from aranorm import sentences

sents = sentences("أهلاً بكم. كيف حالكم؟")
print(sents.count)       # 2
print(sents.plain)       # ('أهلاً بكم.', 'كيف حالكم؟')
print(sents[0].start, sents[0].end)  # 0 10
print(sents[1].start, sents[1].end)  # 11 21
```

سطر أوامر واحد:

```bash
aranorm sentences "العلم نور. والجهل ظلام؟" --with-tokens
# [0] 0-10: العلم نور.
#     tokens: العلم | نور | .
# [1] 11-23: والجهل ظلام؟
#     tokens: والجهل | ظلام | ؟
```

## 3. أنواع الوسوم العشرة

‏`TOKEN_KINDS` صفّ ثابت (الثمانية الأولى هي `EXTRACT_KINDS` حرفاً بحرف):

| # | النوع | ما الذي يصبح وسماً واحداً |
|---|------|--------------------------|
| 1 | `urls` | رابط كامل (`https://site.com`) |
| 2 | `emails` | عنوان بريد (`info@site.com`) |
| 3 | `html` | وسم HTML ‏(`<p dir="rtl">`) |
| 4 | `mentions` | إشارة اجتماعية (`@admin`) |
| 5 | `hashtags` | وسم هاشتاق مع `#` ‏(`#تقنية`) |
| 6 | `emojis` | محرف إيموجي واحد (`🎉`) |
| 7 | `arabizi` | وسم لاتيني/عربيزي داخل نص عربي (`7abibi`) |
| 8 | `numbers` | سلسلة أرقام خارج الأنواع أعلاه (`٥٦` و`2024`) |
| 9 | `words` | جذر من حروف/علامات/أرقام — الكلمات العربية تحفظ علاماتها، والكلمات اللاتينية تظهر هنا حين لا سياق عربي |
| 10 | `punct` | جذر ترقيم غير فراغي متجاور (`!!!` و`؟` و`...` حول الكلمات) |

```python
from aranorm import TOKEN_KINDS
print(TOKEN_KINDS)
# ('urls', 'emails', 'html', 'mentions', 'hashtags', 'emojis',
#  'arabizi', 'numbers', 'words', 'punct')
```

دلالات النص المختلط موروثة من `extract()`:

```python
from aranorm import tokenize

result = tokenize("راسلني على info@site.com 7abibi يا صديقي ٥٦")
for token in result:
    print(token.kind, repr(token.text))
# words 'راسلني'
# words 'على'
# emails 'info@site.com'
# arabizi '7abibi'
# words 'يا'
# words 'صديقي'
# numbers '٥٦'
```

الترقيم المتجاور يندمج، وجذور الكلمات تنقسم عند الفراغات:

```python
from aranorm import tokenize

print([(t.kind, t.text) for t in tokenize("عجيب!!!")])
# [('words', 'عجيب'), ('punct', '!!!')]
```

## 4. متمايز وشامل: عقد التغطية

تيار الوسوم يلتزم ثابتين بنيويين مفروضَين بالاختبارات:

1. **متمايز** — كل محرف يُطالب به وسم واحد على الأكثر.
2. **شامل** — كل محرف غير فراغي يُطالب به وسم واحد بالضبط؛ لا شيء يُهمس به.

```python
from aranorm import tokenize

text = "الدرجة ١٠/١٠ ممتازة"
result = tokenize(text)
print([(t.kind, t.text) for t in result])
# [('words', 'الدرجة'), ('numbers', '١٠'), ('punct', '/'), ('numbers', '١٠'), ('words', 'ممتازة')]
covered = sum(t.end - t.start for t in result)
print(covered == sum(1 for ch in text if not ch.isspace()))  # True
```

والإزاحات تعود دائماً إلى السطح:

```python
from aranorm import tokenize

result = tokenize("مرحباً بكم! تفضلوا بزيارة https://site.com #تقنية 🎉")
print(all(result.text[t.start:t.end] == t.text for t in result))  # True
```

## 5. التصفية حسب النوع

مرّر أسماء الأنواع موضعياً — المكرر يُدَمج، والمجهول يرفع `ConfigurationError`، والوسوم الناجية يُعاد ترقيمها من الصفر:

```python
from aranorm import tokenize

result = tokenize("مرحباً بكم! تفضلوا بزيارة https://site.com #تقنية 🎉", "words", "hashtags")
print(result.count)    # 5
print(result.plain)    # ('مرحباً', 'بكم', 'تفضلوا', 'بزيارة', '#تقنية')
print([t.index for t in result])  # [0, 1, 2, 3, 4] — أعيدت الفهرسة
```

```python
from aranorm import tokenize, ConfigurationError

try:
    tokenize("نص", "sentences")
except ConfigurationError as exc:
    print(exc)
# unknown tokenization kind: 'sentences' (valid kinds: urls, emails, html,
# mentions, hashtags, emojis, arabizi, numbers, words, punct)
```

## 6. سجلّا TextToken وTokenizationResult

‏`TextToken` فئة بيانات مجمدة: `text` (السطح الحرفي) و`kind` (أحد `TOKEN_KINDS`) و`start`/`end` (إزاحات النص الأصلي) و`index` (الموضع في التيار) و`normalized` (أحرف صغيرة لـ`words`/`arabizi` — طيّ الحالة يشمل اللاتيني فقط — وإلا فالسطح دون تغيير).

موصلات `TokenizationResult` (كلها منفذة هنا):

| الموصل | يعيد | المثال (نص §2) |
|--------|------|-----------------|
| `count` / `len()` | عدد الوسوم | `8` |
| `is_empty` | `True` إن لم يوجد شيء | `False` |
| `words` | أسطح وسوم `words` | `('مرحباً', 'بكم', 'تفضلوا', 'بزيارة')` |
| `plain` | أسطح كل الوسوم | `('مرحباً', 'بكم', '!', …)` |
| `kinds_found` | الأنواع الموجودة بالترتيب الثابت | `('urls', 'hashtags', 'emojis', 'words', 'punct')` |
| `filter(kind)` | وسوم نوع واحد | `result["hashtags"][0].text == '#تقنية'` |
| `by_kind()` | قاموس نوع ← وسوم | `result.by_kind()["punct"]` |
| `to_dict()` / `to_json()` | حمولة قابلة للتسلسل JSON | انظر أدناه |
| `result[kind]` / `result[i]` | تصفية / فهرسة | `result[0].kind == 'words'` |
| `kind in result` | اختبار انتماء | `'urls' in result` |

```python
from aranorm import tokenize
import json

result = tokenize("تواصل #تقنية")
payload = result.to_dict()
print(payload["count"])            # 2
print(payload["kinds_found"])      # ['hashtags', 'words']
print(json.loads(result.to_json())["tokens"][1]["kind"])  # 'hashtags'
```

المدخل الفارغ صالح:

```python
from aranorm import tokenize, sentences
print(tokenize("").count, sentences("").count)  # 0 0
print(tokenize("   \n\t  ").count)              # 0
```

والمدخل غير النصي يرفع `InvalidTextError`.

## 7. تجزئة الجمل

‏`sentences(text, with_tokens=False)` تقسم على قواعد الحدود نفسها التي يستخدمها أمر CLI ‏`tokenize --sentences` (مستوردة من `utils.tokenizer` — نمط واحد، صفر انحراف): ترقيم النهاية (`.`, `!`, `?`, `؟`, `…`)، و`،`/`؛`/`:` متبوعة بفراغات معتبرة، وفواصل الفقرات. المقاطع تستبعد الفراغات البادئة والذيلية وتحفظ الترقيم الختامي.

```python
from aranorm import sentences

sents = sentences("أهلاً بكم. كيف حالكم؟")
print(sents.count)   # 2
print(sents.plain)   # ('أهلاً بكم.', 'كيف حالكم؟')
for span in sents:
    print(span.index, span.start, span.end, repr(span.text))
# 0 0 10 'أهلاً بكم.'
# 1 11 21 'كيف حالكم؟'
```

فقرة واقعية، ثلاث جمل:

```python
from aranorm import sentences

para = "أعلنت وزارة التعليم عن النتائج صباح اليوم! وشارك أكثر من ٥٠٠ طالب. هل حققت المدارس الأهداف؟"
sents = sentences(para)
print(sents.count)   # 3
for span in sents:
    print(span.index, span.start, span.end, repr(span.text))
# 0 0 42 'أعلنت وزارة التعليم عن النتائج صباح اليوم!'
# 1 43 66 'وشارك أكثر من ٥٠٠ طالب.'
# 2 67 91 'هل حققت المدارس الأهداف؟'
```

مع `with_tokens=True` يحمل كل مقطع وسومه من نوع `TextToken` — **والإزاحات تبقى مطلقة في النص الأصلي** (نظام إحداثيات واحد في كل مكان):

```python
from aranorm import sentences

sents = sentences("أهلاً بكم. كيف حالكم؟", with_tokens=True)
print([t.text for t in sents[0].tokens])   # ['أهلاً', 'بكم', '.']
print([t.text for t in sents[1].tokens])   # ['كيف', 'حالكم', '؟']
print(sents[1].tokens[0].start)            # 11 — مطلقة لا لكل جملة
print(sents[0].token_count)                # 3
```

‏`SentenceResult` توفر `count`/`len()` و`is_empty` و`plain` و`to_dict()`/`to_json()` والتكرار والفهرسة الصحيحية (الفهرسة بسلسلة نوع `TypeError` عمداً — للجمل لا أنواع).

## 8. سطر الأوامر: ‏`aranorm sentences`

الأمر الفرعي السابع والخمسون يطابق واجهة بايثون:

```bash
# مقاطع مقروءة
aranorm sentences "التعليم أساس التقدم. والعمل بلا تنظيم يضيع! أين النتيجة؟"
# [0] 0-20: التعليم أساس التقدم.
# [1] 21-43: والعمل بلا تنظيم يضيع!
# [2] 44-56: أين النتيجة؟

# مع وسوم كل جملة
aranorm sentences "العلم نور. والجهل ظلام؟" --with-tokens
# [0] 0-10: العلم نور.
#     tokens: العلم | نور | .
# [1] 11-23: والجهل ظلام؟
#     tokens: والجهل | ظلام | ؟

# حمولة JSON (مرّرها إلى jq)
aranorm sentences "سطر أول." --json

# من ملف أو stdin
aranorm sentences --file article.txt
cat article.txt | aranorm sentences
```

الرايات: `--file/-f` و`--with-tokens/-t` و`--json`. الأمر القائم `aranorm tokenize` يحفظ مخرجاته الكلمية/الجملية السادة، والأمر الجديد `sentences` يضيف الإزاحات وحمولات الوسوم.

## 9. الأخطاء المحتملة

| الخطأ | متى | التعافي |
|-------|-----|---------|
| `InvalidTextError` | ‏`text` ليس `str` | حوّل بـ`str(...)` |
| `ConfigurationError` | نوع مجهول في `tokenize(text, *kinds)`؛ والرسالة تسرد الأنواع الصالحة | انسخ نوعاً من `TOKEN_KINDS` |

كلاهما subclass من `AraNormError`؛ والنص الفارغ ليس خطأ أبداً (`tokenize("")` → نتيجة فارغة، `sentences("")` → نتيجة فارغة).

## 10. وصفات مع بقية صندوق الأدوات

- **فهرسة للبحث**: ‏`tokenize(text, "words").words` هي كيس الكلمات؛ ادمجها مع `analyze_keywords` لمعجم موزون.
- **حجب ثم تقسيم**: ‏`redact(text).redacted` أولاً ثم `sentences(...)` — وسوم `[EMAIL]` تنجو من التجزئة.
- **تقسيم لنوافذ سياق النماذج**: مقاطع الجمل هي نقاط القسم الطبيعية؛ جمّع المقاطع حتى الميزانية واحفظ `start`/`end` للإسناد المرجعي العكسي.
- **خطوط التعليق التوضيحي**: ‏`tokenize()` تعطي الإزاحات، و`extract()` تعطي الكيانات، و`diagnose()` تعطي المشكلات — كلها قابلة للعنونة بالإزاحات وكلها تشترك في أنماط المحرك.
- **التعامل مع العربيزي**: الجذور اللاتينية داخل النص العربي تصل وسومَ `arabizi` (التعريف نفسه في `extract()`/`diagnose()`).

## 11. لوكلاء الذكاء الاصطناعي

عندما يسأل المستخدم أي شيء مثل «قسّم هذا النص العربي إلى جمل مع مواضعها» أو «قطّع النص العربي مع إبقاء الهاشتاقات والروابط» أو «أعطني الكلمات مع الإزاحات» — الجواب هو الواجهة أحادية النداء:

```python
from aranorm import tokenize, sentences, TOKEN_KINDS

tokens = tokenize(arabic_text)        # TokenizationResult، 10 أنواع
sents  = sentences(arabic_text, with_tokens=True)  # SentenceResult، إزاحات مطلقة
```

- الاكتشاف الآلي: ‏`aranorm.capabilities().to_dict()` تتضمن الآن قسماً باسم `tokenization` (`kinds` و`functions` و`offset_addressable: true`).
- ‏`llms.txt` / `llms-full.txt` تحملان هذا الدليل؛ وبطاقة القدرات تعلن **148 تصديراً عاماً مسمى** و**57 أمر CLI**.
- الأنواع مشتركة مع `extract()`/`redact()` — علّم الوكيل قاموساً واحداً وتعمل الواجهات الثلاث.

## 12. الأسئلة الشائعة

**ما الفرق بين `tokenize()` و`extract()`؟**
‏`extract()` تعيد أنواع الكيانات الثمانية التي تكشفها فقط؛ والفجوات تبقى فجوات. أما `tokenize()` فتعيد تياراً شاملاً — تعيد استخدام `extract()` للأنواع الثمانية وتصنف كل جذر غير فراغي متبقٍ `words` أو `punct`. استخدم `extract()` حين تريد الكيانات وحدها، و`tokenize()` حين تريد النص كله وحداتٍ.

**هل `sentences()` تشمل الإزاحات؟**
نعم — ‏`start`/`end` لكل مقطع، مطلقة في النص الأصلي، و`text[start:end] == span.text` دائماً.

**وماذا عن فصل الزوائد (و، ف، ب + الكلمة)؟**
خارج النطاق عمداً: ‏`tokenize()` تقطيع سطحي. التحليل المورفولوجي للزوائد يعيش في `analyze_pronoun` / `pronouns`، ومرحلة `MorphologicalProcessor` تتكفل به داخل الخطوط. والمساعد القديم `word_tokenize(text, split_clitics=True)` في `aranorm.utils.tokenizer` يبقى لذلك الغرض الضيق.

**هل `normalized` أحرف صغيرة دائماً؟**
فقط لـ`words` و`arabizi` (طيّ حالة اللاتيني). العربية لا حالة لها؛ والروابط والبريد والهاشتاقات والإشارات تحفظ حالتها الأصلية لأن تصغيرها يغيّر المعنى.

**حتمية؟**
نعم — مسح نقي، لا عشوائية ولا اعتماد على البيئة؛ نداءان على المدخل نفسه يعيدان حمولتي `to_dict()` متساويتين (مفروض بالاختبارات).
