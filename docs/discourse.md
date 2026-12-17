# One-call discourse — `anaphora()`, `coherence()`, `rquestions()` & `quotation()`

**AraNorm v1.40.0** · `anaphora()` · `coherence()` · `rquestions()` · `quotation()` · `AnaphoraResult` · `AnaphoraMention` · `CoherenceScore` · `CoherenceBreakdown` · `RhetoricalQuestionsResult` · `RhetoricalQuestion` · `QuotationResult` · `QuotationSpan` · `analyze_anaphora()` · `analyze_coherence()` · `analyze_rquestions()` · `analyze_quotations()` · CLI `aranorm anaphora` + `aranorm coherence` + `aranorm rquestions` + `aranorm quotation`

Four questions about what holds Arabic prose *together beyond the sentence* — *"من يعود إليه الضمير؟"* ("what do the pronouns point back to?"), *"هل تترابط جمل النص أم هي متفرقة؟"* ("do the sentences hold together or fall apart?"), *"أين الاستفهام البلاغي؟"* ("where is the rhetorical questioning?") and *"من يقول ماذا، وبأي علامة اقتباس؟"* ("who is quoting what, inside which marks?") — now have one-call answers. The engines have been in AraNorm since the analysis toolkit (`AnaphoraAnalyzer`, `CoherenceAnalyzer`, `RhetoricalQuestionAnalyzer`, `QuotationAnalyzer` and the four CLI commands) — but until 1.40.0 there was no top-level one-call import. The one-call discourse surface closes that gap:

```python
from aranorm import anaphora, coherence, rquestions, quotation

refs = anaphora(text)
refs.label                 # "tightly-cohesive" / "moderate" / "loose"
refs.attached_pronouns     # AnaphoraMention records (مقالته @ 12–18)
refs.independent_pronouns  # هو، هي ...
refs.demonstratives        # هذا، هذه، تلك ...
refs.relative_references   # الذي، التي ...
refs.lexical_rementions    # content words re-mentioned across sentences
refs.reference_density     # mentions per 100 words
refs.cohesion_score        # 0.0-1.0 composite cohesion index

verdict = coherence(text)
verdict.label             # "strong" / "moderate" / "weak" / "fragmented"
verdict.score             # weighted 0.0-1.0 across four axes
verdict.breakdown         # CoherenceBreakdown per axis (value/weight/contribution)
verdict.connective_count  # discourse connectives actually present

questions = rquestions(text)
questions.label                # "interrogative-rich" / "moderate" / "plain"
questions.questions            # RhetoricalQuestion records with offsets
questions.inversion_questions  # أليس، ألم تروا، ألا ترى ...
questions.direct_questions     # هل تدري؟ ...
questions.rhetorical_markers   # من ذا، بأي معنى، كيف يمكن ...
questions.question_density     # questions per 100 words

speech = quotation(text)
speech.label           # "quoted" / "partially_quoted" / "plain"
speech.spans           # QuotationSpan records covering full environments
speech.quotation_types # {"standard_quotes": 1, "angle_quotes": 1}
speech.partial_count   # unclosed quotation environments
speech.quotation_ratio # quoted words / words
```

> **205 named public exports** · deterministic, offline · no models, no
> network, no randomness · same input → same result · typical cost < 1 ms
> for a screenful of text

**One implementation, three entry points, zero drift.** 1.40.0 routes the
`anaphora`, `coherence`, `rquestions` and `quotation` CLI handlers through
the new surfaces: the same engine objects, the same `to_dict()` JSON
contract, one place to fix.

**A real engine fix ships with the surface.** The rhetorical-question
engine confirmed the two-word inversion heads `ألم` / `ألا` only when
followed by the كان family (`ألم يكن`...), so the most common classical
rhetorical inversions — `ألم تروا`، `ألم نشرح`، `ألا ترى` — were silently
missed. Any following word now confirms `ألم` / `ألا`, while `أما` keeps
the stricter verb confirmation because it doubles as the emphasis particle
(`أما أنت` is not a question). The shadda form `كنّ` is also matched in
its cleaned form `كن` — diacritics are stripped before the comparison, so
the old literal entry could never match.

## Contents

1. [Why a discourse surface](#1-why-a-discourse-surface)
2. [Quick start](#2-quick-start)
3. [`anaphora()` — who refers to what](#3-anaphora--who-refers-to-what)
4. [`coherence()` — the four-axis verdict](#4-coherence--the-four-axis-verdict)
5. [`rquestions()` — the rhetorical interrogation](#5-rquestions--the-rhetorical-interrogation)
6. [`quotation()` — who is speaking](#6-quotation--who-is-speaking)
7. [The labels and bands](#7-the-labels-and-bands)
8. [Result records and JSON](#8-result-records-and-json)
9. [CLI: the four commands](#9-cli-the-four-commands)
10. [Errors you can get](#10-errors-you-can-get)
11. [Recipes with the rest of the toolkit](#11-recipes-with-the-rest-of-the-toolkit)
12. [For AI agents](#12-for-ai-agents)
13. [FAQ](#13-faq)

---

## 1. Why a discourse surface

Sentence-level tools tell you what one sentence does. Discourse-level
tools tell you what a *text* does: whether its pronouns chain back to real
antecedents, whether its sentences advance one topic or scatter, whether
it argues through rhetorical questions, and who is speaking inside
quotation marks. AraNorm shipped these four engines as analyzers and CLI
commands, but every caller had to import from
`aranorm.analysis.*` and remember four different module paths. Since
1.40.0 the four verbs are top-level imports, like every other one-call
surface in the library:

```python
from aranorm import anaphora, coherence, rquestions, quotation
```

All four are rule-based, fully deterministic and offline — no models, no
network, no randomness. Typical cost is sub-millisecond for a screenful of
text.

## 2. Quick start

```python
from aranorm import anaphora, coherence, rquestions, quotation

# Anaphora — pronoun chains, demonstratives, relative links:
refs = anaphora("كتب الطالبُ مقالته وهو يجتهد في هذا المقال الذي يتناول العلم، وفيه ذكر العلمَ والعلماء")
refs.label                    # 'tightly-cohesive'
refs.cohesion_score           # 0.65
refs.attached_pronouns[0].text    # 'مقالته'
refs.demonstratives[0].text       # 'هذا'
refs.relative_references[0].text  # 'الذي'
refs.lexical_rementions           # ['العلم']
refs.reference_density            # 26.6667 (mentions per 100 words)

# Coherence — the four-axis weighted verdict:
verdict = coherence("العلم نور والعلم عمل والعلم قوة. لذلك طلب العلم فريضة على كل مسلم. ومن هنا يقوم العلم بالعمل. كما أن العلم يرفع صاحب العلم فوق أقرانه. إضافة إلى ذلك، العلم يقود الأمة إلى المجد.")
verdict.label               # 'moderate'
verdict.score               # 0.6191
verdict.connective_count    # 4
verdict.axes["lexical_repeat"]  # 1.0

# Rhetorical questions — inversions confirmed by any following word (1.40.0 fix):
result = rquestions("أليس العلم نوراً؟ ألم تروا أن العمل يرفع صاحبه؟ هذا واضح.")
result.label                # 'interrogative-rich'
result.inversion_questions  # 2
result.questions[1].text    # 'ألم تروا'

# Quotation — closed and unclosed environments:
speech = quotation('قال الرئيس: "العلم نور" ثم أضاف: «والعمل قيمة»')
speech.label            # 'quoted'
len(speech.spans)       # 2
speech.quotation_types  # {'standard_quotes': 1, 'angle_quotes': 1}

# Empty input is valid, not an error:
anaphora("").label      # 'loose'
coherence("").label     # 'fragmented'
rquestions("").label    # 'plain'
quotation("").label     # 'plain'
```

Every value above is a real execution output against 1.40.0, captured
before being written here.

## 3. `anaphora()` — who refers to what

`anaphora(text)` returns an `AnaphoraResult` with four offset-addressable
mention lists and a composite cohesion score:

- **`attached_pronouns`** — clitic pronouns glued to nouns/verbs
  (`مقالته`, `وفيه`), classified by person/gender/number
  (`attached_pronoun_masculine-singular` ...).
- **`independent_pronouns`** — standalone pronouns (`هو`, `هي`, `هم`).
- **`demonstratives`** — pointing references (`هذا`, `هذه`, `تلك`).
- **`relative_references`** — relative links (`الذي`, `التي`).
- **`lexical_rementions`** — content words re-mentioned in two or more
  sentences (lexical cohesion).
- **`reference_density`** — total mentions per 100 words.
- **`cohesion_score`** — 0.0-1.0 composite of variety and coverage.

For every mention, `text[mention.start:mention.end] == mention.text`
holds — spans slice the real source text, diacritics included.

## 4. `coherence()` — the four-axis verdict

`coherence(text)` returns a `CoherenceScore` whose `score` is the weighted
sum of four axis values (each 0.0-1.0):

| Axis | Weight | What it measures |
| --- | --- | --- |
| `lexical_repeat` | 0.35 | share of adjacent sentence pairs whose content vocabularies touch |
| `connectors` | 0.25 | discourse-connective density (saturates at 0.25 per content word) |
| `sentence_balance` | 0.15 | 1 − normalized length variation across sentences |
| `topic_consistency` | 0.25 | share of content words occurring in more than one sentence |

The `breakdown` list records each axis' value, weight and contribution, so
a low verdict always shows *which* axis dragged it down:

```python
verdict = coherence("ذهب الولد إلى السوق. السماء زرقاء اليوم. الكتاب على الطاولة.")
verdict.label          # 'weak'
verdict.score          # 0.3359
verdict.connective_count  # 2
verdict.axes["topic_consistency"]  # 0.0 — three unrelated topics
```

A genuinely unified text lands in `moderate` (≥ 0.5); `strong` (≥ 0.7)
needs high lexical repeat *and* dense connectives *and* consistent topic
vocabulary at once — deliberately rare in natural prose.

## 5. `rquestions()` — the rhetorical interrogation

`rquestions(text)` returns a `RhetoricalQuestionsResult` with three
question families:

- **`inversion`** — assertive inversions: `أليس`، `ألست`، `أليست` singles
  and the two-word heads `ألم` / `ألا` / `أما` confirmed by the following
  word. Since 1.40.0 any following word confirms `ألم` / `ألا`:

  ```python
  result = rquestions("أليس الوقت قد حان؟ ألم نقل لكم؟ هل تدري؟")
  result.inversion_questions  # 2  (أليس + ألم نقل — before 1.40.0: 1)
  result.direct_questions     # 1  (هل)
  result.question_density     # 33.3333
  ```

- **`direct`** — neutral interrogative particles closed with `؟`
  (`هل تدري؟`, `أتدري ما يحدث؟`).
- **`marker`** — discourse markers of rhetorical questioning
  (`من ذا`, `بأي معنى`, `كيف يمكن`, `أفلا` ...).

`question_density` is questions per 100 words; the label bands are
`interrogative-rich` / `moderate` / `plain`.

## 6. `quotation()` — who is speaking

`quotation(text)` returns a `QuotationResult` locating quotation
environments across the recognized families:

```python
speech = quotation('قال الرئيس: "العلم نور" ثم أضاف: «والعمل قيمة»')
speech.label           # 'quoted'
speech.quotation_ratio # 0.5
speech.spans[0]        # QuotationSpan(text='"العلم نور"', category='standard_quotes', start=12, end=23)
speech.spans[1]        # QuotationSpan(text='«والعمل قيمة»', category='angle_quotes', start=33, end=46)
```

Unclosed environments are counted, not silently dropped:

```python
speech = quotation('قال: "العلم نور وما زال')
speech.label          # 'partially_quoted'
speech.partial_count  # 1
speech.spans          # []
```

Labels: `quoted` (closed environments present), `partially_quoted` (only
unclosed ones found), `plain` (none).

## 7. The labels and bands

| Function | Label band | Meaning |
| --- | --- | --- |
| `anaphora()` | `tightly-cohesive` | dense, varied reference chains |
| | `moderate` | ordinary cohesion |
| | `loose` | few or no references (also: empty input) |
| `coherence()` | `strong` (≥ 0.7) | all four axes high at once |
| | `moderate` (≥ 0.5) | unified text |
| | `weak` (≥ 0.3) | drifting |
| | `fragmented` | scattered or empty |
| `rquestions()` | `interrogative-rich` | high question density |
| | `moderate` | some questioning |
| | `plain` | no questions (also: empty input) |
| `quotation()` | `quoted` | closed environments present |
| | `partially_quoted` | only unclosed ones |
| | `plain` | none (also: empty input) |

## 8. Result records and JSON

Each result is a dataclass with `to_dict()` and `to_json()`. The dict keys
are exactly the CLI `--json` keys:

```python
import json
payload = json.loads(rquestions("أليس العلم نوراً؟ ألم تروا أن العمل يرفع صاحبه؟ هذا واضح.").to_json())
payload["questions"][1]
# {'text': 'ألم تروا', 'question_type': 'inversion', 'start': 18, 'end': 26}
```

Record attributes keep full float precision; `to_dict()`/CLI JSON round to
4 decimals (`cohesion_score` 0.65, `reference_density` 26.6667,
`question_density` 18.1818, `quotation_ratio` 0.5, `score` 0.6191).

## 9. CLI: the four commands

The four commands accept `[text?] [-f FILE] [--json]` (stdin fallback):

```console
$ aranorm anaphora "كتب الطالبُ مقالته وهو يجتهد في هذا المقال الذي يتناول العلم، وفيه ذكر العلمَ والعلماء"
Text         : مقالته
Label        : tightly-cohesive
Attached     : 2   Independent  : 0   Demonstrative: 1   Relative     : 1
Re-mentions  : 1  |  Cohesion     : 0.6500  |  Density      : 26.6667 per 100 words
Words        : 15  |  Sentences  : 2
Re-mentioned : العلم

$ aranorm rquestions "أليس العلم نوراً؟ ألم تروا أن العمل يرفع صاحبه؟ هذا واضح."
Text         : أليس
Questions    : 2 (interrogative-rich)
Inversion    : 2   Direct       : 0   Markers      : 0
Density      : 18.1818 per 100 words
  [inversion] أليس (0:4)
  [inversion] ألم تروا (18:26)

$ aranorm coherence "العلم نور والعلم عمل والعلم قوة. لذلك طلب العلم فريضة على كل مسلم. ومن هنا يقوم العلم بالعمل. كما أن العلم يرفع صاحب العلم فوق أقرانه. إضافة إلى ذلك، العلم يقود الأمة إلى المجد."
Text       : العلم نور والعلم عمل والعلم قوة. لذلك طلب العلم فريضة على كل مسلم. ومن هنا يقوم 
Score      : 0.6191 (moderate)
Sentences  : 5
Connectives: 4

Axis breakdown:
  lexical_repeat       1.0000 (weight 0.35)
  connectors           0.5000 (weight 0.25)
  sentence_balance     0.8938 (weight 0.15)
  topic_consistency    0.0400 (weight 0.25)

$ aranorm quotation 'قال الرئيس: "العلم نور" ثم أضاف: «والعمل قيمة»'
Words        : 8
Quotation    : 0.5000 (quoted)
Types        : standard_quotes=1, angle_quotes=1
Partial      : 0
  standard_quotes  '"العلم نور"'
  angle_quotes     '«والعمل قيمة»'
```

Every captured output above is byte-identical to a real 1.40.0 execution.

## 10. Errors you can get

- Non-`str` input raises `InvalidTextError` (`anaphora(12345)`).
- Empty / whitespace-only input is **valid** for all four functions —
  `loose` / `fragmented` (score 0.0) / `plain` / `plain`.
- `--file` pointing at a missing path prints
  `Error: file not found: <path>` and returns exit code 1.

## 11. Recipes with the rest of the toolkit

```python
from aranorm import anaphora, coherence, rquestions, quotation, style, fillers

# Editorial gate: coherence + fillers together catch rambling drafts
verdict = coherence(draft)
noise = fillers(draft)
if verdict.label in ("weak", "fragmented") and noise.label != "clean":
    ...  # send to rewrite

# Interview mining: who said what
speech = quotation(transcript)
refs = anaphora(speech.spans[0].text)  # follow the pronouns inside the quote

# Persuasion fingerprint: rhetorical questioning + register
result = rquestions(op_ed)
tone = style(op_ed)
print(result.label, tone.label)
```

## 12. For AI agents

- **Import once, call directly**: `from aranorm import anaphora,
  coherence, rquestions, quotation` — no deep imports, no configuration.
- **Offsets are addressable**: for `anaphora()`, `rquestions()` and
  `quotation()`, `text[span.start:span.end] == span.text` for every
  record — safe to quote in UIs, diffs and highlighters.
- **Deterministic**: same input → same result, across processes; safe to
  snapshot in tests.
- **JSON contract**: `result.to_dict()` keys are exactly the CLI
  `--json` keys; `result.to_json()` is ready to embed in agent responses.
- **CLI parity**: `aranorm anaphora|coherence|rquestions|quotation [text?] [-f FILE] [--json]`.
- **Empty input is valid**, never an exception: `loose` / `fragmented` /
  `plain` / `plain`.

## 13. FAQ

**Q: Do the four functions need models or network access?**
No. All four are rule engines over lexicons and structural patterns, fully
offline and deterministic.

**Q: Why didn't ألم تروا match before 1.40.0?**
The two-word inversion heads `ألم` / `ألا` were confirmed only by the كان
family (`ألم يكن`), so every other following verb (`ألم تروا`, `ألم
نشرح`) fell through. Any following word now confirms them; `أما` stays
strict because `أما أنت` is the emphasis particle, not a question.

**Q: Why can't I get a `strong` coherence verdict easily?**
`strong` needs all four axes high simultaneously: adjacent sentences
sharing vocabulary, dense connectives, balanced lengths and one recurring
topic. Natural prose rarely maximizes all four — `moderate` is the honest
verdict for a genuinely unified text.

**Q: What is the difference between `anaphora()` and `pronouns` CLI?**
The `pronouns` command counts pronoun occurrences (morphological view);
`anaphora()` maps *reference* mentions across sentences and scores
cohesion (discourse view).

**Q: Are the densities raw or rounded?**
Record attributes keep full float precision; `to_dict()`/CLI JSON round to
4 decimals.

**Q: Does `quotation()` understand nested quotes?**
Each recognized environment is reported as one span with its category;
unclosed environments are counted in `partial_count` rather than dropped.
