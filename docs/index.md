# AraNorm Documentation — التوثيق

**AraNorm** — Production-grade Arabic text normalization for MSA, dialects, Arabizi, and social media.
**أرَنورم** — مكتبة احترافية لتطبيع النصوص العربية: الفصحى، اللهجات، العربيزي، ووسائل التواصل.

Version 1.56.0 · Python 3.9 – 3.13 · MIT License · 68 deep guides + 6 starter guides, mirrored 1:1 in Arabic

> **بالعربية؟** التوثيق الكامل بالعربية (74 دليلاً + الفهرس) في **[docs/ar/](ar/index.md)**.

---

## مجموعة البدء السريع | Starter set

دلائل مختصرة ثنائية اللغة للوصول السريع | Concise bilingual docs for a quick start:
[GUIDE.md](GUIDE.md) · [API.md](API.md) · [FAQ.md](FAQ.md) · [SETUP.md](SETUP.md) · [TROUBLESHOOTING.md](TROUBLESHOOTING.md) · [ARCHITECTURE.md](ARCHITECTURE.md)

Arabic mirrors: [ar/GUIDE.md](ar/GUIDE.md) · [ar/API.md](ar/API.md) · [ar/FAQ.md](ar/FAQ.md) · [ar/SETUP.md](ar/SETUP.md) · [ar/TROUBLESHOOTING.md](ar/TROUBLESHOOTING.md) · [ar/ARCHITECTURE.md](ar/ARCHITECTURE.md) — the legacy [GUIDE_AR.md](GUIDE_AR.md) now redirects to [ar/GUIDE.md](ar/GUIDE.md)

الأدلة العميقة أدناه هي المرجع الكامل | The deep guides below are the complete reference.

## أين أبدأ؟ | Where do I start?

| أنت... | You are... | ابدأ هنا | Start here |
|---|---|---|---|
| مستخدم جديد أريد التجربة سريعاً | New — want results in 5 minutes | **[Getting Started](getting-started.md)** | Installation + first pipeline |
| أريد وصفات جاهزة للنسخ | Want copy-paste recipes | **[Cookbook](cookbook.md)** | 101 verified recipes |
| أعرف ما أريد، أحتاج الإعدادات | Know the goal, need the knobs | **[Configuration](configuration.md)** | Every `PipelineConfig` field |
| أريد فهم المعالجات كلها | Want every processor explained | **[Processors](processors.md)** | All 41 processors |
| أريد مرجعاً معمّقاً لكل معالج | Want a deep per-processor reference | **[Processors Reference](processors-reference.md)** | 43 classes, verified examples, edge cases |
| أعمل على الكلمات الوقفية | Working with stop words | **[Stop Words](stopwords.md)** | Modes, scopes, dialects, domains |
| أتعامل مع اللهجات والعربيزي | Handling dialects & Arabizi | **[Dialects](dialects.md)** + **[Arabizi](arabizi.md)** | ID, codafication, transliteration |
| أحلل نصوصاً | Analyzing text | **[Analysis Toolkit](analysis.md)** | 27 engines + 33 one-shot functions |
| أريد تطبيع نص بنداء واحد | Want one-call normalization | **[One-call Normalization](normalize.md)** | `normalize()` + `normalize_detailed()` with presets and overrides |
| أريد مقارنة نصين أو إزالة التكرارات | Want to compare texts or deduplicate | **[One-call Comparison](similarity.md)** | `similarity()` · `compare_texts()` · `most_similar()` · `deduplicate()` |
| أريد معرفة ماذا يخفي نصي قبل المعالجة | Want a pre-flight check of my text | **[One-call Diagnosis](diagnose.md)** | `diagnose()` — 20 finding kinds + a verified `normalize(...)` recommendation |
| أريد سحب الروابط والوسوم والإيموجي والعربيزي كبيانات | Want URLs, hashtags, emojis, Arabizi as data | **[One-call Extraction](extract.md)** | `extract()` — 8 entity kinds with exact offsets (since 1.28.0) |
| أريد حجب البريد والروابط قبل مشاركة النص | Want emails/URLs masked before sharing | **[One-call Redaction](redact.md)** | `redact()` — AI-friendly tokens like `[EMAIL]`, uniform or per-kind (since 1.29.0) |
| أريد تقطيع النص إلى وسوم وجمل بإزاحات | Want tokens & sentences with offsets | **[One-call Tokenization](tokenization.md)** | `tokenize()` + `sentences()` — 10 kinds, disjoint & total, absolute offsets (since 1.30.0) |
| أريد تلخيص مقال عربي بنداء واحد | Want to summarize an Arabic document | **[One-call Summarization](summarization.md)** | `summarize()` — extractive TF-IDF selection, deterministic, `SummaryResult` with keywords (since 1.31.0) |
| أريد مشاعر النص وكلماته المفتاحية | Want sentiment & keywords | **[One-call Insights](insights.md)** | `sentiment()` + `keywords()` — lexicon sentiment with negation/dialects, TF/TF-IDF keywords (since 1.32.0) |
| أريد معرفة لهجة النص | Want the text's dialect | **[One-call Dialect Identification](dialect-identification.md)** | `dialect()` — 10 labels with weighted markers, deterministic, `UNK` contract (since 1.33.0) |
| أريد قياس سهولة القراءة والمشاعر | Want readability & emotional tone | **[One-call Assessment](assessment.md)** | `readability()` composite 0–100 + `emotions()` Plutchik 8 buckets, prefix-aware matching (since 1.34.0) |
| أريد معرفة إن كان النص يلعب بالكلمات | Want wordplay detection (jinās/saj'/puns) | **[One-call Wordplay](wordplay.md)** | `wordplay()` — jinās pairs, saj' runs, puns, density per 100 words, exact offsets (since 1.35.0) |
| أريد من ذُكر وأين وما موضوع النص | Want named entities & the document topic | **[One-call Understanding](understanding.md)** | `entities()` 6 offset-addressable classes + `topics()` 13 labels with confidence (since 1.36.0) |
| أريد معرفة سجل الكتابة (رسمي/عامي/رقمي) | Want the text's register (formal/informal/digital) | **[One-call Style](style.md)** | `style()` — 5 labels, weighted signal blend in [-1, 1], full evidence words (since 1.37.0) |
| أريد الصور البلاغية وإيقاع النص | Want rhetorical figures & cadence | **[One-call Rhetoric](rhetoric.md)** | `figurate()` — tashbih/tibaq/taraduf/takrir with exact offsets + `rhythm()` — saj pairs, balance, line ratio (since 1.38.0) |
| أريد قياس المفردات الأجنبية والجذور والحشو والتعقيد | Want foreign vocab, roots, fillers & complexity | **[One-call Lexis](lexis.md)** | `loans()` + `roots()` + `fillers()` + `complexity()` — dictionary loans with article-stripping recall, root diversity, offset-addressable fillers, word-length profile (since 1.39.0) |
| أريد تتبّع الإحالات وترابط الجمل والاستفهام البلاغي والاقتباس | Want references, sentence coherence, rhetorical questions & quotations | **[One-call Discourse](discourse.md)** | `anaphora()` + `coherence()` + `rquestions()` + `quotation()` — offset-addressable reference chains, four-axis coherence verdict, inversion recall fixed on ألم/ألا, quotation environments (since 1.40.0) |
| أريد التواريخ والأعداد والضمائر المتصلة والتصحيح الإملائي بنداء واحد | Want dates, numbers, attached pronouns & spelling in one call | **[One-call Signals](signals.md)** | `dates()` Hijri↔Gregorian ISO + `numbers()` 7 numeric classes + `pronouns()` offset-addressable clitic mining + `spelling()` rule-corrected report (since 1.41.0) |
| أريد الشكل الكمّي للنص: المحاور والجودة والتكرار والتعابير الثابتة بنداء واحد | Want the text's quantitative shape: axes, quality, frequency & fixed expressions in one call | **[One-call Text Metrics](textmetrics.md)** | `profile()` 22-axis composite + `quality()` weighted 0-100 score with component breakdown + `wordfreq()` TTR/CTTR/root-TTR/density/Zipf + `idioms()` offset-addressable spans (since 1.42.0) |
| أريد التشريح الإحصائي الكامل للنص وأزواج التضاد بنداء واحد | Want the text's full statistical anatomy & antonym pairs in one call | **[One-call Text Analysis](textanalysis.md)** | `textanalysis()` full anatomy — counts, stop/content split, complexity, dialect hint — + `contrast()` offset-addressable تضاد pairs (since 1.43.0) |
| أريد الصورة الكاملة للنص بنداء واحد | Want the whole picture of a text in one call | **[One-call Composite Reporting](reporting.md)** | `report()` composes nine surfaces — statistics, sentiment, emotion, topic, entities, keywords, readability, style, summary — into one frozen `TextReport` with a one-line `overview` digest (since 1.44.0) |
| أريد تقسيم نص عربي طويل إلى قطع جاهزة لنموذج تمثيل | Want a long Arabic text split into LLM-ready pieces | **[One-call Chunking](chunking.md)** | `chunk()` — sentence-aware pieces with a token budget, optional sliding-window overlap and exact source spans `text[c.char_start:c.char_end] == c.text` (since 1.45.0) |
| أريد تحليل مجموعة نصوص عربية كاملة أو مقارنة نصين | Want a whole Arabic text collection analyzed or two texts compared | **[One-call Corpus Toolkit](corpus.md)** | `corpus()`, `overlap()`, `corpus_compare()`, `corpus_stopwords()`, `diff()`, `matrix()` — corpus statistics, pairwise overlap + distinctiveness, domain stop-word mining, token-level diffs and full similarity matrices (since 1.46.0) |
| أريد العبارات المتكررة والمتلازمات الدالة وسياق أي كلمة مفتاحية بنداء واحد | Want recurring phrases, significant collocations and KWIC context in one call | **[One-call N-grams & Collocations](ngrams.md)** | `ngrams()` rank-ordered content phrases + `collocations()` PMI-scored adjacent pairs + `concordance()` offset-addressable KWIC lines over the canonical key (since 1.47.0) |
| أريد حكماً على جودة مجموعة نصوص كاملة بنداء واحد | Want a quality verdict on a whole text collection in one call | **[One-call Batch Analysis](batch.md)** | `batch()` — size, composite quality bands, script/detector distributions, spelling aggregates with top corrections, vocabulary/diversity and actionable recommendations (since 1.48.0) |
| أريد كشف المستندات المكررة حرفياً وشبه حرفياً وكذا العناقيد وممثل كل عنقود بنداء واحد | Want exact & near-duplicate pairs, clusters and keep-representatives in one call | **[One-call Duplicate Detection](dedupe.md)** | `dedupe()` — exact Jaccard over canonical word shingles, loss-free pruning, union-find clusters with representatives and cleanup recommendations (since 1.49.0) |
| أريد ترتيب مجموعة مستندات ضد استعلام بنداء واحد | Want BM25-ranked hits for a query over a document collection in one call | **[One-call BM25 Search](search.md)** | `search()` — Okapi BM25 over the shared canonical key (diacritics/hamza/alef folded), best-first hits with scores, matched terms and real-text snippets, honest `matched_docs` totals (since 1.50.0) |
| أريد تقسيم مجموعة مستندات إلى مجموعات موضوعية بنداء واحد | Want a corpus partitioned into deterministic vocabulary groups in one call | **[One-call Corpus Clustering](cluster.md)** | `cluster()` — exact Jaccard over canonical content-word sets (stop words dropped, definite-article prefixes folded), union-find full partition with labels, links and honest singletons (since 1.51.0) |
| عن ماذا يتحدث كل مستند، وما الموضوع المهيمن؟ | What is every document about, and what is the dominant topic? | **[One-call Corpus Topics](corpus_topics.md)** | `corpus_topics()` — per-document topic verdicts with zero drift from `analyze_topics()`, first-occurrence distribution, dominant topic with tie rule, honest classified/unclassified split (since 1.52.0) |
| متى كُتب كل مستند، وما المدى الزمني للمجموعة؟ | When was each document written, and what period does the corpus span? | **[One-call Corpus Timeline](timeline.md)** | `timeline()` — per-document date evidence with zero drift from `analyze_dates()`, ascending year/month distributions, earliest/latest Gregorian ISO span, peak year with earlier-year tie rule, honest dated/undated split (since 1.53.0) |
| كيف يشعر كل مستند، وما نبرة المجموعة، ومن بلا دليل؟ | How does every document feel, what tone does the corpus lean towards, and who is toneless? | **[One-call Corpus Sentiment](corpus_sentiment.md)** | `corpus_sentiment()` — per-document verdicts with zero drift from `analyze_sentiment()`, first-occurrence label distribution, dominant label with tie rule, mean score, most_positive/most_negative triage entry points, honest toned/toneless split (since 1.54.0) |
| أي شعور يحمله كل مستند، وإلى ماذا تميل المجموعة، ومن بلا دليل شعوري؟ | Which emotion does every document carry, what does the corpus lean towards, and who carries no emotion evidence? | **[One-call Corpus Emotions](corpus_emotions.md)** | `corpus_emotions()` — per-document verdicts with zero drift from `analyze_emotions()`, corpus-wide per-bucket totals in canonical order, first-occurrence verdict distribution, dominant emotion with tie rule, most_emotional triage entry point, honest emotional/unevidenced split (since 1.55.0) |
| أي كيانات يحملها كل مستند، وعلى أي نوع كيان تميل المجموعة، ومن بلا دليل كياني؟ | Which entities does every document carry, which entity type does the corpus center on, and who carries no entity evidence? | **[One-call Corpus Entities](corpus_entities.md)** | `corpus_entities()` — per-document typed spans with zero drift from `analyze_entities()`, corpus-wide per-type totals in canonical order, ranked (surface, type) mention table, dominant type with canonical tie rule, most_entities triage entry point, honest evidenced/unevidenced split (since 1.56.0) |
| أريد جدول دوال تحليل سريع | Want a one-shot cheat sheet | **[One-shot Functions](one-shots.md)** | All 33 `analyze_*` with verified outputs — callable as `aranorm.analyze_*` since 1.21.0 |
| أُرجِّع الكلمات (lemma) أو أقطّعها (stem) | Lemmatizing or stemming words | **[Lemmatization & Stemming](lemmatization-stemming.md)** | builtin + 6 optional backends |
| أريد تتبّع ماذا فعل التطبيع خطوة بخطوة | Want a per-processor before/after audit | **[Explain](explain.md)** | What every processor did — output identical to the pipeline |
| أفضل سطر الأوامر | Prefer the terminal | **[CLI Reference](cli.md)** | All 72 commands |
| أنشر خدمة HTTP | Serving HTTP | **[Server](server.md)** + **[Deployment](deployment.md)** | Endpoints + production ops |
| أعالج مليون مستند | Processing a million docs | **[Streaming](streaming.md)** | Resumable sessions |
| أدمج مع أدواتي | Integrating with my stack | **[Integrations](integrations.md)** | pandas/sklearn/spaCy/NLTK/HF |
| أبحث عن دالة معينة | Looking for a specific symbol | **[API Reference](api.md)** | Complete API surface |
| أبحث عن أداة مساعدة (تقسيم، تجذيع، قطع للـRAG، مطابقة غامضة) | Looking for a utility (tokenize, stem, chunk, fuzzy) | **[Utilities Toolbox](utils.md)** | The `aranorm.utils` toolbox |
| أبني مساعد ذكاء اصطناعي أو وكيل | Building an AI assistant or agent | **[AI Assistants & Agents](ai-assistants.md)** | Agent tools, sidecar, RAG presets |
| أريد معالجة الاستثناءات وفشل التشغيل | Handling exceptions & failure modes | **[Error Handling](error-handling.md)** | Every error, message & recovery pattern |

---

## الدليل الكامل | Full guide list (46)

### البدء | Getting started

- **[Getting Started](getting-started.md)** — التثبيت، أول pipeline، المفاهيم الأساسية / Installation, first pipeline, core concepts
- **[Configuration](configuration.md)** — كل خيار في `PipelineConfig` و `ResourceLimits` / Every option with examples
- **[Cookbook](cookbook.md)** — 101 وصفة مُتحقق منها لكل السيناريوهات / 101 verified recipes for every scenario

### الميزات الأساسية | Core features

- **[Processors](processors.md)** — المعالجات الـ 41: التنظيف، التطبيع الإملائي، المنصات / All 41 processors
- **[Processors Reference](processors-reference.md)** — مرجع معمّق لكل معالج: الغرض، الخيارات، أمثلة محقّقة، الحالات الحدية / Deep per-processor reference with verified outputs
- **[Stop Words](stopwords.md)** — محرك الكلمات الوقفية: 4 أوضاع، نطاقات، 8 لهجات، مجالات / The stop-word engine
- **[Dialects & Codafication](dialects.md)** — 10 مناطق، تحديد اللهجة، التقنين، التحويل للفصحى / 10 regions, ID, CODA/MSA targets
- **[Arabizi](arabizi.md)** — جداول التحويل الحقيقية، اختصارات الدردشة / Real mapping tables, chat abbreviations
- **[Lemmatization & Stemming](lemmatization-stemming.md)** — lemma وstem بلا تبعيات + خلفيات Alma/SinaTools وCAMeL Tools وFarasa وTashaphyne وARLSTem / built-in lemma+stem plus dictionary backends
- **[Analysis Toolkit](analysis.md)** — 27 محركاً + 33 دالة فورية: الجودة، المشاعر، المقروئية، الترابط، البلاغة / 27 engines + 33 one-shot functions
- **[One-shot Functions](one-shots.md)** — المرجع السريع الكامل لكل `analyze_*` بمخرجات متحقَّق منها / complete cheat sheet for all 33 `analyze_*` with verified outputs
- **[Dates](dates.md)** — التواريخ الهجرية والميلادية مع تحويل ISO وثنائي الاتجاه / Hijri+Gregorian calendar dates with two-way ISO conversion
- **[Explain](explain.md)** — تتبّع ماذا فعل التطبيع معالجاً بمعالج (قبل/بعد) بمخرج مطابق للخط / Per-processor before/after trace whose output is byte-identical to the pipeline
- **[Buckwalter](transliteration.md)** — التحويل الصوتي القياسي عربي↔ASCII بجدول تقابلي من 47 محرفاً / The standard Arabic↔ASCII transliteration with a bijective 47-character table
- **[One-call Normalization](normalize.md)** — ‏`normalize()` و`normalize_detailed()`: تطبيع كامل بنداء واحد مع presets وتجاوزات / One-call normalization with presets and any-override power (since 1.25.0)
- **[One-call Comparison](similarity.md)** — ‏`similarity()` و`compare_texts()` و`most_similar()` و`deduplicate()`: المقارنة وإزالة التكرارات بنداء واحد / One-call similarity, ranking and first-occurrence deduplication (since 1.26.0)
- **[One-call Diagnosis](diagnose.md)** — ‏`diagnose()`: فحص ما قبل الطيران يكشف 20 نوعاً من مشاكل النص ويعيد نداء `normalize(...)` جاهزاً ومُتحقَّقاً منه / Pre-flight check: 20 finding kinds and a verified, ready-to-paste normalization call (since 1.27.0)
- **[One-call Extraction](extract.md)** — ‏`extract()`: سحب الروابط والإيميلات وHTML والإشارات والوسوم والإيموجي والعربيزي والأرقام كسجلات متمايزة بإزاحات دقيقة، بالأنماط نفسها التي يستخدمها المحرك / One-call entity extraction: 8 kinds as disjoint records with exact offsets, using the engine's own patterns (since 1.28.0)
- **[One-call Redaction](redact.md)** — ‏`redact()`: حجب البريد والروابط والإشارات والوسوم والإيموجي والعربيزي والأرقام بوسوم صديقة للذكاء الاصطناعي مثل `[EMAIL]`، قناعاً موحّداً أو لكل نوع، بالكشف نفسه الذي يستخدمه المحرك / One-call redaction: mask emails, URLs, mentions, hashtags, emojis, Arabizi and numbers with AI-friendly tokens like `[EMAIL]` — uniform or per-kind, zero drift from extract (since 1.29.0)
- **[One-call Tokenization](tokenization.md)** — ‏`tokenize()` و`sentences()`: تقطيع النص إلى وسوم بـ10 أنواع متمايزة شاملة وقابلة للعنونة بالإزاحات، وتجزئة الجمل بوسوم مرفقة / One-call tokenization & segmentation: 10 kinds, disjoint and total, offset-addressable — sentence spans with attached tokens (since 1.30.0)
- **[One-call Summarization](summarization.md)** — ‏`summarize()`: تلخيص استخلاصي حتمي بنداء واحد (TF-IDF مع انحياز موضعي وفلترة كلمات التوقف) مع `SummaryResult` كامل بالكلمات المفتاحية ونسب الضغط / One-call extractive summarization: deterministic TF-IDF selection with position bias and stop-word filtering, full `SummaryResult` with keywords and compression ratio (since 1.31.0)
- **[One-call Insights](insights.md)** — ‏`sentiment()` و`keywords()`: مشاعر معجمية حتمية مع نفي ومكثفات لهجية، وكلمات مفتاحية TF/TF-IDF — بسل سلسلة أدلة كاملة وسجل جاهز لـ JSON / One-call insights: deterministic lexicon sentiment with negation and dialect intensifiers, and TF/TF-IDF keywords — full evidence chain, JSON-ready records (since 1.32.0)
- **[One-call Dialect Identification](dialect-identification.md)** — ‏`dialect()`: أي عربية هذه؟ عشرة رموز (EGY/GLF/LEV/IRQ/NOR/TUN/YEM/SDN/MTN/MSA) بعلامات معجمية موزونة حتمية، عقد `UNK` للمدخل غير القابل للاستخدام، تسلسل JSON مطابق لـ CLI، وترقية اختيارية بنموذج CAMeL Tools / One-call dialect identification: ten labels with deterministic weighted lexical markers, the `UNK` contract, CLI-identical JSON and an optional CAMeL Tools model upgrade (since 1.33.0)
- **[One-call Assessment](assessment.md)** — ‏`readability()` و`emotions()`: درجة مركّبة 0–100 لسهولة القراءة بخمسة مكوّنات مع تفصيلها، وتصنيف عاطفي حتمي بثمانية أوعية بأسلوب بلوتشيك مع سلسلة أدلة — مع مطابقة واعية بالسوابق تلتقط (النجاح، وفرحان، بالخوف، والقلق) / One-call assessment: composite 0–100 readability with a per-component breakdown and a deterministic Plutchik-style 8-bucket emotion classifier with an evidence chain — prefix-aware matching now detects clitic-glued forms like (بالخوف، والقلق) (since 1.34.0)
- **[One-call Wordplay](wordplay.md)** — ‏`wordplay()`: كشف التلاعب اللفظي العربي بنداء واحد (جناس تام وناقص، سجع، تورية) بكثافة لكل 100 كلمة وإزاحات حرفية دقيقة وسجل مجمّد جاهز لـ JSON / One-call wordplay detection: jinās pairs (tām + nāqiṣ), saj' runs, puns, density per 100 words, exact character offsets and a frozen JSON-ready record (since 1.35.0)
- **[One-call Understanding](understanding.md)** — ‏`entities()` و`topics()`: كشف الكيانات المسماة العربية بنداء واحد (أشخاص، أماكن، مؤسسات، مبالغ، تواريخ، هواتف) بإزاحات حرفية دقيقة وعدّادات لكل صف، وتصنيف موضوعي حتمي على 13 عنواناً مع سلسلة أدلة وثقة مطبّعة / One-call understanding: Arabic NER (persons, locations, organizations, money, dates, phones) with exact offsets and per-class counters, plus deterministic topic classification over 13 labels with an evidence chain and normalised confidence (since 1.36.0)
- **[One-call Style](style.md)** — ‏`style()`: تحليل سجل الكتابة العربية بنداء واحد (فصحى رسمي / شبه رسمي / عامي / مختلط / رقمي) عبر ثلاث عائلات إشارة موزونة بمؤشر في [-1, 1] مع كلمات الدليل الكاملة / One-call Arabic register analysis: formal / semi_formal / informal / mixed / digital via three weighted signal families with a single index in [-1, 1] and full evidence words (since 1.37.0)
- **[One-call Rhetoric](rhetoric.md)** — ‏`figurate()` و`rhythm()`: كشف الصور البلاغية العربية بنداء واحد (تشبيه، طباق، ترادف، تكرير) بإزاحات حرفية دقيقة وعدّادات لكل صورة، وتقييم الإيقاع بأزواج السجع والتوازي وكثافة التكرار ونسبة الأسطر الشعرية — مع إصلاح إزاحة `end` للتشبيه وترتيب حتمي لقائمة `figures` / One-call rhetoric: rhetorical-figure detection (tashbih, tibaq, taraduf, takrir) with exact offsets and per-figure counters, plus rhythmic cadence scoring with saj pairs, parallel balance, repetition density and poetic line ratio — with the tashbih `end` offset fix and deterministic first-occurrence `figures` order (since 1.38.0)
- **[One-call Lexis](lexis.md)** — ‏`loans()` و`roots()` و`fillers()` و`complexity()`: قياس الملمس المعجمي بنداء واحد — المعاجم المعرَّبة والمقاطع اللاتينية بإزاحات دقيقة، وثراء الجذور بجذرها المسيطر، وعبارات الحشو والتكرارات المعيبة بعنونة إزاحية صحيحة حتى مع التشكيل، وعمق الكلمات المورفولوجي — مع إصلاحَي 1.39.0: إزاحة الحشو على إحداثيات المصدر ونزع أل التعريف في استرجاع المعاجم / One-call lexis: foreign-vocabulary load (Arabicised loans + Latin fragments with exact offsets), root-derivation richness with the dominant root, filler/repetition noise with source-true offsets even under diacritics, and morphological word depth — with the 1.39.0 fixes: filler offsets on source coordinates and definite-article stripping in loan recall (since 1.39.0)
- **[One-call Discourse](discourse.md)** — ‏`anaphora()` و`coherence()` و`rquestions()` و`quotation()`: تحليل ما بعد الجملة بنداء واحد — سلاسل الإحالات (الضمائر المتصلة والمنفصلة والإشارات والروابط) بإزاحات حرفية دقيقة ومؤشر تماسك مركب، والحكم الرباعي المحاور للترابط (قوي/متوسط/ضعيف/متفرق)، والاستفهام البلاغي بالرؤوس الثنائية بعد إصلاح الاسترجاع على ألم/ألا، وبيئات الاقتباس المغلقة وغير المغلقة بفئاتها / One-call discourse: reference chains (clitic and independent pronouns, demonstratives, relative links) with exact offsets and a composite cohesion score, the four-axis coherence verdict (strong/moderate/weak/fragmented), rhetorical-question detection with the 1.40.0 ألم/ألا inversion recall fix, and closed plus unclosed quotation environments by category (since 1.40.0)
- **[One-call Signals](signals.md)** — ‏`dates()` و`numbers()` و`pronouns()` و`spelling()`: التواريخ الهجرية والميلادية والرقمية بتحويل ISO حتمي، وسبع فئات من التعبيرات العددية بإزاحات دقيقة، وتعدين الضمائر المتصلة على النص الكامل بعد إصلاح استرجاع النص المشكول، والتقرير الإملائي المُصحَّح بفئاته / One-call signals: Hijri, Gregorian and numeric dates with deterministic ISO conversion, seven numeric-expression classes with exact offsets, whole-text attached-pronoun mining after the vocalized-text recall fix, and the rule-corrected spelling report by category (since 1.41.0)
- **[مقاييس النص من نداء واحد](textmetrics.md)** — ‏`profile()` يوصّف النص بـ22 محوراً مع إحالات متعددة الإشارات، و`quality()` يمنح درجة مركّبة موزونة 0-100 مع تفصيل المكوّنات الثمانية والاقتراحات، و`wordfreq()` يبني جدول التكرار المرتّب مع مقاييس التنوّع (TTR وCTTR وTTR الجذري والكثافة المعجمية وأسّ تسِيب)، و`idioms()` يكشف العبارات الثابتة بإزاحات حرفية / One-call text metrics: 22-axis composite profiling with cross-signal insights, a weighted 0-100 quality score with the eight-component breakdown, rank-ordered frequency tables with TTR/corrected-TTR/root-TTR/lexical-density/Zipf metrics, and offset-addressable fixed-expression detection (since 1.42.0)
- **[تحليل النص من نداء واحد](textanalysis.md)** — ‏`textanalysis()` يعطي التشريح الإحصائي الكامل (العدّادات، فصل الوقف/المحتوى، جداول التكرار، إحصاء الجمل، التعقيد، تلميح اللهجة) و`contrast()` يكشف أزواج التضاد/الطباق بإزاحات حرفية دقيقة على معجم يتجاوز 100 زوج — مع إصلاحين حقيقيين للمحرك: احتساب رموز التطويل المفردة ككلمات ومطابقة أعضاء التضاد الملتصقة بالأرقام / One-call text analysis: the full statistical anatomy (counts, stop/content split, frequency tables, sentence stats, complexity, dialect hint) and offset-addressable antonym-pair detection over a 100+-pair lexicon — with two real engine fixes: isolated-tatweel word counting and digit-glued antonym matching (since 1.43.0)
- **[التقرير التركيبي من نداء واحد](reporting.md)** — ‏`report()` تُركّب الأسطح التسعة (الإحصاء، المشاعر، العواطف، الكيانات، الموضوع، الكلمات المفتاحية، القراءة، الأسلوب، الملخص) في سجل `TextReport` مجمّد واحد بحقل `overview` من سطر واحد — كل حقل منسوخ حكماً بحكماً من السطح المقابل — مع إصلاح حقيقي للمحرك: دمج صيغ الكلمات المفتاحية الملصوقة بالسوابق (والطاقة/للطاقة/الطاقة كلمة واحدة بتكرار 3 الآن) / One-call composite reporting: `report()` composes the nine established surfaces (statistics, sentiment, emotions, entities, topics, keywords, readability, style, summary) into one frozen `TextReport` record with a one-line `overview` digest — every field copied verbatim from the corresponding surface — with one real engine fix: clitic-glued keyword surface forms now merge (والطاقة/للطاقة/الطاقة are one word with frequency 3) (since 1.44.0)
- **[One-call chunking](chunking.md)** — `chunk(text, *, max_tokens=512, overlap_tokens=0, respect_sentences=True)` splits a long Arabic document into sentence-aware, token-budgeted pieces with an optional sliding-window overlap — every chunk a `TextChunk` record with exact source spans `text[c.char_start:c.char_end] == c.text` after the real 1.45.0 engine fix (the old engine rebuilt chunk text by joining tokens with single spaces, so blank-line documents misaddressed every chunk after the first) — deterministic, no models, no network; empty input returns `[]` (since 1.45.0)
- **[One-call corpus toolkit](corpus.md)** — seven functions over the original engines with zero drift: `corpus()` aggregates stop-word/content statistics across a collection, `overlap()` adds pairwise Jaccard overlap with per-document distinctiveness (pairs now guaranteed to match the matrix keys after the real 1.46.0 pair-decoding fix), `corpus_compare()` profiles two corpora, `corpus_stopwords()` mines domain stop-word lists, `diff()`/`diff_from_normalization()` describe token-level edits and `matrix()` computes the full pairwise similarity surface — every record with `to_dict()`/`to_json()` and sorted set fields (since 1.46.0)
- **[One-call n-grams & collocations](ngrams.md)** — `ngrams(text, n=2)` mines recurring content phrases over the word-frequency canonical key (diacritics/hamza folded, punctuation stripped, stop-word windows dropped by default), `collocations(text)` ranks adjacent pairs by natural-log PMI with a `min_count` guard, and `concordance(text, keyword)` returns text-order KWIC lines with verbatim `text[offset:...]` addresses and diacritics-insensitive whole-word matching — every record with `to_dict()`/`to_json()`, deterministic count→PMI→first-occurrence ordering, empty input and absent keywords as valid zero results (since 1.47.0)
- **[One-call batch analysis](batch.md)** — `batch(texts)` turns the whole collection into one corpus verdict: size (texts/words/chars), composite quality with the four bands (excellent ≥ 90 / good ≥ 75 / fair ≥ 55 / poor < 55), script-level vs detector-level distributions (an Arabizi text is `latin` at script level, `arabizi` at detector level), spelling totals with the most frequent corrections, vocabulary size and lexical diversity, plus actionable recommendations (bulk normalization / spelling cleanup / readability simplification) — deterministic with byte-identical JSON per corpus, empty corpus a valid zero report; the `batchreport` CLI command routes through the same surface (since 1.48.0)
- **[One-call duplicate detection](dedupe.md)** — `dedupe(texts)` finds every exact & near-duplicate pair in one call: identical canonical sequences score 1.0 (`exact` — vocalization-only copies included), everything else by exact Jaccard over canonical word shingles (`ngram_size=3` default, whole-sequence shingles for short texts), a loss-free length prune keeps results identical to brute force, union-find clusters name a `representative` (smallest member index) per duplicate family, and `recommendations` turns the aggregates into cleanup advice — deterministic best-first pair order with `(i, j)` tie ordering, byte-identical JSON per corpus, empty corpus a valid zero report, distinct from the sequential `deduplicate()` cleaner (since 1.49.0); the `dedupe` CLI command routes through the same surface
- **[One-call BM25 corpus search](search.md)** — `search(texts, query)` ranks a whole collection against one query in a single call: every document and the query reduced to the shared canonical key (diacritics, hamza variants, alef and taa-marbuta folded, punctuation stripped), stop-word query terms dropped by default, documents scored with classic Okapi BM25 (k1=1.5, b=0.75, always-positive Lucene idf), hits sorted best-first with ascending-index tie order and truncated to top_n while `matched_docs` always reports the full count, every hit carrying `matched_terms` and a `snippet` cut from the original text around its best-matching term — deterministic, byte-identical JSON per corpus and query, empty corpus a valid zero result; the `search` CLI command routes through the same surface (since 1.50.0)
- **[One-call corpus clustering](cluster.md)** — `cluster(texts)` partitions a whole collection into deterministic vocabulary groups in one call: every text reduced to its canonical content-word set (the shared canonical key with stop words dropped by default and the definite-article family `وال فال بال كال لل ال` folded off the vocabulary view so `بالمباراة` and `المباراة` share one entry while `فريق` and `هدف` keep their identity), every pair scored by exact Jaccard between the unordered word sets, links at/above `threshold` (default `0.2`) grouped with union-find into a **full partition** where every text is assigned — singletons honestly reported with their own top terms or an empty label for content-free texts, each cluster carrying up to five characteristic `terms` and a ready-made `label`, `links` keeping the evidence (score + `shared_terms`) best-first — deterministic, byte-identical JSON per corpus, empty corpus a valid zero report, distinct from order-sensitive `dedupe()` (shingles = phrasing copies) and query-side `search()` (since 1.51.0); the `cluster` CLI command routes through the same surface

- **[One-call corpus topics](corpus_topics.md)** — `corpus_topics(texts)` classifies every document in a collection by topic and aggregates the verdicts in one call over the exact default `TopicClassifier` engine (zero drift with `analyze_topics()`): per-document `TopicDoc` verdicts in input order (topic, raw-lexicon-evidence score, normalised top-2-gap confidence, top-3 ranking, matched-lexicon count), the primary-topic `distribution` with first-occurrence key order, the `dominant_topic` with `dominant_count` and first-occurrence tie resolution, and the honest `classified`/`unclassified` split — a `general` primary with a zero score is *without topic evidence*, not a confident verdict — deterministic, byte-identical JSON per corpus, empty corpus a valid zero report, `InvalidTextError` for a bare string/non-`str` members; distinct from the single-text `topics()` (one text) and the vocabulary-overlap `cluster()` (since 1.52.0); the `topicsreport` CLI command routes through the same surface
- **[One-call corpus timeline](timeline.md)** — `timeline(texts)` builds the corpus-wide temporal timeline in one call over the exact default `DateAnalyzer` engine (zero drift with `analyze_dates()`): per-document `TimelineDoc` evidence in input order (date counts by calendar, distinct years, Gregorian ISO dates), the chronological `year_counts`/`month_counts` counting date instances with ascending key order, the `earliest`/`latest` Gregorian ISO span, the `peak_year` with `peak_count` and earlier-year tie resolution, and the honest `dated`/`undated` split — a document with zero detected dates is *without date evidence*, never invented — deterministic, byte-identical JSON per corpus, empty corpus a valid zero report, `InvalidTextError` for a bare string/non-`str` members; distinct from the single-text `dates()` (one text) and the subject-axis `corpus_topics()` (since 1.53.0); the `timeline` CLI command routes through the same surface
- **[One-call corpus sentiment](corpus_sentiment.md)** — `corpus_sentiment(texts)` scores the sentiment of every document in one call over the exact default `SentimentAnalyzer` engine (zero drift with `analyze_sentiment()`): per-document `SentimentDoc` verdicts in input order (score, label, confidence, positive/negative/intensifier/negated words), the `label_counts` distribution with first-occurrence key order, the `dominant_label` with `dominant_count` and first-occurrence tie resolution, the `mean_score` over all documents, the `most_positive`/`most_negative` triage entry points with the earlier-index tie rule, and the honest `toned`/`toneless` split — a document with zero polarity words is *without tone evidence*, never a confident neutral verdict — deterministic, byte-identical JSON per corpus, empty corpus a valid zero report, `InvalidTextError` for a bare string/non-`str` members; distinct from the single-text `sentiment()` (one text) and the emotion-bucket `emotions()` (since 1.54.0); the `sentimentreport` CLI command routes through the same surface
- **[One-call corpus emotions](corpus_emotions.md)** — `corpus_emotions(texts)` classifies the emotion of every document and aggregates the verdicts in one call over the exact default `EmotionAnalyzer` engine (zero drift with `analyze_emotions()`): per-document `EmotionDoc` verdicts in input order (dominant emotion, confidence, per-bucket counts, the `matched_words` evidence chain, `total_matches`), the corpus-wide `emotion_counts` in canonical bucket order, the `verdict_counts` distribution with first-occurrence key order, the `dominant_emotion` with `dominant_count` and first-occurrence tie resolution, the `most_emotional` triage entry point with the earlier-index tie rule, and the honest `emotional`/`unevidenced` split — a document with zero emotion matches is *without emotion evidence*, never a confident neutral verdict, and a dominant negative-valence verdict routes to a `corpus_sentiment()` polarity cross-check — deterministic, byte-identical JSON per corpus, empty corpus a valid zero report (canonical all-zero bucket skeleton), `InvalidTextError` for a bare string/non-`str` members; distinct from the single-text `emotions()` (one text) and the polarity-view `corpus_sentiment()` (since 1.55.0); the `emotionsreport` CLI command routes through the same surface
- **[One-call corpus entities](corpus_entities.md)** — `corpus_entities(texts)` extracts the entities of every document and aggregates the mentions in one call over the exact default `EntityAnalyzer` engine (zero drift with `analyze_entities()`): per-document `EntityDoc` verdicts in input order (typed spans with character offsets, the `by_type` grouping, all six per-type counters, `coverage_ratio`), the corpus-wide `type_counts` in canonical type order, the `top_entities` ranked `(surface, type)` mention table (count-descending with first-occurrence ties, each entry carrying its document indices), the `dominant_type` with `dominant_type_count` and canonical tie resolution, the `most_entities` triage entry point with the earlier-index tie rule, and the honest `evidenced`/`unevidenced` split — a document with zero entities is *without entity evidence*, never invented, and a person-dominant corpus routes to a `redact()` PII-scrubbing check while a money-dominant corpus routes to a `timeline()` period cross-check — deterministic, byte-identical JSON per corpus, empty corpus a valid zero report (canonical all-zero type skeleton), `InvalidTextError` for a bare string/non-`str` members; distinct from the single-text `entities()` (one text) and the surface-kinds `extract()` (since 1.56.0); the `entitiesreport` CLI command routes through the same surface

### الواجهات والأدوات | Interfaces & tools

- **[Utilities Toolbox](utils.md)** — أدوات utils: التقسيم، التجذيع، الجذور، القطع للـRAG، المطابقة الغامضة، إصلاح لوحة المفاتيح، الكاش، المصدّرات / Tokenize, stem, chunk for RAG, fuzzy, keyboard fixer, cache, exporters
- **[CLI Reference](cli.md)** — واجهة سطر الأوامر الكاملة بجميع الأوامر والأعلام / The complete CLI
- **[HTTP Server](server.md)** — كل نقاط النهاية مع أمثلة curl وPython / Every endpoint with examples
- **[Streaming](streaming.md)** — جلسات معالجة قابلة للاستئناف بنقاط تفتيش ذرّية / Crash-safe resumable sessions
- **[Deployment](deployment.md)** — الخادم، إعادة التحميل الحي، Docker، systemd، المراقبة / Production deployment
- **[Models & Backends](models.md)** — نماذج CAMeL و Transformers اختيارياً / CAMeL & Transformers, opt-in
- **[AI Assistants & Agents](ai-assistants.md)** — التطبيع كأداة وكيل، خدمة مرافقة، وصفات RAG والضبط الدقيق / Normalization as an agent tool, sidecar service, RAG & fine-tuning recipes
- **[Integrations](integrations.md)** — pandas، scikit-learn، spaCy، NLTK، HuggingFace / Library integrations
- **[Examples Gallery](examples.md)** — 20 مثالاً قابلاً للتشغيل / 20 runnable examples

### المرجع | Reference

- **[API Reference](api.md)** — الواجهة البرمجية الكاملة / The complete API surface
- **[Architecture](architecture.md)** — تصميم المكتبة: المراحل، السجل، العقود / Library design
- **[Data Files](data-files.md)** — الـ 25 ملفاً المضمّنة وصيغها وعدّها / The 25 bundled files & formats
- **[Performance](performance.md)** — أرقام الأداء وممارسات التسريع / Throughput numbers & practices
- **[Migration Guide](migration.md)** — الترقية بين الإصدارات / Upgrading between versions
- **[Glossary](glossary.md)** — 159 مصطلحاً عربياً/إنجليزياً / 159-term AR/EN glossary

### المساعدة والسياسات | Help & policy

- **[FAQ](faq.md)** — الأسئلة الأكثر شيوعاً / Frequently asked questions
- **[Troubleshooting](troubleshooting.md)** — تشخيص الأخطاء الشائعة وحلولها / Diagnosing common errors
- **[Error Handling](error-handling.md)** — كل استثناء ورسالة ونمط استرداد، مُتحقَّق بالتنفيذ الفعلي / Every exception, message & recovery pattern, execution-verified
- **[Security](security.md)** — نموذج التهديد، التحصين، الإبلاغ عن الثغرات / Threat model & hardening

### للمساهمين | For contributors

- **[Development Guide](development.md)** — بيئة التطوير، إضافة المعالجات والأوامر، عملية الإصدار / Dev env, extending, releases
- **[Testing Guide](testing.md)** — 3,096 اختبار وكيفية كتابة اختبارات جديدة / The suite & conventions
- **[Style Guide](style-guide.md)** — معايير الكود والتوثيق / Code & documentation standards
- [CONTRIBUTING.md](../CONTRIBUTING.md) — كيف تساهم / How to contribute
- [SECURITY.md](../SECURITY.md) — الإبلاغ عن الثغرات / Reporting vulnerabilities

---

## بالعربية | Full Arabic set

جميع الأدلة أعلاه مترجمة بالكامل إلى العربية بنفس البنية والأمثلة:
Every guide above has a complete Arabic mirror with identical structure and code samples:

**[الفهرس العربي الكامل — docs/ar/](ar/index.md)** (66 دليلاً + الفهرس)

---

## نظرة سريعة على المكتبة | Library at a glance

```
من نص عربي فوضوي                إلى نص نظيف موحد + معلومات غنية
From messy Arabic text           to clean unified text + rich signals

  "أهـــلاً شلونك حبيبي؟ 😊 https://t.co/abc 2na bsokra"
                    │
                    ▼
        ArabicNormalizationPipeline
                    │
                    ▼
  "اهلا كيف حالك حبيبي؟"  + dialect: GLF (0.87)
                         + applied_steps: [...]
                         + stop_words_found: {...}
```

- **صفر تبعيات إلزامية** | Zero mandatory dependencies — النواة بايثون قياسي فقط / pure standard library
- **41 معالجاً** | 41 processors — تنظيف وتطبيع لكل جانب من النص / cleaning & normalization for every text aspect
- **45+ محللاً** | 45+ analyzers — من المشاعر إلى البلاغة العربية / from sentiment to Arabic rhetoric
- **8 لهجات** | 8 dialects — كلمات وقفية محلية لكل لهجة / per-dialect stop-word lists
- **59 أمر CLI** | 59 CLI commands — منها `diagnose` لتشخيص النص قبل المعالجة و`explain` لتتبّع التطبيع معالجاً بمعالج و`extract` لسحب الكيانات و`sentences` لتجزئة الجمل بالإزاحات / including `diagnose` for a pre-flight text check, `explain` for a per-processor trace, `extract` for entity pulling and `sentences` for offset-addressable segmentation
- **بيان القدرات** | Capability manifest — `aranorm.capabilities()` يصف كل شيء بنداء واحد / self-describes the whole toolkit in one call
- **شرح التطبيع** | Explain — `explain_normalization()` يسرد ما فعله كل معالج بجدول قبل/بعد / narrates what every processor did with before/after strings
- **تحويل Buckwalter** | Buckwalter — `to_buckwalter()`/`from_buckwalter()` بجدول تقابلي من 47 محرفاً / bijective 47-character Arabic↔ASCII codec
- **النداء الواحد** | One call — `normalize(text, preset=..., **overrides)` تطبيع كامل بسطر واحد منذ 1.25.0 / full normalization in one line since 1.25.0
- **المقارنة من نداء واحد** | One-call comparison — `similarity()` و`compare_texts()` و`most_similar()` و`deduplicate()` للمقارنة وإزالة التكرارات منذ 1.26.0 / similarity, ranking and deduplication in one call since 1.26.0
- **التشخيص من نداء واحد** | One-call diagnosis — `diagnose()` يفحص النص الخام ويعيد توصية `normalize` مُتحقَّقة على المحرك الحقيقي منذ 1.27.0 / a pre-flight check returning a verified normalize recommendation since 1.27.0
- **الاستخراج من نداء واحد** | One-call extraction — `extract()` يسحب الروابط والإيميلات والوسوم والإيموجي والعربيزي والأرقام كسجلات متمايزة بإزاحات دقيقة منذ 1.28.0 / pulls URLs, emails, hashtags, emojis, Arabizi and numbers as disjoint offset records since 1.28.0
- **التقطيع من نداء واحد** | One-call tokenization — `tokenize()` و`sentences()` يعيدان تيار وسوم بـ10 أنواع متمايزاً شاملاً ومقاطع جمل بإزاحات مطلقة منذ 1.30.0 / a 10-kind disjoint & total token stream and offset-addressable sentence spans since 1.30.0
- **التلخيص من نداء واحد** | One-call summarization — `summarize()` يلخّص استخلاصياً وحتمياً بنداء واحد (TF-IDF مع انحياز موضعي) مع `SummaryResult` بالكلمات المفتاحية منذ 1.31.0 / deterministic extractive summarization in one call with a keyword-aware SummaryResult since 1.31.0
- **الرؤى من نداء واحد** | One-call insights — `sentiment()` و`keywords()` يجيبان «ما المشاعر؟» و«ما الكلمات المفتاحية؟» بنداء واحد: معاجم 138 إيجابية/132 سلبية مع نفي ومكثفات لهجية، وTF/TF-IDF للمفتاحية منذ 1.32.0 / lexicon sentiment (138 pos/132 neg words, negation window, dialect intensifiers) and TF/TF-IDF keywords in one call since 1.32.0
- **التعرف على اللهجة من نداء واحد** | One-call dialect ID — `dialect()` يجيب «أي عربية هذه؟» بنداء واحد على عشرة رموز بعلامات معجمية موزونة حتمية منذ 1.33.0 / "which Arabic is this?" answered in one call over ten labels with deterministic weighted markers since 1.33.0
- **اختبارات** | Tests — 3,096 اختباراً ناجحاً / 3,096 passing tests

## الروابط | Links

- **PyPI**: <https://pypi.org/project/aranorm/>
- **GitHub**: <https://github.com/Alqudimi/AraNorm>
- **Issues**: <https://github.com/Alqudimi/AraNorm/issues>
- **Changelog**: [CHANGELOG.md](../CHANGELOG.md)
