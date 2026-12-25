# Integration Stub Spec - Reviewer Seed Data

FINISH_ME_STATUS: INCOMPLETE
FINISH_ME_ALERT: FINISH ME! THIS SPEC MUST MATCH IMPLEMENTATION BEFORE RELEASE.

## Source project

- path: /home/deanno/Desktop/GhostApper/compliance/compliance-reviewer-seed-data/app_scaffold
- api base: /api/compliance/reviewer-seed-data
- table: reviewer_seed_runs

## App integration target

- app path: /home/deanno/Desktop/GhostApper/Android_tripple_apps/android-three-app-suite
- stub file: /home/deanno/Desktop/GhostApper/Android_tripple_apps/android-three-app-suite/backend/google-play-compliance-stubs/reviewer-seed-data.stub.json

## Required integration mapping

- route health: GET /health
- route list: GET /api/compliance/reviewer-seed-data/records
- route create: POST /api/compliance/reviewer-seed-data/records
- route status: PATCH /api/compliance/reviewer-seed-data/records/:id/status

## Required sync docs

- SOLO_PROJECT_MODE.md
- DESIGN_TO_DOC_ALIGNMENT.md
- CHANGELOG.md
- EVIDENCE_LOG.md
- app docs/COMPLIANCE_SOLO_PROJECT_INTEGRATION.md

