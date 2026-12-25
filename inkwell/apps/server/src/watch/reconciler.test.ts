import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { ProjectFS } from '../fs/projectfs.js';
import { MemoryFsStateStore, Reconciler, type FsChange } from './reconciler.js';
import { ProjectWatcher } from './watcher.js';

let tmp: string;
let pfs: ProjectFS;
let rec: Reconciler;

beforeEach(async () => {
  tmp = await fs.mkdtemp(path.join(os.tmpdir(), 'inkwell-rec-'));
  pfs = new ProjectFS(tmp);
  await pfs.init();
  rec = new Reconciler(pfs, new MemoryFsStateStore());
});
afterEach(async () => {
  await fs.rm(tmp, { recursive: true, force: true });
});

const kinds = (c: FsChange[]) => c.map((x) => x.kind).sort();

describe('Reconciler', () => {
  it('detects create/modify/delete and marks app writes as non-external', async () => {
    await pfs.writeText('notes/a.md', 'a');
    let r = await rec.reconcile();
    expect(kinds(r.changes)).toEqual(['create']);
    expect(r.changes[0]).toMatchObject({ kind: 'create', path: 'notes/a.md', external: true });

    // app write, registered as expected
    const w = await pfs.writeText('notes/a.md', 'a2');
    rec.expect('notes/a.md', w.revision);
    r = await rec.reconcile();
    expect(r.changes).toMatchObject([{ kind: 'modify', path: 'notes/a.md', external: false }]);

    // external edit via plain fs
    await fs.writeFile(path.join(tmp, 'notes/a.md'), 'edited in vim');
    r = await rec.reconcile();
    expect(r.changes).toMatchObject([{ kind: 'modify', path: 'notes/a.md', external: true }]);

    await fs.rm(path.join(tmp, 'notes/a.md'));
    r = await rec.reconcile();
    expect(r.changes).toMatchObject([{ kind: 'delete', path: 'notes/a.md', external: true }]);

    r = await rec.reconcile();
    expect(r.changes).toEqual([]);
  });

  it('detects moves by content hash and by front-matter id', async () => {
    await pfs.writeText('notes/one.md', '---\nid: note_01ARZ3NDEKTSV4RRFFQ69G5FAV\ntitle: One\n---\n\nbody');
    await pfs.writeText('notes/two.md', 'plain content');
    await rec.reconcile();

    // mv without edit → hash match
    await fs.rename(path.join(tmp, 'notes/two.md'), path.join(tmp, 'research/two-moved.md')).catch(async () => {
      await fs.mkdir(path.join(tmp, 'research'), { recursive: true });
      await fs.rename(path.join(tmp, 'notes/two.md'), path.join(tmp, 'research/two-moved.md'));
    });
    // mv + edit body → id match
    await fs.rename(path.join(tmp, 'notes/one.md'), path.join(tmp, 'notes/renamed.md'));
    await fs.writeFile(path.join(tmp, 'notes/renamed.md'), '---\nid: note_01ARZ3NDEKTSV4RRFFQ69G5FAV\ntitle: One\n---\n\nbody changed');

    const r = await rec.reconcile();
    expect(kinds(r.changes)).toEqual(['move', 'move']);
    const byHash = r.changes.find((c) => c.kind === 'move' && c.from === 'notes/two.md') as Extract<FsChange, { kind: 'move' }>;
    expect(byHash).toMatchObject({ to: 'research/two-moved.md', contentChanged: false, external: true });
    const byId = r.changes.find((c) => c.kind === 'move' && c.from === 'notes/one.md') as Extract<FsChange, { kind: 'move' }>;
    expect(byId).toMatchObject({ to: 'notes/renamed.md', contentChanged: true });
  });

  it('skips hashing unchanged files (stat cache) and handles scoped reconcile', async () => {
    for (let i = 0; i < 20; i++) await pfs.writeText(`notes/n${i}.md`, `n${i}`);
    await rec.reconcile();
    await fs.writeFile(path.join(tmp, 'notes/n3.md'), 'changed');
    const r = await rec.reconcile(['notes']);
    expect(r.changes).toMatchObject([{ kind: 'modify', path: 'notes/n3.md' }]);
    expect(r.scanned).toBe(20);
    // scoped delete detection
    await fs.rm(path.join(tmp, 'notes/n5.md'));
    const r2 = await rec.reconcile(['notes/n5.md']);
    expect(r2.changes).toMatchObject([{ kind: 'delete', path: 'notes/n5.md' }]);
  });

  it('detects changes made while "closed" on first reconcile with restored state', async () => {
    await pfs.writeText('a.md', 'a');
    await pfs.writeText('b.md', 'b');
    const store = new MemoryFsStateStore();
    const r1 = new Reconciler(pfs, store);
    await r1.reconcile();
    // app closed; user edits a, deletes b, adds c
    await fs.writeFile(path.join(tmp, 'a.md'), 'a-offline');
    await fs.rm(path.join(tmp, 'b.md'));
    await fs.writeFile(path.join(tmp, 'c.md'), 'c');
    const r2 = new Reconciler(pfs, store); // same persisted store, fresh instance
    const r = await r2.reconcile();
    expect(kinds(r.changes)).toEqual(['create', 'delete', 'modify']);
  });

  it('watcher hints trigger scoped reconciliation', async () => {
    const seen: FsChange[] = [];
    rec.on('changes', (c) => seen.push(...c));
    await rec.reconcile();
    const w = new ProjectWatcher(tmp, rec, { debounceMs: 100, intervalMs: 0 });
    await w.start();
    try {
      await new Promise((r) => setTimeout(r, 200));
      await fs.mkdir(path.join(tmp, 'notes'), { recursive: true });
      await fs.writeFile(path.join(tmp, 'notes/w.md'), 'watched');
      await new Promise((r) => setTimeout(r, 1200));
      expect(seen).toMatchObject([{ kind: 'create', path: 'notes/w.md', external: true }]);
    } finally {
      await w.stop();
    }
  });
});
