# 03 — Indexing, Retrieval, Source Authority and Provenance

Goal: make "the AI knows the whole project" true for projects of millions of
words and years of conversations, while keeping every derived fact traceable to
a source revision and never letting stale or low-authority material masquerade
as canon.

## 1. Isolation

One SQLite database per project: `~/.cache/inkwell/projects/<projectId>/index.sqlite`
(WAL mode). The `ProjectContext` owns the only connection. There is no
cross-project table, connection, cache or job queue. The `meta` table stores
`project_id`; opening a DB whose `project_id` mismatches the manifest is an
error → rebuild.

## 2. Source authority tiers

| Tier | Weight | Source |
|---|---|---|
| `manuscript-current` | 1.00 | chapters in the *current* manuscript version of any book |
| `canon` | 0.95 | bible entries / events / notes with `status: canon` (or `authority: canon`) |
| `decision-accepted` | 0.92 | `decisions/*` with `status: accepted` |
| `outline` | 0.75 | `books/*/outlines/*` |
| `notes` | 0.65 | notes, research, scratchpad, custom sections, README, provisional bible entries |
| `conversation` | 0.55 | conversation messages (brainstorm) |
| `decision-open` | 0.55 | open questions |
| `manuscript-historical` | 0.35 | chapters in non-current manuscript versions |
| `rejected` | 0.20 | decisions/bible entries with `status: rejected` or `superseded` |
| `ai-suggestion` | 0.10 | unaccepted AI proposals (not indexed by default; visible in transcripts) |

Tier is computed by the Model layer from *location + front matter*, stored per
document and per chunk, and shown as a label on every retrieved source the model
sees. A brainstormed idea only changes tier when the author records a decision
or edits a canon file.

## 3. Schema (derived)

```sql
meta(key PRIMARY KEY, value)                      -- schema_version, project_id, embedding_model, embedding_dims
fs_state(path PRIMARY KEY, size, mtime_ns, revision, kind)   -- reconciliation cache

documents(
  id PRIMARY KEY, path UNIQUE, type, section, tier, status,
  book_id, manuscript_id, is_current_manuscript, title, number,
  front_matter JSON, revision, word_count, created, indexed_revision, indexed_at)

chunks(
  id PRIMARY KEY, doc_id, doc_revision, ord, scene_index, heading_path,
  kind,              -- prose | dialogue-heavy | facts | meta | message
  char_start, char_end, text, token_count, text_hash)
CREATE VIRTUAL TABLE chunks_fts USING fts5(text, heading_path, title, content='chunks', content_rowid='rowid', tokenize='unicode61 remove_diacritics 2');
CREATE VIRTUAL TABLE chunks_trigram USING fts5(text, content='chunks', content_rowid='rowid', tokenize='trigram');  -- fuzzy/substring

CREATE VIRTUAL TABLE chunk_vec USING vec0(
  chunk_id TEXT PRIMARY KEY,
  embedding float[1536] distance_metric=cosine,
  tier_weight float, doc_type TEXT, book_id TEXT, manuscript_id TEXT, is_current INTEGER,
  +doc_id TEXT, +doc_revision TEXT);
embedding_cache(text_hash, model, dims, vector BLOB, PRIMARY KEY(text_hash, model, dims))

entities(id PRIMARY KEY, kind, name, doc_id, status, tier)           -- from bible entries (authoritative)
entity_aliases(alias_norm, entity_id, source)                       -- from front matter + learned (extracted) with provenance
entity_mentions(entity_id, chunk_id, doc_id, doc_revision, count, is_dialogue_speaker)
entity_candidates(name_norm, kind_guess, first_doc_id, count)        -- extracted names with no bible entry yet ("create character?")

facts(id, entity_id, text, doc_id, doc_revision, chunk_id, tier, extracted_by)   -- discrete bullet facts from bible + extracted claims
summaries(target_kind, target_id, source_revision, model, text, created, PRIMARY KEY(target_kind, target_id))
                 -- target_kind: chapter | scene | conversation | document | book

conversations(id PRIMARY KEY, path, title, created, updated, archived, message_count, forked_from)
messages(id PRIMARY KEY, conv_id, ord, role, ts, text, text_hash, meta JSON)
CREATE VIRTUAL TABLE messages_fts USING fts5(text, content='messages', content_rowid='rowid', tokenize='unicode61 remove_diacritics 2');
-- message embeddings reuse chunks/chunk_vec with kind='message' and doc_id = conv id

proposals(id, conv_id, message_id, path, base_revision, edits JSON, rationale, state, created, resolved, result_revision)
retrieval_traces(id, conv_id, message_id, step, tool, args JSON, result_summary JSON, ts)    -- inspector; rebuildable-irrelevant
jobs(id, kind, key, payload JSON, priority, state, attempts, last_error, run_after, created, updated)
```

Staleness is detectable from any row: `chunks.doc_revision`, `facts.doc_revision`,
`summaries.source_revision`, `entity_mentions.doc_revision` are compared with
`documents.revision`. Queries always join through `documents` and filter
`chunks.doc_revision = documents.revision` so a half-reindexed document never
leaks old chunks; the reindex writes new chunks, then deletes old ones in the
same transaction.

## 4. Chunking

Structural, from the mdast, not fixed windows:

* **Chapters**: split at scene breaks → split scenes at paragraph boundaries
  into 350–700 token windows with a 1-paragraph overlap; each chunk stores
  `scene_index`, `heading_path` ("Chapter 12 › scene 3") and `kind`
  (`dialogue-heavy` when > 40 % of lines are quoted speech — used for
  characterization retrieval).
* **Bible/notes/etc.**: split by heading section; long sections windowed as
  above; `## Facts` bullets each become a `facts` row too.
* **Conversations**: one chunk per message; messages > 700 tokens are windowed
  with heading_path "msg N part k".
* **Non-Markdown**: text extracted via adapters (pdftotext / pandoc / LibreOffice
  when available) then windowed; otherwise a single `meta` chunk of the filename.

Reindexing a changed document rechunks only that document; unchanged chunks
(same `text_hash`) reuse cached embeddings via `embedding_cache`, so a
one-paragraph edit costs one or two embedding calls.

## 5. Entities and aliases

* Authoritative entities come from bible entries (`name`, `aliases`).
* Learned aliases (e.g. "the Commander", "Veyne") come from a Luna structured
  extraction over chapters, stored with `source = extracted` and only used for
  retrieval, never displayed as canon.
* Mentions are computed lexically (alias trie over chunk text) — cheap and
  deterministic; dialogue speaker attribution is heuristic (`"…," Elara said`)
  plus Luna refinement on demand.
* Unknown recurring proper nouns become `entity_candidates`; the Characters view
  offers "Create character from mentions".

## 6. Query pipeline (`search` service)

```
search(q, scope):
  1. understand:  detect entity names in q (alias trie); detect quoted phrases;
                  detect version/book/section constraints in scope;
                  intent ∈ {current-state, historical, any} (scope param, default current-state)
  2. candidates (run in parallel, each returns ≤ 60):
       FTS5 bm25(chunks_fts) with phrase + prefix handling
       trigram FTS for fuzzy name/misspelling hits (only if q has proper nouns / few tokens)
       vec KNN (k = 60) with metadata filters mirroring scope
       entity_mentions for detected entities (ranked by count, dialogue-first if characterization intent)
       messages_fts / message vectors when scope includes conversations
  3. fuse:        reciprocal rank fusion → score
  4. authority:   score *= tier_weight   (skipped when intent = historical / any)
                  conversation hits: mild recency boost; historical manuscript hits: demoted unless a version is explicitly requested
  5. dedupe:      collapse overlapping chunks; keep best per (doc, scene)
  6. expand:      add neighbor chunks (±1) for top hits; if a scene is < 1500 tokens include the whole scene
  7. rerank:      if > 12 candidates, Luna listwise rerank of top 30 with the query (structured output: ordered ids) — optional, on by default
  8. supersession: for each hit, attach `newer: true/false` (source revision == current) and, for historical/rejected hits, whether a current-tier hit covers the same entity/topic
  9. return hits with full provenance:
       { chunkId, docId, path, title, headingPath, tier, book, manuscript, isCurrent,
         revision, charRange, text, score, why: ["fts","vec","entity:Elara"] }
```

The service is used by the human search UI (with facets) and by the AI `search`
tool (with a JSON scope). Limits are generous by default (25 hits after
dedupe, 60 for the agent) and tunable, never "top 5".

## 7. Investigation (agentic retrieval)

The agent loop (doc 04) makes retrieval multi-step: the model calls `search`,
reads results, calls `read_conversation`/`read_document` for surrounding
context, searches again with what it learned, checks current canon with a
`current-state` search, and only then answers. Budgets: ≤ 25 tool steps,
≤ 120 s wall time, ≤ ~600k input tokens per turn (Astra); on exhaustion the
model is told to answer with what it has and say what it couldn't verify.

A **pre-retrieval seed** runs before the first model call: `search(userMessage,
default scope)` plus entity resolution, injected as "Possibly relevant sources"
with provenance. Simple questions therefore need zero tool calls; complex
questions start with good leads.

**Characterization requests** ("this doesn't sound like Elana") trigger a
dedicated tool, `get_character_evidence(name, {dialogue|action|all}, n)`,
returning representative *current-manuscript* passages (dialogue-heavy chunks
weighted by mention density and spread across chapters), never summaries
alone.

**Supersession detection**: when an old-conversation hit is returned, the
search attaches whether the referenced entities/topics have newer
current-tier sources and, if a `decisions/*` file references that message,
its status. The system prompt instructs the model to state which tier
supports each claim ("We discussed X on 12 Sept (brainstorm); current Chapter
12 says Y").

## 8. Jobs

Persistent queue in `jobs` with priorities:

| Priority | Kind | Trigger |
|---|---|---|
| 0 (sync, in save path) | rechunk + FTS update + fs_state | every save/reconcile |
| 1 | embed changed chunks | after save (debounced 3 s) |
| 2 | entity mention refresh for changed docs | after save |
| 3 | Luna: chapter/scene summary, alias extraction, fact extraction | when idle ≥ 5 s |
| 4 | conversation summary/title | after assistant message |
| 5 | git gc, backup, trash purge | scheduled |

Workers run in the server process (single worker per priority band, embeddings
batched 64 texts/call), pause while a save or AI turn is streaming, resume on
idle, persist state so a crash resumes where it stopped, and retry with backoff
(max 5) then surface a status-bar warning. Rebuild = truncate derived tables →
enqueue everything; the UI shows one progress bar ("Indexing 312 / 1,204").

## 9. Provenance guarantees

Every retrieved passage, fact, summary, alias and proposal records
`doc_id + doc_revision` (and `conv_id + message_id` for conversations). Sources
shown to the user link to the exact path/revision; if the revision differs from
the current one, the UI marks it *changed since* and the model is told. Derived
rows whose source revision is gone are excluded from ranking until refreshed.
