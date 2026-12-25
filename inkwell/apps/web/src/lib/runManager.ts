import { api } from './api';
import { streamChat, cancelChat, newLiveTurn, type AgentEvent, type EditorStatePayload } from './aiStream';
import { useUi } from './store';

// AbortControllers live at module scope: navigating away must never cancel a run.
const controllers = new Map<string, AbortController>();
const queues = new Map<string, ChatBody[]>();
const attaching = new Set<string>();

type ChatBody = { text: string; editor?: EditorStatePayload; model?: string; effort?: string; attachments?: string[] };

export function isRunning(conversationId: string): boolean {
  return controllers.has(conversationId);
}

/** Send a message. If a turn is already running, it queues and goes next — the user can keep talking. */
export function sendMessage(conversationId: string, body: ChatBody): 'started' | 'queued' {
  if (controllers.has(conversationId)) {
    const q = queues.get(conversationId) ?? [];
    q.push(body);
    queues.set(conversationId, q);
    return 'queued';
  }
  void startRun(conversationId, body);
  return 'started';
}

async function startRun(conversationId: string, body: ChatBody): Promise<void> {
  const ctrl = new AbortController();
  controllers.set(conversationId, ctrl);
  useUi.getState().setLiveRun(conversationId, newLiveTurn());
  try {
    await streamChat(
      conversationId,
      body,
      (ev) => useUi.getState().pushRunEvent(conversationId, ev),
      ctrl.signal,
    );
    useUi.getState().markRunDone(conversationId);
  } catch (e) {
    if ((e as Error).name !== 'AbortError') useUi.getState().pushRunEvent(conversationId, { type: 'error', message: (e as Error).message, retryable: true });
    useUi.getState().markRunDone(conversationId);
  } finally {
    controllers.delete(conversationId);
    const q = queues.get(conversationId);
    const next = q?.shift();
    if (next) void startRun(conversationId, next);
    else queues.delete(conversationId);
  }
}

export function stopRun(conversationId: string): void {
  controllers.get(conversationId)?.abort();
  void cancelChat(conversationId);
}

/** If a run is in progress on the server but not tracked locally (navigation, reload), replay its buffered events then poll until it finishes. */
export async function attachRun(conversationId: string): Promise<void> {
  if (attaching.has(conversationId) || controllers.has(conversationId)) return;
  attaching.add(conversationId);
  try {
    const first = await api.chatActive(conversationId);
    if (!first.active) return;
    useUi.getState().setLiveRun(conversationId, newLiveTurn());
    for (const ev of first.events) useUi.getState().pushRunEvent(conversationId, ev);
    for (;;) {
      await new Promise((r) => setTimeout(r, 1500));
      if (controllers.has(conversationId)) return; // local stream took over
      const s = await api.chatActive(conversationId).catch(() => null);
      if (!s) return;
      const have = useUi.getState().liveRuns[conversationId]?.eventCount ?? 0;
      for (const ev of s.events.slice(have)) useUi.getState().pushRunEvent(conversationId, ev);
      if (!s.active) {
        useUi.getState().markRunDone(conversationId);
        return;
      }
    }
  } finally {
    attaching.delete(conversationId);
  }
}
