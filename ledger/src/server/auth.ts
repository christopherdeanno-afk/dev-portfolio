import { createHash, randomBytes, randomInt, timingSafeEqual } from 'node:crypto';
import type { FastifyReply, FastifyRequest } from 'fastify';
import { networkInterfaces } from 'node:os';
import type { Db } from './db/connection.ts';
import { uuidv7 } from '../shared/ids.ts';
import { getSettings } from './settings.ts';
import { insertRow, updateRow } from './domain/observations.ts';

export const COOKIE = 'ledger_device';
const sha = (s: string) => createHash('sha256').update(s).digest('hex');

export const isLoopback = (ip: string) => ip === '127.0.0.1' || ip === '::1' || ip === '::ffff:127.0.0.1';

let pairing: { code: string; expires: number; attempts: number } | null = null;

export function startPairing() {
  pairing = { code: String(randomInt(0, 1_000_000)).padStart(6, '0'), expires: Date.now() + 10 * 60_000, attempts: 0 };
  return { code: pairing.code, expires_at: new Date(pairing.expires).toISOString() };
}

export function completePairing(db: Db, code: string, name: string): { token: string } | { error: string } {
  if (!pairing || Date.now() > pairing.expires) return { error: 'No pairing in progress. Start pairing on the computer (Settings → iPhone / other devices).' };
  if (++pairing.attempts > 5) {
    pairing = null;
    return { error: 'Too many attempts. Start pairing again on the computer.' };
  }
  const a = Buffer.from(code.padEnd(6).slice(0, 6)), b = Buffer.from(pairing.code);
  if (!timingSafeEqual(a, b)) return { error: 'Wrong code.' };
  pairing = null;
  const token = randomBytes(32).toString('base64url');
  const now = new Date().toISOString();
  db.write('user', () => insertRow(db, 'device', { id: uuidv7(), name: name.slice(0, 80) || 'Phone', token_hash: sha(token), created_at: now }));
  return { token };
}

export function deviceFor(db: Db, token: string | undefined) {
  if (!token) return undefined;
  return db.sql.prepare('SELECT id, name FROM device WHERE token_hash = ? AND revoked_at IS NULL').get(sha(token)) as { id: string; name: string } | undefined;
}

export const listDevices = (db: Db) => db.sql.prepare('SELECT id, name, created_at, last_seen_at, revoked_at FROM device ORDER BY created_at DESC').all();
export const revokeDevice = (db: Db, id: string) => updateRow(db, 'device', id, { revoked_at: new Date().toISOString() }, 'user', 'revoked');

export function lanUrls(port: number) {
  return Object.values(networkInterfaces())
    .flat()
    .filter((i) => i && i.family === 'IPv4' && !i.internal)
    .map((i) => `http://${i!.address}:${port}`);
}

/**
 * Access policy: the computer itself (loopback) is always trusted. Other devices need LAN access
 * enabled in settings AND a paired-device cookie. Pairing endpoints are the only exception.
 */
export function accessHook(db: Db) {
  const seen = new Map<string, number>();
  return async (req: FastifyRequest, reply: FastifyReply) => {
    if (isLoopback(req.ip)) return;
    const lan = getSettings(db)['access.lan_enabled'];
    if (!lan) return reply.code(403).send({ error: 'Access from other devices is turned off (on the computer: Settings → iPhone / other devices).' });
    if (!req.url.startsWith('/api/') || req.url.startsWith('/api/pairing/complete') || req.url === '/api/health') return;
    const dev = deviceFor(db, req.cookies[COOKIE]);
    if (!dev) return reply.code(401).send({ error: 'pairing_required' });
    const last = seen.get(dev.id) ?? 0;
    if (Date.now() - last > 3600_000) {
      seen.set(dev.id, Date.now());
      db.sql.prepare('UPDATE device SET last_seen_at = ? WHERE id = ?').run(new Date().toISOString(), dev.id);
    }
  };
}

/** Endpoints that change who can access data are only allowed from the computer itself. */
export function requireLoopback(req: FastifyRequest, reply: FastifyReply, done: () => void) {
  if (!isLoopback(req.ip)) {
    reply.code(403).send({ error: 'Only allowed from the computer running Ledger.' });
    return;
  }
  done();
}
