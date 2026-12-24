"""Unit tests for the one-call text-metrics surface (since 1.42.0).

Every expected value below was captured from a real execution against the
package before being locked here (the strict docs-truthfulness rule).
The surface wires four existing engines into one-call top-level functions
— ``profile``, ``quality``, ``wordfreq``, ``idioms`` — and reroutes the
``textprofile``/``quality``/``freqprofile``/``idioms`` CLI handlers through
the same surfaces (zero drift: one implementation, three entry points).

1.42.0 also ships one real engine fix: ``IdiomAnalysisResult.unique_idioms``
was built from a bare set whose salted iteration order varied across
processes — the same determinism-bug family fixed for figures in 1.38.0.
It is now ordered by first occurrence (``dict.fromkeys``), restoring the
determinism contract for every consumer (tests, docs, JSON pipelines).
"""

import argparse
import json

import pytest

import aranorm
from aranorm import (
    ComponentScore,
    FrequencyEntry,
    IdiomAnalysisResult,
    IdiomSpan,
    InvalidTextError,
    ProfilerInsight,
    ProfilerResult,
    TextQualityScore,
    WordFrequencyResult,
    idioms,
    profile,
    quality,
    wordfreq,
)
from aranorm.analysis.idiom_analyzer import IdiomAnalysisResult as _EngineIdiomResult
from aranorm.analysis.idiom_analyzer import analyze_idioms
from aranorm.analysis.profiler import AnalysisProfiler, ProfilerResult as _EngineProfilerResult
from aranorm.analysis.profiler import analyze_profile
from aranorm.analysis.quality_score import TextQualityScore as _EngineQualityResult
from aranorm.analysis.quality_score import analyze_quality
from aranorm.analysis.word_frequency import WordFrequencyProfiler, WordFrequencyResult as _EngineFreqResult
from aranorm.analysis.word_frequency import analyze_word_frequency
from aranorm.cli import _cmd_freqprofile, _cmd_idioms, _cmd_quality, _cmd_textprofile
from aranorm.textmetrics import idioms as _surface_idioms
from aranorm.textmetrics import profile as _surface_profile
from aranorm.textmetrics import quality as _surface_quality
from aranorm.textmetrics import wordfreq as _surface_wordfreq

# Real texts (outputs captured by execution, 1.42.0).
PROFILE_TEXT = "شكراً لك على المساعدة السريعة. لكن هناك مشكلة صغيرة في التوقيت."
GOOD_QUALITY_TEXT = "هذا نص عربي خالٍ من الأخطاء الإملائية، مكتوب بجُمل قصيرة واضحة ومرتبة."
SIMPLE_QUALITY_TEXT = "نص عربي جيد."
FREQ_TEXT = "العلم نور والعلم حياة. العلم يرفع صاحبه."
IDIOM_TEXT = "إن شاء الله سافر غداً على أي حال"


class TestProfileBasics:
    def test_full_profile(self) -> None:
        report = profile(PROFILE_TEXT)
        assert isinstance(report, ProfilerResult)
        assert len(report.axes) == 22
        assert report.axes["sentiment"]["label"] == "positive"
        assert report.axes["coherence"]["label"] == "fragmented"
        assert report.axes["quality"]["label"] == "good"
        assert report.axes["style"]["label"] == "digital"
        assert report.axes["loanwords"]["label"] == "pure_arabic"
        assert report.axes["root_density"]["label"] == "root_rich"
        assert report.axes["wordplay"]["label"] == "literal"
        assert report.text == PROFILE_TEXT

    def test_cross_signal_insights(self) -> None:
        report = profile(PROFILE_TEXT)
        assert len(report.insights) == 4
        assert all(isinstance(insight, ProfilerInsight) for insight in report.insights)
        assert [insight.rule for insight in report.insights] == [
            "positive_fragmented",
            "root_rich",
            "loose_cohesion",
            "wordplay_present",
        ]
        assert report.insights[0].message == "النص إيجابي عاطفياً لكن بنيته متقطعة وغير متماسكة."
        assert report.insights[1].message == "النص يوظف تنوعًا جذريًا واسعًا — معجم لغوي ثري."

    def test_axis_selection_still_available(self) -> None:
        # the --axes CLI option keeps its engine path; subset output must
        # stay a valid subset of the full profile
        full = profile(PROFILE_TEXT)
        partial = AnalysisProfiler(axes=["sentiment"]).profile(PROFILE_TEXT)
        assert set(partial.axes) == {"sentiment"}
        assert partial.axes["sentiment"] == full.axes["sentiment"]

    def test_empty_input(self) -> None:
        empty = profile("")
        assert len(empty.axes) == 22
        assert empty.insights == [] or isinstance(empty.insights, list)
        assert profile("   ").axes.keys() == profile("").axes.keys()


class TestQualityBasics:
    def test_good_text_verdict(self) -> None:
        verdict = quality(GOOD_QUALITY_TEXT)
        assert isinstance(verdict, TextQualityScore)
        assert verdict.score == 85.4
        assert verdict.label == "good"
        assert verdict.analyzed_text_length == len(GOOD_QUALITY_TEXT)
        assert [component.name for component in verdict.components] == [
            "spelling",
            "consistency",
            "lexical_balance",
            "readability",
            "diacritics",
            "rhetorical_richness",
            "structural_balance",
            "rhetorical_depth",
        ]
        assert verdict.components[0].score == 100.0
        assert verdict.components[0].weight == pytest.approx(0.26)
        assert verdict.components[0].issues == []

    def test_labels_and_weights_cover_composite(self) -> None:
        verdict = quality(GOOD_QUALITY_TEXT)
        assert all(isinstance(component, ComponentScore) for component in verdict.components)
        weights = {component.name: component.weight for component in verdict.components}
        assert pytest.approx(sum(weights.values()), abs=1e-9) == 1.0
        composite = sum(component.score * component.weight for component in verdict.components)
        assert pytest.approx(composite, abs=0.01) == verdict.score
        assert verdict.label == "good"

    def test_issues_and_suggestions(self) -> None:
        verdict = quality(GOOD_QUALITY_TEXT)
        assert verdict.issues == ["Some quality components scored below 75."]
        assert verdict.suggestions[0] == "Text is unusually dense — consider simplifying."
        assert verdict.summary().startswith("Quality: 85.4/100 (good)")

    def test_simple_and_empty_inputs(self) -> None:
        simple = quality(SIMPLE_QUALITY_TEXT)
        assert (simple.score, simple.label) == (80.3, "good")
        empty = quality("")
        assert (empty.score, empty.label) == (81.28, "good")
        assert quality("   ").analyzed_text_length == 3


class TestWordfreqBasics:
    def test_frequency_table(self) -> None:
        freq = wordfreq(FREQ_TEXT)
        assert isinstance(freq, WordFrequencyResult)
        assert (freq.total_tokens, freq.unique_types) == (7, 6)
        assert isinstance(freq.frequency_table[0], FrequencyEntry)
        assert (freq.frequency_table[0].word, freq.frequency_table[0].count, freq.frequency_table[0].rank) == (
            "العلم",
            2,
            1,
        )
        assert freq.frequency_table[0].relative_frequency == pytest.approx(2 / 7, abs=1e-4)
        assert freq.type_token_ratio == pytest.approx(0.8571, abs=1e-4)
        assert freq.lexical_density == pytest.approx(1.0)
        assert freq.zipf_exponent == pytest.approx(0.3462, abs=1e-4)
        assert freq.top_n == 10

    def test_top_n_is_respected(self) -> None:
        freq = wordfreq(FREQ_TEXT, top_n=2)
        assert freq.top_n == 2
        assert len(freq.frequency_table) <= 2
        assert freq.frequency_table[0].word == "العلم"

    def test_empty_input(self) -> None:
        empty = wordfreq("")
        assert (empty.total_tokens, empty.unique_types) == (0, 0)
        assert empty.frequency_table == []
        assert empty.type_token_ratio == 0.0
        assert empty.zipf_exponent is None
        assert wordfreq("   ").total_tokens == 0


class TestIdiomsBasics:
    def test_idiom_detection_with_offsets(self) -> None:
        found = idioms(IDIOM_TEXT)
        assert isinstance(found, IdiomAnalysisResult)
        assert found.idiom_count == 2
        assert isinstance(found.idioms[0], IdiomSpan)
        assert (found.idioms[0].text, found.idioms[0].canonical, found.idioms[0].category) == (
            "إن شاء الله",
            "إن شاء الله",
            "دعاء",
        )
        assert (found.idioms[0].start, found.idioms[0].end) == (0, 11)
        assert IDIOM_TEXT[found.idioms[0].start : found.idioms[0].end] == found.idioms[0].text
        assert (found.idioms[1].text, found.idioms[1].category, found.idioms[1].start, found.idioms[1].end) == (
            "على أي حال",
            "استدراك",
            22,
            32,
        )
        assert IDIOM_TEXT[found.idioms[1].start : found.idioms[1].end] == found.idioms[1].text
        # 1.42.0 engine fix: unique_idioms is first-occurrence ordered (the
        # salted-set order it shipped with varied across processes).
        assert found.unique_idioms == ["إن شاء الله", "على أي حال"]

    def test_unique_idioms_first_occurrence_contract(self) -> None:
        text = "انشاء الله سنتقابل مرة أخرى على أي حال"
        found = idioms(text)
        first_occurrence = list(dict.fromkeys(span.canonical for span in found.idioms))
        assert found.unique_idioms == first_occurrence == ["إن شاء الله", "مرة أخرى", "على أي حال"]

    def test_unique_idioms_deterministic_across_processes(self) -> None:
        # the pre-fix bug was a cross-process salted set order; prove the
        # fix with three fresh interpreters
        import subprocess
        import sys

        code = (
            "from aranorm.analysis.idiom_analyzer import IdiomAnalyzer;"
            "print(IdiomAnalyzer().analyze('انشاء الله سنتقابل مرة أخرى على أي حال')"
            ".unique_idioms)"
        )
        outputs = {
            subprocess.run([sys.executable, "-c", code], capture_output=True, text=True).stdout.strip()
            for _ in range(3)
        }
        assert len(outputs) == 1
        assert outputs.pop() == "['إن شاء الله', 'مرة أخرى', 'على أي حال']"

    def test_by_category_groups_spans(self) -> None:
        found = idioms(IDIOM_TEXT)
        assert set(found.by_category) == {"دعاء", "استدراك"}
        assert found.by_category["دعاء"][0].canonical == "إن شاء الله"

    def test_plain_and_empty_inputs(self) -> None:
        plain = idioms("العلم نور والعمل قيمة")
        assert plain.idiom_count == 0
        assert plain.idioms == []
        assert plain.unique_idioms == []
        assert idioms("").idiom_count == 0
        assert idioms("   ").idiom_count == 0


class TestTextMetricsContract:
    def test_result_identity_with_engine(self) -> None:
        for text in (PROFILE_TEXT, ""):
            assert profile(text).to_dict() == analyze_profile(text).to_dict()
        for text in (GOOD_QUALITY_TEXT, SIMPLE_QUALITY_TEXT, ""):
            assert quality(text).to_dict() == analyze_quality(text).to_dict()
        # same top_n -> identical payload (the engine wrapper defaults to 20,
        # the surface and the CLI default to 10)
        for text in (FREQ_TEXT, ""):
            assert wordfreq(text).to_dict() == WordFrequencyProfiler(top_n=10).profile(text).to_dict()
            assert wordfreq(text, top_n=20).to_dict() == analyze_word_frequency(text).to_dict()
        for text in (IDIOM_TEXT, ""):
            assert idioms(text).to_dict() == analyze_idioms(text).to_dict()

    def test_result_is_engine_record(self) -> None:
        assert isinstance(profile(PROFILE_TEXT), _EngineProfilerResult)
        assert isinstance(quality(GOOD_QUALITY_TEXT), _EngineQualityResult)
        assert isinstance(wordfreq(FREQ_TEXT), _EngineFreqResult)
        assert isinstance(idioms(IDIOM_TEXT), _EngineIdiomResult)

    def test_deterministic_repeat_calls(self) -> None:
        cases = (
            (profile, PROFILE_TEXT),
            (quality, GOOD_QUALITY_TEXT),
            (wordfreq, FREQ_TEXT),
            (idioms, IDIOM_TEXT),
        )
        for function, text in cases:
            first = function(text).to_dict()
            for _ in range(3):
                assert function(text).to_dict() == first

    def test_to_dict_keys_match_engine_json(self) -> None:
        assert set(profile(PROFILE_TEXT).to_dict().keys()) == {"text", "axes", "insights"}
        assert set(quality(GOOD_QUALITY_TEXT).to_dict().keys()) == {
            "score",
            "label",
            "components",
            "issues",
            "suggestions",
            "analyzed_text_length",
        }
        assert set(wordfreq(FREQ_TEXT).to_dict().keys()) == {
            "original_text",
            "total_tokens",
            "unique_types",
            "frequency_table",
            "type_token_ratio",
            "corrected_ttr",
            "root_ttr",
            "lexical_density",
            "zipf_exponent",
            "top_n",
        }
        assert set(idioms(IDIOM_TEXT).to_dict().keys()) == {
            "original_text",
            "idioms",
            "idiom_count",
            "by_category",
            "unique_idioms",
        }

    def test_to_json_roundtrip(self) -> None:
        payload = json.loads(profile(PROFILE_TEXT).to_json())
        assert len(payload["axes"]) == 22
        assert payload["axes"]["sentiment"]["label"] == "positive"
        payload = json.loads(quality(GOOD_QUALITY_TEXT).to_json())
        assert payload["score"] == 85.4
        assert payload["components"][0]["name"] == "spelling"
        payload = json.loads(wordfreq(FREQ_TEXT).to_json())
        assert payload["frequency_table"][0]["word"] == "العلم"
        payload = json.loads(idioms(IDIOM_TEXT).to_json())
        assert payload["idioms"][0]["category"] == "دعاء"

    def test_batch_consistency(self) -> None:
        batch = AnalysisProfiler().profile_batch([PROFILE_TEXT, SIMPLE_QUALITY_TEXT])
        assert batch[0].to_dict() == profile(PROFILE_TEXT).to_dict()
        assert batch[1].to_dict() == profile(SIMPLE_QUALITY_TEXT).to_dict()


class TestTextMetricsCliZeroDrift:
    def test_textprofile_cli_json_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=PROFILE_TEXT, file=None, axes=None, json=True)
        assert _cmd_textprofile(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == profile(PROFILE_TEXT).to_dict()

    def test_textprofile_cli_human_matches_surface_labels(self, capsys) -> None:
        args = argparse.Namespace(text=PROFILE_TEXT, file=None, axes=None, json=False)
        assert _cmd_textprofile(args) == 0
        output = capsys.readouterr().out
        assert "sentiment        positive" in output
        assert "[root_rich]" in output

    def test_textprofile_cli_axes_keeps_engine_path(self, capsys) -> None:
        args = argparse.Namespace(text=PROFILE_TEXT, file=None, axes=["sentiment"], json=True)
        assert _cmd_textprofile(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert set(payload["axes"]) == {"sentiment"}

    def test_quality_cli_json_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=SIMPLE_QUALITY_TEXT, file=None, json=True)
        assert _cmd_quality(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == quality(SIMPLE_QUALITY_TEXT).to_dict()

    def test_quality_cli_human_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=SIMPLE_QUALITY_TEXT, file=None, json=False)
        assert _cmd_quality(args) == 0
        output = capsys.readouterr().out
        assert "Quality score : 80.3/100 (good)" in output
        assert "spelling" in output

    def test_freqprofile_cli_json_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=FREQ_TEXT, file=None, top_n=3, json=True)
        assert _cmd_freqprofile(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == wordfreq(FREQ_TEXT, top_n=3).to_dict()

    def test_freqprofile_cli_human_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=FREQ_TEXT, file=None, top_n=3, json=False)
        assert _cmd_freqprofile(args) == 0
        output = capsys.readouterr().out
        assert "Tokens         : 7" in output
        assert "#1   العلم" in output

    def test_idioms_cli_json_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=IDIOM_TEXT, file=None, json=True)
        assert _cmd_idioms(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == idioms(IDIOM_TEXT).to_dict()

    def test_idioms_cli_human_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=IDIOM_TEXT, file=None, json=False)
        assert _cmd_idioms(args) == 0
        output = capsys.readouterr().out
        assert "Idioms found : 2 (2 unique)" in output
        assert "[دعاء] إن شاء الله -> إن شاء الله (0:11)" in output

    def test_cli_file_input(self, capsys, tmp_path) -> None:
        path = tmp_path / "sample.txt"
        path.write_text(IDIOM_TEXT, encoding="utf-8")
        args = argparse.Namespace(text=None, file=str(path), json=True)
        assert _cmd_idioms(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == idioms(IDIOM_TEXT).to_dict()

    def test_cli_missing_file_returns_one(self, capsys) -> None:
        args = argparse.Namespace(text=None, file="/nonexistent/sample.txt", json=False)
        assert _cmd_textprofile(args) == 1
        assert _cmd_quality(args) == 1
        assert _cmd_freqprofile(args) == 1
        assert _cmd_idioms(args) == 1
        assert "file not found" in capsys.readouterr().err


class TestTextMetricsExports:
    def test_exported_at_top_level(self) -> None:
        names = (
            "profile",
            "ProfilerResult",
            "ProfilerInsight",
            "quality",
            "TextQualityScore",
            "ComponentScore",
            "wordfreq",
            "WordFrequencyResult",
            "FrequencyEntry",
            "idioms",
            "IdiomAnalysisResult",
            "IdiomSpan",
        )
        for name in names:
            assert hasattr(aranorm, name)
            assert name in aranorm.__all__
        assert aranorm.profile is profile
        assert aranorm.profile is _surface_profile
        assert aranorm.quality is quality
        assert aranorm.quality is _surface_quality
        assert aranorm.wordfreq is wordfreq
        assert aranorm.wordfreq is _surface_wordfreq
        assert aranorm.idioms is idioms
        assert aranorm.idioms is _surface_idioms
        assert len(aranorm.__all__) == 325

    def test_capability_manifest_section(self) -> None:
        manifest = aranorm.capabilities().to_dict()
        section = manifest["textmetrics"]
        assert section["functions"] == ["profile", "quality", "wordfreq", "idioms"]
        assert section["profile_axes"] == 22
        assert section["quality_labels"] == ["excellent", "good", "fair", "poor"]
        assert section["diversity_metrics"] == [
            "type_token_ratio",
            "corrected_ttr",
            "root_ttr",
            "lexical_density",
            "zipf_exponent",
        ]
        assert section["deterministic"] is True
        assert section["offset_addressable"] is True
        assert manifest["counts"]["public_exports"] == 325


class TestTextMetricsValidation:
    def test_non_str_raises_invalid_text(self) -> None:
        for function in (profile, quality, wordfreq, idioms):
            with pytest.raises(InvalidTextError):
                function(12345)  # type: ignore[arg-type]
            with pytest.raises(InvalidTextError):
                function(None)  # type: ignore[arg-type]
            with pytest.raises(InvalidTextError):
                function(["العلم نور"])  # type: ignore[arg-type]
