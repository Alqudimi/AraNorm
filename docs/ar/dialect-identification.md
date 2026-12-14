# التعرف على اللهجة بنداء واحد — `dialect()`

**AraNorm v1.33.0** · `dialect()` · `DialectIdentification` · `ALL_DIALECT_LABELS` · `DialectIdentifier` · CLI `aranorm dialect`

أول سؤال ينبغي أن يطرحه مساعد ذكاء اصطناعي على نص عربي خام ليس
«ماذا يعني؟» بل *أي عربية هذه؟* — تغريدة من القاهرة، ورسالة واتساب من
الرياض، ومقال صحفي تتشارك الحرف نفسه لكن لا تتشارك المفردات، وكل قرار
لاحق (قوائم الكلمات الوقفية، الstemmers، وجهة التقنين، إعدادات
التطبيع) يتوقف على الجواب. المحرك موجود في AraNorm منذ إطلاق مرحلة
اللهجة (`DialectIdentifier`، أمر `dialect` في CLI، مرحلة `dialect_id`
في الـpipeline) — لكنه حتى 1.33.0 لم يكن له استيراد نداء واحد على
المستوى الأعلى. سطح التعرف على اللهجة بنداء واحد يسد هذه الفجوة:

```python
from aranorm import dialect

result = dialect("إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق")
result.dialect_label       # "EGY"
result.confidence_score    # 0.95
result.is_msa              # False
```

> **157 تصديراً عاماً مسمّى** · علامات معجمية موزونة على عشرة
> رموز · حتمي بالكامل وبلا شبكة · لا نماذج ولا شبكة ولا عشوائية ·
> المدخل نفسه → الرمز نفسه والثقة نفسها · ترقية اختيارية بنموذج
> CAMeL Tools · التكلفة النمطية أقل من 1 ملّي ثانية لشاشة نص

---

## المحتويات

1. [لماذا سطح تعرف على اللهجة](#1-لماذا-سطح-تعرف-على-اللهجة)
2. [البداية السريعة](#2-البداية-السريعة)
3. [سجل النتيجة](#3-سجل-النتيجة)
4. [رموز اللهجات المدعومة](#4-رموز-اللهجات-المدعومة)
5. [كيف تُحسب الثقة](#5-كيف-تُحسب-الثقة)
6. [تقييد المرشحين: `supported`](#6-تقييد-المرشحين-supported)
7. [ترقية نموذج CAMeL Tools](#7-ترقية-نموذج-camel-tools)
8. [سطر الأوامر: `aranorm dialect`](#8-سطر-الأوامر-aranorm-dialect)
9. [الأخطاء المحتملة](#9-الأخطاء-المحتملة)
10. [وصفات مع بقية الأدوات](#10-وصفات-مع-بقية-الأدوات)
11. [للوكلاء الذكياء](#11-للوكلاء-الذكياء)
12. [الأسئلة الشائعة](#12-الأسئلة-الشائعة)

---

## 1. لماذا سطح تعرف على اللهجة

- **«أي عربية هذه؟» من أكثر ثلاثة أسئلة تكراراً.** قبل أن يستطيع
  مساعد ذكاء اصطناعي تطبيع نص عربي أو lemmatize أو stem أو تلخيصه أو
  توجيهه، يحتاج أن يعرف التنويع. دالة واحدة قابلة للاستيراد بسجل
  مستقر جاهز لـ JSON تضع الجواب على بُعد نداء واحد — بلا بناء
  pipeline ولا تمديد مراحل.
- **أربعة مداخل، محرك واحد.** ‏`dialect()` (استيراد علوي)، و`aranorm
  dialect` (سطر الأوامر)، ومرحلة `dialect_id` في الـpipeline، و— لمسار
  الدقة الكاملة — CAMeL Tools: كلها ترتكز على `DialectIdentifier`
  نفسه. يجعل 1.33.0 معالج CLI يمضي عبر السطح الجديد، فلا يمكن أن
  تتباعد المداخل أبداً.
- **حتمي بالبناء.** لا نماذج عصبية ولا نداءات API ولا مولد عشوائية.
  الرمز والثقة دالتان نقيتان لنص المدخل: قابلة لإعادة الإنتاج
  والتخزين المؤقت، وآمنة للبيئات دون اتصال ولـ CI.
- **تحقق مُنمّط وفشل سريع.** كان تمرير `supported=["XYZ"]` ينشئ
  معرّفاً يمسح مجموعة لهجات فارغة ويجيب بصمت `MSA 0.40`؛ يرفع السطح
  الآن `ConfigurationError` مع تسمية الرموز الصحيحة بدلاً من ذلك.

## 2. البداية السريعة

نُفّذ بـ 1.33.0 (المخرجات حقيقية):

```python
from aranorm import dialect

dialect("إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق").dialect_label
# 'EGY'

dialect("شخبارك؟ ابغى أروح الدامسة الحين بس ما أدري وين الطريق").dialect_label
# 'GLF'

dialect("شو الأخبار؟ بدي أروح عالسوق هلق بس ما منيح الطريق").dialect_label
# 'LEV'

dialect("إنّ اللغة العربية بحر واسع، وكان الكتاب دليلاً على ذلك، وبالتالي فهمتُ المعنى").confidence_score
# 0.83   ‏(MSA مع is_msa=True)

dialect("بزاف ديال الشغل واش راك داير اليوم؟ خاصني نمشي دابا").dialect_label
# 'NOR'
```

النص الفارغ وغير العربي **صالحان** — حكم قابل للفحص آلياً «لا إشارة
كافية»، وليس استثناءً:

```python
dialect("")
# DialectIdentification(dialect_label='UNK', confidence_score=0.0, is_msa=False)

dialect("Hello world 123")
# DialectIdentification(dialect_label='UNK', confidence_score=0.0, is_msa=False)
```

## 3. سجل النتيجة

تُعيد `dialect()` سجلاً مجمداً من النوع
[`DialectIdentification`](api.md) — الفئة نفسها التي تعيدها مرحلة
الـpipeline وCLI منذ البداية:

| الحقل | النوع | المعنى |
|-------|------|--------|
| `dialect_label` | `str` | أحد الرموز العشرة في [§4](#4-رموز-اللهجات-المدعومة) أو `UNK` |
| `confidence_score` | `float` | ثقة مرنة في `[0.0, 0.95]`؛ و`0.0` لـ `UNK` |
| `is_msa` | `bool` | ‏`True` عندما يكون الرمز `MSA` (شاملاً الارتداد الافتراضي بلا علامات) |
| `dialect` | `str` | اسم قصير متوافق مع الإصدارات السابقة لـ `dialect_label` |

جديد 1.33.0 — تسلسل جاهز لـ JSON على السجل نفسه، بمفاتيح مطابقة تماماً
لمخرجات `--json` في CLI:

```python
result = dialect("إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق")
result.to_dict()
# {'dialect': 'EGY', 'confidence': 0.95, 'is_msa': False}

result.to_json(indent=2)
# {
#   "dialect": "EGY",
#   "confidence": 0.95,
#   "is_msa": false
# }
```

## 4. رموز اللهجات المدعومة

الرموز تتبع مخطط CAMeL Tools (رموز ISO-شبيهة بأحرف كبيرة)؛ و`ALL_DIALECT_LABELS`
هو frozenset للعشرة جميعاً، مُصدَّر على المستوى الأعلى ليستطيع
الوكلاء عدّها برمجياً:

| الرمز | التنويع | المنطقة / البلدان | العلامات المعجمية |
|------|---------|--------------------|----------------:|
| `EGY` | المصرية | مصر | 33 |
| `GLF` | الخليجية | السعودية، الإمارات، الكويت، البحرين، قطر، عُمان | 25 |
| `LEV` | الشامية | سوريا، لبنان، فلسطين، الأردن | 25 |
| `IRQ` | العراقية | العراق | 14 |
| `NOR` | شمال إفريقيا | الجزائر، ليبيا، المغرب | 18 |
| `TUN` | التونسية | تونس | 16 |
| `YEM` | اليمنية | اليمن | 12 |
| `MSA` | الفصحى المعاصرة | كل العالم العربي | 21 |
| `SDN` | السودانية | السودان | 19 |
| `MTN` | الموريتانية | موريتانيا | 8 |

```python
from aranorm import ALL_DIALECT_LABELS

sorted(ALL_DIALECT_LABELS)
# ['EGY', 'GLF', 'IRQ', 'LEV', 'MSA', 'MTN', 'NOR', 'SDN', 'TUN', 'YEM']
```

تُعرَف كل لهجة بـ*علامات معجمية موزونة على مستوى الكلمة* (الوزن
الأعلى = مميّز أقوى؛ مثل `دلوقتي` وزن 3 للـEGY، و`هلق` وزن 3 للـLEV،
و`بزاف` وزن 3 للـNOR، و`برشا` وزن 3 للـTUN). تتطابق العلامات مع رموز
عربية كاملة أو عبارات فقط — المطابقة الواعية بالحدود تعني أن `شلونك`
تُسهم بعلامة `شلونك` دون أن تُسهم أيضاً بعلامة `شلون`.

## 5. كيف تُحسب الثقة

الدرجة الاستدلالية دالة مرنة شفافة لأدلة العلامات — بلا صندوق أسود:

- **لا عربية إطلاقاً** (نص فارغ أو فراغات أو أرقام لاتينية فقط) →
  ‏`UNK` بثقة `0.0`.
- **نص عربي دون أي علامة لهجة** → الافتراضي المصرّي للمحرك: `MSA`
  بثقة `0.40` و`is_msa=True`.
- **علامة واحدة على الأقل** → الفائز هو الرمز بأعلى درجة علامات
  موزونة؛ والثقة هي `0.55 + gap × 0.05 + top_score × 0.02` بسقف
  `0.95`، حيث *gap* هو المسافة بين الفائز وثانيه (الانفصال الواضح
  يرفع الثقة؛ والتعادل يبقيها قرب الحد الأدنى).

```python
from aranorm import dialect

dialect("كتب الطالب الواجب في الدفتر بخط جميل")
# DialectIdentification(dialect_label='MSA', confidence_score=0.4, is_msa=True)
```

**التمييز بين `UNK` و`MSA 0.40`:** ‏`UNK` تعني «هذا مدخل عربي غير
قابل للاستخدام»؛ أما `MSA 0.40` فتعني «هذا عربي لكن لا شيء فيه يشير
إلى لهجة بعينها». افحص `dialect_label == "UNK"` أولاً ثم تفرّع.

## 6. تقييد المرشحين: `supported`

عندما يفهم تطبيقك مجموعة تنويعات فرعية فقط، مرّر `supported` — عندها
يحسب المحرك علامات تلك الرموز فقط:

```python
from aranorm import dialect

dialect("شخبارك؟ ابغى أروح الدامسة الحين بس ما أدري وين الطريق", supported=["EGY", "LEV"])
# DialectIdentification(dialect_label='MSA', confidence_score=0.4, is_msa=True)
# علامات GLF مستبعدة، ولا علامات EGY/LEV متطابقة → الارتداد إلى MSA
```

الرموز غير الصحيحة تفشل سريعاً بخطأ مُنمّط يسمي المجموعة الصحيحة:

```python
dialect("نص", supported=["XYZ"])
# ConfigurationError: dialect() unsupported dialect label 'XYZ'; valid labels: EGY, GLF, IRQ, LEV, MSA, MTN, NOR, SDN, TUN, YEM

dialect("نص", supported=[42])
# ConfigurationError: dialect() supported entries must be str, got int
```

## 7. ترقية نموذج CAMeL Tools

الاستدلال بلا تبعيات وفوري، لكن لدقة مستوى النموذج (أكثر من 90% على
معيار MADAR) ثبّت الحزمة الاختيارية ومرّر `use_camel_tools=True`:

```bash
pip install aranorm[camel]
```

```python
from aranorm import dialect

dialect("إزاي الحال؟", use_camel_tools=True)
# IntegrationUnavailableError إن لم يكن camel_tools مثبتاً —
# الثبّت بـ: pip install aranorm[camel]
```

الافتراضي (`use_camel_tools=False`) **لا يلمس** التبعية الاختيارية
إطلاقاً: الثبّت المفقود لا يهم إلا إذا طلبت النموذج صراحة. كلا
المسارين يعيد سجل `DialectIdentification` نفسه.

## 8. سطر الأوامر: `aranorm dialect`

أمر CLI موجود منذ عدة إصدارات؛ ومنذ 1.33.0 يمضي عبر سطح `dialect()`
نفسه ويكتسب علمين — `--supported` (رموز مرشحة مفصولة بفواصل) و
`--camel` (استخدام نموذج CAMeL Tools).

```text
aranorm dialect <text> [--supported LABELS] [--camel] [--json]
```

**المخرجات.** الوضع البشري يطبع رمز اللهجة ونسبة الثقة وهل النص MSA.
وضع JSON يعيد `dialect` و`confidence` و`is_msa` — مطابق تماماً لـ
`DialectIdentification.to_dict()`.

```console
$ aranorm dialect "شخبارك؟ ابغى أروح الدامسة الحين بس ما أدري وين الطريق"
Dialect    : GLF
Confidence : 95%
Is MSA     : No
```

```console
$ aranorm dialect --json "شو الأخبار؟ بدي أروح عالسوق هلق بس ما منيح الطريق"
{
  "dialect": "LEV",
  "confidence": 0.95,
  "is_msa": false
}
```

```console
$ aranorm dialect --json --supported "EGY,GLF" "شخبارك؟ ابغى أروح الدامسة الحين بس ما أدري وين الطريق"
{
  "dialect": "GLF",
  "confidence": 0.95,
  "is_msa": false
}
```

الرموز غير الصحيحة والثبّت المفقود لـ CAMeL يخرجان بشيفرة غير صفرية
والخطأ على stderr:

```console
$ aranorm dialect --supported "XYZ" "نص"
Error: dialect() unsupported dialect label 'XYZ'; valid labels: EGY, GLF, IRQ, LEV, MSA, MTN, NOR, SDN, TUN, YEM
$ echo $?
1
```

## 9. الأخطاء المحتملة

```python
from aranorm import dialect

dialect(123)
# InvalidTextError: dialect() expects a str, got int

dialect(None)
# InvalidTextError: dialect() expects a str, got NoneType

dialect("نص", supported=["XYZ"])
# ConfigurationError: dialect() unsupported dialect label 'XYZ'; valid labels: EGY, GLF, IRQ, LEV, MSA, MTN, NOR, SDN, TUN, YEM

dialect("نص", supported=[42])
# ConfigurationError: dialect() supported entries must be str, got int

dialect("نص", supported=["  "])
# ConfigurationError: dialect() supported entries must be non-empty

dialect("نص", use_camel_tools=True)
# IntegrationUnavailableError: CAMeL Tools is required for model-based dialect identification; install with: pip install aranorm[camel]
```

النص الفارغ وغير العربي **ليسا** خطأ: ‏`dialect("")` و
`dialect("Hello")` يعيدان `UNK / 0.0 / False` (انظر
[§2](#2-البداية-السريعة)).

## 10. وصفات مع بقية الأدوات

**وجّه كل رسالة حسب تنويعها.** حتمي، فأعمال الدفعات قابلة لإعادة
الإنتاج:

```python
from aranorm import dialect

messages = [
    "إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق",
    "شخبارك؟ ابغى أروح الدامسة الحين بس ما أدري وين الطريق",
    "كتب الطالب الواجب في الدفتر بخط جميل",
]
for message in messages:
    result = dialect(message)
    print(result.dialect_label, result.confidence_score)
# EGY 0.95
# GLF 0.95
# MSA 0.4
```

**تعرّف ثم طبّع بالإعداد الصحيح.** رمز اللهجة يختار قوة التنظيف:

```python
from aranorm import dialect, normalize

raw = "إزاي الحال؟   عايز  أروح دلوقتي 😍"
preset = "social_media" if dialect(raw).dialect_label == "EGY" else "standard"
normalize(raw, preset=preset)
# 'ازاي الحال? عايز اروح دلوقتي'
```

**التقنين وإعادة الكتابة إلى الفصحى عبر الـpipeline.** منظومة اللهجة
الكاملة (إعادة كتابة اللهجة→CODA/MSA، الكلمات الوقفية الواعية
باللهجة) تعيش في مرحلة الـpipeline — للغوص العميق انظر
[دليل اللهجات](dialects.md):

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig

pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="deep", dialect_target="msa"))
result = pipeline.process("شلونك يا خوي وايد زين دلوقتي")
result.dialect             # 'GLF'
result.dialect_confidence  # 0.95
result.msa_text            # 'كيف حالك يا خوي كثير جيد الآن'
```

**وسم مجموعة بيانات للتدريب.** سطر JSON واحد لكل نص، جاهز لأي مدرّب:

```python
import json

from aranorm import dialect

for line in corpus_lines:
    record = dialect(line).to_dict()
    record["text"] = line
    print(json.dumps(record, ensure_ascii=False))
```

## 11. للوكلاء الذكياء

- **الاستيراد**: ‏`from aranorm import dialect` — نداء واحد، بلا إعداد.
- **متى تستخدمها**: أي طلب «ما لهجة هذا النص؟ / أي لهجة؟ / مصرية أم
  خليجية أم شامية؟ / هل هذا فصحى؟» عن نص عربي — و*قبل* اختيار إعدادات
  التطبيع ونطاقات الكلمات الوقفية ووجهات التقنين.
- **ترتيب القرار**: ‏`UNK` → عربي غير قابل للاستخدام؛ `MSA` →
  افتراضات الـpipeline الكلية آمنة؛ أي رمز لهجة → اختر قائمة الكلمات
  الوقفية / وجهة التقنين لذلك التنويع (انظر
  [دليل اللهجات](dialects.md)).
- **الحتمية**: المدخل نفسه → المخرج نفسه؛ آمنة للتخزين المؤقت.
- **JSON**: ‏`result.to_dict()` / `result.to_json()` للردود المهيكلة؛
  المفاتيح مطابقة لـ `aranorm dialect --json`.
- **الاكتشاف**: ‏`aranorm.capabilities()` يعلن السطح في قسمه
  `dialect_id` ‏(`labels` و`method` و`confidence_cap` و
  `msa_fallback_confidence` و`optional_model`) — يستطيع الوكلاء عدّ
  الرموز العشرة دون قراءة هذه المستندات.
- **الصدق حول الحدود**: الاستدلال مصنّف علامات معجمية وليس نموذجاً
  عصبياً. جمل اللهجات الخالية من العلامات، والنصوص المتحوّلة
  بالتدوين اللاتيني قد تُخطئ الوسم؛ النصوص القصيرة (أقل من 5 كلمات)
  تحمل أدلة قليلة؛ وحكم `MSA 0.40` على نص يشبه اللهجة يعني عدم
  تطابق أي علامة — تعامل معه كتلميح لا كحكم. للدقة على مستوى
  المعايير ثبّت `aranorm[camel]` ومرّر `use_camel_tools=True`.
- **الدليل الكامل (الإنجليزية)**:
  [docs/dialect-identification.md](../dialect-identification.md).

## 12. الأسئلة الشائعة

**هل تستخدم `dialect()` نموذج تعلم آلي؟** ليس افتراضياً. علامات
معجمية موزونة على مستوى الكلمة لعشرة رموز — لا تنزيلات ولا GPU ولا
شبكة، دون اتصال بالكامل وحتمية. نموذج CAMeL Tools الاختياري بصيغة
opt-in عبر `use_camel_tools=True`.

**لماذا أعادت جملتي الخليجية `MSA 0.40`؟** إما أنها لم تحوِ أي علامة
لهجة (ارتداد المحرك إلى MSA للعربي الخالي من العلامات) أو أنك قيّدت
`supported` إلى مجموعة تستبعد علاماتها. مرّر مجموعة المرشحين الكاملة
(الافتراضي) وافحص الثقة.

**هل `UNK` خطأ؟** لا — إنه حكم صالح «لا إشارة عربية كافية» للمدخل
الفارغ أو الفراغات فقط أو غير العربي، بثقة `0.0`. تفرّع عليه قبل أن
تثق بأي رمز.

**ما الفرق بين `dialect()` ومرحلة اللهجة في الـpipeline؟** مرحلة
الـpipeline ‏(`dialect_id`) تعمل داخل `pipeline.process(...)` وتغذي
التقنين/إعادة الكتابة إلى الفصحى (`--dialect-target`)؛ أما `dialect()`
فهي السؤال المستقل بنداء واحد «أي تنويع هذا؟». كلاهما يشارك
`DialectIdentifier` نفسه — تنفيذ واحد، صفر انحراف.

**ما الفرق بين `dialect()` و`DialectTarget`؟** ‏`DialectTarget`
تضبط مرحلة إعادة الكتابة في الـpipeline (إلى أين *تذهب* نص اللهجة —
CODA أو MSA)؛ و`dialect()` تُبلغ من أين *أتى* النص. التعرف أولاً ثم
إعادة الكتابة — انظر [دليل اللهجات](dialects.md).

**ما دقة الاستدلال؟** قوي للنصوص اللهجية الغنية بالعلامات (الثقة
نمطياً 0.75–0.95 على الرسائل الحاملة لمفردات مميزة)؛ وضيق بصدق على
الجمل الشبيهة بالفصحى الخالية من العلامات (يعيد الارتداد الموثّق
`MSA 0.40`). لدقة مستوى المعايير استخدم نموذج CAMeL Tools.
