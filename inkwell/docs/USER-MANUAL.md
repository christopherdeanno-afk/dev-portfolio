# Inkwell — User Manual

*This manual is written so it can be handed to an assistant (such as ChatGPT) that is coaching the author. It describes what Inkwell is, how it thinks, every screen and control, and the workflows a novelist actually uses. Section 0 is for the coach; everything after is for the author.*

---

## 0. Notes for the coach

**Who the author is.** A novelist writing hard science fiction for their own pleasure. They daydream their world during the day (they drive a truck) and write at home. They are not a programmer. They want to *write*, *think with an AI that remembers everything*, and *never lose work*. Technical vocabulary (embeddings, vector search, git, YAML) should be translated into plain language unless they ask.

**What Inkwell is in one sentence.** A private, local writing environment where the novel is a folder of plain text files on the author's own Linux computer, and an AI collaborator that can read the entire project — every chapter, the story bible, notes, and every previous AI conversation — answers questions, checks continuity, files information, and writes when asked.

**Three ideas to reinforce, over and over:**

1. **The folder is the novel.** Nothing lives only inside the app. Every chapter, character, note and AI conversation is a Markdown text file in `~/Documents/Novels/<Project>/`. The author can open it in any editor, back it up by copying the folder, and read it without Inkwell ever again. The app's own databases are disposable caches.
2. **Authority tiers.** Inkwell ranks information: *current manuscript* > *canon (story bible marked canon)* > *accepted decisions* > *outlines* > *notes* > *AI conversations (brainstorm)* > *older manuscript versions* > *rejected ideas*. The AI is told these tiers and labels its sources with them. Brainstorming never silently becomes canon. When the author asks "is that true in my book?", the answer comes from the manuscript first.
3. **Writes are direct but undoable.** The AI writes into the project immediately — chapters, bible entries, notes, decisions — in whatever sections the author has authorized (Settings → AI write mode; the author's config currently allows everything). Every write is a revision in the project's history, so "undo that" always works — say it in chat and the AI restores the previous version. Proposals still exist for the case where write mode is set to propose.

**Common coaching moments:**
- "The AI doesn't seem to know about X" → Is the project indexed (bottom-left status)? Is X marked *canon* or still *provisional*? Provisional material ranks like a note. Did they mean a different manuscript version?
- "I edited a file in another program and the app…" → That is expected and supported. Inkwell watches the folder; if the same file is open in the editor with unsaved changes a merge dialog appears.
- "Where did my text go?" → *History* (clock icon in the editor status bar, or the History page). Every save is recoverable. Deleted files are in *Trash*.
- "How do I make the AI write chapter 12?" → Open Chapter 12, press Ctrl+J, ask. It will read what it needs and produce a proposal; the author accepts it into the chapter.
- The author should never need to "give the AI context" by pasting. If they are doing that, show them pins/attachments or just tell them to ask directly.

---

## 1. Concepts

### 1.1 Project = a world
A **project** is one directory. It holds one shared *story bible* (characters, locations, technology, world, factions), a *timeline*, *decisions*, *notes*, *research*, an *Inbox*, all *AI conversations*, and one or more **books**. A series shares one project; a standalone novel is a project with one book. Only one project is open at a time, and the AI can only see the open project — never other projects on the same computer.

### 1.2 Books, manuscripts, chapters
Each **book** has one or more **manuscript versions** (real copies of the chapter files — e.g. *v1 first draft*, *v2 restructure*). Exactly one version is **current**; that is what the AI treats as the manuscript, what the Manuscript view shows, and what Publishing exports. Older versions stay searchable but are ranked as *historical*. A **chapter** is one Markdown file. Scenes inside a chapter are separated by a line containing `***`.

### 1.3 Documents and metadata
Every document is Markdown with a small metadata block at the top (YAML "front matter") that Inkwell manages: an id, type, title, status, tags, etc. In the editor this block collapses to a single grey line (`⋯ metadata · character · "Elara Veyne" · canon`); click it to expand and edit. The **status** field is what drives authority:
- Bible entries: `canon` / `provisional` / `rejected` / `superseded`
- Decisions: `accepted` / `open` / `rejected` / `superseded`
- Chapters: `draft` / `revised` / `final` (informational)
- Inbox items: `untriaged` / `proposed` / `filed` / `dismissed`

### 1.4 Revisions, versions, backups, trash — four different things
| | What it is | Where | Made by |
|---|---|---|---|
| **Revision** | Every save of every file | project's `.git` folder | automatic |
| **Manuscript version** | A deliberate full copy of a book's chapters | `books/<book>/manuscripts/<name>/` | the author (Versions → Duplicate) |
| **Backup** | Complete snapshot of the whole history | `~/.local/share/inkwell/backups/` | scheduler (default every 6 h) |
| **Trash** | Deleted files, recoverable | `.inkwell/trash/` in the project | Delete actions |

### 1.5 The AI's two modes
- **Collaborator/editor**: discuss, brainstorm, investigate continuity, recall what was established, critique, find contradictions, propose edits.
- **Co-writer**: when asked to write, rewrite, continue or draft — it writes, in full, in the established voice, after reading what it needs.

The one guardrail: it does not rewrite manuscript prose that wasn't asked about, and manuscript/bible changes go through proposals.

### 1.6 The index (what "the AI knows the project" means)
When a project is open, Inkwell keeps a search index of every document and conversation: exact words, meaning (semantic embeddings), and names/aliases of characters, places and things. When the author asks something, the AI *searches and reads* the project with tools — several searches, whole chapters, old conversations — then answers with sources. The bottom-left indicator shows "Index up to date" or "Indexing N / M". The index is derived; it can be deleted or rebuilt any time without losing anything.

---

## 2. The screen

```
┌──────────────────────────────────────────────────────────────────────────────┐
│ [≡] Projects ▾ │ Breadcrumbs: Tau Ceti › …                                │ 🔍 ⚙ │
├──────────┬───────────────────────────────────────────────────────────────────┤
│ Sidebar  │ Main area (chat is the home page)                                 │
│          │                                                                   │
│ Chat     │                                                                   │
│ Write    │                                                                   │
│ Notes    │                                                                   │
│ ▾ Every- │                                                                   │
│   thing  │        Dashboard · Characters · World · Locations · Technology    │
│   else:  │        Timeline · Decisions · Outlines · Research · Inbox         │
│          │        Versions · Export · All files · History · Trash            │
│          │                                                                   │
│ [Index up to date]                                                           │
└──────────┴───────────────────────────────────────────────────────────────────┘
```

- The app opens into **Chat** — the AI is the front door. **Write** opens the manuscript, **Notes** the notes folder, and **Everything else** expands to the rest (Dashboard, story bible sections, Timeline, Decisions, Outlines, Research, Inbox, Versions, Export, All files, History, Trash). You should rarely need anything under Everything else — the AI can reach all of it.
- **[≡]** toggles the sidebar.
- **Projects ▾** — the project menu (§3).
- **Breadcrumbs** show where you are; each part is clickable to go up.
- **🔍** opens Search (also `Ctrl+K`). **⚙** opens Settings.
- **Tabs** appear when documents are open; `×` closes a tab (the file is not affected).
- **Index status** (bottom of sidebar): click for details and *Rebuild index from files*.

### Keyboard shortcuts
| Keys | Does |
|---|---|
| `Ctrl+P` | Command palette: jump to any chapter/character/note/section/action by typing part of its name |
| `Ctrl+K` | Project-wide search |
| `Ctrl+J` | Open/close the AI panel beside the editor |
| `Ctrl+S` | Save now (autosave is on anyway) |
| `Ctrl+F` | Find / replace in the open document |
| `Ctrl+Enter` | Insert a scene break (`***`) |
| `Esc` | Leave focus mode; close dialogs |
| `Enter` / `Shift+Enter` | In chat: send / new line |
| `Ctrl+Enter` | In the Inbox capture box: capture |

---

## 3. Projects menu

| Item | What it does |
|---|---|
| **New Project…** | Creates a folder with the full canonical structure (books, bible, timeline, notes, conversations…), a first book, a first manuscript version, an `ai-instructions.md` file and the `main` conversation. Asks for title, author, first book title, and location (default `~/Documents/Novels`). |
| **Open Project…** | Directory browser. Only folders that are already Inkwell projects can be opened (they show a book icon). |
| **Recent** | Recently opened projects. A project that was moved shows *missing* — use *Locate…* in the Project Manager. |
| **Rename Project…** | Change the project title / author. The folder is not renamed (it's only a location; move it with your file manager if you like — *Locate…* in the Project Manager afterwards). |
| **Import Project…** | Turns a messy folder of chapters/notes/docs into a new project (§12). Never modifies the source. |
| **Import Files Into Project…** | Same importer, but adds to the open project. |
| **Project Manager** | Tiles for all known projects: title, author, word count, last opened, path. Hover for *Locate* (moved project) and *Forget* (removes from the list only; files untouched). |
| **Settings** | §14. |
| **Close Project** | Closes the project (the AI and index shut down for it). |

---

## 4. Dashboard

The landing page for an open project.
- **Header**: project title and author — **click either to rename** (Enter saves, Esc cancels; the folder on disk keeps its name); book/document counts; **New conversation** and **Open manuscript** buttons. *Projects ▾ → Rename Project…* does the same in a dialog.
- **Tiles** (click to go there): Manuscript (current version, chapter count, words, progress bar toward the book's target if set), AI Chat (conversation count), Versions, Publishing, and one tile per section with its document count.
- **Recent**: documents you opened, most recent first.
- **Chapters**: the current version's chapters in order with word counts.

---

## 5. Manuscript view

Lists the chapters of the **current** manuscript version in reading order.
- **Book title** (top-left): click it to rename the book; with several books it is a selector with a pencil beside it.
- **New chapter** → dialog: title, chapter number (leave empty for prologue/interlude/epilogue). Creates the file (`NN-title.md`) and opens it.
- **Drag the grip (⋮⋮)** to reorder chapters. Order is saved in the version's `manuscript.yaml`; file names don't need to change.
- Each row: number, title, status badge (draft/revised/final), word count. Click to open in the editor.
- **versions** link → Versions view.

---

## 6. The editor

Open any Markdown document (chapter, character, note…) and it opens in the editor with a tab.

### 6.1 Writing
- **Live Markdown**: `*italics*` render as italics, `**bold**` as bold, `# Heading` as a heading; the markup symbols are hidden until your cursor touches that text. The file on disk is plain Markdown — nothing is converted.
- **Scene breaks**: a line with `***` renders as a centered `* * *`. `Ctrl+Enter` inserts one.
- **Smart typography**: typing `"` gives “ or ”, `'` gives ‘ or ’, `--` becomes an em dash —.
- **Spellcheck**: browser spellcheck (red underline, right-click for suggestions). Toggle in Settings.
- **Autosave**: 1.5 s after you stop typing (configurable). Status bar shows *Saved / Unsaved / Saving…*. `Ctrl+S` saves immediately and makes a revision right away.
- **Undo/redo**: `Ctrl+Z` / `Ctrl+Shift+Z` (within the session). Older states: History.
- **Find/replace**: `Ctrl+F` opens a panel at the top of the editor (supports regex, case, whole word, replace all).
- **Metadata line**: the grey `⋯ metadata …` line at the top is the document's front matter, collapsed. Click into it to edit the YAML directly (e.g. add aliases). Prefer the status buttons in the status bar for status changes.

### 6.2 Status bar (bottom of the editor)
Left to right:
- **Save state** (✓ Saved / ☁ Unsaved / ⟳ Saving… / ⊘ Not saved — see banners).
- **Document type** and **tier badge** (`current`, `canon`, `notes`, `historical`, `rejected`…).
- **Status buttons** for this document type: Canon/Provisional/Rejected/Superseded for bible entries; Accepted/Open/Rejected for decisions; Draft/Revised/Final for chapters; triage state for Inbox items. One click writes the metadata and changes the authority tier.
- *(right side)* selected-word count, line number, total word count.
- **🤖** AI panel (Ctrl+J) · **🔍** find/replace · **🕓** revision history panel · **⤢** focus mode · **⋯** more: *Insert scene break*, *Continue from cursor with AI*, *Save now*, *Reload from disk*, *Open in History*.

### 6.3 Selection toolbar
Select any text and a small floating bar appears: **Ask about this**, **Check continuity**, **Tighten**, **Rewrite…**. Each opens the AI panel and sends (or prefills) a request that already includes the selected text, its position, and the surrounding paragraphs. No copying needed.

### 6.4 Banners (things that can appear above the text)
- **"This file changed on disk while you had unsaved edits"** — you edited it elsewhere (or the AI applied a direct write) while typing here. *Reload (discard mine)* or *Keep mine* (overwrite disk). If both sides changed, saving opens the **merge dialog**: non-overlapping edits merge automatically; overlapping ones are shown side by side (disk vs. merged) for you to fix; *Save merged result*, *Overwrite with mine*, or *Discard mine*.
- **"A newer unsaved draft … was recovered"** — the browser kept your unsaved typing (crash, power loss). *Restore draft* or *Discard*.
- **"Metadata problem"** — the front matter has a mistake (bad YAML). The text is still fully editable; fix the metadata line.

### 6.5 Revision history panel (🕓)
Left: every saved revision with who made it — *human*, *ai* (with conversation id), *external* (another program), *system* — and when. Click one to see a diff against the current text; **Restore this version** writes the old text as a *new* revision (history is never rewritten).

### 6.6 Focus mode (⤢)
Hides everything but the text. `Esc` to leave.

### 6.7 The AI panel (Ctrl+J)
A conversation docked beside the chapter. Top bar: pick which conversation is docked (or *New conversation*), open it in the full chat view, close. It knows what document you have open, where your cursor is, and what you have selected — a chip above the message box shows this (`📄 Chapter 7 · line 42` or `· 84 words selected`); click the chip to stop sending editor context for a message. Everything in §7 applies.

---

## 7. AI Chat

### 7.1 Conversations list (left)
- **+** new conversation. New conversations are auto-titled from the first exchange (rename any time via ⋯).
- Each conversation shows title, last activity, a preview line; ⋯ menu: **Rename**, **Archive/Unarchive**, **Delete** (to Trash).
- **Show archived** toggles archived ones. Archived conversations remain searchable by the AI.
- Conversations are files in `conversations/*.md` — human-readable transcripts with every message and its sources.

### 7.2 Talking to the AI
Type and press Enter. While it works you see plain-language progress: *Searching for "three trips" in conversations…*, *Reading Chapter 12…*, *Looking up Elara Veyne…*, each with ✓ and a short result (e.g. `→ 14 passages`). Then the answer streams in.

Under each answer:
- **N sources** — click to expand: each source with its **tier badge** (`current`, `canon`, `chat`, `historical`, `rejected`…) and revision. This is how you tell "it read my chapter" from "it guessed".
- **How the AI looked through the project (N steps)** — the investigation trace.
- **fork** — start a new conversation branching from this message (the earlier messages are copied, with a note of where they came from).
- model and token usage.

**Stop** (■) cancels a running answer. Under the message box: the **model picker** — changing it changes your Primary model everywhere (same as Settings; it is saved immediately) — and the **effort** picker, which applies to the next message only (`low / medium / high / xhigh`; *high* is good for continuity audits; ignored by no-reasoning models such as 4.1/4o).

### 7.3 What to ask (it will go and look — don't paste)
- "Does Kade's behaviour in the later chapters stay consistent with how he's introduced?"
- "Remember when we figured out why the tankers had made three trips? Is that still consistent with Chapter 1?"
- "Find every place Elara's age or service history is mentioned."
- "What did we decide about carrier automation?"
- "Write the next scene: Lira confronts Torv on the ring. Close third, Elara absent, ~800 words."
- "This paragraph doesn't sound like Elara. Fix it without changing what happens." (with the paragraph selected)
- "Add what we just decided about the vault flush valves to the technology notes."
- "Record that decision." (writes a file in `decisions/` with a link to this conversation)

### 7.4 Direct writes and proposals (how AI edits reach the manuscript)
When the AI edits a file, what happens depends on the **write mode** (Settings → AI write mode):

- **Direct (the author's default — everything is allowed):** the AI's edits apply immediately — chapters, bible, notes, decisions, everything. Every write is a revision tagged *ai* with the conversation as provenance, so "undo that" / "put it back" works in chat and History shows who changed what.
- **Propose:** the AI produces a **proposal card** with a diff — Accept / Edit before accepting / Reject. If you kept typing meanwhile, the card warns "the file changed since this was proposed" and re-applies against your current text where possible.

The AI can also **rename** documents (title + filename), **revert** a document to any earlier revision, **create** documents (chapters, bible entries, outlines, notes, inbox items), **record decisions**, and **export** the manuscript — all conversationally.

### 7.5 Pins and standing instructions
- `ai-instructions.md` (root of the project; open it from *All files* or the palette) is sent with **every** request. Your imported `guardrails.md` lives there now: POV rules, canon locks, target lengths. Edit it like any file.
- A conversation can pin documents (they are included in full every message) — currently by editing the conversation file's `pinned:` list; a UI control is planned.

---

## 8. Search (Ctrl+K)

Type words or `"an exact phrase"`. Filters:
- **Everything / Manuscript / Story bible / Notes & research / Decisions / Conversations**
- **Current canon first** (default; rejected material excluded) / **Everything, weighted** / **Include historical & rejected equally**
- **Manuscript version** (when there are several).
Results are passages with title, scene, type, tier badge, path, what matched (`text`, `semantic`, `fuzzy`, `entity:Elara`), and a highlighted snippet. The header line tells you which names it recognised in your query. Click a result to open the document (or conversation).

Semantic matching means "the sealed reserve under Titania" finds the CHNOPS vault passage even with no shared words. It needs the OpenAI key; without it, search is exact-words only.

---

## 9. Story bible views (Characters, Locations, Technology, Factions, World)

**Characters / Locations / Technology / Factions** share one layout:
- **Left list**: bible entries (status shown when not canon). **+** creates a new *provisional* entry and opens it.
- **"Found in the manuscript"** (below the list): recurring names the AI noticed in your chapters that have no bible entry yet, with mention counts. **+** creates a record for one.
- **Right panel** for the selected entry: name, kind, tier, learned aliases ("also: the Commander, Veyne…"); **status buttons** (Canon/Provisional/Rejected/Superseded); **Open record** (the editor); **Facts** (bullets from the record's `## Facts` section, plus *derived* facts the AI extracted from chapters — marked as such); **In the manuscript** — representative passages showing the character in action/dialogue (original prose, not summaries); **mentions** grouped as current manuscript / historical versions / elsewhere.

**World** uses the plain file browser (§11) since world docs are long-form.

Writing a bible entry: the body is free prose. A `## Facts` heading followed by bullets makes each bullet a discrete, citable fact. Add `aliases:` in the metadata (nicknames, titles, surnames) so mentions are found.

---

## 10. Timeline, Decisions, Inbox

### Timeline
Events from `timeline/events/`, ordered by a numeric **sort key** (e.g. `127.1`) with a human label (`Year 127, spring`). **Add event** asks for title, sort key, label. Dot colour: canon (maroon), provisional (grey), rejected (dark red). Participants link to characters when their ids are listed in the event's `participants:`.

### Decisions
Grouped **Accepted** (outrank notes and conversations), **Open questions** (treated as possibilities), **Rejected** (kept for history, never canon), **Superseded**. Status buttons on each row. **Record decision** creates one by hand; in chat, saying "let's go with X" leads the AI to record it with provenance to that conversation.

### Outlines
Outlines for upcoming chapters/books live in `outlines/` (project-wide) or `books/<book>/outlines/` (book-specific). They rank above notes in the authority tiers but below canon — an outline is a plan, not a fact. The AI files outlines here automatically; the section shows up under *Everything else → Outlines*.

### Inbox
The messy capture area (`scratchpad/inbox/`). Type or paste anything (first line becomes the title), `Ctrl+Enter` or **Capture**; drop `.md`/`.txt` files onto the box; or add items from ChatGPT via the connector. Items are indexed but never canon. **Triage N with AI** opens a conversation where the AI reads every untriaged item against the project and *proposes*: file into a bible entry (provisional), append to a note, record a decision, flag a contradiction with a specific chapter, flag a duplicate, or dismiss. You approve each proposal; items then show `proposed`/`filed` and where they went. Status buttons let you mark items filed/dismissed manually.

---

## 11. All files (section browser), Versions, History, Trash

### All files / any section folder
A real directory listing. **Folder** and **New document** buttons; each row shows title, status, tier, word count; ⋯ menu → **Rename / move…** (edit the path; ids and history follow the file) and **Move to trash**. **Drag** a row onto a folder row (or the list background) to move it. Non-Markdown files (PDF, images) are listed as assets.

### Versions
Every manuscript version of the current book with chapter count, words, created date, lineage (*based on v1*), path. **Set current** (with confirmation) makes it the canonical version. **Duplicate** copies all chapters into a new version (new ids, lineage recorded) and optionally makes it current — do this before a major restructure so v1 stays intact and searchable. **Compare** pairs chapters between two versions (by lineage, number or title) and shows side-by-side diffs.

### History
Project-wide log of every revision: actor icon (person = you, robot = AI, terminal = external program, wrench = system), summary, commit id, date. The per-document view is in the editor's 🕓 panel.

### Trash
Deleted files with original path, who deleted them, when. **Restore** puts a file back (adds a suffix if the path is taken). Trash is purged after 30 days (configurable); the file's history stays in `.git` regardless.

---

## 12. Import

**Projects ▾ → Import Project…** (new project) or **Import Files Into Project…** (into the open one).

1. **Name the project** (and author) at the top — you can rename later — then **choose the folder** in the directory browser and press **Analyze**. If you leave the name blank, Inkwell suggests the detected book title or the folder name. Inkwell reads every file read-only — Markdown, text, DOCX, ODT, HTML, EPUB, PDF (text extracted), images, and zip/tar archives (expanded safely). Identical files are detected and skipped.
   Inkwell reads *folder names* as well as file names: `summaries/`, `outlines/`, `continuity/`, `analysis/`, `reference/` route their contents to notes/outlines/research even when files are called `chapter_03…`; folders that look like copies (`backup`, `archive`, `old`, `v2`, `rewrite`, `finished`, `workspace`…) become **separate manuscript versions of the same book** (the main copy is *current*, the others *historical*), not extra books. A book's real title is picked up from inside the chapter files when they start with it (e.g. an all-caps first line).
2. **Review**: a table of every source file → proposed role → destination. Roles: Chapter, Whole book (split at chapter headings), Outline, Character(s), Location(s), Technology, World, Faction, Timeline, Decisions, Open questions, AI instructions, Note, Research, AI conversation, Attachment, Skip. A file like `characters.md` with `## Name` sections is split into individual records (expand the row to see and adjust each). Confidence under 70% is flagged *to double-check*; the fast AI model is consulted on those. Change any role via the dropdown, edit destinations, untick to exclude, 👁 to preview.
3. **Destination**: title/author/location for a new project, or confirmation for import-into-project. **Import** writes everything in one revision and produces `imports/<date>-manifest.yaml` recording source → destination, hashes and transforms. Bible entries arrive **provisional**; guardrail/instruction files merge into `ai-instructions.md`.

Re-running an import on the same folder skips files already imported (by content hash).

---

## 13. Publishing

Turns the **current manuscript version's chapter files** into a book file. Output goes to `exports/` inside the project (never read back — the chapters remain the source of truth).

- **Presets** (left): saved configurations (`publishing/presets/*.yaml`) plus defaults — *Editor Manuscript (DOCX)* (Times 12pt double-spaced, standard submission format), *Reading Copy (PDF)* (6×9, table of contents), *EPUB*, *Plain Markdown*. **+ New preset**.
- **Options**: format (Markdown, text, HTML, DOCX, ODT, PDF, EPUB, Kindle MOBI/AZW3), manuscript version, all/selected chapters, table of contents, chapter page breaks, "Chapter N" headings, scene-break glyph, page size/margins/font/size/line spacing (PDF), cover image (EPUB), EPUB validation.
- **Export** runs in the background with progress; the result appears with size, time, warnings, validation result, and **Download**. **Recent outputs** lists everything in `exports/`.
- Front and back matter: create `publishing/front-matter.md` (title page, dedication) and `publishing/back-matter.md` (acknowledgements); they are included automatically.
- Formats depend on installed tools (Settings → System tools): pandoc (most formats), TeX (PDF typesetting), LibreOffice (PDF fallback), Calibre (Kindle), epubcheck (validation).

---

## 14. Settings

- **OpenAI**: whether a key was found (it lives in `~/.config/inkwell/secrets.env`, never in the browser). **Model dropdowns** list every model the account can actually use, grouped by family (GPT-6, 5.x, o-series, 4.1, 4o…) with a relative cost ($ … $$$$$) and a one-line note; models marked *(no reasoning)* — 4.1, 4o, `-chat-latest` — are faster/cheaper and ignore the effort setting. Three slots: **Primary** (chat, writing, investigation), **Fast** (background summaries, import triage, titles — pick something cheap), **Embedding** (semantic search; changing it re-embeds the project). Plus default reasoning effort and *Refresh list*. In any chat, the model and effort for the *next message* can be changed under the message box without touching Settings.
- **Editor**: font, size, line height, column width, autosave delay, spellcheck; live preview.
- **Theme**: the maroon accent colour (everything derived updates live).
- **System tools**: detected programs, versions, what they enable, install hints; **Rescan**.
- **ChatGPT (MCP)**: enable Inkwell's private connector for ChatGPT (§15).
- **Files & safety**: default projects folder; reconcile interval (how often the folder is rescanned for outside changes, default 30 s); **automatic backups** (interval, daily/weekly retention, *Back up now*, list of bundles); which folders are essential vs. safe to delete.
- Settings **save automatically** about a second after any change (status text at the bottom; *Save now* forces it). They live in `~/.config/inkwell/config.yaml`.

---

## 15. Using Inkwell from ChatGPT (MCP connector)

Inkwell can act as a private "connector" so ChatGPT itself can work on the open project — the same tools the built-in AI uses, including writing — on your ChatGPT subscription rather than the API key.

**The permanent link.** Inkwell's MCP service can be exposed over the public internet through **Tailscale Funnel**, which gives a stable address: `https://<your-host>.ts.net/mcp/<token>` (the token is the secret in Settings → ChatGPT → Generate token). This survives reboots and Inkwell restarts — the address never changes. ChatGPT can only reach it while Inkwell's MCP server is running and the laptop is online. The old Cloudflare script (`~/Documents/Novels/chatgpt-tunnel.sh`) still works as a backup but gives a new random URL each time.

Setup, once:
1. Inkwell → Settings → ChatGPT: *Enable MCP server* on, *Expose write tools* on, **Generate token** (it is saved, not shown again — regenerating invalidates the old link).
2. ChatGPT (web) → Settings → **Apps** → *Advanced settings* → **Developer mode** on → **Create** app: Name `Inkwell`, Server URL = the permanent link above, Authentication = **No authentication** (the secret is in the link).
3. In a chat: enable the Inkwell app, then ask about your book.

ChatGPT sees 22 tools: search/read/list/entity lookups, mentions, timeline, decisions, conversation recall, revision history, manuscript comparison — plus write tools (create, edit, rename, revert, record decisions, inbox items). Writes follow the same direct/propose policy as the built-in AI.

**Gotchas:** ChatGPT snapshots the tool list when the app is created — if new tools appear later, delete and recreate the app to rediscover them. Do not create two apps with the same URL (it fails silently — delete the old first or regenerate the token).

---

## 16. What's on disk (for when the author looks in a terminal)

```
~/Documents/Novels/Uranus System/
├── inkwell.yaml                      project manifest (id, title, author, current book)
├── ai-instructions.md                sent with every AI request
├── books/the-amber-ledger/
│   ├── book.yaml                     title, status, which version is current
│   ├── manuscripts/imported/         a manuscript version
│   │   ├── manuscript.yaml           chapter order (by id)
│   │   ├── 00-the-blowout-debt.md    one chapter per file
│   │   └── 01-ledger-amber.md
│   └── outlines/                     book-specific outlines
├── outlines/                         project-wide outlines (chapter plans, arcs)
├── bible/{characters,locations,technology,world,factions}/*.md
├── timeline/events/*.md
├── decisions/*.md
├── notes/  research/  scratchpad/inbox/  attachments/
├── conversations/*.md                AI transcripts
├── publishing/presets/*.yaml         export presets (+ front-matter.md / back-matter.md)
├── imports/*-manifest.yaml           what each import did
├── exports/                          generated books (git-ignored)
├── .inkwell/trash/                   deleted files
└── .git/                             every save, with who made it
```
Everything in `~/.cache/inkwell/` (search index, embeddings, job queue) can be deleted; it rebuilds on the next open. Copy the project folder anywhere and *Open Project* there — everything durable comes with it.

A chapter file looks like:
```
---
id: ch_01M3N9NSH88FXXGXPE5HS09F7S
type: chapter
title: Ledger Amber
number: 1
status: draft
---

The ledger was still amber when the alarm chimed for review.

***

Lira Kess met her at the Ring 1 conference hatch.
```

---

## 17. Everyday workflows

**Start a writing session.** Open Inkwell (browser at `http://127.0.0.1:4747`). Dashboard → click the chapter → write. Autosave handles the rest.

**Ask about your own book.** AI Chat → new conversation → ask in plain language. Watch the steps; open *sources* to see what it read.

**Get feedback on a scene.** Select it → *Ask about this* or *Check continuity*.

**Have the AI draft.** With the chapter open: `Ctrl+J`, "Write the next scene where…". Or ⋯ → *Continue from cursor with AI*. Review the proposal diff; *Edit before accepting* if it's 80% there; Accept.

**Fix a character's voice.** Select the dialogue → "This doesn't sound like Kade — fix it without changing what happens." The AI pulls Kade's actual lines from the manuscript first.

**Make a decision stick.** In chat: "OK, decided: the carriers stay crewed." → the AI records it in Decisions (accepted). Later questions rank it above brainstorming.

**Promote imported world material to canon.** Characters (or any bible view) → select → **Canon**. Or in the editor status bar. Until then it ranks as notes.

**Start a restructure safely.** Versions → *Duplicate* → name it → *Make current*. Work in the copy; v1 stays intact; *Compare* any time.

**Capture an idea from the road.** Later, at the desk: Inbox → paste → Capture. When several pile up: *Triage with AI* → approve what it proposes. (With the ChatGPT connector, ChatGPT can drop items into the Inbox directly.)

**Export a reading copy.** Publishing → *Reading Copy (PDF)* → Export → Download.

**Recover something.** Editor 🕓 → pick the revision → Restore. Deleted file → Trash → Restore. Whole project → `git clone <backup>.bundle "My Novel"` from `~/.local/share/inkwell/backups/`.

---

## 18. Troubleshooting

| Symptom | Likely cause / fix |
|---|---|
| Blank page or "Inkwell could not start" | Reload once. If it persists, the server may be down: restart it (`npm run dev` in the app folder). Files are never affected. |
| A button does nothing, or a setting "doesn't stick" after a reload | The tab is probably running an older build of the page than the server is serving (happens after the app is updated). The page normally notices and reloads itself; if not, press **Ctrl+Shift+R** once. Settings shows *Inkwell build …* at the bottom so you can check. |
| Changed a model but it goes back to the old one | Both the Settings dropdown and the picker under the chat box save the Primary model immediately; if it reverts, the tab is running an old build — press **Ctrl+Shift+R** once and check *Inkwell build …* at the bottom of Settings. |
| AI says no key / won't answer | Settings → OpenAI shows whether the key was found. Key file: `~/.config/inkwell/secrets.env`, line `OPENAI_API_KEY=…`. Restart after adding. |
| "Model not available on this account" | Settings → OpenAI: change the model names to ones the account has. |
| AI answers seem to ignore a chapter/entry | Check bottom-left index status; check the document's tier (provisional = notes); check it's in the *current* manuscript version. |
| "This file changed on disk" banner | Expected when the same file was edited elsewhere. Choose Reload / Keep mine / merge. |
| Search finds exact words only | No OpenAI key → no semantic search. |
| Export greyed out | Missing program — Settings → System tools shows what to install. |
| Something looks wrong in the UI | Report the page and the exact message; every UI error is shown with its text. |

---

## 19. Glossary

- **Authority tier** — rank of a piece of information when the AI decides what is "true" (current manuscript › canon › accepted decision › outline › notes › conversation › historical › rejected).
- **Canon / Provisional** — bible-entry status: established fact vs. working idea.
- **Front matter / metadata** — the YAML block at the top of a document; collapsed to one line in the editor.
- **Manuscript version** — a deliberate full copy of a book's chapters (v1, v2…). One is *current*.
- **Proposal** — an AI-suggested change shown as a diff; nothing changes until accepted.
- **Revision** — an automatic save point in the project's history (git); every save by anyone.
- **Reconcile** — Inkwell noticing changes made to the folder by other programs.
- **Index** — the disposable search database built from the project files.
- **Inbox** — the messy capture area for ideas; never canon; triaged by the AI into proposals.
- **Outlines** — chapter/arc plans; ranked above notes but below canon.
- **MCP connector** — the private interface that lets ChatGPT work with the open project over a permanent Tailscale Funnel link.
- **Write mode** — whether AI edits apply immediately (direct) or arrive as diffs to approve (propose); set per-section in Settings.
