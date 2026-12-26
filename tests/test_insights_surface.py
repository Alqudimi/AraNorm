"""Unit tests for the one-call insights surface (since 1.32.0).

Every expected value below was captured from a real execution against the
package before being locked here (the strict docs-truthfulness rule).
"""

import json

import pytest

from aranorm import (
    ConfigurationError,
    InvalidTextError,
    KeywordResult,
    SentimentResult,
    keywords,
    sentiment,
)
from aranorm.analysis.keyword_extractor import KeywordResult as _EngineKeywordResult
from aranorm.analysis.sentiment_analyzer import SentimentResult as _EngineSentimentResult

# Real texts (outputs captured by execution, 1.32.0).
POS = "هذا المنتج رائع جداً وممتاز والخدمة سريعة"
NEG = "تجربة مخيبة للآمال والخدمة سيئة والمنتج وصل متأخراً"
NEWS = (
    "أعلنت وزارة الطاقة عن خطة وطنية لتوسيع إنتاج الطاقة المتجددة. "
    "تشمل الخطة بناء عشرة محطات شمسية خلال السنوات الخمس القادمة. "
    "وقال وزير الطاقة إن المشروع سيوفر آلاف فرص العمل للشباب. "
    "كما تسهم المحطات الجديدة في خفض انبعاثات الكربون."
)
OTHER_DOCS = [
    "السوق المالي يتحرك بسرعة والأسهم ترتفع في بورصة الدمام.",
    "الطقس البارد يدفع الناس إلى شراء الملابس الشتوية في الرياض.",
]


class TestSentimentBasics:
    def test_positive_review(self) -> None:
        result = sentiment(POS)
        assert result.label == "positive"
        assert result.score == 1.0
        assert result.confidence == 0.52
        assert result.positive_words == ["رائع"]
        assert result.negative_words == []
        assert result.intensifiers_found == ["جدا"]

    def test_negative_review(self) -> None:
        result = sentiment(NEG)
        assert result.label == "negative"
        assert result.score == -0.75
        assert result.confidence == 0.64
        assert result.negative_words == ["سيئة", "متأخرا"]  # 1.54.0 lexicon recall fix matches سيئاً/متأخراً

    def test_empty_text_is_valid_neutral(self) -> None:
        result = sentiment("")
        assert result.label == "neutral"
        assert result.score == 0.0
        assert result.confidence == 0.0
        assert result.positive_words == []
        assert result.negative_words == []

    def test_non_sentiment_text_is_neutral(self) -> None:
        result = sentiment("الطقس اليوم معتدل درجة الحرارة خمسة وعشرون")
        assert result.label == "neutral"
        assert result.score == 0.0

    def test_score_range_contract(self) -> None:
        for text in (POS, NEG, NEWS, ""):
            result = sentiment(text)
            assert -1.0 <= result.score <= 1.0
            assert 0.0 <= result.confidence <= 1.0
            assert result.label in {"positive", "negative", "neutral"}


class TestKeywordsBasics:
    def test_news_article_default(self) -> None:
        result = keywords(NEWS)
        assert result.top_keywords[0] == "الطاقة"
        assert result.keyword_count == 10
        # 1.44.0: clitic-merged groups (المحطات/محطات are one word) lowered
        # the distinct-group count from 28 to 26; 1.46.0 stop-word list
        # cleanup (السوق/الكتاب/الصف-class false stops removed) moved the
        # boundary to 27 content / 7 stop; the 1.51.0 dictionary fix
        # (الطاقة-family content words unmarked) moved it to 28 content /
        # 6 stop.
        assert result.content_word_count == 28
        assert result.stop_word_count == 6
        assert result.coverage_ratio == 0.2632

    def test_scores_sorted_descending(self) -> None:
        result = keywords(NEWS)
        scores = [score for _, score in result.keywords]
        assert scores == sorted(scores, reverse=True)
        assert result.keywords[0] == ("الطاقة", 0.578947)

    def test_top_n_parameter(self) -> None:
        result = keywords(NEWS, top_n=3)
        # 1.44.0: محطات (محطات + المحطات merged, freq 2) outranks وزارة.
        assert result.top_keywords == ["الطاقة", "محطات", "أعلنت"]
        assert result.keyword_count == 3

    def test_min_word_length_parameter(self) -> None:
        result = keywords(NEWS, min_word_length=4)
        assert result.top_keywords[:6] == ["الطاقة", "محطات", "أعلنت", "وزارة", "وطنية", "لتوسيع"]
        assert all(len(w) >= 4 for w in result.top_keywords)

    def test_reference_corpus_switches_to_tfidf(self) -> None:
        result = keywords(NEWS, top_n=4, reference_corpus=OTHER_DOCS)
        assert result.top_keywords == ["الطاقة", "خطة", "محطات", "أعلنت"]
        assert result.keywords[0] == ("الطاقة", 0.054722)

    def test_empty_text_is_valid_and_empty(self) -> None:
        result = keywords("")
        assert result.keyword_count == 0
        assert result.top_keywords == []
        assert result.keywords == []
        assert result.coverage_ratio == 0.0


class TestInsightsContracts:
    def test_result_identity_with_engines(self) -> None:
        assert SentimentResult is _EngineSentimentResult
        assert KeywordResult is _EngineKeywordResult

    def test_deterministic_repeat_calls(self) -> None:
        assert keywords(NEWS).to_dict() == keywords(NEWS).to_dict()
        assert sentiment(NEWS).to_dict() == sentiment(NEWS).to_dict()

    def test_to_dict_keys(self) -> None:
        s_payload = sentiment(POS).to_dict()
        assert set(s_payload) == {
            "score",
            "label",
            "confidence",
            "positive_words",
            "negative_words",
            "intensifiers_found",
            "negated_words",
        }
        k_payload = keywords(NEWS).to_dict()
        assert set(k_payload) == {
            "original_text",
            "keywords",
            "top_keywords",
            "keyword_count",
            "content_word_count",
            "stop_word_count",
            "coverage_ratio",
        }

    def test_to_json_roundtrip(self) -> None:
        s_json = sentiment(POS).to_json()
        parsed = json.loads(s_json)
        assert parsed["label"] == "positive"
        k_json = keywords(NEWS).to_json()
        parsed_k = json.loads(k_json)
        assert parsed_k["top_keywords"][0] == "الطاقة"

    def test_exported_at_top_level(self) -> None:
        import aranorm

        for name in ("sentiment", "SentimentResult", "keywords", "KeywordResult"):
            assert name in aranorm.__all__
        assert aranorm.sentiment is sentiment
        assert aranorm.keywords is keywords
        assert aranorm.SentimentResult is SentimentResult
        assert aranorm.KeywordResult is KeywordResult
        assert len(aranorm.__all__) == 349


class TestInsightsValidation:
    def test_sentiment_non_str_raises_invalid_text(self) -> None:
        with pytest.raises(InvalidTextError):
            sentiment(12345)  # type: ignore[arg-type]
        with pytest.raises(InvalidTextError):
            sentiment(None)  # type: ignore[arg-type]

    def test_keywords_non_str_raises_invalid_text(self) -> None:
        with pytest.raises(InvalidTextError):
            keywords(12345)  # type: ignore[arg-type]
        with pytest.raises(InvalidTextError):
            keywords(None)  # type: ignore[arg-type]

    def test_keywords_non_str_corpus_entry_raises(self) -> None:
        with pytest.raises(InvalidTextError):
            keywords(NEWS, reference_corpus=[123])  # type: ignore[list-item]

    def test_keywords_top_n_zero_raises_configuration(self) -> None:
        with pytest.raises(ConfigurationError):
            keywords(NEWS, top_n=0)

    def test_keywords_top_n_negative_raises_configuration(self) -> None:
        with pytest.raises(ConfigurationError):
            keywords(NEWS, top_n=-5)

    def test_keywords_min_freq_zero_raises_configuration(self) -> None:
        with pytest.raises(ConfigurationError):
            keywords(NEWS, min_freq=0)

    def test_keywords_min_word_length_zero_raises_configuration(self) -> None:
        with pytest.raises(ConfigurationError):
            keywords(NEWS, min_word_length=0)
