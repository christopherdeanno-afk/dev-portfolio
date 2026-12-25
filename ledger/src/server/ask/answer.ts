import { DateTime } from 'luxon';
import type { Db } from '../db/connection.ts';
import type { Answer } from '../../shared/ask.ts';
import { kgToLb } from '../../shared/units.ts';
import { addDays, daysBetween } from '../../shared/time.ts';
import { parseNumberToken, extractDate } from './parse.ts';
import { progress } from '../domain/summary.ts';
import { dailyNutrition, listMeals } from '../nutrition/meals.ts';
import { listSymptomTypes, listPhases } from '../domain/records.ts';
import { timeline } from '../domain/timeline.ts';
import { searchResearch } from '../research/corpus.ts';
import { planDay } from '../plan/carnivore.ts';

export interface DateRange {
  from: string;
  to: string;
  label: string;
  /** A fuzzy single point in time ("about three weeks ago"). */
  point?: string;
}

const fmt = (d: string) => DateTime.fromISO(d).toFormat('ccc LLL d, yyyy');
const r1 = (n: number) => Math.round(n * 10) / 10;
const r0 = (n: number) => Math.round(n).toLocaleString('en-US');

/** Resolve a time expression in a question to a date range (inclusive). */
export function resolveRange(text: string, today: string): DateRange | null {
  const t = text.toLowerCase();
  const T = DateTime.fromISO(today);
  const n = (s: string) => parseNumberToken(s) ?? NaN;
  let m;
  if ((m = t.match(/\b(?:last|past|previous)\s+(\d+|\w+)\s+(day|week|month)s?\b/))) {
    const k = n(m[1]!);
    const days = m[2] === 'day' ? k : m[2] === 'week' ? k * 7 : Math.round(k * 30.44);
    return { from: addDays(today, -(days - 1)), to: today, label: `the last ${m[1]} ${m[2]}s` };
  }
  if ((m = t.match(/\b(?:about\s+|around\s+|roughly\s+)?(\d+|\w+|a)\s+(day|week|month)s?\s+ago\b/))) {
    const k = m[1] === 'a' ? 1 : n(m[1]!);
    const point = m[2] === 'day' ? T.minus({ days: k }) : m[2] === 'week' ? T.minus({ weeks: k }) : T.minus({ months: k });
    const slack = /about|around|roughly/.test(m[0]) || m[2] !== 'day' ? (m[2] === 'month' ? 7 : 3) : 0;
    return { from: point.minus({ days: slack }).toISODate()!, to: point.plus({ days: slack }).toISODate()!, label: m[0].trim(), point: point.toISODate()! };
  }
  // "the last/past month" = rolling window; "last month" = previous calendar month.
  if ((m = t.match(/\b(?:the\s+(?:last|past)|past)\s+(week|month|year)\b/))) {
    const days = m[1] === 'week' ? 7 : m[1] === 'month' ? 30 : 365;
    return { from: addDays(today, -(days - 1)), to: today, label: `the last ${days} days` };
  }
  if (/\blast\s+week\b/.test(t)) {
    const start = T.minus({ weeks: 1 }).startOf('week');
    return { from: start.toISODate()!, to: start.endOf('week').toISODate()!, label: 'last week' };
  }
  if (/\bthis\s+week\b/.test(t)) return { from: T.startOf('week').toISODate()!, to: today, label: 'this week' };
  if (/\blast\s+month\b/.test(t)) {
    const s = T.minus({ months: 1 }).startOf('month');
    return { from: s.toISODate()!, to: s.endOf('month').toISODate()!, label: s.toFormat('LLLL yyyy') };
  }
  if (/\bthis\s+month\b/.test(t)) return { from: T.startOf('month').toISODate()!, to: today, label: 'this month' };
  if ((m = t.match(/\bsince\s+(.+?)(?:\?|$)/))) {
    const d = extractDate(m[1]!, today);
    if (d.phrase) return { from: d.date, to: today, label: `since ${fmt(d.date)}` };
  }
  if (/\b(?:today|this\s+morning|tonight)\b/.test(t)) return { from: today, to: today, label: 'today', point: today };
  const d = extractDate(text, today);
  if (d.phrase) return { from: d.date, to: d.date, label: fmt(d.date), point: d.date };
  return null;
}

type Handler = (db: Db, q: string, ctx: { today: string; tz: string }) => Answer | null;

const weightOn: Handler = (db, q, { today }) => {
  if (!/\bweigh(?:t|ed)?\b/i.test(q) || /\blost|lose|losing|rate|fast|quick/i.test(q)) return null;
  const range = resolveRange(q, today) ?? { from: today, to: today, label: 'today', point: today };
  const rows = db.sql
    .prepare(`SELECT id, local_date, observed_at, value, unit, weight_kg, context, source_type FROM weight_observation
      WHERE deleted_at IS NULL AND local_date BETWEEN ? AND ? ORDER BY observed_at`)
    .all(range.from, range.to) as { id: string; local_date: string; value: number; unit: string; weight_kg: number; context: string; source_type: string }[];
  if (!rows.length) {
    const before = db.sql.prepare(`SELECT local_date, weight_kg FROM weight_observation WHERE deleted_at IS NULL AND local_date < ? ORDER BY observed_at DESC LIMIT 1`).get(range.from) as { local_date: string; weight_kg: number } | undefined;
    const after = db.sql.prepare(`SELECT local_date, weight_kg FROM weight_observation WHERE deleted_at IS NULL AND local_date > ? ORDER BY observed_at LIMIT 1`).get(range.to) as { local_date: string; weight_kg: number } | undefined;
    const near = [before && `${r1(kgToLb(before.weight_kg))} lb on ${fmt(before.local_date)}`, after && `${r1(kgToLb(after.weight_kg))} lb on ${fmt(after.local_date)}`].filter(Boolean);
    return { tier: 0, handler: 'weight_on_date', text: `No weight recorded for ${range.label}.${near.length ? ` Nearest: ${near.join('; ')}.` : ''}`, evidence: [], caveats: [] };
  }
  const point = range.point;
  const pick = point ? [...rows].sort((a, b) => Math.abs(daysBetween(point, a.local_date)) - Math.abs(daysBetween(point, b.local_date)) || (a.context === 'am' ? -1 : 1)) : rows;
  const shown = point && range.from !== range.to ? pick.slice(0, 3) : rows;
  const lines = shown.map((w) => `${r1(kgToLb(w.weight_kg))} lb${w.context !== 'other' ? ` (${w.context.toUpperCase()})` : ''} on ${fmt(w.local_date)}`);
  return {
    tier: 0, handler: 'weight_on_date',
    text: shown.length === 1 ? `You weighed ${lines[0]}.` : `Weights for ${range.label}:\n${lines.map((l) => '• ' + l).join('\n')}`,
    evidence: shown.map((w) => ({ kind: 'weight', id: w.id, date: w.local_date, label: `${w.value} ${w.unit}` })),
    caveats: shown.some((w) => w.source_type !== 'direct_measurement') ? ['Some values are not direct scale measurements (see sources).'] : [],
  };
};

const lost: Handler = (db, q) => {
  if (!/\b(?:lost|remain|remaining|left\s+to\s+lose|goal|progress|to\s+go)\b/i.test(q)) return null;
  const p = progress(db);
  if (p.lost_lb === null) return { tier: 0, handler: 'progress', text: 'No weights recorded yet, so progress cannot be calculated.', evidence: [], caveats: [] };
  return {
    tier: 0, handler: 'progress',
    text: `Lost ${r1(p.lost_lb)} lb of your ${p.goal_total_loss_lb} lb goal (${Math.round((p.fraction ?? 0) * 100)}%). ${r1(p.remaining_lb!)} lb remaining.\nBaseline ${r1(p.baseline!.weight_lb)} lb (${p.baseline!.source === 'setting' ? 'set in settings' : `first measurement, ${fmt(p.baseline!.date!)}`}); current trend weight ${r1(p.trend_lb!)} lb.`,
    evidence: [{ kind: 'method', label: 'Trend weight: exponentially smoothed (α=0.1) morning weights' }],
    caveats: ['Uses the smoothed trend, not a single scale reading, so day-to-day water swings do not distort progress.'],
  };
};

const rate: Handler = (db, q) => {
  if (!/\b(?:rate|how\s+(?:fast|quick(?:ly)?)|per\s+week|losing\s+weight|slow(?:ed|ing)?\s+down|plateau)\b/i.test(q)) return null;
  const p = progress(db);
  const lines = p.rates.map((r) =>
    r.confidence === 'insufficient'
      ? `• ${r.window_days} days: not enough weights (${r.n})`
      : `• ${r.window_days} days: ${r.lb_per_week <= 0 ? 'losing' : 'gaining'} ${r1(Math.abs(r.lb_per_week))} lb/week (95% CI ${r1(r.ci95_lb_per_week[0])} to ${r1(r.ci95_lb_per_week[1])}; ${r.n} weigh-ins; ${r.confidence} confidence)`,
  );
  return {
    tier: 0, handler: 'rate_of_change', text: `Rate of weight change:\n${lines.join('\n')}`,
    evidence: [{ kind: 'method', label: 'Least-squares slope of morning weights per window' }],
    caveats: ['Confidence intervals assume independent day-to-day noise; water retention makes them somewhat optimistic.'],
  };
};

const NUTRIENT_WORDS: [RegExp, string, string, string][] = [
  [/\bprotein\b/i, 'protein_g', 'protein', 'g'],
  [/\bfat\b/i, 'fat_g', 'fat', 'g'],
  [/\bcarb(?:s|ohydrates?)?\b/i, 'carb_g', 'carbohydrate', 'g'],
  [/\bfiber|fibre\b/i, 'fiber_g', 'fiber', 'g'],
  [/\bsodium|salt\b/i, 'sodium_mg', 'sodium', 'mg'],
  [/\bcalories|kcal|cals?\b|\beat(?:ing)?\s+(?:on\s+)?average\b/i, 'energy_kcal', 'calories', 'kcal'],
];

const nutrition: Handler = (db, q, { today }) => {
  const hits = NUTRIENT_WORDS.filter(([re]) => re.test(q));
  if (!hits.length || /\bwhat\s+did\s+i\s+eat\b/i.test(q)) return null;
  const range = resolveRange(q, today) ?? (/\baverag/i.test(q) ? { from: addDays(today, -6), to: today, label: 'the last 7 days' } : { from: today, to: today, label: 'today' });
  const days = dailyNutrition(db, range.from, range.to);
  const span = daysBetween(range.from, range.to) + 1;
  const complete = days.filter((d) => d.food_log_status === 'complete');
  const basis = complete.length >= Math.max(1, Math.ceil(days.length / 2)) ? complete : days;
  const caveats: string[] = [];
  if (!days.length) return { tier: 0, handler: 'nutrition', text: `No food logged for ${range.label}.`, evidence: [], caveats: [] };
  if (days.length < span) caveats.push(`${span - days.length} of ${span} days have no food logged and are excluded.`);
  const notComplete = days.filter((d) => d.food_log_status !== 'complete').length;
  if (basis === complete && notComplete) caveats.push(`Average uses the ${complete.length} days marked complete; ${notComplete} partial/unmarked day(s) excluded.`);
  else if (notComplete) caveats.push(`${notComplete} day(s) not marked complete — totals may undercount.`);
  const missing = days.reduce((a, d) => a + d.items_missing_energy, 0);
  if (missing) caveats.push(`${missing} item(s) have no calorie data.`);
  const lines = hits.map(([, key, name, unit]) => {
    const vals = basis.map((d) => d.totals[key as keyof typeof d.totals]).filter((v): v is number => v !== null);
    if (!vals.length) return `${name}: no data`;
    const avg = vals.reduce((a, b) => a + b, 0) / vals.length;
    return basis.length === 1 ? `${name}: ${r0(avg)} ${unit}` : `${name}: ${r0(avg)} ${unit}/day average over ${vals.length} day(s)`;
  });
  return {
    tier: 0, handler: 'nutrition', text: `${range.label[0]!.toUpperCase() + range.label.slice(1)} — ${lines.join('; ')}.`,
    evidence: basis.map((d) => ({ kind: 'day', date: d.local_date, label: `${d.local_date}: ${r0(d.totals.energy_kcal ?? 0)} kcal (${d.food_log_status})` })),
    caveats,
    table: { columns: ['Date', 'kcal', 'Protein g', 'Fat g', 'Carb g', 'Log'], rows: days.map((d) => [d.local_date, r0(d.totals.energy_kcal ?? 0), r0(d.totals.protein_g ?? 0), r0(d.totals.fat_g ?? 0), r0(d.totals.carb_g ?? 0), d.food_log_status]) },
  };
};

const ate: Handler = (db, q, { today }) => {
  if (!/\bwhat\s+(?:did|have)\s+i\s+(?:eat|eaten|had)\b|\bwhat\s+i\s+ate\b|\bmeals?\s+(?:on|for|yesterday|today)\b/i.test(q)) return null;
  const range = resolveRange(q, today) ?? { from: today, to: today, label: 'today' };
  const meals = listMeals(db, range.from, range.to);
  if (!meals.length) return { tier: 0, handler: 'meals', text: `Nothing logged for ${range.label}.`, evidence: [], caveats: [] };
  const lines = meals.map((m) => {
    const items = m.items.map((i) => `${i.quantity} ${i.unit} ${i.food_name} (${r0(i.grams)} g)`).join(', ');
    return `• ${m.local_date}${m.slot ? ' ' + m.slot : ''}: ${items} — ${r0(m.totals.energy_kcal ?? 0)} kcal`;
  });
  return { tier: 0, handler: 'meals', text: `Meals for ${range.label}:\n${lines.join('\n')}`, evidence: meals.map((m) => ({ kind: 'meal', id: m.id, date: m.local_date, label: 'meal' })), caveats: [] };
};

const steps: Handler = (db, q, { today }) => {
  if (!/\bsteps?\b/i.test(q)) return null;
  const range = resolveRange(q, today) ?? { from: today, to: today, label: 'today' };
  const rows = db.sql
    .prepare(`SELECT a.local_date, a.value FROM activity_observation a WHERE a.deleted_at IS NULL AND a.metric = 'steps' AND a.period = 'day_total' AND a.local_date BETWEEN ? AND ?
      AND a.observed_at = (SELECT max(b.observed_at) FROM activity_observation b WHERE b.deleted_at IS NULL AND b.metric = 'steps' AND b.period = 'day_total' AND b.local_date = a.local_date) ORDER BY a.local_date`)
    .all(range.from, range.to) as { local_date: string; value: number }[];
  if (!rows.length) return { tier: 0, handler: 'steps', text: `No steps recorded for ${range.label}.`, evidence: [], caveats: [] };
  const avg = rows.reduce((a, r) => a + r.value, 0) / rows.length;
  const span = daysBetween(range.from, range.to) + 1;
  return {
    tier: 0, handler: 'steps',
    text: rows.length === 1 ? `${r0(rows[0]!.value)} steps on ${fmt(rows[0]!.local_date)}.` : `${r0(avg)} steps/day average for ${range.label} (${rows.length} day(s) recorded).`,
    evidence: rows.map((r) => ({ kind: 'activity', date: r.local_date, label: `${r0(r.value)} steps` })),
    caveats: rows.length < span && span > 1 ? [`${span - rows.length} day(s) without a step count are excluded.`] : [],
  };
};

const lastBowel: Handler = (db, q) => {
  if (!/\b(?:last|latest|recent)\b.*\b(?:bowel|bm|poop|shit|stool)\b|\bwhen\b.*\b(?:bowel|bm|poop|pooped|shit)\b/i.test(q)) return null;
  const r = db.sql.prepare(`SELECT id, observed_at, local_date, time_precision, bristol FROM bowel_movement WHERE deleted_at IS NULL ORDER BY observed_at DESC LIMIT 1`).get() as
    | { id: string; observed_at: string; local_date: string; time_precision: string; bristol: number | null }
    | undefined;
  if (!r) return { tier: 0, handler: 'last_bowel', text: 'No bowel movements recorded yet.', evidence: [], caveats: [] };
  const hours = (Date.now() - Date.parse(r.observed_at)) / 3600_000;
  const when = r.time_precision === 'exact' ? DateTime.fromISO(r.observed_at).toFormat("ccc LLL d 'at' h:mm a") : fmt(r.local_date);
  return { tier: 0, handler: 'last_bowel', text: `Last bowel movement: ${when}${r.time_precision === 'exact' ? ` (${hours < 48 ? Math.round(hours) + ' hours' : r1(hours / 24) + ' days'} ago)` : ''}${r.bristol ? `, Bristol ${r.bristol}` : ''}.`, evidence: [{ kind: 'bowel', id: r.id, date: r.local_date, label: 'bowel movement' }], caveats: [] };
};

const symptom: Handler = (db, q, { today }) => {
  const types = listSymptomTypes(db);
  const lower = q.toLowerCase();
  const t = types.find((s) => s.aliases.some((a) => new RegExp(`\\b${a.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\b`, 'i').test(lower)) || lower.includes(s.name.toLowerCase()));
  if (!t) return null;
  const range = resolveRange(q, today) ?? (/\blast\b/.test(lower) && !/\blast\s+(?:week|month|\d)/.test(lower) ? { from: '0000-01-01', to: today, label: 'all time' } : { from: addDays(today, -29), to: today, label: 'the last 30 days' });
  const rows = db.sql
    .prepare(`SELECT id, local_date, present, severity, location, note FROM symptom_observation WHERE deleted_at IS NULL AND symptom_type_id = ? AND local_date BETWEEN ? AND ? ORDER BY observed_at DESC`)
    .all(t.id, range.from, range.to) as { id: string; local_date: string; present: number; severity: number | null; location: string | null; note: string | null }[];
  if (/\blast\b/.test(lower) && /\b(?:when|last\s+(?:flare|time|episode))\b/.test(lower)) {
    const last = rows.find((r) => r.present);
    return { tier: 0, handler: 'symptom_last', text: last ? `Last recorded ${t.name.toLowerCase()}: ${fmt(last.local_date)}${last.severity !== null ? `, severity ${last.severity}/10` : ''}${last.location ? `, ${last.location}` : ''}.` : `No ${t.name.toLowerCase()} recorded.`, evidence: last ? [{ kind: 'symptom', id: last.id, date: last.local_date, label: t.name }] : [], caveats: [] };
  }
  if (!rows.length) return { tier: 0, handler: 'symptom_summary', text: `No ${t.name.toLowerCase()} entries for ${range.label}.`, evidence: [], caveats: ['Days without an entry are unknown, not symptom-free.'] };
  const present = rows.filter((r) => r.present);
  const sev = present.map((r) => r.severity).filter((v): v is number => v !== null);
  const days = new Set(rows.map((r) => r.local_date)).size;
  return {
    tier: 0, handler: 'symptom_summary',
    text: `${t.name} for ${range.label}: ${new Set(present.map((r) => r.local_date)).size} day(s) present out of ${days} day(s) with an entry${sev.length ? `; average severity ${r1(sev.reduce((a, b) => a + b, 0) / sev.length)}/10 (max ${Math.max(...sev)})` : ''}.`,
    evidence: rows.slice(0, 50).map((r) => ({ kind: 'symptom', id: r.id, date: r.local_date, label: r.present ? (r.severity !== null ? `${r.severity}/10` : 'present') : 'absent' })),
    caveats: ['Days without an entry are unknown, not symptom-free.'],
    table: { columns: ['Date', 'Present', 'Severity', 'Location', 'Note'], rows: rows.map((r) => [r.local_date, r.present ? 'yes' : 'no', r.severity, r.location, r.note]) },
  };
};

const adherence: Handler = (db, q, { today }) => {
  if (!/\b(?:strict|on\s+plan|off\s+plan|adherence|cheat|deviat)\w*/i.test(q)) return null;
  const range = resolveRange(q, today) ?? { from: '0000-01-01', to: today, label: 'all recorded days' };
  const rows = db.sql.prepare(`SELECT local_date, adherence FROM day_record WHERE adherence <> 'unknown' AND local_date BETWEEN ? AND ? ORDER BY local_date`).all(range.from, range.to) as { local_date: string; adherence: string }[];
  const count = (k: string) => rows.filter((r) => r.adherence === k).length;
  let streak = 0;
  for (let d = today; ; d = addDays(d, -1)) {
    const r = rows.find((x) => x.local_date === d);
    if (r?.adherence === 'on_plan') streak++;
    else if (d !== today || r) break;
  }
  const phases = listPhases(db).slice(0, 1);
  return {
    tier: 0, handler: 'adherence',
    text: `For ${range.label}: ${count('on_plan')} on-plan day(s), ${count('minor_deviation')} minor deviation(s), ${count('off_plan')} off-plan day(s). Current on-plan streak: ${streak} day(s).${phases[0] ? ` Current phase: ${phases[0].phase_name} since ${fmt(phases[0].start_date)}.` : ''}`,
    evidence: [], caveats: ['Counts only days you labelled; unlabelled days are unknown.'],
  };
};

const find: Handler = (db, q) => {
  const m = q.match(/^(?:find|search(?:\s+for)?|look\s+for)\s+(?:everything\s+|all\s+|mentions\s+of\s+|where\s+i\s+(?:talked|wrote|said)\s+about\s+|notes?\s+(?:about|on)\s+)?(.+?)\??$/i)
    ?? q.match(/\b(?:mentions?\s+of|talked\s+about|said\s+about|wrote\s+about)\s+(.+?)\??$/i);
  if (!m) return null;
  return searchAnswer(db, m[1]!, 'find');
};

function searchAnswer(db: Db, term: string, handler: string): Answer {
  const words = term.replace(/[^\p{L}\p{N}\s'-]/gu, ' ').split(/\s+/).filter((w) => w.length > 2 && !STOP.has(w.toLowerCase()));
  if (!words.length) return { tier: 0, handler, text: 'Nothing to search for.', evidence: [], caveats: [] };
  const rows = timeline(db, { q: words.join(' '), limit: 30, kinds: ['note', 'raw_input', 'meal', 'symptom', 'bowel', 'deviation', 'context', 'lab_result', 'medication_event', 'weight', 'activity'] });
  return {
    tier: 0, handler,
    text: rows.length ? `Found ${rows.length}${rows.length === 30 ? '+' : ''} record(s) matching “${words.join(' ')}”.` : `No records match “${words.join(' ')}”.`,
    evidence: rows.map((r) => ({ kind: r.kind, id: r.id, date: r.local_date, label: r.title.slice(0, 140) })),
    caveats: ['Keyword search (no AI): matches words and word stems, not meaning.'],
  };
}

const STOP = new Set(['the', 'and', 'what', 'when', 'how', 'did', 'does', 'was', 'were', 'have', 'has', 'about', 'my', 'for', 'with', 'that', 'this', 'from', 'show', 'tell', 'me', 'you', 'are', 'any', 'all', 'last', 'week', 'month', 'today', 'yesterday', 'much', 'many']);

const RESEARCH_Q = /\b(research|according to|my (?:docs|documents|papers)|what does .+ say|why (?:are|is|do|does|should|would)|seed oils?|linoleic|stearic|butyric|oleic|epa|dha|omega|cardiolipin|warburg|mitochondri\w*|insulin resistance|lipid\w*|pufa|oxlam|tallow|de novo|healing|carnivore diet)\b/i;
const PERSONAL_Q = /\b(did i|have i|was i|am i|my (?:weight|calories|steps|symptoms|meals?|day)|i ate|today|yesterday|this week|last week)\b/i;

const research: Handler = (db, q) => {
  if (!RESEARCH_Q.test(q) || PERSONAL_Q.test(q)) return null;
  const hits = searchResearch(db, q, 4);
  if (!hits.length) return { tier: 0, handler: 'research', text: 'Nothing in your research library matches that. Import documents in Settings → Research library.', evidence: [], caveats: [] };
  return {
    tier: 0, handler: 'research',
    text: hits.map((h) => `“${excerpt(h.text, q)}”\n— ${h.title} › ${h.heading_path.split(' › ').slice(1).join(' › ') || 'Introduction'}${h.role === 'foundational' ? ' (foundational)' : ''}`).join('\n\n'),
    evidence: hits.map((h) => ({ kind: 'research_passage', id: h.chunk_id, label: `${h.title}: ${h.heading_path}` })),
    caveats: ['Passages quoted from your research library (keyword match, no AI). Your own tracked data is reported separately.'],
  };
};

/** The 1–3 sentences of a passage that best match the question. */
function excerpt(text: string, q: string) {
  const terms = q.toLowerCase().split(/\W+/).filter((w) => w.length > 3);
  const sentences = text.replace(/\s+/g, ' ').split(/(?<=[.!?])\s+(?=[A-Z*])/);
  const scored = sentences.map((s, i) => ({ i, s, n: terms.filter((t) => s.toLowerCase().includes(t)).length }));
  const best = scored.reduce((a, b) => (b.n > a.n ? b : a), scored[0]!);
  return sentences.slice(best.i, best.i + 2).join(' ').slice(0, 600);
}

const planCheck: Handler = (db, q, { today }) => {
  if (!/\b(?:(?:am|was|did|have) i\b.*\b(?:on plan|off plan|strict|carnivore|stay|eat any seed oil|eaten any)|plan check|check (?:my )?(?:day|plan)|on plan (?:today|yesterday)|how(?:'s| is| was) my (?:plan|day)|linoleic (?:acid )?(?:today|yesterday))\b/i.test(q)) return null;
  const range = resolveRange(q, today);
  const date = range?.point ?? range?.to ?? today;
  const p = planDay(db, date);
  const lines = [
    p.verdict === 'no_food_logged' ? `No food logged for ${fmt(date)}.` : `${fmt(date)}: ${p.verdict.replace(/_/g, ' ')}.`,
    ...p.off_plan.map((o) => `• Off plan: ${o.food_name}: ${o.reason}${o.certainty === 'inferred' ? ' (probably)' : ''}`),
    ...p.questions.map((o) => `• Check: ${o.food_name}: ${o.reason}`),
    ...p.flags.map((f) => `• ${f.text}`),
    p.totals.kcal ? `Linoleic acid from off-plan sources ${p.totals.linoleic_off_plan_pct_kcal === null ? '—' : p.totals.linoleic_off_plan_pct_kcal.toFixed(1) + '%'} of calories (limit ≤ 2%), whole-food ${r1(p.totals.linoleic_whole_food_g)} g · stearic ${r1(p.totals.stearic_g)} g · oleic ${r1(p.totals.oleic_g)} g · EPA+DHA ${r1(p.totals.epa_dha_g * 1000)} mg · net carbs ${r0(p.totals.net_carb_g)} g` : '',
    p.healing ? `Strict day ${p.healing.day}: ${p.healing.phase_label}.` : '',
  ].filter(Boolean);
  return { tier: 0, handler: 'plan_check', text: lines.join('\n'), evidence: p.off_plan.map((o) => ({ kind: 'meal_item', id: o.item_id, date, label: o.food_name })), caveats: p.caveats };
};

const HANDLERS: Handler[] = [find, planCheck, research, lastBowel, weightOn, lost, rate, nutrition, ate, steps, adherence, symptom];

export function answerQuestion(db: Db, q: string, ctx: { today: string; tz: string }): Answer {
  for (const h of HANDLERS) {
    const a = h(db, q, ctx);
    if (a) return a;
  }
  const fallback = searchAnswer(db, q, 'fallback_search');
  fallback.caveats.unshift('This question needs reasoning beyond the built-in calculations. With AI disabled, here are matching records instead.');
  return fallback;
}
