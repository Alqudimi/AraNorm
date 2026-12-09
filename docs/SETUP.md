# Detailed Environment Setup — AraNorm

A deeper version of the README quick start, covering edge cases and alternative environments.

## Prerequisites Checklist

- [ ] Python **3.9 or newer** (`python --version` — AraNorm is tested on 3.9, 3.10, 3.11, 3.12 and 3.13)
- [ ] pip (`python -m pip --version`)
- [ ] Git installed (`git --version`) — only needed for cloning the repository, not for using the library
- [ ] That's all — the package is pure Python with **zero mandatory dependencies**; no compiler, no Node, no Java

## Standard Setup (end users)

```bash
pip install aranorm
aranorm version          # → aranorm 1.19.0
```

## Development Setup (contributors)

```bash
git clone https://github.com/Alqudimi/AraNorm.git
cd AraNorm

# create an isolated environment
python -m venv .venv
source .venv/bin/activate      # Linux/macOS
# .venv\Scripts\activate      # Windows

# install inside the environment — editable with quality + packaging tools
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"

# verify the toolchain and the suite
flake8 src tests
mypy src
black --check src tests --line-length=120
pytest -q                      # 2,400+ tests, ~40s
```

There is **no** `requirements.txt` by design: the packaging metadata in `pyproject.toml` is the single source of truth. The extras are:

| Extra | Installs | Purpose |
|---|---|---|
| `.[quality]` | pytest, pytest-cov, hypothesis, black, flake8, mypy | Lint + test toolchain |
| `.[dev]` | quality + build + twine + more | Full development environment |
| `.[camel]` | camel-tools | CAMeL Tools lemmatizer + dialect models |
| `.[sinatools]` | sinatools | Alma lemmatizer (Qabas lexicon) |
| `.[farasa]` | farasapy | Farasa lemmatizer/stemmer (requires Java + QCRI binaries) |
| `.[tashaphyne]` | tashaphyne | Arabic light stemmer |
| `.[arlstem]` | nltk | ARLSTem / ARLSTem2 stemmers |
| `.[models]` | transformers-based stack | Neural CODA / MSA normalization |

## Environment Variables

**None are required.** AraNorm reads no `.env` file and needs no API keys. If you run the CI pipeline of your own project against AraNorm, treat any tokens as your own secrets:

- Never commit tokens or `.env` files.
- This repository itself stores no user secrets in git.

## Running Behind a Proxy

```bash
export HTTP_PROXY=http://proxy:port
export HTTPS_PROXY=http://proxy:port
```

## Verification

```bash
aranorm version       # → aranorm 1.19.0
echo "أَهلاً بكم" | aranorm normalize --preset standard    # → اهلا بكم
```

If both commands succeed, your environment is correct. (If `aranorm` is not on PATH, use `python -m aranorm.cli version`.)

## Common Setup Failures

| Failure | Meaning | Fix |
|---|---|---|
| `python: command not found` | Python missing or named `python3` | Install Python 3.9+ or use `python3` |
| `error: externally-managed-environment` | PEP 668 protected system Python | Use a venv (see above) or `pipx`/`--user` |
| `ImportError: camel_tools` | Optional backend extra missing | `pip install "aranorm[camel]"` or keep `--backend builtin` |
| Java errors with Farasa | Farasa needs a JVM | Install Java 8+ and the QCRI binaries, or use another backend |
| Compiler errors on install | You are installing an extras group that needs build tools | The base install needs none — check which extra you selected |
| Certificates error | Corporate SSL interception | Add your CA to the trust store |

---

Maintained by [Abdulaziz Mohammed Alqudimi](https://github.com/Alqudimi) · Alqudimi Technology
