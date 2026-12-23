"""Tests for the one-call corpus toolkit (since 1.46.0).

Every captured value below was executed against the real engine before
being locked here. The 1.46.0 headline contracts:

1. **Pair-decoding fix** — ``overlap_analysis`` used to decode the
   most/least-similar pair from the flat similarity index with a fixed
   row-width division (``k // (n - 1)``), which is only correct for the
   first row of the triangular enumeration. With three documents the
   least-similar pair was reported as ``(1, 1)`` — a document compared
   with itself — instead of the true ``(1, 2)``. The pair list is now
   tracked explicitly, so every reported pair matches an ``"i,j"`` key
   of the returned ``overlap_matrix``.
2. **Serialization parity** — ``CorpusAnalysisResult``,
   ``DocumentStats`` and ``CorpusStopWordsResult`` gained
   ``to_dict()``/``to_json()``; set-valued fields are emitted as sorted
   lists for cross-process determinism (the 1.42.0 determinism family).
3. **One-call surface** — ``corpus/overlap/corpus_compare/
   corpus_stopwords/diff/diff_from_normalization/matrix`` route through
   the exact engines the ``analysis`` subpackage has always exposed.
"""

import json

import pytest

import aranorm
from aranorm import (
    CorpusAnalysisResult,
    CorpusStopWordsResult,
    InvalidTextError,
    OverlapAnalysisResult,
    TextDiffResult,
    SimilarityMatrixResult,
    corpus,
    corpus_compare,
    corpus_stopwords,
    diff,
    diff_from_normalization,
    matrix,
    overlap,
)
from aranorm.analysis.corpus_analyzer import CorpusAnalyzer
from aranorm.analysis.similarity_matrix import TextSimilarityMatrix
from aranorm.analysis.text_diff_report import TextDiffReport
from aranorm.exceptions import InvalidTextError as _InvalidTextErrorFromModule

# Executed before locking (1.46.0): 3 documents, matrix keys 0,1 / 0,2 / 1,2.
THREE_DOCS = [
    "الطالب في المدرسة يكتب الدرس",
    "الطالب في الصف يقرأ الكتاب",
    "المهندس يصمم الجسر الحديدي",
]

# Executed before locking: the corpus used across the 1.46.0 guide.
STOPWORD_CORPUS = ["الطالب في المدرسة", "الطالب في الصف", "المدرسة نظيفة"]

# Executed before locking: the two-text diff pair.
DIFF_A = "أنا سعيد"
DIFF_B = "أنا فرحان"


class TestCorpusBasics:
    def test_captured_document_count(self) -> None:
        stats = corpus(THREE_DOCS)
        assert stats.document_count == 3

    def test_captured_totals(self) -> None:
        stats = corpus(THREE_DOCS)
        assert (stats.total_tokens, stats.total_stop_words, stats.total_content_words) == (14, 2, 12)
        assert stats.corpus_stop_word_ratio == 0.1429
        assert stats.lexical_diversity == 0.9167
        assert (stats.stop_word_vocabulary_size, stats.content_word_vocabulary_size) == (1, 11)
        assert stats.average_stop_word_ratio == 0.1333

    def test_captured_top_words(self) -> None:
        stats = corpus(THREE_DOCS)
        assert stats.top_content_words[:2] == [("الطالب", 2), ("المدرسة", 1)]
        assert stats.top_stop_words[:1] == [("في", 2)]

    def test_captured_document_stats(self) -> None:
        stats = corpus(THREE_DOCS)
        doc0 = stats.documents[0]
        assert doc0.index == 0
        assert doc0.total_tokens == 5
        assert doc0.stop_word_count == 1
        assert doc0.content_word_count == 4
        assert doc0.stop_word_ratio == 0.2
        assert doc0.content_words == ["الطالب", "المدرسة", "يكتب", "الدرس"]
        assert doc0.stop_words_found == {"في"}

    def test_empty_input_is_valid_zero_result(self) -> None:
        stats = corpus([])
        assert isinstance(stats, CorpusAnalysisResult)
        assert stats.document_count == 0
        assert stats.corpus_stop_word_ratio == 0.0
        assert stats.documents == []

    def test_whitespace_documents_are_skipped(self) -> None:
        stats = corpus(["أنا سعيد اليوم", "   ", "", "هو يعمل بجد"])
        assert stats.document_count == 2

    def test_top_n_parameter_forwarded(self) -> None:
        stats = corpus(THREE_DOCS, top_n=3)
        assert len(stats.top_content_words) <= 3

    def test_engine_identity(self) -> None:
        assert corpus(THREE_DOCS).to_dict() == CorpusAnalyzer().analyze(THREE_DOCS).to_dict()

    def test_deterministic_repeat(self) -> None:
        assert corpus(THREE_DOCS).to_json() == corpus(THREE_DOCS).to_json()

    def test_batch_consistency(self) -> None:
        single = corpus(THREE_DOCS)
        for i, doc in enumerate(single.documents):
            solo = corpus([THREE_DOCS[i]]).documents[0]
            # The index field differs by construction (per-doc runs start at 0).
            doc_payload = {k: v for k, v in doc.to_dict().items() if k != "index"}
            solo_payload = {k: v for k, v in solo.to_dict().items() if k != "index"}
            assert doc_payload == solo_payload

    def test_generator_input_is_accepted(self) -> None:
        stats = corpus(t for t in THREE_DOCS)
        assert stats.document_count == 3


class TestCorpusValidation:
    def test_single_str_is_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            corpus("أنا سعيد اليوم")

    def test_non_str_members_are_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            corpus(["أنا سعيد", 42])
        with pytest.raises(InvalidTextError):
            overlap([None, "نص"])
        with pytest.raises(InvalidTextError):
            matrix([{"a": 1}])
        with pytest.raises(InvalidTextError):
            corpus_stopwords([3.5])

    def test_diff_rejects_non_str(self) -> None:
        with pytest.raises(InvalidTextError):
            diff(123, "نص")
        with pytest.raises(InvalidTextError):
            diff("نص", None)


class TestOverlapBasics:
    def test_captured_matrix(self) -> None:
        res = overlap(THREE_DOCS)
        assert res.overlap_matrix == {"0,1": 0.1429, "0,2": 0.0, "1,2": 0.0}
        assert res.document_count == 3
        assert res.average_similarity == 0.0476

    def test_pair_decoding_fix_three_documents(self) -> None:
        # Pre-1.46.0 this reported least_similar_pair == (1, 1, 0.0) — a
        # document paired with itself — because the flat-index decode
        # divided by the fixed row width (n - 1).
        res = overlap(THREE_DOCS)
        assert res.most_similar_pair == (0, 1, 0.1429)
        assert res.least_similar_pair == (0, 2, 0.0)

    def test_reported_pairs_always_match_matrix_keys(self) -> None:
        res = overlap(THREE_DOCS)
        assert f"{res.most_similar_pair[0]},{res.most_similar_pair[1]}" in res.overlap_matrix
        assert f"{res.least_similar_pair[0]},{res.least_similar_pair[1]}" in res.overlap_matrix

    def test_pair_decoding_fix_four_documents(self) -> None:
        texts = [
            "القطة تجلس على السجادة",
            "القطة تنام على السجادة",
            "الكلب يجري في الحديقة",
            "السمك يسبح في الماء",
        ]
        res = overlap(texts)
        for pair in (res.most_similar_pair, res.least_similar_pair):
            key = f"{pair[0]},{pair[1]}"
            assert key in res.overlap_matrix
            assert res.overlap_matrix[key] == pair[2]

    def test_captured_distinctiveness(self) -> None:
        res = overlap(THREE_DOCS)
        assert [d.index for d in res.distinctiveness] == [0, 1, 2]
        assert res.distinctiveness[0].only_in_this_document == ["الدرس", "المدرسة", "يكتب"]
        assert res.distinctiveness[0].shared_vocabulary == ["الطالب"]
        assert res.distinctiveness[0].distinctiveness == 0.75
        assert res.distinctiveness[1].distinctiveness == 0.75
        assert res.distinctiveness[2].distinctiveness == 1.0

    def test_fewer_than_two_documents_yields_empty_pairs(self) -> None:
        res = overlap(["نص واحد فقط"])
        assert isinstance(res, OverlapAnalysisResult)
        assert res.document_count == 1
        assert res.overlap_matrix == {}
        assert res.most_similar_pair is None
        assert res.least_similar_pair is None
        assert res.average_similarity == 0.0
        assert res.distinctiveness == []

    def test_engine_identity(self) -> None:
        engine = CorpusAnalyzer().overlap_analysis(THREE_DOCS)
        assert overlap(THREE_DOCS).to_dict() == engine.to_dict()


class TestCorpusCompare:
    def test_captured_disjoint_stop_words(self) -> None:
        report = corpus_compare(
            ["أنا سعيد اليوم", "أنا سعيد جدا"],
            ["هو يعمل بجد", "هو يعمل دائما"],
        )
        assert report["jaccard_similarity"] == 0.0
        assert report["shared_stop_words"] == set()
        assert "أنا" in report["unique_to_a"]
        assert "هو" in report["unique_to_b"]

    def test_shared_stop_words_overlap(self) -> None:
        report = corpus_compare(["أنا سعيد"], ["أنا فرحان"])
        assert report["shared_stop_words"] == {"أنا"}
        assert report["jaccard_similarity"] == 1.0

    def test_engine_contract_unchanged(self) -> None:
        report = corpus_compare(["أنا سعيد"], ["أنا فرحان"])
        assert set(report.keys()) == {
            "corpus_a",
            "corpus_b",
            "shared_stop_words",
            "unique_to_a",
            "unique_to_b",
            "jaccard_similarity",
        }
        assert isinstance(report["corpus_a"], CorpusAnalysisResult)


class TestCorpusStopwords:
    def test_captured_engine_example(self) -> None:
        res = corpus_stopwords(STOPWORD_CORPUS, min_doc_frequency=2)
        assert sorted(res.extracted_stop_words) == ["الطالب", "المدرسة", "في"]
        assert res.corpus_size == 3
        assert res.vocabulary_size == 5
        assert res.threshold_used == 0.85

    def test_candidate_scores_sorted_descending(self) -> None:
        res = corpus_stopwords(STOPWORD_CORPUS, min_doc_frequency=2)
        scores = [score for _, score in res.candidate_scores]
        assert scores == sorted(scores, reverse=True)

    def test_min_doc_frequency_filter(self) -> None:
        res = corpus_stopwords(STOPWORD_CORPUS, min_doc_frequency=99)
        assert res.extracted_stop_words == frozenset()
        assert res.candidate_scores == []

    def test_empty_corpus(self) -> None:
        res = corpus_stopwords([])
        assert isinstance(res, CorpusStopWordsResult)
        assert res.corpus_size == 0
        assert res.extracted_stop_words == frozenset()


class TestDiff:
    def test_captured_basic_pair(self) -> None:
        pair = diff(DIFF_A, DIFF_B)
        assert (pair.is_identical, pair.changed_count, pair.similarity_ratio) == (False, 1, 0.5)
        assert pair.unchanged_count == 1

    def test_identical_texts(self) -> None:
        pair = diff("نفس النص", "نفس النص")
        assert pair.is_identical is True
        assert pair.inserted_count == 0
        assert pair.deleted_count == 0
        assert pair.changed_count == 0

    def test_insert_and_delete_ops(self) -> None:
        pair = diff("أنا سعيد", "أنا سعيد جداً اليوم")
        assert pair.inserted_count == 2
        assert pair.deleted_count == 0
        ops = [op.op for op in pair.diff]
        assert "insert" in ops

    def test_to_dict_and_to_json_contract(self) -> None:
        pair = diff(DIFF_A, DIFF_B)
        payload = pair.to_dict()
        assert payload["source"] == DIFF_A
        assert payload["target"] == DIFF_B
        assert payload["similarity_ratio"] == 0.5
        assert json.loads(pair.to_json())["unchanged_count"] == 1
        assert isinstance(pair, TextDiffResult)

    def test_engine_identity(self) -> None:
        assert diff(DIFF_A, DIFF_B).to_dict() == TextDiffReport().diff(DIFF_A, DIFF_B).to_dict()

    def test_diff_from_normalization_captured(self) -> None:
        from aranorm import ArabicNormalizationPipeline, PipelineConfig, NormalizationResult

        pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard"))
        normalized = pipeline.process("مُحَمَّد")
        assert isinstance(normalized, NormalizationResult)
        pair = diff_from_normalization("مُحَمَّد", normalized)
        assert pair.source == "مُحَمَّد"
        assert pair.target == "محمد"
        assert pair.is_identical is False
        replaced = [op for op in pair.diff if op.op == "replace"]
        assert replaced and replaced[0].before == ["مُحَمَّد"] and replaced[0].after == ["محمد"]

    def test_diff_from_normalization_rejects_non_result(self) -> None:
        with pytest.raises(InvalidTextError):
            diff_from_normalization("نص", "ليس NormalizationResult")


class TestMatrix:
    def test_captured_three_text_matrix(self) -> None:
        mx = matrix(["نص واحد", "نص واحد آخر", "مختلف تماما"])
        assert (mx.text_count, mx.pair_count) == (3, 3)
        assert mx.matrix[0][1] == mx.matrix[1][0]
        assert mx.closest[0].index_a == 0
        assert mx.closest[0].index_b == 1
        assert mx.closest[0].similarity == 0.6369

    def test_duplicate_pairs_score_one(self) -> None:
        mx = matrix(["نص واحد", "نص واحد"])
        assert len(mx.duplicate_pairs) == 1
        assert mx.duplicate_pairs[0].similarity == 1.0

    def test_find_closest_pairs_threshold_and_top_n(self) -> None:
        mx = matrix(["نص واحد", "نص واحد آخر", "مختلف تماما"])
        top1 = mx.find_closest_pairs(threshold=0.5, top_n=1)
        assert len(top1) == 1
        assert top1[0].similarity >= 0.5

    def test_invalid_score_key_raises_value_error(self) -> None:
        with pytest.raises(ValueError):
            matrix(["نص", "نص آخر"], score_key="not_a_key")

    def test_valid_score_keys_accepted(self) -> None:
        for key in ("jaccard_similarity", "cosine_similarity", "content_jaccard", "content_cosine"):
            mx = matrix(["نص واحد", "نص واحد آخر"], score_key=key)
            assert 0.0 <= mx.matrix[0][1] <= 1.0

    def test_to_dict_contract(self) -> None:
        mx = matrix(["نص واحد", "نص واحد آخر", "مختلف تماما"])
        payload = mx.to_dict()
        assert sorted(payload.keys()) == ["closest_pairs", "duplicate_pairs", "matrix", "pair_count", "text_count"]
        assert isinstance(mx, SimilarityMatrixResult)

    def test_engine_identity(self) -> None:
        engine = TextSimilarityMatrix().analyze(["نص واحد", "نص واحد آخر", "مختلف تماما"])
        surface = matrix(["نص واحد", "نص واحد آخر", "مختلف تماما"])
        assert surface.to_dict() == engine.to_dict()


class TestSerializationDeterminism:
    def test_document_stats_sorted_sets(self) -> None:
        stats = corpus(["في في في الطالب", "الطالب في"])
        payload = stats.documents[0].to_dict()
        assert payload["stop_words_found"] == sorted(payload["stop_words_found"])

    def test_corpus_to_json_roundtrip(self) -> None:
        stats = corpus(THREE_DOCS)
        payload = json.loads(stats.to_json())
        assert payload["document_count"] == 3
        assert payload["lexical_diversity"] == 0.9167
        assert payload["documents"][0]["stop_words_found"] == ["في"]

    def test_stopwords_to_json_sorted(self) -> None:
        res = corpus_stopwords(STOPWORD_CORPUS, min_doc_frequency=2)
        payload = json.loads(res.to_json())
        assert payload["extracted_stop_words"] == sorted(payload["extracted_stop_words"])
        assert payload["corpus_size"] == 3


class TestExportsAndManifest:
    def test_export_count_256(self) -> None:
        assert len(aranorm.__all__) == 313
        assert len(set(aranorm.__all__)) == 313

    def test_new_names_are_reachable(self) -> None:
        for name in (
            "corpus",
            "overlap",
            "corpus_compare",
            "corpus_stopwords",
            "diff",
            "diff_from_normalization",
            "matrix",
            "CorpusAnalysisResult",
            "DocumentStats",
            "DocumentDistinctiveness",
            "OverlapAnalysisResult",
            "CorpusStopWordsResult",
            "TextDiffResult",
            "DiffToken",
            "SimilarityMatrixResult",
            "ClosestPair",
        ):
            assert name in aranorm.__all__
            assert getattr(aranorm, name) is not None

    def test_manifest_corpus_section(self) -> None:
        from aranorm.capabilities import capabilities

        payload = capabilities().to_dict()
        section = payload["corpus"]
        assert section["functions"] == [
            "corpus",
            "overlap",
            "corpus_compare",
            "corpus_stopwords",
            "diff",
            "diff_from_normalization",
            "matrix",
        ]
        assert section["deterministic"] is True
        assert payload["counts"]["public_exports"] == 313
        assert payload["counts"]["cli_commands"] == 75

    def test_invalid_text_error_single_source(self) -> None:
        assert _InvalidTextErrorFromModule is InvalidTextError
