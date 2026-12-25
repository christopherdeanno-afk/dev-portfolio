import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import pino from 'pino';
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { ConfigSchema } from '../config/config.js';
import { ProjectFS } from '../fs/projectfs.js';
import { HashEmbedder } from '../index/embeddings.js';
import { IndexService } from '../index/service.js';
import { ProjectModel } from '../model/project.js';
import { ProjectContext } from '../project/context.js';
import { buildRegistry } from './chat.js';
import { applyEdits, EditApplyError, ProposalService } from './proposals.js';
import type { ToolContext } from './tools/registry.js';

const log = pino({ level: 'silent' });
const config = ConfigSchema.parse({});
let tmp: string;
let root: string;
let ctx: ProjectContext;
let idx: IndexService;
let chapterPath: string;
let chapterId: string;
const reg = buildRegistry();

beforeEach(async () => {
  tmp = await fs.mkdtemp(path.join(os.tmpdir(), 'inkwell-tools-'));
  process.env['INKWELL_HOME'] = path.join(tmp, 'xdg');
  root = path.join(tmp, 'P');
  const m = await ProjectModel.create(root, { title: 'P' });
  const ms = (await m.scan()).books[0]!.manuscripts[0]!.path;
  const ch = await m.createChapter(ms, { title: 'One', number: 1, body: 'Elara counted kilograms.\n\nLira Kess waited by the hatch.\n\nThe ledger glowed amber.\n' });
  chapterPath = ch.path;
  chapterId = ch.id;
  await fs.writeFile(path.join(root, 'bible/characters/elara-veyne.md'), '---\ntype: character\nname: Elara Veyne\naliases: [Elara]\nstatus: canon\n---\n\n# Elara Veyne\n');
  const pfs = new ProjectFS(root);
  await pfs.init();
  const manifest = await new ProjectModel(pfs).readProjectManifest();
  idx = new IndexService({ projectId: manifest.id, fs: pfs, cacheDir: path.join(tmp, 'cache'), embedder: new HashEmbedder(32), log, background: false });
  ctx = await ProjectContext.open(root, { config, log, watch: false, fsStateStore: idx.fsStateStore });
  await idx.attach(ctx);
});
afterEach(async () => {
  await idx.close();
  await ctx.close();
  delete process.env['INKWELL_HOME'];
  await fs.rm(tmp, { recursive: true, force: true });
});

const tc = (over: Partial<ToolContext> = {}): ToolContext => ({ ctx, index: idx, client: 'inkwell', conversationId: 'conv_test', messageId: 'msg_test', writeMode: 'propose', ...over });

describe('applyEdits', () => {
  const base = 'alpha beta\ngamma beta\ndelta';
  it('anchored replace, unique', () => expect(applyEdits(base, [{ find: 'gamma beta', replace: 'GAMMA' }])).toBe('alpha beta\nGAMMA\ndelta'));
  it('rejects ambiguous and missing anchors', () => {
    expect(() => applyEdits(base, [{ find: 'beta', replace: 'x' }])).toThrow(EditApplyError);
    expect(() => applyEdits(base, [{ find: 'zeta', replace: 'x' }])).toThrow(/Could not find/);
  });
  it('tolerates curly quotes and whitespace differences', () => {
    expect(applyEdits('She said “hello   there”.', [{ find: 'said "hello there"', replace: 'said "hi"' }])).toBe('She said "hi".');
  });
  it('range and insert edits apply from the end', () => {
    expect(applyEdits('0123456789', [{ range: { from: 2, to: 4 }, replace: 'XX' }, { insertAt: 8, text: '_' }])).toBe('01XX4567_89');
    expect(() => applyEdits('abc', [{ range: { from: 2, to: 10 }, replace: '' }])).toThrow(/outside/);
  });
});

describe('tool registry', () => {
  it('rejects invalid arguments without throwing', async () => {
    const r = await reg.invoke('read_document', { nope: 1 }, tc());
    expect(r.ok).toBe(false);
    expect(r.error?.code).toBe('INVALID_ARGS');
    const u = await reg.invoke('no_such_tool', {}, tc());
    expect(u.error?.code).toBe('UNKNOWN_TOOL');
  });

  it('read_document resolves by id, path and title; path jail holds and errors hide absolute paths', async () => {
    for (const ref of [chapterId, chapterPath, 'One']) {
      const r = await reg.invoke('read_document', { ref }, tc());
      expect(r.ok).toBe(true);
      expect((r.result as { text: string }).text).toContain('kilograms');
    }
    const bad = await reg.invoke('read_document', { ref: '../../etc/passwd' }, tc());
    expect(bad.ok).toBe(false);
    expect(JSON.stringify(bad)).not.toContain(tmp);
    const bad2 = await reg.invoke('read_revision', { commit: 'abcdef1', path: '../x' }, tc());
    expect(bad2.ok).toBe(false);
    expect(['PATH_VIOLATION', 'TOOL_FAILED', 'NOT_FOUND']).toContain(bad2.error?.code);
  });

  it('propose_edit requires a current base revision and creates a pending proposal; accept commits with provenance', async () => {
    const stale = await reg.invoke('propose_edit', { ref: chapterId, baseRevision: 'deadbeef', edits: [{ find: 'amber', replace: 'red' }] }, tc());
    expect(stale.ok).toBe(false);
    expect(stale.error?.code).toBe('REVISION_CONFLICT');

    const doc = await reg.invoke('read_document', { ref: chapterId }, tc());
    const rev = (doc.result as { revision: string }).revision;
    const p = await reg.invoke('propose_edit', { ref: chapterId, baseRevision: rev, edits: [{ find: 'The ledger glowed amber.', replace: 'The ledger glowed a patient amber.' }], rationale: 'rhythm' }, tc());
    expect(p.ok).toBe(true);
    const res = p.result as { applied: boolean; proposalId: string };
    expect(res.applied).toBe(false);
    expect((await ctx.fs.readText(chapterPath)).text).toContain('glowed amber.'); // untouched

    const svc = new ProposalService(idx.db, ctx);
    const got = (await svc.get(res.proposalId))!;
    expect(got.state).toBe('pending');
    expect(got.proposedText).toContain('patient amber');
    const r = await svc.accept(res.proposalId);
    expect((await ctx.fs.readText(chapterPath)).text).toContain('patient amber');
    const hist = await ctx.history.log(chapterPath);
    expect(hist[0]).toMatchObject({ actor: 'ai', conversation: 'conv_test', proposal: res.proposalId });
    expect((await svc.get(res.proposalId))!.state).toBe('accepted');
    expect(r.revision).not.toBe(rev);
  });

  it('a proposal made against an older revision re-anchors on accept, or conflicts when the anchor is gone', async () => {
    const doc = await reg.invoke('read_document', { ref: chapterId }, tc());
    const rev = (doc.result as { revision: string }).revision;
    const p = await reg.invoke('propose_edit', { ref: chapterId, baseRevision: rev, edits: [{ find: 'Lira Kess waited by the hatch.', replace: 'Lira Kess waited at the hatch.' }] }, tc());
    const pid = (p.result as { proposalId: string }).proposalId;
    // human edits a different paragraph meanwhile
    const cur = await ctx.fs.readText(chapterPath);
    await ctx.saveText(chapterPath, cur.text.replace('counted kilograms', 'counted every kilogram'), { baseRevision: cur.revision, immediate: true });
    const svc = new ProposalService(idx.db, ctx);
    expect((await svc.get(pid))!.stale).toBe(true);
    await svc.accept(pid);
    const after = (await ctx.fs.readText(chapterPath)).text;
    expect(after).toContain('counted every kilogram'); // human edit preserved
    expect(after).toContain('waited at the hatch'); // AI edit re-anchored

    // second proposal whose anchor the human then deletes → conflict, nothing overwritten
    const d2 = await reg.invoke('read_document', { ref: chapterId }, tc());
    const p2 = await reg.invoke('propose_edit', { ref: chapterId, baseRevision: (d2.result as { revision: string }).revision, edits: [{ find: 'The ledger glowed amber.', replace: 'X' }] }, tc());
    const pid2 = (p2.result as { proposalId: string }).proposalId;
    const c2 = await ctx.fs.readText(chapterPath);
    await ctx.saveText(chapterPath, c2.text.replace('The ledger glowed amber.\n', ''), { baseRevision: c2.revision, immediate: true });
    await expect(svc.accept(pid2)).rejects.toBeTruthy();
    expect((await svc.get(pid2))!.state).toBe('conflict');
    expect((await ctx.fs.readText(chapterPath)).text).not.toContain('X\n');
  });

  it('direct write mode applies only in authorized sections; chapters follow writeMode.direct', async () => {
    const direct = tc({ writeMode: { direct: ['notes'] } });
    const note = await reg.invoke('create_document', { section: 'notes', type: 'note', title: 'Carrier logistics', body: 'Three trips.' }, direct);
    expect((note.result as { created: boolean }).created).toBe(true);
    expect(await ctx.fs.exists('notes/carrier-logistics.md')).toBe(true);
    const bible = await reg.invoke('create_document', { section: 'bible/locations', type: 'location', title: 'Titania Vault', body: 'Deep.' }, direct);
    expect((bible.result as { created: boolean }).created).toBe(false); // not authorized → proposal
    expect(await ctx.fs.exists('bible/locations/titania-vault.md')).toBe(false);
    expect((bible.result as { proposalId: string }).proposalId).toMatch(/^prop_/);
    // accepting the new-file proposal creates it with provisional status
    const svc = new ProposalService(idx.db, ctx);
    await svc.accept((bible.result as { proposalId: string }).proposalId);
    const created = await ctx.fs.readText('bible/locations/titania-vault.md');
    expect(created.text).toContain('status: provisional');

    const doc = await reg.invoke('read_document', { ref: chapterId }, direct);
    // chapters propose when 'books' is not in direct…
    const p = await reg.invoke('propose_edit', { ref: chapterId, baseRevision: (doc.result as { revision: string }).revision, edits: [{ find: 'amber', replace: 'red' }] }, direct);
    expect((p.result as { applied: boolean }).applied).toBe(false);
    // …but apply directly when the author authorized 'books'
    const chapterDirect = tc({ writeMode: { direct: ['books'] } });
    const doc2 = await reg.invoke('read_document', { ref: chapterId }, chapterDirect);
    const p2 = await reg.invoke('propose_edit', { ref: chapterId, baseRevision: (doc2.result as { revision: string }).revision, edits: [{ find: 'amber', replace: 'red' }] }, chapterDirect);
    expect((p2.result as { applied: boolean }).applied).toBe(true);
    // creating a chapter in a manuscript dir is allowed when 'books' is authorized
    const msDir = path.posix.dirname(chapterPath);
    const ch = await reg.invoke('create_document', { section: msDir, type: 'chapter', title: 'aftermath', body: 'They counted the cost.' }, chapterDirect);
    expect((ch.result as { created: boolean }).created).toBe(true);
    expect((await ctx.fs.readText((ch.result as { path: string }).path)).text).toContain('type: chapter');

    const mcp = tc({ client: 'chatgpt-mcp', writeMode: { direct: ['books', 'bible'] } });
    const inbox = await reg.invoke('create_inbox_item', { title: 'Idea', body: 'x' }, mcp);
    expect(inbox.ok).toBe(true);
    // external clients still can't write chapters directly even when the app can — it becomes a proposal
    const bad = await reg.invoke('create_document', { section: msDir, type: 'chapter', title: 'no', body: 'no' }, mcp);
    expect(bad.ok).toBe(true);
    expect((bad.result as { created: boolean }).created).toBe(false);
  });

  it('record_decision writes provenance and supersedes; get_decisions filters by status', async () => {
    const a = await reg.invoke('record_decision', { title: 'Carriers stay crewed', status: 'accepted', body: 'Charter requires human accountability.' }, tc());
    expect(a.ok).toBe(true);
    const aid = (a.result as { id: string }).id;
    const text = (await ctx.fs.readText((a.result as { path: string }).path)).text;
    expect(text).toContain('conversation: conv_test');
    expect(text).toContain('status: accepted');
    const b = await reg.invoke('record_decision', { title: 'Carriers partly automated', status: 'accepted', body: 'Revised.', supersedes: aid }, tc());
    expect(b.ok).toBe(true);
    const old = ctx.scan.documents.find((d) => d.id === aid)!;
    expect(old.status).toBe('superseded');
    expect(old.tier).toBe('rejected');
    const list = await reg.invoke('get_decisions', { status: 'accepted' }, tc());
    expect((list.result as { decisions: { title: string }[] }).decisions.map((d) => d.title)).toEqual(['Carriers partly automated']);
  });

  it('search tool returns provenance and get_entity resolves aliases', async () => {
    const s = await reg.invoke('search', { query: 'kilograms' }, tc());
    const hits = (s.result as { hits: { path: string; tier: string; revision: string }[] }).hits;
    expect(hits[0]).toMatchObject({ path: chapterPath, tier: 'manuscript-current' });
    expect(hits[0]!.revision).toMatch(/^[0-9a-f]{64}$/);
    const e = await reg.invoke('get_entity', { nameOrId: 'Elara' }, tc());
    expect(e.ok).toBe(true);
    expect((e.result as { entity: { name: string } }).entity.name).toBe('Elara Veyne');
    const missing = await reg.invoke('get_entity', { nameOrId: 'Nobody' }, tc());
    expect(missing.error?.code).toBe('NOT_FOUND');
  });
});
