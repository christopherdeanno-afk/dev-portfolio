// Usage: node src/server/cli/export.ts   → portable zip of all original data (CSV + JSONL + originals)
import { loadConfig } from '../config.ts';
import { openDb } from '../db/connection.ts';
import { exportAll } from '../backup/export.ts';
import { preMigrationBackup } from '../backup/backup.ts';

const cfg = loadConfig();
const db = openDb(cfg.dbFile, { beforeMigrate: preMigrationBackup(cfg) });
try {
  const { file, counts } = await exportAll(db, cfg);
  console.log(`Export written: ${file}`);
  console.log(Object.entries(counts).filter(([, n]) => n > 0).map(([t, n]) => `  ${t}: ${n}`).join('\n'));
} finally {
  db.close();
}
