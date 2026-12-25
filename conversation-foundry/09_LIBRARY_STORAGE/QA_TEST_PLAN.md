# Library Storage QA Test Plan

Current required checks include:

- first import creates one canonical conversation and one observation;
- exact repeat creates another import/observation but no duplicate canonical conversation;
- overlap import mixes reuse and new insertion correctly;
- changed content under one stable identity rolls back the attempted import;
- duplicate identity within one import fails;
- legacy exact duplicates consolidate safely;
- legacy differing duplicates refuse migration;
- organization remains attached after exact re-import;
- SQLite integrity remains `ok` on verified paths;
- resource warnings are promoted during closure.
