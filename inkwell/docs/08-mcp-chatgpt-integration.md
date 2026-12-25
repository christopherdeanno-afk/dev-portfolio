# 08 — ChatGPT / MCP Integration

Inkwell can act as a private MCP server so ChatGPT (and any other MCP client)
can work with the **currently open project**. This is an additional interface
into Inkwell — the core application never depends on it.

Research basis (Sept 2026): ChatGPT Apps are built on MCP; a tools-only private
server is added through ChatGPT *Developer mode* as a custom connector/app and
needs no UI widget or directory listing. Streamable HTTP is the required
transport. Public HTTPS reachability is required (tunnel). Plan gating: write
tools and arbitrary tool names are confirmed on Business/Enterprise/Edu;
Plus/Pro custom connectors are reported to be limited to read-only `search` +
`fetch`. Sources: developers.openai.com/apps-sdk, developers.openai.com/plugins,
modelcontextprotocol.io (spec 2026-07-28), `@modelcontextprotocol/sdk` 1.30.

## 1. One tool registry, two adapters

```
                    ┌────────────────────────────────────┐
                    │  ToolRegistry (apps/server/src/ai/tools) │
                    │  { name, description, input: zod,   │
                    │    output: zod, annotations,        │
                    │    handler(ctx, args) }             │
                    └───────┬────────────────────┬───────┘
                            │                    │
              OpenAI function tools        MCP tools (JSON Schema,
              (strict, for Inkwell's       annotations, structuredContent)
               own Responses agent)                │
                            │                    │
                 Inkwell AI chat (doc 04)   /mcp Streamable HTTP endpoint
                                                   │
                                          tunnel → ChatGPT
```

* Every tool is defined **once** (doc 04 §4). Handlers call the same
  `ProjectContext` services the desktop UI uses (`Search`, `ProjectFS`,
  `History`, `Conversations`, `Proposals`, `Inbox`).
* The MCP adapter (`apps/server/src/mcp/`) converts registry entries to MCP
  tool definitions: zod → JSON Schema via the SDK, `annotations` from the
  registry (`readOnlyHint`, `destructiveHint`, `idempotentHint`,
  `openWorldHint: false`), results returned as `structuredContent` plus a text
  rendering.
* Adding a tool = adding one registry entry. Both Inkwell's agent and ChatGPT
  see it. A registry entry may set `mcp: false` to stay internal (e.g. tools
  that only make sense with editor state).

### Compatibility tools for restricted plans

Because ChatGPT reserves the names `search`/`fetch` for its read-only connector
convention, the registry's rich `search` is exposed over MCP as
`search_project`, and the MCP server always adds the Deep-Research-style pair
so read-only-limited plans still work:

* `search(query)` → `{ results: [{ id, title, url, snippet }] }` over the
  hybrid project search (doc 03 §6) with default *current-state* scope.
* `fetch(id)` → `{ id, title, text, url, metadata }` returning a full document,
  chapter, bible entry, conversation or message by Inkwell id/path.

`url` values are `inkwell://<projectId>/<path>` — stable, and openable in the
desktop UI.

## 2. Exposed tools (initial)

| Tool | Kind | Annotations | Notes |
|---|---|---|---|
| `get_project` | read | readOnly | Title, author, books, current manuscript, section counts, tier legend |
| `search` | read | readOnly | Hybrid search with scope (kinds, books, manuscripts, authority current/historical/any, entities) |
| `read_document` | read | readOnly | Full text by id or path, with revision + tier |
| `list_structure` | read | readOnly | Books → versions → chapters; bible sections |
| `get_entity` / `get_character_evidence` / `get_mentions` | read | readOnly | Bible record + facts + representative passages |
| `get_timeline`, `get_decisions` | read | readOnly | |
| `read_conversation`, `search_conversations` | read | readOnly | Inkwell conversations are part of project memory |
| `get_story_state` | read | readOnly | Derived, labelled as derived |
| `create_inbox_item` | write | idempotent-ish, non-destructive | Drops text into `scratchpad/inbox/` with `source: chatgpt` |
| `create_note` | write | non-destructive | `notes/` |
| `propose_edit` | write | non-destructive | Creates a **proposal** — never edits the manuscript directly |
| `record_decision` | write | non-destructive | `decisions/` with provenance `source: chatgpt` |

Write tools from MCP are **always** `propose` for manuscript and bible
regardless of Inkwell's `ai.writeMode`; direct writes are limited to `notes`,
`scratchpad/inbox`, `decisions`, and go through `ProjectContext.saveText`
(atomic write, base revision, git commit with `Inkwell-Actor: ai`,
`Inkwell-Client: chatgpt`). Proposals created from ChatGPT appear in Inkwell's
proposal inbox and are accepted/rejected there with the normal diff UI.

## 3. Project isolation

The MCP server holds no project state of its own. Every call resolves
`AppState.requireProject()` at invocation time and passes that
`ProjectContext` to the handler. If no project is open, tools return
`{ error: "NO_PROJECT", message: "Open a project in Inkwell first." }`.
Switching projects in Inkwell immediately changes what ChatGPT sees; nothing
from other registered projects is reachable because no service outside the
active `ProjectContext` exists to query them.

## 4. Security model

The `/mcp` endpoint is an **external API boundary** — it will be reachable
through a tunnel.

* **Off by default.** `mcp.enabled: false` in `config.yaml`. Enabling it in
  Settings → ChatGPT generates a random 256-bit bearer token stored in
  `~/.config/inkwell/secrets.env` as `INKWELL_MCP_TOKEN` (0600). The token is
  shown once in Settings for copy/paste.
* **Bearer auth required** on every `/mcp` request (constant-time compare).
  ChatGPT's connector auth supports a bearer/API-key header; the token is
  entered there. Unauthenticated requests get `401` with `WWW-Authenticate`.
  `initialize`/`tools/list` are also behind the token (ChatGPT's tool scanner
  sends credentials).
* **Separate listener.** MCP binds its own port (`mcp.port`, default 4748) on
  `127.0.0.1` so the tunnel forwards only `/mcp`; the main UI/API on 4747 is
  never exposed. The origin guard on `/api` is unchanged.
* **Same validation path as internal tools:** zod-validated args, `ProjectFS`
  path jail, base-revision checks, write-mode policy, no shell, no raw fs.
* **Rate/size limits:** per-token limiter (default 60 req/min), tool results
  capped (default 200k characters, truncated at a line boundary with a
  `truncated: true` flag and a hint to page with `read_document(range)`).
* **Error hygiene:** MCP errors return code + short message; stack traces and
  absolute filesystem paths are never included (paths are project-relative).
* **Audit:** every MCP tool call is logged (tool, args summary, duration,
  outcome) to the normal log and, for writes, into the project's history
  trailers.
* **Tunnel:** documented options are `cloudflared tunnel --url
  http://127.0.0.1:4748`, `ngrok http 4748`, or OpenAI's Secure MCP Tunnel
  when available. Inkwell does not start tunnels itself (Phase 8 may add a
  managed cloudflared adapter through the external-tool framework).

## 5. Transport and SDK

* `@modelcontextprotocol/sdk` 1.30.x, `McpServer` +
  `NodeStreamableHTTPServerTransport` in **stateless** mode
  (`sessionIdGenerator: undefined`) — a single user, no session affinity needed;
  survives Inkwell restarts without client re-init. `enableJsonResponse: true`
  for simple request/response; SSE streaming used only for long tool calls.
* Mounted on a small dedicated `node:http` server (not Fastify) to keep raw
  `req/res` handling simple and the listener separate.
* Protocol negotiation is handled by the SDK (2026-07-28 per-request metadata
  with legacy handshake fallback).
* Long operations (export, triage) return a job id immediately plus a
  `get_job(id)` tool, respecting ChatGPT's ~60 s tool timeout.

## 6. Configuration

```yaml
mcp:
  enabled: false
  port: 4748
  exposeWriteTools: true        # false → read-only surface + search/fetch only
  maxResultChars: 200000
  rateLimitPerMinute: 60
```
`INKWELL_MCP_TOKEN` lives in `secrets.env`, never in `config.yaml`.

## 7. Connecting ChatGPT (procedure, to be verified at implementation)

1. Inkwell → Settings → ChatGPT → *Enable MCP server* → copy token.
2. Start a tunnel: `cloudflared tunnel --url http://127.0.0.1:4748` (or ngrok).
   Note the public `https://…` URL.
3. ChatGPT (web) → Settings → *Security and login* (or *Apps → Advanced*) →
   enable **Developer mode**.
4. Plugins/Apps → **+** → name "Inkwell", URL `https://<tunnel>/mcp`,
   authentication: bearer/API key → paste token → Create → tool scan.
5. In a chat, enable the Inkwell connector and ask: "Search my active Inkwell
   project for how the carriers made three trips."

## 8. Known external limitations (documented, not worked around)

* Requires a publicly reachable HTTPS endpoint; Inkwell stays local-only and
  the user chooses whether/when to run a tunnel.
* Write tools and arbitrary tool names require ChatGPT Business/Enterprise/Edu
  at the time of writing; Plus/Pro users get `search`/`fetch` read access.
* ChatGPT's tool response budget truncates large results; Inkwell pages
  instead of shrinking documents.
* Web ChatGPT only (no mobile), tool calls time out around 60 s.
* Numeric limits (tool count, description budget) are undocumented; Inkwell
  keeps descriptions concise and the tool count under ~25.

## 9. Adding a future MCP tool

1. Add a registry entry in `apps/server/src/ai/tools/` with zod input/output
   schemas, a one-paragraph description written for a model, `annotations`,
   and a handler that only calls `ProjectContext` services.
2. Decide `mcp: true|false` and, for writes, which sections it may touch.
3. Add a unit test for argument rejection and a happy path (test group F).
4. Nothing else: both the internal agent and `/mcp` pick it up.

## 10. Implementation notes (as built)

* `apps/server/src/mcp/server.ts` — `McpService`: dedicated `node:http`
  listener on `127.0.0.1:<mcp.port>`, bearer auth with constant-time compare,
  per-token rate limit, per-request `McpServer` + stateless
  `StreamableHTTPServerTransport` (`@modelcontextprotocol/sdk` 1.31, zod 4),
  tools registered from the shared `ToolRegistry` with annotations, results
  returned as text + `structuredContent`, truncation at a line boundary with a
  `truncated` flag. Tool context is resolved per call from
  `AppState.requireProject()` → `NO_PROJECT` error when nothing is open.
* Token lives in `~/.config/inkwell/secrets.env` as `INKWELL_MCP_TOKEN` (0600);
  Settings → ChatGPT generates/rotates it and shows it once.
* Tests (`mcp.test.ts`) use the SDK's real client: auth rejection, tool list +
  annotations, active-project isolation (a second registered project is
  invisible), manuscript writes → proposals, inbox writes direct with
  `via: chatgpt-mcp`, path-free errors, `NO_PROJECT`.
* Tunnels are not managed by Inkwell yet; the Settings panel documents
  `cloudflared`/`ngrok` commands.
