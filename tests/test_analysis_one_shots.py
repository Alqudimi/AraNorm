"""Tests for the complete one-shot ``analyze_*`` surface (v1.20.0).

Every assertion in this file was produced by executing the real package —
the documented outputs in ``docs/one-shots.md`` mirror these values.
"""

from __future__ import annotations

import json

import pytest

import aranorm.analysis as A

# ── one-shot surface completeness ────────────────────────────────────────────


class TestOneShotSurface:
    def test_thirty_three_one_shots_exist(self):
        expected = {
            # pre-existing (19)
            "analyze_anaphora",
            "analyze_batch",
            "analyze_coherence",
            "analyze_complexity",
            "analyze_contrast",
            "analyze_dates",
            "analyze_emotions",
            "analyze_figurative",
            "analyze_fillers",
            "analyze_loanwords",
            "analyze_numeric",
            "analyze_quality",
            "analyze_quotations",
            "analyze_rhythm",
            "analyze_root_density",
            "analyze_rquestions",
            "analyze_spelling",
            "analyze_style",
            "analyze_wordplay",
            # new in 1.20.0 (14)
            "analyze_sentiment",
            "analyze_entities",
            "analyze_idioms",
            "analyze_pronoun",
            "analyze_keywords",
            "analyze_topics",
            "analyze_readability",
            "analyze_summary",
            "analyze_word_frequency",
            "analyze_profile",
            "analyze_corpus",
            "analyze_similarity",
            "analyze_similarity_matrix",
            "analyze_diff",
            # new in 1.47.0 (module-level ngram wrappers; top-level
            # public names are ngrams()/collocations()/concordance())
            "analyze_ngrams",
            "analyze_collocations",
            "analyze_concordance",
            # new in 1.52.0 (corpus topic classification; the top-level
            # public name is corpus_topics())
            "analyze_corpus_topics",
            # new in 1.53.0 (corpus temporal timeline; the top-level
            # public name is timeline())
            "analyze_timeline",
            # new in 1.54.0 (corpus sentiment; the top-level
            # public name is corpus_sentiment())
            "analyze_corpus_sentiment",
            # new in 1.55.0 (corpus emotions; the top-level
            # public name is corpus_emotions())
            "analyze_corpus_emotions",
            # new in 1.56.0 (corpus entities; the top-level
            # public name is corpus_entities())
            "analyze_corpus_entities",
            # new in 1.57.0 (corpus readability; the top-level
            # public name is corpus_readability())
            "analyze_corpus_readability",
            # new in 1.58.0 (corpus dialects; the top-level
            # public name is corpus_dialects())
            "analyze_corpus_dialects",
            # new in 1.59.0 (corpus style; the top-level
            # public name is corpus_style())
            "analyze_corpus_style",
            # new in 1.60.0 (corpus keywords; the top-level
            # public name is corpus_keywords())
            "analyze_corpus_keywords",
            # new in 1.61.0 (corpus complexity; the top-level
            # public name is corpus_complexity())
            "analyze_corpus_complexity",
            # new in 1.62.0 (corpus quality; the top-level
            # public name is corpus_quality())
            "analyze_corpus_quality",
            # new in 1.63.0 (corpus summarization; the top-level
            # public name is corpus_summarize())
            "analyze_corpus_summarize",
            # new in 1.64.0 (corpus spelling; the top-level
            # public name is corpus_spelling())
            "analyze_corpus_spelling",
            # new in 1.65.0 (corpus fillers & defective repetitions; the
            # top-level public name is corpus_fillers())
            "analyze_corpus_fillers",
            # new in 1.66.0 (corpus loanwords & Latin fragments; the
            # top-level public name is corpus_loanwords())
            "analyze_corpus_loanwords",
            # new in 1.67.0 (corpus root derivation; the top-level
            # public name is corpus_roots())
            "analyze_corpus_roots",
            # new in 1.67.0 (corpus idioms & fixed expressions; the
            # top-level public name is corpus_idioms())
            "analyze_corpus_idioms",
            # new in 1.68.0 (corpus temporal coverage; the top-level
            # public name is corpus_dates())
            "analyze_corpus_dates",
            # new in 1.68.0 (corpus rhetorical figures; the top-level
            # public name is corpus_figurative())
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
        present = {n for n in dir(A) if n.startswith("analyze_")}
        assert present == expected
        for name in expected:
            assert callable(getattr(A, name)), name

    def test_corpus_analysis_result_exported(self):
        assert hasattr(A, "CorpusAnalysisResult")

    def test_all_names_in_all_importable(self):
        missing = [n for n in A.__all__ if not hasattr(A, n)]
        assert missing == []


# ── sentiment ────────────────────────────────────────────────────────────────


class TestAnalyzeSentiment:
    def test_positive(self):
        r = A.analyze_sentiment("أنا سعيد جداً بالنتيجة")
        assert r.score == 0.9
        assert r.label == "positive"
        assert r.confidence == 0.52

    def test_negative(self):
        r = A.analyze_sentiment("هذا عمل سيء جداً ومزعج")
        assert r.score == -0.9
        assert r.label == "negative"

    def test_empty(self):
        r = A.analyze_sentiment("")
        assert r.label == "neutral"
        assert r.score == 0.0

    def test_to_dict_json_roundtrip(self):
        r = A.analyze_sentiment("أنا سعيد جداً بالنتيجة")
        assert json.loads(r.to_json())["label"] == "positive"


# ── entities ─────────────────────────────────────────────────────────────────


class TestAnalyzeEntities:
    def test_person_and_location(self):
        r = A.analyze_entities("التقى الدكتور أحمد علي بسميرة في القاهرة صباح أمس")
        assert [(s.text, s.entity_type) for s in r.entities] == [
            ("أحمد علي بسميرة", "person"),
            ("القاهرة", "location"),
        ]
        assert r.entity_count == 2
        assert r.person_count == 1
        assert r.location_count == 1

    def test_empty(self):
        r = A.analyze_entities("لا شيء مميز هنا")
        assert r.entity_count == 0


# ── idioms ───────────────────────────────────────────────────────────────────


class TestAnalyzeIdioms:
    def test_two_idioms(self):
        r = A.analyze_idioms("إن شاء الله سافر غداً على أي حال")
        assert [(s.canonical, s.category) for s in r.idioms] == [
            ("إن شاء الله", "دعاء"),
            ("على أي حال", "استدراك"),
        ]
        assert r.idiom_count == 2

    def test_no_idioms(self):
        r = A.analyze_idioms("ذهب الطالب إلى المدرسة")
        assert r.idiom_count == 0


# ── pronoun / clitic decomposition ───────────────────────────────────────────


class TestAnalyzePronoun:
    def test_decomposition(self):
        r = A.analyze_pronoun("كتابهم")
        assert [(s.text, s.role) for s in r.segments] == [("كتاب", "stem"), ("هم", "suffix")]
        assert r.stem == "كتاب"

    def test_non_arabic(self):
        r = A.analyze_pronoun("hello")
        assert r.stem == "hello"
        assert r.segments[0].role == "stem"


# ── keywords ─────────────────────────────────────────────────────────────────


class TestAnalyzeKeywords:
    def test_top_keyword(self):
        r = A.analyze_keywords("الطاقة الشمسية مصدر مهم للطاقة النظيفة والطاقة المتجددة")
        # 1.44.0: والطاقة/للطاقة/الطاقة merge into one keyword, freq 3.
        assert r.keywords[0] == ("الطاقة", 0.875)
        assert r.keyword_count == 6

    def test_batch_mode_class(self):
        from aranorm.analysis import KeywordExtractor

        results = KeywordExtractor().extract_batch(["نص أول", "نص ثانٍ"])
        assert len(results) == 2


# ── topics ───────────────────────────────────────────────────────────────────


class TestAnalyzeTopics:
    def test_legal(self):
        r = A.analyze_topics("المحامي حضر جلسة المحكمة بعد الاطلاع على القانون")
        assert r.primary_topic == "legal"
        assert r.confidence == 1.0

    def test_sport(self):
        r = A.analyze_topics("سجل اللاعب هدفاً رائعاً في المباراة النهائية")
        assert r.primary_topic == "sport"


# ── readability ──────────────────────────────────────────────────────────────


class TestAnalyzeReadability:
    def test_easy_sentence(self):
        r = A.analyze_readability("ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.")
        assert r.score == 72.22
        assert r.readability_label == "easy"
        assert r.word_count == 9

    def test_scores_bounded(self):
        r = A.analyze_readability("نص قصير.")
        assert 0.0 <= r.score <= 100.0


# ── summarization ────────────────────────────────────────────────────────────


class TestAnalyzeSummary:
    TEXT = (
        "العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. من جد وجد. "
        "ومن زرع حصد. النجاح يحتاج صبراً. الصبر مفتاح الفرج."
    )

    def test_summary_text(self):
        r = A.analyze_summary(self.TEXT)
        assert r.summary_text == "العلم نور. يفتح العقل أبواب الفهم."
        assert r.summary_sentence_count == 2
        assert r.original_sentence_count == 7

    def test_compression_ratio(self):
        r = A.analyze_summary(self.TEXT)
        assert r.compression_ratio == 0.2857


# ── word frequency ───────────────────────────────────────────────────────────


class TestAnalyzeWordFrequency:
    def test_frequency_table(self):
        r = A.analyze_word_frequency("العلم نور والعلم حياة. العلم يرفع صاحبه.")
        assert (r.frequency_table[0].word, r.frequency_table[0].count) == ("العلم", 2)
        assert r.frequency_table[0].rank == 1
        assert r.total_tokens == 7
        assert r.unique_types == 6

    def test_ttr(self):
        r = A.analyze_word_frequency("العلم نور والعلم حياة. العلم يرفع صاحبه.")
        assert r.type_token_ratio == pytest.approx(6 / 7)


# ── composite profile ────────────────────────────────────────────────────────


class TestAnalyzeProfile:
    TEXT = "شكراً لك على المساعدة السريعة. لكن هناك مشكلة صغيرة في التوقيت."

    def test_axes_and_sentiment(self):
        r = A.analyze_profile(self.TEXT)
        assert len(r.axes) == 22
        assert r.axes["sentiment"]["label"] == "positive"
        assert r.axes["sentiment"]["score"] == 0.0818  # شكراً matches after the 1.54.0 lexicon recall fix

    def test_insights_present(self):
        r = A.analyze_profile(self.TEXT)
        assert isinstance(r.insights, list)
        assert len(r.insights) >= 1

    def test_profile_text_alias(self):
        r = A.profile_text(self.TEXT)
        assert len(r.axes) == 22


# ── corpus statistics ────────────────────────────────────────────────────────


class TestAnalyzeCorpus:
    def test_two_documents(self):
        r = A.analyze_corpus(["أنا سعيد اليوم", "هو يعمل بجد"])
        assert r.document_count == 2
        assert r.corpus_stop_word_ratio == 0.6667
        assert r.total_content_words == 2
        assert r.top_content_words[:2] == [("سعيد", 1), ("يعمل", 1)]

    def test_empty_corpus(self):
        r = A.analyze_corpus([])
        assert r.document_count == 0

    def test_generator_input(self):
        r = A.analyze_corpus(t for t in ["أنا سعيد اليوم", "هو يعمل بجد"])
        assert r.document_count == 2


# ── two-text similarity ──────────────────────────────────────────────────────


class TestAnalyzeSimilarity:
    def test_different(self):
        r = A.analyze_similarity("أنا سعيد اليوم", "أنا فرحان اليوم")
        assert (r.overall_similarity, r.verdict) == (0.1, "different")
        assert r.jaccard_similarity == 0.5
        assert r.content_jaccard == 0.0

    def test_identical(self):
        r = A.analyze_similarity("نص متطابق تماماً", "نص متطابق تماماً")
        assert r.is_similar is True if hasattr(r, "is_similar") else r.verdict == "identical"


# ── similarity matrix ────────────────────────────────────────────────────────


class TestAnalyzeSimilarityMatrix:
    def test_counts_and_closest(self):
        r = A.analyze_similarity_matrix(["نص واحد", "نص واحد آخر", "مختلف تماما"])
        assert (r.text_count, r.pair_count) == (3, 3)
        assert (r.closest[0].index_a, r.closest[0].index_b, r.closest[0].similarity) == (0, 1, 0.6369)
        assert r.closest[0].verdict == "similar"

    def test_find_closest_pairs(self):
        r = A.analyze_similarity_matrix(["نص واحد", "نص واحد آخر", "مختلف تماما"])
        pairs = r.find_closest_pairs(threshold=0.5)
        assert all(p.similarity >= 0.5 for p in pairs)


# ── token diff ───────────────────────────────────────────────────────────────


class TestAnalyzeDiff:
    def test_single_change(self):
        r = A.analyze_diff("أنا سعيد", "أنا فرحان")
        assert (r.is_identical, r.changed_count, r.similarity_ratio) == (False, 1, 0.5)
        assert r.inserted_count == 0
        assert r.deleted_count == 0

    def test_identical_texts(self):
        r = A.analyze_diff("نص واحد", "نص واحد")
        assert r.is_identical is True
        assert r.similarity_ratio == 1.0


# ── integration: pipeline + one-shots together ───────────────────────────────


class TestIntegration:
    def test_diff_from_normalization_helper(self):
        from aranorm.analysis.text_diff_report import TextDiffReport

        pipeline = __import__("aranorm").ArabicNormalizationPipeline.from_preset("standard")
        result = pipeline.process("الســـلامُ عليكم")
        report = TextDiffReport.from_normalization("السلام عليكم", result)
        assert report.is_identical is True

    def test_json_exportable(self):
        payload = A.analyze_readability("ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.").to_json()
        data = json.loads(payload)
        assert data["readability_label"] == "easy"
