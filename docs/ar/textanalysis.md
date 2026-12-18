# تحليل النص بأمر واحد — `textanalysis()` و`contrast()`

> **الإصدار: 1.43.0** — الدالتان الموثّقتان هنا صدرتا في 1.43.0 وهما واجهة
> عامة مستقرة. هذه الصفحة لا تحتوي إلا على قيم مُلتقطة من تنفيذات حقيقية
> على هذا الإصدار بالضبط.

السؤالان المتبقيان من أسئلة «صف هذا النص» اللذان لم تجب عنهما الأسطح
الأخرى بنداء واحد هما: **التشريح الإحصائي الكامل** للنص (كم كلمة؟ وكم
وزن كلمات الوقف؟ وأي الكلمات المحتوية تسوده؟ وما درجة تعقيده؟ وهل يوحي
بلهجة؟) وبلاغة **التضاد (الطباق)** — أي الأزواج المتضادة يوظفها النص
وأين بالضبط؟ ومنذ 1.43.0 صارا نداءً واحداً لكلٍّ منهما::

    from aranorm import textanalysis, contrast

    report = textanalysis(text)
    verdict = contrast(text)

كلتا السطحين يعيدان استخدام المحركات نفسها التي ترفقها العدّة منذ
البداية (`TextAnalyzer` للإحصاء التركيبي و`ContrastAnalyzer` لمسح معجم
التضاد) — تنفيذ واحد، ونقاط دخول متعددة، ولا انحراف. وأمر `contrast` في
سطر الأوامر يمر عبر سطح `contrast()` نفسه.

## المحتويات

- [1. لماذا سطح تحليل النص](#1-لماذا-سطح-تحليل-النص)
- [2. البداية السريعة](#2-البداية-السريعة)
- [3. `textanalysis()` — التقرير الإحصائي التركيبي](#3-textanalysis--التقرير-الإحصائي-التركيبي)
- [4. `contrast()` — أزواج التضاد بإزاحات دقيقة](#4-contrast--أزواج-التضاد-بإزاحات-دقيقة)
- [5. إصلاحا محرك في 1.43.0](#5-إصلاحا-محرك-في-1430)
- [6. سجلات النتائج وJSON](#6-سجلات-النتائج-وjson)
- [7. سطر الأوامر: أمر contrast](#7-سطر-الأوامر-أمر-contrast)
- [8. الأخطاء المحتملة](#8-الأخطاء-المحتملة)
- [9. وصفات مع بقية العدّة](#9-وصفات-مع-بقية-العدّة)
- [10. لوكلاء الذكاء الاصطناعي](#10-لوكلاء-الذكاء-الاصطناعي)
- [11. الأسئلة الشائعة](#11-الأسئلة-الشائعة)

## 1. لماذا سطح تحليل النص

تعرض AraNorm أصلاً أسطحاً مخصصة لأكثر الأسئلة التحليلية: `readability()`
تُدرج النص، و`wordfreq()` تصفّح معجمه، و`profile()` تشغّل المحاور الـ22
كلها. لكن سؤالين ظلّا حصريين للمحركات:

1. **«ما التشريح الإحصائي الكامل لهذا النص؟»** — عدّ الكلمات والرموز،
   حصة كلمات الوقف، جرد الكلمات المحتوية، جداول التكرار، إحصاء الجمل،
   التعقيد، وتلميح اللهجة من كلمات الوقف — في كائن واحد. كان
   `TextAnalyzer` يفعل ذلك كله لكنه كان محصوراً خلف
   `aranorm.analysis.text_analyzer`.
2. **«أين يوظف هذا النص التضاد (الطباق)؟»** — المسح على أكثر من 100
   زوج متضاد بإزاحات حرفية دقيقة. كان `ContrastAnalyzer` خلف
   `aranorm.analysis.contrast_analyzer` ولا يصل إليه غير مستخدمي أمر
   `contrast` في سطر الأوامر دون استيراد وحدة المحرك.

يغلق `textanalysis()` و`contrast()` هذه الفجوة. كلاهما قواعدي وحتمي
بالكامل: لا نماذج، لا شبكة، لا عشوائية.

## 2. البداية السريعة

```python
from aranorm import textanalysis, contrast

# التقرير الإحصائي التركيبي:
report = textanalysis("ذهب الطالب إلى المدرسة مبكراً ليجد المدرسة مفتوحة.")
report.total_tokens          # 8
report.total_words           # 8 (الكلمات العربية غير الفارغة فقط)
report.unique_words          # 7
report.top_content_words     # [('المدرسة', 2), ('الطالب', 1), ...]
report.estimated_complexity  # 'moderate'

# أزواج التضاد بإزاحات دقيقة:
verdict = contrast("الليل والنهار، والصواب والخطأ")
verdict.label                # 'contrastive'
verdict.contrast_pairs_count # 2
verdict.contrast_pairs[0].second_start  # 6
```

## 3. `textanalysis()` — التقرير الإحصائي التركيبي

```python
from aranorm import textanalysis

report = textanalysis("ذهب الطالب إلى المدرسة مبكراً ليجد المدرسة مفتوحة.")

# العدّادات (منفَّذة):
report.total_tokens          # 8  — رموز الفواصل البيضاء
report.total_words           # 8  — الكلمات العربية غير الفارغة فقط
report.unique_words          # 7
report.stop_words_count      # 2
report.stop_words_ratio      # 0.25   (0.0–1.0)
report.content_words_count   # 6
report.content_words_ratio   # 0.75

# جرد المحتوى (الترتيب محفوظ):
report.content_words[:4]     # ['الطالب', 'المدرسة', 'مبكرا', 'ليجد']
report.top_content_words[:3] # [('المدرسة', 2), ('الطالب', 1), ('مبكرا', 1)]

# مقاييس الشكل:
report.avg_word_length       # 5.12
report.lexical_diversity     # 0.875  (الفريد / مجموع الكلمات)
report.stop_word_density     # 2.0    (كلمات وقف لكل جملة)
report.estimated_complexity  # 'moderate'  — 'simple' | 'moderate' | 'complex'
report.sentence_count        # 1
report.avg_sentence_length   # 8.0

# تلميح اللهجة من كلمات الوقف اللهجية:
textanalysis("إيه الأخبار؟ ده كان يوم طويل").dialect_hint  # 'EGY'
```

مثال التعقيد: `simple` إذا تجاوزت نسبة كلمات الوقف 0.55 أو نزل متوسط
طول الكلمة دون 4؛ و`moderate` إذا تجاوزت النسبة 0.35 أو نزل المتوسط
دون 6؛ و`complex` خلاف ذلك. وتلميح اللهجة يطابق كلمات الوقف اللهجية
(EGY/GLF/LEV/IRQ/NOR) الموجودة في النص ويعيد `None` للفصحى السليمة.

مرّر `top_n=` لتحديد سقف `top_content_words` (الافتراضي 10):

```python
textanalysis("...", top_n=3).top_content_words  # ثلاثة أزواج كحد أقصى
```

## 4. `contrast()` — أزواج التضاد بإزاحات دقيقة

```python
from aranorm import contrast

verdict = contrast("الليل والنهار، والصواب والخطأ")

# (منفَّذ)
verdict.label                 # 'contrastive'
verdict.contrast_pairs_count  # 2
verdict.unique_pairs          # 2
verdict.contrast_density      # 1.0 — العضوان من كل زوج موجودان

# أزواج قابلة للعنونة بالإزاحة — الإزاحة للعضو *الثاني*، العضو الذي
# يكمل التضاد:
verdict.contrast_pairs[0].member_a      # 'الليل'
verdict.contrast_pairs[0].member_b      # 'والنهار'
verdict.contrast_pairs[0].second_start  # 6
verdict.contrast_pairs[0].second_end    # 13
verdict.contrast_pairs[0].normalised_key  # ('ليل', 'نهار')

verdict.contrast_pairs[1].member_a      # 'والصواب'
verdict.contrast_pairs[1].member_b      # 'والخطأ'
verdict.contrast_pairs[1].second_start  # 23
```

المطابقة متسامحة مع السوابق العربية المعتادة: `والنهار` و`للنهار`
و`بالنهار` و`نهار` المجردة كلها تطابق مدخل `ليل/نهار` (السوابق
تُجرد، والتعريف يُعالَج، وصور الألف تُوَحَّد). ومنذ 1.43.0 لم تعد
الأرقام والحروف اللاتينية الملتصقة بالعضو (`الخير2020`) تكسر المطابقة
— انظر القسم 5.

الصيغ تُشتق من كثافة التضاد (الكلمات الحاملة للتضاد على مجموع
الكلمات): `"contrastive"` عند الكثافة ≥ 0.05 (`contrastive_threshold`)
و`"moderate"` عند الكثافة ≥ 0.01 (`moderate_threshold`) أو عند وجود أي
زوج، و`"neutral"` خلاف ذلك. النص الفارغ حكم `"neutral"` صالح.

## 5. إصلاحا محرك في 1.43.0

يشحن إصدار 1.43.0 إصلاحين حقيقيين للمحرك، وكلاهما مغطى باختبارات
ارتدادية:

1. **رموز التطويل/الحركات المفردة لم تعد تُحتسب كلمات.** كان
   `TextAnalyzer` يحتسب كل رمز يطابق نمط الحروف العربية — بما في ذلك
   الرموز التي تنظّف إلى السلسلة الفارغة مثل تطويل مفرد `"ـ"` — فتتضخم
   `total_words` وتنخفض `lexical_diversity` و`avg_word_length`:

   ```python
   # (منفَّذ، 1.43.0)
   textanalysis("كتاب ـ علم").total_words          # 2  (كان 3)
   textanalysis("كتاب ـ علم").lexical_diversity    # 1.0 (كان 0.6667)
   textanalysis("كتاب ـ علم").avg_word_length      # 3.5 (كان 2.33)
   textanalysis("كتاب علم").total_words            # 2 (دون تغيير)
   ```

2. **أعضاء التضاد الملتصقة بأرقام/حروف لاتينية تطابق الآن.** كان مُقطِّع
   الكلمات في محرك التضاد يُبقي الأرقام والحروف اللاتينية ملتصقة
   بالكلمات، فتطبَّع `"الخير2020"` إلى `"خير2020"` ولا تطابق مدخلها
   أبداً:

   ```python
   # (منفَّذ، 1.43.0)
   contrast("الخير2020 والشر").contrast_pairs_count  # 1 (كان 0)
   contrast("الخير2020 والشر").label                 # 'contrastive'
   contrast("الخير والشر").contrast_pairs_count      # 1 (دون تغيير)
   ```

## 6. سجلات النتائج وJSON

كلا السجلين dataclass مجمّد بواجهتَي `to_dict()` / `to_json()`:

```python
report = textanalysis("ذهب الطالب إلى المدرسة مبكراً ليجد المدرسة مفتوحة.")
report.to_dict().keys()
# dict_keys(['original_text', 'total_tokens', 'total_words', 'total_chars',
#            'unique_words', 'stop_words_count', 'stop_words_ratio',
#            'content_words_count', 'content_words_ratio', 'content_words',
#            'stop_words_found', 'stop_words_by_category', 'word_frequency',
#            'content_word_frequency', 'top_content_words', 'avg_word_length',
#            'lexical_diversity', 'stop_word_density', 'estimated_complexity',
#            'sentence_count', 'avg_sentence_length', 'dialect_hint', 'extra'])

verdict = contrast("الليل والنهار، والصواب والخطأ")
verdict.to_dict()
# {'contrast_pairs': [{'member_a': 'الليل', 'member_b': 'والنهار',
#                      'second_start': 6, 'second_end': 13,
#                      'normalised_key': ['ليل', 'نهار']}, ...],
#  'contrast_density': 1.0, 'unique_pairs': 2, 'word_count': 4,
#  'label': 'contrastive'}
```

## 7. سطر الأوامر: أمر contrast

يمر أمر `contrast` عبر سطح `contrast()` نفسه (بلا انحراف). منفَّذ على
1.43.0:

```console
$ aranorm contrast "الليل والنهار، والصواب والخطأ"
Label          : contrastive
Contrast pairs : 2
Unique pairs   : 2
Density        : 1.0000
  - الليل ⬌ والنهار @ 6
  - والصواب ⬌ والخطأ @ 23

$ aranorm contrast --json "الخير أجمل من الشر."
{
  "contrast_pairs": [
    {
      "member_a": "الخير",
      "member_b": "الشر",
      "second_start": 14,
      "second_end": 18,
      "normalised_key": [
        "خير",
        "شر"
      ]
    }
  ],
  "contrast_density": 0.5,
  "unique_pairs": 1,
  "word_count": 4,
  "label": "contrastive"
}
```

و`--file/-f` يقرأ النص من ملف، و`aranorm contrast` المجرد بلا نص يقرأ
مدخل stdin (بموجب عقد الإدخال نفسه لبقية أوامر التحليل).

## 8. الأخطاء المحتملة

| الحالة | ما يحدث |
| --- | --- |
| إدخال غير نصي (`textanalysis(123)`) | `InvalidTextError` من `aranorm.exceptions` |
| نص فارغ / مسافات فقط | صالح: تقرير مُصفَّر / حكم `"neutral"` |
| مسار `--file` غير موجود | يطبع CLI ‏`Error: file not found: ...` ويخرج برمز 1 |

## 9. وصفات مع بقية العدّة

```python
from aranorm import textanalysis, contrast, figurate, readability, wordfreq

# التضاد عبر الأسطح — contrast() يعطي الإزاحات وfigurate() يعطي حكم
# صورة الطباق:
t = "العلم نور والجهل ظلام."
contrast(t).contrast_pairs_count        # 2 — ('العلم','والجهل') و('نور','ظلام')
figurate(t).tibaq_count                 # 1 — وقعة ['نور', 'ظلام']

# تركيب حكاية الشكل: الإحصاء + القراءة + التنوع:
report = textanalysis("هذا نص عربي مكتوب بجمل قصيرة واضحة يستعمل كلمات محتوية مفيدة.")
readability("هذا نص عربي مكتوب بجمل قصيرة واضحة يستعمل كلمات محتوية مفيدة.").score  # 68.5
report.estimated_complexity             # 'moderate'
report.lexical_diversity                # 1.0

# هيمنة المعجم — wordfreq() للجدل المرتب وtextanalysis() لفصل
# الوقف/المحتوى:
wordfreq("العلم نور والعلم حياة. العلم يرفع صاحبه.", top_n=3).frequency_table[0].word  # 'العلم'
```

## 10. لوكلاء الذكاء الاصطناعي

- استورد الأسطح من المستوى الأعلى: `from aranorm import textanalysis,
  contrast` (كلتاهما مستقرتان منذ 1.43.0 وجزء من الصادرات العليا الـ234).
- `textanalysis()` = التشريح الإحصائي الكامل بنداء واحد — استخدمه بدل
  أن تدبّر عدّ الكلمات ونسب الوقف وأمثلة التعقيد يدوياً.
- `contrast()` = كشف التضاد/الطباق بإزاحات حرفية دقيقة؛ الأزواج قابلة
  للعنونة (`text[start:end]` يعنون نطاق العضو الثاني).
- الحتمية: المدخلات نفسها → المخرجات نفسها في كل عملية ومنصة. لا
  نماذج، لا شبكة، لا عشوائية.
- الإدخال الفارغ صالح ومُصنَّف: `textanalysis("")` → تقرير مُصفَّر،
  و`contrast("")` → `"neutral"` بلا أزواج.
- الأخطاء مُصنَّفة: الإدخال غير النصي يرفع `InvalidTextError`.
- تبقى أصناف المحرك قابلة للاستيراد للاستخدام المتقدم:
  `aranorm.analysis.text_analyzer.TextAnalyzer` (مع
  `analyze_batch()`/`compare_complexity()`) و
  `aranorm.analysis.contrast_analyzer.ContrastAnalyzer`.

## 11. الأسئلة الشائعة

**س: ما الفرق بين `textanalysis()` و`wordfreq()`؟**
`textanalysis()` يعطي التشريح الكامل (العدّادات، فصل الوقف، جرد المحتوى،
إحصاء الجمل، التعقيد، تلميح اللهجة)؛ و`wordfreq()` يعطي جدول التكرار
المرتب مع مقاييس التنوع المعجمي (صيغ TTR، Zipf). استخدم `textanalysis()`
لحكاية الشكل و`wordfreq()` لترتيب المعجم.

**س: ما الفرق بين `contrast()` ومحور الطباق في `figurate()`؟**
`figurate()` يصنف الصور البلاغية ويجعل الطباق محوراً واحداً من حكم
أسلوبي؛ و`contrast()` هو المسح المخصص للتضاد الذي يعيد كل زوج مطابق
بإزاحات حرفية دقيقة ومفتاح مطبَّع للتجميع. يتفقان على الحالات الواضحة
(كلاهما يجد `نور/ظلام`) ويتكاملان جيداً.

**س: هل يعدّل `textanalysis()` النص؟**
لا. كلا السطحين تحليل قراءة فقط؛ لا تطبيع في المكان.

**س: هل قائمة كلمات الوقف قابلة للضبط؟**
نعم — المحرك يقبل `StopWordsConfig`/`StopWordsRegistry` (انظر دليل
كلمات الوقف). يستخدم السطح المفرد السجل العالمي الافتراضي.

**س: إصدار بايثون؟**
كل ما وُثّق هنا يعمل على بايثون 3.9+ وبلا تبعيات إلزامية.
