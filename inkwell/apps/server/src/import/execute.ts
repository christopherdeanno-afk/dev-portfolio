import fs from 'node:fs/promises';
import path from 'node:path';
import YAML from 'yaml';
import { MANUSCRIPT_MANIFEST_FILE, newId, slugify, type DocumentType } from '@inkwell/shared';
import { ProjectFS } from '../fs/projectfs.js';
import { History } from '../history/history.js';
import { parseFrontMatter, serializeFrontMatter } from '../model/frontmatter.js';
import { ProjectModel } from '../model/project.js';
import type { ProjectContext } from '../project/context.js';
import type { ImportPlan, PlannedDoc } from './plan.js';

export interface ManifestEntry {
  id: string;
  source: string;
  hash?: string;
  role: string;
  dest: string;
  state: 'written' | 'skipped' | 'excluded' | 'failed';
  transforms: string[];
  error?: string;
}

export interface ImportManifest {
  importId: string;
  source: string;
  started: string;
  finished?: string;
  state: 'running' | 'complete' | 'failed';
  target: { root: string; mode: 'new-project' | 'into-project' };
  entries: ManifestEntry[];
  warnings: string[];
}

export interface ExecuteOptions {
  plan: ImportPlan;
  /** new project: create here (directory must not be an existing project) */
  newProject?: { root: string; title: string; author?: string };
  /** import into the open project */
  into?: ProjectContext;
  onProgress?: (done: number, total: number, msg: string) => void;
}

const idKind = (type: string) => (['chapter', 'character', 'location', 'technology', 'world', 'faction', 'event', 'decision', 'note', 'research', 'scratch', 'inbox', 'outline', 'instructions'] as const).find((k) => k === type) ?? 'custom';

/**
 * Write the plan into a project. Never touches the source. Produces
 * imports/<id>-manifest.yaml first (state running) and finalizes it last so an
 * interrupted import is visible and resumable by hash.
 */
export async function executePlan(o: ExecuteOptions): Promise<{ root: string; manifestPath: string; written: number }> {
  const { plan } = o;
  let pfs: ProjectFS;
  let model: ProjectModel;
  let root: string;
  let history: History | null = null;
  const mode: ImportManifest['target']['mode'] = o.into ? 'into-project' : 'new-project';

  if (o.newProject) {
    root = path.resolve(o.newProject.root);
    if (await ProjectModel.isProject(root)) throw new Error('Target is already an Inkwell project');
    const firstBook = plan.books[0]?.title ?? o.newProject.title;
    model = await ProjectModel.create(root, { title: o.newProject.title, ...(o.newProject.author ? { author: o.newProject.author } : {}), firstBookTitle: firstBook });
    pfs = model.fs;
    // the default v1 manuscript is replaced by the imported one below
    history = new History(root, { location: 'project' });
    await history.init();
  } else if (o.into) {
    pfs = o.into.fs;
    model = o.into.model;
    root = o.into.root;
    await o.into.history.flush();
  } else throw new Error('Specify newProject or into');

  const manifest: ImportManifest = { importId: plan.id, source: plan.source, started: new Date().toISOString(), state: 'running', target: { root, mode }, entries: [], warnings: [...plan.warnings] };
  const manifestPath = `imports/${plan.createdAt.slice(0, 10)}-${plan.id.slice(-8)}-manifest.yaml`;
  const writeManifest = () => pfs.writeText(manifestPath, YAML.stringify(manifest));
  await pfs.mkdir('imports');
  await writeManifest();

  // previously imported hashes (idempotent re-runs)
  const seenHashes = new Set<string>();
  for (const f of await pfs.walk('imports')) {
    if (!f.path.endsWith('-manifest.yaml') || f.path === manifestPath) continue;
    try {
      const m = YAML.parse((await pfs.readText(f.path)).text) as ImportManifest;
      for (const e of m.entries) if (e.state === 'written' && e.hash) seenHashes.add(e.hash);
    } catch {
      /* ignore */
    }
  }

  // books & manuscripts
  const scan0 = await model.scan({ repair: false });
  // key: `${bookSlug}/${versionSlug}`
  const bookPaths = new Map<string, { path: string; msPath: string; chapters: string[]; chapterIds: Map<string, string>; bookSlug: string; version: string }>();
  for (const b of plan.books) {
    const existing = scan0.books.find((x) => x.manifest.title.toLowerCase() === b.title.toLowerCase() || x.slug === b.slug);
    let bookPath = existing?.path ?? `books/${b.slug}`;
    if (!existing) {
      if (o.newProject && scan0.books.length === 1 && bookPaths.size === 0 && scan0.books[0]!.manifest.title === (plan.books[0]?.title ?? '')) bookPath = scan0.books[0]!.path;
      else {
        await pfs.mkdir(`${bookPath}/outlines`);
        await model.writeBookManifest(bookPath, { id: newId('book'), title: b.title, order: scan0.books.length + bookPaths.size + 1, status: 'drafting' });
      }
    }
    for (const ver of b.versions.length ? b.versions : ['imported']) {
      const msPath = `${bookPath}/manuscripts/${ver}`;
      if (!(await pfs.exists(`${msPath}/${MANUSCRIPT_MANIFEST_FILE}`))) {
        await pfs.mkdir(msPath);
        await model.writeManuscriptManifest(msPath, { id: newId('manuscript'), name: ver === 'imported' ? 'imported' : ver.replace(/-/g, ' '), created: new Date().toISOString(), notes: ver === 'imported' ? `Imported from ${plan.source}` : `Older/alternative copy imported from ${plan.source} (${ver})`, chapters: [] });
      }
      bookPaths.set(`${b.slug}/${ver}`, { path: bookPath, msPath, chapters: [], chapterIds: new Map(), bookSlug: b.slug, version: ver });
    }
  }

  const docs = plan.docs.filter((d) => d.include);
  let done = 0;
  let written = 0;
  for (const d of plan.docs) {
    if (!d.include) {
      manifest.entries.push({ id: d.id, source: d.sourceRel, role: d.role, dest: '', state: 'excluded', transforms: [] });
      continue;
    }
    o.onProgress?.(++done, docs.length, d.dest);
    const hash = (d.frontMatter['imported'] as { hash?: string } | undefined)?.hash;
    const entry: ManifestEntry = { id: d.id, source: d.sourceRel, ...(hash ? { hash } : {}), role: d.role, dest: d.dest, state: 'written', transforms: [] };
    try {
      if (hash && seenHashes.has(hash) && !d.splitFrom) {
        entry.state = 'skipped';
        entry.transforms.push('already imported (same content hash)');
        manifest.entries.push(entry);
        continue;
      }
      if (d.copyFrom) {
        const target = await pfs.resolve(d.dest);
        await fs.mkdir(path.dirname(target), { recursive: true });
        await fs.copyFile(d.copyFrom, target);
        entry.transforms.push('copied');
      } else if (d.type === 'instructions') {
        let existing = '';
        try {
          existing = parseFrontMatter((await pfs.readText('ai-instructions.md')).text).body;
        } catch {
          /* none */
        }
        const merged = `${existing.trim()}\n\n## Imported from ${d.sourceRel}\n\n${(d.body ?? '').trim()}\n`;
        const fm = { id: newId('instructions'), type: 'instructions', title: 'AI Instructions' };
        await pfs.writeText('ai-instructions.md', serializeFrontMatter(fm, merged));
        entry.transforms.push('appended to ai-instructions.md');
      } else {
        const type = (d.type || 'custom') as DocumentType;
        const fm: Record<string, unknown> = { id: newId(idKind(type)), type, title: d.title, created: new Date().toISOString(), ...(d.number !== undefined ? { number: d.number } : {}), ...d.frontMatter };
        const dest = d.dest;
        if (await pfs.exists(dest)) {
          // never overwrite: suffix
          const ext = path.posix.extname(dest);
          d.dest = `${dest.slice(0, -ext.length)}-imported-${plan.id.slice(-4)}${ext}`;
          entry.dest = d.dest;
          entry.transforms.push('renamed to avoid overwriting an existing file');
        }
        await pfs.writeText(d.dest, serializeFrontMatter(fm, d.body ?? ''));
        if (d.splitFrom) entry.transforms.push(`split from ${d.sourceRel} at "${d.splitFrom.heading}"`);
        if (d.type === 'chapter' && d.book) {
          const slug = plan.books.find((b) => b.title === d.book)?.slug ?? slugify(d.book);
          const key = `${slug}/${d.version ?? 'imported'}`;
          bookPaths.get(key)?.chapters.push(fm['id'] as string);
          bookPaths.get(key)?.chapterIds.set(d.dest, fm['id'] as string);
        }
      }
      written++;
    } catch (err) {
      entry.state = 'failed';
      entry.error = (err as Error).message;
    }
    manifest.entries.push(entry);
    if (done % 10 === 0) await writeManifest();
  }

  // chapter order per imported manuscript: prologues (no number) first, then by number, then plan order
  for (const [, b] of bookPaths) {
    const mm = await model.readManuscriptManifest(b.msPath);
    const byId = new Map(b.chapters.map((id, i) => [id, i]));
    const planned = plan.docs.filter((d) => d.include && d.type === 'chapter' && d.dest.startsWith(b.msPath + '/'));
    const idFor = (d: PlannedDoc) => b.chapterIds.get(d.dest);
    const sorted = [...b.chapters].sort((x, y) => {
      const dx = planned.find((d) => idFor(d) === x);
      const dy = planned.find((d) => idFor(d) === y);
      const nx = dx?.number ?? -1;
      const ny = dy?.number ?? -1;
      return nx - ny || (byId.get(x) ?? 0) - (byId.get(y) ?? 0);
    });
    mm.chapters = [...new Set([...mm.chapters, ...sorted])];
    await model.writeManuscriptManifest(b.msPath, mm);
    const bm = await model.readBookManifest(b.path);
    // the main imported version is current; backups/rewrites are historical unless they are the only copy
    const versionsOfBook = [...bookPaths.values()].filter((x) => x.bookSlug === b.bookSlug);
    const isMain = b.version === 'imported' || (versionsOfBook.length === 1);
    if (!bm.currentManuscript || (o.newProject && isMain)) {
      bm.currentManuscript = mm.id;
      await model.writeBookManifest(b.path, bm);
    }
  }
  // drop the empty default manuscript created by ProjectModel.create when we imported into that book
  if (o.newProject) {
    for (const [, b] of bookPaths) {
      const dirs = await pfs.readdir(`${b.path}/manuscripts`);
      for (const dir of dirs) {
        if (dir.kind !== 'dir' || [...bookPaths.values()].some((x) => x.msPath === dir.path)) continue;
        const files = await pfs.readdir(dir.path);
        if (files.every((f) => f.path.endsWith(MANUSCRIPT_MANIFEST_FILE))) await fs.rm(await pfs.resolve(dir.path), { recursive: true, force: true });
      }
    }
  }

  await model.scan({ repair: true }); // orders chapters by filename where needed, assigns any missing ids
  manifest.state = 'complete';
  manifest.finished = new Date().toISOString();
  await writeManifest();

  if (history) await history.commitNow('all', { actor: 'system', op: 'import', summary: `import ${written} files from ${path.basename(plan.source)}` });
  else if (o.into) {
    for (const f of await o.into.fs.walk()) o.into.reconciler.expect(f.path, (await o.into.fs.revision(f.path)) ?? '');
    await o.into.commitSafe('all', { actor: 'system', op: 'import', summary: `import ${written} files from ${path.basename(plan.source)}` });
    await o.into.rescan();
  }
  return { root, manifestPath, written };
}

export { type PlannedDoc };
