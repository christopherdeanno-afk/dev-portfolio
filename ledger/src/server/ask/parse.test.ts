import { describe, expect, it } from 'vitest';
import { parseEntry, extractDate, splitFoodSegments, parseFoodSegment, isQuestion } from './parse.ts';

const lexicon = [
  { id: 'fatigue', aliases: ['tired', 'tiredness', 'fatigue', 'exhausted'], has_location: false },
  { id: 'bloating', aliases: ['bloated', 'bloating'], has_location: false },
  { id: 'constipation', aliases: ['constipated', "haven't shit", 'havent shit', "haven't pooped"], has_location: false },
  { id: 'gout', aliases: ['gout'], has_location: true },
  { id: 'seborrheic_dermatitis', aliases: ['dermatitis', 'seb derm'], has_location: true },
];
const p = (t: string, hour = 9) => parseEntry(t, { today: '2026-10-04', hour, lexicon });
const types = (t: string) => p(t).intents.map((i) => i.type);

describe('weights', () => {
  it('parses a bare number as a weight', () => {
    expect(p('291.2').intents[0]).toMatchObject({ type: 'weight', value: 291.2, unit: 'lb', context: 'am', certainty: 'inferred' });
  });
  it('uses explicit time of day', () => {
    expect(p('Log 291.2 this morning.', 20).intents[0]).toMatchObject({ type: 'weight', value: 291.2, context: 'am', certainty: 'known' });
    expect(p('weighed 289.4 tonight').intents[0]).toMatchObject({ type: 'weight', value: 289.4, context: 'pm' });
    expect(p('w 300 pm').intents[0]).toMatchObject({ type: 'weight', value: 300, context: 'pm' });
  });
  it('does not mistake step counts or grams for weights', () => {
    expect(types('4832 steps today')).toEqual(['activity']);
    expect(types('had 200 g steak')).toEqual(['food']);
  });
  it('resolves yesterday', () => {
    const r = p('yesterday morning 292');
    expect(r.date).toBe('2026-10-03');
    expect(r.intents[0]).toMatchObject({ type: 'weight', value: 292, context: 'am' });
  });
});

describe('activity and context', () => {
  it('steps with commas', () => {
    expect(p('steps 10,250').intents[0]).toMatchObject({ type: 'activity', metric: 'steps', value: 10250 });
  });
  it('sleep and work context', () => {
    const r = p('slept 5 hours, mostly driving');
    expect(r.intents).toEqual(expect.arrayContaining([
      expect.objectContaining({ type: 'context', kind: 'sleep_hours', value_num: 5 }),
      expect.objectContaining({ type: 'context', kind: 'work_day', value_text: 'mostly_driving' }),
    ]));
  });
});

describe('symptoms', () => {
  it('really tired today', () => {
    expect(p('really tired today').intents).toEqual([expect.objectContaining({ type: 'symptom', symptom_type_id: 'fatigue', present: true, severity: null, qualifier: 'really' })]);
  });
  it('severity numbers', () => {
    expect(p('tired 7').intents[0]).toMatchObject({ symptom_type_id: 'fatigue', severity: 7 });
    expect(p('gout 6 in left big toe').intents[0]).toMatchObject({ symptom_type_id: 'gout', severity: 6, location: 'left big toe' });
  });
  it('the compound complaint from the brief', () => {
    const r = p("feel like shit today, really tired, bloated and haven't shit in two days");
    const ids = r.intents.filter((i) => i.type === 'symptom').map((i) => (i as { symptom_type_id: string }).symptom_type_id).sort();
    expect(ids).toEqual(['bloating', 'constipation', 'fatigue']);
    expect(r.intents.some((i) => i.type === 'bowel')).toBe(false);
    expect(r.facts[0]).toMatch(/2 days/);
    const q = Object.fromEntries(r.intents.map((i) => [(i as { symptom_type_id: string }).symptom_type_id, (i as { qualifier: string | null }).qualifier]));
    expect(q).toEqual({ fatigue: 'really', bloating: null, constipation: null });
  });
  it('negation and resolution', () => {
    expect(p('no bloating').intents[0]).toMatchObject({ symptom_type_id: 'bloating', present: false, severity: 0 });
    expect(p('dermatitis is gone').intents[0]).toMatchObject({ present: false });
    expect(p('dermatitis is almost gone').intents[0]).toMatchObject({ present: true, certainty: 'ambiguous', qualifier: 'almost gone' });
  });
});

describe('bowel', () => {
  it('bm with bristol type', () => {
    expect(p('bm type 4').intents[0]).toMatchObject({ type: 'bowel', bristol: 4 });
    expect(p('pooped, strained a lot').intents[0]).toMatchObject({ type: 'bowel', straining: true });
  });
});

describe('food', () => {
  it('splits a multi-food sentence', () => {
    expect(splitFoodSegments('4 eggs fried in 2 tbsp butter and six pieces of bacon')).toEqual(['4 eggs fried', '2 tbsp butter', 'six pieces of bacon']);
    expect(parseFoodSegment('4 eggs fried')).toMatchObject({ quantity: 4, phrase: 'eggs', preparation: 'fried' });
  });
  it('parses quantities and units', () => {
    expect(parseFoodSegment('2 tablespoons butter')).toMatchObject({ quantity: 2, unit: 'tbsp', phrase: 'butter' });
    expect(parseFoodSegment('six pieces of bacon')).toMatchObject({ quantity: 6, unit: 'piece', phrase: 'bacon' });
    expect(parseFoodSegment('1 1/2 lb ground beef')).toMatchObject({ quantity: 1.5, unit: 'lb', phrase: 'ground beef' });
    expect(parseFoodSegment('8oz ribeye')).toMatchObject({ quantity: 8, unit: 'oz', phrase: 'ribeye' });
    expect(parseFoodSegment('fried eggs')).toMatchObject({ quantity: null, unit: null, phrase: 'eggs', preparation: 'fried' });
  });
  it('the breakfast example', () => {
    const r = p('4 eggs, 2 tablespoons butter and six pieces of bacon');
    expect(r.intents).toHaveLength(1);
    const f = r.intents[0] as { type: 'food'; items: { quantity: number; unit: string | null; phrase: string }[] };
    expect(f.items.map((i) => [i.quantity, i.unit, i.phrase])).toEqual([[4, null, 'eggs'], [2, 'tbsp', 'butter'], [6, 'piece', 'bacon']]);
  });
  it('slot detection', () => {
    expect(p('had a ribeye for dinner').intents[0]).toMatchObject({ type: 'food', slot: 'dinner' });
  });
  it('copy yesterday', () => {
    expect(p('same breakfast as yesterday').intents[0]).toMatchObject({ type: 'copy_meals', from_date: '2026-10-03', slot: 'breakfast' });
  });
});

describe('day / adherence', () => {
  it('off plan with reasons', () => {
    expect(p('went off plan because I was starving at work and nothing to eat').intents[0]).toMatchObject({
      type: 'day', adherence: 'off_plan', reasons: expect.arrayContaining(['hunger', 'work', 'food_availability']),
    });
  });
  it('strict day', () => {
    expect(p('strict today').intents[0]).toMatchObject({ type: 'day', adherence: 'on_plan' });
  });
});

describe('questions and dates', () => {
  it('detects questions', () => {
    expect(isQuestion('How much did I weigh three weeks ago?')).toBe(true);
    expect(isQuestion('what did I eat yesterday')).toBe(true);
    expect(isQuestion('had eggs')).toBe(false);
    expect(p('how much have I lost').mode).toBe('question');
  });
  it('dates', () => {
    expect(extractDate('on 9/4', '2026-10-04').date).toBe('2026-09-04');
    expect(extractDate('sept 4', '2026-10-04').date).toBe('2026-09-04');
    expect(extractDate('friday', '2026-10-04').date).toBe('2026-10-02');
    expect(extractDate('3 days ago', '2026-10-04').date).toBe('2026-10-01');
    expect(extractDate('tired 7 on sept 4', '2026-10-04').date).toBe('2026-09-04');
    expect(extractDate('tired 7', '2026-10-04').date).toBe('2026-10-04');
  });
  it('notes', () => {
    expect(p('note: started new job').intents[0]).toMatchObject({ type: 'note', text: 'started new job' });
  });
});
