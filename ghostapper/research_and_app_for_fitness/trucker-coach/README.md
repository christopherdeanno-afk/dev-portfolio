# Personal Trucker Coach (Local App)

This is a single-user, local-first AI coach that is intentionally aligned to your research corpus.

Core behavior:
- Uses your `.txt`/`.md` papers as primary doctrine via RAG.
- Defaults to your framework (seed-oil avoidance, carnivore-first, trucker constraints).
- Avoids drifting into generic mainstream guidance unless you explicitly ask.
- Stores profile + daily logs in local SQLite (`.local/coach.db`).

## 1) Setup

```bash
cd trucker-coach
cp .env.example .env.local
# edit .env.local and set OPENAI_API_KEY
npm install
```

## 2) Run

```bash
npm run dev
```

Open `http://localhost:3000`.

## 3) Your Papers

By default the app indexes `.txt` and `.md` files from the parent folder (`RESEARCH_DOCS_DIR=..`), which matches your current project layout.

Current expected location:
- `../diet bs.txt`
- `../fitnessAI one.txt`
- and other sibling research files

You can click `Reindex Papers` inside the app whenever files change.

## 4) What the App Includes

- `Today` tab: concrete action plan for meals, training, and shopping under your current constraints.
- `Chat` tab: conversational coach grounded in retrieved chunks from your corpus.
- `Conversations` pane: append-only threads, create new chats, reopen old chats.
- `Help Mode (App Brain)`: optional code/capability awareness mode that retrieves relevant app source snippets.
- `Reindex App Brain`: rebuilds code/docs index used for capability/manual questions.
- `Log` tab: daily tracking for weight, sleep, meals, workout, and notes.
- `Profile` panel: non-negotiables, equipment, schedule, and mission memory.
- `Model` selector: loads available OpenAI models and saves active model for both `Chat` and `Today`.

## 5) Tech Stack

- Next.js (App Router)
- Vercel AI SDK (`@ai-sdk/react` + `ai`)
- OpenAI model + embeddings
- Local SQLite (`better-sqlite3`) for memory and vector storage

## 6) Notes

- If `OPENAI_API_KEY` is missing, chat/plan/index endpoints will return a clear error.
- If a claim is not in your indexed corpus, the coach is instructed to say that directly.
- Retrieval now stores line ranges and prompts the model to cite source labels (`[S1]`, `[S2]`) tied to exact file line spans.
- `Today` plan endpoint returns a `Source catalog` appendix so you can audit what evidence was available for that plan.
- Chat now stores rolling local conversation memory in SQLite (`chat_messages`) and injects recent history into prompts.
- Prompt assembly now weights current conversation memory as high-priority and older conversations as background context.
- App Brain context is now injected into both Chat and Today prompts (`src/lib/app-brain.ts`) with:
  - keyword-routed app-map sections (manual/help behavior),
  - live local state (conversations/messages/logs/profile coverage/research counts/model),
  - explicit memory policy reminders (current thread high priority, historical background).
- Chat now supports Budget-Coach-style App Brain source retrieval:
  - code/docs chunks indexed from the app workspace via `src/lib/app-brain-rag.ts`,
  - explicit `Help Mode` toggle in chat UI,
  - `POST /api/app-brain` to reindex and `GET /api/app-brain` for index status.
- Active model is persisted in local profile storage as `active_model` and resolved server-side per request.
- If retrieval is sparse on a turn, the coach still returns a practical plan using your doctrine + saved context, and marks retrieval status in the source catalog.
