"""Unit tests for the one-call extraction surface (since 1.28.0).

Every expected value below was captured from a real execution against the
package before being locked here (the strict docs-truthfulness rule).
"""

import argparse
import json
import sys
from io import StringIO
from unittest import mock

import pytest

from aranorm import (
    EXTRACT_KINDS,
    ExtractResult,
    ConfigurationError,
    InvalidTextError,
    extract,
)
from aranorm.cli import main


def _namespace(**kwargs):
    """Build an argparse.Namespace for the extract handler."""
    defaults = {"text": "", "file": None, "kinds": "", "json": False}
    defaults.update(kwargs)
    return argparse.Namespace(**defaults)


# Real outputs captured by execution (1.28.0).
SOCIAL = "راسلني على info@site.com أو زر https://site.com #تقنية"
MIXED = "راسلني على info@site.com أو زر https://site.com #تقنية يا 7abibi 😊"
NUMBERS = "السعر ٥٦ ريالاً في 2024"
ARABIZI_TEXT = "تواصل @admin يا 7abibi"
PERSIAN_DIGITS = "الرقم ٧ هنا"


class TestKindCatalogue:
    def test_extract_kinds_is_eight_stable_names(self) -> None:
        assert EXTRACT_KINDS == (
            "urls",
            "emails",
            "html",
            "mentions",
            "hashtags",
            "emojis",
            "arabizi",
            "numbers",
        )

    def test_social_text_real_output(self) -> None:
        result = extract(SOCIAL)
        assert result.count == 3
        assert [(e.kind, e.value) for e in result.entities] == [
            ("emails", "info@site.com"),
            ("urls", "https://site.com"),
            ("hashtags", "#تقنية"),
        ]
        assert result.kinds_found == ("urls", "emails", "hashtags")

    def test_offsets_invariant_always_holds(self) -> None:
        text = "الوقت 10:30 عند عنوان https://example.com/a وبريد x@y.z"
        for entity in extract(text).entities:
            assert text[entity.start : entity.end] == entity.value

    def test_entities_sorted_by_offset(self) -> None:
        starts = [e.start for e in extract(MIXED).entities]
        assert starts == sorted(starts)

    def test_entities_are_disjoint(self) -> None:
        result = extract(MIXED)
        spans = sorted((e.start, e.end) for e in result.entities)
        for (s1, e1), (s2, _) in zip(spans, spans[1:]):
            assert e1 <= s2, "no two entities may overlap"


class TestKinds:
    def test_urls(self) -> None:
        entities = extract("زوروا https://example.com/x اليوم www.example.net")["urls"]
        assert [e.value for e in entities] == ["https://example.com/x", "www.example.net"]

    def test_emails(self) -> None:
        assert [e.value for e in extract("أرسل لـ info@site.com من فضلك")["emails"]] == ["info@site.com"]

    def test_html(self) -> None:
        entities = extract('اقرأ <div class="x">النص</div> بعدها 5')["html"]
        assert [e.value for e in entities] == ['<div class="x">', "</div>"]

    def test_mentions(self) -> None:
        assert [e.value for e in extract("راسل @admin و @dev_team")["mentions"]] == ["@admin", "@dev_team"]

    def test_hashtags_include_the_hash(self) -> None:
        assert [e.value for e in extract("موضوع #تقنية مهم")["hashtags"]] == ["#تقنية"]

    def test_emojis_per_code_point(self) -> None:
        assert [e.value for e in extract("أهلاً 😊 ورمز 🎉")["emojis"]] == ["😊", "🎉"]

    def test_arabizi_latin_inside_arabic_text(self) -> None:
        assert [e.value for e in extract(ARABIZI_TEXT)["arabizi"]] == ["7abibi"]

    def test_arabizi_not_detected_without_arabic_text(self) -> None:
        # Same definition as diagnose: Arabizi = Latin tokens INSIDE Arabic text.
        assert extract("hello world")["arabizi"] == ()

    def test_numbers_ascii_arabic_indic_persian(self) -> None:
        assert [e.value for e in extract(NUMBERS)["numbers"]] == ["٥٦", "2024"]

    def test_ascii_value_folds_arabic_indic_digits(self) -> None:
        assert extract("السعر ٥٦ ريالاً")["numbers"][0].ascii_value == "56"

    def test_ascii_value_folds_persian_digits(self) -> None:
        assert extract(PERSIAN_DIGITS)["numbers"][0].ascii_value == "7"

    def test_ascii_value_is_generic(self) -> None:
        assert extract("كتبت 7abibi")["arabizi"][0].ascii_value == "7abibi"


class TestOwnershipRules:
    def test_url_owns_digits_and_inner_content(self) -> None:
        result = extract("زوروا https://site.com/2024/post #تاق")
        assert [e.value for e in result.entities] == ["https://site.com/2024/post", "#تاق"]
        assert result["numbers"] == ()

    def test_arabizi_token_keeps_its_digits(self) -> None:
        result = extract("كتبت 7abibi اليوم 2024")
        assert [(e.kind, e.value) for e in result.entities] == [
            ("arabizi", "7abibi"),
            ("numbers", "2024"),
        ]

    def test_mention_owns_its_span_not_arabizi(self) -> None:
        result = extract(ARABIZI_TEXT)
        assert [e.kind for e in result.entities] == ["mentions", "arabizi"]

    def test_hashtag_owns_emoji_inside_it(self) -> None:
        result = extract("وسم #شكراً😊 هنا")
        kinds = [(e.kind, e.value) for e in result.entities]
        assert ("emojis", "😊") not in kinds  # the hashtag claims the whole span

    def test_free_emoji_outside_structural_span_is_reported(self) -> None:
        result = extract("نص 😊 عادي")
        assert [e.value for e in result["emojis"]] == ["😊"]


class TestFiltering:
    def test_positional_kind_filter(self) -> None:
        result = extract("راسل a@b.com أو زر https://x.y في 2026", "emails", "numbers")
        assert result.kinds_found == ("emails", "numbers")
        assert result.count == 2

    def test_single_kind_filter(self) -> None:
        assert [e.value for e in extract(SOCIAL, "hashtags")] == ["#تقنية"]

    def test_duplicate_kinds_are_deduplicated(self) -> None:
        result = extract("a@b.com", "emails", "emails", "emails")
        assert result.kinds_found == ("emails",)
        assert result.count == 1

    def test_unknown_kind_raises_configuration_error(self) -> None:
        with pytest.raises(ConfigurationError) as excinfo:
            extract("نص", "bogus")
        assert "valid kinds" in str(excinfo.value)

    def test_unknown_kind_in_filter_raises_too(self) -> None:
        result = extract(SOCIAL)
        with pytest.raises(ConfigurationError):
            result.filter("nope")

    def test_all_kinds_filter_equals_default(self) -> None:
        a = extract(MIXED)
        b = extract(MIXED, *EXTRACT_KINDS)
        assert a.to_dict() == b.to_dict()


class TestResultAccessors:
    def test_returns_extract_result(self) -> None:
        assert isinstance(extract(SOCIAL), ExtractResult)

    def test_getitem_and_contains(self) -> None:
        result = extract(SOCIAL)
        assert "emails" in result
        assert "emojis" not in result
        assert result["emails"][0].value == "info@site.com"

    def test_by_kind_groups_in_stable_order(self) -> None:
        result = extract(MIXED)
        assert list(result.by_kind()) == list(result.kinds_found)

    def test_is_empty_and_count(self) -> None:
        result = extract("نص عربي نظيف")
        assert result.is_empty is True
        assert result.count == 0
        assert result.entities == ()

    def test_to_dict_shape(self) -> None:
        payload = extract(SOCIAL).to_dict()
        assert set(payload) == {"text", "count", "kinds_found", "entities"}
        assert payload["count"] == 3
        assert payload["entities"][0]["kind"] == "emails"

    def test_to_json_round_trip(self) -> None:
        result = extract(MIXED)
        parsed = json.loads(result.to_json())
        assert parsed["count"] == result.count
        assert parsed["text"] == MIXED

    def test_entity_to_dict_shape(self) -> None:
        entity = extract("a@b.com")["emails"][0]
        assert set(entity.to_dict()) == {"kind", "value", "start", "end", "context"}
        assert entity.to_dict() == {"kind": "emails", "value": "a@b.com", "start": 0, "end": 7, "context": "a@b.com"}

    def test_frozen_dataclasses(self) -> None:
        result = extract(SOCIAL)
        with pytest.raises(Exception):
            result.count = 5  # type: ignore[misc]
        with pytest.raises(Exception):
            result.entities[0].kind = "nope"  # type: ignore[misc]


class TestValidation:
    def test_non_str_raises_invalid_text_error(self) -> None:
        with pytest.raises(InvalidTextError):
            extract(123)

    def test_empty_string_is_valid(self) -> None:
        result = extract("")
        assert result.is_empty is True
        assert result.to_dict()["text"] == ""

    def test_whitespace_only_text(self) -> None:
        assert extract("   \n  ").is_empty is True

    def test_result_is_deterministic(self) -> None:
        assert extract(MIXED).to_dict() == extract(MIXED).to_dict()

    def test_context_is_deterministic_snippet(self) -> None:
        entity = extract(SOCIAL)["emails"][0]
        assert entity.context == "اسلني على info@site.com أو زر htt"


class TestConsistencyWithEngine:
    def test_extraction_never_drifts_from_diagnose(self) -> None:
        """The kinds extract finds match what diagnose flags for the same text."""
        from aranorm import diagnose

        text = "أهلاً زرنا https://t.co/xyz راسلنا @admin #ممتاز 😄 يا 7abibi"
        result = extract(text)
        diagnosed = {f.kind for f in diagnose(text).findings if f.count > 0 and f.kind in EXTRACT_KINDS}
        assert set(result.kinds_found) == diagnosed

    def test_normalization_uses_the_same_patterns(self) -> None:
        """Removing what extract found — via normalize — empties those kinds."""
        from aranorm import normalize

        text = "زر https://t.co/xyz وراسلنا a@b.com"
        cleaned = normalize(text)
        assert extract(cleaned)["urls"] == ()
        assert extract(cleaned)["emails"] == ()


class TestCli:
    def _run(self, capsys, argv):
        with mock.patch("sys.argv", argv):
            try:
                return main(argv[1:])
            except SystemExit:
                return None

    def test_human_output(self, capsys) -> None:
        code = self._run(capsys, ["aranorm", "extract", SOCIAL])
        out = capsys.readouterr().out
        assert code == 0
        assert "Entities : 3" in out
        assert "'info@site.com' @ [11:24]" in out
        assert "urls:" in out
        assert "hashtags:" in out

    def test_json_output(self, capsys) -> None:
        self._run(capsys, ["aranorm", "extract", NUMBERS, "--json"])
        payload = json.loads(capsys.readouterr().out)
        assert payload["count"] == 2
        assert payload["kinds_found"] == ["numbers"]
        assert [e["value"] for e in payload["entities"]] == ["٥٦", "2024"]

    def test_kinds_filter_flag(self, capsys) -> None:
        self._run(capsys, ["aranorm", "extract", SOCIAL, "--kinds", "emails"])
        out = capsys.readouterr().out
        assert "Entities : 1" in out
        assert "'info@site.com'" in out
        assert "urls:" not in out

    def test_kinds_flag_comma_separated(self, capsys) -> None:
        self._run(capsys, ["aranorm", "extract", SOCIAL, "-k", "emails,hashtags"])
        out = capsys.readouterr().out
        assert "Entities : 2" in out
        assert "urls:" not in out

    def test_empty_result_human_output(self, capsys) -> None:
        code = self._run(capsys, ["aranorm", "extract", "نص عربي نظيف"])
        out = capsys.readouterr().out
        assert code == 0
        assert "Entities : 0" in out
        assert "None found." in out

    def test_file_input(self, tmp_path, capsys) -> None:
        source = tmp_path / "input.txt"
        source.write_text("راسلنا على team@aranorm.dev", encoding="utf-8")
        code = self._run(capsys, ["aranorm", "extract", "--file", str(source)])
        out = capsys.readouterr().out
        assert code == 0
        assert "'team@aranorm.dev'" in out

    def test_file_not_found_returns_error(self, capsys) -> None:
        code = self._run(capsys, ["aranorm", "extract", "--file", "/nonexistent/file.txt"])
        err = capsys.readouterr().err
        assert code == 1
        assert "file not found" in err

    def test_stdin_input(self, capsys) -> None:
        with mock.patch.object(sys, "stdin", StringIO("زوروا https://aranorm.dev")):
            self._run(capsys, ["aranorm", "extract"])
        out = capsys.readouterr().out
        assert "'https://aranorm.dev'" in out

    def test_extract_is_listed_in_help(self, capsys) -> None:
        self._run(capsys, ["aranorm", "--help"])
        assert "extract" in capsys.readouterr().out

    def test_extract_help_lists_kinds(self, capsys) -> None:
        self._run(capsys, ["aranorm", "extract", "--help"])
        out = capsys.readouterr().out
        assert "--kinds" in out
        for kind in EXTRACT_KINDS:
            assert kind in out

    def test_total_command_count_is_55(self, capsys) -> None:
        """The CLI surface now exposes 55 sub-commands (extract added in 1.28.0)."""
        import re

        self._run(capsys, ["aranorm", "--help"])
        out = capsys.readouterr().out
        block = re.search(r"\{([^}]+)\}", out)
        assert block is not None
        assert len(block.group(1).split(",")) == 55
        assert "extract" in block.group(1)

    def test_invalid_kind_cli_reports_error(self, capsys) -> None:
        code = self._run(capsys, ["aranorm", "extract", "نص", "--kinds", "bogus"])
        err = capsys.readouterr().err
        assert code == 1
        assert "unknown extraction kind" in err
