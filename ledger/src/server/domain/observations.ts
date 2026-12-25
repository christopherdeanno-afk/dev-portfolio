import { z } from 'zod';
import type { Db } from '../db/connection.ts';
import { uuidv7 } from '../../shared/ids.ts';
import { evidenceLevel, type Actor, type SourceType } from '../../shared/provenance.ts';
import { ObsBaseSchema, OBS_KINDS, ACTIVITY_METRICS, type ObsBase, type ObsKind } from '../../shared/schemas.ts';
import { instantAt, localDateOf, toIsoUtc } from '../../shared/time.ts';
import { toKg } from '../../shared/units.ts';
import { getSettings } from '../settings.ts';
import { NotFoundError, ValidationError } from '../errors.ts';

const colCache = new Map<string, Set<string>>();
export function columnsOf(db: Db, table: string): Set<string> {
  let c = colCache.get(table);
  if (!c) {
    c = new Set((db.sql.prepare(`PRAGMA table_info("${table}")`).all() as { name: string }[]).map((r) => r.name));
    colCache.set(table, c);
  }
  return c;
}

const PROTECTED = new Set(['id', 'created_at', 'updated_at', 'deleted_at', 'evidence_level', 'tz', 'raw_input_id']);

const toDbValue = (v: unknown) =>
  typeof v === 'boolean' ? (v ? 1 : 0) : Array.isArray(v) || (v !== null && typeof v === 'object') ? JSON.stringify(v) : v;

/** Resolve the time fields of an observation in the user's time zone. */
export function resolveTime(base: ObsBase, tz: string, now = new Date()) {
  if (base.observed_at) {
    const observed_at = toIsoUtc(new Date(base.observed_at));
    return { observed_at, local_date: base.local_date ?? localDateOf(observed_at, tz), time_precision: base.time_precision ?? 'exact' };
  }
  if (base.local_date) {
    return { observed_at: instantAt(base.local_date, '12:00', tz), local_date: base.local_date, time_precision: base.time_precision ?? 'day' };
  }
  const observed_at = toIsoUtc(now);
  return { observed_at, local_date: localDateOf(observed_at, tz), time_precision: base.time_precision ?? 'exact' };
}

/** Kind-specific derived columns (deterministic, from raw fields). */
function deriveColumns(kind: ObsKind, f: Record<string, unknown>): Record<string, unknown> {
  if (kind === 'weight' && typeof f.value === 'number') return { weight_kg: toKg(f.value, (f.unit as 'lb' | 'kg') ?? 'lb') };
  if (kind === 'activity' && typeof f.metric === 'string') return { unit: ACTIVITY_METRICS[f.metric as keyof typeof ACTIVITY_METRICS].unit };
  return {};
}

export function insertRow(db: Db, table: string, row: Record<string, unknown>) {
  const cols = columnsOf(db, table);
  const entries = Object.entries(row).filter(([k, v]) => cols.has(k) && v !== undefined);
  db.sql
    .prepare(`INSERT INTO "${table}" (${entries.map(([k]) => `"${k}"`).join(', ')}) VALUES (${entries.map(() => '?').join(', ')})`)
    .run(...entries.map(([, v]) => toDbValue(v)));
}

export function getRow<T = Record<string, unknown>>(db: Db, table: string, id: string): T {
  const row = db.sql.prepare(`SELECT * FROM "${table}" WHERE id = ?`).get(id) as T | undefined;
  if (!row) throw new NotFoundError(`${table} ${id} not found`);
  return row;
}

export function parseObs(kind: ObsKind, input: unknown) {
  const spec = OBS_KINDS[kind];
  const r = ObsBaseSchema.extend(spec.fields.shape).safeParse(input);
  if (!r.success) throw new ValidationError(z.prettifyError(r.error));
  return r.data as ObsBase & Record<string, unknown>;
}

export function createObservation(db: Db, kind: ObsKind, input: unknown, actor: Actor = 'user', opts: { tz?: string; id?: string } = {}) {
  const spec = OBS_KINDS[kind];
  const data = parseObs(kind, input);
  const tz = opts.tz ?? getSettings(db)['app.timezone'];
  const time = resolveTime(data, tz);
  const source_type: SourceType = data.source_type ?? spec.defaultSource;
  const now = new Date().toISOString();
  const id = opts.id ?? uuidv7();
  db.write(actor, () =>
    insertRow(db, spec.table, {
      ...data,
      ...deriveColumns(kind, data),
      ...time,
      id,
      tz,
      source_type,
      evidence_level: evidenceLevel(source_type),
      certainty: data.certainty ?? 'known',
      created_at: now,
      updated_at: now,
    }),
  );
  return getRow(db, spec.table, id);
}

/**
 * Correct an observation in place. The previous values are preserved by the audit trigger,
 * so the canonical row reflects the correction while history remains recoverable.
 */
export function updateObservation(db: Db, kind: ObsKind, id: string, patch: unknown, actor: Actor = 'user', reason?: string) {
  const spec = OBS_KINDS[kind];
  const existing = getRow<Record<string, unknown>>(db, spec.table, id);
  const r = ObsBaseSchema.extend(spec.fields.shape).partial().safeParse(patch);
  if (!r.success) throw new ValidationError(z.prettifyError(r.error));
  const data = Object.fromEntries(Object.entries(r.data).filter(([k, v]) => v !== undefined && !PROTECTED.has(k))) as Record<string, unknown>;
  // zod defaults fire on partial() too; only keep keys the caller actually sent.
  const sent = new Set(Object.keys((patch ?? {}) as object));
  for (const k of Object.keys(data)) if (!sent.has(k)) delete data[k];
  const tz = existing.tz as string;
  if (data.observed_at) Object.assign(data, resolveTime({ ...data, local_date: undefined } as ObsBase, tz));
  else if (data.local_date) Object.assign(data, resolveTime({ local_date: data.local_date as string, time_precision: data.time_precision as never }, tz));
  if (data.source_type) data.evidence_level = evidenceLevel(data.source_type as SourceType);
  Object.assign(data, deriveColumns(kind, { ...existing, ...data }));
  return updateRow(db, spec.table, id, data, actor, reason);
}

export function updateRow(db: Db, table: string, id: string, data: Record<string, unknown>, actor: Actor, reason?: string) {
  const cols = columnsOf(db, table);
  const entries = Object.entries(data).filter(([k, v]) => cols.has(k) && k !== 'id' && v !== undefined);
  if (cols.has('updated_at')) entries.push(['updated_at', new Date().toISOString()]);
  if (entries.length === 0) return getRow(db, table, id);
  db.write(
    actor,
    () => {
      const res = db.sql
        .prepare(`UPDATE "${table}" SET ${entries.map(([k]) => `"${k}" = ?`).join(', ')} WHERE id = ?`)
        .run(...entries.map(([, v]) => toDbValue(v)), id);
      if (res.changes === 0) throw new NotFoundError(`${table} ${id} not found`);
    },
    { reason },
  );
  return getRow(db, table, id);
}

export function softDelete(db: Db, table: string, id: string, actor: Actor = 'user', reason?: string) {
  return updateRow(db, table, id, { deleted_at: new Date().toISOString() }, actor, reason);
}

export function restore(db: Db, table: string, id: string, actor: Actor = 'user') {
  return updateRow(db, table, id, { deleted_at: null }, actor, 'restore');
}

export interface ListQuery {
  from?: string;
  to?: string;
  limit?: number;
  where?: Record<string, string | number>;
}

export function listObservations(db: Db, kind: ObsKind, q: ListQuery = {}) {
  const table = OBS_KINDS[kind].table;
  const cols = columnsOf(db, table);
  const clauses = ['deleted_at IS NULL'];
  const params: unknown[] = [];
  if (q.from) clauses.push('local_date >= ?'), params.push(q.from);
  if (q.to) clauses.push('local_date <= ?'), params.push(q.to);
  for (const [k, v] of Object.entries(q.where ?? {})) if (cols.has(k)) clauses.push(`"${k}" = ?`), params.push(v);
  return db.sql
    .prepare(`SELECT * FROM "${table}" WHERE ${clauses.join(' AND ')} ORDER BY observed_at DESC LIMIT ?`)
    .all(...params, Math.min(q.limit ?? 500, 5000)) as Record<string, unknown>[];
}

/** Revision history of one record, from the audit log. */
export function historyOf(db: Db, table: string, id: string) {
  return (db.sql
    .prepare(`SELECT seq, at, actor, reason, action, before, after FROM audit_event WHERE entity = ? AND entity_id = ? ORDER BY seq`)
    .all(table, id) as { seq: number; at: string; actor: string; reason: string | null; action: string; before: string | null; after: string | null }[]).map((e) => ({
    ...e,
    before: e.before ? JSON.parse(e.before) : null,
    after: e.after ? JSON.parse(e.after) : null,
  }));
}
