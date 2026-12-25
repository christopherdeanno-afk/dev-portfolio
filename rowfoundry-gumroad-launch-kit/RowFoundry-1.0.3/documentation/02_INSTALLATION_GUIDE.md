# 02 — Installation Guide

> **STATUS: WORKING FOR THE LINUX BUYER AND DEVELOPMENT INSTALL PATH**

For a no-assumptions buyer walkthrough, read
[Buyer Quick Start](../BUYER_QUICKSTART.md) first.

## Linux install

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip "setuptools>=68"
python -m pip install --no-build-isolation -e .
rowfoundry doctor
```

For test and lint tooling, install the development extra:

```bash
python -m pip install --no-build-isolation -e ".[dev]"
python -m pytest
```

Windows and macOS buyer flows are not yet validated. Do not present them as
supported for this release.

## Verify a clean installed package

```bash
python scripts/verify_isolated_install.py
```

That command builds a wheel, creates a new virtual environment, installs the wheel without downloading runtime dependencies, runs the installed CLI, and creates a test SQLite database.

## NOT FINISHED

No graphical installer, signed executable, macOS app bundle, Linux package, notarization, or automatic updater exists.
