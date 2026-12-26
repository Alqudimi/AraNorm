"""Unit tests for the one-call lexical-texture surface (since 1.39.0).

Every expected value below was captured from a real execution against the
package before being locked here (the strict docs-truthfulness rule).
The cycle also ships two real engine fixes:

1. the filler engine searched a diacritic-stripped copy of the text and
   applied the stripped offsets to the original, so any diacritic or alef
   variant before a phrase corrupted every following span (spans such as
   ``"ً في الوا"`` that did not address the source text); matching now goes
   through a normalised-text/index-map pair, and a shorter lexicon entry
   fully contained in a longer match (والحقيقة inside والحقيقة أن) no
   longer double-counts the same site.
2. the loanword prefix stripper removed only a single conjunction letter,
   so ``التليفون`` / ``التلفزيون`` / ``والراديو`` never matched; the
   definite article ``ال`` (and one glued conjunction on top of it) is now
   stripped before dictionary lookup.
"""

import argparse
import json

import pytest

import aranorm
from aranorm import (
    ComplexityResult,
    FillerResult,
    FillerSpan,
    InvalidTextError,
    LoanwordResult,
    LoanwordSpan,
    RepetitionSpan,
    RootDensityResult,
    complexity,
    fillers,
    loans,
    roots,
)
from aranorm.analysis.complexity_analyzer import ComplexityResult as _EngineComplexityResult
from aranorm.analysis.complexity_analyzer import analyze_complexity
from aranorm.analysis.filler_analyzer import FillerResult as _EngineFillerResult
from aranorm.analysis.filler_analyzer import analyze_fillers
from aranorm.analysis.loanword_analyzer import LoanwordResult as _EngineLoanwordResult
from aranorm.analysis.loanword_analyzer import analyze_loanwords
from aranorm.analysis.root_density_analyzer import RootDensityResult as _EngineRootDensityResult
from aranorm.analysis.root_density_analyzer import analyze_root_density
from aranorm.cli import _cmd_complexity, _cmd_fillers, _cmd_loans, _cmd_roots
from aranorm.lexis import complexity as _surface_complexity
from aranorm.lexis import fillers as _surface_fillers
from aranorm.lexis import loans as _surface_loans
from aranorm.lexis import roots as _surface_roots

# Real texts (outputs captured by execution, 1.39.0).
LOAN_TEXT = "اتصل بي على التليفون وشاهدنا فيلم في التلفزيون، ثم استمعنا الراديو في السيارة — بدا اليوم نورمال وأوكيه"
LATIN_TEXT = "التواصل عبر internet مهم جدا"
PURE_TEXT = "العلم نور والجهل ظلام"
ROOT_TEXT = "العلم نور والجهل ظلام، والعلماء ورثة الأنبياء، ومن العلم يرتفع صاحبه"
FILLER_TEXT = "في الحقيقة هذا المشروع، كما تعلم، يحتاج وقتاً طويلاً في الواقع، والحقيقة أن الوقت ضيق"
REPEAT_TEXT = "النص في الحقيقة ضعيف، النص النص متكرر"
CLEAN_TEXT = "العلم نور والجهل ظلام بلا حشو ولا تكرار"
COMPLEX_TEXT = "استفسرتموهنّ في المستشفيات المُتخصصة"
SIMPLE_TEXT = "قال رأيي في الأمر"


class TestLoansBasics:
    def test_article_prefix_recall(self) -> None:
        # 1.39.0 fix: التليفون / التلفزيون / الراديو now match their bare
        # dictionary entries (ال stripped before lookup).
        result = loans(LOAN_TEXT)
        assert result.label == "loanwords"
        assert result.loanword_count == 5
        assert result.loanword_ratio == pytest.approx(5 / 17)
        assert result.latin_count == 0
        assert result.foreign_density == pytest.approx(5 / 17)
        assert result.word_count == 17
        assert result.samples == ["تليفون", "تلفزيون", "راديو", "نورمال", "أوكيه"]

    def test_glued_conjunction_plus_article(self) -> None:
        # Two prefix layers: والـ on top of الـ.
        result = loans("استمعنا الراديو")
        assert result.loanword_count == 1
        assert result.spans[0].text == "الراديو"
        result = loans("بالتلفزيون")
        assert result.loanword_count == 1

    def test_loan_spans_address_source_text(self) -> None:
        result = loans(LOAN_TEXT)
        for span in result.spans:
            assert isinstance(span, LoanwordSpan)
            assert span.category == "transliterated_loan"
            assert 0 <= span.start < len(LOAN_TEXT)
            assert span.end <= len(LOAN_TEXT)
            assert LOAN_TEXT[span.start : span.end] == span.text

    def test_latin_fragments(self) -> None:
        result = loans(LATIN_TEXT)
        assert result.label == "mixed"
        assert result.latin_count == 1
        assert result.latin_ratio == pytest.approx(0.2)
        assert result.spans[0].category == "latin_fragment"
        assert result.spans[0].text == "internet"
        assert LATIN_TEXT[result.spans[0].start : result.spans[0].end] == "internet"

    def test_pure_arabic_and_empty(self) -> None:
        result = loans(PURE_TEXT)
        assert result.label == "pure_arabic"
        assert result.loanword_count == 0
        assert result.spans == []
        empty = loans("")
        assert empty.label == "pure_arabic"
        assert empty.foreign_density == 0.0
        assert loans("   ").label == "pure_arabic"


class TestLoansPrefixStripper166:
    """The 1.66.0 stripper fix: after the definite article is removed the
    stem's own first consonant is never eaten, so article + loan shapes
    that used to miss (``الكمبيوتر`` → ``مبيوتر``) now match."""

    @pytest.mark.parametrize(
        "surface,expected",
        [
            ("الكمبيوتر", "كمبيوتر"),
            ("اللابتوب", "لابتوب"),
            ("الفيديو", "فيديو"),
            ("الكوبون", "كوبون"),
            ("الفيسبوك", "فيسبوك"),
            ("التليفون", "تليفون"),
            ("الراديو", "راديو"),
            ("التلفزيون", "تلفزيون"),
        ],
    )
    def test_article_plus_loan_stem_preserved(self, surface: str, expected: str) -> None:
        result = loans(surface)
        assert result.loanword_count == 1
        assert result.spans[0].text == surface
        assert result.samples == [expected]

    @pytest.mark.parametrize(
        "surface,expected",
        [
            ("والراديو", "راديو"),
            ("بالتلفزيون", "تلفزيون"),
            ("للتليفون", "تليفون"),
            ("ونورمال", "نورمال"),
        ],
    )
    def test_conjunction_shapes_unchanged(self, surface: str, expected: str) -> None:
        result = loans(surface)
        assert result.loanword_count == 1
        assert result.samples == [expected]

    def test_consonant_initial_dictionary_recall(self) -> None:
        # The full real-prose shape that 1.65.0 and earlier silently missed:
        # every dictionary loan whose stem starts with a conjunction-looking
        # consonant behind the definite article.
        text = "التليفون الراديو الكمبيوتر اللابتوب الموبايل الفيديو الكوبون الإيميل الزوم التويتر الفيسبوك"
        result = loans(text)
        assert result.loanword_count == 11
        assert result.word_count == 11
        assert result.label == "loanwords"
        assert set(result.samples) == {
            "تليفون",
            "راديو",
            "كمبيوتر",
            "لابتوب",
            "موبايل",
            "فيديو",
            "كوبون",
            "ايميل",
            "زوم",
            "تويتر",
            "فيسبوك",
        }

    def test_non_loan_shapes_still_ignored(self) -> None:
        # The fix must not invent matches: plain Arabic words (article +
        # stem) with no dictionary entry stay unmatched.
        assert loans("الكتاب").loanword_count == 0
        assert loans("القلم").loanword_count == 0
        assert loans("العلم نور").loanword_count == 0


class TestRootsBasics:
    def test_root_rich_profile(self) -> None:
        profile = roots(ROOT_TEXT)
        assert profile.label == "root_rich"
        assert profile.root_count == 11
        assert profile.unique_roots == 6
        assert profile.hapax_ratio == pytest.approx(5 / 6)
        assert profile.top_root == {"root": "علم", "frequency": 2}
        assert profile.diversity_index == pytest.approx(0.85)

    def test_sparse_and_empty(self) -> None:
        assert roots(PURE_TEXT).label in ("root_rich", "balanced", "sparse")
        empty = roots("")
        assert empty.label == "sparse"
        assert empty.root_count == 0
        assert empty.diversity_index == 0.0
        assert empty.top_root is None
        assert roots("   ").label == "sparse"


class TestFillersBasics:
    def test_filler_heavy_spans(self) -> None:
        result = fillers(FILLER_TEXT)
        assert result.label == "filler_heavy"
        assert result.filler_count == 3
        assert result.repetition_count == 0
        assert result.filler_density == pytest.approx(0.2)
        assert result.repetition_density == pytest.approx(0.0)
        assert result.word_count == 15
        texts = [(span.text, span.start, span.end) for span in result.filler_spans]
        assert texts == [
            ("في الحقيقة", 0, 10),
            ("في الواقع", 53, 62),
            ("والحقيقة أن", 64, 75),
        ]

    def test_spans_address_source_text_after_diacritics(self) -> None:
        # 1.39.0 fix: the text contains diacritics (الحقيقةِ، جداً) before
        # the later phrases; offsets still slice the real source text.
        result = fillers("قال في الحقيقةِ الوجه بأن الحقيقة واضحة جداً في الواقع")
        assert result.filler_count == 2
        assert result.filler_density == pytest.approx(0.2)
        assert result.word_count == 10
        assert isinstance(result.filler_spans[0], FillerSpan)
        assert isinstance(result.filler_spans[1], FillerSpan)
        texts = [(span.text, span.start, span.end) for span in result.filler_spans]
        assert texts == [("في الحقيقة", 4, 14), ("في الواقع", 45, 54)]

    def test_longest_match_wins_same_site(self) -> None:
        # والحقيقة أن and والحقيقة both match the same source region; the
        # shorter entry must not double-count the site.
        result = fillers("والحقيقة أن الأمر واضح")
        assert result.filler_count == 1
        assert result.filler_spans[0].text == "والحقيقة أن"

    def test_repetitions_detected(self) -> None:
        result = fillers(REPEAT_TEXT)
        assert result.repetition_count == 2
        assert result.repetition_density == pytest.approx(2 / 7)
        first, second = result.repetition_spans
        assert isinstance(first, RepetitionSpan) and isinstance(second, RepetitionSpan)
        assert (first.word, first.first_start, first.second_start, first.second_end) == ("النص", 0, 22, 26)
        assert (second.word, second.first_start, second.second_start, second.second_end) == ("النص", 22, 27, 31)
        assert REPEAT_TEXT[first.second_start : first.second_end] == "النص"

    def test_clean_and_empty(self) -> None:
        assert fillers(CLEAN_TEXT).label == "clean"
        empty = fillers("")
        assert empty.label == "clean"
        assert empty.filler_density == 0.0
        assert empty.filler_spans == []
        assert fillers("   ").label == "clean"


class TestComplexityBasics:
    def test_complex_profile(self) -> None:
        depth = complexity(COMPLEX_TEXT)
        assert depth.label == "complex"
        assert depth.avg_word_length == pytest.approx(7.75)
        assert depth.max_word_length == 11
        assert depth.fused_ratio == pytest.approx(0.75)
        assert depth.length_distribution == {8: 3, 2: 1}
        assert depth.to_dict()["length_distribution"] == {"8": 3, "2": 1}
        assert depth.word_count == 4

    def test_simple_and_empty(self) -> None:
        assert complexity(SIMPLE_TEXT).label in ("simple", "moderate")
        empty = complexity("")
        assert empty.label == "simple"
        assert empty.avg_word_length == 0.0
        assert empty.max_word_length == 0
        assert empty.word_count == 0
        assert complexity("   ").label == "simple"


class TestLexisContract:
    def test_result_identity_with_engine(self) -> None:
        for text in (LOAN_TEXT, LATIN_TEXT, PURE_TEXT, ""):
            assert loans(text).to_dict() == analyze_loanwords(text).to_dict()
        for text in (ROOT_TEXT, PURE_TEXT, ""):
            assert roots(text).to_dict() == analyze_root_density(text).to_dict()
        for text in (FILLER_TEXT, REPEAT_TEXT, CLEAN_TEXT, ""):
            assert fillers(text).to_dict() == analyze_fillers(text).to_dict()
        for text in (COMPLEX_TEXT, SIMPLE_TEXT, ""):
            assert complexity(text).to_dict() == analyze_complexity(text).to_dict()

    def test_result_is_engine_record(self) -> None:
        assert isinstance(loans(LOAN_TEXT), LoanwordResult)
        assert isinstance(loans(LOAN_TEXT), _EngineLoanwordResult)
        assert isinstance(roots(ROOT_TEXT), RootDensityResult)
        assert isinstance(roots(ROOT_TEXT), _EngineRootDensityResult)
        assert isinstance(fillers(FILLER_TEXT), FillerResult)
        assert isinstance(fillers(FILLER_TEXT), _EngineFillerResult)
        assert isinstance(complexity(COMPLEX_TEXT), ComplexityResult)
        assert isinstance(complexity(COMPLEX_TEXT), _EngineComplexityResult)

    def test_deterministic_repeat_calls(self) -> None:
        cases = ((loans, LOAN_TEXT), (roots, ROOT_TEXT), (fillers, FILLER_TEXT), (complexity, COMPLEX_TEXT))
        for function, text in cases:
            first = function(text).to_dict()
            for _ in range(3):
                assert function(text).to_dict() == first

    def test_to_dict_keys_match_cli_json(self) -> None:
        assert set(loans(LOAN_TEXT).to_dict().keys()) == {
            "loanword_count",
            "loanword_ratio",
            "latin_count",
            "latin_ratio",
            "foreign_density",
            "spans",
            "samples",
            "word_count",
            "label",
        }
        assert set(roots(ROOT_TEXT).to_dict().keys()) == {
            "root_count",
            "unique_roots",
            "hapax_ratio",
            "top_root",
            "diversity_index",
            "label",
        }
        assert set(fillers(FILLER_TEXT).to_dict().keys()) == {
            "filler_spans",
            "repetition_spans",
            "filler_count",
            "repetition_count",
            "filler_density",
            "repetition_density",
            "word_count",
            "label",
        }
        assert set(complexity(COMPLEX_TEXT).to_dict().keys()) == {
            "avg_word_length",
            "max_word_length",
            "fused_ratio",
            "length_distribution",
            "word_count",
            "label",
        }

    def test_to_json_roundtrip(self) -> None:
        payload = json.loads(loans(LOAN_TEXT).to_json())
        assert payload["label"] == "loanwords"
        assert payload["spans"][0]["text"] == "التليفون"
        profile = json.loads(roots(ROOT_TEXT).to_json())
        assert profile["top_root"] == {"root": "علم", "frequency": 2}
        noise = json.loads(fillers(FILLER_TEXT).to_json())
        assert noise["filler_spans"][0]["text"] == "في الحقيقة"
        depth = json.loads(complexity(COMPLEX_TEXT).to_json())
        assert depth["length_distribution"] == {"8": 3, "2": 1}

    def test_batch_consistency(self) -> None:
        from aranorm.analysis.complexity_analyzer import ComplexityAnalyzer
        from aranorm.analysis.filler_analyzer import FillerAnalyzer
        from aranorm.analysis.loanword_analyzer import LoanwordAnalyzer
        from aranorm.analysis.root_density_analyzer import RootDensityAnalyzer

        batch = LoanwordAnalyzer().analyze_batch([LOAN_TEXT, PURE_TEXT])
        assert batch[0].to_dict() == loans(LOAN_TEXT).to_dict()
        assert batch[1].to_dict() == loans(PURE_TEXT).to_dict()
        batch = RootDensityAnalyzer().analyze_batch([ROOT_TEXT, ""])
        assert batch[0].to_dict() == roots(ROOT_TEXT).to_dict()
        assert batch[1].to_dict() == roots("").to_dict()
        batch = FillerAnalyzer().analyze_batch([FILLER_TEXT, CLEAN_TEXT])
        assert batch[0].to_dict() == fillers(FILLER_TEXT).to_dict()
        assert batch[1].to_dict() == fillers(CLEAN_TEXT).to_dict()
        batch = ComplexityAnalyzer().analyze_batch([COMPLEX_TEXT, ""])
        assert batch[0].to_dict() == complexity(COMPLEX_TEXT).to_dict()
        assert batch[1].to_dict() == complexity("").to_dict()


class TestLexisCliZeroDrift:
    def test_loans_cli_json_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=LOAN_TEXT, file=None, json=True)
        assert _cmd_loans(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == loans(LOAN_TEXT).to_dict()

    def test_loans_cli_human_matches_surface_label(self, capsys) -> None:
        args = argparse.Namespace(text=LOAN_TEXT, file=None, json=False)
        assert _cmd_loans(args) == 0
        output = capsys.readouterr().out
        assert "Loanwords    : 5 (0.2941)" in output
        assert "loanwords" in output

    def test_roots_cli_json_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=ROOT_TEXT, file=None, json=True)
        assert _cmd_roots(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == roots(ROOT_TEXT).to_dict()

    def test_roots_cli_human_matches_surface_label(self, capsys) -> None:
        args = argparse.Namespace(text=ROOT_TEXT, file=None, json=False)
        assert _cmd_roots(args) == 0
        output = capsys.readouterr().out
        assert "Top root     : علم (x2)" in output
        assert "root_rich" in output

    def test_fillers_cli_json_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=FILLER_TEXT, file=None, json=True)
        assert _cmd_fillers(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == fillers(FILLER_TEXT).to_dict()

    def test_fillers_cli_human_matches_surface_label(self, capsys) -> None:
        args = argparse.Namespace(text=FILLER_TEXT, file=None, json=False)
        assert _cmd_fillers(args) == 0
        output = capsys.readouterr().out
        assert "Label             : filler_heavy" in output
        assert "Filler phrases    : 3" in output

    def test_complexity_cli_json_matches_surface(self, capsys) -> None:
        args = argparse.Namespace(text=COMPLEX_TEXT, file=None, json=True)
        assert _cmd_complexity(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == complexity(COMPLEX_TEXT).to_dict()

    def test_cli_file_input(self, capsys, tmp_path) -> None:
        path = tmp_path / "sample.txt"
        path.write_text(LOAN_TEXT, encoding="utf-8")
        args = argparse.Namespace(text=None, file=str(path), json=True)
        assert _cmd_loans(args) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload == loans(LOAN_TEXT).to_dict()

    def test_cli_missing_file_returns_one(self, capsys) -> None:
        args = argparse.Namespace(text=None, file="/nonexistent/sample.txt", json=False)
        assert _cmd_loans(args) == 1
        assert _cmd_roots(args) == 1
        assert _cmd_fillers(args) == 1
        assert _cmd_complexity(args) == 1
        assert "file not found" in capsys.readouterr().err


class TestLexisExports:
    def test_exported_at_top_level(self) -> None:
        names = (
            "loans",
            "LoanwordResult",
            "LoanwordSpan",
            "roots",
            "RootDensityResult",
            "fillers",
            "FillerResult",
            "FillerSpan",
            "RepetitionSpan",
            "complexity",
            "ComplexityResult",
        )
        for name in names:
            assert hasattr(aranorm, name)
            assert name in aranorm.__all__
        assert aranorm.loans is loans
        assert aranorm.loans is _surface_loans
        assert aranorm.roots is roots
        assert aranorm.roots is _surface_roots
        assert aranorm.fillers is fillers
        assert aranorm.fillers is _surface_fillers
        assert aranorm.complexity is complexity
        assert aranorm.complexity is _surface_complexity
        assert len(aranorm.__all__) == 341

    def test_capability_manifest_section(self) -> None:
        manifest = aranorm.capabilities().to_dict()
        section = manifest["lexis"]
        assert section["functions"] == ["loans", "roots", "fillers", "complexity"]
        assert section["loans_labels"] == ["pure_arabic", "loanwords", "mixed"]
        assert section["roots_labels"] == ["root_rich", "balanced", "sparse"]
        assert section["fillers_labels"] == ["clean", "repetitive", "filler_heavy"]
        assert section["complexity_labels"] == ["simple", "moderate", "complex"]
        assert section["deterministic"] is True
        assert manifest["counts"]["public_exports"] == 341


class TestLexisValidation:
    def test_non_str_raises_invalid_text(self) -> None:
        for function in (loans, roots, fillers, complexity):
            with pytest.raises(InvalidTextError):
                function(12345)  # type: ignore[arg-type]
            with pytest.raises(InvalidTextError):
                function(None)  # type: ignore[arg-type]
            with pytest.raises(InvalidTextError):
                function(["نورمال"])  # type: ignore[arg-type]
