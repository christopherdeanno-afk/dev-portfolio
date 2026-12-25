# Quick Start

## Create A Project Clone

From the DevPlaybook Standard v1.0.0 folder:

```bash
python3 developer_tools/create_project.py \
  ../DevPlaybook_Projects/invoice-tracker \
  --project-name "Invoice Tracker"
```

The destination must not already exist and must not be inside the template folder. The creator copies the scaffold, preserves all 702 bay files and playbooks, updates the README and project name, and runs architecture validation in the clone.

## Validate The Clone

```bash
cd ../DevPlaybook_Projects/invoice-tracker
python3 logic_path.py --validate
python3 developer_tools/component_manager.py audit
python3 main.py
```

## Bays And Business IDs

DevPlaybook has 702 physical expansion bays:

```text
module_a, module_b, ... module_z,
module_aa, module_ab, ... module_zz
```

The physical bay is capacity. The business component ID is the stable identity your application should depend on.

```text
Physical bay: expansion/bays/module_c.py
Import path:  expansion.bays.module_c
Component ID: invoice_service
```

Use stable component IDs such as `invoice_service`, not names that encode the current bay slot.

## Useful Commands

```bash
python3 developer_tools/component_manager.py audit
python3 developer_tools/component_manager.py list
python3 developer_tools/component_manager.py list --all
python3 developer_tools/component_manager.py stage path/to/component.py
python3 developer_tools/component_manager.py profile show
python3 developer_tools/atomic_code_editor.py
```

The integration commands are transactional. If validation fails after a write attempt, the manager restores the previous bay and assignment manifest and reports the underlying cause.

## GitHub Updates

If the seller grants access to a private GitHub repository for licensed customers, use that repository for updates and tagged releases. Do not publish or mirror the paid source into a public repository.
