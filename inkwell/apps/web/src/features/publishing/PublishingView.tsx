import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { clsx } from 'clsx';
import { BookOpen, CheckCircle2, Download, FileOutput, Loader2, Save, XCircle } from 'lucide-react';
import { useEffect, useState } from 'react';
import { api, type Preset } from '@/lib/api';
import { onAppEvent } from '@/lib/events';
import { currentBook, fmtDate, fmtWords, useProject } from '@/lib/queries';
import { useUi } from '@/lib/store';
import { Field, Spinner } from '@/components/ui';

const FORMAT_LABEL: Record<string, string> = { markdown: 'Markdown', txt: 'Plain text', html: 'HTML', docx: 'Word (DOCX)', odt: 'OpenDocument (ODT)', pdf: 'PDF', epub: 'EPUB', mobi: 'Kindle MOBI', azw3: 'Kindle AZW3' };

interface JobWire {
  id: string;
  preset: string;
  state: 'running' | 'done' | 'failed';
  progress: string;
  started: string;
  result?: { outputPath: string; bytes: number; durationMs: number; warnings: string[]; validation?: { ok: boolean; messages: string[] } };
  error?: string;
}

/** Publishing: presets (durable YAML), export jobs with progress, outputs list. Exports are derived and never read back. */
export function PublishingView() {
  const { data: project } = useProject();
  const presets = useQuery({ queryKey: ['presets'], queryFn: api.presets });
  const outputs = useQuery({ queryKey: ['outputs'], queryFn: api.exportOutputs });
  const qc = useQueryClient();
  const notify = useUi((s) => s.notify);
  const [sel, setSel] = useState<Preset | null>(null);
  const [jobs, setJobs] = useState<Record<string, JobWire>>({});
  const book = currentBook(project);

  useEffect(
    () =>
      onAppEvent((ev) => {
        if (ev.type !== 'publishing.job') return;
        const j = ev.payload as JobWire;
        setJobs((s) => ({ ...s, [j.id]: j }));
        if (j.state !== 'running') void qc.invalidateQueries({ queryKey: ['outputs'] });
      }),
    [qc],
  );
  useEffect(() => {
    if (!sel && presets.data) setSel(presets.data.presets[0] ?? presets.data.defaults[0] ?? null);
  }, [presets.data, sel]);

  const preview = useQuery({ queryKey: ['compile-preview', sel?.book, sel?.manuscript, JSON.stringify(sel?.chapters)], queryFn: () => api.compilePreview({ book: sel?.book, manuscript: sel?.manuscript, chapters: sel?.chapters === 'all' ? undefined : sel?.chapters }), enabled: !!sel });
  const run = useMutation({ mutationFn: (p: Preset) => api.exportStart(p), onSuccess: (r) => setJobs((s) => ({ ...s, [r.job.id]: r.job as JobWire })), onError: (e: Error) => notify('error', e.message) });
  const save = useMutation({
    mutationFn: (p: Preset) => api.savePreset(p),
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ['presets'] });
      notify('info', 'Preset saved to publishing/presets/.');
    },
  });

  if (!project || !presets.data) return <Spinner className="m-8" />;
  const all = [...presets.data.presets, ...presets.data.defaults.filter((d) => !presets.data!.presets.some((p) => p.name === d.name))];
  const fmt = presets.data.formats;
  const set = (patch: Partial<Preset>) => sel && setSel({ ...sel, ...patch });
  const setOpt = (patch: Partial<Preset['options']>) => sel && setSel({ ...sel, options: { ...sel.options, ...patch } });

  return (
    <div className="flex h-full">
      <aside className="w-64 shrink-0 border-r border-border bg-surface">
        <div className="px-3 py-2 text-xs font-semibold uppercase tracking-wide text-text-muted">Presets</div>
        {all.map((p) => (
          <button key={p.name} className={clsx('flex w-full items-center gap-2 px-3 py-2 text-left text-sm hover:bg-surface-3', sel?.name === p.name && 'bg-accent-softer')} onClick={() => setSel(p)}>
            <FileOutput size={14} className="text-text-faint" />
            <span className="flex-1 truncate">{p.name}</span>
            <span className={clsx('text-[10px] uppercase', fmt[p.format]?.available ? 'text-text-faint' : 'text-warning')}>{p.format}</span>
          </button>
        ))}
        <button className="mt-2 w-full px-3 py-2 text-left text-xs text-accent-text hover:underline" onClick={() => setSel({ ...(presets.data!.defaults[1] ?? presets.data!.defaults[0]!), id: undefined, name: 'New preset' })}>
          + New preset
        </button>
        <div className="mt-4 border-t border-border px-3 py-2 text-xs font-semibold uppercase tracking-wide text-text-muted">Recent outputs</div>
        <ul className="max-h-72 overflow-auto text-xs">
          {outputs.data?.outputs.slice(0, 20).map((o) => (
            <li key={o.path} className="flex items-center gap-2 px-3 py-1.5">
              <a className="flex-1 truncate hover:text-accent-text" href={`/api/publishing/download?path=${encodeURIComponent(o.path)}`} title={o.path}>
                {o.path.split('/').pop()}
              </a>
              <span className="text-text-faint">{(o.size / 1024).toFixed(0)}K</span>
              <a className="btn-ghost p-0.5" href={`/api/publishing/download?path=${encodeURIComponent(o.path)}`}>
                <Download size={12} />
              </a>
            </li>
          ))}
          {outputs.data?.outputs.length === 0 && <li className="px-3 py-2 text-text-faint">Nothing exported yet.</li>}
        </ul>
      </aside>

      <div className="min-w-0 flex-1 overflow-auto p-6">
        {sel && (
          <div className="mx-auto max-w-3xl space-y-6">
            <header className="flex items-end justify-between gap-4">
              <div className="min-w-0 flex-1">
                <input className="input text-lg font-semibold" value={sel.name} onChange={(e) => set({ name: e.target.value })} />
                <p className="mt-1 text-xs text-text-muted">
                  Compiles the <strong>authoritative chapter files</strong> of {book?.manifest.title} ({sel.manuscript === 'current' ? 'current version' : sel.manuscript}) into <code className="font-mono">exports/</code>. Output is derived — it is never read back as manuscript.
                </p>
              </div>
              <div className="flex gap-2">
                <button className="btn-secondary" onClick={() => save.mutate(sel)} disabled={save.isPending}>
                  <Save size={14} /> Save preset
                </button>
                <button className="btn-primary" disabled={!fmt[sel.format]?.available || run.isPending} onClick={() => run.mutate(sel)}>
                  <BookOpen size={14} /> Export {FORMAT_LABEL[sel.format]}
                </button>
              </div>
            </header>

            {preview.data && (
              <div className="rounded-md border border-border bg-surface-2 px-3 py-2 text-xs text-text-muted">
                {preview.data.title}
                {preview.data.author ? ` by ${preview.data.author}` : ''} · {preview.data.chapters.length} chapters · {fmtWords(preview.data.words)} words
                {preview.data.hasFrontMatter && ' · front matter'}
                {preview.data.hasBackMatter && ' · back matter'}
                <span className="ml-2 text-text-faint">(add publishing/front-matter.md and back-matter.md for title pages, dedications, acknowledgements)</span>
              </div>
            )}

            <section className="grid grid-cols-2 gap-4 md:grid-cols-3">
              <Field label="Format" hint={fmt[sel.format]?.needs ? `Needs: ${fmt[sel.format]!.needs}` : undefined}>
                <select className="input" value={sel.format} onChange={(e) => set({ format: e.target.value as Preset['format'] })}>
                  {Object.entries(FORMAT_LABEL).map(([k, v]) => (
                    <option key={k} value={k} disabled={!fmt[k]?.available}>
                      {v}
                      {fmt[k]?.available ? '' : ' (tool missing)'}
                    </option>
                  ))}
                </select>
              </Field>
              <Field label="Manuscript version">
                <select className="input" value={sel.manuscript} onChange={(e) => set({ manuscript: e.target.value })}>
                  <option value="current">Current</option>
                  {book?.manuscripts.map((m) => (
                    <option key={m.manifest.id} value={m.manifest.id}>
                      {m.manifest.name}
                    </option>
                  ))}
                </select>
              </Field>
              <Field label="Chapters">
                <select className="input" value={sel.chapters === 'all' ? 'all' : 'some'} onChange={(e) => set({ chapters: e.target.value === 'all' ? 'all' : (preview.data?.chapters.map((c) => c.id) ?? []) })}>
                  <option value="all">All</option>
                  <option value="some">Selected…</option>
                </select>
              </Field>
              {sel.chapters !== 'all' && preview.data && (
                <div className="col-span-full grid grid-cols-2 gap-1 rounded-md border border-border p-2 text-xs md:grid-cols-3">
                  {(book?.manuscripts.find((m) => (sel.manuscript === 'current' ? m.isCurrent : m.manifest.id === sel.manuscript)) ?? book?.manuscripts[0])?.chapters.map((c) => (
                    <label key={c.id} className="flex items-center gap-2">
                      <input type="checkbox" checked={(sel.chapters as string[]).includes(c.id)} onChange={(e) => set({ chapters: e.target.checked ? [...(sel.chapters as string[]), c.id] : (sel.chapters as string[]).filter((x) => x !== c.id) })} />
                      <span className="truncate">
                        {c.number ?? '–'}. {c.title}
                      </span>
                    </label>
                  ))}
                </div>
              )}
            </section>

            <section className="space-y-3">
              <h2 className="text-sm font-semibold text-text-muted">Layout</h2>
              <div className="grid grid-cols-2 gap-3 md:grid-cols-4">
                <label className="flex items-center gap-2 text-sm">
                  <input type="checkbox" checked={sel.options.toc} onChange={(e) => setOpt({ toc: e.target.checked })} /> Table of contents
                </label>
                <label className="flex items-center gap-2 text-sm">
                  <input type="checkbox" checked={sel.options.chapterPageBreaks} onChange={(e) => setOpt({ chapterPageBreaks: e.target.checked })} /> Chapter page breaks
                </label>
                <label className="flex items-center gap-2 text-sm">
                  <input type="checkbox" checked={sel.options.numberChapters} onChange={(e) => setOpt({ numberChapters: e.target.checked })} /> “Chapter N” headings
                </label>
                <label className="flex items-center gap-2 text-sm">
                  <input type="checkbox" checked={sel.options.manuscriptFormat} onChange={(e) => setOpt({ manuscriptFormat: e.target.checked })} /> Standard manuscript (DOCX)
                </label>
                <Field label="Scene break glyph">
                  <input className="input" value={sel.options.sceneBreak} onChange={(e) => setOpt({ sceneBreak: e.target.value })} />
                </Field>
                <Field label="Page size (PDF)">
                  <select className="input" value={sel.options.pageSize} onChange={(e) => setOpt({ pageSize: e.target.value as Preset['options']['pageSize'] })}>
                    {['6x9', '5.5x8.5', 'a5', 'b5', 'letter', 'a4'].map((p) => (
                      <option key={p}>{p}</option>
                    ))}
                  </select>
                </Field>
                <Field label="Margins (PDF)">
                  <input className="input" value={sel.options.margins} onChange={(e) => setOpt({ margins: e.target.value })} />
                </Field>
                <Field label="Font (PDF)">
                  <input className="input" value={sel.options.fontFamily} onChange={(e) => setOpt({ fontFamily: e.target.value })} />
                </Field>
                <Field label="Font size (pt)">
                  <input type="number" className="input" value={sel.options.fontSize} onChange={(e) => setOpt({ fontSize: Number(e.target.value) })} />
                </Field>
                <Field label="Line spacing">
                  <input type="number" step="0.05" className="input" value={sel.options.lineSpacing} onChange={(e) => setOpt({ lineSpacing: Number(e.target.value) })} />
                </Field>
                <Field label="Cover image (EPUB)" hint="Project-relative path, e.g. attachments/cover.jpg">
                  <input className="input" value={sel.options.cover ?? ''} onChange={(e) => setOpt({ cover: e.target.value || undefined })} />
                </Field>
                <label className="flex items-center gap-2 self-end text-sm">
                  <input type="checkbox" checked={sel.options.validate} onChange={(e) => setOpt({ validate: e.target.checked })} /> Validate EPUB (epubcheck)
                </label>
              </div>
            </section>

            {Object.values(jobs).length > 0 && (
              <section className="space-y-2">
                <h2 className="text-sm font-semibold text-text-muted">Exports</h2>
                {Object.values(jobs)
                  .sort((a, b) => b.started.localeCompare(a.started))
                  .map((j) => (
                    <div key={j.id} className="rounded-md border border-border bg-surface-2 px-3 py-2 text-sm">
                      <div className="flex items-center gap-2">
                        {j.state === 'running' ? <Loader2 size={14} className="animate-spin text-accent-text" /> : j.state === 'done' ? <CheckCircle2 size={14} className="text-success" /> : <XCircle size={14} className="text-danger" />}
                        <span className="font-medium">{j.preset}</span>
                        <span className="text-xs text-text-muted">{j.state === 'running' ? j.progress : j.state === 'done' ? `${((j.result?.bytes ?? 0) / 1024).toFixed(0)} KB in ${((j.result?.durationMs ?? 0) / 1000).toFixed(1)}s` : j.error}</span>
                        <span className="ml-auto text-xs text-text-faint">{fmtDate(j.started)}</span>
                        {j.result && (
                          <a className="btn-secondary" href={`/api/publishing/download?path=${encodeURIComponent(j.result.outputPath)}`}>
                            <Download size={13} /> Download
                          </a>
                        )}
                      </div>
                      {j.result?.warnings.map((w, i) => (
                        <div key={i} className="mt-1 text-xs text-warning">
                          {w}
                        </div>
                      ))}
                      {j.result?.validation && (
                        <div className={clsx('mt-1 text-xs', j.result.validation.ok ? 'text-success' : 'text-warning')}>
                          EPUB validation: {j.result.validation.ok ? 'passed' : `${j.result.validation.messages.length} issue(s)`}
                          {j.result.validation.messages.slice(0, 5).map((m, i) => (
                            <div key={i} className="text-text-muted">
                              {m}
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  ))}
              </section>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
