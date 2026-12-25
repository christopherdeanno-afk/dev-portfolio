import { useEffect } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import { useUi } from './store';

export interface AppEvent {
  type: string;
  payload: unknown;
  project?: string;
}

type Listener = (ev: AppEvent) => void;
const listeners = new Set<Listener>();
let source: EventSource | null = null;

function ensureSource() {
  if (source) return;
  source = new EventSource('/api/events');
  source.onmessage = (e) => dispatch(e);
  for (const t of [
    'hello',
    'project.opened',
    'project.closed',
    'project.changed',
    'fs.changes',
    'document.saved',
    'history.error',
    'watcher.degraded',
    'conversation.created',
    'conversation.updated',
    'conversation.deleted',
    'conversation.message',
    'config.changed',
    'index.state',
    'proposal.resolved',
    'import.progress',
    'publishing.job',
    'ai.activity',
  ]) {
    source.addEventListener(t, (e) => dispatch(e as MessageEvent));
  }
  source.onerror = () => {
    /* EventSource reconnects automatically */
  };
}

function dispatch(e: MessageEvent) {
  let ev: AppEvent;
  try {
    ev = JSON.parse(e.data as string) as AppEvent;
  } catch {
    return;
  }
  if (!ev.type) ev.type = e.type;
  for (const l of listeners) l(ev);
}

export function onAppEvent(l: Listener): () => void {
  ensureSource();
  listeners.add(l);
  return () => listeners.delete(l);
}

/** Mount once: keeps react-query caches fresh from server events and surfaces warnings. */
export function useAppEvents() {
  const qc = useQueryClient();
  const notify = useUi((s) => s.notify);
  useEffect(
    () =>
      onAppEvent((ev) => {
        switch (ev.type) {
          case 'project.opened':
          case 'project.closed':
            void qc.invalidateQueries();
            break;
          case 'project.changed':
          case 'fs.changes':
            void qc.invalidateQueries({ queryKey: ['project'] });
            void qc.invalidateQueries({ queryKey: ['tree'] });
            void qc.invalidateQueries({ queryKey: ['conversations'] });
            break;
          case 'document.saved':
            void qc.invalidateQueries({ queryKey: ['project'] });
            void qc.invalidateQueries({ queryKey: ['history'] });
            break;
          case 'conversation.created':
          case 'conversation.updated':
          case 'conversation.deleted':
          case 'conversation.message':
            void qc.invalidateQueries({ queryKey: ['conversations'] });
            void qc.invalidateQueries({ queryKey: ['conversation'] });
            break;
          case 'history.error':
            notify('warn', `History commit failed: ${(ev.payload as { message: string }).message}`);
            break;
          case 'watcher.degraded':
            notify('warn', (ev.payload as { reason: string }).reason);
            break;
          case 'config.changed':
            void qc.invalidateQueries({ queryKey: ['config'] });
            break;
          case 'index.state':
            qc.setQueryData(['index-status'], { state: ev.payload });
            break;
          case 'proposal.resolved':
            void qc.invalidateQueries({ queryKey: ['proposal'] });
            void qc.invalidateQueries({ queryKey: ['proposals'] });
            void qc.invalidateQueries({ queryKey: ['conversation'] });
            break;
          case 'ai.activity': {
            const p = ev.payload as { conversationId: string; event: { type: string } };
            useUi.getState().setAiActive(p.conversationId, p.event.type !== 'done' && p.event.type !== 'error');
            if (p.event.type === 'done' || p.event.type === 'error') {
              void qc.invalidateQueries({ queryKey: ['conversation', p.conversationId] });
              void qc.invalidateQueries({ queryKey: ['conversations'] });
              void qc.invalidateQueries({ queryKey: ['project'] });
            }
            break;
          }
        }
      }),
    [qc, notify],
  );
}
