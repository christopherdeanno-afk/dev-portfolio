import type { FastifyPluginAsyncZod } from 'fastify-type-provider-zod';
import { z } from 'zod';
import { MANUSCRIPT_MANIFEST_FILE, BOOK_MANIFEST_FILE, newId, slugify } from '@inkwell/shared';
import type { AppState } from '../state.js';

export const manuscriptRoutes: FastifyPluginAsyncZod = async (app) => {
  const state = (app as unknown as { state: AppState }).state;

  app.post(
    '/chapters',
    {
      schema: {
        body: z.object({
          manuscriptPath: z.string(),
          title: z.string().min(1),
          number: z.number().int().nonnegative().optional(),
          body: z.string().optional(),
          insertAfterId: z.string().optional(),
        }),
      },
    },
    async (req) => {
      const ctx = state.requireProject();
      const ms = ctx.fs.normalize(req.body.manuscriptPath);
      const r = await ctx.model.createChapter(ms, {
        title: req.body.title,
        ...(req.body.number !== undefined ? { number: req.body.number } : {}),
        ...(req.body.body !== undefined ? { body: req.body.body } : {}),
        ...(req.body.insertAfterId ? { insertAfterId: req.body.insertAfterId } : {}),
      });
      ctx.reconciler.expect(r.path, r.revision);
      ctx.reconciler.expect(`${ms}/${MANUSCRIPT_MANIFEST_FILE}`, (await ctx.fs.revision(`${ms}/${MANUSCRIPT_MANIFEST_FILE}`)) ?? '');
      await ctx.commitSafe([r.path, `${ms}/${MANUSCRIPT_MANIFEST_FILE}`], { actor: 'human', op: 'create', summary: `create chapter: ${req.body.title}` });
      await ctx.rescan();
      state.emitEvent('project.changed', { reason: 'chapter.created', path: r.path });
      return r;
    },
  );

  app.put('/manuscripts/order', { schema: { body: z.object({ manuscriptPath: z.string(), chapters: z.array(z.string()) }) } }, async (req) => {
    const ctx = state.requireProject();
    const ms = ctx.fs.normalize(req.body.manuscriptPath);
    const mm = await ctx.model.readManuscriptManifest(ms);
    const known = new Set(mm.chapters);
    const next = req.body.chapters.filter((id) => known.has(id));
    for (const id of mm.chapters) if (!next.includes(id)) next.push(id);
    mm.chapters = next;
    await ctx.model.writeManuscriptManifest(ms, mm);
    const mp = `${ms}/${MANUSCRIPT_MANIFEST_FILE}`;
    ctx.reconciler.expect(mp, (await ctx.fs.revision(mp)) ?? '');
    await ctx.commitSafe([mp], { actor: 'human', op: 'reorder', summary: `reorder chapters: ${mm.name}` });
    await ctx.rescan();
    state.emitEvent('project.changed', { reason: 'chapters.reordered', path: ms });
    return { chapters: mm.chapters };
  });

  app.post('/manuscripts/duplicate', { schema: { body: z.object({ bookPath: z.string(), fromManuscriptPath: z.string(), name: z.string().min(1), setCurrent: z.boolean().default(true) }) } }, async (req) => {
    const ctx = state.requireProject();
    await ctx.history.flush();
    const r = await ctx.model.duplicateManuscript(ctx.fs.normalize(req.body.bookPath), ctx.fs.normalize(req.body.fromManuscriptPath), req.body.name);
    if (req.body.setCurrent) await ctx.model.setCurrentManuscript(ctx.fs.normalize(req.body.bookPath), r.id);
    for (const f of await ctx.fs.walk(r.path)) ctx.reconciler.expect(f.path, (await ctx.fs.revision(f.path)) ?? '');
    const bp = `${ctx.fs.normalize(req.body.bookPath)}/${BOOK_MANIFEST_FILE}`;
    ctx.reconciler.expect(bp, (await ctx.fs.revision(bp)) ?? '');
    await ctx.commitSafe('all', { actor: 'human', op: 'duplicate-version', summary: `duplicate manuscript → ${req.body.name}` });
    await ctx.rescan();
    state.emitEvent('project.changed', { reason: 'manuscript.duplicated', path: r.path });
    return r;
  });

  app.post('/manuscripts/current', { schema: { body: z.object({ bookPath: z.string(), manuscriptId: z.string() }) } }, async (req) => {
    const ctx = state.requireProject();
    await ctx.model.setCurrentManuscript(ctx.fs.normalize(req.body.bookPath), req.body.manuscriptId);
    const bp = `${ctx.fs.normalize(req.body.bookPath)}/${BOOK_MANIFEST_FILE}`;
    ctx.reconciler.expect(bp, (await ctx.fs.revision(bp)) ?? '');
    await ctx.commitSafe([bp], { actor: 'human', op: 'save', summary: 'set current manuscript' });
    await ctx.rescan();
    state.emitEvent('project.changed', { reason: 'manuscript.current', path: req.body.bookPath });
    return { ok: true };
  });

  app.post('/books', { schema: { body: z.object({ title: z.string().min(1), setCurrent: z.boolean().default(false) }) } }, async (req) => {
    const ctx = state.requireProject();
    const slug = slugify(req.body.title);
    const bookPath = `books/${slug}`;
    if (await ctx.fs.exists(bookPath)) throw Object.assign(new Error('A book with that name exists'), { statusCode: 409 });
    const bookId = newId('book');
    const msId = newId('manuscript');
    const msPath = `${bookPath}/manuscripts/v1-first-draft`;
    await ctx.fs.mkdir(msPath);
    await ctx.fs.mkdir(`${bookPath}/outlines`);
    await ctx.model.writeBookManifest(bookPath, { id: bookId, title: req.body.title, order: ctx.scan.books.length + 1, status: 'drafting', currentManuscript: msId });
    await ctx.model.writeManuscriptManifest(msPath, { id: msId, name: 'v1 first draft', created: new Date().toISOString(), chapters: [] });
    if (req.body.setCurrent) {
      const m = ctx.manifest;
      m.currentBook = bookId;
      await ctx.model.writeProjectManifest(m);
    }
    for (const f of await ctx.fs.walk(bookPath)) ctx.reconciler.expect(f.path, (await ctx.fs.revision(f.path)) ?? '');
    await ctx.commitSafe('all', { actor: 'human', op: 'create', summary: `create book: ${req.body.title}` });
    await ctx.rescan();
    state.emitEvent('project.changed', { reason: 'book.created', path: bookPath });
    return { path: bookPath, id: bookId, manuscriptPath: msPath };
  });

  /** Rename a book (title/subtitle); the folder keeps its slug so ids and history are untouched. */
  app.patch('/books', { schema: { body: z.object({ bookPath: z.string(), title: z.string().min(1).max(200).optional(), subtitle: z.string().max(300).optional() }) } }, async (req) => {
    const ctx = state.requireProject();
    const bm = await ctx.model.readBookManifest(req.body.bookPath);
    if (req.body.title !== undefined) bm.title = req.body.title.trim();
    if (req.body.subtitle !== undefined) {
      if (req.body.subtitle.trim()) bm.subtitle = req.body.subtitle.trim();
      else delete bm.subtitle;
    }
    await ctx.model.writeBookManifest(req.body.bookPath, bm);
    const f = `${req.body.bookPath}/book.yaml`;
    ctx.reconciler.expect(f, (await ctx.fs.revision(f)) ?? '');
    await ctx.commitSafe([f], { actor: 'human', op: 'rename', summary: `rename book: ${bm.title}` });
    await ctx.rescan();
    state.emitEvent('project.changed', { reason: 'book.renamed', path: req.body.bookPath });
    return { manifest: bm };
  });

  /** Pair chapters across two versions for comparison. */
  app.get('/manuscripts/compare', { schema: { querystring: z.object({ a: z.string(), b: z.string() }) } }, async (req) => {
    const ctx = state.requireProject();
    const a = ctx.fs.normalize(req.query.a);
    const b = ctx.fs.normalize(req.query.b);
    const docs = ctx.scan.documents.filter((d) => d.type === 'chapter');
    const inA = docs.filter((d) => d.path.startsWith(a + '/'));
    const inB = docs.filter((d) => d.path.startsWith(b + '/'));
    const pairs: { a: string | null; b: string | null; title: string; reason: string }[] = [];
    const usedB = new Set<string>();
    for (const da of inA) {
      const byLineage = inB.find((db) => !usedB.has(db.path) && (db.frontMatter['derivedFrom'] === da.id || da.frontMatter['derivedFrom'] === db.id));
      const byNumber = da.number !== undefined ? inB.find((db) => !usedB.has(db.path) && db.number === da.number) : undefined;
      const byTitle = inB.find((db) => !usedB.has(db.path) && db.title.toLowerCase() === da.title.toLowerCase());
      const m = byLineage ?? byNumber ?? byTitle;
      if (m) usedB.add(m.path);
      pairs.push({ a: da.path, b: m?.path ?? null, title: da.title, reason: byLineage ? 'lineage' : byNumber ? 'number' : byTitle ? 'title' : 'unmatched' });
    }
    for (const db of inB) if (!usedB.has(db.path)) pairs.push({ a: null, b: db.path, title: db.title, reason: 'unmatched' });
    return { pairs };
  });
};
