# Inventory and Lending Sample Data

> **STATUS: WORKING RELATIONSHIP-AWARE SAMPLE DATA**

## DONE

`sample_data.json` contains explicit source IDs for items and borrowers. The loader uses those IDs only as import references, creates new database IDs, remaps `loan.item_id` and `loan.borrower_id`, and commits the whole load as one transaction.

Use:

```bash
python scripts/load_sample_data.py \
  --config examples/inventory_and_lending/app_config.json \
  --input examples/inventory_and_lending/sample_data/sample_data.json \
  --replace
```

## NOT FINISHED

This is a small demonstration dataset, not a production inventory dataset. It does not demonstrate cyclic relationships because cyclic import remapping is explicitly unsupported in version 0.3.1.
