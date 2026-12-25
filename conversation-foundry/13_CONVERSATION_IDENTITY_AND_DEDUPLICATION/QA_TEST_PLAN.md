# Conversation Identity and Deduplication QA Test Plan

Required coverage:

- deterministic IDs/fingerprints;
- exact re-import reuse;
- overlap import with one reuse and one new conversation;
- changed-content stable-ID conflict and transaction rollback;
- duplicate stable identity inside one import;
- repeated-export import linkage;
- legacy exact duplicate consolidation;
- legacy conflicting duplicate refusal;
- repeated-import end-to-end search singularity;
- organization persistence on reused identity.
