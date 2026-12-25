# 07 — Implementation Plan, Testing and Acceptance Mapping

## 1. Repository layout

```
Writing_App_Workspace/
├── docs/                         this architecture set (kept current)
├── package.json                  npm workspaces, root scripts (dev, build, test, lint)
├── .nvmrc                        24
├── packages/shared/              zod schemas (front matter, manifests, API, tools), types, ids, constants
├── apps/server/                  Fastify app
│   └── src/
│       ├── project/              registry, ProjectContext, ProjectFS, model layer (parse/serialize), ordering
│       ├── history/              git service
│       ├── watch/                chokidar + reconciler
│       ├── index/                sqlite schema, chunking, fts, vectors, entities, jobs
│       ├── retrieval/            search service, rerank, expansion, authority
│       ├── ai/                   openai client, context assembly, tool registry, agent loop, proposals
│       ├── conversations/
│       ├── import/
│       ├── tools/                external adapters + discovery
│       ├── publishing/
│       ├── http/                 routes, sse, auth (origin check), static
│       └── config/               xdg paths, config loading, secrets
├── apps/web/                     React app
│   └── src/
│       ├── theme/                tokens.css (@theme), dark palette, maroon accent
│       ├── app/                  router, layout, breadcrumbs, command palette, project menu
│       ├── features/             dashboard, tree, editor, chat, search, bible, characters, timeline,
│       │                         decisions, versions, conversations, import, publishing, settings, history
│       └── lib/                  api client, sse, stores
└── fixtures/                     synthetic messy import fixture; small sample project for tests
```

## 2. Phases

Each phase ends with its tests green and the app runnable. Core invariants are
present from Phase 1; features are staged, not faked.

**Phase 1 — Foundation (no UI)**
`packages/shared` schemas; XDG config/secrets loading; registry; project
create/open/scan; model layer (front matter parse/serialize round-trip,
manuscript ordering repair, id assignment); `ProjectFS` jail + atomic writes +
trash; git History service; watcher + reconciler (rename detection, offline
changes); conversation transcript parser/serializer. Tests: doc 7 §3 groups
A–C.

**Phase 2 — Server + Workspace shell + Editor**
Fastify routes (projects, tree, documents with base-revision saves, history,
trash, conversations CRUD, SSE events); origin check; static serving. Web:
theme tokens, dark UI, Projects menu + Project Manager (new/open/recent/close,
missing-project relocate), dashboard tiles, hierarchical navigation with
breadcrumbs/recents, tree with rename/move/create/delete (drag-drop), CM6
editor with live Markdown styling, autosave/explicit save, undo/redo,
find/replace, word counts and stats, distraction-free mode, tabs, IndexedDB
drafts, conflict banner + 3-way merge view, revision history browser and
restore. Manuscript versions: duplicate / set current / compare.

**Phase 3 — Indexing + Human search**
SQLite schema, chunking, FTS5 + trigram, embeddings with cache, entities +
aliases + mentions, authority tiers, job queue with priorities/persistence,
rebuild-from-files, status bar indexing state. Search UI with facets (type,
book, version, entity, current/historical, conversation, date). Tests: groups
D–E.

**Phase 4 — AI**
OpenAI client with model verification; context assembly; tool registry (read
tools first, then write tools); agent loop with budgets and progress events;
conversation UI (streaming, list, rename, archive, fork, search, pins/attach,
inspector); pre-retrieval seed; characterization evidence; proposals with diff
+ accept/merge/reject; direct write mode; editor quick actions; Luna jobs
(titles, summaries, alias/fact extraction). Tests: groups F–G.

**Phase 5 — Specialized views**
Characters (record, evidence passages, mentions by chapter, candidates →
create), Bible sections with status/canon controls, Timeline (sorted events,
range filter, create from selection), Decisions (accepted/rejected/open),
Chapters view (order, status, synopsis, drag reorder), Conversations browser.
**Inbox**: quick-capture (paste, drop files, import notes/transcripts), list
with triage state, *Triage with AI* → per-item proposals (file to /
contradiction / duplicate / dismiss) with approve/edit/dismiss; filing moves
content and records `filedTo`.

**Phase 6 — Import**
Discovery/parsing/classification/mapping/review/normalize/write/manifest;
"Import Files Into Current Project"; run against `~/Desktop/Neptune`
(read-only) and iterate until the mapping in doc 05 §3 is produced with
minimal manual review.

**Phase 7 — External tools + Publishing**
Adapter framework + discovery + System Tools UI; compile step; DOCX/ODT/PDF/
EPUB/HTML/MD/TXT pipelines with shipped reference doc, LaTeX template and EPUB
CSS; presets; export jobs; epubcheck validation report; MOBI/AZW3 via calibre.

**Phase 8 — Polish and hardening**
Command palette, split editor, keyboard shortcut map, session statistics,
backups scheduler + restore UI, trash UI, performance passes on a synthetic
1.5M-word project (index time, search latency, editor responsiveness),
accessibility check of focus/contrast, docs refresh.

## 3. Testing strategy (vitest)

All integration tests run against real temp directories, real git, real SQLite.
OpenAI is mocked at the client boundary with recorded fixtures; one opt-in
live smoke test uses the real key when `INKWELL_LIVE_TESTS=1`.

| Group | Covers (prompt §39) |
|---|---|
| A. Files & writes | atomic write crash simulation (tmp left behind), base-revision conflict → 409, path jail (traversal, symlink escape, reserved names), trash/restore, rename/move detection by hash and by id |
| B. Model | front matter round-trip preserving unknown fields, ordering repair, id assignment idempotence, version duplicate isolation (new ids, `derivedFrom`), transcript parse/serialize fidelity incl. tool blocks and forks |
| C. History | commits with trailers, follow renames, restore creates new revision, foreign `.git` handling, commit failure does not block save |
| D. Index | deterministic rebuild after DB deletion (equal tables modulo ids), incremental reindex touches only changed doc, stale chunk exclusion mid-reindex, embedding cache hits, entity alias resolution |
| E. Retrieval | authority ranking (current > historical; rejected demoted; historical intent lifts penalty), provenance on every hit, neighbor expansion, phrase and fuzzy matching, cross-project isolation (two projects open sequentially share nothing) |
| F. AI tools | zod rejection of bad args, path jail through tools, write tools require base revision, propose→accept→commit provenance, stale proposal → merge/conflict, direct mode limited to authorized sections |
| G. Conversations | persistence across restart, append concurrency, search old conversation from new one via seed/tool, archive/delete recoverability |
| H. External tools | adapter argv construction (no shell metachar interpretation), timeout kill, missing tool degradation, epub/docx smoke export with pandoc present |
| I. Scale | synthetic 1.5M-word project: full index time budget, incremental reindex < 1 s for one chapter, search p95 latency, memory ceiling, reconcile scan time |

## 4. Acceptance criteria mapping (prompt §42)

| # | Criterion | Where satisfied |
|---|---|---|
| 1–3 | Directory tree; usable outside app; indexes deletable | doc 01, 02, 03 §1, tests A/D |
| 4 | Serious long-form editor | Phase 2 |
| 5–7 | Persistent, searchable conversations; new chat retrieves old | doc 01 §5, 04 §6, seed + `search` tool, tests G |
| 8 | AI investigates entire project | doc 03 §7, 04 §4 |
| 9–10 | Current > historical; rejected searchable but not canon | doc 03 §2/§6, tests E |
| 11–12 | Safe AI edits; stale AI writes blocked | doc 02 §4, 04 §5, tests F |
| 13–14 | External edits reconciled; automatic indexing | doc 02 §7–8, 03 §8 |
| 15 | More than top-K | doc 03 §6–7 |
| 16 | Provenance | doc 03 §9 |
| 17 | Key never in browser | doc 06 §1 |
| 18 | Safe tool adapters | doc 05 §1 |
| 19 | Large projects responsive/recoverable | doc 03 §8, tests I |
| 20 | Feels like a novel IDE | Phases 2, 5, 8 |


## 5. Status (end of initial build)

All eight phases implemented. Test suite: 67 tests across fs/model/history/
reconciler/transcript/context/index/tools/MCP. Scale check on a synthetic
1.52M-word, 812-document project: first full index 11 s, incremental sync after
one edit 0.5 s, searches 5–85 ms, 810-file reconcile scan 44–250 ms, peak RSS
~440 MB, index 105 MB. The user's real project (Neptune → "Uranus System") was
imported and the AI answered multi-chapter continuity questions with cited
sources.

Deferred / not yet built (tracked for follow-up): split editor (two documents
side by side), managed tunnel for MCP (also: a more durable/forgiving MCP
connection for ChatGPT — connectors flake, cached tool lists force plugin
recreation, and failures surface only as a vague "connection failed";
consider keepalive/retry, clearer diagnostics, and a status check users can
trust), Hunspell custom dictionaries, richer timeline (spans/lanes),
publishing cover generation, per-conversation model cost totals,
project-format migrations beyond v1.
