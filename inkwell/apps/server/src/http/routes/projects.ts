import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import type { FastifyPluginAsyncZod } from 'fastify-type-provider-zod';
import { z } from 'zod';
import { expandHome } from '../../config/xdg.js';
import { ProjectModel } from '../../model/project.js';
import type { AppState } from '../state.js';

const FORBIDDEN_ROOTS = ['/proc', '/sys', '/dev', '/run', '/boot'];

function projectSummary(state: AppState) {
  const ctx = state.requireProject();
  const scan = ctx.scan;
  const chapters = scan.documents.filter((d) => d.type === 'chapter');
  return {
    id: ctx.id,
    root: ctx.root,
    manifest: scan.manifest,
    books: scan.books.map((b) => ({
      slug: b.slug,
      path: b.path,
      manifest: b.manifest,
      manuscripts: b.manuscripts.map((m) => ({
        slug: m.slug,
        path: m.path,
        manifest: m.manifest,
        isCurrent: m.manifest.id === b.manifest.currentManuscript,
        chapters: m.chapterPaths.map((p) => {
          const d = chapters.find((c) => c.path === p)!;
          return { id: d.id, path: d.path, title: d.title, number: d.number ?? null, status: d.status ?? 'draft', wordCount: d.wordCount };
        }),
        wordCount: m.chapterPaths.reduce((a, p) => a + (chapters.find((c) => c.path === p)?.wordCount ?? 0), 0),
      })),
    })),
    documents: scan.documents.map((d) => ({
      id: d.id,
      path: d.path,
      type: d.type,
      section: d.section,
      subsection: d.subsection,
      title: d.title,
      status: d.status ?? null,
      tier: d.tier,
      bookId: d.bookId ?? null,
      manuscriptId: d.manuscriptId ?? null,
      isCurrentManuscript: d.isCurrentManuscript,
      number: d.number ?? null,
      wordCount: d.wordCount,
      revision: d.revision,
      warnings: d.warnings,
      frontMatter: d.frontMatter,
    })),
    assets: scan.assets.map((a) => ({ path: a.path, size: a.size })),
    warnings: scan.warnings,
    history: { location: ctx.history.opts.location },
  };
}

export const projectRoutes: FastifyPluginAsyncZod = async (app) => {
  const state = (app as unknown as { state: AppState }).state;

  app.get('/projects', async () => ({ projects: await state.registry.list(), current: state.project?.id ?? null }));

  app.get('/projects/current', async (_req, reply) => {
    if (!state.project) return reply.code(204).send();
    return projectSummary(state);
  });

  app.post(
    '/projects',
    {
      schema: {
        body: z.object({
          title: z.string().min(1),
          author: z.string().optional(),
          location: z.string().optional(),
          firstBookTitle: z.string().optional(),
        }),
      },
    },
    async (req) => {
      const { title, author, location, firstBookTitle } = req.body;
      const parent = expandHome(location ?? state.config.projects.defaultRoot);
      const root = path.join(parent, title.replace(/[/\\\0]/g, '-').trim());
      if (await ProjectModel.isProject(root)) throw Object.assign(new Error('A project already exists at that location'), { statusCode: 409 });
      await ProjectModel.create(root, { title, ...(author ? { author } : {}), ...(firstBookTitle ? { firstBookTitle } : {}) });
      await state.openProject(root);
      return projectSummary(state);
    },
  );

  app.post('/projects/open', { schema: { body: z.object({ id: z.string().optional(), path: z.string().optional() }) } }, async (req) => {
    let root = req.body.path ? expandHome(req.body.path) : undefined;
    if (!root && req.body.id) root = state.registry.get(req.body.id)?.path;
    if (!root) throw Object.assign(new Error('Provide a project path or id'), { statusCode: 400 });
    if (!(await ProjectModel.isProject(root))) {
      throw Object.assign(new Error('That directory is not an Inkwell project (use Import for foreign material)'), { statusCode: 400 });
    }
    await state.openProject(path.resolve(root));
    return projectSummary(state);
  });

  /** Rename the open project / change author. The folder name is left alone (it is just a location). */
  app.patch('/projects/current', { schema: { body: z.object({ title: z.string().min(1).max(200).optional(), author: z.string().max(200).optional() }) } }, async (req) => {
    const ctx = state.requireProject();
    const m = ctx.manifest;
    if (req.body.title !== undefined) m.title = req.body.title.trim();
    if (req.body.author !== undefined) {
      if (req.body.author.trim()) m.author = req.body.author.trim();
      else delete m.author;
    }
    await ctx.model.writeProjectManifest(m);
    ctx.reconciler.expect('inkwell.yaml', (await ctx.fs.revision('inkwell.yaml')) ?? '');
    await ctx.commitSafe(['inkwell.yaml'], { actor: 'human', op: 'rename', summary: `rename project: ${m.title}` });
    await ctx.rescan();
    await state.registry.touch(ctx.id, { title: m.title, ...(m.author ? { author: m.author } : {}) });
    state.emitEvent('project.changed', { reason: 'renamed' });
    return { manifest: m };
  });

  app.post('/projects/close', async () => {
    await state.closeProject();
    return { ok: true };
  });

  app.post('/projects/:id/relocate', { schema: { params: z.object({ id: z.string() }), body: z.object({ path: z.string() }) } }, async (req, reply) => {
    const ok = await state.registry.relocate(req.params.id, expandHome(req.body.path));
    if (!ok) return reply.code(400).send({ error: 'RELOCATE_FAILED', message: 'That directory does not contain this project' });
    return { ok: true };
  });

  app.delete('/projects/:id', { schema: { params: z.object({ id: z.string() }) } }, async (req) => {
    // Forget only; never deletes files.
    if (state.project?.id === req.params.id) await state.closeProject();
    await state.registry.remove(req.params.id);
    return { ok: true };
  });

  /** Directory browser for Open/New dialogs: lists directories only. */
  app.get('/fs/dirs', { schema: { querystring: z.object({ path: z.string().optional() }) } }, async (req) => {
    const target = path.resolve(expandHome(req.query.path ?? os.homedir()));
    if (FORBIDDEN_ROOTS.some((r) => target === r || target.startsWith(r + '/'))) {
      throw Object.assign(new Error('Not browsable'), { statusCode: 400 });
    }
    const entries = await fs.readdir(target, { withFileTypes: true });
    const dirs: { name: string; path: string; isProject: boolean }[] = [];
    for (const e of entries) {
      if (!e.isDirectory() || e.name.startsWith('.')) continue;
      const p = path.join(target, e.name);
      dirs.push({ name: e.name, path: p, isProject: await ProjectModel.isProject(p) });
    }
    dirs.sort((a, b) => a.name.localeCompare(b.name));
    return { path: target, parent: path.dirname(target) === target ? null : path.dirname(target), isProject: await ProjectModel.isProject(target), dirs };
  });
};
