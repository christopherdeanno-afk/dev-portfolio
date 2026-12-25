import { describe, expect, it } from 'vitest';
import { ewmaTrend, dailyComparable, rateOfChange, pmAmOffset, type WeightObs } from './weight.ts';
import { mifflinStJeor, harrisBenedictRoza, ageOn } from './energy.ts';
import { ols, t975, median } from './stats.ts';
import { lbToKg, kgToLb } from '../../shared/units.ts';
import { addDays } from '../../shared/time.ts';
import { resolveGrams, unitFromPortionText, isYieldPortion } from '../nutrition/portions.ts';

const w = (date: string, lb: number, context: 'am' | 'pm' | 'other' = 'am', hour = 7): WeightObs => ({
  id: `${date}-${context}`, local_date: date, observed_at: `${date}T${String(hour).padStart(2, '0')}:00:00.000Z`, weight_kg: lbToKg(lb), context,
});

describe('stats', () => {
  it('t quantiles', () => {
    expect(t975(10)).toBeCloseTo(2.228, 3);
    expect(t975(60)).toBeCloseTo(2.0003, 3);
    expect(t975(1000)).toBeCloseTo(1.9623, 3);
  });
  it('ols recovers an exact line with zero-width CI', () => {
    const r = ols([0, 1, 2, 3, 4], [10, 8, 6, 4, 2])!;
    expect(r.slope).toBeCloseTo(-2, 10);
    expect(r.ci95[0]).toBeCloseTo(-2, 10);
  });
  it('median', () => expect(median([3, 1, 2, 10])).toBe(2.5));
});

describe('weight trend', () => {
  it('EWMA follows Walker: T = T + 0.1(W − T)', () => {
    const { days } = dailyComparable([w('2026-01-01', 300), w('2026-01-02', 290)]);
    const t = ewmaTrend(days);
    expect(kgToLb(t[1]!.trend_kg)).toBeCloseTo(299, 6);
  });
  it('interpolates gaps and marks them', () => {
    const { days } = dailyComparable([w('2026-01-01', 300), w('2026-01-04', 297)]);
    const t = ewmaTrend(days);
    expect(t.map((p) => p.interpolated)).toEqual([false, true, true, false]);
  });
  it('learns PM−AM offset only after 5 paired days', () => {
    const obs: WeightObs[] = [];
    for (let i = 0; i < 4; i++) obs.push(w(addDays('2026-01-01', i), 300), w(addDays('2026-01-01', i), 303, 'pm', 21));
    expect(pmAmOffset(obs).offset_kg).toBeNull();
    obs.push(w('2026-01-05', 300), w('2026-01-05', 303, 'pm', 21));
    expect(kgToLb(pmAmOffset(obs).offset_kg!)).toBeCloseTo(3, 6);
    const pmOnly = dailyComparable([...obs, w('2026-01-06', 302, 'pm', 21)]).days.at(-1)!;
    expect(pmOnly.basis).toBe('pm_adjusted');
    expect(kgToLb(pmOnly.value_kg)).toBeCloseTo(299, 6);
  });
  it('rate of change in lb/week with honest confidence', () => {
    const obs = Array.from({ length: 28 }, (_, i) => w(addDays('2026-01-01', i), 360 - i * (2 / 7) + (i % 2 ? 0.8 : -0.8)));
    const { days } = dailyComparable(obs);
    const r = rateOfChange(days, addDays('2026-01-01', 27), 28);
    expect(r.lb_per_week).toBeCloseTo(-2, 0);
    expect(r.ci95_lb_per_week[0]).toBeLessThan(r.lb_per_week);
    expect(['moderate', 'high']).toContain(r.confidence);
    expect(rateOfChange(days.slice(0, 3), '2026-01-03', 14).confidence).toBe('insufficient');
  });
});

describe('BMR equations (published coefficients)', () => {
  const x = { weight_kg: 163.3, height_cm: 182.9, age_years: 40, sex: 'male' as const };
  it('Mifflin–St Jeor', () => expect(mifflinStJeor(x)).toBeCloseTo(10 * 163.3 + 6.25 * 182.9 - 200 + 5, 6));
  it('Harris–Benedict (Roza)', () => expect(harrisBenedictRoza(x)).toBeCloseTo(88.362 + 13.397 * 163.3 + 4.799 * 182.9 - 5.677 * 40, 6));
  it('age', () => {
    expect(ageOn('1986-10-05', '2026-10-04')).toBe(39);
    expect(ageOn('1986-10-04', '2026-10-04')).toBe(40);
  });
});

describe('portions', () => {
  const P = [
    { id: 'a', label: '1 large', amount: 1, unit: 'large', gram_weight: 50, seq: 1 },
    { id: 'b', label: '1 cup', amount: 1, unit: 'cup', gram_weight: 240, seq: 2 },
  ];
  it('mass is exact; volume via documented portions only', () => {
    expect(resolveGrams(4, 'oz', P)).toMatchObject({ grams: 4 * 28.349523125 });
    expect(resolveGrams(2, 'tbsp', P)).toMatchObject({ grams: 30 });
    expect(resolveGrams(2, 'tbsp', [P[0]!])).toHaveProperty('error');
    expect(resolveGrams(3, null, P)).toMatchObject({ grams: 150, certainty: 'inferred' });
  });
  it('portion text', () => {
    expect(unitFromPortionText('1 slice, cooked (approx .8 oz, raw)')).toBe('slice');
    expect(unitFromPortionText('1 egg')).toBe('item:egg');
    expect(unitFromPortionText('Guideline amount on large sandwich')).toBeNull();
    expect(unitFromPortionText('1 piece/slice, any size')).toBe('piece');
    expect(isYieldPortion('oz', 1, 9)).toBe(true);
    expect(isYieldPortion('oz', 1, 28.35)).toBe(false);
  });
});
