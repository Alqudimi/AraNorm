# مرجع واجهة سطر الأوامر (CLI) لأرَنورم

> **النسخة الإنجليزية:** [CLI Reference](../cli.md)

**الإصدار 1.68.0** · حزمة أدوات لتطبيع النصوص العربية وتحليلها

تكشف واجهة سطر الأوامر (CLI) الخاصة بالأمر `aranorm` خط المعالجة (pipeline)
الكامل لأرَنورم (AraNorm) — التطبيع، ومعالجة كلمات الوقف (stop words)، وأكثر
من 40 مُحلِّلاً (analyzer) للنصوص العربية — لتستخدمها من طرفيتك وسكربتات
البناء. وكل مُحلِّل متاح في واجهة Python البرمجية يمكن الوصول إليه من واجهة
سطر الأوامر، وكل أمر يطبع إما تقريراً مقروءاً للبشر أو JSON مقروءاً آلياً.

تتوفر واجهة سطر الأوامر من نقطتي دخول متكافئتين:

```console
$ aranorm normalize "شلونك حبيبي؟"
$ python -m aranorm.cli normalize "شلونك حبيبي؟"
```

- `aranorm` — السكربت المثبَّت مع الحزمة (`pip install aranorm`).
- `python -m aranorm.cli` — البرنامج نفسه عند استدعائه كوحدة (مفيد في
  البيئات الافتراضية أو الحاويات أو عندما لا يكون السكربت على `PATH`).

تقبل كل الأوامر تقريباً العلم (flag) `--json` الذي يحوّل المخرجات من تقرير
منسَّق إلى مستند JSON (مُسلسَل (serialized) بـ `ensure_ascii=False` و
`indent=2`، فيبقى النص العربي مقروءاً). مخرجات JSON (JSON output) مستقرة
ومخصصة للتمرير إلى `jq` أو السجلات أو الأدوات اللاحقة.

> **تلميح — موضع `--json`:** ضَع `--json` دائماً **بعد** اسم الأمر الفرعي
> (sub-command) (`aranorm version --json`). أما `--json` الموضوع *قبل* اسم
> الأمر الفرعي فيُقبل من حيث الصياغة لكن القيمة الافتراضية للأمر الفرعي
> تلغيه، فيُطبع التقرير بصيغة مقروءة للبشر.

---

## جدول المحتويات

1. [الحصول على المساعدة](#getting-help)
2. [اصطلاحات الدخل والخرج](#input--output-conventions)
3. [التطبيع](#normalization)
   - [`normalize`](#normalize)
   - [`buckwalter`](#buckwalter)
4. [أوامر التحليل](#analysis-commands)
   - [إحصاءات النص وبنيته](#text-statistics--structure) — `analyze`, `readability`, `detect`, `tokenize`, `sentences`
   - [تحديد اللغة والتشابه](#language-identification--similarity) — `dialect`, `compare`, `similar`, `diff`
   - [المشاعر والعواطف](#sentiment--emotions) — `sentiment`, `emotions`
   - [استخراج المحتوى](#content-extraction) — `keywords`, `summarize`, `entities`, `topics`, `numbers`, `dates`, `extract`, `redact`
   - [التحليل اللغوي](#linguistic-analysis) — `pronouns`, `idioms`, `roots`, `complexity`
   - [البلاغة والأسلوب والخطاب](#rhetoric-style--discourse) — `rhythm`, `figurate`, `contrast`, `rquestions`, `anaphora`, `wordplay`, `quotation`, `loans`, `fillers`, `coherence`, `style`, `freqprofile`, `textprofile`
   - [الجودة والإملاء](#quality--spelling) — `quality`, `spelling`
5. [كلمات الوقف](#stop-words) — `stopwords`
6. [معالجة الدفعات](#batch-processing) — `batch`, `corpus`, `profile`
7. [إدارة خط المعالجة](#pipeline-management) — `describe`, `explain`, `plugins`, `spec export`, `spec validate`, `spec run`, `snapshot save`, `snapshot restore`
8. [جلسات المعالجة المتدفقة](#streaming-sessions) — `stream run`, `stream resume`, `stream status`
9. [خادم HTTP](#http-server) — `serve`
10. [المعلومات والإصدار](#info--version) — `info`, `version`, `capabilities`
11. [وصفات جاهزة](#recipes)
12. [الإكمال في الطرفية](#shell-completion)

---

## الحصول على المساعدة

```console
$ aranorm --help            # list every sub-command
$ aranorm normalize --help  # flags and defaults for one command
$ aranorm spec --help       # sub-command groups also have help pages
$ aranorm stream run --help # help for nested sub-commands
```

يطبع `aranorm --help` فهرس الأوامر الكامل مع وصف بسطر واحد لكل أمر. وتسرد
صفحة `--help` الخاصة بكل أمر أعلامه والقيم المقبولة فيه والقيم الافتراضية.
وتشغيل `aranorm` بلا وسائط (أو بأمر غير معروف) يُعد خطأ استخدام (usage
error): يطبع محلل سطر الأوامر المشكلة إلى stderr ويخرج برمز الخروج (exit
code) `2`.

---

## اصطلاحات الدخل والخرج

تتبع معظم الأوامر نموذج الدخل الثلاثي نفسه. وعند تقديم أكثر من مصدر دخل
واحد، يفوز أول مصدر متاح بحسب هذا الترتيب:

| الأولوية | طريقة الدخل | مثال | ملاحظات |
|:--------:|--------------|---------|-------|
| 1 | وسيطة `text` الموضعية (positional) | `aranorm normalize "السلام عليكم"` | ضَع النص دائماً بين علامتي اقتباس في الطرفية. اختيارية (`text?`) في معظم الأوامر؛ و**إلزامية** في بعضها (انظر أدناه). |
| 2 | `--file` / `-f FILE` | `aranorm sentiment -f reviews.txt` | ملف UTF-8. يُقرأ سطراً بسطر أو كمحتوى كامل حسب الأمر (انظر أدناه). |
| 3 | الدخل القياسي (stdin) (بديل احتياطي) | `cat notes.txt \| aranorm quality` | يُستخدم فقط عندما لا تُقدَّم `text` ولا `--file`، وفقط في الأوامر التي تكون فيها وسيطة `text` اختيارية. |

### أوضاع الملفات: الوضع السطري مقابل المحتوى الكامل

| الوضع | السلوك | الأوامر |
|------|----------|----------|
| **الوضع السطري (line-oriented)** | كل سطر غير فارغ يمثل دخلاً مستقلاً واحداً؛ وتُعرض النتائج لكل سطر على حدة. | `normalize`، `keywords`، `sentiment`، `pronouns` (كلمة *واحدة* في كل سطر)، `similar` (نص واحد في كل سطر)، إضافة إلى `batch` و`corpus` و`profile` (الملف إلزامي) |
| **وضع المحتوى الكامل (full content)** | يُقرأ الملف بأكمله نصاً واحداً ويُحلَّل كمستند واحد. | `spelling`، `quality`، `entities`، `topics`، `idioms`، `freqprofile`، `coherence`، `style`، `emotions`، `readability`، `textprofile`، `rhythm`، `figurate`، `numbers`، `dates`، `quotation`، `loans`، `roots`، `contrast`، `fillers`، `complexity`، `rquestions`، `anaphora`، `wordplay`، `tokenize`، `summarize` |

### أوامر بقواعد دخل خاصة

- **نص موضعي إلزامي — لا دعم لـ `--file`/stdin:** `stopwords`، `analyze`،
  `dialect`، `compare` (وسيطتان موضعيتان)، `detect`.
  (كان `readability` قبل 1.34.0 يقبل النص الموضعي فقط؛ وهو الآن يتبع نمط
  `emotions` — نص ← `--file` ← stdin.)
- **قواعد دخل متعدد خاصة:** يأخذ `similar` وسيطين موضعيين أو أكثر، أو راية
  `--file` قابلة للتكرار (نص واحد في كل سطر من كل ملف)، أو أسطر stdin؛
  ويأخذ `diff` نصين موضعيين، أو زوج `--files SOURCE TARGET` (المحتوى الكامل
  لكل ملف)، أو سطرين من stdin.
- **`--file` إلزامي:** `batch`، `corpus`، `profile`.
- **لا دخل نصي إطلاقاً:** `info`، `version`، `describe`، `plugins`،
  `spec export`، `spec validate`، `spec run` (يقبل وسيطة موضعية هي *ملف* المواصفات)،
  `snapshot save`، `snapshot restore`، `stream *`، `serve`.

### سلوك المخرجات

- **الوضع البشري (الافتراضي).** تقارير منسَّقة وموسومة مصممة للطرفيات. وفي
  الأوامر السطرية، كتلة نتائج واحدة لكل سطر دخل.
- **وضع JSON (`--json`).** البيانات نفسها مُسلسَلة (serialized) بصيغة JSON
  مع `ensure_ascii=False` (لا تُهرَّب المحارف العربية) و `indent=2`.
  وتُستخدم مصفوفات النتائج للأوامر السطرية؛ وكائنات مفردة لأوامر
  المستندات. وتستخدم بضعة أوامر (`version` واستجابات الخادم) تسلسلاً
  مضغوطاً أو مرتباً — ويُذكر ذلك حيثما يكون ذا صلة.
- **كتابة الملفات.** يقبل الأمران `normalize` و `batch` الخيار `-o/--output`
  لكتابة النتائج إلى ملف بدلاً من الخرج القياسي (stdout). وتُكتب صادرات CSV
  بعلامة BOM للترميز UTF-8 (`utf-8-sig`) ليفتح Excel العربية بشكل صحيح؛
  أما صادرات JSON/JSONL فبترميز UTF-8 عادي.
- **الأخطاء تذهب إلى stderr.** كل فشل يطبع سطر `Error: …` (أو `Warning: …`
  للعناصر المتخطاة) على stderr؛ ويبقى stdout نظيفاً للتمرير.

### رموز الخروج

| الرمز | المعنى |
|:----:|---------|
| `0` | نجاح. |
| `1` | خطأ أثناء التشغيل — ملف دخل مفقود أو غير قابل للقراءة، أو دخل فارغ، أو ملف مواصفات (spec)/لقطة (snapshot) غير صالح، أو فشل في إقلاع الخادم (server)، أو أي استثناء غير متوقع. |
| `2` | خطأ استخدام — أمر غير معروف، أو وسيطة إلزامية مفقودة، أو قيمة علم غير صالحة. ويُعاد أيضاً من `normalize`/`batch` عندما تفشل بعض العناصر **بعد** أن تستنفد `--retry` جميع المحاولات. |
| `130` | مقاطعة بـ `Ctrl+C` (SIGINT). |

---

## التطبيع

### `normalize`

يطبِّع نصاً واحداً، أو ملفاً من النصوص سطراً بسطر. هذه هي الواجهة الأمامية
للصنف `ArabicNormalizationPipeline` في واجهة سطر الأوامر.

**الصيغة العامة**

```text
aranorm normalize [text?] [-f FILE] [-o OUTPUT] [--preset PRESET]
                  [--dialect-target TARGET] [--keep-diacritics] [--keep-urls]
                  [--clean-emojis] [--stop-words] [--sw-scope SCOPE]
                  [--workers N] [--retry] [--max-retries N] [--batch-size N]
                  [--emit-steps-trace] [--json]
```

**الخيارات**

| العلم | الافتراضي | الوصف |
|------|---------|-------------|
| `text` (موضعية، اختيارية) | — | نص واحد لتطبيعه. |
| `-f, --file FILE` | — | ملف الدخل، **نص واحد في كل سطر** (تُتخطى الأسطر الفارغة). |
| `-o, --output FILE` | stdout | كتابة النتائج إلى هذا الملف بدلاً من stdout. |
| `--preset {light,standard,deep,social_media}` | `standard` | الإعداد المسبق (preset) للتطبيع (انظر الجدول أدناه). |
| `--dialect-target {none,coda,msa}` | `none` | مرحلة اختيارية لإعادة كتابة اللهجة: `coda` يحوّل الكتابة اللهجية نحو اصطلاحات CODA، و`msa` نحو الفصحى المعاصرة. |
| `--keep-diacritics` | off | الإبقاء على علامات التشكيل العربية (الحركات) بدلاً من إزالتها. |
| `--keep-urls` | off | الإبقاء على الروابط في المخرجات (الافتراضي هو تنظيفها). |
| `--clean-emojis` | off | إزالة محارف الإيموجي. |
| `--stop-words` | off | إزالة كلمات الوقف أثناء التطبيع. |
| `--sw-scope {universal,msa_only,dialect_aware}` | `universal` | تحدد أيّ قوائم كلمات الوقف يستخدمها الخيار `--stop-words`. |
| `--workers N` | `1` | عدد العمال المتوازيين للتشغيلات متعددة النصوص. |
| `--retry` | off | إعادة محاولة العناصر الفاشلة بعدد محدود من المحاولات (يضيف تقرير `retry` إلى مخرجات JSON). |
| `--max-retries N` | `3` | الحد الأقصى لإعادة المحاولات لكل عنصر عند استخدام `--retry`. |
| `--batch-size N` | `32` | حجم دفعة (batch) إعادة المحاولة (العناصر قيد المعالجة في كل محاولة). |
| `--emit-steps-trace` | off | تضمين `steps_trace` الخاصة بكل مُعالِج (processor) في مخرجات JSON (خيار اختياري). |
| `--json` | off | مخرجات JSON بدلاً من أسطر عادية. |

**الإعدادات المسبقة**

| الإعداد المسبق | حالة الاستخدام |
|--------|----------|
| `light` | تطبيع إملائي (orthographic) فقط — لا يُحذف شيء. |
| `standard` | التوازن الافتراضي: ينظّف الروابط/البريد الإلكتروني/HTML ويطبّق التطبيع الكامل. |
| `deep` | تنظيف أقصى مع طيّ التكرار التعبيري (مثل `ياااا` → `يا`). |
| `social_media` | منصات التواصل: يحذف الإشارات (mentions)/الإيموجي ويطبّق إزالة كلمات الوقف تلقائياً. |

يمكن ضبط كل إعداد مسبق بدقة عبر الأعلام المنطقية الفردية أعلاه (مثلاً
`--preset standard --clean-emojis`).

**الدخل.** النص الموضعي → `--file` (سطري) → stdin (نص واحد في كل سطر).

**المخرجات.** يطبع الوضع البشري نصاً مطبَّعاً واحداً لكل سطر دخل. ويطبع وضع
JSON مصفوفة من الكائنات تتضمن `original` و`normalized` و`dialect` و
`dialect_confidence`، إضافة إلى `stop_words_removed` (عند استخدام
`--stop-words`) و`steps_trace` (عند استخدام `--emit-steps-trace`). ومع
`--retry` يصبح الحِمل (payload) `{"results": [...], "retry": {...},
"schema_version": "1.0"}`.

**أمثلة**

تطبيع نص واحد (لاحظ إزالة التطويل وطيّ علامات الترقيم):

```console
$ aranorm normalize "شلونـك حبيبي؟؟ 😂👍 يلا نروح"
شلونك حبيبي?? 😂👍 يلا نروح
```

تطبيع تدفق من stdin مع إزالة الإيموجي والكتابة إلى ملف:

```console
$ cat tweets.txt | aranorm normalize --clean-emojis -o clean.txt
```

تطبيع ملف سطراً بسطر بالإعداد المسبق الخاص بمنصات التواصل مع إزالة كلمات
الوقف الواعية باللهجة:

```console
$ aranorm normalize -f tweets.txt -o normalized.txt \
    --preset social_media --stop-words --sw-scope dialect_aware
```

مخرجات مقروءة آلياً مع وسم اللهجة:

```console
$ aranorm normalize --json "السلام عليكم ورحمة الله"
[
  {
    "original": "السلام عليكم ورحمة الله",
    "normalized": "السلام عليكم ورحمة الله",
    "dialect": "MSA",
    "dialect_confidence": 0.4
  }
]
```

### `buckwalter`

تحويل النص العربي إلى مخطط Buckwalter القياسي ASCII — والعكس (منذ 1.24.0).
كل محرف عربي يقابله محرف ASCII واحد بالضبط (47 تحويلاً: الحروف، الهمزات،
الألف الوصلية، الألف الخنجرية، التطويل، الحركات الثماني)؛ والمحارف التي لا
تحويل لها تمر دون تغيير. الدليل الكامل:
[transliteration.md](transliteration.md).

```text
aranorm buckwalter [TEXT] [--file/-f FILE] [--decode] [--json]
```

**الخيارات.** `--decode` يعكس الاتجاه (Buckwalter → عربي)؛ و`--json`
يطبع `{"direction", "input", "output"}`.

**رموز الخروج.** `0` نجاح · `1` ملف غير قابل للقراءة · `2` لم يُقدّم نص
إدخال.

```console
$ aranorm buckwalter "السلام عليكم ورحمة الله وبركاته"
Arabic input     : السلام عليكم ورحمة الله وبركاته
Buckwalter output: AlslAm Elykm wrHmp Allh wbrkAth
$ aranorm buckwalter "AlslAm Elykm" --decode
Buckwalter input : AlslAm Elykm
Arabic output    : السلام عليكم
$ aranorm buckwalter "كتاب" --json
{
  "direction": "encode",
  "input": "كتاب",
  "output": "ktAb"
}
```

---

## أوامر التحليل

تتشارك جميع المُحلِّلات اصطلاحات الدخل الموصوفة
[أعلاه](#input--output-conventions). يسرد كل أمر أدناه صيغته العامة وخياراته
ووضع دخله وشكل مخرجاته ومثالاً عليه. وما لم يُذكر خلاف ذلك، يطبع وضع JSON
كائناً مفرداً (أو مصفوفة للأوامر السطرية).

### إحصاءات النص وبنيته

#### `analyze`

إحصاءات النص والمقروئية (readability) لنص واحد.

```text
aranorm analyze <text> [--json]
```

**الدخل.** وسيطة `text` موضعية إلزامية — لا دعم للملف أو stdin.

**المخرجات.** يطبع الوضع البشري أعداد الكلمات/الجمل والأطوال المتوسطة وحجم
المفردات ونسبة النوع إلى الرمز (type-token ratio) ونسبة العربية ووسم
المقروئية ودرجتها وأهم الكلمات. ويعيد وضع JSON الحقول `word_count` و
`arabic_word_count` و`sentence_count` و`avg_word_length` و
`avg_sentence_length` و`vocabulary_size` و`type_token_ratio` و`arabic_ratio`
و`diacritic_ratio` و`readability_score` و`readability_label` و`top_words`.

```console
$ aranorm analyze "أعلنت وزارة التعليم عن نتائج الامتحانات النهائية للعام الدراسي."
Word count         : 9
Arabic words       : 9
Sentences          : 1
...
Readability        : very_easy (80/100)
```

#### `readability`

درجة مقروئية مخصصة (0–100) مع العوامل المؤثرة فيها. ومنذ 1.34.0 يمرّ المعالج
عبر سطح `readability()` من النداء الواحد في الطبقة العليا — المحرك نفسه بلا
انحراف — ويتبع نمط الدخل المعتمد في `emotions`.

```text
aranorm readability [text?] [-f FILE] [--json]
```

**الدخل.** النص الموضعي ← `--file` (**المحتوى الكامل**) ← stdin.
ومسار `--file` المفقود يطبع `Error: file not found: <path>` على stderr
ويخرج بالكود `1`.

**المخرجات.** يطبع الوضع البشري الدرجة مع الوسم ومتوسط طول الجملة ومتوسط
طول الكلمة ونسبة الكلمات الطويلة وعدد علامات التعقيد. ويعيد وضع JSON هذه
الحقول بالضبط: `score` و`label` و`avg_sentence_length` و`avg_word_length`
و`long_word_ratio` و`complexity_marker_count`.

```console
$ aranorm readability "اللغة العربية من أغنى لغات العالم بالمفردات والتراكيب."
Readability   : easy (68.5/100)
Avg sent len  : 8.0 words
Avg word len  : 5.8 chars
Long word %   : 50%
Complexity    : 0 markers
```

#### `detect`

اكتشاف نظام الكتابة/اللغة. يصنّف النظام الكتابي المهيمن ويكشف العربيزي
(Arabizi).

```text
aranorm detect <text> [--json]
```

**الدخل.** وسيطة `text` موضعية إلزامية.

**المخرجات.** تكون `label` إحدى القيم `arabic` أو `arabizi` أو `latin` أو
`mixed` أو `numeric`. يطبع الوضع البشري الوسم إضافة إلى نسب العربية/اللاتينية
و`arabizi_score`. ويضيف وضع JSON الحقل `is_arabic`.

```console
$ aranorm detect "صباح الخير ya sadiqi"
Label     : mixed
Arabic    : 53%
Latin     : 47%
Arabizi   : 0.00
```

```console
$ aranorm detect --json "صباح الخير ya sadiqi"
{
  "label": "mixed",
  "arabic_ratio": 0.5294,
  "latin_ratio": 0.4706,
  "arabizi_score": 0.0,
  "is_arabic": false
}
```

#### `tokenize`

تقطيع الكلمات أو الجمل (tokenization).

```text
aranorm tokenize [text?] [-f FILE] [-s|--sentences] [--split-clitics]
                 [--keep-punctuation] [--json]
```

**الخيارات**

| العلم | الافتراضي | الوصف |
|------|---------|-------------|
| `-s, --sentences` | off | التقطيع إلى جمل بدلاً من كلمات. |
| `--split-clitics` | off | فصل اللواصق الشائعة البادئة/اللاحقة (مثل `والـ` و`ـكم`). |
| `--keep-punctuation` | off | الإبقاء على علامات الترقيم كوحدات لغوية (tokens). |

**الدخل.** النص الموضعي → `--file` (يُقرأ **كمحتوى كامل**) → stdin (محتوى
كامل).

**المخرجات.** وضع الكلمات: يصل الخرج البشري الوحدات بالفاصل ` | `؛ ويطبع
JSON مصفوفة الوحدات. وضع الجمل: يطبع الخرج البشري أسطر بالصيغة
`[index] sentence`؛ ويطبع JSON مصفوفة من `{"index": n, "text": "..."}`.

```console
$ aranorm tokenize "أهلاً بكم. كيف حالكم؟"
أهلاً | بكم. | كيف | حالكم؟

$ aranorm tokenize -s "أهلاً بكم. كيف حالكم؟"
[0] أهلاً بكم.
[1] كيف حالكم؟
```

#### `sentences`

تجزئة الجمل قابلة للعنونة بالإزاحات — الأمر الفرعي السابع والخمسون
(منذ 1.30.0)، التوأم السطري لـ`sentences()`. كل مقطع يحمل إزاحتَي
`start`/`end` في النص الأصلي و`text[start:end] == span.text` دائماً؛
و`--with-tokens` ترفق تيار `TextToken` لكل جملة (إزاحات مطلقة).

```text
aranorm sentences [text?] [-f FILE] [-t|--with-tokens] [--json]
```

**الدخل.** النص الموضعي → `--file` (**محتوى كامل**) → stdin.

**المخرجات.** الوضع البشري يطبع أسطر بالصيغة `[index] start-end: text`
(مع سطر `tokens:` لكل جملة عند `-t`). وضع JSON يعيد بنية
`SentenceResult.to_dict()` كاملة (`text` و`count` و`sentences[]` مع
`token_count` و`tokens[]`). قواعد الحدود هي قواعد أمر
`tokenize --sentences` نفسها — نمط واحد، صفر انحراف.

```console
$ aranorm sentences "التعليم أساس التقدم. والعمل بلا تنظيم يضيع! أين النتيجة؟"
[0] 0-20: التعليم أساس التقدم.
[1] 21-43: والعمل بلا تنظيم يضيع!
[2] 44-56: أين النتيجة؟

$ aranorm sentences "العلم نور. والجهل ظلام؟" --with-tokens
[0] 0-10: العلم نور.
    tokens: العلم | نور | .
[1] 11-23: والجهل ظلام؟
    tokens: والجهل | ظلام | ؟
```

انظر [دليل التقطيع من نداء واحد](tokenization.md) لسجلات الواجهة
وتصفية الأنواع والأسئلة الشائعة.

#### `chunk`

قسم الوثيقة العربية الطويلة إلى قطع جاهزة للنماذج اللغوية وخطوط RAG —
واعية بحدود الجمل، بميزانية رموز، مع تداخل انزلاقي اختياري. منذ 1.45.0
يمر هذا المعالج عبر سطح `chunk()` ذي النداء الواحد (قابل للاستيراد من
المستوى الأعلى) — صفر انحراف، وكل قطعة تحقق
`text[c.char_start:c.char_end] == c.text` (راجع
[دليل التقسيم](chunking.md)).

```text
aranorm chunk [text?] [-f FILE] [--max-tokens N] [--overlap-tokens N] [--no-sentences] [--json]
```

**المخرجات.** الوضع البشري يطبع عدد القطع والمعاملات الثلاثة المفعولة،
ثم سطراً لكل قطعة يضم فهرسها ونطاق أحارفها وعدد رموزها وعلمها
`is_last`، يليه نص القطعة.

```console
$ aranorm chunk "العلم نور والجهل ظلام. الكتب جداول الغرباء فإذا قرأتها صارت صديقاً. المعجم خزانة الأمة." --max-tokens 6
Chunks           : 4
Max tokens       : 6
Overlap tokens   : 0
Respect sentences: True
[0] chars=[0:21] tokens=4 last=False
    العلم نور والجهل ظلام
[1] chars=[23:59] tokens=6 last=False
    الكتب جداول الغرباء فإذا قرأتها صارت
[2] chars=[60:66] tokens=1 last=False
    صديقاً
[3] chars=[68:86] tokens=3 last=True
    المعجم خزانة الأمة
```

مع `--json` تكون الحشوة قائمة سجلات `TextChunk.to_dict()` بالضبط
(`text` و`index` و`char_start` و`char_end` و`token_count` و`is_last`).
و‏`--overlap-tokens N` تكرر N رمزاً من ذيل القطعة في مطلع التي تليها
(استمرارية السياق لخطوط RAG)، و`--no-sentences` تقسم بحدود الكلمات بدل
احترام الجمل. والملف المفقود يخرج برمز 1 مع
`Error: file not found: <path>` على stderr؛ والوثيقة الفارغة تطبع
`Chunks           : 0`.

### تحديد اللغة والتشابه

#### `dialect`

تحديد اللهجة (dialect) العربية لنص ما (MSA, GLF, EGY, LEV, …).

```text
aranorm dialect <text> [--supported LABELS] [--camel] [--json]
```

**الدخل.** وسيطة `text` موضعية إلزامية. الاختياري `--supported` يقيّد
التحديد إلى مجموعة مرشحين مفصولة بفواصل (مثل `EGY,GLF`؛ والرموز غير
المعروفة تخرج بشيفرة `1` مع رسالة `ConfigurationError`). الاختياري
`--camel` يستخدم نموذج CAMeL Tools المدرب بدل الاستدلال الحتمي (يتطلب
`pip install aranorm[camel]`؛ والثبّت المفقود يخرج بشيفرة `1` مع
`IntegrationUnavailableError`).

**المخرجات.** يطبع الوضع البشري وسم اللهجة ونسبة الثقة وما إذا كان النص
فصحى. ويعيد وضع JSON الحقول `dialect` و`confidence` و`is_msa` — مطابق
لـ `DialectIdentification.to_dict()` من سطح `dialect()` بنداء واحد
(منذ 1.33.0 يمضي CLI عبر ذلك السطح).

```console
$ aranorm dialect "شلونك وايد زين"
Dialect    : GLF
Confidence : 95%
Is MSA     : No
```

```console
$ aranorm dialect --json --supported "EGY,GLF" "شخبارك؟ ابغى أروح الدامسة الحين بس ما أدري وين الطريق"
{
  "dialect": "GLF",
  "confidence": 0.95,
  "is_msa": false
}
```

#### `compare`

مقارنة تشابه نصين.

```text
aranorm compare <text_a> <text_b> [--json]
```

**الدخل.** نصان موضعيان إلزاميان.

**المخرجات.** يطبع الوضع البشري النصين (مقتطعين) وحُكم المقارنة (verdict)
والتشابه الكلي وتشابه جاكار (Jaccard) وتشابه جاكار للكلمات الدلالية
(content words) وحتى عشر كلمات دلالية مشتركة. ويعيد وضع JSON كائن نتيجة
المقارنة كاملاً (`verdict` و`overall_similarity` و`jaccard_similarity` و
`content_jaccard` و`shared_content_words`، …).

```console
$ aranorm compare "أنا أحب العربية" "أنا أعشق اللغة العربية"
Text A    : أنا أحب العربية
Text B    : أنا أعشق اللغة العربية
Verdict   : somewhat_similar
Overall   : 36%
Jaccard   : 40%
Content   : 25%
Shared KW : العربية
```

**التوأم البايثوني (منذ 1.26.0).** المحرك نفسه على بعد نداء واحد:
`compare_texts(text_a, text_b)` تُعيد كائن النتيجة الكامل و
`similarity(text_a, text_b)` تُعيد الدرجة المركّبة فقط — إضافة إلى
`most_similar()` لترتيب المرشحين و`deduplicate()` لتنظيف المدوّنات.
راجع [دليل المقارنة من نداء واحد](similarity.md).

#### `similar`

مصفوفة تشابه زوجية على *مجموعة* نصوص — أزواج مرتبة بالترتيب وكشف النسخ
المطابقة تماماً عبر N دخلاً في تمريرة واحدة. مبنية على
`TextSimilarityMatrix` التي تركّب مقاييس النصين من `compare`.

```text
aranorm similar <text...> [--file TEXTS_FILE ...] [--top N] [--threshold X]
               [--score KEY] [--matrix] [--json]
```

**الدخل.** وسيطتان موضعيتان أو أكثر، أو ملف `--file`/`-f` واحد أو أكثر
(يُقرأ كل ملف نصاً واحداً في كل سطر؛ كرّر الراية للجمع بين ملفات)، أو أسطر
stdin (نص واحد في كل سطر). أقل من نصين خطأ.

**الخيارات.** `--top N` يحدّ سقف قائمة الأزواج المرتبة (الافتراضي 5).
`--threshold X` يُبقي الأزواج التي نتيجتها لا تقل عن `X` (0-1). `--score KEY`
يرتّب بمقياس آخر: `jaccard_similarity` أو `cosine_similarity` أو
`content_jaccard` أو `content_cosine`. `--matrix` يطبع الشبكة المتماثلة
الكاملة إضافةً إلى التقرير.

**المخرجات.** يطبع الوضع البشري عدد المدخلات والأزواج، وكل زوج مكرر
(النتيجة المركّبة = 1.0)، وأقرب زوج مع حكمه، والأزواج المرتبة. نطاقات
الحكم: `identical` (≥ 0.95)، `very_similar` (≥ 0.75)، `similar` (≥ 0.50)،
`somewhat_similar` (≥ 0.25)، `different`. يضيف وضع JSON مصفوفة `texts`
إلى حِمل المحلّل (`text_count` و`pair_count` و`matrix` و`closest_pairs`
بالنصين والحكم لكل زوج و`duplicate_pairs`).

```console
$ aranorm similar "العلم يبني صاحبه" "العلم يبني صاحبه" "الذهب يلمع بثمنه"
Texts            : 3
Pairs compared   : 3
Duplicate pairs  : 1
  - #0 ⬌ #1 (identical)
Closest pair     : #0 ⬌ #1 — 100% (identical)
Ranked pairs (top 5, threshold 0):
  1. #0 ⬌ #1 : 1.0000 (identical)
  2. #0 ⬌ #2 : 0.0000 (different)
  3. #1 ⬌ #2 : 0.0000 (different)
```

النصوص المتداخلة جزئياً تأخذ نتيجة وسطية (تُستبعد كلمات الوقف قبل التسجيل،
تماماً كما في `compare`):

```console
$ aranorm similar "الاقتصاد العالمي يشهد تحولات جذرية كبيرة" \
      "الاقتصاد العالمي يشهد تحولات رقمية هائلة" "الطقس جميل في دمشق اليوم"
Texts            : 3
Pairs compared   : 3
Duplicate pairs  : 0
Closest pair     : #0 ⬌ #1 — 53% (similar)
Ranked pairs (top 5, threshold 0):
  1. #0 ⬌ #1 : 0.5286 (similar)
  2. #0 ⬌ #2 : 0.0000 (different)
  3. #1 ⬌ #2 : 0.0000 (different)
```

#### `diff`

فرق على مستوى الرموز (tokens) بين نصين — يشرح *ماذا* تغيّر كقائمة مرتبة من
عمليات `equal` / `insert` / `delete` / `replace`.

```text
aranorm diff <source> <target> [--files SOURCE_FILE TARGET_FILE] [--json]
```

**الدخل.** نصان موضعيان، أو `--files SOURCE_FILE TARGET_FILE` (المحتوى
الكامل لكل ملف)، أو stdin (السطر الأول = المصدر، الأسطر الباقية = الهدف).

**المخرجات.** يطبع الوضع البشري الهوية، ونسبة التشابه، وعدد رموز
المصدر/الهدف، وعدّادات الإدراج/الحذف/الاستبدال/الثبات، وكل تعديل غير
متساوٍ. يعيد وضع JSON التقرير الكامل: عمليات `diff` بقوائم الرموز
`before`/`after`، و`similarity_ratio`، والعدّادات الأربعة، ومتتاليتي الرموز.

```console
$ aranorm diff "أنا سعيد جداً بالنجاح" "أنا فرحان بالنجاح"
Identical        : no
Similarity ratio : 0.5714
Tokens (src/tgt) : 4 / 3
Inserted         : 0
Deleted          : 0
Replaced         : 2
Unchanged        : 2
Edits            :
  - replace: [سعيد جداً] → [فرحان]
```

**حالة استخدام.** قارن نصاً بصيغته المطبّعة لتدقيق ما غيّره الإعداد بالضبط
(هنا: يزيل إعداد `deep` علامة التنوين):

```console
$ aranorm diff "أهلاً بكم!" "$(echo 'أهلاً بكم!' | aranorm normalize --preset deep)"
Identical        : no
Similarity ratio : 0.5000
Tokens (src/tgt) : 2 / 2
Inserted         : 0
Deleted          : 0
Replaced         : 1
Unchanged        : 1
Edits            :
  - replace: [أهلاً] → [اهلا]
```

### المشاعر والعواطف

#### `sentiment`

تحليل القطبية (polarity) (`positive` / `negative` / `neutral`) مع الكلمات
المطابقة. منذ 1.32.0 يمرّ المعالج عبر السطح العلوي من نداء واحد
`sentiment()` — المحرك نفسه، بلا انحراف.

```text
aranorm sentiment [text?] [-f FILE] [--json]
```

**الدخل.** النص الموضعي → `--file` (**سطري**، نص واحد في كل سطر) → stdin
(سطري).

**المخرجات.** يطبع الوضع البشري، لكل نص، معاينةً والمشاعر (sentiment)
الموسومة ودرجة ذات إشارة مع الثقة والكلمات الإيجابية/السلبية التي عُثر
عليها. ويطبع وضع JSON مصفوفة من كائنات النتائج لكل نص.

```console
$ aranorm sentiment "هذا المنتج رائع جداً وممتاز"
Text      : هذا المنتج رائع جداً وممتاز
Sentiment : ✓ Positive
Score     : +1.000  (confidence 52%)
Positive  : رائع
```

#### `emotions`

اكتشاف ثماني عواطف: الفرح، والحزن، والغضب، والخوف، والمفاجأة، والاشمئزاز،
والثقة، والأمل.

```text
aranorm emotions [text?] [-f FILE] [--json]
```

**الدخل.** النص الموضعي → `--file` (**محتوى كامل**) → stdin.

**المخرجات.** يطبع الوضع البشري العاطفة المهيمنة مع الثقة وأعداد كل عاطفة
والكلمات المطابقة لكل عاطفة. ويعيد وضع JSON كائن نتيجة العواطف كاملاً.

```console
$ aranorm emotions "أشعر بالخوف والرعب من هذا الموقف المرعب المخيف"
Dominant emotion : fear (confidence 1.0000)
Counts           : joy=0, sadness=0, anger=0, fear=4, surprise=0, disgust=0, trust=0, hope=0
Matched words    : fear: بالخوف, والرعب, المرعب, المخيف
```

وأصبحت المطابقة منذ 1.34.0 **واعية بالسوابق**: الأشكال الملصوقة بسبق مثل
`بالخوف` (ب + الخوف) و`والرعب` (و + الرعب) و`المخيف` (ال + مخيف) تطابق
جذوعها المعجمية المجردة أيضاً — قبل 1.34.0 لم يطابق إلا الشكل المجرد
`المرعب`. انظر [دليل التقييم](assessment.md) للعقد الكامل.

### استخراج المحتوى

#### `keywords`

استخراج الكلمات المفتاحية (keywords) لكل نص. منذ 1.32.0 يمرّ المعالج عبر
السطح العلوي من نداء واحد `keywords()` — المحرك نفسه، بلا انحراف.

```text
aranorm keywords [text?] [-f FILE] [--top-n N] [--json]
```

**الخيارات.** `--top-n N` — عدد الكلمات المفتاحية المُعادة (الافتراضي
`10`).

**الدخل.** النص الموضعي → `--file` (**سطري**) → stdin.

**المخرجات.** يطبع الوضع البشري معاينة النص وكلماته المفتاحية مفصولة
بفواصل لكل سطر دخل. ويطبع وضع JSON مصفوفة من الكائنات تتضمن `text_preview`
و`keywords` و`keyword_count` و`coverage_ratio`.

```console
$ aranorm keywords --top-n 3 "الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المتعاقبة"
Text    : الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المتعاقبة
Keywords: الاقتصاد, تحولات, جذرية
```

#### `summarize`

التلخيص الاستخلاصي (extractive summarization).

```text
aranorm summarize [text?] [-f FILE] [--max-sentences N] [--ratio F] [--json]
```

**الخيارات.** `--max-sentences N` — الحد الأقصى لعدد الجمل في الملخص
(الافتراضي `3`). و`--ratio F` — نسبة المستند المستهدفة للاحتفاظ ضمن
`(0, 1]`؛ تتقدم على `--max-sentences` (منذ 1.31.0).

**الدخل.** النص الموضعي → `--file` (**محتوى كامل**) → stdin.

**المخرجات.** يطبع الوضع البشري نسبة الضغط وأهم الكلمات المفتاحية ونص
الملخص. ويعيد وضع JSON الحقول `summary` و`original_sentences` و
`summary_sentences` و`compression_ratio` و`top_keywords`.

```console
$ aranorm summarize --max-sentences 2 "يعتبر التعليم أساس التقدم في المجتمعات. وبناء عليه تنهض الأمم وتتطور. كما أن التعليم يفتح آفاق المستقبل للشباب. لكن الجهل يؤدي إلى التخلف. لذلك تستثمر الدول في التعليم."
Compression : 5 → 2 sentences (39%)
Keywords    : يعتبر, أساس, التقدم, المجتمعات, وبناء

Summary:
يعتبر التعليم أساس التقدم في المجتمعات. وبناء عليه تنهض الأمم وتتطور.
```

```console
$ aranorm summarize --ratio 0.5 "العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. من جد وجد. ومن زرع حصد. النجاح يحتاج صبراً. الصبر مفتاح الفرج."
Compression : 7 → 4 sentences (57%)
Keywords    : نور, يفتح, العقل, أبواب, الفهم

Summary:
العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. من جد وجد.
```

#### `entities`

استخراج الكيانات المسماة (named entities): الأشخاص، والمواقع، والمؤسسات،
والأموال، والتواريخ، وأرقام الهواتف. ومنذ 1.36.0 يمضي الأمر عبر سطح
النداء الواحد `entities()` — المحرك نفسه في الاستيراد العلوي واللقطة
الأحادية `analyze_entities`، بصفر انحراف (راجع [understanding.md](understanding.md)).

```text
aranorm entities [text?] [-f FILE] [--json]
```

**الدخل.** النص الموضعي → `--file` (**محتوى كامل**) → stdin.

**المخرجات.** يطبع الوضع البشري الأعداد لكل نوع وكل كيان على هيئة نطاقات
محارف بالصيغة `[type] text (start:end)`. ويعيد وضع JSON كائن نتيجة
الكيانات كاملاً.

```console
$ aranorm entities "التقى الرئيس عبد الفتاح السيسي في القاهرة مع وفد سعودي."
Entities    : 2
Persons     : 1
Locations   : 1
...
Detected entities:
  [person] عبد الفتاح السيسي (13:30)
  [location] القاهرة (34:41)
```

#### `topics`

تصنيف الموضوعات عبر 13 مجالاً (domain): الأخبار، والاجتماعي، والقانوني،
والطبي، والديني، والرياضي، والتقنية، والاقتصاد، والتعليم، والتاريخ،
والبيئة، والثقافة، والمجتمع. ومنذ 1.36.0 يمضي الأمر عبر سطح النداء
الواحد `topics()` — المحرك نفسه في الاستيراد العلوي واللقطة الأحادية
`analyze_topics`، بصفر انحراف (راجع [understanding.md](understanding.md)).

```text
aranorm topics [text?] [-f FILE] [--json]
```

**الدخل.** النص الموضعي → `--file` (**محتوى كامل**) → stdin.

**المخرجات.** يطبع الوضع البشري الموضوع الأساسي ودرجته وثقته وتغطية كلمات
الموضوع والموضوعات الأعلى ترتيباً. ويعيد وضع JSON نتيجة التصنيف كاملة.

```console
$ aranorm topics "ارتفعت أسعار النفط في الأسواق العالمية بعد اجتماع أوبك"
Primary topic : economy
Score         : 1.4
...
```

#### `numbers`

استخراج التعبيرات الرقمية وتصنيفها — الأرقام الغربية والعربية الهندية،
والأعداد المكتوبة نصاً، والنسب المئوية، والعملات. منذ 1.41.0 تمر هذه المعالجة
عبر سطح النداء الواحد `numbers()` — مخرجات السطر والسطح لا يختلفان أبداً
(الدليل الكامل: [signals.md](signals.md)).

```text
aranorm numbers [text?] [-f FILE] [--json]
```

**الدخل.** النص الموضعي → `--file` (**محتوى كامل**) → stdin.

**المخرجات.** يطبع الوضع البشري الأعداد لكل فئة رقمية، وما إذا كانت أنظمة
الأرقام مختلطة، والكثافة الرقمية، والنطاقات المستخرجة مع فئتها. ويعيد وضع
JSON كائن النتيجة الرقمية كاملاً.

```console
$ aranorm numbers "حققت الشركة أرباحاً بلغت ١٢ مليون دولار بنسبة نمو 15٪"
Western     : 1   Arabic-Indic : 1
Written     : 2   Percentages  : 1
Currency    : 1   Mix systems  : True
Density     : 0.5000
  western_digits   '15'
  arabic_indic_digits '١٢'
  currency         'مليون دولار'
```


#### `dates`

استخراج التواريخ التقويمية العربية — التواريخ الهجرية والميلادية المكتوبة
بالعربية، والمجموعات الرقمية الثلاثية، مع تحويل كل تاريخ إلى صيغة ISO
للتقويم الآخر عبر التقويم الهجري الجدولي الحتمي (خوارزمية الكويت). منذ 1.41.0
تمر هذه المعالجة عبر سطح النداء الواحد `dates()` — مخرجات السطر والسطح لا
يختلفان أبداً (الدليل الكامل: [signals.md](signals.md)).

```text
aranorm dates [text?] [-f FILE] [--json]
```

**الدخل.** النص الموضعي → `--file` (**محتوى كامل**) → stdin.

**المخرجات.** يطبع الوضع البشري عدد التواريخ موزعاً على أنواعها
(`hijri` / `gregorian` / `numeric`)، والسنوات المميزة الموجودة، وكل تاريخ
مع تحويليه إلى ISO وملاحظته (مثل تحذير الجدولي ±1 يوم). ويعيد وضع JSON
كائن نتيجة التواريخ كاملاً.

```console
$ aranorm dates "بدأ العمل في 15 مارس 2024، وأعيد الاجتماع في ٢٧ رمضان ١٤٤٧هـ، والموعد النهائي 2027-01-05."
Dates       : 3   (hijri=1  gregorian=1  numeric=1)
Words       : 15
Years       : 1447, 2024, 2027
  gregorian  '15 مارس 2024' → greg 2024-03-15 / hijri 1445-09-05  (tabular conversion ±1 day)
  hijri      '٢٧ رمضان ١٤٤٧هـ' → greg 2026-03-16 / hijri 1447-09-27  (tabular conversion ±1 day)
  numeric    '2027-01-05' → greg 2027-01-05 / hijri 1448-07-26  (tabular conversion ±1 day)
```

تقبل المجموعات الرقمية الثلاثية الترتيبين معاً: المكوّن الأول المكوّن من
3–4 أرقام يقرأ سنة (`2026-12-09`)، وإلا فيفترض أن اليوم أولاً
(`05/01/2027`) ويشار إلى ذلك في الملاحظة. والمجموعات الغامضة الصغيرة كلها
(`15/3/26`) تحصل على ملاحظة «اليوم أولاً + سنة برقمين». راجع
[دليل التواريخ](dates.md) للواجهة البرمجية الكاملة للمحلل ونوافذ التحويل
وحالات الطرفية.

#### `extract`

استخراج الكيانات المهيكلة — عكس التنظيف: سحب الروابط والإيميلات وHTML
والإشارات والوسوم والإيموجي ورموز العربيزي وسلاسل الأرقام من النص العربي
كسجلات بإزاحات دقيقة. الأنماط نفسها التي تستخدمها المعالجات و
`diagnose()`، فما يُستخرج هو ما كان المحرك سيزيله (منذ 1.28.0).

```text
aranorm extract [text?] [-f FILE] [-k KINDS] [--json]
```

**الدخل.** نص موضعي → `--file` (**المحتوى الكامل**) → stdin.

**المخرجات.** يطبع الوضع البشري عدد الكيانات مجمّعاً حسب النوع، وكل
كيان بصيغة `'value' @ [start:end]` مع مقتطف السياق. ووضع JSON يعيد بنية
`ExtractResult.to_dict()` الكاملة (`text` و`count` و`kinds_found` و
`entities[]`). الأنواع: `urls` و`emails` و`html` و`mentions` و
`hashtags` و`emojis` و`arabizi` و`numbers`؛ واسم `--kinds` مجهول يرفض
برسالة `ConfigurationError` نفسها التي تعطيها الواجهة البرمجية.

```console
$ aranorm extract "راسلني على info@site.com أو زر https://site.com #تقنية"
Entities : 3
  urls:
    'https://site.com' @ [31:47]
      context: 'com أو زر https://site.com #تقنية'
  emails:
    'info@site.com' @ [11:24]
      context: 'اسلني على info@site.com أو زر htt'
  hashtags:
    '#تقنية' @ [48:54]
      context: '/site.com #تقنية'
```

```console
$ aranorm extract "السعر ٥٦ ريالاً والوزن ٧٥ كغم" -k numbers
Entities : 2
  numbers:
    '٥٦' @ [6:8]
      context: 'السعر ٥٦ ريالاً وا'
    '٧٥' @ [23:25]
      context: 'اً والوزن ٧٥ كغم'
```

الكيانات متمايزة بالبناء — الأرقام داخل `http://a.io/2026` تتبع الرابط،
و`7abibi` كيان عربيزي واحد لا رقم مع كلمة. راجع
[دليل الاستخراج من نداء واحد](extract.md) لأنواع سجلات الواجهة
البرمجية وقواعد الملكية والأسئلة الشائعة.

#### `redact`

إخفاء الخصوصية — توأم `extract`: حجب ما يكشفه المحرك بدل إعادته. كل
مقطع كيان يُستبدل بوسم مستقر صديق للذكاء الاصطناعي من `REDACT_TOKENS`
‏(`[URL]` و`[EMAIL]` و`[HTML]` و`[MENTION]` و`[HASHTAG]` و`[EMOJI]`
و`[ARABIZI]` و`[NUMBER]`)، فيبقى النص المقنّع يُقرأ كجملة وترى النماذج
اللاحقة «بريداً واحداً ورابطاً واحداً» دون القيم الخام (منذ 1.29.0).

```text
aranorm redact [text?] [-f FILE] [-k KINDS] [-r REPLACEMENT] [--json]
```

**الدخل.** نص موضعي → `--file` (**المحتوى الكامل**) → stdin.

**المخرجات.** يطبع الوضع البشري عدد الاستبدالات والنص المقنّع وكل وسم
بصيغة `kind: 'original' -> token @ [start:end]`. ووضع JSON يعيد بنية
`RedactResult.to_dict()` الكاملة (`text` و`redacted` و`count`
و`kinds_redacted` و`tokens[]`). الوسوم الافتراضية لكل نوع؛ و`-r`
يستبدل *كل* كيان بسلسلة واحدة موحّدة؛ والأنواع كأنواع `extract` واسم
`--kinds` مجهول يرفض برسالة `ConfigurationError` نفسها.

```console
$ aranorm redact "راسلني على info@site.com أو زر https://site.com #تقنية 😊"
Redacted : 4
راسلني على [EMAIL] أو زر [URL] [HASHTAG] [EMOJI]
Replacements:
  emails: 'info@site.com' -> [EMAIL] @ [11:24]
  urls: 'https://site.com' -> [URL] @ [31:47]
  hashtags: '#تقنية' -> [HASHTAG] @ [48:54]
  emojis: '😊' -> [EMOJI] @ [55:56]
```

```console
$ aranorm redact "تواصل @admin على a@b.com" -r █
Redacted : 2
تواصل █ على █
Replacements:
  mentions: '@admin' -> █ @ [6:12]
  emails: 'a@b.com' -> █ @ [17:24]
```

الكشف مفوّض إلى `extract` — بلا مسار أنماط ثانٍ وصفر انحراف؛ والإزاحات
تحقق `text[start:end] == original` فالقناع قابل للتدقيق بالكامل،
وإبقاء قائمة `tokens` يجعله قابلاً للاسترداد. راجع
[دليل الإخفاء من نداء واحد](redact.md) لسجلات الواجهة البرمجية
ومفتاحي التحكم والأسئلة الشائعة.

### التحليل اللغوي

#### `pronouns`

تفكيك اللواصق (clitics) والضمائر المتصلة. منذ 1.41.0 يتعامل المحرك مع
الكلمات المشكولة بالكامل بشكل صحيح (الفحص العربي يجري على الصورة المنقّاة
من التشكيل، فتفكك `كتابُهم` بدل أن تُبلَّغ كنص غير عربي)؛ وسطح النداء
الواحد `pronouns()` هو المقابل للنص الكامل بإشارات قابلة للعنونة بالإزاحات
(الدليل الكامل: [signals.md](signals.md)).

```text
aranorm pronouns [text?] [-f FILE] [--json]
```

**الدخل.** كلمة/نص موضعي → `--file` (**كلمة واحدة في كل سطر**) → stdin
(كلمة واحدة في كل سطر).

**المخرجات.** يطبع الوضع البشري سطراً واحداً لكل وحدة لغوية بالصيغة:
`token -> stem='…' [role] prefix=[…] suffix=[…]`. ويطبع وضع JSON مصفوفة من
كائنات التفكيك لكل وحدة.

```console
$ aranorm pronouns "كتابهم"
كتابهم -> stem='كتاب' [ضمير الغائبين الجمع المتصل]  prefix=[] suffix=['هم']
```

(الدور الموضع بين القوسين هو الوصف النحوي للضمير المتصل.)

#### `idioms`

اكتشاف التعبيرات الاصطلاحية (idioms) والعبارات الثابتة.

```text
aranorm idioms [text?] [-f FILE] [--json]
```

منذ 1.42.0 هذا الأمر يتوجه عبر سطح النداء الواحد `idioms()` — بلا انحراف مع واجهة بايثون.

**الدخل.** النص الموضعي → `--file` (**محتوى كامل**) → stdin.

**المخرجات.** يطبع الوضع البشري عدد التعبيرات الاصطلاحية وكل تعبير منها
بالصيغة `[category] text -> canonical (start:end)`. ويعيد وضع JSON كائن
نتيجة التعبيرات الاصطلاحية كاملاً.

```console
$ aranorm idioms "الحمد لله هذا من فضل ربي، وسأعود مرة أخرى بإذن الله"
Idioms found : 3 (3 unique)

Detected idioms:
  [دعاء] الحمد لله -> الحمد لله (0:9)
  [تكرار] مرة أخرى -> مرة أخرى (33:41)
  [دعاء] بإذن الله -> بإذن الله (42:51)
```

#### `roots`

الملف التحليلي (profile) لكثافة الاشتقاق من الجذور الثلاثية. ومنذ 1.39.0
يمرّ هذا المعالج عبر سطح `roots()` من النداء الواحد — لا يمكن أن يختلف ناتج
CLI و`roots(text).to_dict()` و`analyze_root_density(text).to_dict()` أبداً
(الدليل الكامل: [lexis.md](lexis.md)).

```text
aranorm roots [text?] [-f FILE] [--json]
```

**الدخل.** النص الموضعي → `--file` (**محتوى كامل**) → stdin.

**المخرجات.** يطبع الوضع البشري عدد الجذور والجذور الفريدة ومؤشر تنوع مع
وسم ونسبة الكلمات أحادية التكرار (hapax ratio) والجذر الأكثر تكراراً.
ويعيد وضع JSON كائن نتيجة كثافة الجذور كاملاً.

```console
$ aranorm roots "الكتاب مكتوب والكاتب يكتب كتابة جميلة"
Unique roots : 2
Diversity    : 0.5000 (moderate)
Top root     : كتب (x3)
```

#### `complexity`

التعقيد الصرفي (morphological) والملف التحليلي لأطوال الكلمات. ومنذ 1.39.0
يمرّ هذا المعالج عبر سطح `complexity()` من النداء الواحد — لا يمكن أن يختلف
ناتج CLI و`complexity(text).to_dict()` و`analyze_complexity(text).to_dict()`
أبداً (الدليل الكامل: [lexis.md](lexis.md)).

```text
aranorm complexity [text?] [-f FILE] [--json]
```

**الدخل.** النص الموضعي → `--file` (**محتوى كامل**) → stdin.

**المخرجات.** يطبع الوضع البشري وسم التعقيد ومتوسط طول الكلمة وأقصى طول
لها ونسبة الوحدات المدمجة (الكلمات ذات اللواصق المتصلة) وعدد الكلمات
وتوزيع أطوال الكلمات. ويعيد وضع JSON كائن نتيجة التعقيد كاملاً.

```console
$ aranorm complexity "وبالعمل نحقق أحلامنا الكبيرة"
Label           : complex
Avg word length : 6.25
Fused ratio     : 0.7500
Distribution    : 4 letters→1, 7 letters→3
```

### البلاغة والأسلوب والخطاب

تقبل جميع الأوامر في هذه المجموعة الصيغة `[text?] [-f FILE] [--json]`
وتقرأ `--file` **كمحتوى كامل**، مع الرجوع إلى stdin بمحتوى كامل عند غيابه.
يطبع الوضع البشري تقريراً موسوماً؛ ويطبع `--json` كائن نتيجة المُحلِّل.

#### `rhythm`

تحليل الأنماط الإيقاعية — السجع (sajʿ)، والتوازي (parallel balance)،
والتكرار، وبنية السطر الشعري. ومنذ 1.38.0 يمرّ هذا المعالج عبر سطح
النداء الواحد `rhythm()` — مخرَج سطر الأوامر و`rhythm(text).to_dict()`
و`analyze_rhythm(text).to_dict()` لا يمكن أن يختلفوا أبداً (الدليل الكامل:
[rhetoric.md](rhetoric.md)).

```text
aranorm rhythm [text?] [-f FILE] [--json]
```

المخرجات البشرية: أعداد الجمل/الكلمات، ومؤشر إيقاع مع وسم، وعدد إشارات
السجع، والتوازي، وكثافة التكرار، ونسبة السطور الشعرية، وحتى خمسة أزواج سجع
مكتشفة مع جذرها المشترك.

```console
$ aranorm rhythm "البحرُ هائجٌ، والموجُ لائجٌ، والريحُ عاصفةٌ، والنجمُ طالعٌ"
Rhythm idx  : 0.4000 (rhythmic)
Saj signals : 1
  saj' pair : 'البحرُ هائجٌ' ≈ 'والموجُ لائجٌ' (ائج)
```

#### `figurate`

اكتشاف الصور البلاغية — التشبيه (simile)، والطباق (antithesis)، والترادف
(synonymy)، والتكرار/الترديد (refrain/epizeuxis). ومنذ 1.38.0 يمرّ هذا
المعالج عبر سطح النداء الواحد `figurate()` — مخرَج سطر الأوامر و
`figurate(text).to_dict()` و`analyze_figurative(text).to_dict()` لا يمكن
أن يختلفوا أبداً (الدليل الكامل: [rhetoric.md](rhetoric.md)). كما يصلح
1.38.0 إزاحة `end` لحالة `tashbih` (كانت نهاية الجسر + 80 وقد تتجاوز طول
المدخل) ويجعل ترتيب قائمة `figures` حتمياً (ترتيب أول ظهور).

```text
aranorm figurate [text?] [-f FILE] [--json]
```

المخرجات البشرية: مؤشر للصور البلاغية مع وسم، وأسماء الصور المكتشفة،
وأعداد كل صورة، وكلمات الترديد، وحتى خمسة مواضع ظهور محددة.

```console
$ aranorm figurate "العلم نور والجهل ظلام، وهو كالشمس في السماء"
Figure idx  : 0.3150 (moderate)
Figures     : tashbih, tibaq
Counts      : simile=1 tibaq=1 taraduf=0 takrir=0
  occurrence: tashbih (كالشمس, السماء)
  occurrence: tibaq (نور, ظلام)
```

#### `contrast`

اكتشاف أزواج الأضداد (طباق / تضاد). منذ 1.43.0 يمر هذا المعالج عبر سطح
`contrast()` ذي النداء الواحد — مخرجات CLI و`contrast(text).to_dict()`
و`analyze_contrast(text).to_dict()` لا يمكن أن تختلف أبداً (الدليل
الكامل: [textanalysis.md](textanalysis.md)). كما يصلح 1.43.0 فوات
العضو الملتصق برقم: `الخير2020` يطابق مدخله المعجمي الآن كما طابق
`الخير` دوماً.

```text
aranorm contrast [text?] [-f FILE] [--json]
```

المخرجات البشرية: وسم، وعدد أزواج التضاد (الإجمالي والفريد)، وكثافة
التضاد، وكل زوج معروضاً بالصيغة `a ⬌ b`.

```console
$ aranorm contrast "الحياة والاختبار، والنور والظلام، والخير والشر"
Label          : contrastive
Contrast pairs : 2
  - والنور ⬌ والظلام @ 25
  - والخير ⬌ والشر @ 41
```

#### `report`

الملخص التركيبي للصورة الكاملة في أمر واحد — الإحصاء، والمشاعر، والعاطفة،
والموضوع، والكيانات، والكلمات المفتاحية، والقراءة، والأسلوب، والملخص
الاستخلاصي. منذ 1.44.0 يمر هذا المعالج عبر سطح `report()` ذي النداء
الواحد — مخرجات CLI و`report(text).to_dict()` لا يمكن أن تختلفا أبداً
(الدليل الكامل: [reporting.md](reporting.md)).

```text
aranorm report [text?] [-f FILE] [--top-n N] [--max-sentences N] [--json]
```

المخرجات البشرية: أحد عشر سطراً (الكلمات، الجمل، التعقيد، المشاعر،
العاطفة السائدة، الموضوع، الكيانات بحسب الفئة، الكلمات المفتاحية،
القراءة، الأسلوب، الملخص). و`--json` تصدر حشوة `to_dict()` بالضبط بما
فيها ملخص `overview`.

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

#### `rquestions`

اكتشاف الأسئلة البلاغية والاستفهامية. ومنذ 1.40.0 يمرّ هذا المعالج عبر سطح
النداء الواحد `rquestions()` — لا يمكن أن يختلف ناتج سطر الأوامر عن
`rquestions(text).to_dict()` وعن `analyze_rquestions(text).to_dict()`
أبداً (الدليل الكامل: [discourse.md](discourse.md)). كما يؤكد الإصدار
1.40.0 رأسي الاستفهام `ألم` / `ألا` مع أي كلمة تالية، فتُكشف الصيغ
الكلاسيكية `ألم تروا` / `ألا ترى`.

```text
aranorm rquestions [text?] [-f FILE] [--json]
```

المخرجات البشرية: عدد الأسئلة مع وسم، وأعداد الأسئلة بالصيغة المقلوبة
(inversion) مقابل المباشرة، وعدد العلامات البلاغية، وكثافة الأسئلة لكل 100
كلمة، وحتى عشرة أسئلة محددة المواضع مع نوعها ونطاقها.

```console
$ aranorm rquestions "أليس العلمَ نوراً؟ وهل يجهل قيمته عاقل؟"
Questions    : 2 (interrogative-rich)
Inversion    : 1   Direct       : 0   Markers      : 1
  [inversion] أليس (0:4)
```

#### `anaphora`

تحليل الإحالة (anaphora) والترابط بين الجمل. ومنذ 1.40.0 يمرّ هذا المعالج
عبر سطح النداء الواحد `anaphora()` — لا يمكن أن يختلف ناتج سطر الأوامر عن
`anaphora(text).to_dict()` وعن `analyze_anaphora(text).to_dict()` أبداً
(الدليل الكامل: [discourse.md](discourse.md)).

```text
aranorm anaphora [text?] [-f FILE] [--json]
```

المخرجات البشرية: وسم؛ وأعداد الإحالات المتصلة والمنفصلة والإشارية
والوصلية؛ وإعادة الذكر المعجمية؛ ودرجة الترابط (cohesion)؛ وكثافة الإحالات
لكل 100 كلمة؛ وأعداد الجمل/الكلمات.

```console
$ aranorm anaphora "زار أحمد المتحف ثم اشترى تذكرة وعاد إلى بيته مسروراً"
Label        : moderate
Attached     : 1   Independent  : 0
Cohesion     : 0.1500
```

#### `wordplay`

كشف التلاعب اللفظي العربي — الجناس، والسجع، والتورية — عبر هياكل صوتية
منظَّمة (bare skeletons) بعد إزالة الحركات والتوحيد.

```text
aranorm wordplay [text?] [-f FILE] [--json]
```

المخرجات البشرية: وسم (`playful` / `moderate` / `literal`)؛ وعدد أزواج
الجناس التام والجناس؛ وعدد أسطر السجع؛ وعدد كلمات التورية؛ وكثافة التلاعب
لكل 100 كلمة؛ وكل زوج مكتشف.

```console
$ aranorm wordplay "العلم يبني صاحبه، والعمل يرفع صاحبه"
Label            : moderate
Paronomasia pairs: 1
Jinās tām pairs  : 1
Saj' lines       : 0
Pun words        : 0
Wordplay density : 16.6667 per 100 words
Words            : 6
  - العلم ⬌ والعمل
```

يُكتشف السجع عبر تكرار الهيكل نفسه في نهاية الجمل المتتالية:

```console
$ aranorm wordplay "مرّت السنون ورد. ثم جاءت الأخبار وسرد. ولم يبقَ إلا الفرد."
Label            : playful
Paronomasia pairs: 0
Jinās tām pairs  : 0
Saj' lines       : 3
Pun words        : 0
Wordplay density : 8.3333 per 100 words
Words            : 12
```

مع `--json` تحمل الاستجابة `mentions` (مع `kind` و`pair` وإزاحات
الأحرف)، و`paronomasia_pairs`، و`tamm_pairs`، و`saj_lines`،
و`pun_words`، و`wordplay_density`، و`label`، و`word_count`. منذ 1.35.0
يمضي الأمر عبر سطح النداء الواحد `wordplay()` (قابل للاستيراد من
المستوى العلوي) — المحرك نفسه الذي تستخدمه اللقطة الأحادية
`analyze_wordplay` في `aranorm.analysis` بصفر انحراف (راجع قسم
[البلاغة](analysis.md#10-rhetorical-analysis) في دليل التحليل
و[دليل التلاعب اللفظي](wordplay.md)).

#### `quotation`

تحليل أوساط الاقتباس — الكلام المباشر، والكلام المنقول، والاستشهادات. ومنذ
1.40.0 يمرّ هذا المعالج عبر سطح النداء الواحد `quotation()` — لا يمكن أن
يختلف ناتج سطر الأوامر عن `quotation(text).to_dict()` وعن
`analyze_quotations(text).to_dict()` أبداً (الدليل الكامل:
[discourse.md](discourse.md)).

```text
aranorm quotation [text?] [-f FILE] [--json]
```

المخرجات البشرية: نسبة الاقتباس مع وسم، وأعداد كل نوع، وعدد الاقتباسات
الجزئية، وحتى ثمانية نطاقات مقتبسة مع فئتها.

```console
$ aranorm quotation 'قال المدير: "سنطلق المشروع قريباً" ثم غادر القاعة'
Quotation    : 0.3750 (partially_quoted)
Types        : standard_quotes=1
  standard_quotes  '"سنطلق المشروع قريباً"'
```

#### `loans`

اكتشاف الكلمات المستعارة المعربة (loanwords) والمقاطع المكتوبة بالحروف
اللاتينية. ومنذ 1.39.0 يمرّ هذا المعالج عبر سطح `loans()` من النداء الواحد —
لا يمكن أن يختلف ناتج CLI و`loans(text).to_dict()`
و`analyze_loanwords(text).to_dict()` أبداً. كما يزيل 1.39.0 أل التعريف `ال`
(وحرف عطف ملصوقاً فوقها) قبل البحث القاموسي، فتُكشف `التليفون` /
`التلفزيون` / `والراديو` (الدليل الكامل: [lexis.md](lexis.md)).

```text
aranorm loans [text?] [-f FILE] [--json]
```

المخرجات البشرية: عدد الكلمات المستعارة ونسبتها، وعدد الوحدات اللاتينية
ونسبتها، ووسم الكثافة الأجنبية، وكلمات نموذجية، وحتى ثمانية نطاقات مع
فئتها.

```console
$ aranorm loans "الموضوع نورمال تماماً وأوكيه"
Loanwords    : 2 (0.5000)
Latin        : 0 (0.0000)
Density      : 0.5000 (loanwords)
Samples      : نورمال, أوكيه
  transliterated_loan 'نورمال'
  transliterated_loan 'وأوكيه'
```

#### `fillers`

كشف العبارات الحشوية (Fillers) وتكرار الكلمات. ومنذ 1.39.0 يمرّ هذا المعالج
عبر سطح `fillers()` من النداء الواحد — لا يمكن أن يختلف ناتج CLI
و`fillers(text).to_dict()` و`analyze_fillers(text).to_dict()` أبداً. كما
يصلح 1.39.0 إزاحات الـspans: المطابقة تعيد الضربات المطبَّعة إلى إحداثيات
المصدر، فكل span يقطع النص الحقيقي (`text[span.start:span.end] ==
span.text`) حتى مع تشكيل سابق في المدخل، والأطول يفوز في الموقع (الحقيقة أن
فوق الحقيقة المحتاة) (الدليل الكامل: [lexis.md](lexis.md)).

```text
aranorm fillers [text?] [-f FILE] [--json]
```

مخرجات الوضع البشري: تسمية، وعدد العبارات الحشوية، وعدد التكرارات، وكثافة كلٍّ
منهما، ومواضع الحشو والتكرار المحددة مع إزاحاتها.

```console
$ aranorm fillers "يعني بصراحة الموضوع يعني بصراحة ممتاز جداً جداً"
Label             : filler_heavy
Filler phrases    : 4
Repetitions       : 2
  filler  : 'يعني' @ 0
  filler  : 'صراحة' @ 6
  repeat  : 'جداً' @ 43
```

#### `coherence`

درجة ترابط (Coherence) حتمية عبر أربعة محاور موزونة: التكرار المعجمي،
والروابط، وتوازن الجمل، واتساق الموضوع. ومنذ 1.40.0 يمرّ هذا المعالج عبر
سطح النداء الواحد `coherence()` — لا يمكن أن يختلف ناتج سطر الأوامر عن
`coherence(text).to_dict()` وعن `analyze_coherence(text).to_dict()` أبداً
(الدليل الكامل: [discourse.md](discourse.md)).

```text
aranorm coherence [text?] [-f FILE] [--json]
```

مخرجات الوضع البشري: الدرجة مع تسميتها، وعدد الجمل، وعدد الروابط، وتفصيل
موزون لكل محور على حدة.

```console
$ aranorm coherence "يعتبر التعليم أساس التقدم. وبناء عليه تنهض الأمم. كما أن التعليم يفتح آفاق المستقبل"
Score      : 0.1600 (fragmented)
Sentences  : 3
Connectives: 0

Axis breakdown:
  lexical_repeat       0.0000 (weight 0.35)
  connectors           0.0000 (weight 0.25)
  sentence_balance     0.9275 (weight 0.15)
  topic_consistency    0.0833 (weight 0.25)
```

#### `style`

تحليل السجل اللغوي (Register): الإشارات الرسمية والعامية والرقمية. منذ
1.37.0 يمضي هذا المعالج عبر سطح النداء الواحد `style()` — مخرج سطر
الأوامر و`style(text).to_dict()` و`analyze_style(text).to_dict()` لا
يمكن أن تختلف أبداً (الدليل الكامل: [style.md](style.md)).

```text
aranorm style [text?] [-f FILE] [--json]
```

مخرجات الوضع البشري: مؤشر الأسلوب مع تسميته، ودرجات الإشارات الثلاث، والكلمات
الرسمية والعامية المطابَقة، والتطويلات، وعدد الإيموجي.

```console
$ aranorm style "علاوةً على ذلك، ينبغي الإشارة إلى أن الوزارة أعلنت في بيان رسمي"
Style index : 0.0375 (semi_formal)
Formal      : 0.0833   Colloquial  : 0.0000   Digital     : 0.0000
Formal words: علاوة
```

#### `freqprofile`

الملف التحليلي (Profile) لتكرار المفردات وتنوعها.

```text
aranorm freqprofile [text?] [-f FILE] [--top-n N] [--json]
```

منذ 1.42.0 هذا الأمر يتوجه عبر سطح النداء الواحد `wordfreq()` — بلا انحراف مع واجهة بايثون.

**الخيارات.** `--top-n N` — عدد الكلمات الأعلى تكراراً في القائمة (الافتراضي `10`).

مخرجات الوضع البشري: عدد الرموز (Tokens) والأنواع (Types)، ونسبة TTR، وTTR
المصحَّح، وTTR الجذري، والكثافة المعجمية، وأُس Zipf المُقدَّر بالملاءمة (عند
توفره)، وجدول مرتب للكلمات الأعلى تكراراً مع تكراراتها النسبية.

```console
$ aranorm freqprofile --top-n 3 "اللغة العربية لغة غنية واللغة العربية لغة عريقة واللغة جميلة"
Tokens         : 10
Unique types   : 7
TTR            : 0.7000
Corrected TTR  : 2.2136
Root TTR       : 0.8451

Top words:
  #1   العربيه         x2    (20.00%)
```

#### `textprofile`

ملف تحليلي مركّب بتمريرة واحدة عبر تقرير من 22 محوراً؛ يشغّل افتراضياً محاور
المشاعر والترابط والجودة والمقروئية والأسلوب والعواطف وتكرار الكلمات والموضوعات
معاً.

```text
aranorm textprofile [text?] [-f FILE] [--axes AXIS ...] [--json]
```

منذ 1.42.0 التشغيلة الافتراضية (دون `--axes`) تتوجه عبر سطح النداء الواحد `profile()` — بلا انحراف مع واجهة بايثون؛ ويحتفظ `--axes` بمسار المحرك الجزئي.

**الخيارات.** `--axes AXIS ...` — حصر التقرير في مجموعة فرعية من المحاور،
تُختار من: `sentiment`، `coherence`، `quality`، `readability`، `style`،
`emotions`، `word_frequency`، `topics`. احذف العلم للحصول على التقرير الكامل.

مخرجات الوضع البشري: معاينة النص، وسطر مُعنوَن لكل محور، وقسم رؤى (Insights)
بملاحظات قائمة على قواعد تجمع الإشارات المتقاطعة (تُطبع الرسائل بالعربية).

```console
$ aranorm textprofile --axes sentiment style quality "المقال رائع ومكتوب بأسلوب أكاديمي دقيق"
Text     : المقال رائع ومكتوب بأسلوب أكاديمي دقيق
sentiment       positive
style           0.5412 (formal)
quality         good

Insights:
  [high_quality_positive] جودة النص مرتفعة والنبرة محايدة أو إيجابية.
```

### الجودة والإملاء

#### `quality`

درجة جودة نصية مركّبة (0–100) مبنية من 8 مكوّنات موزونة: الإملاء، والاتساق،
والتوازن المعجمي، والمقروئية، والتشكيل، والثراء البلاغي، والتوازن التركيبي،
والعمق البلاغي.

```text
aranorm quality [text?] [-f FILE] [--json]
```

منذ 1.42.0 هذا الأمر يتوجه عبر سطح النداء الواحد `quality()` — بلا انحراف مع واجهة بايثون.

**الإدخال.** النص الموضعي أولاً، ثم `--file` (**المحتوى الكامل**)، ثم stdin.

**المخرجات.** يطبع الوضع البشري الدرجة الكلية من 100 مع تسميتها، ودرجة كل
مكوّن ووزنه، والمشكلات المكتشفة، والاقتراحات. ويعيد وضع JSON كائن نتيجة
الجودة كاملاً.

```console
$ aranorm quality "شكرا جزيلا علي الحضور ونتمني لكم التوفيق"
Quality score : 77.38/100 (good)

Components:
  spelling: 74.1 (weight 26%)
  consistency: 95.0 (weight 22%)
  ...

Suggestions:
  * Fix 1 spelling issue(s): علي → على
```

#### `spelling`

تقرير إملائي عربي مع تصحيحات مقترحة. منذ 1.41.0 تمر هذه المعالجة عبر سطح
النداء الواحد `spelling()` — مخرجات السطر والسطح لا يختلفان أبداً (الدليل
الكامل: [signals.md](signals.md)).

```text
aranorm spelling [text?] [-f FILE] [--json]
```

**الإدخال.** النص الموضعي أولاً، ثم `--file` (**المحتوى الكامل**)، ثم stdin.

**المخرجات.** يطبع الوضع البشري النص الأصلي والنص المصحَّح، وإجمالي الكلمات،
وعدد المشكلات (الإجمالي والفريد)، ونسبة الصواب، وكل تصحيح بالصيغة
`word -> replacement (xcount, category)`، وتوزيع الفئات. ويعيد وضع JSON كائن
تقرير الإملاء الكامل.

```console
$ aranorm spelling "شكرا جزيلا علي الحضور ونتمني لكم التوفيق"
Original   : شكرا جزيلا علي الحضور ونتمني لكم التوفيق
Corrected  : شكراً جزيلا على الحضور ونتمني لكم التوفيق
Words      : 7
Issues     : 1 (1 unique)
Correct    : 86%

Corrections:
  علي -> على (x1, alef)
```

---

## كلمات الوقف

### `stopwords`

تحليل كلمات الوقف لنص واحد، بأربعة أوضاع (Modes) وأربعة نطاقات (Scopes).

```text
aranorm stopwords <text> [--mode {remove,extract,highlight,count}]
                  [--scope {universal,msa_only,dialect_aware,custom}] [--json]
```

**الخيارات**

| العلم | الافتراضي | الوصف |
|------|---------|-------------|
| `--mode` | `remove` | `remove` — إرجاع النص دون كلمات الوقف؛ `extract` — سرد كلمات الوقف المكتشفة؛ `highlight` — تمييز كلمات الوقف داخل النص؛ `count` — عدّ مرات الظهور. |
| `--scope` | `universal` | `universal` — جميع القوائم المدمجة (2,295 مصطلحاً)؛ `msa_only` — قوائم الفصحى المعاصرة فقط؛ `dialect_aware` — تضمين كلمات وقف لهجية (خليجية، مصرية، شامية، …)؛ `custom` — قوائم السجل (Registry) التي يعرّفها المستخدم. |

**الإدخال.** الوسيطة الموضعية `text` إلزامية — لا دعم للملفات أو stdin. لأعمال
كلمات الوقف بالجملة، مرّر النصوص عبر `normalize --stop-words` أو استخدم
`corpus`.

**المخرجات.** يطبع الوضع البشري النص الأصلي، والنص المعالج، وكلمات الوقف
المكتشفة مرتبةً، وسطر `count / total (percentage)`. ويعيد وضع JSON الحقول
`original` و`processed` و`stop_words_found` و`stats`.

```console
$ aranorm stopwords "أنا سعيد جداً اليوم لأنني نجحت في الاختبار"
Original  : أنا سعيد جداً اليوم لأنني نجحت في الاختبار
Cleaned   : سعيد لانني نجحت الاختبار
Stop words: اليوم, انا, جدا, في
Count     : 4 / 8 (50.0%)
```

```console
$ aranorm stopwords --mode count --scope msa_only "وفي هذا اليوم من الله" --json
```

يمكن فحص حجم كل قائمة كلمات وقف (msa، egy، glf، lev، …) عبر الأمر
[`aranorm info`](#info).

---

## معالجة الدفعات

### `batch`

تطبيع بالجملة مع تصدير إلى CSV أو JSON أو JSONL.

```text
aranorm batch -f FILE [-o OUTPUT] [--format {csv,json,jsonl}]
              [--preset PRESET] [--workers N] [--batch-size N] [--stream]
              [--skip-errors] [--progress] [--emit-steps-trace]
              [--retry] [--max-retries N]
```

**الخيارات**

| العلم | الافتراضي | الوصف |
|------|---------|-------------|
| `-f, --file FILE` (إلزامي) | — | ملف الإدخال، **نص واحد في كل سطر**؛ تُتخطى الأسطر الفارغة. |
| `-o, --output FILE` | stdout | ملف التصدير. تُكتب ملفات CSV بترميز UTF-8 مع BOM، وملفات JSON/JSONL بترميز UTF-8 عادي. |
| `--format {csv,json,jsonl}` | `jsonl` | صيغة التصدير. تكتب `jsonl` كائن JSON واحداً لكل سطر إدخال، و`json` مصفوفة واحدة، و`csv` جدول بيانات. |
| `--preset {light,standard,deep,social_media}` | `standard` | إعداد التطبيع المسبق (المعاني نفسها كما في [`normalize`](#normalize)). |
| `--workers N` | `1` | عدد العمليات العاملة المتوازية. |
| `--batch-size N` | `32` | الحد الأقصى للمدخلات قيد المعالجة في آنٍ واحد. |
| `--stream` | off | المعالجة والتصدير التزايديان دون تحميل الملف كاملاً إلى الذاكرة (وضع الذاكرة الثابتة). لا يمكن دمجه مع `--retry`. |
| `--skip-errors` | off | تخطي العناصر التي يفشل تطبيعها (تحذير إلى stderr) بدلاً من إحباط التشغيل بالكامل. |
| `--progress` | off | إظهار تقارير التقدم — شريط تقدم `tqdm` عند تثبيته، وإلا فعدّاد بسيط في الطرفية. |
| `--emit-steps-trace` | off | تضمين أثر المعالجات لكل عنصر في التصدير (خيار يجب تفعيله صراحة). |
| `--retry` | off | إعادة محاولة العناصر الفاشلة بعدد محاولات محدود. |
| `--max-retries N` | `3` | الحد الأقصى لعدد إعادة المحاولات لكل عنصر مع `--retry`. |

**المخرجات.** يُصدِّر سجلاً واحداً لكل سطر إدخال يحوي النص الأصلي والنص المطبَّع
مع بيانات خط المعالجة الوصفية (اللهجة، درجة الثقة، الخطوات المطبَّقة). عند
استخدام `-o` تُطبع رسالة تأكيد `Wrote N results to FILE`. إذا بقيت عناصر فاشلة
بعد `--retry`، يُطبع خطأ إلى stderr ويكون رمز الخروج `2`.

**أمثلة**

تصدير مدونة إلى JSONL مع 8 عمليات عاملة وشريط تقدم:

```console
$ aranorm batch -f corpus.txt -o normalized.jsonl --preset deep --workers 8 --progress
Wrote 12500 results to normalized.jsonl
```

معالجة متدفقة لملف ضخم جداً بذاكرة ثابتة، مع تخطي الأسطر المعطوبة:

```console
$ aranorm batch -f huge.txt --stream --skip-errors --format jsonl -o out.jsonl
```

تصدير CSV للجداول البيانية:

```console
$ aranorm batch -f corpus.txt -o results.csv --format csv --preset social_media
```

### `corpus`

تحليل كلمات الوقف والكلمات المفتاحية على مستوى المدونة (Corpus). مستند واحد
في كل سطر.

```text
aranorm corpus -f FILE [--top-n N] [--json]
```

**الخيارات.** `-f, --file FILE` (إلزامي، مستند واحد في كل سطر)؛ `--top-n N`
عدد الكلمات المضمونية الأعلى المعروضة (الافتراضي `10`).

**المخرجات.** يطبع الوضع البشري عدد المستندات، ونسبة كلمات الوقف في المدونة،
والتنوع المعجمي، والكلمات المضمونية الأعلى، وكلمات الوقف الأعلى. ويعيد وضع
JSON الحقول `document_count` و`corpus_stop_word_ratio` و`lexical_diversity`
و`top_content_words` و`top_stop_words`.

```console
$ aranorm corpus -f news.txt --top-n 15
Documents          : 420
Stop-word ratio    : 41.3%
...
```

### `overlap`

التداخل المعجمي الثنائي وتميّز كل مستند (منذ 1.46.0).

```text
aranorm overlap -f FILE [--json]
```

**المدخل.** `--file` إلزامية، مستند واحد في كل سطر (العرف نفسه مثل
`corpus`). تحتاج مستندَين غير فارغَين على الأقل.

**المخرج.** الوضع البشري يطبع عدد المستندات ومتوسط التداخل الثنائي
والزوجين الأعلى/الأدنى والمصفوفة الثلاثية العلوية وأسطر تميّز كل مستند
بكلماته الفريدة. ووضع JSON يعيد حمولة `to_dict()` الكاملة زائد مصفوفة
`texts`. يمر عبر سطح `overlap()` بالاستدعاء الواحد — لا انحراف.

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

### `batchreport`

تقرير التحليل الشامل للمجموعة: فئات الجودة ومزيج اللغة/اللهجة ومشكلات
الإملاء (منذ 1.48.0).

```text
aranorm batchreport -f FILE [--json]
```

**المدخل.** `--file` إلزامية، مستند واحد في كل سطر (العرف نفسه مثل
`corpus`/`overlap`). تحتاج مستنداً غير فارغ واحد على الأقل.

**المخرج.** الوضع البشري يطبع عدد المستندات وإجمالي الكلمات/الأحرف ومتوسط
الجودة المركّبة وفئات الجودة الأربع وتوزيعي مستوى السكربت ووسم الكاشف
ومتوسط القراءة وإجمالي مشكلات الإملاء مع حجم المفردات وقائمة التصحيحات
الإملائية الأكثر شيوعاً على مستوى المجموعة (إن وُجدت) وقائمة التوصيات ثم
السطر المختصر. ووضع JSON يعيد حمولة `to_dict()` الكاملة زائد مصفوفة
`texts`. يمر عبر سطح `batch()` بالاستدعاء الواحد — لا انحراف. ملاحظة:
أمر `aranorm batch` القائم مسبقاً هو المطبّع الجماعي (CSV/JSON/JSONL)
ويحتفظ بمعناه.

```console
$ aranorm batchreport -f corpus.txt
Documents        : 5
Words / chars    : 57 / 342
Avg quality      : 85.22/100
Quality bands    : excellent 0 · good 5 · fair 0 · poor 0
Languages        : {'arabic': 5}
Dialect labels   : {'arabic': 5}
Avg readability  : 68.29
Spelling issues  : 0 (unique words: 55)
Recommendations  :
  - A significant share of texts is hard to read — shorten sentences and simplify vocabulary.
Summary          : Corpus: 5 text(s), 57 words, avg quality 85.2/100 (0 spelling issue(s)).
```

### `dedupe`

كشف المستندات المكررة حرفياً وشبه حرفياً عبر المجموعة (منذ 1.49.0).

```text
aranorm dedupe -f FILE [-t THRESHOLD] [-n SHINGLES] [--json]
```

**الإدخال.** ‏`--file` إلزامي، مستند واحد لكل سطر (الاتفاق نفسه في
`batchreport`/`overlap`). الأسطر الفارغة تُتخطى؛ ويجب وجود مستند واحد
غير فارغ على الأقل.

**الخيارات.** ‏`--threshold/-t` تضبط مشابهة Jaccard التي يحتاجها الزوج
ليُبلَّغ (الافتراضي 0.85؛ و`1.0` يبلّغ الحرفي فقط). و`--shingles/-n`
تضبط حجم شينغلز الكلمات (الافتراضي 3). و`--json` يطبع حمولة `to_dict()`
كاملة مع مصفوفة `texts` حتى تكون كل جلسة قابلة لإعادة الإنتاج.

**المخرج.** الوضع البشري يطبع عدد المستندات، والعتبة مع حجم الشينغلز،
إجمالي الأزواج حرفي + شبه حرفي، قائمة الأزواج (الأقوى أولاً، أعلى 10)،
قائمة العناقيد مع ممثل الإبقاء، عدد النصوص الزائدة، قائمة التوصيات،
والملخص السطري. يمر عبر سطح `dedupe()` من نداء واحد — لا انحراف. والملف
المفقود أو العتبة خارج النطاق يخرجان برمز 1 والسبب على stderr.

```console
$ cat docs.txt
العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة
العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة
ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته

$ aranorm dedupe -f docs.txt
Documents        : 3
Threshold        : 0.85 (word 3-shingles)
Duplicate pairs  : 1 exact + 0 near
Pairs            :
  #0 <-> #1 : score 1.0000 (exact)
Clusters         :
  keep #0 — members: #0, #1
Redundant texts  : 2 of 3
Recommendations  :
  - Remove 1 exact duplicate pair(s) — keep one copy of each identical text.
  - 1 cluster(s) hold 2 of 3 texts — deduplicate before indexing to save embedding cost and retrieval noise.
Summary          : Dedupe: 3 text(s), 1 exact + 0 near duplicate pair(s) at threshold 0.85, 1 cluster(s), 2 redundant text(s).
```

### `search`

البحث في المجموعة: ترتيب مستندات ضد استعلام بـBM25 (منذ 1.50.0).

```text
aranorm search QUERY -f FILE [--top-n N] [--k1 X] [--b Y] [--keep-stopwords] [--json]
```

**الإدخال.** ‏`QUERY` موضعي إلزامي و`--file` إلزامي، مستند واحد لكل سطر
(الاتفاق نفسه في `dedupe`/`batchreport`). الأسطر الفارغة تُتخطى؛ ويجب
وجود مستند واحد غير فارغ على الأقل.

**الخيارات.** ‏`--top-n` يحدد أقصى عدد نتائج معروضة (الافتراضي 5؛
و`matched_docs` يُبلغ الإجمالي الكامل دائماً). و`--k1` و`--b` يضبطان
إشباع تكرار المصطلح وتطبيع الطول في BM25 (الافتراضيان 1.5 و0.75).
و`--keep-stopwords` يُبقي كلمات توقف الاستعلام (تُسقَط افتراضياً).
و`--json` يطبع حمولة `to_dict()` كاملة مع مصفوفة `texts` حتى تكون كل
جلسة قابلة لإعادة الإنتاج.

**المخرج.** الوضع البشري يطبع عدد المستندات، والاستعلام كما هو،
والمصطلحات الكانونية، والمعاملات منعكاسة، وإجمالي المطابقات، وقائمة
النتائج الأفضل أولاً مع الدرجات والمصطلحات المتطابقة ومقتطفات النص
الأصلي، وقائمة التوصيات، والملخص السطري. يمر عبر سطح `search()` من نداء
واحد — لا انحراف. والملف المفقود أو الاستعلام الفارغ أو معامل خارج
النطاق يخرج برمز 1 والسبب على stderr.

```console
$ cat docs.txt
العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة
ذهب الطفل إلى السوق لشراء الفاكهة الطازجة صباح اليوم مع والدته
احتفلت المدينة بعيدها الوطني بحضور آلاف الزوار وفعاليات ثقافية متنوعة
يتعلم الطلاب في المدرسة كل يوم دروسا جديدة مفيدة مع معلميهم

$ aranorm search "المدرسة يتعلم الطلاب" -f docs.txt
Documents        : 4
Query            : المدرسة يتعلم الطلاب
Query terms      : الطلاب, المدرسه, يتعلم
Parameters       : top_n 5, k1 1.5, b 0.75
Matched documents: 2 of 4
Hits             :
  #3 : score 2.1004 (3 term(s))
      matched: الطلاب, المدرسه, يتعلم
      snippet: يتعلم الطلاب في المدرسة كل يوم دروسا جديدة مفيدة مع 
  #0 : score 1.9434 (3 term(s))
      matched: الطلاب, المدرسه, يتعلم
      snippet: العلم نور والجهل ظلام في المدرسة يتعلم الطلاب كل يوم أشياء جديدة مفيدة
Summary          : Search: 4 document(s), 2 matched 3 query term(s), top hit #3 score 2.1004.
```

### `cluster`

تجميع مجموعة مستندات في عناقيد مفرداتية حتمية (منذ 1.51.0).

```text
aranorm cluster -f FILE [--threshold T] [--keep-stopwords] [--json]
```

**المدخل.** ‏`--file/-f` بمستند واحد لكل سطر (إلزامي).

**المخرج.** يطبع الوضع البشري عدد المستندات والعتبة وعدد المجموعات مع
تفريق المُجمَّع/الأحادي وأكبر مجموعة، والروابط فوق العتبة بدرجات جاكار،
والتقسيم بممثل وأعضاء وعنوان المصطلحات المميزة لكل مجموعة، وقائمة
التوصيات والملخص السطري. وضع JSON يضيف صدى النصوص المُدخلة إلى حمولة
التقرير الكاملة. يمر عبر سطح `cluster()` الاستدعائي — لا انحراف. ملف
مفقود أو عتبة خارج المدى تعني خروج 1 مع السبب على stderr.

```console
$ cat docs.txt
فاز الفريق بالمباراة النهائية بعد هدف رائع في الشوط الأخير
سجل الفريق هدفاً ثم حسم المباراة النهائية بالفوز المستحق
ارتفعت أسعار النفط في الأسواق العالمية هذا الأسبوع بشكل ملحوظ
شهدت أسواق النفط ارتفاعاً في الأسعار خلال هذا الأسبوع

$ aranorm cluster -f docs.txt
Documents        : 4
Threshold        : 0.2
Clusters         : 2 (4 grouped + 0 singleton(s), largest 2)
Links            :
  #2 <-> #3 : score 0.4444
  #0 <-> #1 : score 0.2308
Groups           :
  keep #0 — members: #0, #1 — فريق, مباراه, نهاييه
  keep #2 — members: #2, #3 — اسبوع, اسعار, اسواق, نفط
Recommendations  :
  - 2 multi-member cluster(s) cover 4 of 4 text(s) — route or index them by cluster for coherent retrieval.
  - Largest cluster (#2, 2 texts) is about: اسبوع, اسعار, اسواق, نفط.
Summary          : Cluster: 4 text(s) into 2 group(s) at threshold 0.2 — 4 grouped + 0 singleton(s), largest 2.
```

### `topicsreport`

تصنيف المجموعة موضوعياً (منذ 1.52.0).

```text
aranorm topicsreport -f FILE [--json]
```

**المدخل.** ‏`--file/-f` بمستند واحد لكل سطر (إلزامي).

**المخرج.** الوضع البشري يطبع عدد المستندات، والموضوع المهيمن مع عدد مستنداته، وتقسيم المصنف/غير المصنف، وتوزيع المواضيع الرئيسية، وجدول أحكام المستندات (الموضوع والدرجة والثقة وأعلى ثلاثة)، وقائمة التوصيات، والملخص بسطر واحد. وضع JSON يردد النصوص المدخلة مع حمولة التقرير الكاملة. يمر عبر سطح `corpus_topics()` بنداء واحد — لا انحراف. الملف المفقود يخرج بـ1 والسبب على stderr؛ والأسطر الفارغة تُتخطى.

```console
$ cat feed.txt
سجل اللاعب الهدف الحاسم في مباراة الأمس وفاز الفريق
تأهل النادي إلى نهائي الدوري بعد فوز مهم أمام الجمهور
ارتفعت أسهم البورصة هذا الأسبوع وأعلنت الشركات أرباحاً قياسية
المحكمة أصدرت حكماً بالبراءة بعد الاستماع لشهادة الشاهد
شكراً لكم على المتابعة

$ aranorm topicsreport -f feed.txt
Documents        : 5
Dominant topic   : sport (2 doc(s))
Classified       : 4 + 1 without topic evidence
Distribution     :
  sport       : 2
  economy     : 1
  legal       : 1
  general     : 1
Documents        :
  #0 — sport        score 2.55 confidence 1.00 top: sport, community, culture
  #1 — sport        score 3.95 confidence 1.00 top: sport, community, culture
  #2 — economy      score 2.70 confidence 1.00 top: economy, community, culture
  #3 — legal        score 1.35 confidence 1.00 top: legal, community, culture
  #4 — general      score 0.00 confidence 0.00 top: community, culture, economy
Recommendations  :
  - 1 document(s) showed no topic evidence — review them individually with analyze_topics() or seed domain terms via TopicClassifier.add_terms().
  - Mixed-topic corpus — route documents by their primary_topic, or group same-subject documents with cluster() and rank matches with search().
Summary          : Topics: 5 text(s) — dominant "sport" (2 doc(s), 40%), 4 classified + 1 without topic evidence.
```

### `timeline`

الخط الزمني الزمني الكامل للمجموعة النصية (منذ 1.53.0).

```text
aranorm timeline -f FILE [--json]
```

**المدخل.** `--file/-f` بمستند واحد لكل سطر (إلزامي).

**المخرج.** يطبع الوضع البشري عدد المستندات، وعدد التواريخ الكلي مع تقسيم الموثَّق/بلا دليل تاريخي، ومدى ISO الميلادي من الأقدم إلى الأحدث، وسنة الذروة مع عدد تواريخها، وتوزيع السنوات تصاعدياً، وتوزيع الشهور تصاعدياً، وجدول أدلة كل مستند (عدد التواريخ والسنوات وتواريخ ISO)، وقائمة التوصيات، والسطر الختامي. ويطبع وضع JSON الحمولة الكاملة مع صدى نصوص المدخل. يمر عبر سطح `timeline()` للنداء الواحد — لا انحراف. الملف المفقود يخرج برمز 1 والسبب على stderr، والأسطر الفارغة تُتخطى.

```console
$ cat corpus.txt
أعلنت الوزارة في 15 مارس 2024 عن خطة جديدة للطاقة المتجددة
وصل الحجاج في 10 محرم 1446هـ إلى المدينة المنورة
أقيم المؤتمر في 2023/11/02 بحضور رسمي واسع
انطلقت البطولة يوم 5 يناير 2025 على الملاعب المحلية
نشر التقرير السنوي في 2024/06/18 بعد مراجعة شاملة
شكراً لكم على المتابعة

$ aranorm timeline -f corpus.txt
Documents        : 6
Total dates      : 5 (5 dated + 1 without date evidence)
Span             : 2023-11-02 to 2025-01-05
Peak year        : 2024 (2 date(s))
Year counts      :
  1446: 1
  2023: 1
  2024: 2
  2025: 1
Month counts     :
  2023-11: 1
  2024-03: 1
  2024-06: 1
  2024-07: 1
  2025-01: 1
Documents        :
  #0 — 1 date(s) years: [2024] iso: [2024-03-15]
  #1 — 1 date(s) years: [1446] iso: [2024-07-17]
  #2 — 1 date(s) years: [2023] iso: [2023-11-02]
  #3 — 1 date(s) years: [2025] iso: [2025-01-05]
  #4 — 1 date(s) years: [2024] iso: [2024-06-18]
  #5 — 0 date(s) years: - iso: [no date evidence]
Recommendations  :
  - 1 document(s) carry no date evidence — review them individually with analyze_dates().
  - Wide temporal span (1446-2025) — bucket documents by year from year_counts, drill into months with month_counts, or group same-period documents with cluster().
Summary          : Timeline: 6 text(s) — 5 date(s) across 4 year(s), spanning 2023-11-02 to 2025-01-05; peak year 2024 (2); 5 dated + 1 without date evidence.
```

### `sentimentreport`

مشاعر المجموعة (منذ 1.54.0).

```text
aranorm sentimentreport -f FILE [--json]
```

**المدخل.** ‏`--file/-f` بمستند واحد لكل سطر (إلزامي).

**المخرجات.** الوضع البشري يطبع عدد المستندات، والعلامة المسيطرة بعددها، ومتوسط الدرجة، ونقطتي الفرز (فهرسا الأكثر إيجابية/سلبية)، وانقسام ذوي النبرة/غير ذويها، وتوزيع العلامات، وجدول الأحكام لكل مستند (العلامة والدرجة والثقة وكلمات الدليل)، وقائمة التوصيات، والملخص من سطر واحد. ووضع JSON يطبع صدى نصوص الإدخال مع حمولة التقرير الكاملة. يمر عبر سطح `corpus_sentiment()` من نداء واحد — لا انحراف. الملف المفقود يخرج بالكود 1 مع السبب على stderr؛ والسطور الفارغة تُتخطى.

```console
$ cat reviews.txt
المنتج ممتاز جداً وخدمة العملاء رائعة
وصل الطلب متأخراً والتغليف كان سيئاً
أنا سعيد بالتجربة والفريق متعاون
الجهاز فشل بعد يومين من الاستخدام
الشحنة وصلت يوم الثلاثاء
شكراً لكم على المتابعة

$ aranorm sentimentreport -f reviews.txt
Documents        : 6
Dominant label   : positive (3 doc(s))
Mean score       : +0.1750
Triage entry     : most positive #0, most negative #3
Toned            : 5 + 1 without tone evidence
Label counts     :
  positive    : 3
  negative    : 2
  neutral     : 1
Documents        :
  #0 — positive   score +1.00 confidence 0.64 evidence: رائعة, ممتاز
  #1 — negative   score -0.75 confidence 0.64 evidence: سيئا, متأخرا
  #2 — positive   score +0.80 confidence 0.64 evidence: سعيد, متعاون
  #3 — negative   score -0.90 confidence 0.52 evidence: فشل
  #4 — neutral    score +0.00 confidence 0.00
  #5 — positive   score +0.90 confidence 0.52 evidence: شكرا
Recommendations  :
  - 1 document(s) carry no tone evidence — review them individually with analyze_sentiment().
  - Mixed-tone corpus — route documents by their label from label_counts, group same-tone documents with cluster(), or rank matches with search().
Summary          : Sentiment: 6 text(s) — dominant "positive" (3 doc(s)), mean score +0.17; 5 toned + 1 without tone evidence.
```

### `emotionsreport`

مشاعر المجموعة — الدلاء الثمانية (منذ 1.55.0).

```text
aranorm emotionsreport -f FILE [--json]
```

**المدخل.** ‏`--file/-f` بمستند واحد لكل سطر (إلزامي).

**المخرجات.** الوضع البشري يطبع عدد المستندات، والشعور المسيطر بعدده، ونقطة الفرز (فهرس المستند الأكثر شعورية)، وانقسام ذوي الدليل الشعوري/غير ذويه، ومجاميع الدلاء على مستوى المجموعة بالترتيب القانوني، وجدول الأحكام لكل مستند (الشعور المسيطر وعدد المطابقات والثقة وكلمات الدليل)، وقائمة التوصيات، والملخص من سطر واحد. ووضع JSON يطبع صدى نصوص الإدخال مع حمولة التقرير الكاملة. يمر عبر سطح `corpus_emotions()` من نداء واحد — لا انحراف. الملف المفقود يخرج بالكود 1 مع السبب على stderr؛ والسطور الفارغة تُتخطى.

```console
$ cat feedback.txt
نجاح رائع وممتاز وفرحة كبيرة بالفوز
تجربة جميلة وسعادة كبيرة بالمكان
مبروك على النجاح والحب يزدهر
حزن ودموع على الخسارة الكبيرة
ألم ووفاة في العائلة
الاجتماع يوم الاثنين في المكتب

$ aranorm emotionsreport -f feedback.txt
Documents        : 6
Dominant emotion : joy (3 doc(s))
Triage entry     : most emotional #0
Emotional        : 5 + 1 without emotion evidence
Emotion totals   :
  joy       : 7
  sadness   : 5
  anger     : 0
  fear      : 0
  surprise  : 0
  disgust   : 0
  trust     : 0
  hope      : 0
Documents        :
  #0 — joy        matches 4 confidence 1.00 evidence: نجاح, رائع, وممتاز, وفرحة
  #1 — joy        matches 2 confidence 1.00 evidence: جميلة, وسعادة
  #2 — joy        matches 1 confidence 1.00 evidence: النجاح
  #3 — sadness    matches 3 confidence 1.00 evidence: حزن, ودموع, الخسارة
  #4 — sadness    matches 2 confidence 1.00 evidence: ألم, ووفاة
  #5 — neutral    matches 0 confidence 0.00
Recommendations  :
  - 1 document(s) carry no emotion evidence — review them individually with analyze_emotions().
  - Mixed-emotion corpus — route documents by their verdict from verdict_counts, group same-emotion documents with cluster(), or rank matches with search().
Summary          : Emotions: 6 text(s) — dominant "joy" (3 doc(s)); 5 emotional + 1 without emotion evidence.
```

### `entitiesreport`

كيانات المجموعة (منذ 1.56.0).

```text
aranorm entitiesreport -f FILE [--json]
```

**المدخل.** `--file/-f` بمستند واحد لكل سطر (إلزامي).

**المخرج.** الوضع البشري يطبع عدد المستندات، النوع الكياني المسيطر بعدد إشاراته، نقطة الفرز (فهرس أغنى مستند)، انقسام ذوي الدليل/غير ذويه، مجاميع الأنواع على مستوى المجموعة بترتيب الأنواع القانوني، جدول الإشارات المراتب `(الشكل، النوع)` مع فهارس المستندات لكل مدخل، جدول المدعومة لكل مستند، قائمة التوصيات والملخص بسطر واحد. وضع JSON يصدى نصوص المدخل إلى جانب حمولة التقرير الكاملة. يمر عبر سطح النداء الواحد `corpus_entities()` — لا انحراف. الملف المفقود يخرج برمز 1 والسبب على stderr؛ والأسطر الفارغة تُتخطى.

```console
$ cat news.txt
اجتمع المدير أحمد محمود مع وفد المنظمة في القاهرة لمناقشة 10 مليون دولار دعم
أعلنت وزارة الصحة عن خطة طوارئ جديدة بالتعاون مع منظمة الصحة العالمية
زار الوفد القاهرة صباح أمس والتقى وزير الخارجية
استثمرت الشركة 5 مليون دولار في مشروع جديد بالدوحة
تواصل معنا على الرقم ٠٥٥٥١٢٣٤٥٦ لأي استفسار
الاجتماع الدوري يوم الاثنين القادم

$ aranorm entitiesreport -f news.txt
Documents        : 6
Dominant type    : location (3 mention(s))
Triage entry     : most entities #0
Evidenced        : 5 + 1 without entity evidence
Type totals      :
  person      : 1
  location    : 3
  organization: 2
  money       : 2
  date        : 0
  phone       : 1
Top entities     :
  القاهرة                        [location] x2 docs: [0, 2]
  أحمد محمود                     [person] x1 docs: [0]
  10 مليون دولار                 [money] x1 docs: [0]
  وزارة الصحة                    [organization] x1 docs: [1]
  منظمة الصحة العالمية           [organization] x1 docs: [1]
  5 مليون دولار                  [money] x1 docs: [3]
  الدوحة                         [location] x1 docs: [3]
  ٠٥٥٥١٢٣٤٥٦                    [phone] x1 docs: [4]
Documents        :
  #0 — 3 entity(ies): أحمد محمود [person], القاهرة [location], 10 مليون دولار [money]
  #1 — 2 entity(ies): وزارة الصحة [organization], منظمة الصحة العالمية [organization]
  #2 — 1 entity(ies): القاهرة [location]
  #3 — 2 entity(ies): 5 مليون دولار [money], الدوحة [location]
  #4 — 1 entity(ies): ٠٥٥٥١٢٣٤٥٦ [phone]
  #5 — 0 entity(ies)
Recommendations  :
  - 1 document(s) carry no entity evidence — review them individually with analyze_entities().
  - Mixed-type corpus — route documents by their type_counts, group same-theme documents with cluster(), or rank mentions with search().
Summary          : Entities: 6 text(s) — dominant type "location" (3 mention(s)); 5 with entities + 1 without entity evidence.
```

### `readabilityreport`

قراءة المجموعة (منذ 1.57.0).

```text
aranorm readabilityreport -f FILE [--json]
```

**المدخل.** `--file/-f` بمستند واحد لكل سطر (إلزامي).

**المخرج.** يطبع الوضع البشري عدد المستندات، تسمية الصعوبة المسيطرة بعدد مستنداتها، متوسط الدرجة على مستوى المجموعة مع انحرافه المعياري، نقطتا الفرز (فهرسا الأسهل/الأصعب)، انقسام ذوي الدليل/غير ذويه، مجاميع التسميات على مستوى المجموعة بترتيب التسميات القانوني، جدول الصعوبة لكل مستند، قائمة التوصيات والملخص بسطر واحد. ووضع JSON يصدى نصوص المدخل إلى جانب حمولة التقرير الكاملة. يمر عبر سطح النداء الواحد `corpus_readability()` — لا انحراف. الملف المفقود يخرج برمز 1 والسبب على stderr؛ والأسطر الفارغة تُتخطى.

```console
$ cat readers.txt
ذهب الطالب إلى المدرسة ورجع إلى البيت قبل الظهر.
أعلنت الوزارة عن خطة إصلاح شاملة تستهدف إعادة هيكلة القطاع بما يخدم التنمية المستدامة عبر سنوات قادمة.
...
سُئل الوزيرُ عن قرارِ المجلسِ الذي اعتُمد بالأمسَ فأجابَ بأن التنسيقَ يجري بين الجهاتِ المعنية كافةً لضمان التنفيذ.
سعيدة جداً بالنجاح اليوم.
الكتاب الكتاب الكتاب الكتاب الكتاب الكتاب الكتاب الكتاب.

$ aranorm readabilityreport -f readers.txt
Documents        : 6
Dominant label   : easy (2 doc(s))
Mean score       : 53.98 (std 27.67)
Triage entry     : easiest #5 / hardest #3
Evidenced        : 5 + 1 without readability evidence
Label totals     :
  very_easy   : 1
  easy        : 2
  moderate    : 2
  complex     : 0
  very_complex: 0
Documents        :
  #0 — 72.22 easy — 1 sentence(s) 9 word(s)
  #1 — 49.50 moderate — 1 sentence(s) 17 word(s)
  #2 — 0.00 unknown — 0 sentence(s) 0 word(s)
  #3 — 46.15 moderate — 1 sentence(s) 20 word(s)
  #4 — 70.50 easy — 1 sentence(s) 4 word(s)
  #5 — 85.50 very_easy — 1 sentence(s) 8 word(s)
Recommendations  :
  - 1 document(s) carry no readability evidence — review them individually with analyze_readability().
  - Mixed-difficulty corpus — route documents by their label_counts, group same-difficulty documents with cluster(), or rank sentences with search().
  - The corpus leans easy — ready for a broad audience; keep an eye on the hardest document (index 3).
Summary          : Readability: 6 text(s) — dominant label "easy" (2 doc(s)); mean score 53.98; 5 with readability evidence + 1 without.
```

### `dialectreport`

Corpus-wide dialect identification (since 1.58.0).

```text
aranorm dialectreport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required).

**Output.** Human mode prints the document count, the dominant variety label with its document count, the register split (MSA + dialectal), the assumed-MSA count (the no-marker default, not measured), the mean confidence, the most-confident document index, the evidenced/unevidenced split, the corpus-wide per-label totals in canonical label order, the per-document verdict table, the recommendation list and the one-line summary. JSON mode echoes the input texts alongside the full report payload. Routes through the `corpus_dialects()` one-call surface — zero drift. A missing file exits 1 with the reason on stderr; blank lines are skipped.

```console
$ cat texts.txt
إزاي الحال؟ عايز أروح السوق دلوقتي بس مش عارف الطريق
شخبارك؟ ابغى أروح السوق الحين
هذا نص فصيح واضح في اللغة العربية الفصحى والكتاب دليل العلم

بزاف ديال الشغل واش راك داير اليوم؟

$ aranorm dialectreport -f texts.txt
Documents        : 4
Dominant label   : EGY (1 doc(s))
Register split   : 1 MSA + 3 dialectal
Assumed MSA      : 0 (no-marker default, not measured)
Mean confidence  : 0.87
Triage entry     : most confident #0
Evidenced        : 4 + 0 without dialect evidence
Label totals     :
  EGY : 1
  GLF : 1
  LEV : 0
  IRQ : 0
  NOR : 1
  TUN : 0
  MSA : 1
  YEM : 0
  SDN : 0
  MTN : 0
Documents        :
  #0 — EGY 0.95
  #1 — GLF 0.95
  #2 — MSA 0.62 (MSA)
  #3 — NOR 0.95
Recommendations  :
  - Mixed-variety corpus — route documents by their label_counts, group same-variety documents with cluster(), or rank sentences with search().
  - The corpus leans EGY dialectal — run normalize() on the dialectal documents before feeding MSA-trained models.
  - The corpus mixes registers (1 MSA + 3 dialectal) — keep the two registers separate for MSA-trained models or route the dialectal documents through the pipeline's dialect_id stage.
Summary          : Dialects: 4 text(s) — dominant label "EGY" (1 doc(s)); 1 MSA + 3 dialectal; 4 with dialect evidence + 0 without.
```

### `stylereport`

تحليل سجل (أسلوب) المجموعة (منذ 1.59.0).

```text
aranorm stylereport -f FILE [--json]
```

**المدخل.** `--file/-f` بمستند واحد لكل سطر (إلزامي).

**المخرج.** يطبع الوضع البشري عدد المستندات والتسمية السجلية المسيطرة بعدد مستنداتها
وانقسام السجل (فصيح + عامي + مختلط) وعدد الرقمي المفترض (الافتراضي المحايد، غير مقيس)
ومتوسط المؤشر وفهرسي أكثر المستندات فصاحة وعامية وانقسام الموثق/غير الموثق ومجاميع
التسميات على مستوى المجموعة بالترتيب القانوني وجدول أحكام المستندات وقائمة التوصيات
والملخص من سطر واحد. ووضع JSON يعيد صدى نصوص الإدخال مع حمولة التقرير الكاملة. يمر عبر
سطح `corpus_style()` بالاستدعاء الواحد — لا انحراف. ملف مفقود يخرج برمز 1 والسبب على
stderr؛ والأسطر الفارغة تُتخطى.

```console
$ cat texts.txt
كي ننجز لذا نبني وبالتالي نستمر في تنفيذ التوصيات
يلا حبيبي شو الجديد ممتااااااز 😂🔥
لدي هنا خطة العمل والتي تنظم المهام لذا نبدأ بها صباح كل يوم
هذه رحلة طويلة جداً عبر البحار يعني مغامرة لا تنسى مع الأصدقاء
مرحبا

$ aranorm stylereport -f texts.txt
Documents        : 5
Dominant label   : formal (1 doc(s))
Register split   : 2 formal-side + 1 casual-side + 1 mixed
Assumed digital  : 1 (neutral-band default, not measured)
Mean index       : -0.08
Triage entry     : most formal #0 / most casual #1
Evidenced        : 4 + 1 without register evidence
Label totals     :
  formal      : 1
  semi_formal : 1
  informal    : 1
  mixed       : 1
  digital     : 0
Documents        :
  #0 — formal +0.15
  #1 — informal -0.59
  #2 — semi_formal +0.07
  #3 — mixed -0.03
  #4 — digital +0.00
Recommendations  :
  - 1 document(s) carry no register evidence (the engine's neutral digital default at index 0.0) — assumed, not measured; review them individually with style().
  - Mixed-register corpus — route documents by their label_counts, group same-register documents with cluster(), or rank sentences with search().
  - The corpus mixes registers (2 formal-side + 1 casual-side + 1 mixed) — keep the two registers separate for MSA-trained models or normalize the casual documents first.
  - Triangulate the register spread at document #0 (most formal, index +0.15) and #1 (most casual, index -0.59).
Summary          : Style: 5 text(s) — dominant label "formal" (1 doc(s)); 2 formal-side + 1 casual-side + 1 mixed; 4 with register evidence + 1 without.
```

### `keywordreport`

تحليل كلمات مفتاحية للمجموعة (منذ 1.60.0).

```text
aranorm keywordreport -f FILE [--json]
```

**المدخل.** `--file/-f` بمستند واحد لكل سطر (إلزامي).

**المخرج.** يطبع الوضع البشري عدد المستندات ومجموعي المفردات (المصطلحات المميزة والرموز المحتوى)
وعدد المصطلحات المشتركة (المصطلحات ذات مستندين فأكثر) ومتوسط التغطية وفهرسي أكثر المستندات
كثافة وأقلها وانقسام الموثق/غير الموثق وجدول المفردات المرتّب على مستوى المجموعة
`[مصطلح، التكرار الكلي، تكرار المستندات]` فوق المفاتيح القانونية للمحرك (الأشكال الملتحمة
تتشارك مصطلحاً واحداً) وجدول أحكام المستندات وقائمة التوصيات والملخص من سطر واحد. ووضع JSON
يعيد صدى نصوص الإدخال مع حمولة التقرير الكاملة. يمر عبر سطح `corpus_keywords()` بالاستدعاء
الواحد — لا انحراف. ملف مفقود يخرج برمز 1 والسبب على stderr؛ والأسطر الفارغة تُتخطى.

```console
$ cat corpus.txt
الطاقة الشمسية مصدر مهم للطاقة النظيفة
طاقة الرياح طاقة نظيفة ومتجددة
الطاقة المتجددة تطوير مهم للمستقبل
أهلاً يا صديقي شلونك اليوم

$ aranorm keywordreport -f corpus.txt
Documents        : 4
Vocabulary       : 12 distinct term(s), 19 content token(s)
Shared terms     : 4 across 2+ document(s)
Mean coverage    : 0.8083
Triage entry     : most dense #2 / least dense #3
Evidenced        : 4 + 0 without keyword evidence
Top corpus terms :
  الطاقة — total freq 5 in 3 doc(s)
  مهم — total freq 2 in 2 doc(s)
  النظيفة — total freq 2 in 2 doc(s)
  ومتجددة — total freq 2 in 2 doc(s)
  الشمسية — total freq 1 in 1 doc(s)
  مصدر — total freq 1 in 1 doc(s)
  الرياح — total freq 1 in 1 doc(s)
  تطوير — total freq 1 in 1 doc(s)
  للمستقبل — total freq 1 in 1 doc(s)
  أهلا — total freq 1 in 1 doc(s)
Documents        :
  #0 — 5 keyword(s), coverage 0.83 (الطاقة, الشمسية, النظيفة)
  #1 — 4 keyword(s), coverage 0.80 (طاقة, الرياح, نظيفة)
  #2 — 5 keyword(s), coverage 1.00 (الطاقة, المتجددة, تطوير)
  #3 — 3 keyword(s), coverage 0.60 (صديقي, شلونك, أهلا)
Recommendations  :
  - Thematically scattered corpus (12 distinct term(s), only 4 shared across 2+ documents) — group thematically-similar documents with cluster() before tagging.
  - The term "الطاقة" dominates the corpus (total frequency 5 across 3 document(s)) — inspect its contexts with search(texts, "الطاقة").
  - Triangulate keyword density at document #2 (most dense, coverage 1.00) and #3 (least dense, coverage 0.60).
Summary          : Keywords: 4 text(s) — 12 distinct term(s) (19 content token(s)), 4 shared across 2+ document(s); 4 with keyword evidence + 0 without.
```

### `complexityreport`

تحليل التعقيد الصرفي للمجموعة (منذ 1.61.0).

```text
aranorm complexityreport -f FILE [--json]
```

**المدخل.** `--file/-f` بمستند واحد لكل سطر (إلزامي).

**المخرج.** يطبع الوضع البشري عدد المستندات ومجاميع الأوسمة لكل وسم (`simple` / `moderate` /
`complex` بالترتيب القانوني) ومتوسط طول الكلمة فوق كل المستندات ومتوسط حصة الالتحام فوق ذوي
الدليل وفهرسي أكثر المستندات تعقيداً وأقلها وانقسام الموثق/غير الموثق وجدول أحكام المستندات
وقائمة التوصيات والملخص من سطر واحد. ووضع JSON يعيد صدى نصوص الإدخال مع حمولة التقرير
الكاملة. يمر عبر سطح `corpus_complexity()` بالاستدعاء الواحد — لا انحراف. ملف مفقود يخرج
برمز 1 والسبب على stderr؛ والأسطر الفارغة تُتخطى.

```console
$ cat texts.txt
الطاقة الشمسية مصدر مهم للطاقة النظيفة
طاقة الرياح طاقة نظيفة ومتجددة
الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات
مرحبا

$ aranorm complexityreport -f texts.txt
Documents        : 4
Labels           : simple 0 / moderate 1 / complex 3
Mean word length : 5.2062
Mean fused ratio : 0.3917
Triage entry     : most complex #0 / least complex #3
Evidenced        : 4 + 0 without complexity evidence
Documents        :
  #0 — complex, avg len 5.50, fused 0.67 (6 word(s))
  #1 — complex, avg len 5.20, fused 0.40 (5 word(s))
  #2 — complex, avg len 5.12, fused 0.50 (8 word(s))
  #3 — moderate, avg len 5.00, fused 0.00 (1 word(s))
Recommendations  :
  - Mixed-complexity corpus — route documents by their label_counts, group similar documents with cluster(), or rank sentences with search().
  - The corpus leans complex — simplify the densest documents first (start at index 0) or condense them with summarize().
Summary          : Complexity: 4 text(s) — dominant label "complex" (3 doc(s)); mean word length 5.21; 4 with complexity evidence + 0 without.
```

### `qualityreport`

تقييم الجودة للمجموعة (منذ 1.62.0).

```text
aranorm qualityreport -f FILE [--json]
```

**المدخل.** `--file/-f` بمستند واحد لكل سطر (إلزامي).

**المخرج.** يطبع الوضع البشري عدد المستندات ومجاميع النطاقات لكل نطاق (`excellent` / `good` / `fair` / `poor` بالترتيب القانوني) ومتوسط الدرجة فوق كل المستندات ومداها population وأضعف مكوّن وأقواه وفهرسَي أفضل المستندات وأسوأها والانقسام evidenced/unevidenced وجدول الأحكام لكل مستند وقائمة التوصيات والملخص السطري الواحد. ووضع JSON يصدى النصوص المدخلة بجانب حمولة التقرير الكاملة. يمر عبر سطح النداء الواحد `corpus_quality()` — بلا انحراف. الملف المفقود يخرج بـ1 مع السبب على stderr؛ والأسطر الفارغة تُتخطى.

```console
$ cat texts.txt
هذا نص عربي خالٍ من الأخطاء الإملائية، مكتوب بجُمل قصيرة واضحة ومرتبة.
الكتاب جميل والمحتوى مفيد للقارئ العربي.
ok hello world okay hello world fine hello world نص
...

$ aranorm qualityreport -f texts.txt
Documents        : 4
Bands            : excellent 0 / good 2 / fair 1 / poor 0
Mean score       : 79.9700
Score spread     : 4.4555
Components       : weakest diacritics / strongest spelling
Triage entry     : best #0 / worst #2
Evidenced        : 3 + 1 without quality evidence
Documents        :
  #0 — good, 85.40/100 (8 component(s))
  #1 — good, 80.17/100 (8 component(s))
  #2 — fair, 73.03/100 (8 component(s))
  #3 — good, 81.28/100 (8 component(s))
Recommendations  :
  - 1 document(s) carry no quality evidence — review them individually with quality().
  - Mixed-quality corpus — route documents by their label_counts, group same-band documents with cluster(), or rank sentences with search().
  - diacritics is the corpus' weakest quality component (mean 33.3333/100) — address it with the matching normalize() pass before downstream modeling.
Summary          : Quality: 4 text(s) — dominant band "good" (2 doc(s)); mean score 79.97; 3 with quality evidence + 1 without.
```

### `summaryreport`

التلخيص الاستخلاصي للمجموعة (منذ 1.63.0).

```text
aranorm summaryreport -f FILE [--json]
```

**المدخل.** `--file/-f` بمستند واحد لكل سطر (إلزامي؛ الأسطر الفارغة تُتخطى).

**المخرج.** يطبع الوضع البشري عدد المستندات والقص المجمّع (الجُمل المحفوظة من الإجمالي الأصلي مع ضغط المجموعة) ومتوسط الضغط مع مداه population ونقطتا الفرز الأكثر إسهاباً / الأكثر إيجازاً وأهم الكلمات المفاتيح المهيمنة وتقسيم الدليل وملخصاً لكل مستند (المحفوظ/الأصلي من الجمل، والضغط، ومعاينة الملخص، وأول 10 مستندات). وضع JSON يعيد حمولة `SummaryCorpusReport.to_dict()` كاملة زائد إعادة `"texts"`. يمر عبر سطح `corpus_summarize()` — صفر انحراف.

```console
$ cat texts.txt
العلم نور. يفتح العقل أبواب الفهم. والعمل ثمرة العلم. من جد وجد. ومن زرع حصد. النجاح يحتاج صبراً. الصبر مفتاح الفرج.
الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المستمرة على مر العصور. وتتقلص الأسواق وترتفع الأسعار. لكن الأمل يبقى راسخاً عند كثير من الباحثين.
مرحبا
...

$ aranorm summaryreport -f texts.txt
Documents        : 4
Aggregate cut    : kept 4 sentence(s) of 11 — compression 0.4130
Mean compression : 0.5952 (spread 0.2993)
Triage entry     : most verbose #0 / most succinct #2
Keywords         : أبواب, الأزمات, الأسواق, الاقتصاد, العالمي, العصور, العقل, العلم
Evidenced        : 3 + 1 without summarization evidence
Documents        :
  #0 — 2/7 sentence(s), compression 0.2857: العلم نور. يفتح العقل أبواب الفهم.
  #1 — 1/3 sentence(s), compression 0.5000: الاقتصاد العالمي يشهد تحولات جذرية في ظل الأزمات المستمرة عل
  #2 — 1/1 sentence(s), compression 1.0000: مرحبا
  #3 — 1/1 sentence(s), compression 0.0000: ...
Recommendations  :
  - 1 document(s) carry no summarization evidence — review them individually with summarize().
  - Document at index 0 is the most verbose (compression ratio 0.29) — the extractor discards most of it; trim or split it before downstream modeling.
Summary          : Summarization: 4 text(s) — 3 with summarization evidence + 1 without; aggregate compression 0.41; most verbose at index 0.
```

### `spellingreport`

التدقيق الإملائي للمجموعة (منذ 1.64.0).

```text
aranorm spellingreport -f FILE [--json]
```

**المدخل.** `--file/-f` بمستند واحد لكل سطر (إلزامي؛ الأسطر الفارغة تُتخطى).

**المخرج.** يطبع الوضع البشري عدد المستندات وحمل الأخطاء (إجمالي القضايا فوق إجمالي الكلمات مع معدل خطأ المجموعة) ومتوسط السلامة مع مداه population ونقطتا الفرز الأكثر عرضة للخطأ / الأنظف وأهم التصحيحات المهيمنة وتوزيع الفئات المجمّع وتقسيم الدليل وملخصاً لكل مستند (القضايا، والكلمات، ونسبة السلامة، ومعاينة النص المصحَّح، وأول 10 مستندات). وضع JSON يعيد حمولة `SpellingCorpusReport.to_dict()` كاملة زائد إعادة `"texts"`. يمر عبر سطح `corpus_spelling()` — صفر انحراف.

```console
$ cat texts.txt
بالزبط الاعلام مسئول مسئولية المشروع.
الاقتصاد يدفع التنمية والافراد يستفيدون.
انسان يتعلم من اخطائه علي مدار الرحله
...

$ aranorm spellingreport -f texts.txt
Documents        : 4
Error load       : 7 issue(s) over 17 word(s) — error rate 0.4118
Mean correct     : 0.5714 (spread 0.2650)
Triage entry     : most error prone #0 / cleanest #1
Corrections      : الاعلام->الإعلام, انسان->إنسان, بالزبط->بالضبط, علي->على, مسئول->مسؤول, مسئولية->مسؤولية, والافراد->والأفراد
Categories       : typo=3, waw=2, alef=1, hamza=1
Evidenced        : 3 + 1 without spelling evidence
Documents        :
  #0 — 4 issue(s) over 5 word(s), correct 0.20: بالضبط الإعلام مسؤول مسؤولية المشروع.
  #1 — 1 issue(s) over 5 word(s), correct 0.80: الاقتصاد يدفع التنمية والأفراد يستفيدون.
  #2 — 2 issue(s) over 7 word(s), correct 0.71: إنسان يتعلم من اخطائه على مدار الرحله
  #3 — 0 issue(s) over 0 word(s), correct 1.00: ...
Recommendations  :
  - 1 document(s) carry no spelling evidence — review them individually with analyze_spelling().
  - Document at index 0 is the most error prone (correct ratio 0.20) — more than half of its words carry a correction; run the spelling pass and keep its corrected_text before downstream modeling.
Summary          : Spelling: 4 text(s) — 3 with spelling evidence + 1 without; error rate 0.4118; most error prone at index 0.
```

### `fillersreport`

حشو المجموعة النصية (منذ 1.65.0).

```text
aranorm fillersreport -f FILE [--json]
```

**المدخل.** `--file/-f` بمستند واحد لكل سطر (إلزامي؛ الأسطر الفارغة تُتخطى).

**المخرج.** يطبع الوضع البشري عدد المستندات وحمل الضوضاء (إجمالي إصابات الحشو + إجمالي التكرارات فوق إجمالي الكلمات مع معدل ضوضاء المجموعة) ومتوسط الكثافتين مع مداهما population ونقطتا الفرز الأكثر حشواً / الأنظف وأهم الحشو المهيمن وأهم التكرارات المهيمنة وتوزيع التسميات المجمّع وتقسيم الدليل وملخصاً لكل مستند (الحشو، والتكرارات، والكلمات، والتسمية، والعنوان، وأول 10 مستندات). وضع JSON يعيد حمولة `FillerCorpusReport.to_dict()` كاملة زائد إعادة `"texts"`. يمر عبر سطح `corpus_fillers()` — صفر انحراف.

```console
$ cat texts.txt
في الحقيقة هذا الموضوع في الحقيقة ضعيف.
أعجبني الكتاب كثير كثير.
العلم نور والعمل ثمرة النجاح.
...

$ aranorm fillersreport -f texts.txt
Documents        : 4
Noise load       : 2 filler(s) + 1 repetition(s) over 16 token(s) — noise rate 0.1875
Mean densities   : filler 0.0952 (spread 0.1347) / repetition 0.0833 (spread 0.1179)
Triage entry     : most padded #0 / cleanest #2
Dominant fillers : في الحقيقة
Dominant reps    : كثير
Labels           : clean=1, repetitive=1, filler_heavy=1
Evidenced        : 3 + 1 without filler evidence
Documents        :
  #0 — 2 filler(s) + 0 repetition(s) over 7 token(s), filler_heavy: في الحقيقة
  #1 — 0 filler(s) + 1 repetition(s) over 4 token(s), repetitive: كثير
  #2 — 0 filler(s) + 0 repetition(s) over 5 token(s), clean: -
  #3 — 0 filler(s) + 0 repetition(s) over 0 token(s), clean: -
Recommendations  :
  - 1 document(s) carry no filler evidence — review them individually with fillers().
  - Document at index 0 is the most padded (noise density 0.29) — trim its filler phrases and defective repetitions first; its filler_spans and repetition_spans are the audit trail.
  - "في الحقيقة" appears 2 time(s) across the corpus — if the padding is systematic, trim it at the source before re-ingesting.
Summary          : Fillers: 4 text(s) — 3 with filler evidence + 1 without; noise rate 0.1875; most padded at index 0.
```

### `loansreport`

المفردات الدخيلة والمدافع اللاتينية للمجموعة (منذ 1.66.0).

```text
aranorm loansreport -f FILE [--json]
```

**المدخل.** `--file/-f` بمستند واحد لكل سطر (إلزامي؛ الأسطر الفارغة تُتخطى).

**المخرج.** يطبع الوضع البشري عدد المستندات والحمل الأجنبي (إجمالي إصابات المعرّبة + إجمالي المدافع اللاتينية فوق إجمالي الكلمات مع حمل المجموعة الأجنبي) ومتوسط النسبتين مع مداهما population ونقطتا الفرز الأكثر دخيلة / الأنقى وأهم المعرّبات المهيمنة وأهم المدافع اللاتينية المهيمنة وتوزيع التسميات المجمّع وتقسيم الدليل وملخصاً لكل مستند (المعرّبات، والمدافع، والكلمات، والتسمية، والعنوان، وأول 10 مستندات). وضع JSON يعيد حمولة `LoanwordCorpusReport.to_dict()` كاملة زائد إعادة `"texts"`. يمر عبر سطح `corpus_loanwords()` — صفر انحراف.

```console
$ cat texts.txt
اتصل بي على التليفون وأرسل الإيميل.
العلم نور والعمل ثمرة النجاح.
زوروا موقعنا على https://example.com مباشرة.

$ aranorm loansreport -f texts.txt
Documents        : 3
Foreign load     : 2 loan(s) + 2 Latin fragment(s) over 18 token(s) — foreign load 0.2222
Mean densities   : loanword 0.1111 (spread 0.1571) / Latin 0.0952 (spread 0.1347)
Triage entry     : most foreign #0 / purest #1
Dominant loans   : ايميل, تليفون
Dominant Latin   : example.com, https
Labels           : pure_arabic=1, loanwords=1, mixed=1
Evidenced        : 3 + 0 without foreign-vocabulary evidence
Documents        :
  #0 — 2 loan(s) + 0 Latin fragment(s) over 6 token(s), loanwords: التليفون
  #1 — 0 loan(s) + 0 Latin fragment(s) over 5 token(s), pure_arabic: -
  #2 — 0 loan(s) + 2 Latin fragment(s) over 7 token(s), mixed: https
Recommendations  :
  - Document at index 0 is the most foreign-laden (foreign density 0.33) — review its Arabicised loanwords and Latin fragments first; its spans are the audit trail.
Summary          : Loanwords: 3 text(s) — 3 with foreign-vocabulary evidence + 0 without; foreign load 0.2222; most foreign at index 0.
```

### `rootsreport`

الاشتقاق الجذري على مستوى المجموعة (منذ 1.67.0).

```text
aranorm rootsreport -f FILE [--json]
```

**المدخل.** `--file/-f` بمستند واحد لكل سطر (إلزامي؛ والأسطر الفارغة تُتخطى).

**المخرجات.** الوضع المقروء يطبع عدد المستندات، وملمس الاشتقاق (جذور متميزة فوق
الكلمات المفحوصة مع متوسط التنوع للمجموعة)، ومتوسطي الجذور الفريدة والهاباكس لكل
مستند مع مداها population، ونقطتي فرز الأغنى/الأكثر قالبية، وأول الجذور المهيمنة
مع عدّادات حدوثها، وتوزيع التسميات المجمّع، والانقسام الصادق، وملخصاً لكل مستند
(الجذور الفريدة، الكلمات المفحوصة، التنوع، التسمية، العنوان، أول 10 مستندات).
وضع JSON يعيد حمولة `RootCorpusReport.to_dict()` الكاملة مع صدى `"texts"`.
يمر عبر سطح `corpus_roots()` — صفر انحراف.

```console
$ cat texts.txt
يكتب الكاتب كتاباً ويقرأ القارئ قراءة
العلم نور والعمل ثمرة النجاح.
المدرسة نظيفة والحديقة واسعة

$ aranorm rootsreport -f texts.txt
Documents        : 3
Derivation texture: 11 distinct root(s) over 15 examined token(s) — mean diversity 0.9283
Mean per document : unique roots 3.6667 (spread 1.2472) / hapax 0.9167 (spread 0.1179)
Triage entry      : richest #1 / most repetitive #0
Dominant roots    : كتب x2, ابا x1, اسع x1, ثمر x1, جاح x1, درس x1, علم x1, عمل x1
Labels            : root_rich=3
Evidenced         : 3 + 0 without root-derivation evidence
Documents        :
  #0 — 4 unique root(s) over 6 examined token(s), diversity 0.7850, root_rich: كتب
  #1 — 5 unique root(s) over 5 examined token(s), diversity 1.0000, root_rich: علم
  #2 — 2 unique root(s) over 4 examined token(s), diversity 1.0000, root_rich: درس
Recommendations  :
  - Document at index 1 is the most root-rich (diversity 1.00) — the corpus' literary breadth lives there; its top root is the entry point.
  - Root "كتب" drives 2 occurrence(s) across 1 document(s) — inspect whether the derivational family is intended or a phrasing habit.
  - The corpus leans root-rich (mean diversity 0.9283) — treat the derivation texture as publication-grade; keep the per-document verdicts for audit.
Summary          : Roots: 3 text(s) — 3 with root-derivation evidence + 0 without; 11 distinct roots; mean diversity 0.9283; richest at index 1.
```

### `idiomsreport`

التعابير الثابتة على مستوى المجموعة (منذ 1.67.0).

```text
aranorm idiomsreport -f FILE [--json]
```

**المدخل.** `--file/-f` بمستند واحد لكل سطر (إلزامي؛ والأسطر الفارغة تُتخطى).

**المخرجات.** الوضع المقروء يطبع عدد المستندات، والحمل الاصطلاحي (إجمالي التعابير
الثابتة فوق المستندات الحاملة مع المتوسط ومداه population)، ونقطتي فرز الأكثر
تعبيراً/الأمسح، وأول التعابير المهيمنة، وتوزيع الفئات المجمّع، والانقسام الصادق،
وملخصاً لكل مستند (عدّ التعابير، الفئات، العنوان، أول 10 مستندات). وضع JSON يعيد
حمولة `IdiomCorpusReport.to_dict()` الكاملة مع صدى `"texts"`. يمر عبر سطح
`corpus_idioms()` — صفر انحراف.

```console
$ cat texts.txt
إن شاء الله سافر غداً على أي حال
العلم نور والعمل ثمرة النجاح.
إن شاء الله يوفقهم في النهاية

$ aranorm idiomsreport -f texts.txt
Documents        : 3
Idiom load       : 4 fixed expression(s) over 2 document(s) — mean 1.3333 (spread 0.9428)
Triage entry     : most idiomatic #0 / plainest #1
Dominant idioms  : إن شاء الله, على أي حال, في النهاية
Categories       : دعاء=2, استدراك=1, زمن=1
Evidenced        : 3 + 0 without idiom evidence
Documents        :
  #0 — 2 idiom(s), categories: دعاء, استدراك: إن شاء الله
  #1 — 0 idiom(s), categories: -: -
  #2 — 2 idiom(s), categories: دعاء, زمن: إن شاء الله
Recommendations  :
  - "إن شاء الله" appears 2 time(s) across the corpus — if the fixed expression is boilerplate, decide an editorial policy (keep for tone, or normalize at the source) before re-ingesting.
  - The corpus leans on دعاء expressions (2 occurrence(s)) — route the register audit there first.
Summary          : Idioms: 3 text(s) — 3 with idiom evidence + 0 without; 4 fixed expression(s) over 2 document(s); most idiomatic at index 0.
```

### `datesreport`

التغطية الزمنية على مستوى المجموعة (منذ 1.68.0).

```text
aranorm datesreport -f FILE [--json]
```

**المدخل.** `--file/-f` بمستند واحد لكل سطر (إلزامي؛ والأسطر الفارغة تُتخطى).

**المخرجات.** الوضع المقروء يطبع عدد المستندات، والحمل التقويمي (إجمالي
التواريخ فوق المستندات الحاملة مع المتوسط ومداه population)، ونافذة التغطية
(`earliest_year`–`latest_year`)، ونقطتي فرز الأكثر تأريخاً/الأقل تأريخاً،
والسنوات المهيمنة بعدّادات حدوثها، وتوزيع التقويمات المجمّع (gregorian/
hijri/numeric)، والانقسام الصادق، وملخصاً لكل مستند (عدد التواريخ، التقويمات،
العنوان، أول 10 مستندات). ووضع JSON يعيد حِمل `DateCorpusReport.to_dict()`
الكامل مع صدى `"texts"`. ويمر الأمر عبر سطح النداء الواحد `corpus_dates()`
— صفر انحراف.

```console
$ cat texts.txt
غادر يوم 15/3/2024 إلى الرياض، وعاد في 20 مارس 2024 بعد أسبوع.
العلم نور والعمل ثمرة النجاح.
بدايةً في 1445/9/10 هـ تُفتح التسجيلات، وتنتهي في 30 أبريل 2024.

$ aranorm datesreport -f texts.txt
Documents        : 3
Date load        : 4 date(s) over 2 document(s) — mean 1.3333 (spread 0.9428)
Coverage window  : 1445–2024
Triage entry     : most dated #0 / least dated #1
Dominant years   : 2024 (×3), 1445 (×1)
Calendars        : gregorian=2, numeric=2
Evidenced        : 3 + 0 without date evidence
Documents        :
  #0 — 2 date(s), calendars: gregorian, numeric: 15/3/2024
  #1 — 0 date(s), calendars: -: -
  #2 — 2 date(s), calendars: gregorian, numeric: 1445/9/10
Recommendations  :
  - The corpus leans on gregorian dates (2 occurrence(s)) — route the calendar audit there first.
  - Year 2024 appears 3 time(s) across the corpus — if the coverage is retrospective, decide a temporal-scope policy before re-ingesting.
Summary          : Dates: 3 text(s) — 3 with date evidence + 0 without; 4 date(s) over 2 document(s); coverage window 1445–2024; most dated at index 0.
```

### `figuratereport`

الصور البلاغية على مستوى المجموعة (منذ 1.68.0).

```text
aranorm figuratereport -f FILE [--json]
```

**المدخل.** `--file/-f` بمستند واحد لكل سطر (إلزامي؛ والأسطر الفارغة تُتخطى).

**المخرجات.** الوضع المقروء يطبع عدد المستندات، والحمل البلاغي (إجمالي الصور
فوق المستندات الحاملة مع متوسط المؤشر ومداه population)، ونقطتي فرز الأكثر
بلاغة/الأكثر تجريداً، وتوزيع أنواع الصور المجمّع (simile/takrir/taraduf/
tibaq)، وتوزيع التسميات بالترتيب الثرائي الثابت (plain/moderate/rich)،
والانقسام الصادق، وملخصاً لكل مستند (المؤشر، التسمية، الصور، العنوان، أول
10 مستندات). ووضع JSON يعيد حِمل `FigurativeCorpusReport.to_dict()` الكامل
مع صدى `"texts"`. ويمر الأمر عبر سطح النداء الواحد `corpus_figurative()`
— صفر انحراف.

```console
$ cat texts.txt
كالسهم ينطلق الصبر عناد البعوض والعلم نور والجهل ظلام
العلم نور والعمل ثمرة النجاح.
البيت منزل واسع وطريق السبل قريب قرب الحديقة.
الكريم كريم كريم، نعم الكريم كريم في كل حال

$ aranorm figuratereport -f texts.txt
Documents        : 4
Figure load      : 4 figure(s) over 3 document(s) — mean index 0.1575 (spread 0.1121)
Triage entry     : most figurative #0 / most literal #1
Figure types     : simile=1, takrir=1, taraduf=1, tibaq=1
Labels           : plain=1, moderate=3
Evidenced        : 4 + 0 without figure evidence
Documents        :
  #0 — index 0.3150 (moderate), figures: tashbih, tibaq: tashbih
  #1 — index 0.0000 (plain), figures: -: -
  #2 — index 0.1400 (moderate), figures: taraduf: taraduf
  #3 — index 0.1750 (moderate), figures: takrir: takrir
Recommendations  :
  - The corpus leans on simile (1 occurrence(s)) — route the style audit there first.
Summary          : Figurative: 4 text(s) — 4 with figure evidence + 0 without; 4 figure(s) over 3 document(s); mean figure index 0.1575; most figurative at index 0.
```

### `numbersreport`

Corpus-wide quantification (since 1.69.0).

```text
aranorm numbersreport -f FILE [--json]
```

**Input.** `--file/-f` with one document per line (required; blank lines skipped).

**Output.** Human mode prints the document count, the number load (total
counted numbers over the documents that carry any, with the mean number
count and its population spread), the length-weighted corpus density over
the total words, the most-quantified / least-quantified triage entry
points, the dominant span-backed numeric expressions ranked by corpus-wide
occurrence, the aggregated category distribution (western_digits/
arabic_indic_digits/written/percentage/currency/time_expression/ordinal),
the evidenced split and a per-document digest (number count, density,
numeral-system mix, headline, first 10 documents). JSON mode returns the
full `NumbersCorpusReport.to_dict()` payload plus a `"texts"` echo. Routes
through the `corpus_numbers()` one-call surface — zero drift.

```console
$ cat texts.txt
في عام 2023 بلغ عدد السكان 10 ملايين بنسبة 25%.
العلم نور والعمل ثمرة النجاح.
بلغت الميزانية ٢٥٠ ألف ريال في ٢٠٢٤.

$ aranorm numbersreport -f texts.txt
Documents        : 3
Number load      : 7 number(s) over 2 document(s) — mean 2.3333 (spread 2.0548)
Corpus density   : 0.4118 over 17 word(s)
Triage entry     : most quantified #0 / least quantified #1
Dominant numbers : '10' (x1), '2023' (x1), '25' (x1), '25%' (x1), 'ألف ريال' (x1), '٢٠٢٤' (x1), '٢٥٠' (x1)
Categories       : western_digits=3, arabic_indic_digits=2, written=2, currency=1, percentage=1
Evidenced        : 3 + 0 without number evidence
Documents        :
  #0 — 5 number(s), density 0.7143 (single): 2023
  #1 — 0 number(s), density 0.0000 (single): -
  #2 — 2 number(s), density 0.4000 (single): ٢٥٠
Recommendations  :
  - Document at index 0 is the most quantified (5 number(s)) — route it to the fact-check / data review first: its numeric spans carry the offsets.
  - The corpus leans on western_digits expressions (3 occurrence(s)) — route the numeric audit there first.
Summary          : Numbers: 3 text(s) — 3 with number evidence + 0 without; 7 number(s) over 2 document(s); corpus density 0.4118; most quantified at index 0.
```

### `pronounsreport`

الضمائر المتصلة للمجموعة (منذ 1.70.0).

```text
aranorm pronounsreport -f FILE [--json]
```

**المدخل.** `--file/-f` بمستند واحد لكل سطر (إلزامي؛ تُتخطى الفارغة).

**المخرج.** يطبع الوضع البشري عدد المستندات والحمل الضميري (إجمالي الضمائر
المتصلة فوق المستندات الحاملة مع متوسط النسبة ومداها population)، والكثافة
المجموعاتية المرجّحة بالطول فوق إجمالي الكلمات، ونقطتا الفرز الأكثر غنى
بالضمائر / الأقل غنى، والصيغ المتصلة المهيمنة بترتيب الحدوث على مستوى
المجموعة، وتوزيع الأدوار المجمّع (مفردات المحرّك النحوية)، وعدّ المستندات
الغنية بالضمائر عند نسبة ≥ 0.15، والانقسام الصادق، وملخصاً لكل مستند
(عدّ الضمائر، النسبة، حالة الغنى، الصيغة الرأسية، أول 10 مستندات). ووضع JSON
يعيد حمولة `PronounsCorpusReport.to_dict()` كاملة مع صدى `"texts"`. يمر عبر
سطح النداء الواحد `corpus_pronouns()` — صفر انحراف.

```console
$ cat corpus.txt
كتب الطالب مقالته وذكر كتابهم.
العلم نور والعمل ثمرة النجاح.
قالت المعلمة لطلابها إن عملهم ممتاز.

$ aranorm pronounsreport -f corpus.txt
Documents        : 3
Pronoun load     : 4 attached pronoun(s) over 2 document(s) — mean ratio 0.2444 (spread 0.1750)
Corpus density   : 0.2500 over 16 word(s)
Triage entry     : most pronoun-rich #0 / least pronoun-rich #1
Dominant forms   : 'هم' (x2), 'ه' (x1), 'ها' (x1)
Roles            : ضمير الغائبين الجمع المتصل=2, ضمير الغائب المفرد المتصل=1, ضمير الغائبة المفردة المتصل=1
Pronoun-rich     : 2 document(s) at ratio >= 0.15
Evidenced        : 3 + 0 without pronoun evidence
Documents        :
  #0 — 2 attached pronoun(s), ratio 0.4000 (pronoun-rich): مقالته
  #1 — 0 attached pronoun(s), ratio 0.0000 (-): -
  #2 — 2 attached pronoun(s), ratio 0.3333 (pronoun-rich): لطلابها
Recommendations  :
  - The corpus leans on 'ضمير الغائبين الجمع المتصل' (2 occurrence(s)) — route the voice / point-of-view audit there first.
  - The attached form 'هم' occurs 2 time(s) across the corpus — if it is a recurring voice marker, decide an editorial policy before re-ingesting.
  - 2 document(s) read pronoun-rich (ratio >= 0.15) — check audience fit and readability before publication.
Summary          : Pronouns: 3 text(s) — 3 with pronoun evidence + 0 without; 4 attached pronoun(s) over 2 document(s); mean ratio 0.2444; most pronoun-rich at index 0.
```

### `quotreport`

الاقتباسات والخطاب المباشر للمجموعة (منذ 1.72.0).

```text
aranorm quotreport -f FILE [--json]
```

**المدخل.** `--file/-f` بمستند واحد لكل سطر (إلزامي؛ تُتخطى الفارغة).

**المخرج.** يطبع الوضع البشري عدد المستندات والحمل الاقتباسي (إجمالي
بيئات الاقتباس فوق المستندات الحاملة مع متوسط النسبة ومداها
population)، ومزيج الوسوم، وجدول العلامات المهيمنة، وجدول الاقتباسات
المتكررة، ونقطتا الفرز، وعدّ الثقيلين الاقتباس عند نسبة ≥ 0.5، وتدقيق
العلامات غير المغلقة، والانقسام الصادق ذوي الدليل/بلا دليل، وقائمة
المستندات مع عناوينها، والتوصيات الحتمية. ويعيد وضع JSON حمولة
`QuotationCorpusReport.to_dict()` الكاملة زائد `texts` المرتدة. يمر عبر
سطح `corpus_quotations()` ذي النداء الواحد — صفر انحراف.

```console
$ cat corpus.txt
قال المدير: «سنحقق النمو المستهدف هذا العام» أمام المجلس.
صرح المتحدث: "العمل ركيزة التقدم" في المؤتمر.
العلم نور والعمل ثمرة النجاح.

$ aranorm quotreport -f corpus.txt
Documents        : 3
Quote load       : 2 quotation environment(s) over 2 document(s) — mean ratio 0.3280 (spread 0.2377)
Label mix        : partially_quoted=1, plain=1, quoted=1
Conventions      : angle_quotes (x1), standard_quotes (x1)
Recurring quotes : '"العمل ركيزة التقدم"' (x1), '«سنحقق النمو المستهدف هذا العام»' (x1)
Triage entry     : most quoted #0 / least quoted #2
Quote-heavy      : 1 document(s) at ratio >= 0.5
Partial marks    : 0 document(s) carrying 0 unclosed mark(s)
Evidenced        : 3 + 0 without quotation evidence
Documents        :
  #0 — 1 quotation environment(s), ratio 0.5556 (quoted): «سنحقق النمو المستهدف هذا العام»
  #1 — 1 quotation environment(s), ratio 0.4286 (-): "العمل ركيزة التقدم"
  #2 — 0 quotation environment(s), ratio 0.0000 (-): -
Recommendations  :
  - Document at index 0 is the most quoted (quotation ratio 0.5556, 1 quotation environment(s)) — route it to the dialogue / sourcing review first: verify its spans with quotation().
Summary          : Quotations: 3 text(s) — 3 with quotation evidence + 0 without; 2 quotation environment(s) over 2 document(s); mean ratio 0.3280; most quoted at index 0.
```

### `ngrams`


العبارات المحتوية المتكررة (منذ 1.47.0).

```text
aranorm ngrams [text?] [-f FILE] [--n N] [--top-n N] [--raw] [--json]
```

**المدخل.** وسيط نص أو `--file` أو stdin.

**المخرج.** يطبع الوضع البشري عدد الرموز وإجماليَي الثنائيات المحفوظة/الفريدة
وحالة فلتر الوقف وجدول الأعلى مرتباً بالرتبة. ووضع JSON يعيد حمولة
‏`NGramResult.to_dict()` الكاملة. ‏`--raw` يُبقي نوافذ كلمات الوظيفة (العرض
الخام). يمر عبر سطح `ngrams()` بالاستدعاء الواحد — لا انحراف.

```console
$ aranorm ngrams "تعد الطاقة الشمسية من أهم مصادر الطاقة النظيفة. وتنمو مشاريع الطاقة الشمسية بسرعة. لأن الطاقة الشمسية متوفرة طول العام."
Tokens           : 19
N-grams kept     : 13
Unique n-grams   : 11
Stop-word filter : on

Top n-grams:
  #1   الطاقه الشمسيه               x3    (23.08%)
  #2   تعد الطاقه                   x1    (7.69%)
  #3   اهم مصادر                    x1    (7.69%)
  ...
```

### `collocations`

أزواج الكلمات المتجاورة الدالة إحصائياً مرتّبة بـPMI (منذ 1.47.0).

```text
aranorm collocations [text?] [-f FILE] [--top-n N] [--min-count N] [--keep-stopwords] [--json]
```

**المخرج.** يطبع الوضع البشري عدد الرموز والأزواج المُعتبرة/الفريدة والعدد
الأدنى وجدول PMI. والافتراض `--min-count 2` — مرّر `--min-count 1` في النصوص
القصيرة. ‏`--keep-stopwords` يعطّل فلتر أزواج الوقف. يمر عبر سطح
‏`collocations()` — لا انحراف.

```console
$ aranorm collocations "تعد الطاقة الشمسية من أهم مصادر الطاقة النظيفة. وتنمو مشاريع الطاقة الشمسية بسرعة. لأن الطاقة الشمسية متوفرة طول العام."
Tokens           : 19
Pairs considered : 13
Unique pairs     : 11
Min count        : 2

Top collocations (PMI-ranked):
  #1   الطاقه الشمسيه               x3    pmi=1.9376
```

### `concordance`

أسطر الكلمة في سياقها (KWIC) بإزاحات محرفية (منذ 1.47.0).

```text
aranorm concordance [text?] KEYWORD [-f FILE] [--width N] [--max-lines N] [--json]
```

**المدخل.** وسيط نص (أو `--file`/stdin) زائد كلمة مفتاحية إلزامية.
المطابقة كلمة-كاملة على المفتاح القانوني — غير حساسة للتشكيل (`العِلْم`
تجد `العلم`)، بلا اشتقاق (`علماء` ليست مطابقة).

**المخرج.** يطبع الوضع البشري الكلمة والمفتاح المطابق وعدد المطابقات وإجمالي
الرموز وسطر `@offset … left ⟦keyword⟧ right …` لكل وقوع. ووضع JSON يعيد
حمولة `ConcordanceResult.to_dict()` الكاملة. يمر عبر سطح `concordance()` —
لا انحراف.

```console
$ aranorm concordance "تعد الطاقة الشمسية من أهم مصادر الطاقة النظيفة. وتنمو مشاريع الطاقة الشمسية بسرعة كبيرة." الطاقة
Keyword          : الطاقة
Matched key      : الطاقه
Matches          : 3
Tokens           : 14
  @4      … تعد ⟦الطاقة⟧ الشمسية من أهم مصادر الطاقة …
  @32     … الطاقة الشمسية من أهم مصادر ⟦الطاقة⟧ النظيفة وتنمو مشاريع الطاقة الشمسية …
  @61     … مصادر الطاقة النظيفة وتنمو مشاريع ⟦الطاقة⟧ الشمسية بسرعة كبيرة …
```

### `profile`

تقرير تحليلي بالجملة على مستوى المدونة — تدقيق المدونة بأمر واحد.

```text
aranorm profile -f FILE [--json]
```

**الإدخال.** `--file` إلزامي، مستند واحد في كل سطر.

**المخرجات.** يطبع الوضع البشري إجماليات النصوص/الرموز/المحارف، ومتوسط درجة
الجودة، والتنوع المعجمي للمدونة، والكلمات الفريدة، ومتوسط المقروئية، وإجماليات
مشكلات الإملاء، وتوزيعات نطاقات الجودة واللغة/اللهجة، وأبرز مشكلات الإملاء،
وتوصيات قابلة للتنفيذ. ويعيد وضع JSON كائن التقرير الكامل.

```console
$ aranorm profile -f corpus.txt --json > corpus-report.json
```

---

## إدارة خط المعالجة

### `describe`

وصف إعدادات خط المعالجة لإعداد مسبق معين.

```text
aranorm describe [--preset {light,standard,deep,social_media}] [--json]
```

**المخرجات.** يطبع الوضع البشري صنف خط المعالجة، وإصدار المخطط (Schema)،
والإعداد المسبق، وبصمة الإعدادات (Config fingerprint). ويطبع وضع JSON وصف
الإعدادات المرقَّم بالإصدار كاملاً (بمفاتيح مرتبة) — سلسلة المُعالجات،
والخيارات، والبصمات.

```console
$ aranorm describe --preset deep
Pipeline: ArabicNormalizationPipeline
Schema version: 1
Preset: deep
Config fingerprint: eaadcfcf680c1e0f…
```

### `explain`

عرض تتبّع ماذا فعل التطبيع معالجاً بمعالج على مُدخل حقيقي (قبل/بعد) (منذ
1.24.0). تعيد إعادة التشغيل تنفيذ المعالجات نفسها بالترتيب نفسه الذي ينفّذه
الخط، ونصها النهائي مطابق بايتياً ببايت لمخرج `aranorm normalize` لنفس
الـ preset — وهي مساواة يؤكدها مجموعة الاختبارات.

```text
aranorm explain [TEXT] [--file/-f FILE] [--preset PRESET] [--changed-only] [--json]
```

**الخيارات.** `--preset` يختار الـ preset (`light` أو `standard` الافتراضي
أو `deep` أو `social_media`)؛ `--changed-only` يطبع المعالجات التي عدّلت
النص فقط؛ `--json` يطبع الحمولة الكاملة: `input_text`، `preset`,
`final_text`، `dialect`، `dialect_confidence`، `total_step_count`,
`changed_step_count`، `steps` (كائن لكل معالج يحوي `stage` و`name` و
`changed` و`before` و`after` و`summary`)، `msa_text`، `coda_text`,
`stop_words_summary`.

**رموز الخروج.** `0` نجاح · `1` ملف غير مقروء أو خطأ تشغيل · `2` لم يُقدّم
نص إدخال.

```console
$ aranorm explain "مَرْحَبًا  بالعالم" --changed-only
Preset : standard
Steps  : 15 total, 2 changed
Dialect: MSA
  [cleaner.normalize_whitespace] changed (edited region: -1 chars, +0 chars (length 18 -> 17))
      before: مَرْحَبًا  بالعالم
      after : مَرْحَبًا بالعالم
  [normalizer.normalize_diacritics] changed (edited region: -7 chars, +3 chars (length 17 -> 13))
      before: مَرْحَبًا بالعالم
      after : مرحبا بالعالم
Final  : مرحبا بالعالم
```

ودون `--changed-only` يسرد التتبّع كل خطوة (المعدِّلة وغير المعدِّلة) بترتيب
التنفيذ. الدليل الكامل: [explain.md](explain.md).

### `plugins`

اكتشاف ملحقات المُعالجات (Plugins) من أطراف ثالثة عبر نقاط الإدخال (Entry
points) في بايثون.

```text
aranorm plugins [--group GROUP] [--strict] [--json]
```

**الخيارات**

| العلم | الافتراضي | الوصف |
|------|---------|-------------|
| `--group` | `aranorm.processors` | مجموعة نقاط الإدخال المراد فحصها. |
| `--strict` | off | الفشل (برمز خروج غير صفري) عند أول خطأ في تحميل ملحق أو ازدواج. |

**المخرجات.** يطبع الوضع البشري المجموعة، وحالة `ok`/`degraded`، وأسماء
المُعالجات المكتشفة، وأي إخفاقات لكل ملحق. ويطبع وضع JSON تقرير الاكتشاف
الكامل مع `schema_version`.

```console
$ aranorm plugins
Plugin group : aranorm.processors
Status       : ok
Discovered   : <none>
```

### `spec export`

تصدير مستند `PipelineSpec` قابل للنقل بصيغة JSON من إعداد مسبق أو ملف إعدادات.

```text
aranorm spec export [--config PATH] [--preset PRESET] [--metadata-json JSON]
                    [-o OUTPUT] [--json]
```

**الخيارات**

| العلم | الافتراضي | الوصف |
|------|---------|-------------|
| `--config PATH` | — | ملف إعدادات خط المعالجة بصيغة JSON/YAML. |
| `--preset {light,standard,deep,social_media}` | `standard` | الإعداد المسبق المستخدم عند حذف `--config`. |
| `--metadata-json JSON` | — | كائن JSON يُخزَّن حرفياً كبيانات وصفية غير تشغيلية (JSON غير صالح يعطي رمز خروج `1`). |
| `-o, --output FILE` | stdout | كتابة المواصفة إلى ملف. بدونه تُطبع JSON المواصفة إلى stdout. |
| `--json` | off | بعد الكتابة مع `-o`، طباعة مغلّف نتيجة JSON (محتوى المواصفة مع `valid: true`). |

```console
$ aranorm spec export --preset social_media -o spec.json
Wrote PipelineSpec to spec.json

$ aranorm spec export --preset light --metadata-json '{"team": "nlp"}'
```

يُثبِّت المستند المُصدَّر الإعدادات الكاملة مع بصمة الإعدادات، بحيث يمكن
موازنة المواصفة (Spec) ومراجعتها وتثبيتها في نظام التحكم بالإصدارات.

### `spec validate`

التحقق من صلاحية ملف `PipelineSpec` بصيغة JSON موجود.

```text
aranorm spec validate <file> [--json]
```

**الإدخال.** مسار ملف المواصفة وسيطة موضعية إلزامية.

**المخرجات.** يطبع الوضع البشري `Valid PipelineSpec` وإصدار المخطط وبصمة
الإعدادات. ويطبع وضع JSON المواصفة الكاملة مع `valid: true`. الملفات غير
الصالحة أو غير القابلة للقراءة تطبع `Error: invalid PipelineSpec: …` وتخرج
برمز `1`.

```console
$ aranorm spec validate spec.json
Valid PipelineSpec: spec.json
Schema version: 1
Config fingerprint: 63ab7fbab77b8f0f…
```

### `spec run`

تشغيل التطبيع من ملف `PipelineSpec` JSON موجود — الخطوة الأخيرة في دورة الحياة
القابلة للنقل `export → validate → run` (منذ 1.22.0).

```text
aranorm spec run <file> [text] [--text-file FILE] [--json]
```

**الإدخال.** مسار ملف المواصفة وسيطة موضعية إلزامية، ثم النص المطلوب تطبيعه
إما وسيطة موضعية أو عبر `--text-file` أو من stdin عندما لا يُعطى أيٌّ منهما.

**المخرجات.** يطبع الوضع البشري النص المطبع فقط (مناسبٌ للأنابيب). ويطبع وضع
JSON مغلّفاً يتضمن `ok` وكتلة `spec` (الملف، جيل بيئة التشغيل، بصمة الإعدادات)
وكتلة `result` (الأصل، المطبع، اللهجة، ثقة اللهجة). مواصفة مفقودة أو غير قابلة
للقراءة تخرج برمز `1`، وغياب النص يخرج برمز `2`.

```console
$ aranorm spec export --preset standard -o spec.json
$ aranorm spec run spec.json "شلونك حبيبي؟"
شلونك حبيبي?

$ aranorm spec run spec.json "أنا سعيد جداً اليوم" --json
{
  "ok": true,
  "result": {
    "dialect": "MSA",
    "dialect_confidence": 0.4,
    "normalized": "انا سعيد جدا اليوم",
    "original": "أنا سعيد جداً اليوم"
  },
  "spec": {
    "config_fingerprint": "e5144fa23504f33e7cc430627ba0ac536ba70e8690787250a19763d51628b3ed",
    "file": "spec.json",
    "generation": 1
  }
}
```

لأن بيئة التشغيل تعيد تحميل بصمة المواصفة قبل المعالجة، فالمخرجات قابلة للتكرار
عبر الأجهزة: الملف نفسه والنص نفسه يعطيان النص المطبع نفسه والبصمة نفسها.

### `snapshot save`

حفظ لقطة (Snapshot) لإعدادات خط المعالجة (الإعدادات + ترتيب المراحل +
الإصدار) في ملف JSON.

```text
aranorm snapshot save -o OUTPUT [--preset PRESET] [--json]
```

**الخيارات.** `-o, --output FILE` (إلزامي) — ملف JSON للقطة؛
`--preset` (الافتراضي `standard`)؛ `--json` — طباعة JSON اللقطة بعد الحفظ.

```console
$ aranorm snapshot save -o snap.json --preset deep
Saved pipeline snapshot to snap.json
AraNorm version: 1.35.0
Preset: deep
```

تسجّل اللقطة إصدار المخطط، وإصدار AraNorm، والإعدادات المحلولة، وترتيب مراحل
خط المعالجة — كل ما يلزم لإعادة إنتاج التشغيل لاحقاً.

### `snapshot restore`

استعادة (قراءة والتحقق من) ملف لقطة.

```text
aranorm snapshot restore -i INPUT [--json]
```

**الخيارات.** `-i, --input FILE` (إلزامي) — ملف JSON للقطة؛
`--json` — طباعة اللقطة ككائن JSON.

```console
$ aranorm snapshot restore -i snap.json
Snapshot     : snap.json
AraNorm      : 1.35.0
Preset       : deep
Schema       : 1
```

يطبع الوضع البشري أيضاً ترتيب المراحل المخزَّن وأي بيانات وصفية للقطة.

---

## جلسات المعالجة المتدفقة

تُطبِّع جلسات المعالجة المتدفقة (Streaming) ملف إدخال سطرياً إلى مخرجات JSONL
مع **نقطة تفتيش (Checkpoint) دائمة** تنجو من الانهيارات وتستطيع الاستئناف من
النقطة التي توقفت عندها تماماً.

### `stream run` / `stream resume`

بدء جلسة جديدة قابلة للاستئناف، أو استئناف جلسة قائمة من نقطة تفتيشها. يأخذ
الأمران الفرعيان الوسائط نفسها تماماً:

```text
aranorm stream run     --source PATH --output PATH --checkpoint PATH [OPTIONS]
aranorm stream resume  --source PATH --output PATH --checkpoint PATH [OPTIONS]
```

**خيارات `run` / `resume`**

| العلم | الافتراضي | الوصف |
|------|---------|-------------|
| `--source PATH` (إلزامي) | — | ملف إدخال بترميز UTF-8، عنصر نصي واحد في كل سطر. |
| `--output PATH` (إلزامي) | — | ملف مخرجات JSONL، يُلحَق بأمان عند الاستئناف. |
| `--checkpoint PATH` (إلزامي) | — | ملف JSON لنقطة التفتيش الدائمة. |
| `--preset {light,standard,deep,social_media}` | `standard` | إعداد التطبيع المسبق. |
| `--batch-size N` | `32` | عدد المدخلات المعالجة لكل كتابة لنقطة التفتيش. |
| `--workers N` | `1` | عدد العمليات العاملة. |
| `--lock` | off | اقتناء قفل استشاري محلي لثلاثية المصدر/المخرجات/نقطة التفتيش، ما يمنع التشغيلات المتزامنة. |
| `--max-input-bytes N` | `1073741824` | رفض ملفات المصدر الأكبر من هذا الحجم (1 GiB افتراضياً). |
| `--json` | off | طباعة تقرير الجلسة بصيغة JSON. |

**سير عمل الجلسة**

```text
                 ┌──────────────┐
   input.jsonl ─▶│  stream run  │──▶ output.jsonl (JSONL, appended)
                 └──────┬───────┘
                        │ writes after every batch
                        ▼
                 ┌──────────────┐     ┌────────────────┐
                 │ checkpoint   │────▶│ stream status  │ (inspect progress)
                 │ next_index … │     └────────────────┘
                 └──────┬───────┘
                        │ crash / Ctrl+C (exit 130)
                        ▼
                 ┌────────────────┐
                 │ stream resume  │──▶ continues from next_index, no duplicates
                 └────────────────┘
```

**المخرجات.** يطبع الوضع البشري نوع الجلسة (Processed/Resumed)، ومسارات
المصدر والمخرجات ونقطة التفتيش، وعدد العناصر المعالجة، والفهرس التالي، وعلامة
الاكتمال، وما إذا كان التشغيل قد أُلغي. ويعيد وضع JSON
`{"ok": true, "report": {...}}`.

```console
$ aranorm stream run --source input.jsonl --output out.jsonl --checkpoint ckpt.json --workers 4
Processed streaming session
Source     : input.jsonl
Output     : out.jsonl
Checkpoint : ckpt.json
Processed  : 12500
Next index : 12500
Completed  : yes

$ aranorm stream status --checkpoint ckpt.json
Checkpoint : ckpt.json
Source     : input.jsonl
Output     : out.jsonl
Next index : 12500
Processed  : 12500
Completed  : yes
```

يستأنف `stream resume` من `next_index` الخاصة بنقطة التفتيش — أسطر المخرجات
المكتوبة سابقاً لا تُكرَّر أبداً. نقطة التفتيش أو المصدر المتغيّر أو التالف
يفشل برسالة `Error: streaming session failed: …` ورمز خروج `1`.

### `stream status`

فحص نقطة تفتيش دون تشغيل أي شيء:

```text
aranorm stream status --checkpoint PATH [--json]
```

**الخيارات.** `--checkpoint PATH` (إلزامي) — ملف JSON لنقطة التفتيش.

**المخرجات.** يطبع الوضع البشري مسار نقطة التفتيش، ومسارَي المصدر والمخرجات
المسجَّلين، والفهرس التالي المطلوب معالجته، وعدد المدخلات المعالجة، وهل اكتملت
الجلسة. ويعيد وضع JSON كائن نقطة التفتيش الكامل (بمفاتيح مرتبة).

---

## خادم HTTP

### `serve`

تشغيل خدمة تطبيع HTTP اختيارية مبنية على المكتبة القياسية وحدها.

```text
aranorm serve [--host HOST] [--port PORT] [--config PATH] [--spec PATH]
              [--preset PRESET] [--max-body-bytes N] [--reload-interval SEC]
              [--streaming-enabled] [--streaming-root PATH]
```

**الخيارات**

| العلم | الافتراضي | الوصف |
|------|---------|-------------|
| `--host` | `127.0.0.1` | عنوان الربط. أبقِه على المضيف المحلي ما لم تضع أمامه وكيلًا عكسياً (Reverse proxy). |
| `--port` | `8765` | منفذ الربط. |
| `--config PATH` | — | ملف إعدادات خط المعالجة بصيغة JSON/YAML. لا يجتمع مع `--spec`. |
| `--spec PATH` | — | ملف `PipelineSpec` بصيغة JSON تم التحقق من صلاحيته (مثلاً ناتج `spec export`). |
| `--preset {light,standard,deep,social_media}` | `standard` | الإعداد المسبق المستخدم عندما لا يُعطى `--config` ولا `--spec`. |
| `--max-body-bytes N` | `2000000` | الحد الأقصى لحجم متن طلب JSON (2 ميغابايت). المتن الأكبر من ذلك يُرفَض. |
| `--reload-interval SEC` | `0.0` | استطلاع `--config` لكشف التغييرات كل N ثانية مع إعادة التحميل الحي (Hot reload)؛ معطَّل افتراضياً. |
| `--streaming-enabled` | off | تفعيل نقطة النهاية `POST /v1/stream` للملفات المحلية (خيار يجب تفعيله صراحة). |
| `--streaming-root PATH` | — | حصر مسارات `/v1/stream` في هذا الدليل المحلي الموجود (يتطلب `--streaming-enabled`؛ المسارات خارجها تعطي HTTP 403). |

**السلوك.** يطبع الخادم `AraNorm server listening on http://HOST:PORT` إلى
**stderr** ثم يستمر في الخدمة حتى يُقاطَع (Ctrl+C ينتج رمز خروج `130`). جميع
الاستجابات JSON مع الترويستين `Content-Type: application/json; charset=utf-8`
و`Cache-Control: no-store`. تستخدم الأخطاء المغلّف
`{"schema_version": 1, "error": {"code": "…", "message": "…"}}`.

**نقاط النهاية**

| الطريقة والمسار | الغرض | متن الطلب | استجابة النجاح |
|---------------|---------|--------------|------------------|
| `GET /health/live` | فحص الحياة (Liveness) | — | `{"schema_version": 1, "status": "live"}` |
| `GET /health/ready` | فحص الجاهزية (Readiness) | — | كائن الصحة (`503` عند عدم الجاهزية) |
| `GET /v1/describe` | وصف خط المعالجة | — | كائن الوصف في زمن التشغيل |
| `POST /v1/normalize` | تطبيع نص واحد | `{"text": "…"}` | `{"schema_version": 1, "result": {…}}` |
| `POST /v1/batch` | تطبيع نصوص متعددة | `{"texts": ["…"], "batch_size": 32, "workers": 1}` | `{"schema_version": 1, "count": N, "results": [ … ]}` |
| `POST /v1/stream` | بدء/استئناف جلسة معالجة متدفقة على ملفات الخادم المحلية (يتطلب `--streaming-enabled`) | `{"source_path": "…", "output_path": "…", "checkpoint_path": "…", "resume": true, "batch_size": 32, "workers": 1, "max_input_bytes": 1073741824}` | `{"schema_version": 1, "report": {…}}` |

**أمثلة**

بدء الخادم مع مواصفة وحدّ حجم متن 10 ميغابايت:

```console
$ aranorm serve --spec spec.json --port 9000 --max-body-bytes 10000000
AraNorm server listening on http://127.0.0.1:9000
```

فحوص الصحة ووصف خط المعالجة:

```console
$ curl -s http://127.0.0.1:8765/health/live
{"schema_version":1,"status":"live"}

$ curl -s http://127.0.0.1:8765/v1/describe | jq .
```

تطبيع نص واحد:

```console
$ curl -s -X POST http://127.0.0.1:8765/v1/normalize \
       -H 'Content-Type: application/json' \
       -d '{"text": "شلونـك اليوم؟"}'
{"schema_version":1,"result":{"normalized_text":"شلونك اليوم؟", …}}
```

تطبيع دفعة:

```console
$ curl -s -X POST http://127.0.0.1:8765/v1/batch \
       -H 'Content-Type: application/json' \
       -d '{"texts": ["أهلا وسهلا", "صباح الخير"], "batch_size": 16, "workers": 2}'
```

---

## الصرف (الـ Lemmatization والـ Stemming)

> **ملاحظة:** هذه أوامر `lemmatize` و `stem` — القسم الكامل في
> [الـ Lemmatization والـ Stemming](lemmatization-stemming.md).

### `lemmatize`

يُرجِّع الكلمات العربية — كل صيغة مشتقة تنهار إلى lemma القاموسية.
الخلفيات: `builtin` (الافتراضي، صفر تبعيات)، و `alma` / `sinatools`
(معجم Qabas — `pip install aranorm[sinatools]`)، و `camel` (CAMeL Tools —
`pip install aranorm[camel]`)، و `farasa` (من QCRI —
`pip install aranorm[farasa]`).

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

$ aranorm lemmatize "نص من ملف" --file input.txt
$ echo "يكتبون" | aranorm lemmatize
$ aranorm lemmatize --list-backends
builtin    installed
alma       not installed
camel      not installed
farasa     installed
```

*(كل المخرجات منفَّذة)*. الوسيط المفرد يُعامل ككلمة واحدة؛ والوسيط متعدد
الكلمات (أو `--file` أو stdin) يُرجِّع كل كلمة.

### `stem`

يُقطِّع الكلمات العربية قطعاً خفيفاً — ينزع الأواسيق واللواحق دون تحليل
صرفي. الخلفيات: `builtin` (الافتراضي)، و `tashaphyne`
(`pip install aranorm[tashaphyne]`)، و `arlstem` / `arlstem2` (NLTK —
`pip install aranorm[arlstem]`)، و `farasa`
(`pip install aranorm[farasa]`).

```console
$ aranorm stem "المدارس"
مدارس

$ aranorm stem "يكتبون الدروس بانتظام"
يكتب دروس انتظام

$ aranorm stem "يكتبون المدارس" --backend tashaphyne --detail
يكتبون -> كتب  [tashaphyne]  root=كتب  prefix='ي' suffix='ون'
المدارس -> مدارس  [tashaphyne]  root=درس  prefix='الم' suffix=''

$ aranorm stem "يكتبون" --backend arlstem
يكتب

$ aranorm stem --list-backends
builtin    installed
tashaphyne installed
arlstem    installed
arlstem2   installed
farasa     installed
```

*(المخرجات منفَّذة؛ وأعلام `--list-backends` و `--detail` تعكس بيئة
الإصدار — أعلام `tashaphyne`/`arlstem`/`arlstem2`/`farasa` تعتمد على
ما ثبّته)*. يطبع `--detail` جدولاً لكل كلمة مع الجذر والأاسيقة واللاحقة
متى أبلغت عنها الخلفية (وTashaphyne تفعل).

---

## المعلومات والإصدار

### `info`

طباعة إصدار المكتبة وإحصاءات سجل كلمات الوقف.

```text
aranorm info [--json]
```

**المخرجات.** يطبع الوضع البشري `AraNorm v…` يليه حجم كل قائمة كلمات وقف.
ويعيد وضع JSON القيمة `{"version": …, "stop_words": {…}}`.

```console
$ aranorm info
AraNorm v1.35.0

Stop-words registry:
  arabizi             :    22
  egy                 :   102
  ...
  total_universal     :  2295
```

### `version`

طباعة إصدار الحزمة.

```text
aranorm version [--json]
```

**المخرجات.** يطبع الوضع البشري `aranorm 1.35.0`. ويطبع وضع JSON كائناً
مضغوطاً بمفاتيح مرتبة:

```console
$ aranorm version --json
{"package": "aranorm", "schema_version": "1", "version": "1.35.0"}
```

### `capabilities`

طباعة بيان القدرات المقروء آلياً للمكتبة المثبتة — نداء واحد يصف المجموعة
الكاملة لأدوات الذكاء الاصطناعي والتكاملات واكتشاف القدرات (منذ 1.22.0).

```text
aranorm capabilities [--json]
```

**المخرجات.** يطبع الوضع البشري كتلة ملخصة (الإصدار، الرخصة، رابط PyPI،
الأعداد) تليها كل أوامر CLI وكل دالة تحليل فورية مع وصف من سطر واحد. ويطبع
وضع JSON البيان الكامل: `library` (الإصدار، الرخصة، الروابط)، `counts`،
`cli` (63 ملخصاً منقّياً للأوامر)، `one_shot_analysis` (33 مدخلاً)،
`pipeline_stages` (6)، `presets` (4)، `lemmatization` / `stemming` /
`transliteration` (توافر الـ backends وحجم مخطط Buckwalter)، `exceptions`،
و`ai` (مؤشرات إلى `llms.txt` و`llms-full.txt` ودليل الذكاء الاصطناعي).


```

البيان حتمي (بلا طوابع زمنية) ومُصدَّر عبر `manifest_schema_version`؛ وعلى
المستهلكين تقبل المفاتيح المجهولة. ومن بايثون: `aranorm.capabilities()`
ثم `manifest.to_dict()`.

---

## وصفات عملية

وصفات عملية للصدفة (Shell) تجمع بين الأوامر أعلاه.

### 1. خط معالجة لتنظيف وسائل التواصل

مرّر المنشورات مختلطة الكتابة عبر الكشف، ثم طبّع تطبيعاً صارماً وأسقط كلمات
الوقف اللهجية:

```console
$ aranorm detect "wa9fa m3ak ya akhi 💪"          # → arabizi
$ cat posts.txt \
    | aranorm normalize --preset social_media --clean-emojis \
                        --stop-words --sw-scope dialect_aware \
                        -o clean_posts.txt
```

### 2. تدقيق جودة المدونة

تقرير واحد للمدونة مع فحص معمّق لكل مستند:

```console
$ aranorm profile -f corpus.txt --json > corpus_report.json
$ aranorm corpus -f corpus.txt --top-n 25 > top_words.txt
$ aranorm quality -f worst_doc.txt          # full-content mode, per document
```

### 3. دفعة JSONL مع الاستئناف

المدونات الضخمة تنال جلسة معالجة متدفقة مقاومة للأعطال بدلاً من دفعة عادية:

```console
$ aranorm stream run --source corpus.jsonl --output normalized.jsonl \
                     --checkpoint ckpt.json --workers 4 --lock
# …interrupted? resume with identical arguments:
$ aranorm stream resume --source corpus.jsonl --output normalized.jsonl \
                        --checkpoint ckpt.json --workers 4 --lock
$ aranorm stream status --checkpoint ckpt.json --json | jq .report.next_index
```

### 4. تحليل مشاعر ملف

يقيّم الوضع السطري كل تعليق (ترتيب المصفوفة يطابق ترتيب أسطر الإدخال)،
ويستخرج `jq` التعليقات السلبية مع أرقام أسطرها:

```console
$ aranorm sentiment -f comments.txt --json \
    | jq -r 'to_entries[] | select(.value.label == "negative") | "line \(.key+1): \(.value.score)"'
```

### 5. استخراج الكيانات إلى JSON

استخرج الكيانات من مقال وأبقِ الأشخاص فقط:

```console
$ aranorm entities -f article.txt --json > entities.json
$ jq '[.entities[] | select(.entity_type == "person") | .text]' entities.json
```

### 6. مشاركة خط المعالجة كمواصفة ثم تقديمه كخدمة

جمّد إعدادات مضبوطة بدقة، وتحقق من صلاحيتها، ثم شغّلها كخدمة:

```console
$ aranorm spec export --preset deep --metadata-json '{"team": "search"}' -o spec.json
$ aranorm spec validate spec.json
$ aranorm serve --spec spec.json --port 8765
```

---

## إكمال الصدفة

لا تُشحن واجهة سطر الأوامر (CLI) إكمالاً خاصاً بها، لكن لأن كل أمر هو مجرد اسم
أمر فرعي بسيط، يكفي إكمال bash خفيف. أضف هذا إلى `~/.bashrc`:

```bash
_aranorm_completions() {
  local commands="analyze anaphora batch batchreport buckwalter capabilities chunk cluster coherence collocations compare complexity complexityreport concordance contrast corpus dates datesreport dedupe describe detect diagnose dialect dialectreport diff emotions emotionsreport entities entitiesreport explain extract figurate figuratereport numbersreport pronounsreport fillers fillersreport loansreport rootsreport idiomsreport freqprofile idioms info keywordreport keywords lemmatize loans ngrams normalize numbers overlap plugins profile pronouns quality qualityreport quotation readability readabilityreport redact report rhythm roots rquestions search sentences sentiment sentimentreport serve similar snapshot spec spelling spellingreport stem stopwords stream style stylereport summarize summaryreport textprofile timeline tokenize topics topicsreport quotreport version wordplay"
  local cur="${COMP_WORDS[COMP_CWORD]}"
  if [ "$COMP_CWORD" -eq 1 ]; then
    COMPREPLY=( $(compgen -W "$commands" -- "$cur") )
  else
    COMPREPLY=( $(compgen -f -- "$cur") )   # fall back to filename completion
  fi
}
complete -F _aranorm_completions aranorm
```

يمكن لمستخدمي Zsh الحصول على التأثير نفسه بتنفيذ
`autoload -Uz bashcompinit && bashcompinit` قبل تحميل المقتطف.

---

**انظر أيضاً** — [مستودع GitHub](https://github.com/Alqudimi/AraNorm) ·
[حزمة PyPI](https://pypi.org/project/aranorm/) ·
واجهة المكتبة البرمجية والإعدادات المسبقة: راجع ملف `README.md` الخاص بالمشروع.
