# Database Migration and Evolution

Status: **PASS 03 BOUNDED LEGACY BACKFILL IMPLEMENTED; GENERAL MIGRATION SYSTEM INCOMPLETE**

Pass 03 activates only a narrow migration path needed to evolve Pass 01/02 development databases into the new identity model.

On initialization, missing additive schema is created. Existing legacy canonical conversations are grouped by the new bounded stable identity. Exact duplicate raw records can be consolidated to one canonical survivor while preserving import observations. Differing records under one identity stop the migration rather than being guessed away.
