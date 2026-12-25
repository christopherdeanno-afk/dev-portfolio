import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Link } from '@tanstack/react-router';
import { clsx } from 'clsx';
import { AlertTriangle, Check, FileDiff, X } from 'lucide-react';
import { useState } from 'react';
import { api } from '@/lib/api';
import { useUi } from '@/lib/store';
import { Spinner } from '@/components/ui';
import { SideBySide, UnifiedDiff } from '@/features/editor/MergeView';

/** An AI edit proposal inline in the chat: diff, accept / edit-and-accept / reject. */
export function ProposalCard({ id }: { id: string }) {
  const { data: p, isLoading } = useQuery({ queryKey: ['proposal', id], queryFn: () => api.proposal(id), refetchInterval: (q) => (q.state.data?.state === 'pending' ? 10_000 : false) });
  const qc = useQueryClient();
  const notify = useUi((s) => s.notify);
  const [mode, setMode] = useState<'unified' | 'edit'>('unified');
  const [edited, setEdited] = useState<string | null>(null);
  const done = () => {
    void qc.invalidateQueries({ queryKey: ['proposal', id] });
    void qc.invalidateQueries({ queryKey: ['conversation'] });
    void qc.invalidateQueries({ queryKey: ['project'] });
  };
  const accept = useMutation({
    mutationFn: () => api.acceptProposal(id, edited ?? undefined),
    onSuccess: (r) => {
      notify('info', `Applied to ${r.path.split('/').pop()} — undo any time from History.`);
      done();
    },
    onError: (e: Error) => notify('error', e.message),
  });
  const reject = useMutation({ mutationFn: () => api.rejectProposal(id), onSuccess: done });

  if (isLoading || !p)
    return (
      <div className="rounded-md border border-border bg-surface-2 p-3">
        <Spinner />
      </div>
    );
  const open = p.state === 'pending' || p.state === 'conflict';
  return (
    <div className={clsx('overflow-hidden rounded-md border bg-surface-2', open ? 'border-accent/50' : 'border-border')}>
      <div className="flex items-center gap-2 border-b border-border px-3 py-2 text-xs">
        <FileDiff size={14} className="text-accent-text" />
        <span className="font-medium">{p.baseRevision === 'new' ? 'New file' : 'Proposed edit'}</span>
        <Link to="/edit" search={{ path: p.path }} className="truncate font-mono text-text-muted hover:text-text">
          {p.path}
        </Link>
        <span className={clsx('badge ml-auto', p.state === 'accepted' ? 'bg-success/15 text-success' : p.state === 'rejected' ? 'bg-surface-3 text-text-muted' : p.state === 'conflict' ? 'bg-warning/15 text-warning' : 'bg-accent-soft text-accent-text')}>{p.state}</span>
      </div>
      {p.rationale && <p className="px-3 pt-2 text-sm text-text-muted">{p.rationale}</p>}
      {p.stale && open && (
        <div className="mx-3 mt-2 flex items-center gap-2 rounded bg-warning/10 px-2 py-1 text-xs text-warning">
          <AlertTriangle size={12} /> The file changed since this was proposed. Accepting re-applies the change to the current text; check the diff.
        </div>
      )}
      {p.proposedText !== undefined && p.baseText !== undefined && (
        <div className="mt-2 h-72 border-t border-border bg-bg">
          {mode === 'unified' ? <UnifiedDiff original={p.baseText} current={p.proposedText} /> : <SideBySide a={p.baseText} b={edited ?? p.proposedText} onChangeB={setEdited} labelA="Current" labelB="Edit before accepting" />}
        </div>
      )}
      {open && (
        <div className="flex items-center gap-2 border-t border-border px-3 py-2">
          <button className="btn-ghost text-xs" onClick={() => setMode(mode === 'unified' ? 'edit' : 'unified')}>
            {mode === 'unified' ? 'Edit before accepting' : 'Show diff'}
          </button>
          <span className="ml-auto" />
          <button className="btn-secondary" onClick={() => reject.mutate()} disabled={reject.isPending}>
            <X size={13} /> Reject
          </button>
          <button className="btn-primary" onClick={() => accept.mutate()} disabled={accept.isPending}>
            {accept.isPending ? <Spinner /> : <Check size={13} />} Accept{edited ? ' (edited)' : ''}
          </button>
        </div>
      )}
    </div>
  );
}
