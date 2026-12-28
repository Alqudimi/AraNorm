"""Tests for the one-call corpus attached-pronoun surface (since 1.70.0).

Every captured value below was executed against the real engine before
being locked here. The 1.70.0 headline contracts:

1. **Zero drift** — the per-document verdicts inside the report agree
   field-for-field with ``pronouns(t)`` for every document the engine
   measures: the corpus engine runs the exact clitic engine behind the
   ``pronouns()`` one-shot and carries every measurement field (the
   offset-true attached-pronoun mentions —
   ``text[mention.start:mention.end] == mention.text`` — the
   per-document ``pronoun_count``, ``token_count``, ``pronoun_ratio``,
   the engine's own ``label`` and the per-role ``by_role`` counts).
   The full per-token decomposition table stays on the single-text
   surface (``pronouns(t).tokens``).
2. **Engine-native evidence gate** — the engine yields its zero
   defaults on blank documents (empty or whitespace-only) →
   ``unevidenced``; every non-blank document IS measured, so a
   ``pronoun_count`` of zero is a real zero reading (a pronoun-free
   document), never a default.
3. **Corpus aggregates** — ``total_pronouns`` over
   ``docs_with_pronouns``, the mean-ratio/spread family over the
   documents with evidence, the length-weighted
   ``corpus_pronoun_density`` over ``total_words``, the
   ``role_distribution`` ranked count-descending with lexicographic
   ties, the ``dominant_pronouns`` table of distinct attached forms
   ranked by corpus-wide occurrence, the most-pronoun-rich /
   least-pronoun-rich triage with the earlier-index tie rule, the
   pronoun-rich document count on the engine's own label, and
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
    PRONOUNS_REPORT_LIMIT,
    PronounsCorpusAnalyzer,
    PronounsCorpusReport,
    PronounDoc,
    corpus_pronouns,
    pronouns,
)
from aranorm.analysis.pronoun_corpus import (
    PRONOUN_RICH_DOC_THRESHOLD,
    analyze_corpus_pronouns,
)

# Executed before locking (1.70.0): the four-document style-desk corpus.
DATA_CORPUS = [
    "كتب الطالب مقالته وذكر كتابهم.",
    "العلم نور والعمل ثمرة النجاح.",
    "قالت المعلمة لطلابها إن عملهم ممتاز.",
    "",
]

# Executed before locking (1.70.0): a voice-marker corpus with a repeated form.
VOICE_CORPUS = [
    "سافر الطلاب ومعهم معلمهم إلى القاهرة.",
    "زار المهندسون مصنعهم الجديد وقال إن مشاريعهم ناجحة.",
    "كتبتِ الطالبةُ درسَها في دفترها.",
]

# Executed before locking (1.70.0): twelve distinct-form documents for the cap.
FORM_CORPUS = [
    "كتابهم هنا.",
    "كتابها هناك.",
    "كتابه في الحقيبة.",
    "كتابك معك.",
    "كتابنا لدينا.",
    "كتابي معي.",
    "كتابهما فوق الطاولة.",
    "كتابكما في الحقيبة.",
    "كتابكنّ في الصف.",
    "كتابهم في الصف.",
    "كتابهنّ خارج.",
    "كتابُه على المكتب.",
]


class TestCapturedDataCorpus:
    def test_captured_counts(self) -> None:
        report = corpus_pronouns(DATA_CORPUS)
        assert report.texts_count == 4
        assert (report.evidenced, report.unevidenced) == (3, 1)
        assert report.total_pronouns == 4
        assert report.docs_with_pronouns == 2

    def test_captured_mean_and_spread(self) -> None:
        report = corpus_pronouns(DATA_CORPUS)
        assert report.mean_pronoun_ratio == 0.2444
        assert report.pronoun_ratio_std == 0.175

    def test_captured_density(self) -> None:
        report = corpus_pronouns(DATA_CORPUS)
        assert report.total_words == 16
        assert report.corpus_pronoun_density == 0.25

    def test_captured_roles(self) -> None:
        report = corpus_pronouns(DATA_CORPUS)
        assert report.role_distribution == {
            "ضمير الغائبين الجمع المتصل": 2,
            "ضمير الغائب المفرد المتصل": 1,
            "ضمير الغائبة المفردة المتصل": 1,
        }

    def test_captured_dominant_forms(self) -> None:
        report = corpus_pronouns(DATA_CORPUS)
        assert report.dominant_pronouns == [
            {"pronoun": "هم", "occurrences": 2},
            {"pronoun": "ه", "occurrences": 1},
            {"pronoun": "ها", "occurrences": 1},
        ]

    def test_captured_triage(self) -> None:
        report = corpus_pronouns(DATA_CORPUS)
        assert report.most_pronoun_rich == 0
        assert report.least_pronoun_rich == 1
        assert report.pronoun_rich_docs == 2

    def test_captured_recommendations(self) -> None:
        report = corpus_pronouns(DATA_CORPUS)
        assert report.recommendations == [
            "1 document(s) carry no pronoun evidence — review them individually with pronouns().",
            "The corpus leans on 'ضمير الغائبين الجمع المتصل' (2 occurrence(s)) — route the "
            "voice / point-of-view audit there first.",
            "The attached form 'هم' occurs 2 time(s) across the corpus — if it is a recurring "
            "voice marker, decide an editorial policy before re-ingesting.",
            "2 document(s) read pronoun-rich (ratio >= 0.15) — check audience fit and "
            "readability before publication.",
        ]

    def test_captured_summary(self) -> None:
        assert corpus_pronouns(DATA_CORPUS).summary() == (
            "Pronouns: 4 text(s) — 3 with pronoun evidence + 1 without; "
            "4 attached pronoun(s) over 2 document(s); mean ratio 0.2444; "
            "most pronoun-rich at index 0."
        )

    def test_captured_document_verdicts(self) -> None:
        report = corpus_pronouns(DATA_CORPUS)
        student, proverb, teacher, blank = report.documents
        assert (student.pronoun_count, student.token_count) == (2, 5)
        assert (round(student.pronoun_ratio, 4), student.label) == (0.4, "pronoun-rich")
        assert student.headline() == "مقالته"
        assert student.carries_pronouns() is True
        assert student.pronoun_rich() is True
        # The proverb document IS measured — zero is a real zero reading.
        assert (proverb.pronoun_count, proverb.pronoun_ratio, proverb.label) == (0, 0.0, "sparse")
        assert proverb.carries_pronouns() is False
        assert proverb.headline() == "-"
        assert (teacher.pronoun_count, teacher.token_count) == (2, 6)
        assert teacher.headline() == "لطلابها"
        assert [(m.text, m.pronoun) for m in teacher.mentions] == [("لطلابها", "ها"), ("عملهم", "هم")]
        assert (blank.pronoun_count, blank.token_count) == (0, 0)

    def test_captured_mention_offsets_source_true(self) -> None:
        report = corpus_pronouns(DATA_CORPUS)
        for doc in report.documents:
            text = DATA_CORPUS[doc.index]
            for mention in doc.mentions:
                assert text[mention.start : mention.end] == mention.text


class TestCapturedVoiceCorpus:
    def test_captured_counts(self) -> None:
        report = corpus_pronouns(VOICE_CORPUS)
        assert (report.total_pronouns, report.docs_with_pronouns) == (7, 3)
        assert (report.mean_pronoun_ratio, report.pronoun_ratio_std) == (0.3694, 0.0275)
        assert (report.total_words, report.corpus_pronoun_density) == (19, 0.3684)

    def test_captured_roles(self) -> None:
        report = corpus_pronouns(VOICE_CORPUS)
        assert report.role_distribution == {
            "ضمير الغائبين الجمع المتصل": 4,
            "ضمير الغائبة المفردة المتصل": 2,
            "ضمير الفاعل الجماعي المرفوع (واو الجماعة)": 1,
        }

    def test_captured_dominant_order(self) -> None:
        report = corpus_pronouns(VOICE_CORPUS)
        assert report.dominant_pronouns == [
            {"pronoun": "هم", "occurrences": 4},
            {"pronoun": "ها", "occurrences": 2},
            {"pronoun": "ون", "occurrences": 1},
        ]

    def test_captured_triage(self) -> None:
        report = corpus_pronouns(VOICE_CORPUS)
        assert (report.most_pronoun_rich, report.least_pronoun_rich) == (1, 0)
        assert report.pronoun_rich_docs == 3

    def test_captured_heavy_document_routing(self) -> None:
        report = corpus_pronouns(VOICE_CORPUS)
        assert report.documents[report.most_pronoun_rich].pronoun_count >= PRONOUN_RICH_DOC_THRESHOLD
        assert (
            "Document at index 1 is the most pronoun-rich (3 attached pronoun(s)) — route it to "
            "the audience / narrative-voice review first: its mentions carry the offsets."
        ) in report.recommendations

    def test_captured_voice_marker_recommendation(self) -> None:
        report = corpus_pronouns(VOICE_CORPUS)
        assert (
            "The attached form 'هم' occurs 4 time(s) across the corpus — if it is a recurring "
            "voice marker, decide an editorial policy before re-ingesting."
        ) in report.recommendations

    def test_captured_rich_docs_recommendation(self) -> None:
        report = corpus_pronouns(VOICE_CORPUS)
        assert (
            "3 document(s) read pronoun-rich (ratio >= 0.15) — check audience fit and "
            "readability before publication."
        ) in report.recommendations

    def test_captured_summary(self) -> None:
        assert corpus_pronouns(VOICE_CORPUS).summary() == (
            "Pronouns: 3 text(s) — 3 with pronoun evidence + 0 without; "
            "7 attached pronoun(s) over 3 document(s); mean ratio 0.3694; "
            "most pronoun-rich at index 1."
        )


class TestZeroDrift:
    def test_document_fields_agree_with_pronouns(self) -> None:
        report = corpus_pronouns(DATA_CORPUS + VOICE_CORPUS)
        for doc in report.documents:
            source = (DATA_CORPUS + VOICE_CORPUS)[doc.index]
            single = pronouns(source)
            assert doc.pronoun_count == single.pronoun_count
            assert doc.token_count == single.token_count
            # The doc carries the engine's raw ratio; the JSON view
            # rounds it for display.
            assert doc.pronoun_ratio == single.pronoun_ratio
            assert doc.label == single.label
            assert doc.by_role == single.by_role
            assert len(doc.mentions) == len(single.attached_pronouns)
            for carried, engine_mention in zip(doc.mentions, single.attached_pronouns):
                assert carried.text == engine_mention.text
                assert carried.pronoun == engine_mention.pronoun
                assert carried.start == engine_mention.start
                assert carried.end == engine_mention.end
                assert carried.stem == engine_mention.stem

    def test_analyzer_identity(self) -> None:
        assert isinstance(PronounsCorpusAnalyzer().analyze(DATA_CORPUS), PronounsCorpusReport)

    def test_thin_wrapper_identity(self) -> None:
        assert analyze_corpus_pronouns(DATA_CORPUS).to_dict() == corpus_pronouns(DATA_CORPUS).to_dict()


class TestEvidenceGate:
    def test_captured_blank_corpus(self) -> None:
        report = corpus_pronouns(["", "   ", ""])
        assert (report.texts_count, report.evidenced, report.unevidenced) == (3, 0, 3)
        assert report.total_pronouns == 0
        assert report.most_pronoun_rich is None
        assert report.least_pronoun_rich is None
        assert report.summary() == "Pronouns: 3 text(s) — 0 with pronoun evidence + 3 without."
        assert report.recommendations == [
            "No pronoun evidence in any document — the texts may be empty or whitespace-only; "
            "verify with pronouns() on individual documents."
        ]

    def test_captured_zero_pronouns_corpus(self) -> None:
        report = corpus_pronouns(["العلم نور والعمل ثمرة النجاح.", "الصبر مفتاح الفرج."])
        assert report.evidenced == 2
        assert (report.total_pronouns, report.docs_with_pronouns) == (0, 0)
        assert report.corpus_pronoun_density == 0.0
        # Identical zero counts make the two triage endpoints coincide
        # at the earlier index.
        assert (report.most_pronoun_rich, report.least_pronoun_rich) == (0, 0)
        assert report.recommendations == [
            "The corpus carries no attached pronouns — a pronoun-free collection confirmed; "
            "keep pronouns() in the pipeline for future intakes."
        ]

    def test_punctuation_only_document_is_measured(self) -> None:
        report = corpus_pronouns(["!!!!", "... ؟؟"])
        assert (report.evidenced, report.unevidenced) == (2, 0)
        assert [(doc.index, doc.pronoun_count, doc.token_count) for doc in report.documents] == [
            (0, 0, 0),
            (1, 0, 0),
        ]

    def test_single_document_corpus(self) -> None:
        report = corpus_pronouns(["ذهبنا إلى بيتنا وأكلنا طعامنا مع أصدقائنا في بيت جدينا."])
        assert (report.texts_count, report.evidenced, report.total_pronouns) == (1, 1, 6)
        assert (report.most_pronoun_rich, report.least_pronoun_rich) == (0, 0)
        assert report.corpus_pronoun_density == 0.6
        assert report.recommendations == []
        assert report.summary() == (
            "Pronouns: 1 text(s) — 1 with pronoun evidence + 0 without; "
            "6 attached pronoun(s) over 1 document(s); mean ratio 0.6000; "
            "most pronoun-rich at index 0."
        )


class TestDominantFormsContract:
    def test_dominant_forms_capped_and_deterministic(self) -> None:
        report = corpus_pronouns(FORM_CORPUS)
        assert report.total_pronouns == 16
        assert len(report.dominant_pronouns) == PRONOUNS_REPORT_LIMIT
        occurrences = [entry["occurrences"] for entry in report.dominant_pronouns]
        assert occurrences == sorted(occurrences, reverse=True)
        assert [entry["pronoun"] for entry in report.dominant_pronouns] == [
            "ك",
            "ي",
            "ه",
            "هم",
            "كما",
            "كن",
            "نا",
            "ها",
            "هما",
            "هن",
        ]

    def test_role_distribution_drops_zero_and_ranks(self) -> None:
        report = corpus_pronouns(DATA_CORPUS)
        counts = list(report.role_distribution.values())
        assert counts == sorted(counts, reverse=True)
        assert all(count > 0 for count in counts)


class TestValidation:
    def test_bare_string_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            corpus_pronouns("نص واحد فقط")

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError) as excinfo:
            corpus_pronouns(["نص صحيح", 42])
        assert "index 1" in str(excinfo.value)

    def test_analyzer_bare_string_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            PronounsCorpusAnalyzer().analyze("نص واحد فقط")


class TestEmptyAndSerialization:
    def test_empty_corpus(self) -> None:
        report = corpus_pronouns([])
        assert report.texts_count == 0
        assert report.evidenced == 0
        assert report.most_pronoun_rich is None
        assert report.documents == []
        assert report.summary() == "Empty corpus."
        assert report.to_dict()["documents"] == []

    def test_generator_input(self) -> None:
        report = corpus_pronouns(doc for doc in DATA_CORPUS[:2])
        assert report.texts_count == 2
        assert report.evidenced == 2

    def test_to_dict_json_roundtrip(self) -> None:
        payload = json.loads(corpus_pronouns(DATA_CORPUS).to_json())
        assert payload["texts_count"] == 4
        assert payload["total_pronouns"] == 4
        assert payload["corpus_pronoun_density"] == 0.25
        assert payload["role_distribution"]["ضمير الغائبين الجمع المتصل"] == 2

    def test_byte_identical_json_across_hash_seeds(self) -> None:
        code = "from aranorm import corpus_pronouns; " f"print(corpus_pronouns({DATA_CORPUS!r}).to_json())"
        outs = []
        for seed in ("0", "1", "12345"):
            env = dict(os.environ, PYTHONHASHSEED=seed)
            outs.append(subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env).stdout)
        assert outs[0] == outs[1] == outs[2]

    def test_cli_pronounsreport_json(self, capsys) -> None:
        from aranorm.cli import main

        import tempfile

        # The CLI contract skips blank lines, so this test uses the
        # three evidenced documents only.
        cli_corpus = DATA_CORPUS[:3]
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as fh:
            fh.write("\n".join(cli_corpus) + "\n")
            path = fh.name
        try:
            assert main(["pronounsreport", "-f", path, "--json"]) == 0
            payload = json.loads(capsys.readouterr().out)
            assert payload["texts_count"] == 3
            assert payload["total_pronouns"] == 4
            assert payload["texts"] == cli_corpus
            assert payload["most_pronoun_rich"] == 0
            assert payload["corpus_pronoun_density"] == 0.25
        finally:
            os.unlink(path)

    def test_cli_pronounsreport_human_output(self, capsys) -> None:
        from aranorm.cli import main

        import tempfile

        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as fh:
            fh.write(DATA_CORPUS[0] + "\n" + DATA_CORPUS[1] + "\n")
            path = fh.name
        try:
            assert main(["pronounsreport", "-f", path]) == 0
            out = capsys.readouterr().out
            assert "Pronoun load" in out
            assert "Corpus density" in out
            assert "most pronoun-rich #0" in out
            assert "Summary" in out
        finally:
            os.unlink(path)

    def test_cli_missing_file(self, capsys) -> None:
        from aranorm.cli import main

        assert main(["pronounsreport", "-f", "/nonexistent/path/file.txt"]) == 1
        err = capsys.readouterr().err
        assert "file not found" in err

    def test_cli_blank_line_only_file(self, capsys) -> None:
        from aranorm.cli import main

        import tempfile

        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as fh:
            fh.write("\n   \n\n")
            path = fh.name
        try:
            assert main(["pronounsreport", "-f", path]) == 1
            err = capsys.readouterr().err
            assert "need at least 1 document" in err
        finally:
            os.unlink(path)


class TestSurfaceWiring:
    def test_exported_names(self) -> None:
        for name in (
            "corpus_pronouns",
            "PronounsCorpusAnalyzer",
            "PronounsCorpusReport",
            "PronounDoc",
            "PRONOUNS_REPORT_LIMIT",
            "PRONOUN_RICH_DOC_THRESHOLD",
        ):
            assert hasattr(aranorm, name), name
            assert name in aranorm.__all__, name

    def test_report_type(self) -> None:
        assert isinstance(corpus_pronouns(DATA_CORPUS), PronounsCorpusReport)
        assert isinstance(corpus_pronouns(DATA_CORPUS).documents[0], PronounDoc)

    def test_capability_manifest_section(self) -> None:
        payload = aranorm.capabilities().to_dict()
        section = payload["corpus_pronouns"]
        assert section["functions"] == ["corpus_pronouns"]
        assert section["engines"] == ["PronounsCorpusAnalyzer", "PronounAnalyzer"]
        assert section["deterministic"] is True
        assert manifest_counts_ok(payload)

    def test_constants(self) -> None:
        assert PRONOUNS_REPORT_LIMIT == 10
        assert PRONOUN_RICH_DOC_THRESHOLD == 3


def manifest_counts_ok(payload: dict) -> bool:
    counts = payload["counts"]
    assert counts["public_exports"] == 377
    assert counts["cli_commands"] == 89
    assert counts["analysis_toolkit_names"] == 262
    return True
