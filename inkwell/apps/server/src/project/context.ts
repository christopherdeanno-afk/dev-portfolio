import { EventEmitter } from 'node:events';
import path from 'node:path';
import type { Logger } from 'pino';
import { PROJECT_MANIFEST_FILE, type ProjectManifest } from '@inkwell/shared';
import type { Config } from '../config/config.js';
import { appFiles, xdgPaths } from '../config/xdg.js';
import { RevisionConflictError } from '../fs/atomic.js';
import { ProjectFS } from '../fs/projectfs.js';
import { History, type Actor, type CommitMeta } from '../history/history.js';
import { ProjectModel, type ProjectScan } from '../model/project.js';
import { parseFrontMatter } from '../model/frontmatter.js';
import { MemoryFsStateStore, Reconciler, type FsChange, type FsStateStore } from '../watch/reconciler.js';
import { ProjectWatcher } from '../watch/watcher.js';

export interface SaveOptions {
  baseRevision?: string | null;
  actor?: Actor;
  meta?: Partial<CommitMeta>;
  /** Commit immediately instead of debouncing (explicit save, AI writes). */
  immediate?: boolean;
}

export interface SaveResult {
  path: string;
  revision: string;
}

export interface ContextEvents {
  'fs.changes': [FsChange[]];
  'document.saved': [{ path: string; revision: string; actor: Actor }];
  'history.error': [Error];
  'watcher.degraded': [string];
  error: [Error];
}

export interface ProjectContextOptions {
  config: Config;
  log: Logger;
  fsStateStore?: FsStateStore;
  /** Disable watcher/interval (tests). */
  watch?: boolean;
}

/**
 * Everything that belongs to one open project. The isolation boundary: no
 * service here is shared with any other project.
 */
export class ProjectContext extends EventEmitter<ContextEvents> {
  readonly fs: ProjectFS;
  readonly model: ProjectModel;
  readonly history: History;
  readonly reconciler: Reconciler;
  private watcher: ProjectWatcher | null = null;
  private _manifest: ProjectManifest | null = null;
  private _scan: ProjectScan | null = null;
  private openDocs = new Map<string, string>(); // path → last known revision (for editor conflict hints)
  private closed = false;

  private constructor(
    readonly root: string,
    readonly opts: ProjectContextOptions,
    history: History,
    fsStateStore: FsStateStore,
  ) {
    super();
    this.fs = new ProjectFS(root);
    this.model = new ProjectModel(this.fs);
    this.history = history;
    this.reconciler = new Reconciler(this.fs, fsStateStore);
  }

  static async open(root: string, opts: ProjectContextOptions): Promise<ProjectContext> {
    const absRoot = path.resolve(root);
    if (!(await ProjectModel.isProject(absRoot))) throw new Error(`Not an Inkwell project: ${absRoot}`);
    const probe = new ProjectFS(absRoot);
    await probe.init();
    const manifest = await new ProjectModel(probe).readProjectManifest();

    const files = appFiles(xdgPaths());
    const foreign = await History.hasForeignRepo(absRoot);
    const location = opts.config.history.location === 'xdg' || foreign ? 'xdg' : 'project';
    const history = new History(absRoot, {
      location,
      ...(location === 'xdg' ? { xdgGitDir: path.join(files.historyDir, manifest.id, 'history.git') } : {}),
    });

    const ctx = new ProjectContext(absRoot, opts, history, opts.fsStateStore ?? new MemoryFsStateStore());
    await ctx.fs.init();
    ctx._manifest = manifest;
    if (foreign) opts.log.warn({ root: absRoot }, 'project has a foreign .git; using detached history in XDG data dir');
    await history.init();

    await ctx.fs.cleanupTmpFiles();
    ctx.reconciler.on('changes', (changes) => void ctx.onFsChanges(changes));
    ctx.reconciler.on('error', (err) => ctx.emit('error', err));

    // Startup reconcile: catches everything that happened while closed.
    ctx._scan = await ctx.model.scan({ repair: true });
    if (ctx._scan.repaired.length) {
      for (const p of ctx._scan.repaired) ctx.reconciler.expect(p, (await ctx.fs.revision(p)) ?? '');
      await ctx.commitSafe(ctx._scan.repaired, { actor: 'system', op: 'repair', summary: `repair: ${ctx._scan.repaired.length} files` });
    }
    await ctx.reconciler.reconcile('all');
    // Anything uncommitted at open time (external edits while closed) gets recorded.
    await ctx.commitSafe('all', { actor: 'external', op: 'save', summary: 'external changes detected at open' });

    if (opts.watch !== false) {
      ctx.watcher = new ProjectWatcher(absRoot, ctx.reconciler, {
        intervalMs: opts.config.reconcile.intervalSeconds * 1000,
        onDegraded: (reason) => ctx.emit('watcher.degraded', reason),
      });
      await ctx.watcher.start();
    }
    return ctx;
  }

  get manifest(): ProjectManifest {
    if (!this._manifest) throw new Error('context not open');
    return this._manifest;
  }

  get id(): string {
    return this.manifest.id;
  }

  /** Latest scan (refreshed on changes). */
  get scan(): ProjectScan {
    if (!this._scan) throw new Error('context not open');
    return this._scan;
  }

  async rescan(): Promise<ProjectScan> {
    this._scan = await this.model.scan({ repair: true });
    this._manifest = this._scan.manifest;
    if (this._scan.repaired.length) {
      for (const p of this._scan.repaired) this.reconciler.expect(p, (await this.fs.revision(p)) ?? '');
      await this.commitSafe(this._scan.repaired, { actor: 'system', op: 'repair', summary: `repair: ${this._scan.repaired.length} files` });
    }
    return this._scan;
  }

  /**
   * The one save path. Atomic write with base-revision check, history commit
   * with provenance, reconciler expectation, and events.
   */
  async saveText(relPath: string, text: string, opts: SaveOptions = {}): Promise<SaveResult> {
    const actor = opts.actor ?? 'human';
    const norm = this.fs.normalize(relPath);
    if (norm === PROJECT_MANIFEST_FILE) {
      // still allowed, but validate so a bad manifest can never be written
      const YAML = (await import('yaml')).default;
      const { ProjectManifestSchema } = await import('@inkwell/shared');
      ProjectManifestSchema.parse(YAML.parse(text));
    }
    const isNew = !(await this.fs.exists(norm));
    const r = await this.fs.writeText(norm, text, opts.baseRevision !== undefined ? { baseRevision: opts.baseRevision } : {});
    this.reconciler.expect(norm, r.revision);
    this.openDocs.set(norm, r.revision);

    const meta: CommitMeta = { actor, op: isNew ? 'create' : 'save', ...opts.meta };
    if (actor === 'human' && !opts.immediate) this.history.commitDebounced(norm, meta);
    else await this.commitSafe([norm], meta);

    this.emit('document.saved', { path: norm, revision: r.revision, actor });
    // Keep the scan current for Markdown documents without a full rescan.
    if (norm.endsWith('.md')) await this.refreshDocInScan(norm);
    return { path: norm, revision: r.revision };
  }

  async trash(relPath: string, actor: Actor = 'human'): Promise<void> {
    const norm = this.fs.normalize(relPath);
    await this.history.flush();
    this.reconciler.expectDeleted(norm);
    await this.fs.trash(norm, actor);
    await this.commitSafe('all', { actor, op: 'delete', summary: `delete: ${norm}` });
    this._scan = await this.model.scan({ repair: true });
  }

  async move(fromRel: string, toRel: string, actor: Actor = 'human'): Promise<void> {
    const from = this.fs.normalize(fromRel);
    const to = this.fs.normalize(toRel);
    await this.history.flush();
    const rev = await this.fs.revision(from);
    await this.fs.move(from, to);
    this.reconciler.expectDeleted(from);
    if (rev) this.reconciler.expect(to, rev);
    await this.commitSafe('all', { actor, op: 'move', summary: `move: ${from} → ${to}` });
    this._scan = await this.model.scan({ repair: true });
  }

  /** Commit; failures are logged and surfaced, never thrown into the save path. */
  async commitSafe(paths: string[] | 'all', meta: CommitMeta): Promise<string | null> {
    try {
      return await this.history.commitNow(paths, meta);
    } catch (err) {
      this.opts.log.error({ err, paths }, 'history commit failed');
      this.emit('history.error', err as Error);
      return null;
    }
  }

  private async onFsChanges(changes: FsChange[]): Promise<void> {
    if (this.closed) return;
    try {
      await this.handleFsChanges(changes);
    } catch (err) {
      // The project directory may be mid-move or deleted; never let a reconcile pass crash the process.
      this.opts.log.warn({ err }, 'could not process filesystem changes');
      this.emit('error', err as Error);
    }
  }

  private async handleFsChanges(changes: FsChange[]): Promise<void> {
    const external = changes.filter((c) => c.external);
    if (external.length) {
      this.opts.log.info({ n: external.length }, 'external filesystem changes detected');
      await this.history.flush();
      await this.commitSafe('all', {
        actor: 'external',
        op: 'save',
        summary: external.length === 1 ? describeChange(external[0]!) : `external: ${external.length} changes`,
      });
      // Structural changes may need manifest repair; a rescan is cheap relative to a novel.
      this._scan = await this.model.scan({ repair: true });
      if (this._scan.repaired.length) {
        for (const p of this._scan.repaired) this.reconciler.expect(p, (await this.fs.revision(p)) ?? '');
        await this.commitSafe(this._scan.repaired, { actor: 'system', op: 'repair' });
      }
    }
    this.emit('fs.changes', changes);
  }

  private async refreshDocInScan(norm: string): Promise<void> {
    if (!this._scan) return;
    // Cheap path: re-read one document using the current scan's context.
    const scan = this._scan;
    const currentMs = new Set<string>();
    const msIdByPath = new Map<string, string>();
    const bookIdByPath = new Map<string, string>();
    for (const b of scan.books) {
      bookIdByPath.set(b.path, b.manifest.id);
      for (const m of b.manuscripts) {
        msIdByPath.set(m.path, m.manifest.id);
        if (m.manifest.id === b.manifest.currentManuscript) currentMs.add(m.path);
      }
    }
    try {
      const { record } = await this.model.readDocument(norm, {
        currentManuscriptPaths: currentMs,
        msIdByPath,
        bookIdByPath,
        sectionAuthority: new Map(),
      });
      const i = scan.documents.findIndex((d) => d.path === norm);
      if (i >= 0) scan.documents[i] = record;
      else {
        scan.documents.push(record);
        // a new chapter needs ordering in the manifest → full rescan
        if (record.type === 'chapter') this._scan = await this.model.scan({ repair: true });
      }
    } catch (err) {
      this.opts.log.warn({ err, path: norm }, 'could not refresh document after save');
    }
  }

  /** Is the given text a well-formed document (for pre-save validation of front matter)? */
  static frontMatterWarnings(text: string): string[] {
    const p = parseFrontMatter(text);
    return p.error ? [p.error] : [];
  }

  async close(): Promise<void> {
    this.closed = true;
    await this.watcher?.stop();
    await this.history.flush().catch(() => {});
  }
}

function describeChange(c: FsChange): string {
  switch (c.kind) {
    case 'create':
      return `external: created ${c.path}`;
    case 'modify':
      return `external: edited ${c.path}`;
    case 'delete':
      return `external: deleted ${c.path}`;
    case 'move':
      return `external: moved ${c.from} → ${c.to}`;
  }
}

export { RevisionConflictError };
