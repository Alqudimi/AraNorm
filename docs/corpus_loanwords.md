# One-call corpus loanwords — `corpus_loanwords()`

**Since 1.66.0** · zero dependencies · deterministic · zero drift with `loans()` / `analyze_loanwords()`

## Contents

- [1. Why a corpus loanword surface](#1-why-a-corpus-loanword-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the loanword surface](#4-zero-drift-with-the-loanword-surface)
- [5. Foreign-load semantics, ties and the unevidenced honesty rule](#5-foreign-load-semantics-ties-and-the-unevidenced-honesty-rule)
- [6. corpus_loanwords() vs loans() vs dedupe() vs corpus_spelling()](#6-corpus_loanwords-vs-loans-vs-dedupe-vs-corpus_spelling)
- [7. Validation and empty input](#7-validation-and-empty-input)
- [8. JSON serialization](#8-json-serialization)
- [9. CLI session](#9-cli-session)
- [10. Recipes](#10-recipes)
- [11. Notes for AI agents](#11-notes-for-ai-agents)
- [12. FAQ](#12-faq)

## 1. Why a corpus loanword surface

The loanword toolkit has always answered the single-document question —
`loans(text)` returns the deterministic rule-based report of **one**
Arabic document (the offset-addressable spans for Arabicised loanwords
and Latin-script fragments, the two ratios, the `foreign_density`, the
`pure_arabic`/`loanwords`/`mixed` label). But every language desk,
orthography pipeline and pre-publication gate asks the **collection**
question, and until now you had to hand-roll it:

> *which documents lean on Arabicised loanwords or Latin-script
> insertions, what is the corpus-wide foreign-vocabulary load, and
> which documents need a transliteration / replacement pass first?*

`corpus_loanwords(texts)` answers it in **one call** over the exact
default `LoanwordAnalyzer` engine: per-document verdicts with zero
drift, plus the corpus aggregates the single-text surface never
computed as one report — the corpus-wide `foreign_load` (total
transliterated-loan hits + total Latin fragments / total tokens over
the documents with evidence), the mean `loanword_ratio`,
`latin_ratio` and `foreign_density` with their population spreads, the
total token / loanword / Latin-fragment counts, the dominant loanwords
(deduplicated to their canonical dictionary form) and dominant Latin
fragments ranked by corpus-wide occurrence, the aggregated
`label_distribution`, the most-foreign / purest triage entry points,
the honest evidenced / unevidenced split and deterministic
recommendations.

## 2. Quick start

```python
from aranorm import corpus_loanwords

texts = [
    "اتصل بي على التليفون وأرسل الإيميل.",
    "العلم نور والعمل ثمرة النجاح.",
    "زوروا موقعنا على https://example.com مباشرة.",
    "",
    "...",
]

report = corpus_loanwords(texts)            # one call over the whole collection
report.texts_count                          # 5
(report.evidenced, report.unevidenced)      # (3, 2)
report.documents[0].label                   # 'loanwords'
report.foreign_load                         # 0.2222 — (2 loans + 2 Latin fragments) / 18 tokens over evidenced docs
report.mean_loanword_ratio                  # 0.1111 — mean over the documents WITH evidence
report.loanword_ratio_std                   # 0.1571 — population spread over the same docs
report.mean_latin_ratio                     # 0.0952
report.latin_ratio_std                      # 0.1347
report.mean_foreign_density                 # 0.2063
report.foreign_density_std                  # 0.1472
report.total_words                          # 18
report.total_loanwords                      # 2
report.total_latin                          # 2
report.most_foreign                         # 0 — triage entry point (highest foreign density)
report.purest                               # 1 — triage entry point (lowest foreign density)
report.dominant_loanwords                   # ['ايميل', 'تليفون']
report.dominant_latin                       # ['example.com', 'https']
report.label_distribution                   # {'pure_arabic': 1, 'loanwords': 1, 'mixed': 1}
report.summary()
# 'Loanwords: 5 text(s) — 3 with foreign-vocabulary evidence + 2 without; foreign load 0.2222; most foreign at index 0.'
```

## 3. Reading the report

**Per-document layer** — `report.documents` keeps input order; each
`LoanwordDoc` carries the offset-addressable `loanword_spans` and
`latin_spans` (convenience splits over the engine's unified `spans`
list, which is also carried verbatim), the `loanword_count` /
`latin_count`, the `loanword_ratio` / `latin_ratio` /
`foreign_density`, the canonical `samples`, the `word_count` and the
`label` — zero drift with `loans(t)` for **every** engine field (the
engine result has no echoed text, so nothing is dropped):

```python
doc = report.documents[0]
doc.index                                   # 0
doc.loanword_count                          # 2
doc.latin_count                             # 0
doc.loanword_ratio                          # 0.3333 (rounded in to_dict())
doc.latin_ratio                             # 0.0
doc.foreign_density                         # 0.3333
doc.word_count                              # 6
doc.label                                   # 'loanwords'
doc.loanword_spans[0].text                  # 'التليفون'
doc.loanword_spans[0].start                 # 12
doc.loanword_spans[0].end                   # 20
doc.loanword_spans[1].text                  # 'الإيميل'
doc.samples                                 # ['تليفون', 'ايميل'] — canonical dictionary forms
report.documents[2].latin_spans
# [LoanwordSpan(text='https', category='latin_fragment', start=17, end=22),
#  LoanwordSpan(text='example.com', category='latin_fragment', start=25, end=36)]
"original_text" in doc.to_dict()            # False — position-addressed by design
doc.label_headline()                        # 'التليفون' — the one-token CLI headline
```

**Corpus layer** — the aggregates computed once over the collection:

- `evidenced` / `unevidenced` — the honest split (documents with / without
  at least one token in the engine's stream).
- `total_words` / `total_loanwords` / `total_latin` — the token,
  loanword-hit and Latin-fragment totals over the documents with
  evidence.
- `foreign_load` — the corpus-wide foreign-vocabulary load:
  `(total_loanwords + total_latin) / total_words` over the documents
  with evidence. This is the length-weighted counterpart of the
  per-document `foreign_density` — long documents weigh proportionally.
- `mean_loanword_ratio` / `mean_latin_ratio` / `mean_foreign_density` —
  mean ratios over the documents **with evidence**; the unevidenced are
  excluded (their 0.0 is the engine's zero-content default, not a
  measurement).
- `loanword_ratio_std` / `latin_ratio_std` / `foreign_density_std` —
  population standard deviations over the same docs.
- `dominant_loanwords` — the distinct Arabicised loanwords aggregated
  across the documents with evidence **by their canonical dictionary
  form** (attached prefixes peeled, diacritics stripped, alef variants
  unified — the same normalisation the matcher runs, so `الإيميل` and
  `إيميل` and `الايميل` count together under `ايميل`), ranked by
  corpus-wide occurrence; ties resolve to the lexicographically earlier
  form; capped at 10 entries (`LOANWORD_REPORT_LIMIT`).
- `dominant_latin` — the distinct Latin fragments aggregated by their
  lowercased surface, capped at 10 entries.
- `label_distribution` — the aggregated `label` counts over the
  documents with evidence in canonical severity order (`pure_arabic` /
  `loanwords` / `mixed`), always summing to `evidenced`; labels absent
  from the corpus are omitted.
- `most_foreign` / `purest` — triage entry points (highest / lowest
  `foreign_density` among documents with evidence); ties resolve to the
  earlier index.
- `recommendations` — deterministic, actionable next steps.

## 4. Zero drift with the loanword surface

The corpus layer runs the exact default `LoanwordAnalyzer` — no tuned
copy, no simplified proxy. Every per-document verdict is field-identical
to `loans(t)` / `analyze_loanwords(t)`:

```python
from aranorm import loans

texts = ["اتصل بي على التليفون وأرسل الإيميل.", "العلم نور والعمل ثمرة النجاح."]
report = corpus_loanwords(texts)
for i, text in enumerate(texts):
    engine = loans(text).to_dict()
    for key, value in engine.items():
        assert report.documents[i].to_dict()[key] == value      # passes
```

The engine result carries no echoed text, so the corpus doc carries
**every** engine field (`loanword_count`, `loanword_ratio`,
`latin_count`, `latin_ratio`, `foreign_density`, `spans`, `samples`,
`word_count`, `label`) plus the position `index` and the two derived
span splits. Any transliteration pass you build from the corpus report
is backed by the same spans and ratios the single-text surface reports
— no drift between the two layers, and every span stays source-true
(`text[span.start:span.end] == span.text`).

## 5. Foreign-load semantics, ties and the unevidenced honesty rule

**What the foreign load means** — the corpus `foreign_load` is
`(total_loanwords + total_latin) / total_words` over the documents with
evidence, so it is the length-weighted share of tokens that carry
foreign vocabulary. The canonical corpus above carries 2 loanword hits
+ 2 Latin fragments over 18 tokens (0.2222). The per-document densities
answer the *per-document* question, the `mean_*` answers the *typical
document* question, and the `foreign_load` answers the *typical token*
question — both corpus views are reported because they rank collections
differently when document lengths differ.

**The two foreign axes** — the engine flags (1) transliterated
loanwords from its curated Arabicised-loan dictionary
(`تليفون`, `راديو`, `كمبيوتر`, `ايميل`, `أوكيه`, ...) matched with
attached prefixes peeled and diacritics/alef variants ignored, and (2)
Latin-script runs inside the Arabic text (code-switching, brand names,
URLs).

**Triage ties** — `most_foreign` and `purest` compare the
`foreign_density` over the documents with evidence in input order, so
the **earlier index wins** any tie; when all evidenced documents carry
identical loads the two endpoints coincide.

**Dominant-entry ties** — loanwords and Latin fragments that tie on
corpus-wide occurrence count resolve to the lexicographically earlier
entry (deterministic under any `PYTHONHASHSEED`); each list is capped
at `LOANWORD_REPORT_LIMIT == 10`.

**The unevidenced honesty rule** — the ratios' denominator is the
engine's own token stream (Arabic words, Latin words and digit runs),
so the evidence gate is engine-native:

- A document without a **single token** (empty, whitespace-only,
  punctuation-only) yields the engine's zero-content defaults — zero
  foreign load, the flattering `pure_arabic` label. The corpus layer
  refuses to treat that as a measurement: it is covered by
  `unevidenced`.
- A **digit-only** document IS measured — its tokens genuinely enter
  the stream, and a real zero reading (`foreign_density == 0.0`,
  label `pure_arabic`) is reported as measured.
- A **Latin-only** document IS measured — `hello world hello world
  hello world` earns `latin_ratio == 1.0` and the `mixed` label; that
  is a real reading, not a default.

**Recommendations** — deterministic routing rules:

- All-unevidenced corpora → verify with `loans()` on individual
  documents.
- A `most_foreign` document at or above
  `FOREIGN_DOC_THRESHOLD == 0.15` (the engine's declared heavy-load
  value) → review its loanwords and Latin fragments first; its spans
  are the audit trail.
- A loanword carried 2+ times corpus-wide → if the Arabicised
  borrowing is systematic, transliterate or replace it at the source.
- A Latin fragment carried 2+ times corpus-wide → decide a fixed
  rendering at the source.
- A clean corpus at or below `CLEAN_CORPUS_THRESHOLD == 0.02` (the
  shared clean-corpus gate) → publication-ready go-ahead.

## 6. corpus_loanwords() vs loans() vs dedupe() vs corpus_spelling()

| Question | Tool |
| --- | --- |
| Which documents lean on loanwords / Latin insertions? | `corpus_loanwords(texts)` |
| One document's foreign-vocabulary report with spans | `loans(text)` |
| Which documents are duplicates of each other? | `dedupe(texts)` |
| Which documents carry spelling errors? | `corpus_spelling(texts)` |

The tools compose: run `corpus_loanwords()` first to find the
foreign-laden documents, then `loans()` on the triaged indices for the
span-level audit trail. `dedupe()` answers a similarity question, not a
vocabulary question — a reworded duplicate and a loanword-heavy
document are different editorial problems.

## 7. Validation and empty input

```python
from aranorm.exceptions import InvalidTextError

corpus_loanwords([])            # valid: an empty zero report (texts_count == 0, most_foreign is None, summary() == 'Empty corpus.')
corpus_loanwords(t for t in texts)   # generators accepted
corpus_loanwords("نص مفرد")     # raises InvalidTextError — pass a one-element list
corpus_loanwords(["نص", 42])    # raises InvalidTextError — 'document at index 1 is int, expected str'
```

A single `str` is rejected (the corpus surfaces accept collections of
documents, never one document) and non-`str` members are rejected with
the offending index — identical to `batch()`, `dedupe()`, `search()`,
`cluster()` and the other corpus one-shots.

## 8. JSON serialization

```python
payload = report.to_dict()      # plain dict, JSON-ready
js = report.to_json()           # pretty JSON, ensure_ascii=False
roundtrip = json.loads(js)
```

The same corpus produces **byte-identical JSON in every process** —
verified across three `PYTHONHASHSEED` values. The CLI `--json` mode
emits the same payload with a `texts` echo prepended.

## 9. CLI session

```console
$ cat texts.txt
اتصل بي على التليفون وأرسل الإيميل.
العلم نور والعمل ثمرة النجاح.
زوروا موقعنا على https://example.com مباشرة.
$ aranorm loansreport -f texts.txt
Documents        : 3
Foreign load     : 2 loan(s) + 2 Latin fragment(s) over 18 token(s) — foreign load 0.2222
Mean densities   : loanword 0.1111 (spread 0.1571) / Latin 0.0952 (spread 0.1347)
Triage entry     : most foreign #0 / purest #1
Dominant loans   : ايميل, تليفون
Dominant Latin   : example.com, https
Labels           : pure_arabic=1, loanwords=1, mixed=1
Evidenced        : 3 + 0 without foreign-vocabulary evidence
Documents        :
  #0 — 2 loan(s) + 0 Latin fragment(s) over 6 token(s), loanwords: التليفون
  #1 — 0 loan(s) + 0 Latin fragment(s) over 5 token(s), pure_arabic: -
  #2 — 0 loan(s) + 2 Latin fragment(s) over 7 token(s), mixed: https
Recommendations  :
  - Document at index 0 is the most foreign-laden (foreign density 0.33) — review its Arabicised loanwords and Latin fragments first; its spans are the audit trail.
Summary          : Loanwords: 3 text(s) — 3 with foreign-vocabulary evidence + 0 without; foreign load 0.2222; most foreign at index 0.
$ aranorm loansreport -f texts.txt --json | python -m json.tool | head -12
```

The `--json` mode emits the report payload plus a `texts` echo; blank
lines in the input file are skipped, and a missing file exits 1.

## 10. Recipes

**Pre-publication foreign-vocabulary gate** — route the collection
through `corpus_loanwords()`, act on `most_foreign` when the
recommendation fires, and keep the spans as the audit trail:

```python
report = corpus_loanwords(texts)
if report.recommendations and "most foreign-laden" in report.recommendations[-1][:80]:
    doc = report.documents[report.most_foreign]
    for span in doc.loanword_spans:
        print(texts[doc.index][span.start:span.end])   # the audit trail
```

**Systematic-borrowing audit** — when `dominant_loanwords` names a
phrase carried 2+ times, the borrowing is systematic; fix it at the
source before re-ingesting:

```python
report = corpus_loanwords(texts)
top = report.dominant_loanwords[0] if report.dominant_loanwords else None
```

**Unevidenced audit** — documents without foreign-vocabulary evidence
are not "clean", they are *unmeasured*; verify them individually:

```python
for i in range(report.texts_count):
    doc = report.documents[i]
    if doc.word_count == 0:
        print(f"document {i} carries no tokens — review it manually")
```

## 11. Notes for AI agents

- The capability manifest section is `corpus_loanwords`
  (`aranorm.capabilities().to_dict()["corpus_loanwords"]`) with the
  functions, engines, defaults, per-document fields, aggregates and the
  unevidenced doctrine.
- One call, no models, no network: `corpus_loanwords(texts)` on any
  iterable of `str`; an empty iterable is a valid zero report.
- The report is position-addressed: `documents[i]` corresponds to
  `texts[i]`; there is deliberately no echoed text.
- Zero drift guarantee: every engine field of `loans(texts[i])` is
  carried field-identical in `report.documents[i].to_dict()`.
- Deterministic triage: ties resolve to the earlier index; dominant
  lists are capped at 10 and tie lexicographically; JSON is
  byte-identical across processes.
- Routing: most-foreign document ≥ 0.15 → review first; a loanword or
  Latin fragment carried 2+ times → fix at the source; foreign load
  ≤ 0.02 → publication-ready.

## 12. FAQ

**How is this different from `loans()`?** — `loans()` answers one
document; `corpus_loanwords()` runs the same engine over a collection
and adds the corpus aggregates (the length-weighted `foreign_load`,
evidenced-only means with spreads, dominant loanwords/Latin fragments,
label distribution, triage endpoints and recommendations) that the
single-text surface never computes.

**Does it detect mixed-script text?** — yes: Latin fragments inside
Arabic text (brands, URLs, code-switching) are the engine's second
signal, and a Latin-only document is measured with a real
`latin_ratio == 1.0` reading and the `mixed` label.

**Why is a digit-only document "pure_arabic"?** — the engine's label
gates fire on loanword and Latin ratios; a digit-only document earns
real zeros on both, so `pure_arabic` is the engine's honest reading of
"no foreign vocabulary" — and the corpus layer counts it as evidenced
because its tokens genuinely entered the stream.

**What changed in the engine for 1.66.0?** — the attached-prefix
stripper no longer eats the stem's first consonant after the definite
article: `الكمبيوتر` / `اللابتوب` / `الفيديو` / `الكوبون` /
`الفيسبوك` used to be stripped to `مبيوتر` / `ابتوب` / `يديو` /
`وبون` / `يسبوك` and missed their dictionary entries; the fixed
stripper also handles the assimilated `لل` head (`للتليفون`).
Recall on article+loan prose shapes is measurably higher with zero
regression on the previously-matching shapes.

**Is it deterministic?** — yes: no models, no network, no randomness;
same corpus → byte-identical JSON in every process.
