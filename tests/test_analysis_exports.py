"""Regression tests for the canonical ``aranorm.analysis`` export surface.

Ensures every analyzer family is importable from the package-level
``aranorm.analysis`` namespace (110 names in ``__all__``) and that the
result contract (``to_dict`` + ``to_json``) holds for all result types.
"""

from __future__ import annotations

import json

import pytest

import aranorm.analysis as analysis

EXPECTED_GROUPS = {
    # Core text analysis
    "TextAnalyzer",
    "TextAnalysisResult",
    "WordFrequencyProfiler",
    "WordFrequencyResult",
    "FrequencyEntry",
    "ComplexityAnalyzer",
    "ComplexityResult",
    "analyze_complexity",
    # Quality & correctness
    "QualityScoreAnalyzer",
    "TextQualityScore",
    "ComponentScore",
    "analyze_quality",
    "SpellingAnalyzer",
    "SpellingReport",
    "SpellingCorrection",
    "analyze_spelling",
    "ArabicReadabilityAnalyzer",
    "ReadabilityResult",
    # Sentiment & emotion
    "SentimentAnalyzer",
    "SentimentResult",
    "EmotionAnalyzer",
    "EmotionAnalysisResult",
    "EmotionCounts",
    "analyze_emotions",
    # Content extraction
    "KeywordExtractor",
    "KeywordResult",
    "ArabicTextSummarizer",
    "SummaryResult",
    "EntityAnalyzer",
    "EntityAnalysisResult",
    "EntitySpan",
    "TopicClassifier",
    "TopicClassificationResult",
    "TopicScore",
    "NumericAnalyzer",
    "NumericResult",
    "NumericSpan",
    "analyze_numeric",
    # Comparison & diff
    "TextComparator",
    "SimilarityResult",
    "TextSimilarityMatrix",
    "SimilarityMatrixResult",
    "ClosestPair",
    "TextDiffReport",
    "TextDiffResult",
    "DiffToken",
    # Corpus analysis
    "CorpusAnalyzer",
    "CorpusStopWordsBuilder",
    "BatchAnalyzer",
    "BatchAnalysisReport",
    "QualityDistribution",
    "analyze_batch",
    # Linguistic structure
    "PronounAnalyzer",
    "PronounAnalysisResult",
    "CliticSegment",
    "IdiomAnalyzer",
    "IdiomAnalysisResult",
    "IdiomSpan",
    "CoherenceAnalyzer",
    "CoherenceScore",
    "CoherenceBreakdown",
    "analyze_coherence",
    "AnaphoraAnalyzer",
    "AnaphoraResult",
    "AnaphoraMention",
    "analyze_anaphora",
    "RootDensityAnalyzer",
    "RootDensityResult",
    "analyze_root_density",
    # Style & register
    "StyleAnalyzer",
    "StyleAnalysisResult",
    "StyleSignals",
    "analyze_style",
    "LoanwordAnalyzer",
    "LoanwordResult",
    "LoanwordSpan",
    "analyze_loanwords",
    "QuotationAnalyzer",
    "QuotationResult",
    "QuotationSpan",
    "analyze_quotations",
    # Rhetorical analysis
    "RhetoricalQuestionAnalyzer",
    "RhetoricalQuestionsResult",
    "RhetoricalQuestion",
    "analyze_rquestions",
    "WordPlayAnalyzer",
    "WordplayResult",
    "WordplayMention",
    "analyze_wordplay",
    "ContrastAnalyzer",
    "ContrastResult",
    "ContrastPair",
    "analyze_contrast",
    "FillerAnalyzer",
    "FillerResult",
    "FillerSpan",
    "RepetitionSpan",
    "analyze_fillers",
    "RhythmAnalyzer",
    "RhythmResult",
    "SajPair",
    "analyze_rhythm",
    "FigurateAnalyzer",
    "FigurativeResult",
    "FigureOccurrence",
    "analyze_figurative",
    # Unified profiling
    "AnalysisProfiler",
    "ProfilerResult",
    "ProfilerInsight",
    "profile_text",
}

_TEXT = "العلم نور والجهل ظلام، فالصبر مفتاح الفرج."

ANALYZER_RESULT_PAIRS = [
    ("AnaphoraAnalyzer", "analyze_anaphora"),
    ("ComplexityAnalyzer", "analyze_complexity"),
    ("ContrastAnalyzer", "analyze_contrast"),
    ("FigurateAnalyzer", "analyze_figurative"),
    ("FillerAnalyzer", "analyze_fillers"),
    ("LoanwordAnalyzer", "analyze_loanwords"),
    ("NumericAnalyzer", "analyze_numeric"),
    ("QuotationAnalyzer", "analyze_quotations"),
    ("RhetoricalQuestionAnalyzer", "analyze_rquestions"),
    ("RhythmAnalyzer", "analyze_rhythm"),
    ("RootDensityAnalyzer", "analyze_root_density"),
    ("WordPlayAnalyzer", "analyze_wordplay"),
]


def test_all_exports_complete() -> None:
    missing = sorted(EXPECTED_GROUPS - set(analysis.__all__))
    assert missing == []


def test_all_exports_resolvable() -> None:
    for name in analysis.__all__:
        assert getattr(analysis, name) is not None


def test_top_level_surface_unchanged() -> None:
    import aranorm

    # The documented "113 public exports" = 112 named exports + 8 public
    # sub-modules (analysis, core, exceptions, lemmatization, processors,
    # stages, stemming, utils). Since 1.21.0 the named surface includes all
    # 33 one-shot analyze_* functions (30 newly promoted; analyze_batch,
    # analyze_quality and analyze_spelling were already top-level).
    # dir() may also pick up lazily-imported submodules from earlier
    # test-module imports, so assert the subset, not exact dir() length.
    named = set(aranorm.__all__) - {"__version__"}
    submodules = {
        "analysis",
        "core",
        "exceptions",
        "lemmatization",
        "processors",
        "stages",
        "stemming",
        "utils",
    }
    public = {n for n in dir(aranorm) if not n.startswith("_")}
    # 1.22.0 adds the capability-manifest trio: capabilities,
    # CapabilitiesManifest and MANIFEST_SCHEMA_VERSION (112 -> 115).
    # 1.23.0 adds the explain trio: explain_normalization, ExplainResult
    # and ExplainStep (115 -> 118).
    # 1.24.0 adds the transliteration pair: to_buckwalter and
    # from_buckwalter (118 -> 120).
    # 1.25.0 adds the one-call normalization pair: normalize and
    # normalize_detailed (120 -> 122).
    # 1.26.0 adds the one-call comparison seven: similarity,
    # compare_texts, most_similar, deduplicate, SimilarityMatch,
    # DuplicateRecord and DeduplicationResult (122 -> 129).
    # 1.27.0 adds the one-call diagnosis trio: diagnose,
    # DiagnoseResult and Finding (129 -> 132).
    # 1.28.0 adds the one-call extraction quartet: extract,
    # ExtractResult, ExtractedEntity and EXTRACT_KINDS (132 -> 136).
    # 1.29.0 adds the one-call redaction quartet: redact,
    # RedactResult, RedactedToken and REDACT_TOKENS (136 -> 140).
    # 1.30.0 adds the one-call tokenization septet: tokenize, sentences,
    # TokenizationResult, SentenceResult, TextToken, SentenceSpan and
    # TOKEN_KINDS (140 -> 147).
    # 1.31.0 adds the one-call summarization pair: summarize and
    # SummaryResult (147 -> 149).
    # 1.32.0 adds the one-call insights quartet: sentiment,
    # SentimentResult, keywords and KeywordResult (149 -> 153).
    # 1.33.0 adds the one-call dialect-identification trio: dialect,
    # DialectIdentification and ALL_DIALECT_LABELS (153 -> 156).
    # 1.34.0 adds the one-call assessment quintet: readability,
    # ReadabilityResult, emotions, EmotionAnalysisResult and
    # EmotionCounts (156 -> 161).
    # 1.35.0 adds the one-call wordplay trio: wordplay,
    # WordplayResult and WordplayMention (161 -> 164).
    # 1.36.0 adds the one-call understanding octet: entities,
    # EntityAnalysisResult, EntitySpan, ENTITY_TYPES, topics,
    # TopicClassificationResult, TopicScore and ALL_TOPICS (164 -> 172).
    # 1.37.0 adds the one-call style trio: style, StyleAnalysisResult
    # and StyleSignals (172 -> 175).
    # 1.38.0 adds the one-call rhetoric sextet: figurate,
    # FigurativeResult, FigureOccurrence, rhythm, RhythmResult and
    # SajPair (175 -> 181). 1.39.0 adds the one-call lexis undecet:
    # loans, LoanwordResult, LoanwordSpan, roots, RootDensityResult,
    # fillers, FillerResult, FillerSpan, RepetitionSpan, complexity
    # and ComplexityResult (181 -> 192, excluding __version__).
    # 1.40.0 adds the one-call discourse duodecet: anaphora,
    # AnaphoraResult, AnaphoraMention, coherence, CoherenceScore,
    # CoherenceBreakdown, rquestions, RhetoricalQuestionsResult,
    # RhetoricalQuestion, quotation, QuotationResult and QuotationSpan
    # (192 -> 204, excluding __version__).
    # 1.41.0 adds the one-call signals tredecet: dates, DateResult,
    # DateSpan, numbers, NumericResult, NumericSpan, pronouns,
    # PronounTextResult, PronounMention, PronounAnalysisResult,
    # CliticSegment, spelling and SpellingCorrection (204 -> 217,
    # excluding __version__; SpellingReport was already exported).
    # 1.42.0 adds the one-call text-metrics undecet: profile,
    # ProfilerResult, ProfilerInsight, quality, ComponentScore,
    # wordfreq, WordFrequencyResult, FrequencyEntry, idioms,
    # IdiomAnalysisResult and IdiomSpan (217 -> 228, excluding
    # __version__). 1.43.0 adds the one-call text-analysis quintet:
    # textanalysis, TextAnalysisResult, contrast, ContrastResult
    # and ContrastPair (228 -> 233, excluding __version__). 1.44.0
    # adds the composite reporting pair: report and TextReport
    # (233 -> 235, excluding __version__). 1.45.0 adds the one-call
    # chunking quartet: chunk, chunk_text, TextChunk and TextChunker
    # (235 -> 239, excluding __version__).
    # 1.46.0 corpus toolkit: 255 named exports.
    # 1.47.0 n-grams & collocations: the trio ngrams, collocations and
    # concordance plus the seven result/engine records (NGramResult,
    # NGramEntry, NGramAnalyzer, CollocationResult, CollocationPair,
    # ConcordanceResult, ConcordanceLine) (255 -> 265, excluding
    # __version__).
    # 1.48.0 batch analysis: the one-call batch() function (the
    # BatchAnalysisReport/BatchAnalyzer/QualityDistribution records were
    # already public) (265 -> 266, excluding __version__).
    # 1.49.0 duplicate detection: the quintet dedupe, DedupeAnalyzer,
    # DedupeCluster, DedupeReport and DuplicatePair (266 -> 271,
    # excluding __version__).
    # 1.50.0 BM25 corpus search: the quartet search, SearchAnalyzer,
    # SearchHit and SearchResult (271 -> 275, excluding __version__).
    # 1.56.0 corpus-entities quartet: 301 named exports. The 1.57.0
    # corpus-readability quartet (corpus_readability,
    # ReadabilityCorpusAnalyzer, ReadabilityCorpusReport, ReadabilityDoc)
    # pushes the named surface to 305. The 1.61.0 corpus-complexity
    # quartet (corpus_complexity, ComplexityCorpusAnalyzer,
    # ComplexityCorpusReport, ComplexityDoc) pushes it to 321. The
    # 1.66.0 corpus-loanwords quartet (corpus_loanwords,
    # LoanwordCorpusAnalyzer, LoanwordCorpusReport, LoanwordDoc) pushes
    # it to 340. The 1.67.0 corpus-roots quartet (corpus_roots,
    # RootCorpusAnalyzer, RootCorpusReport, RootDoc) and the 1.67.0
    # corpus-idioms quartet (corpus_idioms, IdiomCorpusAnalyzer,
    # IdiomCorpusReport, IdiomDoc) push it to 348. The 1.69.0
    # corpus-numbers quartet (corpus_numbers, NumbersCorpusAnalyzer,
    # NumbersCorpusReport, NumberDoc) pushes it to 364. The 1.70.0
    # corpus-pronouns quartet (corpus_pronouns, PronounsCorpusAnalyzer,
    # PronounsCorpusReport, PronounDoc) pushes it to 370. The 1.71.0
    # corpus-rhythm sextet (corpus_rhythm, RHYTHM_REPORT_LIMIT,
    # RHYTHM_ROUTING_INDEX, RhythmCorpusAnalyzer, RhythmCorpusReport,
    # RhythmDoc) pushes it to 376. The 1.72.0 corpus-quotations sextet
    # (corpus_quotations, QUOTATION_REPORT_LIMIT, QUOTATION_ROUTING_RATIO,
    # QuotationCorpusAnalyzer, QuotationCorpusReport, QuotationDoc)
    # pushes it to 382.
    assert len(named) == 382
    assert named <= public
    assert submodules <= public
    # 1.22.0 capability-manifest trio pushes the union from 120 to 123;
    # the 1.23.0 explain trio pushes it from 123 to 126; the 1.24.0
    # transliteration pair pushes it from 126 to 128; the 1.25.0
    # one-call normalization pair pushes it from 128 to 130; the 1.26.0
    # one-call comparison seven pushes it from 130 to 137; the 1.27.0
    # one-call diagnosis trio pushes it from 137 to 140; the 1.28.0
    # one-call extraction quartet pushes it from 140 to 144; the 1.29.0
    # one-call redaction quartet pushes it from 144 to 148; the 1.30.0
    # one-call tokenization septet pushes it from 148 to 155; the 1.31.0
    # one-call summarization pair pushes it from 155 to 157; the 1.32.0
    # one-call insights quartet pushes it from 157 to 161; the 1.33.0
    # one-call dialect-identification trio pushes it from 161 to 164; the
    # 1.34.0 one-call assessment quintet pushes it from 164 to 169; the
    # 1.35.0 one-call wordplay trio pushes it from 169 to 172; the
    # 1.36.0 one-call understanding octet pushes it from 172 to 180; the
    # 1.37.0 one-call style trio pushes it from 180 to 183; the
    # 1.38.0 one-call rhetoric sextet pushes it from 183 to 189; the
    # 1.39.0 one-call lexis undecet pushes it from 189 to 200; the
    # 1.40.0 one-call discourse duodecet pushes it from 200 to 212; the
    # 1.41.0 one-call signals tredecet pushes it from 212 to 225; the
    # 1.42.0 text-metrics undecet pushes it from 225 to 236; the
    # 1.43.0 text-analysis quintet pushes it from 236 to 241; the
    # 1.44.0 reporting pair pushes it from 241 to 243; the 1.45.0
    # chunking quartet pushes it from 243 to 247; the 1.46.0 corpus
    # toolkit (7 functions + 9 records) pushes it from 247 to 263
    # (255 named exports + the 8 public sub-modules); the 1.47.0
    # n-grams trio + septet pushes it from 263 to 273
    # (265 named exports + the 8 public sub-modules); the 1.48.0
    # batch() function pushes it from 273 to 274
    # (266 named exports + the 8 public sub-modules); the 1.49.0
    # dedupe quintet (dedupe, DedupeAnalyzer, DedupeCluster, DedupeReport,
    # DuplicatePair) pushes it from 274 to 279; the 1.50.0
    # search quartet (search, SearchAnalyzer, SearchHit, SearchResult)
    # pushes it from 279 to 283
    # (275 named exports + the 8 public sub-modules). The 1.54.0
    # corpus-sentiment quartet pushes it to 287; the 1.55.0
    # corpus-emotions quartet to 291; the 1.56.0 corpus-entities quartet
    # to 295; the 1.57.0 corpus-readability quartet
    # (corpus_readability, ReadabilityCorpusAnalyzer,
    # ReadabilityCorpusReport, ReadabilityDoc) pushes it from 295 to 299
    # (304 named exports + the 8 public sub-modules); the 1.61.0
    # corpus-complexity quartet pushes it to 328 (321 named exports
    # + the 8 public sub-modules); the 1.63.0 corpus-summarize quartet
    # pushes it to 336 (328 named exports + the 8 public sub-modules);
    # the 1.66.0 corpus-loanwords quartet pushes it to 348 (340 named
    # exports + the 8 public sub-modules); the 1.67.0 corpus-roots and
    # corpus-idioms quartets push it to 356 (348 named exports + the 8
    # public sub-modules); the 1.68.0 corpus-dates and corpus-figurative
    # quartets push it to 364 (356 named exports + the 8 public
    # sub-modules); the 1.69.0 corpus-numbers quartet pushes it to 372
    # (364 named exports + the 8 public sub-modules); the 1.70.0
    # corpus-pronouns quartet pushes it to 378 (370 named exports + the
    # 8 public sub-modules); the 1.71.0 corpus-rhythm sextet pushes it
    # to 384 (376 named exports + the 8 public sub-modules); the 1.72.0
    # corpus-quotations sextet pushes it to 390 (382 named exports + the
    # 8 public sub-modules).
    assert len(named | submodules) == 390
    ones = {n for n in named if n.startswith("analyze_")}
    assert len(ones) == 33


@pytest.mark.parametrize("analyzer_name,function_name", ANALYZER_RESULT_PAIRS)
def test_axis_family_short_import(analyzer_name: str, function_name: str) -> None:
    """Every axis analyzer is importable from aranorm.analysis directly."""
    analyzer_cls = getattr(analysis, analyzer_name)
    one_shot = getattr(analysis, function_name)

    result = one_shot(_TEXT)
    assert result is not None
    batch_result = analyzer_cls().analyze_batch([_TEXT, "الطالب في المدرسة."])
    assert len(batch_result) == 2
    payload = json.loads(result.to_json())
    if hasattr(result, "label"):  # NumericResult is label-free by design
        assert payload["label"] == result.label


def test_every_result_has_dict_and_json() -> None:
    """to_dict + to_json contract across the whole analysis family."""
    results = [
        analysis.TextAnalyzer().analyze(_TEXT),
        analysis.SentimentAnalyzer().analyze("المنتج رائع جداً"),
        analysis.ArabicReadabilityAnalyzer().analyze(_TEXT),
        analysis.KeywordExtractor().extract(_TEXT),
        analysis.ArabicTextSummarizer().summarize(_TEXT + " النتيجة واضحة."),
        analysis.TextComparator().compare(_TEXT, _TEXT),
        analysis.NumericAnalyzer().analyze("بلغت الأرباح 1.5 مليون دولار"),
        analysis.QualityScoreAnalyzer().analyze(_TEXT),
        analysis.SpellingAnalyzer().analyze(_TEXT),
        analysis.AnalysisProfiler().profile(_TEXT),
        analysis.BatchAnalyzer().analyze([_TEXT]),
    ]
    for analyzer_name, _ in ANALYZER_RESULT_PAIRS:
        results.append(getattr(analysis, analyzer_name)().analyze(_TEXT))

    for result in results:
        payload = result.to_dict()
        assert isinstance(json.loads(result.to_json()), dict)
        assert isinstance(payload, dict)
