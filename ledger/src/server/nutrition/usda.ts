import { createHash } from 'node:crypto';
import { createWriteStream, existsSync, readFileSync, renameSync } from 'node:fs';
import { join } from 'node:path';
import { Readable } from 'node:stream';
import { pipeline } from 'node:stream/promises';
import yauzl from 'yauzl';
import type { Db } from '../db/connection.ts';
import { uuidv7 } from '../../shared/ids.ts';
import { insertRow } from '../domain/observations.ts';
import { CORE_NUTRIENTS, CORE_KEYS } from './foods.ts';
import { isYieldPortion, parseAmount, unitFromPortionText } from './portions.ts';
import { normalizeUnit } from '../../shared/units.ts';

/** FoodData Central datasets (public domain, USDA ARS). https://fdc.nal.usda.gov/download-datasets */
export const USDA_DATASETS = {
  fdc_foundation_2026_04: {
    label: 'Foundation Foods (April 2026)',
    url: 'https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_foundation_food_json_2026-04-30.zip',
    rootKey: 'FoundationFoods',
  },
  fdc_sr_legacy_2018_04: {
    label: 'SR Legacy (April 2018)',
    url: 'https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_sr_legacy_food_json_2018-04.zip',
    rootKey: 'SRLegacyFoods',
  },
  fdc_fndds_2021_2023: {
    label: 'Survey Foods FNDDS 2021-2023',
    url: 'https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_survey_food_json_2024-10-31.zip',
    rootKey: 'SurveyFoods',
  },
} as const;
export type UsdaDatasetKey = keyof typeof USDA_DATASETS;

interface FdcNutrient {
  nutrient: { id: number; number?: string; name: string; unitName: string; rank?: number };
  amount?: number;
  foodNutrientDerivation?: { code?: string };
}
interface FdcPortion {
  value?: number;
  amount?: number;
  measureUnit?: { name?: string; abbreviation?: string };
  modifier?: string;
  portionDescription?: string;
  gramWeight?: number;
  sequenceNumber?: number;
}
export interface FdcFood {
  fdcId: number;
  description: string;
  dataType?: string;
  foodCategory?: { description?: string };
  wweiaFoodCategory?: { wweiaFoodCategoryDescription?: string };
  foodNutrients?: FdcNutrient[];
  foodPortions?: FdcPortion[];
  nutrientConversionFactors?: { type?: string; proteinValue?: number; fatValue?: number; carbohydrateValue?: number }[];
}

/** USDA nutrient ids for energy, in order of preference. */
const ENERGY_IDS: [number, string][] = [
  [1008, 'usda_energy_1008'],
  [2048, 'usda_atwater_specific_2048'],
  [2047, 'usda_atwater_general_2047'],
];

/** Determine energy (kcal/100 g) and record exactly which source/method produced it. */
export function energyOf(f: FdcFood, byId: Map<number, number>): { kcal: number | null; method: string | null } {
  for (const [id, method] of ENERGY_IDS) {
    const v = byId.get(id);
    if (v !== undefined) return { kcal: v, method };
  }
  const p = byId.get(1003), fat = byId.get(1004), c = byId.get(1005);
  if (p === undefined || fat === undefined) return { kcal: null, method: null };
  const cf = f.nutrientConversionFactors?.find((x) => x.proteinValue !== undefined);
  if (cf?.proteinValue && cf.fatValue && cf.carbohydrateValue) {
    return { kcal: p * cf.proteinValue + fat * cf.fatValue + (c ?? 0) * cf.carbohydrateValue, method: 'computed_food_specific_factors' };
  }
  return { kcal: p * 4 + fat * 9 + (c ?? 0) * 4, method: 'computed_atwater_general_4_9_4' };
}

export function portionsOf(f: FdcFood) {
  const out: { label: string; amount: number; unit: string | null; gram_weight: number; seq: number }[] = [];
  for (const p of f.foodPortions ?? []) {
    if (!p.gramWeight || p.gramWeight <= 0) continue;
    const mu = p.measureUnit?.name && p.measureUnit.name !== 'undetermined' ? p.measureUnit.name : null;
    let label: string, amount: number, unit: string | null;
    if (p.portionDescription && p.portionDescription !== 'Quantity not specified') {
      label = p.portionDescription;
      const lead = p.portionDescription.match(/^([\d\s./]+)/);
      amount = (lead && parseAmount(lead[1]!.trim())) || 1;
      unit = unitFromPortionText(p.portionDescription);
    } else if (p.portionDescription === 'Quantity not specified') {
      continue;
    } else {
      amount = p.value ?? p.amount ?? 1;
      const text = [mu, p.modifier].filter(Boolean).join(' ');
      label = `${amount} ${text}`.trim();
      unit = (mu && mu !== 'RACC' ? normalizeUnit(mu) : undefined) ?? (p.modifier ? unitFromPortionText(p.modifier) : null);
      if (mu === 'RACC') { label = 'Reference amount customarily consumed (RACC)'; unit = 'racc'; }
    }
    if (isYieldPortion(unit, amount || 1, p.gramWeight)) unit = null;
    out.push({ label, amount: amount || 1, unit, gram_weight: p.gramWeight, seq: p.sequenceNumber ?? out.length });
  }
  return out;
}

export async function downloadDataset(key: UsdaDatasetKey, cacheDir: string, log = console.log): Promise<string> {
  const ds = USDA_DATASETS[key];
  const file = join(cacheDir, ds.url.split('/').pop()!);
  if (existsSync(file)) return file;
  log(`Downloading ${ds.label} …`);
  const res = await fetch(ds.url);
  if (!res.ok || !res.body) throw new Error(`Download failed: ${res.status} ${ds.url}`);
  await pipeline(Readable.fromWeb(res.body as never), createWriteStream(file + '.part'));
  renameSync(file + '.part', file);
  return file;
}

function readZipJson(file: string): Promise<string> {
  return new Promise((resolve, reject) => {
    yauzl.open(file, { lazyEntries: true }, (err, zip) => {
      if (err || !zip) return reject(err);
      zip.readEntry();
      zip.on('entry', (entry: yauzl.Entry) => {
        if (!entry.fileName.endsWith('.json')) return zip.readEntry();
        zip.openReadStream(entry, (e, stream) => {
          if (e || !stream) return reject(e);
          const chunks: Buffer[] = [];
          stream.on('data', (c: Buffer) => chunks.push(c));
          stream.on('end', () => { zip.close(); resolve(Buffer.concat(chunks).toString('utf8')); });
          stream.on('error', reject);
        });
      });
      zip.on('end', () => reject(new Error('no JSON entry in archive')));
    });
  });
}

export interface ImportStats { inserted: number; revised: number; unchanged: number; skipped: number }

/**
 * Import (or re-import) a dataset. Existing foods are matched by (dataset family, fdcId). When a
 * newer release changes nutrient values a new revision is created; old revisions are kept so
 * historical meals remain exactly reproducible.
 */
export function importFoods(db: Db, datasetKey: string, foods: FdcFood[], batchId: string): ImportStats {
  const stats: ImportStats = { inserted: 0, revised: 0, unchanged: 0, skipped: 0 };
  const now = new Date().toISOString();
  const nutrientUpsert = db.sql.prepare(`INSERT INTO nutrient (id, number, name, unit, rank) VALUES (?, ?, ?, ?, ?)
    ON CONFLICT(id) DO UPDATE SET number = excluded.number, name = excluded.name, unit = excluded.unit, rank = excluded.rank`);
  const fnIns = db.sql.prepare('INSERT INTO food_nutrient (revision_id, nutrient_id, amount, derivation) VALUES (?, ?, ?, ?)');
  const family = datasetKey.replace(/_\d{4}.*$/, '');
  const findExisting = db.sql.prepare(`SELECT f.id, f.current_revision_id, r.revision, r.source_ref FROM food f
    LEFT JOIN food_revision r ON r.id = f.current_revision_id WHERE f.external_id = ? AND f.dataset LIKE ? || '%'`);
  const seenNutrients = new Set<number>();

  db.write('importer', () => {
    for (const f of foods) {
      if (!f || !f.fdcId || !f.description) { stats.skipped++; continue; }
      const byId = new Map<number, number>();
      const deriv = new Map<number, string | null>();
      for (const n of f.foodNutrients ?? []) {
        if (n.amount === undefined || n.amount === null || !n.nutrient?.id) continue;
        byId.set(n.nutrient.id, n.amount);
        deriv.set(n.nutrient.id, n.foodNutrientDerivation?.code ?? null);
        if (!seenNutrients.has(n.nutrient.id)) {
          nutrientUpsert.run(n.nutrient.id, n.nutrient.number ?? null, n.nutrient.name, n.nutrient.unitName, n.nutrient.rank ?? null);
          seenNutrients.add(n.nutrient.id);
        }
      }
      const energy = energyOf(f, byId);
      const core: Record<string, number | null> = {};
      for (const k of CORE_KEYS) core[k] = k === 'energy_kcal' ? energy.kcal : byId.get(CORE_NUTRIENTS[k].usda) ?? null;
      const fingerprint = createHash('sha256').update(JSON.stringify([...byId.entries()].sort((a, b) => a[0] - b[0]))).digest('hex').slice(0, 20);
      const existing = findExisting.get(String(f.fdcId), family) as { id: string; current_revision_id: string; revision: number; source_ref: string } | undefined;
      if (existing && JSON.parse(existing.source_ref ?? '{}').fingerprint === fingerprint) { stats.unchanged++; continue; }

      const foodId = existing?.id ?? uuidv7();
      const revId = uuidv7();
      if (!existing) {
        insertRow(db, 'food', {
          id: foodId, name: f.description, category: f.foodCategory?.description ?? f.wweiaFoodCategory?.wweiaFoodCategoryDescription ?? null,
          origin: 'usda', dataset: datasetKey, external_id: String(f.fdcId), created_at: now, updated_at: now,
        });
      }
      insertRow(db, 'food_revision', {
        id: revId, food_id: foodId, revision: (existing?.revision ?? 0) + 1, reason: existing ? `re-import ${datasetKey}` : `import ${datasetKey}`,
        source_type: 'source_document',
        source_ref: JSON.stringify({ dataset: datasetKey, fdc_id: f.fdcId, data_type: f.dataType ?? null, import_batch: batchId, fingerprint }),
        ...core, energy_method: energy.method, created_at: now,
      });
      for (const [nid, amt] of byId) fnIns.run(revId, nid, amt, deriv.get(nid) ?? null);
      if (existing) {
        db.sql.prepare('UPDATE food SET current_revision_id = ?, dataset = ?, name = ?, updated_at = ? WHERE id = ?').run(revId, datasetKey, f.description, now, foodId);
        stats.revised++;
      } else {
        db.sql.prepare('UPDATE food SET current_revision_id = ? WHERE id = ?').run(revId, foodId);
        portionsOf(f).forEach((p) =>
          insertRow(db, 'food_portion', { id: uuidv7(), food_id: foodId, ...p, source: 'usda', created_at: now, updated_at: now }),
        );
        stats.inserted++;
      }
    }
  }, { reason: `usda import ${datasetKey}` });
  return stats;
}

export async function importUsdaDataset(db: Db, key: UsdaDatasetKey, cacheDir: string, log = console.log) {
  const file = await downloadDataset(key, cacheDir, log);
  const sha256 = createHash('sha256').update(readFileSync(file)).digest('hex');
  const batchId = uuidv7();
  db.write('importer', () =>
    insertRow(db, 'import_batch', { id: batchId, kind: 'usda_fdc', dataset: key, source: JSON.stringify({ url: USDA_DATASETS[key].url, sha256 }), started_at: new Date().toISOString(), status: 'running' }),
  );
  try {
    log(`Parsing ${USDA_DATASETS[key].label} …`);
    const json = JSON.parse(await readZipJson(file)) as Record<string, FdcFood[]>;
    const foods = json[USDA_DATASETS[key].rootKey] ?? [];
    log(`Importing ${foods.length} foods …`);
    const stats = importFoods(db, key, foods, batchId);
    db.write('importer', () =>
      db.sql.prepare(`UPDATE import_batch SET finished_at = ?, status = 'done', stats = ? WHERE id = ?`).run(new Date().toISOString(), JSON.stringify(stats), batchId),
    );
    log(`${USDA_DATASETS[key].label}: ${JSON.stringify(stats)}`);
    return stats;
  } catch (e) {
    db.write('importer', () =>
      db.sql.prepare(`UPDATE import_batch SET finished_at = ?, status = 'failed', stats = ? WHERE id = ?`).run(new Date().toISOString(), JSON.stringify({ error: String(e) }), batchId),
    );
    throw e;
  }
}

export function usdaStatus(db: Db) {
  return {
    datasets: Object.entries(USDA_DATASETS).map(([key, d]) => {
      const last = db.sql.prepare(`SELECT status, finished_at, stats FROM import_batch WHERE kind = 'usda_fdc' AND dataset = ? ORDER BY started_at DESC LIMIT 1`).get(key) as
        | { status: string; finished_at: string | null; stats: string | null }
        | undefined;
      const count = (db.sql.prepare(`SELECT count(*) n FROM food WHERE dataset = ?`).get(key) as { n: number }).n;
      return { key, label: d.label, foods: count, last: last ? { ...last, stats: last.stats ? JSON.parse(last.stats) : null } : null };
    }),
  };
}
