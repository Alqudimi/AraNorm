# One-call corpus summarization — `corpus_summarize()`

**Since 1.63.0** · zero dependencies · deterministic · zero drift with `summarize()`

## Contents

- [1. Why a corpus summarization surface](#1-why-a-corpus-summarization-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the summarization surface](#4-zero-drift-with-the-summarization-surface)
- [5. Compression semantics, ties and the unevidenced honesty rule](#5-compression-semantics-ties-and-the-unevidenced-honesty-rule)
- [6. corpus_summarize() vs summarize() vs search() vs cluster()](#6-corpus_summarize-vs-summarize-vs-search-vs-cluster)
- [7. Validation and empty input](#7-validation-and-empty-input)
- [8. JSON serialization](#8-json-serialization)
- [9. CLI session](#9-cli-session)
- [10. Recipes](#10-recipes)
- [11. Notes for AI agents](#11-notes-for-ai-agents)
- [12. FAQ](#12-faq)

## 1. Why a corpus summarization surface

The summarization toolkit has always answered the single-document question —
`summarize(text)` returns the extractive, deterministic summary of **one**
Arabic document (the TF-IDF sentence selection with the lead-position bonus
and stop-word filtering, the kept sentences with their scores, the
`compression_ratio`, the `top_keywords`). But every content desk, digest
builder and RAG pipeline asks the **collection** question, and until now you
had to hand-roll it:

> *what is every document actually saying, how much of the corpus survives
> the extractive cut, and which documents are so verbose that summarization
> discards most of them?*

`corpus_summarize(texts)` answers it in **one call** over the exact default
`ArabicTextSummarizer` engine: per-document verdicts with zero drift, plus
the corpus aggregates the single-text surface never computed as one report —
the aggregate word compression over the documents with evidence (total kept
words / total original words), the mean compression with its population
spread, the total sentence counts, the most-verbose / most-succinct
triage entry points, the dominant keywords ranked by document frequency,
the honest evidenced / unevidenced split and deterministic recommendations.

## 2. Quick start

```python
from aranorm import corpus_summarize

texts = [
    "العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. من جد وجد. ومن زرع حصد. النجاح يحتاج صبراً. الصبر مفتاح الفرج.",
    "الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المستمرة على مر العصور. وتتقلص الأسواق وترتفع الأسعار. لكن الأمل يبقى راسخاً عند كثير من الباحثين.",
    "مرحبا",
    "",
    "...",
]

report = corpus_summarize(texts)          # one call over the whole collection
report.texts_count                        # 5
(report.evidenced, report.unevidenced)    # (3, 2)
report.documents[0].summary_text          # 'العلم نور. يفتح العقل أبواب الفهم.'
report.corpus_compression_ratio           # 0.413 — total kept words / total original words
report.mean_compression                   # 0.5952 — mean over the documents WITH evidence
report.compression_std                    # 0.2993 — population spread over the same docs
report.total_original_sentences           # 11
report.total_summary_sentences            # 4
report.most_verbose                       # 0 — triage entry point (lowest compression)
report.most_succinct                      # 2 — triage entry point (highest compression)
report.dominant_keywords
# ['أبواب', 'الأزمات', 'الأسواق', 'الاقتصاد', 'العالمي', 'العصور',
#  'العقل', 'العلم', 'الفهم', 'المستمرة']
report.summary()
# 'Summarization: 5 text(s) — 3 with summarization evidence + 2 without; aggregate compression 0.41; most verbose at index 0.'
```

## 3. Reading the report

**Per-document layer** — `report.documents` keeps input order; each
`SummaryDoc` carries the extractive `summary_text`, the kept
`summary_sentences`, the TF-IDF `sentence_scores`, the sentence counts,
the `compression_ratio` and the `top_keywords` — zero drift with
`summarize(t)` for every carried field. The echoed `original_text` is
deliberately **not** carried — the report is position-addressed, not
text-addressed (the same doctrine as `QualityDoc`):

```python
doc = report.documents[0]
doc.index                                 # 0
doc.summary_text                          # 'العلم نور. يفتح العقل أبواب الفهم.'
doc.summary_sentences                     # ['العلم نور.', 'يفتح العقل أبواب الفهم.']
doc.summary_sentence_count                # 2
doc.original_sentence_count               # 7
doc.compression_ratio                     # 0.2857
doc.sentence_scores["العلم نور."]         # 1.0
doc.top_keywords[:4]                      # ['العلم', 'نور', 'يفتح', 'العقل']
"original_text" in doc.to_dict()          # False — position-addressed by design
```

**Corpus layer** — the aggregates computed once over the collection:

- `evidenced` / `unevidenced` — the honest split (documents with / without
  at least one Arabic letter).
- `mean_compression` — mean `compression_ratio` over the documents **with
  evidence**; the unevidenced are excluded (their 0.0 is the engine's
  zero-content default, not a measurement).
- `compression_std` — population standard deviation over the same docs.
- `corpus_compression_ratio` — the aggregate cut: total kept words / total
  original words over the documents with evidence. This is the honest
  corpus-level counterpart of the engine's word-based per-document
  `compression_ratio` — long documents weigh proportionally.
- `total_original_sentences` / `total_summary_sentences` — sentence totals
  over the documents with evidence.
- `most_verbose` / `most_succinct` — triage entry points (lowest / highest
  compression among documents with evidence); ties resolve to the earlier
  index.
- `dominant_keywords` — the vocabulary the extractor's selection keyed on
  across the documents with evidence, ranked by document frequency (a
  keyword counts once per document regardless of repetitions); ties resolve
  to the lexicographically earlier keyword; capped at 10 entries.
- `recommendations` — deterministic, actionable next steps.

## 4. Zero drift with the summarization surface

The corpus layer runs the exact default `ArabicTextSummarizer` — no tuned
copy, no simplified proxy. Every per-document verdict is field-identical to
`summarize(t)`:

```python
from aranorm import summarize

texts = ["العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم.", "مرحبا"]
report = corpus_summarize(texts)
for i, text in enumerate(texts):
    expected = {
        "index": i,
        **{k: v for k, v in summarize(text).to_dict().items() if k != "original_text"},
    }
    assert report.documents[i].to_dict() == expected      # passes
```

That means any digest you build from the corpus report is backed by the
same numbers the single-text surface reports — no drift between the two
layers.

## 5. Compression semantics, ties and the unevidenced honesty rule

**What compression means** — the engine's `compression_ratio` is
word-based: kept words / original words. A single-sentence document
summarizes to itself with compression 1.0 (a pass-through); the canonical
7-sentence article above keeps 5 of 21 words (0.2857). The corpus-level
`corpus_compression_ratio` sums the same numerator and denominator across
the documents with evidence, so a long verbose document dominates the
aggregate exactly as it would dominate a real digest.

**The extractive ceiling** — with the default `ratio=0.3` the selector
fills its word budget sentence by sentence, so a multi-sentence document's
compression hovers around 0.3 with the overshoot of the last kept sentence
(the 14-sentence probe above bottoms out at 0.2653). This is why the
per-document "most verbose" routing gate sits at `VERBOSE_DOC_THRESHOLD ==
0.3`: a document below it is genuinely dominated by discarded material, and
`corpus_summarize` names it as the first trim target.

**Triage ties** — `most_verbose` and `most_succinct` compare compression
ratios over the documents with evidence in input order, so the **earlier
index wins** any tie; when all evidenced documents compress identically the
two endpoints coincide.

**Dominant-keyword ties** — keywords tie on document frequency resolve to
the lexicographically earlier keyword (deterministic under any
`PYTHONHASHSEED`); the list is capped at `SUMMARY_KEYWORD_LIMIT == 10`.

**The unevidenced honesty rule** — the extractor's TF-IDF selection scores
sentences via Arabic content words. A document without a single Arabic
letter (empty, whitespace-only, punctuation-only, digit-only or
Latin-only) yields the engine's zero-content defaults — an empty summary,
or a pass-through with compression 0.0. The corpus layer refuses to treat
that default as a measurement: such a document is excluded from every
aggregate and is reported as *without summarization evidence*:

```python
report = corpus_summarize(["نص عربي واضح للقارئ.", "hello world", "", "123 456"])
report.documents[1].compression_ratio     # 0.0 (the engine's zero-content default)
report.evidenced                          # 1
report.unevidenced                        # 3
report.mean_compression                   # 1.0 — over the one evidenced document only
```

A document with at least one Arabic letter always carries evidence —
`"نص 123"` is evidenced; `"123 456"` and `"hello world"` are not.

## 6. corpus_summarize() vs summarize() vs search() vs cluster()

- `summarize(text)` — one text in, one extractive summary out. Use it to
  produce the final digest of an individual document the corpus layer
  flagged.
- `corpus_summarize(texts)` — the collection question: per-document
  summaries + corpus aggregates + triage + recommendations in one call.
- `search(texts, query)` — ranks sentences against a query; use it to
  inspect the wording around a dominant keyword the report surfaced.
- `cluster(texts)` — groups documents by vocabulary overlap; pair it with
  `corpus_summarize` to digest each cluster separately.
- `corpus_quality(texts)` / `corpus_readability(texts)` — the cleanliness
  and difficulty views; `corpus_summarize()` answers a different question
  (what survives the cut), and the three compose naturally: quality for
  routing, summarization for digesting, readability for audience tuning.
- `chunk(text)` — splits one long document into LLM-ready pieces;
  `corpus_summarize()` condenses a whole collection first so the chunks
  that matter get built from summaries, not raw bulk.

## 7. Validation and empty input

Identical to every corpus one-call surface: an empty iterable is valid and
yields an empty report; a single `str` and non-`str` members raise
`InvalidTextError`:

```python
from aranorm.exceptions import InvalidTextError

corpus_summarize([]).texts_count          # 0
corpus_summarize([]).summary()            # 'Empty corpus.'
corpus_summarize([]).most_verbose         # None

try:
    corpus_summarize("نص مفرد")
except InvalidTextError:
    ...                                   # a bare str is not a corpus

corpus_summarize(["نص عربي", 42])         # InvalidTextError: document at index 1 is int, expected str
```

## 8. JSON serialization

`to_dict()` / `to_json()` are deterministic and byte-identical across
processes for the same corpus:

```python
import json
from aranorm import corpus_summarize

report = corpus_summarize(["الكتاب جميل والمحتوى مفيد للقارئ العربي بجمل موحشة.", ""])
payload = json.loads(report.to_json())
list(payload.keys())
# ['texts_count', 'documents', 'evidenced', 'unevidenced', 'mean_compression',
#  'compression_std', 'corpus_compression_ratio', 'total_original_sentences',
#  'total_summary_sentences', 'most_verbose', 'most_succinct',
#  'dominant_keywords', 'recommendations']
payload["corpus_compression_ratio"]       # 1.0
payload["evidenced"]                      # 1
```

Rebuild the report from JSON with the exported dataclasses —
`SummaryCorpusReport(**{k: v for k, v in payload.items() if k !=
"documents"})` plus one `SummaryDoc(**d)` per entry of
`payload["documents"]`.

## 9. CLI session

The `summaryreport` command reads a file (one document per line; blank
lines are skipped) and prints the corpus report:

```bash
cat texts.txt
# العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. من جد وجد. ومن زرع حصد. النجاح يحتاج صبراً. الصبر مفتاح الفرج.
# الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المستمرة على مر العصور. وتتقلص الأسواق وترتفع الأسعار. لكن الأمل يبقى راسخاً عند كثير من الباحثين.
# مرحبا
# ...

python -m aranorm.cli summaryreport -f texts.txt
# Documents        : 4
# Aggregate cut    : kept 4 sentence(s) of 11 — compression 0.4130
# Mean compression : 0.5952 (spread 0.2993)
# Triage entry     : most verbose #0 / most succinct #2
# Keywords         : أبواب, الأزمات, الأسواق, الاقتصاد, العالمي, العصور, العقل, العلم
# Evidenced        : 3 + 1 without summarization evidence
# Documents        :
#   #0 — 2/7 sentence(s), compression 0.2857: العلم نور. يفتح العقل أبواب الفهم.
#   #1 — 1/3 sentence(s), compression 0.5000: الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المستمرة عل
#   #2 — 1/1 sentence(s), compression 1.0000: مرحبا
#   #3 — 1/1 sentence(s), compression 0.0000: ...
# Recommendations  :
#   - 1 document(s) carry no summarization evidence — review them individually with summarize().
#   - Document at index 0 is the most verbose (compression ratio 0.29) — the extractor discards most of it; trim or split it before downstream modeling.
# Summary          : Summarization: 4 text(s) — 3 with summarization evidence + 1 without; aggregate compression 0.41; most verbose at index 0.

python -m aranorm.cli summaryreport -f texts.txt --json   # machine-readable, echoes "texts"
```

## 10. Recipes

**Digest triage** — build the collection digest, then produce the
per-document summaries exactly as the engine chose them:

```python
from aranorm import corpus_summarize, summarize

texts = [
    "العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. من جد وجد. ومن زرع حصد. النجاح يحتاج صبراً. الصبر مفتاح الفرج.",
    "الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المستمرة على مر العصور. وتتقلص الأسواق وترتفع الأسعار. لكن الأمل يبقى راسخاً عند كثير من الباحثين.",
    "مرحبا",
]
report = corpus_summarize(texts)
report.most_verbose                       # 0 — trim this one first
report.total_summary_sentences            # 4 — the whole digest is four sentences
[doc.summary_text for doc in report.documents]
# ['العلم نور. يفتح العقل أبواب الفهم.',
#  'الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المستمرة على مر العصور.',
#  'مرحبا']
```

**Pass-through audit** — single-sentence corpora need sentence-level tools,
not summarization; the report says so explicitly:

```python
report = corpus_summarize(["مرحبا بك", "السلام عليكم جميعاً"])
report.corpus_compression_ratio           # 1.0 — nothing was discarded
report.recommendations[0]
# 'Every evidenced document is a single sentence — summarization is a pass-through here; sentence-level tools (search(), keywords()) fit better.'
```

**Dominant-keyword inspection** — the keywords the selector keyed on are
your corpus' thematic glue; inspect the context when one of them is
unintended:

```python
report = corpus_summarize([
    "الكتاب جميل والمحتوى مفيد للقارئ العربي بجمل موحشة.",
    "الكتاب جميل والمحتوى مفيد للقارئ العربي بجمل موحشة.",
])
report.dominant_keywords[0]               # 'العربي' — carried by both documents
report.recommendations[-1]
# '"العربي" drives 2 summary(ies) across the corpus — inspect its wording with search(texts, "العربي") if it is unintended.'
```

**Pre-RAG condensation gate** — a lean corpus feeds retrieval directly; a
verbose one should be condensed before embedding:

```python
gate = corpus_summarize(CANON)
gate.corpus_compression_ratio             # 0.413 — 59% of the words are extractive noise
gate.most_verbose                         # 0 — start the trim here
```

## 11. Notes for AI agents

- Import path: `from aranorm import corpus_summarize` (the analysis
  namespace exposes `analyze_corpus_summarize`, `SummaryCorpusAnalyzer`,
  `SummaryCorpusReport`, `SummaryDoc`, `SUMMARY_KEYWORD_LIMIT`,
  `VERBOSE_DOC_THRESHOLD` and `LEAN_CORPUS_THRESHOLD`).
- One call, no setup, no models: `corpus_summarize(texts)` accepts any
  iterable of `str` (list, generator, file lines) and returns a
  `SummaryCorpusReport` carrying `to_dict()` / `to_json()` / `summary()`.
- The report is **position-addressed**: per-document evidence lives in
  `report.documents[i]` (with `index`); the echoed `original_text` is
  deliberately not carried — every other `SummaryResult` field is,
  field-identical to `summarize(t)`.
- Compression semantics: word-based kept/original; `mean_compression` and
  `compression_std` run over the documents **with evidence** only; the
  unevidenced (no Arabic letter at all) are excluded from every aggregate
  and counted in `unevidenced`.
- Ties: triage endpoints → earlier input index; dominant keywords →
  lexicographically earlier keyword. All aggregates are deterministic; the
  same corpus produces byte-identical JSON in every process.
- Capability manifest: `aranorm.capabilities()["corpus_summarize"]` carries
  the section (engines, defaults, aggregates, unevidenced rule).
- CLI: `python -m aranorm.cli summaryreport -f FILE [--json]`.
- Stable facts (1.63.0): 329 top-level named exports, 79 CLI commands,
  195 analysis-namespace names, 33 top-level one-shot `analyze_*`
  functions.

## 12. FAQ

**Does the corpus layer re-tune the summarizer?** No — it runs the exact
default `ArabicTextSummarizer` (TF-IDF sentence scoring, lead-position
bonus 1.2, stop-word filtering, `ratio=0.3`); zero drift with `summarize()`
is test-pinned.

**Why is an empty document not "0.0 compression" in the corpus aggregates?**
The extractor's zero-content default (empty summary or pass-through with
compression 0.0) is not a measurement. A document without a single Arabic
letter carries no summarization evidence; the corpus layer reports it as
unevidenced instead of folding a fake 0.0 into the mean.

**Why can `mean_compression` differ from `corpus_compression_ratio`?**
`mean_compression` averages per-document ratios (each document weighs
equally); `corpus_compression_ratio` is total kept words / total original
words (long documents weigh proportionally). Both are reported because
they answer different questions: the typical document vs the typical word.

**How do I cap the digest length per document?** The corpus surface runs
the default engine; call `summarize(text, max_sentences=N)` for the
documents you want capped — the per-document verdicts stay field-identical
to the single-text surface at the same parameters.

**Is it deterministic?** Yes — rule-based, no randomness; repeated calls
and cross-process runs yield byte-identical JSON.

**What is the difference from corpus_quality()?**
`corpus_quality()` answers "how well is every document written" (the
cleanliness view); `corpus_summarize()` answers "how much of every document
survives the extractive cut" (the digest view — summary, compression,
triage, selection keywords). Both run over the same corpus with the same
zero-drift contract.
