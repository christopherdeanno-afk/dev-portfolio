import { DateTime } from 'luxon';

export type TimePrecision = 'exact' | 'approximate' | 'day';

/** Canonical instant representation: ISO-8601 UTC with milliseconds. */
export const toIsoUtc = (d: DateTime | Date) =>
  (d instanceof Date ? DateTime.fromJSDate(d) : d).toUTC().toISO({ suppressMilliseconds: false })!;

export function localDateOf(isoUtc: string, tz: string): string {
  return DateTime.fromISO(isoUtc, { zone: 'utc' }).setZone(tz).toISODate()!;
}

export function todayLocal(tz: string, now: Date = new Date()): string {
  return DateTime.fromJSDate(now).setZone(tz).toISODate()!;
}

export function addDays(isoDate: string, days: number): string {
  return DateTime.fromISO(isoDate, { zone: 'utc' }).plus({ days }).toISODate()!;
}

export function daysBetween(a: string, b: string): number {
  return Math.round(
    DateTime.fromISO(b, { zone: 'utc' }).diff(DateTime.fromISO(a, { zone: 'utc' }), 'days').days,
  );
}

/** An instant at a given local wall-clock time on a local date. */
export function instantAt(localDate: string, hhmm: string, tz: string): string {
  const [h, m] = hhmm.split(':').map(Number);
  return toIsoUtc(DateTime.fromISO(localDate, { zone: tz }).set({ hour: h ?? 12, minute: m ?? 0 }));
}

export function isIsoDate(s: string): boolean {
  return /^\d{4}-\d{2}-\d{2}$/.test(s) && DateTime.fromISO(s).isValid;
}
