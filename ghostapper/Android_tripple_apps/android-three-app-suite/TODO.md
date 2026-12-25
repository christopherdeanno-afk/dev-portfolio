# Suite TODO

This TODO covers **cross-cutting work** for the entire three-app suite. Each app keeps its own `TODO.md` for internal tasks.

Status labels used here:
- **ACTIVE**, **WORKING**, **STUB_ONLY**, **NOT_CONFIGURED**, **NOT_IMPLEMENTED**, **NEEDS_ENV**, **NEEDS_CONTRACTOR_REVIEW**, **NOT_VERIFIED**, **BLOCKED**.

---

## High-Priority (Suite-Wide)

- [ ] **Validate Gradle build**
  - Status: **NOT_VERIFIED**.
  - Action: Open in Android Studio, let it sync, and run a debug build for each app.
  - Owner: Contractor / future AI.

- [ ] **Decide canonical package/application IDs**
  - Status: **STUB_ONLY** (`com.example.*` placeholders).
  - Action: Choose real namespaces and update all three modules + config docs.
  - Owner: Product/owner + contractor.

- [ ] **Configure monetization values**
  - Status: **NOT_CONFIGURED**, **NEEDS_ENV**.
  - Action: Populate example configs with realistic but fake IDs; production IDs must live outside source zip.

- [ ] **Compliance pass for Google Play**
  - Status: **NOT_IMPLEMENTED**.
  - Action: Fill in privacy policy URLs, data safety forms, and finalize in-app disclosures.

---

## Per-App Integration Milestones

See each app’s `TODO.md` for detailed tasks.

- [ ] **Silent Communicator Text Board – MVP completion**
  - Harden text-measurement algorithm.
  - Verify brightness/orientation behavior on multiple devices.
  - Implement premium history + color customization.

- [ ] **Local-First Habit Tracker – MVP completion**
  - Implement full CRUD and streak logic.
  - Add export/import for local data.
  - Design a clean, non-bloated habit dashboard.

- [ ] **Free Time Calendar Widget – MVP completion**
  - Implement event ingestion via `CalendarContract`.
  - Implement interval-merging and free-block calculations.
  - Wire logic into both the in-app screen and home-screen widget.

---

## Documentation & Tooling

- [ ] **Complete and refine per-app docs**
  - Ensure each app’s `docs/` explains architecture, config, and monetization.

- [ ] **Automate `FILE_TREE.txt` regeneration**
  - Implement and validate `scripts/generate_file_tree.sh`.

- [ ] **Improve test coverage**
  - Add meaningful unit tests for:
    - Silent board text measurement.
    - Habit tracker Room DAO and view models.
    - Free time interval-merging logic.

---

## Nice-to-Haves (Later Phases)

- [ ] Add optional analytics backend with clear opt-in and privacy docs.
- [ ] Add experimentation framework (feature flags) using config files or backend.
- [ ] Create a small `shared/` Kotlin module if and when real code sharing becomes beneficial.
