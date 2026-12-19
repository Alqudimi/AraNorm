"""Unit tests for the one-call comparison surface (since 1.26.0).

Every expected value below was captured from a real execution against the
package before being locked here (the strict docs-truthfulness rule).
"""

import json
import random

import pytest

from aranorm import (
    InvalidTextError,
    SimilarityMatch,
    DeduplicationResult,
    DuplicateRecord,
    compare_texts,
    deduplicate,
    most_similar,
    similarity,
)
from aranorm.analysis.text_comparator import SimilarityResult, TextComparator

# Real outputs captured by execution (1.26.0).
SENT_A = "أنا سعيد اليوم"
SENT_B = "أنا فرحان اليوم"
SENT_QUERY = "الطقس جميل اليوم"


class TestSimilarityBasics:
    def test_returns_float(self) -> None:
        assert isinstance(similarity("مرحبا", "مرحبا"), float)

    def test_pair_real_output(self) -> None:
        assert similarity(SENT_A, SENT_B) == 0.1

    def test_market_pair_real_output(self) -> None:
        # 1.46.0 stop-word list cleanup: السوق (a market) is no longer a
        # false stop word, so both texts keep one more shared token.
        assert similarity("ذهب أحمد إلى السوق", "ذهب أحمد إلى السوق صباحاً") == 0.7683

    def test_reflexive_content_text_is_one(self) -> None:
        assert similarity(SENT_QUERY, SENT_QUERY) == 1.0

    def test_empty_strings_score_half(self) -> None:
        # Documented engine semantics: no content words → content_cosine 0.0.
        assert similarity("", "") == 0.5

    def test_empty_against_content_is_low(self) -> None:
        assert similarity("", SENT_QUERY) < 0.5

    def test_symmetric(self) -> None:
        assert similarity("كتاب مفيد جداً", "كتاب مفيد") == similarity("كتاب مفيد", "كتاب مفيد جداً")

    def test_non_str_text_a_raises(self) -> None:
        with pytest.raises(InvalidTextError):
            similarity(123, SENT_QUERY)  # type: ignore[arg-type]

    def test_non_str_text_b_raises(self) -> None:
        with pytest.raises(InvalidTextError):
            similarity(SENT_QUERY, None)  # type: ignore[arg-type]


class TestCompareTexts:
    def test_returns_engine_result_type(self) -> None:
        result = compare_texts(SENT_A, SENT_B)
        assert isinstance(result, SimilarityResult)

    def test_real_verdict_and_metrics(self) -> None:
        result = compare_texts(SENT_A, SENT_B)
        assert result.verdict == "different"
        assert result.overall_similarity == 0.1
        assert result.jaccard_similarity == 0.5

    def test_shared_tokens_real_output(self) -> None:
        result = compare_texts(SENT_A, SENT_B)
        assert sorted(result.shared_tokens) == ["أنا", "اليوم"]

    def test_parity_with_engine_object(self) -> None:
        engine_result = TextComparator().compare(SENT_A, SENT_B)
        assert compare_texts(SENT_A, SENT_B) == engine_result

    def test_score_parity_with_similarity(self) -> None:
        assert compare_texts("كتاب مفيد", "كتاب مفيد جداً").overall_similarity == similarity(
            "كتاب مفيد", "كتاب مفيد جداً"
        )

    def test_to_dict_is_json_serializable(self) -> None:
        payload = compare_texts(SENT_A, SENT_B).to_dict()
        json.dumps(payload, ensure_ascii=False)
        assert payload["verdict"] == "different"

    def test_empty_strings_accepted(self) -> None:
        result = compare_texts("", "")
        assert result.verdict == "similar"
        assert result.overall_similarity == 0.5

    def test_non_str_raises(self) -> None:
        with pytest.raises(InvalidTextError):
            compare_texts(SENT_A, 3.14)  # type: ignore[arg-type]


class TestMostSimilar:
    CANDIDATES = ["الجو جميل اليوم", "ذهبت إلى السوق صباحاً", "الطقس سيء جداً"]

    def test_returns_matches(self) -> None:
        matches = most_similar(SENT_QUERY, self.CANDIDATES)
        assert all(isinstance(match, SimilarityMatch) for match in matches)
        assert len(matches) == 3

    def test_best_match_real_output(self) -> None:
        matches = most_similar(SENT_QUERY, self.CANDIDATES)
        assert matches[0].text == "الجو جميل اليوم"
        assert matches[0].similarity == 0.45
        assert matches[0].verdict == "somewhat_similar"

    def test_sorted_descending(self) -> None:
        matches = most_similar(SENT_QUERY, self.CANDIDATES)
        scores = [match.similarity for match in matches]
        assert scores == sorted(scores, reverse=True)

    def test_ties_keep_candidate_order(self) -> None:
        matches = most_similar("رغبتُ في القراءة", ["أكل التفاح سريعاً", "شرب الحليب بارداً"])
        # Both score 0 against the query; original order must be preserved.
        assert [match.text for match in matches] == ["أكل التفاح سريعاً", "شرب الحليب بارداً"]

    def test_match_carries_full_result(self) -> None:
        matches = most_similar(SENT_QUERY, self.CANDIDATES)
        assert isinstance(matches[0].result, SimilarityResult)
        assert matches[0].result.overall_similarity == matches[0].similarity
        assert matches[0].to_dict() == {"text": "الجو جميل اليوم", "similarity": 0.45, "verdict": "somewhat_similar"}

    def test_top_n_one_real_output(self) -> None:
        matches = most_similar(SENT_QUERY, self.CANDIDATES, top_n=1)
        assert [(match.text, match.similarity) for match in matches] == [("الجو جميل اليوم", 0.45)]

    def test_top_n_zero_is_empty(self) -> None:
        assert most_similar(SENT_QUERY, self.CANDIDATES, top_n=0) == []

    def test_top_n_none_returns_all(self) -> None:
        assert len(most_similar(SENT_QUERY, self.CANDIDATES, top_n=None)) == 3

    def test_empty_candidates(self) -> None:
        assert most_similar("أي شيء", []) == []

    def test_negative_top_n_raises(self) -> None:
        with pytest.raises(ValueError):
            most_similar(SENT_QUERY, self.CANDIDATES, top_n=-1)

    def test_boolean_top_n_raises(self) -> None:
        with pytest.raises(ValueError):
            most_similar(SENT_QUERY, self.CANDIDATES, top_n=True)

    def test_single_string_candidates_raises(self) -> None:
        with pytest.raises(TypeError):
            most_similar(SENT_QUERY, "الجو جميل اليوم")  # type: ignore[arg-type]

    def test_non_str_candidate_raises(self) -> None:
        with pytest.raises(InvalidTextError):
            most_similar(SENT_QUERY, ["الجو جميل اليوم", 42])  # type: ignore[list-item]

    def test_non_str_query_raises(self) -> None:
        with pytest.raises(InvalidTextError):
            most_similar(None, self.CANDIDATES)  # type: ignore[arg-type]


class TestDeduplicate:
    CORPUS = [
        "أهلاً وسهلاً بكم في الموقع",
        "أهلاً وسهلاً بكم في الموقع!",
        "الطقس جميل اليوم",
        "الطقس جميل اليوم جداً",
        "ذهب أحمد إلى السوق",
    ]

    def test_real_kept_indices(self) -> None:
        result = deduplicate(self.CORPUS)
        assert result.kept_indices == [0, 2, 4]

    def test_real_kept_texts(self) -> None:
        result = deduplicate(self.CORPUS)
        assert result.kept == ["أهلاً وسهلاً بكم في الموقع", "الطقس جميل اليوم", "ذهب أحمد إلى السوق"]

    def test_exact_duplicate_recorded(self) -> None:
        result = deduplicate(self.CORPUS)
        record = result.duplicates[0]
        assert isinstance(record, DuplicateRecord)
        assert (record.index, record.duplicate_of, record.similarity, record.verdict) == (1, 0, 1.0, "identical")

    def test_near_duplicate_recorded_real_score(self) -> None:
        result = deduplicate(self.CORPUS)
        record = result.duplicates[1]
        assert (record.index, record.duplicate_of, record.similarity, record.verdict) == (3, 2, 0.95, "identical")

    def test_counts_real_output(self) -> None:
        result = deduplicate(self.CORPUS)
        assert result.duplicate_count == 2
        assert result.input_count == 5
        assert result.threshold == 0.85

    def test_first_occurrence_wins(self) -> None:
        result = deduplicate(["نص مكرر تماماً", "نص مكرر تماماً", "نص مكرر تماماً"])
        assert result.kept == ["نص مكرر تماماً"]
        assert result.kept_indices == [0]
        assert [record.index for record in result.duplicates] == [1, 2]
        assert all(record.duplicate_of == 0 for record in result.duplicates)

    def test_exact_equality_always_duplicates(self) -> None:
        # Stop-word-only repeats: engine score would be 0.5, but a repeated
        # line is a repeated line — exact equality wins over the quirk.
        result = deduplicate(["من في من", "من في من"], threshold=0.85)
        assert result.duplicate_count == 1
        assert result.duplicates[0].similarity == 1.0

    def test_low_threshold_catches_more(self) -> None:
        strict = deduplicate(self.CORPUS, threshold=0.95)
        loose = deduplicate(self.CORPUS, threshold=0.5)
        assert len(loose.duplicates) >= len(strict.duplicates)

    def test_threshold_one_keeps_only_exact_or_perfect(self) -> None:
        result = deduplicate(self.CORPUS, threshold=1.0)
        # The punctuation variant scores 1.0; the جداً variant scores 0.95 and stays.
        assert result.kept_indices == [0, 2, 3, 4]
        assert [record.index for record in result.duplicates] == [1]

    def test_no_duplicates_passes_through(self) -> None:
        result = deduplicate(["كتاب مفيد", "طعام لذيذ", "رحلة ممتعة"])
        assert result.kept == ["كتاب مفيد", "طعام لذيذ", "رحلة ممتعة"]
        assert result.duplicates == []
        assert result.duplicate_count == 0

    def test_empty_corpus(self) -> None:
        result = deduplicate([])
        assert result.kept == []
        assert result.kept_indices == []
        assert result.duplicate_count == 0
        assert result.input_count == 0

    def test_empty_strings_deduplicated(self) -> None:
        result = deduplicate(["", ""])
        assert result.kept == [""]
        assert result.duplicates[0].similarity == 1.0

    def test_to_dict_is_json_serializable(self) -> None:
        payload = json.loads(deduplicate(self.CORPUS).to_json())
        assert sorted(payload.keys()) == [
            "duplicate_count",
            "duplicates",
            "input_count",
            "kept",
            "kept_indices",
            "threshold",
        ]
        assert isinstance(payload, DeduplicationResult) is False
        assert payload["duplicate_count"] == 2

    def test_isinstance_result_type(self) -> None:
        assert isinstance(deduplicate(self.CORPUS), DeduplicationResult)
        assert isinstance(deduplicate(self.CORPUS).duplicates[0], DuplicateRecord)

    def test_single_string_raises(self) -> None:
        with pytest.raises(TypeError):
            deduplicate("نص واحد فقط")  # type: ignore[arg-type]

    def test_threshold_out_of_range_raises(self) -> None:
        with pytest.raises(ValueError):
            deduplicate(["نص"], threshold=1.5)
        with pytest.raises(ValueError):
            deduplicate(["نص"], threshold=-0.1)

    def test_boolean_threshold_raises(self) -> None:
        with pytest.raises(ValueError):
            deduplicate(["نص"], threshold=True)

    def test_non_str_item_raises(self) -> None:
        with pytest.raises(InvalidTextError):
            deduplicate(["ok", 42])  # type: ignore[list-item]


class TestParityContracts:
    def test_random_pairs_match_engine(self) -> None:
        random.seed(7)
        words = [
            "العلم",
            "العمل",
            "نور",
            "رفعة",
            "الطقس",
            "جميل",
            "اليوم",
            "ذهب",
            "أحمد",
            "السوق",
            "جداً",
            "صباحاً",
            "كتاب",
            "مفيد",
        ]
        engine = TextComparator()
        for _ in range(30):
            text_a = " ".join(random.choices(words, k=random.randint(1, 6)))
            text_b = " ".join(random.choices(words, k=random.randint(1, 6)))
            assert similarity(text_a, text_b) == engine.compare(text_a, text_b).overall_similarity

    def test_shared_comparator_is_reused(self) -> None:
        # The one-call surface shares one lazily built comparator (the
        # measured ≈ 72× hot-path win documented in the changelog).
        import sys

        similarity("استدعاء أول", "للبناء")
        similarity_module = sys.modules["aranorm.similarity"]
        assert similarity_module._default_comparator is not None
        comparator = similarity_module._default_comparator
        similarity("استدعاء ثانٍ", "آخر")
        assert similarity_module._default_comparator is comparator

    def test_similar_matches_rank_by_similarity(self) -> None:
        ranked = TextComparator().rank_by_similarity(SENT_QUERY, TestMostSimilar.CANDIDATES)
        matches = most_similar(SENT_QUERY, TestMostSimilar.CANDIDATES)
        assert [match.text for match in matches] == [text for text, _ in ranked]
        assert [match.similarity for match in matches] == [result.overall_similarity for _, result in ranked]
