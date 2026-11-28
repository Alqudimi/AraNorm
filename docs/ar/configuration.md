# الإعدادات — دليل الإعدادات الكامل

> **النسخة الإنجليزية:** [Configuration — دليل الإعدادات الكامل](../configuration.md)

يُتحكَّم في كل سلوك من سلوكيات خط المعالجة (pipeline) في AraNorm عبر صنف بيانات (dataclass) واحد مُنمَّط ومُتحقَّق منه هو `PipelineConfig`. يوثِّق هذا الدليل **كل حقل**، ونوعه، وقيمته الافتراضية، وأثره — إضافة إلى `ResourceLimits` في زمن التشغيل، وقواعد التحقق (validation)، والتسلسل (serialization).

```python
from aranorm import PipelineConfig, ArabicNormalizationPipeline

config = PipelineConfig(preset="standard", remove_diacritics=True)
pipeline = ArabicNormalizationPipeline(config)
```

---

## جدول المحتويات

1. [أنماط الإنشاء](#أنماط-الإنشاء)
2. [اختيار الإعداد المسبق](#اختيار-الإعداد-المسبق)
3. [حقول التطبيع الإملائي](#حقول-التطبيع-الإملائي)
4. [حقول تنظيف المحتوى](#حقول-تنظيف-المحتوى)
5. [حقول المسافات والبنية](#حقول-المسافات-والبنية)
6. [حقول اللهجات](#حقول-اللهجات)
7. [حقل كلمات الوقف](#حقل-كلمات-الوقف)
8. [حدود الموارد `ResourceLimits`](#حدود-الموارد-resourcelimits)
9. [التتبع والاستبطان](#التتبع-والاستبطان)
10. [قواعد التحقق](#قواعد-التحقق)
11. [التسلسل (serialization)](#التسلسل-serialization)
12. [الباني `PipelineBuilder`](#الباني-pipelinebuilder)

---

## أنماط الإنشاء

أربع طرق متكافئة لبناء الإعدادات (config):

```python
from aranorm import PipelineConfig

# 1. Direct construction — full control
config = PipelineConfig(preset="deep", clean_emojis=True)

# 2. from_preset — same thing, plus overrides as kwargs
config = PipelineConfig.from_preset("deep", clean_emojis=True)

# 3. from_dict — from a plain mapping (e.g. loaded JSON)
config = PipelineConfig.from_dict({"preset": "deep", "clean_emojis": True})

# 4. from_json / from_file — straight from disk
config = PipelineConfig.from_json('{"preset": "deep"}')
config = PipelineConfig.from_file("config.json")     # also .yaml / .yml (needs PyYAML)
```

المفاتيح غير المعروفة **تُرفَض** — فالأخطاء المطبعية تفشل بصوت عالٍ عند الإنشاء بدلاً من أن تمر بصمت دون فعل شيء:

```python
PipelineConfig.from_dict({"clean_emogs": True})
# ConfigurationError: unknown configuration key: 'clean_emogs'
```

## اختيار الإعداد المسبق

`preset: Union[Preset, str] = "standard"`

يطبِّق الإعداد المسبق (preset) حزمة من القيم الافتراضية (defaults)؛ **وأي حقل تمرِّره صراحةً يتفوق دائماً** على الإعداد المسبق.

| الإعداد المسبق | ما يغيّره مقارنةً بالقيم الافتراضية |
|---|---|
| `light` | **يوقف** تنظيف روابط URL/البريد الإلكتروني/HTML — إملاء خالص، لا يُزال شيء |
| `standard` | القيم الافتراضية لصنف البيانات نفسها (أدناه) |
| `deep` | كل ما في standard، إضافةً إلى `normalize_repeated_chars=True` |
| `social_media` | standard + إزالة الإشارات/الرموز التعبيرية + طيّ الحروف المكررة + **تفعيل كلمات الوقف تلقائياً** مع `remove_filler=True, remove_internet=True, remove_arabizi=True` |

خط الأساس `standard` (أي القيم الافتراضية لصنف البيانات): إزالة التشكيل؛ وتطبيع الهمزة/يونيكود/الألف/الألف المقصورة/التطويل/الأرقام/الليغاتورات/الترقيم/المسافات البيضاء؛ وتنظيف روابط URL/البريد الإلكتروني/HTML؛ وإصلاح المسافات. أما الإشارات والوسوم والرموز التعبيرية والنصوص غير العربية والنصوص الإنجليزية والحروف المكررة والترقيم الزائد فـ**تبقى**. وتطبيع العربيزي (Arabizi) والتاء المربوطة **معطَّل**. وكلمات الوقف (stop words) **معطَّلة**.

## حقول التطبيع الإملائي

توحِّد هذه الحقول *التهجئة*، ولا تزيل الكلمات أبداً.

| الحقل | النوع | الافتراضي | الأثر عندما يكون `True` |
|---|---|---|---|
| `remove_diacritics` | `bool` | `True` | إزالة الحركات والشدّة والسكون وإشارات التوضيح القرآنية |
| `normalize_hamza` | `bool` | `True` | توحيد حوامل الهمزة: ؤ، ئ → ء |
| `normalize_unicode` | `bool` | `True` | تطبيق تطبيع التوافق Unicode NFKC |
| `normalize_alef` | `bool` | `True` | توحيد صور الألف: أ إ آ ٱ → ا |
| `normalize_alef_maqsura` | `bool` | `True` | تحويل الألف المقصورة ى → ي |
| `normalize_taa_marbuta` | `bool` | `False` | تحويل ة → ه (مناسب للهجات؛ **فاقد للمعلومات (lossy)** — معطل افتراضياً) |
| `normalize_tatweel` | `bool` | `True` | إزالة التطويل/الكشيدة (tatweel/kashida) (ـ) |
| `normalize_digits` | `bool` | `True` | تحويل الأرقام العربية-الهندية (٠-٩) والفارسية (۰-۹) → الغربية (0-9) |
| `normalize_ligatures` | `bool` | `True` | فك ليغاتورات لام-ألف (lam-alef ligatures) (ﻻ ﻷ ﻹ ﻵ) إلى الصور المفككة |
| `normalize_punctuation` | `bool` | `True` | تحويل ، → `,` و ؛ → `;` و ؟ → `?` و ٪ → `%` و «» → `"` مع حذف المحارف ذات العرض الصفري (zero-width) |
| `handle_arabizi` | `bool` | `False` | تحويل العربيزي إلى حروف عربية: `2na 3ndi` → أنا عندي |

**مقايضات مقصودة (trade-offs):**

- `normalize_taa_marbuta` معطل افتراضياً لأن التحويل ة→ه يُفقد معلومات نحوية (فاطمة/فاطمه) — فعِّله لأعباء عمل البحث/المطابقة باللهجات.
- `normalize_alef_maqsura` (ى→ي) مفعَّل لأن النصوص غير المشكَّلة تكتبهما بالتبادل على أي حال.
- `normalize_hamza` يوحِّد إلى ء لكنه يترك أ في أول الكلمة دون مساس (فهي مطلوبة صوتياً في ذلك الموضع).

```python
config = PipelineConfig(preset="light", normalize_alef=True, remove_diacritics=True)
```

## حقول تنظيف المحتوى

**تزيل** هذه الحقول المحتوى. والقيمة الافتراضية لكل منها هي أكثر القيم أماناً وفائدة.

| الحقل | الافتراضي | ما يزيله |
|---|---|---|
| `clean_urls` | `True` | روابط `http(s)://...` و `www...` |
| `clean_emails` | `True` | عناوين البريد الإلكتروني |
| `clean_html` | `True` | وسوم HTML (مع حفظ المحتوى) |
| `clean_mentions` | `False` | إشارات `@username` |
| `clean_hashtags` | `False` | علامة `#` فقط — **تبقى كلمة** الوسم |
| `clean_emojis` | `False` | نقاط ترميز الرموز التعبيرية (دون تبعيات) |
| `remove_non_arabic` | `False` | كل شيء عدا الحروف العربية (+ الأرقام/الترقيم إذا كانت `keep_*`) |
| `remove_english` | `False` | الكلمات والحروف اللاتينية |

```python
# Typical social pipeline: strip the noise, keep the words
config = PipelineConfig(
    preset="social_media",
    clean_mentions=True,   # drop @user
    clean_hashtags=True,   # drop # too (word kept by default preset; here flag only strips marker)
)
```

## حقول المسافات والبنية

| الحقل | الافتراضي | الأثر |
|---|---|---|
| `normalize_whitespace` | `True` | طيّ كل تتابعات المسافات البيضاء إلى مسافات مفردة، مع التقليم |
| `fix_spacing` | `True` | لا مسافة قبل علامات الترقيم، ومسافة واحدة بالضبط بعدها |
| `normalize_repeated_chars` | `False` | طيّ التتابعات التعبيرية مع الإبقاء على حرفين: ياااا → يا |
| `remove_extra_punctuation` | `False` | طيّ الترقيم المكرر: ؟؟؟ → ؟ |

## حقول اللهجات

| الحقل | النوع | الافتراضي | المعنى |
|---|---|---|---|
| `dialect_target` | `str` | `"none"` | القيمة `"coda"` أو `"msa"` تفعِّل مرحلة (stage) `DialectNormalizer` |
| `supported_dialects` | `Optional[List[str]]` | `None` | تقييد رموز تحديد اللهجة، مثل `["EGY", "GLF"]` |

عند ضبط `dialect_target`، تكتسب النتيجة `coda_text` أو `msa_text` إلى جانب `normalized_text`.

```python
config = PipelineConfig(
    preset="standard",
    dialect_target="msa",
    supported_dialects=["EGY", "GLF", "LEV", "MSA"],
)
```

## حقل كلمات الوقف

`stop_words_config: Optional[StopWordsConfig] = None`

ضبط هذا الحقل **يفعِّل** مرحلة كلمات الوقف. القيمة `None` (الافتراضية) تُبقي المرحلة معطلة. انظر [دليل كلمات الوقف](stopwords.md) للمرجع الكامل لـ`StopWordsConfig`.

```python
from aranorm import PipelineConfig, StopWordsConfig

config = PipelineConfig(
    preset="standard",
    stop_words_config=StopWordsConfig(mode="remove", scope="dialect_aware", dialects={"EGY"}),
)
```

## حدود الموارد `ResourceLimits`

`resource_limits: ResourceLimits = ResourceLimits()` — حدود موارد (resource limits) دفاعية في زمن التشغيل (وتقبل قاموساً أيضاً).

| الحقل | النوع | الافتراضي | المعنى |
|---|---|---|---|
| `max_text_length` | `Optional[int]` | `1_000_000` | الحد الأقصى لنقاط ترميز Unicode لكل نص (`None` = بلا حد، لأعباء العمل الموثوقة) |
| `max_batch_size` | `int` | `10_000` | الحد الأقصى للمدخلات في نداء دفعة (batch) واحد |
| `max_workers` | `int` | `64` | الحد الأقصى لعدد عمال مجمّع الخيوط (thread pool) |
| `reject_null_bytes` | `bool` | `True` | رفض المدخلات التي تحتوي على `\x00` |

```python
from aranorm import PipelineConfig, ResourceLimits

config = PipelineConfig(
    preset="standard",
    resource_limits=ResourceLimits(max_text_length=50_000, max_batch_size=1_000),
)
```

المدخلات التي تنتهك حداً من الحدود ترفع `InvalidTextError` قبل حدوث أي معالجة — فشل سريع، ولا معالجة نصفية أبداً.

## التتبع والاستبطان

`emit_steps_trace: bool = False`

عندما يكون `True`، تحمل كل نتيجة `steps_trace: List[Tuple[str, str]]` — أزواج `(processor, action)` المرتبة التي نُفِّذت فعلاً لذلك النص. لا تُقدَّر قيمتها في التنقيح والتدقيق:

```python
config = PipelineConfig(preset="standard", emit_steps_trace=True)
result = ArabicNormalizationPipeline(config).process("أهلاً")
for step, action in result.steps_trace:
    print(f"{step:24s} {action}")
```

## قواعد التحقق

يفرض `config.validate()` (الذي يستدعيه خط المعالجة تلقائياً أيضاً) ما يلي:

- نطاق كلمات الوقف `dialect_aware` **يتطلب** `dialects` غير فارغة → `ConfigurationError`
- نطاق كلمات الوقف `custom` **يتطلب** `custom_stop_words` → `ConfigurationError`
- `remove_non_arabic=True` مع `handle_arabizi=True` يُطلق تحذيراً (لأن مخرجات العربيزي ستُحذف فوراً)

## التسلسل (serialization)

```python
config = PipelineConfig(preset="deep")

config.to_dict()                      # plain dict
config.to_json()                      # pretty JSON string
config.to_yaml()                      # YAML string (needs PyYAML)

PipelineConfig.from_json(json_str)    # round-trip
PipelineConfig.from_yaml(yaml_str)
PipelineConfig.from_file("p.json")    # .json / .yaml / .yml by extension

config.merge({"clean_emojis": True})  # new config with overrides (nested-aware)
config.copy_with(clean_emojis=True)   # shallow override, same as merge for flat fields
```

`merge()` واعٍ بالحقول: يدمج `stop_words_config` و `resource_limits` المتداخلين حقلاً بحقل بدلاً من استبدالهما استبدالاً كاملاً.

## الباني `PipelineBuilder`

للإنشاء البرمجي خطوة بخطوة، استخدم الباني الانسيابي (fluent builder) (يبدأ من أساس تُعطَّل فيه كل خيارات التنظيف):

```python
from aranorm import ArabicNormalizationPipeline

pipeline = (
    ArabicNormalizationPipeline.builder()
    .add_cleaner(clean_urls=True, clean_mentions=True)      # cleaning flags
    .add_normalizer(normalize_alef=True, normalize_tatweel=True)
    .add_dialect_processor(identify=True, normalize_to="msa")
    .add_stop_words(mode="remove", scope="universal")
    .build()
)
```

- `add_cleaner(**flags)` — يقبل الأعلام المنطقية من نوع `clean_*` / `remove_*`؛ والأسماء غير المعروفة ترفع استثناءً
- `add_normalizer(**flags)` — أعلام الإملاء (`normalize_diacritics` يحوَّل إلى `remove_diacritics`)
- `add_dialect_processor(identify=True, normalize_to="none", supported_dialects=None)`
- `add_stop_words(mode="remove", scope="universal", **kwargs)`

---

## الخطوات التالية

- [المعالجات](processors.md) — ما يفعله كل من خطوات التطبيع/التنظيف فعلياً
- [كلمات الوقف](stopwords.md) — محرك كلمات الوقف الكامل
- [مرجع الواجهة البرمجية](api.md) — التواقيع الدقيقة
