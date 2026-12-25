import path from 'node:path';
import fs from 'node:fs/promises';
import Fastify, { type FastifyInstance } from 'fastify';
import fastifyStatic from '@fastify/static';
import { fastifySSE } from '@fastify/sse';
import { serializerCompiler, validatorCompiler, type ZodTypeProvider } from 'fastify-type-provider-zod';
import type { Logger } from 'pino';
import { RevisionConflictError } from '../fs/atomic.js';
import { NotFoundError, PathViolationError } from '../fs/projectfs.js';
import { AppState, NoProjectError } from './state.js';
import { projectRoutes } from './routes/projects.js';
import { documentRoutes } from './routes/documents.js';
import { historyRoutes } from './routes/history.js';
import { manuscriptRoutes } from './routes/manuscripts.js';
import { conversationRoutes } from './routes/conversations.js';
import { eventRoutes } from './routes/events.js';
import { configRoutes } from './routes/config.js';
import { searchRoutes } from './routes/search.js';
import { aiRoutes } from './routes/ai.js';
import { importRoutes } from './routes/import.js';
import { publishingRoutes } from './routes/publishing.js';

export type App = FastifyInstance & { state: AppState };

export interface BuildOptions {
  state: AppState;
  log: Logger;
  /** Directory of the built web UI (served statically) — optional in dev. */
  webDist?: string;
  /** Extra allowed origins (e.g. Vite dev server). */
  allowedOrigins?: string[];
}

export async function buildApp(opts: BuildOptions): Promise<App> {
  const app = Fastify({
    loggerInstance: opts.log.child({ component: 'http' }),
    bodyLimit: 64 * 1024 * 1024, // large chapters and imports
    trustProxy: false,
  }).withTypeProvider<ZodTypeProvider>();
  app.setValidatorCompiler(validatorCompiler);
  app.setSerializerCompiler(serializerCompiler);
  app.decorate('state', opts.state);
  // Scan records carry BigInt mtimes; never let one of them 500 a response.
  app.setReplySerializer((payload) => JSON.stringify(payload, (_k, v) => (typeof v === 'bigint' ? v.toString() : v)));

  // ---- origin guard: only the served UI (or a client sending our header) may call the API ----
  const allowed = new Set<string>(opts.allowedOrigins ?? []);
  app.addHook('onRequest', async (req, reply) => {
    if (!req.url.startsWith('/api/')) return;
    const host = req.headers.host ?? '';
    allowed.add(`http://${host}`);
    const origin = req.headers.origin;
    const fetchSite = req.headers['sec-fetch-site'];
    const clientHeader = req.headers['x-inkwell-client'];
    const ok =
      clientHeader === '1' ||
      (origin ? allowed.has(origin) : req.method === 'GET' && (fetchSite === undefined || fetchSite === 'same-origin' || fetchSite === 'none'));
    if (!ok) {
      opts.log.warn({ origin, method: req.method, url: req.url }, 'blocked cross-origin request');
      return reply.code(403).send({ error: 'FORBIDDEN', message: 'Cross-origin requests are not allowed' });
    }
  });

  app.setErrorHandler((err, _req, reply) => {
    // SSE/streamed responses have already written headers — there is nothing to send a JSON error on.
    // Trying anyway produced FST_ERR_SSE_CONNECTION_CLOSED → double-send → process crash.
    if (reply.raw.headersSent || reply.sent) {
      if (err instanceof Error) opts.log.error({ err }, 'error after response headers sent');
      reply.raw.destroy();
      return;
    }
    if (err instanceof RevisionConflictError) {
      return reply.code(409).send({
        error: 'REVISION_CONFLICT',
        message: err.message,
        current: err.current,
        expected: err.expected,
        currentText: (err as unknown as { currentText?: string | null }).currentText ?? null,
      });
    }
    if (err instanceof PathViolationError) return reply.code(400).send({ error: 'PATH_VIOLATION', message: err.message });
    if (err instanceof NotFoundError) return reply.code(404).send({ error: 'NOT_FOUND', message: err.message });
    if (err instanceof NoProjectError) return reply.code(409).send({ error: 'NO_PROJECT', message: err.message });
    const e = err as { validation?: unknown; statusCode?: number; message?: string };
    if (e.validation) return reply.code(400).send({ error: 'VALIDATION', message: e.message ?? 'Invalid request' });
    const status = e.statusCode ?? 500;
    if (status >= 500) opts.log.error({ err }, 'unhandled error');
    return reply.code(status).send({ error: 'INTERNAL', message: status >= 500 ? 'Internal error' : (e.message ?? 'Error') });
  });

  await app.register(fastifySSE, { heartbeatInterval: 15_000 });

  await app.register(configRoutes, { prefix: '/api' });
  await app.register(projectRoutes, { prefix: '/api' });
  await app.register(documentRoutes, { prefix: '/api' });
  await app.register(historyRoutes, { prefix: '/api' });
  await app.register(manuscriptRoutes, { prefix: '/api' });
  await app.register(conversationRoutes, { prefix: '/api' });
  await app.register(eventRoutes, { prefix: '/api' });
  await app.register(searchRoutes, { prefix: '/api' });
  await app.register(aiRoutes, { prefix: '/api' });
  await app.register(importRoutes, { prefix: '/api' });
  await app.register(publishingRoutes, { prefix: '/api' });

  const buildId = async () => {
    if (!opts.webDist) return null;
    try {
      const html = await fs.readFile(path.join(opts.webDist, 'index.html'), 'utf8');
      return /name="inkwell-build" content="([^"]+)"/.exec(html)?.[1] ?? null;
    } catch {
      return null;
    }
  };
  app.get('/api/health', async () => ({ ok: true, project: opts.state.project?.id ?? null, build: await buildId() }));

  if (opts.webDist) {
    const index = path.join(opts.webDist, 'index.html');
    try {
      await fs.access(index);
      // wildcard: true resolves files at request time, so a rebuilt UI is served without restarting the server.
      await app.register(fastifyStatic, { root: opts.webDist, wildcard: true, cacheControl: true, maxAge: '1y', immutable: true, index: false, serve: true });
      app.get('/', async (_req, reply) => reply.type('text/html').header('cache-control', 'no-store').send(await fs.readFile(index)));
      app.setNotFoundHandler(async (req, reply) => {
        if (req.url.startsWith('/api/')) return reply.code(404).send({ error: 'NOT_FOUND', message: 'No such route' });
        if (req.url.startsWith('/assets/')) return reply.code(404).send('asset not found');
        return reply.type('text/html').header('cache-control', 'no-store').send(await fs.readFile(index));
      });
    } catch {
      opts.log.warn({ webDist: opts.webDist }, 'web UI build not found; API only');
    }
  }

  return app as unknown as App;
}
