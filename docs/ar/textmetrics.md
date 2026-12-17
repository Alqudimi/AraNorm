# مقاييس النص بأمر واحد — `profile()` و`quality()` و`wordfreq()` و`idioms()`

**منذ 1.42.0.** أربع دوال تجيب، في استدعاء واحد، عن الأسئلة الكلاسيكية
الأربعة حول الشكل الكمّي للنص العربي: ممّ يتكوّن (`profile()`)، وما مدى
جودته (`quality()`)، وأي الكلمات تسوده (`wordfreq()`)، وأي العبارات
الثابتة يحتويها (`idioms()`). وهي تعيد استخدام المحركات نفسها خلف أوامر
CLI‏ `textprofile` / `quality` / `freqprofile` / `idioms` — تنفيذ واحد،
ثلاثة مداخل، بلا انحراف.

```python
from aranorm import profile, quality, wordfreq, idioms

report = profile(text)
report.axes          # 22 محوراً تحليلياً، كلٌّ منها قاموس بسيط (تسميات + مقاييس)
report.insights      # ملاحظات متعددة الإشارات مشتقة من محورين أو أكثر

verdict = quality(text)
verdict.score        # الدرجة المركّبة 0-100
verdict.components   # درجات المكوّنات الموزونة مع المشكلات
verdict.suggestions  # اقتراحات تحسين قابلة للتنفيذ

freq = wordfreq(text)
freq.frequency_table     # جدول تكراري مرتّب بالرتبة من سجلات FrequencyEntry
freq.type_token_ratio    # التنوّع المعجمي 0.0-1.0
freq.zipf_exponent       # ميل قانون تسِيب على الجدول المرتّب

found = idioms(text)
found.idioms             # سجلات IdiomSpan بعناوين إزاحة قابلة للعنونة
found.by_category        # الفئة -> المدى (دعاء، استدراك، أمثال ...)
found.unique_idioms      # الصيغ المعيارية بترتيب أول ظهور
```

التحليلات الأربعة **قائمة على القواعد وحتمية بالكامل**: لا نماذج، لا شبكة،
لا عشوائية. كل مثال أدناه نُفِّذ فعلياً على الحزمة الحقيقية قبل كتابته —
القيم المعروضة مخرجات حقيقية.

## المحتويات

1. [لماذا سطح مقاييس النص](#1-لماذا-سطح-مقاييس-النص)
2. [البداية السريعة](#2-البداية-السريعة)
3. [`profile()` — المركّب ذو المحاور الـ22](#3-profile--المركب-ذو-المحاور-ال22)
4. [`quality()` — الدرجة المركّبة الموزونة](#4-quality--الدرجة-المركبة-الموزونة)
5. [`wordfreq()` — التكرار والتنوّع](#5-wordfreq--التكرار-والتنوع)
6. [`idioms()` — العبارات الثابتة بالإزاحات](#6-idioms--العبارات-الثابتة-بالإزاحات)
7. [سجلات النتائج وJSON](#7-سجلات-النتائج-وjson)
8. [CLI: الأوامر الأربعة](#8-cli-الأوامر-الأربعة)
9. [الأخطاء المحتملة](#9-الأخطاء-المحتملة)
10. [وصفات مع بقية العدة](#10-وصفات-مع-بقية-العدة)
11. [لوكلاء الذكاء الاصطناعي](#11-لوكلاء-الذكاء-الاصطناعي)
12. [الأسئلة الشائعة](#12-الأسئلة-الشائعة)

## 1. لماذا سطح مقاييس النص

قبل 1.42.0 كانت القدرات الأربع موجودة لكنها موزّعة في أماكن مختلفة:
المحوريات الـ22 لا تُتاح إلا عبر `analyze_profile()` في حزمة التحليل،
والدرجة المركّبة عبر `analyze_quality()`، ومحلّل التكرار عبر
`WordFrequencyProfiler`، وكاشف التعابير الاصطلاحية عبر `analyze_idioms()`.
أربعة مسارات استيراد، وأربع اصطلاحات تسمية، وأوامر CLI تستورد المحركات
مباشرةً.

سطح مقاييس النص يطوي كل ذلك في أربعة أسماء علوية تعكس الأسئلة الفعلية
حول أي نص:

| السؤال | الاستدعاء | العائد |
| --- | --- | --- |
| «ممّ يتكوّن هذا النص إجمالاً؟» | `profile(text)` | `ProfilerResult` — 22 محوراً + إحالات متعددة الإشارات |
| «ما جودته، وما الذي ينبغي إصلاحه؟» | `quality(text)` | `TextQualityScore` — مركّب 0-100 مع تفصيل المكوّنات |
| «أي الكلمات تسوده؟ ما تنوّعه؟» | `wordfreq(text)` | `WordFrequencyResult` — جدول الرتب + TTR/CTTR/root-TTR/الكثافة/تسِيب |
| «أي العبارات الثابتة يحتويها، وأين؟» | `idioms(text)` | `IdiomAnalysisResult` — سجلات `IdiomSpan` بعناوين إزاحة |

يبقي CLI سلوكه كما هو تماماً: أوامر `textprofile` و`quality` و`freqprofile`
و`idioms` تتوجه الآن عبر هذه الدوال نفسها (بلا انحراف)، ويبقي
`textprofile --axes` مسار الجزئية على المحرك المشترك.

## 2. البداية السريعة

```python
from aranorm import profile, quality, wordfreq, idioms

# المركّب ذو المحاور الـ22 — حكم كل محلّل في تمريرة واحدة:
report = profile("شكراً لك على المساعدة السريعة. لكن هناك مشكلة صغيرة في التوقيت.")
len(report.axes)                    # → 22
report.axes["sentiment"]["label"]   # → 'negative'
report.axes["quality"]["label"]     # → 'good'
report.insights[0].rule             # → 'root_rich'

# الدرجة المركّبة للجودة:
verdict = quality("هذا نص عربي خالٍ من الأخطاء الإملائية، مكتوب بجُمل قصيرة واضحة ومرتبة.")
verdict.label                       # → 'good'
verdict.components[0].name          # → 'spelling'
verdict.components[0].score         # → 100.0

# التكرار والتنوّع:
freq = wordfreq("العلم نور والعلم حياة. العلم يرفع صاحبه.")
freq.total_tokens, freq.unique_types  # → (7, 6)
freq.frequency_table[0].word          # → 'العلم'

# العبارات الثابتة بإزاحات دقيقة:
found = idioms("إن شاء الله سافر غداً على أي حال")
found.idiom_count                   # → 2
found.idioms[0].category            # → 'دعاء'
```

المدخل الفارغ صالح، وليس خطأً:

```python
wordfreq("").total_tokens   # → 0
idioms("").idiom_count      # → 0
profile("").axes            # المحاور الـ22 كلها موجودة، كلٌّ منها فارغ
quality("")                 # النص الفارغ يُقيَّم أيضاً (81.28، 'good')
```

## 3. `profile()` — المركّب ذو المحاور الـ22

`profile(text)` يشغّل كل محلّل في العدة على نص واحد ويعيد
`ProfilerResult` موحّداً.

```python
from aranorm import profile

report = profile("شكراً لك على المساعدة السريعة. لكن هناك مشكلة صغيرة في التوقيت.")
```

مخرج حقيقي — تسميات المحاور لهذا النص (كل محور يحمل أيضاً حمولته
الكاملة من المقاييس داخل القاموس نفسه):

```text
sentiment: negative      coherence: fragmented   quality: good
style: digital           emotions: dominant=neutral
rhythm: semi_rhythmic    figurate: plain         quotation: plain
loanwords: pure_arabic   root_density: root_rich
contrast: neutral        fillers: clean          complexity: moderate
rquestions: plain        anaphora: loose         wordplay: literal
```

**الإحالات** — ملاحظات متعددة الإشارات مشتقة من محورين أو أكثر (هنا
ثلاث أُطلقت):

```python
report.insights[0].to_dict()
# {'rule': 'root_rich', 'message': 'النص يوظف تنوعًا جذريًا واسعًا — معجم لغوي ثري.'}
report.insights[1].to_dict()
# {'rule': 'loose_cohesion', 'message': 'التماسك المرجعي بين الجمل منخفض — إعادة الربط الإحالي مفيدة.'}
report.insights[2].to_dict()
# {'rule': 'wordplay_present', 'message': 'النص يوظف تلاعبًا لفظيًا (تورية) — أسلوب فني بلاغي.'}
```

حقول `ProfilerResult`: `text`، و`axes` (قاموس بـ22 حمولة)، و`insights`
(قائمة من `ProfilerInsight(rule, message)`)، إضافة إلى `to_dict()` /
`to_json()`. و`profile("")` صالح: المحاور الـ22 موجودة، كلٌّ بحمولة النص
الفارغ الخاصة بمحلّله.

**مسار المحرك محفوظ:** `profile()` يفوّض إلى
`AnalysisProfiler().profile(text)` — مطابق تماماً لـ`analyze_profile(text)`.
ويحتفظ خيار CLI ‏`textprofile --axes a,b` بمسار الجزئية
(`AnalysisProfiler(axes=[...])`).

## 4. `quality()` — الدرجة المركّبة الموزونة

`quality(text)` يقيّم النص من 0 إلى 100 عبر ثمانية مكوّنات موزونة.

```python
from aranorm import quality

verdict = quality("هذا نص عربي خالٍ من الأخطاء الإملائية، مكتوب بجُمل قصيرة واضحة ومرتبة.")
verdict.score        # → 85.4
verdict.label        # → 'good'
verdict.summary()    # → 'Quality: 85.4/100 (good) — 1 issue(s).'
```

المكوّنات الثمانية، ودرجاتها المُلتقطة وأوزانها لهذا النص (الأوزان
مجموعها 1.0 تماماً، والمركّب هو مجموعها الموزون):

| المكوّن | الدرجة | الوزن |
| --- | --- | --- |
| `spelling` | 100.0 | 0.26 |
| `consistency` | 100.0 | 0.22 |
| `lexical_balance` | 96.67 | 0.19 |
| `readability` | 65.86 | 0.10 |
| `diacritics` | 50.0 | 0.05 |
| `rhetorical_richness` | 50.0 | 0.08 |
| `structural_balance` | 62.5 | 0.07 |
| `rhetorical_depth` | 52.5 | 0.03 |

```python
verdict.issues       # → ['Some quality components scored below 75.']
verdict.suggestions[0]   # → 'Text is unusually dense — consider simplifying.'
```

**نطاقات التسمية:** ‏`excellent` ≥ 90، ‏`good` ≥ 75، ‏`fair` ≥ 55،
‏`poor` دون 55. المركّب حتمي: النص نفسه، الدرجة نفسها، في كل تشغيلة.

```python
quality("نص عربي جيد.").score   # → 80.3
quality("").score               # → 81.28
```

## 5. `wordfreq()` — التكرار والتنوّع

`wordfreq(text, top_n=10)` يبني الجدول التكراري المرتّب بالرتبة إضافة
إلى مقاييس التنوّع المعجمي المعيارية.

```python
from aranorm import wordfreq

freq = wordfreq("العلم نور والعلم حياة. العلم يرفع صاحبه.")
freq.total_tokens       # → 7
freq.unique_types       # → 6
freq.type_token_ratio   # → 0.8571
freq.lexical_density    # → 1.0
freq.zipf_exponent      # → 0.3462
```

أعلى الجدول المُلتقط (سجلات `FrequencyEntry` — الكلمات تُطبَّع داخل
المحلّل، ولذلك تظهر حياة بصيغة حياه):

```python
freq.frequency_table[0].to_dict()
# {'word': 'العلم', 'count': 2, 'rank': 1, 'relative_frequency': 0.285714,
#  'first_positions': [0, 4]}
```

العرض البشري لـCLI على النص نفسه (يطابق أمر `freqprofile`):

```text
Top words:
  #1   العلم           x2    (28.57%)
  #2   حياه            x1    (14.29%)
  #3   صاحبه           x1    (14.29%)
  ...
```

**شرح المقاييس:** ‏`type_token_ratio` — الأنواع/الرموز (يهبط نحو 0 في
النصوص الطويلة المتكررة)؛ ‏`corrected_ttr` — نسخة مصحّحة الطول؛
‏`root_ttr` — تنوّع قائم على الجذر؛ ‏`lexical_density` — نسبة الكلمات
المحملة بالمعنى؛ ‏`zipf_exponent` — الميل السالب لسجلّ-الرتبة مقابل
سجلّ-التكرار على الجدول المرتّب (`None` تحت 4 أنواع مرتّبة).
`top_n` (افتراضه 10، وافتراض غلاف المحرك 20) يتحكم في عدد مدخلات
`frequency_table` — وكل مقاييس الخلاصة تغطي النص كله دائماً.

```python
wordfreq("").total_tokens   # → 0
wordfreq("").zipf_exponent  # → None
```

## 6. `idioms()` — العبارات الثابتة بالإزاحات

`idioms(text)` يكشف جرد التعابير المدمج (35 تعبيراً بمتغيرات إملائية،
موسومة بحسب الفئة).

```python
from aranorm import idioms

found = idioms("إن شاء الله سافر غداً على أي حال")
found.idiom_count        # → 2
```

مخرج حقيقي — كل مدى يعنون النص المصدر
(`text[span.start:span.end] == span.text`):

```python
found.idioms[0].to_dict()
# {'text': 'إن شاء الله', 'canonical': 'إن شاء الله', 'category': 'دعاء',
#  'start': 0, 'end': 11}
found.idioms[1].to_dict()
# {'text': 'على أي حال', 'canonical': 'على أي حال', 'category': 'استدراك',
#  'start': 22, 'end': 32}
found.by_category   # {'دعاء': [...], 'استدراك': [...]}
found.unique_idioms # ['إن شاء الله', 'على أي حال']
```

**إصلاح المحرك في 1.42.0:** كان `unique_idioms` يُبنى سابقاً من مجموعة
bare يختلف ترتيبها المُملَّح بين العمليات — فتلتقط خطوط JSON والتوثيق
ترتيبات مختلفة للنص نفسه بين التشغيلات. وهو الآن مرتّب بأول ظهور
(`dict.fromkeys`)، ما يعيد عقد الحتمية:

```python
r = idioms("انشاء الله سنتقابل مرة أخرى على أي حال")
r.idiom_count     # → 3
r.unique_idioms   # → ['إن شاء الله', 'مرة أخرى', 'على أي حال']
```

كما تحمي مدى التعابير نصوصها من التطبيع العدواني: يستهني محلّل الإملاء
بمدى التعابير الاصطلاحية افتراضياً بحيث لا "تُصحَّح" أبداً كلمة انشاء الله
إلى إن شاء الله داخل تعبير ثابت.

## 7. سجلات النتائج وJSON

النتائج الأربعة كلها dataclasses مجمدة مع `to_dict()` / `to_json()`:

```python
from aranorm import quality, wordfreq

quality("نص عربي جيد.").to_dict().keys()
# dict_keys(['score', 'label', 'components', 'issues', 'suggestions',
#            'analyzed_text_length'])
wordfreq("العلم نور والعلم حياة. العلم يرفع صاحبه.").to_dict().keys()
# dict_keys(['original_text', 'total_tokens', 'unique_types',
#            'frequency_table', 'type_token_ratio', 'corrected_ttr',
#            'root_ttr', 'lexical_density', 'zipf_exponent', 'top_n'])
```

```python
verdict.to_json()[:60]
# '{
#   "score": 85.4,
#   "label": "good",
#   "components": [
#     {
#       "name": "spelling",'
```

`ProfilerResult.to_json()` يحمل حمولة المحاور الـ22 كاملة؛ و`TextQualityScore`
يعرض أيضاً سطر `summary()` بشرياً.

## 8. CLI: الأوامر الأربعة

لم يتغير ناتج الأوامر — بل أصبحت تتوجه عبر الأسطح أحادية الاستدعاء نفسها
(بلا انحراف):

```bash
$ aranorm textprofile "شكراً لك على المساعدة السريعة. لكن هناك مشكلة صغيرة في التوقيت."
Text     : شكراً لك على المساعدة السريعة. لكن هناك مشكلة صغيرة في التوقيت.
sentiment        negative
coherence        fragmented
quality          good
style            digital
...
Insights:
  [root_rich] النص يوظف تنوعًا جذريًا واسعًا — معجم لغوي ثري.
  [loose_cohesion] التماسك المرجعي بين الجمل منخفض — إعادة الربط الإحالي مفيدة.
  [wordplay_present] النص يوظف تلاعبًا لفظيًا (تورية) — أسلوب فني بلاغي.

$ aranorm quality "نص عربي جيد."
Quality score : 80.3/100 (good)

Components:
  spelling: 100.0 (weight 26%)
  consistency: 95.0 (weight 22%)
  ...

$ aranorm freqprofile "العلم نور والعلم حياة. العلم يرفع صاحبه."
Text           : العلم نور والعلم حياة. العلم يرفع صاحبه.
Tokens         : 7
Unique types   : 6
TTR            : 0.8571
...

$ aranorm idioms "إن شاء الله سافر غداً على أي حال"
Text         : إن شاء الله سافر غداً على أي حال
Idioms found : 2 (2 unique)

Detected idioms:
  [دعاء] إن شاء الله -> إن شاء الله (0:11)
  [استدراك] على أي حال -> على أي حال (22:32)
```

الأوامر الأربعة كلها تقبل `--file PATH` (القراءة من ملف)، و`-` / نص فارغ
(القراءة من stdin) و`--json` (حمولة `to_dict()` بدقة). ويحتفظ
`textprofile --axes sentiment,quality` بمسار المحرك الجزئي.

## 9. الأخطاء المحتملة

- مدخل غير `str` → ‏`InvalidTextError` (‏`profile(123)` و`quality(None)`
  و`wordfreq(["نص"])` و`idioms(3.14)` كلها ترفع). وتسمّي الرسالة الدالة
  والنوع المستلم، مثل `"profile() expects a str, got int"`.
- المدخل الفارغ أو الأبيض فقط **صالح** — انظر سلوك الفراغ لكل دالة أعلاه.
- CLI: مسار `--file` غير موجود يطبع
  `Error: file not found: <path>` إلى stderr ويخرج بالرمز 1.

## 10. وصفات مع بقية العدة

طبّع أولاً ثم قيّم — المقاييس تصف النص الذي ستنشره:

```python
from aranorm import normalize, quality

clean = normalize("النص الذى فيه همزات كثيره!!")
clean                     # → 'النص الذي فيه همزات كثيره!!'
quality(clean).score      # → 83.1  (التسمية 'good')
```

نظافة ما قبل النشر — أصلح الإملاء ثم أعِد تقييم النص المصحح:

```python
from aranorm import spelling, quality

report = spelling("مسئول الاعلان")
report.corrected_text     # → 'مسؤول الإعلان'
quality(report.corrected_text).score   # → 80.53 (التسمية 'good')
```

غربلة المعجم لتنقية المدوّنات:

```python
from aranorm import wordfreq

freq = wordfreq("ذهبت إلى السوق ثم رجعت من السوق بالسريع", top_n=2)
freq.total_tokens, freq.unique_types   # → 8, 7
[(e.word, e.count) for e in freq.frequency_table]
# → [('السوق', 2), ('الى', 1)]
```

توصيف بتمريرة واحدة لتوجيه النصوص إلى السلال:

```python
from aranorm import profile

p = profile("العلم نور والعلم حياة. العلم يرفع صاحبه.")
len(p.axes)                          # → 22
p.axes["root_density"]["label"]      # → 'root_rich'
p.insights[0].rule                   # → 'high_quality_positive'
```

## 11. لوكلاء الذكاء الاصطناعي

- استورد الأسماء الأربعة مباشرة من الطبقة العليا:
  `from aranorm import profile, quality, wordfreq, idioms` — لا حاجة
  لاستيراد حزم فرعية.
- الدوال الأربعة كلها حتمية وبلا شبكة: آمنة داخل الاختبارات وCI
  وخطوط الإنتاج القابلة لإعادة الإنتاج.
- إزاحات `IdiomSpan` تعنون النص المصدر بدقة
  (`text[start:end] == text`)؛ و`unique_idioms` مرتّب بأول ظهور منذ
  1.42.0.
- أوامر CLI ‏`textprofile` / `quality` / `freqprofile` / `idioms` تصدر
  الحمولات نفسها التي تصدرها الدوال مع `--json` — قابلة للبرمجة دون
  Python.
- بيان القدرات القابل للقراءة آلياً: `aranorm.capabilities()` يحمل قسماً
  باسم `textmetrics` (الدوال، تسميات الجودة، مقاييس التنوّع).
- ملخص صديق للتوجيهات: «AraNorm يعرض profile() لتوصيف نصي بـ22 محوراً،
  وquality() لدرجة مركّبة 0-100 مع تفصيل المكوّنات، وwordfreq() لمقاييس
  التكرار والتنوّع (TTR، TTR المصحح، TTR الجذري، الكثافة المعجمية، أسّ
  تسِيب)، وidioms() للكشف عن العبارات الثابتة بعناوين إزاحة».

## 12. الأسئلة الشائعة

**هل `profile()` نفسه `analyze_profile()`؟**
نعم — المحرك نفسه والحمولة نفسها. وُجد السطح كي يكون للطبقة العلوية اسم
واضح واحد لكل سؤال.

**لماذا افتراض `wordfreq()` هو `top_n=10` بينما يعيد
`analyze_word_frequency()` حتى 20 مدخلاً؟**
لأن أمر CLI‏ `freqprofile` افتراضه دائماً 10، والسطح يحاكي CLI. مرّر
`top_n=20` لمطابقة افتراض غلاف المحرك؛ وكل مقاييس الخلاصة لا يتأثر بها
`top_n`.

**هل يستخدم `quality()` نماذج؟**
لا — ثمانية مكوّنات قائمة على القواعد وموزونة (الإملاء، الاتساق، التوازن
المعجمي، سهولة القراءة، التشكيل، الغنى البلاغي، التوازن البنيوي، العمق
البلاغي)، حتمية بالكامل وبلا شبكة.

**هل يمكن توصيف عدة نصوص معاً؟**
`AnalysisProfiler().profile_batch(texts)` (المحرك خلف `profile()`) وأمر
CLI‏ `batch` كلاهما موجود؛ كل نص يوصَّف مستقلاً وحتمياً.

**لماذا تغيّر ترتيب `unique_idioms` في 1.42.0؟**
كان مرتّباً حسب المجموعة قبل ذلك، ما يتباين بصمت بين العمليات. ترتيب أول
الظهور حتمي ويطابق ترتيب ظهور المدى في `idioms`.
