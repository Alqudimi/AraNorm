# المعالجات — دليل المعالجات الكامل

> **النسخة الإنجليزية:** [Processors — دليل المعالجات الكامل](../processors.md)

كل تحويل في AraNorm هو **مُعالِج (processor)**: صنف صغير أحادي الغرض يحمل اسمًا مُسجَّلًا. تُركِّب المراحل (stages) المعالجات بترتيب ثابت، ويُركِّب خط المعالجة (pipeline) المراحل. يوثِّق هذا الدليل المعالجات جميعها — ماذا تفعل، ومتى تُستخدم، وماذا تُنتج.

```python
from aranorm.processors import ALEFProcessor

processor = ALEFProcessor()
output = processor.process("أحمد إبراهيم", context=None)
```

---

## جدول المحتويات

1. [كيف تعمل المعالجات](#كيف-تعمل-المعالجات)
2. [سجل المعالجات `ProcessorRegistry`](#سجل-المعالجات-processorregistry)
3. [معالجات تنظيف المحتوى](#معالجات-تنظيف-المحتوى)
4. [معالجات التطبيع الإملائي](#معالجات-التطبيع-الإملائي)
5. [معالجات البنية والمسافات](#معالجات-البنية-والمسافات)
6. [معالجات كلمات الوقف](#معالجات-كلمات-الوقف)
7. [معالجات الإثراء](#معالجات-الإثراء)
8. [معالجات مخصصة للمنصات](#معالجات-مخصصة-للمنصات)
9. [المعالجات على مستوى النص](#المعالجات-على-مستوى-النص)
10. [ترتيب تركيب المراحل](#ترتيب-تركيب-المراحل)
11. [كتابة معالجك الخاص](#كتابة-معالجك-الخاص)

---

## كيف تعمل المعالجات

يُنفِّذ كل مُعالِج العقد (contract) `Processor` المكوَّن من طريقتين:

```python
class Processor(ABC):
    name: str = "processor"

    @abstractmethod
    def process(self, text: str, context: Optional[ProcessorContext] = None) -> str:
        """Transform text and record the step in the context."""
```

- **`process(text, context)`** تُعيد السلسلة النصية بعد تحويلها — فالمعالجات دوال نقية من نص إلى نص.
- **`ProcessorContext`** يجمع `applied_steps` والبيانات الوصفية أثناء مرور النص عبر خط المعالجة؛ ومن خلاله تُملأ `NormalizationResult.applied_steps`. ومع تفعيل `emit_steps_trace=True`، يسجِّل السياق أيضًا أثرًا (trace) مرتَّبًا من أزواج `(processor, action)`.
- معظم المعالجات ترث من `TextProcessor` (يتحقق من صحة المُدخل عبر `validate_text` ثم يستدعي دالتك `transform()`) أو من `RegexProcessor` (نمط → استبدال) — وكلاهما يتولى تسجيل السياق نيابةً عنك.

## سجل المعالجات `ProcessorRegistry`

يمكن اكتشاف المعالجات بأسمائها عبر سجل (registry) آمن مع الخيوط:

```python
from aranorm.core import ProcessorRegistry, ProcessorFactory

registry = ProcessorRegistry()
registry.names()          # all registered processor names, alphabetical
registry.get("normalize_alef")   # → the ALEFProcessor class
registry.contains("normalize_alef")  # True

factory = ProcessorFactory(registry)
processor = factory.create("normalize_alef")   # ready-to-use instance
```

يمكن اكتشاف الإضافات (plugins) من الحزم المثبتة عبر مجموعة نقاط الإدخال (entry-point) المسماة `aranorm.processors` (الأمر `aranorm plugins --strict` في واجهة سطر الأوامر). أما الأسماء غير المعروفة فترفع الاستثناء `ProcessorNotFoundError` مصحوبًا بقائمة الأسماء المتاحة.

---

## معالجات تنظيف المحتوى

إزالة الضوضاء. هذه المعالجات لا تعيد أبدًا كتابة الكلمات التي تبقى في النص.

| صنف المعالج | الاسم المُسجَّل | الأثر |
|---|---|---|
| `URLProcessor` | `remove_urls` | حذف روابط `http(s)://…` و `www.…` |
| `EmailProcessor` | `remove_emails` | حذف عناوين البريد الإلكتروني |
| `MentionProcessor` | `remove_mentions` | حذف الإشارات بصيغة `@username` |
| `HashtagProcessor` | `remove_hashtags` | حذف علامة `#` وحدها — وتبقى الكلمة |
| `HTMLProcessor` | `remove_html_tags` | حذف وسوم HTML البسيطة مع الإبقاء على المحتوى |
| `EmojiProcessor` | `remove_emojis` | حذف نقاط ترميز الإيموجي (دون أي مكتبة خارجية) |
| `NonArabicProcessor(keep_digits=True, keep_punctuation=True)` | `remove_non_arabic` | الإبقاء على الحروف العربية فقط (+ الأرقام/الترقيم حسب الإعداد) |
| `EnglishProcessor` | `remove_english` | حذف الكلمات والحروف اللاتينية |

```python
from aranorm.processors import URLProcessor, MentionProcessor

cleaner = URLProcessor()
cleaner.process("زوروا https://example.com الآن")
# 'زوروا  الآن'

mentions = MentionProcessor()
mentions.process("شكراً @ahmed على الإطراء")
# 'شكراً  على الإطراء'
```

---

## معالجات التطبيع الإملائي

توحيد الإملاء. وهي ثابتة عند التكرار (idempotent): تشغيلها مرتين لا يغيِّر شيئًا في المرة الثانية.

| صنف المعالج | الاسم المُسجَّل | الأثر |
|---|---|---|
| `UnicodeProcessor` | `normalize_unicode` | تطبيع توافق Unicode وفق NFKC |
| `LigaturesProcessor` | `normalize_ligatures` | فك الحروف المركبة الشكلية (ligatures) ﻻ ﻷ ﻹ ﻵ |
| `ALEFProcessor` | `normalize_alef` | أ إ آ ٱ → ا |
| `AlefMaqsuraProcessor` | `normalize_alef_maqsura` | ى → ي |
| `TaaMarbutaProcessor` | `normalize_taa_marbuta` | ة → ه |
| `HamzaProcessor` | `normalize_hamza` | ؤ، ئ → ء |
| `DiacriticsProcessor` | `normalize_diacritics` | إزالة الحركات والشدة والسكون والعلامات القرآنية |
| `TatweelProcessor` | `normalize_tatweel` | إزالة الكشيدة ـ |
| `DigitsProcessor` | `normalize_digits` | ٠-٩ و ۰-۹ → 0-9 |
| `PunctuationProcessor` | `normalize_punctuation` | ، ؛ ؟ ٪ «» → ما يكافئها في ASCII؛ وحذف المحارف ذات العرض الصفري |
| `ArabiziProcessor` | `normalize_arabizi` | `2na 3ndi 7aga` → الحروف العربية |

```python
from aranorm.processors import ALEFProcessor, DiacriticsProcessor, ArabiziProcessor

ALEFProcessor().process("أحمد إبراهيم")     # احمد ابراهيم
DiacriticsProcessor().process("مُحَمَّد")      # محمد
ArabiziProcessor().process("2na 3ndi 7aga")  # انا عندي حاجه
```

يتبع تحويل العربيزي (Arabizi) الاصطلاحات الرقمية القياسية: `2`→ء/ق الحلقية، `3`→ع، `7`→ح، `5`/`kh`→خ، `9`→ص، `sh`→ش، وتمثيل الحروف الطويلة بحروف علة مكرَّرة، وهكذا.

---

## معالجات البنية والمسافات

| صنف المعالج | الاسم المُسجَّل | الأثر |
|---|---|---|
| `WhitespaceProcessor` | `normalize_whitespace` | ضغط تسلسلات المسافات المتتالية → مسافة واحدة، مع التقليم |
| `SpacingProcessor` | `fix_spacing` | لا مسافة قبل علامات الترقيم، ومسافة واحدة بعدها |
| `RepeatedCharsProcessor(limit=2)` | `normalize_repeated_chars` | ضغط التكرارات التعبيرية مع الإبقاء على `limit`: هاااااي → هااي |
| `RepeatedPunctuationProcessor` | `remove_extra_punctuation` | ؟؟؟؟ → ؟ |

```python
from aranorm.processors import RepeatedCharsProcessor

RepeatedCharsProcessor(limit=2).process("هاااااااي")
# 'هااي'
```

---

## معالجات كلمات الوقف

ستة محركات متخصصة، من البسيط إلى الصرفي (morphological). الدلالات الكاملة في [دليل كلمات الوقف](stopwords.md).

| صنف المعالج | الاسم المُسجَّل | ما الذي يزيله |
|---|---|---|
| `StopWordsProcessor(config=None, registry=None)` | `stop_words_processor` | المحرك الرئيسي — 4 أوضاع × 4 نطاقات، مع إسناد حسب الفئة/اللهجة |
| `DialectStopProcessor(dialects, registry=None)` | `dialect_stop_processor` | كلمات وقف الفصحى + كلمات الوقف الخاصة باللهجات للرموز المحددة |
| `DomainStopProcessor(domains, include_universal=True)` | `domain_stop_processor` | كلمات وقف المجالات (قانوني/طبي/إخباري/ديني) + القائمة الشاملة |
| `PhraseStopProcessor(extra_phrases=None, mode="remove")` | `phrase_stop_processor` | عبارات وقف متعددة الكلمات ("إن شاء الله"، "في الحقيقة") |
| `MorphologicalStopProcessor(include_clitic_forms=True, include_verb_forms=True)` | `morphological_stop_processor` | كلمات الوقف + جميع الصيغ المصرَّفة (تصريفات كان، وحروف الجر المتصلة (cliticized)، والصيغ المجردة من «ال») |
| `ContextAwareProcessor(preserve_negation=True, preserve_emphasis=False)` | `context_aware_stop_words` | إزالة حساسة للسياق — تُبقي النفي الحقيقي (لا) و«إن» التوكيدية، وتحذف الاستخدامات الاصطلاحية |
| `ArabiziStopProcessor(registry=None)` | `arabizi_stop_processor` | كلمات الوظيفة بالعربيزي (`2na`، `3nd`) والرموز الرقمية الخالصة |
| `InternetStopProcessor(registry=None)` | `internet_stop_processor` | عامية الإنترنت وأسلوب الليت (leet) (`www`، `lol`، `http`) وأجزاء عناوين URL المجردة |

```python
from aranorm.processors import StopWordsProcessor, ContextAwareProcessor

engine = StopWordsProcessor()                    # remove/universal defaults
engine.process("أنا ذهبت إلى السوق")              # 'ذهبت السوق'
engine.process_detailed("أنا ذهبت إلى السوق")     # StopWordsResult with full stats

context_aware = ContextAwareProcessor(preserve_negation=True)
context_aware.process("ما ذهبت إلى السوق")        # negation ما kept
```

---

## معالجات الإثراء

تصنيف الرموز الخاصة أو توحيدها بدلًا من حذفها.

| صنف المعالج | الاسم المُسجَّل | الأوضاع | الأثر |
|---|---|---|---|
| `CurrencyProcessor(mode="normalize")` | `normalize_currency` | `normalize`/`remove`/`keep` | `50 ريال` → `50 SAR`؛ أو إزالة جميع الإشارات إلى العملات |
| `DateTimeProcessor(mode="normalize")` | `normalize_datetime` | `normalize`/`remove` | التواريخ الهجرية/الميلادية والأوقات → الرموز `MONTH_01` و `DATE_…` و `TIME_…` و `TODAY` |
| `PhoneProcessor(mode="remove")` | `remove_phone_numbers` | `remove`/`mask`/`normalize` | أرقام الهواتف الخليجية/الشامية/المصرية/الدولية → إزالة، أو `[PHONE]`، أو صيغة موحدة |
| `NumberWordsProcessor(replace_ordinals=True)` | `number_words` | — | الأعداد المكتوبة بالحروف → أرقام: `خمسة وعشرون` → `25` |
| `SpellingProcessor()` | `spelling_correction` | — | تصحيحات حتمية للأخطاء الشائعة: `بالزبط`→`بالضبط`، `مسئول`→`مسؤول` |

```python
from aranorm.processors import CurrencyProcessor, NumberWordsProcessor

CurrencyProcessor(mode="normalize").process("دفعت 50 ريال فقط")
# 'دفعت 50 SAR فقط'

NumberWordsProcessor().process("قرأت خمسة وعشرين كتاباً")
# 'قرأت 25 كتاباً'
```

---

## معالجات مخصصة للمنصات

صُمِّمت خصيصًا لطبيعة كل منصة.

| صنف المعالج | الاسم المُسجَّل | الأثر |
|---|---|---|
| `TwitterNormalizer(remove_rt=True, expand_hashtags=True, remove_mentions=True, remove_via=True, remove_thread_markers=True)` | `normalize_twitter` | تجريد بادئات `RT`/`via` وعلامات السلاسل والإشارات؛ وتوسيع الوسوم (hashtags) |
| `WhatsAppNormalizer(expand_abbreviations=True, remove_media_markers=True, remove_formatting=True)` | `normalize_whatsapp` | توسيع اختصارات المحادثة، وتجريد علامات الوسائط وصيغ التنسيق `*bold* _italic_ ~strike~` |
| `ChatNormalizer(normalize_laughter=True, expand_abbreviations=True, fix_common_errors=True)` | `normalize_chat` | ضغط الضحك `ههههه`/`lol`، وتوسيع الاختصارات، وتصحيح `اللة`→`الله` |

```python
from aranorm.processors import TwitterNormalizer

twitter = TwitterNormalizer()
twitter.process("RT @user: ممتاز! #السعودية https://t.co/x")
# 'ممتاز! السعودية'
```

---

## المعالجات على مستوى النص

إصلاحات على مستوى الجملة تتجاوز الحروف المفردة.

| صنف المعالج | الاسم المُسجَّل | الأثر |
|---|---|---|
| `RedundancyProcessor` | `redundancy_cleaner` | إزالة محارف Unicode ذات العرض الصفري/غير المرئية، وضغط المسافات والكشيدة الزائدة |
| `SentenceNormalizerProcessor(fix_punctuation_spacing=True, remove_directional_marks=True)` | `sentence_normalizer` | `كيف حالك ؟` → `كيف حالك؟`؛ مع تجريد علامات الاتجاه LTR/RTL |

---

## ترتيب تركيب المراحل

يُركِّب خط المعالجة المعالجات عبر ثلاث مراحل، لكل منها **ترتيب ثابت وحتمي (deterministic)**:

**ContentCleaner** (لا تعمل إلا الأعلام المفعَّلة):
`HTML → URLs → emails → mentions → hashtags → emojis → non-Arabic → English → whitespace`

**OrthographicNormalizer**:
`Arabizi → Unicode → ligatures → alef → alef-maqsura → taa-marbuta → hamza → diacritics → tatweel → digits → punctuation → repeated chars → extra punctuation → spacing → whitespace`

**DialectProcessor** (عند ضبط `dialect_target`): تحديد اللهجة → التطبيع وفق CODA/MSA.

هذا الترتيب قرار متعلق بالصحة: فالعربيزي مثلًا يعمل أولًا (قبل أن تُحذف الحروف اللاتينية)، والتشكيل قبل الهمزة (كي تظهر الصيغ الحاملة)، والأرقام قبل الترقيم (كي لا تُحسب الأرقام العربية الهندية ترقيمًا بالخطأ).

---

## كتابة معالجك الخاص

أنشئ صنفًا فرعيًا من `TextProcessor`، ونفِّذ `transform()`، ثم سجِّله:

```python
from aranorm.processors._base import TextProcessor
from aranorm.core import ProcessorRegistry


class SmileysToTextProcessor(TextProcessor):
    """Convert emoticons to sentiment words."""

    name = "smileys_to_text"

    def transform(self, text: str) -> str:
        return text.replace(":-)", " سعيد").replace(":-(", " حزين")


registry = ProcessorRegistry()
registry.register("smileys_to_text", SmileysToTextProcessor)
processor = registry.get("smileys_to_text")()
processor.process("فزت :-)")
# 'فزت  سعيد'
```

لتوزيع المعالجات كإضافات (**plugins**)، اعرضها تحت مجموعة نقاط الإدخال (entry-point) المسماة `aranorm.processors` في ملف `pyproject.toml`؛ عندها يكتشفها الأمر `aranorm plugins --strict` في أي بيئة تكون حزمتك مثبتة فيها.

---

## الخطوات التالية

- [الإعدادات](configuration.md) — أي الأعلام تُفعِّل أي المعالجات
- [كلمات الوقف](stopwords.md) — تعمُّق في عائلة معالجات كلمات الوقف
- [المرجع المعمّق للمعالجات](processors-reference.md) — لكل معالج: الغرض، الخيارات، أمثلة محقّقة، الحالات الحدية
- [مرجع الواجهة البرمجية](api.md) — التواقيع الدقيقة للمُنشئات (constructors)
