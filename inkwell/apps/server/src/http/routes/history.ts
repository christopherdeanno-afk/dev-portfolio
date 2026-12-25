import type { FastifyPluginAsyncZod } from 'fastify-type-provider-zod';
import { z } from 'zod';
import type { AppState } from '../state.js';

export const historyRoutes: FastifyPluginAsyncZod = async (app) => {
  const state = (app as unknown as { state: AppState }).state;

  app.get('/history', { schema: { querystring: z.object({ path: z.string(), limit: z.coerce.number().int().max(500).default(100) }) } }, async (req) => {
    const ctx = state.requireProject();
    await ctx.history.flush();
    return { path: ctx.fs.normalize(req.query.path), revisions: await ctx.history.log(ctx.fs.normalize(req.query.path), req.query.limit) };
  });

  app.get('/history/project', { schema: { querystring: z.object({ limit: z.coerce.number().int().max(1000).default(200) }) } }, async (req) => {
    const ctx = state.requireProject();
    await ctx.history.flush();
    return { revisions: await ctx.history.projectLog(req.query.limit) };
  });

  app.get('/history/show', { schema: { querystring: z.object({ commit: z.string().regex(/^[0-9a-f]{7,40}$/), path: z.string() }) } }, async (req) => {
    const ctx = state.requireProject();
    const text = await ctx.history.show(req.query.commit, ctx.fs.normalize(req.query.path));
    return { commit: req.query.commit, path: req.query.path, text };
  });

  app.get(
    '/history/diff',
    { schema: { querystring: z.object({ a: z.string().regex(/^[0-9a-f]{7,40}$/), b: z.string().regex(/^[0-9a-f]{7,40}$/), path: z.string().optional() }) } },
    async (req) => {
      const ctx = state.requireProject();
      return { diff: await ctx.history.diff(req.query.a, req.query.b, req.query.path ? ctx.fs.normalize(req.query.path) : undefined) };
    },
  );

  /** Restore = a new save whose content is the old revision (history is never rewritten). */
  app.post(
    '/history/restore',
    { schema: { body: z.object({ commit: z.string().regex(/^[0-9a-f]{7,40}$/), path: z.string(), pathAtCommit: z.string().optional(), baseRevision: z.string().nullable().optional() }) } },
    async (req) => {
      const ctx = state.requireProject();
      const p = ctx.fs.normalize(req.body.path);
      const text = await ctx.history.show(req.body.commit, req.body.pathAtCommit ? ctx.fs.normalize(req.body.pathAtCommit) : p);
      const r = await ctx.saveText(p, text, {
        ...(req.body.baseRevision !== undefined ? { baseRevision: req.body.baseRevision } : {}),
        immediate: true,
        meta: { op: 'restore', summary: `restore: ${p} from ${req.body.commit.slice(0, 7)}` },
      });
      return { path: r.path, revision: r.revision };
    },
  );
};
