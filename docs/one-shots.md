# One-shot analysis functions

> **33 one-shot `analyze_*` functions** — one per analysis engine, importable
> from `aranorm.analysis` **and directly from the top-level `aranorm` namespace
> since 1.21.0** (`import aranorm; aranorm.analyze_sentiment(...)`), all
> dependency-free, all deterministic, every example below executed against the
> shipped package (v1.24.0).

One-shot functions are the fastest way to get an answer:

```python
from aranorm.analysis import analyze_sentiment

result = analyze_sentiment("أنا سعيد جداً بالنتيجة")
result.label          # 'positive'
result.to_dict()      # plain dict
result.to_json()      # JSON string
```

Every one-shot wraps exactly one engine class (`analyze_sentiment` →
`SentimentAnalyzer`, `analyze_topics` → `TopicClassifier`, …). When you need
custom configuration or batch helpers, instantiate the class instead — each
section below names its engine class.

---

## Top-level access (since 1.21.0)

All 33 functions are promoted to the top-level package — no second import
needed:

```python
import aranorm

sentiment = aranorm.analyze_sentiment("أنا سعيد جداً بالنتيجة")
sentiment.label                        # 'positive'
sentiment.score                        # 0.9

readability = aranorm.analyze_readability("الشمس نجم كبير يشرق كل صباح ويغيب كل مساء")
readability.readability_label          # 'easy'
readability.score                      # 72.22
readability.word_count                 # 9

topics = aranorm.analyze_topics("فاز المنتخب بالمباراة النهائية بعد هدف رائع في الدقيقة الأخيرة")
topics.primary_topic                   # 'sport'
topics.confidence                      # 1.0

diff = aranorm.analyze_diff("ذهب أحمد إلى السوق صباحاً", "ذهب أحمد إلى المكتبة صباحاً")
diff.similarity_ratio                  # 0.8
diff.changed_count                     # 1

report = aranorm.analyze_batch(["أنا سعيد بالنجاح", "أنا حزين من الخبر"])
sorted(report.to_dict())
# ['avg_quality_score', 'avg_readability', 'corpus_lexical_diversity',
#  'dialect_distribution', 'language_distribution', 'quality_distribution',
#  'recommendations', 'spelling_issues_total', 'texts_count', 'top_issues',
#  'total_chars', 'total_tokens', 'unique_words']
```

`aranorm.analyze_*` and `aranorm.analysis.analyze_*` are the same objects
(verified by `test_top_level_oneshots.py`), so either import path gives
identical results. Engine classes and result types remain in
`aranorm.analysis`.

## Quick reference

| One-shot function | Engine class | Result type |
|---|---|---|
| `analyze_sentiment(text)` | `SentimentAnalyzer` | `SentimentResult` |
| `analyze_emotions(text)` | `EmotionAnalyzer` | `EmotionAnalysisResult` |
| `analyze_quality(text)` | `QualityScoreAnalyzer` | `TextQualityScore` |
| `analyze_spelling(text)` | `SpellingAnalyzer` | `SpellingReport` |
| `analyze_readability(text)` | `ArabicReadabilityAnalyzer` | `ReadabilityResult` |
| `analyze_entities(text)` | `EntityAnalyzer` | `EntityAnalysisResult` |
| `analyze_idioms(text)` | `IdiomAnalyzer` | `IdiomAnalysisResult` |
| `analyze_pronoun(token)` | `PronounAnalyzer` | `PronounAnalysisResult` |
| `analyze_keywords(text)` | `KeywordExtractor` | `KeywordResult` |
| `analyze_topics(text)` | `TopicClassifier` | `TopicClassificationResult` |
| `analyze_word_frequency(text)` | `WordFrequencyProfiler` | `WordFrequencyResult` |
| `analyze_complexity(text)` | `ComplexityAnalyzer` | `ComplexityResult` |
| `analyze_style(text)` | `StyleAnalyzer` | `StyleAnalysisResult` |
| `analyze_coherence(text)` | `CoherenceAnalyzer` | `CoherenceScore` |
| `analyze_summary(text)` | `ArabicTextSummarizer` | `SummaryResult` |
| `analyze_profile(text)` | `AnalysisProfiler` | `ProfilerResult` |
| `analyze_similarity(a, b)` | `TextComparator` | `SimilarityResult` |
| `analyze_similarity_matrix(texts)` | `TextSimilarityMatrix` | `SimilarityMatrixResult` |
| `analyze_diff(source, target)` | `TextDiffReport` | `TextDiffResult` |
| `analyze_corpus(texts)` | `CorpusAnalyzer` | `CorpusAnalysisResult` |
| `analyze_batch(texts)` | `BatchAnalyzer` | `BatchAnalysisReport` |
| `analyze_dates(text)` | `DateAnalyzer` | `DateResult` |
| `analyze_numeric(text)` | `NumericAnalyzer` | `NumericResult` |
| `analyze_figurative(text)` | `FigurateAnalyzer` | `FigurativeResult` |
| `analyze_wordplay(text)` | `WordPlayAnalyzer` | `WordplayResult` |
| `analyze_rhythm(text)` | `RhythmAnalyzer` | `RhythmResult` |
| `analyze_rquestions(text)` | `RhetoricalQuestionAnalyzer` | `RhetoricalQuestionsResult` |
| `analyze_contrast(text)` | `ContrastAnalyzer` | `ContrastResult` |
| `analyze_anaphora(text)` | `AnaphoraAnalyzer` | `AnaphoraResult` |
| `analyze_root_density(text)` | `RootDensityAnalyzer` | `RootDensityResult` |
| `analyze_fillers(text)` | `FillerAnalyzer` | `FillerResult` |
| `analyze_loanwords(text)` | `LoanwordAnalyzer` | `LoanwordResult` |
| `analyze_quotations(text)` | `QuotationAnalyzer` | `QuotationResult` |

---

## New in 1.20.0 (14 functions)

### `analyze_sentiment(text)`

Polarity score in `[-1, 1]` with a `positive` / `neutral` / `negative` label and
a 0–1 confidence. Engine: `SentimentAnalyzer(negation_window=3,
neutral_threshold=0.05, sentence_level=True)` — customize when negation handling
or sentence-level scoring must differ.

```python
from aranorm.analysis import analyze_sentiment

analyze_sentiment("أنا سعيد جداً بالنتيجة").score     # 0.9
analyze_sentiment("أنا سعيد جداً بالنتيجة").label     # 'positive'
analyze_sentiment("أنا سعيد جداً بالنتيجة").confidence  # 0.52
analyze_sentiment("هذا عمل سيء جداً ومزعج").score     # -0.9
```

### `analyze_entities(text)`

Named entities with character spans: `person`, `location`, `organization`,
`money`, `date`, `phone`. Engine: `EntityAnalyzer`.

```python
from aranorm.analysis import analyze_entities

result = analyze_entities("التقى الدكتور أحمد علي بسميرة في القاهرة صباح أمس")
[(s.text, s.entity_type) for s in result.entities]
# [('أحمد علي بسميرة', 'person'), ('القاهرة', 'location')]
result.person_count    # 1
result.entity_count    # 2
```

### `analyze_idioms(text)`

Discourse idioms with category attribution (دعاء، استدراك، زمن، …). Engine:
`IdiomAnalyzer`.

```python
from aranorm.analysis import analyze_idioms

result = analyze_idioms("إن شاء الله سافر غداً على أي حال")
[(s.canonical, s.category) for s in result.idioms]
# [('إن شاء الله', 'دعاء'), ('على أي حال', 'استدراك')]
result.idiom_count     # 2
```

### `analyze_pronoun(token)`

Clitic decomposition of a **single token** into prefix / stem / suffix segments
with grammar descriptions. Engine: `PronounAnalyzer`.

```python
from aranorm.analysis import analyze_pronoun

result = analyze_pronoun("كتابهم")
[(s.text, s.role) for s in result.segments]   # [('كتاب', 'stem'), ('هم', 'suffix')]
result.stem                                   # 'كتاب'
```

### `analyze_keywords(text)`

Top keywords ranked by TF (optionally TF-IDF when a reference corpus is set).
Engine: `KeywordExtractor(top_n=10, min_freq=1, min_word_length=3)`.

```python
from aranorm.analysis import analyze_keywords

result = analyze_keywords("الطاقة الشمسية مصدر مهم للطاقة النظيفة والطاقة المتجددة")
result.keywords[0]    # ('الطاقة', 0.625)
result.keyword_count  # 8
```

### `analyze_topics(text)`

Lexicon-based topic classification across the 14 built-in topics (`legal`,
`sport`, `medical`, …). Engine: `TopicClassifier(topics=None, min_word_length=3)`.

```python
from aranorm.analysis import analyze_topics

result = analyze_topics("المحامي حضر جلسة المحكمة بعد الاطلاع على القانون")
result.primary_topic   # 'legal'
result.confidence      # 1.0
```

### `analyze_readability(text)`

Arabic readability score (0–100) with a label ladder
`very_easy → easy → moderate → complex → very_complex`. Engine:
`ArabicReadabilityAnalyzer`.

```python
from aranorm.analysis import analyze_readability

result = analyze_readability("ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.")
result.score             # 72.22
result.readability_label  # 'easy'
result.word_count         # 9
```

### `analyze_summary(text)`

Extractive summarization scored by keyword density with a first-position boost.
Engine: `ArabicTextSummarizer(ratio=0.3)` — or pass `max_sentences=3` for a
fixed budget.

```python
from aranorm.analysis import analyze_summary

text = "العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. من جد وجد. ومن زرع حصد. النجاح يحتاج صبراً."
result = analyze_summary(text)
result.summary_text             # 'العلم نور. يفتح العقل أبواب الفهم.'
result.compression_ratio        # 0.3333
result.summary_sentence_count   # 2
```

### `analyze_word_frequency(text)`

Token/type statistics, a ranked frequency table and lexical-density metrics
(TTR, corrected TTR, Zipf exponent). Engine: `WordFrequencyProfiler(top_n=20)`.

```python
from aranorm.analysis import analyze_word_frequency

result = analyze_word_frequency("العلم نور والعلم حياة. العلم يرفع صاحبه.")
(result.frequency_table[0].word, result.frequency_table[0].count)   # ('العلم', 2)
result.frequency_table[0].rank                                      # 1
result.total_tokens                                                 # 7
result.unique_types                                                 # 6
```

### `analyze_profile(text)`

The full report card: one call runs **all 22 analysis axes** (sentiment,
coherence, quality, readability, style, emotions, word frequency, topics,
rhythm, figurative language, numbers, dialect, entities, quotations,
loanwords, root density, contrast, fillers, complexity, rhetorical questions,
anaphora, wordplay) and returns per-axis dicts plus automatic Arabic-language
insights. Engine: `AnalysisProfiler` (alias `profile_text`).

```python
from aranorm.analysis import analyze_profile

result = analyze_profile("شكراً لك على المساعدة السريعة. لكن هناك مشكلة صغيرة في التوقيت.")
len(result.axes)                        # 22
result.axes["sentiment"]["label"]       # 'negative'
result.axes["sentiment"]["score"]       # -0.3273
result.insights[0].message              # 'النص يوظف تنوعًا جذريًا واسعًا — معجم لغوي ثري.'
```

### `analyze_corpus(texts)`

Corpus-wide stop-word vs content-word statistics: ratios, top content words,
vocabulary sizes and document frequencies. Accepts any iterable of strings
(list, generator, file lines). Engine: `CorpusAnalyzer(top_n=20)`.

```python
from aranorm.analysis import analyze_corpus

result = analyze_corpus(["أنا سعيد اليوم", "هو يعمل بجد"])
result.document_count           # 2
result.corpus_stop_word_ratio   # 0.6667
result.total_content_words      # 2
result.top_content_words[:2]    # [('سعيد', 1), ('يعمل', 1)]
```

### `analyze_similarity(text_a, text_b)`

Two-text similarity across four dimensions (token Jaccard, cosine, content
Jaccard, stop-word overlap) fused into `overall_similarity` with a verdict
(`identical` / `very_similar` / `similar` / `somewhat_similar` / `different`).
Engine: `TextComparator`.

```python
from aranorm.analysis import analyze_similarity

result = analyze_similarity("أنا سعيد اليوم", "أنا فرحان اليوم")
(result.overall_similarity, result.verdict)   # (0.1, 'different')
result.jaccard_similarity                     # 0.5
result.shared_tokens                          # frozenset({'اليوم', 'أنا'})
```

### `analyze_similarity_matrix(texts)`

All pairwise similarities across a collection with `closest` pairs ranked
descending. Engine: `TextSimilarityMatrix`.

```python
from aranorm.analysis import analyze_similarity_matrix

result = analyze_similarity_matrix(["نص واحد", "نص واحد آخر", "مختلف تماما"])
(result.text_count, result.pair_count)                          # (3, 3)
(result.closest[0].index_a, result.closest[0].index_b)          # (0, 1)
result.closest[0].similarity                                    # 0.6369
result.closest[0].verdict                                       # 'similar'
```

### `analyze_diff(source, target)`

Token-level diff with inserted / deleted / changed counts and a similarity
ratio. Engine: `TextDiffReport` (helper `TextDiffReport.from_normalization(source,
normalization_result)` diffs a text against its normalization output).

```python
from aranorm.analysis import analyze_diff

result = analyze_diff("أنا سعيد", "أنا فرحان")
(result.is_identical, result.changed_count, result.similarity_ratio)  # (False, 1, 0.5)
result.inserted_count                                                 # 0
result.deleted_count                                                  # 0
```

---

## The pre-existing one-shots (19 functions)

```python
from aranorm.analysis import (
    analyze_quality, analyze_spelling, analyze_emotions, analyze_style,
    analyze_coherence, analyze_complexity, analyze_figurative,
    analyze_wordplay, analyze_rhythm, analyze_rquestions, analyze_contrast,
    analyze_anaphora, analyze_root_density, analyze_fillers,
    analyze_loanwords, analyze_numeric, analyze_quotations, analyze_dates,
    analyze_batch,
)
```

Each with one executed example:

```python
analyze_quality("هذا نص عربي واضح ومفهوم.").score            # 84.1
analyze_spelling("مسئول الاعلان عن الحدث الاهمية").corrections  # 3 corrections
analyze_emotions("هذا نجاح رائع وممتاز").dominant_emotion     # 'joy'
analyze_style("كي ننجز لذا نبني وبالتالي نستمر").label         # 'formal'
analyze_complexity("وبالرغم من الصعوبات، استطاعت المؤسسات تحقيق أهدافها").avg_word_length  # 6.285714285714286
analyze_figurative("شجاع كالأسد، والجبال ثابتة والرمال تزول").label  # 'moderate'
analyze_wordplay("العلم يبني صاحبه، والعمل يرفع صاحبه").label  # 'moderate'
analyze_rhythm("مرّت السنون ورد. ثم جاءت الأخبار وسرد. ولم يبقَ إلا الفرد.").label  # 'semi_rhythmic'
analyze_rquestions("أليس الوقت قد حان؟ ألم نقل لكم؟ هل تدري؟").inversion_questions  # 1
analyze_contrast("العلم نور والجهل ظلام").unique_pairs        # 2
analyze_anaphora("جاء الرجل. هو يمشي بسرعة. كتابه مفيد.").label  # 'moderate'
analyze_root_density("كتب الطالب دروسه وكتب واجبه").unique_roots  # 3
analyze_fillers("يعني الموضوع ده يعني حلو يعني").filler_count  # 3
analyze_loanwords("استخدمت الـlaptop في المكتب ودخلت على الinternet").latin_count  # 2
analyze_numeric("ارتفع السعر 20% إلى 50 ريال").currency_count  # 1
analyze_quotations("قال المدير: «سنحقق النمو المستهدف هذا العام»").label  # 'quoted'
analyze_dates("اجتماع يوم 1447/04/15 هـ").years               # [1447]
analyze_coherence("المجتمع الذي يحترم العلم يتقدم. والعلم أساس كل تطور حقيقي.").label  # 'fragmented'
analyze_batch(["نص أول قصير", "نص ثانٍ قصير"]).texts_count     # 2
```

Full per-engine documentation: [Analysis toolkit](analysis.md). CLI equivalents:
[CLI reference](cli.md).

---

## JSON export and integration

Every result exposes `to_dict()` and `to_json(indent=2, ensure_ascii=False)`,
so one-shots drop straight into logs, HTTP responses or pandas frames:

```python
import json
import aranorm.analysis as A

payload = json.loads(A.analyze_readability("ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.").to_json())
payload["readability_label"]     # 'easy'
```

Combine with the pipeline — normalize first, analyze after, or diff one against
the other:

```python
import aranorm
from aranorm.analysis import TextDiffReport

pipeline = aranorm.ArabicNormalizationPipeline.from_preset("standard")
result = pipeline.process("الســـلامُ عليكم")
report = TextDiffReport.from_normalization("السلام عليكم", result)
report.is_identical     # True
```

Python 3.9+ compatible, zero dependencies, deterministic output — the same
input always returns the same numbers.
