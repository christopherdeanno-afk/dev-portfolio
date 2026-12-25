# FAQ Stub

Status: STUB_ONLY

## Current MVP behavior

The `/faq` route exists and renders safely through the reserved page component. It is intentionally not linked in primary navigation yet.

## Future intended behavior

Add configurable FAQ content for app usage, billing expectations, support timing, refunds, privacy basics, and troubleshooting.

## Required env vars

None for the current stub.

## Contractor instructions

- Keep the FAQ content configurable, preferably in `src/content/site.yaml` or a separate YAML file.
- Do not answer questions that depend on unfinished app features unless those app features have been verified.
- Update `src/lib/futureFeatureRegistry.ts` if the status changes.

## Tests to add

- Verify `/faq` renders.
- Verify FAQ entries render from the chosen content file.
- Verify disabled or empty FAQ content produces a readable empty state.
