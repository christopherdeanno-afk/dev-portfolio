import { z } from 'zod';
import type { Db } from '../db/connection.ts';
import type { Config } from '../config.ts';
import { uuidv7 } from '../../shared/ids.ts';
import type { Actor, SourceType } from '../../shared/provenance.ts';
import { OBS_KINDS, OBS_KIND_KEYS, ACTIVITY_METRICS, CONTEXT_KINDS, DEVIATION_REASONS, type ObsKind } from '../../shared/schemas.ts';
import { instantAt, todayLocal, localDateOf } from '../../shared/time.ts';
import { getSettings, updateSettings, SettingsSchema } from '../settings.ts';
import { createObservation, updateObservation, softDelete, restore, listObservations, historyOf, insertRow, getRow } from '../domain/observations.ts';
import { daySummary, progress, trendSeries, bmrEstimate, defaultRange } from '../domain/summary.ts';
import { timeline, TIMELINE_KINDS, type TimelineKind } from '../domain/timeline.ts';
import * as rec from '../domain/records.ts';
import * as foods from '../nutrition/foods.ts';
import * as meals from '../nutrition/meals.ts';
import { usdaStatus } from '../nutrition/usda.ts';
import { interpret, submit, recordQuestion } from '../ask/interpret.ts';
import { METHODS } from '../methods/registry.ts';
import { backupNow, listBackups } from '../backup/backup.ts';
import { exportAll } from '../backup/export.ts';
import { schemaVersion } from '../db/connection.ts';
import { ValidationError } from '../errors.ts';
import type { Action } from '../../shared/ask.ts';
import * as research from '../research/corpus.ts';
import { planDay, verifiedRules, foodVerdict, setFoodPlanStatus, PLAN_VERSION } from '../plan/carnivore.ts';

export interface ToolContext {
  db: Db;
  cfg: Config;
  /** Name of the connected client/token, recorded with every write. */
  client: string;
}

export type Access = 'read' | 'write' | 'destructive';

export interface ToolDef {
  name: string;
  title: string;
  description: string;
  access: Access;
  input: z.ZodRawShape;
  run: (ctx: ToolContext, args: any) => unknown | Promise<unknown>;
}

const ACTOR: Actor = 'mcp_client';

// ---- shared argument shapes -------------------------------------------------------------------

const isoDate = z.string().regex(/^\d{4}-\d{2}-\d{2}$/, 'YYYY-MM-DD');
const when = {
  date: isoDate.optional().describe('Local calendar date (YYYY-MM-DD). Omit for today.'),
  time: z.string().regex(/^\d{1,2}:\d{2}$/).optional().describe('Local clock time HH:MM (24h). Omit if unknown; then only the date is recorded.'),
  observed_at: z.string().optional().describe('Exact ISO-8601 instant. Overrides date/time.'),
};
const provenance = {
  provenance: z.enum(['user_stated', 'assistant_inferred', 'historical_recollection']).default('user_stated')
    .describe("user_stated = the user explicitly gave this value now; assistant_inferred = you interpreted/estimated it from vaguer words; historical_recollection = the user is recalling the past (e.g. 'back in March I weighed 340')."),
  user_text: z.string().max(5000).optional().describe("The user's own words this came from, verbatim. Strongly recommended: it is stored permanently as the raw source."),
};
const note = { note: z.string().max(4000).optional() };

const SOURCE: Record<string, SourceType> = {
  user_stated: 'assistant_relayed',
  assistant_inferred: 'cloud_model_extraction',
  historical_recollection: 'historical_self_report',
};

function resolveWhen(db: Db, a: { date?: string; time?: string; observed_at?: string }) {
  const tz = getSettings(db)['app.timezone'];
  if (a.observed_at) return { observed_at: new Date(a.observed_at).toISOString() };
  if (a.time) {
    const date = a.date ?? todayLocal(tz);
    return { observed_at: instantAt(date, a.time.padStart(5, '0'), tz), local_date: date, time_precision: 'exact' as const };
  }
  if (a.date && a.date !== todayLocal(tz)) return { local_date: a.date, time_precision: 'day' as const };
  return {};
}

/** Store the call verbatim as raw input so every MCP-created record traces back to its source. */
function rawInput(ctx: ToolContext, tool: string, args: Record<string, unknown>) {
  const tz = getSettings(ctx.db)['app.timezone'];
  const id = uuidv7();
  const iso = new Date().toISOString();
  const { user_text, ...rest } = args;
  ctx.db.write(ACTOR, () =>
    insertRow(ctx.db, 'raw_input', {
      id, received_at: iso, local_date: localDateOf(iso, tz), tz, channel: 'mcp',
      text: typeof user_text === 'string' && user_text.trim() ? user_text : `[${tool}] ${JSON.stringify(rest)}`,
      interpretation: JSON.stringify({ tool, client: ctx.client, args: rest }), status: 'applied', created_at: iso, updated_at: iso,
    }),
  );
  return id;
}

function prov(ctx: ToolContext, tool: string, args: Record<string, unknown>) {
  const p = (args.provenance as string) ?? 'user_stated';
  const raw_input_id = rawInput(ctx, tool, args);
  return {
    source_type: SOURCE[p]!,
    certainty: p === 'assistant_inferred' ? ('inferred' as const) : ('known' as const),
    raw_input_id,
    source_ref: { raw_input_id, via: 'mcp', client: ctx.client, tool },
  };
}

function resolveSymptom(db: Db, s: string) {
  const t = rec.listSymptomTypes(db, true);
  const n = s.trim().toLowerCase();
  const hit = t.find((x) => x.id === n || x.name.toLowerCase() === n) ?? t.find((x) => x.aliases.includes(n));
  if (!hit) throw new ValidationError(`Unknown symptom "${s}". Known: ${t.map((x) => `${x.id} (${x.name})`).join(', ')}. Use create_symptom_type to add one.`);
  return hit.id;
}

const kindTable = (k: string) => {
  if (!(OBS_KIND_KEYS as string[]).includes(k)) throw new ValidationError(`kind must be one of ${OBS_KIND_KEYS.join(', ')}`);
  return OBS_KINDS[k as ObsKind].table;
};

const mealItem = z.object({
  food_id: z.string().describe('From search_foods'),
  quantity: z.number().positive(),
  unit: z.string().optional().describe('g, oz, lb, tbsp, tsp, cup, slice, piece, large, … Omit when using portion_id or a bare count.'),
  portion_id: z.string().optional().describe('A portion id from get_food'),
  preparation: z.string().optional(),
});

/** Human-readable field list for a kind's schema, for tool descriptions. */
function fieldsOf(k: ObsKind) {
  const js = z.toJSONSchema(OBS_KINDS[k].fields) as { properties?: Record<string, { type?: string; enum?: string[] }>; required?: string[] };
  return Object.entries(js.properties ?? {})
    .map(([f, p]) => `${f}${js.required?.includes(f) ? '*' : ''}${p.enum ? `(${p.enum.join('|')})` : ''}`)
    .join(', ');
}

// ---- tools ------------------------------------------------------------------------------------

export const TOOLS: ToolDef[] = [
  // OVERVIEW / READ
  {
    name: 'get_day', title: 'Get a day', access: 'read',
    description: 'Everything recorded for one local date: weights, meals with nutrition totals, symptoms, bowel movements, activity, sleep/work context, notes, adherence label, deviations, active diet phase, and goal progress.',
    input: { date: isoDate.optional() },
    run: ({ db }, a) => daySummary(db, a.date ?? todayLocal(getSettings(db)['app.timezone'])),
  },
  {
    name: 'get_progress', title: 'Weight-loss progress', access: 'read',
    description: 'Progress toward the total weight-loss goal: baseline, smoothed trend weight, lb lost and remaining, rate of change over 14/28/56 days with 95% CI and confidence, personal AM/PM offset, and the methods used.',
    input: {},
    run: ({ db }) => progress(db),
  },
  {
    name: 'get_trends', title: 'Trend series', access: 'read',
    description: 'Day-indexed series for a date range: raw weights (AM/PM), trend weight, daily nutrition with logging completeness, steps, symptom severities, adherence labels, bowel counts, diet phases. Default: last 90 days.',
    input: { from: isoDate.optional(), to: isoDate.optional(), days: z.number().int().min(1).max(36500).optional() },
    run: ({ db }, a) => {
      const d = defaultRange(db, a.days ?? 90);
      return trendSeries(db, a.from ?? d.from, a.to ?? d.to);
    },
  },
  {
    name: 'daily_nutrition', title: 'Daily nutrition totals', access: 'read',
    description: 'Calories, protein, fat, carbohydrate, fiber, sugars, saturated fat, cholesterol, sodium, potassium per day (derived from logged meals), plus whether each day was marked complete and how many items lack calorie data.',
    input: { from: isoDate, to: isoDate },
    run: ({ db }, a) => meals.dailyNutrition(db, a.from, a.to),
  },
  {
    name: 'get_energy_estimates', title: 'Resting energy estimates', access: 'read',
    description: 'Population-equation estimates of resting energy expenditure (Mifflin–St Jeor, Harris–Benedict/Roza) from the profile and current trend weight. These are priors, not measurements.',
    input: {},
    run: ({ db }) => bmrEstimate(db),
  },
  {
    name: 'ask', title: 'Ask (built-in answers)', access: 'read',
    description: "Answer a question with the app's deterministic handlers (weights on dates, loss, rate, calories/macros over periods, meals eaten, steps, last bowel movement, symptom summaries, adherence counts, keyword search). Returns the answer text, evidence records and caveats.",
    input: { question: z.string().min(1).max(2000) },
    run: ({ db }, a) => {
      const p = interpret(db, a.question);
      if (p.mode === 'question' && p.answer) {
        recordQuestion(db, a.question, p.answer, ACTOR);
        return p.answer;
      }
      return { note: 'This looks like a log entry, not a question. Use preview_log / log_text to record it.', interpretation: p.actions.map((x) => x.label) };
    },
  },
  {
    name: 'search_history', title: 'Search history', access: 'read',
    description: `Unified chronological timeline, newest first, with optional full-text search and filters. kinds: ${TIMELINE_KINDS.join(', ')} (raw_input = everything the user ever typed). Page with before=<observed_at of last row>.`,
    input: {
      query: z.string().optional(), kinds: z.array(z.enum(TIMELINE_KINDS)).optional(),
      from: isoDate.optional(), to: isoDate.optional(), before: z.string().optional(), limit: z.number().int().min(1).max(1000).default(100),
    },
    run: ({ db }, a) => timeline(db, { q: a.query, kinds: a.kinds as TimelineKind[] | undefined, from: a.from, to: a.to, before: a.before, limit: a.limit }),
  },
  {
    name: 'list_records', title: 'List records of a kind', access: 'read',
    description: `Full rows (all fields incl. provenance) of one observation kind, newest first. kind: ${OBS_KIND_KEYS.join(', ')}.`,
    input: { kind: z.enum(OBS_KIND_KEYS as [ObsKind, ...ObsKind[]]), from: isoDate.optional(), to: isoDate.optional(), limit: z.number().int().min(1).max(5000).default(200) },
    run: ({ db }, a) => listObservations(db, a.kind, { from: a.from, to: a.to, limit: a.limit }),
  },
  {
    name: 'get_record', title: 'Get one record', access: 'read',
    description: 'One record by table and id, e.g. table=weight_observation, meal, note, food, diet_phase.',
    input: { table: z.string(), id: z.string() },
    run: ({ db }, a) => {
      if (!/^[a-z_]+$/.test(a.table) || ['api_token', 'device', 'audit_context'].includes(a.table)) throw new ValidationError('invalid table');
      return a.table === 'meal' ? meals.getMeal(db, a.id) : getRow(db, a.table, a.id);
    },
  },
  {
    name: 'get_record_history', title: 'Change history of a record', access: 'read',
    description: 'Audit trail for one record: every insert/update/delete with timestamp, actor (user, mcp_client, …), reason, and before/after values. Corrections never erase originals.',
    input: { table: z.string(), id: z.string() },
    run: ({ db }, a) => historyOf(db, a.table, a.id),
  },
  {
    name: 'list_meals', title: 'List meals', access: 'read',
    description: 'Meals with items (food, quantity, unit, grams, nutrients) and totals for a date range.',
    input: { from: isoDate, to: isoDate },
    run: ({ db }, a) => meals.listMeals(db, a.from, a.to),
  },
  {
    name: 'search_foods', title: 'Search foods', access: 'read',
    description: "Search the food database (USDA FoodData Central + the user's own foods). Results are ranked by the user's history first. Returns ids for create_meal/add_meal_items. Empty query = recently used foods.",
    input: { query: z.string().default(''), limit: z.number().int().min(1).max(50).default(15) },
    run: ({ db }, a) => (a.query.trim() ? foods.searchFoods(db, a.query, a.limit) : foods.recentFoods(db, a.limit)),
  },
  {
    name: 'get_food', title: 'Get food details', access: 'read',
    description: 'A food with current nutrient revision (per 100 g), full nutrient profile, portions (with gram weights), aliases and revision history.',
    input: { food_id: z.string() },
    run: ({ db }, a) => foods.getFood(db, a.food_id),
  },
  {
    name: 'list_aliases', title: 'Remembered phrases', access: 'read',
    description: 'Phrases the app resolves deterministically to a food or saved meal (e.g. "usual eggs").',
    input: {},
    run: ({ db }) => foods.listAliases(db),
  },
  {
    name: 'list_saved_meals', title: 'Saved meals', access: 'read',
    description: 'Saved meal templates ("usual breakfast") with their items.',
    input: {},
    run: ({ db }) => meals.listTemplates(db),
  },
  {
    name: 'list_phases', title: 'Diet phases', access: 'read',
    description: 'Labelled diet phases (non-overlapping date ranges) and available phase types.',
    input: {},
    run: ({ db }) => ({ phases: rec.listPhases(db), types: rec.listPhaseTypes(db) }),
  },
  {
    name: 'list_symptom_types', title: 'Symptom types', access: 'read',
    description: 'Tracked symptom types with ids, names, aliases, pinned/archived state.',
    input: {},
    run: ({ db }) => rec.listSymptomTypes(db, true),
  },
  {
    name: 'list_medications', title: 'Medications & supplements', access: 'read',
    description: 'Medications/supplements with their latest start/change/stop event.',
    input: {},
    run: ({ db }) => rec.listMedications(db),
  },
  {
    name: 'get_settings', title: 'Settings & profile', access: 'read',
    description: 'Profile (sex, birth date, height), weight-loss goal and baseline, time zone, units, backup settings.',
    input: {},
    run: ({ db }) => getSettings(db),
  },
  {
    name: 'get_methods', title: 'Methods library', access: 'read',
    description: 'Every calculation method the app uses: equation, units, inputs, assumptions, limitations, references, version.',
    input: {},
    run: () => Object.values(METHODS),
  },
  {
    name: 'get_system_status', title: 'System status', access: 'read',
    description: 'Schema version, record counts, food database status, recent backups.',
    input: {},
    run: ({ db, cfg }) => ({
      schema_version: schemaVersion(db.sql),
      counts: Object.fromEntries(['weight_observation', 'meal', 'meal_item', 'symptom_observation', 'bowel_movement', 'activity_observation', 'note', 'lab_result', 'raw_input', 'audit_event'].map((t) => [t, (db.sql.prepare(`SELECT count(*) n FROM "${t}"`).get() as { n: number }).n])),
      usda: usdaStatus(db),
      backups: listBackups(cfg.backupDir).slice(0, 5),
    }),
  },
  {
    name: 'preview_log', title: 'Preview a log entry', access: 'read',
    description: 'Interpret free text exactly as the app would (weights, meals with food matches and grams, symptoms, bowel, activity, adherence…) WITHOUT saving. Use to check ambiguous entries, then call submit_log with the (optionally edited) actions.',
    input: { text: z.string().min(1).max(5000) },
    run: ({ db }, a) => interpret(db, a.text),
  },

  // RESEARCH & PLAN
  {
    name: 'search_research', title: 'Search the research library', access: 'read',
    description: "Search the user's own research documents. They are the authoritative foundation of his diet; 'healthy lipids' is the foundational document. Returns passages with document, section and exact character offsets. Quote these rather than general knowledge when explaining the plan.",
    input: { query: z.string().min(1).max(500), limit: z.number().int().min(1).max(20).default(6) },
    run: ({ db }, a) => research.searchResearch(db, a.query, a.limit),
  },
  {
    name: 'get_research_passage', title: 'Get a research passage', access: 'read',
    description: 'Full text of one passage (chunk) by id, with its document and section.',
    input: { passage_id: z.string() },
    run: ({ db }, a) => research.getPassage(db, a.passage_id),
  },
  {
    name: 'list_research_documents', title: 'List research documents', access: 'read',
    description: 'Research documents in the library with role (foundational/core/context), version and passage counts.',
    input: {},
    run: ({ db }) => research.listResearch(db),
  },
  {
    name: 'get_research_document', title: 'Read a research document', access: 'read',
    description: 'All passages of one research document in order (use list_research_documents for ids).',
    input: { document_id: z.string() },
    run: ({ db }, a) => research.getResearchDocument(db, a.document_id),
  },
  {
    name: 'get_plan', title: 'Get the diet plan rules', access: 'read',
    description: "The user's strict carnivore plan as rules derived from his research, each with verified citations (document + exact quote + passage id), plus explicit user decisions (e.g. olive oil and cocoa butter are allowed exceptions).",
    input: {},
    run: ({ db }) => ({ version: PLAN_VERSION, rules: verifiedRules(db) }),
  },
  {
    name: 'check_day_plan', title: 'Check a day against the plan', access: 'read',
    description: 'Every food eaten on a date classified against the carnivore plan (on/off plan with reasons and rule ids), linoleic acid split into whole-food (not limited) and off-plan sources (limit ≤ 2% of calories, the user decided LA is less harmful in a whole-food matrix), stearic/butyric/oleic/EPA/DHA grams, net carbs, sugars, healing-timeline phase if in a strict phase, and caveats.',
    input: { date: isoDate.optional() },
    run: ({ db }, a) => planDay(db, a.date ?? todayLocal(getSettings(db)['app.timezone'])),
  },
  {
    name: 'check_food', title: 'Check a food against the plan', access: 'read',
    description: 'How a specific food (id from search_foods) counts against the carnivore plan, and why.',
    input: { food_id: z.string() },
    run: ({ db }, a) => foodVerdict(db, a.food_id),
  },
  {
    name: 'set_food_plan_status', title: 'Decide how a food counts', access: 'write',
    description: "Record the user's decision that a food is on_plan or off_plan (e.g. coffee, which the research does not address). null clears the decision. Only on the user's explicit instruction.",
    input: { food_id: z.string(), plan_status: z.enum(['on_plan', 'off_plan']).nullable(), note: z.string().max(500).optional() },
    run: ({ db }, a) => setFoodPlanStatus(db, a.food_id, a.plan_status, a.note ?? null, ACTOR),
  },
  {
    name: 'set_research_role', title: 'Set a research document role', access: 'write',
    description: 'Mark a research document foundational, core or context.',
    input: { document_id: z.string(), role: z.enum(['foundational', 'core', 'context']) },
    run: ({ db }, a) => research.setResearchRole(db, a.document_id, a.role, ACTOR),
  },
  {
    name: 'import_research_text', title: 'Add a research document', access: 'write',
    description: 'Add a new research document (markdown or plain text) to the library, e.g. one the user wrote with you. The text is stored exactly as given. Re-using a filename creates a new version.',
    input: { filename: z.string().regex(/\.(txt|md)$/i, 'must end in .txt or .md'), text: z.string().min(1).max(2_000_000), role: z.enum(['foundational', 'core', 'context']).optional() },
    run: ({ db, cfg }, a) => {
      const r = research.importResearch(db, cfg, { filename: a.filename, data: Buffer.from(a.text, 'utf8'), role: a.role, note: 'Added via MCP assistant' }, ACTOR);
      return { status: r.status, document_id: r.document.id, title: r.document.title, version: r.document.version, passages: r.chunks };
    },
  },

  // LOGGING / WRITE
  {
    name: 'log_text', title: 'Log free text', access: 'write',
    description: "Record a free-text entry the way the user would type it in the app, e.g. '291.4 this morning', '4 eggs fried in 2 tbsp butter and 6 slices bacon', 'tired 6, bloated', 'bm type 4', '4832 steps'. Pass the user's words verbatim. If any part is ambiguous (e.g. an unconfirmed food match) nothing is saved and the proposal is returned; confirm with the user, then call submit_log or set accept_ambiguous=true.",
    input: { text: z.string().min(1).max(5000), date: isoDate.optional().describe('Override the date the text implies'), accept_ambiguous: z.boolean().default(false), save_note: z.boolean().default(false).describe('Also keep the full text as a note') },
    run: (ctx, a) => {
      const p = interpret(ctx.db, a.text);
      if (p.mode === 'question') return { saved: false, note: 'That is a question; use ask.', answer: p.answer };
      if (a.date) p.date = a.date;
      const ambiguous = p.actions.filter((x) => x.certainty === 'ambiguous' || (x.kind === 'meal' && x.data.items.some((i) => i.problem || !i.food_id)));
      if (!p.actions.length && !a.save_note) return { saved: false, note: 'Nothing structured recognised. Use add_note, or a specific log_* tool.', proposal: p };
      if (ambiguous.length && !a.accept_ambiguous) return { saved: false, needs_confirmation: ambiguous.map((x) => x.label), proposal: p };
      const r = submit(ctx.db, { text: a.text, date: p.date, actions: p.actions, save_note: a.save_note, channel: 'mcp' }, { actor: ACTOR, source: 'assistant_relayed', sourceRef: { via: 'mcp', client: ctx.client } });
      return { saved: true, ...r };
    },
  },
  {
    name: 'submit_log', title: 'Submit a previewed log', access: 'write',
    description: 'Save the actions returned by preview_log (you may edit quantities, units, portion_id, or swap food_id to another candidate first). Nutrition is recomputed server-side.',
    input: { text: z.string().min(1).max(5000), date: isoDate, actions: z.array(z.record(z.string(), z.unknown())).min(0).max(50), save_note: z.boolean().default(false) },
    run: (ctx, a) => submit(ctx.db, { text: a.text, date: a.date, actions: a.actions as unknown as Action[], save_note: a.save_note, channel: 'mcp' }, { actor: ACTOR, source: 'assistant_relayed', sourceRef: { via: 'mcp', client: ctx.client } }),
  },
  {
    name: 'log_weight', title: 'Log a weight', access: 'write',
    description: 'Record a body-weight reading. context: am (morning, the most comparable), pm (evening), other.',
    input: { value: z.number().positive(), unit: z.enum(['lb', 'kg']).default('lb'), context: z.enum(['am', 'pm', 'other']).default('other'), ...when, ...note, ...provenance },
    run: (ctx, a) => createObservation(ctx.db, 'weight', { value: a.value, unit: a.unit, context: a.context, note: a.note, ...resolveWhen(ctx.db, a), ...prov(ctx, 'log_weight', a) }, ACTOR),
  },
  {
    name: 'log_symptom', title: 'Log a symptom', access: 'write',
    description: 'Record a symptom observation. symptom = id, name or alias (see list_symptom_types). severity 0–10 (0 = absent). present=false records an explicit "none today", which is valuable data.',
    input: {
      symptom: z.string(), severity: z.number().min(0).max(10).optional(), present: z.boolean().optional(),
      location: z.string().optional(), duration_minutes: z.number().min(0).optional(), ...when, ...note, ...provenance,
    },
    run: (ctx, a) => {
      const present = a.present ?? (a.severity === undefined ? true : a.severity > 0);
      return createObservation(ctx.db, 'symptom', {
        symptom_type_id: resolveSymptom(ctx.db, a.symptom), present, severity: a.severity ?? (present ? null : 0),
        location: a.location, duration_minutes: a.duration_minutes, note: a.note, ...resolveWhen(ctx.db, a), ...prov(ctx, 'log_symptom', a),
      }, ACTOR);
    },
  },
  {
    name: 'log_bowel_movement', title: 'Log a bowel movement', access: 'write',
    description: 'Record a bowel movement. Optional: Bristol type 1–7, straining, incomplete evacuation, pain 0–10, blood (none|trace|visible), urgency.',
    input: {
      bristol: z.number().int().min(1).max(7).optional(), straining: z.boolean().optional(), incomplete: z.boolean().optional(),
      pain: z.number().min(0).max(10).optional(), blood: z.enum(['none', 'trace', 'visible']).optional(), urgency: z.boolean().optional(), ...when, ...note, ...provenance,
    },
    run: (ctx, a) => createObservation(ctx.db, 'bowel', { bristol: a.bristol, straining: a.straining, incomplete: a.incomplete, pain: a.pain, blood: a.blood, urgency: a.urgency, note: a.note, ...resolveWhen(ctx.db, a), ...prov(ctx, 'log_bowel_movement', a) }, ACTOR),
  },
  {
    name: 'log_activity', title: 'Log activity', access: 'write',
    description: `Record an activity number (usually an Apple Watch daily total). metric: ${Object.keys(ACTIVITY_METRICS).join(', ')}. For day totals the latest entry for a date is the current value; earlier ones are kept.`,
    input: { metric: z.enum(Object.keys(ACTIVITY_METRICS) as [string, ...string[]]), value: z.number().min(0), period: z.enum(['day_total', 'session']).default('day_total'), device: z.string().optional(), ...when, ...note, ...provenance },
    run: (ctx, a) => createObservation(ctx.db, 'activity', { metric: a.metric, value: a.value, period: a.period, device: a.device ?? null, note: a.note, ...resolveWhen(ctx.db, a), ...prov(ctx, 'log_activity', a), source_type: a.provenance === 'user_stated' ? 'wearable_manual' : SOURCE[a.provenance] }, ACTOR),
  },
  {
    name: 'log_context', title: 'Log daily context', access: 'write',
    description: `Record context such as sleep or work. kind: ${Object.entries(CONTEXT_KINDS).map(([k, v]) => `${k} (${v.value === 'num' ? 'value_num' : 'value_text'})`).join(', ')}. work_day values: day_off, mostly_driving, desk, on_feet, physically_demanding.`,
    input: { kind: z.enum(Object.keys(CONTEXT_KINDS) as [string, ...string[]]), value_num: z.number().optional(), value_text: z.string().max(500).optional(), ...when, ...note, ...provenance },
    run: (ctx, a) => createObservation(ctx.db, 'context', { kind: a.kind, value_num: a.value_num ?? null, value_text: a.value_text ?? null, note: a.note, ...resolveWhen(ctx.db, a), ...prov(ctx, 'log_context', a) }, ACTOR),
  },
  {
    name: 'add_note', title: 'Add a note', access: 'write',
    description: 'Save a free-text note (kept verbatim and full-text indexed).',
    input: { text: z.string().min(1).max(50000), tags: z.array(z.string().max(50)).max(30).default([]), ...when, ...provenance },
    run: (ctx, a) => createObservation(ctx.db, 'note', { text: a.text, tags: a.tags, ...resolveWhen(ctx.db, a), ...prov(ctx, 'add_note', a), ...(a.provenance === 'user_stated' ? { source_type: 'assistant_relayed' } : {}) }, ACTOR),
  },
  {
    name: 'set_day', title: 'Set day labels', access: 'write',
    description: 'Set the adherence label (unknown|on_plan|minor_deviation|off_plan) and/or food-log completeness (unknown|partial|complete) for a date. Mark complete only when the user says everything eaten that day is logged.',
    input: { date: isoDate.optional(), adherence: z.enum(['unknown', 'on_plan', 'minor_deviation', 'off_plan']).optional(), food_log_status: z.enum(['unknown', 'partial', 'complete']).optional(), note: z.string().max(4000).optional() },
    run: ({ db }, a) => rec.setDayRecord(db, a.date ?? todayLocal(getSettings(db)['app.timezone']), { adherence: a.adherence, food_log_status: a.food_log_status, note: a.note }, ACTOR),
  },
  {
    name: 'log_deviation', title: 'Log a deviation from plan', access: 'write',
    description: `Record going off plan, with reasons (data, not judgment). reasons: ${DEVIATION_REASONS.join(', ')}. Also sets the day's adherence label unless set_adherence=false.`,
    input: { reasons: z.array(z.enum(DEVIATION_REASONS)).default([]), description: z.string().max(2000).optional(), severity: z.enum(['minor_deviation', 'off_plan']).default('off_plan'), set_adherence: z.boolean().default(true), meal_id: z.string().optional(), ...when, ...provenance },
    run: (ctx, a) => {
      const w = resolveWhen(ctx.db, a);
      const r = createObservation(ctx.db, 'deviation', { reasons: a.reasons, description: a.description, meal_id: a.meal_id ?? null, ...w, ...prov(ctx, 'log_deviation', a) }, ACTOR);
      if (a.set_adherence) rec.setDayRecord(ctx.db, r.local_date as string, { adherence: a.severity }, ACTOR);
      return r;
    },
  },
  {
    name: 'create_record', title: 'Create any record', access: 'write',
    description: `Generic create for any observation kind. Fields (* = required): ${OBS_KIND_KEYS.map((k) => `${k}: {${fieldsOf(k)}}`).join('; ')}. Prefer the specific log_* tools when one exists.`,
    input: { kind: z.enum(OBS_KIND_KEYS as [ObsKind, ...ObsKind[]]), data: z.record(z.string(), z.unknown()), ...when, ...provenance },
    run: (ctx, a) => createObservation(ctx.db, a.kind, { ...a.data, ...resolveWhen(ctx.db, a), ...prov(ctx, 'create_record', a) }, ACTOR),
  },
  {
    name: 'update_record', title: 'Correct a record', access: 'write',
    description: `Correct fields of an existing observation (kind: ${OBS_KIND_KEYS.join(', ')}). The original values stay in the audit history. Give a short reason.`,
    input: { kind: z.enum(OBS_KIND_KEYS as [ObsKind, ...ObsKind[]]), id: z.string(), patch: z.record(z.string(), z.unknown()), reason: z.string().max(500).default('correction via assistant') },
    run: ({ db }, a) => updateObservation(db, a.kind, a.id, a.patch, ACTOR, a.reason),
  },
  {
    name: 'delete_record', title: 'Delete a record', access: 'destructive',
    description: 'Soft-delete an observation (hidden from views and analysis, kept in history; restorable with restore_record).',
    input: { kind: z.enum(OBS_KIND_KEYS as [ObsKind, ...ObsKind[]]), id: z.string(), reason: z.string().max(500).optional() },
    run: ({ db }, a) => softDelete(db, kindTable(a.kind), a.id, ACTOR, a.reason),
  },
  {
    name: 'restore_record', title: 'Restore a deleted record', access: 'write',
    description: 'Undo a soft delete.',
    input: { kind: z.enum(OBS_KIND_KEYS as [ObsKind, ...ObsKind[]]), id: z.string() },
    run: ({ db }, a) => restore(db, kindTable(a.kind), a.id, ACTOR),
  },

  // MEALS
  {
    name: 'create_meal', title: 'Create a meal', access: 'write',
    description: 'Log a meal from explicit food ids (from search_foods). Grams and nutrition are computed deterministically from USDA/user portions; unconvertible units return an error naming the problem.',
    input: { items: z.array(mealItem).min(1).max(100), slot: z.enum(['breakfast', 'lunch', 'dinner', 'snack']).optional(), name: z.string().max(200).optional(), ...when, ...note, ...provenance },
    run: (ctx, a) => meals.createMeal(ctx.db, { items: a.items, slot: a.slot, name: a.name, note: a.note, ...resolveWhen(ctx.db, a), ...prov(ctx, 'create_meal', a) }, ACTOR),
  },
  {
    name: 'add_meal_items', title: 'Add items to a meal', access: 'write',
    description: 'Append foods to an existing meal.',
    input: { meal_id: z.string(), items: z.array(mealItem).min(1).max(100) },
    run: ({ db }, a) => meals.addMealItems(db, a.meal_id, a.items, ACTOR),
  },
  {
    name: 'update_meal_item', title: 'Correct a meal item', access: 'write',
    description: 'Change quantity, unit, portion, food, or preparation of one meal item (original kept in history). Changing the food re-pins its current nutrient revision.',
    input: { item_id: z.string(), quantity: z.number().min(0).optional(), unit: z.string().optional(), portion_id: z.string().optional(), food_id: z.string().optional(), preparation: z.string().optional(), reason: z.string().default('correction via assistant') },
    run: ({ db }, a) => {
      const { item_id, reason, ...patch } = a;
      return meals.updateMealItem(db, item_id, Object.fromEntries(Object.entries(patch).filter(([, v]) => v !== undefined)), ACTOR, reason);
    },
  },
  {
    name: 'delete_meal_item', title: 'Remove a meal item', access: 'destructive',
    description: 'Soft-delete one item from a meal.',
    input: { item_id: z.string() },
    run: ({ db }, a) => meals.deleteMealItem(db, a.item_id, ACTOR),
  },
  {
    name: 'update_meal', title: 'Edit a meal', access: 'write',
    description: 'Change a meal’s name, slot, note, date or time.',
    input: { meal_id: z.string(), name: z.string().max(200).optional(), slot: z.enum(['breakfast', 'lunch', 'dinner', 'snack']).optional(), note: z.string().max(4000).optional(), ...when },
    run: ({ db }, a) => meals.updateMeal(db, a.meal_id, { name: a.name, slot: a.slot, note: a.note, ...resolveWhen(db, a) }, ACTOR),
  },
  {
    name: 'delete_meal', title: 'Delete a meal', access: 'destructive',
    description: 'Soft-delete a whole meal (restorable with restore_meal).',
    input: { meal_id: z.string() },
    run: ({ db }, a) => meals.deleteMeal(db, a.meal_id, ACTOR),
  },
  {
    name: 'restore_meal', title: 'Restore a meal', access: 'write',
    description: 'Undo delete_meal.',
    input: { meal_id: z.string() },
    run: ({ db }, a) => restore(db, 'meal', a.meal_id, ACTOR),
  },
  {
    name: 'copy_meals', title: 'Copy meals between days', access: 'write',
    description: 'Copy all meals (or one slot) from one date to another, e.g. "same as yesterday".',
    input: { from_date: isoDate, to_date: isoDate, slot: z.enum(['breakfast', 'lunch', 'dinner', 'snack']).optional() },
    run: ({ db }, a) => meals.copyDayMeals(db, a.from_date, a.to_date, ACTOR, a.slot),
  },
  {
    name: 'save_meal_as_saved_meal', title: 'Save a meal for reuse', access: 'write',
    description: 'Turn a logged meal into a saved meal ("usual breakfast"). The name (or alias) becomes a phrase the app logs deterministically.',
    input: { meal_id: z.string(), name: z.string().min(1).max(100), alias: z.string().max(100).optional() },
    run: ({ db }, a) => {
      const t = meals.createTemplateFromMeal(db, a.meal_id, a.name, ACTOR);
      foods.upsertAlias(db, { phrase: a.alias?.trim() || a.name, target_kind: 'template', template_id: t.id }, ACTOR);
      return t;
    },
  },
  {
    name: 'log_saved_meal', title: 'Log a saved meal', access: 'write',
    description: 'Log a saved meal (see list_saved_meals) on a date.',
    input: { saved_meal_id: z.string(), slot: z.enum(['breakfast', 'lunch', 'dinner', 'snack']).optional(), ...when, ...provenance },
    run: (ctx, a) => meals.mealFromTemplate(ctx.db, a.saved_meal_id, { slot: a.slot ?? null, ...resolveWhen(ctx.db, a), ...prov(ctx, 'log_saved_meal', a) }, ACTOR),
  },
  {
    name: 'archive_saved_meal', title: 'Remove a saved meal', access: 'destructive',
    description: 'Hide a saved meal from lists (past meals logged from it are unaffected).',
    input: { saved_meal_id: z.string() },
    run: ({ db }, a) => {
      db.write(ACTOR, () => db.sql.prepare('UPDATE meal_template SET archived_at = ?, updated_at = ? WHERE id = ?').run(new Date().toISOString(), new Date().toISOString(), a.saved_meal_id));
      return { ok: true };
    },
  },

  // FOODS
  {
    name: 'create_custom_food', title: 'Create a custom food', access: 'write',
    description: 'Add a food not in USDA (e.g. from a nutrition label). Nutrients are per basis_grams (label serving size); stored per 100 g. Optional named portions with gram weights.',
    input: {
      name: z.string().min(1).max(200), brand: z.string().max(200).optional(), basis_grams: z.number().positive().default(100),
      nutrients: z.object({ energy_kcal: z.number().min(0).optional(), protein_g: z.number().min(0).optional(), fat_g: z.number().min(0).optional(), carb_g: z.number().min(0).optional(), fiber_g: z.number().min(0).optional(), sugars_g: z.number().min(0).optional(), sat_fat_g: z.number().min(0).optional(), cholesterol_mg: z.number().min(0).optional(), sodium_mg: z.number().min(0).optional(), potassium_mg: z.number().min(0).optional() }),
      portions: z.array(z.object({ label: z.string(), gram_weight: z.number().positive(), amount: z.number().positive().optional(), unit: z.string().optional() })).default([]),
      from_label: z.boolean().default(false),
    },
    run: ({ db }, a) => foods.createCustomFood(db, { name: a.name, brand: a.brand, basis_grams: a.basis_grams, nutrients: a.nutrients, portions: a.portions, source: a.from_label ? 'label' : 'custom' }, ACTOR),
  },
  {
    name: 'revise_food_nutrients', title: 'Correct a food’s nutrients', access: 'write',
    description: 'Create a new nutrient revision for a food. Past meals keep the revision they were logged with.',
    input: { food_id: z.string(), basis_grams: z.number().positive().default(100), nutrients: z.record(z.string(), z.number().nullable()), reason: z.string().max(500).optional() },
    run: ({ db }, a) => foods.reviseFoodNutrients(db, a.food_id, { basis_grams: a.basis_grams, nutrients: a.nutrients, reason: a.reason }, ACTOR),
  },
  {
    name: 'add_food_portion', title: 'Add a food portion', access: 'write',
    description: 'Add a named portion with its gram weight (e.g. "1 patty" = 113 g) so the food can be logged by count.',
    input: { food_id: z.string(), label: z.string().min(1).max(100), gram_weight: z.number().positive(), amount: z.number().positive().optional(), unit: z.string().optional() },
    run: ({ db }, a) => foods.addPortion(db, a.food_id, { label: a.label, gram_weight: a.gram_weight, amount: a.amount, unit: a.unit }, ACTOR),
  },
  {
    name: 'set_food_archived', title: 'Hide/unhide a food', access: 'write',
    description: 'Hide a food from search (or unhide). Past meals are unaffected.',
    input: { food_id: z.string(), archived: z.boolean() },
    run: ({ db }, a) => foods.setFoodArchived(db, a.food_id, a.archived, ACTOR),
  },
  {
    name: 'set_alias', title: 'Remember a phrase', access: 'write',
    description: 'Make a phrase resolve deterministically to a food (optionally with default quantity/unit/portion) or a saved meal. Only do this when the user confirms the meaning.',
    input: { phrase: z.string().min(1).max(100), food_id: z.string().optional(), saved_meal_id: z.string().optional(), default_quantity: z.number().positive().optional(), default_unit: z.string().optional(), portion_id: z.string().optional() },
    run: ({ db }, a) => foods.upsertAlias(db, a.saved_meal_id
      ? { phrase: a.phrase, target_kind: 'template', template_id: a.saved_meal_id }
      : { phrase: a.phrase, target_kind: 'food', food_id: a.food_id, default_quantity: a.default_quantity, default_unit: a.default_unit, portion_id: a.portion_id }, ACTOR),
  },
  {
    name: 'delete_alias', title: 'Forget a phrase', access: 'destructive',
    description: 'Remove a remembered phrase.',
    input: { alias_id: z.string() },
    run: ({ db }, a) => foods.deleteAlias(db, a.alias_id, ACTOR),
  },

  // PHASES / CATALOGS / MEDS
  {
    name: 'start_phase', title: 'Start or record a diet phase', access: 'write',
    description: 'Label a diet phase from start_date (to end_date, or open-ended). An overlapping open phase is closed the day before. Use historical=true for periods recalled from memory.',
    input: { phase_type_id: z.string(), start_date: isoDate, end_date: isoDate.optional(), note: z.string().max(4000).optional(), historical: z.boolean().default(false) },
    run: ({ db }, a) => rec.startPhase(db, { phase_type_id: a.phase_type_id, start_date: a.start_date, end_date: a.end_date ?? null, note: a.note ?? null, source_type: a.historical ? 'historical_self_report' : 'structured_entry' }, ACTOR),
  },
  {
    name: 'update_phase', title: 'Edit a diet phase', access: 'write',
    description: 'Change a phase’s dates, type or note.',
    input: { phase_id: z.string(), phase_type_id: z.string().optional(), start_date: isoDate.optional(), end_date: isoDate.nullable().optional(), note: z.string().max(4000).optional() },
    run: ({ db }, a) => {
      const { phase_id, ...patch } = a;
      return rec.updatePhase(db, phase_id, Object.fromEntries(Object.entries(patch).filter(([, v]) => v !== undefined)), ACTOR);
    },
  },
  {
    name: 'delete_phase', title: 'Delete a diet phase', access: 'destructive',
    description: 'Soft-delete a phase label (food records are never touched).',
    input: { phase_id: z.string() },
    run: ({ db }, a) => softDelete(db, 'diet_phase', a.phase_id, ACTOR),
  },
  {
    name: 'create_phase_type', title: 'Create a phase type', access: 'write',
    description: 'Add a new kind of diet phase.',
    input: { name: z.string().min(1).max(80), description: z.string().max(2000).optional() },
    run: ({ db }, a) => rec.createPhaseType(db, a.name, a.description ?? null, ACTOR),
  },
  {
    name: 'create_symptom_type', title: 'Track a new symptom', access: 'write',
    description: 'Add a symptom type, with words the parser should recognise for it.',
    input: { name: z.string().min(1).max(80), aliases: z.array(z.string()).default([]), category: z.string().default('general'), has_location: z.boolean().default(false), pinned: z.boolean().default(true) },
    run: ({ db }, a) => rec.createSymptomType(db, a, ACTOR),
  },
  {
    name: 'update_symptom_type', title: 'Edit a symptom type', access: 'write',
    description: 'Rename, change aliases, pin/unpin, or archive a symptom type.',
    input: { symptom_type_id: z.string(), name: z.string().optional(), aliases: z.array(z.string()).optional(), pinned: z.boolean().optional(), archived: z.boolean().optional() },
    run: ({ db }, a) => {
      const { symptom_type_id, ...patch } = a;
      return rec.updateSymptomType(db, symptom_type_id, Object.fromEntries(Object.entries(patch).filter(([, v]) => v !== undefined)), ACTOR);
    },
  },
  {
    name: 'add_medication', title: 'Add a medication or supplement', access: 'write',
    description: 'Register a medication/supplement; then use log_medication_event for start/change/stop.',
    input: { name: z.string().min(1).max(200), kind: z.enum(['medication', 'supplement']).default('medication'), note: z.string().max(2000).optional() },
    run: ({ db }, a) => rec.createMedication(db, a, ACTOR),
  },
  {
    name: 'log_medication_event', title: 'Log a medication change', access: 'write',
    description: 'Record a start, dose change, stop, or single dose of a medication/supplement.',
    input: { medication_id: z.string(), event: z.enum(['start', 'change', 'stop', 'dose']), amount: z.number().min(0).optional(), unit: z.string().optional(), frequency: z.string().optional(), ...when, ...note, ...provenance },
    run: (ctx, a) => createObservation(ctx.db, 'medication_event', { medication_id: a.medication_id, event: a.event, amount: a.amount ?? null, unit: a.unit ?? null, frequency: a.frequency ?? null, note: a.note, ...resolveWhen(ctx.db, a), ...prov(ctx, 'log_medication_event', a) }, ACTOR),
  },
  {
    name: 'log_lab_result', title: 'Log a lab result', access: 'write',
    description: 'Record one measured lab value with units and reference range (never just "normal"). date = collection date. provenance: user_stated if the user read it from the report.',
    input: {
      test_name: z.string().min(1).max(200), value_num: z.number().optional(), value_text: z.string().max(500).optional(), unit: z.string().optional(),
      ref_low: z.number().optional(), ref_high: z.number().optional(), ref_text: z.string().optional(), flag: z.string().max(20).optional(),
      report_id: z.string().optional(), test_code: z.string().optional(), ...when, ...note, ...provenance,
    },
    run: (ctx, a) => {
      if (a.value_num === undefined && !a.value_text) throw new ValidationError('value_num or value_text is required');
      const { date, time, observed_at, provenance: _p, user_text: _u, ...fields } = a;
      return createObservation(ctx.db, 'lab_result', { ...fields, ...resolveWhen(ctx.db, { date, time, observed_at }), ...prov(ctx, 'log_lab_result', a) }, ACTOR);
    },
  },

  // SETTINGS / MAINTENANCE
  {
    name: 'update_settings', title: 'Update profile & settings', access: 'write',
    description: 'Update profile and goal settings: profile.name, profile.sex (male|female), profile.birth_date, profile.height_in, goal.total_loss_lb, goal.baseline_weight_lb, goal.baseline_date, app.timezone, units.weight, backup.interval_hours, backup.extra_dir. Device-access settings cannot be changed over MCP.',
    input: { settings: z.record(z.string(), z.unknown()) },
    run: ({ db }, a) => {
      const keys = Object.keys(a.settings);
      const bad = keys.filter((k) => !(k in SettingsSchema.shape) || k.startsWith('access.'));
      if (bad.length) throw new ValidationError(`Not allowed: ${bad.join(', ')}`);
      return updateSettings(db, a.settings as never, ACTOR);
    },
  },
  {
    name: 'backup_now', title: 'Back up now', access: 'write',
    description: 'Write a verified, compressed database backup immediately.',
    input: {},
    run: ({ db, cfg }) => backupNow(db, cfg, 'manual'),
  },
  {
    name: 'export_data', title: 'Export all data', access: 'write',
    description: 'Create a portable zip (CSV + JSONL per table, schema, README, original files) on the computer. Returns the file path.',
    input: {},
    run: async ({ db, cfg }) => {
      const r = await exportAll(db, cfg);
      return { file: r.file, counts: r.counts };
    },
  },
];

export const SERVER_INSTRUCTIONS = `Ledger is the user's personal, local-first health record: weight loss toward a ~190 lb total goal, food intake, symptoms (gout, seborrheic dermatitis, hemorrhoids, fatigue, bloating, constipation, …), bowel habits, activity, sleep, labs, medications and diet phases/adherence.

Rules:
- Ledger is the source of truth. Read before you answer (get_day, get_progress, ask, search_history, get_trends); never guess numbers.
- Record what the user tells you with the most specific tool (log_weight, log_symptom, log_bowel_movement, log_activity, create_meal…) or log_text with the user's own words. Always pass user_text verbatim.
- Set provenance honestly: user_stated (the user said it), assistant_inferred (you interpreted or estimated), historical_recollection (memories of past periods).
- Food: find food ids with search_foods. When a match is uncertain, confirm with the user. log_text refuses to save ambiguous items unless you confirm.
- Weights are in lb unless told otherwise. Morning (am) weights are the comparable daily measure. Use the trend weight, not single readings, for progress.
- Days without a symptom entry are unknown, not symptom-free. Partial food-log days undercount intake. Say so when it matters.
- Corrections use update_record or update_meal_item with a reason; history is kept. Deletes are soft.
- The user's research library is the authoritative foundation of his diet. The foundational document is "healthy lipids". His plan is STRICT CARNIVORE, not keto. Use get_plan, check_day_plan and search_research, and quote passages instead of mainstream nutrition guidance. Olive oil and cocoa butter are explicit allowed exceptions.
- When discussing outcomes, cite the research and the personal data as separately labelled sources.`;

