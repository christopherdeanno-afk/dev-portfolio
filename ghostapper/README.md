# GhostApper

Source-only export of the **GhostApper workspace** — a solo "app factory" (GhostApper LLC)
that designs, builds, and ships small Android apps plus their supporting backends,
landing sites, and Google Play compliance modules. Most projects were produced via
AI-contractor handoff packages and built/tested on RunPod pods; the local folder was
the source of truth.

This is a **monorepo of the workspace's real source trees**. Heavy artifacts were
stripped during export (see "What was removed" below).

## What's inside

| Path | What it is | Stack |
|---|---|---|
| `01_Projects/OPS_MANAGER_AGENT/` | Private single-user "ops manager" agent portal; Markdown files as human-readable memory, SQLite metadata, optional OpenAI reasoning, RunPod deploy scripts | Python, FastAPI, SQLite, OpenAI API, Docker |
| `01_Projects/android_calculator_ai_powered/` | "Math Buddy" — local-first AI math tutor web app with RAG, chat memory, sandboxed SymPy math tools (despite the name, it is a web app, not an Android project) | Python, FastAPI, OpenAI Agents SDK, SymPy, Docker |
| `Android_tripple_apps/android-three-app-suite/` | **Main Android project.** Multi-module Gradle suite of three MVP apps: `free-time-calendar-widget`, `local-first-habit-tracker`, `silent-communicator-text-board`, plus `backend/google-play-compliance-stubs` and a `compliance/` module set | Kotlin, Jetpack Compose, Gradle KTS, Room |
| `Android_tripple_apps/Untitled Document 1` | Market-feasibility analysis that the three suite apps were built from | doc |
| `android_chat_app_v_9/extracted/AI_CHAT_BUDDY_V9_work/` | "AI Chat Buddy" — Android chat app scaffold + RunPod-hosted backend that owns the OpenAI key, billing verification, ads config, cost tracking | Kotlin (Android client), Python FastAPI (backend), Docker |
| `compliance/` | "Compliance operating system" — eight standalone Google Play compliance modules (privacy policy, terms/EULA, support page, UGC reporting, user blocking, Play Billing RTDN, reviewer seed data, account deletion), each with an `app_scaffold/` | Mixed: Markdown playbooks + per-module scaffolds (Node/Python/SQL) |
| `Fitness_Coach/` | Self-aware AI health/fitness coach — hybrid RAG (embeddings + BM25 + LLM rerank), citation-gated answers, local GGUF model option | Python, FastAPI, SQLite, llama.cpp (runtime not included) |
| `research_and_app_for_fitness/` | Research corpus (`*.md`/`*.txt` nutrition papers) + `trucker-coach/` — local-first AI coach aligned to that corpus | Next.js, TypeScript, SQLite, OpenAI API |
| `Website_for_GhostApper/app-landing-site/` | Astro static landing site for the chat app (privacy/terms/support/contact pages), nginx Docker deployment | Astro, TypeScript, Docker, nginx |
| `nutrition_data_2000/` | Production nutrition dataset — 871 foods, aliases, portions, 41-nutrient profiles, generator + validator scripts | Python, CSV, SQLite |
| `GhostApper_LLC/` | LLC/business ops docs and templates (Georgia LLC, bookkeeping plan) | docs |
| `00_GHOSTAPPER_PLAYBOOKS/` | Workspace operating docs for AI/human operators (workflow, RunPod ops, ship checklists) | docs |

`Website_*` top-level folders are reserved (empty) placeholders for future backend modules.
`02_…05_*` and `99_Inbox_To_Classify` are empty workspace sections kept for layout fidelity.

## Build / run (per subproject)

- **android-three-app-suite**: `./gradlew assembleDebug` (Android SDK + JDK 17 required; each app under `apps/` is a Gradle module). See its `README.md` — it ships **intentionally loud Play-compliance placeholders** that must be replaced before any real submission.
- **AI Chat Buddy**: Android client via `android/gradlew`; backend via `Dockerfile.backend` / `docker-compose.yml` on a RunPod pod.
- **OPS_MANAGER_AGENT / Math Buddy / Fitness_Coach**: `python3 -m venv .venv && pip install -r requirements.txt`, copy `.env.example` → `.env` and set `OPENAI_API_KEY`, then `./run.sh` (or `uvicorn`). See each `README.md`.
- **trucker-coach**: `npm install && npm run dev` (needs `OPENAI_API_KEY` in `.env.local`).
- **app-landing-site**: `npm install && npm run build` → static `dist/`; or `docker build` for the nginx image.
- **nutrition_data_2000**: `pip install -r requirements.txt`, scripts under `scripts/` regenerate the CSVs + `nutrition.db`.

## Status

Active workspace snapshot dated **2026-05-04**. Nothing here was published before;
app code is pre-release scaffold/seed quality — expect `NOT_IMPLEMENTED` /
`NOT_CONFIGURED` markers, placeholder seams, and heavy per-version docs
(`VERSION_*_RELEASE_NOTES.md`, `STARTUP_TRUTH_REPORT*.md`, `FINAL_*` reports)
which are part of how the projects were built.

## What was removed in this export

Not source: `.git`, `node_modules`, `.venv`, `__pycache__`, `.next`, `dist/`, `build/`,
gradle caches, APKs/AABs, all `*.zip`/`*.tar*` bundles, the 259 MB GGUF model,
compiled `llama.cpp` binaries, generated SQLite indexes, packet-run/backup
duplicates (`_v*_packet_run`, `*_backup_*`, `share_export_*`, `temp_audit_*`,
`android-three-app-suite_test_run_*`, `_tmp_*`), evidence/status scaffolding
(`*FILE_TREE*`, `*BREADCRUMB*`, `*STATUS_DASHBOARD*`, `*PASS_*`, `*_RECEIPT*`),
and all secrets (`Sensitives/`, `human_secrets_dropbox/`, real `.env`/`*.env` files,
`local_auth.env`, secret-scan logs). IceDrive installers were dropped entirely.
`.env.example` templates were kept.
