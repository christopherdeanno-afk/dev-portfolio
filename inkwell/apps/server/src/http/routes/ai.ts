import type { FastifyPluginAsyncZod } from 'fastify-type-provider-zod';
import { z } from 'zod';
import { ChatService } from '../../ai/chat.js';
import { ProposalService } from '../../ai/proposals.js';
import type { AppState } from '../state.js';

const EditorStateSchema = z.object({
  path: z.string(),
  revision: z.string(),
  cursorLine: z.number().int(),
  cursorOffset: z.number().int(),
  selection: z.object({ from: z.number().int(), to: z.number().int(), text: z.string() }).optional(),
  around: z.string().optional(),
});

export const aiRoutes: FastifyPluginAsyncZod = async (app) => {
  const state = (app as unknown as { state: AppState }).state;
  let chat: { projectId: string; svc: ChatService } | null = null;
  const chatSvc = () => {
    const ctx = state.requireProject();
    const idx = state.requireIndex();
    if (!chat || chat.projectId !== ctx.id) chat = { projectId: ctx.id, svc: new ChatService(ctx, idx, state.openai, () => state.config, state.log.child({ component: 'ai' }), state.tools) };
    return chat.svc;
  };

  /** Streamed AI turn. Events: status, text.delta, reasoning.delta, tool.started, tool.finished, proposal, sources, done, error. */
  app.post(
    '/ai/chat/:id',
    {
      sse: 'manual',
      schema: {
        params: z.object({ id: z.string() }),
        body: z.object({
          text: z.string().min(1),
          editor: EditorStateSchema.optional(),
          model: z.string().optional(),
          effort: z.enum(['none', 'low', 'medium', 'high', 'xhigh', 'max']).optional(),
          attachments: z.array(z.string()).optional(),
        }),
      },
    },
    async (req, reply) => {
      const svc = chatSvc();
      const clean = Object.fromEntries(Object.entries(req.body).filter(([, v]) => v !== undefined)) as typeof req.body;
      reply.sse.sendHeaders();
      let seq = 0;
      for await (const ev of svc.turn({ conversationId: req.params.id, ...clean })) {
        // Client went away: keep draining so the turn finishes and the answer is saved to the
        // transcript — it will be waiting when they reopen the conversation.
        // Non-delta events also go to the app event feed so any view can see the run is alive.
        if (ev.type !== 'text.delta' && ev.type !== 'reasoning.delta') state.emitEvent('ai.activity', { conversationId: req.params.id, event: ev });
        if (!reply.sse.isConnected) continue;
        await reply.sse.send({ id: String(++seq), event: ev.type, data: ev });
        if (ev.type === 'done' || ev.type === 'error') {
          if (ev.type === 'done') state.emitEvent('conversation.message', { id: req.params.id, message: ev.message });
        }
      }
    },
  );

  app.post('/ai/chat/:id/cancel', { schema: { params: z.object({ id: z.string() }) } }, async (req) => ({ cancelled: chatSvc().cancel(req.params.id) }));

  /** Buffered events of an in-flight turn — lets the UI reattach after navigation. */
  app.get('/ai/chat/:id/active', { schema: { params: z.object({ id: z.string() }) } }, async (req) => {
    const run = chatSvc().runs.get(req.params.id);
    return { active: !!run && !run.done, events: run?.events.slice(-5000) ?? [] };
  });

  app.get('/ai/tools', async () => ({
    tools: chatSvc()
      .registry.list()
      .map((t) => ({ name: t.name, description: t.description, readOnly: t.annotations.readOnlyHint, mcp: t.mcp !== false })),
  }));

  // ---- proposals ----
  const proposals = () => new ProposalService(state.requireIndex().db, state.requireProject());

  app.get('/proposals', { schema: { querystring: z.object({ state: z.enum(['pending', 'accepted', 'rejected', 'superseded', 'conflict']).optional(), conversation: z.string().optional(), path: z.string().optional() }) } }, async (req) => {
    const svc = proposals();
    const list = svc.list({ ...(req.query.state ? { state: req.query.state } : {}), ...(req.query.conversation ? { convId: req.query.conversation } : {}), ...(req.query.path ? { path: req.query.path } : {}) });
    return { proposals: list };
  });

  app.get('/proposals/:id', { schema: { params: z.object({ id: z.string() }) } }, async (req, reply) => {
    const p = await proposals().get(req.params.id);
    if (!p) return reply.code(404).send({ error: 'NOT_FOUND', message: 'No such proposal' });
    return p;
  });

  app.post('/proposals/:id/accept', { schema: { params: z.object({ id: z.string() }), body: z.object({ finalText: z.string().optional() }).optional() } }, async (req) => {
    const svc = proposals();
    const r = await svc.accept(req.params.id, req.body?.finalText !== undefined ? { finalText: req.body.finalText } : {});
    const p = await svc.get(req.params.id);
    if (p?.convId) {
      const { ConversationService } = await import('../../conversations/service.js');
      await new ConversationService(state.requireProject()).appendMessage(p.convId, { role: 'system', text: `Accepted proposal for ${p.path} → revision ${r.revision.slice(0, 7)}.`, meta: { event: 'proposal.accepted', proposal: p.id } });
    }
    state.emitEvent('proposal.resolved', { id: req.params.id, state: 'accepted', path: r.path, revision: r.revision });
    return r;
  });

  app.post('/proposals/:id/reject', { schema: { params: z.object({ id: z.string() }), body: z.object({ reason: z.string().optional() }).optional() } }, async (req) => {
    const svc = proposals();
    const p = await svc.get(req.params.id);
    svc.reject(req.params.id);
    if (p?.convId) {
      const { ConversationService } = await import('../../conversations/service.js');
      await new ConversationService(state.requireProject()).appendMessage(p.convId, { role: 'system', text: `Rejected proposal for ${p.path}${req.body?.reason ? `: ${req.body.reason}` : '.'}`, meta: { event: 'proposal.rejected', proposal: p.id } });
    }
    state.emitEvent('proposal.resolved', { id: req.params.id, state: 'rejected' });
    return { ok: true };
  });
};
