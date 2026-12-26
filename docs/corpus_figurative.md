# One-call corpus figurative language — `corpus_figurative()`

**Since 1.68.0** · zero dependencies · deterministic · zero drift with `figurate()` / `analyze_figurative()`

## Contents

- [1. Why a corpus figurative surface](#1-why-a-corpus-figurative-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the figurative surface](#4-zero-drift-with-the-figurative-surface)
- [5. Richness labels, ties and the unevidenced honesty rule](#5-richness-labels-ties-and-the-unevidenced-honesty-rule)
- [6. corpus_figurative() vs figurate() vs corpus_idioms() vs corpus_style()](#6-corpus_figurative-vs-figurate-vs-corpus_idioms-vs-corpus_style)
- [7. Validation and empty input](#7-validation-and-empty-input)
- [8. JSON serialization](#8-json-serialization)
- [9. CLI session](#9-cli-session)
- [10. Recipes](#10-recipes)
- [11. Notes for AI agents](#11-notes-for-ai-agents)
- [12. FAQ](#12-faq)

## 1. Why a corpus figurative surface

The rhetoric toolkit has always answered the single-document question
— `figurate(text)` returns the deterministic rhetorical-figure report
of **one** Arabic document (the figure index, the plain / moderate /
rich label, and the offset-true simile / tibaq / taraduf / takrir
occurrences). But every literary desk, style-audit pipeline and
content-grading gate asks the **collection** question, and until now
you had to hand-roll it:

> *which documents lean on rhetorical figures (simile, antithesis,
> synonymy, refrain), how much figurative texture the corpus carries
> overall, and which documents read plain and literal?*

`corpus_figurative(texts)` answers it in **one call** over the exact
default `FigurateAnalyzer` engine: per-document verdicts with zero
drift, plus the corpus aggregates the single-text surface never
computed as one report — the corpus-wide `total_figures` over
`docs_with_figures`, the mean `figure_index` with its population
spread over the documents with evidence, the aggregated
`figure_distribution` (tashbih / tibaq / taraduf / takrir), the
aggregated `label_distribution` in the canonical richness order
(plain / moderate / rich), the most-figurative / most-literal triage
entry points, the honest evidenced / unevidenced split and
deterministic recommendations.

## 2. Quick start

```python
from aranorm import corpus_figurative

texts = [
    "كالسهم ينطلق الصبر عناد البعوض والعلم نور والجهل ظلام",
    "العلم نور والعمل ثمرة النجاح.",
    "البيت منزل واسع وطريق السبل قريب قرب الحديقة.",
    "الكريم كريم كريم، نعم الكريم كريم في كل حال",
]

report = corpus_figurative(texts)        # one call over the whole collection
report.texts_count                       # 4
(report.evidenced, report.unevidenced)   # (4, 0)
report.total_figures                     # 4 figures across the corpus
report.docs_with_figures                 # 3 documents carry them
report.mean_figure_index                 # 0.1575 — mean over the documents WITH evidence
report.figure_index_std                  # 0.1121 — population spread over the same docs
report.figure_distribution               # {'simile': 1, 'takrir': 1, 'taraduf': 1, 'tibaq': 1}
report.label_distribution                # {'plain': 1, 'moderate': 3} — canonical richness order
report.most_figurative                   # 0 — highest figure index (earlier-index ties)
report.most_literal                      # 1 — lowest figure index (earlier-index ties)
report.documents[0].figure_index         # 0.315
report.documents[0].label                # 'moderate'
report.documents[0].figures              # ['tashbih', 'tibaq']
report.documents[0].occurrences[0].figure    # 'tashbih'
report.documents[0].occurrences[0].start     # 0
report.documents[0].occurrences[0].end       # 30
```

Every value above was executed on the real engine before being written
here.

## 3. Reading the report

- `documents` — one `FigurativeDoc` per input document, **in input
  order**, each carrying the exact `figurate(t)` measurement fields:
  `figure_index`, `label`, `figures` (first-occurrence figure-type
  order), `occurrences` (offset-true `FigureOccurrence` records —
  `figure`, `words`, `start`, `end`), `simile_count`, `tibaq_count`,
  `taraduf_count`, `takrir_count`, `takrir_words` and `word_count`,
  plus a `headline()` helper (the first detected figure type for CLI
  listings), `figure_count()` (the four per-figure counts summed) and
  `to_dict()`. The engine's `traces` echo stays out — it repeats the
  detector's own weight configuration, always visible in the
  single-text surface.
- `evidenced` / `unevidenced` — the honest split (see section 5).
- `total_figures` — sum of the per-document figure counts (simile +
  tibaq + taraduf + takrir) over the documents with evidence.
- `docs_with_figures` — evidenced documents carrying at least one
  figure.
- `mean_figure_index` / `figure_index_std` — mean and **population**
  standard deviation over the documents **with evidence**; the
  unevidenced are excluded (their zeros are the engine's blank-input
  defaults, not measurements). An all-unevidenced corpus yields `0.0`.
- `figure_distribution` — the aggregated per-figure-type counts
  (`simile` / `tibaq` / `taraduf` / `takrir`) ranked count-descending
  with lexicographic ties; empty when no document carries a figure.
- `label_distribution` — the aggregated `plain` / `moderate` / `rich`
  label counts **in the canonical richness order**, always summing to
  `evidenced`; labels absent from the corpus are omitted.
- `most_figurative` / `most_literal` — the indices of the highest /
  lowest `figure_index` documents among the evidenced; ties resolve to
  the **earlier index**; `None` when no document carries evidence.
- `recommendations` — deterministic, actionable next steps.
- `summary()` — a one-line verdict; `to_dict()` / `to_json()` for
  serialization.

## 4. Zero drift with the figurative surface

The corpus engine runs the **exact default** `FigurateAnalyzer` — the
same analyzer behind the public `figurate()` — and every carried
per-document field is field-identical to `figurate(t)`:

```python
from aranorm import corpus_figurative, figurate

text = "كالسهم ينطلق الصبر عناد البعوض والعلم نور والجهل ظلام"
single = figurate(text).to_dict()
doc = corpus_figurative([text]).documents[0].to_dict()
assert doc["figure_index"] == single["figure_index"] == 0.315
assert doc["label"] == single["label"] == "moderate"
assert doc["figures"] == single["figures"] == ["tashbih", "tibaq"]
assert doc["simile_count"] == single["simile_count"] == 1
assert doc["tibaq_count"] == single["tibaq_count"] == 1
assert [o.to_dict() for o in doc["occurrences"]] == [o.to_dict() for o in single["occurrences"]]
```

The occurrences stay source-true: `text[occ.start:occ.end]` lies
inside the figure's word span for every carried occurrence.

## 5. Richness labels, ties and the unevidenced honesty rule

**The evidence gate is engine-native.** The detector returns its zero
default for blank documents — empty or whitespace-only (`""`,
`"   "`). A blank document is covered by `unevidenced`: its zeros are
the engine's blank-input defaults, **never a measurement**. Every
non-blank document IS measured — a zero `figure_index` is a real zero
reading (a plain, literal document).

**Figure types.** The engine detects four rule-based figure families:
`tashbih` (simile — `كالسهم` patterns), `tibaq` (antithesis — opposed
word pairs like `نور`/`ظلام` in one sentence), `taraduf` (synonymy —
curated synonym pairs like `بيت`/`منزل` in one sentence) and `takrir`
(refrain — a content word repeated 3+ times). The aggregate
`figure_distribution` carries the English type tokens the engine
itself emits.

**Richness labels.** The engine labels each document `plain` /
`moderate` / `rich` from the weighted figure index (`rich` at >= 0.35,
`moderate` at >= 0.13); the corpus `label_distribution` reports the
counts in the canonical order plain → moderate → rich.

**Tie rule.** The triage scan walks documents in input order and only
replaces the running best on a strictly better value — so equal
indices keep the **earlier index** for both `most_figurative` and
`most_literal`.

**Recommendations** (all deterministic):

- no evidenced documents → verify with `figurate()` individually;
- some unevidenced documents → review them individually with
  `figurate()`;
- a document carrying **3+ figures** (`HEAVY_FIGURE_DOC_THRESHOLD`)
  routes to a style review — dense figurative language signals a
  literary or elevated register;
- the corpus' dominant figure type is named — route the style audit
  there first;
- a **figure-free corpus** gets a confirmation note ("a plain, literal
  register confirmed; keep `figurate()` in the pipeline for future
  intakes");
- `rich`-labeled documents get a literary-breadth entry point (the
  review starts at `most_figurative`).

## 6. corpus_figurative() vs figurate() vs corpus_idioms() vs corpus_style()

| Surface | Question | Scope |
| --- | --- | --- |
| `figurate(text)` | one document's figures with offsets | single text |
| `corpus_figurative(texts)` | which documents are figure-heavy, figure-type mix, richness distribution | collection |
| `corpus_idioms(texts)` | which documents lean on fixed expressions | collection |
| `corpus_style(texts)` | which documents read formal/informal | collection |

Idioms are *not* rhetorical figures: `corpus_idioms()` audits fixed
expressions (إن شاء الله / على أي حال) — the detector's spans are
exactly what a spelling pass must skip — while `corpus_figurative()`
audits the rhetorical texture (simile, antithesis, synonymy, refrain).
A literary corpus audit reads both: idiom load for register, figure
load for elevation.

## 7. Validation and empty input

```python
from aranorm import corpus_figurative
from aranorm.exceptions import InvalidTextError

corpus_figurative("العلم نور")   # InvalidTextError — a bare str is rejected (pass [text])
corpus_figurative(["نص", 42])    # InvalidTextError: document at index 1 is int, expected str
corpus_figurative([])            # valid: empty report, summary() == "Empty corpus."
corpus_figurative(t for t in texts)   # generators/file lines are fine
```

The validation contract matches `batch()`, `dedupe()`, `search()`,
`cluster()`, `corpus_topics()`, `timeline()`, `corpus_sentiment()`,
`corpus_emotions()`, `corpus_entities()`, `corpus_readability()`,
`corpus_dialects()`, `corpus_style()`, `corpus_keywords()`,
`corpus_complexity()`, `corpus_quality()`, `corpus_summarize()`,
`corpus_spelling()`, `corpus_fillers()`, `corpus_loanwords()`,
`corpus_roots()`, `corpus_idioms()` and `corpus_dates()`.

## 8. JSON serialization

`to_dict()` returns a plain JSON-serializable dictionary; `to_json()`
serializes with `ensure_ascii=False, indent=2` (Arabic stays
readable). The same corpus produces **byte-identical** JSON in every
process (verified across three `PYTHONHASHSEED` values) — documents
keep input order and every ranking carries an explicit tie rule.

```python
from aranorm import corpus_figurative

texts = [
    "كالسهم ينطلق الصبر عناد البعوض والعلم نور والجهل ظلام",
    "العلم نور والعمل ثمرة النجاح.",
]
payload = corpus_figurative(texts).to_dict()
payload["texts_count"]            # 2
payload["evidenced"]              # 2
payload["total_figures"]          # 2
payload["figure_distribution"]    # {'simile': 1, 'tibaq': 1}
payload["label_distribution"]     # {'plain': 1, 'moderate': 1}
payload["documents"][0]           # {'index': 0, 'figure_index': 0.315, 'label': 'moderate',
                                  #  'figures': ['tashbih', 'tibaq'], 'occurrences': [...],
                                  #  'simile_count': 1, 'tibaq_count': 1, 'taraduf_count': 0,
                                  #  'takrir_count': 0, 'takrir_words': [], 'word_count': 9}
```

## 9. CLI session

```console
$ cat texts.txt
كالسهم ينطلق الصبر عناد البعوض والعلم نور والجهل ظلام
العلم نور والعمل ثمرة النجاح.
البيت منزل واسع وطريق السبل قريب قرب الحديقة.
الكريم كريم كريم، نعم الكريم كريم في كل حال

$ aranorm figuratereport -f texts.txt
Documents        : 4
Figure load      : 4 figure(s) over 3 document(s) — mean index 0.1575 (spread 0.1121)
Triage entry     : most figurative #0 / most literal #1
Figure types     : simile=1, takrir=1, taraduf=1, tibaq=1
Labels           : plain=1, moderate=3
Evidenced        : 4 + 0 without figure evidence
Documents        :
  #0 — index 0.3150 (moderate), figures: tashbih, tibaq: tashbih
  #1 — index 0.0000 (plain), figures: -: -
  #2 — index 0.1400 (moderate), figures: taraduf: taraduf
  #3 — index 0.1750 (moderate), figures: takrir: takrir
Recommendations  :
  - The corpus leans on simile (1 occurrence(s)) — route the style audit there first.
Summary          : Figurative: 4 text(s) — 4 with figure evidence + 0 without; 4 figure(s) over 3 document(s); mean figure index 0.1575; most figurative at index 0.

$ aranorm figuratereport -f texts.txt --json   # full FigurativeCorpusReport.to_dict() payload + "texts" echo
```

The CLI routes through the `corpus_figurative()` one-call surface —
zero drift; blank input lines are skipped.

## 10. Recipes

**Literary-vs-literal triage across an intake** — run
`corpus_figurative()` first: `most_figurative` is where the elevated
register lives; the `label_distribution` tells you at a glance whether
the collection is a poetry corpus (`rich`-heavy) or a news feed
(`plain`-heavy).

**Style-audit routing** — `figure_distribution` names the dominant
figure family; a `takrir`-heavy corpus is repetition-driven (read it
with `corpus_fillers()` — defective repetition overlaps), a
`tashbih`-heavy corpus is simile-driven (read it with
`corpus_idioms()` for the fixed-expression layer).

**Content-grading gate** — combine with the corpus toolkit:
`corpus_figurative()` for elevation, `corpus_style()` for register,
`corpus_quality()` for cleanliness — a corpus that grades rich,
formal and clean is publication-ready end to end.

**Register consistency check** — a corpus whose
`label_distribution` is all-`plain` while `corpus_idioms()` reports
heavy fixed-expression load is formulaic, not literary: the two
surfaces together separate boilerplate from genuine rhetorical craft.

## 11. Notes for AI agents

- One call: `corpus_figurative(texts)` where `texts` is any iterable
  of `str` (list, generator, file lines). A bare `str` raises
  `InvalidTextError` — pass `[text]`.
- Zero drift with `figurate()`: every carried per-document field is
  field-identical to `figurate(t)`; only the `traces` configuration
  echo stays out (position-addressed report doctrine).
- Empty corpus is valid: `texts_count == 0`, `most_figurative is
  None`, `summary() == "Empty corpus."`.
- `unevidenced` documents are **without figurative evidence** —
  empty/whitespace-only — never a measurement; a zero `figure_index`
  on a non-blank document is a real zero reading.
- `mean_*` aggregates are computed over the documents **with
  evidence**; population spreads; rounded to 4 decimals.
- `figure_distribution` ranks count-descending with lexicographic
  ties; `label_distribution` preserves the canonical plain → moderate
  → rich order.
- Triage tie rule: earlier input index wins.
- Deterministic: byte-identical JSON per corpus in every process; no
  models, no network, no randomness.
- CLI: `aranorm figuratereport -f FILE [--json]` — same surface, zero
  drift.
- Machine-readable capability manifest: `aranorm capabilities --json`
  carries a dedicated `corpus_figurative` section (engines, defaults,
  method, per-document fields, aggregates).

## 12. FAQ

**Q: How is this different from `figurate()`?**
`figurate(text)` profiles one document. `corpus_figurative(texts)`
runs the same engine over the whole collection and adds what a single
report cannot carry: the corpus-wide figure load, the figure-type mix,
the richness distribution, the most-figurative/most-literal triage and
deterministic recommendations.

**Q: Why is my empty document "unevidenced" but my plain article
"evidenced with index 0.0"?**
The detector returns its zero default for blank documents (empty or
whitespace-only) — the corpus report honestly files them as *without
figurative evidence* instead of presenting the blank-input default as
a measurement. A non-blank document IS measured: a zero figure index
is a real zero reading (a plain, literal document).

**Q: What happened to the `traces` field?**
It is the detector's own weight configuration echo, deliberately
dropped from the corpus report (the report is position-addressed, not
text-addressed). The weights remain visible in the single-text surface
`figurate(t).to_dict()["traces"]`.

**Q: Does a high `figure_index` mean better writing?**
No — it means denser rhetorical figures, i.e. a more literary or
elevated register. A news feed *should* read plain; a poetry anthology
*should* read rich. The surface triages; the editorial desk decides.

**Q: Two documents have the same figure index — who wins the triage?**
The earlier input index (the scan only replaces on a strictly better
value).

**Q: Does it need models or network access?**
No — rule-based and fully deterministic, like every AraNorm analyzer.
