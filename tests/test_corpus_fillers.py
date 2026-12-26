"""Tests for the one-call corpus filler surface (1.65.0).

Covers captured-output basics (values locked from real executions),
zero drift with the single-text filler surface (``corpus_fillers`` ↔
``analyze_fillers`` — every carried field, nothing dropped because the
engine result carries no echoed text), the position-addressed doctrine,
the honest unevidenced contract (empty, whitespace-only and
punctuation-only documents carry no filler evidence while digit-only
and Latin-only documents ARE measured — their tokens genuinely enter
the repetition engine), the evidenced-only mean/std contracts, the
corpus-wide noise-rate arithmetic, the triage earlier-index tie rule
and the endpoint-coincidence case, the dominant-filler / dominant-
repetition occurrence ranking with its lexicographic tie and the
10-entry cap, the aggregated label distribution across all three
labels (clean, repetitive, filler_heavy), the padded / systematic /
clean recommendation rules, the no-evidence recommendation,
empty/punct-only/generator/single contracts, typed validation with
index reporting, serialization round-trips, engine/surface identity,
repeat-call and cross-process byte-identity under three PYTHONHASHSEED
values, CLI zero-drift (human, JSON, texts echo, missing file, blank
line, help) and the exports/manifest count pins (337 exports,
81 commands).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

import aranorm
from aranorm import analyze_fillers, corpus_fillers
from aranorm.analysis.filler_corpus import (
    CLEAN_CORPUS_THRESHOLD,
    FILLER_REPORT_LIMIT,
    LABEL_ORDER,
    PADDED_DOC_THRESHOLD,
    FillerCorpusAnalyzer,
    FillerCorpusReport,
    FillerDoc,
    analyze_corpus_fillers,
)
from aranorm.analysis.filler_analyzer import FillerSpan, RepetitionSpan
from aranorm.cli import main
from aranorm.exceptions import InvalidTextError

CANON = [
    # 7 tokens, 2 fillers → filler 2/7, rep 0.0 — the most padded doc
    "في الحقيقة هذا الموضوع في الحقيقة ضعيف.",
    # 4 tokens, 1 defective repetition → rep 0.25 — the repetitive doc
    "أعجبني الكتاب كثير كثير.",
    # 5 tokens, no noise — the cleanest evidenced doc
    "العلم نور والعمل ثمرة النجاح.",
    # no filler evidence (empty)
    "",
    # no filler evidence (punctuation-only)
    "...",
]

# True tie: both documents pad identically → the earlier index wins
# and the two triage endpoints coincide.
TIE_CORPUS = [
    "أعجبني الكتاب كثير كثير.",
    "أعجبني الكتاب كثير كثير.",
]

# The same filler carried by three different documents → the
# systematic-source recommendation.
SYSTEMATIC_CORPUS = ["في الحقيقة الأول.", "في الحقيقة الثاني.", "في الحقيقة الثالث."]

# A zero-noise corpus → the publication-ready go-ahead.
CLEAN_CORPUS = ["العلم نور والعمل ثمرة.", "الجهل ظلام والكسل عائق."]

NO_EVIDENCE_CORPUS = ["", "   ", "...", "!!! ؟؟؟"]

PUNCT_CORPUS = ["...", "!!! ؟؟؟"]

# Digit-only and Latin-only documents ARE measured (engine-native gate).
LATIN_CORPUS = ["hello world hello world hello world"]

DIGIT_CORPUS = ["11111 22222 11111"]

# More than 10 distinct single-occurrence phrases → the cap applies.
WIDE_CORPUS = [
    "في الحقيقة بكل صراحة من ناحية أخرى لا شك أن جدير بالذكر "
    "في الواقع بمعنى آخر يعني في نهاية المطاف على أي حال بالطبع"
]


def _run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "aranorm.cli", *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestCorpusFillersCapturedOutputs:
    def test_corpus_counts(self) -> None:
        report = corpus_fillers(CANON)
        assert report.texts_count == 5
        assert len(report.documents) == 5

    def test_evidence_split_captured(self) -> None:
        report = corpus_fillers(CANON)
        assert report.evidenced == 3
        assert report.unevidenced == 2

    def test_aggregates_captured(self) -> None:
        report = corpus_fillers(CANON)
        assert report.total_words == 16
        assert report.total_fillers == 2
        assert report.total_repetitions == 1
        assert report.noise_rate == 0.1875
        assert report.mean_filler_density == 0.0952
        assert report.filler_density_std == 0.1347
        assert report.mean_repetition_density == 0.0833
        assert report.repetition_density_std == 0.1179

    def test_triage_entries_captured(self) -> None:
        report = corpus_fillers(CANON)
        assert report.most_padded == 0  # noise 0.2857 — the most padded doc
        assert report.cleanest == 2  # noise 0.0 — already lean
        assert report.documents[report.most_padded].label == "filler_heavy"
        assert report.documents[report.cleanest].label == "clean"

    def test_dominant_fillers_captured(self) -> None:
        # One distinct phrase, carried twice → ranked by corpus-wide occurrence.
        report = corpus_fillers(CANON)
        assert report.dominant_fillers == ["في الحقيقة"]

    def test_dominant_repetitions_captured(self) -> None:
        report = corpus_fillers(CANON)
        assert report.dominant_repetitions == ["كثير"]

    def test_label_distribution_captured(self) -> None:
        # All three labels in one corpus, canonical severity order.
        report = corpus_fillers(CANON)
        assert report.label_distribution == {"clean": 1, "repetitive": 1, "filler_heavy": 1}
        assert LABEL_ORDER == ("clean", "repetitive", "filler_heavy")

    def test_summary_line_captured(self) -> None:
        report = corpus_fillers(CANON)
        assert report.summary() == (
            "Fillers: 5 text(s) — 3 with filler evidence + 2 without; " "noise rate 0.1875; most padded at index 0."
        )

    def test_recommendations_captured(self) -> None:
        report = corpus_fillers(CANON)
        assert report.recommendations == [
            "2 document(s) carry no filler evidence — review them " "individually with fillers().",
            "Document at index 0 is the most padded (noise density 0.29) — "
            "trim its filler phrases and defective repetitions first; its "
            "filler_spans and repetition_spans are the audit trail.",
            '"في الحقيقة" appears 2 time(s) across the corpus — '
            "if the padding is systematic, trim it at the source before re-ingesting.",
        ]

    def test_full_doc_dict_captured(self) -> None:
        doc = corpus_fillers(CANON).documents[0]
        assert doc.to_dict() == {
            "index": 0,
            "filler_spans": [
                {"text": "في الحقيقة", "start": 0, "end": 10},
                {"text": "في الحقيقة", "start": 23, "end": 33},
            ],
            "repetition_spans": [],
            "filler_count": 2,
            "repetition_count": 0,
            "filler_density": 0.2857,
            "repetition_density": 0.0,
            "word_count": 7,
            "label": "filler_heavy",
        }

    def test_repetitive_doc_dict_captured(self) -> None:
        doc = corpus_fillers(CANON).documents[1]
        assert doc.to_dict() == {
            "index": 1,
            "filler_spans": [],
            "repetition_spans": [{"word": "كثير", "first_start": 14, "second_start": 19, "second_end": 23}],
            "filler_count": 0,
            "repetition_count": 1,
            "filler_density": 0.0,
            "repetition_density": 0.25,
            "word_count": 4,
            "label": "repetitive",
        }

    def test_spans_are_source_true(self) -> None:
        report = corpus_fillers(CANON)
        for doc, text in zip(report.documents, CANON):
            for span in doc.filler_spans:
                assert text[span.start : span.end] == span.text

    def test_document_order_preserved(self) -> None:
        report = corpus_fillers(CANON)
        assert [d.index for d in report.documents] == [0, 1, 2, 3, 4]
        assert report.documents[2].word_count == 5
        assert report.documents[2].label == "clean"


class TestCorpusFillersZeroDrift:
    def test_per_document_matches_analyze_fillers(self) -> None:
        report = corpus_fillers(CANON)
        for i, text in enumerate(CANON):
            expected = {"index": i, **analyze_fillers(text).to_dict()}
            assert report.documents[i].to_dict() == expected

    def test_every_engine_field_is_carried(self) -> None:
        # The engine result carries no echoed text, so nothing is dropped:
        # every FillerResult.to_dict field is carried plus the index.
        doc = corpus_fillers(CANON).documents[0]
        engine_keys = set(analyze_fillers(CANON[0]).to_dict().keys())
        assert "original_text" not in engine_keys
        assert set(doc.to_dict().keys()) == {"index"} | engine_keys

    def test_surface_identity(self) -> None:
        assert corpus_fillers is analyze_corpus_fillers or (
            FillerCorpusAnalyzer().analyze(CANON).to_dict() == corpus_fillers(CANON).to_dict()
        )

    def test_analyzer_engine_identity(self) -> None:
        report = FillerCorpusAnalyzer().analyze(CANON)
        assert report.to_dict() == corpus_fillers(CANON).to_dict()

    def test_type_is_exported_report(self) -> None:
        assert isinstance(corpus_fillers(CANON), FillerCorpusReport)
        assert isinstance(corpus_fillers(CANON).documents[0], FillerDoc)


class TestCorpusFillersSemantics:
    def test_triage_earlier_index_tie(self) -> None:
        # Identical documents pad identically → the earlier index wins
        # and the two triage endpoints coincide.
        report = corpus_fillers(TIE_CORPUS)
        assert [d.repetition_density for d in report.documents] == [0.25, 0.25]
        assert report.most_padded == report.cleanest == 0

    def test_triage_with_a_cleaner_third_document(self) -> None:
        report = corpus_fillers(CANON[:3])
        assert report.most_padded == 0
        assert report.cleanest == 2
        assert report.most_padded != report.cleanest

    def test_evidenced_only_mean_and_std(self) -> None:
        # The unevidenced densities (0.0) are the detector's zero-content
        # defaults, not measurements — mean/std run over evidence only.
        report = corpus_fillers(CANON)
        f_densities = [d.filler_density for d in report.documents if d.index in (0, 1, 2)]
        mean = sum(f_densities) / len(f_densities)
        variance = sum((x - mean) ** 2 for x in f_densities) / len(f_densities)
        assert report.mean_filler_density == round(mean, 4)
        assert report.filler_density_std == round(variance**0.5, 4)
        r_densities = [d.repetition_density for d in report.documents if d.index in (0, 1, 2)]
        mean_r = sum(r_densities) / len(r_densities)
        variance_r = sum((x - mean_r) ** 2 for x in r_densities) / len(r_densities)
        assert report.mean_repetition_density == round(mean_r, 4)
        assert report.repetition_density_std == round(variance_r**0.5, 4)

    def test_all_unevidenced_yields_zero_aggregates(self) -> None:
        report = corpus_fillers(PUNCT_CORPUS)
        assert report.total_words == 0
        assert report.total_fillers == 0
        assert report.total_repetitions == 0
        assert report.noise_rate == 0.0
        assert report.mean_filler_density == 0.0
        assert report.filler_density_std == 0.0
        assert report.mean_repetition_density == 0.0
        assert report.repetition_density_std == 0.0
        assert report.most_padded is None
        assert report.cleanest is None
        assert report.dominant_fillers == []
        assert report.dominant_repetitions == []
        assert report.label_distribution == {}

    def test_noise_rate_is_length_weighted(self) -> None:
        # The corpus load is (total fillers + total repetitions) / total
        # tokens over the documents with evidence — long documents weigh
        # proportionally.
        report = corpus_fillers(CANON)
        noise = sum(d.filler_count + d.repetition_count for d in report.documents if d.index in (0, 1, 2))
        words = sum(d.word_count for d in report.documents if d.index in (0, 1, 2))
        assert report.noise_rate == round(noise / words, 4)

    def test_dominant_fillers_occurrence_ranking(self) -> None:
        # A phrase applied three times across three documents outranks
        # everything else (count aggregates, not document frequency).
        report = corpus_fillers(SYSTEMATIC_CORPUS)
        assert report.dominant_fillers == ["في الحقيقة"]
        assert report.noise_rate == 0.3333

    def test_dominant_fillers_cap(self) -> None:
        report = corpus_fillers(WIDE_CORPUS)
        assert len(report.dominant_fillers) == FILLER_REPORT_LIMIT == 10
        # All occurrences are single → the lexicographic (codepoint) tie.
        assert report.dominant_fillers == sorted(report.dominant_fillers)

    def test_dominant_fillers_are_engine_normalised(self) -> None:
        # The aggregation keys on the engine's normalised form
        # (diacritics stripped, alef variants unified) so diacritic
        # variants count together; the per-document spans stay source-true.
        report = corpus_fillers(WIDE_CORPUS)
        assert "بمعنى اخر" in report.dominant_fillers  # normalised (alef unified)
        assert report.documents[0].filler_spans[6].text == "بمعنى آخر"  # source-true span

    def test_label_distribution_canonical_order(self) -> None:
        report = corpus_fillers(CANON)
        assert list(report.label_distribution.keys()) == ["clean", "repetitive", "filler_heavy"]

    def test_padded_recommendation_threshold(self) -> None:
        report = corpus_fillers(CANON[:3])
        assert PADDED_DOC_THRESHOLD == 0.10
        doc = report.documents[report.most_padded]
        assert doc.filler_density + doc.repetition_density >= PADDED_DOC_THRESHOLD
        assert report.recommendations == [
            "Document at index 0 is the most padded (noise density 0.29) — "
            "trim its filler phrases and defective repetitions first; its "
            "filler_spans and repetition_spans are the audit trail.",
            '"في الحقيقة" appears 2 time(s) across the corpus — '
            "if the padding is systematic, trim it at the source before re-ingesting.",
        ]

    def test_systematic_filler_recommendation(self) -> None:
        report = corpus_fillers(SYSTEMATIC_CORPUS)
        assert report.recommendations == [
            "Document at index 0 is the most padded (noise density 0.33) — "
            "trim its filler phrases and defective repetitions first; its "
            "filler_spans and repetition_spans are the audit trail.",
            '"في الحقيقة" appears 3 time(s) across the corpus — '
            "if the padding is systematic, trim it at the source before re-ingesting.",
        ]

    def test_systematic_repetition_recommendation(self) -> None:
        report = corpus_fillers(TIE_CORPUS)
        assert report.recommendations == [
            "Document at index 0 is the most padded (noise density 0.25) — "
            "trim its filler phrases and defective repetitions first; its "
            "filler_spans and repetition_spans are the audit trail.",
            '"كثير" is repeated 2 time(s) across the corpus — '
            "if the repetition is systematic, rewrite it at the source before re-ingesting.",
        ]

    def test_clean_recommendation(self) -> None:
        report = corpus_fillers(CLEAN_CORPUS)
        assert CLEAN_CORPUS_THRESHOLD == 0.02
        assert report.noise_rate <= CLEAN_CORPUS_THRESHOLD
        assert report.recommendations == [
            "The corpus is already clean (noise rate 0.0000) — treat it as "
            "publication-ready; keep the per-document spans for audit purposes."
        ]

    def test_no_evidence_recommendation(self) -> None:
        report = corpus_fillers(NO_EVIDENCE_CORPUS)
        assert report.evidenced == 0
        assert report.unevidenced == 4
        assert report.recommendations == [
            "No filler evidence in any document — the texts may be empty or tokenless; "
            "verify with fillers() on individual documents."
        ]
        assert report.summary() == "Fillers: 4 text(s) — 0 with filler evidence + 4 without."

    def test_unevidenced_documents_are_honest(self) -> None:
        # The detector defaults a tokenless document to zero noise with the
        # flattering "clean" label — the corpus layer must NOT treat that
        # as evidence.
        report = corpus_fillers(CANON)
        assert report.documents[3].word_count == 0
        assert report.documents[3].label == "clean"
        assert report.documents[4].word_count == 0
        assert report.documents[4].label == "clean"
        assert report.evidenced == 3  # only the token-bearing documents
        assert report.unevidenced == 2

    def test_digit_only_and_latin_only_documents_are_measured(self) -> None:
        # Engine-native evidence gate: digit and Latin tokens genuinely
        # enter the repetition engine, so these are real measurements.
        for corpus in (DIGIT_CORPUS, LATIN_CORPUS):
            report = corpus_fillers(corpus)
            assert report.evidenced == 1
            assert report.unevidenced == 0
        assert corpus_fillers(DIGIT_CORPUS).documents[0].repetition_count == 1
        assert corpus_fillers(LATIN_CORPUS).documents[0].repetition_count == 4

    def test_mixed_arabic_latin_document_is_measured(self) -> None:
        report = corpus_fillers(["ok hello world يعني"])
        assert report.evidenced == 1
        assert report.unevidenced == 0
        assert report.documents[0].filler_count == 1

    def test_thresholds_shared_constant_identity(self) -> None:
        from aranorm.analysis.spelling_corpus import CLEAN_CORPUS_THRESHOLD as SPELLING_CLEAN

        assert SPELLING_CLEAN is CLEAN_CORPUS_THRESHOLD
        from aranorm.utils.constants import CLEAN_CORPUS_THRESHOLD as CONSTANTS_CLEAN

        assert CONSTANTS_CLEAN is CLEAN_CORPUS_THRESHOLD


class TestCorpusFillersContracts:
    def test_empty_corpus(self) -> None:
        report = corpus_fillers([])
        assert report.texts_count == 0
        assert report.documents == []
        assert report.evidenced == 0
        assert report.unevidenced == 0
        assert report.total_words == 0
        assert report.total_fillers == 0
        assert report.total_repetitions == 0
        assert report.noise_rate == 0.0
        assert report.mean_filler_density == 0.0
        assert report.filler_density_std == 0.0
        assert report.mean_repetition_density == 0.0
        assert report.repetition_density_std == 0.0
        assert report.most_padded is None
        assert report.cleanest is None
        assert report.dominant_fillers == []
        assert report.dominant_repetitions == []
        assert report.label_distribution == {}
        assert report.recommendations == []
        assert report.summary() == "Empty corpus."

    def test_generator_input(self) -> None:
        report = corpus_fillers(t for t in CANON[:2])
        assert report.texts_count == 2
        assert report.evidenced == 2

    def test_single_document(self) -> None:
        report = corpus_fillers(["في الحقيقة نص واحد فقط"])
        assert report.texts_count == 1
        assert report.evidenced == 1
        assert report.most_padded == report.cleanest == 0
        assert report.noise_rate == 0.2
        # No multi-document routing rule applies to a single document.
        assert report.recommendations == []

    def test_bare_str_rejected(self) -> None:
        with pytest.raises(InvalidTextError):
            corpus_fillers("نص عربي مفرد")

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError) as excinfo:
            corpus_fillers(["نص عربي", 42])
        assert "index 1" in str(excinfo.value)

    def test_analyzer_validation_message(self) -> None:
        with pytest.raises(InvalidTextError) as excinfo:
            FillerCorpusAnalyzer().analyze("نص مفرد")
        assert "iterable of str documents" in str(excinfo.value)


class TestCorpusFillersSerialization:
    def test_json_roundtrip(self) -> None:
        report = corpus_fillers(CANON)
        payload = json.loads(report.to_json())
        rebuilt = FillerCorpusReport(**{k: v for k, v in payload.items() if k != "documents"})
        rebuilt.documents = [
            FillerDoc(
                index=d["index"],
                filler_spans=[FillerSpan(**s) for s in d["filler_spans"]],
                repetition_spans=[RepetitionSpan(**s) for s in d["repetition_spans"]],
                filler_count=d["filler_count"],
                repetition_count=d["repetition_count"],
                filler_density=d["filler_density"],
                repetition_density=d["repetition_density"],
                word_count=d["word_count"],
                label=d["label"],
            )
            for d in payload["documents"]
        ]
        assert rebuilt.to_dict() == report.to_dict()

    def test_repeat_call_byte_identity(self) -> None:
        first = corpus_fillers(CANON).to_json()
        second = corpus_fillers(CANON).to_json()
        assert first == second

    def test_cross_process_byte_identity(self) -> None:
        code = (
            "import json; from aranorm import corpus_fillers; "
            f"texts = json.loads({json.dumps(CANON)!r}); print(corpus_fillers(texts).to_json())"
        )
        outs = []
        for seed in ("0", "1", "42"):
            proc = subprocess.run(
                [sys.executable, "-c", code],
                capture_output=True,
                text=True,
                check=True,
                env={**os.environ, "PYTHONHASHSEED": seed},
            )
            outs.append(proc.stdout)
        assert outs[0] == outs[1] == outs[2]


class TestCorpusFillersCLI:
    def test_human_output_captured(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text(
            "\n".join(CANON[:3]) + "\n\n" + CANON[3] + "\n...\n",
            encoding="utf-8",
        )
        proc = _run_cli("fillersreport", "-f", str(infile))
        assert proc.returncode == 0
        assert "Documents        : 4" in proc.stdout
        assert "Noise load       : 2 filler(s) + 1 repetition(s) over 16 token(s) — noise rate 0.1875" in proc.stdout
        assert "Mean densities   : filler 0.0952 (spread 0.1347) / repetition 0.0833 (spread 0.1179)" in proc.stdout
        assert "Triage entry     : most padded #0 / cleanest #2" in proc.stdout
        assert "Dominant fillers : في الحقيقة" in proc.stdout
        assert "Dominant reps    : كثير" in proc.stdout
        assert "Labels           : clean=1, repetitive=1, filler_heavy=1" in proc.stdout
        assert "Evidenced        : 3 + 1 without filler evidence" in proc.stdout
        assert "  #0 — 2 filler(s) + 0 repetition(s) over 7 token(s), filler_heavy: في الحقيقة" in proc.stdout
        assert "  #3 — 0 filler(s) + 0 repetition(s) over 0 token(s), clean: -" in proc.stdout
        assert "1 document(s) carry no filler evidence" in proc.stdout
        assert (
            "Summary          : Fillers: 4 text(s) — 3 with filler evidence + 1 without; "
            "noise rate 0.1875; most padded at index 0."
        ) in proc.stdout

    def test_json_output_and_texts_echo(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text("\n".join(CANON[:2]) + "\n", encoding="utf-8")
        proc = _run_cli("fillersreport", "-f", str(infile), "--json")
        assert proc.returncode == 0
        payload = json.loads(proc.stdout)
        assert payload["texts"] == CANON[:2]
        surface = corpus_fillers(CANON[:2]).to_dict()
        for key, value in surface.items():
            assert payload[key] == value

    def test_missing_file_exits_1(self, tmp_path) -> None:
        proc = _run_cli("fillersreport", "-f", str(tmp_path / "missing.txt"))
        assert proc.returncode == 1
        assert "file not found" in proc.stderr

    def test_blank_lines_skipped(self, tmp_path) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text(CANON[0] + "\n\n\n" + CANON[1] + "\n", encoding="utf-8")
        proc = _run_cli("fillersreport", "-f", str(infile))
        assert proc.returncode == 0
        assert "Documents        : 2" in proc.stdout

    def test_help_lists_fillersreport(self) -> None:
        proc = _run_cli("--help")
        assert proc.returncode == 0
        assert "fillersreport" in proc.stdout

    def test_command_help(self) -> None:
        proc = _run_cli("fillersreport", "--help")
        assert proc.returncode == 0
        assert "--file" in proc.stdout

    def test_direct_main_routing(self, tmp_path, capsys) -> None:
        infile = tmp_path / "texts.txt"
        infile.write_text("\n".join(CANON[:2]) + "\n", encoding="utf-8")
        assert main(["fillersreport", "-f", str(infile), "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert payload["texts_count"] == 2


class TestCorpusFillersCountPins:
    def test_exports_pin_337(self) -> None:
        # The 1.65.0 corpus-fillers quartet (corpus_fillers,
        # FillerCorpusAnalyzer, FillerCorpusReport, FillerDoc)
        # pushes the named surface from 333 to 337.
        assert len(aranorm.__all__) == 341
        assert len(set(aranorm.__all__)) == len(aranorm.__all__)
        for name in ("corpus_fillers", "FillerCorpusAnalyzer", "FillerCorpusReport", "FillerDoc"):
            assert name in aranorm.__all__

    def test_analysis_namespace(self) -> None:
        from aranorm import analysis

        for name in (
            "CLEAN_CORPUS_THRESHOLD",
            "FILLER_REPORT_LIMIT",
            "LABEL_ORDER",
            "PADDED_DOC_THRESHOLD",
            "FillerCorpusAnalyzer",
            "FillerCorpusReport",
            "FillerDoc",
            "analyze_corpus_fillers",
        ):
            assert name in analysis.__all__
            assert hasattr(analysis, name)

    def test_engine_identity_across_namespaces(self) -> None:
        from aranorm import analysis

        assert analysis.analyze_corpus_fillers is analyze_corpus_fillers
        assert analysis.FillerCorpusAnalyzer is FillerCorpusAnalyzer
        assert analysis.FillerCorpusReport is FillerCorpusReport
        assert analysis.FillerDoc is FillerDoc

    def test_manifest_counts(self) -> None:
        manifest = aranorm.capabilities()
        assert manifest.counts["cli_commands"] == 82
        assert manifest.counts["public_exports"] == 341
        assert manifest.counts["one_shot_analysis_functions"] == 33
        assert manifest.counts["analysis_toolkit_names"] == 216

    def test_capabilities_json_has_corpus_fillers(self, capsys: pytest.CaptureFixture) -> None:
        assert main(["capabilities", "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert "corpus_fillers" in payload
        section = payload["corpus_fillers"]
        assert section["functions"] == ["corpus_fillers"]
        assert section["engines"] == ["FillerCorpusAnalyzer", "FillerAnalyzer"]
        assert section["deterministic"] is True
        assert "unevidenced" in section

    def test_engine_constants_exported(self) -> None:
        assert FILLER_REPORT_LIMIT == 10
        assert PADDED_DOC_THRESHOLD == 0.10
        assert CLEAN_CORPUS_THRESHOLD == 0.02
