# اللهجات والتقنين — دليل شامل

> **النسخة الإنجليزية:** [Dialects & Codafication Guide — اللهجات والتقنين](../dialects.md)

العربيةُ الواقعية ليست لغةً واحدة: فتغريدة من القاهرة، ورسالة واتساب من الرياض، ومقالٌ إخباري تتشارك الحروف لكنها لا تتشارك المعجم. تتعامل AraNorm الإصدار v1.22.0 مع اللهجات بوصفها اهتمامًا من الدرجة الأولى عبر ثلاث قدرات متناسقة وخالية من التبعيات — **تحديد اللهجة (dialect identification)** (أيُّ تنوعٍ هذا؟)، و**التقنين (codafication)** (تحويل الصياغة اللهجية باتجاه الفصحى أو نحو إملاء متسق على نمط CODA)، و**كلمات وقف واعية باللهجات** — إضافة إلى ترقيات نماذج اختيارية عبر CAMeL Tools وTransformers.

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig

pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="deep", dialect_target="msa"))
result = pipeline.process("شلونك يا خوي وايد زين دلوقتي")

result.dialect             # "GLF" — detected dialect label
result.dialect_confidence  # 0.95
result.normalized_text     # dialect preserved by the base pipeline
result.msa_text            # "كيف حالك يا خوي كثير جيد الآن" — dialect → MSA
```

## لماذا تهم معالجة اللهجات

معظم موارد معالجة اللغات الطبيعية العربية — المدونات اللغوية (corpora)، والمجذِّعات (stemmers)، ونماذج الموضوعات، والترجمة الآلية — مبنية على الفصحى المعاصرة (MSA). أما معظم *مستخدمي* العربية فيكتبون بتنوع إقليمي: فالمصرية تهيمن على السينما ووسائل التواصل، والخليجية والشامية تقودان مجتمعات ضخمة على الإنترنت، والنص المغاربي كثيرًا ما يخلط اصطلاحات التهجئة الفرنسية. وإليك العواقب المترتبة على خط تطبيع (normalization pipeline) ما:

- **عدم تطابق المعجم (vocabulary mismatch)** — `وايد` («جداً»، خليجية)، و`كتير` (شامية/مصرية)، و`بزاف` (مغاربية)، و`برشا` (تونسية) كلها تعني كثير. قوائم كلمات الوقف ومستخرجات الكلمات المفتاحية المضبوطة على الفصحى تفوّتها بالكامل.
- **الانحراف الإملائي (orthographic drift)** — الكتابة اللهجية تُسقط الهمزات (`اكتر` → أكثر)، وتدمج الكلمات (`انشاءالله` → إن شاء الله)، وتستخدم حروفًا غير قياسية (گ وچ في النسخ الصوتي الخليجي/العراقي لصوتَي g/ch).
- **متانة النماذج اللاحقة (downstream robustness)** — تتدهور أنظمة البحث والتصنيف والترجمة الآلية حين تتسرب الكلمات اللهجية دون معالجة؛ والتطبيع العدواني أكثر من اللازم نحو الفصحى يدمّر الإشارة ذاتها التي تحدد منطقة المتحدث.

## اللهجات المدعومة

تتبع رموز اللهجات مخطط CAMeL Tools (رموز بأحرف كبيرة على نمط ISO). يعرّف `ALL_DIALECT_LABELS` في `aranorm/stages/dialect_id.py` عشرة رموز؛ وتأتي الطريقة الاستدلالية (heuristic) المدمجة بمؤشرات لغوية (markers) لكل واحد منها.

| الرمز | التنوع | المنطقة / الدول | مؤشرات التحديد | قائمة كلمات الوقف | قواعد التحويل لهجة→فصحى |
|------|---------|--------------------|-----------:|----------------|---------------------:|
| `EGY` | المصرية | مصر | 33 | ✅ `egy.txt` (102 كلمة) | 73 |
| `GLF` | الخليجية | السعودية، الإمارات، الكويت، البحرين، قطر، عُمان | 25 | ✅ `glf.txt` (67 كلمة) | 47 |
| `LEV` | الشامية | سوريا، لبنان، فلسطين، الأردن | 25 | ✅ `lev.txt` (51 كلمة) | 45 |
| `IRQ` | العراقية | العراق | 14 | ✅ `irq.txt` (43 كلمة) | 31 |
| `NOR` | شمال أفريقيا | الجزائر، ليبيا، المغرب | 18 | ✅ `nor.txt` (46 كلمة) | 35 |
| `TUN` | التونسية | تونس | 16 | ✅ `tun.txt` (48 كلمة) | 30 |
| `YEM` | اليمنية | اليمن | 12 | ✅ `yem.txt` (40 كلمة) | 16 |
| `MSA` | الفصحى المعاصرة | عموم العالم العربي (فصحى) | 21 | ✅ `msa.txt` (715 كلمة) | 15 |
| `SDN` | السودانية | السودان | 19 | ⚠️ `sdn.txt` مرفق لكنه **غير مربوط** بسجل كلمات الوقف | — |
| `MTN` | الموريتانية | موريتانيا | 8 | — | — |

ملاحظات على الجدول:

- **أعداد كلمات الوقف** مأخوذة من `aranorm info` (السجل في `aranorm/core/stop_words_registry.py` لا يربط بالملفات سوى EGY وGLF وLEV وIRQ وNOR وTUN وYEM). انظر [كلمات الوقف](stopwords.md).
- **أعداد قواعد التحويل** هي المدخلات الخاصة بكل لهجة في `data/dialect_mappings.json` — 292 إجمالًا (EGY 73 + GLF 47 + LEV 45 + IRQ 31 + NOR 35 + TUN 30 + YEM 16 + MSA 15). يمكن *تحديد* هوية SDN وMTN لكن لا قواعد تحويل مرفقة لهما؛ من أجل معالجة موثوقة للسودانية/الموريتانية، قيّد `supported_dialects` أو استخدم الواجهة الخلفية CAMeL.

> **تلميح:** مؤشرات `MTN` قليلة عمدًا (`دوبا`، `اشنو`، `آشكو`…). من أجل دقة تتجاوز 90 % على بيانات على نمط MADAR بالرموز العشرة، ثبّت الواجهة الخلفية الاختيارية: `pip install "aranorm[camel]"`.

## تحديد اللهجة تلقائيًا

يصنّف `DialectIdentifier` (في `aranorm/stages/dialect_id.py`) نصًا ويعيد صنف بيانات (dataclass) غير قابل للتغيير من النوع `DialectIdentification`:

```python
from aranorm.stages.dialect_id import DialectIdentifier

identifier = DialectIdentifier()
result = identifier.identify("شلونك يا صاحبي شخبارك وايد زين")

result.dialect_label      # "GLF"
result.confidence_score   # 0.95
result.is_msa             # False
result.dialect            # "GLF" — backward-compatible alias for dialect_label
```

### كيف تعمل الطريقة الاستدلالية

المسار الافتراضي هو مُقيِّم درجات قائم على **المؤشرات اللغوية الموزونة (weighted lexical markers)** — حتمي وخالٍ من التبعيات:

1. لكل لهجة جدول مؤشرات من أزواج `(marker, weight)` بأوزان من 1 إلى 3. فالمؤشرات عالية الوزن مميّزات قوية (مثل `دلوقتي` → 3 للـ EGY، و`وايد` → 3 للـ GLF)؛ أما مؤشرات الوزن 1 (`مش`، `بس`، `هذا`) فشائعة لكنها أضعف.
2. لا تُحتسب المؤشرات إلا حين تشغل **رمزًا (token) كاملًا**. يستخدم المطابِق تأكيدات حدود بالحروف العربية (`(?<![\u0621-\u064A])marker(?![\u0621-\u064A])`)، فتكسب `شلونك` درجة مؤشر `شلونك` لكنها لا تحسب المؤشرَ الأقصر `شلون` مرتين. والفراغات داخل المؤشرات متعددة الكلمات (`ما أدري`، `يعطيك العافية`، `علاوة على ذلك`) تطابق أي متتالية فراغات.
3. درجة كل لهجة هي `Σ (weight × marker occurrences)`. تفوز اللهجة صاحبة الدرجة الأعلى.
4. **درجة الثقة (confidence)** تكافئ الدرجة المطلقة والفارق عن الوصيف معًا:

   `confidence = min(0.95, 0.55 + gap × 0.05 + top_score × 0.02)`

   حيث `gap` هي درجة الفائز مطروحًا منها درجة المركز الثاني (الدرجة الكاملة حين لا تطابق إلا لهجة واحدة). درجة الثقة سقفها 0.95 وأرضيتها 0.55 كلما أصاب أي مؤشر.

```python
identifier.identify("شلونك")
# ("GLF", 0.66) — شلونك is a GLF-3 marker but also an IRQ-2 marker → small gap

identifier.identify("شلونك شخبارك وايد زين الحين")
# ("GLF", 0.95) — five GLF markers, no competition
```

### حالات التراجع (fallbacks) والحالات الحدية

| المدخل | النتيجة | السبب |
|-------|--------|-----|
| نص فارغ أو غير عربي | `("UNK", 0.0, False)` | لا أحرف عربية → لا شيء لحساب درجاته |
| نص عربي **صفرُ** إصابات مؤشرات | `("MSA", 0.40, True)` | الافتراض المحافظ: العربية الخالية من المؤشرات تُفترض فصحى |
| مؤشرات خطاب فصيح (`الذي`، `وبالتالي`، `علاوة على ذلك`…) | `("MSA", ~0.62, True)` | للفصحى جدول مؤشراتها الخاص |
| جمل مختلطة بين الفصحى واللهجة | اللهجة تفوز غالبًا | الكلمات اللهجية وحدها تحمل المؤشرات الإقليمية؛ مثلًا `"أعتقد أن الوضع دلوقتي أصبح أفضل"` → `EGY` بدرجة 0.71 (مؤشر الفصحى `أن` ينافس؛ وعبر خط المعالجة الكامل يزيل تطبيع الهمزة هذا المؤشر فترتفع درجة الثقة إلى 0.76) |

علامة `is_msa` هي ببساطة `label == "MSA"` — قيمة منطقية سريعة لتوجيه النصوص الفصيحة بعيدًا عن التقنين كليًا.

### تقييد مجموعة اللهجات المرشحة

مرّر `supported_dialects` لحساب درجات الرموز التي تتوقعها فقط. تُتجاهل مؤشرات اللهجات خارج النطاق، وهو ما يحدّ درجة الثقة على النص داخل النطاق:

```python
from aranorm.stages.dialect_id import DialectIdentifier

egy_only = DialectIdentifier(supported_dialects=["EGY"])
egy_only.identify("إزاي حالك يا باشا دلوقتي")   # ("EGY", 0.95, False)
egy_only.identify("شلونك وايد زين")             # ("MSA", 0.40, True) — GLF out of scope
```

> **تلميح:** يطبّق مُنشئ خط المعالجة هذا تلقائيًا: إذ يُمرَّر `PipelineConfig(supported_dialects=["EGY"])` إلى `DialectIdentifier` الداخلي الخاص بخط المعالجة.

## تحليل العمق اللهجي

بينما يجيب `DialectIdentifier` عن سؤال «أي *رمز* لهجة هذا؟»، يجيب `aranorm.utils.dialect_depth` عن سؤال «ما مدى *عمق* لهجية هذا النص، ومن أي منطقة؟» إذ يحسب درجات أربع مناطق كبرى — `gulf` و`levant` و`egyptian` و`maghrebi` — بحسب **كثافة المؤشرات (marker density)** (إصابات المؤشرات لكل كلمة عربية) ويعيد ملفًّا شخصيًا بدلًا من رمز قاطع:

```python
from aranorm.utils.dialect_depth import analyze_dialect, DialectAnalyzer

result = analyze_dialect("شنو دابا، بزاف مزيان ياك")

result.dominant_region    # "maghrebi"
result.region_scores      # {"gulf": 0.0, "levant": 0.0, "egyptian": 0.0, "maghrebi": 1.0}
result.region_hits        # {"gulf": 0, "levant": 0, "egyptian": 0, "maghrebi": 5}
result.marker_words       # ["شنو", "دابا", "بزاف", "مزيان", "ياك"]
result.word_count         # 5
result.is_dialectal       # True (dominant_region != "none")
result.dialect_strength   # 1.0 — max regional density, capped at 1.0
result.to_dict()          # JSON-ready with scores rounded to 4 decimals
```

يجب أن تبلغ المنطقة حدّ الكثافة (الافتراضي `0.06`، أي 6 إصابات مؤشرات لكل 100 كلمة) لتصبح مرشحة؛ وإلا — وهو المعتاد مع الفصحى النظيفة — تكون `dominant_region` هي `"none"` و`is_dialectal` هي `False`. وتُطبَّع الرموز قبل المطابقة (تُنزع الحركات، وتُطوى `أ إ آ` إلى `ا`)، فتظل تنويعات الهمزة للمؤشر محتسبة.

استخدم `DialectAnalyzer` حين تحتاج إلى حد مخصص، أو `analyze_batch` للقوائم:

```python
from aranorm.utils.dialect_depth import DialectAnalyzer

analyzer = DialectAnalyzer(region_threshold=0.10)
result = analyzer.analyze("إزاي إيه دلوقتي كده أوي خالص")
result.dominant_region, result.region_scores["egyptian"]  # ("egyptian", 0.5)

for r in analyzer.analyze_batch(["شنو دابا", "شلونك زين"]):
    print(r.dominant_region, r.dialect_strength)   # maghrebi 1.0, then levant 0.5
```

> **تلميح:** يتكامل تحليل العمق مع تحديد الرمز: استخدم `DialectIdentifier` لوسم مستند برمز واحد، و`region_scores` من `analyze_dialect` لرؤية النصوص مختلطة المناطق (مثل مغاربة مغتربين يكتبون عامية خليجية) أو لترتيب مدى لهجية مدونة نصية قبل تقرير ما إذا كان التقنين يستحق العناء.

## التقنين (codafication)

يحوّل التقنين النصَّ اللهجي باتجاه صيغة هدف. يوجّه `DialectNormalizer` (في `aranorm/stages/dialect_norm.py`) إلى إحدى استراتيجيتين قائمتين على القواعد:

```python
from aranorm.stages.dialect_norm import DialectNormalizer

to_coda = DialectNormalizer("coda")
to_msa = DialectNormalizer("msa")

to_coda.process("هاذا الاشياء انشاءالله اكثر")
# "هذا الأشياء إن شاء الله أكثر" — orthographic repairs only

to_msa.process("شلونك وايد زين دلوقتي")
# "كيف حالك كثير جيد الآن" — dialect vocabulary → MSA
```

`"coda"` و`"msa"` هما الهدفان الصالحان الوحيدان؛ وأي شيء آخر يرفع `ValueError: unsupported dialect target '…'; choose from ['coda', 'msa']`.

### استراتيجية `"coda"` — الإصلاح الإملائي

يطبّق `RuleBasedCODAStrategy` 27 إصلاحًا محافظًا لا لبس فيه على الكلمة الكاملة (whole-word): إعادة الهمزات المسقطة وتصحيح تهجئات عامية شائعة، من دون المساس *بالمعجم* اللهجي. عيّنة تمثيلية:

| عامي | مصحَّح وفق CODA | فئة الإصلاح |
|------------|----------------|--------------|
| `هاذا` / `هاذه` / `هاذي` | `هذا` / `هذه` / `هذه` | أسماء إشارة منفوخة بالـ«ها» |
| `انشاءالله` / `انشالله` / `إنشالله` | `إن شاء الله` | عبارات دينية مدموجة |
| `ماشاءالله` | `ما شاء الله` | عبارات دينية مدموجة |
| `الاشياء` / `الاطفال` / `الامر` | `الأشياء` / `الأطفال` / `الأمر` | همزة مسقطة بعد «ال» |
| `الاخ` / `الاخت` / `الاب` / `الام` | `الأخ` / `الأخت` / `الأب` / `الأم` | همزة مسقطة في أسماء القرابة |
| `اكل` / `امل` / `اكثر` / `اقل` / `اهم` | `أكل` / `أمل` / `أكثر` / `أقل` / `أهم` | سقوط همزة أول الكلمة |

تحافظ النتيجة على صياغة كاتب اللهجة لكنها تجعلها متسقة إملائيًا — وهو الخيار الصائب حين *يريد* المستهلك اللاحقُ اللهجةَ (روبوتات الدردشة، وعلم اللغة الاجتماعي).

### استراتيجية `"msa"` — التحويل المعجمي

يدمج `RuleBasedMSAStrategy` كل جدول لهجة في `data/dialect_mappings.json` في جدول بحث واحد، ثم يطبق قواعد التحويل **بالاستبدال الأطول مصدرًا أولًا** (فيتُستبدل `شو بدك` قبل `بدك`، و`مش عارف` قبل `مش`). وتُطبَّق القواعد على الكلمات الكاملة فقط — انظر [قاعدة الكلمة الكاملة](#قاعدة-الكلمة-الكاملة) أدناه.

قواعد تحويل حقيقية تمثيلية من `data/dialect_mappings.json`:

| اللهجة | اللهجوية | الفصحى |
|---------|-----------|-----|
| EGY | `دلوقتي` | `الآن` |
| EGY | `ازاي` / `إزاي` | `كيف` |
| EGY | `ليه` | `لماذا` |
| EGY | `عايز` / `عاوز` | `يريد` |
| EGY | `مش` | `ليس` |
| EGY | `إيه` / `ايه` | `ما` |
| EGY | `فين` | `أين` |
| EGY | `أوي` | `جداً` |
| GLF | `شلونك` | `كيف حالك` |
| GLF | `شخبارك` | `ما أخبارك` |
| GLF | `وايد` | `كثير` |
| GLF | `الحين` | `الآن` |
| GLF | `ليش` | `لماذا` |
| GLF | `زين` / `خوش` | `جيد` |
| LEV | `شو` | `ماذا` |
| LEV | `كيفك` | `كيف حالك` |
| LEV | `هلق` / `هلأ` | `الآن` |
| LEV | `بدي` | `أريد` |
| LEV | `منيح` | `جيد` |
| LEV | `هيك` | `هكذا` |
| IRQ | `هواية` | `كثير` |
| IRQ | `أكو` / `ماكو` | `يوجد` / `لا يوجد` |
| IRQ | `گلت` / `گال` | `قلت` / `قال` |
| IRQ | `چون` | `لأن` |
| NOR | `بزاف` | `كثير` |
| NOR | `شنو` | `ماذا` |
| NOR | `ديال` | `خاص بـ` |
| NOR | `كيفاش` | `كيف` |
| NOR | `علاش` | `لماذا` |
| NOR | `دابا` | `الآن` |
| TUN | `برشا` / `ياسر` | `كثير` |
| TUN | `شنوة` | `ماذا` |
| TUN | `وقتاش` | `متى` |
| TUN | `مانجمش` | `لا أستطيع` |
| TUN | `موش` | `ليس` |
| YEM | `أيش` / `إيش` / `وش` | `ماذا` |
| YEM | `يمة` | `يا أمي` |
| YEM | `شفيك` | `ما بك` |
| MSA | `بيد أن` | `غير أن` |
| MSA | `ناهيك عن` | `فضلاً عن` |
| MSA | `وعليه` | `وبناء على ذلك` |

مدخلات MSA إعادة صياغة للروابط الرسمية (تمهيد السجل اللغوي) وتُطبق أيًّا كانت اللهجة المكتشفة؛ وتساهم EGY بأكبر جدول، بما في ذلك تعبيرات اصطلاحية متعددة الكلمات مثل `مش عارف` → `لا أعرف` و`على طول` → `دائماً / مباشرة`.

### قاعدة الكلمة الكاملة

كل استبدال — في كلتا الاستراتيجيتين — لا يُطلق إلا حين يقف المصدر **ككلمة كاملة**، ويُفرض ذلك بمحيطات النظر (lookarounds) من النمط `(?<!\S)source(?!\S)` (أي متتالية غير فراغات تُعدّ كلمة؛ ويجب أن تستقر المطابقات على فراغ أو على إحدى حافتي السلسلة). هذا يمنع تشويه السلاسل الجزئية، لكنه يعني أيضًا أن الصيغ المتصلة باللواصق (cliticized) *لا* تُحوَّل:

```python
from aranorm.stages.dialect_norm import DialectNormalizer

to_coda = DialectNormalizer("coda")
to_coda.process("انشاءالله")    # "إن شاء الله" — standalone word ✅
to_coda.process("بالانشاءالله")  # unchanged — glued to the بال prefix ❌

to_msa = DialectNormalizer("msa")
to_msa.process("شلونك")         # "كيف حالك" ✅
to_msa.process("والشلونك")      # unchanged — cliticized و prefix ❌
```

إذا كانت مدونتك النصية تُلحق السوابق (و، ف، ب، ال…) بمصادر قواعد التحويل، فافصلها في خط سابق أو أضف التنويعة المتصلة بقاعدة تحويل مخصصة (أدناه).

### إضافة قواعد تحويل مخصصة

يقبل `DialectNormalizer` استراتيجيات قابلة للتوصيل لأي من الهدفين. أنشئ صنفًا فرعيًا من `RuleBasedMSAStrategy` (أو من `DialectStrategy` لمنطق يُبنى من الصفر) ومرِّره:

```python
import re

from aranorm.stages.dialect_norm import DialectNormalizer, RuleBasedMSAStrategy


class ExtendedMSAStrategy(RuleBasedMSAStrategy):
    """Bundled 292 mappings plus project-specific entries."""

    EXTRA_MAPPINGS = [
        ("يا هلا", "أهلاً"),
        ("مبروك عليكم", "تهانينا"),
    ]

    def normalize(self, text: str) -> str:
        text = super().normalize(text)          # bundled tables first
        for source, target in self.EXTRA_MAPPINGS:
            pattern = r"(?<!\S)" + re.escape(source) + r"(?!\S)"  # whole-word
            text = re.sub(pattern, target, text)
        return text


to_msa = DialectNormalizer("msa", msa_strategy=ExtendedMSAStrategy())
to_msa.process("يا هلا شلونك مبروك عليكم")
# "أهلاً كيف حالك تهانينا"
```

يقبل `coda_strategy` استراتيجية مكافئة للهدف `"coda"`. ومن أجل جودة عصبية، يحمّل `ModelDialectStrategy(model_name)` وغلاف `CODAModel` أي نموذج Seq2Seq من Hugging Face — انظر [النماذج](models.md)؛ وهما يتطلبان الإضافة `ml` (`pip install "aranorm[ml]"`).

## التكامل مع خط المعالجة

يتحكم سلوك اللهجات في خيارين من `PipelineConfig`:

| الخيار | النوع / الخيارات | الافتراضي | الأثر |
|--------|----------------|---------|--------|
| `dialect_target` | `"none"` \| `"coda"` \| `"msa"` (أو التعداد `DialectTarget`) | `"none"` | يُبقي `none` على اللهجة كما كُتبت؛ ويضيف `coda`/`msa` مرحلة `DialectNormalizer` بعد التطبيع الإملائي |
| `supported_dialects` | `Optional[List[str]]` من رموز اللهجات | `None` (كل الرموز) | يقيّد `DialectIdentifier` الداخلي بالرموز المعطاة |

أما تحديد اللهجة نفسه فيعمل **دائمًا** — إذ تُملأ `result.dialect` و`result.dialect_confidence` في كل نتيجة — بينما مرحلة التحويل لا توجد إلا حين يُضبط `dialect_target`:

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig

# 1) Dialect preserved (default) — detect only
r = ArabicNormalizationPipeline(PipelineConfig()).process("شلونك وايد زين")
r.dialect, r.dialect_confidence   # ("GLF", 0.95)
r.coda_text, r.msa_text           # (None, None) — no target configured

# 2) CODA target — repairs orthography, keeps dialect words
r = ArabicNormalizationPipeline(PipelineConfig(dialect_target="coda")).process("هاذا الاشياء انشاءالله")
r.coda_text, r.msa_text   # ("هذا الأشياء إن شاء الله", None) — msa_text stays None
```

حقول `NormalizationResult` وأسماؤها المستعارة الملائمة:

| الحقل / الخاصية | يُملأ متى | مثال |
|------------------|----------------|---------|
| `dialect` (الاسم المستعار `dialect_label`) | دائمًا | `"GLF"` |
| `dialect_confidence` (الاسم المستعار `confidence_score`) | دائمًا | `0.95` |
| `is_msa` | دائمًا | `False` |
| `coda_text` | `dialect_target="coda"` | `"هذا الأشياء إن شاء الله"` |
| `msa_text` | `dialect_target="msa"` | `"كيف حالك كثير جيد الآن"` |
| `applied_steps` | دائمًا | يشمل `normalize_to_coda` / `normalize_to_msa` |

من أجل التجميع البرمجي، يكشف `PipelineBuilder` عن الأزرار نفسها:

```python
from aranorm.core.pipeline import PipelineBuilder

pipeline = PipelineBuilder().add_cleaner().add_normalizer().add_dialect_processor(
    normalize_to="msa", supported_dialects=["EGY", "GLF"]
).build()
result = pipeline.process("هاذا الانشاءالله شلونك")
result.msa_text is not None   # MSA target was chosen
```

يُبلغ `pipeline.describe()` عن `dialect_target` المحسوم، وتُرفض الأهداف غير الصالحة وقت البناء. انظر [الإعدادات](configuration.md) لفهرس الخيارات الكامل.

## الصنف `DialectIDModel` (الواجهة الخلفية CAMeL)

من أجل دقة على مستوى الرموز تتجاوز 90 % على معايير قياس على نمط MADAR، يغلّف `aranorm.models.DialectIDModel` محدِّد CAMeL Tools المدرَّب مسبقًا. وهو **اختياري**: فمن دون تثبيت `camel-tools` يرفع `predict` استثناء `IntegrationUnavailableError`، فاحرس مسار الاستيراد:

```python
from aranorm.exceptions import IntegrationUnavailableError
from aranorm.models import DialectIDModel

try:
    model = DialectIDModel(supported_dialects=["EGY", "GLF", "LEV", "MSA"])
    label, confidence = model.predict("شلونك شخبارك وايد زين")
    # ("GLF", 0.9x) — CAMeL's neural identifier
except IntegrationUnavailableError:
    from aranorm.stages.dialect_id import DialectIdentifier  # heuristic fallback
    fallback = DialectIdentifier().identify("شلونك شخبارك وايد زين")
    label, confidence = fallback.dialect_label, fallback.confidence_score
```

يُحمَّل نموذج CAMeL بتحميل كسول (lazy) عند أول نداء لـ `predict`؛ والرموز خارج `supported_dialects` يُبلَّغ عنها بوصفها `("UNK", 0.0)`؛ والفشل غير المتوقع في الواجهة الخلفية يرفع `DialectDetectionError`. النمط الاختياري نفسه يشغّل `DialectIdentifier(use_camel_tools=True)`.

## الاستخدام عبر واجهة سطر الأوامر (CLI)

يغطي أمران فرعيان مخصصان مساري الكشف:

```console
$ aranorm dialect "شلونك يا صاحبي شخبارك وايد زين"
Dialect    : GLF
Confidence : 95%
Is MSA     : No

$ aranorm detect "hello 3arabi" --json
{
  "label": "arabizi",
  "arabic_ratio": 0.0,
  "latin_ratio": 0.9091,
  "arabizi_score": 0.7455,
  "is_arabic": false
}
```

- `aranorm dialect TEXT [--json]` — تحديد لهجة معجمي (الطريقة الاستدلالية `DialectIdentifier`).
- `aranorm detect TEXT [--json]` — كشف الحروف/اللغة: عربي مقابل لاتيني مقابل [عربيزي](arabizi.md).
- `aranorm normalize TEXT --dialect-target {none,coda,msa}` — يشغّل خط المعالجة الكامل بهدف تقنين. لاحظ أن النص المحوَّل يقبع في `msa_text`/`coda_text` في خرج JSON.
- `aranorm batch -f texts.txt --dialect-target msa` — تطبيع بالجملة على دفعات؛ كل صف من الخرج يحمل `dialect` و`dialect_confidence`.

انظر مرجع الأعلام الكامل في [واجهة سطر الأوامر](cli.md).

## جولات سيناريوهات عملية

### 1) الكشف فقط — إبقاء اللهجة دون مساس

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig

pipeline = ArabicNormalizationPipeline(PipelineConfig())  # dialect_target="none"
result = pipeline.process("إزاي إنت يا باشا؟ عايز نروح فين دلوقتي؟")
print(result.dialect, f"{result.dialect_confidence:.2f}")   # EGY 0.95
print(result.normalized_text)  # cleaned + orthographically normalized, still Egyptian
```

### 2) التطبيع مع الحفاظ على اللهجة (هدف CODA)

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig

pipeline = ArabicNormalizationPipeline(PipelineConfig(dialect_target="coda"))
result = pipeline.process("هاذا الاشياء انشاءالله اكثر")
print(result.dialect, f"{result.dialect_confidence:.2f}")  # GLF 0.69 — هاذا is itself a GLF marker
print(result.coda_text)    # هذا الأشياء إن شاء الله أكثر
```

### 3) الإعداد المسبق deep مع هدف MSA

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig

pipeline = ArabicNormalizationPipeline(PipelineConfig(preset="deep", dialect_target="msa"))
result = pipeline.process("شلونك يا خوي وايد زين دلوقتي")
print(result.dialect, f"{result.dialect_confidence:.2f}")  # GLF 0.95
print(result.normalized_text)  # base pipeline output (dialect preserved)
print(result.msa_text)         # كيف حالك يا خوي كثير جيد الآن
```

### 4) الكشف على دفعات

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig

pipeline = ArabicNormalizationPipeline(PipelineConfig(dialect_target="msa"))
texts = ["شلونك وايد زين", "إزاي إنت دلوقتي", "هذا نص فصيح"]
for result in pipeline.process_batch(texts):
    print(f"{result.dialect:<4} {result.msa_text}")
# GLF  كيف حالك كثير جيد
# EGY  كيف انت الآن
# MSA  هذا نص فصيح
```

### 5) نص مختلط بين الفصحى واللهجة

```python
from aranorm import ArabicNormalizationPipeline, PipelineConfig

pipeline = ArabicNormalizationPipeline(PipelineConfig(dialect_target="msa"))
result = pipeline.process("أعتقد أن الوضع دلوقتي أصبح أفضل بكثير")
print(result.dialect, f"{result.dialect_confidence:.2f}")  # EGY 0.76
print(result.msa_text)   # اعتقد ان الوضع الآن اصبح افضل بكثير
```

الكلمة الإقليمية الوحيدة هي `دلوقتي`، لذا تفوز EGY بالمؤشرات لكن درجة الثقة تبقى دون 0.95 — وهي إشارة لتوجيه المستندات الحدية إلى مراجعة بشرية أو إلى الواجهة الخلفية CAMeL.

### 6) مدخلات غير معروفة ومنخفضة درجة الثقة

```python
from aranorm.stages.dialect_id import DialectIdentifier

identifier = DialectIdentifier()
print(identifier.identify(""))                  # UNK, 0.0 — empty input
print(identifier.identify("hello world"))       # UNK, 0.0 — no Arabic content
print(identifier.identify("مقابل مبنى الشركة")) # MSA, 0.40 — no markers matched
```

تعامل مع `UNK` بوصفها «غير قابلة للتصنيف» (تخطَّها أو وجّهها عبر كشف الحروف باستخدام `aranorm detect`)، ومع رمز `MSA` بدرجة 0.40 بوصفه «فصحى على الأرجح، بأدلة قليلة».

## استكشاف الأخطاء وإصلاحها

| العرَض | السبب المرجح | الحل |
|---------|--------------|-----|
| كل نص يخرج `MSA` بدرجة 0.40 | لم تطابق أي مؤشرات — النص قصير جدًا أو رسمي، أو لهجته خارج نطاق `supported_dialects` | غذِّ خط المعالجة بنص أطول؛ وسّع `supported_dialects`؛ ومن أجل دقة SDN/MTN استخدم الواجهة الخلفية CAMeL |
| لهجة خاطئة تفوز على نص مختلط | الطريقة الاستدلالية موزونة بالمؤشرات؛ فاللهجة ذات المؤشرات الأكثر/الأثقل تفوز | افحص `dialect_confidence`، وتأكد بدرجات المناطق من `analyze_dialect` |
| كلمة لهجية لم تُحوَّل إلى الفصحى | قاعدة الكلمة الكاملة: المصدر كان متصلًا بلواصقه (`بالانشاءالله`) أو غائبًا عن القواعد المرفقة البالغة 292 | فاصل اللواصق في خط سابق، أو أضف قاعدة تحويل مخصصة عبر `msa_strategy` (انظر [إضافة قواعد تحويل مخصصة](#إضافة-قواعد-تحويل-مخصصة)) |
| `ValueError: unsupported dialect target '…'` | `DialectNormalizer("arabic")` أو `dialect_target` غير صالح | `"coda"` و`"msa"` هما الهدفان الصالحان الوحيدان |
| `msa_text` / `coda_text` هو `None` | كان `dialect_target` يساوي `"none"` (الافتراضي) أو ضُبط بعد بناء خط المعالجة | ابنِ خط المعالجة بـ `PipelineConfig(dialect_target="msa")` |
| `IntegrationUnavailableError: CAMeL Tools …` | `DialectIDModel` / `use_camel_tools=True` من دون الإضافة | `pip install "aranorm[camel]"`، أو استخدم الطريقة الاستدلالية الافتراضية |
| كلمات وقف سودانية لا تُطبَّق | ملف `sdn.txt` موجود في `data/stopwords/` لكنه **غير** مسجل في `_DIALECT_FILE_MAP` | استخدم `sdn.txt` عبر قائمة كلمات وقف مخصصة؛ فاللهجة SDN قابلة للتحديد لكن بلا كلمات وقف مربوطة أو قواعد تحويل |

## لمزيد من القراءة

- [كلمات الوقف](stopwords.md) — قوائم كلمات وقف اللهجات (`egy.txt` … `yem.txt`) ونطاق `dialect_aware`
- [العربيزي](arabizi.md) — العربية بالحروف اللاتينية (`waied zain` → `وايد زين`)، وغالبًا ما تكون الخطوة الأولى قبل تحديد اللهجة
- [النماذج](models.md) — `DialectIDModel` و`CODAModel` و`MSAModel` وواجهاتها الخلفية الاختيارية
- [الإعدادات](configuration.md) — كل خيار في `PipelineConfig`، بما فيه `dialect_target` و`supported_dialects`
- [واجهة سطر الأوامر](cli.md) — مرجع الأوامر الكامل (`dialect`، `detect`، `normalize --dialect-target`)
- [ملفات البيانات](data-files.md) — `dialect_mappings.json` المرفق وتنسيق ملفات كلمات الوقف
- [البدء السريع](getting-started.md) — جولة الخمس دقائق
- [كتاب الطبخ](cookbook.md) — وصفات شاملة تجمع اللهجات وكلمات الوقف والتصدير
