# Database Migration and Evolution QA Test Plan

Pass 03 migration tests hand-build a Pass 02-style database and verify:

- exact duplicate legacy canonical rows consolidate to one;
- both historical import observations remain represented;
- repeated identical source import linkage is populated;
- differing legacy records sharing stable identity make initialization fail closed;
- conflicting rows remain intact after refusal.
