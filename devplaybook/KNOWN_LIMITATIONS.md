# Known Limitations

These are confirmed DevPlaybook Standard v1.0.0 boundaries.

## Fixed GUI Route Selection

V1 contains GUI route files and a profile field for the active GUI route. Fixed GUI routes cannot directly select an assigned GUI business component without a narrow framework adapter or edit.

## Inherited Scaffold Test Assumptions

Some inherited framework tests assume an unconfigured scaffold and early free bays. Application conversions that intentionally configure the scaffold may need test updates that reflect the configured application state.

## Keyword-Only API Contracts

Project contract metadata validates required structure and relationships, but it cannot fully describe required keyword-only APIs.

## Database Provider Activation

Every application profile must activate a scaffold database provider, even when the application owns its own persistence. The pristine scaffold activates the Bay B JSON provider.

## Non-Python Component Bundles

V1 is a Python scaffold. Non-Python component bundles are not first-class bay assignments.

## Desktop Workflow Boundary

Standard v1.0.0 includes the command-line framework and Tk atomic code editor. It does not provide the future unified polished Pro desktop workflow, and no Pro release date is promised.

## Scope Claims

Standard v1.0.0 is not described as bug-free and is not claimed to convert every application automatically. It provides a strict scaffold and architecture toolkit for Python development.
