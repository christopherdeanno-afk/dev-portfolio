// Usage: node src/server/cli/backup.ts            → verified, compressed backup now
//        node src/server/cli/backup.ts --list
import { loadConfig } from '../config.ts';
import { openDb } from '../db/connection.ts';
import { backupNow, listBackups, preMigrationBackup } from '../backup/backup.ts';

const cfg = loadConfig();
if (process.argv.includes('--list')) {
  for (const b of listBackups(cfg.backupDir)) console.log(`${b.created_at}  ${b.kind.padEnd(13)} ${(b.size_bytes / 1e6).toFixed(1).padStart(7)} MB  ${b.file}`);
} else {
  const db = openDb(cfg.dbFile, { beforeMigrate: preMigrationBackup(cfg) });
  try {
    const m = await backupNow(db, cfg, 'manual');
    console.log(`Backup written and verified: ${cfg.backupDir}/${m.file}`);
  } finally {
    db.close();
  }
}
