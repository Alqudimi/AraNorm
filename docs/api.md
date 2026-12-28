# API Reference — المرجع البرمجي

The complete public API surface of AraNorm 1.46.0, organized by module. Every symbol listed here is exported from the top-level `aranorm` package (or from one of its eight public sub-modules), typed, and covered by tests. Since 1.21.0 the top-level package exposes all 33 one-shot `analyze_*` functions directly — one import is enough for the whole analysis surface. All examples in this page were executed against the released package; shown outputs are real.

Import roots:

```python
import aranorm                          # pipeline, config, runtime, streaming, exceptions + all 33 one-shot analyze_* functions
from aranorm.analysis import ...        # 163-name analysis toolkit (every analyzer family)
from aranorm.processors import ...      # all processor classes (full catalogue)
from aranorm.utils import ...           # tokenizers, stemmers, cache, exporters
from aranorm.integrations import ...    # pandas, sklearn, spaCy, NLTK, HF adapters
from aranorm.models import ...          # CODAModel, MSAModel, DialectIDModel
```

---

## Complete symbol index

Every public name importable from `import aranorm`, grouped by theme. All names link to their section below.

| Symbol | Kind | Section |
|---|---|---|
| `ArabicNormalizationPipeline` | class | [Pipeline](#pipeline) |
| `PipelineBuilder` | class | [Pipeline](#pipeline) |
| `NormalizationResult` | dataclass | [Pipeline](#pipeline) |
| `PipelineConfig` | dataclass | [PipelineConfig](#pipelineconfig) |
| `Preset` | enum | [PipelineConfig](#pipelineconfig) |
| `DialectTarget` | enum | [PipelineConfig](#pipelineconfig) |
| `ResourceLimits` | frozen dataclass | [PipelineConfig](#pipelineconfig) |
| `StopWordsConfig` | frozen dataclass | [StopWordsConfig](#stopwordsconfig) |
| `StopWordsRegistry` | class | [StopWordsConfig](#stopwordsconfig) |
| `BatchProcessingPolicy` | class | [Batch contracts](#batch-contracts) |
| `BatchRetryPolicy` | class | [Batch contracts](#batch-contracts) |
| `BatchRetryReport` | dataclass | [Batch contracts](#batch-contracts) |
| `BatchProcessingError` | exception | [Batch contracts](#batch-contracts) |
| `CancellationToken` | class | [Batch contracts](#batch-contracts) |
| `PipelineHooks` | class | [Batch contracts](#batch-contracts) |
| `analyze_anaphora` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_batch` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_coherence` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_complexity` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_contrast` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_corpus` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_dates` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_diff` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_emotions` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_entities` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_figurative` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_fillers` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_idioms` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_keywords` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_loanwords` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_numeric` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_profile` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_pronoun` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_quality` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_quotations` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_readability` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_rhythm` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_root_density` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_rquestions` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_sentiment` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_similarity` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_similarity_matrix` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_spelling` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_style` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_summary` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_topics` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_word_frequency` | function | [Analysis entry points](#analysis-entry-points) |
| `analyze_wordplay` | function | [Analysis entry points](#analysis-entry-points) |
| `BatchAnalyzer` | class | [Analysis entry points](#analysis-entry-points) |
| `BatchAnalysisReport` | dataclass | [Analysis entry points](#analysis-entry-points) |
| `QualityDistribution` | dataclass | [Analysis entry points](#analysis-entry-points) |
| `QualityScoreAnalyzer` | class | [Analysis entry points](#analysis-entry-points) |
| `TextQualityScore` | dataclass | [Analysis entry points](#analysis-entry-points) |
| `SpellingAnalyzer` | class | [Analysis entry points](#analysis-entry-points) |
| `SpellingReport` | dataclass | [Analysis entry points](#analysis-entry-points) |
| `PipelineRuntime` | class | [Runtime & specs](#runtime--specs) |
| `ReloadResult` | frozen dataclass | [Runtime & specs](#runtime--specs) |
| `RuntimeHealth` | frozen dataclass | [Runtime & specs](#runtime--specs) |
| `PipelineSpec` | frozen dataclass | [Runtime & specs](#runtime--specs) |
| `capabilities` | function | [Capability manifest](#capability-manifest) |
| `CapabilitiesManifest` | frozen dataclass | [Capability manifest](#capability-manifest) |
| `MANIFEST_SCHEMA_VERSION` | constant | [Capability manifest](#capability-manifest) |
| `explain_normalization` | function | [Explain surface](#explain-surface) |
| `ExplainResult` | dataclass | [Explain surface](#explain-surface) |
| `ExplainStep` | dataclass | [Explain surface](#explain-surface) |
| `to_buckwalter` | function | [Buckwalter transliteration](#buckwalter-transliteration) |
| `from_buckwalter` | function | [Buckwalter transliteration](#buckwalter-transliteration) |
| `normalize` | function | [One-call normalization](#one-call-normalization) |
| `normalize_detailed` | function | [One-call normalization](#one-call-normalization) |
| `similarity` | function | [One-call comparison](#one-call-comparison) |
| `compare_texts` | function | [One-call comparison](#one-call-comparison) |
| `most_similar` | function | [One-call comparison](#one-call-comparison) |
| `deduplicate` | function | [One-call comparison](#one-call-comparison) |
| `SimilarityMatch` | dataclass | [One-call comparison](#one-call-comparison) |
| `DuplicateRecord` | dataclass | [One-call comparison](#one-call-comparison) |
| `DeduplicationResult` | dataclass | [One-call comparison](#one-call-comparison) |
| `diagnose` | function | [One-call diagnosis](#one-call-diagnosis) |
| `DiagnoseResult` | frozen dataclass | [One-call diagnosis](#one-call-diagnosis) |
| `Finding` | frozen dataclass | [One-call diagnosis](#one-call-diagnosis) |
| `extract` | function | [One-call extraction](#one-call-extraction) |
| `ExtractResult` | frozen dataclass | [One-call extraction](#one-call-extraction) |
| `ExtractedEntity` | frozen dataclass | [One-call extraction](#one-call-extraction) |
| `EXTRACT_KINDS` | constant | [One-call extraction](#one-call-extraction) |
| `redact` | function | [One-call redaction](#one-call-redaction) |
| `RedactResult` | frozen dataclass | [One-call redaction](#one-call-redaction) |
| `RedactedToken` | frozen dataclass | [One-call redaction](#one-call-redaction) |
| `REDACT_TOKENS` | constant | [One-call redaction](#one-call-redaction) |
| `tokenize` | function | [One-call tokenization](#one-call-tokenization) |
| `sentences` | function | [One-call tokenization](#one-call-tokenization) |
| `TokenizationResult` | frozen dataclass | [One-call tokenization](#one-call-tokenization) |
| `TextToken` | frozen dataclass | [One-call tokenization](#one-call-tokenization) |
| `SentenceResult` | frozen dataclass | [One-call tokenization](#one-call-tokenization) |
| `SentenceSpan` | frozen dataclass | [One-call tokenization](#one-call-tokenization) |
| `TOKEN_KINDS` | constant | [One-call tokenization](#one-call-tokenization) |
| `summarize` | function | [One-call summarization](#one-call-summarization) |
| `SummaryResult` | dataclass | [One-call summarization](#one-call-summarization) |
| `sentiment` | function | [One-call insights](#one-call-insights) |
| `SentimentResult` | dataclass | [One-call insights](#one-call-insights) |
| `keywords` | function | [One-call insights](#one-call-insights) |
| `KeywordResult` | dataclass | [One-call insights](#one-call-insights) |
| `dialect` | function | [One-call dialect identification](#one-call-dialect-identification) |
| `DialectIdentification` | dataclass | [One-call dialect identification](#one-call-dialect-identification) |
| `ALL_DIALECT_LABELS` | frozenset | [One-call dialect identification](#one-call-dialect-identification) |
| `readability` | function | [One-call assessment](#one-call-assessment) |
| `ReadabilityResult` | dataclass | [One-call assessment](#one-call-assessment) |
| `emotions` | function | [One-call assessment](#one-call-assessment) |
| `EmotionAnalysisResult` | dataclass | [One-call assessment](#one-call-assessment) |
| `EmotionCounts` | dataclass | [One-call assessment](#one-call-assessment) |
| `wordplay` | function | [One-call wordplay](#one-call-wordplay) |
| `WordplayResult` | dataclass | [One-call wordplay](#one-call-wordplay) |
| `WordplayMention` | dataclass | [One-call wordplay](#one-call-wordplay) |
| `entities` | function | [One-call understanding](#one-call-understanding) |
| `EntityAnalysisResult` | dataclass | [One-call understanding](#one-call-understanding) |
| `EntitySpan` | dataclass | [One-call understanding](#one-call-understanding) |
| `ENTITY_TYPES` | constant | [One-call understanding](#one-call-understanding) |
| `topics` | function | [One-call understanding](#one-call-understanding) |
| `TopicClassificationResult` | dataclass | [One-call understanding](#one-call-understanding) |
| `TopicScore` | dataclass | [One-call understanding](#one-call-understanding) |
| `ALL_TOPICS` | constant | [One-call understanding](#one-call-understanding) |
| `style` | function | [One-call style](#one-call-style) |
| `StyleAnalysisResult` / `StyleSignals` | dataclass | [One-call style](#one-call-style) |
| `figurate` | function | [One-call rhetoric](#one-call-rhetoric) |
| `FigurativeResult` / `FigureOccurrence` | dataclass | [One-call rhetoric](#one-call-rhetoric) |
| `rhythm` | function | [One-call rhetoric](#one-call-rhetoric) |
| `RhythmResult` / `SajPair` | dataclass | [One-call rhetoric](#one-call-rhetoric) |
| `loans` | function | [One-call lexis](#one-call-lexis) |
| `LoanwordResult` / `LoanwordSpan` | dataclass | [One-call lexis](#one-call-lexis) |
| `roots` | function | [One-call lexis](#one-call-lexis) |
| `RootDensityResult` | dataclass | [One-call lexis](#one-call-lexis) |
| `fillers` | function | [One-call lexis](#one-call-lexis) |
| `FillerResult` / `FillerSpan` / `RepetitionSpan` | dataclass | [One-call lexis](#one-call-lexis) |
| `complexity` | function | [One-call lexis](#one-call-lexis) |
| `ComplexityResult` | dataclass | [One-call lexis](#one-call-lexis) |
| `anaphora` | function | [One-call discourse](#one-call-discourse) |
| `AnaphoraResult` / `AnaphoraMention` | dataclass | [One-call discourse](#one-call-discourse) |
| `coherence` | function | [One-call discourse](#one-call-discourse) |
| `CoherenceScore` / `CoherenceBreakdown` | dataclass | [One-call discourse](#one-call-discourse) |
| `rquestions` | function | [One-call discourse](#one-call-discourse) |
| `RhetoricalQuestionsResult` / `RhetoricalQuestion` | dataclass | [One-call discourse](#one-call-discourse) |
| `quotation` | function | [One-call discourse](#one-call-discourse) |
| `QuotationResult` / `QuotationSpan` | dataclass | [One-call discourse](#one-call-discourse) |
| `dates` | function | [One-call signals](#one-call-signals) |
| `DateResult` / `DateSpan` | dataclass | [One-call signals](#one-call-signals) |
| `numbers` | function | [One-call signals](#one-call-signals) |
| `NumericResult` / `NumericSpan` | dataclass | [One-call signals](#one-call-signals) |
| `pronouns` | function | [One-call signals](#one-call-signals) |
| `PronounTextResult` / `PronounMention` / `PronounAnalysisResult` / `CliticSegment` | dataclass | [One-call signals](#one-call-signals) |
| `spelling` | function | [One-call signals](#one-call-signals) |
| `SpellingReport` / `SpellingCorrection` | dataclass | [One-call signals](#one-call-signals) |
| `profile` | function | [One-call text metrics](#one-call-text-metrics) |
| `ProfilerResult` / `ProfilerInsight` | dataclass | [One-call text metrics](#one-call-text-metrics) |
| `quality` | function | [One-call text metrics](#one-call-text-metrics) |
| `TextQualityScore` / `ComponentScore` | dataclass | [One-call text metrics](#one-call-text-metrics) |
| `wordfreq` | function | [One-call text metrics](#one-call-text-metrics) |
| `WordFrequencyResult` / `FrequencyEntry` | dataclass | [One-call text metrics](#one-call-text-metrics) |
| `idioms` | function | [One-call text metrics](#one-call-text-metrics) |
| `IdiomAnalysisResult` / `IdiomSpan` | dataclass | [One-call text metrics](#one-call-text-metrics) |
| `textanalysis` | function | [One-call text analysis](#one-call-text-analysis) |
| `TextAnalysisResult` | dataclass | [One-call text analysis](#one-call-text-analysis) |
| `contrast` | function | [One-call text analysis](#one-call-text-analysis) |
| `ContrastResult` / `ContrastPair` | dataclass | [One-call text analysis](#one-call-text-analysis) |
| `report` | function | [One-call composite reporting](#one-call-composite-reporting) |
| `TextReport` | dataclass | [One-call composite reporting](#one-call-composite-reporting) |
| `chunk` | function | [One-call chunking](#one-call-chunking) |
| `corpus` | function | [One-call corpus toolkit](#one-call-corpus-toolkit) |
| `overlap` | function | [One-call corpus toolkit](#one-call-corpus-toolkit) |
| `corpus_compare` / `corpus_stopwords` | function | [One-call corpus toolkit](#one-call-corpus-toolkit) |
| `diff` / `diff_from_normalization` | function | [One-call corpus toolkit](#one-call-corpus-toolkit) |
| `matrix` | function | [One-call corpus toolkit](#one-call-corpus-toolkit) |
| `CorpusAnalysisResult` / `DocumentStats` / `DocumentDistinctiveness` / `OverlapAnalysisResult` / `CorpusStopWordsResult` / `TextDiffResult` / `DiffToken` / `SimilarityMatrixResult` / `ClosestPair` | dataclass | [One-call corpus toolkit](#one-call-corpus-toolkit) |
| `ngrams` / `collocations` / `concordance` | function | [One-call n-grams & collocations](#one-call-n-grams--collocations) |
| `NGramResult` / `NGramEntry` / `NGramAnalyzer` / `CollocationResult` / `CollocationPair` / `ConcordanceResult` / `ConcordanceLine` | dataclass/class | [One-call n-grams & collocations](#one-call-n-grams--collocations) |
| `batch` | function | [One-call batch analysis](#one-call-batch-analysis) |
| `BatchAnalysisReport` / `BatchAnalyzer` / `QualityDistribution` | dataclass/class | [One-call batch analysis](#one-call-batch-analysis) |
| `dedupe` | function | [One-call duplicate detection](#one-call-duplicate-detection) |
| `DedupeReport` / `DedupeAnalyzer` / `DuplicatePair` / `DedupeCluster` | dataclass/class | [One-call duplicate detection](#one-call-duplicate-detection) |
| `search` | function | [One-call BM25 corpus search](#one-call-bm25-corpus-search) |
| `SearchResult` / `SearchAnalyzer` / `SearchHit` | dataclass/class | [One-call BM25 corpus search](#one-call-bm25-corpus-search) |
| `cluster` | function | [One-call corpus clustering](#one-call-corpus-clustering) |
| `ClusterReport` / `ClusterAnalyzer` / `ClusterLink` / `TextCluster` | dataclass/class | [One-call corpus clustering](#one-call-corpus-clustering) |
| `corpus_topics(texts)` | function | [One-call corpus topics](#one-call-corpus-topics) |
| `TopicCorpusReport` / `TopicCorpusAnalyzer` / `TopicDoc` | dataclass/class | [One-call corpus topics](#one-call-corpus-topics) |
| `timeline(texts)` | function | [One-call corpus temporal timeline](#one-call-corpus-temporal-timeline) |
| `TimelineReport` / `TimelineAnalyzer` / `TimelineDoc` | dataclass/class | [One-call corpus temporal timeline](#one-call-corpus-temporal-timeline) |
| `corpus_sentiment(texts)` | function | [One-call corpus sentiment](#one-call-corpus-sentiment) |
| `SentimentCorpusReport` / `SentimentCorpusAnalyzer` / `SentimentDoc` | dataclass/class | [One-call corpus sentiment](#one-call-corpus-sentiment) |
| `corpus_emotions(texts)` | function | [One-call corpus emotions](#one-call-corpus-emotions) |
| `EmotionCorpusReport` / `EmotionCorpusAnalyzer` / `EmotionDoc` | dataclass/class | [One-call corpus emotions](#one-call-corpus-emotions) |
| `corpus_entities(texts)` | function | [One-call corpus entities](#one-call-corpus-entities) |
| `EntityCorpusReport` / `EntityCorpusAnalyzer` / `EntityDoc` | dataclass/class | [One-call corpus entities](#one-call-corpus-entities) |
| `corpus_readability(texts)` | function | [One-call corpus readability](#one-call-corpus-readability) |
| `ReadabilityCorpusReport` / `ReadabilityCorpusAnalyzer` / `ReadabilityDoc` | dataclass/class | [One-call corpus readability](#one-call-corpus-readability) |
| `corpus_dialects(texts)` | function | [One-call corpus dialect identification](#one-call-corpus-dialect-identification) |
| `DialectCorpusReport` / `DialectCorpusAnalyzer` / `DialectDoc` | dataclass/class | [One-call corpus dialect identification](#one-call-corpus-dialect-identification) |
| `corpus_style(texts)` | function | [One-call corpus style](#one-call-corpus-style) |
| `StyleCorpusReport` / `StyleCorpusAnalyzer` / `StyleDoc` | dataclass/class | [One-call corpus style](#one-call-corpus-style) |
| `corpus_keywords(texts)` | function | [One-call corpus keywords](#one-call-corpus-keywords) |
| `KeywordCorpusReport` / `KeywordCorpusAnalyzer` / `KeywordDoc` | dataclass/class | [One-call corpus keywords](#one-call-corpus-keywords) |
| `corpus_complexity(texts)` | function | [One-call corpus complexity](#one-call-corpus-complexity) |
| `ComplexityCorpusReport` / `ComplexityCorpusAnalyzer` / `ComplexityDoc` | dataclass/class | [One-call corpus complexity](#one-call-corpus-complexity) |
| `corpus_quality(texts)` | function | [One-call corpus quality](#one-call-corpus-quality) |
| `corpus_summarize(texts)` | function | [One-call corpus summarization](#one-call-corpus-summarization) |
| `corpus_spelling(texts)` | function | [One-call corpus spelling](#one-call-corpus-spelling) |
| `SpellingCorpusReport` / `SpellingCorpusAnalyzer` / `SpellingDoc` | dataclass/class | [One-call corpus spelling](#one-call-corpus-spelling) |
| `corpus_fillers(texts)` | function | [One-call corpus fillers](#one-call-corpus-fillers) |
| `FillerCorpusReport` / `FillerCorpusAnalyzer` / `FillerDoc` | dataclass/class | [One-call corpus fillers](#one-call-corpus-fillers) |
| `corpus_loanwords(texts)` | function | [One-call corpus loanwords](#one-call-corpus-loanwords) |
| `LoanwordCorpusReport` / `LoanwordCorpusAnalyzer` / `LoanwordDoc` | dataclass/class | [One-call corpus loanwords](#one-call-corpus-loanwords) |
| `corpus_roots(texts)` | function | [One-call corpus roots](#one-call-corpus-roots) |
| `RootCorpusReport` / `RootCorpusAnalyzer` / `RootDoc` | dataclass/class | [One-call corpus roots](#one-call-corpus-roots) |
| `corpus_idioms(texts)` | function | [One-call corpus idioms](#one-call-corpus-idioms) |
| `IdiomCorpusReport` / `IdiomCorpusAnalyzer` / `IdiomDoc` | dataclass/class | [One-call corpus idioms](#one-call-corpus-idioms) |
| `corpus_dates(texts)` | function | [One-call corpus dates](#one-call-corpus-dates) |
| `DateCorpusReport` / `DateCorpusAnalyzer` / `DateDoc` | dataclass/class | [One-call corpus dates](#one-call-corpus-dates) |
| `corpus_figurative(texts)` | function | [One-call corpus figurative](#one-call-corpus-figurative) |
| `FigurativeCorpusReport` / `FigurativeCorpusAnalyzer` / `FigurativeDoc` | dataclass/class | [One-call corpus figurative](#one-call-corpus-figurative) |
| `corpus_numbers(texts)` | function | [One-call corpus numbers](#one-call-corpus-numbers) |
| `NumbersCorpusReport` / `NumbersCorpusAnalyzer` / `NumberDoc` | dataclass/class | [One-call corpus numbers](#one-call-corpus-numbers) |
| `corpus_pronouns(texts)` | function | [One-call corpus attached pronouns](#one-call-corpus-attached-pronouns) |
| `corpus_rhythm(texts)` | function | [One-call corpus rhythm](#one-call-corpus-rhythm) |
| `corpus_quotations(texts)` | function | [One-call corpus quotations](#one-call-corpus-quotations) |
| `QuotationCorpusReport` / `QuotationCorpusAnalyzer` / `QuotationDoc` | dataclass/class | [One-call corpus quotations](#one-call-corpus-quotations) |
| `PronounsCorpusReport` / `PronounsCorpusAnalyzer` / `PronounDoc` | dataclass/class | [One-call corpus attached pronouns](#one-call-corpus-attached-pronouns) |
| `QualityCorpusReport` / `QualityCorpusAnalyzer` / `QualityDoc` | dataclass/class | [One-call corpus quality](#one-call-corpus-quality) |
| `chunk_text` | function | [One-call chunking](#one-call-chunking) |
| `TextChunk` / `TextChunker` | dataclass/class | [One-call chunking](#one-call-chunking) |
| `ProcessingMetrics` | class | [Metrics & registry](#metrics--registry) |
| `ProcessingMetricsSnapshot` | dataclass | [Metrics & registry](#metrics--registry) |
| `Processor` | ABC | [Metrics & registry](#metrics--registry) |
| `ProcessorContext` | dataclass | [Metrics & registry](#metrics--registry) |
| `ProcessorRegistry` | class | [Metrics & registry](#metrics--registry) |
| `ProcessorFactory` | class | [Metrics & registry](#metrics--registry) |
| `PluginDiscoveryReport` | dataclass | [Metrics & registry](#metrics--registry) |
| `PluginDiscoveryFailure` | frozen dataclass | [Metrics & registry](#metrics--registry) |
| `ProcessorNotFoundError` | exception | [Metrics & registry](#metrics--registry) |
| `CHECKPOINT_SCHEMA_VERSION` | constant | [Public constants](#public-constants) |
| `PIPELINE_SPEC_SCHEMA_VERSION` | constant | [Public constants](#public-constants) |
| `DEFAULT_CHECKPOINT_MAX_BYTES` | constant | [Public constants](#public-constants) |
| `DEFAULT_FINGERPRINT_CHUNK_BYTES` | constant | [Public constants](#public-constants) |
| `DEFAULT_MAX_SPEC_BYTES` | constant | [Public constants](#public-constants) |
| `DEFAULT_SESSION_LOCK_SUFFIX` | constant | [Public constants](#public-constants) |
| `StreamingSession` | class | [Streaming](#streaming) |
| `StreamCheckpoint` | dataclass | [Streaming](#streaming) |
| `StreamingSessionReport` | dataclass | [Streaming](#streaming) |
| `StreamingSessionError` | exception | [Streaming](#streaming) |
| `StreamingSessionConflictError` | exception | [Streaming](#streaming) |
| `StreamingSourceChangedError` | exception | [Streaming](#streaming) |
| `CheckpointError` | exception | [Streaming](#streaming) |
| `fingerprint_file` | function | [Streaming](#streaming) |
| `LemmaResult` | frozen dataclass | [Lemmatization & stemming](#lemmatization--stemming) |
| `AraNormLemmatizer` | class | [Lemmatization & stemming](#lemmatization--stemming) |
| `SinaToolsLemmatizer` / `AlmaLemmatizer` | class (alias) | [Lemmatization & stemming](#lemmatization--stemming) |
| `CamelToolsLemmatizer` | class | [Lemmatization & stemming](#lemmatization--stemming) |
| `FarasaLemmatizer` | class | [Lemmatization & stemming](#lemmatization--stemming) |
| `get_lemmatizer` | function | [Lemmatization & stemming](#lemmatization--stemming) |
| `available_lemmatizers` | function | [Lemmatization & stemming](#lemmatization--stemming) |
| `lemmatize` | function | [Lemmatization & stemming](#lemmatization--stemming) |
| `lemmatize_words` | function | [Lemmatization & stemming](#lemmatization--stemming) |
| `StemResult` | frozen dataclass | [Lemmatization & stemming](#lemmatization--stemming) |
| `AraNormLightStemmer` | class | [Lemmatization & stemming](#lemmatization--stemming) |
| `TashaphyneStemmer` | class | [Lemmatization & stemming](#lemmatization--stemming) |
| `ARLStemStemmer` | class | [Lemmatization & stemming](#lemmatization--stemming) |
| `ARLStem2Stemmer` | class | [Lemmatization & stemming](#lemmatization--stemming) |
| `FarasaStemmer` | class | [Lemmatization & stemming](#lemmatization--stemming) |
| `get_stemmer` | function | [Lemmatization & stemming](#lemmatization--stemming) |
| `available_stemmers` | function | [Lemmatization & stemming](#lemmatization--stemming) |
| `stem_word` | function | [Lemmatization & stemming](#lemmatization--stemming) |
| `stem_words` | function | [Lemmatization & stemming](#lemmatization--stemming) |
| `stem_text` | function | [Lemmatization & stemming](#lemmatization--stemming) |
| (utils namespace) | module | [Utils](#utils) |
| `AraNormError` | exception | [Exceptions](#exceptions-1) |
| `NormalizationError` | exception | [Exceptions](#exceptions-1) |
| `DialectDetectionError` | exception | [Exceptions](#exceptions-1) |
| `InvalidTextError` | exception | [Exceptions](#exceptions-1) |
| `ConfigurationError` | exception | [Exceptions](#exceptions-1) |
| `ProcessingTimeoutError` | exception | [Exceptions](#exceptions-1) |
| `ProcessingCancelledError` | exception | [Exceptions](#exceptions-1) |
| `DataLoadError` | exception | [Exceptions](#exceptions-1) |
| `IntegrationUnavailableError` | exception | [Exceptions](#exceptions-1) |
| (models namespace) | module | [Models](#models-1) |

Public sub-modules re-exported at the top level: `aranorm.analysis`, `aranorm.core`, `aranorm.exceptions`, `aranorm.lemmatization`, `aranorm.processors`, `aranorm.stages`, `aranorm.stemming`, `aranorm.utils`.

---

## Table of contents

1. [Pipeline](#pipeline)
2. [One-call normalization](#one-call-normalization)
3. [One-call comparison](#one-call-comparison)
4. [One-call diagnosis](#one-call-diagnosis)
5. [One-call extraction](#one-call-extraction)
6. [One-call redaction](#one-call-redaction)
7. [One-call tokenization](#one-call-tokenization)
8. [One-call summarization](#one-call-summarization)
9. [One-call insights](#one-call-insights)
10. [One-call dialect identification](#one-call-dialect-identification)
11. [One-call assessment](#one-call-assessment)
12. [One-call wordplay](#one-call-wordplay)
13. [One-call understanding](#one-call-understanding)
14. [One-call style](#one-call-style)
15. [One-call rhetoric](#one-call-rhetoric)
16. [One-call lexis](#one-call-lexis)
17. [One-call discourse](#one-call-discourse)
18. [One-call signals](#one-call-signals)
19. [One-call text metrics](#one-call-text-metrics)
20. [One-call text analysis](#one-call-text-analysis)
21. [One-call composite reporting](#one-call-composite-reporting)
22. [One-call chunking](#one-call-chunking)
23. [One-call corpus toolkit](#one-call-corpus-toolkit)
24. [One-call n-grams & collocations](#one-call-n-grams--collocations)
25. [One-call batch analysis](#one-call-batch-analysis)
26. [One-call duplicate detection](#one-call-duplicate-detection)
27. [One-call BM25 corpus search](#one-call-bm25-corpus-search)
28. [One-call corpus clustering](#one-call-corpus-clustering)
29. [One-call corpus topics](#one-call-corpus-topics)
30. [One-call corpus temporal timeline](#one-call-corpus-temporal-timeline)
31. [One-call corpus sentiment](#one-call-corpus-sentiment)
32. [One-call corpus emotions](#one-call-corpus-emotions)
33. [One-call corpus entities](#one-call-corpus-entities)
34. [One-call corpus readability](#one-call-corpus-readability)
35. [One-call corpus dialect identification](#one-call-corpus-dialect-identification)
36. [PipelineConfig]
37. [StopWordsConfig]
38. [Batch contracts]
39. [Analysis entry points]
40. [The `aranorm.analysis` namespace]
41. [Runtime & specs]
42. [Capability manifest]
43. [Explain surface]
44. [Buckwalter transliteration]
45. [Metrics & registry]
46. [Public constants]
47. [Streaming]
48. [Utils]
49. [Lemmatization & stemming]
50. [Exceptions]
51. [Models]

---

## Pipeline

### `ArabicNormalizationPipeline`

```python
from aranorm import ArabicNormalizationPipeline

pipeline = ArabicNormalizationPipeline(config=None)   # defaults to standard preset
```

Construction:

| Method | Signature | Purpose |
|---|---|---|
| `__init__` | `(config=None, cleaner=None, normalizer=None, dialect_identifier=None, metrics=None, hooks=None)` | Build with full dependency injection |
| `from_preset` | `(preset: str, **overrides) -> Pipeline` (classmethod) | Preset + tweaks |
| `from_config_dict` | `(data: Dict) -> Pipeline` (classmethod) | From plain dict |
| `from_spec` | `(spec) -> Pipeline` (classmethod) | From `PipelineSpec` (fingerprint-verified) |
| `builder` | `() -> PipelineBuilder` (classmethod) | Fluent builder |

Processing:

| Method | Returns | Notes |
|---|---|---|
| `process(text)` | `NormalizationResult` | Single text |
| `process_long_text(text, max_chunk_tokens=512, overlap_tokens=0)` | `NormalizationResult` | Chunked merge for long docs |
| `process_batch(texts, batch_size=32, n_workers=1, on_error=None, progress_callback=None, policy=None, cancellation_token=None)` | `List[NormalizationResult]` | Order-preserving, parallel |
| `process_batch_retry(texts, max_retries=3, ..., retry_policy=None)` | `BatchRetryReport` | Bounded per-item retries |
| `process_iter(texts, ...)` | `Iterator[NormalizationResult]` | Lazy, constant-memory |
| `await process_async(text)` | `NormalizationResult` | Thread-pool backed |
| `await process_batch_async(texts, n_workers=4, ...)` | `List[NormalizationResult]` | Async batch |
| `await process_batch_retry_async(texts, ...)` | `BatchRetryReport` | Async retry |

Introspection:

| Method | Returns |
|---|---|
| `describe()` | Human-readable config summary |
| `describe_operational()` | Versioned machine description |
| `configuration_fingerprint()` | SHA-256 of canonical config |
| `to_spec(metadata=None)` / `metrics_snapshot()` | `PipelineSpec` / `ProcessingMetricsSnapshot` |

### `NormalizationResult` (dataclass)

| Field | Type | Meaning |
|---|---|---|
| `original_text` | `str` | Raw input |
| `normalized_text` | `str` | Final output |
| `dialect` | `Optional[str]` | Detected label (EGY/GLF/LEV/.../MSA) |
| `dialect_confidence` | `Optional[float]` | 0–1 |
| `coda_text` / `msa_text` | `Optional[str]` | Present when `dialect_target` set |
| `processing_metadata` | `Dict[str, Any]` | Stage metadata |
| `applied_steps` | `List[str]` | Processors that ran |
| `processing_time_ms` | `Optional[float]` | Duration |
| `stop_words_removed` | `Optional[str]` | Text after stop-word removal |
| `stop_words_found` | `Optional[Set[str]]` | Matched stop words |
| `stop_words_stats` | `Optional[Dict]` | count / total_tokens / percentage / by_category |
| `stop_words_by_category` / `stop_words_by_dialect` | `Optional[Dict]` | Attribution |
| `steps_trace` | `Optional[List[Tuple[str, str]]]` | When `emit_steps_trace=True` |

Properties: `dialect_label`, `confidence_score`, `is_msa`. Methods: `to_dict()`, `to_json()`, `from_dict()`, `to_csv_row()`.

Serialization note: when stop words are enabled, `processing_metadata["stop_words_result"]` holds a `StopWordsResult` object in memory; `to_dict()` / `to_json()` convert it to a plain JSON-compatible dict automatically, so the server endpoints and exporters never choke on it. Only a raw `json.dumps(result.processing_metadata)` on the live object would fail — always go through `to_dict()` / `to_json()`.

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

## One-call normalization

Since 1.25.0 the shortest path into the engine — one function, one
string out, every `PipelineConfig` field available as a keyword
override. Delegates to `ArabicNormalizationPipeline.from_preset(preset,
**overrides).process(text)`; identical guarantees, identical exceptions.

```python
from aranorm import normalize, normalize_detailed

print(normalize("أهـــلاً شلونك حبيبي؟"))
print(normalize("مَرْحَبًا بالعالم", preset="deep"))

result = normalize_detailed("أهـــلاً شلونك حبيبي؟", preset="social_media")
print(result.dialect, round(result.dialect_confidence, 2), len(result.applied_steps))
```

Executed output:

```text
اهلا شلونك حبيبي?
مرحبا بالعالم
GLF 0.66 19
```

| Symbol | Kind | Contract |
|---|---|---|
| `normalize(text, preset="standard", **overrides)` | function | Returns `NormalizationResult.normalized_text` for the equivalent pipeline run. `preset` ∈ `light`/`standard`/`deep`/`social_media`; `**overrides` are `PipelineConfig` fields and always win over preset defaults. Raises `InvalidTextError` on non-`str` input, `ValueError` on an unknown preset, `TypeError` on an unknown override. Empty string → `""` |
| `normalize_detailed(text, preset="standard", **overrides)` | function | Same contract, returns the full `NormalizationResult` (dialect label + confidence, applied steps, stop-words analysis, CODA/MSA targets) |
| `aranorm.normalize.normalize` / `aranorm.normalize.normalize_detailed` | module | The backing module `aranorm.normalize` |

Parity contract (locked by tests): `normalize(text, preset=p, **kw) ==
ArabicNormalizationPipeline.from_preset(p, **kw).process(text).normalized_text`.
Per-call pipeline construction costs ≈ 10% over a reused pipeline on
short texts; for tight loops build the pipeline once. Full guide:
[normalize.md](normalize.md).

---

## One-call comparison

Since 1.26.0 the comparison engine is one call away: a single similarity
number, the full `SimilarityResult`, best-match ranking, and
first-occurrence deduplication — all delegating to the same
`TextComparator` engine behind the `compare` / `similar` CLI commands.

```python
from aranorm import similarity, compare_texts, most_similar, deduplicate

print(similarity("أنا سعيد اليوم", "أنا فرحان اليوم"))
print(compare_texts("أنا سعيد اليوم", "أنا فرحان اليوم").verdict)

matches = most_similar("الطقس جميل اليوم", ["الجو جميل اليوم", "الطقس سيء جداً"])
print([(m.text, m.similarity) for m in matches])

clean = deduplicate(["أهلاً وسهلاً بكم في الموقع", "أهلاً وسهلاً بكم في الموقع!", "الطقس جميل اليوم"])
print(clean.kept_indices, clean.duplicate_count)
```

Executed output:

```text
0.1
different
[('الجو جميل اليوم', 0.45), ('الطقس سيء جداً', 0.39)]
[0, 2] 1
```

| Symbol | Kind | Contract |
|---|---|---|
| `similarity(text_a, text_b)` | function | Returns the composite `overall_similarity` (0-1). Raises `InvalidTextError` on non-`str` input. Parity with `TextComparator().compare(a, b).overall_similarity` locked unconditionally. Documented engine semantics: two empty strings score 0.5 (no content words); any content-bearing sentence is reflexive (1.0) |
| `compare_texts(text_a, text_b)` | function | Same contract, returns the full `SimilarityResult` (five metrics, shared/unique tokens, verdict band) |
| `most_similar(query, candidates, *, top_n=None)` | function | Returns `List[SimilarityMatch]` sorted by descending composite score; ties keep candidate order. `top_n=0` → `[]`; negative/non-integer `top_n` → `ValueError`; single string candidates → `TypeError` |
| `deduplicate(texts, *, threshold=0.85)` | function | First-occurrence-wins dedup; returns `DeduplicationResult(kept, kept_indices, duplicates, duplicate_count, threshold, input_count)` with one `DuplicateRecord(index, duplicate_of, similarity, verdict, text)` per dropped text. Exact string equality always duplicates; near-duplicates caught at `overall_similarity >= threshold`; `threshold` outside 0-1 → `ValueError` |
| `SimilarityMatch` | dataclass | Frozen: `text`, `similarity`, `verdict`, `result`; `to_dict()` |
| `DuplicateRecord` | dataclass | Frozen: `index`, `duplicate_of`, `similarity`, `verdict`, `text`; `to_dict()` |
| `DeduplicationResult` | dataclass | Frozen; `to_dict()` / `to_json()` |
| `aranorm.similarity.*` | module | The backing module `aranorm.similarity` shares one lazily built comparator across all four functions (≈ 0.11 ms per call after the first, vs ≈ 8 ms to construct a fresh comparator) |

Full guide: [similarity.md](similarity.md).

---

## One-call diagnosis

Since 1.27.0 the first question — "what is wrong with this text and
what should I run on it?" — is one call. `diagnose(text)` flags 20
kinds of issues as `Finding` records and returns a ready-to-paste
`normalize(...)` call that is executed against the real engine on
every invocation and reported as verified (`recommendation_verified`).

```python
from aranorm import diagnose

result = diagnose("أهـــلاً شلونك حبيبي؟ 😊")
print(result.is_clean)
print(result.recommendation)
print(result.recommendation_verified)
print([f.kind for f in result.findings])
```

Executed output:

```text
False
normalize(text, preset="standard", clean_emojis=True)
True
['diacritics', 'tatweel', 'alef_variants', 'emojis']
```

| Symbol | Kind | Contract |
|---|---|---|
| `diagnose(text)` | function | Returns a frozen `DiagnoseResult`: `findings` (20 kinds — 17 fixable + 3 informational), `has_arabic`, `is_clean`, `recommended_preset`, `recommended_overrides`, `recommendation`, `recommendation_verified`; `to_dict()` / `to_json()`. Raises `InvalidTextError` on non-`str` input; empty text diagnoses to a single informational `empty` finding. The contract `diagnose(normalize(text, **rec)).is_clean == recommendation_verified` holds for every text except the documented Arabizi exception (letters outside the transliteration map keep those letters) |
| `Finding` | frozen dataclass | `kind`, `fixable`, `count`, `example` (first occurrence with ±10 chars of context, deterministic), `detail`, `remedy` (the exact flag or preset) |
| `DiagnoseResult` | frozen dataclass | Aggregates the findings plus the verified recommendation; `to_dict()` / `to_json()` |
| `aranorm.diagnose.*` | module | The backing module — detection imports the exact `aranorm.utils.patterns` / `aranorm.utils.constants` objects the processors use, so the diagnosis cannot drift from what the engine fixes |

Full guide: [diagnose.md](diagnose.md).

---

## One-call extraction

Since 1.28.0 the opposite of cleaning is also one call: `extract(text,
*kinds)` pulls URLs, emails, HTML, mentions, hashtags, emojis, Arabizi
tokens and digit runs out of Arabic text as structured records — using
the exact patterns the processors (and `diagnose`) use, so extraction
can never drift from what the engine removes. Entities are disjoint by
construction: every character is claimed by at most one kind.

```python
from aranorm import extract

result = extract("راسلني على info@site.com أو زر https://site.com #تقنية")
print(result.count, result.kinds_found)
for e in result.entities:
    print(e.kind, e.value, e.start, e.end)

print(extract("السعر ٥٦ ريالاً")["numbers"][0].ascii_value)
print(extract("تواصل @admin يا 7abibi").filter("arabizi")[0].value)
```

Executed output:

```text
3 ('urls', 'emails', 'hashtags')
emails info@site.com 11 24
urls https://site.com 31 47
hashtags #تقنية 48 54
56
7abibi
```

| Symbol | Kind | Contract |
|---|---|---|
| `extract(text, *kinds)` | function | Returns a frozen `ExtractResult`. `*kinds` filters to any of the 8 kinds; duplicated names are deduplicated; all-eight equals the default call. Raises `InvalidTextError` on non-`str` input and `ConfigurationError` (listing valid kinds) on an unknown kind. Empty text is valid and yields an empty result. Typical cost < 1 ms, pure deterministic detection |
| `ExtractResult` | frozen dataclass | `text`, `entities` (sorted by `start`, ties by `end` then `kind`); `count`, `is_empty`, `kinds_found`, `filter(kind)`, `by_kind()`; `result[i]` indexes entities, `result["emails"]` filters by kind, iteration yields entities, `len(result)` the count, `"emails" in result` a kind check; `to_dict()` / `to_json()` |
| `ExtractedEntity` | frozen dataclass | `kind`, `value` (hashtags include `#`, mentions `@`), `start`, `end` (`text[start:end] == value` always), `context` (±10 chars), plus `ascii_value` (Arabic-Indic/Persian digits folded to ASCII) and `to_dict()` |
| `EXTRACT_KINDS` | constant | `('urls', 'emails', 'html', 'mentions', 'hashtags', 'emojis', 'arabizi', 'numbers')` — the stable kind tuple in detection-priority order |
| `aranorm.extract.*` | module | The backing module — patterns imported from `aranorm.utils.patterns` and `EmojiProcessor._is_emoji`, the same objects the processors and `diagnose()` use. Ownership: structural kinds claim their spans, then emojis, then Arabizi (Latin inside Arabic text — a token keeps its own digits, `7abibi` is one entity), then digit runs |

Full guide: [extract.md](extract.md).

---

## One-call redaction

Since 1.29.0 the privacy twin of extraction is one call too:
`redact(text, *kinds, replacement=None, tokens=None)` delegates
detection to `extract()` — the engine's own patterns, so redaction can
never drift from what the engine detects — and splices stable,
AI-friendly tokens over every match. By default each kind gets its
token from `REDACT_TOKENS` (`[URL]`, `[EMAIL]`, `[HTML]`, `[MENTION]`,
`[HASHTAG]`, `[EMOJI]`, `[ARABIZI]`, `[NUMBER]`); a uniform
`replacement` blanks everything; a `tokens` mapping overrides per kind.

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

Executed output:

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

| Symbol | Kind | Contract |
|---|---|---|
| `redact(text, *kinds, replacement=None, tokens=None)` | function | Masks what `extract()` detects (no second detection path). `*kinds` filters like `extract`; `replacement` gives a uniform token; `tokens` overrides per kind with fallback to `REDACT_TOKENS`. Raises `InvalidTextError` on non-`str` input; `ConfigurationError` on an unknown kind (also as a `tokens` key), a non-`str` `replacement`/token value, a non-mapping `tokens`, or passing both `replacement` and `tokens`. Empty text is valid. Single deterministic splice pass, typically < 1 ms |
| `RedactResult` | frozen dataclass | `text` (unchanged), `redacted` (masked text — everything outside entity spans byte-identical), `tokens` in document order; `count`/`__len__`, `is_empty`, `kinds_redacted`, `original_chars`, `filter(kind)`, `by_kind()`, `result[i]` indexing, `result["emails"]` kind sugar, `"emails" in result`, `to_dict()` / `to_json()` |
| `RedactedToken` | frozen dataclass | `kind`, `original` (exact masked source text), `token` (the replacement), `start`, `end` (offsets into the *source* text — `text[start:end] == original` always), `to_dict()` |
| `REDACT_TOKENS` | constant | `{'urls': '[URL]', 'emails': '[EMAIL]', 'html': '[HTML]', 'mentions': '[MENTION]', 'hashtags': '[HASHTAG]', 'emojis': '[EMOJI]', 'arabizi': '[ARABIZI]', 'numbers': '[NUMBER]'}` — the stable default vocabulary |
| `ExtractResult.redact(*kinds, replacement=None, tokens=None)` | method | The same splice applied to already-detected entities — no re-detection, so `extract(...).redact()` and `redact(...)` can never disagree. Same parameters and errors as the function |
| `aranorm.redact.*` | module | The backing module — imports `extract` and re-uses its disjoint, sorted entities; auditable masking (un-redaction is splicing `original` back at each recorded `start` in document order) |

Full guide: [redact.md](redact.md).

---

## One-call tokenization

Since 1.30.0 the universal first step is one call too: `tokenize(text,
*kinds)` returns a **disjoint, total, offset-addressable token stream**
in ten kinds (`TOKEN_KINDS` = the 8 `EXTRACT_KINDS` + `words` +
`punct`), and `sentences(text, with_tokens=False)` returns
offset-addressable sentence spans. Detection delegates the eight
entity kinds to `extract()` and then fills every remaining
non-whitespace gap, so every character is claimed by at most one token
and nothing non-whitespace is lost.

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

Executed output:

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

| Symbol | Kind | Contract |
|---|---|---|
| `tokenize(text, *kinds)` | function | Total token stream over ten kinds. `*kinds` filters (duplicates deduplicated; survivors re-indexed from zero); all-ten equals the default call. Raises `InvalidTextError` on non-`str` input and `ConfigurationError` (listing valid kinds) on an unknown kind. Empty text is valid and yields an empty result. Deterministic pure scan, typically < 1 ms |
| `TokenizationResult` | frozen dataclass | `text` (unchanged), `tokens` sorted by start; `count`/`__len__`, `is_empty`, `words` (surface texts of `words` tokens), `plain` (surface texts of all tokens), `kinds_found`, `filter(kind)`, `by_kind()`, `result[i]` indexing, `result["hashtags"]` kind sugar, `"kind" in result`, `to_dict()` / `to_json()` |
| `TextToken` | frozen dataclass | `text` (exact surface), `kind` (one of `TOKEN_KINDS`), `start`, `end` (offsets into the original text — `text[start:end] == text` always), `index` (stream position), `normalized` (lower-cased for `words`/`arabizi` — Latin case folding only — otherwise unchanged), `to_dict()` |
| `sentences(text, with_tokens=False)` | function | Sentence spans from the exact boundary rules the CLI `tokenize --sentences` command uses (imported from `utils.tokenizer` — one regex, zero drift). Spans exclude leading/trailing whitespace and keep closing punctuation. `with_tokens=True` attaches fully-contained `TextToken` objects with absolute offsets. Raises `InvalidTextError` on non-`str` input; empty text is valid |
| `SentenceResult` | frozen dataclass | `text` (unchanged), `sentences` in document order; `count`/`__len__`, `is_empty`, `plain`, `to_dict()` / `to_json()`, iteration, integer indexing (kind-string indexing is a `TypeError`) |
| `SentenceSpan` | frozen dataclass | `text`, `start`, `end` (`text[start:end] == text` always), `index`, `tokens` (empty tuple unless `with_tokens=True`), `token_count`, `to_dict()` |
| `TOKEN_KINDS` | constant | `('urls', 'emails', 'html', 'mentions', 'hashtags', 'emojis', 'arabizi', 'numbers', 'words', 'punct')` — the stable ten-kind vocabulary shared with `extract` / `redact` |
| `aranorm.tokenization.*` | module | The backing module — imports `extract` (entity kinds), `_SENTENCE_ENDS` from `utils.tokenizer` (boundary rules) and classifies gap runs: letter/mark/digit runs → `words`, adjacent non-whitespace punctuation → one `punct` token |

Full guide: [tokenization.md](tokenization.md).

---

## One-call summarization

Since 1.31.0 the most-asked question about a long Arabic document —
"what is this text actually saying?" — is one call too:
`summarize(text, *, ratio=0.3, max_sentences=None, min_sentences=1,
position_weight=1.2)` runs the extractive TF-IDF engine
(`ArabicTextSummarizer`) with position bias and Arabic stop-word
filtering and returns a `SummaryResult`. Fully deterministic — no
models, no network, no randomness. Empty text yields an empty result;
a single-sentence document yields itself at ratio 1.0.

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

Executed output:

```text
أعلنت وزارة الطاقة أمس عن خطة وطنية جديدة لتوسيع إنتاج الطاقة المتجددة. كما تسهم المحطات الجديدة في خفض انبعاثات الكربون بنسبة كبيرة.
2 7
0.3056 ['الطاقة', 'الخطة', 'عشرة']
```

| Symbol | Kind | Contract |
|---|---|---|
| `summarize(text, *, ratio, max_sentences, min_sentences, position_weight)` | function | Extractive summary in one call. `ratio` (default 0.3) is ignored when `max_sentences` is set. Raises `InvalidTextError` on non-`str` input and `ConfigurationError` on out-of-range parameters. Same engine as `analyze_summary()` and the CLI `summarize` command — one implementation, zero drift |
| `SummaryResult` | dataclass | `original_text` (≤ 200 chars), `summary_text`, `summary_sentences` (document order), `sentence_scores` (normalized, max exactly 1.0), `original_sentence_count`, `summary_sentence_count`, `compression_ratio` (`summary_words / original_words`), `top_keywords` (≥ 3-char content words, up to 10); `to_dict()` / `to_json()` / `from_dict()` round-trip |
| `analyze_summary(text)` | one-shot | The analysis-toolkit wrapper with default parameters (kept for toolkit symmetry) |
| CLI `aranorm summarize` | command | `TEXT` or `--file/-f` or stdin; `--max-sentences N` (default 3), `--ratio F` (overrides, since 1.31.0), `--json` |

Full guide: [summarization.md](summarization.md).

---

## One-call insights

Since 1.32.0 the two most-asked "what does this text feel like / what
is it about" questions are one call each:
`sentiment(text)` runs the lexicon engine (`SentimentAnalyzer`) —
polarity lexicons (138 positive / 132 negative words covering MSA plus
common Egyptian, Gulf and North-African vocabulary), 28 intensifiers,
a 3-token negation window — and returns a `SentimentResult` with the
full evidence chain. `keywords(text, *, top_n=10, min_freq=1,
min_word_length=3, reference_corpus=None)` runs the stop-word-filtered
TF/TF-IDF extractor (`KeywordExtractor`) and returns a
`KeywordResult`. Both fully deterministic — no models, no network, no
randomness. Empty text is valid and yields a neutral / empty result.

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

Executed output:

```text
positive 1.0 0.52
['رائع'] ['جدا']
['الطاقة', 'أعلنت', 'وزارة'] 0.2632
```

| Symbol | Kind | Contract |
|---|---|---|
| `sentiment(text)` | function | Lexicon sentiment in one call. Returns `SentimentResult` with `label` (`positive`/`negative`/`neutral`), `score` in `[-1.0, 1.0]`, `confidence`, evidence lists (`positive_words`, `negative_words`, `intensifiers_found`, `negated_words`) and per-sentence `sentence_scores`. Empty text is valid (neutral, score 0.0). Raises `InvalidTextError` on non-`str` input. Same engine as `analyze_sentiment()` and the CLI `sentiment` command — one implementation, zero drift |
| `SentimentResult` | dataclass | `text`, `score`, `label`, `confidence`, `positive_words`, `negative_words`, `intensifiers_found`, `negated_words`, `sentence_scores`; `to_dict()` / `to_json()` |
| `keywords(text, *, top_n, min_freq, min_word_length, reference_corpus)` | function | Stop-word-filtered TF (TF-IDF with `reference_corpus`) in one call. Raises `InvalidTextError` on non-`str` input (text or corpus entries) and `ConfigurationError` when `top_n`/`min_freq`/`min_word_length` < 1. Same engine as `analyze_keywords()` and the CLI `keywords` command — one implementation, zero drift |
| `KeywordResult` | dataclass | `original_text`, `keywords` (`(word, score)` sorted), `top_keywords`, `keyword_count`, `content_word_count`, `stop_word_count`, `coverage_ratio`; `to_dict()` / `to_json()` |
| `analyze_sentiment(text)` / `analyze_keywords(text)` | one-shots | The analysis-toolkit wrappers with default parameters (kept for toolkit symmetry) |
| CLI `aranorm sentiment` / `aranorm keywords` | commands | `TEXT` or `--file/-f` or stdin; `sentiment`: `--json`; `keywords`: `--top-n N`, `--json`; since 1.32.0 both route through the one-call surfaces |

Full guide: [insights.md](insights.md).

---

## One-call dialect identification

Since 1.33.0 the first question about a raw Arabic string — *which
Arabic is this?* — is one call: `dialect(text, *, supported=None,
use_camel_tools=False)` runs the weighted lexical-marker engine
(`DialectIdentifier`, the same engine behind the `dialect` CLI command
and the pipeline's `dialect_id` stage) and returns a frozen
`DialectIdentification`. Ten CAMeL-schema labels (`EGY`, `GLF`,
`LEV`, `IRQ`, `NOR`, `TUN`, `YEM`, `SDN`, `MTN`, `MSA`); fully
deterministic — no models, no network, no randomness; soft confidence
capped at 0.95. Empty or non-Arabic text is valid and yields
`UNK` with confidence `0.0`; Arabic text with zero dialect markers
yields the documented `MSA 0.40` fallback.

```python
from aranorm import dialect

r = dialect("إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق")
print(r.dialect_label, r.confidence_score, r.is_msa)
print(r.to_dict())
print(dialect("").dialect_label)
```

Executed output:

```text
EGY 0.95 False
{'dialect': 'EGY', 'confidence': 0.95, 'is_msa': False}
UNK
```

| Symbol | Kind | Contract |
|---|---|---|
| `dialect(text, *, supported, use_camel_tools)` | function | One-call dialect identification. Returns `DialectIdentification` with `dialect_label`, `confidence_score` in `[0.0, 0.95]`, `is_msa` (plus the backward-compatible `dialect` alias). `supported` restricts the candidate labels (unknown/non-`str`/empty labels raise `ConfigurationError` listing valid ones); `use_camel_tools=True` requires `pip install aranorm[camel]` and raises `IntegrationUnavailableError` when missing. Non-`str` text raises `InvalidTextError`; empty/non-Arabic text yields `UNK 0.0`. Same engine as the pipeline `dialect_id` stage and the CLI `dialect` command — one implementation, zero drift |
| `DialectIdentification` | dataclass | Frozen record: `dialect_label`, `confidence_score`, `is_msa`; backward-compatible `dialect` alias property; new `to_dict()` / `to_json()` with keys identical to the CLI `--json` output (`dialect`, `confidence`, `is_msa`) |
| `ALL_DIALECT_LABELS` | frozenset | The ten supported labels — `EGY`, `GLF`, `LEV`, `IRQ`, `NOR`, `TUN`, `YEM`, `SDN`, `MTN`, `MSA` — for programmatic enumeration |
| CLI `aranorm dialect` | command | `TEXT`; since 1.33.0 also `--supported "EGY,GLF"` (comma-separated candidate restriction; unknown labels exit `1`) and `--camel` (CAMeL Tools model; missing install exits `1`); `--json` returns `dialect`, `confidence`, `is_msa` — routes through the one-call surface |

Full guide: [dialect-identification.md](dialect-identification.md).

---

## One-call assessment

Since 1.34.0 the next two questions about a text — *how readable is
it?* and *what emotions does it express?* — are one call each:
`readability(text, *, max_easy_sentence=10, max_easy_word=5)` returns
the multi-metric composite (`ArabicReadabilityAnalyzer`) — a 0–100
`score` (higher = easier), a `readability_label` band
(`very_easy`/`easy`/`moderate`/`complex`/`very_complex`, `unknown` for
empty input) and every driver in `detail`; `emotions(text)` returns the
Plutchik-style lexicon classification (`EmotionAnalyzer`) —
`dominant_emotion` over eight buckets, per-bucket `counts`, the
`matched_words` evidence chain and a derived `confidence`. Both are
fully deterministic — no models, no network, no randomness — and since
1.34.0 the emotion matching is **prefix-aware**: clitic-glued forms
(`النجاح`، `وفرحان`، `بالخوف`، `والقلق`) match their bare lexicon
stems, so real prose no longer comes back falsely `neutral`.

```python
from aranorm import readability, emotions

r = readability("الجو جميل اليوم. ذهبت إلى الحديقة. رأيت أطفالاً يلعبون.")
print(r.readability_label, r.score, r.avg_sentence_length)
e = emotions("أشعر بالخوف من المستقبل والقلق يملأ قلبي")
print(e.dominant_emotion, e.confidence, e.matched_words["fear"])
print(readability("").score, readability("").readability_label, emotions("").dominant_emotion)
```

Executed output:

```text
easy 70.23 3.0
fear 1.0 ['بالخوف', 'والقلق']
0.0 unknown neutral
```

| Symbol | Kind | Contract |
|---|---|---|
| `readability(text, *, max_easy_sentence, max_easy_word)` | function | One-call readability scoring. Returns `ReadabilityResult` with `score` in 0–100, `readability_label`, the full metric record and the per-component `detail` breakdown (plus `to_dict()`/`to_json()`). Thresholds must be `>= 1` (`ConfigurationError` otherwise); non-`str` text raises `InvalidTextError`; empty text is valid → score `0.0`, label `unknown` |
| `emotions(text)` | function | One-call emotion classification over the eight Plutchik buckets (`joy`, `sadness`, `anger`, `fear`, `surprise`, `disgust`, `trust`, `hope`) or `neutral`. Returns `EmotionAnalysisResult` with `counts` (`EmotionCounts` + `total()`), `matched_words` evidence and derived `confidence` (plus `to_dict()`/`to_json()` matching the CLI keys). Prefix-aware matching since 1.34.0; non-`str` raises `InvalidTextError`; empty text is valid → `neutral` 0.0 |
| `ReadabilityResult` | dataclass | Frozen record: `text_preview`, `score`, `readability_label`, sentence/word metrics (`sentence_count`, `word_count`, `unique_words`, `avg_sentence_length`, `max_sentence_length`, `sentence_length_variance`, `avg_word_length`, `long_word_ratio`, `type_token_ratio`, `hapax_ratio`, `diacritic_ratio`), `complexity_marker_count`, `connector_count`, `detail` |
| `EmotionAnalysisResult` / `EmotionCounts` | dataclass | `EmotionAnalysisResult`: `text`, `dominant_emotion`, `counts`, `matched_words`, `confidence` property. `EmotionCounts`: one integer per bucket plus `total()` |
| CLI `aranorm readability` / `aranorm emotions` | commands | `readability`: since 1.34.0 `[text?] [-f FILE] [--json]` (text → file → stdin; routes through the one-call surface); `emotions`: `[text?] [-f FILE] [--json]`; `--json` keys match the Python payloads exactly |

Full guide: [assessment.md](assessment.md).

---

## One-call wordplay

Since 1.35.0 the question *does this text play with words?* — jinās,
saj' and puns — is one call: `wordplay(text)` returns the frozen
`WordplayResult` from the `WordPlayAnalyzer` engine — a `label`
(`playful`/`moderate`/`literal`), `paronomasia_pairs` (tām + nāqiṣ),
`tamm_pairs`, `saj_lines`, `pun_words`, `wordplay_density` per 100
words, `word_count` and `mentions` with exact `start`/`end` offsets
into the original string. Fully deterministic — no models, no network,
no randomness — and empty input is a valid `literal` verdict with
density `0.0`. One implementation, three entry points: `wordplay()`
(top-level), `analyze_wordplay()` (one-shot) and `aranorm wordplay`
(CLI) share the same engine with zero drift.

```python
from aranorm import wordplay

r = wordplay("العلم يبني صاحبه، والعمل يرفع صاحبه")
print(r.label, r.paronomasia_pairs, r.wordplay_density)
s = wordplay("مرّت السنون ورد. ثم جاءت الأخبار وسرد. ولم يبقَ إلا الفرد.")
print(s.label, s.saj_lines)
print(wordplay("").label, wordplay("").wordplay_density)
```

Executed output:

```text
moderate [('العلم', 'والعمل')] 16.666666666666664
playful 3
literal 0.0
```

| Symbol | Kind | Contract |
|---|---|---|
| `wordplay(text)` | function | One-call wordplay detection (jinās, saj', puns). Returns `WordplayResult` with `label`, `paronomasia_pairs`, `tamm_pairs`, `saj_lines`, `pun_words`, `wordplay_density` per 100 words, `word_count` and `mentions` with exact offsets (plus `to_dict()`/`to_json()` matching the CLI JSON keys). Non-`str` raises `InvalidTextError`; empty text is valid → `literal` with density `0.0` |
| `WordplayResult` / `WordplayMention` | dataclass | Frozen records: `WordplayResult` holds the aggregates and `mentions`; `WordplayMention` holds `text`, `kind` (`paronomasia`/`jinās_tām`/`saj`/`pun`), `pair`, `start`, `end` |
| CLI `aranorm wordplay` | command | `[text?] [-f FILE] [--json]` (text → file → stdin; since 1.35.0 routes through the one-call surface); `--json` keys match the Python payload exactly |

Full guide: [wordplay.md](wordplay.md).

---

## One-call understanding

Since 1.36.0 the two comprehension questions — *who/where/when/how much?*
and *what is this about?* — are one call each. `entities(text)` runs the
`EntityAnalyzer` engine and returns `EntityAnalysisResult` with six
classes (`person`, `location`, `organization`, `money`, `date`, `phone` —
the public tuple `ENTITY_TYPES`) as offset-addressable `EntitySpan`
records plus per-class counters and `coverage_ratio`; `topics(text)` runs
the `TopicClassifier` engine and returns `TopicClassificationResult` with
a `primary_topic` over the 13 scored labels in `ALL_TOPICS`, a
normalised top-2-gap `confidence`, per-topic `TopicScore` evidence chains
and `top_topics`. Fully deterministic — no models, no network, no
randomness — and empty input is a valid zero-entity result / `general`
verdict. One implementation, three entry points: `entities()` /
`topics()` (top-level), `analyze_entities()` / `analyze_topics()`
(one-shots) and `aranorm entities` / `aranorm topics` (CLI) share the
same engines with zero drift.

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

Executed output:

```text
1 القاهرة 0.8
1 1 أحمد محمود
sport 1.0 ['المنتخب']
0 general
```

| Symbol | Kind | Contract |
|---|---|---|
| `entities(text, *, detect_types=None, name_threshold=1, location_override=None, organization_override=None)` | function | One-call Arabic NER over six classes. Returns `EntityAnalysisResult` with offset-addressable `EntitySpan` records (`text`, `start`, `end`, `entity_type`, `confidence`), `by_type` grouped views, per-class counters and `coverage_ratio` (plus `to_dict()`/`to_json()` matching the CLI JSON keys). Non-`str` raises `InvalidTextError`; unknown `detect_types` raises `ConfigurationError`; empty text is valid → zero entities |
| `topics(text, *, topics=None, min_word_length=3)` | function | One-call lexicon topic classification over `ALL_TOPICS` (13 scored labels; `general` is the fallback verdict). Returns `TopicClassificationResult` with `primary_topic`, `primary_score`, normalised top-2-gap `confidence`, per-topic `TopicScore` records with `matched_terms` evidence chains, `top_topics` and word counts (plus `to_dict()`/`to_json()`). Non-`str` raises `InvalidTextError`; unknown topics or `min_word_length < 2` raise `ConfigurationError`; empty text is valid → `general` with confidence `0.0` |
| `ENTITY_TYPES` / `ALL_TOPICS` | constants | Public label universes: the six entity classes and the thirteen scored topic labels |
| `EntityAnalysisResult` / `EntitySpan` / `TopicClassificationResult` / `TopicScore` | dataclass | Result records; `EntitySpan` is the offset-addressable entity, `TopicScore` the per-topic evidence |
| CLI `aranorm entities` / `aranorm topics` | commands | `[text?] [-f FILE] [--json]` (text → file → stdin; since 1.36.0 route through the one-call surface); `--json` keys match the Python payloads exactly |

Full guide: [understanding.md](understanding.md).

---

## One-call style

Since 1.37.0. One-call Arabic register (style) analysis over three signal
families: formal MSA markers, dialectal colloquial markers and
digital/chat signals, blended into one index in `[-1, 1]`.

| Symbol | Kind | Contract |
|---|---|---|
| `style(text)` | function | One-call register scoring. Returns `StyleAnalysisResult` with `label` (`formal`/`semi_formal`/`informal`/`mixed`/`digital`), `style_index` in `[-1, 1]` (`0.45*formal − 0.40*colloquial − 0.35*digital`), `signals` (`StyleSignals`: normalized formal/colloquial/digital intensities), `formal_words`, `colloquial_words`, `elongations` (`emoji:N`/`elongation:N`/`slang:N`) and `emoji_count` (plus `to_dict()`/`to_json()` matching the CLI JSON keys). Non-`str` raises `InvalidTextError`; empty text is valid → index `0.0` with the neutral-zone label `digital` |
| `StyleAnalysisResult` / `StyleSignals` | dataclass | Frozen result records; `StyleSignals` carries the three intensities with a `to_dict()` helper |
| CLI `aranorm style` | command | `[text?] [-f FILE] [--json]` (text → file → stdin; since 1.37.0 routes through the one-call surface); `--json` keys match the Python payload exactly |

Full guide: [style.md](style.md).

---

## One-call rhetoric

Since 1.38.0. One-call Arabic balāgha over two engines: rhetorical-figure
detection (`FigurateAnalyzer` — tashbih/tibaq/taraduf/takrir) and rhythmic
cadence scoring (`RhythmAnalyzer` — saj pairs, parallel balance, repetition
density, poetic line ratio).

| Symbol | Kind | Contract |
|---|---|---|
| `figurate(text)` | function | One-call rhetorical-figure detection. Returns `FigurativeResult` with `label` (`rich`/`moderate`/`plain`), `figure_index` in `[0, 1]`, `figures`, offset-addressable `occurrences` (`FigureOccurrence`: `figure`, `words`, `start`, `end`), per-figure counters (`simile_count`, `tibaq_count`, `taraduf_count`, `takrir_count`), `takrir_words` and `word_count` (plus `to_dict()`/`to_json()` matching the CLI JSON keys). Non-`str` raises `InvalidTextError`; empty text is valid → index `0.0` with label `plain` |
| `rhythm(text)` | function | One-call cadence scoring. Returns `RhythmResult` with `label` (`rhythmic`/`semi_rhythmic`/`flat`), `rhythm_index` in `[0, 1]`, `saj_signals`, offset-addressable `saj_pairs` (`SajPair`: `clause_a`, `clause_b`, `shared_stem`, `start`, `end`), `parallel_balance`, `repetition_density`, `poetic_line_ratio`, `sentence_count` and `word_count` (plus `to_dict()`/`to_json()` matching the CLI JSON keys). Non-`str` raises `InvalidTextError`; empty text is valid → index `0.0` with label `flat` |
| `FigurativeResult` / `FigureOccurrence` / `RhythmResult` / `SajPair` | dataclass | Frozen result records |
| CLI `aranorm figurate` / `aranorm rhythm` | commands | `[text?] [-f FILE] [--json]` (text → file → stdin; since 1.38.0 route through the one-call surfaces); `--json` keys match the Python payloads exactly |

1.38.0 accuracy fix: the `tashbih` occurrence `end` offset used to be a
fixed `bridge end + 80` that could exceed the input length; it now
addresses the real end of the detected content phrase.

Full guide: [rhetoric.md](rhetoric.md).

---

## One-call lexis

Since 1.39.0. One-call lexical-texture profiling over four engines:
foreign-vocabulary detection (`LoanwordAnalyzer` — Arabicised loans +
Latin fragments), trilateral-root derivation (`RootDensityAnalyzer`),
filler/repetition noise (`FillerAnalyzer`) and morphological complexity
(`ComplexityAnalyzer`).

| Symbol | Kind | Contract |
|---|---|---|
| `loans(text)` | function | One-call loanword/foreign-word detection. Returns `LoanwordResult` with `label` (`pure_arabic`/`loanwords`/`mixed`), `loanword_count`/`loanword_ratio`, `latin_count`/`latin_ratio`, `foreign_density`, offset-addressable `spans` (`LoanwordSpan`: `text`, `category`, `start`, `end`), `samples` and `word_count` (plus `to_dict()`/`to_json()` matching the CLI JSON keys). Non-`str` raises `InvalidTextError`; empty text is valid → `pure_arabic` at zero density |
| `roots(text)` | function | One-call root-derivation profile. Returns `RootDensityResult` with `label` (`root_rich`/`balanced`/`sparse`), `root_count`, `unique_roots`, `hapax_ratio`, `top_root` (`{"root": ..., "frequency": ...}` or `None`) and `diversity_index` in `[0, 1]` (plus `to_dict()`/`to_json()` matching the CLI JSON keys). Non-`str` raises `InvalidTextError`; empty text is valid → `sparse` |
| `fillers(text)` | function | One-call filler/repetition noise detection. Returns `FillerResult` with `label` (`clean`/`repetitive`/`filler_heavy`), offset-addressable `filler_spans` (`FillerSpan`: `text`, `start`, `end`) and `repetition_spans` (`RepetitionSpan`: `word`, `first_start`, `second_start`, `second_end`), `filler_count`, `repetition_count`, `filler_density`, `repetition_density` and `word_count` (plus `to_dict()`/`to_json()` matching the CLI JSON keys). Non-`str` raises `InvalidTextError`; empty text is valid → `clean` |
| `complexity(text)` | function | One-call morphological complexity profile. Returns `ComplexityResult` with `label` (`simple`/`moderate`/`complex`), `avg_word_length`, `max_word_length`, `fused_ratio`, `length_distribution` (int-keyed on the record, string-keyed in `to_dict()`) and `word_count` (plus `to_dict()`/`to_json()` matching the CLI JSON keys). Non-`str` raises `InvalidTextError`; empty text is valid → `simple` |
| `LoanwordResult` / `LoanwordSpan` / `RootDensityResult` / `FillerResult` / `FillerSpan` / `RepetitionSpan` / `ComplexityResult` | dataclass | Frozen result records |
| CLI `aranorm loans` / `aranorm roots` / `aranorm fillers` / `aranorm complexity` | commands | `[text?] [-f FILE] [--json]` (text → file → stdin; since 1.39.0 route through the one-call surfaces); `--json` keys match the Python payloads exactly |

1.39.0 accuracy fixes: (a) the filler engine searched a diacritic-stripped
copy of the input and applied the stripped offsets to the original, so any
diacritic before a phrase corrupted every following span — matching now
maps normalised hits back onto source coordinates and the longest lexicon
match at a site wins (والحقيقة أن over the contained والحقيقة); (b) the
loanword prefix stripper now removes the definite article `ال` (and one
glued conjunction on top of it) before dictionary lookup, so `التليفون` /
`التلفزيون` / `والراديو` are detected.

Full guide: [lexis.md](lexis.md).

---

## One-call discourse

Since 1.40.0. One-call discourse analysis over four engines: reference
mapping (`AnaphoraAnalyzer` — clitic/independent pronouns, demonstratives,
relative links), cross-sentence coherence (`CoherenceAnalyzer` — four
weighted axes), rhetorical-question detection (`RhetoricalQuestionAnalyzer`)
and quotation environments (`QuotationAnalyzer`).

| Symbol | Kind | Contract |
|---|---|---|
| `anaphora(text)` | function | One-call reference mapping. Returns `AnaphoraResult` with `label` (`tightly-cohesive`/`moderate`/`loose`), offset-addressable `attached_pronouns`/`independent_pronouns`/`demonstratives`/`relative_references` (`AnaphoraMention`: `text`, `mention_type`, `start`, `end`), `lexical_rementions`, `reference_density` (mentions per 100 words), `cohesion_score` in `[0, 1]`, `word_count`, `sentence_count` (plus `to_dict()`/`to_json()` matching the CLI JSON keys). Non-`str` raises `InvalidTextError`; empty text is valid → `loose` |
| `coherence(text)` | function | One-call cross-sentence coherence. Returns `CoherenceScore` with `score` (weighted 0.0-1.0), `label` (`strong`/`moderate`/`weak`/`fragmented`), `sentence_count`, `content_word_count`, `connective_count`, `breakdown` (`CoherenceBreakdown`: `axis`/`value`/`weight`/`contribution` over `lexical_repeat`, `connectors`, `sentence_balance`, `topic_consistency`) and flat `axes` (plus `to_dict()`/`to_json()` matching the CLI JSON keys). Non-`str` raises `InvalidTextError`; empty text is valid → `fragmented` at score 0.0 |
| `rquestions(text)` | function | One-call rhetorical/direct question detection. Returns `RhetoricalQuestionsResult` with `label` (`interrogative-rich`/`moderate`/`plain`), offset-addressable `questions` (`RhetoricalQuestion`: `text`, `question_type` `inversion`/`direct`/`marker`, `start`, `end`), `inversion_questions`, `direct_questions`, `rhetorical_markers` and `question_density` (per 100 words). Since 1.40.0 any following word confirms the `ألم`/`ألا` two-word inversion heads (ألم تروا، ألا ترى); `أما` keeps the stricter verb confirmation (plus `to_dict()`/`to_json()` matching the CLI JSON keys). Non-`str` raises `InvalidTextError`; empty text is valid → `plain` |
| `quotation(text)` | function | One-call quotation environments. Returns `QuotationResult` with `label` (`quoted`/`partially_quoted`/`plain`), offset-addressable `spans` (`QuotationSpan`: `text`, `category`, `start`, `end`), `quotation_types` (category → count), `quotation_ratio`, `partial_count` (unclosed environments) and `word_count` (plus `to_dict()`/`to_json()` matching the CLI JSON keys). Non-`str` raises `InvalidTextError`; empty text is valid → `plain` |
| `AnaphoraResult` / `AnaphoraMention` / `CoherenceScore` / `CoherenceBreakdown` / `RhetoricalQuestionsResult` / `RhetoricalQuestion` / `QuotationResult` / `QuotationSpan` | dataclass | Frozen result records |
| CLI `aranorm anaphora` / `aranorm coherence` / `aranorm rquestions` / `aranorm quotation` | commands | `[text?] [-f FILE] [--json]` (text → file → stdin; since 1.40.0 route through the one-call surfaces); `--json` keys match the Python payloads exactly |

1.40.0 recall fix: the rhetorical-question engine confirmed the two-word
inversion heads `ألم` / `ألا` only when followed by the كان family
(`ألم يكن`...), so the most common classical rhetorical inversions —
`ألم تروا`، `ألم نشرح`، `ألا ترى` — were silently missed. Any following
word now confirms `ألم` / `ألا`, while `أما` keeps the stricter verb
confirmation because it doubles as the emphasis particle (`أما أنت` is
not a question). The shadda form `كنّ` is also matched in its cleaned
form `كن` — diacritics are stripped before the comparison, so the old
literal entry could never match.

Full guide: [discourse.md](discourse.md).

---

## One-call signals

Since 1.41.0. One-call concrete-signal extraction over four engines:
calendar dates (`DateAnalyzer` — Hijri/Gregorian/numeric with deterministic
tabular conversion), numeric expressions (`NumericAnalyzer` — seven
classes), text-level attached-pronoun mining (the clitic engine, now with
a whole-text view) and the rule-corrected spelling report
(`SpellingAnalyzer`).

| Symbol | Kind | Contract |
|---|---|---|
| `dates(text)` | function | One-call calendar-date extraction. Returns `DateResult` with offset-addressable `dates` (`DateSpan`: `raw`, `kind` `hijri`/`gregorian`/`numeric`, `day`/`month`/`year`, `month_name`, `gregorian_iso`, `hijri_iso`, `note`, `start`, `end`), `date_count`, `hijri_count`, `gregorian_count`, `numeric_count`, `calendars`, `years`, `iso_dates`, `word_count` (plus `to_dict()`/`to_json()`). Hijri↔Gregorian conversion uses the deterministic tabular (Kuwaiti-algorithm) civil calendar with a ±1 day caveat in the span note; ranges 1300–1500 AH / 1900–2100 CE. Non-`str` raises `InvalidTextError`; empty text is valid → no dates |
| `numbers(text)` | function | One-call numeric-expression extraction. Returns `NumericResult` with offset-addressable `spans` (`NumericSpan`: `text`, `category` `western_digits`/`arabic_indic_digits`/`written_numbers`/`percentage`/`currency`/`time_expression`/`ordinal`, `start`, `end`), per-category counts, `digit_system_mix` (western + Arabic-Indic side by side), `numeric_density`, `word_count` (plus `to_dict()`/`to_json()`). Non-`str` raises `InvalidTextError`; empty text is valid → no activity |
| `pronouns(text)` | function | One-call text-level attached-pronoun mining (1.41.0). Tokenizes and decomposes each Arabic word with the clitic engine; returns `PronounTextResult` with offset-addressable `attached_pronouns` (`PronounMention`: `text`, `pronoun`, `role`, `stem`, `prefixes`, `suffixes`, `start`, `end`), per-word `tokens` (`PronounAnalysisResult` with `CliticSegment` segments), `token_count`, `pronoun_count`, `pronoun_ratio` (0.0-1.0), `by_role` and `label` (`pronoun-rich` ≥ 0.15 / `moderate` ≥ 0.05 / `sparse`). Since 1.41.0 fully-vocalized tokens decompose like plain text (the Arabic check runs on the diacritic-stripped form). Non-`str` raises `InvalidTextError`; empty text is valid → `sparse` |
| `spelling(text)` | function | One-call spelling report. Returns `SpellingReport` with `original_text`, `corrected_text`, `total_words`, `spelling_issues_found`, `unique_issues`, `correct_ratio` (0.0-1.0), `corrections` (`SpellingCorrection`: `word`, `replacement`, `count`, `category` `hamza`/`waw`/`alef`/`typo`, `suggestions`), `category_distribution` and `confidence`. Non-`str` raises `InvalidTextError`; empty text is valid → no issues |
| `DateResult` / `DateSpan` / `NumericResult` / `NumericSpan` / `PronounTextResult` / `PronounMention` / `PronounAnalysisResult` / `CliticSegment` / `SpellingReport` / `SpellingCorrection` | dataclass | Frozen result records (`PronounTextResult` carries the source text in `text`) |
| CLI `aranorm dates` / `aranorm numbers` / `aranorm spelling` | commands | `[text?] [-f FILE] [--json]` (text → file → stdin; since 1.41.0 route through the one-call surfaces); `--json` keys match the Python payloads exactly |
| CLI `aranorm pronouns` | command | `[token?] [-f FILE] [--json]` — one token per line (per-token decomposition view on the same fixed engine); the one-call `pronouns()` surface is the whole-text counterpart |

1.41.0 recall fix: the clitic decomposer checked the Arabic character
class on the raw token, so any fully-vocalized token (`كتابُهم`،
`صفحاتِه`) failed `^[\u0621-\u064A...]+$` and was silently treated as
non-Arabic — vocalized text produced zero decompositions. The check now
runs on the diacritic-stripped form, the exact form the segmentation
already works on.

Full guide: [signals.md](signals.md).

---

## One-call text metrics

Since 1.42.0. One-call quantitative profiling over four engines: the
22-axis composite profiler (`AnalysisProfiler`), the weighted quality
score (`QualityScoreAnalyzer`), the vocabulary frequency/diversity
profiler (`WordFrequencyProfiler`) and the idiom detector
(`IdiomAnalyzer`).

| Symbol | Kind | Contract |
|---|---|---|
| `profile(text)` | function | One-call 22-axis composite profiling. Returns `ProfilerResult` with `text`, `axes` (dict of 22 plain-dict payloads — sentiment, coherence, quality, style, rhythm, figurate, quotation, loanwords, root_density, contrast, fillers, complexity, rquestions, anaphora, wordplay and the numeric axes — each with its `label` and full metrics) and `insights` (list of `ProfilerInsight(rule, message)` cross-signal notes). Delegates to `AnalysisProfiler().profile(text)`; the `textprofile --axes` CLI option keeps its subset engine path. Carries `to_dict()`/`to_json()`. Non-`str` raises `InvalidTextError`; empty text is valid → 22 empty axes |
| `quality(text)` | function | One-call weighted composite score. Returns `TextQualityScore` with `score` (0-100), `label` (`excellent` ≥ 90 / `good` ≥ 75 / `fair` ≥ 55 / `poor`), `components` (eight weighted `ComponentScore` records: `name`, `score`, `weight`, `issues` — weights sum to 1.0 and the composite is the weighted sum), `issues`, `suggestions`, `analyzed_text_length` plus `to_dict()`/`to_json()`/`summary()`. Non-`str` raises `InvalidTextError`; empty text is valid → scored like any text |
| `wordfreq(text, top_n=10)` | function | One-call frequency/diversity profiling. Returns `WordFrequencyResult` with `original_text`, `total_tokens`, `unique_types`, `frequency_table` (rank-ordered `FrequencyEntry`: `word`, `count`, `rank`, `relative_frequency`, `first_positions`), `type_token_ratio`, `corrected_ttr`, `root_ttr`, `lexical_density`, `zipf_exponent` (`None` below 4 ranked types), `top_n`. `top_n` (default 10, CLI default 10, engine-wrapper default 20) caps only the table; all summary metrics always cover the whole text. Carries `to_dict()`/`to_json()`. Non-`str` raises `InvalidTextError`; empty text is valid → zero tokens |
| `idioms(text)` | function | One-call fixed-expression detection (35 built-in idioms with spelling variants, category-tagged). Returns `IdiomAnalysisResult` with `original_text`, offset-addressable `idioms` (`IdiomSpan`: `text`, `canonical`, `category`, `start`, `end` — `text[span.start:span.end] == span.text`), `idiom_count`, `by_category` and `unique_idioms` (first-occurrence ordered since the 1.42.0 determinism fix). Carries `to_dict()`/`to_json()`. Non-`str` raises `InvalidTextError`; empty text is valid → no idioms |
| `ProfilerResult` / `ProfilerInsight` / `TextQualityScore` / `ComponentScore` / `WordFrequencyResult` / `FrequencyEntry` / `IdiomAnalysisResult` / `IdiomSpan` | dataclass | Frozen result records (`ProfilerResult` carries the source text in `text`; `IdiomAnalysisResult` in `original_text`) |
| CLI `aranorm textprofile` / `aranorm quality` / `aranorm freqprofile` / `aranorm idioms` | commands | `[text?] [-f FILE] [--json]` (text → file → stdin; since 1.42.0 route through the one-call surfaces — zero drift); `--json` keys match the Python payloads exactly; `textprofile --axes a,b` keeps the subset engine path |

1.42.0 determinism fix: `IdiomAnalysisResult.unique_idioms` was built from
a bare set whose salted iteration order varied across processes — JSON
pipelines and docs captured different orders for the same text on
different runs. It is now ordered by first occurrence (`dict.fromkeys`),
restoring the determinism contract.

Full guide: [textmetrics.md](textmetrics.md).

---

## One-call text analysis

Since 1.43.0. One-call coverage of the two remaining engines: the
composite full-text statistics report (`TextAnalyzer` — stop-word density
via the universal registry, content-word mining, frequency tables,
sentence statistics, complexity heuristic, stop-word dialect hint) and
the antonym-pair scan (`ContrastAnalyzer` — a curated 100+-pair تضاد
lexicon with proclitic/article handling).

| Symbol | Kind | Contract |
|---|---|---|
| `textanalysis(text, *, top_n=10)` | function | One-call full statistical anatomy. Returns `TextAnalysisResult` with `original_text`, `total_tokens` (whitespace tokens), `total_words` (non-empty Arabic words only — since 1.43.0 isolated tatweel/diacritic tokens no longer count), `total_chars`, `unique_words`, `stop_words_count`/`stop_words_ratio` (0.0-1.0), `content_words_count`/`content_words_ratio`, order-preserving `content_words`, `stop_words_found`/`stop_words_by_category`, `word_frequency`/`content_word_frequency`, rank-ordered `top_content_words` (capped by `top_n`, default 10), `avg_word_length`, `lexical_diversity` (0.0-1.0), `stop_word_density` (per sentence), `estimated_complexity` (`simple`/`moderate`/`complex`), `sentence_count`, `avg_sentence_length` and `dialect_hint` (`EGY`/`GLF`/`LEV`/`IRQ`/`NOR` or `None`). Carries `to_dict()`/`to_json()`. Non-`str` raises `InvalidTextError`; empty text is valid → zeroed report |
| `contrast(text)` | function | One-call antonym (تضاد/طباق) detection. Returns `ContrastResult` with offset-addressable `contrast_pairs` (`ContrastPair`: `member_a`, `member_b`, `second_start`/`second_end` — the span of the member completing the opposition — and `normalised_key`), `contrast_density` (contrast-bearing words over all words), `unique_pairs`, `label` (`contrastive` at density ≥ 0.05 / `moderate` at ≥ 0.01 or any pair / `neutral`) and the `contrast_pairs_count` property. Since 1.43.0 digits/Latin letters glued to a member (`الخير2020`) no longer break the match. Carries `to_dict()`/`to_json()`. Non-`str` raises `InvalidTextError`; empty text is valid → `neutral` with no pairs |
| `TextAnalysisResult` / `ContrastResult` / `ContrastPair` | dataclass | Frozen result records (`TextAnalysisResult` carries the source text in `original_text`) |
| CLI `aranorm contrast` | command | `[text?] [-f FILE] [--json]` (text → file → stdin; since 1.43.0 routes through the `contrast()` surface — zero drift); `--json` keys match the Python payloads exactly |

Full guide: [textanalysis.md](textanalysis.md).

---

## One-call composite reporting

Since 1.44.0. The composite full-picture digest: one call that composes
the nine established one-call surfaces (textanalysis, sentiment,
emotions, entities, topics, keywords, readability, style, summarize)
into a single frozen record — every field copied verbatim from the
corresponding surface, so drill-downs can never disagree with the
report you already showed.

| Symbol | Kind | Contract |
|---|---|---|
| `report(text, *, top_n=5, max_sentences=2)` | function | One-call composite full-picture digest. Returns `TextReport` with `original_text`, `word_count`, `sentence_count`, `avg_sentence_length`, `lexical_diversity`, `estimated_complexity`, `dialect_hint`, `sentiment_label`/`sentiment_score`, `dominant_emotion`/`emotion_confidence`, `primary_topic`/`topic_confidence`/`top_topics`, `entity_count`/`entities_by_type`, `keywords`/`keyword_count`, `readability_score`/`readability_label`, `style_label`, `summary_text`/`summary_sentence_count` and the computed `overview` one-line digest. Every field equals the corresponding surface call (zero drift by construction). Non-`str` raises `InvalidTextError`; `top_n`/`max_sentences` below 1 raise `ConfigurationError`; empty text is valid, falling back to each sub-verdict's documented empty contract |
| `TextReport` | dataclass | Frozen composite record with `to_dict()`/`to_json()` (both including `overview`) |
| CLI `aranorm report` | command | `[text?] [-f FILE] [--top-n N] [--max-sentences N] [--json]` (text → file → stdin; since 1.44.0 routes through the `report()` surface — zero drift); `--json` keys match the Python payload exactly |

Full guide: [reporting.md](reporting.md).

---

## One-call chunking

Since 1.45.0. The LLM/RAG chunking surface: one call that splits a long
Arabic document into sentence-aware, token-budgeted pieces with an
optional sliding-window overlap — the engine the utils toolbox has
always exposed, now with the exact-span invariant.

| Symbol | Kind | Contract |
|---|---|---|
| `chunk(text, *, max_tokens=512, overlap_tokens=0, respect_sentences=True)` | function | One-call chunking. Returns `List[TextChunk]`; every chunk satisfies `text[c.char_start:c.char_end] == c.text` (exact source spans, the 1.45.0 engine fix). Non-`str` raises `InvalidTextError`; `max_tokens < 1` or `overlap_tokens` outside `[0, max_tokens)` raise `ValueError`; empty/whitespace-only text is valid and returns `[]` |
| `TextChunk` | dataclass | One chunk: `text`, `index`, `char_start`, `char_end`, `token_count`, `is_last`; carries `to_dict()`/`to_json()` matching the CLI JSON keys |
| `chunk_text(text, max_tokens=512, overlap_tokens=0)` | function | Strings-only convenience wrapper around `TextChunker` |
| `TextChunker` | class | The underlying engine: `chunk(text)`, `chunk_iter(text)`, `chunk_texts([...])` |
| CLI `aranorm chunk` | command | `[text?] [-f FILE] [--max-tokens N] [--overlap-tokens N] [--no-sentences] [--json]` (text → file → stdin; since 1.45.0 routes through the `chunk()` surface — zero drift); `--json` emits the exact list of `to_dict()` payloads |

Full guide: [chunking.md](chunking.md).

---

## One-call corpus toolkit

Since 1.46.0. The corpus-level surface: seven functions over the engines
the `analysis` subpackage has always shipped (`CorpusAnalyzer`,
`CorpusStopWordsBuilder`, `TextDiffReport`, `TextSimilarityMatrix`) —
one implementation, every entry point, no drift. `CorpusAnalysisResult`
and `DocumentStats` and `CorpusStopWordsResult` gained
`to_dict()`/`to_json()` in 1.46.0 with sorted set fields; and the
`overlap_analysis` pair decoding is fixed (reported pairs always match
the `"i,j"` matrix keys — before 1.46.0 a 3+ document corpus could
report a document paired with itself, e.g. `(1, 1)` instead of `(1, 2)`).

| Symbol | Kind | Contract |
|---|---|---|
| `corpus(texts, top_n=20)` | function | Corpus-wide stop-word/content statistics. Returns `CorpusAnalysisResult` (totals, frequency tables, per-document `DocumentStats`, diversity metrics). Empty/whitespace documents are skipped; empty input returns a zero-document result; non-`str` members or a bare `str` raise `InvalidTextError` |
| `overlap(texts)` | function | Pairwise Jaccard overlap + per-document distinctiveness. Returns `OverlapAnalysisResult` with `overlap_matrix` (`"i,j"` keys), `most_similar_pair`/`least_similar_pair` guaranteed to match the matrix keys, `average_similarity` and `distinctiveness` |
| `corpus_compare(corpus_a, corpus_b, top_n=20)` | function | Two-corpus stop-word profile comparison; returns the engine dict contract (`corpus_a`, `corpus_b`, `shared_stop_words`, `unique_to_a`, `unique_to_b`, `jaccard_similarity`) unchanged |
| `corpus_stopwords(texts, *, min_doc_frequency=2, max_doc_frequency_ratio=0.85, min_word_length=2, top_n=100, exclude_known_stop_words=False)` | function | Mines domain stop-word candidates ranked by document frequency over inverse content value. Returns `CorpusStopWordsResult`; `to_dict()`/`to_json()` emit the frozenset as a sorted list |
| `diff(source, target)` | function | Token-level diff: ordered equal/insert/delete/replace ops, `similarity_ratio`, inserted/deleted/replaced/unchanged counts; `TextDiffResult` with `is_identical`, `to_dict()`/`to_json()`. Non-`str` raises `InvalidTextError` |
| `diff_from_normalization(source, result)` | function | Diff against a `NormalizationResult` (extracts `normalized_text`); rejects non-`NormalizationResult` with `InvalidTextError` |
| `matrix(texts, score_key="overall_similarity")` | function | Full pairwise similarity over a collection. Returns `SimilarityMatrixResult` with the symmetric `matrix`, ranked `closest`, `duplicate_pairs` and `find_closest_pairs(threshold, top_n)`; invalid `score_key` raises `ValueError` |
| CLI `aranorm overlap` | command | `-f FILE [--json]` (one document per line); routes through the `overlap()` surface — zero drift. `corpus`, `diff` and `similar` also route through the same surface |

Full guide: [corpus.md](corpus.md).

---

## One-call n-grams & collocations

Since 1.47.0. The phrase-structure surface: `ngrams()` mines recurring
content *n*-grams, `collocations()` scores statistically significant
adjacent word pairs (natural-log PMI) and `concordance()` returns
keyword-in-context (KWIC) lines — all over the same `NGramAnalyzer` engine
the three CLI commands route through. Tokens are reduced to the canonical
key the word-frequency profiler uses (diacritics removed, hamza/alef
normalized, taa-marbuta folded), attached punctuation is stripped and pure
punctuation tokens dropped. Keyword matching is whole-word on the canonical
key (diacritics-insensitive, no stemming). Fully deterministic; empty input
and absent keywords are valid zero results.

| Symbol | Kind | Contract |
|---|---|---|
| `ngrams(text, n=2, *, top_n=20, ignore_stopwords=True)` | function | Recurring *n*-gram phrases. With `ignore_stopwords=True` a window is kept only when every token is a content word (no cross-boundary phrases). Returns `NGramResult` (totals, `unique_ngrams`, rank-ordered `NGramEntry` records with `ngram`, `count`, `relative_frequency`, `first_positions`). `n < 1` raises `ValueError`; non-`str` raises `InvalidTextError` |
| `collocations(text, *, top_n=10, min_count=2, exclude_stopwords=True)` | function | Adjacent pairs kept at `min_count` occurrences, PMI-ranked (`log(p(pair)/(p(w1)*p(w2)))`), ties by count then first occurrence. Returns `CollocationResult` (`total_pairs`, `unique_pairs`, `CollocationPair` records). Non-`str` raises `InvalidTextError` |
| `concordance(text, keyword, *, width=5, max_lines=20)` | function | KWIC lines in text order: `left`/`right` context word lists, `token_index`, `char_offset` — every offset is a verbatim `text[offset:...]` address. `match_count` reports all occurrences even when `max_lines` caps the lines. Non-`str` text/keyword raises `InvalidTextError` |
| `NGramAnalyzer` | class | The shared engine: `analyze(text, n)`, `collocations(text)`, `concordance(text, keyword)`; module-level `analyze_ngrams`/`analyze_collocations`/`analyze_concordance` wrappers also exported |
| `NGramResult` / `NGramEntry` / `CollocationResult` / `CollocationPair` / `ConcordanceResult` / `ConcordanceLine` | dataclass | All carry `to_dict()` / `to_json()` matching the CLI `--json` keys |
| CLI `aranorm ngrams` / `collocations` / `concordance` | commands | `ngrams TEXT [--n N --top-n N --raw --json]`, `collocations TEXT [--top-n N --min-count N --keep-stopwords --json]`, `concordance TEXT KEYWORD [--width N --max-lines N --json]`; all accept `-f FILE`/stdin and route through the same surfaces — zero drift |

Full guide: [ngrams.md](ngrams.md).

---

## One-call batch analysis

Since 1.48.0. The corpus-verdict surface: `batch(texts)` aggregates the
`CorpusAnalyzer` + `QualityScoreAnalyzer` + `SpellingAnalyzer` +
`LanguageDetector` engines through `BatchAnalyzer` into one
`BatchAnalysisReport` — size, composite quality with band counts, script
and detector-label distributions, readability average, spelling totals with
the most frequent corrections, vocabulary size, lexical diversity and
actionable recommendations. Deterministic: distribution keys follow
first-occurrence text order, `top_issues` sorts by descending count then
alphabetically, and the same corpus yields byte-identical `to_json()` in
every process. Empty iterable is a valid empty report (`texts_count == 0`).

| Symbol | Kind | Contract |
|---|---|---|
| `batch(texts)` | function | One call over any iterable of `str` documents. Returns `BatchAnalysisReport` (`texts_count`, `total_tokens`, `total_chars`, `avg_quality_score` 0–100, `quality_distribution` bands `excellent` ≥ 90 / `good` ≥ 75 / `fair` ≥ 55 / `poor` < 55, `language_distribution`, `dialect_distribution`, `avg_readability`, `spelling_issues_total`, `unique_words`, `top_issues`, `corpus_lexical_diversity`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError` |
| `BatchAnalyzer` | class | The shared engine: `analyze(texts)`; also the legacy `analyze_batch(texts)` shortcut — `batch(texts).to_dict() == analyze_batch(texts).to_dict()` always |
| `BatchAnalysisReport` / `QualityDistribution` | dataclass | `to_dict()` / `to_json()` / `summary()`; quality bands `excellent` ≥ 90 / `good` ≥ 75 / `fair` ≥ 55 / `poor` < 55 |
| `DedupeReport` / `DuplicatePair` / `DedupeCluster` | dataclass | `to_dict()` / `to_json()` / `summary()`; pairs sort best-first with `(i, j)` tie order; clusters carry a `representative` (smallest member index) |
| CLI `aranorm batchreport -f FILE [--json]` | command | One document per line; same payload as `batch()` plus a `"texts"` echo in JSON — zero drift. (The pre-existing `aranorm batch` command is the bulk normalizer and keeps its meaning) |

Full guide: [batch.md](batch.md).

## One-call duplicate detection

Since 1.49.0. The duplicate-verdict surface: `dedupe(texts)` reduces every
text to canonical tokens (diacritics, hamza variants, alef and taa-marbuta
folded, punctuation stripped), scores identical canonical sequences as
1.0 (`exact`), everything else by exact Jaccard similarity over canonical
word shingles (default `ngram_size=3`; shorter texts compare through their
whole canonical sequence), with a loss-free length prune that only skips
pairs provably below the threshold — identical to brute force — and groups
hits into union-find clusters with a `representative` (smallest member
index). Deterministic: pairs sort best-first with `(i, j)` ascending tie
order, clusters sort by representative, the same corpus yields
byte-identical `to_json()` in every process. Empty iterable is a valid
empty report; punct-only texts never match anything.

| Symbol | Kind | Contract |
|---|---|---|
| `dedupe(texts, *, threshold=0.85, ngram_size=3)` | function | One call over any iterable of `str` documents. Returns `DedupeReport` (`texts_count`, `threshold`, `shingle_size`, `pairs`, `clusters`, `exact_duplicate_pairs`, `near_duplicate_pairs`, `duplicate_texts`, `unique_texts`, `recommendations`, `deterministic`). A bare `str`, non-`str` members, `threshold` outside `(0, 1]` or `ngram_size < 1` raise `InvalidTextError` |
| `DedupeAnalyzer` | class | The engine: `analyze(texts, *, threshold=0.85, ngram_size=3)` — `dedupe(texts).to_dict() == DedupeAnalyzer().analyze(texts).to_dict()` always |
| `DuplicatePair` / `DedupeCluster` | dataclass | Pair: `i`, `j`, `score`, `kind` (`exact`/`near`), `shared_shingles`. Cluster: `representative`, sorted `members`, `size`. All carry `to_dict()` |
| CLI `aranorm dedupe -f FILE [-t T] [-n N] [--json]` | command | One document per line; same payload as `dedupe()` plus a `"texts"` echo in JSON — zero drift |

Distinct from `deduplicate()` (since 1.26.0): `dedupe()` is the full
audit report (pairs, clusters, recommendations); `deduplicate()` is the
sequential first-occurrence-wins cleaning filter returning kept + dropped
texts.

Full guide: [dedupe.md](dedupe.md).

---

## One-call BM25 corpus search

Since 1.50.0. The query-side retrieval surface: `search(texts, query)` reduces the query and every document to the same canonical tokens (diacritics, hamza variants, alef and taa-marbuta folded, punctuation stripped), drops stop-word query terms by default (deduplicated, each unique term votes once), and scores every document with classic Okapi BM25 — `idf(t) = ln(1 + (N - df + 0.5)/(df + 0.5))` (the always-positive Lucene variant), `k1 = 1.5` term-frequency saturation, `b = 0.75` length normalization. Hits sort best-first with ascending-index tie order and truncate to `top_n` (default 5) while `matched_docs` always reports the full match count; every hit carries sorted `matched_terms`, `term_count` and a `snippet` cut from the original text around its best-matching term. Deterministic: the same corpus and query yield byte-identical `to_json()` in every process. Empty iterable is a valid empty result; punct-only documents never match yet still count toward the corpus statistics; a stop-word-only query is valid and matches nothing with an actionable recommendation.

| Symbol | Kind | Contract |
|---|---|---|
| `search(texts, query, *, top_n=5, k1=1.5, b=0.75, include_stopwords=False)` | function | One call over any iterable of `str` documents plus a non-empty `str` query. Returns `SearchResult` (`query`, `query_terms` sorted canonical searched terms, `texts_count`, `matched_docs`, `hits`, `top_n`, `k1`, `b`, `include_stopwords`, `recommendations`, `summary()`). A bare `str`, non-`str` members, an empty query, `top_n < 1`, `k1 <= 0` or `b` outside `[0, 1]` raise `InvalidTextError` |
| `SearchAnalyzer` | class | The engine: `analyze(texts, query, *, top_n=5, k1=1.5, b=0.75, include_stopwords=False)` — `search(texts, q).to_dict() == SearchAnalyzer().analyze(texts, q).to_dict()` always |
| `SearchHit` | dataclass | `index`, `score` (BM25, > 0), sorted `matched_terms`, `term_count`, `snippet` (original-text window). Carries `to_dict()` |
| CLI `aranorm search QUERY -f FILE [--top-n N] [--k1 X] [--b Y] [--keep-stopwords] [--json]` | command | One document per line; same payload as `search()` plus a `"texts"` echo in JSON — zero drift |

Distinct from `corpus()` / `matrix()` / `compare_texts()` (document-vs-document comparison): `search()` is the query-side retrieval half. A typical RAG ingest chains `dedupe()` first, then `search()` on the survivors at answer time.

Full guide: [search.md](search.md).

## One-call corpus clustering

Since 1.51.0. The organization-side grouping surface: `cluster(texts)` partitions a whole collection into deterministic vocabulary groups in one call. Every text is reduced to its canonical content-word set — the shared canonical key (diacritics, hamza variants, alef and taa-marbuta folded, punctuation stripped) with stop words dropped by default (the same registry the search engine consults) and the definite-article family `وال فال بال كال لل ال` folded off the vocabulary view so `بالمباراة` and `المباراة` share one entry while `فريق` and `هدف` keep their identity. Every pair is scored by exact Jaccard similarity between the unordered word sets; links at or above `threshold` (default `0.2`) are grouped with a union-find into a **full partition** where every text is assigned — a text that links to nothing is honestly reported as its own one-member cluster (its own top terms as the label), and texts with no canonical content words become singletons with an empty label. Each cluster carries up to five characteristic `terms` (shared vocabulary ranked by total frequency, alphabetical ties) and a ready-made `label`; `links` keeps the evidence — pair, Jaccard score and sorted `shared_terms` — best first. Deterministic: the same corpus yields byte-identical `to_json()` in every process. Distinct from `dedupe()` (ordered word shingles = phrasing copies, only size ≥ 2 clusters) and `search()` (query-side ranking).

| Symbol | Kind | Contract |
|---|---|---|
| `cluster(texts, *, threshold=0.2, keep_stopwords=False)` | function | One call over any iterable of `str` documents. Returns `ClusterReport` (`clusters`, `links`, `texts_count`, `threshold`, `keep_stopwords`, `clusters_count`, `clustered_texts`, `singleton_texts`, `largest_cluster_size`, `recommendations`, `summary()`). A bare `str`, non-`str` members or `threshold` outside `(0, 1]` raise `InvalidTextError` |
| `ClusterAnalyzer` | class | The engine: `analyze(texts, *, threshold=0.2, keep_stopwords=False)` — `cluster(texts).to_dict() == ClusterAnalyzer().analyze(texts).to_dict()` always |
| `TextCluster` | dataclass | `representative` (smallest member index), sorted `members`, `size`, up to five characteristic `terms`, `label` (`", ".join(terms)`, empty for content-free texts). Carries `to_dict()` |
| `ClusterLink` | dataclass | `i` < `j`, exact Jaccard `score`, sorted `shared_terms`. Carries `to_dict()` |
| CLI `aranorm cluster -f FILE [--threshold T] [--keep-stopwords] [--json]` | command | One document per line; same payload as `cluster()` plus a `"texts"` echo in JSON — zero drift |

A typical RAG ingest chains `dedupe()` (drop copies) → `cluster()` (organize survivors) → `search()` per cluster (retrieve within a theme).

Full guide: [cluster.md](cluster.md).

---

## One-call corpus topics

Since 1.52.0. The topic-side routing surface: `corpus_topics(texts)` classifies every document in a collection by topic and aggregates the verdicts in one call, over the exact default `TopicClassifier` engine the topic toolkit has always exposed — zero drift: the per-document verdicts are field-identical to `analyze_topics(text)`. The report carries both layers: per-document `TopicDoc` verdicts in input order (`index`, `primary_topic`, raw-lexicon-evidence `primary_score`, normalised top-2-gap `confidence`, the `top_topics` top-3 ranking, matched-lexicon `topic_word_count`) and the corpus aggregates — the primary-topic `distribution` with first-occurrence key order, the `dominant_topic` with `dominant_count` (ties resolve to the earlier first occurrence), and the honest `classified` / `unclassified` split (a `general` primary with a zero score is *without topic evidence*, not a confident verdict) plus deterministic `recommendations`. Fully deterministic: the same corpus yields byte-identical `to_json()` in every process (regression-locked under three `PYTHONHASHSEED` values).

| Symbol | Kind | Contract |
|---|---|---|
| `corpus_topics(texts)` | function | One call over any iterable of `str` documents. Returns `TopicCorpusReport` (`texts_count`, `documents`, `distribution`, `dominant_topic`, `dominant_count`, `classified`, `unclassified`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report |
| `TopicCorpusAnalyzer` | class | The engine: `analyze(texts)` — `corpus_topics(texts).to_dict() == TopicCorpusAnalyzer().analyze(texts).to_dict()` always |
| `TopicDoc` | dataclass | `index`, `primary_topic`, `primary_score`, `confidence`, `top_topics`, `topic_word_count`. Carries `to_dict()` |
| CLI `aranorm topicsreport -f FILE [--json]` | command | One document per line; same payload as `corpus_topics()` plus a `"texts"` echo in JSON — zero drift |

A typical RAG routing chains `batch()` (quality gate) → `corpus_topics()` (route by topic) → `cluster()` (group same-subject documents) → `search()` per topic (retrieve within a theme).

Full guide: [corpus_topics.md](corpus_topics.md).

---

## One-call corpus temporal timeline

Since 1.53.0. The time-side routing surface: `timeline(texts)` builds the corpus-wide temporal timeline in one call over the exact default `DateAnalyzer` engine the date toolkit has always exposed — zero drift: the per-document evidence is field-identical to `analyze_dates(text)`. The report carries both layers: per-document `TimelineDoc` evidence in input order (`index`, `date_count`, `hijri_count`, `gregorian_count`, `numeric_count`, `calendars`, `years`, `iso_dates`) and the corpus aggregates — `year_counts` / `month_counts` counting date instances in ascending chronological order (a Hijri date votes its own calendar year while the Gregorian ISO feeds the months and the span), the `earliest` / `latest` Gregorian ISO span, the `peak_year` with `peak_count` (ties resolve to the earlier year), and the honest `dated` / `undated` split (a document with zero detected dates is *without date evidence*, never invented) plus deterministic `recommendations`. Fully deterministic: the same corpus yields byte-identical `to_json()` in every process (regression-locked under three `PYTHONHASHSEED` values).

| Symbol | Kind | Contract |
| --- | --- | --- |
| `timeline(texts)` | function | One call over any iterable of `str` documents. Returns `TimelineReport` (`texts_count`, `documents`, `total_dates`, `year_counts`, `month_counts`, `earliest`, `latest`, `peak_year`, `peak_count`, `dated`, `undated`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report |
| `TimelineAnalyzer` | class | The engine: `analyze(texts)` — `timeline(texts).to_dict() == TimelineAnalyzer().analyze(texts).to_dict()` always |
| `TimelineReport` / `TimelineDoc` | dataclass | Frozen records with `to_dict()` / `to_json()` / `summary()` |
| CLI `aranorm timeline -f FILE [--json]` | command | One document per line; same payload as `timeline()` plus a `"texts"` echo in JSON — zero drift |

A typical RAG routing chains `batch()` (quality gate) → `timeline()` (route by period) → `search()` per year (retrieve within a time window), composing with `corpus_topics()` for the subject axis.

Full guide: [timeline.md](timeline.md).

---

## One-call corpus sentiment

Since 1.54.0. The tone-side routing surface: `corpus_sentiment(texts)` scores the sentiment of every document in one call over the exact default `SentimentAnalyzer` engine the insights toolkit has always exposed — zero drift: the per-document verdict is field-identical to `analyze_sentiment(text).to_dict()`. The report carries both layers: per-document `SentimentDoc` verdicts in input order (`index`, `score`, `label`, `confidence`, `positive_words`, `negative_words`, `intensifiers_found`, `negated_words`) and the corpus aggregates — `label_counts` in first-occurrence key order, the `dominant_label` with `dominant_count` (ties resolve to the earlier first occurrence), the `mean_score` over all documents, the `most_positive` / `most_negative` triage entry points (earlier-index tie rule, `None` when no document carries tone evidence), and the honest `toned` / `toneless` split (a document with zero polarity words is *without tone evidence*, never invented) plus deterministic `recommendations`. Fully deterministic: the same corpus yields byte-identical `to_json()` in every process (regression-locked under three `PYTHONHASHSEED` values).

| Symbol | Kind | Contract |
| --- | --- | --- |
| `corpus_sentiment(texts)` | function | One call over any iterable of `str` documents. Returns `SentimentCorpusReport` (`texts_count`, `documents`, `label_counts`, `dominant_label`, `dominant_count`, `mean_score`, `most_positive`, `most_negative`, `toned`, `toneless`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report |
| `SentimentCorpusAnalyzer` | class | The engine: `analyze(texts)` — `corpus_sentiment(texts).to_dict() == SentimentCorpusAnalyzer().analyze(texts).to_dict()` always |
| `SentimentCorpusReport` / `SentimentDoc` | dataclass | Frozen records with `to_dict()` / `to_json()` / `summary()` |
| CLI `aranorm sentimentreport -f FILE [--json]` | command | One document per line; same payload as `corpus_sentiment()` plus a `"texts"` echo in JSON — zero drift |

A typical review triage chains `corpus_sentiment()` (route by tone) → `most_negative` (triage entry point) → `emotions()` on the hot documents (which feeling drives it), composing with `cluster()` for same-tone grouping and `search()` for ranking inside the route.

Full guide: [corpus_sentiment.md](corpus_sentiment.md).

---

## One-call corpus emotions

Since 1.55.0. The emotion-side routing surface: `corpus_emotions(texts)` classifies the emotion of every document in one call over the exact default `EmotionAnalyzer` engine the assessment toolkit has always exposed — zero drift: the per-document verdict is field-identical to `analyze_emotions(text).to_dict()` (minus the echoed `text`, plus the derived `total_matches`). The report carries both layers: per-document `EmotionDoc` verdicts in input order (`index`, `dominant_emotion`, `confidence`, `counts`, `matched_words`, `total_matches`) and the corpus aggregates — `emotion_counts` in the canonical bucket order (`joy`, `sadness`, `anger`, `fear`, `surprise`, `disgust`, `trust`, `hope`), the `verdict_counts` distribution in first-occurrence key order, the `dominant_emotion` with `dominant_count` (ties resolve to the earlier first occurrence), the `most_emotional` triage entry point (earlier-index tie rule, `None` when no document carries evidence), and the honest `emotional` / `unevidenced` split (a document with zero emotion matches is *without emotion evidence*, never invented) plus deterministic `recommendations` — a dominant negative-valence verdict (`sadness`/`anger`/`fear`/`disgust`) adds the `corpus_sentiment()` polarity cross-check routing. Fully deterministic: the same corpus yields byte-identical `to_json()` in every process (regression-locked under three `PYTHONHASHSEED` values).

| Symbol | Kind | Contract |
| --- | --- | --- |
| `corpus_emotions(texts)` | function | One call over any iterable of `str` documents. Returns `EmotionCorpusReport` (`texts_count`, `documents`, `emotion_counts`, `verdict_counts`, `dominant_emotion`, `dominant_count`, `most_emotional`, `emotional`, `unevidenced`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report (with the canonical all-zero bucket skeleton in `emotion_counts`) |
| `EmotionCorpusAnalyzer` | class | The engine: `analyze(texts)` — `corpus_emotions(texts).to_dict() == EmotionCorpusAnalyzer().analyze(texts).to_dict()` always |
| `EmotionCorpusReport` / `EmotionDoc` | dataclass | Records with `to_dict()` / `to_json()` / `summary()` |
| CLI `aranorm emotionsreport -f FILE [--json]` | command | One document per line; same payload as `corpus_emotions()` plus a `"texts"` echo in JSON — zero drift |

A typical support triage chains `corpus_emotions()` (route by feeling) → `most_emotional` (triage entry point) → `corpus_sentiment()` on the routed bucket (polarity cross-check), composing with `cluster()` for same-emotion grouping and `search()` for ranking inside the route.

Full guide: [corpus_emotions.md](corpus_emotions.md).

---

## One-call corpus entities

Since 1.56.0. The entity-side routing surface: `corpus_entities(texts)` extracts the entities of every document in one call over the exact default `EntityAnalyzer` engine the extraction toolkit has always exposed — zero drift: the per-document verdict is field-identical to `analyze_entities(text).to_dict()` (minus the echoed `original_text`). The report carries both layers: per-document `EntityDoc` verdicts in input order (`index`, `entities`, `by_type`, `entity_count`, the six per-type counters, `coverage_ratio`) and the corpus aggregates — `type_counts` in the canonical type order (`person`, `location`, `organization`, `money`, `date`, `phone`), the `top_entities` ranked `(surface, type)` mention table (count-descending with first-occurrence ties, each entry carrying its document indices), the `dominant_type` with `dominant_type_count` (ties resolve to the earlier canonical type), the `most_entities` triage entry point (earlier-index tie rule, `None` when no document carries evidence), and the honest `evidenced` / `unevidenced` split (a document with zero entities is *without entity evidence*, never invented) plus deterministic `recommendations` — a person-dominant corpus adds the `redact()` PII-scrubbing routing and a money-dominant corpus routes to a `timeline()` period cross-check. Fully deterministic: the same corpus yields byte-identical `to_json()` in every process (regression-locked under three `PYTHONHASHSEED` values).

| Symbol | Kind | Contract |
| --- | --- | --- |
| `corpus_entities(texts)` | function | One call over any iterable of `str` documents. Returns `EntityCorpusReport` (`texts_count`, `documents`, `type_counts`, `top_entities`, `dominant_type`, `dominant_type_count`, `most_entities`, `evidenced`, `unevidenced`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report (with the canonical all-zero type skeleton in `type_counts`) |
| `EntityCorpusAnalyzer` | class | The engine: `analyze(texts)` — `corpus_entities(texts).to_dict() == EntityCorpusAnalyzer().analyze(texts).to_dict()` always |
| `EntityCorpusReport` / `EntityDoc` | dataclass | Records with `to_dict()` / `to_json()` / `summary()` |
| CLI `aranorm entitiesreport -f FILE [--json]` | command | One document per line; same payload as `corpus_entities()` plus a `"texts"` echo in JSON — zero drift |

A typical news-desk triage chains `corpus_entities()` (route by entity type) → `most_entities` (triage entry point) → `search()` inside the routed bucket (rank the mentions), composing with `redact()` for the person-dominant PII gate, `timeline()` for the money-dominant period cross-check and `cluster()` for same-theme grouping.

Full guide: [corpus_entities.md](corpus_entities.md).

---

## One-call corpus readability

Since 1.57.0. The difficulty-side routing surface: `corpus_readability(texts)` scores the readability of every document in one call over the exact default `ArabicReadabilityAnalyzer` engine the assessment toolkit has always exposed — zero drift: the per-document verdict is field-identical to `analyze_readability(text).to_dict()` (minus the echoed `text_preview`). The report carries both layers: per-document `ReadabilityDoc` verdicts in input order (`index`, the 0–100 FARS `score`, `readability_label`, all sentence / word / vocabulary / complexity metrics, the five `detail` sub-scores) and the corpus aggregates — `label_counts` in the canonical label order (`very_easy`, `easy`, `moderate`, `complex`, `very_complex`, always summing to `evidenced`), the `mean_score` over all documents with its `score_std` spread (unevidenced documents contribute 0.0), the `dominant_label` with `dominant_count` (ties resolve to the earlier canonical label), the `easiest` / `hardest` triage entry points (earlier-index tie rule, `None` when no document carries evidence), and the honest `evidenced` / `unevidenced` split (an empty or wordless document — label `unknown` — is *without readability evidence*, never a confident verdict) plus deterministic `recommendations` — a complex/very_complex-dominant corpus adds the simplify-first `summarize()` routing and an easy-dominant corpus names the watchpoint document. Fully deterministic: the same corpus yields byte-identical `to_json()` in every process (regression-locked under three `PYTHONHASHSEED` values).

| Symbol | Kind | Contract |
| --- | --- | --- |
| `corpus_readability(texts)` | function | One call over any iterable of `str` documents. Returns `ReadabilityCorpusReport` (`texts_count`, `documents`, `label_counts`, `mean_score`, `score_std`, `mean_sentence_length`, `mean_type_token_ratio`, `dominant_label`, `dominant_count`, `easiest`, `hardest`, `evidenced`, `unevidenced`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report (with the canonical all-zero label skeleton in `label_counts`) |
| `ReadabilityCorpusAnalyzer` | class | The engine: `analyze(texts)` — `corpus_readability(texts).to_dict() == ReadabilityCorpusAnalyzer().analyze(texts).to_dict()` always |
| `ReadabilityCorpusReport` / `ReadabilityDoc` | dataclass | Records with `to_dict()` / `to_json()` / `summary()` |
| CLI `aranorm readabilityreport -f FILE [--json]` | command | One document per line; same payload as `corpus_readability()` plus a `"texts"` echo in JSON — zero drift |

A typical content-desk triage chains `corpus_readability()` (route by difficulty label) → `hardest` (triage entry point) → `summarize()` on the routed document (condense it), composing with `cluster()` for same-difficulty grouping, `search()` for ranking inside a route and `analyze_readability()` for the five-component breakdown of one document.

Full guide: [corpus_readability.md](corpus_readability.md).

---

## One-call corpus dialect identification

Since 1.58.0. The variety-side routing surface: `corpus_dialects(texts)` identifies the dialect of every document in one call over the exact default `DialectIdentifier` engine the single-text dialect surface has always exposed — zero drift: the per-document verdict is field-identical to `dialect(text).to_dict()` (plus the `index`). The report carries both layers: per-document `DialectDoc` verdicts in input order (`index`, `dialect_label`, `confidence`, `is_msa`) and the corpus aggregates — `label_counts` in the canonical label order (`EGY`, `GLF`, `LEV`, `IRQ`, `NOR`, `TUN`, `MSA`, `YEM`, `SDN`, `MTN`, always summing to `evidenced`), the `msa_count` / `dialectal_count` register split with the honest `assumed_msa_count` flag (an `MSA` verdict at confidence exactly `0.40` is the engine's no-marker default — assumed, not measured; positive MSA marker evidence sits above it), the `mean_confidence` over all documents (unevidenced contribute 0.0), the `dominant_label` with `dominant_count` (ties resolve to the earlier canonical label), the `most_confident` triage entry point (earlier-index tie rule, `None` when no document carries evidence), and the honest `evidenced` / `unevidenced` split (an empty or non-Arabic document — label `UNK` — is *without dialect evidence*, never a confident verdict) plus deterministic `recommendations` — a dialectal-dominant corpus adds the normalize-before-MSA-models routing and a mixed-register corpus routes the dialectal documents through the pipeline's `dialect_id` stage. Fully deterministic: the same corpus yields byte-identical `to_json()` in every process (regression-locked under three `PYTHONHASHSEED` values).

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
report.assumed_msa_count                  # 1 — the no-marker MSA default
report.mean_confidence                    # 0.5529
report.most_confident                     # 0
report.label_counts
# {'EGY': 1, 'GLF': 1, 'LEV': 0, 'IRQ': 0, 'NOR': 1, 'TUN': 0, 'MSA': 2, 'YEM': 0, 'SDN': 0, 'MTN': 0}
report.summary()
# 'Dialects: 7 text(s) — dominant label "MSA" (2 doc(s)); 2 MSA + 3 dialectal; 5 with dialect evidence + 2 without.'
```

| Symbol | Kind | Contract |
|---|---|---|
| `corpus_dialects(texts)` | function | One call over any iterable of `str` documents. Returns `DialectCorpusReport` (`texts_count`, `documents`, `label_counts`, `msa_count`, `dialectal_count`, `assumed_msa_count`, `mean_confidence`, `dominant_label`, `dominant_count`, `most_confident`, `evidenced`, `unevidenced`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report (with the canonical all-zero label skeleton in `label_counts`) |
| `DialectCorpusAnalyzer` | class | The engine: `analyze(texts)` — `corpus_dialects(texts).to_dict() == DialectCorpusAnalyzer().analyze(texts).to_dict()` always |
| `DialectCorpusReport` / `DialectDoc` | dataclass | The frozen report and its per-document verdict; `DialectDoc` is field-identical to `dialect(t).to_dict()` plus `index`; both carry `to_dict()` / `to_json()` |
| `DIALECT_LABELS` | constant | The canonical label order (`EGY` … `MTN`) that governs `label_counts` and the dominant-label tie rule |
| CLI `aranorm dialectreport -f FILE [--json]` | command | One document per line; same payload as `corpus_dialects()` plus a `"texts"` echo in JSON — zero drift |

A typical dialect-data curation pass chains `corpus_dialects()` (route by variety label) → `most_confident` (triage entry point) → `normalize()` on the dialectal documents (clean them before MSA-trained models), composing with `cluster()` for same-variety grouping, `search()` for ranking inside a route, `dialect()` for one document and `assumed_msa_count` review for the no-marker stragglers.

Full guide: [corpus_dialects.md](corpus_dialects.md).

---

## One-call corpus style

Since 1.59.0. The register-side routing surface: `corpus_style(texts)` scores the register (style) of every document in one call over the exact default `StyleAnalyzer` engine the single-text style surface has always exposed — zero drift: the per-document verdict is field-identical to `style(text).to_dict()` (plus the `index`; the evidence lists folded into counts). The report carries both layers: per-document `StyleDoc` verdicts in input order (`index`, `label`, `style_index`, the three signal intensities, `formal_count` / `colloquial_count` / `digital_hits` / `emoji_count`) and the corpus aggregates — `label_counts` in the canonical label order (`formal`, `semi_formal`, `informal`, `mixed`, `digital`, always summing to `evidenced`), the `formal_side` / `casual_side` / `mixed_count` register split (the three buckets sum to `evidenced`) with the honest `assumed_digital_count` flag (a zero-evidence document reads `digital` at index `0.0` — the engine's neutral-band default, assumed, not measured; evidenced digital documents are bucketed in `label_counts["digital"]`), the `mean_index` over all documents (unevidenced contribute 0.0), the `dominant_label` with `dominant_count` (ties resolve to the earlier canonical label), the `most_formal` / `most_casual` triage entry points (earlier-index tie rule, `None` when no document carries evidence), and the honest `evidenced` / `unevidenced` split (a document without any matched marker or signal is *without register evidence*, never a confident verdict) plus deterministic `recommendations` — a casual-dominant corpus adds the normalize-before-MSA-models routing and a mixed-register corpus adds the register-separation recommendation; when the two triage endpoints differ the spread is named at `most_formal` and `most_casual`. Fully deterministic: the same corpus yields byte-identical `to_json()` in every process (regression-locked under three `PYTHONHASHSEED` values).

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
report.assumed_digital_count              # 3 — the neutral-band default
report.mean_index                         # -0.0596
report.most_formal                        # 0
report.most_casual                        # 1
report.label_counts
# {'formal': 1, 'semi_formal': 1, 'informal': 1, 'mixed': 1, 'digital': 0}
report.summary()
# 'Style: 7 text(s) — dominant label "formal" (1 doc(s)); 2 formal-side + 1 casual-side + 1 mixed; 4 with register evidence + 3 without.'
```

| Symbol | Kind | Contract |
|---|---|---|
| `corpus_style(texts)` | function | One call over any iterable of `str` documents. Returns `StyleCorpusReport` (`texts_count`, `documents`, `label_counts`, `formal_side`, `casual_side`, `mixed_count`, `assumed_digital_count`, `mean_index`, `dominant_label`, `dominant_count`, `most_formal`, `most_casual`, `evidenced`, `unevidenced`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report (with the canonical all-zero label skeleton in `label_counts`) |
| `StyleCorpusAnalyzer` | class | The engine: `analyze(texts)` — `corpus_style(texts).to_dict() == StyleCorpusAnalyzer().analyze(texts).to_dict()` always |
| `StyleCorpusReport` / `StyleDoc` | dataclass | The frozen report and its per-document verdict; `StyleDoc` is field-identical to `style(t).to_dict()` plus `index` (evidence lists folded into counts); both carry `to_dict()` / `to_json()` |
| `STYLE_LABELS` | constant | The canonical label order (`formal` … `digital`) that governs `label_counts` and the dominant-label tie rule |
| CLI `aranorm stylereport -f FILE [--json]` | command | One document per line; same payload as `corpus_style()` plus a `"texts"` echo in JSON — zero drift |

A typical content-curation pass chains `corpus_style()` (route by register label) → `most_formal` / `most_casual` (triage entry points) → `normalize()` on the casual-side documents (clean them before MSA-trained models), composing with `cluster()` for same-register grouping, `search()` for ranking inside a route, `style()` for one document and `assumed_digital_count` review for the zero-evidence stragglers.

Full guide: [corpus_style.md](corpus_style.md).

---

## One-call corpus keywords

Since 1.60.0. The vocabulary-side routing surface: `corpus_keywords(texts)` extracts the keywords of every document in one call over the exact default `KeywordExtractor` engine the single-text keyword surface has always exposed — zero drift: the per-document verdict is field-identical to `analyze_keywords(t).to_dict()` (plus the `index`; the echoed text dropped). The report carries both layers: per-document `KeywordDoc` verdicts in input order (`index`, the keyword table with scores, `top_keywords`, `keyword_count`, `content_word_count`, `stop_word_count`, `coverage_ratio`) and the corpus aggregates — the `corpus_top_terms` ranked vocabulary table `[term, total_freq, doc_freq]` over the engine's canonical keys (a term's reported surface is its most frequent corpus-wide form, ties resolved to the earliest corpus position; clitic-glued forms like `والطاقة` / `للطاقة` / `الطاقة` share one term corpus-wide; ranking is total frequency descending, then document frequency descending, then earliest appearance), the `shared_terms` table restricted to terms carried by 2+ documents (the thematic glue), the `vocabulary_size` / `total_content_tokens` totals, the `mean_coverage` over all documents (unevidenced contribute 0.0), the `most_dense` / `least_dense` triage entry points (earlier-index tie rule, `None` when no document carries keyword evidence), and the honest `evidenced` / `unevidenced` split (a document that yields no keyword — empty, punctuation-only, stop-words-only or too short — is *without keyword evidence*, never an invented verdict) plus deterministic `recommendations` (thematic-glue tagging vs `cluster()` grouping, the dominant-term `search()` inspection, the density triangulation). Fully deterministic: the same corpus yields byte-identical `to_json()` in every process (regression-locked under three `PYTHONHASHSEED` values).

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

| Symbol | Kind | Contract |
|---|---|---|
| `corpus_keywords(texts)` | function | One call over any iterable of `str` documents. Returns `KeywordCorpusReport` (`texts_count`, `documents`, `corpus_top_terms`, `shared_terms`, `vocabulary_size`, `total_content_tokens`, `mean_coverage`, `most_dense`, `least_dense`, `evidenced`, `unevidenced`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report |
| `KeywordCorpusAnalyzer` | class | The engine: `analyze(texts)` — `corpus_keywords(texts).to_dict() == KeywordCorpusAnalyzer().analyze(texts).to_dict()` always |
| `KeywordCorpusReport` / `KeywordDoc` | dataclass | The frozen report and its per-document verdict; `KeywordDoc` is field-identical to `analyze_keywords(t).to_dict()` plus `index` (echoed text dropped); both carry `to_dict()` / `to_json()` |
| CLI `aranorm keywordreport -f FILE [--json]` | command | One document per line; same payload as `corpus_keywords()` plus a `"texts"` echo in JSON — zero drift |

A typical topic-aware pass chains `corpus_keywords()` (extract the corpus vocabulary and shared terms) → `corpus_top_terms[0]` (the dominant term) → `search(texts, dominant)` (rank documents against it), composing with `cluster()` for thematically-scattered corpora, `analyze_keywords()` for one document and the `unevidenced` audit for the keyword-silent stragglers.

Full guide: [corpus_keywords.md](corpus_keywords.md).

---

## One-call corpus complexity

Since 1.61.0. The morphology-side routing surface: `corpus_complexity(texts)` profiles the morphological complexity of every document in one call over the exact default `ComplexityAnalyzer` engine the lexis toolkit has always exposed — zero drift: the per-document verdict is field-identical to `analyze_complexity(t).to_dict()` (plus the `index`). The report carries both layers: per-document `ComplexityDoc` verdicts in input order (`index`, the diacritic-insensitive `avg_word_length`, `max_word_length`, the `fused_ratio` share, the per-length `length_distribution`, the content `word_count`, the `simple` / `moderate` / `complex` label) and the corpus aggregates — the `label_counts` per-label totals in the canonical label order (`simple` → `moderate` → `complex`; always summing to `evidenced`), the `mean_avg_word_length` over all documents (unevidenced contribute 0.0), the `mean_fused_ratio` over the documents with evidence, the `dominant_label` with `dominant_count` (ties resolve to the earlier canonical label), the `most_complex` / `least_complex` triage entry points (earlier-index tie rule, `None` when no document carries complexity evidence), and the honest `evidenced` / `unevidenced` split (a document with no content words — empty, punctuation-only or Latin-only — is *without complexity evidence*, never a confident verdict) plus deterministic `recommendations` (uniform-route vs mixed-route, the complex-lean simplify-first pass starting at `most_complex`, the simple-lean broad-audience go-ahead). Fully deterministic: the same corpus yields byte-identical `to_json()` in every process (regression-locked under three `PYTHONHASHSEED` values).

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

| Symbol | Kind | Contract |
|---|---|---|
| `corpus_complexity(texts)` | function | One call over any iterable of `str` documents. Returns `ComplexityCorpusReport` (`texts_count`, `documents`, `label_counts`, `mean_avg_word_length`, `mean_fused_ratio`, `dominant_label`, `dominant_count`, `most_complex`, `least_complex`, `evidenced`, `unevidenced`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report |
| `ComplexityCorpusAnalyzer` | class | The engine: `analyze(texts)` — `corpus_complexity(texts).to_dict() == ComplexityCorpusAnalyzer().analyze(texts).to_dict()` always |
| `ComplexityCorpusReport` / `ComplexityDoc` | dataclass | The report and its per-document verdict; `ComplexityDoc` is field-identical to `analyze_complexity(t).to_dict()` plus `index`; both carry `to_dict()` / `to_json()` |
| `COMPLEXITY_LABELS` | constant | The canonical label order `("simple", "moderate", "complex")` — the `label_counts` key order, exported from `aranorm.analysis` |
| CLI `aranorm complexityreport -f FILE [--json]` | command | One document per line; same payload as `corpus_complexity()` plus a `"texts"` echo in JSON — zero drift |

A typical preprocessing pass chains `corpus_complexity()` (route documents by their label_counts) → `most_complex` (start the simplify-first pass) → `summarize()` / `normalize()` on the routed bucket, composing with `cluster()` for grouping same-difficulty documents, `analyze_complexity()` for one flagged document and the `unevidenced` audit for the wordless stragglers.

Full guide: [corpus_complexity.md](corpus_complexity.md).

---

## One-call corpus quality

Since 1.62.0. The cleanliness-side routing surface: `corpus_quality(texts)` scores the quality of every document in one call over the exact default `QualityScoreAnalyzer` engine the assessment toolkit has always exposed — zero drift: the per-document verdict is field-identical to `quality(t).to_dict()` (plus the `index`). The report carries both layers: per-document `QualityDoc` verdicts in input order (`index`, the composite `score`, the `excellent` / `good` / `fair` / `poor` band, the eight weighted `components` each with its own `issues`, the aggregated `issues` and `suggestions`, the `analyzed_text_length`) and the corpus aggregates — the `label_counts` per-band totals in the canonical band order (`excellent` → `good` → `fair` → `poor`; always summing to `evidenced`), the `mean_score` over all documents (unevidenced contribute 0.0) with its `score_std` population spread, the per-component `mean_component_scores` over the documents with evidence with the `weakest_component` / `strongest_component` named (earlier-canonical-component tie rule — the weakest component is the corpus' dominant quality weakness and the one pass that pays off first), the `dominant_label` with `dominant_count` (ties resolve to the earlier canonical band), the `best_quality` / `worst_quality` triage entry points (earlier-index tie rule, `None` when no document carries quality evidence), and the honest `evidenced` / `unevidenced` split (a document without a single Arabic letter — empty, whitespace-only, punctuation-only, digit-only or Latin-only — is *without quality evidence*, never a confident verdict: the scorer's composite for such texts is its zero-content default, not a measurement) plus deterministic `recommendations` (uniform-route vs mixed-route, the poor/fair-lean clean-first pass starting at `worst_quality`, a weak component below 50 naming its matching `normalize()` pass, the excellent-lean publication go-ahead). Fully deterministic: the same corpus yields byte-identical `to_json()` in every process (regression-locked under three `PYTHONHASHSEED` values).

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

| Symbol | Kind | Contract |
|---|---|---|
| `corpus_quality(texts)` | function | One call over any iterable of `str` documents. Returns `QualityCorpusReport` (`texts_count`, `documents`, `label_counts`, `mean_score`, `score_std`, `mean_component_scores`, `weakest_component`, `strongest_component`, `dominant_label`, `dominant_count`, `best_quality`, `worst_quality`, `evidenced`, `unevidenced`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report |
| `QualityCorpusAnalyzer` | class | The engine: `analyze(texts)` — `corpus_quality(texts).to_dict() == QualityCorpusAnalyzer().analyze(texts).to_dict()` always |
| `QualityCorpusReport` / `QualityDoc` | dataclass | The report and its per-document verdict; `QualityDoc` is field-identical to `quality(t).to_dict()` plus `index`; both carry `to_dict()` / `to_json()` |
| `QUALITY_LABELS` | constant | The canonical band order `("excellent", "good", "fair", "poor")` — the `label_counts` key order, exported from `aranorm.analysis` |
| `QUALITY_COMPONENTS` | constant | The canonical component order `("spelling", "consistency", "lexical_balance", "readability", "diacritics", "rhetorical_richness", "structural_balance", "rhetorical_depth")` — the `mean_component_scores` key order, exported from `aranorm.analysis` |
| CLI `aranorm qualityreport -f FILE [--json]` | command | One document per line; same payload as `corpus_quality()` plus a `"texts"` echo in JSON — zero drift |

A typical preprocessing pass chains `corpus_quality()` (route documents by their band totals) → `worst_quality` (start the clean-first pass with the document's own `suggestions` as the work list) → `normalize()` / `quality()` on the routed bucket, composing with `cluster()` for grouping same-band documents, `quality()` for one flagged document and the `unevidenced` audit (via `ARABIC_LETTERS`) for the letterless stragglers.

## One-call corpus summarization

Since 1.63.0. The digest-side routing surface: `corpus_summarize(texts)` summarizes every document in one call over the exact default `ArabicTextSummarizer` engine the summarization toolkit has always exposed — zero drift: every carried per-document field is identical to `summarize(t).to_dict()` (plus the `index`, minus the echoed `original_text` — the report is position-addressed). The report carries both layers: per-document `SummaryDoc` verdicts in input order (`index`, the extractive `summary_text`, the kept `summary_sentences` with their TF-IDF `sentence_scores`, `original_sentence_count` / `summary_sentence_count`, the word-based `compression_ratio`, the `top_keywords`) and the corpus aggregates — the honest `evidenced` / `unevidenced` split (a document without a single Arabic letter yields the engine's zero-content defaults — an empty summary or a pass-through with compression 0.0 — never a measurement), the `mean_compression` with its `compression_std` over the documents with evidence, the aggregate `corpus_compression_ratio` (total kept words / total original words — long documents weigh proportionally), the `total_original_sentences` / `total_summary_sentences` counts, the `most_verbose` / `most_succinct` triage entry points (earlier-index tie rule, `None` when no document carries evidence), the `dominant_keywords` ranked by document frequency (a keyword counts once per document; ties resolve to the lexicographically earlier keyword; capped at 10) plus deterministic `recommendations` (unevidenced docs to `summarize()`, all-evidenced single-sentence corpora to sentence-level tools, a sub-0.3 most-verbose document to a trim-or-split pass, a lean corpus to a go-ahead with a `search()` wording inspection, and a dominant keyword carried by 2+ documents to a `search(texts, keyword)` context inspection). Fully deterministic: the same corpus yields byte-identical `to_json()` in every process (regression-locked under three `PYTHONHASHSEED` values).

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

| Symbol | Kind | Contract |
|---|---|---|
| `corpus_summarize(texts)` | function | One call over any iterable of `str` documents. Returns `SummaryCorpusReport` (`texts_count`, `documents`, `evidenced`, `unevidenced`, `mean_compression`, `compression_std`, `corpus_compression_ratio`, `total_original_sentences`, `total_summary_sentences`, `most_verbose`, `most_succinct`, `dominant_keywords`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report |
| `SummaryCorpusAnalyzer` | class | The engine: `analyze(texts)` — `corpus_summarize(texts).to_dict() == SummaryCorpusAnalyzer().analyze(texts).to_dict()` always |
| `SummaryCorpusReport` / `SummaryDoc` | dataclass | The report and its per-document verdict; `SummaryDoc` carries every `summarize(t).to_dict()` field except `original_text` (zero drift) plus `index` |
| `SUMMARY_KEYWORD_LIMIT` / `VERBOSE_DOC_THRESHOLD` / `LEAN_CORPUS_THRESHOLD` | constants | The dominant-keyword cap (10), the most-verbose routing gate (0.3) and the lean-corpus gate (0.7), exported from `aranorm.analysis` |
| CLI `aranorm summaryreport -f FILE [--json]` | command | One document per line (blank lines skipped); same payload as `corpus_summarize()` plus a `"texts"` echo in JSON — zero drift |

A typical digest pass chains `corpus_summarize()` (surface the per-document summaries and the aggregate cut) → `most_verbose` (start the trim with the document the extractor discards most) → `summarize(text, max_sentences=N)` on the capped documents, composing with `search(texts, keyword)` for the dominant-keyword context inspection and the `unevidenced` audit for the letterless stragglers.

Full guide: [corpus_summarize.md](corpus_summarize.md).

---

## One-call corpus spelling

Since 1.64.0. The orthography-side routing surface: `corpus_spelling(texts)` spell-checks every document in one call over the exact default `SpellingAnalyzer` engine the spelling toolkit has always exposed (the conservative, unambiguous rule table of `SpellingProcessor`) — zero drift: every carried per-document field is identical to `analyze_spelling(t).to_dict()` (plus the `index`, minus the echoed `original_text` — the report is position-addressed). The report carries both layers: per-document `SpellingDoc` verdicts in input order (`index`, the `corrected_text`, `total_words`, `spelling_issues_found` / `unique_issues`, the `correct_ratio`, the `corrections` each with its `word` / `replacement` / `count` / `category` / `suggestions`, the `category_distribution` and the `confidence`) and the corpus aggregates — the honest `evidenced` / `unevidenced` split (a document without a single Arabic letter yields the engine's zero-content defaults — zero issues and the flattering `correct_ratio == 1.0` — never a measurement), the corpus-wide `error_rate` (total applied corrections / total Arabic words over the documents with evidence — long documents weigh proportionally), the `mean_correct_ratio` with its `correct_ratio_std` over the documents with evidence, the `total_words` / `total_issues` / `total_unique_rules` / `distinct_corrections` counts, the `dominant_corrections` ranked by corpus-wide occurrence (a pair applied twice in one document counts twice; ties resolve to the lexicographically earlier pair; capped at 10), the aggregated `dominant_categories` (`hamza` | `waw` | `alef` | `typo`, ordered by count then lexicographically), the `most_error_prone` / `cleanest` triage entry points (earlier-index tie rule, `None` when no document carries evidence) plus deterministic `recommendations` (unevidenced docs to `analyze_spelling()`, a sub-0.5 most-error-prone document to a correction pass with its `corrected_text` audit trail, a pair carried 2+ times to a fix-at-the-source inspection, and a clean corpus to a publication-ready go-ahead). Fully deterministic: the same corpus yields byte-identical `to_json()` in every process (regression-locked under three `PYTHONHASHSEED` values).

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

| Symbol | Kind | Contract |
|---|---|---|
| `corpus_spelling(texts)` | function | One call over any iterable of `str` documents. Returns `SpellingCorpusReport` (`texts_count`, `documents`, `evidenced`, `unevidenced`, `total_words`, `total_issues`, `total_unique_rules`, `distinct_corrections`, `error_rate`, `mean_correct_ratio`, `correct_ratio_std`, `dominant_corrections`, `dominant_categories`, `most_error_prone`, `cleanest`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report |
| `SpellingCorpusAnalyzer` | class | The engine: `analyze(texts)` — `corpus_spelling(texts).to_dict() == SpellingCorpusAnalyzer().analyze(texts).to_dict()` always |
| `SpellingCorpusReport` / `SpellingDoc` | dataclass | The report and its per-document verdict; `SpellingDoc` carries every `analyze_spelling(t).to_dict()` field except `original_text` (zero drift) plus `index` |
| `SPELLING_CORRECTION_LIMIT` / `ERROR_PRONE_DOC_THRESHOLD` / `CLEAN_CORPUS_THRESHOLD` | constants | The dominant-corrections cap (10), the most-error-prone routing gate (0.5) and the clean-corpus gate (0.02), exported from `aranorm.analysis` |
| CLI `aranorm spellingreport -f FILE [--json]` | command | One document per line (blank lines skipped); same payload as `corpus_spelling()` plus a `"texts"` echo in JSON — zero drift |

A typical pre-processing pass chains `corpus_spelling()` (surface the per-document verdicts and the corpus error load) → `most_error_prone` (start the correction pass with the document that needs it most, keeping its `corrected_text` as the audit trail) → `dominant_corrections` (fix a systematic misspelling at the source before re-ingesting), composing with `search(texts, query)` to locate every occurrence of the flagged pairs and the `unevidenced` audit for the letterless stragglers.

Full guide: [corpus_spelling.md](corpus_spelling.md).

---

## One-call corpus fillers

Since 1.65.0. The editorial-side routing surface: `corpus_fillers(texts)` scans every document in one call over the exact default `FillerAnalyzer` engine the lexis toolkit has always exposed (the 40+-phrase Arabic padding lexicon matched verbatim with diacritics and alef variants ignored, plus the 5-word defective-repetition window) — zero drift: every carried per-document field is identical to `fillers(t).to_dict()` (plus the `index`; the engine result carries no echoed text, so nothing is dropped — the offset spans stay source-true: `text[span.start:span.end] == span.text`). The report carries both layers: per-document `FillerDoc` verdicts in input order (`index`, the `filler_spans` / `repetition_spans` with their exact offsets, the `filler_count` / `repetition_count`, the `filler_density` / `repetition_density`, the `word_count` and the `clean` / `repetitive` / `filler_heavy` label) and the corpus aggregates — the honest `evidenced` / `unevidenced` split (the gate is engine-native: a document without a single token — empty, whitespace-only or punctuation-only — yields the detector's zero-content defaults and is covered by `unevidenced`, while digit-only and Latin-only documents ARE measured because their tokens genuinely enter the repetition engine), the corpus-wide `noise_rate` (total filler hits + total defective repetitions / total tokens over the documents with evidence — long documents weigh proportionally), the `mean_filler_density` / `mean_repetition_density` with their population spreads over the documents with evidence, the `total_words` / `total_fillers` / `total_repetitions` counts, the `dominant_fillers` / `dominant_repetitions` ranked by corpus-wide occurrence over the engine-normalised form (diacritic variants count together; ties resolve to the lexicographically earlier entry; capped at 10), the aggregated `label_distribution` in canonical severity order (`clean` | `repetitive` | `filler_heavy`, always summing to `evidenced`), the `most_padded` / `cleanest` triage entry points (highest / lowest combined noise density; earlier-index tie rule, `None` when no document carries evidence) plus deterministic `recommendations` (unevidenced docs to `fillers()`, a most-padded document at or above 0.10 to a trim pass with its spans as the audit trail, a phrase carried 2+ times to a fix-at-the-source inspection, a word repeated 2+ times to a rewrite, and a clean corpus to a publication-ready go-ahead). Fully deterministic: the same corpus yields byte-identical `to_json()` in every process (regression-locked under three `PYTHONHASHSEED` values).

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

| Symbol | Kind | Contract |
|---|---|---|
| `corpus_fillers(texts)` | function | One call over any iterable of `str` documents. Returns `FillerCorpusReport` (`texts_count`, `documents`, `evidenced`, `unevidenced`, `total_words`, `total_fillers`, `total_repetitions`, `noise_rate`, `mean_filler_density`, `filler_density_std`, `mean_repetition_density`, `repetition_density_std`, `dominant_fillers`, `dominant_repetitions`, `label_distribution`, `most_padded`, `cleanest`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report |
| `FillerCorpusAnalyzer` | class | The engine: `analyze(texts)` — `corpus_fillers(texts).to_dict() == FillerCorpusAnalyzer().analyze(texts).to_dict()` always |
| `FillerCorpusReport` / `FillerDoc` | dataclass | The report and its per-document verdict; `FillerDoc` carries every `fillers(t).to_dict()` field (zero drift — the engine echoes nothing) plus `index` |
| `FILLER_REPORT_LIMIT` / `PADDED_DOC_THRESHOLD` / `CLEAN_CORPUS_THRESHOLD` / `LABEL_ORDER` | constants | The dominant-entries cap (10), the most-padded routing gate (0.10, the engine's own filler_heavy gate), the clean-corpus gate (0.02, shared with spelling) and the canonical label order, exported from `aranorm.analysis` |
| CLI `aranorm fillersreport -f FILE [--json]` | command | One document per line (blank lines skipped); same payload as `corpus_fillers()` plus a `"texts"` echo in JSON — zero drift |

A typical editorial pass chains `corpus_fillers()` (surface the per-document verdicts and the corpus noise load) → `most_padded` (start the trim pass with the document that needs it most, keeping its spans as the audit trail) → `dominant_fillers` / `dominant_repetitions` (fix a systematic padding phrase or repeated word at the source before re-ingesting), composing with `search(texts, query)` to locate every occurrence of the flagged phrases and the `unevidenced` audit for the tokenless stragglers.

Full guide: [corpus_fillers.md](corpus_fillers.md).

---

## One-call corpus loanwords

Since 1.66.0. The language-desk routing surface: `corpus_loanwords(texts)` scans every document in one call over the exact default `LoanwordAnalyzer` engine the lexis toolkit has always exposed (the curated Arabicised-loan dictionary matched with attached prefixes peeled — the 1.66.0 stripper fix keeps the stem's first consonant after the definite article, so `الكمبيوتر` / `اللابتوب` / `الفيديو` / `الكوبون` / `الفيسبوك` and the assimilated `للتليفون` head now match — plus the Latin-run scanner for code-switching, brand names and URLs) — zero drift: every carried per-document field is identical to `loans(t).to_dict()` (plus the `index` and the two derived `loanword_spans` / `latin_spans` splits; the engine result carries no echoed text, so nothing is dropped — the offset spans stay source-true: `text[span.start:span.end] == span.text`). The report carries both layers: per-document `LoanwordDoc` verdicts in input order (`index`, the span splits with their exact offsets, the `loanword_count` / `latin_count`, the `loanword_ratio` / `latin_ratio` / `foreign_density`, the canonical `samples`, the `word_count` and the `pure_arabic` / `loanwords` / `mixed` label) and the corpus aggregates — the honest `evidenced` / `unevidenced` split (the gate is engine-native: a document without a single token — empty, whitespace-only or punctuation-only — yields the detector's zero-content defaults and is covered by `unevidenced`, while digit-only and Latin-only documents ARE measured because their tokens genuinely enter the detector; a Latin-only document earns a real `latin_ratio == 1.0` reading), the corpus-wide `foreign_load` (total loanword hits + total Latin fragments / total tokens over the documents with evidence — long documents weigh proportionally), the `mean_loanword_ratio` / `mean_latin_ratio` / `mean_foreign_density` with their population spreads over the documents with evidence, the `total_words` / `total_loanwords` / `total_latin` counts, the `dominant_loanwords` ranked by corpus-wide occurrence over the canonical dictionary form (attached prefixes peeled, alef variants unified; ties resolve to the lexicographically earlier form; capped at 10) and the `dominant_latin` over the lowercased surface, the aggregated `label_distribution` in canonical severity order (`pure_arabic` | `loanwords` | `mixed`, always summing to `evidenced`), the `most_foreign` / `purest` triage entry points (highest / lowest foreign density; earlier-index tie rule, `None` when no document carries evidence) plus deterministic `recommendations` (unevidenced docs to `loans()`, a most-foreign document at or above 0.15 to a review pass with its spans as the audit trail, a loanword carried 2+ times to a transliterate-or-replace-at-the-source inspection, a Latin fragment carried 2+ times to a fixed-rendering decision, and a clean corpus to a publication-ready go-ahead). Fully deterministic: the same corpus yields byte-identical `to_json()` in every process (regression-locked under three `PYTHONHASHSEED` values).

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

| Symbol | Kind | Contract |
|---|---|---|
| `corpus_loanwords(texts)` | function | One call over any iterable of `str` documents. Returns `LoanwordCorpusReport` (`texts_count`, `documents`, `evidenced`, `unevidenced`, `total_words`, `total_loanwords`, `total_latin`, `foreign_load`, `mean_loanword_ratio`, `loanword_ratio_std`, `mean_latin_ratio`, `latin_ratio_std`, `mean_foreign_density`, `foreign_density_std`, `dominant_loanwords`, `dominant_latin`, `label_distribution`, `most_foreign`, `purest`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report |
| `LoanwordCorpusAnalyzer` | class | The engine: `analyze(texts)` — `corpus_loanwords(texts).to_dict() == LoanwordCorpusAnalyzer().analyze(texts).to_dict()` always |
| `LoanwordCorpusReport` / `LoanwordDoc` | dataclass | The report and its per-document verdict; `LoanwordDoc` carries every `loans(t).to_dict()` field (zero drift — the engine echoes nothing) plus `index` and the derived span splits |
| `LOANWORD_REPORT_LIMIT` / `FOREIGN_DOC_THRESHOLD` / `CLEAN_CORPUS_THRESHOLD` / `LOANWORD_LABEL_ORDER` | constants | The dominant-entries cap (10), the most-foreign routing gate (0.15, the engine's declared heavy-load value), the clean-corpus gate (0.02, shared with spelling and fillers) and the canonical label order, exported from `aranorm.analysis` |
| CLI `aranorm loansreport -f FILE [--json]` | command | One document per line (blank lines skipped); same payload as `corpus_loanwords()` plus a `"texts"` echo in JSON — zero drift |

A typical language-desk pass chains `corpus_loanwords()` (surface the per-document verdicts and the corpus foreign load) → `most_foreign` (start the review pass with the document that needs it most, keeping its spans as the audit trail) → `dominant_loanwords` / `dominant_latin` (decide a fixed rendering for a systematic borrowing or Latin insertion before re-ingesting), composing with `loans(text)` on the triaged indices for the span-level audit and the `unevidenced` audit for the tokenless stragglers.

Full guide: [corpus_loanwords.md](corpus_loanwords.md).


---

## One-call corpus roots

Since 1.67.0. The language-desk routing surface for derivational texture: `corpus_roots(texts)` profiles the trilateral-root derivation texture of every document in one call over the exact default `RootDensityAnalyzer` engine the lexis toolkit has always exposed (the deterministic pattern-matching root extractor embedded in `aranorm.utils.root_extractor`) — zero drift: every carried per-document field is identical to `roots(t).to_dict()` (`root_count`, `unique_roots`, `hapax_ratio`, `top_root`, `diversity_index`, `label`). The report carries both layers: per-document `RootDoc` verdicts in input order (plus `index` and a `headline()` helper) and the corpus aggregates — the honest `evidenced` / `unevidenced` split (the gate is engine-native and shared: the analyzer returns its zero-content default when fewer than `ROOT_MIN_WORDS == 3` content tokens are examined, so empty, stop-words-only, digit-only and Latin-only documents are covered by `unevidenced`, never a measurement), the corpus-wide distinct-root vocabulary `corpus_unique_roots` over the `total_examined` content tokens, the `mean_unique_roots` / `unique_roots_std`, `mean_hapax_ratio` / `hapax_ratio_std` and `mean_diversity` / `diversity_std` family over the documents with evidence, the `dominant_roots` table (`root` / `occurrences` / `documents`) ranked by corpus-wide occurrence with lexicographic ties (capped at `ROOT_REPORT_LIMIT == 10` — the occurrence stream replays the engine's exact token pipeline through the engine's own helpers, so the table and the per-document verdicts can never disagree), the aggregated `label_distribution` in canonical richness order (`root_rich` | `moderate` | `sparse`, always summing to `evidenced`), the `richest` / `most_repetitive` triage entry points (highest / lowest diversity index; earlier-index tie rule, `None` when no document carries evidence) plus deterministic `recommendations` (unevidenced docs to `roots()`, the richest document named as the literary-breadth entry point, a most-repetitive document below `REPETITIVE_DIVERSITY_THRESHOLD == 0.3` to a boilerplate inspection, a root driving 2+ occurrences to a derivational-family inspection, and a root-rich corpus to a publication-grade go-ahead). Fully deterministic: the same corpus yields byte-identical `to_json()` in every process.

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
report.summary()
# 'Roots: 3 text(s) — 3 with root-derivation evidence + 0 without; 11 distinct roots; mean diversity 0.9283; richest at index 1.'
```

| Symbol | Kind | Contract |
|---|---|---|
| `corpus_roots(texts)` | function | One call over any iterable of `str` documents. Returns `RootCorpusReport` (`texts_count`, `documents`, `evidenced`, `unevidenced`, `total_examined`, `corpus_unique_roots`, `mean_unique_roots`, `unique_roots_std`, `mean_hapax_ratio`, `hapax_ratio_std`, `mean_diversity`, `diversity_std`, `dominant_roots`, `label_distribution`, `richest`, `most_repetitive`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report |
| `RootCorpusAnalyzer` | class | The engine: `analyze(texts)` — `corpus_roots(texts).to_dict() == RootCorpusAnalyzer().analyze(texts).to_dict()` always |
| `RootCorpusReport` / `RootDoc` | dataclass | The report and its per-document verdict; `RootDoc` carries every `roots(t).to_dict()` field (zero drift) plus `index` |
| `ROOT_REPORT_LIMIT` / `ROOT_MIN_WORDS` / `REPETITIVE_DIVERSITY_THRESHOLD` / `ROOT_LABEL_ORDER` | constants | The dominant-entries cap (10), the engine-native evidence gate (3, bound to `RootDensityAnalyzer().minimum_words`), the templated-vocabulary routing gate (0.3, bound to the analyzer's `root_sparse_threshold`) and the canonical label order, exported from `aranorm.analysis` |
| CLI `aranorm rootsreport -f FILE [--json]` | command | One document per line (blank lines skipped); same payload as `corpus_roots()` plus a `"texts"` echo in JSON — zero drift |

A typical editorial pass chains `corpus_roots()` (surface the per-document derivation verdicts and the corpus texture) → `richest` (where the literary breadth lives) → `most_repetitive` (the templated-vocabulary inspection below the 0.3 gate) → `dominant_roots` (decide whether a 2+ occurrence root family is intended emphasis or a phrasing habit), composing with `roots(text)` on the triaged indices for the single-document audit.

Full guide: [corpus_roots.md](corpus_roots.md).

---

## One-call corpus idioms

Since 1.67.0. The register-audit routing surface for fixed expressions: `corpus_idioms(texts)` detects Arabic idioms and fixed expressions in every document in one call over the exact default `IdiomAnalyzer` engine the text-metrics toolkit has always exposed (the curated fixed-expression dictionary with variant-tolerant matching — `ان شاء الله` missing the hamza is an idiom, not a spelling error) — zero drift: every carried per-document field is identical to `idioms(t)` for every measured document (the offset-addressable `IdiomSpan` spans with source-true offsets `text[span.start:span.end] == span.text`, the `idiom_count`, the first-occurrence `unique_idioms` and the `categories` view; the echoed `original_text` is deliberately dropped — the report is position-addressed, not text-addressed, the same doctrine as `LoanwordDoc`). The report carries both layers: per-document `IdiomDoc` verdicts in input order (plus `index` and a `headline()` helper) and the corpus aggregates — the honest `evidenced` / `unevidenced` split (the gate is engine-native: the detector short-circuits blank documents — empty or whitespace-only — so they are covered by `unevidenced`, while every non-blank document IS measured; an `idiom_count` of zero is a real zero reading and punctuation-only documents are measured too), the corpus-wide `total_idioms` over the `docs_with_idioms` documents that carry any, the `mean_idiom_count` / `idiom_count_std` family over the documents with evidence, the `dominant_idioms` ranked by corpus-wide occurrence over the canonical dictionary form (ties resolve to the lexicographically earlier form; capped at `IDIOM_REPORT_LIMIT == 10`), the aggregated `category_distribution` ranked count-descending with lexicographic ties, the `most_idiomatic` / `plainest` triage entry points (highest / lowest idiom count; earlier-index tie rule, `None` when no document carries evidence) plus deterministic `recommendations` (blank corpora to `idioms()`, unevidenced docs to `idioms()`, a document carrying 3+ fixed expressions (`HEAVY_IDIOM_DOC_THRESHOLD`) to a register review with its spans as the audit trail, a canonical form carried 2+ times (`BOILERPLATE_IDIOM_THRESHOLD`) to an editorial-policy decision, a zero-idiom corpus to a formal-register confirmation, and the dominant category named as the register-audit route). Fully deterministic: the same corpus yields byte-identical `to_json()` in every process. The documented spell-check companion: idioms are not spelling errors — `IdiomAnalyzer.is_idiom_covered` is what spell-checking pipelines use to suppress those false positives, so a corpus with heavy idiom coverage and a `corpus_spelling()` pass reads together; the idiom spans name exactly which offsets the spelling pass must skip.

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
report.summary()
# 'Idioms: 3 text(s) — 3 with idiom evidence + 0 without; 4 fixed expression(s) over 2 document(s); most idiomatic at index 0.'
```

| Symbol | Kind | Contract |
|---|---|---|
| `corpus_idioms(texts)` | function | One call over any iterable of `str` documents. Returns `IdiomCorpusReport` (`texts_count`, `documents`, `evidenced`, `unevidenced`, `total_idioms`, `mean_idiom_count`, `idiom_count_std`, `dominant_idioms`, `category_distribution`, `docs_with_idioms`, `most_idiomatic`, `plainest`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report |
| `IdiomCorpusAnalyzer` | class | The engine: `analyze(texts)` — `corpus_idioms(texts).to_dict() == IdiomCorpusAnalyzer().analyze(texts).to_dict()` always |
| `IdiomCorpusReport` / `IdiomDoc` | dataclass | The report and its per-document verdict; `IdiomDoc` carries every `idioms(t)` measurement field (zero drift — the echoed text stays out) plus `index` |
| `IDIOM_REPORT_LIMIT` / `HEAVY_IDIOM_DOC_THRESHOLD` / `BOILERPLATE_IDIOM_THRESHOLD` | constants | The dominant-entries cap (10), the pattern-heavy routing gate (3) and the boilerplate routing gate (2), exported from `aranorm.analysis` |
| CLI `aranorm idiomsreport -f FILE [--json]` | command | One document per line (blank lines skipped); same payload as `corpus_idioms()` plus a `"texts"` echo in JSON — zero drift |

A typical register-audit pass chains `corpus_idioms()` (surface the per-document verdicts and the corpus idiom load) → `most_idiomatic` (start the register review where the informal flavor concentrates) → `dominant_idioms` (decide an editorial policy for a boilerplate canonical form carried 2+ times) → `corpus_spelling()` (run the spelling pass with the idiom spans as the skip list), composing with `idioms(text)` on the triaged indices for the span-level audit.

Full guide: [corpus_idioms.md](corpus_idioms.md).


### One-call corpus dates (since 1.68.0)

Since 1.68.0. The fact-check routing surface for temporal coverage: `corpus_dates(texts)` extracts every calendar date from every document in one call over the exact default `DateAnalyzer` engine the signals toolkit has always exposed (Hijri + Gregorian + numeric detection with tabular conversion) — zero drift: every carried per-document field is identical to `dates(t)` for every measured document (`DateResult` carries no echoed text, so the whole measurement surface transfers — the offset-true `dates` records `text[span.start:span.end] == span.raw` with `raw`/`kind`/`day`/`month`/`year`/`month_name`/`gregorian_iso`/`hijri_iso`/`note`, the per-kind counts, the sorted distinct `calendars`, the `years` vocabulary, the `iso_dates` stream and the `word_count`). The report carries both layers: per-document `DateDoc` verdicts in input order (plus `index`, a `headline()` helper and a `mixed_calendar()` flag) and the corpus aggregates — the honest `evidenced` / `unevidenced` split (the gate is engine-native: the extractor short-circuits blank documents — empty or whitespace-only — so they are covered by `unevidenced`, while every non-blank document IS measured; a `date_count` of zero is a real zero reading and punctuation-only documents are measured too), the corpus-wide `total_dates` over the `docs_with_dates` documents that carry any, the `mean_date_count` / `date_count_std` family over the documents with evidence, the aggregated `calendar_distribution` ranked count-descending with lexicographic ties, the `dominant_years` table (`year` / `occurrences`) ranked by corpus-wide occurrence with ties resolving to the earlier year (capped at `DATE_REPORT_LIMIT == 10`), the corpus temporal window `earliest_year` / `latest_year`, the `most_dated` / `least_dated` triage entry points (highest / lowest date count; earlier-index tie rule, `None` when no document carries evidence) plus deterministic `recommendations` (blank corpora to `dates()`, unevidenced docs to `dates()`, a document carrying 3+ dates (`HEAVY_DATE_DOC_THRESHOLD`) to the fact-check / timeline review, the dominant calendar kind named as the calendar-audit route, a year appearing 3+ times to a temporal-scope policy decision, a date-free corpus to a confirmation note, and mixed Hijri+Gregorian documents to a conversion-alignment audit with the engine's ±1-day tabular note). Fully deterministic: the same corpus yields byte-identical `to_json()` in every process.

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
report.summary()
# 'Dates: 3 text(s) — 3 with date evidence + 0 without; 4 date(s) over 2 document(s); coverage window 1445–2024; most dated at index 0.'
```

| Symbol | Kind | Contract |
|---|---|---|
| `corpus_dates(texts)` | function | One call over any iterable of `str` documents. Returns `DateCorpusReport` (`texts_count`, `documents`, `evidenced`, `unevidenced`, `total_dates`, `docs_with_dates`, `mean_date_count`, `date_count_std`, `calendar_distribution`, `dominant_years`, `earliest_year`, `latest_year`, `most_dated`, `least_dated`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report |
| `DateCorpusAnalyzer` | class | The engine: `analyze(texts)` — `corpus_dates(texts).to_dict() == DateCorpusAnalyzer().analyze(texts).to_dict()` always |
| `DateCorpusReport` / `DateDoc` | dataclass | The report and its per-document verdict; `DateDoc` carries every `dates(t)` measurement field (zero drift — no echoed text exists) plus `index`, `headline()` and `mixed_calendar()` |
| `DATE_REPORT_LIMIT` / `HEAVY_DATE_DOC_THRESHOLD` | constants | The dominant-years cap (10) and the data-heavy routing gate (3), exported from `aranorm.analysis` |
| CLI `aranorm datesreport -f FILE [--json]` | command | One document per line (blank lines skipped); same payload as `corpus_dates()` plus a `"texts"` echo in JSON — zero drift |

A typical fact-check pass chains `corpus_dates()` (surface the per-document date verdicts and the corpus calendar mix) → `most_dated` (start the fact-check where the checkable claims cluster) → `dominant_years` (decide a temporal-scope policy for retrospective coverage) → the mixed-calendar recommendation (verify Hijri/Gregorian alignment against a civil calendar), composing with `dates(text)` on the triaged indices for the record-level audit.

Full guide: [corpus_dates.md](corpus_dates.md).


### One-call corpus figurative (since 1.68.0)

Since 1.68.0. The style-audit routing surface for figurative texture: `corpus_figurative(texts)` detects rhetorical figures in every document in one call over the exact default `FigurateAnalyzer` engine the rhetoric toolkit has always exposed (rule-based simile / tibaq / taraduf / takrir detection) — zero drift: every carried per-document field is identical to `figurate(t)` for every measured document (the offset-true `occurrences` stay source-true; the engine's `traces` configuration echo is deliberately dropped — the report is position-addressed, not text-addressed). The report carries both layers: per-document `FigurativeDoc` verdicts in input order (plus `index`, a `headline()` helper and a `figure_count()` helper) and the corpus aggregates — the honest `evidenced` / `unevidenced` split (the gate is engine-native: the detector returns its zero default for blank documents — empty or whitespace-only — so they are covered by `unevidenced`, while every non-blank document IS measured; a zero `figure_index` is a real zero reading and punctuation-only documents are measured too), the corpus-wide `total_figures` over the `docs_with_figures` documents that carry any, the `mean_figure_index` / `figure_index_std` family over the documents with evidence, the aggregated `figure_distribution` (simile / tibaq / taraduf / takrir) ranked count-descending with lexicographic ties, the `label_distribution` in the canonical richness order (plain → moderate → rich, always summing to `evidenced`), the `most_figurative` / `most_literal` triage entry points (highest / lowest figure index; earlier-index tie rule, `None` when no document carries evidence) plus deterministic `recommendations` (blank corpora to `figurate()`, unevidenced docs to `figurate()`, a document carrying 3+ figures (`HEAVY_FIGURE_DOC_THRESHOLD`) to a style review, the dominant figure family named as the style-audit route, a figure-free corpus to a plain-register confirmation, and rich-labeled documents to a literary-breadth entry point). Fully deterministic: the same corpus yields byte-identical `to_json()` in every process. Idioms are not rhetorical figures — read with `corpus_idioms()` for the fixed-expression layer.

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
report.summary()
# 'Figurative: 2 text(s) — 2 with figure evidence + 0 without; 2 figure(s) over 1 document(s); mean figure index 0.1575; most figurative at index 0.'
```

| Symbol | Kind | Contract |
|---|---|---|
| `corpus_figurative(texts)` | function | One call over any iterable of `str` documents. Returns `FigurativeCorpusReport` (`texts_count`, `documents`, `evidenced`, `unevidenced`, `total_figures`, `docs_with_figures`, `mean_figure_index`, `figure_index_std`, `figure_distribution`, `label_distribution`, `most_figurative`, `most_literal`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report |
| `FigurativeCorpusAnalyzer` | class | The engine: `analyze(texts)` — `corpus_figurative(texts).to_dict() == FigurativeCorpusAnalyzer().analyze(texts).to_dict()` always |
| `FigurativeCorpusReport` / `FigurativeDoc` | dataclass | The report and its per-document verdict; `FigurativeDoc` carries every `figurate(t)` measurement field (zero drift — only the `traces` echo stays out) plus `index`, `headline()` and `figure_count()` |
| `FIGURE_LABEL_ORDER` / `HEAVY_FIGURE_DOC_THRESHOLD` | constants | The canonical richness order (`plain`, `moderate`, `rich`) and the style-heavy routing gate (3), exported from `aranorm.analysis` |
| CLI `aranorm figuratereport -f FILE [--json]` | command | One document per line (blank lines skipped); same payload as `corpus_figurative()` plus a `"texts"` echo in JSON — zero drift |

A typical style-audit pass chains `corpus_figurative()` (surface the per-document figure verdicts and the corpus figure mix) → `most_figurative` (start the style review where the elevated register concentrates) → `figure_distribution` (route the audit to the dominant figure family) → `label_distribution` (decide whether the collection reads literary or literal), composing with `figurate(text)` on the triaged indices for the occurrence-level audit.

Full guide: [corpus_figurative.md](corpus_figurative.md).


### One-call corpus numbers (since 1.69.0)

Since 1.69.0. The data-desk routing surface for quantification: `corpus_numbers(texts)` counts the numeric evidence in every document in one call over the exact default `NumericAnalyzer` engine the signals toolkit has always exposed (Western / Arabic-Indic / written / percentage / currency / time / ordinal detection) — zero drift: every carried per-document field is identical to `numbers(t)` for every measured document (`NumericResult` carries no echoed text, so the whole measurement surface transfers — the offset-true `spans` stay source-true `text[span.start:span.end] == span.text` with ONE span per Western digit run of any length since the 1.69.0 digit-run honesty fix: the old pattern chunked every run longer than three digits every three digits, corrupting offsets, counts and density), the per-category counts, the `digit_system_mix` signal, the per-document `numeric_density` and the `word_count`. `number_count` counts the digit-led expressions plus the written number words — written words are scored by the engine without emitting offset spans, so they appear in `category_distribution` only, never in `dominant_numbers`. The report carries both layers: per-document `NumberDoc` verdicts in input order (plus `index`, a `headline()` helper, a `quantified()` flag and a `mixed_numeral_systems()` flag) and the corpus aggregates — the honest `evidenced` / `unevidenced` split (the gate is engine-native: the extractor yields its zero defaults on blank documents — empty or whitespace-only — so they are covered by `unevidenced`, while every non-blank document IS measured; a `number_count` of zero is a real zero reading — a vague, number-free document — never a default), the corpus-wide `total_numbers` over the `docs_with_numbers` documents that carry any, the `mean_number_count` / `number_count_std` family over the documents with evidence, the length-weighted `corpus_numeric_density` (`total_numbers / total_words`) over the evidenced documents, the aggregated `category_distribution` (western_digits / arabic_indic_digits / written / percentage / currency / time_expression / ordinal) ranked count-descending with lexicographic ties, the `dominant_numbers` table (`text` / `occurrences`) ranked by corpus-wide occurrence with ties resolving to the lexicographically earlier text (capped at `NUMBERS_REPORT_LIMIT == 10`), the `most_quantified` / `least_quantified` triage entry points (highest / lowest number count; earlier-index tie rule, `None` when no document carries evidence) plus deterministic `recommendations` (unevidenced docs to `numbers()`, the most quantified document routed first to the fact-check / data review when it carries 3+ numbers (`HEAVY_NUMBER_DOC_THRESHOLD`), the dominant category named as the numeric-audit route, mixed Western/Arabic-Indic documents to a numeral-system normalization pass, and a number-poor corpus at or below `CLEAN_CORPUS_THRESHOLD == 0.02` density to an evidence-trail audit note). Fully deterministic: the same corpus yields byte-identical `to_json()` in every process.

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

| Symbol | Kind | Contract |
|---|---|---|
| `corpus_numbers(texts)` | function | One call over any iterable of `str` documents. Returns `NumbersCorpusReport` (`texts_count`, `documents`, `evidenced`, `unevidenced`, `total_numbers`, `docs_with_numbers`, `mean_number_count`, `number_count_std`, `total_words`, `corpus_numeric_density`, `category_distribution`, `dominant_numbers`, `most_quantified`, `least_quantified`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report |
| `NumbersCorpusAnalyzer` | class | The engine: `analyze(texts)` — `corpus_numbers(texts).to_dict() == NumbersCorpusAnalyzer().analyze(texts).to_dict()` always |
| `NumbersCorpusReport` / `NumberDoc` | dataclass | The report and its per-document verdict; `NumberDoc` carries every `numbers(t)` measurement field (zero drift — no echoed text exists) plus `index`, `headline()`, `quantified()` and `mixed_numeral_systems()` |
| `NUMBERS_REPORT_LIMIT` / `HEAVY_NUMBER_DOC_THRESHOLD` | constants | The dominant-expressions cap (10) and the data-heavy routing gate (3), exported from `aranorm.analysis` |
| CLI `aranorm numbersreport -f FILE [--json]` | command | One document per line (blank lines skipped); same payload as `corpus_numbers()` plus a `"texts"` echo in JSON — zero drift |

A typical data-desk pass chains `corpus_numbers()` (surface the per-document verdicts and the corpus quantification load) → `most_quantified` (start the fact-check where the checkable figures cluster) → `dominant_numbers` (decide an editorial policy for a fixed figure carried 2+ times) → `category_distribution` (route the audit to the dominant numeral category), composing with `numbers(text)` on the triaged indices for the span-level audit.


Full guide: [corpus_numbers.md](corpus_numbers.md).


### One-call corpus attached pronouns (since 1.70.0)

Since 1.70.0. The style-desk routing surface for clitic texture: `corpus_pronouns(texts)` mines the attached-pronoun evidence in every document in one call over the exact clitic engine the signals toolkit has always exposed (`analyze_pronouns` — offset-true mentions, per-word decompositions, role statistics, density labels) — zero drift: every carried per-document field is identical to `pronouns(t)` for every measured document (the offset-true mentions stay source-true `text[mention.start:mention.end] == mention.text`; the echoed `text` and the full per-token decomposition table stay on the single-text surface — the report is position-addressed). The report carries both layers: per-document `PronounDoc` verdicts in input order (plus `index`, a `headline()` helper, a `carries_pronouns()` flag and a `pronoun_rich()` flag on the engine's own label) and the corpus aggregates — the honest `evidenced` / `unevidenced` split (the gate is engine-native: the engine yields its zero defaults on blank documents — empty or whitespace-only — so they are covered by `unevidenced`, while every non-blank document IS measured; a `pronoun_count` of zero is a real zero reading — a pronoun-free document — never a default), the corpus-wide `total_pronouns` over the `docs_with_pronouns` documents that carry any, the `mean_pronoun_ratio` / `pronoun_ratio_std` family over the documents with evidence, the length-weighted `corpus_pronoun_density` (`total_pronouns / total_words`) over the evidenced documents, the aggregated `role_distribution` (the engine's grammatical role vocabulary) ranked count-descending with lexicographic ties, the `dominant_pronouns` table (`pronoun` / `occurrences`) of distinct attached forms ranked by corpus-wide occurrence with ties resolving to the lexicographically earlier form (capped at `PRONOUNS_REPORT_LIMIT == 10`), the `most_pronoun_rich` / `least_pronoun_rich` triage entry points (highest / lowest pronoun count; earlier-index tie rule, `None` when no document carries evidence), the `pronoun_rich_docs` count on the engine's own density label (ratio >= 0.15) plus deterministic `recommendations` (unevidenced docs to `pronouns()`, the most pronoun-rich document routed first to the audience / narrative-voice review when it carries 3+ attached pronouns (`PRONOUN_RICH_DOC_THRESHOLD`), the dominant role named as the voice / point-of-view audit route, a recurring attached form carried 2+ times to an editorial-policy decision, a pronoun-free corpus to a pronoun-free confirmation, a pronoun-sparse corpus (mean ratio < 0.05) to a register audit note, and 2+ pronoun-rich documents to an audience-fit check). Fully deterministic: the same corpus yields byte-identical `to_json()` in every process.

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

| Symbol | Kind | Contract |
|---|---|---|
| `corpus_pronouns(texts)` | function | One call over any iterable of `str` documents. Returns `PronounsCorpusReport` (`texts_count`, `documents`, `evidenced`, `unevidenced`, `total_pronouns`, `docs_with_pronouns`, `mean_pronoun_ratio`, `pronoun_ratio_std`, `total_words`, `corpus_pronoun_density`, `role_distribution`, `dominant_pronouns`, `most_pronoun_rich`, `least_pronoun_rich`, `pronoun_rich_docs`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report |
| `PronounsCorpusAnalyzer` | class | The engine: `analyze(texts)` — `corpus_pronouns(texts).to_dict() == PronounsCorpusAnalyzer().analyze(texts).to_dict()` always |
| `PronounsCorpusReport` / `PronounDoc` | dataclass | The report and its per-document verdict; `PronounDoc` carries every `pronouns(t)` measurement field (zero drift — the offset-true `mentions`, `pronoun_count`, `token_count`, `pronoun_ratio`, the engine `label` and `by_role`) plus `headline()`, `carries_pronouns()` and `pronoun_rich()`; the report carries `to_dict()` / `to_json()` / `summary()` |
| `PRONOUNS_REPORT_LIMIT` / `PRONOUN_RICH_DOC_THRESHOLD` | constants | The dominant-forms cap (10) and the pronoun-heavy routing gate (3), exported from `aranorm` (since 1.70.0) |
| CLI `aranorm pronounsreport -f FILE [--json]` | command | One document per line (blank lines skipped); same payload as `corpus_pronouns()` plus a `"texts"` echo in JSON — zero drift |

A typical style-desk pass chains `corpus_pronouns()` (surface the per-document verdicts and the corpus voice mix) → `most_pronoun_rich` (start the audience / narrative-voice review where the clitic texture concentrates) → `dominant_pronouns` (decide an editorial policy for a recurring voice marker carried 2+ times) → `role_distribution` (route the voice audit to the dominant grammatical role), composing with `pronouns(text)` on the triaged indices for the mention-level audit.

Full guide: [corpus_pronouns.md](corpus_pronouns.md).

---

### One-call corpus rhythm

Since 1.71.0. The cadence-desk routing surface for rhythmic texture: `corpus_rhythm(texts)` aggregates the rhythm evidence in every document in one call over the exact rhythm engine the rhetoric toolkit has always exposed (`analyze_rhythm` — saj pair detection over clause-final stems, parallel sentence-length balance, content-word repetition density, poetic-line ratio, the blended `rhythm_index` and the `rhythmic`/`semi_rhythmic`/`flat` labels) — zero drift: every carried per-document field is identical to `rhythm(t)` for every measured document (the per-document `rhythm_index`, `label`, `saj_signals`, `parallel_balance`, `repetition_density`, `poetic_line_ratio`, `sentence_count` and `word_count` transfer, plus the compact `saj_stems` rhyme evidence mirroring the engine's own `shared_stem` values; the offset-true saj-pair table stays on the single-text surface — the report is position-addressed). The report carries both layers: per-document `RhythmDoc` verdicts in input order (plus `index`, a `headline()` helper, a `carries_saj()` flag and an `is_rhythmic()` flag on the engine's own label) and the corpus aggregates — the honest `evidenced` / `unevidenced` split (the gate is engine-native: the engine yields its zero defaults on blank documents — empty or whitespace-only — so they are covered by `unevidenced`, while every non-blank document IS measured; a `rhythm_index` of 0.0 is a real zero reading — a flat document — never a default, and punctuation-only documents are measured too), the corpus-wide `total_saj_signals` over the `docs_with_saj` documents that carry any, the `mean_rhythm_index` / `rhythm_index_std` family over the documents with evidence, the aggregated `label_distribution` (the engine's `rhythmic` / `semi_rhythmic` / `flat` vocabulary) ranked count-descending with lexicographic ties, the `dominant_saj_stems` table (`stem` / `occurrences`) of distinct rhymes ranked by corpus-wide occurrence with ties resolving to the lexicographically earlier stem (capped at `RHYTHM_REPORT_LIMIT == 10`), the `most_rhythmic` / `least_rhythmic` triage entry points (highest / lowest rhythm index; earlier-index tie rule, `None` when no document carries evidence), the `rhythmic_docs` count on the engine's own label gate (`rhythm_index >= RHYTHM_ROUTING_INDEX == 0.35`) plus deterministic `recommendations` (unevidenced docs to `rhythm()`, the most rhythmic document routed first to the cadence / delivery review when it reads `"rhythmic"` on the engine's own gate, a saj rhyme carried 2+ times to an editorial-policy decision, a saj-free corpus to a saj-free confirmation, and 2+ rhythmic documents to a delivery / performance-fit check). Fully deterministic: the same corpus yields byte-identical `to_json()` in every process.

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

| Member | Kind | Contract |
|---|---|---|
| `corpus_rhythm(texts)` | function | One call over any iterable of `str` documents. Returns `RhythmCorpusReport` (`texts_count`, `documents`, `evidenced`, `unevidenced`, `total_saj_signals`, `docs_with_saj`, `mean_rhythm_index`, `rhythm_index_std`, `label_distribution`, `dominant_saj_stems`, `most_rhythmic`, `least_rhythmic`, `rhythmic_docs`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report |
| `RhythmCorpusAnalyzer` | class | The engine: `analyze(texts)` — `corpus_rhythm(texts).to_dict() == RhythmCorpusAnalyzer().analyze(texts).to_dict()` always |
| `RhythmCorpusReport` / `RhythmDoc` | dataclass | The report and its per-document verdict; `RhythmDoc` carries every `rhythm(t)` measurement field (zero drift — `rhythm_index`, `label`, `saj_signals`, the compact `saj_stems`, `parallel_balance`, `repetition_density`, `poetic_line_ratio`, `sentence_count`, `word_count`) plus `headline()`, `carries_saj()` and `is_rhythmic()`; the report carries `to_dict()` / `to_json()` / `summary()` |
| `RHYTHM_REPORT_LIMIT` / `RHYTHM_ROUTING_INDEX` | constants | The dominant-rhymes cap (10) and the engine's rhythmic routing gate (0.35), exported from `aranorm` (since 1.71.0) |
| CLI `aranorm rhythmreport -f FILE [--json]` | command | One document per line (blank lines skipped); same payload as `corpus_rhythm()` plus a `"texts"` echo in JSON — zero drift |

A typical cadence-desk pass chains `corpus_rhythm()` (surface the per-document verdicts and the corpus label mix) → `most_rhythmic` (start the cadence / delivery review where the rhythmic texture concentrates) → `dominant_saj_stems` (decide an editorial policy for a recurring rhyme carried 2+ times) → `rhythmic_docs` (route the delivery audit to the rhythmic documents), composing with `rhythm(text)` on the triaged indices for the saj-pair audit with offsets.

Full guide: [corpus_rhythm.md](corpus_rhythm.md).

---

### One-call corpus quotations

Since 1.72.0. The dialogue/sourcing-desk routing surface for quotation texture: `corpus_quotations(texts)` aggregates the quotation evidence in every document in one call over the exact quotation engine the discourse toolkit has always exposed (`analyze_quotations` — full quotation-convention coverage: standard `"..."` and smart `\u201c...\u201d` double quotes, angle `\u00ab...\u00bb` guillemets, single `'...'` / `'...'` quotes, the offset-true `QuotationSpan` table, the `quotation_ratio` share of quoted content words, the unclosed-mark `partial_count` and the `quoted`/`partially_quoted`/`plain` labels) — zero drift: every carried per-document field is identical to `quotation(t)` for every measured document (the per-document `quotation_ratio`, `label`, `quotation_types`, `partial_count` and `word_count` transfer, plus the compact `span_texts` evidence list carrying the quoted environment texts verbatim and the `quoted_words` count behind the ratio; the offset-true span table stays on the single-text surface — the report is position-addressed). The report carries both layers: per-document `QuotationDoc` verdicts in input order (plus `index`, a `headline()` helper capped at 48 characters with an ASCII ellipsis, `carries_quotes()` / `carries_partial()` flags and an `is_reportage()` flag on the engine's own label) and the corpus aggregates — the honest `evidenced` / `unevidenced` split (the gate is engine-native: the engine yields its zero defaults on blank documents — empty or whitespace-only — so they are covered by `unevidenced`, while every non-blank document IS measured; a `quotation_ratio` of 0.0 is a real zero reading — plain prose — never a default, and punctuation-only documents are measured too), the corpus-wide `total_spans` over the `docs_with_quotes` documents that carry any, the honest `total_partial_count` / `docs_with_partial` unclosed-mark audit, the `total_quoted_words` sum, the `mean_quotation_ratio` / `quotation_ratio_std` family over the documents with evidence, the aggregated `label_distribution` (the engine's `quoted` / `partially_quoted` / `plain` vocabulary) ranked count-descending with lexicographic ties, the `dominant_conventions` table (`convention` / `occurrences`) ranked by corpus-wide occurrence with ties resolving to the lexicographically earlier convention (capped at `QUOTATION_REPORT_LIMIT == 10`), the `dominant_quotes` recycled-citation table (`quote` / `occurrences` / `documents`) of distinct quoted passages ranked by corpus-wide occurrence with the same tie rule and cap, the `most_quoted` / `least_quoted` triage entry points (highest / lowest quotation ratio; earlier-index tie rule, `None` when no document carries evidence), the `quoted_docs` count on the engine's own label gate (`quotation_ratio >= QUOTATION_ROUTING_RATIO == 0.5`) plus deterministic `recommendations` (unevidenced docs to `quotation()`, the most quoted document routed first to the dialogue / sourcing review when it reads `"quoted"` on the engine's own gate, a quoted passage recurring 2+ times to an editorial-policy decision, documents carrying unclosed quotation marks to a repair pass, a quote-free corpus to a quote-free confirmation, and 2+ quote-heavy documents to a reportage / sourcing-fit check). Fully deterministic: the same corpus yields byte-identical `to_json()` in every process.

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

| Member | Kind | Contract |
|---|---|---|
| `corpus_quotations(texts)` | function | One call over any iterable of `str` documents. Returns `QuotationCorpusReport` (`texts_count`, `documents`, `evidenced`, `unevidenced`, `total_spans`, `docs_with_quotes`, `docs_with_partial`, `total_partial_count`, `total_quoted_words`, `mean_quotation_ratio`, `quotation_ratio_std`, `label_distribution`, `dominant_conventions`, `dominant_quotes`, `most_quoted`, `least_quoted`, `quoted_docs`, `recommendations`, `summary()`). A bare `str` or non-`str` members raise `InvalidTextError`; an empty iterable is a valid zero report |
| `QuotationCorpusAnalyzer` | class | The engine: `analyze(texts)` — `corpus_quotations(texts).to_dict() == QuotationCorpusAnalyzer().analyze(texts).to_dict()` always |
| `QuotationCorpusReport` / `QuotationDoc` | dataclass | The report and its per-document verdict; `QuotationDoc` carries every `quotation(t)` measurement field (zero drift — `quotation_ratio`, `label`, `quotation_types`, the compact `span_texts`, `partial_count`, `word_count`, `quoted_words`) plus `headline()`, `carries_quotes()`, `carries_partial()` and `is_reportage()`; the report carries `to_dict()` / `to_json()` / `summary()` |
| `QUOTATION_REPORT_LIMIT` / `QUOTATION_ROUTING_RATIO` | constants | The dominant-tables cap (10) and the engine's quoted routing gate (0.5), exported from `aranorm` (since 1.72.0) |
| CLI `aranorm quotreport -f FILE [--json]` | command | One document per line (blank lines skipped); same payload as `corpus_quotations()` plus a `"texts"` echo in JSON — zero drift |

A typical dialogue/sourcing-desk pass chains `corpus_quotations()` (surface the per-document verdicts and the corpus label mix) → `most_quoted` (start the dialogue / sourcing review where the quotation texture concentrates) → `dominant_quotes` (decide an editorial policy for a quoted passage recurring 2+ times) → `docs_with_partial` (route the unclosed-mark repair pass) → `quoted_docs` (route the reportage audit to the quote-heavy documents), composing with `quotation(text)` on the triaged indices for the offset-true span audit.

Full guide: [corpus_quotations.md](corpus_quotations.md).


---

## PipelineConfig

Full field reference in the [Configuration guide](configuration.md). API surface:

| Member | Signature |
|---|---|
| `to_dict()` / `to_json()` / `to_yaml()` | Serialization |
| `from_dict(data)` / `from_json(s)` / `from_yaml(s)` / `from_file(path)` | Deserialization (strict — unknown keys raise) |
| `from_preset(preset, **overrides)` | Preset factory |
| `merge(other)` | Field-aware merge → new config |
| `copy_with(**overrides)` | Flat override → new config |
| `validate()` | Raises `ConfigurationError` on conflicts |

Guarantee: any field passed explicitly always wins over preset defaults — `PipelineConfig(preset="social_media", clean_emojis=False)` keeps `clean_emojis=False`. The same holds for `from_preset(..., **overrides)`, `copy_with(...)`, `from_dict()` round-trips, and `dataclasses.replace(...)`.

Enums: `Preset` (`light`/`standard`/`deep`/`social_media`), `DialectTarget` (`none`/`coda`/`msa`).

### `ResourceLimits` (frozen)

`max_text_length=1_000_000`, `max_batch_size=10_000`, `max_workers=64`, `reject_null_bytes=True` — plus `to_dict()` / `from_dict()`.

---

## StopWordsConfig

Frozen dataclass — full semantics in the [Stop Words guide](stopwords.md).

| Field | Type | Default |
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

Classmethods: `for_social_media()`, `for_dialect(*codes)`, `count_only()`.

### `StopWordsRegistry`

`is_stop(word, dialect=None, is_arabizi=False, is_internet=False)` · `get_words(scope, dialects=None)` · `get_by_category(category)` · `get_stats()` · `add_custom(words)` · `get_all_dialects()` — Trie-backed, O(word-length) lookup, LRU-cached.

---

## Batch contracts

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

`on_error: ErrorHandler = Callable[[int, str, Exception], Optional[str]]` — return a fallback string or `None` to skip.

---

## Analysis entry points

Thirty-three one-call shortcuts expose every analyzer family directly from the top-level package (since 1.21.0 — before that only `analyze_batch`, `analyze_quality` and `analyze_spelling` were top-level). Each is the exact same object that `aranorm.analysis` exports, so both import paths are interchangeable:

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

The complete list of top-level one-shot functions: `analyze_anaphora`, `analyze_batch`, `analyze_coherence`, `analyze_complexity`, `analyze_contrast`, `analyze_corpus`, `analyze_dates`, `analyze_diff`, `analyze_emotions`, `analyze_entities`, `analyze_figurative`, `analyze_fillers`, `analyze_idioms`, `analyze_keywords`, `analyze_loanwords`, `analyze_numeric`, `analyze_profile`, `analyze_pronoun`, `analyze_quality`, `analyze_quotations`, `analyze_readability`, `analyze_rhythm`, `analyze_root_density`, `analyze_rquestions`, `analyze_sentiment`, `analyze_similarity`, `analyze_similarity_matrix`, `analyze_spelling`, `analyze_style`, `analyze_summary`, `analyze_topics`, `analyze_word_frequency`, `analyze_wordplay`.

Each one is a thin, tested wrapper around the underlying analyzer class — use the shortcut for ad-hoc analysis, the class when you want to reuse configuration across many calls. The three most-used shortcuts are detailed below; every other function follows the same contract and is documented in [One-shot analysis functions](one-shots.md).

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

Real output of the snippet above:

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

`BatchAnalyzer().analyze(texts: Sequence[str]) -> BatchAnalysisReport` — the class behind `analyze_batch`; stateless, so one instance can serve many calls (e.g. per-request corpus audits in a service).

### `BatchAnalysisReport` (dataclass)

| Field | Type | Meaning |
|---|---|---|
| `texts_count` | `int` | Number of texts analysed |
| `total_tokens` | `int` | Whitespace tokens across the corpus |
| `total_chars` | `int` | Characters across the corpus |
| `avg_quality_score` | `float` | Mean composite quality (0–100) |
| `quality_distribution` | `QualityDistribution` | Bucket counts (see below) |
| `language_distribution` | `Dict[str, int]` | `arabic` / `latin` / `mixed` counts |
| `dialect_distribution` | `Dict[str, int]` | Dialect label counts |
| `avg_readability` | `float` | Mean readability score |
| `spelling_issues_total` | `int` | Sum of spelling issues found |
| `unique_words` | `int` | Distinct tokens |
| `top_issues` | `List[Dict[str, Any]]` | Most frequent issues (desc) |
| `recommendations` | `List[str]` | Actionable corpus advice |
| `corpus_lexical_diversity` | `float` | unique / total tokens |

Methods: `summary() -> str`, `to_dict() -> Dict[str, Any]`, `to_json(indent=None, ensure_ascii=False) -> str`.

### `QualityDistribution` (dataclass)

Four integer buckets: `excellent`, `good`, `fair`, `poor`. For the corpus above: `QualityDistribution(excellent=0, good=3, fair=0, poor=0)`.

### `analyze_quality(text) -> TextQualityScore`

```python
from aranorm import analyze_quality, QualityScoreAnalyzer

score = analyze_quality(
    "تُعدّ القراءة من أهم العادات اليومية المفيدة؛ فهي توسّع المدارك، "
    "وتنمّي الخيال، وتقوّي القدرة على التعبير."
)
score.score                  # 86.44
score.label                  # 'good'
score.analyzed_text_length   # character count analysed
score.issues                 # ['Some quality components scored below 75.']
score.suggestions            # improvement hints
score.to_dict() / score.to_json()

analyzer = QualityScoreAnalyzer()   # reusable instance
same = analyzer.analyze(text)
```

### `TextQualityScore` (dataclass)

| Field | Type | Meaning |
|---|---|---|
| `score` | `float` | Weighted composite 0–100 |
| `label` | `str` | `excellent` / `good` / `fair` / `poor` |
| `components` | `List[ComponentScore]` | Per-dimension breakdown |
| `issues` | `List[str]` | Aggregate issues |
| `suggestions` | `List[str]` | Improvement suggestions |
| `analyzed_text_length` | `int` | Characters analysed |

### `ComponentScore` (dataclass) — quality dimensions and weights

`name: str`, `score: float`, `weight: float`, `issues: List[str]`. Weights sum to 1.0:

| Component | Weight |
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

Real output:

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

analyzer = SpellingAnalyzer(idiom_exclusion=True)   # default: idioms are not counted as typos
```

### `SpellingReport` (dataclass)

| Field | Type | Meaning |
|---|---|---|
| `original_text` | `str` | Input text |
| `corrected_text` | `str` | Best-guess corrected text |
| `total_words` | `int` | Word count of the input |
| `spelling_issues_found` | `int` | Total word-level issues (with repeats) |
| `unique_issues` | `int` | Distinct misspelled words |
| `correct_ratio` | `float` | Correct words / total words (0–1) |
| `corrections` | `List[SpellingCorrection]` | One entry per misspelling |
| `category_distribution` | `Dict[str, int]` | Issue counts per category (`typo`, ...) |
| `confidence` | `float` | Overall confidence in the corrections (0–1) |

`SpellingCorrection` fields: `word`, `replacement`, `count`, `category`, `suggestions` (each a dict with `word`, `confidence`, `source`).

`SpellingAnalyzer(processor=None, idiom_exclusion=True)` — optionally inject a custom `SpellingProcessor`; `idiom_exclusion=True` keeps idiomatic phrases out of the issue list. Full methodology and category catalogue: [Analysis toolkit, section 3](analysis.md#3-quality--correctness).

---

## The `aranorm.analysis` namespace

The `aranorm.analysis` namespace re-exports the complete analysis toolkit —
**114 public names** in `__all__` (148 public names including the 34 submodule aliases): every analyzer class, every result dataclass
and every one-shot `analyze_*` function. One import path covers the whole
family:

```python
from aranorm.analysis import ContrastAnalyzer, analyze_contrast, WordPlayAnalyzer

result = analyze_contrast("العلم نور والجهل ظلام")
result.to_json()      # every result: to_dict() + to_json()
```

Groups below are verified against `aranorm.analysis.__all__` in this release:

- **Core text analysis** (8): `TextAnalyzer`, `TextAnalysisResult`, `WordFrequencyProfiler`, `WordFrequencyResult`, `FrequencyEntry`, `ComplexityAnalyzer`, `ComplexityResult`, `analyze_complexity`
- **Quality & correctness** (10): `QualityScoreAnalyzer`, `TextQualityScore`, `ComponentScore`, `analyze_quality`, `SpellingAnalyzer`, `SpellingReport`, `SpellingCorrection`, `analyze_spelling`, `ArabicReadabilityAnalyzer`, `ReadabilityResult`
- **Sentiment & emotion** (6): `SentimentAnalyzer`, `SentimentResult`, `EmotionAnalyzer`, `EmotionAnalysisResult`, `EmotionCounts`, `analyze_emotions`
- **Content extraction** (14): `KeywordExtractor`, `KeywordResult`, `ArabicTextSummarizer`, `SummaryResult`, `EntityAnalyzer`, `EntityAnalysisResult`, `EntitySpan`, `TopicClassifier`, `TopicClassificationResult`, `TopicScore`, `NumericAnalyzer`, `NumericResult`, `NumericSpan`, `analyze_numeric`
- **Comparison & diff** (8): `TextComparator`, `SimilarityResult`, `TextSimilarityMatrix`, `SimilarityMatrixResult`, `ClosestPair`, `TextDiffReport`, `TextDiffResult`, `DiffToken`
- **Corpus analysis** (6): `CorpusAnalyzer`, `CorpusStopWordsBuilder`, `BatchAnalyzer`, `BatchAnalysisReport`, `QualityDistribution`, `analyze_batch`
- **Linguistic structure** (17): `PronounAnalyzer`, `PronounAnalysisResult`, `CliticSegment`, `IdiomAnalyzer`, `IdiomAnalysisResult`, `IdiomSpan`, `CoherenceAnalyzer`, `CoherenceScore`, `CoherenceBreakdown`, `analyze_coherence`, `AnaphoraAnalyzer`, `AnaphoraResult`, `AnaphoraMention`, `analyze_anaphora`, `RootDensityAnalyzer`, `RootDensityResult`, `analyze_root_density`
- **Style & register** (12): `StyleAnalyzer`, `StyleAnalysisResult`, `StyleSignals`, `analyze_style`, `LoanwordAnalyzer`, `LoanwordResult`, `LoanwordSpan`, `analyze_loanwords`, `QuotationAnalyzer`, `QuotationResult`, `QuotationSpan`, `analyze_quotations`
- **Rhetorical analysis** (25): `RhetoricalQuestionAnalyzer`, `RhetoricalQuestionsResult`, `RhetoricalQuestion`, `analyze_rquestions`, `WordPlayAnalyzer`, `WordplayResult`, `WordplayMention`, `analyze_wordplay`, `ContrastAnalyzer`, `ContrastResult`, `ContrastPair`, `analyze_contrast`, `FillerAnalyzer`, `FillerResult`, `FillerSpan`, `RepetitionSpan`, `analyze_fillers`, `RhythmAnalyzer`, `RhythmResult`, `SajPair`, `analyze_rhythm`, `FigurateAnalyzer`, `FigurativeResult`, `FigureOccurrence`, `analyze_figurative`
- **Unified profiling** (4): `AnalysisProfiler`, `ProfilerResult`, `ProfilerInsight`, `profile_text`

Every analyzer class accepts its tuning thresholds in the constructor and
provides `analyze(text)`, `analyze_batch(texts)`; every result exposes
`to_dict()` and `to_json()`. Methodology, constructor options and executed
examples per analyzer: [Analysis toolkit](analysis.md).

---

## Runtime & specs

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

### `ReloadResult` (frozen dataclass)

Returned by every reload path; inspect it instead of trusting exceptions alone.

| Field | Type | Meaning |
|---|---|---|
| `success` | `bool` | Whether the new config became live |
| `generation` | `int` | Bumped on every successful reload |
| `config_fingerprint` | `Optional[str]` | SHA-256 of the now-active config |
| `error_type` | `Optional[str]` | Exception class name on failure |
| `error_message` | `Optional[str]` | Sanitized failure detail |

### `RuntimeHealth` (frozen dataclass)

| Field | Type | Meaning |
|---|---|---|
| `generation` | `int` | Active snapshot generation |
| `config_fingerprint` | `str` | Fingerprint of the active config |
| `last_reload_error` | `Optional[str]` | Persists after a failed reload |

Convenience: `.ready` (bool) and `.status` (`"ready"` / `"degraded"`) properties — `degraded` means the runtime kept serving the old snapshot after a failed reload.

### `PipelineSpec` (frozen, schema v1)

`from_pipeline(pipeline, metadata=None)` · `from_dict` / `from_json(text, max_bytes=1MiB)` / `read_file(path)` · `to_pipeline()` (fingerprint-verified) · `to_json()` / `write_file(path)` (atomic). See [Public constants](#public-constants) for the schema version and size caps.

### `PipelineSnapshot`

`config`, `stage_order`, `aranorm_version`, `metadata` + `save/load/diff` — via `snapshot_pipeline(config)` from `aranorm.core.snapshot`, or the `aranorm snapshot save|restore` CLI.

---

## Capability manifest

Since 1.22.0 the library can describe itself: one deterministic, JSON-serializable manifest covers every CLI command, all 33 one-shot analyzers, pipeline stages, presets, lemmatization/stemming backends, exception types, and the AI-facing resources. Designed for AI agents and integration discovery.

```python
from aranorm import CapabilitiesManifest, MANIFEST_SCHEMA_VERSION, capabilities

manifest = capabilities()          # -> CapabilitiesManifest (frozen dataclass)
MANIFEST_SCHEMA_VERSION            # '1.0' — manifest format version
manifest.library["version"]        # installed version (reads aranorm.__version__)
manifest.counts["cli_commands"]    # 52
manifest.to_dict()                 # plain dict — json.dumps works as-is

# Determinism: two calls compare equal (no timestamps).
assert capabilities().to_dict() == capabilities().to_dict()
```

| Field | Kind | Content |
|---|---|---|
| `library` | dict | name, version, summary, license, author, email, python_requires, homepage, pypi, documentation |
| `install` | dict | the pip command |
| `counts` | dict | 9 integers computed from the installed package (exports, CLI commands, one-shots, analysis names, stages, presets, backends available, exception types) |
| `cli` | tuple | 52 entries `{name, summary}` — kept in sync with the parser by a drift-prevention test |
| `one_shot_analysis` | tuple | 33 entries `{name, summary}` (first docstring line) |
| `pipeline_stages` | tuple | 6 entries `{name, class, summary}` |
| `presets` | tuple | 4 entries `{name, summary}` |
| `lemmatization` / `stemming` | dict | default backend + per-backend availability flags |
| `exceptions` | tuple | all 15 exception class names |
| `ai` | dict | `llms_txt`, `llms_full_txt`, `ai_assistants_guide`, `faq`, `quick_start_code` |

CLI equivalent: `aranorm capabilities [--json]`. Consumers should tolerate unknown keys — the schema only ever grows.

---

## Explain surface

Since 1.24.0 a normalization run can narrate itself: `explain_normalization()`
replays the real pipeline on real input one processor at a time, and the final
text of the replay is byte-identical to `pipeline.process(text).normalized_text`
for the same configuration — an equality the test suite asserts for every preset.

```python
from aranorm import explain_normalization

result = explain_normalization("مَرْحَبًا  بالعالم", preset="standard")
result.preset              # 'standard'
result.total_step_count    # 15
result.changed_step_count  # 2
result.final_text          # 'مرحبا بالعالم' — equals the pipeline output
result.dialect             # 'MSA'

for step in result.changed_steps():
    print(step.stage, step.name, step.before, '->', step.after)
# cleaner.normalize_whitespace مَرْحَبًا  بالعالم -> مَرْحَبًا بالعالم
# normalizer.normalize_diacritics مَرْحَبًا بالعالم -> مرحبا بالعالم

payload = result.to_dict()            # JSON-safe, adds the two counts
ExplainResult.from_dict(payload) == result  # True — full round trip
```

| Member | Kind | Content |
|---|---|---|
| `explain_normalization(text, *, preset=None, config=None, pipeline=None)` | function | Replay one run; accepts a preset name, a full `PipelineConfig`, or a pre-built pipeline (hooks and resource limits reused). Raises `InvalidTextError` on invalid input |
| `ExplainResult` | dataclass | `input_text`, `preset`, `final_text`, `dialect`, `dialect_confidence`, `steps`, `msa_text`, `coda_text`, `stop_words_summary` + `total_step_count` / `changed_step_count` properties, `changed_steps()`, `to_dict()` / `to_json()` / `from_dict()` |
| `ExplainStep` | dataclass | `stage` (`"cleaner"` / `"normalizer"`), `name`, `changed` (exactly `before != after`), `before`, `after`, deterministic `summary` |

Side stages are reported, not merged into the chain: a stop-words config fills
`stop_words_summary`, a `dialect_target` config fills `msa_text` / `coda_text`,
while `final_text` stays the normalizer's output — exactly what
`NormalizationResult` reports. CLI equivalent: `aranorm explain [--json]`.
Full guide: [explain.md](explain.md).

---

## Buckwalter transliteration

Since 1.24.0 AraNorm ships the standard Buckwalter scheme — the de-facto
one-to-one Arabic↔ASCII mapping used by the Quranic Arabic Corpus, LDC
corpora and classical Arabic NLP tooling — as two pure functions over a
bijective 47-character table:

```python
from aranorm import to_buckwalter, from_buckwalter

print(to_buckwalter("السلام عليكم"))
print(from_buckwalter("AlslAm Elykm"))
```

Executed output:

```text
AlslAm Elykm
السلام عليكم
```

| Symbol | Kind | Contract |
|---|---|---|
| `to_buckwalter(text)` | function | Arabic → ASCII. NFKC-normalizes first (presentation-form ligatures decompose), maps the 47 scheme characters, passes everything else through unchanged. Raises `InvalidTextError` on non-string input, returns `""` for empty input |
| `from_buckwalter(text)` | function | ASCII → Arabic. Maps the 47 scheme characters, passes everything else through unchanged. Raises `InvalidTextError` on non-string input |
| `aranorm.transliteration.ARABIC_TO_BUCKWALTER` | dict | The forward table (47 entries); part of the public module surface |
| `aranorm.transliteration.BUCKWALTER_TO_ARABIC` | dict | The exact inverse table |

Round-trip guarantee (locked by tests): for input fully covered by the table,
`from_buckwalter(to_buckwalter(t)) == unicodedata.normalize("NFKC", t)`. The
documented scheme ambiguity — Latin text containing scheme letters (`a`,
`I`, `$`…) decodes to Arabic marks — is inherent to the standard and locked
as behaviour. CLI equivalent: `aranorm buckwalter [--decode] [--json]`.
Full guide: [transliteration.md](transliteration.md).

---

## Metrics & registry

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

Plugin discovery: entry-point group `aranorm.processors` (`aranorm plugins --strict`).

### `Processor` (ABC)

The minimal interface every processor implements. One class attribute plus one method:

```python
from aranorm import Processor, ProcessorContext

class ShoutRemover(Processor):
    name = "shout_remover"                     # registry key + applied_steps entry

    def process(self, text: str, context: ProcessorContext | None = None) -> str:
        cleaned = text.replace("!!", "!")
        if context is not None:
            context.record(self.name)
        return cleaned
```

`Processor._record(context)` is the built-in helper that does the `context.record(self.name)` dance for you.

### `ProcessorContext` (dataclass)

Mutable metadata bag passed through every stage of a pipeline — the sanctioned way for processors to communicate and for callers to observe what ran.

| Member | Signature | Behaviour (verified) |
|---|---|---|
| `record` | `(step: str)` | Append a step name; duplicates from repeated calls are skipped |
| `record_always` | `(step: str)` | Append even if the name is already present |
| `set` | `(key, value)` | Store metadata |
| `get` | `(key, default=None)` | Read metadata with fallback |
| `merge` | `(other: ProcessorContext)` | Append other's steps (deduped) + overwrite metadata keys |
| `enable_trace` | `()` | Start recording `(step, action)` tuples |
| `steps_trace` | `() -> List[Tuple[str, str]]` | Recorded trace, including `"record"` / `"merge"` actions |
| `applied_steps` | `List[str]` | Ordered processor names that have run |
| `metadata` | `Dict[str, Any]` | Free-form inter-processor store |

```python
ctx = ProcessorContext()
ctx.record("alef_normalizer")
ctx.record("alef_normalizer")          # no-op: duplicate
ctx.record_always("alef_normalizer")   # forced duplicate
ctx.set("source", "twitter")
ctx.get("source")                      # 'twitter'
ctx.get("missing", "fallback")         # 'fallback'

other = ProcessorContext(); other.record("hamza_normalizer"); other.set("lang", "ar")
ctx.merge(other)                       # steps ['alef_normalizer', 'alef_normalizer', 'hamza_normalizer']
ctx.enable_trace()
ctx.record("tatweel_remover")
ctx.steps_trace()                      # [('tatweel_remover', 'record')]
```

### `PluginDiscoveryFailure` (frozen dataclass)

One failed third-party plugin during entry-point discovery — surfaces inside `PluginDiscoveryReport.failures` and `ProcessorRegistry.discover_report(...)`. Diagnostics are sanitized: only the exception *type* and message are kept, never stack traces or paths.

| Field | Type | Meaning |
|---|---|---|
| `name` | `str` | Plugin / entry-point name |
| `group` | `str` | Entry-point group (e.g. `aranorm.processors`) |
| `error_type` | `str` | Exception class name |
| `message` | `str` | Short failure message |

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
restored == failure        # True — frozen dataclass equality
```

`from_dict` is strict: it raises `ValueError` on unknown fields, missing fields, or non-string values — use it to validate untrusted JSON (e.g. plugin failure logs) before persisting.

---

## Public constants

Six module-level constants pin the on-disk formats and safety caps. They are part of the public contract — safe to import and compare against.

| Constant | Value | Guards |
|---|---|---|
| `CHECKPOINT_SCHEMA_VERSION` | `1` | `StreamCheckpoint` file schema |
| `PIPELINE_SPEC_SCHEMA_VERSION` | `1` | `PipelineSpec` JSON schema |
| `DEFAULT_CHECKPOINT_MAX_BYTES` | `1048576` (1 MiB) | Max checkpoint file size accepted on resume |
| `DEFAULT_FINGERPRINT_CHUNK_BYTES` | `1048576` (1 MiB) | `fingerprint_file` streaming chunk size |
| `DEFAULT_MAX_SPEC_BYTES` | `1048576` (1 MiB) | Max `PipelineSpec.from_json` / `read_file` payload |
| `DEFAULT_SESSION_LOCK_SUFFIX` | `'.lock'` | Suffix of `StreamingSession` lock files |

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

## Streaming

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

Checkpoint invariants: source SHA-256 + pipeline fingerprint + output path must all match, else `CheckpointError`. Source mutated mid-run → `StreamingSourceChangedError`. Another process holds the lock → `StreamingSessionConflictError`. See the [Streaming guide](streaming.md).

---

## Utils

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

Highlights:

```python
NormalizationCache(pipeline, maxsize=4096)     # .process (single-flight), .stats(), .invalidate()
compute_stats(text, top_n=10) -> TextStats     # 18 metrics incl. readability_score
ArabicStemmer(strip_prefixes=True, strip_suffixes=True).stem("والكتب")  # → كتب
BatchExporter(results).to_csv/to_json/to_jsonl/to_dataframe
```

---

## Lemmatization & stemming

The morphological reduction layer — full guide with every backend in
[Lemmatization & Stemming](lemmatization-stemming.md); this section is the
signature-level reference. All outputs executed against the release.

`aranorm.lemmatization` — lemmatizers (`builtin`, `alma`/`sinatools`, `camel`, `farasa`):

```python
from aranorm import (
    AraNormLemmatizer,        # built-in light lemmatizer, zero dependencies
    SinaToolsLemmatizer,      # Alma (Qabas lexicon) via SinaTools — aranorm[sinatools]
    AlmaLemmatizer,           # alias of SinaToolsLemmatizer
    CamelToolsLemmatizer,     # CAMeL Tools MLE disambiguator — aranorm[camel]
    FarasaLemmatizer,         # QCRI Farasa via farasapy — aranorm[farasa]
    LemmaResult,              # frozen dataclass: word, lemma, backend, pos, root
    get_lemmatizer,           # get_lemmatizer(backend) -> BaseLemmatizer
    available_lemmatizers,    # {backend: installed}
    lemmatize,                # lemmatize(word_or_text, backend="builtin") -> str
    lemmatize_words,          # lemmatize_words(words, backend="builtin") -> List[str]
)

AraNormLemmatizer().lemmatize("يكتبون")        # 'كتب'      (executed)
AraNormLemmatizer().lemmatize("المدارس")        # 'مدرسة'     (executed)
lemmatize("يقول")                               # 'قال'      (executed)
lemmatize_words(["المدارس", "يكتبون"])           # ['مدرسة', 'كتب']  (executed)
SinaToolsLemmatizer(task="full", flag="1")     # task: lemmatization | pos | root | full
CamelToolsLemmatizer().lemmatize_words(["سوف", "نقرأ", "الكتب"])
FarasaLemmatizer(binary_path="/path/to/FarasaLemmaJar.jar", interactive=False)
lemmatize_detailed("يقول").to_dict()
# {'word': 'يقول', 'lemma': 'قال', 'backend': 'builtin', 'pos': None, 'root': None}
```

Lemmatizer classes share the `BaseLemmatizer` interface: `lemmatize(word)`,
`lemmatize_words(words)`, `lemmatize_text(text)`, `lemmatize_detailed(word)`
and `is_available()`.

`aranorm.stemming` — stemmers (`builtin`, `tashaphyne`, `arlstem`, `arlstem2`, `farasa`):

```python
from aranorm import (
    AraNormLightStemmer,      # wraps aranorm.utils.stemmer.ArabicStemmer
    TashaphyneStemmer,        # Taha Zerrouki's light stemmer — aranorm[tashaphyne]
    ARLStemStemmer,           # NLTK ARLSTem — aranorm[arlstem]
    ARLStem2Stemmer,          # NLTK ARLSTem2 (adds prefix/infix rules) — aranorm[arlstem]
    FarasaStemmer,            # QCRI Farasa via farasapy — aranorm[farasa]
    StemResult,              # frozen dataclass: word, stem, backend, root, prefix, suffix
    get_stemmer,              # get_stemmer(backend) -> BaseStemmer
    available_stemmers,       # {backend: installed}
    stem_word,                # stem_word(word, backend="builtin") -> str
    stem_words,              # stem_words(words, backend="builtin") -> List[str]
    stem_text,               # stem_text(text, backend="builtin") -> str
)

AraNormLightStemmer().stem("المدارس")           # 'مدارس'    (executed)
stem_word("المدارس")                            # 'مدارس'    (executed)
stem_words(["المدارس", "يكتبون", "الدروس"])      # ['مدارس', 'يكتب', 'دروس']  (executed)
stem_text("يكتبون الدروس بانتظام")               # 'يكتب دروس انتظام'  (executed)
TashaphyneStemmer().stem("يكتبون")              # 'كتب'     (executed, Tashaphyne 0.3.6)
ARLStemStemmer().stem("يكتبون")                 # 'يكتب'    (executed, NLTK)
stem_detailed("يكتبون", backend="tashaphyne").to_dict()
# {'word': 'يكتبون', 'stem': 'كتب', 'backend': 'tashaphyne', 'root': 'كتب',
#  'prefix': 'ي', 'suffix': 'ون'}
```

Stemmer classes share the `BaseStemmer` interface: `stem(word)`,
`stem_words(words)`, `stem_text(text)`, `stem_detailed(word)` and
`is_available()`. Both registries raise `ValueError` on an unknown backend
and `ImportError` with the exact `pip install aranorm[extra]` hint when the
backend's dependency is missing (fail fast at construction).

CLI: `aranorm lemmatize [--backend] [--json] [--list-backends]` and
`aranorm stem [--backend] [--detail] [--json] [--list-backends]`.

---

## Exceptions

All inherit from `AraNormError` (see the [hierarchy diagram](architecture.md#exception-hierarchy)):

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

## Models

Optional — require `[ml]` / `[camel]` extras (see the [Integrations guide](integrations.md)):

```python
from aranorm.models import CODAModel, MSAModel, DialectIDModel

coda = CODAModel("CAMeL-Lab/arabart")   # any HF Seq2Seq; downloads on first use
coda.normalize("شلونك اليوم") -> str

msa = MSAModel("Helsinki-NLP/opus-mt-ar-ar")
msa.normalize_batch([...]) -> List[str]

did = DialectIDModel(supported_dialects=["EGY", "GLF"])   # needs aranorm[camel]
did.predict("إزيك عامل إيه") -> ("EGY", 0.9)
```
