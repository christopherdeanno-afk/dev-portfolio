import type { Db } from '../db/connection.ts';

export const TIMELINE_KINDS = ['weight', 'meal', 'symptom', 'bowel', 'activity', 'context', 'note', 'deviation', 'lab_result', 'medication_event', 'phase', 'raw_input'] as const;
export type TimelineKind = (typeof TIMELINE_KINDS)[number];

/** One SELECT per kind producing (kind, id, observed_at, local_date, title, detail, source_type, certainty). */
const PARTS: Record<TimelineKind, string> = {
  weight: `SELECT 'weight' kind, w.id, w.observed_at, w.local_date, printf('%.1f %s', w.value, w.unit) || CASE w.context WHEN 'am' THEN ' (AM)' WHEN 'pm' THEN ' (PM)' ELSE '' END title, w.note detail, w.source_type, w.certainty, w.time_precision FROM weight_observation w WHERE w.deleted_at IS NULL`,
  meal: `SELECT 'meal', m.id, m.observed_at, m.local_date,
      coalesce(m.name, upper(substr(m.slot,1,1)) || substr(m.slot,2), 'Meal') || ': ' || coalesce((SELECT group_concat(f.name, '; ') FROM meal_item mi JOIN food f ON f.id = mi.food_id WHERE mi.meal_id = m.id AND mi.deleted_at IS NULL), '(empty)'),
      printf('%.0f kcal', (SELECT sum(mi.grams / 100.0 * r.energy_kcal) FROM meal_item mi JOIN food_revision r ON r.id = mi.food_revision_id WHERE mi.meal_id = m.id AND mi.deleted_at IS NULL)),
      m.source_type, m.certainty, m.time_precision FROM meal m WHERE m.deleted_at IS NULL`,
  symptom: `SELECT 'symptom', s.id, s.observed_at, s.local_date,
      t.name || CASE WHEN s.present = 0 THEN ': none' WHEN s.severity IS NOT NULL THEN printf(' %g/10', s.severity) ELSE '' END || coalesce(' — ' || s.location, ''),
      s.note, s.source_type, s.certainty, s.time_precision FROM symptom_observation s JOIN symptom_type t ON t.id = s.symptom_type_id WHERE s.deleted_at IS NULL`,
  bowel: `SELECT 'bowel', b.id, b.observed_at, b.local_date, 'Bowel movement' || coalesce(' · Bristol ' || b.bristol, '') || CASE WHEN b.straining = 1 THEN ' · straining' ELSE '' END || CASE WHEN b.blood IN ('trace','visible') THEN ' · blood: ' || b.blood ELSE '' END,
      b.note, b.source_type, b.certainty, b.time_precision FROM bowel_movement b WHERE b.deleted_at IS NULL`,
  activity: `SELECT 'activity', a.id, a.observed_at, a.local_date, printf('%s: %g %s', replace(a.metric, '_', ' '), a.value, a.unit), a.note, a.source_type, a.certainty, a.time_precision FROM activity_observation a WHERE a.deleted_at IS NULL`,
  context: `SELECT 'context', c.id, c.observed_at, c.local_date, replace(c.kind, '_', ' ') || ': ' || coalesce(printf('%g', c.value_num), c.value_text, ''), c.note, c.source_type, c.certainty, c.time_precision FROM context_observation c WHERE c.deleted_at IS NULL`,
  note: `SELECT 'note', n.id, n.observed_at, n.local_date, n.text, NULL, n.source_type, n.certainty, n.time_precision FROM note n WHERE n.deleted_at IS NULL`,
  deviation: `SELECT 'deviation', d.id, d.observed_at, d.local_date, 'Off plan' || CASE WHEN d.reasons <> '[]' THEN ': ' || replace(replace(replace(replace(d.reasons, '[', ''), ']', ''), '"', ''), '_', ' ') ELSE '' END, coalesce(d.description, d.note), d.source_type, d.certainty, d.time_precision FROM deviation d WHERE d.deleted_at IS NULL`,
  lab_result: `SELECT 'lab_result', l.id, l.observed_at, l.local_date, l.test_name || ': ' || coalesce(printf('%g', l.value_num), l.value_text) || coalesce(' ' || l.unit, ''), coalesce('ref ' || l.ref_text, CASE WHEN l.ref_low IS NOT NULL OR l.ref_high IS NOT NULL THEN printf('ref %s–%s', coalesce(l.ref_low, ''), coalesce(l.ref_high, '')) END), l.source_type, l.certainty, l.time_precision FROM lab_result l WHERE l.deleted_at IS NULL`,
  medication_event: `SELECT 'medication_event', e.id, e.observed_at, e.local_date, m.name || ': ' || e.event || coalesce(printf(' %g', e.amount), '') || coalesce(' ' || e.unit, '') || coalesce(' ' || e.frequency, ''), e.note, e.source_type, e.certainty, e.time_precision FROM medication_event e JOIN medication m ON m.id = e.medication_id WHERE e.deleted_at IS NULL`,
  phase: `SELECT 'phase', p.id, p.start_date || 'T12:00:00.000Z', p.start_date, 'Started phase: ' || t.name || coalesce(' (until ' || p.end_date || ')', ''), p.note, p.source_type, 'known', 'day' FROM diet_phase p JOIN diet_phase_type t ON t.id = p.phase_type_id WHERE p.deleted_at IS NULL`,
  raw_input: `SELECT 'raw_input', r.id, r.received_at, r.local_date, r.text, r.status, 'structured_entry', 'known', 'exact' FROM raw_input r WHERE 1`,
};

export interface TimelineQuery {
  from?: string;
  to?: string;
  kinds?: TimelineKind[];
  q?: string;
  limit?: number;
  before?: string;
}

export function timeline(db: Db, q: TimelineQuery) {
  const kinds = (q.kinds?.length ? q.kinds : TIMELINE_KINDS.filter((k) => k !== 'raw_input')).filter((k) => k in PARTS);
  const union = kinds.map((k) => PARTS[k]).join('\nUNION ALL\n');
  const where: string[] = [];
  const params: unknown[] = [];
  if (q.from) where.push('local_date >= ?'), params.push(q.from);
  if (q.to) where.push('local_date <= ?'), params.push(q.to);
  if (q.before) where.push('observed_at < ?'), params.push(q.before);
  if (q.q?.trim()) {
    // Lexical match: FTS over indexed text, plus substring match on titles (food names, symptoms).
    const terms = q.q.trim().split(/\s+/).map((t) => `"${t.replace(/"/g, '')}"*`).join(' ');
    where.push(`(id IN (SELECT entity_id FROM text_fts WHERE text_fts MATCH ?) OR title LIKE ? OR detail LIKE ?)`);
    params.push(terms, `%${q.q.trim()}%`, `%${q.q.trim()}%`);
  }
  const sql = `WITH t(kind, id, observed_at, local_date, title, detail, source_type, certainty, time_precision) AS (${union})
    SELECT * FROM t ${where.length ? 'WHERE ' + where.join(' AND ') : ''} ORDER BY observed_at DESC LIMIT ?`;
  return db.sql.prepare(sql).all(...params, Math.min(q.limit ?? 200, 1000)) as {
    kind: TimelineKind; id: string; observed_at: string; local_date: string; title: string; detail: string | null; source_type: string; certainty: string; time_precision: string;
  }[];
}
