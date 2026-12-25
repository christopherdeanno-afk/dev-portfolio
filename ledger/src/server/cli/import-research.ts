// Usage: node src/server/cli/import-research.ts <file-or-directory> [...]
// Imports .txt/.md research documents (originals kept byte-exact; re-import creates new versions).
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { basename, join } from 'node:path';
import { loadConfig } from '../config.ts';
import { openDb } from '../db/connection.ts';
import { preMigrationBackup } from '../backup/backup.ts';
import { importResearch } from '../research/corpus.ts';
import { verifiedRules } from '../plan/carnivore.ts';

const args = process.argv.slice(2);
if (!args.length) {
  console.error('Usage: node src/server/cli/import-research.ts <file-or-directory> [...]');
  process.exit(1);
}
const files = args.flatMap((a) => (statSync(a).isDirectory() ? readdirSync(a).map((f) => join(a, f)) : [a])).filter((f) => /\.(txt|md|markdown)$/i.test(f));
const cfg = loadConfig();
const db = openDb(cfg.dbFile, { beforeMigrate: preMigrationBackup(cfg) });
try {
  for (const f of files) {
    const r = importResearch(db, cfg, { filename: basename(f), data: readFileSync(f) });
    console.log(`${r.status.padEnd(12)} ${r.document.role.padEnd(12)} v${r.document.version}  ${r.chunks} passages  ${r.document.title}`);
  }
  const rules = verifiedRules(db);
  const missing = rules.flatMap((r) => r.citations.filter((c) => !c.located).map((c) => `${r.id}: "${c.quote}" (${c.doc_key})`));
  console.log(missing.length ? `\nUnverified plan citations:\n  ${missing.join('\n  ')}` : `\nAll ${rules.reduce((a, r) => a + r.citations.length, 0)} plan citations verified against the documents.`);
} finally {
  db.close();
}
