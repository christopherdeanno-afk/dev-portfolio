import { DateTime } from 'luxon';
import { normalizeUnit } from '../../shared/units.ts';
import type { Certainty } from '../../shared/provenance.ts';
import type { ActivityMetric, ContextKind } from '../../shared/schemas.ts';
import { DEVIATION_REASONS } from '../../shared/schemas.ts';

/**
 * Deterministic (Level 0) interpretation of short free-text entries. Produces candidate intents
 * with explicit certainty; nothing is written until the caller applies (confirms) them.
 */

export interface SymptomLexiconEntry {
  id: string;
  aliases: string[];
  has_location: boolean;
}

export type ParsedIntent =
  | { type: 'weight'; value: number; unit: 'lb' | 'kg'; context: 'am' | 'pm' | 'other'; certainty: Certainty; span: string }
  | { type: 'activity'; metric: ActivityMetric; value: number; certainty: Certainty; span: string }
  | { type: 'context'; kind: ContextKind; value_num?: number; value_text?: string; certainty: Certainty; span: string }
  | { type: 'symptom'; symptom_type_id: string; present: boolean; severity: number | null; location: string | null; qualifier: string | null; certainty: Certainty; span: string }
  | { type: 'bowel'; bristol: number | null; straining: boolean | null; blood: 'trace' | 'visible' | null; certainty: Certainty; span: string }
  | { type: 'day'; adherence?: 'on_plan' | 'minor_deviation' | 'off_plan'; food_log_status?: 'complete'; reasons?: string[]; certainty: Certainty; span: string }
  | { type: 'copy_meals'; from_date: string; slot: Slot | null; certainty: Certainty; span: string }
  | { type: 'note'; text: string; certainty: Certainty; span: string }
  | { type: 'food'; slot: Slot | null; items: FoodPhrase[]; certainty: Certainty; span: string };

export type Slot = 'breakfast' | 'lunch' | 'dinner' | 'snack';

export interface FoodPhrase {
  text: string;
  quantity: number | null;
  unit: string | null;
  phrase: string;
  preparation: string | null;
}

export interface ParseResult {
  text: string;
  date: string;
  date_phrase: string | null;
  mode: 'log' | 'question';
  intents: ParsedIntent[];
  leftover: string;
  facts: string[];
}

const WORD_NUMBERS: Record<string, number> = {
  a: 1, an: 1, one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10,
  eleven: 11, twelve: 12, thirteen: 13, fourteen: 14, fifteen: 15, sixteen: 16, twenty: 20, half: 0.5,
  couple: 2, 'a couple': 2, 'a couple of': 2, dozen: 12, 'a dozen': 12, 'half a': 0.5, 'half a dozen': 6, quarter: 0.25,
};
const NUM_WORD_RE = Object.keys(WORD_NUMBERS).sort((a, b) => b.length - a.length).map((w) => w.replace(/ /g, '\\s+')).join('|');

export const parseNumberToken = (s: string): number | undefined => {
  const t = s.trim().toLowerCase().replace(/\s+/g, ' ');
  if (t in WORD_NUMBERS) return WORD_NUMBERS[t];
  const frac = t.match(/^(\d+)\/(\d+)$/);
  if (frac) return Number(frac[1]) / Number(frac[2]);
  const n = Number(t.replace(/,/g, ''));
  return Number.isFinite(n) ? n : undefined;
};

const WEEKDAYS = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'];
const MONTHS = ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december'];

/** Find and remove a date phrase. Returns the resolved local date (defaults to today). */
export function extractDate(text: string, today: string): { date: string; phrase: string | null; rest: string } {
  const t = DateTime.fromISO(today);
  const tries: [RegExp, (m: RegExpMatchArray) => DateTime | null][] = [
    [/\b(?:on\s+)?(\d{4})-(\d{2})-(\d{2})\b/, (m) => DateTime.fromObject({ year: +m[1]!, month: +m[2]!, day: +m[3]! })],
    [/\b(?:on\s+)?(\d{1,2})\/(\d{1,2})(?:\/(\d{2,4}))?\b(?!\s*(?:cup|tbsp|tsp|lb|oz))/, (m) => {
      const y = m[3] ? (m[3].length === 2 ? 2000 + +m[3] : +m[3]) : t.year;
      let d = DateTime.fromObject({ year: y, month: +m[1]!, day: +m[2]! });
      if (!m[3] && d > t) d = d.minus({ years: 1 });
      return d;
    }],
    [/\b(?:on\s+)?([a-z]{3,9})\.?\s+(\d{1,2})(?:st|nd|rd|th)?\b/i, (m) => {
      const word = m[1]!.toLowerCase();
      const month = MONTHS.findIndex((x) => x.startsWith(word)) + 1;
      if (month === 0) return null;
      let d = DateTime.fromObject({ year: t.year, month, day: +m[2]! });
      if (d > t) d = d.minus({ years: 1 });
      return d;
    }],
    [/\b(?:the\s+)?day\s+before\s+yesterday\b/i, () => t.minus({ days: 2 })],
    [/\byesterday(?:\s+(?:morning|evening|afternoon|night))?\b|\blast\s+night\b/i, () => t.minus({ days: 1 })],
    [/\b(\d+|two|three|four|five|six|seven)\s+days?\s+ago\b/i, (m) => t.minus({ days: parseNumberToken(m[1]!) ?? 0 })],
    [new RegExp(`\\b(?:on\\s+|last\\s+)?(${WEEKDAYS.join('|')})\\b`, 'i'), (m) => {
      const target = WEEKDAYS.indexOf(m[1]!.toLowerCase()) + 1;
      let diff = (t.weekday - target + 7) % 7;
      if (diff === 0) diff = 7;
      return t.minus({ days: diff });
    }],
    [/\b(?:today|tonight|this\s+(?:morning|afternoon|evening))\b/i, () => t],
  ];
  for (const [re, fn] of tries) {
    for (const m of text.matchAll(new RegExp(re.source, re.flags + 'g'))) {
      const d = fn(m);
      if (!d || !d.isValid) continue;
      // Keep time-of-day words in the text: they inform AM/PM for weights.
      const keep = /morning|evening|tonight|night/i.test(m[0]) ? m[0].replace(/^.*?(this\s+morning|morning|evening|tonight|night)/i, ' $1 ') : ' ';
      return { date: d.toISODate()!, phrase: m[0].trim(), rest: text.slice(0, m.index) + keep + text.slice(m.index! + m[0].length) };
    }
  }
  return { date: today, phrase: null, rest: text };
}

const QUESTION_START = /^(what|whats|what's|how|when|where|which|who|why|show|find|search|list|compare|did|do|does|was|were|is|am|are|have|has|tell|give|average|total|count)\b/i;

export function isQuestion(text: string) {
  const t = text.trim();
  if (/\?\s*$/.test(t)) return true;
  if (/^(have|has|did|do)\s+(i|you)\s+(had|eaten|eat|taken)\b/i.test(t)) return true;
  if (/^(i\s+)?(had|ate)\b/i.test(t)) return false;
  return QUESTION_START.test(t);
}

interface Ctx {
  rest: string;
  intents: ParsedIntent[];
  facts: string[];
}

/** Remove a matched span from the working text so later extractors don't reuse it. */
const consume = (ctx: Ctx, span: string) => {
  ctx.rest = ctx.rest.replace(span, ' ');
};

const ESCAPE = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

function extractWeight(ctx: Ctx, hour: number, wholeText: string) {
  const re = /\b(?:(?:i\s+)?(?:weigh(?:ed|t|s)?(?:\s+in)?|scale(?:\s+says)?|w)\s*(?:was|is|at|:)?\s*)?(\d{2,4}(?:\.\d{1,2})?)\s*(lbs?|pounds?|kgs?|kilos?)?\b(?:\s*(?:in\s+the\s+)?(am|pm|this\s+morning|morning|tonight|evening|night))?/i;
  const m = ctx.rest.match(re);
  if (!m) return;
  const value = Number(m[1]);
  const keyword = /weigh|scale|^\s*w\b/i.test(m[0]);
  const unit = m[2] ? (/k/i.test(m[2]) ? 'kg' : 'lb') : null;
  const tod = m[3]?.toLowerCase() ?? null;
  const onlyNumber = /^\s*\d{2,4}(\.\d{1,2})?\s*$/.test(wholeText);
  const todAnywhere = /^\s*(?:this\s+)?(?:morning|evening|tonight|night)\s*$/i.test(ctx.rest.replace(m[0], ' '));
  const plausible = unit === 'kg' ? value >= 30 && value <= 700 : value >= 70 && value <= 1000;
  // A bare number counts as a weight only with a keyword, a unit, AM/PM, or when it is the entire entry.
  if (!plausible || !(keyword || unit || tod || onlyNumber || todAnywhere)) return;
  // Guard: "4832 steps", "200 g of steak", "300 calories".
  const after = ctx.rest.slice((m.index ?? 0) + m[0].length).trim();
  if (!unit && /^(steps?|kcal|cal|calories|g|grams?|oz|min|minutes|mg)\b/i.test(after)) return;
  let context: 'am' | 'pm' | 'other' = 'other';
  let certainty: Certainty = 'known';
  if (tod) context = /am|morning/.test(tod) ? 'am' : 'pm';
  else if (/morning/i.test(ctx.rest)) context = 'am';
  else if (/evening|tonight|night/i.test(ctx.rest)) context = 'pm';
  else {
    context = hour < 11 ? 'am' : hour >= 17 ? 'pm' : 'other';
    certainty = 'inferred';
  }
  ctx.intents.push({ type: 'weight', value, unit: unit ?? 'lb', context, certainty, span: m[0].trim() });
  consume(ctx, m[0]);
  ctx.rest = ctx.rest.replace(/\b(this\s+morning|morning|tonight|evening)\b/i, ' ');
}

function extractActivity(ctx: Ctx) {
  const patterns: [RegExp, ActivityMetric, number][] = [
    [/\b(\d[\d,]*)\s*steps?\b/i, 'steps', 1],
    [/\bsteps?\s*(?:today|was|were|:|=)?\s*(\d[\d,]*)\b/i, 'steps', 1],
    [/\b(\d+)\s*(?:active\s+)?(?:kcal|cal(?:ories)?)\s+(?:active|burned|burnt|move)\b|\bactive\s+(?:kcal|cal(?:ories)?)\s*(?::|=)?\s*(\d+)\b|\bmove\s+(?:ring\s+)?(\d+)\b/i, 'active_kcal', 1],
    [/\b(\d+)\s*(?:min(?:ute)?s?)\s+(?:of\s+)?(?:exercise|workout|working\s+out|training|lifting|gym)\b|\bexercise\s*(?:min(?:ute)?s?)?\s*(?::|=)?\s*(\d+)\b/i, 'exercise_minutes', 1],
    [/\b(?:walked|walking|walk(?:ed)?\s+for)\s+(\d+)\s*(?:min(?:ute)?s?)\b|\b(\d+)\s*(?:min(?:ute)?s?)\s+(?:of\s+)?walk(?:ing)?\b/i, 'walking_minutes', 1],
    [/\b(?:walked|walking)\s+(\d+(?:\.\d+)?)\s*(?:hours?|hrs?)\b/i, 'walking_minutes', 60],
    [/\b(\d+(?:\.\d+)?)\s*(?:mi|miles?)\b/i, 'distance_mi', 1],
  ];
  for (const [re, metric, mult] of patterns) {
    const m = ctx.rest.match(re);
    if (!m) continue;
    const raw = m.slice(1).find((g) => g !== undefined);
    const v = raw === undefined ? undefined : parseNumberToken(raw);
    if (v === undefined) continue;
    if (ctx.intents.some((i) => i.type === 'activity' && i.metric === metric)) continue;
    ctx.intents.push({ type: 'activity', metric, value: v * mult, certainty: 'known', span: m[0].trim() });
    consume(ctx, m[0]);
  }
}

function extractSleepAndContext(ctx: Ctx) {
  const sleep = ctx.rest.match(/\bslept\s+(?:for\s+)?(?:about\s+|like\s+|maybe\s+)?(\d+(?:\.\d+)?|\w+)\s*(?:h|hrs?|hours?)?\b|\b(\d+(?:\.\d+)?)\s*(?:h|hrs?|hours?)\s+(?:of\s+)?sleep\b/i);
  if (sleep) {
    const v = parseNumberToken(sleep[1] ?? sleep[2] ?? '');
    if (v !== undefined && v > 0 && v <= 24) {
      const approx = /about|like|maybe/i.test(sleep[0]);
      ctx.intents.push({ type: 'context', kind: 'sleep_hours', value_num: v, certainty: approx ? 'inferred' : 'known', span: sleep[0].trim() });
      consume(ctx, sleep[0]);
    }
  }
  const bad = ctx.rest.match(/\b(?:slept|sleep)\s+(?:like\s+(?:shit|crap|garbage)|badly|bad|poorly|terribl[ey]|awful(?:ly)?|horribl[ey])\b|\b(?:bad|terrible|awful|rough|poor)\s+(?:night|sleep)\b|\b(?:woke\s+up|kept\s+waking)\s+(?:a\s+lot|constantly|all\s+night|several\s+times)\b/i);
  if (bad) {
    ctx.intents.push({ type: 'context', kind: 'sleep_disrupted', value_text: bad[0].trim(), certainty: 'known', span: bad[0].trim() });
    consume(ctx, bad[0]);
  }
  const shift = ctx.rest.match(/\b(\d+(?:\.\d+)?)\s*(?:h|hr|hour)s?\s+(?:shift|work\s*day|of\s+work)\b|\bworked\s+(\d+(?:\.\d+)?)\s*(?:h|hrs?|hours?)\b/i);
  if (shift) {
    ctx.intents.push({ type: 'context', kind: 'shift_hours', value_num: Number(shift[1] ?? shift[2]), certainty: 'known', span: shift[0].trim() });
    consume(ctx, shift[0]);
  }
  const work: [RegExp, string][] = [
    [/\b(?:mostly\s+)?(?:driving|drove)\s+(?:all\s+day|most\s+of\s+the\s+day)|\bmostly\s+driving\b/i, 'mostly_driving'],
    [/\bday\s+off\b|\bno\s+work\b/i, 'day_off'],
    [/\b(?:physically\s+demanding|hard\s+physical\s+work|heavy\s+lifting\s+at\s+work|manual\s+labou?r)\b/i, 'physically_demanding'],
    [/\bon\s+my\s+feet\s+all\s+day\b/i, 'on_feet'],
    [/\bat\s+(?:a|my)\s+desk\s+all\s+day\b/i, 'desk'],
  ];
  for (const [re, v] of work) {
    const m = ctx.rest.match(re);
    if (m) {
      ctx.intents.push({ type: 'context', kind: 'work_day', value_text: v, certainty: 'known', span: m[0].trim() });
      consume(ctx, m[0]);
      break;
    }
  }
}

const NEGATED_BEFORE = /\b(?:no|not|never|haven'?t|havent|have\s+not|didn'?t|didnt|did\s+not|without|zero|isn'?t)\s+(?:\w+\s+)?$/i;

function extractBowel(ctx: Ctx) {
  const re = /\b(?:had\s+(?:a\s+)?(?:bm|bowel\s+movement|poop|shit|dump)|took\s+a\s+(?:shit|dump|poop)|pooped|shat|bowel\s+movement|bm|went\s+(?:number\s+two|#2)|(?:a\s+)?(?:poop|stool))\b/i;
  const m = ctx.rest.match(re);
  if (!m) return;
  const before = ctx.rest.slice(0, m.index);
  if (NEGATED_BEFORE.test(before)) return;
  const tail = ctx.rest.slice(m.index ?? 0);
  const bristol = tail.match(/\b(?:bristol|type)\s*(?:#|:)?\s*([1-7])\b/i);
  const straining = /\bstrain(?:ed|ing)?\b/i.test(tail) ? true : /\beasy\b/i.test(tail) ? false : null;
  const blood = /\b(?:lots?\s+of|bright\s+red|visible)\s+blood\b/i.test(tail) ? 'visible' : /\b(?:some|little|bit\s+of|trace(?:\s+of)?)?\s*blood\b/i.test(tail) && !/\bno\s+blood\b/i.test(tail) ? 'trace' : null;
  ctx.intents.push({ type: 'bowel', bristol: bristol ? Number(bristol[1]) : null, straining, blood, certainty: 'known', span: m[0].trim() });
  consume(ctx, m[0]);
  if (bristol) consume(ctx, bristol[0]);
  ctx.rest = ctx.rest.replace(/\bstrain(?:ed|ing)?\b|\b(?:no\s+)?blood\b/i, ' ');
}

function extractSymptoms(ctx: Ctx, lexicon: SymptomLexiconEntry[]) {
  const entries = lexicon.flatMap((s) => s.aliases.map((a) => ({ s, alias: a.toLowerCase() }))).sort((a, b) => b.alias.length - a.alias.length);
  for (const { s, alias } of entries) {
    if (ctx.intents.some((i) => i.type === 'symptom' && i.symptom_type_id === s.id)) continue;
    const aliasRe = ESCAPE(alias).replace(/'/g, "'?").replace(/\\ /g, '\\s+').replace(/ /g, '\\s+');
    const re = new RegExp(`\\b${aliasRe}\\b`, 'i');
    const m = ctx.rest.match(re);
    if (!m) continue;
    const idx = m.index ?? 0;
    const before = ctx.rest.slice(Math.max(0, idx - 30), idx);
    const after = ctx.rest.slice(idx + m[0].length, idx + m[0].length + 60);
    const aliasIsNegativeForm = /^(haven'?t|havent|cant|can'?t)/.test(alias);
    const negated = !aliasIsNegativeForm && (NEGATED_BEFORE.test(before) || /^\s*(?:is\s+|are\s+)?(?:gone|clear(?:ed)?(?:\s+up)?|resolved)\b/i.test(after));
    let severity: number | null = null;
    let span = m[0];
    const sevAfter = after.match(/^\s*(?:is\s+|at\s+|level\s+|:|=|-)?\s*(\d{1,2}(?:\.\d)?)(?:\s*\/\s*10|\s+out\s+of\s+10)?\b/i);
    const sevBefore = before.match(/\b(\d{1,2}(?:\.\d)?)\s*(?:\/\s*10|out\s+of\s+10)\s+$/i);
    if (sevAfter && Number(sevAfter[1]) <= 10) {
      severity = Number(sevAfter[1]);
      span += sevAfter[0];
    } else if (sevBefore && Number(sevBefore[1]) <= 10) {
      severity = Number(sevBefore[1]);
      span = sevBefore[0] + span;
    }
    // Intensity words only count when adjacent to this symptom ("really tired", "dermatitis is almost gone").
    let qualifier: string | null = null;
    const qb = before.match(/\b(really|very|super|extremely|so|incredibly|a\s+little|slightly|a\s+bit|kinda|mild(?:ly)?|bad(?:ly)?|terrible|severe(?:ly)?)\s+(?:(?:feeling|feel|am|i'?m|so)\s+)?$/i);
    const qa = after.match(/^\s*(?:is\s+|are\s+|has\s+been\s+|got\s+)?(almost\s+gone|better|worse|improving|flar(?:ing|ed)(?:\s+up)?|bad|terrible|severe|mild)\b/i);
    const q = qa ?? qb;
    if (q) qualifier = q[1]!.toLowerCase().replace(/\s+/g, ' ');
    let location: string | null = null;
    if (s.has_location) {
      const loc = after.match(/^\s*(?:\d+(?:\/10)?\s*)?(?:in|on)\s+(?:my\s+|the\s+)?((?:left|right)?\s*[a-z]+(?:\s+(?:big\s+)?(?:toe|foot|ankle|knee|scalp|face|eyebrows?|nose|ear|ears|chest|beard|hand|wrist|elbow))?)/i);
      if (loc) {
        location = loc[1]!.trim();
        span += loc[0];
      }
    }
    // Days-without phrase for constipation-type aliases: "haven't shit in two days".
    const daysWithout = aliasIsNegativeForm ? after.match(/^\s*(?:in|for)\s+(\w+)\s+days?\b/i) : null;
    if (daysWithout) {
      span += daysWithout[0];
      const n = parseNumberToken(daysWithout[1]!);
      if (n !== undefined) ctx.facts.push(`No bowel movement for about ${n} day${n === 1 ? '' : 's'} (reported)`);
    }
    const present = !negated;
    const certainty: Certainty = present && severity === null && qualifier === 'almost gone' ? 'ambiguous' : 'known';
    ctx.intents.push({ type: 'symptom', symptom_type_id: s.id, present, severity: present ? severity : 0, location, qualifier, certainty, span: span.trim() });
    consume(ctx, span);
    if (negated) ctx.rest = ctx.rest.replace(/\b(?:no|not)\s*$/i, ' ');
  }
}

function extractDay(ctx: Ctx) {
  const on = ctx.rest.match(/\b(?:stayed\s+(?:on\s+plan|strict)|on\s+plan(?:\s+today)?|(?:was\s+)?(?:100%\s+)?strict(?:\s+today)?|perfect\s+day|clean\s+day)\b/i);
  const off = ctx.rest.match(/\b(?:went\s+off(?:\s+plan)?|off\s+plan|off\s+the\s+diet|cheat(?:ed)?(?:\s+(?:meal|day))?|fell\s+off(?:\s+the\s+wagon)?|broke\s+(?:the\s+)?diet|binged?)\b/i);
  const minor = ctx.rest.match(/\b(?:minor\s+(?:slip|deviation)|slipped\s+(?:up\s+)?a\s+little|mostly\s+(?:on\s+plan|strict))\b/i);
  const reasons: string[] = [];
  if (off || minor) {
    const because = ctx.rest.match(/\b(?:because|due\s+to|cause|bc)\b(.*)$/i)?.[1] ?? ctx.rest;
    const map: [RegExp, (typeof DEVIATION_REASONS)[number]][] = [
      [/\bhungry|hunger|starving\b/i, 'hunger'], [/\bcrav/i, 'cravings'], [/\bconvenien|easier|quick\b/i, 'convenience'],
      [/\bnothing\s+(?:else\s+)?(?:to\s+eat|available)|no\s+food|no\s+(?:meat|options)|availab/i, 'food_availability'],
      [/\bcost|expensive|money|cheap/i, 'cost'], [/\bbored/i, 'boredom'], [/\bwork|shift|job\b/i, 'work'],
      [/\bcouldn'?t\s+cook|no\s+time\s+to\s+cook|can'?t\s+cook/i, 'could_not_cook'], [/\bparty|friends|family|social|dinner\s+out|restaurant|birthday/i, 'social'],
      [/\btired|exhausted|fatigue/i, 'fatigue'], [/\bstress/i, 'stress'], [/\bwanted\s+to|on\s+purpose|deliberate|chose\s+to/i, 'deliberate_choice'],
    ];
    for (const [re, r] of map) if (re.test(because)) reasons.push(r);
  }
  const m = off ?? minor ?? on;
  if (m) {
    const adherence = off ? 'off_plan' : minor ? 'minor_deviation' : 'on_plan';
    ctx.intents.push({ type: 'day', adherence, reasons, certainty: 'known', span: m[0].trim() });
    consume(ctx, m[0]);
  }
  const done = ctx.rest.match(/\b(?:that'?s\s+(?:everything|all)(?:\s+(?:i\s+ate|for\s+today))?|done\s+(?:logging|eating)(?:\s+for\s+(?:the\s+day|today))?|food\s+log\s+(?:is\s+)?complete|logged\s+everything)\b/i);
  if (done) {
    ctx.intents.push({ type: 'day', food_log_status: 'complete', certainty: 'known', span: done[0].trim() });
    consume(ctx, done[0]);
  }
}

function extractCopy(ctx: Ctx, date: string, explicitDate: boolean) {
  const m = ctx.rest.match(/\b(?:same|copy|repeat)\s+(?:(breakfast|lunch|dinner|snack|meals?|food)\s+)?(?:as\s+)?(?:(yesterday|yesterday'?s)|(?:the\s+)?(?:day\s+before))?\b/i);
  if (!m || (!m[1] && !m[2] && !/day\s+before/i.test(m[0]))) return;
  const from = DateTime.fromISO(date).minus({ days: explicitDate && !m[2] ? 0 : 1 }).toISODate()!;
  const slot = m[1] && /breakfast|lunch|dinner|snack/i.test(m[1]) ? (m[1].toLowerCase() as Slot) : null;
  ctx.intents.push({ type: 'copy_meals', from_date: from, slot, certainty: 'known', span: m[0].trim() });
  consume(ctx, m[0]);
}

const PREP_WORDS = ['pan fried', 'pan-fried', 'hard boiled', 'soft boiled', 'fried', 'scrambled', 'boiled', 'poached', 'grilled', 'baked', 'roasted', 'broiled', 'smoked', 'raw', 'cooked', 'seared', 'air fried', 'microwaved', 'rare', 'medium rare', 'well done'];
const FILLER = /\b(?:i|i've|ive|just|had|have|ate|eaten|eat|eating|log|logged|add|some|my|the|for|of|then|also|plus|a\s+bit\s+of|around|about|approx(?:imately)?|like|roughly|today|tonight|this|morning|evening)\b/gi;
const SLOT_RE = /\b(?:for\s+)?(breakfast|lunch|dinner|supper|snack)\b\s*:?/i;

export function splitFoodSegments(text: string): string[] {
  // "4 eggs fried in 2 tbsp butter": the cooking method belongs to the eggs, the fat is its own item.
  return text
    .replace(/\b(fried|cooked|scrambled|sauteed|sautéed|seared|roasted)\s+in\b/gi, '$1,')
    .split(/\s*(?:,|;|\+|&|\band\b|\bwith\b|\bplus\b|\bthen\b|\bin\b(?=\s+(?:\d|a\s|an\s|some\s|half\s)))\s*/i)
    .map((s) => s.trim())
    .filter(Boolean);
}

export function parseFoodSegment(seg: string): FoodPhrase | null {
  let s = ' ' + seg.toLowerCase() + ' ';
  let preparation: string | null = null;
  // "fried" from "4 eggs fried" (split removed "in") or leading "fried eggs".
  for (const p of PREP_WORDS) {
    const re = new RegExp(`\\s${ESCAPE(p)}\\s`, 'i');
    if (re.test(s)) {
      preparation = p.replace('-', ' ');
      s = s.replace(re, ' ');
      break;
    }
  }
  s = s.replace(FILLER, ' ').replace(/\s+/g, ' ').trim();
  if (!s) return null;
  let quantity: number | null = null;
  let unit: string | null = null;
  const qm = s.match(new RegExp(`^(\\d+\\s+\\d+\\/\\d+|\\d+\\/\\d+|\\d+(?:\\.\\d+)?|\\.\\d+|${NUM_WORD_RE})(?:\\s*(?:x|×))?\\s*`, 'i'));
  if (qm) {
    const parts = qm[1]!.trim().split(/\s+/);
    quantity = parts.length === 2 && parts[1]!.includes('/') ? Number(parts[0]) + (parseNumberToken(parts[1]!) ?? 0) : parseNumberToken(qm[1]!) ?? null;
    s = s.slice(qm[0].length);
    // "half a pound", "a dozen eggs"
    const more = s.match(/^(?:a|an)\s+/i);
    if (more && quantity !== null && quantity < 1) s = s.slice(more[0].length);
  }
  const um = s.match(/^(fl\s+oz|fluid\s+ounces?|extra\s+large|[a-z]+)\.?\s+(?:of\s+)?/i);
  if (um) {
    const u = normalizeUnit(um[1]!);
    if (u) {
      unit = u;
      s = s.slice(um[0].length);
    }
  }
  if (!unit) {
    const glued = s.match(/^(g|oz|lb|lbs|kg|ml)\b\s*/i);
    if (glued) {
      unit = normalizeUnit(glued[1]!) ?? null;
      s = s.slice(glued[0].length);
    }
  }
  const phrase = s.replace(/^(?:of|a|an)\s+/i, '').replace(/[.!]+$/, '').trim();
  if (!phrase || /^\d+$/.test(phrase)) return null;
  return { text: seg.trim(), quantity, unit, phrase, preparation };
}

function extractFood(ctx: Ctx, mode: 'log' | 'question') {
  if (mode === 'question') return;
  let rest = ctx.rest;
  const slotM = rest.match(SLOT_RE);
  let slot: Slot | null = null;
  if (slotM) {
    const s = slotM[1]!.toLowerCase();
    slot = (s === 'supper' ? 'dinner' : s) as Slot;
    rest = rest.replace(slotM[0], ' ');
  }
  const cleaned = rest.replace(/^[\s,.;:!-]+|[\s,.;:!-]+$/g, '');
  if (!cleaned) return;
  // Only treat as food if it looks like food entry: an eat verb, a slot, or a quantity-led segment.
  const eatVerb = /\b(?:had|ate|eaten|eating|log|for\s+(?:breakfast|lunch|dinner|snack))\b/i.test(ctx.rest) || !!slotM;
  const segs = splitFoodSegments(cleaned).map(parseFoodSegment).filter((x): x is FoodPhrase => !!x);
  const quantified = segs.filter((s) => s.quantity !== null);
  if (!segs.length || (!eatVerb && quantified.length === 0)) return;
  if (!eatVerb && quantified.length < segs.length && segs.length > 2) return;
  ctx.intents.push({ type: 'food', slot, items: segs, certainty: 'inferred', span: cleaned });
  ctx.rest = ' ';
}

export function parseEntry(text: string, opts: { today: string; hour: number; lexicon: SymptomLexiconEntry[] }): ParseResult {
  const original = text.trim();
  const mode = isQuestion(original) ? 'question' : 'log';
  const noteM = original.match(/^(?:note|n)\s*:\s*([\s\S]+)$/i);
  const { date, phrase, rest } = extractDate(noteM ? '' : original, opts.today);
  const facts: string[] = [];
  if (noteM) {
    return { text: original, date: opts.today, date_phrase: null, mode: 'log', intents: [{ type: 'note', text: noteM[1]!.trim(), certainty: 'known', span: original }], leftover: '', facts };
  }
  const ctx: Ctx = { rest: ' ' + rest + ' ', intents: [], facts };
  if (mode === 'log') {
    extractCopy(ctx, date, !!phrase);
    extractWeight(ctx, phrase && date !== opts.today ? 9 : opts.hour, original);
    extractActivity(ctx);
    extractSleepAndContext(ctx);
    extractBowel(ctx);
    extractSymptoms(ctx, opts.lexicon);
    extractDay(ctx);
    extractFood(ctx, mode);
  }
  const leftover = ctx.rest
    .replace(/\b(?:and|also|but|plus|today|feel(?:ing)?|feel\s+like|i'?m|im|i\s+am|was|been|kinda|pretty|really|very|so|super|a\s+bit|bit|little)\b/gi, ' ')
    .replace(/[\s,.;:!-]+/g, ' ')
    .trim();
  return { text: original, date, date_phrase: phrase, mode, intents: ctx.intents, leftover, facts };
}
