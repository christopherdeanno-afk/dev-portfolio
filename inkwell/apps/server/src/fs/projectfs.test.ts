import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { RevisionConflictError, hashBytes, writeFileAtomic } from './atomic.js';
import { PathViolationError, ProjectFS } from './projectfs.js';

let tmp: string;
let pfs: ProjectFS;

beforeEach(async () => {
  tmp = await fs.mkdtemp(path.join(os.tmpdir(), 'inkwell-fs-'));
  pfs = new ProjectFS(tmp);
  await pfs.init();
});
afterEach(async () => {
  await fs.rm(tmp, { recursive: true, force: true });
});

describe('path jail', () => {
  it('rejects traversal, absolute paths and internal dirs', async () => {
    await expect(pfs.resolve('../x')).rejects.toBeInstanceOf(PathViolationError);
    await expect(pfs.resolve('a/../../x')).rejects.toBeInstanceOf(PathViolationError);
    await expect(pfs.resolve('/etc/passwd')).rejects.toBeInstanceOf(PathViolationError);
    await expect(pfs.resolve('.git/config')).rejects.toBeInstanceOf(PathViolationError);
    await expect(pfs.resolve('.inkwell/trash/x')).rejects.toBeInstanceOf(PathViolationError);
    await expect(pfs.resolve('notes/-rf')).rejects.toBeInstanceOf(PathViolationError);
    await expect(pfs.resolve('notes/a\u0000b')).rejects.toBeInstanceOf(PathViolationError);
  });

  it('normalizes benign forms', () => {
    expect(pfs.normalize('./notes//a.md')).toBe('notes/a.md');
    expect(pfs.normalize('notes/a.md/')).toBe('notes/a.md');
    expect(pfs.normalize('')).toBe('');
  });

  it('rejects symlinks escaping the root', async () => {
    const outside = await fs.mkdtemp(path.join(os.tmpdir(), 'inkwell-out-'));
    try {
      await fs.symlink(outside, path.join(tmp, 'escape'));
      await expect(pfs.resolve('escape/file.md')).rejects.toBeInstanceOf(PathViolationError);
      await fs.writeFile(path.join(outside, 'secret'), 'x');
      await fs.symlink(path.join(outside, 'secret'), path.join(tmp, 'link.md'));
      await expect(pfs.readText('link.md')).rejects.toBeInstanceOf(PathViolationError);
    } finally {
      await fs.rm(outside, { recursive: true, force: true });
    }
  });

  it('allows symlinks that stay inside the root', async () => {
    await pfs.writeText('notes/a.md', 'hello');
    await fs.symlink(path.join(tmp, 'notes'), path.join(tmp, 'alias'));
    expect((await pfs.readText('alias/a.md')).text).toBe('hello');
  });
});

describe('atomic writes and revisions', () => {
  it('writes, returns sha256 revision, leaves no temp files', async () => {
    const r = await pfs.writeText('books/b/manuscripts/v1/01-a.md', 'one');
    expect(r.revision).toBe(hashBytes('one'));
    const names = await fs.readdir(path.join(tmp, 'books/b/manuscripts/v1'));
    expect(names).toEqual(['01-a.md']);
    expect(await pfs.revision('books/b/manuscripts/v1/01-a.md')).toBe(r.revision);
  });

  it('enforces base revision (optimistic concurrency)', async () => {
    const r1 = await pfs.writeText('a.md', 'v1');
    // external edit
    await fs.writeFile(path.join(tmp, 'a.md'), 'v2-external');
    await expect(pfs.writeText('a.md', 'v3', { baseRevision: r1.revision })).rejects.toBeInstanceOf(
      RevisionConflictError,
    );
    expect((await pfs.readText('a.md')).text).toBe('v2-external');
    const cur = await pfs.revision('a.md');
    await pfs.writeText('a.md', 'v3', { baseRevision: cur });
    expect((await pfs.readText('a.md')).text).toBe('v3');
  });

  it('baseRevision null means file must not exist', async () => {
    await pfs.writeText('new.md', 'x', { baseRevision: null });
    await expect(pfs.writeText('new.md', 'y', { baseRevision: null })).rejects.toBeInstanceOf(RevisionConflictError);
  });

  it('a failed rename cleans up the temp file', async () => {
    await pfs.mkdir('dir');
    // target is a non-empty directory → rename fails
    await pfs.writeText('dir/inner.md', 'x');
    await expect(writeFileAtomic(path.join(tmp, 'dir'), 'data')).rejects.toBeTruthy();
    const names = await fs.readdir(tmp);
    expect(names.filter((n) => n.endsWith('.tmp'))).toEqual([]);
  });

  it('cleans up orphaned temp files', async () => {
    const orphan = path.join(tmp, 'notes', '.a.md.123.abcdefabcdef.tmp');
    await fs.mkdir(path.dirname(orphan), { recursive: true });
    await fs.writeFile(orphan, 'partial');
    const old = new Date(Date.now() - 120_000);
    await fs.utimes(orphan, old, old);
    expect(await pfs.cleanupTmpFiles()).toBe(1);
    expect((await pfs.readdir('notes')).length).toBe(0);
  });
});

describe('move, copy, trash', () => {
  it('moves and refuses to overwrite', async () => {
    await pfs.writeText('a.md', 'a');
    await pfs.writeText('b.md', 'b');
    await expect(pfs.move('a.md', 'b.md')).rejects.toBeInstanceOf(PathViolationError);
    await pfs.move('a.md', 'notes/sub/c.md');
    expect(await pfs.exists('a.md')).toBe(false);
    expect((await pfs.readText('notes/sub/c.md')).text).toBe('a');
  });

  it('trashes and restores with sidecar metadata', async () => {
    await pfs.writeText('notes/idea.md', 'keep me');
    const entry = await pfs.trash('notes/idea.md', 'ai');
    expect(await pfs.exists('notes/idea.md')).toBe(false);
    const list = await pfs.listTrash();
    expect(list).toHaveLength(1);
    expect(list[0]!.originalPath).toBe('notes/idea.md');
    expect(list[0]!.actor).toBe('ai');
    const dest = await pfs.restoreFromTrash(entry.trashPath);
    expect(dest).toBe('notes/idea.md');
    expect((await pfs.readText('notes/idea.md')).text).toBe('keep me');
    expect(await pfs.listTrash()).toHaveLength(0);
  });

  it('walk skips ignored and internal directories', async () => {
    await pfs.writeText('notes/a.md', 'a');
    await fs.mkdir(path.join(tmp, 'exports'), { recursive: true });
    await fs.writeFile(path.join(tmp, 'exports/out.pdf'), 'x');
    await fs.mkdir(path.join(tmp, '.git'), { recursive: true });
    await fs.writeFile(path.join(tmp, '.git/HEAD'), 'x');
    await fs.mkdir(path.join(tmp, '.inkwell/trash'), { recursive: true });
    await fs.writeFile(path.join(tmp, '.inkwell/trash/x'), 'x');
    const files = (await pfs.walk()).map((f) => f.path);
    expect(files).toEqual(['notes/a.md']);
  });
});
