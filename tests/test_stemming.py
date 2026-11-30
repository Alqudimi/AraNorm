"""Stemming contracts: built-in backend + external backend adapters.

The built-in backend and the installed light backends (Tashaphyne, NLTK
ARLSTem/ARLSTem2 when present) are exercised with real Arabic words whose
outputs were verified against the released libraries.  Farasa is exercised
through its real farasapy guard error and monkeypatched stubs.
"""

from __future__ import annotations

import json

import pytest

from aranorm.stemming import (
    ARLStem2Stemmer,
    ARLStemStemmer,
    AraNormLightStemmer,
    BaseStemmer,
    FarasaStemmer,
    StemResult,
    TashaphyneStemmer,
    available_stemmers,
    get_stemmer,
    stem_detailed,
    stem_text,
    stem_word,
    stem_words,
)

# ── Built-in backend (real, verified outputs) ─────────────────────────────────


class TestBuiltinStemmer:
    def test_definite_article_stripped(self) -> None:
        assert AraNormLightStemmer().stem("المدارس") == "مدارس"

    def test_stem_text(self) -> None:
        assert AraNormLightStemmer().stem_text("يكتبون الدروس بانتظام") == "يكتب دروس انتظام"

    def test_stem_words(self) -> None:
        assert AraNormLightStemmer().stem_words(["المدارس", "يكتبون"]) == ["مدارس", "يكتب"]

    def test_agreement_suffix_stripped(self) -> None:
        assert AraNormLightStemmer().stem("وكتبهم") == "كتب"

    def test_is_available(self) -> None:
        assert AraNormLightStemmer.is_available() is True


class TestBuiltinStemmerDiacritics:
    """Fully-vocalized input must stem identically to plain text (v1.16.2).

    Every expected value below was produced by executing the fixed stemmer —
    the invariant is ``stem(diacritized) == stem(plain)``.
    """

    STEMMER = AraNormLightStemmer()

    @pytest.mark.parametrize(
        ("diacritized", "plain"),
        [
            ("كِتَابِهِمْ", "كتابهم"),
            ("الْمَدَارِسِ", "المدارس"),
            ("مُحَمَّد", "محمد"),
            ("يَكْتُبُونَ", "يكتبون"),
            ("وَالْكِتَابِ", "والكتاب"),
            ("مَدَارِس", "مدارس"),
            ("كِتَاب", "كتاب"),
        ],
    )
    def test_diacritized_equals_plain(self, diacritized: str, plain: str) -> None:
        assert self.STEMMER.stem(diacritized) == self.STEMMER.stem(plain)

    def test_vocalized_word_yields_clean_stem(self) -> None:
        # Regression: before the fix this produced the garbage stem 'ِتَابِهِمْ'.
        assert self.STEMMER.stem("كِتَابِهِمْ") == "تاب"

    def test_tatweel_stripped(self) -> None:
        assert self.STEMMER.stem("مـدارس") == self.STEMMER.stem("مدارس") == "مدارس"

    def test_diacritics_only_input(self) -> None:
        assert self.STEMMER.stem("َُِّْ") == ""
        assert self.STEMMER.stem("ـــ") == ""

    def test_vocalized_sentence(self) -> None:
        assert self.STEMMER.stem_text("يَكْتُبُونَ الدُّروسَ بِانْتِظَامٍ") == "يكتب دروس انتظام"

    def test_detailed_result_keeps_original_word(self) -> None:
        result = self.STEMMER.stem_detailed("الْمَدَارِسِ")
        assert result.word == "الْمَدَارِسِ"
        assert result.stem == "مدارس"
        assert result.backend == "builtin"

    def test_opt_out_preserves_raw_form(self) -> None:
        from aranorm.utils.stemmer import ArabicStemmer

        assert ArabicStemmer(strip_diacritics=False).stem("مُحَمَّد") == "مُحَمَّد"

    def test_utils_module_functions_vocalized(self) -> None:
        from aranorm.utils.stemmer import stem as utils_stem
        from aranorm.utils.stemmer import stem_sentence as utils_stem_sentence

        assert utils_stem("الْمَدَارِسِ") == "مدارس"
        assert utils_stem_sentence("يَكْتُبُونَ الدُّروسَ بِانْتِظَامٍ") == "يكتب دروس انتظام"


# ── Convenience functions & registry ─────────────────────────────────────────


class TestRegistryAndConvenience:
    def test_stem_word(self) -> None:
        assert stem_word("المدارس") == "مدارس"

    def test_stem_words(self) -> None:
        assert stem_words(["المدارس", "يكتبون", "الدروس"]) == ["مدارس", "يكتب", "دروس"]

    def test_stem_text(self) -> None:
        assert stem_text("يكتبون الدروس بانتظام") == "يكتب دروس انتظام"

    def test_stem_detailed(self) -> None:
        result = stem_detailed("المدارس")
        assert isinstance(result, StemResult)
        assert result.stem == "مدارس"
        assert result.backend == "builtin"

    def test_get_stemmer_aliases(self) -> None:
        assert isinstance(get_stemmer("builtin"), AraNormLightStemmer)
        assert isinstance(get_stemmer("aranorm"), AraNormLightStemmer)
        # external backends construct when installed and raise the actionable
        # install hint when missing (fail fast at construction)
        for backend, cls, extra in [
            ("tashaphyne", TashaphyneStemmer, "tashaphyne"),
            ("arlstem", ARLStemStemmer, "arlstem"),
            ("arlstem2", ARLStem2Stemmer, "arlstem"),
            ("farasa", FarasaStemmer, "farasa"),
        ]:
            if cls.is_available():
                assert isinstance(get_stemmer(backend), cls)
            else:
                with pytest.raises(ImportError, match=rf"pip install aranorm\[{extra}\]"):
                    get_stemmer(backend)

    def test_get_stemmer_unknown_backend(self) -> None:
        with pytest.raises(ValueError, match="unknown stemmer backend"):
            get_stemmer("nope")

    def test_available_stemmers_shape(self) -> None:
        available = available_stemmers()
        assert set(available) == {"builtin", "tashaphyne", "arlstem", "arlstem2", "farasa"}
        assert available["builtin"] is True

    def test_base_contract(self) -> None:
        assert isinstance(get_stemmer(), BaseStemmer)


# ── Tashaphyne backend (real, verified against tashaphyne 0.3.6) ─────────────


class TestTashaphyneBackend:
    def test_real_tashaphyne_outputs(self) -> None:
        pytest.importorskip("tashaphyne")
        st = TashaphyneStemmer()
        assert st.stem("يكتبون") == "كتب"
        assert st.stem("المدارس") == "مدارس"

    def test_real_tashaphyne_detailed(self) -> None:
        pytest.importorskip("tashaphyne")
        result = TashaphyneStemmer().stem_detailed("يكتبون")
        assert result.stem == "كتب"
        assert result.root == "كتب"
        assert result.prefix == "ي"
        assert result.suffix == "ون"
        assert result.backend == "tashaphyne"

    def test_missing_dependency_message(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import builtins

        real_import = builtins.__import__

        def fake_import(name, *args, **kwargs):
            if name.startswith("tashaphyne"):
                raise ImportError("No module named 'tashaphyne'")
            return real_import(name, *args, **kwargs)

        monkeypatch.setattr(builtins, "__import__", fake_import)
        with pytest.raises(ImportError, match=r"pip install aranorm\[tashaphyne\]"):
            TashaphyneStemmer()


# ── ARLSTem backends (real, verified against nltk) ───────────────────────────


class TestARLStemBackends:
    def test_real_arlstem_outputs(self) -> None:
        pytest.importorskip("nltk")
        st = ARLStemStemmer()
        assert st.stem("يكتبون") == "يكتب"
        assert st.stem("المدارس") == "مدارس"

    def test_real_arlstem2_outputs(self) -> None:
        pytest.importorskip("nltk")
        st = ARLStem2Stemmer()
        assert st.stem("يكتبون") == "يكتب"
        assert st.stem("المدارس") == "مدارس"

    def test_missing_dependency_message(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import builtins

        real_import = builtins.__import__

        def fake_import(name, *args, **kwargs):
            if name.startswith("nltk"):
                raise ImportError("No module named 'nltk'")
            return real_import(name, *args, **kwargs)

        monkeypatch.setattr(builtins, "__import__", fake_import)
        with pytest.raises(ImportError, match=r"pip install aranorm\[arlstem\]"):
            ARLStemStemmer()


# ── Farasa backend ───────────────────────────────────────────────────────────


class TestFarasaBackend:
    def test_missing_dependency_message(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import builtins

        real_import = builtins.__import__

        def fake_import(name, *args, **kwargs):
            if name == "farasa":
                raise ImportError("No module named 'farasa'")
            return real_import(name, *args, **kwargs)

        monkeypatch.setattr(builtins, "__import__", fake_import)
        with pytest.raises(ImportError, match=r"pip install aranorm\[farasa\]"):
            FarasaStemmer()

    def test_real_farasa_requires_java_binaries_or_path(self) -> None:
        # farasapy's own guard: without a binary_path it tries to download
        # the segmenter JAR; with a bogus path it raises an actionable error
        pytest.importorskip("farasa")
        from aranorm.stemming import FarasaStemmer as _Stem

        with pytest.raises(Exception, match="not found"):
            _Stem(binary_path="/nonexistent/FarasaSegmenterJar.jar")


# ── StemResult container ─────────────────────────────────────────────────────


class TestStemResult:
    def test_to_json_roundtrip(self) -> None:
        result = StemResult(word="يكتبون", stem="كتب", backend="tashaphyne", root="كتب", prefix="ي", suffix="ون")
        data = json.loads(result.to_json())
        assert data == {
            "word": "يكتبون",
            "stem": "كتب",
            "backend": "tashaphyne",
            "root": "كتب",
            "prefix": "ي",
            "suffix": "ون",
        }


# ── Availability flags ──────────────────────────────────────────────────────


class TestAvailabilityFlags:
    def test_available_map_matches_class_flags(self) -> None:
        available = available_stemmers()
        assert available["tashaphyne"] == TashaphyneStemmer.is_available()
        assert available["arlstem"] == ARLStemStemmer.is_available()
        assert available["arlstem2"] == ARLStem2Stemmer.is_available()
        assert available["farasa"] == FarasaStemmer.is_available()
