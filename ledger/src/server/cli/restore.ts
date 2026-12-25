// Usage: node src/server/cli/restore.ts <backup-file.db.gz>
// Stop the server first. The current database is preserved as ledger.db.replaced-<timestamp>.
import { createReadStream, createWriteStream, existsSync, renameSync, rmSync } from 'node:fs';
import { pipeline } from 'node:stream/promises';
import { createGunzip } from 'node:zlib';
import Database from 'better-sqlite3';
import { loadConfig } from '../config.ts';

const src = process.argv[2];
if (!src || !existsSync(src)) {
  console.error('Usage: node src/server/cli/restore.ts <backup .db.gz or .db>');
  process.exit(1);
}
const cfg = loadConfig();
const tmp = cfg.dbFile + '.restoring';
if (src.endsWith('.gz')) await pipeline(createReadStream(src), createGunzip(), createWriteStream(tmp));
else await pipeline(createReadStream(src), createWriteStream(tmp));
const check = new Database(tmp, { readonly: true });
const ok = check.pragma('integrity_check', { simple: true });
check.close();
if (ok !== 'ok') {
  rmSync(tmp);
  console.error(`Backup failed integrity check (${String(ok)}); nothing changed.`);
  process.exit(1);
}
const stamp = new Date().toISOString().replace(/[-:]/g, '').replace(/\.\d+Z$/, 'Z');
if (existsSync(cfg.dbFile)) {
  renameSync(cfg.dbFile, `${cfg.dbFile}.replaced-${stamp}`);
  for (const ext of ['-wal', '-shm']) if (existsSync(cfg.dbFile + ext)) renameSync(cfg.dbFile + ext, `${cfg.dbFile}.replaced-${stamp}${ext}`);
}
renameSync(tmp, cfg.dbFile);
console.log(`Restored ${src}. Previous database kept as ${cfg.dbFile}.replaced-${stamp}`);
