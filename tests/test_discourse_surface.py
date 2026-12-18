"""Unit tests for the one-call discourse surface (since 1.40.0).

Every expected value below was captured from a real execution against the
package before being locked here (the strict docs-truthfulness rule).
The cycle also ships one real engine fix:

1. the rhetorical-question engine confirmed the two-word inversion heads
   ``ألم`` / ``ألا`` only when followed by the كان family
   (``ألم يكن``...), so the most common classical rhetorical inversions
   (``ألم تروا``، ``ألم نشرح``، ``ألا ترى``) were silently missed; any
   following word now confirms ``ألم`` / ``ألا`` while ``أما`` keeps the
   stricter verb confirmation (``أما أنت`` is the emphasis particle, not a
   question). The shadda form ``كنّ`` is also matched in its cleaned form
   ``كن`` — diacritics are stripped before the comparison, so the old
   literal ``كنّ`` entry could never match.
"""

import argparse
import json

import pytest

import aranorm
from aranorm import (
    AnaphoraMention,
    AnaphoraResult,
    CoherenceBreakdown,
    CoherenceScore,
    InvalidTextError,
    QuotationResult,
    QuotationSpan,
    RhetoricalQuestion,
    RhetoricalQuestionsResult,
    anaphora,
    coherence,
    quotation,
    rquestions,
)
from aranorm.analysis.anaphora_analyzer import AnaphoraResult as _EngineAnaphoraResult
from aranorm.analysis.anaphora_analyzer import analyze_anaphora
from aranorm.analysis.coherence_score import CoherenceScore as _EngineCoherenceScore
from aranorm.analysis.coherence_score import analyze_coherence
from aranorm.analysis.quotation_analyzer import QuotationResult as _EngineQuotationResult
from aranorm.analysis.quotation_analyzer import analyze_quotations
from aranorm.analysis.rhetorical_question_analyzer import RhetoricalQuestionsResult as _EngineRhetoricalQuestionsResult
from aranorm.analysis.rhetorical_question_analyzer import analyze_rquestions
from aranorm.cli import _cmd_anaphora, _cmd_coherence, _cmd_quotation, _cmd_rquestions
from aranorm.discourse import anaphora as _surface_anaphora
from aranorm.discourse import coherence as _surface_coherence
from aranorm.discourse import quotation as _surface_quotation
from aranorm.discourse import rquestions as _surface_rquestions

# Real texts (outputs captured by execution, 1.40.0).
COHESIVE_TEXT = "كتب الطالبُ مقالته وهو يجتهد في هذا المقال الذي يتناول العلم، وفيه ذكر العلمَ والعلماء"
LOOSE_TEXT = "السماء صافية. الكتاب على الطاولة."
MODERATE_TEXT = (
    "العلم نور والعلم عمل والعلم قوة. لذلك طلب العلم فريضة على كل مسلم. ومن هنا يقوم العلم بالعمل. "
    "كما أن العلم يرفع صاحب العلم فوق أقرانه. إضافة إلى ذلك، العلم يقود الأمة إلى المجد."
)
WEAK_TEXT = "ذهب الولد إلى السوق. السماء زرقاء اليوم. الكتاب على الطاولة."
FRAGMENTED_TEXT = "أولاً العلم نور. ثانياً العمل يرفع صاحبه. ومن هنا يلتقي العلم والعمل. لذلك نجمع بينهما في كل مجال."
RQ_RICH_TEXT = "أليس العلم نوراً؟ ألم تروا أن العمل يرفع صاحبه؟ هذا واضح."
RQ_CLASSIC_TEXT = "أليس الوقت قد حان؟ ألم نقل لكم؟ هل تدري؟"
RQ_AMA_TEXT = "أما أنت فمسؤول عن قرارك."
RQ_PLAIN_TEXT = "العلم نور والجهل ظلام."
QUOT_MIXED_TEXT = 'قال الرئيس: "العلم نور" ثم أضاف: «والعمل قيمة»'
QUOT_PARTIAL_TEXT = 'قال: "العلم نور وما زال'
QUOT_PLAIN_TEXT = "العلم نور والعمل قيمة."


class TestAnaphoraBasics:
    def test_tightly_cohesive_profile(self) -> None:
        refs = anaphora(COHESIVE_TEXT)
        assert refs.label == "tightly-cohesive"
        assert refs.attached_pronoun_count == 2
        assert refs.demonstrative_count == 1
        assert refs.relative_reference_count == 1
        assert refs.independent_pronoun_count == 0
        assert refs.lexical_rementions == ["العلم"]
        assert refs.reference_density == pytest.approx(26.6667, abs=1e-4)
        assert refs.cohesion_score == pytest.approx(0.65)
        assert refs.word_count == 15
        assert refs.sentence_count == 2

    def test_attached_pronoun_mentions(self) -> None:
        refs = anaphora(COHESIVE_TEXT)
        first, second = refs.attached_pronouns
        assert isinstance(first, AnaphoraMention)
        assert (first.text, first.mention_type, first.start, first.end) == (
            "مقالته",
            "attached_pronoun_masculine-singular",
            12,
            18,
        )
        assert second.text == "وفيه"

    def test_demonstrative_and_relative_mentions(self) -> None:
        refs = anaphora(COHESIVE_TEXT)
        assert refs.demonstratives[0].text == "هذا"
        assert refs.demonstratives[0].mention_type == "demonstrative"
        assert refs.relative_references[0].text == "الذي"
        assert refs.relative_references[0].mention_type == "relative_link"

    def test_mentions_address_source_text(self) -> None:
        refs = anaphora(COHESIVE_TEXT)
        mentions = refs.attached_pronouns + refs.independent_pronouns + refs.demonstratives + refs.relative_references
        for mention in mentions:
            assert 0 <= mention.start < len(COHESIVE_TEXT)
            assert mention.end <= len(COHESIVE_TEXT)
            assert COHESIVE_TEXT[mention.start : mention.end] == mention.text

    def test_loose_and_empty(self) -> None:
        refs = anaphora(LOOSE_TEXT)
        assert refs.label == "loose"
        assert refs.mention_count == 0
        assert refs.cohesion_score == 0.0
        empty = anaphora("")
        assert empty.label == "loose"
        assert empty.word_count == 0
        assert empty.sentence_count == 0
        assert anaphora("   ").label == "loose"


class TestCoherenceBasics:
    def test_moderate_profile(self) -> None:
        verdict = coherence(MODERATE_TEXT)
        assert verdict.label == "moderate"
        assert verdict.score == pytest.approx(0.6191, abs=1e-4)
        assert verdict.sentence_count == 5
        assert verdict.content_word_count == 32
        assert verdict.connective_count == 4
        assert verdict.axes["lexical_repeat"] == pytest.approx(1.0)
        assert verdict.axes["connectors"] == pytest.approx(0.5)
        assert verdict.axes["sentence_balance"] == pytest.approx(0.8938, abs=1e-4)
        assert verdict.axes["topic_consistency"] == pytest.approx(0.04)

    def test_breakdown_axes_weights(self) -> None:
        verdict = coherence(MODERATE_TEXT)
        axes = [item.axis for item in verdict.breakdown]
        assert axes == ["lexical_repeat", "connectors", "sentence_balance", "topic_consistency"]
        weights = {item.axis: item.weight for item in verdict.breakdown}
        assert weights == {
            "lexical_repeat": 0.35,
            "connectors": 0.25,
            "sentence_balance": 0.15,
            "topic_consistency": 0.25,
        }
        for item in verdict.breakdown:
            assert isinstance(item, CoherenceBreakdown)
            assert item.contribution == pytest.approx(item.value * item.weight, abs=1e-4)

    def test_weak_fragmented_and_empty(self) -> None:
        verdict = coherence(WEAK_TEXT)
        assert verdict.label == "weak"
        assert verdict.score == pytest.approx(0.3359, abs=1e-4)
        verdict = coherence(FRAGMENTED_TEXT)
        assert verdict.label == "fragmented"
        assert verdict.score == pytest.approx(0.2115, abs=1e-4)
        empty = coherence("")
        assert empty.label == "fragmented"
        assert empty.score == 0.0
        assert empty.breakdown == []
        assert empty.axes == {}
        assert coherence("   ").label == "fragmented"


class TestRQuestionsBasics:
    def test_inversion_recall_after_140_fix(self) -> None:
        # 1.40.0 fix: ألم تروا is now confirmed by any following word.
        result = rquestions(RQ_RICH_TEXT)
        assert result.label == "interrogative-rich"
        assert result.inversion_questions == 2
        assert result.direct_questions == 0
        assert result.question_density == pytest.approx(18.1818, abs=1e-4)
        first, second = result.questions
        assert isinstance(first, RhetoricalQuestion)
        assert (first.text, first.question_type, first.start, first.end) == ("أليس", "inversion", 0, 4)
        assert (second.text, second.question_type, second.start, second.end) == ("ألم تروا", "inversion", 18, 26)

    def test_classic_three_question_text(self) -> None:
        result = rquestions(RQ_CLASSIC_TEXT)
        assert result.inversion_questions == 2
        assert result.direct_questions == 1
        assert len(result.questions) == 3
        assert result.question_density == pytest.approx(33.3333, abs=1e-4)
        assert result.label == "interrogative-rich"

    def test_question_spans_address_source_text(self) -> None:
        result = rquestions(RQ_RICH_TEXT)
        for question in result.questions:
            assert RQ_RICH_TEXT[question.start : question.end] == question.text

    def test_ama_emphasis_particle_not_a_question(self) -> None:
        # أما doubles as the emphasis particle: أما أنت ... is not a question.
        result = rquestions(RQ_AMA_TEXT)
        assert result.inversion_questions == 0
        assert result.label == "plain"

    def test_standalone_head_without_following_word(self) -> None:
        assert rquestions("ألم").inversion_questions == 0

    def test_plain_and_empty(self) -> None:
        result = rquestions(RQ_PLAIN_TEXT)
        assert result.label == "plain"
        assert result.question_density == 0.0
        empty = rquestions("")
        assert empty.label == "plain"
        assert empty.questions == []
        assert rquestions("   ").label == "plain"


class TestQuotationBasics:
    def test_mixed_environments(self) -> None:
        speech = quotation(QUOT_MIXED_TEXT)
        assert speech.label == "quoted"
        assert speech.quotation_ratio == pytest.approx(0.5)
        assert speech.quotation_types == {"standard_quotes": 1, "angle_quotes": 1}
        assert speech.partial_count == 0
        assert speech.word_count == 8
        first, second = speech.spans
        assert isinstance(first, QuotationSpan)
        assert (first.text, first.category, first.start, first.end) == ('"العلم نور"', "standard_quotes", 12, 23)
        assert (second.text, second.category, second.start, second.end) == ("«والعمل قيمة»", "angle_quotes", 33, 46)

    def test_spans_address_source_text(self) -> None:
        speech = quotation(QUOT_MIXED_TEXT)
        for span in speech.spans:
            assert QUOT_MIXED_TEXT[span.start : span.end] == span.text

    def test_partial_environment(self) -> None:
        speech = quotation(QUOT_PARTIAL_TEXT)
        assert speech.label == "partially_quoted"
        assert speech.partial_count == 1
        assert speech.spans == []
        assert speech.quotation_ratio == 0.0

    def test_plain_and_empty(self) -> None:
        speech = quotation(QUOT_PLAIN_TEXT)
        assert speech.label == "plain"
        assert speech.quotation_ratio == 0.0
        assert speech.spans == []
        empty = quotation("")
        assert empty.label == "plain"
        assert empty.word_count == 0
        assert quotation("   ").label == "plain"


class TestDiscourseContract:
    def test_result_identity_with_engine(self) -> None:
        for text in (COHESIVE_TEXT, LOOSE_TEXT, ""):
            assert anaphora(text).to_dict() == analyze_anaphora(text).to_dict()
        for text in (MODERATE_TEXT, WEAK_TEXT, FRAGMENTED_TEXT, ""):
            assert coherence(text).to_dict() == analyze_coherence(text).to_dict()
        for text in (RQ_RICH_TEXT, RQ_CLASSIC_TEXT, RQ_AMA_TEXT, ""):
            assert rquestions(text).to_dict() == analyze_rquestions(text).to_dict()
        for text in (QUOT_MIXED_TEXT, QUOT_PARTIAL_TEXT, QUOT_PLAIN_TEXT, ""):
            assert quotation(text).to_dict() == analyze_quotations(text).to_dict()

    def test_result_is_engine_record(self) -> None:
        assert isinstance(anaphora(COHESIVE_TEXT), AnaphoraResult)
        assert isinstance(anaphora(COHESIVE_TEXT), _EngineAnaphoraResult)
        assert isinstance(coherence(MODERATE_TEXT), CoherenceScore)
        assert isinstance(coherence(MODERATE_TEXT), _EngineCoherenceScore)
        assert isinstance(rquestions(RQ_RICH_TEXT), RhetoricalQuestionsResult)
        assert isinstance(rquestions(RQ_RICH_TEXT), _EngineRhetoricalQuestionsResult)
        assert isinstance(quotation(QUOT_MIXED_TEXT), QuotationResult)
        assert isinstance(quotation(QUOT_MIXED_TEXT), _EngineQuotationResult)

    def test_deterministic_repeat_calls(self) -> None:
        cases = (
            (anaphora, COHESIVE_TEXT),
            (coherence, MODERATE_TEXT),
            (rquestions, RQ_RICH_TEXT),
            (quotation, QUOT_MIXED_TEXT),
        )
        for function, text in cases:
            first = function(text).to_dict()
            for _ in range(3):
                assert function(text).to_dict() == first

    def test_to_dict_keys_match_cli_json(self) -> None:
        assert set(anaphora(COHESIVE_TEXT).to_dict().keys()) == {
            "attached_pronouns",
            "independent_pronouns",
            "demonstratives",
            "relative_references",
            "lexical_rementions",
            "reference_density",
            "cohesion_score",
            "word_count",
            "sentence_count",
            "label",
        }
        assert set(coherence(MODERATE_TEXT).to_dict().keys()) == {
            "text",
            "score",
            "label",
            "sentence_count",
            "content_word_count",
            "connective_count",
            "breakdown",
            "axes",
        }
        assert set(rquestions(RQ_RICH_TEXT).to_dict().keys()) == {
            "questions",
            "inversion_questions",
            "direct_questions",
            "rhetorical_markers",
            "question_density",
            "label",
        }
        assert set(quotation(QUOT_MIXED_TEXT).to_dict().keys()) == {
            "quotation_ratio",
            "quotation_types",
            "spans",
            "partial_count",
            "word_count",
            "label",
        }

    def test_to_json_roundtrip(self) -> None:
        payload = json.loads(anaphora(COHESIVE_TEXT).to_json())
        assert payload["label"] == "tightly-cohesive"
        assert payload["attached_pronouns"][0]["text"] == "مقالته"
        payload = json.loads(coherence(MODERATE_TEXT).to_json())
        assert payload["score"] == pytest.approx(0.6191, abs=1e-4)
        assert payload["axes"]["lexical_repeat"] == 1.0
        payload = json.loads(rquestions(RQ_RICH_TEXT).to_json())
        assert payload["questions"][1]["text"] == "ألم تروا"
        payload = json.loads(quotation(QUOT_MIXED_TEXT).to_json())
        assert payload["spans"][1]["text"] == "«والعمل قيمة»"

    def test_batch_consistency(self) -> None:
        from aranorm.analysis.anaphora_analyzer import AnaphoraAnalyzer
        from aranorm.analysis.quotation_analyzer import QuotationAnalyzer
        from aranorm.analysis.rhetorical_question_analyzer import RhetoricalQuestionAnalyzer

        batch = AnaphoraAnalyzer().analyze_batch([COHESIVE_TEXT, LOOSE_TEXT])
        assert batch[0].to_dict() == anaphora(COHESIVE_TEXT).to_dict()
        assert batch[1].to_dict() == anaphora(LOOSE_TEXT).to_dict()
        batch = RhetoricalQuestionAnalyzer().analyze_batch([RQ_RICH_TEXT, RQ_PLAIN_TEXT])
        assert batch[0].to_dict() == rquestions(RQ_RICH_TEXT).to_dict()
        assert batch[1].to_dict() == rquestions(RQ_PLAIN_TEXT).to_dict()
        batch = QuotationAnalyzer().analyze_batch([QUOT_MIXED_TEXT, QUOT_PLAIN_TEXT])
        assert batch[0].to_dict() == quotation(QUOT_MIXED_TEXT).to_dict()
        assert batch[1].to_dict() == quotation(QUOT_PLAIN_TEXT).to_dict()


class TestDiscourseCliZeroDrift:
    def test_anaphora_cli_json_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=COHESIVE_TEXT, file=None, json=True)
        assert _cmd_anaphora(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == anaphora(COHESIVE_TEXT).to_dict()

    def test_anaphora_cli_human_matches_surface_label(self, capsys) -> None:
        args = argparse.Namespace(text=COHESIVE_TEXT, file=None, json=False)
        assert _cmd_anaphora(args) == 0
        output = capsys.readouterr().out
        assert "Label        : tightly-cohesive" in output
        assert "Cohesion     : 0.6500" in output

    def test_coherence_cli_json_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=MODERATE_TEXT, file=None, json=True)
        assert _cmd_coherence(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == coherence(MODERATE_TEXT).to_dict()

    def test_coherence_cli_human_matches_surface_label(self, capsys) -> None:
        args = argparse.Namespace(text=MODERATE_TEXT, file=None, json=False)
        assert _cmd_coherence(args) == 0
        output = capsys.readouterr().out
        assert "Score      : 0.6191 (moderate)" in output
        assert "Connectives: 4" in output

    def test_rquestions_cli_json_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=RQ_RICH_TEXT, file=None, json=True)
        assert _cmd_rquestions(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == rquestions(RQ_RICH_TEXT).to_dict()

    def test_rquestions_cli_human_matches_surface_label(self, capsys) -> None:
        args = argparse.Namespace(text=RQ_RICH_TEXT, file=None, json=False)
        assert _cmd_rquestions(args) == 0
        output = capsys.readouterr().out
        assert "Questions    : 2 (interrogative-rich)" in output
        assert "Density      : 18.1818 per 100 words" in output

    def test_quotation_cli_json_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=QUOT_MIXED_TEXT, file=None, json=True)
        assert _cmd_quotation(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == quotation(QUOT_MIXED_TEXT).to_dict()

    def test_quotation_cli_human_matches_surface_label(self, capsys) -> None:
        args = argparse.Namespace(text=QUOT_MIXED_TEXT, file=None, json=False)
        assert _cmd_quotation(args) == 0
        output = capsys.readouterr().out
        assert "Quotation    : 0.5000 (quoted)" in output
        assert "Partial      : 0" in output

    def test_cli_file_input(self, capsys, tmp_path) -> None:
        path = tmp_path / "sample.txt"
        path.write_text(COHESIVE_TEXT, encoding="utf-8")
        args = argparse.Namespace(text=None, file=str(path), json=True)
        assert _cmd_anaphora(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == anaphora(COHESIVE_TEXT).to_dict()

    def test_cli_missing_file_returns_one(self, capsys) -> None:
        args = argparse.Namespace(text=None, file="/nonexistent/sample.txt", json=False)
        assert _cmd_anaphora(args) == 1
        assert _cmd_coherence(args) == 1
        assert _cmd_rquestions(args) == 1
        assert _cmd_quotation(args) == 1
        assert "file not found" in capsys.readouterr().err


class TestDiscourseExports:
    def test_exported_at_top_level(self) -> None:
        names = (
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
        )
        for name in names:
            assert hasattr(aranorm, name)
            assert name in aranorm.__all__
        assert aranorm.anaphora is anaphora
        assert aranorm.anaphora is _surface_anaphora
        assert aranorm.coherence is coherence
        assert aranorm.coherence is _surface_coherence
        assert aranorm.rquestions is rquestions
        assert aranorm.rquestions is _surface_rquestions
        assert aranorm.quotation is quotation
        assert aranorm.quotation is _surface_quotation
        assert len(aranorm.__all__) == 240

    def test_capability_manifest_section(self) -> None:
        manifest = aranorm.capabilities().to_dict()
        section = manifest["discourse"]
        assert section["functions"] == ["anaphora", "coherence", "rquestions", "quotation"]
        assert section["anaphora_labels"] == ["tightly-cohesive", "moderate", "loose"]
        assert section["coherence_labels"] == ["strong", "moderate", "weak", "fragmented"]
        assert section["rquestions_labels"] == ["interrogative-rich", "moderate", "plain"]
        assert section["quotation_labels"] == ["quoted", "partially_quoted", "plain"]
        assert section["deterministic"] is True
        assert manifest["counts"]["public_exports"] == 240


class TestDiscourseValidation:
    def test_non_str_raises_invalid_text(self) -> None:
        for function in (anaphora, coherence, rquestions, quotation):
            with pytest.raises(InvalidTextError):
                function(12345)  # type: ignore[arg-type]
            with pytest.raises(InvalidTextError):
                function(None)  # type: ignore[arg-type]
            with pytest.raises(InvalidTextError):
                function(["العلم"])  # type: ignore[arg-type]
