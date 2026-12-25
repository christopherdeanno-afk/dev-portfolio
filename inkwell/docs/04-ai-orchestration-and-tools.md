# 04 — AI Orchestration, Tools, Proposals and Conversations

## 1. OpenAI usage

* SDK `openai@7`, **Responses API** only. `store: false` on every call; the
  project transcript is the state (ADR-07).
* Models (from `config.yaml`, verified against `/v1/models` at startup, with
  fallbacks):
  * `ai.models.primary: gpt-6-astra` — chat, investigation, drafting, edits.
    `reasoning.effort` default `medium`; `high` for continuity audits; per-message
    override in the UI.
  * `ai.models.fast: gpt-6-luna` — classification, rerank, summaries, alias/fact
    extraction, import classification, conversation titles.
  * `ai.models.embedding: text-embedding-3-large`, `dimensions: 1536`.
* Streaming via `client.responses.stream(...)`; events are forwarded to the
  browser as SSE (`text.delta`, `tool.started {label}`, `tool.finished`,
  `sources`, `proposal`, `done`, `error`). Tool progress is rendered in plain
  language ("Searching conversations for 'three trips'…", "Reading Chapter 12").
* Structured outputs via `responses.parse` with zod schemas for all Luna tasks.
* Function tools declared with `strict: true` from the same zod schemas
  (`zod-to-json-schema`), so the tool contract exists once.
* Retries: SDK default (2) + our own backoff on 429/5xx up to 60 s with UI
  status "Waiting for OpenAI…". Failures never lose the user's message (already
  in the transcript) and can be *Retried* from the UI.
* Token budgeting with `gpt-tokenizer`; the assembled request is trimmed by
  policy (§3) before sending; usage from `response.usage` is stored per message.

## 1a. The AI's stance: collaborator and co-writer

The system prompt establishes two equally first-class modes the model moves
between based on what the author asks:

* **Editor / collaborator** — discuss, brainstorm, investigate continuity,
  recall established facts, challenge contradictions, critique scenes, retrieve
  evidence from the project, develop ideas, propose edits as diffs.
* **Writer / co-writer** — when explicitly asked to write a chapter, scene,
  passage, rewrite or continuation, *write it*, in full, at the requested
  length, grounded in the current manuscript, bible, character evidence, author
  notes, standing instructions and relevant prior discussions so the prose fits
  the existing work. The prompt must not discourage prose generation on request
  or hedge it with unnecessary caveats.

The single guardrail is **do not take over or rewrite manuscript prose unless
asked**. Generated prose destined for the manuscript flows through the
proposal/diff/accept system (or direct mode where the author has enabled it);
nothing becomes canon because the model generated it. Inbox triage (doc 01 §4
*inbox*) follows the same rule: the model proposes filing, contradictions and
duplicates; the author approves.

## 2. Request anatomy

```
instructions (resent every call):
  1. Inkwell system prompt (two modes per §1a; rules: tiers, cite sources, never assert
     unverified canon, manuscript changes via proposal tools, respect ai-instructions)
  2. ai-instructions.md body (project standing instructions)
  3. Project card (compact, derived, refreshed on change):
       books + current versions + chapter list with numbers/titles/status/word counts,
       top entities by kind (names + aliases), section list, open decisions count
  4. Editor state (if a document is open):
       path, title, tier, revision, cursor line, selection text (≤ 4k tokens),
       ±1500 chars around the cursor, scene index
  5. Pinned/attached documents for this conversation (full text, each ≤ 40k tokens; larger → summary + offer to read)
  6. Pre-retrieval seed: "Possibly relevant sources" (≤ 12 hits with tier + provenance)
input:
  replayed conversation items (see §3) + new user message
tools: registry (§4)
```

## 3. Conversation window policy

Astra's context is large, so the default is to replay a lot verbatim:

* replay the newest messages up to `ai.context.verbatimTokens` (default 250k);
* older messages are represented by a rolling summary (Luna, stored in
  `summaries(conversation, conv_id)`, regenerated when > 20 new messages fall
  out of the window) **plus** they remain searchable through `search` with
  `scope.conversations=[thisConv]`;
* tool call/result items from earlier turns are replayed as compact summaries
  (`[searched "…" → 14 hits]`) rather than raw results, keeping the window for
  prose.
* Within a turn, tool results are replayed in full (manual item replay, no
  `previous_response_id`).

## 4. Tool registry

Each tool = `{ name, description, input: zodSchema, output: zodSchema,
handler(ctx, args) }`, registered against the `ProjectContext`. Handlers never
touch `fs`/`child_process` directly; they call `ProjectFS`, `History`,
`Search`, `Conversations`, `Proposals`, `Publishing`. Every handler result
carries provenance (`path`, `revision`, tier, and ids). Errors are returned to
the model as `{ error: code, message, hint }`, never thrown into the loop.

### Read / investigate
| Tool | Purpose |
|---|---|
| `search(query, scope?, limit?)` | Hybrid search (doc 03 §6). `scope: { kinds?, books?, manuscripts?, sections?, conversations?, authority: "current"|"historical"|"any", entities?, dateRange? }` |
| `read_document(ref, range?)` | Full text of a document by id or path (chapter, bible entry, note…). Returns `revision`. Large docs paged by scene/heading. |
| `read_conversation(convId, from?, to?)` | Messages window with ids/timestamps |
| `list_structure(section?)` | Tree overview: books → versions → chapters; bible sections; counts |
| `get_entity(nameOrId)` | Resolved entity: record (front matter + body), aliases, facts with provenance, mention stats by chapter, related decisions |
| `get_character_evidence(name, mode, n)` | Representative current-manuscript passages (dialogue/action) |
| `get_mentions(nameOrId, scope?)` | Every chunk mentioning the entity, grouped by chapter, with snippets |
| `get_timeline(range?, participants?)` | Ordered events |
| `get_decisions(status?, topic?)` | Accepted/rejected/open decisions |
| `get_revision_history(path, limit?)` / `read_revision(path, rev)` | Git history and old content |
| `compare_manuscripts(bookId, a, b, chapterRef?)` | Diff summary between versions |
| `get_story_state(asOfChapter?)` | Derived "what is true by chapter N" from facts + events (labelled derived) |

### Write (mediated)
| Tool | Effect |
|---|---|
| `propose_edit(path, baseRevision, edits, rationale)` | Creates a proposal (§5). `edits`: `[{ find: exactText, replace }]` anchored to unique text, or `{ range: {from,to}, replace }`, or `{ fullText }`. Returns diff stats. |
| `create_document(section, type, title, frontMatter?, body)` | New file → proposal by default; direct when authorized for that section |
| `update_front_matter(path, baseRevision, patch)` | Metadata change (status, aliases, tags…) → proposal/direct |
| `record_decision(status, title, body, sources)` | Creates `decisions/*.md` with provenance to the current conversation/message → direct by default (it is *recording* the author's stated decision; still undoable/committed) |
| `reorder_chapters(manuscriptId, orderedChapterIds)` | Proposal |
| `move_document(path, newPath)` / `rename_document` | Proposal |
| `request_export(presetId)` | Enqueues a publishing job; returns job id |
| `triage_inbox(itemIds?)` | Reads inbox items against the project; returns structured proposals per item: destination(s), action (create/append/record-decision/dismiss), contradictions (with sources), duplicates. Applying any proposal is a normal accept step. |

### Authorization
Per project, `ai.writeMode`:
* `propose` (default): every write tool yields a proposal for human accept.
* `direct: [sections]`: e.g. `[notes, scratchpad, decisions]` — writes in those
  sections are applied immediately (atomic, base-revision-checked, committed
  with AI trailers, undoable from the conversation via *Undo*). Manuscript and
  bible always default to `propose` unless the user explicitly enables direct
  for a conversation ("Let the AI edit this chapter directly for this session").

## 5. Proposals

```
proposal { id, convId, messageId, path, baseRevision, edits, rationale, state: pending|accepted|rejected|superseded|conflict }
```
* Anchored `find/replace` edits are resolved against the base content; if an
  anchor is not unique or missing, the proposal is rejected back to the model
  with a hint (it typically re-reads and retries).
* UI: inline diff (`@codemirror/merge` unified view) inside the chat message
  and, when the target is open in the editor, as a ghost diff in the editor with
  *Accept / Reject / Accept hunk*.
* Accept → 3-way merge against current disk content when revisions differ
  (doc 02 §4) → save with actor `ai` → transcript gets a `system` line
  ("Accepted proposal prop_… → rev 3b1f…") → proposal `accepted`.
* Reject → transcript `system` line with optional reason → the model sees it in
  later turns.
* Proposals older than the current revision of their target show *stale*; the
  user can *Regenerate* (model re-proposes from current content).
* "Continue from here": the model calls `propose_edit` with a `range` insert at
  the cursor; the editor shows inserted text as a green ghost block.

## 6. Conversation service

* Files per doc 01 §5. Append = read → parse → append → serialize → atomic
  write with base revision; concurrent tabs are serialized per conversation.
* Auto-title: after the first assistant reply, Luna produces a ≤ 6-word title
  (structured output); user renames anytime (file slug unchanged; title lives
  in front matter).
* `main.md` is created with the project and is the default landing
  conversation.
* Fork: from any message → new file with copied prefix + `forkedFrom`.
* Archive: `archived: true` (hidden from lists, still indexed at conversation
  tier). Delete → trash (recoverable) and its messages are removed from the
  index.
* Conversation-level context controls (stored in front matter): `pinned`
  paths, `excluded` paths (temporary exclusion for retrieval seed and search
  default scope), `writeMode` override.
* Context inspector per assistant message: sources (tier, path, revision,
  changed-since flag), investigation steps, token usage, model, effort.

## 7. Editor-integrated actions

Quick actions on selection (also available via command palette):
*Ask about selection*, *Rewrite in character voice…*, *Tighten*,
*Continue from cursor*, *Check continuity*, *Send to note…*. Each opens or
uses the active conversation and passes editor state (§2). The user never
pastes text that is already open.

## 8. Cost and control

* Status bar shows tokens/cost for the current conversation and project (from
  usage + configured prices).
* Per-conversation model/effort selection; per-request "quick answer" (Sol or
  Luna) toggle.
* Background Luna jobs (summaries, extraction) can be paused in Settings; the
  editor and search continue working without them.


## Addendum — model selection (as built)

* Model ids are never hardcoded as available. `ai/models.ts` builds a catalog
  from the account's live `/v1/models` list (dated snapshots and non-text
  models filtered), grouped by family with capability flags (`reasoning`,
  supported `efforts`), a relative cost and a one-line note. Exposed at
  `GET /api/models`; Settings and the chat composer use it for dropdowns.
* Request shaping follows the chosen model: non-reasoning models (GPT-4.1,
  GPT-4o, `*-chat-latest`) receive no `reasoning` parameter and no
  `reasoning.encrypted_content` include; reasoning models get the requested
  effort clamped to the nearest level they accept (`clampEffort`).
* Three configured slots: `primary` (agent turns), `fast` (Luna background
  jobs: summaries, alias extraction, import classification, titles),
  `embedding`. A chat turn may override `model`/`effort` for that message only;
  the override is recorded in the message metadata.
