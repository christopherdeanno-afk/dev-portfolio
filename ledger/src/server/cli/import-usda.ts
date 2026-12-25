// Usage: node src/server/cli/import-usda.ts [dataset-key ...]   (default: all datasets)
import { join } from 'node:path';
import { mkdirSync } from 'node:fs';
import { loadConfig } from '../config.ts';
import { openDb } from '../db/connection.ts';
import { importUsdaDataset, USDA_DATASETS, type UsdaDatasetKey } from '../nutrition/usda.ts';
import { preMigrationBackup } from '../backup/backup.ts';

const cfg = loadConfig();
const keys = (process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(USDA_DATASETS)) as UsdaDatasetKey[];
for (const k of keys) if (!(k in USDA_DATASETS)) throw new Error(`Unknown dataset ${k}. Known: ${Object.keys(USDA_DATASETS).join(', ')}`);
const cache = join(cfg.cacheDir, 'usda');
mkdirSync(cache, { recursive: true });
const db = openDb(cfg.dbFile, { beforeMigrate: preMigrationBackup(cfg) });
try {
  for (const k of keys) await importUsdaDataset(db, k, cache);
} finally {
  db.close();
}
