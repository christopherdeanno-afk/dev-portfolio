import { useMutation, useQueryClient } from '@tanstack/react-query';
import { clsx } from 'clsx';
import { api } from '@/lib/api';
import { useUi } from '@/lib/store';

const OPTIONS: Record<string, { value: string; label: string; hint: string }[]> = {
  bible: [
    { value: 'canon', label: 'Canon', hint: 'Established fact. Outranks notes and conversations.' },
    { value: 'provisional', label: 'Provisional', hint: 'Working idea; treated like a note until confirmed.' },
    { value: 'rejected', label: 'Rejected', hint: 'Kept for history; never used as current fact.' },
    { value: 'superseded', label: 'Superseded', hint: 'Replaced by a newer entry.' },
  ],
  decision: [
    { value: 'accepted', label: 'Accepted', hint: 'A decision the author made.' },
    { value: 'open', label: 'Open', hint: 'Still undecided.' },
    { value: 'rejected', label: 'Rejected', hint: 'Considered and declined; searchable as history.' },
    { value: 'superseded', label: 'Superseded', hint: 'Replaced by a later decision.' },
  ],
  chapter: [
    { value: 'draft', label: 'Draft', hint: '' },
    { value: 'revised', label: 'Revised', hint: '' },
    { value: 'final', label: 'Final', hint: '' },
  ],
  inbox: [
    { value: 'untriaged', label: 'Untriaged', hint: '' },
    { value: 'proposed', label: 'Proposed', hint: 'AI suggested where it belongs.' },
    { value: 'filed', label: 'Filed', hint: 'Integrated into the project.' },
    { value: 'dismissed', label: 'Dismissed', hint: '' },
  ],
};

/** Inline status switcher writing to front matter (which drives the authority tier). */
export function StatusControl({ path, status, kind = 'bible', field = 'status' }: { path: string; status: string; kind?: keyof typeof OPTIONS; field?: string }) {
  const qc = useQueryClient();
  const notify = useUi((s) => s.notify);
  const m = useMutation({
    mutationFn: (v: string) => api.patchFrontMatter(path, { [field]: v }),
    onSuccess: () => void qc.invalidateQueries(),
    onError: (e: Error) => notify('error', e.message),
  });
  const opts = OPTIONS[kind] ?? OPTIONS['bible']!;
  return (
    <div className="inline-flex overflow-hidden rounded-md border border-border text-xs" role="radiogroup" aria-label="Status">
      {opts.map((o) => (
        <button
          key={o.value}
          title={o.hint}
          disabled={m.isPending}
          className={clsx('px-2.5 py-1 transition-colors', status === o.value ? 'bg-accent-soft text-accent-text' : 'text-text-muted hover:bg-surface-3 hover:text-text')}
          onClick={() => status !== o.value && m.mutate(o.value)}
        >
          {o.label}
        </button>
      ))}
    </div>
  );
}
