import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { openDb, type Db } from '../db/connection.ts';
import { loadConfig, type Config } from '../config.ts';
import { updateSettings } from '../settings.ts';
import { importFoods, type FdcFood } from '../nutrition/usda.ts';
import { createMeal } from '../nutrition/meals.ts';
import { startPhase } from '../domain/records.ts';
import { chunkDocument, cleanText, docKeyFromFilename, importResearch, locateQuote, searchResearch } from '../research/corpus.ts';
import { classifyFood, planDay, setFoodPlanStatus } from './carnivore.ts';
import { answerQuestion } from '../ask/answer.ts';

const DOC = `# The Metabolic Imperative
## Introduction
Seed oils are unstable. The dietary supply of unstable polyunsaturated fats must be entirely halted.
Prioritizing the ingestion of stearic acid, butyric acid, oleic acid, EPA, and DHA restores function.
| Fatty Acid | Sources |
|---|---|
| Stearic | Beef Tallow, Cocoa Butter |
## Terrain Restoration
### Phase 1: Acute Inflammatory Resolution (Days 1 to 14)
The healing process begins the moment the exogenous oxidative assault is halted.
`;

describe('research corpus', () => {
  it('cleans chat-export markup without touching normal text', () => {
    expect(cleanText('the \uE200entity\uE202["organization","Senate Select Committee","us senate"]\uE201 said. \uE200cite\uE202turn20view2\uE202turn16view0\uE201 Next')).toBe('the Senate Select Committee said. Next');
  });
  it('chunk offsets point exactly into the original, with heading paths', () => {
    const chunks = chunkDocument(DOC);
    for (const c of chunks) expect(DOC.slice(c.char_start, c.char_end)).toBe(c.text);
    expect(chunks.at(-1)!.heading_path).toBe('The Metabolic Imperative › Terrain Restoration › Phase 1: Acute Inflammatory Resolution (Days 1 to 14)');
    expect(chunks.some((c) => c.text.includes('| Stearic | Beef Tallow, Cocoa Butter |'))).toBe(true);
  });
  it('stable document keys across re-downloads', () => {
    expect(docKeyFromFilename('healty lipids(4).txt')).toBe('healty-lipids');
    expect(docKeyFromFilename('first viewpoint:diet evolution(3).txt')).toBe('first-viewpoint-diet-evolution');
    expect(docKeyFromFilename('diet bs 2.0(4).md')).toBe('diet-bs-2-0');
  });
});

describe('carnivore food classification', () => {
  const c = (name: string, category: string | null = null) => classifyFood({ name, category });
  it('animal foods on plan, plants and seed oils off', () => {
    expect(c('Butter, salted', 'Dairy and Egg Products')).toMatchObject({ status: 'on_plan', group: 'animal_fat' });
    expect(c('Beef, ground, 80% lean meat / 20% fat, patty, cooked, pan-broiled', 'Beef Products').status).toBe('on_plan');
    expect(c('Milk, whole, 3.25% milkfat, with added vitamin D', 'Dairy and Egg Products').status).toBe('on_plan');
    expect(c('Oil, soybean, salad or cooking', 'Fats and Oils')).toMatchObject({ status: 'off_plan', group: 'seed_oil' });
    expect(c('Margarine, regular, 80% fat', 'Fats and Oils').group).toBe('seed_oil');
    expect(c('Egg, whole, fried with oil', 'Eggs and omelets')).toMatchObject({ status: 'off_plan', group: 'likely_seed_oil', certainty: 'inferred' });
    expect(c('Broccoli, raw', 'Vegetables and Vegetable Products')).toMatchObject({ status: 'off_plan', certainty: 'known' });
    expect(c('Peanut butter, smooth style', 'Legumes and Legume Products').status).toBe('off_plan');
    expect(c('Almond milk, unsweetened', 'Plant-based milk').status).toBe('off_plan');
    expect(c('Ice cream, vanilla', 'Dairy and Egg Products').status).toBe('off_plan');
    expect(c('Beverages, coffee, brewed', 'Beverages').status).toBe('not_covered');
  });
  it('olive oil and cocoa butter are the user’s explicit exceptions', () => {
    expect(c('Oil, olive, salad or cooking', 'Fats and Oils')).toMatchObject({ status: 'on_plan', group: 'exception_fat' });
    expect(c('Oil, cocoa butter', 'Fats and Oils').status).toBe('on_plan');
  });
});

const nut = (id: number, amount: number) => ({ nutrient: { id, name: String(id), unitName: id === 1008 ? 'kcal' : 'g' }, amount });
const FOODS: FdcFood[] = [
  { fdcId: 1, description: 'Butter, salted', foodCategory: { description: 'Dairy and Egg Products' }, foodNutrients: [nut(1008, 717), nut(1004, 81), nut(1003, 0.9), nut(1005, 0.1), nut(1269, 2.7), nut(1266, 9.8), nut(1259, 2.5), nut(1268, 19.9)], foodPortions: [{ value: 1, measureUnit: { name: 'undetermined' }, modifier: 'tbsp', gramWeight: 14.2 }] },
  { fdcId: 2, description: 'Oil, soybean, salad or cooking', foodCategory: { description: 'Fats and Oils' }, foodNutrients: [nut(1008, 884), nut(1004, 100), nut(1269, 51)], foodPortions: [{ value: 1, measureUnit: { name: 'undetermined' }, modifier: 'tbsp', gramWeight: 13.6 }] },
  { fdcId: 3, description: 'Beverages, coffee, brewed', foodCategory: { description: 'Beverages' }, foodNutrients: [nut(1008, 1), nut(1004, 0), nut(1003, 0.1)], foodPortions: [{ value: 1, measureUnit: { name: 'undetermined' }, modifier: 'cup', gramWeight: 237 }] },
];

let dir: string, cfg: Config, db: Db, ids: Record<string, string>;
beforeAll(() => {
  dir = mkdtempSync(join(tmpdir(), 'ledger-plan-'));
  cfg = loadConfig({ LEDGER_DATA_DIR: dir } as NodeJS.ProcessEnv);
  db = openDb(cfg.dbFile);
  updateSettings(db, { 'app.timezone': 'America/Chicago' });
  importFoods(db, 'fdc_sr_legacy_2018_04', FOODS, 'b');
  ids = Object.fromEntries((db.sql.prepare('SELECT external_id, id FROM food').all() as { external_id: string; id: string }[]).map((r) => [r.external_id, r.id]));
});
afterAll(() => {
  db.close();
  rmSync(dir, { recursive: true, force: true });
});

describe('research library + plan check', () => {
  it('imports, versions, searches and locates quotes', () => {
    const r1 = importResearch(db, cfg, { filename: 'healty lipids(4).txt', data: Buffer.from(DOC) });
    expect(r1).toMatchObject({ status: 'imported', document: { role: 'foundational', doc_key: 'healty-lipids', version: 1 } });
    expect(importResearch(db, cfg, { filename: 'healty lipids(5).txt', data: Buffer.from(DOC) }).status).toBe('unchanged');
    const r2 = importResearch(db, cfg, { filename: 'healty lipids.txt', data: Buffer.from(DOC + '\nNew paragraph about tallow.\n') });
    expect(r2).toMatchObject({ status: 'new_version', document: { version: 2 } });
    expect(searchResearch(db, 'stearic acid')[0]!.text).toMatch(/stearic/i);
    expect(locateQuote(db, 'healty-lipids', 'Beef Tallow, Cocoa Butter')).toMatchObject({ version: 2 });
    expect(answerQuestion(db, 'why are seed oils bad?', { today: '2026-10-04', tz: 'America/Chicago' }).handler).toBe('research');
  });

  it('flags seed oil, computes linoleic % and asks about coffee', () => {
    createMeal(db, { local_date: '2026-10-04', items: [
      { food_id: ids['1']!, quantity: 2, unit: 'tbsp' },
      { food_id: ids['2']!, quantity: 1, unit: 'tbsp' },
      { food_id: ids['3']!, quantity: 1, unit: 'cup' },
    ] });
    const p = planDay(db, '2026-10-04');
    expect(p.verdict).toBe('off_plan');
    expect(p.off_plan.map((o) => o.group)).toEqual(['seed_oil']);
    expect(p.questions.map((o) => o.group)).toEqual(['coffee_tea']);
    const kcal = 28.4 * 7.17 + 13.6 * 8.84 + 2.37;
    expect(p.totals.linoleic_pct_kcal).toBeCloseTo(((28.4 * 0.027 + 13.6 * 0.51) * 9 * 100) / kcal, 4);
    expect(p.totals.linoleic_off_plan_g).toBeCloseTo(13.6 * 0.51, 6); // only the soybean oil counts
    expect(p.totals.linoleic_whole_food_g).toBeCloseTo(28.4 * 0.027, 6);
    expect(p.flags.some((f) => f.rule_id === 'la_target')).toBe(true);
    setFoodPlanStatus(db, ids['3']!, 'on_plan', 'black coffee is fine for me');
    expect(planDay(db, '2026-10-04').questions).toHaveLength(0);
  });

  it('whole-food linoleic acid is reported but never flagged', () => {
    // 1 tbsp butter alone: LA is 0.34% of calories, all from a whole food.
    createMeal(db, { local_date: '2026-10-05', items: [{ food_id: ids['1']!, quantity: 1, unit: 'tbsp' }] });
    const p = planDay(db, '2026-10-05');
    expect(p.totals.linoleic_off_plan_g).toBe(0);
    expect(p.totals.linoleic_whole_food_g).toBeGreaterThan(0);
    expect(p.flags).toHaveLength(0);
    expect(p.verdict).toBe('on_plan');
  });

  it('shows the research healing phase during a strict carnivore phase', () => {
    startPhase(db, { phase_type_id: 'strict_carnivore', start_date: '2026-09-01' });
    const h = planDay(db, '2026-10-04').healing!;
    expect(h).toMatchObject({ day: 34, phase: 2 });
    expect(h.adipose_la_replaced_fraction).toBeCloseTo(1 - 0.5 ** (34 / 680), 6);
  });
});
