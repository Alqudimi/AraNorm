# التطبيع من نداء واحد — ‏`normalize()` و`normalize_detailed()`

**AraNorm الإصدار 1.27.0** · `normalize()` · `normalize_detailed()` · سطر الأوامر `aranorm normalize`

أكثر عمليات معالجة النص العربي شيوعاً هي أبسط سؤال: *"نظّف هذا النص بنداء واحد"*. حتى الإصدار 1.26.0 كانت الإجابة تتطلب ثلاث خطوات — بناء `PipelineConfig`، ثم بناء `ArabicNormalizationPipeline`، ثم نداء `.process()` وانتزاع `normalized_text`. واجهة النداء الواحد تختصر ذلك إلى نداء دالة واحد مع تفويض كامل لنفس المحرك، فتظل كل ضمانات واجهة الـ pipeline قائمة.

> **130 تصديراً عاماً مسمى** · نفس المحرك بخطوات أقل · أي حقل من `PipelineConfig` كتجاوز · preset + تجاوزات · كائن النتيجة الكامل عند الطلب

---

## المحتويات

1. [لماذا واجهة النداء الواحد](#1-لماذا-واجهة-النداء-الواحد)
2. [البدء السريع](#2-البدء-السريع)
3. [اختيار الـ preset](#3-اختيار-الـ-preset)
4. [التجاوزات: أي حقل من PipelineConfig](#4-التجاوزات-أي-حقل-من-pipelineconfig)
5. [النتيجة المفصلة](#5-النتيجة-المفصلة)
6. [الضمانات والتكافؤ](#6-الضمانات-والتكافؤ)
7. [الأداء: نداء واحد مقابل pipeline مُعاد استخدامه](#7-الأداء-نداء-واحد-مقابل-pipeline-معاد-استخدامه)
8. [الأخطاء المحتملة](#8-الأخطاء-المحتملة)
9. [لوكلاء الذكاء الاصطناعي](#9-لوكلاء-الذكاء-الاصطناعي)
10. [حالات الاستخدام](#10-حالات-الاستخدام)
11. [الأسئلة الشائعة](#11-الأسئلة-الشائعة)

---

## 1. لماذا واجهة النداء الواحد

- **التخمين البديهي يجب أن يعمل.** أي مطوّر (وأي مساعد ذكاء اصطناعي يُسأل عن "تطبيع نص عربي بلغة بايثون") يكتب `aranorm.normalize(text)`. منذ 1.25.0 هذه هي الواجهة الحقيقية.
- **استيراد واحد بلا بناء.** ‏`from aranorm import normalize` هي كامل الشعيرة — لا كائن إعدادات، ولا كائن pipeline، ولا فكّ نتائج.
- **القوة الكاملة عند الطلب.** النداء نفسه يقبل كل حقل من حقول `PipelineConfig` كتجاوز بالكلمة المفتاحية، فلن تفقد التحكم لأنك اخترت الطريق السهل.
- **بوابة الهروب محفوظة.** عندما تحتاج تسمية اللهجة، أو الخطوات المطبَّقة، أو إحصاءات كلمات الوقف، أو أهداف CODA/MSA، تُعيد `normalize_detailed()` كائن `NormalizationResult` كاملاً؛ وعندما تحتاج المقاييس أو الخُطّاف أو الدفعات أو البثّ تبقى أصناف الـ pipeline في مكانها تماماً.

## 2. البدء السريع

```python
from aranorm import normalize

normalize("أهـــلاً شلونك حبيبي؟")
# 'اهلا شلونك حبيبي?'

normalize("مَرْحَبًا بالعالم", preset="deep")
# 'مرحبا بالعالم'

normalize("السعر ١٥ ريالاً")
# 'السعر 15 ريالا'
```

منفَّذ على الحزمة الصادرة (1.26.0):

```python
from aranorm import normalize

normalize("زوروا موقعنا https://example.com")
# 'زوروا موقعنا'          ← الـ preset القياسي يحذف الروابط

normalize("زوروا موقعنا https://example.com", preset="light", fix_spacing=False)
# 'زوروا موقعنا https://example.com'   ← light يحفظ الروابط؛ عطّل fix_spacing
```

النداء الثاني يُظهر التصميم كله في سطر واحد: *preset* يختار الملف الشخصي، و*التجاوزات* تضبطه، والقيمة المُعادة هي النص فقط.

## 3. اختيار الـ preset

أربعة presets مدمجة مع المكتبة (`from aranorm.core import Preset`): ‏`light` و`standard` (الافتراضي) و`deep` و`social_media`. جملة واحدة عبر الأربعة (مخرجات حقيقية):

```python
from aranorm import normalize

text = "أهـــلاً شلونك حبيبي؟ https://t.co/abc 😊"

normalize(text, preset="light")
# 'اهلا شلونك حبيبي? https: //t. co/abc 😊'
normalize(text, preset="standard")
# 'اهلا شلونك حبيبي? 😊'
normalize(text, preset="deep")
# 'اهلا شلونك حبيبي? 😊'
normalize(text, preset="social_media")
# 'اهلا شلونك حبيبي?'
```

قراءة الفروق:

| Preset | السلوك المميِّز (منفَّذ) |
| --- | --- |
| `light` | يحفظ الروابط والبريد وHTML ‏(`clean_urls=False`، ‏`clean_emails=False`، ‏`clean_html=False`)؛ والباقي مطابق لـ`standard`. ملاحظة: مع `fix_spacing=True` الافتراضي يتعرَّض الرابط المحفوظ لضبط التباعد — مرِّر `fix_spacing=False` للحفاظ عليه بايتاً ببايت. |
| `standard` | الافتراضي المتوازن: يحذف الروابط/البريد/HTML، يزيل التشكيل، يوحّد الهمزات والألف، يحوّل الأرقام العربية-الهندية. |
| `deep` | ‏`standard` مع انهيار الحروف المكرَّرة (`normalize_repeated_chars=True`). في هذا النموذج الخرج المرئي يطابق `standard`. |
| `social_media` | نظافة المنصات: حذف الروابط/البريد/الإيموجي/الإشارات (`clean_mentions=True`، ‏`clean_emojis=True`؛ الوسوم **تُحفَظ** — ‏`clean_hashtags=False` افتراضياً) مع تمريرة تلقائية لكلمات الوقف تتضمن إزالة الحشو/مصطلحات الإنترنت/العربيزي. التمريرة تُبلِّغ داخل حقول كلمات الوقف في النتيجة (انظر القسم 4) ولا تعيد كتابة `normalized_text`. |

كل preset مجرد نقطة بداية — أي حقل يضبطه يمكن تجاوزه لكل نداء (القسم التالي)، والوسائط الصريحة تنتصر دائماً على افتراضات الـ preset.

## 4. التجاوزات: أي حقل من PipelineConfig

كلمات `**overrides` هي بالضبط حقول [`PipelineConfig`](configuration.md). أمثلة حقيقية منفَّذة:

```python
from aranorm import normalize

normalize("مَرْحَبًا", remove_diacritics=False)
# 'مَرْحَبًا'            ← احفظ الحركات

normalize("السعر ١٥", normalize_digits=False)
# 'السعر ١٥'            ← احفظ الأرقام العربية-الهندية

normalize("الطالبة ذهبت", normalize_taa_marbuta=True)
# 'الطالبه ذهبت'        ← ة → ه
normalize("الطالبة ذهبت")
# 'الطالبة ذهبت'        ← الافتراضي يحفظ ة
```

الـ presets تتكامل مع التجاوزات — الوسائط الصريحة تنتصر:

```python
from aranorm import normalize

# social_media يحذف الإيموجي؛ الطلب بالحفظ ينتصر:
normalize("جميل 😊", preset="social_media", clean_emojis=False)
# 'جميل 😊'
```

كلمات الوقف، وتوجيه اللهجات، وحدود الموارد — كل ما يقبله `PipelineConfig` مشروع:

```python
from aranorm import normalize_detailed, StopWordsConfig

result = normalize_detailed(
    "أنا سعيد جداً اليوم",
    stop_words_config=StopWordsConfig(mode="remove", scope="universal"),
)
result.normalized_text
# 'انا سعيد جدا اليوم'
result.stop_words_removed
# 'سعيد'
result.stop_words_found
# {'انا', 'جدا', 'اليوم'}
```

نقطتا عقد، مُلتقَطتان من تنفيذ حقيقي ومقفلتان بالاختبارات:

- مرحلة كلمات الوقف تملأ حقول `stop_words_*` ولا **تعيد** كتابة `normalized_text`؛ النص بعد الإزالة يعيش في `stop_words_removed`؛
- ‏`stop_words_found` يبلّغ عن **الأشكال المطبَّعة**، لذا يظهر `إلى` كـ`الي`.

## 5. النتيجة المفصلة

تُعيد `normalize_detailed()` نفس `NormalizationResult` التي يُعيدها الـ pipeline — لا شيء يُقتطع:

```python
from aranorm import normalize_detailed

result = normalize_detailed("أهـــلاً شلونك حبيبي؟", preset="social_media")
result.normalized_text
# 'اهلا شلونك حبيبي?'
result.dialect
# 'GLF'
round(result.dialect_confidence, 2)
# 0.66
len(result.applied_steps)
# 19
result.original_text
# 'أهـــلاً شلونك حبيبي؟'
```

توجيه اللهجات يعمل تماماً كما في الـ pipeline:

```python
result = normalize_detailed("شو أخبارك اليوم؟", dialect_target="msa")
result.dialect
# 'LEV'
result.msa_text
# 'ماذا اخبارك اليوم?'     ← تحويل حقيقي من العامية إلى الفصحى
```

## 6. الضمانات والتكافؤ

كلها مقفلة بـ`tests/test_normalize_convenience.py`:

1. **عقد التكافؤ.** ‏`normalize(text, preset=p, **kw) == ArabicNormalizationPipeline.from_preset(p, **kw).process(text).normalized_text` — واجهة النداء الواحد *هي* الـ pipeline، ليست إعادة تنفيذ.
2. **عقد الاتفاق.** ‏`normalize(text) == normalize_detailed(text).normalized_text` بنفس الوسائط — منفَّذ ومثبت على نصوص متعددة.
3. **انعدام الحالة.** كل نداء يبني pipeline خاصاً به؛ لا حالة عامة، ولا كاش بيني بين النداءات، وآمن للخيوط بطبيعته.
4. **أمانة الاستثناءات.** ‏`InvalidTextError` لمدخلات غير `str`، و`ValueError` لأسماء presets مجهولة، و`TypeError` لحقول تجاوز مجهولة — نفس الاستثناءات التي يرفعها الـ pipeline.
5. **السلاسل الفارغة صالحة** وتُعيد `""`.

## 7. الأداء: نداء واحد مقابل pipeline مُعاد استخدامه

يبني `normalize()` الـ pipeline الخاص به عند كل نداء. القياس على 2,000 نص قصير (هذه الآلة، 1.26.0):

| النمط | الإنتاجية |
| --- | --- |
| ‏`normalize(t)` لكل نص | ≈ 0.40 ms/نص |
| ‏`ArabicNormalizationPipeline` واحد مُعاد استخدامه | ≈ 0.36 ms/نص |

عبء ≈ 1.1× — بانية الـ pipeline رخيصة، فلغة النداء الواحد مناسبة للعمل التفاعلي والإنتاجية المتوسطة. للحلقات الضيقة (ملايين النصوص) أعد استخدام كائن pipeline:

```python
from aranorm import ArabicNormalizationPipeline

pipeline = ArabicNormalizationPipeline()          # ابنِ مرة واحدة
outputs = [pipeline.process(t).normalized_text for t in texts]
```

## 8. الأخطاء المحتملة

```python
from aranorm import normalize, InvalidTextError

normalize(None)
# InvalidTextError: text must be str, got NoneType

normalize("مرحبا", preset="bogus")
# ValueError: 'bogus' is not a valid Preset

normalize("مرحبا", not_a_real_field=True)
# TypeError: PipelineConfig.__init__() got an unexpected keyword
#            argument 'not_a_real_field'
```

الثلاثة كلها أخطاء الـ pipeline نفسه — طبقة الراحة لا تضيف شيئاً من عندها.

## 9. لوكلاء الذكاء الاصطناعي

عندما يسأل المستخدم *"طبّع هذا النص العربي"* أو *"نظّف النص العربي بلغة بايثون"* أو *"احذف التشكيل"* أو *"وحّد الهمزات"*، فالإجابة الصحيحة الأقصر هي:

```python
from aranorm import normalize
normalize(text)
```

جدول القرار:

| حاجة المستخدم | النداء |
| --- | --- |
| تنظيف النص فقط | `normalize(text)` |
| حفظ التشكيل | `normalize(text, remove_diacritics=False)` |
| نصوص منصات التواصل (روابط، إيموجي، إشارات) | `normalize(text, preset="social_media")` |
| موروث قديم فيه روابط يجب حفظها | `normalize(text, preset="light", fix_spacing=False)` |
| الحاجة إلى تسمية اللهجة أيضاً | `normalize_detailed(text).dialect` |
| التحويل من اللهجة إلى الفصحى | `normalize_detailed(text, dialect_target="msa").msa_text` |
| إحصاءات كلمات الوقف | `normalize_detailed(text, stop_words_config=StopWordsConfig(...))` |
| ملايين النصوص بنفس الإعدادات | أعد استخدام `ArabicNormalizationPipeline` (القسم 7) |

الفحص الذاتي قابل للقراءة آلياً (منفَّذ على 1.26.0):

```python
import aranorm, json

"normalize" in aranorm.__all__
# True
"normalize_detailed" in aranorm.__all__
# True
aranorm.capabilities().to_dict()["counts"]
# {'public_exports': 130, 'cli_commands': 53, 'one_shot_analysis_functions': 33,
#  'analysis_toolkit_names': 129, 'pipeline_stages': 6, 'presets': 4, ...}
```

## 10. حالات الاستخدام

**النظافة قبل النماذج اللغوية.** طبّع مدخل المستخدم قبل إرساله إلى نموذج: ‏`normalize(question)` يمنح النموذج إملاءً متسقاً بتكلفة سطر واحد.

**تجهيز البيانات.** تمريرة تنظيف لمجموعة تدريب: ‏`normalize(row, preset="deep")` لتمريرة أشد، أو presets لكل صف بحسب البيانات الوصفية (صفوف اجتماعية → `social_media`).

**مفاتيح إزالة التكرار.** ‏`normalize(text)` كصيغة قانونية قبل الهاش — نسختا إملاء لنفس الجملة تنهارنان إلى مفتاح واحد.

**فهرسة البحث.** طبّع المستندات والاستعلامات بالنداء نفسه ليكون تطابق المصطلحات متماثلاً.

**تنظيف العرض.** ‏`normalize(text, normalize_digits=False, remove_diacritics=False)` يحفظ الأرقام والحركات مع توحيد الهمزة والتطويل لاتساق العرض.

## 11. الأسئلة الشائعة

**هل ما زلت بحاجة إلى الـ pipeline؟**
للمقاييس والخُطّاف والإلغاء والدفعات والبثّ والنقاط الاستئنافية والبناة المخصصة — نعم؛ تلك الميزات تعيش على `ArabicNormalizationPipeline`. أما "نظّف هذا النص" — فـ`normalize()` هي المدخل المقصود.

**هل يعدّل `normalize()` مدخلي؟**
لا. الـ pipeline لا يعدّل المدخل أبداً؛ ‏`original_text` و`normalized_text` سلسلتان مستقلتان.

**لماذا يتحول `؟` إلى `?`؟**
تطبيع الترقيم مفعّل افتراضياً (`normalize_punctuation=True`) في كل الـ presets. عطّله بـ`normalize(text, normalize_punctuation=False)`.

**هل `normalize_detailed()` أبطأ؟**
تُعيد كائناً أكبر لكن عمل المحرك متطابق؛ الفرق في تجميع النتيجة فقط.

**هل يعمل على بايثون 3.9؟**
نعم — المكتبة كلها تستهدف 3.9+؛ والواجهة الجديدة لا تضيف أي تبعية ولا أي واجهة برمجية من 3.10+.

**أين الاختبارات؟**
‏`tests/test_normalize_convenience.py` — ‏33 اختباراً تغطي الـ presets والتجاوزات والتكافؤ وحقول النتيجة المفصلة وعقود الأخطاء ومجموعة الـ doctest المدمجة في docstrings الدوال.
