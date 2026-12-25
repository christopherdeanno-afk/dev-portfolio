# 01 — Project Layout and File Schemas

The project directory is the novel. This document is the contract for what a
valid Inkwell project looks like on disk. Everything the application derives
must be reconstructable from these files alone.

## 1. Canonical layout

```
~/Documents/Novels/Uranus System/            ← project root (any name, any location)
├── inkwell.yaml                             ← project manifest (required)
├── ai-instructions.md                       ← standing AI instructions, always sent
├── README.md                                ← optional, free-form (indexed as notes)
├── books/
│   └── the-amber-ledger/                    ← one directory per book
│       ├── book.yaml                        ← book manifest
│       ├── manuscripts/
│       │   ├── v1-first-draft/              ← named manuscript version (real copy)
│       │   │   ├── manuscript.yaml          ← version manifest + chapter order
│       │   │   ├── 00-the-blowout-debt.md   ← one chapter per file
│       │   │   ├── 01-ledger-amber.md
│       │   │   └── …
│       │   └── v2-restructure/
│       └── outlines/
│           └── outline.md
├── bible/                                   ← story bible: accepted world/story facts
│   ├── characters/elara-veyne.md
│   ├── locations/titans-anchor.md
│   ├── technology/ifs-600-piermule.md
│   ├── world/founding-charter.md
│   ├── factions/usea.md                     ← subsections are free-form
│   └── …
├── timeline/
│   └── events/127-1-blowout-at-titans-anchor.md
├── decisions/                               ← accepted / rejected / open decisions
│   ├── 2026-09-28-carriers-made-three-trips.md
│   └── …
├── notes/                                   ← author notes, any nesting
├── research/                                ← reference material (md, pdf, images…)
├── scratchpad/
│   └── inbox/                               ← messy capture area (road ideas, pasted text, transcripts, files)
├── conversations/                           ← AI transcripts
│   ├── main.md
│   └── 2026-09-28-carrier-logistics.md
├── attachments/                             ← binary/media referenced from documents
├── publishing/
│   ├── presets/editor-manuscript-docx.yaml
│   ├── front-matter.md                      ← optional title page / dedication etc.
│   └── back-matter.md
├── imports/                                 ← import manifests (provenance of imported material)
├── exports/                                 ← generated output; git-ignored, not indexed
├── <custom-section>/                        ← any other top-level dir = custom section
│   └── section.yaml                         ← optional display metadata
├── .inkwell/                                ← project-local app state that must travel with the project
│   └── trash/                               ← soft-deleted files (recoverable), git-ignored
├── .gitignore
└── .git/                                    ← revision history (see doc 02)
```

Rules:

* Reserved top-level names: `books bible timeline decisions notes research
  scratchpad conversations attachments publishing imports exports .inkwell`.
  Any other top-level directory is a **custom section** and is indexed as
  notes-tier content unless its `section.yaml` says otherwise.
* Arbitrary nesting is allowed everywhere except `books/*/manuscripts/*`
  (chapters are flat within a version) and `conversations/` (flat, or one level
  of folders for organization).
* File names are slugs chosen from the title at creation
  (`NN-title.md` for chapters); renaming a file never changes its `id`.
* Non-Markdown files (PDF, images, DOCX, etc.) are valid anywhere; they are
  indexed via text extraction when a capable tool exists, else by name only.

## 2. Stable identifiers

Every Markdown document has a front-matter `id`. IDs are ULIDs with a type
prefix, e.g. `ch_01J8X4Q2K9V7…`, `char_…`, `conv_…`, `dec_…`, `bk_…`, `ms_…`,
`ev_…`, `doc_…`. The `id` is the durable reference used by:

* `manuscript.yaml` chapter order
* cross-references in front matter (`related: [char_…, loc_…]`)
* provenance in the derived index and git trailers
* wiki-style links in prose: `[[Elara Veyne]]` resolves by title/alias at index
  time; `[[char_01J…]]` resolves by id. Both are optional conveniences.

Missing IDs (hand-created files, imports) are assigned by the reconciler,
written back into the file, and committed as `external: assign ids`. This is
the only case where Inkwell modifies a file the user did not ask it to; it is
documented, idempotent, and does not touch the body.

## 3. Manifests

### `inkwell.yaml`
```yaml
inkwell: 1                       # project schema version
id: prj_01J8X…
title: Uranus System
author: Deanno
created: 2026-09-28T18:40:00Z
currentBook: bk_01J8X…           # book opened by default
defaults:
  language: en
  pov: close-third
sections:                        # optional overrides for display order / labels
  - { path: bible/factions, label: Factions, icon: flag }
```
Nothing else is required. Word counts, last-opened, etc. live in the registry
or derived index.

### `books/<slug>/book.yaml`
```yaml
id: bk_01J8X…
title: The Amber Ledger
subtitle: ""
order: 1                         # position in the series
status: drafting                 # planning | drafting | revising | complete
currentManuscript: ms_01J8X…     # the working version
targetWords: 200000
```

### `books/<slug>/manuscripts/<slug>/manuscript.yaml`
```yaml
id: ms_01J8X…
name: v2 restructure
created: 2026-09-28T19:00:00Z
basedOn: ms_01J8W…               # version this was duplicated from (optional)
notes: "Split part 3, moved Lira's reveal earlier."
chapters:                        # authoritative order, by chapter id
  - ch_01J8X…                    # 00-the-blowout-debt.md
  - ch_01J8Y…                    # 01-ledger-amber.md
```
Chapters present on disk but absent from the list are appended in filename
order; listed IDs with no file are dropped. Both repairs are committed.

## 4. Document front matter

All Markdown documents share a base schema; each `type` adds fields.
Unknown fields are preserved verbatim on round-trip.

```yaml
---
id: ch_01J8X…
type: chapter                    # chapter | character | location | technology | world |
                                 # faction | event | decision | note | research | outline |
                                 # scratch | conversation | instructions | custom
title: Ledger Amber
created: 2026-09-28T18:40:00Z
tags: [pov-elara, part-1]
related: [char_01J…, loc_01J…]   # optional durable cross-refs
---
```

**chapter**
```yaml
number: 1                        # display number; optional (prologues have none)
status: draft                    # draft | revised | final
pov: char_01J…                   # optional
synopsis: >                      # author-written; AI summary is derived, never written here
  Elara attends the mass-balance review…
```
Body: prose. Scenes are separated by a line containing only `***`
(also accepted on read: `---`, `* * *`, `#`-headings inside a chapter). The
editor inserts `***`.

**character / location / technology / world / faction** (bible entries)
```yaml
name: Elara Veyne                # canonical name (title mirrors it)
aliases: [Commander Veyne, Elara]
status: canon                    # canon | provisional | rejected | superseded
supersededBy: char_…             # when status: superseded
firstAppearance: ch_01J…         # optional
```
Body: free-form author writing. Optional `## Facts` section with a bullet list
is extracted as discrete facts with provenance; everything else is prose.

**event** (`timeline/events/*.md`)
```yaml
when: "127.1"                    # free-form story-time label shown to humans
sort: 127.1                      # numeric sort key (required for ordering)
span: { from: 127.1, to: 127.3 } # optional
participants: [char_…]
locations: [loc_…]
sources: [ch_01J…]               # where this is established
status: canon                    # canon | provisional | rejected
```

**decision** (`decisions/*.md`)
```yaml
status: accepted                 # accepted | rejected | open | superseded
decidedAt: 2026-09-28T19:12:00Z
sources:                         # provenance: where it was discussed / established
  - { conversation: conv_…, message: msg_… }
  - { document: ch_01J… }
supersedes: dec_…
```
Body: the decision, alternatives, rationale. `status: open` = an unresolved
question. Rejected decisions remain searchable but at low authority.

**inbox** (`scratchpad/inbox/*.md`, plus any file type)
```yaml
type: inbox
captured: 2026-09-28T06:12:00Z      # when the idea was captured (may differ from created)
source: paste | voice | file | note-app | email | unknown
triage: untriaged                    # untriaged | proposed | filed | dismissed
filedTo: [bible/technology/…]        # destinations after the user approves filing
```
Body: whatever was captured, verbatim. Inbox items are indexed at `notes` tier
so the AI can see them, but they never count as canon. The AI's *Triage inbox*
action reads each item against the project and produces **proposals** (create
bible entry, append to note, record decision, flag contradiction with Chapter
N, flag duplicate of item X, suggest scene for Part 3). The user approves,
edits or dismisses each; filing copies/moves content and sets `triage: filed`
with `filedTo`. Capture methods (phone notes sync, voice transcription) are
adapters that drop files here; none is required for the core.

**note / research / scratch / outline / custom**: base schema only; optional
`authority: canon` on a note promotes it to bible tier (for users who keep
canon in prose notes rather than bible entries).

**instructions** (`ai-instructions.md`): base schema; body is sent with every
AI request for the project. Recommended contents: POV rules, style rules,
canon-lock lists, target lengths, "never do X".

## 5. Conversation transcript format

`conversations/<slug>.md`

```markdown
---
id: conv_01J8X…
type: conversation
title: Carrier logistics
created: 2026-09-28T18:00:00Z
model: gpt-6-astra
archived: false
pinned:                          # durable context pins for this conversation
  - bible/technology/ifs-600-piermule.md
forkedFrom: { conversation: conv_…, message: msg_… }   # when branched
---

## user · 2026-09-28 18:00
<!-- inkwell:msg {"id":"msg_01J…","ts":"2026-09-28T18:00:12.310Z"} -->

Remember when we figured out why those carriers had already made three trips?

## assistant · 2026-09-28 18:00
<!-- inkwell:msg {"id":"msg_01J…","ts":"2026-09-28T18:00:40.002Z","model":"gpt-6-astra","responseId":"resp_…","usage":{"input":48211,"output":612}} -->

Yes — we settled that in the *Phosphorus Planning* conversation on Sept 12…

<details><summary>Sources</summary>

- conversation: Phosphorus Planning › msg_01J7… (2026-09-12) — brainstorm
- chapter: The Amber Ledger › v2 restructure › Chapter 12 (rev 7f3a…) — current manuscript
- bible: technology/ifs-600-piermule.md (rev 91c0…) — canon

</details>
<details><summary>Investigation</summary>

- search "carriers three trips" (scope: all) → 14 hits
- read_conversation conv_01J7… msgs 40–52
- read_document ch_01J… (Chapter 12)

</details>

## user · 2026-09-28 18:03
<!-- inkwell:msg {"id":"msg_01J…","ts":"…"} -->
…
```

Properties:

* Human-readable and greppable; renders sensibly in any Markdown viewer.
* Every message has a durable `id` and ISO timestamp in the comment; the
  heading is for humans. Parsing splits on `## <role> ·` headings and reads the
  comment; message body is everything until the next message heading.
* Message roles: `user`, `assistant`, `system` (rare: e.g. "pinned X",
  "accepted proposal Y"). Tool activity is summarized inside the assistant
  message's `Investigation` block; the full trace (arguments, raw results) is
  kept in the derived DB for the inspector and is rebuildable-irrelevant.
* Attachments/pins per message: `"attachments":["research/foo.pdf"]` in the
  comment plus a visible bullet list.
* Edit proposals reference `"proposal":"prop_…"` and their outcome
  (`accepted`/`rejected`, resulting revision) is appended as a `system` message
  so the transcript records what became canon.
* Forks: a new file with `forkedFrom`; the parent's messages up to the fork
  point are copied so the fork is self-contained and portable.
* The app appends messages by rewriting the whole file atomically (files are
  small relative to chapters) with the same base-revision check as documents.

## 6. Publishing presets

`publishing/presets/<slug>.yaml`
```yaml
id: pre_01J…
name: Editor Manuscript DOCX
format: docx
book: bk_01J…                    # optional; default current book
manuscript: current              # current | ms_…
chapters: all                    # all | [ch_…]
options:
  title: true
  author: true
  toc: false
  chapterPageBreaks: true
  sceneBreak: "#"                # glyph rendered at *** breaks
  referenceDoc: publishing/manuscript-reference.docx
  fontFamily: "Times New Roman"
  fontSize: 12
  lineSpacing: 2
  pageSize: letter
  margins: 1in
```

## 7. `.gitignore` (written at project creation)

```
exports/
.inkwell/trash/
*.tmp
```

## 8. What is NOT in the project directory

* The SQLite index, embeddings, summaries, entity tables, job queue → `~/.cache/inkwell/projects/<id>/`
* The project registry → `~/.local/share/inkwell/registry.yaml`
* Backups → `~/.local/share/inkwell/backups/<id>/`
* App config and secrets → `~/.config/inkwell/`
* Logs → `~/.local/state/inkwell/logs/`

Copying the project directory to another machine and choosing *Open Project*
there restores everything durable; the index rebuilds on first open.
