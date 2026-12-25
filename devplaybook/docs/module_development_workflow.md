# Bay-First Module Development Workflow

## Project Location

Keep the master scaffold separate from generated applications:

```text
Desktop/
|-- DevPlaybook/
`-- DevPlaybook_Projects/
    `-- invoice-tracker/
```

Create an application with `developer_tools/create_project.py`. Build and test application functionality inside the generated project, never inside the master template unless improving the template itself.

## Naming

- Project folder: lowercase kebab case, such as `invoice-tracker`.
- Component ID: lowercase snake case, such as `invoice_service`.
- Python functions and files: lowercase snake case.
- Classes: Pascal case.
- Tests: `test_<component_id>.py`.
- Expansion bay identity: stable `module_a` through `module_zz`.

The bay name describes physical capacity. The assigned component ID describes business meaning.

## Default Rule

Build application-specific code in expansion bays from the beginning. Business services, workflows, repositories, integrations, application coordinators, and replacement implementations belong in assigned bays. The stable scaffold infrastructure remains outside the bays so every generated application retains the same lifecycle, debugger, strainer, architecture map, editor, and integration machinery.

Do not hand-edit an unassigned `module_<slot>.py` file or edit `expansion/assignments.json` as two unrelated operations. Use the atomic editor or component manager so source and architecture metadata change as one validated transaction.

## Intake And Integration

1. Implement a real Python source file with `validate()` and every required contract entry point.
2. Add it to `intake/` through the atomic editor or `component_manager.py stage`.
3. Select one `UNASSIGNED` bay.
4. Declare the component ID, display name, role, contract, entry points, dependencies, calls, resolutions, replacement, configuration keys, and notes.
5. Integrate through the atomic editor or component-manager CLI.
6. The manager atomically writes the bay and assignment, then runs logic-path validation and tests.
7. Any failure restores the bay and assignment to their exact previous contents.
8. Wire a real caller to the component. `resolves`, `calls`, and `depends_on` describe the graph; they do not execute Python.
9. Update existing caller metadata through the atomic editor's `UPDATE METADATA...` action or `component_manager.py update` when relationships change.
10. Configure the complete application profile only after its real runtime path exists.

Intake discovery never guesses architecture. An unregistered intake file remains inert and visible until a developer explicitly integrates it. Integration leaves the staged source in `intake/`; the assigned bay is the registered source of truth, and the ignored intake copy may be removed after successful integration.

## Runtime Wiring

Registration proves that a component exists, imports safely, satisfies its declared contract, and has valid architecture relationships. It does not decide when to call the component or what arguments to pass. Wire components explicitly from another assigned bay or from the narrow scaffold boundary that owns the runtime phase:

- Service startup and shutdown enter through `services/service_manager.py`.
- User-facing execution enters through the GUI router, which selects a built-in route or an active assigned GUI business component.
- Database selection enters through `services/database_service.py`.
- Application workflows resolve assigned bays by business component ID with `expansion.runtime`; application code never imports a physical `expansion.bays.module_<slot>` name.

Registration-only checks use `load_registered_component()` or `resolve_registered_entry_point()`. Business execution uses `load_active_component()` or `resolve_active_entry_point()` and therefore requires application-profile activation.

Keep assignment metadata synchronized with that code. A caller that performs a business-ID lookup declares `invoice_repository` in `resolves`; a direct business transfer uses `calls`; a structural requirement uses `depends_on`.

For an assigned bay, use `component_manager.py update <component_id>` or the atomic editor's metadata dialog. The update transaction locks the source and manifest, validates the complete resulting assignment, runs architecture validation and tests, and restores the previous manifest on failure. For a permanent scaffold caller, update its declaration in `logic_path.declared_components()` with the source change because scaffold components are not stored in the bay assignment manifest.

## Multi-Component Applications

When several components depend on one another, use `component_manager.py integrate-batch <plan.json>` or `INTEGRATE BATCH...` in the editor. The strict plan contains complete metadata for every source and may contain the complete configured application profile. All source and metadata are checked first; all selected bays, assignments, and profile values commit together; architecture and tests run once; any failure restores every touched file exactly.

The batch transaction is the standard application-conversion boundary because it never exposes validation to a temporarily incomplete dependency graph. Discover free slots from the target project's assignment manifest; conversion plans and tests must not assume that example bays such as A, C, D, or E remain unassigned.

## Application Profile

Configure `config/application_profile.json` through `component_manager.py profile configure` or `APPLICATION PROFILE...` in the editor. It identifies the application component, normal entry point, no-network smoke entry point, argument mode, active component set, GUI, optional database provider, disabled GUIs, and strained components. Run the finished application through `application_launcher.py`; the launcher enters logic path and active resolution before business code.

For an application GUI, integrate a bay with role and contract `gui`, declare `validate`, `initialize`, `start`, and `shutdown`, activate its business ID, and select that same ID as `active_gui`. Put the GUI and profile in one batch plan when they are introduced together. Do not rewrite a built-in route to make the application reachable.

Use database provider `none` when persistence is owned entirely by application bays. That writes `null` to the profile and prevents the scaffold database boundary from opening any provider. It is an explicit ownership declaration, not fallback selection.

## Project Contracts

Put domain structural contracts in `config/component_contracts.json`, not `core/contracts.py`. Each strict entry declares a function/class/callable name and complete signature limits. Use `required_keyword_only` for APIs such as `async def ingest_statement(*, statement_id, text)`. The CLI and editor discover project contract names automatically. An incompatible component fails architecture validation inside the integration transaction and is restored.

## Scaffold Ownership

Modify scaffold infrastructure only when the application genuinely requires a new platform-level capability or runtime hook. Infrastructure includes lifecycle, configuration, debugger, strainer, core contracts, logic path, bay registry and manager, file locking, and GUI routing. Ordinary application behavior stays in assigned bays.

## Required Completion Checks

```bash
python3 developer_tools/component_manager.py audit
python3 logic_path.py --validate
python3 -m pytest -p no:cacheprovider
python3 main.py
python3 application_launcher.py --smoke-test  # configured applications only
```

A component is not complete merely because its source imports. Its contract, declared relationships, routing, tests, and real runtime path must agree.
