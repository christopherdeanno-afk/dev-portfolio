import fs from 'node:fs';
import path from 'node:path';
import Database from 'better-sqlite3';
import * as sqliteVec from 'sqlite-vec';

export const INDEX_SCHEMA_VERSION = 1;

/**
 * Per-project derived database. Everything in here is rebuildable from the
 * project files; the schema is versioned and dropped/rebuilt on mismatch.
 */
export function openIndexDb(file: string, opts: { projectId: string; embeddingModel: string; embeddingDims: number }): Database.Database {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  let db = new Database(file);
  sqliteVec.load(db);
  db.pragma('journal_mode = WAL');
  db.pragma('synchronous = NORMAL');
  db.pragma('temp_store = MEMORY');
  db.pragma('foreign_keys = ON');

  const needsRebuild = (() => {
    try {
      const ok = db.pragma('integrity_check', { simple: true }) === 'ok';
      if (!ok) return 'integrity';
      const meta = Object.fromEntries((db.prepare('select key, value from meta').all() as { key: string; value: string }[]).map((r) => [r.key, r.value]));
      if (Number(meta['schema_version']) !== INDEX_SCHEMA_VERSION) return 'schema';
      if (meta['project_id'] !== opts.projectId) return 'project';
      if (meta['embedding_dims'] !== String(opts.embeddingDims)) return 'dims';
      return null;
    } catch {
      return 'missing';
    }
  })();

  if (needsRebuild) {
    db.close();
    for (const suffix of ['', '-wal', '-shm']) fs.rmSync(file + suffix, { force: true });
    db = new Database(file);
    sqliteVec.load(db);
    db.pragma('journal_mode = WAL');
    db.pragma('synchronous = NORMAL');
    db.pragma('foreign_keys = ON');
    createSchema(db, opts);
  }
  return db;
}

function createSchema(db: Database.Database, opts: { projectId: string; embeddingModel: string; embeddingDims: number }): void {
  db.exec(`
    create table meta (key text primary key, value text not null);

    create table fs_state (
      path text primary key, size integer not null, mtime_ns text not null, revision text not null, doc_id text
    );

    create table documents (
      id text primary key,
      path text not null unique,
      type text not null,
      section text not null,
      subsection text not null default '',
      tier text not null,
      status text,
      book_id text,
      manuscript_id text,
      is_current integer not null default 0,
      title text not null,
      number integer,
      front_matter text not null default '{}',
      revision text not null,
      word_count integer not null default 0,
      created text,
      indexed_revision text,
      indexed_at text
    );
    create index documents_type on documents(type);
    create index documents_section on documents(section);
    create index documents_manuscript on documents(manuscript_id);

    create table chunks (
      id text primary key,
      doc_id text not null references documents(id) on delete cascade,
      doc_revision text not null,
      ord integer not null,
      scene_index integer not null default 0,
      heading_path text not null default '',
      kind text not null default 'prose',
      char_start integer not null,
      char_end integer not null,
      text text not null,
      token_count integer not null default 0,
      text_hash text not null
    );
    create index chunks_doc on chunks(doc_id, ord);
    create index chunks_hash on chunks(text_hash);

    create virtual table chunks_fts using fts5(
      text, heading_path, title,
      content='', tokenize='unicode61 remove_diacritics 2'
    );
    create virtual table chunks_trigram using fts5(text, content='', tokenize='trigram');

    create virtual table chunk_vec using vec0(
      chunk_id text primary key,
      embedding float[${opts.embeddingDims}] distance_metric=cosine,
      tier_weight float,
      is_current integer,
      doc_type text,
      book_id text,
      manuscript_id text,
      +doc_id text,
      +doc_revision text
    );

    create table embedding_cache (
      text_hash text not null, model text not null, dims integer not null, vector blob not null,
      primary key (text_hash, model, dims)
    );

    create table entities (
      id text primary key,
      kind text not null,
      name text not null,
      name_norm text not null,
      doc_id text references documents(id) on delete cascade,
      status text,
      tier text not null
    );
    create index entities_norm on entities(name_norm);
    create table entity_aliases (
      alias_norm text not null, entity_id text not null references entities(id) on delete cascade, source text not null,
      primary key (alias_norm, entity_id)
    );
    create table entity_mentions (
      entity_id text not null references entities(id) on delete cascade,
      chunk_id text not null references chunks(id) on delete cascade,
      doc_id text not null,
      doc_revision text not null,
      count integer not null,
      dialogue integer not null default 0,
      primary key (entity_id, chunk_id)
    );
    create index mentions_doc on entity_mentions(doc_id);
    create table entity_candidates (
      name_norm text primary key, name text not null, kind_guess text, count integer not null, first_doc_id text
    );

    create table facts (
      id text primary key, entity_id text references entities(id) on delete cascade,
      text text not null, doc_id text not null, doc_revision text not null, chunk_id text, tier text not null, extracted_by text not null
    );

    create table summaries (
      target_kind text not null, target_id text not null, source_revision text not null, model text not null, text text not null, created text not null,
      primary key (target_kind, target_id)
    );

    create table conversations (
      id text primary key, path text not null, title text not null, created text, updated text, archived integer not null default 0,
      message_count integer not null default 0, forked_from text, revision text not null
    );
    create table messages (
      id text primary key, conv_id text not null references conversations(id) on delete cascade,
      ord integer not null, role text not null, ts text not null, text text not null, text_hash text not null, meta text not null default '{}'
    );
    create index messages_conv on messages(conv_id, ord);
    create virtual table messages_fts using fts5(text, title, content='', tokenize='unicode61 remove_diacritics 2');

    create table proposals (
      id text primary key, conv_id text, message_id text, path text not null, base_revision text not null,
      edits text not null, rationale text, state text not null, created text not null, resolved text, result_revision text, client text
    );

    create table retrieval_traces (
      id integer primary key autoincrement, conv_id text, message_id text, step integer not null, tool text not null,
      args text not null, result_summary text not null, ts text not null
    );

    create table jobs (
      id text primary key, kind text not null, key text not null, payload text not null default '{}', priority integer not null,
      state text not null default 'pending', attempts integer not null default 0, last_error text, run_after text, created text not null, updated text not null
    );
    create unique index jobs_kind_key on jobs(kind, key);
    create index jobs_state on jobs(state, priority, run_after);
  `);
  const ins = db.prepare('insert into meta(key, value) values (?, ?)');
  ins.run('schema_version', String(INDEX_SCHEMA_VERSION));
  ins.run('project_id', opts.projectId);
  ins.run('embedding_model', opts.embeddingModel);
  ins.run('embedding_dims', String(opts.embeddingDims));
  ins.run('created', new Date().toISOString());
}

/** Escape a string for use as an FTS5 phrase/term. */
export function ftsQuote(term: string): string {
  return `"${term.replace(/"/g, '""')}"`;
}
