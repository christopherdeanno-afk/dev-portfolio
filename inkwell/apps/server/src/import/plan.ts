import { slugify, chapterFileStem } from '@inkwell/shared';
import { prettyTitle } from './classify.js';
import type { Classification, Role } from './classify.js';
import type { Discovery, SourceItem } from './discover.js';

export interface PlannedDoc {
  /** id of the plan entry (one source item may yield several docs when split) */
  id: string;
  sourceId: string;
  sourceRel: string;
  role: Role;
  confidence: number;
  reason: string;
  include: boolean;
  /** destination path inside the project */
  dest: string;
  type: string;
  title: string;
  frontMatter: Record<string, unknown>;
  body?: string | undefined;
  /** copy binary as-is */
  copyFrom?: string | undefined;
  book?: string | undefined;
  number?: number | undefined;
  /** manuscript version directory name (slug) for chapters */
  version?: string | undefined;
  /** derived from a split of the source */
  splitFrom?: { heading: string; level: number };
  warnings: string[];
}

export interface ImportPlan {
  id: string;
  source: string;
  createdAt: string;
  books: { title: string; slug: string; versions: string[] }[];
  docs: PlannedDoc[];
  warnings: string[];
  stats: { files: number; included: number; chapters: number; words: number };
}

const ROLE_TO: Record<Role, { dir: string; type: string } | null> = {
  chapter: null,
  'chapters-collection': null,
  outline: { dir: 'books/{book}/outlines', type: 'outline' },
  character: { dir: 'bible/characters', type: 'character' },
  'characters-collection': { dir: 'bible/characters', type: 'character' },
  location: { dir: 'bible/locations', type: 'location' },
  'locations-collection': { dir: 'bible/locations', type: 'location' },
  technology: { dir: 'bible/technology', type: 'technology' },
  world: { dir: 'bible/world', type: 'world' },
  faction: { dir: 'bible/factions', type: 'faction' },
  timeline: { dir: 'timeline', type: 'note' },
  'decision-log': { dir: 'decisions', type: 'decision' },
  'open-questions': { dir: 'decisions', type: 'decision' },
  'ai-instructions': { dir: '', type: 'instructions' },
  notes: { dir: 'notes', type: 'note' },
  research: { dir: 'research', type: 'research' },
  'conversation-export': { dir: 'research/imported-conversations', type: 'research' },
  attachment: { dir: 'attachments', type: '' },
  ignore: null,
};

/** Split a Markdown body at headings of `level`; returns [{heading, body}], intro first with heading ''. */
export function splitByHeading(text: string, level: number): { heading: string; body: string }[] {
  const re = new RegExp(`^#{${level}}\\s+(.+?)\\s*#*\\s*$`, 'm');
  const lines = text.split('\n');
  const out: { heading: string; body: string[] }[] = [{ heading: '', body: [] }];
  let fence: string | null = null;
  for (const line of lines) {
    const f = /^(`{3,}|~{3,})/.exec(line);
    if (f) {
      if (!fence) fence = f[1]!;
      else if (line.startsWith(fence)) fence = null;
    }
    const m = fence ? null : re.exec(line);
    if (m && line.startsWith('#'.repeat(level) + ' ')) {
      out.push({ heading: m[1]!.trim(), body: [] });
      continue;
    }
    out[out.length - 1]!.body.push(line);
  }
  return out.map((s) => ({ heading: s.heading, body: s.body.join('\n').trim() })).filter((s) => s.heading || s.body);
}

const BIBLE_TYPES = new Set(['character', 'location', 'technology', 'world', 'faction']);

/** Turn discovery + classifications into concrete destinations. Pure; the review UI edits the result. */
export function buildPlan(disc: Discovery, cls: Map<string, Classification>, opts: { defaultBook: string; planId: string }): ImportPlan {
  const docs: PlannedDoc[] = [];
  const warnings = [...disc.warnings];
  const usedDest = new Map<string, number>();
  const books = new Map<string, string>(); // title → slug
  const bookVersions = new Map<string, Set<string>>(); // slug → version slugs
  const bookSlug = (title: string) => {
    const t = title.trim() || opts.defaultBook;
    if (!books.has(t)) books.set(t, slugify(t));
    return books.get(t)!;
  };
  const versionSlug = (bookSlugV: string, version?: string) => {
    const v = version ? slugify(version) : 'imported';
    if (!bookVersions.has(bookSlugV)) bookVersions.set(bookSlugV, new Set());
    bookVersions.get(bookSlugV)!.add(v);
    return v;
  };
  const unique = (dest: string) => {
    const n = usedDest.get(dest) ?? 0;
    usedDest.set(dest, n + 1);
    if (n === 0) return dest;
    const ext = dest.slice(dest.lastIndexOf('.'));
    return `${dest.slice(0, dest.length - ext.length)}-${n + 1}${ext}`;
  };
  let seq = 0;
  const nid = () => `doc_${String(++seq).padStart(4, '0')}`;
  const base = (item: SourceItem, c: Classification, extra: Partial<PlannedDoc> = {}): PlannedDoc => ({
    id: nid(),
    sourceId: item.id,
    sourceRel: item.rel,
    role: c.role,
    confidence: c.confidence,
    reason: c.reason,
    include: c.role !== 'ignore',
    dest: '',
    type: '',
    title: c.title ?? item.headings.find((h) => h.level === 1)?.text ?? item.name,
    frontMatter: {},
    warnings: [],
    ...extra,
  });
  const provenance = (item: SourceItem) => ({ imported: { source: item.rel, hash: item.hash.slice(0, 16), importId: opts.planId } });

  // number chapters per book in discovery order when numbers are missing
  const chapterCounters = new Map<string, number>();

  // the book's real title is often inside the chapter files (all-caps first line); use the majority hint when the caller's default is just a folder name
  const hintCounts = new Map<string, number>();
  for (const [, c] of cls) if (c.bookHint && (c.role === 'chapter' || c.role === 'chapters-collection')) hintCounts.set(c.bookHint, (hintCounts.get(c.bookHint) ?? 0) + 1);
  const topHint = [...hintCounts.entries()].sort((a, b) => b[1] - a[1])[0];
  const mainBook = topHint && topHint[1] >= 3 ? topHint[0] : opts.defaultBook;

  for (const item of disc.items) {
    const c = cls.get(item.id) ?? { role: 'ignore' as Role, confidence: 0, reason: 'unclassified' };
    if (c.role === 'ignore') {
      docs.push(base(item, c, { include: false, dest: '', type: '' }));
      continue;
    }
    if (c.role === 'attachment') {
      docs.push(base(item, c, { dest: unique(`attachments/${item.name}`), type: 'attachment', copyFrom: item.abs, title: item.name }));
      continue;
    }
    if (c.role === 'chapter') {
      const book = c.book ?? mainBook;
      const slug = bookSlug(book);
      const counterKey = `${slug}/${c.version ?? ''}`;
      const n = c.number ?? (chapterCounters.get(counterKey) ?? 0) + 1;
      chapterCounters.set(counterKey, Math.max(chapterCounters.get(counterKey) ?? 0, n));
      const isPrologue = /^prologue/i.test(item.name) && c.number === undefined;
      const title = isPrologue ? (c.title && !/^prologue/i.test(c.title) ? c.title : 'Prologue') : (c.title ?? `Chapter ${n}`);
      const number = isPrologue ? undefined : n;
      const ver = versionSlug(slug, c.version);
      docs.push(
        base(item, c, {
          version: ver,
          dest: unique(`books/${slug}/manuscripts/${ver}/${chapterFileStem(isPrologue ? 0 : number, title)}.md`),
          type: 'chapter',
          title,
          book,
          ...(number !== undefined ? { number } : {}),
          body: stripLeadingTitle(item.text ?? '', title),
          frontMatter: { status: 'draft', ...provenance(item) },
        }),
      );
      continue;
    }
    if (c.role === 'chapters-collection') {
      const book = c.book ?? mainBook;
      const slug = bookSlug(book);
      const parts = splitByHeading(item.text ?? '', c.splitLevel ?? 3).filter((p) => p.heading);
      let n = 0;
      for (const p of parts) {
        const m = /^(?:chapter|ch\.?)\s*(\d+)\s*[:.\-—–]?\s*(.*)$/i.exec(p.heading);
        n = m?.[1] ? Number(m[1]) : n + 1;
        const title = m?.[2]?.trim() || p.heading;
        const ver = versionSlug(slug, c.version);
        docs.push(base(item, c, { version: ver, dest: unique(`books/${slug}/manuscripts/${ver}/${chapterFileStem(n, title)}.md`), type: 'chapter', title, book, number: n, body: p.body, frontMatter: { status: 'draft', ...provenance(item) }, splitFrom: { heading: p.heading, level: c.splitLevel ?? 3 } }));
      }
      if (!parts.length) warnings.push(`${item.rel}: no chapter headings found to split on`);
      continue;
    }
    const target = ROLE_TO[c.role];
    if (!target) continue;
    if (c.role === 'ai-instructions') {
      docs.push(base(item, c, { dest: 'ai-instructions.md', type: 'instructions', title: 'AI Instructions', body: item.text ?? '', frontMatter: provenance(item), warnings: ['Merged into ai-instructions.md (existing content is kept above it).'] }));
      continue;
    }
    const baseDir = target.dir.replace('{book}', bookSlug(c.book ?? mainBook));
    const dir = c.group && (target.type === 'note' || target.type === 'research' || target.type === 'outline') ? `${baseDir}/${c.group}` : baseDir;
    const statusFm = BIBLE_TYPES.has(target.type) ? { status: 'provisional' } : c.role === 'open-questions' ? { status: 'open' } : c.role === 'decision-log' ? { status: 'accepted' } : {};

    if (c.splitLevel && (c.role === 'characters-collection' || c.role === 'locations-collection' || c.role === 'decision-log')) {
      const parts = splitByHeading(item.text ?? '', c.splitLevel);
      const intro = parts.find((p) => !p.heading);
      if (intro && intro.body.split(/\s+/).length > 30) docs.push(base(item, c, { dest: unique(`notes/${slugify(c.title ?? item.name)}-intro.md`), type: 'note', title: `${c.title ?? item.name} (introduction)`, body: intro.body, frontMatter: provenance(item) }));
      const pushEntry = (heading: string, body: string, level: number, dirOverride?: string, typeOverride?: string) => {
        const name = heading.replace(/\*\*/g, '').replace(/\s*\(.*?\)\s*$/, '').trim() || heading;
        const t = typeOverride ?? target.type;
        docs.push(
          base(item, c, {
            dest: unique(`${dirOverride ?? dir}/${slugify(name)}.md`),
            type: t,
            title: name,
            body,
            frontMatter: { ...(BIBLE_TYPES.has(t) ? { name, aliases: [] } : {}), ...(BIBLE_TYPES.has(t) ? { status: 'provisional' } : statusFm), ...provenance(item) },
            splitFrom: { heading, level },
          }),
        );
      };
      for (const p of parts.filter((p) => p.heading)) {
        const groupish = /\b(additional|supporting|minor|secondary|other|misc|more)\b.*\b(characters?|people|cast|locations?|places)\b/i.test(p.heading);
        const institutional = /\b(institutions?|organi[sz]ations?|factions?|agencies|companies|corporations?|governance)\b/i.test(p.heading);
        const children = splitByHeading(p.body, c.splitLevel + 1).filter((x) => x.heading);
        if ((groupish || institutional) && children.length >= 2) {
          for (const ch of children) pushEntry(ch.heading, ch.body, c.splitLevel + 1, institutional ? 'bible/factions' : undefined, institutional ? 'faction' : undefined);
          continue;
        }
        if (institutional || /\b(notes?|overview|summary|relationships?|glossary)\b/i.test(p.heading)) {
          docs.push(base(item, c, { dest: unique(`notes/${slugify(p.heading)}.md`), type: 'note', title: p.heading, body: p.body, frontMatter: provenance(item), splitFrom: { heading: p.heading, level: c.splitLevel } }));
          continue;
        }
        pushEntry(p.heading, p.body, c.splitLevel);
      }
      continue;
    }
    let title = c.title ?? item.headings.find((h) => h.level === 1)?.text ?? item.name;
    const code = /^([A-Z]{2,6}(?:-[A-Z0-9]{2,8}){1,3}(?:-[A-Z])?)\./.exec(item.name)?.[1];
    if (code) {
      // coded standards: "USEA-SPEC-ISF-01 — IFS-600 Piermule"; skip headings that are the code itself or shared boilerplate (org name)
      const h1s = item.headings.filter((h) => h.level === 1).map((h) => h.text.trim());
      const shared = new Set(disc.items.filter((o) => o.id !== item.id).map((o) => o.headings.find((h) => h.level === 1)?.text.trim().toLowerCase()));
      const specific = h1s.filter((h) => h.toLowerCase() !== code.toLowerCase() && !shared.has(h.toLowerCase()));
      const desc = (specific[specific.length - 1] ?? h1s[h1s.length - 1] ?? '').replace(/["“”]/g, '');
      title = desc && desc.toLowerCase() !== code.toLowerCase() ? `${code} — ${desc.toLowerCase().replace(/\b\w/g, (ch) => ch.toUpperCase())}` : code;
    } else if (docs.some((d) => d.include && d.title.toLowerCase() === title.toLowerCase() && d.type === target.type)) {
      title = `${title} (${prettyTitle(item.name)})`;
    }
    docs.push(
      base(item, c, {
        dest: unique(`${dir}/${slugify(title)}.md`),
        type: target.type,
        title,
        body: item.text !== undefined ? stripLeadingTitle(item.text, title) : undefined,
        ...(item.text === undefined ? { copyFrom: item.abs } : {}),
        frontMatter: { ...(BIBLE_TYPES.has(target.type) ? { name: title, aliases: [] } : {}), ...statusFm, ...provenance(item) },
      }),
    );
    if (item.format === 'pdf' || item.mediaDir) {
      // keep the original binary alongside extracted text
      docs.push(base(item, { ...c, role: 'attachment' }, { dest: unique(`attachments/${item.name}`), type: 'attachment', copyFrom: item.abs, title: item.name, include: item.format === 'pdf', reason: 'original file kept next to extracted text' }));
    }
  }

  const included = docs.filter((d) => d.include);
  return {
    id: opts.planId,
    source: disc.root,
    createdAt: new Date().toISOString(),
    books: [...books.entries()].map(([title, slug]) => ({ title, slug, versions: [...(bookVersions.get(slug) ?? new Set(['imported']))] })),
    docs,
    warnings,
    stats: { files: disc.items.length, included: included.length, chapters: included.filter((d) => d.type === 'chapter').length, words: included.reduce((a, d) => a + (d.body ? (d.body.match(/[\p{L}\p{N}'’-]+/gu) ?? []).length : 0), 0) },
  };
}

function stripLeadingTitle(body: string, title: string): string {
  const lines = body.split('\n');
  let i = 0;
  while (i < lines.length && !lines[i]!.trim()) i++;
  const first = lines[i] ?? '';
  const h = /^#\s+(.+?)\s*#*\s*$/.exec(first);
  if (h && (h[1]!.trim() === title.trim() || /^(chapter|ch\.?)\s*\d+/i.test(h[1]!))) return lines.slice(i + 1).join('\n').replace(/^\n+/, '');
  return body;
}
