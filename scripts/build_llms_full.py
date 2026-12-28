#!/usr/bin/env python3
"""Build llms-full.txt — the flattened, single-file version of AraNorm's docs.

Everything an AI assistant needs to learn and use AraNorm, in one ingestible
file: a machine-oriented header (identity, install, verified quick start),
the README, and every English guide concatenated in a reading order that
goes from "first minutes" to "expert".

Run from the repository root (or via ``make llms``):

    python scripts/build_llms_full.py

The file is regenerated wholesale on every release; never edit
``llms-full.txt`` by hand — edit the sources and rebuild.
"""

from __future__ import annotations

import datetime as _dt
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Reading order: identity → onboarding → core references → scenarios →
# operations → developer material → meta. (docs/ar/* is intentionally NOT
# flattened: one language keeps the file focused; the index points to it.)
SECTIONS: list[tuple[str, str]] = [
    ("getting-started", "Getting started"),
    ("configuration", "Configuration"),
    ("normalize", "One-call normalization (normalize() / normalize_detailed(), since 1.25.0)"),
    ("similarity", "One-call comparison (similarity() / compare_texts() / most_similar() / deduplicate(), since 1.26.0)"),
    ("diagnose", "One-call diagnosis (diagnose(), 20 finding kinds + verified recommendation, since 1.27.0)"),
    ("extract", "One-call extraction (extract(), 8 entity kinds as disjoint offset records, since 1.28.0)"),
    ("redact", "One-call redaction (redact(), AI-friendly entity masking with tokens like [EMAIL], since 1.29.0)"),
    ("tokenization", "One-call tokenization & segmentation (tokenize() / sentences(), 10 kinds disjoint & total with absolute offsets, since 1.30.0)"),
    ("summarization", "One-call summarization (summarize(), extractive TF-IDF with position bias, deterministic, since 1.31.0)"),
    ("insights", "One-call insights (sentiment() lexicon sentiment + keywords() TF/TF-IDF, deterministic, since 1.32.0)"),
    ("dialect-identification", "One-call dialect identification (dialect(), ten CAMeL-schema labels with deterministic weighted markers, since 1.33.0)"),
    ("assessment", "One-call assessment (readability() 0-100 composite + emotions() 8 Plutchik buckets with prefix-aware matching, since 1.34.0)"),
    ("wordplay", "One-call wordplay (wordplay() — jinās pairs, saj' runs, puns, density per 100 words, exact offsets, since 1.35.0)"),
    ("understanding", "One-call understanding (entities() — six Arabic entity classes with exact offsets and per-class counters; topics() — 13 deterministic lexicon labels with evidence chains, since 1.36.0)"),
    ("style", "One-call style (style() — Arabic register scoring over three weighted signal families: formal MSA markers, dialectal colloquial markers, digital/chat signals; five labels formal/semi_formal/informal/mixed/digital with a single index in [-1, 1] and full evidence words, since 1.37.0)"),
    ("rhetoric", "One-call rhetoric (figurate() — rhetorical-figure detection over tashbih/tibaq/taraduf/takrir with exact offsets and per-figure counters; rhythm() — cadence scoring with saj pairs, parallel balance, repetition density and poetic line ratio; labels rich/moderate/plain and rhythmic/semi_rhythmic/flat, since 1.38.0)"),
    ("lexis", "One-call lexis (loans() / roots() / fillers() / complexity() — the four vocabulary-texture questions: foreign load, root-derivation richness, filler noise with source-true offsets, morphological depth, since 1.39.0)"),
    ("discourse", "One-call discourse (anaphora() / coherence() / rquestions() / quotation() — reference chains, the four-axis coherence verdict, rhetorical questions and quotation environments with exact offsets, since 1.40.0)"),
    ("signals", "One-call signals (dates() / numbers() / pronouns() / spelling() — calendar dates with deterministic Hijri↔Gregorian ISO conversion, seven numeric-expression classes, whole-text attached-pronoun mining with offset-addressable mentions and the rule-corrected spelling report, since 1.41.0)"),
    ("textmetrics", "One-call text metrics (profile() 22-axis composite profiling / quality() weighted 0-100 score with component breakdown / wordfreq() rank-ordered frequency table with TTR-CTTR-rootTTR-density-Zipf / idioms() offset-addressable fixed-expression spans, since 1.42.0)"),
    ("textanalysis", "One-call text analysis (textanalysis() full statistical anatomy via the composite TextAnalyzer engine — counts, stop/content split, frequency tables, sentence stats, complexity, dialect hint; contrast() offset-addressable تضاد antonym pairs over a 100+-pair lexicon; since 1.43.0)"),
    ("reporting", "One-call composite reporting (report(text, *, top_n=5, max_sentences=2) composes the nine established one-call surfaces into one frozen TextReport digest with the deterministic one-line overview, every field copied verbatim from the corresponding surface; since 1.44.0)"),
    ("chunking", "One-call chunking (chunk(text, max_tokens=512, overlap_tokens=0, respect_sentences=True) — sentence-aware LLM/RAG-ready pieces of long Arabic documents with exact source spans text[c.char_start:c.char_end] == c.text and optional sliding-window overlap; since 1.45.0)"),
    ("corpus", "One-call corpus toolkit (corpus() / overlap() / corpus_compare() / corpus_stopwords() / diff() / diff_from_normalization() / matrix() — corpus-wide stop-word/content statistics, pairwise Jaccard overlap with per-document distinctiveness (pairs guaranteed to match the matrix keys after the 1.46.0 pair-decoding fix), two-corpus comparison, domain stop-word mining, token-level diffs and full pairwise similarity matrices over the original analysis engines with zero drift; since 1.46.0)"),
    ("ngrams", "One-call n-grams & collocations (ngrams(text, n=2) recurring content phrases over the canonical key / collocations(text) adjacent pairs ranked by natural-log PMI with a min_count guard / concordance(text, keyword) text-order KWIC lines with verbatim text[offset:...] char offsets and diacritics-insensitive whole-word matching; since 1.47.0)"),
    ("batch", "One-call batch analysis (batch(texts) — one corpus verdict over the whole collection: size, composite quality with the four bands, script-level vs detector-level distributions, spelling totals with the most frequent corrections, vocabulary/diversity and actionable recommendations; since 1.48.0)"),
    ("dedupe", "One-call duplicate detection (dedupe(texts) — every exact & near-duplicate pair over canonical word shingles: identical canonical sequences score 1.0 exact so vocalization-only copies are honestly exact, loss-free length pruning identical to brute force, union-find clusters naming a keep-representative per duplicate family, redundancy aggregates and fixed-order cleanup recommendations; deterministic best-first pair order, byte-identical JSON per corpus, distinct from the sequential deduplicate() cleaner; since 1.49.0)"),
    ("search", "One-call BM25 corpus search (search(texts, query) — which documents are relevant to a query, best first: the query and every document reduced to the same canonical key (diacritics/hamza/alef/taa-marbuta folded), stop-word query terms dropped by default and deduplicated, classic Okapi BM25 scoring with k1=1.5 term-frequency saturation and b=0.75 length normalization and the always-positive Lucene idf variant, hits best-first with ascending-index tie order truncated to top_n while matched_docs always reports the full count, every hit with sorted matched_terms, term_count and a snippet cut from the original text around its best-matching term; the retrieval half of RAG — chain dedupe() first, then search() on the survivors; byte-identical JSON per corpus and query, empty corpus a valid zero result; since 1.50.0)"),
    ("cluster", "One-call corpus clustering (cluster(texts) — which distinct groups does this collection fall into: every text reduced to its canonical content-word set with stop words dropped and the definite-article prefixes folded off the vocabulary view, every pair scored by exact Jaccard between the unordered word sets, links at/above threshold (default 0.2) grouped with union-find into a full partition where every text is assigned — singletons honestly reported with their own top terms or an empty label, each cluster with up to five characteristic terms and a ready-made label, links keeping the evidence best first; byte-identical JSON per corpus, empty corpus a valid zero report, distinct from order-sensitive dedupe() and query-side search(); since 1.51.0)"),
    ("corpus_topics", "One-call corpus topic classification (corpus_topics(texts) — what is every document about, what does the corpus lean towards, and which documents carry no topic evidence: per-document TopicDoc verdicts in input order over the exact default TopicClassifier engine with zero drift from analyze_topics(), the primary-topic distribution with first-occurrence key order, the dominant topic with first-occurrence tie resolution, the honest classified/unclassified split where a general primary with a zero score is without topic evidence, and deterministic recommendations; byte-identical JSON per corpus, empty corpus a valid zero report, distinct from the single-text topics() and the vocabulary-overlap cluster(); since 1.52.0)"),
    ("timeline", "One-call corpus temporal timeline (timeline(texts) — which period each document comes from, what Gregorian span the corpus covers, and which documents carry no date evidence: per-document TimelineDoc evidence in input order over the exact default DateAnalyzer engine with zero drift from analyze_dates(), chronological year_counts and month_counts counting date instances in ascending key order with Hijri dates voting their own calendar year while the Gregorian ISO feeds the months and the span, the earliest/latest Gregorian ISO span, the peak year with the earlier-year tie rule, and the honest dated/undated split; byte-identical JSON per corpus, empty corpus a valid zero report, distinct from the single-text dates() and the subject-axis corpus_topics(); since 1.53.0)"),
    ("corpus_sentiment", "One-call corpus sentiment (corpus_sentiment(texts) — how does every document feel, what tone does the corpus lean towards, and which documents carry no tone evidence: per-document SentimentDoc verdicts in input order (score, label, confidence and the full evidence chain) over the exact default SentimentAnalyzer engine with zero drift from analyze_sentiment(), the first-occurrence label_counts distribution, the dominant label with first-occurrence tie resolution, the mean_score over all documents, the most_positive/most_negative triage entry points with the earlier-index tie rule, and the honest toned/toneless split where zero polarity words means without tone evidence; byte-identical JSON per corpus, empty corpus a valid zero report, distinct from the single-text sentiment() and the emotion-bucket emotions(); since 1.54.0)"),
    ("corpus_emotions", "One-call corpus emotions (corpus_emotions(texts) — which emotion does every document carry, what emotion does the corpus lean towards, and which documents carry no emotion evidence: per-document EmotionDoc verdicts in input order (dominant emotion, confidence, per-bucket counts, the matched_words evidence chain and total_matches) over the exact default EmotionAnalyzer engine with zero drift from analyze_emotions(), the corpus-wide emotion_counts in canonical bucket order (joy/sadness/anger/fear/surprise/disgust/trust/hope), the first-occurrence verdict_counts distribution, the dominant emotion with first-occurrence tie resolution, the most_emotional triage entry point with the earlier-index tie rule, and the honest emotional/unevidenced split where zero emotion matches means without emotion evidence, with a negative-valence dominant routing to a corpus_sentiment() polarity cross-check; byte-identical JSON per corpus, empty corpus a valid zero report with the canonical all-zero bucket skeleton, distinct from the single-text emotions() and the polarity-view corpus_sentiment(); since 1.55.0)"),
    ("corpus_entities", "One-call corpus entities (corpus_entities(texts) — which entities does every document carry, which entity type does the corpus center on, and which documents carry no entity evidence: per-document EntityDoc verdicts in input order (typed spans with character offsets, the by_type grouping, entity_count, all six per-type counters and coverage_ratio) over the exact default EntityAnalyzer engine with zero drift from analyze_entities(), the corpus-wide type_counts in canonical type order (person/location/organization/money/date/phone), the top_entities ranked (surface, type) mention table count-descending with first-occurrence ties and per-entry document indices, the dominant type with canonical tie resolution, the most_entities triage entry point with the earlier-index tie rule, and the honest evidenced/unevidenced split where zero entities means without entity evidence, with a person-dominant corpus routing to a redact() PII-scrubbing check and a money-dominant corpus routing to a timeline() period cross-check; byte-identical JSON per corpus, empty corpus a valid zero report with the canonical all-zero type skeleton, distinct from the single-text entities() and the surface-kinds extract(); since 1.56.0)"),
    ("corpus_readability", "One-call corpus readability (corpus_readability(texts) — how hard is every document to read, which difficulty does the corpus lean towards, and which documents carry no readability evidence: per-document ReadabilityDoc verdicts in input order (the 0-100 FARS score where higher is easier, the difficulty label, all sentence/word/vocabulary/complexity metrics and the five detail sub-scores) over the exact default ArabicReadabilityAnalyzer engine with zero drift from analyze_readability(), the corpus-wide label_counts in canonical label order (very_easy/easy/moderate/complex/very_complex, always summing to evidenced), the mean_score over all documents with its score_std spread, the dominant label with canonical tie resolution, the easiest/hardest triage entry points with the earlier-index tie rule, and the honest evidenced/unevidenced split where an empty or wordless document means without readability evidence, with a complex-dominant corpus routing to a simplify-first summarize() pass and an easy-dominant corpus naming the watchpoint document; byte-identical JSON per corpus, empty corpus a valid zero report with the canonical all-zero label skeleton, distinct from the single-text analyze_readability() and the correctness-view quality(); since 1.57.0)"),
    ("corpus_dialects", "One-call corpus dialect identification (corpus_dialects(texts) — which variety of Arabic does every document carry, which variety does the corpus lean towards, and which documents carry no dialect evidence: per-document DialectDoc verdicts in input order (label, confidence, is_msa) over the exact default DialectIdentifier engine with zero drift from dialect(), the corpus-wide label_counts in canonical label order (EGY/GLF/LEV/IRQ/NOR/TUN/MSA/YEM/SDN/MTN, always summing to evidenced), the msa_count/dialectal_count register split with the honest assumed_msa_count flag (an MSA verdict at confidence exactly 0.40 is the engine's no-marker default — assumed, not measured), the mean_confidence over all documents, the dominant label with canonical tie resolution, the most_confident triage entry point with the earlier-index tie rule, and the honest evidenced/unevidenced split where an empty or non-Arabic document means without dialect evidence, with a dialectal-dominant corpus routing to a normalize()-before-MSA-models pass and a mixed-register corpus routing to the pipeline's dialect_id stage; byte-identical JSON per corpus, empty corpus a valid zero report with the canonical all-zero label skeleton, distinct from the single-text dialect() and the vocabulary-overlap cluster(); since 1.58.0)"),
    ("corpus_style", "One-call corpus style (corpus_style(texts) — what register is every document written in, which register does the corpus lean towards, and which documents carry no register evidence: per-document StyleDoc verdicts in input order (label, style_index, the three signal intensities, formal_count/colloquial_count/digital_hits/emoji_count) over the exact default StyleAnalyzer engine with zero drift from style(), the corpus-wide label_counts in canonical register label order (formal/semi_formal/informal/mixed/digital, always summing to evidenced), the formal_side/casual_side/mixed_count register split with the honest assumed_digital_count flag (a zero-evidence document reads digital at index 0.0 — the engine's neutral-band default, assumed, not measured), the mean_index over all documents, the dominant label with canonical tie resolution, the most_formal/most_casual triage entry points with the earlier-index tie rule, and the honest evidenced/unevidenced split where a document without any matched marker or signal means without register evidence, with a casual-dominant corpus routing to a normalize()-before-MSA-models pass and a mixed-register corpus routing to the register-separation recommendation and the register-spread triangulation naming the most-formal/most-casual endpoints; byte-identical JSON per corpus, empty corpus a valid zero report with the canonical all-zero label skeleton, distinct from the single-text style() and the vocabulary-overlap cluster() and the variety-labels corpus_dialects(); since 1.59.0)"),
    ("corpus_keywords", "One-call corpus keywords (corpus_keywords(texts) — which words dominate every document, which terms characterize the whole corpus, and which documents yield no keyword evidence: per-document KeywordDoc verdicts in input order (the keyword table with scores, top_keywords, keyword_count, content_word_count, stop_word_count, coverage_ratio) over the exact default KeywordExtractor engine with zero drift from analyze_keywords(), the corpus-wide corpus_top_terms ranked vocabulary table [term, total_freq, doc_freq] over the engine's canonical keys (clitic-glued surface forms like والطاقة/للطاقة/الطاقة share one term corpus-wide exactly as inside one document; a term's reported surface is its most frequent corpus-wide form with ties resolved to the earliest corpus position; ranking by total frequency descending, then document frequency descending, then earliest appearance — an all-tie corpus collapses to pure appearance order), the shared_terms table restricted to terms carried by 2+ documents (the thematic glue that names what the corpus is about — a word repeated inside ONE document has doc_freq 1 and stays out of the glue), the vocabulary_size/total_content_tokens totals (vocabulary_size == len(corpus_top_terms) and total_content_tokens == sum(total_freq) always), the mean_coverage over all documents (unevidenced contribute 0.0), the most_dense/least_dense triage entry points with the earlier-index tie rule (None when no document carries keyword evidence; identical coverages make the two endpoints coincide), and the honest evidenced/unevidenced split where a document that yields no keyword — empty, punctuation-only, stop-words-only or shorter than the engine's minimum word length — means without keyword evidence, with a glue-heavy corpus routing to thematic tagging by shared_terms and a scattered corpus routing to cluster() grouping with the dominant-term search() inspection; byte-identical JSON per corpus, empty corpus a valid zero report, distinct from the single-text analyze_keywords() and the vocabulary-overlap cluster() and the register-labels corpus_style(); since 1.60.0)"),
    ("corpus_complexity", "One-call corpus complexity (corpus_complexity(texts) — how morphologically demanding is every document, which complexity does the corpus lean towards, and which documents carry no complexity evidence: per-document ComplexityDoc verdicts in input order (the diacritic-insensitive avg_word_length, max_word_length, the fused_ratio share, the per-length length_distribution, the content word_count and the simple/moderate/complex label) over the exact default ComplexityAnalyzer engine with zero drift from analyze_complexity(), the corpus-wide label_counts in canonical label order (simple/moderate/complex, always summing to evidenced — the engine's zero-text default label simple is honestly NOT bucketed: a document with word_count 0 is reported without complexity evidence, never a confident verdict), the mean_avg_word_length over all documents (unevidenced contribute 0.0), the mean_fused_ratio over the documents with evidence, the dominant label with canonical tie resolution (a 1-1 simple/moderate tie leans simple), the most_complex/least_complex triage entry points with the earlier-index tie rule (None when no document carries complexity evidence; identical average lengths make the two endpoints coincide), and deterministic recommendations (uniform-route vs mixed-route, the complex-lean simplify-first pass starting at most_complex, the simple-lean broad-audience go-ahead); byte-identical JSON per corpus, empty corpus a valid zero report with the canonical all-zero label skeleton, distinct from the single-text analyze_complexity() and the difficulty-view corpus_readability(); since 1.61.0)"),
    ("corpus_quality", "One-call corpus quality (corpus_quality(texts) — how clean is every document, which quality band does the corpus lean towards, and which documents carry no quality evidence: per-document QualityDoc verdicts in input order (the composite score, the excellent/good/fair/poor band, the eight weighted components each with its own issues, the aggregated issues and suggestions and the analyzed_text_length) over the exact default QualityScoreAnalyzer engine with zero drift from quality(), the corpus-wide label_counts in canonical band order (excellent/good/fair/poor, always summing to evidenced — the scorer's zero-content default composite 81.28 is honestly NOT bucketed: a document without a single Arabic letter is reported without quality evidence, never a confident verdict), the mean_score over all documents with its score_std population spread, the per-component mean_component_scores over the documents with evidence with the weakest_component/strongest_component named (the corpus' dominant quality weakness and the one pass that pays off first), the dominant label with canonical tie resolution (a 1-1 good/fair tie leans good), the best_quality/worst_quality triage entry points with the earlier-index tie rule, and deterministic recommendations (uniform-route vs mixed-route, the poor/fair-lean clean-first pass starting at worst_quality, a weak component below 50 naming its matching normalize() pass, the excellent-lean publication go-ahead); byte-identical JSON per corpus, empty corpus a valid zero report with the canonical all-zero skeletons, distinct from the single-text quality() and the difficulty-view corpus_readability(); since 1.62.0)"),
    ("corpus_summarize", "One-call corpus summarization (corpus_summarize(texts) — what is every document actually saying, how much of the corpus survives the extractive cut, and which documents are so verbose that summarization discards most of them? in one call over the exact default ArabicTextSummarizer engine — zero drift with summarize(); per-document summaries with TF-IDF sentence scores and compression; the aggregate word compression, mean compression over evidenced documents, most-verbose/most-succinct triage, dominant keywords by document frequency; honest evidenced/unevidenced split; CLI summaryreport)"),
    ("corpus_spelling", "One-call corpus spelling (corpus_spelling(texts) — which documents carry spelling issues, what is the corpus-wide error load, and which documents need a correction pass first? in one call over the exact default SpellingAnalyzer engine — zero drift with analyze_spelling(); per-document verdicts with the corrected_text, the corrections and their hamza/waw/alef/typo categories and the correct_ratio; the corpus-wide error_rate (total issues / total words over evidenced documents), mean correct ratio with spread, dominant corrections by corpus-wide occurrence, aggregated category mix, most-error-prone/cleanest triage, honest evidenced/unevidenced split; CLI spellingreport)"),
    ("corpus_fillers", "One-call corpus fillers (corpus_fillers(texts) — which documents are padded with filler phrases and defective repetitions, what is the corpus-wide noise load, and which documents need a trim pass first? in one call over the exact default FillerAnalyzer engine — zero drift with fillers(); per-document noise verdicts with the offset-addressable filler_spans/repetition_spans, the densities and the clean/repetitive/filler_heavy label; the corpus-wide noise_rate ((total fillers + total repetitions) / total tokens over evidenced documents), mean densities with spreads, dominant fillers and repetitions by corpus-wide occurrence over the engine-normalised form, the aggregated label distribution, most-padded/cleanest triage, honest evidenced/unevidenced split with the engine-native gate (tokenless documents unevidenced; digit-only and Latin-only documents measured); CLI fillersreport)"),
    ("corpus_loanwords", "One-call corpus loanwords (corpus_loanwords(texts) — which documents lean on Arabicised loanwords or Latin-script insertions, what is the corpus-wide foreign-vocabulary load, and which documents need a transliteration/replacement pass first? in one call over the exact default LoanwordAnalyzer engine — zero drift with loans(); per-document foreign-vocabulary verdicts with the offset-addressable loanword_spans/latin_spans, the ratios, the foreign density, the canonical dictionary samples and the pure_arabic/loanwords/mixed label; the corpus-wide foreign_load ((total loanword hits + total Latin fragments) / total tokens over evidenced documents), mean ratios with spreads, dominant loanwords by canonical dictionary form and dominant Latin fragments by corpus-wide occurrence, the aggregated label distribution, most-foreign/purest triage, honest evidenced/unevidenced split with the engine-native gate (tokenless documents unevidenced; digit-only and Latin-only documents measured); CLI loansreport)"),
    ("corpus_roots", "One-call corpus roots (corpus_roots(texts) — which documents derive their vocabulary richly from distinct trilateral roots, how much derivation texture does the corpus carry overall, and which documents read templated or boilerplate? in one call over the exact default RootDensityAnalyzer engine — zero drift with roots(); per-document RootDoc verdicts (root_count, unique_roots, hapax_ratio, top_root, diversity_index, label); the corpus-wide distinct-root vocabulary corpus_unique_roots over total_examined, the mean/spread family over evidenced documents, the dominant_roots table (root/occurrences/documents) ranked by corpus-wide occurrence with the engine's exact pipeline replayed through the engine's own helpers, the root_rich/moderate/sparse label distribution, richest/most-repetitive triage, honest evidenced/unevidenced split with the engine-native ROOT_MIN_WORDS == 3 gate; CLI rootsreport)"),
    ("corpus_idioms", "One-call corpus idioms (corpus_idioms(texts) — which documents lean on idioms and fixed expressions, which canonical forms and categories does the corpus lean on, and which documents read boilerplate in their fixed phrasing? in one call over the exact default IdiomAnalyzer engine with its variant-tolerant dictionary — zero drift with idioms() for every measured document; per-document IdiomDoc verdicts with source-true offset spans (the echoed text dropped, the report position-addressed), the corpus-wide total_idioms over docs_with_idioms, mean_idiom_count with its spread, dominant_idioms by canonical dictionary form, the aggregated category_distribution ranked count-descending with lexicographic ties, most-idiomatic/plainest triage, honest evidenced/unevidenced split where every non-blank document is measured — an idiom_count of zero is a real zero reading; the documented spell-check companion naming exactly the offsets a corpus_spelling() pass must skip; CLI idiomsreport)"),
    ("corpus_dates", "One-call corpus dates (corpus_dates(texts) — which documents carry calendar dates, which calendars (Hijri/Gregorian/numeric) the corpus leans on, which years dominate the coverage window, and who is date-free? in one call over the exact default DateAnalyzer engine — zero drift with dates(); per-document DateDoc verdicts with offset-true date records and both ISO conversions; the corpus-wide total_dates over docs_with_dates, mean_date_count with spread, the aggregated calendar_distribution, the dominant_years table with the earliest_year/latest_year coverage window, most-dated/least-dated triage, honest evidenced/unevidenced split; CLI datesreport; since 1.68.0)"),
    ("corpus_figurative", "One-call corpus rhetorical figures (corpus_figurative(texts) — which documents lean on rhetorical figures (simile/tibaq/taraduf/takrir), which figure families dominate, and who reads plain and literal? in one call over the exact default FigurateAnalyzer engine — zero drift with figurate(); per-document FigurativeDoc verdicts (figure_index, label, offset-true occurrences); the corpus-wide total_figures over docs_with_figures, mean_figure_index with spread, the aggregated figure_distribution and label_distribution in canonical richness order, most-figurative/most-literal triage, honest evidenced/unevidenced split; CLI figuratereport; since 1.68.0)"),
    ("corpus_numbers", "One-call corpus quantification (corpus_numbers(texts) — which documents are data-backed (quantified) and which read vague, how much quantification texture the corpus carries overall, which numeral systems and number categories it leans on, and which numeric expressions dominate? in one call over the exact default NumericAnalyzer engine — zero drift with numbers(); per-document NumberDoc verdicts with offset-true spans (the digit-run honesty fix since 1.69.0: one span per Western digit run of any length), the seven-category counts and the digit_system_mix signal; the corpus-wide total_numbers over docs_with_numbers, mean_number_count with spread, the length-weighted corpus_numeric_density over total_words, the aggregated category_distribution ranked count-descending with lexicographic ties, the dominant_numbers table, most-quantified/least-quantified triage, honest evidenced/unevidenced split where every non-blank document is measured — a number_count of zero is a real zero reading; CLI numbersreport; since 1.69.0)"),
    ("corpus_pronouns", "One-call corpus attached pronouns (corpus_pronouns(texts) — which documents carry attached-pronoun texture (and how much), which read pronoun-free, which grammatical roles and attached forms dominate the corpus voice, and where should a voice/audience review start? in one call over the exact clitic engine behind pronouns() — zero drift with pronouns(): per-document PronounDoc verdicts with offset-true mentions (text[mention.start:mention.end] == mention.text), the per-document counts/ratio/engine-label and the per-role by_role counts; the corpus-wide total_pronouns over docs_with_pronouns, mean_pronoun_ratio with spread, the length-weighted corpus_pronoun_density over total_words, the aggregated role_distribution ranked count-descending with lexicographic ties, the dominant_pronouns table of distinct attached forms, most-pronoun-rich/least-pronoun-rich triage with the earlier-index tie rule, the pronoun_rich_docs count on the engine's own density label (ratio >= 0.15), honest evidenced/unevidenced split where every non-blank document is measured — a pronoun_count of zero is a real zero reading; CLI pronounsreport; since 1.70.0)"),
    ("corpus_quotations", "One-call corpus quotations (corpus_quotations(texts) — which documents read quote-heavy (reportage/interview style), which read plain, which quotation conventions and quoted passages dominate the corpus voice, and where should a dialogue/sourcing review start? in one call over the exact quotation engine behind quotation() — zero drift with quotation(): per-document QuotationDoc verdicts carrying the engine's own quotation_ratio, label, quotation_types, the compact span_texts quoted-environment evidence, partial_count, word_count and quoted_words (the offset-true span table stays on the single-text surface); the corpus-wide total_spans over docs_with_quotes, the honest total_partial_count/docs_with_partial unclosed-mark audit, mean_quotation_ratio with its population spread, the aggregated label_distribution (quoted/partially_quoted/plain) ranked count-descending with lexicographic ties, the dominant_conventions table of distinct conventions, the dominant_quotes recycled-citation table of distinct quoted passages, most-quoted/least-quoted triage with the earlier-index tie rule, the quoted_docs count on the engine's own label gate (ratio >= 0.5), honest evidenced/unevidenced split where every non-blank document is measured — a quotation_ratio of 0.0 is a real zero reading, plain prose, never a default; CLI quotreport; since 1.72.0)"),
    ("corpus_rhythm", "One-call corpus rhythm (corpus_rhythm(texts) — which documents read rhythmic (and how strong), which read flat, which saj rhymes dominate the corpus voice, and where should a cadence/delivery review start? in one call over the exact rhythm engine behind rhythm() — zero drift with rhythm(): per-document RhythmDoc verdicts carrying the engine's own rhythm_index, label, saj_signals, the compact saj_stems rhyme evidence mirroring the engine's shared_stem values, parallel_balance, repetition_density, poetic_line_ratio, sentence_count and word_count (the offset-true saj-pair table stays on the single-text surface); the corpus-wide total_saj_signals over docs_with_saj, mean_rhythm_index with its population spread, the aggregated label_distribution (rhythmic/semi_rhythmic/flat) ranked count-descending with lexicographic ties, the dominant_saj_stems table of distinct rhymes, most-rhythmic/least-rhythmic triage with the earlier-index tie rule, the rhythmic_docs count on the engine's own label gate (index >= 0.35), honest evidenced/unevidenced split where every non-blank document is measured — a rhythm_index of 0.0 is a real zero reading, a flat document, never a default; CLI rhythmreport; since 1.71.0)"),
    ("processors", "Processors & presets"),
    ("processors-reference", "Processors reference (every class)"),
    ("analysis", "Analysis toolkit (45 analyzer engines + 49 one-shot analyze_* helpers)"),
    ("one-shots", "One-shot functions (all 33 top-level analyze_* cheat sheet)"),
    ("dates", "Calendar dates (Hijri + Gregorian, two-way ISO conversion)"),
    ("explain", "Explain surface (per-processor before/after trace)"),
    ("transliteration", "Buckwalter transliteration (Arabic ↔ ASCII, since 1.24.0)"),
    ("lemmatization-stemming", "Lemmatization & stemming (builtin + Alma/SinaTools, CAMeL Tools, Farasa, Tashaphyne, ARLSTem backends)"),
    ("utils", "Utilities toolbox (tokenize, stem, chunk, fuzzy, cache, exporters)"),
    ("error-handling", "Error handling (every exception, verified messages, recovery patterns)"),
    ("api", "API reference (all public exports)"),
    ("cli", "CLI reference (all commands)"),
    ("dialects", "Dialects & codafication"),
    ("arabizi", "Arabizi (Franco-Arabic)"),
    ("stopwords", "Stop words"),
    ("ai-assistants", "For AI assistants & agents"),
    ("models", "Optional ML models"),
    ("server", "HTTP server & REST API"),
    ("streaming", "Streaming & resumable sessions"),
    ("data-files", "Bundled data files"),
    ("cookbook", "Cookbook (101 recipes)"),
    ("examples", "Runnable examples"),
    ("architecture", "Architecture"),
    ("performance", "Performance"),
    ("integrations", "Integrations (pandas, sklearn, spaCy, NLTK, HF)"),
    ("deployment", "Deployment"),
    ("development", "Developer guide"),
    ("testing", "Testing"),
    ("security", "Security & hardening"),
    ("faq", "FAQ"),
    ("troubleshooting", "Troubleshooting"),
    ("migration", "Migration"),
    ("style-guide", "Style guide"),
    ("glossary", "Glossary (159 terms, bilingual)"),
    ("index", "Documentation index"),
]


def read_version() -> str:
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'^version\s*=\s*"([^"]+)"', text, re.MULTILINE)
    if not match:
        raise SystemExit("could not find version in pyproject.toml")
    return match.group(1)


def count_public_exports() -> int:
    """Count the entries of ``aranorm.__all__`` without importing the package."""
    text = (ROOT / "src" / "aranorm" / "__init__.py").read_text(encoding="utf-8")
    match = re.search(r"__all__\s*=\s*\[(.*?)\n\]", text, re.DOTALL)
    if not match:
        raise SystemExit("could not parse __all__ in src/aranorm/__init__.py")
    return len(re.findall(r'"([^"]+)"', match.group(1)))


def count_cli_commands() -> int:
    """Count the curated CLI command summaries without importing the package."""
    text = (ROOT / "src" / "aranorm" / "capabilities.py").read_text(encoding="utf-8")
    match = re.search(r"_CLI_COMMAND_SUMMARIES[^{]*\{(.*?)\n\}", text, re.DOTALL)
    if not match:
        raise SystemExit("could not parse _CLI_COMMAND_SUMMARIES in src/aranorm/capabilities.py")
    return len(re.findall(r'"([^"]+)"\s*:', match.group(1)))


def build() -> int:
    version = read_version()
    exports = count_public_exports()
    cli_commands = count_cli_commands()
    today = _dt.date.today().isoformat()
    readme = (ROOT / "README.md").read_text(encoding="utf-8")

    header = f"""# AraNorm — complete documentation for LLMs (single file)

> AraNorm {version} — production-grade, dependency-free Arabic text
> normalization for Python. This file flattens the full English documentation
> set so an AI assistant can learn the library from one context window.
> Generated {today} from the {version} release; verify versions with
> `aranorm version` (subcommand, not --version).

Identity card:

- Package: `pip install aranorm` — https://pypi.org/project/aranorm/
- Import: `import aranorm` (package name == import name)
- Zero required dependencies, Python >= 3.9, MIT license, 4,346 passing tests
- Entrypoints: Python API ({exports} top-level exports) · CLI `aranorm` ({cli_commands} subcommands) · optional HTTP server `aranorm serve`
- Bilingual docs: English at docs/, full Arabic mirror at docs/ar/
- Curated index for LLMs: llms.txt (this repo root)

Verified quick start:

```python
from aranorm import normalize, normalize_detailed

# One-call normalization (since 1.25.0)
normalize("أهـــلاً شلونك حبيبي؟")             # 'اهلا شلونك حبيبي?'
normalize("مَرْحَبًا", remove_diacritics=False)  # 'مَرْحَبًا'
normalize_detailed("شلونك؟").dialect            # 'GLF'

import aranorm

pipeline = aranorm.ArabicNormalizationPipeline.from_preset("standard")
result = pipeline.process("الســـلامُ عليكم كيف حالكم اليوم؟")
result.normalized_text   # 'السلام عليكم كيف حالكم اليوم?'

cfg = aranorm.PipelineConfig.from_preset("standard", dialect_target="msa")
r = aranorm.ArabicNormalizationPipeline(cfg).process("شلونك اليوم؟ وين رايح")
r.dialect        # 'GLF'
r.msa_text       # 'كيف حالك اليوم? أين ذاهب'
```

Every claim below comes from documentation whose examples were executed
against the released package. When behaviour and docs disagree, trust the
code and report the discrepancy.

===
"""

    parts: list[str] = [header]
    parts.append("=== README (project front page) ===\n\n" + readme.strip() + "\n\n")

    missing: list[str] = []
    for slug, title in SECTIONS:
        path = ROOT / "docs" / f"{slug}.md"
        if not path.exists():
            missing.append(str(path))
            continue
        parts.append(f"=== {title} (docs/{slug}.md) ===\n\n" + path.read_text(encoding="utf-8").strip() + "\n\n")

    if missing:
        print("MISSING FILES:", ", ".join(missing), file=sys.stderr)
        return 1

    full = "".join(parts)
    out = ROOT / "llms-full.txt"
    out.write_text(full, encoding="utf-8")

    lines = full.count("\n") + 1
    print(f"wrote {out} ({len(full):,} bytes, {lines:,} lines, {len(SECTIONS) + 1} docs, version {version})")
    return 0


if __name__ == "__main__":
    raise SystemExit(build())
