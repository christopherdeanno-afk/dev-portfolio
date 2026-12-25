import fs from 'node:fs/promises';
import path from 'node:path';
import type { Logger } from 'pino';
import type { Config } from '../config/config.js';
import { appFiles, xdgPaths } from '../config/xdg.js';
import type { ProjectContext } from './context.js';

export interface BackupInfo {
  file: string;
  createdAt: string;
  bytes: number;
}

/**
 * Periodic `git bundle --all` of the project history into
 * ~/.local/share/inkwell/backups/<projectId>/. A bundle is a complete,
 * standalone copy of every revision; restore = `git clone <bundle>`.
 * Separate from named manuscript versions and from ordinary revisions.
 */
export class BackupScheduler {
  private timer: NodeJS.Timeout | null = null;
  private running = false;

  constructor(
    private ctx: ProjectContext,
    private config: () => Config,
    private log: Logger,
  ) {}

  dir(): string {
    return path.join(appFiles(xdgPaths()).backupsDir, this.ctx.id);
  }

  start(): void {
    const cfg = this.config().backups;
    if (!cfg.enabled) return;
    const every = Math.max(0.25, cfg.everyHours) * 3_600_000;
    // first backup shortly after open if the last one is older than the interval
    void this.list().then((list) => {
      const last = list[0] ? Date.parse(list[0].createdAt) : 0;
      const wait = Math.max(30_000, every - (Date.now() - last));
      this.timer = setTimeout(() => void this.tick(), wait);
    });
  }

  stop(): void {
    if (this.timer) clearTimeout(this.timer);
    this.timer = null;
  }

  private async tick(): Promise<void> {
    try {
      await this.backupNow();
    } catch (err) {
      this.log.warn({ err }, 'backup failed');
    }
    const every = Math.max(0.25, this.config().backups.everyHours) * 3_600_000;
    this.timer = setTimeout(() => void this.tick(), every);
  }

  async backupNow(): Promise<BackupInfo> {
    if (this.running) throw new Error('backup already running');
    this.running = true;
    try {
      await this.ctx.history.flush();
      const dir = this.dir();
      await fs.mkdir(dir, { recursive: true });
      const stamp = new Date().toISOString().replace(/[:.]/g, '-');
      const file = path.join(dir, `${stamp}.bundle`);
      await this.ctx.history.bundle(file);
      // untracked-but-essential files (exports are intentionally excluded; trash is recoverable from history anyway)
      const st = await fs.stat(file);
      await this.prune();
      this.log.info({ file, bytes: st.size }, 'backup written');
      return { file, createdAt: new Date().toISOString(), bytes: st.size };
    } finally {
      this.running = false;
    }
  }

  async list(): Promise<BackupInfo[]> {
    try {
      const names = (await fs.readdir(this.dir())).filter((n) => n.endsWith('.bundle')).sort().reverse();
      const out: BackupInfo[] = [];
      for (const n of names) {
        const st = await fs.stat(path.join(this.dir(), n));
        out.push({ file: path.join(this.dir(), n), createdAt: st.mtime.toISOString(), bytes: st.size });
      }
      return out;
    } catch {
      return [];
    }
  }

  /** Keep the newest `keepDaily` daily and `keepWeekly` weekly bundles. */
  private async prune(): Promise<void> {
    const { keepDaily, keepWeekly } = this.config().backups;
    const all = await this.list();
    const keep = new Set<string>();
    const byDay = new Map<string, BackupInfo>();
    const byWeek = new Map<string, BackupInfo>();
    for (const b of all) {
      const d = new Date(b.createdAt);
      const day = d.toISOString().slice(0, 10);
      const week = `${d.getUTCFullYear()}-W${Math.floor((Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate()) - Date.UTC(d.getUTCFullYear(), 0, 1)) / 604_800_000)}`;
      if (!byDay.has(day)) byDay.set(day, b);
      if (!byWeek.has(week)) byWeek.set(week, b);
    }
    [...byDay.values()].slice(0, keepDaily).forEach((b) => keep.add(b.file));
    [...byWeek.values()].slice(0, keepWeekly).forEach((b) => keep.add(b.file));
    if (all[0]) keep.add(all[0].file);
    for (const b of all) if (!keep.has(b.file)) await fs.rm(b.file, { force: true });
  }
}
