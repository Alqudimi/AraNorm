"""Tests for the one-call n-gram & collocation surface (1.47.0).

Covers captured-output basics (values locked from real executions),
surface/engine identity, determinism, the canonical-key contract,
stop-word filtering, KWIC offset addressing, serialization, validation,
CLI zero-drift and the exports/manifest count pins.
"""

from __future__ import annotations

import json

import pytest

import aranorm
from aranorm import collocations, concordance, ngrams
from aranorm.analysis.ngram_analyzer import (
    NGramAnalyzer,
    analyze_collocations,
    analyze_concordance,
    analyze_ngrams,
)
from aranorm.cli import main
from aranorm.exceptions import InvalidTextError

ENERGY_TEXT = (
    "تعد الطاقة الشمسية من أهم مصادر الطاقة النظيفة في العالم. "
    "وتنمو مشاريع الطاقة الشمسية بسرعة كبيرة في الدول العربية، "
    "لأن الطاقة الشمسية متوفرة طول العام في تلك الدول. "
    "كما تدعم الحكومات أبحاث الطاقة المتجددة لتقليل الاعتماد على النفط."
)
SCIENCE_TEXT = "العلم يبني صاحبه، والعمل يرفع صاحبه. العلم نور والعمل حياة."


class TestNGramsBasics:
    def test_captured_bigrams(self) -> None:
        result = ngrams(ENERGY_TEXT, n=2)
        assert (result.total_tokens, result.total_ngrams, result.unique_ngrams) == (38, 22, 20)
        assert result.entries[0].ngram == ["الطاقه", "الشمسيه"]
        assert result.entries[0].count == 3
        assert result.entries[0].rank == 1
        assert round(result.entries[0].relative_frequency, 6) == 0.136364
        assert result.entries[0].first_positions == [1, 12, 20]
        assert [e.ngram for e in result.entries[1:4]] == [
            ["تعد", "الطاقه"],
            ["اهم", "مصادر"],
            ["مصادر", "الطاقه"],
        ]

    def test_captured_trigrams(self) -> None:
        result = ngrams(ENERGY_TEXT, n=3)
        assert result.entries[0].ngram == ["تعد", "الطاقه", "الشمسيه"]
        assert result.entries[0].count == 1
        assert round(result.entries[0].relative_frequency, 6) == 0.0625

    def test_unigrams_match_content_words(self) -> None:
        result = ngrams(ENERGY_TEXT, n=1)
        assert result.entries[0].ngram == ["الطاقه"]
        assert result.entries[0].count == 5

    def test_stopword_filter_off_keeps_function_pairs(self) -> None:
        result = ngrams(ENERGY_TEXT, n=2, ignore_stopwords=False)
        assert (result.total_ngrams, result.unique_ngrams) == (37, 35)
        assert result.entries[0].ngram == ["الطاقه", "الشمسيه"]
        assert ["الشمسيه", "من"] in [e.ngram for e in result.entries[:5]]

    def test_n_exceeds_tokens_is_empty(self) -> None:
        result = ngrams("كلمة", n=3)
        assert result.total_tokens == 1
        assert result.total_ngrams == 0
        assert result.entries == []

    def test_empty_text_is_zero(self) -> None:
        result = ngrams("")
        assert result.total_tokens == 0
        assert result.total_ngrams == 0
        assert result.entries == []
        assert ngrams("   ").total_tokens == 0

    def test_punctuation_stripped_from_phrases(self) -> None:
        result = ngrams(SCIENCE_TEXT, n=2)
        for entry in result.entries:
            for word in entry.ngram:
                assert word[-1] not in ".,،؟!؛:"


class TestCollocationsBasics:
    def test_captured_pmi_top_pair(self) -> None:
        result = collocations(ENERGY_TEXT)
        assert (result.total_tokens, result.total_pairs, result.unique_pairs) == (38, 22, 20)
        assert result.pairs[0].pair == ["الطاقه", "الشمسيه"]
        assert result.pairs[0].count == 3
        assert round(result.pairs[0].pmi, 6) == 2.574692
        assert result.pairs[0].rank == 1

    def test_min_count_filters_singletons(self) -> None:
        result = collocations(ENERGY_TEXT, min_count=1)
        assert len(result.pairs) > 1
        default = collocations(ENERGY_TEXT)
        assert len(default.pairs) == 1  # only الطاقه الشمسيه repeats

    def test_exclude_stopwords_drops_function_pairs(self) -> None:
        result = collocations(ENERGY_TEXT, min_count=1, exclude_stopwords=False)
        pairs = {tuple(p.pair) for p in result.pairs}
        assert ("من", "اهم") in pairs  # function-word pair kept when not excluded

    def test_short_text_no_repeats_is_empty(self) -> None:
        result = collocations("العلم نور والعلم حياة")
        assert result.pairs == []
        assert result.total_pairs > 0  # pairs were considered, none repeated

    def test_empty_text_zero_pairs(self) -> None:
        result = collocations("")
        assert (result.total_tokens, result.total_pairs, result.unique_pairs) == (0, 0, 0)


class TestConcordanceBasics:
    def test_captured_kwic(self) -> None:
        result = concordance(ENERGY_TEXT, "الطاقة")
        assert result.keyword == "الطاقة"
        assert result.matched_keyword == "الطاقه"
        assert result.match_count == 5
        assert result.total_tokens == 38
        assert result.lines[0].left == ["تعد"]
        assert result.lines[0].right == ["الشمسية", "من", "أهم", "مصادر", "الطاقة"]

    def test_offsets_address_original_text(self) -> None:
        result = concordance(ENERGY_TEXT, "الطاقة")
        for line in result.lines:
            assert ENERGY_TEXT[line.char_offset : line.char_offset + 6] == "الطاقة"

    def test_diacritics_insensitive_match(self) -> None:
        result = concordance(SCIENCE_TEXT, "العِلْم")
        assert result.match_count == 2
        assert result.matched_keyword == "العلم"
        assert result.lines[0].keyword == "العلم"

    def test_whole_word_no_stemming(self) -> None:
        result = concordance("العلم نور وعلماء العلم يجتهدون", "العلم")
        assert result.match_count == 2  # علماء is NOT matched

    def test_not_found_is_zero(self) -> None:
        result = concordance(ENERGY_TEXT, "الكمبيوتر")
        assert result.match_count == 0
        assert result.lines == []
        assert result.total_occurrences == 0

    def test_width_and_max_lines_bounds(self) -> None:
        result = concordance(ENERGY_TEXT, "الطاقة", width=2)
        assert all(len(line.left) <= 2 and len(line.right) <= 2 for line in result.lines)
        capped = concordance(ENERGY_TEXT, "الطاقة", max_lines=2)
        assert len(capped.lines) == 2
        assert capped.match_count == 5  # total occurrences unchanged


class TestSurfaceEngineIdentity:
    def test_ngrams_matches_engine(self) -> None:
        engine_result = NGramAnalyzer(top_n=20, ignore_stopwords=True).analyze(ENERGY_TEXT, n=2)
        surface_result = ngrams(ENERGY_TEXT, n=2)
        assert surface_result == engine_result

    def test_collocations_matches_engine(self) -> None:
        engine_result = NGramAnalyzer(top_n=10, min_count=2, exclude_stopwords=True).collocations(ENERGY_TEXT)
        surface_result = collocations(ENERGY_TEXT)
        assert surface_result == engine_result

    def test_concordance_matches_engine(self) -> None:
        engine_result = NGramAnalyzer(width=5, max_lines=20).concordance(ENERGY_TEXT, "الطاقة")
        surface_result = concordance(ENERGY_TEXT, "الطاقة")
        assert surface_result == engine_result

    def test_module_level_wrappers_match(self) -> None:
        assert analyze_ngrams(ENERGY_TEXT, 2) == ngrams(ENERGY_TEXT, 2)
        assert analyze_collocations(ENERGY_TEXT) == collocations(ENERGY_TEXT)
        assert analyze_concordance(ENERGY_TEXT, "الطاقة") == concordance(ENERGY_TEXT, "الطاقة")

    def test_deterministic_repeat(self) -> None:
        first = ngrams(ENERGY_TEXT, n=2)
        second = ngrams(ENERGY_TEXT, n=2)
        assert first.to_dict() == second.to_dict()
        assert collocations(ENERGY_TEXT).to_dict() == collocations(ENERGY_TEXT).to_dict()


class TestValidation:
    def test_non_str_text_raises(self) -> None:
        for bad in (123, None, [ENERGY_TEXT], 4.5):
            with pytest.raises(InvalidTextError):
                ngrams(bad)
            with pytest.raises(InvalidTextError):
                collocations(bad)
            with pytest.raises(InvalidTextError):
                concordance(bad, "الطاقة")

    def test_non_str_keyword_raises(self) -> None:
        with pytest.raises(InvalidTextError):
            concordance(ENERGY_TEXT, 123)

    def test_n_bounds(self) -> None:
        with pytest.raises(ValueError):
            ngrams(ENERGY_TEXT, n=0)
        with pytest.raises(ValueError):
            ngrams(ENERGY_TEXT, n=-1)
        with pytest.raises(InvalidTextError):
            ngrams(ENERGY_TEXT, n="2")


class TestSerialization:
    def test_ngram_result_roundtrip(self) -> None:
        result = ngrams(ENERGY_TEXT, n=2)
        payload = result.to_dict()
        assert payload["n"] == 2
        assert payload["ignore_stopwords"] is True
        assert payload["entries"][0]["ngram"] == ["الطاقه", "الشمسيه"]
        assert json.loads(result.to_json()) == payload

    def test_collocation_result_roundtrip(self) -> None:
        result = collocations(ENERGY_TEXT)
        payload = result.to_dict()
        assert payload["pairs"][0]["pair"] == ["الطاقه", "الشمسيه"]
        assert round(payload["pairs"][0]["pmi"], 6) == 2.574692
        assert json.loads(result.to_json()) == payload

    def test_concordance_result_roundtrip(self) -> None:
        result = concordance(ENERGY_TEXT, "الطاقة")
        payload = result.to_dict()
        assert payload["matched_keyword"] == "الطاقه"
        assert len(payload["lines"]) == 5
        assert json.loads(result.to_json()) == payload


class TestCLI:
    ENERGY_ARG = (
        "تعد الطاقة الشمسية من أهم مصادر الطاقة النظيفة. وتنمو مشاريع الطاقة الشمسية بسرعة."
        " لأن الطاقة الشمسية متوفرة طول العام."
    )

    def test_ngrams_human_output(self, capsys) -> None:
        assert main(["ngrams", self.ENERGY_ARG]) == 0
        out = capsys.readouterr().out
        assert "Tokens           : 19" in out
        # 1.51.0 stop-word dictionary fix: fewer false stops keep one more window
        assert "N-grams kept     : 14" in out
        assert "الطاقه الشمسيه" in out
        assert "x3" in out
        assert "(21.43%)" in out

    def test_ngrams_json(self, capsys) -> None:
        assert main(["ngrams", self.ENERGY_ARG, "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["total_tokens"] == 19
        assert payload["entries"][0]["ngram"] == ["الطاقه", "الشمسيه"]

    def test_collocations_human_output(self, capsys) -> None:
        assert main(["collocations", self.ENERGY_ARG]) == 0
        out = capsys.readouterr().out
        assert "الطاقه الشمسيه" in out
        assert "pmi=" in out

    def test_collocations_min_count_one(self, capsys) -> None:
        assert main(["collocations", "العلم نور والعلم حياة", "--min-count", "1"]) == 0
        out = capsys.readouterr().out
        assert "pmi=" in out

    def test_concordance_human_output(self, capsys) -> None:
        assert main(["concordance", self.ENERGY_ARG, "الطاقة"]) == 0
        out = capsys.readouterr().out
        assert "Matches          : 4" in out
        assert "⟦الطاقة⟧" in out

    def test_concordance_json(self, capsys) -> None:
        assert main(["concordance", self.ENERGY_ARG, "الطاقة", "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["match_count"] == 4
        assert payload["lines"][0]["char_offset"] == 4

    def test_concordance_width_flag(self, capsys) -> None:
        assert main(["concordance", self.ENERGY_ARG, "الطاقة", "--width", "1", "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert all(len(line["left"]) <= 1 and len(line["right"]) <= 1 for line in payload["lines"])

    def test_missing_file_returns_1(self, capsys) -> None:
        assert main(["ngrams", "--file", "/nonexistent/file.txt"]) == 1
        assert main(["collocations", "--file", "/nonexistent/file.txt"]) == 1
        assert main(["concordance", "--file", "/nonexistent/file.txt", "الطاقة"]) == 1

    def test_help_lists_commands(self, capsys) -> None:
        try:
            main(["--help"])
        except SystemExit:
            pass
        out = capsys.readouterr().out
        assert "ngrams" in out
        assert "collocations" in out
        assert "concordance" in out

    def test_total_command_count_is_63(self) -> None:
        from aranorm.cli import _build_parser

        parser = _build_parser()
        for action in parser._actions:
            if hasattr(action, "choices") and action.choices and "ngrams" in str(action.choices):
                assert len(action.choices) == 80
                break


class TestExportsAndManifest:
    def test_export_count_266(self) -> None:
        assert len(aranorm.__all__) == 333
        assert len(set(aranorm.__all__)) == 333
        assert "ngrams" in aranorm.__all__
        assert "collocations" in aranorm.__all__
        assert "concordance" in aranorm.__all__
        assert "NGramResult" in aranorm.__all__
        assert "CollocationResult" in aranorm.__all__
        assert "ConcordanceResult" in aranorm.__all__

    def test_manifest_counts(self) -> None:
        manifest = aranorm.capabilities().to_dict()
        assert manifest["counts"]["public_exports"] == 333
        assert manifest["counts"]["cli_commands"] == 80

    def test_manifest_ngrams_section(self) -> None:
        manifest = aranorm.capabilities().to_dict()
        section = manifest["ngrams"]
        assert section["functions"] == ["ngrams", "collocations", "concordance"]
        assert section["engines"] == ["NGramAnalyzer"]
        assert section["offset_addressable"] is True
        assert section["deterministic"] is True

    def test_cli_summary_registered(self) -> None:
        from aranorm.capabilities import _CLI_COMMAND_SUMMARIES

        assert _CLI_COMMAND_SUMMARIES["ngrams"] == "Recurring content n-gram phrases (bigrams, trigrams, ...)"
        assert _CLI_COMMAND_SUMMARIES["collocations"] == "Statistically significant adjacent word pairs (PMI)"
        assert _CLI_COMMAND_SUMMARIES["concordance"] == "Keyword-in-context (KWIC) lines with char offsets"
