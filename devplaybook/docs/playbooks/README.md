# Playbook Implementation Index

The three text files in this directory are the preserved design sources for DevPlaybook:

- `master_software_architecture_playbook.txt`
- `logic_path_master_implementation_playbook.txt`
- `atomic_code_editor_master_implementation_playbook.txt`

They define the governing principles: complete architecture from the start, explicit failure, no silent fallback, first-hop architecture inspection, real quarantine, pre-wired expansion capacity, explicit GUI routes, and durable atomic source replacement.

## Current Operational Mapping

The original examples describe three conceptual expansion files such as `expansion_a.py`, `expansion_b_database.py`, and `expansion_c.py`. The current implementation extends that model to 702 physical bays in `expansion/bays/`, from `module_a.py` through `module_zz.py`. Business identity and metadata live in `expansion/assignments.json`; Bay B currently contains `expansion_b_database`.

The original logic-path playbook also contains broader command examples such as `--markdown`, `--dot`, `--snapshot`, and `--search`, and the editor playbook contains a `--readonly` example. Those flags are not accepted by the current command parsers. The operational command reference is the root `README.md` and each tool's `--help` output.

The atomic editor now includes intake staging, bay assignment, atomic batch plans, transactional assignment-metadata updates, project-contract discovery, and application-profile configuration as extensions of the original editing workflow. It delegates registry changes to `developer_tools/component_manager.py`; source editing still uses the logic-path inventory and the atomic-save rules from the editor playbook.

V4 adds explicit process roots, registered-versus-active business-ID resolution, `RESOLVES`/`GUARDS` graph edges, a strict application profile, the standard `application_launcher.py` process door, strict project-owned contracts, and configured-clone smoke validation. V5 adds transactional assigned-GUI resolution, explicit application-owned database mode, required keyword-only project contracts, and configured-clone-neutral framework tests. These are implementation extensions of the preserved principles; the three source playbooks remain unchanged.

## Authority

Use the original playbooks for architectural principles and failure philosophy. Use these files for exact current behavior:

- `README.md` for operation and application development.
- `docs/architecture_semantics.md` for statuses, edges, lifecycle, contracts, and inspection rules.
- `docs/module_development_workflow.md` for the bay-first workflow.
- `logic_path.py --help` and `developer_tools/component_manager.py --help` for accepted CLI syntax.
- `expansion/assignments.json` plus `expansion/registry.py` for current bay assignments.

This index is an addendum. The original text files remain unchanged.
