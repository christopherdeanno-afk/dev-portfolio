import { EventEmitter } from 'node:events';
import path from 'node:path';
import { ProjectFS } from '../fs/projectfs.js';
import { hashFile } from '../fs/atomic.js';
import { parseFrontMatter } from '../model/frontmatter.js';

export interface FsStateEntry {
  path: string;
  size: number;
  mtimeNs: string; // bigint serialized for storage
  revision: string;
  /** front-matter id for Markdown files, when present */
  docId?: string | undefined;
}

/** Storage interface for reconciliation state; implemented by the SQLite index later, in-memory for tests. */
export interface FsStateStore {
  all(): Promise<Map<string, FsStateEntry>>;
  upsert(entries: FsStateEntry[]): Promise<void>;
  remove(paths: string[]): Promise<void>;
}

export class MemoryFsStateStore implements FsStateStore {
  private map = new Map<string, FsStateEntry>();
  async all() {
    return new Map(this.map);
  }
  async upsert(entries: FsStateEntry[]) {
    for (const e of entries) this.map.set(e.path, e);
  }
  async remove(paths: string[]) {
    for (const p of paths) this.map.delete(p);
  }
}

export type FsChange =
  | { kind: 'create'; path: string; revision: string; external: boolean }
  | { kind: 'modify'; path: string; revision: string; previousRevision: string; external: boolean }
  | { kind: 'delete'; path: string; previousRevision: string; external: boolean }
  | { kind: 'move'; from: string; to: string; revision: string; contentChanged: boolean; external: boolean };

export interface ReconcileResult {
  changes: FsChange[];
  scanned: number;
  durationMs: number;
}

export interface ReconcilerEvents {
  changes: [FsChange[]];
  error: [Error];
}

/**
 * Compares the on-disk tree with the stored fs_state, emitting precise change
 * events (including rename detection). Never trusts watcher event types.
 */
export class Reconciler extends EventEmitter<ReconcilerEvents> {
  /** Writes performed by the app itself: path → revision we expect to find. */
  private expected = new Map<string, string>();
  private running: Promise<ReconcileResult> | null = null;

  constructor(
    readonly fs: ProjectFS,
    readonly store: FsStateStore,
  ) {
    super();
  }

  /** Register an app-originated write so it is not reported as external. */
  expect(relPath: string, revision: string): void {
    this.expected.set(this.fs.normalize(relPath), revision);
  }

  expectDeleted(relPath: string): void {
    this.expected.set(this.fs.normalize(relPath), '<deleted>');
  }

  private consumeExpected(relPath: string, revision: string | '<deleted>'): boolean {
    const e = this.expected.get(relPath);
    if (e === undefined) return false;
    if (e === revision) {
      this.expected.delete(relPath);
      return true;
    }
    return false;
  }

  /** Full reconcile of the project (or a subtree). Concurrent calls share one run. */
  reconcile(scope: string[] | 'all' = 'all'): Promise<ReconcileResult> {
    if (this.running && scope === 'all') return this.running;
    const run = this.doReconcile(scope).finally(() => {
      if (this.running === run) this.running = null;
    });
    if (scope === 'all') this.running = run;
    return run;
  }

  private async doReconcile(scope: string[] | 'all'): Promise<ReconcileResult> {
    const started = Date.now();
    const prev = await this.store.all();
    const seen = new Set<string>();
    const changes: FsChange[] = [];
    const upserts: FsStateEntry[] = [];
    const created: FsStateEntry[] = [];
    const deleted: FsStateEntry[] = [];

    const files =
      scope === 'all'
        ? await this.fs.walk()
        : (await Promise.all(scope.map(async (p) => {
            const norm = this.fs.normalize(p);
            if (this.fs.isIgnored(norm) || this.fs.isInternal(norm)) return [];
            const st = await this.fs.stat(norm);
            if (!st) return [];
            return st.kind === 'dir' ? this.fs.walk(norm) : [st];
          }))).flat();

    for (const f of files) {
      seen.add(f.path);
      const old = prev.get(f.path);
      const mtime = f.mtimeNs.toString();
      if (old && old.size === f.size && old.mtimeNs === mtime) continue;
      const abs = await this.fs.resolve(f.path);
      const revision = await hashFile(abs);
      if (revision === null) continue; // vanished mid-scan; next pass handles it
      const entry: FsStateEntry = { path: f.path, size: f.size, mtimeNs: mtime, revision, docId: await this.readDocId(f.path) };
      if (!old) {
        created.push(entry);
      } else if (old.revision !== revision) {
        upserts.push(entry);
        const external = !this.consumeExpected(f.path, revision);
        changes.push({ kind: 'modify', path: f.path, revision, previousRevision: old.revision, external });
      } else {
        upserts.push(entry); // touched but identical: refresh stat cache silently
      }
    }

    if (scope === 'all') {
      for (const [p, e] of prev) if (!seen.has(p)) deleted.push(e);
    } else {
      for (const p of scope) {
        const norm = this.fs.normalize(p);
        for (const [op, e] of prev) {
          if ((op === norm || op.startsWith(norm + '/')) && !seen.has(op) && !(await this.fs.exists(op))) deleted.push(e);
        }
      }
    }

    // Rename detection: pair deletions with creations by content hash, then by doc id.
    const unmatchedCreated = new Set(created);
    for (const d of deleted) {
      let match =
        [...unmatchedCreated].find((c) => c.revision === d.revision) ??
        [...unmatchedCreated].find((c) => c.docId && d.docId && c.docId === d.docId);
      if (match) {
        unmatchedCreated.delete(match);
        const external = !this.consumeExpected(match.path, match.revision) || !this.consumeExpected(d.path, '<deleted>');
        changes.push({ kind: 'move', from: d.path, to: match.path, revision: match.revision, contentChanged: match.revision !== d.revision, external });
      } else {
        const external = !this.consumeExpected(d.path, '<deleted>');
        changes.push({ kind: 'delete', path: d.path, previousRevision: d.revision, external });
      }
    }
    for (const c of unmatchedCreated) {
      const external = !this.consumeExpected(c.path, c.revision);
      changes.push({ kind: 'create', path: c.path, revision: c.revision, external });
    }

    await this.store.remove(deleted.map((d) => d.path));
    await this.store.upsert([...upserts, ...created]);

    // Expired expectations (app wrote, but the file changed again before we looked) are dropped.
    for (const [p, rev] of this.expected) {
      const cur = prev.get(p);
      if (cur && cur.revision !== rev) this.expected.delete(p);
    }

    if (changes.length) this.emit('changes', changes);
    return { changes, scanned: files.length, durationMs: Date.now() - started };
  }

  private async readDocId(relPath: string): Promise<string | undefined> {
    if (path.posix.extname(relPath).toLowerCase() !== '.md') return undefined;
    try {
      const { text } = await this.fs.readText(relPath);
      const head = text.slice(0, 4096);
      const p = parseFrontMatter(head);
      return typeof p.data['id'] === 'string' ? (p.data['id'] as string) : undefined;
    } catch {
      return undefined;
    }
  }
}
