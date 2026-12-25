import { z } from 'zod';
import type { Db } from '../db/connection.ts';
import { uuidv7 } from '../../shared/ids.ts';
import { evidenceLevel, type Actor, type SourceType } from '../../shared/provenance.ts';
import { ObsBaseSchema } from '../../shared/schemas.ts';
import { getRow, insertRow, resolveTime, softDelete, updateRow } from '../domain/observations.ts';
import { getSettings } from '../settings.ts';
import { NotFoundError, ValidationError } from '../errors.ts';
import { getPortions, CORE_KEYS, type CoreNutrient } from './foods.ts';
import { resolveGrams } from './portions.ts';
import { normalizeUnit } from '../../shared/units.ts';

export const MealItemInputSchema = z.object({
  food_id: z.string().min(1),
  quantity: z.number().min(0).max(100_000),
  unit: z.string().max(30).nullable().optional(),
  portion_id: z.string().nullable().optional(),
  preparation: z.string().max(200).nullable().optional(),
  input_text: z.string().max(500).nullable().optional(),
  certainty: z.enum(['known', 'inferred', 'ambiguous']).optional(),
  note: z.string().max(2000).nullable().optional(),
});
export type MealItemInput = z.infer<typeof MealItemInputSchema>;

export const MealInputSchema = ObsBaseSchema.extend({
  name: z.string().max(200).nullable().optional(),
  slot: z.enum(['breakfast', 'lunch', 'dinner', 'snack']).nullable().optional(),
  template_id: z.string().nullable().optional(),
  items: z.array(MealItemInputSchema).max(100).default([]),
});

export interface MealRow {
  id: string; observed_at: string; local_date: string; tz: string; time_precision: string; source_type: string;
  certainty: string; raw_input_id: string | null; note: string | null; name: string | null;
  slot: 'breakfast' | 'lunch' | 'dinner' | 'snack' | null; template_id: string | null; created_at: string; updated_at: string; deleted_at: string | null;
}
export interface MealItemView {
  id: string; meal_id: string; seq: number; food_id: string; food_revision_id: string; quantity: number; unit: string;
  portion_id: string | null; grams: number; preparation: string | null; certainty: string; input_text: string | null; note: string | null;
  food_name: string; brand: string | null; origin: string; dataset: string | null; portion_label: string | null;
  energy_kcal: number | null; protein_g: number | null; fat_g: number | null; carb_g: number | null; fiber_g: number | null; sugars_g: number | null; [k: string]: unknown;
}
export interface TemplateRow { id: string; name: string; note: string | null; created_at: string; updated_at: string; archived_at: string | null }
export interface TemplateItemRow { id: string; template_id: string; seq: number; food_id: string; quantity: number; unit: string; portion_id: string | null; grams: number; preparation: string | null; food_name: string }

interface ResolvedItem {
  food_id: string;
  food_revision_id: string;
  quantity: number;
  unit: string;
  portion_id: string | null;
  grams: number;
  certainty: 'known' | 'inferred' | 'ambiguous';
}

export function resolveItem(db: Db, it: MealItemInput): ResolvedItem & { explanation: string } {
  const food = db.sql.prepare('SELECT id, current_revision_id FROM food WHERE id = ?').get(it.food_id) as { id: string; current_revision_id: string | null } | undefined;
  if (!food) throw new NotFoundError(`food ${it.food_id} not found`);
  if (!food.current_revision_id) throw new ValidationError(`food ${it.food_id} has no nutrient data`);
  const portions = getPortions(db, food.id);
  let unit = it.unit ? normalizeUnit(it.unit) ?? it.unit : null;
  let res;
  if (it.portion_id) {
    const p = portions.find((x) => x.id === it.portion_id);
    if (!p) throw new ValidationError('portion does not belong to food');
    res = { grams: (it.quantity / p.amount) * p.gram_weight, portion_id: p.id, certainty: 'known' as const, explanation: `${it.quantity} × ${p.label}` };
    unit = unit ?? p.unit ?? 'portion';
  } else {
    res = resolveGrams(it.quantity, unit, portions);
    if ('error' in res) throw new ValidationError(res.error);
  }
  return {
    food_id: food.id,
    food_revision_id: food.current_revision_id,
    quantity: it.quantity,
    unit: unit ?? (res.portion_id ? portions.find((p) => p.id === res.portion_id)?.unit ?? 'each' : 'each'),
    portion_id: res.portion_id,
    grams: res.grams,
    certainty: it.certainty ?? res.certainty,
    explanation: res.explanation,
  };
}

function insertItems(db: Db, mealId: string, items: MealItemInput[], startSeq = 0) {
  const now = new Date().toISOString();
  items.forEach((it, i) => {
    const r = resolveItem(db, it);
    insertRow(db, 'meal_item', {
      id: uuidv7(), meal_id: mealId, seq: startSeq + i, food_id: r.food_id, food_revision_id: r.food_revision_id,
      quantity: r.quantity, unit: r.unit, portion_id: r.portion_id, grams: r.grams, preparation: it.preparation ?? null,
      certainty: r.certainty, input_text: it.input_text ?? null, note: it.note ?? null, created_at: now, updated_at: now,
    });
  });
}

export function createMeal(db: Db, input: unknown, actor: Actor = 'user') {
  const r = MealInputSchema.safeParse(input);
  if (!r.success) throw new ValidationError(z.prettifyError(r.error));
  const d = r.data;
  const tz = getSettings(db)['app.timezone'];
  const time = resolveTime(d, tz);
  const source_type: SourceType = d.source_type ?? 'structured_entry';
  const now = new Date().toISOString();
  const id = uuidv7();
  db.write(actor, () => {
    insertRow(db, 'meal', {
      id, ...time, tz, source_type, evidence_level: evidenceLevel(source_type), source_ref: d.source_ref ?? null,
      certainty: d.certainty ?? 'known', raw_input_id: d.raw_input_id ?? null, note: d.note ?? null,
      name: d.name ?? null, slot: d.slot ?? null, template_id: d.template_id ?? null, created_at: now, updated_at: now,
    });
    insertItems(db, id, d.items);
  });
  return getMeal(db, id);
}

export function addMealItems(db: Db, mealId: string, items: unknown, actor: Actor = 'user') {
  const parsed = z.array(MealItemInputSchema).parse(items);
  getRow(db, 'meal', mealId);
  const max = (db.sql.prepare('SELECT max(seq) m FROM meal_item WHERE meal_id = ?').get(mealId) as { m: number | null }).m ?? -1;
  db.write(actor, () => insertItems(db, mealId, parsed, max + 1));
  return getMeal(db, mealId);
}

export function updateMealItem(db: Db, itemId: string, patch: unknown, actor: Actor = 'user', reason?: string) {
  const p = MealItemInputSchema.partial().parse(patch);
  const existing = getRow<Record<string, unknown>>(db, 'meal_item', itemId);
  const changesQty = p.quantity !== undefined || p.unit !== undefined || p.portion_id !== undefined || p.food_id !== undefined;
  const data: Record<string, unknown> = { preparation: p.preparation, note: p.note, certainty: p.certainty };
  if (changesQty) {
    const foodChanged = p.food_id !== undefined && p.food_id !== existing.food_id;
    const r = resolveItem(db, {
      food_id: (p.food_id ?? existing.food_id) as string,
      quantity: p.quantity ?? (existing.quantity as number),
      unit: p.unit !== undefined ? p.unit : p.portion_id ? null : (existing.unit as string),
      portion_id: p.portion_id !== undefined ? p.portion_id : p.unit !== undefined || foodChanged ? null : (existing.portion_id as string | null),
    });
    Object.assign(data, { food_id: r.food_id, quantity: r.quantity, unit: r.unit, portion_id: r.portion_id, grams: r.grams });
    // Keep the pinned nutrient revision unless the food itself changed.
    if (foodChanged) data.food_revision_id = r.food_revision_id;
    if (p.certainty === undefined) data.certainty = 'known';
  }
  updateRow(db, 'meal_item', itemId, data, actor, reason);
  return getMeal(db, existing.meal_id as string);
}

export function deleteMealItem(db: Db, itemId: string, actor: Actor = 'user') {
  const it = softDelete(db, 'meal_item', itemId, actor) as { meal_id: string };
  return getMeal(db, it.meal_id);
}

export function updateMeal(db: Db, id: string, patch: unknown, actor: Actor = 'user') {
  const p = MealInputSchema.omit({ items: true }).partial().parse(patch);
  const existing = getRow<{ tz: string }>(db, 'meal', id);
  const data: Record<string, unknown> = { name: p.name, slot: p.slot, note: p.note };
  if (p.observed_at || p.local_date) Object.assign(data, resolveTime({ observed_at: p.observed_at, local_date: p.observed_at ? undefined : p.local_date }, existing.tz));
  updateRow(db, 'meal', id, data, actor);
  return getMeal(db, id);
}

const nutrientSum = CORE_KEYS.map((k) => `sum(mi.grams / 100.0 * r.${k}) AS ${k}`).join(', ');
const nutrientMissing = `sum(CASE WHEN r.energy_kcal IS NULL THEN 1 ELSE 0 END) AS items_missing_energy`;

export function getMeal(db: Db, id: string) {
  const meal = getRow<MealRow>(db, 'meal', id);
  const items = db.sql
    .prepare(
      `SELECT mi.*, f.name AS food_name, f.brand, f.origin, f.dataset, p.label AS portion_label,
        ${CORE_KEYS.map((k) => `mi.grams / 100.0 * r.${k} AS ${k}`).join(', ')}
       FROM meal_item mi JOIN food f ON f.id = mi.food_id JOIN food_revision r ON r.id = mi.food_revision_id
       LEFT JOIN food_portion p ON p.id = mi.portion_id
       WHERE mi.meal_id = ? AND mi.deleted_at IS NULL ORDER BY mi.seq`,
    )
    .all(id) as MealItemView[];
  const totals: Record<string, number | null> = {};
  for (const k of CORE_KEYS) {
    const vals = items.map((i) => i[k] as number | null);
    totals[k] = vals.some((v) => v !== null) ? vals.reduce<number>((a, v) => a + (v ?? 0), 0) : null;
  }
  return { ...meal, items, totals };
}

export function listMeals(db: Db, from: string, to: string) {
  const ids = db.sql
    .prepare(`SELECT id FROM meal WHERE deleted_at IS NULL AND local_date BETWEEN ? AND ? ORDER BY observed_at`)
    .all(from, to) as { id: string }[];
  return ids.map((r) => getMeal(db, r.id));
}

export interface DayNutrition {
  local_date: string;
  meals: number;
  items: number;
  items_missing_energy: number;
  food_log_status: 'unknown' | 'partial' | 'complete';
  totals: Record<CoreNutrient, number | null>;
}

/** Daily nutrient totals derived from meal records (never stored; always reproducible). */
export function dailyNutrition(db: Db, from: string, to: string): DayNutrition[] {
  const rows = db.sql
    .prepare(
      `SELECT m.local_date, count(DISTINCT m.id) AS meals, count(mi.id) AS items, ${nutrientMissing}, ${nutrientSum},
        coalesce(d.food_log_status, 'unknown') AS food_log_status
       FROM meal m JOIN meal_item mi ON mi.meal_id = m.id AND mi.deleted_at IS NULL
       JOIN food_revision r ON r.id = mi.food_revision_id
       LEFT JOIN day_record d ON d.local_date = m.local_date
       WHERE m.deleted_at IS NULL AND m.local_date BETWEEN ? AND ?
       GROUP BY m.local_date ORDER BY m.local_date`,
    )
    .all(from, to) as Record<string, unknown>[];
  return rows.map((r) => ({
    local_date: r.local_date as string,
    meals: r.meals as number,
    items: r.items as number,
    items_missing_energy: r.items_missing_energy as number,
    food_log_status: r.food_log_status as DayNutrition['food_log_status'],
    totals: Object.fromEntries(CORE_KEYS.map((k) => [k, r[k] as number | null])) as DayNutrition['totals'],
  }));
}

// TEMPLATES ("usual breakfast") --------------------------------------------------------------

export function createTemplateFromMeal(db: Db, mealId: string, name: string, actor: Actor = 'user') {
  const meal = getMeal(db, mealId);
  if (!meal.items.length) throw new ValidationError('meal has no items');
  const id = uuidv7();
  const now = new Date().toISOString();
  db.write(actor, () => {
    insertRow(db, 'meal_template', { id, name: name.trim(), created_at: now, updated_at: now });
    meal.items.forEach((it, i) =>
      insertRow(db, 'meal_template_item', {
        id: uuidv7(), template_id: id, seq: i, food_id: it.food_id, quantity: it.quantity, unit: it.unit,
        portion_id: it.portion_id, grams: it.grams, preparation: it.preparation, created_at: now, updated_at: now,
      }),
    );
  });
  return getTemplate(db, id);
}

export function getTemplate(db: Db, id: string) {
  const t = getRow<TemplateRow>(db, 'meal_template', id);
  const items = db.sql
    .prepare(`SELECT ti.*, f.name AS food_name FROM meal_template_item ti JOIN food f ON f.id = ti.food_id WHERE ti.template_id = ? ORDER BY ti.seq`)
    .all(id) as TemplateItemRow[];
  return { ...t, items };
}

export function listTemplates(db: Db) {
  const rows = db.sql
    .prepare(`SELECT t.id, (SELECT count(*) FROM meal m WHERE m.template_id = t.id AND m.deleted_at IS NULL) AS uses
      FROM meal_template t WHERE t.archived_at IS NULL ORDER BY uses DESC, t.name`)
    .all() as { id: string }[];
  return rows.map((r) => getTemplate(db, r.id));
}

/** Instantiate a template as a new meal. Uses the template's stored quantities and grams. */
export function mealFromTemplate(db: Db, templateId: string, base: Record<string, unknown>, actor: Actor = 'user') {
  const t = getTemplate(db, templateId);
  return createMeal(db, {
    ...base,
    name: base.name ?? t.name,
    template_id: templateId,
    items: t.items.map((it) => ({ food_id: it.food_id, quantity: it.quantity, unit: it.unit, portion_id: it.portion_id, preparation: it.preparation })),
  }, actor);
}

/** Copy all meals of one day into another day (e.g. "same as yesterday"). */
export function copyDayMeals(db: Db, fromDate: string, toDate: string, actor: Actor = 'user', slot?: string) {
  const meals = listMeals(db, fromDate, fromDate).filter((m) => !slot || m.slot === slot);
  return db.write(actor, () =>
    meals.map((m) =>
      createMeal(db, {
        local_date: toDate,
        name: m.name,
        slot: m.slot,
        template_id: m.template_id,
        source_ref: { copied_from_meal: m.id },
        items: m.items.map((it) => ({ food_id: it.food_id, quantity: it.quantity, unit: it.unit, portion_id: it.portion_id, preparation: it.preparation })),
      }, actor),
    ),
  );
}

export function deleteMeal(db: Db, id: string, actor: Actor = 'user') {
  return softDelete(db, 'meal', id, actor);
}
