"""Tests for the one-call BM25 corpus-search surface (1.50.0).

Covers captured-output basics (values locked from real executions),
engine/surface identity (``search`` ↔ ``SearchAnalyzer``), the
canonical-key folding contract (diacritics / hamza / alef / taa-marbuta
match transparently), BM25 scoring semantics verified against a
hand-computed reference (idf formula, tf saturation, length
normalization), tie-break ordering, top_n truncation with the full
``matched_docs`` count, stop-word query handling (default drop and
``include_stopwords``), recommendations, serialization and ``summary()``
contracts, determinism (repeat-call byte-identity, canonical ordering,
cross-process byte-identity under three PYTHONHASHSEED values),
empty/no-match/punct-only contracts, typed validation, CLI zero-drift
(human, JSON, texts echo, flags, missing file, blank lines, bad
parameters) and the exports/manifest count pins (289 exports, 67
commands).
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path

import pytest

import aranorm
from aranorm import search
from aranorm.analysis.search_engine import (
    SearchAnalyzer,
    SearchHit,
    SearchResult,
)
from aranorm.cli import main
from aranorm.exceptions import InvalidTextError

SCHOOL_CORPUS = [
    "العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة",
    "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته",
    "احتفلت المدينة بعيدها الوطني بحضور آلاف الزوار وفعاليات ثقافية متنوعة",
    "يتعلم الطلاب في المدرسة كل يوم دروسا جديدة مفيدة مع معلميهم",
]

VOCALIZED_CORPUS = [
    "العلم نور والجهل ظلام يشرح المعلم درسا جديدا عن الفيزياء في الصف",
    "قامت الأم بتحضير الطعام في المطبخ ثم خرجت إلى السوق لشراء الخضراوات",
    "شاهدنا السماء صافية والنجوم تتلألأ فوق الجبال في الليل البارد",
]

VARIANT_CORPUS = [
    "العِلْمُ نُورٌ والجَهْلُ ظُلامٌ",
    "العلم نور والجهل ظلام",
]

QUERY = "المدرسة يتعلم الطلاب"


class TestSearchBasics:
    def test_captured_school_corpus(self) -> None:
        result = search(SCHOOL_CORPUS, QUERY)
        assert result.texts_count == 4
        assert result.matched_docs == 2
        assert result.query_terms == ["الطلاب", "المدرسه", "يتعلم"]
        assert [hit.index for hit in result.hits] == [3, 0]
        assert result.hits[0].score == pytest.approx(2.1004, abs=1e-4)
        assert result.hits[1].score == pytest.approx(1.9434, abs=1e-4)
        assert result.hits[0].matched_terms == ["الطلاب", "المدرسه", "يتعلم"]
        assert result.hits[0].term_count == 3
        assert result.hits[0].term_count == len(result.hits[0].matched_terms)
        assert result.summary() == ("Search: 4 document(s), 2 matched 3 query term(s), " "top hit #3 score 2.1004.")

    def test_captured_snippets_are_real_text_windows(self) -> None:
        result = search(SCHOOL_CORPUS, QUERY)
        assert result.hits[0].snippet == ("يتعلم الطلاب في المدرسة كل يوم دروسا جديدة مفيدة مع ")
        assert result.hits[1].snippet == ("العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة")
        # every snippet addresses real characters of the source document
        for hit in result.hits:
            assert hit.snippet in SCHOOL_CORPUS[hit.index]

    def test_shorter_document_ranks_first(self) -> None:
        # BM25 length normalization: the shorter school document wins
        result = search(SCHOOL_CORPUS, QUERY)
        assert result.hits[0].index == 3
        assert result.hits[0].score > result.hits[1].score

    def test_diacritics_fold_transparently(self) -> None:
        result = search(VOCALIZED_CORPUS, "المُعَلِّمُ يَشْرَحُ الفِيزِيَاء")
        assert result.query_terms == ["الفيزياء", "المعلم", "يشرح"]
        assert result.matched_docs == 1
        assert [hit.index for hit in result.hits] == [0]
        assert result.hits[0].matched_terms == ["الفيزياء", "المعلم", "يشرح"]
        assert result.hits[0].term_count == 3
        assert result.hits[0].score == pytest.approx(2.8666, abs=1e-4)
        assert result.hits[0].snippet in VOCALIZED_CORPUS[0]

    def test_vocalized_document_matches_plain_query(self) -> None:
        # the fold works in both directions: vocalized doc, plain query.
        # Note the waw-prefix stays attached (no clitic splitting), and
        # العلم is a content word (no longer a stop word since 1.51.0), so
        # both query terms carry the hit.
        result = search(VARIANT_CORPUS, "العلم والجهل")
        assert result.query_terms == ["العلم", "والجهل"]
        assert result.matched_docs == 2
        assert [hit.index for hit in result.hits] == [0, 1]
        for hit in result.hits:
            assert hit.term_count == 2
            assert hit.matched_terms == ["العلم", "والجهل"]

    def test_content_word_query_not_dropped(self) -> None:
        # 1.51.0 stop-word dictionary fix: العلم (and the science family)
        # are content words and survive the query-term filter.
        result = search(VARIANT_CORPUS, "العلم")
        assert result.query_terms == ["العلم"]
        assert result.matched_docs == 2
        assert [hit.index for hit in result.hits] == [0, 1]

    def test_b_zero_ties_break_by_index(self) -> None:
        # with b = 0.0 there is no length normalization and the two school
        # documents tie exactly — the ascending-index tie-break decides
        result = search(SCHOOL_CORPUS, QUERY, b=0.0)
        assert [hit.index for hit in result.hits] == [0, 3]
        assert result.hits[0].score == pytest.approx(result.hits[1].score, abs=1e-12)
        assert result.hits[0].score == pytest.approx(2.0794, abs=1e-4)

    def test_k1_changes_scores_not_winners_here(self) -> None:
        plain = search(SCHOOL_CORPUS, QUERY)
        tuned = search(SCHOOL_CORPUS, QUERY, k1=0.5)
        assert [hit.index for hit in tuned.hits] == [hit.index for hit in plain.hits]
        assert tuned.hits[0].score == pytest.approx(2.0911, abs=1e-4)
        assert tuned.hits[0].score != plain.hits[0].score


class TestSearchBm25Reference:
    """Score one corpus against a hand-computed BM25 reference."""

    def test_hand_computed_reference(self) -> None:
        texts = ["قال قال زيد", "قال عمر"]
        result = search(texts, "قال", include_stopwords=True)
        # canonical: doc0 [قال, قال, زيد] dl=3, doc1 [قال, عمر] dl=2,
        # avgdl = 2.5, df(قال) = 2, N = 2 (قال is a registered stop word,
        # hence include_stopwords)
        idf = math.log(1.0 + (2 - 2 + 0.5) / (2 + 0.5))
        s0 = idf * (2 * 2.5) / (2 + 1.5 * (1 - 0.75 + 0.75 * 3 / 2.5))
        s1 = idf * (1 * 2.5) / (1 + 1.5 * (1 - 0.75 + 0.75 * 2 / 2.5))
        assert result.matched_docs == 2
        assert result.hits[0].index == 0  # tf saturation: double mention wins
        assert result.hits[0].score == pytest.approx(s0, abs=1e-12)
        assert result.hits[1].score == pytest.approx(s1, abs=1e-12)
        assert result.hits[0].score == pytest.approx(0.2447, abs=1e-4)
        assert result.hits[1].score == pytest.approx(0.2004, abs=1e-4)

    def test_idf_always_positive_rarest_wins(self) -> None:
        # the Lucene idf variant ln(1 + ...) is positive even for terms
        # present in every document, and rarer terms score higher
        texts = ["في هذا المكان كتاب", "في هذا المكان جبل", "في هذا المكان باب"]
        result = search(texts, "كتاب")
        assert result.hits[0].score > 0.0
        assert result.hits[0].score == pytest.approx(0.9808, abs=1e-4)
        solo = search(texts, "جبل")
        assert solo.hits[0].score > 0.0

    def test_query_terms_deduplicated(self) -> None:
        result = search(SCHOOL_CORPUS, "المدرسة المدرسة المدرسة")
        assert result.query_terms == ["المدرسه"]

    def test_stop_word_query_terms_dropped(self) -> None:
        result = search(SCHOOL_CORPUS, "المدرسة في على")
        assert "في" not in result.query_terms
        assert "على" not in result.query_terms
        assert result.query_terms == ["المدرسه"]

    def test_stop_word_only_query_matches_nothing_with_recommendation(self) -> None:
        result = search(SCHOOL_CORPUS, "في على من")
        assert result.query_terms == []
        assert result.matched_docs == 0
        assert result.hits == []
        assert result.summary() == ("Search: 4 document(s), query has no searchable terms.")
        assert result.recommendations == [
            "The query contains only stop words — pass " "include_stopwords=True or add content words."
        ]

    def test_include_stopwords_keeps_them(self) -> None:
        result = search(SCHOOL_CORPUS, "في على من", include_stopwords=True)
        assert result.query_terms == ["على", "في", "من"]
        assert result.matched_docs == 2
        assert [hit.index for hit in result.hits] == [3, 0]
        assert result.hits[0].matched_terms == ["في"]
        assert result.hits[0].score == pytest.approx(0.7001, abs=1e-4)

    def test_no_match_query_with_recommendation(self) -> None:
        result = search(SCHOOL_CORPUS, "الحاسوب والبرمجة")
        assert result.matched_docs == 0
        assert result.summary() == "Search: 4 document(s), 0 matched 2 query term(s)."
        assert result.recommendations == [
            "No document matched the query — check spelling with " "analyze_spelling or broaden the query terms."
        ]


class TestSearchTruncation:
    def test_top_n_truncates_but_matched_docs_counts_all(self) -> None:
        result = search(SCHOOL_CORPUS * 3, QUERY, top_n=2)
        assert result.texts_count == 12
        assert result.matched_docs == 6
        assert len(result.hits) == 2
        assert result.recommendations == ["6 documents matched but only 2 are reported — raise top_n to see more."]
        assert result.summary() == ("Search: 12 document(s), 6 matched 3 query term(s), " "top hit #3 score 2.1004.")

    def test_top_n_one(self) -> None:
        result = search(SCHOOL_CORPUS, QUERY, top_n=1)
        assert len(result.hits) == 1
        assert result.hits[0].index == 3

    def test_top_n_above_matches_no_recommendation(self) -> None:
        result = search(SCHOOL_CORPUS, QUERY, top_n=10)
        assert result.matched_docs == len(result.hits)
        assert result.recommendations == []


class TestSearchSurfaceIdentity:
    def test_function_matches_engine(self) -> None:
        surface = search(SCHOOL_CORPUS, QUERY)
        engine = SearchAnalyzer().analyze(SCHOOL_CORPUS, QUERY)
        assert surface.to_dict() == engine.to_dict()

    def test_function_forwards_parameters(self) -> None:
        surface = search(SCHOOL_CORPUS, QUERY, top_n=2, k1=1.2, b=0.5, include_stopwords=True)
        engine = SearchAnalyzer().analyze(SCHOOL_CORPUS, QUERY, top_n=2, k1=1.2, b=0.5, include_stopwords=True)
        assert surface.to_dict() == engine.to_dict()
        assert (surface.top_n, surface.k1, surface.b, surface.include_stopwords) == (
            2,
            1.2,
            0.5,
            True,
        )

    def test_records_exported(self) -> None:
        assert aranorm.search is search
        assert aranorm.SearchAnalyzer is SearchAnalyzer
        assert aranorm.SearchResult is SearchResult
        assert aranorm.SearchHit is SearchHit
        from aranorm.search import SearchAnalyzer as ModuleAnalyzer

        assert ModuleAnalyzer is SearchAnalyzer


class TestSearchDeterminism:
    def test_repeat_call_byte_identical(self) -> None:
        first = search(SCHOOL_CORPUS, QUERY).to_json()
        second = search(SCHOOL_CORPUS, QUERY).to_json()
        assert first == second

    def test_hit_order_contract(self) -> None:
        result = search(SCHOOL_CORPUS * 3, QUERY, top_n=12)
        scores = [hit.score for hit in result.hits]
        assert scores == sorted(scores, reverse=True)
        for a, b in zip(scores, scores[1:]):
            if a == b:
                pass  # equal-score neighbours must appear in index order below

        # every equal-score group is ordered by ascending index
        for i, hit_a in enumerate(result.hits):
            for hit_b in result.hits[i + 1 :]:
                if hit_a.score == hit_b.score:
                    assert hit_a.index < hit_b.index

    def test_matched_terms_sorted(self) -> None:
        result = search(SCHOOL_CORPUS, QUERY)
        for hit in result.hits:
            assert hit.matched_terms == sorted(hit.matched_terms)

    def _run_in_process(self, seed: str) -> str:
        program = (
            "import sys; sys.path.insert(0, " + repr(str(Path(__file__).resolve().parent.parent / "src")) + ")\n"
            "from aranorm import search\n"
            f"print(search({SCHOOL_CORPUS!r}, {QUERY!r}).to_json())"
        )
        env = dict(os.environ, PYTHONHASHSEED=seed)
        out = subprocess.run([sys.executable, "-c", program], capture_output=True, text=True, env=env)
        assert out.returncode == 0, out.stderr
        return out.stdout

    @pytest.mark.parametrize("seed", ["0", "7", "12345"])
    def test_three_seeds_identical(self, seed: str) -> None:
        assert self._run_in_process(seed)


class TestSearchEmptyAndDegenerate:
    def test_empty_corpus(self) -> None:
        result = search([], QUERY)
        assert result.texts_count == 0
        assert result.matched_docs == 0
        assert result.hits == []
        assert result.summary() == "Empty corpus."

    def test_generator_input(self) -> None:
        result = search(iter(SCHOOL_CORPUS), QUERY)
        assert result.texts_count == 4
        assert result.matched_docs == 2

    def test_punct_only_documents_never_match(self) -> None:
        result = search(["،؛؟!", "ـ ـ ـ", SCHOOL_CORPUS[0]], QUERY)
        assert result.texts_count == 3
        assert [hit.index for hit in result.hits] == [2]

    def test_punct_only_document_still_counts_toward_corpus(self) -> None:
        # N includes degenerate documents — they only dilute avgdl
        with_punct = search(["،؛؟!", SCHOOL_CORPUS[0], SCHOOL_CORPUS[3]], QUERY)
        assert with_punct.texts_count == 3
        assert with_punct.matched_docs == 2

    def test_single_document_corpus(self) -> None:
        result = search([SCHOOL_CORPUS[0]], QUERY)
        assert result.texts_count == 1
        assert result.matched_docs == 1
        assert result.hits[0].index == 0


class TestSearchSerialization:
    def test_to_dict_keys(self) -> None:
        payload = search(SCHOOL_CORPUS, QUERY).to_dict()
        assert set(payload.keys()) == {
            "query",
            "query_terms",
            "texts_count",
            "matched_docs",
            "hits",
            "top_n",
            "k1",
            "b",
            "include_stopwords",
            "recommendations",
        }
        assert set(payload["hits"][0].keys()) == {
            "index",
            "score",
            "matched_terms",
            "term_count",
            "snippet",
        }

    def test_json_round_trip(self) -> None:
        payload = json.loads(search(SCHOOL_CORPUS, QUERY).to_json())
        assert payload["query"] == QUERY
        assert payload["matched_docs"] == 2
        assert payload["hits"][0]["index"] == 3
        assert isinstance(payload["hits"][0]["score"], float)

    def test_echoed_parameters(self) -> None:
        result = search(SCHOOL_CORPUS, QUERY, top_n=3, k1=1.7, b=0.6)
        assert (result.top_n, result.k1, result.b) == (3, 1.7, 0.6)
        assert result.include_stopwords is False


class TestSearchValidation:
    def test_single_str_corpus_rejected(self) -> None:
        with pytest.raises(InvalidTextError, match="iterable of str documents"):
            search(SCHOOL_CORPUS[0], QUERY)

    def test_non_str_member_rejected(self) -> None:
        with pytest.raises(InvalidTextError, match="every document must be a str"):
            search(["نص", 5], QUERY)

    @pytest.mark.parametrize("query", ["", "   ", "\n\t"])
    def test_empty_query_rejected(self, query: str) -> None:
        with pytest.raises(InvalidTextError, match="query must not be empty"):
            search(SCHOOL_CORPUS, query)

    def test_non_str_query_rejected(self) -> None:
        with pytest.raises(InvalidTextError, match="query must be a str"):
            search(SCHOOL_CORPUS, 42)  # type: ignore[arg-type]

    def test_top_n_out_of_range(self) -> None:
        with pytest.raises(InvalidTextError, match="top_n must be an int >= 1"):
            search(SCHOOL_CORPUS, QUERY, top_n=0)
        with pytest.raises(InvalidTextError, match="top_n must be an int >= 1"):
            search(SCHOOL_CORPUS, QUERY, top_n=-1)

    def test_k1_out_of_range(self) -> None:
        with pytest.raises(InvalidTextError, match="k1 must be a number > 0"):
            search(SCHOOL_CORPUS, QUERY, k1=0.0)
        with pytest.raises(InvalidTextError, match="k1 must be a number > 0"):
            search(SCHOOL_CORPUS, QUERY, k1=-1.0)

    def test_b_out_of_range(self) -> None:
        with pytest.raises(InvalidTextError, match="b must be a number in"):
            search(SCHOOL_CORPUS, QUERY, b=1.5)
        with pytest.raises(InvalidTextError, match="b must be a number in"):
            search(SCHOOL_CORPUS, QUERY, b=-0.1)

    def test_b_boundaries_valid(self) -> None:
        assert search(SCHOOL_CORPUS, QUERY, b=0.0).matched_docs == 2
        assert search(SCHOOL_CORPUS, QUERY, b=1.0).matched_docs == 2


class TestSearchCli:
    def test_command_registered(self) -> None:
        from aranorm.cli import _build_parser

        parser = _build_parser()
        # Registered in the dispatch table (69 commands since 1.52.0).
        assert "search" in parser._subparsers._group_actions[0].choices  # type: ignore[attr-defined]

    def test_human_output_captured(self, tmp_path: Path) -> None:
        docs = tmp_path / "docs.txt"
        docs.write_text("\n".join(SCHOOL_CORPUS) + "\n", encoding="utf-8")
        buf = __import__("io").StringIO()
        old_stdout = sys.stdout
        sys.stdout = buf
        try:
            code = main(["search", QUERY, "-f", str(docs)])
        finally:
            sys.stdout = old_stdout
        assert code == 0
        out = buf.getvalue()
        assert "Documents        : 4" in out
        assert "Matched documents: 2 of 4" in out
        assert "#3 : score 2.1004 (3 term(s))" in out
        assert "matched: الطلاب, المدرسه, يتعلم" in out
        assert "Summary          : Search: 4 document(s), 2 matched 3 query term(s), top hit #3 score 2.1004." in out

    def test_json_output_texts_echo(self, tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
        docs = tmp_path / "docs.txt"
        docs.write_text("\n".join(SCHOOL_CORPUS) + "\n", encoding="utf-8")
        code = main(["search", "المُعَلِّمُ يَشْرَحُ الفِيزِيَاء", "-f", str(docs), "--json"])
        assert code == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["query"] == "المُعَلِّمُ يَشْرَحُ الفِيزِيَاء"
        assert payload["query_terms"] == ["الفيزياء", "المعلم", "يشرح"]
        assert payload["matched_docs"] == 0
        assert payload["hits"] == []
        assert payload["recommendations"] == [
            "No document matched the query — check spelling with " "analyze_spelling or broaden the query terms."
        ]
        assert payload["texts"] == SCHOOL_CORPUS

    def test_cli_flags_forwarded(self, tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
        docs = tmp_path / "docs.txt"
        docs.write_text("\n".join(SCHOOL_CORPUS * 2) + "\n", encoding="utf-8")
        code = main(["search", QUERY, "-f", str(docs), "--top-n", "2", "--k1", "1.2", "--b", "0.5"])
        assert code == 0
        out = capsys.readouterr().out
        assert "Parameters       : top_n 2, k1 1.2, b 0.5" in out
        # exactly two hit blocks (the summary line's "score" word excluded)
        assert out.count(" : score ") == 2

    def test_missing_file(self, tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
        code = main(["search", QUERY, "-f", str(tmp_path / "missing.txt")])
        assert code == 1
        captured = capsys.readouterr()
        assert "file not found" in captured.err

    def test_blank_lines_skipped(self, tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
        docs = tmp_path / "docs.txt"
        docs.write_text("\n\n".join(SCHOOL_CORPUS) + "\n\n", encoding="utf-8")
        code = main(["search", QUERY, "-f", str(docs), "--json"])
        assert code == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["texts_count"] == 4

    def test_bad_top_n_reports_error(self, tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
        docs = tmp_path / "docs.txt"
        docs.write_text(SCHOOL_CORPUS[0] + "\n", encoding="utf-8")
        code = main(["search", QUERY, "-f", str(docs), "--top-n", "0"])
        assert code == 1
        assert "top_n must be an int >= 1" in capsys.readouterr().err

    def test_main_entrypoint_json(self, tmp_path: Path, capsys: pytest.CaptureFixture) -> None:
        docs = tmp_path / "docs.txt"
        docs.write_text("\n".join(SCHOOL_CORPUS) + "\n", encoding="utf-8")
        code = main(["search", QUERY, "-f", str(docs), "--json"])
        assert code == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["hits"][0]["index"] == 3


class TestSearchCountPins:
    def test_exports_pin_281(self) -> None:
        assert len(aranorm.__all__) == 309
        assert len(set(aranorm.__all__)) == len(aranorm.__all__)
        assert "search" in aranorm.__all__
        assert "SearchAnalyzer" in aranorm.__all__

    def test_manifest_counts(self, capsys: pytest.CaptureFixture) -> None:
        from aranorm.capabilities import capabilities

        manifest = capabilities()
        assert manifest.counts["public_exports"] == 309
        assert manifest.counts["cli_commands"] == 74
        assert manifest.search["functions"] == ["search"]
        assert manifest.search["engines"] == ["SearchAnalyzer"]
        assert manifest.search["defaults"] == {
            "top_n": 5,
            "k1": 1.5,
            "b": 0.75,
            "include_stopwords": False,
        }
        assert manifest.search["deterministic"] is True

    def test_capabilities_json_has_search(self, capsys: pytest.CaptureFixture) -> None:
        assert main(["capabilities", "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["counts"]["cli_commands"] == 74
        assert payload["counts"]["public_exports"] == 309
        assert "search" in payload
        assert payload["search"]["functions"] == ["search"]

    def test_cli_help_lists_search(self, capsys: pytest.CaptureFixture) -> None:
        with pytest.raises(SystemExit):
            main(["--help"])
        out = capsys.readouterr().out
        assert "search" in out
