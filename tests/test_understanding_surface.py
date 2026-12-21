"""Unit tests for the one-call understanding surface (since 1.36.0).

Every expected value below was captured from a real execution against the
package before being locked here (the strict docs-truthfulness rule).
"""

import argparse
import json

import pytest

import aranorm
from aranorm import (
    ALL_TOPICS,
    ConfigurationError,
    ENTITY_TYPES,
    EntityAnalysisResult,
    EntitySpan,
    InvalidTextError,
    TopicClassificationResult,
    TopicScore,
    entities,
    topics,
)
from aranorm.analysis.entity_analyzer import EntityAnalysisResult as _EngineEntityResult
from aranorm.analysis.topic_classifier import TopicClassificationResult as _EngineTopicResult
from aranorm.cli import _cmd_entities, _cmd_topics
from aranorm.understanding import entities as _surface_entities
from aranorm.understanding import topics as _surface_topics

# Real texts (outputs captured by execution, 1.36.0).
NEWS_TEXT = (
    "زار الرئيس القاهرة صباح اليوم والتقى وزير الخارجية " "لبحث استثمارات تتجاوز مليون دولار في مشروع شركة البترول"
)
PHONE_TEXT = "أتصل بالدكتور أحمد محمود على الرقم ٠٩٦٦٥٠١٢٣٤٥٦٧ أو عبر البريد"
MONEY_TEXT = "حصلت الشركة على تمويل بقيمة 5000000 ريال في 15 مارس 2025"
SPORT_TEXT = "فاز المنتخب بالمباراة النهائية بعد هدف رائع في الدقيقة الأخيرة"
LEGAL_TEXT = "المحامي حضر جلسة المحكمة بعد الاطلاع على القانون والمرافعة أمام القاضي"
ECONOMY_TEXT = "ارتفعت أسهم الشركة في البورصة بعد تقرير الأرباح الفصلي"


class TestEntitiesBasics:
    def test_news_location(self) -> None:
        result = entities(NEWS_TEXT)
        assert result.entity_count == 1
        assert result.location_count == 1
        assert result.person_count == 0
        span = result.entities[0]
        assert span.text == "القاهرة"
        assert span.start == 11
        assert span.end == 18
        assert span.entity_type == "location"
        assert span.confidence == 0.8
        # Offset contract: the span addresses real characters of the input.
        assert NEWS_TEXT[span.start : span.end] == "القاهرة"

    def test_person_and_phone(self) -> None:
        result = entities(PHONE_TEXT)
        assert result.entity_count == 2
        assert result.person_count == 1
        assert result.phone_count == 1
        person = result.entities[0]
        assert person.text == "أحمد محمود"
        assert person.entity_type == "person"
        assert person.confidence == 0.85
        assert person.start == 14
        assert person.end == 24
        phone = result.entities[1]
        assert phone.text == "٠٩٦٦٥٠١٢٣٤٥٦٧"
        assert phone.entity_type == "phone"
        assert phone.confidence == 0.9
        assert phone.start == 35
        assert phone.end == 48

    def test_money_amount(self) -> None:
        result = entities(MONEY_TEXT)
        assert result.money_count == 2
        first = result.entities[0]
        assert first.text == "5000000 ريال"
        assert first.entity_type == "money"
        assert first.confidence == 0.9
        assert first.start == 28
        assert first.end == 40
        assert MONEY_TEXT[first.start : first.end] == "5000000 ريال"

    def test_by_type_groups_views(self) -> None:
        result = entities(PHONE_TEXT)
        assert set(result.by_type) == {"person", "phone"}
        assert result.by_type["person"][0].text == "أحمد محمود"

    def test_detect_types_restriction(self) -> None:
        result = entities(PHONE_TEXT + " أو زر القاهرة", detect_types=["person", "location"])
        assert result.phone_count == 0
        assert result.person_count == 1
        assert result.location_count == 1

    def test_empty_text_is_valid(self) -> None:
        result = entities("")
        assert result.entity_count == 0
        assert result.entities == []
        assert result.by_type == {}
        assert result.coverage_ratio == 0.0

    def test_deterministic_repeat_calls(self) -> None:
        assert entities(NEWS_TEXT).to_dict() == entities(NEWS_TEXT).to_dict()
        assert entities(MONEY_TEXT).to_dict() == entities(MONEY_TEXT).to_dict()


class TestTopicsBasics:
    def test_sport_text(self) -> None:
        result = topics(SPORT_TEXT)
        assert result.primary_topic == "sport"
        assert result.primary_score == 1.35
        assert result.confidence == 1.0
        assert result.top_topics == ["sport", "community", "culture"]
        assert result.word_count == 9
        assert result.topic_word_count == 1
        assert result.scores[0].topic == "sport"
        assert result.scores[0].matched_terms == ["المنتخب"]

    def test_legal_text(self) -> None:
        result = topics(LEGAL_TEXT)
        assert result.primary_topic == "legal"
        assert result.primary_score == 5.35
        assert result.confidence == 1.0
        assert result.scores[0].matched_terms == ["القاضي", "القانون", "المحامي", "المحكمة"]

    def test_economy_text(self) -> None:
        result = topics(ECONOMY_TEXT)
        assert result.primary_topic == "economy"
        assert result.primary_score == 1.35
        assert result.confidence == 1.0

    def test_topic_restriction(self) -> None:
        result = topics(SPORT_TEXT, topics=["sport", "economy", "technology"])
        assert result.primary_topic == "sport"
        assert result.top_topics == ["sport", "economy", "technology"]

    def test_empty_text_is_general(self) -> None:
        result = topics("")
        assert result.primary_topic == "general"
        assert result.primary_score == 0.0
        assert result.confidence == 0.0
        assert result.scores == []
        assert result.top_topics == []

    def test_confidence_range_contract(self) -> None:
        for text in (SPORT_TEXT, LEGAL_TEXT, ECONOMY_TEXT, ""):
            result = topics(text)
            assert 0.0 <= result.confidence <= 1.0
            assert result.primary_score >= 0.0

    def test_deterministic_repeat_calls(self) -> None:
        assert topics(LEGAL_TEXT).to_dict() == topics(LEGAL_TEXT).to_dict()


class TestUnderstandingContracts:
    def test_result_identity_with_engines(self) -> None:
        assert EntityAnalysisResult is _EngineEntityResult
        assert TopicClassificationResult is _EngineTopicResult

    def test_to_dict_keys(self) -> None:
        e_payload = entities(PHONE_TEXT).to_dict()
        assert set(e_payload) == {
            "original_text",
            "entities",
            "by_type",
            "entity_count",
            "person_count",
            "location_count",
            "organization_count",
            "money_count",
            "date_count",
            "phone_count",
            "coverage_ratio",
        }
        t_payload = topics(SPORT_TEXT).to_dict()
        assert set(t_payload) == {
            "original_text",
            "primary_topic",
            "primary_score",
            "confidence",
            "scores",
            "top_topics",
            "word_count",
            "topic_word_count",
        }

    def test_to_json_roundtrip(self) -> None:
        e_json = entities(PHONE_TEXT).to_json()
        parsed = json.loads(e_json)
        assert parsed["entity_count"] == 2
        assert parsed["entities"][0]["text"] == "أحمد محمود"
        t_json = topics(SPORT_TEXT).to_json()
        parsed_t = json.loads(t_json)
        assert parsed_t["primary_topic"] == "sport"

    def test_span_records_are_frozen_dataclasses_with_dicts(self) -> None:
        result = entities(PHONE_TEXT)
        span = result.entities[0]
        assert isinstance(span, EntitySpan)
        assert set(span.to_dict()) == {"text", "start", "end", "entity_type", "confidence"}
        score = topics(SPORT_TEXT).scores[0]
        assert isinstance(score, TopicScore)
        assert set(score.to_dict()) == {"topic", "score", "matched_terms", "coverage"}

    def test_public_type_constants(self) -> None:
        assert ENTITY_TYPES == ("person", "location", "organization", "money", "date", "phone")
        assert "general" not in ALL_TOPICS
        assert "sport" in ALL_TOPICS
        assert "legal" in ALL_TOPICS


class TestUnderstandingCliZeroDrift:
    def test_cli_entities_json_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=PHONE_TEXT, file=None, json=True)
        assert _cmd_entities(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == entities(PHONE_TEXT).to_dict()

    def test_cli_entities_human_matches_surface_counts(self, capsys) -> None:
        args = argparse.Namespace(text=PHONE_TEXT, file=None, json=False)
        assert _cmd_entities(args) == 0
        output = capsys.readouterr().out
        assert "Entities    : 2" in output
        assert "Persons     : 1" in output
        assert "[person] أحمد محمود" in output

    def test_cli_topics_json_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=SPORT_TEXT, file=None, json=True)
        assert _cmd_topics(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == topics(SPORT_TEXT).to_dict()

    def test_cli_topics_human_matches_surface_label(self, capsys) -> None:
        args = argparse.Namespace(text=SPORT_TEXT, file=None, json=False)
        assert _cmd_topics(args) == 0
        output = capsys.readouterr().out
        assert "Primary topic : sport" in output
        assert "Confidence    : 100%" in output


class TestUnderstandingExports:
    def test_exported_at_top_level(self) -> None:
        names = (
            "entities",
            "EntityAnalysisResult",
            "EntitySpan",
            "ENTITY_TYPES",
            "topics",
            "TopicClassificationResult",
            "TopicScore",
            "ALL_TOPICS",
        )
        for name in names:
            assert hasattr(aranorm, name)
            assert name in aranorm.__all__
        assert aranorm.entities is entities
        assert aranorm.entities is _surface_entities
        assert aranorm.topics is topics
        assert aranorm.topics is _surface_topics
        assert len(aranorm.__all__) == 289

    def test_capability_manifest_section(self) -> None:
        manifest = aranorm.capabilities().to_dict()
        section = manifest["understanding"]
        assert section["functions"] == ["entities", "topics"]
        assert section["entity_types"] == ["person", "location", "organization", "money", "date", "phone"]
        assert "sport" in section["topics"]
        assert "general" not in section["topics"]
        assert section["offset_addressable"] is True
        assert manifest["counts"]["public_exports"] == 289


class TestUnderstandingValidation:
    def test_entities_non_str_raises_invalid_text(self) -> None:
        with pytest.raises(InvalidTextError):
            entities(12345)  # type: ignore[arg-type]
        with pytest.raises(InvalidTextError):
            entities(None)  # type: ignore[arg-type]
        with pytest.raises(InvalidTextError):
            entities(["القاهرة"])  # type: ignore[arg-type]

    def test_entities_unknown_detect_type_raises_configuration(self) -> None:
        with pytest.raises(ConfigurationError):
            entities(NEWS_TEXT, detect_types=["company"])

    def test_entities_empty_detect_types_raises_configuration(self) -> None:
        with pytest.raises(ConfigurationError):
            entities(NEWS_TEXT, detect_types=[])

    def test_entities_non_str_detect_type_entry_raises_invalid_text(self) -> None:
        with pytest.raises(InvalidTextError):
            entities(NEWS_TEXT, detect_types=[123])  # type: ignore[list-item]

    def test_entities_name_threshold_zero_raises_configuration(self) -> None:
        with pytest.raises(ConfigurationError):
            entities(NEWS_TEXT, name_threshold=0)

    def test_entities_non_str_override_entry_raises_invalid_text(self) -> None:
        with pytest.raises(InvalidTextError):
            entities(NEWS_TEXT, location_override=[123])  # type: ignore[list-item]
        with pytest.raises(InvalidTextError):
            entities(NEWS_TEXT, organization_override=[123])  # type: ignore[list-item]

    def test_topics_non_str_raises_invalid_text(self) -> None:
        with pytest.raises(InvalidTextError):
            topics(12345)  # type: ignore[arg-type]
        with pytest.raises(InvalidTextError):
            topics(None)  # type: ignore[arg-type]

    def test_topics_unknown_topic_raises_configuration(self) -> None:
        with pytest.raises(ConfigurationError):
            topics(SPORT_TEXT, topics=["cooking"])

    def test_topics_empty_topic_list_raises_configuration(self) -> None:
        with pytest.raises(ConfigurationError):
            topics(SPORT_TEXT, topics=[])

    def test_topics_non_str_topic_entry_raises_invalid_text(self) -> None:
        with pytest.raises(InvalidTextError):
            topics(SPORT_TEXT, topics=[123])  # type: ignore[list-item]

    def test_topics_min_word_length_below_engine_minimum_raises_configuration(self) -> None:
        with pytest.raises(ConfigurationError):
            topics(SPORT_TEXT, min_word_length=1)
