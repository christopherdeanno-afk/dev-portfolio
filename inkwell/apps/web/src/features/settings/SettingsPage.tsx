import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useEffect, useState } from 'react';
import { api, type AppConfig } from '@/lib/api';
import { useConfig } from '@/lib/queries';
import { useUi } from '@/lib/store';
import { Field, Spinner } from '@/components/ui';
import { McpSection } from './McpSection';
import { ToolsSection } from './ToolsSection';
import { BackupsSection } from './BackupsSection';
import { ModelSelect, useModels } from './ModelSelect';

export function SettingsPage() {
  const { data } = useConfig();
  const qc = useQueryClient();
  const notify = useUi((s) => s.notify);
  const [form, setForm] = useState<AppConfig | null>(null);
  const [dirty, setDirty] = useState(false);
  // initialise once; background refetches of the config must not wipe in-progress edits
  useEffect(() => {
    if (data && !form) setForm(data.config);
  }, [data, form]);
  const save = useMutation({
    mutationFn: (patch: Record<string, unknown>) => api.saveConfig(patch),
    onSuccess: (r) => {
      setForm(r.config as AppConfig);
      setDirty(false);
      qc.setQueryData(['config'], (old: typeof data) => (old ? { ...old, config: r.config } : old));
      void qc.invalidateQueries({ queryKey: ['config'] });
    },
    onError: (e: Error) => notify('error', e.message),
  });
  // autosave shortly after the last change
  useEffect(() => {
    if (!dirty || !form) return;
    const t = setTimeout(() => save.mutate(form as unknown as Record<string, unknown>), 700);
    return () => clearTimeout(t);
  }, [form, dirty]); // eslint-disable-line react-hooks/exhaustive-deps
  if (!data || !form) return <Spinner className="m-8" />;

  const set = <K extends keyof AppConfig>(k: K, v: Partial<AppConfig[K]>) => {
    setForm({ ...form, [k]: { ...form[k], ...v } });
    setDirty(true);
  };

  return (
    <div className="mx-auto max-w-3xl space-y-10 p-8">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">Settings</h1>
        <p className="mt-1 text-sm text-text-muted">
          Stored in <code className="font-mono text-xs">{data.paths.config}</code>.
        </p>
      </div>

      <Section title="OpenAI">
        <div className="flex items-center gap-2 text-sm">
          <span className={`h-2 w-2 rounded-full ${data.openai.configured ? 'bg-success' : 'bg-warning'}`} />
          {data.openai.configured ? 'API key found.' : 'No API key found.'}
        </div>
        {data.openai.warning && <p className="text-xs text-warning">{data.openai.warning}</p>}
        {data.openai.missingModels?.length > 0 && <p className="text-xs text-warning">Not available on this account: {data.openai.missingModels.join(', ')}</p>}
        <p className="text-xs text-text-muted">
          The key is read by the local server only — never sent to the browser. Put <code className="font-mono">OPENAI_API_KEY=sk-…</code> in <code className="font-mono">{data.paths.secrets}</code> (mode 600), or export it in the environment.
        </p>
        <div className="grid grid-cols-2 gap-3">
          <Field label="Primary model (chat, writing, investigation)" hint="Used for every conversation unless you pick another model for a message. $ = relative cost.">
            <ModelSelect value={form.ai.models.primary} onChange={(v) => set('ai', { models: { ...form.ai.models, primary: v } })} />
          </Field>
          <Field label="Fast model (classification, summaries, import triage, titles)" hint="Runs in the background a lot — pick something cheap.">
            <ModelSelect value={form.ai.models.fast} onChange={(v) => set('ai', { models: { ...form.ai.models, fast: v } })} />
          </Field>
          <Field label="Embedding model (semantic search)" hint="Changing this re-embeds the whole project on next open.">
            <ModelSelect kind="embedding" value={form.ai.models.embedding} onChange={(v) => set('ai', { models: { ...form.ai.models, embedding: v } })} />
          </Field>
          <Field label="Default reasoning effort" hint="Ignored by models without reasoning (4.1, 4o). Each chat message can override it.">
            <select className="input" value={form.ai.reasoningEffort} onChange={(e) => set('ai', { reasoningEffort: e.target.value })}>
              {['low', 'medium', 'high', 'xhigh', 'max'].map((o) => (
                <option key={o}>{o}</option>
              ))}
            </select>
          </Field>
        </div>
        <ModelListNote />
      </Section>

      <Section title="Editor">
        <div className="grid grid-cols-2 gap-3">
          <Field label="Font family">
            <input className="input" value={form.editor.fontFamily} onChange={(e) => set('editor', { fontFamily: e.target.value })} />
          </Field>
          <Field label="Font size (px)">
            <input type="number" className="input" value={form.editor.fontSize} onChange={(e) => set('editor', { fontSize: Number(e.target.value) })} />
          </Field>
          <Field label="Line height">
            <input type="number" step="0.05" className="input" value={form.editor.lineHeight} onChange={(e) => set('editor', { lineHeight: Number(e.target.value) })} />
          </Field>
          <Field label="Column width (CSS)">
            <input className="input" value={form.editor.width} onChange={(e) => set('editor', { width: e.target.value })} />
          </Field>
          <Field label="Autosave delay (ms)">
            <input type="number" className="input" value={form.editor.autosaveMs} onChange={(e) => set('editor', { autosaveMs: Number(e.target.value) })} />
          </Field>
          <label className="flex items-center gap-2 self-end text-sm">
            <input type="checkbox" checked={form.editor.spellcheck} onChange={(e) => set('editor', { spellcheck: e.target.checked })} /> Spellcheck (browser dictionary)
          </label>
        </div>
        <div className="rounded-md border border-border bg-surface-2 p-4" style={{ fontFamily: form.editor.fontFamily, fontSize: form.editor.fontSize, lineHeight: form.editor.lineHeight }}>
          The ledger was still amber when the alarm chimed for review. Commander Elara Veyne lay on her bunk for one more breath, counting kilograms.
        </div>
      </Section>

      <Section title="Theme">
        <Field label="Accent color" hint="The maroon identity color. Everything derived from it updates live.">
          <div className="flex items-center gap-3">
            <input type="color" value={form.theme.accent} onChange={(e) => set('theme', { accent: e.target.value })} className="h-8 w-12 cursor-pointer rounded border border-border bg-transparent" />
            <input className="input w-32 font-mono" value={form.theme.accent} onChange={(e) => set('theme', { accent: e.target.value })} />
            <span className="btn-primary pointer-events-none" style={{ background: form.theme.accent }}>
              Preview
            </span>
          </div>
        </Field>
      </Section>

      <Section title="System tools">
        <ToolsSection />
      </Section>

      <Section title="ChatGPT (MCP)">
        <McpSection form={form} set={(v) => set('mcp', v)} />
      </Section>

      <Section title="Files & safety">
        <div className="grid grid-cols-2 gap-3">
          <Field label="Default projects folder">
            <input className="input font-mono text-xs" value={form.projects.defaultRoot} onChange={(e) => set('projects', { defaultRoot: e.target.value })} />
          </Field>
          <Field label="Reconcile interval (seconds)" hint="How often the project folder is re-scanned for outside changes, in addition to live watching.">
            <input type="number" min={5} className="input" value={form.reconcile.intervalSeconds} onChange={(e) => set('reconcile', { intervalSeconds: Number(e.target.value) })} />
          </Field>
        </div>
        <BackupsSection form={form} set={(v) => set('backups', v as never)} />
        <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-xs">
          <dt className="text-text-muted">Essential (back these up)</dt>
          <dd className="font-mono">your project folders · {data.paths.config} · {data.paths.registry}</dd>
          <dt className="text-text-muted">Backups</dt>
          <dd className="font-mono">{data.paths.backups}</dd>
          <dt className="text-text-muted">Safe to delete (rebuilt automatically)</dt>
          <dd className="font-mono">
            {data.paths.cache} · {data.paths.logs}
          </dd>
        </dl>
      </Section>

      <div className="flex justify-end">
        <span className="mr-auto text-[11px] text-text-faint">Inkwell build {__BUILD_ID__}</span>
        <span className="text-xs text-text-faint">{save.isPending ? 'Saving…' : dirty ? 'Unsaved changes' : 'All changes saved automatically'}</span>
        <button className="btn-primary" disabled={save.isPending || !dirty} onClick={() => save.mutate(form as unknown as Record<string, unknown>)}>
          {save.isPending ? <Spinner /> : 'Save now'}
        </button>
      </div>
    </div>
  );
}

function ModelListNote() {
  const { data, refetch } = useModels();
  return (
    <p className="text-xs text-text-faint">
      {data?.live ? `${data.models.length} models available on this account.` : 'Model list unavailable (no key or offline) — type a model id.'}{' '}
      <button className="underline hover:text-text" onClick={() => void api.refreshModels().then(() => refetch())}>
        Refresh list
      </button>
    </p>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="space-y-3">
      <h2 className="border-b border-border pb-1 text-sm font-semibold uppercase tracking-wide text-text-muted">{title}</h2>
      {children}
    </section>
  );
}
