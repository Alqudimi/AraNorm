# One-call corpus attached pronouns — `corpus_pronouns()`

**Since 1.70.0** · zero dependencies · deterministic · zero drift with `pronouns()` / `analyze_pronouns()`

## Contents

- [1. Why a corpus attached-pronoun surface](#1-why-a-corpus-attached-pronoun-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the pronouns surface](#4-zero-drift-with-the-pronouns-surface)
- [5. Roles, forms and the unevidenced honesty rule](#5-roles-forms-and-the-unevidenced-honesty-rule)
- [6. The engine label family](#6-the-engine-label-family)
- [7. corpus_pronouns() vs pronouns() vs corpus_numbers() vs corpus_style()](#7-corpus_pronouns-vs-pronouns-vs-corpus_numbers-vs-corpus_style)
- [8. Validation and empty input](#8-validation-and-empty-input)
- [9. JSON serialization](#9-json-serialization)
- [10. CLI session](#10-cli-session)
- [11. Recipes](#11-recipes)
- [12. Notes for AI agents](#12-notes-for-ai-agents)
- [13. FAQ](#13-faq)

## 1. Why a corpus attached-pronoun surface

The signals toolkit has always answered the single-document question —
`pronouns(text)` returns the deterministic attached-pronoun report of
**one** Arabic document (the offset-true clitic mentions, the per-word
decompositions, the role statistics and the density label). But every
editor, style desk and narrative analyst asks the **collection**
question, and until now you had to hand-roll it:

> *which documents carry attached-pronoun texture (and how much), which
> documents read pronoun-free, which grammatical roles and which
> attached forms dominate the corpus voice, and where should a voice /
> audience review start?*

`corpus_pronouns(texts)` answers it in **one call** over the exact
clitic engine behind `pronouns()`: per-document verdicts with zero
drift, plus the corpus aggregates the single-text surface never
computed as one report — the corpus-wide `total_pronouns` over
`docs_with_pronouns`, the mean `pronoun_ratio` with its population
spread over the documents with evidence, the length-weighted
`corpus_pronoun_density` over `total_words`, the aggregated
`role_distribution`, the `dominant_pronouns` table of distinct
attached forms ranked by corpus-wide occurrence, the most-pronoun-rich
/ least-pronoun-rich triage entry points, the count of pronoun-rich
documents on the engine's own label, the honest evidenced /
unevidenced split and deterministic recommendations.

## 2. Quick start

```python
from aranorm import corpus_pronouns

texts = [
    "كتب الطالب مقالته وذكر كتابهم.",
    "العلم نور والعمل ثمرة النجاح.",
    "قالت المعلمة لطلابها إن عملهم ممتاز.",
]

report = corpus_pronouns(texts)              # one call over the whole collection
report.texts_count                           # 3
(report.evidenced, report.unevidenced)       # (3, 0)
report.total_pronouns                        # 4 attached pronouns across the corpus
report.docs_with_pronouns                    # 2 documents carry them
report.mean_pronoun_ratio                    # 0.2444 — mean over the documents WITH evidence
report.pronoun_ratio_std                     # 0.175 — population spread over the same docs
report.total_words                           # 16 — Arabic words over the evidenced documents
report.corpus_pronoun_density                # 0.25 — 4 pronouns / 16 words
report.role_distribution                     # {'ضمير الغائبين الجمع المتصل': 2, 'ضمير الغائب المفرد المتصل': 1, 'ضمير الغائبة المفردة المتصل': 1}
report.dominant_pronouns                     # [{'pronoun': 'هم', 'occurrences': 2}, {'pronoun': 'ه', 'occurrences': 1}, {'pronoun': 'ها', 'occurrences': 1}]
report.most_pronoun_rich                     # 0 — highest pronoun count (earlier-index ties)
report.least_pronoun_rich                    # 1 — lowest pronoun count (earlier-index ties)
report.pronoun_rich_docs                     # 2 — documents reading pronoun-rich on the engine label
report.documents[0].pronoun_count            # 2
report.documents[0].headline()               # 'مقالته'
report.documents[1].carries_pronouns()       # False — the proverb IS measured, a real zero
```

Every value above was executed on the real engine before being written
here.

## 3. Reading the report

- `documents` — one `PronounDoc` per input document, **in input
  order**, each carrying the exact `pronouns(t)` measurement surface:
  `mentions` (the offset-true attached-pronoun mentions — `text`,
  `pronoun`, `role`, `stem`, `prefixes`, `suffixes`, `start`, `end`),
  `pronoun_count`, `token_count`, `pronoun_ratio`, the engine's own
  density `label` and the per-role `by_role` counts, plus a
  `headline()` helper (the first mention's word form for CLI
  listings), `carries_pronouns()` (True when the document carries at
  least one attached pronoun), `pronoun_rich()` (True when the engine
  label reads `"pronoun-rich"`) and `to_dict()`. The full per-token
  decomposition table stays available on the single-text surface
  (`pronouns(t).tokens`).
- `evidenced` / `unevidenced` — the honest split (see section 5).
- `total_pronouns` — sum of `pronoun_count` over the documents with
  evidence.
- `docs_with_pronouns` — evidenced documents carrying at least one
  attached pronoun.
- `mean_pronoun_ratio` / `pronoun_ratio_std` — mean and **population**
  standard deviation of the per-document `pronoun_ratio` over the
  documents **with evidence**; the unevidenced are excluded (their
  zeros are the engine's blank-input defaults, not measurements). An
  all-unevidenced corpus yields `0.0`.
- `total_words` — sum of `token_count` over the documents with
  evidence.
- `corpus_pronoun_density` — `total_pronouns / total_words`; the
  length-weighted counterpart of the per-document `pronoun_ratio`.
- `role_distribution` — the aggregated per-role counts (the engine's
  grammatical role vocabulary, e.g. `ضمير الغائبين الجمع المتصل`) over
  the documents with evidence, ranked count-descending with
  lexicographic ties; zero entries dropped; empty when no document
  carries an attached pronoun.
- `dominant_pronouns` — the distinct **attached forms** (the suffix
  strings the engine resolved: `ه`, `ها`, `هم`, `نا`, `ك`, ...) aggregated
  across the corpus, each entry `{"pronoun": ..., "occurrences": ...}`,
  ranked occurrence-descending with ties resolving to the
  lexicographically earlier form, capped at
  `PRONOUNS_REPORT_LIMIT == 10`.
- `most_pronoun_rich` / `least_pronoun_rich` — the indices of the
  highest / lowest `pronoun_count` documents among the evidenced; ties
  resolve to the **earlier index**; `None` when no document carries
  evidence.
- `pronoun_rich_docs` — the count of evidenced documents whose engine
  density label reads `"pronoun-rich"` (`ratio >= 0.15`).
- `recommendations` — deterministic, actionable next steps (each rule
  fires in a fixed order, so the list is stable across runs).

## 4. Zero drift with the pronouns surface

The corpus engine runs the **exact** clitic engine behind the
`pronouns()` one-shot — no second implementation, no re-tuning. The
per-document verdicts agree field-for-field:

```python
from aranorm import corpus_pronouns, pronouns

texts = ["كتب الطالب مقالته وذكر كتابهم.", "قالت المعلمة لطلابها إن عملهم ممتاز."]
report = corpus_pronouns(texts)

doc = report.documents[0]
single = pronouns(texts[0])
doc.pronoun_count == single.pronoun_count            # True
doc.token_count == single.token_count                # True
doc.pronoun_ratio == single.pronoun_ratio            # True
doc.label == single.label                            # True — the engine's own density label
doc.by_role == single.by_role                        # True
for carried, engine_mention in zip(doc.mentions, single.attached_pronouns):
    carried.text == engine_mention.text              # True — same word form
    carried.pronoun == engine_mention.pronoun        # True — same attached form
    carried.start == engine_mention.start            # True — same offsets
    carried.end == engine_mention.end                # True
```

The one deliberate difference: `PronounTextResult` echoes its input
(`result.text`), so the corpus report carries the **measurement
fields** only — documents are identified by their `index` into the
input list you already hold.

## 5. Roles, forms and the unevidenced honesty rule

The evidence gate is **engine-native**: the clitic engine yields its
zero defaults on blank documents (empty or whitespace-only —
`pronoun_count == 0`, `token_count == 0`, `ratio == 0.0`,
`label == "sparse"`), so they are covered by `unevidenced`, while
every non-blank document IS measured — a `pronoun_count` of zero is a
real zero reading (a pronoun-free document), never a default:

```python
report = corpus_pronouns(["كتب الطالب مقالته.", "العلم نور.", "   "])
(report.evidenced, report.unevidenced)   # (2, 1)
report.documents[1].pronoun_count        # 0 — a real zero reading, measured
report.documents[2].label                # 'sparse' — the blank document's zero defaults
report.most_pronoun_rich                 # 0
```

Roles come from the engine's grammatical role vocabulary (the same
strings `pronouns(t).by_role` carries). `role_distribution` ranks them
count-descending with lexicographic ties — cross-process deterministic.
`dominant_pronouns` ranks the attached **forms** by corpus-wide
occurrence with the same tie rule, capped at 10 entries.

The triage endpoints follow the earlier-index tie rule: two documents
with identical counts resolve to the earlier one for both
`most_pronoun_rich` and `least_pronoun_rich`.

## 6. The engine label family

The engine labels every non-blank document on its own density
thresholds — the same labels `pronouns(t).label` carries:

| label | rule | reading |
| --- | --- | --- |
| `"pronoun-rich"` | `ratio >= 0.15` | clitic-heavy voice |
| `"moderate"` | `0.05 <= ratio < 0.15` | mixed voice |
| `"sparse"` | `ratio < 0.05` (or blank) | pronoun-free prose |

The corpus report surfaces this natively through
`pronoun_rich_docs` (the count of evidenced documents at
`"pronoun-rich"`) and each `PronounDoc.pronoun_rich()` helper, so a
voice/audience review can route directly to the clitic-heavy
documents without recomputing thresholds.

## 7. corpus_pronouns() vs pronouns() vs corpus_numbers() vs corpus_style()

| surface | scope | question it answers in one call |
| --- | --- | --- |
| `pronouns(text)` | one document | the offset-true attached-pronoun mentions, decompositions, role stats and label of **one** text |
| `corpus_pronouns(texts)` | a collection | which documents carry pronoun texture, which roles/forms dominate, where does a voice review start |
| `corpus_numbers(texts)` | a collection | which documents are data-backed, which numeral systems dominate |
| `corpus_style(texts)` | a collection | which documents read formal vs informal, which style markers dominate |

All four are rule-based, deterministic, and zero-drift with their
single-text engines.

## 8. Validation and empty input

```python
corpus_pronouns("نص واحد فقط")
# InvalidTextError: corpus_pronouns() expects an iterable of str documents, got a single str

corpus_pronouns(["نص صحيح", 42])
# InvalidTextError: document at index 1 is int, expected str

corpus_pronouns([])          # valid — empty report
corpus_pronouns([]).texts_count   # 0
corpus_pronouns([]).summary()     # 'Empty corpus.'
```

Identical to `batch()`, `dedupe()`, `search()`, `cluster()`,
`corpus_topics()`, `timeline()`, `corpus_sentiment()`,
`corpus_emotions()`, `corpus_entities()`, `corpus_readability()`,
`corpus_dialects()`, `corpus_style()`, `corpus_keywords()`,
`corpus_complexity()`, `corpus_quality()`, `corpus_summarize()`,
`corpus_spelling()`, `corpus_fillers()`, `corpus_loanwords()`,
`corpus_roots()`, `corpus_idioms()`, `corpus_dates()`,
`corpus_figurative()` and `corpus_numbers()`.

## 9. JSON serialization

```python
import json

texts = ["كتب الطالب مقالته وذكر كتابهم.", "العلم نور والعمل ثمرة النجاح.", "قالت المعلمة لطلابها إن عملهم ممتاز."]
payload = json.loads(corpus_pronouns(texts).to_json())
list(payload.keys())
# ['texts_count', 'documents', 'evidenced', 'unevidenced', 'total_pronouns',
#  'docs_with_pronouns', 'mean_pronoun_ratio', 'pronoun_ratio_std', 'total_words',
#  'corpus_pronoun_density', 'role_distribution', 'dominant_pronouns',
#  'most_pronoun_rich', 'least_pronoun_rich', 'pronoun_rich_docs', 'recommendations']
payload["total_pronouns"]          # 4
payload["corpus_pronoun_density"]  # 0.25
```

The same corpus produces **byte-identical JSON** in every process
(verified under three different `PYTHONHASHSEED` values in the test
suite) — safe for caching, diffing and golden-file tests.

## 10. CLI session

```console
$ aranorm pronounsreport -f corpus.txt
Documents        : 3
Pronoun load     : 4 attached pronoun(s) over 2 document(s) — mean ratio 0.2444 (spread 0.1750)
Corpus density   : 0.2500 over 16 word(s)
Triage entry     : most pronoun-rich #0 / least pronoun-rich #1
Dominant forms   : 'هم' (x2), 'ه' (x1), 'ها' (x1)
Roles            : ضمير الغائبين الجمع المتصل=2, ضمير الغائب المفرد المتصل=1, ضمير الغائبة المفردة المتصل=1
Pronoun-rich     : 2 document(s) at ratio >= 0.15
Evidenced        : 3 + 0 without pronoun evidence
Documents        :
  #0 — 2 attached pronoun(s), ratio 0.4000 (pronoun-rich): مقالته
  #1 — 0 attached pronoun(s), ratio 0.0000 (-): -
  #2 — 2 attached pronoun(s), ratio 0.3333 (pronoun-rich): لطلابها
Recommendations  :
  - The corpus leans on 'ضمير الغائبين الجمع المتصل' (2 occurrence(s)) — route the voice / point-of-view audit there first.
  - The attached form 'هم' occurs 2 time(s) across the corpus — if it is a recurring voice marker, decide an editorial policy before re-ingesting.
  - 2 document(s) read pronoun-rich (ratio >= 0.15) — check audience fit and readability before publication.
Summary          : Pronouns: 3 text(s) — 3 with pronoun evidence + 0 without; 4 attached pronoun(s) over 2 document(s); mean ratio 0.2444; most pronoun-rich at index 0.

$ aranorm pronounsreport -f corpus.txt --json | jq .total_pronouns
4
```

The `--json` payload carries the full report plus the echoed `texts`
(the file's non-blank lines, in order) — the same zero-drift contract
as the Python surface.

## 11. Recipes

**Voice-marker audit over a news collection** — find which articles
lean on third-person plural markers (`هم`) before republishing a wire
feed:

```python
report = corpus_pronouns(articles)
form = report.dominant_pronouns[0]["pronoun"]
if form == "هم":
    flagged = report.dominant_pronouns[0]["occurrences"]
```

**Audience-fit triage** — route the pronoun-rich documents to a
readability pass first:

```python
heavy = [d.index for d in report.documents if d.pronoun_rich()]
# e.g. [0, 2] — the mentions carry the offsets for the margin notes
```

**Training-split balance** — keep the pronoun-ratio spread under a
target before splitting a corpus into train/dev:

```python
report = corpus_pronouns(docs)
report.pronoun_ratio_std   # e.g. 0.175 — decide the split threshold from the spread
```

**First-person-plural detection** — a dominant `نا` form reads
advocacy/community voice; check the role distribution for
`ضمير المتكلمين الجمع المتصل` before quoting the corpus as neutral
reporting.

## 12. Notes for AI agents

- Import once: `from aranorm import corpus_pronouns` — it is a
  top-level public export (since 1.70.0), also importable from
  `aranorm.analysis` as `analyze_corpus_pronouns`.
- The engine behind it is `PronounsCorpusAnalyzer`
  (`aranorm.analysis.pronoun_corpus`) over
  `analyze_pronouns` — the same engine behind `pronouns()`.
- Zero drift is a **tested contract**: every carried field is asserted
  against `pronouns(t)` per document in the test suite.
- Deterministic: no models, no network, no randomness. Same corpus →
  byte-identical JSON. Safe in cached pipelines and golden tests.
- The CLI command is `aranorm pronounsreport -f FILE [--json]` (one
  document per line; blank lines are skipped).
- Capability manifest: `aranorm.capabilities()["corpus_pronouns"]`
  carries the machine-readable section (functions, engines, defaults,
  method, per_document, aggregates, determinism).
- For a single document use `pronouns(text)` — the corpus surface adds
  no per-token decomposition table by design; drop to the single-text
  surface when you need `tokens`.

## 13. FAQ

**Does `corpus_pronouns()` echo my texts?**
No — `PronounsCorpusReport` carries no echoed text; documents are
identified by `index` into the input list you already hold. The CLI's
`--json` payload does echo `texts` (the non-blank input lines) so the
report is self-contained.

**Why is `mean_pronoun_ratio` not what I get by dividing totals?**
The mean is over the documents **with evidence**; blank documents are
excluded (their zeros are blank-input defaults, not measurements). The
length-weighted counterpart is `corpus_pronoun_density` =
`total_pronouns / total_words`.

**Are `role_distribution` keys English?**
No — they are the engine's own grammatical role strings (Arabic), the
same strings `pronouns(t).by_role` carries. Rank order is
count-descending with lexicographic ties.

**What if two documents tie in pronoun count?**
Both triage endpoints resolve to the earlier index (deterministic).

**Does it count independent pronouns (هو / هي / أنا)?**
No — the surface counts **attached** pronouns (the clitic suffixes the
engine resolves), which is what `pronouns()` has always mined. Run
`pronouns()` per document when you also need the decomposition table.
