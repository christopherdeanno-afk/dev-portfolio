import path from 'node:path';
import type { FastifyPluginAsyncZod } from 'fastify-type-provider-zod';
import { z } from 'zod';
import { newId, slugify, type DocumentType } from '@inkwell/shared';
import { parseFrontMatter, serializeFrontMatter } from '../../model/frontmatter.js';
import { classifyPath } from '../../model/classify.js';
import type { AppState } from '../state.js';

const ActorSchema = z.enum(['human', 'ai']);

export const documentRoutes: FastifyPluginAsyncZod = async (app) => {
  const state = (app as unknown as { state: AppState }).state;

  /** Directory tree (one level) for the navigator. */
  app.get('/tree', { schema: { querystring: z.object({ path: z.string().default('') }) } }, async (req) => {
    const ctx = state.requireProject();
    const entries = (await ctx.fs.exists(req.query.path)) ? await ctx.fs.readdir(req.query.path) : [];
    const docs = new Map(ctx.scan.documents.map((d) => [d.path, d]));
    return {
      path: ctx.fs.normalize(req.query.path),
      entries: entries
        .filter((e) => !ctx.fs.isIgnored(e.path))
        .map((e) => {
          const d = docs.get(e.path);
          return {
            name: path.posix.basename(e.path),
            path: e.path,
            kind: e.kind,
            size: e.size,
            doc: d ? { id: d.id, type: d.type, title: d.title, tier: d.tier, wordCount: d.wordCount, status: d.status ?? null } : null,
          };
        }),
    };
  });

  app.get('/documents', { schema: { querystring: z.object({ path: z.string() }) } }, async (req) => {
    const ctx = state.requireProject();
    const { text, revision } = await ctx.fs.readText(req.query.path);
    const rec = ctx.scan.documents.find((d) => d.path === ctx.fs.normalize(req.query.path));
    // eslint-disable-next-line @typescript-eslint/no-unused-vars
    const record = rec ? (({ mtimeNs, ...rest }) => rest)(rec) : null;
    return { path: ctx.fs.normalize(req.query.path), text, revision, record };
  });

  app.put(
    '/documents',
    {
      schema: {
        body: z.object({
          path: z.string(),
          text: z.string(),
          baseRevision: z.string().nullable().optional(),
          immediate: z.boolean().optional(),
          actor: ActorSchema.optional(),
        }),
      },
    },
    async (req) => {
      const ctx = state.requireProject();
      const { path: p, text, baseRevision, immediate, actor } = req.body;
      try {
        const r = await ctx.saveText(p, text, {
          ...(baseRevision !== undefined ? { baseRevision } : {}),
          ...(immediate !== undefined ? { immediate } : {}),
          ...(actor ? { actor } : {}),
        });
        return { path: r.path, revision: r.revision };
      } catch (err) {
        // Enrich conflict with current content so the client can 3-way merge.
        if ((err as { code?: string }).code === 'REVISION_CONFLICT') {
          const cur = await ctx.fs.readText(p).catch(() => null);
          throw Object.assign(err as Error, { currentText: cur?.text ?? null });
        }
        throw err;
      }
    },
  );

  /** Patch front matter keys (null removes). Body untouched. */
  app.patch('/documents/frontmatter', { schema: { body: z.object({ path: z.string(), patch: z.record(z.string(), z.unknown()), baseRevision: z.string().optional() }) } }, async (req) => {
    const ctx = state.requireProject();
    const norm = ctx.fs.normalize(req.body.path);
    const { text, revision } = await ctx.fs.readText(norm);
    if (req.body.baseRevision && req.body.baseRevision !== revision) throw Object.assign(new Error('Document changed; reload and retry'), { statusCode: 409 });
    const parsed = parseFrontMatter(text);
    const fm = { ...parsed.data };
    for (const [k, v] of Object.entries(req.body.patch)) {
      if (k === 'id' || k === 'type') continue;
      if (v === null) delete fm[k];
      else fm[k] = v;
    }
    const r = await ctx.saveText(norm, serializeFrontMatter(fm, parsed.body), { baseRevision: revision, immediate: true, meta: { summary: `metadata: ${norm} (${Object.keys(req.body.patch).join(', ')})` } });
    await ctx.rescan();
    state.emitEvent('project.changed', { reason: 'frontmatter', path: norm });
    return { path: r.path, revision: r.revision, frontMatter: fm };
  });

  app.post(
    '/files',
    {
      schema: {
        body: z.object({
          /** Directory to create in. */
          dir: z.string(),
          title: z.string().min(1),
          kind: z.enum(['document', 'folder']).default('document'),
          type: z.string().optional(),
          body: z.string().optional(),
          frontMatter: z.record(z.string(), z.unknown()).optional(),
        }),
      },
    },
    async (req) => {
      const ctx = state.requireProject();
      const dir = ctx.fs.normalize(req.body.dir);
      if (req.body.kind === 'folder') {
        const p = dir ? `${dir}/${slugify(req.body.title)}` : slugify(req.body.title);
        await ctx.fs.mkdir(p);
        return { path: p, revision: null };
      }
      let rel = `${dir ? dir + '/' : ''}${slugify(req.body.title)}.md`;
      let n = 2;
      while (await ctx.fs.exists(rel)) rel = `${dir ? dir + '/' : ''}${slugify(req.body.title)}-${n++}.md`;
      const implied = classifyPath(rel).impliedType ?? 'custom';
      const type = (req.body.type as DocumentType | undefined) ?? implied;
      const fm: Record<string, unknown> = {
        id: newId(idKind(type)),
        type,
        title: req.body.title,
        created: new Date().toISOString(),
        ...(req.body.frontMatter ?? {}),
      };
      const text = serializeFrontMatter(fm, req.body.body ?? '');
      const r = await ctx.saveText(rel, text, { baseRevision: null, immediate: true });
      return { path: r.path, revision: r.revision };
    },
  );

  app.post('/files/move', { schema: { body: z.object({ from: z.string(), to: z.string() }) } }, async (req) => {
    const ctx = state.requireProject();
    await ctx.move(req.body.from, req.body.to);
    return { ok: true };
  });

  app.post('/files/trash', { schema: { body: z.object({ path: z.string() }) } }, async (req) => {
    const ctx = state.requireProject();
    await ctx.trash(req.body.path);
    return { ok: true };
  });

  app.get('/trash', async () => ({ entries: await state.requireProject().fs.listTrash() }));

  app.post('/trash/restore', { schema: { body: z.object({ trashPath: z.string(), to: z.string().optional() }) } }, async (req) => {
    const ctx = state.requireProject();
    const dest = await ctx.fs.restoreFromTrash(req.body.trashPath, req.body.to);
    await ctx.commitSafe('all', { actor: 'human', op: 'restore', summary: `restore: ${dest}` });
    await ctx.rescan();
    return { path: dest };
  });

  app.post('/project/rescan', async () => {
    const ctx = state.requireProject();
    await ctx.reconciler.reconcile('all');
    const scan = await ctx.rescan();
    return { documents: scan.documents.length, warnings: scan.warnings, repaired: scan.repaired };
  });
};

function idKind(type: DocumentType) {
  const map: Record<string, Parameters<typeof newId>[0]> = {
    chapter: 'chapter',
    character: 'character',
    location: 'location',
    technology: 'technology',
    world: 'world',
    faction: 'faction',
    event: 'event',
    decision: 'decision',
    note: 'note',
    research: 'research',
    scratch: 'scratch',
    inbox: 'inbox',
    outline: 'outline',
    conversation: 'conversation',
    instructions: 'instructions',
  };
  return map[type] ?? 'custom';
}
