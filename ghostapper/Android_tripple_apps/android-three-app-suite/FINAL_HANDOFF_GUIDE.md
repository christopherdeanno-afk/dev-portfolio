# FINAL_HANDOFF_GUIDE – Android Three-App Suite

This guide explains how to hand this project to another AI, IDE agent, or human contractor using **source-only zip** workflows.

---

## 🚨 Google Play Compliance Placeholder Handoff — Read Before Release Work

This project has **wired placeholders** for Play submission requirements. They are intentionally present so the owner can later build each requirement as a separate real project/module and drop it into the reserved seams.

Required reading:

```text
docs/GOOGLE_PLAY_COMPLIANCE_PLACEHOLDERS.md
docs/COMPLIANCE_MODULE_INTEGRATION_PLAN.md
backend/google-play-compliance-stubs/README.md
```

Current status:

```text
PLACEHOLDER_ONLY
WIRED_BUT_NOT_IMPLEMENTED
NOT SAFE FOR PLAY SUBMISSION
```

Future module names expected by the docs:

```text
compliance-account-deletion/
compliance-privacy-policy/
compliance-terms-eula/
compliance-support-page/
compliance-ugc-reporting/
compliance-user-blocking/
compliance-play-billing-rtdn/
compliance-reviewer-seed-data/
```

Before handing this to anyone for release work, require them to run:

```bash
scripts/verify_google_play_placeholders.sh
```

If it fails, the release is blocked. That is expected until the real modules are implemented.


---

## 1. What This Project Is

- A **multi-module Android project** containing three MVP apps:
  - Free Time Calendar Widget
  - Local-First Habit Tracker
  - Silent Communicator Text Board
- Designed explicitly for:
  - Offline review via zip files.
  - Docs-heavy, contractor-friendly onboarding.
  - Honest labeling of **WORKING** vs **STUB_ONLY** vs **NOT_CONFIGURED** parts.

Refer to `README.md` and `STARTUP_TRUTH_REPORT.md` for the most current status.

---

## 2. What the Recipient Needs Installed

- Android Studio (recommended) OR system Gradle + Android SDK.
- A text editor/IDE for reading Markdown and Kotlin.
- No additional backend or cloud accounts are required for this version.

---

## 3. How to Hand Off as a Source-Only Zip

1. From the folder **containing** `android-three-app-suite/`, run (example):

   ```bash
   zip -r android-three-app-suite-src.zip android-three-app-suite \
     -x "**/build/*" "**/.gradle/*" "**/.idea/*" "**/local.properties" "*.iml" "*.apk" "*.aab"
   ```

2. Verify the zip does **not** contain:
   - `build/` directories
   - `.gradle/` or `.idea/`
   - `local.properties`
   - Real `.env` files or secrets

3. Optionally run `scripts/verify_source_zip_contents.sh` to automate checks.

4. Send the resulting `android-three-app-suite-src.zip` to the recipient.

Alternatively, you can create **per-app** zips by zipping any single app folder (for example `apps/silent-communicator-text-board/`, `apps/free-time-calendar-widget/`, or `apps/local-first-habit-tracker/`) using the same exclusion rules. Each app folder is a self-contained Gradle project with its own docs and scripts.

---

## 4. How a New AI / Contractor Should Start

1. Unzip and open `android-three-app-suite/` in Android Studio **or** open a single app folder (e.g. `apps/silent-communicator-text-board/`) as a standalone Gradle project root.
2. Read, in order:
   - Root `STARTUP_TRUTH_REPORT.md`
   - Root `README.md`
   - Root `ROADMAP.md`
   - Root `TODO.md`
3. Pick **one app** to focus on first (recommended: Silent Communicator Text Board).
4. Go into that app’s folder under `apps/` and read:
   - `README.md`
   - `STARTUP_TRUTH_REPORT.md`
   - `TODO.md`
   - `docs/` for that app

---

## 5. What Is Real vs Stub-Only

The project uses explicit labels:

- **WORKING** – Implemented and expected to function (but may not be device-verified yet).
- **ACTIVE** – A focus area that is under active design or development.
- **STUB_ONLY** – The location, interfaces, and docs exist, but behavior is simplified or fake.
- **NOT_CONFIGURED** – Config values, env vars, or IDs not yet supplied.
- **NEEDS_ENV** – Values that must come from secrets or local configuration.
- **NOT_VERIFIED** – Code has not been compiled/run in the current environment.

Always check per-app truth reports for more detail.

---

## 6. Expectations for Modifying the Project

- **Do not silently delete or simplify** scaffolded modules, packages, or docs.
- If you de-scope a feature, mark it clearly as **NOT_IMPLEMENTED** and explain why.
- Update:
  - `FILE_TREE.txt` (via `scripts/generate_file_tree.sh` or manually)
  - `VERSION_RELEASE_NOTES.md`
  - `STARTUP_TRUTH_REPORT.md`
  - Per-app `TODO.md` and `ROADMAP.md`

---

## 7. Minimal Handoff Checklist

Before you pass this project on, confirm:

- [ ] Root docs (`README.md`, `STARTUP_TRUTH_REPORT.md`, `VERSION_RELEASE_NOTES.md`) reflect reality.
- [ ] Each app’s `README.md` and `STARTUP_TRUTH_REPORT.md` are up to date.
- [ ] All **NEEDS_ENV** placeholders are clearly documented and not filled with real secrets.
- [ ] You can point to at least one **WORKING** screen in each app.
- [ ] Build instructions have been exercised at least once on a real machine (if possible).

---

## 8. Notes for Future AIs

- Stay conservative. Prefer boring, explicit code and documentation over clever abstractions.
- If you introduce shared modules under `shared/`, document their purpose and API clearly.
- Maintain the **source-only zip** discipline:
  - No secrets.
  - No heavy generated assets.
  - No build artifacts.

When in doubt, update the truth reports instead of guessing.
