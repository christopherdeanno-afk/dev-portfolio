# Library Organization QA Test Plan

Current tests cover:

- normalized tag uniqueness and idempotent assignment;
- tag rename/delete behavior;
- invalid name rejection;
- nested folders and duplicate-sibling refusal;
- cycle prevention;
- deletion guards for child/assigned folders;
- favorite idempotency;
- organization persistence across exact repeated import;
- tag/folder/favorites search filters.
