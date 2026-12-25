import fs from 'node:fs/promises';
import path from 'node:path';
import YAML from 'yaml';
import { IGNORED_DIRS, validateFileName } from '@inkwell/shared';
import { hashBytes, hashFile, isTmpFile, writeFileAtomic, type AtomicWriteOptions, type WriteResult } from './atomic.js';

export class PathViolationError extends Error {
  readonly code = 'PATH_VIOLATION';
  constructor(readonly relPath: string, reason: string) {
    super(`Refusing path "${relPath}": ${reason}`);
  }
}

export class NotFoundError extends Error {
  readonly code = 'NOT_FOUND';
  constructor(readonly relPath: string) {
    super(`Not found: ${relPath}`);
  }
}

export interface FileStat {
  path: string;
  kind: 'file' | 'dir';
  size: number;
  mtimeNs: bigint;
}

export interface TrashEntry {
  trashPath: string;
  originalPath: string;
  deletedAt: string;
  actor: string;
  kind: 'file' | 'dir';
}

const TRASH_DIR = '.inkwell/trash';
const INTERNAL_PREFIXES = ['.git', '.inkwell'];

/**
 * All filesystem access for a project goes through this class.
 * Every relative path is normalized, jailed to the root, and checked for symlink escapes.
 */
export class ProjectFS {
  readonly root: string;
  private rootReal: string | null = null;

  constructor(root: string) {
    this.root = path.resolve(root);
  }

  async init(): Promise<void> {
    this.rootReal = await fs.realpath(this.root);
  }

  private get realRoot(): string {
    if (!this.rootReal) throw new Error('ProjectFS.init() not called');
    return this.rootReal;
  }

  /** Normalize a user/AI supplied relative path without touching the disk. */
  normalize(relPath: string): string {
    if (typeof relPath !== 'string') throw new PathViolationError(String(relPath), 'not a string');
    if (relPath.includes('\0')) throw new PathViolationError(relPath, 'contains NUL');
    if (path.posix.isAbsolute(relPath) || /^[a-zA-Z]:[\\/]/.test(relPath)) {
      throw new PathViolationError(relPath, 'absolute paths are not allowed');
    }
    const norm = path.posix.normalize(relPath.replace(/\\/g, '/')).replace(/^\.\/+/, '').replace(/\/+$/, '');
    if (norm === '' || norm === '.') return '';
    const parts = norm.split('/');
    for (const p of parts) {
      if (p === '..') throw new PathViolationError(relPath, 'path escapes project root');
      const bad = validateFileName(p);
      if (bad) throw new PathViolationError(relPath, bad);
    }
    return parts.join('/');
  }

  isInternal(relPath: string): boolean {
    const norm = this.normalize(relPath);
    return INTERNAL_PREFIXES.some((p) => norm === p || norm.startsWith(p + '/'));
  }

  isIgnored(relPath: string): boolean {
    const norm = this.normalize(relPath);
    const first = norm.split('/')[0] ?? '';
    return (IGNORED_DIRS as readonly string[]).includes(first) || isTmpFile(path.posix.basename(norm));
  }

  /**
   * Resolve to an absolute path inside the jail. Follows symlinks on existing
   * components and rejects anything resolving outside the root.
   */
  async resolve(relPath: string, opts: { allowInternal?: boolean } = {}): Promise<string> {
    const norm = this.normalize(relPath);
    if (!opts.allowInternal && this.isInternal(norm)) {
      throw new PathViolationError(relPath, 'application-internal path');
    }
    const abs = path.join(this.realRoot, norm);
    // realpath the deepest existing ancestor (or the file itself) to catch symlink escapes
    let probe = abs;
    let suffix: string[] = [];
    for (;;) {
      try {
        const real = await fs.realpath(probe);
        const joined = suffix.length ? path.join(real, ...suffix.reverse()) : real;
        if (joined !== this.realRoot && !joined.startsWith(this.realRoot + path.sep)) {
          throw new PathViolationError(relPath, 'resolves outside project root');
        }
        return joined;
      } catch (err) {
        if (err instanceof PathViolationError) throw err;
        if ((err as NodeJS.ErrnoException).code !== 'ENOENT') throw err;
        const parent = path.dirname(probe);
        if (parent === probe) throw new PathViolationError(relPath, 'unresolvable');
        suffix.push(path.basename(probe));
        probe = parent;
      }
    }
  }

  toRel(absPath: string): string {
    const rel = path.relative(this.realRoot, absPath);
    if (rel.startsWith('..') || path.isAbsolute(rel)) throw new PathViolationError(absPath, 'outside project root');
    return rel.split(path.sep).join('/');
  }

  async exists(relPath: string): Promise<boolean> {
    try {
      await fs.access(await this.resolve(relPath));
      return true;
    } catch {
      return false;
    }
  }

  async stat(relPath: string): Promise<FileStat | null> {
    try {
      const abs = await this.resolve(relPath);
      const st = await fs.stat(abs, { bigint: true });
      return {
        path: this.normalize(relPath),
        kind: st.isDirectory() ? 'dir' : 'file',
        size: Number(st.size),
        mtimeNs: st.mtimeNs,
      };
    } catch (err) {
      if ((err as NodeJS.ErrnoException).code === 'ENOENT') return null;
      throw err;
    }
  }

  async readText(relPath: string): Promise<{ text: string; revision: string }> {
    const abs = await this.resolve(relPath);
    let buf: Buffer;
    try {
      buf = await fs.readFile(abs);
    } catch (err) {
      if ((err as NodeJS.ErrnoException).code === 'ENOENT') throw new NotFoundError(relPath);
      throw err;
    }
    return { text: buf.toString('utf8'), revision: hashBytes(buf) };
  }

  async readBytes(relPath: string): Promise<Buffer> {
    try {
      return await fs.readFile(await this.resolve(relPath));
    } catch (err) {
      if ((err as NodeJS.ErrnoException).code === 'ENOENT') throw new NotFoundError(relPath);
      throw err;
    }
  }

  async revision(relPath: string): Promise<string | null> {
    return hashFile(await this.resolve(relPath));
  }

  async writeText(relPath: string, text: string, opts: AtomicWriteOptions = {}): Promise<WriteResult> {
    return writeFileAtomic(await this.resolve(relPath), text, opts);
  }

  async writeBytes(relPath: string, bytes: Uint8Array, opts: AtomicWriteOptions = {}): Promise<WriteResult> {
    return writeFileAtomic(await this.resolve(relPath), bytes, opts);
  }

  async mkdir(relPath: string): Promise<void> {
    await fs.mkdir(await this.resolve(relPath), { recursive: true });
  }

  async readdir(relPath = ''): Promise<FileStat[]> {
    const abs = await this.resolve(relPath);
    const entries = await fs.readdir(abs, { withFileTypes: true });
    const out: FileStat[] = [];
    for (const e of entries) {
      if (isTmpFile(e.name)) continue;
      const rel = relPath ? `${this.normalize(relPath)}/${e.name}` : e.name;
      if (this.isInternal(rel)) continue;
      const st = await fs.stat(path.join(abs, e.name), { bigint: true }).catch(() => null);
      if (!st) continue;
      out.push({ path: rel, kind: st.isDirectory() ? 'dir' : 'file', size: Number(st.size), mtimeNs: st.mtimeNs });
    }
    return out.sort((a, b) => a.path.localeCompare(b.path));
  }

  /** Recursively list files (not dirs), skipping ignored/internal directories. */
  async walk(relPath = ''): Promise<FileStat[]> {
    const out: FileStat[] = [];
    const visit = async (rel: string) => {
      for (const e of await this.readdir(rel)) {
        if (e.kind === 'dir') {
          if (this.isIgnored(e.path)) continue;
          await visit(e.path);
        } else out.push(e);
      }
    };
    await visit(relPath);
    return out;
  }

  /** Rename/move within the project. Refuses to overwrite unless `overwrite`. */
  async move(fromRel: string, toRel: string, opts: { overwrite?: boolean } = {}): Promise<void> {
    const from = await this.resolve(fromRel);
    const to = await this.resolve(toRel);
    if (!opts.overwrite && (await this.exists(toRel))) {
      throw new PathViolationError(toRel, 'destination already exists');
    }
    await fs.mkdir(path.dirname(to), { recursive: true });
    await fs.rename(from, to);
  }

  async copy(fromRel: string, toRel: string): Promise<void> {
    const from = await this.resolve(fromRel);
    const to = await this.resolve(toRel);
    if (await this.exists(toRel)) throw new PathViolationError(toRel, 'destination already exists');
    await fs.mkdir(path.dirname(to), { recursive: true });
    await fs.cp(from, to, { recursive: true, errorOnExist: true, force: false });
  }

  /** Soft delete: move into .inkwell/trash with a sidecar describing the original location. */
  async trash(relPath: string, actor = 'human'): Promise<TrashEntry> {
    const norm = this.normalize(relPath);
    const st = await this.stat(norm);
    if (!st) throw new NotFoundError(relPath);
    const stamp = new Date().toISOString().replace(/[:.]/g, '-');
    const trashRel = `${TRASH_DIR}/${stamp}__${norm.replace(/\//g, '__')}`;
    const from = await this.resolve(norm);
    const to = await this.resolve(trashRel, { allowInternal: true });
    await fs.mkdir(path.dirname(to), { recursive: true });
    await fs.rename(from, to);
    const entry: TrashEntry = {
      trashPath: trashRel,
      originalPath: norm,
      deletedAt: new Date().toISOString(),
      actor,
      kind: st.kind,
    };
    await writeFileAtomic(`${to}.meta.yaml`, YAML.stringify(entry));
    return entry;
  }

  async listTrash(): Promise<TrashEntry[]> {
    const dir = await this.resolve(TRASH_DIR, { allowInternal: true });
    let names: string[];
    try {
      names = await fs.readdir(dir);
    } catch (err) {
      if ((err as NodeJS.ErrnoException).code === 'ENOENT') return [];
      throw err;
    }
    const out: TrashEntry[] = [];
    for (const n of names) {
      if (!n.endsWith('.meta.yaml')) continue;
      try {
        out.push(YAML.parse(await fs.readFile(path.join(dir, n), 'utf8')) as TrashEntry);
      } catch {
        // ignore malformed sidecars
      }
    }
    return out.sort((a, b) => b.deletedAt.localeCompare(a.deletedAt));
  }

  async restoreFromTrash(trashRel: string, toRel?: string): Promise<string> {
    const abs = await this.resolve(trashRel, { allowInternal: true });
    const meta = YAML.parse(await fs.readFile(`${abs}.meta.yaml`, 'utf8')) as TrashEntry;
    let dest = toRel ? this.normalize(toRel) : meta.originalPath;
    if (await this.exists(dest)) {
      const ext = path.posix.extname(dest);
      dest = `${dest.slice(0, dest.length - ext.length)} (restored ${Date.now()})${ext}`;
    }
    const destAbs = await this.resolve(dest);
    await fs.mkdir(path.dirname(destAbs), { recursive: true });
    await fs.rename(abs, destAbs);
    await fs.rm(`${abs}.meta.yaml`, { force: true });
    return dest;
  }

  async purgeTrash(olderThanDays: number): Promise<number> {
    const cutoff = Date.now() - olderThanDays * 86_400_000;
    let n = 0;
    for (const e of await this.listTrash()) {
      if (Date.parse(e.deletedAt) < cutoff) {
        const abs = await this.resolve(e.trashPath, { allowInternal: true });
        await fs.rm(abs, { recursive: true, force: true });
        await fs.rm(`${abs}.meta.yaml`, { force: true });
        n++;
      }
    }
    return n;
  }

  /** Remove orphaned temp files left by interrupted writes. */
  async cleanupTmpFiles(olderThanMs = 60_000): Promise<number> {
    let n = 0;
    const now = Date.now();
    const visit = async (abs: string) => {
      const entries = await fs.readdir(abs, { withFileTypes: true }).catch(() => []);
      for (const e of entries) {
        const p = path.join(abs, e.name);
        if (e.isDirectory()) {
          if ((IGNORED_DIRS as readonly string[]).includes(e.name)) continue;
          await visit(p);
        } else if (isTmpFile(e.name)) {
          const st = await fs.stat(p).catch(() => null);
          if (st && now - st.mtimeMs > olderThanMs) {
            await fs.rm(p, { force: true });
            n++;
          }
        }
      }
    };
    await visit(this.realRoot);
    return n;
  }
}
