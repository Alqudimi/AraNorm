# دليل الاختبارات

> **النسخة الإنجليزية:** [Testing Guide](../testing.md)

حزمة اختبارات (test suite) AraNorm هي شبكة الأمان تحت كل تغيير: **2,312 اختباراً مجمَّعاً عبر 112 ملف اختبار**، تغطي السلوك الوحدوي، والعقود عبر الأسطح، والثوابت المنطقية القائمة على الخصائص، وذهابات-إيابات CLI، وعقود HTTP، والمعالجة المتدفقة القابلة للاستئناف، وفحوص دخان التحزيم، وانحدارات الأمان. يستغرق التشغيل الكامل نحو **50 ثانية** على حاسوب محمول.

يشرح هذا الدليل كيف تُنظَّم الحزمة، وكيف تشغِّل الشريحة التي تحتاجها بالضبط، وكيف تكتب اختبارات توافق اتفاقيات المستودع.

---

## جدول المحتويات

1. [الحزمة بنظرة سريعة](#الحزمة-بنظرة-سريعة)
2. [تنظيم الحزمة](#تنظيم-الحزمة)
3. [تشغيل الاختبارات](#تشغيل-الاختبارات)
4. [ضبط الاختبارات](#ضبط-الاختبارات)
5. [التثبيتات الاختبارية والبيانات المشتركة](#التثبيتات-الاختبارية-والبيانات-المشتركة)
6. [الاختبار القائم على الخصائص مع Hypothesis](#الاختبار-القائم-على-الخصائص-مع-hypothesis)
7. [اختبارات التبعيات الاختيارية](#اختبارات-التبعيات-الاختيارية)
8. [كتابة اختبارات جديدة](#كتابة-اختبارات-جديدة)
9. [التغطية](#التغطية)
10. [اختبار دخان التثبيت](#اختبار-دخان-التثبيت)
11. [الاختبارات في التكامل المستمر](#الاختبارات-في-التكامل-المستمر)

---

## الحزمة بنظرة سريعة

| المقياس | القيمة |
|---|---|
| الاختبارات المجمَّعة | 2,312 |
| ملفات الاختبار | 112 (`tests/test_*.py`، منها 107 في المستوى الأعلى + 5 في `tests/test_stop_words/`) |
| زمن تشغيل الحزمة الكاملة | ≈ 50 ثانية (`make test-fast`) |
| محرك الاختبار القائم على الخصائص | Hypothesis (200 مثال لكل ثابت منطقي افتراضياً) |
| العلامات | `slow`، `integration` |
| هدف التغطية | ≥ 90 % على كل الشيفرة الجديدة |

## تنظيم الحزمة

تخطِّط أسماء الملفات إلى المناطق الوظيفية. استخدم البادئة لإيجاد الحزمة التي تحتاجها:

| نمط الاسم (ملفات حقيقية) | المنطقة |
|---|---|
| `test_pipeline.py`، `test_pipeline_enhanced.py`، `test_pipeline_introspection.py`، `test_config_contracts.py`، `test_builder_contracts.py` | خط المعالجة الأساسي والإعدادات |
| `test_registry.py`، `test_registry_resilience.py`، `test_registry_serialization.py` | `ProcessorRegistry`، اكتشاف الإضافات |
| `test_contracts.py`، `test_result_contracts.py`، `test_runtime_contracts.py`، `test_operational_serialization.py`، `test_metrics*.py` | العقود عبر الأسطح والقياسات التشغيلية |
| `test_processors.py`، `test_new_processors.py`، `test_stages.py`، `test_morphological_stop_processor.py`، `test_phrase_stop_processor.py` | المعالجات الفردية وتركيب المراحل |
| `test_stop_words/` (5 ملفات: `test_registry.py`، `test_processor.py`، `test_dialect.py`، `test_context_aware.py`، `test_integrations.py`) | محرك الكلمات الوقفية |
| `test_analysis.py`، `test_quality_score.py`، `test_spelling_report.py`، `test_summarizer.py`، `test_batch_analysis.py` | عدة التحليل |
| `test_cli.py`، `test_cli_commands.py`، `test_cli_round6.py` … `test_cli_round10.py`، `test_cli_handlers_r18.py` … `test_cli_handlers_r22.py`، `test_cli_operational.py`، `test_wp2_cli.py` | واجهة سطر الأوامر (حزمة لكل جولة ميزات) |
| `test_streaming.py`، `test_streaming_session_round10.py`، `test_streaming_session_round11.py`، `test_streaming_primitives_round11.py`، `test_server_streaming_round10.py` | المعالجة المتدفقة القابلة للاستئناف |
| `test_server_contracts.py`، `test_coverage_round15_p0*_server.py`، `test_coverage_round15_p0c_serve.py` | خادم HTTP وأمر `serve` في CLI |
| `test_cancellation_contracts.py`، `test_async_contracts.py`، `test_cache_concurrency.py`، `test_batch_failure_policies.py`، `test_batch_retry_contracts.py`، `test_round7_retry_policy.py` | التزامن، الإلغاء، سياسات الدفعات |
| `test_plugin_installation_round8.py`، `test_optional_dependency_contracts.py`، `test_integration_matrix.py` | الإضافات والتكاملات الاختيارية |
| `test_coverage_round12…17_*.py`، `test_round18…24_features.py`، `test_coverage_gaps.py`، `test_hardening.py`، `test_new_features.py` | جولات التغطية وتحصين الميزات |
| `test_security_hardening.py`، `test_round5_security.py` | الأمان وحدود الموارد |
| `test_property_based.py` | ثوابت Hypothesis المنطقية |
| `test_installed_smoke.py`، `test_public_api_exports.py` | التحزيم وسطح الواجهة البرمجية العامة |

يعكس ترقيم «الجولات» (`round5` … `round24`) تاريخ التحصين التدريجي للمشروع: كل جولة إصدار نمَّت الحزمة جنباً إلى جنب مع الميزة التي شحنتها. الميزات الجديدة توسِّع الحزمة القائمة المطابقة بدلاً من بدء حزمة جديدة كلما أمكن.

## تشغيل الاختبارات

```bash
# Everything, quiet — the fastest full feedback loop (~50 s)
make test-fast               # python -m pytest tests -q

# Everything, verbose (shows each test name)
make test                     # python -m pytest tests -v

# A single file
python -m pytest tests/test_processors.py -v

# A single test by name
python -m pytest tests/test_processors.py::test_alef_processor_normalizes_all_variants

# By keyword (matches test names, including parametrized cases)
python -m pytest tests/ -k "tatweel"

# Re-run only what failed last time
python -m pytest --lf

# Re-run failures first, then the rest of the suite
python -m pytest --ff

# Skip the slow packaging tests
python -m pytest -m "not slow"

# Only integration-marked tests
python -m pytest -m integration
```

أزمنة التشغيل المتوقعة: يكتمل ملف معالجات/تحليل واحد في أقل من ثانية بكثير؛ والحزمة كاملة في نحو 50 ثانية على حاسوب محمول حديث (يبلّغ التكامل المستمر بأزمنة مشابهة لكل إصدار Python). أثقل مواطنَين هما ملف الاختبار القائم على الخصائص واختبار دخان التثبيت، الذي يبني wheel وsdist — ولهذا يحمل العلامتين `slow` و`integration` معاً.

للحزم التعاقدية الموجهة اختصارات في Makefile أيضاً: `make server-contracts` و`make streaming-contracts` و`make plugin-contracts` و`make installed-smoke`.

### نصائح لحلقات التغذية الراجعة الأسرع

```bash
# Stop at the first failure — ideal while iterating on one bug
python -m pytest tests/test_processors.py -x

# Drop into the debugger on failure (no ipdb needed)
python -m pytest tests/test_pipeline.py --pdb

# Show captured output (print/log lines) for failing tests only
python -m pytest tests/test_cli.py -ra --tb=short

# Deselect the two heavyweights while working on core behavior
python -m pytest -m "not slow" --deselect tests/test_property_based.py
```

يتذكر Hypothesis الأمثلة الفاشلة في قاعدة بياناته المحلية (`.hypothesis/`)، لذا فإن خاصية فشلت مرة تُختبر أولاً في التشغيل التالي — احذف المجلد فقط عندما تكون متأكداً أن الفشل كان بيئياً.

## ضبط الاختبارات

يقرأ pytest ملف `pyproject.toml` تحت `[tool.pytest.ini_options]`:

```ini
testpaths = ["tests"]
addopts = "-ra --strict-markers"
markers = [
    "slow: marks tests as slow (deselect with -m 'not slow')",
    "integration: marks tests requiring optional dependencies",
]
```

يعني `--strict-markers` أن خطأ كتابة مثل `@pytest.mark.sloww` يُعد خطأً، لا مصمِّراً يُتجاهل بصمت — فقط `slow` و`integration` مسجَّلتان. تعيش التغطية في الملف نفسه تحت `[tool.coverage.*]` (انظر [التغطية](#التغطية)).

## التثبيتات الاختبارية والبيانات المشتركة

تحافظ الحزمة عمداً على ندرة التثبيتات الاختبارية (fixtures) في pytest وتضع *البيانات* القابلة لإعادة الاستخدام في وحدة واحدة: `tests/fixtures/sample_texts.py`. استورد الثوابت التي تحتاجها (مجلد `tests` حزمة، لذا يعمل `from tests.fixtures.sample_texts import …` من أي مكان في الحزمة):

| الثابت | ما يوفره |
|---|---|
| `ALEF_VARIANTS` | أزواج `(source, expected)` لتوحيد الألف (أحمد→احمد، آمن→امن، ٱلله→الله …) |
| `HAMZA_VARIANTS` | أزواج مقاعد الهمزة (سؤال→سءال، شيئ→شيء …) |
| `DIACRITICS_CASES` | من نص مُشكَّل بالكامل إلى نص مجرد (مَرْحَبًا→مرحبا) |
| `TATWEEL_CASES` | من ممدود بالكشيدة إلى نظيف (مـرحـبـا→مرحبا) |
| `DIGIT_CASES` | من أرقام عربية-هندية/ممتدة إلى غربية (١٢٣→123، ۱۲۳→123) |
| `LIGATURE_CASES` | من روابط صور العرض إلى مفككة (ﻻ→لا، ﻷ→لأ) |
| `TAA_MARBUTA_CASES` | أزواج ة→ه (مدرسة→مدرسه) |
| `ALEF_MAQSURA_CASES` | أزواج ى→ي (على→علي) |
| `REPEATED_CHARS_CASES` | طي الاستطالة (يااااا→ياا) |
| `URL_CASES`، `EMAIL_CASES`، `MENTION_CASES`، `HASHTAG_CASES`، `HTML_CASES`، `EMOJI_CASES` | أزواج تنظيف المحتوى |
| `DIALECT_MARKERS` | جُمل مؤشرات بالبنية `{"EGY": [...], "GLF": [...], "LEV": [...], "TUN": [...], "NOR": [...]}` |
| `ARABIZI_SAMPLES` | سلاسل عربية بحروف لاتينية ("7abibi shloanak el yom" …) |
| `PIPELINE_CASES` | قواميس شاملة من البداية إلى النهاية مع توقعات `input` و`has_no_url` و`has_no_emoji` و`dialect` |
| `EDGE_CASES` | سلسلة فارغة، مسافات فقط، امتداد 1000 محرف، أسطر متعددة، جدولات، ترقيم فقط، سلاسل ضحك |
| `BATCH_100`، `BATCH_1000` | 100 / 1,000 نص مختلط عربي + إنجليزي لواجهات الدفعات |

التثبيتات الاختبارية الحقيقية لـ pytest في الحزمة:

- **`_isolate_optional_modules`** (`tests/conftest.py`) — تثبيت اختباري *تلقائي الاستخدام (autouse)* على مستوى الدالة يحذف `nltk` و`nltk.corpus` و`spacy` و`pandas` و`datasets` و`camel_tools` و`camel_tools.dialectid` و`transformers` من `sys.modules` قبل كل اختبار. يمنع هذا وحدات التبعيات الاختيارية المزيفة التي تحقنها اختبارات التغطية من التسرب إلى حزم أخرى.
- **`registry`** (`tests/test_stop_words/test_registry.py`) — `StopWordsRegistry` على مستوى الوحدة النمطية تشاركه عمليات بحث ذلك الملف.

## الاختبار القائم على الخصائص مع Hypothesis

يؤكد `tests/test_property_based.py` ثوابت منطقية (invariants) يجب أن تنطبق على **أي** مدخل، لا على أمثلة منتقاة يدوياً فقط. تولِّد المدخلاتِ استراتيجيتان:

```python
_arabic_codepoints = st.text(
    st.sampled_from("أإآاؤئءىةبتثجحخدذرزسشصضطظعغفقكهلمنوي"),
    min_size=0, max_size=12,
)

_whitespace_junk = st.text(
    st.sampled_from(" \t\n\r\u00a0\u2002\u2003\u3000"),
    min_size=0, max_size=6,
)
```

يخضع كل ثابت منطقي لـ 200 مثال مولَّد (`@settings(max_examples=200, deadline=None)`):

| الثابت المنطقي | العبارة |
|---|---|
| العودية الصامتة (idempotence) | `process(process(x).normalized_text) == process(x).normalized_text` |
| ضغط المسافات | لا تنجو أي سلسلة `\s{2,}` من التطبيع، حتى مع حشو فضائي حول النص |
| الحفاظ على اللاتيني/الترقيم | المدخل الخالص من لاتيني + ترقيم يحتفظ بالمحارف نفسها بالترتيب نفسه (باستثناء التباعد) |
| متانة اللهجة تحت الحشو | اللهجة المكتشفة متطابقة مع وجود الحشو الفضائي حول النص أو غيابه |
| المدخل الفارغ | `""` يُطبَّع إلى `""` ويبلّغ عن اللهجة `"UNK"` |

عندما يفشل أحدها، يقلِّص Hypothesis المثال المضاد إلى أصغر سلسلة تكسر الثابت المنطقي — احفظ تلك السلسلة كحالة انحدار في اختبار وحدوي عادي.

## اختبارات التبعيات الاختيارية

نواة AraNorm صفرية التبعيات، ويجب على الحزمة أن تبقيها صادقة في ذلك. يتحقق `tests/test_optional_dependency_contracts.py` من أن كل موائم تكامل (integration adapter) يفشل برسالة `IntegrationUnavailableError` **وصفية** عندما تكون مكتبته غائبة، مستخدماً `monkeypatch` لزرع قيمة حارس `None` في `sys.modules`:

```python
def test_pandas_adapter_reports_missing_dependency(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "pandas", None)

    with pytest.raises(IntegrationUnavailableError, match="pandas is not installed"):
        PandasNormalizer()
```

تغطي التقنية نفسها `HuggingFaceNormalizer` (بيانات datasets) و`SpacyStopWordsAdapter` (spaCy) و`NLTKStopWordsAdapter` (NLTK). آليتان مساندتان:

- يضمن التثبيت الاختباري التلقائي الاستخدام `_isolate_optional_modules` في conftest نظافةَ `sys.modules` بين الاختبارات (انظر أعلاه).
- يتخطى `test_integration_matrix.py` الحالات المعتمدة على البيئة عند وجود المكتبة الحقيقية — فمثلاً يبلّغ اختبار غياب pandas لديه عن `importlib resolves the real pandas even when sys.modules holds a None sentinel`.

> **تلميح:** عندما يتصرف اختبار على جهازك على نحو مختلف عن التكامل المستمر، فتحقق مما إذا كانت `pandas`/`spacy`/`nltk`/`camel_tools`/`transformers` مثبتة لديك محلياً — التكامل المستمر يثبّت الحزمة الإضافية `quality` فقط، لذا تعمل هناك اختبارات مسار الغياب لكنها قد تتخطى أو تفشل محلياً.

## كتابة اختبارات جديدة

اتفاقيات تحافظ على اتساق الحزمة:

**التسمية.** الملفات على النمط `test_<area>.py` (أو `test_<area>_round<N>.py` عندما تنتمي إلى جولة ميزات)؛ والدوال على النمط `test_<unit>_<behavior>`؛ واختبارات CLI تتجمع في `class TestCLI<Command>`. أضف الحالات الجديدة إلى ملف المنطقة القائم حيثما وُجد واحد.

**بنية AAA.** تُقرأ الاختبارات كترتيب–تنفيذ–تأكيد (Arrange–Act–Assert)، وعادة ما يُدمَج الترتيب في الاستدعاء نفسه:

```python
def test_hamza_processor_preserves_standalone_hamza():
    assert HamzaProcessor().process("سؤال شيئ") == "سءال شيئ"
```

**التوسيط بالمعاملات (parametrize) لجداول الحالات.** قوائم حرفية مضمنة للمجموعات الصغيرة، وثوابت مشتركة من `tests/fixtures/sample_texts.py` للأكبر — النمطان مستمدان مباشرة من `test_processors.py`:

```python
@pytest.mark.parametrize(
    ("processor", "source", "expected"),
    [
        (TaaMarbutaProcessor(), "مدرسة", "مدرسه"),
        (AlefMaqsuraProcessor(), "على", "علي"),
        (DiacriticsProcessor(), "مَرْحَبًا", "مرحبا"),
    ],
)
def test_basic_processors(processor, source, expected):
    assert processor.process(source) == expected


@pytest.mark.parametrize("source,expected", TATWEEL_CASES)
def test_tatweel_processor(source, expected):
    assert TatweelProcessor().process(source) == expected
```

**اختبارات مسار الخطأ** تؤكد على *نوع* الاستثناء ومقطع `match` من الرسالة:

```python
def test_pipeline_rejects_oversized_and_null_byte_inputs() -> None:
    pipeline = _limited_pipeline()
    with pytest.raises(InvalidTextError, match="exceeds maximum"):
        pipeline.process("أ" * 33)
```

**تعليقات الأنواع** — الحزم الأحدث توضّح دوال الاختبار (`def test_x(...) -> None:`) ومعاملات التثبيتات الاختبارية؛ اتبع ذلك الأسلوب في الملفات الجديدة.

**اختبارات CLI** تستدعي `main()` مباشرة وتلتقط المخرجات عبر `capsys` الخاص بـ pytest:

```python
from aranorm.cli import main

def test_info_runs_successfully(capsys) -> None:
    rc = main(["info"])
    assert rc == 0
    assert "AraNorm" in capsys.readouterr().out
```

**اختبارات الأمان** تعيش في `test_security_hardening.py` / `test_round5_security.py` وتقوم أيضاً بدور مواصفات قابلة للتنفيذ للحدود — انظر [دليل الأمان والتحصين](security.md).

## التغطية

```bash
make test-cov
# python -m pytest tests --cov=src --cov-report=term-missing -q

# Or with the HTML report for click-through navigation:
python -m pytest tests --cov=src --cov-report=html
```

التغطية مضبوطة في `pyproject.toml`:

```ini
[tool.coverage.run]
source = ["src/aranorm"]
omit = ["src/aranorm/models/*", "src/aranorm/integrations/*"]
branch = true

[tool.coverage.report]
show_missing = true
exclude_lines = [
    "pragma: no cover",
    "if TYPE_CHECKING:",
    "@abstractmethod",
    "raise NotImplementedError",
    "if __name__ == .__main__.:",
]
```

الفلسفة: **تغطية الفروع (branch coverage)** على النواة المشحونة، مع استثناء موائمات التبعيات الاختيارية (`models/` و`integrations/`) لأنها لا تنفَّذ إلا مع تثبيت مكتبات خارجية. حد المساهمة هو تغطية ≥ 90 % على كل الشيفرة *الجديدة*، ويُظهر تاريخ ملفات `test_coverage_round12…17` في المستودع أن الفجوات تُحرَق في جولات مخصصة بدلاً من تركها تتعفن.

## اختبار دخان التثبيت

`tests/test_installed_smoke.py` هو خازوق التحزيم — والسبب في استحالة تطبيق ترقية الإصدار (version bump) بشكل ناقص. معلَّم بـ `@pytest.mark.slow` و`@pytest.mark.integration`، وهو:

1. يبني **wheel وsdist** بأمر `python -m build --no-isolation` في مجلد مؤقت، خارج شجرة المصدر.
2. يثبّت كل مُنتَج في مجلد هدف معزول بأمر `pip install --no-deps --no-index --no-build-isolation --target …`.
3. يشغّل سكربت فحص مقابل كل تثبيت (مع `PYTHONPATH` موجَّه إلى الهدف المثبَّت فقط) يمارس الواجهة البرمجية العامة: `ArabicNormalizationPipeline.from_preset("light")` و`PipelineRuntime()` و`process_batch_retry` ومفتاح `config_fingerprint` لدى `describe_operational()`.
4. يؤكد أن حقل `version` في مخرجات الفحص يطابق شكل semver
   (`\d+\.\d+\.\d+`) — يطبع الفحص `aranorm.__version__` من القطعة
   المثبتة، فيُلتقط أي رفع نصف مُطبَّق للإصدار (أو بناء قديم) هنا بدل
   PyPI.

ذلك التأكيد الأخير هو الحاسم للإصدارات: نص الإصدارة مؤكَّد في **`tests/test_installed_smoke.py` نفسه**، لذا فإن ترقية `pyproject.toml` و`src/aranorm/__init__.py` دون لمس هذا الملف تفشل الحزمة — انظر [دليل المطور](development.md#عملية-الإصدار). شغِّله معزولاً بأمر:

```bash
make installed-smoke    # python -m pytest tests/test_installed_smoke.py -q
```

## الاختبارات في التكامل المستمر

يعمل سير عمل `Quality` (`.github/workflows/quality.yml`) عند كل دفعة وكل طلب دمج:

- **مهمة quality** — مصفوفة عبر Python 3.9 / 3.10 / 3.11 / 3.12 / 3.13، تثبّت `-e ".[quality]"`، وتشغّل الحزمة الكاملة بأمر `pytest -q`، ثم تعيد تشغيل عقود المعالجة المتدفقة القابلة للاستئناف (`test_streaming_session_round10.py` و`test_cli_round10.py` و`test_server_streaming_round10.py`).
- **مهمة packaging** — تبني التوزيع، وتتحقق منه بأمر `twine check`، وتشغّل `tests/test_installed_smoke.py` مقابل المُنتَجات الحديثة.

يعيد سير عمل `Release` استخدام بوابة اختبار الدخان نفسها قبل وصول أي شيء إلى PyPI — التفاصيل الكاملة في [دليل المطور](development.md).

أدلة ذات صلة: [دليل المطور](development.md) لمسار المساهمة، و[المعمارية](architecture.md) لما يقع تحت الاختبار، و[استكشاف الأخطاء وإصلاحها](troubleshooting.md) للفشلات التي قد تصادفها أثناء تشغيل الحزمة.
