# DESIGN TO DOC ALIGNMENT - Compliance Privacy Policy

FINISH_ME_STATUS: INCOMPLETE
FINISH_ME_ALERT: KEEP CODE, POLICY, AND EVIDENCE IN LOCKSTEP.

Mission:
Privacy policy drafting, versioning, publication, and truth-mapping to product behavior.

App design map:

- backend server: app_scaffold/src/server.ts
- route layer: app_scaffold/src/routes.ts
- domain service: app_scaffold/src/service.ts
- record model: app_scaffold/src/models.ts
- api contract: app_scaffold/openapi.yaml
- schema stub: app_scaffold/sql/schema.sql
- ops web ui: app_scaffold/web/index.html and app_scaffold/web/app.js
- test starter: app_scaffold/tests/scenario_matrix.md

Required doc sync on every code change:

1. WORKFLOW.md
2. CHECKLIST.md
3. EVIDENCE_LOG.md
4. CHANGELOG.md
5. HANDOFF.md
6. app_scaffold/TODO_FINISH_ME.md
7. root STATUS_DASHBOARD.md when status changes

Release blockers (all must be finished):

- [ ] remove in-memory placeholder storage
- [ ] add auth and authorization model
- [ ] add payload and business validation
- [ ] add integration tests
- [ ] verify live policy/support URLs
- [ ] attach evidence proving behavior

