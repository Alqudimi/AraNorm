# Troubleshooting — AraNorm

> Starter troubleshooting guide. The deep guide — every exception, every error message, every recovery pattern, all captured from real executions — lives in [error-handling.md](error-handling.md).

## Before You Start

1. **Read the actual error** — first and last lines carry most of the signal.
2. **Reproduce it** — find the smallest text/command that triggers it.
3. **Note your environment** — OS, Python version (`python --version`), AraNorm version (`aranorm version`).

## Quick Diagnosis

```bash
aranorm version                                  # is the package installed and on PATH?
echo "أَهلاً بكم" | aranorm normalize --preset standard   # does the core pipeline work?
python -m aranorm.cli version                    # module entry point — works even if PATH is broken
```

If all three pass, the library is healthy and the issue is in *your* code/config. If any fails, find it below.

## General Problems

### `aranorm: command not found`
The package is not installed, or the console script directory is not on `PATH`.
```bash
pip show aranorm          # is it installed? where?
python -m aranorm.cli version   # always available alternative
```
Fix: `pip install aranorm`, or re-activate your virtual environment, then open a fresh shell.

### `No module named aranorm.__main__` when running `python -m aranorm --help`
Wrong module path — the CLI module is `aranorm.cli`, and the package deliberately ships no `__main__.py`. Use `python -m aranorm.cli <command>` or simply `aranorm <command>`.

### `ImportError: No module named 'camel_tools'` (or `sinatools`, `farasa`, `tashaphyne`, `nltk`)
You selected an optional dictionary backend without installing its extra.
Fix: `pip install "aranorm[camel]"` — or keep using the default `--backend builtin`, which needs nothing.

### Java errors with the Farasa backend
Farasa needs a JVM and QCRI binaries. Install Java 8+ and the Farasa binaries, or switch backends (`--backend builtin` / `--backend alma` for lemmatization).

### Permission denied on install
```bash
python -m venv .venv && source .venv/bin/activate && pip install aranorm
```
Fix: use a virtual environment — never blanket `sudo`.

### `error: externally-managed-environment` (PEP 668)
Your system Python is protected. Fix: create a venv (above) or install with `pipx`.

### Dependency version conflicts
Recreate the environment:
```bash
rm -rf .venv && python -m venv .venv && source .venv/bin/activate && pip install -e ".[dev]"
```

### Port already in use (`aranorm serve`)
```bash
lsof -i :8765             # who holds the port?
kill <PID>                # stop it, or pick another port:
aranorm serve --port 8766
```

### `404` on `POST /v1/stream`
The streaming endpoint is **opt-in** by design. Restart the server with `--streaming-enabled` (optionally restrict it with `--streaming-root <dir>`). Verified endpoints without the flag: `/v1/normalize`, `/v1/batch`, `/health/live`, `/health/ready`.

### `422 invalid_request` over HTTP
Malformed JSON or a missing required field — the response body names the exact problem. Request/response schemas: [server.md](server.md).

### Arabic looks reversed / garbled in the terminal
The library always emits correct UTF-8; legacy terminal code pages don't. Fix: `chcp 65001` (Windows) or use WSL2; in scripts always open files with `encoding="utf-8"`.

### PyPI page gives 404
The project page is exactly `https://pypi.org/project/aranorm/` — links missing the `/project/` segment 404. Verify the installed version with `aranorm version` and the latest release via `https://pypi.org/pypi/aranorm/json`.

## Still Stuck?

- Deep recovery patterns and every exception type: [error-handling.md](error-handling.md)
- Server-specific: [server.md](server.md)
- [Open an issue](../../issues/new/choose) with the output of the three Quick Diagnosis commands — that is usually enough to identify the cause.

---

Maintained by [Abdulaziz Mohammed Alqudimi](https://github.com/Alqudimi) · Alqudimi Technology
