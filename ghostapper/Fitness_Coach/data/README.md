# Data Directory

This directory stores all runtime data for the Fitness Coach app.

## Structure

```
data/
├── db/                    # SQLite databases
│   ├── rag_index.sqlite   # Knowledge base embeddings
│   └── chat_memory.sqlite # Conversation history
└── logs/                  # Application logs
    └── app.log            # Main application log
```

## Databases

### `db/rag_index.sqlite`

**Purpose**: Stores embedded chunks from knowledge base

**Schema**:
```sql
CREATE TABLE chunks (
    id INTEGER PRIMARY KEY,
    path TEXT NOT NULL,
    chunk_index INTEGER NOT NULL,
    start_line INTEGER NOT NULL,
    end_line INTEGER NOT NULL,
    content TEXT NOT NULL,
    embedding TEXT NOT NULL  -- JSON array of floats
);

CREATE TABLE metadata (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
```

**Created by**: `./run.sh --index`

**Size**: ~50-100 MB (depends on knowledge base size)

---

### `db/chat_memory.sqlite`

**Purpose**: Stores conversation history

**Schema**:
```sql
CREATE TABLE chat_messages (
    id INTEGER PRIMARY KEY,
    role TEXT NOT NULL,        -- 'user' or 'assistant'
    content TEXT NOT NULL,
    embedding TEXT,            -- JSON array of floats (optional)
    created_at TEXT NOT NULL   -- ISO timestamp
);
```

**Created by**: First chat message

**Size**: Grows with usage (~1 KB per message)

---

## Logs

### `logs/app.log`

**Purpose**: Application logs

**Format**: `timestamp - logger - level - message`

**Example**:
```
2026-04-27 17:30:00 - app.agents.citation_gate - INFO - Citation gate passed. 3 citations, 5 chunks used
2026-04-27 17:30:15 - app.rag.retriever - INFO - Retrieved 8 chunks for query
```

**Rotation**: Manual (not automated yet)

---

## Maintenance

### Backup

```bash
# Backup databases
cp data/db/rag_index.sqlite data/db/rag_index.backup.sqlite
cp data/db/chat_memory.sqlite data/db/chat_memory.backup.sqlite
```

### Reset

```bash
# Clear RAG index (will need to reindex)
rm data/db/rag_index.sqlite

# Clear chat history
rm data/db/chat_memory.sqlite

# Clear logs
rm data/logs/app.log
```

### Inspect

```bash
# View RAG index stats
sqlite3 data/db/rag_index.sqlite "SELECT COUNT(*) FROM chunks;"
sqlite3 data/db/rag_index.sqlite "SELECT key, value FROM metadata;"

# View chat history
sqlite3 data/db/chat_memory.sqlite "SELECT COUNT(*) FROM chat_messages;"
sqlite3 data/db/chat_memory.sqlite "SELECT role, substr(content, 1, 50), created_at FROM chat_messages ORDER BY id DESC LIMIT 10;"

# View recent logs
tail -50 data/logs/app.log
```

---

## .gitignore

These files are excluded from git:
- `data/db/*.sqlite` (databases)
- `data/logs/*.log` (logs)

**Why**: Contains user data and can be regenerated

---

## Size Estimates

**After Indexing** (~1,500 chunks):
- `rag_index.sqlite`: ~80 MB
- `chat_memory.sqlite`: 0 KB (empty)
- Total: ~80 MB

**After 1 Month of Use** (~500 messages):
- `rag_index.sqlite`: ~80 MB (unchanged)
- `chat_memory.sqlite`: ~500 KB
- `app.log`: ~1 MB
- Total: ~81.5 MB

---

This directory is created automatically by the app on first run.
