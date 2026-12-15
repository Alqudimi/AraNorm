# التقييم من نداء واحد — ‏`readability()` و`emotions()`

**AraNorm الإصدار 1.34.0** · `readability()` · `ReadabilityResult` · `emotions()` · `EmotionAnalysisResult` · `EmotionCounts` · ‏`analyze_readability()` · `analyze_emotions()` · سطر الأوامر `aranorm readability` / `aranorm emotions`

سؤالان آخران من أسئلة «افهم هذا النص» صار لهما جواب بنداء واحد: *«ما مستوى سهولة قراءة هذا النص؟»* و*«ما المشاعر التي يعبر عنها؟»*. المحركان موجودان في AraNorm منذ زمن طويل (`ArabicReadabilityAnalyzer` و`EmotionAnalyzer` وأمرا `readability` / `emotions` في سطر الأوامر والدالتان الأحاديتان `analyze_readability` / `analyze_emotions`) — لكن حتى الإصدار 1.34.0 لم يكن هناك استيراد من الطبقة العليا بنداء واحد لأي منهما. واجهة التقييم من نداء واحد تسدّ هذه الفجوة::

    from aranorm import readability, emotions

    r = readability(article)
    r.score               # درجة مركّبة 0-100؛ الأعلى = أسهل قراءة
    r.readability_label   # "very_easy" / "easy" / "moderate" / "complex" / "very_complex"
    r.avg_sentence_length # متوسط الكلمات في الجملة

    e = emotions(review)
    e.dominant_emotion    # joy / sadness / anger / fear / surprise / disgust / trust / hope / neutral
    e.counts.fear         # عدّاد المطابقات لكل وعاء عاطفي
    e.matched_words       # الوعاء → الأشكال السطحية التي طابقت فعلاً

> **162 تصديراً عاماً مسمى** · حتمي ودون اتصال · بلا نماذج ولا شبكة ولا عشوائية · المدخل نفسه → النتيجة نفسها · التكلفة النموذجية أقل من 1 ملّي ثانية لشاشة نص

**ويشحن 1.34.0 أيضاً إصلاح دقة حقيقياً داخل محرك المشاعر:** أصبحت المطابقة المعجمية **واعية بالسوابق**. النثر العربي الحقيقي يلصق أداة التعريف وأداة العطف وحروف الجر بالكلمات — `النجاح`، `وفرحان`، `بالخوف`، `والقلق` — وقبل 1.34.0 لم يكن أيٌّ منها يطابق جذعه المعجمي المجرد، فكانت الجمل العادية تعود زوراً «محايدة». اليوم يُختزل كلٌّ من المعجم ورموز المدخل إلى مرشّحات خالية من السوابق قبل البحث؛ وكل شكل مجرد كان يطابق سابقاً ما زال يطابق.

---

## المحتويات

1. [لماذا واجهة تقييم](#1-لماذا-واجهة-تقييم)
2. [البدء السريع: قابلية القراءة](#2-البدء-السريع-قابلية-القراءة)
3. [البدء السريع: المشاعر](#3-البدء-السريع-المشاعر)
4. [إصلاح المطابقة الواعية بالسوابق في 1.34.0](#4-إصلاح-المطابقة-الواعية-بالسوابق-في-1340)
5. [كيف تُحسب الدرجة المركّبة لقابلية القراءة](#5-كيف-تحسب-الدرجة-المركبة-لقابلية-القراءة)
6. [المعاملات وسجلات النتائج](#6-المعاملات-وسجلات-النتائج)
7. [سطر الأوامر: ‏`aranorm readability` / `aranorm emotions`](#7-سطر-الأوامر-aranorm-readability--aranorm-emotions)
8. [الأخطاء المحتملة](#8-الأخطاء-المحتملة)
9. [وصفات مع بقية صندوق الأدوات](#9-وصفات-مع-بقية-صندوق-الأدوات)
10. [لوكلاء الذكاء الاصطناعي](#10-لوكلاء-الذكاء-الاصطناعي)
11. [الأسئلة الشائعة](#11-الأسئلة-الشائعة)

---

## 1. لماذا واجهة تقييم

- **«ما صعوبة هذا النص؟» و«ما إحساسه؟» من أشهر خمسة طلبات عن النصوص.** يسأل كتّاب المحتوى «هل هذا النص مناسب للمرحلة الابتدائية؟»، ويسأل المحررون «هل الفقرة معقدة؟»، وكل مهمة قريبة من تحليل المشاعر تحتاج *نكهة* المشاعر لا مجرد رقم قطبية. دالة قابلة للاستيراد لكل سؤال، بمخرجات مستقرة جاهزة لـ JSON، تجعل الجواب على بُعد نداء واحد.
- **ثلاثة مداخل، محرك واحد لكل سؤال.** ‏`readability()` (استيراد الطبقة العليا) و`analyze_readability()` (النقطة الأحادية) و`aranorm readability` (سطر الأوامر) كلها تستدعي `ArabicReadabilityAnalyzer` نفسه؛ والمثلث نفسه قائم للمشاعر (`emotions()` / `analyze_emotions()` / `aranorm emotions`). وفي 1.34.0 يمرّ معالجا سطر الأوامر عبر السطحتين الجديدتين — فلا يمكن للمداخل أن تنحرف عن بعضها.
- **حتمي بالبناء.** بلا نماذج عصبية، بلا نداءات شبكية، بلا مولّد أرقام عشوائية. الدرجة والتسمية وتوزيع المشاعر دوال صرفة في نص المدخل، فالنتائج قابلة لإعادة الإنتاج وقابلة للتخزين المؤقت وآمنة للبيئات دون اتصال وخطوط CI.
- **إصلاح دقة حقيقي يرافق الإصدار.** كانت مطابقة محرك المشاعر بالأشكال التامة فقط؛ وقد جعلها 1.34.0 واعية بالسوابق (انظر القسم 4) — أكبر تحسين قابلية-اكتشاف منذ إدخال الأوعية الثمانية.

## 2. البدء السريع: قابلية القراءة

منفَّذ على 1.34.0 (المخرجات حقيقية):

```python
from aranorm import readability

r = readability("الجو جميل اليوم. ذهبت إلى الحديقة. رأيت أطفالاً يلعبون.")
r.readability_label        # 'easy'
r.score                    # 70.23
r.avg_sentence_length      # 3.0
r.word_count               # 9
```

الجمل القصيرة والكلمات القصيرة وغياب علامات التعقيد ترفع الدرجة. الجملة الأكاديمية الكثيفة تُنزلها:

```python
c = readability("وقد أشار المحللون الاقتصاديون إلى أن السياسات النقدية التوسعية التي انتهجتها البنوك المركزية خلال الفترة الماضية، على الرغم من أهدافها المعلنة في دعم النمو، قد أسهمت في تراكم ضغوط تضخمية مستمرة تهدد استقرار الأسواق المالية العالمية.")
c.readability_label        # 'very_complex'
c.score                    # 19.78
c.complexity_marker_count  # 2
c.max_sentence_length      # 36
```

المدخل الفارغ **صالح** ويبلّغ «لا إشارة» بدل رفع استثناء:

```python
readability("").score              # 0.0
readability("").readability_label  # 'unknown'
```

## 3. البدء السريع: المشاعر

```python
from aranorm import emotions

e = emotions("أشعر بالخوف من المستقبل والقلق يملأ قلبي")
e.dominant_emotion         # 'fear'
e.counts.fear              # 2
e.confidence               # 1.0
e.matched_words["fear"]    # ['بالخوف', 'والقلق']
```

سلسلة الأدلة تُظهر الأشكال السطحية التي طابقت فعلاً — ولاحظ أن كليهما ملصوق بسبق (‏`بالخوف` = ب + الخوف، و`والقلق` = و + القلق)؛ وقد طابقتا جذعيهما المجردَين `خوف` و`قلق` بفضل المطابقة الواعية بالسوابق في 1.34.0.

النص المحايد صالح ويبلّغ «محايد» لا استثناء:

```python
emotions("درجة الحرارة اليوم خمسة وعشرون درجة").dominant_emotion  # 'neutral'
emotions("").dominant_emotion                                     # 'neutral'
emotions("").counts.total()                                       # 0
```

والنتيجة تتسلسل بشكل نظيف (المفاتيح مطابقة لمخرجات `--json` في سطر الأوامر):

```python
import json
json.loads(emotions("أشعر بالخوف والقلق").to_json())["dominant_emotion"]  # 'fear'
```

## 4. إصلاح المطابقة الواعية بالسوابق في 1.34.0

قبل 1.34.0 قارن `EmotionAnalyzer` كل رمز مدخل بالمعجم **كسلسلة تامة** (بعد إزالة التشكيل وتوحيد الألف). والنثر الحقيقي نادراً ما يستخدم أشكالاً معجمية مجردة:

| الشكل السطحي في النص | الجذع المعجمي | يُطابق قبل 1.34.0 | يُطابق منذ 1.34.0 |
| --- | --- | --- | --- |
| `النجاح` | `نجاح` (فرح) | لا | نعم |
| `وفرحان` | `فرحان` (فرح) | لا | نعم |
| `بالخوف` | `خوف` (خوف) | لا | نعم |
| `والقلق` | `قلق` (خوف) | لا | نعم |
| `وتفاؤل` | `تفاؤل` (أمل) | لا | نعم |
| `الجو` | — | لا | لا (ليست كلمة عاطفة — صحيح) |

كيف تعمل المطابقة منذ 1.34.0:

1. يُختزل كل رمز (وكل مدخل معجمي) إلى **مرشّحات خالية من السوابق**: الشكل التام أولاً، ثم إزالة سبق واحد من ‏`وال`، `بال`، `كال`، `فال`، `لل`، `ال`، `و`، `ب`، `ل`، `ك`، `ف` بشرط بقاء جذع من 3 أحرف فأكثر.
2. الأشكال التامة تتفوق على المجرّدة (ترتيب حتمي).
3. كل شكل مجرد كان يطابق قبل 1.34.0 ما زال يطابق — مجموعة المرشّحات فائقة صارمة على المجموعة القديمة، ومقفولة باختبارات.

والإصلاح قابل للقياس في سطر واحد: الجملة «أشعر بالخوف من المستقبل والقلق يملأ قلبي» كانت تعيد `dominant_emotion="neutral", confidence=0.0` في 1.33.0 وتعيد `dominant_emotion="fear", confidence=1.0` في 1.34.0.

## 5. كيف تُحسب الدرجة المركّبة لقابلية القراءة

يحسب `ArabicReadabilityAnalyzer` خمس درجات مكوّنة في المدى ``0–100`` (الأعلى = أسهل)، يرجّحها ويعرض الدرجة الرئيسية والمكوّنات الخام في ‏`ReadabilityResult.detail`:

| المكوّن | ماذا يقيس | مثال من نص «complex» أعلاه |
| --- | --- | --- |
| `sentence_length_score` | متوسط/أقصى كلمات في الجملة مقابل `max_easy_sentence` | 0.0 (جملة من 36 كلمة) |
| `word_length_score` | متوسط أحرف الكلمة مقابل `max_easy_word` | 96.11 |
| `vocabulary_score` | نسبة النوع-الرمز (الفريد/الكلي) | 2.78 |
| `complexity_score` | كثافة علامات الجمل التابعة | 0.0 (عُثر على علامتين) |
| `diacritic_score` | نسبة التشكيل (النص المشكول أصعب قراءة) | 0.0 |

الدرجة الرئيسية `score` هي المركّب المُرجَّح، وتُقيَّد `readability_label` في نطاقات `very_easy` / `easy` / `moderate` / `complex` / `very_complex`. ويحمل السجل الكامل عدّادات الجمل والكلمات والتباين ونسبة الهاباكس وعدّادات الروابط — ما يكفي لوحات التحرير دون إعادة تقطيع.

ويمكن ضبط عتبتي «السهولة» حسب الجمهور:

```python
readability("وقد أشار المحللون إلى أن السياسات التوسعية قد أسهمت في ضغوط تضخمية.", max_easy_sentence=50).detail["sentence_length_score"]  # 100.0
readability("وقد أشار المحللون إلى أن السياسات التوسعية قد أسهمت في ضغوط تضخمية.", max_easy_sentence=10).detail["sentence_length_score"]  # 90.0
```

## 6. المعاملات وسجلات النتائج

`readability(text, *, max_easy_sentence=10, max_easy_word=5)`

| المعامل | النوع | الافتراضي | المعنى |
| --- | --- | --- | --- |
| `text` | `str` | مطلوب | نص عربي (أو مختلط عربي/لاتيني) |
| `max_easy_sentence` | `int` | `10` | طول الجملة بالكلمات المعدّ «سهلاً»؛ يجب `>= 1` |
| `max_easy_word` | `int` | `5` | طول الكلمة بالأحرف المعدّ «سهلاً»؛ يجب `>= 1` |

حقول `ReadabilityResult`: ‏`text_preview` (أول 80 حرفاً)، `score` (0–100)، `readability_label`، `sentence_count`، `word_count`، `unique_words`، `avg_sentence_length`، `max_sentence_length`، `sentence_length_variance`، `avg_word_length`، `long_word_ratio`، `type_token_ratio`، `hapax_ratio`، `diacritic_ratio`، `complexity_marker_count`، `connector_count`، `detail` (تفصيل المكوّنات) — مع ‏`to_dict()` / `to_json()`.

‏`emotions(text)` بلا معاملات. حقول `EmotionAnalysisResult`: ‏`text`، `dominant_emotion` (إحدى الأوعية الثمانية أو `neutral`)، `counts` (‏`EmotionCounts` بحقول `joy`، `sadness`، `anger`، `fear`، `surprise`، `disgust`، `trust`، `hope` ومساعد `total()`)، `matched_words` (الوعاء → الأشكال المطابقة) والخاصية المشتقة `confidence` (حصة المهيمن من كل المطابقات، `0.0` عند لا مطابقة) — مع ‏`to_dict()` / `to_json()` مفاتيحُها مطابقة تماماً لمخرجات `--json` في سطر الأوامر.

## 7. سطر الأوامر: ‏`aranorm readability` / `aranorm emotions`

يمرّ كلا الأمرين عبر واجهتَي النداء الواحد. ويكسب `readability` خيارَي `--file/-f` وstdin في 1.34.0 (كانا لدى `emotions` سابقاً):

```console
$ aranorm readability "الجو جميل اليوم. ذهبت إلى الحديقة. رأيت أطفالاً يلعبون."
Readability   : easy (70.2/100)
Avg sent len  : 3.0 words
Avg word len  : 4.8 chars
Long word %   : 33%
Complexity    : 0 markers

$ aranorm readability "وقد أشار المحللون الاقتصاديون إلى أن السياسات النقدية التوسعية التي انتهجتها البنوك المركزية قد أسهمت في تراكم ضغوط تضخمية مستمرة." --json
{
  "score": 34.0,
  "label": "complex",
  "avg_sentence_length": 20.0,
  "avg_word_length": 5.5,
  "long_word_ratio": 0.5,
  "complexity_marker_count": 2
}

$ aranorm emotions "أشعر بالخوف من المستقبل والقلق يملأ قلبي"
Text             : أشعر بالخوف من المستقبل والقلق يملأ قلبي
Dominant emotion : fear (confidence 1.0000)
Counts           : joy=0, sadness=0, anger=0, fear=2, surprise=0, disgust=0, trust=0, hope=0
Matched words    : fear: بالخوف, والقلق
```

‏`--file` يقرأ كامل محتوى الملف (ملف مفقود → خطأ على stderr وكود خروج 1)؛ وبغياب النص الموضعي و`--file` معاً يقرأ كلا الأمرين stdin. ‏`readability --json` يطبع المقاييس الست الرئيسية؛ و`emotions --json` يطبع حزمة `EmotionAnalysisResult.to_dict()` الكاملة.

## 8. الأخطاء المحتملة

| الحالة | الاستثناء | نمط الرسالة |
| --- | --- | --- |
| ‏`readability(123)` / أي غير-`str` | `InvalidTextError` | ‏`readability() expects a str, got int` |
| ‏`readability(text, max_easy_sentence=0)` | `ConfigurationError` | ‏`readability() max_easy_sentence must be >= 1, got 0` |
| ‏`readability(text, max_easy_word=0)` | `ConfigurationError` | ‏`readability() max_easy_word must be >= 1, got 0` |
| ‏`emotions(42)` / أي غير-`str` | `InvalidTextError` | ‏`emotions() expects a str, got int` |

المدخل الفارغ أو المقتصر على فراغات **صالح** للدالتين (انظر البدء السريع). ومسارات `--file` المفقودة تخرج بكود 1 وتطبع `Error: file not found: <path>` على stderr.

## 9. وصفات مع بقية صندوق الأدوات

```python
from aranorm import readability, emotions, normalize, diagnose, summarize, keywords

# 1) قيّم النص النظيف — طبّع أولاً كي لا يشوّه الطويل والتشكيل مقاييس
#    أطوال الكلمات وعدّادات العلامات.
rec = diagnose("أهـــلاً بكم في المقال الطويل").recommendation
cleaned = normalize("أهـــلاً بكم في المقال الطويل جميــــلاً")
readability(cleaned).readability_label     # خط الأساس قبل التحرير

# 2) فرز تحريري: المحتوى الصعب المشحون عاطفياً يمر على مراجعة بشرية.
if readability(paragraph).score < 40 and emotions(paragraph).dominant_emotion in {"anger", "sadness", "fear"}:
    queue_for_review(paragraph)

# 3) ملاءمة الجمهور: اختر العتبة التي تناسب قرّاءك.
kids = readability(story, max_easy_sentence=8, max_easy_word=4)
adults = readability(story)                # الافتراضيات مضبوطة للنثر العام

# 4) لخّص ثم أعد فحص قابلية قراءة الملخص.
short = summarize(long_article, ratio=0.2).summary_text
readability(short).score                   # الملخصات أسهل قراءة

# 5) كلمات مفتاحية مدعومة بالأدلة العاطفية.
emo = emotions(review)
emo_kw = keywords(review, top_n=10)
```

## 10. لوكلاء الذكاء الاصطناعي

- **استورد مرة، نادِ مرتين:** ‏`from aranorm import readability, emotions` يجيب عن «ما مدى قابلية قراءة هذا؟» و«ما مشاعره؟» بنتائج حتمية دون اتصال وجاهزة لـ JSON.
- **الاكتشاف الذاتي:** ‏`aranorm.capabilities()` يعلن السطح في قسم `assessment` (‏`functions`، `readability_labels`، `emotions_buckets`، `emotions_prefix_matching=True`).
- **المدخل الفارغ حكمٌ لا استثناء:** ‏`readability("")` → درجة 0.0 وتسمية "unknown"؛ و`emotions("")` → "neutral" بثقة 0.0. عامِل "unknown"/"neutral" كـ«لا إشارة» لا كفشل.
- **«محايد» لا تعني «معطوب»:** يجوز ألا يحتوي النص أي كلمة عاطفة معجمية؛ افحص `matched_words` للأدلة.
- **الأخطاء موصوفة نمطياً:** ‏`InvalidTextError` لمدخلات غير `str`، و`ConfigurationError` للعتبات خارج المدى — اقرأ `aranorm.AraNormError` لالتقاطهما معاً.
- **فضّل المدخل المطبَّع** لدرجات القراءة (الوصفة 1) — التطويل والتشكيل يضخّمان مقاييس الأطوال.
- **قابل للقراءة آلياً في كل مكان:** ‏`to_json()` على كلتا النتيجتين؛ ومفاتيح `--json` في سطر الأوامر مطابقة لحزم بايثون تماماً.

## 11. الأسئلة الشائعة

**س: ما الفرق بين هذا و`analyze_readability` / `analyze_emotions`؟**
ج: المحركان نفسهما والنتائج نفسها — ‏`readability()`/`emotions()` استيرادا الطبقة العليا بنداء واحد مع تحقق نوعي؛ والنقاط الأحادية في `aranorm.analysis`. والتكافؤ مقفول باختبارات.

**س: ماذا تعني تسميات قابلية القراءة؟**
ج: ‏`very_easy`، `easy`، `moderate`، `complex`، `very_complex` — نطاقات فوق المركّب 0–100 (الأعلى = أسهل). والمدخل الفارغ يبلّغ `unknown`.

**س: هل يستخدم `emotions()` نموذجاً؟**
ج: لا. مصنّف معجمي حتمي بنمط بلوتشيك فوق ثماني أوعية مع مطابقة واعية بالسوابق. بلا نماذج، بلا شبكة، بلا عشوائية.

**س: لماذا أبلغ نصّي «محايد» في 1.33.0 و«خوف» في 1.34.0؟**
ج: إصلاح السوابق في 1.34.0 (القسم 4). الأشكال الملصوقة مثل `بالخوف`/`والقلق` تطابق جذوعها الآن. السلوك القديم كان يفوّت النثر العادي.

**س: هل يمكنني تغيير ما يُعد جملةً أو كلمةً «سهلة»؟**
ج: نعم — ‏`max_easy_sentence` و`max_easy_word` (كلاهما `>= 1`، الافتراضيان 10 و5). والقيم خارج المدى ترفع `ConfigurationError`.

**س: هل الدرجة خاصة بالعربية؟**
ج: مضبوطة للعربية (تعبير الكلمة العربية، علامات التعقيد والروابط العربية، معالجة التشكيل)؛ والمقاطع اللاتينية يتجاهلها الماسح الكلمي.

**س: مخرجات JSON؟**
ج: ‏`ReadabilityResult.to_json()` / `EmotionAnalysisResult.to_json()` في بايثون؛ و`aranorm readability --json` (ستة مقاييس رئيسية) و`aranorm emotions --json` (الحزمة الكاملة) في الطرفية.
