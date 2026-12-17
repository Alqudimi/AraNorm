# الاستدعاء الأحادي للتحليل الخطابي — `anaphora()` و`coherence()` و`rquestions()` و`quotation()`

**AraNorm الإصدار 1.40.0** · `anaphora()` · `coherence()` · `rquestions()` · `quotation()` · `AnaphoraResult` · `AnaphoraMention` · `CoherenceScore` · `CoherenceBreakdown` · `RhetoricalQuestionsResult` · `RhetoricalQuestion` · `QuotationResult` · `QuotationSpan` · `analyze_anaphora()` · `analyze_coherence()` · `analyze_rquestions()` · `analyze_quotations()` · أمر السطر `aranorm anaphora` + `aranorm coherence` + `aranorm rquestions` + `aranorm quotation`

أربعة أسئلة عمّا يجمع النص العربي **ما بعد حدود الجملة** — «من يعود إليه الضمير؟» و«هل تترابط جمل النص أم هي متفرقة؟» و«أين الاستفهام البلاغي؟» و«من يقول ماذا، وبأي علامة اقتباس؟» — أصبح لها جواب باستدعاء واحد. المحركات الأربعة موجودة في AraNorm منذ مجموعة التحليل (`AnaphoraAnalyzer` و`CoherenceAnalyzer` و`RhetoricalQuestionAnalyzer` و`QuotationAnalyzer` وأوامر السطر الأربعة) — لكن حتى الإصدار 1.40.0 لم يكن ثمة استيراد أحادي على المستوى الأعلى. سطح الاستدعاء الأحادي للتحليل الخطابي يسد هذه الفجوة:

```python
from aranorm import anaphora, coherence, rquestions, quotation

refs = anaphora(text)
refs.label                 # "tightly-cohesive" / "moderate" / "loose"
refs.attached_pronouns     # سجلات AnaphoraMention (مقالته @ 12–18)
refs.independent_pronouns  # هو، هي ...
refs.demonstratives        # هذا، هذه، تلك ...
refs.relative_references   # الذي، التي ...
refs.lexical_rementions    # كلمات محتوى معادة الذكر عبر الجمل
refs.reference_density     # الإحالات لكل 100 كلمة
refs.cohesion_score        # مؤشر تماسك مركب من 0.0 إلى 1.0

verdict = coherence(text)
verdict.label             # "strong" / "moderate" / "weak" / "fragmented"
verdict.score             # مجموع موزون من 0.0 إلى 1.0 عبر أربعة محاور
verdict.breakdown         # CoherenceBreakdown لكل محور (قيمة/وزن/إسهام)
verdict.connective_count  # روابط الخطاب الموجودة فعلاً في النص

questions = rquestions(text)
questions.label                # "interrogative-rich" / "moderate" / "plain"
questions.questions            # سجلات RhetoricalQuestion بإزاحات دقيقة
questions.inversion_questions  # أليس، ألم تروا، ألا ترى ...
questions.direct_questions     # هل تدري؟ ...
questions.rhetorical_markers   # من ذا، بأي معنى، كيف يمكن ...
questions.question_density     # الأسئلة لكل 100 كلمة

speech = quotation(text)
speech.label           # "quoted" / "partially_quoted" / "plain"
speech.spans           # سجلات QuotationSpan تغطي بيئات الاقتباس كاملة
speech.quotation_types # {"standard_quotes": 1, "angle_quotes": 1}
speech.partial_count   # بيئات الاقتباس غير المغلقة
speech.quotation_ratio # الكلمات المقتبسة / الكلمات
```

> **205 تصديراً عاماً مسمىً** · حتمي ومحلي بالكامل · بلا نماذج ولا شبكة
> ولا عشوائية · نفس الدخل → نفس الناتج · التكلفة النمطية أقل من 1 ميلي
> ثانية لنص بحجم شاشة

**تنفيذ واحد، ثلاث بوابات، صفر انجراف.** الإصدار 1.40.0 يوجّه معالجات
أوامر السطر `anaphora` و`coherence` و`rquestions` و`quotation` عبر الأسطح
الجديدة: نفس كائنات المحركات، نفس عقد JSON في `to_dict()`، ومكان واحد
للإصلاح.

**إصلاح حقيقي في المحرك يأتي مع السطح.** كان محرك الأسئلة البلاغية يؤكد
رؤوس الاستفهام الثنائية `ألم` / `ألا` فقط إذا تبعها فعل من عائلة كان
(`ألم يكن`...)، فتسربت بصمت أشهر صيغ الاستفهام البلاغي الكلاسيكية —
`ألم تروا` و`ألم نشرح` و`ألا ترى`. الآن أي كلمة تالية تؤكد `ألم` / `ألا`،
بينما تحتفظ `أما` بتأكيد الفعل الصارم لأنها تتضاعف كأداة تأكيد
(`أما أنت` ليست سؤالاً). كما أصبحت الصيغة المشددة `كنّ` تُطابَق بصورتها
المنقّاة `كن` — التنقيح يجري قبل المقارنة، فالمدخل الحرفي القديم لم
يكن قادراً على المطابقة أبداً.

## المحتويات

1. [لماذا سطح التحليل الخطابي](#1-لماذا-سطح-التحليل-الخطابي)
2. [بداية سريعة](#2-بداية-سريعة)
3. [`anaphora()` — من يعود إلى ماذا](#3-anaphora--من-يعود-إلى-ماذا)
4. [`coherence()` — الحكم المحوري الرباعي](#4-coherence--الحكم-المحوري-الرباعي)
5. [`rquestions()` — الاستفهام البلاغي](#5-rquestions--الاستفهام-البلاغي)
6. [`quotation()` — من يتكلم](#6-quotation--من-يتكلم)
7. [الصفوف والنطاقات](#7-الصفوف-والنطاقات)
8. [سجل النتيجة وJSON](#8-سجل-النتيجة-وjson)
9. [سطر الأوامر: الأوامر الأربعة](#9-سطر-الأوامر-الأوامر-الأربعة)
10. [الأخطاء الممكنة](#10-الأخطاء-الممكنة)
11. [وصفات مع بقية صندوق الأدوات](#11-وصفات-مع-بقية-صندوق-الأدوات)
12. [لوكلاء الذكاء الاصطناعي](#12-لوكلاء-الذكاء-الاصطناعي)
13. [أسئلة شائعة](#13-أسئلة-شائعة)

---

## 1. لماذا سطح التحليل الخطابي

الأدوات الجملية تخبرك ماذا تفعل جملة واحدة. الأدوات الخطابية تخبرك ماذا
يفعل **النص**: هل ضمائره تعود إلى مرجعات حقيقية، وهل تقدم جمله موضوعاً
واحداً أم تتفرق، وهل يحتجّ بالاستفهام البلاغي، ومن يتكلم داخل علامات
الاقتباس. وفّر AraNorm هذه المحركات الأربعة كمُحلِّلات وأوامر سطر، لكن كل
مستدعٍ كان مضطراً إلى الاستيراد من `aranorm.analysis.*` وتذكّر أربعة
مسارات وحدات مختلفة. منذ 1.40.0 الأفعال الأربعة استيرادات على المستوى
الأعلى، كأي سطح استدعاء أحادي آخر في المكتبة:

```python
from aranorm import anaphora, coherence, rquestions, quotation
```

الأربعة كلها محركات قواعدية، حتمية بالكامل ومحلية — بلا نماذج ولا شبكة
ولا عشوائية. التكلفة النمطية أقل من ميلي ثانية لنص بحجم شاشة.

## 2. بداية سريعة

```python
from aranorm import anaphora, coherence, rquestions, quotation

# الإحالة — سلاسل الضمائر وأسماء الإشارة والروابط:
refs = anaphora("كتب الطالبُ مقالته وهو يجتهد في هذا المقال الذي يتناول العلم، وفيه ذكر العلمَ والعلماء")
refs.label                    # 'tightly-cohesive'
refs.cohesion_score           # 0.65
refs.attached_pronouns[0].text    # 'مقالته'
refs.demonstratives[0].text       # 'هذا'
refs.relative_references[0].text  # 'الذي'
refs.lexical_rementions           # ['العلم']
refs.reference_density            # 26.6667 (إحالة لكل 100 كلمة)

# الترابط — الحكم الموزون عبر أربعة محاور:
verdict = coherence("العلم نور والعلم عمل والعلم قوة. لذلك طلب العلم فريضة على كل مسلم. ومن هنا يقوم العلم بالعمل. كما أن العلم يرفع صاحب العلم فوق أقرانه. إضافة إلى ذلك، العلم يقود الأمة إلى المجد.")
verdict.label               # 'moderate'
verdict.score               # 0.6191
verdict.connective_count    # 4
verdict.axes["lexical_repeat"]  # 1.0

# الاستفهام البلاغي — الرؤوس الثنائية يؤكدها أي كلمة تالية (إصلاح 1.40.0):
result = rquestions("أليس العلم نوراً؟ ألم تروا أن العمل يرفع صاحبه؟ هذا واضح.")
result.label                # 'interrogative-rich'
result.inversion_questions  # 2
result.questions[1].text    # 'ألم تروا'

# الاقتباس — البيئات المغلقة وغير المغلقة:
speech = quotation('قال الرئيس: "العلم نور" ثم أضاف: «والعمل قيمة»')
speech.label            # 'quoted'
len(speech.spans)       # 2
speech.quotation_types  # {'standard_quotes': 1, 'angle_quotes': 1}

# الدخل الفارغ صالح، وليس خطأ:
anaphora("").label      # 'loose'
coherence("").label     # 'fragmented'
rquestions("").label    # 'plain'
quotation("").label     # 'plain'
```

كل قيمة أعلاه ناتج تنفيذ حقيقي على 1.40.0، التُقط قبل كتابته هنا.

## 3. `anaphora()` — من يعود إلى ماذا

تُعيد `anaphora(text)` سجل `AnaphoraResult` فيه أربع قوائم إحالات قابلة
للعنونة بالإزاحة ومؤشر تماسك مركب:

- **`attached_pronouns`** — الضمائر المتصلة بالأسماء والأفعال
  (`مقالته`، `وفيه`)، مصنفة بالشخص والجندر والعدد
  (`attached_pronoun_masculine-singular` ...).
- **`independent_pronouns`** — الضمائر المنفصلة (`هو`، `هي`، `هم`).
- **`demonstratives`** — إشارات التعيين (`هذا`، `هذه`، `تلك`).
- **`relative_references`** — روابط الموصولة (`الذي`، `التي`).
- **`lexical_rementions`** — كلمات محتوى معادة الذكر في جملتين فأكثر
  (التماسك المعجمي).
- **`reference_density`** — مجموع الإحالات لكل 100 كلمة.
- **`cohesion_score`** — مؤشر مركب من 0.0 إلى 1.0 للتنوع والتغطية.

لكل إحالة تسري `text[mention.start:mention.end] == mention.text` —
الإزاحات تقطع النص المصدر الحقيقي، والتشكيل مضمن.

## 4. `coherence()` — الحكم المحوري الرباعي

تُعيد `coherence(text)` سجل `CoherenceScore` الذي `score` فيه هو المجموع
الموزون لقيم أربعة محاور (كل منها من 0.0 إلى 1.0):

| المحور | الوزن | ماذا يقيس |
| --- | --- | --- |
| `lexical_repeat` | 0.35 | نسبة أزواج الجمل المتجاورة التي تتلامس مفردات محتواها |
| `connectors` | 0.25 | كثافة روابط الخطاب (تتشبع عند 0.25 لكل كلمة محتوى) |
| `sentence_balance` | 0.15 | 1 ناقص التباين المعياري لأطوال الجمل |
| `topic_consistency` | 0.25 | نسبة كلمات المحتوى الواقعة في أكثر من جملة |

تسجّل قائمة `breakdown` قيمة كل محور ووزنه وإسهامه، فالحكم المنخفض يُظهر
دائماً *أي* محور سحبه إلى الأسفل:

```python
verdict = coherence("ذهب الولد إلى السوق. السماء زرقاء اليوم. الكتاب على الطاولة.")
verdict.label          # 'weak'
verdict.score          # 0.3359
verdict.connective_count  # 2
verdict.axes["topic_consistency"]  # 0.0 — ثلاثة مواضيع لا صلة بينها
```

النص الموحد فعلاً يهبط في `moderate` (≥ 0.5)؛ أما `strong` (≥ 0.7) فيتطلب
تكراراً معجمياً عالياً *وروابطَ كثيفة *ومفردات موضوع متسقة معاً في الوقت
نفسه — وهو أمر نادر عمداً في النثر الطبيعي.

## 5. `rquestions()` — الاستفهام البلاغي

تُعيد `rquestions(text)` سجل `RhetoricalQuestionsResult` فيه ثلاث عائلات
أسئلة:

- **`inversion`** — الاستفهامات الإنكارية التقريرية: المفردات `أليس`
  و`ألست` و`أليست`، والرؤوس الثنائية `ألم` / `ألا` / `أما` المؤكدة بالكلمة
  التالية. منذ 1.40.0 أي كلمة تالية تؤكد `ألم` / `ألا`:

  ```python
  result = rquestions("أليس الوقت قد حان؟ ألم نقل لكم؟ هل تدري؟")
  result.inversion_questions  # 2  (أليس + ألم نقل — قبل 1.40.0: 1)
  result.direct_questions     # 1  (هل)
  result.question_density     # 33.3333
  ```

- **`direct`** — أدوات الاستفهام المحايدة المغلقة بـ `؟` (`هل تدري؟`،
  `أتدري ما يحدث؟`).
- **`marker`** — علامات خطابية مرافقة للسؤال البلاغي (`من ذا`، `بأي
  معنى`، `كيف يمكن`، `أفلا` ...).

`question_density` هي الأسئلة لكل 100 كلمة؛ وصفوف الصف هي
`interrogative-rich` / `moderate` / `plain`.

## 6. `quotation()` — من يتكلم

تُعيد `quotation(text)` سجل `QuotationResult` يعيّن بيئات الاقتباس عبر
العائلات المتعرف عليها:

```python
speech = quotation('قال الرئيس: "العلم نور" ثم أضاف: «والعمل قيمة»')
speech.label           # 'quoted'
speech.quotation_ratio # 0.5
speech.spans[0]        # QuotationSpan(text='"العلم نور"', category='standard_quotes', start=12, end=23)
speech.spans[1]        # QuotationSpan(text='«والعمل قيمة»', category='angle_quotes', start=33, end=46)
```

البيئات غير المغلقة تُحصى ولا تُهمَل بصمت:

```python
speech = quotation('قال: "العلم نور وما زال')
speech.label          # 'partially_quoted'
speech.partial_count  # 1
speech.spans          # []
```

الصفوف: `quoted` (بيئات مغلقة موجودة)، `partially_quoted` (غير مغلقة
فقط)، `plain` (لا شيء).

## 7. الصفوف والنطاقات

| الدالة | صفوف الصف | المعنى |
| --- | --- | --- |
| `anaphora()` | `tightly-cohesive` | سلاسل إحالة كثيفة ومتنوعة |
| | `moderate` | تماسك عادي |
| | `loose` | إحالات قليلة أو معدومة (وكذلك: الدخل الفارغ) |
| `coherence()` | `strong` (≥ 0.7) | المحاور الأربعة عالية معاً |
| | `moderate` (≥ 0.5) | نص موحد |
| | `weak` (≥ 0.3) | متشتت |
| | `fragmented` | متفرق أو فارغ |
| `rquestions()` | `interrogative-rich` | كثافة أسئلة عالية |
| | `moderate` | استفهام بعض |
| | `plain` | لا أسئلة (وكذلك: الدخل الفارغ) |
| `quotation()` | `quoted` | بيئات مغلقة موجودة |
| | `partially_quoted` | غير مغلقة فقط |
| | `plain` | لا شيء (وكذلك: الدخل الفارغ) |

## 8. سجل النتيجة وJSON

كل نتيجة dataclass مع `to_dict()` و`to_json()`. مفاتيح القاموس هي بالضبط
مفاتيح `--json` في سطر الأوامر:

```python
import json
payload = json.loads(rquestions("أليس العلم نوراً؟ ألم تروا أن العمل يرفع صاحبه؟ هذا واضح.").to_json())
payload["questions"][1]
# {'text': 'ألم تروا', 'question_type': 'inversion', 'start': 18, 'end': 26}
```

خصائص السجل تحفظ دقة الفواصل الكاملة؛ بينما `to_dict()` وJSON في سطر
الأوامر يقربان إلى 4 خانات عشرية (`cohesion_score` 0.65،
`reference_density` 26.6667، `question_density` 18.1818،
`quotation_ratio` 0.5، `score` 0.6191).

## 9. سطر الأوامر: الأوامر الأربعة

الأوامر الأربعة تقبل `[text?] [-f FILE] [--json]` مع البديل stdin:

```console
$ aranorm anaphora "كتب الطالبُ مقالته وهو يجتهد في هذا المقال الذي يتناول العلم، وفيه ذكر العلمَ والعلماء"
Text         : مقالته
Label        : tightly-cohesive
Attached     : 2   Independent  : 0   Demonstrative: 1   Relative     : 1
Re-mentions  : 1  |  Cohesion     : 0.6500  |  Density      : 26.6667 per 100 words
Words        : 15  |  Sentences  : 2
Re-mentioned : العلم

$ aranorm rquestions "أليس العلم نوراً؟ ألم تروا أن العمل يرفع صاحبه؟ هذا واضح."
Text         : أليس
Questions    : 2 (interrogative-rich)
Inversion    : 2   Direct       : 0   Markers      : 0
Density      : 18.1818 per 100 words
  [inversion] أليس (0:4)
  [inversion] ألم تروا (18:26)

$ aranorm coherence "العلم نور والعلم عمل والعلم قوة. لذلك طلب العلم فريضة على كل مسلم. ومن هنا يقوم العلم بالعمل. كما أن العلم يرفع صاحب العلم فوق أقرانه. إضافة إلى ذلك، العلم يقود الأمة إلى المجد."
Text       : العلم نور والعلم عمل والعلم قوة. لذلك طلب العلم فريضة على كل مسلم. ومن هنا يقوم 
Score      : 0.6191 (moderate)
Sentences  : 5
Connectives: 4

Axis breakdown:
  lexical_repeat       1.0000 (weight 0.35)
  connectors           0.5000 (weight 0.25)
  sentence_balance     0.8938 (weight 0.15)
  topic_consistency    0.0400 (weight 0.25)

$ aranorm quotation 'قال الرئيس: "العلم نور" ثم أضاف: «والعمل قيمة»'
Words        : 8
Quotation    : 0.5000 (quoted)
Types        : standard_quotes=1, angle_quotes=1
Partial      : 0
  standard_quotes  '"العلم نور"'
  angle_quotes     '«والعمل قيمة»'
```

كل ناتج ملتقط أعلاه مطابق بايت-ببايت لتنفيذ حقيقي على 1.40.0.

## 10. الأخطاء الممكنة

- الدخل غير `str` يرفع `InvalidTextError` (`anaphora(12345)`).
- الدخل الفارغ أو الفاضي من الفراغات **صالح** للدوال الأربع — `loose` /
  `fragmented` (نقاط 0.0) / `plain` / `plain`.
- `--file` إلى مسار مفقود يطبع `Error: file not found: <path>` ويعيد رمز
  خروج 1.

## 11. وصفات مع بقية صندوق الأدوات

```python
from aranorm import anaphora, coherence, rquestions, quotation, style, fillers

# بوابة تحريرية: الترابط والحشو معاً يصطادان المسودات المتعرجة
verdict = coherence(draft)
noise = fillers(draft)
if verdict.label in ("weak", "fragmented") and noise.label != "clean":
    ...  # أرسل لإعادة الكتابة

# تعدين المقابلات: من قال ماذا
speech = quotation(transcript)
refs = anaphora(speech.spans[0].text)  # تتبّع الضمائر داخل الاقتباس

# بصمة الإقناع: الاستفهام البلاغي + السجل
result = rquestions(op_ed)
tone = style(op_ed)
print(result.label, tone.label)
```

## 12. لوكلاء الذكاء الاصطناعي

- **استورد مرة، استدعِ مباشرة**: `from aranorm import anaphora,
  coherence, rquestions, quotation` — بلا استيرادات عميقة ولا تهيئة.
- **الإزاحات قابلة للعنونة**: في `anaphora()` و`rquestions()` و
  `quotation()` تسري `text[span.start:span.end] == span.text` لكل سجل —
  آمنة للاقتباس في الواجهات والفروقات والمُبرزات.
- **حتمي**: نفس الدخل → نفس الناتج عبر العمليات؛ آمن للتثبيت في الاختبارات.
- **عقد JSON**: مفاتيح `result.to_dict()` هي بالضبط مفاتيح `--json` في
  سطر الأوامر؛ و`result.to_json()` جاهز للتضمين في ردود الوكيل.
- **مكافئة سطر الأوامر**: `aranorm anaphora|coherence|rquestions|quotation [text?] [-f FILE] [--json]`.
- **الدخل الفارغ صالح** وليس استثناء أبداً: `loose` / `fragmented` /
  `plain` / `plain`.

## 13. أسئلة شائعة

**س: هل تحتاج الدوال الأربع نماذج أو وصولاً للشبكة؟**
لا. الأربعة محركات قواعدية فوق معاجم وأنماط بنائية، محلية بالكامل
وحتمية.

**س: لماذا لم يُكتشف ألم تروا قبل 1.40.0؟**
كان رأسا الاستفهام الثنائيان `ألم` / `ألا` يؤكدان فقط بعائلة كان
(`ألم يكن`)، فسقط كل فعل تالٍ آخر (`ألم تروا`، `ألم نشرح`). الآن أي كلمة
تالية تؤكدهما؛ وتبقى `أما` صارمة لأن `أما أنت` أداة تأكيد لا سؤال.

**س: لماذا يصعب الحصول على حكم coherence بصف strong؟**
يحتاج `strong` المحاور الأربعة عالية في وقت واحد: جمل متجاورة تتشارك
المفردات، وروابط كثيفة، وأطوالاً متوازنة، وموضوعاً واحداً متكرراً. النثر
الطبيعي نادراً ما يعظّم الأربعة معاً — و`moderate` هو الحكم الصادق للنص
الموحد فعلاً.

**س: ما الفرق بين `anaphora()` وأمر pronouns؟**
أمر `pronouns` يحصي وقوعات الضمائر (منظور صرفي)؛ أما `anaphora()` فيرسم
*الإحالات* عبر الجمل ويجمع درجة التماسك (منظور خطابي).

**س: هل الكثافات خام أم مقربة؟**
خصائص السجل تحفظ الدقة الكاملة؛ و`to_dict()` وJSON في سطر الأوامر يقربان
إلى 4 خانات عشرية.

**س: هل يفهم `quotation()` الاقتباس المتداخل؟**
كل بيئة متعرف عليها تُبلَّغ كسلسلة واحدة مع صنفها؛ وغير المغلقة تحصى في
`partial_count` ولا تُهمَل.
