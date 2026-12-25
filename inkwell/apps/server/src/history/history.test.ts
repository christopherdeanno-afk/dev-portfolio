import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { History } from './history.js';

let tmp: string;
beforeEach(async () => {
  tmp = await fs.mkdtemp(path.join(os.tmpdir(), 'inkwell-hist-'));
});
afterEach(async () => {
  await fs.rm(tmp, { recursive: true, force: true });
});

describe('History (git)', () => {
  it('initializes, commits with trailers, follows renames, reads old content', async () => {
    const prose = 'The ledger was still amber when the alarm chimed for review.\n'.repeat(20);
    await fs.writeFile(path.join(tmp, 'a.md'), prose + 'one\n');
    const h = new History(tmp, { location: 'project' }, 50);
    await h.init();
    expect(await h.head()).toBeTruthy();
    expect(await History.hasForeignRepo(tmp)).toBe(false);

    await fs.writeFile(path.join(tmp, 'a.md'), prose + 'two\n');
    const c1 = await h.commitNow(['a.md'], { actor: 'human', op: 'save' });
    expect(c1).toBeTruthy();

    await fs.rename(path.join(tmp, 'a.md'), path.join(tmp, 'b.md'));
    await fs.writeFile(path.join(tmp, 'b.md'), prose + 'three\n');
    const c2 = await h.commitNow('all', {
      actor: 'ai',
      op: 'save',
      conversation: 'conv_X',
      message: 'msg_Y',
      proposal: 'prop_Z',
      summary: 'ai: rename and edit',
    });
    expect(c2).toBeTruthy();

    const log = await h.log('b.md');
    expect(log.length).toBe(3); // init, save, rename+edit
    expect(log[0]).toMatchObject({ actor: 'ai', op: 'save', conversation: 'conv_X', proposal: 'prop_Z', path: 'b.md' });
    expect(log[1]).toMatchObject({ actor: 'human', op: 'save', path: 'a.md' });
    expect(log[2]).toMatchObject({ actor: 'system', op: 'init' });

    expect(await h.show(log[1]!.hash, 'a.md')).toBe(prose + 'two\n');
    expect(await h.show(log[2]!.hash, 'a.md')).toBe(prose + 'one\n');
    expect(await h.diff(log[1]!.hash, log[0]!.hash)).toContain('+three');

    // no changes → no commit
    expect(await h.commitNow('all', { actor: 'human', op: 'save' })).toBeNull();
  });

  it('debounces autosave bursts into one commit and flushes on demand', async () => {
    const h = new History(tmp, { location: 'project' }, 100);
    await h.init();
    for (let i = 0; i < 5; i++) {
      await fs.writeFile(path.join(tmp, 'c.md'), `draft ${i}\n`);
      h.commitDebounced('c.md', { actor: 'human', op: 'save' });
    }
    await new Promise((r) => setTimeout(r, 250));
    let log = await h.projectLog();
    expect(log.filter((l) => l.op === 'save')).toHaveLength(1);

    await fs.writeFile(path.join(tmp, 'c.md'), 'final\n');
    h.commitDebounced('c.md', { actor: 'human', op: 'save' });
    await h.flush();
    log = await h.projectLog();
    expect(log.filter((l) => l.op === 'save')).toHaveLength(2);
  });

  it('supports a detached xdg git dir and detects foreign repos', async () => {
    const gitDir = path.join(tmp, 'xdg', 'history.git');
    const work = path.join(tmp, 'proj');
    await fs.mkdir(work);
    await fs.writeFile(path.join(work, 'n.md'), 'x\n');
    const h = new History(work, { location: 'xdg', xdgGitDir: gitDir }, 50);
    await h.init();
    expect(await h.head()).toBeTruthy();
    await expect(fs.access(path.join(work, '.git'))).rejects.toBeTruthy();

    const foreign = path.join(tmp, 'foreign');
    await fs.mkdir(path.join(foreign, '.git'), { recursive: true });
    expect(await History.hasForeignRepo(foreign)).toBe(true);
  });

  it('respects .gitignore for exports and trash', async () => {
    await fs.writeFile(path.join(tmp, '.gitignore'), 'exports/\n.inkwell/trash/\n');
    await fs.mkdir(path.join(tmp, 'exports'));
    await fs.writeFile(path.join(tmp, 'exports/out.pdf'), 'pdf');
    await fs.writeFile(path.join(tmp, 'keep.md'), 'k');
    const h = new History(tmp, { location: 'project' }, 50);
    await h.init();
    const log = await h.log('exports/out.pdf');
    expect(log).toHaveLength(0);
    expect((await h.log('keep.md')).length).toBe(1);
  });
});
