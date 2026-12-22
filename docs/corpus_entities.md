# One-call corpus entities — `corpus_entities()`

**Since 1.56.0** · zero dependencies · deterministic · zero drift with `analyze_entities()`

## Contents

- [1. Why a corpus entities surface](#1-why-a-corpus-entities-surface)
- [2. Quick start](#2-quick-start)
- [3. Reading the report](#3-reading-the-report)
- [4. Zero drift with the extraction toolkit](#4-zero-drift-with-the-extraction-toolkit)
- [5. Dominant type, ties and the unevidenced honesty rule](#5-dominant-type-ties-and-the-unevidenced-honesty-rule)
- [6. corpus_entities() vs entities() vs extract() vs cluster()](#6-corpus_entities-vs-entities-vs-extract-vs-cluster)
- [7. Validation and empty input](#7-validation-and-empty-input)
- [8. JSON serialization](#8-json-serialization)
- [9. CLI session](#9-cli-session)
- [10. Recipes](#10-recipes)
- [11. Notes for AI agents](#11-notes-for-ai-agents)
- [12. FAQ](#12-faq)

## 1. Why a corpus entities surface

The extraction toolkit has always answered the single-document question —
`analyze_entities(text)` / `entities(text)` returns the typed spans of **one**
text. But every news-desk triage, knowledge-graph builder and RAG recipe asks
the **collection** question, and until now you had to hand-roll it:

> *which entities does every document carry, which entity type does the corpus
> center on, and which documents carry no entity evidence at all?*

`corpus_entities(texts)` answers it in **one call** over the exact default
`EntityAnalyzer` engine: per-document verdicts with zero drift, plus the
corpus aggregates — the corpus-wide per-type totals in canonical type order,
the ranked `(surface, type)` mention table with per-entry document indices,
the dominant type with its mention count, the richest document as a triage
entry point, the honest evidenced / unevidenced split and deterministic
recommendations.

## 2. Quick start

```python
from aranorm import corpus_entities

corpus = [
    "اجتمع المدير أحمد محمود مع وفد المنظمة في القاهرة لمناقشة 10 مليون دولار دعم",
    "أعلنت وزارة الصحة عن خطة طوارئ جديدة بالتعاون مع منظمة الصحة العالمية",
    "زار الوفد القاهرة صباح أمس والتقى وزير الخارجية",
    "استثمرت الشركة 5 مليون دولار في مشروع جديد بالدوحة",
    "تواصل معنا على الرقم ٠٥٥٥١٢٣٤٥٦ لأي استفسار",
    "الاجتماع الدوري يوم الاثنين القادم",
]

report = corpus_entities(corpus)          # one call over the whole collection
report.texts_count                        # 6
report.dominant_type                      # 'location'
report.dominant_type_count                # 3
report.most_entities                      # 0 — triage entry point
(report.evidenced, report.unevidenced)    # (5, 1)
report.summary()
# 'Entities: 6 text(s) — dominant type "location" (3 mention(s)); 5 with entities + 1 without entity evidence.'
```

## 3. Reading the report

**Per-document layer** — `report.documents` keeps input order; each
`EntityDoc` carries the typed spans with character offsets, the `by_type`
grouping, all six per-type counters and the `coverage_ratio` — field-identical
to `analyze_entities(t)` apart from the echoed `original_text`:

```python
doc = report.documents[0]
doc.entity_count                          # 3
[(s["text"], s["entity_type"]) for s in doc.entities]
# [('أحمد محمود', 'person'), ('القاهرة', 'location'), ('10 مليون دولار', 'money')]
doc.person_count                          # 1
doc.location_count                        # 1
doc.money_count                           # 1
doc.coverage_ratio                        # 0.40789473684210525
```

**Corpus layer** — the aggregates the toolkit never computed as one report:

```python
report.type_counts
# {'person': 1, 'location': 3, 'organization': 2, 'money': 2, 'date': 0, 'phone': 1}
report.top_entities
# [{'text': 'القاهرة', 'entity_type': 'location', 'count': 2, 'documents': [0, 2]},
#  {'text': 'أحمد محمود', 'entity_type': 'person', 'count': 1, 'documents': [0]},
#  {'text': '10 مليون دولار', 'entity_type': 'money', 'count': 1, 'documents': [0]},
#  {'text': 'وزارة الصحة', 'entity_type': 'organization', 'count': 1, 'documents': [1]},
#  {'text': 'منظمة الصحة العالمية', 'entity_type': 'organization', 'count': 1, 'documents': [1]},
#  {'text': '5 مليون دولار', 'entity_type': 'money', 'count': 1, 'documents': [3]},
#  {'text': 'الدوحة', 'entity_type': 'location', 'count': 1, 'documents': [3]},
#  {'text': '٠٥٥٥١٢٣٤٥٦', 'entity_type': 'phone', 'count': 1, 'documents': [4]}]
```

`type_counts` is always in the canonical type order (`person`, `location`,
`organization`, `money`, `date`, `phone`) — the shape never depends on the
input. `top_entities` ranks distinct `(surface, type)` mentions by corpus-wide
mention count; equal counts keep first-occurrence order, and each entry lists
the documents where the mention appears (ascending indices).

## 4. Zero drift with the extraction toolkit

The surface reuses the exact `EntityAnalyzer` engine the extraction toolkit
has always exposed — the per-document fields agree field-for-field with
`analyze_entities(t)` (minus the echoed `original_text`, plus `index`):

```python
from aranorm import analyze_entities

doc = report.documents[2]
engine = analyze_entities(corpus[2])
{key: value for key, value in doc.to_dict().items() if key != "index"} \
    == {key: value for key, value in engine.to_dict().items() if key != "original_text"}
# True — spans, by_type, entity_count, all per-type counters and coverage_ratio agree
```

## 5. Dominant type, ties and the unevidenced honesty rule

`dominant_type` is the type with the most corpus-wide mentions; ties resolve
to the **earlier canonical type** (`person` before `location` before
`organization` before `money` before `date` before `phone`):

```python
tie = corpus_entities([
    "اجتمع المدير أحمد محمود مع الوفد",      # person
    "زار الوفد القاهرة صباح أمس",            # location
    "أعلنت وزارة الصحة عن الخطة",            # organization
    "الاجتماع يوم الاثنين",                  # unevidenced
])
tie.type_counts
# {'person': 1, 'location': 1, 'organization': 1, 'money': 0, 'date': 0, 'phone': 0}
tie.dominant_type                         # 'person' — the earlier canonical type wins the 1-1-1 tie
```

`most_entities` is the richest evidenced document (earlier index wins ties;
`None` when no document carries evidence). A document with zero entities is
reported as **without entity evidence** — nothing is invented for it, and the
recommendations route deterministically:

```python
tie.recommendations
# ['1 document(s) carry no entity evidence — review them individually with analyze_entities().',
#  'Mixed-type corpus — route documents by their type_counts, group same-theme documents with cluster(), or rank mentions with search().']
```

The full recommendation catalogue (each rule is deterministic):

```python
corpus_entities(["زار الوفد الرياض اليوم", "التقى الوزير الدوحة صباح أمس", "اجتماع القاهرة الشهر القادم"]).recommendations
# ['The corpus carries only "location" entities — route it as a uniform-type collection or inspect the spans with search().']

corpus_entities(["اجتمع أحمد محمود مع فريق التطوير", "أرسل أحمد محمود التقرير أمس", "الاجتماع يوم الاثنين"]).recommendations
# ['1 document(s) carry no entity evidence — review them individually with analyze_entities().',
#  'The corpus carries only "person" entities — route it as a uniform-type collection or inspect the spans with search().',
#  'The corpus centers on person entities — consider redact() to scrub personal names before publishing or sharing the corpus.']

corpus_entities(["استثمرت الشركة 5 مليون دولار في المشروع", "كانت الخسائر 2 مليون دولار الشهر الماضي"]).recommendations
# ['The corpus carries only "money" entities — route it as a uniform-type collection or inspect the spans with search().',
#  'The corpus centers on monetary amounts — cross-check the reporting period with timeline() before drawing conclusions.']

corpus_entities(["الاجتماع يوم الاثنين", "لا شيء جديد اليوم"]).recommendations
# ['No entities found in any document — the texts may be generic prose or mention names, places and organizations outside the built-in dictionaries; verify with analyze_entities() on individual documents.']
```

## 6. corpus_entities() vs entities() vs extract() vs cluster()

| Surface | Scope | Question |
| --- | --- | --- |
| `entities(text)` / `analyze_entities(text)` | one text | the typed spans of a single document |
| `corpus_entities(texts)` | a collection | per-document spans + corpus-wide type totals, mention ranking, dominant type, triage entry point |
| `extract(text, *kinds)` | one text | the 8 *surface* kinds (urls, emails, html, mentions, hashtags, emojis, arabizi, numbers) as disjoint records |
| `cluster(texts)` | a collection | vocabulary groups over canonical content words — thematic, not entity-aware |

Chain them: `corpus_entities()` routes, `entities()`/`extract()` inspects one
document, `redact()` scrubs, `cluster()` groups by theme, `search()` ranks
inside a route.

## 7. Validation and empty input

The same contract as the other corpus one-calls — a bare `str` is rejected,
non-`str` members raise with the index, an empty iterable is a valid zero
report:

```python
corpus_entities("نص واحد مفرد")
# InvalidTextError: corpus_entities() expects an iterable of str documents, got a single str

corpus_entities(["نص سليم", 123])
# InvalidTextError: document at index 1 is int, expected str

empty = corpus_entities([])
empty.texts_count                         # 0
empty.type_counts
# {'person': 0, 'location': 0, 'organization': 0, 'money': 0, 'date': 0, 'phone': 0}
empty.dominant_type                       # None
empty.most_entities                       # None
empty.summary()                           # 'Empty corpus.'
```

## 8. JSON serialization

```python
payload = report.to_dict()
sorted(payload)
# ['documents', 'dominant_type', 'dominant_type_count', 'evidenced', 'most_entities',
#  'recommendations', 'texts_count', 'top_entities', 'type_counts', 'unevidenced']
report.to_json()                          # JSON string, byte-identical per corpus in every process
report.documents[0].to_dict()
# {'index': 0,
#  'entities': [{'text': 'أحمد محمود', 'start': 13, 'end': 23, 'entity_type': 'person', 'confidence': 0.75},
#               {'text': 'القاهرة', 'start': 42, 'end': 49, 'entity_type': 'location', 'confidence': 0.8},
#               {'text': '10 مليون دولار', 'start': 58, 'end': 72, 'entity_type': 'money', 'confidence': 0.9}],
#  'by_type': {'person': [...], 'location': [...], 'money': [...]},
#  'entity_count': 3, 'person_count': 1, 'location_count': 1, 'organization_count': 0,
#  'money_count': 1, 'date_count': 0, 'phone_count': 0,
#  'coverage_ratio': 0.40789473684210525}
```

## 9. CLI session

```console
$ cat news.txt
اجتمع المدير أحمد محمود مع وفد المنظمة في القاهرة لمناقشة 10 مليون دولار دعم
أعلنت وزارة الصحة عن خطة طوارئ جديدة بالتعاون مع منظمة الصحة العالمية
زار الوفد القاهرة صباح أمس والتقى وزير الخارجية
استثمرت الشركة 5 مليون دولار في مشروع جديد بالدوحة
تواصل معنا على الرقم ٠٥٥٥١٢٣٤٥٦ لأي استفسار
الاجتماع الدوري يوم الاثنين القادم

$ aranorm entitiesreport -f news.txt
Documents        : 6
Dominant type    : location (3 mention(s))
Triage entry     : most entities #0
Evidenced        : 5 + 1 without entity evidence
Type totals      :
  person      : 1
  location    : 3
  organization: 2
  money       : 2
  date        : 0
  phone       : 1
Top entities     :
  القاهرة                        [location] x2 docs: [0, 2]
  أحمد محمود                     [person] x1 docs: [0]
  10 مليون دولار                 [money] x1 docs: [0]
  وزارة الصحة                    [organization] x1 docs: [1]
  منظمة الصحة العالمية           [organization] x1 docs: [1]
  5 مليون دولار                  [money] x1 docs: [3]
  الدوحة                         [location] x1 docs: [3]
  ٠٥٥٥١٢٣٤٥٦                    [phone] x1 docs: [4]
Documents        :
  #0 — 3 entity(ies): أحمد محمود [person], القاهرة [location], 10 مليون دولار [money]
  #1 — 2 entity(ies): وزارة الصحة [organization], منظمة الصحة العالمية [organization]
  #2 — 1 entity(ies): القاهرة [location]
  #3 — 2 entity(ies): 5 مليون دولار [money], الدوحة [location]
  #4 — 1 entity(ies): ٠٥٥٥١٢٣٤٥٦ [phone]
  #5 — 0 entity(ies)
Recommendations  :
  - 1 document(s) carry no entity evidence — review them individually with analyze_entities().
  - Mixed-type corpus — route documents by their type_counts, group same-theme documents with cluster(), or rank mentions with search().
Summary          : Entities: 6 text(s) — dominant type "location" (3 mention(s)); 5 with entities + 1 without entity evidence.
```

`--json` prints the full payload plus a `"texts"` echo of the input documents
(zero drift with the API). A missing file exits 1 with the reason on stderr;
blank lines are skipped.

## 10. Recipes

**Entity-routed RAG.** Bucket the corpus by entity type, then rank inside
each bucket with `search()`:

```python
from aranorm import corpus_entities, search

by_type = {}
for doc, text in zip(report.documents, corpus):
    for span in doc.entities:
        by_type.setdefault(span["entity_type"], set()).add(text)
sorted(by_type)                           # ['location', 'money', 'organization', 'person', 'phone']
locs = list(by_type["location"])
len(locs)                                 # 3

hits = search(locs, "القاهرة")
[(h.index, round(h.score, 4)) for h in hits.hits]   # [(2, 0.5232), (1, 0.4053)]
hits.matched_docs                         # 2
hits.hits[0].snippet                      # 'زار الوفد القاهرة صباح أمس والتقى وزير الخارجية'
```

**PII gate before publishing.** A person-dominant corpus is a publication
risk — the recommendation names the next tool; `redact()` scrubs the
surface kinds (`numbers`, `mentions`, `emails`, `urls`) while
`analyze_entities()` pinpoints the person spans for manual review:

```python
person_docs = [t for doc, t in zip(report.documents, corpus) if doc.person_count > 0]
person_docs                               # ['اجتمع المدير أحمد محمود مع وفد المنظمة في القاهرة لمناقشة 10 مليون دولار دعم']
```

**Knowledge-graph seed.** `top_entities` is a ready-made node table: the
`(surface, type)` pairs with their mention counts and document indices are
exactly the graph's candidate entities and their supporting documents.

**Money × period cross-check.** A money-dominant corpus should be read
against its reporting period — the recommendation routes to `timeline()`,
which builds the corpus-wide date span in one call.

## 11. Notes for AI agents

- Import once: `from aranorm import corpus_entities` — one call over any iterable of `str` documents (list, generator, file lines).
- Zero drift: the per-document fields equal `analyze_entities(doc).to_dict()` field-for-field (minus the echoed `original_text`, plus `index`); do not re-implement aggregation on top of `analyze_entities` loops — the corpus aggregates (`type_counts`, `top_entities`, `dominant_type`, `most_entities`, `evidenced`/`unevidenced`) are already computed deterministically.
- `type_counts` is in the fixed canonical type order regardless of input; `top_entities` is count-descending with first-occurrence ties. Treat `dominant_type` as a leaning, not a truth — check `dominant_type_count` and the per-type totals before acting.
- `most_entities` is an **index into the input list** (or `None` when no document carries evidence) — resolve it against `report.documents[idx]`.
- `evidenced` / `unevidenced` split on detected-span evidence: a document with zero entities is *without entity evidence*, never invented.
- A person-dominant corpus adds the `redact()` PII-scrubbing recommendation; a money-dominant corpus routes to a `timeline()` period cross-check.
- `InvalidTextError` for a bare `str` (pass a one-element list) or non-`str` members (the error names the index).
- Empty iterables are valid and produce the honest zero report (with the canonical all-zero `type_counts` skeleton); there is no exception to catch around empty input.
- `report.summary()` is a one-line deterministic description safe for logs and agent traces.
- The CLI command `aranorm entitiesreport -f FILE [--json]` routes through the same surface — JSON output equals `to_dict()` plus the `"texts"` echo.

## 12. FAQ

**Does corpus_entities() use a model?**
No. It runs the built-in rule-based NER engine (`EntityAnalyzer`, six typed detectors — person, location, organization, money, date, phone — over title markers, seed dictionaries and regex patterns) over every document — no models, no network, fully deterministic.

**Why didn't my person name show up?**
Person detection is rule-based: it matches title markers (`الوزير`, `الدكتور`, …) followed by 1–6 name tokens ending at a stop-token connective or sentence punctuation, two-or-more consecutive known personal names, and a seed dictionary. A bare name with no title and no known first name may pass undetected — extend via `entities(text, location_override=…, organization_override=…)` per document or verify with `analyze_entities()`.

**What counts toward dominant_type — spans or documents?**
Mentions. `type_counts` and `dominant_type_count` count entity mentions across the corpus; `evidenced`/`unevidenced` count documents. A few entity-heavy documents can dominate the mention totals without winning the document split — read both.

**Why is my document's dominant type not the corpus dominant?**
They are different layers: `dominant_type` on the report is the most frequent *entity type across all mentions*; the per-document counters live in `documents[i]`. Read both.

**Is the report deterministic?**
Yes — no models, no randomness; the same corpus yields byte-identical `to_json()` in every process (regression-locked under three `PYTHONHASHSEED` values).

**How does it differ from batch()?**
`batch()` normalizes and profiles each document (quality, readability, language mix) with no entity layer; `corpus_entities()` is the corpus-wide entity view over the exact entity engine.
