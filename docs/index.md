# AraNorm Documentation — التوثيق

**AraNorm** — Production-grade Arabic text normalization for MSA, dialects, Arabizi, and social media.
**أرَنورم** — مكتبة احترافية لتطبيع النصوص العربية: الفصحى، اللهجات، العربيزي، ووسائل التواصل.

Version 1.15.1 · Python 3.9 – 3.13 · MIT License · 28 guides + full Arabic set

> **بالعربية؟** التوثيق الكامل بالعربية (28 دلياً + الفهرس) في **[docs/ar/](ar/index.md)**.

---

## أين أبدأ؟ | Where do I start?

| أنت... | You are... | ابدأ هنا | Start here |
|---|---|---|---|
| مستخدم جديد أريد التجربة سريعاً | New — want results in 5 minutes | **[Getting Started](getting-started.md)** | Installation + first pipeline |
| أريد وصفات جاهزة للنسخ | Want copy-paste recipes | **[Cookbook](cookbook.md)** | 101 verified recipes |
| أعرف ما أريد، أحتاج الإعدادات | Know the goal, need the knobs | **[Configuration](configuration.md)** | Every `PipelineConfig` field |
| أريد فهم المعالجات كلها | Want every processor explained | **[Processors](processors.md)** | All 48 processors |
| أعمل على الكلمات الوقفية | Working with stop words | **[Stop Words](stopwords.md)** | Modes, scopes, dialects, domains |
| أتعامل مع اللهجات والعربيزي | Handling dialects & Arabizi | **[Dialects](dialects.md)** + **[Arabizi](arabizi.md)** | ID, codafication, transliteration |
| أحلل نصوصاً | Analyzing text | **[Analysis Toolkit](analysis.md)** | 45+ analyzers |
| أفضل سطر الأوامر | Prefer the terminal | **[CLI Reference](cli.md)** | All 44 commands |
| أنشر خدمة HTTP | Serving HTTP | **[Server](server.md)** + **[Deployment](deployment.md)** | Endpoints + production ops |
| أعالج مليون مستند | Processing a million docs | **[Streaming](streaming.md)** | Resumable sessions |
| أدمج مع أدواتي | Integrating with my stack | **[Integrations](integrations.md)** | pandas/sklearn/spaCy/NLTK/HF |
| أبحث عن دالة معينة | Looking for a specific symbol | **[API Reference](api.md)** | Complete API surface |

---

## الدليل الكامل | Full guide list (28)

### البدء | Getting started

- **[Getting Started](getting-started.md)** — التثبيت، أول pipeline، المفاهيم الأساسية / Installation, first pipeline, core concepts
- **[Configuration](configuration.md)** — كل خيار في `PipelineConfig` و `ResourceLimits` / Every option with examples
- **[Cookbook](cookbook.md)** — 101 وصفة مُتحقق منها لكل السيناريوهات / 101 verified recipes for every scenario

### الميزات الأساسية | Core features

- **[Processors](processors.md)** — المعالجات الـ 48: التنظيف، التطبيع الإملائي، المنصات / All 48 processors
- **[Stop Words](stopwords.md)** — محرك الكلمات الوقفية: 4 أوضاع، نطاقات، 8 لهجات، مجالات / The stop-word engine
- **[Dialects & Codafication](dialects.md)** — 10 مناطق، تحديد اللهجة، التقنين، التحويل للفصحى / 10 regions, ID, CODA/MSA targets
- **[Arabizi](arabizi.md)** — جداول التحويل الحقيقية، اختصارات الدردشة / Real mapping tables, chat abbreviations
- **[Analysis Toolkit](analysis.md)** — 45+ محللاً: الجودة، المشاعر، المقروئية، الترابط، البلاغة / 45+ analyzers

### الواجهات والأدوات | Interfaces & tools

- **[CLI Reference](cli.md)** — واجهة سطر الأوامر الكاملة بجميع الأوامر والأعلام / The complete CLI
- **[HTTP Server](server.md)** — كل نقاط النهاية مع أمثلة curl وPython / Every endpoint with examples
- **[Streaming](streaming.md)** — جلسات معالجة قابلة للاستئناف بنقاط تفتيش ذرّية / Crash-safe resumable sessions
- **[Deployment](deployment.md)** — الخادم، إعادة التحميل الحي، Docker، systemd، المراقبة / Production deployment
- **[Models & Backends](models.md)** — نماذج CAMeL و Transformers اختيارياً / CAMeL & Transformers, opt-in
- **[Integrations](integrations.md)** — pandas، scikit-learn، spaCy، NLTK، HuggingFace / Library integrations
- **[Examples Gallery](examples.md)** — 20 مثالاً قابلاً للتشغيل / 20 runnable examples

### المرجع | Reference

- **[API Reference](api.md)** — الواجهة البرمجية الكاملة / The complete API surface
- **[Architecture](architecture.md)** — تصميم المكتبة: المراحل، السجل، العقود / Library design
- **[Data Files](data-files.md)** — الـ 25 ملفاً المضمّنة وصيغها وعدّها / The 25 bundled files & formats
- **[Performance](performance.md)** — أرقام الأداء وممارسات التسريع / Throughput numbers & practices
- **[Migration Guide](migration.md)** — الترقية بين الإصدارات / Upgrading between versions
- **[Glossary](glossary.md)** — 159 مصطلحاً عربياً/إنجليزياً / 159-term AR/EN glossary

### المساعدة والسياسات | Help & policy

- **[FAQ](faq.md)** — الأسئلة الأكثر شيوعاً / Frequently asked questions
- **[Troubleshooting](troubleshooting.md)** — تشخيص الأخطاء الشائعة وحلولها / Diagnosing common errors
- **[Security](security.md)** — نموذج التهديد، التحصين، الإبلاغ عن الثغرات / Threat model & hardening

### للمساهمين | For contributors

- **[Development Guide](development.md)** — بيئة التطوير، إضافة المعالجات والأوامر، عملية الإصدار / Dev env, extending, releases
- **[Testing Guide](testing.md)** — 2,300+ اختبار وكيفية كتابة اختبارات جديدة / The suite & conventions
- **[Style Guide](style-guide.md)** — معايير الكود والتوثيق / Code & documentation standards
- [CONTRIBUTING.md](../CONTRIBUTING.md) — كيف تساهم / How to contribute
- [SECURITY.md](../SECURITY.md) — الإبلاغ عن الثغرات / Reporting vulnerabilities

---

## بالعربية | Full Arabic set

جميع الأدلة أعلاه مترجمة بالكامل إلى العربية بنفس البنية والأمثلة:
Every guide above has a complete Arabic mirror with identical structure and code samples:

**[الفهرس العربي الكامل — docs/ar/](ar/index.md)** (28 دلياً + الفهرس)

---

## نظرة سريعة على المكتبة | Library at a glance

```
من نص عربي فوضوي                إلى نص نظيف موحد + معلومات غنية
From messy Arabic text           to clean unified text + rich signals

  "أهـــلاً شلونك حبيبي؟ 😊 https://t.co/abc 2na bsokra"
                    │
                    ▼
        ArabicNormalizationPipeline
                    │
                    ▼
  "اهلا كيف حالك حبيبي؟"  + dialect: GLF (0.87)
                         + applied_steps: [...]
                         + stop_words_found: {...}
```

- **صفر تبعيات إلزامية** | Zero mandatory dependencies — النواة بايثون قياسي فقط / pure standard library
- **48 معالجاً** | 48 processors — تنظيف وتطبيع لكل جانب من النص / cleaning & normalization for every text aspect
- **45+ محللاً** | 45+ analyzers — من المشاعر إلى البلاغة العربية / from sentiment to Arabic rhetoric
- **8 لهجات** | 8 dialects — كلمات وقفية محلية لكل لهجة / per-dialect stop-word lists
- **44 أمر CLI** | 44 CLI commands
- **اختبارات** | Tests — أكثر من 2,300 اختبار / 2,300+ tests

## الروابط | Links

- **PyPI**: <https://pypi.org/project/aranorm/>
- **GitHub**: <https://github.com/Alqudimi/AraNorm>
- **Issues**: <https://github.com/Alqudimi/AraNorm/issues>
- **Changelog**: [CHANGELOG.md](../CHANGELOG.md)
