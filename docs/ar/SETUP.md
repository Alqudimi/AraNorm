<div dir="rtl">

# تهيئة البيئة بالتفصيل — AraNorm

نسخة أعمق من البداية السريعة في README، تغطي الحالات الحدية والبيئات البديلة.

## قائمة المتطلبات المسبقة

- [ ] بايثون **3.9 أو أحدث** (`python --version` — AraNorm مُختبَر على 3.9 و3.10 و3.11 و3.12 و3.13)
- [ ] أداة pip (`python -m pip --version`)
- [ ] Git مثبَّت (`git --version`) — لا يلزم إلا لاستنساخ المستودع، وليس لاستخدام المكتبة
- [ ] هذا كل شيء — الحزمة بايثون خالص **بصفر تبعيات إلزامية**؛ لا مترجم ولا Node ولا Java

## التهيئة القياسية (المستخدمون النهائيون)

```bash
pip install aranorm
aranorm version          # ← aranorm 1.27.0
```

## تهيئة التطوير (المساهمون)

```bash
git clone https://github.com/Alqudimi/AraNorm.git
cd AraNorm

# أنشئ بيئة معزولة
python -m venv .venv
source .venv/bin/activate      # لينكس/ماك
# .venv\Scripts\activate      # ويندوز

# ثبّت داخل البيئة — editable مع أدوات الجودة والتغليف
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"

# تحقق من سلسلة الأدوات وحزمة الاختبارات
flake8 src tests
mypy src
black --check src tests --line-length=120
pytest -q                      # 2,698 اختباراً، ~43 ثانية
```

لا يوجد `requirements.txt` **عن قصد**: بيانات التغليف في `pyproject.toml` هي مصدر الحقيقة الوحيد. الحزم الاختيارية:

| الحزمة | تثبّت | الغرض |
|---|---|---|
| `.[quality]` | pytest وpytest-cov وhypothesis وblack وflake8 وmypy | سلسلة أدوات الفحص والاختبار |
| `.[dev]` | quality + build + twine وغيرها | بيئة تطوير كاملة |
| `.[camel]` | camel-tools | مشتق CAMeL Tools + نماذج اللهجات |
| `.[sinatools]` | sinatools | مشتق Alma (معجم Qabas) |
| `.[farasa]` | farasapy | مشتق/جذّاع Farasa (يتطلب Java + ثنائيات QCRI) |
| `.[tashaphyne]` | tashaphyne | جذّاع عربي خفيف |
| `.[arlstem]` | nltk | جذّاعا ARLSTem / ARLSTem2 |
| `.[models]` | حزمة Transformers | تقنين CODA/الفصحى العصبي |

## متغيرات البيئة

**لا يُطلب أيٌّ منها.** AraNorm لا يقرأ ملف `.env` ولا يحتاج مفاتيح API. إن شغّلت خط CI لمشروعك ضد AraNorm فتعامل مع أي توكنات كأسرارك أنت:

- لا تُرسِل توكنات أو ملفات `.env` إلى المستودع أبداً.
- هذا المستودع نفسه لا يخزّن أسرار مستخدمين في git.

## التشغيل خلف وسيط (Proxy)

```bash
export HTTP_PROXY=http://proxy:port
export HTTPS_PROXY=http://proxy:port
```

## التحقق

```bash
aranorm version       # ← aranorm 1.27.0
echo "أَهلاً بكم" | aranorm normalize --preset standard    # ← اهلا بكم
```

إن نجح الأمران فبيئتك صحيحة. (إن لم يكن `aranorm` على PATH استخدم `python -m aranorm.cli version`.)

## أشهر إخفاقات التهيئة

| الإخفاق | المعنى | الحل |
|---|---|---|
| `python: command not found` | بايثون غائب أو اسمه `python3` | ثبّت بايثون 3.9+ أو استخدم `python3` |
| `error: externally-managed-environment` | بايثون النظام محمي وفق PEP 668 | استخدم بيئة افتراضية (أعلاه) أو `pipx`/`--user` |
| `ImportError: camel_tools` | حزمة خلفية اختيارية غير مثبتة | `pip install "aranorm[camel]"` أو ابقَ على `--backend builtin` |
| أخطاء Java مع Farasa | Farasa يحتاج JVM | ثبّت Java 8+ وثنائيات QCRI، أو استخدم خلفية أخرى |
| أخطاء مترجم أثناء التثبيت | تثبت حزمة اختيارية تحتاج أدوات بناء | التثبيت الأساس لا يحتاج شيئاً — افحص أي حزمة اخترت |
| خطأ شهادات SSL | اعتراض SSL مؤسسي | أضف شهادة الجذر الخاصة بك إلى مخزن الثقة |

---

صيانة وتطوير [Abdulaziz Mohammed Alqudimi](https://github.com/Alqudimi) · Alqudimi Technology

</div>
