"""AraNorm text analysis utilities built on top of the stop-words system."""

from aranorm.analysis.corpus_analyzer import CorpusAnalyzer, CorpusStopWordsBuilder
from aranorm.analysis.keyword_extractor import KeywordExtractor, KeywordResult
from aranorm.analysis.readability import ArabicReadabilityAnalyzer, ReadabilityResult
from aranorm.analysis.sentiment_analyzer import SentimentAnalyzer, SentimentResult
from aranorm.analysis.summarizer import ArabicTextSummarizer, SummaryResult
from aranorm.analysis.text_analyzer import TextAnalyzer, TextAnalysisResult
from aranorm.analysis.similarity_matrix import (
    ClosestPair,
    SimilarityMatrixResult,
    TextSimilarityMatrix,
)
from aranorm.analysis.text_comparator import TextComparator, SimilarityResult
from aranorm.analysis.text_diff_report import DiffToken, TextDiffReport, TextDiffResult
from aranorm.analysis.entity_analyzer import EntityAnalyzer, EntityAnalysisResult, EntitySpan
from aranorm.analysis.topic_classifier import TopicClassifier, TopicClassificationResult, TopicScore
from aranorm.analysis.pronoun_analyzer import CliticSegment, PronounAnalyzer, PronounAnalysisResult
from aranorm.analysis.idiom_analyzer import IdiomAnalyzer, IdiomAnalysisResult, IdiomSpan
from aranorm.analysis.word_frequency import (
    FrequencyEntry,
    WordFrequencyProfiler,
    WordFrequencyResult,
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
    analyze_emotions,
)
from aranorm.analysis.profiler import (
    AnalysisProfiler,
    ProfilerInsight,
    ProfilerResult,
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
    # Keywords
    "KeywordExtractor",
    "KeywordResult",
    # Comparison
    "TextComparator",
    "SimilarityResult",
    # Pairwise similarity
    "TextSimilarityMatrix",
    "SimilarityMatrixResult",
    "ClosestPair",
    # Diff reports
    "TextDiffReport",
    "TextDiffResult",
    "DiffToken",
    # Corpus-level
    "CorpusAnalyzer",
    "CorpusStopWordsBuilder",
    # Readability
    "ArabicReadabilityAnalyzer",
    "ReadabilityResult",
    # Summarization
    "ArabicTextSummarizer",
    "SummaryResult",
    # Named-entity analysis
    "EntityAnalyzer",
    "EntityAnalysisResult",
    "EntitySpan",
    # Topic classification
    "TopicClassifier",
    "TopicClassificationResult",
    "TopicScore",
    # Pronoun / clitic decomposition
    "PronounAnalyzer",
    "PronounAnalysisResult",
    "CliticSegment",
    # Idiom detection
    "IdiomAnalyzer",
    "IdiomAnalysisResult",
    "IdiomSpan",
    # Word frequency profiling
    "WordFrequencyProfiler",
    "WordFrequencyResult",
    "FrequencyEntry",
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
    # Composite profiling
    "AnalysisProfiler",
    "ProfilerResult",
    "ProfilerInsight",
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
