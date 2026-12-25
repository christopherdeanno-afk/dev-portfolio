# DevPlaybook Architecture Semantics

This file defines the local meanings enforced by `logic_path.py`. It is part of the scaffold contract.

## Status Authority

The registry declares installed capability. Configuration is the runtime switchboard.

- `Component.status` is the declared capability stored in source metadata.
- `ArchitectureRegistry.effective_status()` derives the runtime status from the current configuration.
- Public logic-path output exposes both `declared_status` and effective `status`.

For switchable GUI, database, and expansion components, `AVAILABLE` means installed and selectable. The selected component becomes effectively `ACTIVE`. A configured strained component becomes effectively `STRAINED` and a disabled GUI becomes effectively `DISABLED`. This prevents static metadata from fighting environment-driven routing.

The complete status vocabulary is:

- `ACTIVE`: selected and allowed to participate in normal execution.
- `AVAILABLE`: valid, installed, and selectable, but not currently selected.
- `RESERVE`: structurally wired and intentionally not selectable yet.
- `UNASSIGNED`: structurally valid expansion slot with no assigned business role.
- `DISABLED`: explicitly turned off by configuration.
- `STRAINED`: explicitly quarantined; execution and validation imports are prohibited.
- `REPLACED`: superseded by another registered component.
- `FAILED_VALIDATION`, `MISSING`, and `UNKNOWN`: failure states that block validation.

## Strainer Boundary

`logic_path.py` never imports a component whose effective status is `STRAINED`. It parses that file with `ast`, verifies declared entry points and contract signatures statically, and reports execution as blocked. Expansion registration skips strained assignments, and `expansion.runtime` independently refuses them before import.

## Edge Types And Scopes

- `INITIALIZES`: observed startup order.
- `SHUTS_DOWN`: observed shutdown order.
- `DEPENDS_ON`: structural requirement.
- `CALLS`: intended runtime control transfer.
- `ROUTES_TO`: interface or provider selection.
- `REPLACES`: explicit replacement relationship.
- `CONFIGURES`: configuration selects or affects the target.
- `BLOCKS`: strainer prohibits execution of the target.
- `RESOLVES`: a caller or the standard loader resolves an assigned component by business ID.
- `GUARDS`: resolver entry is protected by the strainer boundary.

Traversal commands require one coherent scope. The default is `runtime`.

- `runtime`: `INITIALIZES`, `CALLS`, `ROUTES_TO`, `RESOLVES`
- `dependency`: `DEPENDS_ON`
- `resolution`: `RESOLVES`, `GUARDS`
- `lifecycle`: `INITIALIZES`, `SHUTS_DOWN`
- `configuration`: `CONFIGURES`, `BLOCKS`, `REPLACES`
- `all`: every edge type, used only when deliberately requested

Example: `python3 logic_path.py --path startup lifecycle_plan --scope dependency`.

Orphan detection deliberately combines startup, routing, calls, dependencies, and resolution. Reachability starts from every component marked `process_root`; an active component unreachable from every process door fails validation.

## Contracts And Inspection

Scaffold contracts live in `core/contracts.py`. Project-owned contracts are loaded from the strict `config/component_contracts.json` manifest and cannot override scaffold names. Contract entries declare `function`, `class`, or `callable` plus deterministic positional, variadic, required keyword-only, and async limits. `required_keyword_only` is optional for V4 manifest compatibility and otherwise requires an exact ordered name match. Normal components are imported only to inspect callable entry points and signatures; contract entry points are never executed by `logic_path`. Project imports are tested under guards that reject network connections, subprocess creation, thread starts, and Tk root creation.

Python cannot prove arbitrary import safety statically. New modules must keep top-level code limited to definitions, constants, and imports. Strained modules use the stronger no-import rule above.

## Startup And Shutdown

`core/lifecycle_plan.py` is the single source of truth for initialization and shutdown order. `logic_path` uses that plan to render lifecycle edges, and `core.startup` compares observed initialization events against it.

Startup is transactional. Every successfully initialized component registers a cleanup. If a later step fails, completed components are unwound in reverse order. Rollback failures are aggregated with tracebacks and chained from the original startup exception.

Shutdown attempts every declared cleanup even after one fails. Failures retain the component ID, exception type, message, and traceback. The shutdown graph ends at the debugger; it does not claim that the debugger shuts down `main.py`.

## Database Provider

`services/database_service.py` is the real consumer of `active_database_provider`. It imports only the selected, non-strained provider, validates its contract, owns its connection, delegates reads and writes, and disconnects during service shutdown. A `null` provider is explicit application-owned database mode: the service returns `None` state and performs no import, connection, delegation, or fallback.

The JSON provider uses a private sentinel to distinguish reads from writes, so JSON `null` is a valid stored value.

## A-ZZ Expansion Bays

The scaffold contains 702 physical Python bays: `module_a` through `module_z`, followed by `module_aa` through `module_zz`. `expansion/registry.py` generates the complete expected identity set and combines it with explicit assignments in `expansion/assignments.json`.

Every unassigned bay physically exists, imports safely, exposes `validate()`, and reports `UNASSIGNED`. Unassigned bays are intentionally absent from the normal atomic-editor script selector and appear in its dedicated available-bay selector instead. Bay B is assigned to `expansion_b_database` by default.

`intake/` is non-executable staging. Python files there are not registered, imported, or treated as application code. The component manager copies source into intake explicitly and integrates it only after the developer supplies component identity, role, contract, entry points, dependencies, calls, replacement metadata, and configuration keys.

Single integration writes the selected bay and assignment registry atomically, runs architecture validation and tests, and restores both files if validation fails. Batch integration prevalidates a complete strict plan, writes every selected bay plus one merged assignment/profile state under both registry locks, validates once, and restores every touched path byte-for-byte on failure. The atomic editor is a front end to this same manager API; it does not maintain or rewrite a second registry.

Existing assignments are changed through the manager's metadata-update transaction. It locks the assignment manifest and assigned source, validates the complete proposed metadata against that source, atomically writes the manifest, runs architecture validation and tests, and restores the prior manifest on failure. Omitted CLI fields preserve their current values; explicit empty list fields clear their corresponding relationships.

When one assigned bay replaces another, the same transaction writes reciprocal `replaces` and `replaced_by` fields and marks the target assignment `REPLACED`. A permanent scaffold target must declare its reciprocal relationship in `logic_path.py` because it has no assignment record. Active routing to a replacement target remains a validation error.

Assignment is registration, not execution. The `depends_on`, `calls`, and `resolves` fields create validated graph edges; they do not import a component, inject it into a caller, or invoke an entry point. `expansion.runtime.load_registered_component()` validates assigned capability while permitting `AVAILABLE`; `load_active_component()` additionally requires profile activation. Application code must resolve and call assigned components through a real service, workflow, or GUI path. This separation prevents architecture metadata from becoming an implicit runtime with guessed argument passing or lifecycle behavior.

## Application Profile And Process Door

`config/application_profile.json` is the durable activation authority. Its strict record includes the business entry component, normal and smoke-test entry points, argument mode, active expansions, active GUI, optional database provider, disabled GUIs, and strained components. The component manager and atomic editor update it transactionally under assignment and profile locks.

`active_gui` may select a ready built-in framework route or an assigned business component. An assigned GUI must use role and contract `gui`, declare the complete GUI contract, and appear in `active_expansions`. Batch integration validates and commits its source, assignment, and profile selection as one transaction. `gui/router.py` resolves it through `expansion.runtime`, so application GUI code does not replace or edit `gui_primary.py`.

`application_launcher.py` enters logic path first, resolves the profile target through the active business-ID resolver, preserves `SystemExit`, and reports unexpected exceptions through the debugger with a standard-library fallback. The pristine scaffold is explicitly unconfigured and refuses to act like a finished business application.

Project cloning always validates logic path. A configured clone also runs `application_launcher.py --smoke-test` under an environment with DevPlaybook overrides removed. Any post-copy failure removes the incomplete destination. Framework tests discover disposable bays from the copied assignment manifest and derive expectations from the copied profile, so an application that already occupies early bays remains testable.

Application-specific components are bay-first. New business services, workflows, integrations, repositories, and application coordinators are integrated into bays from the beginning. Permanent scaffold infrastructure remains in its owned packages: lifecycle and contracts in `core/`, configuration in `config/`, architecture inspection in `logic_path.py`, quarantine in `strainer/`, debugging in `debugger/`, bay management in `developer_tools/`, and GUI routing in `gui/`.

## File Locking And Atomic Save Recovery

`core/file_lock.py` provides advisory locks with `fcntl` on POSIX and `msvcrt` on Windows. The database uses blocking locks; the atomic editor rejects a save immediately when its lock is held.

The atomic editor rejects symlink targets, opens source with `O_NOFOLLOW` where available, records device/inode identity, rechecks identity and content immediately before replacement, writes and verifies same-directory temporary files, and uses `os.replace`.

Before replacement it creates a durable recovery copy. If post-replacement verification fails, it atomically restores and verifies the original. If restoration itself fails, `SaveRecoveryFailedError` reports that the on-disk state requires manual inspection. Advisory locks cannot stop an uncooperative external process, so identity and hash checks remain mandatory.

## Validation Style

Validation returns `True` only after all required checks pass. Required failures raise specific exceptions with no success fallback. Callers treat those exceptions as fatal outside explicit test or inspection boundaries.
