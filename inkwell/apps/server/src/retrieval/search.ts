import type Database from 'better-sqlite3';
import { AUTHORITY_TIERS, type AuthorityTier } from '@inkwell/shared';
import { ftsQuote } from '../index/db.js';
import type { EmbeddingIndexer } from '../index/embeddings.js';
import { normalizeName } from '../index/entities.js';

export type Authority = 'current' | 'historical' | 'any';

export interface SearchScope {
  /** document types to include (default: everything except conversations unless asked) */
  kinds?: string[];
  books?: string[];
  manuscripts?: string[];
  sections?: string[];
  /** restrict to these conversation ids (or include conversations at all) */
  conversations?: string[] | boolean;
  authority?: Authority;
  /** entity ids or names the results must mention */
  entities?: string[];
  /** ISO date range on conversation messages / document created */
  dateRange?: { from?: string; to?: string };
  /** paths to exclude (conversation-level exclusions) */
  excludePaths?: string[];
  /** prefer dialogue-heavy chunks (characterization) */
  dialogue?: boolean;
}

export interface SearchHit {
  chunkId: string;
  docId: string;
  path: string;
  title: string;
  type: string;
  headingPath: string;
  tier: AuthorityTier;
  isCurrent: boolean;
  bookId: string | null;
  manuscriptId: string | null;
  revision: string;
  charRange: [number, number];
  text: string;
  score: number;
  why: string[];
  /** for conversation hits */
  messageId?: string;
  messageTs?: string;
  /** source revision differs from the document's current revision (should not happen post-sync; kept for safety) */
  stale: boolean;
}

export interface SearchResult {
  hits: SearchHit[];
  entities: { id: string; name: string; kind: string }[];
  query: string;
  tookMs: number;
  candidates: number;
}

interface ChunkRow {
  id: string;
  docId: string;
  path: string;
  title: string;
  type: string;
  headingPath: string;
  tier: AuthorityTier;
  isCurrent: number;
  bookId: string | null;
  manuscriptId: string | null;
  docRevision: string;
  currentRevision: string;
  charStart: number;
  charEnd: number;
  text: string;
  kind: string;
  ord: number;
  section: string;
  created: string | null;
}

const RRF_K = 60;

/**
 * Hybrid retrieval over one project's index: FTS5 (bm25) + trigram fuzzy +
 * vector KNN + entity mentions, fused with reciprocal rank fusion, weighted by
 * source authority, deduplicated and expanded with neighbouring chunks.
 */
export class SearchService {
  constructor(
    private db: Database.Database,
    private embeddings: EmbeddingIndexer | null,
  ) {}

  async search(query: string, scope: SearchScope = {}, limit = 25): Promise<SearchResult> {
    const started = Date.now();
    const q = query.trim();
    const authority = scope.authority ?? 'current';
    const entities = this.detectEntities(q, scope.entities);
    const filter = this.buildFilter(scope, authority);

    const lists: { name: string; ids: string[] }[] = [];
    const fts = this.ftsCandidates(q, filter, 80);
    if (fts.length) lists.push({ name: 'text', ids: fts });
    if (this.looksLikeName(q)) {
      const tri = this.trigramCandidates(q, filter, 40);
      if (tri.length) lists.push({ name: 'fuzzy', ids: tri });
    }
    if (this.embeddings && q.length > 2) {
      try {
        const vec = await this.vectorCandidates(q, filter, scope, 80);
        if (vec.length) lists.push({ name: 'semantic', ids: vec });
      } catch {
        /* embeddings unavailable → lexical only */
      }
    }
    for (const e of entities) {
      const ids = this.entityCandidates(e.id, filter, scope.dialogue ?? false, 60);
      if (ids.length) lists.push({ name: `entity:${e.name}`, ids });
    }

    // reciprocal rank fusion
    const fused = new Map<string, { score: number; why: Set<string> }>();
    for (const l of lists) {
      l.ids.forEach((id, rank) => {
        const cur = fused.get(id) ?? { score: 0, why: new Set<string>() };
        cur.score += 1 / (RRF_K + rank);
        cur.why.add(l.name);
        fused.set(id, cur);
      });
    }
    // agreement bonus: found by more than one method
    for (const v of fused.values()) if (v.why.size > 1) v.score *= 1 + 0.15 * (v.why.size - 1);

    const rows = this.loadChunks([...fused.keys()]);
    const hits: SearchHit[] = [];
    for (const r of rows) {
      const f = fused.get(r.id)!;
      let score = f.score;
      const w = AUTHORITY_TIERS[r.tier] ?? 0.5;
      if (authority === 'current') score *= w;
      else if (authority === 'any') score *= 0.5 + w / 2; // gentle preference, no exclusion
      if (r.type === 'conversation' && r.created) {
        const ageDays = (Date.now() - Date.parse(r.created)) / 86_400_000;
        if (Number.isFinite(ageDays)) score *= 1 + Math.max(0, 0.1 - ageDays / 3650);
      }
      if (scope.dialogue && r.kind === 'dialogue-heavy') score *= 1.3;
      const hit: SearchHit = {
        chunkId: r.id,
        docId: r.docId,
        path: r.path,
        title: r.title,
        type: r.type,
        headingPath: r.headingPath,
        tier: r.tier,
        isCurrent: !!r.isCurrent,
        bookId: r.bookId,
        manuscriptId: r.manuscriptId,
        revision: r.docRevision,
        charRange: [r.charStart, r.charEnd],
        text: r.text,
        score,
        why: [...f.why],
        stale: r.docRevision !== r.currentRevision,
      };
      if (r.type === 'conversation' && r.id.startsWith('msg:')) {
        hit.messageId = r.id.slice(4);
        const ts = this.db.prepare('select ts from messages where id = ?').pluck().get(hit.messageId) as string | undefined;
        if (ts) hit.messageTs = ts;
      }
      hits.push(hit);
    }
    hits.sort((a, b) => b.score - a.score);

    // dedupe: keep the best chunk per (doc, scene-ish window); drop overlapping neighbours
    const kept: SearchHit[] = [];
    const perDoc = new Map<string, SearchHit[]>();
    for (const h of hits) {
      const list = perDoc.get(h.docId) ?? [];
      if (list.some((k) => Math.abs(k.charRange[0] - h.charRange[0]) < 400)) continue;
      if (list.length >= 4) continue; // at most 4 passages from one document in the first pass
      list.push(h);
      perDoc.set(h.docId, list);
      kept.push(h);
      if (kept.length >= limit) break;
    }

    // expand short hits with neighbouring chunk text so the reader gets a coherent passage
    for (const h of kept) if (h.text.length < 600 && !h.chunkId.startsWith('msg:')) this.expandWithNeighbours(h);

    return { hits: kept, entities, query: q, tookMs: Date.now() - started, candidates: fused.size };
  }

  // ---------- candidate generators ----------

  private ftsCandidates(q: string, filter: Filter, limit: number): string[] {
    const expr = toFtsQuery(q);
    if (!expr) return [];
    try {
      return (
        this.db
          .prepare(
            `select c.id from chunks_fts f join chunks c on c.rowid = f.rowid join documents d on d.id = c.doc_id
             where chunks_fts match ? ${filter.sql} order by bm25(chunks_fts, 1.0, 0.6, 0.8) limit ?`,
          )
          .pluck()
          .all(expr, ...filter.params, limit) as string[]
      );
    } catch {
      // malformed query for FTS (rare with quoting) → fall back to plain OR of quoted words
      const words = q.split(/\s+/).filter(Boolean).map(ftsQuote).join(' OR ');
      if (!words) return [];
      return this.db
        .prepare(`select c.id from chunks_fts f join chunks c on c.rowid = f.rowid join documents d on d.id = c.doc_id where chunks_fts match ? ${filter.sql} order by bm25(chunks_fts) limit ?`)
        .pluck()
        .all(words, ...filter.params, limit) as string[];
    }
  }

  private trigramCandidates(q: string, filter: Filter, limit: number): string[] {
    const terms = q.split(/\s+/).filter((w) => w.length >= 3);
    if (!terms.length) return [];
    const expr = terms.map(ftsQuote).join(' ');
    try {
      return this.db
        .prepare(`select c.id from chunks_trigram t join chunks c on c.rowid = t.rowid join documents d on d.id = c.doc_id where chunks_trigram match ? ${filter.sql} order by bm25(chunks_trigram) limit ?`)
        .pluck()
        .all(expr, ...filter.params, limit) as string[];
    } catch {
      return [];
    }
  }

  private async vectorCandidates(q: string, filter: Filter, scope: SearchScope, k: number): Promise<string[]> {
    const v = await this.embeddings!.embedQuery(q);
    // vec0 supports metadata filters on declared columns; apply the cheap ones there, the rest via join
    const vecFilters: string[] = [];
    const vecParams: unknown[] = [];
    if (scope.authority === 'current') {
      /* no hard filter: historical still allowed, just weighted */
    }
    if (scope.books?.length === 1) {
      vecFilters.push('book_id = ?');
      vecParams.push(scope.books[0]);
    }
    if (scope.manuscripts?.length === 1) {
      vecFilters.push('manuscript_id = ?');
      vecParams.push(scope.manuscripts[0]);
    }
    const rows = this.db
      .prepare(
        `select v.chunk_id as id from chunk_vec v join chunks c on c.id = v.chunk_id join documents d on d.id = c.doc_id
         where v.embedding match ? and k = ? ${vecFilters.map((f) => 'and v.' + f).join(' ')} ${filter.sql} order by v.distance`,
      )
      .pluck()
      .all(v, k, ...vecParams, ...filter.params) as string[];
    return rows;
  }

  private entityCandidates(entityId: string, filter: Filter, dialogueFirst: boolean, limit: number): string[] {
    return this.db
      .prepare(
        `select c.id from entity_mentions m join chunks c on c.id = m.chunk_id join documents d on d.id = c.doc_id
         where m.entity_id = ? ${filter.sql} order by ${dialogueFirst ? 'm.dialogue desc, ' : ''} m.count desc, d.is_current desc limit ?`,
      )
      .pluck()
      .all(entityId, ...filter.params, limit) as string[];
  }

  // ---------- helpers ----------

  detectEntities(q: string, explicit?: string[]): { id: string; name: string; kind: string }[] {
    const out = new Map<string, { id: string; name: string; kind: string }>();
    const byId = this.db.prepare('select id, name, kind from entities where id = ?');
    const byAlias = this.db.prepare('select e.id, e.name, e.kind from entity_aliases a join entities e on e.id = a.entity_id where a.alias_norm = ?');
    for (const e of explicit ?? []) {
      const r = (byId.get(e) as { id: string; name: string; kind: string } | undefined) ?? (byAlias.all(normalizeName(e)) as { id: string; name: string; kind: string }[])[0];
      if (r) out.set(r.id, r);
    }
    // scan query n-grams (up to 3 words) against aliases; multi-word first so "Elara Veyne" beats "Elara"
    const words = normalizeName(q).split(' ').filter(Boolean);
    const used = new Set<number>();
    for (let n = 3; n >= 1; n--) {
      for (let i = 0; i + n <= words.length; i++) {
        if ([...Array(n).keys()].some((k) => used.has(i + k))) continue;
        const rows = byAlias.all(words.slice(i, i + n).join(' ')) as { id: string; name: string; kind: string }[];
        if (rows.length === 1 || (rows.length > 1 && n > 1)) {
          for (const r of rows) out.set(r.id, r);
          for (let k = 0; k < n; k++) used.add(i + k);
        }
      }
    }
    return [...out.values()];
  }

  private looksLikeName(q: string): boolean {
    const words = q.trim().split(/\s+/);
    return words.length <= 3 && words.some((w) => /^[A-Z]/.test(w));
  }

  private buildFilter(scope: SearchScope, authority: Authority): Filter {
    const sql: string[] = [];
    const params: unknown[] = [];
    const kinds = scope.kinds ? [...scope.kinds] : null;
    const includeConversations = scope.conversations === true || Array.isArray(scope.conversations) || (kinds?.includes('conversation') ?? false) || (!kinds && scope.conversations !== false);
    if (kinds && !kinds.includes('conversation') && includeConversations) kinds.push('conversation');
    if (kinds) {
      sql.push(`d.type in (${kinds.map(() => '?').join(',')})`);
      params.push(...kinds);
    } else if (!includeConversations) sql.push("d.type != 'conversation'");
    if (Array.isArray(scope.conversations)) {
      sql.push(`(d.type != 'conversation' or d.id in (${scope.conversations.map(() => '?').join(',')}))`);
      params.push(...scope.conversations);
    }
    if (scope.books?.length) {
      sql.push(`(d.book_id in (${scope.books.map(() => '?').join(',')}) or d.book_id is null)`);
      params.push(...scope.books);
    }
    if (scope.manuscripts?.length) {
      sql.push(`(d.manuscript_id in (${scope.manuscripts.map(() => '?').join(',')}) or d.manuscript_id is null)`);
      params.push(...scope.manuscripts);
    }
    if (scope.sections?.length) {
      sql.push(`(${scope.sections.map(() => '(d.path = ? or d.path like ?)').join(' or ')})`);
      for (const s of scope.sections) params.push(s, s.replace(/\/$/, '') + '/%');
    }
    if (scope.excludePaths?.length) {
      for (const p of scope.excludePaths) {
        sql.push('d.path != ? and d.path not like ?');
        params.push(p, p.replace(/\/$/, '') + '/%');
      }
    }
    if (authority === 'current') {
      // hard-exclude only what can never be "current state": rejected material and unaccepted suggestions
      sql.push("d.tier not in ('rejected', 'ai-suggestion')");
    }
    if (scope.dateRange?.from) {
      sql.push("(d.type != 'conversation' or d.created >= ?)");
      params.push(scope.dateRange.from);
    }
    if (scope.dateRange?.to) {
      sql.push("(d.type != 'conversation' or d.created <= ?)");
      params.push(scope.dateRange.to);
    }
    return { sql: sql.length ? 'and ' + sql.join(' and ') : '', params };
  }

  private loadChunks(ids: string[]): ChunkRow[] {
    if (!ids.length) return [];
    const out: ChunkRow[] = [];
    const stmt = this.db.prepare(
      `select c.id, c.doc_id as docId, d.path, d.title, d.type, c.heading_path as headingPath, d.tier, d.is_current as isCurrent, d.book_id as bookId,
              d.manuscript_id as manuscriptId, c.doc_revision as docRevision, d.revision as currentRevision, c.char_start as charStart, c.char_end as charEnd,
              c.text, c.kind, c.ord, d.section, d.created
       from chunks c join documents d on d.id = c.doc_id where c.id in (${ids.map(() => '?').join(',')})`,
    );
    for (let i = 0; i < ids.length; i += 500) out.push(...(stmt.all(...ids.slice(i, i + 500)) as ChunkRow[]));
    return out;
  }

  private expandWithNeighbours(h: SearchHit): void {
    const cur = this.db.prepare('select ord, scene_index as scene from chunks where id = ?').get(h.chunkId) as { ord: number; scene: number } | undefined;
    if (!cur) return;
    const nb = this.db
      .prepare('select text, char_start as s, char_end as e, ord from chunks where doc_id = ? and scene_index = ? and ord between ? and ? order by ord')
      .all(h.docId, cur.scene, cur.ord - 1, cur.ord + 1) as { text: string; s: number; e: number; ord: number }[];
    if (nb.length <= 1) return;
    h.text = nb.map((n) => n.text).join('\n\n');
    h.charRange = [nb[0]!.s, nb[nb.length - 1]!.e];
    h.why.push('expanded');
  }

  /** Representative passages for characterization: dialogue-heavy chunks with strong mention density, spread across chapters. */
  characterEvidence(entityId: string, mode: 'dialogue' | 'action' | 'all' = 'all', n = 8): SearchHit[] {
    const rows = this.db
      .prepare(
        `select c.id, m.count, m.dialogue, d.path from entity_mentions m join chunks c on c.id = m.chunk_id join documents d on d.id = c.doc_id
         where m.entity_id = ? and d.type = 'chapter' and d.is_current = 1 ${mode === 'dialogue' ? 'and m.dialogue = 1' : mode === 'action' ? 'and m.dialogue = 0' : ''}
         order by m.count desc limit 200`,
      )
      .all(entityId) as { id: string; count: number; dialogue: number; path: string }[];
    // spread: at most 2 per chapter
    const perDoc = new Map<string, number>();
    const chosen: string[] = [];
    for (const r of rows) {
      const c = perDoc.get(r.path) ?? 0;
      if (c >= 2) continue;
      perDoc.set(r.path, c + 1);
      chosen.push(r.id);
      if (chosen.length >= n) break;
    }
    const chunks = this.loadChunks(chosen);
    return chunks.map((r) => ({
      chunkId: r.id,
      docId: r.docId,
      path: r.path,
      title: r.title,
      type: r.type,
      headingPath: r.headingPath,
      tier: r.tier,
      isCurrent: !!r.isCurrent,
      bookId: r.bookId,
      manuscriptId: r.manuscriptId,
      revision: r.docRevision,
      charRange: [r.charStart, r.charEnd] as [number, number],
      text: r.text,
      score: 1,
      why: ['character-evidence'],
      stale: r.docRevision !== r.currentRevision,
    }));
  }
}

interface Filter {
  sql: string;
  params: unknown[];
}

/**
 * Turn a human query into an FTS5 expression: quoted phrases stay phrases,
 * remaining words are ANDed with prefix matching on the last word; if that
 * yields nothing the caller falls back to OR.
 */
export function toFtsQuery(q: string): string | null {
  const phrases: string[] = [];
  const rest = q.replace(/"([^"]+)"/g, (_m, p: string) => {
    phrases.push(ftsQuote(p));
    return ' ';
  });
  const words = rest
    .split(/\s+/)
    .map((w) => w.replace(/[^\p{L}\p{N}'’-]/gu, ''))
    .filter((w) => w.length > 1 && !STOP.has(w.toLowerCase()));
  const parts = [...phrases, ...words.map((w, i) => (i === words.length - 1 && w.length >= 4 ? `${ftsQuote(w)}*` : ftsQuote(w)))];
  if (!parts.length) return null;
  if (parts.length === 1) return parts[0]!;
  // AND of everything, but allow near-misses: (a AND b AND c) OR (a AND b) style is too expensive; use NEAR for 2-4 terms
  return parts.join(' AND ');
}

const STOP = new Set(['the', 'a', 'an', 'and', 'or', 'of', 'to', 'in', 'on', 'at', 'is', 'was', 'were', 'be', 'that', 'this', 'it', 'we', 'i', 'you', 'did', 'do', 'does', 'when', 'what', 'how', 'why', 'where', 'about', 'with', 'for', 'from', 'remember', 'figured', 'out', 'had', 'have', 'has', 'already']);
