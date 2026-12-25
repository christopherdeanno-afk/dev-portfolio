import { createHash } from 'node:crypto';
import type { Db } from '../db/connection.ts';
import type { Config } from '../config.ts';
import type { Actor } from '../../shared/provenance.ts';
import { uuidv7 } from '../../shared/ids.ts';
import { storeBlob } from '../blobs.ts';
import { insertRow, updateRow, getRow } from '../domain/observations.ts';
import { ValidationError, NotFoundError } from '../errors.ts';

export const CHUNKER_VERSION = 'md-sections-1.0.0';
const MAX_CHARS = 1600;
const OVERLAP_MAX = 450;

export type ResearchRole = 'foundational' | 'core' | 'context';

/** "healty lipids(4).txt" → "healty-lipids". Stable across re-downloads of the same file. */
export function docKeyFromFilename(name: string) {
  return name
    .toLowerCase()
    .replace(/\.(txt|md|markdown)$/i, '')
    .replace(/\s*\(\d+\)\s*$/, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-|-$/g, '');
}

/**
 * Display/index text. Removes chat-export artifacts but never alters the stored original:
 *   \uE200cite\uE202turn…\uE201                      → removed (opaque citation tokens)
 *   \uE200entity\uE202["type","Name","desc"]\uE201   → Name
 */
export function cleanText(s: string) {
  return s
    .replace(/\uE200entity\uE202?\[\s*"[^"]*"\s*,\s*"([^"]*)"(?:\s*,\s*"[^"]*")*\s*\]\uE201/g, '$1')
    .replace(/\s?\uE200cite[^\uE201]*\uE201/g, '')
    .replace(/[\uE200-\uE2FF]/g, '')
    .replace(/[ \t]+\n/g, '\n');
}

export function titleOf(text: string, fallback: string) {
  const m = text.match(/^\s*#\s+(.+)$/m);
  return (m ? cleanText(m[1]!) : fallback).trim().slice(0, 300);
}

export interface Chunk {
  seq: number;
  heading_path: string;
  char_start: number;
  char_end: number;
  text: string;
}

/**
 * Split by markdown headings; within a section, pack paragraphs (tables/lists kept whole) up to
 * MAX_CHARS. A short trailing paragraph is repeated at the start of the next chunk (overlap).
 * Offsets index into the original text so every passage cites its exact source location.
 */
export function chunkDocument(text: string): Chunk[] {
  const blocks: { start: number; end: number; heading?: { level: number; title: string } }[] = [];
  // Block split: headings, blank lines, each prose line (these exports use one line per paragraph),
  // with tables and bulleted lists kept together.
  const lines = text.split('\n');
  let blockStart = 0;
  let cursor = 0;
  let inTable = false;
  const flush = (end: number) => {
    if (text.slice(blockStart, end).trim()) blocks.push({ start: blockStart, end });
  };
  for (const line of lines) {
    const lineStart = cursor;
    const lineEnd = cursor + line.length;
    const isHeading = /^#{1,6}\s/.test(line);
    const isTable = /^\s*\|/.test(line);
    const isBlank = !line.trim();
    if (isHeading) {
      flush(lineStart);
      const level = line.match(/^#+/)![0].length;
      blocks.push({ start: lineStart, end: lineEnd, heading: { level, title: cleanText(line.replace(/^#+\s*/, '')).trim() } });
      blockStart = lineEnd + 1;
    } else if (isBlank) {
      flush(lineStart);
      blockStart = lineEnd + 1;
    } else if (isTable !== inTable && text.slice(blockStart, lineStart).trim()) {
      // Table starts or ends: keep tables as their own block.
      flush(lineStart);
      blockStart = lineStart;
    } else if (!isTable && !/^\s*([*-]|\d+\.)\s/.test(line) && lineStart > blockStart && !inTable) {
      // Each prose line is its own paragraph in these exports (no blank lines between them).
      flush(lineStart);
      blockStart = lineStart;
    }
    inTable = isTable;
    cursor = lineEnd + 1;
  }
  flush(text.length);

  const chunks: Chunk[] = [];
  const path: string[] = [];
  type Part = { start: number; end: number };
  let cur: { start: number; end: number; parts: Part[] } | null = null;
  const emit = () => {
    if (!cur) return;
    chunks.push({ seq: chunks.length, heading_path: path.join(' › '), char_start: cur.start, char_end: cur.end, text: text.slice(cur.start, cur.end) });
  };
  for (const b of blocks) {
    if (b.heading) {
      emit();
      cur = null;
      path.length = Math.max(0, b.heading.level - 1);
      path[b.heading.level - 1] = b.heading.title;
      continue;
    }
    if (cur && b.end - cur.start > MAX_CHARS) {
      const last: Part = cur.parts.at(-1)!;
      emit();
      const overlap: Part | null = last.end - last.start <= OVERLAP_MAX && cur.parts.length > 1 ? last : null;
      cur = overlap ? { start: overlap.start, end: b.end, parts: [overlap, b] } : { start: b.start, end: b.end, parts: [b] };
    } else if (cur) {
      cur.end = b.end;
      cur.parts.push(b);
    } else {
      cur = { start: b.start, end: b.end, parts: [b] };
    }
  }
  emit();
  return chunks;
}

const sha = (s: string | Buffer) => createHash('sha256').update(s).digest('hex');

export interface ImportResult {
  status: 'imported' | 'new_version' | 'unchanged';
  document: ResearchDocRow;
  chunks: number;
}

export interface ResearchDocRow {
  id: string; doc_key: string; version: number; title: string; filename: string | null; role: ResearchRole;
  blob_sha256: string; text_sha256: string; char_count: number; imported_at: string; superseded_at: string | null; archived_at: string | null; note: string | null;
}

export function defaultRole(key: string): ResearchRole {
  if (/lipid/.test(key)) return 'foundational';
  if (/econom/.test(key)) return 'context';
  return 'core';
}

/** Import a document (UTF-8 text/markdown). Byte-exact original kept as a blob. */
export function importResearch(db: Db, cfg: Config, input: { filename: string; data: Buffer; role?: ResearchRole; title?: string; note?: string }, actor: Actor = 'user'): ImportResult {
  if (!/\.(txt|md|markdown)$/i.test(input.filename)) throw new ValidationError('Only .txt and .md files are supported right now (PDF support is planned).');
  const text = input.data.toString('utf8');
  if (!text.trim()) throw new ValidationError('File is empty');
  const doc_key = docKeyFromFilename(input.filename);
  const textSha = sha(text);
  const latest = latestVersion(db, doc_key);
  if (latest && latest.text_sha256 === textSha) return { status: 'unchanged', document: latest, chunks: countChunks(db, latest.id) };
  const blob = storeBlob(db, cfg, input.data, { mime: /\.md$/i.test(input.filename) ? 'text/markdown' : 'text/plain', name: input.filename });
  const now = new Date().toISOString();
  const id = uuidv7();
  db.write(actor, () => {
    if (latest) updateRow(db, 'research_document', latest.id, { superseded_at: now }, actor, 'new version imported');
    insertRow(db, 'research_document', {
      id, doc_key, version: (latest?.version ?? 0) + 1, title: input.title ?? titleOf(text, input.filename), filename: input.filename,
      role: input.role ?? latest?.role ?? defaultRole(doc_key), blob_sha256: blob.sha256, text_sha256: textSha, char_count: text.length,
      note: input.note ?? null, imported_at: now, created_at: now, updated_at: now,
    });
    indexDocument(db, id, text);
  });
  return { status: latest ? 'new_version' : 'imported', document: getRow<ResearchDocRow>(db, 'research_document', id), chunks: countChunks(db, id) };
}

function indexDocument(db: Db, documentId: string, text: string) {
  const ins = db.sql.prepare(`INSERT INTO research_chunk (id, document_id, seq, heading_path, char_start, char_end, text, clean_text, chunker_version) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)`);
  const fts = db.sql.prepare(`INSERT INTO research_fts (chunk_id, heading, body) VALUES (?, ?, ?)`);
  for (const c of chunkDocument(text)) {
    const id = uuidv7();
    const clean = cleanText(c.text);
    ins.run(id, documentId, c.seq, c.heading_path, c.char_start, c.char_end, c.text, clean, CHUNKER_VERSION);
    fts.run(id, c.heading_path, clean);
  }
}

/** Chunks and the lexical index are derived; rebuild them from the stored originals. */
export function reindexResearch(db: Db, readOriginal: (blobSha: string) => Buffer) {
  db.write('system', () => {
    db.sql.exec('DELETE FROM research_fts; DELETE FROM research_chunk;');
    for (const d of db.sql.prepare('SELECT id, blob_sha256 FROM research_document').all() as { id: string; blob_sha256: string }[]) {
      indexDocument(db, d.id, readOriginal(d.blob_sha256).toString('utf8'));
    }
  });
}

const countChunks = (db: Db, id: string) => (db.sql.prepare('SELECT count(*) n FROM research_chunk WHERE document_id = ?').get(id) as { n: number }).n;

export function latestVersion(db: Db, docKey: string) {
  return db.sql.prepare('SELECT * FROM research_document WHERE doc_key = ? ORDER BY version DESC LIMIT 1').get(docKey) as ResearchDocRow | undefined;
}

export function listResearch(db: Db) {
  return db.sql
    .prepare(`SELECT d.*, (SELECT count(*) FROM research_chunk c WHERE c.document_id = d.id) AS chunks FROM research_document d
      WHERE d.superseded_at IS NULL AND d.archived_at IS NULL
      ORDER BY CASE d.role WHEN 'foundational' THEN 0 WHEN 'core' THEN 1 ELSE 2 END, d.title`)
    .all() as (ResearchDocRow & { chunks: number })[];
}

export function setResearchRole(db: Db, id: string, role: ResearchRole, actor: Actor = 'user') {
  if (!['foundational', 'core', 'context'].includes(role)) throw new ValidationError('invalid role');
  return updateRow(db, 'research_document', id, { role }, actor, 'role changed');
}

export function getResearchDocument(db: Db, id: string) {
  const d = getRow<ResearchDocRow>(db, 'research_document', id);
  const chunks = db.sql.prepare('SELECT id, seq, heading_path, char_start, char_end, clean_text FROM research_chunk WHERE document_id = ? ORDER BY seq').all(id);
  const versions = db.sql.prepare('SELECT id, version, imported_at, superseded_at FROM research_document WHERE doc_key = ? ORDER BY version').all(d.doc_key);
  return { ...d, chunks, versions };
}

export function getPassage(db: Db, chunkId: string) {
  const c = db.sql
    .prepare(`SELECT c.id, c.seq, c.heading_path, c.char_start, c.char_end, c.clean_text AS text, d.id AS document_id, d.title, d.doc_key, d.version, d.role
      FROM research_chunk c JOIN research_document d ON d.id = c.document_id WHERE c.id = ?`)
    .get(chunkId);
  if (!c) throw new NotFoundError('passage not found');
  return c;
}

const ROLE_BOOST: Record<ResearchRole, number> = { foundational: 2.5, core: 1, context: 0 };

export interface ResearchHit {
  chunk_id: string; document_id: string; title: string; doc_key: string; role: ResearchRole; heading_path: string;
  char_start: number; char_end: number; snippet: string; text: string; score: number;
}

/** BM25 over current document versions; the foundational document is ranked up. */
export function searchResearch(db: Db, query: string, limit = 8): ResearchHit[] {
  const terms = query.toLowerCase().replace(/[^\p{L}\p{N}\s-]/gu, ' ').split(/\s+/).filter((w) => w.length > 2 && !STOP.has(w));
  if (!terms.length) return [];
  const match = terms.map((t) => `"${t}"*`).join(' OR ');
  const rows = db.sql
    .prepare(`SELECT f.chunk_id, bm25(research_fts, 0, 2, 1) AS bm, snippet(research_fts, 2, '«', '»', '…', 24) AS snippet,
        c.document_id, c.heading_path, c.char_start, c.char_end, c.clean_text AS text, d.title, d.doc_key, d.role
      FROM research_fts f JOIN research_chunk c ON c.id = f.chunk_id JOIN research_document d ON d.id = c.document_id
      WHERE research_fts MATCH ? AND d.superseded_at IS NULL AND d.archived_at IS NULL
      ORDER BY bm LIMIT 60`)
    .all(match) as (Omit<ResearchHit, 'score'> & { bm: number })[];
  return rows
    .map(({ bm, ...r }) => {
      const lower = r.text.toLowerCase();
      const covered = terms.filter((t) => lower.includes(t)).length / terms.length;
      return { ...r, score: -bm + ROLE_BOOST[r.role] + covered * 4 };
    })
    .sort((a, b) => b.score - a.score)
    .slice(0, limit);
}

const STOP = new Set(['the', 'and', 'what', 'does', 'did', 'how', 'why', 'say', 'says', 'about', 'research', 'my', 'according', 'for', 'with', 'that', 'this', 'are', 'is', 'was', 'from', 'tell', 'me', 'should', 'can', 'i', 'eat']);

/** Locate an exact quote in the current version of a document (for verifiable citations). */
export function locateQuote(db: Db, docKey: string, quote: string) {
  const d = latestVersion(db, docKey);
  if (!d) return null;
  const norm = (s: string) => s.replace(/\s+/g, ' ').toLowerCase();
  const q = norm(quote);
  const chunks = db.sql.prepare('SELECT id, heading_path, char_start, clean_text FROM research_chunk WHERE document_id = ? ORDER BY seq').all(d.id) as { id: string; heading_path: string; char_start: number; clean_text: string }[];
  const hit = chunks.find((c) => norm(c.clean_text).includes(q));
  return hit ? { document_id: d.id, title: d.title, version: d.version, chunk_id: hit.id, heading_path: hit.heading_path } : null;
}
