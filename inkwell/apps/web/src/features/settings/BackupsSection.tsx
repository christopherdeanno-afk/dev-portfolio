import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Archive } from 'lucide-react';
import { api, type AppConfig } from '@/lib/api';
import { fmtDate } from '@/lib/queries';
import { useUi } from '@/lib/store';

/** Backups are git bundles: a complete copy of every revision. Restore with `git clone <bundle> <dir>`. */
export function BackupsSection({ form, set }: { form: AppConfig; set: (v: Partial<AppConfig['backups']>) => void }) {
  const q = useQuery({ queryKey: ['backups'], queryFn: api.backups });
  const qc = useQueryClient();
  const notify = useUi((s) => s.notify);
  const now = useMutation({ mutationFn: api.backupNow, onSuccess: () => (void qc.invalidateQueries({ queryKey: ['backups'] }), notify('info', 'Backup written.')), onError: (e: Error) => notify('error', e.message) });
  return (
    <div className="space-y-3 rounded-md border border-border bg-surface-2 p-3">
      <div className="flex flex-wrap items-center gap-4 text-sm">
        <label className="flex items-center gap-2">
          <input type="checkbox" checked={form.backups.enabled} onChange={(e) => set({ enabled: e.target.checked })} /> Automatic backups
        </label>
        <label className="flex items-center gap-2 text-xs text-text-muted">
          every <input type="number" step="0.5" className="input w-16 py-0.5" value={form.backups.everyHours} onChange={(e) => set({ everyHours: Number(e.target.value) })} /> h · keep
          <input type="number" className="input w-14 py-0.5" value={form.backups.keepDaily} onChange={(e) => set({ keepDaily: Number(e.target.value) })} /> daily,
          <input type="number" className="input w-14 py-0.5" value={form.backups.keepWeekly} onChange={(e) => set({ keepWeekly: Number(e.target.value) })} /> weekly
        </label>
        <button className="btn-secondary ml-auto" onClick={() => now.mutate()} disabled={now.isPending}>
          <Archive size={13} /> Back up now
        </button>
      </div>
      <p className="text-xs text-text-faint">
        Each backup is a git bundle of the whole project history in <code className="font-mono">{q.data?.dir ?? '~/.local/share/inkwell/backups/'}</code>. Restore anywhere with <code className="font-mono">git clone file.bundle "My Novel"</code>.
      </p>
      {q.data && q.data.backups.length > 0 && (
        <ul className="text-xs text-text-muted">
          {q.data.backups.slice(0, 5).map((b) => (
            <li key={b.file} className="flex gap-3">
              <span className="font-mono">{b.file.split('/').pop()}</span>
              <span>{(b.bytes / 1024 / 1024).toFixed(1)} MB</span>
              <span className="text-text-faint">{fmtDate(b.createdAt)}</span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
