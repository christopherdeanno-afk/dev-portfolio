import { parseFrontMatter } from '../model/frontmatter.js';
import type { ProjectContext } from '../project/context.js';

export interface CompileOptions {
  bookId?: string;
  manuscriptId?: string | 'current';
  chapterIds?: string[];
  includeFrontMatter?: boolean;
  includeBackMatter?: boolean;
  /** glyph line rendered at scene breaks; empty → blank line only */
  sceneBreak?: string;
  /** "Chapter 1" style headings even when the chapter title is present */
  numberChapters?: boolean;
}

export interface CompiledBook {
  title: string;
  subtitle?: string;
  author?: string;
  lang: string;
  date: string;
  chapters: { id: string; number?: number; title: string; body: string; words: number }[];
  frontMatter?: string;
  backMatter?: string;
  words: number;
  /** single pandoc-ready Markdown document */
  markdown: string;
}

const SCENE_RE = /^(?:\*\s*){3,}$|^(?:-\s*){3,}$|^(?:_\s*){3,}$|^(?:#\s*){3,}$/gm;

/** Pure assembly of the authoritative chapter files into one publishable document. Never writes to the project. */
export async function compileBook(ctx: ProjectContext, opts: CompileOptions = {}): Promise<CompiledBook> {
  const scan = ctx.scan;
  const book = scan.books.find((b) => b.manifest.id === (opts.bookId ?? scan.manifest.currentBook)) ?? scan.books[0];
  if (!book) throw new Error('No book in this project');
  const msId = !opts.manuscriptId || opts.manuscriptId === 'current' ? book.manifest.currentManuscript : opts.manuscriptId;
  const ms = book.manuscripts.find((m) => m.manifest.id === msId) ?? book.manuscripts[0];
  if (!ms) throw new Error('No manuscript version');

  const chapterDocs = ms.chapterPaths.map((p) => scan.documents.find((d) => d.path === p)!).filter(Boolean);
  const selected = opts.chapterIds?.length ? chapterDocs.filter((d) => opts.chapterIds!.includes(d.id)) : chapterDocs;
  const glyph = opts.sceneBreak ?? '* * *';

  const chapters: CompiledBook['chapters'] = [];
  for (const d of selected) {
    const { text } = await ctx.fs.readText(d.path);
    let body = parseFrontMatter(text).body.trim();
    // drop a leading H1 that repeats the title
    body = body.replace(/^#\s+.+\n+/, (m) => (m.toLowerCase().includes(d.title.toLowerCase()) || /^#\s+chapter\s+\d+/i.test(m) ? '' : m));
    // normalize scene breaks
    body = body.replace(SCENE_RE, glyph ? `\n::: {.scene-break}\n${glyph.replace(/([*_#\\`~>-])/g, '\\$1')}\n:::\n` : '\n::: {.scene-break}\n:::\n');
    // strip HTML comments (author notes)
    body = body.replace(/<!--[\s\S]*?-->/g, '');
    chapters.push({ id: d.id, ...(d.number !== undefined ? { number: d.number } : {}), title: d.title, body, words: d.wordCount });
  }

  const readOpt = async (p: string) => {
    try {
      return parseFrontMatter((await ctx.fs.readText(p)).text).body.trim();
    } catch {
      return undefined;
    }
  };
  const frontMatter = opts.includeFrontMatter !== false ? await readOpt('publishing/front-matter.md') : undefined;
  const backMatter = opts.includeBackMatter !== false ? await readOpt('publishing/back-matter.md') : undefined;

  const parts: string[] = [];
  if (frontMatter) parts.push(frontMatter, '\n\\newpage\n');
  for (const c of chapters) {
    const heading = c.number !== undefined && opts.numberChapters !== false ? (c.title && !/^chapter\s+\d+$/i.test(c.title) ? `# Chapter ${c.number}: ${c.title}` : `# Chapter ${c.number}`) : `# ${c.title}`;
    parts.push(`${heading}\n\n${c.body}\n`);
  }
  if (backMatter) parts.push('\n\\newpage\n', backMatter);

  const meta = {
    title: book.manifest.title,
    ...(book.manifest.subtitle ? { subtitle: book.manifest.subtitle } : {}),
    ...(scan.manifest.author ? { author: scan.manifest.author } : {}),
    lang: scan.manifest.defaults.language ?? 'en',
    date: new Date().toISOString().slice(0, 10),
  };
  const yamlBlock = `---\n${Object.entries(meta)
    .map(([k, v]) => `${k}: ${JSON.stringify(v)}`)
    .join('\n')}\n---\n\n`;

  return {
    ...meta,
    chapters,
    ...(frontMatter ? { frontMatter } : {}),
    ...(backMatter ? { backMatter } : {}),
    words: chapters.reduce((a, c) => a + c.words, 0),
    markdown: yamlBlock + parts.join('\n'),
  };
}
