# كلمات الوقف — محرك الكلمات الوقفية

> **النسخة الإنجليزية:** [Stop Words — محرك الكلمات الوقفية](../stopwords.md)

محرك كلمات الوقف في AraNorm من أقوى أنظمته الفرعية: نظام متعدد اللهجات ومتعدد النطاقات وواعٍ بالسياق (context-aware)، مبني على سجل (registry) مدعوم ببنية Trie، يضم **أكثر من 2,400 كلمة وقف شاملة**، وقوائم خاصة بكل لهجة، وقوائم للمجالات، ومطابقة عبارات، وتوسيعًا صرفيًا (morphological) — وكل ذلك دون أي تبعيات.

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig, StopWordsConfig

config = PipelineConfig(
    preset="standard",
    stop_words_config=StopWordsConfig(mode="remove", scope="universal"),
)
pipeline = ArabicNormalizationPipeline(config)
```

---

## جدول المحتويات

1. [جولة سريعة](#جولة-سريعة)
2. [الأوضاع: الإزالة والاستخراج والإبراز والإحصاء](#الأوضاع-الإزالة-والاستخراج-والإبراز-والإحصاء)
3. [النطاقات: ما الذي يعتبر كلمة وقف](#النطاقات-ما-الذي-يعتبر-كلمة-وقف)
4. [اللهجات: ثماني قوائم إقليمية](#اللهجات-ثماني-قوائم-إقليمية)
5. [كلمات وقف المجالات](#كلمات-وقف-المجالات)
6. [الحفاظ على السياق](#الحفاظ-على-السياق)
7. [العبارات: تعبيرات وقف متعددة الكلمات](#العبارات-تعبيرات-وقف-متعددة-الكلمات)
8. [التوسيع الصرفي](#التوسيع-الصرفي)
9. [سجل كلمات الوقف `StopWordsRegistry`](#سجل-كلمات-الوقف-stopwordsregistry)
10. [رموز الإنترنت والعربيزي والأرقام](#رموز-الإنترنت-والعربيزي-والأرقام)
11. [الكلمات المخصصة والمستثناة](#الكلمات-المخصصة-والمستثناة)
12. [الإعدادات المسبقة وواجهة سطر الأوامر](#الإعدادات-المسبقة-وواجهة-سطر-الأوامر)

---

## جولة سريعة

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig, StopWordsConfig

pipeline = ArabicNormalizationPipeline(PipelineConfig(
    preset="standard",
    stop_words_config=StopWordsConfig(mode="remove", scope="universal"),
))

result = pipeline.process("أنا ذهبت إلى السوق لكي أشتري بعض الفواكه الطازجة")

result.normalized_text      # 'انا ذهبت الي السوق لكي اشتري بعض الفواكه الطازجة'
result.stop_words_removed   # 'ذهبت اشتري الفواكه الطازجة'
result.stop_words_found     # {'السوق', 'الي', 'انا', 'بعض', 'لكي'}
result.stop_words_stats     # {'count': 5, 'total_tokens': 9, 'percentage': 55.56,
                           #  'by_category': {'other': 4, 'conjunctions': 1}}
result.stop_words_by_category  # {'other': ['انا', 'الي', 'السوق', 'بعض'],
                              #  'conjunctions': ['لكي']}
```

يُبلَّغ عن كل ما يخص كلمات الوقف: ما الذي طابَق، وإلى أي الفئات كان ينتمي، وما النسبة. نقطتا عقد تستحقان الحفظ (مُلتقَطتان من تنفيذ حقيقي، 1.26.0):

- ‏`normalized_text` هو خرج تطبيع الحروف/الأرقام/الترقيم — مرحلة كلمات الوقف **لا** تعيد كتابته؛ النص بعد الإزالة يعيش في `stop_words_removed`.
- ‏`stop_words_found` و`stop_words_by_category` يبلّغان عن **الأشكال المطبَّعة** (بلا تشكيل وبعد توحيد الهمزات)، لذا يظهر `إلى` كـ`الي`.

## الأوضاع: الإزالة والاستخراج والإبراز والإحصاء

يتحكم `StopWordsConfig.mode` في ما يحدث للكلمات المطابَقة:

```python
from aranorm import StopWordsConfig
text = "أنا ذهبت إلى السوق"

StopWordsConfig(mode="remove")      # 'ذهبت السوق'        — strip them
StopWordsConfig(mode="extract")     # 'أنا إلى'           — keep ONLY them
StopWordsConfig(mode="highlight")   # '[[أنا]] ذهبت [[إلى]] السوق'
StopWordsConfig(mode="count")       # 'أنا ذهبت إلى السوق' — text unchanged, stats only
```

وضع `highlight` مثالي لقابلية التفسير (إظهار المستخدمين سبب مطابقة مستندٍ ما لاستعلامٍ ما)؛ أما وضع `count` فيغذّي التحليلات دون المساس بالنص.

## النطاقات: ما الذي يعتبر كلمة وقف

يحدد `StopWordsConfig.scope` قوائم الكلمات النشطة:

| النطاق | مجموعة كلمات الوقف | حالة الاستخدام |
|---|---|---|
| `universal` | الفصحى + جميع اللهجات + الحديثة/الاجتماعية (2,449 كلمة) | الافتراضي — الخيار العام الأكثر أمانًا |
| `msa_only` | كلمات الوظيفة في الفصحى الكلاسيكية (715 كلمة) | النصوص الرسمية/الإخبارية |
| `dialect_aware` | الفصحى + قوائم اللهجات التي تسميها بنفسك | المجموعات النصية الإقليمية |
| `custom` | **فقط** ما تحدده في `custom_stop_words` | تحكم كامل |

```python
StopWordsConfig(mode="remove", scope="msa_only")
StopWordsConfig(mode="remove", scope="dialect_aware", dialects={"EGY", "GLF"})
StopWordsConfig(mode="remove", scope="custom", custom_stop_words={"كلمة", "أخرى"})
```

**قاعدة:** يتطلب `dialect_aware` مجموعة `dialects` غير فارغة، ويتطلب `custom` تحديد `custom_stop_words` — تتحقق الإعدادات (config) من ذلك وترفع استثناء `ConfigurationError` مبكرًا.

## اللهجات: ثماني قوائم إقليمية

كلمات وقف اللهجات هي الكلمات التي تعتبر *كلمات وظيفية (function words) في تلك اللهجة لكنها ليست كذلك في الفصحى* — إزيك، عشان، وايد، هيك، دغيا...

الرموز الصالحة: `EGY, GLF, LEV, IRQ, NOR, TUN, YEM, MSA`.

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig, StopWordsConfig

config = PipelineConfig(
    preset="standard",
    stop_words_config=StopWordsConfig(
        mode="remove",
        scope="dialect_aware",
        dialects={"EGY"},
    ),
)
pipeline = ArabicNormalizationPipeline(config)

result = pipeline.process("إزيك عامل إيه النهاردة يا محمد")
# EGY-specific function words (إزيك، إيه، النهاردة، يا) are removed
```

## كلمات وقف المجالات

في المجموعات النصية المتخصصة لا تكفي كلمات الوقف العامة — فالنصوص القانونية/الطبية مليئة بالعبارات النمطية الخاصة بالمجال. يضيف المعالج (processor) `DomainStopProcessor` قوائم المجالات **فوق** القائمة الشاملة:

```python
from aranorm.processors import DomainStopProcessor

processor = DomainStopProcessor(domains=["medical"], include_universal=True)

DomainStopProcessor.get_supported_domains()
# ['legal', 'medical', 'news', 'religious']

DomainStopProcessor.get_domain_words("medical")   # the raw domain list
processor.process("المريض يشكو من ألم في الصدر منذ يومين")
```

يعمل اختيار النطاقات المستقلة أيضًا عبر السجل (انظر أدناه): `get_words(scope="filler"|"social"|"arabizi"|"internet"|"numbers")`.

## الحفاظ على السياق

الإزالة العمياء تفسد المعنى: جملة "ما ذهبت" (لم أذهب) تفقد النفي (negation) إذا حُذفت «ما». الخيارات الواعية بالسياق تعالج هذا:

```python
StopWordsConfig(
    mode="remove",
    scope="universal",
    preserve_negation=True,      # keep لا، لم، لن، ما — default True
    preserve_emphasis=False,     # keep إن/أن in emphatic contexts
    preserve_prepositions=False, # keep prepositions (للـ SEO/MT workloads)
)
```

للتحكم الدقيق، يفحص `ContextAwareProcessor` الرمز *الواقع بعد* الكلمة المرشَّحة ليقرر ما إذا كانت وظيفية أم دلالية:

```python
from aranorm.processors import ContextAwareProcessor

ContextAwareProcessor(preserve_negation=True).process("ما ذهبت إلى السوق")
# 'ما ذهبت السوق'  — the negation ما survives
```

## العبارات: تعبيرات وقف متعددة الكلمات

بعض كلمات الوقف عبارات وليست رموزًا مفردة: "إن شاء الله"، "في الحقيقة"، "على أي حال". يطابقها `PhraseStopProcessor` بنافذة منزلقة (sliding window) تبدأ بالعبارات الأطول:

```python
from aranorm.processors import PhraseStopProcessor

processor = PhraseStopProcessor(mode="remove")
processor.process("في الحقيقة الأمر بسيط إن شاء الله")
# 'الأمر بسيط'

processor.get_phrases_found("في الحقيقة الأمر بسيط")  # matched phrases with positions
processor.phrase_count                                   # number of known phrases
```

الأوضاع: `remove` و`highlight` و`tag`. أضف عباراتك الخاصة عبر `extra_phrases={"على العموم"}`.

## التوسيع الصرفي

كلمة الوقف في العربية تلبس ثيابًا كثيرة: كان/كانت/كانوا/تكون... يوسِّع `MorphologicalStopProcessor` القائمة الأساسية بما يلي:

- تصريفات كان وأخواتها
- حروف الجر المتصلة (cliticized) (بـ، لـ، كـ + الصيغ الملحقة)
- الصيغ المجردة من «ال» (الذي مجردًا من أداة التعريف في الصيغ المشتقة)

```python
from aranorm.processors import MorphologicalStopProcessor

processor = MorphologicalStopProcessor(
    include_clitic_forms=True,
    include_verb_forms=True,
)
processor.stop_set_size   # expanded set size
processor.process("كان الطلاب قد ذهبوا وكانت المدرسة مزدحمة")
```

## سجل كلمات الوقف `StopWordsRegistry`

جميع القوائم في سجل واحد آمن مع الخيوط، مع بحث ببنية **Trie** ببايثون خالص (O(word-length) لكل رمز) وذاكرة مؤقتة (cache) من نوع LRU على المسار الساخن:

```python
from aranorm import StopWordsRegistry

registry = StopWordsRegistry()

registry.is_stop("في")                      # True (MSA/universal)
registry.is_stop("إزيك", dialect="EGY")     # True (dialect list)
registry.is_stop("برمجة")                   # False

registry.get_words(scope="universal")       # the full universal set
registry.get_words(scope="msa")
registry.get_words(scope="dialect", dialects={"EGY", "GLF"})
registry.get_by_category("pronouns")        # category sets: prepositions, pronouns,
                                            # conjunctions, interrogatives, demonstratives,
                                            # relative_pronouns, negation, emphasis,
                                            # particles, adverbs, filler, social_media,
                                            # internet, arabizi, numbers
registry.get_stats()    # per-list word counts
registry.add_custom({"كلمة"})   # runtime additions (cache-safe)
registry.get_all_dialects()     # Dict[dialect, Set[str]]
```

## رموز الإنترنت والعربيزي والأرقام

ثلاث عائلات من الرموز الحديثة لها قوائمها ومفاتيح تبديلها (toggles) الخاصة:

| العلم | ما يزيله | أمثلة |
|---|---|---|
| `remove_filler=True` (الافتراضي) | الحشويات الكلامية | يعني، والله، خلاص، طيب |
| `remove_arabizi=True` | كلمات الوظيفة بالعربيزي | `2na`، `3nd`، `5alas` |
| `remove_internet=True` | عامية الإنترنت/الليت (leet) | `www`، `http`، `lol`، `omg` |
| `remove_numbers=True` | الرموز الرقمية الخالصة | `2025`، `99` |

```python
StopWordsConfig(mode="remove", scope="universal",
                remove_filler=True, remove_internet=True,
                remove_arabizi=True, remove_numbers=True)
```

هذا التركيب بعينه هو ما يفعّله الإعداد المسبق (preset) `social_media` تلقائيًا.

## الكلمات المخصصة والمستثناة

```python
StopWordsConfig(
    mode="remove",
    scope="universal",
    custom_stop_words={"شركة", "محدود"},   # added on top of the scope
    excluded_stop_words={"لا"},            # never removed, even if in the lists
)
```

## الإعدادات المسبقة وواجهة سطر الأوامر

مُنشئات (constructors) مسهِّلة:

```python
StopWordsConfig.for_social_media()          # remove/universal + all modern toggles
StopWordsConfig.for_dialect("EGY", "GLF")   # dialect_aware removal
StopWordsConfig.count_only()                # count mode, stats only
```

واجهة سطر الأوامر (CLI):

```bash
$ aranorm stopwords "أنا ذهبت إلى السوق" --mode remove --json
$ aranorm normalize "نص..." --stop-words --sw-scope dialect_aware
```

---

## الخطوات التالية

- [المعالجات](processors.md) — الفهرس الكامل للمعالجات
- [التحليل](analysis.md) — محللات تبني على فصل كلمات الوقف (الكلمات الدلالية، الكثافة المعجمية)
- [مرجع الواجهة البرمجية](api.md) — مرجع حقول `StopWordsConfig`
