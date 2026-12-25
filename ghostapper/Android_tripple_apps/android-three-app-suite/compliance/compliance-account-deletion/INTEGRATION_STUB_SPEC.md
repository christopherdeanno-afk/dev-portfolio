# Integration Stub Spec - Account Deletion

FINISH_ME_STATUS: INCOMPLETE
FINISH_ME_ALERT: FINISH ME! THIS SPEC MUST MATCH IMPLEMENTATION BEFORE RELEASE.

## Source project

- path: /home/deanno/Desktop/GhostApper/compliance/compliance-account-deletion/app_scaffold
- api base: /api/compliance/account-deletion
- table: deletion_requests

## App integration target

- app path: /home/deanno/Desktop/GhostApper/Android_tripple_apps/android-three-app-suite
- stub file: /home/deanno/Desktop/GhostApper/Android_tripple_apps/android-three-app-suite/backend/google-play-compliance-stubs/account-deletion.stub.json

## Required integration mapping

- route health: GET /health
- route list: GET /api/compliance/account-deletion/records
- route create: POST /api/compliance/account-deletion/records
- route status: PATCH /api/compliance/account-deletion/records/:id/status

## Required sync docs

- SOLO_PROJECT_MODE.md
- DESIGN_TO_DOC_ALIGNMENT.md
- CHANGELOG.md
- EVIDENCE_LOG.md
- app docs/COMPLIANCE_SOLO_PROJECT_INTEGRATION.md

