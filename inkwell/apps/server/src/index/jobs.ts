import { EventEmitter } from 'node:events';
import type Database from 'better-sqlite3';
import type { Logger } from 'pino';
import { newId } from '@inkwell/shared';

export type JobHandler = (payload: Record<string, unknown>, ctx: { signal: AbortSignal }) => Promise<void>;

export interface JobStatus {
  pending: number;
  running: number;
  failed: number;
  byKind: Record<string, number>;
}

export interface JobEvents {
  progress: [JobStatus];
  idle: [];
  failed: [{ id: string; kind: string; error: string }];
}

/**
 * Persistent, prioritized background queue stored in the index DB. Jobs are
 * keyed (kind + key) so repeated enqueues coalesce. Pauses while the user is
 * actively saving; resumes on idle; retries with backoff.
 */
export class JobQueue extends EventEmitter<JobEvents> {
  private handlers = new Map<string, JobHandler>();
  private running = false;
  private stopped = false;
  private pausedUntil = 0;
  private abort = new AbortController();
  private timer: NodeJS.Timeout | null = null;

  constructor(
    private db: Database.Database,
    private log: Logger,
    private opts: { maxAttempts?: number; idleMs?: number } = {},
  ) {
    super();
    // recover: anything left 'running' from a crash goes back to pending
    db.prepare("update jobs set state = 'pending' where state = 'running'").run();
  }

  register(kind: string, handler: JobHandler): void {
    this.handlers.set(kind, handler);
  }

  enqueue(kind: string, key: string, payload: Record<string, unknown> = {}, priority = 5, delayMs = 0): void {
    const now = new Date();
    const runAfter = new Date(now.getTime() + delayMs).toISOString();
    this.db
      .prepare(
        `insert into jobs(id, kind, key, payload, priority, state, attempts, run_after, created, updated)
         values (?, ?, ?, ?, ?, 'pending', 0, ?, ?, ?)
         on conflict(kind, key) do update set payload = excluded.payload, priority = min(jobs.priority, excluded.priority),
           state = case when jobs.state = 'running' then 'running' else 'pending' end, run_after = excluded.run_after, updated = excluded.updated, last_error = null`,
      )
      .run(newId('job'), kind, key, JSON.stringify(payload), priority, runAfter, now.toISOString(), now.toISOString());
    this.kick();
  }

  /** Defer background work briefly (called on every interactive save). */
  yieldToUser(ms = 1500): void {
    this.pausedUntil = Math.max(this.pausedUntil, Date.now() + ms);
  }

  status(): JobStatus {
    const rows = this.db.prepare("select kind, state, count(*) c from jobs where state in ('pending','running','failed') group by kind, state").all() as { kind: string; state: string; c: number }[];
    const s: JobStatus = { pending: 0, running: 0, failed: 0, byKind: {} };
    for (const r of rows) {
      if (r.state === 'pending') s.pending += r.c;
      else if (r.state === 'running') s.running += r.c;
      else s.failed += r.c;
      if (r.state !== 'failed') s.byKind[r.kind] = (s.byKind[r.kind] ?? 0) + r.c;
    }
    return s;
  }

  start(): void {
    this.stopped = false;
    this.kick();
  }

  async stop(): Promise<void> {
    this.stopped = true;
    this.abort.abort();
    if (this.timer) clearTimeout(this.timer);
    while (this.running) await new Promise((r) => setTimeout(r, 20));
  }

  private kick(): void {
    if (this.running || this.stopped) return;
    if (this.timer) clearTimeout(this.timer);
    const wait = Math.max(0, this.pausedUntil - Date.now(), this.opts.idleMs ?? 50);
    this.timer = setTimeout(() => void this.loop(), wait);
  }

  private async loop(): Promise<void> {
    if (this.running || this.stopped) return;
    this.running = true;
    this.abort = new AbortController();
    try {
      for (;;) {
        if (this.stopped) break;
        if (Date.now() < this.pausedUntil) {
          await new Promise((r) => setTimeout(r, this.pausedUntil - Date.now()));
          continue;
        }
        const job = this.db
          .prepare("select id, kind, key, payload, attempts from jobs where state = 'pending' and (run_after is null or run_after <= ?) order by priority asc, created asc limit 1")
          .get(new Date().toISOString()) as { id: string; kind: string; key: string; payload: string; attempts: number } | undefined;
        if (!job) break;
        const handler = this.handlers.get(job.kind);
        if (!handler) {
          this.db.prepare("update jobs set state = 'failed', last_error = 'no handler', updated = ? where id = ?").run(new Date().toISOString(), job.id);
          continue;
        }
        this.db.prepare("update jobs set state = 'running', attempts = attempts + 1, updated = ? where id = ?").run(new Date().toISOString(), job.id);
        try {
          await handler(JSON.parse(job.payload) as Record<string, unknown>, { signal: this.abort.signal });
          this.db.prepare('delete from jobs where id = ?').run(job.id);
        } catch (err) {
          const msg = (err as Error).message ?? String(err);
          const attempts = job.attempts + 1;
          const max = this.opts.maxAttempts ?? 5;
          if (attempts >= max || this.abort.signal.aborted) {
            this.db.prepare(`update jobs set state = ?, last_error = ?, updated = ? where id = ?`).run(this.abort.signal.aborted ? 'pending' : 'failed', msg, new Date().toISOString(), job.id);
            if (!this.abort.signal.aborted) {
              this.log.warn({ kind: job.kind, key: job.key, err: msg }, 'job failed permanently');
              this.emit('failed', { id: job.id, kind: job.kind, error: msg });
            }
          } else {
            const backoff = Math.min(60_000, 1000 * 2 ** attempts);
            this.db.prepare("update jobs set state = 'pending', last_error = ?, run_after = ?, updated = ? where id = ?").run(msg, new Date(Date.now() + backoff).toISOString(), new Date().toISOString(), job.id);
            this.log.debug({ kind: job.kind, key: job.key, err: msg, backoff }, 'job failed; will retry');
          }
        }
        this.emit('progress', this.status());
      }
    } finally {
      this.running = false;
      const s = this.status();
      if (s.pending === 0) this.emit('idle');
      else {
        // pending jobs with future run_after
        const next = this.db.prepare("select min(run_after) r from jobs where state = 'pending'").pluck().get() as string | null;
        const wait = next ? Math.max(50, new Date(next).getTime() - Date.now()) : 1000;
        if (!this.stopped) this.timer = setTimeout(() => void this.loop(), wait);
      }
    }
  }

  retryFailed(): void {
    this.db.prepare("update jobs set state = 'pending', attempts = 0, run_after = null where state = 'failed'").run();
    this.kick();
  }
}
