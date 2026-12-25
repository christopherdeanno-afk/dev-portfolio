import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import pino from 'pino';
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { ConfigSchema } from '../config/config.js';
import { RevisionConflictError } from '../fs/atomic.js';
import { ProjectModel } from '../model/project.js';
import { ProjectContext } from './context.js';
import { ProjectRegistry } from './registry.js';

let tmp: string;
let root: string;
const log = pino({ level: 'silent' });
const config = ConfigSchema.parse({});

beforeEach(async () => {
  tmp = await fs.mkdtemp(path.join(os.tmpdir(), 'inkwell-ctx-'));
  process.env['INKWELL_HOME'] = path.join(tmp, 'xdg');
  root = path.join(tmp, 'Novel');
  await ProjectModel.create(root, { title: 'Novel', firstBookTitle: 'Book One' });
});
afterEach(async () => {
  delete process.env['INKWELL_HOME'];
  await fs.rm(tmp, { recursive: true, force: true });
});

describe('ProjectContext save pipeline', () => {
  it('saves with revision, commits with actor provenance, refuses stale AI writes', async () => {
    const ctx = await ProjectContext.open(root, { config, log, watch: false });
    try {
      const ms = ctx.scan.books[0]!.manuscripts[0]!.path;
      const ch = await ctx.model.createChapter(ms, { title: 'Ledger Amber', number: 1, body: 'Draft one.\n' });
      await ctx.rescan();

      // human saves (explicit)
      const r1 = await ctx.saveText(ch.path, '---\nid: ' + ch.id + '\ntype: chapter\ntitle: Ledger Amber\nnumber: 1\n---\n\nDraft two.\n', {
        baseRevision: ch.revision,
        immediate: true,
      });
      // AI started from r1, human edits again → r2
      const r2 = await ctx.saveText(ch.path, '---\nid: ' + ch.id + '\ntype: chapter\ntitle: Ledger Amber\nnumber: 1\n---\n\nDraft three (human).\n', {
        baseRevision: r1.revision,
        immediate: true,
      });
      // stale AI write must fail and leave r2 intact
      await expect(
        ctx.saveText(ch.path, 'AI overwrite', { baseRevision: r1.revision, actor: 'ai', meta: { conversation: 'conv_1', proposal: 'prop_1' } }),
      ).rejects.toBeInstanceOf(RevisionConflictError);
      expect((await ctx.fs.readText(ch.path)).text).toContain('Draft three (human).');

      // AI write against the current revision succeeds with provenance
      await ctx.saveText(ch.path, '---\nid: ' + ch.id + '\ntype: chapter\ntitle: Ledger Amber\nnumber: 1\n---\n\nDraft four (ai).\n', {
        baseRevision: r2.revision,
        actor: 'ai',
        meta: { conversation: 'conv_1', message: 'msg_1', proposal: 'prop_1' },
      });
      const log1 = await ctx.history.log(ch.path);
      expect(log1[0]).toMatchObject({ actor: 'ai', conversation: 'conv_1', proposal: 'prop_1' });
      expect(log1.filter((l) => l.actor === 'human').length).toBeGreaterThanOrEqual(2);
      // old content recoverable
      expect(await ctx.history.show(log1[1]!.hash, ch.path)).toContain('Draft three (human).');

      // scan reflects the save without full rescan
      const doc = ctx.scan.documents.find((d) => d.path === ch.path)!;
      expect(doc.wordCount).toBe(3);
      expect(doc.tier).toBe('manuscript-current');
    } finally {
      await ctx.close();
    }
  });

  it('records external edits made while closed and repairs hand-made chapters', async () => {
    let ctx = await ProjectContext.open(root, { config, log, watch: false });
    const ms = ctx.scan.books[0]!.manuscripts[0]!.path;
    await ctx.close();

    // "closed": user adds a chapter with vim and edits instructions
    await fs.writeFile(path.join(root, ms, '01-hand.md'), '# Hand\n\nWritten in vim.\n');
    await fs.appendFile(path.join(root, 'ai-instructions.md'), '\n- Close third only.\n');

    ctx = await ProjectContext.open(root, { config, log, watch: false });
    try {
      const chapter = ctx.scan.documents.find((d) => d.path.endsWith('01-hand.md'))!;
      expect(chapter.type).toBe('chapter');
      expect(chapter.id).toMatch(/^ch_/);
      expect(ctx.scan.books[0]!.manuscripts[0]!.manifest.chapters).toEqual([chapter.id]);
      const plog = await ctx.history.projectLog();
      expect(plog.some((l) => l.actor === 'system' && l.op === 'repair')).toBe(true);
      expect(plog.some((l) => l.actor === 'external')).toBe(true);
      // the hand-made file now has front matter but its prose is untouched
      const text = await fs.readFile(path.join(root, ms, '01-hand.md'), 'utf8');
      expect(text).toContain('Written in vim.');
      expect(text.startsWith('---\nid: ch_')).toBe(true);
    } finally {
      await ctx.close();
    }
  });

  it('trash + move are recoverable and committed', async () => {
    const ctx = await ProjectContext.open(root, { config, log, watch: false });
    try {
      await ctx.saveText('notes/idea.md', '---\ntype: note\ntitle: Idea\n---\n\nkeep\n', { immediate: true });
      await ctx.move('notes/idea.md', 'research/idea.md');
      expect(await ctx.fs.exists('notes/idea.md')).toBe(false);
      expect(ctx.scan.documents.some((d) => d.path === 'research/idea.md')).toBe(true);
      await ctx.trash('research/idea.md');
      expect(ctx.scan.documents.some((d) => d.path === 'research/idea.md')).toBe(false);
      const t = await ctx.fs.listTrash();
      expect(t[0]!.originalPath).toBe('research/idea.md');
      const hist = await ctx.history.projectLog();
      expect(hist.map((h) => h.op)).toEqual(expect.arrayContaining(['delete', 'move', 'create']));
    } finally {
      await ctx.close();
    }
  });

  it('uses a detached history when the project already has a foreign .git', async () => {
    await fs.mkdir(path.join(root, '.git'));
    await fs.writeFile(path.join(root, '.git', 'HEAD'), 'ref: refs/heads/main\n');
    const ctx = await ProjectContext.open(root, { config, log, watch: false });
    try {
      expect(ctx.history.opts.location).toBe('xdg');
      expect(await ctx.history.head()).toBeTruthy();
      const gitDir = path.join(tmp, 'xdg', 'data', 'projects', ctx.id, 'history.git');
      await expect(fs.access(gitDir)).resolves.toBeUndefined();
    } finally {
      await ctx.close();
    }
  });
});

describe('ProjectRegistry', () => {
  it('registers, lists availability, relocates by manifest id', async () => {
    const reg = new ProjectRegistry(path.join(tmp, 'xdg/data/registry.yaml'));
    await reg.load();
    const ctx = await ProjectContext.open(root, { config, log, watch: false });
    await ctx.close();
    await reg.upsert({ id: ctx.id, path: root, title: 'Novel' });
    let list = await reg.list();
    expect(list[0]).toMatchObject({ id: ctx.id, available: true });

    const moved = path.join(tmp, 'Moved');
    await fs.rename(root, moved);
    list = await reg.list();
    expect(list[0]!.available).toBe(false);
    expect(await reg.relocate(ctx.id, path.join(tmp, 'nope'))).toBe(false);
    expect(await reg.relocate(ctx.id, moved)).toBe(true);
    list = await reg.list();
    expect(list[0]).toMatchObject({ path: moved, available: true });

    const reg2 = new ProjectRegistry(reg.file);
    await reg2.load();
    expect(reg2.get(ctx.id)?.path).toBe(moved);
  });
});
