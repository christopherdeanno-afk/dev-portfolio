import type { Db } from '../db/connection.ts';
import type { Actor } from '../../shared/provenance.ts';
import { locateQuote } from '../research/corpus.ts';
import { normalizePhrase } from '../nutrition/foods.ts';
import { singular } from '../nutrition/portions.ts';
import { listMeals } from '../nutrition/meals.ts';
import { getDayRecord, phaseOn } from '../domain/records.ts';
import { daysBetween } from '../../shared/time.ts';
import { ValidationError } from '../errors.ts';

/**
 * The user's plan: strict carnivore, defined by his research corpus (foundational document:
 * "healthy lipids"). Every rule cites the exact passage it comes from; citations are verified
 * against the imported documents at runtime. Bump PLAN_VERSION when rules change.
 */
export const PLAN_VERSION = 'carnivore-1.1.0';

export interface Citation {
  doc_key: string;
  quote: string;
}

export interface PlanRule {
  id: string;
  title: string;
  statement: string;
  kind: 'prohibit' | 'require' | 'prioritize' | 'target' | 'exception' | 'expectation';
  citations: Citation[];
  /** Decisions the user made explicitly (recorded here verbatim with date). */
  user_decision?: { date: string; text: string };
}

const HL = 'healty-lipids';
const FA = 'fitnessai-one';

export const PLAN_RULES: PlanRule[] = [
  {
    id: 'animal_only', kind: 'require', title: 'Animal foods only',
    statement: 'Strict carnivore: eat only animal foods. Plant foods, grains, sugars, artificial sweeteners and zero-calorie additives are off plan.',
    citations: [
      { doc_key: FA, quote: 'The carnivore diet is an exclusively animal-based dietary pattern' },
      { doc_key: FA, quote: 'All plant matter, seed oils, sugars, grains, artificial sweeteners, zero-calorie additives' },
    ],
  },
  {
    id: 'no_seed_oils', kind: 'prohibit', title: 'No industrial seed oils',
    statement: 'Refined, bleached, deodorized seed oils (soybean, corn, canola, cottonseed, sunflower, safflower), "vegetable oil" and margarine are permanently excluded, including food fried in them.',
    citations: [
      { doc_key: HL, quote: 'including soybean, corn, canola, cottonseed, sunflower, and safflower oils' },
      { doc_key: HL, quote: 'the dietary supply of unstable polyunsaturated fats must be entirely halted' },
      { doc_key: HL, quote: 'By meticulously and permanently removing refined, bleached, and deodorized seed oils from the diet' },
      { doc_key: HL, quote: 'routine culinary practices like commercial frying' },
      { doc_key: HL, quote: 'Early Vegetable Oils, Margarine' },
    ],
  },
  {
    id: 'no_carbs_sugar', kind: 'prohibit', title: 'No carbohydrate or sugar load',
    statement: 'Remove high carbohydrate and sugar intake; tracked as net carbohydrate and sugars per day.',
    citations: [
      { doc_key: HL, quote: 'while concurrently eliminating the dual burden of high carbohydrate and sugar intake' },
      { doc_key: HL, quote: 'controlling carbohydrate loads to starve the Warburg phenotype' },
    ],
  },
  {
    id: 'five_lipids', kind: 'prioritize', title: 'Prioritize the five physiological fats',
    statement: 'Prioritize stearic acid (tallow, dairy fat), butyric acid (butter), oleic acid (tallow, animal fats, olive oil), and EPA + DHA (fatty fish). Ancestral fats: beef tallow, butter, lard, ghee.',
    citations: [
      { doc_key: HL, quote: 'prioritizing the ingestion of stearic acid, butyric acid, oleic acid, EPA, and DHA' },
      { doc_key: HL, quote: 'ancestral dietary fats—such as beef tallow, butter, and lard' },
      { doc_key: FA, quote: 'Beef tallow, pork lard, butter, and ghee' },
    ],
  },
  {
    id: 'exception_olive_cocoa', kind: 'exception', title: 'Exception: olive oil and cocoa butter',
    statement: 'Olive oil and cocoa butter are plant-derived but are on plan: the foundational document names them as sources of oleic and stearic acid.',
    citations: [
      { doc_key: HL, quote: 'Beef Tallow, Cocoa Butter' },
      { doc_key: HL, quote: 'Olive Oil, Animal Fats' },
    ],
    user_decision: { date: '2026-10-04', text: 'Olive oil and cocoa butter: "they are an exception."' },
  },
  {
    id: 'la_target', kind: 'target', title: 'Linoleic acid from off-plan sources ≤ 2% of calories',
    statement: 'The 2% limit applies to linoleic acid from refined, fried or processed sources (seed oils and other off-plan foods). Linoleic acid naturally present in whole animal foods (e.g. pork, eggs) is reported but not counted against the limit.',
    citations: [
      { doc_key: FA, quote: 'the evolutionary biological optimal range for human consumption is approximately 1 to 2 percent of total daily caloric intake' },
      { doc_key: HL, quote: 'This oxidation frequently occurs before the oil even enters the human digestive tract' },
      { doc_key: HL, quote: 'Unlike traditional animal fats or fruit oils (like olive or avocado) that can be easily rendered or cold-pressed, seed oils undergo brutal industrial extraction methods' },
      { doc_key: HL, quote: 'the concentration of linoleic acid in human subcutaneous adipose tissue has increased by an astonishing 136 percent' },
    ],
    user_decision: { date: '2026-10-04', text: 'Linoleic acid "is less harmful in a whole food natural matrix."' },
  },
  {
    id: 'healing_timeline', kind: 'expectation', title: 'Healing timeline',
    statement: 'Phase 1 inflammatory resolution: days 1–14. Phase 2 bioenergetic reset: months 1–6. Phase 3 mitochondrial fusion: months 6–24+. Adipose linoleic acid half-life ≈ 680 days.',
    citations: [
      { doc_key: HL, quote: 'Days 1 - 14' },
      { doc_key: HL, quote: 'Months 1 - 6' },
      { doc_key: HL, quote: 'Months 6 - 24+' },
      { doc_key: HL, quote: 'the half-life of linoleic acid in subcutaneous fat is approximately 680 days' },
    ],
  },
  {
    id: 'crp_expectation', kind: 'expectation', title: 'Expected CRP drop',
    statement: 'By about day 7 of strict compliance, CRP and inflammatory cytokines are expected to fall, sometimes by more than 20%.',
    citations: [{ doc_key: HL, quote: 'C-reactive protein (CRP) are frequently observed, sometimes dropping by over 20 percent' }],
  },
];

/** Resolve every citation to a passage in the current imported documents. */
export function verifiedRules(db: Db) {
  return PLAN_RULES.map((r) => ({
    ...r,
    citations: r.citations.map((c) => ({ ...c, located: locateQuote(db, c.doc_key, c.quote) })),
  }));
}

// ---- food classification ------------------------------------------------------------------------

export type PlanStatus = 'on_plan' | 'off_plan' | 'not_covered';

export interface FoodVerdict {
  status: PlanStatus;
  group: string;
  reason: string;
  rule_ids: string[];
  certainty: 'known' | 'inferred';
  overridden?: boolean;
}

const has = (words: Set<string>, ...ws: string[]) => ws.some((w) => words.has(w));
const phrase = (name: string, ...ps: string[]) => ps.some((p) => name.includes(p));

const SEED_OIL = ['soybean oil', 'soy oil', 'canola', 'rapeseed', 'corn oil', 'cottonseed', 'sunflower oil', 'safflower', 'vegetable oil', 'margarine', 'oil, soybean', 'oil, corn', 'oil, canola', 'oil, cottonseed', 'oil, sunflower', 'oil, safflower', 'oil, vegetable', 'vegetable shortening'];
const LIKELY_SEED_OIL = ['fried with oil', 'made with oil', 'fried in oil', 'with oil', 'ns as to fat', 'from fast food', 'restaurant', 'deep fried', 'deep-fried', 'french fried', 'breaded', 'battered', 'nuggets', 'mayonnaise', 'salad dressing'];
const SWEETENED = ['sweetened', 'dessert', 'candied', 'honey', 'glazed', 'teriyaki', 'barbecue', 'bbq', 'sweet and sour', 'with sauce', 'in sauce', 'gravy', 'chocolate', 'ice cream', 'flavored', 'pudding', 'frosting', 'syrup', 'jam', 'jelly', 'sugar'];
const ARTIFICIAL = ['sucralose', 'aspartame', 'saccharin', 'stevia', 'sugar substitute', 'diet soft', 'diet drink', 'artificially sweetened', 'sugar-free', 'sugar free', 'zero calorie', 'diet cola'];
const ANIMAL_FATS = ['butter', 'lard', 'tallow', 'ghee', 'suet', 'beef fat', 'pork fat', 'bacon grease', 'bacon fat', 'duck fat', 'fish oil', 'cod liver oil', 'schmaltz', 'drippings'];
const ORGANS = ['liver', 'heart', 'kidney', 'tongue', 'tripe', 'sweetbread', 'marrow', 'brain', 'gizzard', 'variety meats'];
const PROCESSED = ['sausage', 'frankfurter', 'hot dog', 'bologna', 'salami', 'pepperoni', 'luncheon', 'cold cut', 'deli', 'jerky', 'meatball', 'meatloaf', 'spam', 'pastrami', 'corned'];
const ANIMAL_CATS = ['beef products', 'pork products', 'poultry products', 'finfish and shellfish products', 'lamb, veal, and game products', 'sausages and luncheon meats'];
const ANIMAL_WWEIA = ['beef, excludes ground', 'ground beef', 'pork', 'lamb, goat, game', 'chicken, whole pieces', 'turkey, duck, other poultry', 'fish', 'shellfish', 'eggs and omelets', 'liver and organ meats', 'bacon', 'cheese', 'butter and animal fats', 'milk, whole', 'cold cuts and cured meats', 'sausages', 'frankfurters', 'cream and cream substitutes'];
/** Plant foods with animal-sounding names ("peanut butter", "almond milk", "meatless"). */
const PLANT_MARKERS = ['peanut', 'almond', 'cashew', 'nut butter', 'seed butter', 'apple butter', 'fruit butter', 'shea', 'soy', 'oat milk', 'rice milk', 'coconut', 'nondairy', 'non-dairy', 'plant-based', 'imitation', 'meatless', 'substitute', 'vegetarian', 'vegan', 'tofu', 'tempeh', 'seitan', 'veggie'];
const COMPOSITE = [' with ', 'sandwich', 'burrito', 'taco', 'pizza', 'casserole', 'stew', 'soup', 'salad', 'pie', 'roll', 'dumpling', 'omelet with', 'quiche', 'stuffed', 'mixed dish', 'and noodles', 'and rice', 'and potatoes', 'and vegetables', 'and beans', 'on bun', 'on biscuit', 'on bread'];

/** Deterministic classification of a food against the carnivore plan (method carnivore-1.0.0). */
export function classifyFood(food: { name: string; category: string | null }, override?: { plan_status: 'on_plan' | 'off_plan'; note: string | null }): FoodVerdict {
  if (override) return { status: override.plan_status, group: 'user_override', reason: override.note ?? 'Your decision for this food', rule_ids: [], certainty: 'known', overridden: true };
  // Benign qualifiers ("with added vitamin D", "with salt", "with skin") are not mixed dishes.
  const name = ' ' + food.name.toLowerCase().replace(/\s+/g, ' ').replace(/,? with(out)? (added (?!sugar)[a-z0-9 ]+|salt|skin|bone|fat|vitamin [a-z]+)\b/g, ',') + ' ';
  const words = new Set(normalizePhrase(food.name).split(' ').map(singular));
  const cat = (food.category ?? '').toLowerCase();

  if (phrase(name, ...SEED_OIL)) return { status: 'off_plan', group: 'seed_oil', reason: 'Industrial seed oil / margarine', rule_ids: ['no_seed_oils'], certainty: 'known' };
  if (phrase(name, ...ARTIFICIAL) || cat === 'sugar substitutes' || cat.startsWith('diet ')) return { status: 'off_plan', group: 'artificial_sweetener', reason: 'Artificial sweetener / zero-calorie additive', rule_ids: ['animal_only'], certainty: 'known' };
  if (phrase(name, 'olive oil', 'oil, olive', 'cocoa butter')) return { status: 'on_plan', group: 'exception_fat', reason: 'Olive oil / cocoa butter (your exception)', rule_ids: ['exception_olive_cocoa', 'five_lipids'], certainty: 'known' };
  if (/^\s*(water|salt|table salt)\b/.test(name) || cat === 'tap water' || cat === 'bottled water') return { status: 'on_plan', group: 'neutral', reason: 'Water / salt', rule_ids: [], certainty: 'known' };

  const plantMarked = phrase(name, ...PLANT_MARKERS) || ['plant-based milk', 'plant-based yogurt', 'soy and meat-alternative products', 'legumes and legume products', 'nut and seed products'].includes(cat);
  const animalCategory = !plantMarked && (ANIMAL_CATS.includes(cat) || ANIMAL_WWEIA.includes(cat) || (cat === 'dairy and egg products') || (cat === 'fats and oils' && phrase(name, ...ANIMAL_FATS)));
  const animalName = has(words, 'beef', 'pork', 'lamb', 'mutton', 'veal', 'bison', 'venison', 'elk', 'goat', 'chicken', 'turkey', 'duck', 'goose', 'egg', 'fish', 'salmon', 'sardine', 'mackerel', 'tuna', 'cod', 'trout', 'herring', 'anchovy', 'shrimp', 'crab', 'lobster', 'oyster', 'clam', 'mussel', 'scallop', 'bacon', 'ham', 'steak', 'cheese', 'milk', 'cream', 'yogurt', 'kefir', 'gelatin', 'bone')
    || phrase(name, ...ANIMAL_FATS, ...ORGANS);
  const animal = animalCategory || (!plantMarked && animalName);
  const composite = phrase(name, ...COMPOSITE) || ['meat mixed dishes', 'poultry mixed dishes', 'seafood mixed dishes', 'egg/breakfast sandwiches', 'burgers', 'deli and cured meat sandwiches', 'frankfurter sandwiches', 'meat and bbq sandwiches'].includes(cat);

  if (animal && (animalCategory || !composite)) {
    if (phrase(name, ...LIKELY_SEED_OIL)) return { status: 'off_plan', group: 'likely_seed_oil', reason: 'Probably cooked in or made with seed oil (fried / restaurant / “with oil”)', rule_ids: ['no_seed_oils'], certainty: 'inferred' };
    if (phrase(name, ...SWEETENED)) return { status: 'off_plan', group: 'sweetened_animal', reason: 'Animal food with added sugar or sauce', rule_ids: ['no_carbs_sugar'], certainty: 'inferred' };
    if (composite) return { status: 'off_plan', group: 'mixed_dish', reason: 'Mixed dish (likely contains plant ingredients)', rule_ids: ['animal_only'], certainty: 'inferred' };
    if (phrase(name, ...PROCESSED)) return { status: 'on_plan', group: 'processed_meat', reason: 'Processed meat: check the label for sugar, fillers or seed oils', rule_ids: ['animal_only'], certainty: 'inferred' };
    if (phrase(name, ...ANIMAL_FATS)) return { status: 'on_plan', group: 'animal_fat', reason: 'Stable animal fat', rule_ids: ['five_lipids', 'animal_only'], certainty: 'known' };
    if (phrase(name, ...ORGANS)) return { status: 'on_plan', group: 'organ_meat', reason: 'Organ meat', rule_ids: ['animal_only'], certainty: 'known' };
    return { status: 'on_plan', group: 'animal', reason: 'Animal food', rule_ids: ['animal_only'], certainty: 'known' };
  }
  if (/^\s*(coffee|tea|beverages, coffee|beverages, tea)\b/.test(name) || cat === 'coffee' || cat === 'tea') {
    return { status: 'not_covered', group: 'coffee_tea', reason: 'Coffee/tea: your research does not address this. Set it yourself.', rule_ids: [], certainty: 'known' };
  }
  if (phrase(name, ...LIKELY_SEED_OIL)) return { status: 'off_plan', group: 'likely_seed_oil', reason: 'Plant food, probably with seed oil', rule_ids: ['animal_only', 'no_seed_oils'], certainty: 'known' };
  return { status: 'off_plan', group: 'plant_or_mixed', reason: `Not an animal food${food.category ? ` (${food.category})` : ''}`, rule_ids: ['animal_only'], certainty: composite || animalName ? 'inferred' : 'known' };
}

export function foodVerdict(db: Db, foodId: string): FoodVerdict & { food_id: string; name: string } {
  const f = db.sql.prepare('SELECT id, name, category FROM food WHERE id = ?').get(foodId) as { id: string; name: string; category: string | null } | undefined;
  if (!f) throw new ValidationError('food not found');
  const o = db.sql.prepare('SELECT plan_status, note FROM food_plan_override WHERE food_id = ?').get(foodId) as { plan_status: 'on_plan' | 'off_plan'; note: string | null } | undefined;
  return { food_id: f.id, name: f.name, ...classifyFood(f, o) };
}

export function setFoodPlanStatus(db: Db, foodId: string, status: 'on_plan' | 'off_plan' | null, note: string | null, actor: Actor = 'user') {
  const now = new Date().toISOString();
  db.write(actor, () => {
    if (status === null) db.sql.prepare('DELETE FROM food_plan_override WHERE food_id = ?').run(foodId);
    else db.sql.prepare(`INSERT INTO food_plan_override (food_id, plan_status, note, created_at, updated_at) VALUES (?, ?, ?, ?, ?)
      ON CONFLICT(food_id) DO UPDATE SET plan_status = excluded.plan_status, note = excluded.note, updated_at = excluded.updated_at`).run(foodId, status, note, now, now);
  }, { reason: status === null ? 'override cleared' : 'plan status set' });
  return foodVerdict(db, foodId);
}

// ---- daily plan check ---------------------------------------------------------------------------

/** USDA nutrient ids used for the lipid profile (per 100 g). */
export const LIPID_NUTRIENTS = {
  linoleic_g: 1269, // PUFA 18:2 (predominantly linoleic acid)
  stearic_g: 1266, // SFA 18:0
  butyric_g: 1259, // SFA 4:0
  oleic_g: 1268, // MUFA 18:1
  epa_g: 1278, // PUFA 20:5 n-3
  dha_g: 1272, // PUFA 22:6 n-3
  pufa_g: 1293,
  sfa_g: 1258,
  mufa_g: 1292,
} as const;
type LipidKey = keyof typeof LIPID_NUTRIENTS;

const HALF_LIFE_DAYS = 680;

export function planDay(db: Db, date: string) {
  const meals = listMeals(db, date, date);
  const items = meals.flatMap((m) => m.items.map((it) => ({ ...it, meal_id: m.id, slot: m.slot })));
  const nutrientSql = db.sql.prepare(`SELECT nutrient_id, amount FROM food_nutrient WHERE revision_id = ? AND nutrient_id IN (${Object.values(LIPID_NUTRIENTS).join(',')})`);
  const lipids = Object.fromEntries(Object.keys(LIPID_NUTRIENTS).map((k) => [k, 0])) as Record<LipidKey, number>;
  // Linoleic acid outside the whole-food matrix: from items that are off plan (seed oils, fried, processed, mixed).
  let laOffPlan = 0;
  const lipidMissing = new Set<string>();
  let kcal = 0, carb = 0, fiber = 0, sugars = 0;
  const checked = items.map((it) => {
    const v = foodVerdict(db, it.food_id);
    const rows = nutrientSql.all(it.food_revision_id) as { nutrient_id: number; amount: number }[];
    const by = new Map(rows.map((r) => [r.nutrient_id, r.amount]));
    if (v.status === 'off_plan' && by.has(LIPID_NUTRIENTS.linoleic_g)) laOffPlan += (by.get(LIPID_NUTRIENTS.linoleic_g)! * it.grams) / 100;
    for (const [k, id] of Object.entries(LIPID_NUTRIENTS) as [LipidKey, number][]) {
      if (by.has(id)) lipids[k] += (by.get(id)! * it.grams) / 100;
      else if (k === 'linoleic_g' && (it.fat_g ?? 0) > 0) lipidMissing.add(it.food_name);
    }
    kcal += it.energy_kcal ?? 0;
    carb += it.carb_g ?? 0;
    fiber += it.fiber_g ?? 0;
    sugars += it.sugars_g ?? 0;
    return { item_id: it.id, meal_id: it.meal_id, slot: it.slot, food_name: it.food_name, grams: it.grams, ...v };
  });
  const off = checked.filter((c) => c.status === 'off_plan');
  const unclear = checked.filter((c) => c.status === 'not_covered' || (c.status === 'on_plan' && c.certainty === 'inferred'));
  const laPct = kcal > 0 ? (lipids.linoleic_g * 9 * 100) / kcal : null;
  const laOffPct = kcal > 0 ? (laOffPlan * 9 * 100) / kcal : null;
  const netCarb = Math.max(0, carb - fiber);
  const day = getDayRecord(db, date);
  const phase = phaseOn(db, date);
  const strict = phase?.phase_type_id === 'strict_carnivore' ? phase : null;
  const daysStrict = strict ? daysBetween(strict.start_date, date) + 1 : null;
  const healing = daysStrict === null ? null : {
    day: daysStrict,
    // Research timeline: Phase 1 days 1–14, Phase 2 months 1–6, Phase 3 months 6–24+. Days 15–29 fall between.
    phase: daysStrict <= 14 ? 1 : daysStrict < 30 ? 1.5 : daysStrict <= 182 ? 2 : 3,
    phase_label: daysStrict <= 14 ? 'Phase 1 · inflammatory resolution (days 1–14)'
      : daysStrict < 30 ? 'Between Phase 1 (days 1–14) and Phase 2 (months 1–6)'
      : daysStrict <= 182 ? 'Phase 2 · bioenergetic reset (months 1–6)' : 'Phase 3 · mitochondrial fusion (months 6–24+)',
    // Research model: first-order turnover with the cited 680-day half-life. Not a measurement.
    adipose_la_replaced_fraction: 1 - Math.pow(0.5, daysStrict / HALF_LIFE_DAYS),
    since: strict!.start_date,
  };
  return {
    date,
    plan_version: PLAN_VERSION,
    items: checked,
    verdict: !items.length ? 'no_food_logged' : off.some((o) => o.certainty === 'known') ? 'off_plan' : off.length ? 'probably_off_plan' : unclear.length ? 'on_plan_with_questions' : 'on_plan',
    off_plan: off,
    questions: unclear,
    totals: {
      kcal, net_carb_g: netCarb, sugars_g: sugars, ...lipids, epa_dha_g: lipids.epa_g + lipids.dha_g,
      linoleic_pct_kcal: laPct,
      linoleic_whole_food_g: lipids.linoleic_g - laOffPlan,
      linoleic_off_plan_g: laOffPlan,
      linoleic_off_plan_pct_kcal: laOffPct,
    },
    targets: { linoleic_off_plan_pct_kcal_max: 2 },
    flags: [
      ...(laOffPct !== null && laOffPct > 2 ? [{ rule_id: 'la_target', text: `Linoleic acid from off-plan sources ${laOffPct.toFixed(1)}% of calories (limit ≤ 2%)` }] : []),
      ...(netCarb >= 5 ? [{ rule_id: 'no_carbs_sugar', text: `${Math.round(netCarb)} g net carbs` }] : []),
      ...(sugars >= 5 ? [{ rule_id: 'no_carbs_sugar', text: `${Math.round(sugars)} g sugars` }] : []),
    ],
    caveats: [
      ...(day.food_log_status !== 'complete' && items.length ? ['Day not marked complete: totals may be missing food.'] : []),
      ...(lipidMissing.size ? [`No fatty-acid breakdown in USDA data for: ${[...lipidMissing].join(', ')}.`] : []),
    ],
    user_label: day.adherence,
    healing,
  };
}
