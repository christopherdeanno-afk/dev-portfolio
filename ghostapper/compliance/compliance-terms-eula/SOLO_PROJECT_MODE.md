# SOLO PROJECT MODE - Terms EULA

FINISH_ME_STATUS: INCOMPLETE
FINISH_ME_ALERT: THIS MODULE MUST BE FINISHED AS A STANDALONE PROJECT BEFORE APP-WIDE RELEASE.

## Project boundary

- project root: /home/deanno/Desktop/GhostApper/compliance/compliance-terms-eula/app_scaffold
- endpoint base: /api/compliance/terms-eula
- primary table: terms_acceptances

## Definition of done (solo)

- backend routes implemented and tested
- persistence implemented (not in-memory)
- web/ops flows validated
- policy/legal linkage validated
- evidence captured in EVIDENCE_LOG.md
- release gate set to GREEN in RELEASE_GATE.md

## Integration handoff to app stubs

When solo project reaches done:

1. update INTEGRATION_STUB_SPEC.md
2. update app stub: /home/deanno/Desktop/GhostApper/Android_tripple_apps/android-three-app-suite/backend/google-play-compliance-stubs/terms-eula.stub.json
3. update app doc: docs/COMPLIANCE_SOLO_PROJECT_INTEGRATION.md
4. update root compliance STATUS_DASHBOARD.md

