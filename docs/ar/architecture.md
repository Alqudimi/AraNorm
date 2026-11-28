# البنية المعمارية

> **النسخة الإنجليزية:** [Architecture](../architecture.md)

يصف هذا المستند البنية الداخلية لمكتبة AraNorm، وقراراتها التصميمية، وكيفية تفاعل مكوناتها مع بعضها.

---

## نظرة عامة

تُبنى AraNorm على هيئة **خط معالجة (pipeline) طبقيّ قابل للتركيب** لكل طبقةٍ فيه مسؤولية واحدة. يتبع التصميم نمط الاستراتيجية (Strategy)، ونمط سلسلة المسؤولية (Chain-of-Responsibility)، ونمط الباني (Builder).

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     ArabicNormalizationPipeline                          │
│                                                                          │
│  ┌──────────────────┐  ┌─────────────────────────┐  ┌───────────────┐  │
│  │  ContentCleaner  │→ │  OrthographicNormalizer  │→ │ DialectStage  │  │
│  │                  │  │                          │  │               │  │
│  │ HTML · URL · @   │  │ alef · hamza · diacritics│  │ identify      │  │
│  │ emoji · #tag     │  │ tatweel · unicode · digits│  │ CODA / MSA   │  │
│  └──────────────────┘  └─────────────────────────┘  └───────────────┘  │
│                                         │                               │
│                              ┌──────────▼──────────┐                   │
│                              │  StopWordsStage      │ (optional)        │
│                              │  remove / extract /  │                   │
│                              │  highlight / count   │                   │
│                              └─────────────────────┘                   │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## تخطيط الحزمة

```
src/aranorm/
├── __init__.py              ← Public API surface (what users import)
├── cli.py                   ← CLI entry point
├── core/
│   ├── base.py              ← Processor ABC + ProcessorContext
│   ├── config.py            ← PipelineConfig + enums + serialization
│   ├── pipeline.py          ← ArabicNormalizationPipeline + NormalizationResult
│   ├── streaming.py         ← StreamingSession + StreamCheckpoint + reports
│   ├── registry.py          ← ProcessorRegistry + ProcessorFactory
│   ├── stop_words_config.py ← StopWordsConfig (immutable dataclass)
│   └── stop_words_registry.py ← Trie-backed stop-word registry
├── stages/
│   ├── cleaner.py           ← ContentCleaner (composes cleaning processors)
│   ├── dialect_id.py        ← DialectIdentifier (heuristic + CAMeL adapter)
│   ├── dialect_norm.py      ← DialectNormalizer (CODA/MSA strategies)
│   ├── morphological.py     ← MorphologicalProcessor (injected adapter)
│   ├── normalizer.py        ← OrthographicNormalizer (composes processors)
│   └── stop_words_stage.py  ← StopWordsStage
├── processors/              ← 48 individual, composable processors
├── analysis/                ← Text analytics (36 modules, 45+ analyzers)
├── models/                  ← Lazy ML model wrappers (Transformers, CAMeL)
├── integrations/            ← Third-party adapters (pandas, sklearn, spaCy, NLTK, HuggingFace)
├── utils/                   ← Standalone utilities (tokenizer, stemmer, cache…)
├── exceptions/              ← Exception hierarchy
└── data/                    ← Bundled JSON and text data files
```

### حدود الخدمة طويلة الأمد

يبقى خط المعالجة الأساسي هو محرّك التطبيع. تمثّل `PipelineRuntime` حدًّا اختياريًّا للتنسيق (orchestration) يملك لقطة (snapshot) خط المعالجة المنشورة حاليًّا، والجيل (generation)، ونتيجة إعادة التحميل، وتشخيصات السلامة. وهي لا تكرر منطق المُعالِجات (processors) ولا تخزن نصوص المستخدمين.

```
HTTP / CLI adapter (optional)
          │
          ▼
    PipelineRuntime ── atomic publish ──► ArabicNormalizationPipeline snapshot
          │                                      │
          ├── health / describe                 └── process / batch / metrics
          └── config file watcher (optional)
```

تتحقق إعادة التحميل من المرشَّح الكامل وتبنيه قبل أن تقتنص قفل بيئة التشغيل (runtime) لنشره. الطلبات التي اقتنصت اللقطة السابقة بالفعل تكتمل على ذلك الكائن؛ أما الطلبات اللاحقة فترى الجيل الجديد. المرشَّح الفاشل لا يحل محل اللقطة السابقة أبداً، ويُمثَّل كتشخيصات `degraded`.

محوّل HTTP المعتمد على المكتبة القياسية في `aranorm.server` اختياريُّ التفعيل عن قصد. يوفر عقوداً (contracts) بصيغة JSON، وحماية من حجم المتن، ونقاط نهاية (endpoints) أساسية للحياة/الجاهزية، لكنه ليس بديلاً عن بوابة إنتاجية. إن إنهاء TLS والمصادقة والتفويض وتحديد المعدل والمراقبة الموزعة كلها تقع خارج هذه الوحدة.

### حدود المعالجة المتدفقة القابلة للاستئناف

إنّ `StreamingSession` محوّلٌ فوق `ArabicNormalizationPipeline` القائمة؛ يملك مؤشرات الملفات، والدفعات (batches) المحدودة، وتثبيت المخرجات، والتقدم الدائم، بينما يبقى خط المعالجة المالك الوحيد لسلوك التطبيع. تستهلك الجلسة (session) عنصراً نصياً واحداً بترميز UTF-8 في كل سطر وتفوّض كل دفعة إلى `process_iter()`، وبذلك لا تتفرع المعالجة المتدفقة (streaming) عن مسار المعالجة الأساسي ولا تكرره.

```
source UTF-8 file
        │ bounded lines
        ▼
StreamingSession ── process_iter() ──► pipeline snapshot
        │                                  │
        ├── append JSONL output             └── NormalizationResult
        └── atomic StreamCheckpoint
```

لا تُقبل نقطة التفتيش (checkpoint) إلا إذا كان إصدارها، ومسارا المصدر/المخرجات، وبصمة SHA-256 للمصدر، وبصمة (fingerprint) إعدادات خط المعالجة، وإزاحة المخرجات — كلها صالحة. يتبع كل دفعة مثبَّتة استدعاءُ `StreamCheckpoint.write_atomic()`، الذي يكتب ملفاً مؤقتاً في المجلد نفسه، ويفرغه وينفذ fsync عليه، ثم ينشره عبر `os.replace`. يقصّ الاستئناف المخرجات عند إزاحة `output_bytes` المسجَّلة قبل المتابعة، ما يمنع تكرار ذيلٍ كُتب جزئياً. إنّ حجم نقطة التفتيش المحدود وحدَّ `max_input_bytes` للمصدر ضوابط دفاعية وليست بدائل عن أذونات نظام الملفات.

ترفض الجلسة المسارات المتطابقة للقطع الأثرية والأسماء المستعارة لملفات موجودة، بما فيها الوصلات الرمزية (symlinks)، قبل فتح المخرجات في وضع الكتابة. يمنع هذا مخرجاتٍ أو نقطة تفتيشٍ مضبوطة على نحو خاطئ من اقتطاع المصدر أو إتلاف علامة التقدم. عند `lock_enabled=True`، يُقتنى قفل استشاري (advisory lock) غير حاجب من Unix بجوار نقطة التفتيش طوال مدة التشغيلة؛ ويتلقى المالك الثاني `StreamingSessionConflictError` بدلاً من الدخول في مسار كاتبٍ منافس. القفل محليّ عن قصد وليس عقد إيجار (lease) موزعاً.

تسجّل الجلسة توقيعاً خفيفاً للمصدر قبل التكرار وتتحقق منه عند حدود دفعات آمنة. أي تعديل يثير `StreamingSourceChangedError` ويترك آخر نقطة تفتيش نُشرت ذرّياً بوصفها نقطة الاسترداد. تبقى بصمة المحتوى هي هوية الاستئناف المرجعية؛ أما التوقيع الخفيف فهو حارس كشف مبكر ضد التعديل أثناء التشغيل.

نقطة النهاية الاختيارية `/v1/stream` وأوامر `stream` في واجهة سطر الأوامر هي محوّلات فوق الجلسة نفسها. نقطة النهاية HTTP معطلة افتراضياً لأن حمولتها تذكر مسارات نظام ملفات محلية؛ وتمكينها قرارٌ إداري يتطلب حدّ مصادقة/تفويض خارج محوّل المكتبة القياسية. عند ضبط `streaming_root`، يفسّر الخادم مسارات المصدر والمخرجات ونقطة التفتيش ويحصرها داخل ذلك المجلد الموجود، ويرفض محاولات الاجتياز والهروب عبر الوصلات الرمزية، ويفعّل قفل الجلسة دائماً. تُترجم تعارضات الأنواع وتعديلات المصدر إلى استجابات `409` محدودة؛ بينما تستخدم إخفاقات سياسة المسارات `403`.

### المواصفة التعريفية لخط المعالجة

`PipelineSpec` مواصفة (spec) مُرقَّمة الإصدار ومتوافقة مع JSON تمثّل حدّ نشرٍ للجزء التعريفي من خط المعالجة. تخزّن `PipelineConfig` بعد التحقق منها، وصنف خط المعالجة المدعوم، وبصمة SHA-256 قياسية للإعدادات (config)، وبيانات وصفية للتشخيص محدودة الحجم. وهي لا تُسلسِل (serialize) نسخ المُعالِجات، ولا الموارد المفتوحة، ولا الاستدعاءات الرجعية (callbacks)، ولا حالة بيئة التشغيل القابلة للتغيير.

يتحقق مسار إعادة البناء من إصدار المخطط (schema)، ويرفض الحقول غير المعروفة، ويفحص التوافق مع JSON، ويعيد البناء عبر `PipelineConfig.from_dict()`، ويقارن البصمة الناتجة قبل أن يعيد خط معالجة. تستخدم `PipelineSpec.write_file()` ملفاً مؤقتاً فريداً يليه استبدال ذرّي؛ وتعيد `PipelineRuntime.reload_from_spec_file()` استخدام مسار النشر والتراجع القائم. يُبقي هذا شواغل الاستمرارية والنشر خارج نواة التطبيع مع جعل ترقية الإعدادات قابلة للتكرار.

تبقى الإضافات المثبتة حدَّ امتدادٍ منفصلاً. يمكن اكتشاف مُعالِج مخصص عبر مجموعة نقاط الدخول (entry-point) الموثقة ثم حقنه صراحةً من التطبيق؛ ولا يُعاد بناؤه أبداً بصمتٍ من بيانات مواصفة غير موثوقة.

---

## التجريدات الأساسية

### `Processor` (ABC)

كل تحويل نصي ينفذ واجهة `Processor`:

```python
class Processor(ABC):
    name: str

    @abstractmethod
    def process(self, text: str, context: Optional[ProcessorContext] = None) -> str: ...
```

تتيح هذه الواجهة المصغرة استخدام المُعالِجات بمعزل عن غيرها أو تركيبها في مراحل (stages).

### `ProcessorContext`

حاوية بيانات وصفية قابلة للتغيير تمر عبر كل مرحلة:

- `applied_steps`: قائمة مرتبة بأسماء المعالجات التي عملت
- `metadata`: مخزن مفتاح/قيمة حرّ الشكل لتبادل البيانات بين المعالجات

### `PipelineConfig`

صف بيانات (dataclass) يحمل جميع أعلام خط المعالجة. أبرز القرارات التصميمية:

- **يقبل `str` أو تعداداً (enum)** لـ `preset` و `dialect_target` — يتيح الإعداد من JSON/YAML دون استيراد التعدادات.
- **`__post_init__`** يطبّع قيم السلاسل النصية إلى تعدادات.
- **قابل للتسلسل (serialization)**: `to_json()` / `from_json()` / `to_yaml()` / `from_yaml()` / `from_file()`.
- **اشتقاق غير قابل للتغيير (immutable)**: لا تعدّل `copy_with(**overrides)` الأصلَ أبداً.

### `NormalizationResult`

صف بيانات يعيده `pipeline.process()`. جميع الحقول موصوفة الأنواع (typed). تُسلسَل حقول المجموعات (`stop_words_found`) بوصفها قوائم مرتبة في `to_dict()` للتوافق مع JSON.

---

## النظام الفرعي للتحليل

تتبع حزمة `aranorm.analysis` نمطاً موحداً متوقعاً عبر محللاتها (analyzers) الـ 45+:

```
Analyzer class            module-level convenience function
(e.g. SentimentAnalyzer)  (e.g. analyze_sentiment via analyze_emotions pattern)
        │
        ├── analyze(text)  →  frozen/typed Result dataclass
        ├── analyze_batch(texts)  →  List[Result]
        └── result.to_dict() / to_json()  →  JSON-ready serialization
```

قواعد التصميم:

- **صفر تبعيات** — كل محلّل حتميّ، وقائم على المعاجم/القواعد، وفوريّ.
- **عقد نتيجة موحد (contract)** — كل نتيجة تُسلسَل إلى JSON صريح عبر `to_dict()`؛ وعلم `--json` في واجهة سطر الأوامر يفرغها ببساطة.
- **إزاحات لا سلاسل** — المحللات ذات الامتدادات (الكيانات، التعابير الاصطلاحية، الاقتباسات، البلاغة) تُبلغ عن إزاحات المحارف ليتمكن المستدعون من إبراز النص الأصلي.
- **قابلية التركيب** — ينسّق `AnalysisProfiler` 22 محللاً في تمريرة واحدة (`profile_text`)، معيداً استخدام مخرجاتها لاستخلاص رؤى عبر الإشارات.
- **مستقل عن التطبيع** — المحللات تقبل نصاً خاماً أو مطبَّعاً؛ وداخلياً يطبق كل منها التوحيد القياسي الذي يحتاجه (تجريد التشكيل، توحيد الألف) دون تعديل المدخل.

## تسلسل الأخطاء

جميع الاستثناءات (exceptions) مشتقة من جذر واحد، فيستطيع المستخدمون التقاطها على نحوٍ واسع أو ضيق:

```
AraNormError (Exception)
├── NormalizationError            # a processor failed
├── DialectDetectionError         # dialect ID failed
├── InvalidTextError (ValueError) # bad input (type/length/null bytes)
├── ProcessorNotFoundError (LookupError)
├── IntegrationUnavailableError (RuntimeError)  # optional extra missing
├── ConfigurationError (ValueError)
├── ProcessingTimeoutError (RuntimeError)
├── ProcessingCancelledError (RuntimeError)     # cooperative cancellation
├── DataLoadError (IOError)
├── BatchProcessingError          # carries failed_indices, errors, partial results
└── StreamingSessionError (RuntimeError)
    ├── CheckpointError (ValueError)
    ├── StreamingSessionConflictError             # flock held by another process
    └── StreamingSourceChangedError               # source mutated mid-run
```

مزجُ قواعد المكتبة القياسية (`ValueError` و`IOError` و`LookupError`) يعني أن أخطاء AraNorm تتكامل طبيعياً مع عبارات `except` العامة.

## المراقبة والرصد

- **`ProcessingMetrics` / `ProcessingMetricsSnapshot`** — عدادات آمنة مع الخيوط (العناصر، النجاحات، الإخفاقات، معدل النقل) مع تسلسل JSON مُرقَّم الإصدار.
- **`PipelineHooks`** — استدعاءات رجعية قبل/بعد/عند الخطأ لأغراض القياس دون تغليف خط المعالجة.
- **`emit_steps_trace`** — مسار تدقيق `(processor, action)` مرتب لكل نص.
- **`describe_operational()` / `configuration_fingerprint()`** — هوية مستقرة لمفاتيح الذاكرة المؤقتة (cache) والتشخيصات.

---

## المراحل مقابل المعالجات

| الطبقة | المسؤولية |
|------------|----------------|
| **المرحلة (stage)** | تركّب عدة معالجات؛ وتقرأ `PipelineConfig` لتقرر أيها تفعّل |
| **المعالج (processor)** | تحويل واحد؛ نص-داخل/نص-خارج نقيّ + تسجيل سياق اختياري |

تمتلك المراحل منطق «أي المعالجات تعمل وبأي ترتيب»، وتمتلك المعالجات منطق «كيفية التحويل». يسهّل هذا الفصل إضافة المعالجات أو إزالتها أو إعادة ترتيبها دون لمس المرحلة.

---

## كشف اللهجة

تأتي AraNorm باستراتيجيتين تُختار إحداهما تلقائياً:

| الاستراتيجية | الدقة | التبعية |
|----------|----------|------------|
| الاستدلالية (علامات معجمية) | ~70–80% | لا شيء |
| CAMeL Tools (مجموعة MADAR النصية) | >90% | `pip install aranorm[camel]` |

تستخدم الطريقة الاستدلالية (heuristic) جدول علامات مرجّحاً لكل لهجة (dialect). وتُشتق درجة الثقة من الفجوة بين اللهجة الأعلى نقاطاً واللهجة الواقعة في المرتبة الثانية نقاطاً.

---

## النظام الفرعي للكلمات الوقفية

بُني نظام كلمات الوقف (stop words) على **سجل (registry) مدعوم ببنية Trie** (`StopWordsRegistry`) للبحث بتعقيد O(k) حيث k هو طول الكلمة. يُحمَّل السجل بشكل كسول ويُخزَّن في الذاكرة المؤقتة (cache).

```
StopWordsConfig
    ↓
StopWordsStage
    ↓ (delegates to)
StopWordsProcessor  ← universal / MSA words (Trie)
DialectStopProcessor ← dialect-specific words
ContextAwareProcessor ← negation-preserving
MorphologicalStopProcessor ← prefix/suffix matching
PhraseStopProcessor ← multi-word collocations
```

---

## التبعيات الاختيارية

تستخدم AraNorm **الاستيراد الكسول (lazy imports)** في كل موضع تلزم فيه تبعية اختيارية:

```python
try:
    from transformers import AutoModelForSeq2SeqLM
except ImportError as error:
    raise IntegrationUnavailableError("Install with: pip install aranorm[ml]") from error
```

يعني هذا أن المكتبة الأساسية **بلا تبعيات تشغيلية إلزامية على الإطلاق** ويمكن استيرادها واستخدامها دون أي `pip install` سوى `aranorm` نفسها.

---

## سلامة الخيوط

- `ArabicNormalizationPipeline.process()` **آمنة مع الخيوط (thread-safe)** — كل الحالة محلية لكل استدعاء.
- تستخدم `NormalizationCache` قفل `RLock` لإخلاء LRU على نحو آمن مع الخيوط.
- يُحمَّل `StopWordsRegistry` مرة واحدة ثم يصبح للقراءة فقط بعدها.
- يحمّل `DialectIdentifier` نموذج CAMeL بشكل كسول؛ قد تتنافس الاستدعاءات الأولى المتزامنة، لكن الاستدعاءات اللاحقة آمنة.
- تنشر `PipelineRuntime` لقطات خط معالجة كاملة تحت قفل `RLock`؛ ولا تعدّل إعادة التحميل لقطةً اقتنصها طلبٌ بالفعل.
- `StreamingSession` محلية للنسخة؛ نشر نقطة التفتيش ذرّي، ويتحقق الاستئناف من هوية المصدر/المخرجات/خط المعالجة قبل الاقتطاع أو الإلحاق، والقفل المحلي الاختياري يمنع الكتّاب المتنافسين.
- ترفض `StreamingSession` الأسماء المستعارة المباشرة أو عبر الوصلات الرمزية بين المصدر/المخرجات/نقطة التفتيش، وتكشف تعديل المصدر عند حدود الدفعات.
- `ConfigReloadWatcher` عامل خفيّ (daemon) اختياري التفعيل لمراقبة الملفات؛ يبلّغ عن فشل إعادة التحميل دون إيقاف الخدمة ولا يعمل أبداً عند الاستيراد.

---

## ملف الأداء

| العملية | معدل النقل النموذجي |
|-----------|-------------------|
| إعداد مسبق (preset) `light`، نص واحد | ~50 000 نص/ثانية |
| الإعداد المسبق `standard`، نص واحد | ~15 000 نص/ثانية |
| الإعداد المسبق `deep`، نص واحد | ~8 000 نص/ثانية |
| دفعة (n_workers=4) | ~2–4× مقارنة بخيط واحد (عمل تعابير نمطية يستهلك المعالج) |
| مع مرحلة كلمات الوقف | ~10–20% حمولة إضافية |

جميع القياسات أُجريت على حاسوب محمول حديث (M-series / Ryzen 7). راجع `scripts/benchmark.py`.
