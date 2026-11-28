# المرجع البرمجي — API Reference

> **النسخة الإنجليزية:** [API Reference — المرجع البرمجي](../api.md)

الواجهة البرمجية (API) العامة الكاملة لـ AraNorm 1.15.1، منظمة حسب الوحدات. كل رمز مذكور هنا مُصدَّر، وموصوف الأنواع (typed)، ومغطى بالاختبارات.

جذور الاستيراد:

```python
import aranorm                          # pipeline, config, exceptions, core contracts
from aranorm.analysis import ...        # 45+ analyzers
from aranorm.processors import ...      # 48 processors
from aranorm.utils import ...           # tokenizers, stemmers, cache, exporters
from aranorm.integrations import ...    # pandas, sklearn, spaCy, NLTK, HF adapters
from aranorm.models import ...          # CODAModel, MSAModel, DialectIDModel
```

---

## جدول المحتويات

1. [خط المعالجة (Pipeline)](#خط-المعالجة-pipeline)
2. [PipelineConfig](#pipelineconfig)
3. [StopWordsConfig](#stopwordsconfig)
4. [عقود الدفعات (Batch Contracts)](#عقود-الدفعات-batch-contracts)
5. [بيئة التشغيل والمواصفات (Runtime & Specs)](#بيئة-التشغيل-والمواصفات-runtime--specs)
6. [المعالجة المتدفقة (Streaming)](#المعالجة-المتدفقة-streaming)
7. [المقاييس والسجل (Metrics & Registry)](#المقاييس-والسجل-metrics--registry)
8. [الأدوات المساعدة (Utils)](#الأدوات-المساعدة-utils)
9. [الاستثناءات (Exceptions)](#الاستثناءات-exceptions)
10. [النماذج (Models)](#النماذج-models)

---

## خط المعالجة (Pipeline)

### `ArabicNormalizationPipeline`

```python
from aranorm import ArabicNormalizationPipeline

pipeline = ArabicNormalizationPipeline(config=None)   # defaults to standard preset
```

الإنشاء:

| الطريقة | التوقيع | الغرض |
|---|---|---|
| `__init__` | `(config=None, cleaner=None, normalizer=None, dialect_identifier=None, metrics=None, hooks=None)` | بناء مع حقن تبعيات كامل (dependency injection) |
| `from_preset` | `(preset: str, **overrides) -> Pipeline` (classmethod) | إعداد مسبق (preset) + تعديلات |
| `from_config_dict` | `(data: Dict) -> Pipeline` (classmethod) | من قاموس عادي |
| `from_spec` | `(spec) -> Pipeline` (classmethod) | من `PipelineSpec` (مُتحقَّق بالبصمة — fingerprint) |
| `builder` | `() -> PipelineBuilder` (classmethod) | بانٍ انسيابي (fluent builder) |

المعالجة:

| الطريقة | القيمة المُعادة | ملاحظات |
|---|---|---|
| `process(text)` | `NormalizationResult` | نص واحد |
| `process_long_text(text, max_chunk_tokens=512, overlap_tokens=0)` | `NormalizationResult` | دمج مقسَّم للمستندات الطويلة |
| `process_batch(texts, batch_size=32, n_workers=1, on_error=None, progress_callback=None, policy=None, cancellation_token=None)` | `List[NormalizationResult]` | يحافظ على الترتيب، متوازٍ |
| `process_batch_retry(texts, max_retries=3, ..., retry_policy=None)` | `BatchRetryReport` | إعادة محاولات محدودة لكل عنصر |
| `process_iter(texts, ...)` | `Iterator[NormalizationResult]` | كسولة، بذاكرة ثابتة |
| `await process_async(text)` | `NormalizationResult` | مدعومة بمجموعة خيوط (thread pool) |
| `await process_batch_async(texts, n_workers=4, ...)` | `List[NormalizationResult]` | دفعة (batch) غير متزامنة (async) |
| `await process_batch_retry_async(texts, ...)` | `BatchRetryReport` | إعادة محاولة غير متزامنة |

الاستبطان:

| الطريقة | القيمة المُعادة |
|---|---|
| `describe()` | ملخص إعدادات مقروء للبشر |
| `describe_operational()` | وصف آلي مُرقَّم الإصدار |
| `configuration_fingerprint()` | بصمة SHA-256 للإعدادات القياسية (canonical) |
| `to_spec(metadata=None)` / `metrics_snapshot()` | `PipelineSpec` / `ProcessingMetricsSnapshot` |

### `NormalizationResult` (صف بيانات — dataclass)

| الحقل | النوع | المعنى |
|---|---|---|
| `original_text` | `str` | المدخل الخام |
| `normalized_text` | `str` | المخرج النهائي |
| `dialect` | `Optional[str]` | التسمية المكتشفة (EGY/GLF/LEV/.../MSA) |
| `dialect_confidence` | `Optional[float]` | 0–1 |
| `coda_text` / `msa_text` | `Optional[str]` | متوفرتان عند ضبط `dialect_target` |
| `processing_metadata` | `Dict[str, Any]` | بيانات وصفية للمراحل |
| `applied_steps` | `List[str]` | المعالجات التي عملت |
| `processing_time_ms` | `Optional[float]` | المدة |
| `stop_words_removed` | `Optional[str]` | النص بعد إزالة كلمات الوقف (stop words) |
| `stop_words_found` | `Optional[Set[str]]` | كلمات الوقف المطابَقة |
| `stop_words_stats` | `Optional[Dict]` | count / total_tokens / percentage / by_category |
| `stop_words_by_category` / `stop_words_by_dialect` | `Optional[Dict]` | الإسناد |
| `steps_trace` | `Optional[List[Tuple[str, str]]]` | عند `emit_steps_trace=True` |

الخصائص: `dialect_label`، `confidence_score`، `is_msa`. الطرق: `to_dict()`، `to_json()`، `from_dict()`، `to_csv_row()`.

### `PipelineBuilder`

```python
pipeline = (
    ArabicNormalizationPipeline.builder()
    .add_cleaner(clean_urls=True, clean_mentions=True)          # clean_*/remove_* flags
    .add_normalizer(normalize_alef=True, normalize_tatweel=True)
    .add_dialect_processor(identify=True, normalize_to="msa", supported_dialects=None)
    .add_stop_words(mode="remove", scope="universal")
    .build()
)
```

---

## PipelineConfig

المرجع الكامل للحقول في [دليل الإعدادات](configuration.md). الواجهة البرمجية:

| العضو | التوقيع |
|---|---|
| `to_dict()` / `to_json()` / `to_yaml()` | التسلسل (serialization) |
| `from_dict(data)` / `from_json(s)` / `from_yaml(s)` / `from_file(path)` | إلغاء التسلسل (صارم — المفاتيح غير المعروفة تثير خطأ) |
| `from_preset(preset, **overrides)` | مصنع الإعداد المسبق |
| `merge(other)` | دمج واعٍ بالحقول → إعدادات جديدة |
| `copy_with(**overrides)` | تجاوز مسطّح → إعدادات جديدة |
| `validate()` | يثير `ConfigurationError` عند التعارض |

التعدادات (enums): `Preset` (`light`/`standard`/`deep`/`social_media`)، `DialectTarget` (`none`/`coda`/`msa`).

### `ResourceLimits` (مجمَّد)

`max_text_length=1_000_000`، `max_batch_size=10_000`، `max_workers=64`، `reject_null_bytes=True` — إضافةً إلى `to_dict()` / `from_dict()`.

---

## StopWordsConfig

صف بيانات مجمَّد — الدلالات الكاملة في [دليل كلمات الوقف](stopwords.md).

| الحقل | النوع | الافتراضي |
|---|---|---|
| `mode` | `str` | `"remove"` (`remove`/`extract`/`highlight`/`count`) |
| `scope` | `str` | `"universal"` (`universal`/`msa_only`/`dialect_aware`/`custom`) |
| `dialects` | `FrozenSet[str]` | `frozenset()` (EGY/GLF/LEV/IRQ/NOR/TUN/YEM/MSA) |
| `preserve_negation` | `bool` | `True` |
| `preserve_emphasis` | `bool` | `False` |
| `preserve_prepositions` | `bool` | `False` |
| `remove_filler` | `bool` | `True` |
| `remove_arabizi` / `remove_internet` / `remove_numbers` | `bool` | `False` |
| `custom_stop_words` / `excluded_stop_words` | `Optional[FrozenSet[str]]` | `None` |

الطرق الصنفية (classmethods): `for_social_media()`، `for_dialect(*codes)`، `count_only()`.

### `StopWordsRegistry`

`is_stop(word, dialect=None, is_arabizi=False, is_internet=False)` · `get_words(scope, dialects=None)` · `get_by_category(category)` · `get_stats()` · `add_custom(words)` · `get_all_dialects()` — مدعومة ببنية Trie، وبحث بتعقيد O(طول الكلمة)، وتخزين مؤقت LRU.

---

## عقود الدفعات (Batch Contracts)

```python
from aranorm import (
    BatchProcessingPolicy,   # mode: "fail_fast" | "collect" | "skip"
    BatchRetryPolicy,        # max_retries=3 (0-10), batch_size=32, n_workers=1
    BatchRetryReport,        # results, failed_indices, retry_report, to_dict()
    CancellationToken,       # cancel(), is_cancelled, raise_if_cancelled()
    PipelineHooks,           # before_process / after_process / on_error callables
    BatchProcessingError,    # .failed_indices, .errors, .results (partial)
)
```

`on_error: ErrorHandler = Callable[[int, str, Exception], Optional[str]]` — أعِد سلسلة تراجع (fallback) أو `None` للتخطي.

---

## بيئة التشغيل والمواصفات (Runtime & Specs)

### `PipelineRuntime`

```python
from aranorm import PipelineRuntime

runtime = PipelineRuntime(config)          # or factory=callable
runtime.process(text)                      # snapshot-consistent
runtime.process_batch(texts, batch_size=32, n_workers=1)
runtime.get_pipeline()
runtime.reload(new_config) -> ReloadResult # atomic; old snapshot kept on failure
runtime.reload_from_file(path) / runtime.reload_from_spec_file(path)
runtime.health() -> RuntimeHealth          # .ready, .status ("ready"/"degraded")
runtime.describe() / runtime.spec() / runtime.generation
```

### `PipelineSpec` (مجمَّد، مخطط v1)

`from_pipeline(pipeline, metadata=None)` · `from_dict` / `from_json(text, max_bytes=1MiB)` / `read_file(path)` · `to_pipeline()` (مُتحقَّق بالبصمة) · `to_json()` / `write_file(path)` (ذرّي). الثوابت: `PIPELINE_SPEC_SCHEMA_VERSION`، `DEFAULT_MAX_SPEC_BYTES`.

### `PipelineSnapshot`

`config`، `stage_order`، `aranorm_version`، `metadata` + `save/load/diff` — عبر `snapshot_pipeline(config)` أو `aranorm snapshot save|restore`.

---

## المعالجة المتدفقة (Streaming)

```python
from aranorm import StreamingSession, StreamCheckpoint, StreamingSessionReport, fingerprint_file

fingerprint_file(path, chunk_bytes=1_048_576) -> str            # streamed SHA-256

session = StreamingSession(
    pipeline, source_path, output_path, checkpoint_path,
    batch_size=32, n_workers=1, on_error=None,
    cancellation_token=None, max_input_bytes=1_073_741_824, lock_enabled=False,
)
report = session.run(resume=True)   # -> StreamingSessionReport(processed_count,
                                    #    next_index, resumed, completed, cancelled)
```

ثوابت نقطة التفتيش (checkpoint): يجب أن تتطابق بصمة SHA-256 للمصدر + بصمة خط المعالجة + مسار المخرجات جميعها، وإلا ثار `CheckpointError`. تعديل المصدر أثناء التشغيل → `StreamingSourceChangedError`. عملية أخرى تمسك القفل → `StreamingSessionConflictError`. راجع [دليل المعالجة المتدفقة](streaming.md).

---

## المقاييس والسجل (Metrics & Registry)

```python
from aranorm import (
    ProcessingMetrics,             # record(success=, elapsed_ms=), snapshot(), reset(), merge()
    ProcessingMetricsSnapshot,     # total_items, succeeded, failed, average_time_ms,
                                   # throughput_per_second, to_dict/to_json/from_dict
    ProcessorRegistry,             # register/get/names/contains/snapshot/discover_report
    ProcessorFactory,              # create(name, **kwargs), available()
    PluginDiscoveryReport,         # .ok, .discovered, .failures, to_dict()
)
```

اكتشاف الإضافات (plugins): مجموعة نقاط الدخول (entry-point) هي `aranorm.processors` (`aranorm plugins --strict`).

---

## الأدوات المساعدة (Utils)

```python
from aranorm.utils import (
    # Tokenization
    ArabicTokenizer, word_tokenize, sent_tokenize,        # Token, Sentence dataclasses
    # Stemming & roots
    ArabicStemmer, stem, stem_sentence, RootExtractor, extract_root,
    # Language & keyboards
    LanguageDetector, detect_language, is_arabic,
    ArabicKeyboardFixer, fix_keyboard_text,
    # Fuzzy matching
    FuzzyArabicMatcher, fuzzy_search, blended_similarity, canonical_form,
    # Statistics
    compute_stats, compare_stats,                          # TextStats dataclass
    # Chunking
    TextChunker, chunk_text,                               # TextChunk dataclass
    # Caching
    NormalizationCache,                                    # LRU + single-flight
    # Export
    BatchExporter, StreamingBatchExporter, export_jsonl,   # csv/json/jsonl
    # Progress
    ProgressCallback, ConsoleProgressCallback, TqdmProgressCallback, NoOpProgressCallback,
    # Pure helpers
    normalize_alef, remove_diacritics, normalize_unicode, collapse_whitespace,
    strip_punctuation, levenshtein, contains_arabic,
)
from aranorm.utils.dialect_depth import DialectAnalyzer, analyze_dialect  # region scoring
from aranorm.utils.validators import validate_text
```

أبرز النقاط:

```python
NormalizationCache(pipeline, maxsize=4096)     # .process (single-flight), .stats(), .invalidate()
compute_stats(text, top_n=10) -> TextStats     # 18 metrics incl. readability_score
ArabicStemmer(strip_prefixes=True, strip_suffixes=True).stem("والكتب")  # → كتب
BatchExporter(results).to_csv/to_json/to_jsonl/to_dataframe
```

---

## الاستثناءات (Exceptions)

جميعها ترث من `AraNormError` (راجع [مخطط تسلسل الأخطاء](architecture.md#تسلسل-الأخطاء)):

```python
from aranorm import (
    AraNormError, NormalizationError, DialectDetectionError, InvalidTextError,
    ProcessorNotFoundError, IntegrationUnavailableError, ConfigurationError,
    ProcessingTimeoutError, ProcessingCancelledError, DataLoadError,
    BatchProcessingError, StreamingSessionError, CheckpointError,
    StreamingSessionConflictError, StreamingSourceChangedError,
)
```

---

## النماذج (Models)

اختيارية — تتطلب حزم الإضافات (extras) `[ml]` / `[camel]` (راجع [دليل التكاملات](integrations.md)):

```python
from aranorm.models import CODAModel, MSAModel, DialectIDModel

coda = CODAModel("CAMeL-Lab/arabart")   # any HF Seq2Seq; downloads on first use
coda.normalize("شلونك اليوم") -> str

msa = MSAModel("Helsinki-NLP/opus-mt-ar-ar")
msa.normalize_batch([...]) -> List[str]

did = DialectIDModel(supported_dialects=["EGY", "GLF"])   # needs aranorm[camel]
did.predict("إزيك عامل إيه") -> ("EGY", 0.9)
```
