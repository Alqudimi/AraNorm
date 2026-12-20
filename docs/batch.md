# One-call batch analysis — `batch()`

> **Version: 1.48.0** — the function documented here shipped in 1.48.0
> and is stable public API. This page contains only values captured from
> real executions against this exact version.

Before an Arabic corpus is published, indexed, or fed to a downstream model
somebody has to answer the corpus-level questions: how large is it, how
healthy is its quality, which scripts and language labels dominate it, how
much vocabulary does it carry, and what should be fixed first. Before 1.48.0
the answers were scattered across five engines (`CorpusAnalyzer`,
`QualityScoreAnalyzer`, `SpellingAnalyzer`, `LanguageDetector` and the
aggregating `BatchAnalyzer`). Since 1.48.0 they are one call::

    from aranorm import batch

    report = batch(texts)   # the whole collection, one call

The surface runs the exact `BatchAnalyzer` engine the analysis toolkit has
always exposed (`analyze_batch`) — one implementation, two entry points, no
drift. Everything is rule-based and fully deterministic: no models, no
network, no randomness, and byte-identical JSON for the same corpus in every
process.

## Contents

- [1. Why a batch surface](#1-why-a-batch-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. The two distributions (language vs dialect labels)](#4-the-two-distributions)
- [5. Spelling aggregates and recommendations](#5-spelling-aggregates-and-recommendations)
- [6. Validation and empty input](#6-validation-and-empty-input)
- [7. Serialization and the CLI](#7-serialization-and-the-cli)
- [8. Recipes](#8-recipes)
- [9. For AI agents](#9-for-ai-agents)
- [10. FAQ](#10-faq)

## 1. Why a batch surface

Every per-text surface in this library answers a question about *one* text.
Pipelines rarely have one text: a RAG store holds hundreds of chunks, a news
archive holds thousands of articles, a classroom corpus holds a term's
essays. What those pipelines need first is not per-text detail but a
**corpus verdict**: is this data worth indexing as-is, or does it need
normalization, spelling cleanup or readability work first — and where?

`batch()` bundles the five engines into one aggregated report so a single
call yields the verdict: size (texts/words/chars), composite quality with
band counts, script and detector-label distributions, readability average,
spelling issue totals with the most frequent corrections, vocabulary size
and lexical diversity, plus a short list of actionable recommendations.

## 2. Quick start

```python
from aranorm import batch

texts = [
    "العلم نور والجهل ظلام. في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة.",
    "ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته.",
    "أعلنت الشركة عن نتائجها المالية الربعية أمام المستثمرين في الرياض أمس.",
    "احتفلت المدينة بعيدها الوطني بحضور آلاف الزوار وفعاليات ثقافية متنوعة.",
    "كتب الكاتب رواية جديدة تحكي قصة القرية قبل خمسين عاماً بأسلوب بسيط.",
]

report = batch(texts)

print(report.texts_count)            # 5
print(report.summary())
# Corpus: 5 text(s), 57 words, avg quality 85.2/100 (0 spelling issue(s)).
print(report.quality_distribution.to_dict())
# {'excellent': 0, 'good': 5, 'fair': 0, 'poor': 0}
print(report.language_distribution)  # {'arabic': 5}
print(report.total_tokens, report.total_chars, report.unique_words)  # 57 342 55
print(report.avg_quality_score)      # 85.22
print(report.avg_readability)        # 68.29
print(round(report.corpus_lexical_diversity, 4))  # 0.9767
print(report.recommendations)
# ['A significant share of texts is hard to read — shorten sentences and simplify vocabulary.']
```

Every value above is captured from a real execution against 1.48.0.

## 3. Reading the report

`BatchAnalysisReport` fields:

| Field | Meaning |
| --- | --- |
| `texts_count` | Number of documents analyzed |
| `total_tokens` | Combined Arabic word token count |
| `total_chars` | Combined character count |
| `avg_quality_score` | Mean composite quality (0–100), rounded to 2 decimals |
| `quality_distribution` | Band counts: `excellent` ≥ 90, `good` ≥ 75, `fair` ≥ 55, `poor` < 55 |
| `language_distribution` | Script-level labels per text (`arabic` / `latin` / `mixed`) |
| `dialect_distribution` | Raw detector labels per text (`arabic` / `arabizi` / `latin` / `mixed` / `numeric` / `unknown`) |
| `avg_readability` | Mean readability component score across texts |
| `spelling_issues_total` | Total spelling issues found across all texts |
| `unique_words` | Size of the union of vocabulary across the corpus |
| `top_issues` | Most frequent corrections, most frequent first, ties alphabetical |
| `corpus_lexical_diversity` | Corpus-level lexical diversity (unique words / total words) |
| `recommendations` | Actionable corpus-level advice (see section 5) |

`summary()` renders the one-line human digest:

```python
report.summary()
# 'Corpus: 5 text(s), 57 words, avg quality 85.2/100 (0 spelling issue(s)).'
```

## 4. The two distributions

`language_distribution` and `dialect_distribution` are deliberately different
views of the same per-text detection:

- `language_distribution` uses the **script-level classification**: a text is
  `arabic` when its Arabic character ratio exceeds 0.5, `latin` when its
  Latin ratio exceeds 0.5, `mixed` otherwise (with the detector label as
  fallback when neither script is present).
- `dialect_distribution` uses the **raw detector label**, which can
  distinguish `arabizi` (Latin-script Arabic written in chat alphabet) from
  plain `latin`, and `numeric`/`unknown` for degenerate texts.

The same three texts therefore land in different buckets:

```python
mixed = batch(["enta tayeb w ana kaman tayez", "hello أهلا ومرحبا", texts[0]])
print(mixed.language_distribution)   # {'latin': 1, 'arabic': 2}
print(mixed.dialect_distribution)    # {'latin': 1, 'mixed': 1, 'arabic': 1}
```

The Arabizi text counts as `latin` at script level while the half-Arabic
`hello أهلا ومرحبا` counts as `mixed` at detector level but not at script
level (each script is exactly at 0.5, neither exceeds it). If you only care
"how much of my corpus is really Arabic script", read
`language_distribution`; if you want the detector's finer verdict per text,
read `dialect_distribution`.

## 5. Spelling aggregates and recommendations

Spelling corrections are aggregated corpus-wide. Each per-text correction
(`word -> replacement`) accumulates its frequency across texts and the top
list is emitted most-frequent-first with alphabetical tie-breaking — a
stable order that never varies between processes:

```python
misspelled = batch([
    "مسئول الاعلان عن الحدث الاهمية.",
    "مسئول الاعلان عن الحدث.",
    "الاعلان الاهمية عن الحدث.",
])
print(misspelled.summary())
# 'Corpus: 3 text(s), 13 words, avg quality 69.4/100 (6 spelling issue(s)).'
print(misspelled.top_issues)
# [{'correction': 'الاعلان->الإعلان', 'count': 3},
#  {'correction': 'مسئول->مسؤول', 'count': 2},
#  {'correction': 'الاهمية->الأهمية', 'count': 1}]
print(misspelled.quality_distribution.to_dict())
# {'excellent': 0, 'good': 0, 'fair': 3, 'poor': 0}
print(misspelled.recommendations)
# ['Over half of the corpus scored fair or poor — consider running bulk normalization and spelling correction first.',
#  'Address 6 spelling issue(s) before publishing or feeding the corpus to downstream models.',
#  'A significant share of texts is hard to read — shorten sentences and simplify vocabulary.']
```

The recommendation rules (evaluated in this order, first-match appended):

1. **Bulk normalization** — when ≥ 50% of texts score fair or poor.
2. **Spelling cleanup** — when any spelling issue was found.
3. **Readability simplification** — when ≥ 1/3 of texts score below 70.
4. Otherwise the corpus is healthy: `"Corpus quality looks healthy overall."`

## 6. Validation and empty input

The validation contract mirrors `corpus()`:

```python
batch("نص واحد فقط")
# InvalidTextError: batch() expects an iterable of str documents, got a single str
batch([123])
# InvalidTextError: batch() expects str documents, got int
```

An empty iterable is valid and returns an empty report — "no data" is a
verdict, not an error:

```python
empty = batch([])
print(empty.texts_count)  # 0
print(empty.summary())    # 'Empty corpus.'
print(empty.to_dict())
# {'texts_count': 0, 'total_tokens': 0, 'total_chars': 0, 'avg_quality_score': 0.0,
#  'quality_distribution': {'excellent': 0, 'good': 0, 'fair': 0, 'poor': 0},
#  'language_distribution': {}, 'dialect_distribution': {}, 'avg_readability': 0.0,
#  'spelling_issues_total': 0, 'unique_words': 0, 'top_issues': [],
#  'recommendations': [], 'corpus_lexical_diversity': 0.0}
```

Any iterable works — lists, tuples, generators:

```python
batch(t for t in texts[:2]).texts_count  # 2
```

## 7. Serialization and the CLI

The report serializes to plain JSON (`to_dict()` / `to_json()`, round-trip
safe):

```python
import json
same = json.loads(report.to_json())
print(same["texts_count"])  # 5
```

The `batchreport` CLI command routes through the same surface — one
implementation, zero drift. Write one document per line:

```console
$ cat corpus.txt
العلم نور والجهل ظلام. في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة.
ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته.
أعلنت الشركة عن نتائجها المالية الربعية أمام المستثمرين في الرياض أمس.
احتفلت المدينة بعيدها الوطني بحضور آلاف الزوار وفعاليات ثقافية متنوعة.
كتب الكاتب رواية جديدة تحكي قصة القرية قبل خمسين عاماً بأسلوب بسيط.

$ aranorm batchreport -f corpus.txt
Documents        : 5
Words / chars    : 57 / 342
Avg quality      : 85.22/100
Quality bands    : excellent 0 · good 5 · fair 0 · poor 0
Languages        : {'arabic': 5}
Dialect labels   : {'arabic': 5}
Avg readability  : 68.29
Spelling issues  : 0 (unique words: 55)
Recommendations  :
  - A significant share of texts is hard to read — shorten sentences and simplify vocabulary.
Summary          : Corpus: 5 text(s), 57 words, avg quality 85.2/100 (0 spelling issue(s)).

$ aranorm batchreport -f corpus.txt --json   # full report + "texts" echo, for agents
```

Note: the pre-existing `aranorm batch` command is the **bulk normalizer**
(CSV/JSON/JSONL export) and keeps its meaning; the corpus-wide analysis
report is `batchreport`.

## 8. Recipes

**Gate a RAG ingest.** Refuse low-quality chunks before they pollute the
store:

```python
report = batch(chunks)
if report.quality_distribution.poor > 0 or report.spelling_issues_total > 0:
    print("run normalization + spelling pass first:", report.recommendations)
```

**Monitor a crawl.** Per-batch script mix tells you when a source drifted:

```python
print(batch(new_pages).language_distribution)  # {'arabic': 480, 'latin': 20}
```

**Prefer clean duplicates.** Combine with the corpus toolkit: `corpus()`
for frequencies, `batch()` for the quality verdict, `overlap()` for
deduplication candidates — all three accept the same list of documents.

**Arabizi share.** `dialect_distribution.get("arabizi", 0)` counts
Latin-script Arabic texts even though `language_distribution` calls them
`latin`.

## 9. For AI agents

- One call: `from aranorm import batch; report = batch(texts)`.
- `report.to_json()` is stable JSON — safe to persist or emit.
- Engine identity: `batch(texts).to_dict() == analyze_batch(texts).to_dict()`
  is `True` — the surface and the legacy analysis shortcut agree exactly.
- Determinism: two `batch()` calls on the same corpus produce byte-identical
  `to_json()` output in any process.
- CLI equivalent: `aranorm batchreport -f file.txt --json` (one document per
  line) emits the same payload plus a `"texts"` echo.
- Empty corpus is a valid verdict (`texts_count == 0`), not an exception.
- Errors are typed: `InvalidTextError` for a bare `str` or non-`str` members.

## 10. FAQ

**How is this different from `corpus()`?** `corpus()` mines word-level
statistics (stop-word density, frequency tables, per-document breakdowns).
`batch()` is the quality/health verdict: composite quality bands, script
mix, spelling totals, recommendations. Use both on the same corpus — they
share the underlying `CorpusAnalyzer` baseline.

**Why does the Arabizi text not show as `arabizi` in
`language_distribution`?** `language_distribution` is script-level by
design (`arabic`/`latin`/`mixed`); the detector's finer labels
(`arabizi`, `numeric`, `unknown`) live in `dialect_distribution`.

**Can I pass one text?** Yes — wrap it: `batch([text])`. A bare string is
rejected to avoid the classic "iterate characters" bug.

**Is it deterministic?** Yes. Distribution keys follow first-occurrence text
order; `top_issues` sorts by descending count then alphabetically; floats
are rounded the same way every run.

**What about very large corpora?** The engine is linear in total text size
and allocates only per-text aggregates; the spelling pass dominates runtime
for long corpora. Batch in chunks of thousands if you need progress
reporting between calls.
