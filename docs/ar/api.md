# المرجع البرمجي — API Reference

> **النسخة الإنجليزية:** [API Reference](../api.md)

الواجهة البرمجية (API) العامة الكاملة لـ AraNorm 1.45.0، منظمة حسب الوحدات. كل رمز مذكور هنا مُصدَّر من الحزمة العليا `aranorm` (أو من إحدى وحداتها العامة الثماني)، وموصوف الأنواع (typed)، ومغطى بالاختبارات. ومنذ 1.21.0 تكشف الحزمة العليا كل دوال `analyze_*` الفورية الـ33 مباشرة — استيراد واحد يكفي لسطح التحليل كله. جميع الأمثلة في هذه الصفحة نُفِّذت فعلياً على الحزمة المنشورة؛ والمخرجات المعروضة حقيقية.

جذور الاستيراد:

```python
import aranorm                          # pipeline, config, runtime, streaming, exceptions + كل دوال analyze_* الفورية الـ33
from aranorm.analysis import ...        # حزمة تحليل من 163 اسماً (كل عائلات المُحلِّلات)
from aranorm.processors import ...      # جميع فئات المعالجات (الفهرس الكامل)
from aranorm.utils import ...           # tokenizers, stemmers, cache, exporters
from aranorm.integrations import ...    # pandas, sklearn, spaCy, NLTK, HF adapters
from aranorm.models import ...          # CODAModel, MSAModel, DialectIDModel
```

---

## الفهرس الكامل للرموز

كل اسم عام قابل للاستيراد عبر `import aranorm`، مصنّف حسب الموضوع. جميع الأسماء تشير إلى قسمها أدناه.

| الرمز | النوع | القسم |
|---|---|---|
| `ArabicNormalizationPipeline` | فئة | [خط المعالجة](#خط-المعالجة-pipeline) |
| `PipelineBuilder` | فئة | [خط المعالجة](#خط-المعالجة-pipeline) |
| `NormalizationResult` | فئة بيانات | [خط المعالجة](#خط-المعالجة-pipeline) |
| `PipelineConfig` | فئة بيانات | [PipelineConfig](#pipelineconfig) |
| `Preset` | تعداد | [PipelineConfig](#pipelineconfig) |
| `DialectTarget` | تعداد | [PipelineConfig](#pipelineconfig) |
| `ResourceLimits` | فئة بيانات مجمدة | [PipelineConfig](#pipelineconfig) |
| `StopWordsConfig` | فئة بيانات مجمدة | [StopWordsConfig](#stopwordsconfig) |
| `StopWordsRegistry` | فئة | [StopWordsConfig](#stopwordsconfig) |
| `BatchProcessingPolicy` | فئة | [عقود الدفعات](#عقود-الدفعات-batch-contracts) |
| `BatchRetryPolicy` | فئة | [عقود الدفعات](#عقود-الدفعات-batch-contracts) |
| `BatchRetryReport` | فئة بيانات | [عقود الدفعات](#عقود-الدفعات-batch-contracts) |
| `BatchProcessingError` | استثناء | [عقود الدفعات](#عقود-الدفعات-batch-contracts) |
| `CancellationToken` | فئة | [عقود الدفعات](#عقود-الدفعات-batch-contracts) |
| `PipelineHooks` | فئة | [عقود الدفعات](#عقود-الدفعات-batch-contracts) |
| `analyze_anaphora` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_batch` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_coherence` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_complexity` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_contrast` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_corpus` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_dates` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_diff` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_emotions` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_entities` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_figurative` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_fillers` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_idioms` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_keywords` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_loanwords` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_numeric` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_profile` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_pronoun` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_quality` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_quotations` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_readability` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_rhythm` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_root_density` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_rquestions` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_sentiment` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_similarity` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_similarity_matrix` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_spelling` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_style` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_summary` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_topics` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_word_frequency` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `analyze_wordplay` | دالة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `BatchAnalyzer` | فئة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `BatchAnalysisReport` | فئة بيانات | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `QualityDistribution` | فئة بيانات | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `QualityScoreAnalyzer` | فئة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `TextQualityScore` | فئة بيانات | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `SpellingAnalyzer` | فئة | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `SpellingReport` | فئة بيانات | [نقاط دخول التحليل](#نقاط-دخول-التحليل) |
| `PipelineRuntime` | فئة | [بيئة التشغيل والمواصفات](#بيئة-التشغيل-والمواصفات-runtime--specs) |
| `ReloadResult` | فئة بيانات مجمدة | [بيئة التشغيل والمواصفات](#بيئة-التشغيل-والمواصفات-runtime--specs) |
| `RuntimeHealth` | فئة بيانات مجمدة | [بيئة التشغيل والمواصفات](#بيئة-التشغيل-والمواصفات-runtime--specs) |
| `PipelineSpec` | فئة بيانات مجمدة | [بيئة التشغيل والمواصفات](#بيئة-التشغيل-والمواصفات-runtime--specs) |
| `capabilities` | دالة | [بيان القدرات](#بيان-القدرات-capability-manifest) |
| `CapabilitiesManifest` | فئة بيانات مجمدة | [بيان القدرات](#بيان-القدرات-capability-manifest) |
| `MANIFEST_SCHEMA_VERSION` | ثابت | [بيان القدرات](#بيان-القدرات-capability-manifest) |
| `explain_normalization` | دالة | [سطح الشرح](#سطح-الشرح-explain-surface) |
| `ExplainResult` | فئة بيانات | [سطح الشرح](#سطح-الشرح-explain-surface) |
| `ExplainStep` | فئة بيانات | [سطح الشرح](#سطح-الشرح-explain-surface) |
| `to_buckwalter` | دالة | [تحويل Buckwalter](#تحويل-buckwalter-buckwalter-transliteration) |
| `from_buckwalter` | دالة | [تحويل Buckwalter](#تحويل-buckwalter-buckwalter-transliteration) |
| `normalize` | دالة | [التطبيع من نداء واحد](#التطبيع-من-نداء-واحد) |
| `normalize_detailed` | دالة | [التطبيع من نداء واحد](#التطبيع-من-نداء-واحد) |
| `similarity` | دالة | [المقارنة من نداء واحد](#المقارنة-من-نداء-واحد) |
| `compare_texts` | دالة | [المقارنة من نداء واحد](#المقارنة-من-نداء-واحد) |
| `most_similar` | دالة | [المقارنة من نداء واحد](#المقارنة-من-نداء-واحد) |
| `deduplicate` | دالة | [المقارنة من نداء واحد](#المقارنة-من-نداء-واحد) |
| `SimilarityMatch` | فئة بيانات | [المقارنة من نداء واحد](#المقارنة-من-نداء-واحد) |
| `DuplicateRecord` | فئة بيانات | [المقارنة من نداء واحد](#المقارنة-من-نداء-واحد) |
| `DeduplicationResult` | فئة بيانات | [المقارنة من نداء واحد](#المقارنة-من-نداء-واحد) |
| `diagnose` | دالة | [التشخيص من نداء واحد](#التشخيص-من-نداء-واحد) |
| `DiagnoseResult` | فئة بيانات مجمّدة | [التشخيص من نداء واحد](#التشخيص-من-نداء-واحد) |
| `Finding` | فئة بيانات مجمّدة | [التشخيص من نداء واحد](#التشخيص-من-نداء-واحد) |
| `extract` | دالة | [الاستخراج من نداء واحد](#الاستخراج-من-نداء-واحد) |
| `ExtractResult` | فئة بيانات مجمّدة | [الاستخراج من نداء واحد](#الاستخراج-من-نداء-واحد) |
| `ExtractedEntity` | فئة بيانات مجمّدة | [الاستخراج من نداء واحد](#الاستخراج-من-نداء-واحد) |
| `EXTRACT_KINDS` | ثابت | [الاستخراج من نداء واحد](#الاستخراج-من-نداء-واحد) |
| `redact` | دالة | [الإخفاء من نداء واحد](#الإخفاء-من-نداء-واحد) |
| `RedactResult` | فئة بيانات مجمّدة | [الإخفاء من نداء واحد](#الإخفاء-من-نداء-واحد) |
| `RedactedToken` | فئة بيانات مجمّدة | [الإخفاء من نداء واحد](#الإخفاء-من-نداء-واحد) |
| `REDACT_TOKENS` | ثابت | [الإخفاء من نداء واحد](#الإخفاء-من-نداء-واحد) |
| `tokenize` | دالة | [التقطيع من نداء واحد](#التقطيع-من-نداء-واحد) |
| `sentences` | دالة | [التقطيع من نداء واحد](#التقطيع-من-نداء-واحد) |
| `TokenizationResult` | فئة بيانات مجمّدة | [التقطيع من نداء واحد](#التقطيع-من-نداء-واحد) |
| `TextToken` | فئة بيانات مجمّدة | [التقطيع من نداء واحد](#التقطيع-من-نداء-واحد) |
| `SentenceResult` | فئة بيانات مجمّدة | [التقطيع من نداء واحد](#التقطيع-من-نداء-واحد) |
| `SentenceSpan` | فئة بيانات مجمّدة | [التقطيع من نداء واحد](#التقطيع-من-نداء-واحد) |
| `TOKEN_KINDS` | ثابت | [التقطيع من نداء واحد](#التقطيع-من-نداء-واحد) |
| `summarize` | دالة | [التلخيص من نداء واحد](#التلخيص-من-نداء-واحد) |
| `SummaryResult` | فئة بيانات | [التلخيص من نداء واحد](#التلخيص-من-نداء-واحد) |
| `sentiment` | دالة | [الرؤى من نداء واحد](#الرؤى-من-نداء-واحد) |
| `SentimentResult` | فئة بيانات | [الرؤى من نداء واحد](#الرؤى-من-نداء-واحد) |
| `keywords` | دالة | [الرؤى من نداء واحد](#الرؤى-من-نداء-واحد) |
| `KeywordResult` | فئة بيانات | [الرؤى من نداء واحد](#الرؤى-من-نداء-واحد) |
| `dialect` | دالة | [التعرف على اللهجة من نداء واحد](#التعرف-على-اللهجة-من-نداء-واحد) |
| `DialectIdentification` | فئة بيانات | [التعرف على اللهجة من نداء واحد](#التعرف-على-اللهجة-من-نداء-واحد) |
| `ALL_DIALECT_LABELS` | مجموعة مجمدة | [التعرف على اللهجة من نداء واحد](#التعرف-على-اللهجة-من-نداء-واحد) |
| `readability` | دالة | [التقييم من نداء واحد](#التقييم-من-نداء-واحد) |
| `ReadabilityResult` | فئة بيانات | [التقييم من نداء واحد](#التقييم-من-نداء-واحد) |
| `emotions` | دالة | [التقييم من نداء واحد](#التقييم-من-نداء-واحد) |
| `EmotionAnalysisResult` | فئة بيانات | [التقييم من نداء واحد](#التقييم-من-نداء-واحد) |
| `EmotionCounts` | فئة بيانات | [التقييم من نداء واحد](#التقييم-من-نداء-واحد) |
| `wordplay` | دالة | [التلاعب اللفظي من نداء واحد](#التلاعب-اللفظي-من-نداء-واحد) |
| `WordplayResult` | فئة بيانات | [التلاعب اللفظي من نداء واحد](#التلاعب-اللفظي-من-نداء-واحد) |
| `WordplayMention` | فئة بيانات | [التلاعب اللفظي من نداء واحد](#التلاعب-اللفظي-من-نداء-واحد) |
| `entities` | دالة | [الفهم من نداء واحد](#الفهم-من-نداء-واحد) |
| `EntityAnalysisResult` | فئة بيانات | [الفهم من نداء واحد](#الفهم-من-نداء-واحد) |
| `EntitySpan` | فئة بيانات | [الفهم من نداء واحد](#الفهم-من-نداء-واحد) |
| `ENTITY_TYPES` | ثابت | [الفهم من نداء واحد](#الفهم-من-نداء-واحد) |
| `topics` | دالة | [الفهم من نداء واحد](#الفهم-من-نداء-واحد) |
| `TopicClassificationResult` | فئة بيانات | [الفهم من نداء واحد](#الفهم-من-نداء-واحد) |
| `TopicScore` | فئة بيانات | [الفهم من نداء واحد](#الفهم-من-نداء-واحد) |
| `ALL_TOPICS` | ثابت | [الفهم من نداء واحد](#الفهم-من-نداء-واحد) |
| `style` | دالة | [الأسلوب من نداء واحد](#الأسلوب-من-نداء-واحد) |
| `StyleAnalysisResult` / `StyleSignals` | فئتا بيانات | [الأسلوب من نداء واحد](#الأسلوب-من-نداء-واحد) |
| `figurate` | دالة | [البلاغة من نداء واحد](#البلاغة-من-نداء-واحد) |
| `FigurativeResult` / `FigureOccurrence` | فئتا بيانات | [البلاغة من نداء واحد](#البلاغة-من-نداء-واحد) |
| `rhythm` | دالة | [البلاغة من نداء واحد](#البلاغة-من-نداء-واحد) |
| `RhythmResult` / `SajPair` | فئتا بيانات | [البلاغة من نداء واحد](#البلاغة-من-نداء-واحد) |
| `loans` | دالة | [الملمس المعجمي من نداء واحد](#الملمس-المعجمي-من-نداء-واحد) |
| `LoanwordResult` / `LoanwordSpan` | فئتا بيانات | [الملمس المعجمي من نداء واحد](#الملمس-المعجمي-من-نداء-واحد) |
| `roots` | دالة | [الملمس المعجمي من نداء واحد](#الملمس-المعجمي-من-نداء-واحد) |
| `RootDensityResult` | فئة بيانات | [الملمس المعجمي من نداء واحد](#الملمس-المعجمي-من-نداء-واحد) |
| `fillers` | دالة | [الملمس المعجمي من نداء واحد](#الملمس-المعجمي-من-نداء-واحد) |
| `FillerResult` / `FillerSpan` / `RepetitionSpan` | فئات بيانات | [الملمس المعجمي من نداء واحد](#الملمس-المعجمي-من-نداء-واحد) |
| `complexity` | دالة | [الملمس المعجمي من نداء واحد](#الملمس-المعجمي-من-نداء-واحد) |
| `ComplexityResult` | فئة بيانات | [الملمس المعجمي من نداء واحد](#الملمس-المعجمي-من-نداء-واحد) |
| `anaphora` | دالة | [التحليل الخطابي من نداء واحد](#التحليل-الخطابي-من-نداء-واحد) |
| `AnaphoraResult` / `AnaphoraMention` | فئتا بيانات | [التحليل الخطابي من نداء واحد](#التحليل-الخطابي-من-نداء-واحد) |
| `coherence` | دالة | [التحليل الخطابي من نداء واحد](#التحليل-الخطابي-من-نداء-واحد) |
| `CoherenceScore` / `CoherenceBreakdown` | فئتا بيانات | [التحليل الخطابي من نداء واحد](#التحليل-الخطابي-من-نداء-واحد) |
| `rquestions` | دالة | [التحليل الخطابي من نداء واحد](#التحليل-الخطابي-من-نداء-واحد) |
| `RhetoricalQuestionsResult` / `RhetoricalQuestion` | فئتا بيانات | [التحليل الخطابي من نداء واحد](#التحليل-الخطابي-من-نداء-واحد) |
| `quotation` | دالة | [التحليل الخطابي من نداء واحد](#التحليل-الخطابي-من-نداء-واحد) |
| `QuotationResult` / `QuotationSpan` | فئتا بيانات | [التحليل الخطابي من نداء واحد](#التحليل-الخطابي-من-نداء-واحد) |
| `dates` | دالة | [الإشارات الملموسة من نداء واحد](#الإشارات-الملموسة-من-نداء-واحد) |
| `DateResult` / `DateSpan` | فئتا بيانات | [الإشارات الملموسة من نداء واحد](#الإشارات-الملموسة-من-نداء-واحد) |
| `numbers` | دالة | [الإشارات الملموسة من نداء واحد](#الإشارات-الملموسة-من-نداء-واحد) |
| `NumericResult` / `NumericSpan` | فئتا بيانات | [الإشارات الملموسة من نداء واحد](#الإشارات-الملموسة-من-نداء-واحد) |
| `pronouns` | دالة | [الإشارات الملموسة من نداء واحد](#الإشارات-الملموسة-من-نداء-واحد) |
| `PronounTextResult` / `PronounMention` / `PronounAnalysisResult` / `CliticSegment` | فئات بيانات | [الإشارات الملموسة من نداء واحد](#الإشارات-الملموسة-من-نداء-واحد) |
| `spelling` | دالة | [الإشارات الملموسة من نداء واحد](#الإشارات-الملموسة-من-نداء-واحد) |
| `SpellingReport` / `SpellingCorrection` | فئتا بيانات | [الإشارات الملموسة من نداء واحد](#الإشارات-الملموسة-من-نداء-واحد) |
| `profile` | دالة | [مقاييس النص من نداء واحد](#مقاييس-النص-من-نداء-واحد) |
| `ProfilerResult` / `ProfilerInsight` | فئة بيانات | [مقاييس النص من نداء واحد](#مقاييس-النص-من-نداء-واحد) |
| `quality` | دالة | [مقاييس النص من نداء واحد](#مقاييس-النص-من-نداء-واحد) |
| `TextQualityScore` / `ComponentScore` | فئة بيانات | [مقاييس النص من نداء واحد](#مقاييس-النص-من-نداء-واحد) |
| `wordfreq` | دالة | [مقاييس النص من نداء واحد](#مقاييس-النص-من-نداء-واحد) |
| `WordFrequencyResult` / `FrequencyEntry` | فئة بيانات | [مقاييس النص من نداء واحد](#مقاييس-النص-من-نداء-واحد) |
| `idioms` | دالة | [مقاييس النص من نداء واحد](#مقاييس-النص-من-نداء-واحد) |
| `IdiomAnalysisResult` / `IdiomSpan` | فئة بيانات | [مقاييس النص من نداء واحد](#مقاييس-النص-من-نداء-واحد) |
| `textanalysis` | دالة | [تحليل النص من نداء واحد](#تحليل-النص-من-نداء-واحد) |
| `TextAnalysisResult` | فئة بيانات | [تحليل النص من نداء واحد](#تحليل-النص-من-نداء-واحد) |
| `contrast` | دالة | [تحليل النص من نداء واحد](#تحليل-النص-من-نداء-واحد) |
| `ContrastResult` / `ContrastPair` | فئة بيانات | [تحليل النص من نداء واحد](#تحليل-النص-من-نداء-واحد) |
| `report` | دالة | [التقرير التركيبي من نداء واحد](#التقرير-التركيبي-من-نداء-واحد) |
| `TextReport` | فئة بيانات | [التقرير التركيبي من نداء واحد](#التقرير-التركيبي-من-نداء-واحد) |
| `chunk` | دالة | [التقسيم من نداء واحد](#التقسيم-من-نداء-واحد) |
| `corpus` | دالة | [أدوات المجموعات النصية من نداء واحد](#أدوات-المجموعات-النصية-من-نداء-واحد) |
| `overlap` | دالة | [أدوات المجموعات النصية من نداء واحد](#أدوات-المجموعات-النصية-من-نداء-واحد) |
| `corpus_compare` / `corpus_stopwords` | دالة | [أدوات المجموعات النصية من نداء واحد](#أدوات-المجموعات-النصية-من-نداء-واحد) |
| `diff` / `diff_from_normalization` | دالة | [أدوات المجموعات النصية من نداء واحد](#أدوات-المجموعات-النصية-من-نداء-واحد) |
| `matrix` | دالة | [أدوات المجموعات النصية من نداء واحد](#أدوات-المجموعات-النصية-من-نداء-واحد) |
| `CorpusAnalysisResult` / `DocumentStats` / `DocumentDistinctiveness` / `OverlapAnalysisResult` / `CorpusStopWordsResult` / `TextDiffResult` / `DiffToken` / `SimilarityMatrixResult` / `ClosestPair` | فئة بيانات | [أدوات المجموعات النصية من نداء واحد](#أدوات-المجموعات-النصية-من-نداء-واحد) |
| `ngrams` / `collocations` / `concordance` | دالة | [الثنائيات والمتلازمات من نداء واحد](#الثنائيات-والمتلازمات-من-نداء-واحد) |
| `NGramResult` / `NGramEntry` / `NGramAnalyzer` / `CollocationResult` / `CollocationPair` / `ConcordanceResult` / `ConcordanceLine` | فئة بيانات/صنف | [الثنائيات والمتلازمات من نداء واحد](#الثنائيات-والمتلازمات-من-نداء-واحد) |
| `batch` | دالة | [تحليل الدفعات من نداء واحد](#تحليل-الدفعات-من-نداء-واحد) |
| `BatchAnalysisReport` / `BatchAnalyzer` / `QualityDistribution` | فئة بيانات/صنف | [تحليل الدفعات من نداء واحد](#تحليل-الدفعات-من-نداء-واحد) |
| `dedupe` | دالة | [كشف التكرار من نداء واحد](#كشف-التكرار-من-نداء-واحد) |
| `DedupeReport` / `DedupeAnalyzer` / `DuplicatePair` / `DedupeCluster` | فئة بيانات/صنف | [كشف التكرار من نداء واحد](#كشف-التكرار-من-نداء-واحد) |
| `search` | دالة | [البحث في المجموعة من نداء واحد](#البحث-في-المجموعة-من-نداء-واحد) |
| `cluster` | دالة | [تجميع المجموعة من نداء واحد](#تجميع-المجموعة-من-نداء-واحد) |
| `ClusterReport` / `ClusterAnalyzer` / `ClusterLink` / `TextCluster` | صنف/فئة بيانات | [تجميع المجموعة من نداء واحد](#تجميع-المجموعة-من-نداء-واحد) |
| `corpus_topics(texts)` | دالة | [تصنيف المجموعة موضوعياً من نداء واحد](#تصنيف-المجموعة-موضوعياً-من-نداء-واحد) |
| `TopicCorpusReport` / `TopicCorpusAnalyzer` / `TopicDoc` | صنف/فئة بيانات | [تصنيف المجموعة موضوعياً من نداء واحد](#تصنيف-المجموعة-موضوعياً-من-نداء-واحد) |
| `timeline(texts)` | دالة | [الخط الزمني للمجموعة من نداء واحد](#الخط-الزمني-للمجموعة-من-نداء-واحد) |
| `TimelineReport` / `TimelineAnalyzer` / `TimelineDoc` | صنف/فئة بيانات | [الخط الزمني للمجموعة من نداء واحد](#الخط-الزمني-للمجموعة-من-نداء-واحد) |
| `corpus_sentiment(texts)` | دالة | [مشاعر المجموعة من نداء واحد](#مشاعر-المجموعة-من-نداء-واحد) |
| `SentimentCorpusReport` / `SentimentCorpusAnalyzer` / `SentimentDoc` | صنف/فئة بيانات | [مشاعر المجموعة من نداء واحد](#مشاعر-المجموعة-من-نداء-واحد) |
| `corpus_emotions(texts)` | دالة | [مشاعر المجموعة (الدلاء الثمانية) من نداء واحد](#مشاعر-المجموعة-الدلاء-الثمانية-من-نداء-واحد) |
| `EmotionCorpusReport` / `EmotionCorpusAnalyzer` / `EmotionDoc` | صنف/فئة بيانات | [مشاعر المجموعة (الدلاء الثمانية) من نداء واحد](#مشاعر-المجموعة-الدلاء-الثمانية-من-نداء-واحد) |
| `corpus_entities(texts)` | دالة | [كيانات المجموعة من نداء واحد](#كيانات-المجموعة-من-نداء-واحد) |
| `EntityCorpusReport` / `EntityCorpusAnalyzer` / `EntityDoc` | صنف/فئة بيانات | [كيانات المجموعة من نداء واحد](#كيانات-المجموعة-من-نداء-واحد) |
| `corpus_readability(texts)` | دالة | [قراءة المجموعة من نداء واحد](#قراءة-المجموعة-من-نداء-واحد) |
| `ReadabilityCorpusReport` / `ReadabilityCorpusAnalyzer` / `ReadabilityDoc` | صنف/فئة بيانات | [قراءة المجموعة من نداء واحد](#قراءة-المجموعة-من-نداء-واحد) |
| `corpus_dialects(texts)` | دالة | [لهجات المجموعة من نداء واحد](#لهجات-المجموعة-من-نداء-واحد) |
| `DialectCorpusReport` / `DialectCorpusAnalyzer` / `DialectDoc` | صنف/فئة بيانات | [لهجات المجموعة من نداء واحد](#لهجات-المجموعة-من-نداء-واحد) |
| `corpus_style(texts)` | دالة | [أسلوب المجموعة من نداء واحد](#أسلوب-المجموعة-من-نداء-واحد) |
| `StyleCorpusReport` / `StyleCorpusAnalyzer` / `StyleDoc` | صنف/فئة بيانات | [أسلوب المجموعة من نداء واحد](#أسلوب-المجموعة-من-نداء-واحد) |
| `corpus_keywords(texts)` | دالة | [كلمات مفتاحية للمجموعة من نداء واحد](#كلمات-مفتاحية-للمجموعة-من-نداء-واحد) |
| `corpus_complexity(texts)` | دالة | [تعقيد المجموعة من نداء واحد](#تعقيد-المجموعة-من-نداء-واحد) |
| `ComplexityCorpusReport` / `ComplexityCorpusAnalyzer` / `ComplexityDoc` | فئة بيانات/صنف | [تعقيد المجموعة من نداء واحد](#تعقيد-المجموعة-من-نداء-واحد) |
| `corpus_quality(texts)` | دالة | [جودة المجموعة من نداء واحد](#جودة-المجموعة-من-نداء-واحد) |
| `corpus_summarize(texts)` | دالة | [تلخيص المجموعة من نداء واحد](#تلخيص-المجموعة-من-نداء-واحد) |
| `QualityCorpusReport` / `QualityCorpusAnalyzer` / `QualityDoc` | فئة بيانات/صنف | [جودة المجموعة من نداء واحد](#جودة-المجموعة-من-نداء-واحد) |
| `SummaryCorpusReport` / `SummaryCorpusAnalyzer` / `SummaryDoc` | فئة بيانات/صنف | [تلخيص المجموعة من نداء واحد](#تلخيص-المجموعة-من-نداء-واحد) |
| `corpus_spelling(texts)` | دالة | [التدقيق الإملائي للمجموعة من نداء واحد](#التدقيق-الإملائي-للمجموعة-من-نداء-واحد) |
| `SpellingCorpusReport` / `SpellingCorpusAnalyzer` / `SpellingDoc` | فئة بيانات/صنف | [التدقيق الإملائي للمجموعة من نداء واحد](#التدقيق-الإملائي-للمجموعة-من-نداء-واحد) |
| `corpus_fillers(texts)` | دالة | [حشو المجموعة من نداء واحد](#حشو-المجموعة-من-نداء-واحد) |
| `corpus_loanwords(texts)` | دالة | [المفردات الدخيلة للمجموعة من نداء واحد](#المفردات-الدخيلة-للمجموعة-من-نداء-واحد) |
| `LoanwordCorpusReport` / `LoanwordCorpusAnalyzer` / `LoanwordDoc` | صنف/بيانات | [المفردات الدخيلة للمجموعة من نداء واحد](#المفردات-الدخيلة-للمجموعة-من-نداء-واحد) |
| `corpus_roots(texts)` | دالة | [اشتقاق الجذور للمجموعة من نداء واحد](#اشتقاق-الجذور-للمجموعة-من-نداء-واحد) |
| `RootCorpusReport` / `RootCorpusAnalyzer` / `RootDoc` | فئة بيانات/صنف | [اشتقاق الجذور للمجموعة من نداء واحد](#اشتقاق-الجذور-للمجموعة-من-نداء-واحد) |
| `corpus_idioms(texts)` | دالة | [التعابير الثابتة للمجموعة من نداء واحد](#التعابير-الثابتة-للمجموعة-من-نداء-واحد) |
| `corpus_dates(texts)` | دالة | [تواريخ المجموعة من نداء واحد](#تواريخ-المجموعة-من-نداء-واحد) |
| `corpus_figurative(texts)` | دالة | [بلاغة المجموعة من نداء واحد](#بلاغة-المجموعة-من-نداء-واحد) |
| `corpus_numbers(texts)` | دالة | [التكميم العددي للمجموعة من نداء واحد](#التكميم-العددي-للمجموعة-من-نداء-واحد) |
| `NumbersCorpusReport` / `NumbersCorpusAnalyzer` / `NumberDoc` | فئة بيانات/صنف | [التكميم العددي للمجموعة من نداء واحد](#التكميم-العددي-للمجموعة-من-نداء-واحد) |
| `corpus_pronouns(texts)` | دالة | [الضمائر المتصلة للمجموعة من نداء واحد](#الضمائر-المتصللة-للمجموعة-من-نداء-واحد) |
| `corpus_rhythm(texts)` | دالة | [الإيقاع للمجموعة من نداء واحد](#الإيقاع-للمجموعة-من-نداء-واحد) |
| `corpus_quotations(texts)` | دالة | [الاقتباسات للمجموعة من نداء واحد](#الاقتباسات-للمجموعة-من-نداء-واحد) |
| `QuotationCorpusReport` / `QuotationCorpusAnalyzer` / `QuotationDoc` | فئة بيانات/صنف | [الاقتباسات للمجموعة من نداء واحد](#الاقتباسات-للمجموعة-من-نداء-واحد) |
| `PronounsCorpusReport` / `PronounsCorpusAnalyzer` / `PronounDoc` | فئة بيانات/صنف | [الضمائر المتصلة للمجموعة من نداء واحد](#الضمائر-المتصللة-للمجموعة-من-نداء-واحد) |
| `IdiomCorpusReport` / `IdiomCorpusAnalyzer` / `IdiomDoc` | فئة بيانات/صنف | [التعابير الثابتة للمجموعة من نداء واحد](#التعابير-الثابتة-للمجموعة-من-نداء-واحد) |
| `FillerCorpusReport` / `FillerCorpusAnalyzer` / `FillerDoc` | فئة بيانات/صنف | [حشو المجموعة من نداء واحد](#حشو-المجموعة-من-نداء-واحد) |
| `KeywordCorpusReport` / `KeywordCorpusAnalyzer` / `KeywordDoc` | صنف/فئة بيانات | [كلمات مفتاحية للمجموعة من نداء واحد](#كلمات-مفتاحية-للمجموعة-من-نداء-واحد) |
| `SearchResult` / `SearchAnalyzer` / `SearchHit` | فئة بيانات/صنف | [البحث في المجموعة من نداء واحد](#البحث-في-المجموعة-من-نداء-واحد) |
| `chunk_text` | دالة | [التقسيم من نداء واحد](#التقسيم-من-نداء-واحد) |
| `TextChunk` / `TextChunker` | فئة بيانات/صنف | [التقسيم من نداء واحد](#التقسيم-من-نداء-واحد) |
| `ProcessingMetrics` | فئة | [المقاييس والسجل](#المقاييس-والسجل-metrics--registry) |
| `ProcessingMetricsSnapshot` | فئة بيانات | [المقاييس والسجل](#المقاييس-والسجل-metrics--registry) |
| `Processor` | صنف مجرد | [المقاييس والسجل](#المقاييس-والسجل-metrics--registry) |
| `ProcessorContext` | فئة بيانات | [المقاييس والسجل](#المقاييس-والسجل-metrics--registry) |
| `ProcessorRegistry` | فئة | [المقاييس والسجل](#المقاييس-والسجل-metrics--registry) |
| `ProcessorFactory` | فئة | [المقاييس والسجل](#المقاييس-والسجل-metrics--registry) |
| `PluginDiscoveryReport` | فئة بيانات | [المقاييس والسجل](#المقاييس-والسجل-metrics--registry) |
| `PluginDiscoveryFailure` | فئة بيانات مجمدة | [المقاييس والسجل](#المقاييس-والسجل-metrics--registry) |
| `ProcessorNotFoundError` | استثناء | [المقاييس والسجل](#المقاييس-والسجل-metrics--registry) |
| `CHECKPOINT_SCHEMA_VERSION` | ثابت | [الثوابت العامة](#الثوابت-العامة) |
| `PIPELINE_SPEC_SCHEMA_VERSION` | ثابت | [الثوابت العامة](#الثوابت-العامة) |
| `DEFAULT_CHECKPOINT_MAX_BYTES` | ثابت | [الثوابت العامة](#الثوابت-العامة) |
| `DEFAULT_FINGERPRINT_CHUNK_BYTES` | ثابت | [الثوابت العامة](#الثوابت-العامة) |
| `DEFAULT_MAX_SPEC_BYTES` | ثابت | [الثوابت العامة](#الثوابت-العامة) |
| `DEFAULT_SESSION_LOCK_SUFFIX` | ثابت | [الثوابت العامة](#الثوابت-العامة) |
| `StreamingSession` | فئة | [المعالجة المتدفقة](#المعالجة-المتدفقة-streaming) |
| `StreamCheckpoint` | فئة بيانات | [المعالجة المتدفقة](#المعالجة-المتدفقة-streaming) |
| `StreamingSessionReport` | فئة بيانات | [المعالجة المتدفقة](#المعالجة-المتدفقة-streaming) |
| `StreamingSessionError` | استثناء | [المعالجة المتدفقة](#المعالجة-المتدفقة-streaming) |
| `StreamingSessionConflictError` | استثناء | [المعالجة المتدفقة](#المعالجة-المتدفقة-streaming) |
| `StreamingSourceChangedError` | استثناء | [المعالجة المتدفقة](#المعالجة-المتدفقة-streaming) |
| `CheckpointError` | استثناء | [المعالجة المتدفقة](#المعالجة-المتدفقة-streaming) |
| `fingerprint_file` | دالة | [المعالجة المتدفقة](#المعالجة-المتدفقة-streaming) |
| `LemmaResult` | dataclass مجمّد | [الـ Lemmatization والـ Stemming](#الـ-lemmatization-والـ-stemming) |
| `AraNormLemmatizer` | صنف | [الـ Lemmatization والـ Stemming](#الـ-lemmatization-والـ-stemming) |
| `SinaToolsLemmatizer` / `AlmaLemmatizer` | صنف (اسم بديل) | [الـ Lemmatization والـ Stemming](#الـ-lemmatization-والـ-stemming) |
| `CamelToolsLemmatizer` | صنف | [الـ Lemmatization والـ Stemming](#الـ-lemmatization-والـ-stemming) |
| `FarasaLemmatizer` | صنف | [الـ Lemmatization والـ Stemming](#الـ-lemmatization-والـ-stemming) |
| `get_lemmatizer` | دالة | [الـ Lemmatization والـ Stemming](#الـ-lemmatization-والـ-stemming) |
| `available_lemmatizers` | دالة | [الـ Lemmatization والـ Stemming](#الـ-lemmatization-والـ-stemming) |
| `lemmatize` | دالة | [الـ Lemmatization والـ Stemming](#الـ-lemmatization-والـ-stemming) |
| `lemmatize_words` | دالة | [الـ Lemmatization والـ Stemming](#الـ-lemmatization-والـ-stemming) |
| `StemResult` | dataclass مجمّد | [الـ Lemmatization والـ Stemming](#الـ-lemmatization-والـ-stemming) |
| `AraNormLightStemmer` | صنف | [الـ Lemmatization والـ Stemming](#الـ-lemmatization-والـ-stemming) |
| `TashaphyneStemmer` | صنف | [الـ Lemmatization والـ Stemming](#الـ-lemmatization-والـ-stemming) |
| `ARLStemStemmer` | صنف | [الـ Lemmatization والـ Stemming](#الـ-lemmatization-والـ-stemming) |
| `ARLStem2Stemmer` | صنف | [الـ Lemmatization والـ Stemming](#الـ-lemmatization-والـ-stemming) |
| `FarasaStemmer` | صنف | [الـ Lemmatization والـ Stemming](#الـ-lemmatization-والـ-stemming) |
| `get_stemmer` | دالة | [الـ Lemmatization والـ Stemming](#الـ-lemmatization-والـ-stemming) |
| `available_stemmers` | دالة | [الـ Lemmatization والـ Stemming](#الـ-lemmatization-والـ-stemming) |
| `stem_word` | دالة | [الـ Lemmatization والـ Stemming](#الـ-lemmatization-والـ-stemming) |
| `stem_words` | دالة | [الـ Lemmatization والـ Stemming](#الـ-lemmatization-والـ-stemming) |
| `stem_text` | دالة | [الـ Lemmatization والـ Stemming](#الـ-lemmatization-والـ-stemming) |
| (حزمة utils) | وحدة | [الأدوات المساعدة](#الأدوات-المساعدة-utils) |
| `AraNormError` | استثناء | [الاستثناءات](#الاستثناءات-exceptions) |
| `NormalizationError` | استثناء | [الاستثناءات](#الاستثناءات-exceptions) |
| `DialectDetectionError` | استثناء | [الاستثناءات](#الاستثناءات-exceptions) |
| `InvalidTextError` | استثناء | [الاستثناءات](#الاستثناءات-exceptions) |
| `ConfigurationError` | استثناء | [الاستثناءات](#الاستثناءات-exceptions) |
| `ProcessingTimeoutError` | استثناء | [الاستثناءات](#الاستثناءات-exceptions) |
| `ProcessingCancelledError` | استثناء | [الاستثناءات](#الاستثناءات-exceptions) |
| `DataLoadError` | استثناء | [الاستثناءات](#الاستثناءات-exceptions) |
| `IntegrationUnavailableError` | استثناء | [الاستثناءات](#الاستثناءات-exceptions) |
| (حزمة models) | وحدة | [النماذج](#النماذج-models) |

الوحدات العامة المُصدَّرة في المستوى الأعلى: `aranorm.analysis` و`aranorm.core` و`aranorm.exceptions` و`aranorm.lemmatization` و`aranorm.processors` و`aranorm.stages` و`aranorm.stemming` و`aranorm.utils`.

---

## جدول المحتويات

1. [خط المعالجة (Pipeline)](#خط-المعالجة-pipeline)
2. [التطبيع من نداء واحد](#التطبيع-من-نداء-واحد)
3. [المقارنة من نداء واحد](#المقارنة-من-نداء-واحد)
4. [التشخيص من نداء واحد](#التشخيص-من-نداء-واحد)
5. [الاستخراج من نداء واحد](#الاستخراج-من-نداء-واحد)
6. [الإخفاء من نداء واحد](#الإخفاء-من-نداء-واحد)
7. [التقطيع من نداء واحد](#التقطيع-من-نداء-واحد)
8. [التلخيص من نداء واحد](#التلخيص-من-نداء-واحد)
9. [الرؤى من نداء واحد](#الرؤى-من-نداء-واحد)
10. [التعرف على اللهجة من نداء واحد](#التعرف-على-اللهجة-من-نداء-واحد)
11. [التقييم من نداء واحد](#التقييم-من-نداء-واحد)
12. [التلاعب اللفظي من نداء واحد](#التلاعب-اللفظي-من-نداء-واحد)
13. [الفهم من نداء واحد](#الفهم-من-نداء-واحد)
14. [الأسلوب من نداء واحد](#الأسلوب-من-نداء-واحد)
15. [البلاغة من نداء واحد](#البلاغة-من-نداء-واحد)
16. [الملمس المعجمي من نداء واحد](#الملمس-المعجمي-من-نداء-واحد)
17. [التحليل الخطابي من نداء واحد](#التحليل-الخطابي-من-نداء-واحد)
18. [الإشارات الملموسة من نداء واحد](#الإشارات-الملموسة-من-نداء-واحد)
19. [مقاييس النص من نداء واحد](#مقاييس-النص-من-نداء-واحد)
20. [تحليل النص من نداء واحد](#تحليل-النص-من-نداء-واحد)
21. [التقرير التركيبي من نداء واحد](#التقرير-التركيبي-من-نداء-واحد)
22. [التقسيم من نداء واحد](#التقسيم-من-نداء-واحد)
23. [أدوات المجموعات النصية من نداء واحد](#أدوات-المجموعات-النصية-من-نداء-واحد)
24. [الثنائيات والمتلازمات من نداء واحد](#الثنائيات-والمتلازمات-من-نداء-واحد)
25. [تحليل الدفعات من نداء واحد](#تحليل-الدفعات-من-نداء-واحد)
26. [كشف التكرار من نداء واحد](#كشف-التكرار-من-نداء-واحد)
27. [البحث في المجموعة من نداء واحد](#البحث-في-المجموعة-من-نداء-واحد)
28. [تجميع المجموعة من نداء واحد](#تجميع-المجموعة-من-نداء-واحد)
29. [تصنيف المجموعة موضوعياً من نداء واحد](#تصنيف-المجموعة-موضوعياً-من-نداء-واحد)
30. [الخط الزمني للمجموعة من نداء واحد](#الخط-الزمني-للمجموعة-من-نداء-واحد)
31. [مشاعر المجموعة من نداء واحد](#مشاعر-المجموعة-من-نداء-واحد)
32. [مشاعر المجموعة (الدلاء الثمانية) من نداء واحد](#مشاعر-المجموعة-الدلاء-الثمانية-من-نداء-واحد)
33. [كيانات المجموعة من نداء واحد](#كيانات-المجموعة-من-نداء-واحد)
34. [قراءة المجموعة من نداء واحد](#قراءة-المجموعة-من-نداء-واحد)
35. [لهجات المجموعة من نداء واحد](#لهجات-المجموعة-من-نداء-واحد)
36. [عقود الدفعات (Batch Contracts)](#عقود-الدفعات-batch-contracts)
37. [نقاط دخول التحليل](#نقاط-دخول-التحليل)
38. [مساحة `aranorm.analysis`](#مساحة-aranormanalysis)
39. [بيئة التشغيل والمواصفات (Runtime & Specs)](#بيئة-التشغيل-والمواصفات-runtime--specs)
40. [بيان القدرات (Capability Manifest)](#بيان-القدرات-capability-manifest)
41. [سطح الشرح (Explain Surface)](#سطح-الشرح-explain-surface)
42. [تحويل Buckwalter (Buckwalter Transliteration)](#تحويل-buckwalter-buckwalter-transliteration)
43. [المقاييس والسجل (Metrics & Registry)](#المقاييس-والسجل-metrics--registry)
44. [الثوابت العامة](#الثوابت-العامة)
45. [المعالجة المتدفقة (Streaming)](#المعالجة-المتدفقة-streaming)
46. [الأدوات المساعدة (Utils)](#الأدوات-المساعدة-utils)
47. [الـ Lemmatization والـ Stemming](#الـ-lemmatization-والـ-stemming)
48. [الاستثناءات (Exceptions)](#الاستثناءات-exceptions)
49. [النماذج (Models)](#النماذج-models)

---

## خط المعالجة (Pipeline)

### `ArabicNormalizationPipeline`

```python
from aranorm import ArabicNormalizationPipeline

pipeline = ArabicNormalizationPipeline(config=None)   # الافتراضي: preset قياسي
```

البناء:

| التابع | التوقيع | الغرض |
|---|---|---|
| `__init__` | `(config=None, cleaner=None, normalizer=None, dialect_identifier=None, metrics=None, hooks=None)` | بناء بحقن تبعيات كامل |
| `from_preset` | `(preset: str, **overrides) -> Pipeline` (تابع صنفي) | preset مع تعديلات |
| `from_config_dict` | `(data: Dict) -> Pipeline` (تابع صنفي) | من قاموس عادي |
| `from_spec` | `(spec) -> Pipeline` (تابع صنفي) | من `PipelineSpec` (بتحقق بصمة) |
| `builder` | `() -> PipelineBuilder` (تابع صنفي) | البانِ الانسيابي |

المعالجة:

| التابع | يعيد | ملاحظات |
|---|---|---|
| `process(text)` | `NormalizationResult` | نص مفرد |
| `process_long_text(text, max_chunk_tokens=512, overlap_tokens=0)` | `NormalizationResult` | دمج مجزّأ للمستندات الطويلة |
| `process_batch(texts, batch_size=32, n_workers=1, on_error=None, progress_callback=None, policy=None, cancellation_token=None)` | `List[NormalizationResult]` | متوازٍ يحفظ الترتيب |
| `process_batch_retry(texts, max_retries=3, ..., retry_policy=None)` | `BatchRetryReport` | إعادة محاولة محدودة لكل عنصر |
| `process_iter(texts, ...)` | `Iterator[NormalizationResult]` | كسول، ذاكرة ثابتة |
| `await process_async(text)` | `NormalizationResult` | مدعوم بمجموعة خيوط |
| `await process_batch_async(texts, n_workers=4, ...)` | `List[NormalizationResult]` | دفعة غير متزامنة |
| `await process_batch_retry_async(texts, ...)` | `BatchRetryReport` | إعادة محاولة غير متزامنة |

الاستبطان:

| التابع | يعيد |
|---|---|
| `describe()` | ملخص إعدادات مقروء بشرياً |
| `describe_operational()` | وصف آلي مُنسّخ بالإصدار |
| `configuration_fingerprint()` | SHA-256 للإعدادات القانونية |
| `to_spec(metadata=None)` / `metrics_snapshot()` | `PipelineSpec` / `ProcessingMetricsSnapshot` |

### `NormalizationResult` (فئة بيانات)

| الحقل | النوع | المعنى |
|---|---|---|
| `original_text` | `str` | المدخل الخام |
| `normalized_text` | `str` | الناتج النهائي |
| `dialect` | `Optional[str]` | التسمية المكتشفة (EGY/GLF/LEV/.../MSA) |
| `dialect_confidence` | `Optional[float]` | من 0 إلى 1 |
| `coda_text` / `msa_text` | `Optional[str]` | موجودان حين تُضبط `dialect_target` |
| `processing_metadata` | `Dict[str, Any]` | بيانات وسيطية للمراحل |
| `applied_steps` | `List[str]` | المعالجات التي عملت |
| `processing_time_ms` | `Optional[float]` | المدة |
| `stop_words_removed` | `Optional[str]` | النص بعد حذف كلمات التوقف |
| `stop_words_found` | `Optional[Set[str]]` | كلمات التوقف المطابقة |
| `stop_words_stats` | `Optional[Dict]` | count / total_tokens / percentage / by_category |
| `stop_words_by_category` / `stop_words_by_dialect` | `Optional[Dict]` | الإسناد |
| `steps_trace` | `Optional[List[Tuple[str, str]]]` | حين `emit_steps_trace=True` |

الخصائص: `dialect_label` و`confidence_score` و`is_msa`. التوابع: `to_dict()` و`to_json()` و`from_dict()` و`to_csv_row()`.

ملاحظة تسلسل: حين تُفعَّل كلمات التوقف يحمل `processing_metadata["stop_words_result"]` كائن `StopWordsResult` حياً في الذاكرة؛ و`to_dict()` / `to_json()` يحوّلانه تلقائياً إلى قاموس متوافق مع JSON، فلا تتعثر نقاط نهاية الخادم ولا المصدّرات أبداً. فقط نداء `json.dumps` الخام على `result.processing_metadata` مباشرة سيفشل — اعبر دائماً عبر `to_dict()` / `to_json()`.

### `PipelineBuilder`

```python
pipeline = (
    ArabicNormalizationPipeline.builder()
    .add_cleaner(clean_urls=True, clean_mentions=True)          # أعلام clean_*/remove_*
    .add_normalizer(normalize_alef=True, normalize_tatweel=True)
    .add_dialect_processor(identify=True, normalize_to="msa", supported_dialects=None)
    .add_stop_words(mode="remove", scope="universal")
    .build()
)
```

---

## التطبيع من نداء واحد

منذ 1.25.0 — الطريق الأقصر إلى المحرك: دالة واحدة، نص واحد خارجاً، وكل حقل من حقول `PipelineConfig` متاح كتجاوز بالكلمة المفتاحية. تفويض كامل إلى `ArabicNormalizationPipeline.from_preset(preset, **overrides).process(text)`؛ الضمانات نفسها والاستثناءات نفسها.

```python
from aranorm import normalize, normalize_detailed

print(normalize("أهـــلاً شلونك حبيبي؟"))
print(normalize("مَرْحَبًا بالعالم", preset="deep"))

result = normalize_detailed("أهـــلاً شلونك حبيبي؟", preset="social_media")
print(result.dialect, round(result.dialect_confidence, 2), len(result.applied_steps))
```

المخرج المنفَّذ:

```text
اهلا شلونك حبيبي?
مرحبا بالعالم
GLF 0.66 19
```

| الرمز | النوع | العقد |
|---|---|---|
| `normalize(text, preset="standard", **overrides)` | دالة | تُعيد `NormalizationResult.normalized_text` للتشغيلة المكافئة. ‏`preset` ∈ `light`/`standard`/`deep`/`social_media`؛ و`**overrides` حقول `PipelineConfig` تنتصر دائماً على افتراضات الـ preset. يرفع `InvalidTextError` على إدخال غير `str`، و`ValueError` على preset مجهول، و`TypeError` على تجاوز مجهول. النص الفارغ → `""` |
| `normalize_detailed(text, preset="standard", **overrides)` | دالة | العقد نفسه وتُعيد `NormalizationResult` الكاملة (تسمية اللهجة والثقة، الخطوات المطبَّقة، تحليل كلمات الوقف، أهداف CODA/MSA) |
| `aranorm.normalize.normalize` / `aranorm.normalize.normalize_detailed` | وحدة | الوحدة الحاملة `aranorm.normalize` |

عقد التكافؤ (مقفل بالاختبارات): ‏`normalize(text, preset=p, **kw) ==
ArabicNormalizationPipeline.from_preset(p, **kw).process(text).normalized_text`.
بناء الـ pipeline لكل نداء يكلف ≈ 10% فوق pipeline مُعاد استخدامه على النصوص القصيرة؛ للحلقات الضيقة ابنِ الـ pipeline مرة واحدة. الدليل الكامل: [normalize.md](normalize.md).

---

## المقارنة من نداء واحد

منذ 1.26.0 — محرك المقارنة على بعد نداء واحد: رقم تشابه واحد، كائن `SimilarityResult` الكامل، ترتيب أفضل المطابقات، وإزالة تكرارات بالأولوية للأول — كلها تفوّض لمحرك `TextComparator` نفسه خلف أمرَي `compare` / `similar` في سطر الأوامر.

```python
from aranorm import similarity, compare_texts, most_similar, deduplicate

print(similarity("أنا سعيد اليوم", "أنا فرحان اليوم"))
print(compare_texts("أنا سعيد اليوم", "أنا فرحان اليوم").verdict)

matches = most_similar("الطقس جميل اليوم", ["الجو جميل اليوم", "الطقس سيء جداً"])
print([(m.text, m.similarity) for m in matches])

clean = deduplicate(["أهلاً وسهلاً بكم في الموقع", "أهلاً وسهلاً بكم في الموقع!", "الطقس جميل اليوم"])
print(clean.kept_indices, clean.duplicate_count)
```

المخرج المنفَّذ:

```text
0.1
different
[('الجو جميل اليوم', 0.45), ('الطقس سيء جداً', 0.39)]
[0, 2] 1
```

| الرمز | النوع | العقد |
|---|---|---|
| `similarity(text_a, text_b)` | دالة | تُعيد الدرجة المركّبة `overall_similarity` (0-1). ترفع `InvalidTextError` لدخل ليس `str`. التكافؤ مع `TextComparator().compare(a, b).overall_similarity` مثبت بلا شروط. دلالات المحرك الموثَّقة: النصان الفارغان يحقّقان 0.5 (لا كلمات محتوى)؛ وكل جملة تحمل محتوى انعكاسية (1.0) |
| `compare_texts(text_a, text_b)` | دالة | العقد نفسه وتُعيد `SimilarityResult` الكامل (خمسة مقاييس، رموز مشتركة وفريدة، نطاق حكم) |
| `most_similar(query, candidates, *, top_n=None)` | دالة | تُعيد `List[SimilarityMatch]` مرتّبة تنازلياً حسب الدرجة المركّبة؛ والتعادلات تحفظ ترتيب المرشحين. ‏`top_n=0` → `[]`؛ و`top_n` سالبة أو غير صحيحية → `ValueError`؛ وسلسلة واحدة مكان متكرّر → `TypeError` |
| `deduplicate(texts, *, threshold=0.85)` | دالة | إزالة تكرار بالأولوية للأول؛ تُعيد `DeduplicationResult(kept, kept_indices, duplicates, duplicate_count, threshold, input_count)` مع `DuplicateRecord(index, duplicate_of, similarity, verdict, text)` لكل نص مسقوط. التساوي النصي التام يُعدّ تكراراً دائماً؛ والتكرارات القريبة تُلتقط عند `overall_similarity >= threshold`؛ وعتبة خارج 0-1 → `ValueError` |
| `SimilarityMatch` | فئة بيانات | مجمّدة: `text` و`similarity` و`verdict` و`result`؛ مع `to_dict()` |
| `DuplicateRecord` | فئة بيانات | مجمّدة: `index` و`duplicate_of` و`similarity` و`verdict` و`text`؛ مع `to_dict()` |
| `DeduplicationResult` | فئة بيانات | مجمّدة؛ مع `to_dict()` / `to_json()` |
| `aranorm.similarity.*` | وحدة | الوحدة الحاملة `aranorm.similarity` تتقاسم مقارنة واحدة تُبنى بكسول بين الدوال الأربع (≈ 0.11 ms لكل نداء بعد الأول، مقابل ≈ 8 ms لبناء مقارنة جديدة) |

الدليل الكامل: [similarity.md](similarity.md).

---

## التشخيص من نداء واحد

منذ 1.27.0 السؤال الأول — "ما الخلل في هذا النص وماذا يجب أن أشغّل عليه؟" — نداء واحد. ‏`diagnose(text)` تعلّم 20 نوعاً من المشاكل كسجلات `Finding` وتعيد نداء `normalize(...)` جاهزاً للّصق يُنفَّذ على المحرك الحقيقي في كل استدعاء ويُبلَّغ عنه كمُتحقَّق منه (`recommendation_verified`).

```python
from aranorm import diagnose

result = diagnose("أهـــلاً شلونك حبيبي؟ 😊")
print(result.is_clean)
print(result.recommendation)
print(result.recommendation_verified)
print([f.kind for f in result.findings])
```

المخرج المنفَّذ:

```text
False
normalize(text, preset="standard", clean_emojis=True)
True
['diacritics', 'tatweel', 'alef_variants', 'emojis']
```

| الرمز | النوع | العقد |
|---|---|---|
| `diagnose(text)` | دالة | تعيد `DiagnoseResult` مجمّداً: `findings` (20 نوعاً — 17 قابلة للإصلاح + 3 استشارية)، `has_arabic`، `is_clean`، `recommended_preset`، `recommended_overrides`، `recommendation`، `recommendation_verified`؛ مع `to_dict()` / `to_json()`. ترفع `InvalidTextError` لدخل غير `str`؛ والنص الفارغ يُشخَّص باكتشاف `empty` استشاري واحد. عقد `diagnose(normalize(text, **rec)).is_clean == recommendation_verified` صادق لكل نص ما عدا استثناء العربيزي الموثّق (الرموز خارج جدول الترحيل تحفظ تلك الحروف) |
| `Finding` | فئة بيانات مجمّدة | ‏`kind`، `fixable`، `count`، `example` (أول وقوع مع ±10 محارف من السياق، حتمي)، `detail`، `remedy` (العَلَم أو الـ preset بالضبط) |
| `DiagnoseResult` | فئة بيانات مجمّدة | تجمّع الاكتشافات مع التوصية المُتحقَّقة؛ مع `to_dict()` / `to_json()` |
| `aranorm.diagnose.*` | وحدة | الوحدة الحاملة — الكشف يستورد كائنات `aranorm.utils.patterns` / `aranorm.utils.constants` نفسها التي تستخدمها المعالجات، فلا يمكن للتشخيص أن ينحرف عمّا يصلحه المحرك |

الدليل الكامل: [diagnose.md](diagnose.md).

---

## الاستخراج من نداء واحد

منذ 1.28.0 عكس التنظيف هو أيضاً نداء واحد: ‏`extract(text, *kinds)` تسحب الروابط والإيميلات وHTML والإشارات والوسوم والإيموجي ورموز العربيزي وسلاسل الأرقام من النص العربي كسجلات مهيكلة — بالأنماط نفسها التي تستخدمها المعالجات (و`diagnose`)، فلا يمكن للاستخراج أن ينحرف عمّا يزيله المحرك. الكيانات متمايزة بالبناء: كل محرف يُطالب به نوع واحد على الأكثر.

```python
from aranorm import extract

result = extract("راسلني على info@site.com أو زر https://site.com #تقنية")
print(result.count, result.kinds_found)
for e in result.entities:
    print(e.kind, e.value, e.start, e.end)

print(extract("السعر ٥٦ ريالاً")["numbers"][0].ascii_value)
print(extract("تواصل @admin يا 7abibi").filter("arabizi")[0].value)
```

المخرج المنفَّذ:

```text
3 ('urls', 'emails', 'hashtags')
emails info@site.com 11 24
urls https://site.com 31 47
hashtags #تقنية 48 54
56
7abibi
```

| الرمز | النوع | العقد |
|---|---|---|
| `extract(text, *kinds)` | دالة | تعيد `ExtractResult` مجمّداً. تُصفّي `*kinds` إلى أي من الأنواع الثمانية؛ والأسماء المكررة تُجدَّد؛ والأنواع الثمانية كلها تعادل النداء الافتراضي. ترفع `InvalidTextError` لدخل غير `str` و`ConfigurationError` (بسرد الأنواع الصالحة) عند نوع مجهول. النص الفارغ صالح ويعطي نتيجة فارغة. التكلفة النموذجية أقل من 1 ms، كشف نقي حتمي |
| `ExtractResult` | فئة بيانات مجمّدة | ‏`text`، `entities` (مرتّبة بـ`start`، والتعادل بـ`end` ثم `kind`)؛ ‏`count`، `is_empty`، `kinds_found`، `filter(kind)`، `by_kind()`؛ ‏`result[i]` تفهرس الكيانات، و`result["emails"]` تصفي حسب النوع، والتكرار يعطي الكيانات، و`len(result)` العدد، و`"emails" in result` فحص نوع؛ مع `to_dict()` / `to_json()` |
| `ExtractedEntity` | فئة بيانات مجمّدة | ‏`kind`، `value` (الوسوم تتضمن `#` والإشارات `@`)، `start`، `end` (‏`text[start:end] == value` دائماً)، `context` (±10 محارف)، مع `ascii_value` (طيّ الأرقام الهندية-العربية/الفارسية إلى ASCII) و`to_dict()` |
| `EXTRACT_KINDS` | ثابت | ‏`('urls', 'emails', 'html', 'mentions', 'hashtags', 'emojis', 'arabizi', 'numbers')` — الصف الثابت للأنواع بترتيب أولوية الكشف |
| `aranorm.extract.*` | وحدة | الوحدة الحاملة — الأنماط مستوردة من `aranorm.utils.patterns` و`EmojiProcessor._is_emoji`، الكائنات نفسها التي تستخدمها المعالجات و`diagnose()`. الملكية: الأنواع البنيوية تطالب بنطاقاتها، ثم الإيموجي، ثم العربيزي (لاتيني داخل نص عربي — والرمز يحفظ أرقامه، ‏`7abibi` كيان واحد)، ثم سلاسل الأرقام |

الدليل الكامل: [extract.md](extract.md).

---

## الإخفاء من نداء واحد

منذ 1.29.0 أصبح التوأم الخصوصي للاستخراج نداءً واحداً أيضاً: ‏`redact(text, *kinds, replacement=None, tokens=None)` تفوّض الكشف إلى `extract()` — أنماط المحرك نفسها، فلا يمكن للإخفاء أن ينحرف عمّا يكشفه المحرك — وتزرع وسوماً مستقرة صديقة للذكاء الاصطناعي فوق كل مطابقة. افتراضياً يأخذ كل نوع وسمه من `REDACT_TOKENS` ‏(`[URL]` و`[EMAIL]` و`[HTML]` و`[MENTION]` و`[HASHTAG]` و`[EMOJI]` و`[ARABIZI]` و`[NUMBER]`)؛ و`replacement` الموحّد يمحّص كل شيء؛ وربط `tokens` يتجاوز لكل نوع.

```python
from aranorm import redact

result = redact("راسلني على info@site.com أو زر https://site.com #تقنية 😊")
print(result.redacted)
print(result.count, result.kinds_redacted)
for t in result.tokens:
    print(t.kind, repr(t.original), "->", t.token, t.start, t.end)

print(redact("تواصل @admin على a@b.com", replacement="█").redacted)
print(redact("راسل a@b.com أو زر https://x.com", tokens={"emails": "[بريد]", "urls": "[رابط]"}).redacted)
```

المخرج المنفَّذ:

```text
راسلني على [EMAIL] أو زر [URL] [HASHTAG] [EMOJI]
4 ('urls', 'emails', 'hashtags', 'emojis')
emails 'info@site.com' -> [EMAIL] 11 24
urls 'https://site.com' -> [URL] 31 47
hashtags '#تقنية' -> [HASHTAG] 48 54
emojis '😊' -> [EMOJI] 55 56
تواصل █ على █
راسل [بريد] أو زر [رابط]
```

| الرمز | النوع | العقد |
|---|---|---|
| `redact(text, *kinds, replacement=None, tokens=None)` | دالة | تحجب ما يكشفه `extract()` (بلا مسار كشف ثانٍ). ‏`*kinds` تصفّي مثل `extract`؛ و`replacement` يعطي وسماً موحّداً؛ و`tokens` يتجاوز لكل نوع مع الرجوع إلى `REDACT_TOKENS`. ترفع `InvalidTextError` لدخل غير `str`؛ و`ConfigurationError` عند نوع مجهول (حتى كمفتاح في `tokens`) أو `replacement`/قيمة وسم غير نصية أو `tokens` غير ربطي أو تمرير `replacement` و`tokens` معاً. النص الفارغ صالح. لحاف حتمي بتمريرة واحدة، أقل من 1 ms نموذجياً |
| `RedactResult` | فئة بيانات مجمّدة | ‏`text` (دون تغيير)، `redacted` (النص المقنَّع — كل ما خارج مقاطع الكيانات مطابق بايتاً ببايت)، `tokens` بترتيب المستند؛ ‏`count`/`__len__`، `is_empty`، `kinds_redacted`، `original_chars`، `filter(kind)`، `by_kind()`، فهرسة `result[i]`، سكّر `result["emails"]`، و`"emails" in result`، و`to_dict()` / `to_json()` |
| `RedactedToken` | فئة بيانات مجمّدة | ‏`kind`، `original` (النص المصدر المقصوص حرفياً)، `token` (البديل)، `start`، `end` (إزاحات في نص *المصدر* — ‏`text[start:end] == original` دائماً)، `to_dict()` |
| `REDACT_TOKENS` | ثابت | ‏`{'urls': '[URL]', 'emails': '[EMAIL]', 'html': '[HTML]', 'mentions': '[MENTION]', 'hashtags': '[HASHTAG]', 'emojis': '[EMOJI]', 'arabizi': '[ARABIZI]', 'numbers': '[NUMBER]'}` — القاموس الافتراضي المستقر |
| `ExtractResult.redact(*kinds, replacement=None, tokens=None)` | منهج | اللحاف نفسه مطبقاً على كيانات مكتشفة أصلاً — بلا كشف ثانٍ، فلا يمكن لـ`extract(...).redact()` و`redact(...)` أن تختلفا. المعاملات والأخطاء نفسها كالدالة |
| `aranorm.redact.*` | وحدة | الوحدة الحاملة — تستورد `extract` وتعيد استخدام كياناتها المتمايزة المرتبة؛ إخفاء قابل للتدقيق (إعادة الرضم: عُدّ `original` موضعاً بموضع عند كل `start` بترتيب المستند) |

الدليل الكامل: [redact.md](redact.md).

---

## التقطيع من نداء واحد

منذ 1.30.0 أصبحت الخطوة الأولى العالمية نداءً واحداً أيضاً: ‏`tokenize(text, *kinds)` تعيد **تيار وسوم متمايزاً شاملاً قابلاً للعنونة بالإزاحات** بـ10 أنواع (`TOKEN_KINDS` = أنواع `EXTRACT_KINDS` الثمانية + `words` + `punct`)، و`sentences(text, with_tokens=False)` تعيد مقاطع جمل قابلة للعنونة بالإزاحات. الكشف يفوّض الأنواع الثمانية إلى `extract()` ثم يملأ كل فجوة غير فراغية متبقية، فكل محرف يُطالب به وسم واحد على الأكثر ولا شيء غير فراغي يُهمس به.

```python
from aranorm import tokenize, sentences

result = tokenize("مرحباً بكم! تفضلوا بزيارة https://site.com #تقنية 🎉")
print(result.count, result.words)
for t in result:
    print(t.index, t.kind, repr(t.text), t.start, t.end)

sents = sentences("أهلاً بكم. كيف حالكم؟", with_tokens=True)
print(sents.count, sents.plain)
for span in sents:
    print(span.index, span.start, span.end, span.token_count, [t.text for t in span.tokens])
```

المخرج المنفذ:

```text
8 ('مرحباً', 'بكم', 'تفضلوا', 'بزيارة')
0 words 'مرحباً' 0 6
1 words 'بكم' 7 10
2 punct '!' 10 11
3 words 'تفضلوا' 12 18
4 words 'بزيارة' 19 25
5 urls 'https://site.com' 26 42
6 hashtags '#تقنية' 43 49
7 emojis '🎉' 50 51
2 ('أهلاً بكم.', 'كيف حالكم؟')
0 0 10 3 ['أهلاً', 'بكم', '.']
1 11 21 3 ['كيف', 'حالكم', '؟']
```

| الرمز | النوع | العقد |
|---|---|---|
| `tokenize(text, *kinds)` | دالة | تيار وسوم شامل بـ10 أنواع. ‏`*kinds` تصفّي (المكرر يُدَمج؛ والناجون يُعاد ترقيمهم من الصفر)؛ والأنواع العشرة كلها تساوي النداء الافتراضي. ترفع `InvalidTextError` لدخل غير `str` و`ConfigurationError` (تسرد الأنواع الصالحة) عند نوع مجهول. النص الفارغ صالح ويعيد نتيجة فارغة. مسح نقي حتمي، أقل من 1 ms نموذجياً |
| `TokenizationResult` | فئة بيانات مجمّدة | ‏`text` (دون تغيير)، `tokens` مرتبة حسب البداية؛ `count`/`__len__`، `is_empty`، `words` (أسطح وسوم `words`)، `plain` (أسطح كل الوسوم)، `kinds_found`، `filter(kind)`، `by_kind()`، فهرسة `result[i]`، سكر النوع `result["hashtags"]`، اختبار `"kind" in result`، ‏`to_dict()` / `to_json()` |
| `TextToken` | فئة بيانات مجمّدة | ‏`text` (السطح الحرفي)، `kind` (أحد `TOKEN_KINDS`)، `start`، `end` (إزاحات في النص الأصلي — ‏`text[start:end] == text` دائماً)، `index` (موضع التيار)، `normalized` (أحرف صغيرة لـ`words`/`arabizi` — طيّ الحالة اللاتيني فقط — وإلا دون تغيير)، `to_dict()` |
| `sentences(text, with_tokens=False)` | دالة | مقاطع جمل بقواعد الحدود نفسها التي يستخدمها أمر CLI ‏`tokenize --sentences` (مستوردة من `utils.tokenizer` — نمط واحد، صفر انحراف). المقاطع تستبعد الفراغات البادئة/الذيلية وتحفظ الترقيم الختامي. ‏`with_tokens=True` ترفق وسوم `TextToken` المحتواة كلياً بإزاحات مطلقة. ترفع `InvalidTextError` لدخل غير `str`؛ والنص الفارغ صالح |
| `SentenceResult` | فئة بيانات مجمّدة | ‏`text` (دون تغيير)، `sentences` بترتيب المستند؛ `count`/`__len__`، `is_empty`، `plain`، ‏`to_dict()` / `to_json()`، التكرار، الفهرسة الصحيحية (الفهرسة بسلسلة نوع `TypeError`) |
| `SentenceSpan` | فئة بيانات مجمّدة | ‏`text`، `start`، `end` ‏(`text[start:end] == text` دائماً)، `index`، `tokens` (صف فارغ إلا عند `with_tokens=True`)، `token_count`، `to_dict()` |
| `TOKEN_KINDS` | ثابت | ‏`('urls', 'emails', 'html', 'mentions', 'hashtags', 'emojis', 'arabizi', 'numbers', 'words', 'punct')` — قاموس الأنواع العشرة المستقر المشترك مع `extract` / `redact` |
| `aranorm.tokenization.*` | وحدة | الوحدة الحاملة — تستورد `extract` (أنواع الكيانات) و`_SENTENCE_ENDS` من `utils.tokenizer` (قواعد الحدود) وتصنف جذور الفجوات: جذور حروف/علامات/أرقام ← `words`، والترقيم غير الفراغي المتجاور ← وسم `punct` واحد |

الدليل الكامل: [tokenization.md](tokenization.md).

---

## التلخيص من نداء واحد

منذ 1.31.0 صار أكثر سؤال يتكرر عن مستند عربي طويل — «ما الذي يقوله هذا النص فعلاً؟» — على بُعد نداء واحد أيضاً: ‏`summarize(text, *, ratio=0.3, max_sentences=None, min_sentences=1, position_weight=1.2)` يشغّل محرك TF-IDF الاستخلاصي (`ArabicTextSummarizer`) بانحياز موضعي وفلترة كلمات توقف عربية ويعيد `SummaryResult`. حتمي بالكامل — بلا نماذج ولا شبكة ولا عشوائية. النص الفارغ يعيد نتيجة فارغة؛ ومستند الجملة الواحدة يعيد نفسه بنسبة 1.0.

```python
from aranorm import summarize, SummaryResult

article = (
    "أعلنت وزارة الطاقة أمس عن خطة وطنية جديدة لتوسيع إنتاج الطاقة "
    "المتجددة. وتشمل الخطة بناء عشرة محطات شمسية خلال السنوات الخمس "
    "القادمة. وقال وزير الطاقة إن المشروع سيوفر آلاف فرص العمل "
    "للشباب. كما تسهم المحطات الجديدة في خفض انبعاثات الكربون بنسبة "
    "كبيرة. ويرى خبراء أن الخطة تعزز مكانة الدولة في سوق الطاقة "
    "النظيفة. وتشير التقديرات إلى أن الاستثمار المطلوب يتجاوز عشرة "
    "مليارات دولار. ومن المتوقع أن تبدأ أعمال البناء مطلع العام القادم."
)

result = summarize(article)
print(result.summary_text)
print(result.summary_sentence_count, result.original_sentence_count)
print(result.compression_ratio, result.top_keywords[:3])
```

المخرج المنفَّذ:

```text
أعلنت وزارة الطاقة أمس عن خطة وطنية جديدة لتوسيع إنتاج الطاقة المتجددة. كما تسهم المحطات الجديدة في خفض انبعاثات الكربون بنسبة كبيرة.
2 7
0.3056 ['الطاقة', 'الخطة', 'عشرة']
```

| الرمز | النوع | العقد |
|---|---|---|
| `summarize(text, *, ratio, max_sentences, min_sentences, position_weight)` | دالة | ملخص استخلاصي بنداء واحد. ‏`ratio` (افتراضياً 0.3) يُتجاهل عند تمرير `max_sentences`. يرفع `InvalidTextError` على مدخل غير `str` و`ConfigurationError` على معاملات خارج النطاق. المحرك نفسه الذي تستخدمه `analyze_summary()` وأمر `summarize` في CLI — تنفيذ واحد، صفر انحراف |
| `SummaryResult` | فئة بيانات | ‏`original_text` (≤ 200 محرف)، ‏`summary_text`، ‏`summary_sentences` (بترتيب المستند)، ‏`sentence_scores` (معيارية، الأقصى 1.0 تماماً)، ‏`original_sentence_count`، ‏`summary_sentence_count`، ‏`compression_ratio` (`كلمات_الملخص / الكلمات_الأصلية`)، ‏`top_keywords` (كلمات محتوية ≥ 3 أحرف، حتى 10)؛ ‏`to_dict()` / ‏`to_json()` / ‏`from_dict()` تعود بلا فقدان |
| `analyze_summary(text)` | نقطة أحادية | غلاف صندوق التحليل بالمعاملات الافتراضية (يبقى لتناظر الصندوق) |
| أمر CLI ‏`aranorm summarize` | أمر | ‏`TEXT` أو `--file/-f` أو stdin؛ ‏`--max-sentences N` (افتراضياً 3)، ‏`--ratio F` (يتقدم، منذ 1.31.0)، ‏`--json` |

الدليل الكامل: [summarization.md](summarization.md).

---

## الرؤى من نداء واحد

منذ 1.32.0 صار سؤالا «ما مشاعر هذا النص / عن ماذا يتحدث؟» الأكثر تكراراً على بُعد نداء واحد لكل منهما: ‏`sentiment(text)` يشغّل المحرك المعجمي (`SentimentAnalyzer`) — معاجم قطبية (138 كلمة إيجابية / 132 سلبية تغطي الفصحى ومفردات مصرية وخليجية ومغاربية شائعة)، و28 مكثفاً، ونافذة نفي من 3 رموز — ويعيد `SentimentResult` بسلسلة الأدلة كاملة. و`keywords(text, *, top_n=10, min_freq=1, min_word_length=3, reference_corpus=None)` يشغّل المستخرج المُصفى بكلمات التوقف (TF/TF-IDF) (`KeywordExtractor`) ويعيد `KeywordResult`. كلاهما حتمي بالكامل — بلا نماذج ولا شبكة ولا عشوائية. النص الفارغ صالح ويعيد نتيجة حيادية / فارغة.

```python
from aranorm import sentiment, keywords

review = "هذا المنتج رائع جداً وممتاز والخدمة سريعة"
article = (
    "أعلنت وزارة الطاقة عن خطة وطنية لتوسيع إنتاج الطاقة المتجددة. "
    "تشمل الخطة بناء عشرة محطات شمسية خلال السنوات الخمس القادمة. "
    "وقال وزير الطاقة إن المشروع سيوفر آلاف فرص العمل للشباب. "
    "كما تسهم المحطات الجديدة في خفض انبعاثات الكربون."
)

r = sentiment(review)
print(r.label, r.score, r.confidence)
print(r.positive_words, r.intensifiers_found)

kw = keywords(article, top_n=3)
print(kw.top_keywords, kw.coverage_ratio)
```

المخرج المنفَّذ:

```text
positive 1.0 0.52
['رائع'] ['جدا']
['الطاقة', 'أعلنت', 'وزارة'] 0.2632
```

| الرمز | النوع | العقد |
|---|---|---|
| `sentiment(text)` | دالة | مشاعر معجمية بنداء واحد. تعيد `SentimentResult` بـ`label`‏ (`positive`/`negative`/`neutral`) و`score` في `[-1.0, 1.0]` و`confidence` وقوائم الأدلة (`positive_words`، `negative_words`، `intensifiers_found`، `negated_words`) وتقسيم الجمل `sentence_scores`. النص الفارغ صالح (حيادي، درجة 0.0). يرفع `InvalidTextError` على مدخل غير `str`. المحرك نفسه الذي تستخدمه `analyze_sentiment()` وأمر `sentiment` في CLI — تنفيذ واحد، صفر انحراف |
| `SentimentResult` | فئة بيانات | ‏`text`، ‏`score`، ‏`label`، ‏`confidence`، ‏`positive_words`، ‏`negative_words`، ‏`intensifiers_found`، ‏`negated_words`، ‏`sentence_scores`؛ ‏`to_dict()` / ‏`to_json()` |
| `keywords(text, *, top_n, min_freq, min_word_length, reference_corpus)` | دالة | TF مُصفى بكلمات التوقف (TF-IDF مع `reference_corpus`) بنداء واحد. يرفع `InvalidTextError` على مدخل غير `str` (النص أو عناصر المجمع) و`ConfigurationError` عند `top_n`/`min_freq`/`min_word_length` < 1. المحرك نفسه الذي تستخدمه `analyze_keywords()` وأمر `keywords` في CLI — تنفيذ واحد، صفر انحراف |
| `KeywordResult` | فئة بيانات | ‏`original_text`، ‏`keywords` (ثنائيات `(كلمة, درجة)` مرتبة)، ‏`top_keywords`، ‏`keyword_count`، ‏`content_word_count`، ‏`stop_word_count`، ‏`coverage_ratio`؛ ‏`to_dict()` / ‏`to_json()` |
| `analyze_sentiment(text)` / `analyze_keywords(text)` | نقطتان أحاديتان | غلافا صندوق التحليل بالمعاملات الافتراضية (يبقيان لتناظر الصندوق) |
| أوامر CLI ‏`aranorm sentiment` / `aranorm keywords` | أمران | ‏`TEXT` أو `--file/-f` أو stdin؛ ‏`sentiment`: `--json`؛ ‏`keywords`: `--top-n N`، `--json`؛ ومنذ 1.32.0 يمرّ كلاهما عبر السطحتين من نداء واحد |

الدليل الكامل: [insights.md](insights.md).

---

## التعرف على اللهجة من نداء واحد

منذ 1.33.0 صار السؤال الأول عن أي نص عربي خام — *أي عربية هذه؟* —
على بُعد نداء واحد: ‏`dialect(text, *, supported=None,
use_camel_tools=False)` يشغّل محرك العلامات المعجمية الموزونة
(`DialectIdentifier`، المحرك نفسه خلف أمر `dialect` في CLI ومرحلة
`dialect_id` في الـpipeline) ويعيد سجلاً مجمداً من نوع
`DialectIdentification`. عشرة رموز وفق مخطط CAMeL (`EGY`، `GLF`،
`LEV`، `IRQ`، `NOR`، `TUN`، `YEM`، `SDN`، `MTN`، `MSA`)؛ حتمي بالكامل
— بلا نماذج ولا شبكة ولا عشوائية؛ ثقة مرنة بسقف 0.95. النص الفارغ أو
غير العربي صالح ويعيد `UNK` بثقة `0.0`؛ والنص العربي الذي بلا أي
علامة لهجة يعيد الارتداد الموثّق `MSA 0.40`.

```python
from aranorm import dialect

r = dialect("إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق")
print(r.dialect_label, r.confidence_score, r.is_msa)
print(r.to_dict())
print(dialect("").dialect_label)
```

المخرج المنفَّذ:

```text
EGY 0.95 False
{'dialect': 'EGY', 'confidence': 0.95, 'is_msa': False}
UNK
```

| الرمز | النوع | العقد |
|---|---|---|
| `dialect(text, *, supported, use_camel_tools)` | دالة | تعرف على اللهجة بنداء واحد. تعيد `DialectIdentification` بـ`dialect_label` و`confidence_score` في `[0.0, 0.95]` و`is_msa` (مع الاسم المستعار المتوافق `dialect`). ‏`supported` يقيّد رموز المرشحين (الرموز غير المعروفة/غير `str`/الفارغة ترفع `ConfigurationError` مع تسمية الصحيحة)؛ و`use_camel_tools=True` يتطلب `pip install aranorm[camel]` ويرفع `IntegrationUnavailableError` عند غيابه. مدخل غير `str` يرفع `InvalidTextError`؛ والنص الفارغ أو غير العربي يعيد `UNK 0.0`. المحرك نفسه الذي تستخدمه مرحلة `dialect_id` في الـpipeline وأمر `dialect` في CLI — تنفيذ واحد، صفر انحراف |
| `DialectIdentification` | فئة بيانات | سجل مجمد: ‏`dialect_label`، ‏`confidence_score`، ‏`is_msa`؛ اسم مستعار متوافق `dialect`؛ جديد `to_dict()` / `to_json()` بمفاتيح مطابقة لمخرج `--json` في CLI ‏(`dialect`، `confidence`، `is_msa`) |
| `ALL_DIALECT_LABELS` | مجموعة مجمدة | الرموز العشرة المدعومة — ‏`EGY`، `GLF`، `LEV`، `IRQ`، `NOR`، `TUN`، `YEM`، `SDN`، `MTN`، `MSA` — للعدّ البرمجي |
| أمر CLI ‏`aranorm dialect` | أمر | ‏`TEXT`؛ ومنذ 1.33.0 أيضاً `--supported "EGY,GLF"` (تقييد المرشحين مفصولاً بفواصل؛ الرموز غير المعروفة تخرج بشيفرة `1`) و`--camel` (نموذج CAMeL Tools؛ الثبّت المفقود يخرج بشيفرة `1`)؛ و`--json` يعيد `dialect` و`confidence` و`is_msa` — يمضي عبر سطح النداء الواحد |

الدليل الكامل: [dialect-identification.md](dialect-identification.md).

---

## التقييم من نداء واحد

منذ 1.34.0 أصبح لسؤالين إضافيين عن أي نص — *ما مستوى سهولة قراءته؟*
و*ما المشاعر التي يعبر عنها؟* — جواب بنداء واحد لكل منهما:
`readability(text, *, max_easy_sentence=10, max_easy_word=5)` تعيد
المقياس المركب متعدد المحاور (`ArabicReadabilityAnalyzer`) — درجة
`score` من 0–100 (الأعلى أسهل)، وصفاً `readability_label`
(`very_easy`/`easy`/`moderate`/`complex`/`very_complex` و`unknown`
للمدخل الفارغ) وكل العوامل في `detail`؛ و`emotions(text)` تعيد
التصنيف الوجداني المعجمي بأسلوب بلوتشيك (`EmotionAnalyzer`) —
`dominant_emotion` على ثمانية أوعية، و`counts` لكل وعاء، وسلسلة الأدلة
`matched_words`، و`confidence` مشتقة. كلتاهما حتميتان بالكامل — لا
نماذج ولا شبكة ولا عشوائية — ومنذ 1.34.0 أصبحت المطابقة الوجدانية
**واعية بالسوابق**: الأشكال الملصوقة (`النجاح`، `وفرحان`، `بالخوف`،
`والقلق`) تطابق جذوعها المعجمية المجردة فلا يعود النثر الحقيقي
«محايداً» زوراً.

```python
from aranorm import readability, emotions

r = readability("الجو جميل اليوم. ذهبت إلى الحديقة. رأيت أطفالاً يلعبون.")
print(r.readability_label, r.score, r.avg_sentence_length)
e = emotions("أشعر بالخوف من المستقبل والقلق يملأ قلبي")
print(e.dominant_emotion, e.confidence, e.matched_words["fear"])
print(readability("").score, readability("").readability_label, emotions("").dominant_emotion)
```

المخرج المنفَّذ:

```text
easy 70.23 3.0
fear 1.0 ['بالخوف', 'والقلق']
0.0 unknown neutral
```

| الرمز | النوع | العقد |
|---|---|---|
| `readability(text, *, max_easy_sentence, max_easy_word)` | دالة | تقييم سهولة القراءة بنداء واحد. تعيد `ReadabilityResult` بـ`score` في 0–100 و`readability_label` وسجل المقاييس الكامل وتفصيل `detail` لكل مكوّن (مع `to_dict()`/`to_json()`). العتبات يجب أن تكون `>= 1` وإلا `ConfigurationError`؛ والمدخل غير `str` يرفع `InvalidTextError`؛ والنص الفارغ صالح → درجة `0.0` وصفاً `unknown` |
| `emotions(text)` | دالة | تصنيف وجداني بنداء واحد على أوعية بلوتشيك الثمانية (`joy`، `sadness`، `anger`، `fear`، `surprise`، `disgust`، `trust`، `hope`) أو `neutral`. تعيد `EmotionAnalysisResult` بـ`counts` (`EmotionCounts` + `total()`) وأدلة `matched_words` و`confidence` مشتقة (مع `to_dict()`/`to_json()` بمفاتيح مطابقة لـCLI). المطابقة واعية بالسوابق منذ 1.34.0؛ وغير `str` يرفع `InvalidTextError`؛ والنص الفارغ صالح → `neutral` 0.0 |
| `ReadabilityResult` | فئة بيانات | سجل مجمد: ‏`text_preview`، ‏`score`، ‏`readability_label`، مقاييس الجمل والكلمات (`sentence_count`، `word_count`، `unique_words`، `avg_sentence_length`، `max_sentence_length`، `sentence_length_variance`، `avg_word_length`، `long_word_ratio`، `type_token_ratio`، `hapax_ratio`، `diacritic_ratio`)، ‏`complexity_marker_count`، ‏`connector_count`، ‏`detail` |
| `EmotionAnalysisResult` / `EmotionCounts` | فئة بيانات | ‏`EmotionAnalysisResult`: ‏`text`، ‏`dominant_emotion`، ‏`counts`، ‏`matched_words`، وخاصية `confidence`. ‏`EmotionCounts`: عدد صحيح لكل وعاء إضافة إلى `total()` |
| أمرا CLI ‏`aranorm readability` / `aranorm emotions` | أمران | ‏`readability`: منذ 1.34.0 ‏`[text?] [-f FILE] [--json]` (نص → ملف → stdin؛ يمضي عبر سطح النداء الواحد)؛ و`emotions`: ‏`[text?] [-f FILE] [--json]`؛ و`--json` بمفاتيح مطابقة تماماً لحمولات بايثون |

الدليل الكامل: [assessment.md](assessment.md).

---

## التلاعب اللفظي من نداء واحد

منذ 1.35.0 أصبح للسؤال *هل هذا النص يلعب بالكلمات؟* — جناساً وسجعاً
وتوريةً — جواب بنداء واحد: `wordplay(text)` تعيد السجل المجمّد
`WordplayResult` من محرك `WordPlayAnalyzer` — صفاً `label`
(`playful`/`moderate`/`literal`)، و`paronomasia_pairs` (تام + ناقص)،
و`tamm_pairs`، و`saj_lines`، و`pun_words`، و`wordplay_density` لكل 100
كلمة، و`word_count`، و`mentions` بإزاحات `start`/`end` دقيقة داخل النص
الأصلي. حتمية بالكامل — لا نماذج ولا شبكة ولا عشوائية — والمدخل الفارغ
حكم `literal` صالح بكثافة `0.0`. تنفيذ واحد وثلاث بوابات:
`wordplay()` (المستوى العلوي)، و`analyze_wordplay()` (لقطة أحادية)،
و`aranorm wordplay` (سطر الأوامر) تتشارك المحرك نفسه بصفر انحراف.

```python
from aranorm import wordplay

r = wordplay("العلم يبني صاحبه، والعمل يرفع صاحبه")
print(r.label, r.paronomasia_pairs, r.wordplay_density)
s = wordplay("مرّت السنون ورد. ثم جاءت الأخبار وسرد. ولم يبقَ إلا الفرد.")
print(s.label, s.saj_lines)
print(wordplay("").label, wordplay("").wordplay_density)
```

المخرج المنفَّذ:

```text
moderate [('العلم', 'والعمل')] 16.666666666666664
playful 3
literal 0.0
```

| الرمز | النوع | العقد |
|---|---|---|
| `wordplay(text)` | دالة | كشف التلاعب اللفظي بنداء واحد (جناس وسجع وتورية). تعيد `WordplayResult` بـ`label` و`paronomasia_pairs` و`tamm_pairs` و`saj_lines` و`pun_words` و`wordplay_density` لكل 100 كلمة و`word_count` و`mentions` بإزاحات دقيقة (مع `to_dict()`/`to_json()` بمفاتيح مطابقة لـJSON في CLI). غير `str` يرفع `InvalidTextError`؛ والنص الفارغ صالح → `literal` بكثافة `0.0` |
| `WordplayResult` / `WordplayMention` | فئة بيانات | سجلات مجمّدة: ‏`WordplayResult` تحمل المجاميع و`mentions`؛ و`WordplayMention` تحمل `text` و`kind` (`paronomasia`/`jinās_tām`/`saj`/`pun`) و`pair` و`start` و`end` |
| أمر CLI ‏`aranorm wordplay` | أمر | ‏`[text?] [-f FILE] [--json]` (نص → ملف → stdin؛ ومنذ 1.35.0 يمضي عبر سطح النداء الواحد)؛ و`--json` بمفاتيح مطابقة تماماً لحمولة بايثون |

الدليل الكامل: [wordplay.md](wordplay.md).

---

## الفهم من نداء واحد

منذ 1.36.0 أصبح سؤالا الفهم الأشهر — «مَن/أين/متى/كم؟» و«في ماذا هذا
النص؟» — جواباً بنداء واحد لكل منهما. تشغّل `entities(text)` محرك
`EntityAnalyzer` وتعيد `EntityAnalysisResult` بستة صفوف (`person`،
`location`، `organization`، `money`، `date`، `phone` — المجموعة العامة
`ENTITY_TYPES`) كسجلات `EntitySpan` قابلة للعنونة بالإزاحات مع عدّادات
لكل صف و`coverage_ratio`؛ وتشغّل `topics(text)` محرك `TopicClassifier`
وتعيد `TopicClassificationResult` بـ`primary_topic` على 13 عنواناً
مُقيَّماً في `ALL_TOPICS` مع `confidence` مطبّعة (فجوة أعلى نتيجتين)
وسلاسل أدلة `TopicScore` لكل موضوع و`top_topics`. حتمي بالكامل — لا
نماذج ولا شبكة ولا عشوائية — والمدخل الفارغ حكم صالح (صفر كيانات /
`general`). تنفيذ واحد، ثلاث بوابات: `entities()` / `topics()`
(المستوى العلوي)، و`analyze_entities()` / `analyze_topics()` (لقطتان
أحاديتان)، و`aranorm entities` / `aranorm topics` (سطر الأوامر)
تتشارك المحركين نفسهما بصفر انحراف.

```python
from aranorm import entities, topics

r = entities("زار الرئيس القاهرة صباح اليوم والتقى وزير الخارجية "
             "لبحث استثمارات تتجاوز مليون دولار في مشروع شركة البترول")
print(r.location_count, r.entities[0].text, r.entities[0].confidence)
p = entities("أتصل بالدكتور أحمد محمود على الرقم ٠٩٦٦٥٠١٢٣٤٥٦٧ أو عبر البريد")
print(p.person_count, p.phone_count, p.entities[0].text)
t = topics("فاز المنتخب بالمباراة النهائية بعد هدف رائع في الدقيقة الأخيرة")
print(t.primary_topic, t.confidence, t.scores[0].matched_terms)
print(entities("").entity_count, topics("").primary_topic)
```

المخرَج المنفَّذ:

```text
1 القاهرة 0.8
1 1 أحمد محمود
sport 1.0 ['المنتخب']
0 general
```

| الرمز | النوع | العقد |
|---|---|---|
| `entities(text, *, detect_types=None, name_threshold=1, location_override=None, organization_override=None)` | دالة | كشف كيانات عربي أحادي على ستة صفوف. تعيد `EntityAnalysisResult` بسجلات `EntitySpan` قابلة للعنونة بالإزاحات (`text` و`start` و`end` و`entity_type` و`confidence`) وعروض `by_type` مجمّعة وعدّادات لكل صف و`coverage_ratio` (مع `to_dict()`/`to_json()` بمفاتيح مطابقة لـJSON في CLI). غير `str` يرفع `InvalidTextError`؛ و`detect_types` مجهول يرفع `ConfigurationError`؛ والنص الفارغ صالح → صفر كيانات |
| `topics(text, *, topics=None, min_word_length=3)` | دالة | تصنيف موضوعي معجمي أحادي على `ALL_TOPICS` (13 عنواناً مُقيَّماً؛ و`general` حكم احتياطي). تعيد `TopicClassificationResult` بـ`primary_topic` و`primary_score` و`confidence` مطبّعة (فجوة أعلى نتيجتين) وسجلات `TopicScore` لكل موضوع بسلاسل أدلة `matched_terms` و`top_topics` وعدّادات كلمات (مع `to_dict()`/`to_json()`). غير `str` يرفع `InvalidTextError`؛ وموضوع مجهول أو `min_word_length < 2` يرفع `ConfigurationError`؛ والنص الفارغ صالح → `general` بثقة `0.0` |
| `ENTITY_TYPES` / `ALL_TOPICS` | ثابتان | عالَما العناوين العامان: صفوف الكيانات الستة وعناوين الموضوعات المُقيَّمة الثلاثة عشر |
| `EntityAnalysisResult` / `EntitySpan` / `TopicClassificationResult` / `TopicScore` | فئات بيانات | سجلات النتائج؛ `EntitySpan` هو الكيان القابل للعنونة بالإزاحات، و`TopicScore` هو الدليل لكل موضوع |
| أمرا CLI ‏`aranorm entities` / `aranorm topics` | أمران | ‏`[text?] [-f FILE] [--json]` (نص → ملف → stdin؛ ومنذ 1.36.0 يمضيان عبر سطح النداء الواحد)؛ و`--json` بمفاتيح مطابقة تماماً لحمولتي بايثون |

الدليل الكامل: [understanding.md](understanding.md).

---

## الأسلوب من نداء واحد

منذ 1.37.0 — تحليل سجل الكتابة العربية (الأسلوب) بنداء واحد عبر ثلاث
عائلات إشارة: علامات الفصحى الرسمية، والعلامات العامية اللهجية، والإشارات
الرقمية/الدردشة، ممزوجة في مؤشر واحد في `[-1, 1]`.

| الرمز | النوع | العقد |
|---|---|---|
| `style(text)` | دالة | تسجيل السجل بنداء واحد. تعيد `StyleAnalysisResult` بـ`label` (`formal`/`semi_formal`/`informal`/`mixed`/`digital`) و`style_index` في `[-1, 1]` (`0.45*فصحى − 0.40*عامية − 0.35*رقمي`) و`signals` (`StyleSignals`: شدات فصحى/عامية/رقمي منمّطة) و`formal_words` و`colloquial_words` و`elongations` (`emoji:N`/`elongation:N`/`slang:N`) و`emoji_count` (مع `to_dict()`/`to_json()` بمفاتيح مطابقة لمخرج JSON في سطر الأوامر). غير `str` يرفع `InvalidTextError`؛ والنص الفارغ صالح → مؤشر `0.0` بصف المنطقة المحايدة `digital` |
| `StyleAnalysisResult` / `StyleSignals` | فئتا بيانات | سجلا النتائج المجمدان؛ `StyleSignals` تحمل الشدات الثلاث مع مساعد `to_dict()` |
| أمر CLI ‏`aranorm style` | أمر | ‏`[text?] [-f FILE] [--json]` (نص → ملف → stdin؛ ومنذ 1.37.0 يمضي عبر سطح النداء الواحد)؛ و`--json` بمفاتيح مطابقة تماماً للحمولة البايثونية |

الدليل الكامل: [style.md](style.md).

---

## البلاغة من نداء واحد

منذ 1.38.0 — بلاغة العربية بنداء واحد عبر محركين: كشف الصور البلاغية
(`FigurateAnalyzer` — تشبيه/طباق/ترادف/تكرير) وتقييم الإيقاع
(`RhythmAnalyzer` — أزواج السجع والتوازن وكثافة التكرار ونسبة الأسطر).

| الرمز | النوع | العقد |
|---|---|---|
| `figurate(text)` | دالة | كشف الصور البلاغية بنداء واحد. تعيد `FigurativeResult` بـ`label` (`rich`/`moderate`/`plain`) و`figure_index` في `[0, 1]` و`figures` و`occurrences` معنونة بالإزاحات (`FigureOccurrence`: `figure` و`words` و`start` و`end`) وعدّادات لكل صورة (`simile_count` و`tibaq_count` و`taraduf_count` و`takrir_count`) و`takrir_words` و`word_count` (مع `to_dict()`/`to_json()` بمفاتيح مطابقة لمخرج JSON في سطر الأوامر). غير `str` يرفع `InvalidTextError`؛ والنص الفارغ صالح → مؤشر `0.0` بصف `plain` |
| `rhythm(text)` | دالة | تقييم الإيقاع بنداء واحد. تعيد `RhythmResult` بـ`label` (`rhythmic`/`semi_rhythmic`/`flat`) و`rhythm_index` في `[0, 1]` و`saj_signals` و`saj_pairs` معنونة بالإزاحات (`SajPair`: `clause_a` و`clause_b` و`shared_stem` و`start` و`end`) و`parallel_balance` و`repetition_density` و`poetic_line_ratio` و`sentence_count` و`word_count` (مع `to_dict()`/`to_json()`). غير `str` يرفع `InvalidTextError`؛ والنص الفارغ صالح → مؤشر `0.0` بصف `flat` |
| `FigurativeResult` / `FigureOccurrence` / `RhythmResult` / `SajPair` | فئات بيانات | سجلات النتائج المجمدة |
| أمرا CLI ‏`aranorm figurate` / `aranorm rhythm` | أمران | ‏`[text?] [-f FILE] [--json]` (نص → ملف → stdin؛ ومنذ 1.38.0 يمضيان عبر سطحَي النداء الواحد)؛ و`--json` بمفاتيح مطابقة تماماً للحمولتين البايثونيتين |

إصلاح دقة 1.38.0: كانت إزاحة `end` لحالة `tashbih` ثابتة عند «نهاية الجسر
+ 80» وقد تتجاوز طول المدخل؛ صارت الآن تشير إلى نهاية العبارة المحتواية
المكتشَفة فعلاً.

الدليل الكامل: [rhetoric.md](rhetoric.md).

---

## الملمس المعجمي من نداء واحد

منذ 1.39.0 — قياس الملمس المعجمي بنداء واحد عبر أربعة محركات: كشف
المفردات الأجنبية (`LoanwordAnalyzer` — المعاجم المعرَّبة والمقاطع
اللاتينية) واشتقاق الجذور الثلاثية (`RootDensityAnalyzer`) وضوضاء الحشو
والتكرار (`FillerAnalyzer`) والتعقيد المورفولوجي (`ComplexityAnalyzer`).

| الرمز | النوع | العقد |
|---|---|---|
| `loans(text)` | دالة | كشف المعاجم والكلمات الأجنبية بنداء واحد. تعيد `LoanwordResult` بـ`label` (`pure_arabic`/`loanwords`/`mixed`) و`loanword_count`/`loanword_ratio` و`latin_count`/`latin_ratio` و`foreign_density` و`spans` معنونة بالإزاحات (`LoanwordSpan`: `text` و`category` و`start` و`end`) و`samples` و`word_count` (مع `to_dict()`/`to_json()` بمفاتيح مطابقة لمخرج JSON في سطر الأوامر). غير `str` يرفع `InvalidTextError`؛ والنص الفارغ صالح → `pure_arabic` بكثافة صفرية |
| `roots(text)` | دالة | بروفايل الاشتقاق الجذري بنداء واحد. تعيد `RootDensityResult` بـ`label` (`root_rich`/`balanced`/`sparse`) و`root_count` و`unique_roots` و`hapax_ratio` و`top_root` (`{"root": ..., "frequency": ...}` أو `None`) و`diversity_index` في `[0, 1]` (مع `to_dict()`/`to_json()`). غير `str` يرفع `InvalidTextError`؛ والنص الفارغ صالح → `sparse` |
| `fillers(text)` | دالة | كشف ضوضاء الحشو والتكرار بنداء واحد. تعيد `FillerResult` بـ`label` (`clean`/`repetitive`/`filler_heavy`) و`filler_spans` معنونة بالإزاحات (`FillerSpan`: `text` و`start` و`end`) و`repetition_spans` (`RepetitionSpan`: `word` و`first_start` و`second_start` و`second_end`) و`filler_count` و`repetition_count` و`filler_density` و`repetition_density` و`word_count` (مع `to_dict()`/`to_json()`). غير `str` يرفع `InvalidTextError`؛ والنص الفارغ صالح → `clean` |
| `complexity(text)` | دالة | بروفايل التعقيد المورفولوجي بنداء واحد. تعيد `ComplexityResult` بـ`label` (`simple`/`moderate`/`complex`) و`avg_word_length` و`max_word_length` و`fused_ratio` و`length_distribution` (مفاتيح رقمية على السجل ونصية في `to_dict()`) و`word_count` (مع `to_dict()`/`to_json()`). غير `str` يرفع `InvalidTextError`؛ والنص الفارغ صالح → `simple` |
| `LoanwordResult` / `LoanwordSpan` / `RootDensityResult` / `FillerResult` / `FillerSpan` / `RepetitionSpan` / `ComplexityResult` | فئات بيانات | سجلات النتائج المجمدة |
| أوامر CLI ‏`aranorm loans` / `aranorm roots` / `aranorm fillers` / `aranorm complexity` | أربعة أوامر | ‏`[text?] [-f FILE] [--json]` (نص → ملف → stdin؛ ومنذ 1.39.0 تمضي عبر أسطح النداء الواحد)؛ و`--json` بمفاتيح مطابقة تماماً للحمولات البايثونية |

إصلاحا دقة 1.39.0: (أ) كان محرك الحشو يبحث في نسخة منزوعة التشكيل من المدخل
ويطبق الإزاحات المنزوعة على الأصل، فأي تشكيل قبل العبارة يفسد كل ما بعدها —
المطابقة الآن تعيد الضربات المطبَّعة إلى إحداثيات المصدر والأطول يفوز في
الموقع (والحقيقة أن فوق والحقيقة المحتاة)؛ و(ب) نازع بادئات المعاجم يزيل
الآن أل التعريف `ال` (وحرف عطف ملصوقاً فوقها) قبل البحث القاموسي، فتُكشف
`التليفون` / `التلفزيون` / `والراديو`.

الدليل الكامل: [lexis.md](lexis.md).

---

## التحليل الخطابي من نداء واحد

منذ 1.40.0. تحليل خطابي باستدعاء واحد عبر أربعة محركات: رسم الإحالات
(`AnaphoraAnalyzer` — الضمائر المتصلة والمنفصلة وأسماء الإشارة والروابط)،
الترابط عبر الجمل (`CoherenceAnalyzer` — أربعة محاور موزونة)، كشف الأسئلة
البلاغية (`RhetoricalQuestionAnalyzer`) وبيئات الاقتباس
(`QuotationAnalyzer`).

| الرمز | النوع | العقد |
|---|---|---|
| `anaphora(text)` | دالة | رسم الإحالات باستدعاء واحد. تُعيد `AnaphoraResult` مع `label` (`tightly-cohesive`/`moderate`/`loose`)، وقوائم إحالات قابلة للعنونة بالإزاحة `attached_pronouns`/`independent_pronouns`/`demonstratives`/`relative_references` (`AnaphoraMention`: `text`، `mention_type`، `start`، `end`)، و`lexical_rementions`، و`reference_density` (إحالات لكل 100 كلمة)، و`cohesion_score` في `[0, 1]`، و`word_count`، و`sentence_count` (مع `to_dict()`/`to_json()` المطابقة لمفاتيح JSON في سطر الأوامر). الدخل غير `str` يرفع `InvalidTextError`؛ النص الفارغ صالح → `loose` |
| `coherence(text)` | دالة | ترابط الجمل باستدعاء واحد. تُعيد `CoherenceScore` مع `score` (موزون 0.0-1.0)، و`label` (`strong`/`moderate`/`weak`/`fragmented`)، و`sentence_count`، و`content_word_count`، و`connective_count`، و`breakdown` (`CoherenceBreakdown`: `axis`/`value`/`weight`/`contribution` عبر `lexical_repeat` و`connectors` و`sentence_balance` و`topic_consistency`) والمحاور المسطحة `axes` (مع `to_dict()`/`to_json()` المطابقة لمفاتيح JSON في سطر الأوامر). الدخل غير `str` يرفع `InvalidTextError`؛ النص الفارغ صالح → `fragmented` بنقاط 0.0 |
| `rquestions(text)` | دالة | كشف الأسئلة البلاغية والمباشرة باستدعاء واحد. تُعيد `RhetoricalQuestionsResult` مع `label` (`interrogative-rich`/`moderate`/`plain`)، وأسئلة قابلة للعنونة بالإزاحة `questions` (`RhetoricalQuestion`: `text`، و`question_type` `inversion`/`direct`/`marker`، و`start`، و`end`)، و`inversion_questions`، و`direct_questions`، و`rhetorical_markers` و`question_density` (لكل 100 كلمة). منذ 1.40.0 أي كلمة تالية تؤكد رأسي الاستفهام الثنائيين `ألم`/`ألا` (ألم تروا، ألا ترى)؛ وتبقى `أما` بتأكيد الفعل الصارم (مع `to_dict()`/`to_json()` المطابقة لمفاتيح JSON في سطر الأوامر). الدخل غير `str` يرفع `InvalidTextError`؛ النص الفارغ صالح → `plain` |
| `quotation(text)` | دالة | بيئات الاقتباس باستدعاء واحد. تُعيد `QuotationResult` مع `label` (`quoted`/`partially_quoted`/`plain`)، وسلاسل قابلة للعنونة بالإزاحة `spans` (`QuotationSpan`: `text`، `category`، `start`، `end`)، و`quotation_types` (صنف → عدد)، و`quotation_ratio`، و`partial_count` (البيئات غير المغلقة) و`word_count` (مع `to_dict()`/`to_json()` المطابقة لمفاتيح JSON في سطر الأوامر). الدخل غير `str` يرفع `InvalidTextError`؛ النص الفارغ صالح → `plain` |
| `AnaphoraResult` / `AnaphoraMention` / `CoherenceScore` / `CoherenceBreakdown` / `RhetoricalQuestionsResult` / `RhetoricalQuestion` / `QuotationResult` / `QuotationSpan` | فئة بيانات | سجلات نتائج ثابتة |
| أمر السطر `aranorm anaphora` / `aranorm coherence` / `aranorm rquestions` / `aranorm quotation` | أوامر | `[text?] [-f FILE] [--json]` (نص → ملف → stdin؛ منذ 1.40.0 تمر عبر الأسطح ذات النداء الواحد)؛ مفاتيح `--json` مطابقة تماماً لحمولات بايثون |

إصلاح استرجاع في 1.40.0: كان محرك الأسئلة البلاغية يؤكد رأسي
الاستفهام الثنائيين `ألم` / `ألا` فقط إذا تبعها فعل من عائلة كان
(`ألم يكن`...)، فتسربت بصمت أشهر صيغ الاستفهام البلاغي الكلاسيكية —
`ألم تروا` و`ألم نشرح` و`ألا ترى`. الآن أي كلمة تالية تؤكد `ألم` /
`ألا`، بينما تحتفظ `أما` بتأكيد الفعل الصارم لأنها تتضاعف كأداة تأكيد
(`أما أنت` ليست سؤالاً). كما أصبحت الصيغة المشددة `كنّ` تُطابق بصورتها
المنقّاة `كن` — التنقيح يجري قبل المقارنة، فالمدخل الحرفي القديم لم
يكن قادراً على المطابقة أبداً.

الدليل الكامل: [discourse.md](discourse.md).

---

## الإشارات الملموسة من نداء واحد

منذ 1.41.0. سحب الإشارات الملموسة باستدعاء واحد عبر أربعة محركات: التواريخ
التقويمية (`DateAnalyzer` — هجري/ميلادي/رقمي مع تحويل جدولي حتمي)،
التعبيرات العددية (`NumericAnalyzer` — سبع فئات)، تعدين الضمائر المتصلة
على مستوى النص الكامل (محرك الزوائد، بنظرة جديدة للنص الكامل) والتقرير
الإملائي المُصحَّح (`SpellingAnalyzer`).

| الرمز | النوع | العقد |
|---|---|---|
| `dates(text)` | دالة | سحب التواريخ التقويمية باستدعاء واحد. تُعيد `DateResult` مع `dates` قابلة للعنونة بالإزاحة (`DateSpan`: `raw`، `kind` `hijri`/`gregorian`/`numeric`، `day`/`month`/`year`، `month_name`، `gregorian_iso`، `hijri_iso`، `note`، `start`، `end`)، و`date_count`، و`hijri_count`، و`gregorian_count`، و`numeric_count`، و`calendars`، و`years`، و`iso_dates`، و`word_count` (مع `to_dict()`/`to_json()`). التحويل هجري↔ميلادي يستخدم التقويم الهجري المدني الجدولي الحتمي (خوارزمية الكويتي) بتحفظ ±1 يوم في حقل الملاحظة؛ النطاقات 1300–1500هـ / 1900–2100م. الدخل غير `str` يرفع `InvalidTextError`؛ النص الفارغ صالح → لا تواريخ |
| `numbers(text)` | دالة | سحب التعبيرات العددية باستدعاء واحد. تُعيد `NumericResult` مع `spans` قابلة للعنونة بالإزاحة (`NumericSpan`: `text`، `category` `western_digits`/`arabic_indic_digits`/`written_numbers`/`percentage`/`currency`/`time_expression`/`ordinal`، `start`، `end`)، وعدّ كل فئة، و`digit_system_mix` (غربي + هندي بالتزامن)، و`numeric_density`، و`word_count` (مع `to_dict()`/`to_json()`). الدخل غير `str` يرفع `InvalidTextError`؛ النص الفارغ صالح → لا نشاط |
| `pronouns(text)` | دالة | تعدين الضمائر المتصلة على مستوى النص الكامل باستدعاء واحد (1.41.0). تُقطِّع النص وتفكك كل كلمة عربية بمحرك الزوائد؛ تُعيد `PronounTextResult` مع `attached_pronouns` قابلة للعنونة بالإزاحة (`PronounMention`: `text`، `pronoun`، `role`، `stem`، `prefixes`، `suffixes`، `start`، `end`)، و`tokens` لكل كلمة (`PronounAnalysisResult` بمقاطع `CliticSegment`)، و`token_count`، و`pronoun_count`، و`pronoun_ratio` (0.0-1.0)، و`by_role` و`label` (`pronoun-rich` ≥ 0.15 / `moderate` ≥ 0.05 / `sparse`). منذ 1.41.0 الكلمات المشكولة بالكامل تفكك كالنص العادي (الفحص العربي يجري على الصورة المنقّاة من التشكيل). الدخل غير `str` يرفع `InvalidTextError`؛ النص الفارغ صالح → `sparse` |
| `spelling(text)` | دالة | التقرير الإملائي باستدعاء واحد. تُعيد `SpellingReport` مع `original_text`، و`corrected_text`، و`total_words`، و`spelling_issues_found`، و`unique_issues`، و`correct_ratio` (0.0-1.0)، و`corrections` (`SpellingCorrection`: `word`، `replacement`، `count`، `category` `hamza`/`waw`/`alef`/`typo`، `suggestions`)، و`category_distribution` و`confidence`. الدخل غير `str` يرفع `InvalidTextError`؛ النص الفارغ صالح → لا مشاكل |
| `DateResult` / `DateSpan` / `NumericResult` / `NumericSpan` / `PronounTextResult` / `PronounMention` / `PronounAnalysisResult` / `CliticSegment` / `SpellingReport` / `SpellingCorrection` | فئة بيانات | سجلات نتائج ثابتة (`PronounTextResult` يحمل النص المصدر في `text`) |
| أمر السطر `aranorm dates` / `aranorm numbers` / `aranorm spelling` | أوامر | `[text?] [-f FILE] [--json]` (نص → ملف → stdin؛ منذ 1.41.0 تمر عبر الأسطح ذات النداء الواحد)؛ مفاتيح `--json` مطابقة تماماً لحمولات بايثون |
| أمر السطر `aranorm pronouns` | أمر | `[token?] [-f FILE] [--json]` — كلمة واحدة لكل سطر (نظرة التفكيك لكل كلمة على نفس المحرك المُصلَح)؛ سطح النداء الواحد `pronouns()` هو المقابل للنص الكامل |

إصلاح استرجاع في 1.41.0: كان مفكك الزوائد يفحص فئة الحروف العربية على
الكلمة الخام، فأي كلمة مشكولة بالكامل (`كتابُهم`، `صفحاتِه`) كانت تُخفق
في النمط `^[\u0621-\u064A...]+$` وتُعامَل بصمت كنص غير عربي — فتنتج صفر
تفكيك للنص المشكول. الآن الفحص يجري على الصورة المنقّاة من التشكيل، وهي
الصورة نفسها التي يعمل عليها التفكيك.

الدليل الكامل: [signals.md](signals.md).

---

## مقاييس النص من نداء واحد

منذ 1.42.0. توصيف كمي باستدعاء واحد عبر أربعة محركات: الموصّف المركّب
بالمحاور الـ22 (`AnalysisProfiler`)، ودرجة الجودة الموزونة
(`QualityScoreAnalyzer`)، ومحلّل تكرار المعجم وتنوّعه
(`WordFrequencyProfiler`)، وكاشف التعابير الاصطلاحية (`IdiomAnalyzer`).

| الرمز | النوع | العقد |
|---|---|---|
| `profile(text)` | دالة | توصيف مركّب بـ22 محوراً باستدعاء واحد. تُعيد `ProfilerResult` مع `text`، و`axes` (قاموس بـ22 حمولة قاموسية بسيطة — sentiment وcoherence وquality وstyle وrhythm وfigurate وquotation وloanwords وroot_density وcontrast وfillers وcomplexity وrquestions وanaphora وwordplay والمحاور العددية — كلٌّ بـ`label` ومقاييسه الكاملة)، و`insights` (قائمة من `ProfilerInsight(rule, message)` بإحالات متعددة الإشارات). تفوّض إلى `AnalysisProfiler().profile(text)`؛ ويحتفظ خيار CLI ‏`textprofile --axes` بمسار المحرك الجزئي. تحمل `to_dict()`/`to_json()`. الدخل غير `str` يرفع `InvalidTextError`؛ النص الفارغ صالح → 22 محوراً فارغاً |
| `quality(text)` | دالة | درجة مركّبة موزونة باستدعاء واحد. تُعيد `TextQualityScore` مع `score` (0-100)، و`label` (`excellent` ≥ 90 / `good` ≥ 75 / `fair` ≥ 55 / `poor`)، و`components` (ثمانية سجلات `ComponentScore` موزونة: `name` و`score` و`weight` و`issues` — مجموع الأوزان 1.0 والمركّب هو مجموعها الموزون)، و`issues`، و`suggestions`، و`analyzed_text_length` مع `to_dict()`/`to_json()`/`summary()`. الدخل غير `str` يرفع `InvalidTextError`؛ النص الفارغ صالح → يُقيَّم كأي نص |
| `wordfreq(text, top_n=10)` | دالة | توصيف التكرار والتنوّع باستدعاء واحد. تُعيد `WordFrequencyResult` مع `original_text`، و`total_tokens`، و`unique_types`، و`frequency_table` (مرتّبة بالرتبة من `FrequencyEntry`: `word` و`count` و`rank` و`relative_frequency` و`first_positions`)، و`type_token_ratio`، و`corrected_ttr`، و`root_ttr`، و`lexical_density`، و`zipf_exponent` (`None` تحت 4 أنواع مرتّبة)، و`top_n`. ‏`top_n` (افتراضه 10، وافتراض CLI ‏10، وافتراض غلاف المحرك 20) يقتصر على الجدول؛ وكل مقاييس الخلاصة تغطي النص كله دائماً. تحمل `to_dict()`/`to_json()`. الدخل غير `str` يرفع `InvalidTextError`؛ النص الفارغ صالح → صفر رموز |
| `idioms(text)` | دالة | كشف العبارات الثابتة باستدعاء واحد (35 تعبيراً مدمجاً بمتغيرات إملائية موسومة بالفئة). تُعيد `IdiomAnalysisResult` مع `original_text`، و`idioms` قابلة للعنونة بالإزاحة (`IdiomSpan`: `text` و`canonical` و`category` و`start` و`end` — ‏`text[span.start:span.end] == span.text`)، و`idiom_count`، و`by_category`، و`unique_idioms` (مرتّبة بأول ظهور منذ إصلاح الحتمية في 1.42.0). تحمل `to_dict()`/`to_json()`. الدخل غير `str` يرفع `InvalidTextError`؛ النص الفارغ صالح → لا تعابير |
| `ProfilerResult` / `ProfilerInsight` / `TextQualityScore` / `ComponentScore` / `WordFrequencyResult` / `FrequencyEntry` / `IdiomAnalysisResult` / `IdiomSpan` | فئة بيانات | سجلات نتائج ثابتة (`ProfilerResult` يحمل النص المصدر في `text`؛ و`IdiomAnalysisResult` في `original_text`) |
| أمر السطر `aranorm textprofile` / `aranorm quality` / `aranorm freqprofile` / `aranorm idioms` | أوامر | `[text?] [-f FILE] [--json]` (نص → ملف → stdin؛ منذ 1.42.0 تمر عبر الأسطح ذات النداء الواحد — بلا انحراف)؛ مفاتيح `--json` مطابقة تماماً لحمولات بايثون؛ ويحتفظ `textprofile --axes a,b` بمسار المحرك الجزئي |

إصلاح حتمية في 1.42.0: كان `IdiomAnalysisResult.unique_idioms` يُبنى من
مجموعة bare يختلف ترتيبها المُملَّح بين العمليات — فتلتقط خطوط JSON
والتوثيق ترتيبات مختلفة للنص نفسه بين التشغيلات. وهو الآن مرتّب بأول
ظهور (`dict.fromkeys`)، ما يعيد عقد الحتمية.

الدليل الكامل: [textmetrics.md](textmetrics.md).

---

## تحليل النص من نداء واحد

منذ 1.43.0. تغطية المحركين المتبقيين بنداء واحد: تقرير الإحصاء التركيبي
الكامل (`TextAnalyzer` — كثافة كلمات الوقف عبر السجل العالمي، وتعدين
الكلمات المحتوية، وجداول التكرار، وإحصاء الجمل، ومثال التعقيد، وتلميح
اللهجة من كلمات الوقف) ومسح أزواج التضاد (`ContrastAnalyzer` — معجم
مُنتقى يتجاوز 100 زوج تضاد مع معالجة السوابق والتعريف).

| الرمز | النوع | العقد |
|---|---|---|
| `textanalysis(text, *, top_n=10)` | دالة | التشريح الإحصائي الكامل بنداء واحد. تُعيد `TextAnalysisResult` مع `original_text`، و`total_tokens` (رموز الفواصل البيضاء)، و`total_words` (الكلمات العربية غير الفارغة فقط — منذ 1.43.0 لم تعد رموز التطويل/الحركات المفردة تُحتسب)، و`total_chars`، و`unique_words`، و`stop_words_count`/`stop_words_ratio` (0.0-1.0)، و`content_words_count`/`content_words_ratio`، و`content_words` حافظة الترتيب، و`stop_words_found`/`stop_words_by_category`، و`word_frequency`/`content_word_frequency`، و`top_content_words` المرتّبة بالرتبة (سقفها `top_n`، الافتراضي 10)، و`avg_word_length`، و`lexical_diversity` (0.0-1.0)، و`stop_word_density` (لكل جملة)، و`estimated_complexity` (`simple`/`moderate`/`complex`)، و`sentence_count`، و`avg_sentence_length`، و`dialect_hint` (`EGY`/`GLF`/`LEV`/`IRQ`/`NOR` أو `None`). تحمل `to_dict()`/`to_json()`. الدخل غير `str` يرفع `InvalidTextError`؛ النص الفارغ صالح → تقرير مُصفَّر |
| `contrast(text)` | دالة | كشف التضاد/الطباق بنداء واحد. تُعيد `ContrastResult` مع `contrast_pairs` قابلة للعنونة بالإزاحة (`ContrastPair`: `member_a` و`member_b` و`second_start`/`second_end` — نطاق العضو الذي يكمل التضاد — و`normalised_key`)، و`contrast_density` (الكلمات الحاملة للتضاد على مجموع الكلمات)، و`unique_pairs`، و`label` (`contrastive` عند الكثافة ≥ 0.05 / `moderate` عند ≥ 0.01 أو وجود أي زوج / `neutral`) والخاصية `contrast_pairs_count`. منذ 1.43.0 لم تعد الأرقام/الحروف اللاتينية الملتصقة بالعضو (`الخير2020`) تكسر المطابقة. تحمل `to_dict()`/`to_json()`. الدخل غير `str` يرفع `InvalidTextError`؛ النص الفارغ صالح → `neutral` بلا أزواج |
| `TextAnalysisResult` / `ContrastResult` / `ContrastPair` | فئة بيانات | سجلات نتائج ثابتة (`TextAnalysisResult` يحمل النص المصدر في `original_text`) |
| أمر السطر `aranorm contrast` | أمر | `[text?] [-f FILE] [--json]` (نص → ملف → stdin؛ منذ 1.43.0 يمر عبر سطح `contrast()` — بلا انحراف)؛ مفاتيح `--json` مطابقة تماماً لحمولات بايثون |

الدليل الكامل: [textanalysis.md](textanalysis.md).

---

## التقرير التركيبي من نداء واحد

منذ 1.44.0. الملخص التركيبي للصورة الكاملة: نداء واحد يُركّب الأسطح
التسعة القائمة (الإحصاء، المشاعر، العواطف، الكيانات، الموضوع، الكلمات
المفتاحية، القراءة، الأسلوب، الملخص) في سجل مجمّد واحد — كل حقل منسوخ
حكماً بحكماً من السطح المقابل، فالتنقيب اللاحق في أي سطح لا يمكن أن
يخالف التقرير الذي أريته بالفعل.

| الرمز | النوع | العقد |
|---|---|---|
| `report(text, *, top_n=5, max_sentences=2)` | دالة | الملخص التركيبي للصورة الكاملة بنداء واحد. يعيد `TextReport` بـ`original_text`، `word_count`، `sentence_count`، `avg_sentence_length`، `lexical_diversity`، `estimated_complexity`، `dialect_hint`، `sentiment_label`/`sentiment_score`، `dominant_emotion`/`emotion_confidence`، `primary_topic`/`topic_confidence`/`top_topics`، `entity_count`/`entities_by_type`، `keywords`/`keyword_count`، `readability_score`/`readability_label`، `style_label`، `summary_text`/`summary_sentence_count` وحقل `overview` المُحسوب (ملخص من سطر واحد). كل حقل يساوي نداء السطح المقابل (لا انحراف بالبناء). غير-`str` يرفع `InvalidTextError`؛ و`top_n`/`max_sentences` الأصغر من 1 ترفع `ConfigurationError`؛ والنص الفارغ صالح، فيعود كل حكم جزئي إلى عقده الفارغ الموثَّق |
| `TextReport` | فئة بيانات | سجل تركيبي مجمّد مع `to_dict()`/`to_json()` (كلاهما يتضمن `overview`) |
| أمر `aranorm report` | أمر | `[text?] [-f FILE] [--top-n N] [--max-sentences N] [--json]` (النص → الملف → stdin؛ منذ 1.44.0 يمر عبر سطح `report()` — لا انحراف)؛ ومفاتيح `--json` تطابق الحشوة البرمجية بالضبط |

الدليل الكامل: [reporting.md](reporting.md).

---

## التقسيم من نداء واحد

منذ 1.45.0. سطح التقسيم للنماذج وخطوط RAG: نداء واحد يقسم الوثيقة
العربية الطويلة إلى قطع واعية بحدود الجمل بميزانية رموز لكل قطعة مع
تداخل انزلاقي اختياري — المحرك نفسه الذي يوفره صندوق أدوات utils منذ
زمن، الآن بعقد الإزاحات المصدرية الدقيقة.

| الرمز | النوع | العقد |
|---|---|---|
| `chunk(text, *, max_tokens=512, overlap_tokens=0, respect_sentences=True)` | دالة | التقسيم بنداء واحد. يعيد `List[TextChunk]`؛ وكل قطعة تحقق `text[c.char_start:c.char_end] == c.text` (إزاحات مصدرية دقيقة — إصلاح المحرك في 1.45.0). غير-`str` يرفع `InvalidTextError`؛ و`max_tokens < 1` أو `overlap_tokens` خارج `[0, max_tokens)` ترفع `ValueError`؛ والنص الفارغ أو المسافات فقط صالح ويعيد `[]` |
| `TextChunk` | فئة بيانات | قطعة واحدة: `text`، `index`، `char_start`، `char_end`، `token_count`، `is_last`؛ وتحمل `to_dict()`/`to_json()` مطابقة لمفاتيح JSON في سطر الأوامر |
| `chunk_text(text, max_tokens=512, overlap_tokens=0)` | دالة | غلاف الراحة للسلاسل فقط حول `TextChunker` |
| `TextChunker` | صنف | المحرك الأساسي: `chunk(text)` و`chunk_iter(text)` و`chunk_texts([...])` |
| أمر `aranorm chunk` | أمر | `[text?] [-f FILE] [--max-tokens N] [--overlap-tokens N] [--no-sentences] [--json]` (النص → الملف → stdin؛ منذ 1.45.0 يمر عبر سطح `chunk()` — لا انحراف)؛ و`--json` تُصدر قائمة حشوات `to_dict()` بالضبط |

الدليل الكامل: [chunking.md](chunking.md).

---

## أدوات المجموعات النصية من نداء واحد

منذ 1.46.0. السطح على مستوى المجموعة: سبع دوال فوق المحركات التي
توفرها دائماً الحزمة الفرعية `analysis` (`CorpusAnalyzer`،
`CorpusStopWordsBuilder`، `TextDiffReport`، `TextSimilarityMatrix`) —
تنفيذ واحد وكل نقاط الدخول دون انحراف. وكسبت `CorpusAnalysisResult`
و`DocumentStats` و`CorpusStopWordsResult` في 1.46.0
`to_dict()`/`to_json()` بحقول مجموعات مرتبة؛ وأُصلح فكّ ترميز أزواج
`overlap_analysis` (الزوجان المبلّغان يطابقان دائماً مفاتيح `"i,j"` في
المصفوفة — قبل 1.46.0 كانت مجموعة من 3+ مستندات قد تبلّغ عن مستند
مقارَن بنفسه، مثل `(1, 1)` بدل `(1, 2)`).

| الرمز | النوع | العقد |
|---|---|---|
| `corpus(texts, top_n=20)` | دالة | إحصاءات الوقف/المحتوى على مستوى المجموعة بنداء واحد. يعيد `CorpusAnalysisResult` (الإجماليات وجداول التكرار وتفصيل `DocumentStats` لكل مستند ومقاييس التنوع). المستندات الفارغة تُتخطى؛ والمدخل الفارغ يعيد نتيجة صفرية المستندات؛ والأعضاء غير النصية أو تمرير `str` وحيد يرفعان `InvalidTextError` |
| `overlap(texts)` | دالة | التداخل الثنائي بجاكارد + تميّز كل مستند. يعيد `OverlapAnalysisResult` بمصفوفة `overlap_matrix` بمفاتيح `"i,j"` و`most_similar_pair`/`least_similar_pair` مضمونَي المطابقة للمفاتيح و`average_similarity` و`distinctiveness` |
| `corpus_compare(corpus_a, corpus_b, top_n=20)` | دالة | مقارنة ملفّي وقف لمجمعين؛ يعيد عقد قاموس المحرك دون تغيير (`corpus_a`، `corpus_b`، `shared_stop_words`، `unique_to_a`، `unique_to_b`، `jaccard_similarity`) |
| `corpus_stopwords(texts, *, min_doc_frequency=2, max_doc_frequency_ratio=0.85, min_word_length=2, top_n=100, exclude_known_stop_words=False)` | دالة | استخراج مرشّحي كلمات وقف للمجال مرتّبة بتواتر المستندات موَطَّناً بالقيمة المحتوى العكسية. يعيد `CorpusStopWordsResult`؛ و`to_dict()`/`to_json()` تصدران الـfrozenset قائمة مرتبة |
| `diff(source, target)` | دالة | فرق على مستوى الرموز: عمليات equal/insert/delete/replace مرتبة و`similarity_ratio` وأعداد مدرَج/محذوف/مستبدل/ثابت؛ و`TextDiffResult` بـ`is_identical` و`to_dict()`/`to_json()`. غير-`str` يرفع `InvalidTextError` |
| `diff_from_normalization(source, result)` | دالة | فرق مقابل `NormalizationResult` (يستخرج `normalized_text`)؛ ويرفض غير-`NormalizationResult` بـ`InvalidTextError` |
| `matrix(texts, score_key="overall_similarity")` | دالة | تشابه ثنائي كامل عبر مجموعة. يعيد `SimilarityMatrixResult` بالمصفوفة المتماثلة و`closest` المرتّبة و`duplicate_pairs` و`find_closest_pairs(threshold, top_n)`؛ و`score_key` غير صالح يرفع `ValueError` |
| أمر `aranorm overlap` | أمر | `-f FILE [--json]` (مستند واحد في كل سطر)؛ يمر عبر سطح `overlap()` — لا انحراف. و`corpus` و`diff` و`similar` تمر أيضاً عبر السطح نفسه |

الدليل الكامل: [corpus.md](corpus.md).

---

## الثنائيات والمتلازمات من نداء واحد

منذ 1.47.0. سطح البنية العبَرية: ‏`ngrams()` تستخرج الثنائيات المحتوية
المتكررة، و`collocations()` ترتّب أزواج الكلمات المتجاورة الدالة إحصائياً
(‏PMI باللوغاريتم الطبيعي)، و`concordance()` تعيد أسطر الكلمة في سياقها
(‏KWIC) — كلها فوق محرك `NGramAnalyzer` نفسه الذي تمرّ عبره أوامر سطر
الأوامر الثلاثة. يُختزل كل رمز إلى المفتاح القانوني الذي يستخدمه محلّل
التكرار اللفظي (إزالة التشكيل وتوحيد الهمزة/الألف وطي التاء المربوطة)،
ويُجرّد الترقيم الطرفي وتُسقط رموز الترقيم الصرفة. والمطابقة كلمة-كاملة
على المفتاح القانوني (غير حساسة للتشكيل، بلا اشتقاق). محدَّد تماماً؛
والمدخل الفارغ والكلمة الغائبة نتائج صفرية صالحة.

| الرمز | النوع | العقد |
|---|---|---|
| `ngrams(text, n=2, *, top_n=20, ignore_stopwords=True)` | دالة | العبارات المتكررة. مع `ignore_stopwords=True` تُحفظ النافذة فقط إذا كان كل رموزها كلمات محتوية (لا عبارات تعبر الحدود). يعيد `NGramResult` (الإجماليات و`unique_ngrams` وسجلات `NGramEntry` مرتبة بالرتبة مع `ngram` و`count` و`relative_frequency` و`first_positions`). ‏`n < 1` يرفع `ValueError`؛ وغير-`str` يرفع `InvalidTextError` |
| `collocations(text, *, top_n=10, min_count=2, exclude_stopwords=True)` | دالة | الأزواج المتجاورة عند `min_count` وقوعات مرتّبة بـPMI (‏`log(p(pair)/(p(w1)*p(w2)))`) وتُكسر التعادل بالعدد ثم أول وقوع. يعيد `CollocationResult` (‏`total_pairs` و`unique_pairs` وسجلات `CollocationPair`). غير-`str` يرفع `InvalidTextError` |
| `concordance(text, keyword, *, width=5, max_lines=20)` | دالة | أسطر KWIC بترتيب النص: قائمتي كلمات السياق `left`/`right` و`token_index` و`char_offset` — كل إزاحة عنوان `text[offset:...]` حرفي. و`match_count` يبلّغ كل الوقوعات حتى مع سقف `max_lines`. غير-`str` للنص/الكلمة يرفع `InvalidTextError` |
| `NGramAnalyzer` | صنف | المحرك المشترك: ‏`analyze(text, n)` و`collocations(text)` و`concordance(text, keyword)`؛ والأغلفة على مستوى الوحدة `analyze_ngrams`/`analyze_collocations`/`analyze_concordance` مُصدّرة أيضاً |
| `NGramResult` / `NGramEntry` / `CollocationResult` / `CollocationPair` / `ConcordanceResult` / `ConcordanceLine` | فئة بيانات | كلها تحمل `to_dict()` / `to_json()` بمفاتيح `--json` نفسها في سطر الأوامر |
| أوامر `aranorm ngrams` / `collocations` / `concordance` | أوامر | ‏`ngrams TEXT [--n N --top-n N --raw --json]` و`collocations TEXT [--top-n N --min-count N --keep-stopwords --json]` و`concordance TEXT KEYWORD [--width N --max-lines N --json]`؛ وكلها تقبل `-f FILE`/stdin وتمر عبر الأسطح نفسها — لا انحراف |

الدليل الكامل: [ngrams.md](ngrams.md).

---

## تحليل الدفعات من نداء واحد

منذ 1.48.0. سطح الحكم على المجموعة: ‏`batch(texts)` تُجمِّع محركات
`CorpusAnalyzer` + `QualityScoreAnalyzer` + `SpellingAnalyzer` +
`LanguageDetector` عبر `BatchAnalyzer` في `BatchAnalysisReport` واحد —
الحجم، والجودة المركّبة مع عدّ الفئات، وتوزيعا السكربت ووسم الكاشف، ومتوسط
القراءة، وإجماليات الإملاء مع التصحيحات الأكثر شيوعاً، وحجم المفردات،
والتنوع اللغوي، وتوصيات عملية. محدَّد تماماً: مفاتيح التوزيع تتبع ترتيب
أول ظهور في النصوص، و`top_issues` تُفرز بالنزول في العدد ثم أبجدياً،
ونفس المجموعة تعطي `to_json()` متطابقاً بايت-بايت في كل العمليات.
والمكرر الفارغ تقرير فارغ صالح (`texts_count == 0`).

| الرمز | النوع | العقد |
|---|---|---|
| `batch(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `BatchAnalysisReport` (`texts_count` و`total_tokens` و`total_chars` و`avg_quality_score` من 0–100، و`quality_distribution` بفئات `excellent` ‏≥ 90 / `good` ‏≥ 75 / `fair` ‏≥ 55 / `poor` < 55، و`language_distribution` و`dialect_distribution` و`avg_readability` و`spelling_issues_total` و`unique_words` و`top_issues` و`corpus_lexical_diversity` و`recommendations` و`summary()`). النص المفرد أو الأعضاء غير النصية ترفع `InvalidTextError` |
| `BatchAnalyzer` | صنف | المحرك المشترك: ‏`analyze(texts)`؛ وكذلك الاختصار التحليلي القديم `analyze_batch(texts)` — ‏`batch(texts).to_dict() == analyze_batch(texts).to_dict()` دائماً |
| `BatchAnalysisReport` / `QualityDistribution` | فئة بيانات | ‏`to_dict()` / `to_json()` / `summary()`؛ فئات الجودة `excellent` ‏≥ 90 / `good` ‏≥ 75 / `fair` ‏≥ 55 / `poor` < 55 |
| أمر `aranorm batchreport -f FILE [--json]` | أمر | مستند واحد لكل سطر؛ نفس حمولة `batch()` مع صدى `"texts"` في JSON — لا انحراف. (أمر `aranorm batch` القائم مسبقاً هو المطبّع الجماعي ويحتفظ بمعناه) |

الدليل الكامل: [batch.md](batch.md).

## كشف التكرار من نداء واحد

منذ 1.49.0. سطح الحكم على التكرار: ‏`dedupe(texts)` يختزل كل نص إلى
مفاتيح كانونية (طي التشكيل وأشكال الهمزة والألف والتاء المربوطة، وإسقاط
الترقيم)، ويسجل التسلسلات الكانونية المتطابقة 1.0 (`exact`)، وكل ما عداها
بمشابهة Jaccard الدقيقة فوق شينغلز الكلمات الكانونية (الافتراضي
`ngram_size=3`؛ والنصوص الأقصر تُقارن عبر تسلسلها الكانوني الكامل)، مع
قصّ طولي بلا خسارة لا يتخطى إلا الأزواج التي لا يمكنها إثباتاً بلوغ
العتبة — نتائج مطابقة للقوة الغاشمة — ويجمع الإصابات في عناقيد union-find
بممثل `representative` (أصغر فهرس عضو). محدَّد تماماً: الأزواج تُفرز
الأقوى أولاً مع ترتيب `(i, j)` تصاعدياً عند التعادل، والعناقيد تُفرز
بالممثل، ونفس المجموعة تعطي `to_json()` متطابقاً بايت-بايت في كل
العمليات. المكرر الفارغ تقرير فارغ صالح؛ والنصوص بلا كانون (ترقيم ومسافات
فقط) لا تطابق شيئاً أبداً.

| الرمز | النوع | العقد |
|---|---|---|
| `dedupe(texts, *, threshold=0.85, ngram_size=3)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `DedupeReport` (`texts_count` و`threshold` و`shingle_size` و`pairs` و`clusters` و`exact_duplicate_pairs` و`near_duplicate_pairs` و`duplicate_texts` و`unique_texts` و`recommendations` و`deterministic`). النص المفرد أو الأعضاء غير النصية أو `threshold` خارج `(0, 1]` أو `ngram_size < 1` ترفع `InvalidTextError` |
| `DedupeAnalyzer` | صنف | المحرك: ‏`analyze(texts, *, threshold=0.85, ngram_size=3)` — ‏`dedupe(texts).to_dict() == DedupeAnalyzer().analyze(texts).to_dict()` دائماً |
| `DuplicatePair` / `DedupeCluster` | فئة بيانات | الزوج: ‏`i` و`j` و`score` و`kind` (`exact`/`near`) و`shared_shingles`. العنقود: ‏`representative` و`members` مرتبة و`size`. كلاهما يحمل `to_dict()` |
| أمر `aranorm dedupe -f FILE [-t T] [-n N] [--json]` | أمر | مستند واحد لكل سطر؛ نفس حمولة `dedupe()` مع صدى `"texts"` في JSON — لا انحراف |

متميّز عن `deduplicate()` (منذ 1.26.0): ‏`dedupe()` هو تقرير التدقيق
الكامل (أزواج، عناقيد، توصيات)؛ و`deduplicate()` هو مرشّح التنظيف
التدفقي «الأول يفوز» الذي يعيد المحفوظ والمسقوط.

الدليل الكامل: [dedupe.md](dedupe.md).

---

## البحث في المجموعة من نداء واحد

منذ 1.50.0. سطح الاسترجاع من جهة الاستعلام: ‏`search(texts, query)` يختزل الاستعلام وكل مستند إلى الوسوم الكانونية نفسها (طي التشكيل وأشكال الهمزة والألف والتاء المربوطة وإسقاط الترقيم)، ويُسقِط كلمات توقف الاستعلام افتراضياً (مع إزالة التكرار — كل مصطلح فريد يصوّت مرة واحدة)، ثم يقيّم كل مستند بصيغة Okapi BM25 الكلاسيكية — ‏`idf(t) = ln(1 + (N - df + 0.5)/(df + 0.5))` (متغير لوسين الموجب دائماً)، و`k1 = 1.5` لإشباع تكرار المصطلح، و`b = 0.75` لتطبيع الطول. النتائج مرتبة الأفضل أولاً مع ترتيب فهرس تصاعدي عند التعادل ومختصرة بـ`top_n` (افتراضه 5) بينما `matched_docs` يُبلغ الإجمالي الكامل دائماً؛ وكل نتيجة تحمل `matched_terms` مرتبة و`term_count` و`snippet` مقصوصاً من النص الأصلي حول أفضل مصطلح مطابق فيها. حتمي: نفس المجموعة والاستعلام يعيدان `to_json()` متطابقاً بايت-بايت في كل العمليات. المجموعة الفارغة نتيجة فارغة صالحة؛ والمستندات من ترقيم خالص لا تطابق أبداً ومع ذلك تُحتسب في إحصاءات المجموعة؛ والاستعلام المكون من كلمات توقف فقط صالح ولا يطابق شيئاً مع توصية قابلة للتنفيذ.

| الرمز | النوع | العقد |
|---|---|---|
| `search(texts, query, *, top_n=5, k1=1.5, b=0.75, include_stopwords=False)` | دالة | نداء واحد على أي مكرّر من مستندات `str` مع استعلام `str` غير فارغ. يعيد `SearchResult` (`query` و`query_terms` المصطلحات الكانونية مرتبة و`texts_count` و`matched_docs` و`hits` و`top_n` و`k1` و`b` و`include_stopwords` و`recommendations` و`summary()`). النص المفرد أو الأعضاء غير النصية أو الاستعلام الفارغ أو `top_n < 1` أو `k1 <= 0` أو `b` خارج `[0, 1]` ترفع `InvalidTextError` |
| `SearchAnalyzer` | صنف | المحرك: ‏`analyze(texts, query, *, top_n=5, k1=1.5, b=0.75, include_stopwords=False)` — ‏`search(texts, q).to_dict() == SearchAnalyzer().analyze(texts, q).to_dict()` دائماً |
| `SearchHit` | فئة بيانات | ‏`index` و`score` (‏BM25 موجبة) و`matched_terms` مرتبة و`term_count` و`snippet` (نافذة من النص الأصلي). يحمل `to_dict()` |
| أمر `aranorm search QUERY -f FILE [--top-n N] [--k1 X] [--b Y] [--keep-stopwords] [--json]` | أمر | مستند واحد لكل سطر؛ نفس حمولة `search()` مع صدى `"texts"` في JSON — لا انحراف |

متميّز عن `corpus()` / `matrix()` / `compare_texts()` (مقارنة مستند-بمستند): ‏`search()` هو النصف الاسترجاعي من جهة الاستعلام. خط أنابيب RAG النموذجي يربط `dedupe()` أولاً ثم `search()` على الناجين وقت الإجابة.

الدليل الكامل: [search.md](search.md).

## تجميع المجموعة من نداء واحد

منذ 1.51.0. سطح التنظيم والتجميع: ‏`cluster(texts)` يقسّم مجموعة كاملة إلى مجموعات مفرداتية حتمية بنداء واحد. يُختزل كل نص إلى مجموعة مفرداته المحتوية — المفتاح الكانوني المشترك (طي التشكيل وأشكال الهمزة والألف والتاء المربوطة وإسقاط الترقيم) مع حذف كلمات التوقف افتراضياً (السجل نفسه الذي يستشيره محرك البحث) وطي عائلة أداة التعريف `وال فال بال كال لل ال` من منظور المفردات بحيث تتشارك `بالمباراة` و`المباراة` مدخلاً واحداً بينما `فريق` و`هدف` تحتفظان بهويتهما. يُقاس كل زوج بمشابهة جاكار الدقيقة بين مجموعات الكلمات غير المرتبة؛ والروابط عند العتبة أو فوقها (افتراضي `0.2`) تُجمَّع عبر union-find في **تقسيم كامل** يُسند كل نص — النص الذي لا يرتبط بأي شيء يُبلّغ بصدق كمجموعة أحادية العضو (بمصطلحاته العليا عنواناً)، والنصوص بلا كلمات محتوية معيارية تصبح أحادية بعنوان فارغ. كل مجموعة تحمل حتى خمسة `terms` مميزة (المفردات المشتركة مرتبة بالتواتر الكلي ثم أبجدياً) و`label` جاهزاً للعرض؛ و`links` يحتفظ بالدليل — الزوج ودرجة جاكار و`shared_terms` مرتبة — الأفضل أولاً. حتمي: نفس المجموعة تعيد `to_json()` متطابقاً بايت-بايت في كل العمليات. متميّز عن `dedupe()` (شياقات كلمات مرتبة = نسخ العبارة، ومجموعات بحجم ≥ 2 فقط) وعن `search()` (ترتيب من جهة الاستعلام).

| الرمز | النوع | العقد |
|---|---|---|
| `cluster(texts, *, threshold=0.2, keep_stopwords=False)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `ClusterReport` (`clusters` و`links` و`texts_count` و`threshold` و`keep_stopwords` و`clusters_count` و`clustered_texts` و`singleton_texts` و`largest_cluster_size` و`recommendations` و`summary()`). النص المفرد أو الأعضاء غير النصية أو `threshold` خارج `(0, 1]` ترفع `InvalidTextError` |
| `ClusterAnalyzer` | صنف | المحرك: ‏`analyze(texts, *, threshold=0.2, keep_stopwords=False)` — ‏`cluster(texts).to_dict() == ClusterAnalyzer().analyze(texts).to_dict()` دائماً |
| `TextCluster` | فئة بيانات | `representative` (أصغر فهرس عضو) و`members` مرتبة و`size` وحتى خمسة `terms` مميزة و`label` (`", ".join(terms)`، فارغ للنصوص الخالية من المحتوى). يحمل `to_dict()` |
| `ClusterLink` | فئة بيانات | `i` < `j` ودرجة جاكار دقيقة `score` و`shared_terms` مرتبة. يحمل `to_dict()` |
| أمر `aranorm cluster -f FILE [--threshold T] [--keep-stopwords] [--json]` | أمر | مستند واحد لكل سطر؛ نفس حمولة `cluster()` مع صدى `"texts"` في JSON — لا انحراف |

خط أنابيب RAG النموذجي يربط `dedupe()` (إسقاط النسخ) ← `cluster()` (تنظيم الناجين) ← `search()` داخل كل مجموعة (استرجاع داخل موضوع).

الدليل الكامل: [cluster.md](cluster.md).

---

## تصنيف المجموعة موضوعياً من نداء واحد

منذ 1.52.0. سطح التوجيه الموضوعي: ‏`corpus_topics(texts)` يصنّف كل مستند في المجموعة موضوعياً ويجمع الأحكام بنداء واحد، فوق محرك `TopicClassifier` الافتراضي الدقيق الذي يعرضه صندوق أدوات المواضيع دائماً — صفر انحراف: أحكام المستندات مطابقة حقل-بحقل لـ`analyze_topics(text)`. يحمل التقرير الطبقتين: أحكام `TopicDoc` لكل مستند بترتيب الإدخال (`index` و`primary_topic` و`primary_score` كدليل معجمي خام و`confidence` كفجوة مُعايَرة بين أفضل موضوعين وترتيب أعلى ثلاثة `top_topics` وعدد المعجم المطابق `topic_word_count`)، وتجميعات المجموعة — توزيع `distribution` بترتيب أول ظهور للمفاتيح، و`dominant_topic` مع `dominant_count` (التعادل يُحل بأول ظهور)، والتقسيم الصادق `classified`/`unclassified` (بطاقة `general` بدرجة صفر تعني *بلا دليل موضوعي*، لا حكماً واثقاً) مع توصيات حتمية. حتمي بالكامل: المجموعة نفسها تعيد `to_json()` متطابقاً بايت-بايت في كل العمليات (مقفل بالاختبارات تحت ثلاث قيم `PYTHONHASHSEED`).

| الرمز | النوع | العقد |
|---|---|---|
| `corpus_topics(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `TopicCorpusReport` (`texts_count` و`documents` و`distribution` و`dominant_topic` و`dominant_count` و`classified` و`unclassified` و`recommendations` و`summary()`). النص المفرد أو الأعضاء غير النصية يرفعون `InvalidTextError`؛ والمتكرر الفارغ تقرير صفري صالح |
| `TopicCorpusAnalyzer` | صنف | المحرك: ‏`analyze(texts)` — ‏`corpus_topics(texts).to_dict() == TopicCorpusAnalyzer().analyze(texts).to_dict()` دائماً |
| `TopicDoc` | فئة بيانات | ‏`index` و`primary_topic` و`primary_score` و`confidence` و`top_topics` و`topic_word_count`. يحمل `to_dict()` |
| أمر `aranorm topicsreport -f FILE [--json]` | أمر | مستند واحد لكل سطر؛ نفس حمولة `corpus_topics()` مع صدى `"texts"` في JSON — لا انحراف |

توجيه RAG النموذجي يربط `batch()` (بوابة الجودة) ← `corpus_topics()` (التوجيه حسب الموضوع) ← `cluster()` (تجميع المستندات المتشابهة الموضوع) ← `search()` داخل كل موضوع (الاسترجاع).

الدليل الكامل: [corpus_topics.md](corpus_topics.md).

---

## الخط الزمني للمجموعة من نداء واحد

منذ 1.53.0. سطح التوجيه الزمني: ‏`timeline(texts)` يبني الخط الزمني الكامل للمجموعة بنداء واحد فوق محرك `DateAnalyzer` الافتراضي الدقيق الذي تعرضه حزمة التواريخ دائماً — صفر انحراف: أدلة كل مستند مطابقة حقلاً بحقل لـ`analyze_dates(text)`. يحمل التقرير الطبقتين: أدلة `TimelineDoc` لكل مستند بترتيب الإدخال (`index` و`date_count` و`hijri_count` و`gregorian_count` و`numeric_count` و`calendars` و`years` و`iso_dates`)، وتجميعات المجموعة — توزيعا `year_counts`/`month_counts` يعدّان وقعات التواريخ بترتيب زمني تصاعدي (التاريخ الهجري يصوّت بسنته بينما ISO الميلادي يغذي الشهور والمدى)، ومدى `earliest`/`latest` الميلادي، و`peak_year` مع `peak_count` (التعادل يُحسم للسنة الأسبق)، والتقسيم الصادق `dated`/`undated` (المستند بلا تاريخ مكتشف *بلا دليل تاريخي*، لا يُخترع له شيء) مع توصيات حتمية. حتمي بالكامل: المجموعة نفسها تعيد `to_json()` متطابقاً بايت-بايت في كل العمليات (مقفل بالاختبارات تحت ثلاث قيم `PYTHONHASHSEED`).

| الرمز | النوع | العقد |
| --- | --- | --- |
| `timeline(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `TimelineReport` (`texts_count` و`documents` و`total_dates` و`year_counts` و`month_counts` و`earliest` و`latest` و`peak_year` و`peak_count` و`dated` و`undated` و`recommendations` و`summary()`). النص المفرد أو الأعضاء غير النصية يرفعون `InvalidTextError`؛ والمتكرر الفارغ تقرير صفري صالح |
| `TimelineAnalyzer` | صنف | المحرك: ‏`analyze(texts)` — ‏`timeline(texts).to_dict() == TimelineAnalyzer().analyze(texts).to_dict()` دائماً |
| `TimelineReport` / `TimelineDoc` | فئة بيانات | سجلات مجمّدة مع `to_dict()` / `to_json()` / `summary()` |
| أمر `aranorm timeline -f FILE [--json]` | أمر | مستند واحد لكل سطر؛ نفس حمولة `timeline()` مع صدى `"texts"` في JSON — لا انحراف |

توجيه RAG النموذجي يربط `batch()` (بوابة الجودة) ← `timeline()` (التوجيه بالفترة) ← `search()` لكل سنة (الاسترجاع داخل نافذة زمنية)، بالتكامل مع `corpus_topics()` لمحور الموضوع.

الدليل الكامل: [timeline.md](timeline.md).

---

## مشاعر المجموعة من نداء واحد

منذ 1.54.0. سطح التوجيه النبري: ‏`corpus_sentiment(texts)` يحسب مشاعر كل مستند بنداء واحد فوق محرّك `SentimentAnalyzer` الافتراضي الدقيق الذي تعرضه حزمة الرؤى دائماً — صفر انحراف: حكم كل مستند مطابق حقلاً بحقل لـ`analyze_sentiment(text).to_dict()`. يحمل التقرير الطبقتين: أحكام `SentimentDoc` لكل مستند بترتيب الإدخال (`index` و`score` و`label` و`confidence` و`positive_words` و`negative_words` و`intensifiers_found` و`negated_words`)، وتجميعات المجموعة — `label_counts` بترتيب أول ظهور، و`dominant_label` مع `dominant_count` (التعادل يُحسم لأول ظهور)، و`mean_score` على كل المستندات، ونقطتي فرز `most_positive`/`most_negative` (قاعدة الفهرس الأسبق، و`None` بلا دليل نبري)، والتقسيم الصادق `toned`/`toneless` (المستند بلا أي كلمة نبرية *بلا دليل نبري*، لا يُخترع له شيء) مع توصيات حتمية. حتمي بالكامل: المجموعة نفسها تعيد `to_json()` متطابقاً بايت-بايت في كل العمليات (مقفل بالاختبارات تحت ثلاث قيم `PYTHONHASHSEED`).

| الرمز | النوع | العقد |
| --- | --- | --- |
| `corpus_sentiment(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `SentimentCorpusReport` (`texts_count` و`documents` و`label_counts` و`dominant_label` و`dominant_count` و`mean_score` و`most_positive` و`most_negative` و`toned` و`toneless` و`recommendations` و`summary()`). النص المفرد أو الأعضاء غير النصية يرفعون `InvalidTextError`؛ والمتكرر الفارغ تقرير صفري صالح |
| `SentimentCorpusAnalyzer` | صنف | المحرّك: ‏`analyze(texts)` — ‏`corpus_sentiment(texts).to_dict() == SentimentCorpusAnalyzer().analyze(texts).to_dict()` دائماً |
| `SentimentCorpusReport` / `SentimentDoc` | فئة بيانات | سجلات مجمدة مع `to_dict()` / `to_json()` / `summary()` |
| أمر `aranorm sentimentreport -f FILE [--json]` | أمر | مستند واحد لكل سطر؛ نفس حمولة `corpus_sentiment()` مع صدى `"texts"` في JSON — لا انحراف |

تجريخ المراجعات النموذجي يربط `corpus_sentiment()` (التوجيه بالنبرة) ← `most_negative` (نقطة الفرز) ← `emotions()` على المستندات الساخنة (أي الشعور يقودها)، بالتكامل مع `cluster()` لتجميع المتماثل النبرة و`search()` للترتيب داخل المسار.

الدليل الكامل: [corpus_sentiment.md](corpus_sentiment.md).

---

## مشاعر المجموعة (الدلاء الثمانية) من نداء واحد

منذ 1.55.0. سطح التوجيه الشعوري: ‏`corpus_emotions(texts)` يصنّف شعور كل مستند بنداء واحد فوق محرّك `EmotionAnalyzer` الافتراضي الدقيق الذي تعرضه حزمة التقييم دائماً — صفر انحراف: حكم كل مستند مطابق حقلاً بحقل لـ`analyze_emotions(text).to_dict()` (ناقص `text` المعاد، زائد `total_matches` المشتق). يحمل التقرير الطبقتين: أحكام `EmotionDoc` لكل مستند بترتيب الإدخال (`index` و`dominant_emotion` و`confidence` و`counts` و`matched_words` و`total_matches`)، وتجميعات المجموعة — `emotion_counts` بترتيب الدلاء القانوني (`joy` و`sadness` و`anger` و`fear` و`surprise` و`disgust` و`trust` و`hope`)، وتوزيع `verdict_counts` بترتيب أول ظهور، و`dominant_emotion` مع `dominant_count` (التعادل يُحسم لأول ظهور)، ونقطة فرز `most_emotional` (قاعدة الفهرس الأسبق، و`None` بلا دليل شعوري)، والتقسيم الصادق `emotional`/`unevidenced` (المستند بلا أي مطابقة شعورية *بلا دليل شعوري*، لا يُخترع له شيء) مع توصيات حتمية — والحكم المسيطر سالب القيمة (`sadness`/`anger`/`fear`/`disgust`) يضيف توجيه الفحص التقاطعي للقطبية بـ`corpus_sentiment()`. حتمي بالكامل: المجموعة نفسها تعيد `to_json()` متطابقاً بايت-بايت في كل العمليات (مقفل بالاختبارات تحت ثلاث قيم `PYTHONHASHSEED`).

| الرمز | النوع | العقد |
| --- | --- | --- |
| `corpus_emotions(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `EmotionCorpusReport` (`texts_count` و`documents` و`emotion_counts` و`verdict_counts` و`dominant_emotion` و`dominant_count` و`most_emotional` و`emotional` و`unevidenced` و`recommendations` و`summary()`). النص المفرد أو الأعضاء غير النصية يرفعون `InvalidTextError`؛ والمتكرر الفارغ تقرير صفري صالح (مع الهيكل القانوني الصفري للدلاء في `emotion_counts`) |
| `EmotionCorpusAnalyzer` | صنف | المحرّك: ‏`analyze(texts)` — ‏`corpus_emotions(texts).to_dict() == EmotionCorpusAnalyzer().analyze(texts).to_dict()` دائماً |
| `EmotionCorpusReport` / `EmotionDoc` | فئة بيانات | سجلات مع `to_dict()` / `to_json()` / `summary()` |
| أمر `aranorm emotionsreport -f FILE [--json]` | أمر | مستند واحد لكل سطر؛ نفس حمولة `corpus_emotions()` مع صدى `"texts"` في JSON — لا انحراف |

تجريخ الدعم النموذجي يربط `corpus_emotions()` (التوجيه بالشعور) ← `most_emotional` (نقطة الفرز) ← `corpus_sentiment()` على الدلو الموجَّه (فحص القطبية)، بالتكامل مع `cluster()` لتجميع المتماثل الشعور و`search()` للترتيب داخل المسار.

الدليل الكامل: [corpus_emotions.md](corpus_emotions.md).

---

## كيانات المجموعة من نداء واحد

منذ 1.56.0. سطح التوجيه الكياني: ‏`corpus_entities(texts)` يستخرج كيانات كل مستند بنداء واحد فوق محرّك `EntityAnalyzer` الافتراضي الدقيق الذي تعرضه حزمة الاستخراج دائماً — صفر انحراف: حكم كل مستند مطابق حقلاً بحقل لـ`analyze_entities(text).to_dict()` (ناقص `original_text` المعاد). يحمل التقرير الطبقتين: أحكام `EntityDoc` لكل مستند بترتيب الإدخال (`index` و`entities` و`by_type` و`entity_count` والإحصاءات الست لكل نوع و`coverage_ratio`)، وتجميعات المجموعة — `type_counts` بترتيب الأنواع القانوني (`person` و`location` و`organization` و`money` و`date` و`phone`)، وجدول الإشارات المراتب `top_entities` لأزواج `(الشكل، النوع)` (تنازلياً بالعدّ مع تعادلات أول ظهور، وكل مدخل يحمل فهارس مستنداته)، و`dominant_type` مع `dominant_type_count` (التعادل يُحسم للنوع القانوني الأسبق)، ونقطة فرز `most_entities` (قاعدة الفهرس الأسبق، و`None` بلا دليل كياني)، والتقسيم الصادق `evidenced`/`unevidenced` (المستند بلا أي كيان *بلا دليل كياني*، لا يُخترع له شيء) مع توصيات حتمية — والمجموعة المسيطرة على الأشخاص تضيف توجيه إخفاء PII بـ`redact()`، والمسيطرة على المال توجِّه إلى فحص تقاطعي للفترة بـ`timeline()`. حتمي بالكامل: المجموعة نفسها تعيد `to_json()` متطابقاً بايت-بايت في كل العمليات (مقفل بالاختبارات تحت ثلاث قيم `PYTHONHASHSEED`).

| الرمز | النوع | العقد |
| --- | --- | --- |
| `corpus_entities(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `EntityCorpusReport` (`texts_count` و`documents` و`type_counts` و`top_entities` و`dominant_type` و`dominant_type_count` و`most_entities` و`evidenced` و`unevidenced` و`recommendations` و`summary()`). النص المفرد أو الأعضاء غير النصية يرفعون `InvalidTextError`؛ والمتكرر الفارغ تقرير صفري صالح (مع الهيكل القانوني الصفري للأنواع في `type_counts`) |
| `EntityCorpusAnalyzer` | صنف | المحرّك: ‏`analyze(texts)` — ‏`corpus_entities(texts).to_dict() == EntityCorpusAnalyzer().analyze(texts).to_dict()` دائماً |
| `EntityCorpusReport` / `EntityDoc` | فئة بيانات | سجلات مع `to_dict()` / `to_json()` / `summary()` |
| أمر `aranorm entitiesreport -f FILE [--json]` | أمر | مستند واحد لكل سطر؛ نفس حمولة `corpus_entities()` مع صدى `"texts"` في JSON — لا انحراف |

تجريخ مكتب الأخبار النموذجي يربط `corpus_entities()` (التوجيه بنوع الكيان) ← `most_entities` (نقطة الفرز) ← `search()` داخل المسار الموجَّه (ترتيب الإشارات)، بالتكامل مع `redact()` لبوزة PII المسيطرة على الأشخاص و`timeline()` للفحص التقاطعي للفترة المسيطرة على المال و`cluster()` لتجميع المتماثل الموضوع.

الدليل الكامل: [corpus_entities.md](corpus_entities.md).

---

## قراءة المجموعة من نداء واحد

منذ 1.57.0. سطح التوجيه الصعوبي: ‏`corpus_readability(texts)` يحسب درجة قراءة كل مستند بنداء واحد فوق محرّك `ArabicReadabilityAnalyzer` الافتراضي الدقيق الذي تعرضه حزمة التقييم دائماً — صفر انحراف: حكم كل مستند مطابق حقلاً بحقل لـ`analyze_readability(text).to_dict()` (ناقص `text_preview` المعاد). يحمل التقرير الطبقتين: أحكام `ReadabilityDoc` لكل مستند بترتيب الإدخال (`index` ودرجة FARS من 0 إلى 100 و`readability_label` وكل مقاييس الجملة/الكلمة/المفردات/التعقيد والتفاصيل الفرعية الخمس في `detail`)، وتجميعات المجموعة — `label_counts` بترتيب التسميات القانوني (`very_easy` و`easy` و`moderate` و`complex` و`very_complex` ومجموعها دائماً `evidenced`)، و`mean_score` فوق كل المستندات مع مدى `score_std` (غير ذوو الدليل يساهمون بـ0.0)، و`dominant_label` مع `dominant_count` (التعادل يُحسم للتسمية القانونية الأسبق)، ونقطتا فرز `easiest`/`hardest` (قاعدة الفهرس الأسبق، و`None` بلا دليل قراءة)، والتقسيم الصادق `evidenced`/`unevidenced` (المستند الفارغ أو عديم الكلمات — تسمية `unknown` — *بلا دليل قراءة*، لا حكم واثق) مع توصيات حتمية — والمجموعة المسيطرة على complex/very_complex تضيف توجيه التبسيط أولاً بـ`summarize()`، والمسيطرة على easy تسمّي مستند المتابعة. حتمي بالكامل: المجموعة نفسها تعيد `to_json()` متطابقاً بايت-بايت في كل العمليات (مقفل بالاختبارات تحت ثلاث قيم `PYTHONHASHSEED`).

| الرمز | النوع | العقد |
| --- | --- | --- |
| `corpus_readability(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `ReadabilityCorpusReport` (`texts_count` و`documents` و`label_counts` و`mean_score` و`score_std` و`mean_sentence_length` و`mean_type_token_ratio` و`dominant_label` و`dominant_count` و`easiest` و`hardest` و`evidenced` و`unevidenced` و`recommendations` و`summary()`). النص المفرد أو الأعضاء غير النصية يرفعون `InvalidTextError`؛ والمتكرر الفارغ تقرير صفري صالح (مع الهيكل القانوني الصفري للتسميات في `label_counts`) |
| `ReadabilityCorpusAnalyzer` | صنف | المحرّك: ‏`analyze(texts)` — ‏`corpus_readability(texts).to_dict() == ReadabilityCorpusAnalyzer().analyze(texts).to_dict()` دائماً |
| `ReadabilityCorpusReport` / `ReadabilityDoc` | صنف/فئة بيانات | سجلات مع `to_dict()` / `to_json()` / `summary()` |
| أمر `aranorm readabilityreport -f FILE [--json]` | أمر | مستند واحد لكل سطر؛ نفس حمولة `corpus_readability()` مع صدى `"texts"` في JSON — لا انحراف |

تجريخ صحيفة المحتوى النموذجي يربط `corpus_readability()` (التوجيه بتسمية الصعوبة) ← `hardest` (نقطة الفرز) ← `summarize()` على المستند الموجَّه (اختصاره)، بالتكامل مع `cluster()` لتجميع المتماثل الصعوبي و`search()` للترتيب داخل المسار و`analyze_readability()` لتفصيل المكونات الخمسة لمستند واحد.

الدليل الكامل: [corpus_readability.md](corpus_readability.md).

---

## لهجات المجموعة من نداء واحد

منذ 1.58.0. سطح التوجيه التنويعي: ‏`corpus_dialects(texts)` يحدد لهجة كل مستند بنداء واحد فوق محرّك `DialectIdentifier` الافتراضي الدقيق الذي تعرضه واجهة اللهجة المفردة دائماً — صفر انحراف: حكم كل مستند مطابق حقلاً بحقل لـ`dialect(text).to_dict()` (زائد `index`). يحمل التقرير الطبقتين: أحكام `DialectDoc` لكل مستند بترتيب الإدخال (`index` و`dialect_label` و`confidence` و`is_msa`)، وتجميعات المجموعة — `label_counts` بترتيب التسميات القانوني (`EGY` و`GLF` و`LEV` و`IRQ` و`NOR` و`TUN` و`MSA` و`YEM` و`SDN` و`MTN` ومجموعها دائماً `evidenced`)، وانقسام السجل `msa_count`/`dialectal_count` مع علم `assumed_msa_count` الصادق (حكم `MSA` بثقة `0.40` بالضبط هو الافتراض بلا علامات للمحرّك — مفترض لا مقيس؛ ودليل علامات الفصحى الإيجابي يجلس فوقه)، و`mean_confidence` فوق كل المستندات (غير ذوو الدليل يساهمون بـ0.0)، و`dominant_label` مع `dominant_count` (التعادل يُحسم للتسمية القانونية الأسبق)، و`most_confident` كنقطة فرز (قاعدة الفهرس الأسبق، و`None` بلا دليل لهجة)، والتقسيم الصادق `evidenced`/`unevidenced` (المستند الفارغ أو غير العربي — تسمية `UNK` — *بلا دليل لهجة*، لا حكم واثق) مع توصيات حتمية — والمجموعة المسيطرة لهجياً تضيف توجيه التطبيع قبل النماذج الفصحى، والمجموعة المختلطة السجل توجّه المستندات اللهجية عبر مرحلة `dialect_id` في خط المعالجة. حتمي بالكامل: المجموعة نفسها تعيد `to_json()` متطابقاً بايت-بايت في كل العمليات (مقفل بالاختبارات تحت ثلاث قيم `PYTHONHASHSEED`).

```python
from aranorm import corpus_dialects

report = corpus_dialects([
    "إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق",
    "شخبارك؟ ابغى أروح السوق الحين",
    "هذا نص فصيح واضح في اللغة العربية الفصحى والكتاب دليل العلم",
    "بزاف ديال الشغل واش راك داير اليوم؟",
    "مرحبا",
    "",
    "Hello world",
])
report.texts_count                        # 7
report.dominant_label                     # 'MSA'
report.dominant_count                     # 2
report.msa_count                          # 2
report.dialectal_count                    # 3
report.assumed_msa_count                  # 1 — الافتراض بلا علامات
report.mean_confidence                    # 0.5529
report.most_confident                     # 0
report.label_counts
# {'EGY': 1, 'GLF': 1, 'LEV': 0, 'IRQ': 0, 'NOR': 1, 'TUN': 0, 'MSA': 2, 'YEM': 0, 'SDN': 0, 'MTN': 0}
report.summary()
# 'Dialects: 7 text(s) — dominant label "MSA" (2 doc(s)); 2 MSA + 3 dialectal; 5 with dialect evidence + 2 without.'
```

| الرمز | النوع | العقد |
|---|---|---|
| `corpus_dialects(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `DialectCorpusReport` (`texts_count` و`documents` و`label_counts` و`msa_count` و`dialectal_count` و`assumed_msa_count` و`mean_confidence` و`dominant_label` و`dominant_count` و`most_confident` و`evidenced` و`unevidenced` و`recommendations` و`summary()`). النص المفرد أو الأعضاء غير النصية يرفعون `InvalidTextError`؛ والمتكرر الفارغ تقرير صفري صالح (مع الهيكل القانوني الصفري للتسميات في `label_counts`) |
| `DialectCorpusAnalyzer` | صنف | المحرّك: ‏`analyze(texts)` — ‏`corpus_dialects(texts).to_dict() == DialectCorpusAnalyzer().analyze(texts).to_dict()` دائماً |
| `DialectCorpusReport` / `DialectDoc` | فئة بيانات | التقرير المجمد وحكمه لكل مستند؛ و`DialectDoc` مطابق حقلاً بحقل لـ`dialect(t).to_dict()` زائد `index`؛ وكلاهما يحمل `to_dict()` / `to_json()` |
| `DIALECT_LABELS` | ثابت | ترتيب التسميات القانوني (`EGY` … `MTN`) الذي يحكم `label_counts` وقاعدة تعادل التسمية المسيطرة |
| أمر `aranorm dialectreport -f FILE [--json]` | أمر | مستند واحد لكل سطر؛ نفس حمولة `corpus_dialects()` مع صدى `"texts"` في JSON — لا انحراف |

جولة تنظيم بيانات لهجية نموذجية تربط `corpus_dialects()` (التوجيه بتسمية التنويع) ← `most_confident` (نقطة الفرز) ← `normalize()` على المستندات اللهجية (تنظيفها قبل النماذج المدرّبة على الفصحى)، بالتكامل مع `cluster()` لتجميع المتماثل التنويعي و`search()` للترتيب داخل المسار و`dialect()` لمستند واحد ومراجعة `assumed_msa_count` للمتخلفين بلا علامات.

الدليل الكامل: [corpus_dialects.md](corpus_dialects.md).

---

## أسلوب المجموعة من نداء واحد

منذ 1.59.0. سطح التوجيه السجلي: ‏`corpus_style(texts)` يقيّم سجل (أسلوب) كل مستند بنداء واحد فوق محرّك `StyleAnalyzer` الافتراضي الدقيق الذي تعرضه واجهة الأسلوب المفردة دائماً — صفر انحراف: حكم كل مستند مطابق حقلاً بحقل لـ`style(text).to_dict()` (زائد `index`؛ قوائم الأدلة مطوية في عدّادات). يحمل التقرير الطبقتين: أحكام `StyleDoc` لكل مستند بترتيب الإدخال (`index` و`label` و`style_index` وشارات الإشارات الثلاث و`formal_count`/`colloquial_count`/`digital_hits`/`emoji_count`)، وتجميعات المجموعة — `label_counts` بترتيب التسميات القانوني (`formal` و`semi_formal` و`informal` و`mixed` و`digital` ومجموعها دائماً `evidenced`)، وانقسام السجل `formal_side`/`casual_side`/`mixed_count` (الدلاء الثلاثة تجمع إلى `evidenced`) مع علم `assumed_digital_count` الصادق (مستند صفر الدليل يقرأ `digital` عند المؤشر `0.0` — الافتراضي المحايد للمحرّك، مفترض لا مقيس؛ والمستندات الرقمية الموثقة تدلَّج في `label_counts["digital"]`)، و`mean_index` فوق كل المستندات (غير ذوي الدليل يساهمون بـ0.0)، و`dominant_label` مع `dominant_count` (التعادل يُحسم للتسمية القانونية الأسبق)، ونقطتا الفرز `most_formal`/`most_casual` (قاعدة الفهرس الأسبق، و`None` بلا دليل سجل)، والتقسيم الصادق `evidenced`/`unevidenced` (المستند الذي لا يطابقه أي علامة أو إشارة — *بلا دليل سجل*، لا حكم واثق) مع توصيات حتمية — والمجموعة المسيطرة عامية تضيف توجيه التطبيع قبل النماذج الفصحى، والمجموعة المختلطة السجل تضيف توصية فصل السجل؛ وعندما تختلف نقطتا الفرز تُسمّى الفتحة عند `most_formal` و`most_casual`. حتمي بالكامل: المجموعة نفسها تعيد `to_json()` متطابقاً بايت-بايت في كل العمليات (مقفل بالاختبارات تحت ثلاث قيم `PYTHONHASHSEED`).

```python
from aranorm import corpus_style

report = corpus_style([
    "كي ننجز لذا نبني وبالتالي نستمر في تنفيذ التوصيات",
    "يلا حبيبي شو الجديد ممتااااااز 😂🔥",
    "لدي هنا خطة العمل والتي تنظم المهام لذا نبدأ بها صباح كل يوم من أيام الأسبوع",
    "هذه رحلة طويلة جداً عبر البحار يعني مغامرة لا تنسى مع الأصدقاء",
    "مرحبا",
    "",
    "Hello world",
])
report.texts_count                        # 7
report.dominant_label                     # 'formal'
report.dominant_count                     # 1
report.formal_side                        # 2
report.casual_side                        # 1
report.mixed_count                        # 1
report.assumed_digital_count              # 3 — الافتراضي المحايد
report.mean_index                         # -0.0596
report.most_formal                        # 0
report.most_casual                        # 1
report.label_counts
# {'formal': 1, 'semi_formal': 1, 'informal': 1, 'mixed': 1, 'digital': 0}
report.summary()
# 'Style: 7 text(s) — dominant label "formal" (1 doc(s)); 2 formal-side + 1 casual-side + 1 mixed; 4 with register evidence + 3 without.'
```

| الرمز | النوع | العقد |
|---|---|---|
| `corpus_style(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `StyleCorpusReport` (`texts_count` و`documents` و`label_counts` و`formal_side` و`casual_side` و`mixed_count` و`assumed_digital_count` و`mean_index` و`dominant_label` و`dominant_count` و`most_formal` و`most_casual` و`evidenced` و`unevidenced` و`recommendations` و`summary()`). النص المفرد أو الأعضاء غير النصية يرفعون `InvalidTextError`؛ والمتكرر الفارغ تقرير صفري صالح (مع الهيكل القانوني الصفري للتسميات في `label_counts`) |
| `StyleCorpusAnalyzer` | صنف | المحرّك: ‏`analyze(texts)` — ‏`corpus_style(texts).to_dict() == StyleCorpusAnalyzer().analyze(texts).to_dict()` دائماً |
| `StyleCorpusReport` / `StyleDoc` | فئة بيانات | التقرير المجمد وحكمه لكل مستند؛ و`StyleDoc` مطابق حقلاً بحقل لـ`style(t).to_dict()` زائد `index` (قوائم الأدلة مطوية في عدّادات)؛ وكلاهما يحمل `to_dict()` / `to_json()` |
| `STYLE_LABELS` | ثابت | ترتيب التسميات القانوني (`formal` … `digital`) الذي يحكم `label_counts` وقاعدة تعادل التسمية المسيطرة |
| أمر `aranorm stylereport -f FILE [--json]` | أمر | مستند واحد لكل سطر؛ نفس حمولة `corpus_style()` مع صدى `"texts"` في JSON — لا انحراف |

جولة تنظيم محتوى نموذجية تربط `corpus_style()` (التوجيه بتسمية السجل) ← `most_formal`/`most_casual` (نقطتا الفرز) ← `normalize()` على مستندات الجانب العامي (تنظيفها قبل النماذج المدرّبة على الفصحى)، بالتكامل مع `cluster()` لتجميع المتماثل السجلي و`search()` للترتيب داخل المسار و`style()` لمستند واحد ومراجعة `assumed_digital_count` للمتخلفين صفر الدليل.

الدليل الكامل: [corpus_style.md](corpus_style.md).

---

## كلمات مفتاحية للمجموعة من نداء واحد

منذ 1.60.0. سطح التوجيه المعجمي: ‏`corpus_keywords(texts)` يستخرج كلمات كل مستند المفتاحية بنداء واحد فوق محرّك `KeywordExtractor` الافتراضي الدقيق الذي تعرضه واجهة الكلمات المفتاحية المفردة دائماً — صفر انحراف: حكم كل مستند مطابق حقلاً بحقل لـ`analyze_keywords(t).to_dict()` (زائد `index`؛ النص المرجع مُسقَط). يحمل التقرير الطبقتين: أحكام `KeywordDoc` لكل مستند بترتيب الإدخال (`index` وجدول الكلمات مع نقطها و`top_keywords` و`keyword_count` و`content_word_count` و`stop_word_count` و`coverage_ratio`)، وتجميعات المجموعة — جدول `corpus_top_terms` المرتّب للمفردات `[مصطلح، التكرار الكلي، تكرار المستندات]` فوق المفاتيح القانونية للمحرك (الشكل المُبلَّغ هو الأكثر تكراراً في المجموعة، والتعادل لأول موقع؛ والأشكال الملتحمة كـ`والطاقة`/`للطاقة`/`الطاقة` مصطلح واحد على مستوى المجموعة؛ والترتيب: التكرار الكلي تنازلياً ثم تكرار المستندات تنازلياً ثم أول ظهور)، وجدول `shared_terms` محصوراً بالمصطلحات ذات مستندين فأكثر (الغراء الموضوعي)، ومجموعي `vocabulary_size`/`total_content_tokens`، و`mean_coverage` فوق كل المستندات (غير ذوي الدليل يساهمون بـ0.0)، ونقطتا الفرز `most_dense`/`least_dense` (قاعدة الفهرس الأسبق، و`None` بلا دليل كلمات)، والتقسيم الصادق `evidenced`/`unevidenced` (المستند الذي لا ينتج أي كلمة مفتاحية — فارغ أو ترقيم فقط أو كلمات وقف فقط أو أقصر من الحد — *بلا دليل كلمات مفتاحية*، لا حكم مُخترع) مع توصيات حتمية (الوسم بالغراء الموضوعي مقابل تجميع `cluster()`، وتفتيش المصطلح المسيطر بـ`search()`، والمثلثية الكثيفية). حتمي بالكامل: المجموعة نفسها تعيد `to_json()` متطابقاً بايت-بايت في كل العمليات (مقفل بالاختبارات تحت ثلاث قيم `PYTHONHASHSEED`).

```python
from aranorm import corpus_keywords

report = corpus_keywords([
    "الطاقة الشمسية مصدر مهم للطاقة النظيفة",
    "طاقة الرياح طاقة نظيفة ومتجددة",
    "الطاقة المتجددة تطوير مهم للمستقبل",
    "أهلاً يا صديقي شلونك اليوم",
    "",
    "... !!! ؟؟؟",
])
report.texts_count          # 6
report.vocabulary_size      # 12
report.corpus_top_terms[:2] # [('الطاقة', 5, 3), ('مهم', 2, 2)]
report.shared_terms[:2]     # [('الطاقة', 5, 3), ('مهم', 2, 2)]
(report.evidenced, report.unevidenced)  # (4, 2)
report.summary()
# 'Keywords: 6 text(s) — 12 distinct term(s) (19 content token(s)), 4 shared across 2+ document(s); 4 with keyword evidence + 2 without.'
```

| الرمز | النوع | العقد |
|---|---|---|
| `corpus_keywords(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `KeywordCorpusReport` (`texts_count` و`documents` و`corpus_top_terms` و`shared_terms` و`vocabulary_size` و`total_content_tokens` و`mean_coverage` و`most_dense` و`least_dense` و`evidenced` و`unevidenced` و`recommendations` و`summary()`). النص المفرد أو الأعضاء غير النصية يرفعون `InvalidTextError`؛ والمتكرر الفارغ تقرير صفري صالح |
| `KeywordCorpusAnalyzer` | صنف | المحرّك: ‏`analyze(texts)` — ‏`corpus_keywords(texts).to_dict() == KeywordCorpusAnalyzer().analyze(texts).to_dict()` دائماً |
| `KeywordCorpusReport` / `KeywordDoc` | فئة بيانات | التقرير المجمد وحكمه لكل مستند؛ و`KeywordDoc` مطابق حقلاً بحقل لـ`analyze_keywords(t).to_dict()` زائد `index` (النص المرجع مُسقَط)؛ وكلاهما يحمل `to_dict()` / `to_json()` |
| أمر `aranorm keywordreport -f FILE [--json]` | أمر | مستند واحد لكل سطر؛ نفس حمولة `corpus_keywords()` مع صدى `"texts"` في JSON — لا انحراف |

جولة واعية بالموضوع تربط `corpus_keywords()` (استخراج مفردات المجموعة والمصطلحات المشتركة) ← `corpus_top_terms[0]` (المصطلح المسيطر) ← `search(texts, dominant)` (ترتيب المستندات ضده)، بالتكامل مع `cluster()` للمجموعات الموضوعية المتفرقة و`analyze_keywords()` لمستند واحد وتدقيق `unevidenced` للمتخلفين الصامتين كلماتياً.

الدليل الكامل: [corpus_keywords.md](corpus_keywords.md).

---

## تعقيد المجموعة من نداء واحد

منذ 1.61.0. سطح التوجيه الصرفي: ‏`corpus_complexity(texts)` يقيس التعقيد الصرفي لكل مستند بنداء واحد فوق محرّك `ComplexityAnalyzer` الافتراضي الدقيق الذي تعرضه واجهة الملمس المعجمي دائماً — صفر انحراف: حكم كل مستند مطابق حقلاً بحقل لـ`analyze_complexity(t).to_dict()` (زائد `index`). يحمل التقرير الطبقتين: أحكام `ComplexityDoc` لكل مستند بترتيب الإدخال (`index` و`avg_word_length` غير الحساس للتشكيل و`max_word_length` وحصة `fused_ratio` وتوزيع `length_distribution` لكل طول وعدد كلمات المحتوى `word_count` ووسم `simple` / `moderate` / `complex`)، وتجميعات المجموعة — مجاميع `label_counts` بالترتيب القانوني للأوسمة (`simple` ثم `moderate` ثم `complex`؛ ومجموعها `evidenced` دائماً)، و`mean_avg_word_length` فوق كل المستندات (غير ذوي الدليل يساهمون بـ0.0)، و`mean_fused_ratio` فوق المستندات ذات الدليل، و`dominant_label` مع `dominant_count` (التعادلات للوسم القانوني الأسبق)، ونقطتا الفرز `most_complex`/`least_complex` (قاعدة الفهرس الأسبق، و`None` بلا دليل تعقيد)، والتقسيم الصادق `evidenced`/`unevidenced` (المستند عديم كلمات المحتوى — فارغ أو ترقيم فقط أو لاتينية فقط — *بلا دليل تعقيد*، لا حكم واثق) مع توصيات حتمية (التوجيه المتجانس مقابل التوجيه المختلط، وتمريرة التبسيط أولاً للميل المعقد بدءاً من `most_complex`، وإذن الجمهور الواسع للميل البسيط). حتمي بالكامل: المجموعة نفسها تعيد `to_json()` متطابقاً بايت-بايت في كل العمليات (مقفل بالاختبارات تحت ثلاث قيم `PYTHONHASHSEED`).

```python
from aranorm import corpus_complexity

report = corpus_complexity([
    "الطاقة الشمسية مصدر مهم للطاقة النظيفة",
    "طاقة الرياح طاقة نظيفة ومتجددة",
    "الطاقة المتجددة تطوير مهم للمستقبل",
    "أهلاً يا صديقي شلونك اليوم",
    "",
    "... !!! ؟؟؟",
])
report.texts_count            # 6
report.label_counts           # {'simple': 0, 'moderate': 1, 'complex': 3}
report.mean_avg_word_length   # 3.4833
report.dominant_label         # 'complex'
(report.most_complex, report.least_complex)  # (2, 3)
(report.evidenced, report.unevidenced)  # (4, 2)
report.summary()
# 'Complexity: 6 text(s) — dominant label "complex" (3 doc(s)); mean word length 3.48; 4 with complexity evidence + 2 without.'
```

| الرمز | النوع | العقد |
|---|---|---|
| `corpus_complexity(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `ComplexityCorpusReport` (`texts_count` و`documents` و`label_counts` و`mean_avg_word_length` و`mean_fused_ratio` و`dominant_label` و`dominant_count` و`most_complex` و`least_complex` و`evidenced` و`unevidenced` و`recommendations` و`summary()`). النص المفرد أو الأعضاء غير النصية يرفعون `InvalidTextError`؛ والمتكرر الفارغ تقرير صفري صالح |
| `ComplexityCorpusAnalyzer` | صنف | المحرّك: ‏`analyze(texts)` — ‏`corpus_complexity(texts).to_dict() == ComplexityCorpusAnalyzer().analyze(texts).to_dict()` دائماً |
| `ComplexityCorpusReport` / `ComplexityDoc` | فئة بيانات | التقرير وحكمه لكل مستند؛ و`ComplexityDoc` مطابق حقلاً بحقل لـ`analyze_complexity(t).to_dict()` زائد `index`؛ وكلاهما يحمل `to_dict()` / `to_json()` |
| `COMPLEXITY_LABELS` | ثابت | الترتيب القانوني للأوسمة `("simple", "moderate", "complex")` — ترتيب مفاتيح `label_counts`، مُصدّر من `aranorm.analysis` |
| أمر `aranorm complexityreport -f FILE [--json]` | أمر | مستند واحد لكل سطر؛ نفس حمولة `corpus_complexity()` مع صدى `"texts"` في JSON — لا انحراف |

جولة تجهيز مسبق تربط `corpus_complexity()` (توجيه المستندات بحسب label_counts) ← `most_complex` (بداية تمريرة التبسيط أولاً) ← `summarize()` / `normalize()` على الوعاء المُوجّه، بالتكامل مع `cluster()` لتجميع المستندات المتشابهة الصعوبة و`analyze_complexity()` لمستند مفرد مُعلَّم وتدقيق `unevidenced` للمتخلفين العاريين من الكلمات.

الدليل الكامل: [corpus_complexity.md](corpus_complexity.md).

---

## جودة المجموعة من نداء واحد

منذ 1.62.0. سطح التوجيه نظافةً: ‏`corpus_quality(texts)` يدِّرِج جودة كل مستند بنداء واحد فوق مُدرِّك `QualityScoreAnalyzer` الافتراضي الدقيق الذي تعرضه واجهة التقييم دائماً — صفر انحراف: حكم كل مستند مطابق حقلاً بحقل لـ`quality(t).to_dict()` (زائد `index`). يحمل التقرير الطبقتين: أحكام `QualityDoc` لكل مستند بترتيب الإدخال (`index` والدرجة المركبة `score` ونطاق `excellent` / `good` / `fair` / `poor` والمكونات الثمانية الموزونة `components` كلٌ بقضاياه `issues` الخاصة، والقضايا والاقتراحات المجمعة، وطول النص المحلل `analyzed_text_length`)، وتجميعات المجموعة — مجاميع `label_counts` بالترتيب القانوني للنطاقات (`excellent` ثم `good` ثم `fair` ثم `poor`؛ ومجموعها `evidenced` دائماً)، و`mean_score` فوق كل المستندات (غير ذوي الدليل يساهمون بـ0.0) مع مداه `score_std` population، و`mean_component_scores` فوق المستندات ذات الدليل مع تسمية `weakest_component` / `strongest_component` (قاعدة المكوّن القانوني الأسبق — أضعف مكوّن هو ضعف المجموعة المسيطر والتمريرة الأجدى أولاً)، و`dominant_label` مع `dominant_count` (التعادلات للنطاق القانوني الأسبق)، ونقطتا الفرز `best_quality` / `worst_quality` (قاعدة الفهرس الأسبق، و`None` بلا دليل جودة)، والتقسيم الصادق `evidenced`/`unevidenced` (المستند عديم أي حرف عربي — فارغ أو مسافات فقط أو ترقيم فقط أو أرقام فقط أو لاتينية فقط — *بلا دليل جودة*، لا حكم واثق: درجة المُدرّك لمثل هذه النصوص هي الافتراضي لمحتواها الصفري لا قياس) مع توصيات حتمية (التوجيه المتجانس مقابل التوجيه المختلط، وتمريرة التنظيف أولاً للميل poor/fair بدءاً من `worst_quality`، والمكوّن الضعيف دون 50 يسمّى بتمريرة `normalize()` المطابقة، وإذن النشر للميل excellent). حتمي بالكامل: المجموعة نفسها تعيد `to_json()` متطابقاً بايت-بايت في كل العمليات (مقفل بالاختبارات تحت ثلاث قيم `PYTHONHASHSEED`).

```python
from aranorm import corpus_quality

report = corpus_quality([
    "هذا نص عربي خالٍ من الأخطاء الإملائية، مكتوب بجُمل قصيرة واضحة ومرتبة.",
    "الكتاب جميل والمحتوى مفيد للقارئ العربي.",
    "ok hello world okay hello world fine hello world نص",
    "",
])
report.texts_count            # 4
report.label_counts           # {'excellent': 0, 'good': 2, 'fair': 1, 'poor': 0}
report.mean_score             # 79.97
report.weakest_component      # 'diacritics'
report.dominant_label         # 'good'
(report.best_quality, report.worst_quality)  # (0, 2)
(report.evidenced, report.unevidenced)  # (3, 1)
report.summary()
# 'Quality: 4 text(s) — dominant band "good" (2 doc(s)); mean score 79.97; 3 with quality evidence + 1 without.'
```

| الرمز | النوع | العقد |
|---|---|---|
| `corpus_quality(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `QualityCorpusReport` (`texts_count` و`documents` و`label_counts` و`mean_score` و`score_std` و`mean_component_scores` و`weakest_component` و`strongest_component` و`dominant_label` و`dominant_count` و`best_quality` و`worst_quality` و`evidenced` و`unevidenced` و`recommendations` و`summary()`). النص المفرد أو الأعضاء غير النصية يرفعون `InvalidTextError`؛ والمتكرر الفارغ تقرير صفري صالح |
| `QualityCorpusAnalyzer` | صنف | المحرّك: ‏`analyze(texts)` — ‏`corpus_quality(texts).to_dict() == QualityCorpusAnalyzer().analyze(texts).to_dict()` دائماً |
| `QualityCorpusReport` / `QualityDoc` | فئة بيانات | التقرير وحكمه لكل مستند؛ و`QualityDoc` مطابق حقلاً بحقل لـ`quality(t).to_dict()` زائد `index`؛ وكلاهما يحمل `to_dict()` / `to_json()` |
| `QUALITY_LABELS` | ثابت | الترتيب القانوني للنطاقات `("excellent", "good", "fair", "poor")` — ترتيب مفاتيح `label_counts`، مُصدّر من `aranorm.analysis` |
| `QUALITY_COMPONENTS` | ثابت | الترتيب القانوني للمكونات `("spelling", "consistency", "lexical_balance", "readability", "diacritics", "rhetorical_richness", "structural_balance", "rhetorical_depth")` — ترتيب مفاتيح `mean_component_scores`، مُصدّر من `aranorm.analysis` |
| أمر `aranorm qualityreport -f FILE [--json]` | أمر | مستند واحد لكل سطر؛ نفس حمولة `corpus_quality()` مع صدى `"texts"` في JSON — لا انحراف |

جولة تجهيز مسبق تربط `corpus_quality()` (توجيه المستندات بحسب مجاميع النطاقات) ← `worst_quality` (بداية تمريرة التنظيف أولاً باقتراحات المستند نفسه قائمة عمل) ← `normalize()` / `quality()` على الوعاء المُوجّه، بالتكامل مع `cluster()` لتجميع المستندات المتشابهة النطاق و`quality()` لمستند مفرد مُعلّم وتدقيق `unevidenced` (عبر `ARABIC_LETTERS`) للمتخلفين العاريين من الحروف.

## تلخيص المجموعة من نداء واحد

منذ 1.63.0. سطح التوجيه ملخصاتً: ‏`corpus_summarize(texts)` تلخِّص كل مستند بنداء واحد فوق محرّك `ArabicTextSummarizer` الافتراضي الدقيق الذي تعرضه واجهة التلخيص دائماً — صفر انحراف: كل حقل منقول لكل مستند مطابق لـ`summarize(t).to_dict()` (زائد `index`، ناقص النص المرجَع `original_text` — التقرير موجَّه بالمواضع). يحمل التقرير الطبقتين: أحكام `SummaryDoc` لكل مستند بترتيب الإدخال (`index` والملخص الاستخلاصي `summary_text` والجُمل المحفوظة `summary_sentences` مع درجات TF-IDF `sentence_scores` و`original_sentence_count` / `summary_sentence_count` ونسبة الضغط الكلمية `compression_ratio` والكلمات المفاتيح `top_keywords`)، وتجميعات المجموعة — التقسيم الصادق `evidenced` / `unevidenced` (المستند عديم أي حرف عربي يعطي قيم المحتوى الصفرية الافتراضية للمحرّك — ملخصاً فارغاً أو مروراً مباشراً بضغط 0.0 — لا قياساً)، و`mean_compression` مع `compression_std` فوق المستندات ذات الدليل، والضغط المجمّع `corpus_compression_ratio` (إجمالي الكلمات المحفوظة / إجمالي الأصلية — المستندات الطويلة ترجح بنسبة حجمها)، وعددّي الجمل `total_original_sentences` / `total_summary_sentences`، ونقطتا الفرز `most_verbose` / `most_succinct` (قاعدة الفهرس الأسبق، و`None` بلا دليل تلخيص)، والكلمات المفاتيح المهيمنة `dominant_keywords` مرتبة بتواتر المستندات (الكلمة تُحسب مرة لكل مستند؛ والتعادلات للكلمة الأسبق معجمياً؛ والسقف 10) مع توصيات حتمية (غير ذوي الدليل إلى `summarize()`، والمجموعات ذات الجملة الواحدة إلى أدوات مستوى الجملة، والمستند الأكثر إسهاباً دون 0.3 إلى تمريرة تشذيب أو تقسيم، والمجموعة الإيجازية إلى إشارة مباشرة مع فحص `search()`، والكلمة المهيمنة الحاملة من مستندين+ إلى فحص سياق `search(texts, keyword)`). حتمي بالكامل: المجموعة نفسها تعيد `to_json()` متطابقاً بايت-بايت في كل العمليات (مقفل بالاختبارات تحت ثلاث قيم `PYTHONHASHSEED`).

```python
from aranorm import corpus_summarize

report = corpus_summarize([
    "العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. من جد وجد. ومن زرع حصد. النجاح يحتاج صبراً. الصبر مفتاح الفرج.",
    "الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المستمرة على مر العصور. وتتقلص الأسواق وترتفع الأسعار. لكن الأمل يبقى راسخاً عند كثير من الباحثين.",
    "مرحبا",
    "",
])
report.texts_count            # 4
report.evidenced              # 3
report.documents[0].summary_text  # 'العلم نور. يفتح العقل أبواب الفهم.'
report.corpus_compression_ratio   # 0.413
report.mean_compression           # 0.5952
(report.most_verbose, report.most_succinct)  # (0, 2)
report.summary()
# 'Summarization: 4 text(s) — 3 with summarization evidence + 1 without; aggregate compression 0.41; most verbose at index 0.'
```

| الرمز | النوع | العقد |
|---|---|---|
| `corpus_summarize(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `SummaryCorpusReport` (`texts_count` و`documents` و`evidenced` و`unevidenced` و`mean_compression` و`compression_std` و`corpus_compression_ratio` و`total_original_sentences` و`total_summary_sentences` و`most_verbose` و`most_succinct` و`dominant_keywords` و`recommendations` و`summary()`). الـ`str` المفرد أو الأعضاء غير النصية يرفعون `InvalidTextError`؛ والمكرّر الفارغ تقرير صفري صالح |
| `SummaryCorpusAnalyzer` | صنف | المحرّك: ‏`analyze(texts)` — ‏`corpus_summarize(texts).to_dict() == SummaryCorpusAnalyzer().analyze(texts).to_dict()` دائماً |
| `SummaryCorpusReport` / `SummaryDoc` | فئة بيانات | التقرير وحكمه لكل مستند؛ و`SummaryDoc` يحمل كل حقول `summarize(t).to_dict()` ما عدا `original_text` (صفر انحراف) زائد `index` |
| `SUMMARY_KEYWORD_LIMIT` / `VERBOSE_DOC_THRESHOLD` / `LEAN_CORPUS_THRESHOLD` | ثوابت | سقف الكلمات المفاتيح المهيمنة (10) وبوابة الأكثر إسهاباً (0.3) وبوابة المجموعة الإيجازية (0.7)، مصدَّرة من `aranorm.analysis` |
| أمر `aranorm summaryreport -f FILE [--json]` | أمر | مستند واحد لكل سطر (الأسطر الفارغة تُتخطى)؛ نفس حمولة `corpus_summarize()` زائد إعادة `"texts"` في JSON — صفر انحراف |

جولة تلخيص تربط `corpus_summarize()` (إظهار ملخصات كل مستند والقص المجمّع) ← `most_verbose` (بدء التشذيب بالمستند الذي يرميه المستخلص أكثر) ← `summarize(text, max_sentences=N)` للمستندات المسقوفة، مع `search(texts, keyword)` لفحص سياق الكلمة المهيمنة وتدقيق `unevidenced` للمستندات العدمية الحروف.

الدليل الكامل: [corpus_summarize.md](corpus_summarize.md).

---

## التدقيق الإملائي للمجموعة من نداء واحد

منذ 1.64.0. سطح التوجيه إملائياً: ‏`corpus_spelling(texts)` تدقّق إملائياً كل مستند بنداء واحد فوق محرّك `SpellingAnalyzer` الافتراضي الدقيق الذي تعرضه واجهة الإملاء دائماً (جدول قواعد `SpellingProcessor` المتحفّظ الواضح) — صفر انحراف: كل حقل منقول لكل مستند مطابق لـ`analyze_spelling(t).to_dict()` (زائد `index`، ناقص النص المرجَع `original_text` — التقرير موجَّه بالمواضع). يحمل التقرير الطبقتين: أحكام `SpellingDoc` لكل مستند بترتيب الإدخال (`index` والنص المصحَّح `corrected_text` و`total_words` و`spelling_issues_found` / `unique_issues` ونسبة السلامة `correct_ratio` والتصحيحات `corrections` كل واحدة بكلمتها وبديلها وعددها وفئتها واقتراحاتها وتوزيع الفئات `category_distribution` والثقة `confidence`)، وتجميعات المجموعة — التقسيم الصادق `evidenced` / `unevidenced` (المستند عديم أي حرف عربي يعطي قيم المحتوى الصفرية الافتراضية للمحرّك — صفر قضايا ونسبة السلامة الممدّحة 1.0 — لا قياساً)، ومعدل الخطأ على مستوى المجموعة `error_rate` (إجمالي التصحيحات المطبَّقة / إجمالي الكلمات العربية فوق المستندات ذات الدليل — المستندات الطويلة ترجح بنسبة حجمها)، و`mean_correct_ratio` مع `correct_ratio_std` فوق المستندات ذات الدليل، وعددّات `total_words` / `total_issues` / `total_unique_rules` / `distinct_corrections`، و`dominant_corrections` مرتبة بتواتر الحدوث على مستوى المجموعة (الزوج المطبَّق مرتين في مستند واحد يُحسب مرتين؛ التعادل يُحل للزوج الأسبق معجمياً؛ السقف 10)، و`dominant_categories` المجمّع (`hamza` | `waw` | `alef` | `typo` مرتباً بالعدد ثم معجمياً)، ونقطتا الفرز `most_error_prone` / `cleanest` (قاعدة الفهرس الأسبق، و`None` بلا دليل إملائي) مع توصيات حتمية (غير ذوي الدليل إلى `analyze_spelling()`، والمستند الأكثر عرضة للخطأ دون 0.5 إلى تمريرة تصحيح مع أثر `corrected_text` التدقيقي، والزوج الحامل مرتين+ إلى فحص إصلاح في المصدر، والمجموعة النظيفة إلى إشارة جاهزية للنشر). حتمي بالكامل: المجموعة نفسها تعيد `to_json()` متطابقاً بايت-بايت في كل العمليات (مقفل بالاختبارات تحت ثلاث قيم `PYTHONHASHSEED`).

```python
from aranorm import corpus_spelling

report = corpus_spelling([
    "بالزبط الاعلام مسئول مسئولية المشروع.",
    "الاقتصاد يدفع التنمية والافراد يستفيدون.",
    "انسان يتعلم من اخطائه علي مدار الرحله",
    "",
])
report.texts_count            # 4
report.evidenced              # 3
report.documents[0].corrected_text  # 'بالضبط الإعلام مسؤول مسؤولية المشروع.'
report.error_rate             # 0.4118
report.mean_correct_ratio     # 0.5714
(report.most_error_prone, report.cleanest)  # (0, 1)
report.dominant_categories    # {'typo': 3, 'waw': 2, 'alef': 1, 'hamza': 1}
report.summary()
# 'Spelling: 4 text(s) — 3 with spelling evidence + 1 without; error rate 0.4118; most error prone at index 0.'
```

| الرمز | النوع | العقد |
|---|---|---|
| `corpus_spelling(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `SpellingCorpusReport` (`texts_count` و`documents` و`evidenced` و`unevidenced` و`total_words` و`total_issues` و`total_unique_rules` و`distinct_corrections` و`error_rate` و`mean_correct_ratio` و`correct_ratio_std` و`dominant_corrections` و`dominant_categories` و`most_error_prone` و`cleanest` و`recommendations` و`summary()`). الـ`str` المفرد أو الأعضاء غير النصية يرفعون `InvalidTextError`؛ والمكرّر الفارغ تقرير صفري صالح |
| `SpellingCorpusAnalyzer` | صنف | المحرّك: ‏`analyze(texts)` — ‏`corpus_spelling(texts).to_dict() == SpellingCorpusAnalyzer().analyze(texts).to_dict()` دائماً |
| `SpellingCorpusReport` / `SpellingDoc` | فئة بيانات | التقرير وحكمه لكل مستند؛ و`SpellingDoc` يحمل كل حقول `analyze_spelling(t).to_dict()` ما عدا `original_text` (صفر انحراف) زائد `index` |
| `SPELLING_CORRECTION_LIMIT` / `ERROR_PRONE_DOC_THRESHOLD` / `CLEAN_CORPUS_THRESHOLD` | ثوابت | سقف التصحيحات المهيمنة (10) وبوابة الأكثر عرضة للخطأ (0.5) وبوابة المجموعة النظيفة (0.02)، مصدَّرة من `aranorm.analysis` |
| أمر `aranorm spellingreport -f FILE [--json]` | أمر | مستند واحد لكل سطر (الأسطر الفارغة تُتخطى)؛ نفس حمولة `corpus_spelling()` زائد إعادة `"texts"` في JSON — صفر انحراف |

جولة معالجة مسبقة تربط `corpus_spelling()` (إظهار أحكام كل مستند وحمل الأخطاء المجمّع) ← `most_error_prone` (بدء تمريرة التصحيح بالمستند الأكثر احتياجاً مع إبقاء `corrected_text` أثراً تدقيقياً) ← `dominant_corrections` (إصلاح الخطأ المنهجي في المصدر قبل إعادة الإدخال)، مع `search(texts, query)` لتحديد كل مواضع الأزواج المرسومة وتدقيق `unevidenced` للمستندات العدمية الحروف.

الدليل الكامل: [corpus_spelling.md](corpus_spelling.md).

---

## حشو المجموعة من نداء واحد

منذ 1.65.0. سطح التوجيه تحريرياً: ‏`corpus_fillers(texts)` تمسح كل مستند بنداء واحد فوق محرّك `FillerAnalyzer` الافتراضي الدقيق الذي تعرضه واجهة الملمس المعجمي دائماً (معجم الحشو العربي الذي يتجاوز 40 عبارة مطابقاً حرفياً مع تجاهل الحركات ومتنوّعات الألف، زائد نافذة التكرار المعيب ذات الخمس كلمات) — صفر انحراف: كل حقل منقول لكل مستند مطابق لـ`fillers(t).to_dict()` (زائد `index`؛ ونتيجة المحرّك لا تحمل نصاً مرجَعاً فلا يُسقط شيء — والنطاقات تبقى صادقة المصدر: `text[span.start:span.end] == span.text`). يحمل التقرير الطبقتين: أحكام `FillerDoc` لكل مستند بترتيب الإدخال (`index` و`filler_spans` / `repetition_spans` بإزاحاتها الدقيقة و`filler_count` / `repetition_count` و`filler_density` / `repetition_density` و`word_count` والتسمية `clean` / `repetitive` / `filler_heavy`)، وتجميعات المجموعة — التقسيم الصادق `evidenced` / `unevidenced` (البوابة أصلية للمحرّك: المستند بلا كلمة واحدة — فراغ أو مسافات فقط أو ترقيم فقط — يعطي افتراضات الكاشف الصفرية ويُغطّى بـ`unevidenced`، بينما مستندات الأرقام فقط واللاتينية فقط **تُقاس** لأن كلماتها تدخل محرك التكرار إلزاماً)، ومعدل الضوضاء على مستوى المجموعة `noise_rate` (إجمالي إصابات الحشو + إجمالي التكرارات المعيبة / إجمالي الكلمات فوق المستندات ذات الدليل — المستندات الطويلة ترجح بنسبة حجمها)، و`mean_filler_density` / `mean_repetition_density` مع مدّيهما population فوق المستندات ذات الدليل، وعدّادات `total_words` / `total_fillers` / `total_repetitions`، و`dominant_fillers` / `dominant_repetitions` مرتبة بتواتر الحدوث على مستوى المجموعة على الصيغة المُوحَّدة لدى المحرّك (متنوّعات الحركات تُحسب معاً؛ التعادل يُحل للمدخل الأسبق معجمياً؛ السقف 10)، و`label_distribution` المجمّع بالترتيب الشديد الثابت (`clean` | `repetitive` | `filler_heavy` ومجموعه دائماً `evidenced`)، ونقطتا الفرز `most_padded` / `cleanest` (أعلى / أدنى كثافة ضوضاء مركّبة؛ قاعدة الفهرس الأسبق، و`None` بلا دليل حشو) مع توصيات حتمية (غير ذوي الدليل إلى `fillers()`، والمستند الأكثر حشواً عند 0.10 فأكثر إلى تمريرة تقليم مع نطاقاته أثراً تدقيقياً، والعبارة الحاملة مرتين+ إلى فحص إصلاح في المصدر، والكلمة المتكررة مرتين+ إلى إعادة كتابة، والمجموعة النظيفة إلى إشارة جاهزية للنشر). حتمي بالكامل: المجموعة نفسها تعيد `to_json()` متطابقاً بايت-بايت في كل العمليات (مقفل بالاختبارات تحت ثلاث قيم `PYTHONHASHSEED`).

```python
from aranorm import corpus_fillers

report = corpus_fillers([
    "في الحقيقة هذا الموضوع في الحقيقة ضعيف.",
    "أعجبني الكتاب كثير كثير.",
    "العلم نور والعمل ثمرة النجاح.",
    "",
])
report.texts_count            # 4
report.evidenced              # 3
report.documents[0].label     # 'filler_heavy'
report.noise_rate             # 0.1875
report.mean_filler_density    # 0.0952
(report.most_padded, report.cleanest)  # (0, 2)
report.dominant_fillers       # ['في الحقيقة']
report.dominant_repetitions   # ['كثير']
report.label_distribution     # {'clean': 1, 'repetitive': 1, 'filler_heavy': 1}
report.summary()
# 'Fillers: 4 text(s) — 3 with filler evidence + 1 without; noise rate 0.1875; most padded at index 0.'
```

| الرمز | النوع | العقد |
|---|---|---|
| `corpus_fillers(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `FillerCorpusReport` (`texts_count` و`documents` و`evidenced` و`unevidenced` و`total_words` و`total_fillers` و`total_repetitions` و`noise_rate` و`mean_filler_density` و`filler_density_std` و`mean_repetition_density` و`repetition_density_std` و`dominant_fillers` و`dominant_repetitions` و`label_distribution` و`most_padded` و`cleanest` و`recommendations` و`summary()`). الـ`str` المفرد أو الأعضاء غير النصية يرفعون `InvalidTextError`؛ والمكرّر الفارغ تقرير صفري صالح |
| `FillerCorpusAnalyzer` | صنف | المحرّك: ‏`analyze(texts)` — ‏`corpus_fillers(texts).to_dict() == FillerCorpusAnalyzer().analyze(texts).to_dict()` دائماً |
| `FillerCorpusReport` / `FillerDoc` | فئة بيانات | التقرير وحكمه لكل مستند؛ و`FillerDoc` يحمل كل حقول `fillers(t).to_dict()` (صفر انحراف — المحرّك لا يُعيد شيئاً) زائد `index` |
| `FILLER_REPORT_LIMIT` / `PADDED_DOC_THRESHOLD` / `CLEAN_CORPUS_THRESHOLD` / `LABEL_ORDER` | ثوابت | سقف المداخل المهيمنة (10) وبوابة الأكثر حشواً (0.10، بوابة filler_heavy الخاصة بالمحرّك نفسه) وبوابة المجموعة النظيفة (0.02، مشتركة مع الإملاء) والترتيب الشديد الثابت للتسميات، مصدَّرة من `aranorm.analysis` |
| أمر `aranorm fillersreport -f FILE [--json]` | أمر | مستند واحد لكل سطر (الأسطر الفارغة تُتخطى)؛ نفس حمولة `corpus_fillers()` زائد إعادة `"texts"` في JSON — صفر انحراف |

جولة تحريرية تربط `corpus_fillers()` (إظهار أحكام كل مستند وحمل الضوضاء المجمّع) ← `most_padded` (بدء تمريرة التقليم بالمستند الأكثر احتياجاً مع إبقاء نطاقاته أثراً تدقيقياً) ← `dominant_fillers` / `dominant_repetitions` (إصلاح عبارة الحشو المنهجية أو الكلمة المتكررة في المصدر قبل إعادة الإدخال)، مع `search(texts, query)` لتحديد كل مواضع العبارات المرسومة وتدقيق `unevidenced` للمستندات العدمية الكلمات.

الدليل الكامل: [corpus_fillers.md](corpus_fillers.md).

---

## المفردات الدخيلة للمجموعة من نداء واحد

منذ 1.66.0. سطح التوجيه اللغوي: ‏`corpus_loanwords(texts)` تمسح كل مستند بنداء واحد فوق محرّك `LoanwordAnalyzer` الافتراضي الدقيق الذي تعرضه واجهة الملمس المعجمي دائماً (معجم المعرّبات المنتقى مطابقاً مع تجلد البواقل الملتصقة — إصلاح المُجلِّدة في 1.66.0 يحفظ أول صوت من الجذع بعد التعريف، فـ`الكمبيوتر` / `اللابتوب` / `الفيديو` / `الكوبون` / `الفيسبوك` ورأس `لل` المُدمج في `للتليفون` يطابقون الآن — زائد ماسح المدافع اللاتينية لتبديل اللغة وأسماء العلامات والروابط) — صفر انحراف: كل حقل منقول لكل مستند مطابق لـ`loans(t).to_dict()` (زائد `index` والتقسيمين المشتقين `loanword_spans` / `latin_spans`؛ ونتيجة المحرّك لا تحمل نصاً مرجَعاً فلا يُسقط شيء — والنطاقات تبقى صادقة المصدر: `text[span.start:span.end] == span.text`). يحمل التقرير الطبقتين: أحكام `LoanwordDoc` لكل مستند بترتيب الإدخال (`index` والتقسيمان بإزاحاتهما الدقيقة و`loanword_count` / `latin_count` و`loanword_ratio` / `latin_ratio` / `foreign_density` و`samples` القاموسية المُجمَّعة و`word_count` والتسمية `pure_arabic` / `loanwords` / `mixed`)، وتجميعات المجموعة — التقسيم الصادق `evidenced` / `unevidenced` (البوابة أصلية للمحرّك: المستند بلا رمز واحد — فراغ أو مسافات فقط أو ترقيم فقط — يعطي افتراضات الكاشف الصفرية ويُغطّى بـ`unevidenced`، بينما مستندات الأرقام فقط واللاتينية فقط **تُقاس** لأن رموزها تدخل الكاشف إلزاماً؛ والمستند اللاتيني البحت يحقق قراءة حقيقية `latin_ratio == 1.0`)، والحمل الأجنبي على مستوى المجموعة `foreign_load` (إجمالي إصابات المعرّبة + إجمالي المدافع اللاتينية / إجمالي الكلمات فوق المستندات ذات الدليل — المستندات الطويلة ترجح بنسبة حجمها)، و`mean_loanword_ratio` / `mean_latin_ratio` / `mean_foreign_density` مع مداها population فوق المستندات ذات الدليل، وعدّادات `total_words` / `total_loanwords` / `total_latin`، و`dominant_loanwords` مرتبة بتواتر الحدوث على مستوى المجموعة على الصيغة القاموسية المُجمَّعة (البواقل تُجلَّد وألِف الهمزات توحَّد؛ التعادل يُحل للصيغة الأسبق معجمياً؛ السقف 10) و`dominant_latin` على السطح الصغير، و`label_distribution` المجمّع بالترتيب الشديد الثابت (`pure_arabic` | `loanwords` | `mixed` ومجموعه دائماً `evidenced`)، ونقطتا الفرز `most_foreign` / `purest` (أعلى / أدنى كثافة أجنبية؛ قاعدة الفهرس الأسبق، و`None` بلا دليل) مع توصيات حتمية (غير ذوي الدليل إلى `loans()`، والمستند الأكثر دخيلة عند 0.15 فأكثر إلى تمريرة مراجعة مع نطاقاته أثراً تدقيقياً، والمعرّبة الحاملة مرتين+ إلى نقل صوتي أو استبدال في المصدر، والمدافع الحاملة مرتين+ إلى تحديد صياغة ثابتة، والمجموعة النظيفة إلى إشارة جاهزية للنشر). حتمي بالكامل: المجموعة نفسها تعيد `to_json()` متطابقاً بايت-بايت في كل العمليات (مقفل بالاختبارات تحت ثلاث قيم `PYTHONHASHSEED`).

```python
from aranorm import corpus_loanwords

report = corpus_loanwords([
    "اتصل بي على التليفون وأرسل الإيميل.",
    "العلم نور والعمل ثمرة النجاح.",
    "زوروا موقعنا على https://example.com مباشرة.",
    "",
])
report.texts_count            # 4
report.evidenced              # 3
report.documents[0].label     # 'loanwords'
report.foreign_load           # 0.2222
report.mean_foreign_density   # 0.2063
(report.most_foreign, report.purest)   # (0, 1)
report.dominant_loanwords     # ['ايميل', 'تليفون']
report.dominant_latin         # ['example.com', 'https']
report.label_distribution     # {'pure_arabic': 1, 'loanwords': 1, 'mixed': 1}
report.summary()
# 'Loanwords: 4 text(s) — 3 with foreign-vocabulary evidence + 1 without; foreign load 0.2222; most foreign at index 0.'
```

| الرمز | النوع | العقد |
|---|---|---|
| `corpus_loanwords(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `LoanwordCorpusReport` (`texts_count` و`documents` و`evidenced` و`unevidenced` و`total_words` و`total_loanwords` و`total_latin` و`foreign_load` و`mean_loanword_ratio` و`loanword_ratio_std` و`mean_latin_ratio` و`latin_ratio_std` و`mean_foreign_density` و`foreign_density_std` و`dominant_loanwords` و`dominant_latin` و`label_distribution` و`most_foreign` و`purest` و`recommendations` و`summary()`). الـ`str` المفرد أو الأعضاء غير النصية يرفعون `InvalidTextError`؛ والمكرّر الفارغ تقرير صفري صالح |
| `LoanwordCorpusAnalyzer` | صنف | المحرّك: ‏`analyze(texts)` — ‏`corpus_loanwords(texts).to_dict() == LoanwordCorpusAnalyzer().analyze(texts).to_dict()` دائماً |
| `LoanwordCorpusReport` / `LoanwordDoc` | صنف بيانات | التقرير وحكمه لكل مستند؛ و`LoanwordDoc` تحمل كل حقول `loans(t).to_dict()` (صفر انحراف — المحرّك لا يعيد شيئاً) زائد `index` والتقسيمين المشتقين |
| `LOANWORD_REPORT_LIMIT` / `FOREIGN_DOC_THRESHOLD` / `CLEAN_CORPUS_THRESHOLD` / `LOANWORD_LABEL_ORDER` | ثوابت | سقف المهيمنين (10)، وبوابة الفرز الأكثر دخيلة (0.15، قيمة الحمل الثقيل المعلنة عند المحرّك)، وبوابة النظافة المشتركة (0.02، مشتركة مع الإملاء والحشو)، والترتيب الشديد القانوني للتسميات، وكلها مُصدَّرة من `aranorm.analysis` |
| أمر CLI ‏`aranorm loansreport -f FILE [--json]` | أمر | مستند واحد لكل سطر (الأسطر الفارغة تُتجاهل)؛ والحمولة نفسها التي ينتجها `corpus_loanwords()` زائد صدى `"texts"` في JSON — صفر انحراف |

تمريرة لغوية نموذجية تسلسل `corpus_loanwords()` (إظهار الأحكام لكل مستند والحمل الأجنبي للمجموعة) ← `most_foreign` (ابدأ تمريرة المراجعة بالمستند الأحوج، وحافظ على نطاقاته أثراً تدقيقياً) ← `dominant_loanwords` / `dominant_latin` (حدد صياغة ثابتة لاستعارة منظمة أو إدراج لاتيني قبل إعادة الإدخال)، بالتكوين مع `loans(text)` على الفهارس المُفرزة لأثر التدقيق بالنطاقات وتدقيق `unevidenced` للمتأخرين عديمي الرموز.

الدليل الكامل: [corpus_loanwords.md](corpus_loanwords.md).


---

## اشتقاق الجذور للمجموعة من نداء واحد

منذ 1.67.0. سطح التوجيه اللغوي للملمس الاشتقاقي: ‏`corpus_roots(texts)` تصف ملمس الاشتقاق الجذري الثلاثي لكل مستند بنداء واحد فوق محرّك `RootDensityAnalyzer` الافتراضي الدقيق الذي عرّفته حزمة الملمس المعجمي دائماً (المستخرج الجذري الحتمي المطابِق للأنماط المدمج في `aranorm.utils.root_extractor`) — صفر انحراف: كل حقل منقول لكل مستند متطابق مع `roots(t).to_dict()` (`root_count` و`unique_roots` و`hapax_ratio` و`top_root` و`diversity_index` و`label`). يحمل التقرير الطبقتين: أحكام `RootDoc` لكل مستند بترتيب الإدخال (مع `index` ومساعد `headline()`) وتجميعات المجموعة — الانقسام الصادق `evidenced`/`unevidenced` (البوابة أصلية ومشتركة: يُرجع المحلل قيمته الافتراضية الصفرية عند فحص أقل من `ROOT_MIN_WORDS == 3` كلمة محتوى، فتُغطّى المستندات الفارغة والستوب-ووردية والأرقام فقط واللاتينية فقط بـ`unevidenced` وليست قياساً أبداً)، والمفردات الاشتقاقية `corpus_unique_roots` فوق `total_examined`، وعائلة `mean_unique_roots`/`unique_roots_std` و`mean_hapax_ratio`/`hapax_ratio_std` و`mean_diversity`/`diversity_std` فوق ذوي الدليل، وجدول `dominant_roots` (`root`/`occurrences`/`documents`) بترتيب الحدوث عبر المجموعة والتعادل المعجمي (السقف `ROOT_REPORT_LIMIT == 10` — يعاد تيار الحدوث عبر خط أنابيب المحرّك نفسه بعوناته الخاصة فلا يمكن للجدول أن يخالف الأحكام الفردية)، و`label_distribution` بالترتيب الشديد الثابت (`root_rich` | `moderate` | `sparse` ومجموعها `evidenced` دائماً)، ونقطتا الفرز `richest`/`most_repetitive` (أعلى/أدنى مؤشر تنوع؛ قاعدة الفهرس الأسبق؛ `None` عند غياب الدليل) مع `recommendations` حتمية (غير ذوي الدليل إلى `roots()`، والأغنى تسميةً نقطة البداية الأدبية، والأكثر قالبية دون `REPETITIVE_DIVERSITY_THRESHOLD == 0.3` إلى فحص قالبية، والجذر الحامل مرتين+ إلى فحص العائلة الاشتقاقية، والمجموعة الغنية إلى إشارة جاهزية للنشر). حتمي بالكامل: المجموعة نفسها تعطي `to_json()` مطابقاً بايت-بايت في كل عملية.

```python
from aranorm import corpus_roots

report = corpus_roots([
    "يكتب الكاتب كتاباً ويقرأ القارئ قراءة",
    "العلم نور والعمل ثمرة النجاح.",
    "المدرسة نظيفة والحديقة واسعة",
])
report.texts_count            # 3
report.evidenced              # 3
report.corpus_unique_roots    # 11
report.total_examined         # 15
report.mean_diversity         # 0.9283
(report.richest, report.most_repetitive)   # (1, 0)
report.dominant_roots[0]      # {'root': 'كتب', 'occurrences': 2, 'documents': 1}
report.label_distribution     # {'root_rich': 3}
```

| الرمز | النوع | العقد |
|---|---|---|
| `corpus_roots(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `RootCorpusReport` (`texts_count`، `documents`، `evidenced`، `unevidenced`، `total_examined`، `corpus_unique_roots`، `mean_unique_roots`، `unique_roots_std`، `mean_hapax_ratio`، `hapax_ratio_std`، `mean_diversity`، `diversity_std`، `dominant_roots`، `label_distribution`، `richest`، `most_repetitive`، `recommendations`، `summary()`). النص المفرد أو الأعضاء غير النصية ترفع `InvalidTextError`؛ والمكرر الفارغ تقرير صفري صالح |
| `RootCorpusAnalyzer` | صنف | المحرّك: `analyze(texts)` — ‏`corpus_roots(texts).to_dict() == RootCorpusAnalyzer().analyze(texts).to_dict()` دائماً |
| `RootCorpusReport` / `RootDoc` | فئة بيانات | التقرير وحكمه لكل مستند؛ ‏`RootDoc` يحمل كل حقول `roots(t).to_dict()` (صفر انحراف) مع `index` |
| `ROOT_REPORT_LIMIT` / `ROOT_MIN_WORDS` / `REPETITIVE_DIVERSITY_THRESHOLD` / `ROOT_LABEL_ORDER` | ثوابت | سقف المهيمنين (10)، وبوابة الدليل الأصلية (3، مربوطة بـ`RootDensityAnalyzer().minimum_words`)، وبوابة توجيه القالبية (0.3، مربوطة بـ`root_sparse_threshold`)، والترتيب الشديد الثابت — مُصدَّرة من `aranorm.analysis` |
| أمر CLI ‏`aranorm rootsreport -f FILE [--json]` | أمر | مستند واحد لكل سطر (الأسطر الفارغة تُتخطى)؛ الحمولة نفسها مع صدى `"texts"` في JSON — صفر انحراف |

تمريرة تحريرية نموذجية تسلسل `corpus_roots()` (إظهار الأحكام والملمس) → `richest` (حيث يسكن الاتساع الأدبي) → `most_repetitive` (فحص القالبية دون بوابة 0.3) → `dominant_roots` (قرر هل عائلة الجذر الحاملة مرتين+ تشديد مقصود أم عادة صياغة)، مع `roots(text)` على الفهارس المفرزة للتدقيق الفردي.

الدليل الكامل: [corpus_roots.md](corpus_roots.md).

---

## التعابير الثابتة للمجموعة من نداء واحد

منذ 1.67.0. سطح التوجيه السجلي للتعبيرات الثابتة: ‏`corpus_idioms(texts)` تكشف التعابير الاصطلاحية والتعبيرات الثابتة في كل مستند بنداء واحد فوق محرّك `IdiomAnalyzer` الافتراضي الدقيق الذي عرّفته حزمة مقاييس النص دائماً (المعجم المنتقى للتعبيرات الثابتة بمطابقة متسامحة مع المتغيرات — «ان شاء الله» بلا همزة تعبير ثابت لا خطأ إملائي) — صفر انحراف: كل حقل منقول لكل مستند يُقاس متطابق مع `idioms(t)` (النطاقات `IdiomSpan` القابلة للعنونة بالإزاحة صادقة المصدر `text[span.start:span.end] == span.text`، و`idiom_count`، و`unique_idioms` بترتيب أول ظهور، والفئات؛ ويُسقط `original_text` المرجَع عمداً — التقرير معنون بالموضع لا بالنص، العقيدة نفسها مثل `LoanwordDoc`). يحمل التقرير الطبقتين: أحكام `IdiomDoc` لكل مستند بترتيب الإدخال (مع `index` ومساعد `headline()`) وتجميعات المجموعة — الانقسام الصادق `evidenced`/`unevidenced` (البوابة أصلية: يتخطى الكاشف المستندات البيضاء — فارغة أو مسافات فقط — فتُغطى بـ`unevidenced`، بينما كل مستند غير أبيض **يُقاس**؛ قراءة `idiom_count == 0` قراءة صفرية حقيقية ومستندات الترقيم فقط تُقاس كذلك)، و`total_idioms` فوق `docs_with_idioms`، وعائلة `mean_idiom_count`/`idiom_count_std` فوق ذوي الدليل، و`dominant_idioms` بالصيغة القاموسية القياسية بترتيب الحدوث (التعادل للصيغة الأسبق معجمياً؛ السقف `IDIOM_REPORT_LIMIT == 10`)، و`category_distribution` المجمّع بترتيب العدّ تنازلياً والتعادل المعجمي، ونقطتا الفرز `most_idiomatic`/`plainest` (أعلى/أدنى عدّ؛ قاعدة الفهرس الأسبق؛ `None` عند غياب الدليل) مع `recommendations` حتمية (المجموعات البيضاء إلى `idioms()`، وغير ذوي الدليل إلى `idioms()`، والمستند الحامل 3+ تعابير (`HEAVY_IDIOM_DOC_THRESHOLD`) إلى مراجعة سجل مع نطاقاته أثراً تدقيقياً، والصيغة الحاملة مرتين+ (`BOILERPLATE_IDIOM_THRESHOLD`) إلى قرار تحريري، والمجموعة عديمة التعابير إلى تأكيد سجل رسمي، والفئة المهيمنة مساراً للتدقيق). حتمي بالكامل: المجموعة نفسها تعطي `to_json()` مطابقاً بايت-بايت في كل عملية. الرفيق الموثَّق للتدقيق الإملائي: التعابير ليست أخطاء إملائية — `IdiomAnalyzer.is_idiom_covered` هو ما تستخدمه خطوط التدقيق لإسكات الإنذارات الكاذبة، فتُقرأ المجموعة كثيفة التعابير مع تمريرة `corpus_spelling()` معاً؛ نطاقات التعابير تسمي بالضبط الإزاحات التي يتجاوزها التدقيق الإملائي.

```python
from aranorm import corpus_idioms

report = corpus_idioms([
    "إن شاء الله سافر غداً على أي حال",
    "العلم نور والعمل ثمرة النجاح.",
    "إن شاء الله يوفقهم في النهاية",
])
report.texts_count            # 3
report.evidenced              # 3
(report.total_idioms, report.docs_with_idioms)   # (4, 2)
report.mean_idiom_count       # 1.3333
report.dominant_idioms        # ['إن شاء الله', 'على أي حال', 'في النهاية']
report.category_distribution  # {'دعاء': 2, 'استدراك': 1, 'زمن': 1}
(report.most_idiomatic, report.plainest)   # (0, 1)
```

| الرمز | النوع | العقد |
|---|---|---|
| `corpus_idioms(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `IdiomCorpusReport` (`texts_count`، `documents`، `evidenced`، `unevidenced`، `total_idioms`، `mean_idiom_count`، `idiom_count_std`، `dominant_idioms`، `category_distribution`، `docs_with_idioms`، `most_idiomatic`، `plainest`، `recommendations`، `summary()`). النص المفرد أو الأعضاء غير النصية ترفع `InvalidTextError`؛ والمكرر الفارغ تقرير صفري صالح |
| `IdiomCorpusAnalyzer` | صنف | المحرّك: `analyze(texts)` — ‏`corpus_idioms(texts).to_dict() == IdiomCorpusAnalyzer().analyze(texts).to_dict()` دائماً |
| `IdiomCorpusReport` / `IdiomDoc` | فئة بيانات | التقرير وحكمه لكل مستند؛ ‏`IdiomDoc` يحمل كل حقول قياس `idioms(t)` (صفر انحراف — النص المرجَع خارجه) مع `index` |
| `IDIOM_REPORT_LIMIT` / `HEAVY_IDIOM_DOC_THRESHOLD` / `BOILERPLATE_IDIOM_THRESHOLD` | ثوابت | سقف المهيمنين (10)، وبوابة التوجيه للثقل النمطي (3)، وبوابة القولبة (2) — مُصدَّرة من `aranorm.analysis` |
| أمر CLI ‏`aranorm idiomsreport -f FILE [--json]` | أمر | مستند واحد لكل سطر (الأسطر الفارغة تُتخطى)؛ الحمولة نفسها مع صدى `"texts"` في JSON — صفر انحراف |

تمريرة تدقيق سجلي نموذجية تسلسل `corpus_idioms()` (إظهار الأحكام والحمل الاصطلاحي) → `most_idiomatic` (ابدأ المراجعة حيث تتركز النبرة غير الرسمية) → `dominant_idioms` (قرر سياسة تحريرية للصيغة القولبية الحاملة مرتين+) → `corpus_spelling()` (شغّل التدقيق الإملائي بنطاقات التعابير قائمة تجاوز)، مع `idioms(text)` على الفهارس المفرزة للتدقيق الفردي بالنطاقات.

الدليل الكامل: [corpus_idioms.md](corpus_idioms.md).


### تواريخ المجموعة من نداء واحد (منذ 1.68.0)

منذ 1.68.0. سطح توجيه تدقيق الحقائق للتغطية الزمنية: ‏`corpus_dates(texts)` تستخرج كل تاريخ تقويمي من كل مستند بنداء واحد فوق محرّك `DateAnalyzer` الافتراضي الدقيق الذي عرّفته حزمة الإشارات الملموسة دائماً (كشف هجري وميلادي ورقمي بتحويل جدولي) — صفر انحراف: كل حقل منقول لكل مستند متطابق مع `dates(t)` لكل مستند يُقاس (`DateResult` لا يحمل نصاً معاداً فانتقل سطح القياس كاملاً — سجلات `dates` الموفَّقة بالإزاحات صادقة المصدر `text[span.start:span.end] == span.raw` مع `raw`/`kind`/`day`/`month`/`year`/`month_name`/`gregorian_iso`/`hijri_iso`/`note`، والعدّادات لكل نوع، و`calendars` المتميزة مرتبة، ومفردات `years`، وتيار `iso_dates`، و`word_count`). يحمل التقرير الطبقتين: أحكام `DateDoc` لكل مستند بترتيب الإدخال (مع `index` ومساعد `headline()` وعلم `mixed_calendar()`) وتجميعات المجموعة — الانقسام الصادق `evidenced`/`unevidenced` (البوابة أصلية: يختصر المستخرج المستندات البيضاء — فارغة أو مسافات فقط — فتُغطى بـ`unevidenced`، بينما كل مستند غير أبيض **يُقاس**؛ قراءة `date_count == 0` قراءة صفرية حقيقية ومستندات الترقيم فقط تُقاس كذلك)، و`total_dates` فوق المستندات الحاملة `docs_with_dates`، وعائلة `mean_date_count`/`date_count_std` فوق ذوي الدليل، و`calendar_distribution` المجمّع بترتيب العدّ تنازلياً والتعادل المعجمي، وجدول `dominant_years` (`year`/`occurrences`) بترتيب الحدوث عبر المجموعة والتعادل للسنة الأسبق (السقف `DATE_REPORT_LIMIT == 10`)، ونافذة التغطية الزمنية `earliest_year`/`latest_year`، ونقطتا الفرز `most_dated`/`least_dated` (أعلى/أدنى عدّ تواريخ؛ قاعدة الفهرس الأسبق؛ `None` عند غياب الدليل) مع `recommendations` حتمية (المجموعات البيضاء إلى `dates()`، وغير ذوي الدليل إلى `dates()`، والمستند الحامل 3+ تواريخ (`HEAVY_DATE_DOC_THRESHOLD`) إلى مراجعة التدقيق الزمني، ونوع التقويم المهيمن مساراً لتدقيق التقويم، والسنة الحاملة 3+ مرات إلى قرار سياسة النطاق الزمني، والمجموعة عديمة التواريخ إلى ملاحظة تأكيد، والمستندات الممتزجة هجرياً وميلادياً إلى تدقيق محاذاة التحويل مع ملاحظة المحرّك ±1 يوم). حتمي بالكامل: المجموعة نفسها تعطي `to_json()` مطابقاً بايت-بايت في كل عملية.

```python
from aranorm import corpus_dates

report = corpus_dates([
    "غادر يوم 15/3/2024 إلى الرياض، وعاد في 20 مارس 2024 بعد أسبوع.",
    "العلم نور والعمل ثمرة النجاح.",
    "بدايةً في 1445/9/10 هـ تُفتح التسجيلات، وتنتهي في 30 أبريل 2024.",
])
report.texts_count            # 3
report.evidenced              # 3
(report.total_dates, report.docs_with_dates)   # (4, 2)
report.mean_date_count        # 1.3333
report.calendar_distribution  # {'gregorian': 2, 'numeric': 2}
report.dominant_years         # [{'year': 2024, 'occurrences': 3}, {'year': 1445, 'occurrences': 1}]
(report.earliest_year, report.latest_year)   # (1445, 2024)
(report.most_dated, report.least_dated)   # (0, 1)
```

| الرمز | النوع | العقد |
|---|---|---|
| `corpus_dates(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `DateCorpusReport` (`texts_count`، `documents`، `evidenced`، `unevidenced`، `total_dates`، `docs_with_dates`، `mean_date_count`، `date_count_std`، `calendar_distribution`، `dominant_years`، `earliest_year`، `latest_year`، `most_dated`، `least_dated`، `recommendations`، `summary()`). النص المفرد أو الأعضاء غير النصية ترفع `InvalidTextError`؛ والمكرر الفارغ تقرير صفري صالح |
| `DateCorpusAnalyzer` | صنف | المحرّك: `analyze(texts)` — ‏`corpus_dates(texts).to_dict() == DateCorpusAnalyzer().analyze(texts).to_dict()` دائماً |
| `DateCorpusReport` / `DateDoc` | فئة بيانات | التقرير وحكمه لكل مستند؛ ‏`DateDoc` يحمل كل حقول قياس `dates(t)` (صفر انحراف — لا يوجد نص مرجَع أصلاً) مع `index` و`headline()` و`mixed_calendar()` |
| `DATE_REPORT_LIMIT` / `HEAVY_DATE_DOC_THRESHOLD` | ثوابت | سقف السنوات المهيمنة (10)، وبوابة التوجيه لكثافة البيانات (3) — مُصدَّرة من `aranorm.analysis` |
| أمر CLI ‏`aranorm datesreport -f FILE [--json]` | أمر | مستند واحد لكل سطر (الأسطر الفارغة تُتخطى)؛ الحمولة نفسها مع صدى `"texts"` في JSON — صفر انحراف |

تمريرة تدقيق حقائق نموذجية تسلسل `corpus_dates()` (إظهار الأحكام ومزيج التقويمات) → `most_dated` (ابدأ التدقيق حيث تتكتل الادعاءات القابلة للتحقق) → `dominant_years` (قرر سياسة النطاق الزمني للتغطية الاستعادية) → توصية التقويم الممزوج (تحقق من محاذاة هجري/ميلادي مقابل تقويم مدني)، مع `dates(text)` على الفهارس المفرزة للتدقيق الفردي بالسجلات.

الدليل الكامل: [corpus_dates.md](corpus_dates.md).


### بلاغة المجموعة من نداء واحد (منذ 1.68.0)

منذ 1.68.0. سطح توجيه التدقيق الأسلوبي للملمس البلاغي: ‏`corpus_figurative(texts)` تكشف الصور البلاغية في كل مستند بنداء واحد فوق محرّك `FigurateAnalyzer` الافتراضي الدقيق الذي عرّفته حزمة البلاغة دائماً (كشف قواعدي للتشبيه والطباق والترادف والتكرار) — صفر انحراف: كل حقل منقول لكل مستند متطابق مع `figurate(t)` لكل مستند يُقاس (الوقائع الموفَّقة بالإزاحات تبقى صادقة المصدر؛ وصدى `traces` الإعدادي مُسقَط عمداً — التقرير معنون بالموضع لا بالنص). يحمل التقرير الطبقتين: أحكام `FigurativeDoc` لكل مستند بترتيب الإدخال (مع `index` ومساعدَي `headline()` و`figure_count()`) وتجميعات المجموعة — الانقسام الصادق `evidenced`/`unevidenced` (البوابة أصلية: يعيد الكاشف قيمته الصفرية للمستندات البيضاء — فارغة أو مسافات فقط — فتُغطى بـ`unevidenced`، بينما كل مستند غير أبيض **يُقاس**؛ قراءة صفر `figure_index` قراءة صفرية حقيقية ومستندات الترقيم فقط تُقاس كذلك)، و`total_figures` فوق المستندات الحاملة `docs_with_figures`، وعائلة `mean_figure_index`/`figure_index_std` فوق ذوي الدليل، و`figure_distribution` المجمّع (simile/tibaq/taraduf/takrir) بترتيب العدّ تنازلياً والتعادل المعجمي، و`label_distribution` بالترتيب الثرائي الثابت (plain → moderate → rich ومجموعها `evidenced` دائماً)، ونقطتا الفرز `most_figurative`/`most_literal` (أعلى/أدنى مؤشر صور؛ قاعدة الفهرس الأسبق؛ `None` عند غياب الدليل) مع `recommendations` حتمية (المجموعات البيضاء إلى `figurate()`، وغير ذوي الدليل إلى `figurate()`، والمستند الحامل 3+ صور (`HEAVY_FIGURE_DOC_THRESHOLD`) إلى مراجعة أسلوبية، وعائلة الصور المهيمنة مساراً للتدقيق الأسلوبي، والمجموعة عديمة الصور إلى تأكيد سجل مُجرد، والمستندات `rich` مدخلاً للمراجعة الأدبية الشمولية). حتمي بالكامل: المجموعة نفسها تعطي `to_json()` مطابقاً بايت-بايت في كل عملية. التعابير ليست صوراً بلاغية — اقرأ مع `corpus_idioms()` لطبقة التعابير الثابتة.

```python
from aranorm import corpus_figurative

report = corpus_figurative([
    "كالسهم ينطلق الصبر عناد البعوض والعلم نور والجهل ظلام",
    "العلم نور والعمل ثمرة النجاح.",
])
report.texts_count            # 2
report.evidenced              # 2
(report.total_figures, report.docs_with_figures)   # (2, 1)
report.mean_figure_index      # 0.1575
report.figure_distribution    # {'simile': 1, 'tibaq': 1}
report.label_distribution     # {'plain': 1, 'moderate': 1}
(report.most_figurative, report.most_literal)   # (0, 1)
```

| الرمز | النوع | العقد |
|---|---|---|
| `corpus_figurative(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `FigurativeCorpusReport` (`texts_count`، `documents`، `evidenced`، `unevidenced`، `total_figures`، `docs_with_figures`، `mean_figure_index`، `figure_index_std`، `figure_distribution`، `label_distribution`، `most_figurative`، `most_literal`، `recommendations`، `summary()`). النص المفرد أو الأعضاء غير النصية ترفع `InvalidTextError`؛ والمكرر الفارغ تقرير صفري صالح |
| `FigurativeCorpusAnalyzer` | صنف | المحرّك: `analyze(texts)` — ‏`corpus_figurative(texts).to_dict() == FigurativeCorpusAnalyzer().analyze(texts).to_dict()` دائماً |
| `FigurativeCorpusReport` / `FigurativeDoc` | فئة بيانات | التقرير وحكمه لكل مستند؛ ‏`FigurativeDoc` يحمل كل حقول قياس `figurate(t)` (صفر انحراف — صدى `traces` وحده خارجه) مع `index` و`headline()` و`figure_count()` |
| `FIGURE_LABEL_ORDER` / `HEAVY_FIGURE_DOC_THRESHOLD` | ثوابت | الترتيب الثرائي الثابت (`plain`، `moderate`، `rich`)، وبوابة التوجيه للثقل الأسلوبي (3) — مُصدَّرة من `aranorm.analysis` |
| أمر CLI ‏`aranorm figuratereport -f FILE [--json]` | أمر | مستند واحد لكل سطر (الأسطر الفارغة تُتخطى)؛ الحمولة نفسها مع صدى `"texts"` في JSON — صفر انحراف |

تمريرة تدقيق أسلوبي نموذجية تسلسل `corpus_figurative()` (إظهار الأحكام ومزيج الصور) → `most_figurative` (ابدأ المراجعة حيث يتركز السجل الرفيع) → `figure_distribution` (وجّه التدقيق إلى عائلة الصور المهيمنة) → `label_distribution` (قرر هل تُقرأ المجموعة أدبية أم إيحائية)، مع `figurate(text)` على الفهارس المفرزة للتدقيق الفردي بالوقائع.

الدليل الكامل: [corpus_figurative.md](corpus_figurative.md).


### التكميم العددي للمجموعة من نداء واحد (منذ 1.69.0)

منذ 1.69.0. سطح توجيه مكتب البيانات للتكميم: ‏`corpus_numbers(texts)` يحصي الدليل العددي في كل مستند بنداء واحد فوق محرّك `NumericAnalyzer` الافتراضي الدقيق الذي عرّفته حزمة الإشارات الملموسة دائماً (كشف الأرقام الغربية والعربية-الهندية والمكتوبة والنسب والعملات والوقت والترتيبية) — صفر انحراف: كل حقل منقول لكل مستند متطابق مع `numbers(t)` لكل مستند يُقاس (`NumericResult` لا يحمل نصاً معاداً فانتقل سطح القياس كاملاً — المقاطع `spans` الموفَّقة بالإزاحات صادقة المصدر `text[span.start:span.end] == span.text` مع مقطع واحد لكل جريمة أرقام غربية بأي طول منذ إصلاح صدق الجرائم الرقمية في 1.69.0: كان النمط القديم يقسّم كل جريمة أطول من ثلاثة أرقام كل ثلاثة أرقام فيفسد الإزاحات والعدّادات والكثافة)، والعدّادات لكل فئة، وإشارة `digit_system_mix`، و`numeric_density` لكل مستند، و`word_count`. العدّاد `number_count` يحصي التعابير المرشودة بالأرقام زائد كلمات الأعداد المكتوبة — الكلمات المكتوبة يسجّلها المحرّك دون إصدار مقاطع بالإزاحات فتظهر في `category_distribution` فقط ولا تدخل `dominant_numbers` أبداً. يحمل التقرير الطبقتين: أحكام `NumberDoc` لكل مستند بترتيب الإدخال (مع `index` ومساعد `headline()` وعلم `quantified()` وعلم `mixed_numeral_systems()`) وتجميعات المجموعة — الانقسام الصادق `evidenced`/`unevidenced` (البوابة أصلية: يعطي المستخرج قيمه الصفرية على المستندات البيضاء — فارغة أو مسافات فقط — فتُغطى بـ`unevidenced`، بينما كل مستند غير أبيض **يُقاس**؛ قراءة `number_count == 0` قراءة صفرية حقيقية — مستند غامض خالٍ من الأرقام — وليست قيمة افتراضية أبداً)، و`total_numbers` فوق المستندات الحاملة `docs_with_numbers`، وعائلة `mean_number_count`/`number_count_std` فوق ذوي الدليل، والكثافة الموزونة بالطول `corpus_numeric_density` (`total_numbers / total_words`) فوق المستندات ذات الدليل، و`category_distribution` المجمّع (western_digits / arabic_indic_digits / written / percentage / currency / time_expression / ordinal) بترتيب العدّ تنازلياً والتعادل المعجمي، وجدول `dominant_numbers` (`text`/`occurrences`) بترتيب الحدوث عبر المجموعة والتعادل للنص المعجمي الأسبق (السقف `NUMBERS_REPORT_LIMIT == 10`)، ونقطتا الفرز `most_quantified`/`least_quantified` (أعلى/أدنى عدّ أرقام؛ قاعدة الفهرس الأسبق؛ `None` عند غياب الدليل) مع `recommendations` حتمية (غير ذوي الدليل إلى `numbers()`، والمستند الأكثر تكميماً يُوجَّه أولاً إلى مراجعة التدقيق والبيانات إذا حمل 3+ أرقام (`HEAVY_NUMBER_DOC_THRESHOLD`)، والفئة المهيمنة مساراً للتدقيق العددي، والمستندات الممتزجة غربياً وعربياً-هندياً إلى تمريرة توحيد أنظمة الترقيم، والمجموعة الفقيرة عددياً بكثافة عند أو دون `CLEAN_CORPUS_THRESHOLD == 0.02` إلى ملاحظة تدقيق سلسلة الدليل). حتمي بالكامل: المجموعة نفسها تعطي `to_json()` مطابقاً بايت-بايت في كل عملية.

```python
from aranorm import corpus_numbers

report = corpus_numbers([
    "في عام 2023 بلغ عدد السكان 10 ملايين بنسبة 25%.",
    "العلم نور والعمل ثمرة النجاح.",
    "    ",
])
report.texts_count            # 3
(report.evidenced, report.unevidenced)   # (2, 1)
(report.total_numbers, report.docs_with_numbers)   # (5, 1)
report.mean_number_count      # 2.5
report.number_count_std       # 2.5
report.total_words            # 12
report.corpus_numeric_density # 0.4167
report.category_distribution  # {'western_digits': 3, 'written': 2, 'percentage': 1}
report.dominant_numbers[:2]   # [{'text': '10', 'occurrences': 1}, {'text': '2023', 'occurrences': 1}]
(report.most_quantified, report.least_quantified)   # (0, 1)
report.summary()
# 'Numbers: 3 text(s) — 2 with number evidence + 1 without; 5 number(s) over 1 document(s); corpus density 0.4167; most quantified at index 0.'
```

| الرمز | النوع | العقد |
|---|---|---|
| `corpus_numbers(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `NumbersCorpusReport` (`texts_count`، `documents`، `evidenced`، `unevidenced`، `total_numbers`، `docs_with_numbers`، `mean_number_count`، `number_count_std`، `total_words`، `corpus_numeric_density`، `category_distribution`، `dominant_numbers`، `most_quantified`، `least_quantified`، `recommendations`، `summary()`). النص المفرد أو الأعضاء غير النصية ترفع `InvalidTextError`؛ والمكرر الفارغ تقرير صفري صالح |
| `NumbersCorpusAnalyzer` | صنف | المحرّك: `analyze(texts)` — ‏`corpus_numbers(texts).to_dict() == NumbersCorpusAnalyzer().analyze(texts).to_dict()` دائماً |
| `NumbersCorpusReport` / `NumberDoc` | فئة بيانات | التقرير وحكمه لكل مستند؛ ‏`NumberDoc` يحمل كل حقول قياس `numbers(t)` (صفر انحراف — لا يوجد نص مرجَع أصلاً) مع `index` و`headline()` و`quantified()` و`mixed_numeral_systems()` |
| `NUMBERS_REPORT_LIMIT` / `HEAVY_NUMBER_DOC_THRESHOLD` | ثوابت | سقف التعابير المهيمنة (10) وبوابة التوجيه للثقيل عددياً (3)، مُصدَّرة من `aranorm.analysis` |
| أمر CLI ‏`aranorm numbersreport -f FILE [--json]` | أمر | مستند واحد لكل سطر (تُتخطى الأسطر الفارغة)؛ الحمولة نفسها `corpus_numbers()` زائد صدى `"texts"` في JSON — صفر انحراف |

تمريرة مكتب بيانات نموذجية تسلسل `corpus_numbers()` (إظهار الأحكام وحمل التكميم للمجموعة) → `most_quantified` (ابدأ التدقيق حيث تتكتل الأرقام القابلة للتحقق) → `dominant_numbers` (قرر سياسة تحريرية لرقم ثابت حُمل مرتين فأكثر) → `category_distribution` (وجّه التدقيق إلى الفئة العددية المهيمنة)، مع `numbers(text)` على الفهارس المفرزة للتدقيق الفردي بالمقاطع.


الدليل الكامل: [corpus_numbers.md](corpus_numbers.md).


### الضمائر المتصلة للمجموعة من نداء واحد (منذ 1.70.0)

منذ 1.70.0. سطح توجيه مكتب الأسلوب للملمس الصرفي: ‏`corpus_pronouns(texts)` يستخرج الدليل الضميري المتصل في كل مستند بنداء واحد فوق محرّك التقطيع الصرفي الدقيق الذي عرّفته حزمة الإشارات الملموسة دائماً (`analyze_pronouns` — إشارات موفَّقة بالإزاحات وتفكيك لكل كلمة وإحصاءات أدوار ووسوم كثافة) — صفر انحراف: كل حقل منقول لكل مستند متطابق مع `pronouns(t)` لكل مستند يُقاس (الإشارات الموفَّقة بالإزاحات تبقى صادقة المصدر `text[mention.start:mention.end] == mention.text`؛ والنص المعاد وجدول التفكيك الكامل لكل كلمة يبقيان على السطح المفرد — التقرير معنون بالموضع لا بالنص). يحمل التقرير الطبقتين: أحكام `PronounDoc` لكل مستند بترتيب الإدخال (مع `index` ومساعد `headline()` وعلم `carries_pronouns()` وعلم `pronoun_rich()` على وسم المحرّك نفسه) وتجميعات المجموعة — الانقسام الصادق `evidenced`/`unevidenced` (البوابة أصلية: يعطي المحرّك قيمه الصفرية على المستندات البيضاء — فارغة أو مسافات فقط — فتُغطى بـ`unevidenced`، بينما كل مستند غير أبيض **يُقاس**؛ قراءة `pronoun_count == 0` قراءة صفرية حقيقية — مستند خالٍ من الضمائر — وليست قيمة افتراضية أبداً)، و`total_pronouns` فوق المستندات الحاملة `docs_with_pronouns`، وعائلة `mean_pronoun_ratio`/`pronoun_ratio_std` فوق ذوي الدليل، والكثافة الموزونة بالطول `corpus_pronoun_density` (`total_pronouns / total_words`) فوق المستندات ذات الدليل، و`role_distribution` المجمّع (مفردات المحرّك النحوية) بترتيب العدّ تنازلياً والتعادل المعجمي، وجدول `dominant_pronouns` (`pronoun`/`occurrences`) للصيغ المتصلة المميزة بترتيب الحدوث عبر المجموعة والتعادل للصيغة المعجمية الأسبق (السقف `PRONOUNS_REPORT_LIMIT == 10`)، ونقطتا الفرز `most_pronoun_rich`/`least_pronoun_rich` (أعلى/أدنى عدّ ضمائر؛ قاعدة الفهرس الأسبق؛ `None` عند غياب الدليل)، وعدّ `pronoun_rich_docs` على وسم كثافة المحرّك (النسبة ≥ 0.15) مع `recommendations` حتمية (غير ذوي الدليل إلى `pronouns()`، والمستند الأكثر غنى بالضمائر يُوجَّه أولاً إلى مراجعة الجمهور والصوت السردي إذا حمل 3+ ضمائر متصلة (`PRONOUN_RICH_DOC_THRESHOLD`)، والدور المهيمن مساراً لتدقيق الصوت ومنظور السرد، والصيغة المتكررة مرتين فأكثر إلى قرار سياسة تحريرية، والمجموعة الخالية من الضمائر إلى تأكيد خلوّها، والمجموعة الفقيرة ضميرياً (متوسط النسبة < 0.05) إلى ملاحظة تدقيق السجل، والمستندتان الغنيّتان فأكثر إلى فحص ملاءمة الجمهور). حتمي بالكامل: المجموعة نفسها تعطي `to_json()` مطابقاً بايت-بايت في كل عملية.

```python
from aranorm import corpus_pronouns

report = corpus_pronouns([
    "كتب الطالب مقالته وذكر كتابهم.",
    "العلم نور والعمل ثمرة النجاح.",
    "قالت المعلمة لطلابها إن عملهم ممتاز.",
])
report.texts_count            # 3
(report.evidenced, report.unevidenced)   # (3, 0)
(report.total_pronouns, report.docs_with_pronouns)   # (4, 2)
report.mean_pronoun_ratio     # 0.2444
report.pronoun_ratio_std      # 0.175
report.total_words            # 16
report.corpus_pronoun_density # 0.25
report.role_distribution      # {'ضمير الغائبين الجمع المتصل': 2, 'ضمير الغائب المفرد المتصل': 1, 'ضمير الغائبة المفردة المتصل': 1}
report.dominant_pronouns[:2]  # [{'pronoun': 'هم', 'occurrences': 2}, {'pronoun': 'ه', 'occurrences': 1}]
(report.most_pronoun_rich, report.least_pronoun_rich)   # (0, 1)
report.pronoun_rich_docs      # 2
report.summary()
# 'Pronouns: 3 text(s) — 3 with pronoun evidence + 0 without; 4 attached pronoun(s) over 2 document(s); mean ratio 0.2444; most pronoun-rich at index 0.'
```

| الرمز | النوع | العقد |
|---|---|---|
| `corpus_pronouns(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `PronounsCorpusReport` (`texts_count`، `documents`، `evidenced`، `unevidenced`، `total_pronouns`، `docs_with_pronouns`، `mean_pronoun_ratio`، `pronoun_ratio_std`، `total_words`، `corpus_pronoun_density`، `role_distribution`، `dominant_pronouns`، `most_pronoun_rich`، `least_pronoun_rich`، `pronoun_rich_docs`، `recommendations`، `summary()`). النص المفرد أو الأعضاء غير النصية ترفع `InvalidTextError`؛ والمكرر الفارغ تقرير صفري صالح |
| `PronounsCorpusAnalyzer` | صنف | المحرّك: `analyze(texts)` — ‏`corpus_pronouns(texts).to_dict() == PronounsCorpusAnalyzer().analyze(texts).to_dict()` دائماً |
| `PronounsCorpusReport` / `PronounDoc` | فئة بيانات | التقرير وحكمه لكل مستند؛ ‏`PronounDoc` يحمل كل حقل قياس من `pronouns(t)` (صفر انحراف — الإشارات الموفَّقة بالإزاحات و`pronoun_count` و`token_count` و`pronoun_ratio` ووسم المحرّك `label` و`by_role`) مع `headline()` و`carries_pronouns()` و`pronoun_rich()`؛ والتقرير يحمل `to_dict()` / `to_json()` / `summary()` |
| `PRONOUNS_REPORT_LIMIT` / `PRONOUN_RICH_DOC_THRESHOLD` | ثوابت | سقف الصيغ المهيمنة (10) وبوابة التوجيه للثقيل ضميرياً (3)، مُصدَّرة من `aranorm` (منذ 1.70.0) |
| أمر CLI ‏`aranorm pronounsreport -f FILE [--json]` | أمر | مستند واحد لكل سطر (تُتخطى الفارغة)؛ حِمل JSON نفسه مع صدى `"texts"` — صفر انحراف |

تمريرة مكتب أسلوب نموذجية تسلسل `corpus_pronouns()` (إظهار الأحكام ومزيج صوت المجموعة) → `most_pronoun_rich` (ابدأ مراجعة الجمهور والصوت السردي حيث يتركز الملمس الصرفي) → `dominant_pronouns` (قرر سياسة تحريرية لعلامة صوت متكررة مرتين فأكثر) → `role_distribution` (وجّه تدقيق الصوت إلى الدور النحوي المهيمن)، مع `pronouns(text)` على الفهارس المفرزة للتدقيق الفردي بالإشارات.

الدليل الكامل: [corpus_pronouns.md](corpus_pronouns.md).


---

### الإيقاع للمجموعة من نداء واحد

منذ 1.71.0. سطح توجيه مكتب الكاديِنس للملمس الإيقاعي: `corpus_rhythm(texts)` تجمع دليل الإيقاع في كل مستند بنداء واحد فوق محرّك الإيقاع الدقيق الذي عرّفته حزمة البلاغة دائماً (`analyze_rhythm` — كشف أزواج السجع فوق الجذور الختامية للشطرين، وتوازن أطوال الجمل المتوازية، وكثافة تكرار الكلمات المحتوى، ونسبة الأسطر الشعرية، والمؤشر المركّب `rhythm_index` ووسومه `rhythmic`/`semi_rhythmic`/`flat`) — صفر انحراف: كل حقل منقول لكل مستند متطابق مع `rhythm(t)` لكل مستند يُقاس (`rhythm_index` و`label` و`saj_signals` و`parallel_balance` و`repetition_density` و`poetic_line_ratio` و`sentence_count` و`word_count` تنقل كلها، زائد دليل القوافي المختصر `saj_stems` المطابق لقيم `shared_stem` لدى المحرّك؛ وجدول أزواج السجع الموفَّق بالإزاحات يبقى على السطح المفرد — التقرير معنون بالموضع لا بالنص). يحمل التقرير الطبقتين: أحكام `RhythmDoc` لكل مستند بترتيب الإدخال (مع `index` ومساعد `headline()` وعلم `carries_saj()` وعلم `is_rhythmic()` على وسم المحرّك نفسه) وتجميعات المجموعة — الانقسام الصادق `evidenced`/`unevidenced` (البوابة أصلية: يعطي المحرّك قيمه الصفرية على المستندات البيضاء — فارغة أو مسافات فقط — فتُغطى بـ`unevidenced`، بينما كل مستند غير أبيض **يُقاس**؛ قراءة `rhythm_index` بقيمة 0.0 قراءة صفرية حقيقية — مستند ساكن — وليست قيمة افتراضية أبداً، ومستندات الترقيم فقط تُقاس كذلك)، و`total_saj_signals` فوق المستندات الحاملة `docs_with_saj`، وعائلة `mean_rhythm_index`/`rhythm_index_std` فوق ذوي الدليل، و`label_distribution` المجمّع (مفردات المحرّك `rhythmic`/`semi_rhythmic`/`flat`) بترتيب العدّ تنازلياً والتعادل المعجمي، وجدول `dominant_saj_stems` (`stem`/`occurrences`) للقوافي المميزة بترتيب الحدوث عبر المجموعة والتعادل للجذر المعجمي الأسبق (السقف `RHYTHM_REPORT_LIMIT == 10`)، ونقطتا الفرز `most_rhythmic`/`least_rhythmic` (أعلى/أدنى مؤشر إيقاع؛ قاعدة الفهرس الأسبق؛ `None` عند غياب الدليل)، وعدّ `rhythmic_docs` على بوابة وسم المحرّك (`rhythm_index >= RHYTHM_ROUTING_INDEX == 0.35`) مع `recommendations` حتمية (غير ذوي الدليل إلى `rhythm()`، والمستند الأكثر إيقاعاً يُوجَّه أولاً إلى مراجعة الكاديِنس والإلقاء إذا قرأ `"rhythmic"` على بوابة المحرّك نفسها، والقافية المتكررة مرتين فأكثر إلى قرار سياسة تحريرية، والمجموعة الخالية من السجع إلى تأكيد خلوّها، والمستندتان الإيقاعيتان فأكثر إلى فحص ملاءمة الإلقاء والأداء). حتمي بالكامل: المجموعة نفسها تعطي `to_json()` مطابقاً بايت-بايت في كل عملية.

```python
from aranorm import corpus_rhythm

report = corpus_rhythm([
    "الفهم نفع، والعلم منفعه.",
    "طلبنا الفهم فنالنا الفهم، وسعينا العطاء فنلنا العطاء.",
    "العلم نور والعمل ثمرة النجاح.",
])
report.texts_count           # 3
report.total_saj_signals     # 1
report.label_distribution    # {'flat': 1, 'rhythmic': 1, 'semi_rhythmic': 1}
report.dominant_saj_stems    # [{'stem': 'نفع', 'occurrences': 1}]
```

| العضو | النوع | العقد |
|---|---|---|
| `corpus_rhythm(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `RhythmCorpusReport` (`texts_count`، `documents`، `evidenced`، `unevidenced`، `total_saj_signals`، `docs_with_saj`، `mean_rhythm_index`، `rhythm_index_std`، `label_distribution`، `dominant_saj_stems`، `most_rhythmic`، `least_rhythmic`، `rhythmic_docs`، `recommendations`، `summary()`). النص المفرد أو الأعضاء غير النصية ترفع `InvalidTextError`؛ والمكرر الفارغ تقرير صفري صالح |
| `RhythmCorpusAnalyzer` | صنف | المحرّك: `analyze(texts)` — ‏`corpus_rhythm(texts).to_dict() == RhythmCorpusAnalyzer().analyze(texts).to_dict()` دائماً |
| `RhythmCorpusReport` / `RhythmDoc` | صنف بيانات | التقرير وحكم كل مستند؛ `RhythmDoc` يحمل كل حقول قياس `rhythm(t)` (صفر انحراف — `rhythm_index` و`label` و`saj_signals` ودليل `saj_stems` المختصر و`parallel_balance` و`repetition_density` و`poetic_line_ratio` و`sentence_count` و`word_count`) مع `headline()` و`carries_saj()` و`is_rhythmic()`؛ والتقرير يحمل `to_dict()` / `to_json()` / `summary()` |
| `RHYTHM_REPORT_LIMIT` / `RHYTHM_ROUTING_INDEX` | ثابتان | سقف القوافي المهيمنة (10) وبوابة التوجيه الإيقاعي للمحرّك (0.35)، مصدَّران من `aranorm` (منذ 1.71.0) |
| أمر CLI ‏`aranorm rhythmreport -f FILE [--json]` | أمر | مستند واحد لكل سطر (تُتخطى الفارغة)؛ حِمل JSON نفسه مع صدى `"texts"` — صفر انحراف |

تمريرة مكتب كاديِنس نموذجية تسلسل `corpus_rhythm()` (إظهار الأحكام ومزيج وسوم المجموعة) → `most_rhythmic` (ابدأ مراجعة الكاديِنس والإلقاء حيث يتركز الملمس الإيقاعي) → `dominant_saj_stems` (قرر سياسة تحريرية لقافية متكررة مرتين فأكثر) → `rhythmic_docs` (وجّه تدقيق الإلقاء إلى المستندات الإيقاعية)، مع `rhythm(text)` على الفهارس المفرزة لتدقيق أزواج السجع بالإزاحات.

الدليل الكامل: [corpus_rhythm.md](corpus_rhythm.md).


---

### الاقتباسات للمجموعة من نداء واحد

منذ 1.72.0. سطح توجيه مكتب الحوار والمصادر للملمس الاقتباسي: `corpus_quotations(texts)` تجمع دليل الاقتباس في كل مستند بنداء واحد فوق محرّك الاقتباسات الذي خلف صندوق الخطاب دائماً (`analyze_quotations` — تغطية كاملة لعلامات الاقتباس: علامتي الاقتباس المزدوجتين القياسيتين `"..."` والذكيتين `“...”`، وعلامات الزاوية `«...»`، وعلامات الاقتباس المفردة `'...'` / `'...'`، وجدول `QuotationSpan` صحيح الإزاحات، ونسبة `quotation_ratio` لحصة الكلمات المقتبَسة، وعدّ العلامات غير المغلقة `partial_count`، ووسم `quoted`/`partially_quoted`/`plain`) — صفر انحراف: كل حقل قياس لكل مستند مطابق لـ`quotation(t)` لكل مستند يُقاس (النسبة `quotation_ratio` والوسم و`quotation_types` و`partial_count` و`word_count` تنقل كلها، زائد قائمة الدليل المختصرة `span_texts` الحاملة لنصوص بيئات الاقتباس حرفياً وعدّ `quoted_words` خلف النسبة؛ وجدول المسافات صحيح الإزاحات يبقى على السطح المفرد — التقرير موفَّق بالموقع). يحمل التقرير الطبقتين: أحكام `QuotationDoc` لكل مستند بترتيب الإدخال (زائد `index`، ومساعد `headline()` مسقوفاً عند 48 محرفاً بعلامة حذف لاتينية، وعلمَي `carries_quotes()` / `carries_partial()` وعلم `is_reportage()` على وسم المحرّك نفسه) والتجميعات — الانقسام الصادق `evidenced` / `unevidenced` (البوابة محرّكية الأصل: المحرك يعيد افتراضاته الصفرية على المستندات الفارغة — الفارغة أو أبيض-الفراغات فقط — فتغطيها `unevidenced`، بينما كل مستند غير فارغ مُقاس فعلاً؛ والنسبة 0.0 قراءة صفرية حقيقية — نثر ساكن — لا افتراضية، والمستندات عديمة الكلام مُقاسة كذلك)، والإجمالي `total_spans` فوق مستندات `docs_with_quotes` الحاملة له، وتدقيق الأقفال الناقصة الصادق `total_partial_count` / `docs_with_partial`، ومجموع `total_quoted_words`، وعائلة `mean_quotation_ratio` / `quotation_ratio_std` فوق ذوي الدليل، والتوزيع المجمّع `label_distribution` (مفردات المحرّك `quoted` / `partially_quoted` / `plain`) بترتيب العدّ تنازلياً والتعادل المعجمي، وجدول `dominant_conventions` (`convention` / `occurrences`) للعلامات المميزة بترتيب الحدوث والتعادل للفئة المعجمية الأسبق (بسقف `QUOTATION_REPORT_LIMIT == 10`)، وجدول `dominant_quotes` للاقتباسات المعاد تدويرها (`quote` / `occurrences` / `documents`) للمقاطع المميزة بترتيب الحدوث والقاعدة المعجمية والسقف ذاتهما، ونقطتا فرز `most_quoted` / `least_quoted` (أعلى / أدنى نسبة؛ قاعدة الفهرس الأسبق، و`None` حين لا مستند ذا دليل)، وعدّ `quoted_docs` على بوابة وسم المحرّك (`quotation_ratio >= QUOTATION_ROUTING_RATIO == 0.5`) زائد `recommendations` حتمية (غير ذوي الدليل إلى `quotation()` فرادى، والمستند الأكثر اقتباساً موجَّهاً أولاً إلى مراجعة الحوار والمصادر حين يقرأ `"quoted"` على بوابة المحرّك نفسها، والمقطع المقتبَس المتكرر مرتين فأكثر إلى قرار سياسة تحريرية، والمستندات الحاملة علامات غير مغلقة إلى جولة إصلاح، والمجموعة الخالية من الاقتباس إلى تأكيد الخلو، والمستندتان الثقيلتان الاقتباس فأكثر إلى فحص ملاءمة التقرير والمصادر). حتمية كلياً: المجموعة نفسها تعيد `to_json()` متطابقاً بالبايت في كل عملية.

```python
from aranorm import corpus_quotations

report = corpus_quotations([
    'قال المدير: «سنحقق النمو المستهدف هذا العام» أمام المجلس.',
    'صرح المتحدث: "العمل ركيزة التقدم" في المؤتمر.',
    'العلم نور والعمل ثمرة النجاح.',
])
report.texts_count           # 3
report.total_spans           # 2
report.label_distribution    # {'partially_quoted': 1, 'plain': 1, 'quoted': 1}
report.dominant_conventions  # [{'convention': 'angle_quotes', 'occurrences': 1},
                             #  {'convention': 'standard_quotes', 'occurrences': 1}]
```

| العضو | النوع | العقد |
|---|---|---|
| `corpus_quotations(texts)` | دالة | نداء واحد على أي مكرّر من مستندات `str`. يعيد `QuotationCorpusReport` (`texts_count`، `documents`، `evidenced`، `unevidenced`، `total_spans`، `docs_with_quotes`، `docs_with_partial`، `total_partial_count`، `total_quoted_words`، `mean_quotation_ratio`، `quotation_ratio_std`، `label_distribution`، `dominant_conventions`، `dominant_quotes`، `most_quoted`، `least_quoted`، `quoted_docs`، `recommendations`، `summary()`). النص المفرد أو العناصر غير النصية ترفع `InvalidTextError`؛ والمكرّر الفارغ تقرير صفر صالح |
| `QuotationCorpusAnalyzer` | صنف | المحرّك: `analyze(texts)` — ‏`corpus_quotations(texts).to_dict() == QuotationCorpusAnalyzer().analyze(texts).to_dict()` دائماً |
| `QuotationCorpusReport` / `QuotationDoc` | فئة بيانات | التقرير وحكمه لكل مستند؛ `QuotationDoc` يحمل كل حقل قياس من `quotation(t)` (صفر انحراف — `quotation_ratio`، `label`، `quotation_types`، الدليل المختصر `span_texts`، `partial_count`، `word_count`، `quoted_words`) زائد `headline()` و`carries_quotes()` و`carries_partial()` و`is_reportage()`؛ والتقرير يحمل `to_dict()` / `to_json()` / `summary()` |
| `QUOTATION_REPORT_LIMIT` / `QUOTATION_ROUTING_RATIO` | ثوابت | سقف الجداول المهيمنة (10) وبوابة توجيه `quoted` للمحرك (0.5)، مصدَّرة من `aranorm` (منذ 1.72.0) |
| أمر CLI ‏`aranorm quotreport -f FILE [--json]` | أمر | مستند واحد لكل سطر (تُتخطى الفارغة)؛ حِمل JSON نفسه مع صدى `"texts"` — صفر انحراف |

تمريرة مكتب حوار ومصادر نموذجية تسلسل `corpus_quotations()` (إظهار الأحكام ومزيج وسوم المجموعة) → `most_quoted` (ابدأ مراجعة الحوار والمصادر حيث يتركز الملمس الاقتباسي) → `dominant_quotes` (قرر سياسة تحريرية لمقطع مقتبَس متكرر مرتين فأكثر) → `docs_with_partial` (وجّه جولة إصلاح الأقفال الناقصة) → `quoted_docs` (وجّه تدقيق التقرير إلى المستندات الثقيلة الاقتباس)، مع `quotation(text)` على الفهارس المفرزة لتدقيق المسافات صحيح الإزاحات.

الدليل الكامل: [corpus_quotations.md](corpus_quotations.md).


---

## PipelineConfig

المرجع الكامل للحقول في [دليل الإعدادات](configuration.md). واجهة API:

| العضو | التوقيع |
|---|---|
| `to_dict()` / `to_json()` / `to_yaml()` | التسلسل |
| `from_dict(data)` / `from_json(s)` / `from_yaml(s)` / `from_file(path)` | إلغاء التسلسل (صارم — المفاتيح المجهولة ترفع استثناء) |
| `from_preset(preset, **overrides)` | مصنع الـ preset |
| `merge(other)` | دمج واعٍ بالحقول → إعدادات جديدة |
| `copy_with(**overrides)` | تجاوز مسطح → إعدادات جديدة |
| `validate()` | يرفع `ConfigurationError` عند التعارض |

ضمان: أي حقل يُمرَّر صراحةً يتغلب دائماً على افتراضات الـ preset — `PipelineConfig(preset="social_media", clean_emojis=False)` يبقي `clean_emojis=False`. والنفس ينطبق على `from_preset(..., **overrides)` و`copy_with(...)` وجولات `from_dict()` و`dataclasses.replace(...)`.

التعدادات: `Preset` (`light`/`standard`/`deep`/`social_media`) و`DialectTarget` (`none`/`coda`/`msa`).

### `ResourceLimits` (مجمدة)

`max_text_length=1_000_000` و`max_batch_size=10_000` و`max_workers=64` و`reject_null_bytes=True` — إضافة إلى `to_dict()` / `from_dict()`.

---

## StopWordsConfig

فئة بيانات مجمدة — الدلالات الكاملة في [دليل كلمات التوقف](stopwords.md).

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

التوابع الصنفية: `for_social_media()` و`for_dialect(*codes)` و`count_only()`.

### `StopWordsRegistry`

`is_stop(word, dialect=None, is_arabizi=False, is_internet=False)` · `get_words(scope, dialects=None)` · `get_by_category(category)` · `get_stats()` · `add_custom(words)` · `get_all_dialects()` — مدعوم بمحاولة Trie، بحث بتعقيد طول الكلمة، مع تخزين LRU.

---

## عقود الدفعات (Batch Contracts)

```python
from aranorm import (
    BatchProcessingPolicy,   # mode: "fail_fast" | "collect" | "skip"
    BatchRetryPolicy,        # max_retries=3 (0-10), batch_size=32, n_workers=1
    BatchRetryReport,        # results, failed_indices, retry_report, to_dict()
    CancellationToken,       # cancel(), is_cancelled, raise_if_cancelled()
    PipelineHooks,           # before_process / after_process / on_error callables
    BatchProcessingError,    # .failed_indices, .errors, .results (جزئي)
)
```

`on_error: ErrorHandler = Callable[[int, str, Exception], Optional[str]]` — أعِد نصاً بديلاً أو `None` للتخطي.

---

## نقاط دخول التحليل

ثلاث وثلاثون اختصاراً بنداء واحد تكشف كل عائلات المُحلِّلات مباشرة من الحزمة العليا (منذ 1.21.0 — قبل ذلك كانت فقط `analyze_batch` و`analyze_quality` و`analyze_spelling` على المستوى الأعلى). كل واحدة هي الكائن نفسه الذي تصدّره `aranorm.analysis`، فمسارا الاستيراد متكافئان:

```python
import aranorm

sentiment = aranorm.analyze_sentiment("أنا سعيد جداً بالنتيجة")
sentiment.label                       # 'positive'
sentiment.score                       # 0.9

keywords = aranorm.analyze_keywords("العلم نور والجهل ظلام")
keywords.keywords                     # [('والجهل', 0.75), ('ظلام', 0.65), ('نور', 0.55)]

diff = aranorm.analyze_diff("ذهب أحمد إلى السوق صباحاً", "ذهب أحمد إلى المكتبة صباحاً")
diff.similarity_ratio                 # 0.8
diff.changed_count                    # 1
[part.op for part in diff.diff]       # ['equal', 'replace', 'equal']

readability = aranorm.analyze_readability("الشمس نجم كبير يشرق كل صباح ويغيب كل مساء")
readability.readability_label         # 'easy'
readability.score                     # 72.22

topics = aranorm.analyze_topics("فاز المنتخب بالمباراة النهائية بعد هدف رائع في الدقيقة الأخيرة")
topics.primary_topic                  # 'sport'
topics.confidence                     # 1.0

spelling = aranorm.analyze_spelling("الاعلان عن الحدث الاهمية")
[(c.word, c.replacement) for c in spelling.corrections]
                                      # [('الاعلان', 'الإعلان'), ('الاهمية', 'الأهمية')]

wordplay = aranorm.analyze_wordplay("العلم يبني صاحبه، والعمل يرفع صاحبه")
wordplay.label                        # 'moderate'

dates = aranorm.analyze_dates("اجتمع الفريق يوم 2026-01-15 في تمام الساعة 10:30")
dates.date_count                      # 1
dates.iso_dates                       # ['2026-01-15']
```

القائمة الكاملة لدوال المستوى الأعلى: `analyze_anaphora`، `analyze_batch`، `analyze_coherence`، `analyze_complexity`، `analyze_contrast`، `analyze_corpus`، `analyze_dates`، `analyze_diff`، `analyze_emotions`، `analyze_entities`، `analyze_figurative`، `analyze_fillers`، `analyze_idioms`، `analyze_keywords`، `analyze_loanwords`، `analyze_numeric`، `analyze_profile`، `analyze_pronoun`، `analyze_quality`، `analyze_quotations`، `analyze_readability`، `analyze_rhythm`، `analyze_root_density`، `analyze_rquestions`، `analyze_sentiment`، `analyze_similarity`، `analyze_similarity_matrix`، `analyze_spelling`، `analyze_style`، `analyze_summary`، `analyze_topics`، `analyze_word_frequency`، `analyze_wordplay`.

كل واحدة غلاف رقيق مُختبَر حول فئة المحلل الأساسية — استخدم الاختصار للتحليل العابر، والفئة حين تريد إعادة استخدام الإعدادات عبر نداءات كثيرة. الاختصارات الثلاثة الأكثر استخداماً مفصلة أدناه؛ وكل دالة أخرى تتبع العقد نفسه وهي موثقة في [الدوال التحليلية الفورية](one-shots.md).

### `analyze_batch(texts) -> BatchAnalysisReport`

```python
from aranorm import analyze_batch, BatchAnalyzer

texts = [
    "السلام عليكم، كيف حالكم؟ يسعدنا أن نرحب بكم في هذا المنتدى التعليمي.",
    "مرحبا بكم في قناة التقنية العربية، نتمنى لكم يوماً سعيداً.",
    "thx 4 the info :)",
]
report = analyze_batch(texts)        # == BatchAnalyzer().analyze(texts)
```

الناتج الحقيقي للمقتطع أعلاه:

```python
report.texts_count                  # 3
report.total_tokens                 # 27
report.total_chars                  # 143
report.avg_quality_score            # 83.57
report.language_distribution        # {'arabic': 2, 'latin': 1}
report.dialect_distribution         # {'arabic': 2, 'latin': 1}
report.avg_readability              # 45.15
report.spelling_issues_total        # 0
report.unique_words                 # 25
report.corpus_lexical_diversity     # 1.0
report.recommendations
# ['A significant share of texts is hard to read — shorten sentences and simplify vocabulary.']
report.summary()
# 'Corpus: 3 text(s), 27 words, avg quality 83.6/100 (0 spelling issue(s)).'
report.to_dict() / report.to_json(indent=2, ensure_ascii=False)
```

### `BatchAnalyzer`

`BatchAnalyzer().analyze(texts: Sequence[str]) -> BatchAnalysisReport` — الفئة خلف `analyze_batch`؛ عديمة الحالة، فمثيل واحد يخدم نداءات كثيرة (مثل تدقيق مدونات لكل طلب في خدمة).

### `BatchAnalysisReport` (فئة بيانات)

| الحقل | النوع | المعنى |
|---|---|---|
| `texts_count` | `int` | عدد النصوص المحللة |
| `total_tokens` | `int` | الرموز الفاصلة بالمسافة عبر المدونة |
| `total_chars` | `int` | المحارف عبر المدونة |
| `avg_quality_score` | `float` | متوسط الجودة المركبة (0–100) |
| `quality_distribution` | `QualityDistribution` | عدّادات الفئات (أدناه) |
| `language_distribution` | `Dict[str, int]` | عدّادات `arabic` / `latin` / `mixed` |
| `dialect_distribution` | `Dict[str, int]` | عدّادات تسميات اللهجات |
| `avg_readability` | `float` | متوسط درجة المقروئية |
| `spelling_issues_total` | `int` | مجموع مشاكل الإملاء المكتشفة |
| `unique_words` | `int` | الرموز المميزة |
| `top_issues` | `List[Dict[str, Any]]` | المشاكل الأكثر تكراراً (تنازلياً) |
| `recommendations` | `List[str]` | نصائح قابلة للتنفيذ للمدونة |
| `corpus_lexical_diversity` | `float` | مميز / إجمالي الرموز |

التوابع: `summary() -> str` و`to_dict() -> Dict[str, Any]` و`to_json(indent=None, ensure_ascii=False) -> str`.

### `QualityDistribution` (فئة بيانات)

أربع فئات عددية: `excellent` و`good` و`fair` و`poor`. للمدونة أعلاه: `QualityDistribution(excellent=0, good=3, fair=0, poor=0)`.

### `analyze_quality(text) -> TextQualityScore`

```python
from aranorm import analyze_quality, QualityScoreAnalyzer

score = analyze_quality(
    "تُعدّ القراءة من أهم العادات اليومية المفيدة؛ فهي توسّع المدارك، "
    "وتنمّي الخيال، وتقوّي القدرة على التعبير."
)
score.score                  # 86.44
score.label                  # 'good'
score.analyzed_text_length   # عدد المحارف المحللة
score.issues                 # ['Some quality components scored below 75.']
score.suggestions            # تلميحات تحسين
score.to_dict() / score.to_json()

analyzer = QualityScoreAnalyzer()   # مثيل قابل لإعادة الاستخدام
same = analyzer.analyze(text)
```

### `TextQualityScore` (فئة بيانات)

| الحقل | النوع | المعنى |
|---|---|---|
| `score` | `float` | المركب الموزون 0–100 |
| `label` | `str` | `excellent` / `good` / `fair` / `poor` |
| `components` | `List[ComponentScore]` | التفصيل لكل بُعد |
| `issues` | `List[str]` | المشاكل المجمعة |
| `suggestions` | `List[str]` | اقتراحات التحسين |
| `analyzed_text_length` | `int` | المحارف المحللة |

### `ComponentScore` (فئة بيانات) — أبعاد الجودة وأوزانها

`name: str` و`score: float` و`weight: float` و`issues: List[str]`. مجموع الأوزان = 1.0:

| المكوّن | الوزن |
|---|---|
| `spelling` | 0.26 |
| `consistency` | 0.22 |
| `lexical_balance` | 0.19 |
| `readability` | 0.10 |
| `rhetorical_richness` | 0.08 |
| `structural_balance` | 0.07 |
| `diacritics` | 0.05 |
| `rhetorical_depth` | 0.03 |

### `analyze_spelling(text) -> SpellingReport`

```python
from aranorm import analyze_spelling, SpellingAnalyzer

report = analyze_spelling("الاعلان عن الحدث الاهمية في الر怪的 الاثنين")
```

الناتج الحقيقي:

```python
report.original_text           # 'الاعلان عن الحدث الاهمية في الر怪的 الاثنين'
report.corrected_text          # 'الإعلان عن الحدث الأهمية في الر怪的 الاثنين'
report.total_words             # 7
report.spelling_issues_found   # 2
report.unique_issues           # 2
report.correct_ratio           # 0.7142857142857143
report.category_distribution   # {'typo': 2}
report.confidence              # 0.94
report.corrections[0]
# SpellingCorrection(word='الاعلان', replacement='الإعلان', count=1,
#                    category='typo',
#                    suggestions=[{'word': 'الإعلان', 'confidence': 0.9, 'source': 'rule'}])
report.to_dict() / report.to_json()

analyzer = SpellingAnalyzer(idiom_exclusion=True)   # الافتراضي: التعبيرات الاصطلاحية لا تُحسب أخطاء
```

### `SpellingReport` (فئة بيانات)

| الحقل | النوع | المعنى |
|---|---|---|
| `original_text` | `str` | النص المدخل |
| `corrected_text` | `str` | النص المصحح التقديري |
| `total_words` | `int` | عدد كلمات المدخل |
| `spelling_issues_found` | `int` | مجموع مشاكل الكلمات (مع التكرار) |
| `unique_issues` | `int` | الكلمات المشوّهة المميزة |
| `correct_ratio` | `float` | الكلمات الصحيحة / الإجمالي (0–1) |
| `corrections` | `List[SpellingCorrection]` | مدخل لكل تشويه |
| `category_distribution` | `Dict[str, int]` | عدّ المشاكل لكل صنف (`typo`، ...) |
| `confidence` | `float` | الثقة الإجمالية في التصحيحات (0–1) |

حقول `SpellingCorrection`: `word` و`replacement` و`count` و`category` و`suggestions` (كل عنصر قاموس بمفاتيح `word` و`confidence` و`source`).

`SpellingAnalyzer(processor=None, idiom_exclusion=True)` — يمكن حقن `SpellingProcessor` مخصص اختيارياً؛ و`idiom_exclusion=True` يُبقي العبارات الاصطلاحية خارج قائمة المشاكل. المنهجية الكاملة وكتالوج الفئات: [حزمة التحليل، القسم 3](analysis.md).

---

## مساحة `aranorm.analysis`

مساحة `aranorm.analysis` تُعيد تصدير حزمة التحليل الكاملة — **114 اسماً
عامّاً** في `__all__` (و163 اسماً عامّاً شاملة أسماء الوحدات الـ34): كل صنف محلِّل، وكل صنف نتيجة، وكل دالة فورية
`analyze_*`. مسار استيراد واحد يغطي العائلة كاملة:

```python
from aranorm.analysis import ContrastAnalyzer, analyze_contrast, WordPlayAnalyzer

result = analyze_contrast("العلم نور والجهل ظلام")
result.to_json()      # كل نتيجة: to_dict() + to_json()
```

المجموعات التالية مُطابقة ومُتحقَّقة من `aranorm.analysis.__all__` في هذه
الإصدارة:

- **التحليل الأساسي للنص** (8): `TextAnalyzer`، `TextAnalysisResult`، `WordFrequencyProfiler`، `WordFrequencyResult`، `FrequencyEntry`، `ComplexityAnalyzer`، `ComplexityResult`، `analyze_complexity`
- **الجودة والصحة** (10): `QualityScoreAnalyzer`، `TextQualityScore`، `ComponentScore`، `analyze_quality`، `SpellingAnalyzer`، `SpellingReport`، `SpellingCorrection`، `analyze_spelling`، `ArabicReadabilityAnalyzer`، `ReadabilityResult`
- **المشاعر والانفعالات** (6): `SentimentAnalyzer`، `SentimentResult`، `EmotionAnalyzer`، `EmotionAnalysisResult`، `EmotionCounts`، `analyze_emotions`
- **استخلاص المحتوى** (14): `KeywordExtractor`، `KeywordResult`، `ArabicTextSummarizer`، `SummaryResult`، `EntityAnalyzer`، `EntityAnalysisResult`، `EntitySpan`، `TopicClassifier`، `TopicClassificationResult`، `TopicScore`، `NumericAnalyzer`، `NumericResult`، `NumericSpan`، `analyze_numeric`
- **المقارنة والفروق** (8): `TextComparator`، `SimilarityResult`، `TextSimilarityMatrix`، `SimilarityMatrixResult`، `ClosestPair`، `TextDiffReport`، `TextDiffResult`، `DiffToken`
- **تحليل المجموعات النصية** (6): `CorpusAnalyzer`، `CorpusStopWordsBuilder`، `BatchAnalyzer`، `BatchAnalysisReport`، `QualityDistribution`، `analyze_batch`
- **البنية اللغوية** (17): `PronounAnalyzer`، `PronounAnalysisResult`، `CliticSegment`، `IdiomAnalyzer`، `IdiomAnalysisResult`، `IdiomSpan`، `CoherenceAnalyzer`، `CoherenceScore`، `CoherenceBreakdown`، `analyze_coherence`، `AnaphoraAnalyzer`، `AnaphoraResult`، `AnaphoraMention`، `analyze_anaphora`، `RootDensityAnalyzer`، `RootDensityResult`، `analyze_root_density`
- **الأسلوب والسجل اللغوي** (12): `StyleAnalyzer`، `StyleAnalysisResult`، `StyleSignals`، `analyze_style`، `LoanwordAnalyzer`، `LoanwordResult`، `LoanwordSpan`، `analyze_loanwords`، `QuotationAnalyzer`، `QuotationResult`، `QuotationSpan`، `analyze_quotations`
- **التحليل البلاغي** (25): `RhetoricalQuestionAnalyzer`، `RhetoricalQuestionsResult`، `RhetoricalQuestion`، `analyze_rquestions`، `WordPlayAnalyzer`، `WordplayResult`، `WordplayMention`، `analyze_wordplay`، `ContrastAnalyzer`، `ContrastResult`، `ContrastPair`، `analyze_contrast`، `FillerAnalyzer`، `FillerResult`، `FillerSpan`، `RepetitionSpan`، `analyze_fillers`، `RhythmAnalyzer`، `RhythmResult`، `SajPair`، `analyze_rhythm`، `FigurateAnalyzer`، `FigurativeResult`، `FigureOccurrence`، `analyze_figurative`
- **الملف الموحد** (4): `AnalysisProfiler`، `ProfilerResult`، `ProfilerInsight`، `profile_text`

كل صنف محلِّل يستقبل عتبات ضبطه في المُنشِئ ويوفر `analyze(text)`
و`analyze_batch(texts)`؛ وكل نتيجة تكشف `to_dict()` و`to_json()`. المنهجية
وخيارات المُنشِئ والأمثلة المُنفَّذة فعلياً لكل محلِّل: [حزمة التحليل](analysis.md).

---

## بيئة التشغيل والمواصفات (Runtime & Specs)

### `PipelineRuntime`

```python
from aranorm import PipelineRuntime

runtime = PipelineRuntime(config)          # أو factory=callable
runtime.process(text)                      # متسق مع اللقطة
runtime.process_batch(texts, batch_size=32, n_workers=1)
runtime.get_pipeline()
runtime.reload(new_config) -> ReloadResult # ذري؛ اللقطة القديمة تبقى عند الفشل
runtime.reload_from_file(path) / runtime.reload_from_spec_file(path)
runtime.health() -> RuntimeHealth          # .ready و .status ("ready"/"degraded")
runtime.describe() / runtime.spec() / runtime.generation
```

### `ReloadResult` (فئة بيانات مجمدة)

يعاد من كل مسار إعادة تحميل؛ افحصه بدل الاعتماد على الاستثناءات وحدها.

| الحقل | النوع | المعنى |
|---|---|---|
| `success` | `bool` | هل أصبحت الإعدادات الجديدة حية |
| `generation` | `int` | يزيد مع كل إعادة تحميل ناجحة |
| `config_fingerprint` | `Optional[str]` | SHA-256 للإعدادات النشطة الآن |
| `error_type` | `Optional[str]` | اسم صنف الاستثناء عند الفشل |
| `error_message` | `Optional[str]` | تفصيل الفشل منقّى |

### `RuntimeHealth` (فئة بيانات مجمدة)

| الحقل | النوع | المعنى |
|---|---|---|
| `generation` | `int` | جيل اللقطة النشطة |
| `config_fingerprint` | `str` | بصمة الإعدادات النشطة |
| `last_reload_error` | `Optional[str]` | يبقى بعد فشل إعادة تحميل |

التيسيرات: خاصيتا `.ready` (منطقية) و`.status` (`"ready"` / `"degraded"`) — و`degraded` تعني أن بيئة التشغيل واصلت خدمة اللقطة القديمة بعد فشل إعادة تحميل.

### `PipelineSpec` (مجمدة، مخطط v1)

`from_pipeline(pipeline, metadata=None)` · `from_dict` / `from_json(text, max_bytes=1MiB)` / `read_file(path)` · `to_pipeline()` (بتحقق بصمة) · `to_json()` / `write_file(path)` (ذرية). راجع [الثوابت العامة](#الثوابت-العامة) لإصدار المخطط وحدود الحجم.

### `PipelineSnapshot`

`config` و`stage_order` و`aranorm_version` و`metadata` + `save/load/diff` — عبر `snapshot_pipeline(config)` من `aranorm.core.snapshot`، أو أمر `aranorm snapshot save|restore`.

---

## بيان القدرات (Capability Manifest)

منذ 1.22.0 تستطيع المكتبة وصف نفسها: بيان واحد حتمي قابل للتسلسل إلى JSON يغطي كل أوامر CLI، والدوال التحليلية الفورية الـ33، ومراحل خط المعالجة، والإعدادات المسبقة، وواجهات lemmatization/stemming الخلفية، وأنواع الاستثناءات، والموارد الموجهة للذكاء الاصطناعي. مصمم لأدوات الذكاء الاصطناعي واكتشاف التكاملات.

```python
from aranorm import CapabilitiesManifest, MANIFEST_SCHEMA_VERSION, capabilities

manifest = capabilities()          # -> CapabilitiesManifest (فئة بيانات مجمدة)
MANIFEST_SCHEMA_VERSION            # '1.0' — إصدار شكل البيان
manifest.library["version"]        # الإصدار المثبت (يقرأ aranorm.__version__)
manifest.counts["cli_commands"]    # 52
manifest.to_dict()                 # قاموس عادي — json.dumps يعمل مباشرة

# الحتمية: نداءان يتساويان (بلا طوابع زمنية).
assert capabilities().to_dict() == capabilities().to_dict()
```

| الحقل | النوع | المحتوى |
|---|---|---|
| `library` | قاموس | الاسم، الإصدار، الملخص، الرخصة، المؤلف، البريد، python_requires، الصفحة الرئيسية، PyPI، التوثيق |
| `install` | قاموس | أمر pip |
| `counts` | قاموس | 9 أعداد صحيحة محسوبة من الحزمة المثبتة (الصادرات، أوامر CLI، الدوال الفورية، أسماء التحليل، المراحل، الإعدادات المسبقة، الواجهات المتاحة، أنواع الاستثناءات) |
| `cli` | مجموعة | 52 مدخلاً `{name, summary}` — تزامن مع المُحلّل عبر اختبار منع انجراف |
| `one_shot_analysis` | مجموعة | 33 مدخلاً `{name, summary}` (أول سطر من docstring) |
| `pipeline_stages` | مجموعة | 6 مداخل `{name, class, summary}` |
| `presets` | مجموعة | 4 مداخل `{name, summary}` |
| `lemmatization` / `stemming` | قاموس | الواجهة الافتراضية + أعلام توافر كل واجهة خلفية |
| `exceptions` | مجموعة | أسماء أصناف الاستثناءات الـ15 كلها |
| `ai` | قاموس | `llms_txt`، `llms_full_txt`، `ai_assistants_guide`، `faq`، `quick_start_code` |

المكافئ السطري: `aranorm capabilities [--json]`. وعلى المستهلكين تقبل المفاتيح المجهولة — فالمخطط يتوسع فقط بالزيادة.

---

## سطح الشرح (Explain Surface)

منذ 1.23.0 تستطيع عملية التطبيع سرد نفسها: يعيد `explain_normalization()`
تشغيل الخط الحقيقي على مُدخل حقيقي معالجاً بمعالج، ونص إعادة التشغيل النهائي
مطابق بايتياً ببايت لـ `pipeline.process(text).normalized_text` بنفس
الإعدادات — وهي مساواة يؤكدها مجموعة الاختبارات لكل preset.

```python
from aranorm import explain_normalization

result = explain_normalization("مَرْحَبًا  بالعالم", preset="standard")
result.preset              # 'standard'
result.total_step_count    # 15
result.changed_step_count  # 2
result.final_text          # 'مرحبا بالعالم' — مطابق لمخرج الخط
result.dialect             # 'MSA'

for step in result.changed_steps():
    print(step.stage, step.name, step.before, '->', step.after)
# cleaner.normalize_whitespace مَرْحَبًا  بالعالم -> مَرْحَبًا بالعالم
# normalizer.normalize_diacritics مَرْحَبًا بالعالم -> مرحبا بالعالم

payload = result.to_dict()            # آمن للـ JSON، ويضيف العددين
ExplainResult.from_dict(payload) == result  # True — رحلة ذهاب وعودة كاملة
```

| العضو | النوع | المحتوى |
|---|---|---|
| `explain_normalization(text, *, preset=None, config=None, pipeline=None)` | دالة | إعادة تشغيل عملية واحدة؛ يقبل اسم preset أو `PipelineConfig` كاملة أو خطًا بُني مسبقاً (يُعاد استخدام hooks وحدوده الموارد). يرفع `InvalidTextError` على مُدخل غير صالح |
| `ExplainResult` | فئة بيانات | `input_text`، `preset`، `final_text`، `dialect`، `dialect_confidence`، `steps`، `msa_text`، `coda_text`، `stop_words_summary` + خاصيتا `total_step_count` / `changed_step_count` و`changed_steps()` و`to_dict()` / `to_json()` / `from_dict()` |
| `ExplainStep` | فئة بيانات | `stage` (`"cleaner"` / `"normalizer"`)، `name`، `changed` (يساوي تماماً `before != after`)، `before`، `after`، `summary` حتمي |

الطواقم الجانبية تُبلَّغ ولا تُدمج في السلسلة: إعدادات كلمات الوقف تمتلئ
`stop_words_summary`، وإعدادات `dialect_target` تمتلئ `msa_text` / `coda_text`،
بينما يبقى `final_text` مخرَج المُطبّع — تماماً كما يبلغ
`NormalizationResult`. المكافئ السطري: `aranorm explain [--json]`.
الدليل الكامل: [explain.md](explain.md).

---

## تحويل Buckwalter (Buckwalter Transliteration)

منذ 1.24.0 يقدم أرَنورم مخطط Buckwalter القياسي — القياس الفعلي واحداً
لواحد بين العربية وASCII المستخدم في Quranic Arabic Corpus ومدوّنات LDC
وأدوات معالجة العربية الكلاسيكية — عبر دالتين نقيّتين على جدول تقابلي من
47 محرفاً:

```python
from aranorm import to_buckwalter, from_buckwalter

print(to_buckwalter("السلام عليكم"))
print(from_buckwalter("AlslAm Elykm"))
```

المخرج المنفَّذ فعلاً:

```text
AlslAm Elykm
السلام عليكم
```

| العضو | النوع | العقد |
|---|---|---|
| `to_buckwalter(text)` | دالة | عربي → ASCII. يطبّع بـ NFKC أولاً (تتفكك الحروف المتصلة)، يحوّل محارف المخطط الـ 47، ويمر كل ما عداها دون تغيير. يرفع `InvalidTextError` على إدخال غير نصي ويعيد `""` للنص الفارغ |
| `from_buckwalter(text)` | دالة | ASCII → عربي. يحوّل محارف المخطط الـ 47 ويمر كل ما عداها دون تغيير. يرفع `InvalidTextError` على إدخال غير نصي |
| `aranorm.transliteration.ARABIC_TO_BUCKWALTER` | dict | الجدول الأمامي (47 مدخلاً)؛ جزء من السطح العام للوحدة |
| `aranorm.transliteration.BUCKWALTER_TO_ARABIC` | dict | الجدول العكسي الدقيق |

ضمانة الذهاب والإياب (مثبتة بالاختبارات): لمُدخل مغطى بالجدول بالكامل،
`from_buckwalter(to_buckwalter(t)) == unicodedata.normalize("NFKC", t)`.
وغمض المخطط الموثّق — النص اللاتيني الذي يحوي حروف المخطط (`a`، `I`، `$`…)
يفك إلى حركات عربية — ملازمة للمعيار ومثبت كسلوك. المكافئ السطري:
`aranorm buckwalter [--decode] [--json]`. الدليل الكامل:
[transliteration.md](transliteration.md).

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

اكتشاف الإضافات: مجموعة نقاط الدخول `aranorm.processors` (الأمر `aranorm plugins --strict`).

### `Processor` (صنف مجرد)

أضيق واجهة تنفذها كل معالجة. سمة صنفية واحدة وتابع واحد:

```python
from aranorm import Processor, ProcessorContext

class ShoutRemover(Processor):
    name = "shout_remover"                     # مفتاح السجل + مدخل applied_steps

    def process(self, text: str, context: ProcessorContext | None = None) -> str:
        cleaned = text.replace("!!", "!")
        if context is not None:
            context.record(self.name)
        return cleaned
```

والتوجيه المدمج `Processor._record(context)` ينفّذ عملية `context.record(self.name)` نيابة عنك.

### `ProcessorContext` (فئة بيانات)

حقيبة بيانات وسيطية قابلة للتغيير تمر عبر كل مرحلة في خط الأنابيب — الطريقة المعتمدة للمعالجات كي تتخاطب، وللمستدعي كي يرى ماذا اشتغل.

| العضو | التوقيع | السلوك (متحقق منه) |
|---|---|---|
| `record` | `(step: str)` | يضيف اسم خطوة؛ التكرارات من النداءات المتتالية تُتخطى |
| `record_always` | `(step: str)` | يضيف حتى لو كان الاسم موجوداً |
| `set` | `(key, value)` | تخزين بيانات وسيطية |
| `get` | `(key, default=None)` | قراءة بقيمة احتياطية |
| `merge` | `(other: ProcessorContext)` | إضافة خطوات الآخر (بدون تكرار) + استبدال مفاتيح بياناته |
| `enable_trace` | `()` | بدء تسجيل أزواج `(step, action)` |
| `steps_trace` | `() -> List[Tuple[str, str]]` | الأثر المسجل، متضمناً فعلي `"record"` / `"merge"` |
| `applied_steps` | `List[str]` | أسماء المعالجات التي اشتغلت بالترتيب |
| `metadata` | `Dict[str, Any]` | مخزن حر بين المعالجات |

```python
ctx = ProcessorContext()
ctx.record("alef_normalizer")
ctx.record("alef_normalizer")          # بلا أثر: مكرر
ctx.record_always("alef_normalizer")   # تكرار قسري
ctx.set("source", "twitter")
ctx.get("source")                      # 'twitter'
ctx.get("missing", "fallback")         # 'fallback'

other = ProcessorContext(); other.record("hamza_normalizer"); other.set("lang", "ar")
ctx.merge(other)                       # الخطوات ['alef_normalizer', 'alef_normalizer', 'hamza_normalizer']
ctx.enable_trace()
ctx.record("tatweel_remover")
ctx.steps_trace()                      # [('tatweel_remover', 'record')]
```

### `PluginDiscoveryFailure` (فئة بيانات مجمدة)

إضافة طرفية واحدة فشلت أثناء اكتشاف نقاط الدخول — تظهر داخل `PluginDiscoveryReport.failures` وفي `ProcessorRegistry.discover_report(...)`. والتشخيصات منقّاة: يُحفظ فقط *نوع* الاستثناء ورسالته، أبداً لا آثار التكدس ولا المسارات.

| الحقل | النوع | المعنى |
|---|---|---|
| `name` | `str` | اسم الإضافة / نقطة الدخول |
| `group` | `str` | مجموعة نقاط الدخول (مثل `aranorm.processors`) |
| `error_type` | `str` | اسم صنف الاستثناء |
| `message` | `str` | رسالة الفشل المختصرة |

```python
from aranorm import PluginDiscoveryFailure

failure = PluginDiscoveryFailure(
    name="acme_plugin", group="aranorm.processors",
    error_type="ImportError", message="module not found",
)
failure.to_dict()
# {'name': 'acme_plugin', 'group': 'aranorm.processors',
#  'error_type': 'ImportError', 'message': 'module not found'}
restored = PluginDiscoveryFailure.from_dict(failure.to_dict())
restored == failure        # True — تساوي فئة بيانات مجمدة
```

دالة `from_dict` صارمة: ترفع `ValueError` على الحقول المجهولة أو الناقصة أو القيم غير النصية — استخدمها للتحقق من JSON غير موثوق (مثل سجلات فشل الإضافات) قبل حفظه.

---

## الثوابت العامة

ستة ثوابت على مستوى الوحدة تثبّت صيغ الملفات وحدود الأمان. وهي جزء من العقد العام — آمنة للاستيراد والمقارنة.

| الثابت | القيمة | يحمي |
|---|---|---|
| `CHECKPOINT_SCHEMA_VERSION` | `1` | مخطط ملف `StreamCheckpoint` |
| `PIPELINE_SPEC_SCHEMA_VERSION` | `1` | مخطط JSON الخاص بـ `PipelineSpec` |
| `DEFAULT_CHECKPOINT_MAX_BYTES` | `1048576` (1 ميبايت) | أقصى حجم ملف نقطة فحص مقبول عند الاستئناف |
| `DEFAULT_FINGERPRINT_CHUNK_BYTES` | `1048576` (1 ميبايت) | حجم قطعة `fingerprint_file` المتدفقة |
| `DEFAULT_MAX_SPEC_BYTES` | `1048576` (1 ميبايت) | أقصى حمل `PipelineSpec.from_json` / `read_file` |
| `DEFAULT_SESSION_LOCK_SUFFIX` | `'.lock'` | لاحقة ملفات قفل `StreamingSession` |

```python
import aranorm

aranorm.CHECKPOINT_SCHEMA_VERSION          # 1
aranorm.PIPELINE_SPEC_SCHEMA_VERSION       # 1
aranorm.DEFAULT_CHECKPOINT_MAX_BYTES       # 1048576
aranorm.DEFAULT_FINGERPRINT_CHUNK_BYTES    # 1048576
aranorm.DEFAULT_MAX_SPEC_BYTES             # 1048576
aranorm.DEFAULT_SESSION_LOCK_SUFFIX        # '.lock'
```

---

## المعالجة المتدفقة (Streaming)

```python
from aranorm import StreamingSession, StreamCheckpoint, StreamingSessionReport, fingerprint_file

fingerprint_file(path, chunk_bytes=1_048_576) -> str            # SHA-256 متدفق

session = StreamingSession(
    pipeline, source_path, output_path, checkpoint_path,
    batch_size=32, n_workers=1, on_error=None,
    cancellation_token=None, max_input_bytes=1_073_741_824, lock_enabled=False,
)
report = session.run(resume=True)   # -> StreamingSessionReport(processed_count,
                                    #    next_index, resumed, completed, cancelled)
```

ثوابت نقطة الفحص: بصمة SHA-256 للمصدر + بصمة خط الأنابيب + مسار الإخراج يجب أن تتطابق جميعها، وإلا `CheckpointError`. تعديل المصدر أثناء التشغيل → `StreamingSourceChangedError`. عملية أخرى تحمل القفل → `StreamingSessionConflictError`. راجع [دليل التدفق](streaming.md).

---

## الأدوات المساعدة (Utils)

```python
from aranorm.utils import (
    # التقسيم
    ArabicTokenizer, word_tokenize, sent_tokenize,        # فئات Token وSentence
    # التجذيع والجذور
    ArabicStemmer, stem, stem_sentence, RootExtractor, extract_root,
    # اللغة ولوحات المفاتيح
    LanguageDetector, detect_language, is_arabic,
    ArabicKeyboardFixer, fix_keyboard_text,
    # المطابقة الضبابية
    FuzzyArabicMatcher, fuzzy_search, blended_similarity, canonical_form,
    # الإحصاء
    compute_stats, compare_stats,                          # فئة TextStats
    # التقطيع
    TextChunker, chunk_text,                               # فئة TextChunk
    # التخزين المؤقت
    NormalizationCache,                                    # LRU + single-flight
    # التصدير
    BatchExporter, StreamingBatchExporter, export_jsonl,   # csv/json/jsonl
    # التقدم
    ProgressCallback, ConsoleProgressCallback, TqdmProgressCallback, NoOpProgressCallback,
    # مساعدات نقية
    normalize_alef, remove_diacritics, normalize_unicode, collapse_whitespace,
    strip_punctuation, levenshtein, contains_arabic,
)
from aranorm.utils.dialect_depth import DialectAnalyzer, analyze_dialect  # تنقيط المناطق
from aranorm.utils.validators import validate_text
```

أبرز النقاط:

```python
NormalizationCache(pipeline, maxsize=4096)     # ‎.process (single-flight)‎ و‎.stats()‎ و‎.invalidate()‎
compute_stats(text, top_n=10) -> TextStats     # 18 مقياساً بينها readability_score
ArabicStemmer(strip_prefixes=True, strip_suffixes=True).stem("والكتب")  # → كتب
BatchExporter(results).to_csv/to_json/to_jsonl/to_dataframe
```

---

## الـ Lemmatization والـ Stemming

طبقة الإرجاع الصرفي — الدليل الكامل بكل الخلفيات في
[الـ Lemmatization والـ Stemming](lemmatization-stemming.md)؛ وهذا القسم هو
المرجع على مستوى التواقيع. كل المخرجات منفَّذة على الإصدار.

`aranorm.lemmatization` — المُرجِّعات (`builtin` و `alma`/`sinatools` و `camel` و `farasa`):

```python
from aranorm import (
    AraNormLemmatizer,        # المُرجِّع الخفيف المدمج، صفر تبعيات
    SinaToolsLemmatizer,      # Alma (معجم Qabas) عبر SinaTools — aranorm[sinatools]
    AlmaLemmatizer,           # اسم بديل لـ SinaToolsLemmatizer
    CamelToolsLemmatizer,     # محرك MLE من CAMeL Tools — aranorm[camel]
    FarasaLemmatizer,         # فارسا من QCRI عبر farasapy — aranorm[farasa]
    LemmaResult,              # dataclass مجمّد: word, lemma, backend, pos, root
    get_lemmatizer,           # get_lemmatizer(backend) -> BaseLemmatizer
    available_lemmatizers,    # {backend: installed}
    lemmatize,                # lemmatize(word_or_text, backend="builtin") -> str
    lemmatize_words,          # lemmatize_words(words, backend="builtin") -> List[str]
)

AraNormLemmatizer().lemmatize("يكتبون")        # 'كتب'      (منفَّذ)
AraNormLemmatizer().lemmatize("المدارس")        # 'مدرسة'     (منفَّذ)
lemmatize("يقول")                               # 'قال'      (منفَّذ)
lemmatize_words(["المدارس", "يكتبون"])           # ['مدرسة', 'كتب']  (منفَّذ)
SinaToolsLemmatizer(task="full", flag="1")     # task: lemmatization | pos | root | full
CamelToolsLemmatizer().lemmatize_words(["سوف", "نقرأ", "الكتب"])
FarasaLemmatizer(binary_path="/path/to/FarasaLemmaJar.jar", interactive=False)
lemmatize_detailed("يقول").to_dict()
# {'word': 'يقول', 'lemma': 'قال', 'backend': 'builtin', 'pos': None, 'root': None}
```

تتشارك أصناف المُرجِّعات واجهة `BaseLemmatizer`: ‎`lemmatize(word)` و
`lemmatize_words(words)` و `lemmatize_text(text)` و `lemmatize_detailed(word)`
و `is_available()`.

`aranorm.stemming` — المُقطِّعات (`builtin` و `tashaphyne` و `arlstem` و `arlstem2` و `farasa`):

```python
from aranorm import (
    AraNormLightStemmer,      # يغلّف aranorm.utils.stemmer.ArabicStemmer
    TashaphyneStemmer,        # مُقطِّع طه زروقي الخفيف — aranorm[tashaphyne]
    ARLStemStemmer,           # ARLSTem من NLTK — aranorm[arlstem]
    ARLStem2Stemmer,          # ARLSTem2 من NLTK (يضيف الأواسيق والدسائح) — aranorm[arlstem]
    FarasaStemmer,            # فارسا من QCRI عبر farasapy — aranorm[farasa]
    StemResult,              # dataclass مجمّد: word, stem, backend, root, prefix, suffix
    get_stemmer,              # get_stemmer(backend) -> BaseStemmer
    available_stemmers,       # {backend: installed}
    stem_word,                # stem_word(word, backend="builtin") -> str
    stem_words,              # stem_words(words, backend="builtin") -> List[str]
    stem_text,               # stem_text(text, backend="builtin") -> str
)

AraNormLightStemmer().stem("المدارس")           # 'مدارس'    (منفَّذ)
stem_word("المدارس")                            # 'مدارس'    (منفَّذ)
stem_words(["المدارس", "يكتبون", "الدروس"])      # ['مدارس', 'يكتب', 'دروس']  (منفَّذ)
stem_text("يكتبون الدروس بانتظام")               # 'يكتب دروس انتظام'  (منفَّذ)
TashaphyneStemmer().stem("يكتبون")              # 'كتب'     (منفَّذ، Tashaphyne 0.3.6)
ARLStemStemmer().stem("يكتبون")                 # 'يكتب'    (منفَّذ، NLTK)
stem_detailed("يكتبون", backend="tashaphyne").to_dict()
# {'word': 'يكتبون', 'stem': 'كتب', 'backend': 'tashaphyne', 'root': 'كتب',
#  'prefix': 'ي', 'suffix': 'ون'}
```

تتشارك أصناف المُقطِّعات واجهة `BaseStemmer`: ‎`stem(word)` و
`stem_words(words)` و `stem_text(text)` و `stem_detailed(word)` و
`is_available()`. ويرفع كلا السجلَّين `ValueError` عند خلفية غير معروفة،
و`ImportError` مع تلميح `pip install aranorm[extra]` الدقيق عند غياب تبعيات
الخلفية (فشل سريع عند الإنشاء).

سطر الأوامر: `aranorm lemmatize [--backend] [--json] [--list-backends]` و
`aranorm stem [--backend] [--detail] [--json] [--list-backends]`.

---

## الاستثناءات (Exceptions)

الجميع يرث من `AraNormError` (رسم التسلسل الهرمي في [دليل البنية](architecture.md)):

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

اختيارية — تتطلب الإضافات `[ml]` / `[camel]` (راجع [دليل التكاملات](integrations.md)):

```python
from aranorm.models import CODAModel, MSAModel, DialectIDModel

coda = CODAModel("CAMeL-Lab/arabart")   # أي HF Seq2Seq؛ يُنزَّل عند أول استخدام
coda.normalize("شلونك اليوم") -> str

msa = MSAModel("Helsinki-NLP/opus-mt-ar-ar")
msa.normalize_batch([...]) -> List[str]

did = DialectIDModel(supported_dialects=["EGY", "GLF"])   # يحتاج aranorm[camel]
did.predict("إزيك عامل إيه") -> ("EGY", 0.9)
```
