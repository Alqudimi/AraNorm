# One-call diagnosis — `diagnose()`

**AraNorm v1.27.0** · `diagnose()` · `Finding` · `DiagnoseResult` · CLI `aranorm diagnose`

Every Arabic text workflow starts with the same question: *"what is
wrong with this text, and what should I run on it?"* Before 1.27.0 the
answer required reading this documentation and choosing between presets
and 20+ config flags by hand. The one-call diagnosis surface answers it
in a single function: `diagnose(text)` inspects the raw text, lists
every issue it finds as a `Finding`, and returns a ready-to-paste
`normalize(...)` call — **verified against the real engine before it is
returned**.

> **133 named public exports** · 20 finding kinds · pure detection +
> verified recommendation · the loop *diagnose → normalize →
> re-diagnose is clean* holds per call · typical cost ≈ 0.54 ms

---

## Contents

1. [Why a diagnosis surface](#1-why-a-diagnosis-surface)
2. [Quick start](#2-quick-start)
3. [The 20 finding kinds](#3-the-20-finding-kinds)
4. [The Finding record](#4-the-finding-record)
5. [The DiagnoseResult record](#5-the-diagnoseresult-record)
6. [The verified-recommendation contract](#6-the-verified-recommendation-contract)
7. [The Arabizi exception](#7-the-arabizi-exception)
8. [CLI: `aranorm diagnose`](#8-cli-aranorm-diagnose)
9. [Errors you can get](#9-errors-you-can-get)
10. [For AI agents](#10-for-ai-agents)
11. [Use cases](#11-use-cases)
12. [FAQ](#12-faq)

---

## 1. Why a diagnosis surface

- **The obvious first question.** A developer (and any AI assistant)
  handed a messy Arabic text does not yet know whether it needs
  `deep`, `social_media`, `handle_arabizi` or nothing at all. Guessing
  wrong means either over-processing (destroying meaningful English
  tokens) or under-processing (leaving tatweel and diacritics in).
  `diagnose()` replaces the guess with a measurement.
- **Detection reuses the engine's own patterns.** Every detector imports
  the exact regex / character set the corresponding processor uses
  (`URL_PATTERN`, `DIACRITICS`, `ALEF_VARIANTS`, …), so the diagnosis
  can never drift from what normalization actually fixes.
- **The recommendation is verified, not suggested.** `diagnose()` runs
  the recommended call on the input and only reports a recommendation
  that actually re-diagnoses clean (`recommendation_verified=True`) —
  or honestly reports best-effort when the one documented exception
  applies (see [§7](#7-the-arabizi-exception)).
- **Completes the lifecycle.** `diagnose` (what should I do?) →
  `normalize` (do it) → `explain` (what exactly happened?) →
  `compare`/`similarity` (did it change meaning?) — each step is now a
  one-call surface.

## 2. Quick start

```python
from aranorm import diagnose

result = diagnose("أهـــلاً شلونك حبيبي؟ 😊")
result.is_clean
# False
result.recommendation
# 'normalize(text, preset="standard", clean_emojis=True)'
result.recommendation_verified
# True

for finding in result.findings:
    print(finding.kind, "x%d" % finding.count, "→", finding.remedy)
# diacritics x1 → preset=standard
# tatweel x3 → preset=standard
# alef_variants x1 → preset=standard
# emojis x1 → clean_emojis=True
```

Applying the recommendation removes every fixable finding:

```python
from aranorm import normalize

out = normalize("أهـــلاً شلونك حبيبي؟ 😊", preset="standard", clean_emojis=True)
out
# 'اهلا شلونك حبيبي?'

diagnose(out).is_clean
# True
```

A clean text is detected as such:

```python
result = diagnose("نص نظيف تماما")
result.is_clean
# True
result.recommendation
# 'text is already clean — no normalization changes flagged'
```

Executed against the released package (1.27.0).

## 3. The 20 finding kinds

Fixable kinds (the recommended call removes them):

| Kind | Detects | Remedy |
| --- | --- | --- |
| `diacritics` | harakat, tanwin, shadda, Quranic annotation signs | `preset=standard` |
| `tatweel` | ـ elongation characters | `preset=standard` |
| `alef_variants` | أ إ آ ٱ | `preset=standard` |
| `hamza_carriers` | ؤ ئ | `preset=standard` |
| `alef_maqsura` | ى | `preset=standard` |
| `non_ascii_digits` | Arabic-Indic ٠-٩ and Persian ۰-۹ digits | `preset=standard` |
| `presentation_forms` | ligature/presentation code points (e.g. ﷲ) | `preset=standard` |
| `repeated_chars` | runs of 3+ identical letters (تووووب) | `preset=deep` |
| `repeated_punctuation` | runs like `!!!` `؟؟` | `remove_extra_punctuation=True` |
| `urls` | `https?://` and `www.` URLs | `preset=standard` |
| `emails` | email addresses | `preset=standard` |
| `html` | `<tag>` markup fragments | `preset=standard` |
| `mentions` | `@user` mentions | `clean_mentions=True` |
| `hashtags` | `#hashtag` | `clean_hashtags=True` |
| `emojis` | emoji/pictograph code points | `clean_emojis=True` |
| `arabizi` | Latin tokens inside Arabic text | `handle_arabizi=True` |
| `extra_whitespace` | 2+ space runs, newlines, tabs, edge spaces | `preset=standard` |

Informational kinds (context, not defects — never counted against
`is_clean`):

| Kind | Detects | Note |
| --- | --- | --- |
| `taa_marbuta` | ة characters | the standard preset keeps them; `normalize_taa_marbuta=True` folds them only for search-style indexing |
| `latin_only` | text with no Arabic script | AraNorm targets Arabic; Latin words pass through unchanged |
| `empty` | empty or whitespace-only text | normalization returns an empty string |

Two interaction rules keep the findings honest:

- **Tatweel runs do not trigger `repeated_chars`.** The tatweel
  processor removes the whole run before the repeated-chars processor
  could ever see it, so a run of ـ is reported only as `tatweel`.
- **Latin tokens inside URLs, emails, mentions, hashtags and HTML are
  owned by their own findings.** `diagnose("زوروا https://example.com أو")`
  reports `urls` — not `arabizi` for the domain.

## 4. The Finding record

Each finding is a frozen dataclass with six stable fields:

```python
from aranorm import diagnose

result = diagnose("أهـــلاً شلونك حبيبي؟ 😊")
f = result.findings[1]
f.kind
# 'tatweel'
f.fixable
# True
f.count
# 3
f.example
# 'أهـــلاً شلون'
f.detail
# '3 tatweel/kashida elongation character(s) (ـ); the standard preset removes them'
f.remedy
# 'preset=standard'
f.to_dict()
# {'kind': 'tatweel', 'fixable': True, 'count': 3, 'example': 'أهـــلاً شلون',
#  'detail': '3 tatweel/kashida elongation character(s) (ـ); the standard preset removes them',
#  'remedy': 'preset=standard'}
```

- `example` is the first occurrence with up to 10 characters of context
  on each side — deterministic across runs.
- `detail` is a human-readable English sentence including any caveat
  (the `arabizi` caveat lives here, see [§7](#7-the-arabizi-exception)).
- `remedy` is the exact flag or preset string that addresses the
  finding; empty for informational kinds.

## 5. The DiagnoseResult record

```python
from aranorm import diagnose

result = diagnose("أهـــلاً شلونك حبيبي؟ 😊")
result.text                       # the input, unchanged
result.findings                   # tuple of Finding, stable order
result.has_arabic                 # True
result.is_clean                   # False — no fixable findings?
result.fixable_findings           # tuple of the 4 fixable findings
result.informational_findings     # tuple (here: empty)
result.recommended_preset         # 'standard'
result.recommended_overrides      # {'clean_emojis': True}
result.recommendation             # 'normalize(text, preset="standard", clean_emojis=True)'
result.recommendation_verified    # True
result.to_json()
# '{"text": "أهـــلاً شلونك حبيبي؟ 😊", "has_arabic": true, ...}'
```

`to_dict()` / `to_json()` are agent-friendly: stable key order,
`ensure_ascii=False` JSON, and every field is a plain JSON value.

## 6. The verified-recommendation contract

The recommendation is a **contract verified per call**:

1. `diagnose()` computes the detection findings and the recommendation
   (base preset + overrides for exactly the flags the built-in presets
   leave off).
2. It executes the recommended `normalize(...)` call against the real
   engine on this exact input.
3. It re-runs pure detection on the output. If fixable findings remain
   and the preset was `standard`, it escalates to `preset="deep"` (the
   only case: adjacent alef variants / hamza seats folding into letter
   runs that need the repeated-chars processor) and verifies again.
4. The result reports `recommendation_verified=True` only when the
   final output re-diagnoses clean.

```python
from aranorm import diagnose, normalize

result = diagnose("أإآٱ ى ؤئ")
result.recommended_preset
# 'deep'   ← escalated: folding أ إ آ ٱ produces اااا, which needs deep
result.recommendation
# 'normalize(text, preset="deep")'
result.recommendation_verified
# True

normalize("أإآٱ ى ؤئ", preset="deep")
# 'اا ي ءء'
diagnose("اا ي ءء").is_clean
# True
```

This means an agent can chain without re-checking:

```python
result = diagnose(text)
if result.recommendation_verified:
    clean = normalize(text, preset=result.recommended_preset, **result.recommended_overrides)
    # diagnose(clean).is_clean is guaranteed True
```

The contract battery (every finding kind, empty/whitespace text,
Latin-only text, the kitchen-sink social post) is locked in the test
suite: `diagnose(normalize(text, **rec)).is_clean == recommendation_verified`
for every case.

## 7. The Arabizi exception

The Arabizi processor transliterates Latin tokens character by
character; letters outside its map (`o`, `u`, `g`, `p`, `c`, `v`, `q`,
`x`, `z` …) survive transliteration, and Latin digits 2-9 map to Arabic
letters. For texts containing such tokens the recommendation cannot
guarantee a clean re-diagnosis — so `diagnose()` says so openly:

```python
from aranorm import diagnose, normalize

result = diagnose("أهلاً شلونك 2na bsokra حبيبي")
result.recommendation
# 'normalize(text, preset="standard", handle_arabizi=True)'
result.recommendation_verified
# False          ← honest: 'bsokra' contains 'o', which survives

normalize("أهلاً شلونك 2na bsokra حبيبي", handle_arabizi=True)
# 'اهلا شلونك ءنا بسoكرا حبيبي'     ← the 'o' survived
```

The `arabizi` finding's `detail` warns about both behaviors *before*
the call is made. Callers that want the residue gone can add
`remove_english=True` deliberately — a documented, destructive choice
the library will not make silently on your behalf.

## 8. CLI: `aranorm diagnose`

```console
$ aranorm diagnose "أهلاً 7abibi شلونك 😄"
Findings       : 4 total (4 fixable, 0 informational)
Clean          : no
Arabic content : yes
Recommendation : normalize(text, preset="standard", handle_arabizi=True, clean_emojis=True)
  - [fixable] diacritics x1: 1 diacritical mark(s) — harakat, tanwin, shadda, Quranic annotation; the standard preset removes them (remove_diacritics=True is the default)
      example: 'أهلاً 7abibi شل'
      remedy : preset=standard
  - [fixable] alef_variants x1: 1 alef variant(s) among أ إ آ ٱ; the standard preset folds them to bare alef (ا)
      example: 'أهلاً 7abib'
      remedy : preset=standard
  - [fixable] emojis x1: 1 emoji/pictograph code point(s); the standard preset keeps them — pass clean_emojis=True to remove
      example: 'ibi شلونك 😄'
      remedy : clean_emojis=True
  - [fixable] arabizi x1: 1 Latin/Arabizi token(s) inside Arabic text (e.g. 7abibi); handle_arabizi=True transliterates them to Arabic — designed for chat Arabizi: it also maps Latin digits 2-9 to Arabic letters, so review digit-bearing text first
      example: '7abibi'
      remedy : handle_arabizi=True
```

Machine-readable output for agents:

```console
$ aranorm diagnose "جميلة المدينة" --json
{
  "text": "جميلة المدينة",
  "has_arabic": true,
  "is_clean": true,
  "finding_count": 1,
  "fixable_count": 0,
  "informational_count": 1,
  "findings": [
    {
      "kind": "taa_marbuta",
      "fixable": false,
      "count": 2,
      "example": "جميلة المدينة",
      "detail": "2 taa marbuta character(s) (ة); the standard preset keeps them — pass normalize_taa_marbuta=True only for search/index-style folding (ة→ه)",
      "remedy": ""
    }
  ],
  "recommended_preset": "standard",
  "recommended_overrides": {},
  "recommendation": "text is already clean — no normalization changes flagged",
  "recommendation_verified": true
}
```

Input sources follow the house convention: positional text,
`--file/-f` (missing files report `Error: file not found: …` on stderr
and exit 1), or stdin when no text is given.

## 9. Errors you can get

| Situation | Exception | Message |
| --- | --- | --- |
| `diagnose(123)` | `InvalidTextError` | `text must be str, got int` |
| `diagnose(None)` | `InvalidTextError` | `text must be str, got NoneType` |
| `--file` missing | exit code 1 | `Error: file not found: …` (stderr) |

Empty strings are valid input and diagnose to a single `empty`
informational finding. There is no "diagnosis failed" state: every
`str` input produces a `DiagnoseResult`.

## 10. For AI agents

The diagnose surface is designed as the *router* step of an agent
toolkit:

```python
from aranorm import diagnose, normalize, explain_normalization

def clean_arabic(text: str) -> str:
    """Router: diagnose → apply → explain in one flow."""
    report = diagnose(text)
    if not report.recommendation_verified and report.findings:
        # Only the documented Arabizi exception lands here.
        pass  # surface the finding details to the user, let them choose
    out = normalize(text, preset=report.recommended_preset, **report.recommended_overrides)
    trace = explain_normalization(out, preset=report.recommended_preset)
    return trace.final_text
```

Agent-facing JSON in one call: `diagnose(text).to_json()` or
`aranorm diagnose --json`. The capability manifest lists the surface:

```python
from aranorm import capabilities
[c.summary for c in capabilities().cli if c.name == "diagnose"]
# ['Diagnose Arabic text: flag issues and recommend a normalization call']
```

Decision rules an agent can follow:

- `is_clean=True` → the text needs nothing; pass it through.
- `recommendation_verified=True` → apply the recommendation verbatim;
  the output is guaranteed to re-diagnose clean.
- `recommendation_verified=False` → only the Arabizi exception; read
  the `arabizi` finding detail and decide (translate first, add
  `remove_english=True`, or keep the Latin tokens).

## 11. Use cases

- **Data-quality gate before ingestion.** Run `diagnose()` over a
  corpus sample; the finding kinds are a cheap distribution report
  (how much tatweel? how many URLs? how much Arabizi?).
- **Chat/social ingestion.** `social`-style texts diagnose to mentions
  + hashtags + emojis + arabizi; the recommendation assembles the
  exact override set instead of guessing.
- **Search indexing.** When `taa_marbuta` and `alef_variants` findings
  dominate, an indexing pipeline wants `normalize_taa_marbuta=True`
  folding — the informational finding names that flag explicitly.
- **CI linting for Arabic content.** `aranorm diagnose --file page.txt
  --json` in CI fails the build when `fixable_count > 0` for content
  that must be pre-normalized.

## 12. FAQ

**Q: Does `diagnose()` modify the text?**
No. Detection is pure; only the internal verification runs the engine,
on a copy of the input, and the input is returned untouched in
`result.text`.

**Q: Why does my text with `أهـــلاً` recommend `standard` but `أإآٱ ى ؤئ`
recommend `deep`?**
Folding adjacent alef variants produces `اااا` — a run the repeated-chars
processor must reduce, and that processor is part of the `deep` preset.
The per-call verification catches this and escalates automatically.

**Q: Why is `ة` reported but not removed?**
Taa marbuta is correct orthography; folding it to `ه` is a search-style
choice. The finding is informational and names the exact flag
(`normalize_taa_marbuta=True`) for callers who want the fold.

**Q: Is `diagnose()` deterministic?**
Yes — same input, same findings, same recommendation, same verified
flag, byte-identical JSON.

**Q: How does this relate to `explain`?**
`diagnose` runs *before* normalization (what should I do?); `explain`
replays *after* (what exactly did every processor do?). They share the
same engine underneath, so their outputs can never disagree.

**Q: What is the performance cost?**
Detection is regex/set scans over the input; the verification adds one
pipeline run. Measured on the packaged wheel: ≈0.54 ms per call on a
mixed social-media sentence (mean of 50 runs).
