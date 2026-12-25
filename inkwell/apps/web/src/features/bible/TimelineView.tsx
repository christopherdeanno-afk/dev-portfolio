import { useMutation, useQueryClient } from '@tanstack/react-query';
import { Link, useNavigate } from '@tanstack/react-router';
import { clsx } from 'clsx';
import { Clock3, Plus } from 'lucide-react';
import { useState } from 'react';
import { api } from '@/lib/api';
import { useProject } from '@/lib/queries';
import { Dialog, Empty, Field, TierBadge } from '@/components/ui';

/** Chronological view over timeline/events/*.md (sorted by the numeric `sort` key). */
export function TimelineView() {
  const { data: project } = useProject();
  const qc = useQueryClient();
  const nav = useNavigate();
  const [creating, setCreating] = useState(false);
  const create = useMutation({
    mutationFn: (b: { title: string; when: string; sort: number }) =>
      api.createFile({ dir: 'timeline/events', title: `${b.sort} ${b.title}`, type: 'event', frontMatter: { title: b.title, when: b.when, sort: b.sort, participants: [], locations: [], sources: [], status: 'canon' }, body: `# ${b.title}\n\n` }),
    onSuccess: (r) => {
      void qc.invalidateQueries();
      setCreating(false);
      void nav({ to: '/edit', search: { path: r.path } });
    },
  });
  const events = (project?.documents ?? [])
    .filter((d) => d.type === 'event')
    .map((d) => ({ ...d, sort: Number(d.frontMatter['sort'] ?? 0), when: String(d.frontMatter['when'] ?? ''), participants: (d.frontMatter['participants'] as string[] | undefined) ?? [] }))
    .sort((a, b) => a.sort - b.sort);
  const entityName = (id: string) => project?.documents.find((d) => d.id === id)?.title ?? id;

  return (
    <div className="mx-auto max-w-4xl p-6">
      <div className="mb-6 flex items-end justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight">Timeline</h1>
          <p className="mt-1 text-sm text-text-muted">Story chronology. Each event is a file in <code className="font-mono text-xs">timeline/events/</code> with a numeric sort key (e.g. 127.1) and a human label.</p>
        </div>
        <button className="btn-primary" onClick={() => setCreating(true)}>
          <Plus size={14} /> Add event
        </button>
      </div>
      {events.length === 0 ? (
        <Empty title="No events yet" icon={<Clock3 size={32} />}>Add events by hand, or ask the AI: “Add the blowout at Titan's Anchor to the timeline at year 127.1.”</Empty>
      ) : (
        <ol className="relative ml-3 border-l border-border">
          {events.map((e) => (
            <li key={e.id} className="relative pb-6 pl-6">
              <span className={clsx('absolute -left-[5px] top-1.5 h-2.5 w-2.5 rounded-full', e.status === 'canon' ? 'bg-accent' : e.status === 'rejected' ? 'bg-tier-rejected' : 'bg-text-faint')} />
              <div className="flex items-baseline gap-3">
                <span className="w-16 shrink-0 font-mono text-xs text-text-muted">{e.when || e.sort}</span>
                <Link to="/edit" search={{ path: e.path }} className="text-sm font-medium hover:text-accent-text">
                  {e.title}
                </Link>
                <TierBadge tier={e.tier} />
              </div>
              {e.participants.length > 0 && <div className="mt-0.5 pl-[76px] text-xs text-text-faint">{e.participants.map(entityName).join(', ')}</div>}
            </li>
          ))}
        </ol>
      )}
      <Dialog open={creating} onClose={() => setCreating(false)} title="Add event" width="max-w-md">
        <form
          className="space-y-3"
          onSubmit={(e) => {
            e.preventDefault();
            const fd = new FormData(e.currentTarget);
            const title = (fd.get('title') as string).trim();
            const sort = Number(fd.get('sort'));
            if (title && Number.isFinite(sort)) create.mutate({ title, sort, when: (fd.get('when') as string).trim() || String(sort) });
          }}
        >
          <Field label="Title">
            <input name="title" className="input" autoFocus />
          </Field>
          <div className="grid grid-cols-2 gap-3">
            <Field label="Sort key (number)" hint="Orders the timeline: 127.1, 127.2…">
              <input name="sort" type="number" step="any" className="input" defaultValue={events.length ? (events[events.length - 1]!.sort + 1).toString() : '0'} />
            </Field>
            <Field label="Shown as" hint="Any label: “Year 127, spring”">
              <input name="when" className="input" />
            </Field>
          </div>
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
