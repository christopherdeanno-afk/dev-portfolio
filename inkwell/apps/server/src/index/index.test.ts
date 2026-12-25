import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import pino from 'pino';
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { ConfigSchema } from '../config/config.js';
import { ProjectModel } from '../model/project.js';
import { ProjectContext } from '../project/context.js';
import { chunkMarkdown, extractFacts } from './chunker.js';
import { HashEmbedder } from './embeddings.js';
import { IndexService } from './service.js';

const log = pino({ level: 'silent' });
const config = ConfigSchema.parse({});
let tmp: string;
let root: string;

const CH1 = `# Ledger Amber

The ledger was still amber when the alarm chimed for review. Commander Elara Veyne lay on her bunk for one more breath, counting kilograms.

"Fourteen point three tons," she said to the ceiling. "Still owed."

***

Lira Kess met her at the Ring 1 conference hatch. "Mass-balance session. The carriers made three trips already."

"Three?" Elara said. "We budgeted for two."
`;
const CH2 = `# The Vault

Titania's Strategic CHNOPS Reserve sat under four hundred meters of regolith. Nothing came out. That was the whole point of it.

Marcus Drayce had never seen the vault. Few had.
`;
const ELARA = `---
type: character
name: Elara Veyne
aliases: [Commander Veyne, the Commander]
status: canon
---

# Elara Veyne

Commander of Titan's Anchor.

## Facts

- Authorized the Year 127 blowout that vented 14.3 tons of atmosphere.
- Treats mass-loss accounting as moral arithmetic.
`;

async function makeProject() {
  tmp = await fs.mkdtemp(path.join(os.tmpdir(), 'inkwell-idx-'));
  process.env['INKWELL_HOME'] = path.join(tmp, 'xdg');
  root = path.join(tmp, 'Uranus');
  const m = await ProjectModel.create(root, { title: 'Uranus System', firstBookTitle: 'The Amber Ledger' });
  const ms = (await m.scan()).books[0]!.manuscripts[0]!.path;
  await m.createChapter(ms, { title: 'Ledger Amber', number: 1, body: CH1 });
  await m.createChapter(ms, { title: 'The Vault', number: 2, body: CH2 });
  await fs.writeFile(path.join(root, 'bible/characters/elara-veyne.md'), ELARA);
  await fs.writeFile(path.join(root, 'notes/carriers.md'), '---\ntype: note\ntitle: Carrier notes\n---\n\nRejected idea: the carriers could be automated. We decided against it.\n');
  await fs.writeFile(path.join(root, 'decisions/2026-09-01-automated-carriers.md'), '---\ntype: decision\ntitle: Automated carriers\nstatus: rejected\n---\n\nCarriers stay crewed. Automation was rejected because the Charter requires human accountability for mass transfers.\n');
  return ms;
}

async function openIndexed() {
  const { ProjectFS } = await import('../fs/projectfs.js');
  const pfs = new ProjectFS(root);
  await pfs.init();
  const manifest = await new ProjectModel(pfs).readProjectManifest();
  const svc = new IndexService({ projectId: manifest.id, fs: pfs, cacheDir: path.join(tmp, 'cache'), embedder: new HashEmbedder(64), log, background: false });
  const ctx = await ProjectContext.open(root, { config, log, watch: false, fsStateStore: svc.fsStateStore });
  await svc.attach(ctx);
  await svc.embeddings!.embedPending(1000);
  return { ctx, svc };
}

beforeEach(makeProject);
afterEach(async () => {
  delete process.env['INKWELL_HOME'];
  await fs.rm(tmp, { recursive: true, force: true });
});

describe('chunker', () => {
  it('splits chapters at scene breaks and labels scenes; detects dialogue', () => {
    const chunks = chunkMarkdown(CH1, { title: 'Ledger Amber', scenes: true });
    expect(chunks.length).toBe(2);
    expect(chunks[0]!.sceneIndex).toBe(0);
    expect(chunks[1]!.sceneIndex).toBe(1);
    expect(chunks[1]!.headingPath).toContain('scene 2');
    expect(chunks[1]!.kind).toBe('dialogue-heavy');
    expect(CH1.slice(chunks[1]!.charStart, chunks[1]!.charEnd)).toContain('Lira Kess');
  });
  it('extracts facts under a Facts heading', () => {
    const facts = extractFacts(ELARA.split('---\n')[2]!);
    expect(facts.map((f) => f.text)).toEqual(['Authorized the Year 127 blowout that vented 14.3 tons of atmosphere.', 'Treats mass-loss accounting as moral arithmetic.']);
  });
});

describe('IndexService', () => {
  it('indexes documents, chunks, entities, mentions and embeddings', async () => {
    const { ctx, svc } = await openIndexed();
    try {
      const s = svc.indexer.stats();
      expect(s.documents).toBeGreaterThanOrEqual(6); // 2 chapters, character, note, decision, instructions, main conversation
      expect(s.chunks).toBeGreaterThanOrEqual(5);
      expect(s.entities).toBe(1);
      expect(s.pendingEmbeddings).toBe(0);
      const mentions = svc.db.prepare('select count(*) c from entity_mentions').get() as { c: number };
      expect(mentions.c).toBeGreaterThanOrEqual(2); // Elara in ch1 scene 1 & 2 (via "Elara" / "Commander Veyne")
      const facts = svc.db.prepare('select text from facts').all() as { text: string }[];
      expect(facts).toHaveLength(2);
    } finally {
      await svc.close();
      await ctx.close();
    }
  });

  it('hybrid search finds text, weights current manuscript over rejected, and exposes provenance', async () => {
    const { ctx, svc } = await openIndexed();
    try {
      const r = await svc.search.search('carriers three trips');
      expect(r.hits.length).toBeGreaterThan(0);
      const top = r.hits[0]!;
      expect(top.type).toBe('chapter');
      expect(top.tier).toBe('manuscript-current');
      expect(top.text).toContain('three trips');
      expect(top.revision).toMatch(/^[0-9a-f]{64}$/);
      expect(top.path).toMatch(/01-ledger-amber\.md$/);
      expect(top.why).toContain('text');
      // rejected decision is hard-excluded in current-state searches
      expect(r.hits.some((h) => h.tier === 'rejected')).toBe(false);

      const hist = await svc.search.search('automated carriers', { authority: 'historical' });
      expect(hist.hits.some((h) => h.tier === 'rejected' && h.type === 'decision')).toBe(true);
    } finally {
      await svc.close();
      await ctx.close();
    }
  });

  it('resolves entity aliases in queries and returns character evidence', async () => {
    const { ctx, svc } = await openIndexed();
    try {
      const r = await svc.search.search('what does the Commander say about the ledger');
      expect(r.entities.map((e) => e.name)).toEqual(['Elara Veyne']);
      expect(r.hits.some((h) => h.why.some((w) => w.startsWith('entity:')))).toBe(true);
      const ev = svc.search.characterEvidence(r.entities[0]!.id, 'dialogue');
      expect(ev.length).toBeGreaterThan(0);
      expect(ev.every((h) => h.type === 'chapter' && h.isCurrent)).toBe(true);
    } finally {
      await svc.close();
      await ctx.close();
    }
  });

  it('incremental: editing one chapter re-chunks only that document and reuses cached embeddings', async () => {
    const { ctx, svc } = await openIndexed();
    try {
      const before = svc.db.prepare('select id from chunks where doc_id in (select id from documents where title = ?)').all('The Vault') as { id: string }[];
      const ch1 = ctx.scan.documents.find((d) => d.title === 'Ledger Amber')!;
      const { text, revision } = await ctx.fs.readText(ch1.path);
      await ctx.saveText(ch1.path, text.replace('Still owed', 'Still owed, every gram'), { baseRevision: revision, immediate: true });
      await svc.syncNow();
      const after = svc.db.prepare('select id from chunks where doc_id in (select id from documents where title = ?)').all('The Vault') as { id: string }[];
      expect(after).toEqual(before); // untouched document keeps its chunks
      const pending = svc.indexer.chunksNeedingEmbedding();
      // only the changed scene needs a new embedding; the unchanged scene of ch1 hits the cache
      expect(pending.length).toBeGreaterThanOrEqual(1);
      expect(pending.every((p) => p.docId === ch1.id)).toBe(true);
      await svc.embeddings!.embedPending(100);
      expect(svc.indexer.stats().pendingEmbeddings).toBe(0);
      const r = await svc.search.search('every gram');
      expect(r.hits[0]!.revision).not.toBe(revision);
      expect(r.hits.every((h) => !h.stale)).toBe(true);
    } finally {
      await svc.close();
      await ctx.close();
    }
  });

  it('historical manuscript versions are demoted; deleting the DB rebuilds identically', async () => {
    let { ctx, svc } = await openIndexed();
    const book = ctx.scan.books[0]!;
    const dup = await ctx.model.duplicateManuscript(book.path, book.manuscripts[0]!.path, 'v2');
    await ctx.model.setCurrentManuscript(book.path, dup.id);
    await ctx.rescan();
    await svc.syncNow();
    const r = await svc.search.search('ledger amber alarm');
    const tiers = r.hits.filter((h) => h.type === 'chapter').map((h) => h.tier);
    expect(tiers[0]).toBe('manuscript-current');
    expect(tiers).toContain('manuscript-historical');
    const counts1 = svc.indexer.stats();
    const docs1 = (svc.db.prepare('select path, revision, tier from documents order by path').all() as unknown[]);
    await svc.close();
    await ctx.close();

    await fs.rm(path.join(tmp, 'cache'), { recursive: true, force: true });
    ({ ctx, svc } = await openIndexed());
    try {
      const counts2 = svc.indexer.stats();
      expect(counts2.documents).toBe(counts1.documents);
      expect(counts2.chunks).toBe(counts1.chunks);
      expect(counts2.entities).toBe(counts1.entities);
      expect(svc.db.prepare('select path, revision, tier from documents order by path').all()).toEqual(docs1);
    } finally {
      await svc.close();
      await ctx.close();
    }
  });

  it('conversations are indexed per message and searchable from a new conversation', async () => {
    const { ctx, svc } = await openIndexed();
    try {
      const { ConversationService } = await import('../conversations/service.js');
      const cs = new ConversationService(ctx);
      const c = await cs.create({ title: 'Phosphorus planning' });
      await ctx.rescan();
      await cs.appendMessage(c.id, { role: 'user', text: 'Why had the carriers already made three trips by chapter twelve?' });
      await cs.appendMessage(c.id, { role: 'assistant', text: 'Because the phosphorus siphon required extra shuttle runs; we decided the third trip was the cover story.', meta: { model: 'test' } });
      await ctx.rescan();
      await svc.syncNow();
      expect(svc.indexer.stats().messages).toBe(2);
      const r = await svc.search.search('phosphorus siphon cover story', { conversations: true });
      const hit = r.hits.find((h) => h.type === 'conversation');
      expect(hit).toBeTruthy();
      expect(hit!.tier).toBe('conversation');
      expect(hit!.messageId).toMatch(/^msg_/);
      expect(hit!.path).toMatch(/conversations\//);
    } finally {
      await svc.close();
      await ctx.close();
    }
  });
});
