# One-call corpus rhythm — `corpus_rhythm()`

**Since 1.71.0** · zero dependencies · deterministic · zero drift with `rhythm()` / `analyze_rhythm()`

## Contents

- [1. Why a corpus rhythm surface](#1-why-a-corpus-rhythm-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the rhythm surface](#4-zero-drift-with-the-rhythm-surface)
- [5. Saj rhymes and the unevidenced honesty rule](#5-saj-rhymes-and-the-unevidenced-honesty-rule)
- [6. The engine label family](#6-the-engine-label-family)
- [7. corpus_rhythm() vs rhythm() vs corpus_style() vs corpus_pronouns()](#7-corpus_rhythm-vs-rhythm-vs-corpus_style-vs-corpus_pronouns)
- [8. Validation and empty input](#8-validation-and-empty-input)
- [9. JSON serialization](#9-json-serialization)
- [10. CLI session](#10-cli-session)
- [11. Recipes](#11-recipes)
- [12. Notes for AI agents](#12-notes-for-ai-agents)
- [13. FAQ](#13-faq)

## 1. Why a corpus rhythm surface

The rhetoric toolkit has always answered the single-document question —
`rhythm(text)` returns the deterministic cadence report of **one**
Arabic document (the saj pair detection over clause-final stems, the
parallel sentence-length balance, the content-word repetition density,
the poetic-line ratio, and the blended `rhythm_index` with its
`rhythmic` / `semi_rhythmic` / `flat` label). But every editor, style
desk and narrative analyst asks the **collection** question, and until
now you had to hand-roll it:

> *which documents carry rhythmic texture (and how strong), which
> documents read flat, which saj rhymes dominate the corpus voice, and
> where should a cadence / delivery review start?*

`corpus_rhythm(texts)` answers it in **one call** over the exact
rhythm engine behind `rhythm()`: per-document verdicts with zero
drift, plus the corpus aggregates the single-text surface never
computed as one report — the corpus-wide `total_saj_signals` over
`docs_with_saj`, the mean `rhythm_index` with its population spread
over the documents with evidence, the aggregated `label_distribution`
(the engine's own label vocabulary), the `dominant_saj_stems` table of
distinct rhymes ranked by corpus-wide occurrence, the most-rhythmic /
least-rhythmic triage entry points, the count of rhythmic documents on
the engine's own label, the honest evidenced / unevidenced split and
deterministic recommendations.

## 2. Quick start

```python
from aranorm import corpus_rhythm

texts = [
    "الفهم نفع، والعلم منفعه.",
    "طلبنا الفهم فنالنا الفهم، وسعينا العطاء فنلنا العطاء.",
    "العلم نور والعمل ثمرة النجاح.",
]

report = corpus_rhythm(texts)              # one call over the whole collection
report.texts_count                         # 3
(report.evidenced, report.unevidenced)     # (3, 0)
report.total_saj_signals                   # 1 saj pair across the corpus
report.docs_with_saj                       # 1 document carries it
report.mean_rhythm_index                   # 0.2 — mean over the documents WITH evidence
report.rhythm_index_std                    # 0.1633 — population spread over the same docs
report.label_distribution                  # {'flat': 1, 'rhythmic': 1, 'semi_rhythmic': 1}
report.dominant_saj_stems                  # [{'stem': 'نفع', 'occurrences': 1}]
report.most_rhythmic                       # 0 — highest rhythm index (earlier-index ties)
report.least_rhythmic                      # 2 — lowest rhythm index (earlier-index ties)
report.rhythmic_docs                       # 1 — documents reading rhythmic on the engine label
report.documents[0].rhythm_index           # 0.4
report.documents[0].saj_stems              # ['نفع']
report.documents[0].headline()             # 'نفع'
report.documents[1].label                  # 'semi_rhythmic' — measured on its own repetition
report.documents[2].carries_saj()          # False — the proverb IS measured, a real zero
```

Every value above was executed on the real engine before being written
here.

## 3. Reading the report

- `documents` — one `RhythmDoc` per input document, **in input
  order**, each carrying the exact `rhythm(t)` measurement surface:
  `rhythm_index`, `label`, `saj_signals`, the compact `saj_stems`
  evidence list (the engine's own `shared_stem` values in detection
  order), `parallel_balance`, `repetition_density`,
  `poetic_line_ratio`, `sentence_count`, `word_count`, plus a
  `headline()` helper (the first detected saj rhyme for CLI listings),
  `carries_saj()` (True when the document carries at least one saj
  pair), `is_rhythmic()` (True when the engine label reads
  `"rhythmic"`) and `to_dict()`. The full saj-pair table (the paired
  clause texts with their character offsets) stays available on the
  single-text surface (`rhythm(t).saj_pairs`).
- `evidenced` / `unevidenced` — the honest split (see section 5).
- `total_saj_signals` — sum of `saj_signals` over the documents with
  evidence.
- `docs_with_saj` — evidenced documents carrying at least one saj
  pair.
- `mean_rhythm_index` / `rhythm_index_std` — mean and **population**
  standard deviation of the per-document `rhythm_index` over the
  documents **with evidence**; the unevidenced are excluded (their
  zeros are the engine's blank-input defaults, not measurements). An
  all-unevidenced corpus yields `0.0`.
- `label_distribution` — the aggregated per-label counts (the engine's
  own `rhythmic` / `semi_rhythmic` / `flat` vocabulary) over the
  documents with evidence, ranked count-descending with lexicographic
  ties; zero entries dropped; empty when no document carries evidence.
- `dominant_saj_stems` — the distinct **saj rhymes** (the trailing
  stem strings the engine resolved: `نفع`, `نف`, `ال`, ...) aggregated
  across the corpus, each entry `{"stem": ..., "occurrences": ...}`,
  ranked occurrence-descending with ties resolving to the
  lexicographically earlier stem, capped at `RHYTHM_REPORT_LIMIT == 10`.
- `most_rhythmic` / `least_rhythmic` — the indices of the highest /
  lowest `rhythm_index` documents among the evidenced; ties resolve to
  the **earlier index**; `None` when no document carries evidence.
- `rhythmic_docs` — the count of evidenced documents whose engine
  label reads `"rhythmic"` (`rhythm_index >= RHYTHM_ROUTING_INDEX ==
  0.35`).
- `recommendations` — deterministic, actionable next steps (each rule
  fires in a fixed order, so the list is stable across runs).

## 4. Zero drift with the rhythm surface

The corpus engine runs the **exact** rhythm engine behind the
`rhythm()` one-shot — no second implementation, no re-tuning. The
per-document verdicts agree field-for-field:

```python
from aranorm import corpus_rhythm, rhythm

texts = ["الفهم نفع، والعلم منفعه.", "طلبنا الفهم فنالنا الفهم، وسعينا العطاء فنلنا العطاء."]
report = corpus_rhythm(texts)

doc = report.documents[0]
single = rhythm(texts[0])
doc.rhythm_index == single.rhythm_index              # True
doc.label == single.label                            # True — the engine's own label
doc.saj_signals == single.saj_signals                # True
doc.parallel_balance == single.parallel_balance      # True
doc.repetition_density == single.repetition_density  # True
doc.poetic_line_ratio == single.poetic_line_ratio    # True
doc.sentence_count == single.sentence_count          # True
doc.word_count == single.word_count                  # True
doc.saj_stems == [p.shared_stem for p in single.saj_pairs]  # True — same rhymes
```

The one deliberate difference: the engine's `RhythmResult` carries the
full `saj_pairs` table (paired clause texts with character offsets),
so the corpus report carries the **measurement fields** plus the
compact rhyme evidence only — documents are identified by their
`index` into the input list you already hold, and the offset-true pair
table is one `rhythm(texts[i])` call away.

## 5. Saj rhymes and the unevidenced honesty rule

The evidence gate is **engine-native**: the rhythm engine yields its
zero defaults on blank documents (empty or whitespace-only —
`rhythm_index == 0.0`, `label == "flat"`), so they are covered by
`unevidenced`, while every non-blank document IS measured — a
`rhythm_index` of `0.0` is a real zero reading (a flat document),
never a default. A punctuation-only document is measured too (it has
no words, hence a real zero reading on every indicator):

```python
report = corpus_rhythm(["الفهم نفع، والعلم منفعه.", "العلم نور.", "!!!!", "   "])
(report.evidenced, report.unevidenced)   # (3, 1)
report.documents[1].rhythm_index         # 0.0 — a real zero reading, measured
report.documents[2].word_count           # 0 — punctuation-only, still measured
report.documents[3].label                # 'flat' — the blank document's zero defaults
report.most_rhythmic                     # 0
```

Rhymes come from the engine's saj detection (the trailing stems of
comma-paired clauses after suffix stripping — the same
`shared_stem` strings `rhythm(t).saj_pairs` carries).
`dominant_saj_stems` ranks them by corpus-wide occurrence with the
lexicographic tie rule, capped at 10 entries.

The triage endpoints follow the earlier-index tie rule: two documents
with identical rhythm indices resolve to the earlier one for both
`most_rhythmic` and `least_rhythmic`.

## 6. The engine label family

The engine labels every document on its own weighted-blend thresholds —
the same labels `rhythm(t).label` carries:

| label | rule | reading |
| --- | --- | --- |
| `"rhythmic"` | `rhythm_index >= 0.35` | deliberate cadence — saj, balanced runs, refrains or verse lines |
| `"semi_rhythmic"` | `0.18 <= index < 0.35` | a hum of cadence |
| `"flat"` | `index < 0.18` (or blank) | prose without rhythmic texture |

The corpus report surfaces this natively through `rhythmic_docs` (the
count of evidenced documents at `"rhythmic"`) and each
`RhythmDoc.is_rhythmic()` helper, so a cadence / delivery review can
route directly to the rhythmic documents without recomputing
thresholds. `label_distribution` gives the full mix in one dict.

## 7. corpus_rhythm() vs rhythm() vs corpus_style() vs corpus_pronouns()

| surface | scope | question it answers in one call |
| --- | --- | --- |
| `rhythm(text)` | one document | the saj pairs, balance, repetition, line ratio, index and label of **one** text |
| `corpus_rhythm(texts)` | a collection | which documents read rhythmic, which saj rhymes dominate, where does a cadence review start |
| `corpus_style(texts)` | a collection | which documents read formal vs informal, which style markers dominate |
| `corpus_pronouns(texts)` | a collection | which documents carry pronoun texture, which roles/forms dominate |

All four are rule-based, deterministic, and zero-drift with their
single-text engines.

## 8. Validation and empty input

```python
corpus_rhythm("نص واحد فقط")
# InvalidTextError: corpus_rhythm() expects an iterable of str documents, got a single str

corpus_rhythm(["نص صحيح", 42])
# InvalidTextError: document at index 1 is int, expected str

corpus_rhythm([])          # valid — empty report
corpus_rhythm([]).texts_count   # 0
corpus_rhythm([]).summary()     # 'Empty corpus.'
```

Identical to `batch()`, `dedupe()`, `search()`, `cluster()`,
`corpus_topics()`, `timeline()`, `corpus_sentiment()`,
`corpus_emotions()`, `corpus_entities()`, `corpus_readability()`,
`corpus_dialects()`, `corpus_style()`, `corpus_keywords()`,
`corpus_complexity()`, `corpus_quality()`, `corpus_summarize()`,
`corpus_spelling()`, `corpus_fillers()`, `corpus_loanwords()`,
`corpus_roots()`, `corpus_idioms()`, `corpus_dates()`,
`corpus_figurative()`, `corpus_numbers()` and `corpus_pronouns()`.

## 9. JSON serialization

```python
import json

texts = ["الفهم نفع، والعلم منفعه.", "طلبنا الفهم فنالنا الفهم، وسعينا العطاء فنلنا العطاء.", "العلم نور والعمل ثمرة النجاح."]
payload = json.loads(corpus_rhythm(texts).to_json())
list(payload.keys())
# ['texts_count', 'documents', 'evidenced', 'unevidenced', 'total_saj_signals',
#  'docs_with_saj', 'mean_rhythm_index', 'rhythm_index_std', 'label_distribution',
#  'dominant_saj_stems', 'most_rhythmic', 'least_rhythmic', 'rhythmic_docs',
#  'recommendations']
payload["total_saj_signals"]        # 1
payload["mean_rhythm_index"]        # 0.2
payload["label_distribution"]       # {'flat': 1, 'rhythmic': 1, 'semi_rhythmic': 1}
```

The same corpus produces **byte-identical JSON** in every process
(verified under three different `PYTHONHASHSEED` values in the test
suite) — safe for caching, diffing and golden-file tests.

## 10. CLI session

```console
$ aranorm rhythmreport -f corpus.txt
Documents        : 3
Saj load         : 1 saj signal(s) over 1 document(s) — mean index 0.2000 (spread 0.1633)
Label mix        : flat=1, rhythmic=1, semi_rhythmic=1
Dominant rhymes  : 'نفع' (x1)
Triage entry     : most rhythmic #0 / least rhythmic #2
Rhythmic         : 1 document(s) at index >= 0.35
Evidenced        : 3 + 0 without rhythm evidence
Documents        :
  #0 — 1 saj signal(s), index 0.4000 (rhythmic): نفع
  #1 — 0 saj signal(s), index 0.2000 (-): -
  #2 — 0 saj signal(s), index 0.0000 (-): -
Recommendations  :
  - Document at index 0 is the most rhythmic (rhythm index 0.4000, 1 saj signal(s)) — route it to the cadence / delivery review first: verify its saj pairs with rhythm().
Summary          : Rhythm: 3 text(s) — 3 with rhythm evidence + 0 without; 1 saj signal(s) over 1 document(s); mean index 0.2000; most rhythmic at index 0.

$ aranorm rhythmreport -f corpus.txt --json | jq .total_saj_signals
1
```

The `--json` payload carries the full report plus the echoed `texts`
(the file's non-blank lines, in order) — the same zero-drift contract
as the Python surface.

## 11. Recipes

**Cadence-signature audit over a marketing collection** — find which
rhyme a copy set leans on before republishing it:

```python
report = corpus_rhythm(copies)
if report.dominant_saj_stems:
    rhyme = report.dominant_saj_stems[0]["stem"]
    hits = report.dominant_saj_stems[0]["occurrences"]
```

**Delivery-fit triage** — route the rhythmic documents to a
read-aloud pass first:

```python
rhythmic = [d.index for d in report.documents if d.is_rhythmic()]
# e.g. [0] — verify the pair offsets with rhythm(texts[i])
```

**Corpus-voice balance** — keep the rhythm-index spread under a
target before mixing documents into one voice:

```python
report = corpus_rhythm(docs)
report.rhythm_index_std   # e.g. 0.1633 — decide the mixing threshold from the spread
```

**Saj-free confirmation** — a corpus with `total_saj_signals == 0`
and every document measured is a confirmed saj-free collection; keep
`rhythm()` in the pipeline for future intakes instead of re-rolling
the desk review.

## 12. Notes for AI agents

- Import once: `from aranorm import corpus_rhythm` — it is a
  top-level public export (since 1.71.0), also importable from
  `aranorm.analysis` as `analyze_corpus_rhythm`.
- The engine behind it is `RhythmCorpusAnalyzer`
  (`aranorm.analysis.rhythm_corpus`) over
  `analyze_rhythm` — the same engine behind `rhythm()`.
- Zero drift is a **tested contract**: every carried field is asserted
  against `rhythm(t)` per document in the test suite.
- Deterministic: no models, no network, no randomness. Same corpus →
  byte-identical JSON. Safe in cached pipelines and golden tests.
- The CLI command is `aranorm rhythmreport -f FILE [--json]` (one
  document per line; blank lines are skipped).
- Capability manifest: `aranorm.capabilities()["corpus_rhythm"]`
  carries the machine-readable section (functions, engines, defaults,
  method, per_document, aggregates, determinism).
- For a single document use `rhythm(text)` — the corpus surface adds
  no saj-pair table by design; drop to the single-text surface when
  you need the paired clause texts with offsets.

## 13. FAQ

**Does `corpus_rhythm()` echo my texts?**
No — `RhythmCorpusReport` carries no echoed text; documents are
identified by `index` into the input list you already hold. The CLI's
`--json` payload does echo `texts` (the non-blank input lines) so the
report is self-contained.

**Why is `mean_rhythm_index` not what I get by dividing totals?**
The mean is over the documents **with evidence**; blank documents are
excluded (their zeros are blank-input defaults, not measurements).
There is no length-weighted density here by design: the rhythm index
is already a per-document 0–1 blend, so the corpus view is the mean
and its spread, not a per-word rate.

**Why does the report not carry the saj pair texts?**
The pair table (paired clause texts + character offsets) is the
single-text surface's job — `rhythm(texts[i]).saj_pairs`. The corpus
report carries the rhyme-level evidence (`saj_signals`, `saj_stems`)
the corpus decisions need, so the payload stays compact on 100k-document
corpora.

**Are `label_distribution` keys English?**
Yes — they are the engine's own label strings (`rhythmic`,
`semi_rhythmic`, `flat`), the same strings `rhythm(t).label` carries.
Rank order is count-descending with lexicographic ties.

**What if two documents tie in rhythm index?**
Both triage endpoints resolve to the earlier index (deterministic).

**Is a `rhythm_index` of 0.0 a missing measurement?**
No — the gate is engine-native: blank documents (empty or
whitespace-only) are `unevidenced`; every non-blank document IS
measured, so a zero index is a real zero reading (a flat document, or
a punctuation-only one — measured, with no words to score).
