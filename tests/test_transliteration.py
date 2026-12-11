"""Unit tests for the Buckwalter transliteration surface (since 1.24.0)."""

import unicodedata

import pytest

from aranorm import from_buckwalter, to_buckwalter
from aranorm.exceptions import InvalidTextError
from aranorm.transliteration import ARABIC_TO_BUCKWALTER, BUCKWALTER_TO_ARABIC

# Executed against the package before being locked here (1.24.0): every
# expected value below is the real output of the corresponding call.
MAPPED_ARABIC = "".join(sorted(ARABIC_TO_BUCKWALTER))


class TestMappingTable:
    def test_table_size(self) -> None:
        assert len(ARABIC_TO_BUCKWALTER) == 47

    def test_inverse_is_exact_inverse(self) -> None:
        for arabic, ascii_char in ARABIC_TO_BUCKWALTER.items():
            assert BUCKWALTER_TO_ARABIC[ascii_char] == arabic

    def test_ascii_side_is_bijective(self) -> None:
        ascii_values = list(ARABIC_TO_BUCKWALTER.values())
        assert len(ascii_values) == len(set(ascii_values))

    def test_ascii_side_is_printable(self) -> None:
        for ascii_char in ARABIC_TO_BUCKWALTER.values():
            assert ascii_char.isascii()
            assert ascii_char.isprintable()


class TestEncode:
    def test_greeting(self) -> None:
        # Executed: 'AlslAm Elykm'
        assert to_buckwalter("السلام عليكم") == "AlslAm Elykm"

    def test_book(self) -> None:
        assert to_buckwalter("كتاب") == "ktAb"

    def test_diacritized_text(self) -> None:
        # Executed: shadda+vowel order follows NFKC canonical order.
        assert to_buckwalter("مَرْحَبًا  بالعالم") == "maroHabFA  bAlEAlm"

    def test_dagger_alif_and_alif_wasla(self) -> None:
        # Executed: Fatiha-style orthography — ٱ->] and ٰ->^ map too.
        assert to_buckwalter("ٱلْحَمْدُ لِلَّهِ رَبِّ ٱلْعَٰلَمِينَ") == "]loHamodu lIlaNhI rabIN ]loEa^lamIyna"

    def test_tatweel(self) -> None:
        assert to_buckwalter("مــرحبا") == "m~~rHbA"

    def test_presentation_form_ligature_is_nfkc_decomposed(self) -> None:
        assert to_buckwalter("ﻻ") == "lA"

    def test_punctuation_and_digits_pass_through(self) -> None:
        assert to_buckwalter("Hello 123") == "Hello 123"
        assert to_buckwalter("شلونك حبيبي؟") == "$lwnk Hbyby؟"
        assert to_buckwalter("العلم يبني صاحبه، والعمل يرفع صاحبه") == "AlElm ybny SAHbh، wAlEml yrfE SAHbh"

    def test_persian_letters_pass_through(self) -> None:
        assert to_buckwalter("پ") == "پ"

    def test_empty_string(self) -> None:
        assert to_buckwalter("") == ""

    def test_non_string_raises(self) -> None:
        with pytest.raises(InvalidTextError):
            to_buckwalter(None)  # type: ignore[arg-type]
        with pytest.raises(InvalidTextError):
            to_buckwalter(123)  # type: ignore[arg-type]


class TestDecode:
    def test_greeting(self) -> None:
        # Executed: 'السلام عليكم'
        assert from_buckwalter("AlslAm Elykm") == "السلام عليكم"

    def test_tatweel(self) -> None:
        assert from_buckwalter("m~ktb") == "مـكتب"

    def test_hamza_variants(self) -> None:
        # Executed: every scheme letter maps back, including '&'/'<'/'>'
        # ('$' is deliberately absent — it maps to sheen ش, per the standard).
        assert from_buckwalter(">&}<{'") == "آأؤإئء"

    def test_diacritics_decode(self) -> None:
        # Executed: 'marHaban bAlEAwm' -> real vowels restored.
        assert from_buckwalter("marHaban bAlEAwm") == "مَرحَبَن بالعاوم"

    def test_unknown_ascii_passes_through(self) -> None:
        assert from_buckwalter("cBQ9") == "cBQ9"

    def test_empty_string(self) -> None:
        assert from_buckwalter("") == ""

    def test_non_string_raises(self) -> None:
        with pytest.raises(InvalidTextError):
            from_buckwalter(None)  # type: ignore[arg-type]


class TestRoundTrip:
    def test_every_mapped_character_round_trips(self) -> None:
        decoded = from_buckwalter(to_buckwalter(MAPPED_ARABIC))
        assert decoded == unicodedata.normalize("NFKC", MAPPED_ARABIC)

    def test_realistic_corpus_round_trip(self) -> None:
        corpus = [
            "السلام عليكم ورحمة الله وبركاته",
            "العلم يبني صاحبه، والعمل يرفع صاحبه",
            "مرّت السنون ورد. ثم جاءت الأخبار وسرد. ولم يبقَ إلا الفرد.",
            "مَرْحَبًا  بالعالم",
            "ٱلْحَمْدُ لِلَّهِ رَبِّ ٱلْعَٰلَمِينَ",
            "كتاب: مــرحبا! خالِدٌ قرأَ الـخبرَ",
        ]
        for text in corpus:
            assert from_buckwalter(to_buckwalter(text)) == unicodedata.normalize("NFKC", text)

    def test_documented_latin_ambiguity(self) -> None:
        # Scheme letters inside Latin text map back to Arabic marks — this is
        # inherent to the standard and locked here as documented behaviour.
        assert from_buckwalter("a") == "َ"

    def test_deterministic(self) -> None:
        text = "العلم نور والجهل ظلام"
        assert to_buckwalter(text) == to_buckwalter(text)
        assert from_buckwalter(to_buckwalter(text)) == from_buckwalter(to_buckwalter(text))
