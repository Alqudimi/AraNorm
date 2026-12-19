# التقرير التركيبي بأمر واحد — `report()`

> **الإصدار: 1.44.0** — الدالة الموثّقة هنا صدرت في 1.44.0 وهي واجهة عامة
> مستقرة. هذه الصفحة لا تحتوي إلا على قيم مُلتقطة من تنفيذات حقيقية على
> هذا الإصدار بالضبط.

سؤال «ما الصورة الكاملة لهذا النص؟» كان يتطلب دائماً تسعة نداءات منفصلة —
الإحصاء، والمشاعر، والعواطف، والكيانات، والموضوع، والكلمات المفتاحية،
والقراءة، والأسلوب، والملخص. ومنذ 1.44.0 صار نداءً واحداً::

    from aranorm import report

    r = report(text)

`report()` لا تعيد تنفيذ أي شيء: إنها تُركّب الأسطح التسعة القائمة، فكل
حقل مطابق بتّياً لنداء السطح المقابل — تنفيذ واحد، وعشر نقاط دخول، ولا
انحراف. وكل شيء قائم على القواعد ومحدَّد تماماً: بلا نماذج، وبلا شبكة،
وبلا عشوائية.

## المحتويات

- [1. لماذا سطح التقرير](#1-لماذا-سطح-التقرير)
- [2. البداية السريعة](#2-البداية-السريعة)
- [3. سجل `TextReport`](#3-سجل-textreport)
- [4. ملخص `overview`](#4-ملخص-overview)
- [5. المعاملات والتحقق](#5-المعاملات-والتحقق)
- [6. الإدخال الفارغ صالح](#6-الإدخال-الفارغ-صالح)
- [7. JSON وسطر الأوامر](#7-json-وسطر-الأوامر)
- [8. إصلاح المحرك في 1.44.0: دمج سوابق الكلمات المفتاحية](#8-إصلاح-المحرك-في-1440-دمج-سوابق-الكلمات-المفتاحية)
- [9. وصفات مع بقية العدّة](#9-وصفات-مع-بقية-العدّة)
- [10. لوكلاء الذكاء الاصطناعي](#10-لوكلاء-الذكاء-الاصطناعي)
- [11. الأسئلة الشائعة](#11-الأسئلة-الشائعة)

## 1. لماذا سطح التقرير

لكل سؤال تحليلي تجيب عنه AraNorm سطح مخصص بنداء واحد — `textanalysis()`
للإحصاء، و`sentiment()` للاتجاه، و`emotions()` لمجموعات بلاتشيك
الثماني، و`entities()` للكيانات المسماة، و`topics()` لتصنيف الموضوع،
و`keywords()` للكلمات المحتوية الأبرز، و`readability()` للدرجة من 0 إلى
100، و`style()` للسجل اللغوي، و`summarize()` للملخص الاستخلاصي. هذا هو
التصميم الصحيح للأسئلة المركزة — لكن أشهر طلب حقيقي هو ببساطة
**«حلّل لي هذا النص»**، وكانت الإجابة عنه تتطلب ربط تسعة نداءات وتسعة
سجلات نتائج يدوياً.

`report()` تسد هذه الفجوة لكلاء الذكاء الاصطناعي ولوحات المعلومات
والخطوط التي تريد الصورة الكاملة أولاً والتنقيب في التفاصيل لاحقاً.
كل محرك يعمل مرة واحدة بالضبط؛ ويُنسخ كل حكم حكماً بحكماً إلى السجل
التركيبي، فالتنقيب اللاحق في `sentiment()` مثلاً لا يمكن أن يخالف ما
أريته بالفعل في التقرير.

## 2. البداية السريعة

```python
from aranorm import report

r = report(
    "فاز المنتخب الوطني بالمباراة النهائية في الرياض مساء أمس وسط فرحة "
    "كبيرة جماهيره. وقال المدرب إن الفريق حقق إنجازاً رائعاً بعد عمل "
    "طويل، وأشاد الجماهير باللاعبين."
)

r.word_count             # 26
r.sentence_count         # 2
r.estimated_complexity   # 'moderate'
r.sentiment_label        # 'positive'
r.sentiment_score        # 0.425
r.dominant_emotion       # 'joy'
r.primary_topic          # 'sport'
r.topic_confidence       # 1.0
r.entity_count           # 2
r.entities_by_type       # {'person': 1, 'location': 1}
r.keywords               # ['المنتخب', 'الوطني', 'بالمباراة', 'النهائية', 'الرياض']
r.readability_label      # 'easy'
r.style_label            # 'digital'
r.summary_sentence_count # 2
```

## 3. سجل `TextReport`

`TextReport` فئة بيانات مجمّدة — كل حقل منسوخ حكماً بحكماً من نتيجة
السطح المقابل (كل القيم أدناه منفَّذة على 1.44.0):

| الحقل | المصدر | القيمة على نص الرياضة |
| --- | --- | --- |
| `original_text` | — | النص المدخل دون تغيير |
| `word_count` | `textanalysis().total_words` | `26` |
| `sentence_count` | `textanalysis().sentence_count` | `2` |
| `avg_sentence_length` | `textanalysis().avg_sentence_length` | `13.0` |
| `lexical_diversity` | `textanalysis().lexical_diversity` | `1.0` |
| `estimated_complexity` | `textanalysis().estimated_complexity` | `'moderate'` |
| `dialect_hint` | `textanalysis().dialect_hint` | `None` |
| `sentiment_label` | `sentiment().label` | `'positive'` |
| `sentiment_score` | `sentiment().score` | `0.425` |
| `dominant_emotion` | `emotions().dominant_emotion` | `'joy'` |
| `emotion_confidence` | `emotions().confidence` | `1.0` |
| `primary_topic` | `topics().primary_topic` | `'sport'` |
| `topic_confidence` | `topics().confidence` | `1.0` |
| `top_topics` | `topics().top_topics` | `['sport', 'community', 'culture']` |
| `entity_count` | `entities().entity_count` | `2` |
| `entities_by_type` | `entities().by_type` (مُعدودة) | `{'person': 1, 'location': 1}` |
| `keywords` | `keywords(top_n=…).top_keywords` | `['المنتخب', 'الوطني', 'بالمباراة', 'النهائية', 'الرياض']` |
| `keyword_count` | `keywords().keyword_count` | `5` |
| `readability_score` | `readability().score` | `65.58` |
| `readability_label` | `readability().readability_label` | `'easy'` |
| `style_label` | `style().label` | `'digital'` |
| `summary_text` | `summarize(max_sentences=…).summary_text` | الجملتان الأعلى رتبةً (تساوي المدخل هنا) |
| `summary_sentence_count` | `summarize().summary_sentence_count` | `2` |

لا انحراف بالبناء — التركيب هو هذه النداءات نفسها:

```python
from aranorm import sentiment

# فحص التطابق المنفَّذ:
r = report("فاز المنتخب الوطني بالمباراة النهائية في الرياض مساء أمس.")
sentiment("فاز المنتخب الوطني بالمباراة النهائية في الرياض مساء أمس.").label == r.sentiment_label
# True
```

## 4. ملخص `overview`

`overview` ملخص من سطر واحد، محدَّد ومستقر لمستهلكي JSON:

```python
r = report("فاز المنتخب")
r.overview
# 'words=2 sentences=1 complexity=moderate sentiment=positive(0.9000) emotion=neutral(0.0000) '
#  'topic=sport(1.0000) entities=0[] keywords=[المنتخب، فاز] readability=easy(70.00) '
#  'style=digital summary_sentences=1'
```

وهو مضمَّن في `to_dict()` / `to_json()` تحت المفتاح `"overview"`.

## 5. المعاملات والتحقق

```python
report(text, *, top_n=5, max_sentences=2)
```

- `top_n` — عدد الكلمات المفتاحية المُبقاة (الافتراضي 5، مطابق
  لـ`keywords(top_n=…)`). القيم الأصغر من 1 ترفع `ConfigurationError`.
- `max_sentences` — أقصى عدد جمل في الملخص الاستخلاصي (الافتراضي 2،
  مطابق لـ`summarize(max_sentences=…)`). القيم الأصغر من 1 ترفع
  `ConfigurationError`.

```python
from aranorm import report

report("", top_n=0)
# ConfigurationError: report() top_n must be >= 1, got 0
report("", max_sentences=0)
# ConfigurationError: report() max_sentences must be >= 1, got 0
report(12345)
# InvalidTextError: report() expects a str, got int
```

## 6. الإدخال الفارغ صالح

النص الفارغ أو الرموز البيضاء فقط ليست خطأً — كل حكم جزئي يعود إلى
عقده الفارغ الموثَّق:

```python
r = report("")
r.word_count             # 0
r.estimated_complexity   # 'simple'
r.sentiment_label        # 'neutral'
r.dominant_emotion       # 'neutral'
r.primary_topic          # 'general'
r.entity_count           # 0
r.entities_by_type       # {}
r.keywords               # []
r.readability_label      # 'unknown'
r.style_label            # 'digital'
r.summary_text           # ''
```

## 7. JSON وسطر الأوامر

السجل يُسلَّسل بـ`to_dict()` / `to_json()`؛ وأمر سطر الأوامر يمر عبر
السطح نفسه (لا انحراف):

```console
$ aranorm report "فاز المنتخب"
Words            : 2
Sentences        : 1
Complexity       : moderate
Sentiment        : positive (0.9000)
Dominant emotion : neutral (0.0000)
Topic            : sport (1.0000)
Entities         : 0
Keywords         : ['المنتخب', 'فاز']
Readability      : easy (70.00)
Style            : digital
Summary          : فاز المنتخب
```

الخيارات: النص موضعيّاً أو `--file/-f` (الملف المفقود يطبع
`Error: file not found: …` إلى stderr ويخرج برمز 1)، و`--top-n N`،
و`--max-sentences N`، و`--json` للحصول على حشوة `to_dict()` بالضبط.

## 8. إصلاح المحرك في 1.44.0: دمج سوابق الكلمات المفتاحية

`report()` تُركّب `keywords()`، لذا ترث إصلاح المحرك الحقيقي في 1.44.0:
**كان `KeywordExtractor` يبلّغ عن صيغ سطحية ملصوقة بسوابق للكلمة نفسها
كأنها كلمات مفتاحية لا صلة بينها.** نص «الطاقة الشمسية مصدر مهم للطاقة
النظيفة والطاقة المتجددة» كان يبلّغ عن `والطاقة` / `للطاقة` / `الطاقة`
كثلاث كلمات مفتاحية منفصلة بتكرار 1 لكلٍّ منها — التكرار الحقيقي 3
لكلمة `الطاقة` (37.5% من ذلك النص) كان مشتتاً على ثلاث مدخلات،
والكلمة المفتاحية الحقيقية الأولى كانت مدفونة بالدرجة 0.625.

الآن تُجمع المرشّحات بمفتاح مرجعي محافظ مُجرَّد من السوابق، وتُدمج
التكرارات، وتُبقى الصيغة السطحية الممثِّلة (الأعلى تكراراً، وللمساواة
الأبكر موقعاً):

```python
from aranorm import keywords

# منفَّذ على 1.44.0:
kw = keywords("الطاقة الشمسية مصدر مهم للطاقة النظيفة والطاقة المتجددة")
kw.keywords[0]           # ('الطاقة', 0.875)   — كانت ('الطاقة', 0.625)
kw.keyword_count         # 6                   — كانت 8
kw.top_keywords          # ['الطاقة', 'الشمسية', 'النظيفة', 'المتجددة', 'مصدر', 'مهم']
```

قواعد التجريد محافظة عمداً حتى لا تُؤكل حروف الجذر أبداً: `ال` تحتاج
٤ أحرف فأكثر، و`لل` المدمجة (لِ + ال تُسقط الألف) تحتاج ٥ فأكثر،
و`و`/`ف` تحتاجان ٥ فأكثر، و`ب`/`ل`/`ك` تحتاج ٦ فأكثر — فتبقى
كتاب ولسان ولعبة وكريم وولد لكن بحروفها الأولى. وفي مقال إخباري حقيقي
أصبحت `محطات`+`المحطات` المدموجتان (التكرار الحقيقي 2) تسبقان
الكلمات المفردة ترتيباً صحيحاً:

```python
news = ("أعلنت وزارة الطاقة عن خطة وطنية لتوسيع إنتاج الطاقة المتجددة. "
        "تشمل الخطة بناء عشرة محطات شمسية خلال السنوات الخمس القادمة. "
        "وقال وزير الطاقة إن المشروع سيوفر آلاف فرص العمل للشباب. "
        "كما تسهم المحطات الجديدة في خفض انبعاثات الكربون.")
kw = keywords(news)
kw.top_keywords[:3]      # ['الطاقة', 'محطات', 'أعلنت']  — محطات صارت الثانية
```

ومرجع TF-IDF يُبنى بالمفاتيح المرجعية نفسها، فالكلمة المدموجة تجد
تكرارها الوثائقي كالمعتاد.

## 9. وصفات مع بقية العدّة

```python
from aranorm import report, textanalysis

# الصورة الكاملة أولاً، ثم التنقيب في الإحصاء المهم:
r = report(article)
if r.sentiment_label == "negative":
    stats = textanalysis(article)      # المحرك نفسه، الأرقام نفسها
    print(stats.top_content_words)

# فحص أولي سريع بالأحكام المهمة فقط:
triage = {
    "topic": r.primary_topic,
    "sentiment": r.sentiment_label,
    "emotion": r.dominant_emotion,
    "readability": r.readability_label,
}
```

## 10. لوكلاء الذكاء الاصطناعي

- الاستيراد: `from aranorm import report` — أو النداء المباشر
  `aranorm.report(text)` على الحزمة.
- نداء واحد يعيد الإحصاء + المشاعر + العاطفة + الموضوع + الكيانات +
  الكلمات المفتاحية + القراءة + الأسلوب + الملخص؛ وانزل إلى الأسطح
  المخصصة (`sentiment(text)`، `topics(text)`، …) عندما يحتاج حكم واحد
  سلسلة أدلته — القيم مضمونة التطابق.
- `to_dict()` / `to_json()` مستقرتان للاستهلاك البرمجي؛ و`overview`
  ملخص محدَّد مضغوط.
- النص الفارغ صالح (عقود فارغة موثَّقة لكل حكم جزئي)؛ وغير-`str`
  يرفع `InvalidTextError`؛ و`top_n`/`max_sentences` الأصغر من 1 ترفع
  `ConfigurationError`.
- سطر الأوامر: `aranorm report [TEXT] [--file FILE] [--top-n N]
  [--max-sentences N] [--json]`.
- كل شيء محدَّد: المدخل نفسه يعطي المخرج نفسه في كل تشغيلة.

## 11. الأسئلة الشائعة

**س: هل `report()` أبطأ من نداء الأسطح التسعة؟**
ج: لا — إنها تنادي كل محرك مرة واحدة بالضبط، وهو ما كنت ستفعله يدوياً؛
لا حمل إضافي سوى نسخ السجل.

**س: هل يتضمن التقرير سلاسل الأدلة (الكلمات المطابقة، نطاقات الكيانات،
درجات الجمل)؟**
ج: لا — التقرير يحمل الأحكام؛ ونادِ السطح المخصص
(`sentiment(text)`، `entities(text)`، `summarize(text)`، …) عندما تحتاج
الدليل. الأحكام مضمونة التطابق.

**س: ما الفرق بين `report()` و`textanalysis()`؟**
ج: `textanalysis()` هي التشريح الإحصائي وحده (العدّ، ومزيج الوقف
والمحتوى، وجداول التكرار، والتعقيد، وتلميح اللهجة). أما `report()`
فتبدأ من ذلك التشريح وتضيف المشاعر والعاطفة والموضوع والكيانات
والكلمات المفتاحية والقراءة والأسلوب والملخص.

**س: هل يمكن قصر فئات الكيانات أو الموضوعات؟**
ج: ليس عبر `report()` — إنها تشغّل المسح الكامل الافتراضي. نادِ
`entities(text, detect_types=[...])` / `topics(text, topics=[...])`
مباشرةً للنسخ المقيدة.
