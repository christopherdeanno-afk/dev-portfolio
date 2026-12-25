# ROADMAP – Silent Communicator Text Board

Status: **ACTIVE**, current scaffold roughly **0.2.0**.

## Phase 0 – Initial Scaffold (0.1.0)

- App module with working input → display flow in Compose.
- Orientation lock and brightness override logic wired into Activity (NOT_VERIFIED).
- Core docs, config example, tests, and scripts scaffolded.

## Phase 1 – Auto-Sizing & History (0.2.0 – CURRENT)

- Implemented best-effort auto text measurement and sizing for the display screen.
- Switched display to use auto-sized text instead of fixed-size text.
- Added local phrase history (SharedPreferences-backed) and a recent-messages list with tap-to-select.

Remaining in this phase:

- Verify behavior (auto-sizing, orientation, brightness) on multiple physical devices.
- Add tests around sizing behavior where feasible.

## Phase 1 – Robust Display Behavior

- Verify orientation, brightness, and keep-screen-on on multiple physical devices.
- Implement a custom text measurement algorithm to maximize legibility across device sizes.
- Avoid crashes or unreadable text when users input very long phrases.

## Phase 2 – Premium Features

- Add local phrase history (list of saved phrases for quick recall).
- Add customizable color themes (foreground and background) for premium users.
- Wire Google Play Billing for a one-time $1.99 unlock.

## Phase 3 – UX and Accessibility

- Improve onboarding and on-screen guidance.
- Ensure text is accessible, including large fonts and high contrast.
- Add optional vibration or subtle cues for state changes (if appropriate).

## Phase 4 – Compliance and Store Readiness

- Finalize privacy notes and Play Store listing details.
- Confirm no sensitive permissions are required.
- Prepare marketing screenshots (not part of source repo).
