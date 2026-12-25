# One-call corpus fillers — `corpus_fillers()`

**Since 1.65.0** · zero dependencies · deterministic · zero drift with `fillers()` / `analyze_fillers()`

## Contents

- [1. Why a corpus filler surface](#1-why-a-corpus-filler-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the filler surface](#4-zero-drift-with-the-filler-surface)
- [5. Noise-rate semantics, ties and the unevidenced honesty rule](#5-noise-rate-semantics-ties-and-the-unevidenced-honesty-rule)
- [6. corpus_fillers() vs fillers() vs style() vs corpus_quality()](#6-corpus_fillers-vs-fillers-vs-style-vs-corpus_quality)
- [7. Validation and empty input](#7-validation-and-empty-input)
- [8. JSON serialization](#8-json-serialization)
- [9. CLI session](#9-cli-session)
- [10. Recipes](#10-recipes)
- [11. Notes for AI agents](#11-notes-for-ai-agents)
- [12. FAQ](#12-faq)

## 1. Why a corpus filler surface

The filler toolkit has always answered the single-document question —
`fillers(text)` returns the deterministic rule-based noise report of
**one** Arabic document (the offset-addressable filler spans, the
defective repetition spans, the two densities, the
`clean`/`repetitive`/`filler_heavy` label). But every content desk,
editorial pipeline and pre-publication gate asks the **collection**
question, and until now you had to hand-roll it:

> *which documents are padded with filler phrases and defective
> repetitions, what is the corpus-wide noise load, and which documents
> need a trimming pass first?*

`corpus_fillers(texts)` answers it in **one call** over the exact default
`FillerAnalyzer` engine: per-document verdicts with zero drift, plus the
corpus aggregates the single-text surface never computed as one report —
the corpus-wide `noise_rate` (total filler hits + total defective
repetitions / total tokens over the documents with evidence), the mean
`filler_density` and `repetition_density` with their population spreads,
the total token / filler / repetition counts, the dominant fillers and
repetitions ranked by corpus-wide occurrence, the aggregated
`label_distribution` over the engine's three labels, the most-padded /
cleanest triage entry points, the honest evidenced / unevidenced split
and deterministic recommendations.

## 2. Quick start

```python
from aranorm import corpus_fillers

texts = [
    "في الحقيقة هذا الموضوع في الحقيقة ضعيف.",
    "أعجبني الكتاب كثير كثير.",
    "العلم نور والعمل ثمرة النجاح.",
    "",
    "...",
]

report = corpus_fillers(texts)            # one call over the whole collection
report.texts_count                        # 5
(report.evidenced, report.unevidenced)    # (3, 2)
report.documents[0].label                 # 'filler_heavy'
report.noise_rate                         # 0.1875 — (2 fillers + 1 repetition) / 16 tokens over evidenced docs
report.mean_filler_density                # 0.0952 — mean over the documents WITH evidence
report.filler_density_std                 # 0.1347 — population spread over the same docs
report.mean_repetition_density            # 0.0833
report.repetition_density_std             # 0.1179
report.total_words                        # 16
report.total_fillers                      # 2
report.total_repetitions                  # 1
report.most_padded                        # 0 — triage entry point (highest combined noise density)
report.cleanest                           # 2 — triage entry point (lowest combined noise density)
report.dominant_fillers                   # ['في الحقيقة']
report.dominant_repetitions               # ['كثير']
report.label_distribution                 # {'clean': 1, 'repetitive': 1, 'filler_heavy': 1}
report.summary()
# 'Fillers: 5 text(s) — 3 with filler evidence + 2 without; noise rate 0.1875; most padded at index 0.'
```

## 3. Reading the report

**Per-document layer** — `report.documents` keeps input order; each
`FillerDoc` carries the offset-addressable `filler_spans` and
`repetition_spans`, the `filler_count` / `repetition_count`, the
`filler_density` / `repetition_density`, the `word_count` and the
`label` — zero drift with `fillers(t)` for **every** carried field (the
engine result has no echoed text, so nothing is dropped):

```python
doc = report.documents[0]
doc.index                                 # 0
doc.filler_count                          # 2
doc.repetition_count                      # 0
doc.filler_density                        # 0.2857
doc.repetition_density                    # 0.0
doc.word_count                            # 7
doc.label                                 # 'filler_heavy'
doc.filler_spans[0].text                  # 'في الحقيقة'
doc.filler_spans[0].start                 # 0
doc.filler_spans[0].end                   # 10
doc.repetition_spans                      # [] — the الحقيقة echo sits inside the padding, trimmed
report.documents[1].repetition_spans[0]
# RepetitionSpan(word='كثير', first_start=14, second_start=19, second_end=23)
"original_text" in doc.to_dict()          # False — position-addressed by design
doc.label_headline()                      # 'في الحقيقة' — the one-token CLI headline
```

**Corpus layer** — the aggregates computed once over the collection:

- `evidenced` / `unevidenced` — the honest split (documents with / without
  at least one token in the engine's stream).
- `total_words` / `total_fillers` / `total_repetitions` — the token,
  filler-hit and repetition totals over the documents with evidence.
- `noise_rate` — the corpus-wide noise load:
  `(total_fillers + total_repetitions) / total_words` over the documents
  with evidence. This is the length-weighted counterpart of the
  per-document `filler_density + repetition_density` — long documents
  weigh proportionally.
- `mean_filler_density` / `mean_repetition_density` — mean densities over
  the documents **with evidence**; the unevidenced are excluded (their
  0.0 is the engine's zero-content default, not a measurement).
- `filler_density_std` / `repetition_density_std` — population standard
  deviations over the same docs.
- `dominant_fillers` — the distinct filler phrases aggregated across the
  documents with evidence **by their engine-normalised form** (diacritics
  stripped, alef variants unified — the same normalisation the matcher
  runs, so `في الحقيقةِ` and `في الحقيقة` count together), ranked by
  corpus-wide occurrence; ties resolve to the lexicographically earlier
  phrase; capped at 10 entries (`FILLER_REPORT_LIMIT`).
- `dominant_repetitions` — the distinct repeated words aggregated the
  same way, capped at 10 entries.
- `label_distribution` — the aggregated `label` counts over the documents
  with evidence in canonical severity order (`clean` / `repetitive` /
  `filler_heavy`), always summing to `evidenced`; labels absent from the
  corpus are omitted.
- `most_padded` / `cleanest` — triage entry points (highest / lowest
  combined noise density `filler_density + repetition_density` among
  documents with evidence); ties resolve to the earlier index.
- `recommendations` — deterministic, actionable next steps.

## 4. Zero drift with the filler surface

The corpus layer runs the exact default `FillerAnalyzer` — no tuned copy,
no simplified proxy. Every per-document verdict is field-identical to
`fillers(t)` / `analyze_fillers(t)`:

```python
from aranorm import analyze_fillers

texts = ["في الحقيقة هذا الموضوع في الحقيقة ضعيف.", "العلم نور والعمل ثمرة النجاح."]
report = corpus_fillers(texts)
for i, text in enumerate(texts):
    expected = {"index": i, **analyze_fillers(text).to_dict()}
    assert report.documents[i].to_dict() == expected      # passes
```

That means any trimming pass you build from the corpus report is backed
by the same spans and densities the single-text surface reports — no
drift between the two layers, and every span stays source-true
(`text[span.start:span.end] == span.text`).

## 5. Noise-rate semantics, ties and the unevidenced honesty rule

**What the noise rate means** — the corpus `noise_rate` is
`(total_fillers + total_repetitions) / total_words` over the documents
with evidence, so it is the length-weighted share of tokens that carry
noise. The canonical corpus above carries 2 filler hits + 1 defective
repetition over 16 tokens (0.1875). The per-document densities answer
the *per-document* question, the `mean_*_density` answers the *typical
document* question, and the `noise_rate` answers the *typical token*
question — both corpus views are reported because they rank collections
differently when document lengths differ.

**The two noise axes** — the engine flags (1) filler phrases from its
40+-phrase padding lexicon (`في الحقيقة`, `جدير بالذكر`, `لا شك أن`,
`عمليا`, `يعني`, ...) matched verbatim with diacritics and alef variants
ignored, and (2) defective repetitions — an identical content word
(longer than two letters) repeated within a 5-word window, excluding
repetitions whose first occurrence sits inside a filler span (the
repeated word belongs to the padding itself, e.g. the `الحقيقة` echo
inside `في الحقيقة ... في الحقيقة`).

**Triage ties** — `most_padded` and `cleanest` compare the combined
noise density over the documents with evidence in input order, so the
**earlier index wins** any tie; when all evidenced documents pad
identically the two endpoints coincide.

**Dominant-entry ties** — phrases and words tie on corpus-wide
occurrence count resolve to the lexicographically earlier entry
(deterministic under any `PYTHONHASHSEED`); each list is capped at
`FILLER_REPORT_LIMIT == 10`.

**The unevidenced honesty rule — and why it differs from the spelling
gate** — the densities' denominator is the engine's own token stream
(Arabic words, Latin words and digit runs), so the evidence gate is
engine-native:

- A document without a **single token** (empty, whitespace-only,
  punctuation-only) yields the engine's zero-content defaults — zero
  noise, the flattering `clean` label. The corpus layer refuses to treat
  that default as a measurement: such a document is excluded from every
  aggregate and reported as *without filler evidence*:

```python
report = corpus_fillers(["نص عربي واضح للقارئ.", "", "..."])
report.evidenced                          # 1
report.unevidenced                        # 2
report.mean_filler_density                # 0.0 — over the one evidenced document only
```

- Digit-only and Latin-only documents **ARE measured** — their tokens
  genuinely enter the repetition engine (a repeated brand name or number
  is detected), so their densities are real zero readings, never a
  default. This differs from `corpus_spelling()`, whose rule table only
  fires on Arabic letters, and it is the honest choice for this engine:

```python
latin = corpus_fillers(["hello world hello world hello world"])
latin.evidenced                           # 1 — measured, not defaulted
latin.documents[0].repetition_count       # 4 — real defective repetitions
latin.documents[0].label                  # 'repetitive'
corpus_fillers(["11111 22222 11111"]).documents[0].repetition_count
# 1 — digit runs repeat too
```

## 6. corpus_fillers() vs fillers() vs style() vs corpus_quality()

- `fillers(text)` — one text in, one noise report out (the lexis
  surface). Use it to inspect an individual document the corpus layer
  flagged; its spans are the same source-true offsets the corpus report
  carries.
- `corpus_fillers(texts)` — the collection question: per-document
  verdicts + corpus aggregates + triage + recommendations in one call.
- `style(text)` — the register view (formal MSA vs colloquial vs digital
  signals). Filler noise is an editorial-quality axis, not a register
  axis: a formal document can still be padded. Pair both when separating
  registers from noise.
- `corpus_quality(texts)` — the composite cleanliness view (eight
  weighted components); `corpus_fillers()` answers the narrower padding
  question (which phrases pad, which words repeat, where, how often).
  Both run over the same corpus with the same zero-drift contract.
- `corpus_style(texts)` — the corpus register split; a `digital`-dominant
  corpus usually pads differently than a formal one — compare the two
  reports' `label_distribution` before routing a trim pass.
- `search(texts, query)` — ranks sentences against a query; pair it with
  `dominant_fillers` to locate every occurrence of a systematic padding
  phrase before trimming it at the source.

## 7. Validation and empty input

Identical to every corpus one-call surface: an empty iterable is valid and
yields an empty report; a single `str` and non-`str` members raise
`InvalidTextError`:

```python
from aranorm.exceptions import InvalidTextError

corpus_fillers([]).texts_count            # 0
corpus_fillers([]).summary()              # 'Empty corpus.'
corpus_fillers([]).most_padded            # None

try:
    corpus_fillers("نص مفرد")
except InvalidTextError:
    ...                                   # a bare str is not a corpus

corpus_fillers(["نص عربي", 42])           # InvalidTextError: document at index 1 is int, expected str
```

## 8. JSON serialization

`to_dict()` / `to_json()` are deterministic and byte-identical across
processes for the same corpus:

```python
import json
from aranorm import corpus_fillers

report = corpus_fillers(["الكتاب جميل والمحتوى مفيد للقارئ العربي في كل مكان.", ""])
payload = json.loads(report.to_json())
list(payload.keys())
# ['texts_count', 'documents', 'evidenced', 'unevidenced', 'total_words',
#  'total_fillers', 'total_repetitions', 'noise_rate', 'mean_filler_density',
#  'filler_density_std', 'mean_repetition_density', 'repetition_density_std',
#  'dominant_fillers', 'dominant_repetitions', 'label_distribution',
#  'most_padded', 'cleanest', 'recommendations']
payload["noise_rate"]                     # 0.0
payload["evidenced"]                      # 1
```

Rebuild the report from JSON with the exported dataclasses —
`FillerCorpusReport(**{k: v for k, v in payload.items() if k !=
"documents"})` plus one `FillerDoc(...)` per entry of
`payload["documents"]` (wrap each entry's spans in
`FillerSpan(**s)` / `RepetitionSpan(**s)`).

## 9. CLI session

The `fillersreport` command reads a file (one document per line; blank
lines are skipped) and prints the corpus report:

```bash
cat texts.txt
# في الحقيقة هذا الموضوع في الحقيقة ضعيف.
# أعجبني الكتاب كثير كثير.
# العلم نور والعمل ثمرة النجاح.
# ...

python -m aranorm.cli fillersreport -f texts.txt
# Documents        : 4
# Noise load       : 2 filler(s) + 1 repetition(s) over 16 token(s) — noise rate 0.1875
# Mean densities   : filler 0.0952 (spread 0.1347) / repetition 0.0833 (spread 0.1179)
# Triage entry     : most padded #0 / cleanest #2
# Dominant fillers : في الحقيقة
# Dominant reps    : كثير
# Labels           : clean=1, repetitive=1, filler_heavy=1
# Evidenced        : 3 + 1 without filler evidence
# Documents        :
#   #0 — 2 filler(s) + 0 repetition(s) over 7 token(s), filler_heavy: في الحقيقة
#   #1 — 0 filler(s) + 1 repetition(s) over 4 token(s), repetitive: كثير
#   #2 — 0 filler(s) + 0 repetition(s) over 5 token(s), clean: -
#   #3 — 0 filler(s) + 0 repetition(s) over 0 token(s), clean: -
# Recommendations  :
#   - 1 document(s) carry no filler evidence — review them individually with fillers().
#   - Document at index 0 is the most padded (noise density 0.29) — trim its filler phrases and defective repetitions first; its filler_spans and repetition_spans are the audit trail.
#   - "في الحقيقة" appears 2 time(s) across the corpus — if the padding is systematic, trim it at the source before re-ingesting.
# Summary          : Fillers: 4 text(s) — 3 with filler evidence + 1 without; noise rate 0.1875; most padded at index 0.

python -m aranorm.cli fillersreport -f texts.txt --json   # machine-readable, echoes "texts"
```

## 10. Recipes

**Trim-pass triage** — route the corpus through the trimming pass
starting at the document that needs it most, keeping the spans as the
audit trail:

```python
from aranorm import corpus_fillers

texts = [
    "في الحقيقة هذا الموضوع في الحقيقة ضعيف.",
    "أعجبني الكتاب كثير كثير.",
    "العلم نور والعمل ثمرة النجاح.",
]
report = corpus_fillers(texts)
report.most_padded                        # 0 — trim this one first
report.documents[0].filler_spans[0]
# FillerSpan(text='في الحقيقة', start=0, end=10) — the audit trail
report.dominant_fillers                   # ['في الحقيقة'] — where the effort goes
```

**Systematic-source audit** — one padding phrase repeated across
documents is a source problem, not a text problem; the report names it:

```python
report = corpus_fillers(["في الحقيقة الأول.", "في الحقيقة الثاني.", "في الحقيقة الثالث."])
report.dominant_fillers[0]                # 'في الحقيقة' — carried by three documents
report.recommendations[1]
# '"في الحقيقة" appears 3 time(s) across the corpus — if the padding is systematic, trim it at the source before re-ingesting.'
```

**Pre-publication gate** — a clean corpus feeds modeling directly; a
padded one should pass through the trim stage first:

```python
gate = corpus_fillers(["العلم نور والعمل ثمرة.", "الجهل ظلام والكسل عائق."])
gate.noise_rate                           # 0.0
gate.recommendations[0]
# 'The corpus is already clean (noise rate 0.0000) — treat it as publication-ready; keep the per-document spans for audit purposes.'
```

**Unevidenced audit** — documents without a single token carry no filler
evidence; the report keeps them out of every aggregate and points at
them for a manual review:

```python
report = corpus_fillers(["", "   ", "...", "!!! ؟؟؟"])
report.evidenced                          # 0
report.unevidenced                        # 4
report.recommendations[0]
# 'No filler evidence in any document — the texts may be empty or tokenless; verify with fillers() on individual documents.'
```

## 11. Notes for AI agents

- Import path: `from aranorm import corpus_fillers` (the analysis
  namespace exposes `analyze_corpus_fillers`, `FillerCorpusAnalyzer`,
  `FillerCorpusReport`, `FillerDoc`, `FILLER_REPORT_LIMIT`,
  `PADDED_DOC_THRESHOLD`, `LABEL_ORDER` and the shared
  `CLEAN_CORPUS_THRESHOLD`).
- One call, no setup, no models: `corpus_fillers(texts)` accepts any
  iterable of `str` (list, generator, file lines) and returns a
  `FillerCorpusReport` carrying `to_dict()` / `to_json()` / `summary()`.
- The report is **position-addressed**: per-document evidence lives in
  `report.documents[i]` (with `index`); the engine result carries no
  echoed text, so **every** `FillerResult` field is carried,
  field-identical to `fillers(t)` — spans included, always source-true.
- Evidence gate (engine-native, differs from spelling): documents without
  a single token (empty / whitespace-only / punctuation-only) are
  unevidenced; digit-only and Latin-only documents are measured.
- Noise-rate semantics: `(total_fillers + total_repetitions) /
  total_words` over the documents with evidence; `mean_filler_density`,
  `mean_repetition_density` and both spreads run over the documents
  **with evidence** only; the unevidenced are excluded from every
  aggregate and counted in `unevidenced`.
- Ties: triage endpoints → earlier input index; dominant fillers and
  repetitions → lexicographically earlier entry (over the engine's
  normalised form). All aggregates are deterministic; the same corpus
  produces byte-identical JSON in every process.
- Capability manifest: `aranorm.capabilities()["corpus_fillers"]` carries
  the section (engines, defaults, aggregates, unevidenced rule).
- CLI: `python -m aranorm.cli fillersreport -f FILE [--json]`.
- Stable facts (1.65.0): 337 top-level named exports, 81 CLI commands,
  209 analysis-namespace names, 33 top-level one-shot `analyze_*`
  functions.

## 12. FAQ

**Does the corpus layer re-tune the filler detector?** No — it runs the
exact default `FillerAnalyzer` over the exact 40+-phrase padding lexicon
and the 5-word repetition window; zero drift with `fillers()` is
test-pinned.

**Why is an empty document not "clean evidence" in the corpus
aggregates?** The detector's zero-content default (zero noise over zero
tokens with the flattering `clean` label) is not a measurement. A
document without a single token carries no filler evidence; the corpus
layer reports it as unevidenced instead of folding a fake 0.0 into the
means.

**Why are digit-only and Latin-only documents measured while
`corpus_spelling()` treats them as unevidenced?** Each gate follows its
own engine: the spelling rule table only fires on Arabic letters, so a
wordless-for-spelling document yields defaults there; the filler engine
measures every token in its stream, and a repeated brand name or number
is a genuine defective repetition. Honest means engine-native.

**Why do the dominant fillers print normalised forms?** The aggregation
keys on the engine's normalised form (diacritics stripped, alef variants
unified) so diacritic variants of the same phrase count together —
`"بمعنى اخر"` is the normalised form of the source-true span
`"بمعنى آخر"`, which the per-document spans still carry exactly.

**Why can `noise_rate` differ from `mean_filler_density +
mean_repetition_density`?** The mean densities average per-document
values (each document weighs equally); the `noise_rate` is total noise /
total tokens (long documents weigh proportionally). Both are reported
because they answer different questions: the typical document vs the
typical token.

**Does the corpus layer count duplicate filler occurrences?** Yes —
`total_fillers` counts every matched occurrence (a phrase matched twice
in one document counts twice), and `dominant_fillers` ranks by
occurrence, so a systematic padding phrase rises to the top naturally.

**Is it deterministic?** Yes — rule-based, no randomness; repeated calls
and cross-process runs yield byte-identical JSON.
