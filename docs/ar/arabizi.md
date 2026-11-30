# العربيزي (العربية بالحروف اللاتينية) — دليل

> **النسخة الإنجليزية:** [Arabizi (Latin-Script Arabic) Guide — العربيزي](../arabizi.md)

**العربيزي (Arabizi)** عربيةٌ تُكتب بحروف لاتينية وأرقام: `2na 3ndi 7aga` بدلًا من «أنا عندي حاجة»، و`7abibi` بدلًا من «حبيبي». وُلد في عصر الرسائل القصيرة/IRC بتسعينيات القرن الماضي بين ناطقين بالعربية علقوا بلوحات مفاتيح إنجليزية أو هواتف عاجزة عن عرض الحروف العربية، وما يزال حاضرًا في كل مكان — واتساب، وإكس/تويتر، وتعليقات إنستغرام، ودردشات الألعاب. تكشف عنه AraNorm، وتحسب درجته، وتحوّله صوتيًا إلى الحروف العربية، وتوسّع اختصارات الدردشة فيه، وتعامل كلماته الوظيفية ككلمات وقف — كل ذلك بصفر تبعيات.

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
from aranorm.utils.language_detector import LanguageDetector

# Detect: is this Arabizi at all?
detector = LanguageDetector()
detector.detect_detailed("2na 3ndi 7aga").label  # "arabizi"

# Convert: turn Latin-script Arabic into Arabic script
pipeline = ArabicNormalizationPipeline(PipelineConfig(handle_arabizi=True))
result = pipeline.process("صباح الخير 7abibi kifak")
result.normalized_text  # صباح الخير حابيبي كيفاك
```

---

## ما هو العربيزي؟

ظهر العربيزي (ويُسمى أيضًا *Arabish*، أو *العربيزي/العربية الفرنكو*، أو *أبجدية الدردشة العربية*) حين احتاج الناطقون بالعربية إلى كتابة العربية على عتاد وبرمجيات لا تدعم سوى الأبجدية اللاتينية. ولأن اللاتينية حروفها أقل من حروف العربية الساكنة البالغة 28 حرفًا، استعار الكتّاب **الأرقام** لتمثيل الأصوات العربية التي لا مقابل لاتيني لها — واختيرت لأن *شكل* الرقم يشبه الحرف العربي.

| الرقم | الحرف العربي | الصوت | السبب |
|:-----:|:-------------:|:------:|-----|
| `2` | ء | ʾ (همزة) | الشكل يشبه الهمزة على الألف أ |
| `3` | ع | ʿ (عين) | شكل معكوس لع |
| `4` | ش | sh | استعمال شامي (شكل ش بنقاطها) |
| `5` | خ | kh | الشكل يشبه خ |
| `6` | ط | ṭ | الشكل يشبه ط |
| `7` | ح | ḥ | الشكل يشبه ح |
| `8` | ق | q | شكل ق في بعض الخطوط |
| `9` | ص | ṣ | الشكل يشبه ص |

أما بقية الحروف اللاتينية فتطابق واحدًا بواحد (`b` → ب، `t` → ت، ...) وتغطي الحروف المزدوجة (digraphs) أصواتًا يعجز عنها حرف واحد (`sh` → ش، `kh` → خ، `gh` → غ).

### لماذا يهم ذلك في معالجة اللغات الطبيعية (NLP)

- **الحجم**: كميات هائلة من العربية اللهجية على وسائل التواصل مكتوبة بالحروف اللاتينية — والمدونات النصية التي لا تتعامل إلا مع الحروف العربية تفقدها بصمت.
- **التباعد**: تهجئة العربيزي غير موحدة (`7aga` / `7agah` / `haga` / `حاجة` قد تظهر كلها في خيط واحد)، مما يكسر مطابقة المعجم وقوائم كلمات الوقف والبحث.
- **الحروف المختلطة**: المنشورات الواقعية تخلط بحرية `شلونك 7abibi kifak` — فعلى خطوط المعالجة التعامل مع الحرفين في تيار رموز واحد.

## دعم العربيزي في AraNorm بنظرة سريعة

| المكوّن | الوحدة | ما يفعله |
|---|---|---|
| `ArabiziProcessor` | `aranorm.processors.arabizi_processor` | تحويل صوتي (transliteration) قائم على القواعد من العربيزي إلى الحروف العربية |
| `LanguageDetector` | `aranorm.utils.language_detector` | يوسم النص `arabic` / `arabizi` / `latin` / `mixed` مع `arabizi_score` |
| `ArabiziStopProcessor` | `aranorm.processors.arabizi_stop_processor` | يزيل رموز كلمات وقف العربيزي من النص اللاتيني الخام |
| `StopWordsConfig(remove_arabizi=True)` | `aranorm.core.stop_words_config` | يدمج قائمة كلمات وقف العربيزي في إزالة كلمات الوقف |
| `ChatNormalizer` / `WhatsAppNormalizer` / `TwitterNormalizer` | `aranorm.processors.platform_processors` | توسيع اختصارات الدردشة (`plz` → من فضلك) من `chat_abbreviations.json`؛ وإزالة RT/الإشارات/التنسيق |
| `data/stopwords/arabizi.txt` | ملف بيانات | 22 رمز كلمة وقف بالعربيزي |
| `data/chat_abbreviations.json` | ملف بيانات | 38 زوج اختصار/توسيع للدردشة |
| `data/arabizi_mappings.json` | ملف بيانات | **بيانات ميتة** — لا يحمّلها أي كود (انظر أدناه) |

> **تلميح:** كل ما في هذا الدليل متحقَّق منه مقابل AraNorm v1.16.1. جداول التحويل أدناه منسوخة من *الجداول المضمّنة في الكود المصدري*، وهي وحدها التي تُطبَّق فعلًا وقت التشغيل.

## جداول التحويل النشطة

لا يقرأ `ArabiziProcessor` الملفَ `data/arabizi_mappings.json`. قواعد تحويله قاموسان مضمّنان معرَّفان مباشرةً في `src/aranorm/processors/arabizi_processor.py` — وهذان هما الجدولان أدناه، وهما الوحيدان اللذان يُطبَّقان.

### الأرقام والرموز (`_mapping`)

| المدخل | الخرج | | المدخل | الخرج |
|:-----:|:------:|---|:-----:|:------:|
| `2` | ء | | `7` | ح |
| `3` | ع | | `8` | ق |
| `4` | ش | | `9` | ص |
| `5` | خ | | `@` | ع |
| `6` | ط | | `$` | ش |

### الحروف المزدوجة — تُطبَّق قبل الحروف المفردة

داخل كل رمز، يستبدل المُعالِج أولًا (بهذا الترتيب بعينه) `sh` → ش، و`kh` → خ، و`gh` → غ، ثم يحوّل بقية المحارف واحدًا واحدًا. وهناك رمز واحد بمعاملة خاصة: الرمز الكامل `eh` يحوَّل إلى ه (بمعنى «ماذا» المصرية).

| الحرف المزدوج | الخرج | | الحرف المزدوج | الخرج |
|:-------:|:------:|---|:-------:|:------:|
| `sh` | ش | | `gh` | غ |
| `kh` | خ | | `eh` (الرمز الكامل) | ه |

### الحروف اللاتينية (`_letter_mapping`)

| الحرف | الخرج | | الحرف | الخرج | | الحرف | الخرج |
|:------:|:------:|---|:------:|:------:|---|:------:|:------:|
| `a` | ا | | `k` | ك | | `w` | و |
| `b` | ب | | `l` | ل | | `y` | ي |
| `t` | ت | | `m` | م | | `i` | ي |
| `j` | ج | | `n` | ن | | `e` | ي |
| `d` | د | | `h` | ه | | | |
| `r` | ر | | `f` | ف | | | |
| `s` | س | | | | | | |

### حروف لاتينية تمر دون ترجمة

يغطي جدول الحروف المضمّن 17 من أصل 26 حرفًا لاتينيًا. وهذه **تمر دون تغيير (pass-through)**: `c` و`g` و`o` و`p` و`q` و`u` و`v` و`x` و`z`، إضافة إلى الرقمين `0` و`1` (لا توجد لهما قاعدة تحويل).

```python
from aranorm.processors import ArabiziProcessor

proc = ArabiziProcessor()
proc.transform("7aga")     # 'حاgا'   — g survives
proc.transform("shukran")  # 'شuكران' — sh resolved, u survives
proc.transform("9adiq")    # 'صاديq'  — q survives
proc.transform("omg")      # 'oمg'    — o and g survive
```

> **لماذا؟** يحتوي الملف `data/arabizi_mappings.json` *فعلًا* على جداول أكمل — الحروف `g` → ج، و`o` → و، و`u` → و، و`c` → ك، و`p` → ب، و`q` → ق، و`v` → ف، و`x` → كس، و`z` → ز، وحروفًا مزدوجة إضافية (`dh`، `th`، `zh`، `3'`، `7'`، `2'`، `ch`، `2a`، `2e`)، وقاموس `common_words` (`7abibi` → حبيبي، و`ana` → أنا، و`shukran` → شكراً، ...). **لكن لا وحدة في المكتبة تحمّل ذلك الملف**، فلا شيء من ذلك يُطبَّق. هذا قصور معروف — انظر [ملفات البيانات](data-files.md) للتفاصيل. والعواقب: `7aga` → `حاgا` (وليس حاجة)، و`7abibi` → `حابيبي` (وليس حبيبي)، والكلمات الإنجليزية المخلوطة في النص تحتفظ بحروفها غير المترجمة.

سلوكان آخران جديران بالمعرفة: الرموز **تُحوَّل إلى حالة صغرى قبل التحويل** (`MARHABA` → مارهابا)، ولا ينطلق التحويل إلا على الرموز المطابقة لـ `ARABIZI_WORD_PATTERN` (`[A-Za-z0-9@3'7'8'9$]+` من `aranorm.utils.patterns`) — وكل ما عدا ذلك يُترك وشأنه.

## تفعيل تحويل العربيزي

معالجة العربيزي **مطفأة افتراضيًا**. الأعلام ذات الصلة:

| العلم | موقعه | الافتراضي | الأثر |
|---|---|:---:|---|
| `handle_arabizi` | `PipelineConfig` | `False` | يضيف `ArabiziProcessor` بوصفه **أول** مُعالِج إملائي |
| `remove_arabizi` | `StopWordsConfig` | `False` | يدمج `stopwords/arabizi.txt` (22 رمزًا) في مجموعة كلمات الوقف |
| `preset="social_media"` | `PipelineConfig` | — | يفعّل تنظيف عناوين URL/البريد الإلكتروني/الإشارات/الإيموجي، وتطبيع تكرار المحارف، وإعداد كلمات وقف بـ `remove_filler=True` و`remove_internet=True` و`remove_arabizi=True` — لكن **ليس** `handle_arabizi` |

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
from aranorm.core.stop_words_config import StopWordsConfig

# Transliteration only
pipe = ArabicNormalizationPipeline(PipelineConfig(handle_arabizi=True))

# Transliteration + stop-word removal that also knows Arabizi tokens
sw = StopWordsConfig(mode="remove", scope="universal", remove_arabizi=True)
pipe = ArabicNormalizationPipeline(PipelineConfig(handle_arabizi=True, stop_words_config=sw))
```

> **تحذير:** يُصدر `PipelineConfig.validate()` (الذي يستدعيه مُنشئ خط المعالجة) تحذيرَ `UserWarning` إذا ضبطت `remove_non_arabic=True` و`handle_arabizi=True` معًا — فالمنظّف سينزع العربيزي ذا الحروف اللاتينية *قبل* أن يراه المحوِّل. اضبط `remove_non_arabic=False` عند التحويل الصوتي.

تكتمل دورة الإعدادات عبر JSON (`PipelineConfig.from_json(cfg.to_json())` يستعيد `handle_arabizi=True`)، وهو أمر مفيد لمشاركة إعداد — انظر [الإعدادات](configuration.md).

### أين يقبع العربيزي في خط المعالجة

```
ContentCleaner                     → OrthographicNormalizer → DialectID → DialectNorm → StopWordsStage
(html, urls, emails, mentions,       1. normalize_arabizi ←    (label)     (optional)     LAST
 hashtags, emojis, non-Arabic,       2. normalize_unicode ...
 english, whitespace)                (15 orthographic steps)
```

لأن `ArabiziProcessor` يعمل أولًا بين الخطوات الإملائية، يُصقَل خرجُه بعد ذلك بواسطة مُعالجات يونيكود والوصلات والألف والهمزة والحركات والأرقام وعلامات الترقيم والمسافات والفراغات. **مرحلة كلمات الوقف تعمل أخيرة** — وهو ما يقود إلى تحذير الترتيب أدناه.

## واجهة `ArabiziProcessor` البرمجية

| العضو | النوع | الوصف |
|---|---|---|
| `name` | صفة صنف | `"normalize_arabizi"` (تُسجَّل في `applied_steps`) |
| `_mapping` | صفة صنف | جدول الأرقام/الرموز (معروض أعلاه) |
| `_letter_mapping` | صفة صنف | جدول الحروف (معروض أعلاه) |
| `transform(text)` | تابع | يحوّل صوتيًا كل رمز عربيزي؛ ويعيد السلسلة كاملة |
| `process(text, context=None)` | موروث | `TextProcessor.process` — يتحقق من المدخل، ويحوّل، ويسجّل الخطوة |

```python
from aranorm.processors import ArabiziProcessor

proc = ArabiziProcessor()
proc.transform("7abibi kifak")          # 'حابيبي كيفاك'
proc.transform("2na mabsot 3ndi 7aga")  # 'ءنا مابسوت عندي حاgا'
proc.transform("eh")                    # 'ه'  (special-cased token)
proc.transform("MARHABA")               # 'مارهابا' (lowercased first)
```

الصنف مجرد صنف فرعي عادي من `TextProcessor` (`aranorm.processors._base`)، فيمكنك إسقاطه في أي سلسلة مُعالِجات مخصصة — انظر [المعالجات](processors.md).

## كشف النص العربيزي

يصنّف `LanguageDetector` (في `aranorm.utils.language_detector`) سلسلةً ويعيد `DetectionResult` يحمل `label` و`arabic_ratio` و`latin_ratio` و`arabizi_score` و`confidence` و`char_count`. الرموز هي `arabic` و`arabizi` و`latin` و`mixed` و`numeric` أو `unknown`.

تتطلب درجة العربيزي 30 % على الأقل من الحروف اللاتينية **و** رموزًا تحوي الأرقام المميزة (`2`–`8`):

```
arabizi_score = 0.6 × latin_ratio + 0.4 × min(digit_token_ratio, 1.0)
```

```python
from aranorm.utils.language_detector import LanguageDetector

detector = LanguageDetector()
r = detector.detect_detailed("2na 3ndi 7aga")
r.label          # 'arabizi'
r.arabizi_score  # 0.8364

detector.detect_detailed("شلونك حبيبي 7abibi").label   # 'arabizi' (mixed scripts)
detector.detect_detailed("مرحبا بالعالم").label          # 'arabic'  (score 0.0)
```

استخدم `detector.is_arabic(text)` لقيمة منطقية سريعة — ولاحظ أنه يفحص *حروف الكتابة* العربية، فالعربيزي الخالص يعيد `False` (افحص `label == "arabizi"` أو الدرجة بدلًا من ذلك)؛ أما `detector.filter_arabic(list_of_texts)` فيبقي العناصر الغالبة حروفُها عربية، مُسقطًا السلاسل العربيزية الخالصة.

## اختصارات الدردشة

يحمل `data/chat_abbreviations.json` **38 زوج اختصار → توسيع** (صيغ دينية عربية، وصيغ مجاملة، وإنجليزية عامية الإنترنت). تُوسَّع بواسطة `WhatsAppNormalizer` و`ChatNormalizer` — **وليس** بواسطة `ArabiziProcessor`، و**ليست** بواسطة خط المعالجة القياسي. الاستبدال على الكلمة الكاملة فقط (تعبير نمطي لحدود الكلمة)، وتُطبَّق الأزواج بالأطول أولًا حتى لا يُداس `tmrw` من طرف `tmr`.

المدخلات الحقيقية:

| الاختصار | التوسيع | | الاختصار | التوسيع | | الاختصار | التوسيع |
|---|---|---|---|---|---|---|---|
| `انشاءالله` | إن شاء الله | | `ok` | حسناً | | `nvm` | لا بأس |
| `انشالله` | إن شاء الله | | `okay` | حسناً | | `idk` | لا أعرف |
| `إنشالله` | إن شاء الله | | `lol` | هه | | `tbh` | بصراحة |
| `ان شاء الله` | إن شاء الله | | `haha` | هه | | `rn` | الآن |
| `ماشاءالله` | ما شاء الله | | `hahaha` | هه | | `tmr` | غداً |
| `ماشاء الله` | ما شاء الله | | `omg` | واو | | `tmrw` | غداً |
| `جزاك الله خير` | جزاك الله خيراً | | `btw` | بالمناسبة | | `gm` | صباح الخير |
| `جزاك الله خيرا` | جزاك الله خيراً | | `asap` | في أقرب وقت | | `gn` | مساء الخير |
| `جزاكم الله خيرا` | جزاكم الله خيراً | | `fyi` | للعلم | | `smh` | أهز رأسي |
| `اللة` | الله | | `plz` | من فضلك | | `dm` | رسالة خاصة |
| `يسلموا` | شكراً | | `pls` | من فضلك | | `pm` | رسالة خاصة |
| `تسلمو` | شكراً | | `thx` | شكراً | | | |
| `تسلمي` | شكراً لك | | `ty` | شكراً | | | |
| `يعطيك العافية` | بارك الله فيك | | | | | | |

فضلاً عن الاختصارات، يطوي `ChatNormalizer` الضحك العربي `هههه…` إلى `هه`، ويزيل الضحك الإنجليزي (`hahaha` و`lol` و`lool`)، ويصحح `اللة` → `الله`، ويطوي `....` إلى `...`؛ ويزيل `WhatsAppNormalizer` علامات الوسائط (`[صوت]` و`[صورة]` و`[فيديو]` و`[ملصق]` مع نظائرها الإنجليزية) وينزع تنسيق `*bold*` و`_italic_` و`~strikethrough~`. كلاهما يقبل أعلام مُنشئ (`expand_abbreviations` و`normalize_laughter` و`fix_common_errors` و`remove_media_markers` و`remove_formatting`) لتعطيل كل سلوك. أما `TwitterNormalizer` ف**لا** يوسّع الاختصارات — بل يعالج سوابق RT، و`via @user`، وعلامات الخيوط، وتوسيع الوسوم، وإزالة الإشارات.

## كلمات وقف العربيزي

يحتوي `data/stopwords/arabizi.txt` على **22 رمزًا** — الأرقام المجردة `2 3 5 6 7 8 9` إضافة إلى كلمات وظيفية مكتوبة بالعربيزي: `2na 2ny 3la 3nd 3ndy 9a7 fkr kda kida l7n m3 m3ak t3ala wla zay`.

طريقتان لاستهلاكها:

**1. `ArabiziStopProcessor` — مستقل، يعمل على النص اللاتيني الخام.** يقسم على الفراغات، وينزع علامات الترقيم المحيطة (`.,،؟!؛:`)، ويحوّل إلى حالة صغرى، ويُسقط أي رمز يقع في مجموعة الوقف **أو يتكون من أرقام فقط** (`^\d+$` — فالرمز `100` يُسقط بوصفه رمزًا رقميًا مستقلًا):

```python
from aranorm.processors import ArabiziStopProcessor

proc = ArabiziStopProcessor()          # name = "arabizi_stop_processor"
proc.process("2na 3ndy 7aga")          # '7aga'
proc.process("2na 3ndy 7aga kida t3ala wla 9a7")  # '7aga'
proc.process("2na ra7 3nd 8albi 100")  # 'ra7 8albi' — 100 is digit-only
```

يقبل المُنشئ سجلًا مشتركًا اختياريًا من النوع `StopWordsRegistry`؛ وافتراضيًا ينشئ سجله الخاص ويحمّل نطاق `arabizi` عبر `registry.get_words("arabizi")`.

**2. `StopWordsConfig(remove_arabizi=True)` — مسار خط المعالجة.** يدمج `StopWordsProcessor` قائمة العربيزي في مجموعته النشطة:

```python
from aranorm.core.stop_words_config import StopWordsConfig
from aranorm.processors import StopWordsProcessor

sw = StopWordsProcessor(StopWordsConfig(mode="remove", scope="universal", remove_arabizi=True))
sw.process("2na 3ndy 7aga kida t3ala")  # '7aga'
```

يكشف السجل أيضًا عن `is_stop(word, is_arabizi=True)` و`get_words("arabizi")` للاستعلامات المباشرة — انظر [كلمات الوقف](stopwords.md).

## تحذير الترتيب: كلمات الوقف تعمل *بعد* التحويل

في خط المعالجة، يحوّل `handle_arabizi` الرموز **قبل** تشغيل مرحلة كلمات الوقف. لذا يصل `2na` إلى مرحلة كلمات الوقف محوَّلًا بالفعل إلى `ءنا` — وهو رمز ليس في قائمة العربيزي (ولا في القائمة الشاملة أيضًا، التي تخزن أنا). لذلك **لن يمسك `remove_arabizi=True` أبدًا برموز على نمط `2na` حين يكون `handle_arabizi=True`**:

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
from aranorm.core.stop_words_config import StopWordsConfig

sw = StopWordsConfig(mode="remove", scope="universal", remove_arabizi=True)

# Conversion happens first: 2na → ءنا, which is NOT a known stop word
pipe = ArabicNormalizationPipeline(PipelineConfig(handle_arabizi=True, stop_words_config=sw))
r = pipe.process("2na 3ndy 7aga")
r.normalized_text     # 'ءنا عندي حاgا'   (stop-words stage runs on this)
r.stop_words_removed  # 'ءنا حاgا'        (عندي was removed — it is in the universal list)
r.stop_words_found    # {'عندي'}          (ءنا survived!)

# Without conversion, the Arabizi stop list catches the raw tokens
pipe = ArabicNormalizationPipeline(PipelineConfig(stop_words_config=sw))
r = pipe.process("2na 3ndy 7aga")
r.stop_words_removed  # '7aga'  — 2na and 3ndy were removed
```

**توصيات:**

- إذا كان هدفك *خرجًا عربيًا أنظف*: أبقِ `handle_arabizi=True` وتقبّل بقاء الضمائر المحوَّلة (أو أضفها إلى `custom_stop_words` / القائمة الشاملة — فهي الآن رموز بحروف عربية).
- إذا كان هدفك *ترشيح الضجيج من نص لاتيني خام*: استخدم `remove_arabizi=True` **من دون** `handle_arabizi`، أو شغّل `ArabiziStopProcessor` مستقلًا.
- لفعل الاثنين بترتيب معقول، شغّل مسارين: إزالة كلمات الوقف أولًا (لاتيني خام)، ثم التحويل — انظر [كتاب الطبخ](cookbook.md) لوصفة المسارين.

## جولات سيناريوهات عملية

### 1. عربيزي خالص

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig

pipe = ArabicNormalizationPipeline(PipelineConfig(handle_arabizi=True))
r = pipe.process("7abibi kifak 2na mabsot 3ndi 7aga")
r.normalized_text  # 'حابيبي كيفاك ءنا مابسوت عندي حاgا'
r.applied_steps    # ['remove_html_tags', 'remove_urls', ..., 'normalize_arabizi', 'normalize_unicode', ...]
```

لاحظ أن `normalize_arabizi` يظهر مباشرة بعد خطوات التنظيف — فهو أول مُعالِج إملائي، فيصقل خرجه كلُّ خطوة لاحقة (الألف، الهمزة، الأرقام، المسافات، ...).

### 2. مزيج عربيزي وحروف عربية

```python
r = ArabicNormalizationPipeline(PipelineConfig(handle_arabizi=True)).process("صباح الخير 7abibi kifak")
r.normalized_text  # 'صباح الخير حابيبي كيفاك'
```

رموز الحروف العربية لا يمسها خط العربيزي (نمط الرمز لا يطابق إلا الرموز اللاتينية/الرقمية)؛ المتتالية اللاتينية `7abibi kifak` وحدها هي التي تُحوَّل.

### 3. نص وسائل تواصل فيه إشارات ووسوم وروابط

ينزع `TwitterNormalizer` سوابق RT، والإشارات، وعلامات الخيوط، ويوسّع `#وسوم` إلى كلمات مجردة (تُترك الروابط لمنظّف خط المعالجة، حيث يزيلها `clean_urls=True` افتراضيًا):

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
from aranorm.processors import TwitterNormalizer

tweet = "RT @user: 3ndi 7aga jdeeda #maghribi https://t.co/xyz (1/2)"
clean = TwitterNormalizer().transform(tweet)
# '3ndi 7aga jdeeda maghribi https://t.co/xyz'

pipe = ArabicNormalizationPipeline(PipelineConfig(handle_arabizi=True))
pipe.process(clean).normalized_text  # 'عندي حاgا جدييدا ماغريبي'  (URL removed by cleaner)
```

### 4. الرموز غير المعروفة تمر كما هي

كل ما يعجز الجدولان عن حله يُترك كما هو بدلًا من تخمينه — أأمن من إنتاج عربية خاطئة:

```python
from aranorm.processors import ArabiziProcessor

proc = ArabiziProcessor()
proc.transform("shukran ghali")   # 'شuكران غالي'  — sh/gh digraphs resolved, u survives
proc.transform("omg 8albi")       # 'oمg قالبي'    — 8 → ق, o/g survive
proc.transform("2023")            # 'ء0ءع'         — 2→ء, 3→ع; 0 and 1 have no mapping
```

> **تلميح:** إذا كانت مدونتك النصية مليئة بالأرقام الخالصة (أسعار، سنوات)، أبقِ `handle_arabizi` مطفأً واعتمد على `StopWordsConfig(remove_numbers=True)` أو شغّل `ArabiziStopProcessor` التي تُسقط بقاعدة الأرقام-فقط الأرقامَ المستقلة بنظافة.

### 5. توسيع اختصارات الدردشة بوصفه مسارًا تمهيديًا

منظّمات المنصات مُعالِجات مستقلة — فهي لا تُوصَّل تلقائيًا بخط المعالجة. صِلها يدويًا:

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig
from aranorm.processors import ChatNormalizer

pre = ChatNormalizer().transform("plz 3ndi 7aga tmrw")
# 'من فضلك 3ndi 7aga غداً'   — plz and tmrw expanded, Arabizi left alone

pipe = ArabicNormalizationPipeline(PipelineConfig(handle_arabizi=True))
pipe.process(pre).normalized_text  # 'من فضلك عندي حاgا غدا'
```

### 6. توسيع جداول التحويل (صنف فرعي)

الجداول صفات أصناف عادية، فالطريقة المدعومة لإضافة الحروف الناقصة هي صنف فرعي — يُبقي `transform` الموروث على معالجة الحروف المزدوجة و`eh`:

```python
from aranorm.processors import ArabiziProcessor

class ExtendedArabiziProcessor(ArabiziProcessor):
    _mapping = {**ArabiziProcessor._mapping}
    _letter_mapping = {
        **ArabiziProcessor._letter_mapping,
        "g": "ج", "o": "و", "u": "و", "z": "ز",
        "c": "ك", "p": "ب", "q": "ق", "v": "ف",
    }

proc = ExtendedArabiziProcessor()
proc.transform("7aga shukran ghali")   # 'حاجا شوكران غالي'
proc.transform("7abibi gamed")         # 'حابيبي جاميد'
```

انظر [التوسيع والتخصيص](#التوسيع-والتخصيص) أدناه لنمط السجل، و[المعالجات](processors.md) لعقد المُعالِج.

## الاستخدام عبر واجهة سطر الأوامر (CLI)

يُبلغ الأمر الفرعي `detect` عن درجة العربيزي (استدلال `arabizi_score` من `LanguageDetector`):

```console
$ aranorm detect "2na 3ndi 7aga"
Label     : arabizi
Arabic    : 0%
Latin     : 73%
Arabizi   : 0.84
```

ينظّف `normalize --preset social_media` ضجيج المنصات ويزيل كلمات وقف العربيزي/الإنترنت/الحشو (لكنه لا يحوّل صوتيًا — لا يوجد علم `--handle-arabizi`؛ فعّل التحويل عبر واجهة بايثون البرمجية أو ملف إعدادات مع `PipelineConfig.from_file`):

```console
$ aranorm normalize --preset social_media "@user 3ndi 7aga jdeeda #maghribi https://t.co/xyz lol"
3ndi 7aga jdeeda #maghribi lol
```

أوامر أخرى مفيدة:

```console
$ aranorm stopwords "2na 3ndy 7aga" --mode remove   # universal scope: 0/3 found (see caveat above)
$ aranorm info                                      # registry stats, includes:  arabizi : 22
```

> **تلميح:** استخدم `python -m aranorm.cli` إن لم يكن النص التنفيذي `aranorm` على `PATH`. سطح الأوامر الكامل موثق في [واجهة سطر الأوامر](cli.md).

## التوسيع والتخصيص

لا يوجد خطاف إضافات (plugin hook) يبدّل جداول العربيزي عالميًا؛ اليوم توسّع بالتفرّع الصنف و(اختياريًا) التسجيل:

```python
from aranorm.core.registry import ProcessorRegistry
from aranorm.processors import ArabiziProcessor

class GulfArabiziProcessor(ArabiziProcessor):
    _mapping = {**ArabiziProcessor._mapping, "9": "ث"}          # override a digit
    _letter_mapping = {**ArabiziProcessor._letter_mapping, "g": "ج", "o": "و", "u": "و"}

registry = ProcessorRegistry()
registry.register("gulf_arabizi", GulfArabiziProcessor)
registry.contains("gulf_arabizi")  # True
registry.get("gulf_arabizi")       # <class 'GulfArabiziProcessor'>
```

يدعم `ProcessorRegistry` أيضًا `unregister(name)` و`names()` و`snapshot()` و`discover()` للإضافات بنقاط الدخول تحت مجموعة `aranorm.processors` (حزم قابلة للتثبيت تكشف أصنافًا فرعية من `Processor`). لاستخدام مُعالِج مخصص داخل خط المعالجة القياسي، ركّب المراحل بنفسك — انظر وصفات خطوط المعالجة المخصصة في [المعالجات](processors.md) و[كتاب الطبخ](cookbook.md).

## استكشاف الأخطاء وإصلاحها

| العرَض | السبب | الحل |
|---|---|---|
| يخرج `7aga` كـ `حاgا` | لا قاعدة تحويل للحرف `g` في جدول الحروف المضمّن؛ والجداول الأكمل في `arabizi_mappings.json` بيانات ميتة | تفرّع عن `ArabiziProcessor` ووسّع `_letter_mapping` (الوصفة أعلاه) |
| `shukran` → `شuكران` | الحرف `u` (مثل `c` و`o` و`p` و`q` و`v` و`x` و`z`) ليس في جدول الحروف المضمّن | نمط التفرّع نفسه |
| ينجو `2na` من إزالة كلمات الوقف رغم `remove_arabizi=True` | الترتيب: يحوّل `handle_arabizi` الرمز `2na` → `ءنا` قبل مرحلة كلمات الوقف؛ و`ءنا` ليست في أي قائمة | شغّل إزالة كلمات الوقف أولًا (أو `ArabiziStopProcessor` مستقلًا)، ثم حوّل؛ أو أضف `ءنا` إلى `custom_stop_words` |
| تظهر الأحرف الكبيرة في الخرج | الرموز تُحوَّل إلى حالة صغرى *قبل* التحويل، فالأحرف الكبيرة تتحول جيدًا — لكن الكبيرة غير المخطوطة (`O` و`G`) تمر بوضوح | نمط التفرّع نفسه؛ أو حوّل إلى حالة صغرى في خط سابق |
| رقم مثل `2023` يصبح `ء0ءع` | `2` و`3` حرفان عربيزيان؛ و`0`/`1` بلا قاعدة تحويل | عطّل `handle_arabizi` للمدونات الرقمية، أو أسقط الرموز الرقمية الخالصة بـ `ArabiziStopProcessor` / `remove_numbers=True` |
| التهم `remove_non_arabic` عربيزيَّك | المنظّف ينزع الحروف اللاتينية قبل التحويل (يُطلق `UserWarning` عند بناء خط المعالجة) | اضبط `remove_non_arabic=False` حين يكون `handle_arabizi=True` |
| `plz`/`tmrw` لا يتوسعان في خط المعالجة | توسيع اختصارات الدردشة يقبع في `ChatNormalizer`/`WhatsAppNormalizer`، وهما مستقلان | شغّل أحدهما بوصفه مسارًا تمهيديًا قبل خط المعالجة |
| يجد `aranorm stopwords` 0 رمز عربيزي | نطاقات واجهة سطر الأوامر هي `universal`/`msa_only`/`dialect_aware`/`custom`؛ وقائمة العربيزي تُدمج فقط عبر `remove_arabizi=True` في بايثون | استخدم واجهة بايثون البرمجية مع `StopWordsConfig(remove_arabizi=True)` |
| الضحك العربي `هههه` يبقى طويلًا | ليس عربيزي — فهذه مهمة `normalize_laughter` الخاصة بـ `ChatNormalizer` | مسار تمهيدي بـ `ChatNormalizer()` |

## انظر أيضًا

- [البدء السريع](getting-started.md) — أول خط معالجة، والمفاهيم الأساسية
- [الإعدادات](configuration.md) — كل حقل في `PipelineConfig`
- [المعالجات](processors.md) — المعالجات الـ 48 وعقد `TextProcessor`
- [كلمات الوقف](stopwords.md) — الأوضاع، والنطاقات، وقوائم اللهجات، والسجل
- [اللهجات](dialects.md) — العربيزي لهجي في الغالب؛ كيف تتفاعل بيانات اللهجات
- [ملفات البيانات](data-files.md) — ما يحويه كل ملف بيانات مرفق (وأيها ميت)
- [واجهة سطر الأوامر](cli.md) — مرجع الأوامر الكامل
- [كتاب الطبخ](cookbook.md) — وصفات المسارين وخطوط المعالجة المخصصة
