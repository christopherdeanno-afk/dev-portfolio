import { EventEmitter } from 'node:events';
import path from 'node:path';
import type Database from 'better-sqlite3';
import type { Logger } from 'pino';
import type { ProjectFS } from '../fs/projectfs.js';
import type { ProjectContext } from '../project/context.js';
import { SearchService } from '../retrieval/search.js';
import { openIndexDb } from './db.js';
import { EmbeddingIndexer, type Embedder } from './embeddings.js';
import { Indexer, SqliteFsStateStore, type IndexStats } from './indexer.js';
import { JobQueue, type JobStatus } from './jobs.js';

export interface IndexServiceOptions {
  projectId: string;
  fs: ProjectFS;
  cacheDir: string;
  embedder: Embedder | null;
  log: Logger;
  /** run background jobs (embeddings) */
  background?: boolean;
}

export interface IndexState {
  stats: IndexStats;
  jobs: JobStatus;
  embeddings: 'ready' | 'indexing' | 'unavailable';
  lastSyncMs: number;
}

/**
 * Owns the derived SQLite database for one open project: keeps it synced with
 * the project scan, schedules embeddings, and exposes search.
 */
export class IndexService extends EventEmitter<{ state: [IndexState]; synced: [{ changed: number; removed: number }] }> {
  readonly db: Database.Database;
  readonly indexer: Indexer;
  readonly embeddings: EmbeddingIndexer | null;
  readonly jobs: JobQueue;
  readonly search: SearchService;
  readonly fsStateStore: SqliteFsStateStore;
  private lastSyncMs = 0;
  private syncing: Promise<void> | null = null;
  private pendingSync = false;
  private _ctx: ProjectContext | null = null;

  /**
   * Created before the ProjectContext so the context's reconciler can use the
   * persisted fs_state; `attach(ctx)` wires events and runs the first sync.
   */
  constructor(readonly opts: IndexServiceOptions) {
    super();
    const file = path.join(opts.cacheDir, 'index.sqlite');
    this.db = openIndexDb(file, {
      projectId: opts.projectId,
      embeddingModel: opts.embedder?.model ?? 'none',
      embeddingDims: opts.embedder?.dims ?? 1536,
    });
    this.fsStateStore = new SqliteFsStateStore(this.db);
    this.indexer = new Indexer(this.db, opts.fs);
    this.embeddings = opts.embedder ? new EmbeddingIndexer(this.db, opts.embedder) : null;
    this.jobs = new JobQueue(this.db, opts.log);
    this.search = new SearchService(this.db, this.embeddings);

    this.jobs.register('embed', async (_p, { signal }) => {
      if (!this.embeddings) return;
      for (;;) {
        if (signal.aborted) return;
        const n = await this.embeddings.embedPending(96);
        this.emitState();
        if (n === 0) break;
      }
    });
    this.jobs.on('progress', () => this.emitState());
    this.jobs.on('idle', () => this.emitState());
  }

  get ctx(): ProjectContext {
    if (!this._ctx) throw new Error('IndexService not attached');
    return this._ctx;
  }

  /** Bind to the open project, run the initial sync, and start background work. */
  async attach(ctx: ProjectContext): Promise<void> {
    this._ctx = ctx;
    ctx.on('document.saved', () => {
      this.jobs.yieldToUser(1500);
      this.scheduleSync();
    });
    ctx.on('fs.changes', () => this.scheduleSync());
    await this.start();
  }

  /** Full sync with the current scan; safe to call often (coalesces). */
  scheduleSync(): void {
    this.pendingSync = true;
    if (!this.syncing) void this.runSync();
  }

  private async runSync(): Promise<void> {
    while (this.pendingSync) {
      this.pendingSync = false;
      this.syncing = (async () => {
        try {
          const started = Date.now();
          const r = await this.indexer.sync(this.ctx.scan);
          this.lastSyncMs = Date.now() - started;
          if ((r.changedDocs.length || r.removedDocs.length) && this.embeddings && this.opts.background !== false) this.jobs.enqueue('embed', 'all', {}, 1, 2000);
          this.emit('synced', { changed: r.changedDocs.length, removed: r.removedDocs.length });
          this.emitState();
        } catch (err) {
          this.opts.log.error({ err }, 'index sync failed');
        }
      })();
      await this.syncing;
      this.syncing = null;
    }
  }

  async syncNow(): Promise<void> {
    this.scheduleSync();
    while (this.syncing) await this.syncing;
  }

  private async start(): Promise<void> {
    await this.syncNow();
    if (this.opts.background !== false) {
      this.jobs.start();
      if (this.embeddings && this.indexer.stats().pendingEmbeddings > 0) this.jobs.enqueue('embed', 'all', {}, 1);
    }
  }

  /** Drop derived rows and rebuild from files. fs_state is kept (reconciler still knows disk state). */
  async rebuild(): Promise<void> {
    await this.jobs.stop();
    this.indexer.clearDerived();
    this.db.prepare('delete from jobs').run();
    await this.syncNow();
    if (this.opts.background !== false) {
      this.jobs.start();
      if (this.embeddings) this.jobs.enqueue('embed', 'all', {}, 1);
    }
  }

  state(): IndexState {
    const stats = this.indexer.stats();
    const jobs = this.jobs.status();
    return {
      stats,
      jobs,
      embeddings: !this.embeddings ? 'unavailable' : stats.pendingEmbeddings > 0 || jobs.running > 0 ? 'indexing' : 'ready',
      lastSyncMs: this.lastSyncMs,
    };
  }

  private emitState(): void {
    this.emit('state', this.state());
  }

  async close(): Promise<void> {
    await this.jobs.stop();
    this.db.close();
  }
}
