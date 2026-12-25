import path from 'node:path';
import type { FastifyPluginAsyncZod } from 'fastify-type-provider-zod';
import { z } from 'zod';
import { newId } from '@inkwell/shared';
import { expandHome } from '../../config/xdg.js';
import { heuristicClassify, llmClassify, prettyTitle, ROLES, type Classification } from '../../import/classify.js';
import { cleanupDiscovery, discover, type Discovery } from '../../import/discover.js';
import { executePlan } from '../../import/execute.js';
import { buildPlan, type ImportPlan, type PlannedDoc } from '../../import/plan.js';
import { ProjectModel } from '../../model/project.js';
import type { AppState } from '../state.js';

interface Session {
  discovery: Discovery;
  classifications: Map<string, Classification>;
  plan: ImportPlan;
  createdAt: number;
}

const FORBIDDEN = ['/proc', '/sys', '/dev', '/run', '/boot', '/etc'];

export const importRoutes: FastifyPluginAsyncZod = async (app) => {
  const state = (app as unknown as { state: AppState }).state;
  const sessions = new Map<string, Session>();
  const tools = () => state.tools;

  // expire sessions after an hour
  setInterval(() => {
    const cutoff = Date.now() - 3_600_000;
    for (const [id, s] of sessions) if (s.createdAt < cutoff) (sessions.delete(id), void cleanupDiscovery(s.discovery));
  }, 300_000).unref();

  /** Analyze a source directory (read-only) and return a proposed plan. */
  app.post('/import/analyze', { schema: { body: z.object({ source: z.string(), defaultBook: z.string().optional(), useAi: z.boolean().default(true) }) } }, async (req) => {
    const src = path.resolve(expandHome(req.body.source));
    if (FORBIDDEN.some((f) => src === f || src.startsWith(f + '/'))) throw Object.assign(new Error('Not importable'), { statusCode: 400 });
    if (await ProjectModel.isProject(src)) throw Object.assign(new Error('That is already an Inkwell project — use Open instead.'), { statusCode: 400 });
    await tools().discover();
    state.emitEvent('import.progress', { phase: 'discover', message: 'Reading files…' });
    const discovery = await discover(src, tools(), state.log, (m) => state.emitEvent('import.progress', { phase: 'discover', message: m }));
    const classifications = new Map(discovery.items.map((i) => [i.id, heuristicClassify(i, discovery.items)]));
    if (req.body.useAi) {
      const client = await state.openai.get();
      if (client) {
        state.emitEvent('import.progress', { phase: 'classify', message: 'Asking the AI about unclear files…' });
        await llmClassify(client, state.config.ai.models.fast, discovery.items, classifications).catch(() => {});
      }
    }
    const planId = newId('import');
    const defaultBook = req.body.defaultBook?.trim() || guessBook(discovery) || prettyTitle(path.basename(src));
    const plan = buildPlan(discovery, classifications, { defaultBook, planId });
    sessions.set(planId, { discovery, classifications, plan, createdAt: Date.now() });
    return { plan: publicPlan(plan), suggestedTitle: prettyTitle(path.basename(src)), tools: tools().list().map((t) => ({ id: t.id, ok: !!t.detected })) };
  });

  /** Update items (role/dest/include/title) and re-derive dependent fields. */
  app.put(
    '/import/plan/:id',
    {
      schema: {
        params: z.object({ id: z.string() }),
        body: z.object({
          defaultBook: z.string().optional(),
          items: z.array(z.object({ sourceId: z.string(), role: z.enum(ROLES).optional(), include: z.boolean().optional(), book: z.string().optional(), title: z.string().optional(), splitLevel: z.number().int().min(1).max(4).nullable().optional() })).optional(),
          docs: z.array(z.object({ id: z.string(), dest: z.string().optional(), include: z.boolean().optional(), title: z.string().optional() })).optional(),
        }),
      },
    },
    async (req, reply) => {
      const s = sessions.get(req.params.id);
      if (!s) return reply.code(404).send({ error: 'NOT_FOUND', message: 'Import session expired; analyze again.' });
      for (const it of req.body.items ?? []) {
        const c = s.classifications.get(it.sourceId);
        if (!c) continue;
        if (it.role) (c.role = it.role), (c.confidence = 1), (c.reason = 'set by author');
        if (it.book !== undefined) c.book = it.book || undefined;
        if (it.title !== undefined) c.title = it.title || undefined;
        if (it.splitLevel !== undefined) c.splitLevel = it.splitLevel ?? undefined;
        if (it.include === false) (c.role = 'ignore'), (c.reason = 'excluded by author');
      }
      const defaultBook = req.body.defaultBook?.trim() || s.plan.books[0]?.title || 'Untitled';
      const prevDocs = new Map(s.plan.docs.map((d) => [d.id, d]));
      s.plan = buildPlan(s.discovery, s.classifications, { defaultBook, planId: s.plan.id });
      // carry over per-doc overrides by (sourceId + dest) identity where possible
      for (const d of s.plan.docs) {
        const prev = [...prevDocs.values()].find((p) => p.sourceId === d.sourceId && (p.splitFrom?.heading ?? '') === (d.splitFrom?.heading ?? ''));
        if (prev && prev.include !== d.include && prev.role === d.role) d.include = prev.include;
      }
      for (const o of req.body.docs ?? []) {
        const d = s.plan.docs.find((x) => x.id === o.id);
        if (!d) continue;
        if (o.dest !== undefined && o.dest) d.dest = state.project ? o.dest.replace(/^\/+/, '') : o.dest.replace(/^\/+/, '');
        if (o.include !== undefined) d.include = o.include;
        if (o.title !== undefined && o.title) d.title = o.title;
      }
      return { plan: publicPlan(s.plan) };
    },
  );

  app.get('/import/plan/:id/preview', { schema: { params: z.object({ id: z.string() }), querystring: z.object({ doc: z.string() }) } }, async (req, reply) => {
    const s = sessions.get(req.params.id);
    const d = s?.plan.docs.find((x) => x.id === req.query.doc);
    if (!s || !d) return reply.code(404).send({ error: 'NOT_FOUND', message: 'No such item' });
    return { id: d.id, title: d.title, dest: d.dest, body: (d.body ?? '').slice(0, 20_000), frontMatter: d.frontMatter };
  });

  /** Execute: into a new project or the open one. Emits import.progress events. */
  app.post(
    '/import/plan/:id/execute',
    {
      schema: {
        params: z.object({ id: z.string() }),
        body: z.union([z.object({ mode: z.literal('new'), title: z.string().min(1), author: z.string().optional(), location: z.string().optional() }), z.object({ mode: z.literal('into') })]),
      },
    },
    async (req, reply) => {
      const s = sessions.get(req.params.id);
      if (!s) return reply.code(404).send({ error: 'NOT_FOUND', message: 'Import session expired; analyze again.' });
      const onProgress = (done: number, total: number, msg: string) => state.emitEvent('import.progress', { phase: 'write', done, total, message: msg });
      let result;
      if (req.body.mode === 'new') {
        const parent = expandHome(req.body.location ?? state.config.projects.defaultRoot);
        const root = path.join(parent, req.body.title.replace(/[/\\\0]/g, '-').trim());
        result = await executePlan({ plan: s.plan, newProject: { root, title: req.body.title, ...(req.body.author ? { author: req.body.author } : {}) }, onProgress });
        await state.openProject(root);
      } else {
        const ctx = state.requireProject();
        result = await executePlan({ plan: s.plan, into: ctx, onProgress });
      }
      await cleanupDiscovery(s.discovery);
      sessions.delete(req.params.id);
      state.emitEvent('import.progress', { phase: 'done', message: `Imported ${result.written} files` });
      return result;
    },
  );

  app.delete('/import/plan/:id', { schema: { params: z.object({ id: z.string() }) } }, async (req) => {
    const s = sessions.get(req.params.id);
    if (s) {
      await cleanupDiscovery(s.discovery);
      sessions.delete(req.params.id);
    }
    return { ok: true };
  });
};

/** Book title guess: the source folder itself, unless it is a generic container name. */
function guessBook(d: Discovery): string | undefined {
  const name = path.basename(d.root);
  if (/^(chapters?|manuscript|drafts?|novel|writing|docs?|story|stories|projects?)$/i.test(name)) return undefined;
  return prettyTitle(name).replace(/\b(Story|Novel|Project|Draft)$/i, '').trim() || undefined;
}

/** Strip bodies for the wire; the UI previews on demand. */
function publicPlan(p: ImportPlan) {
  return { ...p, docs: p.docs.map(({ body, copyFrom, ...rest }: PlannedDoc) => ({ ...rest, words: body ? (body.match(/[\p{L}\p{N}'’-]+/gu) ?? []).length : 0, binary: !!copyFrom })) };
}
