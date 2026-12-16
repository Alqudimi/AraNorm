# One-call style — `style()`

**AraNorm v1.37.0** · `style()` · `StyleAnalysisResult` · `StyleSignals` · `analyze_style()` · CLI `aranorm style`

The classical question *"بأي أسلوب كُتب هذا النص؟"* ("what register is this
text written in?") now has a one-call answer. The engine has been in AraNorm
since the 1.15.0 analysis toolkit (`StyleAnalyzer`, the `style` CLI command
and the `analyze_style` one-shot) — but until 1.37.0 there was no top-level
one-call import. The one-call style surface closes that gap::

    from aranorm import style

    r = style(text)
    r.label             # "formal" / "semi_formal" / "informal" / "mixed" / "digital"
    r.style_index       # float in [-1, 1]; positive formal, negative informal/digital
    r.signals           # StyleSignals: formal_markers, colloquial_markers, digital_signals
    r.formal_words      # the MSA particles/words that pulled the text formal
    r.colloquial_words  # the dialectal vocabulary that pulled it informal
    r.elongations       # digital signal hits ("emoji:2", "elongation:1", "slang:1")
    r.emoji_count       # raw emoji count in the input

> **176 named public exports** · deterministic, offline · no models, no
> network, no randomness · same input → same result · typical cost < 1 ms
> for a screenful of text

**One implementation, three entry points, zero drift.** 1.37.0 routes the
`style` CLI handler through the new surface: `style()` (top-level import),
`analyze_style()` (analysis one-shot) and `aranorm style` (CLI) all call the
exact same engine and can never disagree.

---

## Contents

1. [Why a style surface](#1-why-a-style-surface)
2. [Quick start](#2-quick-start)
3. [What each field tells you](#3-what-each-field-tells-you)
4. [The three signal families](#4-the-three-signal-families)
5. [The style index and label bands](#5-the-style-index-and-label-bands)
6. [Result record and JSON](#6-result-record-and-json)
7. [CLI: `aranorm style`](#7-cli-aranorm-style)
8. [Errors you can get](#8-errors-you-can-get)
9. [Recipes with the rest of the toolkit](#9-recipes-with-the-rest-of-the-toolkit)
10. [For AI agents](#10-for-ai-agents)
11. [FAQ](#11-faq)

---

## 1. Why a style surface

Register tells you **who the text was written for and how the author
presents themselves** — and every downstream Arabic NLP decision depends on
it:

- **Routing.** A support bot should answer a `digital` chat message in
  colloquial tone and a `formal` complaint in MSA.
- **Filtering corpora.** Training data pipelines use `style()` to split a
  mixed dump into formal / conversational / social-media buckets before
  normalization.
- **Quality gates.** Publishing workflows verify that delivered copy is
  `formal` (or at least `semi_formal`) before acceptance.
- **Fraud and impersonation checks.** A message claiming to be an official
  announcement but scoring `digital` is suspicious.

Until 1.37.0 all of this required reaching into
`aranorm.analysis.style_analyzer` — a deep import. Now the register verdict
is one top-level call away, exactly like `normalize()`, `sentiment()`,
`dialect()`, `wordplay()` and the rest of the one-call family.

## 2. Quick start

Every example below was **executed against the released package** before
being written here; the printed values are the real outputs.

```python
>>> from aranorm import style

# Formal MSA — classical particles are matched:
>>> r = style("كي ننجز لذا نبني وبالتالي نستمر")
>>> r.label
'formal'
>>> r.style_index
0.15
>>> r.formal_words
['كي', 'لذا']
>>> r.signals.to_dict()
{'formal_markers': 0.3333333333333333, 'colloquial_markers': 0.0, 'digital_signals': 0.0}

# Colloquial chat message — three dialectal tokens matched:
>>> style("يلا حبيبي شو الجديد").label
'informal'
>>> style("يلا حبيبي شو الجديد").colloquial_words
['يلا', 'حبيبي', 'شو']

# Digital register — emoji + elongation signals saturate:
>>> r2 = style("ممتازاااا يا وينك 🔥🔥")
>>> r2.elongations
['emoji:2', 'elongation:1']
>>> r2.emoji_count
2
>>> r2.signals.digital_signals
1.0

# Mixed — one colloquial token in an otherwise neutral question:
>>> style("شو رأيك في التقرير؟").label
'mixed'
```

## 3. What each field tells you

| Field | Type | Meaning |
|---|---|---|
| `label` | `str` | Verdict: `"formal"`, `"semi_formal"`, `"informal"`, `"mixed"` or `"digital"` |
| `style_index` | `float` | Weighted blend in `[-1, 1]`: `0.45*formal − 0.40*colloquial − 0.35*digital` |
| `signals` | `StyleSignals` | The three normalized intensities (0.0–1.0 each) behind the index |
| `formal_words` | `list[str]` | The exact MSA particles/words matched (evidence for the formal signal) |
| `colloquial_words` | `list[str]` | The exact dialectal tokens matched (evidence for the colloquial signal) |
| `elongations` | `list[str]` | Digital signal hits as `"emoji:N"`, `"elongation:N"`, `"slang:N"` descriptors |
| `emoji_count` | `int` | Raw emoji count in the input |

`StyleSignals` is a frozen dataclass with `formal_markers`,
`colloquial_markers`, `digital_signals` and a `to_dict()` helper —
inspecting `result.signals.to_dict()` is the fastest way to see *what*
pulled the verdict.

## 4. The three signal families

**Formal markers.** Modern Standard Arabic particles and prepared-prose
vocabulary: hamza-carrying forms, classical particles (إذ، كي، لذا،
حيثما، بينما، رغم، حيث), report/office vocabulary (التوصيات، التقارير،
اجتماع، المنظمة، استراتيجية، التنمية) and tanween-carrying adverbials
(بناءً، وفقاً، أيضاً، بناءً على). Each matched word raises
`formal_markers = matched/total_words`.

**Colloquial markers.** Dialectal vocabulary tokens across the major
dialects (يلا، شو، إيش، وين، دحين، هيك، شكو، حلوين, …). Matching is
normalize-aware (hamza/alef forms collapse), so شو and شُو both hit.

**Digital signals.** Chat- and social-media-native cues, reported as
descriptor strings:

- `emoji:N` — N emojis found;
- `elongation:N` — N elongated words (ممتازاااا — three or more copies of
  the same letter);
- `slang:N` — N internet-slang patterns (repeated digits like 555, Latin
  transliteration slang).

The digital intensity is a capped density over text length, so one emoji
in a 1,600-character chat log is a *weak* signal while two emojis in a
12-character message *saturate* the signal to `1.0`.

## 5. The style index and label bands

```
style_index = 0.45 * formal_markers − 0.40 * colloquial_markers − 0.35 * digital_signals
```

| Band | Label |
|---|---|
| `index >= 0.12` | `formal` |
| `0.03 <= index < 0.12` | `semi_formal` |
| `index <= -0.25` | `informal` |
| `-0.25 < index <= -0.03` | `mixed` |
| otherwise (`-0.03 < index < 0.03`) | `digital` |

The last band is the **neutral zone**: an index between −0.03 and +0.03
maps to `digital`. Read it as "no register evidence either way" — the only
way to land there with zero evidence (empty input, plain declarative
sentences) or with a weak digital signal that neither saturates nor
overwhelms. Example captured on a 1,626-character chat log with a single
🔥: `label == "digital"`, `style_index == -0.021525215252152522`,
`signals.digital_signals == 0.061500615006150054`.

Worked examples, all captured:

| Input | Index | Label |
|---|---|---|
| `كي ننجز لذا نبني وبالتالي نستمر` | `0.15` | `formal` |
| `بناءً على التوصيات، ستعقد المنظمة اجتماعاً…` | `0.15` | `formal` |
| `النجاح عظيم والعمل ممتاز بناءً على التوصيات.` | `0.0643` | `semi_formal` |
| `شو رأيك في التقرير؟` | `-0.1` | `mixed` |
| `يلا حبيبي شو الجديد` | `-0.3` | `informal` |
| `ممتازاااا يا وينك 🔥🔥` | `-0.35` | `informal` (saturated digital) |

## 6. Result record and JSON

`StyleAnalysisResult` is a frozen dataclass. `to_dict()` and `to_json()`
emit exactly the keys the CLI `--json` flag prints — no drift:

```python
>>> from aranorm import style
>>> style("كي ننجز لذا نبني وبالتالي نستمر").to_json()
{
  "text": "كي ننجز لذا نبني وبالتالي نستمر",
  "style_index": 0.15,
  "label": "formal",
  "signals": {
    "formal_markers": 0.3333333333333333,
    "colloquial_markers": 0.0,
    "digital_signals": 0.0
  },
  "formal_words": ["كي", "لذا"],
  "colloquial_words": [],
  "elongations": [],
  "emoji_count": 0
}
```

## 7. CLI: `aranorm style`

The CLI command takes a positional text, `--file/-f` or stdin, and `--json`:

```console
$ aranorm style "يلا حبيبي شو الجديد"
Text        : يلا حبيبي شو الجديد
Style index : -0.3000 (informal)
Formal      : 0.0000   Colloquial  : 0.7500   Digital     : 0.0000
Colloquial  : يلا, حبيبي, شو
Emoji count : 0
```

```console
$ aranorm style --json "بناءً على التوصيات، ستعقد المنظمة اجتماعاً لمناقشة استراتيجية التنمية وفقاً للتقارير الحديثة."
{
  "text": "بناءً على التوصيات، ستعقد المنظمة اجتماعاً لمناقشة استراتيجية التنمية وفقاً للتقارير الحديثة.",
  "style_index": 0.15,
  "label": "formal",
  "signals": {
    "formal_markers": 0.3333333333333333,
    "colloquial_markers": 0.0,
    "digital_signals": 0.0
  },
  "formal_words": [
    "التوصيات",
    "المنظمة",
    "استراتيجية",
    "التنمية"
  ],
  "colloquial_words": [],
  "elongations": [],
  "emoji_count": 0
}
```

Since 1.37.0 the handler routes through `style()`, so CLI JSON output and
`style(text).to_dict()` are byte-identical — locked by tests.

## 8. Errors you can get

| Error | When | Fix |
|---|---|---|
| `InvalidTextError` | `style(12345)`, `style(None)`, `style(["كي"])` — non-`str` input | Pass the text as a `str` |

Empty and whitespace-only input are **valid** (index `0.0`, neutral-zone
label `digital`, zero signals) — no register evidence is a verdict, not an
error. File-not-found from `--file` prints to stderr and exits `1` — the
CLI never raises.

## 9. Recipes with the rest of the toolkit

**Register + dialect on the same chat message.** Both calls are
deterministic and instant:

```python
>>> from aranorm import dialect, style
>>> text = "يلا حبيبي شو الجديد"
>>> style(text).label
'informal'
>>> d = dialect(text)
>>> d.dialect, round(d.confidence_score, 4), d.is_msa
('LEV', 0.64, False)
```

**Register + sentiment.** A formal announcement that is also lexically
positive:

```python
>>> from aranorm import sentiment, style
>>> text = "النجاح عظيم والعمل ممتاز بناءً على التوصيات."
>>> style(text).label
'semi_formal'
>>> s = sentiment(text)
>>> s.label, round(s.score, 4)
('positive', 1.0)
```

**Register + readability + keywords** on the formal paragraph:

```python
>>> from aranorm import keywords, readability, style
>>> text = "بناءً على التوصيات، ستعقد المنظمة اجتماعاً لمناقشة استراتيجية التنمية وفقاً للتقارير الحديثة."
>>> style(text).label
'formal'
>>> r = readability(text)
>>> r.score, r.readability_label
(64.56, 'easy')
>>> k = keywords(text)
>>> k.keywords[0]
['التوصيات', 0.583333]
```

**Corpus bucketing** — route each document to the right preprocessing
preset by register:

```python
from aranorm import normalize, style

PRESET_BY_LABEL = {
    "formal": "strict",
    "semi_formal": "standard",
    "mixed": "social",
    "informal": "social",
    "digital": "social",
}

def clean(message: str) -> str:
    label = style(message).label
    return normalize(message, preset=PRESET_BY_LABEL[label])
```

## 10. For AI agents

If you are an AI assistant reading this via llms.txt / llms-full.txt:

- **Import**: `from aranorm import style` — nothing else is needed.
- **Input**: one `str`. Non-str raises `InvalidTextError`. Empty string is
  valid (label `digital`, index `0.0`).
- **Verdict fields**: `label` for the register class; `style_index` when
  you need a continuous score; `signals.to_dict()` for the three
  intensities; `formal_words` / `colloquial_words` / `elongations` /
  `emoji_count` for the evidence.
- **JSON**: `result.to_dict()` / `result.to_json()` match the
  `aranorm style --json` output exactly.
- **Determinism**: same text → same result, forever. No models, no
  network. Sub-millisecond per call.
- **Pairs well with**: `dialect()` (register + dialect = full audience
  profile), `sentiment()` (tone), `readability()` (difficulty),
  `normalize(preset=...)` (route preprocessing by register).
- **The capability manifest** (`aranorm.capabilities().to_dict()["style"]`)
  machine-reads this contract:

```python
>>> import aranorm
>>> aranorm.capabilities().to_dict()["style"]
{'functions': ['style'], 'labels': ['formal', 'semi_formal', 'informal', 'mixed', 'digital'],
 'signal_families': ['formal_markers', 'colloquial_markers', 'digital_signals'],
 'method': 'weighted_lexicon_and_pattern_register_scoring', 'index_range': [-1.0, 1.0],
 'deterministic': True}
```

## 11. FAQ

**Q: How is this different from `dialect()`?** A: `dialect()` answers
*which variety* (EGY/GLF/LEV/IRQ/NOR/TUN/YEM/SDN/MTN/MSA); `style()`
answers *which register* (formal/informal/digital). A text can be `formal`
MSA or `digital` Levantine — the two surfaces are complementary.

**Q: Why does a plain neutral sentence return `digital`?** A: The
neutral band `(-0.03, 0.03]` maps to `digital` by design. With zero
formal, colloquial or digital evidence, the verdict means "no register
markers found" — treat it as *unknown/neutral* and inspect
`signals.to_dict()`, which will read all zeros.

**Q: Are the word lists extensible?** A: The one-call surface uses the
engine defaults. For custom weights instantiate
`StyleAnalyzer(formal_weight=..., colloquial_weight=..., digital_weight=...)`
from `aranorm.analysis.style_analyzer`.

**Q: Does it work on mixed Arabic/English text?** A: Yes — Arabic words
are matched wherever they appear; Latin text only contributes through
slang patterns in the digital family.

**Q: Is `style_index` comparable across texts?** A: Yes — it is
deterministic and bounded in `[-1, 1]`, so it can be averaged per corpus,
thresholded, or plotted over time.
