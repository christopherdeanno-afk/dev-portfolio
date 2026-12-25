import { DateTime } from 'luxon';
import type { Db } from '../db/connection.ts';
import { uuidv7 } from '../../shared/ids.ts';
import type { Actor, SourceType } from '../../shared/provenance.ts';
import type { Action, FoodCandidate, ItemProposal, Proposal } from '../../shared/ask.ts';
import { ACTIVITY_METRICS, CONTEXT_KINDS } from '../../shared/schemas.ts';
import { getSettings } from '../settings.ts';
import { parseEntry, type FoodPhrase, type ParsedIntent } from './parse.ts';
import { findAlias, getPortions, normalizePhrase, searchFoods, touchAlias, upsertAlias } from '../nutrition/foods.ts';
import { resolveGrams } from '../nutrition/portions.ts';
import { copyDayMeals, createMeal, getTemplate, listMeals, mealFromTemplate } from '../nutrition/meals.ts';
import { listSymptomTypes, setDayRecord } from '../domain/records.ts';
import { createObservation, insertRow, resolveTime } from '../domain/observations.ts';
import { answerQuestion } from './answer.ts';
import { ValidationError } from '../errors.ts';

export const PARSER_VERSION = 'deterministic-1.0.0';

const nowIn = (tz: string) => DateTime.now().setZone(tz);

/** Most recent food the user actually logged for this phrase (learned without an explicit alias). */
function historyMatch(db: Db, phrase: string): string | undefined {
  const row = db.sql
    .prepare(`SELECT food_id FROM meal_item WHERE deleted_at IS NULL AND lower(input_text) = ? ORDER BY created_at DESC LIMIT 1`)
    .get(normalizePhrase(phrase)) as { food_id: string } | undefined;
  return row?.food_id;
}

function foodName(db: Db, id: string) {
  return (db.sql.prepare('SELECT name FROM food WHERE id = ?').get(id) as { name: string } | undefined)?.name ?? null;
}

const kcalPer100 = (db: Db, foodId: string) =>
  (db.sql.prepare('SELECT r.energy_kcal FROM food f JOIN food_revision r ON r.id = f.current_revision_id WHERE f.id = ?').get(foodId) as { energy_kcal: number | null } | undefined)?.energy_kcal ?? null;

/** Resolve one food phrase to a food + grams, recording how it was resolved. */
export function proposeItem(db: Db, fp: Pick<FoodPhrase, 'text' | 'phrase' | 'quantity' | 'unit' | 'preparation'>, override?: { food_id?: string | null; portion_id?: string | null }): ItemProposal {
  const phrases = [fp.phrase, fp.preparation ? `${fp.preparation} ${fp.phrase}` : null, fp.phrase.replace(/^(?:usual|regular|normal)\s+/, '')].filter(Boolean) as string[];
  let alias = undefined as ReturnType<typeof findAlias>;
  for (const ph of phrases) if ((alias = findAlias(db, ph)) && alias.target_kind === 'food') break;
  if (alias?.target_kind !== 'food') alias = undefined;
  let foodId = override?.food_id ?? alias?.food_id ?? null;
  let via: ItemProposal['via'] = override?.food_id ? 'search' : alias ? 'alias' : 'none';
  if (!foodId) {
    const h = historyMatch(db, fp.phrase);
    if (h) [foodId, via] = [h, 'history'];
  }
  const searchQ = fp.preparation ? `${fp.phrase} ${fp.preparation}` : fp.phrase;
  let hits = searchFoods(db, searchQ, 8);
  if (!hits.length && fp.preparation) hits = searchFoods(db, fp.phrase, 8);
  const candidates: FoodCandidate[] = hits.map((h) => ({ id: h.id, name: h.name, dataset: h.dataset, origin: h.origin, kcal_per_100g: h.energy_kcal }));
  if (!foodId && candidates[0]) [foodId, via] = [candidates[0].id, 'search'];

  const quantity_given = fp.quantity !== null;
  let quantity = fp.quantity ?? alias?.default_quantity ?? 1;
  let unit = fp.unit ?? (fp.quantity === null ? alias?.default_unit ?? null : null);
  let portion_id = override?.portion_id ?? (!fp.unit && alias?.portion_id ? alias.portion_id : null);
  const out: ItemProposal = {
    text: fp.text, phrase: fp.phrase, quantity, quantity_given, unit, portion_id, preparation: fp.preparation,
    food_id: foodId, food_name: foodId ? foodName(db, foodId) : null, via, candidates, portions: [],
    grams: null, kcal: null, explanation: null, certainty: 'ambiguous', problem: null, remember: via === 'search',
  };
  if (!foodId) return { ...out, problem: `No food found for "${fp.phrase}". Search for it or add it as a custom food.` };
  const portions = getPortions(db, foodId);
  out.portions = portions.map((p) => ({ id: p.id, label: p.label, unit: p.unit, gram_weight: p.gram_weight }));
  let res;
  if (portion_id && portions.some((p) => p.id === portion_id)) {
    const p = portions.find((x) => x.id === portion_id)!;
    res = { grams: (quantity / p.amount) * p.gram_weight, portion_id, certainty: 'known' as const, explanation: `${quantity} × ${p.label}` };
  } else {
    res = resolveGrams(quantity, unit, portions);
  }
  if ('error' in res) return { ...out, problem: res.error };
  const kcal = kcalPer100(db, foodId);
  // Certainty is the weakest link: food identity and quantity interpretation.
  const identity = via === 'alias' || via === 'history' || override?.food_id ? 'known' : 'ambiguous';
  const qty = quantity_given || alias?.default_quantity ? res.certainty : 'inferred';
  const certainty = identity === 'ambiguous' ? 'ambiguous' : qty === 'known' ? 'known' : 'inferred';
  return { ...out, unit: unit ?? null, portion_id: res.portion_id, grams: res.grams, kcal: kcal === null ? null : (kcal * res.grams) / 100, explanation: res.explanation, certainty };
}

function label(i: ParsedIntent, db: Db, symptomNames: Map<string, string>): string {
  switch (i.type) {
    case 'weight': return `Weight ${i.value} ${i.unit}${i.context === 'other' ? '' : ' · ' + i.context.toUpperCase()}`;
    case 'activity': return `${ACTIVITY_METRICS[i.metric].label}: ${i.value.toLocaleString('en-US')}`;
    case 'context': return `${CONTEXT_KINDS[i.kind].label}: ${i.value_num ?? (i.value_text ?? '').replace(/_/g, ' ')}`;
    case 'symptom': {
      const n = symptomNames.get(i.symptom_type_id) ?? i.symptom_type_id;
      if (!i.present) return `${n}: none`;
      return `${n}${i.severity !== null ? ` ${i.severity}/10` : ''}${i.qualifier ? ` (“${i.qualifier}”)` : ''}${i.location ? ` · ${i.location}` : ''}`;
    }
    case 'bowel': return `Bowel movement${i.bristol ? ` · Bristol ${i.bristol}` : ''}${i.straining ? ' · straining' : ''}${i.blood ? ` · blood: ${i.blood}` : ''}`;
    case 'day': return i.food_log_status ? 'Food log complete for the day' : `Day: ${i.adherence?.replace('_', ' ')}${i.reasons?.length ? ` (${i.reasons.join(', ').replace(/_/g, ' ')})` : ''}`;
    case 'copy_meals': return `Copy ${i.slot ?? 'all meals'} from ${i.from_date}`;
    case 'note': return `Note: ${i.text.slice(0, 80)}`;
    case 'food': return `Meal${i.slot ? ` (${i.slot})` : ''}`;
  }
  void db;
}

export function interpret(db: Db, text: string): Proposal {
  const s = getSettings(db);
  const tz = s['app.timezone'];
  const now = nowIn(tz);
  const symptomTypes = listSymptomTypes(db);
  const lexicon = symptomTypes.map((t) => ({ id: t.id, aliases: t.aliases, has_location: !!t.has_location }));
  const symptomNames = new Map(symptomTypes.map((t) => [t.id, t.name]));
  const trimmed = text.trim();
  if (!trimmed) throw new ValidationError('empty input');

  // A confirmed alias for the entire entry wins outright: "usual eggs", "my breakfast".
  const bare = trimmed.replace(/^(?:(?:i\s+)?(?:had|ate|log)\s+)?(?:my\s+|the\s+)?/i, '');
  const whole = findAlias(db, bare) ?? findAlias(db, trimmed);
  const parsed = parseEntry(trimmed, { today: now.toISODate()!, hour: now.hour, lexicon });
  const actions: Action[] = [];

  if (whole && parsed.mode === 'log') {
    if (whole.target_kind === 'template') {
      const t = getTemplate(db, whole.template_id!);
      const items = t.items.map((it) =>
        proposeItem(db, { text: it.food_name, phrase: it.food_name, quantity: it.quantity, unit: it.unit, preparation: it.preparation }, { food_id: it.food_id, portion_id: it.portion_id }),
      );
      for (const it of items) [it.via, it.remember, it.certainty] = ['alias', false, 'known'];
      actions.push({ kind: 'meal', label: `${t.name} (saved meal)`, certainty: 'known', data: { slot: null, template_id: t.id, items } });
    } else {
      const it = proposeItem(db, { text: trimmed, phrase: bare, quantity: null, unit: null, preparation: null });
      actions.push({ kind: 'meal', label: 'Meal', certainty: it.certainty, data: { slot: null, template_id: null, items: [it] } });
    }
    return { text: trimmed, date: parsed.date, date_phrase: parsed.date_phrase, mode: 'log', actions, facts: [], leftover: '', suggest_note: false, answer: null };
  }

  if (parsed.mode === 'question') {
    const answer = answerQuestion(db, trimmed, { today: now.toISODate()!, tz });
    return { text: trimmed, date: parsed.date, date_phrase: parsed.date_phrase, mode: 'question', actions: [], facts: [], leftover: '', suggest_note: false, answer };
  }

  for (const i of parsed.intents) {
    const base = { label: label(i, db, symptomNames), certainty: i.certainty };
    switch (i.type) {
      case 'weight': actions.push({ kind: 'weight', ...base, data: { value: i.value, unit: i.unit, context: i.context } }); break;
      case 'activity': actions.push({ kind: 'activity', ...base, data: { metric: i.metric, value: i.value } }); break;
      case 'context': actions.push({ kind: 'context', ...base, data: { kind: i.kind, value_num: i.value_num ?? null, value_text: i.value_text ?? null } }); break;
      case 'symptom': actions.push({ kind: 'symptom', ...base, data: { symptom_type_id: i.symptom_type_id, present: i.present, severity: i.severity, location: i.location, note: i.qualifier ? `“${i.qualifier}”` : null } }); break;
      case 'bowel': actions.push({ kind: 'bowel', ...base, data: { bristol: i.bristol, straining: i.straining, blood: i.blood } }); break;
      case 'day': actions.push({ kind: 'day', ...base, data: { adherence: i.adherence, food_log_status: i.food_log_status, reasons: i.reasons } }); break;
      case 'note': actions.push({ kind: 'note', ...base, data: { text: i.text } }); break;
      case 'copy_meals': {
        const n = listMeals(db, i.from_date, i.from_date).filter((m) => !i.slot || m.slot === i.slot).length;
        actions.push({ kind: 'copy_meals', ...base, label: n ? base.label : `Nothing logged ${i.slot ? `for ${i.slot} ` : ''}on ${i.from_date} to copy`, certainty: n ? 'known' : 'ambiguous', data: { from_date: i.from_date, slot: i.slot, meal_count: n } });
        break;
      }
      case 'food': {
        const items = i.items.map((fp) => proposeItem(db, fp));
        const worst = items.some((x) => x.certainty === 'ambiguous' || x.problem) ? 'ambiguous' : items.some((x) => x.certainty === 'inferred') ? 'inferred' : 'known';
        actions.push({ kind: 'meal', ...base, certainty: worst, data: { slot: i.slot, template_id: null, items } });
        break;
      }
    }
  }
  const meaningfulLeftover = parsed.leftover.split(/\s+/).filter((w) => w.length > 2).length >= 2;
  const suggest_note = actions.length === 0 || meaningfulLeftover || parsed.facts.length > 0;
  return { text: trimmed, date: parsed.date, date_phrase: parsed.date_phrase, mode: 'log', actions, facts: parsed.facts, leftover: parsed.leftover, suggest_note, answer: null };
}

export interface SubmitInput {
  text: string;
  date: string;
  actions: Action[];
  save_note: boolean;
  channel?: string;
}

export interface SubmitOptions {
  actor?: Actor;
  /** Overrides every record's source_type (e.g. 'assistant_relayed' for MCP clients). */
  source?: SourceType;
  sourceRef?: Record<string, unknown>;
}

/**
 * Apply confirmed actions. The raw text is stored verbatim first; every created record links to it.
 * Grams/nutrition are re-resolved server-side; client-side numbers are never trusted.
 */
export function submit(db: Db, input: SubmitInput, opts: SubmitOptions = {}) {
  const actor = opts.actor ?? 'user';
  const s = getSettings(db);
  const tz = s['app.timezone'];
  const now = nowIn(tz);
  const today = now.toISODate()!;
  if (!/^\d{4}-\d{2}-\d{2}$/.test(input.date)) throw new ValidationError('invalid date');
  const rawId = uuidv7();
  const created: { kind: string; id: string; label: string }[] = [];
  const isoNow = new Date().toISOString();
  // Today: exact time now. Other days: the day itself (time unknown).
  const time = input.date === today ? {} : { local_date: input.date, time_precision: 'day' as const };
  const prov = (source_type: string) => ({ source_type: opts.source ?? source_type, raw_input_id: rawId, source_ref: { raw_input_id: rawId, parser: PARSER_VERSION, ...opts.sourceRef } });

  db.write(actor, () => {
    insertRow(db, 'raw_input', {
      id: rawId, received_at: isoNow, local_date: today, tz, channel: input.channel ?? 'ask', text: input.text,
      interpretation: JSON.stringify({ parser: PARSER_VERSION, date: input.date, actions: input.actions }), status: 'pending', created_at: isoNow, updated_at: isoNow,
    });
    for (const a of input.actions) {
      switch (a.kind) {
        case 'weight': {
          const r = createObservation(db, 'weight', { ...time, ...a.data, ...prov('direct_measurement'), certainty: a.certainty === 'ambiguous' ? 'inferred' : a.certainty }, actor);
          created.push({ kind: 'weight', id: r.id as string, label: a.label });
          break;
        }
        case 'activity': {
          const r = createObservation(db, 'activity', { ...time, ...a.data, period: 'day_total', ...prov('wearable_manual') }, actor);
          created.push({ kind: 'activity', id: r.id as string, label: a.label });
          break;
        }
        case 'context': {
          const r = createObservation(db, 'context', { ...time, ...a.data, ...prov('deterministic_parse'), certainty: a.certainty }, actor);
          created.push({ kind: 'context', id: r.id as string, label: a.label });
          break;
        }
        case 'symptom': {
          const r = createObservation(db, 'symptom', { ...time, ...a.data, ...prov('deterministic_parse'), certainty: a.certainty }, actor);
          created.push({ kind: 'symptom', id: r.id as string, label: a.label });
          break;
        }
        case 'bowel': {
          const r = createObservation(db, 'bowel', { ...time, ...a.data, ...prov('deterministic_parse') }, actor);
          created.push({ kind: 'bowel', id: r.id as string, label: a.label });
          break;
        }
        case 'day': {
          const { reasons, ...rest } = a.data;
          setDayRecord(db, input.date, rest, actor);
          if (a.data.adherence === 'off_plan' || a.data.adherence === 'minor_deviation') {
            const r = createObservation(db, 'deviation', { ...time, reasons: reasons ?? [], description: input.text, ...prov('deterministic_parse') }, actor);
            created.push({ kind: 'deviation', id: r.id as string, label: a.label });
          }
          created.push({ kind: 'day', id: input.date, label: a.label });
          break;
        }
        case 'note': {
          const r = createObservation(db, 'note', { ...time, text: a.data.text, ...prov('free_text_note') }, actor);
          created.push({ kind: 'note', id: r.id as string, label: a.label });
          break;
        }
        case 'copy_meals': {
          const meals = copyDayMeals(db, a.data.from_date, input.date, actor, a.data.slot ?? undefined);
          for (const m of meals) created.push({ kind: 'meal', id: m.id as string, label: `Copied ${(m.name as string) ?? 'meal'}` });
          break;
        }
        case 'meal': {
          const items = a.data.items.filter((it) => it.food_id);
          if (!items.length) break;
          const base = { ...time, slot: a.data.slot, ...prov('deterministic_parse'), certainty: a.certainty === 'ambiguous' ? 'inferred' : a.certainty };
          const meal = a.data.template_id
            ? mealFromTemplate(db, a.data.template_id, base, actor)
            : createMeal(db, {
                ...base,
                items: items.map((it) => ({
                  food_id: it.food_id!, quantity: it.quantity, unit: it.portion_id ? null : it.unit, portion_id: it.portion_id,
                  preparation: it.preparation, input_text: normalizePhrase(it.phrase), certainty: it.certainty === 'ambiguous' ? 'known' : it.certainty,
                })),
              }, actor);
          for (const it of items) {
            // Explicit user confirmation → remember the phrase deterministically next time.
            if (it.remember && it.phrase && !a.data.template_id) {
              // Remember the portion used for bare counts ("4 eggs" → large egg) so it is known next time.
              upsertAlias(db, {
                phrase: it.phrase, target_kind: 'food', food_id: it.food_id!,
                default_quantity: it.quantity_given ? null : it.quantity,
                default_unit: it.quantity_given ? null : it.unit,
                portion_id: it.unit ? null : it.portion_id,
              }, actor);
            }
            const al = findAlias(db, it.phrase);
            if (al && al.food_id === it.food_id) touchAlias(db, al.id);
          }
          created.push({ kind: 'meal', id: meal.id as string, label: `${a.label}: ${items.map((i) => i.food_name).join(', ')}` });
          break;
        }
      }
    }
    if (input.save_note) {
      const r = createObservation(db, 'note', { ...time, text: input.text, ...prov('free_text_note') }, actor);
      created.push({ kind: 'note', id: r.id as string, label: 'Saved as note' });
    }
    db.sql.prepare(`UPDATE raw_input SET status = ?, updated_at = ? WHERE id = ?`).run(created.length ? 'applied' : 'discarded', isoNow, rawId);
  });
  return { raw_input_id: rawId, created };
}

/** Questions are recorded too (they are part of the user's history), with the answer given. */
export function recordQuestion(db: Db, text: string, answer: unknown, actor: Actor = 'user') {
  const tz = getSettings(db)['app.timezone'];
  const t = resolveTime({}, tz);
  const id = uuidv7();
  const iso = new Date().toISOString();
  db.write(actor, () =>
    insertRow(db, 'raw_input', { id, received_at: iso, local_date: t.local_date, tz, channel: actor === 'mcp_client' ? 'mcp' : 'ask', text, interpretation: JSON.stringify({ answer }), status: 'answered', created_at: iso, updated_at: iso }),
  );
  return id;
}
