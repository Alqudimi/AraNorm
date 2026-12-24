"""Tests for the one-call corpus entities surface (1.56.0).

Covers captured-output basics (values locked from real executions),
zero drift with the extraction surface (``corpus_entities`` ↔
``analyze_entities`` minus the echoed ``original_text``), the canonical
per-type totals, the ranked ``(surface, type)`` mention table with
first-occurrence ties, the dominant-type canonical tie rule, the
most-entities triage entry point with the earlier-index tie rule, the
honest evidenced/unevidenced split, serialization and ``summary()``
contracts, determinism (repeat-call byte-identity and cross-process
byte-identity under three PYTHONHASHSEED values),
empty/punct-only/single/generator contracts, typed validation, CLI
zero-drift (human, JSON, texts echo, missing file, blank lines) and
the exports/manifest count pins (301 exports, 72 commands).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

import aranorm
from aranorm import corpus_entities
from aranorm.analysis.entity_analyzer import (
    EntityCorpusAnalyzer,
    analyze_corpus_entities,
    analyze_entities,
)
from aranorm.cli import main
from aranorm.exceptions import InvalidTextError

CANON = [
    "اجتمع المدير أحمد محمود مع وفد المنظمة في القاهرة لمناقشة 10 مليون دولار دعم",
    "أعلنت وزارة الصحة عن خطة طوارئ جديدة بالتعاون مع منظمة الصحة العالمية",
    "زار الوفد القاهرة صباح أمس والتقى وزير الخارجية",
    "استثمرت الشركة 5 مليون دولار في مشروع جديد بالدوحة",
    "تواصل معنا على الرقم ٠٥٥٥١٢٣٤٥٦ لأي استفسار",
    "الاجتماع الدوري يوم الاثنين القادم",
]

# person/location/organization all tie at one mention → the earlier
# canonical type (person) wins.
TIE_CORPUS = [
    "اجتمع المدير أحمد محمود مع الوفد",
    "زار الوفد القاهرة صباح أمس",
    "أعلنت وزارة الصحة عن الخطة",
    "الاجتماع يوم الاثنين",
]

MOST_TIE_CORPUS = ["زار الوفد القاهرة صباح أمس", "استثمرت الشركة 5 مليون دولار بالدوحة"]

UNIFORM_CORPUS = [
    "زار الوفد الرياض اليوم",
    "التقى الوزير الدوحة صباح أمس",
    "اجتماع القاهرة الشهر القادم",
]

PERSON_DOMINANT_CORPUS = [
    "اجتمع أحمد محمود مع فريق التطوير",
    "أرسل أحمد محمود التقرير أمس",
    "الاجتماع يوم الاثنين",
]

MONEY_DOMINANT_CORPUS = [
    "استثمرت الشركة 5 مليون دولار في المشروع",
    "كانت الخسائر 2 مليون دولار الشهر الماضي",
]

NO_EVIDENCE_CORPUS = ["الاجتماع يوم الاثنين", "لا شيء جديد اليوم"]

PUNCT_CORPUS = ["...", "!!! ؟؟؟"]


def _run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "aranorm.cli", *args],
        capture_output=True,
        text=True,
        check=False,
    )


class TestCorpusEntitiesCapturedOutputs:
    def test_corpus_counts(self) -> None:
        report = corpus_entities(CANON)
        assert report.texts_count == 6
        assert (report.evidenced, report.unevidenced) == (5, 1)
        assert report.most_entities == 0

    def test_type_totals_canonical_order(self) -> None:
        report = corpus_entities(CANON)
        assert report.type_counts == {
            "person": 1,
            "location": 3,
            "organization": 2,
            "money": 2,
            "date": 0,
            "phone": 1,
        }
        # Canonical type order, never a first-occurrence order.
        assert list(report.type_counts) == ["person", "location", "organization", "money", "date", "phone"]

    def test_top_entities_ranking_captured(self) -> None:
        report = corpus_entities(CANON)
        assert report.top_entities == [
            {"text": "القاهرة", "entity_type": "location", "count": 2, "documents": [0, 2]},
            {"text": "أحمد محمود", "entity_type": "person", "count": 1, "documents": [0]},
            {"text": "10 مليون دولار", "entity_type": "money", "count": 1, "documents": [0]},
            {"text": "وزارة الصحة", "entity_type": "organization", "count": 1, "documents": [1]},
            {"text": "منظمة الصحة العالمية", "entity_type": "organization", "count": 1, "documents": [1]},
            {"text": "5 مليون دولار", "entity_type": "money", "count": 1, "documents": [3]},
            {"text": "الدوحة", "entity_type": "location", "count": 1, "documents": [3]},
            {"text": "٠٥٥٥١٢٣٤٥٦", "entity_type": "phone", "count": 1, "documents": [4]},
        ]

    def test_dominant_type_captured(self) -> None:
        report = corpus_entities(CANON)
        assert report.dominant_type == "location"
        assert report.dominant_type_count == 3

    def test_summary_line_captured(self) -> None:
        assert corpus_entities(CANON).summary() == (
            'Entities: 6 text(s) — dominant type "location" (3 mention(s)); '
            "5 with entities + 1 without entity evidence."
        )

    def test_recommendations_captured(self) -> None:
        assert corpus_entities(CANON).recommendations == [
            "1 document(s) carry no entity evidence — review them individually with analyze_entities().",
            "Mixed-type corpus — route documents by their type_counts, "
            "group same-theme documents with cluster(), or rank mentions with search().",
        ]

    def test_documents_captured(self) -> None:
        docs = corpus_entities(CANON).documents
        assert [(s["text"], s["entity_type"]) for s in docs[0].entities] == [
            ("أحمد محمود", "person"),
            ("القاهرة", "location"),
            ("10 مليون دولار", "money"),
        ]
        assert docs[0].entity_count == 3
        assert docs[0].person_count == 1
        assert docs[0].location_count == 1
        assert docs[0].money_count == 1
        assert docs[1].by_type["organization"] == [
            {"text": "وزارة الصحة", "start": 6, "end": 17, "entity_type": "organization", "confidence": 0.8},
            {"text": "منظمة الصحة العالمية", "start": 49, "end": 69, "entity_type": "organization", "confidence": 0.8},
        ]
        assert docs[4].phone_count == 1
        assert docs[4].entities[0] == {
            "text": "٠٥٥٥١٢٣٤٥٦",
            "start": 21,
            "end": 31,
            "entity_type": "phone",
            "confidence": 0.9,
        }
        assert docs[5].entity_count == 0
        assert docs[5].entities == []
        assert docs[5].coverage_ratio == 0.0

    def test_per_type_counts_per_document(self) -> None:
        doc = corpus_entities(CANON).documents[3]
        assert doc.entity_count == 2
        assert doc.money_count == 1
        assert doc.location_count == 1
        assert doc.person_count == 0
        assert doc.date_count == 0


class TestCorpusEntitiesZeroDrift:
    def test_per_document_matches_analyze_entities(self) -> None:
        report = corpus_entities(CANON)
        for doc, text in zip(report.documents, CANON):
            engine = analyze_entities(text)
            expected = {k: v for k, v in engine.to_dict().items() if k != "original_text"}
            actual = {k: v for k, v in doc.to_dict().items() if k != "index"}
            assert actual == expected

    def test_surface_identity(self) -> None:
        assert corpus_entities(CANON).to_dict() == analyze_corpus_entities(CANON).to_dict()
        assert corpus_entities(CANON).to_dict() == EntityCorpusAnalyzer().analyze(CANON).to_dict()


class TestCorpusEntitiesSemantics:
    def test_dominant_type_canonical_tie(self) -> None:
        report = corpus_entities(TIE_CORPUS)
        assert report.type_counts == {
            "person": 1,
            "location": 1,
            "organization": 1,
            "money": 0,
            "date": 0,
            "phone": 0,
        }
        # 1 vs 1 vs 1 → the earlier canonical type (person) wins.
        assert report.dominant_type == "person"
        assert report.dominant_type_count == 1

    def test_most_entities_tie_earlier_index(self) -> None:
        report = corpus_entities(MOST_TIE_CORPUS)
        assert [(d.index, d.entity_count) for d in report.documents] == [(0, 1), (1, 2)]
        assert report.most_entities == 1

    def test_top_entities_count_desc_with_first_occurrence_ties(self) -> None:
        report = corpus_entities(MOST_TIE_CORPUS)
        assert [(e["text"], e["count"]) for e in report.top_entities] == [
            ("القاهرة", 1),
            ("5 مليون دولار", 1),
            ("الدوحة", 1),
        ]
        # Same count → first-occurrence order: doc 0's القاهرة came first,
        # then doc 1's money span and its الدوحة location in span order.
        assert [e["text"] for e in report.top_entities] == ["القاهرة", "5 مليون دولار", "الدوحة"]
        assert [e["documents"] for e in report.top_entities] == [[0], [1], [1]]

    def test_uniform_type_recommendation(self) -> None:
        report = corpus_entities(UNIFORM_CORPUS)
        assert report.type_counts["location"] == 3
        assert report.dominant_type == "location"
        assert report.unevidenced == 0
        assert report.recommendations == [
            'The corpus carries only "location" entities — route it as a uniform-type '
            "collection or inspect the spans with search()."
        ]

    def test_person_dominant_redact_recommendation(self) -> None:
        report = corpus_entities(PERSON_DOMINANT_CORPUS)
        assert report.dominant_type == "person"
        assert report.type_counts["person"] == 2
        assert report.recommendations == [
            "1 document(s) carry no entity evidence — review them individually with analyze_entities().",
            'The corpus carries only "person" entities — route it as a uniform-type '
            "collection or inspect the spans with search().",
            "The corpus centers on person entities — consider redact() to scrub "
            "personal names before publishing or sharing the corpus.",
        ]

    def test_money_dominant_timeline_recommendation(self) -> None:
        report = corpus_entities(MONEY_DOMINANT_CORPUS)
        assert report.dominant_type == "money"
        assert report.type_counts["money"] == 2
        assert report.recommendations == [
            'The corpus carries only "money" entities — route it as a uniform-type '
            "collection or inspect the spans with search().",
            "The corpus centers on monetary amounts — cross-check the reporting "
            "period with timeline() before drawing conclusions.",
        ]

    def test_no_evidence_recommendation(self) -> None:
        report = corpus_entities(NO_EVIDENCE_CORPUS)
        assert report.evidenced == 0
        assert report.unevidenced == 2
        assert report.dominant_type is None
        assert report.dominant_type_count == 0
        assert report.most_entities is None
        assert report.recommendations == [
            "No entities found in any document — the texts may be generic prose or "
            "mention names, places and organizations outside the built-in dictionaries; "
            "verify with analyze_entities() on individual documents."
        ]

    def test_unevidenced_document_is_honest(self) -> None:
        # A zero-entity document carries no spans, no counts, no coverage —
        # nothing is invented for it.
        report = corpus_entities(["الاجتماع الدوري يوم الاثنين القادم"])
        doc = report.documents[0]
        assert doc.entity_count == 0
        assert doc.entities == []
        assert doc.coverage_ratio == 0.0
        assert report.evidenced == 0
        assert report.unevidenced == 1

    def test_mixed_document_multiple_types(self) -> None:
        # A document can carry several entity types at once.
        report = corpus_entities([CANON[0]])
        doc = report.documents[0]
        assert doc.person_count == 1
        assert doc.location_count == 1
        assert doc.money_count == 1
        assert doc.entity_count == 3
        assert doc.coverage_ratio == 0.40789473684210525


class TestCorpusEntitiesContracts:
    def test_empty_corpus(self) -> None:
        report = corpus_entities([])
        assert report.texts_count == 0
        assert report.documents == []
        # The empty corpus still reports the canonical type skeleton with zeros.
        assert report.type_counts == {
            "person": 0,
            "location": 0,
            "organization": 0,
            "money": 0,
            "date": 0,
            "phone": 0,
        }
        assert list(report.type_counts) == ["person", "location", "organization", "money", "date", "phone"]
        assert report.top_entities == []
        assert report.dominant_type is None
        assert report.dominant_type_count == 0
        assert report.most_entities is None
        assert (report.evidenced, report.unevidenced) == (0, 0)
        assert report.recommendations == []
        assert report.summary() == "Empty corpus."

    def test_punct_only_documents(self) -> None:
        report = corpus_entities(PUNCT_CORPUS)
        assert report.evidenced == 0
        assert report.unevidenced == 2

    def test_generator_input(self) -> None:
        assert corpus_entities(text for text in CANON).texts_count == 6

    def test_single_document(self) -> None:
        report = corpus_entities([CANON[1]])
        assert report.dominant_type == "organization"
        assert report.dominant_type_count == 2
        assert report.unevidenced == 0
        # A single-document corpus produces no routing recommendations.
        assert report.recommendations == []

    def test_bare_str_rejected(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            corpus_entities(CANON[0])
        assert str(exc.value) == "corpus_entities() expects an iterable of str documents, got a single str"

    def test_non_str_member_rejected_with_index(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            corpus_entities(["نص", 5])
        assert str(exc.value) == "document at index 1 is int, expected str"

    def test_analyzer_validation_message(self) -> None:
        with pytest.raises(InvalidTextError) as exc:
            EntityCorpusAnalyzer().analyze("نص واحد")
        assert "EntityCorpusAnalyzer.analyze() expects an iterable of str documents" in str(exc.value)


class TestCorpusEntitiesSerialization:
    def test_json_roundtrip(self) -> None:
        report = corpus_entities(CANON)
        assert json.loads(report.to_json()) == report.to_dict()

    def test_repeat_call_byte_identity(self) -> None:
        assert corpus_entities(CANON).to_json() == corpus_entities(CANON).to_json()

    def test_cross_process_byte_identity(self) -> None:
        code = (
            "import json; from aranorm import corpus_entities; "
            f"texts = json.loads({json.dumps(CANON)!r}); print(corpus_entities(texts).to_json())"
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


class TestCorpusEntitiesCLI:
    def test_human_output_captured(self, tmp_path) -> None:
        corpus = tmp_path / "corpus.txt"
        corpus.write_text("\n".join(CANON) + "\n", encoding="utf-8")
        proc = _run_cli("entitiesreport", "-f", str(corpus))
        assert proc.returncode == 0
        assert "Documents        : 6" in proc.stdout
        assert "Dominant type    : location (3 mention(s))" in proc.stdout
        assert "Triage entry     : most entities #0" in proc.stdout
        assert "Evidenced        : 5 + 1 without entity evidence" in proc.stdout
        assert "person      : 1" in proc.stdout
        assert "location    : 3" in proc.stdout
        assert "القاهرة                        [location] x2 docs: [0, 2]" in proc.stdout
        assert "#0 — 3 entity(ies): أحمد محمود [person], القاهرة [location], 10 مليون دولار [money]" in proc.stdout
        assert "#5 — 0 entity(ies)" in proc.stdout
        assert corpus_entities(CANON).summary() in proc.stdout

    def test_json_output_and_texts_echo(self, tmp_path) -> None:
        corpus = tmp_path / "corpus.txt"
        corpus.write_text("\n".join(CANON) + "\n", encoding="utf-8")
        proc = _run_cli("entitiesreport", "-f", str(corpus), "--json")
        assert proc.returncode == 0
        payload = json.loads(proc.stdout)
        assert set(payload) == {
            "texts_count",
            "documents",
            "type_counts",
            "top_entities",
            "dominant_type",
            "dominant_type_count",
            "most_entities",
            "evidenced",
            "unevidenced",
            "recommendations",
            "texts",
        }
        assert payload["texts"] == CANON
        payload.pop("texts")
        assert payload == corpus_entities(CANON).to_dict()

    def test_missing_file_exits_1(self, tmp_path) -> None:
        proc = _run_cli("entitiesreport", "-f", str(tmp_path / "missing.txt"))
        assert proc.returncode == 1
        assert "Error: file not found" in proc.stderr

    def test_blank_lines_skipped(self, tmp_path) -> None:
        corpus = tmp_path / "corpus.txt"
        corpus.write_text("\n\n".join(CANON) + "\n\n", encoding="utf-8")
        proc = _run_cli("entitiesreport", "-f", str(corpus))
        assert proc.returncode == 0
        assert "Documents        : 6" in proc.stdout

    def test_help_lists_entitiesreport(self) -> None:
        proc = _run_cli("--help")
        assert "entitiesreport" in proc.stdout

    def test_command_help(self) -> None:
        proc = _run_cli("entitiesreport", "--help")
        assert proc.returncode == 0
        assert "--file" in proc.stdout


class TestCorpusEntitiesCountPins:
    def test_exports_pin_301(self) -> None:
        assert len(aranorm.__all__) == 321
        for name in ("corpus_entities", "EntityCorpusReport", "EntityCorpusAnalyzer", "EntityDoc"):
            assert name in aranorm.__all__

    def test_analysis_namespace(self) -> None:
        from aranorm import analysis

        assert analysis.analyze_corpus_entities is analyze_corpus_entities
        assert "analyze_corpus_entities" in analysis.__all__
        assert "EntityCorpusReport" in analysis.__all__
        assert "EntityDoc" in analysis.__all__

    def test_engine_identity_across_namespaces(self) -> None:
        from aranorm import analysis

        assert aranorm.EntityCorpusAnalyzer is analysis.EntityCorpusAnalyzer
        assert aranorm.EntityCorpusReport is analysis.EntityCorpusReport
        assert aranorm.EntityDoc is analysis.EntityDoc

    def test_manifest_counts(self) -> None:
        from aranorm.capabilities import capabilities

        manifest = capabilities()
        assert manifest.counts["cli_commands"] == 77
        assert manifest.counts["public_exports"] == 321
        assert manifest.corpus_entities["functions"] == ["corpus_entities"]
        assert manifest.corpus_entities["engines"] == ["EntityCorpusAnalyzer", "EntityAnalyzer"]
        assert manifest.corpus_entities["deterministic"] is True

    def test_capabilities_json_has_corpus_entities(self, capsys: pytest.CaptureFixture) -> None:
        assert main(["capabilities", "--json"]) == 0
        payload = json.loads(capsys.readouterr().out)
        assert "corpus_entities" in payload
        assert payload["counts"]["cli_commands"] == 77
        assert payload["counts"]["public_exports"] == 321
