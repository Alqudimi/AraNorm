"""Top-level promotion of the 33 one-shot ``analyze_*`` functions (since 1.21.0).

Every one-shot function must be reachable as ``aranorm.analyze_*`` — the exact
same object ``aranorm.analysis`` exports — and every one must stay callable
with a plain Arabic string, returning the documented result type. The canonical
calls below double as the executable truth behind the documentation examples.
"""

import pytest

import aranorm
from aranorm import analysis

EXPECTED_ONESHOTS = frozenset(
    {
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
    }
)

RESULT_TYPES = {
    "analyze_anaphora": analysis.AnaphoraResult,
    "analyze_batch": analysis.BatchAnalysisReport,
    "analyze_coherence": analysis.CoherenceScore,
    "analyze_complexity": analysis.ComplexityResult,
    "analyze_contrast": analysis.ContrastResult,
    "analyze_corpus": analysis.CorpusAnalysisResult,
    "analyze_dates": analysis.DateResult,
    "analyze_diff": analysis.TextDiffResult,
    "analyze_emotions": analysis.EmotionAnalysisResult,
    "analyze_entities": analysis.EntityAnalysisResult,
    "analyze_figurative": analysis.FigurativeResult,
    "analyze_fillers": analysis.FillerResult,
    "analyze_idioms": analysis.IdiomAnalysisResult,
    "analyze_keywords": analysis.KeywordResult,
    "analyze_loanwords": analysis.LoanwordResult,
    "analyze_numeric": analysis.NumericResult,
    "analyze_profile": analysis.ProfilerResult,
    "analyze_pronoun": analysis.PronounAnalysisResult,
    "analyze_quality": analysis.TextQualityScore,
    "analyze_quotations": analysis.QuotationResult,
    "analyze_readability": analysis.ReadabilityResult,
    "analyze_rhythm": analysis.RhythmResult,
    "analyze_root_density": analysis.RootDensityResult,
    "analyze_rquestions": analysis.RhetoricalQuestionsResult,
    "analyze_sentiment": analysis.SentimentResult,
    "analyze_similarity": analysis.SimilarityResult,
    "analyze_similarity_matrix": analysis.SimilarityMatrixResult,
    "analyze_spelling": analysis.SpellingReport,
    "analyze_style": analysis.StyleAnalysisResult,
    "analyze_summary": analysis.SummaryResult,
    "analyze_topics": analysis.TopicClassificationResult,
    "analyze_word_frequency": analysis.WordFrequencyResult,
    "analyze_wordplay": analysis.WordplayResult,
}

CANONICAL_CALLS = {
    "analyze_anaphora": ("كان الورد يفتح صباحاً، وكان القمر يضيء ليلاً، وكان البحر يهدّئ النفوس",),
    "analyze_batch": (("أنا سعيد بالنجاح", "أنا حزين من الخبر"),),
    "analyze_coherence": ("أخذ الطالب كتابه. ثم فتح الكتاب. فقرأ الكتاب حتى آخره.",),
    "analyze_complexity": ("يتناول هذا النص موضوعاً علمياً معقداً يتطلب من القارئ تركيزاً عالياً وفهماً عميقاً",),
    "analyze_contrast": ("العلم نور والجهل ظلام",),
    "analyze_corpus": (("العلم نور", "الجهل ظلام", "العلم والجهل وجهان لعملة واحدة"),),
    "analyze_dates": ("اجتمع الفريق يوم 2026-01-15 في تمام الساعة 10:30",),
    "analyze_diff": ("ذهب أحمد إلى السوق صباحاً", "ذهب أحمد إلى المكتبة صباحاً"),
    "analyze_emotions": ("أنا سعيد جداً بالنتيجة وأمتن لكل من ساعدني",),
    "analyze_entities": ("سافر أحمد من الرياض إلى القاهرة يوم الخميس",),
    "analyze_figurative": ("العلم بحر لا ساحل له",),
    "analyze_fillers": ("في الحقيقة، النص في الحقيقة ضعيف جداً",),
    "analyze_idioms": ("نجح الفريق لأنه ضرب عصفورين بحجر واحد",),
    "analyze_keywords": ("العلم نور والجهل ظلام",),
    "analyze_loanwords": ("رح أكتب الإيميل وأبعث الـPDF لك غداً",),
    "analyze_numeric": ("كتب ٢٥ صفحة عن عام 1948 في ٣ أيام",),
    "analyze_profile": ("هذا نص عربي واضح يتحدث عن العلم والعمل في حياتنا اليومية",),
    "analyze_pronoun": ("كتابهم",),
    "analyze_quality": ("هذا نص واضح ومقروء للقارئ",),
    "analyze_quotations": ("قال المعلم: «الاجتهاد طريق النجاح» ثم ابتسم",),
    "analyze_readability": ("الشمس نجم كبير يشرق كل صباح ويغيب كل مساء",),
    "analyze_rhythm": ("مرّت السنون ورد، ثم جاءت الأخبار وسرد، ولم يبقَ إلا الفرد",),
    "analyze_root_density": ("كاتب يكتب كتاباً وكتابات كثيرة مكتوبة",),
    "analyze_rquestions": ("أليس العلم نوراً؟ أليس الجهل ظلاماً؟",),
    "analyze_sentiment": ("أنا سعيد جداً بالنتيجة",),
    "analyze_similarity": ("القطة تجلس على السطح", "القطة نائمة على السطح"),
    "analyze_similarity_matrix": (("العلم نور", "العلم والنور", "الجهل ظلام"),),
    "analyze_spelling": ("الاعلان عن الحدث الاهمية في الر怪的 الاثنين",),
    "analyze_style": ("يا صاحب القلب لا تقلق، بالأمس فقد مضى والغد لم يأتِ",),
    "analyze_summary": (
        "العلم نور يجعل الإنسان يفهم الحياة. والجهل ظلام يحجب الطريق. " "لذلك يجب طلب العلم دائماً والاجتهاد فيه.",
    ),
    "analyze_topics": ("فاز المنتخب بالمباراة النهائية بعد هدف رائع في الدقيقة الأخيرة",),
    "analyze_word_frequency": ("العلم نور والعمل نور والعلم والعمل نورا",),
    "analyze_wordplay": ("العلم يبني صاحبه، والعمل يرفع صاحبه",),
}


def test_all_33_oneshots_present_on_top_level():
    top = {n for n in dir(aranorm) if n.startswith("analyze_")}
    from_analysis = {n for n in dir(analysis) if n.startswith("analyze_")}
    assert top == EXPECTED_ONESHOTS
    # 1.47.0 adds three module-level ngram wrappers to the analysis
    # namespace (analyze_ngrams / analyze_collocations /
    # analyze_concordance); their public top-level names are the
    # ngrams()/collocations()/concordance() surfaces, so the 33-name
    # top-level set is a strict subset.
    assert EXPECTED_ONESHOTS <= from_analysis
    assert from_analysis - EXPECTED_ONESHOTS == {
        "analyze_ngrams",
        "analyze_collocations",
        "analyze_concordance",
        "analyze_corpus_topics",
        "analyze_timeline",
        "analyze_corpus_sentiment",
        # 1.55.0 adds the corpus-emotions wrapper to the analysis
        # namespace; the public top-level name is corpus_emotions().
        "analyze_corpus_emotions",
        # 1.56.0 adds the corpus-entities wrapper to the analysis
        # namespace; the public top-level name is corpus_entities().
        "analyze_corpus_entities",
        # 1.57.0 adds the corpus-readability wrapper to the analysis
        # namespace; the public top-level name is corpus_readability().
        "analyze_corpus_readability",
        # 1.58.0 adds the corpus-dialects wrapper to the analysis
        # namespace; the public top-level name is corpus_dialects().
        "analyze_corpus_dialects",
        # 1.59.0 adds the corpus-style wrapper to the analysis
        # namespace; the public top-level name is corpus_style().
        "analyze_corpus_style",
        # 1.60.0 adds the corpus-keywords wrapper to the analysis
        # namespace; the public top-level name is corpus_keywords().
        "analyze_corpus_keywords",
        # 1.61.0 adds the corpus-complexity wrapper to the analysis
        # namespace; the public top-level name is corpus_complexity().
        "analyze_corpus_complexity",
        # 1.62.0 adds the corpus-quality wrapper to the analysis
        # namespace; the public top-level name is corpus_quality().
        "analyze_corpus_quality",
        # 1.63.0 adds the corpus-summarization wrapper to the analysis
        # namespace; the public top-level name is corpus_summarize().
        "analyze_corpus_summarize",
        # 1.64.0 adds the corpus-spelling wrapper to the analysis
        # namespace; the public top-level name is corpus_spelling().
        "analyze_corpus_spelling",
        # 1.65.0 adds the corpus-fillers wrapper to the analysis
        # namespace; the public top-level name is corpus_fillers().
        "analyze_corpus_fillers",
        # 1.66.0 adds the corpus-loanwords wrapper to the analysis
        # namespace; the public top-level name is corpus_loanwords().
        "analyze_corpus_loanwords",
        # 1.67.0 adds the corpus-roots wrapper to the analysis
        # namespace; the public top-level name is corpus_roots().
        "analyze_corpus_roots",
        # 1.67.0 adds the corpus-idioms wrapper to the analysis
        # namespace; the public top-level name is corpus_idioms().
        "analyze_corpus_idioms",
        # 1.68.0 adds the corpus-dates wrapper to the analysis
        # namespace; the public top-level name is corpus_dates().
        "analyze_corpus_dates",
        # 1.68.0 adds the corpus-figurative wrapper to the analysis
        # namespace; the public top-level name is corpus_figurative().
        "analyze_corpus_figurative",
        # 1.69.0 adds the corpus-numbers wrapper to the
        # analysis namespace; the public top-level name is corpus_numbers().
        "analyze_corpus_numbers",
        # 1.70.0 adds the corpus-pronouns wrapper to the
        # analysis namespace; the public top-level name is corpus_pronouns().
        "analyze_corpus_pronouns",
        # 1.71.0 adds the corpus-rhythm wrapper to the
        # analysis namespace; the public top-level name is corpus_rhythm().
        "analyze_corpus_rhythm",
        # 1.72.0 adds the corpus-quotations wrapper to the
        # analysis namespace; the public top-level name is corpus_quotations().
        "analyze_corpus_quotations",
    }
    assert len(EXPECTED_ONESHOTS) == 33


def test_top_level_and_analysis_share_the_same_objects():
    for name in EXPECTED_ONESHOTS:
        assert getattr(aranorm, name) is getattr(analysis, name), name


def test_every_oneshot_listed_in_dunder_all():
    missing = EXPECTED_ONESHOTS.difference(aranorm.__all__)
    assert not missing, "missing from aranorm.__all__: %s" % sorted(missing)


@pytest.mark.parametrize("name", sorted(EXPECTED_ONESHOTS))
def test_every_oneshot_callable_from_top_level(name):
    func = getattr(aranorm, name)
    assert callable(func)
    args = CANONICAL_CALLS[name]
    result = func(*args)
    assert isinstance(result, RESULT_TYPES[name])
    # every result type is deterministic; top-level call == analysis-module call
    first, second = func(*args), getattr(analysis, name)(*args)
    first_dict = getattr(first, "to_dict", None)
    second_dict = getattr(second, "to_dict", None)
    if first_dict is not None and second_dict is not None:
        assert first_dict() == second_dict()
    else:
        assert repr(first) == repr(second)


def test_docstring_quick_start_example_is_true():
    sentiment = aranorm.analyze_sentiment("هذا المنتج رائع جداً")
    assert sentiment.label == "positive"


def test_companion_classes_still_exported():
    for name in (
        "SpellingAnalyzer",
        "SpellingReport",
        "QualityScoreAnalyzer",
        "TextQualityScore",
        "BatchAnalyzer",
        "BatchAnalysisReport",
        "QualityDistribution",
    ):
        assert getattr(aranorm, name) is getattr(analysis, name), name


def test_public_docstring_mentions_one_shot_quick_start():
    doc = aranorm.__doc__ or ""
    assert "One-shot analysis quick start" in doc
    assert "aranorm.analyze_sentiment" in doc
