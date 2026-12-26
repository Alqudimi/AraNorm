# One-call corpus idioms — `corpus_idioms()`

**Since 1.67.0** · zero dependencies · deterministic · zero drift with `idioms()` / `analyze_idioms()`

## Contents

- [1. Why a corpus idiom surface](#1-why-a-corpus-idiom-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the idiom surface](#4-zero-drift-with-the-idiom-surface)
- [5. Evidence semantics, ties and the zero-reading honesty rule](#5-evidence-semantics-ties-and-the-zero-reading-honesty-rule)
- [6. corpus_idioms() vs idioms() vs corpus_style() vs corpus_spelling()](#6-corpus_idioms-vs-idioms-vs-corpus_style-vs-corpus_spelling)
- [7. Validation and empty input](#7-validation-and-empty-input)
- [8. JSON serialization](#8-json-serialization)
- [9. CLI session](#9-cli-session)
- [10. Recipes](#10-recipes)
- [11. Notes for AI agents](#11-notes-for-ai-agents)
- [12. FAQ](#12-faq)

## 1. Why a corpus idiom surface

The idiom toolkit has always answered the single-document question —
`idioms(text)` returns the offset-addressable fixed-expression report
of **one** Arabic document (the spans with `text`/`canonical`/
`category`/`start`/`end`, the count, the category grouping and the
first-occurrence canonical forms). But every editorial desk,
register-audit pipeline and pre-publication gate asks the
**collection** question, and until now you had to hand-roll it:

> *which documents lean on idioms and fixed expressions, which
> canonical forms and categories does the corpus lean on, and which
> documents read boilerplate in their fixed phrasing?*

`corpus_idioms(texts)` answers it in **one call** over the exact
default `IdiomAnalyzer` engine: per-document verdicts with zero drift,
plus the corpus aggregates the single-text surface never computed as
one report — the corpus-wide `total_idioms` over the
`docs_with_idioms` documents that carry any, the `mean_idiom_count`
with its population spread, the `dominant_idioms` ranked by
corpus-wide occurrence over the canonical dictionary form, the
aggregated `category_distribution`, the most-idiomatic / plainest
triage entry points, the honest evidenced / unevidenced split and
deterministic recommendations.

## 2. Quick start

```python
from aranorm import corpus_idioms

texts = [
    "إن شاء الله سافر غداً على أي حال",
    "العلم نور والعمل ثمرة النجاح.",
    "إن شاء الله يوفقهم في النهاية",
]

report = corpus_idioms(texts)            # one call over the whole collection
report.texts_count                       # 3
(report.evidenced, report.unevidenced)   # (3, 0)
(report.total_idioms, report.docs_with_idioms)  # (4, 2)
report.mean_idiom_count                  # 1.3333 — mean over the documents WITH evidence
report.idiom_count_std                   # 0.9428 — population spread over the same docs
report.most_idiomatic                    # 0 — highest idiom count (earlier-index ties)
report.plainest                          # 1 — the zero-reading document
report.dominant_idioms                   # ['إن شاء الله', 'على أي حال', 'في النهاية']
report.category_distribution             # {'دعاء': 2, 'استدراك': 1, 'زمن': 1}
```

Every value above was executed on the real engine before being written
here.

## 3. Reading the report

- `documents` — one `IdiomDoc` per input document, **in input
  order**, each carrying the `idioms(t)` measurements: the
  offset-addressable `idiom_spans` (`text` as it appears,
  `canonical`, `category`, `start`/`end` — source-true:
  `text[span.start:span.end] == span.text`), `idiom_count`,
  `unique_idioms` (canonical forms in first-occurrence order) and
  `categories` (first-occurrence order), plus a `headline()` helper
  (the first canonical form for CLI listings) and `to_dict()`.
- `evidenced` / `unevidenced` — the honest split (see section 5).
- `total_idioms` — sum of `idiom_count` over the documents with
  evidence.
- `docs_with_idioms` — documents with evidence that carry **at least
  one** fixed expression.
- `mean_idiom_count` / `idiom_count_std` — mean and **population**
  standard deviation over the documents **with evidence**; the
  unevidenced are excluded. An all-unevidenced corpus yields `0.0`.
- `dominant_idioms` — the distinct idioms aggregated across the
  documents with evidence by their **canonical dictionary form**,
  ranked occurrence-descending with lexicographic ties, capped at
  `IDIOM_REPORT_LIMIT == 10`.
- `category_distribution` — the aggregated category counts ranked
  count-descending with lexicographic ties (a deterministic order
  across processes, unlike the per-document first-occurrence order).
- `most_idiomatic` / `plainest` — the indices of the highest / lowest
  `idiom_count` documents among the evidenced; ties resolve to the
  **earlier index**; `None` when no document carries evidence.
- `recommendations` — deterministic, actionable next steps.
- `summary()` — a one-line verdict; `to_dict()` / `to_json()` for
  serialization.

## 4. Zero drift with the idiom surface

The corpus engine runs the **exact default** `IdiomAnalyzer` — the
same variant-tolerant detector behind the public `idioms()` — and
every carried per-document field agrees field-for-field with
`idioms(t)` for every document it measures:

```python
from aranorm import corpus_idioms, idioms

text = "إن شاء الله سافر غداً على أي حال"
single = idioms(text)
doc = corpus_idioms([text]).documents[0]
assert doc.idiom_count == 2 == single.idiom_count
assert doc.unique_idioms == ["إن شاء الله", "على أي حال"] == single.unique_idioms
assert doc.idiom_spans[0].category == "دعاء" == single.idioms[0].category
```

The echoed `original_text` is deliberately **dropped**: the report is
position-addressed, not text-addressed — the same doctrine as
`LoanwordDoc` — while the offset spans stay source-true.

## 5. Evidence semantics, ties and the zero-reading honesty rule

**The evidence gate is engine-native.** The detector short-circuits
blank documents — empty or whitespace-only — and those are covered by
`unevidenced`. Every **non-blank** document IS measured: an
`idiom_count` of zero is a real zero reading (no fixed expressions
found), never a default. A punctuation-only document (`"!!! ???"`) is
non-blank, so it is measured too.

**Tie rule.** The triage scan walks documents in input order and only
replaces the running best on a strictly better value — so equal
counts keep the **earlier index** for both `most_idiomatic` and
`plainest`.

**Recommendations** (all deterministic):

- no evidenced documents → verify with `idioms()` individually;
- some unevidenced (blank) documents → review them individually with
  `idioms()`;
- a most-idiomatic document carrying **3+** fixed expressions
  (`HEAVY_IDIOM_DOC_THRESHOLD`) routes to a register review with its
  spans as the audit trail;
- a canonical form carried **2+ times** corpus-wide
  (`BOILERPLATE_IDIOM_THRESHOLD`) routes to an editorial-policy
  decision (keep for tone, or normalize at the source);
- a zero-idiom corpus (evidenced documents, no fixed expressions)
  gets a formal-register confirmation;
- the dominant category is always named as the register-audit route.

## 6. corpus_idioms() vs idioms() vs corpus_style() vs corpus_spelling()

| Surface | Question | Scope |
| --- | --- | --- |
| `idioms(text)` | one document's fixed expressions with offsets | single text |
| `corpus_idioms(texts)` | which documents lean on idioms, which forms/categories dominate corpus-wide | collection |
| `corpus_style(texts)` | which register every document is written in | collection |
| `corpus_spelling(texts)` | which documents carry spelling issues | collection |

The **spell-check companion** rule: idioms are *not* spelling errors
even when their words would individually look like mistakes (e.g.
`ان شاء الله` missing the hamza) — the detector's coverage helper
(`IdiomAnalyzer.is_idiom_covered`) is what spell-checking pipelines
use to suppress those false positives. A corpus with heavy idiom
coverage and a `corpus_spelling()` pass should therefore be read
together: the idiom spans here name exactly which offsets the
spelling pass must skip.

## 7. Validation and empty input

```python
from aranorm import corpus_idioms
from aranorm.exceptions import InvalidTextError

corpus_idioms("إن شاء الله")     # InvalidTextError — a bare str is rejected (pass [text])
corpus_idioms(["نص", 42])        # InvalidTextError: document at index 1 is int, expected str
corpus_idioms([])                # valid: empty report, summary() == "Empty corpus."
corpus_idioms(t for t in texts)  # generators/file lines are fine
```

The validation contract matches `batch()`, `dedupe()`, `search()`,
`cluster()`, `corpus_topics()`, `timeline()`, `corpus_sentiment()`,
`corpus_emotions()`, `corpus_entities()`, `corpus_readability()`,
`corpus_dialects()`, `corpus_style()`, `corpus_keywords()`,
`corpus_complexity()`, `corpus_quality()`, `corpus_summarize()`,
`corpus_spelling()`, `corpus_fillers()`, `corpus_loanwords()` and
`corpus_roots()`.

## 8. JSON serialization

`to_dict()` returns a plain JSON-serializable dictionary; `to_json()`
serializes with `ensure_ascii=False, indent=2` (Arabic stays
readable). The same corpus produces **byte-identical** JSON in every
process (verified across three `PYTHONHASHSEED` values) — documents
keep input order and every ranking carries an explicit tie rule.

```python
from aranorm import corpus_idioms

texts = [
    "إن شاء الله سافر غداً على أي حال",
    "العلم نور والعمل ثمرة النجاح.",
    "إن شاء الله يوفقهم في النهاية",
]
payload = corpus_idioms(texts).to_dict()
payload["texts_count"]                    # 3
payload["evidenced"]                      # 3
payload["total_idioms"]                   # 4
payload["dominant_idioms"]                # ['إن شاء الله', 'على أي حال', 'في النهاية']
payload["category_distribution"]          # {'دعاء': 2, 'استدراك': 1, 'زمن': 1}
payload["documents"][0]["idiom_spans"][0] # {'text': 'إن شاء الله', 'canonical': 'إن شاء الله',
                                          #  'category': 'دعاء', 'start': 0, 'end': 11}
payload["documents"][1]["idiom_count"]    # 0 — a real zero reading
```

## 9. CLI session

```console
$ cat texts.txt
إن شاء الله سافر غداً على أي حال
العلم نور والعمل ثمرة النجاح.
إن شاء الله يوفقهم في النهاية

$ aranorm idiomsreport -f texts.txt
Documents        : 3
Idiom load       : 4 fixed expression(s) over 2 document(s) — mean 1.3333 (spread 0.9428)
Triage entry     : most idiomatic #0 / plainest #1
Dominant idioms  : إن شاء الله, على أي حال, في النهاية
Categories       : دعاء=2, استدراك=1, زمن=1
Evidenced        : 3 + 0 without idiom evidence
Documents        :
  #0 — 2 idiom(s), categories: دعاء, استدراك: إن شاء الله
  #1 — 0 idiom(s), categories: -: -
  #2 — 2 idiom(s), categories: دعاء, زمن: إن شاء الله
Recommendations  :
  - "إن شاء الله" appears 2 time(s) across the corpus — if the fixed expression is boilerplate, decide an editorial policy (keep for tone, or normalize at the source) before re-ingesting.
  - The corpus leans on دعاء expressions (2 occurrence(s)) — route the register audit there first.
Summary          : Idioms: 3 text(s) — 3 with idiom evidence + 0 without; 4 fixed expression(s) over 2 document(s); most idiomatic at index 0.

$ aranorm idiomsreport -f texts.txt --json   # full IdiomCorpusReport.to_dict() payload + "texts" echo
```

The CLI routes through the `corpus_idioms()` one-call surface — zero
drift; blank input lines are skipped.

## 10. Recipes

**Register audit before publication** — run `corpus_idioms()` on the
intake: the `most_idiomatic` index is where the informal flavor
concentrates; any document carrying 3+ fixed expressions gets a
register review with its spans as the audit trail.

**Boilerplate editorial policy** — when `dominant_idioms[0]` is
carried 2+ times (e.g. `إن شاء الله` in a news corpus), decide once —
keep for tone or normalize at the source — instead of case-by-case.

**Spell-check coordination** — pair with `corpus_spelling()`: the
idiom spans name exactly the offsets the spelling pass must skip, so
`ان شاء الله` is never "corrected" into a non-idiom.

**Cross-check with style** — `corpus_style()` labels the register
per document; `corpus_idioms()` names the fixed expressions behind an
informal label — reading both turns a register flag into an
actionable, span-addressed edit list.

## 11. Notes for AI agents

- One call: `corpus_idioms(texts)` where `texts` is any iterable of
  `str` (list, generator, file lines). A bare `str` raises
  `InvalidTextError` — pass `[text]`.
- Zero drift with `idioms()`: every carried per-document field agrees
  with `idioms(t)`; the echoed text is dropped (position-addressed
  report); spans are source-true.
- Empty corpus is valid: `texts_count == 0`, `most_idiomatic is
  None`, `summary() == "Empty corpus."`.
- `unevidenced` documents are blank (empty or whitespace-only) —
  **without idiom evidence**; every non-blank document is measured,
  so `idiom_count == 0` is a real zero reading.
- `mean_idiom_count` is computed over the documents **with
  evidence**; population spread; rounded to 4 decimals.
- `dominant_idioms` is capped at 10 entries; category order is
  count-descending with lexicographic ties.
- Triage tie rule: earlier input index wins.
- Deterministic: byte-identical JSON per corpus in every process; no
  models, no network, no randomness.
- CLI: `aranorm idiomsreport -f FILE [--json]` — same surface, zero
  drift.
- Machine-readable capability manifest: `aranorm capabilities --json`
  carries a dedicated `corpus_idioms` section (engines, defaults,
  method, per-document fields, aggregates).

## 12. FAQ

**Q: How is this different from `idioms()`?**
`idioms(text)` detects one document. `corpus_idioms(texts)` runs the
same detector over the whole collection and adds what a single report
cannot carry: the corpus-wide total, the mean/spread family, the
dominant idioms by corpus-wide occurrence, the aggregated category
distribution, the most-idiomatic/plainest triage and deterministic
recommendations.

**Q: Why is my blank document "unevidenced" while my empty-of-idioms
document is not?**
The detector short-circuits blank text — empty or whitespace-only.
Every non-blank document is genuinely scanned, so its zero idiom count
is a measurement. Only blank documents lack evidence.

**Q: Why does the report not carry the original texts?**
The report is position-addressed: documents live at their input
indices and spans carry exact offsets into the source text you passed
in. This keeps JSON payloads compact and avoids duplicating corpus
content — the same doctrine as the loanwords corpus report.

**Q: Why is `category_distribution` ordered differently from
`documents[i].categories`?**
The per-document `categories` keep the engine's first-occurrence
order; the corpus-wide distribution is ranked count-descending with
lexicographic ties so the JSON is deterministic across processes.

**Q: Two documents have the same idiom count — who wins the triage?**
The earlier input index (the scan only replaces on a strictly better
value).

**Q: Does it need models or network access?**
No — rule-based and fully deterministic, like every AraNorm analyzer.
