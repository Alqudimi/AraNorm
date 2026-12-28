"""Tests for the one-call corpus rhythm surface (since 1.71.0).

Every captured value below was executed against the real engine before
being locked here. The 1.71.0 headline contracts:

1. **Zero drift** — the per-document verdicts inside the report agree
   field-for-field with ``rhythm(t)`` for every document the engine
   measures: the corpus engine runs the exact rhythm engine behind the
   ``rhythm()`` one-shot and carries every measurement field (the
   per-document ``rhythm_index``, ``label``, ``saj_signals``,
   ``parallel_balance``, ``repetition_density``, ``poetic_line_ratio``,
   ``sentence_count`` and ``word_count``, plus the compact
   ``saj_stems`` evidence list mirroring the engine's own
   ``shared_stem`` values).  The full saj-pair table (paired clause
   texts with character offsets) stays on the single-text surface
   (``rhythm(t).saj_pairs``).
2. **Engine-native evidence gate** — the engine yields its zero
   defaults on blank documents (empty or whitespace-only) →
   ``unevidenced``; every non-blank document IS measured, so a
   ``rhythm_index`` of ``0.0`` is a real zero reading (a flat
   document), never a default.  A punctuation-only document is
   measured too (no words, hence a real zero reading on every
   indicator).
3. **Corpus aggregates** — ``total_saj_signals`` over
   ``docs_with_saj``, the mean-index/spread family over the documents
   with evidence, the aggregated ``label_distribution`` ranked
   count-descending with lexicographic ties, the ``dominant_saj_stems``
   table of distinct rhymes ranked by corpus-wide occurrence, the
   most-rhythmic / least-rhythmic triage with the earlier-index tie
   rule, the rhythmic document count on the engine's own label, and
   deterministic recommendations.
"""

import json
import os
import subprocess
import sys

import pytest

import aranorm
from aranorm import (
    InvalidTextError,
    RHYTHM_REPORT_LIMIT,
    RhythmCorpusAnalyzer,
    RhythmCorpusReport,
    RhythmDoc,
    corpus_rhythm,
    rhythm,
)
from aranorm.analysis.rhythm_corpus import (
    RHYTHM_ROUTING_INDEX,
    analyze_corpus_rhythm,
)

# Executed before locking (1.71.0): the four-document style-desk corpus.
DATA_CORPUS = [
    "الفهم نفع، والعلم منفعه.",
    "طلبنا الفهم فنالنا الفهم، وسعينا العطاء فنلنا العطاء.",
    "العلم نور والعمل ثمرة النجاح.",
    "",
]

# Executed before locking (1.71.0): a cadence corpus with a repeated rhyme.
CADENCE_CORPUS = [
    "فافهم الدرس نفه، وثب العلم ينفه.",
    "شرف العلم نفه، وحمل المعرفة ينفه.",
    "الفهم نفع، والعلم منفعه.",
]

# Executed before locking (1.71.0): a saj-free prose corpus.
FLAT_CORPUS = [
    "ذهب الرجل إلى السوق صباحاً واشترى الخضار للحاجات المنزلية الأسبوعية ثم عاد إلى منزله مباشرة.",
    "قرأت المقال الطويل عن التغيرات المناخية في المنطقة الشمالية خلال العقود الثلاثة الماضية بتعمق شديد.",
]

# Executed before locking (1.71.0): a verse-like corpus — poetic-line rhythm without saj.
VERSE_CORPUS = [
    "يا أيها السيلُ أجِر\nلا تحمل السُّمَّ راحلَ\n\nاطِرْ فالطِّيبُ أغِر",
    "قفَ بروقةٍ، انظر بتفكرٍ",
]

# Executed before locking (1.71.0): eleven distinct-rhyme documents for the cap.
STEM_CORPUS = [
    "الفهم نفع، والعلم منفعه.",
    "فافهم الدرس نفه، وثب العلم ينفه.",
    "من طلب العلا سهر الليالي، ومن هجر الملل نال الموالي.",
    "حمل الأمانة يمن، ونال الرجال يمن.",
    "طال النهار اليوم، وانتهى السهر اليوم.",
    "شرف العلم العلم، ونشر العلم العلم.",
    "الطالب كتب، والصديق كتب.",
    "المسافر سار، والقافلة سار.",
    "العدو دار، والحرب دار.",
    "الصبح نور، والقمر نور.",
    "النجاح عمل، والتقدم عمل.",
]


class TestCapturedDataCorpus:
    def test_captured_counts(self) -> None:
        report = corpus_rhythm(DATA_CORPUS)
        assert report.texts_count == 4
        assert (report.evidenced, report.unevidenced) == (3, 1)
        assert report.total_saj_signals == 1
        assert report.docs_with_saj == 1

    def test_captured_mean_and_spread(self) -> None:
        report = corpus_rhythm(DATA_CORPUS)
        assert report.mean_rhythm_index == 0.2
        assert report.rhythm_index_std == 0.1633

    def test_captured_labels(self) -> None:
        report = corpus_rhythm(DATA_CORPUS)
        assert report.label_distribution == {"flat": 1, "rhythmic": 1, "semi_rhythmic": 1}

    def test_captured_dominant_stems(self) -> None:
        report = corpus_rhythm(DATA_CORPUS)
        assert report.dominant_saj_stems == [{"stem": "نفع", "occurrences": 1}]

    def test_captured_triage(self) -> None:
        report = corpus_rhythm(DATA_CORPUS)
        assert report.most_rhythmic == 0
        assert report.least_rhythmic == 2
        assert report.rhythmic_docs == 1

    def test_captured_recommendations(self) -> None:
        report = corpus_rhythm(DATA_CORPUS)
        assert report.recommendations == [
            "1 document(s) carry no rhythm evidence — review them individually with rhythm().",
            "Document at index 0 is the most rhythmic (rhythm index 0.4000, 1 saj signal(s)) — "
            "route it to the cadence / delivery review first: verify its saj pairs with rhythm().",
        ]

    def test_captured_summary(self) -> None:
        assert corpus_rhythm(DATA_CORPUS).summary() == (
            "Rhythm: 4 text(s) — 3 with rhythm evidence + 1 without; "
            "1 saj signal(s) over 1 document(s); mean index 0.2000; "
            "most rhythmic at index 0."
        )

    def test_captured_document_verdicts(self) -> None:
        report = corpus_rhythm(DATA_CORPUS)
        saj_doc, echo_doc, proverb, blank = report.documents
        assert (saj_doc.rhythm_index, saj_doc.saj_signals) == (0.4, 1)
        assert saj_doc.label == "rhythmic"
        assert saj_doc.saj_stems == ["نفع"]
        assert (saj_doc.sentence_count, saj_doc.word_count) == (1, 4)
        assert saj_doc.headline() == "نفع"
        assert saj_doc.carries_saj() is True
        assert saj_doc.is_rhythmic() is True
        # The echo document IS measured — semi_rhythmic on its own repetition.
        assert (echo_doc.rhythm_index, echo_doc.label) == (0.2, "semi_rhythmic")
        assert (echo_doc.repetition_density, echo_doc.word_count) == (0.25, 8)
        assert echo_doc.carries_saj() is False
        assert echo_doc.headline() == "-"
        assert (proverb.rhythm_index, proverb.label, proverb.word_count) == (0.0, "flat", 5)
        assert proverb.carries_saj() is False
        assert proverb.is_rhythmic() is False
        assert (blank.rhythm_index, blank.saj_signals, blank.word_count) == (0.0, 0, 0)


class TestCapturedCadenceCorpus:
    def test_captured_counts(self) -> None:
        report = corpus_rhythm(CADENCE_CORPUS)
        assert (report.total_saj_signals, report.docs_with_saj) == (3, 3)
        assert (report.mean_rhythm_index, report.rhythm_index_std) == (0.4, 0.0)
        assert report.label_distribution == {"rhythmic": 3}

    def test_captured_dominant_order(self) -> None:
        report = corpus_rhythm(CADENCE_CORPUS)
        assert report.dominant_saj_stems == [
            {"stem": "نف", "occurrences": 2},
            {"stem": "نفع", "occurrences": 1},
        ]

    def test_captured_triage(self) -> None:
        report = corpus_rhythm(CADENCE_CORPUS)
        # Identical indices make the two triage endpoints coincide at
        # the earlier index.
        assert (report.most_rhythmic, report.least_rhythmic) == (0, 0)
        assert report.rhythmic_docs == 3

    def test_captured_recurring_rhyme_recommendation(self) -> None:
        report = corpus_rhythm(CADENCE_CORPUS)
        assert (
            "The saj rhyme 'نف' fires 2 time(s) across the corpus — if it is a deliberate "
            "cadence signature, decide an editorial policy before re-ingesting."
        ) in report.recommendations

    def test_captured_rhythmic_docs_recommendation(self) -> None:
        report = corpus_rhythm(CADENCE_CORPUS)
        assert (
            "3 document(s) read rhythmic (index >= 0.35) — check delivery / " "performance fit before publication."
        ) in report.recommendations

    def test_captured_routing_recommendation(self) -> None:
        report = corpus_rhythm(CADENCE_CORPUS)
        assert report.documents[report.most_rhythmic].rhythm_index >= RHYTHM_ROUTING_INDEX
        assert (
            "Document at index 0 is the most rhythmic (rhythm index 0.4000, 1 saj signal(s)) — "
            "route it to the cadence / delivery review first: verify its saj pairs with rhythm()."
        ) in report.recommendations

    def test_captured_summary(self) -> None:
        assert corpus_rhythm(CADENCE_CORPUS).summary() == (
            "Rhythm: 3 text(s) — 3 with rhythm evidence + 0 without; "
            "3 saj signal(s) over 3 document(s); mean index 0.4000; "
            "most rhythmic at index 0."
        )


class TestCapturedFlatAndVerse:
    def test_captured_flat_corpus(self) -> None:
        report = corpus_rhythm(FLAT_CORPUS)
        assert (report.evidenced, report.unevidenced) == (2, 0)
        assert (report.total_saj_signals, report.docs_with_saj, report.rhythmic_docs) == (0, 0, 0)
        assert (report.mean_rhythm_index, report.rhythm_index_std) == (0.0, 0.0)
        assert report.label_distribution == {"flat": 2}
        assert report.dominant_saj_stems == []
        assert (report.most_rhythmic, report.least_rhythmic) == (0, 0)
        assert report.recommendations == [
            "The corpus carries no saj — a saj-free collection confirmed; keep "
            "rhythm() in the pipeline for future intakes."
        ]

    def test_captured_verse_corpus(self) -> None:
        report = corpus_rhythm(VERSE_CORPUS)
        assert (report.evidenced, report.total_saj_signals) == (2, 0)
        assert (report.mean_rhythm_index, report.rhythm_index_std) == (0.2429, 0.2429)
        assert report.label_distribution == {"flat": 1, "rhythmic": 1}
        assert report.rhythmic_docs == 1
        assert (report.most_rhythmic, report.least_rhythmic) == (0, 1)
        # Rhythmic without saj: the verse engine fired on the poetic-line
        # ratio, not on rhymed pairs.
        assert report.documents[0].saj_stems == []
        assert report.documents[0].poetic_line_ratio == 1.0
        assert report.recommendations == [
            "Document at index 0 is the most rhythmic (rhythm index 0.4858, 0 saj signal(s)) — "
            "route it to the cadence / delivery review first: verify its saj pairs with rhythm().",
            "The corpus carries no saj — a saj-free collection confirmed; keep "
            "rhythm() in the pipeline for future intakes.",
        ]


class TestZeroDrift:
    def test_document_fields_agree_with_rhythm(self) -> None:
        report = corpus_rhythm(DATA_CORPUS + CADENCE_CORPUS + FLAT_CORPUS + VERSE_CORPUS)
        for doc in report.documents:
            source = (DATA_CORPUS + CADENCE_CORPUS + FLAT_CORPUS + VERSE_CORPUS)[doc.index]
            single = rhythm(source)
            assert doc.rhythm_index == single.rhythm_index
            assert doc.label == single.label
            assert doc.saj_signals == single.saj_signals
            assert doc.parallel_balance == single.parallel_balance
            assert doc.repetition_density == single.repetition_density
            assert doc.poetic_line_ratio == single.poetic_line_ratio
            assert doc.sentence_count == single.sentence_count
            assert doc.word_count == single.word_count
            assert doc.saj_stems == [pair.shared_stem for pair in single.saj_pairs]

    def test_analyzer_identity(self) -> None:
        assert isinstance(RhythmCorpusAnalyzer().analyze(DATA_CORPUS), RhythmCorpusReport)

    def test_thin_wrapper_identity(self) -> None:
        assert analyze_corpus_rhythm(DATA_CORPUS).to_dict() == corpus_rhythm(DATA_CORPUS).to_dict()


class TestEvidenceGate:
    def test_captured_blank_corpus(self) -> None:
        report = corpus_rhythm(["", "   ", ""])
        assert (report.texts_count, report.evidenced, report.unevidenced) == (3, 0, 3)
        assert report.total_saj_signals == 0
        assert report.most_rhythmic is None
        assert report.least_rhythmic is None
        assert report.summary() == "Rhythm: 3 text(s) — 0 with rhythm evidence + 3 without."
        assert report.recommendations == [
            "No rhythm evidence in any document — the texts may be empty or whitespace-only; "
            "verify with rhythm() on individual documents."
        ]

    def test_punctuation_only_document_is_measured(self) -> None:
        report = corpus_rhythm(["!!!!", "... ؟؟"])
        assert (report.evidenced, report.unevidenced) == (2, 0)
        assert [(doc.index, doc.rhythm_index, doc.word_count) for doc in report.documents] == [
            (0, 0.0, 0),
            (1, 0.0, 0),
        ]
        assert (report.most_rhythmic, report.least_rhythmic) == (0, 0)
        assert report.recommendations == [
            "The corpus carries no saj — a saj-free collection confirmed; keep "
            "rhythm() in the pipeline for future intakes."
        ]

    def test_single_document_corpus(self) -> None:
        report = corpus_rhythm(["فافهم الدرس نفه، وثب العلم ينفه."])
        assert (report.texts_count, report.evidenced, report.total_saj_signals) == (1, 1, 1)
        assert (report.most_rhythmic, report.least_rhythmic) == (0, 0)
        assert report.mean_rhythm_index == 0.4
        assert report.recommendations == []
        assert report.summary() == (
            "Rhythm: 1 text(s) — 1 with rhythm evidence + 0 without; "
            "1 saj signal(s) over 1 document(s); mean index 0.4000; "
            "most rhythmic at index 0."
        )


class TestDominantStemsContract:
    def test_dominant_stems_capped_and_deterministic(self) -> None:
        report = corpus_rhythm(STEM_CORPUS)
        assert report.total_saj_signals == 11
        assert len(report.dominant_saj_stems) == RHYTHM_REPORT_LIMIT
        occurrences = [entry["occurrences"] for entry in report.dominant_saj_stems]
        assert occurrences == sorted(occurrences, reverse=True)
        assert [entry["stem"] for entry in report.dominant_saj_stems] == [
            "ال",
            "العلم",
            "اليوم",
            "دار",
            "سار",
            "عمل",
            "كتب",
            "نف",
            "نفع",
            "نور",
        ]

    def test_label_distribution_drops_zero_and_ranks(self) -> None:
        report = corpus_rhythm(DATA_CORPUS)
        counts = list(report.label_distribution.values())
        assert counts == sorted(counts, reverse=True)
        assert all(count > 0 for count in counts)


class TestValidation:
    def test_bare_string_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            corpus_rhythm("نص واحد فقط")

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError) as excinfo:
            corpus_rhythm(["نص صحيح", 42])
        assert "index 1" in str(excinfo.value)

    def test_analyzer_bare_string_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            RhythmCorpusAnalyzer().analyze("نص واحد فقط")


class TestEmptyAndSerialization:
    def test_empty_corpus(self) -> None:
        report = corpus_rhythm([])
        assert report.texts_count == 0
        assert report.evidenced == 0
        assert report.most_rhythmic is None
        assert report.documents == []
        assert report.summary() == "Empty corpus."
        assert report.to_dict()["documents"] == []

    def test_generator_input(self) -> None:
        report = corpus_rhythm(doc for doc in DATA_CORPUS[:2])
        assert report.texts_count == 2
        assert report.evidenced == 2

    def test_to_dict_json_roundtrip(self) -> None:
        payload = json.loads(corpus_rhythm(DATA_CORPUS).to_json())
        assert payload["texts_count"] == 4
        assert payload["total_saj_signals"] == 1
        assert payload["mean_rhythm_index"] == 0.2
        assert payload["label_distribution"]["flat"] == 1
        assert payload["dominant_saj_stems"] == [{"stem": "نفع", "occurrences": 1}]

    def test_byte_identical_json_across_hash_seeds(self) -> None:
        code = "from aranorm import corpus_rhythm; " f"print(corpus_rhythm({DATA_CORPUS!r}).to_json())"
        outs = []
        for seed in ("0", "1", "12345"):
            env = dict(os.environ, PYTHONHASHSEED=seed)
            outs.append(subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env).stdout)
        assert outs[0] == outs[1] == outs[2]

    def test_cli_rhythmreport_json(self, capsys) -> None:
        from aranorm.cli import main

        import tempfile

        # The CLI contract skips blank lines, so this test uses the
        # three evidenced documents only.
        cli_corpus = DATA_CORPUS[:3]
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as fh:
            fh.write("\n".join(cli_corpus) + "\n")
            path = fh.name
        try:
            assert main(["rhythmreport", "-f", path, "--json"]) == 0
            payload = json.loads(capsys.readouterr().out)
            assert payload["texts_count"] == 3
            assert payload["total_saj_signals"] == 1
            assert payload["texts"] == cli_corpus
            assert payload["most_rhythmic"] == 0
            assert payload["mean_rhythm_index"] == 0.2
        finally:
            os.unlink(path)

    def test_cli_rhythmreport_human_output(self, capsys) -> None:
        from aranorm.cli import main

        import tempfile

        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as fh:
            fh.write(DATA_CORPUS[0] + "\n" + DATA_CORPUS[1] + "\n")
            path = fh.name
        try:
            assert main(["rhythmreport", "-f", path]) == 0
            out = capsys.readouterr().out
            assert "Saj load" in out
            assert "Label mix" in out
            assert "Dominant rhymes" in out
            assert "most rhythmic #0" in out
            assert "Summary" in out
        finally:
            os.unlink(path)

    def test_cli_missing_file(self, capsys) -> None:
        from aranorm.cli import main

        assert main(["rhythmreport", "-f", "/nonexistent/path/file.txt"]) == 1
        err = capsys.readouterr().err
        assert "file not found" in err

    def test_cli_blank_line_only_file(self, capsys) -> None:
        from aranorm.cli import main

        import tempfile

        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as fh:
            fh.write("\n   \n\n")
            path = fh.name
        try:
            assert main(["rhythmreport", "-f", path]) == 1
            err = capsys.readouterr().err
            assert "need at least 1 document" in err
        finally:
            os.unlink(path)


class TestSurfaceWiring:
    def test_exported_names(self) -> None:
        for name in (
            "corpus_rhythm",
            "RhythmCorpusAnalyzer",
            "RhythmCorpusReport",
            "RhythmDoc",
            "RHYTHM_REPORT_LIMIT",
            "RHYTHM_ROUTING_INDEX",
        ):
            assert hasattr(aranorm, name), name
            assert name in aranorm.__all__, name

    def test_report_type(self) -> None:
        assert isinstance(corpus_rhythm(DATA_CORPUS), RhythmCorpusReport)
        assert isinstance(corpus_rhythm(DATA_CORPUS).documents[0], RhythmDoc)

    def test_capability_manifest_section(self) -> None:
        payload = aranorm.capabilities().to_dict()
        section = payload["corpus_rhythm"]
        assert section["functions"] == ["corpus_rhythm"]
        assert section["engines"] == ["RhythmCorpusAnalyzer", "RhythmAnalyzer"]
        assert section["deterministic"] is True
        assert manifest_counts_ok(payload)

    def test_constants(self) -> None:
        assert RHYTHM_REPORT_LIMIT == 10
        assert RHYTHM_ROUTING_INDEX == 0.35


def manifest_counts_ok(payload: dict) -> bool:
    counts = payload["counts"]
    assert counts["public_exports"] == 377
    assert counts["cli_commands"] == 89
    assert counts["analysis_toolkit_names"] == 262
    return True
