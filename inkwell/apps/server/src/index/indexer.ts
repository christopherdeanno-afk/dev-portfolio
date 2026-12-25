import type Database from 'better-sqlite3';
import { AUTHORITY_TIERS, isBibleType, type AuthorityTier } from '@inkwell/shared';
import { hashBytes } from '../fs/atomic.js';
import type { ProjectFS } from '../fs/projectfs.js';
import { parseFrontMatter } from '../model/frontmatter.js';
import type { DocumentRecord, ProjectScan } from '../model/project.js';
import { parseTranscript } from '../conversations/transcript.js';
import type { FsStateEntry, FsStateStore } from '../watch/reconciler.js';
import { chunkMarkdown, extractFacts, tokenCount, type Chunk } from './chunker.js';
import { normalizeName, findMentions, type AliasTrie, buildAliasTrie } from './entities.js';

/** fs_state persisted in the index DB so reconciliation survives restarts. */
export class SqliteFsStateStore implements FsStateStore {
  constructor(private db: Database.Database) {}
  async all() {
    const rows = this.db.prepare('select path, size, mtime_ns as mtimeNs, revision, doc_id as docId from fs_state').all() as FsStateEntry[];
    return new Map(rows.map((r) => [r.path, { ...r, docId: r.docId ?? undefined }]));
  }
  async upsert(entries: FsStateEntry[]) {
    const stmt = this.db.prepare(
      'insert into fs_state(path, size, mtime_ns, revision, doc_id) values (?, ?, ?, ?, ?) on conflict(path) do update set size=excluded.size, mtime_ns=excluded.mtime_ns, revision=excluded.revision, doc_id=excluded.doc_id',
    );
    const tx = this.db.transaction((es: FsStateEntry[]) => {
      for (const e of es) stmt.run(e.path, e.size, e.mtimeNs, e.revision, e.docId ?? null);
    });
    tx(entries);
  }
  async remove(paths: string[]) {
    const stmt = this.db.prepare('delete from fs_state where path = ?');
    const tx = this.db.transaction((ps: string[]) => {
      for (const p of ps) stmt.run(p);
    });
    tx(paths);
  }
}

export interface IndexStats {
  documents: number;
  chunks: number;
  messages: number;
  entities: number;
  pendingEmbeddings: number;
}

export interface SyncResult {
  changedDocs: string[];
  removedDocs: string[];
  changedConversations: string[];
  durationMs: number;
}

/**
 * Keeps documents/chunks/FTS/entities/conversations in the index in step with
 * the project scan. Synchronous and fast (no network); embeddings and model
 * work are queued as jobs by the caller.
 */
export class Indexer {
  constructor(
    private db: Database.Database,
    private fs: ProjectFS,
  ) {}

  stats(): IndexStats {
    const one = (sql: string) => (this.db.prepare(sql).get() as { c: number }).c;
    return {
      documents: one('select count(*) c from documents'),
      chunks: one('select count(*) c from chunks'),
      messages: one('select count(*) c from messages'),
      entities: one('select count(*) c from entities'),
      pendingEmbeddings: one('select count(*) c from chunks where id not in (select chunk_id from chunk_vec)'),
    };
  }

  /** Bring the index in line with a scan. Only documents whose revision changed are re-chunked. */
  async sync(scan: ProjectScan): Promise<SyncResult> {
    const started = Date.now();
    const existing = new Map((this.db.prepare('select id, path, revision, indexed_revision as indexedRevision, is_current as isCurrent, tier from documents').all() as { id: string; path: string; revision: string; indexedRevision: string | null; isCurrent: number; tier: string }[]).map((r) => [r.id, r]));
    const seen = new Set<string>();
    const changedDocs: string[] = [];
    const changedConversations: string[] = [];

    // 1. upsert document rows (cheap) and detect which need re-chunking
    const upsert = this.db.prepare(`
      insert into documents(id, path, type, section, subsection, tier, status, book_id, manuscript_id, is_current, title, number, front_matter, revision, word_count, created)
      values (@id, @path, @type, @section, @subsection, @tier, @status, @bookId, @manuscriptId, @isCurrent, @title, @number, @frontMatter, @revision, @wordCount, @created)
      on conflict(id) do update set path=excluded.path, type=excluded.type, section=excluded.section, subsection=excluded.subsection, tier=excluded.tier, status=excluded.status,
        book_id=excluded.book_id, manuscript_id=excluded.manuscript_id, is_current=excluded.is_current, title=excluded.title, number=excluded.number, front_matter=excluded.front_matter,
        revision=excluded.revision, word_count=excluded.word_count, created=excluded.created
    `);
    const tierChanged: DocumentRecord[] = [];
    this.db.transaction(() => {
      for (const d of scan.documents) {
        seen.add(d.id);
        const prev = existing.get(d.id);
        upsert.run({
          id: d.id,
          path: d.path,
          type: d.type,
          section: d.section,
          subsection: d.subsection,
          tier: d.tier,
          status: d.status ?? null,
          bookId: d.bookId ?? null,
          manuscriptId: d.manuscriptId ?? null,
          isCurrent: d.isCurrentManuscript ? 1 : 0,
          title: d.title,
          number: d.number ?? null,
          frontMatter: JSON.stringify(d.frontMatter),
          revision: d.revision,
          wordCount: d.wordCount,
          created: typeof d.frontMatter['created'] === 'string' ? (d.frontMatter['created'] as string) : null,
        });
        if (!prev || prev.indexedRevision !== d.revision) changedDocs.push(d.id);
        else if (prev.tier !== d.tier || !!prev.isCurrent !== d.isCurrentManuscript) tierChanged.push(d);
      }
    })();

    // 2. remove vanished documents (cascades to chunks/mentions; fts + vec cleaned explicitly)
    const removedDocs = [...existing.values()].filter((r) => !seen.has(r.id)).map((r) => r.id);
    if (removedDocs.length) this.db.transaction(() => removedDocs.forEach((id) => this.removeDocument(id)))();

    // 3. tier-only changes: update vector metadata without re-embedding
    if (tierChanged.length) {
      const upd = this.db.prepare('update chunk_vec set tier_weight = ?, is_current = ? where doc_id = ?');
      this.db.transaction(() => {
        for (const d of tierChanged) upd.run(AUTHORITY_TIERS[d.tier], BigInt(d.isCurrentManuscript ? 1 : 0), d.id);
      })();
    }

    // 4. re-chunk changed documents
    for (const id of changedDocs) {
      const d = scan.documents.find((x) => x.id === id)!;
      if (d.type === 'conversation') {
        await this.indexConversation(d);
        changedConversations.push(d.id);
      } else await this.indexDocument(d);
    }

    // 5. entities: rebuild the alias trie if any bible entry changed, then refresh mentions for changed docs
    const bibleChanged = changedDocs.some((id) => {
      const d = scan.documents.find((x) => x.id === id);
      return d && (isBibleType(d.type) || d.type === 'event');
    });
    if (bibleChanged || removedDocs.length || (this.db.prepare('select count(*) c from entities').get() as { c: number }).c === 0) this.syncEntities(scan);
    const trie = this.aliasTrie();
    if (trie.size) {
      const targets = bibleChanged ? scan.documents.filter((d) => d.type !== 'conversation') : changedDocs.map((id) => scan.documents.find((x) => x.id === id)!).filter((d) => d && d.type !== 'conversation');
      this.db.transaction(() => {
        for (const d of targets) this.refreshMentions(d, trie);
      })();
    }

    return { changedDocs, removedDocs, changedConversations, durationMs: Date.now() - started };
  }

  // ---------- documents ----------

  private async indexDocument(d: DocumentRecord): Promise<void> {
    const { text } = await this.fs.readText(d.path);
    const parsed = parseFrontMatter(text);
    const bodyOffset = text.length - parsed.body.length;
    const chunks = d.type === 'chapter' ? chunkMarkdown(parsed.body, { title: d.title, scenes: true }) : chunkMarkdown(parsed.body, { title: d.title, scenes: false });
    if (!chunks.length && parsed.body.trim()) chunks.push({ ord: 0, sceneIndex: 0, headingPath: d.title, kind: 'prose', charStart: 0, charEnd: parsed.body.length, text: parsed.body, tokenCount: tokenCount(parsed.body) });
    if (!chunks.length) chunks.push({ ord: 0, sceneIndex: 0, headingPath: d.title, kind: 'meta', charStart: 0, charEnd: 0, text: d.title, tokenCount: tokenCount(d.title) });
    for (const c of chunks) {
      c.charStart += bodyOffset;
      c.charEnd += bodyOffset;
    }
    const facts = isBibleType(d.type) || d.type === 'note' ? extractFacts(parsed.body) : [];
    this.writeChunks(d, chunks, facts.map((f) => ({ ...f, charStart: f.charStart + bodyOffset, charEnd: f.charEnd + bodyOffset })));
  }

  private writeChunks(d: DocumentRecord, chunks: Chunk[], facts: { text: string; charStart: number; charEnd: number }[]): void {
    const oldIds = (this.db.prepare('select id, rowid from chunks where doc_id = ?').all(d.id) as { id: string; rowid: number }[]);
    const insChunk = this.db.prepare(
      'insert into chunks(id, doc_id, doc_revision, ord, scene_index, heading_path, kind, char_start, char_end, text, token_count, text_hash) values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
    );
    const insFts = this.db.prepare('insert into chunks_fts(rowid, text, heading_path, title) values (?, ?, ?, ?)');
    const insTri = this.db.prepare('insert into chunks_trigram(rowid, text) values (?, ?)');
    const delFts = this.db.prepare("insert into chunks_fts(chunks_fts, rowid, text, heading_path, title) values ('delete', ?, ?, ?, ?)");
    const delTri = this.db.prepare("insert into chunks_trigram(chunks_trigram, rowid, text) values ('delete', ?, ?)");
    const getOld = this.db.prepare('select rowid, text, heading_path, doc_id from chunks where id = ?');
    const delChunk = this.db.prepare('delete from chunks where id = ?');
    const delVec = this.db.prepare('delete from chunk_vec where chunk_id = ?');
    const delFacts = this.db.prepare('delete from facts where doc_id = ?');
    const insFact = this.db.prepare('insert into facts(id, entity_id, text, doc_id, doc_revision, chunk_id, tier, extracted_by) values (?, ?, ?, ?, ?, ?, ?, ?)');
    const entityForDoc = this.db.prepare('select id from entities where doc_id = ?').pluck();
    const mark = this.db.prepare('update documents set indexed_revision = ?, indexed_at = ? where id = ?');

    this.db.transaction(() => {
      // insert new chunks first (ids include the revision so old and new never collide)
      for (const c of chunks) {
        const id = `${d.id}:${d.revision.slice(0, 12)}:${c.ord}`;
        const info = insChunk.run(id, d.id, d.revision, c.ord, c.sceneIndex, c.headingPath, c.kind, c.charStart, c.charEnd, c.text, c.tokenCount, hashBytes(c.text));
        insFts.run(info.lastInsertRowid, c.text, c.headingPath, d.title);
        insTri.run(info.lastInsertRowid, c.text);
      }
      // then delete the previous revision's chunks
      for (const o of oldIds) {
        const row = getOld.get(o.id) as { rowid: number; text: string; heading_path: string } | undefined;
        if (row) {
          delFts.run(row.rowid, row.text, row.heading_path, d.title);
          delTri.run(row.rowid, row.text);
        }
        delVec.run(o.id);
        delChunk.run(o.id);
      }
      delFacts.run(d.id);
      const entityId = (entityForDoc.get(d.id) as string | undefined) ?? null;
      facts.forEach((f, i) => insFact.run(`${d.id}:fact:${i}`, entityId, f.text, d.id, d.revision, null, d.tier, 'facts-section'));
      mark.run(d.revision, new Date().toISOString(), d.id);
    })();
  }

  private removeDocument(id: string): void {
    const rows = this.db.prepare('select id, rowid, text, heading_path from chunks where doc_id = ?').all(id) as { id: string; rowid: number; text: string; heading_path: string }[];
    const title = (this.db.prepare('select title from documents where id = ?').pluck().get(id) as string | undefined) ?? '';
    const delFts = this.db.prepare("insert into chunks_fts(chunks_fts, rowid, text, heading_path, title) values ('delete', ?, ?, ?, ?)");
    const delTri = this.db.prepare("insert into chunks_trigram(chunks_trigram, rowid, text) values ('delete', ?, ?)");
    const delVec = this.db.prepare('delete from chunk_vec where chunk_id = ?');
    for (const r of rows) {
      delFts.run(r.rowid, r.text, r.heading_path, title);
      delTri.run(r.rowid, r.text);
      delVec.run(r.id);
    }
    // conversation messages
    const msgs = this.db.prepare('select m.rowid, m.text, c.title from messages m join conversations c on c.id = m.conv_id where m.conv_id = ?').all(id) as { rowid: number; text: string; title: string }[];
    const delMsgFts = this.db.prepare("insert into messages_fts(messages_fts, rowid, text, title) values ('delete', ?, ?, ?)");
    for (const m of msgs) delMsgFts.run(m.rowid, m.text, m.title);
    this.db.prepare('delete from conversations where id = ?').run(id);
    this.db.prepare('delete from documents where id = ?').run(id); // cascades chunks, mentions, facts, entities
  }

  // ---------- conversations ----------

  private async indexConversation(d: DocumentRecord): Promise<void> {
    const { text } = await this.fs.readText(d.path);
    const t = parseTranscript(text);
    const last = t.messages[t.messages.length - 1];
    const existingMsgs = new Map((this.db.prepare('select id, text_hash as hash, rowid from messages where conv_id = ?').all(d.id) as { id: string; hash: string; rowid: number }[]).map((m) => [m.id, m]));
    const upsertConv = this.db.prepare(`
      insert into conversations(id, path, title, created, updated, archived, message_count, forked_from, revision) values (?, ?, ?, ?, ?, ?, ?, ?, ?)
      on conflict(id) do update set path=excluded.path, title=excluded.title, created=excluded.created, updated=excluded.updated, archived=excluded.archived, message_count=excluded.message_count, forked_from=excluded.forked_from, revision=excluded.revision
    `);
    const insMsg = this.db.prepare('insert into messages(id, conv_id, ord, role, ts, text, text_hash, meta) values (?, ?, ?, ?, ?, ?, ?, ?)');
    const insMsgFts = this.db.prepare('insert into messages_fts(rowid, text, title) values (?, ?, ?)');
    const delMsgFts = this.db.prepare("insert into messages_fts(messages_fts, rowid, text, title) values ('delete', ?, ?, ?)");
    const delMsg = this.db.prepare('delete from messages where id = ?');
    const getMsg = this.db.prepare('select rowid, text from messages where id = ?');
    const updOrd = this.db.prepare('update messages set ord = ? where id = ?');
    const prevTitle = (this.db.prepare('select title from conversations where id = ?').pluck().get(d.id) as string | undefined) ?? d.title;
    const mark = this.db.prepare('update documents set indexed_revision = ?, indexed_at = ? where id = ?');

    // message chunks live in `chunks` with kind='message' so they share the vector table
    const insChunk = this.db.prepare(
      'insert into chunks(id, doc_id, doc_revision, ord, scene_index, heading_path, kind, char_start, char_end, text, token_count, text_hash) values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
    );
    const delChunk = this.db.prepare('delete from chunks where id = ?');
    const delVec = this.db.prepare('delete from chunk_vec where chunk_id = ?');
    const chunkExists = this.db.prepare('select 1 from chunks where id = ?').pluck();
    const insFts = this.db.prepare('insert into chunks_fts(rowid, text, heading_path, title) values (?, ?, ?, ?)');
    const delFts = this.db.prepare("insert into chunks_fts(chunks_fts, rowid, text, heading_path, title) values ('delete', ?, ?, ?, ?)");
    const getChunk = this.db.prepare('select rowid, text, heading_path from chunks where id = ?');
    const dropMsgChunk = (msgId: string) => {
      const c = getChunk.get(`msg:${msgId}`) as { rowid: number; text: string; heading_path: string } | undefined;
      if (c) delFts.run(c.rowid, c.text, c.heading_path, prevTitle);
      delVec.run(`msg:${msgId}`);
      delChunk.run(`msg:${msgId}`);
    };

    this.db.transaction(() => {
      upsertConv.run(d.id, d.path, d.title, t.frontMatter.created ?? null, last?.meta.ts ?? null, t.frontMatter.archived ? 1 : 0, t.messages.length, t.frontMatter.forkedFrom ? JSON.stringify(t.frontMatter.forkedFrom) : null, d.revision);
      const seen = new Set<string>();
      t.messages.forEach((m, i) => {
        seen.add(m.meta.id);
        const hash = hashBytes(m.text);
        const prev = existingMsgs.get(m.meta.id);
        if (prev && prev.hash === hash && prevTitle === d.title) {
          updOrd.run(i, m.meta.id);
          return;
        }
        if (prev) {
          const row = getMsg.get(m.meta.id) as { rowid: number; text: string };
          delMsgFts.run(row.rowid, row.text, prevTitle);
          delMsg.run(m.meta.id);
          dropMsgChunk(m.meta.id);
        }
        // a message id already indexed under another conversation (forks made before ids were regenerated) is skipped, not fatal
        if (this.db.prepare('select 1 from messages where id = ? and conv_id <> ?').get(m.meta.id, d.id)) return;
        const info = insMsg.run(m.meta.id, d.id, i, m.role, m.meta.ts, m.text, hash, JSON.stringify(m.meta));
        insMsgFts.run(info.lastInsertRowid, m.text, d.title);
        if (m.role !== 'system' && m.text.trim() && !chunkExists.get(`msg:${m.meta.id}`)) {
          const heading = `${d.title} › message ${i + 1}`;
          const ci = insChunk.run(`msg:${m.meta.id}`, d.id, d.revision, i, 0, heading, 'message', 0, m.text.length, m.text, tokenCount(m.text), hash);
          insFts.run(ci.lastInsertRowid, m.text, heading, d.title);
        }
      });
      for (const [id, prev] of existingMsgs) {
        if (seen.has(id)) continue;
        const row = getMsg.get(id) as { rowid: number; text: string } | undefined;
        if (row) delMsgFts.run(row.rowid, row.text, prevTitle);
        delMsg.run(id);
        dropMsgChunk(id);
        void prev;
      }
      mark.run(d.revision, new Date().toISOString(), d.id);
    })();
  }

  // ---------- entities ----------

  private syncEntities(scan: ProjectScan): void {
    const ins = this.db.prepare('insert into entities(id, kind, name, name_norm, doc_id, status, tier) values (?, ?, ?, ?, ?, ?, ?) on conflict(id) do update set kind=excluded.kind, name=excluded.name, name_norm=excluded.name_norm, doc_id=excluded.doc_id, status=excluded.status, tier=excluded.tier');
    const delAliases = this.db.prepare("delete from entity_aliases where entity_id = ? and source = 'frontmatter'");
    const insAlias = this.db.prepare("insert or ignore into entity_aliases(alias_norm, entity_id, source) values (?, ?, 'frontmatter')");
    const ids = new Set<string>();
    this.db.transaction(() => {
      for (const d of scan.documents) {
        if (!isBibleType(d.type)) continue;
        const name = (typeof d.frontMatter['name'] === 'string' && (d.frontMatter['name'] as string)) || d.title;
        ids.add(d.id);
        ins.run(d.id, d.type, name, normalizeName(name), d.id, d.status ?? null, d.tier);
        delAliases.run(d.id);
        insAlias.run(normalizeName(name), d.id);
        const aliases = Array.isArray(d.frontMatter['aliases']) ? (d.frontMatter['aliases'] as unknown[]).filter((a) => typeof a === 'string') : [];
        for (const a of aliases as string[]) if (a.trim()) insAlias.run(normalizeName(a), d.id);
        // first name / last name as weak aliases for characters (only when unambiguous, resolved at search time)
        if (d.type === 'character') {
          const parts = name.split(/\s+/).filter((p) => p.length > 2);
          if (parts.length > 1) for (const p of parts) insAlias.run(normalizeName(p), d.id);
        }
      }
      const stale = (this.db.prepare('select id from entities').pluck().all() as string[]).filter((id) => !ids.has(id));
      const del = this.db.prepare('delete from entities where id = ?');
      for (const id of stale) del.run(id);
    })();
  }

  aliasTrie(): AliasTrie {
    const rows = this.db.prepare('select alias_norm as alias, entity_id as entityId from entity_aliases').all() as { alias: string; entityId: string }[];
    return buildAliasTrie(rows);
  }

  private refreshMentions(d: DocumentRecord, trie: AliasTrie): void {
    const chunks = this.db.prepare('select id, text, kind from chunks where doc_id = ?').all(d.id) as { id: string; text: string; kind: string }[];
    this.db.prepare('delete from entity_mentions where doc_id = ?').run(d.id);
    const ins = this.db.prepare('insert or replace into entity_mentions(entity_id, chunk_id, doc_id, doc_revision, count, dialogue) values (?, ?, ?, ?, ?, ?)');
    for (const c of chunks) {
      const counts = findMentions(c.text, trie);
      for (const [entityId, n] of counts) ins.run(entityId, c.id, d.id, d.revision, n, c.kind === 'dialogue-heavy' ? 1 : 0);
    }
  }

  // ---------- helpers for other services ----------

  tierWeight(tier: AuthorityTier): number {
    return AUTHORITY_TIERS[tier];
  }

  /** Chunks that still need an embedding (or whose embedding belongs to an old revision). */
  chunksNeedingEmbedding(limit = 256): { id: string; text: string; textHash: string; docId: string; docRevision: string }[] {
    return this.db
      .prepare(
        `select c.id, c.text, c.text_hash as textHash, c.doc_id as docId, c.doc_revision as docRevision
         from chunks c left join chunk_vec v on v.chunk_id = c.id
         where v.chunk_id is null limit ?`,
      )
      .all(limit) as { id: string; text: string; textHash: string; docId: string; docRevision: string }[];
  }

  /** Drop all derived rows so a full rebuild can run (fs_state kept). */
  clearDerived(): void {
    this.db.exec(`
      delete from chunk_vec; delete from chunks; delete from chunks_fts; delete from chunks_trigram;
      delete from entity_mentions; delete from entity_aliases; delete from entities; delete from entity_candidates;
      delete from facts; delete from summaries; delete from messages; delete from messages_fts; delete from conversations; delete from documents;
    `);
  }
}
