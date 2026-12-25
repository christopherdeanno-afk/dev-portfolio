import type { Message } from './api';

export type AgentEvent =
  | { type: 'text.delta'; delta: string }
  | { type: 'reasoning.delta'; delta: string }
  | { type: 'tool.started'; callId: string; name: string; label: string }
  | { type: 'tool.finished'; callId: string; name: string; ok: boolean; summary: string; durationMs: number }
  | { type: 'proposal'; proposalId: string; path: string; applied: boolean }
  | { type: 'sources'; sources: NonNullable<Message['sources']> }
  | { type: 'status'; text: string }
  | { type: 'done'; message: Message }
  | { type: 'error'; message: string; retryable: boolean };

export interface EditorStatePayload {
  path: string;
  revision: string;
  cursorLine: number;
  cursorOffset: number;
  selection?: { from: number; to: number; text: string };
  around?: string;
}

/** POST a chat turn and consume the SSE stream with fetch (EventSource cannot POST). */
export async function streamChat(
  conversationId: string,
  body: { text: string; editor?: EditorStatePayload; model?: string; effort?: string; attachments?: string[] },
  onEvent: (ev: AgentEvent) => void,
  signal?: AbortSignal,
): Promise<void> {
  const res = await fetch(`/api/ai/chat/${conversationId}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Accept: 'text/event-stream', 'X-Inkwell-Client': '1' },
    body: JSON.stringify(body),
    signal,
  });
  if (!res.ok || !res.body) {
    let msg = res.statusText;
    try {
      msg = ((await res.json()) as { message?: string }).message ?? msg;
    } catch {
      /* ignore */
    }
    onEvent({ type: 'error', message: msg, retryable: res.status >= 500 });
    return;
  }
  const reader = res.body.getReader();
  const dec = new TextDecoder();
  let buf = '';
  for (;;) {
    const { value, done } = await reader.read();
    if (done) break;
    buf += dec.decode(value, { stream: true });
    let idx: number;
    while ((idx = buf.indexOf('\n\n')) >= 0) {
      const frame = buf.slice(0, idx);
      buf = buf.slice(idx + 2);
      const dataLines = frame
        .split('\n')
        .filter((l) => l.startsWith('data:'))
        .map((l) => l.slice(5).trimStart());
      if (!dataLines.length) continue;
      try {
        onEvent(JSON.parse(dataLines.join('\n')) as AgentEvent);
      } catch {
        /* heartbeat or malformed */
      }
    }
  }
}

export const cancelChat = (conversationId: string) => fetch(`/api/ai/chat/${conversationId}/cancel`, { method: 'POST', headers: { 'X-Inkwell-Client': '1' } });

export interface LiveTurn {
  text: string;
  steps: { id: string; label: string; done: boolean; ok?: boolean; summary?: string }[];
  status: string;
  proposals: string[];
  error?: string;
  done?: boolean;
  /** server events consumed — replay offset for reattaching */
  eventCount: number;
}

export const newLiveTurn = (): LiveTurn => ({ text: '', steps: [], status: 'Looking through the project…', proposals: [], eventCount: 0 });

/** Fold one agent event into the live-turn snapshot (mutates `turn`). */
export function applyAgentEvent(turn: LiveTurn, ev: AgentEvent): void {
  turn.eventCount++;
  switch (ev.type) {
    case 'status':
      turn.status = ev.text;
      break;
    case 'text.delta':
      turn.text += ev.delta;
      turn.status = '';
      break;
    case 'tool.started':
      turn.steps.push({ id: ev.callId, label: ev.label, done: false });
      turn.status = ev.label;
      break;
    case 'tool.finished': {
      const s = turn.steps.find((x) => x.id === ev.callId);
      if (s) Object.assign(s, { done: true, ok: ev.ok, summary: ev.summary });
      break;
    }
    case 'proposal':
      turn.proposals.push(ev.proposalId);
      break;
    case 'error':
      turn.error = ev.message;
      turn.done = true;
      break;
    case 'done':
      turn.done = true;
      break;
    default:
      break;
  }
}
