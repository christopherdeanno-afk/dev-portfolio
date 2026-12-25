import { mkdirSync } from 'node:fs';
import { resolve, join } from 'node:path';

export interface Config {
  dataDir: string;
  dbFile: string;
  blobDir: string;
  backupDir: string;
  exportDir: string;
  cacheDir: string;
  port: number;
  host: string;
  production: boolean;
  webDist: string;
}

export function loadConfig(env: NodeJS.ProcessEnv = process.env): Config {
  const root = resolve(import.meta.dirname, '../..');
  const dataDir = resolve(env.LEDGER_DATA_DIR ?? join(root, 'data'));
  const cfg: Config = {
    dataDir,
    dbFile: join(dataDir, 'ledger.db'),
    blobDir: join(dataDir, 'blobs'),
    backupDir: resolve(env.LEDGER_BACKUP_DIR ?? join(dataDir, 'backups')),
    exportDir: join(dataDir, 'exports'),
    cacheDir: join(dataDir, 'cache'),
    port: Number(env.LEDGER_PORT ?? 4310),
    host: env.LEDGER_HOST ?? '0.0.0.0',
    production: env.NODE_ENV === 'production',
    webDist: join(root, 'dist/web'),
  };
  for (const d of [cfg.dataDir, cfg.blobDir, cfg.backupDir, cfg.exportDir, cfg.cacheDir]) mkdirSync(d, { recursive: true });
  return cfg;
}
