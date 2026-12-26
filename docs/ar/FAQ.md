<div dir="rtl">

# الأسئلة الشائعة المختصرة — AraNorm

> أسئلة شائعة افتتاحية. الأسئلة الشائعة العميقة الكاملة (أكثر من 30 سؤالاً بإجابات منفَّذة) في [faq.md](faq.md).

## عام

**س: ما هي AraNorm في سطر واحد؟**
ج: تطبيع وتحليل نصوص عربية بجودة إنتاجية: فصحى و7 مجموعات لهجية وعربيزي و41 معالجاً و60 أداة تحليل (27 محركاً + 33 دالة فورية) وإشتقاق وتجذيع وواجهة سطر من 53 أمراً وخادم HTTP — بصفر تبعيات إلزامية / Production-grade Arabic text normalization and analysis: MSA, 7 dialect groups, Arabizi, 41 processors, 60 analysis entry points, lemmatization & stemming, a 52-command CLI and an HTTP server — with zero mandatory dependencies.

**س: هل هو مجاني؟ بأي رخصة؟**
ج: نعم — رخصة MIT. انظر [LICENSE](../../LICENSE).

**س: من يصونه؟**
ج: [Abdulaziz Mohammed Alqudimi](https://github.com/Alqudimi) (Alqudimi Technology). المساهمات المجتمعية مرحب بها عبر طلبات الدمج.

**س: هل أستطيع استخدامه في مشاريع تجارية؟**
ج: نعم — رخصة MIT تسمح بالاستخدام التجاري والتعديل والتوزيع؛ مع الإبقاء على إشعار الرخصة.

**س: من أين أحصل عليه؟**
ج: [PyPI](https://pypi.org/project/aranorm/) — `pip install aranorm` (الإصدار الحالي: 1.67.0).

## التثبيت والتهيئة

**س: فشل أمر التثبيت. ماذا أفحص أولاً؟**
ج: (1) أن بايثون 3.9 أو أحدث (`python --version` — مُختبَر حتى 3.13)، (2) أن نسخة pip لديك حديثة نسبياً (`pip install --upgrade pip`)، (3) أن شبكتك/وسيطك يسمح بتنزيل PyPI. ثم اقرأ نص الخطأ حرفياً — AraNorm بصفر تبعيات إلزامية، ففشل التثبيت شبه دائماً مشكلة بيئة.

**س: هل أحتاج ملف `.env` أو مفاتيح API؟**
ج: **لا.** AraNorm لا يحتاج أسراراً ولا حسابات ولا ملفات إعدادات للتشغيل. الإعدادات هي الإعدادات المسبقة، وملفات `--config` بصيغة JSON/YAML، وخيارات سطر الأوامر — انظر [configuration.md](configuration.md).

**س: ما الحزم الاختيارية (extras) الموجودة وماذا تحتاج؟**
ج: خلفيات الإشتقاق: `"aranorm[sinatools]"` (Alma/Qabas)، `"aranorm[camel]"` (CAMeL Tools MLE)، `"aranorm[farasa]"` (يحتاج Java + ثنائيات QCRI). خلفيات التجذيع: `"aranorm[tashaphyne]"`، `"aranorm[arlstem]"` (NLTK)، إضافة إلى Farasa. تقنين CODA العصبي: `"aranorm[models]"` (Transformers). الخلفيات المدمجة لا تحتاج شيئاً. التفاصيل: [SETUP.md](SETUP.md) و[lemmatization-stemming.md](lemmatization-stemming.md).

**س: ويندوز/ماك/لينكس؟**
ج: جميعها تعمل — الحزمة بايثون خالص بلا أجزاء مترجمة. مصفوفة CI تعمل على لينكس (3.9–3.13)؛ وماك وويندوز مدعومان بالكود نفسه. على ويندوز يُفضَّل WSL2 أو `chcp 65001` لمخرجات UTF-8 صحيحة.

## الاستخدام

**س: أين الأوامر القابلة للتشغيل؟**
ج: [GUIDE.md](GUIDE.md) لجولة شاملة، و[cli.md](cli.md) لجميع الأوامر الخمسين، و[api.md](api.md) لواجهة بايثون. وكلاء الذكاء الاصطناعي: اقرأوا [llms.txt](../../llms.txt) و[llms-full.txt](../../llms-full.txt) في جذر المستودع.

**س: كيف أحلل مجموعة كاملة من المستندات العربية بنداء واحد؟**
ج: عائلة تقارير المجموعة بنداء واحد — 17 سطحاً، كل منها يجيب عن سؤال توجيه واحد: `corpus_roots(texts)` (أي المستندات غني الجذور/القولبي، والمفردات الاشتقاقية للمجموعة)، و`corpus_idioms(texts)` (أي المستندات تميل للتعابير الثابتة وأي الصيغ والفئات تهيمن)، إضافة إلى `corpus_topics()` و`timeline()` و`corpus_sentiment()` و`corpus_emotions()` و`corpus_entities()` و`corpus_readability()` و`corpus_dialects()` و`corpus_style()` و`corpus_keywords()` و`corpus_complexity()` و`corpus_quality()` و`corpus_summarize()` و`corpus_spelling()` و`corpus_fillers()` و`corpus_loanwords()`. كل سطح يشغّل المحرّك الفردي نفسه (صفر انحراف)، ويُبين الانقسام الصادق بين ذوي الدليل وغير ذويه، ويحمل `to_dict()`/`to_json()`. وCLI: أوامر `*report` المقابلة (`rootsreport` و`idiomsreport` و...).


**س: كيف أتحقق من الإصدار المثبَّت؟**
ج: `aranorm version` (**أمر فرعي**، وليس `--version`) — يطبع `aranorm 1.67.0` للإصدار الحالي.

**س: النص العربي يبدو معكوساً/مشوهاً في طرفيتي.**
ج: طرفيتك هي السبب، لا المكتبة — AraNorm يصدر UTF-8 صحيحاً. استخدم طرفية تدعم bidi أو اعرض مخرجات `--json` التي لا تهرب شيئاً وتحفظ الترتيب المنطقي.

**س: سلوكٌ ما يختلف عمّا هو موثق.**
ج: هذا خطأ توثيق — رجاءً [افتح مشكلة](https://github.com/Alqudimi/AraNorm/issues/new/choose) مع إصدار بايثون والأمر والمخرج الدقيق.

## التطوير

**س: كيف أشغّل حزمة الاختبارات؟**
ج: `pip install -e ".[dev]"` ثم `pytest -q` — 2,698 اختباراً تجري في أقل من دقيقة على حاسوب محمول. بوابات الجودة: `flake8 src tests && mypy src && black --check src tests --line-length=120`.

**س: ما الفرق بينه وبين أدوات NLP العربية الأخرى؟**
ج: حزمة واحدة موصوفة الأنواع بدل كومة أدوات متعارضة — تطبيع وعربيزي ولهجات وكلمات وقف وإشتقاق وتجذيع و60 أداة تحليل وخدمة HTTP في تثبيت واحد بلا اعتماديات، بمخرجات حتمية وسطح llms.txt لوكلاء الذكاء الاصطناعي. جدول المقارنة: [README.md](../../README.md).

---

صيانة وتطوير [Abdulaziz Mohammed Alqudimi](https://github.com/Alqudimi) · Alqudimi Technology · abodx1234freey@gmail.com

</div>
