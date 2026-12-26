"""Tests for the one-call corpus rhetorical-figure surface (since 1.68.0).

Every captured value below was executed against the real engine before
being locked here. The 1.68.0 headline contracts:

1. **Zero drift** — the per-document verdicts inside the report agree
   field-for-field with ``figurate(t)`` for every document the detector
   measures: the corpus engine runs the exact default
   ``FigurateAnalyzer`` and carries every measurement field (the
   engine's ``traces`` echo stays out — it repeats the detector's own
   weight configuration — while the offset-true ``occurrences`` stay
   source-true).
2. **Engine-native evidence gate** — the detector returns its zero
   default for blank documents (empty or whitespace-only) →
   ``unevidenced``; every non-blank document IS measured, so a zero
   ``figure_index`` is a real zero reading (a plain, literal
   document), never a default.
3. **Corpus aggregates** — ``total_figures`` over ``docs_with_figures``,
   the mean/spread family over the documents with evidence, the
   ``figure_distribution`` ranked count-descending with lexicographic
   ties, the ``label_distribution`` in the canonical richness order
   (plain / moderate / rich), the most-figurative / most-literal
   triage with the earlier-index tie rule and deterministic
   recommendations.
"""

import json
import os
import subprocess
import sys

import pytest

import aranorm
from aranorm import (
    FigurativeCorpusAnalyzer,
    FigurativeCorpusReport,
    FigurativeDoc,
    InvalidTextError,
    corpus_figurative,
    figurate,
)
from aranorm.analysis.figurative_corpus import (
    FIGURE_LABEL_ORDER,
    HEAVY_FIGURE_DOC_THRESHOLD,
    analyze_corpus_figurative,
)

# Executed before locking (1.68.0): the five-document style-audit corpus.
STYLE_CORPUS = [
    "كالسهم ينطلق الصبر عناد البعوض والعلم نور والجهل ظلام",
    "العلم نور والعمل ثمرة النجاح.",
    "البيت منزل واسع وطريق السبل قريب قرب الحديقة.",
    "الكريم كريم كريم، نعم الكريم كريم في كل حال",
    "",
]


class TestCapturedStyleCorpus:
    def test_captured_counts(self) -> None:
        report = corpus_figurative(STYLE_CORPUS)
        assert report.texts_count == 5
        assert (report.evidenced, report.unevidenced) == (4, 1)
        assert (report.total_figures, report.docs_with_figures) == (4, 3)

    def test_captured_mean_and_spread(self) -> None:
        report = corpus_figurative(STYLE_CORPUS)
        assert report.mean_figure_index == 0.1575
        assert report.figure_index_std == 0.1121

    def test_captured_distribution_and_labels(self) -> None:
        report = corpus_figurative(STYLE_CORPUS)
        assert report.figure_distribution == {"simile": 1, "takrir": 1, "taraduf": 1, "tibaq": 1}
        assert report.label_distribution == {"plain": 1, "moderate": 3}

    def test_captured_triage_earlier_index_tie(self) -> None:
        # The highest index (0.315 at document 0) is the most figurative;
        # the zero index (document 1, earlier than the blank document 4)
        # is the most literal.
        report = corpus_figurative(STYLE_CORPUS)
        assert report.most_figurative == 0
        assert report.most_literal == 1

    def test_captured_recommendations(self) -> None:
        report = corpus_figurative(STYLE_CORPUS)
        assert report.recommendations == [
            "1 document(s) carry no figurative evidence — review them individually with figurate().",
            "The corpus leans on simile (1 occurrence(s)) — route the style audit there first.",
        ]

    def test_captured_summary(self) -> None:
        report = corpus_figurative(STYLE_CORPUS)
        assert report.summary() == (
            "Figurative: 5 text(s) — 4 with figure evidence + 1 without; 4 figure(s) "
            "over 3 document(s); mean figure index 0.1575; most figurative at index 0."
        )

    def test_captured_document_verdicts(self) -> None:
        report = corpus_figurative(STYLE_CORPUS)
        doc0 = report.documents[0]
        assert doc0.figure_index == 0.315
        assert doc0.label == "moderate"
        assert doc0.figures == ["tashbih", "tibaq"]
        assert (doc0.simile_count, doc0.tibaq_count, doc0.taraduf_count, doc0.takrir_count) == (1, 1, 0, 0)
        assert doc0.word_count == 9
        assert doc0.headline() == "tashbih"
        assert report.documents[1].figure_index == 0.0  # a real zero reading
        assert report.documents[1].label == "plain"
        assert report.documents[1].headline() == "-"
        assert report.documents[2].figures == ["taraduf"]
        assert report.documents[2].figure_index == 0.14
        assert report.documents[3].figures == ["takrir"]
        assert report.documents[3].takrir_words == ["ريم"]
        assert report.documents[4].word_count == 0

    def test_captured_occurrence_offsets_source_true(self) -> None:
        text = STYLE_CORPUS[0]
        doc0 = corpus_figurative([text]).documents[0]
        for occurrence in doc0.occurrences:
            segment = text[occurrence.start : occurrence.end]
            assert occurrence.figure in ("tashbih", "tibaq", "taraduf", "takrir")
            assert segment  # the span is inside the source text
        assert doc0.occurrences[0].figure == "tashbih"
        assert (doc0.occurrences[0].start, doc0.occurrences[0].end) == (0, 30)
        assert text[0:30] == "كالسهم ينطلق الصبر عناد البعوض"

    def test_captured_simile_all_four_types_multi_doc(self) -> None:
        # A corpus carrying all four figure types at once.
        report = corpus_figurative(STYLE_CORPUS[:4])
        assert report.figure_distribution == {"simile": 1, "takrir": 1, "taraduf": 1, "tibaq": 1}
        assert report.total_figures == 4


class TestZeroDrift:
    def test_document_fields_agree_with_figurate(self) -> None:
        for text in STYLE_CORPUS:
            single = figurate(text)
            doc = corpus_figurative([text]).documents[0]
            assert doc.figure_index == single.figure_index, text
            assert doc.label == single.label, text
            assert doc.figures == single.figures, text
            assert doc.simile_count == single.simile_count, text
            assert doc.tibaq_count == single.tibaq_count, text
            assert doc.taraduf_count == single.taraduf_count, text
            assert doc.takrir_count == single.takrir_count, text
            assert doc.takrir_words == single.takrir_words, text
            assert doc.word_count == single.word_count, text
            assert [o.to_dict() for o in doc.occurrences] == [o.to_dict() for o in single.occurrences], text

    def test_analyzer_identity(self) -> None:
        assert FigurativeCorpusAnalyzer().analyze(STYLE_CORPUS) == corpus_figurative(STYLE_CORPUS)

    def test_thin_wrapper_identity(self) -> None:
        assert analyze_corpus_figurative(STYLE_CORPUS) == corpus_figurative(STYLE_CORPUS)


class TestEvidenceGate:
    def test_captured_blank_corpus(self) -> None:
        report = corpus_figurative(["", "   "])
        assert (report.evidenced, report.unevidenced) == (0, 2)
        assert report.total_figures == 0
        assert report.figure_distribution == {}
        assert report.label_distribution == {}
        assert report.most_figurative is None
        assert report.most_literal is None
        assert report.summary() == "Figurative: 2 text(s) — 0 with figure evidence + 2 without."
        assert report.recommendations == [
            "No figurative evidence in any document — the texts may be empty or whitespace-only; "
            "verify with figurate() on individual documents."
        ]

    def test_captured_zero_figures_corpus(self) -> None:
        report = corpus_figurative(["العلم نور والعمل ثمرة النجاح.", "المدرسة نظيفة والحديقة واسعة"])
        assert report.total_figures == 0
        assert report.evidenced == 2
        assert report.label_distribution == {"plain": 2}
        assert report.recommendations == [
            "The corpus carries no rhetorical figures — a plain, literal register confirmed; "
            "keep figurate() in the pipeline for future intakes."
        ]

    def test_punctuation_only_document_is_measured(self) -> None:
        # Punctuation-only text is NOT blank — the detector measures it
        # and a zero figure_index is a real zero reading.
        report = corpus_figurative(["!!! ???"])
        assert (report.evidenced, report.unevidenced) == (1, 0)
        assert report.documents[0].figure_index == 0.0

    def test_gate_thresholds(self) -> None:
        assert HEAVY_FIGURE_DOC_THRESHOLD == 3
        assert FIGURE_LABEL_ORDER == ("plain", "moderate", "rich")


class TestTriageAndRecommendations:
    def test_captured_heavy_document_routing(self) -> None:
        text = "كالسهم ينطلق الصبر عناد البعوض والعلم نور والجهل ظلام، والكريم كريم كريم، نعم الكريم كريم في كل حال"
        report = corpus_figurative([text, "العلم نور والعمل ثمرة النجاح."])
        assert report.documents[0].figure_count() == 3
        assert report.documents[0].label == "rich"
        assert report.most_figurative == 0
        assert report.recommendations[0] == (
            "Document at index 0 is the most figurative (3 figure(s)) — review its style first: "
            "dense figurative language signals literary or elevated register; its occurrences "
            "carry the offsets."
        )
        assert report.recommendations[2] == (
            "1 document(s) read rich in figures — start the literary-breadth review at index 0."
        )

    def test_label_distribution_canonical_order(self) -> None:
        text = "كالسهم ينطلق الصبر عناد البعوض والعلم نور والجهل ظلام، والكريم كريم كريم، نعم الكريم كريم في كل حال"
        report = corpus_figurative([text, "العلم نور والعمل ثمرة النجاح."])
        # plain / moderate / rich order preserved regardless of counts.
        carried_order = list(report.label_distribution.keys())
        assert carried_order == [label for label in FIGURE_LABEL_ORDER if label in report.label_distribution]
        assert report.label_distribution == {"plain": 1, "rich": 1}


class TestValidation:
    def test_bare_string_rejected(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            corpus_figurative("العلم نور")
        assert "corpus_figurative() expects an iterable of str documents, got a single str" in str(exc.value)

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            corpus_figurative(["نص", 42])
        assert "document at index 1 is int, expected str" in str(exc.value)

    def test_analyzer_bare_string_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            FigurativeCorpusAnalyzer().analyze("العلم نور")


class TestEmptyAndSerialization:
    def test_empty_corpus(self) -> None:
        report = corpus_figurative([])
        assert report.texts_count == 0
        assert report.documents == []
        assert report.most_figurative is None
        assert report.most_literal is None
        assert report.summary() == "Empty corpus."
        assert report.recommendations == []

    def test_generator_input(self) -> None:
        report = corpus_figurative(t for t in STYLE_CORPUS)
        assert report.texts_count == 5
        assert report.evidenced == 4

    def test_to_dict_json_roundtrip(self) -> None:
        report = corpus_figurative(STYLE_CORPUS)
        payload = report.to_dict()
        assert json.loads(report.to_json()) == payload
        assert payload["total_figures"] == 4
        assert payload["figure_distribution"] == {"simile": 1, "takrir": 1, "taraduf": 1, "tibaq": 1}
        assert payload["documents"][0]["occurrences"][0]["figure"] == "tashbih"

    def test_byte_identical_json_across_hash_seeds(self) -> None:
        code = "from aranorm import corpus_figurative; " f"print(corpus_figurative({STYLE_CORPUS!r}).to_json())"
        outs = []
        for seed in ("0", "1", "12345"):
            env = dict(os.environ, PYTHONHASHSEED=seed)
            outs.append(subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env).stdout)
        assert outs[0] == outs[1] == outs[2]

    def test_cli_figuratereport_json(self, capsys) -> None:
        from aranorm.cli import main

        import tempfile

        # The CLI contract skips blank lines, so this test uses the
        # four evidenced documents only.
        cli_corpus = STYLE_CORPUS[:4]
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as fh:
            fh.write("\n".join(cli_corpus) + "\n")
            path = fh.name
        try:
            assert main(["figuratereport", "-f", path, "--json"]) == 0
            payload = json.loads(capsys.readouterr().out)
            assert payload["texts_count"] == 4
            assert payload["total_figures"] == 4
            assert payload["texts"] == cli_corpus
            assert payload["most_figurative"] == 0
        finally:
            os.unlink(path)


class TestSurfaceWiring:
    def test_exported_names(self) -> None:
        for name in (
            "corpus_figurative",
            "FigurativeCorpusAnalyzer",
            "FigurativeCorpusReport",
            "FigurativeDoc",
        ):
            assert hasattr(aranorm, name), name
            assert name in aranorm.__all__, name

    def test_report_type(self) -> None:
        assert isinstance(corpus_figurative(STYLE_CORPUS), FigurativeCorpusReport)
        assert isinstance(corpus_figurative(STYLE_CORPUS).documents[0], FigurativeDoc)
