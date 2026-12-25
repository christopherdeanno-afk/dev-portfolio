import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from '@tanstack/react-router';
import { clsx } from 'clsx';
import { AlertTriangle, ArrowRight, Check, Eye, FolderOpen, Import as ImportIcon, Loader2, Sparkles } from 'lucide-react';
import { useEffect, useMemo, useState } from 'react';
import { api, type ImportPlanWire, type PlannedDocWire } from '@/lib/api';
import { onAppEvent } from '@/lib/events';
import { useConfig, useProject } from '@/lib/queries';
import { useUi } from '@/lib/store';
import { Dialog, Field, Spinner } from '@/components/ui';
import { DirPicker } from '@/features/projects/dialogs';

const ROLE_LABEL: Record<string, string> = {
  chapter: 'Chapter',
  'chapters-collection': 'Whole book (split)',
  outline: 'Outline',
  character: 'Character',
  'characters-collection': 'Characters (split)',
  location: 'Location',
  'locations-collection': 'Locations (split)',
  technology: 'Technology',
  world: 'World',
  faction: 'Faction',
  timeline: 'Timeline',
  'decision-log': 'Decisions',
  'open-questions': 'Open questions',
  'ai-instructions': 'AI instructions',
  notes: 'Note',
  research: 'Research',
  'conversation-export': 'AI conversation',
  attachment: 'Attachment',
  ignore: 'Skip',
};

/** Import Project / Import Files Into Project: pick source → review proposed mapping → run. */
export function ImportWizard({ mode }: { mode: 'project' | 'files' }) {
  const { data: cfg } = useConfig();
  const { data: project } = useProject();
  const qc = useQueryClient();
  const nav = useNavigate();
  const notify = useUi((s) => s.notify);
  const [source, setSource] = useState<string | null>(null);
  const [plan, setPlan] = useState<ImportPlanWire | null>(null);
  const [progress, setProgress] = useState<string | null>(null);
  const [filter, setFilter] = useState<'all' | 'included' | 'excluded' | 'unsure'>('all');
  const [preview, setPreview] = useState<string | null>(null);
  const [title, setTitle] = useState('');
  const [author, setAuthor] = useState('');
  const [location, setLocation] = useState<string | undefined>(undefined);
  const [showLoc, setShowLoc] = useState(false);

  useEffect(
    () =>
      onAppEvent((ev) => {
        if (ev.type !== 'import.progress') return;
        const p = ev.payload as { phase: string; message: string; done?: number; total?: number };
        setProgress(p.phase === 'done' ? null : p.done !== undefined ? `${p.message} (${p.done}/${p.total})` : p.message);
      }),
    [],
  );

  const analyze = useMutation({
    mutationFn: () => api.importAnalyze(source!, undefined, true),
    onSuccess: (r) => {
      setPlan(r.plan);
      setProgress(null);
      if (!title) setTitle(r.suggestedTitle || r.plan.books[0]?.title || 'Imported project');
    },
    onError: (e: Error) => {
      setProgress(null);
      notify('error', e.message);
    },
  });
  const update = useMutation({
    mutationFn: (b: Parameters<typeof api.importUpdate>[1]) => api.importUpdate(plan!.id, b),
    onSuccess: (r) => setPlan(r.plan),
    onError: (e: Error) => notify('error', e.message),
  });
  const execute = useMutation({
    mutationFn: () => api.importExecute(plan!.id, mode === 'project' ? { mode: 'new', title: title.trim(), ...(author.trim() ? { author: author.trim() } : {}), ...(location ? { location } : {}) } : { mode: 'into' }),
    onSuccess: async (r) => {
      await qc.invalidateQueries();
      notify('info', `Imported ${r.written} files. Manifest: ${r.manifestPath}`);
      void nav({ to: '/' });
    },
    onError: (e: Error) => {
      setProgress(null);
      notify('error', e.message);
    },
  });

  const docs = useMemo(() => {
    if (!plan) return [];
    return plan.docs.filter((d) => (filter === 'included' ? d.include : filter === 'excluded' ? !d.include : filter === 'unsure' ? d.include && d.confidence < 0.7 : true));
  }, [plan, filter]);

  const unsure = plan?.docs.filter((d) => d.include && d.confidence < 0.7).length ?? 0;
  const loc = location ?? cfg?.config.projects.defaultRoot ?? '~/Documents/Novels';

  return (
    <div className="mx-auto max-w-6xl p-6">
      <header className="mb-4">
        <h1 className="flex items-center gap-2 text-2xl font-semibold tracking-tight">
          <ImportIcon size={22} className="text-accent-text" /> {mode === 'project' ? 'Import a project' : `Import files into ${project?.manifest.title ?? 'the project'}`}
        </h1>
        <p className="mt-1 text-sm text-text-muted">
          Point at a folder of chapters, notes, docs — any mess. Inkwell reads everything (never modifying the source), proposes where each thing belongs, and you approve. Bible entries arrive as <em>provisional</em>, so nothing becomes canon by accident.
        </p>
      </header>

      {/* Step 1: name + source */}
      {!plan && (
        <section className="space-y-4">
          {mode === 'project' && (
            <div className="grid grid-cols-1 gap-3 rounded-md border border-border bg-surface-2 p-4 md:grid-cols-2">
              <Field label="Project name" hint="What this world is called in Inkwell. You can rename it any time (click the title on the Dashboard).">
                <input className="input" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="e.g. Uranus System, The Ossory Cycle…" autoFocus />
              </Field>
              <Field label="Author">
                <input className="input" value={author} onChange={(e) => setAuthor(e.target.value)} placeholder="your name as it should appear on exports" />
              </Field>
            </div>
          )}
          <div>
            <div className="mb-1 text-xs font-medium text-text-muted">Folder to import from</div>
            <DirPicker value={source ?? undefined} onChange={(p) => setSource(p)} />
          </div>
          <div className="flex items-center gap-3">
            <code className="flex-1 truncate rounded bg-surface-2 px-2 py-1.5 text-xs text-text-muted">{source ?? 'Choose a folder'}</code>
            <button className="btn-primary" disabled={!source || analyze.isPending} onClick={() => analyze.mutate()}>
              {analyze.isPending ? <Loader2 size={14} className="animate-spin" /> : <Sparkles size={14} />} Analyze
            </button>
          </div>
          {progress && <div className="text-xs text-text-muted">{progress}</div>}
        </section>
      )}

      {/* Step 2: review */}
      {plan && (
        <section className="space-y-4">
          <div className="flex flex-wrap items-center gap-3 rounded-md border border-border bg-surface-2 px-3 py-2 text-sm">
            <span className="font-mono text-xs text-text-muted">{plan.source}</span>
            <span className="text-text-faint">·</span>
            <span>
              {plan.stats.files} files → <strong>{plan.stats.included}</strong> documents · {plan.stats.chapters} chapters · {plan.stats.words.toLocaleString()} words
            </span>
            {plan.books.length > 0 && <span className="text-text-muted">· {plan.books.map((b) => `${b.title}${b.versions.length > 1 ? ` (${b.versions.length} versions: ${b.versions.join(', ')})` : ''}`).join(' · ')}</span>}
            {unsure > 0 && (
              <button className="ml-auto flex items-center gap-1 text-xs text-warning" onClick={() => setFilter('unsure')}>
                <AlertTriangle size={12} /> {unsure} to double-check
              </button>
            )}
            <button className="btn-ghost text-xs" onClick={() => (setPlan(null), void api.importDiscard(plan.id))}>
              Choose another folder
            </button>
          </div>
          {plan.warnings.length > 0 && (
            <ul className="rounded-md border border-warning/30 bg-warning/10 px-3 py-2 text-xs text-warning">
              {plan.warnings.map((w, i) => (
                <li key={i}>{w}</li>
              ))}
            </ul>
          )}

          <div className="flex items-center gap-2 text-xs">
            {(['all', 'included', 'unsure', 'excluded'] as const).map((f) => (
              <button key={f} className={clsx('rounded-full border px-2.5 py-1 capitalize', filter === f ? 'border-accent bg-accent-soft text-accent-text' : 'border-border text-text-muted')} onClick={() => setFilter(f)}>
                {f}
              </button>
            ))}
            <span className="ml-auto text-text-faint">Change a role to re-map that file; uncheck to leave it out. Splits become individual entries.</span>
          </div>

          <div className="overflow-hidden rounded-md border border-border">
            <table className="w-full text-xs">
              <thead className="bg-surface-2 text-left text-text-muted">
                <tr>
                  <th className="w-8 px-2 py-1.5"></th>
                  <th className="px-2 py-1.5">Source</th>
                  <th className="w-44 px-2 py-1.5">Import as</th>
                  <th className="px-2 py-1.5">Destination</th>
                  <th className="w-16 px-2 py-1.5 text-right">Words</th>
                  <th className="w-8 px-2 py-1.5"></th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {groupBySource(docs).map((g) => (
                  <SourceRows key={g.sourceId} group={g} plan={plan} onUpdate={(b) => update.mutate(b)} onPreview={setPreview} />
                ))}
              </tbody>
            </table>
          </div>

          {/* Step 3: destination */}
          <div className="rounded-md border border-border bg-surface-2 p-4">
            {mode === 'project' ? (
              <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
                <Field label="Project title">
                  <input className="input" value={title} onChange={(e) => setTitle(e.target.value)} />
                </Field>
                <Field label="Author">
                  <input className="input" value={author} onChange={(e) => setAuthor(e.target.value)} />
                </Field>
                <Field label="Location">
                  <div className="flex items-center gap-2">
                    <code className="flex-1 truncate rounded bg-surface px-2 py-1.5 text-xs text-text-muted">
                      {loc}/{title.trim() || '<title>'}
                    </code>
                    <button type="button" className="btn-secondary" onClick={() => setShowLoc((v) => !v)}>
                      <FolderOpen size={13} />
                    </button>
                  </div>
                </Field>
                {showLoc && (
                  <div className="md:col-span-3">
                    <DirPicker value={loc} onChange={(p) => setLocation(p)} />
                  </div>
                )}
              </div>
            ) : (
              <p className="text-sm text-text-muted">
                Files will be added to <strong>{project?.manifest.title}</strong>. Existing files are never overwritten; name collisions get a suffix. Everything is one commit in the project history.
              </p>
            )}
            <div className="mt-4 flex items-center justify-end gap-3">
              {progress && (
                <span className="flex items-center gap-2 text-xs text-text-muted">
                  <Loader2 size={12} className="animate-spin" /> {progress}
                </span>
              )}
              <button className="btn-primary" disabled={execute.isPending || (mode === 'project' && !title.trim()) || plan.stats.included === 0} onClick={() => execute.mutate()}>
                {execute.isPending ? <Loader2 size={14} className="animate-spin" /> : <Check size={14} />} Import {plan.stats.included} documents
              </button>
            </div>
          </div>
        </section>
      )}

      <Dialog open={!!preview} onClose={() => setPreview(null)} title="Preview" width="max-w-3xl">
        {preview && plan && <Preview planId={plan.id} docId={preview} />}
      </Dialog>
    </div>
  );
}

interface Group {
  sourceId: string;
  sourceRel: string;
  role: string;
  confidence: number;
  reason: string;
  docs: PlannedDocWire[];
}
function groupBySource(docs: PlannedDocWire[]): Group[] {
  const m = new Map<string, Group>();
  for (const d of docs) {
    const g = m.get(d.sourceId) ?? { sourceId: d.sourceId, sourceRel: d.sourceRel, role: d.role, confidence: d.confidence, reason: d.reason, docs: [] };
    g.docs.push(d);
    m.set(d.sourceId, g);
  }
  return [...m.values()];
}

function SourceRows({ group: g, plan, onUpdate, onPreview }: { group: Group; plan: ImportPlanWire; onUpdate: (b: Parameters<typeof api.importUpdate>[1]) => void; onPreview: (id: string) => void }) {
  const [open, setOpen] = useState(false);
  const included = g.docs.some((d) => d.include);
  const split = g.docs.length > 1 || !!g.docs[0]?.splitFrom;
  const first = g.docs[0]!;
  const dim = !included;
  return (
    <>
      <tr className={clsx('hover:bg-surface-3', dim && 'opacity-50')}>
        <td className="px-2 py-1.5">
          <input type="checkbox" checked={included} onChange={(e) => onUpdate({ items: [{ sourceId: g.sourceId, include: e.target.checked, ...(e.target.checked && g.role === 'ignore' ? { role: 'notes' } : {}) }] })} />
        </td>
        <td className="px-2 py-1.5">
          <div className="truncate font-mono" title={g.sourceRel}>
            {g.sourceRel}
          </div>
          <div className={clsx('truncate text-[11px]', g.confidence < 0.7 && included ? 'text-warning' : 'text-text-faint')} title={g.reason}>
            {g.reason}
          </div>
        </td>
        <td className="px-2 py-1.5">
          <select className="input py-1 text-xs" value={g.role} onChange={(e) => onUpdate({ items: [{ sourceId: g.sourceId, role: e.target.value as never }] })}>
            {Object.entries(ROLE_LABEL).map(([k, v]) => (
              <option key={k} value={k}>
                {v}
              </option>
            ))}
          </select>
        </td>
        <td className="px-2 py-1.5">
          {split ? (
            <button className="flex items-center gap-1 text-text-muted hover:text-text" onClick={() => setOpen((v) => !v)}>
              <ArrowRight size={11} className={clsx('transition-transform', open && 'rotate-90')} /> {g.docs.filter((d) => d.include).length} entries
            </button>
          ) : (
            <input className="input py-0.5 font-mono text-[11px]" defaultValue={first.dest} key={first.dest} onBlur={(e) => e.target.value !== first.dest && onUpdate({ docs: [{ id: first.id, dest: e.target.value }] })} disabled={!first.include} />
          )}
        </td>
        <td className="px-2 py-1.5 text-right text-text-faint">{g.docs.reduce((a, d) => a + d.words, 0).toLocaleString()}</td>
        <td className="px-2 py-1.5">
          {!split && first.include && !first.binary && (
            <button className="btn-ghost p-0.5" onClick={() => onPreview(first.id)} title="Preview">
              <Eye size={12} />
            </button>
          )}
        </td>
      </tr>
      {open &&
        split &&
        g.docs.map((d) => (
          <tr key={d.id} className={clsx('bg-surface text-[11px]', !d.include && 'opacity-50')}>
            <td className="px-2 py-1 text-right">
              <input type="checkbox" checked={d.include} onChange={(e) => onUpdate({ docs: [{ id: d.id, include: e.target.checked }] })} />
            </td>
            <td className="px-2 py-1 pl-6 text-text-muted">{d.splitFrom ? `§ ${d.splitFrom.heading}` : d.title}</td>
            <td className="px-2 py-1 text-text-faint">{ROLE_LABEL[d.type] ?? d.type}</td>
            <td className="px-2 py-1">
              <input className="input py-0.5 font-mono text-[11px]" defaultValue={d.dest} key={d.dest} onBlur={(e) => e.target.value !== d.dest && onUpdate({ docs: [{ id: d.id, dest: e.target.value }] })} />
            </td>
            <td className="px-2 py-1 text-right text-text-faint">{d.words.toLocaleString()}</td>
            <td className="px-2 py-1">
              <button className="btn-ghost p-0.5" onClick={() => onPreview(d.id)} title="Preview">
                <Eye size={12} />
              </button>
            </td>
          </tr>
        ))}
      {void plan}
    </>
  );
}

function Preview({ planId, docId }: { planId: string; docId: string }) {
  const q = useMutation({ mutationFn: () => api.importPreview(planId, docId) });
  useEffect(() => q.mutate(), []); // eslint-disable-line react-hooks/exhaustive-deps
  if (!q.data) return <Spinner />;
  return (
    <div className="space-y-2">
      <div className="font-mono text-xs text-text-muted">→ {q.data.dest}</div>
      <pre className="max-h-[60vh] overflow-auto whitespace-pre-wrap rounded bg-surface p-3 font-mono text-[11px] text-text-muted">{`---\n${Object.entries(q.data.frontMatter)
        .map(([k, v]) => `${k}: ${JSON.stringify(v)}`)
        .join('\n')}\n---\n\n`}</pre>
      <pre className="prose-readonly max-h-[50vh] overflow-auto whitespace-pre-wrap text-sm">{q.data.body}</pre>
    </div>
  );
}
