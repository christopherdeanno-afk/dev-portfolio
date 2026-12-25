import { useMutation, useQueryClient } from '@tanstack/react-query';
import { Link, useNavigate } from '@tanstack/react-router';
import { Lightbulb, Plus } from 'lucide-react';
import { useState } from 'react';
import { api } from '@/lib/api';
import { fmtDate, useProject } from '@/lib/queries';
import { Dialog, Empty, Field } from '@/components/ui';
import { StatusControl } from './StatusControl';

const GROUPS: { status: string; label: string; blurb: string }[] = [
  { status: 'accepted', label: 'Accepted', blurb: 'These outrank notes and conversations when the AI answers.' },
  { status: 'open', label: 'Open questions', blurb: 'Unresolved. The AI treats these as possibilities, not facts.' },
  { status: 'rejected', label: 'Rejected', blurb: 'Kept for history and searchable, never used as canon.' },
  { status: 'superseded', label: 'Superseded', blurb: '' },
];

export function DecisionsView() {
  const { data: project } = useProject();
  const qc = useQueryClient();
  const nav = useNavigate();
  const [creating, setCreating] = useState(false);
  const create = useMutation({
    mutationFn: (b: { title: string; status: string }) => api.createFile({ dir: 'decisions', title: `${new Date().toISOString().slice(0, 10)} ${b.title}`, type: 'decision', frontMatter: { title: b.title, status: b.status, ...(b.status !== 'open' ? { decidedAt: new Date().toISOString() } : {}), sources: [] }, body: `# ${b.title}\n\n**Decision:** \n\n**Alternatives considered:** \n\n**Why:** \n` }),
    onSuccess: (r) => {
      void qc.invalidateQueries();
      setCreating(false);
      void nav({ to: '/edit', search: { path: r.path } });
    },
  });
  const decisions = (project?.documents ?? []).filter((d) => d.type === 'decision');
  return (
    <div className="mx-auto max-w-4xl p-6">
      <div className="mb-6 flex items-end justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight">Decisions</h1>
          <p className="mt-1 text-sm text-text-muted">The record of what you settled, what you are still weighing, and what you turned down. Files live in <code className="font-mono text-xs">decisions/</code>; the AI records them for you when you decide things in chat.</p>
        </div>
        <button className="btn-primary" onClick={() => setCreating(true)}>
          <Plus size={14} /> Record decision
        </button>
      </div>
      {decisions.length === 0 && <Empty title="No decisions yet" icon={<Lightbulb size={32} />}>Say “let's go with X” in a conversation and the AI will record it here — or add one by hand.</Empty>}
      {GROUPS.map((g) => {
        const rows = decisions.filter((d) => (d.status ?? 'open') === g.status);
        if (!rows.length) return null;
        return (
          <section key={g.status} className="mb-8">
            <h2 className="text-sm font-semibold text-text-muted">{g.label}</h2>
            {g.blurb && <p className="mb-2 text-xs text-text-faint">{g.blurb}</p>}
            <ul className="divide-y divide-border rounded-md border border-border bg-surface-2">
              {rows.map((d) => (
                <li key={d.id} className="flex items-center gap-3 px-3 py-2">
                  <Link to="/edit" search={{ path: d.path }} className="min-w-0 flex-1">
                    <div className="truncate text-sm">{d.title}</div>
                    <div className="text-[11px] text-text-faint">
                      {typeof d.frontMatter['decidedAt'] === 'string' ? fmtDate(d.frontMatter['decidedAt'] as string) : ''}
                      {Array.isArray(d.frontMatter['sources']) && (d.frontMatter['sources'] as unknown[]).length > 0 && <span> · from conversation</span>}
                    </div>
                  </Link>
                  <StatusControl path={d.path} status={d.status ?? 'open'} kind="decision" />
                </li>
              ))}
            </ul>
          </section>
        );
      })}
      <Dialog open={creating} onClose={() => setCreating(false)} title="Record a decision" width="max-w-md">
        <form
          className="space-y-3"
          onSubmit={(e) => {
            e.preventDefault();
            const fd = new FormData(e.currentTarget);
            const title = (fd.get('title') as string).trim();
            if (title) create.mutate({ title, status: fd.get('status') as string });
          }}
        >
          <Field label="Title">
            <input name="title" className="input" autoFocus placeholder="Carriers stay crewed" />
          </Field>
          <Field label="Status">
            <select name="status" className="input">
              <option value="accepted">Accepted</option>
              <option value="open">Open question</option>
              <option value="rejected">Rejected</option>
            </select>
          </Field>
          <div className="flex justify-end gap-2">
            <button type="button" className="btn-secondary" onClick={() => setCreating(false)}>
              Cancel
            </button>
            <button className="btn-primary">Create & open</button>
          </div>
        </form>
      </Dialog>
    </div>
  );
}
