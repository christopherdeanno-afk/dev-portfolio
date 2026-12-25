import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from '@tanstack/react-router';
import { ChevronDown, FolderOpen, FolderPlus, Import, LayoutGrid, Pencil, Settings, X, Clock } from 'lucide-react';
import { useState } from 'react';
import { api } from '@/lib/api';
import { useProject, useProjects } from '@/lib/queries';
import { useUi } from '@/lib/store';
import { Menu, MenuItem } from '@/components/ui';
import { NewProjectDialog, OpenProjectDialog, RenameProjectDialog } from '@/features/projects/dialogs';

export function ProjectsMenu() {
  const { data: project } = useProject();
  const { data: registry } = useProjects();
  const nav = useNavigate();
  const qc = useQueryClient();
  const resetUi = useUi((s) => s.resetProjectUi);
  const notify = useUi((s) => s.notify);
  const [dialog, setDialog] = useState<'new' | 'open' | 'rename' | null>(null);

  const open = useMutation({
    mutationFn: (id: string) => api.openProject({ id }),
    onSuccess: async () => {
      resetUi();
      await qc.invalidateQueries();
      void nav({ to: '/' });
    },
    onError: (e: Error) => notify('error', e.message),
  });
  const close = useMutation({
    mutationFn: api.closeProject,
    onSuccess: async () => {
      resetUi();
      await qc.invalidateQueries();
      void nav({ to: '/projects' });
    },
  });

  const recents = (registry?.projects ?? []).filter((p) => p.id !== project?.id).slice(0, 6);

  return (
    <>
      <Menu
        trigger={(o) => (
          <button className={`btn-ghost gap-1 px-2 ${o ? 'bg-surface-3 text-text' : ''}`}>
            <span className="font-semibold tracking-tight">Projects</span>
            <ChevronDown size={14} />
          </button>
        )}
      >
        {(closeMenu) => (
          <>
            <MenuItem icon={<FolderPlus size={14} />} onClick={() => (closeMenu(), setDialog('new'))}>
              New Project…
            </MenuItem>
            <MenuItem icon={<FolderOpen size={14} />} onClick={() => (closeMenu(), setDialog('open'))}>
              Open Project…
            </MenuItem>
            {recents.length > 0 && (
              <>
                <div className="menu-sep" />
                <div className="px-2.5 pb-1 pt-1.5 text-[11px] font-medium uppercase tracking-wide text-text-faint">Recent</div>
                {recents.map((p) => (
                  <MenuItem key={p.id} icon={<Clock size={14} />} disabled={!p.available} onClick={() => (closeMenu(), open.mutate(p.id))}>
                    <span className="truncate">{p.title}</span>
                    {!p.available && <span className="ml-2 text-xs text-warning">missing</span>}
                  </MenuItem>
                ))}
              </>
            )}
            <div className="menu-sep" />
            <MenuItem icon={<Pencil size={14} />} disabled={!project} onClick={() => (closeMenu(), setDialog('rename'))}>
              Rename Project…
            </MenuItem>
            <MenuItem icon={<Import size={14} />} onClick={() => (closeMenu(), void nav({ to: '/import' }))}>
              Import Project…
            </MenuItem>
            <MenuItem icon={<Import size={14} />} disabled={!project} onClick={() => (closeMenu(), void nav({ to: '/import-files' }))}>
              Import Files Into Project…
            </MenuItem>
            <div className="menu-sep" />
            <MenuItem icon={<LayoutGrid size={14} />} onClick={() => (closeMenu(), void nav({ to: '/projects' }))}>
              Project Manager
            </MenuItem>
            <MenuItem icon={<Settings size={14} />} onClick={() => (closeMenu(), void nav({ to: '/settings' }))}>
              Settings
            </MenuItem>
            <div className="menu-sep" />
            <MenuItem icon={<X size={14} />} disabled={!project} onClick={() => (closeMenu(), close.mutate())}>
              Close Project
            </MenuItem>
          </>
        )}
      </Menu>
      <NewProjectDialog open={dialog === 'new'} onClose={() => setDialog(null)} />
      <OpenProjectDialog open={dialog === 'open'} onClose={() => setDialog(null)} />
      <RenameProjectDialog open={dialog === 'rename'} onClose={() => setDialog(null)} />
    </>
  );
}
