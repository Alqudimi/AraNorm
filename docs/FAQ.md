# FAQ — Frequently Asked Questions — AraNorm

> Starter FAQ. The complete, deep FAQ (30+ questions with executed answers) lives in [faq.md](faq.md).

## General

**Q: What is AraNorm in one line?**
A: Production-grade Arabic text normalization and analysis: MSA, 7 dialect groups, Arabizi, 41 processors, a 250-name analysis toolkit (51 engines + 56 one-shot helpers, 33 of them top-level), 20 one-call corpus report surfaces, lemmatization & stemming, an 87-command CLI and an HTTP server — with zero mandatory dependencies / تطبيع وتحليل نصوص عربية بجودة إنتاجية: فصحى ولهجات وعربيزي و41 معالجاً وحزمة تحليل من 250 اسماً (51 محركاً و56 دالة فورية) و20 سطح تقرير مجموعة بنداء واحد وإشتقاق وتجذيع وواجهة سطر من 87 أمراً وخادم HTTP — بصفر تبعيات إلزامية.

**Q: Is it free? Under what license?**
A: Yes — MIT License. See [LICENSE](../LICENSE).

**Q: Who maintains it?**
A: [Abdulaziz Mohammed Alqudimi](https://github.com/Alqudimi) (Alqudimi Technology). Community contributions are welcome via pull requests.

**Q: Can I use it in commercial projects?**
A: Yes — the MIT license permits commercial use, modification, and distribution; keep the license notice.

**Q: Where do I get it?**
A: [PyPI](https://pypi.org/project/aranorm/) — `pip install aranorm` (current release: 1.69.0).

## Installation & Setup

**Q: The install command fails. What do I check first?**
A: (1) Python is 3.9 or newer (`python --version` — tested through 3.13), (2) your pip is reasonably recent (`pip install --upgrade pip`), (3) your network/proxy allows PyPI downloads. Then read the exact error text — AraNorm has zero mandatory dependencies, so a failing install is almost always an environment issue.

**Q: Do I need a `.env` file or API keys?**
A: **No.** AraNorm needs no secrets, no accounts and no config files to run. Configuration is presets, `--config` JSON/YAML files, and CLI flags — see [configuration.md](configuration.md).

**Q: Which optional extras exist and what do they need?**
A: Lemmatization backends: `"aranorm[sinatools]"` (Alma/Qabas), `"aranorm[camel]"` (CAMeL Tools MLE), `"aranorm[farasa]"` (needs Java + QCRI binaries). Stemming backends: `"aranorm[tashaphyne]"`, `"aranorm[arlstem]"` (NLTK), plus Farasa. Neural CODA normalization: `"aranorm[models]"` (Transformers). The built-in backends need nothing. Details: [SETUP.md](SETUP.md) and [lemmatization-stemming.md](lemmatization-stemming.md).

**Q: Windows/macOS/Linux?**
A: All work — the package is pure Python with no compiled parts. The CI matrix runs Linux (3.9–3.13); macOS and Windows are supported by the same code. On Windows, prefer WSL2 or set `chcp 65001` for correct UTF-8 output.

## Usage

**Q: Where are the runnable commands?**
A: [GUIDE.md](GUIDE.md) for a walkthrough, [cli.md](cli.md) for all 87 commands, and [api.md](api.md) for the Python API. AI agents: read [llms.txt](../llms.txt) and [llms-full.txt](../llms-full.txt) at the repo root.

**Q: How do I analyze a whole collection of Arabic documents in one call?**
A: The one-call corpus report family — 20 surfaces, each answering one routing question: `corpus_roots(texts)` (which documents are root-rich / templated, and the corpus-wide derivation vocabulary), `corpus_idioms(texts)` (which documents lean on fixed expressions and which canonical forms/categories dominate), `corpus_dates(texts)` (which documents carry calendar dates and which years dominate), `corpus_figurative(texts)` (which documents lean on rhetorical figures), `corpus_numbers(texts)` (which documents are data-backed (quantified) and which read vague), plus `corpus_topics()`, `timeline()`, `corpus_sentiment()`, `corpus_emotions()`, `corpus_entities()`, `corpus_readability()`, `corpus_dialects()`, `corpus_style()`, `corpus_keywords()`, `corpus_complexity()`, `corpus_quality()`, `corpus_summarize()`, `corpus_spelling()`, `corpus_fillers()` and `corpus_loanwords()`. Every surface runs the exact single-text engine (zero drift), reports the honest evidenced/unevidenced split, and carries `to_dict()`/`to_json()`. CLI: the matching `*report` commands (`rootsreport`, `idiomsreport`, ...).

**Q: How do I check the installed version?**
A: `aranorm version` (a **subcommand**, not `--version`) — prints `aranorm 1.69.0` for the current release.

**Q: Arabic output looks wrong / reversed in my terminal.**
A: Your terminal, not the library — AraNorm emits correct UTF-8. Use a bidi-aware terminal or view the `--json` output, which escapes nothing and keeps logical order.

**Q: Something behaves differently than documented.**
A: That is a documentation bug — please [open an issue](../../issues/new/choose) with your Python version and the exact command/output.

## Development

**Q: How do I run the test suite?**
A: `pip install -e ".[dev]"` then `pytest -q` — 4,578 tests run in about two minutes on a laptop. Quality gates: `flake8 src tests && mypy src && black --check src tests --line-length=120`.

**Q: How is this different from other Arabic NLP tools?**
A: One typed package instead of a pile of incompatible tools — normalization, Arabizi, dialect handling, stop words, lemmatization, stemming, 45+ analyzers and corpus surfaces and serving in one dependency-free install, with deterministic output and an llms.txt surface for AI agents. Comparison table: [README.md](../README.md).

---

Maintained by [Abdulaziz Mohammed Alqudimi](https://github.com/Alqudimi) · Alqudimi Technology · abodx1234freey@gmail.com
