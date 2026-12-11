# Glossary

The shared vocabulary of AraNorm: Arabic-script terms, transliterations, NLP concepts, and the library's own architecture vocabulary. Every term below appears in the code, the docs, or both — the **In AraNorm** column tells you exactly where it lives.

For how the pieces fit together, see [Architecture](architecture.md); for usage, [Getting started](getting-started.md).

### How to use this glossary

Entries are grouped by theme rather than alphabetically, because most questions are thematic ("what is tatweel?" while reading the processors guide; "what does GLF mean?" while reading the dialect tables). Each row gives the **Arabic script** form and a **transliteration-friendly** English term, a one-line definition, and the exact place the concept lives in AraNorm — a class, a module, a CLI command, or a config flag you can grep for.

A note on transliteration: the docs use simplified romanization (saj', jinās, taa marbuta) rather than strict academic schemes (sajʿ, ǧinās, tāʾ marbūṭa), matching the spelling used in the source docstrings. Arabic-script terms are given exactly as they appear in the code and data files.

---

## Table of contents

1. [Orthography & the writing system](#orthography--the-writing-system)
2. [Content cleaning & enrichment](#content-cleaning--enrichment)
3. [Language varieties](#language-varieties)
4. [Arabizi & script mixing](#arabizi--script-mixing)
5. [Stop words & lexicon](#stop-words--lexicon)
6. [Morphology & tokens](#morphology--tokens)
7. [Analysis & rhetoric](#analysis--rhetoric)
8. [Pipeline & architecture](#pipeline--architecture)
9. [Operations & tooling](#operations--tooling)

---

## Orthography & the writing system

The first battle in Arabic text processing is orthographic: the same word can be written a dozen ways, and every variant doubles your vocabulary. These are the terms behind the `normalize_*` flags and the processors behind them.

| Term | Arabic | Definition | In AraNorm |
|---|---|---|---|
| Tashkeel / diacritics | تشكيل | Optional vowel and gemination marks above/below letters (فتحة، ضمة، كسرة، سكون…). Same word, different byte sequences with and without them. | `DiacriticsProcessor`, `remove_diacritics=True` |
| Tanween | تنوين | Double-diacritic endings marking indefinite nouns: ً ٌ ٍ (fath, damm, kasr). Removed with the other diacritics. | `DiacriticsProcessor` |
| Shadda | شدّة | The gemination diacritic (ّ) marking a doubled consonant. A diacritic, so it disappears under `remove_diacritics`. | `DiacriticsProcessor` |
| Tatweel / kashida | تطويل / كشيدة | The decorative stretching character (ـ) used for justification and emphasis: ممـــتاز. | `TatweelProcessor`, `normalize_tatweel` |
| Buckwalter transliteration | التحويل الصوتي البكوالتري | The standard one-to-one Arabic↔ASCII mapping (ا→`A`، ب→`b`، ش→`$`، ٱ→`]`، ّ→`N`…) used by the Quranic Arabic Corpus and LDC corpora for ASCII-only pipelines. | `to_buckwalter`, `from_buckwalter`, `buckwalter` CLI (since 1.24.0) |
| Hamza | همزة | The glottal stop (ء) and its seated forms. Seat choice (أ/ؤ/ئ) is a major source of spelling variance. | `HamzaProcessor`, `normalize_hamza` |
| Alef | ألف | The bare letter ا — the unification target for all alef variants. | `ALEFProcessor` output form |
| Alef variants | ألفات | The hamza-carrying and other alef forms: أ إ آ ٱ — all map to bare ا so أحمد/إحمد/آحمد collapse to احمد. | `ALEFProcessor`, `normalize_alef` |
| Alef maqsura | ألف مقصورة | The dotless ya (ى) used word-finally (على، مصطفى); normalized to ي (or kept for CODA work). | `AlefMaqsuraProcessor`, `normalize_alef_maqsura` |
| Madda | مدة | The diacritic-carrying alef آ representing a long aa/hamza sequence; one of the alef variants. | `ALEFProcessor` (آ → ا) |
| Taa marbuta | تاء مربوطة | The bound taa (ة) ending feminine nouns (مدرسة); colloquial spelling often uses ه. | `TaaMarbutaProcessor`, `normalize_taa_marbuta` (off by default) |
| Taa maftuha | تاء مفتوحة | The ordinary open taa (ت); the *unnormalized* counterpart of taa marbuta. | Contrast term for ة → ه mapping |
| Sun letters | حروف شمسية | Letters that assimilate the ل of the definite article (الشمس pronounced ash-shams). The stemmer strips ال including assimilated forms. | `ArabicStemmer` definite-article handling |
| Moon letters | حروف قمرية | Letters that keep the ل audible (القمر pronounced al-qamar). No assimilation when ال is stripped. | `ArabicStemmer` definite-article handling |
| Ligature | رابطة لفظية | Precomposed presentation forms of lam-alef: ﻻ ﻷ ﻹ ﻵ — compatibility characters that break search. | `LigaturesProcessor`, `normalize_ligatures` |
| Arabic-Indic digits | أرقام عربية-هندية | The ٠١٢٣٤٥٦٧٨٩ digit system used alongside Western 0–9. | `DigitsProcessor`, `normalize_digits` |
| Extended Arabic-Indic digits | أرقام ممتدة | Persian/Urdu digit forms (۰۱۲۳…) also converted to Western digits. | `DigitsProcessor` |
| Arabic punctuation | علامات الترقيم العربية | Arabic question mark (؟), comma (،), and semicolon (؛) normalized to their ASCII counterparts. | `PunctuationProcessor`, `normalize_punctuation` |
| Unicode normalization | توحيد يونيكود | Canonical Unicode forms: NFC composes, NFD decomposes characters. AraNorm applies canonical ordering so visual twins compare equal. | `UnicodeProcessor`, `normalize_unicode` |
| Presentation forms | صور العرض | Unicode compatibility block U+FB50–FDFF / U+FE70–FEFF holding shaped/ligature glyphs. | Detected in `utils/tokenizer.py` `_ARABIC_RANGE` |
| Repeated characters | تكرار الحروف | Expressive elongation in social text (يااااا) collapsed to a bounded run. | `RepeatedCharsProcessor`, `normalize_repeated_chars` |
| Whitespace normalization | توحيد المسافات | Squeezing multi-space/newline/tab runs into single spaces — a property-based invariant. | `WhitespaceProcessor`, `test_property_based.py` |
| Hamza carriers | حوامل الهمزة | The seats the hamza rides on: alef (أ), waw (ؤ), ya (ئ), and the bare form (ء). | `HamzaProcessor` normalization rules |
| Diacritic ratio | نسبة التشكيل | Share of characters that are diacritics — one of the `compute_stats()` signals. | `utils/text_stats.py` |
| Spelling report | تقرير إملائي | Per-token orthographic findings (hamza seats, taa marbuta, alef maqsura) with positions. | `analyze_spelling()`, CLI `spelling` |

## Content cleaning & enrichment

Before or after orthographic unification, social and document text needs noise removal — and sometimes enrichment back into the text. These are the `clean_*` flags and the enrichment processor family.

| Term | Arabic | Definition | In AraNorm |
|---|---|---|---|
| Content cleaning | تنظيف المحتوى | Stripping non-linguistic noise (URLs, emails, mentions, hashtags, HTML, emojis) before analysis. | `ContentCleaner` stage, `clean_*` flags |
| Emoji cleaning | تنظيف الرموز التعبيرية | Removing emoji characters from social text. | `EmojiProcessor`, `clean_emojis` |
| Hashtag handling | معالجة الوسوم | Stripping the `#` marker while keeping the word (or removing both). | `HashtagProcessor`, `clean_hashtags` |
| Mention handling | معالجة الإشارات | Removing `@user` tokens from posts. | `MentionProcessor`, `clean_mentions` |
| HTML stripping | إزالة الوسوم | Removing HTML tags and comments from scraped documents. | `HTMLProcessor`, `clean_html` |
| Non-Arabic removal | إزالة غير العربي | Dropping all non-Arabic-script content (conflicts with `handle_arabizi` — flagged by `validate()`). | `NonArabicProcessor`, `remove_non_arabic` |
| Enrichment | التخصيب | Converting found patterns into normalized in-text forms: currencies, dates, phone numbers, number words. | `CurrencyProcessor`, `DateTimeProcessor`, `PhoneProcessor`, `NumberWordsProcessor` |
| Number words | كلمات الأعداد | Rewriting numerals as words or standardized number forms. | `NumberWordsProcessor` |
| Internet slang | عامية الإنترنت | Web-native vocabulary (اختصارات، مصطلحات) covered by dedicated lists and processors. | `internet.txt`, `InternetStopProcessor` |

## Language varieties

Arabic is one written standard plus a constellation of spoken varieties. AraNorm identifies ten labels, maps dialect text toward MSA or CODA, and keeps per-dialect stop-word lists.

| Term | Arabic | Definition | In AraNorm |
|---|---|---|---|
| MSA (Fus-ha) | الفصحى | Modern Standard Arabic — the pan-Arab written standard. Dialect label `MSA`; also a stop-word scope. | `DialectIdentifier`, `StopWordsConfig(scope="msa_only")` |
| CODA | تقنين | Conventional Orthography for Dialectal Arabic — a standardized spelling system for dialect text. | `DialectTarget.CODA`, `dialect_target="coda"` |
| Dialect | لهجة | A regional spoken variety with its own function words, spellings, and lexicon. | `stages/dialect_id.py`, dialect stop-word lists |
| Egyptian | مصري | Nile-delta Arabic (ازاي، عايز، دلوقتي). Code `EGY`. | `egy.txt` (102 stop words), EGY markers |
| Gulf | خليجي | Saudi/UAE/Kuwait/Bahrain/Qatar/Oman Arabic (شلونك، وايد، زين). Code `GLF`. | `glf.txt` (67), GLF markers |
| Levantine | شامي | Syria/Lebanon/Palestine/Jordan Arabic (شو، بدك، هلق). Code `LEV`. | `lev.txt` (51), LEV markers |
| Iraqi | عراقي | Mesopotamian Arabic. Code `IRQ`. | `irq.txt` (43), IRQ markers |
| Yemeni | يمني | Yemeni Arabic. Code `YEM`. | `yem.txt` (40), YEM markers |
| Sudanese | سوداني | Nile Sudanese Arabic. Code `SDN`. | `SDN` in `ALL_DIALECT_LABELS`, `sdn.txt` data file |
| Tunisian | تونسي | Tunisian Arabic (برشا، علاش). Code `TUN`. | `tun.txt` (48), TUN markers |
| North African (Moroccan) | مغربي | Algeria/Libya/Morocco Arabic (بزاف، دابا). Code `NOR`. | `nor.txt` (46), NOR markers |
| Mauritanian | موريتاني | Hassaniya-region Arabic. Code `MTN`. | `MTN` in `ALL_DIALECT_LABELS` |
| Unknown | غير معروف | Fallback label when no markers match. Code `UNK`. | `NormalizationResult.dialect == "UNK"` for empty input |
| Dialect identification | تحديد اللهجة | Classifying which variety a text is in; AraNorm ships a lexical-marker heuristic and a CAMeL adapter. | `DialectIdentifier`, CLI `aranorm dialect` |
| Dialect markers | مؤشرات لهجية | Weighted cue words per dialect (e.g. عايز weight 2 for EGY) driving the heuristic scorer. | `_DIALECT_MARKERS` in `stages/dialect_id.py` |
| Dialect normalization | تطبيع اللهجة | Mapping dialect vocabulary toward MSA (شلونك وايد زين → كيف حالك كثير جيد). | `DialectNormalizer`, `msa_text` result field |
| MADAR | — | Multi-Arabic Dialect Acquisition and Resources corpus; reference benchmark for CAMeL-based dialect ID (>90% accuracy). | Cited in `stages/dialect_id.py` docstrings |
| CAMeL Tools | — | The CAMeL Labs NLP toolkit; the optional `[camel]` extra enables model-based dialect ID. | `use_camel_tools=True`, extra `camel` |
| Dialect confidence | ثقة اللهجة | The score (0–1) accompanying every dialect label. | `NormalizationResult.dialect_confidence` |
| Dialect depth | عمق اللهجة | A dialect-specific notion of linguistic distance/depth used by dialect tooling. | `utils/dialect_depth.py` |

## Arabizi & script mixing

Real-world Arabic mixes scripts: Latin letters, digit substitutions, and wrong-keyboard text. AraNorm decodes instead of deleting wherever possible.

| Term | Arabic | Definition | In AraNorm |
|---|---|---|---|
| Arabizi | عربيزي / عربي زي | Arabic written in Latin script with digit substitutions: 2na 3ndi 7aga. | `ArabiziProcessor`, `handle_arabizi=True` |
| Arabizi digits | أرقام العربيزي | Digit-to-letter substitutions: 2→ء, 3→ع, 4→ش, 5→خ, 6→ط, 7→ح, 8→ق, 9→ص. | `_mapping` in `arabizi_processor.py`, `arabizi_mappings.json` |
| Arabizi digraphs | مقطعانيات | Two-letter units with dedicated values: sh→ش, kh→خ, gh→غ, dh→ذ, th→ث, and apostrophe forms 3'→غ, 7'→خ. | `digraphs` in `arabizi_mappings.json` |
| Keyboard-layout errors | أخطاء تخطيط لوحة المفاتيح | Typing Arabic on an English QWERTY layout (sghk hg]dk → شكر الحديث); repaired deterministically. | `ArabicKeyboardFixer` in `utils/keyboard_fixer.py` |
| Latin fragments | مقاطع لاتينية | Contiguous Latin runs inside Arabic text (code-switching, brands, URLs) flagged by loanword analysis. | `loanword_analyzer.py` `latin_fragments` |
| Chat abbreviations | اختصارات المحادثة | Platform shorthand lists for chat normalization. | `chat_abbreviations.json`, `ChatNormalizer` |

## Stop words & lexicon

The stop-word engine is scope-based: which list applies depends on the dialects, domains, and token types you target. All counts below come from `StopWordsRegistry.get_stats()` on the bundled data.

| Term | Arabic | Definition | In AraNorm |
|---|---|---|---|
| Stop words | كلمات الوقف / الأدوات | Function words (أنا، في، على، الذي) usually removed before search or ML. | `StopWordsRegistry`, [Stop words guide](stopwords.md) |
| Universal scope | النطاق الشامل | The combined set of all stop words — 2,449 entries. | `universal.txt`, `scope="universal"` |
| MSA stop words | وقف الفصحى | The 715-entry Modern Standard Arabic base list. | `msa.txt`, `scope="msa_only"` |
| Dialect stop words | وقف اللهجات | Words that are function words in one dialect but content words elsewhere (كده is EGY-only). | `egy/glf/lev/irq/nor/tun/yem.txt`, `scope="dialect_aware"` |
| Filler words | كلمات الحشو | Discourse padding (يعني، والله، خلاص) removed even when technically content words. | `filler.txt` (98), `remove_filler` |
| Internet tokens | رموز الإنترنت | Web-era function tokens (www, http, lol). | `internet.txt` (131), `remove_internet` |
| Domain stop words | وقف المجالات | High-frequency words that are noise *within* a domain: legal, medical, news, religious, academic. | `data/stopwords/domains/`, `DomainStopProcessor` |
| Phrase stop words | عبارات الوقف | Multi-word stop expressions (الأمر بسيط) matched as phrases. | `phrases.txt`, `PhraseStopProcessor` |
| Morphological expansion | التوسيع الصرفي | Expanding stop-word entries by inflection (attached pronouns, conjunction prefixes). | `MorphologicalStopProcessor` |
| Custom stop words | وقف مخصص | Caller-supplied additions layered on top of any scope. | `StopWordsConfig(custom_stop_words=…)` |
| Excluded stop words | وقف مستثنى | Words that must never be removed, even if present in the active lists. | `StopWordsConfig(excluded_stop_words=…)` |
| Context preservation | الحفاظ على السياق | Keeping negation (ما، لم، لن) or emphasis particles that are otherwise stop words. | `preserve_negation`, `preserve_emphasis` |
| Stop-word modes | أوضاع الوقف | The four operating modes: remove, extract, highlight, count. | `StopWordsConfig(mode=…)` |
| Trie | شجرة بحث | The prefix-tree structure giving O(m) stop-word lookups (m = word length). | `_Trie` in `core/stop_words_registry.py` |

## Morphology & tokens

Arabic is a templatic language: roots interleave with patterns, and clitics stack onto word hosts. AraNorm ships conservative, dependency-free approximations of the classical tools.

| Term | Arabic | Definition | In AraNorm |
|---|---|---|---|
| Tokenization | تقطيع الكلمات | Splitting text into words or sentences using Unicode ranges and Arabic punctuation. | `utils/tokenizer.py`, CLI `tokenize` |
| Clitics | اللواصق | Affixes attached to word hosts: conjunctions (و، ف), prepositions (ب، ك، ل), the article ال, and attached pronouns (ـه، ـها). | `--split-clitics`, `PronounAnalyzer` |
| Stem | جذع الكلمة | The word with common prefixes/suffixes stripped (conservative light stemming, light10/ISRI-inspired). | `stem()`, `ArabicStemmer` in `utils/stemmer.py` |
| Root | جذر | The trilateral (three-letter) consonantal core of a word (كتب in مكتبة). | `extract_root()` in `utils/root_extractor.py` |
| Morphological pattern | وزن صرفي | The vowel/affix template around a root (أوزان الصرفية); root extraction matches against the 20 most productive patterns. | `utils/root_extractor.py` |
| Root density | كثافة الجذور | How much of a text is derivable from trilateral roots — a lexical-richness signal. | `root_density_analyzer.py`, CLI `roots` |
| Lemmatization | التأصيل المعجمي | Mapping inflected forms to a canonical dictionary headword (deeper than stemming). | Via the morphological adapter (`stages/morphological.py`) |
| Keyword extraction | استخراج الكلمات المفتاحية | Ranking content words by frequency/significance after stop-word removal. | `KeywordExtractor`, CLI `keywords` |
| Fuzzy matching | المطابقة التقريبية | Scoring query-to-candidate similarity over canonical (normalized), stemmed, and root forms. | `FuzzyArabicMatcher` in `utils/fuzzy_matcher.py` |
| Pronoun decomposition | تفكيك الضمائر | Splitting a word into clitic segments (و + ال + stem + pronoun) with per-clitic glosses. | `PronounAnalyzer`, CLI `pronouns` |
| Sentence splitting | تقسيم الجمل | Tokenizing by sentence using Arabic punctuation. | `tokenize --sentences` |
| Stemming hooks | خطاطيف التجذيع | Optional normalization hooks applied during stemming. | `ArabicStemmer` constructor options |

## Analysis & rhetoric

The 45+ analyzers in `aranorm.analysis` share one shape: a dataclass result with `to_dict()`/JSON APIs and a deterministic, dependency-free implementation. The rhetorical analyzers use the classical Arabic terminology.

| Term | Arabic | Definition | In AraNorm |
|---|---|---|---|
| Quality score | درجة الجودة | Composite 0–100 score blending eight weighted text-quality components, with suggestions. | `analyze_quality()`, CLI `quality` |
| Sentiment analysis | تحليل المشاعر | Positive/negative/neutral classification with a score. | `SentimentAnalyzer`, CLI `sentiment` |
| Readability | قابلية القراءة | How easily a text reads, from sentence length, vocabulary, and structure. | `ArabicReadabilityAnalyzer`, CLI `readability` |
| Coherence | الترابط | How well sentences hang together via reference and lexical re-mention. | `CoherenceAnalyzer` / `analyze_coherence()` |
| Anaphora | الإشارة / العود على مرجع | Pronominal and demonstrative references that tie sentences together (ـه، هي، ذلك، الذي). | `AnaphoraAnalyzer` / `analyze_anaphora()`, CLI `anaphora` |
| Idiom | تعبير اصطلاحي | Fixed multi-word expressions with non-literal meaning (إن شاء الله، بحمد الله), stored with their common misspellings. | `IdiomAnalyzer`, CLI `idioms` |
| Loanword | معرّب | A foreign word naturalized into Arabic spelling (نورمال، تليفون); its density signals foreign-vocabulary load. | `LoanwordAnalyzer` / `analyze_loanwords()`, CLI `loans` |
| Figurative language | البلاغة / الأساليب البلاغية | Rhetorical figures as a family: simile, antithesis, synonymy, refrain. | `FigurateAnalyzer` / `analyze_figurative()` |
| Tashbih (simile) | تشبيه | Comparison bridges (كما، مثل، كأنّ) connecting two content phrases. | Figure detected by `FigurateAnalyzer` |
| Tibaq (antithesis) | طباق | Antithesis — known antonym pairs (خير/شر، نور/ظلام) co-occurring in one sentence. | Figure in `figurate_analyzer.py`; see also `ContrastAnalyzer` |
| Tadad (contrast) | تضاد | Antonym-pair detection with a 158-pair Arabic lexicon and cross-sentence windowing. | `ContrastAnalyzer`, CLI `contrast` |
| Taraduf (synonymy) | ترادف | Known synonym pairs (عظيم/كبير، جميل/حسن) co-occurring in one sentence. | Figure in `figurate_analyzer.py` |
| Takrir (refrain) | تكرار | A content word repeated three or more times across a text — deliberate refrain vs. accidental repetition. | Figure in `figurate_analyzer.py` |
| Filler analysis | تحليل الحشو | Locating hedging phrases (في الحقيقة، جدير بالذكر) and defective 5-word-window word repetition. | `filler_analyzer.py` / `analyze_fillers()`, CLI `fillers` |
| Rhythm | إيقاع | Rhythmic signal strength from saj' endings, parallel balance, repetition density, and poetic line ratio. | `RhythmAnalyzer` / `analyze_rhythm()`, CLI `rhythm` |
| Saj' | سجع | Rhymed prose — consecutive sentences whose final content words share a normalized skeleton. | Indicator in `rhythm_analyzer.py`, `wordplay_analyzer.py` |
| Jinās (paronomasia) | جناس | Wordplay from near-identical consonant skeletons: jinās tām (exact match) vs. jinās nāqiṣ (≥ 0.8 similarity). | Categories in `wordplay_analyzer.py` |
| Pun | تورية / جناس ناقص | A word whose skeleton matches two distinct neighbours with different meanings. | `WordPlayAnalyzer` / `analyze_wordplay()` in `wordplay_analyzer.py` |
| Rhetorical question | سؤال بلاغي | Questions asked for effect, not answers — detected via inversion particles (أليس، ألم) and هل + ؟. | `RhetoricalQuestionAnalyzer`, CLI `rquestions` |
| Style / register | الأسلوب / السجل اللغوي | Formal vs. informal vs. digital register classification. | `StyleAnalyzer` / `analyze_style()`, CLI `style` |
| Emotions | المشاعر المركبة | Plutchik-style emotion detection beyond polarity (joy, anger, fear…). | `EmotionAnalyzer` / `analyze_emotions()`, CLI `emotions` |
| Summarization | التلخيص | Extractive summarization of Arabic text. | `ArabicTextSummarizer`, CLI `summarize` |
| Named entities | الكيانات | Recognizing proper names and entities with typed spans. | `EntityAnalyzer`, CLI `entities` |
| Topic classification | تصنيف الموضوع | Scoring a text against well-defined topic domains. | `TopicClassifier`, CLI `topics` |
| Type-token ratio | نسبة التنوع المعجمي | Distinct words over total words — a vocabulary-diversity statistic. | `compute_stats()` in `utils/text_stats.py` |
| Complexity | التعقيد الصرفي | Morphological complexity and word-length profile of a text. | `complexity_analyzer.py`, CLI `complexity` |
| Quotation environments | بيئات الاقتباس | Analyzing direct speech vs. reported quotation usage. | `quotation_analyzer.py`, CLI `quotation` |
| Numeric analysis | التحليل الرقمي | Extracting and classifying numbers, ordinals, percentages, and currencies. | `NumericAnalyzer`, CLI `numbers` |
| Word frequency profile | ملف التكرار | Vocabulary frequency and diversity profile with Zipf-style bands. | `WordFrequencyProfiler`, CLI `freqprofile` |
| Corpus analysis | تحليل المجموعة النصية | Corpus-level stop-word and keyword statistics. | `CorpusAnalyzer`, CLI `corpus` |
| Text profiling | التوصيف النصي | One-pass composite report across all profiler axes (22 axes in 1.16.2). | `profile_text()` / `AnalysisProfiler`, CLI `textprofile` |
| Similarity matrix | مصفوفة التشابه | Pairwise similarity across many texts, with closest-pair detection. | `TextSimilarityMatrix` |
| Text diff | فروق النصين | Token-level difference report between two texts. | `TextDiffReport`, CLI `compare` |

## Pipeline & architecture

The library's own vocabulary — the nouns you meet in every class name, config flag, and error message. The [Architecture guide](architecture.md) draws the pictures; this table defines the words.

| Term | Arabic | Definition | In AraNorm |
|---|---|---|---|
| Normalization | تطبيع | Mapping spelling variants to one predictable form so search, dedup, and ML see one word, not many. | The library's raison d'être; [Getting started](getting-started.md) |
| Pipeline | خط المعالجة | The composable chain every text flows through, deterministically ordered. | `ArabicNormalizationPipeline` |
| Preset | إعداد مسبق | A bundle of defaults: `light`, `standard`, `deep`, `social_media`. | `PipelineConfig(preset=…)`, `from_preset()` |
| Processor | معالج | The smallest transformation unit, identified by its `name` and recorded in the context. | `Processor` ABC, [Processors guide](processors.md) |
| Processor context | سياق المعالجة | Metadata bag passed through the pipeline: applied steps, free-form data, optional trace. | `ProcessorContext`, `applied_steps` |
| Stage | مرحلة | A composition of processors: ContentCleaner → OrthographicNormalizer → DialectStage → StopWordsStage. | `src/aranorm/stages/`, [Architecture](architecture.md) |
| Normalization result | نتيجة التطبيع | The rich return object: normalized text, dialect, confidence, applied steps, timing, stop-word stats. | `NormalizationResult`, `to_dict()/to_json()/to_csv_row()` |
| Processor registry | سجل المعالجات | Thread-safe named registry of processor classes, plus entry-point plugin discovery. | `ProcessorRegistry`, `ProcessorFactory` |
| Entry point | نقطة دخول | The packaging hook (`aranorm.processors` group) letting third-party packages ship AraNorm plugins. | `discover_report()`, CLI `plugins` |
| Resource limits | حدود الموارد | The defensive caps: text length, batch size, workers, null-byte rejection. | `ResourceLimits`, [Security guide](security.md) |
| Cancellation token | رمز الإلغاء | Thread-safe cooperative stop signal observed between batch items. | `CancellationToken`, `ProcessingCancelledError` |
| Batch failure policy | سياسة فشل الدفعة | fail_fast / collect / skip semantics for item failures. | `BatchProcessingPolicy`, `on_error` callback |
| Pipeline runtime | زمن تشغيل الخط | The long-lived service boundary owning the published snapshot, hot reload, and health checks. | `PipelineRuntime`, [Deployment](deployment.md) |
| Pipeline spec | مواصفات الخط | Versioned, fingerprint-verified JSON description of a pipeline for reproducible deployment. | `PipelineSpec`, CLI `spec` |
| Configuration fingerprint | بصمة الإعداد | Canonical SHA-256 of a configuration — identifies settings, never content. | `configuration_fingerprint()` |
| Streaming session | جلسة معالجة تدفقية | Resumable file-to-file processing with atomic checkpoints and lock protection. | `StreamingSession`, [Streaming](streaming.md) |
| Checkpoint | نقطة تفتيش | The durable progress marker (schema version, cursors, source hash) enabling crash-safe resume. | `StreamCheckpoint`, CLI `stream status` |
| Metrics | القياسات | Counters and timings for processed items — never the source text itself. | `ProcessingMetrics`, `metrics_snapshot()` |
| Idempotence | العودية الصامتة | The invariant that normalizing an already-normalized text changes nothing. | `test_property_based.py`, `test_idempotence` |
| Redundancy | الحشو الزائد | Sentence-level padding and redundancy in text. | `RedundancyProcessor` |
| Platform normalizers | مطبعات المنصات | Preset cleaning bundles tailored to Twitter/X, WhatsApp, and chat text. | `TwitterNormalizer`, `WhatsAppNormalizer`, `ChatNormalizer` |
| Property-based testing | الاختبار بالخصائص | Generating hundreds of arbitrary inputs to prove invariants, via Hypothesis. | [Testing guide](testing.md) |
| Zero-dependency core | نواة بلا تبعيات | The entire standard preset works with no third-party packages installed. | `dependencies = []` in `pyproject.toml` |
| Token-based CI publishing | النشر بالتوكن في CI | Publishing to PyPI from `release.yml` with a project-scoped API token stored as an encrypted GitHub Actions secret. | `release.yml`, [Security guide](security.md) |

## Operations & tooling

Everything around the pipeline: batching, caching, exporting, serving, and observing. These terms appear across the [CLI](cli.md), [Deployment](deployment.md), and [Performance](performance.md) guides.

| Term | Arabic | Definition | In AraNorm |
|---|---|---|---|
| Batch processing | المعالجة الدفعية | Processing many texts in one call, sequentially or with a thread pool. | `process_batch(texts, n_workers=…)` |
| Workers | العمال | Threads used by the parallel batch path (bounded by `max_workers`). | `n_workers` / `--workers` |
| Streaming iteration | التكرار التدفق | Constant-memory generator over inputs, batch by batch. | `process_iter(texts, batch_size=…)` |
| Retry policy | سياسة إعادة المحاولة | Bounded per-item retries for batch failures, with a machine-readable report. | `BatchRetryPolicy`, `process_batch_retry()`, CLI `--retry` |
| Progress callbacks | ردود التقدم | Lifecycle hooks (on_start / on_item / on_finish) for progress UIs. | `ProgressCallbackProtocol` |
| Normalization cache | ذاكرة التطبيع | LRU memoization of pipeline results for repeated inputs. | `NormalizationCache` in `utils/cache.py` |
| Batch exporter | مصدّر الدفعات | Writing results to CSV (utf-8-sig), JSON, or JSONL. | `BatchExporter` in `utils/exporters.py` |
| Benchmark | المعيار القياسي | Throughput measurement of the presets. | `make benchmark`, `scripts/benchmark.py` |
| HTTP service | خدمة HTTP | The opt-in standard-library server exposing /v1/normalize, /v1/batch. | `aranorm.server`, CLI `serve`, [Server](server.md) |
| Liveness / readiness | الحيوية / الجاهزية | Health endpoints distinguishing process-up from pipeline-ready. | `GET /health/live`, `GET /health/ready` |
| Hot reload | إعادة التحميل الحي | Watching a config/spec file and atomically publishing new pipeline snapshots. | `ConfigReloadWatcher`, `--reload-interval` |
| Generation | الجيل | Monotonic counter of pipeline snapshot publications. | `PipelineRuntime.generation` |
| Steps trace | أثر الخطوات | Opt-in (step, action) recording of exactly what the pipeline did. | `emit_steps_trace`, `steps_trace()` |
| CLI | واجهة السطر | The `aranorm` command with 48 sub-commands mirroring the Python API. | [CLI guide](cli.md) |
| Preset describe | وصف الإعداد | Versioned metadata describing a preset's configuration. | `describe_operational()`, CLI `describe` |
| Installed smoke | اختبار التثبيت | Building and probing the wheel + sdist in isolation before release. | `test_installed_smoke.py`, [Testing guide](testing.md) |
| Quality gate | بوابة الجودة | The format-check + lint + type-check + test sequence every PR must pass. | `make verify`, [Developer guide](development.md) |

---

## Where to go next

- **[Getting started](getting-started.md)** — see the concepts above in action
- **[Configuration](configuration.md)** — the exact meaning of every flag mentioned in the *In AraNorm* column
- **[Processors](processors.md)** and **[Stop words](stopwords.md)** — deep dives on the two biggest term families
- **[Analysis Toolkit](analysis.md)** — the rhetorical and analytical vocabulary, with runnable examples
- **[API](api.md)** — the full programmatic surface behind these names
- **[Troubleshooting](troubleshooting.md)** and **[FAQ](faq.md)** — when a term above starts throwing errors at you
