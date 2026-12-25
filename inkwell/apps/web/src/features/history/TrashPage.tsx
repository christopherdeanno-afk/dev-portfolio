import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { RotateCcw, Trash2 } from 'lucide-react';
import { api } from '@/lib/api';
import { fmtDate } from '@/lib/queries';
import { useUi } from '@/lib/store';
import { Empty, Spinner } from '@/components/ui';

export function TrashPage() {
  const q = useQuery({ queryKey: ['trash'], queryFn: api.trash });
  const qc = useQueryClient();
  const notify = useUi((s) => s.notify);
  const restore = useMutation({
    mutationFn: (p: string) => api.restoreTrash(p),
    onSuccess: (r) => {
      void qc.invalidateQueries();
      notify('info', `Restored to ${r.path}`);
    },
    onError: (e: Error) => notify('error', e.message),
  });
  return (
    <div className="mx-auto max-w-4xl p-6">
      <h1 className="text-2xl font-semibold tracking-tight">Trash</h1>
      <p className="mt-1 text-sm text-text-muted">
        Deleted files are kept in <code className="font-mono text-xs">.inkwell/trash/</code> inside the project and can be restored. Their full history remains in git regardless.
      </p>
      {q.isLoading ? (
        <Spinner className="mt-6" />
      ) : !q.data?.entries.length ? (
        <Empty title="Trash is empty" icon={<Trash2 size={32} />} />
      ) : (
        <ul className="mt-4 divide-y divide-border rounded-md border border-border bg-surface-2">
          {q.data.entries.map((e) => (
            <li key={e.trashPath} className="flex items-center gap-3 px-3 py-2 text-sm">
              <span className="flex-1 truncate font-mono text-xs">{e.originalPath}</span>
              <span className="text-xs text-text-faint">
                by {e.actor} · {fmtDate(e.deletedAt)}
              </span>
              <button className="btn-secondary" onClick={() => restore.mutate(e.trashPath)}>
                <RotateCcw size={13} /> Restore
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
