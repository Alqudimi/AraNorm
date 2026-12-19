# Cookbook: Recipes for Every Scenario

**AraNorm v1.27.0** — the copy-paste recipe book. Every recipe is verified against the library source: a one-line "when to use", a runnable block, and a `# →` comment showing representative output. Deeper theory lives in the linked guides.

**Contents:** [1 Quick](#1-quick-recipes) · [2 Presets](#2-presets) · [3 Stop words](#3-stop-words) · [4 Dialects & Arabizi](#4-dialects--arabizi) · [5 Analysis](#5-text-analysis) · [6 Streaming](#6-streaming) · [7 Batch & scale](#7-batch--scale) · [8 Export](#8-exporting--reporting) · [9 Performance](#9-performance) · [10 Customization](#10-customization) · [11 Errors](#11-error-handling) · [12 Edge cases](#12-edge-cases) · [13 Integrations](#13-integrations) · [14 CLI](#14-cli-one-liners)
## 1. Quick recipes
### 1.1 Install AraNorm
The entire core library works with zero third-party dependencies.
```bash
pip install aranorm
# → successfully installed aranorm-1.27.0
```
### 1.2 Normalize one text — the one-call way (since 1.25.0)
The shortest hello world: one import, one call, clean text out.
```python
from aranorm import normalize
print(normalize("أَهـــلاً وَسَهْلاً بِكُم فِي مَرَّاكُش"))  # → اهلا وسهلا بكم في مراكش
```
### 1.3 Normalize one text — the pipeline way
When you will process thousands of texts with the same config, build the pipeline once.
```python
from aranorm import ArabicNormalizationPipeline
pipeline = ArabicNormalizationPipeline()  # standard preset
print(pipeline.process("أَهـــلاً وَسَهْلاً بِكُم فِي مَرَّاكُش").normalized_text)  # → اهلا وسهلا بكم في مراكش
```
### 1.4 Normalize a batch
Reuse one pipeline for thousands of texts; order is preserved.
```python
from aranorm import ArabicNormalizationPipeline
results = ArabicNormalizationPipeline().process_batch(
    ["شلونك اليوم؟", "إزيك عامل إيه؟", "كيف حالك؟"])
print([r.normalized_text for r in results])  # → ['شلونك اليوم?', 'ازيك عامل ايه?', 'كيف حالك?']
```
### 1.5 Detect the dialect
Every normalization call also classifies into one of ten labels (EGY, GLF, LEV, IRQ, NOR, TUN, YEM, SDN, MTN, MSA) — reachable from the one-call surface via `normalize_detailed`.
```python
from aranorm import normalize_detailed
result = normalize_detailed("شلونك وايد زين اليوم")
print(result.dialect, result.dialect_confidence)  # → GLF 0.95
```
### 1.6 Extract keywords
Stop-word-aware term-frequency keywords — no model downloads.
```python
from aranorm.analysis import KeywordExtractor
print(KeywordExtractor(top_n=3).extract(
    "الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات").top_keywords)
# → ['الاقتصاد', 'تحولات', 'جذرية']
```
## 2. Presets
Exactly four built-in presets; each bundles boolean flags of `PipelineConfig` (every field in [Configuration](configuration.md)).
### 2.1 `light` — orthography only, nothing removed
When you only want spelling unification and must never lose content — legal text, archives, golden datasets.
```python
from aranorm import ArabicNormalizationPipeline
print(ArabicNormalizationPipeline.from_preset("light")
      .process("اَلْعَرَبيّةُ <b>جميلة</b>").normalized_text)
# → العربية <b>جميلة</b>   (URLs, emails, HTML are all kept)
```
### 2.2 `standard` — the balanced default
General purpose: news, documents, web pages. Cleans URLs/emails/HTML and normalizes everything else.
```python
from aranorm import ArabicNormalizationPipeline
result = ArabicNormalizationPipeline.from_preset("standard").process(
    "اَلْعَرَبيّةُ الفُصْحى <b>جميلة</b> http://x.co")
print(result.normalized_text, result.dialect)  # → العربية الفصحي جميلة MSA
```
### 2.3 `deep` — maximum cleaning for search & dedup
Adds `normalize_repeated_chars` so expressive elongations collapse — ideal before indexing or dedup.
```python
from aranorm import ArabicNormalizationPipeline
print(ArabicNormalizationPipeline.from_preset("deep")
      .process("هذا الموضوووع جمييييل جداااا").normalized_text)
# → هذا الموضووع جمييل جداا
```
### 2.4 `social_media` — X/WhatsApp/Instagram noise
Removes mentions and emojis, collapses repeats, and auto-enables a stop-words pass stripping filler, internet slang, and Arabizi tokens.
```python
from aranorm import ArabicNormalizationPipeline
result = ArabicNormalizationPipeline.from_preset("social_media").process(
    "شفت المباراة 😂😂 https://x.co/goal @user99 الحين 2na mabsot")
print(result.normalized_text)      # → شفت المباراة الحين 2na mabsot
print(result.stop_words_removed)   # → شفت المباراة mabsot  ("2na" was an Arabizi stop word)
print(result.stop_words_found)     # → {'2na', 'الحين'}
```
### 2.5 Override preset flags
Explicit constructor arguments always win over preset defaults; `merge()` remains the field-aware choice for dictionary-driven overrides.
```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
# explicit flag beats the preset — even flags the preset owns (since 1.16.0)
social = PipelineConfig(preset="social_media", clean_emojis=False)
print(ArabicNormalizationPipeline(social).process("مبروك الفوز 🎉🎉🎉").normalized_text)  # → مبروك الفوز 🎉🎉
# untouched flags keep the preset profile (deep doesn't touch taa-marbuta)
deep = PipelineConfig(preset="deep", normalize_taa_marbuta=True)
print(ArabicNormalizationPipeline(deep).process("مدرسة كبيرة").normalized_text)  # → مدرسه كبيره
# merge() still ideal for config-dict-driven, nested-aware overrides
merged = PipelineConfig(preset="social_media").merge({"clean_emojis": False})
print(ArabicNormalizationPipeline(merged).process("مبروك الفوز 🎉🎉🎉").normalized_text)  # → مبروك الفوز 🎉🎉
```
## 3. Stop words
The stage activates whenever `PipelineConfig.stop_words_config` is set. Four modes (`remove`, `extract`, `highlight`, `count`) × four scopes (`universal`, `msa_only`, `dialect_aware`, `custom`). Full engine in [Stop Words](stopwords.md).
### 3.1 Remove universal stop words — with stats
The default recipe for ML feature preparation (MSA + all dialects, 2,295 words).
```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig, StopWordsConfig
config = PipelineConfig(preset="standard",
                        stop_words_config=StopWordsConfig(mode="remove", scope="universal"))
result = ArabicNormalizationPipeline(config).process("أنا ذهبت إلى السوق لكي أشتري بعض الفواكه")
print(result.stop_words_removed)      # → ذهبت السوق اشتري الفواكه
print(result.stop_words_stats)        # → {'count': 4, 'total_tokens': 8, 'percentage': 50.0, ...}
print(result.stop_words_by_category)  # → {'other': ['انا', 'الي', 'بعض'], 'conjunctions': ['لكي']}
# MSA only instead? StopWordsConfig(mode="remove", scope="msa_only") — dialect words survive
```
### 3.2 Dialect-aware removal
MSA plus the regional lists you name; per-dialect attribution comes back on the result.
```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig, StopWordsConfig
config = PipelineConfig(preset="standard", stop_words_config=StopWordsConfig(
    mode="remove", scope="dialect_aware", dialects=frozenset({"EGY", "GLF"})))
result = ArabicNormalizationPipeline(config).process("أنا عايز أروح السوق دلوقتي وأشتري وايد حاجات")
print(result.stop_words_removed)     # → عايز اروح واشتري حاجات
print(result.stop_words_by_dialect)  # → {'EGY': [...], 'GLF': [...]} — per-dialect attribution (order varies)
```
### 3.3 Custom list + never-remove list
`custom_stop_words` adds exact-token matches; `excluded_stop_words` protects words from every active list.
```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig, StopWordsConfig
config = PipelineConfig(preset="standard", stop_words_config=StopWordsConfig(
    mode="remove", scope="custom", custom_stop_words=frozenset({"موضوع", "نص"})))
result = ArabicNormalizationPipeline(config).process("هذا النص يتحدث عن موضوع مهم")
print(result.stop_words_removed)  # → هذا النص يتحدث عن مهم   (bare "موضوع" matched; "النص" keeps its article)
# protect = StopWordsConfig(scope="universal", excluded_stop_words=frozenset({"في", "إلى"}))
```
### 3.4 Keep negation, drop the rest
`preserve_negation=True` (the default) keeps لا/لم/لن so "لم يذهب" keeps its meaning.
```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig, StopWordsConfig
def pipeline(preserve: bool):
    cfg = StopWordsConfig(mode="remove", scope="universal", preserve_negation=preserve)
    return ArabicNormalizationPipeline(PipelineConfig(preset="standard", stop_words_config=cfg))
print(pipeline(True).process("لم يذهب إلى السوق").stop_words_removed)   # → لم يذهب السوق
print(pipeline(False).process("لم يذهب إلى السوق").stop_words_removed)  # → يذهب السوق
```
### 3.5 Filler, internet, Arabizi, and digit tokens
Extra removal switches layered on the chosen scope (`remove_filler=True` is the default).
```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig, StopWordsConfig
config = PipelineConfig(preset="standard", stop_words_config=StopWordsConfig(
    mode="remove", scope="universal", remove_arabizi=True, remove_internet=True))
result = ArabicNormalizationPipeline(config).process("yalla 2na www lol رايح للسوق الحين")
print(result.stop_words_removed)  # → yalla رايح للسوق
# Arabizi tokens alone: ArabiziStopProcessor().process("2na 3ndi 7aga") → '3ndi 7aga'
```
### 3.6 Highlight / extract / count modes
The pipeline's `stop_words_removed` field always shows the removal view; to see a mode's own output use the processor directly.
```python
from aranorm import StopWordsConfig
from aranorm.processors import StopWordsProcessor
text = "أنا ذهبت إلى السوق لكي أشتري الفواكه"
print(StopWordsProcessor(config=StopWordsConfig(mode="highlight")).process_detailed(text).processed_text)  # → [[أنا]] ذهبت [[إلى]] [[السوق]] [[لكي]] أشتري الفواكه
print(StopWordsProcessor(config=StopWordsConfig(mode="extract")).process_detailed(text).processed_text)  # → أنا إلى السوق لكي
```
### 3.7 Domain stop words (legal, medical, news, religious)
High-frequency domain boilerplate is noise *in its domain* — `DomainStopProcessor` strips it on top of (or instead of) the universal list.
```python
from aranorm.processors import DomainStopProcessor
proc = DomainStopProcessor(domains=["legal"], include_universal=False)
print(proc.process("وفقاً للمادة الثانية يُعد ذلك باطلاً"))  # → للمادة الثانية يُعد ذلك باطلاً
```
### 3.8 Stop phrases and context-aware removal
Multi-word stop expressions (في الحقيقة، بصراحة…) and context-sensitive stop-word removal.
```python
from aranorm.processors import ContextAwareProcessor, PhraseStopProcessor
print(PhraseStopProcessor().process("هذا في الحقيقة رأيي"))  # → هذا رأيي
print(ContextAwareProcessor().process("لم يذهب إلى السوق لكن لا أستطيع"))  # → لم يذهب السوق لا أستطيع   (true negations kept, idiomatic "لا" dropped)
```
### 3.9 Query the registry directly
`StopWordsRegistry` exposes every list — counts, categories, dialect sets, and runtime additions.
```python
from aranorm import StopWordsRegistry
registry = StopWordsRegistry()
print(registry.get_stats()["total_universal"], sorted(registry.get_all_dialects())[:3])  # → 2295 ['EGY', 'GLF', 'IRQ']
registry.add_custom({"كلمة"})  # extend the universal list at runtime
```
## 4. Dialects & Arabizi
Detection is built into every `process()` call; conversion to CODA/MSA is a config flag. See [Processors](processors.md).
### 4.1 Detect with the pipeline
`result.dialect`, `result.dialect_confidence`, and the `is_msa` property are always populated.
```python
from aranorm import ArabicNormalizationPipeline
result = ArabicNormalizationPipeline().process("إزيك عامل إيه النهاردة؟")
print(result.dialect, round(result.dialect_confidence, 2), result.is_msa)  # → EGY 0.69 False
```
### 4.2 Detect with the dedicated identifier
Same engine, standalone — restrict the label set with `supported_dialects`.
```python
from aranorm.stages.dialect_id import DialectIdentifier
identification = DialectIdentifier().identify("شو بتعمل هلق يا صاحبي؟")
print(identification.dialect_label, identification.confidence_score)  # → LEV 0.85
```
### 4.3 Model-based detection (CAMeL Tools, optional)
>90% accuracy on MADAR — requires `pip install "aranorm[camel]"`.
```python
from aranorm import IntegrationUnavailableError
from aranorm.stages.dialect_id import DialectIdentifier
try:
    identification = DialectIdentifier(use_camel_tools=True).identify("شلونكم اليوم؟")
except IntegrationUnavailableError:
    print("pip install 'aranorm[camel]' for model-based identification")
```
### 4.4 Convert dialect → CODA or MSA
`dialect_target="msa"` (or `"coda"`) maps dialect words toward the target; output lands in `result.msa_text` / `result.coda_text`.
```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
msa = ArabicNormalizationPipeline(PipelineConfig(preset="standard", dialect_target="msa"))
print(msa.process("شلونك وايد زين اليوم").msa_text)   # → كيف حالك كثير جيد اليوم
coda = ArabicNormalizationPipeline(PipelineConfig(preset="standard", dialect_target="coda"))
print(coda.process("شلونك وايد زين اليوم").coda_text)  # → شلونك وايد زين اليوم (CODA keeps dialect forms, standardized)
```
### 4.5 Arabizi → Arabic script
`handle_arabizi=True` transliterates digit-and-Latin Arabizi (2=ء, 3=ع, 7=ح, 5=خ …).
```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard", handle_arabizi=True))
print(pipeline.process("7abibi 3ndi 5bar 7lew").normalized_text)  # → حابيبي عندي خبار حليو
```
## 5. Text analysis
One runnable recipe per analyzer. Every analyzer also has `analyze_batch(texts)`; most results have `to_dict()` / `to_json()`. Full theory in [Analysis](analysis.md).
### 5.1 Sentiment with negation (SentimentAnalyzer)
Lexicon polarity −1…+1 with a negation window that flips following tokens.
```python
from aranorm.analysis import SentimentAnalyzer
result = SentimentAnalyzer().analyze("هذا الفيلم ليس جيد")
print(result.label, round(result.score, 2), result.negated_words)  # → negative -0.56 ['جيد']
```
### 5.2 Which emotion? (EmotionAnalyzer)
Eight Plutchik-style buckets: joy, sadness, anger, fear, surprise, disgust, trust, hope.
```python
from aranorm.analysis import analyze_emotions
result = analyze_emotions("حضرت فرحة كبيرة ونجاح رائع")
print(result.dominant_emotion, round(result.confidence, 2))  # → joy 1.0
```
### 5.3 Readability score (ArabicReadabilityAnalyzer)
0–100 Flesch-inspired Arabic score — higher is easier.
```python
from aranorm.analysis import ArabicReadabilityAnalyzer
result = ArabicReadabilityAnalyzer().analyze("الكتاب جيد. أحببته كثيراً.")
print(result.readability_label, round(result.score, 1))  # → easy 70.5
```
### 5.4 Morphological complexity (ComplexityAnalyzer)
Word-length and clitic-fusion profile — a quick difficulty proxy.
```python
from aranorm.analysis import analyze_complexity
result = analyze_complexity("وبالرغم من الصعوبات، استطاعت المؤسسات تحقيق أهدافها")
print(result.label, round(result.avg_word_length, 1))  # → complex 6.3
```
### 5.5 Vocabulary frequency & diversity (WordFrequencyProfiler)
Ranked frequency table, length-robust TTR variants, and a fitted Zipf exponent.
```python
from aranorm.analysis import WordFrequencyProfiler
result = WordFrequencyProfiler(top_n=3).profile(
    "التعليم التعليم أساس النهضة، والتعليم يحتاج استثماراً كبيراً")
print(result.frequency_table[0].word, round(result.type_token_ratio, 2))  # → التعليم 0.88
```
### 5.6 Root derivation density (RootDensityAnalyzer)
How vocabulary spreads over trilateral roots — classical prose clusters, technical prose spreads.
```python
from aranorm.analysis import analyze_root_density
result = analyze_root_density("الكاتب كتب كتاباً عن الكتابة، والقارئ يقرأ قراءة متأنية")
print(result.unique_roots, result.top_root, result.label)  # → 4 {'root': 'كتب', 'frequency': 2} root_rich
```
### 5.7 Text coherence (CoherenceAnalyzer)
Four weighted axes — lexical chains, connectors, topic consistency, sentence balance → 0–1.
```python
from aranorm.analysis import analyze_coherence
result = analyze_coherence(
    "افتتح الاجتماع رئيس اللجنة التحضيرية. ثم ناقش الاجتماع تقرير اللجنة المالي. "
    "لذلك اعتمد الاجتماع توصيات اللجنة النهائية.")
print(result.label, round(result.score, 2))  # → moderate 0.6
```
### 5.8 Anaphora & cohesion (AnaphoraAnalyzer)
Attached/independent pronouns, demonstratives, relative references, lexical rementions.
```python
from aranorm.analysis import analyze_anaphora
result = analyze_anaphora("كتب محمد رسالته، وأرسلها إلى صديقه الذي ساعده.")
print(result.label, result.attached_pronoun_count)  # → moderate 4
```
### 5.9 Rhetorical questions (RhetoricalQuestionAnalyzer)
Inversion forms (أليس…), direct interrogatives, and rhetorical markers.
```python
from aranorm.analysis import analyze_rquestions
result = analyze_rquestions("أليس الوقت قد حان؟ أليست الحقيقة واضحة؟")
print(result.inversion_questions, result.label)  # → 2 interrogative-rich
```
### 5.10 Prosody & sajʿ (RhythmAnalyzer)
Rhymed clause endings, parallel balance, repetition density, poetic line ratio.
```python
from aranorm.analysis import analyze_rhythm
result = analyze_rhythm("فأما اليتيم فلا تقهر، وأما السائل فلا تنهر")
print(result.label, round(result.rhythm_index, 2))  # → rhythmic 0.5
```
### 5.11 Rhetorical figures (FigurateAnalyzer)
Simile (tashbīh), antithesis (ṭibāq), synonymy (tarāduf), repetition (takrīr).
```python
from aranorm.analysis import analyze_figurative
result = analyze_figurative("الطفل بكى كالغيث، والعلم نور والحياة ظلام لمن هجره")
print(result.label, result.simile_count, result.tibaq_count)  # → moderate 1 1
```
### 5.12 Wordplay & jinās (WordPlayAnalyzer)
Near-homophone pairs, perfect jinās, sajʿ runs, and puns.
```python
from aranorm.analysis import analyze_wordplay
result = analyze_wordplay("العلم يبني صاحبه، والعمل يرفع صاحبه")
print(result.label, result.tamm_pairs)  # → moderate [('العلم', 'والعمل')]
```
### 5.13 Antonym pairs (ContrastAnalyzer)
158 built-in antonym pairs — the classical ṭibāq/taḍād figures.
```python
from aranorm.analysis import analyze_contrast
result = analyze_contrast("يأخذ الخير من الحياة ويرفض الشر، يفرح بالنهار ويتأمل الليل")
print(result.label, round(result.contrast_density, 3))  # → contrastive 0.4
```
### 5.14 Fillers & repetition (FillerAnalyzer)
Discourse padding (في الحقيقة، بصراحة…) and defective immediate repetition.
```python
from aranorm.analysis import analyze_fillers
result = analyze_fillers("في الحقيقة الأمر صعب صعب جداً في الواقع")
print(result.label, result.filler_count, result.repetition_count)  # → filler_heavy 3 1
```
### 5.15 Keywords with TF or TF-IDF (KeywordExtractor)
Plain TF by default; pass `reference_corpus` to switch to TF-IDF.
```python
from aranorm.analysis import KeywordExtractor
print(KeywordExtractor(top_n=5).extract(
    "الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات").top_keywords)
# → ['الاقتصاد', 'تحولات', 'جذرية', 'الأزمات', 'يشهد']
```
### 5.16 Extractive summarization (ArabicTextSummarizer)
TF-IDF sentence scoring with a position bonus mirroring Arabic news conventions.
```python
from aranorm.analysis import ArabicTextSummarizer
article = ("أعلن الرئيس عن خطة اقتصادية شاملة تستهدف تطوير البنية التحتية. "
           "وتشمل الخطة الاستثمار في قطاعات التعليم والصحة والتكنولوجيا. "
           "يذكر أن الخطة واجهت انتقادات من بعض الخبراء الاقتصاديين.")
result = ArabicTextSummarizer(max_sentences=1).summarize(article)
print(result.summary_text[:45], "| compression", round(result.compression_ratio, 2))  # → أعلن الرئيس عن خطة اقتصادية شاملة تستهدف | compression 0.37
```
### 5.17 Named entities (EntityAnalyzer)
Rule-based NER over six classes — person, location, organization, money, date, phone — with offsets.
```python
from aranorm.analysis import EntityAnalyzer
result = EntityAnalyzer().analyze(
    "قال الدكتور أحمد حسن إن شركة أرامكو ستستثمر 5 مليارات ريال في الرياض عام 2025.")
print(result.entity_count, [(e.entity_type, e.text) for e in result.entities])  # → 4 [('person', 'أحمد حسن'), ('organization', 'أرامكو'), ('money', '5'), ('location', 'الرياض')]
```
### 5.18 Topic classification (TopicClassifier)
Thirteen seeded lexicons (news, legal, medical, sport, technology…) plus runtime `add_terms`.
```python
from aranorm.analysis import TopicClassifier
result = TopicClassifier().classify("المحامي حضر جلسة المحكمة بعد الاطلاع على القانون")
print(result.primary_topic, round(result.confidence, 2))  # → legal 1.0
```
### 5.19 Numeric expressions (NumericAnalyzer)
Digits, percentages, currencies, ordinals, times — and the mixed-digit-system trap.
```python
from aranorm.analysis import analyze_numeric
result = analyze_numeric("بلغت الأرباح 1.5 مليون دولار أي ٢٥٪ من الإيرادات منذ 2010")
print(result.digit_system_mix, result.currency_count, result.percentage_count)  # → True 1 1
```
### 5.20 Idioms & fixed expressions (IdiomAnalyzer)
35 built-in expressions with spelling variants, tagged by category; protects idioms from aggressive normalization.
```python
from aranorm.analysis import IdiomAnalyzer
result = IdiomAnalyzer().analyze("انشاء الله سنتقابل مرة أخرى على أي حال")
print(result.idiom_count, result.unique_idioms)  # → 3 [...] — إن شاء الله، مرة أخرى، على أي حال (order varies)
```
### 5.21 Loanwords & Latin fragments (LoanwordAnalyzer)
Arabicised loans (تلفزيون، باص…) plus raw Latin tokens and a combined density.
```python
from aranorm.analysis import analyze_loanwords
result = analyze_loanwords("شاهدت المباراة في تلفزيون قديم ثم ركبت باص وفتحت الـ laptop")
print(result.loanword_count, result.latin_count, result.label)  # → 2 1 mixed
```
### 5.22 Quotation environments (QuotationAnalyzer)
Quoted spans («…», "…"), reporting verbs, and the quoted fraction of the text.
```python
from aranorm.analysis import analyze_quotations
result = analyze_quotations('قال المتحدث: «سنعلن عن النتائج قريباً»، وأضاف أن "التأخير غير مبرر".')
print(result.label, result.quotation_types)  # → quoted {'standard_quotes': 1, 'angle_quotes': 1}
```
### 5.23 Clitic decomposition (PronounAnalyzer)
Splits one token into prefix / stem / suffix segments — note it takes a **token**, not a text.
```python
from aranorm.analysis import PronounAnalyzer
result = PronounAnalyzer().analyze("وكتابهم")
print(result.prefixes, result.stem, result.suffixes, result.has_pronoun)  # → ['و'] كتاب ['هم'] True
```
### 5.24 Spelling report (SpellingAnalyzer)
Deterministic hamza/alef/typo corrections with per-word diagnostics; idiom spans are excluded by default.
```python
from aranorm.analysis import analyze_spelling
report = analyze_spelling("مسئول الاعلان عن الحدث الاهمية سيتولى المهام")
print(report.spelling_issues_found, round(report.correct_ratio, 2))  # → 3 0.57
print([(c.word, c.replacement) for c in report.corrections])  # → [('الاعلان', 'الإعلان'), ('الاهمية', 'الأهمية'), ('مسئول', 'مسؤول')]
```
### 5.25 Composite quality score (QualityScoreAnalyzer)
Eight weighted components → one 0–100 score with issues and suggestions.
```python
from aranorm.analysis import analyze_quality
result = analyze_quality("هذا تقرير رسمي واضح، يعرض النتائج بدقة ويختم بتوصيات محددة.")
print(round(result.score, 1), result.label)  # → 84.1 good
```
### 5.26 Full linguistic breakdown (TextAnalyzer)
The workhorse: 27 fields of counts, ratios, frequencies, complexity, and a dialect hint.
```python
from aranorm.analysis import TextAnalyzer
result = TextAnalyzer().analyze("أنا والله سعيد جداً بهذا النتيجة الرائعة")
print(result.content_words, result.estimated_complexity, result.dialect_hint)  # → ['سعيد', 'جدا', 'النتيجة', 'الرائعة'] moderate None
```
### 5.27 Style / register (StyleAnalyzer)
Signed index: formal markers push it up; colloquial and digital signals push it down.
```python
from aranorm.analysis import analyze_style
formal = analyze_style("علاوة على ذلك فإن النتائج مؤكدة، حيثما نظرت، لذا كي نستنتج")
casual = analyze_style("يلا حبيبي شو الجديد 😍👍")
print(formal.label, "|", casual.label)  # → formal | informal
```
### 5.28 Compare two texts (TextComparator)
Four similarity dimensions folded into one score with a verbal verdict.
```python
from aranorm.analysis import TextComparator
result = TextComparator().compare(
    "أنا أحب اللغة العربية وأدرسها كل يوم", "أنا أعشق اللغة العربية وأتعلمها باستمرار")
print(round(result.overall_similarity, 2), result.verdict)  # → 0.37 somewhat_similar
```
### 5.29 All-pairs similarity (TextSimilarityMatrix)
Runs the comparator over every pair and ranks the closest ones — dedup at corpus scale.
```python
from aranorm.analysis import TextSimilarityMatrix
texts = ["أعلنت الوزارة عن خطة إسكانية جديدة", "الخطة الإسكانية أعلنت عنها الوزارة",
         "فاز الفريق بالبطولة بعد مباراة قوية"]
result = TextSimilarityMatrix().analyze(texts)
print(result.closest[0].index_a, result.closest[0].index_b, round(result.closest[0].similarity, 2))  # → 0 1 0.35
```
### 5.30 Diff what normalization changed (TextDiffReport)
Token-level audit between the original and the pipeline output.
```python
from aranorm import ArabicNormalizationPipeline
from aranorm.analysis import TextDiffReport
original = "مسئول الاعلان سيتولى المهام"
audit = TextDiffReport.from_normalization(original, ArabicNormalizationPipeline().process(original))
print(audit.changed_count, [t.op for t in audit.diff if t.op != "equal"])  # → 2 ['replace', 'replace']
```
### 5.31 Corpus-level statistics (CorpusAnalyzer)
Aggregates stop-word/content-word statistics, document frequencies, and pairwise overlap; `CorpusStopWordsBuilder` mines the same corpus for domain stop words to feed into `custom_stop_words`.
```python
from aranorm.analysis import CorpusAnalyzer, CorpusStopWordsBuilder
corpus = ["أعلنت الوزارة عن نتائج الامتحانات اليوم",
          "أعلنت الشركة عن نتائج الأعمال الربعية",
          "ناقش المجلس نتائج اللجنة أمس"]
analyzer = CorpusAnalyzer(top_n=5)
print(analyzer.analyze(corpus).top_content_words)           # → [('نتائج', 3), ('أعلنت', 2), ('الوزارة', 1), ...]
print(analyzer.overlap_analysis(corpus).most_similar_pair)  # → (0, 1, 0.2857)
print(CorpusStopWordsBuilder(min_doc_frequency=2, top_n=5).build(corpus + corpus).extracted_stop_words)
# → frozenset({'أعلنت', 'عن', 'اليوم', 'الامتحانات', 'الوزارة'})  (set order varies)
```
### 5.32 Corpus health report (BatchAnalyzer)
Language distribution, quality bands, spelling totals, and recommendations in one call.
```python
from aranorm.analysis import analyze_batch
report = analyze_batch([
    "أعلنت الشركة عن أرباح قياسية هذا الربع بفضل نمو المبيعات.",
    "شو هالزحمة بالشارع اليوم، مو معقول!",
    "The quarterly report is attached."])
print(report.summary())  # → Corpus: 3 text(s), 21 words, avg quality 82.6/100 (0 spelling issue(s)).
print(report.quality_distribution.to_dict(), report.language_distribution)  # → {'excellent': 0, 'good': 3, 'fair': 0, 'poor': 0} {'arabic': 2, 'latin': 1}
```
### 5.33 One-pass, 22-axis profile (AnalysisProfiler)
Every analyzer above in a single call, plus cross-signal insights.
```python
from aranorm.analysis import profile_text
profile = profile_text("أليس العلم نوراً يهدي العقول؟ نعم، والجهل ظلام يعمي البصائر.")
print(len(profile.axes), profile.axes["rquestions"]["label"], len(profile.insights))  # → 22 interrogative-rich 5
```
## 6. Streaming
Million-line files: constant memory, JSONL output, atomic checkpoints. Details in [Streaming](streaming.md).
### 6.1 Run a resumable session
One text per line in, JSONL out, checkpoint after every committed chunk.
```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig, StreamingSession
session = StreamingSession(
    ArabicNormalizationPipeline(PipelineConfig(preset="standard")),
    source_path="corpus.txt",        # UTF-8, one text per line
    output_path="normalized.jsonl", checkpoint_path="checkpoint.json",
    batch_size=64,                   # commit a checkpoint every 64 items
    n_workers=4, lock_enabled=True)  # refuse a second writer on this session
report = session.run(resume=True)
print(report.processed_count, report.completed, report.resumed)  # → 5000 True False (for a 5,000-line source)
```
### 6.2 Inspect and resume a checkpoint
`StreamCheckpoint.load` tells you where a crashed run stopped; `run(resume=True)` continues from there — and refuses if the source file changed.
```python
from aranorm import StreamCheckpoint, fingerprint_file
checkpoint = StreamCheckpoint.load("checkpoint.json")
print(checkpoint.next_index, checkpoint.completed)  # → 5000 True (for a 5,000-line source)
print(fingerprint_file("corpus.txt")[:16])  # → 9f86d081884c7d65  (a mutated source raises StreamingSourceChangedError on resume)
```
## 7. Batch & scale
`process_batch`, `process_iter`, failure policies, retries, cancellation — contracts in [API](api.md).
### 7.1 Parallel batch with progress bar
`batch_size` bounds in-flight items; `n_workers` parallelizes with threads while order is preserved.
```python
from aranorm import ArabicNormalizationPipeline
from aranorm.utils import ConsoleProgressCallback
results = ArabicNormalizationPipeline().process_batch(
    texts, batch_size=64, n_workers=4,
    progress_callback=ConsoleProgressCallback(prefix="Normalizing", width=30))
print(len(results))  # → 100 — same as len(texts), order preserved (bar renders on stderr)
```
### 7.2 Streaming iteration — constant memory
`process_iter` consumes generators chunk by chunk; at most one chunk is ever in flight.
```python
from aranorm import ArabicNormalizationPipeline
def lines(path):
    with open(path, encoding="utf-8") as fh:
        yield from fh
for result in ArabicNormalizationPipeline().process_iter(lines("corpus.txt"), batch_size=100):
    ...  # write, index, or forward — never hold the whole corpus
```
### 7.3 Failure policies: skip, collect, fail_fast
Choose what happens when an item fails: drop it, gather all failures into one error, or abort immediately.
```python
from aranorm import ArabicNormalizationPipeline, BatchProcessingPolicy, BatchProcessingError
pipeline = ArabicNormalizationPipeline()
# skip: tolerate failures, keep the good results
results = pipeline.process_batch(["أهلا", None, "مرحبا"], policy=BatchProcessingPolicy(mode="skip"))
print(len(results))  # → 2   (the failing item was dropped, the rest kept)
# collect: process everything, then raise ONE error carrying all failures + partial results
try:
    pipeline.process_batch(["أهلا", None], policy=BatchProcessingPolicy(mode="collect"))
except BatchProcessingError as exc:
    print(exc.failed_indices, len(exc.results))  # → [1] 1
```
### 7.4 on_error fallback handler
Return a replacement string to retry an item, or `None` to skip it.
```python
from aranorm import ArabicNormalizationPipeline
def fallback(index, text, exc):
    return "نص بديل" if index == 1 else None
results = ArabicNormalizationPipeline().process_batch(["أهلا", None, "مرحبا"], on_error=fallback)
print([r.normalized_text for r in results])  # → ['اهلا', 'نص بديل', 'مرحبا']
```
### 7.5 Bounded retries
`process_batch_retry` collects failures, retries each item single-threaded, and reports the outcome.
```python
from aranorm import ArabicNormalizationPipeline, BatchRetryPolicy
report = ArabicNormalizationPipeline().process_batch_retry(
    texts, retry_policy=BatchRetryPolicy(max_retries=3, batch_size=64, n_workers=2))
print(len(report.results), report.failed_indices, report.retry_report["recovered_count"])
# → 100 [] 0 with clean input; on flaky input e.g. 997 [13] 1 — one item recovered, one failed for good
```
### 7.6 Cooperative cancellation
Cancel between items at safe boundaries — worker threads are never interrupted mid-processor.
```python
from aranorm import ArabicNormalizationPipeline, CancellationToken
from aranorm.exceptions import ProcessingCancelledError
token = CancellationToken()
# ...from another thread or a signal handler: token.cancel()
try:
    ArabicNormalizationPipeline().process_batch(texts, cancellation_token=token)
except ProcessingCancelledError:
    print("stopped cleanly")
```
### 7.7 Async processing
For FastAPI/aiohttp event loops — `process_async` runs in a thread executor; batch forms mirror the sync semantics.
```python
import asyncio
from aranorm import ArabicNormalizationPipeline
async def main():
    pipeline = ArabicNormalizationPipeline()
    result = await pipeline.process_async("مرحباً بالعالم")
    results = await pipeline.process_batch_async(["أهلا", "شلونك"])
    print(result.normalized_text, len(results))  # → مرحبا بالعالم 2

asyncio.run(main())
```
## 8. Exporting & reporting
### 8.1 Export a batch to CSV / JSON / JSONL — or strings
`BatchExporter` writes CSV as `utf-8-sig` so Excel renders Arabic correctly; the `*_string` variants stay in memory.
```python
from aranorm import ArabicNormalizationPipeline
from aranorm.utils import BatchExporter
results = ArabicNormalizationPipeline().process_batch(["أهلا وسهلا", "شلونك اليوم"])
exporter = BatchExporter(results)
exporter.to_csv("out.csv")        # Excel-friendly
exporter.to_json("out.json")      # one JSON array
exporter.to_jsonl("out.jsonl")    # one JSON object per line
print(exporter.to_csv_string().splitlines()[0])  # → original_text,normalized_text,dialect,dialect_confidence,applied_steps,stop_words_removed,stop_words_found
```
### 8.2 Serialize a single result
`to_dict` / `to_json` / `to_csv_row` on any `NormalizationResult` — for APIs, logs, or one-off exports.
```python
from aranorm import ArabicNormalizationPipeline
result = ArabicNormalizationPipeline().process("شلونك حبيبي؟")
print(result.to_dict()["dialect"])            # → GLF
print(result.to_json(indent=None)[:40])       # → {"original_text": "شلونك حبيبي؟", "norm
print(result.to_csv_row(["normalized_text", "dialect"]))  # → {'normalized_text': 'شلونك حبيبي?', 'dialect': 'GLF'}
```
### 8.3 Incremental export while streaming
`StreamingBatchExporter` writes results to an open file handle as batches complete — the engine inside `StreamingSession`.
```python
from aranorm.utils import StreamingBatchExporter
exporter = StreamingBatchExporter()
with open("out.jsonl", "w", encoding="utf-8") as fh:
    for chunk in chunks_of_texts:                    # your generator
        exporter.write_jsonl(pipeline.process_batch(chunk), fh)
        fh.flush()
```
### 8.4 Save / restore a pipeline snapshot
Freeze the exact configuration (and library version) for reproducible runs; `diff` shows what changed between snapshots.
```python
from aranorm import PipelineConfig
from aranorm.core.snapshot import PipelineSnapshot
snapshot = PipelineSnapshot(config=PipelineConfig(preset="deep").to_dict(),
                            metadata={"purpose": "nightly-index"})
snapshot.save("pipeline-snapshot.json")
print(PipelineSnapshot.load("pipeline-snapshot.json").aranorm_version)  # → 1.27.0
```
### 8.5 Operational metrics
Every pipeline records throughput counters; take an immutable snapshot for monitoring dashboards.
```python
from aranorm import ArabicNormalizationPipeline
pipeline = ArabicNormalizationPipeline()
pipeline.process("أهلا"); pipeline.process("شلونك")
print(pipeline.metrics_snapshot().to_dict())  # → {'total_items': 2, 'succeeded': 2, 'failed': 0, 'total_time_ms': ..., 'throughput_per_second': ...}
```
## 9. Performance
Practices and numbers in [Performance](performance.md).
### 9.1 Memoize repeated inputs (NormalizationCache)
Thread-safe LRU cache — social corpora are full of duplicates.
```python
from aranorm import ArabicNormalizationPipeline
from aranorm.utils import NormalizationCache
cache = NormalizationCache(ArabicNormalizationPipeline(), maxsize=10_000)
cache.process("شلونك؟")
cache.process("شلونك؟")   # cache hit — instant
print(cache.stats())  # → {'hits': 1, 'misses': 1, 'size': 1, 'maxsize': 10000, 'hit_rate': 0.5}
```
### 9.2 Normalize a very long document by chunks
`process_long_text` splits on a token budget, normalizes each chunk, and merges into one result.
```python
from aranorm import ArabicNormalizationPipeline
result = ArabicNormalizationPipeline().process_long_text("مرحبا بالعالم. " * 200, max_chunk_tokens=64)
print(len(result.normalized_text.split()))  # → 400
```
### 9.3 Chunk manually with overlap
`chunk_text` when you need the raw chunks; `TextChunker` adds char offsets and sentence-aware splitting.
```python
from aranorm.utils import chunk_text
chunks = chunk_text("جملة أولى. جملة ثانية. " * 40, max_tokens=20, overlap_tokens=4)
print(len(chunks))  # → 10
```
### 9.4 Progress callbacks
Implement `on_start` / `on_item` / `on_finish`, or use the built-ins.
```python
from aranorm.utils import ConsoleProgressCallback, NoOpProgressCallback, TqdmProgressCallback
bar = ConsoleProgressCallback(prefix="demo", width=20)  # dependency-free ASCII bar
tqdm_bar = TqdmProgressCallback()                       # requires tqdm
noop = NoOpProgressCallback()                           # explicit no-op
```
### 9.5 Pick the cheapest preset that works
Fewer processors means more texts per second — measure with your own data, don't guess.
```python
import time
from aranorm import ArabicNormalizationPipeline
for preset in ("light", "standard", "deep", "social_media"):
    pipeline = ArabicNormalizationPipeline.from_preset(preset)
    t0 = time.perf_counter()
    for _ in range(300):
        pipeline.process("نص تجريبي للأداء والمقارنة بين الإعدادات")
    print(preset, round(300 / (time.perf_counter() - t0)), "texts/s")
# → light ~2300 texts/s · standard ~2300 · deep ~2250 · social_media ~1950
# (relative ordering is stable — absolute numbers vary by machine; measure, don't guess)
```
## 10. Customization
### 10.1 Write a custom processor
Subclass `TextProcessor`, implement `transform`, set a unique `name` — input validation and step recording come free. More in [Processors](processors.md).
```python
import re
from aranorm.processors import TextProcessor
class LaughterProcessor(TextProcessor):
    name = "normalize_laughter"
    def transform(self, text: str) -> str:
        return re.sub(r"(ه{3,}|خ{3,})", "ههه", text)  # هههههه → ههه
print(LaughterProcessor().process("ههههههه هذا مضحك"))  # → ههه هذا مضحك
```
### 10.2 Register it for name-based lookup
Give custom processors stable names — the foundation for config-driven pipelines and plugins.
```python
from aranorm import ProcessorRegistry
from aranorm.processors import TextProcessor
class ShoutNormalizer(TextProcessor):
    name = "shout_normalizer"
    def transform(self, text: str) -> str:
        return text.replace("!", ".")
registry = ProcessorRegistry()
registry.register("shout", ShoutNormalizer)
print(registry.names(), registry.get("shout")().process("رائع!"))  # → ['shout'] رائع.
```
### 10.3 Build a pipeline step by step
The builder starts from an all-off `light` base and turns on only what you name — typos are rejected before anything runs.
```python
from aranorm import ArabicNormalizationPipeline
pipeline = (
    ArabicNormalizationPipeline.builder()
    .add_cleaner(urls=True, html=True)
    .add_normalizer(remove_diacritics=True)
    .add_dialect_processor(normalize_to="msa")
    .add_stop_words(mode="remove", scope="universal")
    .build())
print(pipeline.describe()["dialect_target"])  # → msa
```
### 10.4 Merge and copy configs
`merge` is field-by-field (nested-aware) and never mutates either side; `copy_with` derives variants.
```python
from aranorm import PipelineConfig
base = PipelineConfig(preset="light", remove_diacritics=False)
merged = base.merge({"remove_diacritics": True})
print(merged.remove_diacritics, merged.preset.value)   # → True light
variant = base.copy_with(preset="social_media", clean_emojis=True)
print(variant.preset.value, variant.clean_emojis)      # → social_media True
```
### 10.5 Load config from a file
JSON or YAML (YAML needs PyYAML); unknown keys are rejected so typos can't pass silently.
```python
from aranorm import PipelineConfig
with open("config.json", "w", encoding="utf-8") as fh:
    fh.write(PipelineConfig(preset="deep").to_json())
print(PipelineConfig.from_file("config.json").preset.value)  # → deep
```
## 11. Error handling
Every AraNorm error inherits from `AraNormError` — catch that for a single boundary. Recipes per class:
### 11.1 InvalidTextError — bad input values
Non-string input, oversized text, or null bytes (limits and `reject_null_bytes` come from `ResourceLimits`).
```python
from aranorm import ArabicNormalizationPipeline, InvalidTextError
try:
    ArabicNormalizationPipeline().process(None)
except InvalidTextError as exc:
    print("bad input:", exc)  # → bad input: text must be str, got NoneType
# embedded null bytes are rejected the same way: process("مرحبا\x00")
# → InvalidTextError: text contains a null byte
```
### 11.2 ConfigurationError — inconsistent settings
Raised by `PipelineConfig.validate()` (called automatically by the pipeline constructor).
```python
from aranorm import PipelineConfig, StopWordsConfig, ConfigurationError
try:
    PipelineConfig(stop_words_config=StopWordsConfig(scope="dialect_aware")).validate()
except ConfigurationError as exc:
    print(exc)  # → stop_words_config.scope='dialect_aware' requires at least one dialect code ...
```
### 11.3 BatchProcessingError — one or more batch items failed
Carries `failed_indices`, per-index `errors`, and the successful `results` under the collect policy.
```python
from aranorm import ArabicNormalizationPipeline, BatchProcessingError, BatchProcessingPolicy

pipeline = ArabicNormalizationPipeline()
try:
    pipeline.process_batch(texts, policy=BatchProcessingPolicy(mode="collect"))
except BatchProcessingError as exc:
    for index, error in exc.errors.items():
        print(f"item {index}: {type(error).__name__}")
    saved = exc.results  # keep the partial output
```
### 11.4 ProcessingCancelledError — cooperative stop
Raised when a `CancellationToken` you passed was cancelled mid-batch.
```python
from aranorm import CancellationToken
from aranorm.exceptions import ProcessingCancelledError
token = CancellationToken()
token.cancel()
try:
    token.raise_if_cancelled()  # what process_batch checks between items
except ProcessingCancelledError as exc:
    print("cancelled:", exc)  # → cancelled: Processing was cancelled cooperatively
```
### 11.5 ProcessingTimeoutError — your time budget
The library exposes this class as the contract type for time-budget failures; wrap long calls with a stdlib executor and raise it yourself.
```python
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
from aranorm import ProcessingTimeoutError
def normalize_with_budget(pipeline, text, budget_s: float):
    with ThreadPoolExecutor(max_workers=1) as pool:
        try:
            return pool.submit(pipeline.process, text).result(timeout=budget_s)
        except FutureTimeout:
            raise ProcessingTimeoutError(f"exceeded {budget_s}s budget")
# catch ProcessingTimeoutError at the call site and degrade (retry with shorter text, etc.)
```
### 11.6 ProcessorNotFoundError — unknown processor name
Raised by `ProcessorRegistry.get` when a name was never registered.
```python
from aranorm import ProcessorRegistry, ProcessorNotFoundError
try:
    ProcessorRegistry().get("does_not_exist")
except ProcessorNotFoundError as exc:
    print(str(exc)[:45])  # → processor 'does_not_exist' is not registe
```
### 11.7 IntegrationUnavailableError — optional extra missing
Raised when an explicitly requested optional integration (CAMeL, transformers…) is absent.
```python
from aranorm import IntegrationUnavailableError
from aranorm.stages.dialect_id import DialectIdentifier
try:
    DialectIdentifier(use_camel_tools=True).identify("نص")
except IntegrationUnavailableError:
    print("install first: pip install 'aranorm[camel]'")
```
### 11.8 StreamingSessionError family
`StreamingSessionError` (generic) · `CheckpointError` (missing/mismatched checkpoint) · `StreamingSessionConflictError` (another process owns the lock) · `StreamingSourceChangedError` (source mutated mid-session).
```python
from aranorm import (
    ArabicNormalizationPipeline, CheckpointError, PipelineConfig,
    StreamingSession, StreamingSessionConflictError, StreamingSessionError)
from aranorm.exceptions import StreamingSourceChangedError
session = StreamingSession(ArabicNormalizationPipeline(PipelineConfig()),
                           "corpus.txt", "out.jsonl", "checkpoint.json", lock_enabled=True)
try:
    session.run(resume=True)
except StreamingSessionConflictError:
    print("another process is running this session")
except CheckpointError as exc:
    print("stale or foreign checkpoint:", exc)
except StreamingSourceChangedError:
    print("corpus.txt changed since the checkpoint — restart the session")
except StreamingSessionError as exc:
    print("streaming problem:", exc)
```
### 11.9 DataLoadError, NormalizationError, DialectDetectionError — rare failures
`DataLoadError` when a bundled data file cannot load; `NormalizationError` when a processor cannot transform input; `DialectDetectionError` when identification fails unexpectedly.
```python
from aranorm import ArabicNormalizationPipeline, AraNormError, DataLoadError, DialectDetectionError, NormalizationError

pipeline = ArabicNormalizationPipeline()
fallback_pipeline = ArabicNormalizationPipeline.from_preset("light")
try:
    result = pipeline.process("نص تجريبي")
except DataLoadError:
    print("bundled data missing — reinstall the package")
except (NormalizationError, DialectDetectionError):
    result = fallback_pipeline.process("نص تجريبي")  # e.g. a lighter preset
except AraNormError as exc:
    print("other library error:", type(exc).__name__)
```
## 12. Edge cases
Real-world inputs break naive pipelines — these recipes show exactly what AraNorm does. More in [Troubleshooting](troubleshooting.md).
### 12.1 Empty and whitespace-only strings
Never crash — you get an empty result with dialect `"UNK"`.
```python
from aranorm import ArabicNormalizationPipeline
pipeline = ArabicNormalizationPipeline()
print(repr(pipeline.process("").normalized_text), pipeline.process("").dialect)  # → '' UNK
print(repr(pipeline.process("   ").normalized_text))                            # → ''
```
### 12.2 Non-Arabic and emoji-only text
Latin text passes through the standard preset unchanged; emojis survive unless `clean_emojis=True`. No text evidence → dialect `UNK`.
```python
from aranorm import ArabicNormalizationPipeline
pipeline = ArabicNormalizationPipeline()
latin = pipeline.process("Hello world this is English text")
print(repr(latin.normalized_text), latin.dialect)   # → 'Hello world this is English text' UNK
emoji = pipeline.process("😊😂👍")
print(repr(emoji.normalized_text), emoji.dialect)   # → '😊😂👍' UNK
```
### 12.3 Mixed-language text
Get a script breakdown first, then decide how to process.
```python
from aranorm.utils import LanguageDetector
detailed = LanguageDetector().detect_detailed("مرحبا hello")
print(detailed.label, detailed.arabic_ratio, detailed.latin_ratio)  # → mixed 0.5 0.5
# then: PipelineConfig(preset="standard", remove_non_arabic=True) keeps only the Arabic half
```
### 12.4 Very long text
Either chunk via `process_long_text`, or raise the `ResourceLimits` ceiling (default: 1,000,000 chars per text).
```python
from aranorm import ArabicNormalizationPipeline
result = ArabicNormalizationPipeline().process_long_text(
    "جملة طويلة. " * 2000, max_chunk_tokens=512, overlap_tokens=16)
print(len(result.applied_steps) > 0)  # → True   (applied_steps is the union across chunks)
```
### 12.5 Numbers, currency, dates, phones — and mixed digits
Dedicated processors normalize or mask each pattern; `normalize_digits` (on by default) unifies mixed digit systems.
```python
from aranorm.processors import (
    CurrencyProcessor, DateTimeProcessor, NumberWordsProcessor, PhoneProcessor)
from aranorm import ArabicNormalizationPipeline
print(CurrencyProcessor(mode="normalize").process("السعر 250 ريال"))   # → السعر 250 SAR
print(PhoneProcessor(mode="mask").process("اتصل بي على 0551234567"))   # → اتصل بي على [PHONE]
print(DateTimeProcessor(mode="normalize").process("سافرت في 15 يناير 2025"))  # → سافرت في 15 MONTH_01 2025
print(NumberWordsProcessor().process("وصل في المركز الثالث"))          # → وصل في المركز 3
print(ArabicNormalizationPipeline().process("السعر ٢٥٠ ريال").normalized_text)  # → السعر 250 ريال   (spot mixed systems first with analyze_numeric — recipe 5.19)
```
### 12.6 Preserve URLs, emails, hashtags, mentions
All four have independent flags; `clean_hashtags=True` strips the `#` but keeps the word.
```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
keep = ArabicNormalizationPipeline(PipelineConfig(
    preset="standard", clean_urls=False, clean_emails=False, clean_hashtags=False))
print(keep.process("زوروا https://example.com #جميل").normalized_text)  # → زوروا https: //example. com #جميل
# (the spacing processor adds air after ":" and "." — disable fix_spacing too for byte-exact URLs)
strip = ArabicNormalizationPipeline(PipelineConfig(preset="standard", clean_hashtags=True))
print(strip.process("خبر عاجل #الرياض").normalized_text)  # → خبر عاجل الرياض
```
### 12.7 See exactly which processors ran
`emit_steps_trace=True` records an ordered `(step, action)` trace per text — invaluable when auditing why a preset behaved unexpectedly.
```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="light", emit_steps_trace=True))
print(pipeline.process("أهلا").steps_trace[:3])
# → [('normalize_whitespace', 'record'), ('normalize_unicode', 'record'), ('normalize_ligatures', 'record')]
```
## 13. Integrations
Adapters live in `aranorm.integrations` — each guards its third-party import. Guide: [Integrations](integrations.md).
### 13.1 pandas — normalize a DataFrame column
When your corpus already lives in a DataFrame and you want a new normalized column.
```python
try:
    import pandas as pd
except ImportError:
    pd = None
if pd is not None:
    from aranorm.integrations import PandasNormalizer
    df = pd.DataFrame({"text": ["أنا أحب العربية", "شلونك؟"]})
    df["normalized"] = PandasNormalizer().normalize_column(df["text"])
    print(df["normalized"].tolist())  # → ['انا احب العربية', 'شلونك?']
```
### 13.2 scikit-learn — stop words for vectorizers
Feed AraNorm's stop-word lists into `TfidfVectorizer` / `CountVectorizer`.
```python
from aranorm.integrations import SklearnStopWordsAdapter
stop_words = SklearnStopWordsAdapter().to_sklearn_set("universal")
print(len(stop_words))  # → 2295
# TfidfVectorizer(stop_words=list(stop_words))  — import sklearn under its own guard
```
### 13.3 NLTK — stop-word lists
Works without NLTK installed; `merge_with_nltk()` folds in NLTK's own Arabic list when available.
```python
from aranorm.integrations import NLTKStopWordsAdapter
print(len(NLTKStopWordsAdapter().to_nltk_list("universal")))  # → 2295
```
### 13.4 spaCy — enrich a pipeline's stop-word set
Make a blank Arabic spaCy pipeline treat AraNorm's stop words as stop words.
```python
try:
    import spacy
    from aranorm.integrations import SpacyStopWordsAdapter
    nlp = SpacyStopWordsAdapter().enrich_spacy(spacy.blank("ar"), scope="universal")
    print(len(nlp.Defaults.stop_words) > 2000)  # → True
except ImportError:
    print("pip install spacy first")
```
HuggingFace is supported too: `from aranorm.integrations import HuggingFaceNormalizer` (needs `pip install datasets`), then `normalizer.normalize_dataset(dataset, text_column="text")`.
## 14. CLI one-liners
The `aranorm` command mirrors the Python API with 50 subcommands (full reference in [CLI](cli.md)). The most useful:
```bash
aranorm version                                              # → aranorm 1.27.0
aranorm normalize "أَهـــلاً شلونك؟" --preset social_media   # → اهلا شلونك?
aranorm normalize --file posts.txt --output clean.txt --preset deep
aranorm normalize --file corpus.txt -o out.jsonl --workers 8 --batch-size 64
aranorm stopwords "أنا ذهبت إلى السوق" --mode highlight --json
aranorm analyze "النص الذي تريد تحليله" --json               # statistics + readability
aranorm dialect "إزيك عامل إيه النهاردة؟"                    # → EGY
aranorm detect "2na 3ndi 7aga"                               # script/language → arabizi
aranorm keywords "الاقتصاد العالمي يشهد تحولات" --top-n 3
aranorm sentiment "هذا المنتج رائع جداً" --json
aranorm emotions "حضرت فرحة كبيرة" --json
aranorm quality "النص المراد تقييمه"                         # → Quality score : 80.23/100 (good)
aranorm spelling --file article.txt                          # per-word spelling report
aranorm readability "أعلن الرئيس عن خطة اقتصادية شاملة تستهدف تطوير البنية التحتية"
aranorm summarize --file article.txt                         # extractive summary
aranorm entities "قال الدكتور أحمد في الرياض" --json
aranorm topics "المحامي حضر جلسة المحكمة"                    # → primary topic: legal
aranorm compare "أنا أحب العربية" "أنا أعشق العربية"         # similarity verdict
aranorm similar "العلم يبني صاحبه" "العلم يبني صاحبه" "الذهب يلمع بثمنه"  # duplicate detection
aranorm diff "أنا سعيد جداً بالنجاح" "أنا فرحان بالنجاح"                   # token-level edits
aranorm tokenize "أهلاً بكم. كيف حالكم؟" --sentences
aranorm batch --file corpus.txt --output out.csv --format csv --workers 8 --progress
aranorm stream run --source corpus.txt --output out.jsonl --checkpoint ck.json --lock
aranorm stream status --checkpoint ck.json                   # where did the run stop?
aranorm snapshot save --output snap.json --preset deep       # freeze a configuration
aranorm spec export --preset social_media -o spec.json       # portable pipeline spec
aranorm serve --port 8765                                    # optional HTTP service
```
**Where to go next:** [Configuration](configuration.md) · [Processors](processors.md) · [Stop Words](stopwords.md) · [Analysis](analysis.md) · [Streaming](streaming.md) · [CLI](cli.md) · [API](api.md) · [Troubleshooting](troubleshooting.md) — happy cooking, وبالهناء والشفاء!
