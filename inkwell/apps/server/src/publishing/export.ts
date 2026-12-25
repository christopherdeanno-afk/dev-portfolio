import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import YAML from 'yaml';
import { z } from 'zod';
import { newId, slugify } from '@inkwell/shared';
import type { ProjectContext } from '../project/context.js';
import { run, type ToolRegistry } from '../tools/adapters.js';
import { compileBook, type CompileOptions } from './compile.js';

export const FORMATS = ['markdown', 'txt', 'html', 'docx', 'odt', 'pdf', 'epub', 'mobi', 'azw3'] as const;
export type Format = (typeof FORMATS)[number];

export const PresetSchema = z.object({
  id: z.string().optional(),
  name: z.string().min(1),
  format: z.enum(FORMATS),
  book: z.string().optional(),
  manuscript: z.string().default('current'),
  chapters: z.union([z.literal('all'), z.array(z.string())]).default('all'),
  options: z
    .object({
      toc: z.boolean().default(false),
      chapterPageBreaks: z.boolean().default(true),
      numberChapters: z.boolean().default(true),
      sceneBreak: z.string().default('* * *'),
      frontMatter: z.boolean().default(true),
      backMatter: z.boolean().default(true),
      fontFamily: z.string().default('TeX Gyre Pagella'),
      fontSize: z.number().default(11),
      lineSpacing: z.number().default(1.15),
      pageSize: z.enum(['letter', 'a4', 'a5', 'b5', '6x9', '5.5x8.5']).default('6x9'),
      margins: z.string().default('0.9in'),
      headers: z.boolean().default(true),
      pageNumbers: z.boolean().default(true),
      cover: z.string().optional(),
      referenceDoc: z.string().optional(),
      manuscriptFormat: z.boolean().default(false),
      validate: z.boolean().default(true),
    })
    .prefault({}),
});
export type Preset = z.infer<typeof PresetSchema>;

export interface ExportResult {
  outputPath: string;
  format: Format;
  bytes: number;
  durationMs: number;
  log: string[];
  validation?: { ok: boolean; messages: string[] } | undefined;
  warnings: string[];
}

const here = path.dirname(fileURLToPath(import.meta.url));
const ASSETS = path.resolve(here, '../../assets/publishing');

const PAGE: Record<Preset['options']['pageSize'], string> = { letter: 'letterpaper', a4: 'a4paper', a5: 'a5paper', b5: 'b5paper', '6x9': 'paperwidth=6in,paperheight=9in', '5.5x8.5': 'paperwidth=5.5in,paperheight=8.5in' };

/** Presets live in publishing/presets/*.yaml — durable, human-editable. */
export async function listPresets(ctx: ProjectContext): Promise<Preset[]> {
  const out: Preset[] = [];
  if (!(await ctx.fs.exists('publishing/presets'))) return out;
  for (const f of await ctx.fs.readdir('publishing/presets')) {
    if (!f.path.endsWith('.yaml') && !f.path.endsWith('.yml')) continue;
    try {
      const p = PresetSchema.parse(YAML.parse((await ctx.fs.readText(f.path)).text));
      out.push({ ...p, id: p.id ?? path.posix.basename(f.path).replace(/\.ya?ml$/, '') });
    } catch {
      /* skip malformed */
    }
  }
  return out;
}

export async function savePreset(ctx: ProjectContext, preset: Preset): Promise<Preset> {
  const id = preset.id ?? newId('preset');
  const p = { ...preset, id };
  await ctx.saveText(`publishing/presets/${slugify(preset.name)}.yaml`, YAML.stringify(p), { immediate: true, meta: { summary: `preset: ${preset.name}` } });
  return p;
}

export const DEFAULT_PRESETS: Preset[] = [
  PresetSchema.parse({ name: 'Editor Manuscript (DOCX)', format: 'docx', options: { manuscriptFormat: true, fontFamily: 'Times New Roman', fontSize: 12, lineSpacing: 2, pageSize: 'letter', margins: '1in', sceneBreak: '#', numberChapters: true } }),
  PresetSchema.parse({ name: 'Reading Copy (PDF)', format: 'pdf', options: { pageSize: '6x9', fontSize: 11, toc: true } }),
  PresetSchema.parse({ name: 'EPUB', format: 'epub', options: { toc: true } }),
  PresetSchema.parse({ name: 'Plain Markdown', format: 'markdown' }),
];

/**
 * Compile the authoritative chapters and convert with external tools.
 * Output goes to exports/<preset>/… — derived, git-ignored, never read back.
 */
export async function exportBook(ctx: ProjectContext, tools: ToolRegistry, preset: Preset, onProgress?: (m: string) => void): Promise<ExportResult> {
  const started = Date.now();
  const log: string[] = [];
  const warnings: string[] = [];
  const o = preset.options;
  const compileOpts: CompileOptions = {
    ...(preset.book ? { bookId: preset.book } : {}),
    manuscriptId: preset.manuscript,
    ...(preset.chapters !== 'all' ? { chapterIds: preset.chapters } : {}),
    includeFrontMatter: o.frontMatter,
    includeBackMatter: o.backMatter,
    sceneBreak: o.sceneBreak,
    numberChapters: o.numberChapters,
  };
  onProgress?.('Compiling chapters…');
  const book = await compileBook(ctx, compileOpts);

  const stamp = new Date().toISOString().replace(/[:T]/g, '-').slice(0, 16);
  const outDir = `exports/${slugify(preset.name)}`;
  await ctx.fs.mkdir(outDir);
  const baseName = `${stamp}-${slugify(book.title)}`;
  const tmp = await fs.mkdtemp(path.join(os.tmpdir(), 'inkwell-export-'));
  try {
    const mdFile = path.join(tmp, 'book.md');
    await fs.writeFile(mdFile, book.markdown, 'utf8');

    const finish = async (ext: string, produced: string): Promise<ExportResult> => {
      const rel = `${outDir}/${baseName}.${ext}`;
      const abs = await ctx.fs.resolve(rel);
      await fs.copyFile(produced, abs);
      const st = await fs.stat(abs);
      return { outputPath: rel, format: preset.format, bytes: st.size, durationMs: Date.now() - started, log, warnings };
    };

    if (preset.format === 'markdown') return finish('md', mdFile);
    if (preset.format === 'txt') {
      const txt = book.markdown
        .replace(/^---[\s\S]*?---\n\n/, '')
        .replace(/::: \{\.scene-break\}\n([\s\S]*?)\n?:::/g, (_m, g: string) => g.replace(/\\(.)/g, '$1'))
        .replace(/\\newpage/g, '')
        .replace(/^#\s+/gm, '\n\n')
        .replace(/[*_]{1,3}(\S[^*_]*?)[*_]{1,3}/g, '$1');
      const f = path.join(tmp, 'book.txt');
      await fs.writeFile(f, `${book.title}\n${book.author ? `by ${book.author}\n` : ''}\n${txt}`, 'utf8');
      return finish('txt', f);
    }

    const pandoc = tools.bin('pandoc');
    if (!pandoc) throw new Error('pandoc is required for this format (sudo apt install pandoc)');
    const common = ['--from', 'markdown+fenced_divs', '--standalone', '--wrap', 'none', '--metadata', `lang=${book.lang}`, `--lua-filter=${path.join(ASSETS, 'scene-break.lua')}`];
    if (o.toc) common.push('--toc', '--toc-depth=1');
    if (o.chapterPageBreaks) common.push('--top-level-division=chapter');

    if (preset.format === 'html') {
      const out = path.join(tmp, 'book.html');
      const r = await run(pandoc, [...common, '--to', 'html5', `--css=${path.join(ASSETS, 'book.css')}`, '--embed-resources', '-o', out, mdFile], { timeoutMs: 180_000 });
      log.push(r.stderr);
      if (r.code !== 0) throw new Error(`pandoc: ${firstLine(r.stderr)}`);
      return finish('html', out);
    }
    if (preset.format === 'docx' || preset.format === 'odt') {
      const out = path.join(tmp, `book.${preset.format}`);
      const args = [...common, '--to', preset.format, '-o', out];
      const ref = o.referenceDoc ? await ctx.fs.resolve(o.referenceDoc) : preset.format === 'docx' && o.manuscriptFormat ? path.join(ASSETS, 'manuscript-reference.docx') : null;
      if (ref && (await exists(ref))) args.push(`--reference-doc=${ref}`);
      else if (o.referenceDoc) warnings.push(`reference document not found: ${o.referenceDoc}`);
      onProgress?.(`Converting to ${preset.format.toUpperCase()}…`);
      const r = await run(pandoc, [...args, mdFile], { timeoutMs: 180_000 });
      log.push(r.stderr);
      if (r.code !== 0) throw new Error(`pandoc: ${firstLine(r.stderr)}`);
      return finish(preset.format, out);
    }
    if (preset.format === 'pdf') {
      const engine = tools.bin('xelatex') ? 'xelatex' : tools.bin('lualatex') ? 'lualatex' : null;
      const out = path.join(tmp, 'book.pdf');
      if (engine) {
        onProgress?.(`Typesetting PDF with ${engine}…`);
        const vars = [
          '-V',
          `mainfont=${o.fontFamily}`,
          '-V',
          `fontsize=${o.fontSize}pt`,
          '-V',
          `geometry:${PAGE[o.pageSize]}`,
          '-V',
          `geometry:margin=${o.margins}`,
          '-V',
          `linestretch=${o.lineSpacing}`,
          '-V',
          'documentclass=book',
          '-V',
          'classoption=oneside',
          ...(o.headers || o.pageNumbers ? ['-V', 'pagestyle=headings'] : ['-V', 'pagestyle=empty']),
          `--include-in-header=${path.join(ASSETS, 'book.tex')}`,
        ];
        const r = await run(pandoc, [...common, `--pdf-engine=${engine}`, ...vars, '-o', out, mdFile], { timeoutMs: 600_000, cwd: tmp });
        log.push(r.stderr);
        if (r.code !== 0) {
          if (/font.*not found|cannot find font|fontspec/i.test(r.stderr)) {
            warnings.push(`Font "${o.fontFamily}" not available; retrying with the default serif.`);
            const r2 = await run(pandoc, [...common, `--pdf-engine=${engine}`, ...vars.filter((v, i) => !(v.startsWith('mainfont=') || (vars[i + 1] ?? '').startsWith('mainfont='))), '-o', out, mdFile], { timeoutMs: 600_000, cwd: tmp });
            log.push(r2.stderr);
            if (r2.code !== 0) throw new Error(`pandoc/${engine}: ${latexError(r2.stderr)}`);
          } else throw new Error(`pandoc/${engine}: ${latexError(r.stderr)}`);
        }
        return finish('pdf', out);
      }
      const soffice = tools.bin('libreoffice');
      if (soffice) {
        onProgress?.('No TeX engine; converting via LibreOffice…');
        const docx = path.join(tmp, 'book.docx');
        const r1 = await run(pandoc, [...common, '--to', 'docx', '-o', docx, mdFile], { timeoutMs: 180_000 });
        if (r1.code !== 0) throw new Error(`pandoc: ${firstLine(r1.stderr)}`);
        const r2 = await run(soffice, ['--headless', '--convert-to', 'pdf', '--outdir', tmp, docx], { timeoutMs: 600_000, cwd: tmp });
        log.push(r2.stdout, r2.stderr);
        if (r2.code !== 0 || !(await exists(out))) throw new Error('LibreOffice PDF conversion failed');
        warnings.push('PDF produced via LibreOffice (install texlive-xetex for typographic control).');
        return finish('pdf', out);
      }
      throw new Error('PDF needs xelatex/lualatex (texlive-xetex) or LibreOffice');
    }
    if (preset.format === 'epub' || preset.format === 'mobi' || preset.format === 'azw3') {
      const epub = path.join(tmp, 'book.epub');
      const args = [...common, '--to', 'epub3', `--css=${path.join(ASSETS, 'book.css')}`, '--epub-title-page=true', '-o', epub];
      if (o.cover) {
        const cover = await ctx.fs.resolve(o.cover);
        if (await exists(cover)) args.push(`--epub-cover-image=${cover}`);
        else warnings.push(`cover not found: ${o.cover}`);
      }
      onProgress?.('Building EPUB…');
      const r = await run(pandoc, [...args, mdFile], { timeoutMs: 180_000 });
      log.push(r.stderr);
      if (r.code !== 0) throw new Error(`pandoc: ${firstLine(r.stderr)}`);
      let validation: ExportResult['validation'];
      const epubcheck = tools.bin('epubcheck');
      if (o.validate && epubcheck) {
        onProgress?.('Validating EPUB…');
        const v = await run(epubcheck, ['--quiet', '--json', '-', epub], { timeoutMs: 180_000 });
        const messages = parseEpubcheck(v.stdout || v.stderr);
        validation = { ok: v.code === 0, messages };
      } else if (o.validate) warnings.push('epubcheck not installed; EPUB not validated (sudo apt install epubcheck).');
      if (preset.format === 'epub') return { ...(await finish('epub', epub)), validation };
      const conv = tools.bin('calibre');
      if (!conv) throw new Error('Calibre (ebook-convert) is required for MOBI/AZW3');
      const out = path.join(tmp, `book.${preset.format}`);
      onProgress?.(`Converting to ${preset.format.toUpperCase()} with Calibre…`);
      const c = await run(conv, [epub, out, ...(book.author ? ['--authors', book.author] : []), '--title', book.title], { timeoutMs: 600_000 });
      log.push(c.stdout.slice(-2000), c.stderr);
      if (c.code !== 0) throw new Error(`ebook-convert: ${firstLine(c.stderr) || 'failed'}`);
      return { ...(await finish(preset.format, out)), validation };
    }
    throw new Error(`Unsupported format ${preset.format}`);
  } finally {
    await fs.rm(tmp, { recursive: true, force: true });
  }
}

const exists = (p: string) =>
  fs
    .access(p)
    .then(() => true)
    .catch(() => false);
const firstLine = (s: string) => s.split('\n').find((l) => l.trim())?.trim() ?? '';
function latexError(stderr: string): string {
  const m = /^!\s*(.+)$/m.exec(stderr) ?? /Error[^\n]*/.exec(stderr);
  return (m?.[1] ?? m?.[0] ?? firstLine(stderr)).slice(0, 300);
}
function parseEpubcheck(out: string): string[] {
  try {
    const j = JSON.parse(out) as { messages?: { severity: string; message: string; locations?: { path: string; line: number }[] }[] };
    return (j.messages ?? []).map((m) => `${m.severity}: ${m.message}${m.locations?.[0] ? ` (${m.locations[0].path}:${m.locations[0].line})` : ''}`);
  } catch {
    return out
      .split('\n')
      .filter((l) => /ERROR|WARNING|FATAL/.test(l))
      .slice(0, 50);
  }
}
