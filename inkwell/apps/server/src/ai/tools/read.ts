import { z } from 'zod';
import { AUTHORITY_TIERS } from '@inkwell/shared';
import { parseFrontMatter } from '../../model/frontmatter.js';
import { parseTranscript } from '../../conversations/transcript.js';
import type { SearchHit } from '../../retrieval/search.js';
import { ToolError, type ToolContext, type ToolRegistry } from './registry.js';

const ScopeSchema = z
  .object({
    kinds: z.array(z.string()).optional().describe('Document types: chapter, character, location, technology, world, faction, event, decision, note, research, scratch, inbox, outline, conversation'),
    books: z.array(z.string()).optional().describe('Book ids'),
    manuscripts: z.array(z.string()).optional().describe('Manuscript version ids (default: all, current weighted highest)'),
    sections: z.array(z.string()).optional().describe('Project-relative directory prefixes, e.g. "bible/technology"'),
    conversations: z.union([z.boolean(), z.array(z.string())]).optional().describe('true to include past AI conversations, or a list of conversation ids'),
    authority: z.enum(['current', 'historical', 'any']).optional().describe('"current" (default): current canon ranks first and rejected material is excluded. "historical": include superseded versions and rejected ideas equally — use when asked what was considered before. "any": everything, gently weighted.'),
    entities: z.array(z.string()).optional().describe('Entity names or ids the passages must mention'),
    dialogue: z.boolean().optional().describe('Prefer dialogue-heavy passages (voice/characterization)'),
  })
  .strict();

function resolveRef(tc: ToolContext, ref: string): { id: string; path: string } {
  const docs = tc.ctx.scan.documents;
  const norm = ref.replace(/^\/+/, '');
  const d = docs.find((x) => x.id === ref) ?? docs.find((x) => x.path === norm) ?? docs.find((x) => x.path.toLowerCase() === norm.toLowerCase()) ?? docs.find((x) => x.title.toLowerCase() === ref.toLowerCase());
  if (!d) throw new ToolError('NOT_FOUND', `No document matches "${ref}"`, 'Use search or list_structure to find ids and paths.');
  return { id: d.id, path: d.path };
}

function hitToSource(h: SearchHit) {
  return {
    chunkId: h.chunkId,
    docId: h.docId,
    path: h.path,
    title: h.title,
    type: h.type,
    headingPath: h.headingPath,
    tier: h.tier,
    tierWeight: AUTHORITY_TIERS[h.tier],
    isCurrentManuscript: h.isCurrent,
    revision: h.revision,
    charRange: h.charRange,
    text: h.text,
    matchedBy: h.why,
    ...(h.messageId ? { messageId: h.messageId, messageTs: h.messageTs } : {}),
  };
}

export function registerReadTools(reg: ToolRegistry): void {
  reg.register({
    name: 'search',
    description:
      'Search the whole open project: manuscript chapters (current and historical versions), story bible, timeline, decisions, notes, research and past AI conversations. Hybrid lexical + semantic + entity search. Returns ranked passages with provenance (path, revision, authority tier). Use quotes for exact phrases. Call it several times with different phrasings and scopes when investigating; follow leads (e.g. a conversation hit → read_conversation around that message; a chapter hit → read_document for the whole chapter).',
    input: z.object({
      query: z.string().min(1).describe('Natural-language query or keywords'),
      scope: ScopeSchema.optional(),
      limit: z.number().int().min(1).max(60).optional().describe('Default 20'),
    }),
    annotations: { readOnlyHint: true },
    progressLabel: (a) => `Searching for “${a.query.slice(0, 60)}”${a.scope?.conversations ? ' in conversations' : ''}…`,
    handler: async (tc, a) => {
      const scope = { ...(a.scope ?? {}) } as Record<string, unknown>;
      for (const k of Object.keys(scope)) if (scope[k] === undefined) delete scope[k];
      const r = await tc.index.search.search(a.query, scope, a.limit ?? 20);
      return {
        query: r.query,
        recognizedEntities: r.entities,
        candidates: r.candidates,
        hits: r.hits.map(hitToSource),
        note: 'Tiers: manuscript-current > canon > decision-accepted > outline > notes > conversation (brainstorm) > manuscript-historical > rejected. State which tier supports each claim.',
      };
    },
  });

  reg.register({
    name: 'read_document',
    description:
      'Read the full text of a document by id or project path: a chapter, story-bible entry, note, decision, outline or the AI instructions. Returns front matter, body, revision (needed for propose_edit) and authority tier. For very long documents use `range` (character offsets) or `scene` to page.',
    input: z.object({
      ref: z.string().describe('Document id (e.g. ch_…) or project-relative path'),
      range: z.object({ from: z.number().int().min(0), to: z.number().int().min(1) }).optional(),
      scene: z.number().int().min(1).optional().describe('1-based scene number within a chapter'),
    }),
    annotations: { readOnlyHint: true },
    progressLabel: (a) => `Reading ${a.ref.split('/').pop()}…`,
    handler: async (tc, a) => {
      const { id, path } = resolveRef(tc, a.ref);
      const rec = tc.ctx.scan.documents.find((d) => d.id === id)!;
      const { text, revision } = await tc.ctx.fs.readText(path);
      const parsed = parseFrontMatter(text);
      let body = parsed.body;
      let sliced: { from: number; to: number } | undefined;
      if (a.scene) {
        const parts = body.split(/^(?:\*\s*){3,}$/m);
        const s = parts[a.scene - 1];
        if (s === undefined) throw new ToolError('NOT_FOUND', `Chapter has ${parts.length} scenes`, 'Omit scene or pick a smaller number.');
        body = s.trim();
      } else if (a.range) {
        sliced = { from: a.range.from, to: Math.min(a.range.to, text.length) };
        body = text.slice(sliced.from, sliced.to);
      }
      return {
        id,
        path,
        title: rec.title,
        type: rec.type,
        tier: rec.tier,
        isCurrentManuscript: rec.isCurrentManuscript,
        revision,
        wordCount: rec.wordCount,
        frontMatter: rec.frontMatter,
        ...(sliced ? { range: sliced } : {}),
        ...(a.scene ? { scene: a.scene } : {}),
        text: body,
        warnings: rec.warnings,
      };
    },
  });

  reg.register({
    name: 'list_structure',
    description: 'Overview of the project: books → manuscript versions (which is current) → chapters with numbers, titles, status and word counts; then every other section with its documents (id, title, type, tier). Use to orient yourself or find a path/id.',
    input: z.object({ section: z.string().optional().describe('Limit to a top-level section such as "bible", "notes", "decisions", "timeline", "conversations"') }),
    annotations: { readOnlyHint: true },
    progressLabel: () => 'Looking at the project structure…',
    handler: async (tc, a) => {
      const scan = tc.ctx.scan;
      const chapters = scan.documents.filter((d) => d.type === 'chapter');
      const books = scan.books.map((b) => ({
        id: b.manifest.id,
        title: b.manifest.title,
        status: b.manifest.status,
        manuscripts: b.manuscripts.map((m) => ({
          id: m.manifest.id,
          name: m.manifest.name,
          path: m.path,
          isCurrent: m.manifest.id === b.manifest.currentManuscript,
          chapters: m.chapterPaths.map((p) => {
            const c = chapters.find((x) => x.path === p)!;
            return { id: c.id, path: c.path, number: c.number ?? null, title: c.title, status: c.status ?? 'draft', words: c.wordCount };
          }),
        })),
      }));
      const others = scan.documents
        .filter((d) => d.type !== 'chapter' && (!a.section || d.path.startsWith(a.section.replace(/\/$/, '') + '/') || d.section === a.section))
        .map((d) => ({ id: d.id, path: d.path, title: d.title, type: d.type, tier: d.tier, status: d.status ?? null, words: d.wordCount }));
      return { project: { id: scan.manifest.id, title: scan.manifest.title, author: scan.manifest.author ?? null }, books: a.section && a.section !== 'books' ? [] : books, documents: others };
    },
  });

  reg.register({
    name: 'get_entity',
    description: 'Everything known about a character, location, technology, faction or world element: its story-bible record (front matter + text), aliases, extracted facts with provenance, where it is mentioned (per chapter, current version first), related decisions, and a few representative manuscript passages. Resolves names and aliases.',
    input: z.object({ nameOrId: z.string() }),
    annotations: { readOnlyHint: true },
    progressLabel: (a) => `Looking up ${a.nameOrId}…`,
    handler: async (tc, a) => {
      const ents = tc.index.search.detectEntities(a.nameOrId, [a.nameOrId]);
      const e = ents[0];
      if (!e) {
        const cand = tc.ctx.scan.documents.filter((d) => ['character', 'location', 'technology', 'world', 'faction'].includes(d.type) && d.title.toLowerCase().includes(a.nameOrId.toLowerCase()));
        throw new ToolError('NOT_FOUND', `No story-bible entity matches "${a.nameOrId}"`, cand.length ? `Similar: ${cand.map((c) => c.title).join(', ')}` : 'The entity may only exist in prose; try search with the name.');
      }
      const db = tc.index.db;
      const rec = tc.ctx.scan.documents.find((d) => d.id === e.id)!;
      const { text, revision } = await tc.ctx.fs.readText(rec.path);
      const aliases = (db.prepare('select alias_norm as alias, source from entity_aliases where entity_id = ?').all(e.id) as { alias: string; source: string }[]).map((r) => r.alias);
      const mentions = db
        .prepare(
          `select d.id as docId, d.path, d.title, d.type, d.is_current as isCurrent, d.tier, sum(m.count) as count
           from entity_mentions m join documents d on d.id = m.doc_id where m.entity_id = ? group by d.id order by d.is_current desc, count desc limit 40`,
        )
        .all(e.id);
      const facts = db.prepare('select f.text, f.tier, d.path, f.doc_revision as revision from facts f join documents d on d.id = f.doc_id where f.entity_id = ?').all(e.id);
      const decisions = tc.ctx.scan.documents.filter((d) => d.type === 'decision' && (d.title.toLowerCase().includes(e.name.toLowerCase()) || (Array.isArray(d.frontMatter['related']) && (d.frontMatter['related'] as string[]).includes(e.id)))).map((d) => ({ id: d.id, path: d.path, title: d.title, status: d.status }));
      const evidence = tc.index.search.characterEvidence(e.id, 'all', 4).map(hitToSource);
      return { entity: { id: e.id, name: e.name, kind: e.kind, status: rec.status ?? null, tier: rec.tier, path: rec.path, revision }, record: { frontMatter: rec.frontMatter, text: parseFrontMatter(text).body }, aliases, facts, mentions, decisions, evidence };
    },
  });

  reg.register({
    name: 'get_character_evidence',
    description: "Representative passages from the CURRENT manuscript showing how a character speaks and acts — original prose is stronger evidence of voice than any summary. Use before judging whether something 'sounds like' a character or when writing their dialogue.",
    input: z.object({ name: z.string(), mode: z.enum(['dialogue', 'action', 'all']).optional(), limit: z.number().int().min(1).max(20).optional() }),
    annotations: { readOnlyHint: true },
    progressLabel: (a) => `Gathering ${a.name}'s scenes…`,
    handler: async (tc, a) => {
      const e = tc.index.search.detectEntities(a.name, [a.name])[0];
      if (!e) throw new ToolError('NOT_FOUND', `Unknown character "${a.name}"`, 'Check spelling or use search.');
      const hits = tc.index.search.characterEvidence(e.id, a.mode ?? 'all', a.limit ?? 8);
      return { entity: e, passages: hits.map(hitToSource) };
    },
  });

  reg.register({
    name: 'get_mentions',
    description: 'Every passage mentioning an entity, grouped by document, current manuscript first. Good for "find every place X is mentioned" and continuity checks (e.g. ages, dates, distances).',
    input: z.object({ nameOrId: z.string(), scope: ScopeSchema.optional(), limit: z.number().int().min(1).max(100).optional() }),
    annotations: { readOnlyHint: true },
    progressLabel: (a) => `Finding mentions of ${a.nameOrId}…`,
    handler: async (tc, a) => {
      const e = tc.index.search.detectEntities(a.nameOrId, [a.nameOrId])[0];
      if (!e) throw new ToolError('NOT_FOUND', `Unknown entity "${a.nameOrId}"`);
      const r = await tc.index.search.search(e.name, { ...(a.scope ?? {}), entities: [e.id], authority: a.scope?.authority ?? 'any' } as Record<string, unknown>, a.limit ?? 40);
      const grouped = new Map<string, ReturnType<typeof hitToSource>[]>();
      for (const h of r.hits) grouped.set(h.path, [...(grouped.get(h.path) ?? []), hitToSource(h)]);
      return { entity: e, documents: [...grouped.entries()].map(([path, passages]) => ({ path, title: passages[0]!.title, tier: passages[0]!.tier, passages })) };
    },
  });

  reg.register({
    name: 'get_timeline',
    description: 'Story-chronology events from timeline/, ordered by their sort key, with participants, locations, sources and status.',
    input: z.object({ from: z.number().optional(), to: z.number().optional(), participant: z.string().optional() }),
    annotations: { readOnlyHint: true },
    progressLabel: () => 'Reading the timeline…',
    handler: async (tc, a) => {
      const events = tc.ctx.scan.documents
        .filter((d) => d.type === 'event')
        .map((d) => ({ id: d.id, path: d.path, title: d.title, when: d.frontMatter['when'] ?? null, sort: Number(d.frontMatter['sort'] ?? 0), participants: d.frontMatter['participants'] ?? [], locations: d.frontMatter['locations'] ?? [], sources: d.frontMatter['sources'] ?? [], status: d.status ?? 'canon', tier: d.tier }))
        .filter((e) => (a.from === undefined || e.sort >= a.from) && (a.to === undefined || e.sort <= a.to))
        .filter((e) => !a.participant || (Array.isArray(e.participants) && (e.participants as string[]).some((p) => p.toLowerCase().includes(a.participant!.toLowerCase()))))
        .sort((x, y) => x.sort - y.sort);
      return { events };
    },
  });

  reg.register({
    name: 'get_decisions',
    description: 'Recorded author decisions from decisions/: accepted (canon-level), rejected (searchable history, NOT canon), open questions, superseded. Each has provenance to the conversation/document where it was made.',
    input: z.object({ status: z.enum(['accepted', 'rejected', 'open', 'superseded']).optional(), topic: z.string().optional().describe('Filter by words in title/body') }),
    annotations: { readOnlyHint: true },
    progressLabel: () => 'Checking recorded decisions…',
    handler: async (tc, a) => {
      const out = [];
      for (const d of tc.ctx.scan.documents.filter((x) => x.type === 'decision')) {
        if (a.status && d.status !== a.status) continue;
        const { text } = await tc.ctx.fs.readText(d.path);
        const body = parseFrontMatter(text).body;
        if (a.topic && !(d.title + ' ' + body).toLowerCase().includes(a.topic.toLowerCase())) continue;
        out.push({ id: d.id, path: d.path, title: d.title, status: d.status ?? 'open', tier: d.tier, decidedAt: d.frontMatter['decidedAt'] ?? null, sources: d.frontMatter['sources'] ?? [], text: body.slice(0, 2000) });
      }
      return { decisions: out };
    },
  });

  reg.register({
    name: 'read_conversation',
    description: 'Read messages from a past AI conversation (by conversation id) — a window around a message id, or a range by index. Use after a search hit in a conversation to see the surrounding discussion and what was decided.',
    input: z.object({
      conversationId: z.string(),
      aroundMessageId: z.string().optional(),
      from: z.number().int().min(0).optional(),
      to: z.number().int().min(0).optional(),
      window: z.number().int().min(1).max(40).optional().describe('Messages on each side of aroundMessageId (default 6)'),
    }),
    annotations: { readOnlyHint: true },
    progressLabel: () => 'Re-reading an earlier conversation…',
    handler: async (tc, a) => {
      const d = tc.ctx.scan.documents.find((x) => x.id === a.conversationId && x.type === 'conversation');
      if (!d) throw new ToolError('NOT_FOUND', `No conversation ${a.conversationId}`);
      const { text } = await tc.ctx.fs.readText(d.path);
      const t = parseTranscript(text);
      let from = a.from ?? 0;
      let to = a.to ?? t.messages.length;
      if (a.aroundMessageId) {
        const i = t.messages.findIndex((m) => m.meta.id === a.aroundMessageId);
        if (i < 0) throw new ToolError('NOT_FOUND', 'Message not in this conversation');
        const w = a.window ?? 6;
        from = Math.max(0, i - w);
        to = Math.min(t.messages.length, i + w + 1);
      }
      return {
        conversation: { id: d.id, title: d.title, path: d.path, created: t.frontMatter.created ?? null, archived: t.frontMatter.archived, messageCount: t.messages.length, tier: 'conversation' },
        range: { from, to },
        messages: t.messages.slice(from, to).map((m, i) => ({ index: from + i, id: m.meta.id, role: m.role, ts: m.meta.ts, text: m.text.slice(0, 6000) })),
      };
    },
  });

  reg.register({
    name: 'get_revision_history',
    description: "A document's saved revisions (git history): who changed it (human / ai / external), when, and the commit id. Use read_revision to view old content.",
    input: z.object({ ref: z.string(), limit: z.number().int().min(1).max(100).optional() }),
    annotations: { readOnlyHint: true },
    handler: async (tc, a) => {
      const { path } = resolveRef(tc, a.ref);
      await tc.ctx.history.flush();
      const revs = await tc.ctx.history.log(path, a.limit ?? 30);
      return { path, revisions: revs.map((r) => ({ commit: r.hash, date: r.date, actor: r.actor, op: r.op, subject: r.subject, pathAtCommit: r.path ?? path })) };
    },
  });

  reg.register({
    name: 'read_revision',
    description: 'Content of a document at an earlier commit (from get_revision_history).',
    input: z.object({ commit: z.string().describe('Commit hash, from get_revision_history'), path: z.string() }),
    annotations: { readOnlyHint: true },
    handler: async (tc, a) => {
      if (!/^[0-9a-f]{7,40}$/.test(a.commit)) throw new ToolError('NOT_FOUND', `No revision ${a.commit}`);
      const norm = tc.ctx.fs.normalize(a.path);
      const text = await tc.ctx.history.show(a.commit, norm);
      return { commit: a.commit, path: norm, text: parseFrontMatter(text).body, tier: 'manuscript-historical' };
    },
  });

  reg.register({
    name: 'compare_manuscripts',
    description: 'Pair chapters between two manuscript versions (by lineage, number or title) and report which changed. Use for "what did I change between v1 and v2".',
    input: z.object({ manuscriptA: z.string().describe('manuscript id or path'), manuscriptB: z.string() }),
    annotations: { readOnlyHint: true },
    handler: async (tc, a) => {
      const all = tc.ctx.scan.books.flatMap((b) => b.manuscripts);
      const find = (ref: string) => all.find((m) => m.manifest.id === ref || m.path === ref || m.manifest.name.toLowerCase() === ref.toLowerCase());
      const A = find(a.manuscriptA);
      const B = find(a.manuscriptB);
      if (!A || !B) throw new ToolError('NOT_FOUND', 'Unknown manuscript version', `Known: ${all.map((m) => `${m.manifest.name} (${m.manifest.id})`).join(', ')}`);
      const docs = tc.ctx.scan.documents.filter((d) => d.type === 'chapter');
      const inA = docs.filter((d) => d.path.startsWith(A.path + '/'));
      const inB = docs.filter((d) => d.path.startsWith(B.path + '/'));
      const pairs = inA.map((da) => {
        const db = inB.find((x) => x.frontMatter['derivedFrom'] === da.id || da.frontMatter['derivedFrom'] === x.id) ?? inB.find((x) => x.number !== undefined && x.number === da.number) ?? inB.find((x) => x.title.toLowerCase() === da.title.toLowerCase());
        return { title: da.title, a: { id: da.id, path: da.path, words: da.wordCount }, b: db ? { id: db.id, path: db.path, words: db.wordCount } : null, changed: db ? db.revision !== da.revision : true };
      });
      const onlyB = inB.filter((x) => !pairs.some((p) => p.b?.id === x.id)).map((x) => ({ title: x.title, id: x.id, path: x.path }));
      return { a: { id: A.manifest.id, name: A.manifest.name }, b: { id: B.manifest.id, name: B.manifest.name }, pairs, onlyInB: onlyB };
    },
  });
}
