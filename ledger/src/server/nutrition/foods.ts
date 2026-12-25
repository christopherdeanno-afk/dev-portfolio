import { z } from 'zod';
import type { Db } from '../db/connection.ts';
import { uuidv7 } from '../../shared/ids.ts';
import type { Actor } from '../../shared/provenance.ts';
import { insertRow, getRow, updateRow } from '../domain/observations.ts';
import { NotFoundError, ValidationError } from '../errors.ts';
import { singular, unitFromPortionText, type Portion } from './portions.ts';
import { STAPLE_HINTS } from './staples.ts';
import { normalizeUnit } from '../../shared/units.ts';

export const CORE_NUTRIENTS = {
  energy_kcal: { usda: 1008, label: 'Calories', unit: 'kcal' },
  protein_g: { usda: 1003, label: 'Protein', unit: 'g' },
  fat_g: { usda: 1004, label: 'Fat', unit: 'g' },
  carb_g: { usda: 1005, label: 'Carbohydrate', unit: 'g' },
  fiber_g: { usda: 1079, label: 'Fiber', unit: 'g' },
  sugars_g: { usda: 2000, label: 'Sugars', unit: 'g' },
  sat_fat_g: { usda: 1258, label: 'Saturated fat', unit: 'g' },
  cholesterol_mg: { usda: 1253, label: 'Cholesterol', unit: 'mg' },
  sodium_mg: { usda: 1093, label: 'Sodium', unit: 'mg' },
  potassium_mg: { usda: 1092, label: 'Potassium', unit: 'mg' },
} as const;
export type CoreNutrient = keyof typeof CORE_NUTRIENTS;
export const CORE_KEYS = Object.keys(CORE_NUTRIENTS) as CoreNutrient[];

export interface FoodRow {
  id: string;
  name: string;
  brand: string | null;
  category: string | null;
  origin: 'usda' | 'custom' | 'label';
  dataset: string | null;
  external_id: string | null;
  current_revision_id: string | null;
  archived_at: string | null;
}

export const normalizePhrase = (s: string) =>
  s.toLowerCase().replace(/[’']/g, "'").replace(/[^\p{L}\p{N}' ]+/gu, ' ').replace(/\s+/g, ' ').trim();

/** Words marking substitutes/special products that should not outrank the plain food. */
const DEMOTE_UNLESS_ASKED = ['meatless', 'imitation', 'substitute', 'babyfood', 'baby', 'infant', 'formula', 'flavored', 'bit', 'dried', 'powder', 'dehydrated'];
/** Mixed dishes: demoted so single ingredients surface first when searching an ingredient. */
const COMPOSITE_WORDS = ['sandwich', 'salad', 'burrito', 'biscuit', 'casserole', 'soup', 'pie', 'cake', 'nugget', 'style', 'with', 'creamed', 'deviled', 'mixture', 'dish', 'stew', 'stewed', 'lomi'];
/** Base-ingredient descriptors. */
const BASIC_WORDS = ['raw', 'cooked', 'whole', 'fresh', 'plain', 'unprepared'];

const DATASET_BOOST: Record<string, number> = {
  fdc_foundation: 1.5,
  fdc_fndds: 1.2,
  fdc_sr_legacy: 1.0,
};

export interface FoodSearchHit extends FoodRow {
  uses: number;
  energy_kcal: number | null;
  alias: string | null;
}

/** Lexical food search (FTS5/BM25) re-ranked by personal usage and source quality. */
export function searchFoods(db: Db, query: string, limit = 20): FoodSearchHit[] {
  const norm = normalizePhrase(query);
  const tokens = norm.split(' ').filter((t) => t.length > 0).map((t) => `"${t.replace(/"/g, '')}"*`);
  if (tokens.length === 0) return recentFoods(db, limit);
  const rows = db.sql
    .prepare(
      `SELECT f.*, bm25(food_fts, 0, 10, 6) AS bm,
        (SELECT count(*) FROM meal_item mi WHERE mi.food_id = f.id AND mi.deleted_at IS NULL) AS uses,
        r.energy_kcal,
        (SELECT a.phrase FROM food_alias a WHERE a.food_id = f.id AND a.deleted_at IS NULL AND a.phrase_norm = ?) AS alias
       FROM food_fts JOIN food f ON f.id = food_fts.food_id
       LEFT JOIN food_revision r ON r.id = f.current_revision_id
       WHERE food_fts MATCH ? AND f.archived_at IS NULL
       ORDER BY bm LIMIT 300`,
    )
    .all(norm, tokens.join(' ')) as (FoodSearchHit & { bm: number })[];
  const qWords = norm.split(' ').map(singular);
  const hint = STAPLE_HINTS[qWords.join(' ')];
  if (hint) {
    // Make sure the hinted staple is a candidate even if BM25 ranked it below the cut.
    const h = db.sql
      .prepare(`SELECT f.*, 0 AS bm, (SELECT count(*) FROM meal_item mi WHERE mi.food_id = f.id AND mi.deleted_at IS NULL) AS uses, r.energy_kcal, NULL AS alias
        FROM food f LEFT JOIN food_revision r ON r.id = f.current_revision_id WHERE f.name = ? AND f.dataset LIKE ? || '%' AND f.archived_at IS NULL LIMIT 1`)
      .get(hint[0], hint[1]) as (FoodSearchHit & { bm: number }) | undefined;
    if (h && !rows.some((r) => r.id === h.id)) rows.push({ ...h, bm: Math.min(...rows.map((r) => r.bm), 0) });
  }
  const scored = rows.map((r) => {
    const datasetKey = (r.dataset ?? '').replace(/_\d.*$/, '');
    const nameNorm = normalizePhrase(r.name);
    const nameWords = new Set(nameNorm.split(' ').map(singular));
    const leading = new Set(normalizePhrase(r.name.split(',').slice(0, 3).join(' ')).split(' ').map(singular));
    let s = -r.bm + Math.log1p(r.uses) * 6 + (r.origin !== 'usda' ? 4 : DATASET_BOOST[datasetKey] ?? 0);
    if (r.alias) s += 50;
    if (hint && r.name === hint[0] && (r.dataset ?? '').startsWith(hint[1])) s += 15;
    if (qWords.every((w) => nameWords.has(w))) s += 6;
    if (qWords.every((w) => leading.has(w))) s += 2;
    if (BASIC_WORDS.some((w) => nameWords.has(w))) s += 1.5;
    for (const w of DEMOTE_UNLESS_ASKED) if (nameWords.has(w) && !qWords.includes(w)) s -= 5;
    for (const w of COMPOSITE_WORDS) if (nameWords.has(w) && !qWords.includes(w)) s -= 3;
    s -= nameNorm.length * 0.03;
    return { r, s };
  });
  scored.sort((a, b) => b.s - a.s);
  return scored.slice(0, limit).map(({ r }) => {
    const { bm: _bm, ...rest } = r;
    return rest;
  });
}

export function recentFoods(db: Db, limit = 20): FoodSearchHit[] {
  return db.sql
    .prepare(
      `SELECT f.*, count(mi.id) AS uses, r.energy_kcal, NULL AS alias, max(mi.created_at) AS last_used
       FROM meal_item mi JOIN food f ON f.id = mi.food_id LEFT JOIN food_revision r ON r.id = f.current_revision_id
       WHERE mi.deleted_at IS NULL AND f.archived_at IS NULL
       GROUP BY f.id ORDER BY last_used DESC LIMIT ?`,
    )
    .all(limit) as FoodSearchHit[];
}

export function getPortions(db: Db, foodId: string): Portion[] {
  return db.sql
    .prepare(`SELECT id, label, amount, unit, gram_weight, seq FROM food_portion WHERE food_id = ? AND archived_at IS NULL ORDER BY seq`)
    .all(foodId) as Portion[];
}

export function getFood(db: Db, id: string) {
  const food = db.sql.prepare('SELECT * FROM food WHERE id = ?').get(id) as FoodRow | undefined;
  if (!food) throw new NotFoundError(`food ${id} not found`);
  const revision = food.current_revision_id
    ? (db.sql.prepare('SELECT * FROM food_revision WHERE id = ?').get(food.current_revision_id) as Record<string, unknown>)
    : null;
  const nutrients = revision
    ? db.sql
        .prepare(`SELECT n.id, n.name, n.unit, fn.amount, fn.derivation FROM food_nutrient fn JOIN nutrient n ON n.id = fn.nutrient_id
          WHERE fn.revision_id = ? ORDER BY coalesce(n.rank, 999999)`)
        .all(food.current_revision_id)
    : [];
  const aliases = db.sql.prepare('SELECT * FROM food_alias WHERE food_id = ? AND deleted_at IS NULL').all(id);
  const revisions = db.sql.prepare('SELECT id, revision, reason, source_type, created_at FROM food_revision WHERE food_id = ? ORDER BY revision').all(id);
  return { ...food, revision, nutrients, portions: getPortions(db, id), aliases, revisions };
}

const NutrientsSchema = z.object(
  Object.fromEntries(CORE_KEYS.map((k) => [k, z.number().min(0).max(100_000).nullable().optional()])) as Record<CoreNutrient, z.ZodOptional<z.ZodNullable<z.ZodNumber>>>,
);

export const CustomFoodSchema = z.object({
  name: z.string().trim().min(1).max(200),
  brand: z.string().trim().max(200).nullable().optional(),
  category: z.string().trim().max(200).nullable().optional(),
  /** Nutrient values are given per this many grams (e.g. label serving size). */
  basis_grams: z.number().positive().max(10_000).default(100),
  nutrients: NutrientsSchema,
  portions: z
    .array(z.object({ label: z.string().trim().min(1).max(100), amount: z.number().positive().default(1), unit: z.string().max(30).nullable().optional(), gram_weight: z.number().positive() }))
    .default([]),
  source: z.enum(['custom', 'label']).default('custom'),
});

function per100(nutrients: Partial<Record<CoreNutrient, number | null | undefined>>, basis: number) {
  const out: Record<string, number | null> = {};
  for (const k of CORE_KEYS) {
    const v = nutrients[k];
    out[k] = v === undefined || v === null ? null : (v * 100) / basis;
  }
  return out;
}

export function createCustomFood(db: Db, input: unknown, actor: Actor = 'user') {
  const r = CustomFoodSchema.safeParse(input);
  if (!r.success) throw new ValidationError(z.prettifyError(r.error));
  const d = r.data;
  const now = new Date().toISOString();
  const foodId = uuidv7();
  const revId = uuidv7();
  const sourceType = d.source === 'label' ? 'source_document' : 'structured_entry';
  db.write(actor, () => {
    insertRow(db, 'food', { id: foodId, name: d.name, brand: d.brand ?? null, category: d.category ?? null, origin: d.source, created_at: now, updated_at: now });
    insertRow(db, 'food_revision', {
      id: revId, food_id: foodId, revision: 1, reason: 'created', source_type: sourceType,
      source_ref: JSON.stringify({ basis_grams: d.basis_grams, entered: d.nutrients }),
      ...per100(d.nutrients, d.basis_grams), energy_method: 'entered', created_at: now,
    });
    db.sql.prepare('UPDATE food SET current_revision_id = ? WHERE id = ?').run(revId, foodId);
    d.portions.forEach((p, i) => addPortion(db, foodId, { ...p, seq: i }, actor));
    if (d.basis_grams !== 100 && !d.portions.length) {
      addPortion(db, foodId, { label: '1 serving', amount: 1, unit: 'serving', gram_weight: d.basis_grams, seq: 0 }, actor);
    }
  });
  return getFood(db, foodId);
}

/** Create a new nutrient revision (old revision stays pinned to past meal items). */
export function reviseFoodNutrients(db: Db, foodId: string, input: { basis_grams?: number; nutrients: Record<string, number | null>; reason?: string }, actor: Actor = 'user') {
  const food = getFood(db, foodId);
  const nutrients = NutrientsSchema.parse(input.nutrients);
  const basis = input.basis_grams ?? 100;
  const prev = (food.revision ?? {}) as Record<string, number | null>;
  const merged: Record<string, number | null> = {};
  for (const k of CORE_KEYS) merged[k] = nutrients[k] === undefined ? (prev[k] ?? null) : nutrients[k] === null ? null : (nutrients[k]! * 100) / basis;
  const now = new Date().toISOString();
  const revId = uuidv7();
  const next = ((db.sql.prepare('SELECT max(revision) m FROM food_revision WHERE food_id = ?').get(foodId) as { m: number }).m ?? 0) + 1;
  db.write(actor, () => {
    insertRow(db, 'food_revision', {
      id: revId, food_id: foodId, revision: next, reason: input.reason ?? 'user override', source_type: 'structured_entry',
      source_ref: JSON.stringify({ basis_grams: basis, entered: nutrients, previous_revision_id: food.current_revision_id }),
      ...merged, energy_method: 'entered', created_at: now,
    });
    // Carry forward the detailed nutrient profile; overridden core values supersede it.
    if (food.current_revision_id) {
      db.sql.prepare(`INSERT INTO food_nutrient (revision_id, nutrient_id, amount, derivation)
        SELECT ?, nutrient_id, amount, derivation FROM food_nutrient WHERE revision_id = ?`).run(revId, food.current_revision_id);
    }
    updateRow(db, 'food', foodId, { current_revision_id: revId }, actor, input.reason ?? 'nutrient revision');
  });
  return getFood(db, foodId);
}

export function addPortion(db: Db, foodId: string, p: { label: string; amount?: number; unit?: string | null; gram_weight: number; seq?: number }, actor: Actor = 'user') {
  const now = new Date().toISOString();
  const id = uuidv7();
  const unit = p.unit ? normalizeUnit(p.unit) ?? p.unit.toLowerCase() : unitFromPortionText(p.label);
  db.write(actor, () =>
    insertRow(db, 'food_portion', {
      id, food_id: foodId, label: p.label, amount: p.amount ?? 1, unit, gram_weight: p.gram_weight,
      source: actor === 'importer' ? 'usda' : 'user', seq: p.seq ?? 100, created_at: now, updated_at: now,
    }),
  );
  return getRow(db, 'food_portion', id);
}

// ALIASES ---------------------------------------------------------------------------------

export const AliasSchema = z.object({
  phrase: z.string().trim().min(1).max(100),
  target_kind: z.enum(['food', 'template']),
  food_id: z.string().nullable().optional(),
  template_id: z.string().nullable().optional(),
  default_quantity: z.number().positive().nullable().optional(),
  default_unit: z.string().max(30).nullable().optional(),
  portion_id: z.string().nullable().optional(),
});

export interface AliasRow {
  id: string;
  phrase: string;
  phrase_norm: string;
  target_kind: 'food' | 'template';
  food_id: string | null;
  template_id: string | null;
  default_quantity: number | null;
  default_unit: string | null;
  portion_id: string | null;
}

export function findAlias(db: Db, phrase: string): AliasRow | undefined {
  return db.sql.prepare('SELECT * FROM food_alias WHERE phrase_norm = ? AND deleted_at IS NULL').get(normalizePhrase(phrase)) as AliasRow | undefined;
}

export function listAliases(db: Db) {
  return db.sql
    .prepare(`SELECT a.*, f.name AS food_name, t.name AS template_name FROM food_alias a
      LEFT JOIN food f ON f.id = a.food_id LEFT JOIN meal_template t ON t.id = a.template_id
      WHERE a.deleted_at IS NULL ORDER BY a.use_count DESC, a.phrase`)
    .all();
}

/** Create or redefine an alias. Redefinition is an audited update, never a silent overwrite. */
export function upsertAlias(db: Db, input: unknown, actor: Actor = 'user') {
  const r = AliasSchema.safeParse(input);
  if (!r.success) throw new ValidationError(z.prettifyError(r.error));
  const d = r.data;
  if (d.target_kind === 'food' && !d.food_id) throw new ValidationError('food_id required');
  if (d.target_kind === 'template' && !d.template_id) throw new ValidationError('template_id required');
  const phrase_norm = normalizePhrase(d.phrase);
  if (!phrase_norm) throw new ValidationError('phrase is empty');
  const now = new Date().toISOString();
  const existing = findAlias(db, d.phrase);
  const row = {
    phrase: d.phrase, phrase_norm, target_kind: d.target_kind,
    food_id: d.target_kind === 'food' ? d.food_id : null,
    template_id: d.target_kind === 'template' ? d.template_id : null,
    default_quantity: d.default_quantity ?? null, default_unit: d.default_unit ?? null, portion_id: d.portion_id ?? null,
    confirmed: 1,
  };
  if (existing) return updateRow(db, 'food_alias', existing.id, row, actor, 'alias redefined');
  const id = uuidv7();
  db.write(actor, () => insertRow(db, 'food_alias', { id, ...row, created_at: now, updated_at: now }));
  return getRow(db, 'food_alias', id);
}

export function touchAlias(db: Db, id: string) {
  db.write('system', () =>
    db.sql.prepare('UPDATE food_alias SET use_count = use_count + 1, last_used_at = ? WHERE id = ?').run(new Date().toISOString(), id),
  );
}

export function deleteAlias(db: Db, id: string, actor: Actor = 'user') {
  return updateRow(db, 'food_alias', id, { deleted_at: new Date().toISOString() }, actor, 'alias removed');
}

/** Hide a food from search. Past meal items keep referencing it. */
export function setFoodArchived(db: Db, id: string, archived: boolean, actor: Actor = 'user') {
  return updateRow(db, 'food', id, { archived_at: archived ? new Date().toISOString() : null }, actor, archived ? 'archived' : 'unarchived');
}
