# Changelog

All notable changes to AraNorm are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

- (nothing yet)

## [1.72.0] — 2026-12-28

v1.72.0 — one-call corpus quotations: `corpus_quotations(texts)` answers the dialogue/sourcing-desk routing question the discourse toolkit had never computed as one report — which documents read quote-heavy (reportage / interview style), which read plain, which quotation conventions dominate the corpus voice, which quoted passages recur across documents, and where should a dialogue / sourcing review start — in one call over the exact quotation engine behind the `quotation()` one-shot (`analyze_quotations` — full quotation-convention coverage: standard `"..."` and smart "..." double quotes, angle «...» guillemets, single quotes, the offset-true `QuotationSpan` table, the `quotation_ratio` share of quoted content words, the unclosed-mark `partial_count` and the `quoted` / `partially_quoted` / `plain` labels; zero drift with `quotation()`: the per-document `quotation_ratio`, `label`, `quotation_types`, `partial_count` and `word_count` transfer field-for-field, plus the compact `span_texts` evidence list carrying the quoted environment texts verbatim and the `quoted_words` count behind the ratio — the offset-true span table stays on the single-text surface, so the report is position-addressed); corpus aggregates: the honest evidenced/unevidenced split with the engine-native blank-document gate (every non-blank document IS measured — a `quotation_ratio` of 0.0 is a real zero reading, plain prose, never a default, and punctuation-only documents are measured too), the corpus-wide `total_spans` over `docs_with_quotes`, the honest `total_partial_count` / `docs_with_partial` unclosed-mark audit, `total_quoted_words`, `mean_quotation_ratio` with its population spread, the aggregated `label_distribution` (the engine's own label vocabulary) ranked count-descending with lexicographic ties, the `dominant_conventions` table of distinct conventions ranked by corpus-wide occurrence (lexicographic ties, `QUOTATION_REPORT_LIMIT == 10`), the `dominant_quotes` recycled-citation table of distinct quoted passages ranked by corpus-wide occurrence with per-passage `documents` counts (`quote`/`occurrences`/`documents`, lexicographic ties, the same 10 cap), most-quoted/least-quoted triage with the earlier-index tie rule, the `quoted_docs` count on the engine's own label gate (`quotation_ratio >= QUOTATION_ROUTING_RATIO == 0.5`), and deterministic recommendations (unevidenced docs to `quotation()`, the most quoted document routed first to the dialogue / sourcing review when it reads `"quoted"` on the engine's own gate, a quoted passage recurring 2+ times to an editorial-policy decision, documents carrying unclosed quotation marks to a repair pass, a quote-free corpus to a confirmation note, and 2+ quote-heavy documents to a reportage / sourcing-fit check); both layers carry `to_dict()`/`to_json()`/`summary()`, byte-identical JSON per corpus (verified across three PYTHONHASHSEED values), an empty iterable as a valid zero report and the shared `InvalidTextError` contract (bare str rejected, non-str members rejected with the index); wiring: QuotationCorpusAnalyzer engine in aranorm.analysis promoted to the top level with its report and docs, a dedicated capability-manifest section, a new CLI command `quotreport` (90 commands), exports now 383 at the top level and 268 in aranorm.analysis (58 analyze_* names); docs: new deep guides docs/corpus_quotations.md + docs/ar/corpus_quotations.md with executed examples (all values captured from real executions on 1.72.0), corpus-quotations sections in docs/api.md + docs/ar/api.md with symbol-index rows, a corpus-quotations FAQ entry in docs/faq.md and docs/ar/faq.md, and the corpus-quotations rows/bullets added to docs/index.md and docs/ar/index.md, README/README_AR counts refreshed (383 exports, 90 commands, 268 analysis names, 23 corpus surfaces), llms.txt header counts updated (268-name analysis toolkit, 23 corpus surfaces) with the corpus_quotations bullet added, llms-full.txt regenerated (88 docs, version 1.72.0) with the corpus-quotations section added to the build script reading order; tests: 40 new tests in tests/test_corpus_quotations.py covering zero drift, the evidence gate, triage tie rules, the dominant-tables cap over an 11-quote corpus, determinism across hash seeds, CLI JSON payloads and error paths, validation and surface wiring, plus count pins updated across the suite; test suite 4,700 passed + 15 optional-backend skips; quality gates: flake8 clean, mypy clean, black clean, wheel+sdist built, twine check PASSED, installed-package smoke test green.

## [1.71.0] — 2026-12-28

v1.71.0 — one-call corpus rhythm: `corpus_rhythm(texts)` answers the cadence-desk routing question the rhetoric toolkit had never computed as one report — which documents read rhythmic (and how strong), which read flat, which saj rhymes dominate the corpus voice, and where should a cadence / delivery review start — in one call over the exact rhythm engine behind the `rhythm()` one-shot (`analyze_rhythm` — saj pair detection over clause-final stems, parallel sentence-length balance, content-word repetition density, the poetic-line ratio, the blended `rhythm_index` and the `rhythmic` / `semi_rhythmic` / `flat` labels; zero drift with `rhythm()`: the per-document `rhythm_index`, `label`, `saj_signals`, `parallel_balance`, `repetition_density`, `poetic_line_ratio`, `sentence_count` and `word_count` transfer field-for-field, plus the compact `saj_stems` rhyme evidence mirroring the engine's own `shared_stem` values — the offset-true saj-pair table stays on the single-text surface, so the report is position-addressed); corpus aggregates: the honest evidenced/unevidenced split with the engine-native blank-document gate (every non-blank document IS measured — a `rhythm_index` of 0.0 is a real zero reading, a flat document, never a default, and punctuation-only documents are measured too), `total_saj_signals` over `docs_with_saj`, `mean_rhythm_index` with its population spread, the aggregated `label_distribution` (the engine's own label vocabulary) ranked count-descending with lexicographic ties, the `dominant_saj_stems` table of distinct rhymes ranked by corpus-wide occurrence (lexicographic ties, `RHYTHM_REPORT_LIMIT == 10`), most-rhythmic/least-rhythmic triage with the earlier-index tie rule, the `rhythmic_docs` count on the engine's own label gate (`rhythm_index >= RHYTHM_ROUTING_INDEX == 0.35`), and deterministic recommendations (unevidenced docs to `rhythm()`, the most rhythmic document routed first to the cadence / delivery review when it reads `"rhythmic"` on the engine's own gate, a saj rhyme carried 2+ times to an editorial-policy decision, a saj-free corpus to a confirmation note, and 2+ rhythmic documents to a delivery / performance-fit check); both layers carry `to_dict()`/`to_json()`/`summary()`, byte-identical JSON per corpus (verified across three PYTHONHASHSEED values), an empty iterable as a valid zero report and the shared `InvalidTextError` contract (bare str rejected, non-str members rejected with the index); wiring: RhythmCorpusAnalyzer engine in aranorm.analysis promoted to the top level with its report and docs, a dedicated capability-manifest section, a new CLI command `rhythmreport` (89 commands), exports now 377 at the top level and 262 in aranorm.analysis (58 analyze_* names); docs: new deep guides docs/corpus_rhythm.md + docs/ar/corpus_rhythm.md with executed examples (all values captured from real executions on 1.71.0), corpus-rhythm sections in docs/api.md + docs/ar/api.md with symbol-index rows, a corpus-rhythm FAQ entry in docs/faq.md and docs/ar/faq.md, and the corpus-rhythm rows/bullets added to docs/index.md and docs/ar/index.md, README/README_AR counts refreshed (377 exports, 89 commands, 262 analysis names, 22 corpus surfaces), llms.txt header counts updated (53 analyzer engines, 58 one-shot analyze_* in analysis, 22 corpus surfaces, 377 exports, 89 CLI commands) with the corpus_rhythm bullet added, llms-full.txt regenerated (87 docs, version 1.71.0) with the corpus-rhythm section added to the build script reading order; tests: 40 new tests in tests/test_corpus_rhythm.py covering zero drift, the evidence gate, triage tie rules, the dominant-rhymes cap over an 11-stem corpus, determinism across hash seeds, CLI JSON payloads and error paths, validation and surface wiring, plus count pins updated across the suite; quality gates: flake8 clean, mypy clean, black clean, wheel+sdist built, twine check PASSED, installed-package smoke test green.

## [1.70.0] — 2026-12-28

v1.70.0 — one-call corpus attached pronouns: `corpus_pronouns(texts)` answers the style-desk routing question the signals toolkit had never computed as one report — which documents carry attached-pronoun texture (and how much), which read pronoun-free, which grammatical roles and which attached forms dominate the corpus voice, and where should a voice / audience review start — in one call over the exact clitic engine behind the `pronouns()` one-shot (`analyze_pronouns` — offset-true mentions, per-word decompositions, role statistics, density labels; zero drift with `pronouns()`: the offset-true mentions `text[mention.start:mention.end] == mention.text`, the per-document `pronoun_count`, `token_count`, `pronoun_ratio`, the engine's own `label` and the per-role `by_role` counts transfer field-for-field — the echoed `text` and the full per-token decomposition table stay on the single-text surface, so the report is position-addressed); corpus aggregates: the honest evidenced/unevidenced split with the engine-native blank-document gate (every non-blank document IS measured — a `pronoun_count` of zero is a real zero reading, a pronoun-free document, never a default), `total_pronouns` over `docs_with_pronouns`, `mean_pronoun_ratio` with its population spread, the length-weighted `corpus_pronoun_density` over `total_words`, the aggregated `role_distribution` (the engine's grammatical role vocabulary) ranked count-descending with lexicographic ties, the `dominant_pronouns` table of distinct attached forms ranked by corpus-wide occurrence (lexicographic ties, `PRONOUNS_REPORT_LIMIT == 10`), most-pronoun-rich/least-pronoun-rich triage with the earlier-index tie rule, the `pronoun_rich_docs` count on the engine's own density label (ratio >= 0.15), and deterministic recommendations (unevidenced docs to `pronouns()`, the most pronoun-rich document routed first to the audience / narrative-voice review when it carries 3+ attached pronouns (`PRONOUN_RICH_DOC_THRESHOLD`), the dominant role named as the voice / point-of-view audit route, a recurring attached form carried 2+ times to an editorial-policy decision, a pronoun-free corpus to a confirmation note, a pronoun-sparse corpus (mean ratio < 0.05) to a register audit note, and 2+ pronoun-rich documents to an audience-fit check); both layers carry `to_dict()`/`to_json()`/`summary()`, byte-identical JSON per corpus (verified across three PYTHONHASHSEED values), an empty iterable as a valid zero report and the shared `InvalidTextError` contract (bare str rejected, non-str members rejected with the index); wiring: PronounsCorpusAnalyzer engine in aranorm.analysis promoted to the top level with its report and docs, a dedicated capability-manifest section, a new CLI command `pronounsreport` (88 commands), exports now 371 at the top level and 256 in aranorm.analysis (56 analyze_* names); docs: new deep guides docs/corpus_pronouns.md + docs/ar/corpus_pronouns.md with executed examples (all values captured from real executions on 1.70.0), corpus-pronouns sections in docs/api.md + docs/ar/api.md with symbol-index rows, a corpus-pronouns FAQ entry in docs/faq.md and docs/ar/faq.md, a duplicated corpus-numbers bullet removed from docs/index.md (a 1.69.0 leftover) and the corpus-pronouns rows/bullets added to docs/index.md and docs/ar/index.md, README/README_AR counts refreshed (371 exports, 88 commands, 256 analysis names, 21 corpus surfaces), llms.txt header counts updated (51 analyzer engines, 57 one-shot analyze_* in analysis, 21 corpus surfaces, 371 exports, 88 CLI commands, 4,621 tests) with the corpus_pronouns bullet added, llms-full.txt regenerated (86 docs, version 1.70.0) with the corpus-pronouns section added to the build script reading order; tests: 42 new tests in tests/test_corpus_pronouns.py covering zero drift, the evidence gate, triage tie rules, determinism across hash seeds, CLI JSON payloads and error paths, validation and surface wiring, plus count pins updated across the suite; test suite 4,621 passed + 14 optional-backend skips; quality gates: flake8 clean, mypy clean, black clean, wheel+sdist built, twine check PASSED, installed-package smoke test green.

## [1.69.0] — 2026-12-27

v1.69.0 — one-call corpus quantification: `corpus_numbers(texts)` answers the data-desk routing question the signals toolkit had never computed as one report — "which documents are data-backed (quantified) and which read vague, how much quantification texture the corpus carries overall, which numeral systems and number categories it leans on, and which numeric expressions dominate?" — in one call over the exact default `NumericAnalyzer` engine (zero drift with `numbers()`: `NumericResult` carries no echoed text, so the whole measurement surface transfers — the offset-true numeric spans `text[span.start:span.end] == span.text`, the per-category counts, the `digit_system_mix` signal, the per-document `numeric_density` and the `word_count`); `number_count` counts the digit-led expressions plus the written number words — written words are scored without offset spans so they appear in `category_distribution` only, never in `dominant_numbers`; corpus aggregates: the honest evidenced/unevidenced split with the engine-native blank-document gate (every non-blank document IS measured — a `number_count` of zero is a real zero reading, a vague number-free document, never a default), `total_numbers` over `docs_with_numbers`, `mean_number_count` with its population spread, the length-weighted `corpus_numeric_density` over `total_words`, the aggregated seven-category `category_distribution` ranked count-descending with lexicographic ties (`NUMBER_CATEGORY_ORDER` vocabulary), the `dominant_numbers` table ranked by corpus-wide occurrence (lexicographic ties, `NUMBERS_REPORT_LIMIT == 10`), most-quantified/least-quantified triage with the earlier-index tie rule, and deterministic recommendations (unevidenced to `numbers()`, a 3+-number (`HEAVY_NUMBER_DOC_THRESHOLD`) most-quantified document to the fact-check / data review with its spans as the audit trail, the dominant category as the numeric-audit route, mixed Western/Arabic-Indic documents to a numeral-system normalization pass, a fixed figure carried 2+ times to an editorial-policy decision, and a number-poor corpus at or below `CLEAN_CORPUS_THRESHOLD == 0.02` density to an evidence-trail audit note); both layers carry `to_dict()`/`to_json()`/`summary()`, byte-identical JSON per corpus (verified across three PYTHONHASHSEED values), an empty iterable as a valid zero report and the shared `InvalidTextError` contract (bare `str` rejected, non-`str` members rejected with the index); engine accuracy fix in `NumericAnalyzer` (the digit-run honesty fix): the Western digit pattern used to lead with a 1-3-digit alternative, so any plain run longer than three digits was chunked every three digits ("2023" -> "202" + "3", "123456" -> "123" + "456" + ...) corrupting offsets, counts and density on serial numbers, years, phone-like runs and long statistics; the pattern now leads with the full run so one Western digit run of any length is ONE span with grouping (1,234) and decimal (1.5) shapes preserved; wiring: `NumbersCorpusAnalyzer` engine in `aranorm.analysis` promoted to the top level with its report and docs, a dedicated capability-manifest section, a new CLI command `numbersreport` (87 commands), exports now 365 at the top level and 250 in `aranorm.analysis` (56 `analyze_*` names); docs: new deep guides docs/corpus_numbers.md + docs/ar/corpus_numbers.md with executed examples (all values captured from real executions on 1.69.0), corpus_numbers sections in docs/api.md + docs/ar/api.md, five FAQ entries added for the corpus surfaces shipped since 1.67.0 (corpus_roots / corpus_idioms / corpus_dates / corpus_figurative / corpus_numbers), a duplicated corpus-numbers row removed from docs/index.md and docs/ar/index.md, new command section in docs/cli.md + docs/ar/cli.md, indexes/README/AI-guide/CHANGELOG refreshed, llms.txt header counts corrected (250-name analysis toolkit, 51 analyzer engines, 56 one-shot `analyze_*`, 20 corpus surfaces, 4,578 tests) and llms-full.txt regenerated (85 docs, version 1.69.0, back-filling the corpus_dates and corpus_figurative sections 1.68.0 had shipped without); tests: 47 new tests in tests/test_corpus_numbers.py covering zero drift, the evidence gate, triage tie rules, determinism across hash seeds, CLI JSON payloads, validation and surface wiring (4,578 passing total)

## [1.68.0] — 2026-12-27

v1.68.0 — one-call corpus temporal coverage + one-call corpus rhetorical figures (two surfaces in one release): `corpus_dates(texts)` answers the fact-check routing question the signals toolkit had never computed as one report — "which documents carry calendar dates, which calendars (Hijri/Gregorian/numeric) the corpus leans on, which years dominate the coverage window, and which documents are date-free?" — in one call over the exact default `DateAnalyzer` engine (zero drift: every carried per-document field is field-identical to `dates(t)` — `DateResult` carries no echoed text, so the whole measurement surface transfers: the offset-true date records `text[span.start:span.end] == span.raw` with `raw`/`kind`/`day`/`month`/`year`/`month_name`/`gregorian_iso`/`hijri_iso`/`note`, the per-kind counts `hijri_count`/`gregorian_count`/`numeric_count`, the sorted distinct `calendars`, the `years` vocabulary, the `iso_dates` stream and the `word_count`); corpus aggregates: the honest evidenced/unevidenced split where the gate is engine-native — the extractor short-circuits blank documents (empty or whitespace-only) so they are covered by `unevidenced` while every non-blank document IS measured (a `date_count` of zero is a real zero reading and punctuation-only documents are measured too) — the corpus-wide `total_dates` over `docs_with_dates`, the mean `date_count` with its population spread over the documents with evidence, the aggregated `calendar_distribution` ranked count-descending with lexicographic ties, the `dominant_years` table (`year`/`occurrences`) ranked by corpus-wide occurrence with ties resolving to the earlier year and capped at `DATE_REPORT_LIMIT == 10`, the corpus temporal window `earliest_year`/`latest_year`, the most-dated/least-dated triage entry points with the earlier-index tie rule, and deterministic recommendations (blank corpora to `dates()`, unevidenced docs to `dates()`, a document carrying 3+ dates (`HEAVY_DATE_DOC_THRESHOLD == 3`) to the fact-check/timeline review, the dominant calendar kind named as the calendar-audit route, a year appearing 3+ times to a temporal-scope policy decision, a date-free corpus to a confirmation note, and mixed Hijri+Gregorian documents to a conversion-alignment audit with the engine's ±1-day tabular note); `corpus_figurative(texts)` answers the style-audit routing question the rhetoric toolkit had never computed as one report — "which documents lean on rhetorical figures (simile/antithesis/synonymy/refrain), how much figurative texture the corpus carries overall, and which documents read plain and literal?" — in one call over the exact default `FigurateAnalyzer` engine (zero drift: every carried per-document field is field-identical to `figurate(t)` — the `figure_index`, the plain/moderate/rich `label`, the first-occurrence `figures` view, the offset-true `occurrences`, the four per-figure counts, `takrir_words` and the `word_count`; the engine's `traces` configuration echo deliberately dropped because the report is position-addressed); corpus aggregates: the honest evidenced/unevidenced split with the same engine-native blank-document gate, the corpus-wide `total_figures` over `docs_with_figures`, the mean `figure_index` with its population spread over the documents with evidence, the aggregated `figure_distribution` (simile/tibaq/taraduf/takrir) ranked count-descending with lexicographic ties, the `label_distribution` in the canonical richness order (plain → moderate → rich), the most-figurative/most-literal triage entry points with the earlier-index tie rule, and deterministic recommendations (blank corpora to `figurate()`, unevidenced docs to `figurate()`, a document carrying 3+ figures (`HEAVY_FIGURE_DOC_THRESHOLD == 3`) to a style review, the dominant figure family named as the style-audit route, a figure-free corpus to a plain-register confirmation, and rich-labeled documents to a literary-breadth entry point); both surfaces carry `to_dict()`/`to_json()`/`summary()`, byte-identical JSON per corpus (verified across three `PYTHONHASHSEED` values), an empty iterable as a valid zero report and the shared `InvalidTextError` validation contract (a bare `str` rejected, non-`str` members rejected with the index); wiring: both engines (`DateCorpusAnalyzer`/`FigurativeCorpusAnalyzer` in `aranorm.analysis`) promoted to the top level with their reports and docs, two dedicated `capabilities --json` sections, two new CLI commands `datesreport` and `figuratereport` (86 commands now), exports now 357 at the top level and 243 in `aranorm.analysis`; docs: new deep guides `docs/corpus_dates.md` + `docs/corpus_figurative.md` with full Arabic mirrors `docs/ar/corpus_dates.md` + `docs/ar/corpus_figurative.md` (88 Arabic guides + 82 English deep guides), `corpus_dates`/`corpus_figurative` sections in `docs/api.md` + `docs/ar/api.md`, new command sections in `docs/cli.md` + `docs/ar/cli.md`; tests: 57 new tests (`tests/test_corpus_dates.py` + `tests/test_corpus_figurative.py`) covering zero drift, the evidence gate, triage tie rules, determinism across hash seeds, CLI JSON payloads, validation and surface wiring.

## [1.67.0] — 2026-12-26

v1.67.0 — one-call corpus roots + one-call corpus idioms (two surfaces in one release, compensating the skipped 13:00 cycle): `corpus_roots(texts)` answers the language-desk routing question the root toolkit had never computed as one report — "which documents derive their vocabulary richly from distinct trilateral roots, how much derivation texture the corpus carries overall, and which documents read templated or boilerplate?" — in one call over the exact default `RootDensityAnalyzer` engine (zero drift: every carried per-document field is field-identical to `roots(t).to_dict()` — the `root_count`/`unique_roots`/`hapax_ratio`/`top_root`/`diversity_index`/`label`); corpus aggregates: the honest evidenced/unevidenced split where the gate is engine-native — the analyzer returns its zero-content default when fewer than the shared engine gate `ROOT_MIN_WORDS == 3` content tokens are examined (== `RootDensityAnalyzer().minimum_words`), so empty/stop-words-only/digit-only/Latin-only documents are covered by `unevidenced` while every at-or-above-gate document IS measured — the corpus-wide distinct-root vocabulary `corpus_unique_roots` over the `total_examined` content tokens, the mean `unique_roots`/`hapax_ratio`/`diversity_index` with their population spreads over the documents with evidence, the `dominant_roots` table (`root`/`occurrences`/`documents`) ranked by corpus-wide occurrence with lexicographic ties and capped at `ROOT_REPORT_LIMIT == 10` (the occurrence stream replays the engine's exact token pipeline through the engine's own helpers `_WORD_RE`/`_SKIP_TOKENS`/`_strip_prefixes`/`_strip_article`/`extract_root`, so the table and the per-document verdicts can never disagree), the aggregated `label_distribution` in canonical richness order (`root_rich` | `moderate` | `sparse`), the `richest`/`most_repetitive` triage entry points with the earlier-index tie rule (`None` when no document carries evidence), and deterministic recommendations (unevidenced docs to `roots()`, the richest document named as the corpus' literary breadth entry point, a most-repetitive document below the shared engine gate `REPETITIVE_DIVERSITY_THRESHOLD == 0.3` (== the analyzer's `root_sparse_threshold`) to a boilerplate inspection, a root driving 2+ occurrences to a derivational-family inspection, and a root-rich corpus (mean diversity >= 0.6) to a publication-grade go-ahead); and `corpus_idioms(texts)` answers the register-audit routing question the idiom toolkit had never computed as one report — "which documents lean on idioms and fixed expressions, which canonical forms and categories the corpus leans on, and which documents read boilerplate in their fixed phrasing?" — in one call over the exact default `IdiomAnalyzer` engine (zero drift: every carried per-document field is field-identical to `idioms(t)` for every measured document — the offset-addressable `IdiomSpan` spans with exact source-true offsets (`text[span.start:span.end] == span.text`), the `idiom_count`, the first-occurrence `unique_idioms` and the `categories` view — with the echoed `original_text` deliberately dropped because the report is position-addressed, not text-addressed, the same doctrine as `LoanwordDoc`); corpus aggregates: the honest evidenced/unevidenced split where the gate is engine-native — the detector short-circuits blank documents (empty or whitespace-only) → `unevidenced`, while every non-blank document IS measured, so an `idiom_count` of zero is a real zero reading (no fixed expressions found), never a default (punctuation-only documents are measured too) — the corpus-wide `total_idioms` over the `docs_with_idioms` documents that carry any, the `mean_idiom_count` with its population spread over the documents with evidence, the `dominant_idioms` ranked by corpus-wide occurrence over the canonical dictionary form (ties resolve to the lexicographically earlier form; capped at `IDIOM_REPORT_LIMIT == 10`), the aggregated `category_distribution` ranked count-descending with lexicographic ties for cross-process determinism, the `most_idiomatic`/`plainest` triage entry points with the earlier-index tie rule, and deterministic recommendations (blank-only corpora to `idioms()`, unevidenced docs to `idioms()`, a most-idiomatic document at or above `HEAVY_IDIOM_DOC_THRESHOLD == 3` to a register review with its spans as the audit trail, a canonical form carried 2+ times (`BOILERPLATE_IDIOM_THRESHOLD == 2`) to an editorial-policy decision, a zero-idiom corpus to a formal-register confirmation, and the dominant category named as the register-audit route); the idiom surface is documented as the spell-check companion: idioms are not spelling errors, so a corpus with heavy idiom coverage and a `corpus_spelling()` pass reads together — the idiom spans name exactly which offsets the spelling pass must skip (`IdiomAnalyzer.is_idiom_covered`); byte-identical `to_json()` per corpus across three `PYTHONHASHSEED` values for both surfaces; empty corpus a valid zero report, bare `str` / non-`str` members raise `InvalidTextError` with index reporting; new modules `aranorm.corpus_roots` + `aranorm.corpus_idioms` re-exported top-level (`corpus_roots` + `RootCorpusReport`/`RootCorpusAnalyzer`/`RootDoc` and `corpus_idioms` + `IdiomCorpusReport`/`IdiomCorpusAnalyzer`/`IdiomDoc`) — 349 named exports; `analyze_corpus_roots` + `analyze_corpus_idioms` in the analysis namespace (53 `analyze_*` names, 33 top-level one-shots unchanged) plus `ROOT_MIN_WORDS`/`ROOT_REPORT_LIMIT`/`ROOT_LABEL_ORDER`/`REPETITIVE_DIVERSITY_THRESHOLD` and `IDIOM_REPORT_LIMIT`/`HEAVY_IDIOM_DOC_THRESHOLD`/`BOILERPLATE_IDIOM_THRESHOLD` (231 analysis-namespace names); new CLI commands `rootsreport` + `idiomsreport` (84 commands); capability manifest `corpus_roots` + `corpus_idioms` sections; bilingual guides `docs/corpus_roots.md` + `docs/ar/corpus_roots.md` and `docs/corpus_idioms.md` + `docs/ar/corpus_idioms.md` with executed examples (all values captured from real executions on 1.67.0); cli.md (EN/AR) `rootsreport` + `idiomsreport` blocks + bash completion synced to 84 commands; indexes EN/AR + README (corpus-roots/corpus-idioms bullets EN+AR + stable facts 349 exports/84 commands/231 analysis names/49 engines/53 one-shots + tests badge 4,418 -> 4,474) + stale counts refreshed (llms.txt header 341->349 exports, 82->84 commands, 256->231 analysis names, 44->49 engines, 48->53 one-shots, api.md 341->349, analysis.md 256->231) + FAQ starter counts; llms-full.txt regenerated (82 docs, version 1.67.0, no missing files) with the corpus-roots and corpus-idioms sections added to the build script reading order; 27 new tests in `tests/test_corpus_roots.py` + 28 new tests in `tests/test_corpus_idioms.py` + count pins updated across 48 existing test files (341 -> 349 exports, 82 -> 84 commands, 216 -> 231 analysis names, named 340 -> 348 / union 348 -> 356) + analyze_* expected-set pins (`analyze_corpus_roots`, `analyze_corpus_idioms`); test suite 4,489 collected (4,474 passed + 15 optional-backend skips); version pins refreshed (pyproject/CITATION/__version__ 1.66.0 -> 1.67.0, docs/index.md + docs/ar/index.md headers)

## [1.66.0] — 2026-12-26

v1.66.0 — one-call corpus loanwords: `corpus_loanwords(texts)` answers the language-desk routing question the loanword toolkit had never computed as one report — "which documents lean on Arabicised loanwords or Latin-script insertions, what is the corpus-wide foreign-vocabulary load, and which documents need a transliteration/replacement pass first?" — in one call over the exact default `LoanwordAnalyzer` engine (zero drift: every carried per-document field is field-identical to `loans(t).to_dict()` — the offset-addressable spans with their exact source-true offsets (`text[span.start:span.end] == span.text`), the `loanword_count`/`latin_count`, the `loanword_ratio`/`latin_ratio`/`foreign_density`, the canonical `samples`, the `word_count` and the `pure_arabic`/`loanwords`/`mixed` label — keeping the typed `index` plus the derived `loanword_spans`/`latin_spans` splits, and dropping nothing, because the engine result carries no echoed text: the report is position-addressed, not text-addressed, the same doctrine as `FillerDoc`); corpus aggregates: the honest evidenced/unevidenced split where the gate is engine-native — the ratios' denominator is the detector's own token stream (Arabic words, Latin words and digit runs), so a document without a single token (empty, whitespace-only or punctuation-only) yields the engine's zero-content defaults (zero foreign load and the flattering `pure_arabic` label) and is covered by `unevidenced`, while digit-only and Latin-only documents ARE measured because their tokens genuinely enter the detector (a Latin-only document earns a real `latin_ratio == 1.0` reading and the `mixed` label; a digit-only document earns a real zero) — the corpus-wide `foreign_load` (total loanword hits + total Latin fragments / total tokens over the documents with evidence — the length-weighted counterpart of the per-document `foreign_density`, long documents weighing proportionally), the `mean_loanword_ratio`/`mean_latin_ratio`/`mean_foreign_density` with their population spreads over the documents with evidence, the `total_words`/`total_loanwords`/`total_latin` counts, the `dominant_loanwords` ranked by corpus-wide occurrence over the canonical dictionary form (attached prefixes peeled, alef variants unified; ties resolve to the lexicographically earlier form; capped at `LOANWORD_REPORT_LIMIT == 10`) and the `dominant_latin` over the lowercased surface, the aggregated `label_distribution` in canonical severity order (`pure_arabic` | `loanwords` | `mixed`, always summing to `evidenced`), the `most_foreign`/`purest` triage entry points with the earlier-index tie rule (`None` when no document carries evidence; identical densities make the two endpoints coincide), and deterministic recommendations (unevidenced docs to `loans()`, a most-foreign document at or above the shared engine-native gate `FOREIGN_DOC_THRESHOLD == 0.15` to a review pass with its spans as the audit trail, a loanword carried 2+ times corpus-wide to a transliterate-or-replace-at-the-source inspection, a Latin fragment carried 2+ times to a fixed-rendering decision, and a clean corpus at or below the shared `CLEAN_CORPUS_THRESHOLD == 0.02` to a publication-ready go-ahead); byte-identical `to_json()` per corpus across three `PYTHONHASHSEED` values; empty corpus a valid zero report, bare `str` / non-`str` members raise `InvalidTextError` with index reporting; new module `aranorm.corpus_loanwords` re-exported top-level (`corpus_loanwords` + `LoanwordCorpusReport`/`LoanwordCorpusAnalyzer`/`LoanwordDoc`) — 341 named exports; `analyze_corpus_loanwords` in the analysis namespace (51 `analyze_*` names, 33 top-level one-shots unchanged) plus `LOANWORD_REPORT_LIMIT`/`FOREIGN_DOC_THRESHOLD`/`LOANWORD_LABEL_ORDER` (216 analysis-namespace names); the shared clean-corpus gate `CLEAN_CORPUS_THRESHOLD` reused by identity; new CLI command `loansreport` (82 commands); capability manifest `corpus_loanwords` section; bilingual guides `docs/corpus_loanwords.md` + `docs/ar/corpus_loanwords.md` with executed examples (all values captured from real executions on 1.66.0); api.md (EN/AR) corpus-loanwords sections + symbol-index rows; cli.md (EN/AR) `loansreport` block + bash completion synced to 82 commands; indexes EN/AR (78 deep guides / 84 Arabic) + README (one-call heading + corpus-loanwords bullets EN+AR + stable facts 341 exports/82 commands/256 analysis names/44 engines/48 one-shots + tests badge 4,346 -> 4,418) + README_AR (4,418 tests, 82 commands, 341/256 pins, stale 67/68-command intro lines refreshed, executed-example version stamp re-executed on 1.66.0) + FAQ (a corpus-loanwords entry added; starter FAQ counts refreshed to 1.66.0/82 commands/4,418 tests); llms.txt header/index/counts updated (43->44 engines, 47->48 one-shots, 249->256 analysis names, 81->82 commands, 337->341 exports, 4,346->4,418 tests, corpus-loanwords bullet added); llms-full.txt regenerated (80 docs, version 1.66.0, no missing files) with the corpus-loanwords section added to the build script reading order; stale install pins refreshed (deployment guides EN/AR 1.65.0 -> 1.66.0, ai-assistants export counts 337 -> 341 with `corpus_loanwords()` added to the chain); **engine accuracy fix in `LoanwordAnalyzer._strip_attached_prefixes` (1.66.0)**: the second strip layer used to peel another prefix unconditionally, so after the definite article was removed the stem's own first consonant was eaten whenever it read like a conjunction letter — `الكمبيوتر` -> `مبيوتر`, `اللابتوب` -> `ابتوب`, `الفيديو` -> `يديو`, `الكوبون` -> `وبون`, `الفيسبوك` -> `يسبوك` — and the dictionary entry was missed; the stripper now decides the shape once (glued conjunction+article, the assimilated `لل` head, bare conjunction, bare article) so the stem is never touched — article+loan recall on real-prose shapes is measurably higher with zero regression on the previously-matching shapes (`التليفون`، `والراديو`، `بالتلفزيون`، `ونورمال` all still match); 59 new tests in `tests/test_corpus_loanwords.py` + 14 new stripper tests in `tests/test_lexis_surface.py` + count pins updated across 40+ existing test files (337 -> 341 exports, 81 -> 82 commands, 209 -> 216 analysis names, named 336 -> 340 / union 344 -> 348) + analyze_* expected-set pins (`analyze_corpus_loanwords`) + manifest top-level-keys and CLI-count pins; test suite 4,434 collected (4,418 passed + 16 optional-backend skips); version pins refreshed (pyproject/CITATION/__version__ 1.65.0 -> 1.66.0, docs/index.md + docs/ar/index.md headers)

## [1.65.0] — 2026-12-26

v1.65.0 — one-call corpus fillers: `corpus_fillers(texts)` answers the editorial-routing question the filler toolkit had never computed as one report — "which documents are padded with filler phrases and defective repetitions, what is the corpus-wide noise load, and which documents need a trimming pass first?" — in one call over the exact default `FillerAnalyzer` engine (zero drift: every carried per-document field is field-identical to `fillers(t).to_dict()` — the offset-addressable `filler_spans` and `repetition_spans` with their exact source-true offsets (`text[span.start:span.end] == span.text`), the `filler_count`/`repetition_count`, the `filler_density`/`repetition_density`, the `word_count` and the `clean`/`repetitive`/`filler_heavy` label — keeping the typed `index` and dropping nothing, because the engine result carries no echoed text: the report is position-addressed, not text-addressed, the same doctrine as `SpellingDoc`); corpus aggregates: the honest evidenced/unevidenced split where the gate is engine-native — the densities' denominator is the detector's own token stream (Arabic words, Latin words and digit runs), so a document without a single token (empty, whitespace-only or punctuation-only) yields the engine's zero-content defaults (zero noise and the flattering `clean` label) and is covered by `unevidenced`, while digit-only and Latin-only documents ARE measured because their tokens genuinely enter the repetition engine (a repeated brand name or number is a real defective repetition) and their zero densities are real zero readings, never a default — the corpus-wide `noise_rate` (total filler hits + total defective repetitions / total tokens over the documents with evidence — the length-weighted counterpart of the per-document `filler_density + repetition_density`, long documents weighing proportionally), the `mean_filler_density` and `mean_repetition_density` with their `filler_density_std`/`repetition_density_std` population spreads over the documents **with evidence**, the `total_words`/`total_fillers`/`total_repetitions` counts, the `dominant_fillers`/`dominant_repetitions` — the distinct entries aggregated by corpus-wide occurrence over the engine-normalised form (diacritics stripped and alef variants unified, the same normalisation the matcher runs, so diacritic variants of one phrase count together; a phrase matched N times across the corpus counts N times; ties resolve to the lexicographically earlier entry; capped at `FILLER_REPORT_LIMIT == 10`), the aggregated `label_distribution` in canonical severity order (`clean` | `repetitive` | `filler_heavy`, always summing to `evidenced`, absent labels omitted), and the `most_padded`/`cleanest` triage entry points (highest/lowest combined noise density over the documents with evidence) with the earlier-index tie rule (`None` when no document carries filler evidence; identical densities make the two endpoints coincide); deterministic recommendations route the next step (all-unevidenced corpora to a `fillers()` verification, unevidenced stragglers to an individual review, a most-padded document at or above `PADDED_DOC_THRESHOLD == 0.10` — the engine's own `filler_heavy` gate — to a trim pass with its `filler_spans`/`repetition_spans` as the audit trail before downstream modeling, a dominant phrase carried 2+ times to a fix-at-the-source inspection, a dominant repeated word carried 2+ times to a rewrite, and an already-clean corpus (noise rate at or below the shared `CLEAN_CORPUS_THRESHOLD == 0.02`) to a publication-ready go-ahead); byte-identical `to_json()` per corpus across processes under three `PYTHONHASHSEED` values; empty iterable a valid zero report (`texts_count == 0`, `most_padded is None`, `summary() == "Empty corpus."`), bare `str` / non-`str` members raise `InvalidTextError` with index reporting; new module `aranorm.corpus_fillers` re-exported top-level (`corpus_fillers` + `FillerCorpusReport`/`FillerCorpusAnalyzer`/`FillerDoc`) — 337 named exports; `analyze_corpus_fillers` in the analysis namespace (50 `analyze_*` names, 33 top-level one-shots unchanged) plus the `FILLER_REPORT_LIMIT`/`PADDED_DOC_THRESHOLD`/`LABEL_ORDER` constants (209 analysis-namespace names); the shared clean-corpus gate `CLEAN_CORPUS_THRESHOLD` lifted into `aranorm.utils.constants` and re-exported from both corpus engines with preserved import paths and object identity; new CLI command `fillersreport` (`-f FILE` + `--json` with a texts echo) routing through the same surface (81 commands); capability manifest `corpus_fillers` section; bilingual guides `docs/corpus_fillers.md` + `docs/ar/corpus_fillers.md` with executed examples (all values captured from real executions on 1.65.0) covering report anatomy, the length-weighted noise-rate semantics, zero drift with source-true spans, the triage tie rules, the engine-native unevidenced honesty rule and its deliberate difference from the spelling gate, the normalised-form dominant aggregation, the label taxonomy, the mean-vs-aggregate distinction, the boundary vs `fillers()`/`style()`/`corpus_quality()`/`search()`, validation/empty/punct-only/Latin-only contracts, JSON round-trips, the CLI session, a trim-pass triage recipe chaining `corpus_fillers()` then the per-document spans, a systematic-source audit recipe, a pre-publication gate recipe, an unevidenced-audit recipe, AI-agent notes and FAQ; api.md (EN/AR) corpus-fillers sections + symbol-index rows; cli.md (EN/AR) `fillersreport` command block + bash completion synced to 81 commands; indexes EN/AR (77 deep guides / 83 Arabic, stale 78-commands pins refreshed to 81) + README (one-call heading + corpus-fillers bullets EN+AR + stable facts 337 exports/81 commands/249 analysis names/43 engines/47 one-shots/77 tools + tests badge 4,303 → 4,346) + README_AR (4,346 tests, 81 commands, 337/249 pins, stale guide counts refreshed) + FAQ (a corpus-fillers entry added); llms.txt header/index/counts updated (42→43 analyzer engines, 46→47 one-shot `analyze_*` with 33 top-level, 242→249 analysis names, 80→81 CLI commands, 333→337 exports, 4,303→4,346 tests, corpus-fillers index bullet added); llms-full.txt regenerated (79 docs, version 1.65.0, no missing files) with the corpus-fillers section added to the build script reading order; stale install pins refreshed (deployment guides EN/AR 1.64.0 → 1.65.0, ai-assistants export counts 333 → 337 with `corpus_fillers()` added to the chain); 58 new tests in `tests/test_corpus_fillers.py` (captured-output basics, zero drift with `analyze_fillers()` per document over every carried field, the everything-carried doctrine with the engine echoing no text, source-true span slicing, the evidenced-only mean/std contracts, the length-weighted noise-rate arithmetic, the triage earlier-index tie rule and the endpoint-coincidence case, the dominant-filler/repetition occurrence ranking with its lexicographic tie, the normalised-form aggregation and the 10-entry cap, the aggregated label distribution across all three labels, the padded / systematic-phrase / systematic-word / clean recommendation rules with their thresholds, the no-evidence recommendation, the honest unevidenced contract and the engine-native digit-only/Latin-only measurement gate, empty/punct-only/generator/single contracts, typed validation with index reporting, the shared-constant identity chain, serialization round-trips, engine/surface identity, repeat-call and cross-process byte-identity under three PYTHONHASHSEED values, CLI zero-drift incl. human/JSON/texts-echo/missing-file/blank-line/help cases, exports/manifest count pins 337/81/209) + count pins updated across 40+ existing test files (333 → 337 exports, 80 → 81 commands, 202 → 209 analysis-namespace names, named 332 → 336 / union 340 → 344) + `analyze_*` expected-set pins (`analyze_corpus_fillers`) + manifest top-level-keys and CLI-count pins; test suite 4,361 collected (4,346 passed + 15 optional-backend skips); version pins refreshed (pyproject/CITATION/`__version__` 1.64.0 → 1.65.0, docs/index.md + docs/ar/index.md headers)

## [1.64.0] — 2026-12-25

v1.64.0 — one-call corpus spelling: `corpus_spelling(texts)` answers the orthography-routing question the spelling toolkit had never computed as one report — "which documents carry spelling issues, what is the corpus-wide error load, and which documents need a correction pass first?" — in one call over the exact default `SpellingAnalyzer` engine (zero drift: every carried per-document field is field-identical to `analyze_spelling(t).to_dict()` — the `corrected_text`, the `total_words`, the `spelling_issues_found`/`unique_issues` counts, the `correct_ratio`, the `corrections` each with its `word`/`replacement`/`count`/`category`/`suggestions`, the `category_distribution` and the `confidence` — keeping the typed `index` and deliberately dropping the echoed `original_text`: the report is position-addressed, not text-addressed, the same doctrine as `SummaryDoc`); corpus aggregates: the honest evidenced/unevidenced split where a document without a single Arabic letter (empty, whitespace-only, punctuation-only, digit-only or Latin-only) yields the engine's zero-content defaults — zero issues and the flattering `correct_ratio == 1.0` — and is covered by `unevidenced` instead of folding a fake 1.0 into any aggregate, the corpus-wide `error_rate` (total applied corrections / total Arabic words over the documents with evidence — the length-weighted counterpart of the per-document `1 - correct_ratio`, long documents weighing proportionally), the `mean_correct_ratio` with its `correct_ratio_std` population spread over the documents **with evidence**, the `total_words`/`total_issues`/`total_unique_rules`/`distinct_corrections` counts, the `dominant_corrections` — the distinct `word->replacement` pairs aggregated by corpus-wide occurrence (a pair applied N times in one document counts N times; ties resolve to the lexicographically earlier pair; capped at `SPELLING_CORRECTION_LIMIT == 10`), the aggregated `dominant_categories` (`hamza` | `waw` | `alef` | `typo`, ordered by count descending then lexicographically), and the `most_error_prone`/`cleanest` triage entry points with the earlier-index tie rule (`None` when no document carries spelling evidence; identical ratios make the two endpoints coincide); deterministic recommendations route the next step (all-unevidenced corpora to an `analyze_spelling()` verification, unevidenced stragglers to an individual review, a most-error-prone document below `ERROR_PRONE_DOC_THRESHOLD == 0.5` to a correction pass with its `corrected_text` audit trail before downstream modeling, a dominant pair carried 2+ times to a fix-at-the-source inspection, and an already-clean corpus (error rate at or below `CLEAN_CORPUS_THRESHOLD == 0.02`) to a publication-ready go-ahead); byte-identical `to_json()` per corpus across processes under three `PYTHONHASHSEED` values; empty iterable a valid zero report (`texts_count == 0`, `most_error_prone is None`, `summary() == "Empty corpus."`), bare `str` / non-`str` members raise `InvalidTextError` with index reporting; new module `aranorm.corpus_spelling` re-exported top-level (`corpus_spelling` + `SpellingCorpusReport`/`SpellingCorpusAnalyzer`/`SpellingDoc`) — 333 named exports; `analyze_corpus_spelling` in the analysis namespace (49 `analyze_*` names, 33 top-level one-shots unchanged) plus the `SPELLING_CORRECTION_LIMIT`/`ERROR_PRONE_DOC_THRESHOLD`/`CLEAN_CORPUS_THRESHOLD` constants; new CLI command `spellingreport` (`-f FILE` + `--json` with a texts echo) routing through the same surface (80 commands); capability manifest `corpus_spelling` section; bilingual guides `docs/corpus_spelling.md` + `docs/ar/corpus_spelling.md` with executed examples (all values captured from real executions on 1.64.0) covering report anatomy, the length-weighted error-rate semantics, zero drift, the triage tie rules, the unevidenced honesty rule, the correction-category taxonomy, the mean-vs-aggregate distinction, the boundary vs `analyze_spelling()`/`normalize()`/`corpus_quality()`/`search()`, validation/empty/punct-only/Latin-only contracts, JSON round-trips, the CLI session, a correction-pass triage recipe chaining `corpus_spelling()` then the per-document `corrected_text`, a systematic-source audit recipe, a pre-processing gate recipe, an unevidenced-audit recipe, AI-agent notes and FAQ; api.md (EN/AR) corpus-spelling sections + symbol-index rows; cli.md (EN/AR) `spellingreport` command block + bash completion synced to 80 commands; indexes EN/AR (76 deep guides / 82 Arabic) + README (one-call heading + corpus-spelling bullets EN+AR + stable facts 333 exports/80 commands/242 analysis names/42 engines/46 one-shots/77 tools + tests badge 4,249 → 4,303) + README_AR (4,303 tests, 80 commands, 333/242 pins, stale guide counts refreshed) + FAQ (a corpus-spelling entry added); llms.txt header/index/counts updated (41→42 analyzer engines, 45→46 one-shot `analyze_*` with 33 top-level, 235→242 analysis names, 79→80 CLI commands, 329→333 exports, 4,249→4,303 tests, corpus-spelling index bullet added); llms-full.txt regenerated (78 docs, version 1.64.0, no missing files) with the corpus-spelling section added to the build script reading order; stale install pins refreshed (deployment guides EN/AR 1.63.0 → 1.64.0, ai-assistants export counts 329 → 333 with `corpus_spelling()` added to the chain); 54 new tests in `tests/test_corpus_spelling.py` (captured-output basics, zero drift with `analyze_spelling()` per document over every carried field, the position-addressed doctrine with the echoed `original_text` deliberately absent, the evidenced-only mean/std contracts, the length-weighted error-rate arithmetic, the triage earlier-index tie rule and the endpoint-coincidence case, the dominant-correction occurrence ranking with its lexicographic tie and the 10-pair cap, the aggregated category distribution across all four categories, the error-prone / systematic-pair / clean recommendation rules with their thresholds, the no-evidence recommendation, the honest unevidenced contract incl. digit-only/Latin-only documents and the mixed Arabic/Latin evidence gate, empty/punct-only/generator/single contracts, typed validation with index reporting, serialization round-trips, engine/surface identity, repeat-call and cross-process byte-identity under three PYTHONHASHSEED values, CLI zero-drift incl. human/JSON/texts-echo/missing-file/blank-line/help cases, exports/manifest count pins 333/80) + count pins updated across 40+ existing test files (329 → 333 exports, 79 → 80 commands, 195 → 202 analysis-namespace names) + `analyze_*` expected-set pins (`analyze_corpus_spelling`) + manifest top-level-keys and CLI-count pins + the analysis-namespace surface pin (named 328 → 332, union 336 → 340); test suite 4,303 collected (4,288 passed + 15 optional-backend skips); version pins refreshed (pyproject/CITATION/`__version__` 1.63.0 → 1.64.0, docs/index.md + docs/ar/index.md headers)

## [1.63.0] — 2026-12-25

v1.63.0 — one-call corpus summarization: `corpus_summarize(texts)` answers the digest-routing question the summarization toolkit had never computed as one report — "what is every document actually saying, how much of the corpus survives the extractive cut, and which documents are so verbose that summarization discards most of them?" — in one call over the exact default `ArabicTextSummarizer` engine (zero drift: every carried per-document field is field-identical to `summarize(t).to_dict()` — the extractive `summary_text`, the kept `summary_sentences` with their TF-IDF `sentence_scores`, the `original_sentence_count`/`summary_sentence_count`, the word-based `compression_ratio` and the `top_keywords` — keeping the typed `index` and deliberately dropping the echoed `original_text`: the report is position-addressed, not text-addressed, the same doctrine as `QualityDoc`); corpus aggregates: the honest evidenced/unevidenced split where a document without a single Arabic letter (empty, whitespace-only, punctuation-only, digit-only or Latin-only) yields the engine's zero-content defaults — an empty summary or a pass-through with compression 0.0 — and is covered by `unevidenced` instead of folding a fake 0.0 into any aggregate, the `mean_compression` with its `compression_std` population spread over the documents **with evidence** (the unevidenced are excluded: their 0.0 is a zero-content default, not a measurement), the aggregate `corpus_compression_ratio` (total kept words / total original words over the documents with evidence — the honest corpus-level counterpart of the engine's word-based per-document ratio, long documents weighing proportionally), the `total_original_sentences`/`total_summary_sentences` counts, the `most_verbose`/`most_succinct` triage entry points with the earlier-index tie rule (`None` when no document carries summarization evidence; identical compressions make the two endpoints coincide), and the `dominant_keywords` — the vocabulary the extractor's selection keyed on across the corpus, ranked by document frequency (a keyword counts once per document regardless of repetitions; ties resolve to the lexicographically earlier keyword; capped at `SUMMARY_KEYWORD_LIMIT == 10`); deterministic recommendations route the next step (all-unevidenced corpora to a `summarize()` verification, unevidenced stragglers to an individual review, all-evidenced single-sentence corpora to sentence-level tools (`search()`, `keywords()`) instead of a pass-through summarization, a most-verbose document below `VERBOSE_DOC_THRESHOLD == 0.3` to a trim-or-split pass before downstream modeling, an already-lean corpus (aggregate compression above `LEAN_CORPUS_THRESHOLD == 0.7`) to a uniform-collection go-ahead with a `search()` wording inspection, and a dominant keyword carried by 2+ documents to a `search(texts, keyword)` context inspection); byte-identical `to_json()` per corpus across processes under three `PYTHONHASHSEED` values; empty iterable a valid zero report (`texts_count == 0`, `most_verbose is None`, `summary() == "Empty corpus."`), bare `str` / non-`str` members raise `InvalidTextError` with index reporting; new module `aranorm.corpus_summarize` re-exported top-level (`corpus_summarize` + `SummaryCorpusReport`/`SummaryCorpusAnalyzer`/`SummaryDoc`) — 329 named exports; `analyze_corpus_summarize` in the analysis namespace (48 `analyze_*` names, 33 top-level one-shots unchanged) plus the `SUMMARY_KEYWORD_LIMIT`/`VERBOSE_DOC_THRESHOLD`/`LEAN_CORPUS_THRESHOLD` constants; new CLI command `summaryreport` (`-f FILE` + `--json` with a texts echo) routing through the same surface (79 commands); capability manifest `corpus_summarize` section; bilingual guides `docs/corpus_summarize.md` + `docs/ar/corpus_summarize.md` with executed examples (all values captured from real executions on 1.63.0) covering report anatomy, the word-based compression semantics and the extractive ~0.3 ceiling, zero drift, the triage tie rules, the unevidenced honesty rule, the mean-vs-aggregate distinction, the digest-routing, the boundary vs `summarize()`/`search()`/`cluster()`/`corpus_quality()`, validation/empty/punct-only/Latin-only contracts, JSON round-trips, the CLI session, a digest-triage recipe chaining `corpus_summarize()` then the per-document summaries, a pass-through audit recipe, a dominant-keyword inspection recipe, a pre-RAG condensation gate recipe, AI-agent notes and FAQ; api.md (EN/AR) corpus-summarization sections + symbol-index rows; cli.md (EN/AR) `summaryreport` command block + bash completion synced to 79 commands; indexes EN/AR (75 deep guides / 81 Arabic) + README (one-call heading + corpus-summarization bullets EN+AR + stable facts 329 exports/79 commands/235 analysis names/41 engines/45 one-shots + tests badge 4,183 → 4,249) + README_AR (4,249 tests, 79 commands, 329/235 pins) + FAQ (a corpus-summarization entry added); llms.txt header/index/counts updated (40→41 analyzer engines, 44→45 one-shot `analyze_*` with 33 top-level, 228→235 analysis names, 78→79 CLI commands, 325→329 exports, 4,183→4,249 tests, corpus-summarization index bullet added); llms-full.txt regenerated (77 docs, version 1.63.0, no missing files) with the corpus-summarization section added to the build script reading order; stale install pins refreshed (deployment guides EN/AR 1.62.0 → 1.63.0, ai-assistants export counts 325 → 329 with `corpus_summarize()` added to the chain); 51 new tests in `tests/test_corpus_summarize.py` (captured-output basics, zero drift with `summarize()` per document over every carried field, the position-addressed doctrine with the echoed `original_text` deliberately absent, the evidenced-only mean/std contracts, the word-based aggregate-compression arithmetic, the triage earlier-index tie rule and the endpoint-coincidence case, the dominant-keyword document-frequency ranking with its lexicographic tie and the 10-keyword cap, the pass-through / lean / most-verbose recommendation rules with their thresholds, the no-evidence recommendation, the honest unevidenced contract incl. digit-only/Latin-only documents and the mixed Arabic/Latin evidence gate, empty/punct-only/generator/single contracts, typed validation with index reporting, serialization round-trips, engine/surface identity, repeat-call and cross-process byte-identity under three PYTHONHASHSEED values, CLI zero-drift incl. human/JSON/texts-echo/missing-file/blank-line/help cases, exports/manifest count pins 329/79) + count pins updated across 40+ existing test files (325 → 329 exports, 78 → 79 commands, 188 → 195 analysis-namespace names) + `analyze_*` expected-set pins (`analyze_corpus_summarize`) + manifest top-level-keys and CLI-count pins + the analysis-namespace surface pin (named 324 → 328, union 332 → 336); test suite 4,249 collected (4,234 passed + 15 optional-backend skips); version pins refreshed (pyproject/CITATION/`__version__` 1.62.0 → 1.63.0, docs/index.md + docs/ar/index.md headers)

## [1.62.0] — 2026-12-25

v1.62.0 — one-call corpus quality: `corpus_quality(texts)` answers the cleanliness-routing question the assessment toolkit had never computed as one report — "how clean is every document, which quality band does the corpus lean towards, and which documents carry no quality evidence at all?" — in one call over the exact default `QualityScoreAnalyzer` engine (zero drift: per-document verdicts field-identical to `quality(t).to_dict()` — the composite `score`, the `excellent`/`good`/`fair`/`poor` band, the eight weighted `components` each with its own `issues`, the aggregated `issues` and `suggestions` and the `analyzed_text_length` — keeping the typed `index`); corpus aggregates: the `label_counts` per-band totals in canonical band order (`excellent` → `good` → `fair` → `poor` — the shape never depends on the input and the four entries always sum to `evidenced`, with the scorer's zero-content default composite 81.28 honestly NOT bucketed: a document without a single Arabic letter — empty, whitespace-only, punctuation-only, digit-only or Latin-only — is covered by `unevidenced` instead), the `mean_score` over all documents (unevidenced contribute 0.0) with its `score_std` population spread, the per-component `mean_component_scores` over the documents with evidence with the `weakest_component`/`strongest_component` named (the corpus' dominant quality weakness and the one pass that pays off first; ties resolve to the earlier canonical component), the `dominant_label` with `dominant_count` (ties resolve to the earlier canonical band — a 1-1 good/fair tie leans good), the `best_quality`/`worst_quality` triage entry points with the earlier-index tie rule (`None` when no document carries quality evidence; identical scores make the two endpoints coincide), and the honest evidenced/unevidenced split; deterministic recommendations route the next step (unevidenced docs to `quality()`, uniform-band corpora as uniform collections or a `search()` wording inspection, mixed-band corpora to label-routed buckets with `cluster()` grouping and `search()` ranking, a poor/fair-dominant corpus to a clean-first pass starting at `worst_quality`, a weak component below 50 naming its matching `normalize()` pass, and an excellent-dominant corpus to a publication-ready go-ahead naming the watchpoint document); byte-identical `to_json()` per corpus across processes under three `PYTHONHASHSEED` values; empty iterable a valid zero report with the canonical all-zero skeletons, bare `str` / non-`str` members raise `InvalidTextError`; new module `aranorm.corpus_quality` re-exported top-level (`corpus_quality` + `QualityCorpusReport`/`QualityCorpusAnalyzer`/`QualityDoc`) — 325 named exports; `analyze_corpus_quality` in the analysis namespace (47 `analyze_*` names, 33 top-level one-shots unchanged) plus the canonical `QUALITY_LABELS` band order and `QUALITY_COMPONENTS` component order; `QualityScoreAnalyzer` gains the `analyze_batch` convenience the other engines expose; new CLI command `qualityreport` (`-f FILE` + `--json` with a texts echo) routing through the same surface (78 commands); capability manifest `corpus_quality` section; bilingual guides `docs/corpus_quality.md` + `docs/ar/corpus_quality.md` with executed examples (all values captured from real executions on 1.62.0); api.md (EN/AR) corpus-quality sections + symbol-index rows; cli.md (EN/AR) `qualityreport` command block + bash completion synced to 78 commands; indexes EN/AR (74 deep guides / 80 Arabic) + README (one-call heading + corpus-quality bullets + stable facts 325 exports/78 commands/223 analysis names + tests badge 4,129 → 4,183) + FAQ (a corpus-quality entry added); llms.txt header/index/counts updated (39→40 analyzer engines, 43→44 one-shot `analyze_*` with 33 top-level, 222→228 analysis names, 77→78 CLI subcommands, 321→325 exports, 4,129→4,183 tests, corpus-quality index bullet added, stale 218/213/217 analysis-name mentions unified to 228); llms-full.txt regenerated (76 docs, version 1.62.0, no missing files) with the corpus-quality section added to the build script reading order; stale install pins refreshed (deployment guides EN/AR 1.61.0 → 1.62.0, ai-assistants export counts 321 → 325 with `corpus_quality()` added to the chain); 54 new tests in `tests/test_corpus_quality.py` + count pins updated across 30+ existing test files (321 → 325 exports, 77 → 78 commands) + `analyze_*` expected-set pins (`analyze_corpus_quality`) + manifest top-level-keys and CLI-count pins + the analysis-namespace surface pin (named 320 → 324, union 328 → 332); version pins refreshed (pyproject/CITATION/`__version__` 1.61.0 → 1.62.0, docs/index.md + docs/ar/index.md headers)

## [1.61.0] — 2026-12-24

v1.61.0 — one-call corpus complexity: `corpus_complexity(texts)` answers the morphology-routing question the lexis toolkit had never computed as one report — "how morphologically demanding is every document, which complexity does the corpus lean towards, and which documents carry no complexity evidence at all?" — in one call over the exact default `ComplexityAnalyzer` engine (zero drift: per-document verdicts field-identical to `analyze_complexity(t).to_dict()` — the diacritic-insensitive `avg_word_length`, `max_word_length`, the `fused_ratio` share, the per-length `length_distribution`, the content `word_count` and the `simple`/`moderate`/`complex` label — keeping the typed `index`); corpus aggregates: the `label_counts` per-label totals in canonical label order (`simple` → `moderate` → `complex` — the shape never depends on the input and the three entries always sum to `evidenced`, with the engine's zero-text default label honestly NOT bucketed: a document with `word_count == 0` is covered by `unevidenced` instead), the `mean_avg_word_length` over all documents (unevidenced contribute 0.0), the `mean_fused_ratio` over the documents with evidence, the `dominant_label` with `dominant_count` (ties resolve to the earlier canonical label — a 1-1 simple/moderate tie leans simple), the `most_complex`/`least_complex` triage entry points with the earlier-index tie rule (`None` when no document carries complexity evidence; identical average lengths make the two endpoints coincide), and the honest evidenced/unevidenced split where a document with no content words — empty, punctuation-only or Latin-only (the engine drops pure-Latin fragments) — is reported as without complexity evidence, never a confident verdict; deterministic recommendations route the next step (unevidenced docs to `analyze_complexity()`, uniform-complexity corpora as uniform collections or a `search()` wording inspection, mixed-complexity corpora to label-routed buckets with `cluster()` grouping and `search()` ranking, a complex-dominant corpus to a simplify-first pass starting at `most_complex` or condensing with `summarize()`, and a simple-leaning corpus to a broad-audience go-ahead naming the watchpoint document); byte-identical `to_json()` per corpus across processes under three `PYTHONHASHSEED` values; empty iterable a valid zero report with the canonical all-zero label skeleton, bare `str` / non-`str` members raise `InvalidTextError`; new module `aranorm.corpus_complexity` re-exported top-level (`corpus_complexity` + `ComplexityCorpusReport`/`ComplexityCorpusAnalyzer`/`ComplexityDoc`) — 321 named exports; `analyze_corpus_complexity` in the analysis namespace (46 analyze_* names, 33 top-level one-shots unchanged) plus the canonical `COMPLEXITY_LABELS` order; new CLI command `complexityreport` (`-f FILE` + `--json` with a texts echo) routing through the same surface (77 commands); capability manifest corpus_complexity section; bilingual guides `docs/corpus_complexity.md` + `docs/ar/corpus_complexity.md` with executed examples (all values captured from real executions on 1.61.0) covering report anatomy, the canonical label order and the sums-to-evidenced invariant, zero drift, the tie rules, the unevidenced honesty rule, the simplify-first routing, the boundary vs `analyze_complexity()`/`cluster()`/`summarize()`/`corpus_readability()`, validation/empty/punct-only/Latin-only contracts, JSON round-trips, the CLI session, a simplify-first triage recipe chaining `corpus_complexity()` then acting on `most_complex`, an unevidenced-audit recipe, a pre-embedding gate recipe, a curriculum-sequencing recipe, AI-agent notes and FAQ; api.md (EN/AR) corpus-complexity sections + symbol-index rows; cli.md (EN/AR) `complexityreport` command block + bash completion synced to 77 commands; indexes EN/AR (73 deep guides / 79 Arabic) + README (one-call heading + corpus-complexity bullets + stable facts 321 exports/77 commands/222 analysis names + tests badge 4,083 -> 4,129) + README_AR stale counts refreshed (4,129 tests, 77 commands, 321/222 export/analysis pins) + FAQ (a corpus-complexity entry added); llms.txt header/index/counts updated (38->39 analyzer engines, 42->43 one-shot analyze_* with 33 top-level, 217->222 analysis names, 76->77 CLI subcommands, 317->321 exports, 4,083->4,129 tests, corpus-complexity index bullet added); llms-full.txt regenerated (75 docs, version 1.61.0, no missing files) with the corpus-complexity section added to the build script reading order; stale install pins refreshed (deployment guides EN/AR 1.60.0 -> 1.61.0, ai-assistants export counts 317 -> 321 with corpus_complexity() added to the chain); 46 new tests in `tests/test_corpus_complexity.py` (captured-output basics, zero drift with `analyze_complexity()` per document, the canonical label order and the sums-to-evidenced invariant, the triage earlier-index tie rule and the endpoint-coincidence case, the dominant-label canonical tie rule, uniform and mixed and simple-leaning and no-evidence recommendations, the honest unevidenced contract incl. Latin-only documents, the mean-over-all-documents and evidenced-only fused-ratio contracts, empty/punct-only/generator/single contracts, typed validation with index reporting, serialization round-trips, engine/surface identity, repeat-call and cross-process byte-identity under three PYTHONHASHSEED values, CLI zero-drift incl. human/JSON/texts-echo/missing-file/blank-line/help cases, exports/manifest count pins 321/77) + count pins updated across 30+ existing test files (317 -> 321 exports, 76 -> 77 commands) + analyze_* expected-set pins (`analyze_corpus_complexity`) + manifest top-level-keys and CLI-count pins + the analysis-namespace surface pin (named 316 -> 320, union 324 -> 328); test suite 4,144 collected (4,129 passed + 15 optional-backend skips); version pins refreshed (pyproject/CITATION/__version__ 1.60.0 -> 1.61.0, docs/index.md + docs/ar/index.md headers)

## [1.60.0] — 2026-12-24

v1.60.0 — one-call corpus keywords: `corpus_keywords(texts)` answers the vocabulary-routing question the keyword toolkit had never computed as one report — "which words dominate every document, which terms characterize the whole corpus, and which documents yield no keyword evidence at all?" — in one call over the exact default `KeywordExtractor` engine the single-text `analyze_keywords()` surface has always exposed (zero drift: the per-document verdicts are field-identical to `analyze_keywords(t).to_dict()` for every document — the keyword table with scores, `top_keywords`, `keyword_count`, `content_word_count`, `stop_word_count` and `coverage_ratio` — keeping the typed `index` and dropping the echoed text); on top of the per-document layer the report adds the corpus aggregates: the `corpus_top_terms` ranked vocabulary table `[term, total_freq, doc_freq]` computed over the engine's canonical keys exactly (the same stop-word processor instance, the same normalisation, the same conservative clitic grouping with its length guards, the same minimum word length — so `والطاقة`/`للطاقة`/`الطاقة`/`طاقة` are ONE corpus term with their combined frequency, exactly as inside one document; a term's reported surface is its most frequent corpus-wide form with ties resolved to the earliest corpus position; the ranking cascade is total frequency descending, then document frequency descending, then earliest appearance — `('طاقة', 4, 1)` outranks `('نظيفة', 2, 2)` which outranks `('الماء', 2, 1)`, and an all-tie corpus collapses to pure appearance order), the `shared_terms` table (`corpus_top_terms` restricted to terms carried by 2+ documents — the thematic glue that names what the corpus is about; a word repeated four times inside ONE document has `doc_freq 1` and stays out of the glue), the `vocabulary_size` / `total_content_tokens` totals (`vocabulary_size == len(corpus_top_terms)` and `total_content_tokens == sum(total_freq)` always), the `mean_coverage` over all documents (unevidenced contribute 0.0), the `most_dense` / `least_dense` triage entry points with the earlier-index tie rule (`None` when no document carries keyword evidence; identical coverages make the two endpoints coincide and suppress the density triangulation), and the honest `evidenced` / `unevidenced` split where a document that yields no keyword — empty, punctuation-only, stop-words-only or shorter than the engine's minimum word length — is reported as *without keyword evidence*, never an invented verdict; deterministic recommendations route the next step (unevidenced docs to `analyze_keywords()`, a glue-heavy corpus (`shared/vocab >= 0.5`) to thematic tagging by `shared_terms` / ranking by `corpus_top_terms`, a scattered corpus to `cluster()` grouping before tagging, a dominant term carried by 2+ documents to a `search(texts, term)` context inspection, and the density-spread triangulation naming the `most_dense`/`least_dense` endpoints when they differ); byte-identical `to_json()` per corpus across processes under three `PYTHONHASHSEED` values; empty iterable a valid zero report with `texts_count == 0`, bare `str` / non-`str` members raise `InvalidTextError`; new module `aranorm.corpus_keywords` re-exported top-level (`corpus_keywords` + `KeywordCorpusReport`/`KeywordCorpusAnalyzer`/`KeywordDoc`) — 317 named exports; `analyze_corpus_keywords` in the analysis namespace (45 `analyze_*` names, 33 top-level one-shots unchanged); new CLI command `keywordreport` (`-f FILE` + `--json` with a `texts` echo) routing through the same surface (76 commands); capability manifest `corpus_keywords` section; bilingual guides `docs/corpus_keywords.md` + `docs/ar/corpus_keywords.md` with executed examples (all values captured from real executions on 1.60.0) covering report anatomy, the ranking cascade and the all-tie collapse, the canonical-key corpus-wide clitic grouping, the shared-term document-spread rule, the triage tie rules, the unevidenced honesty rule, the glue-vs-scattered routing, the boundary vs `analyze_keywords()`/`cluster()`/`search()`, validation/empty/punct-only/stop-words-only contracts, JSON round-trips, the CLI session, a route-then-rank recipe chaining `corpus_keywords()` then `search()` on the dominant term, a thematic-tagging recipe over glue-heavy and scattered corpora, a training-splits-by-density recipe, an unevidenced-audit recipe, AI-agent notes and FAQ; `api.md` (EN/AR) corpus-keywords sections + symbol-index rows; `cli.md` (EN/AR) `keywordreport` command block + bash completion synced to 76 commands; indexes EN/AR (72 deep guides / 78 Arabic) + README (one-call heading + corpus-keywords bullets + stable facts 317 exports/76 commands/217 analysis names + tests badge 4,035 -> 4,083) + README_AR stale counts refreshed (4,083 tests, 76 commands, 317/217 export/analysis pins, the executed-example version stamp 1.59.0 -> 1.60.0); `llms.txt` header/index/counts updated (37->38 analyzer engines, 41->42 one-shot `analyze_*` with 33 top-level, 213->217 analysis names, 75->76 CLI subcommands, 313->317 exports, 4,035->4,083 tests, corpus-keywords index bullet added); `llms-full.txt` regenerated (74 docs, version 1.60.0, no missing files) with the corpus-keywords section added to the build script reading order; stale install pins refreshed (deployment guides EN/AR 1.59.0 -> 1.60.0); 48 new tests in `tests/test_corpus_keywords.py` (captured-output basics, the ranking cascade and all-tie collapse, the canonical-key corpus-wide clitic grouping, the shared-term document-spread rule, zero-drift identity with `analyze_keywords()` per document, surface identity, the triage earlier-index tie rule and the endpoint-coincidence case, glue and scattered and no-evidence recommendations, the honest unevidenced contract, the mean-over-all-documents contract, empty/punct-only/stop-words-only/generator/single contracts, typed validation with index reporting, serialization round-trips, engine/surface identity, repeat-call and cross-process byte-identity under three `PYTHONHASHSEED` values, CLI zero-drift incl. human/JSON/texts-echo/missing-file/blank-line/help cases, exports/manifest count pins 317/76) + count pins updated across 38 existing test files (313 -> 317 exports, 75 -> 76 commands) + `analyze_*` expected-set pins (`analyze_corpus_keywords`) + manifest top-level-keys and CLI-count pins + the top-level surface pin in `test_analysis_exports.py` (named 312 -> 316, union 320 -> 324); test suite 4,098 collected (4,083 passed + 15 optional-backend skips); version pins refreshed (pyproject/CITATION/__version__ 1.59.0 -> 1.60.0, docs/index.md + docs/ar/index.md headers)

## [1.59.0] — 2026-12-23

v1.59.0 — one-call corpus style: `corpus_style(texts)` answers the register-routing question the style toolkit had never computed as one report — "what register is every document written in, which register does the corpus lean towards, and which documents carry no register evidence at all?" — in one call over the exact default `StyleAnalyzer` engine the single-text `style()` surface has always exposed (zero drift: the per-document verdicts are field-identical to `style(text).to_dict()` for every document — the register label, the style index, the three signal intensities and the emoji count — with the evidence lists folded into `formal_count`/`colloquial_count`/`digital_hits` counts, keeping the typed `index`); on top of the per-document layer the report adds the corpus aggregates: the `label_counts` corpus-wide per-label totals in the canonical label order (`formal`/`semi_formal`/`informal`/`mixed`/`digital` — the shape never depends on the input and the five buckets always sum to `evidenced`, with zero-evidence documents covered by `unevidenced` instead), the `formal_side`/`casual_side`/`mixed_count` register split (the three buckets sum to `evidenced`), the honest `assumed_digital_count` flag where a zero-evidence document reads `digital` at index `0.0` — the engine's neutral-band default (assumed, not measured; evidenced digital documents — emoji/slang-bearing texts that genuinely land in the digital band — are bucketed in `label_counts["digital"]`), the `mean_index` over all documents (unevidenced contribute 0.0), the `dominant_label` with `dominant_count` (ties resolve to the earlier canonical label — a 1-1 formal/informal tie leans formal), the `most_formal`/`most_casual` triage entry points with the earlier-index tie rule (`None` when no document carries register evidence), and the honest `evidenced`/`unevidenced` split where a document without any matched marker or signal is reported as *without register evidence*, never a confident verdict; deterministic recommendations route the next step (unevidenced docs to `style()`, uniform-register corpora as uniform collections or a `search()` wording inspection, mixed-register corpora to label-routed buckets with `cluster()` grouping and `search()` ranking, a casual-dominant corpus to a normalize-before-MSA-models pass, a digital-dominant corpus to an emoji/elongation strip, and the register-spread triangulation naming the `most_formal`/`most_casual` endpoints when they differ); byte-identical `to_json()` per corpus across processes under three `PYTHONHASHSEED` values; empty iterable a valid zero report with the canonical all-zero label skeleton, bare `str` / non-`str` members raise `InvalidTextError`; new module `aranorm.corpus_style` re-exported top-level (`corpus_style` + `StyleCorpusReport`/`StyleCorpusAnalyzer`/`StyleDoc`) — 313 named exports; `analyze_corpus_style` in the analysis namespace (44 `analyze_*` names, 33 top-level one-shots unchanged) plus the canonical `STYLE_LABELS` order; new CLI command `stylereport` (`-f FILE` + `--json` with a `texts` echo) routing through the same surface (75 commands); capability manifest `corpus_style` section; bilingual guides `docs/corpus_style.md` + `docs/ar/corpus_style.md` with executed examples (all values captured from real executions on 1.59.0) covering report anatomy, the canonical label order and the sums-to-evidenced invariant, zero drift, the tie rules, the assumed-digital honesty rule, the casual-dominant routing, the boundary vs `style()`/`cluster()`/`corpus_dialects()`, validation/empty/punct-only contracts, JSON round-trips, the CLI session, a route-then-rank recipe chaining `corpus_style()` then `search()` inside the formal bucket, a normalize-the-casual-side recipe over evidenced documents only, a register-aware training-splits recipe, an assumed-digital verification recipe, AI-agent notes and FAQ; api.md (EN/AR) corpus-style sections + symbol-index rows + TOCs renumbered; cli.md (EN/AR) `stylereport` command block + bash completion synced to 75 commands; indexes EN/AR (71 deep guides / 77 Arabic) + README (one-call heading + corpus-style bullets + stable facts 313 exports/75 commands/213 analysis names + tests badge 3,987 -> 4,035) + README_AR stale counts refreshed (3,940 -> 4,035 tests, 73 -> 75 commands, guides pins, the executed-example version stamp 1.18.0 -> 1.59.0) + CHANGELOG; llms.txt header/index/counts updated (36->37 analyzer engines, 40->41 one-shot `analyze_*` with 33 top-level, 208->213 analysis names, 74->75 CLI subcommands, 309->313 exports, 3,987->4,035 tests, corpus-style index bullet added); llms-full.txt regenerated (73 docs, version 1.59.0, no missing files) with the corpus-style section added to the build script reading order; stale install pins refreshed (deployment guides EN/AR 1.58.0 -> 1.59.0, ai-assistants export counts 309 -> 313 with `corpus_style()` added to the one-call chain); 48 new tests in tests/test_corpus_style.py (captured-output basics, the canonical per-label totals order and the sums-to-evidenced invariant, the register split with the assumed-digital honesty flag, zero-drift identity with `style()` per document via to_dict, surface identity, the dominant-label canonical tie rule, the most-formal/most-casual earlier-index tie rule, uniform-register and informal-dominant and digital-dominant and mixed-register and no-evidence recommendations, the honest unevidenced contract, the mean-over-all-documents contract, empty/punct-only/generator/single contracts, typed validation with index reporting, serialization round-trips, engine/surface identity, repeat-call and cross-process byte-identity under three PYTHONHASHSEED values, CLI zero-drift incl. human/JSON/texts-echo/missing-file/blank-line/help cases, exports/manifest count pins 313/75) + count pins updated across 38 existing test files (309 -> 313 exports, 74 -> 75 commands) + `analyze_*` expected-set pins (`analyze_corpus_style`) + manifest top-level-keys and CLI-count pins + the top-level surface pin in test_analysis_exports.py (named 308 -> 312, union 316 -> 320); test suite 4,050 collected (4,035 passed + 15 optional-backend skips); version pins refreshed (pyproject/CITATION/`__version__` 1.58.0 -> 1.59.0, docs/index.md + docs/ar/index.md headers)

## [1.58.0] — 2026-12-23

v1.58.0 — one-call corpus dialect identification: `corpus_dialects(texts)` answers the variety-routing question the dialect toolkit had never computed as one report — "which variety of Arabic does every document carry, which variety does the corpus lean towards, and which documents carry no dialect evidence at all?" — in one call over the exact default `DialectIdentifier` engine the single-text `dialect()` surface has always exposed (zero drift: the per-document verdicts are field-identical to `dialect(text).to_dict()` for every document — the variety label, the confidence and the MSA flag — keeping the typed `index`); on top of the per-document layer the report adds the corpus aggregates: the `label_counts` corpus-wide per-label totals in the canonical label order (`EGY`/`GLF`/`LEV`/`IRQ`/`NOR`/`TUN`/`MSA`/`YEM`/`SDN`/`MTN` — the shape never depends on the input and the ten buckets always sum to `evidenced`, with label-`UNK` documents covered by `unevidenced` instead), the `msa_count`/`dialectal_count` register split, the honest `assumed_msa_count` flag where an `MSA` verdict at confidence exactly `0.40` is the engine's no-marker default (assumed, not measured — positive MSA marker evidence sits above it), the `mean_confidence` over all documents (unevidenced contribute 0.0), the `dominant_label` with `dominant_count` (ties resolve to the earlier canonical label — a 1-1 EGY/GLF tie leans Egyptian), the `most_confident` triage entry point with the earlier-index tie rule (`None` when no document carries dialect evidence), and the honest `evidenced`/`unevidenced` split where an empty or non-Arabic document (label `UNK`, confidence 0.0) is reported as *without dialect evidence*, never a confident verdict; deterministic recommendations route the next step (unevidenced docs to `dialect()`, assumed-MSA docs to a `dialect(supported=[...])` confirmation or `use_camel_tools=True` for model-level accuracy, uniform-variety corpora as uniform collections or a `search()` wording inspection, mixed-variety corpora to label-routed buckets with `cluster()` grouping and `search()` ranking, a dialectal-dominant corpus to a normalize-before-MSA-models pass, and a mixed-register corpus to register separation or the pipeline's `dialect_id` stage); byte-identical `to_json()` per corpus across processes under three `PYTHONHASHSEED` values; empty iterable a valid zero report with the canonical all-zero label skeleton, bare `str` / non-`str` members raise `InvalidTextError`; new module `aranorm.corpus_dialects` re-exported top-level (`corpus_dialects` + `DialectCorpusReport`/`DialectCorpusAnalyzer`/`DialectDoc`) — 309 named exports; `analyze_corpus_dialects` in the analysis namespace (43 `analyze_*` names, 33 top-level one-shots unchanged) plus the canonical `DIALECT_LABELS` order and `MSA_DEFAULT_CONFIDENCE`; new CLI command `dialectreport` (`-f FILE` + `--json` with a `texts` echo) routing through the same surface (74 commands); capability manifest `corpus_dialects` section; bilingual guides `docs/corpus_dialects.md` + `docs/ar/corpus_dialects.md` with executed examples (all values captured from real executions on 1.58.0) covering report anatomy, the canonical label order and the sums-to-evidenced invariant, zero drift, the tie rules, the assumed-MSA honesty rule, the normalize-before-models routing, the boundary vs `dialect()`/`cluster()`/`style()`, validation/empty/punct-only contracts, JSON round-trips, the CLI session, a normalize-first triage recipe, a search-inside-a-route recipe, a register-aware training-splits recipe, an assumed-MSA verification recipe, AI-agent notes and FAQ; `api.md` (EN/AR) corpus-dialects sections + symbol-index rows + TOCs renumbered; `cli.md` (EN/AR) `dialectreport` command block + bash completion synced to 74 commands; indexes EN/AR (70 deep guides / 76 Arabic) + README (one-call heading + corpus-dialects bullets + stable facts 309 exports/74 commands/208 analysis names + tests badge 3,940 -> 3,987) + CHANGELOG; `llms.txt` header/index/counts updated (35->36 analyzer engines, 39->40 one-shot `analyze_*` with 33 top-level, 202->208 analysis names, 73->74 CLI subcommands, 305->309 exports, 3,940->3,987 tests, corpus-dialects index bullet added); `llms-full.txt` regenerated (72 docs, version 1.58.0, no missing files) with the corpus-dialects section added to the build script reading order; stale install pins refreshed (deployment guides EN/AR 1.57.0 -> 1.58.0, ai-assistants export counts 305 -> 309 with `corpus_dialects()` added to the one-call chain); 47 new tests in `tests/test_corpus_dialects.py` (captured-output basics, the canonical per-label totals order and the sums-to-evidenced invariant, the register split with the assumed-MSA honesty flag, zero-drift identity with `dialect()` per document via `to_dict`, surface identity, the dominant-label canonical tie rule, the `most_confident` earlier-index tie rule, uniform-variety and MSA-dominant and mixed-variety and mixed-register and no-evidence recommendations, the honest unevidenced contract, the mean-over-all-documents contract, empty/punct-only/generator/single contracts, typed validation with index reporting, serialization round-trips, engine/surface identity, repeat-call and cross-process byte-identity under three `PYTHONHASHSEED` values, CLI zero-drift incl. human/JSON/texts-echo/missing-file/blank-line/help cases, exports/manifest count pins 309/74) + count pins updated across 36 existing test files (305 -> 309 exports, 73 -> 74 commands) + `analyze_*` expected-set pins (`analyze_corpus_dialects`) + manifest top-level-keys and CLI-count pins; test suite 4,002 collected (3,987 passed + 15 optional-backend skips); version pins refreshed (pyproject/CITATION/`__version__` 1.57.0 -> 1.58.0, docs/index.md + docs/ar/index.md headers)

## [1.57.0] — 2026-12-23

v1.57.0 — one-call corpus readability: `corpus_readability(texts)` answers the difficulty-routing question the assessment toolkit had never computed as one report — "how hard is every document to read, which difficulty does the corpus lean towards, and which documents carry no readability evidence at all?" — in one call over the exact default `ArabicReadabilityAnalyzer` engine the toolkit has always exposed (zero drift: the per-document verdicts are field-identical to `analyze_readability(text).to_dict()` for every document — the 0–100 FARS score where higher is easier, the difficulty label, all sentence/word/vocabulary/complexity metrics and the five detail sub-scores — minus the echoed `text_preview`, keeping the typed `index`); on top of the per-document layer the report adds the corpus aggregates: the `label_counts` corpus-wide per-label totals in the canonical label order (`very_easy`/`easy`/`moderate`/`complex`/`very_complex` — the shape never depends on the input and the five buckets always sum to `evidenced`, with label-`unknown` documents covered by `unevidenced` instead), the `mean_score` over all documents (unevidenced documents contribute 0.0) with its `score_std` population spread, the `mean_sentence_length`/`mean_type_token_ratio` over the documents with evidence, the `dominant_label` with `dominant_count` (ties resolve to the earlier canonical label — a 2-2 easy/moderate tie leans easier), the `easiest`/`hardest` triage entry points with the earlier-index tie rule (`None` when no document carries readability evidence), and the honest `evidenced`/`unevidenced` split where an empty or wordless document (label `unknown`, score 0.0) is reported as *without readability evidence*, never a confident verdict; deterministic recommendations route the next step (unevidenced documents to `analyze_readability()`, uniform-difficulty corpora as uniform collections or a `search()` wording inspection, mixed-difficulty corpora to label-routed buckets with `cluster()` grouping and `search()` ranking, a complex/very_complex-dominant corpus to a simplify-first `summarize()` pass starting at `hardest`, and an easy-dominant corpus to a broad-audience go-ahead naming the watchpoint document); byte-identical `to_json()` per corpus across processes (regression-locked under three `PYTHONHASHSEED` values); empty iterable a valid zero report (with the canonical all-zero label skeleton in `label_counts`), bare `str` / non-`str` members raise `InvalidTextError`; new module `aranorm.corpus_readability` re-exported top-level (`corpus_readability` + `ReadabilityCorpusReport`/`ReadabilityCorpusAnalyzer`/`ReadabilityDoc`) — 305 named exports; `analyze_corpus_readability` in the analysis namespace (42 `analyze_*` names, 33 top-level one-shots unchanged); new CLI command `readabilityreport` (`-f FILE` one document per line + `--json` with a texts echo) routing through the same surface (73 commands); capability manifest `corpus_readability` section; bilingual guide `docs/corpus_readability.md` + `docs/ar/corpus_readability.md` with executed examples (all values captured from real executions on 1.57.0) covering report anatomy, the canonical label order and the always-sums-to-evidenced invariant, zero drift, the canonical tie rules (label leaning and index triage), the unevidenced honesty rule, the complex-dominant simplify-first routing and the easy-dominant broad-audience go-ahead, the `corpus_readability()`-vs-`analyze_readability()`-vs-`quality()`-vs-`batch()` boundary, validation/empty/punct-only contracts, JSON round-trips, the CLI session, a simplify-first triage recipe reading the five detail sub-scores of the hardest document, a search-inside-a-difficulty-route recipe, a curriculum-sequencing recipe and an audience-gate recipe, AI-agent notes and FAQ; api.md (EN/AR) corpus-readability sections + symbol-index rows + TOCs renumbered; cli.md (EN/AR) readabilityreport command block + bash completion synced to 73 commands; indexes EN/AR (69 deep guides / 75 Arabic) + README (one-call heading + corpus-readability bullets + stable facts 305 exports/73 commands/202 analysis names + tests badge 3,900 -> 3,940) + README_AR stale counts refreshed (3,900 -> 3,940 tests, 72 -> 73 commands, 301/198 -> 305/202 export/analysis pins) + CHANGELOG; llms.txt header/index/counts updated (34->35 analyzer engines, 38->39 one-shot `analyze_*` with 33 top-level, 198->202 analysis names, 72->73 CLI subcommands, 301->305 exports, 3,900->3,940 tests, corpus-readability index bullet added); llms-full.txt regenerated (71 docs, version 1.57.0, no missing files) with the corpus-readability section added to the build script reading order; stale install pins refreshed (deployment Dockerfiles EN/AR 1.56.0 -> 1.57.0, ai-assistants export counts 301 -> 305 with `corpus_readability()` added to the one-call chain); 40 new tests in tests/test_corpus_readability.py (captured-output basics, the canonical per-label totals order and the sums-to-evidenced invariant, zero-drift identity with `analyze_readability()` per document via to_dict, surface identity, the corpus aggregates mean/std/mean-sentence-length/mean-ttr pins, the dominant-label canonical tie rule, easiest/hardest earlier-index tie rule, uniform-difficulty and complex-dominant-simplify and no-evidence recommendations, the honest unevidenced contract, the mean-over-all-documents contract with unevidenced contributing 0.0, empty/punct-only/generator/single contracts, typed validation with index reporting, serialization round-trips, engine/surface identity, repeat-call and cross-process byte-identity under three PYTHONHASHSEED values, CLI zero-drift incl. human/JSON/texts-echo/missing-file/blank-line/help cases, exports/manifest count pins 305/73) + count pins updated across 36 existing test files (301 -> 305 exports, 72 -> 73 commands) + the analyze_* expected-set pins updated in test_analysis_one_shots.py and test_top_level_oneshots.py (analyze_corpus_readability added to the analysis namespace) + the manifest top-level-keys and CLI-count pins in test_capabilities.py + the top-level surface pin in test_analysis_exports.py (named 300 -> 304, union 308 -> 312); test suite 3,955 collected (3,940 passed + 15 optional-backend skips); version pins refreshed (pyproject/CITATION/__version__ 1.56.0 -> 1.57.0, docs/index.md + docs/ar/index.md headers)

## [1.56.0] — 2026-12-23

v1.56.0 — one-call corpus entities: `corpus_entities(texts)` answers the entity-routing question the extraction toolkit had never computed as one report — "which entities does every document carry, which entity type does the corpus center on, and which documents carry no entity evidence at all?" — in one call over the exact default `EntityAnalyzer` engine the toolkit has always exposed (zero drift: the per-document verdicts are field-identical to `analyze_entities(text).to_dict()` for every document — typed spans with character offsets, the `by_type` grouping, `entity_count`, all six per-type counters and `coverage_ratio` — minus the echoed `original_text`); on top of the per-document layer the report adds the corpus aggregates: the `type_counts` corpus-wide per-type totals in the canonical type order (`person`/`location`/`organization`/`money`/`date`/`phone` — the shape never depends on the input), the `top_entities` ranked `(surface, type)` mention table (count-descending with first-occurrence ties, each entry carrying its document indices in ascending order), the `dominant_type` with `dominant_type_count` (ties resolve to the earlier canonical type), the `most_entities` triage entry point with the earlier-index tie rule (`None` when no document carries entity evidence), and the honest `evidenced`/`unevidenced` split where a document with zero entities is reported as *without entity evidence*, never invented; deterministic recommendations route the next step (unevidenced documents to `analyze_entities()`, uniform-type corpora as uniform collections or a `search()` span inspection, mixed-type corpora to type-routed buckets with `cluster()` grouping and `search()` ranking, a person-dominant corpus to a `redact()` PII-scrubbing check before publishing, and a money-dominant corpus to a `timeline()` period cross-check before conclusions); byte-identical `to_json()` per corpus across processes (regression-locked under three `PYTHONHASHSEED` values); empty iterable a valid zero report (with the canonical all-zero type skeleton in `type_counts`), bare `str` / non-`str` members raise `InvalidTextError`; new module `aranorm.corpus_entities` re-exported top-level (`corpus_entities` + `EntityCorpusReport`/`EntityCorpusAnalyzer`/`EntityDoc`) — 301 named exports; `analyze_corpus_entities` in the analysis namespace (41 `analyze_*` names, 33 top-level one-shots unchanged); new CLI command `entitiesreport` (`-f FILE` one document per line + `--json` with a texts echo) routing through the same surface (72 commands); capability manifest `corpus_entities` section; bilingual guide `docs/corpus_entities.md` + `docs/ar/corpus_entities.md` with executed examples (all values captured from real executions on 1.56.0) covering report anatomy, the multi-type document rule, zero drift, the canonical tie rules, the unevidenced honesty rule, the person-dominant PII routing and the money-dominant period cross-check, the `corpus_entities()`-vs-`entities()`-vs-`extract()`-vs-`cluster()` boundary, validation/empty/punct-only contracts, JSON round-trips, the CLI session, an entity-routed RAG recipe chaining `corpus_entities()` then `search()` inside the location bucket, a PII-gate recipe over person-bearing documents, AI-agent notes and FAQ; api.md (EN/AR) corpus-entities sections + symbol-index rows + TOCs renumbered; cli.md (EN/AR) entitiesreport command block + bash completion list synced to the authoritative 72 commands; indexes EN/AR (68 deep guides / 74 Arabic) + README (one-call heading + corpus-entities bullets + stable facts 301 exports/72 commands/198 analysis names + tests badge 3,860 -> 3,900) + README_AR stale counts refreshed (3,860 -> 3,900 tests, 68 -> 72 commands, 90/163 -> 301/198 export/analysis pins, 33/37 -> 34/38 engines/one-shots, 40+40 -> 68+74 guides) + CHANGELOG; llms.txt header/index/counts updated (33->34 analyzer engines, 37->38 one-shot `analyze_*` with 33 top-level, 194->198 analysis names, 71->72 CLI subcommands, 297->301 exports, 3,860->3,900 tests, corpus-entities index bullet added; the stale 1.54-era first-paragraph counts 32 engines/36 one-shots/190 names corrected to the 1.56.0 values); llms-full.txt regenerated (70 docs, version 1.56.0, no missing files) with the corpus-entities section added to the build script reading order; stale install pins refreshed (deployment Dockerfiles EN/AR 1.55.0 -> 1.56.0, FAQ current-release lines both languages, ai-assistants export counts 297 -> 301 with `corpus_entities()` added to the one-call chain); 40 new tests in tests/test_corpus_entities.py (captured-output basics, the canonical per-type totals order, zero-drift identity with `analyze_entities()` per document via to_dict, surface identity, the ranked mention table with first-occurrence ties, the dominant-type canonical tie rule, most-entities earlier-index tie rule, uniform-type and person-dominant-redact and money-dominant-timeline and no-evidence recommendations, the honest unevidenced contract, the evidenced multi-type document, empty/punct-only/generator/single contracts, typed validation with index reporting, serialization round-trips, engine/surface identity, repeat-call and cross-process byte-identity under three PYTHONHASHSEED values, CLI zero-drift incl. human/JSON/texts-echo/missing-file/blank-line/help cases, exports/manifest count pins 301/72) + count pins updated across 36 existing test files (297 -> 301 exports, 71 -> 72 commands) + the analyze_* expected-set pins updated in test_analysis_one_shots.py and test_top_level_oneshots.py (analyze_corpus_entities added to the analysis namespace) + the manifest top-level-keys and CLI-count pins in test_capabilities.py; test suite 3,915 collected (3,900 passed + 15 optional-backend skips); version pins refreshed (pyproject/CITATION/__version__ 1.55.0 -> 1.56.0, docs/index.md + docs/ar/index.md headers)

## [1.55.0] — 2026-12-22

v1.55.0 — one-call corpus emotions: `corpus_emotions(texts)` answers the emotion-routing question the assessment toolkit had never computed as one report — "which emotion does every document carry, what emotion does the corpus lean towards, and which documents carry no emotion evidence at all?" — in one call over the exact default `EmotionAnalyzer` engine the toolkit has always exposed (zero drift: the per-document verdicts are field-identical to `analyze_emotions(text).to_dict()` for every document — dominant emotion, confidence, per-bucket counts and the `matched_words` evidence chain — minus the echoed `text` plus the derived `total_matches`); on top of the per-document layer the report adds the corpus aggregates: the `emotion_counts` corpus-wide per-bucket totals in the canonical bucket order (`joy`/`sadness`/`anger`/`fear`/`surprise`/`disgust`/`trust`/`hope` — the shape never depends on the input), the `verdict_counts` distribution with first-occurrence key order, the `dominant_emotion` with `dominant_count` (ties resolve to the earlier first occurrence), the `most_emotional` triage entry point with the earlier-index tie rule (`None` when no document carries emotion evidence), and the honest `emotional`/`unevidenced` split where a document with zero emotion matches is reported as *without emotion evidence*, never as a confident neutral verdict; deterministic recommendations route the next step (unevidenced documents to `analyze_emotions()`, uniform-emotion corpora as uniform collections or an `analyze_sentiment()` tone check, mixed-emotion corpora to verdict-routed buckets with `cluster()` grouping and `search()` ranking, and a negative-valence dominant (`sadness`/`anger`/`fear`/`disgust`) to a `corpus_sentiment()` polarity cross-check); byte-identical `to_json()` per corpus across processes (regression-locked under three `PYTHONHASHSEED` values); empty iterable a valid zero report (with the canonical all-zero bucket skeleton in `emotion_counts`), bare `str` / non-`str` members raise `InvalidTextError`; new module `aranorm.corpus_emotions` re-exported top-level (`corpus_emotions` + `EmotionCorpusReport`/`EmotionCorpusAnalyzer`/`EmotionDoc`) — 297 named exports; `analyze_corpus_emotions` in the analysis namespace (40 `analyze_*` names, 33 top-level one-shots unchanged); new CLI command `emotionsreport` (`-f FILE` one document per line + `--json` with a texts echo) routing through the same surface (71 commands); capability manifest `corpus_emotions` section; bilingual guide `docs/corpus_emotions.md` + `docs/ar/corpus_emotions.md` with executed examples (all values captured from real executions on 1.55.0) covering report anatomy, the multi-bucket document rule, zero drift, the tie rules, the unevidenced honesty rule, the negative-valence polarity cross-check, the `corpus_emotions()`-vs-`emotions()`-vs-`corpus_sentiment()`-vs-`cluster()` boundary, validation/empty/punct-only contracts, JSON round-trips, the CLI session, an emotion-routed RAG recipe chaining `corpus_emotions()` then `search()` inside the joy bucket, an emotion×polarity cross-check recipe over the sadness bucket, AI-agent notes and FAQ; api.md (EN/AR) corpus-emotions sections + symbol-index rows + TOCs completed with the missing 1.53.0/1.54.0 entries and renumbered; cli.md (EN/AR) emotionsreport command block + bash completion list synced to the authoritative 71 commands; indexes EN/AR (67 deep guides / 73 Arabic) + README (one-call heading + corpus-emotions bullets + stable facts 297 exports/71 commands/194 analysis names + tests badge 3,823 -> 3,860) + README_AR counts refreshed 3,823 -> 3,860 + CHANGELOG (the missing `[1.53.0]` section restored verbatim from the 1.53.0 release commit); llms.txt header/index/counts updated (32->33 analyzer engines, 36->37 one-shot `analyze_*` with 33 top-level, 190->194 analysis names, 70->71 CLI subcommands, 293->297 exports, 3,823->3,860 tests, corpus-emotions index bullet added); llms-full.txt regenerated (69 docs, version 1.55.0, no missing files) with the corpus-emotions section added to the build script reading order; stale install pins refreshed (deployment guides EN/AR 1.54.0 -> 1.55.0, ai-assistants export counts 293 -> 297 with `corpus_emotions()` added to the one-call chain); 38 new tests in tests/test_corpus_emotions.py (captured-output basics, the canonical per-bucket totals order, zero-drift identity with `analyze_emotions()` per document via to_dict, the `total_matches` engine-total parity, surface identity, first-occurrence distribution order, dominant-tie first-occurrence rule, most-emotional earlier-index tie rule, uniform-emotion and no-evidence and negative-valence recommendations, the honest unevidenced-neutral contract, the evidenced mixed-bucket document, empty/generator/single contracts, typed validation with index reporting, serialization round-trips, engine/surface identity, repeat-call and cross-process byte-identity under three PYTHONHASHSEED values, CLI zero-drift incl. human/JSON/texts-echo/missing-file/blank-line/help cases, exports/manifest count pins 297/71) + count pins updated across 34 existing test files (293 -> 297 exports, 70 -> 71 commands, top-level named 292 -> 296, union 300 -> 304) + the analyze_* expected-set pins updated in test_analysis_one_shots.py and test_top_level_oneshots.py (analyze_corpus_emotions added to the analysis namespace) + the manifest top-level-keys and CLI-count pins in test_capabilities.py; test suite 3,875 collected (3,860 passed + 15 optional-backend skips); version pins refreshed (pyproject/CITATION/__version__ 1.54.0 -> 1.55.0, docs/index.md + docs/ar/index.md headers)

## [1.54.0] — 2026-12-22

v1.54.0 — one-call corpus sentiment + the sentiment lexicon recall fix: `corpus_sentiment(texts)` answers the tone-routing question the insights toolkit had never computed as one report — "how does every document feel, what tone does the corpus lean towards, and which documents carry no tone evidence at all?" — in one call over the exact default `SentimentAnalyzer` engine the toolkit has always exposed (zero drift: the per-document verdicts are field-identical to `analyze_sentiment(text).to_dict()` for every document — score, label, confidence, positive/negative/intensifier/negated words); on top of the per-document layer the report adds the corpus aggregates: the `label_counts` distribution with first-occurrence key order, the `dominant_label` with `dominant_count` (ties resolve to the earlier first occurrence), the `mean_score` over all documents (toneless documents contribute 0.0, rounded to 4 decimals), the `most_positive`/`most_negative` triage entry points with the earlier-index tie rule (`None` when no document carries tone evidence), and the honest `toned`/`toneless` split where a document with zero polarity words is reported as *without tone evidence*, never as a confident neutral verdict; deterministic recommendations route the next step (toneless documents to `analyze_sentiment()`, uniform-tone corpora as uniform collections or `analyze_emotions()` drill-down, mixed-tone corpora to label-routed buckets with `cluster()` grouping and `search()` ranking, and a negative-mean corpus to concrete triage at `most_negative`); byte-identical `to_json()` per corpus across processes (regression-locked under three `PYTHONHASHSEED` values); empty iterable a valid zero report, bare `str` / non-`str` members raise `InvalidTextError`; new module `aranorm.corpus_sentiment` re-exported top-level (`corpus_sentiment` + `SentimentCorpusReport`/`SentimentCorpusAnalyzer`/`SentimentDoc`) — 293 named exports; `analyze_corpus_sentiment` in the analysis namespace (39 `analyze_*` names, 33 top-level one-shots unchanged); new CLI command `sentimentreport` (`-f FILE` one document per line + `--json` with a texts echo) routing through the same surface (70 commands); capability manifest `corpus_sentiment` section; bilingual guide `docs/corpus_sentiment.md` + `docs/ar/corpus_sentiment.md` with executed examples (all values captured from real executions on 1.54.0) covering report anatomy, the toned-neutral evidence rule, zero drift, the tie rule, the toneless honesty rule, the `corpus_sentiment()`-vs-`sentiment()`-vs-`emotions()`-vs-`cluster()` boundary, validation/empty/punct-only contracts, JSON round-trips, the CLI session, a tone-routed RAG recipe chaining `corpus_sentiment()` then `search()` inside the negative bucket, AI-agent notes and FAQ; api.md (EN/AR) corpus-sentiment sections + symbol-index rows; cli.md (EN/AR) sentimentreport command block + bash completion list synced to the authoritative 70 commands; indexes EN/AR (66 deep guides / 72 Arabic) + README (one-call heading + timeline/sentiment bullets + stable facts 293 exports/70 commands/190 analysis names + tests badge 3,752 -> 3,823) + README_AR counts refreshed 3,787 -> 3,823 + CHANGELOG; llms.txt header/index/counts updated (30->32 analyzer engines, 34->36 one-shot `analyze_*` with 33 top-level, 181->190 analysis names, 68->70 CLI subcommands, 285->293 exports, 3,787->3,823 tests, the missing 1.53.0 timeline index bullet added, corpus-sentiment index bullet added, lexicon counts 138/132 -> 205/191); llms-full.txt regenerated (68 docs, version 1.54.0, no missing files) with the corpus-sentiment section added to the build script reading order; stale install pins refreshed (deployment Dockerfiles EN/AR 1.53.0 -> 1.54.0, ai-assistants export counts 289 -> 293 with `corpus_sentiment()` added to the one-call list); **SENTIMENT LEXICON RECALL FIX** — the matcher is exact-token after diacritic stripping, so four lexicon keys could never match and dozens of common inflected forms were invisible: the dead keys شكرًا/شكراً (tanween-stripped before matching) replaced by the real cleaned form شكرا (+0.9 — "شكراً لك" used to score 0.0 neutral), هُزم replaced by the matching form هزم (-0.9), and the colliding مرضٍ (its kasratan stripped to مرض which is the *negative* illness word) removed; a curated inflected-variants block adds ~65 feminine/plural/past-verb/accusative-alef forms inheriting their base word's score on the positive side (رائعة/رائعا/رائعون, ممتازة/ممتازين, جميلة, سعيدة/سعداء, نجحت/نجحوا, فازت/فازوا, إنجازا/إنجازات, مباركة, جيدة, قوية, ذكية, أبطال, شكرا, ربحت, أرباح, يسلمو, ...) and ~55 on the negative side (سيئ/سيئا/سيئين/سيئات, فشلت/فاشلة, خسرت, ضعيفة/ضعفاء, تعبت/تعبان, متأخر/متأخرا/تأخرت/تأخير, أخطاء/غلطات, مخيفة/قلقة/متوترة, محبطة, يائسة, كذبة, حادث/حوادث, وفيات, مسروق, ...) — lexicon stats 138 -> 205 positive and 132 -> 191 negative words; captured-output tests refreshed to the corrected behavior (NEG review score -0.9 -> -0.75 with evidence [سيئة, متأخرا] and confidence 0.52 -> 0.64, SPORT_TEXT report sentiment 0.4250 -> 0.8750, profile sentiment axis negative -0.3273 -> positive 0.0818 with the insight list growing root_rich+positive_fragmented 3 -> 4 in a new order); 35 new tests in tests/test_corpus_sentiment.py (captured-output basics, zero-drift identity with `analyze_sentiment()` per document via to_dict, first-occurrence distribution order, dominant-tie first-occurrence rule, the toned-neutral balanced-evidence contract, uniform-tone and no-evidence and negative-mean-triage recommendations, most-extreme earlier-index tie rule, empty/generator/single contracts, typed validation with index reporting, serialization round-trips, engine/surface identity, repeat-call and cross-process byte-identity under three PYTHONHASHSEED values, CLI zero-drift incl. human/JSON/texts-echo/missing-file/blank-line/help cases, exports/manifest count pins 293/70) + count pins updated across 33 existing test files (289 -> 293 exports, 69 -> 70 commands, top-level named 288 -> 292, union 296 -> 300) + the analyze_* expected-set pins updated in test_analysis_one_shots.py and test_top_level_oneshots.py (analyze_corpus_sentiment added to the analysis namespace) + the manifest top-level-keys and CLI-count pins in test_capabilities.py; test suite 3,837 collected (3,823 passed + 14 optional-backend skips); version pins refreshed (pyproject/CITATION/__version__ 1.53.0 -> 1.54.0, docs/index.md + docs/ar/index.md headers)

## [1.53.0] — 2026-12-22

v1.53.0 — one-call corpus temporal timeline: timeline(texts) answers the temporal question the date toolkit had never computed as one report — 'which time period does each document come from, what Gregorian span does the corpus cover, and which documents carry no date evidence at all?' — in one call over the exact default DateAnalyzer engine (zero drift: per-document evidence field-identical to analyze_dates(text)); corpus aggregates: chronological year_counts and month_counts counting date instances with ascending key order (a Hijri date votes its own calendar year while its Gregorian ISO feeds month_counts and the earliest/latest span), the earliest/latest Gregorian ISO span, the peak_year with peak_count (ties resolve to the earlier year), and the honest dated/undated split; deterministic recommendations; byte-identical to_json() per corpus across processes under three PYTHONHASHSEED values; empty iterable a valid zero report, bare str / non-str members raise InvalidTextError; new module aranorm.timeline re-exported top-level (timeline + TimelineReport/TimelineAnalyzer/TimelineDoc) — 289 named exports; analyze_timeline in the analysis namespace; new CLI command timeline (-f FILE + --json with a texts echo) routing through the same surface (69 commands); capability manifest timeline section; bilingual guides docs/timeline.md + docs/ar/timeline.md with executed examples covering report anatomy, zero drift, the tie rule, the undated honesty rule, the boundary vs dates()/corpus_topics()/cluster(), validation/empty/month-only contracts, JSON round-trips, the CLI session, a time-routed RAG recipe chaining timeline() then search(), AI-agent notes and FAQ; api.md (EN/AR) timeline sections + symbol-index rows; cli.md (EN/AR) timeline command block + bash completion synced to 69 commands; indexes EN/AR (66 deep guides / 71 Arabic) + README (one-call heading + timeline bullet + stable facts 289 exports/69 commands/185 analysis names + tests badge 3,752 -> 3,787) + README_AR counts refreshed + CHANGELOG; llms.txt header/index/counts updated (31 engines, 35 one-shots with 33 top-level, 185 analysis names, 69 CLI subcommands, 289 exports, 3,787 tests, timeline bullet); llms-full.txt regenerated (67 docs, version 1.53.0, no missing files); deployment Dockerfiles 1.52.0 -> 1.53.0; ai-assistants export counts 285 -> 289 with timeline() in the one-call chain; 35 new tests in tests/test_timeline.py (captured-output basics, zero-drift identity, ascending distributions, peak-tie rule, instance counting, recommendation contracts, honest undated split, empty/generator/single contracts, typed validation, serialization round-trips, engine/surface identity, repeat-call and cross-process byte-identity under three PYTHONHASHSEED values, CLI zero-drift, exports/manifest count pins 289/69) + count pins updated across existing test files (285 -> 289 exports, 68 -> 69 commands, top-level named 284 -> 288, union 292 -> 296) + analyze_* expected-set pins (analyze_timeline) + manifest top-level-keys pin; test suite 3,787 passed + 15 optional-backend skips; version pins refreshed (pyproject/CITATION/__version__ 1.52.0 -> 1.53.0, docs/index.md + docs/ar/index.md headers)

## [1.52.0] — 2026-12-21

v1.52.0 — one-call corpus topic classification: `corpus_topics(texts)` answers the routing question the topic toolkit had never computed as one report — "what is every document about, what does the corpus lean towards, and which documents carry no topic evidence at all?" — in one call over the exact default `TopicClassifier` engine the toolkit has always exposed (zero drift: the per-document verdicts are field-identical to `analyze_topics(text)` for every document — primary topic, raw-lexicon-evidence score, normalised top-2-gap confidence, top-3 ranking and matched-lexicon count); on top of the per-document layer the report adds the corpus aggregates: the primary-topic `distribution` with first-occurrence key order, the `dominant_topic` with `dominant_count` (ties resolve to the earlier first occurrence — deterministic, no hash-order luck), and the honest `classified` / `unclassified` split where a `general` primary with a zero score is reported as *without topic evidence*, not as a confident verdict; deterministic recommendations route the next step (single-topic corpora to `cluster()`, mixed corpora to topic-routed `cluster()` + `search()`, evidence-free documents to `analyze_topics()`/`add_terms()`/`analyze_spelling()`); byte-identical `to_json()` per corpus across processes (regression-locked under three `PYTHONHASHSEED` values); empty iterable a valid zero report, bare `str` / non-`str` members raise `InvalidTextError`; new module `aranorm.corpus_topics` re-exported top-level (`corpus_topics` + `TopicCorpusReport`/`TopicCorpusAnalyzer`/`TopicDoc`) — 285 named exports (the `TopicClassifier`/`TopicClassificationResult`/`TopicScore` trio stays in its 1.36.0 understanding surface); new CLI command `topicsreport` (`-f FILE` one document per line + `--json` with a texts echo) routing through the same surface (68 commands); capability manifest `topics` section; bilingual guide `docs/corpus_topics.md` + `docs/ar/corpus_topics.md` with executed examples (all values captured from real executions on 1.52.0, both files doctest-clean: 43 examples each) covering report anatomy, zero drift, the tie rule, the unclassified honesty rule, the `corpus_topics()`-vs-`topics()`-vs-`cluster()`-vs-`batch()` boundary, validation/empty contracts, JSON round-trips, the CLI session, a RAG-routing recipe chaining `batch()` then `corpus_topics()` then `cluster()`/`search()`, AI-agent notes and FAQ; api.md (EN/AR) corpus-topics sections + symbol-index rows + TOCs renumbered; cli.md (EN/AR) topicsreport command block + bash completion list synced to the authoritative 68 commands; indexes EN/AR (65 deep guides / 70 Arabic) + README (one-call heading + corpus-topics bullet in the AI/agents list + stable facts 285 exports/68 commands + tests badge 3,722 -> 3,787 + analysis toolkit counts 28 engines/33 one-shots/174 names -> 30 engines/34 one-shots/181 names in EN and AR) + README_AR stale counts refreshed (67 commands/3,722 tests -> 68/3,787) + CHANGELOG updated; llms.txt header/index/counts updated (28->30 analyzer engines, 33->34 one-shot `analyze_*` with 33 top-level, 174->181 analysis names, 67->68 CLI subcommands, 281->285 exports, 3,722->3,787 tests, corpus-topics index bullet added); llms-full.txt regenerated (66 docs, version 1.52.0, no missing files) with the corpus-topics section added to the build script reading order; stale install pins refreshed (deployment Dockerfiles EN/AR 1.51.0 -> 1.52.0, FAQ current-release lines both languages, ai-assistants export counts 281 -> 285 with `corpus_topics()` added to the one-call list); 30 new tests in tests/test_topics.py (captured-output basics across the news-feed corpus, zero-drift identity with `analyze_topics()` per document, first-occurrence distribution order, dominant-tie first-occurrence rule, whole-corpus single-topic recommendation, no-evidence recommendation on a punct-only corpus, the honest unclassified split, empty/generator/single contracts, typed validation with index reporting, serialization round-trips, engine/surface identity, repeat-call and cross-process byte-identity under three PYTHONHASHSEED values, CLI zero-drift incl. human/JSON/texts-echo/missing-file/blank-line/help cases, exports/manifest count pins 285/68) + count pins updated across 34 existing test files (281 -> 285 exports, 67 -> 68 commands, top-level named 280 -> 284, union 288 -> 292) + the analyze_* expected-set pins updated in test_analysis_one_shots.py and test_top_level_oneshots.py (analyze_corpus_topics added to the analysis namespace) + the manifest top-level-keys pin in test_capabilities.py; test suite 3,767 collected (3,787 passed + 15 optional-backend skips); version pins refreshed (pyproject/CITATION/__version__ 1.51.0 -> 1.52.0, docs/index.md + docs/ar/index.md headers)

## [1.51.0] — 2026-12-21

v1.51.0 — one-call corpus clustering + the stop-word dictionary fix: cluster(texts) answers the corpus-organization question the library had never exposed — "which distinct groups does this collection fall into?" — in one call over a brand-new ClusterAnalyzer engine (the library's first built-in clustering engine, not a re-exposure): every text is reduced to its canonical content-word set — the shared canonical key (diacritics removed, hamza variants folded, alef normalized, taa-marbuta folded, punctuation stripped) with stop words dropped by default (the same StopWordsRegistry the search engine consults) and the definite-article family وال فال بال كال لل ال folded off the vocabulary view so بالمباراة and المباراة share one entry while فريق and هدف keep their identity — every pair is scored by exact Jaccard similarity between the unordered word sets (deliberately different from dedupe()'s ordered word shingles = phrasing copies), links at/above threshold (default 0.2) group with a union-find into a full partition where every text is assigned, singletons honestly reported with their own top terms or an empty label for content-free texts, each cluster carrying up to five characteristic terms (shared vocabulary ranked by total frequency, alphabetical ties) and a ready-made label, links keeping the evidence (score + sorted shared_terms) best-first with ascending-index tie order; clusters sort by descending size with ascending representative ties; deterministic throughout (byte-identical to_json per corpus across processes, regression-locked under three PYTHONHASHSEED values); empty iterable a valid empty report, punct-only/all-stop-word texts become empty-label singletons, bare str / non-str members / threshold outside (0, 1] / non-bool keep_stopwords raise InvalidTextError; new module aranorm.cluster re-exported top-level (cluster + ClusterReport/ClusterAnalyzer/ClusterLink/TextCluster) — 281 named exports; new CLI command cluster (-f FILE one document per line + --threshold/-t + --keep-stopwords + --json with a texts echo) routing through the same surface (67 commands); capability manifest cluster section (functions/engines/defaults/method/canonical_key/clustering/terms/serialization/empty_input/deterministic); bilingual guide docs/cluster.md + docs/ar/cluster.md with executed examples (all values captured from real executions on 1.51.0) covering report anatomy, the vocabulary view with the real prefix-folding capture, threshold and singleton semantics, the cluster()-vs-dedupe()-vs-search() boundary table, validation/empty/punct-only contracts, JSON round-trips, the CLI session, the theme-routed RAG recipe chaining dedupe() then cluster() then search(), AI-agent notes and FAQ; api.md (EN/AR) clustering sections + symbol-index rows + TOCs renumbered (the pre-existing duplicate-27 numbering and the two anchor-less PipelineConfig/StopWordsConfig TOC leftovers in the Arabic TOC removed); cli.md (EN/AR) cluster command block + bash completion list synced to the authoritative 67 commands; indexes EN/AR (64 deep guides / 69 Arabic) + README (one-call heading + cluster bullet in the AI/agents list + stable facts 281 exports/67 commands + tests badge 3,673 -> 3,722 + README_AR stale counts refreshed 53 commands/45+ analyzers/2,698 tests -> 67/90+/3,722) + CHANGELOG updated; llms.txt header/index/counts updated (28 analyzer engines -> 29 with ClusterAnalyzer, stale 3,673 test count refreshed); llms-full.txt regenerated (65 docs, version 1.51.0, no missing files) with the cluster section added to the build script reading order; stale install pins refreshed (deployment Dockerfiles EN/AR 1.50.0 -> 1.51.0, FAQ current-release lines both languages, ai-assistants export counts 276 -> 281 with cluster() added to the one-call list); **stop-word dictionary fix** — the MSA and universal stop-word lists carried ~283 content words a news-corpus frequency dump had added (proper nouns ابراهيم/اسرائيل/البرازيل, concrete nouns الكمبيوتر/القلب/البيض/اطفال, the whole science family العلم/العلماء/العلمي/العلميه/العلوم and other high-frequency news vocabulary): a search query mentioning العلم silently lost the term, and normalize(remove_stopwords=True) deleted content words from user text — msa.txt rebuilt as a clean function-word list (557 -> 274 entries), universal.txt filtered (2290 -> 2007), all genuine function words kept (pronouns/prepositions/particles/relatives/interrogatives/quantifiers/superlatives/ordinals/copulas/adverbs/months/days), regression tests pinning العلم/العمل/اسرائيل/الكمبيوتر as content words plus an end-to-end search test; 5 captured-output tests refreshed to the corrected behavior (batch lexical diversity 0.9767 -> 0.9773, keywords content/stop boundary 27/7 -> 28/6 in insights + reporting, similar score 0.5286 -> 0.5833, summarize TF-IDF selection shifts by one sentence, ngrams windows 19 -> 22 kept with PMI 2.721295 -> 2.574692 and trigram rf 0.071429 -> 0.0625, CLI kept 13 -> 14 at 21.43%); 45 new tests in tests/test_cluster.py (captured-output basics, engine/surface identity, the prefix-folding contract, stop-word strictness with keep_stopwords, threshold semantics incl. identical-vocabulary linking at 1.0, singleton honesty, generator/empty/punct-only/all-stop contracts, determinism incl. repeat-call byte-identity and cross-process byte-identity under three PYTHONHASHSEED values, canonical link/cluster ordering, typed validation, serialization round-trips, CLI zero-drift incl. human/JSON/texts-echo/flags/missing-file/blank-line/bad-threshold cases, exports/manifest count pins 281/67) + 5 stop-word regression tests in tests/test_stop_words/test_registry.py + 1 content-word search test in tests/test_search.py + count pins updated across the existing files (276 -> 281 exports, 66 -> 67 commands, union 283 -> 288, analysis-namespace 275 -> 280 named, capabilities manifest keys + cluster); test suite 3,737 collected (3,722 passed + 15 optional-backend skips); version pins refreshed (pyproject/CITATION/__version__ 1.50.0 -> 1.51.0, docs/index.md + docs/ar/index.md headers)


## [1.50.0] — 2026-12-21

v1.50.0 — one-call BM25 corpus search: search(texts, query) answers the RAG/retrieval question the library had never exposed — "which documents in this collection are relevant to a query, best first, and what do they actually say there?" — in one call over a brand-new SearchAnalyzer engine (the library's first query-side retrieval engine, not a re-exposure): the query and every document are reduced to the same canonical key the word-frequency profiler, the n-gram engine and the duplicate detector use (diacritics removed, hamza variants folded, alef normalized, taa-marbuta folded, punctuation stripped with offsets re-anchored), so a vocalized query like المُعَلِّمُ hits المعلم transparently in both directions; stop-word query terms are dropped by default (include_stopwords=False) with the remaining terms deduplicated (each unique term votes once, keeping the score scale stable against repeated words); every document is scored with classic Okapi BM25 — idf(t) = ln(1 + (N - df + 0.5)/(df + 0.5)) (the always-positive Lucene/rank_bm25 variant), k1=1.5 term-frequency saturation, b=0.75 length normalization against the corpus average, each document's score summed over the query terms it actually contains (documents matching nothing score 0 and are never reported); hits sort by descending score with ascending-index tie order (proven exactly tied at b=0.0 where the tie-break is the decider) and truncate to top_n (default 5) while matched_docs always reports the FULL match count — the caller always knows what the limit hid — and every hit carries sorted matched_terms, term_count, and a snippet cut from the original text around the first occurrence of its best-matching term (highest term frequency, lexicographically smallest on ties) with the same re-anchored char offsets the n-gram engine uses; deterministic throughout (term statistics iterate in document order, matched_terms sorted, best-term choice fully pinned, byte-identical to_json per corpus and query across processes — regression-locked under three PYTHONHASHSEED values); empty iterable a valid empty result, pure-punctuation documents never match yet still count toward the corpus statistics, a stop-word-only query is valid and matches nothing with an actionable recommendation, no-match queries recommend analyze_spelling, top_n truncation fires a raise-top_n recommendation; validation contract identical to dedupe()/batch(): bare str corpus rejected, non-str members / empty query / top_n < 1 / k1 <= 0 / b outside [0, 1] raise InvalidTextError; distinct from corpus()/matrix()/compare_texts() (document-vs-document comparison) — search() is the query-side retrieval half; new module aranorm.search re-exported top-level (search + SearchResult/SearchAnalyzer/SearchHit) — 276 named exports; new CLI command search (QUERY positional + -f FILE one document per line + --top-n/-n + --k1 + --b + --keep-stopwords + --json with a texts echo) routing through the same surface (66 commands); capability manifest search section (functions/engines/defaults/method/canonical_key/ranking/snippets/serialization/empty_input/deterministic); bilingual guide docs/search.md + docs/ar/search.md with executed examples (all values captured from real executions on 1.50.0, both files doctest-clean) covering report anatomy, the canonical-key transparency contract with a real fully-vocalized query capture, the exact BM25 math with a hand-computed reference, b=0.0 tie semantics, k1 compression, top_n truncation with honest totals, stop-word behavior with include_stopwords, the search()-vs-corpus/matrix/dedupe boundary, validation/empty/punct-only contracts, JSON round-trips, the CLI session (human + JSON), RAG-ingest recipe chaining dedupe() then search(), diacritics-proof search, headline tuning and term-count filtering, AI-agent notes and FAQ; api.md (EN/AR) BM25-search sections + symbol-index rows + TOCs renumbered; cli.md (EN/AR) search command block + stale captured capabilities output refreshed (272/65/1.49.0-era -> 276/66/1.50.0) + bash completion list synced to the authoritative 66 commands; indexes EN/AR (63 deep guides / 68 Arabic) + README (one-call heading + search bullet in the AI/agents list + stable facts 276 exports/66 commands + tests badge 3,617 -> 3,673) + CHANGELOG updated; llms.txt header/index/counts updated; llms-full.txt regenerated (64 docs, version 1.50.0, no missing files); stale install pins refreshed (deployment Dockerfiles EN/AR 1.49.0 -> 1.50.0, FAQ current-release lines both languages, ai-assistants export counts 272 -> 276 with the search() surface added to the one-call list, capabilities library summary 59 -> 66 commands); 56 new tests in tests/test_search.py (captured-output basics across the school/vocalized/variant corpora, engine/surface identity, the canonical-key folding contract in both directions, a hand-computed BM25 reference with exact formula parity, b=0.0 tie-break ordering, k1 compression, term deduplication, stop-word dropping and include_stopwords, top_n truncation with full matched_docs, recommendation contracts, serialization round-trips, cross-process byte-identity under three PYTHONHASHSEED values, empty/generator/single/punct-only contracts, typed validation errors incl. b boundaries, CLI zero-drift incl. human/JSON/texts-echo/flags/missing-file/blank-line/bad-top-n cases, exports/manifest count pins 276/66) + count pins updated in 29 existing test files (272 -> 276 exports, 65 -> 66 commands, union 279 -> 283, capabilities manifest keys) + the stale 59-CLI-commands string in the manifest library summary fixed to 66; test suite 3,688 collected (3,673 passed + 15 optional-backend skips); version pins refreshed (pyproject/CITATION/__version__ 1.49.0 -> 1.50.0, docs/index.md + docs/ar/index.md headers)

## [1.49.0] — 2026-12-20

**One-call duplicate detection: the RAG/crawl question "which documents
are duplicates and which copy survives?" is now one call.**
`dedupe(texts)` returns a full duplicate verdict — every exact & near
pair, every union-find cluster with a keep-representative, redundancy
aggregates and actionable cleanup recommendations — over a brand-new
`DedupeAnalyzer` engine (the library's first built-in duplicate detector,
not a re-exposure): every text is reduced to the same canonical key the
word-frequency profiler and the n-gram engine use (diacritics removed,
hamza variants folded, alef normalized, taa-marbuta folded, punctuation
stripped), identical canonical token sequences score 1.0 as `exact`
duplicates without any shingle work — so a vocalization-only copy of a
document is honestly reported as an exact duplicate — and every other
candidate pair is scored by exact Jaccard similarity over word shingles
(default `ngram_size=3`; texts with fewer canonical tokens than *n* use
their whole canonical sequence as a single shingle, so short headlines
are still comparable). A loss-free length prune (`Jaccard <= min/max`)
skips only pairs provably below the threshold, so the reported pairs are
identical to a brute-force all-pairs comparison — just cheaper on skewed
corpora. Pairs at/above the threshold (`threshold=0.85` default, `1.0`
hunts only true copies) group into union-find clusters whose
`representative` is the smallest member index; recommendations derive
fixed-order cleanup advice from the aggregates. Deterministic
throughout: pairs sort best-first with `(i, j)` ascending tie order,
clusters sort by representative, members are sorted — the same corpus
produces byte-identical JSON in every process. Empty iterable is a valid
empty report; punct-only texts never match anything; a bare `str`,
non-`str` members, `threshold` outside `(0, 1]` or `ngram_size < 1` raise
`InvalidTextError`. Distinct from the pre-existing sequential
`deduplicate()` cleaner (1.26.0): `dedupe()` is the audit report,
`deduplicate()` is the first-occurrence-wins cleaning filter.

New surface `aranorm.dedupe` re-exported top-level (`dedupe` +
`DedupeReport`/`DedupeAnalyzer`/`DuplicatePair`/`DedupeCluster`) — 272
named exports; new CLI command `dedupe`
(`-f FILE` one document per line, `--threshold/-t`, `--shingles/-n`,
`--json` with a `texts` echo) routing through the same surface —
65 commands; capability manifest `dedupe` section (functions, engines,
defaults, method, pair kinds, pruning, serialization, empty input,
deterministic); bilingual guide `docs/dedupe.md` + `docs/ar/dedupe.md`
with executed examples (all values captured from real executions on
1.49.0) covering report anatomy, the canonical-key exact contract with a
real vocalization-only capture, near-duplicate scoring on an 18-word
document, threshold semantics, `ngram_size=1` bag-of-words behavior, the
`dedupe()` vs `deduplicate()` boundary, validation/empty/punct-only
contracts, JSON round-trips, the CLI session, RAG-ingest and crawl
re-encoding recipes, AI-agent notes and FAQ; `api.md` (EN/AR) duplicate
detection sections + symbol-index rows + TOC renumbered (pre-existing
duplicate-33 numbering bug in the English TOC fixed); `cli.md` (EN/AR)
`dedupe` command block + stale captured capabilities output refreshed
(267/64/1.48.0-era -> 272/65/1.49.0) + bash completion list synced to the
authoritative 65 commands; indexes EN/AR (62 deep guides / 67 Arabic) +
README (one-call heading + dedupe bullet in the AI/agents list + stable
facts 272 exports/65 commands + tests badge 3,571 -> 3,617) + CHANGELOG
updated; `llms.txt` header/index/counts updated; `llms-full.txt`
regenerated (63 docs, version 1.49.0, no missing files); stale install
pins refreshed (deployment Dockerfiles EN/AR 1.47.1-era -> 1.49.0 if
present, FAQ/ai-assistants export and command counts); 46 new tests in
`tests/test_dedupe.py` (captured-output basics across the exact, variant
and near corpora, engine/surface identity, vocalization-folding exact
contract, threshold semantics, chain transitivity through union-find,
canonical pair/cluster ordering, cross-process byte-identity under three
PYTHONHASHSEED values, brute-force pruning-correctness reference over a
seeded 30-document corpus, empty/generator/single/short/punct-only
contracts, serialization round-trips, typed validation errors, CLI
zero-drift incl. human/JSON/texts-echo/flags/missing-file/blank-line/
bad-threshold cases, exports/manifest count pins 272/65) + count pins
updated in 30 existing test files (`267 -> 272` exports, `64 -> 65`
commands, union `274 -> 279`); test suite 3,617 collected (3,602 passed
+ 15 optional-backend skips); version pins refreshed
(pyproject/CITATION/__version__ 1.48.0 -> 1.49.0, docs/index.md +
docs/ar/index.md headers).

## [1.48.0] — 2026-12-20

**One-call batch analysis: the last engine without a top-level surface is
now one call away.** `batch(texts)` turns the whole collection into a single
corpus verdict — size, composite quality with band counts, script and
detector-label distributions, spelling totals with the most frequent
corrections, vocabulary size, lexical diversity and actionable
recommendations — over the exact `BatchAnalyzer` engine the analysis
toolkit has always exposed, with zero drift.

- **New module `aranorm.batch`** — `batch(texts)` re-exported at the top
  level together with `BatchAnalysisReport` / `BatchAnalyzer` /
  `QualityDistribution` (which were already public): 267 named exports.
  Engine identity holds exactly: `batch(texts).to_dict() ==
  analyze_batch(texts).to_dict()`. A bare `str` or non-`str` members raise
  `InvalidTextError` (same contract as `corpus()`); an empty iterable is a
  valid empty report (`texts_count == 0`, `summary() == "Empty corpus."`);
  any iterable (list, tuple, generator) is accepted.
- **One real engine improvement** — `BatchAnalyzer.analyze()` used to call
  `LanguageDetector.detect_detailed()` **twice** per text (once inside
  `_classify_language()` for the script label and once again for the
  dialect label); the detection now runs once per text and the same
  `DetectionResult` feeds both distributions — identical emitted values,
  roughly half the detection cost per corpus.
- **Determinism documented, not changed** — distribution keys follow
  first-occurrence text order and `top_issues` sorts by descending count
  then alphabetically (already the engine's behavior); the same corpus now
  produces byte-identical `to_json()` output in every process, covered by
  regression tests.
- **New CLI command `batchreport`** — `aranorm batchreport -f FILE
  [--json]` (one document per line) routes through the same surface: human
  mode prints size, quality average, the four bands, both distributions,
  readability, spelling issues with vocabulary size, the top corrections
  and the recommendations; JSON mode emits the full `to_dict()` payload
  plus a `"texts"` echo. 64 commands. The pre-existing `batch` command is
  the bulk normalizer (CSV/JSON/JSONL) and keeps its meaning.
- **Capability manifest `batch` section** — functions, engine list, quality
  band thresholds, the two-distribution semantics, method and
  serialization keys; deterministic and JSON-serializable as before.
- **Bilingual guide** — `docs/batch.md` + `docs/ar/batch.md` with executed
  examples (all values captured from real executions on 1.48.0): quick
  start, field-by-field report anatomy, the language-vs-detector
  distribution distinction with a real Arabizi/mixed capture, spelling
  aggregates with the recommendation rules, validation and empty input,
  JSON round-trip, the CLI session, RAG-ingest/crawl-monitoring recipes,
  AI-agent notes and FAQ. Guides now 61 deep (EN) / 66 (AR).
- **Docs wired** — api.md (EN/AR) batch sections + symbol-index rows + AR
  TOC renumbered; cli.md (EN/AR) batchreport command block + the captured
  capabilities output refreshed (267 exports / 64 commands / 1.48.0) and
  the bash completion list brought in sync with the authoritative 64
  commands; indexes EN/AR (+ batch row and deep-guide bullet, 60 → 61 deep
  guides); README (one-call heading + batch bullet in the AI/agents list +
  stable facts 267/64); CHANGELOG updated; llms.txt header/index/counts
  updated; llms-full.txt regenerated (62 docs, version 1.48.0, no missing
  files); stale install pins refreshed (deployment Dockerfiles EN/AR
  1.47.1 → 1.48.0).
- **Tests** — new `tests/test_batch.py`: captured-output basics across the
  5-text corpus and the misspelled corpus, engine/surface identity
  (`batch` ↔ `analyze_batch` ↔ `BatchAnalyzer`), serialization round-trip
  and `summary()` contract, determinism (repeat call byte-identical,
  `top_issues` ordering contract, distribution first-occurrence order),
  empty-corpus and generator-input contracts, typed validation errors, CLI
  zero-drift (human + JSON + file echo + missing-file exit code), and
  exports/manifest count pins (267 exports, 64 commands, `batch` section
  present). Existing count pins updated where they referenced 266/63.

## [1.47.1] — 2026-12-20

**Determinism hardening: the last three non-deterministic output paths in
the analysis engines are now fixed and regression-locked.** Found by a
systematic cross-process fuzz (42 one-call surfaces × 4 `PYTHONHASHSEED`
values, byte-comparing every `to_json()` payload) that reproduced the
exact bug family already fixed for idioms in 1.42.0, rhetorical figures
in 1.38.0 and the corpus sets in 1.46.0 — three engines still serialized
hash-ordered data:

1. **`SimilarityResult.to_dict()` / `to_json()` (comparison surface,
   `compare_texts()` / `TextComparator`)** — the four set-valued fields
   (`shared_tokens`, `shared_content_words`, `unique_to_a`,
   `unique_to_b`) were emitted as `list(frozenset)`, so the same input
   produced different JSON in different processes (proven: `unique_to_a`
   of the school/lab pair came back as `["يكتب", "المدرسة", "الدرس"]`
   under one hash seed and `["الدرس", "المدرسة", "يكتب"]` under
   another). All four fields are now emitted as `sorted(...)` lists
   (the same convention `CorpusAnalysisResult` documented in 1.46.0),
   and `SimilarityResult` gained a deterministic `__repr__` that renders
   its set fields sorted — logs and agent transcripts of the same
   comparison are now byte-identical everywhere. The captured
   `compare_texts(...).to_dict()` example in `docs/similarity.md` and
   `docs/ar/similarity.md` was re-executed and re-locked with the new
   canonical order (`shared_tokens: ["أنا", "اليوم"]`).
2. **`CorpusAnalyzer.analyze()` (one-call `corpus()`)** — the
   `stop_freq` and `doc_freq` Counters were fed by iterating a frozenset
   (`stop_words_found`) and a bare `set(_tokens(text))`, so every *tie
   group* in `top_stop_words`, `stop_word_frequency` and
   `document_frequency` was hash-ordered across processes (proven: the
   count-1 ties of a four-document corpus reordered per seed). Both
   loops now iterate in sorted order — document order with alphabetical
   insertion inside each document — pinning `most_common()` tie order
   deterministically. All captured `docs/corpus.md` values re-verified
   unchanged after the fix.
3. **`Summarizer` (one-call `summarize()`)** — the document-frequency
   dict was accumulated over `set(tokens)` and every sentence's TF-IDF
   score was summed over `set(tokens)`, so both the dict insertion order
   and the float summation order varied per process; a near-tie between
   two sentences could flip selection between runs. Both now iterate
   `sorted(set(tokens))`, pinning the summation order.

13 new tests in `tests/test_determinism_hardening.py`: the
three-interpreter regression pattern (the same comparison/corpus/
summarize snippets run under three different `PYTHONHASHSEED` values and
byte-compared — to_json, `most_similar` payload and the new repr) plus
in-process repeat-stability, sorted-set-field emission, canonical
tie-order and JSON-validity contracts. No public API changed, no
emitted *value* changed anywhere (only the *order* of set-derived
emissions became canonical). Test suite: 3,558 passing tests. Version
pins refreshed: pyproject/CITATION/`__version__`, `docs/index.md` +
`docs/ar/index.md` headers, both deployment Dockerfile install pins,
`docs/FAQ.md` (stale 1.27.0!) and `docs/ar/FAQ.md` (stale 1.46.0)
current-release lines, README tests badge (3,545 → 3,558), `llms.txt`
header counts (163-name/27-engine → 174-name/28-engine, 54 → 63
subcommands, 3,545 → 3,558 passing tests); `llms-full.txt` regenerated
(61 docs, version 1.47.1, no missing files).

## [1.47.0] — 2026-12-19

"أي العبارات تتكرر، وأي أزواج الكلمات تتلاقى دالة، وأين تظهر كلمة
مفتاحية في سياقها؟" — in one call. **A new top-level module —
`aranorm.ngrams` with three functions (`ngrams`, `collocations`,
`concordance`) and seven re-exported records — exposes phrase-structure
analysis as a one-call surface over a brand-new
`NGramAnalyzer` engine** (the library's first n-gram/collocation/KWIC
capability, not a re-exposure): recurring content *n*-grams ranked by
count over the canonical key, adjacent word pairs scored by natural-log
PMI with a `min_count` guard, and keyword-in-context (KWIC) lines with
verbatim `text[offset:...]` char offsets. 266 named exports. Three new
CLI commands `ngrams`/`collocations`/`concordance` (`--n/--top-n/--raw`,
`--top-n/--min-count/--keep-stopwords`, `--width/--max-lines`, `-f FILE`
and `--json` on all): 63 commands. Capability manifest `ngrams`
section. Bilingual guide `docs/ngrams.md` + `docs/ar/ngrams.md` with
executed examples (all values captured from real executions on 1.47.0);
`api.md` (EN/AR) n-grams sections + symbol-index rows + AR TOC
renumbered (and the AR TOC's pre-existing duplicate-25 numbering bug
fixed); `cli.md` (EN/AR) three command blocks + the stale captured
`capabilities` output refreshed (240/59/1.45.0-era → 266/63);
indexes EN/AR (60 deep guides / 65 Arabic) + README (badge 3,535,
one-call heading + n-grams bullet in the AI/agents list and stable
facts 266/63/174) + CHANGELOG updated; `llms.txt` header/index/counts
updated; `llms-full.txt` regenerated (61 docs, version 1.47.0, no
missing files).

Engine design notes (all deterministic, no models, no network):

- **Canonical key** — every token is reduced to the same key the
  word-frequency profiler uses (diacritics removal, hamza-variant
  folding, alef normalization, taa-marbuta → heh), so `الطاقة`/
  `الطاقَة`/`الطاقه` count as one word and the emitted `ngram`/
  `pair`/`matched_keyword` values are canonical keys while KWIC
  keyword surface forms stay preserved per line.
- **Punctuation hygiene** — leading/trailing punctuation is stripped
  from every whitespace token (pure punctuation tokens dropped) with
  char offsets re-anchored on the stripped surface, so `صاحبه،`
  never pollutes a phrase.
- **Stop-word semantics** — `ngrams(..., ignore_stopwords=True)`
  (default) keeps a window only when *every* token is a content word;
  the token sequence stays intact, so no cross-boundary phrases are
  fabricated. `collocations(..., exclude_stopwords=True)` (default)
  drops pairs containing a stop-word token.
- **PMI scoring** — natural-log `log(p(pair) / (p(w1) * p(w2)))` over
  adjacent non-stop pairs, `min_count` guard (default 2) so singletons
  never rank as collocations; ranking PMI-descending, ties by count
  then first occurrence.
- **KWIC contract** — whole-word match on the canonical key
  (diacritics-insensitive: `العِلْم` finds `العلم`; no stemming:
  `علماء` is not a match), `match_count` reports all occurrences even
  when `max_lines` caps the lines, and every `char_offset` is a
  verbatim `text[offset:...]` address (verified per line in tests).
- **Determinism** — ordering is count descending, then PMI
  (collocations), then first occurrence; empty text and absent
  keywords are valid zero results, never errors; all three results
  carry `to_dict()`/`to_json()` matching the CLI `--json` keys.

Validation contract: non-`str` input raises `InvalidTextError`
(`ngrams()` also rejects non-`int`/`bool` `n`); `n < 1` raises
`ValueError` (same contract as `chunk()`). Python 3.9-compatible
(no 3.10+ APIs). 43 new tests (captured-output basics across the three
functions, surface/engine identity, deterministic repeat, canonical-key
and stop-word filtering contracts, KWIC offset addressing, whole-word
and diacritics-insensitive matching, serialization round-trips, CLI
zero-drift incl. file + missing-file + `--width` + `--min-count` cases,
exports/manifest counts 266/63, typed validation) + count pins updated
in 26 existing test files; 3,545 tests collected (3,530 passed + 15 optional-backend skips).

## [1.46.0] — 2026-12-19

"ما الذي تضمّنه هذه المجموعة من النصوص العربية، وكيف يختلف نصان؟" — in
one call. **A new top-level module — `aranorm.corpus` with seven
functions (`corpus`, `overlap`, `corpus_compare`, `corpus_stopwords`,
`diff`, `diff_from_normalization`, `matrix`) and nine re-exported
records — exposes the corpus engines as a one-call surface**:
corpus-wide stop-word/content statistics, pairwise Jaccard overlap with
per-document distinctiveness, two-corpus comparison, domain stop-word
mining, token-level diffs and full pairwise similarity matrices — all
over the original `analysis` engines (`CorpusAnalyzer`,
`CorpusStopWordsBuilder`, `TextDiffReport`, `TextSimilarityMatrix`) with
zero drift. 256 named exports. New CLI command `overlap` (`-f FILE`
one-document-per-line + `--json`), and the existing `corpus`, `diff`
and `similar` commands now route through the same surface (zero drift):
60 commands. Capability manifest `corpus` section. Bilingual guide
`docs/corpus.md` + `docs/ar/corpus.md` with executed examples (all
values captured from real executions on 1.46.0); `api.md` (EN/AR)
corpus-toolkit sections + symbol-index rows + AR TOC renumbered;
`cli.md` (EN/AR) overlap command block; indexes EN/AR (59 deep guides /
64 Arabic) + README (badge 3,492, corpus bullet in the AI/agents list,
one-call heading + stable facts 256/60) + CHANGELOG updated; `llms.txt`
header/index/counts updated; `llms-full.txt` regenerated (60 docs,
version 1.46.0, no missing files).

Plus two real engine fixes. (1) **Overlap pair decoding**: the
`overlap_analysis` engine decoded the most/least-similar pair from the
flat similarity index with a fixed row-width division (`k // (n - 1)`),
which is only correct for the first row of the triangular enumeration —
with three documents the least-similar pair was reported as `(1, 1)`
(a document paired with *itself*) instead of the true `(1, 2)`, and on
four documents every pair beyond the first row drifted. The pair list
is now tracked explicitly, so every reported pair matches an `"i,j"`
key of the returned `overlap_matrix`, regression-tested on 3- and
4-document corpora. (2) **Stop-word list repair**: 159 high-frequency
*content* words had been mis-filed as stop words in `universal.txt`
(and 158 in `msa.txt`) — book/place/body/month/noun entries like
الكتاب، الصف، الصفحه، السوق، الرياض، الصين، الشمس، الطب، الجيش،
الدكتور، المدرسه — silently inflating stop-word ratios and burying
real keywords in every downstream statistic (the docs even asserted
`is_stop("السوق") == True`). The list is now 2,290 universal words
(was 2,449) and every captured value that changed has been re-executed
and re-locked (similarity 0.6635→0.7683 on the market pair, keyword
boundaries 26→27 content / 8→7 stop, الرياض replacing كبيرة in the
sport-report keywords, cookbook/stopwords-guide pipeline captures,
integrations NLTK union 2696→2537).

Plus a real serialization feature: `CorpusAnalysisResult`,
`DocumentStats` and `CorpusStopWordsResult` gained `to_dict()`/
`to_json()` — set-valued fields are emitted as *sorted* lists for
cross-process determinism (the same contract the 1.42.0 release applied
to its own surfaces), proven by round-trip and three-interpreter-safe
sorted-order tests.

63 new tests (surface/engine identity for all seven functions, the
pair-decoding fix as 3- and 4-document regression tests with
pair-matches-matrix-key invariants, captured-output basics across the
toolkit, serialization round-trips and sorted-set determinism, the
1.46.0 stop-word repair as captured-value re-locks across
insights/reporting/similarity, CLI zero-drift incl. the new `overlap`
command with file/missing-file/single-doc/blank-line cases,
exports/manifest counts 256/60) + count pins updated in 30 existing
test files; 3,492 tests total.

## [1.45.0] — 2026-12-19

"كيف أقسّم النص العربي الطويل إلى قطع جاهزة للنموذج؟" — in one call. **A
new top-level module — `aranorm.chunking` with `chunk(text, *,
max_tokens=512, overlap_tokens=0, respect_sentences=True)` — exposes the
utils chunker as a one-call LLM/RAG surface**: sentence-aware pieces of
at most `max_tokens` whitespace tokens each, an optional sliding-window
overlap that repeats tail tokens at the start of the next chunk, word
mode for hard splits, and `TextChunk` records with `to_dict()`/
`to_json()`. The release also ships one real engine fix and one
inventory repair, both regression-tested.

### Added
- `chunk(text, *, max_tokens=512, overlap_tokens=0, respect_sentences=True)`
  — one-call chunking returning `List[TextChunk]` with `text`, `index`,
  `char_start`, `char_end`, `token_count`, `is_last`; every record
  carries `to_dict()`/`to_json()` matching the CLI JSON keys.
- 4 new top-level exports: `chunk`, `chunk_text`, `TextChunk`,
  `TextChunker` — 236 → 240 top-level public exports.
- `TextChunk.to_dict()` / `TextChunk.to_json()` — the chunker's records
  previously had no serialization contract.
- New CLI sub-command `chunk` (positional text or `--file/-f`,
  `--max-tokens`, `--overlap-tokens`, `--no-sentences`, `--json`) —
  58 → 59 CLI commands; human output prints the per-chunk rows,
  `--json` emits the exact `to_dict()` list. Zero drift: the handler
  calls the same surface.
- New capability-manifest section `chunking` (functions, defaults,
  method, offset-addressability, determinism flags); the curated CLI
  summary for `chunk` keeps the drift-prevention test green.
- Bilingual guide `docs/chunking.md` + `docs/ar/chunking.md` with
  executed examples (all values captured from real executions on
  1.45.0), including a chunk → normalize → embed RAG recipe.

### Fixed
- **TextChunker exact-span invariant (real correctness fix)**: the
  engine rebuilt each chunk's text by joining tokens with single
  spaces and fabricated the end offset as `start + len(joined)`, so any
  document whose chunk span contained newlines or repeated whitespace
  misaddressed the source — `text[c.char_start:c.char_end] == c.text`
  failed for every blank-line-separated text (each paragraph boundary
  `\n\n` sat inside the true span while `.text` held a space-joined
  reconstruction). Worse, a pre-existing double-offset bug introduced
  during this rewrite's probe phase is itself what the new span-based
  engine eliminates entirely: tokens now carry exact
  `(token, char_start, char_end)` spans and every chunk is the verbatim
  source slice `text[first_start:last_end]` — the invariant holds by
  construction and is regression-tested on blank-line, vocalized,
  overlap and word-mode inputs. Single-spaced plain text produces
  byte-identical chunks to the old engine (the captured examples in
  `docs/utils.md` §7 remain exact).
- **llms-full.txt inventory repair**: `docs/reporting.md` had been
  absent from the flattened single-file documentation since its 1.44.0
  release (the same omission family as lexis/discourse in
  1.39.0/1.40.0) — AI assistants ingesting `llms-full.txt` never saw
  the composite-reporting guide. `scripts/build_llms_full.py` now
  flattens `reporting` (and the new `chunking`) in the one-call reading
  order; `llms.txt` also gains the chunking guide entry and refreshed
  counts (240 exports / 59 commands / 3,427 tests).
- Stale `_LIBRARY_SUMMARY` count in `aranorm.capabilities()` — said
  "57 CLI commands" since 1.43.0 while the parser already exposed 58;
  now 59. Stale "44-command CLI" in the CITATION.cff abstract →
  59-command CLI.

### Tests
- 38 new tests (surface/engine identity, the exact-span invariant as
  blank-line/vocalized/overlap/word-mode regression tests, the
  overlap-tail drop contract, serialization contracts, validation
  errors, empty input, batch consistency, deterministic repeat, CLI
  zero-drift incl. file + missing-file + stdin + `--no-sentences` +
  overlap cases, exports/manifest counts 240/59) + count pins updated
  in 22 existing test files; 3,424 tests total.

## [1.44.0] — 2026-12-18

"ما الصورة الكاملة لهذا النص؟" — in one call. **A new top-level module —
`aranorm.reporting` with `report(text, *, top_n=5, max_sentences=2)` —
composes the nine established one-call surfaces (textanalysis,
sentiment, emotions, entities, topics, keywords, readability, style,
summarize) into a single `TextReport` digest**: statistics
(word/sentence counts, complexity, diversity, dialect hint), sentiment
label + score, dominant emotion, primary topic with confidence,
entity count by class, top keywords, readability score + band, style
label and the extractive summary — every field copied verbatim from the
corresponding surface, so `report(text).sentiment_label ==
sentiment(text).label` always (one implementation, ten entry points,
zero drift). A deterministic one-line `overview` digest is included for
quick inspection and JSON consumers. The new `report` CLI command
routes through the same surface. The release also ships one real engine
fix, regression-tested.

### Added
- `report(text, *, top_n=5, max_sentences=2)` — one-call composite
  full-picture digest returning `TextReport` (`original_text`,
  `word_count`, `sentence_count`, `avg_sentence_length`,
  `lexical_diversity`, `estimated_complexity`, `dialect_hint`,
  `sentiment_label`/`sentiment_score`, `dominant_emotion`/
  `emotion_confidence`, `primary_topic`/`topic_confidence`/
  `top_topics`, `entity_count`/`entities_by_type`, `keywords`/
  `keyword_count`, `readability_score`/`readability_label`,
  `style_label`, `summary_text`/`summary_sentence_count` and the
  computed `overview` digest) with `to_dict()`/`to_json()`.
- 2 new top-level exports: `report`, `TextReport` — 234 → 236 top-level
  public exports.
- New CLI sub-command `report` (positional text or `--file/-f`,
  `--top-n`, `--max-sentences`, `--json`) — 57 → 58 CLI commands; human
  output prints the eleven digest rows, `--json` emits the exact
  `to_dict()` payload. Zero drift: the handler calls the same surface.
- New capability-manifest section `reporting` (functions, composed
  surfaces, method, determinism flags); the curated CLI summary for
  `report` keeps the drift-prevention test green.
- Bilingual guide `docs/reporting.md` + `docs/ar/reporting.md` with
  executed examples (all values captured from real executions on
  1.44.0).
- 28 new tests (captured-output basics across the digest, field-by-field
  zero-drift composition against all nine surfaces, the keyword
  merging fix as canonical-key and end-to-end regression tests,
  serialization contracts, CLI zero-drift incl. file + missing-file
  cases, exports/manifest counts 236/58, typed validation).

### Fixed
- **KeywordExtractor clitic merging (real recall/precision fix)**:
  clitic-glued surface forms of one word were reported as unrelated
  keywords — "الطاقة الشمسية مصدر مهم للطاقة النظيفة والطاقة المتجددة"
  reported `والطاقة` / `للطاقة` / `الطاقة` as three separate keywords
  with frequency 1 each, splitting the true frequency 3 of `الطاقة`
  (37.5% of that text) across three entries and burying the real top
  keyword at score 0.625. Candidates are now grouped by a conservative
  proclitic-stripped canonical key (up to three layers: `ال` at ≥ 4
  chars, the merged `لل` at ≥ 5, the conjunction `و`/`ف` at ≥ 5, the
  prepositions `ب`/`ل`/`ك` at ≥ 6 — so كتاب، لسان، لعبة، كريم، ولد، لكن
  keep their leading letter), frequencies are merged and the
  representative surface form (highest frequency, earliest-occurrence
  tie-break) is kept — the same text now reports `('الطاقة', 0.875)` as
  the top keyword with 6 keyword groups instead of 8, and on a real
  news article the merged `محطات`+`المحطات` (true frequency 2) now
  correctly outranks singletons. The TF-IDF reference corpus is keyed
  canonically too, so merged keywords still find their document
  frequency.

## [1.43.0] — 2026-12-18

"ما التشريح الإحصائي الكامل للنص؟ وأين التضاد (الطباق)؟" — the two
remaining engines — are now one call each. **A new top-level module —
`aranorm.textanalysis` with `textanalysis(text, *, top_n=10)` and
`contrast(text)` — exposes the composite full-text statistics report
(`TextAnalyzer`: stop-word density via the universal registry,
content-word mining, frequency tables, sentence statistics, complexity
heuristic, stop-word dialect hint) and the antonym-pair scan
(`ContrastAnalyzer`: a curated 100+-pair تضاد lexicon with
proclitic/article handling) as first-class one-call surfaces**, so the
full statistical anatomy and classical antithesis no longer require
reaching into `aranorm.analysis`. The `contrast` CLI handler is routed
through the new surface — one implementation, multiple entry points,
zero drift. The release also ships two real engine fixes, both
regression-tested.

### Added
- `textanalysis(text, *, top_n=10)` — one-call full statistical anatomy
  returning `TextAnalysisResult` (`original_text`, `total_tokens`,
  `total_words` — non-empty Arabic words only, `total_chars`,
  `unique_words`, `stop_words_count`/`stop_words_ratio` 0.0-1.0,
  `content_words_count`/`content_words_ratio`, order-preserving
  `content_words`, `stop_words_found`/`stop_words_by_category`,
  `word_frequency`/`content_word_frequency`, rank-ordered
  `top_content_words` capped by `top_n` (default 10),
  `avg_word_length`, `lexical_diversity` 0.0-1.0, `stop_word_density`,
  `estimated_complexity` simple/moderate/complex, `sentence_count`,
  `avg_sentence_length`, `dialect_hint` EGY/GLF/LEV/IRQ/NOR or `None`)
  with `to_dict()`/`to_json()`.
- `contrast(text)` — one-call antonym (تضاد/طباق) detection returning
  `ContrastResult` (offset-addressable `contrast_pairs` — `ContrastPair`
  records with `member_a`, `member_b`, the `second_start`/`second_end`
  span of the member completing the opposition and the `normalised_key`
  for grouping — `contrast_density`, `unique_pairs`, `label`
  contrastive/moderate/neutral, and the `contrast_pairs_count`
  property) with `to_dict()`/`to_json()`.
- 5 new top-level exports: `TextAnalysisResult`, `ContrastResult`,
  `ContrastPair` — plus the two functions: 229 → 234 top-level public
  exports.
- New capability-manifest section `textanalysis` (functions,
  complexity/contrast labels, dialect hints, determinism flags).
- Bilingual guide `docs/textanalysis.md` + `docs/ar/textanalysis.md`
  with executed examples (all values captured from real executions on
  1.43.0).
- 25 new tests (captured-output basics across both functions, both
  engine fixes as regression tests, surface/engine identity, batch
  consistency, to_dict/to_json contracts, CLI zero-drift incl. file +
  missing-file cases, exports/manifest counts 234, typed validation) +
  count pins updated in 12 existing test files; 3,358 tests total.

### Fixed
- **Isolated tatweel/diacritic tokens counted as words**:
  `TextAnalyzer.analyze` counted every token matching the Arabic-letter
  pattern — including tokens whose cleaned form is empty, such as a
  bare tatweel `"ـ"` — inflating `total_words` and deflating
  `lexical_diversity` and `avg_word_length` (`"كتاب ـ علم"` reported 3
  words, 0.6667 diversity and 2.33 average word length instead of 2
  words, 1.0 and 3.5). Only tokens with a non-empty cleaned form now
  count as words.
- **Digit/Latin-glued antonym members never matched**: the contrast
  engine's word tokenizer keeps digits and Latin letters glued to
  words, so `"الخير2020"` normalised to `"خير2020"` and never matched
  its lexicon entry — `"الخير2020 والشر"` reported no pairs and a
  `"neutral"` verdict. Non-Arabic-letter characters are now stripped
  before lookup, restoring the pair (`contrastive`, density 1.0)
  without changing the clean-text behaviour.

### Changed
- CLI `contrast` routes through the one-call `contrast()` surface (zero
  drift). Documentation parity fixes: the `One-call text metrics`
  section (added in 1.42.0) was missing from the api.md EN/AR tables of
  contents — both TOCs now list it and the new `One-call text analysis`
  section; the captured `aranorm capabilities` sample in cli.md EN/AR
  was stale at "218 public exports / 1.42.0" and now reads 234 /
  1.43.0; a duplicated textmetrics row in docs/ar/index.md was removed.

## [1.42.0] — 2026-12-18

"ممّ يتكوّن النص؟ وما جودته؟ وأي الكلمات تسوده؟ وأي العبارات الثابتة
يحتويها؟" — the four quantitative-shape questions — are now one call
each. **A new top-level module — `aranorm.textmetrics` with
`profile(text)`, `quality(text)`, `wordfreq(text, top_n=10)` and
`idioms(text)` — exposes the 22-axis composite profiler
(`AnalysisProfiler`), the weighted quality scorer
(`QualityScoreAnalyzer`), the vocabulary frequency/diversity profiler
(`WordFrequencyProfiler`) and the idiom detector (`IdiomAnalyzer`) as
first-class one-call surfaces**, so quantitative text profiling no
longer requires reaching into `aranorm.analysis`. The `textprofile`,
`quality`, `freqprofile` and `idioms` CLI handlers are routed through
the new surfaces — one implementation, three entry points, zero drift
(`textprofile --axes` keeps its subset engine path). The release also
ships one real determinism fix in the idiom engine.

### Added
- `profile(text)` — one-call 22-axis composite profiling returning
  `ProfilerResult` (`text`, `axes` — a dict of 22 plain-dict payloads
  each with its `label` and full metrics — and `insights`, a list of
  cross-signal `ProfilerInsight(rule, message)` notes derived from two
  or more axes) with `to_dict()`/`to_json()`.
- `quality(text)` — one-call weighted composite score returning
  `TextQualityScore` (`score` 0-100, `label` excellent/good/fair/poor,
  eight weighted `ComponentScore` records whose weights sum to exactly
  1.0, `issues`, `suggestions`, `analyzed_text_length`) with
  `to_dict()`/`to_json()`/`summary()`.
- `wordfreq(text, top_n=10)` — one-call frequency/diversity profiling
  returning `WordFrequencyResult` (rank-ordered `FrequencyEntry`
  records with `word`/`count`/`rank`/`relative_frequency`/
  `first_positions`, `total_tokens`, `unique_types`, `type_token_ratio`,
  `corrected_ttr`, `root_ttr`, `lexical_density`, `zipf_exponent`,
  `top_n`) with `to_dict()`/`to_json()`.
- `idioms(text)` — one-call fixed-expression detection returning
  `IdiomAnalysisResult` (offset-addressable `IdiomSpan` records with
  `text`/`canonical`/`category`/`start`/`end`, `idiom_count`,
  `by_category`, `unique_idioms`) with `to_dict()`/`to_json()`.
- 8 new top-level exports: `ProfilerResult`, `ProfilerInsight`,
  `TextQualityScore` (now re-exported through the surface),
  `ComponentScore`, `WordFrequencyResult`, `FrequencyEntry`,
  `IdiomAnalysisResult`, `IdiomSpan` — plus the four functions: 218 →
  229 top-level public exports.
- New capability-manifest section `textmetrics` (functions, quality
  labels, diversity metrics, determinism flags).
- Bilingual guide `docs/textmetrics.md` + `docs/ar/textmetrics.md` with
  executed examples (all values captured from real executions on
  1.42.0).
- 36 new tests (captured-output basics across all four functions, the
  determinism fix as first-occurrence and cross-process regression
  tests, surface/engine identity, batch consistency, to_dict/to_json
  contracts, CLI zero-drift incl. file + missing-file + --axes cases,
  exports/manifest counts 229, typed validation) + count pins updated
  in 13 existing test files; 3,333 tests total.

### Fixed
- **Idiom engine determinism (cross-process output drift)**:
  `IdiomAnalysisResult.unique_idioms` was built from a bare set,
  `list({s.canonical for s in spans})`, whose salted iteration order
  varies across processes — the same determinism-bug family fixed for
  rhetorical `figures` in 1.38.0. JSON pipelines and documentation
  captured different orders for the same text on different runs. It is
  now built with `dict.fromkeys`, ordered by first occurrence,
  restoring the determinism contract (proven by a three-interpreter
  regression test).

### Changed
- CLI `textprofile` / `quality` / `freqprofile` / `idioms` route through
  the one-call surfaces (zero drift); `freqprofile`'s surface default
  `top_n=10` mirrors the CLI, while the engine wrapper keeps its 20.

## [1.41.0] — 2026-12-17

"ما التواريخ المذكورة؟ وكم عدداً ونسبة ومبلغاً يحويه النص؟ ولمن تشير
الضمائر المتصلة؟ وما الأخطاء الإملائية وكيف تُصحَّح؟" — the four
concrete-signal questions — are now one call each. **A new top-level
module — `aranorm.signals` with `dates(text)`, `numbers(text)`,
`pronouns(text)` and `spelling(text)` — exposes the date analyzer
(`DateAnalyzer`), the numeric-expression analyzer (`NumericAnalyzer`),
the clitic engine (`PronounAnalyzer`) and the spelling analyzer
(`SpellingAnalyzer`) as first-class one-call surfaces**, so concrete
signal extraction no longer requires reaching into `aranorm.analysis`.
The `dates`, `numbers` and `spelling` CLI handlers are routed through
the new surfaces — one implementation, three entry points, zero drift
(`pronouns` keeps its per-token line semantics on the same fixed
engine). The release also ships one real recall fix and one real engine
feature.

### Added
- `dates(text)` — top-level one-call calendar-date extraction returning
  the frozen `DateResult`: offset-addressable `dates` (`DateSpan`:
  `raw`, `kind` `hijri` / `gregorian` / `numeric`, `day` / `month` /
  `year`, `month_name`, `gregorian_iso`, `hijri_iso`, `note`, `start`,
  `end`), `date_count`, `hijri_count`, `gregorian_count`,
  `numeric_count`, `calendars`, `years`, `iso_dates` and `word_count`.
  Hijri↔Gregorian conversion uses the deterministic tabular
  (Kuwaiti-algorithm) civil calendar with the ±1-day caveat carried in
  the span note; conversion ranges 1300–1500 AH / 1900–2100 CE.
- `numbers(text)` — top-level one-call numeric-expression extraction
  returning the frozen `NumericResult`: offset-addressable `spans`
  (`NumericSpan` with `category` `western_digits` /
  `arabic_indic_digits` / `written_numbers` / `percentage` / `currency`
  / `time_expression` / `ordinal`), per-category counts,
  `digit_system_mix` (western + Arabic-Indic digits side by side — a
  style hint) and `numeric_density`.
- `pronouns(text)` — **new text-level engine capability (1.41.0)**:
  tokenizes the input, decomposes every Arabic word with the clitic
  engine and returns the frozen `PronounTextResult`: offset-addressable
  `attached_pronouns` (`PronounMention`: `text` (the word), `pronoun`
  (the attached suffix), `role` (grammatical role), `stem`, `prefixes`,
  `suffixes`, `start`, `end`), per-word `tokens`
  (`PronounAnalysisResult` with `CliticSegment` segments),
  `token_count`, `pronoun_count`, `pronoun_ratio` (0.0-1.0), `by_role`
  (role → count) and `label` (`pronoun-rich` at ratio >= 0.15,
  `moderate` at >= 0.05, else `sparse`). The engine previously only
  decomposed single tokens (`analyze_pronoun`); the `pronouns` CLI
  command keeps its per-token line semantics on the same fixed engine.
- `spelling(text)` — top-level one-call spelling report returning the
  frozen `SpellingReport`: `original_text`, `corrected_text`,
  `total_words`, `spelling_issues_found`, `unique_issues`,
  `correct_ratio` (0.0-1.0), `corrections` (`SpellingCorrection`:
  `word`, `replacement`, `count`, `category` `hamza` / `waw` / `alef` /
  `typo`, `suggestions` with per-suggestion confidence),
  `category_distribution` and heuristic `confidence`.
- `DateResult` / `DateSpan` / `NumericResult` / `NumericSpan` /
  `PronounTextResult` / `PronounMention` / `PronounAnalysisResult` /
  `CliticSegment` / `SpellingCorrection` promoted to the top level
  (`SpellingReport` was already exported) — 218 named public exports.
- `signals` section in the capability manifest
  (`aranorm.capabilities()`): the four functions, the three date kinds,
  the seven numeric categories, the three pronoun labels, the four
  spelling categories and the offset-addressable + deterministic flags.
- Bilingual guide `docs/signals.md` + `docs/ar/signals.md` with executed
  examples (all values captured from real executions on 1.41.0).
- 35 new tests (`tests/test_signals_surface.py`): captured-output
  basics across all four functions and labels, the vocalized-text
  recall fix as a regression test (engine level + CLI level), the
  text-level mining feature (offset contract, per-word decompositions,
  role statistics, label bands), surface/engine identity, batch
  consistency, `to_dict()`/`to_json()` contracts, CLI zero-drift
  including file + missing-file cases, exports/manifest counts 218 and
  typed validation; count pins updated in 11 existing test files.
  3,297 tests total.

### Fixed
- **Clitic decomposer rejected fully-vocalized tokens (recall fix):**
  the Arabic character-class check ran on the raw token, so any word
  carrying harakat (`كتابُهم`، `صفحاتِه`) failed
  `^[\u0621-\u064A...]+$` and was silently treated as non-Arabic
  ("نص غير عربي أو فارغ") — vocalized text produced zero
  decompositions and the `pronouns` CLI misreported every
  diacritic-bearing word. The check now runs on the diacritic-stripped
  form, the exact form the segmentation already works on, so
  `analyze_pronoun("كتابُهم")` returns stem `كتاب` + suffix `هم` and a
  vocalized sentence mines all its attached pronouns (8 mentions in the
  guide's dense example, previously 0). Latin/digit tokens are still
  rejected.

### Changed
- CLI `dates` / `numbers` / `spelling` handlers route through the
  one-call surfaces (zero drift — same engine objects, same JSON
  contract); stale captured `aranorm capabilities` outputs in
  `docs/cli.md` + `docs/ar/cli.md` refreshed (1.35.0 → 1.41.0, 162 →
  218 public exports, 53 → 57 curated CLI summaries); README one-call
  heading, surfaces list and stable-name facts extended with the
  signals surface; llms.txt header/index/counts updated; llms-full.txt
  regenerated (53 docs, version 1.41.0, no missing files).

## [1.40.0] — 2026-12-17

"من يعود إليه الضمير؟ وهل تترابط الجمل؟ وأين الاستفهام البلاغي؟ ومن يقول
ماذا؟" — the four beyond-the-sentence discourse questions — are now one
call each. **A new top-level module — `aranorm.discourse` with
`anaphora(text)`, `coherence(text)`, `rquestions(text)` and
`quotation(text)` — exposes the anaphora analyzer (`AnaphoraAnalyzer`),
the coherence scorer (`CoherenceAnalyzer`), the rhetorical-question
analyzer (`RhetoricalQuestionAnalyzer`) and the quotation analyzer
(`QuotationAnalyzer`) as first-class one-call surfaces**, so discourse
analysis no longer requires reaching into `aranorm.analysis`. The
`anaphora`, `coherence`, `rquestions` and `quotation` CLI handlers are
routed through the new surfaces — one implementation, three entry points,
zero drift. The release also ships a real recall fix in the
rhetorical-question engine.

### Added
- `anaphora(text)` — top-level one-call reference mapping returning the
  frozen `AnaphoraResult`: `label` (`tightly-cohesive` / `moderate` /
  `loose`), offset-addressable `attached_pronouns` /
  `independent_pronouns` / `demonstratives` / `relative_references`
  (`AnaphoraMention`: `text`, `mention_type`, `start`, `end`),
  `lexical_rementions`, `reference_density` (mentions per 100 words),
  `cohesion_score` in `[0, 1]`, `word_count` and `sentence_count`;
  `to_dict()` / `to_json()` match the CLI JSON keys exactly.
- `coherence(text)` — top-level one-call cross-sentence coherence
  returning the frozen `CoherenceScore`: `score` (weighted 0.0-1.0),
  `label` (`strong` / `moderate` / `weak` / `fragmented`),
  `sentence_count`, `content_word_count`, `connective_count`,
  `breakdown` (`CoherenceBreakdown`: `axis`, `value`, `weight`,
  `contribution` over `lexical_repeat` 0.35, `connectors` 0.25,
  `sentence_balance` 0.15, `topic_consistency` 0.25) and flat `axes`;
  `to_dict()` / `to_json()` match the CLI JSON keys exactly.
- `rquestions(text)` — top-level one-call rhetorical/direct question
  detection returning the frozen `RhetoricalQuestionsResult`: `label`
  (`interrogative-rich` / `moderate` / `plain`), offset-addressable
  `questions` (`RhetoricalQuestion`: `text`, `question_type`
  `inversion` / `direct` / `marker`, `start`, `end`),
  `inversion_questions`, `direct_questions`, `rhetorical_markers` and
  `question_density` (per 100 words); `to_dict()` / `to_json()` match
  the CLI JSON keys exactly.
- `quotation(text)` — top-level one-call quotation environments
  returning the frozen `QuotationResult`: `label` (`quoted` /
  `partially_quoted` / `plain`), offset-addressable `spans`
  (`QuotationSpan`: `text`, `category`, `start`, `end`),
  `quotation_types` (category → count), `quotation_ratio`,
  `partial_count` (unclosed environments) and `word_count`;
  `to_dict()` / `to_json()` match the CLI JSON keys exactly.
- `AnaphoraResult`, `AnaphoraMention`, `CoherenceScore`,
  `CoherenceBreakdown`, `RhetoricalQuestionsResult`,
  `RhetoricalQuestion`, `QuotationResult` and `QuotationSpan`
  re-exported at the top level — **205 named public exports** (up from
  193).
- A `discourse` section in the capability manifest (`functions`,
  `anaphora_labels`, `coherence_labels`, `rquestions_labels`,
  `quotation_labels`, `method`, `offset_addressable`,
  `deterministic`).
- Bilingual guide `docs/discourse.md` + `docs/ar/discourse.md` with
  executed examples (every printed value captured from real executions
  on 1.40.0), and the new surface documented in `docs/api.md` +
  `docs/ar/api.md` (one-call discourse section, TOCs renumbered 1–33)
  and `docs/cli.md` + `docs/ar/cli.md` (zero-drift routing notes for
  the four commands).
- `tests/test_discourse_surface.py` — 37 new tests (captured-output
  basics across all four functions and labels, the engine fix as a
  regression test, surface/engine identity, offset contract, batch
  consistency, to_dict/to_json contracts, CLI zero-drift incl. file +
  missing-file cases, exports/manifest counts 205, typed validation)
  and export-count pins updated in 8 existing test files — **3,277
  tests total** (up from 3,240).

### Fixed
- **Rhetorical-question recall: ألم / ألا are confirmed by any
  following word.** The two-word inversion heads `ألم` / `ألا` were
  confirmed only when followed by the كان family (`ألم يكن`...), so
  the most common classical rhetorical inversions — `ألم تروا`,
  `ألم نشرح`, `ألا ترى` — were silently missed. Any following word
  now confirms them, while `أما` keeps the stricter verb confirmation
  because it doubles as the emphasis particle (`أما أنت` is not a
  question). The shadda form `كنّ` is also matched in its cleaned form
  `كن` — diacritics are stripped before the comparison, so the old
  literal entry could never match.

## [1.39.0] — 2026-12-17

"كم كلمة أجنبية في هذا النص؟ وكم ثراء اشتقاقه؟ وكم حشوه؟ وكم عمق كلماته؟"
— the four vocabulary-texture questions — are now one call each. **A new
top-level module — `aranorm.lexis` with `loans(text)`, `roots(text)`,
`fillers(text)` and `complexity(text)` — exposes the loanword analyzer
(`LoanwordAnalyzer`), the root-density analyzer (`RootDensityAnalyzer`),
the filler analyzer (`FillerAnalyzer`) and the complexity analyzer
(`ComplexityAnalyzer`) as first-class one-call surfaces**, so vocabulary
profiling no longer requires reaching into `aranorm.analysis`. The `loans`,
`roots`, `fillers` and `complexity` CLI handlers are routed through the new
surfaces — one implementation, three entry points, zero drift. The release
also ships two real accuracy fixes in the engines themselves.

### Added
- `loans(text)` — top-level one-call foreign-vocabulary detection
  returning the frozen `LoanwordResult`: `label`
  (`pure_arabic` / `loanwords` / `mixed`), `loanword_count` /
  `loanword_ratio`, `latin_count` / `latin_ratio`, `foreign_density`,
  offset-addressable `spans` (`LoanwordSpan`: `text`, `category`,
  `start`, `end`), canonical `samples` and `word_count`; `to_dict()` /
  `to_json()` match the CLI JSON keys exactly.
- `roots(text)` — top-level one-call trilateral-root derivation
  profile returning the frozen `RootDensityResult`: `label`
  (`root_rich` / `balanced` / `sparse`), `root_count`,
  `unique_roots`, `hapax_ratio`, `top_root` (`{"root": ...,
  "frequency": ...}` or `None`) and `diversity_index` in `[0, 1]`;
  `to_dict()` / `to_json()` match the CLI JSON keys exactly.
- `fillers(text)` — top-level one-call filler/repetition noise
  detection returning the frozen `FillerResult`: `label`
  (`clean` / `repetitive` / `filler_heavy`), offset-addressable
  `filler_spans` (`FillerSpan`: `text`, `start`, `end`) and
  `repetition_spans` (`RepetitionSpan`: `word`, `first_start`,
  `second_start`, `second_end`), `filler_count`, `repetition_count`,
  `filler_density`, `repetition_density` and `word_count`;
  `to_dict()` / `to_json()` match the CLI JSON keys exactly.
- `complexity(text)` — top-level one-call morphological complexity
  profile returning the frozen `ComplexityResult`: `label`
  (`simple` / `moderate` / `complex`), `avg_word_length`,
  `max_word_length`, `fused_ratio`, `length_distribution`
  (int-keyed on the record, string-keyed in `to_dict()`) and
  `word_count`; `to_dict()` / `to_json()` match the CLI JSON keys
  exactly.
- `LoanwordResult`, `LoanwordSpan`, `RootDensityResult`,
  `FillerResult`, `FillerSpan`, `RepetitionSpan` and
  `ComplexityResult` re-exported at the top level — **193 named
  public exports** (up from 182).
- A `lexis` section in the capability manifest (`functions`,
  `loans_labels`, `roots_labels`, `fillers_labels`,
  `complexity_labels`, `method`, `offset_addressable`,
  `deterministic`).
- Bilingual guide `docs/lexis.md` + `docs/ar/lexis.md` with executed
  examples (every printed value captured from real executions on
  1.39.0), and the new surface documented in `docs/api.md` +
  `docs/ar/api.md` (one-call lexis section, TOCs renumbered 1–32)
  and `docs/cli.md` + `docs/ar/cli.md` (zero-drift routing notes
  for the four commands).
- `tests/test_lexis_surface.py` — 32 new tests (captured-output
  basics across all four functions and labels, the two engine
  fixes as regression tests, surface/engine identity, offset
  contract, batch consistency, to_dict/to_json contracts, CLI
  zero-drift incl. file + missing-file cases, exports/manifest
  counts 193, typed validation) and export-count pins updated in
  7 existing surface test files — **3,240 tests total** (up from
  3,208).

### Fixed
- **Filler span offsets now address the source text.** The filler
  engine searched a diacritic-stripped copy of the input and applied
  the stripped offsets verbatim to the original — any diacritic or
  alef variant before a phrase shifted every following span,
  producing corrupted slices such as `"ً في الوا"` that did not
  address the source. Matching now goes through a
  normalised-text/index-map pair and every span satisfies
  `text[span.start:span.end] == span.text`. A shorter lexicon entry
  fully contained in a longer match (والحقيقة inside والحقيقة أن) no
  longer double-counts the same source site either — deterministic
  longest-match-wins.
- **Loanword recall: the definite article is stripped before
  lookup.** The prefix stripper removed only a single conjunction
  letter (و، ف، ب، ك، ل), so `التليفون` / `التلفزيون` / `الراديو` /
  `والراديو` / `بالتلفزيون` — by far the most frequent real-prose
  shapes — never matched their dictionary entries. Up to two prefix
  layers (a conjunction letter or `ال`) are now removed, and the
  original token (with prefixes) remains the reported span text.

### Changed
- The `loans`, `roots`, `fillers` and `complexity` CLI handlers
  route through the new one-call surfaces (zero drift; the captured
  CLI outputs in the docs are unchanged except where the engine
  fixes improve recall).
- README, docs indexes (EN/AR), llms.txt and llms-full.txt updated
  for the new surface and counts.

## [1.38.0] — 2026-12-16

"ما الصور البلاغية في هذا النص؟ وما إيقاعه؟" — the two balāgha questions —
are now one call each. **A new top-level module — `aranorm.rhetoric` with
`figurate(text)` and `rhythm(text)` — exposes the rhetorical-figure
analyzer (`FigurateAnalyzer`) and the cadence analyzer (`RhythmAnalyzer`)
as first-class one-call surfaces**, so rhetorical-figure detection and
rhythm scoring no longer require reaching into `aranorm.analysis`. The
`figurate` and `rhythm` CLI handlers are routed through the new surfaces —
one implementation, three entry points, zero drift.

### Added
- `figurate(text)` — top-level one-call Arabic rhetorical-figure
  detection returning the frozen `FigurativeResult`: `label`
  (`rich` / `moderate` / `plain`), `figure_index` in `[0, 1]`, the
  detected `figures` list, offset-addressable `occurrences`
  (`FigureOccurrence`: `figure`, `words`, `start`, `end`),
  per-figure counters (`simile_count`, `tibaq_count`,
  `taraduf_count`, `takrir_count`), `takrir_words` and `word_count`;
  `to_dict()` / `to_json()` match the CLI JSON keys exactly.
- `rhythm(text)` — top-level one-call Arabic cadence scoring
  returning the frozen `RhythmResult`: `label`
  (`rhythmic` / `semi_rhythmic` / `flat`), `rhythm_index` in
  `[0, 1]`, `saj_signals`, offset-addressable `saj_pairs`
  (`SajPair`: `clause_a`, `clause_b`, `shared_stem`, `start`,
  `end`), `parallel_balance`, `repetition_density`,
  `poetic_line_ratio`, `sentence_count` and `word_count`; `to_dict()`
  / `to_json()` match the CLI JSON keys exactly.
- `FigureOccurrence`, `FigurativeResult`, `RhythmResult` and
  `SajPair` re-exported at the top level — **182 named public
  exports** (up from 176).
- A `rhetoric` section in the capability manifest
  (`functions`, `figurate_figures`, `figurate_labels`,
  `rhythm_labels`, `index_range`, `offset_addressable`,
  `deterministic`).
- Bilingual guide `docs/rhetoric.md` + `docs/ar/rhetoric.md` with
  executed examples (every printed value captured from real
  executions on 1.38.0), and the new surface documented in
  `docs/api.md` + `docs/ar/api.md` (one-call rhetoric section, TOCs
  renumbered 1-31), `docs/cli.md` + `docs/ar/cli.md` (zero-drift
  routing notes), the doc indexes, the README (quick-start block,
  AI facts, stable-name facts) and `llms.txt`.
- 28 new tests in `tests/test_rhetoric_surface.py` (captured-output
  basics across all figurate/rhythm labels, surface/engine identity,
  offset contract, batch consistency, `to_dict`/`to_json`
  contracts, CLI zero-drift with human + JSON + file + missing-file
  cases, exports/manifest counts 182, typed validation) — 3,208
  tests total.

### Fixed
- `tashbih` (simile) occurrence `end` offset: used to be a fixed
  `bridge end + 80` that could point past the end of the input and
  break offset-addressable spans (`text[occ.start:occ.end]`). It now
  addresses the real end of the detected content phrase. Locked by a
  regression test.
- The `figures` list is now ordered by first occurrence instead of
  bare set iteration order, whose string-hash salting made the order
  vary between processes — the determinism contract ("same input →
  same result") now holds across processes. Locked by a regression
  test.

### Compatibility
- Zero drift: `analyze_figurative()` / `analyze_rhythm()` and the
  `figurate` / `rhythm` CLI commands return identical payloads to
  before (modulo the two documented engine fixes); the new surfaces
  wrap the same engines. Python 3.9+ unchanged.

## [1.37.0] — 2026-12-16

"بأي أسلوب كُتب هذا النص؟" — the register question — is now one call.
**A new top-level function — `style(text)` in the new `aranorm.style`
module — exposes the weighted register analyzer (`StyleAnalyzer`, three
signal families) as a first-class one-call surface**, so "what register
is this text written in?" no longer requires reaching into
`aranorm.analysis`. The `style` CLI handler is routed through the new
surface — one implementation, three entry points, zero drift.

### Added
- `style(text)` — top-level one-call Arabic register (style) analysis
  returning the frozen `StyleAnalysisResult`: `label`
  (`formal` / `semi_formal` / `informal` / `mixed` / `digital`),
  `style_index` in `[-1, 1]` (the weighted blend
  `0.45*formal − 0.40*colloquial − 0.35*digital`), `signals`
  (`StyleSignals`: normalized `formal_markers`, `colloquial_markers`,
  `digital_signals` intensities), `formal_words`,
  `colloquial_words`, `elongations` (`emoji:N` / `elongation:N` /
  `slang:N` descriptors) and `emoji_count`; `to_dict()` / `to_json()`
  match the CLI JSON keys exactly. Non-`str` raises
  `InvalidTextError`; empty text is a valid neutral result (index
  `0.0`, neutral-zone label `digital`). Deterministic: no models, no
  network, no randomness. The three signal families: formal MSA
  markers (classical particles, report/office vocabulary,
  tanween-carrying adverbials), dialectal colloquial markers across
  the major dialects (normalize-aware matching), and digital/chat
  signals (emoji density, character elongation, internet slang) as a
  capped density over text length.
- `StyleAnalysisResult` and `StyleSignals` re-exported at the top
  level — 176 named public exports (was 173).
- New bilingual guide: `docs/style.md` + `docs/ar/style.md` — every
  example executed against the released package before being written
  (formal/informal/mixed/digital worked examples, the full label-band
  table, the captured CLI human and JSON outputs, register + dialect /
  sentiment / readability / keywords recipes, corpus bucketing recipe).
- Capability manifest gains a `style` section
  (`weighted_lexicon_and_pattern_register_scoring`, five labels,
  `[-1.0, 1.0]` index range, deterministic).

### Changed
- The `aranorm style` CLI handler routes through the one-call `style()`
  surface — CLI JSON output, `style(text).to_dict()` and
  `analyze_style(text).to_dict()` are byte-identical, locked by tests.
- `docs/api.md` + `docs/ar/api.md`: the "One-call style" /
  "الأسلوب من نداء واحد" section added and the table of contents
  renumbered (now 1–30).
- `docs/cli.md` + `docs/ar/cli.md`: the `style` command documents the
  1.37.0 zero-drift routing.
- `docs/index.md` + `docs/ar/index.md`: the style guide joins the
  "where do I start" table and the full guide list (46 deep guides,
  52 Arabic guides).
- README: the one-call quick-start heading now lists style (1.37.0),
  a `style()` example block with executed outputs, the style bullet in
  the AI/agents facts list, and refreshed stable facts (176 exports,
  3,180 tests).
- `llms.txt` header/index/counts updated; `llms-full.txt` regenerated
  (51 docs — now packs the style guide).

### Tests
- New `tests/test_style_surface.py` (18 tests): captured-output basics
  across all five labels, surface/engine identity, frozen-record and
  batch consistency, deterministic repeat calls, `to_dict()` key and
  `to_json()` round-trip contracts, CLI zero-drift (JSON + human),
  top-level exports and manifest counts (176), and typed validation.
- Export-count assertions in the five earlier surface test files
  updated 173 → 176. Full suite: 3,180 tests.

## [1.36.0] — 2026-12-16

"مَن ذُكر؟ أين؟ متى؟ كم؟ وما موضوع هذا النص؟" — the two comprehension
questions — are now one call each. **Two new top-level functions —
`entities(text, *, detect_types, name_threshold, location_override,
organization_override)` and `topics(text, *, topics, min_word_length)`
in the new `aranorm.understanding` module — expose the rule-based Arabic
NER (`EntityAnalyzer`, six entity classes with exact offsets) and the
lexicon topic classifier (`TopicClassifier`, 13 scored labels) as
first-class one-call surfaces**, so "who/where/when/how much?" and "what
is this about?" no longer require reaching into `aranorm.analysis`. The
`entities` and `topics` CLI handlers are routed through the new surfaces
— one implementation, three entry points, zero drift.

### Added
- `entities(text)` — top-level one-call Arabic NER returning the
  `EntityAnalysisResult`: six classes (`person`, `location`,
  `organization`, `money`, `date`, `phone` — the public tuple
  `ENTITY_TYPES`) as offset-addressable `EntitySpan` records (`text`,
  `start`, `end`, `entity_type`, deterministic `confidence` in
  `[0.0, 1.0]`; `text[start:end] == span.text` always), `by_type`
  grouped views, per-class counters and `coverage_ratio`; restriction
  via `detect_types`, custom vocabularies via `location_override` /
  `organization_override`; `to_dict()` / `to_json()` match the CLI JSON
  keys exactly. Non-`str` raises `InvalidTextError`; unknown types or
  empty restriction raise `ConfigurationError`; empty text is a valid
  zero-entity result. Deterministic: no models, no network, no
  randomness.
- `topics(text)` — top-level one-call lexicon topic classification
  returning the `TopicClassificationResult`: `primary_topic` over the
  13 scored labels in the public tuple `ALL_TOPICS` (`general` is the
  marker-free fallback verdict), `primary_score`, normalised top-2-gap
  `confidence` in `[0.0, 1.0]`, per-topic `TopicScore` records with
  `matched_terms` evidence chains and `coverage`, `top_topics` and word
  counts; restriction via the `topics` parameter; `to_dict()` /
  `to_json()` match the CLI JSON keys exactly. Non-`str` raises
  `InvalidTextError`; unknown topics or `min_word_length < 2` raise
  `ConfigurationError`; empty text is a valid `general` verdict with
  confidence `0.0`. Deterministic.
- `ENTITY_TYPES` and `ALL_TOPICS` promoted to the top level (the label
  universes an agent needs before calling); `EntityAnalysisResult`,
  `EntitySpan`, `TopicClassificationResult` and `TopicScore` re-exported
  at the top level — the public API grows from 165 to **173 named
  exports**.
- Capability manifest `understanding` section
  (`aranorm capabilities --json`): functions, entity types, topic
  labels, method, offset-addressable flag.
- New bilingual guide with executed examples:
  `docs/understanding.md` + `docs/ar/understanding.md` (also packed
  into llms-full.txt — 50 docs).
- 36 new tests in `tests/test_understanding_surface.py` —
  surface/engine identity, offset contract, `by_type` views,
  restriction parameters, CLI zero-drift, exports/manifest counts,
  typed validation — **3,147 tests total**.

### Changed
- CLI `aranorm entities` / `aranorm topics` route through the one-call
  surfaces (behaviour identical — the CLI JSON payloads equal
  `entities(text).to_dict()` / `topics(text).to_dict()`).
- `docs/cli.md` version line refreshed (EN 1.35.0 → 1.36.0; AR
  1.34.0 → 1.36.0) and both languages note the new routing on the
  `entities` / `topics` sections.
- docs: `api.md` (EN/AR) gains the one-call understanding section with
  both TOCs renumbered 1–29; `docs/index.md` + `docs/ar/index.md` list
  the new guide and carry the 1.36.0 version line; README badge and
  test counts updated to 3,147, the one-call heading and the AI/agents
  facts list mention the understanding surface; `llms.txt`
  header/index/counts updated.

### Validation
- flake8, mypy, black (line 120), full pytest (3,147 passed), three
  streaming contracts, wheel+sdist build, twine check — all green
  before push.

## [1.35.0] — 2026-12-15

"هل هذا النص فيه تورية أو جناس أو سجع؟" — the wordplay question — is now
one call. **A new top-level function `wordplay(text)` in the new
`aranorm.wordplay` module exposes the classical wordplay detector
(`WordPlayAnalyzer`, shipped in 1.17.0) as a first-class one-call
surface**, so "does this text play with words?" no longer requires
reaching into `aranorm.analysis`. The `wordplay` CLI handler is routed
through the new surface — one implementation, three entry points, zero
drift.

### Added
- `wordplay(text)` — top-level one-call surface returning the frozen
  `WordplayResult`: `label` (`playful`/`moderate`/`literal`),
  `paronomasia_pairs` (jinās tām + nāqiṣ), `tamm_pairs`, `saj_lines`,
  `pun_words`, `wordplay_density` per 100 words, `word_count`, and
  `mentions` with exact `start`/`end` offsets into the original string;
  `to_dict()` / `to_json()` match the CLI JSON keys exactly. Non-`str`
  raises `InvalidTextError`; empty text is a valid `literal` verdict
  with density `0.0`. Deterministic: no models, no network, no
  randomness.
- `WordplayResult` / `WordplayMention` re-exported at the top level —
  the public API grows from 162 to **165 named exports**.
- Capability manifest `wordplay` section (`aranorm capabilities --json`):
  labels, kinds, density unit, offsets, deterministic flag.
- New bilingual guide with executed examples: `docs/wordplay.md` +
  `docs/ar/wordplay.md` (also packed into llms-full.txt — 49 docs).
- 15 new tests in `tests/test_wordplay_surface.py` — surface/engine
  identity, offset contract, CLI zero-drift, exports/manifest counts,
  typed validation — **3,111 tests total**.

### Changed
- CLI `aranorm wordplay` routes through the one-call surface (behaviour
  identical — the CLI JSON payload equals `wordplay(text).to_dict()`).
- docs: `api.md` (EN) gains the one-call wordplay section; the Arabic
  API reference (`docs/ar/api.md`) also gains the missing one-call
  assessment section from 1.34.0 (bilingual parity fix) plus wordplay,
  with both TOCs renumbered 1–28; `cli.md` (EN/AR) notes the new
  routing; `docs/index.md` + `docs/ar/index.md` list the new guide and
  carry the 1.35.0 version line; `llms.txt` header/index/counts updated.

### Validation
- flake8, mypy, black (line 120), full pytest (3,111 passed), three
  streaming contracts, wheel+sdist build, twine check — all green
  before push.


## [1.34.0] — 2026-12-15

"ما مدى سهولة قراءة هذا النص؟" and "ما المشاعر التي يعبر عنها؟" — the
two next-most-asked "understand this text" questions after sentiment and
keywords — are now one call each. **Two new top-level functions —
`readability(text, *, max_easy_sentence=10, max_easy_word=5)` and
`emotions(text)` in the new `aranorm.assessment` module — expose the
multi-metric readability composite (`ArabicReadabilityAnalyzer`) and the
Plutchik-style lexicon emotion classifier (`EmotionAnalyzer`) as
first-class one-call surfaces**, so "how readable is this?" and "what
emotions does it express?" no longer require reaching into
`aranorm.analysis`. And the release ships a real accuracy fix inside
the emotion engine itself: **prefix-aware lexicon matching** — real
Arabic prose glues the definite article, the conjunction and the
prepositions onto words (`النجاح`، `وفرحان`، `بالخوف`، `والقلق`), and
before 1.34.0 none of those matched their bare lexicon stems, so
ordinary sentences came back falsely "neutral".

### Added
- **`readability(text, *, max_easy_sentence=10, max_easy_word=5)`**
  (new `aranorm.assessment` module): returns the analyzer's
  `ReadabilityResult` — composite `score` in 0–100 (higher = easier),
  `readability_label` in `very_easy` / `easy` / `moderate` / `complex` /
  `very_complex` (`unknown` for empty input) and the full metric set
  (`avg_sentence_length`, `max_sentence_length`, `avg_word_length`,
  `type_token_ratio`, `hapax_ratio`, `complexity_marker_count`,
  `connector_count`, …) with the raw per-component breakdown in
  `detail` (`sentence_length_score`, `word_length_score`,
  `vocabulary_score`, `complexity_score`, `diacritic_score`), plus
  `to_dict()` / `to_json()`. Executed example: the simple sentence
  «الجو جميل اليوم. ذهبت إلى الحديقة. رأيت أطفالاً يلعبون.» scores
  `70.23` / `easy` (3.0 words per sentence), while the dense academic
  sentence about monetary policy scores `19.78` / `very_complex` (36-word
  sentence, 2 complexity markers). The two `max_easy_*` thresholds are
  tunable per audience (`>= 1`, out-of-range raises `ConfigurationError`).
- **`emotions(text)`** (same new module): returns the engine's
  `EmotionAnalysisResult` — `dominant_emotion` over the eight Plutchik
  buckets (`joy`, `sadness`, `anger`, `fear`, `surprise`, `disgust`,
  `trust`, `hope`) or `neutral`, per-bucket `counts` (`EmotionCounts`
  with a `total()` helper), the `matched_words` evidence chain
  (bucket → the actual surface forms that matched) and the derived
  `confidence` (dominant share of all matches), plus `to_dict()` /
  `to_json()` whose keys match the CLI `--json` output exactly.
  Executed example: «أشعر بالخوف من المستقبل والقلق يملأ قلبي» reports
  `fear` with confidence `1.0` and evidence
  `['بالخوف', 'والقلق']`; emotion-free text is valid and reports
  `neutral` with confidence `0.0` — not an error.
  `EmotionAnalysisResult`, `EmotionCounts` and `ReadabilityResult` are
  re-exported at the top level — 162 public exports.
- **CLI `aranorm readability` upgrades**: the handler now routes
  through the `readability()` surface (zero drift) and gains
  `--file/-f` and stdin support (the `emotions` command already had
  them and now routes through `emotions()` the same way). A missing
  `--file` path prints `Error: file not found: <path>` on stderr and
  exits `1`.
- **Capability manifest**: new `assessment` section advertising
  `functions`, `readability_method`, `readability_labels`,
  `readability_parameters`, `emotions_method`, `emotions_buckets` and
  `emotions_prefix_matching: true`
  — agents can discover the surface without reading these docs.
- **Bilingual guide** `docs/assessment.md` + `docs/ar/assessment.md`:
  why the surfaces exist, quick starts for both (executed on 1.34.0),
  the prefix-aware fix explained with a before/after table, how the
  readability composite works (all five components with real values),
  parameters and result records, the CLI (with `--file`/stdin), the
  error contract, recipes with the rest of the toolkit (normalize →
  score, editorial triage, audience fitting, summarize → re-check), an
  AI-agent section and an FAQ.

### Changed
- **`EmotionAnalyzer` matching is now prefix-aware (accuracy fix).**
  Both the lexicon and each input token are reduced to prefix-free
  candidate forms before lookup: the exact form first, then single
  clitic removals of `وال`، `بال`، `كال`، `فال`، `لل`، `ال`، `و`، `ب`،
  `ل`، `ك`، `ف` that leave a stem of at least three characters. Exact
  forms win over stripped ones (deterministic order); the candidate
  set is a strict superset of the pre-1.34.0 one, so every bare form
  that matched before still matches — locked by tests. Executed
  before/after: «أشعر بالخوف من المستقبل والقلق يملأ قلبي» reported
  `dominant_emotion="neutral", confidence=0.0` in 1.33.0 and reports
  `dominant_emotion="fear", confidence=1.0` in 1.34.0; the CLI smoke
  sentence «أشعر بالخوف والرعب من هذا الموقف المرعب المخيف» went from
  one matched form (`المرعب`) to four (`بالخوف`، `والرعب`، `المرعب`،
  `المخيف`).

### Docs
- `docs/assessment.md` + `docs/ar/assessment.md` (new, with executed
  examples); `docs/index.md` / `docs/ar/index.md` updated (cheat-sheet
  row, guide list, at-a-glance bullets); README one-call section, docs
  table, AI/agents section, stable facts (162 exports) updated;
  `docs/cli.md` / `docs/ar/cli.md`: the `readability` command
  documents `--file`/stdin, the stale `emotions` example refreshed to
  the real 1.34.0 output; `docs/api.md` gains the one-call assessment
  section; `docs/analysis.md` documents the prefix-aware fix inside
  `EmotionAnalyzer`; `llms.txt` header, guide index and export count
  updated; `llms-full.txt` regenerated (48 docs).

## [1.33.0] — 2026-12-14

The first question an AI assistant should ask about a raw Arabic
string is *which Arabic is this?* — and it is now one call.
**A new top-level function — `dialect(text, *, supported=None,
use_camel_tools=False)` in the new `aranorm.dialect_id` module —
exposes the weighted lexical-marker `DialectIdentifier` engine
(behind the `dialect` CLI command and the pipeline's `dialect_id`
stage since the dialect release) as a first-class one-call surface**,
so "أي عربية هذه؟" / "what dialect is this?" no longer requires
building a pipeline or importing from `aranorm.stages`. The engine
itself is unchanged and fully deterministic: ten CAMeL-schema labels
(`EGY`, `GLF`, `LEV`, `IRQ`, `NOR`, `TUN`, `YEM`, `SDN`, `MTN`,
`MSA`), boundary-aware word-level markers, soft confidence capped at
0.95, no models, no network, no randomness. The CLI `dialect` command
now routes through the new surface and gains `--supported` and
`--camel` flags — one implementation, no drift.

### Added
- **`dialect(text, *, supported=None, use_camel_tools=False)`**
  (new `aranorm.dialect_id` module): returns the engine's frozen
  `DialectIdentification` record — `dialect_label`,
  `confidence_score` in `[0.0, 0.95]`, `is_msa` — now also
  serializable via new `to_dict()` / `to_json()` methods whose keys
  match the CLI `--json` output exactly (`dialect`, `confidence`,
  `is_msa`). Input contract: empty or non-Arabic text is valid and
  yields `UNK` with confidence `0.0` (a machine-checkable "not
  enough signal" verdict, not an error); Arabic text with zero
  dialect markers yields the documented `MSA 0.40` fallback.
  Validation contract: non-`str` input raises `InvalidTextError`;
  non-`str`, empty or unknown labels in `supported` raise
  `ConfigurationError` listing the valid labels (fail fast instead
  of silently scanning an empty candidate set);
  `use_camel_tools=True` without the optional dependency raises
  `IntegrationUnavailableError`. `DialectIdentification` and
  `ALL_DIALECT_LABELS` (the frozenset of all ten labels) are
  re-exported at the top level — 157 public exports.
- **CLI `aranorm dialect` upgrades**: the handler now routes through
  the `dialect()` surface (zero drift), and the parser gains
  `--supported "EGY,GLF"` (comma-separated candidate restriction) and
  `--camel` (use the CAMeL Tools pretrained model; requires
  `pip install aranorm[camel]`). Both misuse paths exit non-zero with
  a clear stderr message.
- **Capability manifest**: new `dialect_id` section advertising
  `function`, `labels`, `method`, `confidence_cap`,
  `msa_fallback_confidence`, `unknown_input_label` and
  `optional_model` — agents can discover the surface without reading
  these docs.
- **Bilingual guide** `docs/dialect-identification.md` +
  `docs/ar/dialect-identification.md`: why the surface exists, quick
  start (executed on 1.33.0), the result record, the ten-label table,
  how confidence works (the transparent soft formula), candidate
  restriction, the CAMeL Tools upgrade path, the CLI, the error
  contract, recipes (route-by-variety, identify-then-normalize,
  pipeline codafication, JSON dataset tagging), an AI-agent section
  and an FAQ.

### Changed
- `DialectIdentification` (in `aranorm.stages.dialect_id`) gains
  `to_dict()` / `to_json()` — additive, backward compatible; the CLI
  JSON output now serializes the record itself so the two shapes
  cannot drift.

### Docs
- `docs/dialect-identification.md` + `docs/ar/dialect-identification.md`
  (new, with executed examples); `docs/index.md` /
  `docs/ar/index.md` updated (cheat-sheet row, guide list,
  at-a-glance bullets — the Arabic mirror also gains the 1.31.0 /
  1.32.0 bullets it was missing); README one-call section, docs
  table, AI/agents section, stable facts (157 exports) and CLI FAQ
  updated; `llms.txt` header updated; `llms-full.txt` regenerated
  (47 docs).

## [1.32.0] — 2026-12-14

The two most-asked "what does this text feel like / what is it about"
questions become one call each. **Two new top-level functions —
`sentiment(text)` and `keywords(text, *, top_n=10, min_freq=1,
min_word_length=3, reference_corpus=None)` in the new
`aranorm.insights` module — expose the lexicon sentiment engine
(`SentimentAnalyzer`) and the stop-word-filtered TF/TF-IDF keyword
extractor (`KeywordExtractor`) as first-class one-call surfaces**, so
"ما مشاعر هذا النص؟" / "what is the sentiment?" and
"استخرج الكلمات المفتاحية" / "extract keywords" no longer require
knowing that `analyze_sentiment()` / `analyze_keywords()` one-shots
exist inside the analysis toolkit. The engines themselves are
unchanged and fully deterministic: no models, no network, no
randomness. The CLI `sentiment` and `keywords` commands now route
through the same surfaces — one implementation, three entry points,
zero drift.

### Added
- **`sentiment(text)`** (new `aranorm.insights` module): returns the
  engine's `SentimentResult` — `score` in `[-1.0, 1.0]`, `label`
  (`positive`/`negative`/`neutral`), `confidence` and the full
  evidence chain (`positive_words`, `negative_words`,
  `intensifiers_found`, `negated_words`, per-sentence
  `sentence_scores`), plus `to_dict()` / `to_json()`. Lexicon-based:
  138 positive and 132 negative words covering MSA plus common
  Egyptian, Gulf and North-African vocabulary, 28 intensifiers and a
  3-token negation window that flips polarity (e.g.
  `sentiment("هذه ليست خدمة سيئة").negated_words == ["سيئة"]`).
  Validation contract: non-`str` input raises `InvalidTextError`;
  empty text is valid and yields a neutral result (score 0.0,
  confidence 0.0). `SentimentResult` is re-exported at the top level.
- **`keywords(text, *, top_n=10, min_freq=1, min_word_length=3,
  reference_corpus=None)`** (same module): returns the engine's
  `KeywordResult` — `keywords` (`(word, score)` pairs sorted by
  score), `top_keywords`, `keyword_count`, `content_word_count`,
  `stop_word_count` and `coverage_ratio`, plus `to_dict()` /
  `to_json()`. Stop-word filtering uses the shared `universal`
  Arabic registry; supplying `reference_corpus` switches scoring
  from plain TF to TF-IDF. Validation contract: non-`str` input
  (text or corpus entries) raises `InvalidTextError`;
  `top_n`/`min_freq`/`min_word_length` below 1 raise
  `ConfigurationError`; empty text is valid and yields an empty
  result. `KeywordResult` is re-exported at the top level.
- **Bilingual guide** `docs/insights.md` + `docs/ar/insights.md`:
  why the surfaces exist, quick starts for both functions (executed
  on 1.32.0), how scoring works, parameters and result records, the
  CLI, the error contract, recipes (review triage, summarize +
  keywords, diagnose-before-scoring, corpus TF-IDF profiles), an
  AI-agents section and an FAQ — every example executed against the
  real package.
- **Capability manifest `insights` section**:
  `{"functions": ["sentiment", "keywords"], "sentiment_method":
  "lexicon_with_negation_and_intensifiers", "sentiment_labels":
  ["positive", "negative", "neutral"], "keywords_method":
  "stopword_filtered_tf_or_tfidf", "keywords_parameters": [...]}` —
  agents can discover the surfaces through `aranorm.capabilities()`
  without reading any docs.

### Changed
- **CLI `aranorm sentiment` and `aranorm keywords`**: the handlers
  now route through the new one-call surfaces (same engines — no
  behavior change), so all three entry points per question share one
  implementation.
- Public exports grew from 150 to **154** (`sentiment`,
  `SentimentResult`, `keywords`, `KeywordResult`); docs, README and
  llms.txt updated accordingly.
- `docs/api.md` + `docs/ar/api.md`: new "One-call insights" section
  (EN/AR) with a symbol-index table, executed example and contracts;
  `docs/cli.md` + `docs/ar/cli.md`: `sentiment`/`keywords` sections
  note the routing; `docs/index.md` + `docs/ar/index.md`: guide rows
  and descriptions.
- `llms-full.txt` regenerated: now packs **46** English guides
  including the new insights guide; `llms.txt` updated (intro,
  API-reference line now says 154 exports, new guide entry).

## [1.31.0] — 2026-12-14

The most-asked question about a long Arabic document becomes one call.
**A new top-level `summarize(text, *, ratio=0.3, max_sentences=None,
min_sentences=1, position_weight=1.2)` function in the new
`aranorm.summarize` module exposes the extractive summarization engine
(`ArabicTextSummarizer`) as a first-class one-call surface**, so
"لخّص هذا المقال" / "summarize this article" no longer requires
knowing that an `analyze_summary()` one-shot or an `ArabicTextSummarizer`
class exists inside the analysis toolkit. The engine itself is
unchanged and fully deterministic: TF-IDF sentence scoring, a position
bias for lead sentences (mirroring journalistic Arabic prose
conventions) and Arabic stop-word filtering — no models, no network,
no randomness. The CLI `summarize` command now routes through the same
surface and gains a `--ratio F` flag that was previously missing
(overriding `--max-sentences`), so all three entry points —
`summarize()`, `analyze_summary()` and `aranorm summarize` — share one
implementation with zero drift.

### Added
- **`summarize(text, *, ratio=0.3, max_sentences=None,
  min_sentences=1, position_weight=1.2)`** (new `aranorm.summarize`
  module): returns the engine's `SummaryResult` — `summary_text`,
  `summary_sentences` (document order), `sentence_scores` (normalized,
  max exactly 1.0), `original_sentence_count`, `summary_sentence_count`,
  `compression_ratio` and `top_keywords`, plus `to_dict()` /
  `to_json()` / `from_dict()`. Validation contract: non-`str` input
  raises `InvalidTextError`; out-of-range parameters raise
  `ConfigurationError`. Empty text is valid and yields an empty
  result; a single-sentence document yields itself at ratio 1.0.
  `SummaryResult` is re-exported at the top level. Deterministic
  pure-Python selection, typically sub-millisecond.
- **Bilingual guide** `docs/summarization.md` + `docs/ar/summarization.md`:
  why the surface exists, quick start (executed on 1.31.0), how
  sentence selection works, all four parameters, the `SummaryResult`
  record, the CLI with `--ratio`, the error contract, recipes
  (diagnose → summarize, summarize + analyze_keywords, batch
  summarization, summarize + sentences), an AI-agents section and an
  FAQ — every example executed against the real package.
- **Capability manifest `summarization` section**: `{"function":
  "summarize", "method": "tfidf_extractive", "position_bias": true,
  "parameters": [...]}` — agents can discover the surface through
  `aranorm.capabilities()` without reading any docs.

### Changed
- **CLI `aranorm summarize`**: the handler now routes through the new
  one-call surface (same engine — no behavior change) and accepts a
  new `--ratio F` option (in `(0, 1]`) which overrides
  `--max-sentences`; invalid ratios exit 1 with a clear stderr
  message.
- Public exports grew from 148 to **150** (`summarize`,
  `SummaryResult`); docs, README and llms.txt updated accordingly.
- `docs/api.md` + `docs/ar/api.md`: new "One-call summarization"
  section (EN/AR) with a symbol-index table, executed example and
  contracts; `docs/cli.md` + `docs/ar/cli.md`: `summarize` section
  documents `--ratio`; `docs/index.md` + `docs/ar/index.md`: guide
  rows and descriptions.
- `llms-full.txt` regenerated: now packs **45** English guides
  including the new summarization guide; `llms.txt` updated (intro,
  API-reference line now says 150 exports, new guide entry).

## [1.30.0] — 2026-12-13

The universal first step becomes one call. **Two new public functions —
`tokenize(text, *kinds)` and `sentences(text, with_tokens=False)` in
the new `aranorm.tokenization` module plus the `aranorm sentences` CLI
command — return a disjoint, total, offset-addressable token stream in
ten kinds and sentence spans with offsets and optional attached
tokens**, so "split this Arabic text into words/sentences with
positions" no longer requires gluing `text.split()` with homemade
URL/hashtag/emoji regexes. Tokenization delegates the eight entity
kinds to `extract()` and then classifies every remaining
non-whitespace run (letter/mark/digit runs → `words`, adjacent
punctuation → one `punct` token), so the stream is total: every
character is claimed by at most one token and nothing non-whitespace
is lost. Sentence boundaries come from the exact regex the CLI
`tokenize --sentences` command uses — one pattern, zero drift.

### Added
- **`tokenize(text, *kinds)`** (new `aranorm.tokenization` module):
  returns a frozen `TokenizationResult` — `text` (unchanged) and
  `tokens` sorted by start, plus `count` / `__len__`, `is_empty`,
  `words` (surface texts of the `words` tokens), `plain` (surface
  texts of all tokens), `kinds_found`, `filter(kind)`, `by_kind()`,
  integer indexing (`result[0]`), kind-name sugar
  (`result["hashtags"]`), token iteration, `"kind" in result`
  membership and `to_dict()` / `to_json()`. Raises `InvalidTextError`
  for non-`str` input and `ConfigurationError` (listing the valid
  kinds) for an unknown kind; duplicates in `*kinds` are
  deduplicated; empty text is valid and yields an empty result;
  surviving tokens re-index from zero after filtering. Typical cost:
  sub-millisecond, pure deterministic scan.
- **`TOKEN_KINDS`** (exported at the top level): the stable ten-kind
  vocabulary — `('urls', 'emails', 'html', 'mentions', 'hashtags',
  'emojis', 'arabizi', 'numbers', 'words', 'punct')` — the eight
  extraction kinds first (sharing one vocabulary with `extract()` /
  `redact()`), then `words` and `punct` covering every remaining
  non-whitespace character.
- **`TextToken`** frozen record: `text` (exact surface),
  `kind`, `start`/`end` (offsets into the original text —
  `text[start:end] == text` always), `index` (position in the token
  stream) and `normalized` (lower-cased for `words`/`arabizi` — Latin
  case folding only — otherwise the unchanged surface), `to_dict()`.
- **`sentences(text, with_tokens=False)`** (same module): returns a
  frozen `SentenceResult` — `text` and sentence spans in document
  order, plus `count` / `__len__`, `is_empty`, `plain`,
  `to_dict()` / `to_json()`, iteration and integer indexing
  (kind-string indexing is deliberately a `TypeError`). Each
  `SentenceSpan` carries `text` (leading/trailing whitespace
  excluded, closing punctuation included), `start`/`end`
  (`text[start:end] == span.text` always), `index` and, when
  `with_tokens=True`, the `TextToken` objects fully contained in the
  span — with **absolute** offsets (one coordinate system everywhere)
  — and `token_count`.
- **CLI `aranorm sentences`** (the 57th sub-command): positional text
  or `--file/-f` or stdin, `--with-tokens/-t`, `--json`; human mode
  prints `[index] start-end: text` lines (plus a `tokens:` line per
  sentence with `-t`); JSON mode prints the full
  `SentenceResult.to_dict()` payload; file-not-found → stderr +
  exit 1.
- **Capability manifest**: new `tokenization` section
  (`{"kinds": [...], "functions": ["tokenize", "sentences"],
  "offset_addressable": true}`); the library summary now reports the
  tokenizer surface and 57 CLI commands.
- **Bilingual guide** `docs/tokenization.md` + `docs/ar/tokenization.md`:
  the ten kinds table, the coverage contract, kind filtering, record
  contracts, sentence segmentation with absolute offsets, CLI, errors,
  recipes with the rest of the toolkit, agent notes and FAQ — every
  example executed against the real package.
- API reference (EN+AR) tokenization section, CLI-reference
  `sentences` entries (EN+AR), index/README/llms.txt updates, and
  `llms-full.txt` regenerated (44 docs).

### Changed
- Public exports grew from 141 to **148** (`tokenize`, `sentences`,
  `TokenizationResult`, `SentenceResult`, `TextToken`, `SentenceSpan`,
  `TOKEN_KINDS`); CLI sub-commands from 56 to **57**; the test suite
  from 2,919 to **2,966** passing tests (47 new: 42 API contracts +
  8 CLI contracts − 3 merged drift-guards, plus drift-guard updates).
- `docs/api.md` / `docs/ar/api.md` symbol index and section numbering
  extended for the tokenization surface.

### Notes
- Disjoint + total by construction: tests assert that for mixed
  texts the tokens claim exactly the non-whitespace characters and
  never overlap — so downstream offset arithmetic is safe.
- `sentences()` and `tokenize --sentences` share one boundary regex
  (imported from `aranorm.utils.tokenizer`); surface tokenization is
  deliberately not clitic splitting — morphological analysis stays in
  `analyze_pronoun` / `MorphologicalProcessor`, and the legacy
  `word_tokenize(text, split_clitics=True)` helper remains.
- Empty text is valid (empty result); whitespace-only text yields
  zero tokens; non-`str` input raises `InvalidTextError` as
  everywhere else.

## [1.29.0] — 2026-12-13

Privacy joins the one-call lifecycle. **One new public surface —
`redact(text, *kinds, replacement=None, tokens=None)` in the new
`aranorm.redact` module plus the `aranorm redact` CLI command — masks
everything `extract()` detects (urls, emails, html, mentions,
hashtags, emojis, arabizi, numbers) with stable, AI-friendly tokens
like `[EMAIL]` and `[URL]`**, so text can be shipped to logs, training
corpora or LLM prompts without exposing raw values — while still
reading like a sentence and still telling downstream models "one
email, one URL". Detection is delegated to `extract()` itself: no
second pattern path exists, so redaction can never drift from what
the engine detects.

### Added
- **`redact(text, *kinds, replacement=None, tokens=None)`** (new
  `aranorm.redact` module): returns a frozen `RedactResult` — `text`
  (unchanged), `redacted` (masked text; everything outside entity
  spans byte-identical to the source), `tokens` (applied
  replacements in document order) — plus `count`, `is_empty`,
  `kinds_redacted`, `original_chars`, `filter(kind)`, `by_kind()`,
  integer indexing, kind-name sugar (`result["emails"]`), token
  iteration, `"emails" in result` membership, and `to_dict()` /
  `to_json()`.
- **Default token vocabulary `REDACT_TOKENS`** (exported at the top
  level): `urls→[URL]`, `emails→[EMAIL]`, `html→[HTML]`,
  `mentions→[MENTION]`, `hashtags→[HASHTAG]`, `emojis→[EMOJI]`,
  `arabizi→[ARABIZI]`, `numbers→[NUMBER]` — deterministic and
  published in the capability manifest
  (`capabilities().to_dict()["redaction"]["default_tokens"]`).
- **Override knobs**: `replacement="█"` masks every entity with one
  uniform string (no kind information in the output);
  `tokens={"emails": "[بريد]", "urls": "[رابط]"}` overrides per kind
  with fallback to defaults — Arabic tokens work. Passing both knobs,
  unknown kind names (as `*kinds` or `tokens` keys), non-`str`
  replacement/token values or a non-mapping `tokens` raise
  `ConfigurationError`.
- **`ExtractResult.redact(...)`** method: applies the exact same
  splice to already-detected entities with no re-detection, so
  `extract(text).redact()` and `redact(text)` can never disagree.
- **`RedactedToken`** frozen record: `kind`, `original` (the exact
  masked source text), `token`, `start`/`end` (offsets into the
  *source* text — `text[start:end] == original` always), `to_dict()`.
- **CLI `aranorm redact`** (the 56th sub-command): positional text or
  `--file/-f` or stdin, `--kinds/-k` (comma-separated), `--replacement/-r`,
  `--json`; human mode prints the count, the masked text and every
  token; file-not-found → stderr + exit 1.
- **Capability manifest**: new `redaction` section
  (`{"kinds": [...], "function": "redact", "default_tokens": {...}}`).
- **Bilingual guide** `docs/redact.md` + `docs/ar/redact.md`: token
  vocabulary, why kind tokens beat blanking, override knobs, record
  contracts, CLI, errors, the reversibility contract, agent notes,
  use cases and FAQ — every example executed against the real package.
- API reference (EN+AR) redaction section, CLI-reference redaction
  entries (EN+AR), index/README/llms.txt updates, and `llms-full.txt`
  regenerated (43 docs).

### Changed
- Public exports grew from 137 to **141** (`redact`, `RedactResult`,
  `RedactedToken`, `REDACT_TOKENS`); CLI sub-commands from 55 to
  **56**; the test suite from 2,882 to **2,919** passing tests
  (37 new: 25 API contracts + 12 CLI contracts, plus drift-guard
  updates).
- `docs/api.md` / `docs/ar/api.md` symbol index and section numbering
  extended for the redaction surface.

### Notes
- Masking is auditable and reversible: every token carries the exact
  source span, and splicing `original` back at each recorded `start`
  (document order) recovers the source byte-for-byte — locked by
  tests. Use `replacement` mode when even kind names must not survive.
- Empty text is valid (empty result); clean Arabic text returns
  `is_empty == True` with `redacted == text`; non-`str` input raises
  `InvalidTextError` as everywhere else.

## [1.28.0] — 2026-12-13

The opposite of cleaning is now one call too. **One new public
surface — `extract(text, *kinds)` in the new `aranorm.extract` module
plus the `aranorm extract` CLI command — pulls URLs, emails, HTML,
mentions, hashtags, emojis, Arabizi tokens and digit runs out of
Arabic text as structured, offset-addressable records**, using the
exact patterns the processors and `diagnose()` use, so what extraction
finds is by construction what the engine would remove. Extraction
completes the one-call lifecycle: diagnose (what is wrong?) → extract
(what is inside?) → normalize (do it) → explain (what happened?) →
compare (did meaning shift?).

### Added
- **`extract(text, *kinds)`** (new `aranorm.extract` module): returns
  a frozen `ExtractResult` — `text`, `entities` (sorted by `start`,
  ties by `end` then `kind`), plus `count`, `is_empty`, `kinds_found`,
  `filter(kind)`, `by_kind()`, integer indexing (`result[0]`),
  kind-name sugar (`result["emails"]`), entity iteration
  (`for e in result`, `len(result)`), kind membership
  (`"emails" in result`) and `to_dict()` / `to_json()`. Raises
  `InvalidTextError` for non-`str` input and `ConfigurationError`
  (listing the valid kinds) for an unknown kind; empty text is valid
  and yields an empty result. Typical cost: sub-millisecond, pure
  detection — no pipeline construction, fully deterministic.
- **8 entity kinds** (`EXTRACT_KINDS` = `urls`, `emails`, `html`,
  `mentions`, `hashtags`, `emojis`, `arabizi`, `numbers`), each a
  frozen `ExtractedEntity` with `kind`, `value` (hashtags include the
  leading `#`, mentions the `@`), `start` / `end`
  (`text[start:end] == value` always holds), `context` (deterministic
  ±10-character snippet) and `ascii_value` (Arabic-Indic/Persian
  digits folded to ASCII).
- **Disjoint-by-construction ownership rules.** Detection runs in
  four priority tiers — the five structural kinds claim their pattern
  spans, emojis claim emoji code points outside those spans, Arabizi
  claims Latin tokens inside Arabic text outside all claimed spans
  (a token keeps its own digits: `7abibi` is one Arabizi entity, not
  a number plus a word), and numbers claim standalone digit runs
  (ASCII, Arabic-Indic or Persian). Every character is claimed by at
  most one kind, so counts and offset math are always exact.
- **Zero drift from the engine.** Patterns are imported from
  `aranorm.utils.patterns` (`URL_PATTERN`, `EMAIL_PATTERN`,
  `HTML_PATTERN`, `MENTION_PATTERN`, `HASHTAG_PATTERN`,
  `ARABIZI_WORD_PATTERN`) and the emoji classifier from
  `EmojiProcessor` itself — the same objects the processors and
  `diagnose()` use.
- **CLI `aranorm extract`** — positional text / `--file` / `-f` /
  stdin, `--kinds` / `-k` comma-separated filter (unknown names are
  rejected with the API's `ConfigurationError` message), `--json`
  machine-readable output; file not found → stderr + exit 1.
- **Capability manifest**: a new `extraction` section (kinds +
  function) and the new `extract` CLI entry; the manifest's
  drift-prevention tests are updated (55 CLI commands).
- **Top-level exports**: `extract`, `ExtractResult`,
  `ExtractedEntity`, `EXTRACT_KINDS` (137 named public exports).
- **Bilingual guide**: [docs/extract.md](docs/extract.md) +
  [docs/ar/extract.md](docs/ar/extract.md) with execution-verified
  examples; API reference sections (EN + AR) for the extraction
  surface — and the previously missing diagnosis section of the API
  reference is restored in both languages; CLI reference sections
  (EN + AR); README quick-start block, feature bullets, AI/agent
  section and FAQ updated.

### Fixed
- `ExtractResult` iteration: `__getitem__` intercepted Python's
  fallback iteration protocol, so `for e in result` raised
  `ConfigurationError` ("unknown extraction kind: 0"). The result now
  defines `__iter__` / `__len__` explicitly and `__getitem__` accepts
  both entity indices and kind names deterministically.
- Three stale drift-prevention pins from the interrupted cycle
  (`test_cli_explain` 54 → 55 commands; `test_capabilities` human +
  JSON 54 → 55; `test_analysis_exports` export-count audit extended
  with the 1.28.0 quartet 132 → 136 named, 140 → 144 with submodules).

## [1.27.0] — 2026-12-12

The first question every user — and every AI assistant — asks before
processing Arabic text finally gets a one-call answer. **One new public
surface — `diagnose(text)` in the new `aranorm.diagnose` module —
inspects raw text, flags 20 kinds of issues as `Finding` records, and
returns a ready-to-paste `normalize(text, preset=..., **overrides)`
call that is *verified against the real engine on every call***,
completing the one-call lifecycle: diagnose (what should I do?) →
normalize (do it) → explain (what happened?) → compare (did meaning
shift?).

### Added
- **`diagnose(text)`** (new `aranorm.diagnose` module): returns a
  frozen `DiagnoseResult` — `findings`, `has_arabic`, `is_clean`,
  `recommended_preset`, `recommended_overrides`, `recommendation`
  (a paste-ready `normalize(...)` string), `recommendation_verified`,
  plus `to_dict()` / `to_json()`. Raises `InvalidTextError` for
  non-`str` input; empty strings are valid and diagnose to a single
  informational `empty` finding. Detection is pure (pattern/charset
  scans imported from the same `aranorm.utils.patterns` and
  `aranorm.utils.constants` the processors use — the diagnosis can
  never drift from what the engine fixes); the recommendation is then
  executed once against the real engine and escalated to
  `preset="deep"` when standard-level fixes alone would leave new
  artifacts (adjacent alef variants folding into letter runs), so
  `diagnose(normalize(text, **rec)).is_clean == recommendation_verified`
  holds for every text in the locked test battery.
- **20 finding kinds.** Fixable (17): `diacritics`, `tatweel`,
  `alef_variants`, `hamza_carriers`, `alef_maqsura`,
  `non_ascii_digits`, `presentation_forms`, `repeated_chars`,
  `repeated_punctuation`, `urls`, `emails`, `html`, `mentions`,
  `hashtags`, `emojis`, `arabizi`, `extra_whitespace`.
  Informational (3): `taa_marbuta` (kept by the standard preset — the
  finding names `normalize_taa_marbuta=True` for search-style
  folding), `latin_only`, `empty`. Each `Finding` is a frozen dataclass
  with `kind`, `fixable`, `count`, `example` (first occurrence with ±10
  chars of context, deterministic), `detail` (human sentence with any
  caveat) and `remedy` (the exact flag or preset).
- **Honest interaction rules.** Tatweel runs do not trigger
  `repeated_chars` (TatweelProcessor removes the whole run first);
  Latin tokens inside URLs/emails/mentions/hashtags/HTML are owned by
  those findings, not `arabizi`.
- **The documented Arabizi exception.** The transliteration map covers
  a→ا … 7→ح but not `o u g p c v q x z`; tokens with those letters keep
  them after `handle_arabizi=True`, so for such texts
  `recommendation_verified` is honestly `False` and the `arabizi`
  finding's `detail` warns *before* the call is made — and Latin digits
  2-9 map to Arabic letters, so digit-bearing text must be reviewed
  first.
- **`aranorm diagnose` CLI command** (54 total): positional text +
  `--file/-f` + `--json`, following the house conventions (file not
  found → stderr + exit 1; stdin fallback). Human output lists every
  finding with example/remedy and the recommendation line; JSON output
  is the full `DiagnoseResult.to_dict()`.
- **3 new top-level exports** (133 named public exports, 140 with
  sub-modules): `diagnose`, `DiagnoseResult`, `Finding`. The capability
  manifest picks the surface up automatically (public_exports 133,
  cli_commands 54).
- **62 new tests** (`tests/test_diagnose_surface.py`): real executed
  outputs locked in, the per-call verified-contract battery (16 texts
  spanning every fixable kind, empty/whitespace, Latin-only, the
  kitchen-sink social post), the deep-escalation case, the Arabizi
  partial-transliteration honesty case, serialization determinism and
  the full CLI matrix. Suite now 2,812 tests, all passing.
- **Bilingual guide**: `docs/diagnose.md` (English) and
  `docs/ar/diagnose.md` (Arabic, full mirror) — the contract, the 20
  kinds with remedy tables, the Arabizi exception, CLI walkthrough,
  agent router recipe and FAQ. llms.txt updated; llms-full.txt
  regenerated.

### Notes
- Python 3.9 compatibility preserved (no new stdlib APIs; the module
  uses `re`, `json`, `unicodedata` and `dataclasses` only).
- Performance: detection ≈ sub-millisecond; one verification pipeline
  run ≈ 0.5 ms (measured mean 0.539 ms per diagnose call, 50 runs).
- Historical provenance phrases in docs ("since 1.26.0", "executed
  against (1.26.0)") intentionally unchanged.

## [1.26.0] — 2026-12-12

The second most common operation gets its most obvious API. **One new
public surface — `similarity(a, b)`, `compare_texts(a, b)`,
`most_similar(query, candidates)` and `deduplicate(texts)` in the new
`aranorm.similarity` module — reduces "how similar are these two Arabic
texts?" (and "clean the duplicates out of this corpus") to single calls
any developer (and any AI assistant) would guess first, delegating to the
exact same engine the `compare` / `similar` CLI commands use.**

### Added
- **`similarity(text_a, text_b)`** (new `aranorm.similarity` module):
  returns the composite `overall_similarity` score (0-1) —
  `content_cosine × 0.5 + content_jaccard × 0.3 + jaccard_similarity × 0.2`.
  Raises `InvalidTextError` for non-`str` input; empty strings are valid.
  Pure delegation: the parity contract
  `similarity(a, b) == TextComparator().compare(a, b).overall_similarity`
  holds unconditionally (locked by 30 random-pair tests with a fixed seed).
- **`compare_texts(text_a, text_b)`**: same contract, returns the complete
  `SimilarityResult` — Jaccard/cosine metrics, content-word metrics,
  stop-word overlap, shared and unique tokens, composite score and verdict
  band (`identical` / `very_similar` / `similar` / `somewhat_similar` /
  `different`).
- **`most_similar(query, candidates, *, top_n=None)`**: ranks candidates
  by similarity to the query, best first, as lightweight frozen
  `SimilarityMatch(text, similarity, verdict, result)` objects; ties keep
  candidate order. `top_n=0` returns `[]`; negative or non-integer
  `top_n` raises `ValueError`; a single string instead of an iterable
  raises `TypeError`.
- **`deduplicate(texts, *, threshold=0.85)`**: first-occurrence-wins
  corpus cleaning. Returns a frozen `DeduplicationResult(kept,
  kept_indices, duplicates, duplicate_count, threshold, input_count)`
  with one `DuplicateRecord(index, duplicate_of, similarity, verdict,
  text)` per dropped text. Exact string equality always counts as a
  duplicate (a repeated line is a repeated line, even stop-word-only
  lines the engine scores 0.5); near-duplicates are caught at
  `overall_similarity >= threshold`. `to_dict()` / `to_json()` included.
  Documented engine semantics, stated openly: two empty strings score
  0.5, not 1.0, because the content-cosine component is 0.0 when no
  content words exist — `similarity(text, text) == 1.0` for any
  content-bearing sentence.
- **7 new top-level exports** (130 named public exports, 137 with
  sub-modules): `similarity`, `compare_texts`, `most_similar`,
  `deduplicate`, `SimilarityMatch`, `DuplicateRecord`,
  `DeduplicationResult`.
- **52 new tests** (`tests/test_similarity_surface.py`): real executed
  outputs locked in, parity contracts, ranking/dedup semantics, full
  validation matrix. Suite now 2,765 tests, all passing.
- **Shared comparator (measured ≈ 72× faster one-calls).** The four
  functions share one lazily built module-level `TextComparator` —
  `compare` only reads engine state, so one instance serves every caller
  thread-safely. Measured on this machine: `similarity()` fell from
  ≈ 8.2 ms/pair (fresh comparator per call) to ≈ 0.11 ms/pair after the
  first call; `most_similar` over 50 candidates ≈ 5.5 ms;
  `deduplicate` is O(n²) in unique texts by design (≈ 1.9 s for 600
  texts / 300 unique), with an exact-equality fast path so
  duplicate-heavy corpora skip engine work.

### Documentation
- New bilingual guide `docs/similarity.md` + `docs/ar/similarity.md` —
  every example executed against the package before being written.
- `llms-full.txt` regenerated; `llms.txt` index extended; README,
  docs indexes and the AI-assistants guide updated with the new surface.

## [1.25.0] — 2026-12-11

The most common operation gets its most obvious API. **One new public
surface — `normalize(text, preset="standard", **overrides)` and
`normalize_detailed(text, preset="standard", **overrides)` — collapses
"normalize this Arabic text" to a single call that any developer (and any
AI assistant) would guess first, while delegating to the exact same
engine.**

### Added
- **`normalize()`** (new `aranorm.normalize` module): builds
  `ArabicNormalizationPipeline.from_preset(preset, **overrides)`, runs
  `process(text)` and returns `normalized_text`. `preset` ∈
  `light`/`standard`/`deep`/`social_media`; every `PipelineConfig` field
  is accepted as a keyword override and explicit arguments always win
  over preset defaults. Raises the pipeline's own exceptions —
  `InvalidTextError` (non-`str` input), `ValueError` (unknown preset),
  `TypeError` (unknown override) — and adds none of its own. Empty
  strings are valid and return `""`. Stateless and thread-safe by
  construction (each call builds its own pipeline; ≈ 1.1× the cost of a
  reused pipeline measured on 2,000 short texts).
- **`normalize_detailed()`**: same contract, returns the complete
  `NormalizationResult` — dialect label + confidence, applied steps,
  stop-words analysis, CODA/MSA targets. Parity and agreement contracts
  locked by tests: `normalize(text, preset=p, **kw) ==
  ArabicNormalizationPipeline.from_preset(p, **kw).process(text).normalized_text`
  and `normalize(text) == normalize_detailed(text).normalized_text`.
  New top-level exports: `normalize`, `normalize_detailed` (123 named
  public exports, 130 with sub-modules).
- **33 new tests** in `tests/test_normalize_convenience.py` covering
  presets, overrides, parity, detailed fields, error contracts and the
  doctest suite embedded in the function docstrings.

### Documentation
- New deep guide `docs/normalize.md` + full Arabic mirror
  `docs/ar/normalize.md` (11 sections: why, quick start, preset
  comparison with executed outputs, overrides, the detailed result,
  guarantees, performance, errors, the agent decision table, use cases,
  FAQ) — every example executed against the package, all outputs real.
- `docs/getting-started.md` + Arabic mirror: new "one-call shortcut"
  section before the pipeline walkthrough.
- `docs/api.md` + Arabic mirror: new "One-call normalization" section
  with executed output, symbol contracts and the parity statement
  (the Buckwalter section was also missing from the TOC — fixed).
- `docs/ai-assistants.md` + Arabic mirror: Pattern 1 rewritten around
  the one-call surface, new Pattern 10 (agent decision guidance),
  minimal viable integration reduced to two lines.
- `docs/cookbook.md` + Arabic mirror: recipe 1.2 is now the one-call
  hello world, dialect detection shown via `normalize_detailed`.
- `docs/faq.md` + Arabic mirror: new "How do I normalize text in one
  call without building a pipeline?" question.
- `docs/index.md` + Arabic mirror and README (+ README_AR): one-call
  guide added to the start-here table, guide list and stats blocks.
- **Truthfulness fixes captured during development**: `docs/stopwords.md`
  + Arabic mirror carried stale example comments — the real contract is
  `normalized_text` is NOT rewritten by the stop-words stage (the
  stripped text lives in `stop_words_removed`) and `stop_words_found`
  reports normalized word forms (`إلى` → `الي`); both now show real
  executed values with the contract spelled out.

### Notes
- `aranorm.cli` unchanged — the CLI already had `aranorm normalize`;
  the Python surface now matches it.
- Python 3.9 compatibility preserved (no 3.10+ APIs; pure delegation to
  existing pipeline machinery).

## [1.24.0] — 2026-12-11

AraNorm now speaks the ASCII dialect of Arabic NLP. **One new public surface —
`to_buckwalter()` / `from_buckwalter()` plus the `aranorm buckwalter` CLI
command — adds the standard Buckwalter transliteration scheme (Tim Buckwalter,
as used by the Quranic Arabic Corpus, LDC annotation corpora and classical
Arabic NLP tooling) as a bijective 47-character Arabic↔ASCII codec.**

### Added
- **`to_buckwalter()` / `from_buckwalter()`** (new `aranorm.transliteration`
  module): the standard 47-character mapping — 28 letters, 8 hamza/alef
  variants (`ء '`, `آ >`, `أ &`, `ؤ }`, `إ <`, `ئ {`, `ى Y`, `ة p`), alif
  wasla (`ٱ ]`), dagger alif (`ٰ ^`), tatweel (`ـ ~`) and the 8 harakat
  (`ّ N`, `ً F`, `ٌ K`, `ٍ i`, `َ a`, `ُ u`, `ِ I`, `ْ o`). Guarantees, all
  locked by tests: the two direction dicts are exact inverses; for
  fully-covered input `from_buckwalter(to_buckwalter(t))` returns the NFKC
  form of `t`; characters without a mapping (punctuation `،` `؟` `؛`, digits,
  Persian letters, Quranic ornaments) pass through unchanged in both
  directions; `to_buckwalter` applies NFKC first so presentation-form
  ligatures such as `ﻻ` (U+FEFB) decompose to `لا` before mapping.
  Punctuation is deliberately not mapped so mixed-script text and
  CSV/JSON keep their separators. The documented scheme ambiguity (Latin
  text containing scheme letters like `a`/`I`/`$` decodes to Arabic marks)
  is locked by tests as behaviour, not fixed away. New top-level exports:
  `to_buckwalter`, `from_buckwalter` (121 named public exports, 128 with
  sub-modules).
- **`aranorm buckwalter` CLI command**: positional text / `--file/-f` / stdin
  input, `--decode` for the reverse direction, and `--json` printing
  `{"direction", "input", "output"}`. Exit codes: `0` success, `1` unreadable
  file, `2` missing input text. 53 CLI commands total.
- **Capability manifest**: new `transliteration` section
  (`{"scheme": "buckwalter", "characters_mapped": 47, "functions": [...]}`)
  and the library summary now reads "…, transliterate; 53 CLI commands; …".

### Documentation
- New deep guide `docs/transliteration.md` + full Arabic mirror
  `docs/ar/transliteration.md` (9 sections: why, quick start, the complete
  mapping table, guarantees, documented limitations, CLI usage, the agent
  pattern, use cases, FAQ) — every example executed against the package,
  all outputs real.
- `docs/cli.md` + Arabic mirror: new `buckwalter` section under
  Normalization (usage, options, exit codes, executed output) and refreshed
  `capabilities` executed sample (121 public exports, 53 CLI commands).
- `docs/index.md` + Arabic mirror: Buckwalter guide added to the core
  feature list and the stats block (53 CLI commands, 2,665 passing tests,
  36 deep guides).
- `docs/api.md` + Arabic mirror and `docs/glossary.md` + Arabic mirror:
  Buckwalter surface and terminology entries.

## [1.23.0] — 2026-12-11

Normalization can now explain itself, processor by processor. **One new
public surface — `explain_normalization()` plus the `aranorm explain` CLI
command — turns any normalization run into a step-by-step audit trail with
exact before/after strings for every processor.**

### Added
- **`explain_normalization()`** (new `aranorm.explain` module): replays the
  real pipeline on real input one processor at a time and records, for every
  processor: its stage (`cleaner` / `normalizer`), its registered name,
  whether it changed the text (`changed` is exactly `before != after`), and
  the exact `before` / `after` strings plus a deterministic one-line
  `summary` (`"edited region: -7 chars, +3 chars (length 17 -> 13)"` —
  common prefix/suffix trimmed, no timestamps). Side stages are explained
  without polluting the main chain: a stop-words config produces a
  `stop_words_summary` dict and a `dialect_target` config produces
  `msa_text` / `coda_text` on the result, while `final_text` remains the
  normalizer's output — exactly what `pipeline.process(...)` reports.
  **Guarantee (tested for every preset): `result.final_text ==
  ArabicNormalizationPipeline.process(text).normalized_text`** — explanation
  and execution can never drift apart. Accepts `preset=`, a full
  `PipelineConfig`, or a pre-built `pipeline` (hooks and resource limits
  reused). Result types: `ExplainResult` (with `total_step_count`,
  `changed_step_count`, `changed_steps()`, `to_dict()`, `to_json()`,
  `from_dict()` round-trip) and `ExplainStep` (`to_dict()` / `from_dict()`).
  New top-level exports: `explain_normalization`, `ExplainResult`,
  `ExplainStep` (118 named public exports, 126 with sub-modules).
- **`aranorm explain` CLI command**: positional text / `--file/-f` / stdin
  input, `--preset` (`light` 12 steps, `standard` 15, `deep` 16,
  `social_media` 18 on the doc example), `--changed-only` to hide unchanged
  steps, and `--json` printing the full payload. Exit codes: `0` success,
  `1` unreadable file or runtime error, `2` missing input text. 52 CLI
  commands total.

### Documentation
- New deep guide `docs/explain.md` + full Arabic mirror `docs/ar/explain.md`
  (9 sections: why, quick start, result objects, preset step counts,
  custom pipelines, CLI usage, the agent verification pattern, the
  `steps_trace` comparison, FAQ) — every example executed against the
  package, all outputs real.
- `docs/cli.md` + Arabic mirror: new `explain` section under Pipeline
  management (usage, options, exit codes, executed output) and refreshed
  `info` / `version` / `capabilities` executed samples (119 public exports,
  52 CLI commands).
- `docs/api.md` + Arabic mirror: new "Explain surface" section with the
  field-by-field table and executed example; three new rows in the complete
  symbol index.
- `docs/ai-assistants.md` + Arabic mirror: a new agent verification pattern
  built on `explain --json`, and the self-discovery/stability rows updated.
- `docs/index.md` + `docs/ar/index.md`: explain card in "Where do I start",
  guide list grown to 41 (+ Arabic set), refreshed at-a-glance facts.
- README: feature-table row, an explain bullet in the AI/agents section, and
  refreshed stable facts (119 exports, 52 commands, 2,630 tests).
- `llms.txt`: explain guide line + refreshed counts; `llms-full.txt`
  regenerated.

### Tests
- New `tests/test_explain.py` (25 tests): final-text-equals-pipeline
  invariant across 8 text × preset combinations, `changed` consistency and
  chain contiguity, JSON/round-trip equality, step names matching the real
  processor lists, preset labels, custom config/pipeline reuse,
  `InvalidTextError` paths (non-string, null bytes), stop-words summary
  parity with `NormalizationResult`, dialect-target parity, deterministic
  summaries, stable `repr`.
- New `tests/test_cli_explain.py` (11 tests): help listing, 52-command
  registration, human trace, full JSON payload, `--changed-only` filtering,
  preset comparison, file input, missing-file exit code, stdin, missing-text
  exit code, no-traceback error paths.
- `tests/test_capabilities.py` and the surface test updated for the new
  counts (52 commands, 118 named exports).

## [1.22.0] — 2026-12-10

The library can now describe itself, and the portable pipeline lifecycle is
complete on the CLI. **Two additions, both aimed at the same audience: AI
agents and automation that should be able to use AraNorm without reading a
single page of documentation.**

### Added
- **Machine-readable capability manifest** (`aranorm.capabilities`): the new
  `capabilities()` function returns a frozen `CapabilitiesManifest` — a
  deterministic, JSON-serializable description of the *installed* library:
  version/license/URLs, 9 computed counts, all 51 CLI commands with curated
  one-line summaries, all 33 one-shot analyzers with docstring summaries,
  the 6 pipeline stages, the 4 presets, lemmatization/stemming backend
  availability, all 15 exception types, and pointers to `llms.txt`,
  `llms-full.txt` and the AI guide. No timestamps — two calls compare equal.
  Versioned through `MANIFEST_SCHEMA_VERSION == "1.0"`. New top-level exports:
  `capabilities`, `CapabilitiesManifest`, `MANIFEST_SCHEMA_VERSION` (113 →
  116 public exports). CLI: `aranorm capabilities [--json]`.
- **`aranorm spec run`**: run normalization directly from a `PipelineSpec`
  JSON file — the final step of the portable lifecycle
  `spec export → spec validate → spec run` (previously running a spec
  required Python). Text comes from a positional argument, `--text-file/-t`,
  or stdin; `--json` prints an envelope with the runtime generation, config
  fingerprint and the normalization result. Exit codes: `1` for an
  unreadable/invalid spec, `2` for missing input text. The `spec` command
  group help is updated accordingly.

### Documentation
- `docs/cli.md` + Arabic mirror: full `spec run` section (usage, options,
  exit codes, executed outputs incl. the JSON envelope) and a
  `capabilities` section in "Info & version" with the executed human output.
- `docs/api.md` + Arabic mirror: new "Capability manifest" section with the
  field-by-field table, executed example, and three new rows in the complete
  symbol index (ToC renumbered to 15 sections).
- `docs/ai-assistants.md` + Arabic mirror: **Pattern 7 — self-discovery via
  the capability manifest** with an executed example; quick answer, the
  machine-readable contract (new "Self-discovery" row) and the assistant
  task list updated.
- README: new feature-table row, a capability-manifest bullet in the
  AI/agents section, and refreshed stable facts (116 exports, 51 commands).
- `llms.txt`: updated counts (51 subcommands, 116 exports), a dedicated
  capability-manifest reference line, and the spec-run lifecycle note.
- Count refresh across the bilingual set: 2,591 passing tests,
  51-command CLI, 116 top-level exports.

### Tests
- New `tests/test_capabilities.py` (19 tests): schema version, JSON
  round-trip, determinism, counts-vs-reality assertions, drift prevention
  (the curated CLI/preset/stage lists must match the parser, the `Preset`
  enum and `aranorm.stages` exactly), top-level exports, and both CLI modes.
- `tests/test_cli_round9.py`: 8 new `spec run` contracts — argument,
  `--json` payload (generation, fingerprint, dialect), `--text-file`, stdin,
  missing spec (`1`), missing text (`2`), missing text file, and
  fingerprint inheritance from the spec's preset.
- CLI-count drift guards updated: 50 → 51 (`test_cli_wordplay.py`,
  `test_cli_similar_diff.py`); top-level surface guards updated:
  112 → 115 named exports, 120 → 123 union (`test_analysis_exports.py`).

## [1.21.0] — 2026-12-10

One import now covers the whole analysis surface: **all 33 one-shot
`analyze_*` functions are promoted from `aranorm.analysis` to the top-level
`aranorm` namespace**. `import aranorm` alone exposes normalization, the
analysis shortcuts, lemmatization, stemming, and every analyzer entry point —
the natural call an AI assistant or a new user writes first
(`aranorm.analyze_sentiment(...)`) now just works. The public top-level surface
grows from 80 to **113 exports**; import time is unchanged because
`aranorm.analysis` was already loaded eagerly.

### Added
- **33 top-level one-shot functions**: `analyze_anaphora`, `analyze_batch`,
  `analyze_coherence`, `analyze_complexity`, `analyze_contrast`,
  `analyze_corpus`, `analyze_dates`, `analyze_diff`, `analyze_emotions`,
  `analyze_entities`, `analyze_figurative`, `analyze_fillers`,
  `analyze_idioms`, `analyze_keywords`, `analyze_loanwords`,
  `analyze_numeric`, `analyze_profile`, `analyze_pronoun`, `analyze_quality`,
  `analyze_quotations`, `analyze_readability`, `analyze_rhythm`,
  `analyze_root_density`, `analyze_rquestions`, `analyze_sentiment`,
  `analyze_similarity`, `analyze_similarity_matrix`, `analyze_spelling`,
  `analyze_style`, `analyze_summary`, `analyze_topics`,
  `analyze_word_frequency`, `analyze_wordplay` — each is the exact same object
  `aranorm.analysis` exports; engine classes and result types remain there.
- Module docstring of `aranorm` now opens with a one-shot analysis quick start.

### Documentation
- `docs/api.md`: the complete symbol index lists all 33 functions; the
  "Analysis entry points" section rewritten around the top-level surface with
  an executed multi-analyzer example; export counts updated (113).
- `docs/one-shots.md` + Arabic mirror: new "Top-level access (since 1.21.0)"
  section with executed examples.
- `docs/ai-assistants.md` + Arabic mirror: new Pattern 6 (one-call analysis at
  the top level), updated quick answer, machine-readable contract and
  anti-patterns (2,564 tests).
- README: analysis quick start leads with `aranorm.analyze_*`, FAQ one-shot
  answer updated, stable-facts line updated, CITATION block bumped.

### Tests
- New `tests/test_top_level_oneshots.py` (39 tests): exact 33-name set equality
  on the top level, object identity with `aranorm.analysis`, `__all__`
  coverage, and a canonical executed call + result-type assertion for every
  one-shot function.

## [1.20.0] — 2026-12-10

The one-shot analysis surface is now complete: every analyzer engine in
`aranorm.analysis` has a module-level `analyze_*` convenience function, so a
single import line covers the whole toolkit. The surface grows from 19 to
**33 one-shot functions** (163 public names in `aranorm.analysis`), backed by
37 new tests and a dedicated bilingual cheat-sheet guide.

### Added
- **14 new one-shot `analyze_*` functions** (all exported from
  `aranorm.analysis`): `analyze_sentiment`, `analyze_entities`,
  `analyze_idioms`, `analyze_pronoun` (single-token clitic decomposition),
  `analyze_keywords`, `analyze_topics`, `analyze_readability`,
  `analyze_summary`, `analyze_word_frequency`, `analyze_profile` (22-axis
  profiler in the `analyze_*` convention; alias of `profile_text`),
  `analyze_corpus`, `analyze_similarity` (two texts),
  `analyze_similarity_matrix` (a collection), and `analyze_diff`
  (token-level diff). Every wrapper follows the existing one-shot pattern:
  construct the engine with defaults, delegate, return the engine's typed
  result dataclass.
- **`CorpusAnalysisResult` is now exported** from `aranorm.analysis` (it was
  previously reachable only via the deep module path).
- **New guide `docs/one-shots.md` + full Arabic mirror
  `docs/ar/one-shots.md`** — the complete cheat sheet for all 33 one-shot
  functions: quick-reference table (function → engine class → result type),
  a dedicated section for each of the 14 newcomers with executable examples,
  one executed example per legacy function, JSON-export notes and
  pipeline-integration notes. Every documented output was executed against
  the package.
- **37 new tests** (`tests/test_analysis_one_shots.py`): surface-completeness
  assertions (the `analyze_*` set is pinned so it cannot silently drift),
  per-function behavioural checks with real outputs, `__all__` importability,
  JSON round-trips and pipeline integration.

### Fixed
- **Documentation truthfulness audit of the analysis modules' docstring
  examples.** 16 stale doctest examples that no longer matched the real
  output were corrected (all verified by re-running `python -m doctest` over
  `src/aranorm/analysis/*.py` + `utils/cache.py`): `SentimentAnalyzer`
  (negation example now yields `neutral`, not the stale `negative`),
  `KeywordExtractor` (5th keyword), `TextComparator` (`overall_similarity`
  0.35 → 0.1), `CorpusAnalyzer` (`corpus_stop_word_ratio` 0.5 → 0.6667),
  `CorpusStopWordsBuilder` (undefined doctest variables),
  `ComplexityAnalyzer` (`max_word_length` 7 → 8 for «استفادوا»),
  `EmotionAnalyzer` (joy example now matches the lexicon),
  `NumericAnalyzer` (percentage/digit-mix example now matches the real
  spans), `QuotationAnalyzer` (removed non-existent `angle_count` field),
  `ReadabilityAnalyzer` (module + class examples now show real labels),
  `StyleAnalyzer` (formal example now yields `formal`),
  `TextAnalyzer` (`content_words` / `stop_words_ratio`), `Summarizer`
  (undefined `long_arabic_text` variable), `RhetoricalQuestionAnalyzer`
  (inversion count 2 → 1), `AnaphoraAnalyzer` (list-valued field),
  `NormalizationCache` (real import path for the pipeline and cache).

## [1.19.0] — 2026-12-09

Calendar-date surface: Hijri and Gregorian dates written in Arabic are now
first-class analysis targets, with two-way ISO conversion built on the
deterministic tabular (Kuwaiti) civil calendar. The CLI grows to 50
sub-commands.

### Added
- **`DateAnalyzer` / `analyze_dates()`** (`aranorm.analysis.date_analyzer`)
  — extracts every calendar date from Arabic text and structures it:
  `hijri` spans (day + Hijri month name + optional year with the `هـ` /
  `هجري` marker, covering all 12 month-name variants including ذي الحجة /
  ذوالحجة spellings and the optional definite article), `gregorian` spans
  (day + Arabic month name — MSA and Levantine/Iraqi naming families both
  covered, e.g. ديسمبر and كانون الأول), and `numeric` spans (digit
  triplets `2026-12-09` / `05/01/2027` / `٢٠٢٦/٠١/٠٥` in YMD or day-first
  order with an explicit note for every assumption). Every span carries
  character offsets (`text[start:end] == raw`), normalized parts, the
  canonical Arabic month name, both ISO forms (`gregorian_iso` +
  `hijri_iso`), and a `note` describing caveats. `DateResult` exposes
  `date_count`/`hijri_count`/`gregorian_count`/`numeric_count`/
  `calendars`/`years`/`iso_dates`/`word_count` with `to_dict()` /
  `to_json()`. Dependency-free and Python 3.9 compatible.
- **`hijri_to_gregorian()` / `gregorian_to_hijri()`** — public pure-Python
  converters over the tabular civil Islamic calendar (Kuwaiti algorithm).
  Exact round trips are asserted over test grids; published Umm al-Qura
  dates for 1447–1448 AH (1 Muharram, 1 Ramadan, 1 Shawwal, 10 Dhu
  al-Hijja 1447, 1 Ramadan 1448) fall within ±1 day. Supported windows:
  1300–1500 AH and 1900–2100 CE; outside either the converters return
  `None` instead of silently wrong answers.
- **`aranorm dates` CLI command** — positional text / `--file/-f` (full
  content) / stdin, `--json` for the full payload. Human mode prints the
  count per calendar kind, the distinct years, and one line per date with
  both ISO conversions and its note.
- **Bilingual dates guide** — `docs/dates.md` + `docs/ar/dates.md` (9
  sections: detection signal tables, result-object field tables,
  conversion algorithm & windows, CLI reference, edge cases, recipes,
  FAQ). All examples executed against the shipped package.

### Changed
- `aranorm.analysis` exports grow by four names: `DateAnalyzer`,
  `DateResult`, `DateSpan`, `analyze_dates` (now 114 names).
- The CLI dispatch block now registers 50 sub-commands (`dates` added in
  1.19.0); the drift-guard assertions in `tests/test_cli_wordplay.py` and
  `tests/test_cli_similar_diff.py` pin the new count.

### Tests
- `tests/test_date_analyzer.py` — 34 tests: JDN sanity anchors, exact
  Gregorian↔Hijri round-trip grids (1900–2050 / 1400–1450 AH), ±1-day
  Umm al-Qura anchors, Hijri day-30 roll-over, year-unspecified and
  invalid-day notes, version-number/IP false-positive guards, day-first +
  two-digit-year pivots, offsets/raw invariants, empty-input determinism,
  and the public export surface.
- `tests/test_cli_dates.py` — 9 tests: human output, JSON payload, file
  and stdin inputs, missing-file error path, help listing.

## [1.18.0] — 2026-12-08

Comparison surface completion: every analyzer in the comparison family
(`TextComparator`, `TextSimilarityMatrix`, `TextDiffReport`) is now reachable
from the terminal, and the CLI grows to 49 sub-commands.

### Added
- **`aranorm similar` CLI command** — pairwise similarity matrix over a
  collection of texts, built on `TextSimilarityMatrix`. Two or more
  positional texts, repeatable `--file`/`-f` flags (one text per line, can
  be combined) or stdin lines. `--top N` caps the ranked-pair list (default
  5), `--threshold X` filters pairs below a minimum score, `--score KEY`
  ranks by `jaccard_similarity` / `cosine_similarity` / `content_jaccard` /
  `content_cosine` instead of the composite metric, and `--matrix` prints
  the full symmetric score grid. Human output reports text/pair counts,
  every exact-duplicate pair (score = 1.0), the closest pair with its
  verdict band and the ranked pairs; JSON output adds a `texts` array to
  the analyzer payload (`text_count`, `pair_count`, `matrix`,
  `closest_pairs`, `duplicate_pairs`). Stop words are filtered before
  scoring, so partially overlapping texts score mid-band exactly like
  `compare`.
- **`aranorm diff` CLI command** — token-level diff between two texts, built
  on `TextDiffReport`. Two positional texts, `--files SOURCE_FILE
  TARGET_FILE` (full content of each) or two stdin lines (first line =
  source, rest = target). Human output prints identity, similarity ratio,
  source/target token counts, inserted/deleted/replaced/unchanged counters
  and every non-equal edit as `op: [before] → [after]`; JSON output returns
  the full report with ordered `diff` operations and both token sequences.
  The documented normalization-audit recipe
  (`aranorm diff "أهلاً بكم!" "$(echo 'أهلاً بكم!' | aranorm normalize --preset deep)"`)
  shows the tanwīn strip as a `replace` edit.
- **26 new CLI tests** (`tests/test_cli_similar_diff.py`) locking both
  handlers, JSON payloads, file/stdin inputs, error paths (`--file` not
  found, fewer than two texts, missing diff target), argparse rejection of
  unknown `--score` values, and a 49-command registry assertion so the
  surface cannot silently drift. Every documented example was executed
  against the installed CLI and shows real output.

### Fixed
- **`aranorm snapshot save --json` printed the output path, not JSON.** The
  handler assigned `snapshot.save(...)` — which returns the absolute file
  name — and printed it verbatim under `--json`, contradicting the
  documented "print the snapshot JSON" behaviour. It now prints the full
  snapshot JSON payload (`schema_version`, `aranorm_version`, `config`,
  `stage_order`, `metadata`).
- **`snapshot save` printed a misleading `Stages: 0` line.** Preset-based
  configs carry no explicit stage order (stages are implied by the preset),
  so the unconditional counter always showed zero. The line is now printed
  only when a snapshot actually records an explicit stage order.
- **Corrected the starter documentation set** (README_AR.md, docs/GUIDE.md,
  docs/GUIDE_AR.md, docs/API.md, docs/FAQ.md, docs/SETUP.md,
  docs/TROUBLESHOOTING.md, docs/ARCHITECTURE.md) from generic template text
  to accurate, project-specific content: docs/API.md claimed the project had
  no public API and no HTTP server (both false — 90 top-level exports, 47
  CLI commands, and `aranorm serve` with verified endpoints are documented
  now); SETUP/TROUBLESHOOTING referenced a non-existent `requirements.txt`,
  a Node.js toolchain and a `.env.example` (all removed — the real extras
  table and PEP 668/PATH/encoding diagnoses are in); GUIDE said "Python
  3.10 or newer" (floor is 3.9) and showed a wrong module path; every
  command and code block in the rewritten files was executed against
  1.17.0 and shows real output. Deep-guide maps in README and both
  docs/index.md files now point to the starter set explicitly. These
  documentation corrections ship inside the 1.18.0 artifacts, so they are
  recorded here rather than under Unreleased.

## [1.17.0] — 2026-12-01

CLI surface completion: the rhetorical analyzer family now has full terminal
coverage with the new `aranorm wordplay` sub-command.

### Added
- **`aranorm wordplay` CLI command** — jinās (paronomasia), saj' (rhymed
  prose) and pun detection from the terminal, the last rhetorical analyzer
  without CLI exposure. Accepts positional text, `--file`/`-f` and stdin,
  and `--json`. Human output prints the label (`playful` / `moderate` /
  `literal`), paronomasia and jinās tām pair counts, saj' line count, pun
  word count, wordplay density per 100 words and every detected pair. JSON
  output carries `mentions` (with `kind`, `pair`, character offsets),
  `paronomasia_pairs`, `tamm_pairs`, `saj_lines`, `pun_words`,
  `wordplay_density`, `label` and `word_count`. Every documented example was
  executed against the built binary and is locked by 13 new CLI tests
  (`tests/test_cli_wordplay.py`), including a 47-command registry assertion
  so the surface cannot silently drift again. The CLI is now 47 sub-commands;
  bash-completion lists, both CLI guides, the analysis guide, the FAQ,
  glossary, cookbook, AI-assistant guide, error-handling guide and README
  were updated to match in English and Arabic.

## [1.16.2] — 2026-12-01

Built-in stemmer correctness fix: fully-vocalized Arabic now stems exactly
like plain text.

### Fixed
- **The built-in stemmer produced garbage stems for diacritized input.**
  `stem("كِتَابِهِمْ")` returned `'ِتَابِهِمْ'` — a leading stray diacritic,
  every other diacritic kept, and the pronoun suffix `همْ` unstripped —
  because the affix tables are undiacritized while the input was not
  normalized first. `ArabicStemmer` now strips Arabic diacritics and tatweel
  from every token before stemming (`strip_diacritics=True` by default,
  opt-out preserved), so the invariant `stem(diacritized) == stem(plain)`
  holds: `كِتَابِهِمْ`, `الْمَدَارِسِ`, `مُحَمَّد`, `يَكْتُبُونَ`,
  `وَالْكِتَابِ` and a fully-vocalized sentence all yield the same stems as
  their plain forms. Every expected value was produced by executing the
  fixed stemmer and is locked by the new `TestBuiltinStemmerDiacritics`
  regression class (13 tests, including the tatweel and diacritics-only
  edge cases). This also fixes `aranorm.utils.stem` / `stem_sentence` and
  every internal consumer (`AraNormLightStemmer`, the fuzzy matcher).

### Changed
- `ArabicStemmer.__init__` gained the `strip_diacritics: bool = True`
  parameter; the existing `normalize_fn` hook is unchanged and now runs
  after diacritics stripping. The guide (English and Arabic) documents the
  new behaviour with executed examples.

## [1.16.1] — 2026-12-01

CI green-release maintenance: every GitHub Actions workflow now runs clean
end-to-end, from the quality matrix to an automated tag-driven PyPI publish.

### Fixed
- **CI matrix: the "Python 3.9" job failed on setup.** ubuntu-latest runners
  moved to Ubuntu 26.04, which ships no Python 3.9 builds; the quality
  workflow is pinned to `ubuntu-24.04` (where every matrix version from 3.9
  to 3.13 is available).
- **`test_absent_dependency_cleanup_does_not_pollute_module_registry` always
  failed when pandas was absent** — it asserted a pandas-present precondition
  in a test that only runs when pandas is absent. The final `assert original
  is not ...` is gone; the real registry-pollution contract
  (`sys.modules["pandas"] is None` after the failed import) remains.
- **The real-dist-info plugin tests crashed on Python 3.9** — they built
  `importlib.metadata.EntryPoints` directly, which only exists from 3.10;
  they now use a tiny version-independent stand-in with the same
  `select(group=...)` interface the registry itself calls.
- **`test_wheel_and_sdist_import_outside_source_tree` failed in the test
  matrix** because `python -m build` was unavailable there; it now skips
  cleanly via `pytest.importorskip("build")` and keeps running in the
  packaging and release-verify jobs that install `build`.
- **flake8**: `E501` in `tests/test_lemmatization.py` and `E127` in
  `tests/test_utils.py` (the entire tree is flake8-, black-, and mypy-clean
  again; 7 files normalized to the black style).
- **mypy (10 latent errors)**: missing `Any` import in
  `analysis/keyword_extractor.py` (also a flake8 `F821` — a real bug),
  untyped `_import_backend`/`_get_disambiguator` helpers and `Any`-returning
  backend calls in `lemmatization.py`/`stemming.py`, and `Dict[str, type]`
  registries that hid the `BaseLemmatizer`/`BaseStemmer` interfaces — now
  `Dict[str, Type[Base...]]`. `TashaphyneStemmer.stem` additionally returns
  `""` instead of `None` when Tashaphyne yields no stem.
- **Docs accuracy**: the developer guide claimed the version lives in three
  files (the installed-smoke test does not hard-code it) and both developer
  and security guides described OIDC trusted publishing; all now match the
  actual token-based pipeline, in English and Arabic.

### Changed
- **Release workflow publishes with the stored `PYPI_API_TOKEN` repository
  secret** (project-scoped API token, `user: __token__`, no attestations)
  instead of unverified trusted publishing, and `verify-artifacts` installs
  `build` so the smoke suite really runs there.
- **Actions bumped** across both workflows: `checkout@v7`, `setup-python@v7`,
  `upload-artifact@v7`, `download-artifact@v8`,
  `softprops/action-gh-release@v3` — absorbing the open Dependabot update.

## [1.16.0] — 2026-11-30

Lemmatization & stemming release: two new top-level modules, six optional
dictionary backends, two CLI commands, and a fully execution-verified
bilingual guide. Minor version bump: new public API surface.

### Added
- **`aranorm.lemmatization` — lemmatization with four backends.** New
  built-in `AraNormLemmatizer`: deterministic light lemmatizer with
  exception lexicons (function words, ~50 suppletive verb forms like
  `يقول → قال`, ~45 broken plurals like `مدارس → مدرسة`), guarded clitic
  stripping, iterative tense-prefix stripping with a frequent-word
  keep-list, and one-suffix inflection stripping. Zero dependencies,
  every rule locked by tests.
- **`aranorm.stemming` — stemming with five backends.** `AraNormLightStemmer`
  (wraps the existing ISRI/light10-style `ArabicStemmer`), plus adapters for
  **Tashaphyne** (stem + root + prefix + suffix in one call), **ARLSTem**
  and **ARLSTem2** (NLTK), and **Farasa**.
- **Dictionary-backed lemmatization adapters**: `SinaToolsLemmatizer`
  (alias `AlmaLemmatizer` — the Alma lemmatizer of the Qabas lexicon,
  Birzeit University, exposed through the SinaTools `morph_analyzer` API),
  `CamelToolsLemmatizer` (CAMeL Tools MLE disambiguator; sentence-level
  context-aware lemmas, lazy model construction, zero-analysis fallback),
  and `FarasaLemmatizer` (farasapy wrapper with `binary_path` passthrough).
  All adapters fail fast at construction with the exact
  `pip install aranorm[extra]` hint, and every dependency-missing error
  message was executed and verified.
- **Common result types**: `LemmaResult` (word, lemma, backend, pos, root)
  and `StemResult` (word, stem, backend, root, prefix, suffix), both
  frozen dataclasses with `to_dict()`/`to_json()`.
- **Registry & convenience API**: `get_lemmatizer` / `get_stemmer`
  (with aliases `"aranorm"`, `"sinatools"`, `"camel-tools"`),
  `available_lemmatizers()` / `available_stemmers()`, and one-call
  `lemmatize`, `lemmatize_words`, `stem_word`, `stem_words`, `stem_text`.
- **CLI**: `aranorm lemmatize` and `aranorm stem` with `--backend`,
  `--json`, `--detail` (stem) and `--list-backends` — 46 subcommands total.
- **Extras**: `lemmatization` (sinatools + camel-tools + farasapy),
  `stemming` (tashaphyne + nltk + farasapy), plus single-backend extras
  `sinatools`, `farasa`, `tashaphyne`, `arlstem`; `full` extended too.
- **Top-level exports grow from 67 to 90** (82 named exports + 8 public
  sub-modules; `aranorm.lemmatization` and `aranorm.stemming` are the two
  new public sub-modules).
- **`docs/lemmatization-stemming.md` + full Arabic mirror** — 16-section
  guide: stem vs lemma vs root, quick start, factories, detailed results,
  install matrix, per-backend chapters (Alma/Qabas, CAMeL Tools, Tashaphyne,
  ARLSTem/ARLSTem2, Farasa), the built-in algorithm and its honest limits,
  backend-selection table, CLI, performance, FAQ. Built-in and installed
  backend outputs executed against the release (Tashaphyne 0.3.6, NLTK);
  heavyweight-backend examples quoted verbatim from their official
  documentation and marked as such.
- `tests/test_lemmatization.py` + `tests/test_stemming.py` — 79 tests:
  verified built-in outputs, real installed-backend runs, monkeypatched
  adapter contracts, farasapy guard-error reproduction, registry and
  serialization contracts.

### Fixed
- **Real NLTK-corpus bug in the stop-words integration**:
  `NLTKStopWordsAdapter.merge_with_nltk` caught `OSError` for a missing
  corpus, but NLTK actually raises `LookupError` — with NLTK installed
  but the stopwords corpus absent, `register_with_nltk()` crashed instead
  of falling back to AraNorm's own words. Now catches both (executed:
  register_with_nltk returns the 2449 sorted AraNorm words without any
  corpus download).
- Two dependency-missing tests (`nltk`, `spaCy` stop-word adapters) relied
  on the packages being absent from the environment; they now simulate
  absence explicitly and stay hermetic in any environment (NLTK is now a
  legitimate optional dependency for the ARLSTem stemmers).
- **Pre-existing docstring bug**: `aranorm.utils.stemmer` claimed
  `stem_sentence("يكتبون الدروس بانتظام") == 'يكتب درس انتظام'`; the real
  output is `'يكتب دروس انتظام'` (الدروس → دروس, not درس). All three
  docstring claims corrected to the executed output.
- README: FAQ extras were mangled to `` `l]` `` in two places (should be
  `[ml]`); fixed. A plain-text **PyPI project page URL**
  (<https://pypi.org/project/aranorm/>) now sits under the badges — the
  badge links render as images and some visitors guessed the URL without
  the `/project/` path and hit a 404.

### Verified
- Full test suite: 2403 passed, 3 skipped, 0 failed (79 new tests).
- Every documented built-in output executed: `lemmatize("يكتبون") → "كتب"`,
  `lemmatize("المدارس") → "مدرسة"`, `lemmatize("يقول") → "قال"`,
  `stem_word("المدارس") → "مدارس"`,
  `stem_text("يكتبون الدروس بانتظام") → "يكتب دروس انتظام"`,
  Tashaphyne `stem("يكتبون") → "كتب"` with root/prefix/suffix, ARLSTem
  `stem("يكتبون") → "يكتب"`, and both CLI commands with `--json`,
  `--detail` and `--list-backends`.

## [1.15.7] — 2026-11-30

Analysis-toolkit consistency release: the entire analyzer family is now
importable from one namespace, every result serializes to JSON, and the API
reference documents the complete `aranorm.analysis` surface.

### Added
- **One import path for the whole analysis family** — the 46 previously
  deep-only names are now re-exported from `aranorm.analysis`:
  `AnaphoraAnalyzer`/`AnaphoraResult`/`AnaphoraMention`/`analyze_anaphora`,
  `ComplexityAnalyzer`/`ComplexityResult`/`analyze_complexity`,
  `ContrastAnalyzer`/`ContrastResult`/`ContrastPair`/`analyze_contrast`,
  `FigurateAnalyzer`/`FigurativeResult`/`FigureOccurrence`/`analyze_figurative`,
  `FillerAnalyzer`/`FillerResult`/`FillerSpan`/`RepetitionSpan`/`analyze_fillers`,
  `LoanwordAnalyzer`/`LoanwordResult`/`LoanwordSpan`/`analyze_loanwords`,
  `NumericAnalyzer`/`NumericResult`/`NumericSpan`/`analyze_numeric`,
  `QuotationAnalyzer`/`QuotationResult`/`QuotationSpan`/`analyze_quotations`,
  `RhetoricalQuestionAnalyzer`/`RhetoricalQuestionsResult`/`RhetoricalQuestion`/`analyze_rquestions`,
  `RhythmAnalyzer`/`RhythmResult`/`SajPair`/`analyze_rhythm`,
  `RootDensityAnalyzer`/`RootDensityResult`/`analyze_root_density`,
  `WordPlayAnalyzer`/`WordplayResult`/`WordplayMention`/`analyze_wordplay`,
  plus `QualityScoreAnalyzer`/`TextQualityScore`/`ComponentScore`/`analyze_quality`,
  `SpellingAnalyzer`/`SpellingReport`/`SpellingCorrection`/`analyze_spelling`,
  and `BatchAnalyzer`/`BatchAnalysisReport`/`QualityDistribution`/`analyze_batch`.
  `aranorm.analysis.__all__` grows from 37 to **110 verified names**; the
  top-level package surface is unchanged (67 public exports).
- **`to_dict()` + `to_json()` on every analysis result** — added `to_json()`
  to `FigurativeResult`, `NumericResult`, `RhythmResult`, `SentimentResult`,
  `ReadabilityResult`, `SimilarityResult`, `SummaryResult`; added both
  `to_dict()` and `to_json()` to `KeywordResult` and `TextAnalysisResult`
  (with JSON-safe set/tuple conversion). Verified by a JSON round-trip across
  all 32 top-level result types.
- `tests/test_analysis_exports.py` — 16 regression tests locking the
  110-name export surface and the result serialization contract.
- `docs/api.md` + `docs/ar/api.md` — new section "The `aranorm.analysis`
  namespace" listing all 110 names in ten verified groups (counts match
  `__all__` exactly, checked programmatically).
- README FAQ entry: how to analyze Arabic text (sentiment, quality,
  keywords, rhetoric) from the single `aranorm.analysis` import path.

### Fixed
- `docs/analysis.md` + `docs/ar/analysis.md`: `contrast_pairs_count` is a
  **property**, not a method — the documented `contrast_pairs_count()` call
  would have raised `TypeError`; corrected in both languages.
- All 22 deep-import examples across `docs/analysis.md`, `docs/ar/analysis.md`,
  `docs/cookbook.md`, `docs/ar/cookbook.md`, `docs/getting-started.md`,
  `docs/ar/getting-started.md` and `README.md` canonicalized to
  `from aranorm.analysis import ...` (the deep per-module path still works).
- Result-method claims corrected: `NumericResult`/`ReadabilityResult`/
  `SentimentResult`/`SimilarityResult`/`SummaryResult` now documented with
  the `to_json()` they actually expose.
- Section-10 examples re-executed against the package: inversion count,
  jinās tām pair (`العلم`/`والعمل`), contrast pair labels, sajʿ shared stem,
  ṭibāq counts, root density fields — all outputs confirmed real.

### Docs
- `llms.txt`: precise toolkit numbers (110-name namespace, 34 analyzer
  engines + 19 one-shot functions, `to_dict`/`to_json` contract); updated
  API-reference and analysis-toolkit descriptions.
- `llms-full.txt` regenerated (33 docs flattened) at the new version.

## [1.15.6] — 2026-11-30

Error-handling documentation release: a complete, execution-verified guide to
every exception AraNorm can raise, plus the error surfaces of the CLI and the
HTTP server.

### Added
- `docs/error-handling.md` + full Arabic mirror `docs/ar/error-handling.md`
  — a new guide covering the entire error story: the verified exception
  hierarchy with the stdlib base mixing, the `AraNormError` umbrella pattern,
  `InvalidTextError` (type/null-byte/length messages), the
  `ConfigurationError` family (PipelineSpec tampering detection, byte limits,
  stop-words invariants), an honest section on the *plain* `ValueError`
  validations AI tools commonly mislabel (presets, dialect targets, stop-word
  modes, builder kwargs, `ResourceLimits` constructor, frozen limits),
  `ProcessorNotFoundError` with the "Available:" list, the three batch
  policies (**the default is `fail_fast`**, not collect — documented with a
  real `BatchProcessingError` showing `failed_indices`/`errors`/`results`),
  three verified recovery patterns (`on_error` fallback, `process_batch_retry`
  report, skip-and-reconcile), cooperative cancellation, the streaming error
  family (lock conflict, three distinct `CheckpointError` messages,
  mid-run `StreamingSourceChangedError`), `IntegrationUnavailableError` with
  all six extras messages verified live, the model-backed
  `NormalizationError`/`DialectDetectionError` code paths, the reserved
  `DataLoadError`/`ProcessingTimeoutError` (exported, no internal raise site
  — documented honestly), CLI exit codes 0/1/2 with verbatim messages, the
  HTTP server's JSON error envelope (400/413/415/422/404) and health
  endpoints, a 20-row message→meaning→fix decision table, and nine
  anti-patterns for AI-generated code. Every output in the guide was executed
  against the release; the runtime-reload nuance (`reload_from_spec_file`
  returns a `ReloadResult` instead of raising) is documented with real values.
- `llms.txt`: the error-handling guide added to Core references;
  `llms-full.txt` regenerated with the new guide (32 docs flattened).
- Docs indexes (`docs/index.md`, `docs/ar/index.md`) list the new guide and
  gain an "exceptions & failure modes" row in the start-here tables
  (31 guides per language).
- README: an Error Handling row in the docs table, an error-handling bullet
  in the AI-assistants section, and a new FAQ entry on batch item failure
  handling (default `fail_fast` vs. collect/skip/on_error/retry).

### Changed
- Version strings updated to 1.15.6 across `pyproject.toml`,
  `CITATION.cff`, `__version__`, the README citation example, and the
  documentation.

## [1.15.5] — 2026-11-30

Utilities-documentation release: a full scenario guide for `aranorm.utils`,
plus two real chunker bug fixes found while verifying it.

### Added
- `docs/utils.md` + full Arabic mirror `docs/ar/utils.md` — a new guide
  covering the entire `aranorm.utils` toolbox: an import map (top-level
  vs. submodule-only names), tokenization (`word_tokenize` /
  `sent_tokenize` / `ArabicTokenizer` / `Token` / `Sentence`), stemming
  and root extraction with honest limits, language and script detection
  (`detect_language`, `LanguageDetector.detect_detailed`, the script
  predicates), one-line normalization helpers with precision notes, text
  statistics (`compute_stats` / `TextStats` 19 fields, `compare_stats`),
  chunking for LLMs and RAG (`chunk_text`, `TextChunker` / `TextChunk`,
  overlap semantics in sentence and word modes, a normalize-then-chunk
  recipe), n-grams, fuzzy matching (`levenshtein`, `fuzzy_match`,
  `fuzzy_search`, `FuzzyArabicMatcher`, `canonical_form` /
  `blended_similarity` / `jaccard_ngrams`), keyboard-layout repair
  (`ArabicKeyboardFixer`, reverse direction, per-word reports),
  `NormalizationCache`, `BatchExporter` / `StreamingBatchExporter` /
  `export_jsonl` (including which methods respect `fields`), progress
  callbacks, `validate_text`, dialect depth (`analyze_dialect`), and the
  shared `patterns` / `constants`. Every output in the guide was executed
  against the release.
- README: a Utilities Toolbox row in the docs table, a utilities bullet
  in the AI-assistants section, and a new FAQ entry on chunking Arabic
  text for embedding models.
- `llms.txt`: the utilities guide added to Core references;
  `llms-full.txt` regenerated with the new guide (31 docs flattened).
- Docs indexes (`docs/index.md`, `docs/ar/index.md`) list the new guide
  (30 guides per language).

### Fixed
- `utils/chunker.py`: `chunk_text(..., overlap_tokens>0)` could enter an
  infinite loop and grow memory without bound when the overlap tail plus
  the next sentence exceeded `max_tokens` (each retry re-yielded the same
  chunk). The chunker now drops the overlap context and hard-splits the
  long unit instead; no token is lost. Three regression tests added.
- `utils/chunker.py`: with `respect_sentences=False` and overlap,
  `TextChunk.char_start` could become `-1` when `str.find` failed from
  the moving offset. The position lookup now falls back to the previous
  chunk's start and always stays inside the text. Regression tests added.

### Changed
- Version strings updated to 1.15.5 across `pyproject.toml`,
  `CITATION.cff`, `__version__`, and the documentation.

## [1.15.4] — 2026-11-29

AI-visibility release: AraNorm's documentation is now directly ingestible
by AI assistants and coding agents.

### Added
- `llms.txt` (repo root) — a curated, llmstxt.org-style index of the whole
  library: identity card, verified quick start, and a task-oriented map of
  every guide, so LLM-based tools can discover and use AraNorm from one file.
- `llms-full.txt` (repo root) — the entire English documentation set
  (README + 30 guides, ~703 KB) flattened into a single file with a
  machine-oriented header, for one-context ingestion by AI tools.
  Generated by the new `scripts/build_llms_full.py` (`make llms`), which
  fails loudly if a doc goes missing; shipped in the sdist alongside
  `llms.txt`.
- `docs/ai-assistants.md` + full Arabic mirror `docs/ar/ai-assistants.md` —
  a new guide for AI assistants, coding agents, and RAG pipelines: why
  normalization raises LLM quality on Arabic, five integration patterns
  (normalize-before-analysis, normalization-as-a-tool with a copy-paste
  OpenAI/Anthropic-style tool schema, sidecar HTTP service, CLI in agent
  shell pipelines, batch/streaming preprocessing for fine-tuning), a
  preset-by-downstream-task decision table, an honest Arabizi expectations
  section, the machine-readable contract (package/import/entrypoints/
  stability/determinism), six anti-patterns, and a three-line minimal
  integration. All outputs shown were executed against the release.
- README: new "For AI assistants & agents" section (llms.txt / llms-full.txt
  entry points) and a bilingual FAQ answering the queries users actually
  ask AI tools ("best Python library for Arabic normalization", "convert
  Arabizi", "remove Arabic stop words", ...).
- 10 new PyPI keywords (`arabic-language`, `arabic-normalizer`,
  `codafication`, `arabic-stemming`, `language-detection`,
  `text-preprocessing`, `llm`, `llm-preprocessing`, `rag`, `ai-agents`).

### Fixed
- `docs/processors-reference.md` / Arabic mirror: the StopWordsStage
  activation condition referenced a non-existent `config.remove_stop_words`
  flag; it now shows the real API —
  `PipelineConfig(stop_words_config=StopWordsConfig(mode="remove"))`.

### Changed
- Version strings updated to 1.15.4 across `pyproject.toml`, `CITATION.cff`,
  `__version__`, and the documentation.
- Documentation indexes (`docs/index.md`, `docs/ar/index.md`) list the new
  guide (29 guides) and the AI-assistant entry row.

## [1.15.3] — 2026-11-29

Documentation-completeness release: the public API reference now covers
100 % of the package's public surface.

### Added
- `docs/api.md` rewritten as a truly complete API reference: a full symbol
  index of every public export (all 67 public names incl. the six public
  sub-modules), plus brand-new verified sections — analysis entry points
  (`analyze_batch`/`BatchAnalyzer`/`BatchAnalysisReport`/`QualityDistribution`,
  `analyze_quality`/`QualityScoreAnalyzer`/`TextQualityScore`/`ComponentScore`
  with the exact component weights, `analyze_spelling`/`SpellingAnalyzer`/
  `SpellingReport`/`SpellingCorrection`), `Processor` (ABC) with a custom-
  processor recipe, `ProcessorContext` with verified member semantics,
  `PluginDiscoveryFailure` with a strict `from_dict` round-trip, `ReloadResult`
  and `RuntimeHealth` field tables, and a Public-constants section pinning all
  six module-level constants (`CHECKPOINT_SCHEMA_VERSION`,
  `PIPELINE_SPEC_SCHEMA_VERSION`, `DEFAULT_CHECKPOINT_MAX_BYTES`,
  `DEFAULT_FINGERPRINT_CHUNK_BYTES`, `DEFAULT_MAX_SPEC_BYTES`,
  `DEFAULT_SESSION_LOCK_SUFFIX`) with their exact values. Every output shown
  was captured by running the released code. Full Arabic mirror at
  `docs/ar/api.md`.
- `docs/processors-reference.md` / `docs/ar/processors-reference.md`: a
  `StopWordsResult` result-object section (all eight fields, JSON-serialization
  note, its location inside `NormalizationResult.processing_metadata`).

### Changed
- Version strings across package metadata and documentation updated to
  1.15.3 (`pyproject.toml`, `CITATION.cff`, `__version__`, docs).
- Fixed stale streaming anchor in `docs/api.md` (`#streaming-1` → `#streaming`)
  and pointed the spelling cross-reference to the real `analysis.md` section.

## [1.15.2] — 2026-11-29

Documentation-expansion release.

### Added
- `docs/processors-reference.md` — a deep per-processor reference covering
  all 43 processor classes plus the two base classes: purpose, registered
  name, every constructor option, verified input/output examples (captured
  by running the code against this release), edge cases, and pipeline
  placement, with a decision table for choosing processors and ordering
  rules. Full Arabic mirror at `docs/ar/processors-reference.md`.
- `version` and `date-released` fields added to `CITATION.cff`.

### Changed
- Version strings across the documentation updated to 1.15.2; the
  installed-package smoke test now asserts the version dynamically instead
  of a hard-coded value.

## [1.15.1] — 2026-11-28

Documentation-expansion and bug-fix release.

### Added
- Ten new English guides — Dialects & Codafication, Arabizi, ML Models &
  Optional Backends, HTTP Server & REST API, Bundled Data Files, Cookbook
  (101 verified recipes), Developer Guide, Testing Guide, Security &
  Hardening, and a 159-term bilingual Glossary — bringing `docs/` to 28
  guides.
- Complete Arabic documentation: every guide now has a full Arabic mirror
  under `docs/ar/` (28 guides + index) with identical structure and code
  samples.
- Ten new runnable examples (`examples/11`–`20`) covering dialect
  identification and codafication, Arabizi, the analyzer toolbox, text
  comparison, exporters and reports, caching and performance, utilities,
  error handling and retries, the HTTP server, and the CLI.
- `StopWordsResult.to_dict()` — a JSON-serializable view of the detailed
  stop-words result (sets become sorted lists).

### Fixed
- JSON serialization with stop words enabled: `NormalizationResult.to_dict()`
  / `to_json()` — and therefore the HTTP server's `/v1/normalize`,
  `/v1/batch`, and `/v1/stream` — no longer raise
  `Object of type StopWordsResult is not JSON serializable` when the
  pipeline enables stop words (e.g. the `social_media` preset). The
  `StopWordsResult` embedded in `processing_metadata` now serializes as a
  plain JSON object.
- `PipelineConfig` now honours its documented contract — any field passed
  explicitly always wins over preset defaults. Previously preset-owned
  flags silently shadowed constructor arguments
  (`PipelineConfig(preset="social_media", clean_emojis=False)` kept
  `clean_emojis=True`). The same guarantee now holds for
  `from_preset(..., **overrides)`, `copy_with(...)`, `from_dict()`
  round-trips, and `dataclasses.replace(...)`.
- `PipelineConfig.copy_with(stop_words_config=...)` and
  `copy_with(resource_limits=...)` now accept instances directly
  (previously raised `TypeError`).
- `ArabicKeyboardFixer` docstring examples now match real output
  (`"a;v hgp]de"` → `"شكر الحديث"`), with new guidance for
  `preserve_numbers=False` on Arabic number-row repairs.
- Corrected the 1.15.0 changelog entry that announced a `wordplay` CLI
  command (the analyzer ships; the subcommand does not exist yet).

### Changed
- Documentation-wide refresh: version references point at 1.15.1 and
  CLI-command counts are normalized to the real 44.

## [1.15.0] — 2026-11-28

First public release on PyPI.

### Added
- `RhetoricalQuestionAnalyzer` / `analyze_rquestions`: Arabic interrogative
  detection covering inversion particles (أليس، ألم، ألا، أما، أليسوا),
  two-word inversion heads (ألم يكن), attached-hamza proclitics (أَ + verb),
  neutral-particle direct questions (هل + ؟), discourse-question markers
  (بأي، لماذا، كيف تظن، من ذا), and bare question sentences. Reports
  per-question spans with types, inversion/direct/marker counts, question
  density per 100 words, and an `interrogative-rich / moderate / plain`
  label (CLI: `rquestions`).
- `AnaphoraAnalyzer` / `analyze_anaphora`: cross-sentence cohesion engine
  tracking attached clitic pronouns (ـه، ـها، ـهم، نا...), independent
  pronouns (هو، هي، نحن...), demonstratives (هذا، تلك، أولئك), relative
  links (الذي، التي، الذين), and lexical re-mentions across sentence
  windows. Reports a variety-weighted cohesion score (0–1), reference
  density, mention spans, and a `tightly-cohesive / moderate / loose`
  label (CLI: `anaphora`).
- `WordPlayAnalyzer` / `analyze_wordplay`: Arabic wordplay detection built
  on consonant-skeleton phonetic similarity: jinās tām (exact skeleton
  match), jinās nāqiṣ (similarity ≥ 0.8), saj' via sentence-final rhyme
  runs, and pun words flanked by two distinct near-skeleton neighbours.
- `NumericAnalyzer` now classifies written ordinals (الأول، الثانية،
  العشرين...) as a new `ordinal` span category.
- `QualityScoreAnalyzer` gained an eighth component `rhetorical_depth`
  (weight 0.03) blending rhetorical-questioning intensity with
  cross-sentence cohesion.

### Changed
- `AnalysisProfiler` now ships **22 axes** (was 19) adding `rquestions`,
  `anaphora` and `wordplay`, plus cross-signal insights.
- Packaging modernized to PEP 621 / PEP 639: SPDX license expression,
  verified publisher metadata, and a clean sdist manifest.
- Repository restructured for the public PyPI launch: consolidated
  documentation under `docs/`, expanded examples, community health files,
  and automated release publishing via GitHub Actions (Trusted Publishing).

### Fixed
- `ConfigReloadWatcher` now detects same-tick config rewrites on filesystems
  with coarse mtime granularity by comparing `(mtime, size)` instead of mtime
  alone — previously a config edit landing in the same timestamp tick as the
  previous write could be missed by the hot-reload watcher.

## [1.14.0]

### Added
- `ContrastAnalyzer` / `analyze_contrast`: antithesis (ṭibāq) detection
  with a 158-pair Arabic antonym lexicon; reports contrast pairs with
  conjunctive-prefix and definite-article normalization, a 10-word window
  for cross-sentence pairing, pair density, and a
  `contrastive / moderate / neutral` label (CLI: `contrast`).
- `FillerAnalyzer` / `analyze_fillers`: Arabic filler-phrase detector
  covering discourse fillers (في الحقيقة، بصراحة، بكل صراحة، بلا شك...)
  and defective immediate word repetitions, with density thresholds and a
  `filler_heavy / moderate / clean` label (CLI: `fillers`).
- `ComplexityAnalyzer` / `analyze_complexity`: morphological complexity
  profile via word-length distribution and fused-clitic length ratio, with
  a `complex / moderate / simple` label (CLI: `complexity`).

## [1.13.0]

### Added
- `QuotationAnalyzer` / `analyze_quotations`: quotation-environment
  analysis detecting paired Arabic quotation marks («» / "" / '...') and
  reporting verbs of direct speech, with per-text quotation ratio,
  per-category counts, positional spans, and a
  `quoted / partially_quoted / plain` label (CLI: `quotation`).
- `LoanwordAnalyzer` / `analyze_loanwords`: lexical-stratigraphy engine
  flagging transliterated loanwords against a 50+ entry colloquial/digital
  dictionary and detecting raw Latin-script fragments, reporting counts,
  ratios, a foreign-word density score and a
  `pure_arabic / mixed / loanword_heavy` label (CLI: `loans`).
- `RootDensityAnalyzer` / `analyze_root_density`: trilateral-root
  derivation profile counting unique roots, hapax-root ratio, top-root
  frequency, and a weighted diversity index with a
  `root_rich / moderate / sparse` label (CLI: `roots`).
- `AnalysisProfiler` expanded from 12 to 16 axes with four new
  cross-signal insights: `citation_heavy`, `loanwords_flagged`,
  `root_rich`, `person_named`.

## [1.12.0]

### Added
- `RhythmAnalyzer` / `analyze_rhythm`: Arabic prosody and rhythmic-cadence
  analysis combining saj' (rhymed-prose) detection, parallel sentence
  balance, whole-word repetition density, and verse-like poetic line
  ratio, blended into a normalized rhythm index (CLI: `rhythm`).
- `FigurateAnalyzer` / `analyze_figurative`: rhetorical-figure detection
  covering tashbīh (simile), ṭibāq (antithesis), tarāduf (synonymy) and
  takrīr (refrain) with per-occurrence offsets and a weighted figure
  index (CLI: `figurate`).
- `NumericAnalyzer` / `analyze_numeric`: extraction and classification of
  Western digits, Arabic-Indic digits (٠–٩), written number words
  (including compounds such as خمسُمائة), percentages and currencies, with
  mixed-digit-system flag and numeric density metrics (CLI: `numbers`).
- `dialect_depth` (utils): regional dialect weighting across Gulf,
  Levantine, Egyptian and Maghrebi marker families with density
  thresholds, dominant-region selection and per-region score traces.
- `TextQualityScore` gained a `rhetorical_richness` component (10%
  weight) feeding the CLI `quality` command.

## [1.11.0]

### Added
- `StyleAnalyzer` / `analyze_style`: Arabic register detection (formal /
  semi-formal / mixed / digital / informal) using formal-marker,
  colloquial-marker, and digital-signal analysis (CLI: `style`).
- `EmotionAnalyzer` / `analyze_emotions`: Plutchik-style emotion detection
  across eight buckets (joy, sadness, anger, fear, surprise, disgust,
  trust, hope) with dominance confidence and matched-word traces
  (CLI: `emotions`).
- `AnalysisProfiler` / `profile_text`: composite one-pass text profiling
  with an automated insight rule engine (CLI: `textprofile`).
- Spelling-confidence weighting in `TextQualityScore`: correction
  suggestions now penalize the spelling component proportionally to their
  confidence.

## [1.10.0]

### Added
- `WordFrequencyProfiler`: deep vocabulary profiling (corrected TTR,
  root TTR, lexical density, Zipf exponent diagnostics, ranked frequency
  table with first-occurrence positions) (CLI: `freqprofile`).
- `CoherenceAnalyzer` / `analyze_coherence`: deterministic weighted blend
  of lexical repetition, connective usage, sentence balance and topic
  consistency (CLI: `coherence`).
- `SpellingCorrection` now carries `suggestions` with confidence built
  from a fuzzy dictionary match.
- `TopicClassifier` lexicon extended to 13 domains (history, environment,
  culture, community added).
- `CorpusAnalyzer` gained `overlap_analysis`: full-pair Jaccard overlap
  matrix plus per-document distinctiveness scores.

## [1.9.0] — 2026-08-19

Major analytical and operational release.

### Added — Analyzers
- `EntityAnalyzer`: rule-based named-entity recognition for Arabic
  covering persons (honorific-title and name clusters), locations (with
  في/إلى/من prefix hints), organizations, monetary amounts, dates, and
  phone numbers — all with precise character offsets (`EntitySpan`).
- `TopicClassifier`: lexicon-driven topic classification across domains
  with evidence scores, normalized confidence, per-topic coverage, and
  batch helpers.
- `PronounAnalyzer`: decomposition of Arabic words into clitic segments
  (prefix / stem / suffix) identifying attached pronouns and their
  grammatical roles.
- `IdiomAnalyzer`: detection of 17+ fixed Arabic expressions with
  canonical forms, categories, and character offsets; results feed the
  spelling engine.
- `PipelineSnapshot`: versioned JSON persistence of a `PipelineConfig`
  with `diff()`, `save`/`load`, and the `snapshot_pipeline()` helper.

### Added — Operational infrastructure
- Versioned `PipelineSpec` contract for deterministic JSON serialization
  of declarative `PipelineConfig`, validated reconstruction, bounded
  metadata, and canonical configuration fingerprints; exposed via
  `to_spec()` / `from_spec()` and the `aranorm spec export|validate` CLI.
- `PipelineRuntime`: thread-safe pipeline snapshots, atomic configuration
  reload, generation tracking, and sanitized health/describe contracts.
- Standard-library HTTP server (`aranorm serve`) with threaded JSON
  endpoints for liveness, readiness, normalization, batch processing, and
  operational description; optional `ConfigReloadWatcher` for hot config
  reloads.
- Resumable streaming: versioned `StreamCheckpoint`, `StreamingSession`,
  and `StreamingSessionReport` for bounded file-to-file JSONL processing
  with atomic progress publication, source/pipeline fingerprint
  validation, cooperative cancellation, optional advisory locking, and
  CLI `stream run|resume|status`.
- `fingerprint_file()` with chunked SHA-256 calculation and defensive
  checkpoint/source size limits.
- Typed `StreamingSessionConflictError` and `StreamingSourceChangedError`
  for distinguishable operational recovery paths.

### Fixed
- `ProcessorFactory` no longer silently replaces an explicitly injected
  empty `ProcessorRegistry`.

## [1.8.0] — 2026-08-16

### Added
- Typed `BatchRetryPolicy` with defensive bounds and a documented retry
  contract for synchronous and asynchronous batch processing.
- `ArabicNormalizationPipeline.process_batch_retry_async()` with
  ordering, cancellation, and recovery parity with the synchronous API.
- CLI controls for `--emit-steps-trace`, `--retry`, `--max-retries`, and
  `--batch-size`, including machine-readable batch exports.

### Changed
- Batch exporters emit `steps_trace` as structured JSON.
- Retry failures preserve successful partial results through
  `BatchProcessingError.results`.

## [1.7.0] — 2026-08-16

### Added
- Opt-in operational tracing: `PipelineConfig(emit_steps_trace=True)`
  records ordered `(processor, action)` pairs in
  `NormalizationResult.steps_trace`.
- `ArabicNormalizationPipeline.process_batch_retry()` with a bounded
  single-threaded retry pass and a typed `BatchRetryReport` contract.
- `BatchProcessingError` now carries the successful `results` collected
  before failure, enabling downstream recovery without re-processing.
- Property-based (Hypothesis) test suite asserting invariants across
  idempotence, Arabic-character preservation, Latin pass-through, dialect
  robustness, and empty inputs.

## [1.6.0] — 2026-08-16

### Added
- Versioned JSON serialization and validation for
  `ProcessingMetricsSnapshot`, plugin discovery reports, and operational
  pipeline descriptions.
- Stable pipeline configuration fingerprints and `describe_operational()`
  introspection for automation, diagnostics, and cache-key inspection.
- Machine-readable CLI contracts for `version --json`, `describe`, and
  `plugins --json`.

### Changed
- `PipelineConfig` defensively copies `supported_dialects` during
  initialization so caller-owned lists cannot mutate an active
  configuration.

## [1.5.0] — 2026-08-16

### Added
- Cooperative, thread-safe `CancellationToken` with public
  `ProcessingCancelledError` for bounded sync, streaming, and async
  operations.
- Deterministic optional-dependency contract tests for pandas,
  HuggingFace Datasets, spaCy, and NLTK integrations.
- Expanded processor contracts for phrase and morphological stop-word
  normalization.

### Changed
- `process_batch_async()` mirrors synchronous batch semantics for bounded
  submission, stable ordering, fallback handling, progress callbacks, and
  failure policies.

## [1.4.0] — 2026-08-16

### Added
- Domain stop-words (`DomainStopProcessor`) for legal, medical, news, and
  religious corpora.
- Phrase stop-words (`PhraseStopProcessor`) for multi-word expressions.
- Context-aware stop-word removal preserving negation and emphasis.
- `AnalysisProfiler` v1 and batch analysis reports.

## [1.3.0] — 2026-08-16

### Added
- Dialect-aware stop-word lists for seven dialects (EGY, GLF, LEV, IRQ,
  NOR, TUN, YEM) with a high-performance Trie-backed registry.
- `StopWordsConfig` with modes (`remove` / `extract` / `highlight` /
  `count`) and scopes (`universal` / `msa_only` / `dialect_aware` /
  `custom`).
- Platform normalizers for Twitter/X, WhatsApp, and generic chat text.

## [1.2.0] — 2025-07-29

### Added
- `MorphologicalStopProcessor` with clitic and verb-form expansion.
- `PipelinesHooks` for before/after/error instrumentation.
- `ResourceLimits` defensive runtime limits (text length, batch size,
  workers, null-byte rejection).
- Batch processing policies (`fail_fast` / `collect` / `skip`) with
  `BatchProcessingError` aggregation.
- Progress callbacks and a streaming `process_iter()` generator with
  bounded memory.
- `NormalizationCache` — thread-safe LRU with single-flight deduplication.

## [1.1.0] — 2025-04-15

### Added
- `ArabicTextSummarizer` — TF-IDF extractive summarization.
- `SentimentAnalyzer` — lexicon-based sentiment scoring with intensity.
- `KeywordExtractor` — keyword extraction with n-gram support.
- `ArabicReadabilityAnalyzer` — readability score (0–100).
- `TextAnalyzer` — comprehensive text statistics and complexity metrics.
- `ArabicStemmer` — conservative light-stemmer (ISRI-inspired).
- `RootExtractor` — trilateral root extraction via morphological patterns.
- `LanguageDetector` — Arabic / Latin / Arabizi / mixed script detection.
- `ArabicTokenizer` — sentence and word tokenization with token metadata.

### Changed
- Pipeline split into `ContentCleaner` + `OrthographicNormalizer` +
  `DialectIdentifier` stages.
- `ProcessorRegistry` and `ProcessorFactory` made public API.

## [1.0.0] — 2025-01-10

### Added
- Initial production release.
- `ArabicNormalizationPipeline` with four presets (`light`, `standard`,
  `deep`, `social_media`).
- Core orthographic processors: alef, hamza, diacritics, tatweel,
  Unicode, digits, ligatures normalization.
- Content-cleaning processors: URLs, emails, mentions, hashtags, HTML,
  emojis, non-Arabic filtering.
- `ArabiziProcessor` — Arabizi-to-Arabic transliteration.
- `DialectIdentifier` — heuristic dialect detection for 8 dialects.
- `DialectNormalizer` — rule-based CODA and MSA normalization.
- MIT License.

[Unreleased]: https://github.com/Alqudimi/AraNorm/compare/v1.15.2...HEAD
[1.15.2]: https://github.com/Alqudimi/AraNorm/compare/v1.15.1...v1.15.2
[1.15.1]: https://github.com/Alqudimi/AraNorm/compare/v1.15.0...v1.15.1
[1.15.0]: https://github.com/Alqudimi/AraNorm/compare/v1.14.0...v1.15.0
[1.14.0]: https://github.com/Alqudimi/AraNorm/compare/v1.13.0...v1.14.0
[1.13.0]: https://github.com/Alqudimi/AraNorm/compare/v1.12.0...v1.13.0
[1.12.0]: https://github.com/Alqudimi/AraNorm/compare/v1.11.0...v1.12.0
[1.11.0]: https://github.com/Alqudimi/AraNorm/compare/v1.10.0...v1.11.0
[1.10.0]: https://github.com/Alqudimi/AraNorm/compare/v1.9.0...v1.10.0
[1.9.0]: https://github.com/Alqudimi/AraNorm/compare/v1.8.0...v1.9.0
[1.8.0]: https://github.com/Alqudimi/AraNorm/compare/v1.7.0...v1.8.0
[1.7.0]: https://github.com/Alqudimi/AraNorm/compare/v1.6.0...v1.7.0
[1.6.0]: https://github.com/Alqudimi/AraNorm/compare/v1.5.0...v1.6.0
[1.5.0]: https://github.com/Alqudimi/AraNorm/compare/v1.4.0...v1.5.0
[1.4.0]: https://github.com/Alqudimi/AraNorm/compare/v1.3.0...v1.4.0
[1.3.0]: https://github.com/Alqudimi/AraNorm/compare/v1.2.0...v1.3.0
[1.2.0]: https://github.com/Alqudimi/AraNorm/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/Alqudimi/AraNorm/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/Alqudimi/AraNorm/releases/tag/v1.0.0
