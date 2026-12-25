// Exact conversion constants (NIST Handbook 44 / international yard and pound agreement, 1959).
export const KG_PER_LB = 0.45359237;
export const G_PER_OZ = 28.349523125;
export const G_PER_LB = 453.59237;
export const CM_PER_IN = 2.54;

export const lbToKg = (lb: number) => lb * KG_PER_LB;
export const kgToLb = (kg: number) => kg / KG_PER_LB;

export type WeightUnit = 'lb' | 'kg';
export const toKg = (value: number, unit: WeightUnit) => (unit === 'kg' ? value : lbToKg(value));
export const fromKg = (kg: number, unit: WeightUnit) => (unit === 'kg' ? kg : kgToLb(kg));

/** Mass units convertible to grams independent of the food. */
export const MASS_UNITS: Record<string, number> = {
  g: 1,
  kg: 1000,
  mg: 0.001,
  oz: G_PER_OZ,
  lb: G_PER_LB,
};

/**
 * Household volume units expressed in US teaspoons. Converting a volume to grams requires a
 * food-specific density, which we only derive from a food's own documented volume portions.
 */
export const VOLUME_UNITS_TSP: Record<string, number> = {
  tsp: 1,
  tbsp: 3,
  floz: 6,
  cup: 48,
  ml: 1 / 4.92892159375,
  l: 1000 / 4.92892159375,
};

const UNIT_SYNONYMS: Record<string, string> = {
  g: 'g', gram: 'g', grams: 'g', gm: 'g', gms: 'g',
  kg: 'kg', kilo: 'kg', kilos: 'kg', kilogram: 'kg', kilograms: 'kg',
  mg: 'mg',
  oz: 'oz', ounce: 'oz', ounces: 'oz',
  lb: 'lb', lbs: 'lb', pound: 'lb', pounds: 'lb',
  tsp: 'tsp', teaspoon: 'tsp', teaspoons: 'tsp', t: 'tsp',
  tbsp: 'tbsp', tbs: 'tbsp', tbl: 'tbsp', tablespoon: 'tbsp', tablespoons: 'tbsp', T: 'tbsp',
  cup: 'cup', cups: 'cup', c: 'cup',
  floz: 'floz', 'fl oz': 'floz', 'fluid ounce': 'floz', 'fluid ounces': 'floz',
  ml: 'ml', milliliter: 'ml', milliliters: 'ml', millilitre: 'ml',
  l: 'l', liter: 'l', liters: 'l', litre: 'l',
  slice: 'slice', slices: 'slice', strip: 'slice', strips: 'slice', rasher: 'slice', rashers: 'slice',
  piece: 'piece', pieces: 'piece', pc: 'piece', pcs: 'piece',
  patty: 'patty', patties: 'patty',
  stick: 'stick', sticks: 'stick',
  link: 'link', links: 'link',
  large: 'large', medium: 'medium', small: 'small', jumbo: 'jumbo', 'extra large': 'extra large',
  serving: 'serving', servings: 'serving',
  each: 'each', whole: 'each',
};

/** Normalize a unit token. Returns undefined when the token is not a recognized unit. */
export function normalizeUnit(raw: string): string | undefined {
  const s = raw.trim();
  if (s === 'T') return 'tbsp';
  return UNIT_SYNONYMS[s.toLowerCase().replace(/\.$/, '')];
}

export const isMassUnit = (u: string) => u in MASS_UNITS;
export const isVolumeUnit = (u: string) => u in VOLUME_UNITS_TSP;
