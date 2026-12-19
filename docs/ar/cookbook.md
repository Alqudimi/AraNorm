# كتاب الوصفات: وصفات لكل سيناريو

> **النسخة الإنجليزية:** [Cookbook: Recipes for Every Scenario](../cookbook.md)

**أرَنورم (AraNorm) v1.27.0** — كتاب الوصفات (cookbook) الجاهز للنسخ واللصق. كل وصفة (recipe) فيه موثَّقة مقابل الكود المصدري للمكتبة: سطر واحد يحدد «متى تستخدمها»، ومقطع كود قابل للتشغيل، وتعليق `# →` يعرض مخرجات تمثيلية. أما النظرية الأعمق فتجدها في الأدلة المرتبطة.

**المحتويات:** [1 وصفات سريعة](#1-quick-recipes) · [2 الإعدادات المسبقة](#2-presets) · [3 كلمات الوقف](#3-stop-words) · [4 اللهجات والعربيزي](#4-dialects--arabizi) · [5 التحليل النصي](#5-text-analysis) · [6 المعالجة المتدفقة](#6-streaming) · [7 الدفعات والتوسع](#7-batch--scale) · [8 التصدير والتقارير](#8-exporting--reporting) · [9 الأداء](#9-performance) · [10 التخصيص](#10-customization) · [11 الأخطاء](#11-error-handling) · [12 الحالات الحدية](#12-edge-cases) · [13 التكاملات](#13-integrations) · [14 أوامر CLI من سطر واحد](#14-cli-one-liners)
## 1. وصفات سريعة
### 1.1 تثبيت أرَنورم
تعمل المكتبة الأساسية بأكملها بصفر اعتماديات خارجية.
```bash
pip install aranorm
# → successfully installed aranorm-1.27.0
```
### 1.2 تطبيع نص واحد — طريقة النداء الواحد (منذ 1.25.0)
أقصر «مرحباً بالعالم»: استيراد واحد ونداء واحد ونص نظيف خارجاً.
```python
from aranorm import normalize
print(normalize("أَهـــلاً وَسَهْلاً بِكُم فِي مَرَّاكُش"))  # → اهلا وسهلا بكم في مراكش
```
### 1.3 تطبيع نص واحد — طريقة خط المعالجة
عندما ستعالج آلاف النصوص بالإعدادات نفسها، ابنِ خط المعالجة مرة واحدة.
```python
from aranorm import ArabicNormalizationPipeline
pipeline = ArabicNormalizationPipeline()  # standard preset
print(pipeline.process("أَهـــلاً وَسَهْلاً بِكُم فِي مَرَّاكُش").normalized_text)  # → اهلا وسهلا بكم في مراكش
```
### 1.4 تطبيع دفعة (batch)
أعِد استخدام خط معالجة (pipeline) واحد لآلاف النصوص؛ يُحفظ الترتيب كما هو.
```python
from aranorm import ArabicNormalizationPipeline
results = ArabicNormalizationPipeline().process_batch(
    ["شلونك اليوم؟", "إزيك عامل إيه؟", "كيف حالك؟"])
print([r.normalized_text for r in results])  # → ['شلونك اليوم?', 'ازيك عامل ايه?', 'كيف حالك?']
```
### 1.5 كشف اللهجة
كل نداء تطبيع يصنّف أيضاً اللهجة (dialect) ضمن واحد من عشرة تصنيفات (EGY، GLF، LEV، IRQ، NOR، TUN، YEM، SDN، MTN، MSA) — وتصله من سطح النداء الواحد عبر `normalize_detailed`.
```python
from aranorm import normalize_detailed
result = normalize_detailed("شلونك وايد زين اليوم")
print(result.dialect, result.dialect_confidence)  # → GLF 0.95
```
### 1.6 استخلاص الكلمات المفتاحية
كلمات مفتاحية (keywords) مبنية على تردد المصطلحات مع وعي بكلمات الوقف (stop words) — دون تنزيل أي نماذج.
```python
from aranorm.analysis import KeywordExtractor
print(KeywordExtractor(top_n=3).extract(
    "الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات").top_keywords)
# → ['الاقتصاد', 'تحولات', 'جذرية']
```
## 2. الإعدادات المسبقة
توجد أربعة إعدادات مسبقة (preset) مدمجة بالضبط؛ يجمع كل منها الأعلام المنطقية (boolean flags) لـ `PipelineConfig` (كل حقل موثَّق في [الإعدادات](configuration.md)).
### 2.1 `light` — توحيد إملائي فقط، لا يُزال شيء
حين تريد فقط توحيد الإملاء ولا يجوز أن تفقد المحتوى أبداً — النصوص القانونية، والأرشيفات، ومجموعات البيانات الذهبية (golden datasets).
```python
from aranorm import ArabicNormalizationPipeline
print(ArabicNormalizationPipeline.from_preset("light")
      .process("اَلْعَرَبيّةُ <b>جميلة</b>").normalized_text)
# → العربية <b>جميلة</b>   (URLs, emails, HTML are all kept)
```
### 2.2 `standard` — الافتراضي المتوازن
للاستخدام العام: الأخبار والمستندات وصفحات الويب. ينظّف عناوين URL ورسائل البريد الإلكتروني ووسوم HTML، ويطبّع كل ما عداها.
```python
from aranorm import ArabicNormalizationPipeline
result = ArabicNormalizationPipeline.from_preset("standard").process(
    "اَلْعَرَبيّةُ الفُصْحى <b>جميلة</b> http://x.co")
print(result.normalized_text, result.dialect)  # → العربية الفصحي جميلة MSA
```
### 2.3 `deep` — أقصى تنظيف للبحث وإزالة التكرار
يضيف `normalize_repeated_chars` فتنهار الإطالات التعبيرية — مثالي قبل الفهرسة أو إزالة التكرار (dedup).
```python
from aranorm import ArabicNormalizationPipeline
print(ArabicNormalizationPipeline.from_preset("deep")
      .process("هذا الموضوووع جمييييل جداااا").normalized_text)
# → هذا الموضووع جمييل جداا
```
### 2.4 `social_media` — ضجيج X/واتساب/إنستغرام
يزيل الإشارات (mentions) والرموز التعبيرية (emojis)، ويطوي التكرارات، ويفعِّل تلقائياً مرور كلمات الوقف الذي يجرد الحشو والعبارات الدارجة على الإنترنت ورموز العربيزي (Arabizi).
```python
from aranorm import ArabicNormalizationPipeline
result = ArabicNormalizationPipeline.from_preset("social_media").process(
    "شفت المباراة 😂😂 https://x.co/goal @user99 الحين 2na mabsot")
print(result.normalized_text)      # → شفت المباراة الحين 2na mabsot
print(result.stop_words_removed)   # → شفت المباراة mabsot  ("2na" was an Arabizi stop word)
print(result.stop_words_found)     # → {'2na', 'الحين'}
```
### 2.5 تجاوز أعلام الإعداد المسبق
الوسائط الصريحة في المُنشِئ (constructor) تتفوق دائماً على القيم الافتراضية للإعداد المسبق؛ ويظل `merge()` الخيار الواعي بالحقول لتجاوزات القواميس.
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
## 3. كلمات الوقف
تتفعَّل هذه المرحلة متى ضُبط `PipelineConfig.stop_words_config`. أربعة أوضاع (modes) (`remove`، `extract`، `highlight`، `count`) × أربعة نطاقات (scopes) (`universal`، `msa_only`، `dialect_aware`، `custom`). المحرك الكامل في دليل [كلمات الوقف](stopwords.md).
### 3.1 إزالة كلمات الوقف العامة — مع الإحصاءات
الوصفة الافتراضية لتجهيز سمات تعلم الآلة (ML) — MSA + جميع اللهجات، 2,295 كلمة.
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
### 3.2 إزالة مدركة للهجة
الفصحى المعاصرة (MSA) زائد القوائم الإقليمية التي تسمّيها؛ وتعود نسبة كل كلمة إلى لهجتها في النتيجة.
```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig, StopWordsConfig
config = PipelineConfig(preset="standard", stop_words_config=StopWordsConfig(
    mode="remove", scope="dialect_aware", dialects=frozenset({"EGY", "GLF"})))
result = ArabicNormalizationPipeline(config).process("أنا عايز أروح السوق دلوقتي وأشتري وايد حاجات")
print(result.stop_words_removed)     # → عايز اروح واشتري حاجات
print(result.stop_words_by_dialect)  # → {'EGY': [...], 'GLF': [...]} — per-dialect attribution (order varies)
```
### 3.3 قائمة مخصصة + قائمة حماية من الإزالة
يضيف `custom_stop_words` مطابقات دقيقة على مستوى الرمز (token)؛ بينما يحمي `excluded_stop_words` الكلمات من كل قائمة نشطة.
```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig, StopWordsConfig
config = PipelineConfig(preset="standard", stop_words_config=StopWordsConfig(
    mode="remove", scope="custom", custom_stop_words=frozenset({"موضوع", "نص"})))
result = ArabicNormalizationPipeline(config).process("هذا النص يتحدث عن موضوع مهم")
print(result.stop_words_removed)  # → هذا النص يتحدث عن مهم   (bare "موضوع" matched; "النص" keeps its article)
# protect = StopWordsConfig(scope="universal", excluded_stop_words=frozenset({"في", "إلى"}))
```
### 3.4 أبقِ النفي واحذف ما عداه
يُبقي `preserve_negation=True` (وهو الافتراضي) على لا/لم/لن كي يحتفظ «لم يذهب» بمعناه.
```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig, StopWordsConfig
def pipeline(preserve: bool):
    cfg = StopWordsConfig(mode="remove", scope="universal", preserve_negation=preserve)
    return ArabicNormalizationPipeline(PipelineConfig(preset="standard", stop_words_config=cfg))
print(pipeline(True).process("لم يذهب إلى السوق").stop_words_removed)   # → لم يذهب السوق
print(pipeline(False).process("لم يذهب إلى السوق").stop_words_removed)  # → يذهب السوق
```
### 3.5 رموز الحشو والإنترنت والعربيزي والأرقام
مفاتيح إزالة إضافية تُبنى فوق النطاق المختار (`remove_filler=True` هو الافتراضي).
```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig, StopWordsConfig
config = PipelineConfig(preset="standard", stop_words_config=StopWordsConfig(
    mode="remove", scope="universal", remove_arabizi=True, remove_internet=True))
result = ArabicNormalizationPipeline(config).process("yalla 2na www lol رايح للسوق الحين")
print(result.stop_words_removed)  # → yalla رايح للسوق
# Arabizi tokens alone: ArabiziStopProcessor().process("2na 3ndi 7aga") → '3ndi 7aga'
```
### 3.6 أوضاع الإبراز / الاستخلاص / العد
يعرض حقل خط المعالجة `stop_words_removed` دائماً منظر الإزالة؛ ولرؤية مخرجات الوضع نفسه استخدم المُعالِج (processor) مباشرة.
```python
from aranorm import StopWordsConfig
from aranorm.processors import StopWordsProcessor
text = "أنا ذهبت إلى السوق لكي أشتري الفواكه"
print(StopWordsProcessor(config=StopWordsConfig(mode="highlight")).process_detailed(text).processed_text)  # → [[أنا]] ذهبت [[إلى]] [[السوق]] [[لكي]] أشتري الفواكه
print(StopWordsProcessor(config=StopWordsConfig(mode="extract")).process_detailed(text).processed_text)  # → أنا إلى السوق لكي
```
### 3.7 كلمات الوقف المجالية (قانونية، طبية، إخبارية، دينية)
العبارات النمطية عالية التردد في المجال (domain) هي ضجيج *داخل مجالها* — يجرد `DomainStopProcessor` هذه العبارات فوق القائمة العامة (أو بدلاً منها).
```python
from aranorm.processors import DomainStopProcessor
proc = DomainStopProcessor(domains=["legal"], include_universal=False)
print(proc.process("وفقاً للمادة الثانية يُعد ذلك باطلاً"))  # → للمادة الثانية يُعد ذلك باطلاً
```
### 3.8 عبارات الوقف والإزالة المدركة للسياق
تعابير وقف متعددة الكلمات (في الحقيقة، بصراحة…) وإزالة كلمات وقف حسّاسة للسياق.
```python
from aranorm.processors import ContextAwareProcessor, PhraseStopProcessor
print(PhraseStopProcessor().process("هذا في الحقيقة رأيي"))  # → هذا رأيي
print(ContextAwareProcessor().process("لم يذهب إلى السوق لكن لا أستطيع"))  # → لم يذهب السوق لا أستطيع   (true negations kept, idiomatic "لا" dropped)
```
### 3.9 الاستعلام عن السجل مباشرة
يكشف `StopWordsRegistry` كل القوائم — الأعداد والفئات ومجموعات اللهجات والإضافات وقت التشغيل.
```python
from aranorm import StopWordsRegistry
registry = StopWordsRegistry()
print(registry.get_stats()["total_universal"], sorted(registry.get_all_dialects())[:3])  # → 2295 ['EGY', 'GLF', 'IRQ']
registry.add_custom({"كلمة"})  # extend the universal list at runtime
```
## 4. اللهجات والعربيزي
الكشف مدمج في كل استدعاء `process()`؛ أما التحويل إلى CODA/MSA فيُضبط عبر علم (flag) في الإعدادات (config). راجع دليل [المُعالِجات](processors.md).
### 4.1 الكشف عبر خط المعالجة
تُملأ `result.dialect` و`result.dialect_confidence` وخاصية `is_msa` دائماً.
```python
from aranorm import ArabicNormalizationPipeline
result = ArabicNormalizationPipeline().process("إزيك عامل إيه النهاردة؟")
print(result.dialect, round(result.dialect_confidence, 2), result.is_msa)  # → EGY 0.69 False
```
### 4.2 الكشف عبر المُعرِّف المستقل
المحرك نفسه بصيغة مستقلة — قيِّد مجموعة التصنيفات عبر `supported_dialects`.
```python
from aranorm.stages.dialect_id import DialectIdentifier
identification = DialectIdentifier().identify("شو بتعمل هلق يا صاحبي؟")
print(identification.dialect_label, identification.confidence_score)  # → LEV 0.85
```
### 4.3 كشف معتمد على النماذج (CAMeL Tools، اختياري)
>90% دقة على MADAR — يتطلب `pip install "aranorm[camel]"`.
```python
from aranorm import IntegrationUnavailableError
from aranorm.stages.dialect_id import DialectIdentifier
try:
    identification = DialectIdentifier(use_camel_tools=True).identify("شلونكم اليوم؟")
except IntegrationUnavailableError:
    print("pip install 'aranorm[camel]' for model-based identification")
```
### 4.4 تحويل اللهجة إلى CODA أو MSA
يحوِّل `dialect_target="msa"` (أو `"coda"`) كلمات اللهجة نحو الهدف؛ وتصل المخرجات إلى `result.msa_text` / `result.coda_text`.
```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
msa = ArabicNormalizationPipeline(PipelineConfig(preset="standard", dialect_target="msa"))
print(msa.process("شلونك وايد زين اليوم").msa_text)   # → كيف حالك كثير جيد اليوم
coda = ArabicNormalizationPipeline(PipelineConfig(preset="standard", dialect_target="coda"))
print(coda.process("شلونك وايد زين اليوم").coda_text)  # → شلونك وايد زين اليوم (CODA keeps dialect forms, standardized)
```
### 4.5 من العربيزي إلى الحرف العربي
يُجري `handle_arabizi=True` نقلاً حرفياً (transliteration) للعربيزي المكتوب بالأرقام واللاتينية (2=ء، 3=ع، 7=ح، 5=خ …).
```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard", handle_arabizi=True))
print(pipeline.process("7abibi 3ndi 5bar 7lew").normalized_text)  # → حابيبي عندي خبار حليو
```
## 5. التحليل النصي
وصفة واحدة قابلة للتشغيل لكل مُحلِّل (analyzer). لكل مُحلِّل أيضاً `analyze_batch(texts)`؛ ومعظم النتائج فيها `to_dict()` / `to_json()`. النظرية الكاملة في دليل [التحليل](analysis.md).
### 5.1 التحليل الوجداني مع النفي (SentimentAnalyzer)
قطبية معجمية (polarity) بين −1…+1 مع نافذة نفي تقلب الرموز اللاحقة.
```python
from aranorm.analysis import SentimentAnalyzer
result = SentimentAnalyzer().analyze("هذا الفيلم ليس جيد")
print(result.label, round(result.score, 2), result.negated_words)  # → negative -0.56 ['جيد']
```
### 5.2 أي انفعال؟ (EmotionAnalyzer)
ثمانية أصناف على طراز بلوتشيك (Plutchik): الفرح، والحزن، والغضب، والخوف، والدهشة، والاشمئزاز، والثقة، والأمل.
```python
from aranorm.analysis import analyze_emotions
result = analyze_emotions("حضرت فرحة كبيرة ونجاح رائع")
print(result.dominant_emotion, round(result.confidence, 2))  # → joy 1.0
```
### 5.3 درجة المقروئية (ArabicReadabilityAnalyzer)
درجة عربية بين 0–100 مستوحاة من فلِش (Flesch) — كلما ارتفعت كان النص أسهل.
```python
from aranorm.analysis import ArabicReadabilityAnalyzer
result = ArabicReadabilityAnalyzer().analyze("الكتاب جيد. أحببته كثيراً.")
print(result.readability_label, round(result.score, 1))  # → easy 70.5
```
### 5.4 التعقيد الصرفي (ComplexityAnalyzer)
ملف لأطوال الكلمات واندماج اللواصق (clitics) — مؤشر سريع على الصعوبة.
```python
from aranorm.analysis import analyze_complexity
result = analyze_complexity("وبالرغم من الصعوبات، استطاعت المؤسسات تحقيق أهدافها")
print(result.label, round(result.avg_word_length, 1))  # → complex 6.3
```
### 5.5 تردد المفردات وتنوعها (WordFrequencyProfiler)
جدول ترددات مرتَّب، وصيغ TTR الصامدة أمام اختلاف الطول، وأُس Zipf مقدَّر بالملاءمة.
```python
from aranorm.analysis import WordFrequencyProfiler
result = WordFrequencyProfiler(top_n=3).profile(
    "التعليم التعليم أساس النهضة، والتعليم يحتاج استثماراً كبيراً")
print(result.frequency_table[0].word, round(result.type_token_ratio, 2))  # → التعليم 0.88
```
### 5.6 كثافة الاشتقاق الجذري (RootDensityAnalyzer)
كيف تتوزع المفردات على الجذور الثلاثية — النثر الكلاسيكي يتكتّل، والنثر التقني يتفرّق.
```python
from aranorm.analysis import analyze_root_density
result = analyze_root_density("الكاتب كتب كتاباً عن الكتابة، والقارئ يقرأ قراءة متأنية")
print(result.unique_roots, result.top_root, result.label)  # → 4 {'root': 'كتب', 'frequency': 2} root_rich
```
### 5.7 تماسك النص (CoherenceAnalyzer)
أربعة محاور موزونة — سلاسل معجمية، وروابط، واتساق موضوعي، وتوازن بين الجمل → درجة 0–1.
```python
from aranorm.analysis import analyze_coherence
result = analyze_coherence(
    "افتتح الاجتماع رئيس اللجنة التحضيرية. ثم ناقش الاجتماع تقرير اللجنة المالي. "
    "لذلك اعتمد الاجتماع توصيات اللجنة النهائية.")
print(result.label, round(result.score, 2))  # → moderate 0.6
```
### 5.8 الإحالة والترابط (AnaphoraAnalyzer)
الضمائر (pronouns) المتصلة والمنفصلة، وأسماء الإشارة، والإحالات الموصولة، وإعادة الذكر المعجمية.
```python
from aranorm.analysis import analyze_anaphora
result = analyze_anaphora("كتب محمد رسالته، وأرسلها إلى صديقه الذي ساعده.")
print(result.label, result.attached_pronoun_count)  # → moderate 4
```
### 5.9 الأسئلة البلاغية (RhetoricalQuestionAnalyzer)
صيغ القلب (أليس…)، والاستفهام المباشر، وعلامات الأسلوب البلاغي.
```python
from aranorm.analysis import analyze_rquestions
result = analyze_rquestions("أليس الوقت قد حان؟ أليست الحقيقة واضحة؟")
print(result.inversion_questions, result.label)  # → 2 interrogative-rich
```
### 5.10 العروض والسجع (RhythmAnalyzer)
نهايات عبارات مقفّاة، وتوازن توازي، وكثافة تكرار، ونسبة الأسطر الشعرية.
```python
from aranorm.analysis import analyze_rhythm
result = analyze_rhythm("فأما اليتيم فلا تقهر، وأما السائل فلا تنهر")
print(result.label, round(result.rhythm_index, 2))  # → rhythmic 0.5
```
### 5.11 الصور البلاغية (FigurateAnalyzer)
التشبيه (tashbīh)، والطباق (ṭibāq)، والترادف (tarāduf)، والتكرار (takrīr).
```python
from aranorm.analysis import analyze_figurative
result = analyze_figurative("الطفل بكى كالغيث، والعلم نور والحياة ظلام لمن هجره")
print(result.label, result.simile_count, result.tibaq_count)  # → moderate 1 1
```
### 5.12 التلاعب اللفظي والجناس (WordPlayAnalyzer)
أزواج متقاربة صوتياً، وجناس تام، وسلاسل سجع، وتوريات.
```python
from aranorm.analysis import analyze_wordplay
result = analyze_wordplay("العلم يبني صاحبه، والعمل يرفع صاحبه")
print(result.label, result.tamm_pairs)  # → moderate [('العلم', 'والعمل')]
```
### 5.13 أزواج التضاد (ContrastAnalyzer)
158 زوج تضاد مدمجة — صور الطباق (ṭibāq)/التضاد (taḍād) الكلاسيكية.
```python
from aranorm.analysis import analyze_contrast
result = analyze_contrast("يأخذ الخير من الحياة ويرفض الشر، يفرح بالنهار ويتأمل الليل")
print(result.label, round(result.contrast_density, 3))  # → contrastive 0.4
```
### 5.14 الحشو والتكرار (FillerAnalyzer)
حشو خطابي (في الحقيقة، بصراحة…) وتكرار مباشر معيب.
```python
from aranorm.analysis import analyze_fillers
result = analyze_fillers("في الحقيقة الأمر صعب صعب جداً في الواقع")
print(result.label, result.filler_count, result.repetition_count)  # → filler_heavy 3 1
```
### 5.15 الكلمات المفتاحية بـ TF أو TF-IDF (KeywordExtractor)
TF بسيط افتراضياً؛ مرِّر `reference_corpus` للتحول إلى TF-IDF.
```python
from aranorm.analysis import KeywordExtractor
print(KeywordExtractor(top_n=5).extract(
    "الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات").top_keywords)
# → ['الاقتصاد', 'تحولات', 'جذرية', 'الأزمات', 'يشهد']
```
### 5.16 التلخيص الاستخلاصي (ArabicTextSummarizer)
تقييم للجمل بـ TF-IDF مع مكافأة موضعية تحاكي أعراف الأخبار العربية.
```python
from aranorm.analysis import ArabicTextSummarizer
article = ("أعلن الرئيس عن خطة اقتصادية شاملة تستهدف تطوير البنية التحتية. "
           "وتشمل الخطة الاستثمار في قطاعات التعليم والصحة والتكنولوجيا. "
           "يذكر أن الخطة واجهت انتقادات من بعض الخبراء الاقتصاديين.")
result = ArabicTextSummarizer(max_sentences=1).summarize(article)
print(result.summary_text[:45], "| compression", round(result.compression_ratio, 2))  # → أعلن الرئيس عن خطة اقتصادية شاملة تستهدف | compression 0.37
```
### 5.17 الكيانات المسماة (EntityAnalyzer)
تعريف كيانات مسماة (NER) قائم على القواعد عبر ست فئات — شخص، وموقع، ومؤسسة، ونقود، وتاريخ، وهاتف — مع الإزاحات (offsets).
```python
from aranorm.analysis import EntityAnalyzer
result = EntityAnalyzer().analyze(
    "قال الدكتور أحمد حسن إن شركة أرامكو ستستثمر 5 مليارات ريال في الرياض عام 2025.")
print(result.entity_count, [(e.entity_type, e.text) for e in result.entities])  # → 4 [('person', 'أحمد حسن'), ('organization', 'أرامكو'), ('money', '5'), ('location', 'الرياض')]
```
### 5.18 تصنيف المواضيع (TopicClassifier)
ثلاثة عشر معجماً مزروعاً (أخبار، قانون، طب، رياضة، تقنية…) إضافة إلى `add_terms` وقت التشغيل.
```python
from aranorm.analysis import TopicClassifier
result = TopicClassifier().classify("المحامي حضر جلسة المحكمة بعد الاطلاع على القانون")
print(result.primary_topic, round(result.confidence, 2))  # → legal 1.0
```
### 5.19 التعبيرات الرقمية (NumericAnalyzer)
أرقام، ونسب مئوية، وعملات، وأعداد ترتيبية، وأوقات — وفخ أنظمة الأرقام المختلطة.
```python
from aranorm.analysis import analyze_numeric
result = analyze_numeric("بلغت الأرباح 1.5 مليون دولار أي ٢٥٪ من الإيرادات منذ 2010")
print(result.digit_system_mix, result.currency_count, result.percentage_count)  # → True 1 1
```
### 5.20 التعبيرات الاصطلاحية والعبارات الثابتة (IdiomAnalyzer)
35 تعبيراً مدمجاً مع متغيرات إملائية، موسومة بحسب الفئة؛ يحمي التعبيرات الاصطلاحية من التطبيع الشديد.
```python
from aranorm.analysis import IdiomAnalyzer
result = IdiomAnalyzer().analyze("انشاء الله سنتقابل مرة أخرى على أي حال")
print(result.idiom_count, result.unique_idioms)  # → 3 [...] — إن شاء الله، مرة أخرى، على أي حال (order varies)
```
### 5.21 المعربات والشذرات اللاتينية (LoanwordAnalyzer)
كلمات مقترضة معرَّبة (تلفزيون، باص…) إضافة إلى رموز لاتينية خام وكثافة مجمعة.
```python
from aranorm.analysis import analyze_loanwords
result = analyze_loanwords("شاهدت المباراة في تلفزيون قديم ثم ركبت باص وفتحت الـ laptop")
print(result.loanword_count, result.latin_count, result.label)  # → 2 1 mixed
```
### 5.22 بيئات الاقتباس (QuotationAnalyzer)
مقاطع مقتبسة («…»، "…")، وأفعال النقل، والنسبة المقتبسة من النص.
```python
from aranorm.analysis import analyze_quotations
result = analyze_quotations('قال المتحدث: «سنعلن عن النتائج قريباً»، وأضاف أن "التأخير غير مبرر".')
print(result.label, result.quotation_types)  # → quoted {'standard_quotes': 1, 'angle_quotes': 1}
```
### 5.23 تفكيك اللواصق (PronounAnalyzer)
يفكك رمزاً واحداً إلى مقاطع سابقة / جذر / لواحق — لاحظ أنه يستقبل **رمزاً (token)** لا نصاً.
```python
from aranorm.analysis import PronounAnalyzer
result = PronounAnalyzer().analyze("وكتابهم")
print(result.prefixes, result.stem, result.suffixes, result.has_pronoun)  # → ['و'] كتاب ['هم'] True
```
### 5.24 تقرير الإملاء (SpellingAnalyzer)
تصحيحات حتمية للهمزة والألف والأخطاء المطبعية مع تشخيصات لكل كلمة؛ وتُستثنى مقاطع التعبيرات الاصطلاحية افتراضياً.
```python
from aranorm.analysis import analyze_spelling
report = analyze_spelling("مسئول الاعلان عن الحدث الاهمية سيتولى المهام")
print(report.spelling_issues_found, round(report.correct_ratio, 2))  # → 3 0.57
print([(c.word, c.replacement) for c in report.corrections])  # → [('الاعلان', 'الإعلان'), ('الاهمية', 'الأهمية'), ('مسئول', 'مسؤول')]
```
### 5.25 درجة الجودة المركبة (QualityScoreAnalyzer)
ثمانية مكونات موزونة → درجة واحدة بين 0–100 مع مشكلات واقتراحات.
```python
from aranorm.analysis import analyze_quality
result = analyze_quality("هذا تقرير رسمي واضح، يعرض النتائج بدقة ويختم بتوصيات محددة.")
print(round(result.score, 1), result.label)  # → 84.1 good
```
### 5.26 التفصيل اللغوي الكامل (TextAnalyzer)
أداة العمل الأساسية: 27 حقلاً من الأعداد والنسب والترددات والتعقيد وتلميح إلى اللهجة.
```python
from aranorm.analysis import TextAnalyzer
result = TextAnalyzer().analyze("أنا والله سعيد جداً بهذا النتيجة الرائعة")
print(result.content_words, result.estimated_complexity, result.dialect_hint)  # → ['سعيد', 'جدا', 'النتيجة', 'الرائعة'] moderate None
```
### 5.27 الأسلوب / السجل اللغوي (StyleAnalyzer)
مؤشر بإشارة (signed): مؤشرات الرسمية ترفعه؛ وإشارات العامية والرقمية تخفضه.
```python
from aranorm.analysis import analyze_style
formal = analyze_style("علاوة على ذلك فإن النتائج مؤكدة، حيثما نظرت، لذا كي نستنتج")
casual = analyze_style("يلا حبيبي شو الجديد 😍👍")
print(formal.label, "|", casual.label)  # → formal | informal
```
### 5.28 مقارنة نصين (TextComparator)
أربعة أبعاد تشابه تُطوى في درجة واحدة مع حكم لفظي.
```python
from aranorm.analysis import TextComparator
result = TextComparator().compare(
    "أنا أحب اللغة العربية وأدرسها كل يوم", "أنا أعشق اللغة العربية وأتعلمها باستمرار")
print(round(result.overall_similarity, 2), result.verdict)  # → 0.37 somewhat_similar
```
### 5.29 تشابه جميع الأزواج (TextSimilarityMatrix)
يشغِّل المقارن على كل زوج ويرتّب الأقرب — إزالة التكرار على نطاق المجموعة النصية (corpus).
```python
from aranorm.analysis import TextSimilarityMatrix
texts = ["أعلنت الوزارة عن خطة إسكانية جديدة", "الخطة الإسكانية أعلنت عنها الوزارة",
         "فاز الفريق بالبطولة بعد مباراة قوية"]
result = TextSimilarityMatrix().analyze(texts)
print(result.closest[0].index_a, result.closest[0].index_b, round(result.closest[0].similarity, 2))  # → 0 1 0.35
```
### 5.30 فروق ما غيّره التطبيع (TextDiffReport)
تدقيق على مستوى الرموز بين النص الأصلي ومخرجات خط المعالجة.
```python
from aranorm import ArabicNormalizationPipeline
from aranorm.analysis import TextDiffReport
original = "مسئول الاعلان سيتولى المهام"
audit = TextDiffReport.from_normalization(original, ArabicNormalizationPipeline().process(original))
print(audit.changed_count, [t.op for t in audit.diff if t.op != "equal"])  # → 2 ['replace', 'replace']
```
### 5.31 إحصاءات على مستوى المجموعة النصية (CorpusAnalyzer)
يجمع إحصاءات كلمات الوقف والكلمات الدلالية، وترددات المستندات، والتداخل الثنائي؛ ويستخرج `CorpusStopWordsBuilder` من المجموعة النصية نفسها كلمات وقف مجالية تُغذّى في `custom_stop_words`.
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
### 5.32 تقرير صحة المجموعة النصية (BatchAnalyzer)
توزيع اللغات، ونطاقات الجودة، ومجاميع الأخطاء الإملائية، والتوصيات — كلها في استدعاء واحد.
```python
from aranorm.analysis import analyze_batch
report = analyze_batch([
    "أعلنت الشركة عن أرباح قياسية هذا الربع بفضل نمو المبيعات.",
    "شو هالزحمة بالشارع اليوم، مو معقول!",
    "The quarterly report is attached."])
print(report.summary())  # → Corpus: 3 text(s), 21 words, avg quality 82.6/100 (0 spelling issue(s)).
print(report.quality_distribution.to_dict(), report.language_distribution)  # → {'excellent': 0, 'good': 3, 'fair': 0, 'poor': 0} {'arabic': 2, 'latin': 1}
```
### 5.33 مُوصِّف بمرور واحد عبر 22 محوراً (AnalysisProfiler)
كل المُحلِّلات أعلاه في استدعاء واحد، إضافة إلى رؤى عابرة للإشارات.
```python
from aranorm.analysis import profile_text
profile = profile_text("أليس العلم نوراً يهدي العقول؟ نعم، والجهل ظلام يعمي البصائر.")
print(len(profile.axes), profile.axes["rquestions"]["label"], len(profile.insights))  # → 22 interrogative-rich 5
```
## 6. المعالجة المتدفقة (streaming)
ملفات بملايين الأسطر: ذاكرة ثابتة، ومخرجات JSONL، ونقاط تفتيش (checkpoints) ذرية. التفاصيل في دليل [المعالجة المتدفقة](streaming.md).
### 6.1 تشغيل جلسة قابلة للاستئناف
المدخل نص واحد في كل سطر، والمخرج JSONL، ونقطة تفتيش بعد كل مقطع (chunk) يُثبَّت.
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
### 6.2 فحص نقطة تفتيش واستئنافها
يخبرك `StreamCheckpoint.load` أين توقفت عمليةٌ انهارت؛ ويكمل `run(resume=True)` من هناك — ويرفض الاستئناف إذا تغيّر ملف المصدر.
```python
from aranorm import StreamCheckpoint, fingerprint_file
checkpoint = StreamCheckpoint.load("checkpoint.json")
print(checkpoint.next_index, checkpoint.completed)  # → 5000 True (for a 5,000-line source)
print(fingerprint_file("corpus.txt")[:16])  # → 9f86d081884c7d65  (a mutated source raises StreamingSourceChangedError on resume)
```
## 7. الدفعات والتوسع
`process_batch`، و`process_iter`، وسياسات الفشل، وإعادة المحاولة (retry)، والإلغاء — العقود موثقة في مرجع [API](api.md).
### 7.1 دفعة متوازية مع شريط تقدم
يحدّ `batch_size` عدد العناصر قيد المعالجة؛ ويوازي `n_workers` التنفيذ عبر الخيوط مع الحفاظ على الترتيب.
```python
from aranorm import ArabicNormalizationPipeline
from aranorm.utils import ConsoleProgressCallback
results = ArabicNormalizationPipeline().process_batch(
    texts, batch_size=64, n_workers=4,
    progress_callback=ConsoleProgressCallback(prefix="Normalizing", width=30))
print(len(results))  # → 100 — same as len(texts), order preserved (bar renders on stderr)
```
### 7.2 التكرار المتدفق — ذاكرة ثابتة
تستهلك `process_iter` المولِّدات (generators) مقطعاً بعد مقطع؛ ولا يكون في أي لحظة سوى مقطع واحد قيد المعالجة.
```python
from aranorm import ArabicNormalizationPipeline
def lines(path):
    with open(path, encoding="utf-8") as fh:
        yield from fh
for result in ArabicNormalizationPipeline().process_iter(lines("corpus.txt"), batch_size=100):
    ...  # write, index, or forward — never hold the whole corpus
```
### 7.3 سياسات الفشل: skip، collect، fail_fast
اختر ما يحدث عندما يفشل أحد العناصر: إسقاطه، أو جمع كل الإخفاقات في استثناء (exception) واحد، أو الإيقاف الفوري.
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
### 7.4 معالِج التراجع (fallback) `on_error`
أعِد سلسلة بديلة لإعادة محاولة العنصر، أو أعِد `None` لتخطّيه.
```python
from aranorm import ArabicNormalizationPipeline
def fallback(index, text, exc):
    return "نص بديل" if index == 1 else None
results = ArabicNormalizationPipeline().process_batch(["أهلا", None, "مرحبا"], on_error=fallback)
print([r.normalized_text for r in results])  # → ['اهلا', 'نص بديل', 'مرحبا']
```
### 7.5 إعادات المحاولة المحدودة
تجمع `process_batch_retry` حالات الفشل، وتعيد محاولة كل عنصر في خيط واحد، ثم تُصدر تقريراً بالنتيجة.
```python
from aranorm import ArabicNormalizationPipeline, BatchRetryPolicy
report = ArabicNormalizationPipeline().process_batch_retry(
    texts, retry_policy=BatchRetryPolicy(max_retries=3, batch_size=64, n_workers=2))
print(len(report.results), report.failed_indices, report.retry_report["recovered_count"])
# → 100 [] 0 with clean input; on flaky input e.g. 997 [13] 1 — one item recovered, one failed for good
```
### 7.6 الإلغاء التعاوني
يقع الإلغاء (cancellation) بين العناصر عند حدود آمنة — لا تُقطَع خيوط العامل (worker) أبداً في منتصف مُعالِج.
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
### 7.7 المعالجة غير المتزامنة (async)
لحلقات الأحداث (event loops) في FastAPI/aiohttp — تعمل `process_async` في منفِّذ خيوط (thread executor)؛ وتطابق صيَغ الدفعات دلالات النسخة المتزامنة.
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
## 8. التصدير والتقارير
### 8.1 تصدير دفعة إلى CSV / JSON / JSONL — أو إلى سلاسل نصية
يكتب المُصدِّر (exporter) `BatchExporter` ملفات CSV بترميز `utf-8-sig` كي تعرض Excel العربية بشكل صحيح؛ أما الصيَغ `*_string` فتبقى في الذاكرة.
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
### 8.2 تسلسل (serialize) نتيجة واحدة
`to_dict` / `to_json` / `to_csv_row` على أي `NormalizationResult` — للواجهات البرمجية أو السجلات أو التصديرات لمرة واحدة.
```python
from aranorm import ArabicNormalizationPipeline
result = ArabicNormalizationPipeline().process("شلونك حبيبي؟")
print(result.to_dict()["dialect"])            # → GLF
print(result.to_json(indent=None)[:40])       # → {"original_text": "شلونك حبيبي؟", "norm
print(result.to_csv_row(["normalized_text", "dialect"]))  # → {'normalized_text': 'شلونك حبيبي?', 'dialect': 'GLF'}
```
### 8.3 التصدير التزايدي أثناء المعالجة المتدفقة
يكتب `StreamingBatchExporter` النتائج إلى مقبض ملف مفتوح كلما اكتملت الدفعات — وهو المحرك الكامن داخل `StreamingSession`.
```python
from aranorm.utils import StreamingBatchExporter
exporter = StreamingBatchExporter()
with open("out.jsonl", "w", encoding="utf-8") as fh:
    for chunk in chunks_of_texts:                    # your generator
        exporter.write_jsonl(pipeline.process_batch(chunk), fh)
        fh.flush()
```
### 8.4 حفظ لقطة خط المعالجة واستعادتها
جمِّد الإعدادات الدقيقة (وإصدار المكتبة) لجولات قابلة لإعادة الإنتاج؛ ويعرض `diff` ما تغيّر بين اللقطات (snapshots).
```python
from aranorm import PipelineConfig
from aranorm.core.snapshot import PipelineSnapshot
snapshot = PipelineSnapshot(config=PipelineConfig(preset="deep").to_dict(),
                            metadata={"purpose": "nightly-index"})
snapshot.save("pipeline-snapshot.json")
print(PipelineSnapshot.load("pipeline-snapshot.json").aranorm_version)  # → 1.27.0
```
### 8.5 المقاييس التشغيلية (metrics)
يسجّل كل خط معالجة عدادات الإنتاجية؛ خذ لقطة غير قابلة للتغيير للوحات المراقبة (dashboards).
```python
from aranorm import ArabicNormalizationPipeline
pipeline = ArabicNormalizationPipeline()
pipeline.process("أهلا"); pipeline.process("شلونك")
print(pipeline.metrics_snapshot().to_dict())  # → {'total_items': 2, 'succeeded': 2, 'failed': 0, 'total_time_ms': ..., 'throughput_per_second': ...}
```
## 9. الأداء
الممارسات والأرقام في دليل [الأداء](performance.md).
### 9.1 التخزين المؤقت (memoize) للمدخلات المتكررة (NormalizationCache)
ذاكرة مؤقتة (cache) LRU آمنة للخيوط — فالمجموعات النصية الاجتماعية مليئة بالتكرارات.
```python
from aranorm import ArabicNormalizationPipeline
from aranorm.utils import NormalizationCache
cache = NormalizationCache(ArabicNormalizationPipeline(), maxsize=10_000)
cache.process("شلونك؟")
cache.process("شلونك؟")   # cache hit — instant
print(cache.stats())  # → {'hits': 1, 'misses': 1, 'size': 1, 'maxsize': 10000, 'hit_rate': 0.5}
```
### 9.2 تطبيع مستند طويل جداً بالتقطيع
يُقسِّم `process_long_text` النص وفق ميزانية من الرموز (tokens)، ويطبِّع كل مقطع، ثم يدمج كل شيء في نتيجة واحدة.
```python
from aranorm import ArabicNormalizationPipeline
result = ArabicNormalizationPipeline().process_long_text("مرحبا بالعالم. " * 200, max_chunk_tokens=64)
print(len(result.normalized_text.split()))  # → 400
```
### 9.3 التقطيع اليدوي مع تراكب (overlap)
استخدم `chunk_text` عندما تحتاج إلى المقاطع الخام؛ ويضيف `TextChunker` إزاحات الأحرف والتقسيم الواعي بالجُمل.
```python
from aranorm.utils import chunk_text
chunks = chunk_text("جملة أولى. جملة ثانية. " * 40, max_tokens=20, overlap_tokens=4)
print(len(chunks))  # → 10
```
### 9.4 استدعاءات التقدّم (callbacks)
نفِّذ `on_start` / `on_item` / `on_finish`، أو استخدم المدمجات الجاهزة.
```python
from aranorm.utils import ConsoleProgressCallback, NoOpProgressCallback, TqdmProgressCallback
bar = ConsoleProgressCallback(prefix="demo", width=20)  # dependency-free ASCII bar
tqdm_bar = TqdmProgressCallback()                       # requires tqdm
noop = NoOpProgressCallback()                           # explicit no-op
```
### 9.5 اختر أرخص إعداد مسبق يؤدي الغرض
مُعالِجات أقل تعني نصوصاً أكثر في الثانية — قِس ببياناتك أنت، ولا تخمِّن.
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
## 10. التخصيص
### 10.1 كتابة مُعالِج مخصص
اصنع صنفاً فرعياً (subclass) من `TextProcessor`، ونفِّذ `transform`، وحدِّد `name` فريداً — يأتي التحقق من المدخلات وتسجيل الخطوات مجاناً. المزيد في دليل [المُعالِجات](processors.md).
```python
import re
from aranorm.processors import TextProcessor
class LaughterProcessor(TextProcessor):
    name = "normalize_laughter"
    def transform(self, text: str) -> str:
        return re.sub(r"(ه{3,}|خ{3,})", "ههه", text)  # هههههه → ههه
print(LaughterProcessor().process("ههههههه هذا مضحك"))  # → ههه هذا مضحك
```
### 10.2 تسجيله للبحث حسب الاسم
امنح المُعالِجات المخصصة أسماءً ثابتة — فهي أساس خطوط المعالجة المبنية على الإعدادات والإضافات (plugins).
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
### 10.3 بناء خط المعالجة خطوة بخطوة
يبدأ الباني (builder) من أساس `light` معطِّلاً كل شيء، ولا يفعّل إلا ما تسمّيه — وتُرفض الأخطاء الإملائية في الأسماء قبل تشغيل أي شيء.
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
### 10.4 دمج الإعدادات ونسخها
يعمل `merge` حقلاً بحقل (واعياً للتداخل) ولا يعدّل أيّاً من الطرفين أبداً؛ بينما يستخرج `copy_with` صيغاً مشتقة.
```python
from aranorm import PipelineConfig
base = PipelineConfig(preset="light", remove_diacritics=False)
merged = base.merge({"remove_diacritics": True})
print(merged.remove_diacritics, merged.preset.value)   # → True light
variant = base.copy_with(preset="social_media", clean_emojis=True)
print(variant.preset.value, variant.clean_emojis)      # → social_media True
```
### 10.5 تحميل الإعدادات من ملف
JSON أو YAML (تحتاج YAML إلى PyYAML)؛ وتُرفض المفاتيح المجهولة حتى لا تمر الأخطاء الإملائية بصمت.
```python
from aranorm import PipelineConfig
with open("config.json", "w", encoding="utf-8") as fh:
    fh.write(PipelineConfig(preset="deep").to_json())
print(PipelineConfig.from_file("config.json").preset.value)  # → deep
```
## 11. الأخطاء
كل خطأ في AraNorm يرث من `AraNormError` — التقط هذا الصنف لتوحيد نقطة الاعتراض. الوصفات حسب الصنف:
### 11.1 InvalidTextError — قيم مدخلات سيئة
مدخل ليس سلسلة نصية، أو نص يتجاوز الحد الأقصى، أو بايتات معدومة (null) — الحدود و`reject_null_bytes` تأتي من `ResourceLimits`.
```python
from aranorm import ArabicNormalizationPipeline, InvalidTextError
try:
    ArabicNormalizationPipeline().process(None)
except InvalidTextError as exc:
    print("bad input:", exc)  # → bad input: text must be str, got NoneType
# embedded null bytes are rejected the same way: process("مرحبا\x00")
# → InvalidTextError: text contains a null byte
```
### 11.2 ConfigurationError — إعدادات غير متسقة
يرفعه `PipelineConfig.validate()` (يستدعيه مُنشِئ خط المعالجة تلقائياً).
```python
from aranorm import PipelineConfig, StopWordsConfig, ConfigurationError
try:
    PipelineConfig(stop_words_config=StopWordsConfig(scope="dialect_aware")).validate()
except ConfigurationError as exc:
    print(exc)  # → stop_words_config.scope='dialect_aware' requires at least one dialect code ...
```
### 11.3 BatchProcessingError — فشل عنصر أو أكثر في الدفعة
يحمل `failed_indices`، و`errors` لكل فهرس، و`results` الناجحة في وضع collect.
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
### 11.4 ProcessingCancelledError — إيقاف تعاوني
يُرفع عندما يُلغى `CancellationToken` الذي مررته في منتصف الدفعة.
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
### 11.5 ProcessingTimeoutError — ميزانيتك الزمنية
تعرض المكتبة هذا الصنف بوصفه نوع العقد الخاص بإخفاقات الميزانية الزمنية؛ غلِّف الاستدعاءات الطويلة بمنفِّذ من المكتبة القياسية وارفعه بنفسك.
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
### 11.6 ProcessorNotFoundError — اسم مُعالِج غير معروف
يرفعه `ProcessorRegistry.get` عندما لا يكون الاسم مسجلاً من قبل.
```python
from aranorm import ProcessorRegistry, ProcessorNotFoundError
try:
    ProcessorRegistry().get("does_not_exist")
except ProcessorNotFoundError as exc:
    print(str(exc)[:45])  # → processor 'does_not_exist' is not registe
```
### 11.7 IntegrationUnavailableError — تكامل اختياري غير مثبَّت
يُرفع عندما يكون تكامل (integration) اختياري مطلوب صراحةً (CAMeL، transformers…) غير متوفر.
```python
from aranorm import IntegrationUnavailableError
from aranorm.stages.dialect_id import DialectIdentifier
try:
    DialectIdentifier(use_camel_tools=True).identify("نص")
except IntegrationUnavailableError:
    print("install first: pip install 'aranorm[camel]'")
```
### 11.8 عائلة StreamingSessionError
`StreamingSessionError` (عام) · `CheckpointError` (نقطة تفتيش مفقودة أو غير مطابقة) · `StreamingSessionConflictError` (عملية أخرى تملك القفل) · `StreamingSourceChangedError` (تغيّر المصدر في منتصف الجلسة).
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
### 11.9 DataLoadError وNormalizationError وDialectDetectionError — إخفاقات نادرة
`DataLoadError` عندما يتعذر تحميل ملف بيانات مضمَّن؛ و`NormalizationError` عندما يعجز مُعالِج عن تحويل المدخل؛ و`DialectDetectionError` عندما يفشل التعريف بشكل غير متوقع.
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
## 12. الحالات الحدية (edge cases)
المدخلات الواقعية تكسر خطوط المعالجة الساذجة — تُظهر هذه الوصفات بالضبط ما يفعله AraNorm. المزيد في دليل [استكشاف الأخطاء وإصلاحها](troubleshooting.md).
### 12.1 السلاسل الفارغة والمكوَّنة من فراغات فقط
لا انهيار أبداً — تحصل على نتيجة فارغة بلهجة `"UNK"`.
```python
from aranorm import ArabicNormalizationPipeline
pipeline = ArabicNormalizationPipeline()
print(repr(pipeline.process("").normalized_text), pipeline.process("").dialect)  # → '' UNK
print(repr(pipeline.process("   ").normalized_text))                            # → ''
```
### 12.2 النص غير العربي والنص المكوَّن من رموز تعبيرية فقط
يمر النص اللاتيني عبر الإعداد المسبق `standard` دون تغيير؛ وتنجو الرموز التعبيرية (emojis) ما لم يُضبط `clean_emojis=True`. لا دليل نصي → اللهجة `UNK`.
```python
from aranorm import ArabicNormalizationPipeline
pipeline = ArabicNormalizationPipeline()
latin = pipeline.process("Hello world this is English text")
print(repr(latin.normalized_text), latin.dialect)   # → 'Hello world this is English text' UNK
emoji = pipeline.process("😊😂👍")
print(repr(emoji.normalized_text), emoji.dialect)   # → '😊😂👍' UNK
```
### 12.3 النص مختلط اللغات
احصل أولاً على تفصيل النظم الكتابية (scripts)، ثم قرر كيفية المعالجة.
```python
from aranorm.utils import LanguageDetector
detailed = LanguageDetector().detect_detailed("مرحبا hello")
print(detailed.label, detailed.arabic_ratio, detailed.latin_ratio)  # → mixed 0.5 0.5
# then: PipelineConfig(preset="standard", remove_non_arabic=True) keeps only the Arabic half
```
### 12.4 النص الطويل جداً
إما التقطيع عبر `process_long_text`، أو رفع سقف `ResourceLimits` (الافتراضي: 1,000,000 حرف لكل نص).
```python
from aranorm import ArabicNormalizationPipeline
result = ArabicNormalizationPipeline().process_long_text(
    "جملة طويلة. " * 2000, max_chunk_tokens=512, overlap_tokens=16)
print(len(result.applied_steps) > 0)  # → True   (applied_steps is the union across chunks)
```
### 12.5 الأرقام والعملات والتواريخ والهواتف — والنظم الرقمية المختلطة
مُعالِجات مخصصة تُطبِّع كل نمط أو تحجبه (mask)؛ ويوحِّد `normalize_digits` (مفعَّل افتراضياً) النظم الرقمية المختلطة.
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
### 12.6 الحفاظ على الروابط والبريد الإلكتروني والوسوم (hashtags) والإشارات (mentions)
لكلٍّ من الأربعة أعلام مستقلة؛ وينزع `clean_hashtags=True` رمز `#` لكنه يُبقي الكلمة.
```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
keep = ArabicNormalizationPipeline(PipelineConfig(
    preset="standard", clean_urls=False, clean_emails=False, clean_hashtags=False))
print(keep.process("زوروا https://example.com #جميل").normalized_text)  # → زوروا https: //example. com #جميل
# (the spacing processor adds air after ":" and "." — disable fix_spacing too for byte-exact URLs)
strip = ArabicNormalizationPipeline(PipelineConfig(preset="standard", clean_hashtags=True))
print(strip.process("خبر عاجل #الرياض").normalized_text)  # → خبر عاجل الرياض
```
### 12.7 شاهد بالضبط أي المُعالِجات عملت
يسجّل `emit_steps_trace=True` أثراً مرتباً من `(step, action)` لكل نص — لا يُقدَّر بثمن عند تدقيق سبب سلوك غير متوقع لإعداد مسبق.
```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="light", emit_steps_trace=True))
print(pipeline.process("أهلا").steps_trace[:3])
# → [('normalize_whitespace', 'record'), ('normalize_unicode', 'record'), ('normalize_ligatures', 'record')]
```
## 13. التكاملات
توجد المهايئات (adapters) في `aranorm.integrations` — ويحمي كلٌّ منها استيراد الطرف الثالث الخاص به. الدليل: [التكاملات](integrations.md).
### 13.1 pandas — تطبيع عمود في DataFrame
عندما تكون مجموعة نصوصك موجودة أصلاً في DataFrame وتريد عموداً جديداً مُطبَّعاً.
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
### 13.2 scikit-learn — كلمات الوقف لأدوات المتجهات (vectorizers)
زوِّد `TfidfVectorizer` / `CountVectorizer` بقوائم كلمات الوقف الخاصة بـ AraNorm.
```python
from aranorm.integrations import SklearnStopWordsAdapter
stop_words = SklearnStopWordsAdapter().to_sklearn_set("universal")
print(len(stop_words))  # → 2295
# TfidfVectorizer(stop_words=list(stop_words))  — import sklearn under its own guard
```
### 13.3 NLTK — قوائم كلمات الوقف
يعمل دون تثبيت NLTK؛ وتُدمج `merge_with_nltk()` قائمة NLTK العربية الخاصة عند توفرها.
```python
from aranorm.integrations import NLTKStopWordsAdapter
print(len(NLTKStopWordsAdapter().to_nltk_list("universal")))  # → 2295
```
### 13.4 spaCy — إثراء مجموعة كلمات الوقف لخط معالجة
اجعل خط معالجة spaCy العربي الفارغ يعامل كلمات الوقف في AraNorm ككلمات وقف.
```python
try:
    import spacy
    from aranorm.integrations import SpacyStopWordsAdapter
    nlp = SpacyStopWordsAdapter().enrich_spacy(spacy.blank("ar"), scope="universal")
    print(len(nlp.Defaults.stop_words) > 2000)  # → True
except ImportError:
    print("pip install spacy first")
```
HuggingFace مدعوم أيضاً: `from aranorm.integrations import HuggingFaceNormalizer` (يتطلب `pip install datasets`)، ثم `normalizer.normalize_dataset(dataset, text_column="text")`.
## 14. أوامر CLI من سطر واحد
يعكس أمر `aranorm` واجهة Python البرمجية بـ 52 أمراً فرعياً (المرجع الكامل في [واجهة سطر الأوامر (CLI)](cli.md)). الأكثر فائدة:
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
**إلى أين تتجه بعد ذلك:** [الإعدادات](configuration.md) · [المُعالِجات](processors.md) · [كلمات الوقف](stopwords.md) · [التحليل](analysis.md) · [المعالجة المتدفقة](streaming.md) · [واجهة سطر الأوامر (CLI)](cli.md) · [API](api.md) · [استكشاف الأخطاء وإصلاحها](troubleshooting.md) — طبخاً موفقاً، وبالهناء والشفاء!
