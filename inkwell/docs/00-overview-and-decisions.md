# Inkwell — Architecture Overview and Decision Log

Inkwell is a Linux-first, single-user, local web application for developing
full-length novels (and series) with a deeply integrated OpenAI collaborator.
The project directory on disk is the novel. Everything else is derived.

This document set is the pre-implementation architecture required by the build
prompt (section 33). Files:

| Doc | Covers |
|---|---|
| `00-overview-and-decisions.md` | System shape, components, data flow, technology choices, decision log |
| `01-project-layout-and-schemas.md` | Canonical project directory, front-matter schemas, conversation format, manuscript/version model, stable IDs |
| `02-writes-revisions-concurrency-watching.md` | Atomic writes, git-backed revision history, optimistic concurrency, conflict workflow, backups, file watching and reconciliation |
| `03-indexing-retrieval-authority.md` | Derived SQLite schema, chunking, hybrid retrieval, investigation loop, source-authority model, provenance, staleness |
| `04-ai-orchestration-and-tools.md` | Responses API usage, model tiering, context assembly, tool architecture, edit proposals, conversation persistence |
| `05-import-external-tools-publishing.md` | Import pipeline, capability discovery, tool adapters, export/publishing |
| `06-security-config-failure-migration.md` | Security boundaries, XDG layout, failure/recovery, migrations |
| `07-implementation-plan-and-testing.md` | Phased build order, testing strategy, acceptance mapping |

---

## 1. System shape

```
 ┌──────────────────────────── Browser (localhost) ─────────────────────────────┐
 │  React 19 + Vite 8 + Tailwind 4 (design tokens)                              │
 │  CodeMirror 6 Markdown editor · Dashboard · Nav · Chat · Search · Views       │
 │  talks JSON over HTTP + Server-Sent Events (streaming, live updates)          │
 └───────────────────────────────────────▲──────────────────────────────────────┘
                                         │ 127.0.0.1 only, origin-checked
 ┌───────────────────────────────────────┴──────────────────────────────────────┐
 │  Node 24 · Fastify 5 · TypeScript (ESM)                        apps/server   │
 │                                                                              │
 │  ProjectRegistry ── opens exactly ONE ProjectContext at a time               │
 │                                                                              │
 │  ProjectContext (per open project — the isolation boundary)                  │
 │   ├─ ProjectFS        read/write/move/trash, path jail, atomic writes        │
 │   ├─ History          git repo: auto-commits, revisions, diffs, restore      │
 │   ├─ Watcher+Reconciler  chokidar + periodic hash scan → change events       │
 │   ├─ Model layer      parse/serialize Markdown+YAML documents, ordering      │
 │   ├─ Index            SQLite (FTS5 + sqlite-vec): docs, chunks, entities…    │
 │   ├─ JobQueue         persistent background jobs (embed, extract, summarize) │
 │   ├─ Retrieval        hybrid search, expansion, rerank, authority, provenance│
 │   ├─ AI               OpenAI Responses client, context assembly, tool loop   │
 │   ├─ Proposals        AI edit proposals, diff, accept/merge/reject           │
 │   ├─ Conversations    transcript files ⇄ messages, forks, search            │
 │   ├─ Import           discovery → parse → classify → map → normalize        │
 │   └─ Publishing       compile → adapters (pandoc, calibre, soffice…)         │
 │                                                                              │
 │  ToolRegistry (external CLI capability discovery, process-global)            │
 └──────────────────────────────────────────────────────────────────────────────┘
        │ authoritative                       │ derived, rebuildable
        ▼                                     ▼
 ~/Documents/Novels/<Project>/          ~/.cache/inkwell/projects/<id>/index.sqlite
   Markdown + YAML + media + .git         ~/.local/share/inkwell/{registry,backups}
                                          ~/.config/inkwell/{config.yaml,secrets.env}
```

### Core invariants (never traded away, including in early phases)

1. **Filesystem is the project.** Every author-relevant artifact — chapters,
   bible entries, notes, decisions, conversations, presets, project metadata —
   is a normal UTF-8 Markdown/YAML/media file in the project directory.
2. **Derived state is disposable.** The SQLite index, embeddings, summaries,
   entity tables, caches and job state live under `~/.cache` and are rebuilt by
   scanning the project directory. Deleting them loses nothing creative.
3. **Revision-safe writes.** Every write is atomic (temp + fsync + rename),
   guarded by an optimistic base-revision check, and recorded in the project's
   git history with actor provenance (human / AI / external).
4. **One project open, one knowledge boundary.** Retrieval, indexing, caches,
   tools and jobs are owned by a `ProjectContext`. There is no process-global
   index. Cross-project retrieval is architecturally impossible without an
   explicit future multi-project context.
5. **AI acts through typed tools.** No filesystem or shell access; every tool
   call is zod-validated, path-jailed, revision-checked and provenance-tagged.
6. **Source authority is explicit.** Every indexed chunk carries a tier
   (current manuscript > canon bible > accepted decisions > … > rejected > AI
   suggestion) and provenance (path, content hash, book, version, conversation,
   message). Ranking and prompts use it; nothing is flattened.
7. **API key is backend-only.** Loaded from `~/.config/inkwell/secrets.env`
   (0600) or `OPENAI_API_KEY`; never serialized to the browser or logs.

---

## 2. Primary data flows

### Save (human)
```
editor change → debounce 1.5s (or Ctrl+S)
→ POST /documents/:id  {content, baseRevision}
→ ProjectFS: current hash == baseRevision?  no → 409 + current content (client 3-way merge UI)
→ atomic write → new revision (sha256 of bytes) → History.commit(actor=human)
→ Reconciler marks doc dirty → Index: rechunk, FTS update, stale embeddings/entities/summaries
→ JobQueue: embed changed chunks, re-extract entities, refresh summaries (low priority)
→ SSE: document.saved {id, revision} → other views refresh
```

### External edit (vim/sed/mv)
```
chokidar event or 30s reconcile scan detects hash/mtime change or add/delete
→ rename detection (same hash or same front-matter id) → History.commit(actor=external)
→ Index invalidation as above → SSE: document.changed → editor: reload if clean, else conflict banner
```

### AI turn
```
user message → append to conversation file (authoritative) → build request:
  instructions = system + ai-instructions.md + project card + editor state + pins
  input = replayed transcript (windowed + rolling summary) + new message
→ Responses API (stream) with tools
→ tool call → validated → ProjectContext service → result (with provenance) → appended as input item → loop
→ final text streamed to UI; assistant message + tool trace summary + sources appended to conversation file
→ Index conversation message (FTS + embedding) in background
```

### AI edit proposal
```
propose_edit(path, baseRevision, edits, rationale)
→ Proposal stored (derived DB) → UI shows @codemirror/merge diff
→ accept: if disk revision == base → apply; else 3-way merge (diff3) → clean → apply; conflict → conflict UI
→ apply == normal save path with actor=ai, conversation/message provenance in commit trailers
```

---

## 3. Technology choices (verified Sept 2026)

| Concern | Choice | Version | Why (and what was rejected) |
|---|---|---|---|
| Runtime | Node.js | 24 LTS (via nvm; `.nvmrc`) | Node 20 is EOL and `better-sqlite3` 13 segfaults on it. Single language across editor/backend. Rust/Python rejected: splits codebase for no gain for one user on one machine. |
| Backend | Fastify | 5.12 | Fast, typed, plugin ecosystem; `@fastify/sse` for streaming, `@fastify/static` for the built UI. Express rejected (weak typing/streaming). |
| Validation | zod | 4.x | Shared schemas between server, client, AI tool definitions (JSON Schema for OpenAI `strict` tools) and front matter. |
| Derived store | SQLite via `better-sqlite3` + `sqlite-vec` | 13.0.x / 0.1.9 (exact pin) | One file per project; FTS5 built in; vec0 gives KNN with metadata filters; no separate vector DB process. sqlite-vec is pre-1.0 → pinned exactly, isolated behind a `VectorStore` interface so it can be swapped. |
| Frontend | React 19 + Vite 8 + TanStack Router/Query + zustand + Tailwind 4 | current | Typed routes model the hierarchical navigation; Query handles server state/SSE invalidation; Tailwind 4's `@theme` maps CSS-variable design tokens to utilities (maroon accent adjustable in one place). |
| Editor | CodeMirror 6 (`lang-markdown`, `search`, `merge`) | 6.x | Lossless Markdown source editing, viewport rendering for huge documents, custom live-styling ViewPlugin (Obsidian-like), native diff view for proposals/version compare, native browser spellcheck. ProseMirror rejected per user choice (round-trip risk). |
| History | git via `simple-git` (system git 2.34) | 4.x | Durable, inspectable with standard tools, travels with the project, cheap per-commit. isomorphic-git rejected (slower, incomplete); custom snapshot store rejected per user choice. |
| Watching | chokidar 5 + periodic hash reconciliation | 5.x | Sufficient for thousands of files; reconciliation scan covers missed events and offline changes. `@parcel/watcher` kept as a documented upgrade path. |
| Markdown | `@11ty/gray-matter` + `yaml` + `mdast-util-*` | 3.0 / 2.x / current | Maintained front-matter fork; YAML 1.2 parser for manifests; mdast for structural chunking (headings, scene breaks, dialogue). |
| OpenAI | `openai` SDK, Responses API | 7.23 | Responses is the primary API (Chat Completions de-featured for tool calling). Streaming, `strict` function tools, structured outputs (`responses.parse` + zod). `@openai/agents` rejected: 0.x with breaking minor releases; our loop is a single agent with local state and needs no handoffs. |
| Models | `gpt-6-astra` (investigate/write), `gpt-6-luna` (classify/summarize/rerank), `text-embedding-3-large` @ 1536 dims | verified in account | All configurable in `config.yaml`. Astra's ~1M context lets the agent read whole chapters rather than chunks. Luna at $0.10/M makes per-save summaries and reranking cheap. |
| Tokens | `gpt-tokenizer` (o200k) | 4.x | Budget estimation only; counts for GPT-6-class treated as approximate. |
| Publishing | pandoc 3.8, xelatex (TeX Live), calibre `ebook-convert`, LibreOffice headless, epubcheck (optional) | on this machine | All already installed except epubcheck. Explicit adapters with `execFile` arg arrays. |
| Tests | vitest | current | Unit + integration (temp project dirs, real git, real SQLite). |
| Package mgmt | npm workspaces | 11 | Already present; monorepo `apps/server`, `apps/web`, `packages/shared`. |

---

## 4. Decision log (ADRs)

**ADR-01 Project = world, many books.** A project holds one shared bible /
timeline / notes / conversations and N books, each with named manuscript
versions. Motivated by the user's real project (a world with a novel plus a
prequel novella). Tradeoff: one more level in the manuscript path and a
"current book" concept; worth it for series.

**ADR-02 One Markdown file per chapter; `***` scene breaks.** Greppable,
editable externally, minimal ordering metadata. Scene-level operations are
computed from the mdast (thematic breaks), not from the filesystem.

**ADR-03 Chapter order lives in `manuscript.yaml`, keyed by stable chapter IDs,
with filename-sort fallback.** Renaming a file or retitling does not reorder or
break references. The reconciler repairs the list (adds unknown files at the
end, drops missing ones) and commits the repair as `external`.

**ADR-04 Revision identifier = SHA-256 of file bytes, independent of git.**
External edits happen without commits; the concurrency check must see them.
Git is the *history*; the hash is the *optimistic lock*.

**ADR-05 Git repo inside the project (`.git`).** Chosen by the user. If a
project already has a user-managed `.git`, Inkwell asks and can instead use a
detached history repo at `~/.local/share/inkwell/projects/<id>/history.git`
(config `history.location`). Auto-commits are debounced per document and forced
around AI writes so every AI change has a clean before/after.

**ADR-06 Conversations are Markdown transcripts with per-message HTML-comment
metadata.** Human-readable, greppable, and faithfully machine-parsable
(message ids, timestamps, model, response ids, sources, tool trace). Branching =
a new transcript file with `forked_from`. Summaries are derived.

**ADR-07 Local transcript is the conversation state; `store: false`.**
We replay history from our files rather than relying on OpenAI retention or
`previous_response_id` across sessions. Within a single turn's tool loop we
also replay output items manually (ZDR-compatible). Tradeoff: slightly larger
requests; benefit: the project is the only source of truth.

**ADR-08 Retrieval is a tool the agent calls, not a pre-prompt paste.** The
hybrid search service (FTS5 + vector + entity + authority + expansion + rerank)
is exposed to the model as `search`, alongside `read_document`,
`get_entity`, etc. The agent iterates until satisfied within a step/time
budget. A cheap pre-retrieval pass seeds the first request with likely-relevant
sources so simple questions need zero tool calls.

**ADR-09 Authority is a numeric tier stored per chunk, derived from location
+ status, never from prompt text alone.** Ranking multiplies fused scores by a
tier weight when the query intent is "current state"; historical intents drop
the penalty. The model additionally sees the tier label on every retrieved
source.

**ADR-10 Embeddings at 1536 dimensions of `text-embedding-3-large`.** Half the
storage/compute of 3072 with negligible recall loss for this use; a swap is a
config change + background re-embed (model+dims recorded per vector).

**ADR-11 Proposals are derived, not files.** AI edit proposals are ephemeral
suggestions (tier "AI suggestion"). Accepted ones become file changes with
provenance in the git trailer and the conversation transcript; rejected ones
remain in the transcript (searchable as history). No hidden AI copy of the
novel.

**ADR-12 Exports and backups are outside the authoritative tree's semantics.**
`exports/` inside the project is convenient for the user but git-ignored and
un-indexed. Backups are `git bundle` files plus a working-tree snapshot under
`~/.local/share/inkwell/backups/<id>/` on a configurable schedule.

**ADR-13 Native browser spellcheck.** JS Hunspell ports are abandoned. CM6
`contentAttributes {spellcheck:"true"}` delegates to the browser; a custom
dictionary layer can be added later behind the same editor extension slot.

**ADR-14 Import writes a new project; never mutates the source.** Every import
produces `imports/<timestamp>-manifest.yaml` (source path, hash, format,
classification, destination, transforms, exclusions, warnings). Re-running an
import against the same manifest is idempotent by source hash.
