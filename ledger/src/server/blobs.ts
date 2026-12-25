import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, writeFileSync, renameSync } from 'node:fs';
import { join } from 'node:path';
import type { Db } from './db/connection.ts';
import type { Config } from './config.ts';
import { insertRow } from './domain/observations.ts';

/** Store an original file content-addressed by SHA-256. Idempotent; originals are never modified. */
export function storeBlob(db: Db, cfg: Config, data: Buffer, meta: { mime?: string | null; name?: string | null }) {
  const sha256 = createHash('sha256').update(data).digest('hex');
  const rel = join(sha256.slice(0, 2), sha256);
  const abs = join(cfg.blobDir, rel);
  if (!existsSync(abs)) {
    mkdirSync(join(cfg.blobDir, sha256.slice(0, 2)), { recursive: true });
    writeFileSync(abs + '.part', data);
    renameSync(abs + '.part', abs);
  }
  const existing = db.sql.prepare('SELECT * FROM blob WHERE sha256 = ?').get(sha256);
  if (!existing) {
    db.write('user', () =>
      insertRow(db, 'blob', { sha256, size: data.length, mime: meta.mime ?? null, original_name: meta.name ?? null, rel_path: rel, created_at: new Date().toISOString() }),
    );
  }
  return db.sql.prepare('SELECT * FROM blob WHERE sha256 = ?').get(sha256) as { sha256: string; rel_path: string; mime: string | null; original_name: string | null; size: number };
}

export const blobPath = (cfg: Config, rel: string) => join(cfg.blobDir, rel);
