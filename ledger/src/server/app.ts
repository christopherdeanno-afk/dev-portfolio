import Fastify, { type FastifyInstance } from 'fastify';
import fastifyCookie from '@fastify/cookie';
import fastifyStatic from '@fastify/static';
import { createReadStream, existsSync, statSync } from 'node:fs';
import { join, basename } from 'node:path';
import { spawn } from 'node:child_process';
import { z } from 'zod';
import type { Config } from './config.ts';
import { schemaVersion, type Db } from './db/connection.ts';
import { AppError } from './errors.ts';
import { getSettings, updateSettings } from './settings.ts';
import { OBS_KINDS, OBS_KIND_KEYS, type ObsKind } from '../shared/schemas.ts';
import { createObservation, historyOf, listObservations, restore, softDelete, updateObservation } from './domain/observations.ts';
import { daySummary, progress, trendSeries, bmrEstimate, defaultRange } from './domain/summary.ts';
import { timeline, TIMELINE_KINDS, type TimelineKind } from './domain/timeline.ts';
import * as rec from './domain/records.ts';
import * as foods from './nutrition/foods.ts';
import * as meals from './nutrition/meals.ts';
import { usdaStatus, USDA_DATASETS } from './nutrition/usda.ts';
import { interpret, proposeItem, recordQuestion, submit } from './ask/interpret.ts';
import { METHODS } from './methods/registry.ts';
import { backupNow, listBackups } from './backup/backup.ts';
import { exportAll, listExports } from './backup/export.ts';
import { accessHook, COOKIE, completePairing, lanUrls, listDevices, requireLoopback, revokeDevice, startPairing, isLoopback } from './auth.ts';
import { storeBlob, blobPath } from './blobs.ts';
import { registerMcpHttp, createToken, listTokens, revokeToken } from './mcp/server.ts';
import { TOOLS } from './mcp/tools.ts';
import * as research from './research/corpus.ts';
import { planDay, verifiedRules, foodVerdict, setFoodPlanStatus, PLAN_VERSION } from './plan/carnivore.ts';
import { todayLocal } from '../shared/time.ts';
import pkg from '../../package.json' with { type: 'json' };

type Q = Record<string, string | undefined>;

const obsKind = (k: string): ObsKind => {
  if (!(OBS_KIND_KEYS as string[]).includes(k)) throw new AppError(`unknown kind ${k}`, 404);
  return k as ObsKind;
};

export function buildApp(db: Db, cfg: Config): FastifyInstance {
  const app = Fastify({ logger: { level: cfg.production ? 'warn' : 'info' }, bodyLimit: 60 * 1024 * 1024, trustProxy: false });
  app.register(fastifyCookie);
  app.addHook('onRequest', accessHook(db));
  app.addContentTypeParser('application/octet-stream', { parseAs: 'buffer' }, (_req, body, done) => done(null, body));

  app.setErrorHandler((err, _req, reply) => {
    if (err instanceof AppError) return reply.code(err.status).send({ error: err.message });
    if (err instanceof z.ZodError) return reply.code(400).send({ error: z.prettifyError(err) });
    const e = err as { statusCode?: number; message?: string; code?: string };
    if (e.code === 'SQLITE_CONSTRAINT_CHECK' || e.code?.startsWith('SQLITE_CONSTRAINT')) return reply.code(400).send({ error: `Invalid data: ${e.message}` });
    if (e.statusCode && e.statusCode < 500) return reply.code(e.statusCode).send({ error: e.message });
    app.log.error(err);
    return reply.code(500).send({ error: 'Internal error' });
  });

  const tz = () => getSettings(db)['app.timezone'];

  // HEALTH / SETTINGS ---------------------------------------------------------------------------
  app.get('/api/health', async () => ({ ok: true, version: pkg.version }));
  app.get('/api/settings', async () => getSettings(db));
  app.patch('/api/settings', async (req) => updateSettings(db, req.body as never));
  app.get('/api/me', async (req) => ({ local: isLoopback(req.ip), today: todayLocal(tz()) }));

  // TODAY / TRENDS / PROGRESS -----------------------------------------------------------------
  app.get('/api/today', async (req) => daySummary(db, (req.query as Q).date ?? todayLocal(tz())));
  app.get('/api/progress', async () => progress(db));
  app.get('/api/trends', async (req) => {
    const q = req.query as Q;
    const d = defaultRange(db, Number(q.days ?? 90));
    if (Number(q.days) >= 3650) {
      const first = (db.sql.prepare(`SELECT min(d) d FROM (SELECT min(local_date) d FROM weight_observation WHERE deleted_at IS NULL
        UNION ALL SELECT min(local_date) FROM meal WHERE deleted_at IS NULL UNION ALL SELECT min(local_date) FROM symptom_observation WHERE deleted_at IS NULL)`).get() as { d: string | null }).d;
      if (first && first > d.from) d.from = first < defaultRange(db, 30).from ? first : defaultRange(db, 30).from;
    }
    return trendSeries(db, q.from ?? d.from, q.to ?? d.to);
  });
  app.get('/api/energy/bmr', async () => bmrEstimate(db));
  app.get('/api/methods', async () => Object.values(METHODS));

  // GENERIC OBSERVATIONS ------------------------------------------------------------------------
  app.get('/api/obs/:kind', async (req) => {
    const q = req.query as Q;
    return listObservations(db, obsKind((req.params as Q).kind!), { from: q.from, to: q.to, limit: q.limit ? Number(q.limit) : undefined });
  });
  app.post('/api/obs/:kind', async (req, reply) => reply.code(201).send(createObservation(db, obsKind((req.params as Q).kind!), req.body)));
  app.patch('/api/obs/:kind/:id', async (req) => {
    const p = req.params as Q;
    const body = (req.body ?? {}) as Record<string, unknown>;
    const { reason, ...patch } = body;
    return updateObservation(db, obsKind(p.kind!), p.id!, patch, 'user', typeof reason === 'string' ? reason : 'correction');
  });
  app.delete('/api/obs/:kind/:id', async (req) => {
    const p = req.params as Q;
    return softDelete(db, OBS_KINDS[obsKind(p.kind!)].table, p.id!);
  });
  app.post('/api/obs/:kind/:id/restore', async (req) => {
    const p = req.params as Q;
    return restore(db, OBS_KINDS[obsKind(p.kind!)].table, p.id!);
  });
  const HISTORY_TABLES = new Set([...Object.values(OBS_KINDS).map((k) => k.table), 'meal', 'meal_item', 'food', 'food_revision', 'food_portion', 'food_alias', 'day_record', 'diet_phase', 'setting', 'symptom_type', 'raw_input']);
  app.get('/api/audit/:table/:id', async (req) => {
    const p = req.params as Q;
    if (!HISTORY_TABLES.has(p.table!)) throw new AppError('unknown table', 404);
    return historyOf(db, p.table!, p.id!);
  });

  // DAY RECORD / PHASES / CATALOGS --------------------------------------------------------------
  app.get('/api/day/:date', async (req) => rec.getDayRecord(db, (req.params as Q).date!));
  app.put('/api/day/:date', async (req) => rec.setDayRecord(db, (req.params as Q).date!, req.body));
  app.get('/api/phases', async () => rec.listPhases(db));
  app.post('/api/phases', async (req) => rec.startPhase(db, req.body));
  app.patch('/api/phases/:id', async (req) => rec.updatePhase(db, (req.params as Q).id!, req.body));
  app.delete('/api/phases/:id', async (req) => softDelete(db, 'diet_phase', (req.params as Q).id!));
  app.get('/api/phase-types', async () => rec.listPhaseTypes(db));
  app.post('/api/phase-types', async (req) => {
    const b = z.object({ name: z.string().trim().min(1).max(80), description: z.string().max(2000).nullable().optional() }).parse(req.body);
    return rec.createPhaseType(db, b.name, b.description ?? null);
  });
  app.get('/api/symptom-types', async () => rec.listSymptomTypes(db, true));
  app.post('/api/symptom-types', async (req) => rec.createSymptomType(db, req.body));
  app.patch('/api/symptom-types/:id', async (req) => rec.updateSymptomType(db, (req.params as Q).id!, req.body));
  app.get('/api/medications', async () => rec.listMedications(db));
  app.post('/api/medications', async (req) => rec.createMedication(db, req.body));

  // FOODS ---------------------------------------------------------------------------------------
  app.get('/api/foods/search', async (req) => {
    const q = req.query as Q;
    return q.q?.trim() ? foods.searchFoods(db, q.q, Number(q.limit ?? 20)) : foods.recentFoods(db, 20);
  });
  app.get('/api/foods/:id', async (req) => foods.getFood(db, (req.params as Q).id!));
  app.post('/api/foods', async (req) => foods.createCustomFood(db, req.body));
  app.post('/api/foods/:id/revise', async (req) => foods.reviseFoodNutrients(db, (req.params as Q).id!, req.body as never));
  app.post('/api/foods/:id/portions', async (req) => {
    const b = z.object({ label: z.string().trim().min(1).max(100), amount: z.number().positive().optional(), unit: z.string().max(30).nullable().optional(), gram_weight: z.number().positive() }).parse(req.body);
    return foods.addPortion(db, (req.params as Q).id!, b);
  });
  app.post('/api/foods/:id/archive', async (req) => foods.setFoodArchived(db, (req.params as Q).id!, (req.body as { archived?: boolean })?.archived !== false));
  app.get('/api/aliases', async () => foods.listAliases(db));
  app.post('/api/aliases', async (req) => foods.upsertAlias(db, req.body));
  app.delete('/api/aliases/:id', async (req) => foods.deleteAlias(db, (req.params as Q).id!));
  app.get('/api/usda/status', async () => usdaStatus(db));
  let usdaJob: { running: boolean; log: string[]; exit: number | null } = { running: false, log: [], exit: null };
  app.post('/api/usda/import', { preHandler: requireLoopback }, async () => {
    if (usdaJob.running) return usdaJob;
    // Separate process: parsing the large USDA files must not bloat or block the server.
    usdaJob = { running: true, log: [], exit: null };
    const child = spawn(process.execPath, [join(import.meta.dirname, 'cli/import-usda.ts'), ...Object.keys(USDA_DATASETS)], { env: { ...process.env, LEDGER_DATA_DIR: cfg.dataDir } });
    const push = (b: Buffer) => usdaJob.log.push(...b.toString().split('\n').filter(Boolean));
    child.stdout.on('data', push);
    child.stderr.on('data', push);
    child.on('exit', (code) => Object.assign(usdaJob, { running: false, exit: code }));
    return usdaJob;
  });
  app.get('/api/usda/job', async () => usdaJob);

  // MEALS ---------------------------------------------------------------------------------------
  app.get('/api/meals', async (req) => {
    const q = req.query as Q;
    const d = q.date ?? todayLocal(tz());
    return meals.listMeals(db, q.from ?? d, q.to ?? d);
  });
  app.post('/api/meals', async (req) => meals.createMeal(db, req.body));
  app.get('/api/meals/:id', async (req) => meals.getMeal(db, (req.params as Q).id!));
  app.patch('/api/meals/:id', async (req) => meals.updateMeal(db, (req.params as Q).id!, req.body));
  app.delete('/api/meals/:id', async (req) => meals.deleteMeal(db, (req.params as Q).id!));
  app.post('/api/meals/:id/restore', async (req) => restore(db, 'meal', (req.params as Q).id!));
  app.post('/api/meals/:id/items', async (req) => meals.addMealItems(db, (req.params as Q).id!, req.body));
  app.patch('/api/meal-items/:id', async (req) => {
    const { reason, ...patch } = (req.body ?? {}) as Record<string, unknown>;
    return meals.updateMealItem(db, (req.params as Q).id!, patch, 'user', typeof reason === 'string' ? reason : 'correction');
  });
  app.delete('/api/meal-items/:id', async (req) => meals.deleteMealItem(db, (req.params as Q).id!));
  app.post('/api/meals/:id/save-template', async (req) => {
    const b = z.object({ name: z.string().trim().min(1).max(100), alias: z.string().trim().max(100).nullable().optional() }).parse(req.body);
    const t = meals.createTemplateFromMeal(db, (req.params as Q).id!, b.name);
    const phrase = b.alias?.trim() || b.name;
    foods.upsertAlias(db, { phrase, target_kind: 'template', template_id: t.id as string });
    return t;
  });
  app.get('/api/templates', async () => meals.listTemplates(db));
  app.post('/api/templates/:id/log', async (req) => meals.mealFromTemplate(db, (req.params as Q).id!, (req.body ?? {}) as Record<string, unknown>));
  app.post('/api/templates/:id/archive', async (req) => {
    db.write('user', () => db.sql.prepare('UPDATE meal_template SET archived_at = ?, updated_at = ? WHERE id = ?').run(new Date().toISOString(), new Date().toISOString(), (req.params as Q).id!));
    return { ok: true };
  });
  app.post('/api/meals/copy-day', async (req) => {
    const b = z.object({ from: z.iso.date(), to: z.iso.date(), slot: z.enum(['breakfast', 'lunch', 'dinner', 'snack']).optional() }).parse(req.body);
    return meals.copyDayMeals(db, b.from, b.to, 'user', b.slot);
  });

  // ASK -----------------------------------------------------------------------------------------
  app.post('/api/ask/interpret', async (req) => {
    const b = z.object({ text: z.string().min(1).max(5000) }).parse(req.body);
    const p = interpret(db, b.text);
    if (p.mode === 'question' && p.answer) recordQuestion(db, b.text, p.answer);
    return p;
  });
  app.post('/api/ask/resolve-item', async (req) => {
    const b = z.object({ text: z.string(), phrase: z.string(), quantity: z.number().nullable(), unit: z.string().nullable(), preparation: z.string().nullable(), food_id: z.string().nullable().optional(), portion_id: z.string().nullable().optional() }).parse(req.body);
    const it = proposeItem(db, b, { food_id: b.food_id, portion_id: b.portion_id });
    return { ...it, remember: !!b.food_id };
  });
  app.post('/api/ask/submit', async (req) => {
    const b = z.object({ text: z.string().min(1).max(5000), date: z.iso.date(), actions: z.array(z.any()).max(50), save_note: z.boolean().default(false) }).parse(req.body);
    return submit(db, b);
  });

  // HISTORY -------------------------------------------------------------------------------------
  app.get('/api/timeline', async (req) => {
    const q = req.query as Q;
    const kinds = q.kinds ? (q.kinds.split(',').filter((k) => (TIMELINE_KINDS as readonly string[]).includes(k)) as TimelineKind[]) : undefined;
    return timeline(db, { from: q.from, to: q.to, kinds, q: q.q, before: q.before, limit: q.limit ? Number(q.limit) : 100 });
  });

  // BLOBS ---------------------------------------------------------------------------------------
  app.post('/api/blobs', async (req) => {
    const name = (req.headers['x-file-name'] as string | undefined) ?? null;
    return storeBlob(db, cfg, req.body as Buffer, { mime: (req.headers['x-file-type'] as string) ?? null, name: name ? decodeURIComponent(name) : null });
  });
  app.get('/api/blobs/:sha', async (req, reply) => {
    const b = db.sql.prepare('SELECT * FROM blob WHERE sha256 = ?').get((req.params as Q).sha!) as { rel_path: string; mime: string | null; original_name: string | null } | undefined;
    if (!b) throw new AppError('not found', 404);
    reply.header('content-type', b.mime ?? 'application/octet-stream');
    if (b.original_name) reply.header('content-disposition', `inline; filename="${encodeURIComponent(b.original_name)}"`);
    return reply.send(createReadStream(blobPath(cfg, b.rel_path)));
  });

  // BACKUP / EXPORT -------------------------------------------------------------------------------
  app.get('/api/backups', async () => ({ dir: cfg.backupDir, backups: listBackups(cfg.backupDir), extra_dir: getSettings(db)['backup.extra_dir'] }));
  app.post('/api/backups', async () => backupNow(db, cfg, 'manual'));
  app.get('/api/exports', async () => ({ dir: cfg.exportDir, exports: listExports(cfg) }));
  app.post('/api/exports', async () => {
    const r = await exportAll(db, cfg);
    return { file: basename(r.file), counts: r.counts };
  });
  app.get('/api/exports/:file', async (req, reply) => {
    const f = basename((req.params as Q).file!);
    const abs = join(cfg.exportDir, f);
    if (!f.endsWith('.zip') || !existsSync(abs)) throw new AppError('not found', 404);
    reply.header('content-type', 'application/zip').header('content-disposition', `attachment; filename="${f}"`).header('content-length', statSync(abs).size);
    return reply.send(createReadStream(abs));
  });

  // PHONE ACCESS ----------------------------------------------------------------------------------
  app.post('/api/pairing/start', { preHandler: requireLoopback }, async () => ({ ...startPairing(), urls: lanUrls(cfg.port), lan_enabled: getSettings(db)['access.lan_enabled'] }));
  app.post('/api/pairing/complete', async (req, reply) => {
    const b = z.object({ code: z.string().regex(/^\d{6}$/), name: z.string().max(80).default('Phone') }).parse(req.body);
    const r = completePairing(db, b.code, b.name);
    if ('error' in r) return reply.code(400).send(r);
    reply.setCookie(COOKIE, r.token, { path: '/', httpOnly: true, sameSite: 'strict', maxAge: 400 * 86400 });
    return { ok: true };
  });
  app.get('/api/devices', { preHandler: requireLoopback }, async () => listDevices(db));
  app.delete('/api/devices/:id', { preHandler: requireLoopback }, async (req) => revokeDevice(db, (req.params as Q).id!));

  // RESEARCH & PLAN ---------------------------------------------------------------------------------
  app.get('/api/research', async () => research.listResearch(db));
  app.post('/api/research', async (req) => {
    const name = req.headers['x-file-name'] ? decodeURIComponent(req.headers['x-file-name'] as string) : '';
    if (!name) throw new AppError('x-file-name header required', 400);
    return research.importResearch(db, cfg, { filename: name, data: req.body as Buffer });
  });
  app.get('/api/research/search', async (req) => research.searchResearch(db, (req.query as Q).q ?? '', Number((req.query as Q).limit ?? 8)));
  app.get('/api/research/passages/:id', async (req) => research.getPassage(db, (req.params as Q).id!));
  app.get('/api/research/:id', async (req) => research.getResearchDocument(db, (req.params as Q).id!));
  app.patch('/api/research/:id', async (req) => research.setResearchRole(db, (req.params as Q).id!, (req.body as { role: research.ResearchRole }).role));
  app.get('/api/plan', async () => ({ version: PLAN_VERSION, rules: verifiedRules(db) }));
  app.get('/api/plan/day/:date', async (req) => planDay(db, (req.params as Q).date!));
  app.get('/api/plan/food/:id', async (req) => foodVerdict(db, (req.params as Q).id!));
  app.put('/api/plan/food/:id', async (req) => {
    const b = z.object({ plan_status: z.enum(['on_plan', 'off_plan']).nullable(), note: z.string().max(500).nullable().optional() }).parse(req.body);
    return setFoodPlanStatus(db, (req.params as Q).id!, b.plan_status, b.note ?? null);
  });

  // MCP (AI assistant connections) --------------------------------------------------------------
  registerMcpHttp(app, db, cfg);
  app.get('/api/mcp/info', { preHandler: requireLoopback }, async () => ({
    http_url: `http://127.0.0.1:${cfg.port}/mcp`,
    stdio_command: `${process.execPath} ${join(import.meta.dirname, 'cli/mcp-stdio.ts')}`,
    data_dir: cfg.dataDir,
    tools: TOOLS.map((t) => ({ name: t.name, access: t.access, title: t.title })),
    tokens: listTokens(db),
  }));
  app.post('/api/mcp/tokens', { preHandler: requireLoopback }, async (req) => {
    const b = z.object({ name: z.string().trim().min(1).max(80), scope: z.enum(['read', 'write']).default('write') }).parse(req.body);
    return createToken(db, b.name, b.scope);
  });
  app.delete('/api/mcp/tokens/:id', { preHandler: requireLoopback }, async (req) => revokeToken(db, (req.params as Q).id!));

  // DIAGNOSTICS -----------------------------------------------------------------------------------
  app.get('/api/diagnostics', async () => {
    const count = (t: string) => (db.sql.prepare(`SELECT count(*) n FROM "${t}"`).get() as { n: number }).n;
    const pageCount = db.sql.pragma('page_count', { simple: true }) as number;
    const pageSize = db.sql.pragma('page_size', { simple: true }) as number;
    return {
      version: pkg.version, node: process.version, schema_version: schemaVersion(db.sql), db_file: cfg.dbFile, db_bytes: pageCount * pageSize,
      data_dir: cfg.dataDir, rss_bytes: process.memoryUsage().rss,
      counts: Object.fromEntries(['weight_observation', 'meal', 'meal_item', 'food', 'food_alias', 'symptom_observation', 'bowel_movement', 'activity_observation', 'note', 'raw_input', 'audit_event'].map((t) => [t, count(t)])),
      intelligence: { level0: 'deterministic (active)', level1_local_model: 'not configured', level2_cloud: 'not configured' },
    };
  });

  // WEB APP ---------------------------------------------------------------------------------------
  if (existsSync(cfg.webDist)) {
    app.register(fastifyStatic, { root: cfg.webDist, wildcard: false });
    app.setNotFoundHandler((req, reply) => {
      if (req.url.startsWith('/api/')) return reply.code(404).send({ error: 'not found' });
      return reply.type('text/html').sendFile('index.html');
    });
  }
  return app;
}
