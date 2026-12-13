"""Contracts for the one-call redaction surface (since 1.29.0).

Covers :func:`aranorm.redact`, the ``RedactResult`` / ``RedactedToken``
records, the ``ExtractResult.redact()`` convenience method, override
knobs (``replacement`` / ``tokens``), error paths, determinism, and
zero-drift against :func:`aranorm.extract`.
"""

import json

import pytest

from aranorm import EXTRACT_KINDS, EXTRACT_KINDS as _KINDS, RedactedToken, RedactResult, extract, redact
from aranorm.exceptions import ConfigurationError, InvalidTextError
from aranorm.redact import REDACT_TOKENS

# Executed against the real detection before being locked here.
MIXED_TEXT = "راسلني على info@site.com أو زر https://site.com #تقنية 😊"
EMAIL_TEXT = "زر https://x.com أو راسل a@b.com"


# ── Basic redaction ───────────────────────────────────────────────────────────


class TestBasicRedaction:
    def test_masks_every_kind_with_its_token(self) -> None:
        result = redact(MIXED_TEXT)
        assert result.redacted == "راسلني على [EMAIL] أو زر [URL] [HASHTAG] [EMOJI]"
        assert result.count == 4
        assert result.kinds_redacted == ("urls", "emails", "hashtags", "emojis")

    def test_offsets_invariant_always_holds(self) -> None:
        result = redact(MIXED_TEXT)
        for token in result.tokens:
            assert result.text[token.start : token.end] == token.original

    def test_all_eight_kinds_masked_individually(self) -> None:
        samples = {
            "urls": "زر https://site.com الآن",
            "emails": "راسل a@b.com اليوم",
            "html": "اقتباس <blockquote> مهم",
            "mentions": "أرسلها لـ @admin فوراً",
            "hashtags": "شكراً #تقنية",
            "emojis": "أهلاً 😊",
            "arabizi": "مرحبا يا 7abibi",
            "numbers": "السعر ٥٦ ريالاً",
        }
        for kind, text in samples.items():
            result = redact(text, kind)
            assert result.count == 1, (kind, result.to_dict())
            assert result.kinds_redacted == (kind,)
            assert result[0].token == REDACT_TOKENS[kind]
            assert result[0].kind == kind
            assert result.text[result[0].start : result[0].end] == result[0].original
            # Everything outside the single masked span survives untouched.
            assert result.redacted.replace(REDACT_TOKENS[kind], result[0].original) == text

    def test_empty_text_yields_empty_result(self) -> None:
        result = redact("")
        assert result.is_empty
        assert result.redacted == ""
        assert result.count == 0
        assert result.original_chars == 0

    def test_clean_arabic_text_is_untouched(self) -> None:
        result = redact("نص عربي صافٍ بلا كيانات")
        assert result.is_empty
        assert result.redacted == "نص عربي صافٍ بلا كيانات"

    def test_original_chars_counts_covered_source_characters(self) -> None:
        result = redact("راسل a@b.com اليوم")
        assert result.original_chars == len("a@b.com")
        assert result.original_chars == sum(t.end - t.start for t in result.tokens)


# ── Override knobs ────────────────────────────────────────────────────────────


class TestOverrideKnobs:
    def test_uniform_replacement_masks_everything(self) -> None:
        result = redact("تواصل @admin على a@b.com", replacement="█")
        assert result.redacted == "تواصل █ على █"
        assert {t.token for t in result.tokens} == {"█"}
        assert [t.kind for t in result.tokens] == ["mentions", "emails"]

    def test_per_kind_token_overrides(self) -> None:
        result = redact("راسل a@b.com أو زر https://x.com", tokens={"emails": "[بريد]", "urls": "[رابط]"})
        assert result.redacted == "راسل [بريد] أو زر [رابط]"

    def test_partial_token_map_falls_back_to_defaults(self) -> None:
        result = redact("راسل a@b.com على https://x.com", tokens={"emails": "[بريد]"})
        assert result.redacted == "راسل [بريد] على [URL]"

    def test_replacement_and_tokens_are_mutually_exclusive(self) -> None:
        with pytest.raises(ConfigurationError):
            redact("نص", replacement="█", tokens={"emails": "[بريد]"})

    def test_replacement_must_be_str(self) -> None:
        with pytest.raises(ConfigurationError):
            redact("نص", replacement=5)

    def test_tokens_must_be_a_mapping(self) -> None:
        with pytest.raises(ConfigurationError):
            redact("نص", tokens=["emails"])

    def test_token_values_must_be_str(self) -> None:
        with pytest.raises(ConfigurationError):
            redact("نص", tokens={"emails": 3})

    def test_unknown_kind_in_tokens_map_raises(self) -> None:
        with pytest.raises(ConfigurationError):
            redact("نص", tokens={"bogus": "x"})


# ── Kind filtering ────────────────────────────────────────────────────────────


class TestKindFiltering:
    def test_only_requested_kinds_are_masked(self) -> None:
        result = redact(EMAIL_TEXT, "emails")
        assert result.redacted == "زر https://x.com أو راسل [EMAIL]"
        assert result.kinds_redacted == ("emails",)

    def test_duplicate_kind_arguments_are_deduplicated(self) -> None:
        result = redact(EMAIL_TEXT, "emails", "emails")
        assert result.kinds_redacted == ("emails",)
        assert result.count == 1

    def test_unknown_kind_raises_with_valid_list(self) -> None:
        with pytest.raises(ConfigurationError, match="urls"):
            redact("نص", "bogus")

    def test_arabizi_token_keeps_its_digits(self) -> None:
        # 7abibi is one Arabizi entity, not a number plus a word.
        result = redact("مرحبا يا 7abibi و رقمي ٠٥٥")
        assert result.redacted == "مرحبا يا [ARABIZI] و رقمي [NUMBER]"
        assert result.filter("arabizi")[0].original == "7abibi"


# ── RedactResult accessors ────────────────────────────────────────────────────


class TestRedactResultAccessors:
    RESULT = redact(MIXED_TEXT)

    def test_iteration_yields_tokens_in_document_order(self) -> None:
        starts = [t.start for t in self.RESULT]
        assert starts == sorted(starts)
        assert [t.kind for t in self.RESULT] == ["emails", "urls", "hashtags", "emojis"]

    def test_len_matches_count(self) -> None:
        assert len(self.RESULT) == self.RESULT.count == 4

    def test_int_indexing(self) -> None:
        assert isinstance(self.RESULT[0], RedactedToken)
        assert self.RESULT[-1].kind == "emojis"
        with pytest.raises(IndexError):
            self.RESULT[99]

    def test_kind_name_indexing(self) -> None:
        assert self.RESULT["emails"][0].original == "info@site.com"
        with pytest.raises(ConfigurationError):
            self.RESULT["bogus"]

    def test_bad_index_type_raises_type_error(self) -> None:
        with pytest.raises(TypeError):
            self.RESULT[1.5]

    def test_contains_checks_kinds(self) -> None:
        assert "emails" in self.RESULT
        assert "arabizi" not in self.RESULT
        assert 42 not in self.RESULT

    def test_by_kind_groups_in_stable_order(self) -> None:
        grouped = self.RESULT.by_kind()
        assert list(grouped) == ["urls", "emails", "hashtags", "emojis"]
        assert all(isinstance(tokens[0], RedactedToken) for tokens in grouped.values())

    def test_filter_rejects_unknown_kind(self) -> None:
        with pytest.raises(ConfigurationError):
            self.RESULT.filter("nope")

    def test_to_dict_round_trips_through_json(self) -> None:
        payload = self.RESULT.to_dict()
        assert json.loads(json.dumps(payload, ensure_ascii=False)) == payload
        assert payload["redacted"] == self.RESULT.redacted
        assert len(payload["tokens"]) == 4

    def test_to_json_ensure_ascii_false(self) -> None:
        assert "info@site.com" in self.RESULT.to_json()

    def test_frozen_dataclasses(self) -> None:
        token = self.RESULT.tokens[0]
        with pytest.raises(Exception):
            token.kind = "x"  # type: ignore[misc]
        with pytest.raises(Exception):
            self.RESULT.redacted = "x"  # type: ignore[misc]


# ── Zero drift against extract ────────────────────────────────────────────────


class TestZeroDrift:
    def test_redacted_spans_match_extract_exactly(self) -> None:
        for text in (MIXED_TEXT, EMAIL_TEXT, "السعر ٥٦ أو 7abibi #كود", "نص صافٍ", ""):
            detected = extract(text)
            result = redact(text)
            assert result.count == detected.count
            assert [t.kind for t in result.tokens] == [e.kind for e in detected.entities]
            assert [t.start for t in result.tokens] == [e.start for e in detected.entities]
            assert [t.original for t in result.tokens] == [e.value for e in detected.entities]

    def test_non_entity_text_survives_byte_for_byte(self) -> None:
        text = "كل حرف خارج الكيانات يبقى كما هو!"
        assert redact(text).redacted == text

    def test_extract_result_redact_parity(self) -> None:
        for text in (MIXED_TEXT, EMAIL_TEXT):
            via_method = extract(text).redact()
            via_function = redact(text)
            assert via_method.redacted == via_function.redacted
            assert via_method.to_dict() == via_function.to_dict()

    def test_extract_result_redact_with_kind_filter(self) -> None:
        result = extract(EMAIL_TEXT).redact("emails")
        assert result.redacted == "زر https://x.com أو راسل [EMAIL]"

    def test_extract_result_redact_with_replacement(self) -> None:
        result = extract("تواصل @admin على a@b.com").redact(replacement="▇")
        assert result.redacted == "تواصل ▇ على ▇"

    def test_extract_result_redact_error_paths(self) -> None:
        detected = extract(MIXED_TEXT)
        with pytest.raises(ConfigurationError):
            detected.redact("bogus")
        with pytest.raises(ConfigurationError):
            detected.redact(replacement=7)
        with pytest.raises(ConfigurationError):
            detected.redact(replacement="a", tokens={"emails": "b"})


# ── Determinism & validation ──────────────────────────────────────────────────


class TestDeterminismAndValidation:
    def test_same_input_same_output(self) -> None:
        assert redact(MIXED_TEXT).to_dict() == redact(MIXED_TEXT).to_dict()
        assert redact(MIXED_TEXT, replacement="█").to_dict() == redact(MIXED_TEXT, replacement="█").to_dict()

    def test_redaction_is_reversible_from_tokens(self) -> None:
        result = redact(MIXED_TEXT)
        # Un-redact: splice each original back at its recorded offset, in
        # document order — the prefix before each token is already fully
        # restored, so token.start is valid in the rebuilt string too.
        rebuilt = result.redacted
        for token in result.tokens:
            assert rebuilt[token.start : token.start + len(token.token)] == token.token
            rebuilt = rebuilt[: token.start] + token.original + rebuilt[token.start + len(token.token) :]
        assert rebuilt == MIXED_TEXT

    def test_non_str_input_raises(self) -> None:
        for bad in (42, None, ["نص"], "نص".encode("utf-8")):
            with pytest.raises(InvalidTextError):
                redact(bad)  # type: ignore[arg-type]

    def test_default_tokens_cover_every_kind(self) -> None:
        assert tuple(REDACT_TOKENS) == _KINDS == EXTRACT_KINDS
        assert all(REDACT_TOKENS[kind].startswith("[") and REDACT_TOKENS[kind].endswith("]") for kind in _KINDS)

    def test_result_is_frozen_redact_result(self) -> None:
        assert isinstance(redact(MIXED_TEXT), RedactResult)
