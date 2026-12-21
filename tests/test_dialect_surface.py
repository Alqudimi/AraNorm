"""Unit tests for the one-call dialect-identification surface (since 1.33.0).

Every expected value below was captured from a real execution against the
package before being locked here (the strict docs-truthfulness rule).
"""

import json

import pytest

import aranorm
from aranorm import (
    ALL_DIALECT_LABELS,
    ConfigurationError,
    DialectIdentification,
    IntegrationUnavailableError,
    InvalidTextError,
    dialect,
)
from aranorm.capabilities import capabilities
from aranorm.cli import main
from aranorm.stages.dialect_id import DialectIdentifier

# Real texts (outputs captured by execution, 1.33.0).
EGY_TEXT = "إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق"
GLF_TEXT = "شخبارك؟ ابغى أروح الدامسة الحين بس ما أدري وين الطريق"
LEV_TEXT = "شو الأخبار؟ بدي أروح عالسوق هلق بس ما منيح الطريق"
MSA_TEXT = "إنّ اللغة العربية بحر واسع، وكان الكتاب دليلاً على ذلك، وبالتالي فهمتُ المعنى"
IRQ_TEXT = "هواية شغل عندي اليوم وماكو وقت، گلت لأخوي يجي معاي"
NOR_TEXT = "بزاف ديال الشغل واش راك داير اليوم؟ خاصني نمشي دابا"
TUN_TEXT = "برشا خدمة اليوم فما وقت باش نكمل، نجم نجاوبك غدوة"
YEM_TEXT = "شفيك اليوم؟ إيش صار معك، وين كنت"
NO_MARKER_TEXT = "كتب الطالب الواجب في الدفتر بخط جميل"


class TestDialectBasics:
    def test_egyptian(self) -> None:
        result = dialect(EGY_TEXT)
        assert result.dialect_label == "EGY"
        assert result.confidence_score == 0.95
        assert result.is_msa is False

    def test_gulf(self) -> None:
        result = dialect(GLF_TEXT)
        assert result.dialect_label == "GLF"
        assert result.confidence_score == 0.95
        assert result.is_msa is False

    def test_levantine(self) -> None:
        result = dialect(LEV_TEXT)
        assert result.dialect_label == "LEV"
        assert result.confidence_score == 0.95
        assert result.is_msa is False

    def test_msa(self) -> None:
        result = dialect(MSA_TEXT)
        assert result.dialect_label == "MSA"
        assert result.confidence_score == 0.83
        assert result.is_msa is True

    def test_iraqi(self) -> None:
        result = dialect(IRQ_TEXT)
        assert result.dialect_label == "IRQ"
        assert result.confidence_score == 0.75
        assert result.is_msa is False

    def test_north_african(self) -> None:
        result = dialect(NOR_TEXT)
        assert result.dialect_label == "NOR"
        assert result.confidence_score == 0.95
        assert result.is_msa is False

    def test_tunisian(self) -> None:
        result = dialect(TUN_TEXT)
        assert result.dialect_label == "TUN"
        assert result.confidence_score == 0.95
        assert result.is_msa is False

    def test_yemeni(self) -> None:
        result = dialect(YEM_TEXT)
        assert result.dialect_label == "YEM"
        assert result.confidence_score == 0.87
        assert result.is_msa is False

    def test_backward_compatible_short_property(self) -> None:
        result = dialect(EGY_TEXT)
        assert result.dialect == result.dialect_label == "EGY"


class TestDialectEdgeContract:
    def test_empty_text_is_valid_unk(self) -> None:
        result = dialect("")
        assert result.dialect_label == "UNK"
        assert result.confidence_score == 0.0
        assert result.is_msa is False

    def test_non_arabic_text_is_unk(self) -> None:
        result = dialect("Hello world 123")
        assert result.dialect_label == "UNK"
        assert result.confidence_score == 0.0
        assert result.is_msa is False

    def test_arabic_without_dialect_markers_is_msa_fallback(self) -> None:
        result = dialect(NO_MARKER_TEXT)
        assert result.dialect_label == "MSA"
        assert result.confidence_score == 0.4
        assert result.is_msa is True

    def test_confidence_bounds(self) -> None:
        for text in (
            EGY_TEXT,
            GLF_TEXT,
            LEV_TEXT,
            MSA_TEXT,
            IRQ_TEXT,
            NOR_TEXT,
            TUN_TEXT,
            YEM_TEXT,
            "",
            "Hello",
        ):
            result = dialect(text)
            assert 0.0 <= result.confidence_score <= 1.0

    def test_deterministic(self) -> None:
        assert dialect(EGY_TEXT) == dialect(EGY_TEXT)
        assert dialect(NOR_TEXT).confidence_score == dialect(NOR_TEXT).confidence_score

    def test_result_is_frozen(self) -> None:
        result = dialect(EGY_TEXT)
        with pytest.raises(Exception):
            result.dialect_label = "XX"  # type: ignore[misc]


class TestDialectValidation:
    @pytest.mark.parametrize("bad", [123, None, ["EGY"], 3.14, b"text"])
    def test_non_str_text_raises(self, bad: object) -> None:
        with pytest.raises(InvalidTextError):
            dialect(bad)  # type: ignore[arg-type]

    def test_error_message_names_the_type(self) -> None:
        with pytest.raises(InvalidTextError, match="got int"):
            dialect(123)  # type: ignore[arg-type]

    def test_unknown_supported_label_raises(self) -> None:
        with pytest.raises(ConfigurationError, match="unsupported dialect label 'XYZ'"):
            dialect(GLF_TEXT, supported=["XYZ"])

    def test_unknown_label_error_lists_valid_labels(self) -> None:
        with pytest.raises(ConfigurationError) as excinfo:
            dialect(GLF_TEXT, supported=["XYZ"])
        message = str(excinfo.value)
        for label in sorted(ALL_DIALECT_LABELS):
            assert label in message

    def test_non_str_supported_entry_raises(self) -> None:
        with pytest.raises(ConfigurationError, match="must be str, got int"):
            dialect(GLF_TEXT, supported=[42])  # type: ignore[list-item]

    def test_empty_supported_entry_raises(self) -> None:
        with pytest.raises(ConfigurationError, match="non-empty"):
            dialect(GLF_TEXT, supported=["  "])

    def test_camel_tools_without_dependency_raises(self) -> None:
        with pytest.raises(IntegrationUnavailableError, match="CAMeL Tools"):
            dialect(EGY_TEXT, use_camel_tools=True)

    def test_supported_restriction_changes_outcome(self) -> None:
        # GLF text restricted to EGY+LEV candidates: GLF markers are
        # excluded from scoring, no EGY/LEV markers match → MSA fallback.
        result = dialect(GLF_TEXT, supported=["EGY", "LEV"])
        assert result.dialect_label == "MSA"
        assert result.confidence_score == 0.4
        assert result.is_msa is True


class TestDialectSerialization:
    def test_to_dict_keys_match_cli_json(self) -> None:
        payload = dialect(EGY_TEXT).to_dict()
        assert payload == {"dialect": "EGY", "confidence": 0.95, "is_msa": False}

    def test_to_dict_json_round_trip(self) -> None:
        payload = dialect(IRQ_TEXT).to_dict()
        assert json.loads(json.dumps(payload, ensure_ascii=False)) == payload

    def test_to_json_is_valid_json(self) -> None:
        parsed = json.loads(dialect(YEM_TEXT).to_json(indent=2))
        assert parsed["dialect"] == "YEM"
        assert parsed["confidence"] == 0.87
        assert parsed["is_msa"] is False


class TestDialectExportsAndEngine:
    def test_export_identity_with_engine(self) -> None:
        assert dialect.__module__ == "aranorm.dialect_id"
        assert DialectIdentification is DialectIdentifier().identify(EGY_TEXT).__class__

    def test_all_dialect_labels_content(self) -> None:
        assert ALL_DIALECT_LABELS == frozenset(["EGY", "GLF", "LEV", "IRQ", "NOR", "TUN", "MSA", "YEM", "SDN", "MTN"])
        assert len(ALL_DIALECT_LABELS) == 10

    def test_public_export_count(self) -> None:
        assert len(aranorm.__all__) == 285

    def test_new_names_reexported(self) -> None:
        for name in ("dialect", "DialectIdentification", "ALL_DIALECT_LABELS"):
            assert name in aranorm.__all__
            assert getattr(aranorm, name) is not None

    def test_capability_manifest_section(self) -> None:
        payload = capabilities().to_dict()
        section = payload["dialect_id"]
        assert section["function"] == "dialect"
        assert section["labels"] == sorted(ALL_DIALECT_LABELS)
        assert section["method"] == "weighted_lexical_markers"
        assert section["confidence_cap"] == 0.95
        assert section["msa_fallback_confidence"] == 0.4
        assert section["unknown_input_label"] == "UNK"
        assert section["optional_model"] == "camel_tools"

    def test_manifest_stays_json_serializable(self) -> None:
        payload = capabilities().to_dict()
        assert json.loads(json.dumps(payload, ensure_ascii=False)) == payload


class TestDialectCLI:
    def test_json_output_routes_through_surface(self, capsys) -> None:
        assert main(["dialect", "--json", GLF_TEXT]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == {"dialect": "GLF", "confidence": 0.95, "is_msa": False}

    def test_human_output(self, capsys) -> None:
        assert main(["dialect", EGY_TEXT]) == 0
        out = capsys.readouterr().out
        assert "Dialect    : EGY" in out
        assert "Confidence : 95%" in out
        assert "Is MSA     : No" in out

    def test_supported_flag_valid(self, capsys) -> None:
        assert main(["dialect", "--json", "--supported", "EGY,GLF", EGY_TEXT]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["dialect"] == "EGY"

    def test_supported_flag_invalid_label_exits_nonzero(self, capsys) -> None:
        assert main(["dialect", "--json", "--supported", "XYZ", EGY_TEXT]) == 1
        err = capsys.readouterr().err
        assert "unsupported dialect label" in err

    def test_camel_flag_without_dependency_exits_nonzero(self, capsys) -> None:
        assert main(["dialect", "--json", "--camel", EGY_TEXT]) == 1
        err = capsys.readouterr().err
        assert "CAMeL Tools" in err

    def test_help_mentions_dialect(self, capsys) -> None:
        with pytest.raises(SystemExit):
            main(["--help"])
        out = capsys.readouterr().out
        assert "dialect" in out

    def test_command_still_registered_in_57(self, capsys) -> None:
        with pytest.raises(SystemExit):
            main(["--help"])
        out = capsys.readouterr().out
        assert "dialect" in out.split()


class TestDialectDocExamples:
    """Doctest-style checks of the module docstring examples (executed)."""

    def test_module_docstring_examples(self) -> None:
        import doctest

        import aranorm.dialect_id as module

        results = doctest.testmod(module, verbose=False)
        assert results.failed == 0
        assert results.attempted >= 5
