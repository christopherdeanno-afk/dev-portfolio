import { createHash } from 'node:crypto';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import type { Logger } from 'pino';
import { pdfToText, run, toMarkdown, type ToolRegistry } from '../tools/adapters.js';
import { parseFrontMatter } from '../model/frontmatter.js';

export type SourceFormat = 'markdown' | 'text' | 'docx' | 'odt' | 'rtf' | 'html' | 'epub' | 'pdf' | 'image' | 'archive' | 'code' | 'other';

export interface SourceItem {
  /** stable id within the plan */
  id: string;
  /** path relative to the import root (inside archives: `archive.zip!/inner/path`) */
  rel: string;
  /** absolute path to a readable copy (extracted for archives) */
  abs: string;
  name: string;
  ext: string;
  format: SourceFormat;
  size: number;
  hash: string;
  /** extracted text (Markdown) for text-like formats; undefined for binaries */
  text?: string;
  textError?: string;
  wordCount: number;
  headings: { level: number; text: string }[];
  frontMatter: Record<string, unknown>;
  /** another item with identical content */
  duplicateOf?: string;
  /** media extracted by pandoc for this item */
  mediaDir?: string;
}

export interface Discovery {
  root: string;
  items: SourceItem[];
  tempDirs: string[];
  warnings: string[];
}

const FORMAT_BY_EXT: Record<string, SourceFormat> = {
  '.md': 'markdown',
  '.markdown': 'markdown',
  '.mdown': 'markdown',
  '.txt': 'text',
  '.text': 'text',
  '.docx': 'docx',
  '.odt': 'odt',
  '.rtf': 'rtf',
  '.html': 'html',
  '.htm': 'html',
  '.epub': 'epub',
  '.pdf': 'pdf',
  '.png': 'image',
  '.jpg': 'image',
  '.jpeg': 'image',
  '.gif': 'image',
  '.webp': 'image',
  '.svg': 'image',
  '.zip': 'archive',
  '.tar': 'archive',
  '.tgz': 'archive',
  '.gz': 'archive',
  '.py': 'code',
  '.js': 'code',
  '.ts': 'code',
  '.sh': 'code',
  '.json': 'code',
  '.yaml': 'code',
  '.yml': 'code',
};

const SKIP_DIRS = new Set(['.git', 'node_modules', '__pycache__', '.venv', '.inkwell', '.obsidian', '.trash']);
const MAX_FILE = 200 * 1024 * 1024;
const MAX_ARCHIVE_DEPTH = 2;

function headingsOf(md: string): { level: number; text: string }[] {
  const out: { level: number; text: string }[] = [];
  let fence: string | null = null;
  for (const line of md.split('\n')) {
    const f = /^(`{3,}|~{3,})/.exec(line);
    if (f) {
      if (!fence) fence = f[1]!;
      else if (line.startsWith(fence)) fence = null;
      continue;
    }
    if (fence) continue;
    const h = /^(#{1,6})\s+(.+?)\s*#*\s*$/.exec(line);
    if (h) out.push({ level: h[1]!.length, text: h[2]!.trim() });
  }
  return out;
}

const countWords = (t: string) => (t.match(/[\p{L}\p{N}'’-]+/gu) ?? []).length;

/**
 * Walk a source directory (read-only), extract text for every supported
 * format, hash for duplicate detection, and safely expand archives.
 */
export async function discover(root: string, tools: ToolRegistry, log: Logger, onProgress?: (msg: string) => void): Promise<Discovery> {
  const absRoot = path.resolve(root);
  const st = await fs.stat(absRoot);
  const items: SourceItem[] = [];
  const warnings: string[] = [];
  const tempDirs: string[] = [];
  const byHash = new Map<string, string>();
  let seq = 0;
  const deferredArchives: { abs: string; rel: string; depth: number }[] = [];
  const expanding = new Set<string>();
  const isDeferred = async (rel: string) => expanding.has(rel);

  const addFile = async (abs: string, rel: string, depth: number): Promise<void> => {
    const stat = await fs.stat(abs);
    if (stat.size > MAX_FILE) {
      warnings.push(`${rel}: skipped (larger than 200 MB)`);
      return;
    }
    const ext = path.extname(abs).toLowerCase();
    const format = FORMAT_BY_EXT[ext] ?? (ext === '' ? 'text' : 'other');
    const buf = await fs.readFile(abs);
    const hash = createHash('sha256').update(buf).digest('hex');
    const id = `src_${String(++seq).padStart(4, '0')}`;
    onProgress?.(`Reading ${rel}`);

    if (format === 'archive' && depth < MAX_ARCHIVE_DEPTH && (ext === '.zip' || ext === '.tar' || ext === '.tgz' || ext === '.gz') && !(await isDeferred(rel))) {
      // expand archives only after every loose file is known, so loose files win duplicate detection
      deferredArchives.push({ abs, rel, depth });
      return;
    }
    if (format === 'archive' && depth < MAX_ARCHIVE_DEPTH && (ext === '.zip' || ext === '.tar' || ext === '.tgz' || ext === '.gz')) {
      const dir = await fs.mkdtemp(path.join(os.tmpdir(), 'inkwell-import-'));
      tempDirs.push(dir);
      const ok = await extractArchive(abs, dir, ext, warnings);
      if (ok) {
        // record the archive itself (so it can be excluded/deduped) then recurse
        items.push({ id, rel, abs, name: path.basename(abs), ext, format, size: stat.size, hash, wordCount: 0, headings: [], frontMatter: {} });
        await walk(dir, `${rel}!`, depth + 1);
        return;
      }
    }

    const item: SourceItem = { id, rel, abs, name: path.basename(abs), ext, format, size: stat.size, hash, wordCount: 0, headings: [], frontMatter: {} };
    if (format === 'markdown' || format === 'text') {
      let text = buf.toString('utf8');
      if (text.charCodeAt(0) === 0xfeff) text = text.slice(1);
      const fm = parseFrontMatter(text);
      item.frontMatter = fm.data;
      item.text = fm.hasFrontMatter ? fm.body : text;
      item.headings = headingsOf(item.text);
      item.wordCount = countWords(item.text);
    } else if (['docx', 'odt', 'rtf', 'html', 'epub'].includes(format)) {
      const pandoc = tools.bin('pandoc');
      if (!pandoc) item.textError = 'pandoc not installed';
      else {
        const mediaDir = await fs.mkdtemp(path.join(os.tmpdir(), 'inkwell-media-'));
        tempDirs.push(mediaDir);
        const r = await toMarkdown(pandoc, abs, mediaDir);
        if (r.ok) {
          item.text = r.markdown;
          item.headings = headingsOf(r.markdown);
          item.wordCount = countWords(r.markdown);
          item.mediaDir = mediaDir;
        } else item.textError = r.error ?? 'conversion failed';
      }
    } else if (format === 'pdf') {
      const p = tools.bin('pdftotext');
      if (!p) item.textError = 'pdftotext (poppler-utils) not installed';
      else {
        const r = await pdfToText(p, abs);
        if (r.ok) {
          item.text = r.text;
          item.wordCount = countWords(r.text);
        } else item.textError = r.error ?? 'extraction failed';
      }
    }
    const dup = byHash.get(hash);
    if (dup) item.duplicateOf = dup;
    else byHash.set(hash, id);
    items.push(item);
  };

  const walk = async (dir: string, relPrefix: string, depth: number): Promise<void> => {
    const entries = await fs.readdir(dir, { withFileTypes: true });
    entries.sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true }));
    for (const e of entries) {
      if (e.name.startsWith('.') && e.name !== '.') {
        if (e.isDirectory() && SKIP_DIRS.has(e.name)) continue;
        if (e.isDirectory()) continue;
        continue; // hidden files
      }
      const abs = path.join(dir, e.name);
      const rel = relPrefix ? `${relPrefix}/${e.name}` : e.name;
      if (e.isSymbolicLink()) continue;
      if (e.isDirectory()) {
        if (SKIP_DIRS.has(e.name)) continue;
        await walk(abs, rel, depth);
      } else if (e.isFile()) {
        try {
          await addFile(abs, rel, depth);
        } catch (err) {
          warnings.push(`${rel}: ${(err as Error).message}`);
          log.debug({ err, rel }, 'import read failed');
        }
      }
    }
  };

  if (st.isDirectory()) await walk(absRoot, '', 0);
  else await addFile(absRoot, path.basename(absRoot), 0);
  for (const a of deferredArchives) {
    expanding.add(a.rel);
    await addFile(a.abs, a.rel, a.depth).catch((err) => warnings.push(`${a.rel}: ${(err as Error).message}`));
  }

  // an archive whose every member duplicates a loose file is itself a duplicate
  for (const a of items.filter((i) => i.format === 'archive')) {
    const members = items.filter((i) => i.rel.startsWith(a.rel + '!/'));
    if (members.length && members.every((m) => m.duplicateOf)) a.duplicateOf = 'members';
  }
  return { root: absRoot, items, tempDirs, warnings };
}

async function extractArchive(abs: string, dir: string, ext: string, warnings: string[]): Promise<boolean> {
  const list = ext === '.zip' ? await run('unzip', ['-Z1', '--', abs], { timeoutMs: 60_000 }) : await run('tar', ['-tf', abs], { timeoutMs: 60_000 });
  if (list.code !== 0) {
    warnings.push(`${path.basename(abs)}: could not list archive (${list.stderr.trim().slice(0, 100)})`);
    return false;
  }
  const names = list.stdout.split('\n').filter(Boolean);
  const unsafe = names.filter((n) => n.startsWith('/') || n.split('/').includes('..') || n.includes('\0'));
  if (unsafe.length) {
    warnings.push(`${path.basename(abs)}: refused — archive contains unsafe paths (${unsafe[0]})`);
    return false;
  }
  if (names.length > 5000) {
    warnings.push(`${path.basename(abs)}: refused — more than 5000 entries`);
    return false;
  }
  const r = ext === '.zip' ? await run('unzip', ['-qq', '-o', '--', abs, '-d', dir], { timeoutMs: 300_000 }) : await run('tar', ['-xf', abs, '-C', dir], { timeoutMs: 300_000 });
  if (r.code !== 0) {
    warnings.push(`${path.basename(abs)}: extraction failed`);
    return false;
  }
  return true;
}

export async function cleanupDiscovery(d: Discovery): Promise<void> {
  for (const t of d.tempDirs) await fs.rm(t, { recursive: true, force: true }).catch(() => {});
}
