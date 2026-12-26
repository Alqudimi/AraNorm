# One-call corpus roots — `corpus_roots()`

**Since 1.67.0** · zero dependencies · deterministic · zero drift with `roots()` / `analyze_root_density()`

## Contents

- [1. Why a corpus root surface](#1-why-a-corpus-root-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the root surface](#4-zero-drift-with-the-root-surface)
- [5. Diversity semantics, ties and the unevidenced honesty rule](#5-diversity-semantics-ties-and-the-unevidenced-honesty-rule)
- [6. corpus_roots() vs roots() vs corpus_keywords() vs cluster()](#6-corpus_roots-vs-roots-vs-corpus_keywords-vs-cluster)
- [7. Validation and empty input](#7-validation-and-empty-input)
- [8. JSON serialization](#8-json-serialization)
- [9. CLI session](#9-cli-session)
- [10. Recipes](#10-recipes)
- [11. Notes for AI agents](#11-notes-for-ai-agents)
- [12. FAQ](#12-faq)

## 1. Why a corpus root surface

The root toolkit has always answered the single-document question —
`roots(text)` returns the deterministic root-density report of **one**
Arabic document (the examined content tokens, the distinct roots, the
hapax ratio, the top root and the `root_rich`/`moderate`/`sparse`
label). But every language desk, editorial pipeline and
pre-publication gate asks the **collection** question, and until now
you had to hand-roll it:

> *which documents derive their vocabulary richly from distinct
> trilateral roots, how much derivation texture does the corpus carry
> overall, and which documents read templated or boilerplate?*

`corpus_roots(texts)` answers it in **one call** over the exact
default `RootDensityAnalyzer` engine: per-document verdicts with zero
drift, plus the corpus aggregates the single-text surface never
computed as one report — the corpus-wide distinct-root vocabulary
(`corpus_unique_roots` over `total_examined` content tokens), the mean
`unique_roots` / `hapax_ratio` / `diversity_index` with their
population spreads over the documents with evidence, the `dominant_roots`
table ranked by corpus-wide occurrence, the aggregated
`label_distribution`, the richest / most-repetitive triage entry
points, the honest evidenced / unevidenced split and deterministic
recommendations.

## 2. Quick start

```python
from aranorm import corpus_roots

texts = [
    "يكتب الكاتب كتاباً ويقرأ القارئ قراءة",
    "العلم نور والعمل ثمرة النجاح.",
    "المدرسة نظيفة والحديقة واسعة",
]

report = corpus_roots(texts)             # one call over the whole collection
report.texts_count                       # 3
(report.evidenced, report.unevidenced)   # (3, 0)
report.documents[0].label                # 'root_rich'
report.corpus_unique_roots               # 11 — the corpus-wide derivation vocabulary
report.total_examined                    # 15 examined content tokens
report.mean_diversity                    # 0.9283 — mean over the documents WITH evidence
report.diversity_std                     # 0.1014 — population spread over the same docs
report.mean_unique_roots                 # 3.6667
report.unique_roots_std                  # 1.2472
report.mean_hapax_ratio                  # 0.9167
report.hapax_ratio_std                   # 0.1179
report.richest                           # 1 — highest diversity index (earlier-index ties)
report.most_repetitive                   # 0 — lowest diversity index (earlier-index ties)
report.dominant_roots[0]                 # {'root': 'كتب', 'occurrences': 2, 'documents': 1}
report.label_distribution                # {'root_rich': 3}
```

Every value above was executed on the real engine before being written
here.

## 3. Reading the report

- `documents` — one `RootDoc` per input document, **in input order**,
  each carrying the exact `roots(t)` fields: `root_count` (examined
  content tokens), `unique_roots`, `hapax_ratio`, `top_root`
  (`{"root": ..., "frequency": ...}` or `None`), `diversity_index`,
  `label`, plus a `headline()` helper (the top root for CLI listings)
  and `to_dict()`.
- `evidenced` / `unevidenced` — the honest split (see section 5).
- `total_examined` — sum of `root_count` over the documents with
  evidence.
- `corpus_unique_roots` — the number of **distinct roots** extracted
  across the documents with evidence: the corpus-wide derivation
  vocabulary. Note it counts roots, not occurrences.
- `mean_unique_roots` / `unique_roots_std`,
  `mean_hapax_ratio` / `hapax_ratio_std`,
  `mean_diversity` / `diversity_std` — means and **population**
  standard deviations over the documents **with evidence**; the
  unevidenced are excluded (their zeros are the engine's zero-content
  defaults, not measurements). An all-unevidenced corpus yields `0.0`.
- `dominant_roots` — the distinct roots aggregated across the corpus,
  each entry `{"root": ..., "occurrences": ..., "documents": ...}`
  where `occurrences` is the corpus-wide extraction count and
  `documents` is how many evidenced documents carry the root; ranked
  occurrence-descending with lexicographic ties, capped at
  `ROOT_REPORT_LIMIT == 10` (the full vocabulary size lives in
  `corpus_unique_roots`).
- `label_distribution` — the aggregated `label` counts in canonical
  richness order (`root_rich` / `moderate` / `sparse`), always summing
  to `evidenced`; labels absent from the corpus are omitted.
- `richest` / `most_repetitive` — the indices of the highest /
  lowest `diversity_index` documents among the evidenced; ties resolve
  to the **earlier index**; `None` when no document carries evidence.
- `recommendations` — deterministic, actionable next steps.
- `summary()` — a one-line verdict; `to_dict()` / `to_json()` for
  serialization.

## 4. Zero drift with the root surface

The corpus engine runs the **exact default** `RootDensityAnalyzer` —
the same analyzer behind the public `roots()` — and every carried
per-document field is field-identical to `roots(t).to_dict()`:

```python
from aranorm import corpus_roots, roots

text = "يكتب الكاتب كتاباً ويقرأ القارئ قراءة"
assert roots(text).to_dict()["top_root"] == {"root": "كتب", "frequency": 2}
doc = corpus_roots([text]).documents[0].to_dict()
assert doc["root_count"] == 6 and doc["unique_roots"] == 4
assert doc["hapax_ratio"] == 0.75 and doc["label"] == "root_rich"
```

The `dominant_roots` table replays the **engine's own token pipeline**
(the same word regex, skip list, length/Arabic-letter guards, prefix
and article stripping and the deterministic `extract_root`) through
the engine's private helpers, so the corpus table and the per-document
verdicts can never disagree.

## 5. Diversity semantics, ties and the unevidenced honesty rule

**The evidence gate is engine-native.** The analyzer returns its
zero-content default when fewer than `ROOT_MIN_WORDS == 3` content
tokens are examined (`ROOT_MIN_WORDS` is bound to
`RootDensityAnalyzer().minimum_words`, so the gate tracks the engine).
A document below the gate — empty, whitespace-only, stop-words-only,
digit-only (`"123 456"`) or Latin-only (`"hello world"`) — is covered
by `unevidenced`: its zeros are the engine's zero-content defaults,
**never a measurement**.

**Diversity index.** The engine blends the unique-root coverage
(`unique_roots / extractable_words`) with the hapax breadth
(`0.7 * coverage + 0.3 * hapax_ratio`) in `[0, 1]`; `root_rich` at
`>= 0.6`, `sparse` below the `root_sparse_threshold == 0.3` (bound as
`REPETITIVE_DIVERSITY_THRESHOLD`), `moderate` between.

**Tie rule.** The triage scan walks documents in input order and only
replaces the running best on a strictly better value — so equal
diversity keeps the **earlier index** for both `richest` and
`most_repetitive`.

**Recommendations** (all deterministic):

- no evidenced documents → verify with `roots()` individually;
- some unevidenced documents → review them individually with `roots()`;
- the richest evidenced document is always named (multi-document
  corpora) — the corpus' literary breadth entry point;
- a most-repetitive document **below** `REPETITIVE_DIVERSITY_THRESHOLD`
  (0.3) routes to a boilerplate inspection of its repeated derivational
  family;
- a root driving **2+ occurrences** corpus-wide routes to a
  derivational-family inspection ("intended or a phrasing habit?");
- a root-rich corpus (`mean_diversity >= 0.6`) gets a
  publication-grade go-ahead.

## 6. corpus_roots() vs roots() vs corpus_keywords() vs cluster()

| Surface | Question | Scope |
| --- | --- | --- |
| `roots(text)` | one document's derivation density | single text |
| `corpus_roots(texts)` | which documents are root-rich, corpus-wide derivation vocabulary, templated-document routing | collection |
| `corpus_keywords(texts)` | which **words** dominate (surface terms) | collection |
| `cluster(texts)` | which documents group by shared vocabulary | collection |

`corpus_roots()` measures the **derivational texture** (roots, not
surface words): two documents may share no frequent keyword yet both
lean on the same root family — that is exactly what the
`dominant_roots` table surfaces.

## 7. Validation and empty input

```python
from aranorm import corpus_roots
from aranorm.exceptions import InvalidTextError

corpus_roots("العلم نور")        # InvalidTextError — a bare str is rejected (pass [text])
corpus_roots(["نص", 42])         # InvalidTextError: document at index 1 is int, expected str
corpus_roots([])                 # valid: empty report, summary() == "Empty corpus."
corpus_roots(t for t in texts)   # generators/file lines are fine
```

The validation contract matches `batch()`, `dedupe()`, `search()`,
`cluster()`, `corpus_topics()`, `timeline()`, `corpus_sentiment()`,
`corpus_emotions()`, `corpus_entities()`, `corpus_readability()`,
`corpus_dialects()`, `corpus_style()`, `corpus_keywords()`,
`corpus_complexity()`, `corpus_quality()`, `corpus_summarize()`,
`corpus_spelling()`, `corpus_fillers()`, `corpus_loanwords()` and
`corpus_idioms()`.

## 8. JSON serialization

`to_dict()` returns a plain JSON-serializable dictionary; `to_json()`
serializes with `ensure_ascii=False, indent=2` (Arabic stays
readable). The same corpus produces **byte-identical** JSON in every
process (verified across three `PYTHONHASHSEED` values) — documents
keep input order and every ranking carries an explicit tie rule.

```python
from aranorm import corpus_roots

texts = [
    "يكتب الكاتب كتاباً ويقرأ القارئ قراءة",
    "العلم نور والعمل ثمرة النجاح.",
    "المدرسة نظيفة والحديقة واسعة",
]
payload = corpus_roots(texts).to_dict()
payload["texts_count"]          # 3
payload["evidenced"]            # 3
payload["corpus_unique_roots"]  # 11
payload["documents"][0]         # {'index': 0, 'root_count': 6, 'unique_roots': 4,
                                #  'hapax_ratio': 0.75, 'top_root': {'root': 'كتب', 'frequency': 2},
                                #  'diversity_index': 0.785, 'label': 'root_rich'}
payload["dominant_roots"][:3]   # [{'root': 'كتب', 'occurrences': 2, 'documents': 1},
                                #  {'root': 'ابا', 'occurrences': 1, 'documents': 1},
                                #  {'root': 'اسع', 'occurrences': 1, 'documents': 1}]
```

## 9. CLI session

```console
$ cat texts.txt
يكتب الكاتب كتاباً ويقرأ القارئ قراءة
العلم نور والعمل ثمرة النجاح.
المدرسة نظيفة والحديقة واسعة

$ aranorm rootsreport -f texts.txt
Documents        : 3
Derivation texture: 11 distinct root(s) over 15 examined token(s) — mean diversity 0.9283
Mean per document : unique roots 3.6667 (spread 1.2472) / hapax 0.9167 (spread 0.1179)
Triage entry      : richest #1 / most repetitive #0
Dominant roots    : كتب x2, ابا x1, اسع x1, ثمر x1, جاح x1, درس x1, علم x1, عمل x1
Labels            : root_rich=3
Evidenced         : 3 + 0 without root-derivation evidence
Documents        :
  #0 — 4 unique root(s) over 6 examined token(s), diversity 0.7850, root_rich: كتب
  #1 — 5 unique root(s) over 5 examined token(s), diversity 1.0000, root_rich: علم
  #2 — 2 unique root(s) over 4 examined token(s), diversity 1.0000, root_rich: درس
Recommendations  :
  - Document at index 1 is the most root-rich (diversity 1.00) — the corpus' literary breadth lives there; its top root is the entry point.
  - Root "كتب" drives 2 occurrence(s) across 1 document(s) — inspect whether the derivational family is intended or a phrasing habit.
  - The corpus leans root-rich (mean diversity 0.9283) — treat the derivation texture as publication-grade; keep the per-document verdicts for audit.
Summary          : Roots: 3 text(s) — 3 with root-derivation evidence + 0 without; 11 distinct roots; mean diversity 0.9283; richest at index 1.

$ aranorm rootsreport -f texts.txt --json   # full RootCorpusReport.to_dict() payload + "texts" echo
```

The CLI routes through the `corpus_roots()` one-call surface — zero
drift; blank input lines are skipped.

## 10. Recipes

**Literary-vs-templated triage across a newsroom intake** — run
`corpus_roots()` first: the `richest` index is where the literary
breadth lives; any document below the 0.3 diversity gate is flagged
for a boilerplate inspection before publication.

**Derivational-family audit** — `dominant_roots[0]` with
`occurrences >= 2` names the root family that drives the corpus; pull
its derivations (كتب → كتاب/كاتب/مكتبة/كتابة) and decide whether the
repetition is intended emphasis or a phrasing habit.

**Pre-publication gate** — combine with the corpus toolkit:
`corpus_roots()` for texture, `corpus_quality()` for cleanliness,
`corpus_spelling()` for orthography — a corpus that is root-rich,
clean and spelling-clean is publication-ready end to end.

**Cross-check with keywords** — `corpus_keywords()` names the surface
terms; `corpus_roots()` names the derivational families behind them;
reading both answers "is the corpus lexically diverse, or diverse only
on the surface?"

## 11. Notes for AI agents

- One call: `corpus_roots(texts)` where `texts` is any iterable of
  `str` (list, generator, file lines). A bare `str` raises
  `InvalidTextError` — pass `[text]`.
- Zero drift with `roots()`: every carried per-document field is
  field-identical to `roots(t).to_dict()`.
- Empty corpus is valid: `texts_count == 0`, `richest is None`,
  `summary() == "Empty corpus."`.
- `unevidenced` documents are **without root-derivation evidence** —
  empty/whitespace-only/stop-words-only/digit-only/Latin-only below
  the engine's 3-word gate — never a measurement.
- `mean_*` aggregates are computed over the documents **with
  evidence**; population spreads; rounded to 4 decimals.
- `dominant_roots` is capped at 10 entries; the true vocabulary size
  is `corpus_unique_roots`.
- Triage tie rule: earlier input index wins.
- Deterministic: byte-identical JSON per corpus in every process; no
  models, no network, no randomness.
- CLI: `aranorm rootsreport -f FILE [--json]` — same surface, zero
  drift.
- Machine-readable capability manifest: `aranorm capabilities --json`
  carries a dedicated `corpus_roots` section (engines, defaults,
  method, per-document fields, aggregates).

## 12. FAQ

**Q: How is this different from `roots()`?**
`roots(text)` profiles one document. `corpus_roots(texts)` runs the
same engine over the whole collection and adds what a single report
cannot carry: the corpus-wide distinct-root vocabulary, the
mean/spread family, the dominant roots by corpus-wide occurrence, the
aggregated label distribution, the richest/most-repetitive triage and
deterministic recommendations.

**Q: Why is my short document "unevidenced"?**
The engine's gate is `ROOT_MIN_WORDS == 3` examined content tokens —
the same gate the single-text surface applies before it will report a
verdict. Below it the engine emits its zero-content default, and the
corpus report honestly files that as *without root-derivation
evidence* instead of presenting a default as a measurement.

**Q: Why does `dominant_roots` stop at 10 entries?**
`ROOT_REPORT_LIMIT == 10` keeps CLI/JSON output focused on the ranked
leaders; the full vocabulary size is `corpus_unique_roots` (it counts
roots, not occurrences).

**Q: Two documents have the same diversity — who wins the triage?**
The earlier input index (the scan only replaces on a strictly better
value).

**Q: Does it need models or network access?**
No — rule-based and fully deterministic, like every AraNorm analyzer.
