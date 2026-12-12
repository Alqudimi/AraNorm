"""Unit tests for the one-call diagnosis surface (since 1.27.0).

Every expected value below was captured from a real execution against the
package before being locked here (the strict docs-truthfulness rule).
"""

import argparse
import json
from unittest import mock

import pytest

from aranorm import DiagnoseResult, Finding, InvalidTextError, diagnose, normalize
from aranorm.cli import _cmd_diagnose, main


def _namespace(**kwargs):
    """Build an argparse.Namespace for the diagnose handler."""
    defaults = {"text": "", "file": None, "json": False}
    defaults.update(kwargs)
    return argparse.Namespace(**defaults)


# Real outputs captured by execution (1.27.0).
MESSY = "أهـــلاً شلونك حبيبي؟ 😊"
ARABIZI_OK = "أهلاً 7abibi شلونك"
ARABIZI_PARTIAL = "أهلاً شلونك 2na bsokra حبيبي"
VARIANTS = "أإآٱ ى ؤئ"
KITCHEN_SINK = "وااااو رائع!!!!! شكراً 😄 https://t.co/xyz @admin #ممتاز"


def _kinds(result):
    """Finding kinds in presentation order."""
    return [f.kind for f in result.findings]


def _apply(result, text):
    """Apply the recommendation and re-diagnose the output."""
    out = normalize(text, preset=result.recommended_preset, **result.recommended_overrides)
    return out, diagnose(out)


class TestDetectionBasics:
    def test_returns_diagnose_result(self) -> None:
        assert isinstance(diagnose(MESSY), DiagnoseResult)

    def test_messy_text_kinds_real_output(self) -> None:
        assert _kinds(diagnose(MESSY)) == ["diacritics", "tatweel", "alef_variants", "emojis"]

    def test_messy_text_counts_real_output(self) -> None:
        result = diagnose(MESSY)
        assert [f.count for f in result.findings] == [1, 3, 1, 1]

    def test_messy_text_recommendation_real_output(self) -> None:
        result = diagnose(MESSY)
        assert result.recommended_preset == "standard"
        assert result.recommended_overrides == {"clean_emojis": True}
        assert result.recommendation == 'normalize(text, preset="standard", clean_emojis=True)'
        assert result.recommendation_verified is True
        assert result.is_clean is False
        assert result.has_arabic is True

    def test_messy_text_examples_real_output(self) -> None:
        result = diagnose(MESSY)
        assert result.findings[0].example == "أهـــلاً شلونك حبي"
        assert result.findings[1].example == "أهـــلاً شلون"
        assert result.findings[2].example == "أهـــلاً شل"
        assert result.findings[3].example == "نك حبيبي؟ 😊"

    def test_has_arabic_false_for_latin(self) -> None:
        assert diagnose("hello world").has_arabic is False

    def test_has_arabic_true_for_arabic(self) -> None:
        assert diagnose("مرحبا").has_arabic is True


class TestFindingKinds:
    def test_diacritics_real_output(self) -> None:
        result = diagnose("مَرْحَبًا بالعَالَم")
        assert result.findings[0].kind == "diacritics"
        assert result.findings[0].count == 6
        assert result.findings[0].remedy == "preset=standard"

    def test_tatweel_excluded_from_repeated_chars(self) -> None:
        # A tatweel run is its own finding and must not trigger deep.
        result = diagnose(MESSY)
        assert "repeated_chars" not in _kinds(result)
        assert result.recommended_preset == "standard"

    def test_alef_variants_real_output(self) -> None:
        result = diagnose("أهلاً بالعالم")
        assert _kinds(result) == ["diacritics", "alef_variants"]
        assert result.findings[1].count == 1

    def test_hamza_carriers_real_output(self) -> None:
        result = diagnose("مؤمن ورقة")
        assert _kinds(result) == ["hamza_carriers", "taa_marbuta"]
        assert result.findings[0].count == 1
        assert result.findings[0].fixable is True
        assert result.findings[1].fixable is False

    def test_alef_maqsura_real_output(self) -> None:
        result = diagnose("رأى العلياء")
        kinds = _kinds(result)
        assert "alef_maqsura" in kinds
        maqsura = result.findings[kinds.index("alef_maqsura")]
        assert maqsura.count == 1

    def test_non_ascii_digits_real_output(self) -> None:
        result = diagnose("السعر ١٥٠ ريالاً")
        kinds = _kinds(result)
        assert "non_ascii_digits" in kinds
        digits = result.findings[kinds.index("non_ascii_digits")]
        assert digits.count == 3
        assert digits.remedy == "preset=standard"

    def test_presentation_forms_real_output(self) -> None:
        result = diagnose("ﷲ أكبر ٱلله")
        kinds = _kinds(result)
        assert "presentation_forms" in kinds
        assert result.findings[kinds.index("presentation_forms")].count == 1

    def test_repeated_chars_real_output(self) -> None:
        result = diagnose("تووووووب جداً!!!!")
        kinds = _kinds(result)
        assert "repeated_chars" in kinds
        repeats = result.findings[kinds.index("repeated_chars")]
        assert repeats.count == 2
        assert repeats.remedy == "preset=deep"

    def test_repeated_punctuation_real_output(self) -> None:
        result = diagnose("رائع!!!! جداً؟؟")
        kinds = _kinds(result)
        assert "repeated_punctuation" in kinds
        punct = result.findings[kinds.index("repeated_punctuation")]
        assert punct.count == 2
        assert punct.remedy == "remove_extra_punctuation=True"

    def test_urls_and_emails_real_output(self) -> None:
        result = diagnose("زوروا https://example.com أو راسلونا info@example.com")
        kinds = _kinds(result)
        assert "urls" in kinds and "emails" in kinds
        # Latin tokens inside URLs/emails are owned by their own findings.
        assert "arabizi" not in kinds

    def test_html_real_output(self) -> None:
        result = diagnose("<p>نص</p>")
        assert _kinds(result) == ["html"]
        assert result.findings[0].count == 2

    def test_mentions_and_hashtags_real_output(self) -> None:
        result = diagnose("تابعنا @user7 على #الأخبار اليوم")
        kinds = _kinds(result)
        assert "mentions" in kinds and "hashtags" in kinds
        assert "arabizi" not in kinds
        assert result.recommended_overrides == {"clean_mentions": True, "clean_hashtags": True}

    def test_emojis_real_output(self) -> None:
        result = diagnose("شكرا 😀 لكم")
        assert _kinds(result) == ["emojis"]
        assert result.findings[0].remedy == "clean_emojis=True"

    def test_arabizi_real_output(self) -> None:
        result = diagnose(ARABIZI_OK)
        kinds = _kinds(result)
        assert "arabizi" in kinds
        arabizi = result.findings[kinds.index("arabizi")]
        assert arabizi.count == 1
        assert arabizi.example == "7abibi"
        assert arabizi.remedy == "handle_arabizi=True"

    def test_arabizi_excludes_ascii_digits(self) -> None:
        # Pure ASCII digits in Arabic text are not Arabizi tokens.
        assert "arabizi" not in _kinds(diagnose("السعر 15 ريال"))

    def test_extra_whitespace_real_output(self) -> None:
        result = diagnose("نص  فيه    مسافات")
        assert _kinds(result) == ["extra_whitespace"]
        assert result.findings[0].count == 2

    def test_extra_whitespace_newline_and_tab(self) -> None:
        result = diagnose("سطر اول\nسطر ثان")
        assert _kinds(result) == ["extra_whitespace"]

    def test_finding_dataclass_fields(self) -> None:
        finding = diagnose("شكرا 😀 لكم").findings[0]
        assert isinstance(finding, Finding)
        assert finding.kind == "emojis"
        assert finding.fixable is True
        assert finding.count == 1
        assert finding.example == "شكرا 😀 لكم"
        assert finding.detail.startswith("1 emoji/pictograph code point(s)")
        assert finding.remedy == "clean_emojis=True"


class TestInformationalFindings:
    def test_taa_marbuta_informational_real_output(self) -> None:
        result = diagnose("جميلة المدينة")
        assert _kinds(result) == ["taa_marbuta"]
        assert result.findings[0].fixable is False
        assert result.findings[0].count == 2
        assert result.findings[0].remedy == ""
        assert result.is_clean is True
        assert result.recommendation == "text is already clean — no normalization changes flagged"

    def test_latin_only_informational(self) -> None:
        result = diagnose("hello world 123")
        assert _kinds(result) == ["latin_only"]
        assert result.findings[0].fixable is False
        assert result.findings[0].count == 10
        assert result.is_clean is True

    def test_empty_string(self) -> None:
        result = diagnose("")
        assert _kinds(result) == ["empty"]
        assert result.findings[0].fixable is False
        assert result.is_clean is True
        assert result.has_arabic is False
        assert result.recommendation == "nothing to process — the text is empty"

    def test_whitespace_only(self) -> None:
        result = diagnose("   ")
        assert _kinds(result) == ["empty"]
        assert result.is_clean is True

    def test_digits_only_has_no_findings(self) -> None:
        result = diagnose("123")
        assert result.findings == ()
        assert result.is_clean is True

    def test_clean_text(self) -> None:
        result = diagnose("نص نظيف تماما")
        assert result.findings == ()
        assert result.is_clean is True
        assert result.recommended_preset == "standard"
        assert result.recommended_overrides == {}

    def test_ascii_digits_in_arabic_are_clean(self) -> None:
        result = diagnose("السعر 15 ريال")
        assert result.findings == ()
        assert result.is_clean is True


class TestRecommendationContract:
    """The diagnose → normalize → re-diagnose loop is verified per call."""

    def test_contract_diacritics(self) -> None:
        result = diagnose("مَرْحَبًا بالعَالَم")
        out, re_check = _apply(result, "مَرْحَبًا بالعَالَم")
        assert out == "مرحبا بالعالم"
        assert re_check.is_clean is True
        assert result.recommendation_verified is True

    def test_contract_digits_real_output(self) -> None:
        result = diagnose("السعر ١٥٠ ريالاً")
        out, re_check = _apply(result, "السعر ١٥٠ ريالاً")
        assert out == "السعر 150 ريالا"
        assert re_check.is_clean is True

    def test_contract_ligature_real_output(self) -> None:
        result = diagnose("ﷲ أكبر ٱلله")
        out, re_check = _apply(result, "ﷲ أكبر ٱلله")
        assert out == "الله اكبر الله"
        assert re_check.is_clean is True

    def test_contract_repeat_real_output(self) -> None:
        result = diagnose("تووووووب جداً!!!!")
        out, re_check = _apply(result, "تووووووب جداً!!!!")
        assert out == "تووب جدا!"
        assert re_check.is_clean is True
        assert result.recommended_preset == "deep"
        assert result.recommended_overrides == {"remove_extra_punctuation": True}

    def test_contract_arabizi_real_output(self) -> None:
        result = diagnose(ARABIZI_OK)
        out, re_check = _apply(result, ARABIZI_OK)
        assert out == "اهلا حابيبي شلونك"
        assert re_check.is_clean is True

    def test_contract_social_real_output(self) -> None:
        result = diagnose("تابعنا @user7 على #الأخبار اليوم")
        out, re_check = _apply(result, "تابعنا @user7 على #الأخبار اليوم")
        assert out == "تابعنا علي الاخبار اليوم"
        assert re_check.is_clean is True

    def test_contract_kitchen_sink_real_output(self) -> None:
        result = diagnose(KITCHEN_SINK)
        assert result.recommended_preset == "deep"
        assert result.recommended_overrides == {
            "remove_extra_punctuation": True,
            "clean_mentions": True,
            "clean_hashtags": True,
            "clean_emojis": True,
        }
        out, re_check = _apply(result, KITCHEN_SINK)
        assert re_check.is_clean is True

    def test_deep_escalation_for_variant_folding(self) -> None:
        # Folding adjacent variants creates a letter run; the verified
        # recommendation escalates to the deep preset automatically.
        result = diagnose(VARIANTS)
        assert result.recommended_preset == "deep"
        assert result.recommendation == 'normalize(text, preset="deep")'
        assert result.recommendation_verified is True
        out, re_check = _apply(result, VARIANTS)
        assert out == "اا ي ءء"
        assert re_check.is_clean is True

    def test_arabizi_unmapped_letters_reported_honestly(self) -> None:
        # 'bsokra' contains 'o', which the transliteration map does not
        # cover — the recommendation is best-effort and says so.
        result = diagnose(ARABIZI_PARTIAL)
        assert result.recommendation_verified is False
        assert result.recommended_overrides == {"handle_arabizi": True}
        arabizi = result.findings[_kinds(result).index("arabizi")]
        assert "Latin digits 2-9" in arabizi.detail

    def test_contract_battery_is_verified(self) -> None:
        battery = [
            "أهـــلاً شلونك حبيبي؟ 😊",
            "مَرْحَبًا بالعَالَم",
            "أإآٱ ى ؤئ",
            "السعر ١٥٠ ريالاً",
            "ﷲ أكبر ٱلله",
            "تووووووب جداً!!!!",
            "تابعنا @user7 على #الأخبار اليوم",
            "زوروا https://example.com أو راسلونا info@example.com",
            "<p>نص HTML</p> مليان   مسافات",
            "أهلاً 7abibi شلونك",
            "نص نظيف تماما",
            "",
            "   ",
            "hello world 123",
            "123",
            KITCHEN_SINK,
        ]
        for text in battery:
            result = diagnose(text)
            _, re_check = _apply(result, text)
            assert re_check.is_clean == result.recommendation_verified, text


class TestSerialization:
    def test_to_dict_keys(self) -> None:
        payload = diagnose(MESSY).to_dict()
        assert sorted(payload.keys()) == [
            "finding_count",
            "findings",
            "fixable_count",
            "has_arabic",
            "informational_count",
            "is_clean",
            "recommendation",
            "recommendation_verified",
            "recommended_overrides",
            "recommended_preset",
            "text",
        ]

    def test_to_dict_counts(self) -> None:
        payload = diagnose(MESSY).to_dict()
        assert payload["finding_count"] == 4
        assert payload["fixable_count"] == 4
        assert payload["informational_count"] == 0
        assert payload["is_clean"] is False
        assert payload["recommendation_verified"] is True

    def test_to_json_round_trip(self) -> None:
        result = diagnose(MESSY)
        assert json.loads(result.to_json()) == result.to_dict()

    def test_to_json_ensure_ascii_false(self) -> None:
        assert "أه" in diagnose(MESSY).to_json()

    def test_finding_to_dict(self) -> None:
        payload = diagnose("شكرا 😀 لكم").findings[0].to_dict()
        assert payload == {
            "kind": "emojis",
            "fixable": True,
            "count": 1,
            "example": "شكرا 😀 لكم",
            "detail": payload["detail"],
            "remedy": "clean_emojis=True",
        }

    def test_deterministic_output(self) -> None:
        first = diagnose(KITCHEN_SINK).to_dict()
        second = diagnose(KITCHEN_SINK).to_dict()
        assert first == second

    def test_fixable_and_informational_partition(self) -> None:
        result = diagnose("مؤمن ورقة")
        assert [f.kind for f in result.fixable_findings] == ["hamza_carriers"]
        assert [f.kind for f in result.informational_findings] == ["taa_marbuta"]
        assert len(result.fixable_findings) + len(result.informational_findings) == len(result.findings)


class TestValidation:
    def test_non_string_raises_invalid_text_error(self) -> None:
        with pytest.raises(InvalidTextError):
            diagnose(123)  # type: ignore[arg-type]

    def test_none_raises_invalid_text_error(self) -> None:
        with pytest.raises(InvalidTextError):
            diagnose(None)  # type: ignore[arg-type]

    def test_error_message_real_output(self) -> None:
        with pytest.raises(InvalidTextError) as exc_info:
            diagnose(123)  # type: ignore[arg-type]
        assert "text must be str, got int" in str(exc_info.value)


class TestCLI:
    def _run(self, capsys, argv):
        with mock.patch("sys.argv", argv):
            try:
                main(argv[1:])
            except SystemExit:
                pass
        return capsys.readouterr().out

    def test_human_output_real_content(self, capsys) -> None:
        out = self._run(capsys, ["aranorm", "diagnose", "أهـــلاً شلونك حبيبي؟ 😊"])
        assert "Findings       : 4 total (4 fixable, 0 informational)" in out
        assert "Clean          : no" in out
        assert "Arabic content : yes" in out
        assert 'Recommendation : normalize(text, preset="standard", clean_emojis=True)' in out
        assert "[fixable] diacritics x1" in out
        assert "[fixable] tatweel x3" in out
        assert "[fixable] emojis x1" in out
        assert "remedy : clean_emojis=True" in out

    def test_informational_tagged(self, capsys) -> None:
        out = self._run(capsys, ["aranorm", "diagnose", "جميلة المدينة"])
        assert "[info] taa_marbuta x2" in out
        assert "Clean          : yes" in out

    def test_json_output_real_structure(self, capsys) -> None:
        out = self._run(capsys, ["aranorm", "diagnose", "جميلة المدينة", "--json"])
        payload = json.loads(out)
        assert payload["text"] == "جميلة المدينة"
        assert payload["is_clean"] is True
        assert payload["finding_count"] == 1
        assert payload["findings"][0]["kind"] == "taa_marbuta"
        assert payload["recommendation_verified"] is True

    def test_file_input(self, capsys, tmp_path) -> None:
        target = tmp_path / "messy.txt"
        target.write_text("أهـــلاً شلونك حبيبي؟ 😊\n", encoding="utf-8")
        assert _cmd_diagnose(_namespace(file=str(target))) == 0
        assert "Findings       : 4 total (4 fixable, 0 informational)" in capsys.readouterr().out

    def test_file_not_found(self, capsys) -> None:
        assert _cmd_diagnose(_namespace(file="/nonexistent/messy.txt")) == 1
        assert "file not found" in capsys.readouterr().err

    def test_stdin_fallback(self, capsys) -> None:
        with mock.patch("sys.stdin", mock.MagicMock(read=lambda: MESSY)):
            assert _cmd_diagnose(_namespace(text="")) == 0
        assert "Findings       : 4 total (4 fixable, 0 informational)" in capsys.readouterr().out

    def test_json_handler_output(self, capsys) -> None:
        assert _cmd_diagnose(_namespace(text="جميلة المدينة", json=True)) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["findings"][0]["kind"] == "taa_marbuta"
        assert payload["is_clean"] is True

    def test_best_effort_note_for_partial_arabizi(self, capsys) -> None:
        out = self._run(capsys, ["aranorm", "diagnose", ARABIZI_PARTIAL])
        assert "best-effort" in out

    def test_help_lists_diagnose(self, capsys) -> None:
        out = self._run(capsys, ["aranorm", "--help"])
        assert "diagnose" in out

    def test_total_command_count_is_54(self, capsys) -> None:
        import re

        out = self._run(capsys, ["aranorm", "--help"])
        block = re.search(r"\{([^}]+)\}", out)
        assert block is not None
        assert len(block.group(1).split(",")) == 54
        assert "diagnose" in block.group(1)
