import { z } from 'zod';
import { SOURCE_TYPE_KEYS, type SourceType } from './provenance.ts';

const isoInstant = z.iso.datetime({ offset: true });
const isoDate = z.iso.date();
const nullableText = (max = 4000) => z.string().trim().max(max).nullable().optional();

/** Common time/provenance fields accepted for every observation. */
export const ObsBaseSchema = z.object({
  observed_at: isoInstant.optional(),
  local_date: isoDate.optional(),
  time_precision: z.enum(['exact', 'approximate', 'day']).optional(),
  source_type: z.enum(SOURCE_TYPE_KEYS as [SourceType, ...SourceType[]]).optional(),
  source_ref: z.record(z.string(), z.unknown()).nullable().optional(),
  certainty: z.enum(['known', 'inferred', 'ambiguous']).optional(),
  raw_input_id: z.string().nullable().optional(),
  note: nullableText(),
});
export type ObsBase = z.infer<typeof ObsBaseSchema>;

export const ACTIVITY_METRICS = {
  steps: { unit: 'steps', label: 'Steps' },
  exercise_minutes: { unit: 'min', label: 'Exercise minutes' },
  active_kcal: { unit: 'kcal', label: 'Active calories (watch estimate)' },
  walking_minutes: { unit: 'min', label: 'Walking minutes' },
  distance_mi: { unit: 'mi', label: 'Distance' },
  flights_climbed: { unit: 'flights', label: 'Flights climbed' },
} as const;
export type ActivityMetric = keyof typeof ACTIVITY_METRICS;

/** Context kinds: lightweight daily context. Extend here; no schema migration needed. */
export const CONTEXT_KINDS = {
  sleep_hours: { label: 'Sleep (hours)', value: 'num' },
  sleep_disrupted: { label: 'Sleep disrupted', value: 'text' },
  work_day: { label: 'Work / day type', value: 'text' },
  shift_hours: { label: 'Shift length (hours)', value: 'num' },
  stress: { label: 'Stress (0-10)', value: 'num' },
  illness: { label: 'Illness', value: 'text' },
  alcohol_drinks: { label: 'Alcohol (drinks)', value: 'num' },
  other: { label: 'Other context', value: 'text' },
} as const;
export type ContextKind = keyof typeof CONTEXT_KINDS;

export const WORK_DAY_VALUES = ['day_off', 'mostly_driving', 'desk', 'on_feet', 'physically_demanding'] as const;

export const DEVIATION_REASONS = [
  'hunger', 'cravings', 'convenience', 'food_availability', 'cost', 'boredom', 'work', 'could_not_cook',
  'social', 'fatigue', 'stress', 'deliberate_choice', 'other',
] as const;

/** Field schemas for each simple observation kind, keyed by API kind. */
export const OBS_KINDS = {
  weight: {
    table: 'weight_observation',
    defaultSource: 'direct_measurement',
    fields: z.object({
      value: z.number().positive().max(1500),
      unit: z.enum(['lb', 'kg']).default('lb'),
      context: z.enum(['am', 'pm', 'other']).default('other'),
      scale: nullableText(100),
    }),
  },
  symptom: {
    table: 'symptom_observation',
    defaultSource: 'structured_entry',
    fields: z.object({
      symptom_type_id: z.string().min(1),
      present: z.boolean().default(true),
      severity: z.number().min(0).max(10).nullable().optional(),
      location: nullableText(200),
      duration_minutes: z.number().min(0).nullable().optional(),
      onset_at: isoInstant.nullable().optional(),
      ended_at: isoInstant.nullable().optional(),
    }),
  },
  bowel: {
    table: 'bowel_movement',
    defaultSource: 'structured_entry',
    fields: z.object({
      bristol: z.number().int().min(1).max(7).nullable().optional(),
      straining: z.boolean().nullable().optional(),
      incomplete: z.boolean().nullable().optional(),
      pain: z.number().min(0).max(10).nullable().optional(),
      blood: z.enum(['none', 'trace', 'visible']).nullable().optional(),
      urgency: z.boolean().nullable().optional(),
    }),
  },
  activity: {
    table: 'activity_observation',
    defaultSource: 'wearable_manual',
    fields: z.object({
      metric: z.enum(Object.keys(ACTIVITY_METRICS) as [ActivityMetric, ...ActivityMetric[]]),
      value: z.number().min(0).max(1_000_000),
      period: z.enum(['day_total', 'session']).default('day_total'),
      device: nullableText(100),
    }),
  },
  context: {
    table: 'context_observation',
    defaultSource: 'structured_entry',
    fields: z.object({
      kind: z.enum(Object.keys(CONTEXT_KINDS) as [ContextKind, ...ContextKind[]]),
      value_num: z.number().nullable().optional(),
      value_text: nullableText(500),
    }),
  },
  note: {
    table: 'note',
    defaultSource: 'free_text_note',
    fields: z.object({
      text: z.string().trim().min(1).max(50_000),
      tags: z.array(z.string().max(50)).max(30).default([]),
    }),
  },
  deviation: {
    table: 'deviation',
    defaultSource: 'structured_entry',
    fields: z.object({
      reasons: z.array(z.enum(DEVIATION_REASONS)).default([]),
      description: nullableText(2000),
      meal_id: z.string().nullable().optional(),
    }),
  },
  lab_report: {
    table: 'lab_report',
    defaultSource: 'source_document',
    fields: z.object({
      provider: nullableText(200),
      lab_name: nullableText(200),
      reported_at: isoInstant.nullable().optional(),
      blob_sha256: z.string().length(64).nullable().optional(),
    }),
  },
  lab_result: {
    table: 'lab_result',
    defaultSource: 'source_document',
    fields: z.object({
      report_id: z.string().nullable().optional(),
      test_name: z.string().trim().min(1).max(200),
      test_code: nullableText(50),
      value_num: z.number().nullable().optional(),
      value_text: nullableText(500),
      unit: nullableText(50),
      ref_low: z.number().nullable().optional(),
      ref_high: z.number().nullable().optional(),
      ref_text: nullableText(200),
      flag: nullableText(20),
    }),
  },
  medication_event: {
    table: 'medication_event',
    defaultSource: 'structured_entry',
    fields: z.object({
      medication_id: z.string().min(1),
      event: z.enum(['start', 'change', 'stop', 'dose']),
      amount: z.number().min(0).nullable().optional(),
      unit: nullableText(30),
      frequency: nullableText(100),
    }),
  },
} as const satisfies Record<string, { table: string; defaultSource: SourceType; fields: z.ZodObject }>;

export type ObsKind = keyof typeof OBS_KINDS;
export const OBS_KIND_KEYS = Object.keys(OBS_KINDS) as ObsKind[];
export type ObsFields<K extends ObsKind> = z.input<(typeof OBS_KINDS)[K]['fields']>;
