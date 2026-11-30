"""Lemmatization contracts: built-in backend + external backend adapters.

The built-in backend is exercised with real Arabic words (verified
outputs).  External backends (Alma/SinaTools, CAMeL Tools, Farasa) are
exercised through monkeypatched underlying APIs so the adapter logic is
tested without installing the heavy optional dependencies, plus a real
import-surface check when the dependency happens to be present.
"""

from __future__ import annotations

import json

import pytest

from aranorm.lemmatization import (
    AlmaLemmatizer,
    AraNormLemmatizer,
    BaseLemmatizer,
    CamelToolsLemmatizer,
    FarasaLemmatizer,
    LemmaResult,
    SinaToolsLemmatizer,
    available_lemmatizers,
    get_lemmatizer,
    lemmatize,
    lemmatize_detailed,
    lemmatize_words,
)

# ── Built-in backend (real, verified outputs) ─────────────────────────────────


class TestBuiltinLemmatizer:
    def test_present_plural_verb(self) -> None:
        assert AraNormLemmatizer().lemmatize("يكتبون") == "كتب"

    def test_definite_broken_plural(self) -> None:
        assert AraNormLemmatizer().lemmatize("المدارس") == "مدرسة"

    def test_conjunction_plus_noun(self) -> None:
        assert AraNormLemmatizer().lemmatize("والمدارس") == "مدرسة"

    def test_suppletive_verbs(self) -> None:
        lem = AraNormLemmatizer()
        assert lem.lemmatize("يقول") == "قال"
        assert lem.lemmatize("تكون") == "كان"
        assert lem.lemmatize("يرى") == "رأى"

    def test_broken_plurals(self) -> None:
        lem = AraNormLemmatizer()
        assert lem.lemmatize("رجال") == "رجل"
        assert lem.lemmatize("الرجال") == "رجل"
        assert lem.lemmatize("أطفال") == "طفل"

    def test_iterative_tense_prefixes(self) -> None:
        # س + ي stripped in sequence
        assert AraNormLemmatizer().lemmatize("سيكتب") == "كتب"

    def test_guard_words_not_tense_stripped(self) -> None:
        lem = AraNormLemmatizer()
        assert lem.lemmatize("تاريخ") == "تاريخ"
        assert lem.lemmatize("سيارة") == "سيارة"
        # the guard also applies after clitic stripping
        assert lem.lemmatize("والسيارة") == "سيارة"

    def test_waw_root_words_kept(self) -> None:
        # والد is the word "father", not و + الد
        assert AraNormLemmatizer().lemmatize("والد") == "والد"

    def test_function_words_are_own_lemma(self) -> None:
        lem = AraNormLemmatizer()
        assert lem.lemmatize("في") == "في"
        assert lem.lemmatize("على") == "على"

    def test_short_and_empty_input_passthrough(self) -> None:
        lem = AraNormLemmatizer()
        assert lem.lemmatize("") == ""
        assert lem.lemmatize("ق") == "ق"

    def test_lemmatize_text(self) -> None:
        result = AraNormLemmatizer().lemmatize_text("يكتب الولد الدروس في المدارس")
        assert result == "كتب ولد دروس في مدرسة"

    def test_lemmatize_words(self) -> None:
        assert AraNormLemmatizer().lemmatize_words(["المدارس", "يكتبون"]) == ["مدرسة", "كتب"]

    def test_diacritics_and_tatweel_removed(self) -> None:
        assert AraNormLemmatizer().lemmatize("يـكـتـبـون") == "كتب"


# ── Convenience functions & registry ─────────────────────────────────────────


class TestRegistryAndConvenience:
    def test_lemmatize_single_word(self) -> None:
        assert lemmatize("يكتبون") == "كتب"

    def test_lemmatize_multiword_text(self) -> None:
        assert lemmatize("يكتب الولد الدروس في المدارس") == "كتب ولد دروس في مدرسة"

    def test_lemmatize_words_function(self) -> None:
        assert lemmatize_words(["المدارس", "يكتبون"]) == ["مدرسة", "كتب"]

    def test_lemmatize_detailed_result(self) -> None:
        result = lemmatize_detailed("يكتبون")
        assert isinstance(result, LemmaResult)
        assert result.lemma == "كتب"
        assert result.backend == "builtin"
        assert result.to_dict() == {
            "word": "يكتبون",
            "lemma": "كتب",
            "backend": "builtin",
            "pos": None,
            "root": None,
        }

    def test_get_lemmatizer_aliases(self) -> None:
        assert isinstance(get_lemmatizer("builtin"), AraNormLemmatizer)
        assert isinstance(get_lemmatizer("aranorm"), AraNormLemmatizer)
        # external backends construct when installed and raise the
        # actionable install hint when missing (fail fast at construction)
        for backend, cls, extra in [
            ("alma", SinaToolsLemmatizer, "sinatools"),
            ("sinatools", SinaToolsLemmatizer, "sinatools"),
            ("camel", CamelToolsLemmatizer, "camel"),
            ("camel-tools", CamelToolsLemmatizer, "camel"),
        ]:
            if cls.is_available():
                assert isinstance(get_lemmatizer(backend), cls)
            else:
                with pytest.raises(ImportError, match=rf"pip install aranorm\[{extra}\]"):
                    get_lemmatizer(backend)

    def test_alma_is_sinatools_alias(self) -> None:
        # Alma is the lemmatizer shipped inside SinaTools — same class
        assert AlmaLemmatizer is SinaToolsLemmatizer

    def test_get_lemmatizer_unknown_backend(self) -> None:
        with pytest.raises(ValueError, match="unknown lemmatizer backend"):
            get_lemmatizer("nope")

    def test_available_lemmatizers_shape(self) -> None:
        available = available_lemmatizers()
        assert set(available) == {"builtin", "alma", "camel", "farasa"}
        assert available["builtin"] is True

    def test_base_lemmatizer_contract(self) -> None:
        lem = get_lemmatizer()
        assert isinstance(lem, BaseLemmatizer)


# ── LemmaResult container ───────────────────────────────────────────────────


class TestLemmaResult:
    def test_to_json_roundtrip(self) -> None:
        result = LemmaResult(word="يكتبون", lemma="كتب", backend="builtin", pos="فعل", root="ك ت ب")
        data = json.loads(result.to_json())
        assert data == {
            "word": "يكتبون",
            "lemma": "كتب",
            "backend": "builtin",
            "pos": "فعل",
            "root": "ك ت ب",
        }


# ── SinaTools / Alma adapter (monkeypatched backend) ─────────────────────────


class _FakeSinatoolsModule:
    @staticmethod
    def analyze(text, language="MSA", task="full", flag="1"):
        return [
            {
                "token": "ذهب",
                "lemma": "ذَهَبَ",
                "lemma_id": "202001617",
                "root": "ذ ه ب",
                "pos": "فعل ماضي",
                "frequency": "82202",
            }
        ]


class TestSinaToolsAdapter:
    def test_missing_dependency_message(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import builtins

        real_import = builtins.__import__

        def fake_import(name, *args, **kwargs):
            if name.startswith("sinatools"):
                raise ImportError("No module named 'sinatools'")
            return real_import(name, *args, **kwargs)

        monkeypatch.setattr(builtins, "__import__", fake_import)
        with pytest.raises(ImportError, match=r"pip install aranorm\[sinatools\]"):
            SinaToolsLemmatizer()

    def test_adapter_uses_analyze_api(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import aranorm.lemmatization as mod

        monkeypatch.setattr(
            mod.SinaToolsLemmatizer, "_import_backend", staticmethod(lambda: _FakeSinatoolsModule.analyze)
        )
        lem = SinaToolsLemmatizer()
        assert lem.lemmatize("ذهب") == "ذَهَبَ"
        assert lem.lemmatize_words(["ذهب"]) == ["ذَهَبَ"]
        detailed = lem.lemmatize_detailed("ذهب")
        assert detailed.lemma == "ذَهَبَ"
        assert detailed.pos == "فعل ماضي"
        assert detailed.root == "ذ ه ب"

    def test_unknown_token_falls_back_to_surface_form(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import aranorm.lemmatization as mod

        monkeypatch.setattr(
            mod.SinaToolsLemmatizer,
            "_import_backend",
            staticmethod(lambda: lambda text, **kwargs: []),
        )
        lem = SinaToolsLemmatizer()
        assert lem.lemmatize("مهمكوبي") == "مهمكوبي"

    def test_invalid_task_rejected(self) -> None:
        with pytest.raises(ValueError, match="unknown SinaTools task"):
            SinaToolsLemmatizer(task="bogus")

    def test_invalid_flag_rejected(self) -> None:
        with pytest.raises(ValueError, match="unknown SinaTools flag"):
            SinaToolsLemmatizer(flag="9")


# ── CAMeL Tools adapter (monkeypatched backend) ─────────────────────────────


class _FakeAnalysis:
    def __init__(self, lemma: str, pos: str = "verb") -> None:
        self.analysis = {"lemma": lemma, "pos": pos}


class _FakeDisambiguatedWord:
    def __init__(self, lemma: str) -> None:
        self.analyses = [_FakeAnalysis(lemma)]


class _FakeMLEDisambiguator:
    @classmethod
    def pretrained(cls) -> "_FakeMLEDisambiguator":
        return cls()

    def disambiguate(self, words):
        return [_FakeDisambiguatedWord(w + "_lemma") for w in words]


class TestCamelToolsAdapter:
    def test_missing_dependency_message(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import builtins

        real_import = builtins.__import__

        def fake_import(name, *args, **kwargs):
            if name.startswith("camel_tools"):
                raise ImportError("No module named 'camel_tools'")
            return real_import(name, *args, **kwargs)

        monkeypatch.setattr(builtins, "__import__", fake_import)
        with pytest.raises(ImportError, match=r"pip install aranorm\[camel\]"):
            CamelToolsLemmatizer()

    def test_adapter_extracts_top_lemma(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import aranorm.lemmatization as mod

        monkeypatch.setattr(
            mod.CamelToolsLemmatizer,
            "_import_backend",
            staticmethod(lambda: _FakeMLEDisambiguator),
        )
        lem = CamelToolsLemmatizer()
        assert lem.lemmatize_words(["سوف", "نقرأ"]) == ["سوف_lemma", "نقرأ_lemma"]
        assert lem.lemmatize("الكتب") == "الكتب_lemma"

    def test_zero_analysis_falls_back_to_surface(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import aranorm.lemmatization as mod

        class _Empty:
            @classmethod
            def pretrained(cls) -> "_Empty":
                return cls()

            def disambiguate(self, words):
                entry = _FakeDisambiguatedWord.__new__(_FakeDisambiguatedWord)
                entry.analyses = []
                return [entry for _ in words]

        monkeypatch.setattr(
            mod.CamelToolsLemmatizer,
            "_import_backend",
            staticmethod(lambda: _Empty),
        )
        lem = CamelToolsLemmatizer()
        assert lem.lemmatize("الكتب") == "الكتب"

    def test_detailed_includes_pos(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import aranorm.lemmatization as mod

        monkeypatch.setattr(
            mod.CamelToolsLemmatizer,
            "_import_backend",
            staticmethod(lambda: _FakeMLEDisambiguator),
        )
        detailed = CamelToolsLemmatizer().lemmatize_detailed("نقرأ")
        assert detailed.lemma == "نقرأ_lemma"
        assert detailed.pos == "verb"


# ── Farasa adapter ───────────────────────────────────────────────────────────


class TestFarasaAdapter:
    def test_missing_dependency_message(self, monkeypatch: pytest.MonkeyPatch) -> None:
        import builtins

        real_import = builtins.__import__

        def fake_import(name, *args, **kwargs):
            if name == "farasa":
                raise ImportError("No module named 'farasa'")
            return real_import(name, *args, **kwargs)

        monkeypatch.setattr(builtins, "__import__", fake_import)
        with pytest.raises(ImportError, match=r"pip install aranorm\[farasa\]"):
            FarasaLemmatizer(binary_path="/nonexistent/FarasaLemma.jar")

    def test_real_missing_binary_error_is_actionable(self) -> None:
        # farasapy's own guard: the lemmatizer binaries must be downloaded
        # manually from QCRI (verified against farasapy 0.1.1)
        pytest.importorskip("farasa")
        from aranorm.lemmatization import FarasaLemmatizer as _Lem

        with pytest.raises(Exception, match="download"):
            _Lem()  # no binary_path -> farasapy explains the manual download


# ── Optional-dependency presence flags ──────────────────────────────────────


class TestAvailabilityFlags:
    def test_builtin_always_available(self) -> None:
        assert AraNormLemmatizer.is_available() is True

    def test_available_map_matches_class_flags(self) -> None:
        available = available_lemmatizers()
        assert available["alma"] == SinaToolsLemmatizer.is_available()
        assert available["camel"] == CamelToolsLemmatizer.is_available()
        assert available["farasa"] == FarasaLemmatizer.is_available()
