import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from '@tanstack/react-router';
import { BookOpen, FolderOpen, FolderPlus, MapPin, Trash2 } from 'lucide-react';
import { useState } from 'react';
import { api } from '@/lib/api';
import { fmtRelative, fmtWords, useProjects } from '@/lib/queries';
import { useUi } from '@/lib/store';
import { Empty, useConfirm } from '@/components/ui';
import { NewProjectDialog, OpenProjectDialog } from './dialogs';

export function ProjectManager() {
  const { data } = useProjects();
  const qc = useQueryClient();
  const nav = useNavigate();
  const notify = useUi((s) => s.notify);
  const resetUi = useUi((s) => s.resetProjectUi);
  const [dialog, setDialog] = useState<'new' | 'open' | { relocate: string } | null>(null);
  const { confirm, el } = useConfirm();

  const open = useMutation({
    mutationFn: (id: string) => api.openProject({ id }),
    onSuccess: async () => {
      resetUi();
      await qc.invalidateQueries();
      void nav({ to: '/' });
    },
    onError: (e: Error) => notify('error', e.message),
  });
  const forget = useMutation({
    mutationFn: (id: string) => api.forgetProject(id),
    onSuccess: () => void qc.invalidateQueries({ queryKey: ['projects'] }),
  });

  const projects = data?.projects ?? [];
  return (
    <div className="mx-auto max-w-5xl p-8">
      <div className="mb-6 flex items-end justify-between">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight">Projects</h1>
          <p className="mt-1 text-sm text-text-muted">Each project is a folder of plain files. Only the open project is visible to the AI.</p>
        </div>
        <div className="flex gap-2">
          <button className="btn-secondary" onClick={() => setDialog('open')}>
            <FolderOpen size={14} /> Open…
          </button>
          <button className="btn-secondary" onClick={() => void nav({ to: '/import' })}>
            Import…
          </button>
          <button className="btn-primary" onClick={() => setDialog('new')}>
            <FolderPlus size={14} /> New project
          </button>
        </div>
      </div>

      {projects.length === 0 ? (
        <Empty title="No projects yet" icon={<BookOpen size={40} />}>
          Create a new project, or open an existing Inkwell project folder.
        </Empty>
      ) : (
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {projects.map((p) => (
            <div key={p.id} className="tile group min-h-36" data-active={data?.current === p.id}>
              <span className="tile-accent" />
              <button className="flex flex-1 flex-col text-left" disabled={!p.available} onClick={() => open.mutate(p.id)}>
                <div className="flex items-start gap-3">
                  <div className="flex h-12 w-9 shrink-0 items-center justify-center rounded-sm bg-gradient-to-br from-surface-4 to-surface-3 shadow-inner">
                    <BookOpen size={16} className="text-accent-text" />
                  </div>
                  <div className="min-w-0 flex-1">
                    <div className="truncate text-base font-semibold">{p.title}</div>
                    {p.author && <div className="truncate text-xs text-text-muted">{p.author}</div>}
                  </div>
                </div>
                <div className="mt-auto flex items-center gap-3 pt-3 text-xs text-text-muted">
                  {p.wordCount !== undefined && <span>{fmtWords(p.wordCount)} words</span>}
                  {p.lastOpened && <span>opened {fmtRelative(p.lastOpened)}</span>}
                  {data?.current === p.id && <span className="badge bg-accent-soft text-accent-text">open</span>}
                  {!p.available && <span className="badge bg-warning/15 text-warning">missing</span>}
                </div>
                <div className="mt-1 truncate font-mono text-[11px] text-text-faint">{p.path}</div>
              </button>
              <div className="absolute right-2 top-2 hidden gap-1 group-hover:flex">
                {!p.available && (
                  <button className="btn-ghost p-1" title="Locate moved project" onClick={() => setDialog({ relocate: p.id })}>
                    <MapPin size={14} />
                  </button>
                )}
                <button
                  className="btn-ghost p-1"
                  title="Forget (files are not deleted)"
                  onClick={async () => {
                    if (await confirm('Forget this project?', 'It is removed from the list only. The project folder and all files stay exactly where they are.')) forget.mutate(p.id);
                  }}
                >
                  <Trash2 size={14} />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
      <NewProjectDialog open={dialog === 'new'} onClose={() => setDialog(null)} />
      <OpenProjectDialog open={dialog === 'open' || (typeof dialog === 'object' && dialog !== null)} onClose={() => setDialog(null)} relocateId={typeof dialog === 'object' && dialog ? dialog.relocate : undefined} />
      {el}
    </div>
  );
}
