import Database from 'better-sqlite3';
import { createHash } from 'node:crypto';
import { createReadStream, createWriteStream, existsSync, mkdirSync, readdirSync, readFileSync, renameSync, rmSync, statSync, writeFileSync, copyFileSync } from 'node:fs';
import { join, basename } from 'node:path';
import { pipeline } from 'node:stream/promises';
import { createGzip } from 'node:zlib';
import type { Config } from '../config.ts';
import type { Db, Sqlite } from '../db/connection.ts';
import { getSettings } from '../settings.ts';

export type BackupKind = 'auto' | 'manual' | 'pre-migration' | 'pre-restore';

export interface BackupManifest {
  file: string;
  kind: BackupKind;
  created_at: string;
  sha256: string;
  size_bytes: number;
  db_bytes: number;
  schema_version: number;
  audit_seq: number;
  integrity: 'ok';
  row_counts: Record<string, number>;
}

const stamp = (d = new Date()) => d.toISOString().replace(/[-:]/g, '').replace(/\.\d+Z$/, 'Z');

const COUNTED = ['weight_observation', 'meal', 'meal_item', 'symptom_observation', 'bowel_movement', 'activity_observation', 'note', 'lab_result', 'food', 'audit_event'];

function verify(file: string) {
  const v = new Database(file, { readonly: true, fileMustExist: true });
  try {
    const res = v.pragma('integrity_check', { simple: true });
    if (res !== 'ok') throw new Error(`backup integrity check failed: ${String(res)}`);
    const row_counts: Record<string, number> = {};
    for (const t of COUNTED) row_counts[t] = (v.prepare(`SELECT count(*) n FROM "${t}"`).get() as { n: number }).n;
    const schema_version = (v.prepare('SELECT max(id) v FROM schema_migration').get() as { v: number }).v;
    const audit_seq = (v.prepare('SELECT coalesce(max(seq), 0) s FROM audit_event').get() as { s: number }).s;
    return { row_counts, schema_version, audit_seq };
  } finally {
    v.close();
  }
}

async function sha256File(file: string) {
  const h = createHash('sha256');
  for await (const chunk of createReadStream(file)) h.update(chunk as Buffer);
  return h.digest('hex');
}

/** Finish a raw copy: verify, compress, write manifest, mirror to the extra directory. */
async function finalize(tmp: string, dir: string, kind: BackupKind, extraDir: string | null): Promise<BackupManifest> {
  const info = verify(tmp);
  const name = `ledger-${stamp()}-${kind}.db.gz`;
  const out = join(dir, name);
  await pipeline(createReadStream(tmp), createGzip({ level: 6 }), createWriteStream(out + '.part'));
  renameSync(out + '.part', out);
  const manifest: BackupManifest = {
    file: name, kind, created_at: new Date().toISOString(), sha256: await sha256File(out),
    size_bytes: statSync(out).size, db_bytes: statSync(tmp).size, integrity: 'ok', ...info,
  };
  writeFileSync(out.replace(/\.db\.gz$/, '.json'), JSON.stringify(manifest, null, 2));
  rmSync(tmp, { force: true });
  if (extraDir) mirror(dir, extraDir, name);
  return manifest;
}

function mirror(dir: string, extraDir: string, name: string) {
  try {
    mkdirSync(extraDir, { recursive: true });
    for (const f of [name, name.replace(/\.db\.gz$/, '.json')]) copyFileSync(join(dir, f), join(extraDir, f));
  } catch (e) {
    console.error(`[backup] could not mirror to ${extraDir}: ${String(e)}`);
  }
}

/** Copy content-addressed blobs (immutable originals) into the backup area. Incremental. */
export function backupBlobs(cfg: Config) {
  const dest = join(cfg.backupDir, 'blobs');
  let copied = 0;
  const walk = (src: string, rel: string) => {
    if (!existsSync(src)) return;
    for (const e of readdirSync(src, { withFileTypes: true })) {
      const s = join(src, e.name);
      const d = join(dest, rel, e.name);
      if (e.isDirectory()) walk(s, join(rel, e.name));
      else if (!existsSync(d)) {
        mkdirSync(join(dest, rel), { recursive: true });
        copyFileSync(s, d);
        copied++;
      }
    }
  };
  walk(cfg.blobDir, '');
  return copied;
}

/** Online backup using SQLite's backup API (does not block writers for long). */
export async function backupNow(db: Db, cfg: Config, kind: BackupKind = 'manual'): Promise<BackupManifest> {
  mkdirSync(cfg.backupDir, { recursive: true });
  const tmp = join(cfg.backupDir, `.tmp-${stamp()}-${process.pid}.db`);
  await db.sql.backup(tmp);
  const m = await finalize(tmp, cfg.backupDir, kind, getSettings(db)['backup.extra_dir']);
  backupBlobs(cfg);
  if (kind === 'auto') pruneBackups(cfg.backupDir);
  return m;
}

/** Synchronous consistent snapshot taken before schema migrations touch an existing database. */
export function preMigrationBackup(cfg: Config) {
  return (sql: Sqlite) => {
    mkdirSync(cfg.backupDir, { recursive: true });
    const tmp = join(cfg.backupDir, `ledger-${stamp()}-pre-migration.db`);
    sql.prepare('VACUUM INTO ?').run(tmp);
    const info = verify(tmp);
    writeFileSync(tmp.replace(/\.db$/, '.json'), JSON.stringify({ file: basename(tmp), kind: 'pre-migration', created_at: new Date().toISOString(), integrity: 'ok', ...info }, null, 2));
    console.log(`[backup] pre-migration snapshot written: ${tmp}`);
  };
}

export function listBackups(dir: string): BackupManifest[] {
  if (!existsSync(dir)) return [];
  return readdirSync(dir)
    .filter((f) => f.endsWith('.json') && f.startsWith('ledger-'))
    .map((f) => {
      try {
        return JSON.parse(readFileSync(join(dir, f), 'utf8')) as BackupManifest;
      } catch {
        return null;
      }
    })
    .filter((m): m is BackupManifest => !!m)
    .sort((a, b) => b.created_at.localeCompare(a.created_at));
}

export interface RetentionPolicy { recent: number; daily: number; weekly: number; monthly: number }
export const DEFAULT_RETENTION: RetentionPolicy = { recent: 8, daily: 14, weekly: 12, monthly: 1200 };

/**
 * Grandfather-father-son selection over automatic backups. Returns the files to delete.
 * Manual, pre-migration and pre-restore backups are never pruned automatically.
 */
export function selectForPruning(items: { file: string; kind: string; created_at: string }[], policy = DEFAULT_RETENTION): string[] {
  const auto = items.filter((i) => i.kind === 'auto').sort((a, b) => b.created_at.localeCompare(a.created_at));
  const keep = new Set<string>(auto.slice(0, policy.recent).map((i) => i.file));
  const bucket = (n: number, key: (d: Date) => string) => {
    const seen = new Set<string>();
    for (const i of auto) {
      const k = key(new Date(i.created_at));
      if (seen.has(k)) continue;
      seen.add(k);
      if (seen.size > n) break;
      keep.add(i.file);
    }
  };
  bucket(policy.daily, (d) => d.toISOString().slice(0, 10));
  bucket(policy.weekly, (d) => {
    const t = new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate()));
    t.setUTCDate(t.getUTCDate() - ((t.getUTCDay() + 6) % 7));
    return t.toISOString().slice(0, 10);
  });
  bucket(policy.monthly, (d) => d.toISOString().slice(0, 7));
  return auto.filter((i) => !keep.has(i.file)).map((i) => i.file);
}

export function pruneBackups(dir: string) {
  for (const f of selectForPruning(listBackups(dir))) {
    rmSync(join(dir, f), { force: true });
    rmSync(join(dir, f.replace(/\.db\.gz$/, '.json')), { force: true });
  }
}

/** Periodic automatic backups; only runs when data has changed since the last backup. */
export function startBackupScheduler(db: Db, cfg: Config) {
  let running = false;
  const tick = async () => {
    if (running) return;
    running = true;
    try {
      const hours = getSettings(db)['backup.interval_hours'];
      const last = listBackups(cfg.backupDir).find((b) => b.kind === 'auto' || b.kind === 'manual');
      const seq = (db.sql.prepare('SELECT coalesce(max(seq), 0) s FROM audit_event').get() as { s: number }).s;
      const due = !last || Date.now() - Date.parse(last.created_at) >= hours * 3600_000;
      if (due && (!last || last.audit_seq !== seq)) {
        const m = await backupNow(db, cfg, 'auto');
        console.log(`[backup] ${m.file} (${(m.size_bytes / 1e6).toFixed(1)} MB)`);
      }
    } catch (e) {
      console.error(`[backup] FAILED: ${String(e)}`);
    } finally {
      running = false;
    }
  };
  const timer = setInterval(tick, 15 * 60_000);
  timer.unref();
  setTimeout(tick, 10_000).unref();
  return () => clearInterval(timer);
}
