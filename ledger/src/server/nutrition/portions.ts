import { MASS_UNITS, VOLUME_UNITS_TSP, isMassUnit, isVolumeUnit, normalizeUnit } from '../../shared/units.ts';
import type { Certainty } from '../../shared/provenance.ts';

export interface Portion {
  id: string;
  label: string;
  amount: number;
  unit: string | null;
  gram_weight: number;
  seq: number;
}

/** Parse "1/2", "1 1/2", ".8", "2" into a number. */
export function parseAmount(s: string): number | undefined {
  const t = s.trim();
  const mixed = t.match(/^(\d+)\s+(\d+)\/(\d+)$/);
  if (mixed) return Number(mixed[1]) + Number(mixed[2]) / Number(mixed[3]);
  const frac = t.match(/^(\d+)\/(\d+)$/);
  if (frac) return Number(frac[1]) / Number(frac[2]);
  const n = Number(t);
  return Number.isFinite(n) && t !== '' ? n : undefined;
}

/**
 * Extract a normalized unit from a USDA portion description such as "1 slice, cooked",
 * "cup, chopped", "1 large", "tbsp". Returns null if none recognized.
 */
export function unitFromPortionText(text: string): string | null {
  const lower = text.toLowerCase().trim();
  if (/^(guideline amount|quantity not specified|reference amount|racc)/.test(lower)) return null;
  const cleaned = lower.replace(/\(.*?\)/g, ' ').replace(/^[\d\s./-]+/, '').trim();
  const head = cleaned.split(/[,;]/)[0]!.trim();
  const words = head.split(/[\s/]+/).filter(Boolean);
  for (const candidate of [head, words.slice(0, 2).join(' '), words[0] ?? '', words[1] ?? '']) {
    const u = candidate && normalizeUnit(candidate);
    if (u) return u;
  }
  // "1 egg", "1 steak", "1 fillet": a single countable noun. Stored as "item:<noun>".
  if (words.length === 1 && /^[a-z]+$/.test(words[0]!) && !NON_COUNT_NOUNS.has(words[0]!)) return `item:${singular(words[0]!)}`;
  return null;
}

const NON_COUNT_NOUNS = new Set(['cubic', 'surface', 'regular', 'thin', 'thick', 'miniature', 'package', 'container', 'can', 'jar', 'bottle', 'box', 'bag', 'pat', 'dash', 'pinch', 'portion', 'order', 'recipe', 'batch', 'loaf', 'pie', 'cake', 'roast', 'quart', 'pint', 'gallon']);

export const singular = (w: string) =>
  w.length > 3 && w.endsWith('ies') ? w.slice(0, -3) + 'y' : w.length > 3 && /[^s]s$/.test(w) ? w.slice(0, -1) : w;

/** A portion labelled with a mass unit whose weight disagrees with that mass is a cooking-yield note. */
export function isYieldPortion(unit: string | null, amount: number, gramWeight: number): boolean {
  if (!unit || !isMassUnit(unit)) return false;
  const expected = amount * MASS_UNITS[unit]!;
  return Math.abs(gramWeight - expected) / expected > 0.05;
}

/** Units that mean "one of the thing" when the user gives a bare count ("4 eggs"). */
const COUNT_PREFERENCE = ['each', 'piece', 'item:*', 'large', 'medium', 'slice', 'link', 'patty', 'serving', 'small', 'extra large', 'jumbo', 'stick'];

export interface GramResolution {
  grams: number;
  portion_id: string | null;
  certainty: Certainty;
  explanation: string;
}

/**
 * Deterministically convert a quantity+unit into grams for a food. Never guesses densities:
 * volume conversions only use the food's own documented volume portions.
 */
export function resolveGrams(quantity: number, unit: string | null | undefined, portions: Portion[]): GramResolution | { error: string } {
  const u = unit ? normalizeUnit(unit) ?? unit.toLowerCase() : null;
  if (u && isMassUnit(u)) return { grams: quantity * MASS_UNITS[u]!, portion_id: null, certainty: 'known', explanation: `${quantity} ${u} = exact mass conversion` };
  const live = [...portions].sort((a, b) => a.seq - b.seq);
  if (u) {
    const direct = live.find((p) => p.unit === u);
    if (direct) {
      return {
        grams: (quantity / direct.amount) * direct.gram_weight,
        portion_id: direct.id,
        certainty: 'known',
        explanation: `${quantity} ${u} × ${round(direct.gram_weight / direct.amount)} g (from "${direct.label}")`,
      };
    }
    if (isVolumeUnit(u)) {
      const vol = live.find((p) => p.unit && isVolumeUnit(p.unit));
      if (vol) {
        const gPerTsp = vol.gram_weight / (vol.amount * VOLUME_UNITS_TSP[vol.unit!]!);
        return {
          grams: quantity * VOLUME_UNITS_TSP[u]! * gPerTsp,
          portion_id: vol.id,
          certainty: 'known',
          explanation: `${quantity} ${u} via documented portion "${vol.label}" (${round(vol.gram_weight)} g)`,
        };
      }
      return { error: `No volume measure is documented for this food, so ${u} cannot be converted to grams. Use grams/oz or add a portion.` };
    }
  }
  if (!u || COUNT_PREFERENCE.includes(u) || u.startsWith('item:')) {
    for (const pref of COUNT_PREFERENCE) {
      const p = live.find((x) => (pref === 'item:*' ? x.unit?.startsWith('item:') : x.unit === pref));
      if (p) {
        return {
          grams: (quantity / p.amount) * p.gram_weight,
          portion_id: p.id,
          certainty: u ? 'inferred' : pref === 'each' || pref === 'piece' || pref === 'item:*' ? 'known' : 'inferred',
          explanation: `${quantity} × ${round(p.gram_weight / p.amount)} g (from "${p.label}")${u && u !== pref ? `; no "${u}" portion, used "${p.label}"` : ''}`,
        };
      }
    }
  }
  return { error: `Cannot convert "${u ?? 'count'}" to grams for this food. Choose a listed portion or enter grams/oz.` };
}

const round = (n: number) => Math.round(n * 10) / 10;
