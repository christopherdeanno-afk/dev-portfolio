import path from 'node:path';
import chokidar, { type FSWatcher } from 'chokidar';
import { IGNORED_DIRS } from '@inkwell/shared';
import { isTmpFile } from '../fs/atomic.js';
import type { Reconciler } from './reconciler.js';

export interface WatcherOptions {
  /** Coalesce window for watcher hints. */
  debounceMs?: number;
  /** Periodic full reconcile interval; 0 disables. */
  intervalMs?: number;
  onDegraded?: (reason: string) => void;
}

/**
 * Drives the Reconciler from chokidar hints plus a periodic full scan.
 * Watcher events are hints only; the reconciler decides what actually changed.
 */
export class ProjectWatcher {
  private watcher: FSWatcher | null = null;
  private pending = new Set<string>();
  private timer: NodeJS.Timeout | null = null;
  private interval: NodeJS.Timeout | null = null;
  private lastTick = Date.now();
  private degraded = false;

  constructor(
    readonly root: string,
    readonly reconciler: Reconciler,
    readonly opts: WatcherOptions = {},
  ) {}

  async start(): Promise<void> {
    const debounceMs = this.opts.debounceMs ?? 300;
    const intervalMs = this.opts.intervalMs ?? 30_000;

    this.watcher = chokidar.watch(this.root, {
      ignoreInitial: true,
      ignored: (p, stats) => {
        const rel = path.relative(this.root, p);
        if (!rel) return false;
        const first = rel.split(path.sep)[0] ?? '';
        if ((IGNORED_DIRS as readonly string[]).includes(first)) return true;
        if (stats?.isFile() && isTmpFile(path.basename(p))) return true;
        return false;
      },
      awaitWriteFinish: { stabilityThreshold: 200, pollInterval: 50 },
      atomic: true,
    });

    const hint = (p: string) => {
      const rel = path.relative(this.root, p).split(path.sep).join('/');
      if (!rel || rel.startsWith('..')) return;
      // Coalesce to the parent directory so paired rename events are examined together.
      this.pending.add(path.posix.dirname(rel) || '');
      if (this.timer) clearTimeout(this.timer);
      this.timer = setTimeout(() => void this.flushHints(), debounceMs);
    };

    this.watcher
      .on('add', hint)
      .on('change', hint)
      .on('unlink', hint)
      .on('addDir', hint)
      .on('unlinkDir', hint)
      .on('error', (err) => {
        const e = err as NodeJS.ErrnoException;
        if (e.code === 'ENOSPC' || e.code === 'EMFILE') {
          this.degraded = true;
          this.opts.onDegraded?.(
            `File watching limit reached (${e.code}); relying on periodic scans. Raise fs.inotify.max_user_watches to fix.`,
          );
        } else this.reconciler.emit('error', e);
      });

    if (intervalMs > 0) {
      this.interval = setInterval(() => {
        const now = Date.now();
        // A wall-clock jump (suspend/resume) means we may have missed a lot; full scan either way.
        this.lastTick = now;
        void this.reconciler.reconcile('all').catch((err) => this.reconciler.emit('error', err as Error));
      }, intervalMs);
    }
  }

  private async flushHints(): Promise<void> {
    this.timer = null;
    const dirs = [...this.pending];
    this.pending.clear();
    if (!dirs.length) return;
    // Directory-level scope: examine each hinted directory (non-recursive dirs walk recursively; fine for novels).
    const scope = dirs.includes('') ? 'all' : dirs;
    try {
      await this.reconciler.reconcile(scope);
    } catch (err) {
      this.reconciler.emit('error', err as Error);
    }
  }

  isDegraded(): boolean {
    return this.degraded;
  }

  async stop(): Promise<void> {
    if (this.timer) clearTimeout(this.timer);
    if (this.interval) clearInterval(this.interval);
    this.timer = null;
    this.interval = null;
    await this.watcher?.close();
    this.watcher = null;
  }
}
