# الأسئلة الشائعة (FAQ)

> **النسخة الإنجليزية:** [FAQ — الأسئلة الأكثر شيوعاً](../faq.md)

أجوبة عملية عن الأسئلة التي نسمعها أكثر من غيرها. عقلية عملية: سؤال مباشر، جواب مباشر.

---

## عام

### ما هو AraNorm؟

AraNorm مكتبة بايثون جاهزة للإنتاج (production-grade) لتطبيع النصوص العربية. تدعم الفصحى الحديثة (MSA) وأكثر من 8 لهجات، وتوفر بنية خط معالجة (pipeline) قابلة للتركيب، وتضم أكثر من 45 محللاً وواجهة سطر أوامر (CLI) من 52 أمراً، ولها **صفر تبعيات إلزامية في وقت التشغيل**.

### لماذا استخدام AraNorm بدلاً من PyArabic أو CAMeL Tools؟

| الميزة | AraNorm | PyArabic | CAMeL Tools |
|---------|:-------:|:--------:|:-----------:|
| واجهة خط معالجة (pipeline) موحدة | ✅ | ❌ | ❌ |
| صفر تبعيات إلزامية | ✅ | ✅ | ❌ |
| تطبيع اللهجات | ✅ | ❌ | ✅ |
| تنظيف نصوص وسائل التواصل | ✅ | ❌ | ❌ |
| محرك كلمات الوقف (8 لهجات) | ✅ | ❌ | ❌ |
| تحويل العربيزي (Arabizi) | ✅ | ❌ | ❌ |
| دفعات + غير متزامن + تدفق (streaming) | ✅ | ❌ | ❌ |
| حزمة التحليل | ✅ 45+ | ❌ | ✅ (ML) |
| واجهة سطر الأوامر (CLI) | ✅ | ❌ | ✅ |

تكمل AraNorm حزم أدوات تعلّم الآلة (ML) بدلاً من أن تحل محلها: استخدم النواة السريعة في كل مكان، وأضِف CAMeL Tools / Transformers عبر الحزم الإضافية الاختيارية (optional extras) عندما تحتاج إلى دقة بمستوى النماذج. كما أن AraNorm تحمل تلميحات الأنواع كاملةً (PEP 561، `py.typed`).

### ما إصدارات بايثون المدعومة؟

بايثون 3.9 و3.10 و3.11 و3.12 و3.13 — مُختبرة في التكامل المستمر (CI) على الخمسة جميعها.

### هل AraNorm مجانية؟ هل يمكنني استخدامها تجارياً؟

نعم. AraNorm مرخصة برخصة MIT — استخدمها في أي مكان، بما في ذلك المنتجات التجارية، مع بقاء الإسناد محفوظاً في ملف الرخصة.

---

## التثبيت

### هل أحتاج إلى أي حزم أخرى؟

لا. النواة خالية من التبعيات. تضيف الحزم الإضافية الاختيارية إمّا CAMeL Tools (تحديد اللهجة بالنموذج) أو Transformers (التطبيع العصبي):

```bash
pip install "aranorm[camel]"   # CAMeL Tools
pip install "aranorm[ml]"      # Transformers + PyTorch
pip install "aranorm[full]"    # everything
```

### لماذا يثبِّت الأمر `pip install "aranorm[ml]"` حزمة PyTorch؟

الحزمة الإضافية `ml` تفعّل التطبيع العصبي لـ CODA/MSA عبر HuggingFace Transformers، وهو ما يتطلب PyTorch. للاستخدام على المعالج فقط (CPU):

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install "aranorm[ml]"
```

### ظهر لي الخطأ `IntegrationUnavailableError` — ماذا يعني؟

طلبت ميزة تحتاج إلى حزمة إضافية اختيارية. تذكر رسالة الخطأ الحل الدقيق، مثل `pip install aranorm[camel]`. النواة لا ترفع هذا الخطأ أبداً — بل ترفعه فقط التكاملات المطلوبة صراحةً.

---

## الاستخدام

### كيف أطبّع النص بنداء واحد دون بناء pipeline؟

منذ 1.25.0 — استيراد واحد ونداء واحد وكل حقل من `PipelineConfig` كتجاوز بالكلمة المفتاحية:

```python
from aranorm import normalize

normalize("أهـــلاً شلونك حبيبي؟")
# 'اهلا شلونك حبيبي?'
normalize("مَرْحَبًا", remove_diacritics=False)
# 'مَرْحَبًا'
```

تحتاج تسمية اللهجة أو إحصاءات كلمات الوقف أيضاً؟ استخدم `normalize_detailed(text, ...)` — تُعيد `NormalizationResult` الكاملة. التفاصيل: [normalize.md](normalize.md).

### ما الفرق بين الإعدادات المسبقة (presets)؟

- `light` — الإملاء فقط (الألف/الهمزة/التشكيل/التطويل/الأرقام)؛ لا يُحذف أي شيء أبداً.
- `standard` — يضيف تنظيف عناوين URL/البريد الإلكتروني/HTML والتطبيع الكامل لعلامات الترقيم والمسافات. الخيار الافتراضي الأفضل.
- `deep` — يضيف دمج التكرار التعبيري (`ياااا` → `يا`). مناسب للنصوص المشوشة، وفهرسة البحث، وإزالة التكرار (deduplication).
- `social_media` — يزيل الإشارات (mentions)/الرموز التعبيرية (emojis)، ويدمج التكرارات، ويفعّل تلقائياً إزالة كلمات الوقف (كلمات الحشو، ولهجة الإنترنت، والكلمات الوظيفية بالعربيزي).

### كيف أطبّع النص دون إزالة التشكيل (diacritics)؟

```python
config = PipelineConfig(preset="standard", remove_diacritics=False)
```

### كيف أحافظ على الرموز التعبيرية مع الاستمرار في تنظيف النصوص الاجتماعية؟

```python
config = PipelineConfig(preset="social_media", clean_emojis=False)
```

### كيف أحذف كل شيء عدا العربية؟

```python
config = PipelineConfig(
    preset="standard",
    remove_non_arabic=True,      # keeps digits & punctuation by default
)
```

أو اقتصر على الحروف العربية المجردة فقط باستخدام المُعالِج (processor) مباشرة:

```python
from aranorm.processors import NonArabicProcessor
bare = NonArabicProcessor(keep_digits=False, keep_punctuation=False)
```

### ما دقة كشف اللهجة؟

الطريقة الاستدلالية (heuristic) المدمجة (دون تبعيات) تعطي درجات ثقة (confidence) سريعة ومعايرة جيداً، بدقة أعلى-1 (top-1) تتراوح عادةً بين ~70–80% عبر التسميات العشر. لدقة تتجاوز 90%، ثبّت CAMeL Tools وفعّل النموذج:

```python
from aranorm.stages.dialect_id import DialectIdentifier
identifier = DialectIdentifier(use_camel_tools=True)
```

### لماذا تكون اللهجة المكتشفة `MSA` بثقة 0.40؟

عندما لا يُعثر على أي علامات لهجة، يعود المعرِّف تحفظياً إلى `MSA @ 0.40` بدلاً من التخمين. درجة 0.40 تعني "يبدو محايداً/قريباً من الفصحى" — وليست كشفاً حقيقياً.

### هل يغيّر التطبيع المعنى؟

الإعدادات الافتراضية مصممة للحفاظ على المعنى. العلم الوحيد الذي يجب الحذر معه هو `normalize_taa_marbuta` (ة→ه)، الذي يمحو تمييزاً نحوياً — وهو معطل افتراضياً ولا ينبغي تفعيله إلا في أحمال المطابقة/البحث التي يحسِّن فيها الاستدعاء (recall).

### هل `process()` آمنة مع الخيوط (thread-safe)؟

نعم — خطوط المعالجة غير قابلة للتغيير بعد الإنشاء؛ يمكنك مشاركة خط معالجة واحد عبر الخيوط بحرية. وتدير واجهات برمجة الدفعات (batch APIs) مجمعات خيوطها الخاصة.

### كيف أعالج ملفاً كبيراً بكفاءة؟

```bash
# Millions of lines, resumable if it crashes:
aranorm stream run --source corpus.jsonl --output clean.jsonl \
    --checkpoint ckpt.json --workers 4

# Or a simpler batch:
aranorm batch --file large.txt --format jsonl --output out.jsonl --workers 4
```

في بايثون، تبث `process_iter()` النتائج بذاكرة ثابتة؛ ويضيف `StreamingSession` الأمان ضد الانهيارات عبر نقاط تفتيش ذرّية (atomic checkpoints)؛ راجع [دليل المعالجة المتدفقة](streaming.md).

### كيف ألخّص مجموعة كاملة من المستندات العربية بنداء واحد؟

`corpus_summarize(texts)` (منذ 1.63.0) — نداء واحد على أي مكرّر من مستندات
`str` يعيد ملخصات استخلاصية لكل مستند (صفر انحراف مع `summarize(t)`)،
والضغط الكلمي المجمّع، ومتوسط الضغط فوق المستندات ذات الدليل، ونقطتا الفرز
الأكثر إسهاباً / الأكثر إيجازاً، والكلمات المفاتيح المهيمنة. والمستندات
العديمة أي حرف عربي تُبلَّغ *بلا دليل تلخيص* بدل ضغط 0.0 زائف. راجع
[دليل تلخيص المجموعة](corpus_summarize.md) وأمر
`aranorm summaryreport -f FILE [--json]` في سطر الأوامر.

### كيف أدقّق إملائياً مجموعة كاملة من المستندات العربية بنداء واحد؟

`corpus_spelling(texts)` (منذ 1.64.0) — نداء واحد على أي مكرّر من مستندات
`str` يعيد أحكاماً إملائية لكل مستند (صفر انحراف مع `analyze_spelling(t)`:
النص المصحَّح `corrected_text` والتصحيحات بفئاتها ونسبة السلامة
`correct_ratio`)، ومعدل الخطأ على مستوى المجموعة (إجمالي التصحيحات
المطبَّقة / إجمالي الكلمات العربية فوق المستندات ذات الدليل)، والتصحيحات
المهيمنة بتواتر الحدوث، ومزيج الفئات hamza/waw/alef/typo المجمّع. والمستندات
العديمة أي حرف عربي تُبلَّغ *بلا دليل إملائي* بدل نسبة سلامة 1.0 زائفة. راجع
[دليل التدقيق الإملائي للمجموعة](corpus_spelling.md) وأمر
`aranorm spellingreport -f FILE [--json]` في سطر الأوامر.

### هل يمكنني استخدام AraNorm مع pandas / scikit-learn / spaCy / HuggingFace؟

نعم — توجد محوّلات (adapters) من الدرجة الأولى للأربعة جميعها. راجع [دليل التكاملات](integrations.md).

### كيف أقتبس AraNorm في ورقة بحثية؟

استخدم ملف `CITATION.cff` الموجود في جذر المستودع (يعرض GitHub منه زر "Cite this repository").

---

## تفاصيل السلوك

### لماذا تتحول ى إلى ي بينما لا تتحول ة إلى ه افتراضياً؟

يستخدم الكتّاب العرب ى/ي بالتبادل في النصوص غير المشكّلة (عمري/عمرى)، لذا فتوحيدهما آمن في الغالب الأعم. أما ة/ه فتحملان معلومات نحوية حقيقية (فاعلة مقابل فاعل)، ولذا فإن توحيدهما مقايضة مقصودة اختيارية (opt-in).

### لماذا اختفت عناوين URL بينما احتفظت `#hashtags` بكلماتها؟

ينزع `clean_hashtags` علامة `#` وحدها — فالكلمة عادةً إشارة مفيدة لا ضجيجاً. أما `remove_hashtags` (في مسارات العمل بأسلوب `remove_non_arabic`) فيحذف الرمز اللغوي (token) بالكامل.

### ماذا يعرض `steps_trace`؟

أزواج `(processor, action)` الدقيقة التي نُفذت لنص واحد، بترتيبها — الحقيقة الأرضية (ground truth) لما فعله خط المعالجة:

```python
config = PipelineConfig(preset="standard", emit_steps_trace=True)
result = pipeline.process(text)
result.steps_trace   # [("remove_urls", "cleaned"), ("normalize_alef", "normalized"), ...]
```

### أين أبلّغ عن خلل أو أطلب ميزة؟

في [GitHub Issues](https://github.com/Alqudimi/AraNorm/issues) — مع إصدار AraNorm لديك (`aranorm version`)، وإصدار بايثون، ومثال قابل لإعادة الإنتاج بأدنى قدر. أما المسائل الأمنية فاتبع [SECURITY.md](../../SECURITY.md) بدلاً من ذلك.
