import { execFile } from 'node:child_process';
import fs from 'node:fs/promises';
import path from 'node:path';
import type { Logger } from 'pino';

export type Capability =
  | 'md->docx'
  | 'md->odt'
  | 'md->html'
  | 'md->epub'
  | 'md->pdf'
  | 'docx->md'
  | 'odt->md'
  | 'html->md'
  | 'epub->md'
  | 'rtf->md'
  | 'doc->docx'
  | 'docx->pdf'
  | 'epub->mobi'
  | 'epub->azw3'
  | 'epub-validate'
  | 'pdf->text'
  | 'pdf-engine'
  | 'image-resize';

export interface Detected {
  id: string;
  path: string;
  version: string;
  capabilities: Capability[];
  ok: boolean;
  note?: string;
}

export interface RunResult {
  code: number;
  stdout: string;
  stderr: string;
  durationMs: number;
  timedOut: boolean;
}

export interface RunOptions {
  cwd?: string;
  timeoutMs?: number;
  signal?: AbortSignal;
  maxOutput?: number;
}

/**
 * External CLI adapters. Never a shell: argv arrays via execFile, bounded
 * output, timeouts, and a fixed set of operations per tool.
 */
export interface ToolAdapter {
  id: string;
  label: string;
  binaries: string[];
  optional: boolean;
  installHint: string;
  detect(): Promise<Detected | null>;
}

async function which(bin: string, extraPaths: string[]): Promise<string | null> {
  const dirs = [...(process.env['PATH'] ?? '').split(path.delimiter), ...extraPaths].filter(Boolean);
  for (const d of dirs) {
    const p = path.join(d, bin);
    try {
      await fs.access(p, (await import('node:fs')).constants.X_OK);
      return p;
    } catch {
      /* next */
    }
  }
  return null;
}

export function run(bin: string, args: string[], opts: RunOptions = {}): Promise<RunResult> {
  const started = Date.now();
  return new Promise((resolve) => {
    const child = execFile(
      bin,
      args,
      { cwd: opts.cwd, timeout: opts.timeoutMs ?? 120_000, maxBuffer: opts.maxOutput ?? 8 * 1024 * 1024, signal: opts.signal, windowsHide: true, env: { ...process.env, LANG: 'C.UTF-8' } },
      (err, stdout, stderr) => {
        const e = err as (NodeJS.ErrnoException & { killed?: boolean; code?: number | string }) | null;
        resolve({
          code: typeof e?.code === 'number' ? e.code : e ? 1 : 0,
          stdout: String(stdout ?? '').slice(0, 2_000_000),
          stderr: String(stderr ?? '').slice(0, 2_000_000),
          durationMs: Date.now() - started,
          timedOut: !!e?.killed,
        });
      },
    );
    void child;
  });
}

function firstLine(s: string): string {
  return (s.split('\n').find((l) => l.trim()) ?? '').trim();
}

function versionOf(s: string): string {
  return /(\d+(?:\.\d+){1,3})/.exec(s)?.[1] ?? firstLine(s).slice(0, 40);
}

function cmpVersion(a: string, b: string): number {
  const pa = a.split('.').map(Number);
  const pb = b.split('.').map(Number);
  for (let i = 0; i < Math.max(pa.length, pb.length); i++) {
    const d = (pa[i] ?? 0) - (pb[i] ?? 0);
    if (d) return d;
  }
  return 0;
}

export function makeAdapters(extraPaths: string[]): ToolAdapter[] {
  const simple = (id: string, label: string, binaries: string[], caps: Capability[], installHint: string, minVersion?: string, versionArgs = ['--version']): ToolAdapter => ({
    id,
    label,
    binaries,
    optional: true,
    installHint,
    async detect() {
      for (const b of binaries) {
        const p = await which(b, extraPaths);
        if (!p) continue;
        const r = await run(p, versionArgs, { timeoutMs: 15_000 });
        const version = versionOf(r.stdout || r.stderr);
        const ok = !minVersion || cmpVersion(version, minVersion) >= 0;
        return { id, path: p, version, capabilities: ok ? caps : [], ok, ...(ok ? {} : { note: `version ${version} is older than required ${minVersion}` }) };
      }
      return null;
    },
  });

  return [
    simple('pandoc', 'Pandoc', ['pandoc'], ['md->docx', 'md->odt', 'md->html', 'md->epub', 'md->pdf', 'docx->md', 'odt->md', 'html->md', 'epub->md', 'rtf->md'], 'sudo apt install pandoc', '2.19'),
    simple('xelatex', 'XeLaTeX (TeX Live)', ['xelatex'], ['pdf-engine'], 'sudo apt install texlive-xetex texlive-fonts-recommended'),
    simple('lualatex', 'LuaLaTeX (TeX Live)', ['lualatex'], ['pdf-engine'], 'sudo apt install texlive-luatex'),
    simple('libreoffice', 'LibreOffice', ['soffice', 'libreoffice'], ['docx->pdf', 'doc->docx'], 'sudo apt install libreoffice-writer'),
    simple('calibre', 'Calibre (ebook-convert)', ['ebook-convert'], ['epub->mobi', 'epub->azw3'], 'sudo apt install calibre'),
    simple('epubcheck', 'EPUBCheck', ['epubcheck'], ['epub-validate'], 'sudo apt install epubcheck'),
    simple('pdftotext', 'Poppler (pdftotext)', ['pdftotext'], ['pdf->text'], 'sudo apt install poppler-utils', undefined, ['-v']),
    simple('imagemagick', 'ImageMagick', ['magick', 'convert'], ['image-resize'], 'sudo apt install imagemagick'),
  ];
}

export interface ToolStatus {
  id: string;
  label: string;
  optional: boolean;
  installHint: string;
  detected: Detected | null;
  checkedAt: string;
}

/** Discovers tools once (or on demand) and offers capability lookups. */
export class ToolRegistry {
  private status = new Map<string, ToolStatus>();
  private adapters: ToolAdapter[];

  constructor(
    extraPaths: string[],
    private log: Logger,
  ) {
    this.adapters = makeAdapters(extraPaths);
  }

  async discover(): Promise<ToolStatus[]> {
    const now = new Date().toISOString();
    await Promise.all(
      this.adapters.map(async (a) => {
        let detected: Detected | null = null;
        try {
          detected = await a.detect();
        } catch (err) {
          this.log.debug({ tool: a.id, err }, 'detect failed');
        }
        this.status.set(a.id, { id: a.id, label: a.label, optional: a.optional, installHint: a.installHint, detected, checkedAt: now });
      }),
    );
    return this.list();
  }

  list(): ToolStatus[] {
    return [...this.status.values()];
  }

  has(cap: Capability): boolean {
    return this.list().some((s) => s.detected?.capabilities.includes(cap));
  }

  binFor(cap: Capability): string | null {
    for (const s of this.list()) if (s.detected?.capabilities.includes(cap)) return s.detected.path;
    return null;
  }

  bin(id: string): string | null {
    return this.status.get(id)?.detected?.path ?? null;
  }
}

/** Convert a document to Markdown via pandoc (docx/odt/html/epub/rtf). Media is extracted to `mediaDir`. */
export async function toMarkdown(pandoc: string, input: string, mediaDir: string, opts: RunOptions = {}): Promise<{ markdown: string; ok: boolean; error?: string }> {
  const r = await run(pandoc, ['--to', 'gfm-raw_html', '--wrap', 'none', `--extract-media=${mediaDir}`, '--', input], { ...opts, timeoutMs: opts.timeoutMs ?? 120_000 });
  if (r.code !== 0) return { markdown: '', ok: false, error: firstLine(r.stderr) || `pandoc exited ${r.code}` };
  return { markdown: r.stdout, ok: true };
}

export async function pdfToText(pdftotext: string, input: string, opts: RunOptions = {}): Promise<{ text: string; ok: boolean; error?: string }> {
  const r = await run(pdftotext, ['-layout', '-enc', 'UTF-8', '--', input, '-'], { ...opts, timeoutMs: opts.timeoutMs ?? 120_000 });
  if (r.code !== 0) return { text: '', ok: false, error: firstLine(r.stderr) || `pdftotext exited ${r.code}` };
  return { text: r.stdout, ok: true };
}
