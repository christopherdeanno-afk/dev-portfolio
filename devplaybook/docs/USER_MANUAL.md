# DevPlaybook Standard v1.0.0 User Manual

**Customer release:** DevPlaybook Standard v1.0.0  
**Core source line:** DevPlaybook V4  
**Python package version:** 0.4.0  
**Runtime:** Python 3.10+  
**Last updated:** August 1, 2026

---

## Table of Contents

1. [Welcome](#1-welcome)
2. [Who DevPlaybook Is For](#2-who-devplaybook-is-for)
3. [The Core Mental Model](#3-the-core-mental-model)
4. [Installation and Requirements](#4-installation-and-requirements)
5. [First Validation](#5-first-validation)
6. [Repository Tour](#6-repository-tour)
7. [Creating a New Project](#7-creating-a-new-project)
8. [Logic Path](#8-logic-path)
9. [Component IDs](#9-component-ids)
10. [Expansion Bays](#10-expansion-bays)
11. [Component Manager](#11-component-manager)
12. [Application Profiles](#12-application-profiles)
13. [Runtime Resolution](#13-runtime-resolution)
14. [Application Launcher](#14-application-launcher)
15. [GUI Routing](#15-gui-routing)
16. [Strainer](#16-strainer)
17. [Atomic Code Editor](#17-atomic-code-editor)
18. [Debugger and Diagnostics](#18-debugger-and-diagnostics)
19. [Contracts](#19-contracts)
20. [Converting an Existing Application](#20-converting-an-existing-application)
21. [Testing](#21-testing)
22. [Troubleshooting](#22-troubleshooting)
23. [Daily Workflow](#23-daily-workflow)
24. [AI-Assisted Use](#24-ai-assisted-use)
25. [Security and Privacy](#25-security-and-privacy)
26. [Glossary](#26-glossary)
27. [Command Reference](#27-command-reference)
28. [Final Principles](#28-final-principles)

---

## How To Use This Manual

Read chapters 1 through 8 once so the architecture makes sense. After that, use the manual as a shop reference while creating projects, integrating components, configuring profiles, and troubleshooting failures.

The Markdown version is intentionally readable by coding assistants. If you use Claude, ChatGPT, Codex, Gemini, Windsurf, or another assistant, give it this manual and tell it to follow the framework rules instead of guessing.

## 1. Welcome

DevPlaybook Standard v1.0.0 is a Python application architecture platform packaged from the DevPlaybook V4 source line. It is built for developers who want a project to remain inspectable after it grows past the easy stage.

DevPlaybook is not an AI wrapper. It does not require an AI model, API key, token balance, inference service, or monthly AI subscription. It is ordinary Python source with deterministic architecture tools.

DevPlaybook gives you:

- A cloneable Python scaffold with 702 expansion bays.
- A single architecture inspector in `logic_path.py`.
- A strict component registry in `expansion/assignments.json`.
- A strict application profile in `config/application_profile.json`.
- Runtime resolution for assigned expansion-bay components by business ID.
- Component integration, metadata update, profile configuration, and batch integration through Component Manager.
- A Tk-based Atomic Code Editor for guarded source saves.
- Debugger, Strainer, GUI routing, startup validation, and test coverage.

The point is not to make Python magical. The point is to keep the important facts visible: what component exists, where it lives, which entry points it exposes, what it depends on, what it resolves, and what the current runtime profile activates.

## 2. Who DevPlaybook Is For

DevPlaybook is for projects that will change.

It fits:

- Solo developers building Python applications that need a durable structure.
- Developers converting older applications into a clearer architecture.
- Teams that want stable component IDs instead of chasing physical filenames.
- AI-assisted workflows where the assistant needs firm rules and validation.
- CLI tools, services, desktop apps, data workflows, and hybrid applications.

It may be too much for:

- One-file scripts.
- Throwaway demos.
- Projects that do not need explicit component boundaries.
- Environments where Python 3.10+ and the project layout cannot be controlled.

The platform adds structure on purpose. If a project will keep growing, that structure gives you a place to put the next piece without hiding it.

## 3. The Core Mental Model

### Business Component

A business component is the stable identity of a piece of application behavior:

- `invoice_service`
- `payment_gateway`
- `report_generator`
- `expansion_b_database`

The component ID is the name application code and configuration should care about. It stays meaningful even if the implementation moves to another physical slot later.

### Physical Module

A physical module is the Python file that implements a component:

- `expansion/bays/module_b.py`
- `expansion/bays/module_c.py`
- `gui/gui_primary.py`
- `services/database_service.py`

Application-specific code belongs in assigned expansion bays. Built-in scaffold modules live in their owned packages.

### Expansion Runtime

`expansion.runtime` resolves assigned expansion-bay components by business ID. It is not a universal resolver for every built-in framework module. Built-in GUI routes, startup modules, config modules, debugger modules, and services are declared and validated by Logic Path, but they are not all resolved through `expansion.runtime`.

Runtime resolution has two modes:

- Registered resolution loads an assigned component if it exists, is executable, is not strained, imports successfully, and validates with literal `True`.
- Active resolution also requires the component ID to appear in the current profile's `active_expansions`.

### Application Profile

V4 has one persistent profile file:

```text
config/application_profile.json
```

This file is the durable switchboard for the application entry component, entry point, smoke test, active GUI, strained modules, active expansions, and active database provider.

DevPlaybook V4 does not automatically manage separate persistent development, testing, and production profiles. Temporary `DEVPLAYBOOK_*` environment overrides exist, but they do not rewrite the profile.

### Active Expansions

`active_expansions` controls assigned expansion-bay components. It does not activate every built-in scaffold component. Built-in GUI routes use `active_gui` and `disabled_guis`. Built-in services and framework modules use their own routing, startup, or configuration fields.

### Contracts

Contracts are structural entry-point rules. For example:

- `application` requires `validate`, `run`, and `stop`.
- `developer_tool` requires `main`.
- `database` requires `validate`, `connect`, `execute`, and `disconnect`.

V4 validates callable kind and positional signature shape. It does not enforce type annotations or return annotations through contract declarations.

### Strainer

Strainer is an explicit quarantine guard. Framework-controlled guarded resolution calls `require_not_strained`, and `expansion.runtime` uses that guard before loading assigned expansion components. A strained component can raise `strainer.StrainedExecutionBlocked`.

Strainer is not a Python sandbox and not an operating-system security boundary. A normal direct Python import can bypass the guard unless the imported code itself calls `require_not_strained`.

### Transactions

DevPlaybook uses careful local file replacement:

- Individual file replacements use temporary files, `fsync`, and `os.replace`.
- Component Manager snapshots affected files before changing them.
- Handled validation failures trigger restoration attempts.
- Atomic Editor writes a recovery file and verifies final hashes.

V4 does not include a durable multi-file transaction journal. A process kill, power failure, machine failure, or filesystem failure between replacements can potentially leave partial state. DevPlaybook is strong about handled tool failures; it is not a hardware-failure-proof database.

## 4. Installation and Requirements

The primary installation path for customers is the purchased Gumroad ZIP.

```bash
mkdir -p ~/Desktop/DevPlaybook_Standard
cd ~/Desktop/DevPlaybook_Standard
unzip ~/Downloads/DevPlaybook_Standard_1.0.0.zip
cd DevPlaybook_Standard_1.0.0
```

If your extracted folder has a different name, `cd` into that folder instead.

Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -e ".[dev]"
```

The editable install keeps the local source tree as the working copy. The declared development dependency is `pytest>=8.0`; if installing it directly, quote the specifier:

```bash
python3 -m pip install "pytest>=8.0"
```

Runtime requirements:

- Python 3.10 or newer.
- No third-party production runtime dependency declared by the package.
- `pytest` for the framework test suite.
- `tkinter` for the Atomic Code Editor GUI.

On some Linux systems, `tkinter` is provided by an OS package. For Debian/Ubuntu/Pop!_OS-style systems, the package is commonly:

```bash
sudo apt install python3-tk
```

File locking is implemented cross-platform:

- POSIX systems use `fcntl`.
- Windows uses `msvcrt`.

The supplied verification evidence is Linux-based, so customers on other platforms should run the validation and test commands on their machine.

### Platform Notes

Most command examples in this manual use Linux/macOS shell syntax.

On Windows, use `py` instead of `python3` and activate the virtual environment with:

```powershell
.venv\Scripts\Activate.ps1
```

Windows example:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
py -m pip install -e ".[dev]"
py logic_path.py --validate
py -m pytest -p no:cacheprovider
```

On macOS, the Linux-style commands usually work when Python 3.10+ is installed:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -e ".[dev]"
python3 logic_path.py --validate
python3 -m pytest -p no:cacheprovider
```

DevPlaybook is standard Python 3.10+ and includes cross-platform file-locking paths for POSIX systems and Windows. Customers on macOS or Windows should run the included validation and test suite after installation.

If you use an AI coding assistant, you can ask it to translate any shell command in this manual for your operating system.

## 5. First Validation

From the project root:

```bash
python3 logic_path.py --validate
python3 developer_tools/component_manager.py audit
python3 -m pytest -p no:cacheprovider
```

A successful Logic Path validation prints:

```text
LOGIC PATH VALIDATION: PASS
```

A successful Component Manager audit prints:

```text
COMPONENT MANAGER AUDIT: PASS
```

The Makefile wraps the same core checks:

```bash
make check
```

`make check` runs:

- Component Manager audit.
- Logic Path validation.
- Pytest with cache provider disabled.

Run the scaffold application:

```bash
python3 main.py
```

The test application prints:

```text
DevPlaybook test app is running.
```

`main.py` enters Logic Path first, then calls `core.startup.start_application`. The separate `application_launcher.py` is used for configured application components.

## 6. Repository Tour

Important files and directories:

```text
.
|-- Makefile
|-- README.md
|-- application_launcher.py
|-- logic_path.py
|-- main.py
|-- pyproject.toml
|-- config/
|   |-- application_profile.json
|   |-- application_profile.py
|   |-- component_contracts.json
|   |-- settings.py
|   `-- validation.py
|-- core/
|   |-- contracts.py
|   |-- file_lock.py
|   |-- lifecycle.py
|   |-- lifecycle_plan.py
|   |-- project_contracts.py
|   |-- startup.py
|   `-- validation.py
|-- debugger/
|-- developer_tools/
|   |-- atomic_code_editor.py
|   |-- component_manager.py
|   `-- create_project.py
|-- expansion/
|   |-- assignments.json
|   |-- registry.py
|   |-- runtime.py
|   `-- bays/
|       |-- module_a.py
|       |-- module_b.py
|       |-- ...
|       `-- module_zz.py
|-- gui/
|-- intake/
|-- logs/
|-- services/
|-- strainer/
`-- tests/
```

The important source-of-truth files are:

- `logic_path.py` for declared architecture.
- `expansion/assignments.json` for assigned expansion bays.
- `config/application_profile.json` for durable runtime activation.
- `config/component_contracts.json` for project-owned contracts.
- `core/contracts.py` for built-in contracts.

## 7. Creating a New Project

Create application projects outside the master scaffold:

```bash
python3 developer_tools/create_project.py ../DevPlaybook_Projects/invoice-tracker \
  --project-name "Invoice Tracker"
```

The normal success output is:

```text
PROJECT CREATED: <absolute-path>
```

The creator changes:

- The first top-level README heading.
- `[project].name` in `pyproject.toml`.
- `application_name` in `config/application_profile.json`.

It copies the scaffold and explicitly excludes generated or transient material:

- `.git`
- `.mypy_cache`
- `.pytest_cache`
- `.ruff_cache`
- `.venv`
- `__pycache__`
- `build`
- `dist`
- `.devplaybook_data`
- `*.egg-info`
- `*.pyc`
- `*.pyo`
- Atomic Editor temporary and lock files.
- Component Manager temporary and lock files.
- `intake` contents except `intake/.gitkeep`.

It does not parse `.gitignore`. It does not exclude every hidden file. It does not exclude `logs` by rule. It does not know about arbitrary user-data directories unless they match the explicit exclusions.

Clone validation runs:

- Required-file verification.
- `logic_path.py --validate`.
- `application_launcher.py --smoke-test` only when the copied profile is configured.

Clone validation does not separately run Component Manager audit or the full pytest suite. Run `make check` in the new project when you are ready.

Use `--no-validate` only when you intentionally need a copy without executing Python in the clone:

```bash
python3 developer_tools/create_project.py ../offline-copy \
  --project-name "Offline Copy" \
  --no-validate
```

## 8. Logic Path

`logic_path.py` is the architecture map and validator. It can inspect the project without starting the normal application lifecycle.

Common commands:

```bash
python3 logic_path.py
python3 logic_path.py --compact
python3 logic_path.py --validate
python3 logic_path.py --json
python3 logic_path.py gui
python3 logic_path.py expansion
python3 logic_path.py strainer
python3 logic_path.py config
python3 logic_path.py application_launcher --verbose
python3 logic_path.py --forward startup --scope runtime
python3 logic_path.py --reverse expansion_b_database --scope runtime
python3 logic_path.py --path main expansion_b_database --scope runtime
python3 logic_path.py --impact expansion_b_database --scope all
```

Graph scopes:

- `runtime`
- `dependency`
- `resolution`
- `lifecycle`
- `configuration`
- `all`

Logic Path does not call the normal `start_application` workflow during inspection. It can import unstrained component modules while checking entry points and contracts. Imported dependencies may have import-time behavior, so Logic Path inspection should not be described as a malicious-code sandbox.

Strained components are statically inspected without importing the strained module. That is a framework guard, not a general Python security boundary.

Important V4 GUI fact: `gui_reserve_a` is `AVAILABLE` and runnable. It is not a placeholder. `gui_reserve_b` and `gui_reserve_c` are reserve placeholders.

## 9. Component IDs

Component IDs are lowercase snake_case and must match:

```text
^[a-z][a-z0-9_]*$
```

Good:

- `invoice_service`
- `report_generator`
- `expansion_b_database`

Avoid:

- `InvoiceService`
- `invoice-service`
- `module_c_invoice_service`

Do not bake the physical bay into the business ID. The point of a business ID is that `invoice_service` can remain stable even if the code later lives in a different physical file.

## 10. Expansion Bays

DevPlaybook V4 has 702 physical expansion bays:

```text
module_a, module_b, ... module_z,
module_aa, module_ab, ... module_zz
```

There is no `module_aaa`.

The pristine scaffold assigns Bay B:

```text
module_b -> expansion_b_database
```

All other bays begin as structurally valid unassigned expansion files. An unassigned bay is importable and has a `validate()` function, but it is not an application component until Component Manager assigns source and metadata together.

Use Component Manager to integrate new application code:

```bash
python3 developer_tools/component_manager.py list
python3 developer_tools/component_manager.py list --all
python3 developer_tools/component_manager.py stage path/to/invoice_service.py
python3 developer_tools/component_manager.py integrate module_c intake/invoice_service.py \
  --id invoice_service \
  --display-name "Invoice Service" \
  --role service \
  --contract service \
  --entry-points validate,create_invoice \
  --depends-on example_service \
  --calls example_service \
  --resolves "" \
  --config-keys "" \
  --notes "Creates invoices from validated request data."
```

`--no-tests` skips pytest only. It does not skip Logic Path architecture validation.

## 11. Component Manager

Component Manager is the tool for source staging, bay assignment, metadata updates, batch integration, profile configuration, and bay audit.

Commands:

```bash
python3 developer_tools/component_manager.py audit
python3 developer_tools/component_manager.py list
python3 developer_tools/component_manager.py list --all
python3 developer_tools/component_manager.py initialize-bays
python3 developer_tools/component_manager.py stage path/to/source.py
python3 developer_tools/component_manager.py integrate module_c intake/source.py --id source_component --role service --contract service --entry-points validate
python3 developer_tools/component_manager.py update source_component --notes "Updated metadata." --no-tests
python3 developer_tools/component_manager.py integrate-batch intake/batch_plan.json
python3 developer_tools/component_manager.py profile show
```

Source inspection for integration requires:

- A regular non-symlink `.py` file.
- UTF-8 decoding.
- Parseable and compilable Python.
- Inspection-safe top-level structure.
- A declared `validate` entry point.
- Declared entry points represented by top-level function, async-function, or class definitions.
- Static structural-contract compliance.

Inspection-safe top-level structure allows imports, definitions, docstrings, and simple constant assignments. It rejects top-level execution such as writing files, starting threads, opening sockets, or calling arbitrary functions.

After accepted source and metadata are written, validation can import unstrained modules. Those imports may run imported-module side effects. DevPlaybook reduces accidental top-level execution during integration, but it is not a malicious-code sandbox.

Component Manager uses file locks and per-file atomic replacement. For handled failures it attempts to restore the affected bay files, assignment manifest, and profile file. It does not provide a durable multi-file crash journal.

The built-in contract names are:

- `application`
- `config`
- `database`
- `debugger`
- `developer_tool`
- `expansion`
- `gui`
- `router`
- `service`
- `startup`
- `strainer`

## 12. Application Profiles

The persistent V4 profile is:

```text
config/application_profile.json
```

Full schema:

```json
{
  "schema_version": 1,
  "profile_id": "scaffold",
  "application_name": "DevPlaybook",
  "configured": false,
  "entry_component": null,
  "entry_point": null,
  "argument_mode": "none",
  "smoke_test_entry_point": null,
  "active_gui": "gui_primary",
  "disabled_guis": [],
  "strained_modules": ["legacy_database"],
  "active_expansions": ["expansion_b_database"],
  "active_database_provider": "expansion_b_database"
}
```

Field rules:

- `schema_version` must be `1`.
- `profile_id` must be lowercase letters, digits, underscores, or hyphens, beginning with a letter.
- `configured` controls whether the launcher has a real application entry component.
- `argument_mode` is `none` or `argv`.
- `active_gui` must be one of `gui_primary`, `gui_reserve_a`, `gui_reserve_b`, or `gui_reserve_c`.
- V4 cannot set `active_gui` to an expansion component ID.
- `active_expansions` contains assigned expansion-bay component IDs.
- `active_database_provider` is a required non-empty string.
- `active_database_provider` cannot be `null` and cannot be `none`.
- `active_database_provider` must identify an assigned active expansion component and must appear in `active_expansions`.
- A configured profile requires `entry_component`, `entry_point`, and `smoke_test_entry_point`.
- The configured `entry_component` must appear in `active_expansions`.

Configure through Component Manager instead of hand-editing the JSON:

```bash
python3 developer_tools/component_manager.py profile show
python3 developer_tools/component_manager.py profile configure \
  --profile-id invoice-app \
  --application-name "Invoice App" \
  --entry-component invoice_application \
  --entry-point main \
  --argument-mode argv \
  --smoke-test-entry-point smoke_test \
  --active-gui gui_primary \
  --disabled-guis "" \
  --strained-modules legacy_database \
  --active-expansions expansion_b_database,invoice_application \
  --database-provider expansion_b_database
```

`profile configure` writes a complete profile with `configured` set to `true`. It requires:

- `--profile-id`
- `--application-name`
- `--entry-component`
- `--entry-point`
- `--argument-mode`
- `--smoke-test-entry-point`
- `--active-gui`
- `--active-expansions`
- `--database-provider`

`--disabled-guis` and `--strained-modules` default to empty CSV strings. If you omit them, those lists are empty in the newly written profile. Include `legacy_database` if you want to preserve the scaffold's default strained legacy provider.

`profile configure` always runs Logic Path validation and the declared application smoke test. `--no-tests` skips pytest only; it does not skip the smoke test.

Temporary environment overrides are separate from persistent profile configuration:

- `DEVPLAYBOOK_ACTIVE_GUI`
- `DEVPLAYBOOK_DISABLED_GUIS`
- `DEVPLAYBOOK_STRAINED_MODULES`
- `DEVPLAYBOOK_ACTIVE_EXPANSIONS`
- `DEVPLAYBOOK_ACTIVE_DATABASE_PROVIDER`
- `DEVPLAYBOOK_APPLICATION_NAME`
- `DEVPLAYBOOK_APPLICATION_COMPONENT`
- `DEVPLAYBOOK_APPLICATION_ENTRY_POINT`
- `DEVPLAYBOOK_APPLICATION_ARGUMENT_MODE`
- `DEVPLAYBOOK_APPLICATION_SMOKE_TEST`

These variables affect the current process environment. They do not rewrite `config/application_profile.json`.

## 13. Runtime Resolution

`expansion.runtime` resolves assigned expansion-bay components.

Main APIs:

```python
from expansion.runtime import load_registered_component
from expansion.runtime import load_active_component
from expansion.runtime import resolve_registered_entry_point
from expansion.runtime import resolve_active_entry_point
```

Registered example:

```python
from expansion.runtime import resolve_registered_entry_point

validate_database = resolve_registered_entry_point("expansion_b_database", "validate")
assert validate_database() is True
```

Active example:

```python
from config.settings import load_architecture_config
from expansion.runtime import resolve_active_entry_point

config = load_architecture_config()
connect = resolve_active_entry_point("expansion_b_database", "connect", config)
connection = connect()
```

Runtime resolution errors:

- `ComponentResolutionError`
- `ComponentNotRegisteredError`
- `ComponentUnavailableError`
- `ComponentInactiveError`
- `ComponentImportError`
- `ComponentValidationError`
- `ComponentEntryPointError`

A component in `strained_modules` can raise `strainer.StrainedExecutionBlocked`.

`ComponentUnavailableError` covers an assigned component whose declared status is non-executable, including `DISABLED`, `STRAINED`, `REPLACED`, `FAILED_VALIDATION`, `MISSING`, `UNKNOWN`, or `UNASSIGNED`.

The CLI boundary in `application_launcher.py` catches fatal exceptions, prints a fatal report, and returns exit code `1`. Do not assume resolution errors are never caught by the framework.

V4 has no direct component relocation command. Treat relocation as a careful migration: integrate new source and metadata, update references, validate, and remove obsolete metadata only after the new component is active and tested.

## 14. Application Launcher

`application_launcher.py` is the profile-driven process door for real application components. It does not call `core.startup.start_application`. It directly resolves and calls the configured expansion entry point.

Run the configured application:

```bash
python3 application_launcher.py
python3 application_launcher.py one two
```

Run the configured smoke test:

```bash
python3 application_launcher.py --smoke-test
```

`--smoke-test` is recognized only when it is the sole launcher argument.

Launcher rules:

- If `argument_mode` is `none`, the target is called as `target()`.
- If `argument_mode` is `none` and arguments are supplied, the launcher rejects the call.
- If `argument_mode` is `argv`, the target is called as `target(argv)`.
- `argv` excludes the program filename.
- If the target returns `None`, the launcher returns exit code `0`.
- Otherwise, the launcher returns `int(result)`.
- The smoke function is called with no arguments.
- The smoke function must return literal `True`.
- On smoke success, the launcher prints `APPLICATION SMOKE TEST: PASS`.

## 15. GUI Routing

V4 GUI routing is fixed to four built-in route IDs:

- `gui_primary`
- `gui_reserve_a`
- `gui_reserve_b`
- `gui_reserve_c`

`active_gui` must be one of those IDs. Do not integrate a GUI into an expansion bay and put that expansion component ID in `active_gui`; that is not V4 behavior.

Route facts:

- `gui_primary` has `ROUTE_READY = True` and is runnable.
- `gui_reserve_a` has `ROUTE_READY = True` and is a real runnable alternate implementation.
- `gui_reserve_b` has `ROUTE_READY = False`, structurally validates, and raises if `start` is called.
- `gui_reserve_c` has `ROUTE_READY = False`, structurally validates, and raises if `start` is called.

Switch to the runnable alternate:

```bash
python3 developer_tools/component_manager.py profile configure \
  --profile-id invoice-app \
  --application-name "Invoice App" \
  --entry-component invoice_application \
  --entry-point main \
  --argument-mode argv \
  --smoke-test-entry-point smoke_test \
  --active-gui gui_reserve_a \
  --disabled-guis "" \
  --strained-modules legacy_database \
  --active-expansions expansion_b_database,invoice_application \
  --database-provider expansion_b_database
```

Selecting `gui_reserve_b` or `gui_reserve_c` while `ROUTE_READY` is false causes initialization to fail. To make those routes runnable, implement their fixed GUI modules and set `ROUTE_READY = True` after validation.

Return annotations in examples are descriptive. V4 contracts do not enforce return annotations.

## 16. Strainer

Strainer is the explicit quarantine system.

APIs:

```python
from strainer import StrainerState
from strainer import StrainedExecutionBlocked
from strainer import is_strained
from strainer import require_not_strained
```

Direct guard example:

```python
from strainer import StrainerState, require_not_strained

state = StrainerState(frozenset({"legacy_database"}))
require_not_strained("invoice_service", state)
```

If the component is strained, `require_not_strained` raises `StrainedExecutionBlocked`.

Strainer blocks framework-controlled guarded execution. It does not stop every possible Python execution path. A direct ordinary import can bypass the guard unless the imported module calls `require_not_strained` internally.

Replacement validation is stricter than simply listing a replacement. Logic Path requires reciprocal `replaces` and `replaced_by` metadata, and the replaced target's effective status must be `STRAINED`, `REPLACED`, or `DISABLED`.

`profile configure` does not automatically infer or strain the old component. If you replace a component, update the component metadata through Component Manager and configure the profile intentionally.

Safe entry-point change order:

1. Add the new function first.
2. Update metadata transactionally.
3. Remove the obsolete function only after metadata no longer requires it.

## 17. Atomic Code Editor

Start the editor:

```bash
python3 developer_tools/atomic_code_editor.py
```

The editor loads editable components from Logic Path. Assigned expansion components appear in the normal script selector. Unassigned bays appear separately in the available-bay selector.

Normal save checks:

- Authorized project-contained path.
- Regular non-symlink Python file.
- Component is still editable.
- Path has not changed since load.
- Device and inode have not changed since load.
- SHA-256 has not changed externally since load.
- Proposed text is encodable in the detected original Python encoding.
- Python syntax compiles.
- Declared top-level entry points remain present.
- Static structural-contract rules pass.

Normal Atomic Editor save does not call Component Manager's intake inspection-safe-module validator. It validates the currently edited registered source, not a new intake source.

Write path:

- Acquire a non-blocking source lock.
- Write proposed bytes to a temp file.
- Flush and `fsync` the temp file.
- Verify the temp file hash.
- Write a recovery file containing the original source.
- Recheck target identity and hash immediately before replacement.
- Replace with `os.replace`.
- `fsync` the directory where supported.
- Verify final file hash.
- If final verification fails, attempt to restore from the recovery file.

The editor is designed to reject stale saves and recover from handled verification failures. It does not promise no data loss under arbitrary hardware, kernel, filesystem, or power failure.

## 18. Debugger and Diagnostics

CLI:

```bash
python3 debugger/debugger.py
python3 debugger/debugger.py main
python3 debugger/debugger.py main --breakpoint
```

Programmatic diagnostics:

```python
from debugger.diagnostics import inspect_component

diagnostic = inspect_component("invoice_service")
info = diagnostic.as_dict()
```

Manual debugger entry:

```python
from debugger import enter_manual_debugger

enter_manual_debugger("invoice_service")
```

`enter_manual_debugger` prints diagnostic context and enters `pdb.set_trace()`.

Component diagnostics provide:

- Registration lookup status.
- Role.
- Effective status.
- File path.
- Suggested Logic Path inspection command.
- Suggested Logic Path impact command.

Diagnostics do not run arbitrary business validation.

Runtime context includes only environment variables beginning with `DEVPLAYBOOK_`. Secret-looking values are rendered as:

```text
REDACTED
```

The debugger does not print unrelated environment variables.

## 19. Contracts

Contracts are structural signatures, not semantic promises.

V4 validates:

- Function, class, or callable kind.
- Minimum positional capacity.
- Maximum positional capacity.
- Whether `*args` is allowed.
- Whether `**kwargs` is allowed.
- Whether async functions are allowed.
- Class constructor shape after removing the instance parameter.

V4 does not validate:

- Type annotations.
- Return annotations.
- Return-value semantics through the contract declaration.
- Named required keyword-only parameters.

V4 rejects callables with required keyword-only parameters because the contract schema cannot declare those names.

Built-in contracts:

| Contract | Required entries |
| --- | --- |
| `application` | `validate()`, `run()`, `stop()` |
| `config` | `load_architecture_config(config optional)`, `inspect_architecture_config(config optional)` |
| `database` | `validate()`, `connect(path optional)`, `execute(connection, key, value optional)`, `disconnect(connection)` |
| `debugger` | `validate()`, `initialize()`, `shutdown()`, `inspect_runtime(component optional)`, `record_event(event_type, details optional)`, `run_with_traceback(operation, func, *args, **kwargs)` |
| `developer_tool` | `main(argv optional)` |
| `expansion` | `validate(config optional)` |
| `gui` | `validate()`, `initialize()`, `start(service_state)`, `shutdown()` |
| `router` | `validate()`, `initialize(config)`, `start_active_gui(state, service_state)`, `shutdown(state optional)` |
| `service` | `validate()` |
| `startup` | `validate()`, `initialize_application()`, `start_application()`, `shutdown_application(runtime)` |
| `strainer` | `validate()`, `initialize(config optional)`, `is_strained(component_id, state optional)`, `require_not_strained(component_id, state optional)` |

Project-owned contracts live in:

```text
config/component_contracts.json
```

Valid project contract example:

```json
{
  "schema_version": 1,
  "contracts": {
    "api_endpoint": {
      "entries": [
        {
          "name": "validate",
          "kind": "function",
          "min_positional": 0,
          "max_positional": 0,
          "allow_varargs": false,
          "allow_varkwargs": false,
          "allow_async": false
        },
        {
          "name": "handle_request",
          "kind": "function",
          "min_positional": 1,
          "max_positional": 1,
          "allow_varargs": false,
          "allow_varkwargs": false,
          "allow_async": false
        }
      ]
    }
  }
}
```

Project-contract validation is exact:

- Top-level fields must be exactly `schema_version` and `contracts`.
- Contract objects must contain exactly `entries`.
- Entry objects must contain exactly `name`, `kind`, `min_positional`, `max_positional`, `allow_varargs`, `allow_varkwargs`, and `allow_async`.
- Contract names must be lowercase snake_case.
- Entries must be nonempty and unique by name.
- `kind` must be `function`, `class`, or `callable`.
- `max_positional` may be `null` for an unbounded maximum.
- Project contracts cannot override core contract names.

## 20. Converting an Existing Application

Conversion is not automatic magic. DevPlaybook gives you structure, validation, and transactional tools; you still adapt the source.

Recommended conversion flow:

1. Hash and test the original application before conversion.
2. Identify component boundaries.
3. Adapt source so each component has inspection-safe top-level structure.
4. Add `validate()` and declared entry points.
5. Integrate into available expansion bays.
6. Configure the profile with the real application entry component.
7. Run Logic Path, smoke test, and pytest.
8. Compare behavior to the original application.

Portable original hashing:

```bash
python3 - <<'PY'
from pathlib import Path
import hashlib

root = Path("legacy_app")
for path in sorted(root.rglob("*")):
    if path.is_file():
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        print(digest, path.as_posix())
PY
```

Hash the original before conversion and again after conversion if the original tree remains present. Do not compare original hashes directly to transformed bay files; conversion intentionally changes layout and often source shape.

Original smoke commands are application-specific. Do not assume an old application supports the same smoke-test flag or entry-point shape as DevPlaybook's launcher.

Batch integration plan example:

```json
{
  "schema_version": 1,
  "components": [
    {
      "slot_id": "module_c",
      "source": "invoice_store.py",
      "component_id": "invoice_store",
      "display_name": "Invoice Store",
      "role": "service",
      "contract": "service",
      "entry_points": ["validate", "value"],
      "depends_on": [],
      "calls": [],
      "resolves": [],
      "replaces": null,
      "config_keys": [],
      "notes": "Stores invoice data behind a small service boundary."
    },
    {
      "slot_id": "module_d",
      "source": "invoice_application.py",
      "component_id": "invoice_application",
      "display_name": "Invoice Application",
      "role": "application",
      "contract": "developer_tool",
      "entry_points": ["validate", "smoke_test", "main"],
      "depends_on": ["expansion_runtime", "invoice_store"],
      "calls": [],
      "resolves": ["invoice_store"],
      "replaces": null,
      "config_keys": ["DEVPLAYBOOK_ACTIVE_EXPANSIONS"],
      "notes": "Profile-driven application entry component."
    }
  ],
  "application_profile": {
    "schema_version": 1,
    "profile_id": "invoice-app",
    "application_name": "Invoice App",
    "configured": true,
    "entry_component": "invoice_application",
    "entry_point": "main",
    "argument_mode": "argv",
    "smoke_test_entry_point": "smoke_test",
    "active_gui": "gui_primary",
    "disabled_guis": [],
    "strained_modules": ["legacy_database"],
    "active_expansions": [
      "expansion_b_database",
      "invoice_store",
      "invoice_application"
    ],
    "active_database_provider": "expansion_b_database"
  }
}
```

In this example, `expansion_b_database` is already assigned by the pristine scaffold in Bay B. The batch plan integrates `invoice_store` and `invoice_application`, then configures the profile to activate all required assigned expansion components.

Run:

```bash
python3 developer_tools/component_manager.py integrate-batch intake/invoice_batch_plan.json
python3 application_launcher.py --smoke-test
python3 application_launcher.py one two
```

Conversion may require source adaptation because Component Manager rejects inspection-unsafe top-level execution. Imports remain allowed, and later unstrained module imports may execute imported-module side effects.

DevPlaybook encourages fail-fast code, but it does not statically detect every silent fallback inside every function body. Treat fail-fast behavior as an engineering rule enforced through review, tests, and runtime checks.

If your application uses an `ApplicationError`, define it in your application source. It is not a DevPlaybook built-in exception.

## 21. Testing

Standard project command:

```bash
python3 -m pytest -p no:cacheprovider
```

The supplied V4 framework test suite contains 15 test files and 89 framework tests:

- `test_application_profile.py`
- `test_atomic_code_editor.py`
- `test_batch_integration.py`
- `test_component_manager.py`
- `test_create_project.py`
- `test_debugger.py`
- `test_expansion_database.py`
- `test_expansion_registry.py`
- `test_expansion_runtime.py`
- `test_lifecycle_hardening.py`
- `test_logic_path.py`
- `test_project_contracts.py`
- `test_service_provider.py`
- `test_startup_validation.py`
- `test_strainer_and_gui.py`

Representative real test names:

- `test_architecture_validation_passes`
- `test_dependency_cycle_fails_validation`
- `test_registered_resolution_validates_without_requiring_activation`
- `test_active_resolution_requires_explicit_activation`
- `test_strainer_guard_blocks_strained_legacy_database`
- `test_gui_router_can_switch_to_runnable_alternate`
- `test_batch_integration_commits_all_components_once_and_rolls_back_all`
- `test_valid_save_uses_atomic_replacement`
- `test_external_change_rejects_save_and_keeps_external_file`
- `test_runtime_context_redacts_devplaybook_secrets`

When writing your own tests:

- Do not mutate the live master scaffold.
- Create a temporary project clone for mutation tests.
- Do not write destructive Component Manager tests against a live bay such as `module_z`.
- Test Strainer directly with `StrainerState` and `require_not_strained`, or use a temporary configured clone containing assigned expansion components.
- Do not resolve built-in `legacy_database` through `expansion.runtime`; it is a built-in service provider, not an assigned expansion-bay component.

## 22. Troubleshooting

### Logic Path Fails

Run:

```bash
python3 logic_path.py --validate
python3 logic_path.py --json
python3 logic_path.py config
```

Common causes:

- Missing required file or directory.
- Component ID typo.
- Metadata points to the wrong `file_path` or `module_import`.
- Declared entry point is missing.
- Dependency cycle.
- Required contract entry point not declared.
- Required keyword-only argument rejected by V4 contract validation.
- Active expansion references a component that is not assigned to an expansion bay.
- Database provider is missing from `active_expansions`.
- Database provider is `null`, `none`, empty, or not assigned.

### Profile Problems

Inspect first:

```bash
python3 developer_tools/component_manager.py profile show
```

Then run one complete `profile configure` command. The command replaces the complete profile and requires all required arguments.

Do not treat `--no-tests` as a way to bypass architecture validation. It skips pytest only.

### Strained Component

Symptoms may include:

- `StrainedExecutionBlocked`
- active component listed in `strained_modules`
- replacement target metadata mismatch

Fix the profile and metadata intentionally. Profile configuration does not automatically strain a replaced component.

### GUI Route Fails

`gui_reserve_b` and `gui_reserve_c` structurally validate but are not runnable while `ROUTE_READY` is false. Select `gui_primary` or `gui_reserve_a`, or implement the reserve module and set it ready.

### Smoke Test Fails

Check:

- The profile is configured.
- `entry_component` is assigned and active.
- `smoke_test_entry_point` is declared by that component.
- The smoke function takes no arguments.
- The smoke function returns literal `True`.

### Atomic Editor Rejects Save

Common causes:

- The file changed after it was loaded.
- Device or inode changed after load.
- The source path is outside the project root.
- The source is a symlink.
- Proposed text cannot be encoded in the original Python encoding.
- Syntax does not compile.
- A declared entry point was removed.
- Static contract signature rules fail.

Reload before editing if another tool changed the file.

### Integration Rejects Source

Common causes:

- Top-level source performs work during inspection.
- Missing `validate`.
- Declared entry point not present as a top-level function, async function, or class.
- Contract requires an undeclared entry point.
- Required keyword-only argument is present.
- Target bay is already assigned.

## 23. Daily Workflow

Recommended daily loop:

```bash
python3 developer_tools/component_manager.py profile show
python3 logic_path.py --validate
python3 developer_tools/component_manager.py list
python3 -m pytest -p no:cacheprovider
```

When adding a component:

1. Write source in `intake/` or stage it with Component Manager.
2. Inspect available bays with `component_manager.py list`.
3. Integrate through Component Manager.
4. Run Logic Path.
5. Run tests.
6. Configure the profile only when the component should be active.
7. Smoke test with `application_launcher.py --smoke-test`.

When changing metadata:

1. Confirm current state with `component_manager.py list` and `logic_path.py <component_id> --verbose`.
2. Update metadata through Component Manager.
3. Validate and test.

When changing an entry point:

1. Add the new function first.
2. Update assignment metadata through Component Manager.
3. Update the profile if needed with one complete `profile configure` command.
4. Validate and smoke test.
5. Remove obsolete functions only after metadata no longer requires them.

## 24. AI-Assisted Use

AI assistance is optional. DevPlaybook works manually, with a normal IDE, or with a coding assistant.

Good instruction to give an assistant:

```text
You are working in a DevPlaybook Standard v1.0.0 project built from the DevPlaybook V4 / 0.4.0 source line.

Before changing architecture, inspect:
- python3 logic_path.py
- python3 developer_tools/component_manager.py list
- python3 developer_tools/component_manager.py profile show
- config/component_contracts.json

New component integration and metadata changes must go through Component Manager.
Profile changes must use one complete profile configure command.
Assigned source files may be edited through Atomic Code Editor or an external IDE, followed by validation and tests.
Do not hardcode a bay without checking availability.
Do not put application code into an unassigned bay without integrating it.
Keep top-level source inspection-safe: imports, constants, class/function definitions, and docstrings only.
Run python3 logic_path.py --validate and python3 -m pytest -p no:cacheprovider after changes.
```

AI can edit normal application source files. The important boundary is metadata and activation: source edits are different from direct edits to `expansion/assignments.json` or `config/application_profile.json`. Use Component Manager for those protected architecture changes.

## 25. Security and Privacy

DevPlaybook V4 does not automatically load `.env` files.

`config.settings` does not read `.env`, does not provide a `database_url` field, and does not expose secret values through `ArchitectureConfig`.

The settings module records these secret-key names:

- `DEVPLAYBOOK_DATABASE_URL`
- `DEVPLAYBOOK_API_TOKEN`

Logic Path reports whether those names are `CONFIGURED` or `MISSING`. It does not print their values.

Applications must implement their own explicit secret and configuration loading if they need database URLs, API tokens, or other private settings.

Debugger runtime context includes only environment variables beginning with `DEVPLAYBOOK_`. Secret-looking names containing tokens such as `SECRET`, `PASSWORD`, `TOKEN`, `KEY`, `CREDENTIAL`, or `COOKIE` are printed as `REDACTED`.

Security boundaries to understand:

- Strainer is a framework guard, not a Python sandbox.
- Logic Path inspection is not a malicious-code sandbox.
- Atomic writes protect against many handled local failure cases, not arbitrary hardware failure.
- File locks coordinate cooperating DevPlaybook tools; they are not a substitute for OS permissions.

## 26. Glossary

**Active expansion**: An assigned expansion-bay component listed in `active_expansions`.

**Application profile**: The single persistent runtime activation file at `config/application_profile.json`.

**Assigned bay**: A physical expansion bay with business component metadata in `expansion/assignments.json`.

**Bay**: A physical capacity slot from `module_a` through `module_zz`.

**Business component ID**: Stable lowercase snake_case identity for a component.

**Component Manager**: CLI/API for staging, integration, metadata updates, batch integration, profile configuration, and audit.

**Contract**: Structural rule defining required entry points and positional signature capacity.

**Entry point**: Declared callable name exposed by a component.

**Logic Path**: Architecture registry, graph, inspector, and validator in `logic_path.py`.

**Registered resolution**: Loading an assigned expansion component without requiring profile activation.

**Active resolution**: Loading an assigned expansion component only when the profile activates it.

**Strainer**: Explicit quarantine guard that blocks framework-controlled guarded execution.

**Unassigned bay**: Physical bay with structural placeholder source and no application role.

## 27. Command Reference

Install and validate:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -e ".[dev]"
python3 logic_path.py --validate
python3 developer_tools/component_manager.py audit
python3 -m pytest -p no:cacheprovider
```

Makefile:

```bash
make audit
make validate
make test
make check
make map
make gui
make expansion
make strainer
make config
make run
make launch
make smoke
make profile
make editor
```

Project creation:

```bash
python3 developer_tools/create_project.py ../DevPlaybook_Projects/invoice-tracker \
  --project-name "Invoice Tracker"
python3 developer_tools/create_project.py ../offline-copy --no-validate
```

Logic Path:

```bash
python3 logic_path.py
python3 logic_path.py --validate
python3 logic_path.py --json
python3 logic_path.py gui
python3 logic_path.py expansion
python3 logic_path.py strainer
python3 logic_path.py config
python3 logic_path.py --forward startup --scope runtime
python3 logic_path.py --reverse expansion_b_database --scope runtime
python3 logic_path.py --path main expansion_b_database --scope runtime
python3 logic_path.py --impact expansion_b_database --scope all
```

Component Manager:

```bash
python3 developer_tools/component_manager.py audit
python3 developer_tools/component_manager.py list
python3 developer_tools/component_manager.py list --all
python3 developer_tools/component_manager.py stage path/to/source.py
python3 developer_tools/component_manager.py integrate module_c intake/source.py --id source_component --role service --contract service --entry-points validate
python3 developer_tools/component_manager.py update source_component --notes "Updated metadata."
python3 developer_tools/component_manager.py integrate-batch intake/batch_plan.json
python3 developer_tools/component_manager.py profile show
```

Application launcher:

```bash
python3 application_launcher.py
python3 application_launcher.py one two
python3 application_launcher.py --smoke-test
```

Debugger:

```bash
python3 debugger/debugger.py
python3 debugger/debugger.py main
python3 debugger/debugger.py main --breakpoint
```

Atomic Editor:

```bash
python3 developer_tools/atomic_code_editor.py
```

## 28. Final Principles

DevPlaybook works best when you keep these rules:

1. Build application behavior in assigned expansion bays.
2. Keep scaffold infrastructure in its owned packages unless you are changing the platform itself.
3. Use business component IDs in configuration and runtime resolution.
4. Use Component Manager for integration, metadata, profile, and batch changes.
5. Keep source inspection-safe at the top level.
6. Treat `logic_path.py` as the architecture truth.
7. Treat `config/application_profile.json` as the single persistent runtime switchboard.
8. Validate before trusting a change.
9. Test mutations in temporary clones when the operation changes project structure.
10. Let failures be loud, complete, and traceable.

DevPlaybook does not replace engineering judgment. It gives that judgment a structure to work inside.

---

**End of DevPlaybook Standard v1.0.0 User Manual**
