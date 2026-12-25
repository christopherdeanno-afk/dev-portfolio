import { randomUUID } from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import Database from "better-sqlite3";

export type ProfileMap = Record<string, string>;

export type CoachLogInput = {
  logDate: string;
  weightLbs?: number | null;
  sleepHours?: number | null;
  workoutDone?: boolean;
  meals?: string;
  notes?: string;
};

export type CoachLogRecord = {
  id: number;
  logDate: string;
  weightLbs: number | null;
  sleepHours: number | null;
  workoutDone: boolean;
  meals: string;
  notes: string;
  createdAt: string;
};

export type ConversationRecord = {
  id: string;
  title: string;
  createdAt: string;
  updatedAt: string;
  messageCount: number;
  lastMessagePreview: string;
};

export type ChatMessageRecord = {
  id: number;
  conversationId: string;
  role: string;
  content: string;
  createdAt: string;
  turnIndex: number;
};

export type CoachMemoryStats = {
  conversationCount: number;
  totalMessageCount: number;
  currentConversationMessageCount: number;
  logCount: number;
};

export type ResearchChunkRow = {
  id: string;
  sourcePath: string;
  fileMtime: number;
  chunkIndex: number;
  startLine: number;
  endLine: number;
  content: string;
  embedding: number[];
};

export type AppBrainChunkRow = {
  id: string;
  sourcePath: string;
  fileMtime: number;
  chunkIndex: number;
  startLine: number;
  endLine: number;
  content: string;
  embedding: number[];
};

let db: Database.Database | null = null;

const LEGACY_CONVERSATION_ID = "legacy";

function dbPath(): string {
  const configured = process.env.COACH_DB_PATH;
  if (configured && configured.trim().length > 0) {
    return configured;
  }
  return path.join(process.cwd(), ".local", "coach.db");
}

function nowIso(): string {
  return new Date().toISOString();
}

function clipPreview(input: string, maxLen = 90): string {
  const normalized = input.replace(/\s+/g, " ").trim();
  if (normalized.length <= maxLen) {
    return normalized;
  }
  return `${normalized.slice(0, maxLen - 1)}…`;
}

function defaultConversationTitle(database: Database.Database): string {
  const row = database.prepare("SELECT COUNT(*) AS count FROM conversations").get() as { count: number };
  return `Conversation ${row.count + 1}`;
}

function ensureConversationRow(database: Database.Database, conversationId: string, title: string): void {
  const timestamp = nowIso();
  database
    .prepare(
      `INSERT INTO conversations (id, title, created_at, updated_at)
       VALUES (?, ?, ?, ?)
       ON CONFLICT(id)
       DO UPDATE SET title = COALESCE(conversations.title, excluded.title), updated_at = excluded.updated_at`
    )
    .run(conversationId, title, timestamp, timestamp);
}

function ensureSeedConversations(database: Database.Database): void {
  const hasMessages = (database.prepare("SELECT COUNT(*) AS count FROM chat_messages").get() as { count: number }).count > 0;
  if (hasMessages) {
    ensureConversationRow(database, LEGACY_CONVERSATION_ID, "Legacy Chat");

    database
      .prepare(
        `UPDATE chat_messages
         SET conversation_id = ?
         WHERE conversation_id IS NULL OR conversation_id = ''`
      )
      .run(LEGACY_CONVERSATION_ID);
  }

  const count = (database.prepare("SELECT COUNT(*) AS count FROM conversations").get() as { count: number }).count;
  if (count === 0) {
    const id = randomUUID();
    ensureConversationRow(database, id, "Conversation 1");
  }
}

function syncTurnIndexes(database: Database.Database): void {
  const rows = database
    .prepare(
      `SELECT id, conversation_id
       FROM chat_messages
       ORDER BY conversation_id ASC, id ASC`
    )
    .all() as Array<{ id: number; conversation_id: string }>;

  if (rows.length === 0) {
    return;
  }

  const update = database.prepare("UPDATE chat_messages SET turn_index = ? WHERE id = ?");

  let currentConversation = "";
  let idx = 0;
  const tx = database.transaction(() => {
    for (const row of rows) {
      if (row.conversation_id !== currentConversation) {
        currentConversation = row.conversation_id;
        idx = 1;
      } else {
        idx += 1;
      }
      update.run(idx, row.id);
    }
  });
  tx();
}

function initSchema(database: Database.Database): void {
  database.exec(`
    CREATE TABLE IF NOT EXISTS profile (
      key TEXT PRIMARY KEY,
      value TEXT NOT NULL,
      updated_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS coach_logs (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      log_date TEXT NOT NULL,
      weight_lbs REAL,
      sleep_hours REAL,
      workout_done INTEGER NOT NULL DEFAULT 0,
      meals TEXT NOT NULL DEFAULT '',
      notes TEXT NOT NULL DEFAULT '',
      created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS conversations (
      id TEXT PRIMARY KEY,
      title TEXT NOT NULL,
      created_at TEXT NOT NULL,
      updated_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS chat_messages (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      conversation_id TEXT NOT NULL DEFAULT '${LEGACY_CONVERSATION_ID}',
      role TEXT NOT NULL,
      content TEXT NOT NULL,
      turn_index INTEGER NOT NULL DEFAULT 0,
      created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS research_chunks (
      id TEXT PRIMARY KEY,
      source_path TEXT NOT NULL,
      file_mtime INTEGER NOT NULL,
      chunk_index INTEGER NOT NULL,
      start_line INTEGER NOT NULL DEFAULT 1,
      end_line INTEGER NOT NULL DEFAULT 1,
      content TEXT NOT NULL,
      embedding TEXT NOT NULL,
      created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS app_brain_chunks (
      id TEXT PRIMARY KEY,
      source_path TEXT NOT NULL,
      file_mtime INTEGER NOT NULL,
      chunk_index INTEGER NOT NULL,
      start_line INTEGER NOT NULL DEFAULT 1,
      end_line INTEGER NOT NULL DEFAULT 1,
      content TEXT NOT NULL,
      embedding TEXT NOT NULL,
      created_at TEXT NOT NULL
    );

    CREATE INDEX IF NOT EXISTS idx_research_source ON research_chunks(source_path);
    CREATE INDEX IF NOT EXISTS idx_app_brain_source ON app_brain_chunks(source_path);
    CREATE INDEX IF NOT EXISTS idx_app_brain_chunk ON app_brain_chunks(source_path, chunk_index);
    CREATE INDEX IF NOT EXISTS idx_logs_date ON coach_logs(log_date DESC);
    CREATE INDEX IF NOT EXISTS idx_conversations_updated ON conversations(updated_at DESC);
    CREATE INDEX IF NOT EXISTS idx_chat_created ON chat_messages(created_at DESC);
    CREATE INDEX IF NOT EXISTS idx_chat_conversation ON chat_messages(conversation_id, id);
    CREATE INDEX IF NOT EXISTS idx_chat_turn ON chat_messages(conversation_id, turn_index);
  `);

  const researchColumns = database
    .prepare("PRAGMA table_info(research_chunks)")
    .all() as Array<{ name: string }>;
  const researchColumnNames = new Set(researchColumns.map((column) => column.name));

  if (!researchColumnNames.has("start_line")) {
    database.exec("ALTER TABLE research_chunks ADD COLUMN start_line INTEGER NOT NULL DEFAULT 1;");
  }

  if (!researchColumnNames.has("end_line")) {
    database.exec("ALTER TABLE research_chunks ADD COLUMN end_line INTEGER NOT NULL DEFAULT 1;");
  }

  const chatColumns = database
    .prepare("PRAGMA table_info(chat_messages)")
    .all() as Array<{ name: string }>;
  const chatColumnNames = new Set(chatColumns.map((column) => column.name));

  if (!chatColumnNames.has("conversation_id")) {
    database.exec(`ALTER TABLE chat_messages ADD COLUMN conversation_id TEXT NOT NULL DEFAULT '${LEGACY_CONVERSATION_ID}';`);
  }

  if (!chatColumnNames.has("turn_index")) {
    database.exec("ALTER TABLE chat_messages ADD COLUMN turn_index INTEGER NOT NULL DEFAULT 0;");
  }

  ensureSeedConversations(database);
  syncTurnIndexes(database);
}

export function getDb(): Database.Database {
  if (db) {
    return db;
  }

  const fullPath = dbPath();
  fs.mkdirSync(path.dirname(fullPath), { recursive: true });

  db = new Database(fullPath);
  db.pragma("journal_mode = WAL");
  initSchema(db);
  return db;
}

export function getProfile(): ProfileMap {
  const rows = getDb()
    .prepare("SELECT key, value FROM profile ORDER BY key ASC")
    .all() as Array<{ key: string; value: string }>;

  const result: ProfileMap = {};
  for (const row of rows) {
    result[row.key] = row.value;
  }
  return result;
}

export function upsertProfile(values: ProfileMap): void {
  const statement = getDb().prepare(
    `INSERT INTO profile (key, value, updated_at)
     VALUES (@key, @value, @updatedAt)
     ON CONFLICT(key)
     DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at`
  );

  const trx = getDb().transaction((entries: Array<[string, string]>) => {
    for (const [key, value] of entries) {
      statement.run({ key, value, updatedAt: nowIso() });
    }
  });

  trx(Object.entries(values));
}

export function addCoachLog(input: CoachLogInput): void {
  getDb()
    .prepare(
      `INSERT INTO coach_logs
       (log_date, weight_lbs, sleep_hours, workout_done, meals, notes, created_at)
       VALUES
       (@logDate, @weightLbs, @sleepHours, @workoutDone, @meals, @notes, @createdAt)`
    )
    .run({
      logDate: input.logDate,
      weightLbs: input.weightLbs ?? null,
      sleepHours: input.sleepHours ?? null,
      workoutDone: input.workoutDone ? 1 : 0,
      meals: input.meals ?? "",
      notes: input.notes ?? "",
      createdAt: nowIso(),
    });
}

export function listCoachLogs(limit = 30): CoachLogRecord[] {
  const rows = getDb()
    .prepare(
      `SELECT id, log_date, weight_lbs, sleep_hours, workout_done, meals, notes, created_at
       FROM coach_logs
       ORDER BY log_date DESC, id DESC
       LIMIT ?`
    )
    .all(limit) as Array<{
    id: number;
    log_date: string;
    weight_lbs: number | null;
    sleep_hours: number | null;
    workout_done: number;
    meals: string;
    notes: string;
    created_at: string;
  }>;

  return rows.map((row) => ({
    id: row.id,
    logDate: row.log_date,
    weightLbs: row.weight_lbs,
    sleepHours: row.sleep_hours,
    workoutDone: row.workout_done === 1,
    meals: row.meals,
    notes: row.notes,
    createdAt: row.created_at,
  }));
}

function normalizeConversationRecord(row: {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
  message_count?: number;
  last_content?: string | null;
}): ConversationRecord {
  return {
    id: row.id,
    title: row.title,
    createdAt: row.created_at,
    updatedAt: row.updated_at,
    messageCount: row.message_count ?? 0,
    lastMessagePreview: clipPreview(row.last_content ?? ""),
  };
}

export function createConversation(title?: string): ConversationRecord {
  const database = getDb();
  const id = randomUUID();
  const timestamp = nowIso();
  const resolvedTitle = title?.trim() || defaultConversationTitle(database);

  database
    .prepare(
      `INSERT INTO conversations (id, title, created_at, updated_at)
       VALUES (?, ?, ?, ?)`
    )
    .run(id, resolvedTitle, timestamp, timestamp);

  return {
    id,
    title: resolvedTitle,
    createdAt: timestamp,
    updatedAt: timestamp,
    messageCount: 0,
    lastMessagePreview: "",
  };
}

export function getConversation(conversationId: string): ConversationRecord | null {
  const row = getDb()
    .prepare(
      `SELECT c.id, c.title, c.created_at, c.updated_at,
              COALESCE(stats.message_count, 0) AS message_count,
              last.content AS last_content
       FROM conversations c
       LEFT JOIN (
         SELECT conversation_id, COUNT(*) AS message_count, MAX(id) AS last_id
         FROM chat_messages
         GROUP BY conversation_id
       ) stats ON stats.conversation_id = c.id
       LEFT JOIN chat_messages last ON last.id = stats.last_id
       WHERE c.id = ?`
    )
    .get(conversationId) as
    | {
        id: string;
        title: string;
        created_at: string;
        updated_at: string;
        message_count: number;
        last_content: string | null;
      }
    | undefined;

  if (!row) {
    return null;
  }
  return normalizeConversationRecord(row);
}

export function ensureConversation(conversationId: string): ConversationRecord {
  const existing = getConversation(conversationId);
  if (existing) {
    return existing;
  }

  const now = nowIso();
  const fallbackTitle = defaultConversationTitle(getDb());
  getDb()
    .prepare(
      `INSERT INTO conversations (id, title, created_at, updated_at)
       VALUES (?, ?, ?, ?)`
    )
    .run(conversationId, fallbackTitle, now, now);

  return {
    id: conversationId,
    title: fallbackTitle,
    createdAt: now,
    updatedAt: now,
    messageCount: 0,
    lastMessagePreview: "",
  };
}

export function listConversations(limit = 50): ConversationRecord[] {
  const rows = getDb()
    .prepare(
      `SELECT c.id, c.title, c.created_at, c.updated_at,
              COALESCE(stats.message_count, 0) AS message_count,
              last.content AS last_content
       FROM conversations c
       LEFT JOIN (
         SELECT conversation_id, COUNT(*) AS message_count, MAX(id) AS last_id
         FROM chat_messages
         GROUP BY conversation_id
       ) stats ON stats.conversation_id = c.id
       LEFT JOIN chat_messages last ON last.id = stats.last_id
       ORDER BY c.updated_at DESC, c.created_at DESC
       LIMIT ?`
    )
    .all(limit) as Array<{
    id: string;
    title: string;
    created_at: string;
    updated_at: string;
    message_count: number;
    last_content: string | null;
  }>;

  return rows.map(normalizeConversationRecord);
}

export function getOrCreatePrimaryConversation(): ConversationRecord {
  const first = listConversations(1)[0];
  if (first) {
    return first;
  }
  return createConversation();
}

function maybeRetitleConversation(conversationId: string, role: string, content: string, turnIndex: number): void {
  if (role !== "user" || turnIndex > 2) {
    return;
  }

  const row = getDb()
    .prepare("SELECT title FROM conversations WHERE id = ?")
    .get(conversationId) as { title: string } | undefined;

  if (!row) {
    return;
  }

  if (!/^Conversation\s+\d+$/i.test(row.title) && row.title !== "Legacy Chat") {
    return;
  }

  const words = content
    .replace(/\s+/g, " ")
    .trim()
    .split(" ")
    .slice(0, 6);
  if (words.length === 0) {
    return;
  }

  const title = clipPreview(words.join(" "), 55);
  getDb().prepare("UPDATE conversations SET title = ?, updated_at = ? WHERE id = ?").run(title, nowIso(), conversationId);
}

export function addChatMessage(args: { conversationId: string; role: string; content: string }): ChatMessageRecord {
  const database = getDb();
  const conversation = ensureConversation(args.conversationId);
  const content = args.content.trim();

  if (!content) {
    throw new Error("Chat message content cannot be empty.");
  }

  const nextTurn =
    ((database
      .prepare("SELECT COALESCE(MAX(turn_index), 0) AS max_turn FROM chat_messages WHERE conversation_id = ?")
      .get(conversation.id) as { max_turn: number }).max_turn || 0) + 1;
  const createdAt = nowIso();

  const result = database
    .prepare(
      `INSERT INTO chat_messages
       (conversation_id, role, content, turn_index, created_at)
       VALUES
       (?, ?, ?, ?, ?)`
    )
    .run(conversation.id, args.role, content, nextTurn, createdAt);

  database
    .prepare("UPDATE conversations SET updated_at = ? WHERE id = ?")
    .run(createdAt, conversation.id);

  maybeRetitleConversation(conversation.id, args.role, content, nextTurn);

  return {
    id: Number(result.lastInsertRowid),
    conversationId: conversation.id,
    role: args.role,
    content,
    turnIndex: nextTurn,
    createdAt,
  };
}

export function listConversationMessages(conversationId: string, limit = 250): ChatMessageRecord[] {
  ensureConversation(conversationId);

  const rows = getDb()
    .prepare(
      `SELECT id, conversation_id, role, content, turn_index, created_at
       FROM chat_messages
       WHERE conversation_id = ?
       ORDER BY id DESC
       LIMIT ?`
    )
    .all(conversationId, limit) as Array<{
    id: number;
    conversation_id: string;
    role: string;
    content: string;
    turn_index: number;
    created_at: string;
  }>;

  return rows.reverse().map((row) => ({
    id: row.id,
    conversationId: row.conversation_id,
    role: row.role,
    content: row.content,
    turnIndex: row.turn_index,
    createdAt: row.created_at,
  }));
}

export function listRecentChatMessages(limit = 12, conversationId?: string): ChatMessageRecord[] {
  if (conversationId) {
    return listConversationMessages(conversationId, limit).slice(-limit);
  }

  const rows = getDb()
    .prepare(
      `SELECT id, conversation_id, role, content, turn_index, created_at
       FROM chat_messages
       ORDER BY id DESC
       LIMIT ?`
    )
    .all(limit) as Array<{
    id: number;
    conversation_id: string;
    role: string;
    content: string;
    turn_index: number;
    created_at: string;
  }>;

  return rows.reverse().map((row) => ({
    id: row.id,
    conversationId: row.conversation_id,
    role: row.role,
    content: row.content,
    turnIndex: row.turn_index,
    createdAt: row.created_at,
  }));
}

export function listRecentMessagesExcludingConversation(conversationId: string, limit = 8): ChatMessageRecord[] {
  const rows = getDb()
    .prepare(
      `SELECT id, conversation_id, role, content, turn_index, created_at
       FROM chat_messages
       WHERE conversation_id != ?
       ORDER BY id DESC
       LIMIT ?`
    )
    .all(conversationId, limit) as Array<{
    id: number;
    conversation_id: string;
    role: string;
    content: string;
    turn_index: number;
    created_at: string;
  }>;

  return rows.reverse().map((row) => ({
    id: row.id,
    conversationId: row.conversation_id,
    role: row.role,
    content: row.content,
    turnIndex: row.turn_index,
    createdAt: row.created_at,
  }));
}

export function coachMemoryStats(conversationId: string): CoachMemoryStats {
  const conversationRow = getDb()
    .prepare("SELECT COUNT(*) AS count FROM conversations")
    .get() as { count: number };
  const totalMessageRow = getDb()
    .prepare("SELECT COUNT(*) AS count FROM chat_messages")
    .get() as { count: number };
  const currentConversationRow = getDb()
    .prepare("SELECT COUNT(*) AS count FROM chat_messages WHERE conversation_id = ?")
    .get(conversationId) as { count: number };
  const logRow = getDb()
    .prepare("SELECT COUNT(*) AS count FROM coach_logs")
    .get() as { count: number };

  return {
    conversationCount: conversationRow.count,
    totalMessageCount: totalMessageRow.count,
    currentConversationMessageCount: currentConversationRow.count,
    logCount: logRow.count,
  };
}

export function removeChunksForSource(sourcePath: string): void {
  getDb().prepare("DELETE FROM research_chunks WHERE source_path = ?").run(sourcePath);
}

export function hasSourceAtMtime(sourcePath: string, fileMtime: number): boolean {
  const row = getDb()
    .prepare(
      `SELECT COUNT(*) AS count
       FROM research_chunks
       WHERE source_path = ? AND file_mtime = ?`
    )
    .get(sourcePath, fileMtime) as { count: number };

  return row.count > 0;
}

export function insertChunks(rows: ResearchChunkRow[]): void {
  if (rows.length === 0) {
    return;
  }

  const statement = getDb().prepare(
    `INSERT INTO research_chunks
      (id, source_path, file_mtime, chunk_index, start_line, end_line, content, embedding, created_at)
     VALUES
      (@id, @sourcePath, @fileMtime, @chunkIndex, @startLine, @endLine, @content, @embedding, @createdAt)`
  );

  const trx = getDb().transaction((batch: ResearchChunkRow[]) => {
    const createdAt = nowIso();
    for (const row of batch) {
      statement.run({
        id: row.id,
        sourcePath: row.sourcePath,
        fileMtime: row.fileMtime,
        chunkIndex: row.chunkIndex,
        startLine: row.startLine,
        endLine: row.endLine,
        content: row.content,
        embedding: JSON.stringify(row.embedding),
        createdAt,
      });
    }
  });

  trx(rows);
}

export type StoredChunk = {
  id: string;
  sourcePath: string;
  startLine: number;
  endLine: number;
  content: string;
  embedding: number[];
};

export function listAllChunks(): StoredChunk[] {
  const rows = getDb()
    .prepare(
      `SELECT id, source_path, start_line, end_line, content, embedding
       FROM research_chunks`
    )
    .all() as Array<{
    id: string;
    source_path: string;
    start_line: number;
    end_line: number;
    content: string;
    embedding: string;
  }>;

  return rows.map((row) => ({
    id: row.id,
    sourcePath: row.source_path,
    startLine: row.start_line,
    endLine: row.end_line,
    content: row.content,
    embedding: JSON.parse(row.embedding) as number[],
  }));
}

export function researchStats(): { chunkCount: number; sourceCount: number } {
  const chunkRow = getDb()
    .prepare("SELECT COUNT(*) AS count FROM research_chunks")
    .get() as { count: number };
  const sourceRow = getDb()
    .prepare("SELECT COUNT(DISTINCT source_path) AS count FROM research_chunks")
    .get() as { count: number };

  return {
    chunkCount: chunkRow.count,
    sourceCount: sourceRow.count,
  };
}

export function clearAppBrainIndex(): void {
  getDb().prepare("DELETE FROM app_brain_chunks").run();
}

export function insertAppBrainChunks(rows: AppBrainChunkRow[]): void {
  if (rows.length === 0) {
    return;
  }

  const statement = getDb().prepare(
    `INSERT INTO app_brain_chunks
      (id, source_path, file_mtime, chunk_index, start_line, end_line, content, embedding, created_at)
     VALUES
      (@id, @sourcePath, @fileMtime, @chunkIndex, @startLine, @endLine, @content, @embedding, @createdAt)`
  );

  const trx = getDb().transaction((batch: AppBrainChunkRow[]) => {
    const createdAt = nowIso();
    for (const row of batch) {
      statement.run({
        id: row.id,
        sourcePath: row.sourcePath,
        fileMtime: row.fileMtime,
        chunkIndex: row.chunkIndex,
        startLine: row.startLine,
        endLine: row.endLine,
        content: row.content,
        embedding: JSON.stringify(row.embedding),
        createdAt,
      });
    }
  });

  trx(rows);
}

export type StoredAppBrainChunk = {
  id: string;
  sourcePath: string;
  startLine: number;
  endLine: number;
  content: string;
  embedding: number[];
};

export function listAllAppBrainChunks(): StoredAppBrainChunk[] {
  const rows = getDb()
    .prepare(
      `SELECT id, source_path, start_line, end_line, content, embedding
       FROM app_brain_chunks`
    )
    .all() as Array<{
    id: string;
    source_path: string;
    start_line: number;
    end_line: number;
    content: string;
    embedding: string;
  }>;

  return rows.map((row) => ({
    id: row.id,
    sourcePath: row.source_path,
    startLine: row.start_line,
    endLine: row.end_line,
    content: row.content,
    embedding: JSON.parse(row.embedding) as number[],
  }));
}

export function appBrainStats(): { chunkCount: number; sourceCount: number } {
  const chunkRow = getDb()
    .prepare("SELECT COUNT(*) AS count FROM app_brain_chunks")
    .get() as { count: number };
  const sourceRow = getDb()
    .prepare("SELECT COUNT(DISTINCT source_path) AS count FROM app_brain_chunks")
    .get() as { count: number };

  return {
    chunkCount: chunkRow.count,
    sourceCount: sourceRow.count,
  };
}
