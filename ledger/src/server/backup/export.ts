import { createHash } from 'node:crypto';
import { createWriteStream, existsSync, mkdirSync, readdirSync, rmSync, statSync, writeFileSync, openSync, writeSync, closeSync, readFileSync } from 'node:fs';
import { join, relative } from 'node:path';
import yazl from 'yazl';
import type { Config } from '../config.ts';
import { schemaVersion, type Db } from '../db/connection.ts';
import { SOURCE_TYPES } from '../../shared/provenance.ts';

const EXCLUDED = new Set(['audit_context', 'device', 'api_token', 'derived_result', 'schema_migration']);
const isFts = (name: string) => /_fts($|_)/.test(name);

/** Rows of catalog tables restricted to foods the user's data actually references (or created). */
const FOOD_SCOPE = `(SELECT id FROM food WHERE origin <> 'usda'
  UNION SELECT food_id FROM meal_item UNION SELECT food_id FROM meal_template_item
  UNION SELECT food_id FROM food_alias WHERE food_id IS NOT NULL)`;
const SCOPED: Record<string, string> = {
  food: `SELECT * FROM food WHERE id IN ${FOOD_SCOPE}`,
  food_revision: `SELECT * FROM food_revision WHERE food_id IN ${FOOD_SCOPE}`,
  food_portion: `SELECT * FROM food_portion WHERE food_id IN ${FOOD_SCOPE}`,
  food_nutrient: `SELECT * FROM food_nutrient WHERE revision_id IN (SELECT id FROM food_revision WHERE food_id IN ${FOOD_SCOPE})`,
  setting: `SELECT * FROM setting WHERE key NOT LIKE 'secret.%'`,
};

const csvCell = (v: unknown) => {
  if (v === null || v === undefined) return '';
  const s = typeof v === 'string' ? v : typeof v === 'object' ? JSON.stringify(v) : String(v);
  return /[",\r\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

function exportTable(db: Db, table: string, dir: string) {
  const sql = SCOPED[table] ?? `SELECT * FROM "${table}"`;
  const stmt = db.sql.prepare(sql);
  const cols = stmt.columns().map((c) => c.name);
  const csv = openSync(join(dir, `${table}.csv`), 'w');
  const jsonl = openSync(join(dir, `${table}.jsonl`), 'w');
  writeSync(csv, cols.map(csvCell).join(',') + '\r\n');
  let n = 0;
  for (const row of stmt.iterate() as Iterable<Record<string, unknown>>) {
    writeSync(csv, cols.map((c) => csvCell(row[c])).join(',') + '\r\n');
    writeSync(jsonl, JSON.stringify(row) + '\n');
    n++;
  }
  closeSync(csv);
  closeSync(jsonl);
  return n;
}

const README = (counts: Record<string, number>, version: number, created: string) => `# Ledger data export

Created: ${created}
Schema version: ${version}

This archive contains your original records in durable, application-independent formats.
Nothing here requires this application to read.

## Layout

- \`data/<table>.csv\`   — one file per table, RFC 4180 CSV, UTF-8, header row.
- \`data/<table>.jsonl\` — the same rows as JSON Lines (one JSON object per line).
- \`schema.sql\`          — the exact SQLite schema (CREATE statements) the data came from.
- \`blobs/\`              — original uploaded files, named by SHA-256 of their content.
- \`manifest.json\`       — row counts and SHA-256 checksums of every file in this archive.

## Conventions

- Instants (\`observed_at\`, \`created_at\`, …) are ISO-8601 UTC. \`local_date\` is the calendar
  date in the time zone recorded in \`tz\` at the time of entry.
- \`time_precision\`: \`exact\` (clock time known), \`approximate\`, or \`day\` (only the date is known).
- \`deleted_at\` set = the record was removed by the user (kept for history).
- Weight: \`value\` + \`unit\` are exactly what was entered; \`weight_kg\` is the exact conversion.
- Meal items: \`grams\` is the resolved amount; nutrients = grams/100 × the values in the pinned
  \`food_revision\` (columns are per 100 g). \`food_nutrient\` holds the full USDA profile.
- Only foods referenced by your data are included; the USDA catalogue itself is public
  (https://fdc.nal.usda.gov/) — \`food.dataset\` and \`food.external_id\` (FDC id) identify each one.
- \`audit_event\` is the complete change history: every insert/update/delete with before/after JSON.
- \`raw_input\` holds the verbatim text you typed; records created from it carry \`raw_input_id\`.

## Provenance (\`source_type\` → \`evidence_level\`, lower = stronger)

${Object.entries(SOURCE_TYPES).map(([k, v]) => `- \`${k}\` (${v.level}): ${v.label}`).join('\n')}

## Row counts

${Object.entries(counts).map(([t, n]) => `- ${t}: ${n}`).join('\n')}
`;

/** Create a portable zip export. Returns the path of the archive. */
export async function exportAll(db: Db, cfg: Config): Promise<{ file: string; counts: Record<string, number> }> {
  const created = new Date().toISOString();
  const stamp = created.replace(/[-:]/g, '').replace(/\.\d+Z$/, 'Z');
  const work = join(cfg.exportDir, `.work-${stamp}`);
  const dataDir = join(work, 'data');
  mkdirSync(dataDir, { recursive: true });
  try {
    const tables = (db.sql.prepare(`SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name`).all() as { name: string }[])
      .map((t) => t.name)
      .filter((t) => !EXCLUDED.has(t) && !isFts(t));
    const counts: Record<string, number> = {};
    for (const t of tables) counts[t] = exportTable(db, t, dataDir);
    const schema = (db.sql.prepare(`SELECT sql FROM sqlite_master WHERE sql IS NOT NULL AND name NOT LIKE 'zz_%' ORDER BY type DESC, name`).all() as { sql: string }[]).map((r) => r.sql + ';').join('\n\n');
    writeFileSync(join(work, 'schema.sql'), schema);
    const version = schemaVersion(db.sql);
    writeFileSync(join(work, 'README.md'), README(counts, version, created));

    const zip = new yazl.ZipFile();
    const files: Record<string, string> = {};
    const add = (abs: string, rel: string) => {
      files[rel] = createHash('sha256').update(readFileSync(abs)).digest('hex');
      zip.addFile(abs, rel);
    };
    const walk = (dir: string, base: string, prefix: string) => {
      if (!existsSync(dir)) return;
      for (const e of readdirSync(dir, { withFileTypes: true })) {
        const abs = join(dir, e.name);
        if (e.isDirectory()) walk(abs, base, prefix);
        else add(abs, prefix + relative(base, abs).split('\\').join('/'));
      }
    };
    walk(work, work, '');
    walk(cfg.blobDir, cfg.blobDir, 'blobs/');
    const manifest = { format: 'ledger-export', format_version: 1, created_at: created, schema_version: version, counts, files };
    zip.addBuffer(Buffer.from(JSON.stringify(manifest, null, 2)), 'manifest.json');
    const out = join(cfg.exportDir, `ledger-export-${stamp}.zip`);
    await new Promise<void>((resolve, reject) => {
      const ws = createWriteStream(out);
      zip.outputStream.pipe(ws).on('close', resolve).on('error', reject);
      zip.end();
    });
    return { file: out, counts };
  } finally {
    rmSync(work, { recursive: true, force: true });
  }
}

export function listExports(cfg: Config) {
  if (!existsSync(cfg.exportDir)) return [];
  return readdirSync(cfg.exportDir)
    .filter((f) => f.endsWith('.zip'))
    .map((f) => ({ file: f, size_bytes: statSync(join(cfg.exportDir, f)).size, created_at: statSync(join(cfg.exportDir, f)).mtime.toISOString() }))
    .sort((a, b) => b.created_at.localeCompare(a.created_at));
}
