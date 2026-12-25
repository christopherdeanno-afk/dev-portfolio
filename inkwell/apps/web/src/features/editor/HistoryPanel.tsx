import { useMutation, useQuery } from '@tanstack/react-query';
import { clsx } from 'clsx';
import { Bot, ExternalLink, RotateCcw, Terminal, User, Wrench, X } from 'lucide-react';
import { useState } from 'react';
import { api } from '@/lib/api';
import { fmtDate, useHistory } from '@/lib/queries';
import { useUi } from '@/lib/store';
import { Spinner, useConfirm } from '@/components/ui';
import { UnifiedDiff } from './MergeView';

const ACTOR_ICON: Record<string, React.ReactNode> = {
  human: <User size={12} />,
  ai: <Bot size={12} />,
  external: <Terminal size={12} />,
  system: <Wrench size={12} />,
};

/** Slide-in revision history for the open document, with diff and restore. */
export function HistoryPanel({ path, currentText, onClose, onRestored }: { path: string; currentText: string; onClose: () => void; onRestored: () => void }) {
  const { data, isLoading } = useHistory(path);
  const [sel, setSel] = useState<string | null>(null);
  const notify = useUi((s) => s.notify);
  const { confirm, el } = useConfirm();
  const selRev = data?.revisions.find((r) => r.hash === sel);
  const old = useQuery({ queryKey: ['revision', sel, selRev?.path ?? path], queryFn: () => api.showRevision(sel!, selRev?.path ?? path), enabled: !!sel });
  const restore = useMutation({
    mutationFn: async () => {
      const cur = await api.document(path);
      return api.restoreRevision({ commit: sel!, path, pathAtCommit: selRev?.path ?? path, baseRevision: cur.revision });
    },
    onSuccess: () => {
      notify('info', 'Restored as a new revision (history is never rewritten).');
      onRestored();
    },
    onError: (e: Error) => notify('error', e.message),
  });

  return (
    <div className="absolute inset-y-0 right-0 z-20 flex w-[min(60vw,900px)] border-l border-border bg-surface shadow-[var(--shadow-popover)]">
      <div className="flex w-64 shrink-0 flex-col border-r border-border">
        <div className="flex items-center justify-between px-3 py-2 text-xs font-semibold text-text-muted">
          <span>Revisions</span>
          <button className="btn-ghost p-1" onClick={onClose}>
            <X size={14} />
          </button>
        </div>
        <div className="min-h-0 flex-1 overflow-auto">
          {isLoading && (
            <div className="p-3">
              <Spinner />
            </div>
          )}
          {data?.revisions.map((r, i) => (
            <button
              key={r.hash}
              className={clsx('flex w-full flex-col gap-0.5 border-b border-border px-3 py-2 text-left text-xs hover:bg-surface-3', sel === r.hash && 'bg-accent-softer')}
              onClick={() => setSel(r.hash)}
            >
              <div className="flex items-center gap-1.5 text-text">
                <span className="text-text-muted">{ACTOR_ICON[r.actor] ?? <ExternalLink size={12} />}</span>
                <span className="capitalize">{r.actor}</span>
                <span className="text-text-faint">·</span>
                <span>{r.op}</span>
                {i === 0 && <span className="badge ml-auto bg-surface-3 text-text-muted">latest</span>}
              </div>
              <div className="text-text-faint">{fmtDate(r.date)}</div>
              {r.conversation && <div className="truncate font-mono text-[10px] text-text-faint">{r.conversation}</div>}
            </button>
          ))}
          {data && data.revisions.length === 0 && <div className="p-3 text-xs text-text-faint">No history yet.</div>}
        </div>
      </div>
      <div className="flex min-w-0 flex-1 flex-col">
        {!sel ? (
          <div className="flex flex-1 items-center justify-center text-sm text-text-faint">Select a revision to compare with the current text.</div>
        ) : old.isLoading ? (
          <div className="flex flex-1 items-center justify-center">
            <Spinner />
          </div>
        ) : (
          <>
            <div className="flex items-center gap-2 border-b border-border px-3 py-1.5 text-xs text-text-muted">
              <span>
                Changes from <span className="font-mono">{sel.slice(0, 7)}</span> → current
              </span>
              <button
                className="btn-secondary ml-auto"
                disabled={restore.isPending}
                onClick={async () => {
                  if (await confirm('Restore this revision?', 'The current text is kept in history; the restored text becomes a new revision.')) restore.mutate();
                }}
              >
                <RotateCcw size={12} /> Restore this version
              </button>
            </div>
            <div className="min-h-0 flex-1">
              <UnifiedDiff original={old.data?.text ?? ''} current={currentText} />
            </div>
          </>
        )}
      </div>
      {el}
    </div>
  );
}
