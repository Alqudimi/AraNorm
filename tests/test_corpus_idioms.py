"""Tests for the one-call corpus idiom surface (since 1.67.0).

Every captured value below was executed against the real engine before
being locked here. The 1.67.0 headline contracts:

1. **Zero drift** — the per-document verdicts inside the report agree
   field-for-field with ``idioms(t)`` for every document the detector
   measures: the corpus engine runs the exact default ``IdiomAnalyzer``
   and carries every measurement field (the echoed ``original_text``
   stays out — the report is position-addressed).
2. **Engine-native evidence gate** — the detector short-circuits blank
   documents (empty or whitespace-only) → ``unevidenced``; every
   non-blank document IS measured, so an ``idiom_count`` of zero is a
   real zero reading, never a default.
3. **Corpus aggregates** — ``total_idioms`` over ``docs_with_idioms``,
   the mean/spread family over the documents with evidence, the
   dominant idioms ranked by corpus-wide occurrence over the canonical
   dictionary form, the ``category_distribution`` ranked
   count-descending with lexicographic ties, the most-idiomatic /
   plainest triage with the earlier-index tie rule and deterministic
   recommendations.
"""

import json
import os
import subprocess
import sys

import pytest

import aranorm
from aranorm import (
    IdiomCorpusAnalyzer,
    IdiomCorpusReport,
    IdiomDoc,
    InvalidTextError,
    corpus_idioms,
    idioms,
)
from aranorm.analysis.idiom_corpus import (
    BOILERPLATE_IDIOM_THRESHOLD,
    HEAVY_IDIOM_DOC_THRESHOLD,
    IDIOM_REPORT_LIMIT,
    analyze_corpus_idioms,
)

# Executed before locking (1.67.0): the three-document boilerplate corpus.
BOILERPLATE_CORPUS = [
    "إن شاء الله سافر غداً على أي حال",
    "العلم نور والعمل ثمرة النجاح.",
    "إن شاء الله يوفقهم في النهاية",
]


class TestCapturedBoilerplateCorpus:
    def test_captured_counts(self) -> None:
        report = corpus_idioms(BOILERPLATE_CORPUS)
        assert report.texts_count == 3
        assert (report.evidenced, report.unevidenced) == (3, 0)
        assert (report.total_idioms, report.docs_with_idioms) == (4, 2)

    def test_captured_mean_and_spread(self) -> None:
        report = corpus_idioms(BOILERPLATE_CORPUS)
        assert report.mean_idiom_count == 1.3333
        assert report.idiom_count_std == 0.9428

    def test_captured_dominant_and_categories(self) -> None:
        report = corpus_idioms(BOILERPLATE_CORPUS)
        assert report.dominant_idioms == ["إن شاء الله", "على أي حال", "في النهاية"]
        assert report.category_distribution == {"دعاء": 2, "استدراك": 1, "زمن": 1}

    def test_captured_triage_earlier_index_tie(self) -> None:
        # Documents 0 and 2 tie at two idioms each → most_idiomatic keeps
        # the earlier index; the zero-reading document is the plainest.
        report = corpus_idioms(BOILERPLATE_CORPUS)
        assert report.most_idiomatic == 0
        assert report.plainest == 1

    def test_captured_recommendations(self) -> None:
        report = corpus_idioms(BOILERPLATE_CORPUS)
        assert report.recommendations == [
            '"إن شاء الله" appears 2 time(s) across the corpus — if the fixed expression is '
            "boilerplate, decide an editorial policy (keep for tone, or normalize at the source) "
            "before re-ingesting.",
            "The corpus leans on دعاء expressions (2 occurrence(s)) — route the register audit " "there first.",
        ]

    def test_captured_summary(self) -> None:
        report = corpus_idioms(BOILERPLATE_CORPUS)
        assert report.summary() == (
            "Idioms: 3 text(s) — 3 with idiom evidence + 0 without; 4 fixed expression(s) "
            "over 2 document(s); most idiomatic at index 0."
        )

    def test_captured_document_verdicts(self) -> None:
        report = corpus_idioms(BOILERPLATE_CORPUS)
        doc0 = report.documents[0]
        assert doc0.idiom_count == 2
        assert doc0.unique_idioms == ["إن شاء الله", "على أي حال"]
        assert doc0.categories == ["دعاء", "استدراك"]
        assert doc0.headline() == "إن شاء الله"
        assert doc0.idiom_spans[0].category == "دعاء"
        assert report.documents[1].idiom_count == 0  # a real zero reading
        assert report.documents[1].headline() == "-"
        assert report.documents[2].idiom_count == 2
        assert report.documents[2].categories == ["دعاء", "زمن"]

    def test_captured_span_offsets_source_true(self) -> None:
        text = BOILERPLATE_CORPUS[0]
        doc0 = corpus_idioms([text]).documents[0]
        assert (doc0.idiom_spans[0].start, doc0.idiom_spans[0].end) == (0, 11)
        assert (doc0.idiom_spans[1].start, doc0.idiom_spans[1].end) == (22, 32)
        for span in doc0.idiom_spans:
            assert text[span.start : span.end] == span.text


class TestZeroDrift:
    def test_document_fields_agree_with_idioms(self) -> None:
        for text in BOILERPLATE_CORPUS:
            single = idioms(text)
            doc = corpus_idioms([text]).documents[0]
            assert doc.idiom_count == single.idiom_count, text
            assert doc.unique_idioms == single.unique_idioms, text
            assert doc.categories == list(single.by_category.keys()), text
            assert [(s.text, s.canonical, s.category, s.start, s.end) for s in doc.idiom_spans] == [
                (s.text, s.canonical, s.category, s.start, s.end) for s in single.idioms
            ], text

    def test_analyzer_identity(self) -> None:
        assert IdiomCorpusAnalyzer().analyze(BOILERPLATE_CORPUS) == corpus_idioms(BOILERPLATE_CORPUS)

    def test_thin_wrapper_identity(self) -> None:
        assert analyze_corpus_idioms(BOILERPLATE_CORPUS) == corpus_idioms(BOILERPLATE_CORPUS)


class TestEvidenceGate:
    def test_captured_blank_corpus(self) -> None:
        report = corpus_idioms(["", "   "])
        assert (report.evidenced, report.unevidenced) == (0, 2)
        assert report.total_idioms == 0
        assert report.dominant_idioms == []
        assert report.category_distribution == {}
        assert report.most_idiomatic is None
        assert report.plainest is None
        assert report.summary() == "Idioms: 2 text(s) — 0 with idiom evidence + 2 without."
        assert report.recommendations == [
            "No idiom evidence in any document — the texts may be empty or whitespace-only; "
            "verify with idioms() on individual documents."
        ]

    def test_captured_mixed_gate(self) -> None:
        report = corpus_idioms(
            ["إن شاء الله سافر غداً على أي حال", "العلم نور والعمل ثمرة النجاح.", "إن شاء الله يوفقهم", "   "]
        )
        assert (report.evidenced, report.unevidenced) == (3, 1)
        assert report.total_idioms == 3
        assert report.mean_idiom_count == 1.0
        assert report.idiom_count_std == 0.8165
        assert report.dominant_idioms == ["إن شاء الله", "على أي حال"]
        assert report.category_distribution == {"دعاء": 2, "استدراك": 1}
        assert report.recommendations[0] == (
            "1 document(s) carry no idiom evidence — review them individually with idioms()."
        )
        # The blank document keeps input order and a zero verdict.
        assert report.documents[3].idiom_count == 0

    def test_punctuation_only_document_is_measured(self) -> None:
        # Punctuation-only text is NOT blank — the detector measures it
        # and a zero idiom_count is a real zero reading.
        report = corpus_idioms(["!!! ???"])
        assert (report.evidenced, report.unevidenced) == (1, 0)
        assert report.documents[0].idiom_count == 0

    def test_gate_thresholds(self) -> None:
        assert HEAVY_IDIOM_DOC_THRESHOLD == 3
        assert BOILERPLATE_IDIOM_THRESHOLD == 2
        assert IDIOM_REPORT_LIMIT == 10


class TestTriageAndRecommendations:
    def test_captured_heavy_document_routing(self) -> None:
        report = corpus_idioms(["في الحقيقة إن شاء الله على أي حال مرة أخرى", "العلم نور"])
        assert report.documents[0].idiom_count == 4
        assert report.documents[0].unique_idioms == ["في الحقيقة", "إن شاء الله", "على أي حال", "مرة أخرى"]
        assert report.most_idiomatic == 0
        assert report.recommendations[0] == (
            "Document at index 0 is the most idiomatic (4 fixed expression(s)) — review its "
            "register first: idioms often signal informal or dialectal flavor; its spans are "
            "the audit trail."
        )

    def test_captured_zero_idiom_corpus(self) -> None:
        report = corpus_idioms(["العلم نور والعمل ثمرة النجاح.", "المدرسة نظيفة والحديقة واسعة"])
        assert report.total_idioms == 0
        assert report.evidenced == 2
        assert report.recommendations == [
            "The corpus carries no fixed expressions — a formal register confirmed; keep "
            "idioms() in the pipeline for future intakes."
        ]

    def test_dominant_capped_and_deterministic(self) -> None:
        report = corpus_idioms(BOILERPLATE_CORPUS * 5)
        assert len(report.dominant_idioms) <= IDIOM_REPORT_LIMIT
        # 15 documents (5 copies of 3): determinism means identical JSON.
        assert report.to_json() == corpus_idioms(BOILERPLATE_CORPUS * 5).to_json()


class TestValidation:
    def test_bare_string_rejected(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            corpus_idioms("إن شاء الله")
        assert "corpus_idioms() expects an iterable of str documents, got a single str" in str(exc.value)

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            corpus_idioms(["نص", 42])
        assert "document at index 1 is int, expected str" in str(exc.value)

    def test_analyzer_bare_string_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            IdiomCorpusAnalyzer().analyze("إن شاء الله")


class TestEmptyAndSerialization:
    def test_empty_corpus(self) -> None:
        report = corpus_idioms([])
        assert report.texts_count == 0
        assert report.documents == []
        assert report.most_idiomatic is None
        assert report.plainest is None
        assert report.summary() == "Empty corpus."
        assert report.recommendations == []

    def test_generator_input(self) -> None:
        report = corpus_idioms(t for t in BOILERPLATE_CORPUS)
        assert report.texts_count == 3
        assert report.evidenced == 3

    def test_to_dict_json_roundtrip(self) -> None:
        report = corpus_idioms(BOILERPLATE_CORPUS)
        payload = report.to_dict()
        assert json.loads(report.to_json()) == payload
        assert payload["total_idioms"] == 4
        assert payload["dominant_idioms"][0] == "إن شاء الله"
        assert payload["category_distribution"] == {"دعاء": 2, "استدراك": 1, "زمن": 1}
        assert payload["documents"][0]["idiom_spans"][0]["canonical"] == "إن شاء الله"

    def test_byte_identical_json_across_hash_seeds(self) -> None:
        code = "from aranorm import corpus_idioms; " f"print(corpus_idioms({BOILERPLATE_CORPUS!r}).to_json())"
        outs = []
        for seed in ("0", "1", "12345"):
            env = dict(os.environ, PYTHONHASHSEED=seed)
            outs.append(subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env).stdout)
        assert outs[0] == outs[1] == outs[2]

    def test_cli_idiomsreport_json(self, capsys) -> None:
        from aranorm.cli import main

        import tempfile

        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as fh:
            fh.write("\n".join(BOILERPLATE_CORPUS) + "\n")
            path = fh.name
        try:
            assert main(["idiomsreport", "-f", path, "--json"]) == 0
            payload = json.loads(capsys.readouterr().out)
            assert payload["texts_count"] == 3
            assert payload["total_idioms"] == 4
            assert payload["texts"] == BOILERPLATE_CORPUS
            assert payload["most_idiomatic"] == 0
        finally:
            os.unlink(path)


class TestSurfaceWiring:
    def test_exported_names(self) -> None:
        for name in (
            "corpus_idioms",
            "IdiomCorpusAnalyzer",
            "IdiomCorpusReport",
            "IdiomDoc",
        ):
            assert hasattr(aranorm, name), name
            assert name in aranorm.__all__, name

    def test_report_type(self) -> None:
        assert isinstance(corpus_idioms(BOILERPLATE_CORPUS), IdiomCorpusReport)
        assert isinstance(corpus_idioms(BOILERPLATE_CORPUS).documents[0], IdiomDoc)
