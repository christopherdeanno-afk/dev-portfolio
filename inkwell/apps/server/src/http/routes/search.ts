import type { FastifyPluginAsyncZod } from 'fastify-type-provider-zod';
import { z } from 'zod';
import type { AppState } from '../state.js';
import type { SearchScope } from '../../retrieval/search.js';

export const SearchScopeSchema = z.object({
  kinds: z.array(z.string()).optional(),
  books: z.array(z.string()).optional(),
  manuscripts: z.array(z.string()).optional(),
  sections: z.array(z.string()).optional(),
  conversations: z.union([z.array(z.string()), z.boolean()]).optional(),
  authority: z.enum(['current', 'historical', 'any']).optional(),
  entities: z.array(z.string()).optional(),
  dateRange: z.object({ from: z.string().optional(), to: z.string().optional() }).optional(),
  excludePaths: z.array(z.string()).optional(),
  dialogue: z.boolean().optional(),
});

export const searchRoutes: FastifyPluginAsyncZod = async (app) => {
  const state = (app as unknown as { state: AppState }).state;

  app.post('/search', { schema: { body: z.object({ query: z.string().min(1), scope: SearchScopeSchema.optional(), limit: z.number().int().min(1).max(200).default(25) }) } }, async (req) => {
    const idx = state.requireIndex();
    const scope = req.body.scope ? (Object.fromEntries(Object.entries(req.body.scope).filter(([, v]) => v !== undefined)) as SearchScope) : {};
    return idx.search.search(req.body.query, scope, req.body.limit);
  });

  app.get('/entities', { schema: { querystring: z.object({ q: z.string().optional() }) } }, async (req) => {
    const idx = state.requireIndex();
    const rows = req.query.q
      ? idx.db.prepare('select distinct e.id, e.name, e.kind, e.status, e.doc_id as docId from entities e join entity_aliases a on a.entity_id = e.id where a.alias_norm like ? order by e.name limit 50').all(`%${req.query.q.toLowerCase()}%`)
      : idx.db.prepare('select id, name, kind, status, doc_id as docId from entities order by kind, name').all();
    return { entities: rows };
  });

  app.get('/entities/candidates', { schema: { querystring: z.object({ kind: z.string().optional() }) } }, async (req) => {
    const idx = state.requireIndex();
    const rows = req.query.kind
      ? idx.db.prepare('select name, kind_guess as kind, count from entity_candidates where kind_guess = ? order by count desc limit 50').all(req.query.kind)
      : idx.db.prepare('select name, kind_guess as kind, count from entity_candidates order by count desc limit 100').all();
    return { rows };
  });

  app.get('/entities/:id', { schema: { params: z.object({ id: z.string() }) } }, async (req) => {
    const idx = state.requireIndex();
    const e = idx.db.prepare('select e.id, e.name, e.kind, e.status, e.tier, d.path from entities e join documents d on d.id = e.doc_id where e.id = ?').get(req.params.id);
    if (!e) return { entity: null };
    const aliases = idx.db.prepare('select alias_norm as alias, source from entity_aliases where entity_id = ?').all(req.params.id);
    const mentions = idx.db
      .prepare(
        `select d.id as docId, d.path, d.title, d.type, d.is_current as isCurrent, d.tier, sum(m.count) as count, sum(m.dialogue) as dialogueChunks
         from entity_mentions m join documents d on d.id = m.doc_id where m.entity_id = ? group by d.id order by d.is_current desc, count desc`,
      )
      .all(req.params.id);
    const facts = idx.db.prepare('select text, doc_id as docId, tier, extracted_by as extractedBy from facts where entity_id = ?').all(req.params.id);
    const evidence = idx.search.characterEvidence(req.params.id, 'all', 6);
    return { entity: e, aliases, mentions, facts, evidence };
  });

  app.get('/summaries', async () => {
    const idx = state.requireIndex();
    const rows = idx.db.prepare("select target_id as docId, source_revision as revision, text from summaries where target_kind = 'chapter'").all() as { docId: string; revision: string; text: string }[];
    const docs = new Map(state.requireProject().scan.documents.map((d) => [d.id, d]));
    return {
      summaries: rows.map((r) => {
        let parsed: { synopsis?: string; scenes?: unknown[]; facts?: string[] } = {};
        try {
          parsed = JSON.parse(r.text) as typeof parsed;
        } catch {
          /* ignore */
        }
        return { docId: r.docId, stale: docs.get(r.docId)?.revision !== r.revision, synopsis: parsed.synopsis ?? '', scenes: parsed.scenes ?? [], facts: parsed.facts ?? [] };
      }),
    };
  });

  app.get('/index/status', async () => {
    const idx = state.index;
    if (!idx) return { state: null };
    return { state: idx.state() };
  });

  app.post('/index/rebuild', async () => {
    const idx = state.requireIndex();
    await idx.rebuild();
    return { state: idx.state() };
  });

  app.post('/index/retry', async () => {
    state.requireIndex().jobs.retryFailed();
    return { ok: true };
  });
};
