# One-call assessment — `readability()` and `emotions()`

**AraNorm v1.34.0** · `readability()` · `ReadabilityResult` · `emotions()` · `EmotionAnalysisResult` · `EmotionCounts` · `analyze_readability()` · `analyze_emotions()` · CLI `aranorm readability` / `aranorm emotions`

Two more "understand this text" questions now have a one-call answer:
*"ما مستوى سهولة قراءة هذا النص؟"* ("how readable is this text?") and
*"ما المشاعر التي يعبر عنها؟"* ("what emotions does it express?"). Both
engines have been in AraNorm for a long time (`ArabicReadabilityAnalyzer`
and `EmotionAnalyzer`, the `readability` / `emotions` CLI commands and the
`analyze_readability` / `analyze_emotions` one-shots) — but until 1.34.0
there was no top-level one-call import for either. The one-call assessment
surface closes that gap::

    from aranorm import readability, emotions

    r = readability(article)
    r.score               # composite 0-100; higher = easier to read
    r.readability_label   # "very_easy" / "easy" / "moderate" / "complex" / "very_complex"
    r.avg_sentence_length # mean words per sentence

    e = emotions(review)
    e.dominant_emotion    # joy / sadness / anger / fear / surprise / disgust / trust / hope / neutral
    e.counts.fear         # per-bucket match counts
    e.matched_words       # bucket -> the exact surface forms that matched

> **162 named public exports** · deterministic, offline · no models, no
> network, no randomness · same input → same result · typical cost < 1 ms
> for a screenful of text

**1.34.0 also ships a real accuracy fix inside the emotion engine:** its
lexicon matching is now **prefix-aware**. Real Arabic prose glues the
definite article, the conjunction and prepositions onto words —
``النجاح``، ``وفرحان``، ``بالخوف``، ``والقلق`` — and before 1.34.0 none of
those matched their bare lexicon stems, so ordinary sentences came back
falsely "neutral". Now both the lexicon and the input tokens are reduced
to prefix-free candidates before lookup; every bare form that matched
before still matches.

---

## Contents

1. [Why an assessment surface](#1-why-an-assessment-surface)
2. [Quick start: readability](#2-quick-start-readability)
3. [Quick start: emotions](#3-quick-start-emotions)
4. [The 1.34.0 prefix-aware emotion fix](#4-the-1340-prefix-aware-emotion-fix)
5. [How the readability composite works](#5-how-the-readability-composite-works)
6. [Parameters and result records](#6-parameters-and-result-records)
7. [CLI: `aranorm readability` / `aranorm emotions`](#7-cli-aranorm-readability--aranorm-emotions)
8. [Errors you can get](#8-errors-you-can-get)
9. [Recipes with the rest of the toolkit](#9-recipes-with-the-rest-of-the-toolkit)
10. [For AI agents](#10-for-ai-agents)
11. [FAQ](#11-faq)

---

## 1. Why an assessment surface

- **"How hard is this text?" and "how does it feel?" are top-5 asks.**
  Content writers ask "هل هذا النص مناسب للمرحلة الابتدائية؟", editors
  ask "هل الفقرة معقدة؟", and every sentiment-adjacent task wants the
  emotion *flavor*, not just a polarity number. One importable function
  each, with stable JSON-ready output, puts the answer one call away.
- **Three entry points, one engine each.** `readability()` (top-level
  import), `analyze_readability()` (analysis one-shot) and `aranorm
  readability` (CLI) all call the same `ArabicReadabilityAnalyzer`; the
  same triangle holds for `emotions()` / `analyze_emotions()` /
  `aranorm emotions`. 1.34.0 routes both CLI handlers through the new
  surfaces — the entry points can never drift apart.
- **Deterministic by construction.** No neural models, no API calls,
  no RNG. The score, the label and the emotion distribution are pure
  functions of the input text, so results are reproducible, cacheable
  and safe for offline environments and CI.
- **A real accuracy fix rides along.** The emotion engine's matching was
  exact-form only; 1.34.0 makes it prefix-aware (see
  [section 4](#4-the-1340-prefix-aware-emotion-fix)) — the single
  biggest detectability improvement since the buckets were introduced.

## 2. Quick start: readability

Executed against `pip install aranorm` (1.34.0):

```python
>>> from aranorm import readability
>>> r = readability("الجو جميل اليوم. ذهبت إلى الحديقة. رأيت أطفالاً يلعبون.")
>>> r.readability_label
'easy'
>>> r.score
70.23
>>> r.avg_sentence_length
3.0
>>> r.word_count
9
```

Short sentences, short words and zero complexity markers push the score
up. A dense academic sentence pushes it down:

```python
>>> c = readability("وقد أشار المحللون الاقتصاديون إلى أن السياسات النقدية التوسعية التي انتهجتها البنوك المركزية خلال الفترة الماضية، على الرغم من أهدافها المعلنة في دعم النمو، قد أسهمت في تراكم ضغوط تضخمية مستمرة تهدد استقرار الأسواق المالية العالمية.")
>>> c.readability_label
'very_complex'
>>> c.score
19.78
>>> c.complexity_marker_count
2
>>> c.max_sentence_length
36
```

Empty input is **valid** and reports "no signal" rather than raising:

```python
>>> readability("").score
0.0
>>> readability("").readability_label
'unknown'
```

## 3. Quick start: emotions

```python
>>> from aranorm import emotions
>>> e = emotions("أشعر بالخوف من المستقبل والقلق يملأ قلبي")
>>> e.dominant_emotion
'fear'
>>> e.counts.fear
2
>>> e.confidence
1.0
>>> e.matched_words["fear"]
['بالخوف', 'والقلق']
```

The evidence chain shows the actual surface forms that matched — note
that both are clitic-glued (`بالخوف` = ب + الخوف, `والقلق` = و + القلق);
they matched their bare stems `خوف` and `قلق` thanks to the 1.34.0
prefix-aware matching.

A neutral text is valid and reports "neutral", not an error:

```python
>>> emotions("درجة الحرارة اليوم خمسة وعشرون درجة").dominant_emotion
'neutral'
>>> emotions("").dominant_emotion
'neutral'
>>> emotions("").counts.total()
0
```

The result serializes cleanly (keys match the CLI `--json` output):

```python
>>> import json
>>> json.loads(emotions("أشعر بالخوف والقلق").to_json())["dominant_emotion"]
'fear'
```

## 4. The 1.34.0 prefix-aware emotion fix

Before 1.34.0 the `EmotionAnalyzer` compared each input token to the
lexicon **as an exact string** (after diacritic stripping and alef
unification). Real prose almost never uses bare lexicon forms:

| Surface form in text | Bare stem in lexicon | Matched before 1.34.0 | Matched since 1.34.0 |
| --- | --- | --- | --- |
| `النجاح` | `نجاح` (joy) | no | yes |
| `وفرحان` | `فرحان` (joy) | no | yes |
| `بالخوف` | `خوف` (fear) | no | yes |
| `والقلق` | `قلق` (fear) | no | yes |
| `وتفاؤل` | `تفاؤل` (hope) | no | yes |
| `الجو` | — | no | no (not an emotion word — correct) |

How matching works since 1.34.0:

1. Each token (and each lexicon entry) is reduced to **prefix-free
   candidates**: the exact form first, then single-clitic removals of
   ``وال``، ``بال``، ``كال``، ``فال``، ``لل``، ``ال``، ``و``، ``ب``،
   ``ل``، ``ك``، ``ف`` that leave a stem of at least 3 characters.
2. Exact forms win over stripped ones (deterministic order).
3. Every bare form that matched before 1.34.0 still matches — the
   candidate set is a strict superset of the old one, locked by tests.

The fix is measurable in one line: the sentence
"أشعر بالخوف من المستقبل والقلق يملأ قلبي" reported
`dominant_emotion="neutral", confidence=0.0` in 1.33.0 and reports
`dominant_emotion="fear", confidence=1.0` in 1.34.0.

## 5. How the readability composite works

`ArabicReadabilityAnalyzer` computes five component scores in ``0–100``
(higher = easier), weights them and reports both the headline score and
the raw components in ``ReadabilityResult.detail``:

| Component | What it measures | Example from the "complex" text above |
| --- | --- | --- |
| `sentence_length_score` | mean/max words per sentence vs `max_easy_sentence` | 0.0 (36-word sentence) |
| `word_length_score` | mean characters per word vs `max_easy_word` | 96.11 |
| `vocabulary_score` | type-token ratio (unique/total words) | 2.78 |
| `complexity_score` | density of subordinate-clause markers | 0.0 (2 markers found) |
| `diacritic_score` | diacritic ratio (vocalized text reads harder) | 0.0 |

The headline ``score`` is the weighted composite; ``readability_label``
bands it into ``very_easy`` / ``easy`` / ``moderate`` / ``complex`` /
``very_complex``. The full metric record also carries sentence counts,
word counts, variance, hapax ratio and connector counts — enough to
drive editorial dashboards without re-tokenizing.

You can tune the two "easy" thresholds per audience:

```python
>>> readability("وقد أشار المحللون إلى أن السياسات التوسعية قد أسهمت في ضغوط تضخمية.", max_easy_sentence=50).detail["sentence_length_score"]
100.0
>>> readability("وقد أشار المحللون إلى أن السياسات التوسعية قد أسهمت في ضغوط تضخمية.", max_easy_sentence=10).detail["sentence_length_score"]
90.0
```

## 6. Parameters and result records

`readability(text, *, max_easy_sentence=10, max_easy_word=5)`

| Parameter | Type | Default | Meaning |
| --- | --- | --- | --- |
| `text` | `str` | required | Arabic (or mixed Arabic/Latin) text |
| `max_easy_sentence` | `int` | `10` | sentence length in words counted as "easy"; must be `>= 1` |
| `max_easy_word` | `int` | `5` | word length in characters counted as "easy"; must be `>= 1` |

`ReadabilityResult` fields: `text_preview` (first 80 chars), `score`
(0–100), `readability_label`, `sentence_count`, `word_count`,
`unique_words`, `avg_sentence_length`, `max_sentence_length`,
`sentence_length_variance`, `avg_word_length`, `long_word_ratio`,
`type_token_ratio`, `hapax_ratio`, `diacritic_ratio`,
`complexity_marker_count`, `connector_count`, `detail` (per-component
breakdown) — plus `to_dict()` / `to_json()`.

`emotions(text)` takes no parameters. `EmotionAnalysisResult` fields:
`text`, `dominant_emotion` (one of the eight buckets or `neutral`),
`counts` (`EmotionCounts` with `joy`, `sadness`, `anger`, `fear`,
`surprise`, `disgust`, `trust`, `hope` and a `.total()` helper),
`matched_words` (bucket → matched surface forms) and the derived
`confidence` property (dominant share of all matches, `0.0` when
nothing matched) — plus `to_dict()` / `to_json()` whose keys match the
CLI `--json` output exactly.

## 7. CLI: `aranorm readability` / `aranorm emotions`

Both commands route through the one-call surfaces. `readability` gains
`--file/-f` and stdin support in 1.34.0 (`emotions` already had them):

```console
$ aranorm readability "الجو جميل اليوم. ذهبت إلى الحديقة. رأيت أطفالاً يلعبون."
Readability   : easy (70.2/100)
Avg sent len  : 3.0 words
Avg word len  : 4.8 chars
Long word %   : 33%
Complexity    : 0 markers

$ aranorm readability "وقد أشار المحللون الاقتصاديون إلى أن السياسات النقدية التوسعية التي انتهجتها البنوك المركزية قد أسهمت في تراكم ضغوط تضخمية مستمرة." --json
{
  "score": 34.0,
  "label": "complex",
  "avg_sentence_length": 20.0,
  "avg_word_length": 5.5,
  "long_word_ratio": 0.5,
  "complexity_marker_count": 2
}

$ aranorm emotions "أشعر بالخوف من المستقبل والقلق يملأ قلبي"
Text             : أشعر بالخوف من المستقبل والقلق يملأ قلبي
Dominant emotion : fear (confidence 1.0000)
Counts           : joy=0, sadness=0, anger=0, fear=2, surprise=0, disgust=0, trust=0, hope=0
Matched words    : fear: بالخوف, والقلق
```

`--file` reads the full file content (missing file → error on stderr,
exit code 1); with no positional text and no `--file` both commands read
stdin. `readability --json` prints the six headline metrics;
`emotions --json` prints the full `EmotionAnalysisResult.to_dict()`
payload.

## 8. Errors you can get

| Situation | Exception | Message pattern |
| --- | --- | --- |
| `readability(123)` / any non-`str` | `InvalidTextError` | `readability() expects a str, got int` |
| `readability(text, max_easy_sentence=0)` | `ConfigurationError` | `readability() max_easy_sentence must be >= 1, got 0` |
| `readability(text, max_easy_word=0)` | `ConfigurationError` | `readability() max_easy_word must be >= 1, got 0` |
| `emotions(42)` / any non-`str` | `InvalidTextError` | `emotions() expects a str, got int` |

Empty and whitespace-only input are **valid** for both functions (see
the quick starts). Missing `--file` paths exit with code 1 and print
`Error: file not found: <path>` on stderr.

## 9. Recipes with the rest of the toolkit

```python
from aranorm import readability, emotions, normalize, diagnose, summarize, keywords

# 1) Score the CLEANED text — normalize first so tatweel/diacritic noise
#    does not distort word lengths and marker counts.
text = diagnose("أهـــلاً بكم في المقال الطويل").recommendation
cleaned = normalize("أهـــلاً بكم في المقال الطويل جميــــلاً")
readability(cleaned).readability_label     # baseline before editing

# 2) Editorial triage: hard + emotional content gets a human review pass.
if readability(paragraph).score < 40 and emotions(paragraph).dominant_emotion in {"anger", "sadness", "fear"}:
    queue_for_review(paragraph)

# 3) Audience fitting: pick the threshold that matches your readers.
kids = readability(story, max_easy_sentence=8, max_easy_word=4)
adults = readability(story)                # defaults tuned for general prose

# 4) Summarize, then re-check readability of the summary.
short = summarize(long_article, ratio=0.2).summary_text
readability(short).score                   # summaries read easier

# 5) Evidence-backed emotional keywords.
emo = emotions(review)
emo_kw = keywords(review, top_n=10)
```

## 10. For AI agents

- **Import once, call twice:** `from aranorm import readability,
  emotions` answers both "how readable is this?" and "what emotions does
  it express?" with deterministic, offline, JSON-ready results.
- **Self-discovery:** `aranorm.capabilities()` advertises the surface in
  its `assessment` section (`functions`, `readability_labels`,
  `emotions_buckets`, `emotions_prefix_matching=True`).
- **Empty input is a verdict, not an exception:** `readability("")` →
  score 0.0, label "unknown"; `emotions("")` → "neutral" with
  confidence 0.0. Treat "unknown"/"neutral" as "no signal", not as
  failure.
- **Neutral does not mean broken:** a text can legitimately contain no
  emotion lexicon words; check `matched_words` for the evidence.
- **Errors are typed:** `InvalidTextError` for non-`str` inputs,
  `ConfigurationError` for out-of-range thresholds — catch
  `aranorm.AraNormError` to handle both.
- **Prefer normalized input** for readability scores (see recipe 1) —
  tatweel and diacritic noise inflate word-length metrics.
- **Machine-readable everywhere:** `to_json()` on both results; CLI
  `--json` keys match the Python payloads exactly.

## 11. FAQ

**Q: How is this different from `analyze_readability` /
`analyze_emotions`?**
A: Same engines, same results — `readability()`/`emotions()` are the
top-level one-call imports with typed validation; the one-shots live in
`aranorm.analysis`. Parity is locked by tests.

**Q: What do the readability labels mean?**
A: `very_easy`, `easy`, `moderate`, `complex`, `very_complex` — bands
over the 0–100 composite (higher = easier). Empty input reports
`unknown`.

**Q: Does `emotions()` use a model?**
A: No. It is a deterministic Plutchik-style lexicon classifier over
eight buckets with prefix-aware matching. No models, no network, no
randomness.

**Q: Why did my text report "neutral" in 1.33.0 but "fear" in 1.34.0?**
A: The 1.34.0 prefix-aware fix (section 4). Clitic-glued forms like
`بالخوف`/`والقلق` now match their stems. The old behavior missed
ordinary prose.

**Q: Can I change what counts as an "easy" sentence or word?**
A: Yes — `max_easy_sentence` and `max_easy_word` (both `>= 1`, defaults
10 and 5). Out-of-range values raise `ConfigurationError`.

**Q: Is the score language-specific?**
A: It is tuned for Arabic (Arabic word regex, Arabic complexity and
connector markers, diacritic handling); Latin segments are ignored by
the word scanner.

**Q: JSON output?**
A: `ReadabilityResult.to_json()` / `EmotionAnalysisResult.to_json()` in
Python; `aranorm readability --json` (six headline metrics) and
`aranorm emotions --json` (full payload) in the terminal.
