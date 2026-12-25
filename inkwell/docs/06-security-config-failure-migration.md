# 06 — Security, Configuration, Failure Handling and Migration

## 1. Security boundaries

| Boundary | Control |
|---|---|
| Network | Fastify binds `127.0.0.1` only (configurable port, default 4747). Every request must carry `Origin`/`Sec-Fetch-Site` matching the served UI or a custom `X-Inkwell-Client` header; unknown origins → 403 (defeats drive-by requests from other sites). No CORS wildcard. |
| Secrets | `OPENAI_API_KEY` from env or `~/.config/inkwell/secrets.env` (must be mode 0600 or a warning is logged). Never included in any API response, SSE event, log line or error. The web bundle has no OpenAI code. |
| Filesystem | All access through `ProjectFS` jail (doc 02 §1). Project registry paths are validated the same way at open time. UI-initiated *Open Project* uses a server-side directory picker API that only lists directories and refuses to descend into `/proc`, `/sys`, `/dev`. |
| AI | Tools only (doc 04 §4). No shell, no raw paths outside the project, no network tools. Tool arguments zod-validated; write tools require base revisions and are subject to write-mode authorization. Prompt-injected instructions inside project files are treated as data: the system prompt says so, and write tools always yield proposals in manuscript/bible. |
| External tools | `execFile` with argv arrays, allow-listed operations per adapter, temp working dirs, timeouts, output caps. Tool paths resolved once at discovery; user-provided extra paths must be absolute and exist. |
| Rendering | Markdown previews rendered with a sanitizing pipeline (rehype-sanitize); raw HTML in documents is escaped; `<details>` blocks in transcripts are allow-listed. Filenames are displayed escaped. Imported HTML is converted to Markdown by pandoc, never rendered raw. |
| Archives | Import extracts archives with path-traversal checks (entries normalized, `..` and absolute entries rejected), size caps and depth limits. |
| Logs | Structured (pino) to `~/.local/state/inkwell/logs/`, redaction of `authorization`, `apiKey`, and message bodies at info level (bodies only at debug, off by default). |

## 2. Configuration and XDG layout

```
~/.config/inkwell/
  config.yaml            user configuration (below)
  secrets.env            OPENAI_API_KEY=…  (0600)
~/.local/share/inkwell/
  registry.yaml          known projects: [{ id, path, title, lastOpened, wordCount, status }]
  backups/<projectId>/   git bundles + snapshots
  projects/<id>/history.git   (only when history.location: xdg)
~/.cache/inkwell/
  projects/<projectId>/index.sqlite (+ -wal, -shm)
  tools.json             discovered external tools (cache)
~/.local/state/inkwell/
  logs/inkwell.log (rotated)
  server.lock            single-instance lock (pid + port)
```

`config.yaml` (defaults shown):
```yaml
server: { port: 4747, openBrowser: true }
projects: { defaultRoot: ~/Documents/Novels }
ai:
  models: { primary: gpt-6-astra, fast: gpt-6-luna, embedding: text-embedding-3-large }
  embeddingDims: 1536
  reasoningEffort: medium
  writeMode: propose             # or { direct: [notes, scratchpad, decisions] }
  context: { verbatimTokens: 250000, seedHits: 12 }
  investigation: { maxSteps: 25, maxSeconds: 120 }
  backgroundJobs: true           # Luna summaries/extraction
  prices: { …per-model $/1M for cost display… }
history: { location: project }   # project | xdg
reconcile: { intervalSeconds: 30 }
backups: { enabled: true, everyHours: 6, keepDaily: 14, keepWeekly: 8 }
trash: { retentionDays: 30 }
editor: { fontFamily: "…", fontSize: 18, lineHeight: 1.7, width: 72ch, spellcheck: true, autosaveMs: 1500 }
theme: { accent: "#8b2635" }     # maroon; all tokens derive from this and the surface palette
tools: { extraPaths: [] }
```

Settings UI edits this file (atomic write) and shows which directories are
essential (project, config, registry, backups) vs disposable (cache, logs).

## 3. Failure handling and degradation

| Failure | Behaviour |
|---|---|
| Save fails (EACCES, ENOSPC) | Editor keeps content + IndexedDB draft; red status; retry; content never discarded |
| Git commit fails | Save already on disk; warning; reconciler retries; *History* view shows "pending" |
| Index DB corrupt / schema mismatch / missing | Detected at open (integrity_check, meta); rebuilt from files automatically with progress; writing available immediately |
| Embedding/OpenAI unavailable | FTS + entity search keep working; chat shows a clear error with retry; drafts and files unaffected |
| Rate limit | Backoff with visible "Waiting…", cancellable |
| Watcher limit (inotify) | Reconcile-only mode + notice |
| External tool missing/fails | Capability disabled or job fails with captured stderr; core unaffected |
| Malformed front matter | Document indexed as `notes` tier with a warning badge; editor opens it; *Fix metadata* helper; never rewritten automatically |
| Missing referenced file (manifest lists chapter id not on disk) | Manifest repaired, warning; trash/history offered |
| Registered project moved | Registry entry shown as *missing* with *Locate…*; ids in `inkwell.yaml` confirm identity when relocated |
| Job crash | Persistent state; resume on restart; max retries then surfaced |
| Concurrent instance | `server.lock` → second instance opens a browser tab to the running one |

Principle: writing and reading the user's files must remain possible whenever
the filesystem itself is available.

## 4. Migration

* **Project format**: `inkwell: N` in `inkwell.yaml`. Migrations are explicit,
  versioned functions run on open with user confirmation, always producing one
  git commit `system: migrate project format N→N+1` so they are reversible.
  Forward-compatible reading is favoured (unknown fields preserved).
* **Derived schema**: `meta.schema_version`. Any mismatch → drop and rebuild
  (cheap by design). Embedding model/dims change → vectors marked stale and
  re-embedded in the background while old ones continue to serve.
* **Config**: `config.yaml` has `version`; unknown keys preserved; defaults
  applied for missing keys.
* **Dependencies with churn risk** (sqlite-vec, @fastify/sse) are wrapped
  behind small interfaces (`VectorStore`, `EventStream`) so upgrades are
  localized.


## Addendum — UI delivery and settings persistence (as built)

* Static UI is served with `@fastify/static` `wildcard: true` (files resolved
  per request, immutable cache for hashed assets), `/` and SPA routes return
  `index.html` with `Cache-Control: no-store`; `/assets/*` misses are 404, never
  HTML. A build id is embedded in `index.html` and reported by `/api/health`;
  the client reloads once on mismatch or on a missing chunk, so tabs left open
  across an update self-heal.
* `index.html` carries a plain-JS bootstrap error display and the React tree is
  wrapped in an error boundary: failures are shown with their message, never a
  blank page.
* Settings autosave (700 ms debounce) via `PUT /api/config`; the server
  re-validates with the config schema, persists `config.yaml`, resets the
  OpenAI client and restarts the MCP listener if its settings changed.
* BigInt values (file mtimes in scan records) are stringified by a global reply
  serializer so no route can fail JSON serialization.
