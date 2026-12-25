# DevPlaybook

DevPlaybook is a cloneable Python application scaffold for building application code in pre-wired expansion bays. It implements the architecture, logic-path, and atomic-editor principles preserved in `docs/playbooks/`: explicit structure, complete failure reporting, no silent fallback, real quarantine, transactional startup, durable file replacement, and expansion capacity that exists before it is needed.

This README is the operational manual for both the master scaffold and projects created from it.

## Current State

- DevPlaybook V5 (`0.5.0`).
- Python 3.10 or newer.
- Standard-library runtime with no third-party production dependency.
- `pytest` is the only development dependency.
- 702 physical expansion bays: A-Z, then AA-ZZ.
- 701 unassigned bays in the pristine scaffold.
- Bay B assigned to the real JSON database component `expansion_b_database`.
- One authoritative architecture view in `logic_path.py`.
- One authoritative assignment manifest in `expansion/assignments.json`.
- One strict application profile in `config/application_profile.json`.
- One strict project-contract manifest in `config/component_contracts.json`.
- Registered and active business-ID resolution in `expansion/runtime.py`.
- A profile-driven process door in `application_launcher.py`.
- Profile-driven GUI business-component resolution without editing built-in routes.
- Explicit application-owned database mode when no scaffold provider is required.
- Project contracts with named required keyword-only arguments.
- Configured-clone-neutral framework tests and dynamic disposable bay selection.
- One integration implementation in `developer_tools/component_manager.py`, used by both the CLI and atomic editor.
- Transactional startup, complete shutdown, debugger, strainer, configuration-driven routing, atomic source saving, single-component integration, and all-or-nothing application batch integration.

## Governing Rules

1. Build application-specific modules in expansion bays from the beginning.
2. Keep scaffold infrastructure in its owned package unless the platform itself needs to change.
3. Register source and metadata together through the component manager or atomic editor.
4. Treat intake as inert staging, never as application code.
5. Declare architecture relationships explicitly; do not infer them from imports or filenames.
6. Wire real Python calls explicitly. Architecture metadata records truth but does not execute code.
7. Resolve assigned modules by business component ID through `expansion.runtime`.
8. Run the complete check after edits.
9. Let required failures terminate with their original traceback.
10. Configure activation, GUI resolution, optional database ownership, and the process entry component in one application profile.

## Quick Start

From the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -e ".[dev]"
make check
python3 main.py
```

On Windows PowerShell, activate with:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
py -m pip install -e ".[dev]"
py logic_path.py --validate
py -m pytest -p no:cacheprovider
py main.py
```

The test application prints:

```text
DevPlaybook test app is running.
```

Its JSON database creates `.devplaybook_data/store.json` when the selected provider connects. That directory is generated state and is ignored by Git and by the project creator.

## Create An Application Project

Keep the master scaffold separate from applications created from it:

```text
Desktop/
|-- DevPlaybook/
`-- DevPlaybook_Projects/
    `-- invoice-tracker/
```

Create a project with the Python tool:

```bash
cd ~/Desktop/DevPlaybook
python3 developer_tools/create_project.py \
  ../DevPlaybook_Projects/invoice-tracker \
  --project-name "Invoice Tracker"
```

Or use Make variables:

```bash
make clone \
  PROJECT_TARGET=../DevPlaybook_Projects/invoice-tracker \
  PROJECT_NAME="Invoice Tracker"
```

The target directory must not already exist and must not be inside the template directory. The creator:

1. Validates that the template's required files exist.
2. Copies the complete scaffold, including all 702 bay files, GUI routes, tests, tools, and playbooks.
3. Excludes caches, virtual environments, build output, runtime data, lock files, temporary atomic files, and staged intake source.
4. Keeps `intake/.gitkeep` so the empty intake directory survives.
5. Replaces the first README heading with the requested display name.
6. Normalizes the `[project].name` value in `pyproject.toml`.
7. Verifies critical clone files.
8. Runs `python logic_path.py --validate` inside the clone.
9. When the copied application profile is configured, runs its declared no-network smoke test through `application_launcher.py --smoke-test`.

Framework tests copied into a configured project discover unassigned bays from that project's manifest. They do not assume that A, C, D, or E remain free, and profile tests do not assume that a generated application is still the pristine unconfigured scaffold.

Project creation is transactional. If naming, structural verification, architecture validation, or configured application smoke testing fails, the incomplete destination is removed. Clone validation does not create a virtual environment, install development dependencies, run the full test suite, or enter the normal application workflow. Enter the new folder and perform the quick-start commands before development.

Use `--no-validate` only when deliberately copying into an environment that cannot execute Python yet:

```bash
python3 developer_tools/create_project.py ../offline-copy --no-validate
```

The resulting project still contains the creator, so a generated application can itself create another complete project.

## The Bay Model

An expansion bay has two identities:

| Identity | Example | Meaning |
| --- | --- | --- |
| Physical slot | `module_c` | Stable capacity and filename. |
| Python file | `expansion/bays/module_c.py` | The source location assigned to that slot. |
| Import path | `expansion.bays.module_c` | The importable module path. |
| Component ID | `invoice_service` | Stable business identity used by configuration and logic path. |
| Display name | `Invoice Service` | Human-readable label. |

Code should reason about the component ID. The slot tells the scaffold where that component currently lives.

### Bay Sequence

The sequence is deterministic:

```text
module_a, module_b, ... module_z,
module_aa, module_ab, ... module_az,
module_ba, module_bb, ... module_bz,
...
module_za, module_zb, ... module_zz
```

That is 26 one-letter labels plus 26 x 26 two-letter labels, for 702 physical bays. There is no `module_aaa`.

Bay names are lowercase. The component manager accepts `a`, `A`, or `module_a` as input and normalizes it to `module_a`. Physical files and manifest keys always use `module_<lowercase_label>`.

### Unassigned Bays

Every unassigned bay is a real, importable Python file:

```python
"""Structurally valid unassigned expansion bay module_c."""

SLOT_ID = "module_c"


def validate() -> bool:
    return True
```

It reports `UNASSIGNED`, exposes the expansion contract, and is not shown in the atomic editor's normal editable-script selector. It appears in the separate available-bay selector.

Do not put application code directly into this file while leaving the manifest unassigned. That creates source which the architecture still describes as empty. Integration exists to change both sides together.

### Assigned Bays

An assignment replaces the structural source in one bay and adds a metadata record to `expansion/assignments.json`. The assigned component becomes part of the logic-path registry under its business component ID and is shown in the editor's normal script selector.

The pristine scaffold contains this assignment:

```text
module_b -> expansion_b_database [AVAILABLE declaration, ACTIVE by default config]
```

Bay B implements a locked, atomically written JSON key/value store and replaces the strained `legacy_database` component.

## Naming Convention

Use these names consistently:

| Item | Convention | Example |
| --- | --- | --- |
| Project directory | lowercase kebab case | `invoice-tracker` |
| Python package or ordinary source file | lowercase snake case | `invoice_service.py` |
| Component ID | lowercase snake case, beginning with a letter | `invoice_service` |
| Physical bay ID | `module_` plus A-ZZ lowercase label | `module_ac` |
| Functions and variables | lowercase snake case | `create_invoice` |
| Classes | Pascal case | `InvoiceRepository` |
| Constants | uppercase snake case | `DEFAULT_CURRENCY` |
| Tests | `test_<subject>.py` | `test_invoice_service.py` |
| Environment variables | uppercase with `DEVPLAYBOOK_` prefix | `DEVPLAYBOOK_ACTIVE_EXPANSIONS` |

A component ID must match `^[a-z][a-z0-9_]*$` and must be unique across the complete architecture. Do not encode the bay label in the business ID. `invoice_service` remains meaningful if its physical slot ever changes; `module_c_invoice_service` confuses capacity with identity.

## Project Tree

This is the complete authored structure. The `module_*.py` range represents 702 physical files, all of which are present.

```text
.
|-- .gitignore
|-- Makefile
|-- README.md
|-- application_launcher.py
|-- main.py
|-- logic_path.py
|-- pyproject.toml
|-- config/
|   |-- __init__.py
|   |-- application_profile.json
|   |-- application_profile.py
|   |-- component_contracts.json
|   |-- settings.py
|   `-- validation.py
|-- core/
|   |-- __init__.py
|   |-- contracts.py
|   |-- file_lock.py
|   |-- lifecycle.py
|   |-- lifecycle_plan.py
|   |-- project_contracts.py
|   |-- startup.py
|   `-- validation.py
|-- debugger/
|   |-- __init__.py
|   |-- context.py
|   |-- debugger.py
|   |-- diagnostics.py
|   |-- events.py
|   `-- traceback_handler.py
|-- developer_tools/
|   |-- __init__.py
|   |-- atomic_code_editor.py
|   |-- component_manager.py
|   `-- create_project.py
|-- docs/
|   |-- architecture_semantics.md
|   |-- module_development_workflow.md
|   `-- playbooks/
|       |-- README.md
|       |-- atomic_code_editor_master_implementation_playbook.txt
|       |-- logic_path_master_implementation_playbook.txt
|       `-- master_software_architecture_playbook.txt
|-- expansion/
|   |-- __init__.py
|   |-- assignments.json
|   |-- registry.py
|   |-- runtime.py
|   `-- bays/
|       |-- __init__.py
|       |-- module_a.py
|       |-- module_b.py
|       |-- ... 698 physical files ...
|       |-- module_zy.py
|       `-- module_zz.py
|-- gui/
|   |-- __init__.py
|   |-- gui_primary.py
|   |-- gui_reserve_a.py
|   |-- gui_reserve_b.py
|   |-- gui_reserve_c.py
|   `-- router.py
|-- intake/
|   `-- .gitkeep
|-- logs/
|   `-- .gitkeep
|-- services/
|   |-- __init__.py
|   |-- database_service.py
|   |-- example_service.py
|   |-- legacy_database.py
|   `-- service_manager.py
|-- strainer/
|   |-- __init__.py
|   |-- strainer.py
|   `-- validation.py
`-- tests/
    |-- test_application_profile.py
    |-- test_atomic_code_editor.py
    |-- test_batch_integration.py
    |-- test_component_manager.py
    |-- test_create_project.py
    |-- test_debugger.py
    |-- test_expansion_database.py
    |-- test_expansion_registry.py
    |-- test_expansion_runtime.py
    |-- test_lifecycle_hardening.py
    |-- test_logic_path.py
    |-- test_project_contracts.py
    |-- test_service_provider.py
    |-- test_startup_validation.py
    `-- test_strainer_and_gui.py
```

### Ownership Boundaries

| Path | Responsibility | Normal application work? |
| --- | --- | --- |
| `expansion/bays/` | Assigned application components and physical capacity | Yes, through integration and the atomic editor. |
| `intake/` | Inert local staging | Temporary only. |
| `expansion/assignments.json` | Authoritative bay-to-component metadata | Changed transactionally by the manager. |
| `config/application_profile.json` | Application entry, activation, GUI, database, and quarantine selection | Changed transactionally by the manager/editor. |
| `config/component_contracts.json` | Project-owned structural interfaces | Yes, using the strict documented schema. |
| `expansion/registry.py` | Bay identity generation and assignment loading | Scaffold infrastructure. |
| `expansion/runtime.py` | Registered and active business-ID resolution | Scaffold infrastructure. |
| `services/` | Stable runtime service boundaries | Change only to add a real platform entry point. |
| `gui/` | Configurable user-facing routes | Change when building a real GUI route. |
| `core/` | Contracts, lifecycle, startup, validation, locking | Scaffold infrastructure. |
| `logic_path.py` | Architecture registry, validation, graph, CLI/API | Scaffold infrastructure. |
| `debugger/` | Fatal reports, diagnostics, runtime context, events | Scaffold infrastructure. |
| `strainer/` | Explicit execution quarantine | Scaffold infrastructure. |
| `developer_tools/` | Atomic editing, integration, cloning | Scaffold infrastructure. |
| `tests/` | Regression and application tests | Yes. Add tests for every component and runtime path. |

## Build A Module

Start with real source, not an empty shell. Every integrated component must define and declare `validate()` even when it uses no named contract.

Example `invoice_service.py`:

```python
"""Invoice creation workflow."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Invoice:
    invoice_id: str
    amount_cents: int


def validate() -> bool:
    if Invoice.__name__ != "Invoice":
        raise RuntimeError("Invoice type is unavailable")
    return True


def create_invoice(invoice_id: str, amount_cents: int) -> Invoice:
    if not invoice_id:
        raise ValueError("invoice_id is required")
    if amount_cents < 0:
        raise ValueError("amount_cents must not be negative")
    return Invoice(invoice_id=invoice_id, amount_cents=amount_cents)
```

The component manager statically inspects source before changing a bay. At module top level it permits imports, definitions, a module docstring, and definition-safe constant expressions. It rejects executable statements such as file writes, network access, subprocess creation, runtime function calls, loops, and context managers.

Keep side effects inside explicit entry points. Importing a module must define it, not run the application.

## Standard Integration Workflow

The standard lifecycle for a new application component is:

```text
real source -> intake -> metadata -> available bay -> validation/tests -> assigned component
```

### 1. Inspect Capacity

```bash
python3 developer_tools/component_manager.py audit
python3 developer_tools/component_manager.py list
python3 developer_tools/component_manager.py list --all
```

`list` shows every assigned component and a compact available range. `list --all` prints every unassigned bay ID.

### 2. Stage Source

```bash
python3 developer_tools/component_manager.py stage ../component_source/invoice_service.py
```

Staging accepts a regular, non-symlink `.py` file and copies it atomically to `intake/`. It rejects a duplicate intake filename. Staging does not import, register, execute, or architecture-validate the source.

The staged path is ignored by Git. It remains in `intake/` after integration; the bay file becomes the registered source of truth. Remove the ignored staging copy after successful integration when it is no longer useful.

### 3. Integrate Source

```bash
python3 developer_tools/component_manager.py integrate \
  module_a \
  intake/invoice_service.py \
  --id invoice_service \
  --display-name "Invoice Service" \
  --role service \
  --contract service \
  --entry-points validate,create_invoice \
  --config-keys DEVPLAYBOOK_ACTIVE_EXPANSIONS \
  --notes "Creates and persists invoices."
```

`module_a` is an example only. Select a slot currently reported by `component_manager.py list`; never reuse an example label without checking the project's assignments.

The CLI can integrate any valid Python source path directly, but staging first is the normal workflow and is required by the atomic editor UI.

### 4. Update Metadata As Wiring Changes

Assigned components remain editable as the application grows. After changing a component so it calls or depends on another registered component, update its assignment through the manager:

```bash
python3 developer_tools/component_manager.py update app_controller \
  --depends-on invoice_service \
  --calls invoice_service \
  --notes "Application entry point for invoice workflows."
```

Omitted options preserve their current values. Passing an empty string to `--depends-on`, `--calls`, or `--config-keys` clears that list. `--contract none` clears the contract, and `--replaces none` clears the replacement target. The manager locks the assignment and source, validates the complete resulting metadata against the actual bay source, atomically writes the manifest, and runs logic path plus the full tests. It restores the exact previous manifest on failure.

Use `UPDATE METADATA...` in the atomic editor for the same transaction with all current values prefilled. Core scaffold components do not live in the assignment manifest; when one becomes a real caller of a bay component, update that component's declaration in `logic_path.declared_components()` together with its real source change.

### 5. Wire Runtime Behavior

Successful integration means the component is registered, inspectable, editable, and declared `AVAILABLE`. It does not mean the program calls it.

Add a real call from the application component that owns the workflow. Resolve assigned components by business ID rather than hard-coding a bay filename:

```python
from expansion.runtime import resolve_active_entry_point


def create_customer_invoice(invoice_id: str, amount_cents: int) -> object:
    create_invoice = resolve_active_entry_point(
        "invoice_service",
        "create_invoice",
    )
    return create_invoice(invoice_id, amount_cents)
```

Use `load_registered_component()` or `resolve_registered_entry_point()` only for registration checks that must accept an `AVAILABLE` component. Business execution uses `load_active_component()` or `resolve_active_entry_point()`. Both paths reject unknown, unassigned, unavailable, strained, import-failing, and false-validating targets with contextual exceptions; the active path additionally requires profile activation.

Declare `invoice_service` in the caller's `resolves` metadata. Use `calls` only for a direct business control-transfer relationship and `depends_on` for a structural requirement. Never import `expansion.bays.module_<slot>` from application code.

For a complete application, a practical bay layout is:

```text
module_a -> app_controller
module_c -> invoice_repository
module_d -> invoice_service
module_e -> invoice_import_workflow
module_f -> payment_gateway
```

The labels are capacity, not layers. Relationships in the assignment manifest express the architecture. An `app_controller` or workflow component can call the other business components; the selected GUI route or service-manager boundary calls the application controller.

### 6. Configure The Application Profile

An assigned bay starts as `AVAILABLE`. Configure its coherent application activation set transactionally; preserve the default database provider unless the application owns its storage boundary:

```bash
python3 developer_tools/component_manager.py profile configure \
  --profile-id invoice-tracker \
  --application-name "Invoice Tracker" \
  --entry-component app_controller \
  --entry-point main \
  --argument-mode argv \
  --smoke-test-entry-point smoke_test \
  --active-gui gui_primary \
  --strained-modules legacy_database \
  --active-expansions expansion_b_database,invoice_service,app_controller \
  --database-provider expansion_b_database
```

The command writes the profile only after validating every referenced component, entry point, GUI, database provider, activation, and strainer relationship. It runs architecture validation, the declared smoke test, and the full suite, then restores the exact prior profile on failure. Environment overrides remain available for deliberate temporary runs.

Use `--database-provider none` when the application owns persistence in its bays and must not initialize the scaffold database service. The durable JSON value becomes `null`; startup keeps an explicit `database_service: None` state and performs no provider connection or fallback.

An application-owned GUI also belongs in a bay. Integrate it with role `gui`, contract `gui`, and entry points `validate`, `initialize`, `start`, and `shutdown`; put its component ID in `active_expansions`; then use that business ID for `--active-gui`. A batch plan can commit the GUI source, assignment, and profile selection together. `gui_primary.py` and the reserve files remain framework routes and do not need application-specific edits.

### 7. Test The Real Path

Add focused tests under `tests/`, then run:

```bash
make check
python3 application_launcher.py --smoke-test
python3 application_launcher.py
```

An import test is insufficient. Exercise the entry point, failure behavior, caller, configuration, state changes, and shutdown path.

## Atomic Application Batch

Use a batch plan when components depend on one another or when integration and activation must commit together. Every source is parsed and every metadata record is validated before a project file changes. The manager then locks the assignment and profile registries, snapshots every target, writes the complete set, runs architecture validation and tests once, and restores every bay, the manifest, and the profile byte-for-byte on any failure.

```bash
python3 developer_tools/component_manager.py integrate-batch \
  intake/invoice_application_plan.json
```

Paths in `source` are resolved relative to the plan file. The schema is strict; unknown or missing fields fail instead of being ignored:

```json
{
  "schema_version": 1,
  "components": [
    {
      "slot_id": "module_a",
      "source": "invoice_service.py",
      "component_id": "invoice_service",
      "display_name": "Invoice Service",
      "role": "service",
      "contract": "service",
      "entry_points": ["validate", "create_invoice"],
      "depends_on": [],
      "calls": [],
      "resolves": [],
      "replaces": null,
      "config_keys": [],
      "notes": "Creates validated invoice records."
    },
    {
      "slot_id": "module_c",
      "source": "invoice_app.py",
      "component_id": "invoice_app",
      "display_name": "Invoice Application",
      "role": "application",
      "contract": "developer_tool",
      "entry_points": ["validate", "smoke_test", "main"],
      "depends_on": ["expansion_runtime", "invoice_service"],
      "calls": [],
      "resolves": ["invoice_service"],
      "replaces": null,
      "config_keys": ["DEVPLAYBOOK_ACTIVE_EXPANSIONS"],
      "notes": "Profile-driven application process entry."
    }
  ],
  "application_profile": {
    "schema_version": 1,
    "profile_id": "invoice-tracker",
    "application_name": "Invoice Tracker",
    "configured": true,
    "entry_component": "invoice_app",
    "entry_point": "main",
    "argument_mode": "argv",
    "smoke_test_entry_point": "smoke_test",
    "active_gui": "gui_primary",
    "disabled_guis": [],
    "strained_modules": ["legacy_database"],
    "active_expansions": [
      "expansion_b_database",
      "invoice_service",
      "invoice_app"
    ],
    "active_database_provider": "expansion_b_database"
  }
}
```

Set `application_profile` to `null` for a registration-only batch. A configured batch runs its declared smoke test before commit. `--no-tests` skips pytest but never skips logic-path or configured smoke validation. The atomic editor exposes the same operation through `INTEGRATE BATCH...`.

## Atomic Editor Workflow

Launch the standalone Tkinter editor from the project root:

```bash
python3 developer_tools/atomic_code_editor.py
```

The editor has three distinct inventories and two project-level transactions:

1. The registered-script selector contains editable components returned by `logic_path.get_editable_scripts()`.
2. The intake selector contains staged `.py` files.
3. The available-bay selector contains only `UNASSIGNED` bays.
4. `INTEGRATE BATCH...` selects and commits a complete strict JSON plan.
5. `APPLICATION PROFILE...` loads every current profile value and configures the runnable process door transactionally.

`UPDATE METADATA...` is enabled by context: it updates assignment metadata for a selected bay component and rejects scaffold components that are not backed by an assignment.

### Add And Integrate In The GUI

1. Press `ADD SOURCE...` and select a Python file.
2. Select the staged filename in `Intake source`.
3. Select a physical slot in `Available bay`.
4. Press `INTEGRATE...`.
5. Review component ID, display name, role, contract, entry points, dependencies, calls, resolutions, replacement, configuration keys, and notes.
6. Press `INTEGRATE`.
7. Wait for architecture validation and the complete test suite.
8. The new business component becomes the selected editable script only after success.

The integration dialog infers top-level function and class names but does not infer architecture. Review the entry-point list and enter every relationship deliberately.

### Edit An Assigned Module

1. Select the component by business ID.
2. Edit the real registered source shown in the file line.
3. Press `Ctrl+S` or the save button.
4. Press `UPDATE METADATA...` when the edit changed entry points, dependencies, calls, replacement, configuration keys, role, contract, or notes.
5. Run `make check` after the save.

The save path:

- Re-queries logic path before saving.
- Rejects non-editable, moved, missing, outside-root, non-Python, or symlink source.
- Uses a non-blocking advisory lock.
- Compares device, inode, and SHA-256 identity with the loaded document.
- Preserves the detected Python encoding and file mode.
- Compiles the proposed text and verifies declared top-level entry points plus scaffold/project contract signatures before writing.
- Writes and fsyncs a same-directory temporary file.
- Creates a durable recovery copy before replacement.
- Uses `os.replace` for atomic replacement.
- Reads the final file and verifies its hash.
- Restores and verifies the original if post-replacement verification fails.

The editor does not silently merge an external change, force-overwrite a conflict, run full architecture validation after an ordinary save, run tests after an ordinary save, or hot-reload a running Python process. Save success means the file on disk was replaced and verified.

Tkinter and a graphical display are required for the GUI. The editor core, component manager CLI, logic-path CLI, and tests remain usable in a headless environment.

## Integration Transaction

The atomic editor and CLI call the same `ComponentManager` methods for integration, batch integration, metadata updates, and profile configuration. There is no second GUI registry.

Before writes, the manager:

1. Normalizes the slot ID.
2. Requires a regular, non-symlink `.py` source.
3. Decodes source as UTF-8, parses its AST, and compiles it.
4. Rejects inspection-unsafe top-level statements.
5. Validates component naming, display name, role, declared entry points, and contract coverage.
6. Requires `validate` in the declared entry-point list.

Inside an exclusive assignment lock, it:

1. Audits all physical bays.
2. Confirms the selected bay remains unassigned.
3. Saves the exact previous bay bytes, manifest bytes, and bay mode.
4. Atomically writes source bytes into the bay.
5. Atomically writes the new assignment manifest.
6. Audits the resulting bay set.
7. Runs `logic_path.py --validate`.
8. Runs `pytest -p no:cacheprovider` unless `--no-tests` was explicitly used.

Any failure after writes restores the exact previous bay and manifest and audits the restoration. If restoration itself fails, integration raises a distinct `IntegrationRollbackError` rather than reporting a normal failure.

`--no-tests` skips only pytest. Architecture validation still runs. The atomic editor does not expose this shortcut.

Assignment updates use a separate transaction because the source already exists in its bay. The manager locks the manifest and bay source, validates metadata against that exact source, atomically writes only the manifest, runs the same required commands, and restores the old manifest on failure.

Batch integration uses `ComponentManager.integrate_batch()`. It validates every source, identity, slot, relationship, custom contract, and optional profile before locking. It writes all selected bays and one merged manifest/profile state, validates once, and restores every touched path exactly if any component or application check fails.

Profile updates use `ComponentManager.configure_application_profile()`. A partial application profile is never committed; all fields are required by the CLI and editor transaction.

## Assignment Metadata

Each assigned bay has these fields:

| Field | Required | Meaning |
| --- | --- | --- |
| `component_id` | Yes | Unique lowercase snake-case business identity. |
| `display_name` | Yes | Human-readable name. |
| `role` | Yes | Architectural category such as `service`, `workflow`, `integration`, or `database`. |
| `status` | Manager-owned | Written as `AVAILABLE` on integration. |
| `entry_points` | Yes | Top-level callable names exposed by source; must include `validate`. |
| `depends_on` | Optional | Components structurally required by this component. |
| `calls` | Optional | Components this component actually intends to invoke. |
| `resolves` | Optional | Assigned business components dynamically resolved through `expansion.runtime`. |
| `replaces` | Optional | Component superseded by this assignment. |
| `replaced_by` | Manager-owned | Initially `null` for a new assignment. |
| `config_keys` | Optional | Configuration keys that affect behavior. |
| `contract` | Optional | Named scaffold or project structural contract. |
| `notes` | Optional | Operational context. |
| `editable` | Manager-owned | Written as `true` for integrated source. |

`depends_on`, `calls`, and `resolves` are validated graph edges. They do not perform dependency injection or function invocation. Logic path adds separate `GUARDS` edges from the strainer and `RESOLVES` edges from the standard resolver so infrastructure is inspectable without polluting business `CALLS` relationships.

Replacement metadata must be reciprocal. When the replacement target is another assigned bay, the component manager updates both assignment records in the same transaction and marks the target `REPLACED`. When the target is permanent scaffold infrastructure, prepare its hardcoded `replaced_by` declaration explicitly because it does not live in the assignment manifest. Validation still requires the target's effective status to be `STRAINED`, `REPLACED`, or `DISABLED`; an active target causes rollback.

## Contracts

Scaffold contracts live in `core/contracts.py`; project-owned contracts live in `config/component_contracts.json`. Selecting either kind requires every contract entry to appear in assignment metadata and satisfy its callable kind and positional signature. Project contracts cannot override a core contract name.

| Contract | Required entry points |
| --- | --- |
| `application` | `validate()`, `run()`, `stop()` |
| `config` | `load_architecture_config()`, `inspect_architecture_config(config=None)` |
| `debugger` | `validate()`, `initialize()`, `shutdown()`, `inspect_runtime(component_id=None)`, `record_event(event_type, details=None)`, `run_with_traceback(operation, func, *args, **kwargs)` |
| `developer_tool` | `main(argv=None)` |
| `expansion` | `validate()` |
| `database` | `validate()`, `connect(path=None)`, `execute(connection, key, value optional)`, `disconnect(connection)` |
| `gui` | `validate()`, `initialize()`, `start(service_state)`, `shutdown()` |
| `router` | `validate()`, `initialize(config)`, `start_active_gui(state, service_state)`, `shutdown(state=None)` |
| `service` | `validate()` |
| `startup` | `validate()`, `initialize_application()`, `start_application()`, `shutdown_application(runtime)` |
| `strainer` | `validate()`, `initialize(config=None)`, `is_strained(component_id, state=None)`, `require_not_strained(component_id, state=None)` |

Define a project contract before integrating domain interfaces that do not fit the scaffold set. The manifest is strict and supports required functions, classes, or either callable kind:

```json
{
  "schema_version": 1,
  "contracts": {
    "memory_engine": {
      "entries": [
        {
          "name": "Engine",
          "kind": "class",
          "min_positional": 0,
          "max_positional": 1,
          "allow_varargs": false,
          "allow_varkwargs": false,
          "allow_async": false
        },
        {
          "name": "validate",
          "kind": "function",
          "min_positional": 0,
          "max_positional": 0,
          "allow_varargs": false,
          "allow_varkwargs": false,
          "allow_async": false
        }
      ]
    }
  }
}
```

For a class entry, positional limits describe construction after the instance parameter is removed. `max_positional` may be `null` for no upper limit. Add `required_keyword_only` when an API deliberately requires named keyword-only arguments:

```json
{
  "name": "ingest_statement",
  "kind": "function",
  "min_positional": 0,
  "max_positional": 0,
  "allow_varargs": false,
  "allow_varkwargs": false,
  "allow_async": true,
  "required_keyword_only": ["statement_id", "text"]
}
```

The field is optional for V4 manifest compatibility and defaults to an empty list. When present, the names and order must exactly match required keyword-only parameters in source. Custom contract selectors update automatically in the CLI and editor. Incompatible source causes the normal integration transaction to roll back.

Choose `none` only when no stable structural interface exists. The component must still define and declare `validate()` and every callable used by its callers.

Logic path verifies callable existence and signatures. It does not execute contract entry points during architecture inspection. Runtime owners must still call `validate()` and reject a result other than literal `True` where the contract requires it.

## Configuration

Architecture defaults come from the strict `config/application_profile.json` manifest and are read through `config/settings.py`. Environment variables are explicit temporary overrides:

| Variable | Default | Format and effect |
| --- | --- | --- |
| `DEVPLAYBOOK_APPLICATION_NAME` | Profile value | Display name for the configured application. |
| `DEVPLAYBOOK_APPLICATION_COMPONENT` | Profile value | Assigned business component ID used by the launcher. |
| `DEVPLAYBOOK_APPLICATION_ENTRY_POINT` | Profile value | Normal launcher callable. |
| `DEVPLAYBOOK_APPLICATION_ARGUMENT_MODE` | Profile value | `none` or `argv`. |
| `DEVPLAYBOOK_APPLICATION_SMOKE_TEST` | Profile value | Required no-network smoke-test callable. |
| `DEVPLAYBOOK_ACTIVE_GUI` | Profile value | One ready built-in route or active assigned `gui` component ID. |
| `DEVPLAYBOOK_DISABLED_GUIS` | Profile value | Comma-separated GUI component IDs. |
| `DEVPLAYBOOK_STRAINED_MODULES` | Profile value | Comma-separated component IDs that must not import or execute. |
| `DEVPLAYBOOK_ACTIVE_EXPANSIONS` | Profile value | Comma-separated assigned bay component IDs. |
| `DEVPLAYBOOK_ACTIVE_DATABASE_PROVIDER` | Profile value | One active assigned database component; unset uses the profile, while an explicit empty value selects application-owned database mode. |
| `DEVPLAYBOOK_DATABASE_URL` | unset | Secret presence is reported, value is redacted. |
| `DEVPLAYBOOK_API_TOKEN` | unset | Secret presence is reported, value is redacted. |

Comma-separated values are stripped of surrounding whitespace. An unset or empty list variable uses its profile value. Application component, entry point, and smoke-test overrides are all-or-nothing.

Inspect the durable profile:

```bash
python3 developer_tools/component_manager.py profile show
```

Inspect effective configuration without printing secret values:

```bash
python3 logic_path.py config
```

Switch to the runnable alternate GUI:

```bash
DEVPLAYBOOK_ACTIVE_GUI=gui_reserve_a python3 main.py
```

The pristine scaffold profile is deliberately `configured: false`, so `application_launcher.py` refuses to pretend a business application exists. `main.py` remains the scaffold lifecycle test door. After a real profile is configured, use `application_launcher.py` as the application process door.

`gui_reserve_b` and `gui_reserve_c` satisfy the structural GUI contract but are deliberately not runnable. Selecting either fails loudly during routing.

## Status Semantics

Declared capability and effective runtime status are separate:

| Status | Meaning |
| --- | --- |
| `ACTIVE` | Selected and allowed to participate in normal execution. |
| `AVAILABLE` | Installed, valid, and selectable but not selected. |
| `RESERVE` | Structurally wired and intentionally not selectable yet. |
| `UNASSIGNED` | Physical bay with no business role. |
| `DISABLED` | Explicitly disabled by configuration. |
| `STRAINED` | Quarantined; import and execution are blocked by architecture inspection and runtime guards. |
| `REPLACED` | Superseded by another registered component. |
| `FAILED_VALIDATION` | Declared validation failure state. |
| `MISSING` | Required source is absent. |
| `UNKNOWN` | Unrecognized or unresolved state. |

The assignment manifest declares capability. Configuration derives effective status for GUIs, database providers, active expansions, disabled routes, and strained components.

Registration validation and active execution are separate. `load_registered_component()` permits an assigned `AVAILABLE` component to import and self-validate without authorizing business work. `load_active_component()` performs the same checks and requires the component ID in the current active expansion set. Strained assignments are not imported during architecture or expansion validation.

## Logic Path

`logic_path.py` is the first architecture hop. `main.py` and `application_launcher.py` call `logic_path.bootstrap()` before importing or resolving normal business startup.

The graph can declare multiple `process_root` components. Orphan detection traverses the dependency graph from every process door, so a standalone launcher or developer tool does not need a broad orphan exemption. An active component unreachable from every declared root still fails validation.

### Validation And Maps

```bash
python3 logic_path.py --validate
python3 logic_path.py
python3 logic_path.py --compact
python3 logic_path.py --json
```

The default map summarizes unassigned bays instead of printing 701 nearly identical entries. The expansion topic prints all physical bay components:

```bash
python3 logic_path.py expansion
```

### Topics And Components

```bash
python3 logic_path.py startup
python3 logic_path.py shutdown
python3 logic_path.py gui
python3 logic_path.py expansion
python3 logic_path.py strainer
python3 logic_path.py config
python3 logic_path.py invoice_service
python3 logic_path.py invoice_service --verbose
```

Component inspection reports role, effective and declared status, file, entry points, dependencies, callers, calls, configuration, replacement, strainer state, and validation. Verbose mode adds module import, contract, editability, absolute path, and notes.

### Graph Queries

```bash
python3 logic_path.py --forward app_controller --scope runtime
python3 logic_path.py --reverse invoice_repository --scope dependency
python3 logic_path.py --path app_controller invoice_repository --scope runtime
python3 logic_path.py --impact invoice_repository --scope all
```

Available scopes:

| Scope | Edge types |
| --- | --- |
| `runtime` | `INITIALIZES`, `CALLS`, `ROUTES_TO`, `RESOLVES` |
| `dependency` | `DEPENDS_ON` |
| `resolution` | `RESOLVES`, `GUARDS` |
| `lifecycle` | `INITIALIZES`, `SHUTS_DOWN` |
| `configuration` | `CONFIGURES`, `BLOCKS`, `REPLACES` |
| `all` | Every edge type. |

`RESOLVES` shows business-ID lookup without claiming a direct Python import edge; `GUARDS` shows the strainer boundary applied by the standard resolver. The CLI returns distinct nonzero codes for generic failure, validation failure, missing component, invalid routing, dependency cycle, and contract violation. Fatal output includes a traceback.

The accepted command set is the output of:

```bash
python3 logic_path.py --help
```

The preserved logic-path playbook includes broader design examples such as `--markdown`, `--dot`, `--snapshot`, and `--search`. Those flags are not implemented by the current parser and must not be used as operational commands.

## Startup And Shutdown

The lifecycle order is defined once in `core/lifecycle_plan.py`.

Initialization proceeds through:

```text
debugger
config
config_validation
strainer
startup_validation
expansion
service_manager
gui_router
```

The selected GUI then starts and returns the application result.

Each completed startup operation registers cleanup. If a later operation fails, completed components unwind in reverse order. If rollback also fails, `StartupRollbackError` retains the original startup exception and every cleanup traceback.

Normal shutdown attempts every component in this order:

```text
gui_router
service_manager
expansion
debugger
```

A cleanup failure does not prevent later cleanups. `LifecycleCleanupError` reports every failed component with exception type, message, and traceback.

## Strainer And Replacement

The strainer is explicit quarantine. Configure component IDs with:

```bash
export DEVPLAYBOOK_STRAINED_MODULES=legacy_database,broken_gateway
python3 logic_path.py strainer
```

Logic path does not import strained modules. It parses their source with `ast` and verifies declared entry points and contract signatures statically. Runtime provider selection independently rejects strained providers, and callable code can use `strainer.require_not_strained()` as a direct guard.

Straining does not silently select a replacement. Configure and wire the replacement explicitly. Replacement metadata must agree in both directions and the replacement must be a real registered component.

## Database Boundary

`services/database_service.py` is the stable runtime consumer of the selected database provider. It resolves built-in providers or assigned bay providers, verifies the database entry points, connects once, delegates reads and writes, and disconnects during service shutdown. When `active_database_provider` is `null`, it returns explicit `None` state and does not import, connect, or silently choose a provider.

The default Bay B provider:

- Stores a JSON object at `.devplaybook_data/store.json` by default.
- Uses a private sentinel so writing JSON `null` is distinct from reading a key.
- Uses cross-platform advisory file locking.
- Writes same-directory temporary JSON, fsyncs it, verifies it, and atomically replaces the store.
- Rejects corrupted JSON and non-object roots.

## GUI Routes

`gui/router.py` recognizes four stable framework routes:

| Route | State | Current behavior |
| --- | --- | --- |
| `gui_primary` | Ready | Runs the test application service path. |
| `gui_reserve_a` | Ready | Runnable alternate route used to prove configuration switching. |
| `gui_reserve_b` | Reserve | Structural contract only; selection fails. |
| `gui_reserve_c` | Reserve | Structural contract only; selection fails. |

The application GUI routes are Python route modules, separate from the Tkinter atomic editor. Application GUIs can be assigned bay components instead of modifications to these files. The router resolves a non-built-in `active_gui` by business ID, requires an active assignment with role and contract `gui`, validates it, initializes it, and owns shutdown. The atomic editor's profile dialog lists built-in and assigned GUI components and offers a blank database-provider selection for application-owned persistence.

## Debugger

Fatal failures are reported to stderr with:

- Exception type and message.
- Complete traceback.
- Component ID and operation when known.
- Current working directory, arguments, Python executable/version, process ID, and platform.
- `DEVPLAYBOOK_` environment values with names containing secret tokens redacted.
- Logic-path component diagnostics and inspection commands.

Inspect manually:

```bash
python3 -m debugger.debugger main
python3 -m debugger.debugger invoice_service
python3 -m debugger.debugger invoice_service --breakpoint
```

Runtime lifecycle events are stored in memory for diagnostics. The required `logs/` directory is available for application logging, but the scaffold does not pretend that terminal tracebacks have been persisted there.

If the debugger reporter itself fails while `main.py` is handling a fatal exception, a standard-library fallback prints both the primary exception and the reporter failure.

## Validation And Tests

Run the complete local gate:

```bash
make check
```

It performs:

```bash
python3 developer_tools/component_manager.py audit
python3 logic_path.py --validate
python3 -m pytest -p no:cacheprovider
```

Then exercise the real process:

```bash
python3 main.py
```

The existing suite covers:

- All 702 physical bay identities and assignment consistency.
- Separate editable and available-bay inventories.
- Successful transactional integration and exact rollback on failure.
- Atomic multi-component integration with one validation pass and exact all-file rollback.
- Transactional assigned-GUI integration, profile resolution, real `main.py` execution, and unchanged built-in routes.
- Strict application-profile validation, launcher argument forwarding, and real smoke execution.
- Configured-clone smoke validation and complete failed-destination removal.
- Registered versus active business-ID resolution, strainer rejection, and literal-`True` validation.
- Project-owned function/class contracts, required keyword-only APIs, and transactional incompatible-source rejection.
- Multiple process roots plus distinct resolution and guard graph edges.
- Rejection of inspection-unsafe intake source.
- Complete clone creation and clone-from-clone behavior.
- Architecture scopes, paths, status derivation, routing, cycles, orphans, replacements, and strained static inspection.
- Import-time side-effect guards for network, subprocess, thread, and Tk root creation.
- Transactional startup rollback and complete shutdown after failures.
- Atomic-editor syntax, contract, path, symlink, external-change, lock, identity, and recovery behavior.
- Debugger traceback preservation, context redaction, diagnostics, and fallback reporting.
- JSON database atomicity, corruption failure, null persistence, and concurrent writers.
- Database-provider selection, application-owned database mode, strainer enforcement, and GUI route switching.

Add application tests next to these. Integration runs the full suite by default, so a component is not committed to a bay when it breaks existing behavior.

## Make Targets

| Command | Action |
| --- | --- |
| `make audit` | Audit physical bays and assignments. |
| `make validate` | Validate the architecture. |
| `make check` | Run audit, architecture validation, and tests. |
| `make map` | Print the architecture map. |
| `make gui` | Print GUI routing. |
| `make expansion` | Print every expansion component. |
| `make strainer` | Print quarantine state. |
| `make config` | Print redacted architecture configuration. |
| `make test` | Run pytest without its cache provider. |
| `make run` | Run the test application. |
| `make launch` | Run the configured application launcher. |
| `make smoke` | Run the configured application's declared smoke test. |
| `make profile` | Print the durable application profile. |
| `make editor` | Launch the atomic editor. |
| `make clone PROJECT_TARGET=... PROJECT_NAME="..."` | Create and validate a new project. |

Override `PYTHON` when needed:

```bash
make check PYTHON=.venv/bin/python
```

## Recovery And Troubleshooting

### `component manager audit` fails

Read the complete traceback. Common causes are a missing bay file, an unexpected `module_*.py`, invalid JSON, an unknown manifest slot, a missing declared entry point, or a symlinked bay.

If only unassigned bay files are missing, recreate them explicitly:

```bash
python3 developer_tools/component_manager.py initialize-bays
python3 developer_tools/component_manager.py audit
```

The command refuses to synthesize a missing assigned bay because that would destroy business source by pretending it was empty.

### Integration says the bay was restored

The source or metadata failed architecture validation or tests. The selected bay and assignment manifest have been restored. Read the chained traceback, fix the intake source or metadata, and retry. Check unknown dependency IDs, missing contract methods, duplicate component IDs, routing conflicts, and replacement reciprocity.

### The integrated component never runs

Check all three facts separately:

1. `python3 logic_path.py <component_id> --verbose` shows the assignment.
2. `DEVPLAYBOOK_ACTIVE_EXPANSIONS` includes the component and logic path reports `ACTIVE`.
3. The application profile includes the component and names the correct process entry component.
4. A real caller resolves and invokes the component, and its `resolves`/`calls` metadata records the actual relationship.

Registration and activation without a caller produce an installed component, not runtime behavior.

### Atomic save rejects an external change

Another process replaced or edited the file after it was loaded. Reload the registered source, review the actual disk contents, reapply the intended edit, and save again. The editor deliberately has no force-overwrite path.

### Atomic editor cannot start

Run these first:

```bash
python3 logic_path.py --validate
python3 -c "import tkinter; print(tkinter.TkVersion)"
```

On a headless machine, use the component-manager CLI and an ordinary editor, then run `make check`. A graphical display is required only for the Tkinter UI.

### Active database provider validation fails

The provider must be a registered `database` role, declared `ACTIVE` or `AVAILABLE`, absent from the strainer, and included in `DEVPLAYBOOK_ACTIVE_EXPANSIONS` when it lives in a bay.

### A reserve GUI fails at startup

This is expected for `gui_reserve_b` and `gui_reserve_c`. They are structural routes, not assigned runtime implementations. Use `gui_primary`, `gui_reserve_a`, or implement the reserve route completely before selecting it.

## Documentation Authority

Read the documentation in this order:

1. `README.md` for exact setup, commands, bay workflow, and operations.
2. `docs/architecture_semantics.md` for enforced status, edge, lifecycle, contract, strainer, and atomicity meanings.
3. `docs/module_development_workflow.md` for the concise bay-first checklist.
4. `docs/playbooks/README.md` for the mapping between preserved design examples and the current A-ZZ implementation.
5. The three original text playbooks for the permanent architectural and failure-handling philosophy.

The original playbooks are preserved verbatim. Their A/B/C file examples predate the physical A-ZZ registry, and some broader CLI examples are not accepted by the current tools. Use each tool's `--help` output as the exact parser contract.

## Completion Checklist

Before calling an application component complete, verify all of the following:

- Real source exists and contains actual behavior.
- `validate()` raises on required failure and returns `True` on success.
- Every declared entry point exists.
- The selected contract and function signatures agree.
- Component ID, role, dependencies, calls, configuration keys, and notes are accurate.
- Dynamic business-ID lookups are declared in `resolves`; direct business transfers are declared in `calls`.
- The assigned bay and manifest were written by the integration transaction.
- Logic path reports the intended declared and effective statuses.
- A real runtime caller exists.
- Runtime calls and metadata edges agree.
- Activation preserves every other required active expansion.
- The application profile identifies a real entry point and literal-`True` no-network smoke test.
- Strained and replacement declarations are reciprocal and explicit.
- Focused unit tests cover success and failure.
- Integration tests exercise the real caller and shutdown path.
- `make check` passes.
- `python3 main.py` exercises the intended application path without hidden fallback.
