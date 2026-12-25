import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import YAML from 'yaml';
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { ProjectModel } from './project.js';
import { parseFrontMatter, serializeFrontMatter, countWords } from './frontmatter.js';
import { classifyPath, deriveTier } from './classify.js';

let tmp: string;
beforeEach(async () => {
  tmp = await fs.mkdtemp(path.join(os.tmpdir(), 'inkwell-model-'));
});
afterEach(async () => {
  await fs.rm(tmp, { recursive: true, force: true });
});

describe('front matter', () => {
  it('round-trips unknown keys and body', () => {
    const src = `---\nid: ch_01ARZ3NDEKTSV4RRFFQ69G5FAV\ntype: chapter\ntitle: X\ncustomThing:\n  - a\n  - b\n---\n\nBody *here*.\n`;
    const p = parseFrontMatter(src);
    expect(p.hasFrontMatter).toBe(true);
    expect(p.data['customThing']).toEqual(['a', 'b']);
    expect(p.body).toBe('Body *here*.\n');
    const out = serializeFrontMatter(p.data, p.body);
    expect(parseFrontMatter(out).data).toEqual(p.data);
    expect(parseFrontMatter(out).body).toBe(p.body);
  });

  it('tolerates malformed yaml without losing the body', () => {
    const p = parseFrontMatter('---\ntitle: [unclosed\n---\n\nprose\n');
    expect(p.error).toMatch(/Invalid front matter/);
    expect(p.body).toContain('prose');
  });

  it('counts words ignoring markup', () => {
    expect(countWords('# Title\n\nShe said, "don’t."  *Two* words—three.')).toBe(7);
  });
});

describe('classification and tiers', () => {
  it('classifies paths', () => {
    expect(classifyPath('books/amber/manuscripts/v1/01-a.md')).toMatchObject({ impliedType: 'chapter', bookSlug: 'amber', manuscriptSlug: 'v1' });
    expect(classifyPath('bible/characters/elara.md').impliedType).toBe('character');
    expect(classifyPath('scratchpad/inbox/road-idea.md').impliedType).toBe('inbox');
    expect(classifyPath('ai-instructions.md').impliedType).toBe('instructions');
    expect(classifyPath('lore/x.md').impliedType).toBe('custom');
    expect(classifyPath('research/paper.pdf').isMarkdown).toBe(false);
  });

  it('derives tiers', () => {
    expect(deriveTier({ type: 'chapter', section: 'books', isCurrentManuscript: true })).toBe('manuscript-current');
    expect(deriveTier({ type: 'chapter', section: 'books', isCurrentManuscript: false })).toBe('manuscript-historical');
    expect(deriveTier({ type: 'character', section: 'bible', status: 'canon' })).toBe('canon');
    expect(deriveTier({ type: 'character', section: 'bible', status: 'provisional' })).toBe('notes');
    expect(deriveTier({ type: 'decision', section: 'decisions', status: 'rejected' })).toBe('rejected');
    expect(deriveTier({ type: 'decision', section: 'decisions', status: 'accepted' })).toBe('decision-accepted');
    expect(deriveTier({ type: 'note', section: 'notes', authority: 'canon' })).toBe('canon');
    expect(deriveTier({ type: 'custom', section: 'lore', sectionAuthority: 'canon' })).toBe('canon');
  });
});

describe('project model', () => {
  it('creates a valid project that scans cleanly', async () => {
    const root = path.join(tmp, 'Uranus System');
    const m = await ProjectModel.create(root, { title: 'Uranus System', author: 'Deanno', firstBookTitle: 'The Amber Ledger' });
    expect(await ProjectModel.isProject(root)).toBe(true);
    const scan = await m.scan();
    expect(scan.manifest.title).toBe('Uranus System');
    expect(scan.books).toHaveLength(1);
    expect(scan.books[0]!.manuscripts).toHaveLength(1);
    expect(scan.documents.map((d) => d.type).sort()).toEqual(['conversation', 'instructions']);
    expect(scan.warnings).toEqual([]);
    expect(scan.repaired).toEqual([]);
  });

  it('creates chapters in order and repairs ordering for hand-made files', async () => {
    const root = path.join(tmp, 'p');
    const m = await ProjectModel.create(root, { title: 'P' });
    const ms = (await m.scan()).books[0]!.manuscripts[0]!.path;
    const c1 = await m.createChapter(ms, { title: 'Ledger Amber', number: 1 });
    const c2 = await m.createChapter(ms, { title: 'Second', number: 2 });
    const c0 = await m.createChapter(ms, { title: 'Prologue' });
    expect(c1.path).toBe(`${ms}/01-ledger-amber.md`);
    // hand-made chapter without front matter
    await fs.writeFile(path.join(root, ms, '00-hand.md'), '# Hand Made\n\nProse.\n');
    const scan = await m.scan();
    const msRec = scan.books[0]!.manuscripts[0]!;
    const ids = msRec.manifest.chapters;
    expect(ids.slice(0, 3)).toEqual([c1.id, c2.id, c0.id]); // existing order kept
    expect(ids).toHaveLength(4);
    const hand = scan.documents.find((d) => d.path.endsWith('00-hand.md'))!;
    expect(hand.type).toBe('chapter');
    expect(hand.title).toBe('Hand Made');
    expect(hand.id).toMatch(/^ch_/);
    expect(hand.tier).toBe('manuscript-current');
    expect(scan.repaired).toContain(hand.path);
    // id was written back, and a second scan is a no-op
    const text = await fs.readFile(path.join(root, hand.path), 'utf8');
    expect(text).toMatch(/^---\nid: ch_/);
    expect(text).toContain('# Hand Made');
    const scan2 = await m.scan();
    expect(scan2.repaired).toEqual([]);
    expect(scan2.documents.find((d) => d.path.endsWith('00-hand.md'))!.id).toBe(hand.id);
  });

  it('duplicates a manuscript version with fresh ids and lineage; old version becomes historical', async () => {
    const root = path.join(tmp, 'p');
    const m = await ProjectModel.create(root, { title: 'P' });
    const scan0 = await m.scan();
    const book = scan0.books[0]!;
    const ms1 = book.manuscripts[0]!.path;
    const c1 = await m.createChapter(ms1, { title: 'One', number: 1, body: 'v1 text' });
    const dup = await m.duplicateManuscript(book.path, ms1, 'v2 restructure');
    expect(dup.path).toBe(`${book.path}/manuscripts/v2-restructure`);
    await m.setCurrentManuscript(book.path, dup.id);
    const scan = await m.scan();
    const chapters = scan.documents.filter((d) => d.type === 'chapter');
    expect(chapters).toHaveLength(2);
    const v1 = chapters.find((c) => c.path.startsWith(ms1))!;
    const v2 = chapters.find((c) => c.path.startsWith(dup.path))!;
    expect(v1.tier).toBe('manuscript-historical');
    expect(v2.tier).toBe('manuscript-current');
    expect(v2.id).not.toBe(v1.id);
    expect(v2.frontMatter['derivedFrom']).toBe(c1.id);
    const mm = YAML.parse(await fs.readFile(path.join(root, dup.path, 'manuscript.yaml'), 'utf8'));
    expect(mm.basedOn).toBe(book.manuscripts[0]!.manifest.id);
    expect(mm.chapters).toEqual([v2.id]);
  });

  it('keeps malformed documents accessible with warnings', async () => {
    const root = path.join(tmp, 'p');
    const m = await ProjectModel.create(root, { title: 'P' });
    await fs.writeFile(path.join(root, 'bible/characters/bad.md'), '---\ntype: character\nstatus: nonsense\naliases: notalist\n---\n\n# Bad\n');
    const scan = await m.scan();
    const bad = scan.documents.find((d) => d.path.endsWith('bad.md'))!;
    expect(bad).toBeTruthy();
    expect(bad.warnings.length).toBeGreaterThan(0);
    expect(bad.title).toBe('Bad');
    expect(bad.id).toMatch(/^char_/);
  });
});
