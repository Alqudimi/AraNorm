"""Unit tests for the one-call summarization surface (since 1.31.0).

Every expected value below was captured from a real execution against the
package before being locked here (the strict docs-truthfulness rule).
"""

import json

import pytest

from aranorm import (
    ConfigurationError,
    InvalidTextError,
    SummaryResult,
    summarize,
)
from aranorm.analysis.summarizer import SummaryResult as _EngineSummaryResult

# Real article text (outputs captured by execution, 1.31.0).
ARTICLE = (
    "أعلنت وزارة الطاقة أمس عن خطة وطنية جديدة لتوسيع إنتاج الطاقة المتجددة. "
    "وتشمل الخطة بناء عشرة محطات شمسية خلال السنوات الخمس القادمة. "
    "وقال وزير الطاقة إن المشروع سيوفر آلاف فرص العمل للشباب. "
    "كما تسهم المحطات الجديدة في خفض انبعاثات الكربون بنسبة كبيرة. "
    "ويرى خبراء أن الخطة تعزز مكانة الدولة في سوق الطاقة النظيفة. "
    "وتشير التقديرات إلى أن الاستثمار المطلوب يتجاوز عشرة مليارات دولار. "
    "ومن المتوقع أن تبدأ أعمال البناء مطلع العام القادم."
)

CLASSIC = (
    "العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. "
    "من جد وجد. ومن زرع حصد. النجاح يحتاج صبراً. الصبر مفتاح الفرج."
)


class TestSummarizeBasics:
    def test_real_article_default_ratio(self) -> None:
        result = summarize(ARTICLE)
        assert result.summary_text == (
            "أعلنت وزارة الطاقة أمس عن خطة وطنية جديدة لتوسيع إنتاج الطاقة المتجددة. "
            "كما تسهم المحطات الجديدة في خفض انبعاثات الكربون بنسبة كبيرة."
        )
        assert result.summary_sentence_count == 2
        assert result.original_sentence_count == 7
        assert result.compression_ratio == 0.3056

    def test_top_keywords_are_content_words(self) -> None:
        result = summarize(ARTICLE)
        assert result.top_keywords[:3] == ["الطاقة", "الخطة", "عشرة"]
        assert len(result.top_keywords) <= 10

    def test_classic_text_two_sentences(self) -> None:
        result = summarize(CLASSIC)
        assert result.summary_text == "العلم نور. يفتح العقل أبواب الفهم."
        assert (result.summary_sentence_count, result.original_sentence_count) == (2, 7)
        assert result.compression_ratio == 0.2857

    def test_ratio_half_keeps_half(self) -> None:
        result = summarize(CLASSIC, ratio=0.5)
        assert result.summary_sentence_count == 4
        # 1.51.0 stop-word dictionary fix: العمل ثمرة العلم scores as content and
        # the TF-IDF selection shifts by one sentence.
        assert result.summary_text == "العلم نور. يفتح العقل أبواب الفهم. من جد وجد. ومن زرع حصد."

    def test_max_sentences_one(self) -> None:
        result = summarize(CLASSIC, max_sentences=1)
        assert result.summary_text == "العلم نور."

    def test_max_sentences_two(self) -> None:
        result = summarize("العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم.", max_sentences=2)
        assert result.summary_text == "العلم نور. يفتح العقل أبواب الفهم."

    def test_summary_sentences_preserve_order(self) -> None:
        result = summarize(ARTICLE)
        assert result.summary_sentences == [
            "أعلنت وزارة الطاقة أمس عن خطة وطنية جديدة لتوسيع إنتاج الطاقة المتجددة.",
            "كما تسهم المحطات الجديدة في خفض انبعاثات الكربون بنسبة كبيرة.",
        ]

    def test_sentence_scores_are_normalized(self) -> None:
        result = summarize(ARTICLE)
        assert len(result.sentence_scores) == 7
        assert max(result.sentence_scores.values()) == 1.0
        assert all(0.0 <= v <= 1.0 for v in result.sentence_scores.values())


class TestSummarizeEdgeCases:
    def test_empty_text_is_valid_and_empty(self) -> None:
        result = summarize("")
        assert result.summary_text == ""
        assert result.original_sentence_count == 0
        assert result.summary_sentence_count == 0
        assert result.compression_ratio == 0.0

    def test_whitespace_only_text(self) -> None:
        result = summarize("   \n\t  ")
        assert result.summary_text == ""

    def test_single_sentence_yields_itself(self) -> None:
        result = summarize("جملة واحدة فقط.")
        assert result.summary_text == "جملة واحدة فقط."
        assert result.compression_ratio == 1.0

    def test_two_sentences_min_two(self) -> None:
        result = summarize("جملة أولى. جملة ثانية.", min_sentences=2)
        assert result.summary_text == "جملة أولى. جملة ثانية."
        assert result.compression_ratio == 1.0

    def test_non_str_raises_invalid_text(self) -> None:
        with pytest.raises(InvalidTextError):
            summarize(12345)  # type: ignore[arg-type]
        with pytest.raises(InvalidTextError):
            summarize(None)  # type: ignore[arg-type]

    def test_ratio_zero_raises_configuration(self) -> None:
        with pytest.raises(ConfigurationError):
            summarize(CLASSIC, ratio=0.0)

    def test_ratio_above_one_raises_configuration(self) -> None:
        with pytest.raises(ConfigurationError):
            summarize(CLASSIC, ratio=1.5)

    def test_max_sentences_zero_raises_configuration(self) -> None:
        with pytest.raises(ConfigurationError):
            summarize(CLASSIC, max_sentences=0)

    def test_min_sentences_zero_raises_configuration(self) -> None:
        with pytest.raises(ConfigurationError):
            summarize(CLASSIC, min_sentences=0)


class TestSummarizeContract:
    def test_summary_result_identity_with_engine(self) -> None:
        assert SummaryResult is _EngineSummaryResult

    def test_deterministic_repeat_calls(self) -> None:
        assert summarize(ARTICLE).to_dict() == summarize(ARTICLE).to_dict()

    def test_to_dict_keys(self) -> None:
        payload = summarize(ARTICLE).to_dict()
        assert set(payload) == {
            "original_text",
            "summary_text",
            "summary_sentences",
            "sentence_scores",
            "original_sentence_count",
            "summary_sentence_count",
            "compression_ratio",
            "top_keywords",
        }
        assert payload["summary_sentence_count"] == 2

    def test_to_json_roundtrip(self) -> None:
        result = summarize(ARTICLE)
        parsed = json.loads(result.to_json())
        assert parsed["summary_text"] == result.summary_text
        restored = SummaryResult.from_dict(parsed)
        assert restored.summary_text == result.summary_text
        assert restored.top_keywords == result.top_keywords

    def test_exported_at_top_level(self) -> None:
        import aranorm

        assert "summarize" in aranorm.__all__
        assert "SummaryResult" in aranorm.__all__
        assert aranorm.summarize is summarize
        assert aranorm.SummaryResult is SummaryResult

    def test_original_text_field_is_prefix(self) -> None:
        result = summarize(ARTICLE)
        assert ARTICLE.startswith(result.original_text[:40])
        assert len(result.original_text) <= 200
