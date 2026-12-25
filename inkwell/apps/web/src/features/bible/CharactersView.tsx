import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Link, useNavigate } from '@tanstack/react-router';
import { clsx } from 'clsx';
import { BookOpen, MessageSquareQuote, Plus, Sparkles, Users } from 'lucide-react';
import { useState } from 'react';
import { api } from '@/lib/api';
import { fmtWords, useProject } from '@/lib/queries';
import { useUi } from '@/lib/store';
import { Dialog, Empty, Field, Spinner, TierBadge } from '@/components/ui';
import { StatusControl } from './StatusControl';

/** Characters: bible records on the left, evidence from the manuscript on the right. */
export function CharactersView({ kind = 'character', section = 'bible/characters', label = 'Characters' }: { kind?: string; section?: string; label?: string }) {
  const { data: project } = useProject();
  const { data: ents } = useQuery({ queryKey: ['entities'], queryFn: () => api.entities() });
  const qc = useQueryClient();
  const nav = useNavigate();
  const notify = useUi((s) => s.notify);
  const [sel, setSel] = useState<string | null>(null);
  const [creating, setCreating] = useState<string | null>(null); // prefilled name

  const list = (ents?.entities ?? []).filter((e) => e.kind === kind);
  const candidates = useQuery({ queryKey: ['candidates', kind], queryFn: async () => ({ rows: (await fetch(`/api/entities/candidates?kind=${kind}`, { headers: { 'X-Inkwell-Client': '1' } }).then((r) => (r.ok ? r.json() : { rows: [] }))).rows as { name: string; count: number }[] }) });
  const create = useMutation({
    mutationFn: (name: string) => api.createFile({ dir: section, title: name, type: kind, frontMatter: { name, aliases: [], status: 'provisional' }, body: `# ${name}\n\n## Facts\n\n- \n` }),
    onSuccess: (r) => {
      void qc.invalidateQueries();
      setCreating(null);
      notify('info', `Created ${r.path} (provisional until you mark it canon).`);
      void nav({ to: '/edit', search: { path: r.path } });
    },
  });
  const active = sel ?? list[0]?.id ?? null;

  return (
    <div className="flex h-full">
      <aside className="flex w-72 shrink-0 flex-col border-r border-border bg-surface">
        <div className="flex items-center gap-2 px-3 py-2">
          <Users size={14} className="text-accent-text" />
          <span className="text-xs font-semibold uppercase tracking-wide text-text-muted">{label}</span>
          <button className="btn-ghost ml-auto p-1" title={`New ${kind}`} onClick={() => setCreating('')}>
            <Plus size={15} />
          </button>
        </div>
        <div className="min-h-0 flex-1 overflow-auto px-1.5 pb-2">
          {list.map((e) => (
            <button key={e.id} className={clsx('block w-full rounded-md px-2.5 py-1.5 text-left text-sm hover:bg-surface-3', active === e.id && 'bg-accent-softer')} onClick={() => setSel(e.id)}>
              <span className="truncate">{e.name}</span>
              {e.status && e.status !== 'canon' && <span className="ml-2 text-[10px] text-text-faint">{e.status}</span>}
            </button>
          ))}
          {list.length === 0 && <div className="p-3 text-xs text-text-faint">No {label.toLowerCase()} yet. Create one, or let the AI suggest them from the manuscript below.</div>}
          {candidates.data?.rows.length ? (
            <div className="mt-3 border-t border-border pt-2">
              <div className="flex items-center gap-1 px-2.5 pb-1 text-[11px] font-medium uppercase tracking-wide text-text-faint">
                <Sparkles size={11} /> Found in the manuscript
              </div>
              {candidates.data.rows.slice(0, 15).map((c) => (
                <button key={c.name} className="flex w-full items-center gap-2 rounded-md px-2.5 py-1 text-left text-xs text-text-muted hover:bg-surface-3 hover:text-text" onClick={() => setCreating(c.name)} title="Create a record for this name">
                  <span className="truncate">{c.name}</span>
                  <span className="ml-auto text-text-faint">×{c.count}</span>
                  <Plus size={11} />
                </button>
              ))}
            </div>
          ) : null}
        </div>
      </aside>
      <div className="min-w-0 flex-1 overflow-auto">{active ? <EntityDetail id={active} /> : <Empty title={`No ${kind} selected`} icon={<Users size={32} />} />}</div>

      <Dialog open={creating !== null} onClose={() => setCreating(null)} title={`New ${kind}`} width="max-w-md">
        <form
          className="space-y-3"
          onSubmit={(e) => {
            e.preventDefault();
            const n = (new FormData(e.currentTarget).get('name') as string).trim();
            if (n) create.mutate(n);
          }}
        >
          <Field label="Name" hint="Starts as provisional; mark it canon once the facts are settled.">
            <input name="name" className="input" defaultValue={creating ?? ''} autoFocus />
          </Field>
          <div className="flex justify-end gap-2">
            <button type="button" className="btn-secondary" onClick={() => setCreating(null)}>
              Cancel
            </button>
            <button className="btn-primary" disabled={create.isPending}>
              Create & open
            </button>
          </div>
        </form>
      </Dialog>
      {project && null}
    </div>
  );
}

function EntityDetail({ id }: { id: string }) {
  const { data, isLoading } = useQuery({ queryKey: ['entity', id], queryFn: () => api.entity(id) });
  if (isLoading || !data)
    return (
      <div className="p-8">
        <Spinner />
      </div>
    );
  if (!data.entity) return <Empty title="Not indexed yet" />;
  const e = data.entity;
  const current = data.mentions.filter((m) => m.isCurrent);
  const historical = data.mentions.filter((m) => !m.isCurrent && m.type === 'chapter');
  const other = data.mentions.filter((m) => m.type !== 'chapter');
  return (
    <div className="mx-auto max-w-4xl space-y-8 p-6">
      <header className="flex flex-wrap items-start gap-4">
        <div className="min-w-0 flex-1">
          <h1 className="text-2xl font-semibold tracking-tight">{e.name}</h1>
          <div className="mt-1 flex flex-wrap items-center gap-2 text-xs text-text-muted">
            <span className="capitalize">{e.kind}</span>
            <TierBadge tier={e.tier} />
            {data.aliases.length > 0 && <span>· also: {data.aliases.map((a) => a.alias).join(', ')}</span>}
          </div>
        </div>
        <StatusControl path={e.path} status={e.status ?? 'canon'} />
        <Link to="/edit" search={{ path: e.path }} className="btn-primary">
          <BookOpen size={14} /> Open record
        </Link>
      </header>

      {data.facts.length > 0 && (
        <section>
          <h2 className="mb-2 text-sm font-semibold text-text-muted">Facts</h2>
          <ul className="space-y-1 text-sm">
            {data.facts.map((f, i) => (
              <li key={i} className="flex items-start gap-2">
                <span className="mt-1 h-1.5 w-1.5 shrink-0 rounded-full bg-accent" />
                <span>{f.text}</span>
                <span className="ml-auto shrink-0 text-[10px] text-text-faint">{f.extractedBy === 'luna' ? 'derived' : 'record'}</span>
              </li>
            ))}
          </ul>
        </section>
      )}

      <section>
        <h2 className="mb-2 flex items-center gap-2 text-sm font-semibold text-text-muted">
          <MessageSquareQuote size={14} /> In the manuscript
        </h2>
        {data.evidence.length === 0 ? (
          <p className="text-sm text-text-faint">No passages mention {e.name} yet in the current manuscript.</p>
        ) : (
          <div className="space-y-3">
            {data.evidence.map((h) => (
              <Link key={h.chunkId} to="/edit" search={{ path: h.path }} className="tile block">
                <span className="tile-accent" />
                <div className="text-xs text-text-muted">
                  {h.title}
                  {h.headingPath !== h.title && <span> › {h.headingPath.replace(h.title + ' › ', '')}</span>}
                </div>
                <p className="prose-readonly text-[15px] leading-relaxed">{h.text.length > 700 ? h.text.slice(0, 700) + '…' : h.text}</p>
              </Link>
            ))}
          </div>
        )}
      </section>

      <section className="grid grid-cols-1 gap-6 md:grid-cols-2">
        <MentionList title="Current manuscript" rows={current} />
        <div className="space-y-6">
          <MentionList title="Historical versions" rows={historical} muted />
          <MentionList title="Elsewhere (notes, bible, conversations)" rows={other} muted />
        </div>
      </section>
    </div>
  );
}

function MentionList({ title, rows, muted }: { title: string; rows: { docId: string; path: string; title: string; count: number; tier: string }[]; muted?: boolean }) {
  if (!rows.length) return null;
  return (
    <div>
      <h3 className={clsx('mb-1 text-xs font-semibold uppercase tracking-wide', muted ? 'text-text-faint' : 'text-text-muted')}>{title}</h3>
      <ul className="divide-y divide-border rounded-md border border-border bg-surface-2 text-sm">
        {rows.map((m) => (
          <li key={m.docId}>
            <Link to="/edit" search={{ path: m.path }} className="flex items-center gap-2 px-3 py-1.5 hover:bg-surface-3">
              <span className="flex-1 truncate">{m.title}</span>
              <TierBadge tier={m.tier} />
              <span className="w-10 text-right text-xs text-text-faint">×{m.count}</span>
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}

export { fmtWords };
