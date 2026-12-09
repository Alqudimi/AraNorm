<div dir="rtl">

# حل المشاكل — AraNorm

> دليل حل المشاكل الافتتاحي. الدليل العميق — كل استثناء، كل رسالة خطأ، كل نمط استرداد، كلها مُلتقطة من تنفيذات حقيقية — في [error-handling.md](error-handling.md).

## قبل أن تبدأ

1. **اقرأ الخطأ الفعلي** — السطران الأول والأخير يحملان معظم الإشارة.
2. **أعد إنتاجه** — ابحث عن أصغر نص/أمر يطلقه.
3. **دوّن بيئتك** — نظام التشغيل، إصدار بايثون (`python --version`)، إصدار AraNorm (`aranorm version`).

## التشخيص السريع

```bash
aranorm version                                  # هل الحزمة مثبتة وعلى PATH؟
echo "أَهلاً بكم" | aranorm normalize --preset standard   # هل خط المعالجة الأساسي يعمل؟
python -m aranorm.cli version                    # نقطة دخول الوحدة — تعمل حتى لو انكسر PATH
```

إن نجحت الثلاثة فالمكتبة سليمة والمشكلة في كودك/إعداداتك أنت. وإن فشل أحدها فابحث أدناه.

## المشاكل العامة

### `aranorm: command not found`
الحزمة غير مثبتة، أو مجلد سكربتات الأوامر ليس على `PATH`.
```bash
pip show aranorm          # هل هي مثبتة؟ أين؟
python -m aranorm.cli version   # البديل المتاح دائماً
```
الحل: `pip install aranorm`، أو أعد تفعيل بيئتك الافتراضية، ثم افتح طرفية جديدة.

### تنفيذ `python -m aranorm --help` يفشل برسالة `No module named aranorm.__main__; 'aranorm' is a package and cannot be directly executed`
المسار الصحيح لوحدة الواجهة هو `aranorm.cli` وليس `aranorm` — الحزمة لا تملك `__main__.py` عن قصد. استخدم `python -m aranorm.cli <أمر>` أو ببساطة `aranorm <أمر>`.

### `ImportError: No module named 'camel_tools'` (أو `sinatools` أو `farasa` أو `tashaphyne` أو `nltk`)
اخترت خلفية قاموسية اختيارية دون تثبيت حزمتها.
الحل: `pip install "aranorm[camel]"` — أو ابقَ على الخلفية الافتراضية `--backend builtin` التي لا تحتاج شيئاً.

### أخطاء Java مع خلفية Farasa
Farasa يحتاج JVM وثنائيات QCRI. ثبّت Java 8+ وثنائيات Farasa، أو بدّل الخلفية (`--backend builtin` / `--backend alma` للإشتقاق).

### رفض الإذن أثناء التثبيت
```bash
python -m venv .venv && source .venv/bin/activate && pip install aranorm
```
الحل: استخدم بيئة افتراضية — ولا تلجأ إلى `sudo` بشكل عشوائي أبداً.

### `error: externally-managed-environment` (PEP 668)
بايثون نظامك محمي. الحل: أنشئ بيئة افتراضية (أعلاه) أو ثبّت عبر `pipx`.

### تعارض إصدارات الاعتماديات
أعد إنشاء البيئة:
```bash
rm -rf .venv && python -m venv .venv && source .venv/bin/activate && pip install -e ".[dev]"
```

### المنفذ مشغول (`aranorm serve`)
```bash
lsof -i :8765             # من يحتجز المنفذ؟
kill <PID>                # أوقفه، أو اختر منفذاً آخر:
aranorm serve --port 8766
```

### `404` على `POST /v1/stream`
نقطة البث **اختيارية (opt-in) عمداً**. أعد تشغيل الخادم مع `--streaming-enabled` (ويمكن تقييده بـ `--streaming-root <dir>`). النقاط المتاحة بلا هذا العلم: `/v1/normalize` و`/v1/batch` و`/health/live` و`/health/ready`.

### `422 invalid_request` عبر HTTP
JSON مشوّه أو حقل مطلوب ناقص — جسم الاستجابة يسمّي المشكلة بدقة. مخططات الطلب/الاستجابة: [server.md](server.md).

### العربية تبدو معكوسة/مشوهة في الطرفية
المكتبة تُصدر UTF-8 صحيحاً دائماً؛ صفحات الترميز القديمة هي المشكلة. الحل: `chcp 65001` (ويندوز) أو استخدم WSL2؛ وفي السكربتات افتح الملفات دائماً بـ `encoding="utf-8"`.

### صفحة PyPI تعطي 404
صفحة المشروع هي بالضبط `https://pypi.org/project/aranorm/` — الروابط الناقصة المقطع `/project/` تعطي 404. تحقق من الإصدار المثبَّت عبر `aranorm version` ومن آخر إصدار عبر `https://pypi.org/pypi/aranorm/json`.

## ما زلت عالقاً؟

- أنماط الاسترداد العميقة وكل أنواع الاستثناءات: [error-handling.md](error-handling.md)
- ما يخص الخادم تحديداً: [server.md](server.md)
- [افتح مشكلة](https://github.com/Alqudimi/AraNorm/issues/new/choose) مع مخرجات أوامر التشخيص السريع الثلاثة — هذا يكفي عادةً لتحديد السبب.

---

صيانة وتطوير [Abdulaziz Mohammed Alqudimi](https://github.com/Alqudimi) · Alqudimi Technology

</div>
