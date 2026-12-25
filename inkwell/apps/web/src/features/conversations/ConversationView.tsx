import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from '@tanstack/react-router';
import { clsx } from 'clsx';
import { Bot, Copy, FileText, GitFork, Info, Loader2, Pin, Send, Square, User, Wrench, Check, X as XIcon } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { api, type Message } from '@/lib/api';
import { sendMessage, stopRun, attachRun } from '@/lib/runManager';
import type { EditorStatePayload } from '@/lib/aiStream';
import { useEditorContext } from '@/lib/editorContext';
import { fmtDate, useConfig, useConversation, useConversations, findDoc, useProject } from '@/lib/queries';
import { useUi } from '@/lib/store';
import { Empty, Spinner, TierBadge } from '@/components/ui';
import { Markdown } from '@/components/Markdown';
import { ConversationsList } from './ConversationsView';
import { ProposalCard } from './ProposalCard';
import { ModelSelect } from '@/features/settings/ModelSelect';

export function ChatPage({ id, autoNew }: { id?: string; autoNew?: boolean }) {
  const { data } = useConversations();
  const nav = useNavigate();
  // Landing on chat with no conversation picked: continue where you left off.
  const latest = data?.conversations.filter((c) => !c.archived)[0];
  useEffect(() => {
    if (!id && !autoNew && latest) void nav({ to: '/chat/$id', params: { id: latest.id }, search: {}, replace: true });
  }, [id, autoNew, latest, nav]);
  return (
    <div className="flex h-full">
      <ConversationsList activeId={id} autoNew={autoNew} />
      <div className="min-w-0 flex-1">
        {id ? (
          <ConversationView id={id} />
        ) : (
          <Empty title="Chat" icon={<Bot size={36} />}>
            {latest ? 'Opening your last conversation…' : 'Start a conversation — just talk. Brainstorm, ask questions, paste notes, or say "write the next chapter".'}
          </Empty>
        )}
      </div>
    </div>
  );
}

type LiveTurn = import('@/lib/aiStream').LiveTurn;

export function ConversationView({ id, compact = false }: { id: string; compact?: boolean }) {
  const { data: t, isLoading } = useConversation(id);
  const { data: cfg } = useConfig();
  const { data: project } = useProject();
  const qc = useQueryClient();
  const nav = useNavigate();
  const notify = useUi((s) => s.notify);
  const editorCtx = useEditorContext((s) => s.current);
  const pending = useEditorContext((s) => s.pendingPrompt);
  const setPending = useEditorContext((s) => s.setPendingPrompt);
  const [draft, setDraft] = useState('');
  const live = useUi((s) => s.liveRuns[id] ?? null);
  const clearLiveRun = useUi((s) => s.clearLiveRun);
  const [attachments, setAttachments] = useState<{ path: string; title: string }[]>([]);
  const [dropActive, setDropActive] = useState(false);
  const [useEditor, setUseEditor] = useState(true);
  const [effort, setEffort] = useState<string>('');
  // choosing a model here changes the project-wide default (persisted in config), not just this message
  const setDefaultModel = useMutation({
    mutationFn: (primary: string) => api.saveConfig({ ai: { ...(cfg?.config.ai ?? {}), models: { ...(cfg?.config.ai.models ?? {}), primary } } }),
    onSuccess: (r) => {
      qc.setQueryData(['config'], (old: typeof cfg) => (old ? { ...old, config: r.config } : old));
      void qc.invalidateQueries({ queryKey: ['config'] });
    },
    onError: (e: Error) => notify('error', e.message),
  });
  const model = '';
  const bottom = useRef<HTMLDivElement>(null);
  const aiReady = cfg?.openai.configured ?? false;

  const send = async (text: string) => {
    if (!text.trim() && !attachments.length) return;
    setDraft('');
    const editor: EditorStatePayload | undefined = useEditor && editorCtx ? editorCtx : undefined;
    const message = text.trim() || `I've added ${attachments.length} file${attachments.length === 1 ? '' : 's'} — look at ${attachments.map((a) => a.title).join(', ')} and figure out where it belongs.`;
    // optimistic user bubble
    qc.setQueryData(['conversation', id], (old: typeof t) => (old ? { ...old, messages: [...old.messages, { role: 'user', meta: { id: 'pending', ts: new Date().toISOString() }, text: message }] } : old));
    const paths = attachments.map((a) => a.path);
    setAttachments([]);
    sendMessage(id, { text: message, ...(editor ? { editor } : {}), ...(effort ? { effort } : {}), ...(model ? { model } : {}), ...(paths.length ? { attachments: paths } : {}) });
  };

  /** Drop/paste files onto the composer: they are captured to the inbox and attached so the AI sees and files them. */
  const onFiles = async (files: FileList | File[]) => {
    for (const f of Array.from(files)) {
      const isText = /\.(md|txt|markdown)$/i.test(f.name) || f.type.startsWith('text/');
      if (!isText) {
        notify('warn', `${f.name}: only .md/.txt for now — drop other files on the Inbox page.`);
        continue;
      }
      const body = await f.text();
      try {
        const title = f.name.replace(/\.[^.]+$/, '');
        const r = await api.createFile({ dir: 'scratchpad/inbox', title: `${new Date().toISOString().slice(0, 16).replace(/[:T]/g, '-')} ${title}`, type: 'inbox', frontMatter: { title, captured: new Date().toISOString(), source: 'chat-drop', triage: 'untriaged', filedTo: [] }, body });
        setAttachments((a) => [...a, { path: r.path, title }]);
      } catch (e) {
        notify('error', (e as Error).message);
      }
    }
  };

  // when a run finishes (streamed or reattached), refresh the transcript and drop the live bubble
  const liveDone = live?.done ?? false;
  useEffect(() => {
    if (!liveDone) return;
    clearLiveRun(id);
    void qc.invalidateQueries({ queryKey: ['conversation', id] });
    void qc.invalidateQueries({ queryKey: ['conversations'] });
    void qc.invalidateQueries({ queryKey: ['project'] });
  }, [liveDone, id, clearLiveRun, qc]);

  // if the server is mid-run for this conversation (we navigated away or reloaded), reattach
  useEffect(() => {
    void attachRun(id);
  }, [id]);

  // prompts arriving from editor quick actions
  useEffect(() => {
    if (!pending) return;
    setPending(null);
    if (pending.send) void send(pending.text);
    else setDraft(pending.text);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pending]);

  const fork = useMutation({
    mutationFn: (messageId: string) => api.forkConversation(id, messageId),
    onSuccess: (c) => {
      void qc.invalidateQueries({ queryKey: ['conversations'] });
      void nav({ to: '/chat/$id', params: { id: c.id }, search: {} });
    },
  });

  useEffect(() => bottom.current?.scrollIntoView({ block: 'end' }), [t?.messages.length, live?.text.length, live?.steps.length]);

  if (isLoading || !t)
    return (
      <div className="flex h-full items-center justify-center">
        <Spinner />
      </div>
    );

  const editorDoc = editorCtx ? findDoc(project, editorCtx.path) : undefined;

  return (
    <div className="flex h-full flex-col">
      {!compact && (
        <header className="flex items-center gap-3 border-b border-border px-4 py-2">
          <h1 className="truncate text-sm font-semibold">{t.frontMatter.title}</h1>
          {t.frontMatter.forkedFrom && (
            <span className="badge bg-surface-3 text-text-muted">
              <GitFork size={10} className="mr-1" /> fork
            </span>
          )}
          {t.frontMatter.pinned.length > 0 && (
            <span className="badge bg-surface-3 text-text-muted" title={t.frontMatter.pinned.join('\n')}>
              <Pin size={10} className="mr-1" /> {t.frontMatter.pinned.length} pinned
            </span>
          )}
          <span className="ml-auto font-mono text-[11px] text-text-faint">{t.path}</span>
        </header>
      )}

      <div className="min-h-0 flex-1 overflow-auto">
        <div className={clsx('mx-auto space-y-6 px-4 py-5', compact ? 'max-w-none' : 'max-w-3xl px-6')}>
          {t.messages.length === 0 && !live && (
            <div className="rounded-md border border-dashed border-border p-6 text-center text-sm text-text-muted">
              Ask anything about the project — characters, continuity, what you decided last month — or ask the AI to write. It will search and read the project on its own.
            </div>
          )}
          {t.messages.map((m) => (
            <MessageBubble key={m.meta.id} m={m} compact={compact} onFork={() => fork.mutate(m.meta.id)} />
          ))}
          {live && <LiveBubble turn={live} />}
          <div ref={bottom} />
        </div>
      </div>

      <footer
        className={clsx('border-t bg-surface p-3 transition-colors', dropActive ? 'border-accent bg-accent-softer/40' : 'border-border')}
        onDragOver={(e) => (e.preventDefault(), setDropActive(true))}
        onDragLeave={() => setDropActive(false)}
        onDrop={(e) => (e.preventDefault(), setDropActive(false), void onFiles(e.dataTransfer.files))}
      >
        <div className={clsx('mx-auto', compact ? '' : 'max-w-3xl')}>
          {!aiReady && (
            <div className="mb-2 flex items-center gap-2 text-xs text-warning">
              <Info size={13} /> No OpenAI key configured — add it in Settings to enable the AI.
            </div>
          )}
          {editorCtx && (
            <button className={clsx('mb-2 flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs', useEditor ? 'border-accent/60 bg-accent-softer text-accent-text' : 'border-border text-text-faint')} onClick={() => setUseEditor((v) => !v)} title="Send the open document, cursor and selection as context">
              {useEditor ? <Check size={11} /> : <XIcon size={11} />}
              <FileText size={11} /> {editorDoc?.title ?? editorCtx.path.split('/').pop()}
              {editorCtx.selection?.text ? <span className="text-text-muted">· {editorCtx.selection.text.split(/\s+/).filter(Boolean).length} words selected</span> : <span className="text-text-muted">· line {editorCtx.cursorLine}</span>}
            </button>
          )}
          {attachments.length > 0 && (
            <div className="mb-2 flex flex-wrap gap-1.5">
              {attachments.map((a) => (
                <span key={a.path} className="flex items-center gap-1 rounded-full border border-border bg-surface-2 px-2 py-0.5 text-xs text-text-muted">
                  <FileText size={11} /> {a.title}
                  <button type="button" className="text-text-faint hover:text-danger" onClick={() => setAttachments((x) => x.filter((y) => y.path !== a.path))}>
                    <XIcon size={11} />
                  </button>
                </span>
              ))}
            </div>
          )}
          <form
            className="flex items-end gap-2"
            onSubmit={(e) => {
              e.preventDefault();
              void send(draft);
            }}
          >
            <textarea
              className="input min-h-[44px] max-h-60 flex-1 resize-y font-sans"
              rows={2}
              placeholder={live ? 'Still writing — send anyway and it queues up next…' : 'Talk. Paste. Drop files. Say “write the chapter.”'}
              value={draft}
              onChange={(e) => setDraft(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  void send(draft);
                }
              }}
            />
            <div className="flex flex-col gap-1">
              {live ? (
                <button type="button" className="btn-secondary h-[44px]" onClick={() => stopRun(id)} title="Stop">
                  <Square size={14} />
                </button>
              ) : (
                <button className="btn-primary h-[44px]" disabled={(!draft.trim() && !attachments.length) || !aiReady}>
                  <Send size={14} />
                </button>
              )}
            </div>
          </form>
          <div className="mt-1.5 flex items-center gap-2 text-[11px] text-text-faint">
            <ModelSelect compact className="max-w-[220px] bg-transparent text-text-faint hover:text-text" value={cfg?.config.ai.models.primary ?? ''} onChange={(v) => setDefaultModel.mutate(v)} />
            {setDefaultModel.isPending && <span>saving…</span>}
            <select className="bg-transparent text-text-faint hover:text-text" value={effort} onChange={(e) => setEffort(e.target.value)} title="Reasoning effort for this message">
              <option value="">effort: {cfg?.config.ai.reasoningEffort ?? 'default'}</option>
              {['low', 'medium', 'high', 'xhigh'].map((o) => (
                <option key={o} value={o}>
                  effort: {o}
                </option>
              ))}
            </select>
          </div>
        </div>
      </footer>
    </div>
  );
}

/** One-click copy for a message. Selection during streaming is unreliable — this always works. */
function CopyButton({ text }: { text: string }) {
  const [copied, setCopied] = useState(false);
  return (
    <button
      type="button"
      className="inline-flex items-center gap-1 rounded px-1.5 py-0.5 text-[11px] text-text-faint hover:bg-surface-3 hover:text-text"
      title="Copy message"
      onClick={() =>
        void (async () => {
          try {
            await navigator.clipboard.writeText(text);
          } catch {
            // clipboard API can be denied; execCommand still works inside a user gesture
            const ta = document.createElement('textarea');
            ta.value = text;
            ta.style.position = 'fixed';
            ta.style.opacity = '0';
            document.body.append(ta);
            ta.select();
            document.execCommand('copy');
            ta.remove();
          }
          setCopied(true);
          setTimeout(() => setCopied(false), 1500);
        })()
      }
    >
      {copied ? <Check size={11} className="text-success" /> : <Copy size={11} />} {copied ? 'copied' : 'copy'}
    </button>
  );
}

function LiveBubble({ turn }: { turn: LiveTurn }) {
  return (
    <div className="flex gap-3">
      <div className="mt-1 flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-accent-soft text-accent-text">
        <Bot size={14} />
      </div>
      <div className="min-w-0 max-w-[85%] space-y-2">
        {turn.steps.length > 0 && (
          <ul className="space-y-0.5 text-xs text-text-muted">
            {turn.steps.map((s) => (
              <li key={s.id} className="flex items-center gap-1.5">
                {s.done ? <Check size={11} className={s.ok === false ? 'text-warning' : 'text-success'} /> : <Loader2 size={11} className="animate-spin" />}
                <span>{s.done && s.summary ? `${s.label.replace(/…$/, '')} — ${s.summary}` : s.label}</span>
              </li>
            ))}
          </ul>
        )}
        {turn.status && !turn.text && (
          <div className="flex items-center gap-2 text-xs text-text-muted">
            <Loader2 size={12} className="animate-spin text-accent-text" /> {turn.status}
          </div>
        )}
        {turn.text && (
          <div className="inline-block rounded-lg border border-border bg-surface-2 px-4 py-2.5 text-[15px] leading-relaxed">
            <Markdown text={turn.text} />
            <div className="mt-1 border-t border-border/50 pt-1">
              <CopyButton text={turn.text} />
            </div>
          </div>
        )}
        {turn.proposals.map((pid) => <ProposalCard key={pid} id={pid} />)}
        {turn.error && <div className="text-sm text-danger">{turn.error}</div>}
      </div>
    </div>
  );
}

function MessageBubble({ m, onFork, compact }: { m: Message; onFork: () => void; compact: boolean }) {
  const [showSources, setShowSources] = useState(false);
  const isUser = m.role === 'user';
  if (m.role === 'system') {
    return (
      <div className="flex items-center gap-2 text-xs text-text-faint">
        <Wrench size={12} /> <span>{m.text}</span> <span>· {fmtDate(m.meta.ts)}</span>
      </div>
    );
  }
  return (
    <div className={clsx('group flex gap-3', isUser && 'flex-row-reverse')}>
      <div className={clsx('mt-1 flex h-7 w-7 shrink-0 items-center justify-center rounded-full', isUser ? 'bg-surface-3 text-text-muted' : 'bg-accent-soft text-accent-text')}>
        {isUser ? <User size={14} /> : <Bot size={14} />}
      </div>
      <div className={clsx('min-w-0', compact ? 'max-w-[95%]' : 'max-w-[85%]', isUser && 'text-right')}>
        <div className={clsx('inline-block rounded-lg px-4 py-2.5 text-left text-[15px] leading-relaxed', isUser ? 'bg-surface-3' : 'border border-border bg-surface-2')}>
          <Markdown text={m.text} />
        </div>
        {m.meta.proposal && (
          <div className="mt-2 text-left">
            <ProposalCard id={m.meta.proposal} />
          </div>
        )}
        <div className={clsx('mt-1 flex flex-wrap items-center gap-2 text-[11px] text-text-faint', isUser && 'justify-end')}>
          <CopyButton text={m.text} />
          <span>{fmtDate(m.meta.ts)}</span>
          {m.meta.model && <span>· {m.meta.model}</span>}
          {m.meta.usage && <span title="input / output tokens">· {(m.meta.usage.input / 1000).toFixed(0)}k in</span>}
          {m.sources?.length ? (
            <button className="hover:text-text" onClick={() => setShowSources((v) => !v)}>
              · {m.sources.length} sources
            </button>
          ) : null}
          {m.meta.id !== 'pending' && (
            <button className="opacity-0 hover:text-text group-hover:opacity-100" title="Fork conversation from here" onClick={onFork}>
              · fork
            </button>
          )}
        </div>
        {showSources && m.sources && (
          <ul className="mt-1 space-y-1 rounded-md border border-border bg-surface-2 p-2 text-left text-xs">
            {m.sources.map((s, i) => (
              <li key={i} className="flex items-center gap-2">
                <span className="w-20 shrink-0 text-text-muted">{s.kind}</span>
                <span className="truncate">{s.title ?? s.path}</span>
                {s.headingPath && <span className="truncate text-text-faint">› {s.headingPath}</span>}
                {s.tier && <TierBadge tier={s.tier} />}
                {s.revision && <span className="font-mono text-text-faint">{s.revision.slice(0, 7)}</span>}
              </li>
            ))}
          </ul>
        )}
        {m.investigation?.length ? (
          <details className="mt-1 text-left text-xs text-text-faint">
            <summary className="cursor-pointer">How the AI looked through the project ({m.investigation.length} steps)</summary>
            <ul className="mt-1 list-disc pl-4">
              {m.investigation.map((s, i) => (
                <li key={i}>
                  <span className="font-mono">{s.tool}</span> {s.summary}
                </li>
              ))}
            </ul>
          </details>
        ) : null}
      </div>
    </div>
  );
}
