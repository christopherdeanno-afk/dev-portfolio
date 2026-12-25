import type { FastifyPluginAsyncZod } from 'fastify-type-provider-zod';
import { z } from 'zod';
import { ConversationService } from '../../conversations/service.js';
import type { AppState } from '../state.js';

export const conversationRoutes: FastifyPluginAsyncZod = async (app) => {
  const state = (app as unknown as { state: AppState }).state;
  const svc = () => new ConversationService(state.requireProject());

  app.get('/conversations', async () => ({ conversations: await svc().list() }));

  app.post('/conversations', { schema: { body: z.object({ title: z.string().optional(), pinned: z.array(z.string()).optional() }) } }, async (req) => {
    const c = await svc().create({ ...(req.body.title !== undefined ? { title: req.body.title } : {}), ...(req.body.pinned ? { pinned: req.body.pinned } : {}) });
    await state.requireProject().rescan();
    state.emitEvent('conversation.created', c);
    return c;
  });

  app.get('/conversations/:id', { schema: { params: z.object({ id: z.string() }) } }, async (req) => svc().read(req.params.id));

  app.patch(
    '/conversations/:id',
    {
      schema: {
        params: z.object({ id: z.string() }),
        body: z.object({
          title: z.string().min(1).optional(),
          archived: z.boolean().optional(),
          pinned: z.array(z.string()).optional(),
          excluded: z.array(z.string()).optional(),
          model: z.string().optional(),
        }),
      },
    },
    async (req) => {
      await svc().updateFrontMatter(req.params.id, Object.fromEntries(Object.entries(req.body).filter(([, v]) => v !== undefined)));
      await state.requireProject().rescan();
      state.emitEvent('conversation.updated', { id: req.params.id });
      return { ok: true };
    },
  );

  app.post('/conversations/:id/fork', { schema: { params: z.object({ id: z.string() }), body: z.object({ messageId: z.string(), title: z.string().optional() }) } }, async (req) => {
    const c = await svc().fork(req.params.id, req.body.messageId, req.body.title);
    await state.requireProject().rescan();
    state.emitEvent('conversation.created', c);
    return c;
  });

  app.delete('/conversations/:id', { schema: { params: z.object({ id: z.string() }) } }, async (req) => {
    await svc().remove(req.params.id);
    state.emitEvent('conversation.deleted', { id: req.params.id });
    return { ok: true };
  });

  /** Append a message without invoking the AI (notes-to-self, imports, tests). AI turns live in /ai routes (Phase 4). */
  app.post(
    '/conversations/:id/messages',
    { schema: { params: z.object({ id: z.string() }), body: z.object({ role: z.enum(['user', 'system']).default('user'), text: z.string(), attachments: z.array(z.string()).optional() }) } },
    async (req) => {
      const m = await svc().appendMessage(req.params.id, {
        role: req.body.role,
        text: req.body.text,
        ...(req.body.attachments ? { meta: { attachments: req.body.attachments } } : {}),
      });
      state.emitEvent('conversation.message', { id: req.params.id, message: m });
      return m;
    },
  );
};
