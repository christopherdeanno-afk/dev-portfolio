import { loadConfig } from './config.ts';
import { openDb } from './db/connection.ts';
import { buildApp } from './app.ts';
import { preMigrationBackup, startBackupScheduler } from './backup/backup.ts';
import { lanUrls } from './auth.ts';

const cfg = loadConfig();
const db = openDb(cfg.dbFile, { beforeMigrate: preMigrationBackup(cfg) });
const app = buildApp(db, cfg);
const stopBackups = startBackupScheduler(db, cfg);

const shutdown = async (signal: string) => {
  app.log.warn(`${signal}: shutting down`);
  stopBackups();
  await app.close();
  db.sql.pragma('wal_checkpoint(TRUNCATE)');
  db.close();
  process.exit(0);
};
process.on('SIGINT', () => void shutdown('SIGINT'));
process.on('SIGTERM', () => void shutdown('SIGTERM'));

await app.listen({ port: cfg.port, host: cfg.host });
console.log(`Ledger running: http://localhost:${cfg.port}`);
for (const u of lanUrls(cfg.port)) console.log(`  on your network: ${u}  (enable in Settings → iPhone / other devices)`);
console.log(`Data directory: ${cfg.dataDir}`);
