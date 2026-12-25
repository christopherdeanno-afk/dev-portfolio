import Database from 'better-sqlite3';
import { createHash } from 'node:crypto';
import { AUDITED_CHANGES_ONLY, AUDITED_FULL, MIGRATIONS, TEXT_INDEXED, type Migration } from './migrations.ts';
import type { Actor } from '../../shared/provenance.ts';

export type Sqlite = Database.Database;

export interface WriteOptions {
  reason?: string;
  requestId?: string;
}

/**
 * Thin wrapper around a better-sqlite3 handle. All mutations go through `write()`, which
 * attributes the change to an actor so the audit triggers can record who/what changed data.
 */
export class Db {
  readonly sql: Sqlite;
  private depth = 0;

  constructor(sql: Sqlite) {
    this.sql = sql;
  }

  write<T>(actor: Actor, fn: () => T, opts: WriteOptions = {}): T {
    if (this.depth > 0) return fn();
    const tx = this.sql.transaction(() => {
      this.sql
        .prepare('UPDATE audit_context SET actor = ?, request_id = ?, reason = ? WHERE id = 1')
        .run(actor, opts.requestId ?? null, opts.reason ?? null);
      this.depth++;
      try {
        return fn();
      } finally {
        this.depth--;
        this.sql.prepare(`UPDATE audit_context SET actor = 'unknown', request_id = NULL, reason = NULL WHERE id = 1`).run();
      }
    });
    return tx.immediate();
  }

  close() {
    this.sql.close();
  }
}

export interface OpenOptions {
  /** Called with the open handle before pending migrations are applied to an existing database. */
  beforeMigrate?: (sql: Sqlite, pending: Migration[]) => void;
  readonly?: boolean;
}

export function openDb(file: string, opts: OpenOptions = {}): Db {
  const sql = new Database(file, { readonly: opts.readonly ?? false });
  if (!opts.readonly) {
    sql.pragma('journal_mode = WAL');
    // FULL: a committed transaction survives power loss. Writes are infrequent; durability wins.
    sql.pragma('synchronous = FULL');
  }
  sql.pragma('foreign_keys = ON');
  sql.pragma('busy_timeout = 5000');
  if (!opts.readonly) {
    migrate(sql, opts.beforeMigrate);
    installDerivedTriggers(sql);
  }
  return new Db(sql);
}

const checksum = (m: Migration) => createHash('sha256').update(m.up.toString()).digest('hex').slice(0, 16);

export function migrate(sql: Sqlite, beforeMigrate?: OpenOptions['beforeMigrate']) {
  sql.exec(`CREATE TABLE IF NOT EXISTS schema_migration (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, checksum TEXT NOT NULL, applied_at TEXT NOT NULL) STRICT`);
  const applied = new Map(
    (sql.prepare('SELECT id, checksum FROM schema_migration').all() as { id: number; checksum: string }[]).map(
      (r) => [r.id, r.checksum],
    ),
  );
  const pending = MIGRATIONS.filter((m) => !applied.has(m.id)).sort((a, b) => a.id - b.id);
  if (pending.length === 0) return;
  if (applied.size > 0) beforeMigrate?.(sql, pending);
  for (const m of pending) {
    sql.transaction(() => {
      const hasCtx = () => !!sql.prepare(`SELECT 1 FROM sqlite_master WHERE name = 'audit_context'`).get();
      if (hasCtx()) sql.prepare(`UPDATE audit_context SET actor = 'migration' WHERE id = 1`).run();
      m.up(sql);
      if (hasCtx()) sql.prepare(`UPDATE audit_context SET actor = 'unknown' WHERE id = 1`).run();
      sql
        .prepare('INSERT INTO schema_migration (id, name, checksum, applied_at) VALUES (?, ?, ?, ?)')
        .run(m.id, m.name, checksum(m), new Date().toISOString());
    })();
  }
}

export const schemaVersion = (sql: Sqlite) =>
  (sql.prepare('SELECT max(id) v FROM schema_migration').get() as { v: number | null }).v ?? 0;

interface ColInfo {
  name: string;
  pk: number;
}

/**
 * (Re)generates audit and full-text triggers from the live schema so new columns added by later
 * migrations are always captured. Idempotent; runs at every startup.
 */
export function installDerivedTriggers(sql: Sqlite) {
  const existing = sql
    .prepare(`SELECT name FROM sqlite_master WHERE type = 'trigger' AND name LIKE 'zz\\_%' ESCAPE '\\'`)
    .all() as { name: string }[];
  const stmts: string[] = existing.map((t) => `DROP TRIGGER "${t.name}";`);

  const ctx = (col: string) => `(SELECT ${col} FROM audit_context WHERE id = 1)`;
  for (const table of [...AUDITED_FULL, ...AUDITED_CHANGES_ONLY]) {
    const cols = sql.prepare(`PRAGMA table_info("${table}")`).all() as ColInfo[];
    const pk = cols.find((c) => c.pk === 1)?.name ?? 'rowid';
    const obj = (ref: 'NEW' | 'OLD') => `json_object(${cols.map((c) => `'${c.name}', ${ref}."${c.name}"`).join(', ')})`;
    const ins = (action: string, before: string, after: string, ref: 'NEW' | 'OLD') =>
      `INSERT INTO audit_event (actor, request_id, reason, action, entity, entity_id, before, after)
       VALUES (${ctx('actor')}, ${ctx('request_id')}, ${ctx('reason')}, '${action}', '${table}', ${ref}."${pk}", ${before}, ${after});`;
    if (AUDITED_FULL.includes(table)) {
      stmts.push(`CREATE TRIGGER "zz_audit_${table}_ins" AFTER INSERT ON "${table}" BEGIN ${ins('insert', 'NULL', obj('NEW'), 'NEW')} END;`);
    }
    stmts.push(`CREATE TRIGGER "zz_audit_${table}_upd" AFTER UPDATE ON "${table}" BEGIN ${ins('update', obj('OLD'), obj('NEW'), 'NEW')} END;`);
    stmts.push(`CREATE TRIGGER "zz_audit_${table}_del" AFTER DELETE ON "${table}" BEGIN ${ins('delete', obj('OLD'), 'NULL', 'OLD')} END;`);
  }

  for (const [table, bodyExpr] of Object.entries(TEXT_INDEXED)) {
    const hasDeleted = (sql.prepare(`PRAGMA table_info("${table}")`).all() as ColInfo[]).some((c) => c.name === 'deleted_at');
    const live = hasDeleted ? `AND NEW.deleted_at IS NULL` : '';
    const add = `INSERT INTO text_fts (entity, entity_id, local_date, body)
      SELECT '${table}', NEW.id, NEW.local_date, b FROM (SELECT trim(coalesce(${bodyExpr}, '')) b) WHERE b <> '' ${live};`;
    const del = (ref: string) => `DELETE FROM text_fts WHERE entity = '${table}' AND entity_id = ${ref}.id;`;
    stmts.push(`CREATE TRIGGER "zz_fts_${table}_ins" AFTER INSERT ON "${table}" BEGIN ${add} END;`);
    stmts.push(`CREATE TRIGGER "zz_fts_${table}_upd" AFTER UPDATE ON "${table}" BEGIN ${del('OLD')} ${add} END;`);
    stmts.push(`CREATE TRIGGER "zz_fts_${table}_del" AFTER DELETE ON "${table}" BEGIN ${del('OLD')} END;`);
  }

  const foodRow = (idExpr: string) => `
    DELETE FROM food_fts WHERE food_id = ${idExpr};
    INSERT INTO food_fts (food_id, name, aliases)
      SELECT f.id, f.name || coalesce(' ' || f.brand, ''),
        coalesce((SELECT group_concat(a.phrase, ' | ') FROM food_alias a WHERE a.food_id = f.id AND a.deleted_at IS NULL), '')
      FROM food f WHERE f.id = ${idExpr};`;
  stmts.push(`CREATE TRIGGER "zz_ffts_food_ins" AFTER INSERT ON food BEGIN ${foodRow('NEW.id')} END;`);
  stmts.push(`CREATE TRIGGER "zz_ffts_food_upd" AFTER UPDATE OF name, brand ON food BEGIN ${foodRow('NEW.id')} END;`);
  stmts.push(`CREATE TRIGGER "zz_ffts_alias_ins" AFTER INSERT ON food_alias WHEN NEW.food_id IS NOT NULL BEGIN ${foodRow('NEW.food_id')} END;`);
  stmts.push(`CREATE TRIGGER "zz_ffts_alias_upd" AFTER UPDATE ON food_alias BEGIN ${foodRow('OLD.food_id')} ${foodRow('NEW.food_id')} END;`);

  sql.transaction(() => sql.exec(stmts.join('\n')))();
}

/** Rebuild lexical indexes from source tables (they are derived data). */
export function rebuildTextIndexes(sql: Sqlite) {
  sql.transaction(() => {
    sql.exec(`DELETE FROM text_fts; DELETE FROM food_fts;`);
    for (const [table, bodyExpr] of Object.entries(TEXT_INDEXED)) {
      const hasDeleted = (sql.prepare(`PRAGMA table_info("${table}")`).all() as ColInfo[]).some((c) => c.name === 'deleted_at');
      const expr = bodyExpr.replaceAll('NEW.', 't.');
      sql.exec(`INSERT INTO text_fts (entity, entity_id, local_date, body)
        SELECT '${table}', id, local_date, b FROM (SELECT t.id, t.local_date, trim(coalesce(${expr}, '')) b FROM "${table}" t
        ${hasDeleted ? 'WHERE t.deleted_at IS NULL' : ''}) WHERE b <> ''`);
    }
    sql.exec(`INSERT INTO food_fts (food_id, name, aliases)
      SELECT f.id, f.name || coalesce(' ' || f.brand, ''),
        coalesce((SELECT group_concat(a.phrase, ' | ') FROM food_alias a WHERE a.food_id = f.id AND a.deleted_at IS NULL), '')
      FROM food f`);
  })();
}
