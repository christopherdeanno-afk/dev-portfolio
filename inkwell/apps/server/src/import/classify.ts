import { z } from 'zod';
import { zodTextFormat } from 'openai/helpers/zod';
import type OpenAI from 'openai';
import type { SourceItem } from './discover.js';

export const ROLES = [
  'chapter',
  'chapters-collection',
  'outline',
  'character',
  'characters-collection',
  'location',
  'locations-collection',
  'technology',
  'world',
  'faction',
  'timeline',
  'decision-log',
  'open-questions',
  'ai-instructions',
  'notes',
  'research',
  'conversation-export',
  'attachment',
  'ignore',
] as const;
export type Role = (typeof ROLES)[number];

export interface Classification {
  role: Role;
  confidence: number;
  reason: string;
  /** book title this chapter belongs to (from directory structure) */
  book?: string | undefined;
  /** chapter number parsed from name/heading */
  number?: number | undefined;
  /** cleaned title */
  title?: string | undefined;
  /** heading level to split a collection on */
  splitLevel?: number | undefined;
  /** manuscript version this chapter belongs to (backups, rewrites, "finished" copies); undefined = the main imported version */
  version?: string | undefined;
  /** sub-folder under notes/ or research/ to keep grouped material together */
  group?: string | undefined;
  /** book title found inside the file (e.g. an all-caps first line in a .txt chapter) */
  bookHint?: string | undefined;
}

/** Directory names that say what the files inside are, regardless of file names. */
const DIR_HINTS: { re: RegExp; role: Role; reason: string }[] = [
  { re: /^(summar(y|ies)|synops[ie]s|recaps?)$/i, role: 'notes', reason: 'inside a summaries folder' },
  { re: /^(outlines?|outline[_-]?docs?|plans?|beats?)/i, role: 'outline', reason: 'inside an outlines folder' },
  { re: /^(analysis|analyses|diagnostics?|critique|feedback|reviews?|reports?)/i, role: 'notes', reason: 'inside an analysis folder' },
  { re: /^(continuity|continuity[_-]?maps?|tracking|trackers?|timelines?)$/i, role: 'notes', reason: 'inside a continuity folder' },
  { re: /^(research|reference|references|sources)$/i, role: 'research', reason: 'inside a reference folder' },
  { re: /^(story[_-]?bible|bible|world|worldbuilding|lore|setting)$/i, role: 'world', reason: 'inside a story-bible folder' },
  { re: /^(characters?|cast|people)$/i, role: 'character', reason: 'inside a characters folder' },
  { re: /^(scripts?|tools?|bin|src|code)$/i, role: 'attachment', reason: 'code/tooling folder' },
  { re: /^(exports?|output|build|dist|pdf|epub)$/i, role: 'ignore', reason: 'generated exports' },
];
/** Directory names meaning "an older or alternative copy of the manuscript". */
const VERSION_DIR = /(backup|archive|snapshot|old|legacy|previous|prior|orig(inal)?|immutable|^v\d+\b|version[ _-]?\d+|rewrite|revis(ion|ed)|draft\d*|finished|final|workspace|mirror|copy)/i;
const CHAPTER_DIR = /^(chapters?|manuscript|text|prose|scenes?)$/i;
const BOOK_DIR = /^(book|vol(ume)?|part|tome|novel)[\s_-]*[\divx]*/i;

export function prettyVersion(dir: string): string {
  return prettyTitle(dir.replace(/[_-]?\d{4}-\d{2}-\d{2}([_-]?\d{6})?/, '')).trim() || prettyTitle(dir);
}

const NAME_RULES: { re: RegExp; role: Role; conf: number; reason: string }[] = [
  { re: /(^|\/)(prologue|epilogue|interlude)/i, role: 'chapter', conf: 0.9, reason: 'named like a prologue/epilogue' },
  { re: /(^|\/)[A-Z]{2,6}(-[A-Z0-9]{2,8}){1,3}(-[A-Z])?\.\w+$/, role: 'technology', conf: 0.8, reason: 'coded standard/specification document' },
  { re: /(^|[\s_\-/])ch(apter)?[\s_\-]?\d+/i, role: 'chapter', conf: 0.95, reason: 'named like a chapter' },
  { re: /outline/i, role: 'outline', conf: 0.9, reason: 'named outline' },
  { re: /guardrail|ai[_-]?instructions|style[_-]?guide|rules[_-]?for[_-]?(the[_-]?)?ai/i, role: 'ai-instructions', conf: 0.85, reason: 'standing instructions for the AI' },
  { re: /character/i, role: 'characters-collection', conf: 0.8, reason: 'named characters' },
  { re: /location|places|geograph/i, role: 'locations-collection', conf: 0.75, reason: 'named locations' },
  { re: /timeline|chronolog/i, role: 'timeline', conf: 0.9, reason: 'named timeline' },
  { re: /continuity[_-]?log|decision/i, role: 'decision-log', conf: 0.75, reason: 'a log of decisions/continuity' },
  { re: /open[_-]?questions|todo|unresolved/i, role: 'open-questions', conf: 0.85, reason: 'open questions' },
  { re: /spec|infra|tech|standard|engineering|airlock|station|reactor|propulsion|freighter|ship/i, role: 'technology', conf: 0.7, reason: 'technical specification' },
  { re: /faction|guild|agency|authority|corporation|usea\b|usea\./i, role: 'faction', conf: 0.65, reason: 'an organization' },
  { re: /world|bible|charter|governance|founding|culture|economy|habitat|resource|survival|summary|history|society/i, role: 'world', conf: 0.7, reason: 'world-building' },
  { re: /research|reference|source|paper|article/i, role: 'research', conf: 0.7, reason: 'reference material' },
  { re: /readme|roadmap|thoughts|ideas|brainstorm|scratch|notes?/i, role: 'notes', conf: 0.6, reason: 'notes' },
  { re: /lore/i, role: 'world', conf: 0.6, reason: 'lore' },
];

/** Book title from a `…/<Book>/chapters/…` or `…/<Book>/Chapter N` layout. */
export function bookFromPath(rel: string): string | undefined {
  const parts = rel.replace(/!\//g, '/').split('/');
  const ci = parts.findIndex((p) => /^(chapters?|manuscript|draft|text)$/i.test(p));
  const bookDir = ci > 0 ? parts[ci - 1] : parts.length > 2 ? parts[parts.length - 2] : undefined;
  if (!bookDir || /^(chapters?|manuscript|drafts?|text|src|docs?)$/i.test(bookDir)) return undefined;
  return prettyTitle(bookDir);
}

export function prettyTitle(s: string): string {
  return s
    .replace(/\.[^.]+$/, '')
    .replace(/^\d+[-_.\s]*/, '')
    .replace(/[_-]+/g, ' ')
    .replace(/\s+/g, ' ')
    .trim()
    .toLowerCase()
    .replace(/\b\w/g, (c) => c.toUpperCase())
    .replace(/\b(Of|The|And|A|An|In|On|At|To)\b/g, (w, _1, off) => (off === 0 ? w : w.toLowerCase()));
}

const NUMBER_WORDS: Record<string, number> = { one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10, eleven: 11, twelve: 12, thirteen: 13, fourteen: 14, fifteen: 15, sixteen: 16, seventeen: 17, eighteen: 18, nineteen: 19, twenty: 20, 'twenty-one': 21, 'twenty-two': 22, 'twenty-three': 23, 'twenty-four': 24, 'twenty-five': 25, 'twenty-six': 26, 'twenty-seven': 27, 'twenty-eight': 28, 'twenty-nine': 29, thirty: 30 };
const GENERIC_TITLE = /^(draft|final|revised|rev|copy|new|old|v\d+|edit(ed)?|clean|wip|text|chapter|ch|draft packet|packet|working draft|first draft|rough draft)$/i;
const toNumber = (t: string): number | undefined => (/^\d+$/.test(t) ? Number(t) : NUMBER_WORDS[t.toLowerCase()]);

function chapterTitle(item: SourceItem): { title: string; number?: number; bookHint?: string } {
  const lines = (item.text ?? '').split('\n').map((l) => l.trim()).filter(Boolean).slice(0, 6);
  // plain-text chapters often start with the BOOK TITLE in caps, then "Chapter One"
  let bookHint: string | undefined;
  let headingLine: string | undefined;
  for (const l of lines) {
    const bare = l.replace(/^#+\s*/, '');
    if (!headingLine && /^(chapter|ch\.?)\s+([\w-]+)/i.test(bare)) headingLine = bare;
    else if (!bookHint && !headingLine && bare.length >= 6 && bare.length <= 60 && bare === bare.toUpperCase() && /[A-Z]/.test(bare) && !/^(chapter|prologue|epilogue)/i.test(bare)) bookHint = prettyTitle(bare + '.x');
  }
  const h1 = item.headings.find((h) => h.level === 1)?.text ?? headingLine ?? item.headings[0]?.text ?? '';
  const m = /^(?:chapter|ch\.?)\s*([\w-]+)\s*[:.\-—–]?\s*(.*)$/i.exec(h1) ?? /^(\d+)\s*[:.\-—–]\s*(.*)$/.exec(h1);
  const fromHeading = m?.[1] ? toNumber(m[1]) : undefined;
  const fromName = /(?:ch(?:apter)?[\s_-]?)(\d+)/i.exec(item.name)?.[1];
  const number = fromHeading ?? (fromName ? Number(fromName) : undefined);
  let title = (m?.[2]?.trim() || (h1 && !/^(chapter|ch\.?)\s*[\w-]+$/i.test(h1) ? h1 : '') || prettyTitle(item.name).replace(/^(chapter|ch)\s*\d+\s*/i, '')).trim();
  if (!title || GENERIC_TITLE.test(title) || /^chapter\s*\d*$/i.test(title)) title = number !== undefined ? `Chapter ${number}` : prettyTitle(item.name);
  return { title, ...(number !== undefined ? { number } : {}), ...(bookHint ? { bookHint } : {}) };
}

/** Deterministic first pass. Confident matches skip the model. */
export function heuristicClassify(item: SourceItem, all: SourceItem[]): Classification {
  if (item.duplicateOf) return { role: 'ignore', confidence: 0.95, reason: `identical to ${item.duplicateOf === 'members' ? 'files already present' : 'another file'}` };
  if (item.format === 'archive') return { role: 'ignore', confidence: 0.9, reason: 'archive contents were expanded' };
  if (item.format === 'image') return { role: 'attachment', confidence: 0.9, reason: 'image' };
  if (item.format === 'code' || item.format === 'other') return { role: 'attachment', confidence: 0.85, reason: `${item.ext || 'binary'} file kept as attachment` };
  if (item.format === 'pdf') return { role: 'research', confidence: 0.75, reason: 'PDF reference' };
  if (item.text !== undefined && item.wordCount === 0) return { role: 'ignore', confidence: 0.8, reason: 'empty' };
  if (item.textError) return { role: 'attachment', confidence: 0.8, reason: `could not extract text: ${item.textError}` };

  const parentDir = item.rel.replace(/!\//g, '/').split('/').slice(-2, -1)[0] ?? '';
  const relLower = `${parentDir}/${item.name}`.toLowerCase();
  const inChaptersDir = /(^|\/)(chapters?|manuscript)\//i.test(item.rel);
  const h2 = item.headings.filter((h) => h.level === 2).length;
  const h1 = item.headings.filter((h) => h.level === 1).length;
  const text = item.text ?? '';
  const dialogueLines = text.split('\n').filter((l) => /[“"]/.test(l)).length;
  const lines = text.split('\n').filter((l) => l.trim()).length || 1;
  const prosey = dialogueLines / lines > 0.08 || (item.wordCount > 1500 && (text.match(/\n\n/g)?.length ?? 0) > 10 && h2 < 4);

  // explicit front matter type from another Inkwell/Obsidian-ish project
  const fmType = typeof item.frontMatter['type'] === 'string' ? (item.frontMatter['type'] as string) : undefined;
  if (fmType && (ROLES as readonly string[]).includes(fmType)) return { role: fmType as Role, confidence: 0.95, reason: 'front matter type', ...(fmType === 'chapter' ? chapterTitle(item) : {}) };

  // directory context: ancestors of the file (archives flattened), nearest first
  const dirs = item.rel.replace(/!\//g, '/').split('/').slice(0, -1).reverse();
  const nearestHint = dirs.map((d) => DIR_HINTS.find((h) => h.re.test(d))).find(Boolean);
  const versionDir = dirs.find((d) => VERSION_DIR.test(d) && !CHAPTER_DIR.test(d));
  const bookDir = dirs.find((d) => BOOK_DIR.test(d));
  const chapterName = /(^|[\s_\-/])ch(apter)?[\s_\-]?\d+/i.test(item.name) || /^(prologue|epilogue)/i.test(item.name);

  // a chapter-named file inside summaries/outlines/continuity/analysis is that kind of document, not prose
  if (nearestHint && nearestHint.role !== 'character' && nearestHint.role !== 'world' && nearestHint.role !== 'research' && (chapterName || inChaptersDir || !prosey)) {
    if (nearestHint.role === 'ignore') return { role: 'ignore', confidence: 0.8, reason: nearestHint.reason };
    if (nearestHint.role === 'attachment') return { role: 'attachment', confidence: 0.85, reason: nearestHint.reason };
    const groupDir = dirs.find((d) => nearestHint.re.test(d))!;
    const title = item.headings.find((h) => h.level === 1)?.text ?? prettyTitle(item.name);
    return { role: nearestHint.role, confidence: 0.85, reason: nearestHint.reason, title, group: prettyTitle(groupDir).toLowerCase().replace(/\s+/g, '-'), ...(versionDir ? { version: prettyVersion(versionDir) } : {}) };
  }
  if (nearestHint && (nearestHint.role === 'research') && !chapterName) {
    return { role: 'research', confidence: 0.8, reason: nearestHint.reason, title: item.headings.find((h) => h.level === 1)?.text ?? prettyTitle(item.name), group: prettyTitle(dirs.find((d) => nearestHint.re.test(d))!).toLowerCase().replace(/\s+/g, '-') };
  }

  // chapters
  if (inChaptersDir || chapterName || (nearestHint?.role === 'research' && chapterName && prosey)) {
    const ct = chapterTitle(item);
    // a long chapter-like file that itself contains "### Chapter N" headings is a whole short book
    const inner = item.headings.filter((h) => /^chapter\s+\d+/i.test(h.text));
    if (inner.length >= 3 && item.wordCount > 4000) {
      const fileTitle = prettyTitle(item.name.replace(/[_\s-]*ch(apters?)?[_\s-]*\d+([_\s-]*(to|-)[_\s-]*\d+)?/i, ''));
      return { role: 'chapters-collection', confidence: 0.85, reason: `contains ${inner.length} chapter headings — a whole manuscript copy`, splitLevel: inner[0]!.level, title: fileTitle, version: versionDir ? prettyVersion(versionDir) : prettyTitle(item.name), bookHint: fileTitle, ...(bookDir ? { book: prettyTitle(bookDir) } : {}) };
    }
    return {
      role: 'chapter',
      confidence: inChaptersDir ? 0.95 : 0.85,
      reason: versionDir ? `chapter from an older/alternative copy (${versionDir})` : inChaptersDir ? 'inside a chapters directory' : 'named like a chapter',
      ...ct,
      // books only when a folder is explicitly named like one; everything else is one book with several versions
      ...(bookDir ? { book: prettyTitle(bookDir) } : {}),
      ...(versionDir ? { version: prettyVersion(versionDir) } : {}),
    };
  }
  // non-chapter files in a versioned/backup folder: keep, but as notes grouped by that folder
  if (versionDir && !nearestHint) {
    return { role: 'notes', confidence: 0.6, reason: `inside an older copy (${versionDir})`, title: item.headings.find((h) => h.level === 1)?.text ?? prettyTitle(item.name), group: prettyTitle(versionDir).toLowerCase().replace(/\s+/g, '-') };
  }
  if (nearestHint && (nearestHint.role === 'character' || nearestHint.role === 'world')) {
    if (nearestHint.role === 'character' && h2 >= 2) return { role: 'characters-collection', confidence: 0.85, reason: nearestHint.reason, splitLevel: 2, title: prettyTitle(item.name) };
    return { role: nearestHint.role, confidence: 0.8, reason: nearestHint.reason, title: item.headings.find((h) => h.level === 1)?.text ?? prettyTitle(item.name) };
  }

  for (const r of NAME_RULES) {
    if (!r.re.test(item.name) && !r.re.test(relLower)) continue;
    let role = r.role;
    let splitLevel: number | undefined;
    if (role === 'characters-collection' || role === 'locations-collection') {
      if (h2 >= 2) splitLevel = 2;
      else if (h1 >= 2) splitLevel = 1;
      else role = role === 'characters-collection' ? 'character' : 'location';
    }
    if (role === 'decision-log' && h2 >= 2) splitLevel = 2;
    return { role, confidence: r.conf, reason: r.reason, ...(splitLevel ? { splitLevel } : {}), title: item.headings.find((h) => h.level === 1)?.text ?? prettyTitle(item.name) };
  }

  // prose with no name hints → probably a chapter or a standalone story
  if (prosey && item.wordCount > 800) {
    const inner = item.headings.filter((h) => /^chapter\s+\d+/i.test(h.text));
    if (inner.length >= 3) {
      const fileTitle = prettyTitle(item.name);
      return { role: 'chapters-collection', confidence: 0.8, reason: 'long prose containing chapter headings', splitLevel: inner[0]!.level, title: fileTitle, version: prettyTitle(item.name), bookHint: fileTitle };
    }
    return { role: 'chapter', confidence: 0.55, reason: 'reads like prose', ...chapterTitle(item) };
  }
  void all;
  return { role: 'notes', confidence: 0.4, reason: 'unclear — defaulting to notes', title: item.headings.find((h) => h.level === 1)?.text ?? prettyTitle(item.name) };
}

const LlmSchema = z.object({
  items: z.array(
    z.object({
      id: z.string(),
      role: z.enum(ROLES),
      confidence: z.number().min(0).max(1),
      reason: z.string(),
      title: z.string().nullable(),
      number: z.number().int().nullable(),
      book: z.string().nullable(),
      splitLevel: z.number().int().min(1).max(3).nullable(),
    }),
  ),
});

/** Ask the fast model about the items the heuristics were unsure of. */
export async function llmClassify(client: OpenAI, model: string, items: SourceItem[], current: Map<string, Classification>): Promise<void> {
  const unsure = items.filter((i) => (current.get(i.id)?.confidence ?? 0) < 0.7 && i.text !== undefined);
  if (!unsure.length) return;
  for (let i = 0; i < unsure.length; i += 12) {
    const batch = unsure.slice(i, i + 12);
    const desc = batch
      .map((it) => `### ${it.id}\npath: ${it.rel}\nwords: ${it.wordCount}\nheadings: ${it.headings.slice(0, 12).map((h) => '#'.repeat(h.level) + ' ' + h.text).join(' | ')}\nheuristic: ${current.get(it.id)?.role} (${current.get(it.id)?.reason})\n---\n${(it.text ?? '').slice(0, 1500)}\n`)
      .join('\n');
    try {
      const res = await client.responses.parse({
        model,
        instructions: `Classify files from a novelist's messy project folder into Inkwell roles. Roles: chapter (one chapter of prose), chapters-collection (one file holding a whole book with chapter headings; give splitLevel), outline, character / characters-collection (many ## entries; give splitLevel), location / locations-collection, technology (specs, ships, machines), world (setting, history, governance, culture), faction (organizations), timeline, decision-log, open-questions, ai-instructions (rules for the AI/author), notes, research (external reference), conversation-export (AI chat transcript), attachment, ignore (empty/junk). Prefer specific roles over notes. Return one entry per id.`,
        input: desc,
        text: { format: zodTextFormat(LlmSchema, 'classification') },
        store: false,
      });
      for (const r of res.output_parsed?.items ?? []) {
        const prev = current.get(r.id);
        if (!prev) continue;
        if (r.confidence >= prev.confidence) current.set(r.id, { ...prev, role: r.role, confidence: r.confidence, reason: `AI: ${r.reason}`, ...(r.title ? { title: r.title } : {}), ...(r.number !== null ? { number: r.number } : {}), ...(r.splitLevel ? { splitLevel: r.splitLevel } : {}) }); // book assignment stays with the directory heuristics: a stray guess would create an empty extra book
      }
    } catch {
      /* keep heuristics */
    }
  }
}
