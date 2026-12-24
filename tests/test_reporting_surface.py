"""Unit tests for the one-call reporting surface (since 1.44.0).

Every expected value below was captured from a real execution against the
package before being locked here (the strict docs-truthfulness rule).
The surface wires the composite full-picture digest into one-call
top-level ``report`` — it composes the nine established one-call surfaces
(textanalysis, sentiment, emotions, entities, topics, keywords,
readability, style, summarize) without reimplementing anything (zero
drift by construction).

1.44.0 also ships one real engine fix: ``KeywordExtractor`` used to
report clitic-glued surface forms of the same word as unrelated
keywords — the solar text "الطاقة الشمسية مصدر مهم للطاقة النظيفة
والطاقة المتجددة" reported ``والطاقة`` / ``للطاقة`` / ``الطاقة`` as three
separate keywords with frequency 1 each, splitting the true frequency 3
of ``الطاقة`` (37.5% of that text) across three entries and pushing it
down the ranking. Candidates are now grouped by a proclitic-stripped
canonical key (up to three layers: ``والطاقة`` → ``الطاقة`` → ``طاقة``),
frequencies merged, and the representative surface form (highest
frequency, earliest-occurrence tie-break) is kept — so the same text now
reports ``('الطاقة', 0.875)`` as the top keyword with 6 keyword groups
instead of 8. Three-letter words (ولد، لكن، فتح، بيت) are never stripped.
"""

import argparse
import json

import pytest

import aranorm
from aranorm import (
    ConfigurationError,
    InvalidTextError,
    TextReport,
    emotions,
    entities,
    keywords,
    readability,
    report,
    sentiment,
    style,
    summarize,
    textanalysis,
    topics,
)
from aranorm.analysis.keyword_extractor import KeywordExtractor, _canonical_key
from aranorm.cli import _cmd_report
from aranorm.reporting import report as _surface_report

# Real texts (outputs captured by execution, 1.44.0).
SPORT_TEXT = (
    "فاز المنتخب الوطني بالمباراة النهائية في الرياض مساء أمس وسط فرحة "
    "كبيرة جماهيره. وقال المدرب إن الفريق حقق إنجازاً رائعاً بعد عمل "
    "طويل، وأشاد الجماهير باللاعبين."
)
SOLAR_TEXT = "الطاقة الشمسية مصدر مهم للطاقة النظيفة والطاقة المتجددة"
NEWS_TEXT = (
    "أعلنت وزارة الطاقة عن خطة وطنية لتوسيع إنتاج الطاقة المتجددة. "
    "تشمل الخطة بناء عشرة محطات شمسية خلال السنوات الخمس القادمة. "
    "وقال وزير الطاقة إن المشروع سيوفر آلاف فرص العمل للشباب. "
    "كما تسهم المحطات الجديدة في خفض انبعاثات الكربون."
)
SHORT_TEXT = "فاز المنتخب"


class TestReportBasics:
    def test_full_sport_report(self) -> None:
        result = report(SPORT_TEXT)
        assert isinstance(result, TextReport)
        assert result.original_text == SPORT_TEXT
        assert (result.word_count, result.sentence_count) == (26, 2)
        assert result.avg_sentence_length == 13.0
        assert round(result.lexical_diversity, 4) == 1.0
        assert result.estimated_complexity == "moderate"
        assert result.dialect_hint is None

    def test_sentiment_emotion_topic_verdicts(self) -> None:
        result = report(SPORT_TEXT)
        assert result.sentiment_label == "positive"
        assert round(result.sentiment_score, 4) == 0.875
        assert result.dominant_emotion == "joy"
        assert result.emotion_confidence == 1.0
        assert result.primary_topic == "sport"
        assert result.topic_confidence == 1.0
        assert result.top_topics == ["sport", "community", "culture"]

    def test_entities_keywords_readability_style_summary(self) -> None:
        result = report(SPORT_TEXT)
        assert result.entity_count == 2
        assert result.entities_by_type == {"person": 1, "location": 1}
        # 1.46.0 stop-word list cleanup: الرياض (a city) is no longer a
        # false stop word, so it replaces كبيرة in the keyword tail.
        assert result.keywords == ["المنتخب", "الوطني", "بالمباراة", "النهائية", "الرياض"]
        assert result.keyword_count == 5
        assert (result.readability_score, result.readability_label) == (65.58, "easy")
        assert result.style_label == "digital"
        assert result.summary_sentence_count == 2
        assert result.summary_text.startswith("فاز المنتخب الوطني بالمباراة النهائية في الرياض")

    def test_top_n_parameter(self) -> None:
        result = report(SHORT_TEXT, top_n=2)
        assert result.keywords == ["المنتخب", "فاز"]
        assert result.keyword_count == 2

    def test_max_sentences_parameter(self) -> None:
        result = report(SPORT_TEXT, max_sentences=1)
        assert result.summary_sentence_count == 1
        assert result.summary_text == "فاز المنتخب الوطني بالمباراة النهائية في الرياض مساء أمس وسط فرحة كبيرة جماهيره."

    def test_overview_digest(self) -> None:
        result = report(SHORT_TEXT)
        assert result.overview == (
            "words=2 sentences=1 complexity=moderate sentiment=positive(0.9000) "
            "emotion=neutral(0.0000) topic=sport(1.0000) entities=0[] "
            "keywords=[المنتخب، فاز] readability=easy(70.00) style=digital summary_sentences=1"
        )

    def test_empty_input_contract(self) -> None:
        result = report("")
        assert result.word_count == 0
        assert result.sentence_count == 0
        assert result.estimated_complexity == "simple"
        assert result.sentiment_label == "neutral"
        assert result.dominant_emotion == "neutral"
        assert result.primary_topic == "general"
        assert result.entity_count == 0
        assert result.entities_by_type == {}
        assert result.keywords == []
        assert result.readability_label == "unknown"
        assert result.style_label == "digital"
        assert result.summary_text == ""
        whitespace = report("   ")
        assert whitespace.word_count == 0


class TestSerialization:
    def test_to_dict_keys(self) -> None:
        payload = report(SHORT_TEXT).to_dict()
        assert set(payload) == {
            "original_text",
            "word_count",
            "sentence_count",
            "avg_sentence_length",
            "lexical_diversity",
            "estimated_complexity",
            "dialect_hint",
            "sentiment_label",
            "sentiment_score",
            "dominant_emotion",
            "emotion_confidence",
            "primary_topic",
            "topic_confidence",
            "top_topics",
            "entity_count",
            "entities_by_type",
            "keywords",
            "keyword_count",
            "readability_score",
            "readability_label",
            "style_label",
            "summary_text",
            "summary_sentence_count",
            "overview",
        }

    def test_to_json_roundtrip(self) -> None:
        payload = json.loads(report(SHORT_TEXT).to_json())
        assert payload["word_count"] == 2
        assert payload["primary_topic"] == "sport"
        assert payload["sentiment_label"] == "positive"
        assert payload["entities_by_type"] == {}
        assert payload["overview"].startswith("words=2 sentences=1")


class TestValidation:
    def test_non_str_raises_invalid_text(self) -> None:
        for bad in (12345, None, ["العلم نور"]):
            with pytest.raises(InvalidTextError):
                report(bad)  # type: ignore[arg-type]

    def test_top_n_below_one_raises(self) -> None:
        with pytest.raises(ConfigurationError):
            report(SHORT_TEXT, top_n=0)
        with pytest.raises(ConfigurationError):
            report(SHORT_TEXT, top_n=-3)

    def test_max_sentences_below_one_raises(self) -> None:
        with pytest.raises(ConfigurationError):
            report(SHORT_TEXT, max_sentences=0)


class TestZeroDriftComposition:
    """Every field must equal the corresponding surface call, verbatim."""

    def test_fields_match_direct_surface_calls(self) -> None:
        stats = textanalysis(SPORT_TEXT)
        result = report(SPORT_TEXT)
        assert result.word_count == stats.total_words
        assert result.sentence_count == stats.sentence_count
        assert result.avg_sentence_length == stats.avg_sentence_length
        assert result.lexical_diversity == stats.lexical_diversity
        assert result.estimated_complexity == stats.estimated_complexity
        assert result.dialect_hint == stats.dialect_hint
        assert result.sentiment_label == sentiment(SPORT_TEXT).label
        assert result.sentiment_score == sentiment(SPORT_TEXT).score
        assert result.dominant_emotion == emotions(SPORT_TEXT).dominant_emotion
        assert result.emotion_confidence == emotions(SPORT_TEXT).confidence
        assert result.primary_topic == topics(SPORT_TEXT).primary_topic
        assert result.topic_confidence == topics(SPORT_TEXT).confidence
        assert result.top_topics == list(topics(SPORT_TEXT).top_topics)
        assert result.entity_count == entities(SPORT_TEXT).entity_count
        assert result.keywords == list(keywords(SPORT_TEXT, top_n=5).top_keywords)
        assert result.keyword_count == keywords(SPORT_TEXT, top_n=5).keyword_count
        assert result.readability_score == readability(SPORT_TEXT).score
        assert result.readability_label == readability(SPORT_TEXT).readability_label
        assert result.style_label == style(SPORT_TEXT).label
        assert result.summary_text == summarize(SPORT_TEXT, max_sentences=2).summary_text
        assert result.summary_sentence_count == summarize(SPORT_TEXT, max_sentences=2).summary_sentence_count

    def test_empty_text_matches_direct_surface_calls(self) -> None:
        result = report("")
        assert result.primary_topic == topics("").primary_topic
        assert result.sentiment_label == sentiment("").label
        assert result.entity_count == entities("").entity_count

    def test_deterministic_repeat_calls(self) -> None:
        assert report(SPORT_TEXT).to_dict() == report(SPORT_TEXT).to_dict()
        assert report(NEWS_TEXT).to_dict() == report(NEWS_TEXT).to_dict()

    def test_surface_identity(self) -> None:
        assert report(SHORT_TEXT).to_dict() == _surface_report(SHORT_TEXT).to_dict()
        assert isinstance(report(SHORT_TEXT), TextReport)


class TestKeywordProcliticMergeFix:
    """Regression tests for the 1.44.0 KeywordExtractor merging fix."""

    def test_canonical_key_rules(self) -> None:
        assert _canonical_key("والطاقة") == "طاقة"
        assert _canonical_key("للطاقة") == "طاقة"
        assert _canonical_key("الطاقة") == "طاقة"
        assert _canonical_key("طاقة") == "طاقة"
        assert _canonical_key("بالقلم") == "قلم"
        assert _canonical_key("للمدرسة") == "مدرسة"
        # 3-letter words are never stripped.
        assert _canonical_key("ولد") == "ولد"
        assert _canonical_key("لكن") == "لكن"
        assert _canonical_key("فتح") == "فتح"
        assert _canonical_key("بيت") == "بيت"
        assert _canonical_key("كتاب") == "كتاب"
        assert _canonical_key("قبل") == "قبل"

    def test_solar_text_merges_three_forms(self) -> None:
        # Before the fix: والطاقة / للطاقة / الطاقة were three unrelated
        # keywords with frequency 1 each (keyword_count == 8, top score
        # 0.625); the true frequency 3 of الطاقة was split apart.
        result = keywords(SOLAR_TEXT)
        assert result.keywords[0] == ("الطاقة", 0.875)
        assert result.top_keywords == ["الطاقة", "الشمسية", "النظيفة", "المتجددة", "مصدر", "مهم"]
        assert result.keyword_count == 6
        assert result.content_word_count == 6
        assert result.coverage_ratio == 0.75

    def test_news_text_merged_counts(self) -> None:
        # NEWS: المحطات + محطات merged (freq 2) — محطات now outranks أعلنت.
        result = keywords(NEWS_TEXT)
        assert result.top_keywords[:3] == ["الطاقة", "محطات", "أعلنت"]
        assert result.keywords[0] == ("الطاقة", 0.578947)
        # 1.46.0 stop-word list cleanup moved the boundary to 27 content / 7 stop;
        # the 1.51.0 dictionary fix moved it to 28 content / 6 stop.
        assert result.content_word_count == 28
        assert result.coverage_ratio == 0.2632

    def test_engine_identity(self) -> None:
        assert keywords(SOLAR_TEXT).to_dict() == KeywordExtractor().extract(SOLAR_TEXT).to_dict()

    def test_reference_corpus_uses_canonical_keys(self) -> None:
        # The IDF reference corpus is keyed canonically, so a merged
        # keyword still finds its document frequency.
        result = keywords(
            SOLAR_TEXT,
            reference_corpus=["الطاقة النظيفة مهمة", "الطاقة المتجددة في الشمس"],
        )
        assert result.top_keywords[0] == "الطاقة"


class TestReportingCliZeroDrift:
    def test_report_cli_json_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=SHORT_TEXT, file=None, top_n=5, max_sentences=2, json=True)
        assert _cmd_report(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == report(SHORT_TEXT).to_dict()

    def test_report_cli_human_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=SPORT_TEXT, file=None, top_n=5, max_sentences=2, json=False)
        assert _cmd_report(args) == 0
        output = capsys.readouterr().out
        assert "Words            : 26" in output
        assert "Sentences        : 2" in output
        assert "Complexity       : moderate" in output
        assert "Sentiment        : positive (0.8750)" in output
        assert "Dominant emotion : joy (1.0000)" in output
        assert "Topic            : sport (1.0000)" in output
        assert "Entities         : 2 (person:1, location:1)" in output
        assert "Keywords         : ['المنتخب', 'الوطني', 'بالمباراة', 'النهائية', 'الرياض']" in output
        assert "Readability      : easy (65.58)" in output
        assert "Style            : digital" in output
        assert "Summary          : فاز المنتخب الوطني" in output

    def test_report_cli_empty_entities_human(self, capsys) -> None:
        args = argparse.Namespace(text=SHORT_TEXT, file=None, top_n=5, max_sentences=2, json=False)
        assert _cmd_report(args) == 0
        output = capsys.readouterr().out
        assert "Entities         : 0" in output

    def test_cli_file_input(self, capsys, tmp_path) -> None:
        path = tmp_path / "sample.txt"
        path.write_text(SHORT_TEXT, encoding="utf-8")
        args = argparse.Namespace(text=None, file=str(path), top_n=5, max_sentences=2, json=True)
        assert _cmd_report(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == report(SHORT_TEXT).to_dict()

    def test_cli_missing_file_returns_one(self, capsys) -> None:
        args = argparse.Namespace(text=None, file="/nonexistent/sample.txt", top_n=5, max_sentences=2, json=False)
        assert _cmd_report(args) == 1
        assert "file not found" in capsys.readouterr().err


class TestReportingExports:
    def test_exported_at_top_level(self) -> None:
        for name in ("report", "TextReport"):
            assert hasattr(aranorm, name)
            assert name in aranorm.__all__
        assert aranorm.report is report
        assert aranorm.report is _surface_report
        assert len(aranorm.__all__) == 325

    def test_capability_manifest_section(self) -> None:
        manifest = aranorm.capabilities().to_dict()
        section = manifest["reporting"]
        assert section["functions"] == ["report"]
        assert section["composed_surfaces"] == [
            "textanalysis",
            "sentiment",
            "emotions",
            "entities",
            "topics",
            "keywords",
            "readability",
            "style",
            "summarize",
        ]
        assert section["deterministic"] is True
        assert manifest["counts"]["public_exports"] == 325
        assert manifest["counts"]["cli_commands"] == 78
