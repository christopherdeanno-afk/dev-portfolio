import { z } from 'zod';
import type { Logger } from 'pino';
import { zodTextFormat } from 'openai/helpers/zod';
import type { Message } from '@inkwell/shared';
import type { Config } from '../config/config.js';
import { ConversationService } from '../conversations/service.js';
import type { IndexService } from '../index/service.js';
import type { ProjectContext } from '../project/context.js';
import { runAgentTurn, transcriptToInput, type AgentEvent } from './agent.js';
import type { OpenAIProvider } from './openai.js';
import { assembleInstructions } from './prompt.js';
import { ToolRegistry, type EditorState, type ToolContext } from './tools/registry.js';
import { registerReadTools } from './tools/read.js';
import { registerWriteTools } from './tools/write.js';

export interface ChatTurnRequest {
  conversationId: string;
  text: string;
  editor?: EditorState | undefined;
  model?: string | undefined;
  effort?: Config['ai']['reasoningEffort'] | 'none' | undefined;
  attachments?: string[] | undefined;
}

export function buildRegistry(): ToolRegistry {
  const reg = new ToolRegistry();
  registerReadTools(reg);
  registerWriteTools(reg);
  return reg;
}

/**
 * Runs AI turns for conversations of the open project. The transcript file is
 * the only conversation state (ADR-07).
 */
export class ChatService {
  readonly registry = buildRegistry();
  private active = new Map<string, AbortController>();

  constructor(
    private ctx: ProjectContext,
    private index: IndexService,
    private openai: OpenAIProvider,
    private config: () => Config,
    private log: Logger,
    private extTools?: import('../tools/adapters.js').ToolRegistry,
  ) {}

  isRunning(conversationId: string): boolean {
    return this.active.has(conversationId);
  }

  /** In-flight (or recently finished) turns: the UI reattaches to these after navigating away. */
  readonly runs = new Map<string, { events: AgentEvent[]; done: boolean; startedAt: number }>();

  cancel(conversationId: string): boolean {
    const c = this.active.get(conversationId);
    if (!c) return false;
    c.abort();
    return true;
  }

  async *turn(req: ChatTurnRequest): AsyncGenerator<AgentEvent> {
    const client = await this.openai.get();
    if (!client) {
      yield { type: 'error', message: 'No OpenAI API key configured. Add it in Settings.', retryable: false };
      return;
    }
    if (this.active.has(req.conversationId)) {
      yield { type: 'error', message: 'This conversation is already answering.', retryable: true };
      return;
    }
    const abort = new AbortController();
    this.active.set(req.conversationId, abort);
    const run = { events: [] as AgentEvent[], done: false, startedAt: Date.now() };
    this.runs.set(req.conversationId, run);
    const cfg = this.config().ai;
    const convs = new ConversationService(this.ctx);
    const queue: AgentEvent[] = [];
    let wake: (() => void) | null = null;
    const emit = (ev: AgentEvent) => {
      run.events.push(ev);
      if (ev.type === 'done' || ev.type === 'error') run.done = true;
      queue.push(ev);
      wake?.();
    };

    const work = (async () => {
      const transcript = await convs.read(req.conversationId);
      const userMsg = await convs.appendMessage(req.conversationId, { role: 'user', text: req.text, ...(req.attachments?.length ? { meta: { attachments: req.attachments } } : {}) });
      emit({ type: 'status', text: 'Looking through the project…' });

      const pinned = [...transcript.frontMatter.pinned, ...(req.attachments ?? [])];
      const assembled = await assembleInstructions({ ctx: this.ctx, index: this.index, userMessage: req.text, editor: req.editor, pinned, excluded: transcript.frontMatter.excluded, seedHits: cfg.context.seedHits });

      // window the history by a rough token budget (chars/4)
      const budget = cfg.context.verbatimTokens * 4;
      const history: Message[] = [];
      let used = 0;
      for (let i = transcript.messages.length - 1; i >= 0; i--) {
        const m = transcript.messages[i]!;
        used += m.text.length;
        if (used > budget) break;
        history.unshift(m);
      }
      const dropped = transcript.messages.length - history.length;
      const input = transcriptToInput(history);
      if (dropped > 0) input.unshift({ role: 'developer', content: `${dropped} earlier messages of this conversation are not shown verbatim. Search them with the search tool (scope.conversations = ["${req.conversationId}"]) if needed.` });

      const toolContext: ToolContext = {
        ctx: this.ctx,
        index: this.index,
        client: 'inkwell',
        conversationId: req.conversationId,
        messageId: userMsg.meta.id,
        editor: req.editor,
        writeMode: transcript.frontMatter.writeMode ?? cfg.writeMode,
        ...(this.extTools ? { extTools: this.extTools } : {}),
      };

      const message = await runAgentTurn({
        client,
        config: cfg,
        registry: this.registry,
        toolContext,
        instructions: assembled.instructions,
        history: input,
        userMessage: req.text,
        seedSources: assembled.seedSources,
        model: req.model,
        effort: req.effort,
        signal: abort.signal,
        log: this.log,
        emit,
      });
      message.meta.parent = userMsg.meta.id;
      const saved = await convs.appendMessage(req.conversationId, message);
      emit({ type: 'done', message: saved });

      // auto-title after the first exchange
      if (transcript.messages.length === 0 && /^new conversation$/i.test(transcript.frontMatter.title)) {
        void this.autoTitle(req.conversationId, req.text, saved.text).catch((err) => this.log.debug({ err }, 'auto-title failed'));
      }
    })();

    work.catch((err: Error) => {
      const cancelled = abort.signal.aborted || /cancel|abort/i.test(err.message);
      emit({ type: 'error', message: cancelled ? 'Cancelled.' : friendlyError(err), retryable: !cancelled });
    });

    let finished = false;
    void work.finally(() => {
      finished = true;
      wake?.();
    });
    try {
      while (!finished || queue.length) {
        if (!queue.length) await new Promise<void>((r) => (wake = r));
        wake = null;
        while (queue.length) yield queue.shift()!;
      }
    } finally {
      this.active.delete(req.conversationId);
    }
  }

  private async autoTitle(conversationId: string, user: string, assistant: string): Promise<void> {
    const client = await this.openai.get();
    if (!client) return;
    const schema = z.object({ title: z.string().min(1).max(60) });
    const res = await client.responses.parse({
      model: this.config().ai.models.fast,
      instructions: 'Write a specific 2–6 word title for this writing-project conversation. No quotes, no trailing period.',
      input: `User: ${user.slice(0, 1500)}\n\nAssistant: ${assistant.slice(0, 1500)}`,
      text: { format: zodTextFormat(schema, 'title') },
      store: false,
    });
    const title = res.output_parsed?.title?.trim();
    if (title) {
      await new ConversationService(this.ctx).updateFrontMatter(conversationId, { title });
      await this.ctx.rescan();
    }
  }
}

function friendlyError(err: Error): string {
  const m = err.message || String(err);
  if (/401|invalid_api_key|incorrect api key/i.test(m)) return 'OpenAI rejected the API key. Check secrets.env.';
  if (/429|rate limit/i.test(m)) return 'OpenAI rate limit reached. Try again in a moment.';
  if (/model_not_found|does not exist/i.test(m)) return `Model not available on this account: ${m}`;
  if (/ECONN|ENOTFOUND|fetch failed|network/i.test(m)) return 'Could not reach OpenAI (network). Your files are safe; try again.';
  return m.replace(/\/home\/[^\s"']+/g, '<project>');
}
