# Working on Inkwell

## Environment
- Node 24 via nvm: `. ~/.nvm/nvm.sh && nvm use 24` (system default is Node 20, which `better-sqlite3@13` does not support).
- npm workspaces: `packages/shared` (zod schemas, ids), `apps/server` (Fastify, TS, ESM), `apps/web` (Vite 8 + React 19 + Tailwind 4).
- npm 11 blocks install scripts; `better-sqlite3` and `esbuild` are approved (`npm install-scripts ls`).

## Commands
- Typecheck everything: `npx tsc -b` (server + shared) and `cd apps/web && npx tsc -p tsconfig.json --noEmit`.
- Tests: `npx vitest run` (real temp dirs, real git, real SQLite; OpenAI never called — `HashEmbedder` for vectors).
- Build UI: `cd apps/web && npx vite build` → served from `apps/web/dist` by the server.
- Run server: `INKWELL_NO_BROWSER=1 npx tsx apps/server/src/main.ts` (port 4747, localhost only). Use a persistent shell; background `&` in one-shot shells gets killed.
- Sandbox everything with `INKWELL_HOME=/tmp/x` (overrides all XDG dirs) when testing; note `loadOpenAIKey()` then reads `/tmp/x/config/secrets.env`.
- API calls need header `X-Inkwell-Client: 1` (origin guard).

## Invariants (do not break)
- Project dir is authoritative; SQLite under `~/.cache` is derived and must always rebuild from files (`IndexService.rebuild`, tested).
- Every write goes through `ProjectContext.saveText` (atomic write, sha256 base-revision check, git commit with `Inkwell-Actor` trailers).
- AI touches files only via `ToolRegistry` tools; edits become proposals unless `writeMode.direct` allows the section (user config currently allows everything incl. chapters; `chatgpt-mcp` clients are always restricted to notes/scratchpad/decisions).
- Only one `ProjectContext`/`IndexService` open at a time; MCP resolves the active project per call.
- Zod 4: nested object defaults use `.prefault({})`; OpenAI structured outputs need `.nullable()` not `.optional()`.
- vec0 metadata columns: integers must be `BigInt`, no NULLs (use `''`).

## Where to add things
- New AI/MCP capability → one entry in `apps/server/src/ai/tools/{read,write}.ts` (both adapters pick it up).
- New document type → `packages/shared/src/documents.ts` + `apps/server/src/model/classify.ts` (`classifyPath`, `deriveTier`).
- New route → `apps/server/src/http/routes/*.ts`, register in `http/app.ts`; client in `apps/web/src/lib/api.ts`.
- New external CLI → adapter in `apps/server/src/tools/adapters.ts`.

## Real data
- User's source material: `/home/deanno/Desktop/Neptune` (read-only, never modify). Imported project: `~/Documents/Novels/Uranus System`.

## Builds and stale tabs
- Vite injects `__BUILD_ID__` and a `<meta name="inkwell-build">`; the server reports it from `dist/index.html` in `/api/health`. `main.tsx` reloads once on mismatch; `lazyRetry`/`vite:preloadError` reload once when a chunk from an old build is missing. Settings footer shows the build id.
- Settings form: initialise once, autosave 700 ms after edits (`dirty` flag). Never re-copy server config into the form on refetch — that was the "setting doesn't stick" bug.
- Model catalog: `apps/server/src/ai/models.ts` (`buildCatalog` from live ids, `clampEffort` for request building). Routes `/api/models`, `/api/models/refresh`. UI `features/settings/ModelSelect.tsx` (also used per-message in chat).
- Fork copies messages with fresh ids (`meta.copiedFrom`); the indexer skips message ids already indexed under another conversation (pre-fix forks).

## UI smoke check
- `node scripts/ui-probe.mjs [url]` loads the page in headless Chromium (playwright), prints console errors and body text, writes `/tmp/inkwell-shot.png`. `scripts/probe-settings.mjs` and `scripts/probe-settings-save.mjs` exercise the Settings page and the autosave round-trip. Run a probe after every UI rebuild — a blank page in the browser is otherwise invisible from the terminal.
- @fastify/static runs with `wildcard: true` so rebuilt hashed bundles are served without restarting the server; `/` and SPA routes fall back to index.html (`no-store`).

## Working alongside other assistants
Several assistants (Devin, ChatGPT/Codex, others) may work on this repo at different times. The repo is the shared memory:
- Read this file and `docs/` before changing anything. `docs/07-implementation-plan-and-testing.md` §5 lists what is deliberately deferred.
- Commit every completed change with a message that says *why*. Small commits. Never rewrite history or force-push.
- Before committing: `npx tsc -b`, `cd apps/web && npx tsc -p tsconfig.json --noEmit`, `npx vitest run`, and after any UI change `npx vite build` (in apps/web) + `node scripts/ui-probe.mjs`.
- Do not "clean up" the invariants above or the tests that enforce them; if one seems wrong, leave a note in the commit message instead of removing it.
- The user's novel in `~/Documents/Novels/` and the source material in `~/Desktop/Neptune` are data, not fixtures. Never modify them from code changes or tests; tests create their own temp projects.
- If a change is left half-done, say so at the top of this file under "Open work" so the next assistant does not build on a broken base.
