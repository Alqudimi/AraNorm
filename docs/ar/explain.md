# الشرح — تتبّع ماذا فعل التطبيع معالجاً بمعالج (قبل/بعد)

**أرَنورم v1.23.0** · `explain_normalization()` · `ExplainResult` · `ExplainStep` · سطر الأوامر `aranorm explain`

سؤال «لماذا أصبح نصي هكذا؟» يجيب عنه أمر `explain` الآن. يعيد `explain` تشغيل
الخط الحقيقي على مُدخلك الحقيقي **معالجاً بمعالج** ويسجّل ما فعله كل معالج:
اسمه، وطاقته (تنظيف/تطبيع)، وهل غيّر النص، وسلسلتي «قبل/بعد» الحرفيتين. إنه
سجلّ التدقيق الكامل لأي عملية تطبيع.

الضمانة التي تجعله موثوقاً:

> **`final_text` الناتج عن إعادة التشغيل مطابق بايتياً ببايت لـ
> `ArabicNormalizationPipeline.process(text).normalized_text`** بالضبط لنفس
> الإعدادات والمُدخل. الشرح والتنفيذ لا يمكن أن يفترقا أبداً — هذه المساواة
> مُتحقَّق منها بالاختبارات لكل preset.

---

## المحتويات

1. [لماذا explain](#1-لماذا-explain)
2. [البداية السريعة](#2-البداية-السريعة)
3. [كائنات النتيجة](#3-كائنات-النتيجة)
4. [الـ presets وعدد الخطوات](#4-الـ-presets-وعدد-الخطوات)
5. [الخطوط المخصصة: كلمات الوقف وأهداف اللهجة](#5-الخطوط-المخصصة-كلمات-الوقف-وأهداف-اللهجة)
6. [استخدام سطر الأوامر](#6-استخدام-سطر-الأوامر)
7. [للوكلاء الأذكياء](#7-للوكلاء-الأذكياء)
8. [العلاقة بـ steps_trace](#8-العلاقة-بـ-steps_trace)
9. [أسئلة شائعة](#9-أسئلة-شائعة)

---

## 1. لماذا explain

- **تصحيح مخرج مفاجئ.** «فقد نصي التشكيل والمسافة المزدوجة — أي معالج فعل
  ذلك؟» نداء واحد يسردها كلها بالنصوص الحرفية.
- **الثقة قبل اعتماد preset.** قارن `standard` بـ `deep` على عيّنة حقيقية
  وشاهد بالضبط ما يضيفه الـ preset العدواني.
- **تحقّق الوكلاء.** يستطيع مساعد الذكاء الاصطناعي نداء `explain --json`
  والتأكد من المعالجات التي عملت ثم شرح التحويل للمستخدم بلغته دون قراءة أي
  توثيق.
- **فحوص CI.** سلسِل العملية كاملة بـ `to_json()` وقارنها بلقطة مخزّنة
  لالتقاط أي تغيير غير مقصود في القواميس أو الكود.

---

## 2. البداية السريعة

```python
from aranorm import explain_normalization

result = explain_normalization("مَرْحَبًا  بالعالم", preset="standard")
print(result.preset)              # "standard"
print(result.total_step_count)    # 15
print(result.changed_step_count)  # 2
for step in result.changed_steps():
    print(step.stage, step.name, step.before, "->", step.after)
print(result.final_text)
```

مخرَج مُنفَّذ فعلياً:

```text
standard
15
2
cleaner.normalize_whitespace مَرْحَبًا  بالعالم -> مَرْحَبًا بالعالم
normalizer.normalize_diacritics مَرْحَبًا بالعالم -> مرحبا بالعالم
مرحبا بالعالم
```

والضمانة مُتحقَّق منها حيّاً:

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig, explain_normalization

text = "مَرْحَبًا  بالعالم"
replay = explain_normalization(text, preset="standard")
pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard"))
assert replay.final_text == pipeline.process(text).normalized_text
```

لا مخرَج — التأكيد يصحّ ببساطة (ويصحّ لكل preset في مجموعة الاختبارات).

---

## 3. كائنات النتيجة

### `ExplainResult`

| الحقل | النوع | المعنى |
|---|---|---|
| `input_text` | `str` | النص المُدخل بعد التحقق (وبعد الـ hook عند وجوده) |
| `preset` | `str` | اسم الـ preset الذي عمل به الخط (`"standard"` افتراضياً) |
| `final_text` | `str` | النص المُطبَّع — مطابق لـ `pipeline.process(...).normalized_text` |
| `dialect` | `Optional[str]` | علامة اللهجة المحدَّدة للنص النهائي (مثل `"MSA"` أو `"GLF"`) |
| `dialect_confidence` | `Optional[float]` | ثقة المُحدِّد — القيمة الخام نفسها التي يبلغ عنها الخط |
| `steps` | `List[ExplainStep]` | سجلات مرتَّبة، سجل لكل معالج |
| `msa_text` | `Optional[str]` | نسخة MSA عند ضبط `dialect_target` |
| `coda_text` | `Optional[str]` | نسخة CODA عند ضبط `dialect_target` |
| `stop_words_summary` | `Optional[dict]` | ملخّص صغير آمن للـ JSON عند تمكين طاقم كلمات الوقف |

| العضو | ما يفعله |
|---|---|
| `total_step_count` | عدد المعالجات التي عملت |
| `changed_step_count` | عدد المعالجات التي عدّلت النص |
| `changed_steps()` | الخطوات التي `changed=True` فقط، بترتيب التنفيذ |
| `to_dict()` | قاموس آمن للـ JSON (يضيف العددين) |
| `to_json(indent=2)` | سلسلة JSON |
| `ExplainResult.from_dict(data)` | إعادة بناء مطابقة — `from_dict(r.to_dict()) == r` |

### `ExplainStep`

| الحقل | النوع | المعنى |
|---|---|---|
| `stage` | `str` | `"cleaner"` أو `"normalizer"` |
| `name` | `str` | الاسم المسجَّل للمعالج، مثل `"normalize_diacritics"` |
| `changed` | `bool` | يساوي تماماً `before != after` |
| `before` | `str` | النص المُدخل إلى هذا المعالج |
| `after` | `str` | النص الناتج عنه |
| `summary` | `str` | `"unchanged"` أو `"edited region: -7 chars, +3 chars (length 17 -> 13)"` |

يقتطع `summary` البادئة واللاحقة المشتركتين فيذكر حجم المنطقة المعدَّلة، وهو
حتمي (بلا أوقات ولا تغيّر بين التشغيلات).

حمولة JSON الكاملة لخطوة معدِّلة واحدة (مُنفَّذة):

```json
{
  "stage": "cleaner",
  "name": "normalize_whitespace",
  "changed": true,
  "before": "مَرْحَبًا  بالعالم",
  "after": "مَرْحَبًا بالعالم",
  "summary": "edited region: -1 chars, +0 chars (length 18 -> 17)"
}
```

---

## 4. الـ presets وعدد الخطوات

عدد الخطوات = عدد المعالجات الممكَّنة. مُنفَّذ على `"مَرْحَبًا  بالعالم"`:

| Preset | الخطوات | المعدِّلة | ملاحظات |
|---|---|---|---|
| `light` | 12 | 2 | المسافات + التشكيل |
| `standard` | 15 | 2 | يضيف الليغاتورات والألف والهمزة والأرقام والترقيم والتباعد |
| `deep` | 16 | 2 | يضيف إزالة غير العربي |
| `social_media` | 18 | 2 | يحفظ معالجة الإيموجي والهاشتاق والمنشن |

وتمرير `PipelineConfig` يعطّل معالجات فيتقلصت القائمة تبعاً لذلك — التتبّع
يعكس دائماً الإعداد الحقيقي.

---

## 5. الخطوط المخصصة: كلمات الوقف وأهداف اللهجة

الطواقم الجانبية تُشرَح أيضاً دون تلويث السلسلة الرئيسية:

```python
from aranorm import PipelineConfig, StopWordsConfig, explain_normalization

config = PipelineConfig(preset="standard", stop_words_config=StopWordsConfig(mode="remove", scope="universal"))
result = explain_normalization("أنا سعيد جداً اليوم", config=config)
print(result.total_step_count, result.changed_step_count)
print(result.final_text)
print(result.stop_words_summary)
```

مخرَج مُنفَّذ فعلياً:

```text
15 2
انا سعيد جدا اليوم
{'found': ['اليوم', 'انا', 'جدا'], 'removed_text': 'سعيد', 'processed_text': 'سعيد', 'applied_steps': ['scope:universal', 'mode:remove']}
```

لاحظ التصميم: طاقم كلمات الوقف لا يعيد كتابة السلسلة الرئيسية أبداً
(`final_text` يبقى مخرَج المُطبِّع — تماماً كما يبلغ `pipeline.process(...)`)
وأثره يُبلَّغ في `stop_words_summary` بدلاً من ذلك.

أهداف اللهجة بالمثل:

```python
r2 = explain_normalization("شلونك اليوم؟", config=PipelineConfig(preset="standard", dialect_target="msa"))
print(r2.final_text)  # شلونك اليوم?
print(r2.msa_text)    # كيف حالك اليوم?
```

مخرَج مُنفَّذ فعلياً:

```text
final: شلونك اليوم?
msa: كيف حالك اليوم?
```

ويُمتلئ `coda_text` بدلاً منه عند `dialect_target="coda"`.

ويمكنك شرح خط بنيته مسبقاً — تُعاد استخدام hooks وإعداداته وحدوده كما هي:

```python
pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="deep"))
result = explain_normalization("مرحبا  بالعالم", pipeline=pipeline)
```

---

## 6. استخدام سطر الأوامر

```text
aranorm explain [TEXT] [--file/-f FILE] [--preset PRESET] [--changed-only] [--json]
```

| الخيار | المعنى |
|---|---|
| `TEXT` (موضعي) | النص المطلوب شرحه؛ احذفه للقراءة من `--file` أو stdin |
| `--file`، `-f` | قراءة النص من ملف UTF-8 |
| `--preset` | `light` أو `standard` (الافتراضي) أو `deep` أو `social_media` |
| `--changed-only` | طباعة المعالجات المعدِّلة فقط |
| `--json` | طباعة الحمولة الكاملة المقروءة آلياً |

رموز الخروج: `0` نجاح · `1` ملف إدخال غير مقروء أو خطأ تشغيل · `2` لم يُقدَّم
نص إدخال.

المخرَج البشري (مُنفَّذ):

```text
$ aranorm explain "مَرْحَبًا  بالعالم"
Preset : standard
Steps  : 15 total, 2 changed
Dialect: MSA
  [cleaner.remove_html_tags] unchanged (unchanged)
  [cleaner.remove_urls] unchanged (unchanged)
  [cleaner.remove_emails] unchanged (unchanged)
  [cleaner.normalize_whitespace] changed (edited region: -1 chars, +0 chars (length 18 -> 17))
      before: مَرْحَبًا  بالعالم
      after : مَرْحَبًا بالعالم
  [normalizer.normalize_unicode] unchanged (unchanged)
  [normalizer.normalize_ligatures] unchanged (unchanged)
  [normalizer.normalize_alef] unchanged (unchanged)
  [normalizer.normalize_alef_maqsura] unchanged (unchanged)
  [normalizer.normalize_hamza] unchanged (unchanged)
  [normalizer.normalize_diacritics] changed (edited region: -7 chars, +3 chars (length 17 -> 13))
      before: مَرْحَبًا بالعالم
      after : مرحبا بالعالم
  [normalizer.normalize_tatweel] unchanged (unchanged)
  [normalizer.normalize_digits] unchanged (unchanged)
  [normalizer.normalize_punctuation] unchanged (unchanged)
  [normalizer.fix_spacing] unchanged (unchanged)
  [normalizer.normalize_whitespace] unchanged (unchanged)
Final  : مرحبا بالعالم
```

التغييرات فقط (`--changed-only`، مُنفَّذ):

```text
$ aranorm explain "أنا سعيد جداً اليوم" --preset light --changed-only
Preset : light
Steps  : 12 total, 2 changed
Dialect: MSA
  [normalizer.normalize_alef] changed (edited region: -1 chars, +1 chars (length 19 -> 19))
      before: أنا سعيد جداً اليوم
      after : انا سعيد جداً اليوم
  [normalizer.normalize_diacritics] changed (edited region: -1 chars, +0 chars (length 19 -> 18))
      before: انا سعيد جداً اليوم
      after : انا سعيد جدا اليوم
Final  : انا سعيد جدا اليوم
```

ويطبع `--json` حمولة `ExplainResult.to_dict()` الكاملة (الشكل المُنفَّذ):

```text
$ aranorm explain "مَرْحَبًا  بالعالم" --json
{
  "input_text": "مَرْحَبًا  بالعالم",
  "preset": "standard",
  "final_text": "مرحبا بالعالم",
  "dialect": "MSA",
  "dialect_confidence": 0.4,
  "total_step_count": 15,
  "changed_step_count": 2,
  "steps": [ ... 15 step objects ... ],
  "msa_text": null,
  "coda_text": null,
  "stop_words_summary": null
}
```

---

## 7. للوكلاء الأذكياء

صُمِّم `explain` **أداة تحقُّق** للمساعدين والوكلاء:

1. **فحص ذاتي قبل الإجابة.** بعد التطبيع بـ `aranorm normalize --json` يمكن
   للوكيل نداء `aranorm explain --json` بنفس المُدخل والتأكد من المعالجات
   التي عملت، ثم شرح التغييرات للمستخدم بلغة طبيعية مستخدماً `step.name` و
   `step.summary`.
2. **اختيار الـ preset.** شغّل `explain` مرتين بـ `--preset standard` ثم
   `--preset deep` على عيّنة ممثِّلة، وقارن `changed_step_count` وأسماء
   الخطوات، واختر أخف preset يحقق المهمة.
3. **عقد JSON.** إن `to_dict()` حتمي وآمن للـ JSON: حقول نصية حيث يهم
   المحتوى وأعداد حيث يهم البنيو، بلا أوقات. ويعيد
   `ExplainResult.from_dict()` الكائن المطابق تماماً.

```python
import json, subprocess

proc = subprocess.run(
    ["aranorm", "explain", "مَرْحَبًا  بالعالم", "--json"],
    capture_output=True, text=True, check=True,
)
payload = json.loads(proc.stdout)
report = [
    f"{s['stage']}.{s['name']}: {s['summary']}"
    for s in payload["steps"]
    if s["changed"]
]
print("\n".join(report))
```

مخرَج مُنفَّذ فعلياً:

```text
cleaner.normalize_whitespace: edited region: -1 chars, +0 chars (length 18 -> 17)
normalizer.normalize_diacritics: edited region: -7 chars, +3 chars (length 17 -> 13)
```

---

## 8. العلاقة بـ steps_trace

كان للخط أصلًا `PipelineConfig(emit_steps_trace=True)` الذي يمتلئ عنده
`NormalizationResult.steps_trace` بأزواج `(step_name, action)` — سجل «أسماء
فقط» مختصر. و`explain` هو المستوى التالي:

| | `steps_trace` | `explain_normalization` |
|---|---|---|
| ما هو | أزواج `(name, action)` | سجلات كاملة لكل معالج |
| قبل/بعد | — | نصوص حرفية لكل خطوة |
| يتطلب تعديل إعدادات الخط | نعم (`emit_steps_trace`) | لا — دالة/أمر منفصل |
| الـ presets والطواقم الجانبية | داخل التشغيلة | يشرح أيضاً طواقم الوقف واللهجة |
| التسلسل | قائمة أزواج | `to_dict()` / `to_json()` مع العددين |

استخدم `steps_trace` حين تحتاج الأسماء داخل التشغيلة القائمة، و`explain` حين
تحتاج القصة كاملة.

---

## 9. أسئلة شائعة

**س: هل يشغّل `explain` الخط مرتين (أبطأ)؟**
يشغّل كل معالج مرة واحدة بترتيب الخط نفسه مبنياً النتيجة تدريجياً. لا يستدعي
`pipeline.process()`؛ وتصحّ المساواة مع `normalized_text` لأن إعادة التشغيل
تنفّذ قائمة المعالجات المطابقة تماماً (مُتحقَّق منها بالاختبارات عبر الـ
presets).

**س: لماذا تبدو `dialect_confidence` مثل `0.6600000000000001`؟**
إنها القيمة العائمة الخام التي ينتجها مُحدِّد اللهجة — القيمة نفسها التي
يبلغ عنها `NormalizationResult.to_dict()`. لا يعيد `explain` تدوير قيم الخط
إطلاقاً، فيتفق السطحان دائماً.

**س: هل الخطوات «غير المعدِّلة» مفيدة؟**
نعم: تثبت أن معالجاً **عمل** وفعل شيئاً عمداً (لم يغيّر شيئاً) (مثل
`normalize_alef` على نص بلا همزات). هذا يفرّق بين «المعالج معطَّل» و«المعالج
ممكَّن وغير منطبق».

**س: هل يغيّر المُدخل؟**
لا. `explain` إعادة تشغيل نقيّة؛ تُحترم الـ hooks لكن لا تُسجَّل مقاييس الخط
ولا تُستدعى آليات البث أو الدفعات.

**س: من أين تأتي أسماء المعالجات؟**
من `name` المسجَّل لكل معالج (السلاسل نفسها التي تظهر في
`ProcessorContext.applied_steps` وفي [معالجات](processors.md)).

---

*ذات صلة: [مرجع سطر الأوامر](cli.md) · [المعالجات](processors.md) ·
[الإعدادات](configuration.md) · [المرجع البرمجي](api.md) ·
[مساعدو الذكاء الاصطناعي والوكلاء](ai-assistants.md)*
