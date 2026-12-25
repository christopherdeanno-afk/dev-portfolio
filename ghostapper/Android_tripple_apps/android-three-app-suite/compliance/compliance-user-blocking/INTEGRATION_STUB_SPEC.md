# Integration Stub Spec - User Blocking

FINISH_ME_STATUS: INCOMPLETE
FINISH_ME_ALERT: FINISH ME! THIS SPEC MUST MATCH IMPLEMENTATION BEFORE RELEASE.

## Source project

- path: /home/deanno/Desktop/GhostApper/compliance/compliance-user-blocking/app_scaffold
- api base: /api/compliance/user-blocking
- table: user_blocks

## App integration target

- app path: /home/deanno/Desktop/GhostApper/Android_tripple_apps/android-three-app-suite
- stub file: /home/deanno/Desktop/GhostApper/Android_tripple_apps/android-three-app-suite/backend/google-play-compliance-stubs/user-blocking.stub.json

## Required integration mapping

- route health: GET /health
- route list: GET /api/compliance/user-blocking/records
- route create: POST /api/compliance/user-blocking/records
- route status: PATCH /api/compliance/user-blocking/records/:id/status

## Required sync docs

- SOLO_PROJECT_MODE.md
- DESIGN_TO_DOC_ALIGNMENT.md
- CHANGELOG.md
- EVIDENCE_LOG.md
- app docs/COMPLIANCE_SOLO_PROJECT_INTEGRATION.md

