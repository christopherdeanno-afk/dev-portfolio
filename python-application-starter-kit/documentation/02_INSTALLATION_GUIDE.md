# 02 — Installation Guide

> **STATUS: WORKING FOR SOURCE AND ISOLATED WHEEL INSTALLATION**

## Development install

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m pytest
```

Windows PowerShell activation:

```powershell
.venv\Scripts\Activate.ps1
```

## Verify a clean installed package

```bash
python scripts/verify_isolated_install.py
```

That command builds a wheel, creates a new virtual environment, installs the wheel without downloading runtime dependencies, runs the installed CLI, and creates a test SQLite database.

## NOT FINISHED

No graphical installer, signed executable, macOS app bundle, Linux package, notarization, or automatic updater exists.
