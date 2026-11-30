# نماذج التعلم الآلي والمحركات الخلفية الاختيارية

> **النسخة الإنجليزية:** [ML Models & Optional Backends — النماذج والخلفيات الاختيارية](../models.md)

تُثبِّت نواة AraNorm **صفر تبعيات من طرف ثالث**، ومع ذلك يعمل تحديد اللهجة، وإعادة الكتابة من اللهجة إلى الفصحى الحديثة (MSA)، والتدوين وفق CODA — كلها فور التثبيت دون أي إعداد إضافي. تعمل هذه القدرات لأن الافتراضيات هي محركات **استدلال قاعدي (heuristic)** سريعة وحتمية. يوثّق هذا الدليل طبقة التعلم الآلي الاختيارية التي تعمل *فوق* تلك النواة: أصناف محوّلات النماذج (model adapters) في `aranorm.models`، والمحركات الخلفية (backends) من Transformers و CAMeL Tools التي تغلفها، وأوامر التثبيت الدقيقة، وأعلام الإعداد التي تبدّل المحركات، وسلوك التراجع (fallback) الذي تحصل عليه حين تكون المكتبات الثقيلة غائبة.

إن لم تقرأ سوى قسم واحد، فاجعله [جولات السيناريوهات](#جولات-السيناريوهات) — فهو يُظهر كل مستوى يعمل جنباً إلى جنب.

---

## جدول المحتويات

1. [فلسفة التصميم: الاستدلال القاعدي أولا والنماذج اختيارية](#فلسفة-التصميم-الاستدلال-القاعدي-أولا-والنماذج-اختيارية)
2. [التثبيت: الحزم الاختيارية (extras)](#التثبيت-الحزم-الاختيارية-extras)
3. [طبقة محولات النماذج](#طبقة-محولات-النماذج)
4. [المحرك الخلفي Transformers](#المحرك-الخلفي-transformers)
5. [تكامل CAMeL Tools](#تكامل-camel-tools)
6. [توصيل النماذج بخط المعالجة](#توصيل-النماذج-بخط-المعالجة)
7. [أداة تطبيع HuggingFace `datasets`](#أداة-تطبيع-huggingface-datasets)
8. [أعلام الإعداد التي تحكم سلوك النماذج](#أعلام-الإعداد-التي-تحكم-سلوك-النماذج)
9. [جولات السيناريوهات](#جولات-السيناريوهات)
10. [المقايضات بين الأداء والجودة](#المقايضات-بين-الأداء-والجودة)
11. [استكشاف الأخطاء وإصلاحها](#استكشاف-الأخطاء-وإصلاحها)

---

## فلسفة التصميم: الاستدلال القاعدي أولا والنماذج اختيارية

لكل قدرة في AraNorm تنفيذ خالٍ من التبعيات، ومسار ترقية مدعوم بالنماذج — *فقط حين تطلبه*:

| القدرة | المحرك الافتراضي (متاح دائماً) | الترقية المدعومة بالنماذج |
|---|---|---|
| تحديد اللهجة | علامات معجمية موزونة لـ10 تصنيفات (`EGY, GLF, LEV, IRQ, NOR, TUN, MSA, YEM, SDN, MTN`) | مُحدِّد مُدرَّب مسبقاً من CAMeL Tools — دقة تتجاوز 90% على مدونة MADAR (الحزمة `[camel]`) |
| إعادة الكتابة من اللهجة إلى الفصحى | `RuleBasedMSAStrategy` — إعادة كتابة كلمات كاملة من ملف `dialect_mappings.json` المضمّن | محوّل Seq2Seq (الحزمة `[ml]`، `MSAModel`) |
| التدوين وفق CODA من اللهجة | `RuleBasedCODAStrategy` — تصحيحات إملائية متحفظة | محوّل Seq2Seq (الحزمة `[ml]`، `CODAModel`) |
| النقل الحرفي للعربيزي | جداول أرقام/حروف حتمية داخل `ArabiziProcessor` | — (لا يوجد مستوى تعلم آلي؛ الجداول هي العمل كله) |

ثلاث قواعد تجعل هذا آمناً في الإنتاج:

1. **استيراد `aranorm` لا يحتاج أبداً إلى `transformers` أو `torch` أو `camel_tools`.** في `pyproject.toml` قائمة `dependencies` الأساسية فارغة حرفياً؛ واستيرادات التعلم الآلي تحدث *داخل* الدوال، عند وقت الاستدعاء.
2. **لا تُحمَّل النماذج أبداً عند الإنشاء.** كل صنف محوّل كسول — إنشاء `MSAModel("...")` أو `DialectIDModel()` لا يكلف شيئاً، ولا يلامس الشبكة، ولا يستورد شيئاً ثقيلاً. تُحمَّل الأوزان عند أول استدعاء تنبؤ.
3. **الاختياري يبقى اختيارياً.** المكتبة المفقودة لا تُتجاهل بصمت أبداً: إذا *طلبت صراحةً* مساراً مدعوماً بالنماذج، تحصل على `IntegrationUnavailableError` دقيق يذكر أمر `pip install` المطلوب بالضبط. وإن لم تطلبه، يعمل مستوى الاستدلال القاعدي ولا يُرفع أي استثناء أبداً.

---

## التثبيت: الحزم الاختيارية (extras)

الحزم الاختيارية (extras) معرّفة في `pyproject.toml`. الأسماء والمحتويات بالضبط:

```bash
# CAMeL Tools — model-based dialect identification (MADAR corpus, >90% accuracy)
pip install "aranorm[camel]"
# → camel-tools>=1.5.0

# Neural CODA / MSA normalization via HuggingFace Seq2Seq models
pip install "aranorm[ml]"
# → transformers>=4.30.0, torch>=2.0.0, sentencepiece>=0.1.99

# Everything: all integrations + all optional libraries
pip install "aranorm[full]"
# → camel-tools>=1.5.0, pyarabic>=0.6.0, tnkeeh>=0.0.9, tahdheeb>=0.1.1,
#   transformers>=4.30.0, torch>=2.0.0, sentencepiece>=0.1.99,
#   emoji>=2.0.0, regex>=2023.0.0, tqdm>=4.65.0
```

> **تلميح:** الحزمة `[ml]` تثبّت PyTorch — تنزيل بحجم عدة غيغابايتات على معظم المنصات. وهذا تحديداً سبب كونها *ليست* جزءاً من التثبيت الافتراضي. النواة (الإعدادات المسبقة الأربعة كلها، كلمات الوقف، 45+ محللاً، واجهة سطر الأوامر، خادم HTTP) لا تحتاجها أبداً.

الإصدارات المدعومة من Python هي 3.9 – 3.13. أداة تطبيع HuggingFace `datasets` المشروحة [أدناه](#أداة-تطبيع-huggingface-datasets) *ليست* جزءاً من أي حزمة اختيارية — تحتاج إلى `pip install datasets` بسيطة.

---

## طبقة محولات النماذج

تسكن المحوّلات كلها في `aranorm.models` وتُعاد تصديرها في أعلى الحزمة:

```python
from aranorm.models import CODAModel, DialectIDModel, MSAModel
```

### `TransformersSeq2SeqModel` — الأساس الكسول المشترك

الصنفان `MSAModel` و `CODAModel` غلافان رفيعان فوق صنف أساس واحد (قابل للاستيراد بالاسم `aranorm.models._transformers_model.TransformersSeq2SeqModel` حين تريد غلاف Seq2Seq عاماً بلا رأي مسبق حول الهدف):

| العضو | التوقيع | السلوك |
|---|---|---|
| المُنشئ | `TransformersSeq2SeqModel(model_name, device=None, max_new_tokens=128)` | يخزّن المعاملات فقط — لا تنزيل ولا استيراد لـ `transformers` |
| `predict` | `predict(text: str) -> str` | يفوّض إلى `predict_batch([text])`؛ صيغة ملائمة لنص واحد |
| `predict_batch` | `predict_batch(texts: List[str]) -> List[str]` | يحمّل النموذج عند أول استدعاء، ويقطّع بـ `padding=True, truncation=True, max_length=512`، ويولّد في **تمريرة أمامية واحدة**، ويفك الترميز بـ `skip_special_tokens=True`. القائمة الفارغة ← `[]` دون تحميل أي شيء |
| `is_loaded` | `is_loaded() -> bool` | `True` بمجرد إقامة المقطّع (tokenizer) وأوزان النموذج في الذاكرة |
| `unload` | `unload() -> None` | يُسقط مراجع المقطّع والنموذج؛ الاستدعاء التالي يعيد التحميل |

معاملات المُنشئ:

- **`model_name`** — أي معرّف على Hugging Face Hub لنموذج Seq2Seq (مثل `"Helsinki-NLP/opus-mt-ar-ar"`). لا قيمة افتراضية: أنت من يختار النموذج.
- **`device`** — سلسلة جهاز torch (`"cpu"` أو `"cuda:0"`). عند تمريرها يُنقل إليها *كلٌّ من* النموذج وموترات المدخلات المشفرة. وعندما تكون `None` يبقى النموذج على جهازه الافتراضي.
- **`max_new_tokens`** — ميزانية التوليد لكل مدخل، والافتراضي `128`.

### `MSAModel` — من اللهجة إلى الفصحى الحديثة

```python
from aranorm.models import MSAModel

model = MSAModel("Helsinki-NLP/opus-mt-ar-ar", device="cpu", max_new_tokens=128)

model.normalize("شلونك؟")                  # one string → MSA string
model.normalize_batch(["شلونك؟", "إزاي؟"]) # many strings, one forward pass
```

يرث `MSAModel` كل شيء من `TransformersSeq2SeqModel` (`predict` و `predict_batch` و `is_loaded` و `unload`) ويضيف الاسمين البديلين المسميين حسب المجال `normalize` / `normalize_batch`. استخدمه حين تريد إعادة كتابة كاملة على مستوى الجملة لنص لهجي إلى الفصحى — النظير العصبي لخيار خط المعالجة القاعدي `dialect_target="msa"`.

### `CODAModel` — من اللهجة إلى إملاء CODA

```python
from aranorm.models import CODAModel

model = CODAModel("CAMeL-Lab/arabart")     # your chosen Seq2Seq CODA model
model.normalize("شلونك وايد مبسوط")
model.normalize_batch(["شلونك", "خوش حيل"])
```

يحافظ CODA (الإملاء المتعارف عليه للعربية العامية — Conventional Orthography for Dialectal Arabic) على *اللهجة* لكنه يكتبها بإملاء متسق — وهو الهدف القياسي لمدونات اللهجات. يأتي `CODAModel` عمداً **بلا معرّف نموذج افتراضي**: نماذج CODA الملائمة خاصة بالمجال وتتغير مع الوقت. من الخيارات المجتمعية النماذج المنشورة من CAMeL Lab أو QCRI على Hugging Face Hub؛ وعائلة `arabart` من CAMeL-Lab نقطة انطلاق شائعة.

### `DialectIDModel` — التنبؤ باللهجة بدعم CAMeL

| العضو | التوقيع | السلوك |
|---|---|---|
| المُنشئ | `DialectIDModel(supported_dialects=None)` | يقبل متتالية اختيارية من تصنيفات اللهجات (تُحوَّل إلى أحرف كبيرة داخلياً)؛ لا تحميل لنموذج |
| `predict` | `predict(text: str) -> tuple` | يعيد `(label, confidence)` — التصنيف بأحرف كبيرة، والثقة `float`. يُحمَّل نموذج `DialectIdentifier.pretrained()` من CAMeL عند أول استدعاء ويُخزَّن مؤقتاً على النسخة (instance) |

يحوّل مرشِّح `supported_dialects` النموذجَ إلى موجِّه (router): إذا كان التصنيف المتنبأ به **ليس** في قائمة السماح لديك، يعيد `predict` القيمة `("UNK", 0.0)` بدلاً من تصنيف خارج النطاق:

```python
from aranorm.models import DialectIDModel

did = DialectIDModel(supported_dialects=["EGY", "GLF", "LEV"])

did.predict("شلونك اليوم؟ شخبارك")   # e.g. ('GLF', 0.93)
did.predict("نص فرنسي")             # label outside the allow-list → ('UNK', 0.0)
```

> **تلميح:** لا يوجد في AraNorm تحديد لهجات قائم على Transformers — فمستوى النماذج للتحديد هو CAMeL Tools. الحزمة `[ml]` تغطي نماذج *التطبيع* (`MSAModel` و `CODAModel`)، والحزمة `[camel]` تغطي *التحديد*.

---

## المحرك الخلفي Transformers

ما الذي يحدث فعلاً عند استدعائك `MSAModel(...).normalize(text)`:

**مع تثبيت `transformers` (أي `pip install "aranorm[ml]"`):**

1. الإنشاء — لا يحدث شيء. لا تُخزَّن سوى وسيطات المُنشئ الثلاث.
2. أول `normalize` / `normalize_batch` — يعمل `_load()`: يُنفَّذ `from transformers import AutoModelForSeq2SeqLM, AutoTokenizer` (الاستيراد مؤجَّل إلى هذه اللحظة)، ثم `AutoTokenizer.from_pretrained(model_name)` و `AutoModelForSeq2SeqLM.from_pretrained(model_name)`. إذا مُرِّر `device` يُنقل النموذج بـ `.to(device)`. **تحتاج هذه الخطوة وصولاً إلى شبكة Hugging Face Hub في المرة الأولى** (وبعدها يُستخدم كاش HF المحلي).
3. التوليد — تُقطَّع المدخلات (`padding=True` و `truncation=True` و `max_length=512`)، وتُنقل إلى `device` إن كان مضبوطاً، وتُمرَّر إلى `model.generate(**encoded, max_new_tokens=...)`، ثم يُفك ترميزها بـ `skip_special_tokens=True`. في الدفعة تعود جميع المخرجات بترتيب المدخلات.
4. الاستدعاءات اللاحقة تعيد استخدام الأوزان المقيمة في الذاكرة؛ ويُعيد `is_loaded()` القيمة `True` حتى تستدعي `unload()`.

**دون تثبيت `transformers`:**

- يظل الإنشاء ناجحاً — عملية دون اتصال وبلا تبعيات.
- *التنبؤ الأول* يرفع `IntegrationUnavailableError` بالرسالة:
  `Transformers is not installed; use 'pip install aranorm[ml]'`.
- فشل التحميل (معرّف نموذج خاطئ، أو غياب الشبكة، أو كاش تالف) يرفع `NormalizationError`: `failed to load model '<model_name>'`.
- فشل التوليد (مثل نفاد الذاكرة أثناء `generate`) يرفع `NormalizationError`: `failed to generate output with model '<model_name>'`.

هذا هو العقد بأكمله: **نوعا استثناء، وثلاثة أنماط فشل، ولا تدهور صامت**. التقط `IntegrationUnavailableError` للتحوّل إلى تراجع قاعدي؛ انظر [السيناريو 6](#السيناريو-6-سلوك-التراجع-دون-التبعيات).

يُعاد استخدام العقد نفسه في `ModelDialectStrategy` على مستوى خط المعالجة ([أدناه](#توصيل-النماذج-بخط-المعالجة))، ورسالتاه هما: `Transformers is required for model-backed normalization; install with: pip install aranorm[ml]` و `model normalization failed for '<model_name>'`.

---

## تكامل CAMeL Tools

يدخل CAMeL Tools إلى AraNorm في موضعين، كلاهما يتطلب `pip install "aranorm[camel]"` (`camel-tools>=1.5.0`):

### 1. محوّل `DialectIDModel`

مشروح [أعلاه](#dialectidmodel--التنبؤ-باللهجة-بدعم-camel). دون تثبيت `camel_tools` يرفع `predict`:

```
IntegrationUnavailableError: CAMeL Tools is not installed; use 'pip install aranorm[camel]'
```

وإذا فشل نموذج CAMeL نفسه أثناء التنبؤ، يلفه AraNorm في `DialectDetectionError("CAMeL Tools dialect prediction failed")`.

### 2. مرحلة `DialectIdentifier`

التوسيم المدمج باللهجات في خط المعالجة مدعوم بـ `aranorm.stages.dialect_id.DialectIdentifier`، الذي يشغّل **كلا المحركين خلف واجهة واحدة**:

```python
from aranorm.stages.dialect_id import DialectIdentifier

# A) Heuristic engine — default, dependency-free
heuristic = DialectIdentifier()

# B) Model engine — CAMeL Tools
model_based = DialectIdentifier(use_camel_tools=True)

# Both return the same frozen dataclass:
result = heuristic.identify("إزيك عامل إيه النهاردة؟")
print(result.dialect_label, round(result.confidence_score, 2), result.is_msa)
# EGY 0.69 False
print(result.dialect)   # backward-compatible alias → 'EGY'
```

يسجّل محرك الاستدلال القاعدي درجات علامات معجمية موزونة (وزن كل علامة من 1 إلى 3؛ والمطابقة الواعية بالحدود تمنع احتساب `شلونك` مرتين بوصفها `شلون`). النص الخالي من العربية أو الخالي من العلامات كلياً يعطي `("MSA", 0.40, True)`؛ وثقة العلامات المطابقة مسقوفة بسقف ناعم في `[0.55, 0.95]`. أما طلب `use_camel_tools=True` دون الحزمة `[camel]` فيرفع `IntegrationUnavailableError`:

```
CAMeL Tools is required for model-based dialect identification; install with: pip install aranorm[camel]
```

بينما يظهر فشل استدعاء CAMeL على هيئة `DialectDetectionError("CAMeL Tools could not identify the dialect")` ويُسجَّل مع تتبع كامل.

---

## توصيل النماذج بخط المعالجة

ينفّذ `aranorm.stages.dialect_norm` تطبيعَ الهدف اللهجي بنمط **الاستراتيجية (strategy pattern)**، بحيث يستطيع خط المعالجة مبادلة المحركات القاعدية والعصبية دون لمس مواضع الاستدعاء:

| الاستراتيجية | الهدف | التبعيات | مصدر الحقيقة |
|---|---|---|---|
| `RuleBasedCODAStrategy` | CODA | لا شيء | تصحيحات كلمات كاملة مرتبة مكتوبة في الكود (هاذا → هذا، انشاءالله → إن شاء الله، اكل → أكل …) |
| `RuleBasedMSAStrategy` | MSA | لا شيء | `data/dialect_mappings.json` — 292 قاعدة تحويل من اللهجة إلى الفصحى، الأطول مصدراً أولاً |
| `ModelDialectStrategy` | CODA أو MSA | الحزمة `[ml]` | أي نموذج Seq2Seq من Hugging Face تسمّيه |

يوجّه `DialectNormalizer` إلى أية استراتيجية تطابق `target` لديه، ويقبل الاستراتيجيات المخصصة عبر المُنشئ نفسه:

```python
# Rule-based (this is what PipelineConfig(dialect_target="msa") uses internally):
from aranorm.stages.dialect_norm import DialectNormalizer

normalizer = DialectNormalizer("msa")
normalizer.process("شلونك وايد زين اليوم")   # كيف حالك كثير جيد اليوم

# Neural — inject the model strategy:
# pip install "aranorm[ml]"
from aranorm.stages.dialect_norm import ModelDialectStrategy

neural = DialectNormalizer(
    target="msa",
    msa_strategy=ModelDialectStrategy("Helsinki-NLP/opus-mt-ar-ar", device="cpu"),
)
neural.process("شلونك وايد زين اليوم")       # fluent sentence-level MSA rewrite
```

يتبع `ModelDialectStrategy(model_name, device=None, max_new_tokens=128)` العقد الكسول نفسه الذي تتبعه المحوّلات — لا شيء يُنزَّل قبل أول استدعاء `normalize`، وغياب `transformers` يرفع `IntegrationUnavailableError`، وإخفاقات التحميل/التوليد ترفع `NormalizationError`. يمكن تمرير أي صنف مخصص ينفّذ `normalize(text) -> str` بوصفه `coda_strategy` / `msa_strategy`، وهذا ما يجعله نقطة الامتداد الطبيعية للنماذج الداخلية.

---

## أداة تطبيع HuggingFace `datasets`

يأتي AraNorm أيضاً بمحوّل من نمط map لأنظمة HuggingFace `datasets` — ليس جزءاً من أي حزمة اختيارية؛ يحتاج إلى `pip install datasets` بسيطة:

```python
# pip install datasets
from datasets import load_dataset
from aranorm.integrations import HuggingFaceNormalizer

ds = load_dataset("twitter_ar_sarcasm_detection", split="train")
norm = HuggingFaceNormalizer(batch_size=512)        # optional: pipeline=..., num_proc=...

ds_normalized = norm.normalize_dataset(ds, text_column="text")
# → adds a "text_normalized" column (rename with output_column=...,
#   drop the original with remove_original=True)

ds_expanded = norm.expand_dataset(ds, text_column="text")
# → adds one column per requested NormalizationResult field:
#   normalized_text, dialect, dialect_confidence (override with fields=[...])
```

يعمل مع كلٍّ من `Dataset` و `DatasetDict`؛ وغياب `datasets` يرفع `IntegrationUnavailableError` عند الإنشاء. القصة الكاملة (مع محوّلات pandas و spaCy و NLTK و scikit-learn) في [دليل التكاملات](integrations.md).

---

## أعلام الإعداد التي تحكم سلوك النماذج

المحركات الخلفية للنماذج اختيارية التفعيل في كل موضع استدعاء، لكن هذه الخيارات في `PipelineConfig` والمراحل تتحكم بكل ما حولها (انظر [دليل الإعدادات](configuration.md) للقائمة الكاملة للحقول):

| الخيار | أين | القيم | الأثر |
|---|---|---|---|
| `dialect_target` | `PipelineConfig` | `"none"` (الافتراضي)، `"coda"`، `"msa"` | يملأ `result.coda_text` / `result.msa_text` باستخدام الاستراتيجيات القاعدية؛ و`"coda"`/`"msa"` يمرّان عبر `DialectNormalizer` |
| `supported_dialects` | `PipelineConfig` | `Optional[List[str]]`، مثل `["EGY", "GLF"]` | يقصّر عالم اللهجات الذي سيعتبره خط المعالجة |
| `use_camel_tools` | `DialectIdentifier(...)` | `bool`، الافتراضي `False` | `True` يحوّل مرحلة التحديد من محرك الاستدلال القاعدي إلى CAMeL Tools |
| `supported_dialects` | `DialectIdentifier(...)` و `DialectIDModel(...)` | `Optional[Sequence[str]]` | قائمة سماح؛ التنبؤات غير المدعومة تعود `UNK` / تُستبعد من احتساب الدرجات |
| `coda_strategy` / `msa_strategy` | `DialectNormalizer(...)` | أي `DialectStrategy` | الافتراضيات هي الاستراتيجيات القاعدية؛ مرِّر `ModelDialectStrategy(...)` للمستوى العصبي |

لا يوجد عمداً علم `use_ml=True` في `PipelineConfig`: النماذج العصبية تحتاج معرّف نموذج، لذا تُنشأ دائماً صراحةً (`MSAModel("...")` أو `ModelDialectStrategy("...")`) وتُحقن حيث تريدها. هذا يُبقي إعداد النواة قابلاً للتسلسل وآمناً دون اتصال.

---

## جولات السيناريوهات

### السيناريو 1: استدلال قاعدي صرف بلا تبعيات

كل ما هنا يعمل على `pip install aranorm` مجردة:

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
from aranorm.stages.dialect_id import DialectIdentifier

# Dialect tagging is part of every pipeline result (heuristic engine):
pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard"))
result = pipeline.process("شلونك وايد زين اليوم؟")
print(result.dialect, round(result.dialect_confidence, 2))   # GLF 0.95

# Rule-based dialect → MSA, driven by the bundled mappings file:
msa_pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard", dialect_target="msa"))
result = msa_pipeline.process("شلونك وايد زين اليوم")
print(result.normalized_text)   # rule-based normalization of the input
print(result.msa_text)          # كيف حالك كثير جيد اليوم (whole-word dialect→MSA mapping)

# Standalone identification with a restricted dialect universe:
identifier = DialectIdentifier(supported_dialects=["EGY", "GLF"])
identification = identifier.identify("إزيك عامل إيه النهاردة؟")
print(identification.dialect_label, identification.is_msa)   # EGY False
```

### السيناريو 2: تحديد اللهجة بالنماذج (CAMeL Tools)

```bash
pip install "aranorm[camel]"
```

```python
from aranorm.models import DialectIDModel
from aranorm.stages.dialect_id import DialectIdentifier

# Standalone adapter — predict() returns a (label, confidence) tuple:
did = DialectIDModel(supported_dialects=["EGY", "GLF", "LEV", "MSA"])
label, confidence = did.predict("شلونك اليوم؟ شخبارك")
print(label, confidence)          # e.g. 'GLF' 0.93 (CAMeL Tools output)

# Or the pipeline stage, same result type as the heuristic engine:
model_based = DialectIdentifier(use_camel_tools=True)
identification = model_based.identify("إزيك عامل إيه النهاردة؟")
print(identification.dialect_label, identification.confidence_score, identification.is_msa)
```

يُنزَّل نموذج CAMeL عند استدعاء `predict`/`identify` **الأول**، لا عند الإنشاء — من الآمن بناء الكائنات وقت الاستيراد في عمال الويب.

### السيناريو 3: التصحيح العصبي نحو الفصحى

```bash
pip install "aranorm[ml]"
```

```python
import torch
from aranorm.models import MSAModel

device = "cuda:0" if torch.cuda.is_available() else "cpu"
model = MSAModel("Helsinki-NLP/opus-mt-ar-ar", device=device, max_new_tokens=128)

print(model.normalize("شلونك؟"))              # first call downloads from the HF Hub
print(model.is_loaded())                      # True — weights cached on the instance
model.unload()                                # release GPU memory between phases
```

### السيناريو 4: التدوين العصبي وفق CODA

```python
from aranorm.models import CODAModel
from aranorm.stages.dialect_norm import DialectNormalizer, ModelDialectStrategy

# Direct adapter:
model = CODAModel("CAMeL-Lab/arabart")        # your chosen Seq2Seq CODA model
print(model.normalize("شلونك وايد مبسوط"))    # CODA keeps the dialect, fixes the orthography

# Or wired into the strategy router used by the pipeline:
neural_coda = DialectNormalizer(
    target="coda",
    coda_strategy=ModelDialectStrategy("CAMeL-Lab/arabart"),
)
print(neural_coda.process("شلونك وايد مبسوط"))
```

### السيناريو 5: المعالجة الدفعية

الوضع الدفعي هو حصان الإنتاجية — تمريرة أمامية واحدة مبطنة بدلاً من حلقة:

```python
from aranorm.models import MSAModel

model = MSAModel("Helsinki-NLP/opus-mt-ar-ar")

texts = [
    "شلونك اليوم؟",
    "إزاي بقى كده؟",
    "شو بتعمل هلق؟",
    "شنو الأخبار؟",
]

msa_texts = model.normalize_batch(texts)      # inputs truncated at 512 tokens
print(len(msa_texts))                         # 4 — outputs in input order

print(model.predict_batch([]))                # [] — empty input never loads the model
```

### السيناريو 6: سلوك التراجع دون التبعيات

النمط الموصى به: افحص وجود الوحدة الاختيارية بنفسك، وتعامل مع `IntegrationUnavailableError` على أنه شبكة الأمان.

```python
import importlib.util

from aranorm.exceptions import IntegrationUnavailableError
from aranorm.models import MSAModel
from aranorm.stages.dialect_norm import DialectNormalizer

HAS_ML = importlib.util.find_spec("transformers") is not None

if HAS_ML:
    strategy = MSAModel("Helsinki-NLP/opus-mt-ar-ar")
else:
    strategy = DialectNormalizer("msa")       # dependency-free tier, same call shape

try:
    print(strategy.normalize("شلونك؟") if hasattr(strategy, "normalize") else strategy.process("شلونك؟"))
except IntegrationUnavailableError as error:
    print(f"neural tier unavailable: {error}")   # names the exact pip command
    strategy = DialectNormalizer("msa")
    print(strategy.process("شلونك؟"))
```

دون تثبيت الحزم الاختيارية سترى هذه الرسائل بالضبط (وهي متحقَّق منها بالاختبارات):

| الاستدعاء | رسالة الخطأ المرفوعة |
|---|---|
| `MSAModel(...).normalize(...)` / `CODAModel(...).normalize_batch(...)` | `Transformers is not installed; use 'pip install aranorm[ml]'` |
| `DialectIDModel().predict(...)` | `CAMeL Tools is not installed; use 'pip install aranorm[camel]'` |
| `DialectIdentifier(use_camel_tools=True).identify(...)` | `CAMeL Tools is required for model-based dialect identification; install with: pip install aranorm[camel]` |
| `ModelDialectStrategy(...).normalize(...)` | `Transformers is required for model-backed normalization; install with: pip install aranorm[ml]` |

الإنشاء **لا يرفع استثناءً أبداً** — التنبؤ الأول وحده هو من يرفعه.

---

## المقايضات بين الأداء والجودة

| | استدلال قاعدي/قواعدي (النواة) | CAMeL Tools (الحزمة `[camel]`) | نماذج Seq2Seq (الحزمة `[ml]`) |
|---|---|---|---|
| **ماذا يفعل** | تحديد اللهجة + إعادة كتابة كلمات كاملة نحو الفصحى/CODA | تحديد اللهجة فقط | إعادة كتابة على مستوى الجملة نحو الفصحى/CODA |
| **الدقة** | متين على النصوص الاجتماعية الغنية بالعلامات؛ إعادة كتابة متحفظة | تتجاوز 90% على مدونة MADAR | أعلى سلاسة — تعتمد على النموذج المختار |
| **السرعة** | ميكروثوانٍ لكل نص؛ ~1,600+ نص/ثانية في خطوط المعالجة | ميلي ثوانٍ لكل نص (مصنف تعلم آلي) | بطيء على المعالج المركزي؛ يُنصح بقوة بمعالج رسومي للمدونات |
| **الذاكرة** | بضعة ميغابايت من قوائم الكلمات المضمّنة | نموذج CAMeL داخل العملية | تعتمد على النموذج؛ مئات الميغابايت نموذجياً |
| **الحتمية** | مخرجات متطابقة في كل تشغيل | متطابقة لكل إصدار نموذج | تعتمد على النموذج وفك الترميز |
| **العمل دون اتصال** | دون اتصال كلياً (البيانات مضمّنة في الـ wheel) | الاستخدام الأول ينزّل بيانات CAMeL | الاستخدام الأول ينزّل من HF Hub |
| **دعم الدفعات** | `process_batch(texts, n_workers=...)` | تكرار `predict` (واجهة نص واحد) | `normalize_batch` — تمريرة أمامية مبطنة واحدة |
| **الأفضل لـ** | ETL وفهرسة البحث والخدمات الحساسة لزمن الاستجابة | توجيه اللهجات على نطاق واسع والنصوص القصيرة | تجهيز المدونات وإعادة الكتابة الحساسة للجودة |

مزيج براغماتي: شغّل المستوى القاعدي افتراضياً في كل مكان، واقصر النماذج العصبية على المجموعة الفرعية التي يعلّمها نظامك أنها منخفضة الثقة — كل نتيجة من خط المعالجة تحمل أصلاً `dialect_confidence` لهذا الغرض تحديداً.

---

## استكشاف الأخطاء وإصلاحها

| العَرَض | السبب | الحل |
|---|---|---|
| `NormalizationError: failed to load model '<id>'` | خطأ مطبعي في معرّف النموذج، أو مستودع مقيّد/محذوف، أو فشل تنزيل | تحقق من المعرّف على HF Hub؛ وافحص الشبكة؛ وأعد المحاولة بعد تفريغ الكاش المحلي |
| `IntegrationUnavailableError: Transformers is not installed` | الحزمة `[ml]` مفقودة في هذه البيئة | `pip install "aranorm[ml]"` |
| `IntegrationUnavailableError: CAMeL Tools is not installed` / `is required` | الحزمة `[camel]` مفقودة | `pip install "aranorm[camel]"` |
| `NormalizationError: failed to generate output with model '<id>'` | فشل وقت التوليد (غالباً نفاد الذاكرة) | اخفض `max_new_tokens`، أو استخدم نموذجاً أصغر، أو مرِّر نصوصاً أقل في الدفعة، أو انتقل إلى `device` أكبر |
| تعليق أول تنبؤ أو انتهاء مهلته | لا وصول إلى الشبكة نحو Hugging Face Hub / خوادم بيانات CAMeL | نزِّل مسبقاً في بيئة موصولة وشِحن الكاش (`HF_HOME` لـ transformers)؛ بعدها يعمل كل شيء دون اتصال |
| `DialectDetectionError: CAMeL Tools dialect prediction failed` | فشل نموذج CAMeL أثناء التنبؤ | يُسجَّل التتبع الكامل؛ افحص تثبيت بيانات CAMeL Tools والنص المدخل |
| تعارض إصدارات `torch` / `transformers` مع مكتبات أخرى | الحد الأدنى للحزمة `[ml]` هو `transformers>=4.30.0` و `torch>=2.0.0` | ثبّت الحزم الاختيارية في بيئة افتراضية مخصصة؛ نواة AraNorm نفسها لا تقيّدها أبداً |
| النموذج يعمل محلياً ويفشل داخل Docker | لم تُنزَّل الأوزان قط داخل الصورة | اخبز كاش HF داخل الصورة، أو اربط وحدة تخزين للكاش وسخِّنها باستدعاء `normalize` واحد عند الإقلاع |

> **تلميح:** للحفاظ على سرعة الإقلاع البارد في الخدمات، استدعِ `model.predict("مرحبا")` مرة واحدة أثناء تسخين العامل — يدفع المُحمِّل الكسول عندئذٍ كلفة التنزيل قبل وصول أول طلب حقيقي. واستخدم `unload()` على المحوّلات التي لم تعد تحتاجها لتحرير الذاكرة.

---

## الخطوات التالية

- **[دليل التكاملات](integrations.md)** — محوّلات pandas و scikit-learn و spaCy و NLTK و HuggingFace `datasets` ووصفة معالجة الأخطاء
- **[دليل اللهجات](dialects.md)** — تصنيفات اللهجات وعلامات الكشف وجداول التحويل بعمق
- **[الإعدادات](configuration.md)** — كل حقل من حقول `PipelineConfig` و `ResourceLimits`
- **[الأداء](performance.md)** — أرقام الإنتاجية للمستوى القاعدي
- **[استكشاف الأخطاء وإصلاحها](troubleshooting.md)** — أخطاء التثبيت وملفات البيانات
