import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Link } from '@tanstack/react-router';
import { clsx } from 'clsx';
import { Check, Copy, GitCompare, Layers } from 'lucide-react';
import { useState } from 'react';
import { api } from '@/lib/api';
import { currentBook, fmtDate, fmtWords, useProject } from '@/lib/queries';
import { useUi } from '@/lib/store';
import { Dialog, Empty, Field, Spinner, useConfirm } from '@/components/ui';
import { SideBySide } from '@/features/editor/MergeView';

/** Named manuscript versions: real directory copies. Duplicate, set current, compare. */
export function VersionsView() {
  const { data: project } = useProject();
  const qc = useQueryClient();
  const notify = useUi((s) => s.notify);
  const { confirm, el } = useConfirm();
  const [dup, setDup] = useState<string | null>(null); // fromManuscriptPath
  const [compare, setCompare] = useState<{ a: string; b: string } | null>(null);
  const book = currentBook(project);

  const duplicate = useMutation({
    mutationFn: (b: { name: string; setCurrent: boolean }) => api.duplicateManuscript({ bookPath: book!.path, fromManuscriptPath: dup!, ...b }),
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ['project'] });
      setDup(null);
      notify('info', 'Version created. The previous version is preserved unchanged.');
    },
    onError: (e: Error) => notify('error', e.message),
  });
  const setCurrent = useMutation({
    mutationFn: (id: string) => api.setCurrentManuscript(book!.path, id),
    onSuccess: () => void qc.invalidateQueries({ queryKey: ['project'] }),
  });

  if (!book) return <Empty title="No book" />;
  const versions = [...book.manuscripts].sort((a, b) => a.manifest.created.localeCompare(b.manifest.created));

  return (
    <div className="mx-auto max-w-4xl p-6">
      <div className="mb-6">
        <h1 className="text-2xl font-semibold tracking-tight">Manuscript versions</h1>
        <p className="mt-1 text-sm text-text-muted">
          Each version is a complete copy of the chapters in <code className="font-mono text-xs">{book.path}/manuscripts/</code>. The current version is what the AI treats as canon; older versions stay searchable as history.
        </p>
      </div>
      <div className="space-y-3">
        {versions.map((v) => (
          <div key={v.manifest.id} className={clsx('tile', v.isCurrent && 'border-accent/60')} data-active={v.isCurrent}>
            <span className="tile-accent" />
            <div className="flex items-start gap-3">
              <Layers size={18} className={v.isCurrent ? 'text-accent-text' : 'text-text-faint'} />
              <div className="min-w-0 flex-1">
                <div className="flex items-center gap-2">
                  <span className="text-base font-semibold">{v.manifest.name}</span>
                  {v.isCurrent && <span className="badge bg-accent-soft text-accent-text">current</span>}
                </div>
                <div className="text-xs text-text-muted">
                  {v.chapters.length} chapters · {fmtWords(v.wordCount)} words · created {fmtDate(v.manifest.created)}
                  {v.manifest.basedOn && <span> · based on {versions.find((x) => x.manifest.id === v.manifest.basedOn)?.manifest.name ?? 'an earlier version'}</span>}
                </div>
                {v.manifest.notes && <div className="mt-1 text-sm text-text-muted">{v.manifest.notes}</div>}
                <div className="mt-1 font-mono text-[11px] text-text-faint">{v.path}</div>
              </div>
              <div className="flex shrink-0 gap-1">
                {!v.isCurrent && (
                  <button
                    className="btn-secondary"
                    onClick={async () => {
                      if (await confirm(`Make “${v.manifest.name}” the current version?`, 'The AI and the Manuscript view will treat it as canon from now on.')) setCurrent.mutate(v.manifest.id);
                    }}
                  >
                    <Check size={14} /> Set current
                  </button>
                )}
                <button className="btn-secondary" onClick={() => setDup(v.path)}>
                  <Copy size={14} /> Duplicate
                </button>
                {versions.length > 1 && (
                  <button className="btn-secondary" onClick={() => setCompare({ a: v.path, b: versions.find((x) => x.isCurrent && x.path !== v.path)?.path ?? versions.find((x) => x.path !== v.path)!.path })}>
                    <GitCompare size={14} /> Compare
                  </button>
                )}
              </div>
            </div>
            {v.chapters.length > 0 && (
              <details className="mt-1">
                <summary className="cursor-pointer text-xs text-text-muted">Chapters</summary>
                <ul className="mt-1 columns-2 text-xs">
                  {v.chapters.map((c) => (
                    <li key={c.id}>
                      <Link to="/edit" search={{ path: c.path }} className="text-text-muted hover:text-text">
                        {c.number ?? '–'}. {c.title}
                      </Link>
                    </li>
                  ))}
                </ul>
              </details>
            )}
          </div>
        ))}
      </div>

      <Dialog open={!!dup} onClose={() => setDup(null)} title="Duplicate manuscript version" width="max-w-md">
        <form
          className="space-y-3"
          onSubmit={(e) => {
            e.preventDefault();
            const fd = new FormData(e.currentTarget);
            duplicate.mutate({ name: (fd.get('name') as string).trim(), setCurrent: fd.get('setCurrent') === 'on' });
          }}
        >
          <Field label="Name for the new version" hint="Chapters are copied with new ids and a lineage link back to their originals.">
            <input name="name" className="input" autoFocus placeholder={`v${versions.length + 1} restructure`} />
          </Field>
          <label className="flex items-center gap-2 text-sm">
            <input type="checkbox" name="setCurrent" defaultChecked /> Make it the current working version
          </label>
          <div className="flex justify-end gap-2">
            <button type="button" className="btn-secondary" onClick={() => setDup(null)}>
              Cancel
            </button>
            <button className="btn-primary" disabled={duplicate.isPending}>
              {duplicate.isPending ? <Spinner /> : 'Duplicate'}
            </button>
          </div>
        </form>
      </Dialog>

      {compare && <CompareDialog a={compare.a} b={compare.b} versions={versions.map((v) => ({ path: v.path, name: v.manifest.name }))} onChange={setCompare} onClose={() => setCompare(null)} />}
      {el}
    </div>
  );
}

function CompareDialog({ a, b, versions, onChange, onClose }: { a: string; b: string; versions: { path: string; name: string }[]; onChange: (v: { a: string; b: string }) => void; onClose: () => void }) {
  const pairs = useQuery({ queryKey: ['compare', a, b], queryFn: () => api.compareManuscripts(a, b) });
  const [sel, setSel] = useState<number>(0);
  const pair = pairs.data?.pairs[sel];
  const docA = useQuery({ queryKey: ['doc', pair?.a], queryFn: () => api.document(pair!.a!), enabled: !!pair?.a });
  const docB = useQuery({ queryKey: ['doc', pair?.b], queryFn: () => api.document(pair!.b!), enabled: !!pair?.b });
  const name = (p: string) => versions.find((v) => v.path === p)?.name ?? p;
  return (
    <Dialog open onClose={onClose} title="Compare versions" width="max-w-7xl">
      <div className="mb-3 flex items-center gap-2 text-sm">
        <select className="input w-auto" value={a} onChange={(e) => onChange({ a: e.target.value, b })}>
          {versions.map((v) => (
            <option key={v.path} value={v.path}>
              {v.name}
            </option>
          ))}
        </select>
        <span className="text-text-faint">vs</span>
        <select className="input w-auto" value={b} onChange={(e) => onChange({ a, b: e.target.value })}>
          {versions.map((v) => (
            <option key={v.path} value={v.path}>
              {v.name}
            </option>
          ))}
        </select>
      </div>
      <div className="grid h-[60vh] grid-cols-[220px_1fr] gap-3">
        <div className="overflow-auto rounded-md border border-border bg-surface-2">
          {pairs.data?.pairs.map((p, i) => (
            <button key={i} className={clsx('block w-full truncate px-3 py-2 text-left text-xs hover:bg-surface-3', sel === i && 'bg-accent-softer')} onClick={() => setSel(i)}>
              <div className="truncate">{p.title}</div>
              <div className="text-text-faint">{p.reason === 'unmatched' ? (p.a ? `only in ${name(a)}` : `only in ${name(b)}`) : `paired by ${p.reason}`}</div>
            </button>
          ))}
        </div>
        <div className="overflow-hidden rounded-md border border-border bg-bg">
          {pair && (docA.isLoading || docB.isLoading) ? (
            <div className="flex h-full items-center justify-center">
              <Spinner />
            </div>
          ) : pair ? (
            <SideBySide a={docA.data?.text ?? ''} b={docB.data?.text ?? ''} labelA={name(a)} labelB={name(b)} />
          ) : null}
        </div>
      </div>
    </Dialog>
  );
}
