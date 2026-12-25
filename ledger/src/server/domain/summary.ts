import type { Db } from '../db/connection.ts';
import { getSettings } from '../settings.ts';
import { addDays, todayLocal } from '../../shared/time.ts';
import { kgToLb, lbToKg } from '../../shared/units.ts';
import { weightAnalysis, type WeightObs } from '../methods/weight.ts';
import { ageOn, bmrPriors } from '../methods/energy.ts';
import { dailyNutrition, listMeals } from '../nutrition/meals.ts';
import { getDayRecord, listSymptomTypes, phaseOn } from './records.ts';
import { listObservations } from './observations.ts';
import { planDay } from '../plan/carnivore.ts';

export function weightObservations(db: Db, to?: string): WeightObs[] {
  return db.sql
    .prepare(`SELECT id, local_date, observed_at, weight_kg, context FROM weight_observation
      WHERE deleted_at IS NULL AND evidence_level <= 3 ${to ? 'AND local_date <= ?' : ''} ORDER BY observed_at`)
    .all(...(to ? [to] : [])) as WeightObs[];
}

/** Progress toward the total-loss goal. Baseline = configured value or first measured weight. */
export function progress(db: Db, onDate?: string) {
  const s = getSettings(db);
  const date = onDate ?? todayLocal(s['app.timezone']);
  const obs = weightObservations(db, date);
  const first = obs[0];
  const baselineLb = s['goal.baseline_weight_lb'] ?? (first ? kgToLb(first.weight_kg) : null);
  const baselineDate = s['goal.baseline_weight_lb'] !== null ? s['goal.baseline_date'] : first?.local_date ?? null;
  const analysis = weightAnalysis(obs, date);
  const lastTrend = analysis.trend.at(-1);
  const lastDay = analysis.days.at(-1);
  const goal = s['goal.total_loss_lb'];
  const trendLb = lastTrend ? kgToLb(lastTrend.trend_kg) : null;
  const lost = baselineLb !== null && trendLb !== null ? baselineLb - trendLb : null;
  return {
    goal_total_loss_lb: goal,
    baseline: baselineLb === null ? null : { weight_lb: baselineLb, date: baselineDate, source: s['goal.baseline_weight_lb'] !== null ? 'setting' : 'first_measurement' },
    target_weight_lb: baselineLb === null ? null : baselineLb - goal,
    latest: lastDay ? { date: lastDay.date, weight_lb: kgToLb(lastDay.value_kg), basis: lastDay.basis } : null,
    trend_lb: trendLb,
    trend_date: lastTrend?.date ?? null,
    lost_lb: lost,
    remaining_lb: lost === null ? null : goal - lost,
    fraction: lost === null ? null : Math.max(0, Math.min(1, lost / goal)),
    rates: analysis.rates,
    pm_am_offset: analysis.pm_am_offset,
    n_weights: obs.length,
    methods: analysis.methods,
  };
}

export function bmrEstimate(db: Db) {
  const s = getSettings(db);
  const p = progress(db);
  const missing = [
    !s['profile.sex'] && 'sex',
    !s['profile.birth_date'] && 'birth date',
    !s['profile.height_in'] && 'height',
    p.trend_lb === null && 'a weight',
  ].filter(Boolean) as string[];
  if (missing.length) return { available: false as const, missing };
  const date = todayLocal(s['app.timezone']);
  return {
    available: true as const,
    inputs: { weight_lb: p.trend_lb!, height_in: s['profile.height_in']!, age_years: ageOn(s['profile.birth_date']!, date), sex: s['profile.sex']! },
    priors: bmrPriors({ weight_kg: lbToKg(p.trend_lb!), height_cm: s['profile.height_in']! * 2.54, age_years: ageOn(s['profile.birth_date']!, date), sex: s['profile.sex']! }),
    note: 'Population estimates of resting expenditure only. A personal expenditure model based on your intake and weight trend will replace these as data accumulates.',
  };
}

/** Everything the Today screen needs for one local date, in a single round trip. */
export function daySummary(db: Db, date: string) {
  const latestPerKey = <T extends Record<string, unknown>>(rows: T[], key: string) => {
    const m = new Map<string, T>();
    for (const r of rows) if (!m.has(r[key] as string)) m.set(r[key] as string, r);
    return Object.fromEntries(m);
  };
  const lastBm = db.sql
    .prepare(`SELECT id, observed_at, local_date, time_precision FROM bowel_movement WHERE deleted_at IS NULL AND local_date <= ? ORDER BY observed_at DESC LIMIT 1`)
    .get(date);
  return {
    date,
    day: getDayRecord(db, date),
    phase: phaseOn(db, date) ?? null,
    weights: listObservations(db, 'weight', { from: date, to: date }),
    meals: listMeals(db, date, date),
    nutrition: dailyNutrition(db, date, date)[0] ?? null,
    symptoms: listObservations(db, 'symptom', { from: date, to: date }),
    symptom_latest: latestPerKey(listObservations(db, 'symptom', { from: date, to: date }), 'symptom_type_id'),
    symptom_types: listSymptomTypes(db),
    bowel: listObservations(db, 'bowel', { from: date, to: date }),
    last_bowel_movement: lastBm ?? null,
    activity: latestPerKey(listObservations(db, 'activity', { from: date, to: date, where: { period: 'day_total' } }), 'metric'),
    context: latestPerKey(listObservations(db, 'context', { from: date, to: date }), 'kind'),
    notes: listObservations(db, 'note', { from: date, to: date }),
    deviations: listObservations(db, 'deviation', { from: date, to: date }),
    progress: progress(db, date),
    plan: planDay(db, date),
  };
}

/** Day-indexed series for the Trends screen. All values derived from raw records at request time. */
export function trendSeries(db: Db, from: string, to: string) {
  const obs = weightObservations(db, to);
  const analysis = weightAnalysis(obs, to);
  const nutrition = dailyNutrition(db, from, to);
  const steps = db.sql
    .prepare(`SELECT local_date, value FROM activity_observation a WHERE deleted_at IS NULL AND metric = 'steps' AND period = 'day_total'
      AND local_date BETWEEN ? AND ? AND observed_at = (SELECT max(observed_at) FROM activity_observation b WHERE b.deleted_at IS NULL AND b.metric = 'steps' AND b.period = 'day_total' AND b.local_date = a.local_date)
      ORDER BY local_date`)
    .all(from, to);
  const symptoms = db.sql
    .prepare(`SELECT local_date, symptom_type_id, max(coalesce(severity, CASE WHEN present = 1 THEN NULL ELSE 0 END)) AS severity, max(present) AS present, count(*) AS n
      FROM symptom_observation WHERE deleted_at IS NULL AND local_date BETWEEN ? AND ? GROUP BY local_date, symptom_type_id ORDER BY local_date`)
    .all(from, to);
  const days = db.sql.prepare('SELECT * FROM day_record WHERE local_date BETWEEN ? AND ? ORDER BY local_date').all(from, to);
  const bowel = db.sql
    .prepare(`SELECT local_date, count(*) AS n, avg(bristol) AS bristol_mean FROM bowel_movement WHERE deleted_at IS NULL AND local_date BETWEEN ? AND ? GROUP BY local_date`)
    .all(from, to);
  const phases = db.sql
    .prepare(`SELECT p.id, p.phase_type_id, t.name AS phase_name, p.start_date, p.end_date FROM diet_phase p JOIN diet_phase_type t ON t.id = p.phase_type_id
      WHERE p.deleted_at IS NULL AND p.start_date <= ? AND (p.end_date IS NULL OR p.end_date >= ?) ORDER BY p.start_date`)
    .all(to, from);
  const weights = obs.filter((o) => o.local_date >= from).map((o) => ({ date: o.local_date, observed_at: o.observed_at, weight_lb: kgToLb(o.weight_kg), context: o.context }));
  return {
    from, to,
    weights,
    trend: analysis.trend.filter((t) => t.date >= from).map((t) => ({ date: t.date, trend_lb: kgToLb(t.trend_kg), interpolated: t.interpolated })),
    rates: analysis.rates,
    pm_am_offset: analysis.pm_am_offset,
    nutrition, steps, symptoms, days, bowel, phases,
    methods: analysis.methods,
  };
}

export const defaultRange = (db: Db, days = 90) => {
  const to = todayLocal(getSettings(db)['app.timezone']);
  return { from: addDays(to, -(days - 1)), to };
};
