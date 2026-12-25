import type { FastifyPluginAsyncZod } from 'fastify-type-provider-zod';
import type { AppEvent, AppState } from '../state.js';

/** Server-sent events: project/file/conversation changes for live UI updates. */
export const eventRoutes: FastifyPluginAsyncZod = async (app) => {
  const state = (app as unknown as { state: AppState }).state;

  app.get('/events', { sse: 'only' }, async (req, reply) => {
    let seq = 0;
    const send = (ev: AppEvent) => {
      if (reply.sse.isConnected) void reply.sse.send({ id: String(++seq), event: ev.type, data: ev }).catch(() => {});
    };
    state.on('event', send);
    req.raw.on('close', () => state.off('event', send));
    await reply.sse.send({ id: '0', event: 'hello', data: { project: state.project?.id ?? null } });
    // keep the handler open until the client disconnects
    await new Promise<void>((resolve) => req.raw.on('close', () => resolve()));
  });
};
