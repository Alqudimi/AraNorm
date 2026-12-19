# أدوات المجموعات النصية بالاستدعاء الواحد (`corpus`, `overlap`, `corpus_compare`, `corpus_stopwords`, `diff`, `diff_from_normalization`, `matrix`)

> **English:** [The One-Call Corpus Toolkit](../corpus.md)

> **ملاحظة النسخة:** طُرحت في **1.46.0** فوق المحركات التي يوفرها دائماً
> الحزمة الفرعية `analysis` (`CorpusAnalyzer`، `CorpusStopWordsBuilder`،
> `TextDiffReport`، `TextSimilarityMatrix`) — تنفيذ واحد، وكل نقاط
> الدخول، دون أي انحراف.

سبع دوال تجيب عن سؤال «كيف تبدو هذه *المجموعة* من النصوص العربية — وكيف
يختلف نصان عن بعضهما؟» في استدعاء واحد: إحصاءات المجموعة، التداخل
الثنائي، مقارنة مجمعين، استخراج كلمات وقف للمجال، فروقات على مستوى
الرموز، ومصفوفات تشابه كاملة — وكل ذلك حتمي بالكامل: بلا نماذج، بلا
شبكة، بلا عشوائية.

```python
from aranorm import corpus, diff, overlap, matrix

docs = [
    "الطالب في المدرسة يكتب الدرس",
    "الطالب في الصف يقرأ الكتاب",
    "المهندس يصمم الجسر الحديدي",
]

stats = corpus(docs)
stats.document_count          # 3
stats.corpus_stop_word_ratio  # 0.1429
stats.lexical_diversity       # 0.9167

pair = diff("أنا سعيد", "أنا فرحان")
pair.changed_count            # 1

mx = matrix(["نص واحد", "نص واحد آخر", "مختلف تماما"])
mx.closest[0].index_a         # 0
```

---

## 1. البداية السريعة: `corpus`

يجمع إحصاءات كلمات الوقف وكلمات المحتوى عبر المجموعة — إجماليات شاملة
وجداول تكرار وتفصيل لكل مستند ومقاييس تنوع في سجل واحد.

```python
from aranorm import corpus

docs = [
    "الطالب في المدرسة يكتب الدرس",
    "الطالب في الصف يقرأ الكتاب",
    "المهندس يصمم الجسر الحديدي",
]

stats = corpus(docs)
stats.document_count          # 3
stats.total_tokens            # 14
stats.total_stop_words        # 2
stats.total_content_words     # 12
stats.corpus_stop_word_ratio  # 0.1429
stats.lexical_diversity       # 0.9167
stats.stop_word_vocabulary_size   # 1
stats.content_word_vocabulary_size  # 11
stats.average_stop_word_ratio     # 0.1333

stats.top_content_words[:2]   # [('الطالب', 2), ('المدرسة', 1)]
stats.top_stop_words[:1]      # [('في', 2)]

doc0 = stats.documents[0]
doc0.total_tokens             # 5
doc0.stop_word_count          # 1
doc0.content_word_count       # 4
doc0.content_words            # ['الطالب', 'المدرسة', 'يكتب', 'الدرس']
doc0.stop_words_found         # {'في'}
```

**المعاملات:** `corpus(texts, top_n=20)` — يحدد `top_n` سقف جدولي
`top_stop_words` / `top_content_words`.

**عقد المدخل:** أي كائن قابل للتكرار من مستندات `str` (قائمة، مولد،
أسطر ملف). المستندات الفارغة أو البيضاء تُتخطى في المحرك؛ و`corpus([])`
صالح ويعيد نتيجة صفرية المستندات. الأعضاء غير النصية أو تمرير `str`
واحد يرفعان `InvalidTextError`.

## 2. البداية السريعة: `overlap`

التداخل المعجمي الثنائي وتميّز كل مستند. تُقارن المستندات بتشابه
جاكارد لمفردات المحتوى (بعد إزالة كلمات الوقف). منذ 1.46.0 يُضمن أن
الزوجين الأعلى/الأدنى تطابقان مفاتيح `"i,j"` في `overlap_matrix` —
محرك ما قبل 1.46.0 كان يفكّ الزوج من الفهرس المسطح بقسمة بعرض صف
ثابت، فقد يبلّغ عن مستند مقارَن *بنفسه* (مثل `(1, 1)` بدل `(1, 2)`
الحقيقية على مجموعة من ثلاثة مستندات).

```python
from aranorm import overlap

res = overlap([
    "الطالب في المدرسة يكتب الدرس",
    "الطالب في الصف يقرأ الكتاب",
    "المهندس يصمم الجسر الحديدي",
])

res.document_count          # 3
res.overlap_matrix          # {'0,1': 0.1429, '0,2': 0.0, '1,2': 0.0}
res.average_similarity      # 0.0476
res.most_similar_pair       # (0, 1, 0.1429)
res.least_similar_pair      # (0, 2, 0.0)

res.distinctiveness[0].only_in_this_document  # ['الدرس', 'المدرسة', 'يكتب']
res.distinctiveness[0].shared_vocabulary      # ['الطالب']
res.distinctiveness[0].distinctiveness        # 0.75
res.distinctiveness[2].distinctiveness        # 1.0  (مفردات فريدة بالكامل)
```

أقل من مستندَين غير فارغين يعطي مصفوفة فارغة وأزواجاً `None` —
«لا يكفي للمقارنة» حكمٌ صالح، لا خطأ.

## 3. البداية السريعة: `corpus_compare` و`corpus_stopwords`

```python
from aranorm import corpus_compare, corpus_stopwords

report = corpus_compare(
    ["أنا سعيد اليوم", "أنا سعيد جدا"],
    ["هو يعمل بجد", "هو يعمل دائما"],
)
report["jaccard_similarity"]   # 0.0   (مفردا وقف منفصلان)
report["shared_stop_words"]    # set()
"أنا" in report["unique_to_a"] # True
"هو" in report["unique_to_b"]  # True

res = corpus_stopwords(
    ["الطالب في المدرسة", "الطالب في الصف", "المدرسة نظيفة"],
    min_doc_frequency=2,
)
sorted(res.extracted_stop_words)  # ['الطالب', 'المدرسة', 'في']
res.corpus_size                   # 3
res.vocabulary_size               # 5
res.threshold_used                # 0.85
res.candidate_scores[:3]          # [('في', 2.317373), ('الطالب', 2.317373), ('المدرسة', 2.317373)]
```

يعيد `corpus_compare(corpus_a, corpus_b, top_n=20)` عقد القاموس
المحركي دون تغيير (`corpus_a`، `corpus_b`، `shared_stop_words`،
`unique_to_a`، `unique_to_b`، `jaccard_similarity`). وترتّب
`corpus_stopwords(texts, min_doc_frequency=2, max_doc_frequency_ratio=0.85,
min_word_length=2, top_n=100, exclude_known_stop_words=False)` الكلمات
بتواتر المستندات موَطَّناً بالقيمة المحتوى العكسية — انظر وثائق
`CorpusStopWordsBuilder` لتفاصيل التسجيل.

## 4. البداية السريعة: `diff` و`diff_from_normalization`

فرق على مستوى الرموز بين نصين — عمليات equal/insert/delete/replace
المرتبة، ونسبة تشابه `SequenceMatcher`، وأعداد المدرَج/المحذوف/المستبدل/الثابت.
مثالي لشرح ما غيّره خط التطبيع فعلاً.

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig, diff, diff_from_normalization

pair = diff("أنا سعيد", "أنا فرحان")
(pair.is_identical, pair.changed_count, pair.similarity_ratio)  # (False, 1, 0.5)
pair.unchanged_count      # 1

pair2 = diff("أنا سعيد", "أنا سعيد جداً اليوم")
pair2.inserted_count      # 2

pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="standard"))
normalized = pipeline.process("مُحَمَّد")
pair3 = diff_from_normalization("مُحَمَّد", normalized)
pair3.source              # 'مُحَمَّد'
pair3.target              # 'محمد'
pair3.is_identical        # False
```

## 5. البداية السريعة: `matrix`

تشابه ثنائي كامل عبر مجموعة — يركّب مقاييس `TextComparator`
الرمزية، فيرث كل زوج ترشيح كلمات الوقف وحكم `overall_similarity`
المركّب.

```python
from aranorm import matrix

mx = matrix(["نص واحد", "نص واحد آخر", "مختلف تماما"])
(mx.text_count, mx.pair_count)     # (3, 3)
mx.matrix[0][1] == mx.matrix[1][0] # True  (متماثلة)
mx.closest[0].index_a              # 0
mx.closest[0].index_b              # 1
mx.closest[0].similarity           # 0.6369
mx.closest[0].verdict              # 'similar'

mx.find_closest_pairs(threshold=0.5, top_n=1)   # الأزواج التي تجاوزت الحد
```

`matrix(texts, score_key="overall_similarity")` — يقبل `score_key`
أيضاً `"jaccard_similarity"` و`"cosine_similarity"` و`"content_jaccard"`
و`"content_cosine"`؛ وغير ذلك يرفع `ValueError`.

## 6. التسلسل: `to_dict()` / `to_json()` في كل مكان

كل سجل نتيجة قابل للتسلسل. الحقول المجموعاتية
(`DocumentStats.stop_words_found`، `CorpusStopWordsResult.extracted_stop_words`)
تُصدر كقوائم **مرتبة** ليكون مخرج JSON متطابقاً بايت-بايت عبر العمليات —
نفس عقد الحتمية الذي طبّقه إصدار 1.42.0 على أسطحه.

```python
from aranorm import corpus, corpus_stopwords
import json

stats = corpus(["الطالب في المدرسة يكتب الدرس", "الطالب في الصف يقرأ الكتاب", "المهندس يصمم الجسر الحديدي"])
payload = json.loads(stats.to_json())
payload["document_count"]                      # 3
payload["documents"][0]["stop_words_found"]    # ['في']  (قائمة مرتبة)

res = corpus_stopwords(["الطالب في المدرسة", "الطالب في الصف", "المدرسة نظيفة"], min_doc_frequency=2)
json.loads(res.to_json())["extracted_stop_words"]  # قائمة مرتبة
```

## 7. واجهة سطر الأوامر

الأدوات مدفوعة بالأوامر بالكامل؛ `corpus` و`diff` و`similar` تمر عبر
السطح نفسه بالاستدعاء الواحد (دون انحراف)، و`overlap` جديد في 1.46.0:

```text
aranorm corpus  -f FILE [--top-n N] [--json]   # إحصاءات المجموعة
aranorm overlap -f FILE [--json]               # التداخل الثنائي + التميّز
aranorm diff SOURCE TARGET [--files A B] [--json]
aranorm similar [texts...] [-f FILE] [--score KEY] [--matrix]
```

تقرأ `corpus`/`overlap` **مستنداً واحداً في كل سطر** من `--file`.
المخرج المنفَّذ على المجموعة ثلاثية المستندات أعلاه:

```console
$ aranorm overlap -f docs.txt
Documents        : 3
Average overlap  : 0.0667
Most similar     : #0 ⬌ #1 : 0.2000
Least similar    : #0 ⬌ #2 : 0.0000
Overlap matrix   :
  0,1 : 0.2000
  0,2 : 0.0000
  1,2 : 0.0000
Distinctiveness  :
  #0: 0.6667 (unique: المدرسة, يكتب)
  #1: 0.6667 (unique: الصف, يقرأ)
  #2: 1.0000 (unique: الجسر, المهندس, يصمم)
```

(`docs.txt` تحوي مستنداً في كل سطر:
`الطالب في المدرسة يكتب` / `الطالب في الصف يقرأ` / `المهندس يصمم الجسر`.)
وضع JSON يعيد حمولة `to_dict()` الكاملة زائد مصفوفة `texts`.

## 8. الحتمية والتعقيد

كل دالة دالة خالصة لمدخلاتها: المجموعة نفسها مدخلة، والـ JSON نفسه
مخرَج، عبر العمليات. مسار الإحصاءات خطي في حجم المجموعة؛ والمسارات
الثنائية (`overlap`، `matrix`) تربيعية في عدد المستندات — وهي
المجموعات من عشرات إلى مئات المستندات التي تستهدفها. يعيد التشابه
الثنائي استخدام المُقارِن المُرشَّح بكلمات الوقف، فتتسق النتائج مع سطح
`similarity` (انظر [التشابه](similarity.md)).

## 9. أين تنتمي هذه الأدوات

- تجهيز المجموعات لتعلم الآلة: `corpus` للتدقيق، و`corpus_stopwords`
  لصكّ قوائم كلمات وقف للمجال، ثم `normalize` بإعداد
  `custom_stop_words` (انظر [كلمات الوقف](stopwords.md)).
- شرح الخطوط: `diff(text, normalize(text).normalized_text)` أو
  `diff_from_normalization` (انظر [الكتاب الجبّاك](cookbook.md)).
- إزالة التكرار والصيد القريب من المكرر: `matrix` +
  `find_closest_pairs`، أو سطح `deduplicate` الصديق للبث.
