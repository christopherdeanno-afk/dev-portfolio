import type Database from 'better-sqlite3';
import { newId } from '@inkwell/shared';
import type { ProjectContext } from '../project/context.js';
import { RevisionConflictError } from '../fs/atomic.js';

export type Edit = { find: string; replace: string } | { range: { from: number; to: number }; replace: string } | { fullText: string } | { insertAt: number; text: string };

export type ProposalState = 'pending' | 'accepted' | 'rejected' | 'superseded' | 'conflict';

export interface Proposal {
  id: string;
  convId: string | null;
  messageId: string | null;
  path: string;
  baseRevision: string;
  edits: Edit[];
  rationale: string | null;
  state: ProposalState;
  created: string;
  resolved: string | null;
  resultRevision: string | null;
  client: string;
  /** derived on read */
  proposedText?: string;
  baseText?: string;
  currentRevision?: string;
  stale?: boolean;
}

export class EditApplyError extends Error {
  constructor(
    readonly code: 'ANCHOR_NOT_FOUND' | 'ANCHOR_AMBIGUOUS' | 'RANGE_INVALID',
    message: string,
  ) {
    super(message);
  }
}

/** Apply anchored edits to a text. Deterministic; throws on ambiguity so the model can re-anchor. */
export function applyEdits(base: string, edits: Edit[]): string {
  let text = base;
  // apply range/insert edits from the end so offsets remain valid; anchored edits any order
  const ranged = edits.filter((e): e is Extract<Edit, { range: unknown }> | Extract<Edit, { insertAt: number }> => 'range' in e || 'insertAt' in e).sort((a, b) => ('range' in b ? b.range.from : b.insertAt) - ('range' in a ? a.range.from : a.insertAt));
  for (const e of edits) if ('fullText' in e) return e.fullText;
  for (const e of ranged) {
    if ('range' in e) {
      if (e.range.from < 0 || e.range.to > text.length || e.range.from > e.range.to) throw new EditApplyError('RANGE_INVALID', `Range ${e.range.from}-${e.range.to} is outside the document (length ${text.length})`);
      text = text.slice(0, e.range.from) + e.replace + text.slice(e.range.to);
    } else {
      if (e.insertAt < 0 || e.insertAt > text.length) throw new EditApplyError('RANGE_INVALID', `insertAt ${e.insertAt} is outside the document`);
      text = text.slice(0, e.insertAt) + e.text + text.slice(e.insertAt);
    }
  }
  for (const e of edits) {
    if (!('find' in e)) continue;
    const first = text.indexOf(e.find);
    if (first < 0) {
      // tolerate whitespace/quote differences
      const loose = looseFind(text, e.find);
      if (!loose) throw new EditApplyError('ANCHOR_NOT_FOUND', `Could not find the text to replace: "${e.find.slice(0, 80)}${e.find.length > 80 ? '…' : ''}"`);
      text = text.slice(0, loose.from) + e.replace + text.slice(loose.to);
      continue;
    }
    if (text.indexOf(e.find, first + 1) >= 0) throw new EditApplyError('ANCHOR_AMBIGUOUS', `The text to replace occurs more than once; include more surrounding text: "${e.find.slice(0, 80)}"`);
    text = text.slice(0, first) + e.replace + text.slice(first + e.find.length);
  }
  return text;
}

function looseFind(text: string, needle: string): { from: number; to: number } | null {
  const norm = (s: string) => s.replace(/[“”]/g, '"').replace(/[‘’]/g, "'").replace(/\s+/g, ' ');
  const nt = norm(text);
  const nn = norm(needle);
  const i = nt.indexOf(nn);
  if (i < 0 || nt.indexOf(nn, i + 1) >= 0) return null;
  // map normalized offsets back: walk both strings
  let ti = 0;
  let ni = 0;
  let from = -1;
  while (ti < text.length && ni <= i + nn.length) {
    if (ni === i && from < 0) from = ti;
    const ch = text[ti]!;
    const isWs = /\s/.test(ch);
    if (isWs) {
      while (ti + 1 < text.length && /\s/.test(text[ti + 1]!)) ti++;
    }
    ti++;
    ni++;
  }
  if (from < 0) return null;
  return { from, to: ti - (ni - (i + nn.length)) };
}

/**
 * AI edit proposals: stored in the derived DB (they are suggestions, tier
 * "ai-suggestion"); acceptance goes through the normal save path and is
 * recorded in the transcript + git trailers.
 */
export class ProposalService {
  constructor(
    private db: Database.Database,
    private ctx: ProjectContext,
  ) {}

  async create(p: { path: string; baseRevision: string; edits: Edit[]; rationale?: string; convId?: string; messageId?: string; client: string }): Promise<Proposal> {
    const norm = this.ctx.fs.normalize(p.path);
    const { text, revision } = await this.ctx.fs.readText(norm);
    if (revision !== p.baseRevision) throw new RevisionConflictError(norm, p.baseRevision, revision);
    applyEdits(text, p.edits); // validate anchors now so the model gets immediate feedback
    const id = newId('proposal');
    const created = new Date().toISOString();
    this.db
      .prepare('insert into proposals(id, conv_id, message_id, path, base_revision, edits, rationale, state, created, client) values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)')
      .run(id, p.convId ?? null, p.messageId ?? null, norm, p.baseRevision, JSON.stringify(p.edits), p.rationale ?? null, 'pending', created, p.client);
    // any older pending proposal for the same path from the same conversation is superseded
    this.db.prepare("update proposals set state = 'superseded', resolved = ? where path = ? and id != ? and state = 'pending' and conv_id is ?").run(created, norm, id, p.convId ?? null);
    return (await this.get(id))!;
  }

  async get(id: string): Promise<Proposal | null> {
    const row = this.db.prepare('select * from proposals where id = ?').get(id) as Record<string, unknown> | undefined;
    if (!row) return null;
    const p = rowToProposal(row);
    if (p.baseRevision === 'new') {
      p.baseText = '';
      p.proposedText = applyEdits('', p.edits);
      p.stale = await this.ctx.fs.exists(p.path);
      return p;
    }
    try {
      const cur = await this.ctx.fs.readText(p.path);
      p.currentRevision = cur.revision;
      p.stale = cur.revision !== p.baseRevision;
      let base = cur.text;
      if (p.stale) {
        // reconstruct base from history when possible
        const revs = await this.ctx.history.log(p.path, 50);
        for (const r of revs) {
          const t = await this.ctx.history.show(r.hash, r.path ?? p.path).catch(() => null);
          if (t !== null && (await import('../fs/atomic.js')).hashBytes(t) === p.baseRevision) {
            base = t;
            break;
          }
        }
      }
      p.baseText = base;
      p.proposedText = applyEdits(base, p.edits);
    } catch {
      /* file gone or anchors broken: leave derived fields undefined */
    }
    return p;
  }

  list(opts: { state?: ProposalState; convId?: string; path?: string } = {}): Proposal[] {
    const where: string[] = [];
    const params: unknown[] = [];
    if (opts.state) (where.push('state = ?'), params.push(opts.state));
    if (opts.convId) (where.push('conv_id = ?'), params.push(opts.convId));
    if (opts.path) (where.push('path = ?'), params.push(this.ctx.fs.normalize(opts.path)));
    const rows = this.db.prepare(`select * from proposals ${where.length ? 'where ' + where.join(' and ') : ''} order by created desc limit 200`).all(...params) as Record<string, unknown>[];
    return rows.map(rowToProposal);
  }

  /**
   * Accept: apply to the CURRENT content. If the file moved on since the base
   * revision, re-anchor (find/replace edits survive; range edits need the same
   * base) — a failure surfaces as conflict for the UI to handle.
   */
  async accept(id: string, opts: { finalText?: string } = {}): Promise<{ revision: string; path: string }> {
    const p = await this.get(id);
    if (!p) throw new Error('Proposal not found');
    if (p.state !== 'pending' && p.state !== 'conflict') throw new Error(`Proposal is ${p.state}`);
    if (p.baseRevision === 'new') {
      const r = await this.ctx.saveText(p.path, opts.finalText ?? p.proposedText ?? '', {
        baseRevision: null,
        actor: 'ai',
        immediate: true,
        meta: { op: 'create', summary: `ai create: ${p.path}`, ...(p.convId ? { conversation: p.convId } : {}), ...(p.messageId ? { message: p.messageId } : {}), proposal: id },
      });
      await this.ctx.rescan();
      this.db.prepare("update proposals set state = 'accepted', resolved = ?, result_revision = ? where id = ?").run(new Date().toISOString(), r.revision, id);
      return r;
    }
    const cur = await this.ctx.fs.readText(p.path);
    let next: string;
    if (opts.finalText !== undefined) next = opts.finalText;
    else if (cur.revision === p.baseRevision) next = applyEdits(cur.text, p.edits);
    else {
      const rangeEdits = p.edits.some((e) => 'range' in e || 'insertAt' in e || 'fullText' in e);
      if (rangeEdits) {
        this.db.prepare("update proposals set state = 'conflict' where id = ?").run(id);
        throw new RevisionConflictError(p.path, p.baseRevision, cur.revision);
      }
      try {
        next = applyEdits(cur.text, p.edits); // anchored edits re-applied to the newer text
      } catch (err) {
        this.db.prepare("update proposals set state = 'conflict' where id = ?").run(id);
        throw err;
      }
    }
    const r = await this.ctx.saveText(p.path, next, {
      baseRevision: cur.revision,
      actor: 'ai',
      immediate: true,
      meta: { op: 'save', summary: `ai edit: ${p.path}`, ...(p.convId ? { conversation: p.convId } : {}), ...(p.messageId ? { message: p.messageId } : {}), proposal: id },
    });
    this.db.prepare("update proposals set state = 'accepted', resolved = ?, result_revision = ? where id = ?").run(new Date().toISOString(), r.revision, id);
    return r;
  }

  reject(id: string): void {
    this.db.prepare("update proposals set state = 'rejected', resolved = ? where id = ? and state in ('pending','conflict')").run(new Date().toISOString(), id);
  }
}

function rowToProposal(r: Record<string, unknown>): Proposal {
  return {
    id: r['id'] as string,
    convId: (r['conv_id'] as string | null) ?? null,
    messageId: (r['message_id'] as string | null) ?? null,
    path: r['path'] as string,
    baseRevision: r['base_revision'] as string,
    edits: JSON.parse(r['edits'] as string) as Edit[],
    rationale: (r['rationale'] as string | null) ?? null,
    state: r['state'] as ProposalState,
    created: r['created'] as string,
    resolved: (r['resolved'] as string | null) ?? null,
    resultRevision: (r['result_revision'] as string | null) ?? null,
    client: (r['client'] as string) ?? 'inkwell',
  };
}
