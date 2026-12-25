# Start Here

Product: DevPlaybook Standard v1.0.0

DevPlaybook Standard v1.0.0 is the first commercial Standard release, packaged from the verified DevPlaybook V4 / 0.4.0 source line. The source tree still reports `0.4.0` internally because that is the immutable source identity used for audit and testing.

DevPlaybook is a Python development scaffold and architecture toolkit. It includes the command-line framework, 702 A-ZZ expansion bays, project cloning, architecture validation, component integration tooling, a Tk atomic code editor, profile-driven application launching, and preserved source playbooks.

## First Rule

Keep one extracted copy as your untouched master. Build real applications in clones created by the project creator.

```bash
python3 developer_tools/create_project.py ../DevPlaybook_Projects/my-app --project-name "My App"
```

## Validate The Master

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -e ".[dev]"
python3 developer_tools/component_manager.py audit
python3 logic_path.py --validate
python3 -m pytest -p no:cacheprovider
python3 main.py
```

Expected key results:

```text
COMPONENT MANAGER AUDIT: PASS
LOGIC PATH VALIDATION: PASS
89 passed
DevPlaybook test app is running.
```

## Read Next

- `SOURCE_VERSION_MAP.md` explains the Gumroad v1.0.0 and internal V4 / 0.4.0 mapping.
- `INSTALLATION.md` covers environment setup.
- `QUICK_START.md` covers clone creation and bay concepts.
- `KNOWN_LIMITATIONS.md` documents V1 boundaries.
- `LICENSE.txt` contains the commercial license terms.
