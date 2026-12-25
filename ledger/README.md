# Ledger

A local-first personal instrument for weight loss, nutrition, symptoms, and long-term health
records. It runs on this computer, and your iPhone can use it over home Wi-Fi.
No account, no cloud, and no AI is required.

## Daily use

Open **Today** and type into the box at the top, for example:

| You type | Ledger records |
|---|---|
| `291.4` / `291.4 this morning` / `w 289 pm` | a morning or evening weight |
| `4 eggs fried in 2 tbsp butter and 6 slices bacon` | a meal, using USDA foods with grams and calories calculated |
| `usual breakfast` | a saved meal ("Save as usual" on any meal) |
| `same breakfast as yesterday` | a copy of yesterday's breakfast |
| `tired 7`, `really tired, bloated`, `gout 6 in left big toe` | symptoms (0–10) |
| `haven't shit in two days` | constipation, plus the "2 days" kept as a reported fact |
| `bm type 4`, `pooped, strained` | a bowel movement |
| `4832 steps`, `slept 6 hours`, `mostly driving` | activity and daily context |
| `went off plan because nothing to eat at work` | an adherence label and the reasons |
| `note: …` | a free-text note |

Before anything is saved, Ledger shows what it understood. Items marked **assumed** or **check**
are worth a glance. When you confirm a food for a phrase like "bacon", Ledger remembers it and
uses it automatically next time.

**Ask** answers questions from your records without AI, for example "how much have I lost",
"calories last week", "what did I weigh 3 weeks ago", "last bowel movement", "show dermatitis
for the last month", or "find mentions of bloating". Each answer lists its evidence and caveats.

## Running it

Requires Node 24 (pinned in `.nvmrc`).

```bash
nvm use
npm install
npm run build          # build the web app once (and after updates)
npm start              # http://localhost:4310
```

The first time, go to Settings → *Foods* and import the USDA food database (about 17 MB
download, about a minute). Or run `npm run import:usda`.

Development mode, with hot reload on http://localhost:5173: `npm run dev`.

### Keep it running (so the iPhone always works)

To run it as a user service that starts at login:

```bash
mkdir -p ~/.config/systemd/user
cp deploy/ledger.service ~/.config/systemd/user/
# edit the WorkingDirectory and node path in the unit to match your install, then:
systemctl --user daemon-reload && systemctl --user enable --now ledger
loginctl enable-linger "$USER"     # optional: keep running when logged out
```

## iPhone

1. On the computer: Settings → *iPhone / other devices* → enable, then **Pair a phone**.
2. On the iPhone (same Wi-Fi): open Safari at the address shown and enter the 6-digit code.
3. Share → **Add to Home Screen**.

Devices must be paired. The computer can revoke a paired device at any time. Away from home,
use a private network such as Tailscale; do not expose the port to the internet.

## Research library & plan

Your research documents (Settings → *Research library & plan*, or
`npm run import:research -- <folder>`) are the foundation of the plan. "Healthy lipids" is the
foundational document. Originals are stored byte-exact. Re-importing a changed file creates a
new version, and the old one is kept. Documents are split into passages with exact character
offsets and indexed for search. Ask questions like "why are seed oils harmful?" and get
quoted answers.

The plan is **strict carnivore** (`src/server/plan/carnivore.ts`). Every rule cites exact
quotes, which are checked against the imported documents:
- animal foods only; no seed oils (incl. probable frying oil); no carbohydrate or sugar load;
- prioritize stearic, butyric and oleic acid, EPA and DHA;
- linoleic acid ≤ 2% of calories;
- olive oil and cocoa butter are your explicit exceptions;
- healing timeline (days 1–14, months 1–6, months 6–24+) and the 680-day linoleic acid
  half-life model.

Each day's foods are classified on/off plan with reasons. Foods the research doesn't cover
(e.g. coffee) are left for you to decide once; that decision is remembered.

## AI assistants (MCP)

Ledger exposes 75 tools (29 read, 46 write) over the Model Context Protocol, covering everything
the app does: reading days, trends, history search and questions; logging weights, meals,
symptoms, bowel movements, activity and labs; corrections, deletes and restores; foods, saved
meals, phases, settings, backups and export. Details are in Settings → *AI connections (MCP)*.

- **stdio** (local apps, OpenAI `tunnel-client`): `npm run mcp`. Set `LEDGER_MCP_SCOPE=read`
  for read-only access.
- **Streamable HTTP**: `POST http://127.0.0.1:4310/mcp` with `Authorization: Bearer <token>`.
  Tokens (read or read+write) are created in Settings. Only their hash is stored.
- **ChatGPT on the web**: use OpenAI's Secure MCP Tunnel (`tunnel-client` with the stdio
  command), so the server never becomes public. Write tools in ChatGPT need developer mode,
  which OpenAI currently offers on Business/Enterprise/Edu plans.

Everything an assistant writes is attributed to it. The audit actor is `mcp_client`, and
`source_type` is `assistant_relayed` (you said it), `cloud_model_extraction` (the assistant
inferred it), or `historical_self_report`. The request is stored verbatim in `raw_input`.
Assistants cannot change device access or manage tokens.

## Your data

Everything lives in `data/` — created automatically on first run and git-ignored (set
`LEDGER_DATA_DIR` to move it):

- `data/ledger.db`: the SQLite database.
- `data/blobs/`: original files such as lab reports, named by their SHA-256 hash.
- `data/backups/`: compressed backups, each checked with SQLite `integrity_check` when written.
  They run every 6 hours when data changed, and thin out to daily, weekly, then monthly.
  Settings can also mirror them to another drive.

Commands:

```bash
npm run backup                              # verified backup now
node src/server/cli/backup.ts --list
npm run export                              # portable zip: CSV + JSONL + schema + README
node src/server/cli/restore.ts data/backups/<file>.db.gz   # stop the server first
```

The export is designed to be read without this app. Its `README.md` explains every table,
field, unit, and provenance code.

### Principles the storage follows

- **Raw observations are never replaced by derived values.** What you entered (value + unit,
  the typed text) is stored as-is. Derived numbers such as trend weight, daily totals, and
  rates are recomputed from the raw records every time.
- **Every change is audited.** Database triggers write insert, update, and delete events, with
  before and after values, to `audit_event`. Corrections keep the original. Deletes are soft.
- **Provenance everywhere.** Each record has `source_type` and `evidence_level` (direct
  measurement, structured entry, wearable reading, deterministic parse, historical
  self-report, …) and links back to the text it came from.
- **Food nutrients are versioned.** Meal items pin the food revision they were calculated
  with, so changing a food never silently rewrites history.
- **Methods are documented and versioned.** See Settings → *Methods library* or
  `src/server/methods/registry.ts`.

## Architecture

TypeScript throughout. The server runs directly on Node 24's built-in type stripping, so it
has no build step.

```
src/shared/      types, units, provenance vocabulary, observation schemas (zod)
src/server/
  db/            SQLite connection, append-only migrations, generated audit/FTS triggers
  domain/        observations (generic), day records, phases, summaries, timeline
  nutrition/     USDA importer, foods/aliases/search, portions → grams, meals/templates
  methods/       methods library: weight trend, rate of change + CI, BMR priors, stats
  ask/           deterministic parser, interpreter (propose → confirm), Level-0 answers
  backup/        verified backups, retention, portable export
  app.ts         HTTP API (Fastify); auth.ts: device pairing
src/web/         React UI: Today, Ask, History, Trends, Settings
```

### Intelligence levels

- **Level 0, deterministic.** Implemented. Logging, parsing, food lookup, calculations,
  search, and answers.
- **Level 1, local model.** Not yet implemented. It will plug into `ask/interpret.ts` as a
  fallback extractor.
- **Level 2, cloud AI.** Not yet implemented. It will receive purpose-built evidence
  packages, never the whole database.

## Not built yet (planned, in order)

1. Personal expenditure model (intake + trend weight, adaptive, with uncertainty).
2. Statistical symptom/adherence analysis (lagged comparisons by phase, confounders).
3. Semantic (embedding) search over the research library, added alongside the existing keyword
   search, when OpenAI is configured.
4. Historical conversation import, hybrid retrieval (BM25 + embeddings + reranking).
5. Optional local model, then optional OpenAI integration with a model registry and cost display.
