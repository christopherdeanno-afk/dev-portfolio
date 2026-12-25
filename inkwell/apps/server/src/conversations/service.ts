import path from 'node:path';
import { newId, slugify, type ConversationFrontMatter, type Message } from '@inkwell/shared';
import type { ProjectContext } from '../project/context.js';
import { appendMessageText, parseTranscript, serializeTranscript, type Transcript } from './transcript.js';

export interface ConversationSummary {
  id: string;
  path: string;
  title: string;
  created?: string | undefined;
  updated?: string | undefined;
  archived: boolean;
  messageCount: number;
  lastMessagePreview?: string | undefined;
  forkedFrom?: ConversationFrontMatter['forkedFrom'];
}

const CONV_DIR = 'conversations';

/** Conversation persistence over transcript files. One writer per conversation at a time. */
export class ConversationService {
  private locks = new Map<string, Promise<unknown>>();

  constructor(readonly ctx: ProjectContext) {}

  private withLock<T>(id: string, fn: () => Promise<T>): Promise<T> {
    const prev = this.locks.get(id) ?? Promise.resolve();
    const run = prev.then(fn, fn);
    this.locks.set(id, run.catch(() => {}));
    return run;
  }

  async list(): Promise<ConversationSummary[]> {
    const out: ConversationSummary[] = [];
    for (const d of this.ctx.scan.documents) {
      if (d.type !== 'conversation') continue;
      try {
        const { text } = await this.ctx.fs.readText(d.path);
        const t = parseTranscript(text);
        const last = t.messages[t.messages.length - 1];
        out.push({
          id: d.id,
          path: d.path,
          title: d.title,
          created: t.frontMatter.created,
          updated: last?.meta.ts,
          archived: t.frontMatter.archived,
          messageCount: t.messages.length,
          lastMessagePreview: last ? last.text.slice(0, 160) : undefined,
          forkedFrom: t.frontMatter.forkedFrom,
        });
      } catch {
        /* skip unreadable */
      }
    }
    return out.sort((a, b) => (b.updated ?? b.created ?? '').localeCompare(a.updated ?? a.created ?? ''));
  }

  pathFor(id: string): string {
    const d = this.ctx.scan.documents.find((x) => x.id === id && x.type === 'conversation');
    if (!d) throw Object.assign(new Error(`Conversation ${id} not found`), { statusCode: 404, code: 'NOT_FOUND' });
    return d.path;
  }

  async read(id: string): Promise<Transcript & { path: string; revision: string }> {
    const p = this.pathFor(id);
    const { text, revision } = await this.ctx.fs.readText(p);
    return { ...parseTranscript(text), path: p, revision };
  }

  async create(opts: { title?: string; pinned?: string[] } = {}): Promise<ConversationSummary> {
    const id = newId('conversation');
    const now = new Date().toISOString();
    const title = opts.title?.trim() || 'New conversation';
    const base = `${now.slice(0, 10)}-${slugify(title)}`;
    let rel = `${CONV_DIR}/${base}.md`;
    let n = 2;
    while (await this.ctx.fs.exists(rel)) rel = `${CONV_DIR}/${base}-${n++}.md`;
    const t: Transcript = {
      frontMatter: { id, type: 'conversation', title, created: now, archived: false, pinned: opts.pinned ?? [], excluded: [] },
      messages: [],
      warnings: [],
    };
    await this.ctx.saveText(rel, serializeTranscript(t), { baseRevision: null, immediate: true, meta: { summary: `create conversation: ${title}` } });
    return { id, path: rel, title, created: now, archived: false, messageCount: 0 };
  }

  async appendMessage(id: string, msg: Omit<Message, 'meta'> & { meta?: Partial<Message['meta']> }): Promise<Message> {
    return this.withLock(id, async () => {
      const p = this.pathFor(id);
      const { text, revision } = await this.ctx.fs.readText(p);
      const full: Message = {
        ...msg,
        meta: { id: newId('message'), ts: new Date().toISOString(), ...msg.meta },
      };
      const next = appendMessageText(text, full);
      await this.ctx.saveText(p, next, {
        baseRevision: revision,
        immediate: true,
        actor: msg.role === 'assistant' ? 'ai' : 'human',
        meta: { summary: `${msg.role} message in ${path.posix.basename(p, '.md')}` },
      });
      return full;
    });
  }

  async updateFrontMatter(id: string, patch: Partial<ConversationFrontMatter>): Promise<void> {
    return this.withLock(id, async () => {
      const p = this.pathFor(id);
      const { text, revision } = await this.ctx.fs.readText(p);
      const t = parseTranscript(text);
      t.frontMatter = { ...t.frontMatter, ...patch } as Transcript['frontMatter'];
      await this.ctx.saveText(p, serializeTranscript(t), { baseRevision: revision, immediate: true, meta: { summary: `update conversation: ${p}` } });
    });
  }

  /** Fork: copy messages up to and including `messageId` into a new transcript. */
  async fork(id: string, messageId: string, title?: string): Promise<ConversationSummary> {
    const src = await this.read(id);
    const idx = src.messages.findIndex((m) => m.meta.id === messageId);
    if (idx < 0) throw Object.assign(new Error('Message not found'), { statusCode: 404 });
    const created = await this.create({ title: title ?? `${src.frontMatter.title} (fork)`, pinned: src.frontMatter.pinned });
    const p = created.path;
    const { revision } = await this.ctx.fs.readText(p);
    const t: Transcript = {
      frontMatter: {
        id: created.id,
        type: 'conversation',
        title: created.title,
        created: created.created!,
        archived: false,
        pinned: src.frontMatter.pinned,
        excluded: src.frontMatter.excluded,
        forkedFrom: { conversation: id, message: messageId },
      },
      // copied messages get fresh ids (ids are globally unique in the index); provenance is kept in meta.copiedFrom
      messages: src.messages.slice(0, idx + 1).map((m) => ({ ...m, meta: { ...m.meta, id: newId('message'), copiedFrom: m.meta.id } })),
      warnings: [],
    };
    await this.ctx.saveText(p, serializeTranscript(t), { baseRevision: revision, immediate: true, meta: { summary: `fork conversation: ${created.title}` } });
    return { ...created, messageCount: t.messages.length, forkedFrom: t.frontMatter.forkedFrom };
  }

  async remove(id: string): Promise<void> {
    await this.ctx.trash(this.pathFor(id));
  }
}
