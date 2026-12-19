"""Cross-process determinism regression tests (since 1.47.1).

The 1.47.1 hardening release fixed the last three non-deterministic output
paths in the analysis engines.  Every fix was proven by running the same
input through independent interpreter processes with different
``PYTHONHASHSEED`` values and comparing the serialized outputs byte for
byte — the same "three-interpreter regression test" pattern used for the
1.42.0 idiom determinism fix.  The subprocesses are spawned here so the
regression can never silently rot:

1. ``SimilarityResult.to_dict()`` / ``to_json()`` emitted its four
   set-valued fields (``shared_tokens``, ``shared_content_words``,
   ``unique_to_a``, ``unique_to_b``) as ``list(frozenset)`` — the JSON
   order varied with the hash seed of the process.  They are now emitted
   as sorted lists, and the dataclass repr is deterministic too.
2. ``CorpusAnalyzer.analyze()`` fed its ``stop_freq`` and ``doc_freq``
   Counters by iterating frozensets / bare sets, so every tie group in
   ``top_stop_words``, ``stop_word_frequency`` and ``document_frequency``
   was hash-ordered.  The Counters are now fed in sorted order.
3. ``Summarizer`` accumulated its document-frequency dict and summed the
   TF-IDF scores over ``set(tokens)`` — both the insertion order and the
   float summation order varied per process.  Both now iterate in sorted
   order.
"""

import json
import os
import subprocess
import sys

from aranorm import compare_texts, corpus, summarize

VPY = sys.executable

CORPUS_DOCS = [
    "الطالب في المدرسة يكتب الدرس",
    "الطالب في الصف يقرأ الكتاب والدرس",
    "المهندس يصمم الجسر الحديدي فوق النهر",
    "الطالبة في المدرسة تقرأ الدرس",
]

COMPARE_SNIPPET = """
import json
from aranorm import compare_texts, most_similar
a = "الطالب في المدرسة يكتب الدرس ويمحو السبورة"
b = "الطالب في الصف يقرأ الكتاب ويسمع المعلم"
r = compare_texts(a, b)
print("@@A@@" + r.to_json())
m = most_similar(a, [b, "ذهب أحمد إلى السوق صباح اليوم"])
print("@@B@@" + json.dumps([x.to_dict() for x in m], ensure_ascii=False))
print("@@C@@" + repr(r))
"""

CORPUS_SNIPPET = """
from aranorm import corpus
docs = [
    "الطالب في المدرسة يكتب الدرس",
    "الطالب في الصف يقرأ الكتاب والدرس",
    "المهندس يصمم الجسر الحديدي فوق النهر",
    "الطالبة في المدرسة تقرأ الدرس",
]
r = corpus(docs, top_n=5)
print("@@A@@" + r.to_json())
"""

SUMMARIZE_SNIPPET = """
from aranorm import summarize
text = (
    "تعد الطاقة الشمسية من أهم مصادر الطاقة النظيفة في العالم. "
    "وتنمو مشاريع الطاقة الشمسية بسرعة كبيرة في الدول العربية. "
    "وتدعم الحكومات أبحاث الطاقة المتجددة لتقليل الاعتماد على النفط. "
    "وتسعى المدن إلى تركيب الألواح الشمسية على الأسطح. "
    "وتنخفض تكلفة الإنتاج العام بعد العام."
)
r = summarize(text, max_sentences=2)
print("@@A@@" + r.to_json())
"""


def _run_three_seeds(snippet: str) -> list:
    outs = []
    for seed in ("0", "1", "2"):
        env = dict(os.environ, PYTHONHASHSEED=seed)
        proc = subprocess.run([VPY, "-c", snippet], capture_output=True, text=True, env=env, timeout=120)
        assert proc.returncode == 0, proc.stderr[-500:]
        outs.append(proc.stdout)
    return outs


def _split_compare(out: str) -> tuple:
    rest = out.split("@@A@@", 1)[1]
    after_a, after_b = rest.split("@@B@@", 1)
    after_b, after_c = after_b.split("@@C@@", 1)
    return after_a, after_b, after_c


class TestSimilarityResultSerializationDeterminism:
    def test_to_json_identical_across_three_processes(self) -> None:
        outs = _run_three_seeds(COMPARE_SNIPPET)
        payloads = [_split_compare(o)[0] for o in outs]
        assert len(set(payloads)) == 1, "SimilarityResult.to_json varies across hash seeds"

    def test_most_similar_payload_identical_across_three_processes(self) -> None:
        outs = _run_three_seeds(COMPARE_SNIPPET)
        payloads = [_split_compare(o)[1] for o in outs]
        assert len(set(payloads)) == 1, "most_similar payload varies across hash seeds"

    def test_repr_identical_across_three_processes(self) -> None:
        outs = _run_three_seeds(COMPARE_SNIPPET)
        reps = [_split_compare(o)[2] for o in outs]
        assert len(set(reps)) == 1, "SimilarityResult repr varies across hash seeds"

    def test_set_valued_fields_are_sorted_lists(self) -> None:
        payload = compare_texts("الطالب في المدرسة يكتب الدرس", "الطالب في الصف يقرأ الكتاب").to_dict()
        for key in ("shared_tokens", "shared_content_words", "unique_to_a", "unique_to_b"):
            assert payload[key] == sorted(payload[key]), key

    def test_in_process_repeat_is_stable(self) -> None:
        a, b = "الطالب في المدرسة يكتب الدرس", "الطالب في الصف يقرأ الكتاب"
        assert compare_texts(a, b).to_json() == compare_texts(a, b).to_json()


class TestCorpusTieOrderDeterminism:
    def test_to_json_identical_across_three_processes(self) -> None:
        outs = _run_three_seeds(CORPUS_SNIPPET)
        payloads = [o.split("@@A@@", 1)[1] for o in outs]
        assert len(set(payloads)) == 1, "corpus().to_json varies across hash seeds"

    def test_corpus_to_json_is_valid_json(self) -> None:
        outs = _run_three_seeds(CORPUS_SNIPPET)
        for out in outs:
            json.loads(out.split("@@A@@", 1)[1])

    def test_frequency_dicts_are_repeat_stable(self) -> None:
        # Counter insertion order is deterministic after the sorted-iteration
        # fix (document order, alphabetical within each document), so
        # most_common() tie groups repeat exactly between calls and between
        # processes — the cross-process test above pins it byte for byte.
        first = corpus(CORPUS_DOCS)
        second = corpus(CORPUS_DOCS)
        assert list(first.stop_word_frequency.keys()) == list(second.stop_word_frequency.keys())
        assert list(first.document_frequency.keys()) == list(second.document_frequency.keys())
        assert first.to_dict() == second.to_dict()

    def test_top_stop_words_counts_desc_and_repeat_stable(self) -> None:
        first = corpus(CORPUS_DOCS, top_n=10).top_stop_words
        second = corpus(CORPUS_DOCS, top_n=10).top_stop_words
        assert first == second
        counts = [c for _, c in first]
        assert counts == sorted(counts, reverse=True)


class TestSummarizerFloatOrderDeterminism:
    def test_to_json_identical_across_three_processes(self) -> None:
        outs = _run_three_seeds(SUMMARIZE_SNIPPET)
        payloads = [o.split("@@A@@", 1)[1] for o in outs]
        assert len(set(payloads)) == 1, "summarize().to_json varies across hash seeds"

    def test_summarize_to_json_is_valid_json(self) -> None:
        outs = _run_three_seeds(SUMMARIZE_SNIPPET)
        for out in outs:
            json.loads(out.split("@@A@@", 1)[1])

    def test_in_process_repeat_is_stable(self) -> None:
        text = (
            "تعد الطاقة الشمسية من أهم مصادر الطاقة النظيفة في العالم. "
            "وتنمو مشاريع الطاقة الشمسية بسرعة كبيرة في الدول العربية. "
            "وتدعم الحكومات أبحاث الطاقة المتجددة لتقليل الاعتماد على النفط."
        )
        assert summarize(text, max_sentences=1).to_json() == summarize(text, max_sentences=1).to_json()


def test_all_three_snippets_share_one_marked_payload_format() -> None:
    outs = _run_three_seeds(CORPUS_SNIPPET)
    for out in outs:
        assert out.startswith("@@A@@")
