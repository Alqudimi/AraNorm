"""AraNorm text analysis utilities built on top of the stop-words system."""

from aranorm.analysis.dialect_corpus import (
    DIALECT_LABELS,
    DialectCorpusAnalyzer,
    DialectCorpusReport,
    DialectDoc,
    analyze_corpus_dialects,
)
from aranorm.analysis.style_corpus import (
    STYLE_LABELS,
    StyleCorpusAnalyzer,
    StyleCorpusReport,
    StyleDoc,
    analyze_corpus_style,
)
from aranorm.analysis.keyword_corpus import (
    KeywordCorpusAnalyzer,
    KeywordCorpusReport,
    KeywordDoc,
    analyze_corpus_keywords,
)
from aranorm.analysis.complexity_corpus import (
    COMPLEXITY_LABELS,
    ComplexityCorpusAnalyzer,
    ComplexityCorpusReport,
    ComplexityDoc,
    analyze_corpus_complexity,
)
from aranorm.analysis.quality_corpus import (
    QUALITY_COMPONENTS,
    QUALITY_LABELS,
    QualityCorpusAnalyzer,
    QualityCorpusReport,
    QualityDoc,
    analyze_corpus_quality,
)
from aranorm.analysis.summary_corpus import (
    LEAN_CORPUS_THRESHOLD,
    SUMMARY_KEYWORD_LIMIT,
    VERBOSE_DOC_THRESHOLD,
    SummaryCorpusAnalyzer,
    SummaryCorpusReport,
    SummaryDoc,
    analyze_corpus_summarize,
)
from aranorm.analysis.spelling_corpus import (
    CLEAN_CORPUS_THRESHOLD,
    ERROR_PRONE_DOC_THRESHOLD,
    SPELLING_CORRECTION_LIMIT,
    SpellingCorpusAnalyzer,
    SpellingCorpusReport,
    SpellingDoc,
    analyze_corpus_spelling,
)
from aranorm.analysis.filler_corpus import (
    FILLER_REPORT_LIMIT,
    LABEL_ORDER,
    PADDED_DOC_THRESHOLD,
    FillerCorpusAnalyzer,
    FillerCorpusReport,
    FillerDoc,
    analyze_corpus_fillers,
)
from aranorm.analysis.loanword_corpus import (
    FOREIGN_DOC_THRESHOLD,
    LOANWORD_LABEL_ORDER,
    LOANWORD_REPORT_LIMIT,
    LoanwordCorpusAnalyzer,
    LoanwordCorpusReport,
    LoanwordDoc,
    analyze_corpus_loanwords,
)
from aranorm.analysis.root_corpus import (
    REPETITIVE_DIVERSITY_THRESHOLD,
    ROOT_LABEL_ORDER,
    ROOT_MIN_WORDS,
    ROOT_REPORT_LIMIT,
    RootCorpusAnalyzer,
    RootCorpusReport,
    RootDoc,
    analyze_corpus_roots,
)
from aranorm.analysis.idiom_corpus import (
    BOILERPLATE_IDIOM_THRESHOLD,
    HEAVY_IDIOM_DOC_THRESHOLD,
    IDIOM_REPORT_LIMIT,
    IdiomCorpusAnalyzer,
    IdiomCorpusReport,
    IdiomDoc,
    analyze_corpus_idioms,
)
from aranorm.analysis.date_corpus import (
    DATE_REPORT_LIMIT,
    HEAVY_DATE_DOC_THRESHOLD,
    DateCorpusAnalyzer,
    DateCorpusReport,
    DateDoc,
    analyze_corpus_dates,
)
from aranorm.analysis.numeric_corpus import (
    HEAVY_NUMBER_DOC_THRESHOLD,
    NUMBERS_REPORT_LIMIT,
    NUMBER_CATEGORY_ORDER,
    NumbersCorpusAnalyzer,
    NumbersCorpusReport,
    NumberDoc,
    analyze_corpus_numbers,
)
from aranorm.analysis.pronoun_corpus import (
    PRONOUN_RICH_DOC_THRESHOLD,
    PRONOUNS_REPORT_LIMIT,
    PronounsCorpusAnalyzer,
    PronounsCorpusReport,
    PronounDoc,
    analyze_corpus_pronouns,
)
from aranorm.analysis.figurative_corpus import (
    FIGURE_LABEL_ORDER,
    HEAVY_FIGURE_DOC_THRESHOLD,
    FigurativeCorpusAnalyzer,
    FigurativeCorpusReport,
    FigurativeDoc,
    analyze_corpus_figurative,
)
from aranorm.analysis.rhythm_corpus import (
    RHYTHM_REPORT_LIMIT,
    RHYTHM_ROUTING_INDEX,
    RhythmCorpusAnalyzer,
    RhythmCorpusReport,
    RhythmDoc,
    analyze_corpus_rhythm,
)
from aranorm.analysis.quotation_corpus import (
    QUOTATION_REPORT_LIMIT,
    QUOTATION_ROUTING_RATIO,
    QuotationCorpusAnalyzer,
    QuotationCorpusReport,
    QuotationDoc,
    analyze_corpus_quotations,
)
from aranorm.analysis.ngram_analyzer import (
    CollocationPair,
    CollocationResult,
    ConcordanceLine,
    ConcordanceResult,
    NGramAnalyzer,
    NGramEntry,
    NGramResult,
    analyze_collocations,
    analyze_concordance,
    analyze_ngrams,
)
from aranorm.analysis.corpus_analyzer import (
    CorpusAnalyzer,
    CorpusAnalysisResult,
    CorpusStopWordsBuilder,
    analyze_corpus,
)
from aranorm.analysis.keyword_extractor import KeywordExtractor, KeywordResult, analyze_keywords
from aranorm.analysis.readability import (
    ArabicReadabilityAnalyzer,
    ReadabilityCorpusAnalyzer,
    ReadabilityCorpusReport,
    ReadabilityDoc,
    ReadabilityResult,
    analyze_corpus_readability,
    analyze_readability,
)
from aranorm.analysis.sentiment_analyzer import SentimentAnalyzer, SentimentResult, analyze_sentiment
from aranorm.analysis.summarizer import ArabicTextSummarizer, SummaryResult, analyze_summary
from aranorm.analysis.text_analyzer import TextAnalyzer, TextAnalysisResult
from aranorm.analysis.similarity_matrix import (
    ClosestPair,
    SimilarityMatrixResult,
    TextSimilarityMatrix,
    analyze_similarity_matrix,
)
from aranorm.analysis.text_comparator import TextComparator, SimilarityResult, analyze_similarity
from aranorm.analysis.text_diff_report import DiffToken, TextDiffReport, TextDiffResult, analyze_diff
from aranorm.analysis.entity_analyzer import (
    EntityAnalyzer,
    EntityAnalysisResult,
    EntitySpan,
    EntityCorpusAnalyzer,
    EntityCorpusReport,
    EntityDoc,
    analyze_entities,
    analyze_corpus_entities,
)
from aranorm.analysis.topic_classifier import (
    TopicClassifier,
    TopicClassificationResult,
    TopicCorpusAnalyzer,
    TopicCorpusReport,
    TopicDoc,
    TopicScore,
    analyze_corpus_topics,
    analyze_topics,
)
from aranorm.analysis.timeline_analyzer import (
    TimelineAnalyzer,
    TimelineDoc,
    TimelineReport,
    analyze_timeline,
)
from aranorm.analysis.sentiment_analyzer import (
    SentimentCorpusAnalyzer,
    SentimentCorpusReport,
    SentimentDoc,
    analyze_corpus_sentiment,
)
from aranorm.analysis.pronoun_analyzer import CliticSegment, PronounAnalyzer, PronounAnalysisResult, analyze_pronoun
from aranorm.analysis.idiom_analyzer import IdiomAnalyzer, IdiomAnalysisResult, IdiomSpan, analyze_idioms
from aranorm.analysis.word_frequency import (
    FrequencyEntry,
    WordFrequencyProfiler,
    WordFrequencyResult,
    analyze_word_frequency,
)
from aranorm.analysis.coherence_score import (
    CoherenceAnalyzer,
    CoherenceBreakdown,
    CoherenceScore,
    analyze_coherence,
)
from aranorm.analysis.style_analyzer import (
    StyleAnalyzer,
    StyleAnalysisResult,
    StyleSignals,
    analyze_style,
)
from aranorm.analysis.emotion_analyzer import (
    EmotionAnalyzer,
    EmotionAnalysisResult,
    EmotionCounts,
    EmotionCorpusAnalyzer,
    EmotionCorpusReport,
    EmotionDoc,
    analyze_emotions,
    analyze_corpus_emotions,
)
from aranorm.analysis.profiler import (
    AnalysisProfiler,
    ProfilerInsight,
    ProfilerResult,
    analyze_profile,
    profile_text,
)
from aranorm.analysis.anaphora_analyzer import (
    AnaphoraAnalyzer,
    AnaphoraMention,
    AnaphoraResult,
    analyze_anaphora,
)
from aranorm.analysis.complexity_analyzer import (
    ComplexityAnalyzer,
    ComplexityResult,
    analyze_complexity,
)
from aranorm.analysis.contrast_analyzer import (
    ContrastAnalyzer,
    ContrastPair,
    ContrastResult,
    analyze_contrast,
)
from aranorm.analysis.figurate_analyzer import (
    FigureOccurrence,
    FigurateAnalyzer,
    FigurativeResult,
    analyze_figurative,
)
from aranorm.analysis.filler_analyzer import (
    FillerAnalyzer,
    FillerResult,
    FillerSpan,
    RepetitionSpan,
    analyze_fillers,
)
from aranorm.analysis.loanword_analyzer import (
    LoanwordAnalyzer,
    LoanwordResult,
    LoanwordSpan,
    analyze_loanwords,
)
from aranorm.analysis.numeric_analyzer import (
    NumericAnalyzer,
    NumericResult,
    NumericSpan,
    analyze_numeric,
)
from aranorm.analysis.quotation_analyzer import (
    QuotationAnalyzer,
    QuotationResult,
    QuotationSpan,
    analyze_quotations,
)
from aranorm.analysis.rhetorical_question_analyzer import (
    RhetoricalQuestion,
    RhetoricalQuestionAnalyzer,
    RhetoricalQuestionsResult,
    analyze_rquestions,
)
from aranorm.analysis.date_analyzer import (
    DateAnalyzer,
    DateResult,
    DateSpan,
    analyze_dates,
)
from aranorm.analysis.rhythm_analyzer import (
    RhythmAnalyzer,
    RhythmResult,
    SajPair,
    analyze_rhythm,
)
from aranorm.analysis.root_density_analyzer import (
    RootDensityAnalyzer,
    RootDensityResult,
    analyze_root_density,
)
from aranorm.analysis.wordplay_analyzer import (
    WordPlayAnalyzer,
    WordplayMention,
    WordplayResult,
    analyze_wordplay,
)
from aranorm.analysis.quality_score import (
    ComponentScore,
    QualityScoreAnalyzer,
    TextQualityScore,
    analyze_quality,
)
from aranorm.analysis.spelling_report import (
    SpellingAnalyzer,
    SpellingCorrection,
    SpellingReport,
    analyze_spelling,
)
from aranorm.analysis.batch_analysis import (
    BatchAnalyzer,
    BatchAnalysisReport,
    QualityDistribution,
    analyze_batch,
)

__all__ = [
    # Text analysis
    "TextAnalyzer",
    "TextAnalysisResult",
    # Sentiment
    "SentimentAnalyzer",
    "SentimentResult",
    "analyze_sentiment",
    # Keywords
    "KeywordExtractor",
    "KeywordResult",
    "analyze_keywords",
    # Comparison
    "TextComparator",
    "SimilarityResult",
    "analyze_similarity",
    # Pairwise similarity
    "TextSimilarityMatrix",
    "SimilarityMatrixResult",
    "ClosestPair",
    "analyze_similarity_matrix",
    # Diff reports
    "TextDiffReport",
    "TextDiffResult",
    "DiffToken",
    "analyze_diff",
    # Corpus-level
    "CorpusAnalyzer",
    "CorpusAnalysisResult",
    "CorpusStopWordsBuilder",
    "analyze_corpus",
    "NGramAnalyzer",
    "NGramResult",
    "NGramEntry",
    "CollocationResult",
    "CollocationPair",
    "ConcordanceResult",
    "ConcordanceLine",
    "analyze_ngrams",
    "analyze_collocations",
    "analyze_concordance",
    # Readability
    "ArabicReadabilityAnalyzer",
    "ReadabilityResult",
    "analyze_readability",
    # Corpus readability (since 1.57.0)
    "ReadabilityCorpusAnalyzer",
    "ReadabilityCorpusReport",
    "ReadabilityDoc",
    "analyze_corpus_readability",
    # Corpus dialect identification (since 1.58.0)
    "DIALECT_LABELS",
    "DialectCorpusAnalyzer",
    "DialectCorpusReport",
    "DialectDoc",
    "analyze_corpus_dialects",
    # Corpus style (since 1.59.0)
    "STYLE_LABELS",
    "StyleCorpusAnalyzer",
    "StyleCorpusReport",
    "StyleDoc",
    "analyze_corpus_style",
    # Corpus keywords (since 1.60.0)
    "KeywordCorpusAnalyzer",
    "KeywordCorpusReport",
    "KeywordDoc",
    "analyze_corpus_keywords",
    # Corpus complexity (since 1.61.0)
    "COMPLEXITY_LABELS",
    "ComplexityCorpusAnalyzer",
    "ComplexityCorpusReport",
    "ComplexityDoc",
    "analyze_corpus_complexity",
    # Corpus quality (since 1.62.0)
    "QUALITY_COMPONENTS",
    "QUALITY_LABELS",
    "QualityCorpusAnalyzer",
    "QualityCorpusReport",
    "QualityDoc",
    "analyze_corpus_quality",
    # Corpus summarization (since 1.63.0)
    "LEAN_CORPUS_THRESHOLD",
    "SUMMARY_KEYWORD_LIMIT",
    "VERBOSE_DOC_THRESHOLD",
    "SummaryCorpusAnalyzer",
    "SummaryCorpusReport",
    "SummaryDoc",
    "analyze_corpus_summarize",
    # Corpus spelling (since 1.64.0)
    "CLEAN_CORPUS_THRESHOLD",
    "ERROR_PRONE_DOC_THRESHOLD",
    "SPELLING_CORRECTION_LIMIT",
    "SpellingCorpusAnalyzer",
    "SpellingCorpusReport",
    "SpellingDoc",
    "analyze_corpus_spelling",
    # Corpus fillers & defective repetitions (since 1.65.0)
    "FILLER_REPORT_LIMIT",
    "LABEL_ORDER",
    "PADDED_DOC_THRESHOLD",
    "FillerCorpusAnalyzer",
    "FillerCorpusReport",
    "FillerDoc",
    "analyze_corpus_fillers",
    # Corpus loanwords & Latin fragments (since 1.66.0;
    # CLEAN_CORPUS_THRESHOLD stays exported via the spelling import above)
    "FOREIGN_DOC_THRESHOLD",
    "LOANWORD_LABEL_ORDER",
    "LOANWORD_REPORT_LIMIT",
    "LoanwordCorpusAnalyzer",
    "LoanwordCorpusReport",
    "LoanwordDoc",
    "analyze_corpus_loanwords",
    # Root derivation
    "REPETITIVE_DIVERSITY_THRESHOLD",
    "ROOT_LABEL_ORDER",
    "ROOT_MIN_WORDS",
    "ROOT_REPORT_LIMIT",
    "RootCorpusAnalyzer",
    "RootCorpusReport",
    "RootDoc",
    "analyze_corpus_roots",
    # Idioms & fixed expressions
    "BOILERPLATE_IDIOM_THRESHOLD",
    "HEAVY_IDIOM_DOC_THRESHOLD",
    "IDIOM_REPORT_LIMIT",
    "IdiomCorpusAnalyzer",
    "IdiomCorpusReport",
    "IdiomDoc",
    "analyze_corpus_idioms",
    # Temporal coverage (since 1.68.0)
    "DATE_REPORT_LIMIT",
    "HEAVY_DATE_DOC_THRESHOLD",
    "DateCorpusAnalyzer",
    "DateCorpusReport",
    "DateDoc",
    "analyze_corpus_dates",
    # Quantification (since 1.69.0;
    # CLEAN_CORPUS_THRESHOLD stays exported via the spelling import above)
    "HEAVY_NUMBER_DOC_THRESHOLD",
    "NUMBERS_REPORT_LIMIT",
    "NUMBER_CATEGORY_ORDER",
    "NumbersCorpusAnalyzer",
    "NumbersCorpusReport",
    "NumberDoc",
    "analyze_corpus_numbers",
    "PRONOUN_RICH_DOC_THRESHOLD",
    "PRONOUNS_REPORT_LIMIT",
    "PronounsCorpusAnalyzer",
    "PronounsCorpusReport",
    "PronounDoc",
    "analyze_corpus_pronouns",
    # Corpus rhythm (since 1.71.0)
    "RHYTHM_REPORT_LIMIT",
    "RHYTHM_ROUTING_INDEX",
    "RhythmCorpusAnalyzer",
    "RhythmCorpusReport",
    "RhythmDoc",
    "analyze_corpus_rhythm",
    # Corpus quotations (since 1.72.0)
    "QUOTATION_REPORT_LIMIT",
    "QUOTATION_ROUTING_RATIO",
    "QuotationCorpusAnalyzer",
    "QuotationCorpusReport",
    "QuotationDoc",
    "analyze_corpus_quotations",
    # Rhetorical figures (since 1.68.0)
    "FIGURE_LABEL_ORDER",
    "HEAVY_FIGURE_DOC_THRESHOLD",
    "FigurativeCorpusAnalyzer",
    "FigurativeCorpusReport",
    "FigurativeDoc",
    "analyze_corpus_figurative",
    # Summarization
    "ArabicTextSummarizer",
    "SummaryResult",
    "analyze_summary",
    # Named-entity analysis
    "EntityAnalyzer",
    "EntityAnalysisResult",
    "EntitySpan",
    "analyze_entities",
    # Topic classification
    "TopicClassifier",
    "TopicClassificationResult",
    "TopicCorpusAnalyzer",
    "TopicCorpusReport",
    "TopicDoc",
    "TopicScore",
    "analyze_corpus_topics",
    "analyze_topics",
    # Corpus temporal timeline (since 1.53.0)
    "TimelineAnalyzer",
    "TimelineDoc",
    "TimelineReport",
    "analyze_timeline",
    # Corpus sentiment (since 1.54.0)
    "SentimentCorpusAnalyzer",
    "SentimentCorpusReport",
    "SentimentDoc",
    "analyze_corpus_sentiment",
    # Pronoun / clitic decomposition
    "PronounAnalyzer",
    "PronounAnalysisResult",
    "CliticSegment",
    "analyze_pronoun",
    # Idiom detection
    "IdiomAnalyzer",
    "IdiomAnalysisResult",
    "IdiomSpan",
    "analyze_idioms",
    # Word frequency profiling
    "WordFrequencyProfiler",
    "WordFrequencyResult",
    "FrequencyEntry",
    "analyze_word_frequency",
    # Coherence scoring
    "CoherenceAnalyzer",
    "CoherenceScore",
    "CoherenceBreakdown",
    "analyze_coherence",
    # Style / register analysis
    "StyleAnalyzer",
    "StyleAnalysisResult",
    "StyleSignals",
    "analyze_style",
    # Emotion detection
    "EmotionAnalyzer",
    "EmotionAnalysisResult",
    "EmotionCounts",
    "analyze_emotions",
    # Corpus emotions (since 1.55.0)
    "EmotionCorpusAnalyzer",
    "EmotionCorpusReport",
    "EmotionDoc",
    "analyze_corpus_emotions",
    # Corpus entities (since 1.56.0)
    "EntityCorpusAnalyzer",
    "EntityCorpusReport",
    "EntityDoc",
    "analyze_corpus_entities",
    # Composite profiling
    "AnalysisProfiler",
    "ProfilerResult",
    "ProfilerInsight",
    "analyze_profile",
    "profile_text",
    # Anaphora / cohesion
    "AnaphoraAnalyzer",
    "AnaphoraResult",
    "AnaphoraMention",
    "analyze_anaphora",
    # Morphological complexity
    "ComplexityAnalyzer",
    "ComplexityResult",
    "analyze_complexity",
    # Antonym pairs (tibāq)
    "ContrastAnalyzer",
    "ContrastResult",
    "ContrastPair",
    "analyze_contrast",
    # Rhetorical figures
    "FigurateAnalyzer",
    "FigurativeResult",
    "FigureOccurrence",
    "analyze_figurative",
    # Fillers & repetitions
    "FillerAnalyzer",
    "FillerResult",
    "FillerSpan",
    "RepetitionSpan",
    "analyze_fillers",
    # Loanwords & Latin fragments
    "LoanwordAnalyzer",
    "LoanwordResult",
    "LoanwordSpan",
    "analyze_loanwords",
    # Numbers & currencies
    "NumericAnalyzer",
    "NumericResult",
    "NumericSpan",
    "analyze_numeric",
    # Quotation environments
    "QuotationAnalyzer",
    "QuotationResult",
    "QuotationSpan",
    "analyze_quotations",
    # Rhetorical questions
    "RhetoricalQuestionAnalyzer",
    "RhetoricalQuestionsResult",
    "RhetoricalQuestion",
    "analyze_rquestions",
    # Calendar dates (Hijri + Gregorian)
    "DateAnalyzer",
    "DateResult",
    "DateSpan",
    "analyze_dates",
    # Rhythm & saj'
    "RhythmAnalyzer",
    "RhythmResult",
    "SajPair",
    "analyze_rhythm",
    # Root density
    "RootDensityAnalyzer",
    "RootDensityResult",
    "analyze_root_density",
    # Wordplay (jinās / saj' / puns)
    "WordPlayAnalyzer",
    "WordplayResult",
    "WordplayMention",
    "analyze_wordplay",
    # Quality scoring
    "QualityScoreAnalyzer",
    "TextQualityScore",
    "ComponentScore",
    "analyze_quality",
    # Spelling report
    "SpellingAnalyzer",
    "SpellingReport",
    "SpellingCorrection",
    "analyze_spelling",
    # Batch corpus analysis
    "BatchAnalyzer",
    "BatchAnalysisReport",
    "QualityDistribution",
    "analyze_batch",
]
