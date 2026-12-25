import path from 'node:path';
import YAML from 'yaml';
import {
  AI_INSTRUCTIONS_FILE,
  BOOK_MANIFEST_FILE,
  BookManifestSchema,
  ManuscriptManifestSchema,
  MANUSCRIPT_MANIFEST_FILE,
  MAIN_CONVERSATION_FILE,
  PROJECT_MANIFEST_FILE,
  PROJECT_SCHEMA_VERSION,
  ProjectManifestSchema,
  SectionManifestSchema,
  SECTION_MANIFEST_FILE,
  type BookManifest,
  type DocumentType,
  type ManuscriptManifest,
  type ProjectManifest,
  type SectionManifest,
  chapterFileStem,
  frontMatterSchemaFor,
  newId,
  slugify,
  type AuthorityTier,
} from '@inkwell/shared';
import { ProjectFS, NotFoundError } from '../fs/projectfs.js';
import { classifyPath, deriveTier } from './classify.js';
import { countWords, firstHeading, parseFrontMatter, serializeFrontMatter } from './frontmatter.js';

export interface DocumentRecord {
  id: string;
  path: string;
  type: DocumentType;
  section: string;
  subsection: string;
  title: string;
  status?: string | undefined;
  tier: AuthorityTier;
  bookId?: string | undefined;
  manuscriptId?: string | undefined;
  isCurrentManuscript: boolean;
  number?: number | undefined;
  frontMatter: Record<string, unknown>;
  revision: string;
  size: number;
  mtimeNs: bigint;
  wordCount: number;
  warnings: string[];
}

export interface BookRecord {
  slug: string;
  path: string;
  manifest: BookManifest;
  manuscripts: ManuscriptRecord[];
}

export interface ManuscriptRecord {
  slug: string;
  path: string;
  manifest: ManuscriptManifest;
  /** Chapter paths in authoritative order. */
  chapterPaths: string[];
}

export interface ProjectScan {
  manifest: ProjectManifest;
  books: BookRecord[];
  documents: DocumentRecord[];
  /** Non-Markdown files (attachments, research PDFs, images…). */
  assets: { path: string; size: number; mtimeNs: bigint; revision?: string }[];
  warnings: string[];
  /** Files the scan rewrote (id assignment, order repair). */
  repaired: string[];
}

export interface CreateProjectOptions {
  title: string;
  author?: string;
  firstBookTitle?: string;
  language?: string;
}

const DEFAULT_AI_INSTRUCTIONS = `---
id: __ID__
type: instructions
title: AI Instructions
---

# Standing instructions for the AI

These instructions are sent with every AI request in this project. Edit freely.

- Point of view / tense rules:
- Style rules:
- Canon that must never change:
- Things to avoid:
`;

const DEFAULT_GITIGNORE = `exports/
.inkwell/trash/
*.tmp
`;

export class ProjectModel {
  constructor(readonly fs: ProjectFS) {}

  // ---------- manifests ----------

  async readProjectManifest(): Promise<ProjectManifest> {
    const { text } = await this.fs.readText(PROJECT_MANIFEST_FILE);
    return ProjectManifestSchema.parse(YAML.parse(text));
  }

  async writeProjectManifest(m: ProjectManifest, baseRevision?: string): Promise<void> {
    await this.fs.writeText(PROJECT_MANIFEST_FILE, YAML.stringify(m), baseRevision ? { baseRevision } : {});
  }

  async readBookManifest(bookPath: string): Promise<BookManifest> {
    const { text } = await this.fs.readText(`${bookPath}/${BOOK_MANIFEST_FILE}`);
    return BookManifestSchema.parse(YAML.parse(text));
  }

  async writeBookManifest(bookPath: string, m: BookManifest): Promise<void> {
    await this.fs.writeText(`${bookPath}/${BOOK_MANIFEST_FILE}`, YAML.stringify(m));
  }

  async readManuscriptManifest(msPath: string): Promise<ManuscriptManifest> {
    const { text } = await this.fs.readText(`${msPath}/${MANUSCRIPT_MANIFEST_FILE}`);
    return ManuscriptManifestSchema.parse(YAML.parse(text));
  }

  async writeManuscriptManifest(msPath: string, m: ManuscriptManifest): Promise<void> {
    await this.fs.writeText(`${msPath}/${MANUSCRIPT_MANIFEST_FILE}`, YAML.stringify(m));
  }

  async readSectionManifest(sectionPath: string): Promise<SectionManifest | null> {
    try {
      const { text } = await this.fs.readText(`${sectionPath}/${SECTION_MANIFEST_FILE}`);
      return SectionManifestSchema.parse(YAML.parse(text) ?? {});
    } catch (err) {
      if (err instanceof NotFoundError) return null;
      throw err;
    }
  }

  // ---------- creation ----------

  static async create(root: string, opts: CreateProjectOptions): Promise<ProjectModel> {
    const pfs = new ProjectFS(root);
    await (await import('node:fs/promises')).mkdir(root, { recursive: true });
    await pfs.init();
    const model = new ProjectModel(pfs);
    const now = new Date().toISOString();

    const bookTitle = opts.firstBookTitle ?? opts.title;
    const bookId = newId('book');
    const msId = newId('manuscript');
    const bookSlug = slugify(bookTitle);
    const bookPath = `books/${bookSlug}`;
    const msPath = `${bookPath}/manuscripts/v1-first-draft`;

    const manifest: ProjectManifest = {
      inkwell: PROJECT_SCHEMA_VERSION,
      id: newId('project'),
      title: opts.title,
      created: now,
      currentBook: bookId,
      defaults: { language: opts.language ?? 'en' },
      sections: [],
      ...(opts.author ? { author: opts.author } : {}),
    };

    for (const dir of [
      'bible/characters',
      'bible/locations',
      'bible/technology',
      'bible/world',
      'timeline/events',
      'decisions',
      'notes',
      'research',
      'scratchpad/inbox',
      'conversations',
      'attachments',
      'publishing/presets',
      'imports',
      `${bookPath}/outlines`,
      msPath,
    ]) {
      await pfs.mkdir(dir);
    }

    await model.writeProjectManifest(manifest);
    await model.writeBookManifest(bookPath, {
      id: bookId,
      title: bookTitle,
      order: 1,
      status: 'drafting',
      currentManuscript: msId,
    });
    await model.writeManuscriptManifest(msPath, { id: msId, name: 'v1 first draft', created: now, chapters: [] });
    await pfs.writeText(AI_INSTRUCTIONS_FILE, DEFAULT_AI_INSTRUCTIONS.replace('__ID__', newId('instructions')));
    await pfs.writeText(
      MAIN_CONVERSATION_FILE,
      serializeFrontMatter(
        { id: newId('conversation'), type: 'conversation', title: 'Main', created: now, archived: false, pinned: [], excluded: [] },
        '',
      ),
    );
    await pfs.writeText('.gitignore', DEFAULT_GITIGNORE);
    return model;
  }

  static async isProject(root: string): Promise<boolean> {
    const pfs = new ProjectFS(root);
    try {
      await pfs.init();
      const { text } = await pfs.readText(PROJECT_MANIFEST_FILE);
      ProjectManifestSchema.parse(YAML.parse(text));
      return true;
    } catch {
      return false;
    }
  }

  // ---------- documents ----------

  /**
   * Parse a Markdown file into a DocumentRecord. Never throws for content
   * problems: malformed metadata yields warnings and sensible defaults.
   */
  async readDocument(
    relPath: string,
    ctx: { currentManuscriptPaths: Set<string>; msIdByPath: Map<string, string>; bookIdByPath: Map<string, string>; sectionAuthority: Map<string, 'canon' | 'notes'> },
  ): Promise<{ record: DocumentRecord; body: string; needsIdWrite: boolean }> {
    const { text, revision } = await this.fs.readText(relPath);
    const st = await this.fs.stat(relPath);
    const parsed = parseFrontMatter(text);
    const info = classifyPath(relPath);
    const warnings: string[] = [];
    if (parsed.error) warnings.push(parsed.error);

    const data = { ...parsed.data };
    let needsIdWrite = false;
    const implied = info.impliedType ?? 'custom';
    let type = (typeof data['type'] === 'string' ? (data['type'] as string) : implied) as DocumentType;
    const schema = frontMatterSchemaFor(type);

    if (typeof data['id'] !== 'string') {
      data['id'] = newId(idKindFor(type));
      needsIdWrite = true;
    }
    if (typeof data['title'] !== 'string' || !data['title']) {
      data['title'] =
        (typeof data['name'] === 'string' && data['name']) ||
        firstHeading(parsed.body) ||
        titleFromFileName(relPath);
    }
    data['type'] = type;

    const result = schema.safeParse(data);
    let fm: Record<string, unknown> = data;
    if (!result.success) {
      warnings.push(...result.error.issues.map((i) => `${i.path.join('.')}: ${i.message}`));
      type = implied;
    } else {
      fm = { ...data, ...(result.data as Record<string, unknown>) };
    }

    const msPath = info.manuscriptSlug ? `books/${info.bookSlug}/manuscripts/${info.manuscriptSlug}` : undefined;
    const bookPath = info.bookSlug ? `books/${info.bookSlug}` : undefined;
    const isCurrent = msPath ? ctx.currentManuscriptPaths.has(msPath) : false;
    const status = typeof fm['status'] === 'string' ? (fm['status'] as string) : undefined;

    const record: DocumentRecord = {
      id: fm['id'] as string,
      path: relPath,
      type,
      section: info.section,
      subsection: info.subsection,
      title: fm['title'] as string,
      status,
      tier: deriveTier({
        type,
        section: info.section,
        status,
        authority: typeof fm['authority'] === 'string' ? (fm['authority'] as string) : undefined,
        isCurrentManuscript: isCurrent,
        sectionAuthority: ctx.sectionAuthority.get(info.section),
      }),
      bookId: bookPath ? ctx.bookIdByPath.get(bookPath) : undefined,
      manuscriptId: msPath ? ctx.msIdByPath.get(msPath) : undefined,
      isCurrentManuscript: isCurrent,
      number: typeof fm['number'] === 'number' ? (fm['number'] as number) : undefined,
      frontMatter: fm,
      revision,
      size: st?.size ?? text.length,
      mtimeNs: st?.mtimeNs ?? 0n,
      wordCount: countWords(parsed.body),
      warnings,
    };
    return { record, body: parsed.body, needsIdWrite };
  }

  /** Write a document, preserving unknown front-matter keys. */
  async writeDocument(
    relPath: string,
    frontMatter: Record<string, unknown>,
    body: string,
    baseRevision?: string | null,
  ): Promise<{ revision: string }> {
    const text = serializeFrontMatter(frontMatter, body);
    const r = await this.fs.writeText(relPath, text, baseRevision !== undefined ? { baseRevision } : {});
    return { revision: r.revision };
  }

  // ---------- scan ----------

  async scan(opts: { repair?: boolean } = {}): Promise<ProjectScan> {
    const repair = opts.repair ?? true;
    const warnings: string[] = [];
    const repaired: string[] = [];
    const manifest = await this.readProjectManifest();

    // books + manuscripts
    const books: BookRecord[] = [];
    const currentManuscriptPaths = new Set<string>();
    const msIdByPath = new Map<string, string>();
    const bookIdByPath = new Map<string, string>();
    const bookDirs = (await this.fs.exists('books')) ? await this.fs.readdir('books') : [];
    for (const bd of bookDirs) {
      if (bd.kind !== 'dir') continue;
      let bm: BookManifest;
      try {
        bm = await this.readBookManifest(bd.path);
      } catch (err) {
        if (err instanceof NotFoundError) {
          bm = { id: newId('book'), title: titleFromFileName(bd.path), status: 'drafting' };
          if (repair) {
            await this.writeBookManifest(bd.path, bm);
            repaired.push(`${bd.path}/${BOOK_MANIFEST_FILE}`);
          }
        } else {
          warnings.push(`${bd.path}: ${(err as Error).message}`);
          continue;
        }
      }
      bookIdByPath.set(bd.path, bm.id);
      const manuscripts: ManuscriptRecord[] = [];
      const msRoot = `${bd.path}/manuscripts`;
      const msDirs = (await this.fs.exists(msRoot)) ? await this.fs.readdir(msRoot) : [];
      for (const md of msDirs) {
        if (md.kind !== 'dir') continue;
        let mm: ManuscriptManifest;
        try {
          mm = await this.readManuscriptManifest(md.path);
        } catch (err) {
          if (err instanceof NotFoundError) {
            mm = { id: newId('manuscript'), name: titleFromFileName(md.path), created: new Date().toISOString(), chapters: [] };
            if (repair) {
              await this.writeManuscriptManifest(md.path, mm);
              repaired.push(`${md.path}/${MANUSCRIPT_MANIFEST_FILE}`);
            }
          } else {
            warnings.push(`${md.path}: ${(err as Error).message}`);
            continue;
          }
        }
        msIdByPath.set(md.path, mm.id);
        manuscripts.push({ slug: path.posix.basename(md.path), path: md.path, manifest: mm, chapterPaths: [] });
      }
      if (!bm.currentManuscript && manuscripts.length) {
        bm.currentManuscript = manuscripts[manuscripts.length - 1]!.manifest.id;
        if (repair) {
          await this.writeBookManifest(bd.path, bm);
          repaired.push(`${bd.path}/${BOOK_MANIFEST_FILE}`);
        }
      }
      for (const ms of manuscripts) if (ms.manifest.id === bm.currentManuscript) currentManuscriptPaths.add(ms.path);
      books.push({ slug: path.posix.basename(bd.path), path: bd.path, manifest: bm, manuscripts });
    }

    // section authority overrides
    const sectionAuthority = new Map<string, 'canon' | 'notes'>();
    for (const e of await this.fs.readdir('')) {
      if (e.kind !== 'dir') continue;
      const sm = await this.readSectionManifest(e.path).catch(() => null);
      if (sm?.authority) sectionAuthority.set(e.path, sm.authority);
    }

    // documents
    const documents: DocumentRecord[] = [];
    const assets: ProjectScan['assets'] = [];
    const ctx = { currentManuscriptPaths, msIdByPath, bookIdByPath, sectionAuthority };
    for (const f of await this.fs.walk()) {
      const base = path.posix.basename(f.path);
      const info = classifyPath(f.path);
      if (info.isManifest || base === '.gitignore') continue;
      if (!info.isMarkdown) {
        assets.push({ path: f.path, size: f.size, mtimeNs: f.mtimeNs });
        continue;
      }
      try {
        const { record, body, needsIdWrite } = await this.readDocument(f.path, ctx);
        if (needsIdWrite && repair) {
          const r = await this.writeDocument(f.path, record.frontMatter, body, record.revision);
          record.revision = r.revision;
          repaired.push(f.path);
        }
        documents.push(record);
      } catch (err) {
        warnings.push(`${f.path}: ${(err as Error).message}`);
      }
    }

    // chapter ordering repair per manuscript
    for (const book of books) {
      for (const ms of book.manuscripts) {
        const chapters = documents.filter((d) => d.type === 'chapter' && d.path.startsWith(ms.path + '/'));
        const byId = new Map(chapters.map((c) => [c.id, c]));
        const ordered: string[] = [];
        for (const id of ms.manifest.chapters) if (byId.has(id)) ordered.push(id);
        const missing = chapters
          .filter((c) => !ordered.includes(c.id))
          .sort((a, b) => a.path.localeCompare(b.path, undefined, { numeric: true }));
        for (const c of missing) ordered.push(c.id);
        const changed = ordered.length !== ms.manifest.chapters.length || ordered.some((id, i) => ms.manifest.chapters[i] !== id);
        if (changed) {
          ms.manifest.chapters = ordered;
          if (repair) {
            await this.writeManuscriptManifest(ms.path, ms.manifest);
            repaired.push(`${ms.path}/${MANUSCRIPT_MANIFEST_FILE}`);
          }
        }
        ms.chapterPaths = ordered.map((id) => byId.get(id)!.path);
      }
    }

    return { manifest, books, documents, assets, warnings, repaired };
  }

  // ---------- chapter helpers ----------

  async createChapter(
    msPath: string,
    opts: { title: string; number?: number; body?: string; insertAfterId?: string },
  ): Promise<{ path: string; id: string; revision: string }> {
    const mm = await this.readManuscriptManifest(msPath);
    const id = newId('chapter');
    let stem = chapterFileStem(opts.number, opts.title);
    let rel = `${msPath}/${stem}.md`;
    let n = 2;
    while (await this.fs.exists(rel)) rel = `${msPath}/${stem}-${n++}.md`;
    const fm: Record<string, unknown> = {
      id,
      type: 'chapter',
      title: opts.title,
      created: new Date().toISOString(),
      status: 'draft',
      ...(opts.number !== undefined ? { number: opts.number } : {}),
    };
    const { revision } = await this.writeDocument(rel, fm, opts.body ?? '', null);
    const idx = opts.insertAfterId ? mm.chapters.indexOf(opts.insertAfterId) : -1;
    if (idx >= 0) mm.chapters.splice(idx + 1, 0, id);
    else mm.chapters.push(id);
    await this.writeManuscriptManifest(msPath, mm);
    return { path: rel, id, revision };
  }

  /** Duplicate a manuscript version: new chapter ids, `derivedFrom` lineage, `basedOn` manifest link. */
  async duplicateManuscript(bookPath: string, fromMsPath: string, newName: string): Promise<{ path: string; id: string }> {
    const from = await this.readManuscriptManifest(fromMsPath);
    const slug = slugify(newName);
    const toPath = `${bookPath}/manuscripts/${slug}`;
    if (await this.fs.exists(toPath)) throw new Error(`Manuscript version "${newName}" already exists`);
    await this.fs.mkdir(toPath);
    const idMap = new Map<string, string>();
    const files = (await this.fs.readdir(fromMsPath)).filter((f) => f.kind === 'file' && f.path.endsWith('.md'));
    for (const f of files) {
      const { text } = await this.fs.readText(f.path);
      const parsed = parseFrontMatter(text);
      const oldId = typeof parsed.data['id'] === 'string' ? (parsed.data['id'] as string) : undefined;
      const newChId = newId('chapter');
      if (oldId) idMap.set(oldId, newChId);
      const fm = { ...parsed.data, id: newChId, ...(oldId ? { derivedFrom: oldId } : {}) };
      await this.writeDocument(`${toPath}/${path.posix.basename(f.path)}`, fm, parsed.body, null);
    }
    const id = newId('manuscript');
    await this.writeManuscriptManifest(toPath, {
      id,
      name: newName,
      created: new Date().toISOString(),
      basedOn: from.id,
      chapters: from.chapters.map((c) => idMap.get(c) ?? c).filter((c) => [...idMap.values()].includes(c)),
    });
    return { path: toPath, id };
  }

  async setCurrentManuscript(bookPath: string, manuscriptId: string): Promise<void> {
    const bm = await this.readBookManifest(bookPath);
    bm.currentManuscript = manuscriptId;
    await this.writeBookManifest(bookPath, bm);
  }
}

function idKindFor(type: DocumentType) {
  switch (type) {
    case 'chapter':
      return 'chapter';
    case 'character':
      return 'character';
    case 'location':
      return 'location';
    case 'technology':
      return 'technology';
    case 'world':
      return 'world';
    case 'faction':
      return 'faction';
    case 'event':
      return 'event';
    case 'decision':
      return 'decision';
    case 'note':
      return 'note';
    case 'research':
      return 'research';
    case 'scratch':
      return 'scratch';
    case 'inbox':
      return 'inbox';
    case 'outline':
      return 'outline';
    case 'conversation':
      return 'conversation';
    case 'instructions':
      return 'instructions';
    default:
      return 'custom';
  }
}

export function titleFromFileName(relPath: string): string {
  const base = path.posix.basename(relPath).replace(/\.[^.]+$/, '');
  return base
    .replace(/^\d+[-_.\s]*/, '')
    .replace(/[-_]+/g, ' ')
    .replace(/\s+/g, ' ')
    .trim()
    .replace(/\b\w/g, (c) => c.toUpperCase()) || base;
}
