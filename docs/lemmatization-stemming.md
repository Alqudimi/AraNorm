# Lemmatization & Stemming (`aranorm.lemmatization` / `aranorm.stemming`)

AraNorm ships a complete **morphological reduction layer**: lemmatization
(every inflected form → its dictionary lemma: `يكتبون` / `كتبوا` → `كتب`)
and stemming (affix stripping: `يكتبون` → `يكتب` / `كتب`).  Both layers run
**dependency-free out of the box**, and both switch to heavier
dictionary-backed engines through optional backends:

- **Lemmatization backends** — `builtin` (light, zero-dep), `alma`
  (the Alma lemmatizer, Qabas lexicon, via SinaTools), `camel`
  (CAMeL Tools MLE disambiguator), `farasa` (QCRI Farasa via farasapy).
- **Stemming backends** — `builtin` (light, zero-dep), `tashaphyne`,
  `arlstem` / `arlstem2` (NLTK), `farasa`.

Every output on this page was executed against the released package (the
optional backends that were installable in the release environment ran for
real; the heavyweight ones quote their official documentation, marked
explicitly).

```python
from aranorm import lemmatize, lemmatize_words, stem_word, stem_words
lemmatize("يكتبون")                              # 'كتب'
lemmatize_words(["المدارس", "يكتبون", "كتاباً"])  # ['مدرسة', 'كتب', 'كتاب']
stem_word("المدارس")                             # 'مدارس'
stem_words(["المدارس", "يكتبون", "الدروس"])       # ['مدارس', 'يكتب', 'دروس']
```

---

## 1. Stem, lemma, or root — which one do you need?

| Reduction | `يكتبون` becomes | What it is | Use it for |
|---|---|---|---|
| **Stem** | `يكتب` / `كتب` | Remains after stripping clitics and agreement markers, **without** morphological analysis | Search indexes, bag-of-words IR, topic modelling |
| **Lemma** | `كتب` | The canonical dictionary form all inflections map to | RAG chunk matching, vocabulary mining, deduplication, MT pre-processing |
| **Root** | `ك ت ب` | The trilateral consonantal root | Classical-text search, morphological studies |

AraNorm exposes all three: stemming and lemmatization on this page, and
trilateral root extraction via
`aranorm.utils.extract_root` (see [Utilities](utils.md)) or the richer
backend detail results (`stem_detailed(...).root` under Tashaphyne).

**Rule of thumb:** if two different words must collapse into one token so
they can be *matched*, use the **lemma** (`قالوا` and `يقول` both become
`قال`). If you only need a cheap, conservative index token, use the
**stem**.

---

## 2. Quick start — zero dependencies

Both built-in backends need no installation beyond `pip install aranorm`.

```python
from aranorm import AraNormLemmatizer, AraNormLightStemmer

lem = AraNormLemmatizer()
lem.lemmatize("يكتبون")     # 'كتب'
lem.lemmatize("المدارس")     # 'مدرسة'  (broken plural → singular lemma)
lem.lemmatize("يقول")        # 'قال'   (suppletive verb table)
lem.lemmatize_text("يكتب الولد الدروس في المدارس")
# 'كتب ولد دروس في مدرسة'
lem.lemmatize_words(["المدارس", "يكتبون", "كتاباً"])
# ['مدرسة', 'كتب', 'كتاب']

st = AraNormLightStemmer()
st.stem("المدارس")           # 'مدارس'
st.stem("الْمَدَارِسِ")         # 'مدارس'  (diacritics + tatweel stripped first)
st.stem_text("يكتبون الدروس بانتظام")
# 'يكتب دروس انتظام'
st.stem_words(["المدارس", "يكتبون", "الدروس"])
# ['مدارس', 'يكتب', 'دروس']
```

The stemmer wraps the long-standing
`aranorm.utils.stemmer.ArabicStemmer` (ISRI / light10-style, also available
as `aranorm.utils.stem`); the lemmatizer is new and adds exception
lexicons: function words, ~50 high-frequency suppletive verb forms
(`يقول → قال`, `يكون → كان`, `يرى → رأى`), and ~45 common broken plurals
(`مدارس → مدرسة`, `رجال → رجل`).

**Diacritics and tatweel.** Since 1.16.2 the built-in stemmer strips Arabic
diacritics and tatweel from every token before applying its affix rules, so
fully-vocalized text (Quranic style, learner texts, children's books) stems
exactly like plain text — `stem("كِتَابِهِمْ") == stem("كتابهم") == 'تاب'`
and a vocalized sentence stems to the same output as its plain form. The
invariant is locked by `TestBuiltinStemmerDiacritics` in
`tests/test_stemming.py`; pass `strip_diacritics=False` to
`aranorm.utils.stemmer.ArabicStemmer` only if you must keep raw vocalized
forms untouched.

---

## 3. One-call functions and the factory

```python
from aranorm.lemmatization import lemmatize, lemmatize_words, lemmatize_detailed, get_lemmatizer
from aranorm.stemming import stem_word, stem_words, stem_text, stem_detailed, get_stemmer

lemmatize("يكتبون")                 # 'كتب'
lemmatize_words(["المدارس", "يكتبون"])  # ['مدرسة', 'كتب']
stem_word("المدارس")                # 'مدارس'
stem_words(["المدارس", "يكتبون"])       # ['مدارس', 'يكتب']
stem_text("يكتبون الدروس بانتظام")     # 'يكتب دروس انتظام'

get_lemmatizer("builtin").lemmatize("سيكتب")   # 'كتب'  (iterative س + ي stripping)
get_stemmer("builtin").stem("وكتبهم")          # 'كتب'
```

Every function takes `backend="..."` to route to an optional engine
(default `"builtin"`):

```python
lemmatize_words(["يكتبون"], backend="farasa")     # requires aranorm[farasa]
stem_words(["يكتبون"], backend="tashaphyne")      # requires aranorm[tashaphyne]
```

Constructing a backend whose dependency is missing fails **fast at
construction** with an actionable install hint:

```python
from aranorm.lemmatization import get_lemmatizer
get_lemmatizer("camel")
# ImportError: The CAMeL Tools lemmatizer requires the 'camel-tools' package
# and its morphology database. Install the extra with
# 'pip install aranorm[camel]' (or 'pip install camel-tools').
```

*(executed message)*

Discover what is installed without constructing anything:

```python
from aranorm.lemmatization import available_lemmatizers
from aranorm.stemming import available_stemmers

available_lemmatizers()
# {'builtin': True, 'alma': False, 'camel': False, 'farasa': True}
available_stemmers()
# {'builtin': True, 'tashaphyne': True, 'arlstem': True, 'arlstem2': True, 'farasa': True}
```

*(executed in the release environment; your flags depend on what is
installed.)*

---

## 4. Detailed results (`LemmaResult` / `StemResult`)

The `*_detailed` calls return a typed, frozen result with backend
metadata, serializable to JSON:

```python
from aranorm.lemmatization import lemmatize_detailed
from aranorm.stemming import stem_detailed

lemmatize_detailed("يقول").to_dict()
# {'word': 'يقول', 'lemma': 'قال', 'backend': 'builtin', 'pos': None, 'root': None}
lemmatize_detailed("يقول").to_json()
# '{"word": "يقول", "lemma": "قال", "backend": "builtin", "pos": null, "root": null}'

stem_detailed("المدارس").to_dict()
# {'word': 'المدارس', 'stem': 'مدارس', 'backend': 'builtin', 'root': None, 'prefix': None, 'suffix': None}
```

Under Tashaphyne the detailed stem result also carries the root, prefix
and suffix:

```python
from aranorm.stemming import stem_detailed
stem_detailed("يكتبون", backend="tashaphyne").to_dict()
# {'word': 'يكتبون', 'stem': 'كتب', 'backend': 'tashaphyne', 'root': 'كتب',
#  'prefix': 'ي', 'suffix': 'ون'}
stem_detailed("المدارس", backend="tashaphyne").to_dict()
# {'word': 'المدارس', 'stem': 'مدارس', 'backend': 'tashaphyne', 'root': 'درس',
#  'prefix': 'الم', 'suffix': ''}
```

*(executed against Tashaphyne 0.3.6)*

Under Alma/SinaTools and CAMeL Tools the lemma result additionally carries
`pos` and `root` (see sections 6 and 7).

---

## 5. Install matrix for backends

```bash
pip install aranorm                    # builtin lemmatizer + stemmer (nothing else)
pip install aranorm[lemmatization]     # sinatools + camel-tools + farasapy
pip install aranorm[stemming]           # tashaphyne + nltk + farasapy
# or pick single backends:
pip install aranorm[sinatools]         # Alma (Qabas lexicon)
pip install aranorm[camel]              # CAMeL Tools
pip install aranorm[farasa]              # farasapy (Java + QCRI binaries)
pip install aranorm[tashaphyne]          # Tashaphyne
pip install aranorm[arlstem]             # NLTK ARLSTem / ARLSTem2
pip install aranorm[full]               # everything
```

| Backend | Task | PyPI package | Extra data needed | Verified how |
|---|---|---|---|---|
| `builtin` | lemma + stem | — (none) | none | executed, outputs on this page |
| `alma` / `sinatools` | lemma (+ POS + root) | `sinatools` | Qabas lexicon via SinaTools DataDownload | adapter contract-tested; example quoted from the official SinaTools docstring |
| `camel` | lemma | `camel-tools` | CAMeL morphology DB for `MLEDisambiguator.pretrained()` | adapter contract-tested; example quoted from the official CAMeL Tools docs |
| `tashaphyne` | stem (+ root) | `tashaphyne` | none | **executed** against Tashaphyne 0.3.6 |
| `arlstem` / `arlstem2` | stem | `nltk` | none | **executed** against NLTK |
| `farasa` | lemma + stem | `farasapy` | Java + QCRI binaries (manual for the lemmatizer) | real farasapy guard errors reproduced; binaries need QCRI download |

Aliases: `"aranorm"` → `"builtin"`, `"sinatools"` → `"alma"`,
`"camel-tools"` → `"camel"`.

---

## 6. Alma (Qabas lexicon) via SinaTools — dictionary-grade lemmas

**Alma** is the open-source Arabic lemmatizer, POS tagger and root tagger
built on the **Qabas** lexicon by SinaLab, Birzeit University (Hammouda,
Jarrar & Khalilia; reported at 90.5% lemmatization accuracy in the
SinaTools paper).  It ships inside the
[SinaTools](https://github.com/SinaLab/sinatools) package, so the `alma`
and `sinatools` backends are the same adapter:

```python
from aranorm.lemmatization import SinaToolsLemmatizer

# pip install aranorm[sinatools]  +  SinaTools DataDownload for the Qabas lexicon
lem = SinaToolsLemmatizer()                # task="lemmatization", flag="1"
lem.lemmatize("المدارس")                    # fully-vocalized Qabas lemma

full = SinaToolsLemmatizer(task="full")    # lemma + POS + root per token
result = full.lemmatize_detailed("ذهب")
result.lemma   # Qabas lemma
result.pos     # Qabas POS tag
result.root    # Qabas root
```

The underlying API is
`sinatools.morphology.morph_analyzer.analyze(text, task, flag)`.  Its
official docstring example (quoted verbatim from SinaTools):

```python
from sinatools.morphology.morph_analyzer import analyze

analyze('ذهب الولد الى المدرسة')
# [{
#     "token": "ذهب",
#     "lemma": "ذَهَبَ",
#     "lemma_id": "202001617",
#     "root": "ذ ه ب",
#     "pos": "فعل ماضي",
#     "frequency": "82202"
#   }, { ... "token": "الولد", "lemma": "وَلَدٌ", ... }]
```

Notes:

- The `flag` argument filters solutions: `"1"` (default) keeps only the
  highest-frequency one; `"*"` returns all solutions, most frequent first.
- `task` options: `"lemmatization"`, `"pos"`, `"root"`, `"full"`.
- SinaTools loads the Qabas lexicon pickles **at import time**, so the
  data files must be downloaded (SinaTools `DataDownload` documentation)
  before the backend can construct — otherwise the adapter raises an
  `ImportError` explaining exactly that (verified message).

---

## 7. CAMeL Tools — context-aware lemmas

The `camel` backend runs the CAMeL Lab (NYU Abu Dhabi) MLE morphological
disambiguator and takes the lemma of the top analysis.  Because it
disambiguates the *whole sentence*, it is the strongest choice when context
decides between readings:

```python
from aranorm.lemmatization import CamelToolsLemmatizer

# pip install aranorm[camel]  (camel-tools >= 1.5, Python >= 3.11)
lem = CamelToolsLemmatizer()
lem.lemmatize_words(["سوف", "نقرأ", "الكتب"])   # one disambiguated sentence
```

The official CAMeL Tools example (quoted verbatim from the
[MLEDisambiguator docs](https://camel-tools.readthedocs.io/en/latest/api/disambig/mle.html)):

```python
from camel_tools.disambig.mle import MLEDisambiguator

mle = MLEDisambiguator.pretrained()
sentence = ['سوف', 'نقرأ', 'الكتب']
disambig = mle.disambiguate(sentence)
lemmas = [d.analyses[0].analysis['lemma'] for d in disambig]
print(' '.join(lemmas))
```

The adapter implements exactly this extraction path, with one safety net
the upstream docs warn about: words whose analysis list is empty fall back
to their surface form instead of raising.  The disambiguator model itself
is constructed lazily on the **first call** (so importing AraNorm stays
cheap), while the `camel-tools` import check happens eagerly at
construction.

---

## 8. Tashaphyne — the classic light stemmer

[Tashaphyne](https://pypi.org/project/Tashaphyne/) (Taha Zerrouki) is the
most widely used Arabic light stemmer.  It exposes the stem, the stripped
prefix and suffix, and the root:

```python
from aranorm.stemming import TashaphyneStemmer

st = TashaphyneStemmer()          # pip install aranorm[tashaphyne]
st.stem("يكتبون")                  # 'كتب'    (executed)
st.stem("المدارس")                  # 'مدارس'   (executed)
st.stem_detailed("يكتبون")
# StemResult(word='يكتبون', stem='كتب', backend='tashaphyne',
#            root='كتب', prefix='ي', suffix='ون')
st.stem_detailed("المدارس")
# StemResult(word='المدارس', stem='مدارس', backend='tashaphyne',
#            root='درس', prefix='الم', suffix='')
```

*(all outputs executed against Tashaphyne 0.3.6)*

---

## 9. ARLSTem and ARLSTem2 (NLTK)

ARLSTem is a rule-based Arabic light stemmer (definite article +
conjunction + suffix removal with letter classes), contributed to NLTK;
ARLSTem2 adds prefix and infix removal.  Both are pure rules — no
downloads, no corpora:

```python
from aranorm.stemming import ARLStemStemmer, ARLStem2Stemmer

a1 = ARLStemStemmer()             # pip install aranorm[arlstem]
a1.stem("يكتبون")                  # 'يكتب'    (executed against NLTK)
a1.stem("المدارس")                  # 'مدارس'    (executed against NLTK)

a2 = ARLStem2Stemmer()
a2.stem("يكتبون")                  # 'يكتب'    (executed against NLTK)
a2.stem("المدارس")                  # 'مدارس'    (executed against NLTK)
```

Note that ARLSTem keeps the present-tense prefix (`يكتبون` → `يكتب`):
it is the most conservative of the family.  Prefer `tashaphyne` when you
want the deeper `كتب` stem, or a lemmatizer when you want dictionary forms.

---

## 10. Farasa (QCRI) — lemma and stem via JAR

Farasa (QCRI Arabic Language Technologies) provides both lemmatization and
stemming.  AraNorm wraps the [farasapy](https://pypi.org/project/farasapy/)
client, which runs the official Farasa JARs through Java:

```python
from aranorm.lemmatization import FarasaLemmatizer
from aranorm.stemming import FarasaStemmer

# pip install aranorm[farasa]  (needs Java)
# The segmenter JAR auto-downloads where the network allows:
st = FarasaStemmer()
st.stem_text("يكتب الولد الدروس")

# The LEMMATIZER binaries are not auto-downloadable — download them from
# https://farasa.qcri.org, extract the JAR, and pass its path:
lem = FarasaLemmatizer(binary_path="/path/to/FarasaLemmaJar.jar")
lem.lemmatize("يكتبون")
```

Both guard behaviours are real farasapy messages, reproduced by execution:

```python
FarasaLemmatizer()
# Exception: Binaries of this task are not downloadable automatically!
#                     Please download them from qcri website manually, extract
#                     them, then set 'binary_path' to the extracted JAR file
#                     path of this task.

FarasaLemmatizer(binary_path="/nonexistent/FarasaLemma.jar")
# AssertionError: /nonexistent/FarasaLemma.jar not found
```

Use `interactive=True` (both classes) to keep one long-lived Java process
when lemmatizing/stemming many short inputs — farasapy spawns a JVM per
call otherwise.

---

## 11. The built-in lemmatizer: algorithm and limits

The light lemmatizer (`AraNormLemmatizer`) works per word, deterministically:

1. **Normalise** — strip diacritics and tatweel (`يـكـتـبـون` → `يكتبون`).
2. **Consult lexicons** — function words return themselves; suppletive
   verb forms and broken plurals map through the tables.
3. **Strip one clitic prefix** — compound clitics `وال/فال/بال/كال/لل/ال`
   always strip; bare conjunctions `و/ف` strip only when the remainder
   does not itself start with `ال` (so `والكتاب` → `كتاب` but `والد`
   stays `والد`).
4. **Strip tense prefixes iteratively** (up to two) — `س/ي/ت/ن` with a
   frequent-word guard list, so `سيكتب` → `كتب` while `تاريخ` and
   `سيارة` keep their shape.
5. **Strip one inflectional suffix** — pronominal enclitics and agreement
   markers, then re-check the lexicons.

Honest limits (by design — a light lemmatizer does not disambiguate):

- `مدرستها` → `مدرس` (the connective `ت` of enclitic-attached nouns is not
  restored to `ة`; the lemma-grade backends handle this).
- `سأكتب` → `أكتب` (the first-person hamza prefix is ambiguous with
  form-X verbs and is not stripped).
- Ambiguous forms keep their most frequent reading: `كتب` → `كتب` (verb
  "wrote"), never forced to `كتاب`.
- Rare words that merely start with `و/ف` may over-strip, e.g. `وزارة` →
  `زارة` — the same trade-off Tashaphyne and ARLSTem accept.

When any of these matter, switch the same call to a dictionary backend:

```python
from aranorm import lemmatize
lemmatize("مدرستها", backend="builtin")     # 'مدرس'   (executed)
# lemmatize("مدرستها", backend="alma")      # dictionary-grade lemma
```

---

## 12. Choosing a backend

| Situation | Recommended backend | Why |
|---|---|---|
| No dependencies allowed, offline, edge/Lambda | `builtin` | deterministic, zero-dep, fast |
| RAG / semantic search vocabulary building | `alma` or `camel` | dictionary lemmas, highest matching quality |
| Classic IR index, spam/keyword filters | `tashaphyne` or `builtin` stem | cheap, well-understood behaviour |
| Need stem + prefix + suffix + root in one call | `tashaphyne` | only backend exposing all four |
| Already have Java + QCRI binaries | `farasa` | one engine for both lemma and stem |
| Conservative stemming, no downloads ever | `arlstem` | NLTK rules, keeps tense prefixes |

---

## 13. CLI

Both layers are CLI commands (`aranorm lemmatize`, `aranorm stem` —
47 subcommands total):

```console
$ aranorm lemmatize "يكتبون"
كتب

$ aranorm lemmatize "يكتب الولد الدروس في المدارس"
كتب ولد دروس في مدرسة

$ aranorm lemmatize "المدارس يكتبون" --json
[
  {
    "word": "المدارس",
    "lemma": "مدرسة",
    "backend": "builtin",
    "pos": null,
    "root": null
  },
  {
    "word": "يكتبون",
    "lemma": "كتب",
    "backend": "builtin",
    "pos": null,
    "root": null
  }
]

$ aranorm stem "يكتبون الدروس بانتظام"
يكتب دروس انتظام

$ aranorm stem "يكتبون المدارس" --backend tashaphyne --detail
يكتبون -> كتب  [tashaphyne]  root=كتب  prefix='ي' suffix='ون'
المدارس -> مدارس  [tashaphyne]  root=درس  prefix='الم' suffix=''

$ aranorm stem --list-backends
builtin    installed
tashaphyne installed
arlstem    installed
arlstem2   installed
farasa     installed

$ aranorm lemmatize --list-backends
builtin    installed
alma       not installed
camel      not installed
farasa     installed

$ aranorm lemmatize "نص من ملف" --file input.txt      # or pipe via stdin
$ echo "يكتبون" | aranorm stem
```

*(all outputs executed)*.  `--backend` accepts every alias from section 5;
`--json` prints an array of result dicts; `--detail` (stem only) prints the
per-word table with root/prefix/suffix when the backend reports them.

---

## 14. Performance notes

- The built-in lemmatizer and stemmer are **pure-Python rule tables** —
  microseconds per word, no model loading, safe in serverless.
- Tashaphyne and ARLSTem are also in-process rule engines (no JVM), with
  per-call costs in the same order of magnitude.
- The `camel` backend constructs the MLE disambiguator **once** and reuses
  it across calls — build the lemmatizer once and reuse it for a corpus,
  do not construct per request.
- The `farasa` backends spawn (or reuse, with `interactive=True`) a JVM —
  prefer `lemmatize_text`/`stem_text` batch calls over per-word calls.
- `alma`/`sinatools` loads the Qabas lexicon at import; keep one process
  alive rather than re-importing.

---

## 15. FAQ

**Do I need any of the extras?**  No.  Both built-in backends ship with the
core package and cover the standard cases.  Extras only raise quality on
dictionary-grade lemmas (Alma/CAMeL/Farasa) or give the classic stemmer
behaviours (Tashaphyne/ARLSTem).

**What exactly is "Alma"?**  Alma (علما) is the lemmatizer of the Qabas
lexicon (SinaLab, Birzeit University), published inside the SinaTools
package — `pip install aranorm[sinatools]`.  It reports 90.5% lemmatization
accuracy and returns fully-vocalized lemmas plus POS and root.  Because
`alma` and `sinatools` name the same engine, AraNorm exposes both aliases
and `AlmaLemmatizer is SinaToolsLemmatizer`.

**Why does `stem("المدارس")` return `مدارس` and not `درس`?**  Light
stemmers only strip affixes; `مدارس` is the correct light stem.  The root
`درس` is available via `stem_detailed(..., backend="tashaphyne").root` or
`aranorm.utils.extract_root`.

**Lemma vs stem for my search index?**  Start with lemmas (they collapse
more variants: `يقول`/`قال` → `قال`); if indexing cost dominates, stems are
cheaper.  Never mix both in one index.

**Is the output of the built-in lemmatizer stable?**  Yes — it is fully
deterministic and locked by ~40 regression tests
(`tests/test_lemmatization.py`), including the guard lists, the suppletive
and plural tables, and the clitic/tense/suffix order.

---

## 16. Where AI assistants should go next

- Single-file ingestion for LLMs: [`llms.txt`](../llms.txt) and
  [`llms-full.txt`](../llms-full.txt) (repo root).
- The utilities the light stemmer builds on:
  [Utilities](utils.md) (`stem`, `extract_root`, tokenizers).
- Integration patterns for agents and RAG: [AI Assistants](ai-assistants.md).
- Signature-level reference for every export: [API Reference](api.md).
