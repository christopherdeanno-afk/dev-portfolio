import { z } from 'zod';
import type { Db } from '../db/connection.ts';
import { uuidv7 } from '../../shared/ids.ts';
import { evidenceLevel, type Actor } from '../../shared/provenance.ts';
import { getRow, insertRow, updateRow } from './observations.ts';
import { ValidationError } from '../errors.ts';

const isoDate = z.iso.date();

// DAY RECORD (user assertions about a whole day) ------------------------------------------------

export const DayRecordPatchSchema = z.object({
  food_log_status: z.enum(['unknown', 'partial', 'complete']).optional(),
  adherence: z.enum(['unknown', 'on_plan', 'minor_deviation', 'off_plan']).optional(),
  note: z.string().max(4000).nullable().optional(),
});

export function getDayRecord(db: Db, date: string) {
  return (
    (db.sql.prepare('SELECT * FROM day_record WHERE local_date = ?').get(date) as Record<string, unknown> | undefined) ?? {
      local_date: date, food_log_status: 'unknown', adherence: 'unknown', note: null,
    }
  );
}

export function setDayRecord(db: Db, date: string, patch: unknown, actor: Actor = 'user') {
  if (!isoDate.safeParse(date).success) throw new ValidationError('invalid date');
  const p = DayRecordPatchSchema.parse(patch);
  const now = new Date().toISOString();
  db.write(actor, () => {
    db.sql.prepare(`INSERT INTO day_record (local_date, created_at, updated_at) VALUES (?, ?, ?) ON CONFLICT(local_date) DO NOTHING`).run(date, now, now);
    const sets = Object.entries(p).filter(([, v]) => v !== undefined);
    if (sets.length) {
      db.sql
        .prepare(`UPDATE day_record SET ${sets.map(([k]) => `"${k}" = ?`).join(', ')}, updated_at = ? WHERE local_date = ?`)
        .run(...sets.map(([, v]) => v as string | null), now, date);
    }
  });
  return getDayRecord(db, date);
}

// DIET PHASES -------------------------------------------------------------------------------------

export const PhaseInputSchema = z.object({
  phase_type_id: z.string().min(1),
  start_date: isoDate,
  end_date: isoDate.nullable().optional(),
  note: z.string().max(4000).nullable().optional(),
  source_type: z.enum(['structured_entry', 'historical_self_report']).default('structured_entry'),
});

export function listPhaseTypes(db: Db) {
  return db.sql.prepare('SELECT * FROM diet_phase_type WHERE archived_at IS NULL ORDER BY sort, name').all();
}

export function createPhaseType(db: Db, name: string, description: string | null, actor: Actor = 'user') {
  const id = name.toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '') || uuidv7();
  const now = new Date().toISOString();
  db.write(actor, () => insertRow(db, 'diet_phase_type', { id, name, description, sort: 100, created_at: now, updated_at: now }));
  return getRow(db, 'diet_phase_type', id);
}

export function listPhases(db: Db) {
  return db.sql
    .prepare(`SELECT p.*, t.name AS phase_name FROM diet_phase p JOIN diet_phase_type t ON t.id = p.phase_type_id
      WHERE p.deleted_at IS NULL ORDER BY p.start_date DESC`)
    .all() as { id: string; phase_type_id: string; phase_name: string; start_date: string; end_date: string | null }[];
}

export function phaseOn(db: Db, date: string) {
  return db.sql
    .prepare(`SELECT p.*, t.name AS phase_name FROM diet_phase p JOIN diet_phase_type t ON t.id = p.phase_type_id
      WHERE p.deleted_at IS NULL AND p.start_date <= ? AND (p.end_date IS NULL OR p.end_date >= ?)
      ORDER BY p.start_date DESC LIMIT 1`)
    .get(date, date) as { id: string; phase_name: string; start_date: string; end_date: string | null; phase_type_id: string } | undefined;
}

/**
 * Start a phase. An open phase that overlaps is closed the day before; phases never overlap,
 * so "which phase was day X" always has one answer.
 */
export function startPhase(db: Db, input: unknown, actor: Actor = 'user') {
  const d = PhaseInputSchema.parse(input);
  const now = new Date().toISOString();
  const id = uuidv7();
  db.write(actor, () => {
    const overlapping = db.sql
      .prepare(`SELECT * FROM diet_phase WHERE deleted_at IS NULL AND start_date <= ? AND (end_date IS NULL OR end_date >= ?)`)
      .all(d.end_date ?? '9999-12-31', d.start_date) as { id: string; start_date: string }[];
    for (const o of overlapping) {
      if (o.start_date >= d.start_date) throw new ValidationError(`Overlaps an existing phase starting ${o.start_date}. Edit that phase instead.`);
      const dayBefore = new Date(Date.parse(d.start_date + 'T00:00:00Z') - 86400_000).toISOString().slice(0, 10);
      updateRow(db, 'diet_phase', o.id, { end_date: dayBefore }, actor, 'closed by new phase');
    }
    insertRow(db, 'diet_phase', {
      id, phase_type_id: d.phase_type_id, start_date: d.start_date, end_date: d.end_date ?? null, label_source: 'user',
      source_type: d.source_type, evidence_level: evidenceLevel(d.source_type), note: d.note ?? null, created_at: now, updated_at: now,
    });
  });
  return getRow(db, 'diet_phase', id);
}

export function updatePhase(db: Db, id: string, patch: unknown, actor: Actor = 'user') {
  const p = PhaseInputSchema.partial().parse(patch);
  return updateRow(db, 'diet_phase', id, p, actor);
}

// SYMPTOM TYPES -----------------------------------------------------------------------------------

export interface SymptomTypeRow {
  id: string; name: string; category: string; aliases: string[]; has_location: number; pinned: number; sort: number; builtin: number; archived_at: string | null;
}

export function listSymptomTypes(db: Db, includeArchived = false): SymptomTypeRow[] {
  return (db.sql
    .prepare(`SELECT * FROM symptom_type ${includeArchived ? '' : 'WHERE archived_at IS NULL'} ORDER BY pinned DESC, sort, name`)
    .all() as (Omit<SymptomTypeRow, 'aliases'> & { aliases: string })[]).map((r) => ({ ...r, aliases: JSON.parse(r.aliases) as string[] }));
}

export const SymptomTypeSchema = z.object({
  name: z.string().trim().min(1).max(80),
  category: z.string().max(40).default('general'),
  aliases: z.array(z.string().trim().min(1).max(60)).default([]),
  has_location: z.boolean().default(false),
  pinned: z.boolean().default(false),
});

export function createSymptomType(db: Db, input: unknown, actor: Actor = 'user') {
  const d = SymptomTypeSchema.parse(input);
  const id = d.name.toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '');
  if (!id) throw new ValidationError('invalid name');
  const now = new Date().toISOString();
  db.write(actor, () =>
    insertRow(db, 'symptom_type', { id, ...d, aliases: [d.name.toLowerCase(), ...d.aliases.map((a) => a.toLowerCase())], sort: 100, created_at: now, updated_at: now }),
  );
  return getRow(db, 'symptom_type', id);
}

export function updateSymptomType(db: Db, id: string, patch: unknown, actor: Actor = 'user') {
  const p = SymptomTypeSchema.partial().extend({ archived: z.boolean().optional() }).parse(patch);
  const { archived, ...rest } = p;
  return updateRow(db, 'symptom_type', id, { ...rest, ...(archived === undefined ? {} : { archived_at: archived ? new Date().toISOString() : null }) }, actor);
}

// MEDICATIONS -------------------------------------------------------------------------------------

export function listMedications(db: Db) {
  return db.sql
    .prepare(`SELECT m.*, (SELECT e.event FROM medication_event e WHERE e.medication_id = m.id AND e.deleted_at IS NULL ORDER BY e.observed_at DESC LIMIT 1) AS last_event,
        (SELECT e.local_date FROM medication_event e WHERE e.medication_id = m.id AND e.deleted_at IS NULL ORDER BY e.observed_at DESC LIMIT 1) AS last_event_date
      FROM medication m WHERE m.deleted_at IS NULL ORDER BY m.name`)
    .all();
}

export function createMedication(db: Db, input: unknown, actor: Actor = 'user') {
  const d = z.object({ name: z.string().trim().min(1).max(200), kind: z.enum(['medication', 'supplement']).default('medication'), note: z.string().max(2000).nullable().optional() }).parse(input);
  const id = uuidv7();
  const now = new Date().toISOString();
  db.write(actor, () => insertRow(db, 'medication', { id, ...d, created_at: now, updated_at: now }));
  return getRow(db, 'medication', id);
}
