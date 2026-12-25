# Inventory and Lending

> **STATUS: WORKING ENFORCED-RELATIONSHIP EXAMPLE**

## DONE — ACTUALLY IMPLEMENTED

This example creates three real SQLite tables: `item`, `borrower`, and `loan`.

`loan.item_id` and `loan.borrower_id` are real foreign keys. Both use `ON DELETE RESTRICT`. The local browser UI renders readable selectors instead of raw numeric boxes, and record tables show the selected item or borrower label.

The sample-data loader imports source IDs transactionally and remaps the loan references to the new SQLite IDs. This is covered by the top-level automated tests.

Run it from the project root:

```bash
python scripts/setup_project.py
python scripts/load_sample_data.py \
  --config examples/inventory_and_lending/app_config.json \
  --input examples/inventory_and_lending/sample_data/sample_data.json \
  --replace
python -m python_application_starter_kit web \
  --config examples/inventory_and_lending/app_config.json
```

## NOT DONE — DO NOT CLAIM OTHERWISE

This example does not automatically change an item's `status` when a loan is created or returned. That requires hooks or business-rule execution, which is still not implemented.

It also does not provide reports, overdue dashboards, authentication, or destructive migration reconstruction.
