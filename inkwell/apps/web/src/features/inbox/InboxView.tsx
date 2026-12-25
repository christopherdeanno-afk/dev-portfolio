import { useMutation, useQueryClient } from '@tanstack/react-query';
import { Link, useNavigate } from '@tanstack/react-router';
import { clsx } from 'clsx';
import { Inbox, Send, Sparkles, Upload } from 'lucide-react';
import { useRef, useState, type DragEvent } from 'react';
import { api } from '@/lib/api';
import { useEditorContext } from '@/lib/editorContext';
import { fmtRelative, useProject } from '@/lib/queries';
import { useUi } from '@/lib/store';
import { Empty } from '@/components/ui';
import { StatusControl } from '@/features/bible/StatusControl';

/**
 * The messy capture area. Paste, type, or drop files. "Triage with AI" opens a
 * conversation that reads every untriaged item against the project and
 * PROPOSES where each belongs — nothing is filed until you approve.
 */
export function InboxView() {
  const { data: project } = useProject();
  const qc = useQueryClient();
  const nav = useNavigate();
  const notify = useUi((s) => s.notify);
  const setPending = useEditorContext((s) => s.setPendingPrompt);
  const [text, setText] = useState('');
  const [drag, setDrag] = useState(false);
  const fileInput = useRef<HTMLInputElement>(null);

  const items = (project?.documents ?? [])
    .filter((d) => d.type === 'inbox')
    .map((d) => ({ ...d, triage: String(d.frontMatter['triage'] ?? 'untriaged'), captured: String(d.frontMatter['captured'] ?? d.frontMatter['created'] ?? ''), source: String(d.frontMatter['source'] ?? '') }))
    .sort((a, b) => b.captured.localeCompare(a.captured));
  const untriaged = items.filter((i) => i.triage === 'untriaged' || i.triage === 'proposed');

  const capture = useMutation({
    mutationFn: (b: { title: string; body: string; source: string }) =>
      api.createFile({ dir: 'scratchpad/inbox', title: `${new Date().toISOString().slice(0, 16).replace(/[:T]/g, '-')} ${b.title}`, type: 'inbox', frontMatter: { title: b.title, captured: new Date().toISOString(), source: b.source, triage: 'untriaged', filedTo: [] }, body: b.body }),
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ['project'] });
      setText('');
    },
    onError: (e: Error) => notify('error', e.message),
  });

  const submit = () => {
    const t = text.trim();
    if (!t) return;
    const title = t.split('\n')[0]!.replace(/^#+\s*/, '').slice(0, 70) || 'Captured idea';
    capture.mutate({ title, body: t, source: 'paste' });
  };

  const onFiles = async (files: FileList | File[]) => {
    for (const f of Array.from(files)) {
      const isText = /\.(md|txt|markdown)$/i.test(f.name) || f.type.startsWith('text/');
      if (isText) {
        const body = await f.text();
        capture.mutate({ title: f.name.replace(/\.[^.]+$/, ''), body, source: 'file' });
      } else notify('warn', `${f.name}: only text files can be captured here for now; use Research for PDFs and images.`);
    }
  };

  const triage = async () => {
    if (!untriaged.length) return;
    const conv = await api.createConversation({ title: `Inbox triage ${new Date().toLocaleDateString()}` });
    const list = untriaged.map((i) => `- ${i.title} (${i.path})`).join('\n');
    setPending({
      send: true,
      text: `Triage my Inbox. For each item below, read it (read_document), decide where it belongs in THIS project, and act:
- new fact or entity → create_document in the right bible section as *provisional*, or propose_edit on the existing entry
- contradicts the manuscript or bible → tell me exactly what it contradicts, with sources; do not change anything
- duplicate of something already recorded → say so and which
- a scene/plot idea → create a note in notes/ideas (or propose adding to the outline)
- a decision I have clearly made → record_decision
- junk → say "dismiss"
Do NOT change manuscript prose or canon directly; propose. Finish with a table: item → action → destination → status (proposed/needs me/dismiss). Then, for items you filed or proposed, call update_front_matter on the inbox item setting triage: "proposed" and filedTo: [destinations].

Items:
${list}`,
    });
    void nav({ to: '/chat/$id', params: { id: conv.id }, search: {} });
  };

  return (
    <div className="mx-auto max-w-4xl p-6">
      <div className="mb-4 flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight">Inbox</h1>
          <p className="mt-1 text-sm text-text-muted">Drop anything here — road ideas, fragments, questions. Nothing here counts as canon. When you're ready, let the AI sort it against the project and approve what it proposes.</p>
        </div>
        <button className="btn-primary" disabled={!untriaged.length} onClick={() => void triage()}>
          <Sparkles size={14} /> Triage {untriaged.length ? `${untriaged.length} ` : ''}with AI
        </button>
      </div>

      <div
        className={clsx('rounded-lg border bg-surface-2 p-3 transition-colors', drag ? 'border-accent bg-accent-softer' : 'border-border')}
        onDragOver={(e: DragEvent) => (e.preventDefault(), setDrag(true))}
        onDragLeave={() => setDrag(false)}
        onDrop={(e: DragEvent) => {
          e.preventDefault();
          setDrag(false);
          void onFiles(e.dataTransfer.files);
        }}
      >
        <textarea
          className="input min-h-[96px] resize-y font-sans"
          placeholder="Type or paste an idea… first line becomes the title. Drop .md/.txt files anywhere in this box."
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) submit();
          }}
        />
        <div className="mt-2 flex items-center gap-2 text-xs text-text-faint">
          <button className="btn-ghost" onClick={() => fileInput.current?.click()}>
            <Upload size={13} /> Add files
          </button>
          <input ref={fileInput} type="file" multiple hidden onChange={(e) => e.target.files && void onFiles(e.target.files)} />
          <span className="ml-auto">
            <span className="kbd">Ctrl</span>+<span className="kbd">↵</span> to capture
          </span>
          <button className="btn-primary" disabled={!text.trim() || capture.isPending} onClick={submit}>
            <Send size={13} /> Capture
          </button>
        </div>
      </div>

      {items.length === 0 ? (
        <Empty title="Inbox is empty" icon={<Inbox size={32} />}>
          Ideas arrive when you can't type. Capture them here (or via ChatGPT with the Inkwell connector) and triage later.
        </Empty>
      ) : (
        <ul className="mt-6 divide-y divide-border rounded-md border border-border bg-surface-2">
          {items.map((i) => (
            <li key={i.id} className={clsx('flex items-center gap-3 px-3 py-2', (i.triage === 'filed' || i.triage === 'dismissed') && 'opacity-60')}>
              <Link to="/edit" search={{ path: i.path }} className="min-w-0 flex-1">
                <div className="truncate text-sm">{i.title}</div>
                <div className="text-[11px] text-text-faint">
                  {fmtRelative(i.captured)} · {i.source}
                  {Array.isArray(i.frontMatter['filedTo']) && (i.frontMatter['filedTo'] as string[]).length > 0 && <span> · → {(i.frontMatter['filedTo'] as string[]).join(', ')}</span>}
                </div>
              </Link>
              <StatusControl path={i.path} status={i.triage} kind="inbox" field="triage" />
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
