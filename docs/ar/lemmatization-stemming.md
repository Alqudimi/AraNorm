# الـ Lemmatization والـ Stemming (`aranorm.lemmatization` / `aranorm.stemming`)

> **ملاحظة:** هذه هي النسخة العربية من دليل
> [Lemmatization & Stemming](../lemmatization-stemming.md). أكواد البرمجة
> والأمثلة واحدة بالضبط لأنها منفَّذة على الحزمة نفسها.

توفّر AraNorm طبقة صرفية كاملة للإرجاع الصرفي: **Lemmatization** (كل
الصيغ المشتقة → lemma القاموسية: `يكتبون` / `كتبوا` → `كتب`) و
**Stemming** (نزع اللواحق والأواسيق: `يكتبون` → `يكتب` / `كتب`).
الطبقتان تعملان **بدون أي تبعيات خارجية من الصندوق**، وكلتاهما تقبلان
محركات قاموسية أثقل عبر خلفيات (backends) اختيارية:

- **خلفيات Lemmatization** — `builtin` (خفيف، صفر تبعيات)، `alma`
  (المُرجِّع Alma المعجم Qabas عبر SinaTools)، `camel` (محرك فك الالتباس
  MLE من CAMeL Tools)، `farasa` (فارسا من QCRI عبر farasapy).
- **خلفيات Stemming** — `builtin` (خفيف، صفر تبعيات)، `tashaphyne`،
  `arlstem` / `arlstem2` (داخل NLTK)، `farasa`.

كل مخرَج في هذه الصفحة نُفِّذ فعلياً على الحزمة المنشورة (الخلفيات
الاختيارية القابلة للتثبيت في بيئة الإصدار شُغِّلت فعلاً؛ والخلفيات
الثقيلة تُقتبس أمثلتها من وثائقها الرسمية مع التنبيه صراحةً).

```python
from aranorm import lemmatize, lemmatize_words, stem_word, stem_words
lemmatize("يكتبون")                              # 'كتب'
lemmatize_words(["المدارس", "يكتبون", "كتاباً"])  # ['مدرسة', 'كتب', 'كتاب']
stem_word("المدارس")                             # 'مدارس'
stem_words(["المدارس", "يكتبون", "الدروس"])       # ['مدارس', 'يكتب', 'دروس']
```

---

## 1. Stem أم Lemma أم Root — أيها تحتاج؟

| الإرجاع | `يكتبون` تصبح | ما هو | استخدمه لـ |
|---|---|---|---|
| **Stem** | `يكتب` / `كتب` | ما يتبقى بعد نزع الأواسيق واللواحق **بدون** تحليل صرفي | فهارس البحث، تمثيل bag-of-words، نمذجة المواضيع |
| **Lemma** | `كتب` | الصورة القاموسية الأساسية التي تُرجَع إليها كل الصيغ | مطابقة مقاطع RAG، تعدين المفردات، إزالة التكرار، تجهيز الترجمة |
| **Root** | `ك ت ب` | الجذر الثلاثي | البحث في النصوص التراثية، الدراسات الصرفية |

توفّر AraNorm الثلاثة: stemming و lemmatization في هذه الصفحة، واستخراج
الجذر الثلاثي عبر `aranorm.utils.extract_root` (انظر
[الأدوات](utils.md)) أو عبر نتائج التفصيل للخلفيات
(`stem_detailed(...).root` مع Tashaphyne).

**قاعدة عملية:** إذا كان لا بد أن تنهار كلمتان مختلفتان في رمز واحد كي
*تتطابقا*، استخدم **lemma** (`قالوا` و `يقول` تصبحان `قال`). أما إن كنت
تريد رمز فهرسة رخيصاً متحفظاً فاستخدم **stem**.

---

## 2. البدء السريع — صفر تبعيات

كلا الخلفيتين المدمجتين لا تحتاج شيئاً بعد `pip install aranorm`.

```python
from aranorm import AraNormLemmatizer, AraNormLightStemmer

lem = AraNormLemmatizer()
lem.lemmatize("يكتبون")     # 'كتب'
lem.lemmatize("المدارس")     # 'مدرسة'  (جمع تكسير → مفرد)
lem.lemmatize("يقول")        # 'قال'   (جدول الأفعال الشاذة)
lem.lemmatize_text("يكتب الولد الدروس في المدارس")
# 'كتب ولد دروس في مدرسة'
lem.lemmatize_words(["المدارس", "يكتبون", "كتاباً"])
# ['مدرسة', 'كتب', 'كتاب']

st = AraNormLightStemmer()
st.stem("المدارس")           # 'مدارس'
st.stem("الْمَدَارِسِ")         # 'مدارس'  (التشكيل والتطويل يُزالان أولاً)
st.stem_text("يكتبون الدروس بانتظام")
# 'يكتب دروس انتظام'
st.stem_words(["المدارس", "يكتبون", "الدروس"])
# ['مدارس', 'يكتب', 'دروس']
```

المُقطِّع (stemmer) يغلّف `aranorm.utils.stemmer.ArabicStemmer` العريق
(بأسلوب ISRI / light10، والمتاح أيضاً باسم `aranorm.utils.stem`)؛ أما
المُرجِّع (lemmatizer) فهو جديد ويضيف معاجم الاستثناءات: أدوات الوصل،
ونحو 50 صيغة شائعة للأفعال الشاذة (`يقول → قال`، `يكون → كان`،
`يرى → رأى`)، ونحو 45 جمع تكسير شائعاً (`مدارس → مدرسة`،
`رجال → رجل`).

**التشكيل والتطويل.** منذ الإصدار 1.16.2 يزيل المُقطِّع المدمج الحركات
والتطويل من كل كلمة قبل تطبيق قواعد السوابق واللواحق، فالنص المشكول
كاملاً (النص القرآني، كتب المتعلمين، كتب الأطفال) يُقطَّع تماماً كالنص
السلس — `stem("كِتَابِهِمْ") == stem("كتابهم") == 'تاب'`، والجملة
المشكولة تعطي المخرج نفسه لصيغتها السلسة. الثابت مقفول باختبارات
`TestBuiltinStemmerDiacritics` في `tests/test_stemming.py`؛ مرِّر
`strip_diacritics=False` إلى `aranorm.utils.stemmer.ArabicStemmer` فقط
إن كنت بحاجة لإبقاء الصيغ المشكولة الخام كما هي.

---

## 3. الدوال أحادية النداء والمصنع

```python
from aranorm.lemmatization import lemmatize, lemmatize_words, lemmatize_detailed, get_lemmatizer
from aranorm.stemming import stem_word, stem_words, stem_text, stem_detailed, get_stemmer

lemmatize("يكتبون")                 # 'كتب'
lemmatize_words(["المدارس", "يكتبون"])  # ['مدرسة', 'كتب']
stem_word("المدارس")                # 'مدارس'
stem_words(["المدارس", "يكتبون"])       # ['مدارس', 'يكتب']
stem_text("يكتبون الدروس بانتظام")     # 'يكتب دروس انتظام'

get_lemmatizer("builtin").lemmatize("سيكتب")   # 'كتب'  (نزع متتابع لس + ي)
get_stemmer("builtin").stem("وكتبهم")          # 'كتب'
```

كل دالة تقبل `backend="..."` للتحويل إلى محرك اختياري (الافتراضي
`"builtin"`):

```python
lemmatize_words(["يكتبون"], backend="farasa")     # يتطلب aranorm[farasa]
stem_words(["يكتبون"], backend="tashaphyne")      # يتطلب aranorm[tashaphyne]
```

إنشاء خلفية غير مثبَّتة التبعيات يفشل **فور الإنشاء** برسالة تثبيت
قابلة للتنفيذ:

```python
from aranorm.lemmatization import get_lemmatizer
get_lemmatizer("camel")
# ImportError: The CAMeL Tools lemmatizer requires the 'camel-tools' package
# and its morphology database. Install the extra with
# 'pip install aranorm[camel]' (or 'pip install camel-tools').
```

*(رسالة منفَّذة فعلياً)*

اكتشف المثبَّت دون إنشاء أي شيء:

```python
from aranorm.lemmatization import available_lemmatizers
from aranorm.stemming import available_stemmers

available_lemmatizers()
# {'builtin': True, 'alma': False, 'camel': False, 'farasa': True}
available_stemmers()
# {'builtin': True, 'tashaphyne': True, 'arlstem': True, 'arlstem2': True, 'farasa': True}
```

*(نُفِّذ في بيئة الإصدار؛ أعلامك تعتمد على المثبَّت لديك.)*

---

## 4. النتائج التفصيلية (`LemmaResult` / `StemResult`)

نداءات `*_detailed` تُرجع نتيجة مُنمَّطة (dataclass) غير قابلة للتعديل
تحمل بيانات الخلفية، وقابلة للتسلسل إلى JSON:

```python
from aranorm.lemmatization import lemmatize_detailed
from aranorm.stemming import stem_detailed

lemmatize_detailed("يقول").to_dict()
# {'word': 'يقول', 'lemma': 'قال', 'backend': 'builtin', 'pos': None, 'root': None}
lemmatize_detailed("يقول").to_json()
# '{"word": "يقول", "lemma": "قال", "backend": "builtin", "pos": null, "root": null}'

stem_detailed("المدارس").to_dict()
# {'word': 'المدارس', 'stem': 'مدارس', 'backend': 'builtin', 'root': None, 'prefix': None, 'suffix': None}
```

مع Tashaphyne تحمل نتيجة التفصيل أيضاً الجذر والأاسيقة واللاحقة:

```python
from aranorm.stemming import stem_detailed
stem_detailed("يكتبون", backend="tashaphyne").to_dict()
# {'word': 'يكتبون', 'stem': 'كتب', 'backend': 'tashaphyne', 'root': 'كتب',
#  'prefix': 'ي', 'suffix': 'ون'}
stem_detailed("المدارس", backend="tashaphyne").to_dict()
# {'word': 'المدارس', 'stem': 'مدارس', 'backend': 'tashaphyne', 'root': 'درس',
#  'prefix': 'الم', 'suffix': ''}
```

*(منفَّذ على Tashaphyne 0.3.6)*

مع Alma/SinaTools و CAMeL Tools تحمل نتيجة الـ lemma إضافياً `pos`
و `root` (القسمان 6 و 7).

---

## 5. مصفوفة تثبيت الخلفيات

```bash
pip install aranorm                    # المُرجِّع والمُقطِّع المدمجان (لا شيء غيرهما)
pip install aranorm[lemmatization]     # sinatools + camel-tools + farasapy
pip install aranorm[stemming]           # tashaphyne + nltk + farasapy
# أو اختر خلفية واحدة:
pip install aranorm[sinatools]         # Alma (معجم Qabas)
pip install aranorm[camel]              # CAMeL Tools
pip install aranorm[farasa]              # farasapy (Java + ملفات QCRI الثنائية)
pip install aranorm[tashaphyne]          # Tashaphyne
pip install aranorm[arlstem]             # ARLSTem / ARLSTem2 من NLTK
pip install aranorm[full]               # كل شيء
```

| الخلفية | المهمة | حزمة PyPI | بيانات إضافية | كيف تم التحقق |
|---|---|---|---|---|
| `builtin` | lemma + stem | — (لا شيء) | لا شيء | منفَّذ، مخرجاته في هذه الصفحة |
| `alma` / `sinatools` | lemma (+ POS + جذر) | `sinatools` | معجم Qabas عبر SinaTools DataDownload | عقد المُحوِّل مختبر؛ والمثال مقتبس من docstring الرسمي |
| `camel` | lemma | `camel-tools` | قاعدة الصرف لـ `MLEDisambiguator.pretrained()` | عقد المُحوِّل مختبر؛ والمثال مقتبس من وثائق CAMeL الرسمية |
| `tashaphyne` | stem (+ جذر) | `tashaphyne` | لا شيء | **منفَّذ** على Tashaphyne 0.3.6 |
| `arlstem` / `arlstem2` | stem | `nltk` | لا شيء | **منفَّذ** على NLTK |
| `farasa` | lemma + stem | `farasapy` | Java + ملفات QCRI (يدوية للمُرجِّع) | رسائل الحماية الفعلية من farasapy مُعادة إنتاجاً؛ الملفات تتطلب تنزيلاً من QCRI |

الأسماء البديلة: `"aranorm"` → `"builtin"`، و `"sinatools"` → `"alma"`،
و `"camel-tools"` → `"camel"`.

---

## 6. Alma (معجم Qabas) عبر SinaTools — lemmas قاموسية

**Alma** هو المُرجِّع العربي مفتوح المصدر (مع وسم POS واستخراج الجذور)
المبني على معجم **Qabas** من مختبر SinaLab في جامعة بيرزيت (Hammouda
وJarrar وKhalilia؛ بدقة 90.5% في Lemmatization حسب ورقة SinaTools).
وهو منشور داخل حزمة [SinaTools](https://github.com/SinaLab/sinatools)،
لذا فالخلفيتان `alma` و `sinatools` هما المُحوِّل نفسه:

```python
from aranorm.lemmatization import SinaToolsLemmatizer

# pip install aranorm[sinatools]  +  تنزيل معجم Qabas عبر SinaTools DataDownload
lem = SinaToolsLemmatizer()                # task="lemmatization", flag="1"
lem.lemmatize("المدارس")                    # lemma قاموسية مشكولة بالكامل

full = SinaToolsLemmatizer(task="full")    # lemma + POS + جذر لكل كلمة
result = full.lemmatize_detailed("ذهب")
result.lemma   # lemma من Qabas
result.pos     # وسم POS من Qabas
result.root    # جذر من Qabas
```

الواجهة الأساسية هي
`sinatools.morphology.morph_analyzer.analyze(text, task, flag)`.
مثالها الرسمي (مقتبس حرفياً من docstring الخاص بـ SinaTools):

```python
from sinatools.morphology.morph_analyzer import analyze

analyze('ذهب الولد الى المدرسة')
# [{
#     "token": "ذهب",
#     "lemma": "ذَهَبَ",
#     "lemma_id": "202001617",
#     "root": "ذ ه ب",
#     "pos": "فعل ماضي",
#     "frequency": "82202"
#   }, { ... "token": "الولد", "lemma": "وَلَدٌ", ... }]
```

ملاحظات:

- وسيط `flag` يرشِّح الحلول: `"1"` (الافتراضي) يُبقي الأعلى تكراراً
  فقط؛ و `"*"` يُرجع كل الحلول من الأعلى تكراراً إلى الأسفل.
- خيارات `task`: `"lemmatization"`، و `"pos"`، و `"root"`، و `"full"`.
- يحمِّل SinaTools ملفات معجم Qabas **عند الاستيراد**، فلا بد من تنزيل
  البيانات (وثائق SinaTools لـ DataDownload) قبل إنشاء الخلفية — وإلا
  رفع المُحوِّل `ImportError` يشرح ذلك بالضبط (رسالة مُتحقَّق منها).

---

## 7. CAMeL Tools — lemmas واعية بالسياق

خلفية `camel` تُشغِّل محرك فك الالتباس MLE من مختبر CAMeL (جامعة نيويورك
أبوظبي) وتأخذ lemma من أعلى تحليل. ولأنه يفك الالتباس عن *الجملة
كاملة*، فهو أقوى خيار حين يحسم السياق بين القراءات:

```python
from aranorm.lemmatization import CamelToolsLemmatizer

# pip install aranorm[camel]  (camel-tools >= 1.5، بايثون >= 3.11)
lem = CamelToolsLemmatizer()
lem.lemmatize_words(["سوف", "نقرأ", "الكتب"])   # جملة واحدة مفكوك الالتباس
```

المثال الرسمي من CAMeL Tools (مقتبس حرفياً من
[وثائق MLEDisambiguator](https://camel-tools.readthedocs.io/en/latest/api/disambig/mle.html)):

```python
from camel_tools.disambig.mle import MLEDisambiguator

mle = MLEDisambiguator.pretrained()
sentence = ['سوف', 'نقرأ', 'الكتب']
disambig = mle.disambiguate(sentence)
lemmas = [d.analyses[0].analysis['lemma'] for d in disambig]
print(' '.join(lemmas))
```

يُنفِّذ المُحوِّل مسار الاستخراج هذا حرفياً، مع شبكة أمان واحدة تحذّر
منها الوثائق الأصلية: الكلمات ذات قائمة تحليلات فارغة تعود إلى صورتها
الظاهرة بدل الرفع. أما نموذج فك الالتباس نفسه فيُبنى **كسولاً عند أول
نداء** (فبقاء استيراد AraNorm رخيصاً)، بينما يُفحص استيراد camel-tools
فور الإنشاء.

---

## 8. Tashaphyne — المُقطِّع الخفيف الكلاسيكي

[Tashaphyne](https://pypi.org/project/Tashaphyne/) (طه زروقي) هو أكثر
المُقطِّعات العربية الخفيفة استخداماً. يكشف الـ stem والأاسيقة واللاحقة
والجذر:

```python
from aranorm.stemming import TashaphyneStemmer

st = TashaphyneStemmer()          # pip install aranorm[tashaphyne]
st.stem("يكتبون")                  # 'كتب'    (منفَّذ)
st.stem("المدارس")                  # 'مدارس'   (منفَّذ)
st.stem_detailed("يكتبون")
# StemResult(word='يكتبون', stem='كتب', backend='tashaphyne',
#            root='كتب', prefix='ي', suffix='ون')
st.stem_detailed("المدارس")
# StemResult(word='المدارس', stem='مدارس', backend='tashaphyne',
#            root='درس', prefix='الم', suffix='')
```

*(كل المخرجات منفَّذة على Tashaphyne 0.3.6)*

---

## 9. ARLSTem و ARLStem2 (داخل NLTK)

ARLSTem مُقطِّع عربي خفيف قاعدي (نزع أل + الواو/الفاء + اللواحق مع
أصناف الحروف)، منشور ضمن NLTK؛ ويضيف ARLSTem2 نزع الأواسيق والدسائح.
كلاهما قواعد صرفة — بلا تنزيلات ولا متون:

```python
from aranorm.stemming import ARLStemStemmer, ARLStem2Stemmer

a1 = ARLStemStemmer()             # pip install aranorm[arlstem]
a1.stem("يكتبون")                  # 'يكتب'    (منفَّذ على NLTK)
a1.stem("المدارس")                  # 'مدارس'    (منفَّذ على NLTK)

a2 = ARLStem2Stemmer()
a2.stem("يكتبون")                  # 'يكتب'    (منفَّذ على NLTK)
a2.stem("المدارس")                  # 'مدارس'    (منفَّذ على NLTK)
```

لاحظ أن ARLSTem يُبقي أاسيقة المضارع (`يكتبون` → `يكتب`): فهو الأكثر
تحفظاً في العائلة. فضّل `tashaphyne` إذا أردت stem أعمق (`كتب`)، أو
مُرجِّعاً إذا أردت الصور القاموسية.

---

## 10. Farasa (من QCRI) — lemma و stem عبر JAR

توفّر فارسا (QCRI) كلاً من lemmatization و stemming. يغلِّف AraNorm
عميل [farasapy](https://pypi.org/project/farasapy/) الذي يُشغِّل ملفات
Farasa الثنائية الرسمية عبر Java:

```python
from aranorm.lemmatization import FarasaLemmatizer
from aranorm.stemming import FarasaStemmer

# pip install aranorm[farasa]  (يتطلب Java)
# ملف segmenter الثنائي يُنزَّل تلقائياً حيث تسمح الشبكة:
st = FarasaStemmer()
st.stem_text("يكتب الولد الدروس")

# ملفات المُرجِّع (LEMMATIZER) غير قابلة للتنزيل التلقائي — نزِّلها من
# https://farasa.qcri.org وفُكَّ الضغط ومرِّر المسار:
lem = FarasaLemmatizer(binary_path="/path/to/FarasaLemmaJar.jar")
lem.lemmatize("يكتبون")
```

كلا سلوكي الحماية رسائل فعلية من farasapy، أُعيد إنتاجها بالتنفيذ:

```python
FarasaLemmatizer()
# Exception: Binaries of this task are not downloadable automatically!
#                     Please download them from qcri website manually, extract
#                     them, then set 'binary_path' to the extracted JAR file
#                     path of this task.

FarasaLemmatizer(binary_path="/nonexistent/FarasaLemma.jar")
# AssertionError: /nonexistent/FarasaLemma.jar not found
```

استخدم `interactive=True` (في الكلاسين) لإبقاء عملية Java واحدة حية
عند معالجة مدخلات صغيرة كثيرة — وإلا فسيشغّل farasapy JVM لكل نداء.

---

## 11. المُرجِّع المدمج: الخوارزمية وحدودها

يعمل المُرجِّع الخفيف (`AraNormLemmatizer`) على كل كلمة، حتمياً:

1. **تطبيع** — نزع التشكيل والتطويل (`يـكـتـبـون` → `يكتبون`).
2. **مراجعة المعاجم** — أدوات الوصل تعود كما هي؛ وصيغ الأفعال الشاذة
   وجموع التكسير تُرجَع عبر الجداول.
3. **نزع أاسيقة وصل واحد** — الأواسيق المركبة `وال/فال/بال/كال/لل/ال`
   تُنزَع دائماً؛ والواو/الفاء المفردتان لا تُنزعان إلا إذا لم يبدأ
   الباقي بـ `ال` (فتصبح `والكتاب` → `كتاب` بينما تبقى `والد` كما هي).
4. **نزع أاسيقة الزمن تتابعياً** (حتى اثنين) — `س/ي/ت/ن` مع قائمة حماية
   للكلمات الشائعة، فتصبح `سيكتب` → `كتب` بينما تحافظ `تاريخ` و
   `سيارة` على شكلهما.
5. **نزع لاحقة صرفية واحدة** — ضمائر الاتصال وعلامات المطابقة، ثم
   مراجعة المعاجم مجدداً.

حدود صريحة (بالتصميم — المُرجِّع الخفيف لا يفك الالتباس):

- `مدرستها` → `مدرس` (لا يُعاد بناء تاء التأنيث المتصلة؛ الخلفيات
  القاموسية تعالج هذا).
- `سأكتب` → `أكتب` (همزة المتكلم ملتبسة مع الأفعال الرباعية فلا تُنزع).
- الصيغ الملتبسة تحتفظ بقراءتها الأكثر شيوعاً: `كتب` → `كتب` (فعل
  «كتب»)، ولا تُجبر على `كتاب`.
- الكلمات النادرة التي تبدأ بـ و/ف قد تُقطع أكثر من اللازم، مثل
  `وزارة` → `زارة` — وهو نفس المقايضة التي يقبلها Tashaphyne وARLSTem.

حين تهم أيٌّ من هذه، بدِّل النداء نفسه إلى خلفية قاموسية:

```python
from aranorm import lemmatize
lemmatize("مدرستها", backend="builtin")     # 'مدرس'   (منفَّذ)
# lemmatize("مدرستها", backend="alma")      # lemma قاموسية
```

---

## 12. اختيار الخلفية

| الحالة | الخلفية الموصى بها | لماذا |
|---|---|---|
| لا تبعيات، عمل دون اتصال، Lambda/Edge | `builtin` | حتمي، صفر تبعيات، سريع |
| بناء مفردات RAG / البحث الدلالي | `alma` أو `camel` | lemmas قاموسية، أعلى جودة مطابقة |
| فهارس IR التقليدية، مرشحات الكلمات المفتاحية | `tashaphyne` أو stem الـ `builtin` | رخيص وسلوك مفهوم جيداً |
| stem + أاسيقة + لاحقة + جذر في نداء واحد | `tashaphyne` | الخلفية الوحيدة التي تكشف الأربعة |
| لديك Java وملفات QCRI أصلاً | `farasa` | محرك واحد للـ lemma والـ stem |
| تقطيع متحفظ، بلا تنزيلات إطلاقاً | `arlstem` | قواعد NLTK، يُبقي أاسيقة المضارع |

---

## 13. سطر الأوامر

الطبقتان كلتاهما أوامر CLI (`aranorm lemmatize` و `aranorm stem` —
50 أمراً فرعياً بالمجموع):

```console
$ aranorm lemmatize "يكتبون"
كتب

$ aranorm lemmatize "يكتب الولد الدروس في المدارس"
كتب ولد دروس في مدرسة

$ aranorm lemmatize "المدارس يكتبون" --json
[
  {
    "word": "المدارس",
    "lemma": "مدرسة",
    "backend": "builtin",
    "pos": null,
    "root": null
  },
  {
    "word": "يكتبون",
    "lemma": "كتب",
    "backend": "builtin",
    "pos": null,
    "root": null
  }
]

$ aranorm stem "يكتبون الدروس بانتظام"
يكتب دروس انتظام

$ aranorm stem "يكتبون المدارس" --backend tashaphyne --detail
يكتبون -> كتب  [tashaphyne]  root=كتب  prefix='ي' suffix='ون'
المدارس -> مدارس  [tashaphyne]  root=درس  prefix='الم' suffix=''

$ aranorm stem --list-backends
builtin    installed
tashaphyne installed
arlstem    installed
arlstem2   installed
farasa     installed

$ aranorm lemmatize --list-backends
builtin    installed
alma       not installed
camel      not installed
farasa     installed

$ aranorm lemmatize "نص من ملف" --file input.txt      # أو عبر stdin
$ echo "يكتبون" | aranorm stem
```

*(كل المخرجات منفَّذة)*. `--backend` يقبل كل اسم بديل من القسم 5؛ و
`--json` يطبع مصفوفة نتائج؛ و `--detail` (لـ stem فقط) يطبع جدولاً لكل
كلمة مع الجذر والأواسيق واللواحق حين تُبلِّغ عنها الخلفية.

---

## 14. ملاحظات الأداء

- المُرجِّع والمُقطِّع المدمجان **جداول قواعد بايثون صرفة** — ميكروثانية
  لكل كلمة تقريباً، بلا تحميل نماذج، وآمنان في بيئات serverless.
- Tashaphyne و ARLSTem أيضاً محركات قواعد داخل العملية (بلا JVM)،
  بتكاليف من رتبة الحجم نفسها.
- خلفية `camel` تبني محرك MLE **مرة واحدة** وتعيد استخدامه — أنشئ
  المُرجِّع مرة واحدة لمتن كامل ولا تنشئه لكل طلب.
- خلفيتا `farasa` تشغِّلان JVM لكل نداء (أو تشاركان واحدة مع
  `interactive=True`) — فضّل نداءات `lemmatize_text` / `stem_text`
  الجماعية على النداءات الفردية.
- `alma` / `sinatools` يحمِّل معجم Qabas عند الاستيراد؛ أبقِ عملية واحدة
  حية بدل إعادة الاستيراد.

---

## 15. أسئلة شائعة

**هل أحتاج أياً من الإضافات؟** لا. الخلفيتان المدمجتان تأتيان مع الحزمة
الأساسية وتغطيان الحالات القياسية. الإضافات ترفع الجودة فقط على الـ
lemmas القاموسية (Alma/CAMeL/Farasa) أو تعطي سلوكيات المُقطِّعات
الكلاسيكية (Tashaphyne/ARLSTem).

**ما هو "Alma" بالضبط؟** Alma هو مُرجِّع معجم Qabas (مختبر SinaLab،
جامعة بيرزيت)، المنشور داخل حزمة SinaTools —
`pip install aranorm[sinatools]`. يحقق 90.5% في lemmatization ويعيد
lemmas مشكولة بالكامل مع POS والجذر. ولأن `alma` و `sinatools`
يسمّيان المحرك نفسه، تعرّف AraNorm الاسمين البديلين و
`AlmaLemmatizer is SinaToolsLemmatizer`.

**لماذا يعيد `stem("المدارس")` ناتج `مدارس` وليس `درس`؟** المُقطِّعات
الخفيفة تنزع الأواسيق واللواحق فقط؛ و `مدارس` هو الـ stem الخفيف الصحيح.
أما الجذر `درس` فمتاح عبر `stem_detailed(..., backend="tashaphyne").root`
أو `aranorm.utils.extract_root`.

**lemma أم stem لفهرس البحث؟** ابدأ بـ lemmas (تنهار إليها صيغ أكثر:
`يقول`/`قال` → `قال`)؛ وإن كانت كلفة الفهرسة هي الحاكمة فالـ stems أرخص.
ولا تخلط بينهما أبداً في فهرس واحد.

**هل مخرجات المُرجِّع المدمج مستقرة؟** نعم — حتمية بالكامل ومقفلة بنحو
40 اختبار انحدار (`tests/test_lemmatization.py`)، تشمل قوائم الحماية
وجداول الشواذ وجمع التكسير وترتيب الأواسيق واللواحق.

---

## 16. إلى أين تذهب بعد ذلك

- الابتلاع أحادي الملف للـ LLMs: [`llms.txt`](../../llms.txt) و
  [`llms-full.txt`](../../llms-full.txt) (جذر المستودع).
- الأدوات التي يبني عليها المُقطِّع الخفيف: [الأدوات](utils.md)
  (`stem` و `extract_root` والمقطِّعات).
- أنماط التكامل للوكلاء و RAG: [لمساعدي الذكاء الاصطناعي](ai-assistants.md).
- مرجع التواقيع لكل تصدير: [مرجع API](api.md).
