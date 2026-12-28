"""AraNorm: a composable Arabic text normalization stack.

One-call normalization quick start (since 1.25.0)::

    from aranorm import normalize, normalize_detailed

    normalize("أهـــلاً شلونك حبيبي؟")   # → "اهلا شلونك حبيبي?"
    normalize_detailed("أهـــلاً")     # full NormalizationResult object

One-call comparison quick start (since 1.26.0)::

    from aranorm import similarity, compare_texts, most_similar, deduplicate

    similarity("أنا سعيد اليوم", "أنا فرحان اليوم")          # → 0.1
    result = compare_texts("أنا سعيد اليوم", "أنا فرحان اليوم")
    print(result.verdict)                                    # → different
    matches = most_similar("الطقس جميل اليوم", candidates)
    clean = deduplicate(corpus_lines, threshold=0.85)

One-call corpus sentiment quick start (since 1.54.0)::

    from aranorm import corpus_sentiment

    report = corpus_sentiment(reviews)        # one call over the whole collection
    report.label_counts                       # {'positive': 3, 'negative': 2, 'neutral': 1}
    report.dominant_label                     # 'positive'
    report.most_negative                      # triage entry point (index)

Pipeline quick start::

    from aranorm import ArabicNormalizationPipeline, PipelineConfig

    pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard"))
    result = pipeline.process("شلونك حبيبي؟")
    print(result.normalized_text, result.dialect)

Stop-words quick start::

    from aranorm import ArabicNormalizationPipeline, PipelineConfig, StopWordsConfig

    config = PipelineConfig(
        preset="standard",
        stop_words_config=StopWordsConfig(mode="remove", scope="universal"),
    )
    pipeline = ArabicNormalizationPipeline(config)
    result = pipeline.process("أنا سعيد جداً اليوم")
    print(result.stop_words_removed)   # → "سعيد جداً"
    print(result.stop_words_found)     # → {"أنا", "اليوم"}

One-shot analysis quick start (one import, every analyzer one call away)::

    import aranorm

    sentiment = aranorm.analyze_sentiment("هذا المنتج رائع جداً")
    print(sentiment.label, sentiment.score)

    keywords = aranorm.analyze_keywords("العلم نور والجهل ظلام")
    print(keywords.keywords)

    diff = aranorm.analyze_diff("ذهب أحمد إلى السوق", "ذهب أحمد إلى المكتبة")
    print(diff.summary)

Normalization explanation quick start (per-processor before/after trace)::

    from aranorm import explain_normalization

    result = explain_normalization("مَرْحَبًا  بالعالم", preset="standard")
    print(result.total_step_count, result.changed_step_count)
    for step in result.changed_steps():
        print(step.stage, step.name, step.before, "->", step.after)
    print(result.final_text)   # identical to pipeline.process(...).normalized_text

One-call dialect identification quick start (since 1.33.0)::

    from aranorm import dialect

    result = dialect("إزاي الحال؟ عايز أروح السوق دلوقتي")
    print(result.dialect_label, result.confidence_score)   # → EGY 0.95
    print(result.is_msa)                                   # → False

Engine classes, result types and the full 163-name toolkit live in
``aranorm.analysis``::

    from aranorm.analysis import TextAnalyzer, KeywordExtractor, SentimentAnalyzer
    from aranorm.utils import compute_stats, word_tokenize, stem, extract_root

    analyzer = TextAnalyzer()
    result = analyzer.analyze("النص العربي الذي تريد تحليله")
    print(result.content_words)

Caching & export::

    from aranorm.utils import NormalizationCache, BatchExporter

    cache = NormalizationCache(pipeline, maxsize=10000)
    result = cache.process("شلونك؟")  # first call computes, subsequent calls are instant

    results = pipeline.process_batch(texts)
    exporter = BatchExporter(results)
    exporter.to_csv("output.csv")
    exporter.to_jsonl("output.jsonl")

Config serialization::

    cfg = PipelineConfig(preset="deep")
    json_str = cfg.to_json()
    cfg2 = PipelineConfig.from_json(json_str)
    assert cfg2.preset == cfg.preset
"""

from aranorm.core import (
    ArabicNormalizationPipeline,
    BatchProcessingPolicy,
    CancellationToken,
    DialectTarget,
    NormalizationResult,
    PipelineBuilder,
    PipelineConfig,
    PipelineHooks,
    ResourceLimits,
    Preset,
    Processor,
    ProcessorContext,
    PluginDiscoveryFailure,
    PluginDiscoveryReport,
    ProcessorFactory,
    ProcessorRegistry,
    ProcessingMetrics,
    ProcessingMetricsSnapshot,
    StopWordsConfig,
    StopWordsRegistry,
    BatchRetryPolicy,
    BatchRetryReport,
    PipelineRuntime,
    ReloadResult,
    RuntimeHealth,
    PipelineSpec,
    PIPELINE_SPEC_SCHEMA_VERSION,
    DEFAULT_MAX_SPEC_BYTES,
    CHECKPOINT_SCHEMA_VERSION,
    DEFAULT_CHECKPOINT_MAX_BYTES,
    DEFAULT_FINGERPRINT_CHUNK_BYTES,
    DEFAULT_SESSION_LOCK_SUFFIX,
    StreamCheckpoint,
    StreamingSession,
    StreamingSessionReport,
    fingerprint_file,
)

# One-shot analysis: all 33 analyze_* functions are promoted to the top-level
# namespace (since 1.21.0) so a single ``import aranorm`` exposes the whole
# analysis surface. These are the exact same objects as ``aranorm.analysis``
# exports; the engine classes and result types remain in ``aranorm.analysis``.
from aranorm.analysis import (
    analyze_anaphora,
    analyze_batch,
    analyze_coherence,
    analyze_complexity,
    analyze_contrast,
    analyze_corpus,
    analyze_dates,
    analyze_diff,
    analyze_emotions,
    analyze_entities,
    analyze_figurative,
    analyze_fillers,
    analyze_idioms,
    analyze_keywords,
    analyze_loanwords,
    analyze_numeric,
    analyze_profile,
    analyze_pronoun,
    analyze_quality,
    analyze_quotations,
    analyze_readability,
    analyze_rhythm,
    analyze_root_density,
    analyze_rquestions,
    analyze_sentiment,
    analyze_similarity,
    analyze_similarity_matrix,
    analyze_spelling,
    analyze_style,
    analyze_summary,
    analyze_topics,
    analyze_word_frequency,
    analyze_wordplay,
)
from aranorm.analysis.spelling_report import (
    SpellingAnalyzer,
    SpellingReport,
)
from aranorm.analysis.quality_score import (
    QualityScoreAnalyzer,
    TextQualityScore,
)
from aranorm.analysis.batch_analysis import (
    BatchAnalyzer,
    BatchAnalysisReport,
    QualityDistribution,
)
from aranorm.lemmatization import (
    LemmaResult,
    AraNormLemmatizer,
    SinaToolsLemmatizer,
    AlmaLemmatizer,
    CamelToolsLemmatizer,
    FarasaLemmatizer,
    get_lemmatizer,
    available_lemmatizers,
    lemmatize,
    lemmatize_words,
)
from aranorm.stemming import (
    StemResult,
    AraNormLightStemmer,
    TashaphyneStemmer,
    ARLStemStemmer,
    ARLStem2Stemmer,
    FarasaStemmer,
    get_stemmer,
    available_stemmers,
    stem_word,
    stem_words,
    stem_text,
)
from aranorm.capabilities import (
    CapabilitiesManifest,
    capabilities,
    MANIFEST_SCHEMA_VERSION,
)
from aranorm.explain import (
    ExplainResult,
    ExplainStep,
    explain_normalization,
)
from aranorm.transliteration import (
    from_buckwalter,
    to_buckwalter,
)
from aranorm.normalize import (
    normalize,
    normalize_detailed,
)
from aranorm.similarity import (
    DeduplicationResult,
    DuplicateRecord,
    SimilarityMatch,
    compare_texts,
    deduplicate,
    most_similar,
    similarity,
)
from aranorm.diagnose import (
    DiagnoseResult,
    Finding,
    diagnose,
)
from aranorm.extract import (
    EXTRACT_KINDS,
    ExtractedEntity,
    ExtractResult,
    extract,
)
from aranorm.redact import (
    REDACT_TOKENS,
    RedactedToken,
    RedactResult,
    redact,
)
from aranorm.tokenization import (
    SentenceResult,
    SentenceSpan,
    TOKEN_KINDS,
    TextToken,
    TokenizationResult,
    sentences,
    tokenize,
)
from aranorm.summarize import (
    SummaryResult,
    summarize,
)
from aranorm.insights import (
    KeywordResult,
    SentimentResult,
    keywords,
    sentiment,
)
from aranorm.dialect_id import (
    ALL_DIALECT_LABELS,
    DialectIdentification,
    dialect,
)
from aranorm.assessment import (
    EmotionAnalysisResult,
    EmotionCounts,
    ReadabilityResult,
    emotions,
    readability,
)
from aranorm.wordplay import (
    WordplayMention,
    WordplayResult,
    wordplay,
)
from aranorm.analysis.entity_analyzer import (
    ENTITY_TYPES,
)
from aranorm.analysis.topic_classifier import (
    ALL_TOPICS,
)
from aranorm.understanding import (
    EntityAnalysisResult,
    EntitySpan,
    TopicClassificationResult,
    TopicScore,
    entities,
    topics,
)
from aranorm.style import (
    StyleAnalysisResult,
    StyleSignals,
    style,
)
from aranorm.rhetoric import (
    FigureOccurrence,
    FigurativeResult,
    RhythmResult,
    SajPair,
    figurate,
    rhythm,
)
from aranorm.lexis import (
    ComplexityResult,
    FillerResult,
    FillerSpan,
    LoanwordResult,
    LoanwordSpan,
    RepetitionSpan,
    RootDensityResult,
    complexity,
    fillers,
    loans,
    roots,
)
from aranorm.discourse import (
    AnaphoraMention,
    AnaphoraResult,
    CoherenceBreakdown,
    CoherenceScore,
    QuotationResult,
    QuotationSpan,
    RhetoricalQuestion,
    RhetoricalQuestionsResult,
    anaphora,
    coherence,
    quotation,
    rquestions,
)
from aranorm.signals import (
    CliticSegment,
    DateResult,
    DateSpan,
    NumericResult,
    NumericSpan,
    PronounAnalysisResult,
    PronounMention,
    PronounTextResult,
    SpellingCorrection,
    dates,
    numbers,
    pronouns,
    spelling,
)
from aranorm.textmetrics import (
    ComponentScore,
    FrequencyEntry,
    IdiomAnalysisResult,
    IdiomSpan,
    ProfilerInsight,
    ProfilerResult,
    WordFrequencyResult,
    idioms,
    profile,
    quality,
    wordfreq,
)
from aranorm.textanalysis import (
    ContrastPair,
    ContrastResult,
    TextAnalysisResult,
    contrast,
    textanalysis,
)
from aranorm.reporting import (
    TextReport,
    report,
)
from aranorm.chunking import (
    TextChunk,
    TextChunker,
    chunk,
    chunk_text,
)
from aranorm.corpus import (
    ClosestPair,
    CorpusAnalysisResult,
    CorpusStopWordsResult,
    DiffToken,
    DocumentDistinctiveness,
    DocumentStats,
    OverlapAnalysisResult,
    SimilarityMatrixResult,
    TextDiffResult,
    corpus,
    corpus_compare,
    corpus_stopwords,
    diff,
    diff_from_normalization,
    matrix,
    overlap,
)
from aranorm.ngrams import (
    CollocationPair,
    CollocationResult,
    ConcordanceLine,
    ConcordanceResult,
    NGramAnalyzer,
    NGramEntry,
    NGramResult,
    collocations,
    concordance,
    ngrams,
)
from aranorm.batch import (
    batch,
)
from aranorm.dedupe import (
    DedupeAnalyzer,
    DedupeCluster,
    DedupeReport,
    DuplicatePair,
    dedupe,
)
from aranorm.search import (
    SearchAnalyzer,
    SearchHit,
    SearchResult,
    search,
)
from aranorm.cluster import (
    ClusterAnalyzer,
    ClusterLink,
    ClusterReport,
    TextCluster,
    cluster,
)
from aranorm.corpus_topics import (
    TopicCorpusAnalyzer,
    TopicCorpusReport,
    TopicDoc,
    corpus_topics,
)
from aranorm.timeline import (
    TimelineAnalyzer,
    TimelineDoc,
    TimelineReport,
    timeline,
)
from aranorm.corpus_sentiment import (
    SentimentCorpusAnalyzer,
    SentimentCorpusReport,
    SentimentDoc,
    corpus_sentiment,
)
from aranorm.corpus_emotions import (
    EmotionCorpusAnalyzer,
    EmotionCorpusReport,
    EmotionDoc,
    corpus_emotions,
)
from aranorm.corpus_entities import (
    EntityCorpusAnalyzer,
    EntityCorpusReport,
    EntityDoc,
    corpus_entities,
)
from aranorm.corpus_readability import (
    ReadabilityCorpusAnalyzer,
    ReadabilityCorpusReport,
    ReadabilityDoc,
    corpus_readability,
)
from aranorm.corpus_dialects import (
    DialectCorpusAnalyzer,
    DialectCorpusReport,
    DialectDoc,
    corpus_dialects,
)
from aranorm.corpus_style import (
    StyleCorpusAnalyzer,
    StyleCorpusReport,
    StyleDoc,
    corpus_style,
)
from aranorm.corpus_keywords import (
    KeywordCorpusAnalyzer,
    KeywordCorpusReport,
    KeywordDoc,
    corpus_keywords,
)
from aranorm.corpus_complexity import (
    ComplexityCorpusAnalyzer,
    ComplexityCorpusReport,
    ComplexityDoc,
    corpus_complexity,
)
from aranorm.corpus_quality import (
    QualityCorpusAnalyzer,
    QualityCorpusReport,
    QualityDoc,
    corpus_quality,
)
from aranorm.corpus_summarize import (
    SummaryCorpusAnalyzer,
    SummaryCorpusReport,
    SummaryDoc,
    corpus_summarize,
)
from aranorm.corpus_spelling import (
    SpellingCorpusAnalyzer,
    SpellingCorpusReport,
    SpellingDoc,
    corpus_spelling,
)
from aranorm.corpus_fillers import (
    FillerCorpusAnalyzer,
    FillerCorpusReport,
    FillerDoc,
    corpus_fillers,
)
from aranorm.corpus_loanwords import (
    LoanwordCorpusAnalyzer,
    LoanwordCorpusReport,
    LoanwordDoc,
    corpus_loanwords,
)
from aranorm.corpus_roots import (
    RootCorpusAnalyzer,
    RootCorpusReport,
    RootDoc,
    corpus_roots,
)
from aranorm.corpus_idioms import (
    IdiomCorpusAnalyzer,
    IdiomCorpusReport,
    IdiomDoc,
    corpus_idioms,
)
from aranorm.corpus_dates import (
    DateCorpusAnalyzer,
    DateCorpusReport,
    DateDoc,
    corpus_dates,
)
from aranorm.corpus_numbers import (
    CLEAN_CORPUS_THRESHOLD,
    HEAVY_NUMBER_DOC_THRESHOLD,
    NUMBERS_REPORT_LIMIT,
    NUMBER_CATEGORY_ORDER,
    NumbersCorpusAnalyzer,
    NumbersCorpusReport,
    NumberDoc,
    corpus_numbers,
)
from aranorm.corpus_pronouns import (
    PRONOUN_RICH_DOC_THRESHOLD,
    PRONOUNS_REPORT_LIMIT,
    PronounsCorpusAnalyzer,
    PronounsCorpusReport,
    PronounDoc,
    corpus_pronouns,
)
from aranorm.corpus_rhythm import (
    RHYTHM_REPORT_LIMIT,
    RHYTHM_ROUTING_INDEX,
    RhythmCorpusAnalyzer,
    RhythmCorpusReport,
    RhythmDoc,
    corpus_rhythm,
)
from aranorm.corpus_quotations import (
    QUOTATION_REPORT_LIMIT,
    QUOTATION_ROUTING_RATIO,
    QuotationCorpusAnalyzer,
    QuotationCorpusReport,
    QuotationDoc,
    corpus_quotations,
)
from aranorm.corpus_figurative import (
    FigurativeCorpusAnalyzer,
    FigurativeCorpusReport,
    FigurativeDoc,
    corpus_figurative,
)
from aranorm.exceptions import (
    AraNormError,
    BatchProcessingError,
    ConfigurationError,
    DataLoadError,
    DialectDetectionError,
    IntegrationUnavailableError,
    InvalidTextError,
    NormalizationError,
    ProcessingCancelledError,
    ProcessingTimeoutError,
    ProcessorNotFoundError,
    CheckpointError,
    StreamingSessionConflictError,
    StreamingSessionError,
    StreamingSourceChangedError,
)

__version__ = "1.72.0"
__author__ = "Abdulaziz Mohammed Alqudimi"
__email__ = "eng7mi@gmail.com"
__license__ = "MIT"

__all__ = [
    # Pipeline
    "ArabicNormalizationPipeline",
    "BatchProcessingPolicy",
    "CancellationToken",
    "NormalizationResult",
    "PipelineBuilder",
    "PipelineConfig",
    "PipelineHooks",
    "ResourceLimits",
    "Preset",
    "DialectTarget",
    # Stop-words
    "StopWordsConfig",
    "StopWordsRegistry",
    # Base abstractions
    "Processor",
    "ProcessorContext",
    "PluginDiscoveryFailure",
    "PluginDiscoveryReport",
    "ProcessorFactory",
    "ProcessorRegistry",
    "ProcessingMetrics",
    "ProcessingMetricsSnapshot",
    "BatchRetryPolicy",
    "BatchRetryReport",
    "PipelineRuntime",
    "ReloadResult",
    "RuntimeHealth",
    "PipelineSpec",
    "PIPELINE_SPEC_SCHEMA_VERSION",
    "DEFAULT_MAX_SPEC_BYTES",
    "CHECKPOINT_SCHEMA_VERSION",
    "DEFAULT_CHECKPOINT_MAX_BYTES",
    "DEFAULT_FINGERPRINT_CHUNK_BYTES",
    "DEFAULT_SESSION_LOCK_SUFFIX",
    "StreamCheckpoint",
    "StreamingSession",
    "StreamingSessionReport",
    "fingerprint_file",
    # Exceptions
    "AraNormError",
    "BatchProcessingError",
    "ConfigurationError",
    "DataLoadError",
    "DialectDetectionError",
    "IntegrationUnavailableError",
    "InvalidTextError",
    "NormalizationError",
    "ProcessingCancelledError",
    "ProcessingTimeoutError",
    "ProcessorNotFoundError",
    "CheckpointError",
    "StreamingSessionConflictError",
    "StreamingSessionError",
    "StreamingSourceChangedError",
    # One-shot analysis (33 analyze_* functions, top-level since 1.21.0)
    "analyze_anaphora",
    "analyze_batch",
    "analyze_coherence",
    "analyze_complexity",
    "analyze_contrast",
    "analyze_corpus",
    "analyze_dates",
    "analyze_diff",
    "analyze_emotions",
    "analyze_entities",
    "analyze_figurative",
    "analyze_fillers",
    "analyze_idioms",
    "analyze_keywords",
    "analyze_loanwords",
    "analyze_numeric",
    "analyze_profile",
    "analyze_pronoun",
    "analyze_quality",
    "analyze_quotations",
    "analyze_readability",
    "analyze_rhythm",
    "analyze_root_density",
    "analyze_rquestions",
    "analyze_sentiment",
    "analyze_similarity",
    "analyze_similarity_matrix",
    "analyze_spelling",
    "analyze_style",
    "analyze_summary",
    "analyze_topics",
    "analyze_word_frequency",
    "analyze_wordplay",
    # Analyzer engine classes & report types behind the top-level shortcuts
    "SpellingAnalyzer",
    "SpellingReport",
    "QualityScoreAnalyzer",
    "TextQualityScore",
    # Lemmatization (builtin / Alma-SinaTools / CAMeL Tools / Farasa)
    "LemmaResult",
    "AraNormLemmatizer",
    "SinaToolsLemmatizer",
    "AlmaLemmatizer",
    "CamelToolsLemmatizer",
    "FarasaLemmatizer",
    "get_lemmatizer",
    "available_lemmatizers",
    "lemmatize",
    "lemmatize_words",
    # Stemming (builtin / Tashaphyne / ARLSTem / ARLSTem2 / Farasa)
    "StemResult",
    "AraNormLightStemmer",
    "TashaphyneStemmer",
    "ARLStemStemmer",
    "ARLStem2Stemmer",
    "FarasaStemmer",
    "get_stemmer",
    "available_stemmers",
    "stem_word",
    "stem_words",
    "stem_text",
    # Capability manifest (since 1.22.0)
    "CapabilitiesManifest",
    "capabilities",
    "MANIFEST_SCHEMA_VERSION",
    "ExplainResult",
    "ExplainStep",
    "explain_normalization",
    # Buckwalter transliteration (since 1.24.0)
    "to_buckwalter",
    "from_buckwalter",
    # One-call normalization (since 1.25.0)
    "normalize",
    "normalize_detailed",
    # One-call comparison (since 1.26.0)
    "similarity",
    "compare_texts",
    "most_similar",
    "deduplicate",
    "SimilarityMatch",
    "DuplicateRecord",
    "DeduplicationResult",
    # One-call diagnosis (since 1.27.0)
    "diagnose",
    "DiagnoseResult",
    "Finding",
    # Extraction (one-call surface, since 1.28.0)
    "extract",
    "ExtractResult",
    "ExtractedEntity",
    "EXTRACT_KINDS",
    # One-call redaction (privacy twin of extract, since 1.29.0)
    "redact",
    "RedactResult",
    "RedactedToken",
    "REDACT_TOKENS",
    # One-call tokenization & segmentation (since 1.30.0)
    "tokenize",
    "sentences",
    "TokenizationResult",
    "SentenceResult",
    "TextToken",
    "SentenceSpan",
    "TOKEN_KINDS",
    # One-call summarization (since 1.31.0)
    "summarize",
    "SummaryResult",
    # One-call insights (since 1.32.0)
    "sentiment",
    "SentimentResult",
    "keywords",
    "KeywordResult",
    # One-call dialect identification (since 1.33.0)
    "dialect",
    "DialectIdentification",
    "ALL_DIALECT_LABELS",
    # One-call assessment (since 1.34.0)
    "readability",
    "ReadabilityResult",
    "emotions",
    "EmotionAnalysisResult",
    "EmotionCounts",
    # One-call wordplay (since 1.35.0)
    "wordplay",
    "WordplayResult",
    "WordplayMention",
    # One-call understanding (since 1.36.0)
    "entities",
    "EntityAnalysisResult",
    "EntitySpan",
    "ENTITY_TYPES",
    "topics",
    "TopicClassificationResult",
    "TopicScore",
    "ALL_TOPICS",
    # One-call style (since 1.37.0)
    "style",
    "StyleAnalysisResult",
    "StyleSignals",
    # One-call rhetoric (since 1.38.0)
    "figurate",
    "FigurativeResult",
    "FigureOccurrence",
    "rhythm",
    "RhythmResult",
    "SajPair",
    # One-call lexical texture (since 1.39.0)
    "loans",
    "LoanwordResult",
    "LoanwordSpan",
    "roots",
    "RootDensityResult",
    "fillers",
    "FillerResult",
    "FillerSpan",
    "RepetitionSpan",
    "complexity",
    "ComplexityResult",
    # One-call discourse (since 1.40.0)
    "anaphora",
    "AnaphoraResult",
    "AnaphoraMention",
    "coherence",
    "CoherenceScore",
    "CoherenceBreakdown",
    "rquestions",
    "RhetoricalQuestionsResult",
    "RhetoricalQuestion",
    "quotation",
    "QuotationResult",
    "QuotationSpan",
    # One-call signals (since 1.41.0)
    "dates",
    "DateResult",
    "DateSpan",
    "numbers",
    "NumericResult",
    "NumericSpan",
    "pronouns",
    "PronounTextResult",
    "PronounMention",
    "PronounAnalysisResult",
    "CliticSegment",
    "spelling",
    "SpellingCorrection",
    # One-call text metrics (since 1.42.0)
    "profile",
    "ProfilerResult",
    "ProfilerInsight",
    "quality",
    "ComponentScore",
    "wordfreq",
    "WordFrequencyResult",
    "FrequencyEntry",
    "idioms",
    "IdiomAnalysisResult",
    "IdiomSpan",
    # One-call text analysis (since 1.43.0)
    "textanalysis",
    "TextAnalysisResult",
    "contrast",
    "ContrastResult",
    "ContrastPair",
    # One-call composite reporting (since 1.44.0)
    "report",
    "TextReport",
    # One-call chunking (since 1.45.0)
    "chunk",
    "chunk_text",
    "TextChunk",
    "TextChunker",
    # One-call corpus toolkit (since 1.46.0)
    "corpus",
    "overlap",
    "corpus_compare",
    "corpus_stopwords",
    "diff",
    "diff_from_normalization",
    "matrix",
    "CorpusAnalysisResult",
    "DocumentStats",
    "DocumentDistinctiveness",
    "OverlapAnalysisResult",
    "CorpusStopWordsResult",
    "TextDiffResult",
    "DiffToken",
    "SimilarityMatrixResult",
    "ClosestPair",
    # One-call n-grams & collocations (since 1.47.0)
    "ngrams",
    "collocations",
    "concordance",
    "NGramResult",
    "NGramEntry",
    "NGramAnalyzer",
    "CollocationResult",
    "CollocationPair",
    "ConcordanceResult",
    "ConcordanceLine",
    # One-call batch analysis (since 1.48.0)
    "batch",
    "BatchAnalysisReport",
    "BatchAnalyzer",
    "QualityDistribution",
    # One-call duplicate detection (since 1.49.0)
    "dedupe",
    "DedupeAnalyzer",
    "DedupeCluster",
    "DedupeReport",
    "DuplicatePair",
    # One-call BM25 corpus search (since 1.50.0)
    "search",
    "SearchAnalyzer",
    "SearchHit",
    "SearchResult",
    # One-call corpus clustering (since 1.51.0)
    "cluster",
    "ClusterAnalyzer",
    "ClusterLink",
    "ClusterReport",
    "TextCluster",
    # One-call corpus topic classification (since 1.52.0)
    "corpus_topics",
    "TopicCorpusAnalyzer",
    "TopicCorpusReport",
    "TopicDoc",
    # One-call corpus temporal timeline (since 1.53.0)
    "timeline",
    "TimelineAnalyzer",
    "TimelineDoc",
    "TimelineReport",
    # One-call corpus sentiment (since 1.54.0)
    "corpus_sentiment",
    "SentimentCorpusAnalyzer",
    "SentimentCorpusReport",
    "SentimentDoc",
    # One-call corpus emotions (since 1.55.0)
    "corpus_emotions",
    "EmotionCorpusAnalyzer",
    "EmotionCorpusReport",
    "EmotionDoc",
    # One-call corpus entities (since 1.56.0)
    "corpus_entities",
    "EntityCorpusAnalyzer",
    "EntityCorpusReport",
    "EntityDoc",
    # One-call corpus readability (since 1.57.0)
    "corpus_readability",
    "ReadabilityCorpusAnalyzer",
    "ReadabilityCorpusReport",
    "ReadabilityDoc",
    # One-call corpus dialect identification (since 1.58.0)
    "corpus_dialects",
    "DialectCorpusAnalyzer",
    "DialectCorpusReport",
    "DialectDoc",
    # One-call corpus style (since 1.59.0)
    "corpus_style",
    "StyleCorpusAnalyzer",
    "StyleCorpusReport",
    "StyleDoc",
    # One-call corpus keywords (since 1.60.0)
    "corpus_keywords",
    "KeywordCorpusAnalyzer",
    "KeywordCorpusReport",
    "KeywordDoc",
    # One-call corpus complexity (since 1.61.0)
    "corpus_complexity",
    "ComplexityCorpusAnalyzer",
    "ComplexityCorpusReport",
    "ComplexityDoc",
    # One-call corpus quality (since 1.62.0)
    "corpus_quality",
    "QualityCorpusAnalyzer",
    "QualityCorpusReport",
    "QualityDoc",
    # One-call corpus summarization (since 1.63.0)
    "corpus_summarize",
    "SummaryCorpusAnalyzer",
    "SummaryCorpusReport",
    "SummaryDoc",
    # One-call corpus spelling (since 1.64.0)
    "corpus_spelling",
    "SpellingCorpusAnalyzer",
    "SpellingCorpusReport",
    "SpellingDoc",
    # One-call corpus fillers & defective repetitions (since 1.65.0)
    "corpus_fillers",
    "FillerCorpusAnalyzer",
    "FillerCorpusReport",
    "FillerDoc",
    # One-call corpus loanwords & Latin fragments (since 1.66.0)
    "corpus_loanwords",
    "LoanwordCorpusAnalyzer",
    "LoanwordCorpusReport",
    "LoanwordDoc",
    # One-call corpus root derivation (since 1.67.0)
    "corpus_roots",
    "RootCorpusAnalyzer",
    "RootCorpusReport",
    "RootDoc",
    # One-call corpus idioms & fixed expressions (since 1.67.0)
    "corpus_idioms",
    "IdiomCorpusAnalyzer",
    "IdiomCorpusReport",
    "IdiomDoc",
    # One-call corpus temporal coverage (since 1.68.0)
    "corpus_dates",
    "DateCorpusAnalyzer",
    "DateCorpusReport",
    "DateDoc",
    # One-call corpus quantification (since 1.69.0)
    "corpus_numbers",
    "CLEAN_CORPUS_THRESHOLD",
    "HEAVY_NUMBER_DOC_THRESHOLD",
    "NUMBERS_REPORT_LIMIT",
    "NUMBER_CATEGORY_ORDER",
    "NumbersCorpusAnalyzer",
    "NumbersCorpusReport",
    "NumberDoc",
    # One-call corpus attached pronouns (since 1.70.0)
    "corpus_pronouns",
    "PRONOUN_RICH_DOC_THRESHOLD",
    "PRONOUNS_REPORT_LIMIT",
    "PronounsCorpusAnalyzer",
    "PronounsCorpusReport",
    "PronounDoc",
    # One-call corpus rhythm (since 1.71.0)
    "corpus_rhythm",
    "RHYTHM_REPORT_LIMIT",
    "RHYTHM_ROUTING_INDEX",
    "RhythmCorpusAnalyzer",
    "RhythmCorpusReport",
    "RhythmDoc",
    # One-call corpus quotations (since 1.72.0)
    "corpus_quotations",
    "QUOTATION_REPORT_LIMIT",
    "QUOTATION_ROUTING_RATIO",
    "QuotationCorpusAnalyzer",
    "QuotationCorpusReport",
    "QuotationDoc",
    # One-call corpus rhetorical figures (since 1.68.0)
    "corpus_figurative",
    "FigurativeCorpusAnalyzer",
    "FigurativeCorpusReport",
    "FigurativeDoc",
    # Version
    "__version__",
]
