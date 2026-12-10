# دليل المطوّر

> **النسخة الإنجليزية:** [Developer Guide](../development.md)

كل ما تحتاجه للعمل على AraNorm نفسها: إعداد بيئة التطوير، ومخطط المشروع، وبوابات الجودة، ووصفة كل مساهمة شائعة (معالجات، محللات، أوامر CLI، قوائم كلمات وقفية)، وخط الأنابيب الآلي للإصدارات.

للجانب الموجه للمستخدم في المكتبة، ابدأ بـ[دليل البدء](getting-started.md). يفترض هذا الدليل أنك تريد *تغيير* المكتبة.

---

## جدول المحتويات

1. [إعداد بيئة التطوير](#إعداد-بيئة-التطوير)
2. [مخطط المشروع](#مخطط-المشروع)
3. [ملف Makefile: كل الأهداف](#ملف-makefile-كل-الأهداف)
4. [بوابات الجودة: black و flake8 و mypy](#بوابات-الجودة-black-و-flake8-و-mypy)
5. [التكامل المستمر](#التكامل-المستمر)
6. [إضافة معالج جديد](#إضافة-معالج-جديد)
7. [إضافة محلل جديد](#إضافة-محلل-جديد)
8. [إضافة أمر CLI جديد](#إضافة-أمر-cli-جديد)
9. [إضافة قائمة كلمات وقفية جديدة](#إضافة-قائمة-كلمات-وقفية-جديدة)
10. [عملية الإصدار](#عملية-الإصدار)
11. [مسار طلب الدمج والمساهمة](#مسار-طلب-الدمج-والمساهمة)

---

## إعداد بيئة التطوير

المتطلبات المسبقة: **Python 3.9+** (يختبر التكامل المستمر من 3.9 حتى 3.13) و`git`.

```bash
# 1. Clone
git clone https://github.com/Alqudimi/AraNorm.git
cd AraNorm

# 2. Create and activate an isolated environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install the package in editable mode WITH the dev extras
pip install -e ".[dev]"

# 4. Install the pre-commit hooks (optional but recommended)
pre-commit install
```

الحزمة الإضافية `dev` معرَّفة في `pyproject.toml` وتجلب سلسلة الأدوات الكاملة: pytest (>= 7.0.0)، وpytest-cov (>= 4.0.0)، وhypothesis (>= 6.68.0)، وblack (>= 23.0.0)، وflake8 (>= 6.0.0)، وisort (>= 5.12.0)، وmypy (>= 1.0.0)، وbuild (>= 1.0.0)، وtwine (>= 4.0.0)، وpre-commit (>= 3.0.0).

توجد أيضاً حزمة إضافية أصغر هي `quality` (pytest وpytest-cov وhypothesis وblack وflake8 وmypy) — وهي بالضبط ما يثبّته GitHub Actions، فاستخدمها حين تريد مطابقة التكامل المستمر بعدد حزم أقل: `pip install -e ".[quality]"`.

> **تلميح:** `make dev-install` اختصار لـ `pip install -e ".[dev]"`، بينما يثبّت `make install` الحزمة وحدها (قابلة للتعديل، دون حزم إضافية). قبل أي شيء آخر، تحقَّق من البيئة: ينبغي أن يطبع `aranorm version` السطر `aranorm 1.22.0`، وينبغي أن ينجح `make verify` من البداية إلى النهاية.

---

## مخطط المشروع

يستخدم AraNorm **مخطط src** (**src layout** — أي `src/aranorm/` بدلاً من مجلد `aranorm/` في الجذر). وهذا مهم: مع مخطط src لا يعمل `import aranorm` إلا بعد *تثبيت* الحزمة، مما يجبر تشغيلات اختباراتك على ممارسة مسار الاستيراد نفسه الذي سيمارسه مستخدموك — فتُلتقط فوراً أخطاء «تعمل من المستودع لكنها تنكسر في الـ wheel».

```
aranorm-release/
├── pyproject.toml          # PEP 621 packaging + ALL tool configs (black, mypy,
│                           #   isort, pytest, coverage) + optional-dependencies
├── setup.cfg               # flake8 configuration only (it cannot read pyproject)
├── Makefile                # Quality-gate and packaging shortcuts
├── MANIFEST.in             # sdist contents: tests, docs, examples, .github…
├── CONTRIBUTING.md         # Contribution rules (bilingual EN/AR)
├── SECURITY.md             # Vulnerability reporting policy
├── CHANGELOG.md            # Keep a Changelog format, SemVer
├── docs/                   # This documentation set
├── examples/               # 10 numbered runnable scripts (01_… to 10_…)
├── scripts/                # benchmark.py, performance_audit.py, security_audit.py
├── tests/                  # 112 test files + conftest.py + fixtures/ (see Testing guide)
├── .github/
│   ├── workflows/quality.yml    # CI: test matrix 3.9–3.13, lint, packaging
│   ├── workflows/release.yml    # نشر PyPI بدفع الوسم عبر رمز مخزَّن
│   ├── dependabot.yml           # Weekly dependency updates
│   ├── ISSUE_TEMPLATE/          # bug_report.md, feature_request.md
│   └── PULL_REQUEST_TEMPLATE.md
└── src/aranorm/
    ├── __init__.py         # Public API re-exports + __version__ = "1.22.0"
    ├── py.typed            # PEP 561 marker: the package ships type hints
    ├── cli.py              # argparse CLI: _build_parser() + main() with handler map
    ├── server.py           # Opt-in stdlib HTTP service (never started on import)
    ├── core/               # The engine room
    │   ├── base.py         #   Processor ABC + ProcessorContext
    │   ├── config.py       #   PipelineConfig, Preset, DialectTarget, ResourceLimits
    │   ├── pipeline.py     #   ArabicNormalizationPipeline, NormalizationResult, PipelineBuilder
    │   ├── registry.py     #   ProcessorRegistry + ProcessorFactory + plugin discovery
    │   ├── contracts.py    #   CancellationToken, BatchProcessingPolicy, progress protocol
    │   ├── runtime.py      #   PipelineRuntime: hot-reloadable snapshots for services
    │   ├── spec.py         #   PipelineSpec: versioned, fingerprinted config deployment
    │   ├── streaming.py    #   StreamingSession: resumable, checkpointed processing
    │   ├── metrics.py      #   ProcessingMetrics snapshots (never source text)
    │   ├── snapshot.py     #   Pipeline configuration snapshots
    │   ├── stop_words_config.py    # StopWordsConfig (immutable dataclass)
    │   └── stop_words_registry.py  # Trie-backed lazy stop-word registry
    ├── stages/             # Pipeline stages that COMPOSE processors
    │   ├── cleaner.py      #   ContentCleaner (URLs, HTML, mentions, emojis…)
    │   ├── normalizer.py   #   OrthographicNormalizer (alef, hamza, diacritics…)
    │   ├── dialect_id.py   #   DialectIdentifier (heuristic + CAMeL adapter)
    │   └── …               #   dialect_norm, morphological, stop_words_stage
    ├── processors/         # 43 individual Processor subclasses + _base.py helpers
    ├── analysis/           # 33 modules, 45+ analyzers (sentiment, quality, rhetoric…)
    ├── utils/              # Tokenizer, stemmer, root extractor, cache, exporters,
    │                       #   keyboard fixer, fuzzy matcher, validators, patterns…
    ├── integrations/       # Optional adapters: pandas, spaCy, NLTK, HuggingFace
    ├── models/             # Lazy ML model wrappers (Transformers, CAMeL)
    ├── exceptions/         # errors.py: the 15-class exception hierarchy
    └── data/               # Bundled data: stopwords/*.txt, dialect_mappings.json,
                            #   arabizi_mappings.json, chat_abbreviations.json
```

القاعدة الطبقية العامة: `processors` لا تستورد أبداً من `stages`؛ و`stages` تؤلِّف المعالجات؛ و`core` تنسِّق المراحل؛ و`cli.py` و`server.py` غلافان رقيقان فوق `core`.

---

## ملف Makefile: كل الأهداف

شغِّل `make help` لرؤية هذه القائمة في طرفيتك؛ كل هدف هو هدف صوري (phony) وآمن للتشغيل المتكرر.

| الهدف | ما يفعله |
|---|---|
| `make help` | يطبع قائمة الأهداف مع الأوصاف |
| `make install` | `pip install -e .` — تثبيت قابل للتعديل، دون حزم إضافية |
| `make dev-install` | `pip install -e ".[dev]"` — تثبيت قابل للتعديل + سلسلة أدوات التطوير كاملة |
| `make test` | `python -m pytest tests -v` — الحزمة كاملة، مطوّلة |
| `make test-fast` | `python -m pytest tests -q` — الحزمة كاملة، صامتة (≈50 ثانية على حاسوب محمول) |
| `make test-cov` | الحزمة الكاملة مع `--cov=src --cov-report=term-missing` |
| `make server-contracts` | اختبارات عقود زمن التشغيل/HTTP/أمر serve (`test_runtime_contracts.py`، `test_server_contracts.py`، `test_cli_round8.py`) |
| `make streaming-contracts` | عقود المعالجة المتدفقة القابلة للاستئناف (`test_streaming_session_round10.py`، `test_cli_round10.py`، `test_server_streaming_round10.py`) |
| `make plugin-contracts` | عقود نقاط الدخول للمعالجات بنمط المثبَّتة (`test_plugin_installation_round8.py`) |
| `make installed-smoke` | بناء wheel + sdist في مجلد مؤقت واختبار دخان لكلا المُنتَجين (`test_installed_smoke.py`) |
| `make lint` | `flake8 src tests --max-line-length=120 --extend-ignore=E203,W503` |
| `make format` | `black src tests scripts --line-length=120` — **يكتب** في الملفات |
| `make format-check` | `black --check src tests scripts --line-length=120` — للقراءة فقط |
| `make type-check` | `mypy src --ignore-missing-imports` |
| `make verify` | `format-check` + `lint` + `type-check` + `test` — بوابة الجودة الكاملة غير المغيِّرة |
| `make build` | `python -m build` — ينتج `dist/*.whl` + `dist/*.tar.gz` |
| `make check-package` | `build` + `python -m twine check dist/*` — التحقق من البيانات الوصفية |
| `make benchmark` | `python scripts/benchmark.py` — قياس أداء خط المعالجة الكامل |
| `make benchmark-quick` | `python scripts/benchmark.py --quick` — قياس على 100 نص |
| `make clean` | يزيل `build/` و`dist/` وegg-info و`__pycache__` و`.mypy_cache` و`.pytest_cache` |
| `make all` | اسم بديل لـ `verify` |

> **تلميح:** `make verify` هو ما تطلبه قائمة التحقق في طلب الدمج (pull request). إذا نجح محلياً، فسينجح التكامل المستمر شبه حتماً — فمهمة التدقيق تشغّل أوامر black/flake8/mypy نفسها.

---

## بوابات الجودة: black و flake8 و mypy

يجب أن تنجح البوابات الثلاث قبل دمج أي طلب دمج (pull request)؛ ومهمة `lint` في التكامل المستمر تفرضها عند كل دفعة (push).

### black — التنسيق

مضبوطة في `pyproject.toml` تحت `[tool.black]`:

```ini
line-length = 120
target-version = ["py39", "py310", "py311", "py312", "py313"]
skip-string-normalization = false
```

```bash
make format          # auto-format src/, tests/, scripts/
make format-check    # CI mode: fail if anything is unformatted
black src tests scripts --line-length=120   # raw equivalent
```

### flake8 — تدقيق الشيفرة (linting)

لا يستطيع flake8 قراءة `pyproject.toml`، لذا يعيش ضبطه في `setup.cfg`. يُتجاهل `E203`/`W503` لأنهما يتعارضان مع نمط تباعد الشرائح لدى black؛ و`W504` مع نظيره؛ و`F401` مسموح به في ملفات إعادة التصدير الستة `__init__.py`؛ و`E501` مسموح به في ملف تعريف البيانات `utils/root_extractor.py`.

```ini
[flake8]
max-line-length = 120
extend-ignore = E203, W503, W504
per-file-ignores =
    src/aranorm/__init__.py: F401
    src/aranorm/core/__init__.py: F401
    src/aranorm/processors/__init__.py: F401
    src/aranorm/utils/__init__.py: F401
    src/aranorm/analysis/__init__.py: F401
    src/aranorm/exceptions/__init__.py: F401
    src/aranorm/utils/root_extractor.py: E501
```

```bash
make lint
flake8 src tests --max-line-length=120 --extend-ignore=E203,W503
```

### mypy — التحقق الساكن من الأنواع

مضبوط في `pyproject.toml` تحت `[tool.mypy]`:

```ini
python_version = "3.10"
check_untyped_defs = true
disallow_untyped_defs = true
no_implicit_optional = true
warn_return_any = true
ignore_missing_imports = true
```

لاحظ `disallow_untyped_defs = true`: كل دالة في `src/` تحتاج إلى تعليقات توضيحية للأنواع (حزمة الاختبارات معفاة — إذ يشغَّل mypy على `src` فقط).

```bash
make type-check
mypy src --ignore-missing-imports
```

يتبع ترتيب الاستيرادات `isort` مع `profile = "black"` و`line_length = 120`؛ شغِّل `isort src/ tests/` أو اترك pre-commit يفعل ذلك. يربط `.pre-commit-config.yaml` البوابات نفسها في خطافات git — نظافة المسافات/نهايات الملفات، والتحقق من YAML/JSON/TOML، ورفض الملفات الكبيرة (`--maxkb=500`)، و`debug-statements`، إضافة إلى الإصدارات المثبَّتة black (24.4.2) وisort (5.13.2) وflake8 (7.1.0) وmypy (v1.10.0). بعد تعديله، شغِّل `pre-commit run --all-files`.

> **تلميح:** تعليقات الأنواع **مطلوبة** على جميع الدوال والوسائل العامة، وتتبع سلاسل التوثيق (docstrings) **نمط Google** بأقسام `Parameters` و`Returns` و`Raises` و`Example`، وطول السطر **120 محرفاً**. القواعد النثرية الكاملة تعيش في [دليل الأسلوب](style-guide.md).

---

## التكامل المستمر

يسهر سيرا عمل (workflow) في `.github/workflows/` على كل تغيير:

**`quality.yml`** — يعمل عند الدفع إلى `main`/`master` وعند كل طلبات الدمج:

| المهمة | ما تفعله |
|---|---|
| `quality` | مصفوفة عبر Python 3.9–3.13 على ubuntu-24.04 (لا تتوفر بنى 3.9 لـ ubuntu-26.04)؛ تثبّت `-e ".[quality]"`؛ تشغّل `pytest -q`؛ ثم تعيد تشغيل عقود المعالجة المتدفقة القابلة للاستئناف (`test_streaming_session_round10.py`، `test_cli_round10.py`، `test_server_streaming_round10.py`) |
| `lint` | Python 3.12؛ `flake8 src tests`، `mypy src`، `black --check src tests --line-length=120` |
| `packaging` | Python 3.12؛ `python -m build`، `twine check dist/*`، ثم `pytest tests/test_installed_smoke.py -q` مقابل المُنتَجات الحديثة |

**`release.yml`** — خط أنابيب النشر، موصوف في [عملية الإصدار](#عملية-الإصدار) أدناه.

**Dependabot** (`.github/dependabot.yml`) يفتح أسبوعياً طلبات دمج لتحديثات مجمَّعة لكل من منظومة `github-actions` وتبعيات `pip`.

---

## إضافة معالج جديد

المعالجات هي أصغر وحدة تحويل. للآلية الحقيقية أربعة أجزاء متحركة: الصنف، والتصدير، والوصل بالمرحلة، والاختبارات.

### 1. أنشئ صنف المعالج

أضف `src/aranorm/processors/<feature>_processor.py`. اصنع صنفاً فرعياً من `TextProcessor` من `aranorm/processors/_base.py`، واضبط `name` فريداً، ونفِّذ `transform()`. إن `TextProcessor.process()` يتحقق من المدخلات أصلاً عبر `validate_text()` ويسجّل اسم خطوتك في `ProcessorContext`، لذا **لا تتجاوز** `process()` أبداً في الحالات العادية.

```python
"""Emoticon-to-word conversion."""

from aranorm.processors._base import TextProcessor


class EmoticonProcessor(TextProcessor):
    """Convert common emoticons to Arabic sentiment words."""

    name = "convert_emoticons"

    def transform(self, text: str) -> str:
        """Replace :-) / :-( with sentiment words."""
        return text.replace(":-)", " سعيد").replace(":-(", " حزين")
```

لاستبدالات التعبيرات النمطية الخالصة، `RegexProcessor` أقصر حتى — اضبط الخاصيتين الصنفيتين `pattern` (وهو `re.Pattern` مجمَّع) و`replacement`، وورِّث تنفيذ `transform()`.

### 2. صدِّره

أضف الاستيراد ومدخل `__all__` في `src/aranorm/processors/__init__.py`. تجاهل flake8 للملف `F401` يجعل استيرادات إعادة التصدير «غير المستخدمة» هذه قانونية.

### 3. وصِّله بمرحلة

لا تعمل المعالجات إلا حين تؤلِّفها مرحلة. لمعالج إملائي، أضف فرعاً إلى `OrthographicNormalizer._build_processors()` في `src/aranorm/stages/normalizer.py`:

```python
if self.config.convert_emoticons:
    processors.append(EmoticonProcessor())
```

لمعالج تنظيف، يعيش المكافئ في `stages/cleaner.py` (`ContentCleaner`). وإذا احتاج المعالج إلى مفتاح تبديل جديد، فأضف الحقل المنطقي إلى `PipelineConfig` في `src/aranorm/core/config.py` **و** وسِّع المواضع الثلاثة التي تعدّد الحقول:

1. تعريف حقل صنف البيانات (dataclass)،
2. `to_dict()` (حتى تذهب الإعدادات وتعود عبر JSON)،
3. مجموعة `boolean_keys` داخل `merge()` (حتى يعامله `PipelineConfig.merge()` كتجاوز صريح).

ترفض `PipelineConfig.from_dict()` المفاتيح المجهولة، لذا فإن نسيان `to_dict()` يجعل الإعداد غير قابل للذهاب والعودة ويفشل اختبارات عقد الإعدادات.

### 4. اختبره

وسِّع `tests/test_processors.py` — تأكيدات بسيطة مع `@pytest.mark.parametrize`، مستورداً الحالات المشتركة من `tests/fixtures/sample_texts.py`:

```python
@pytest.mark.parametrize(
    ("source", "expected"),
    [("فزت :-)", "فزت  سعيد"), ("خسرت :-(", "خسرت  حزين")],
)
def test_emoticon_processor(source, expected):
    assert EmoticonProcessor().process(source) == expected
```

ثم شغِّل `make verify` وأضف مدخلاً في `CHANGELOG.md`. الاتفاقيات الكاملة في [دليل الاختبارات](testing.md).

> **تلميح:** إذا كان ينبغي أن يكون المعالج قابلاً للتوزيع **إضافة خارجية (external plugin)** بدلاً من شيفرة نواة، فالأساس `TextProcessor` نفسه ينطبق — اكشف عن الصنف تحت مجموعة نقاط الدخول `aranorm.processors` في `pyproject.toml` الخاص بك، وسيلتقطه `ProcessorRegistry.discover()` (أو `aranorm plugins --strict`). انظر [المعالجات](processors.md).

---

## إضافة محلل جديد

تعيش المحللات في `src/aranorm/analysis/` وتتبع شكلاً موحداً واحداً — وحدة نمطية مع نوع نتيجة من صنف بيانات زائد دالة `analyze_*` على مستوى الوحدة. `analyzer.py` + `صنف نتيجة` + تصدير `__init__` + وصل CLI.

### 1. اكتب الوحدة

أنشئ `src/aranorm/analysis/<name>_analyzer.py` متبعاً نمط العائلة (انظر `filler_analyzer.py` أو `coherence_score.py` مرجعاً): نتيجة من صنف بيانات تكشف `to_dict()` / `to_json()`، زائد دالة `analyze_<feature>(text)` على مستوى الوحدة. عقد العائلة هو **نتائج حتمية (deterministic) بلا تبعيات من أصناف بيانات مع واجهات JSON متوافقة**.

```python
"""Arabic <feature> analysis."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Dict


@dataclass
class FeatureResult:
    """Result of <feature> analysis."""

    score: float
    label: str

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON-compatible representation."""
        return {"score": self.score, "label": self.label}

    def to_json(self) -> str:
        """Serialize the report to a JSON string."""
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=2)


def analyze_feature(text: str) -> FeatureResult:
    """Analyze <feature> in *text* deterministically."""
    ...
```

### 2. صدِّر من الحزمة

أضف صنف المحلل، وأصناف بيانات نتائجه، ودالة `analyze_*` إلى استيرادات `src/aranorm/analysis/__init__.py` و`__all__`.

### 3. وصِّل واجهة سطر الأوامر (CLI)

اتبع الوصفة الثلاثية في [إضافة أمر CLI جديد](#إضافة-أمر-cli-جديد) أدناه — كل محلل يُشحن مع أمر فرعي `aranorm <command>` مقابل (مثل `fillers` و`coherence` و`rhythm`).

### 4. اختبره ووثِّقه

تؤكد اختبارات الوحدات على حقول النتيجة ونطاقات التصنيفات؛ واختبارات CLI تشغّل `main(["<command>", ...])` عبر `capsys`. حدِّث `CHANGELOG.md`. وإذا أسهم المحلل في `QualityScoreAnalyzer` أو محاور `AnalysisProfiler`، فوسِّع تلك التركيبات أيضاً — يبيّن سجل التغييرات (CHANGELOG) للإصدار 1.15.0 كيف تبدو مساهمة كهذه.

---

## إضافة أمر CLI جديد

واجهة سطر الأوامر (CLI) وحدة نمطية واحدة، `src/aranorm/cli.py`، بنمط صارم من ثلاثة أجزاء: دالة معالِج (handler)، وتسجيل محلل فرعي (subparser)، ومدخل إرسال.

### 1. اكتب المعالِج

تُسمى المعالجات `_cmd_<name>`، وتستقبل `argparse.Namespace` محلَّلاً، وتعيد رمز خروج. تحدث الاستيرادات الثقيلة **داخل** المعالِج حتى يبقى `aranorm version` فورياً:

```python
def _cmd_greet(args: argparse.Namespace) -> int:
    """Handle the ``greet`` sub-command."""
    from aranorm import ArabicNormalizationPipeline

    result = ArabicNormalizationPipeline().process(args.text)
    if args.json:
        print(json.dumps({"greeting": result.normalized_text}, ensure_ascii=False))
    else:
        print(result.normalized_text)
    return 0
```

اتفاقيات رموز الخروج المستخدمة عبر الواجهة: `0` نجاح، `1` خطأ متوقع (ملف سيئ، معاملات سيئة)، `2` فشل جزئي (مثل فشل عناصر بعد إعادة المحاولات)، `130` عند `KeyboardInterrupt` (يعالَج مركزياً في `main()`).

### 2. سجِّل المحلل الفرعي

في `_build_parser()`، بجانب الأوامر القائمة، أضف:

```python
# ── greet ────────────────────────────────────────────────────────────
p_greet = sub.add_parser("greet", help="Greet after normalizing text")
p_greet.add_argument("text", help="Text to greet with")
p_greet.add_argument("--json", action="store_true", default=False)
```

يدعم كل أمر `--json` لمخرجات قابلة للقراءة آلياً — حافظ على الاتفاقية.

### 3. أضف مدخل الإرسال

يوزّع `main()` عبر قاموس `_handlers` في أسفل `cli.py`:

```python
_handlers = {
    ...
    "greet": _cmd_greet,
}
```

### 4. اختبره

اختبارات CLI تستدعي `main()` مباشرة وتلتقط المخرج القياسي — انسخ النمط من `tests/test_cli.py`:

```python
from aranorm.cli import main


class TestCLIGreet:
    def test_greet_json_output(self, capsys) -> None:
        rc = main(["greet", "أهلاً", "--json"])
        assert rc == 0
        out = capsys.readouterr().out
        assert "greeting" in out
```

المرجع الكامل للأوامر في [دليل CLI](cli.md).

---

## إضافة قائمة كلمات وقفية جديدة

تعيش بيانات الكلمات الوقفية في `src/aranorm/data/stopwords/` كملفات نصية عادية — كلمة واحدة في كل سطر، وتُتجاهل الأسطر الفارغة، وتُعامَل الأسطر المسبوقة بـ `#` كتعليقات (انظر `_read_txt()` في السجل).

### 1. أضف ملف البيانات

أنشئ `src/aranorm/data/stopwords/<code>.txt`:

```
# Sudanese Arabic (Sudani) stop words
أنا
إنت
شديد
```

لا حاجة لأي تغيير في التحزيم: `[tool.setuptools.package-data]` يشحن `data/stopwords/*.txt` و`data/stopwords/domains/*.txt` في الـ wheel أصلاً.

### 2. سجِّل رمز اللهجة (للقوائم اللهجية)

تعديلان يصلان قائمة *لهجية* بالمحرك:

1. `src/aranorm/core/stop_words_registry.py` — أضف المدخل إلى `_DIALECT_FILE_MAP`:

   ```python
   _DIALECT_FILE_MAP: Dict[str, str] = {
       ...
       "SDN": "sdn.txt",
   }
   ```

   يحمّل السجل الملف كسولاً في شجرته الخاصة عند أول وصول، و`get_stats()` يبلّغ تلقائياً عن القائمة الجديدة (إذ يمرّ على `_DIALECT_FILE_MAP`).

2. `src/aranorm/core/stop_words_config.py` — وسِّع `valid_dialects` في `StopWordsConfig.__post_init__()` (حالياً `{"EGY", "GLF", "LEV", "IRQ", "NOR", "TUN", "YEM", "MSA"}`) حتى تقبلها نطاقات `dialect_aware`.

لقائمة *فئة* غير لهجية (مثل `filler.txt` أو `internet.txt`)، اتبع النمط القائم بدلاً من ذلك: أضف دالة تحميل كسول (`_load_numbers()` أصغر مثال)، وفرعاً في `get_words()` لاسم النطاق الجديد، ومدخلاً في `get_stats()`.

### 3. تحقَّق واختبر

```bash
aranorm info   # the stop-words table now includes your list
```

أضف عمليات بحث إلى `tests/test_stop_words/test_registry.py` (فيه تثبيت اختباري (fixture) باسم `registry` على مستوى الوحدة النمطية):

```python
def test_is_stop_dialect_sdn(registry: StopWordsRegistry) -> None:
    assert registry.is_stop("أنا", dialect="SDN") is True
```

حدِّث [الكلمات الوقفية](stopwords.md) و`CHANGELOG.md`. قوائم المجالات (`data/stopwords/domains/`) يحملها `DomainStopProcessor` ويُتحقق منها مقابل مجموعة المجالات المدعومة لديه — وسِّع تلك المجموعة عند إضافة ملف مجال.

---

## عملية الإصدار

الإصدارات مؤتمتة بالكامل عبر GitHub Actions: دفع وسم إصدار يبني المُنتَجات ويتحقق منها ثم ينشرها إلى PyPI بـ**رمز API للمشروع مخزَّن كسر GitHub Actions secret**، وينشئ إصدار GitHub مع المُنتَجات مرفقة.

### أين يوجد رقم الإصدار

يظهر نص الإصدارة `1.22.0` في **موضعين يجب أن يظلا متزامنين**:

| الملف | ما يحمل الإصدار |
|---|---|
| `pyproject.toml` | `version = "1.22.0"` تحت `[project]` — مصدر الحقيقة للتحزيم |
| `src/aranorm/__init__.py` | `__version__ = "1.22.0"` — ما يطبعه `aranorm version` |

اختبار المُنتَج المثبَّت لا يُصلب رقم الإصدار حرفياً: بل يؤكد أن مخرج الفحص سلسلة `X.Y.Z` صالحة وأن عقد الـ pipeline يتحقق داخل الـ wheel والـ sdist المبنيين حديثاً؛ فيستمر الاختبار نفسه بالعمل عند كل ترقية بينما يظل يفشل مع أي إصدار مشوّه.

### التزامات سجل التغييرات

يتبع `CHANGELOG.md` صيغة [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) مع عناوين [SemVer](https://semver.org/spec/v2.0.0.html) مثل `## [1.19.0] — 2026-12-09` وأقسام فرعية `### Added / Changed / Fixed`. يضيف كل طلب دمج مدخله إلى القسم غير المُصدر الأعلى أثناء التطوير؛ وعند وقت الإصدار يحصل القسم على رقم إصداره وتاريخه. التغييرات الكاسرة تتطلب إشعار إيقاف وترقية كبرى.

### الفحص المسبق المحلي

```bash
make verify          # format-check + lint + type-check + full test suite
make check-package   # python -m build + twine check dist/*
make installed-smoke # build in a temp dir; install wheel AND sdist; probe both
```

### خط الأنابيب الآلي (`.github/workflows/release.yml`)

المشغِّل: ادفع وسم إصدار (tag) بأمر (`git tag v1.22.0 && git push origin v1.22.0`) أو تشغيل يدوي عبر `workflow_dispatch` (يبني ويتحقق لكنه لا ينشر أبداً).

```
tag push v*.*.*  (or workflow_dispatch — builds but never publishes)
      ▼
  build            Python 3.12, checkout with persist-credentials: false
                   python -m build → twine check dist/* → upload dist/ artifact
      ▼
  verify-artifacts downloads the dists, installs build + -e ".[quality]",
                   runs pytest tests/test_installed_smoke.py -q (installs the
                   wheel AND the sdist in isolation, probes public API + version)
      ▼  (only for tag pushes)
  publish-to-pypi   environment "pypi",
                   pypa/gh-action-pypi-publish@release/v1 with the
                   PYPI_API_TOKEN repository secret (user __token__)
      ▼  (only for tag pushes)
  github-release    permissions contents: write, softprops/action-gh-release@v3
                   with dist/* attached, generate-release-notes: true
```

النشر مزدوج البوابة: مهمة `publish-to-pypi` لا تعمل إلا بشرط `if: startsWith(github.ref, 'refs/tags/')` **و** فقط بعد نجاح `verify-artifacts` — فلا يمكن لـ wheel مكسور أن يصل إلى PyPI أبداً.

**إعداد المشرف لمرة واحدة**: خزِّن رمز PyPI API كسر مستودع باسم `PYPI_API_TOKEN` (الإعدادات ← Secrets and variables ← Actions ← New repository secret). بيئة `pypi` موجودة بالفعل؛ ويمكن اشتراط موافقة يدوية اختيارياً كبوابة إضافية، ويُستبدل الرمز من نفس صفحة الإعدادات كلما لزم.

### قائمة التحقق الكاملة للإصدار

1. حدِّث الإصدار في **كلا** الملفين المذكورين أعلاه.
2. أنجز قسم `CHANGELOG.md` (الإصدار + التاريخ).
3. ادمج في `main`؛ انتظر نجاح سير عمل `Quality` على إصدارات Python الخمسة كلها.
4. أنشئ الوسم وادفعه: `git tag vX.Y.Z && git push origin vX.Y.Z`.
5. راقب سير عمل `Release`: بناء ← تحقق ← نشر ← إصدار GitHub.
6. أكِّد الإصدار الجديد على <https://pypi.org/p/aranorm>.

---

## مسار طلب الدمج والمساهمة

القواعد الكاملة تعيش في [CONTRIBUTING.md](../../CONTRIBUTING.md)؛ والنسخة المختصرة:

1. **التفريع (Branch)**: تفرَّع من `main` ببادئة تقليدية: `feat/`، `fix/`، `docs/`، `refactor/`، `perf/`، `test/`، `chore/`.
2. **التغيير (Change)**: غيِّر الشيفرة بارتكارات (commits) ذرّية ووصفية. كل مسار شيفرة تلمسه يحصل على اختبارات؛ وكل شيء عام يحصل على سلسلة توثيق بنمط Google فيها `Example` واحد على الأقل.
3. **سجل التغييرات (Changelog)**: أضف مدخلاً تحت القسم غير المُصدر.
4. **البوابة (Gate)**: يجب أن ينجح `make verify` محلياً — قائمة التحقق في قالب طلب الدمج تطلب هذا بالضبط إضافة إلى توثيق محدَّث.
5. **افتح طلب الدمج (pull request)** مقابل `main` في `Alqudimi/AraNorm`، واملأ القالب ثنائي اللغة (الوصف، نوع التغيير، قائمة التحقق، المراجع)، ودع التكامل المستمر يؤكد.
6. **المراجعة (Review)**: يراجع أحد المشرفين؛ وطلبات الدمج التي تضيف معالجات أو محللات أو تكاملات يجب أن تتضمن اختبارات وحدة بتغطية ≥ 90 % على الشيفرة الجديدة.

تمر الأخطاء والميزات عبر قوالب مسائل GitHub (يطلب `bug_report.md` إصدار `aranorm version` وإصدار Python ومثالاً أصغرياً قابلاً لإعادة الإنتاج؛ ويطلب `feature_request.md` حالة الاستخدام قبل التنفيذ). أما مسائل الأمان فتتبع مساراً مختلفاً وخاصاً — انظر [دليل الأمان والتحصين](security.md).

أدلة ذات صلة: [الاختبارات](testing.md) لاتفاقيات حزمة الاختبارات، و[المعمارية](architecture.md) لكيفية انطباق الطبقات معاً، و[استكشاف الأخطاء وإصلاحها](troubleshooting.md) حين يسيء شيء ما السلوك.
