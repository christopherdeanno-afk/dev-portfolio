import { addDays, daysBetween } from '../../shared/time.ts';
import { kgToLb } from '../../shared/units.ts';
import { median, ols } from './stats.ts';
import { methodRef, METHODS } from './registry.ts';

export interface WeightObs {
  id: string;
  local_date: string;
  observed_at: string;
  weight_kg: number;
  context: 'am' | 'pm' | 'other';
}

export interface DailyWeight {
  date: string;
  /** Comparable daily value (AM, or offset-adjusted PM/other). kg. */
  value_kg: number;
  basis: 'am' | 'pm_adjusted' | 'unadjusted';
  am_kg: number | null;
  pm_kg: number | null;
  source_ids: string[];
}

const MIN_PAIRS = 5;

/** Median (last PM − first AM) across days with both readings. */
export function pmAmOffset(obs: WeightObs[]): { offset_kg: number | null; pairs: number } {
  const byDay = groupByDay(obs);
  const diffs: number[] = [];
  for (const list of byDay.values()) {
    const am = list.filter((o) => o.context === 'am').sort(byTime)[0];
    const pm = list.filter((o) => o.context === 'pm').sort(byTime).at(-1);
    if (am && pm) diffs.push(pm.weight_kg - am.weight_kg);
  }
  return { offset_kg: diffs.length >= MIN_PAIRS ? median(diffs) : null, pairs: diffs.length };
}

const byTime = (a: WeightObs, b: WeightObs) => a.observed_at.localeCompare(b.observed_at);

function groupByDay(obs: WeightObs[]) {
  const m = new Map<string, WeightObs[]>();
  for (const o of obs) (m.get(o.local_date) ?? m.set(o.local_date, []).get(o.local_date)!).push(o);
  return m;
}

/** One comparable value per day. AM preferred; otherwise adjusted by the personal offset. */
export function dailyComparable(obs: WeightObs[]): { days: DailyWeight[]; offset_kg: number | null; pairs: number } {
  const { offset_kg, pairs } = pmAmOffset(obs);
  const days: DailyWeight[] = [];
  for (const [date, list] of [...groupByDay(obs).entries()].sort((a, b) => a[0].localeCompare(b[0]))) {
    const sorted = list.sort(byTime);
    const am = sorted.find((o) => o.context === 'am');
    const pm = sorted.filter((o) => o.context === 'pm').at(-1);
    const other = sorted.find((o) => o.context === 'other');
    let value_kg: number, basis: DailyWeight['basis'], ids: string[];
    if (am) [value_kg, basis, ids] = [am.weight_kg, 'am', [am.id]];
    else if (pm && offset_kg !== null) [value_kg, basis, ids] = [pm.weight_kg - offset_kg, 'pm_adjusted', [pm.id]];
    else {
      // Unknown time of day, or no personal offset learned yet: use as-is and say so.
      const o = other ?? pm ?? sorted[0]!;
      [value_kg, basis, ids] = [o.weight_kg, 'unadjusted', [o.id]];
    }
    days.push({ date, value_kg, basis, am_kg: am?.weight_kg ?? null, pm_kg: pm?.weight_kg ?? null, source_ids: ids });
  }
  return { days, offset_kg, pairs };
}

export interface TrendPoint {
  date: string;
  trend_kg: number;
  interpolated: boolean;
}

export function ewmaTrend(days: DailyWeight[], alpha = 0.1): TrendPoint[] {
  if (days.length === 0) return [];
  const out: TrendPoint[] = [];
  let t = days[0]!.value_kg;
  out.push({ date: days[0]!.date, trend_kg: t, interpolated: false });
  for (let i = 1; i < days.length; i++) {
    const prev = days[i - 1]!, cur = days[i]!;
    const gap = daysBetween(prev.date, cur.date);
    for (let g = 1; g <= gap; g++) {
      const v = prev.value_kg + ((cur.value_kg - prev.value_kg) * g) / gap;
      t = t + alpha * (v - t);
      out.push({ date: addDays(prev.date, g), trend_kg: t, interpolated: g < gap });
    }
  }
  return out;
}

export interface RateEstimate {
  window_days: number;
  n: number;
  lb_per_week: number;
  ci95_lb_per_week: [number, number];
  residual_sd_lb: number;
  confidence: 'insufficient' | 'low' | 'moderate' | 'high';
  method: ReturnType<typeof methodRef>;
}

export function rateOfChange(days: DailyWeight[], endDate: string, windowDays: number): RateEstimate {
  const start = addDays(endDate, -(windowDays - 1));
  const inWin = days.filter((d) => d.date >= start && d.date <= endDate);
  const r = ols(inWin.map((d) => daysBetween(start, d.date)), inWin.map((d) => kgToLb(d.value_kg)));
  const base = { window_days: windowDays, n: inWin.length, method: methodRef('weight_rate_ols') };
  if (!r || inWin.length < 5) return { ...base, lb_per_week: NaN, ci95_lb_per_week: [NaN, NaN], residual_sd_lb: NaN, confidence: 'insufficient' };
  const coverage = inWin.length / windowDays;
  const halfWidth = ((r.ci95[1] - r.ci95[0]) / 2) * 7;
  const confidence = coverage >= 0.7 && halfWidth < 0.5 ? 'high' : coverage >= 0.4 && halfWidth < 1.0 ? 'moderate' : 'low';
  return { ...base, lb_per_week: r.slope * 7, ci95_lb_per_week: [r.ci95[0] * 7, r.ci95[1] * 7], residual_sd_lb: r.residual_sd, confidence };
}

export function weightAnalysis(obs: WeightObs[], endDate: string) {
  const { days, offset_kg, pairs } = dailyComparable(obs);
  const trend = ewmaTrend(days);
  return {
    days,
    trend,
    pm_am_offset: { offset_lb: offset_kg === null ? null : kgToLb(offset_kg), paired_days: pairs, required: MIN_PAIRS, ...methodRef('pm_am_offset') },
    rates: [14, 28, 56].map((w) => rateOfChange(days, endDate, w)),
    methods: [METHODS.weight_trend_ewma, METHODS.weight_rate_ols, METHODS.pm_am_offset].map((m) => ({ id: m.id, version: m.version })),
  };
}
