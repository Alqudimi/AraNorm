"""Tests for the one-call chunking surface (``chunk()``, since 1.45.0).

Every captured value below was executed against the real engine before
being locked here. The headline contract of 1.45.0 is the exact-span
invariant: ``text[c.char_start:c.char_end] == c.text`` for every chunk —
the pre-1.45.0 engine rebuilt chunk text by joining tokens with single
spaces, which corrupted the slice whenever the source span contained
newlines or repeated whitespace (blank-line-separated texts were the
worst case: every chunk after the first misaddressed the source).
"""

import json

import pytest

import aranorm
from aranorm import TextChunk, TextChunker, chunk, chunk_text
from aranorm.exceptions import InvalidTextError
from aranorm.utils.chunker import TextChunker as EngineChunker

# Executed before locking: two sentence chunks, offsets (0,18) and (20,39).
TWO_SENTENCES = "أحمد ذهب إلى السوق. اشترى خبزاً وطعاماً."
# Executed: vocalized text, offsets (0,25) and (27,46).
VOCALIZED = "كِتَابُ النَّحْوِ مُفِيدٌ. القواعد واضحةٌ جداً!"
# Executed: the blank-line text that broke the pre-1.45.0 invariant —
# 4 chunks, every one an exact source slice.
BLANK_LINES = "اللغة العربية جميلة.\n\n" * 8
# Executed: 10 tokens, max 4, overlap 2 → 4 chunks with 2-token tails.
TEN_WORDS = " ".join(f"كلمة{i}" for i in range(10))


class TestChunkBasics:
    def test_two_sentences_split(self) -> None:
        parts = chunk(TWO_SENTENCES, max_tokens=4)
        assert len(parts) == 2
        assert parts[0].text == "أحمد ذهب إلى السوق"
        assert parts[1].text == "اشترى خبزاً وطعاماً"
        assert parts[0].token_count == 4
        assert parts[1].token_count == 3

    def test_indices_and_last_flag(self) -> None:
        parts = chunk(TWO_SENTENCES, max_tokens=4)
        assert [c.index for c in parts] == [0, 1]
        assert parts[0].is_last is False
        assert parts[1].is_last is True

    def test_default_max_tokens_is_512(self) -> None:
        assert TextChunker().max_tokens == 512
        assert TextChunker().overlap_tokens == 0
        assert TextChunker().respect_sentences is True

    def test_empty_input_is_empty_list(self) -> None:
        assert chunk("") == []
        assert chunk("   \n\t ") == []
        assert list(TextChunker().chunk_iter("")) == []

    def test_exact_span_invariant_two_sentences(self) -> None:
        for c in chunk(TWO_SENTENCES, max_tokens=4):
            assert TWO_SENTENCES[c.char_start : c.char_end] == c.text

    def test_exact_span_invariant_vocalized(self) -> None:
        parts = chunk(VOCALIZED, max_tokens=3)
        assert [(c.char_start, c.char_end) for c in parts] == [(0, 25), (27, 46)]
        for c in parts:
            assert VOCALIZED[c.char_start : c.char_end] == c.text

    def test_exact_span_invariant_blank_lines_regression(self) -> None:
        """The 1.45.0 engine fix: blank-line texts address the source exactly."""
        parts = chunk(BLANK_LINES, max_tokens=6)
        assert len(parts) == 4
        for c in parts:
            assert BLANK_LINES[c.char_start : c.char_end] == c.text
        # The first chunk is the verbatim source span, newlines included.
        assert "\n\n" in parts[0].text
        assert parts[0].text == BLANK_LINES[0:41]

    def test_word_mode_invariant(self) -> None:
        parts = chunk(BLANK_LINES, max_tokens=6, respect_sentences=False)
        for c in parts:
            assert BLANK_LINES[c.char_start : c.char_end] == c.text

    def test_overlap_contract(self) -> None:
        parts = chunk(TEN_WORDS, max_tokens=4, overlap_tokens=2, respect_sentences=False)
        assert len(parts) == 4
        texts = [c.text.split() for c in parts]
        for prev, nxt in zip(texts, texts[1:]):
            assert nxt[:2] == prev[-2:]
        for c in parts:
            assert TEN_WORDS[c.char_start : c.char_end] == c.text

    def test_overlap_tail_dropped_when_unit_still_overflow(self) -> None:
        """Tail (2) + next sentence (2) > budget 3 → tail dropped, terminates."""
        text = "أحمد ذهب. الشمس ساطعة. القمر مضيء."
        parts = chunk(text, max_tokens=3, overlap_tokens=2)
        assert len(parts) == 3
        assert all(c.token_count == 2 for c in parts)
        assert [c.text for c in parts] == ["أحمد ذهب", "الشمس ساطعة", "القمر مضيء"]
        for c in parts:
            assert text[c.char_start : c.char_end] == c.text

    def test_single_sentence_hard_split(self) -> None:
        giant = " ".join(f"كلمة{i}" for i in range(9)) + "."
        parts = chunk(giant, max_tokens=2)
        assert [c.token_count for c in parts] == [2, 2, 2, 2, 1]
        assert parts[-1].is_last is True

    def test_token_budget_respected(self) -> None:
        long_text = ("اللغة العربية جميلة والشمس تشرق كل يوم. " * 20).strip()
        for c in chunk(long_text, max_tokens=7):
            assert c.token_count <= 7


class TestSurfaceEngineIdentity:
    def test_chunk_matches_engine(self) -> None:
        engine = EngineChunker(max_tokens=6, overlap_tokens=0, respect_sentences=True)
        assert chunk(BLANK_LINES, max_tokens=6) == engine.chunk(BLANK_LINES)

    def test_deterministic_repeat(self) -> None:
        assert chunk(BLANK_LINES, max_tokens=6) == chunk(BLANK_LINES, max_tokens=6)

    def test_chunk_texts_batch(self) -> None:
        engine = EngineChunker(max_tokens=4)
        assert engine.chunk_texts([TWO_SENTENCES, BLANK_LINES]) == [
            chunk(TWO_SENTENCES, max_tokens=4),
            chunk(BLANK_LINES, max_tokens=4),
        ]

    def test_chunk_text_helper_parity(self) -> None:
        assert chunk_text(TWO_SENTENCES, max_tokens=4) == [c.text for c in chunk(TWO_SENTENCES, max_tokens=4)]


class TestValidation:
    def test_non_str_raises_invalid_text(self) -> None:
        with pytest.raises(InvalidTextError):
            chunk(42)
        with pytest.raises(InvalidTextError):
            chunk(None)
        with pytest.raises(InvalidTextError):
            chunk(["نص"])

    def test_max_tokens_bounds(self) -> None:
        with pytest.raises(ValueError):
            chunk(TWO_SENTENCES, max_tokens=0)
        with pytest.raises(ValueError):
            chunk(TWO_SENTENCES, max_tokens=4, overlap_tokens=4)
        with pytest.raises(ValueError):
            chunk(TWO_SENTENCES, max_tokens=4, overlap_tokens=-1)


class TestSerialization:
    def test_to_dict_keys(self) -> None:
        c = chunk(TWO_SENTENCES, max_tokens=4)[0]
        assert c.to_dict() == {
            "text": "أحمد ذهب إلى السوق",
            "index": 0,
            "char_start": 0,
            "char_end": 18,
            "token_count": 4,
            "is_last": False,
        }

    def test_to_json_roundtrip(self) -> None:
        c = chunk(VOCALIZED, max_tokens=3)[1]
        payload = json.loads(c.to_json())
        assert payload == c.to_dict()
        assert payload["text"] == "القواعد واضحةٌ جداً"

    def test_text_chunk_exported(self) -> None:
        assert aranorm.TextChunk is TextChunk
        assert aranorm.TextChunker is TextChunker


class TestExportsAndManifest:
    def test_export_count_240(self) -> None:
        assert len(aranorm.__all__) == 285

    def test_manifest_counts(self) -> None:
        manifest = aranorm.capabilities().to_dict()
        assert manifest["counts"]["public_exports"] == 285
        assert manifest["counts"]["cli_commands"] == 68
        assert manifest["counts"]["one_shot_analysis_functions"] == 33

    def test_manifest_chunking_section(self) -> None:
        manifest = aranorm.capabilities().to_dict()
        assert manifest["chunking"]["functions"] == ["chunk"]
        assert manifest["chunking"]["offset_addressable"] is True
        assert manifest["chunking"]["empty_input"] == "empty list"
        assert manifest["chunking"]["deterministic"] is True

    def test_cli_summary_registered(self) -> None:
        manifest = aranorm.capabilities().to_dict()
        names = [entry["name"] for entry in manifest["cli"]]
        assert "chunk" in names
