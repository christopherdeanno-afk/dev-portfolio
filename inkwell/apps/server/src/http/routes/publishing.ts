import fs from 'node:fs/promises';
import path from 'node:path';
import type { FastifyPluginAsyncZod } from 'fastify-type-provider-zod';
import { z } from 'zod';
import { newId } from '@inkwell/shared';
import { compileBook } from '../../publishing/compile.js';
import { DEFAULT_PRESETS, exportBook, listPresets, PresetSchema, savePreset, type ExportResult } from '../../publishing/export.js';
import type { AppState } from '../state.js';

interface ExportJob {
  id: string;
  preset: string;
  state: 'running' | 'done' | 'failed';
  progress: string;
  started: string;
  result?: ExportResult;
  error?: string;
}

export const publishingRoutes: FastifyPluginAsyncZod = async (app) => {
  const state = (app as unknown as { state: AppState }).state;
  const jobs = new Map<string, ExportJob>();

  app.get('/publishing/presets', async () => {
    const ctx = state.requireProject();
    const saved = await listPresets(ctx);
    return { presets: saved, defaults: DEFAULT_PRESETS, formats: availableFormats(state) };
  });

  app.put('/publishing/presets', { schema: { body: PresetSchema } }, async (req) => {
    const p = await savePreset(state.requireProject(), req.body);
    await state.requireProject().rescan();
    return { preset: p };
  });

  app.post('/publishing/preview', { schema: { body: z.object({ book: z.string().optional(), manuscript: z.string().optional(), chapters: z.array(z.string()).optional() }) } }, async (req) => {
    const ctx = state.requireProject();
    const b = await compileBook(ctx, { ...(req.body.book ? { bookId: req.body.book } : {}), manuscriptId: req.body.manuscript ?? 'current', ...(req.body.chapters ? { chapterIds: req.body.chapters } : {}) });
    return { title: b.title, author: b.author ?? null, words: b.words, chapters: b.chapters.map((c) => ({ id: c.id, number: c.number ?? null, title: c.title, words: c.words })), hasFrontMatter: !!b.frontMatter, hasBackMatter: !!b.backMatter };
  });

  /** Start an export; poll GET /publishing/jobs/:id or listen to publishing.job events. */
  app.post('/publishing/export', { schema: { body: PresetSchema } }, async (req) => {
    const ctx = state.requireProject();
    const preset = req.body;
    const job: ExportJob = { id: newId('job'), preset: preset.name, state: 'running', progress: 'Starting…', started: new Date().toISOString() };
    jobs.set(job.id, job);
    const emit = () => state.emitEvent('publishing.job', job);
    emit();
    void (async () => {
      try {
        job.result = await exportBook(ctx, state.tools, preset, (m) => {
          job.progress = m;
          emit();
        });
        job.state = 'done';
        job.progress = 'Done';
      } catch (err) {
        job.state = 'failed';
        job.error = (err as Error).message.replace(/\/home\/[^\s"']+/g, '<project>');
        state.log.warn({ err, preset: preset.name }, 'export failed');
      }
      emit();
    })();
    return { job };
  });

  app.get('/publishing/jobs/:id', { schema: { params: z.object({ id: z.string() }) } }, async (req, reply) => {
    const j = jobs.get(req.params.id);
    if (!j) return reply.code(404).send({ error: 'NOT_FOUND', message: 'No such job' });
    return { job: j };
  });

  app.get('/publishing/outputs', async () => {
    const ctx = state.requireProject();
    const out: { path: string; size: number; mtime: string; preset: string }[] = [];
    if (!(await ctx.fs.exists('exports'))) return { outputs: out };
    for (const dir of await ctx.fs.readdir('exports')) {
      if (dir.kind !== 'dir') continue;
      for (const f of await ctx.fs.readdir(dir.path)) {
        if (f.kind !== 'file') continue;
        out.push({ path: f.path, size: f.size, mtime: new Date(Number(f.mtimeNs / 1_000_000n)).toISOString(), preset: path.posix.basename(dir.path) });
      }
    }
    return { outputs: out.sort((a, b) => b.mtime.localeCompare(a.mtime)) };
  });

  /** Download an export file (exports/ only). */
  app.get('/publishing/download', { schema: { querystring: z.object({ path: z.string() }) } }, async (req, reply) => {
    const ctx = state.requireProject();
    const norm = ctx.fs.normalize(req.query.path);
    if (!norm.startsWith('exports/')) return reply.code(400).send({ error: 'BAD_PATH', message: 'Only exports can be downloaded' });
    const abs = await ctx.fs.resolve(norm);
    const buf = await fs.readFile(abs);
    const ext = path.extname(norm).toLowerCase();
    const type: Record<string, string> = { '.pdf': 'application/pdf', '.epub': 'application/epub+zip', '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', '.odt': 'application/vnd.oasis.opendocument.text', '.html': 'text/html', '.md': 'text/markdown', '.txt': 'text/plain', '.mobi': 'application/x-mobipocket-ebook', '.azw3': 'application/vnd.amazon.ebook' };
    return reply.header('content-disposition', `attachment; filename="${path.basename(norm)}"`).type(type[ext] ?? 'application/octet-stream').send(buf);
  });
};

function availableFormats(state: AppState): Record<string, { available: boolean; needs?: string }> {
  const t = state.tools;
  const pandoc = !!t.bin('pandoc');
  return {
    markdown: { available: true },
    txt: { available: true },
    html: { available: pandoc, ...(pandoc ? {} : { needs: 'pandoc' }) },
    docx: { available: pandoc, ...(pandoc ? {} : { needs: 'pandoc' }) },
    odt: { available: pandoc, ...(pandoc ? {} : { needs: 'pandoc' }) },
    pdf: { available: pandoc && (!!t.bin('xelatex') || !!t.bin('lualatex') || !!t.bin('libreoffice')), ...(pandoc && (t.bin('xelatex') || t.bin('lualatex') || t.bin('libreoffice')) ? {} : { needs: 'pandoc + texlive-xetex (or LibreOffice)' }) },
    epub: { available: pandoc, ...(pandoc ? {} : { needs: 'pandoc' }) },
    mobi: { available: pandoc && !!t.bin('calibre'), ...(pandoc && t.bin('calibre') ? {} : { needs: 'pandoc + calibre' }) },
    azw3: { available: pandoc && !!t.bin('calibre'), ...(pandoc && t.bin('calibre') ? {} : { needs: 'pandoc + calibre' }) },
  };
}
