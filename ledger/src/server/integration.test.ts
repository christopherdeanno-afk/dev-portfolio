import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { mkdtempSync, rmSync, existsSync, readdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import yauzl from 'yauzl';
import { openDb, type Db } from './db/connection.ts';
import { loadConfig, type Config } from './config.ts';
import { updateSettings } from './settings.ts';
import { importFoods, type FdcFood } from './nutrition/usda.ts';
import { interpret, submit } from './ask/interpret.ts';
import { createObservation, updateObservation, historyOf } from './domain/observations.ts';
import { dailyNutrition, listMeals, createTemplateFromMeal } from './nutrition/meals.ts';
import { findAlias, upsertAlias, searchFoods } from './nutrition/foods.ts';
import { progress } from './domain/summary.ts';
import { timeline } from './domain/timeline.ts';
import { backupNow, listBackups, selectForPruning } from './backup/backup.ts';
import { exportAll } from './backup/export.ts';
import { todayLocal } from '../shared/time.ts';
import { startPhase, phaseOn } from './domain/records.ts';
import type { Action } from '../shared/ask.ts';

const nut = (id: number, name: string, unitName: string, amount: number) => ({ nutrient: { id, name, unitName }, amount });
const FOODS: FdcFood[] = [
  { fdcId: 1, description: 'Egg, whole, raw, fresh', foodNutrients: [nut(1008, 'Energy', 'kcal', 143), nut(1003, 'Protein', 'g', 12.6), nut(1004, 'Total lipid (fat)', 'g', 9.5), nut(1005, 'Carbohydrate', 'g', 0.7)], foodPortions: [{ value: 1, measureUnit: { name: 'undetermined' }, modifier: 'large', gramWeight: 50, sequenceNumber: 1 }] },
  { fdcId: 2, description: 'Butter, salted', foodNutrients: [nut(1008, 'Energy', 'kcal', 717), nut(1003, 'Protein', 'g', 0.85), nut(1004, 'Total lipid (fat)', 'g', 81.1), nut(1005, 'Carbohydrate', 'g', 0.06)], foodPortions: [{ value: 1, measureUnit: { name: 'undetermined' }, modifier: 'tbsp', gramWeight: 14.2, sequenceNumber: 1 }, { value: 1, measureUnit: { name: 'undetermined' }, modifier: 'cup', gramWeight: 227, sequenceNumber: 2 }] },
  { fdcId: 3, description: 'Pork, cured, bacon, cooked, pan-fried', foodNutrients: [nut(1008, 'Energy', 'kcal', 541), nut(1003, 'Protein', 'g', 37), nut(1004, 'Total lipid (fat)', 'g', 42), nut(1005, 'Carbohydrate', 'g', 1.4)], foodPortions: [{ value: 1, measureUnit: { name: 'undetermined' }, modifier: 'slice', gramWeight: 8, sequenceNumber: 1 }] },
  { fdcId: 4, description: 'Beef, ribeye, steak, cooked', foodNutrients: [nut(2048, 'Energy (Atwater Specific Factors)', 'kcal', 290), nut(1003, 'Protein', 'g', 24), nut(1004, 'Total lipid (fat)', 'g', 21)], foodPortions: [] },
];

let dir: string, cfg: Config, db: Db, today: string;

beforeAll(() => {
  dir = mkdtempSync(join(tmpdir(), 'ledger-test-'));
  cfg = loadConfig({ LEDGER_DATA_DIR: dir } as NodeJS.ProcessEnv);
  db = openDb(cfg.dbFile);
  updateSettings(db, { 'app.timezone': 'America/Chicago' });
  importFoods(db, 'fdc_sr_legacy_2018_04', FOODS, 'test-batch');
  today = todayLocal('America/Chicago');
});
afterAll(() => {
  db.close();
  rmSync(dir, { recursive: true, force: true });
});

describe('logging flow', () => {
  it('imports USDA foods with energy provenance', () => {
    const r = db.sql.prepare(`SELECT energy_method, energy_kcal FROM food_revision r JOIN food f ON f.id = r.food_id WHERE f.external_id = '4'`).get() as { energy_method: string; energy_kcal: number };
    expect(r).toEqual({ energy_method: 'usda_atwater_specific_2048', energy_kcal: 290 });
    expect(searchFoods(db, 'bacon')[0]!.name).toMatch(/bacon/);
  });

  it('re-import of unchanged data creates no new revisions', () => {
    const stats = importFoods(db, 'fdc_sr_legacy_2018_04', FOODS, 'test-batch-2');
    expect(stats).toMatchObject({ inserted: 0, unchanged: 4 });
  });

  it('interprets the breakfast sentence and computes grams deterministically', () => {
    const p = interpret(db, '4 eggs fried in 2 tbsp butter and six pieces of bacon');
    expect(p.mode).toBe('log');
    const meal = p.actions.find((a) => a.kind === 'meal')!;
    if (meal.kind !== 'meal') throw new Error();
    const [eggs, butter, bacon] = meal.data.items;
    expect(eggs!.grams).toBe(200);
    expect(butter!.grams).toBeCloseTo(28.4);
    expect(bacon!.food_name).toMatch(/bacon/i);
    // "pieces" of bacon → no piece portion; slice used, flagged as inferred.
    expect(bacon!.grams).toBe(48);
    expect(eggs!.certainty).toBe('ambiguous'); // first time: food identity came from search
  });

  it('submit stores raw input, creates the meal, and learns aliases', () => {
    const p = interpret(db, '4 eggs fried in 2 tbsp butter and six pieces of bacon');
    const res = submit(db, { text: p.text, date: p.date, actions: p.actions, save_note: false });
    expect(res.created[0]!.kind).toBe('meal');
    const raw = db.sql.prepare('SELECT text, status FROM raw_input WHERE id = ?').get(res.raw_input_id);
    expect(raw).toEqual({ text: '4 eggs fried in 2 tbsp butter and six pieces of bacon', status: 'applied' });
    expect(findAlias(db, 'eggs')?.food_id).toBeTruthy();
    const day = dailyNutrition(db, today, today)[0]!;
    expect(day.totals.energy_kcal).toBeCloseTo(200 * 1.43 + 28.4 * 7.17 + 48 * 5.41, 1);
    // Second time the phrase is known deterministically.
    const again = interpret(db, '4 eggs');
    const it2 = (again.actions[0] as Extract<Action, { kind: 'meal' }>).data.items[0]!;
    expect(it2.via).toBe('alias');
    expect(it2.certainty).toBe('known');
  });

  it('saved meals become one-phrase entries', () => {
    const meal = listMeals(db, today, today)[0]!;
    const t = createTemplateFromMeal(db, meal.id, 'usual breakfast');
    upsertAlias(db, { phrase: 'usual breakfast', target_kind: 'template', template_id: t.id });
    const p = interpret(db, 'usual breakfast');
    expect(p.actions[0]).toMatchObject({ kind: 'meal', certainty: 'known' });
    submit(db, { text: p.text, date: p.date, actions: p.actions, save_note: false });
    expect(listMeals(db, today, today)).toHaveLength(2);
  });

  it('logs symptoms + bowel + weight from free text with provenance', () => {
    const p = interpret(db, "really tired, bloated and haven't shit in two days");
    expect(p.actions.map((a) => a.kind).sort()).toEqual(['symptom', 'symptom', 'symptom']);
    expect(p.suggest_note).toBe(true);
    const r = submit(db, { text: p.text, date: p.date, actions: p.actions, save_note: true });
    const s = db.sql.prepare(`SELECT source_type, evidence_level, raw_input_id FROM symptom_observation WHERE raw_input_id = ?`).all(r.raw_input_id);
    expect(s).toHaveLength(3);
    expect(s[0]).toMatchObject({ source_type: 'deterministic_parse', evidence_level: 2 });
    expect(r.created.some((c) => c.kind === 'note')).toBe(true);
  });
});

describe('corrections and audit', () => {
  it('a corrected weight keeps the original in the audit history', () => {
    const w = createObservation(db, 'weight', { value: 298, unit: 'lb', context: 'am' });
    const fixed = updateObservation(db, 'weight', w.id as string, { value: 288 }, 'user', 'typo');
    expect(fixed.value).toBe(288);
    expect(fixed.weight_kg).toBeCloseTo(288 * 0.45359237, 6);
    const h = historyOf(db, 'weight_observation', w.id as string);
    expect(h.map((e) => e.action)).toEqual(['insert', 'update']);
    expect(h[1]!.before.value).toBe(298);
    expect(h[1]!.after.value).toBe(288);
    expect(h[1]!.reason).toBe('typo');
  });

  it('progress uses the first measured weight as baseline', () => {
    const p = progress(db);
    expect(p.baseline?.weight_lb).toBeCloseTo(288, 6);
    expect(p.goal_total_loss_lb).toBe(190);
    expect(p.target_weight_lb).toBeCloseTo(98, 6);
  });
});

describe('questions (no LLM)', () => {
  it('answers calorie and weight questions deterministically', () => {
    const a = interpret(db, 'how many calories today?').answer!;
    expect(a.tier).toBe(0);
    expect(a.handler).toBe('nutrition');
    expect(a.caveats.join(' ')).toMatch(/not marked complete/);
    expect(interpret(db, 'what did I weigh this morning').answer!.text).toMatch(/288/);
    expect(interpret(db, 'how much have I lost').answer!.handler).toBe('progress');
    expect(interpret(db, 'find bloated').answer!.evidence.length).toBeGreaterThan(0);
  });
  it('timeline search finds free text', () => {
    expect(timeline(db, { q: 'tired' }).length).toBeGreaterThan(0);
  });
});

describe('phases', () => {
  it('starting a new phase closes the previous one', () => {
    startPhase(db, { phase_type_id: 'mixed', start_date: '2026-01-01' });
    startPhase(db, { phase_type_id: 'strict_carnivore', start_date: '2026-03-01' });
    expect(phaseOn(db, '2026-02-15')?.phase_type_id).toBe('mixed');
    expect(phaseOn(db, '2026-03-02')?.phase_type_id).toBe('strict_carnivore');
  });
});

describe('backup and export', () => {
  it('writes a verified compressed backup', async () => {
    const m = await backupNow(db, cfg, 'manual');
    expect(m.integrity).toBe('ok');
    expect(m.row_counts.meal).toBe(2);
    expect(listBackups(cfg.backupDir)[0]!.file).toBe(m.file);
  });

  it('retention keeps recent, daily, weekly, monthly; never manual', () => {
    const items = Array.from({ length: 400 }, (_, i) => ({ file: `a${i}`, kind: 'auto', created_at: new Date(Date.UTC(2026, 0, 1) + i * 6 * 3600_000).toISOString() }));
    items.push({ file: 'manual', kind: 'manual', created_at: '2025-01-01T00:00:00.000Z' });
    const del = new Set(selectForPruning(items));
    expect(del.has('manual')).toBe(false);
    expect(del.has('a399')).toBe(false);
    const kept = items.filter((i) => !del.has(i.file) && i.kind === 'auto');
    const months = new Set(items.filter((i) => i.kind === 'auto').map((i) => i.created_at.slice(0, 7)));
    expect(new Set(kept.map((i) => i.created_at.slice(0, 7)))).toEqual(months); // every month keeps one
    expect(kept.length).toBeLessThan(45);
  });

  it('exports CSV/JSONL with manifest and README', async () => {
    const { file, counts } = await exportAll(db, cfg);
    expect(existsSync(file)).toBe(true);
    expect(counts.meal).toBe(2);
    expect(counts.food).toBe(3); // only referenced foods (eggs, butter, bacon); ribeye excluded
    const names = await new Promise<string[]>((res, rej) => {
      const out: string[] = [];
      yauzl.open(file, { lazyEntries: true }, (e, z) => {
        if (e || !z) return rej(e);
        z.readEntry();
        z.on('entry', (en: yauzl.Entry) => { out.push(en.fileName); z.readEntry(); });
        z.on('end', () => res(out));
      });
    });
    expect(names).toEqual(expect.arrayContaining(['README.md', 'manifest.json', 'schema.sql', 'data/weight_observation.csv', 'data/audit_event.jsonl', 'data/raw_input.csv']));
    expect(names.some((n) => n.includes('device'))).toBe(false);
    expect(readdirSync(cfg.exportDir).some((f) => f.startsWith('.work'))).toBe(false);
  });
});
