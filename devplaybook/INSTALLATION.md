# Installation

## Supported Environment

DevPlaybook Standard v1.0.0 was release-tested on:

- Python 3.10.12.
- Linux Pop!_OS/Ubuntu-style environment.
- Standard-library runtime with no third-party production dependency.
- `pytest` as the development/test dependency.
- Tkinter available for the atomic editor.

The project declares `requires-python = ">=3.10"` in `pyproject.toml`. Other Python 3.10+ environments may work, but this release was tested on the environment above.

## Tkinter Requirement

The atomic editor uses Python Tk. On many Linux systems Tkinter is packaged separately. Check it with:

```bash
python3 - <<'PY'
import tkinter
print("tkinter import: ok")
PY
```

If that fails, install your distribution's Tk package, commonly `python3-tk`, then rerun the check.

## Install For Validation

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -e ".[dev]"
```

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
py -m pip install -e ".[dev]"
```

## Validate

```bash
python3 developer_tools/component_manager.py audit
python3 logic_path.py --validate
python3 -m pytest -p no:cacheprovider
python3 main.py
```

Runtime execution can create `.devplaybook_data/store.json`. That directory is generated state and should not be committed or copied into master release archives.
