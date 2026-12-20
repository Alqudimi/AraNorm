"""Unit tests for the one-call tokenization & segmentation surface (since 1.30.0).

Every expected value below was captured from a real execution against the
package before being locked here (the strict docs-truthfulness rule).
"""

import json

import pytest

from aranorm import (
    ConfigurationError,
    InvalidTextError,
    TOKEN_KINDS,
    sentences,
    tokenize,
)
from aranorm import extract
from aranorm.tokenization import _full_tokenize

# Real texts (outputs captured by execution, 1.30.0).
SOCIAL = "مرحباً بكم! تفضلوا بزيارة https://site.com #تقنية 🎉"
PLAIN = "السلام عليكم!"
EMAIL_ARABIZI = "راسلني على info@site.com 7abibi يا صديقي ٥٦"
FOLLOW = "تواصل #تقنية"
CALL = "اتصل على ٩٦٥٠٠"
ONE_WORD = "مرحباً"
TWO_SENTS = "أهلاً بكم. كيف حالكم؟"


class TestKindCatalogue:
    def test_token_kinds_extend_extract_kinds(self) -> None:
        """TOKEN_KINDS = the 8 extraction kinds + words + punct."""
        assert TOKEN_KINDS == (
            "urls",
            "emails",
            "html",
            "mentions",
            "hashtags",
            "emojis",
            "arabizi",
            "numbers",
            "words",
            "punct",
        )

    def test_exported_from_top_level(self) -> None:
        import aranorm

        assert "tokenize" in aranorm.__all__
        assert "sentences" in aranorm.__all__
        assert "TokenizationResult" in aranorm.__all__
        assert "SentenceResult" in aranorm.__all__
        assert "TextToken" in aranorm.__all__
        assert "SentenceSpan" in aranorm.__all__
        assert "TOKEN_KINDS" in aranorm.__all__


class TestTokenizeBasics:
    def test_real_social_text(self) -> None:
        """Captured: 8 tokens; words + url + hashtag + emoji + punct."""
        result = tokenize(SOCIAL)
        assert result.count == 8
        assert result.plain == ("مرحباً", "بكم", "!", "تفضلوا", "بزيارة", "https://site.com", "#تقنية", "🎉")
        assert result.words == ("مرحباً", "بكم", "تفضلوا", "بزيارة")
        assert result.kinds_found == ("urls", "hashtags", "emojis", "words", "punct")

    def test_offsets_slice_back_to_surface(self) -> None:
        result = tokenize(SOCIAL)
        for token in result:
            assert SOCIAL[token.start : token.end] == token.text

    def test_arabic_word_keeps_diacritics(self) -> None:
        """مرحباً is ONE token: the tanween mark is part of the word run."""
        result = tokenize(ONE_WORD)
        assert result.count == 1
        assert result[0].kind == "words"
        assert result[0].start == 0 and result[0].end == 6
        assert result.plain == ("مرحباً",)

    def test_punctuation_merges_into_one_token(self) -> None:
        result = tokenize("عجيب!!!")
        assert result.plain == ("عجيب", "!!!")
        assert result["punct"][0].kind == "punct"

    def test_arabizi_and_email_and_number(self) -> None:
        result = tokenize(EMAIL_ARABIZI)
        assert result["emails"][0].text == "info@site.com"
        assert result["arabizi"][0].text == "7abibi"
        assert result["numbers"][0].text == "٥٦"
        assert result.words == ("راسلني", "على", "يا", "صديقي")

    def test_entity_tokens_match_extract(self) -> None:
        """Every extract entity appears as a same-kind, same-offset token."""
        for text in (SOCIAL, EMAIL_ARABIZI, FOLLOW, CALL):
            tokenized = tokenize(text)
            for entity in extract(text):
                tokens = tokenized[entity.kind]
                assert any(t.text == entity.value and t.start == entity.start and t.end == entity.end for t in tokens)

    def test_normalized_folds_latin_only(self) -> None:
        """Latin inside Arabic text is arabizi (extract semantics); case-folded only there."""
        result = tokenize("Hello مرحباً")
        assert result["arabizi"][0].normalized == "hello"
        assert result["words"][0].normalized == "مرحباً"

    def test_deterministic_two_calls_equal(self) -> None:
        assert tokenize(SOCIAL).to_dict() == tokenize(SOCIAL).to_dict()

    def test_disjoint_and_total_coverage(self) -> None:
        """Tokens are disjoint; every non-whitespace char is covered exactly once."""
        for text in (SOCIAL, EMAIL_ARABIZI, "x=10; y=20", "!!!", "مزيج mixing 123 نص", "…؟!"):
            tokens = _full_tokenize(text)
            covered: list = []
            for token in tokens:
                for i in range(token.start, token.end):
                    assert text[i] != " " and not text[i].isspace()
                    covered.append(i)
            assert len(covered) == len(set(covered))  # disjoint
            expected = sum(1 for ch in text if not ch.isspace())
            assert len(covered) == expected  # total

    def test_mixed_word_number_punct(self) -> None:
        result = tokenize("الدرجة ١٠/١٠ ممتازة")
        kinds = [(t.kind, t.text) for t in result]
        assert kinds == [("words", "الدرجة"), ("numbers", "١٠"), ("punct", "/"), ("numbers", "١٠"), ("words", "ممتازة")]


class TestKindFiltering:
    def test_filter_words_and_hashtags(self) -> None:
        result = tokenize(SOCIAL, "words", "hashtags")
        assert result.kinds_found == ("hashtags", "words")
        assert result.plain == ("مرحباً", "بكم", "تفضلوا", "بزيارة", "#تقنية")
        assert result.count == 5

    def test_index_reindexes_after_filter(self) -> None:
        result = tokenize(SOCIAL, "words")
        assert [t.index for t in result] == [0, 1, 2, 3]
        assert result.words == ("مرحباً", "بكم", "تفضلوا", "بزيارة")

    def test_unknown_kind_raises(self) -> None:
        with pytest.raises(ConfigurationError) as exc:
            tokenize(PLAIN, "sentences")
        assert "valid kinds:" in str(exc.value)

    def test_duplicate_kinds_deduplicated(self) -> None:
        result = tokenize(SOCIAL, "words", "words")
        assert result.count == 4

    def test_getitem_str_invalid_kind_type_error_free(self) -> None:
        result = tokenize(PLAIN)
        with pytest.raises(ConfigurationError):
            result["nope"]

    def test_getitem_int(self) -> None:
        result = tokenize(PLAIN)
        assert result[0].text == "السلام"
        with pytest.raises(IndexError):
            result[99]

    def test_getitem_bad_type(self) -> None:
        with pytest.raises(TypeError):
            tokenize(PLAIN)[1.5]

    def test_contains(self) -> None:
        result = tokenize(SOCIAL)
        assert "hashtags" in result
        assert "emails" not in result
        assert 123 not in result  # type: ignore[operator]


class TestEdgeCases:
    def test_empty_text(self) -> None:
        result = tokenize("")
        assert result.count == 0 and result.is_empty
        assert result.to_dict()["tokens"] == []

    def test_whitespace_only(self) -> None:
        result = tokenize("   \n\t  ")
        assert result.count == 0

    def test_non_str_raises(self) -> None:
        with pytest.raises(InvalidTextError):
            tokenize(12345)  # type: ignore[arg-type]

    def test_punctuation_only(self) -> None:
        result = tokenize("!!!")
        assert result.count == 1
        assert result[0].kind == "punct"

    def test_to_dict_to_json(self) -> None:
        result = tokenize(FOLLOW)
        payload = result.to_dict()
        assert payload["count"] == 2
        assert payload["kinds_found"] == ["hashtags", "words"]
        parsed = json.loads(result.to_json())
        assert parsed["tokens"][0]["text"] == "تواصل"
        assert parsed["tokens"][1]["text"] == "#تقنية"
        assert parsed["tokens"][1]["kind"] == "hashtags"

    def test_len_iter(self) -> None:
        result = tokenize(PLAIN)
        assert len(result) == 3
        assert [t.text for t in result] == list(result.plain)


class TestSentences:
    def test_real_two_sentences(self) -> None:
        """Captured: spans 0-10 and 11-21."""
        result = sentences(TWO_SENTS)
        assert result.count == 2
        assert result.plain == ("أهلاً بكم.", "كيف حالكم؟")
        assert result[0].start == 0 and result[0].end == 10
        assert result[1].start == 11 and result[1].end == 21

    def test_slice_back(self) -> None:
        result = sentences("الجملة الأولى هنا. والثانية هنا؟ وثالثة!")
        for span in result:
            assert result.text[span.start : span.end] == span.text

    def test_with_tokens_absolute_offsets(self) -> None:
        result = sentences(TWO_SENTS, with_tokens=True)
        first = result[0]
        assert first.token_count == 3
        assert [t.text for t in first.tokens] == ["أهلاً", "بكم", "."]
        # absolute offsets into the ORIGINAL text
        assert first.tokens[2].start == 9
        assert TWO_SENTS[first.tokens[0].start : first.tokens[0].end] == "أهلاً"
        second = result[1]
        assert [t.text for t in second.tokens] == ["كيف", "حالكم", "؟"]
        assert second.tokens[0].start == 11

    def test_without_tokens_empty_tuple(self) -> None:
        result = sentences(TWO_SENTS)
        assert result[0].tokens == ()
        assert result[0].token_count == 0

    def test_no_final_boundary(self) -> None:
        result = sentences("جملة بلا نهاية")
        assert result.count == 1
        assert result[0].text == "جملة بلا نهاية"

    def test_leading_whitespace_trimmed_offsets(self) -> None:
        result = sentences("  عامل كيف؟  ")
        assert result.count == 1
        assert result[0].text == "عامل كيف؟"
        assert result[0].start == 2 and result[0].end == 11
        assert result.text[result[0].start : result[0].end] == result[0].text

    def test_ellipsis_and_paragraph_breaks(self) -> None:
        result = sentences("انتظر… ثم انطلق\n\nوقف")
        assert result.count == 3

    def test_empty_and_whitespace(self) -> None:
        assert sentences("").count == 0
        assert sentences("   ").count == 0
        assert sentences("\n\n").count == 0

    def test_non_str_raises(self) -> None:
        with pytest.raises(InvalidTextError):
            sentences(None)  # type: ignore[arg-type]

    def test_to_dict_to_json(self) -> None:
        result = sentences(TWO_SENTS, with_tokens=True)
        payload = result.to_dict()
        assert payload["count"] == 2
        assert payload["sentences"][0]["token_count"] == 3
        parsed = json.loads(result.to_json())
        assert parsed["sentences"][1]["text"] == "كيف حالكم؟"

    def test_deterministic(self) -> None:
        assert sentences(TWO_SENTS, with_tokens=True).to_dict() == sentences(TWO_SENTS, with_tokens=True).to_dict()

    def test_getitem_str_type_error(self) -> None:
        with pytest.raises(TypeError):
            sentences(TWO_SENTS)["words"]


class TestManifestIntegration:
    def test_manifest_has_tokenization_section(self) -> None:
        from aranorm.capabilities import capabilities

        payload = capabilities().to_dict()
        assert payload["tokenization"]["kinds"] == list(TOKEN_KINDS)
        assert payload["tokenization"]["functions"] == ["tokenize", "sentences"]
        assert payload["tokenization"]["offset_addressable"] is True
        assert payload["counts"]["cli_commands"] == 65
        assert payload["counts"]["public_exports"] == 272
