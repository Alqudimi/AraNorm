# ملفات البيانات المضمّنة وصيغها

> **النسخة الإنجليزية:** [Bundled Data Files & Formats — ملفات البيانات المرفقة](../data-files.md)

تستمد محركات الاستدلال القاعدي في AraNorm قوتها من **بيانات تُشحن داخل الحزمة نفسها**: جداول تحويل (mapping) من اللهجة إلى الفصحى، وجداول النقل الحرفي للعربيزي، واختصارات الدردشة، ومدونة كلمات وقف متعددة اللهجات. لا تنزيلات، ولا متغيرات بيئة، ولا خدمات خارجية — البيانات تسافر مع الـ wheel. هذا الدليل هو الجرد الكامل: كل ملف بيانات، وصيغته الدقيقة، وأعداد مدخلاته (محسوبة من الملفات المشحونة لا مقدَّرة)، وكيف تحدد المكتبة مواقعها وقت التشغيل، وكيف يمكنك تحميلها وتوسيعها وتجاوزها لمشاريعك أنت.

---

## جدول المحتويات

1. [الجرد: كل ملف مضمن](#الجرد-كل-ملف-مضمن)
2. [ملفات بيانات JSON: حقلا بحقل](#ملفات-بيانات-json-حقلا-بحقل)
3. [قوائم كلمات الوقف النصية](#قوائم-كلمات-الوقف-النصية)
4. [كيف يعثر AraNorm على البيانات وقت التشغيل](#كيف-يعثر-aranorm-على-البيانات-وقت-التشغيل)
5. [فحص القوائم وإعادة استخدامها](#فحص-القوائم-وإعادة-استخدامها)
6. [التوسيع والتجاوز](#التوسيع-والتجاوز)
7. [المساهمة بمدخلات جديدة](#المساهمة-بمدخلات-جديدة)
8. [الترميز وقواعد الصيغ والترخيص](#الترميز-وقواعد-الصيغ-والترخيص)

---

## الجرد: كل ملف مضمن

يسكن كل شيء تحت `src/aranorm/data/` في المستودع — أي 4 ملفات JSON، و16 قائمة كلمات/عبارات في `stopwords/`، و5 قوائم مجالات في `stopwords/domains/`: **25 ملفاً، و4,459 مدخل كلمات/عبارات إضافة إلى 869 مدخل JSON**. الأعداد أدناه هي الأسطر غير التعليقية (كلمات/عبارات) كما شُحنت في الإصدار 1.16.2.

### ملفات قواعد التحويل والمرجعية (`data/`)

| الملف | الصيغة | المدخلات | الغرض | يُحمَّل بوساطة |
|---|---|---|---|---|
| `dialect_mappings.json` | كائن JSON | 8 جداول لهجات، 292 قاعدة تحويل | إعادة كتابة كلمات كاملة من اللهجة إلى الفصحى | `RuleBasedMSAStrategy` (خطوط معالجة `dialect_target="msa"`) |
| `arabizi_mappings.json` | كائن JSON | 5 أقسام، 110 قواعد تحويل | أرقام/رموز/ثنائيات حروف/حروف/كلمات شائعة في العربيزي → العربية | مرجع قابل للقراءة آلياً لجداول العربيزي (`ArabiziProcessor` يضمّن جدولاً مكافئاً في الكود) |
| `chat_abbreviations.json` | كائن JSON | 38 اختصاراً | اختصارات الدردشة/التواصل → الصيغ العربية الكاملة | `WhatsAppNormalizer` (`aranorm.processors.platform_processors`) |
| `stopwords_categorized.json` | كائن JSON | 15 فئة، 429 كلمة | كلمات وقف موسومة حسب الفئة النحوية (تغذّي `stop_words_by_category`) | `StopWordsRegistry.get_by_category()` ومحرك الإحصاءات |

### قوائم كلمات الوقف (`data/stopwords/`)

| الملف | المدخلات | الغرض | نطاق السجل |
|---|---|---|---|
| `universal.txt` | 2,449 | القائمة الأوسع الافتراضية (فصحى + لهجات + رموز حديثة) | `universal` |
| `msa.txt` | 715 | كلمات وظيفية للفصحى الحديثة (مجموعة جزئية صارمة من `universal.txt`) | `msa` |
| `egy.txt` | 107 | كلمات وظيفية مصرية | اللهجة `EGY` |
| `glf.txt` | 70 | كلمات وظيفية خليجية | اللهجة `GLF` |
| `lev.txt` | 51 | كلمات وظيفية شامية | اللهجة `LEV` |
| `irq.txt` | 43 | كلمات وظيفية عراقية | اللهجة `IRQ` |
| `nor.txt` | 46 | كلمات وظيفية مغاربية | اللهجة `NOR` |
| `tun.txt` | 48 | كلمات وظيفية تونسية | اللهجة `TUN` |
| `yem.txt` | 40 | كلمات وظيفية يمنية | اللهجة `YEM` |
| `sdn.txt` | 97 | كلمات وظيفية سودانية — انظر [الملاحظة](#ملاحظات-على-ملفين-محجوزين) | — (غير موصولة بعد) |
| `filler.txt` | 99 | حشوات كلامية (يعني، والله، خلاص…) | `filler` |
| `social_media.txt` | 58 | مفردات المنصات الاجتماعية (بوست، لايك، فولو…) | `social` |
| `internet.txt` | 146 | رموز إنترنت/تقنية (www, http, brb, asap…) | `internet` |
| `arabizi.txt` | 22 | رموز وظيفية للعربيزي (2na, 3la, 3nd…) | `arabizi` |
| `numbers.txt` | 10 | رموز أرقام مجردة 0–9 | `numbers` |
| `phrases.txt` | 91 سطراً | تعبيرات وقف متعددة الكلمات (إن شاء الله، في الحقيقة…) — سطران أحاديا الرمز (2) يتخطاهما المُحمِّل، فتُسجَّل 89 عبارة | `PhraseStopProcessor` |

### قوائم المجالات (`data/stopwords/domains/`)

| الملف | المدخلات | المجال | يُحمَّل بوساطة |
|---|---|---|---|
| `legal.txt` | 84 | عبارات قانونية نمطية (إعمالاً، الأحكام، نافذ…) | `DomainStopProcessor(domains=["legal"])` |
| `medical.txt` | 72 | عبارات السجلات الطبية النمطية (الأعراض، الأدوية، مستمر…) | `DomainStopProcessor(domains=["medical"])` |
| `news.txt` | 78 | أفعال التقارير الإخبارية (أشار، أضاف، أعلن، وكشف…) | `DomainStopProcessor(domains=["news"])` |
| `religious.txt` | 78 | كلمات وظيفية للنصوص الدينية (أخرجه، وسلم، يرحمه…) | `DomainStopProcessor(domains=["religious"])` |
| `academic.txt` | 55 | عبارات أكاديمية نمطية — انظر [الملاحظة](#ملاحظات-على-ملفين-محجوزين) | — (غير موصولة بعد) |

> **تلميح:** أسرع طريق لرؤية الأعداد *غير المكررة* التي تستخدمها مكتبتك فعلاً هي واجهة سطر الأوامر: يطبع `aranorm info` أعداد الكلمات لكل قائمة مباشرة من السجل الحي (مثل `msa: 715`، و `egy: 102` بعد إزالة التكرار عبر المجموعات، و `total_universal: 2449`).

#### ملاحظات على ملفين محجوزين

يُشحن `sdn.txt` و `academic.txt` في الحزمة لكن لا يستهلكهما محرك بعد: خريطة لهجات سجل كلمات الوقف تغطي `EGY, GLF, LEV, IRQ, NOR, TUN, YEM` فقط، و `DomainStopProcessor.get_supported_domains()` يعيد `{legal, medical, news, religious}`. أما `SDN` فهي *فعلاً* تصنيف لهجة معترف به للتحديد (`KNOWN_DIALECT_LABELS`)، فالقائمة جاهزة للوصل في إصدار مستقبلي. وحتى ذلك الحين يظل بإمكانك استخدام الملفين مباشرة — انظر [فحص القوائم وإعادة استخدامها](#فحص-القوائم-وإعادة-استخدامها).

---

## ملفات بيانات JSON: حقلا بحقل

### `dialect_mappings.json`

المستوى الأعلى: كائن مفاتيحه تصنيفات اللهجات وقيمه كائنات `{dialectal_word: msa_word}`. الاستبدال *كلمةً كاملة* فقط (توكيدات حدود الكلمة)، وتطبّق الاستراتيجية **الأطول مصدراً أولاً** حتى لا تحجب العباراتُ الأطولَ ببادئاتها.

| المفتاح | قواعد التحويل | عينات |
|---|---|---|
| `EGY` | 73 | `دلوقتي → الآن`، `ازاي → كيف` |
| `GLF` | 47 | `شلونك → كيف حالك`، `وايد → كثير` |
| `LEV` | 45 | `شو بدك → ماذا تريد`، `هلق → الآن` |
| `IRQ` | 31 | `أكو → يوجد`، `ماكو → لا يوجد`، `هواية → كثير` |
| `NOR` | 35 | `بزاف → كثير`، `ديال → خاص بـ` |
| `TUN` | 30 | `برشا → كثير`، `شنوة → ماذا` |
| `YEM` | 16 | `إيش → ماذا`، `وشو → ماذا هو` |
| `MSA` | 15 | روابط خطاب (`بيد أن → غير أن`) |

### `arabizi_mappings.json`

خمسة أقسام، كل منها كائن يحوّل العربيزي → العربية. (المفاتيح المكررة في JSON تحتفظ بآخر ظهور — تُحل `common_words` إلى 60 مدخلاً فريداً.)

| القسم | المدخلات | عينات | المعنى |
|---|---|---|---|
| `digits` | 8 | `2 → ء`، `3 → ع`، `7 → ح` | أرقام تقوم مقام حروف عربية |
| `symbols` | 3 | `@ → ع`، `$ → ش` | استبدالات رموز |
| `digraphs` | 13 | `sh → ش`، `kh → خ`، `3' → غ` | متتاليات حرفين تُحل قبل الحروف المفردة |
| `letters` | 26 | `a → ا`، `b → ب` … `z → ز` | حرف لاتيني واحد → حرف عربي واحد |
| `common_words` | 60 | `ana → أنا`، `shukran → شكراً`، `yalla → يلا` | اختصارات مفردات بكلمات كاملة |

### `chat_abbreviations.json`

كائن مسطح من 38 زوج سلاسل على النمط `{abbreviation: expansion}` يمزج صيغاً بالخط العربي وصيغاً بالخط اللاتيني:

```json
{
  "انشاءالله": "إن شاء الله",
  "اللة": "الله",
  "يسلموا": "شكراً",
  "lol": "هه",
  "btw": "بالمناسبة",
  "asap": "في أقرب وقت",
  "gm": "صباح الخير",
  "dm": "رسالة خاصة"
}
```

يطبّق `WhatsAppNormalizer` هذه استبدالاتِ كلماتٍ كاملة (حساسة لحالة الأحرف كما كُتبت).

### `stopwords_categorized.json`

كائن من 15 فئة، كل منها مصفوفة كلمات وقف. يغذّي هذا الإبلاغ على مستوى الفئات (`result.stop_words_by_category`) وخيارات الحفظ المقيّدة بالفئة (`preserve_negation` و `preserve_emphasis` و `preserve_prepositions`).

| الفئة | الكلمات | عينات |
|---|---|---|
| `prepositions` | 105 | في، من، إلى، على، عن |
| `pronouns` | 18 | أنا، أنت، أنتِ، أنتم |
| `conjunctions` | 32 | و، أو، ثم، لكن |
| `interrogatives` | 21 | ما، مَن، أين، متى |
| `demonstratives` | 18 | هذا، هذه، ذلك، تلك |
| `relative_pronouns` | 8 | الذي، التي، الذين |
| `negation` | 22 | لا، لم، لن، ليس |
| `emphasis` | 19 | إن، أن، قد، لقد |
| `particles` | 23 | قال، كان، كانت، يكون |
| `adverbs` | 33 | أيضاً، دائماً، فقط |
| `filler` | 32 | يعني، والله، خلاص |
| `social_media` | 29 | بوست، لايك، شير، فولو |
| `internet` | 33 | www، http، https، com |
| `arabizi` | 26 | 2، 3، 5، 6، 7 |
| `numbers` | 10 | 0–9 |

---

## قوائم كلمات الوقف النصية

كل قائمة نص UTF-8 عادي، **مدخل واحد لكل سطر**، مع:

- معاملة الأسطر المبدوءة بـ `#` تعليقاتٍ وتجاهلها (`egy.txt` و `glf.txt` و `filler.txt` و `internet.txt` تستخدمها ترويسات أقسام)،
- تجاهل الأسطر الفارغة،
- تقليم المسافات البادئة واللاحقة.

تُزيل المُحمِّلات التكرارَ إلى مجموعات Python، لذا يتقلص بعض الملفات قليلاً وقت التحميل (`egy.txt`: 107 سطراً → 102 كلمة فريدة؛ `internet.txt`: 146 → 131؛ `sdn.txt`: 97 → 95؛ `filler.txt`: 99 → 98؛ `glf.txt`: 70 → 67). قد تحوي العبارات مسافات (`يلا بينا`، `قبل كذا`)؛ وتتخطى حمّالةُ العبارات مدخلات `phrases.txt` ذات الرمز الواحد — فيُتجاهل السطران المشحونان أحاديا الرمز (`وبالتالي` و `وعليه`)، فيبقى **89 عبارة مسجلة**.

كيف تتحد القوائم (متحقق منه من الملفات المشحونة):

- `msa.txt` **مجموعة جزئية صارمة** من `universal.txt` (كل كلمات الفصحى الـ 715 تظهر فيه).
- كل ملف لهجة يحوي كلمات *ليست* في `universal.txt` (EGY: 47، GLF: 35، TUN: 24، NOR: 18، IRQ: 14، LEV: 12، YEM: 16) — ولهذا يستطيع `scope="dialect_aware"` إزالة كلمات يتركها `scope="universal"` خلفها لزوج لهجة بعينه.
- يحوي `universal.txt` إضافة إلى ذلك 1,636 كلمة لا توجد في أي قائمة أخرى مضمّنة — فهو قائمة عامة منتقاة، لا اتحاداً آلياً.
- عمليات البحث المقيدة باللهجة تتحقق من **الفصحى + تلك اللهجة** (`is_stop("كده", dialect="EGY")` هي `True`؛ و `is_stop("كده", dialect="GLF")` هي `False`).

رموز اللهجات المدعومة لنطاقات كلمات الوقف هي بالضبط `EGY, GLF, LEV, IRQ, NOR, TUN, YEM, MSA` (يتحقق منها `StopWordsConfig.__post_init__`). الاستخدام مشروح في [دليل كلمات الوقف](stopwords.md).

---

## كيف يعثر AraNorm على البيانات وقت التشغيل

لا توجد خدمة مركزية لتحميل البيانات ولا آليات `importlib.resources`. يحلّ كل مُحمِّل دليلَ البيانات **نسبياً إلى ملف وحدته نفسه**، وهو ما يعمل بالطريقة نفسها من تثبيت wheel ومن توزيعة مصدرية (sdist) ومن تثبيت قابل للتحرير:

```python
# core/stop_words_registry.py (os.path form)
_DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "stopwords")

# processors/platform_processors.py and stages/dialect_norm.py (pathlib form)
_DATA_DIR = Path(__file__).resolve().parent.parent / "data"
```

لأن `src/aranorm/data/` تقع داخل الحزمة نفسها، فحيثما كان `aranorm` قابلاً للاستيراد من، تكون البيانات بجوارها أصلاً. إعدادان للتغليف يضمنان أن الملفات تسافر فعلاً مع البناءات:

- **wheel** — يشحنها `pyproject.toml` كبيانات حزمة (package data):
  ```toml
  [tool.setuptools.package-data]
  aranorm = [
      "data/*.json",
      "data/stopwords/*.txt",
      "data/stopwords/domains/*.txt",
      "py.typed",
  ]
  ```
- **التوزيعة المصدرية (sdist)** — يضم `MANIFEST.in` السطر `graft src` (إضافة إلى الاختبارات والتوثيق والأمثلة والنصوص البرمجية وبيانات المشروع الوصفية)، فتحمل التوزيعات المصدرية كل ما يلزم للتطوير والاختبار.

كل شيء يُحمَّل **بالتحميل الكسول (lazy loading) ويُخزَّن مؤقتاً**: تُبنى أشجار trie لكلمات الوقف عند أول وصول لكل قائمة؛ و`dialect_mappings.json` و `chat_abbreviations.json` ملفوفان في `functools.lru_cache(maxsize=1)`؛ و`is_stop()` نفسها مخزَّنة بـ LRU (65,536 مدخلاً). بعد الاستدعاءات الأولى، لا تكلف عمليات البحث أي إدخال/إخراج قرص إطلاقاً. إذا نقص ملف قائمة كلمات، يتدهور مُحمِّله برفق إلى مجموعة فارغة؛ أما مُحمِّلات جداول التحويل JSON فترفع استثناء بدلاً من ذلك (`FileNotFoundError` عند غياب الملف، و `ValueError` عندما لا يكون الحِمل (payload) كائناً) — نقص جدول تحويل يعني أن المرحلة لا تستطيع الوفاء بعقدها. خطوات الاسترداد لملفات البيانات المفقودة في [استكشاف الأخطاء وإصلاحها](troubleshooting.md).

---

## فحص القوائم وإعادة استخدامها

### من سطر الأوامر

```bash
$ aranorm info
AraNorm v1.19.0

Stop-words registry:
  arabizi             :    22
  egy                 :   102
  filler              :    98
  ...
  total_universal     :  2449
```

### العثور على دليل البيانات على القرص

الوصفة العملية المستقلة عن طريقة التثبيت (تعمل مع تثبيتات wheel):

```python
from pathlib import Path
import aranorm

data_dir = Path(aranorm.__file__).resolve().parent / "data"
print(data_dir)                       # .../site-packages/aranorm/data
print(sorted(p.name for p in data_dir.iterdir()))
# ['arabizi_mappings.json', 'chat_abbreviations.json', 'dialect_mappings.json',
#  'stopwords', 'stopwords_categorized.json']
```

### تحميل القوائم عبر الواجهة العامة

فضِّل السجل على قراءة الملفات الخام — تحصل على إزالة التكرار والتخزين المؤقت والدلالات نفسها التي يحصل عليها خط المعالجة:

```python
from aranorm import StopWordsRegistry

registry = StopWordsRegistry()

registry.get_stats()                          # per-list counts (dict)
registry.get_words("universal")               # {'آ', 'أ', ...} — 2,449 words
registry.get_words("msa")                     # 715 words
registry.get_words("dialect", dialects={"EGY", "GLF"})   # MSA + those dialects
registry.get_words("filler")
registry.get_all_dialects()                   # {'EGY': {...}, 'GLF': {...}, ...}
registry.get_by_category("pronouns")          # category sets
registry.is_stop("من")                        # True
registry.is_stop("كده", dialect="EGY")        # True
```

لقوائم المجالات والعبارات مساعدوها الخاصون على مستوى الصنف:

```python
from aranorm.processors import DomainStopProcessor, PhraseStopProcessor

DomainStopProcessor.get_supported_domains()      # {'legal', 'medical', 'news', 'religious'}
DomainStopProcessor.get_domain_words("medical")  # the raw domain set (72 words)

phrase_proc = PhraseStopProcessor()
phrase_proc.phrase_count                        # 89 registered phrases (91 lines − 2 single-token)
phrase_proc.get_phrases_found("في الحقيقة الأمر بسيط")
# ['في الحقيقة']
```

والملفان المحجوزان قابلان للقراءة المباشرة إن أردتهما رغم ذلك:

```python
from pathlib import Path
import aranorm

stopwords_dir = Path(aranorm.__file__).resolve().parent / "data" / "stopwords"

def read_list(path):
    return {line.strip() for line in path.open(encoding="utf-8")
            if line.strip() and not line.startswith("#")}

sdn_words = read_list(stopwords_dir / "sdn.txt")        # 95 unique words (97 non-comment lines)
academic_words = read_list(stopwords_dir / "domains" / "academic.txt")  # 55 words
```

---

## التوسيع والتجاوز

لا يغيّر AraNorm الملفات المضمّنة أبداً؛ فكل آلية توسيع تعيش في الإعداد أو في كائنات زمن التشغيل:

**إضافة كلمات فوق نطاق** — الطريق الخاص بكل خط معالجة (انظر [كلمات الوقف](stopwords.md)):

```python
from aranorm import PipelineConfig, StopWordsConfig

config = PipelineConfig(
    preset="standard",
    stop_words_config=StopWordsConfig(
        mode="remove",
        scope="universal",
        custom_stop_words=frozenset({"شركة", "محدود"}),   # added on top
        excluded_stop_words=frozenset({"لا"}),             # never removed
    ),
)
```

**استبدال القائمة كلياً** — يستخدم `scope="custom"` كلماتك *فقط* (يُتحقق من عدم فراغها بوساطة `PipelineConfig.validate()`):

```python
StopWordsConfig(mode="remove", scope="custom",
                custom_stop_words=frozenset(read_list("my_words.txt")))
```

**توسيع سجل حي** — إضافات وقت التشغيل إلى شجرة trie العامة، آمنة تجاه الكاش:

```python
registry = StopWordsRegistry()
registry.add_custom({"كلمة", "أخرى"})     # is_stop() cache is invalidated for you
```

**إضافة عبارات وقف** — عبر المعالج، دون تحرير ملفات:

```python
from aranorm.processors import PhraseStopProcessor

proc = PhraseStopProcessor(extra_phrases=["على العموم", "بصفة عامة"])
# or supply a complete custom registry instead of the bundled one — each
# phrase is a tuple of whitespace-split tokens:
full_custom = PhraseStopProcessor(
    registry=[("في", "الحقيقة"), ("من", "جهة", "أخرى")],
)
```

**تركيب قوائم المجالات** — يوحّد `DomainStopProcessor(domains=["legal", "medical"], include_universal=True)` ملفات المجالات المختارة فوق المجموعة العامة؛ وأسماء المجالات المجهولة ترفع تحذيراً يسرد المدعومة. حمِّل ملف المجالات *الخاص بك* بالمُحمِّل نفسه الذي يستخدمه المعالج (دلالات `_load_domain`: كلمة واحدة لكل سطر، وتُتجاهل تعليقات `#`) أو مرِّر `StopWordsRegistry` مخصصاً عبر المعامل `registry`.

**إعادة كتابة لهجية مخصصة** — لا يوجد لـ `dialect_mappings.json` خطاف تجاوز على مستوى الملف؛ وبدلاً من ذلك احقن استراتيجية في الموجِّه (انظر [نماذج التعلم الآلي والمحركات الخلفية الاختيارية](models.md#توصيل-النماذج-بخط-المعالجة)):

```python
from aranorm.stages.dialect_norm import DialectNormalizer

class MyMappingsStrategy:
    def normalize(self, text: str) -> str:
        ...  # your own table or model

normalizer = DialectNormalizer("msa", msa_strategy=MyMappingsStrategy())
```

---

## المساهمة بمدخلات جديدة

القوائم نص عادي عمداً لكي تكون المساهمات بديهية:

1. **مدخل واحد لكل سطر**، بترميز (encoding) UTF-8، دون مفاتيح مكررة؛ حافظ على الترتيب الألفباطي في الملفات المرتبة أصلاً.
2. لقوائم اللهجات، أضف فقط كلمات *وظيفية في تلك اللهجة وليست في الفصحى* — الكلمات المفهومية لا مكان لها في أي قائمة وقف.
3. لـ `dialect_mappings.json`، تحقق أن الهدف الفصيح مكافئ قياسي حقيقي (تُطبَّق قواعد التحويل كلماتٍ كاملة، الأطول أولاً).
4. شغّل حزمة الاختبارات (`pytest` — السجل وملفات التحويل مغطاة باختبارات عقد) وافتح PR وفق [CONTRIBUTING.md](../../CONTRIBUTING.md)؛ ومعايير التوثيق في [دليل الأسلوب](style-guide.md).

إذا نشرت قائمة منتقاة أكبر، ففكّر في اقتراحها ملفَ مجال *جديداً* بدلاً من تضخيم `universal.txt` — قوائم المجالات تبقى اختيارية التفعيل وتُبقي النطاق الافتراضي سريعاً ومتحفظاً.

---

## الترميز وقواعد الصيغ والترخيص

- **الترميز:** كل ملف بيانات UTF-8، وكل مُحمِّل يفتح بـ `encoding="utf-8"` — النص العربي والعربيزي والمدخلات متعددة الخطوط تعمل على أي منصة دون إعداد.
- **صيغة القوائم النصية:** مدخل واحد لكل سطر · `#` يبدأ سطر تعليق · تُتجاهل الأسطر الفارغة · تُقلَّم المسافات المحيطة · العبارات متعددة الكلمات مسموحة (`phrases.txt`، ومدخلات العبارات داخل قوائم اللهجات).
- **صيغة JSON:** كائنات عادية (بلا فواصل لاحقة)، تُحمَّل بـ `json.load`؛ ويجب أن تكون جداول التحويل كائنات من سلسلة إلى سلسلة؛ وملف الفئات كائناً من مصفوفات.
- **الترخيص:** تُوزَّع ملفات البيانات كجزء من حزمة `aranorm` بموجب **رخصة MIT** (انظر ملف `LICENSE`) — يمكنك إعادة استخدام قوائم الكلمات وإعادة توزيعها بالشروط نفسها. جُمعت القوائم لتجهيز المعالجة المسبقة للغة العربية الطبيعية (NLP)؛ ولا تلزم أية رخصة مدونة من طرف ثالث لاستخدامها.

---

## الخطوات التالية

- **[كلمات الوقف](stopwords.md)** — الأوضاع والنطاقات والسجل بعمق
- **[اللهجات](dialects.md)** — تصنيفات اللهجات وجداول التحويل قيد الاستخدام
- **[العربيزي](arabizi.md)** — محرك النقل الحرفي الذي تغذيه هذه الجداول
- **[نماذج التعلم الآلي والمحركات الخلفية الاختيارية](models.md)** — ما لا تستطيع الجداول القاعدية فعله، وماذا تثبّت حين تحتاج المزيد
- **[استكشاف الأخطاء وإصلاحها](troubleshooting.md)** — `DataLoadError` وتشخيص الملفات المفقودة
