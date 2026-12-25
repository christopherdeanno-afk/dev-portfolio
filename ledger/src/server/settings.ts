import { z } from 'zod';
import type { Db } from './db/connection.ts';
import type { Actor } from '../shared/provenance.ts';

const systemTz = Intl.DateTimeFormat().resolvedOptions().timeZone || 'UTC';

const isTz = (tz: string) => {
  try {
    new Intl.DateTimeFormat('en-US', { timeZone: tz });
    return true;
  } catch {
    return false;
  }
};

/**
 * All user-adjustable settings with defaults. Only inputs with a concrete analytical purpose live
 * in the profile (e.g. sex/age/height are inputs to predictive BMR equations).
 */
export const SettingsSchema = z.object({
  'profile.name': z.string().max(80).nullable().default(null),
  'profile.sex': z.enum(['male', 'female']).nullable().default(null),
  'profile.birth_date': z.string().regex(/^\d{4}-\d{2}-\d{2}$/).nullable().default(null),
  'profile.height_in': z.number().min(36).max(108).nullable().default(null),
  'goal.total_loss_lb': z.number().min(1).max(500).default(190),
  /** When null, the baseline is the first measured weight recorded in the app. */
  'goal.baseline_weight_lb': z.number().min(50).max(1000).nullable().default(null),
  'goal.baseline_date': z.string().regex(/^\d{4}-\d{2}-\d{2}$/).nullable().default(null),
  'app.timezone': z.string().refine(isTz, 'Unknown time zone').default(systemTz),
  'units.weight': z.enum(['lb', 'kg']).default('lb'),
  'access.lan_enabled': z.boolean().default(false),
  'backup.interval_hours': z.number().min(1).max(168).default(6),
  'backup.extra_dir': z.string().nullable().default(null),
});

export type Settings = z.infer<typeof SettingsSchema>;
export type SettingKey = keyof Settings;
export const SettingsPatchSchema = SettingsSchema.partial();

export function getSettings(db: Db): Settings {
  const rows = db.sql.prepare('SELECT key, value FROM setting').all() as { key: string; value: string }[];
  const raw: Record<string, unknown> = {};
  for (const r of rows) if (r.key in SettingsSchema.shape) raw[r.key] = JSON.parse(r.value);
  const parsed = SettingsSchema.safeParse(raw);
  if (parsed.success) return parsed.data;
  // A stored value no longer validates (e.g. schema tightened): fall back per key, keep the row.
  const out: Record<string, unknown> = {};
  for (const [k, schema] of Object.entries(SettingsSchema.shape)) {
    const r = (schema as z.ZodType).safeParse(raw[k]);
    out[k] = r.success ? r.data : (schema as z.ZodType).parse(undefined);
  }
  return out as Settings;
}

export function updateSettings(db: Db, patch: Partial<Settings>, actor: Actor = 'user'): Settings {
  const valid = SettingsPatchSchema.parse(patch);
  const now = new Date().toISOString();
  db.write(actor, () => {
    const up = db.sql.prepare(`INSERT INTO setting (key, value, updated_at) VALUES (?, ?, ?)
      ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at
      WHERE setting.value IS NOT excluded.value`);
    for (const [k, v] of Object.entries(valid)) if (v !== undefined) up.run(k, JSON.stringify(v), now);
  });
  return getSettings(db);
}
