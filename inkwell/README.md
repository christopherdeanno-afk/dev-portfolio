# Inkwell

A local-first novel development environment with an AI collaborator that knows
the whole project. Linux, single user, browser UI served by a local server.
The project directory on disk **is** the novel — Markdown + YAML, git history,
no lock-in. Everything else (search index, embeddings, summaries) is derived
and rebuildable.

Architecture and decisions: [`docs/`](docs/00-overview-and-decisions.md).

## Run

Requires Node ≥ 22.14 (Node 24 LTS recommended; `.nvmrc` provided) and `git`.
Optional, for import/publishing: `pandoc`, `texlive-xetex`, `libreoffice`,
`calibre`, `epubcheck`, `poppler-utils`.

```bash
nvm use                      # Node 24
npm install
npm run build --workspace=apps/web   # builds the UI into apps/web/dist
npm run dev                  # starts the server on http://127.0.0.1:4747 and opens a browser
```

After rebuilding the UI the running server serves the new files immediately;
open tabs detect the new build id (`/api/health`) and reload themselves once.

Development with hot reload for the UI:

```bash
INKWELL_DEV=1 npm run dev                    # server (allows the Vite origin)
npm run dev --workspace=apps/web             # Vite on http://localhost:5173 (proxies /api)
```

Tests (real temp projects, real git and SQLite; OpenAI is never called):

```bash
npm test
npm run typecheck
```

## OpenAI

Put the key in `~/.config/inkwell/secrets.env` (mode 600):

```
OPENAI_API_KEY=sk-...
```

or export `OPENAI_API_KEY`. Without a key: writing, search (lexical), history,
import and publishing all work; the AI and semantic search are off.

Models are chosen in Settings → OpenAI from dropdowns populated by the
account's live model list (grouped by family, with relative cost and a note);
defaults are `gpt-6-astra` for chat/writing, `gpt-6-luna` for background
classification and summaries, `text-embedding-3-large` at 1536 dims. The
agent adapts the request to the model (no `reasoning` parameter for 4.1/4o/
`-chat-latest`; effort clamped to what the model accepts), so any listed model
works. Each chat message can override the model and effort. Settings
auto-save to `~/.config/inkwell/config.yaml`.

## Where things live

| What | Where | Delete it? |
|---|---|---|
| Your projects | `~/Documents/Novels/<Project>/` (configurable) | **Never** — this is the novel |
| Config, secrets | `~/.config/inkwell/` | Keep |
| Registry of known projects, backups (git bundles) | `~/.local/share/inkwell/` | Keep |
| Search index, embeddings, job queue | `~/.cache/inkwell/projects/<id>/` | Safe; rebuilt on next open |
| Logs | `~/.local/state/inkwell/logs/` | Safe |

A project is portable: copy the directory anywhere, *Open Project* there.

## Project layout (short version)

```
inkwell.yaml                 project manifest
ai-instructions.md           standing instructions sent with every AI request
books/<book>/manuscripts/<version>/NN-title.md     chapters (one file each, *** scene breaks)
bible/{characters,locations,technology,world,factions}/*.md
timeline/events/*.md   decisions/*.md   notes/   research/   scratchpad/inbox/
conversations/*.md           AI transcripts (Markdown, one message per ## heading)
publishing/presets/*.yaml    export presets     exports/   (derived, git-ignored)
.git/                        every save is a commit with actor provenance
```

Full schema: [`docs/01-project-layout-and-schemas.md`](docs/01-project-layout-and-schemas.md).

## ChatGPT (MCP)

Settings → ChatGPT enables a private MCP endpoint over the same tools the
built-in AI uses. See [`docs/08-mcp-chatgpt-integration.md`](docs/08-mcp-chatgpt-integration.md).

## Keyboard

`Ctrl+P` command palette · `Ctrl+K` search · `Ctrl+J` AI panel in the editor ·
`Ctrl+S` save · `Ctrl+F` find/replace · `Ctrl+Enter` scene break · `Esc` leave focus mode
