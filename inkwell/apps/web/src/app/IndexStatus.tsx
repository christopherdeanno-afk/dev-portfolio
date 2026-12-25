import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Database, Loader2, RefreshCw } from 'lucide-react';
import { api } from '@/lib/api';
import { Menu, MenuItem } from '@/components/ui';

/** Compact "the AI is caught up with your project" indicator; details on click. */
export function IndexStatus() {
  const { data } = useQuery({ queryKey: ['index-status'], queryFn: api.indexStatus, refetchInterval: 15_000 });
  const qc = useQueryClient();
  const rebuild = useMutation({ mutationFn: api.rebuildIndex, onSuccess: () => void qc.invalidateQueries({ queryKey: ['index-status'] }) });
  const st = data?.state;
  if (!st) return null;
  const busy = st.embeddings === 'indexing' || st.jobs.running > 0 || st.jobs.pending > 0;
  const total = st.stats.chunks;
  const done = total - st.stats.pendingEmbeddings;
  return (
    <Menu
      align="left"
      trigger={() => (
        <button className="flex w-full items-center gap-2 border-t border-border px-3 py-2 text-left text-[11px] text-text-faint hover:text-text" title="Project index">
          {busy ? <Loader2 size={12} className="animate-spin text-accent-text" /> : <Database size={12} className={st.embeddings === 'unavailable' ? 'text-warning' : 'text-success'} />}
          <span className="truncate">
            {busy ? `Indexing ${done.toLocaleString()} / ${total.toLocaleString()}` : st.embeddings === 'unavailable' ? 'Index ready (text only)' : 'Index up to date'}
          </span>
          {st.jobs.failed > 0 && <span className="ml-auto text-warning">{st.jobs.failed} failed</span>}
        </button>
      )}
    >
      {(close) => (
        <div className="p-1 text-xs">
          <div className="px-2 py-1 text-text-muted">
            {st.stats.documents} documents · {st.stats.chunks} passages · {st.stats.messages} messages · {st.stats.entities} entities
          </div>
          <div className="px-2 py-1 text-text-muted">
            Semantic search: {st.embeddings === 'unavailable' ? 'off (no OpenAI key)' : st.embeddings === 'indexing' ? `${st.stats.pendingEmbeddings} passages pending` : 'ready'}
          </div>
          <div className="menu-sep" />
          <MenuItem icon={<RefreshCw size={13} />} onClick={() => (close(), rebuild.mutate())} disabled={rebuild.isPending}>
            Rebuild index from files
          </MenuItem>
          <div className="px-2 pb-1 pt-0.5 text-[10px] text-text-faint">Safe: the index is derived from your files and can always be rebuilt.</div>
        </div>
      )}
    </Menu>
  );
}
