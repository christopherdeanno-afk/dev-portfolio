import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from '@tanstack/react-router';
import { ArrowUp, BookOpen, Folder } from 'lucide-react';
import { useEffect, useState } from 'react';
import { api } from '@/lib/api';
import { useConfig, useProject } from '@/lib/queries';
import { useUi } from '@/lib/store';
import { Dialog, Field, Spinner } from '@/components/ui';

/** Server-side directory browser (directories only). */
export function DirPicker({ value, onChange }: { value: string | undefined; onChange: (p: string, isProject: boolean) => void }) {
  const [cur, setCur] = useState<string | undefined>(value);
  const { data, isLoading, error } = useQuery({ queryKey: ['dirs', cur], queryFn: () => api.dirs(cur) });
  useEffect(() => {
    if (data) onChange(data.path, data.isProject);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [data?.path]);
  return (
    <div className="rounded-md border border-border bg-surface">
      <div className="flex items-center gap-2 border-b border-border px-2 py-1.5 text-xs">
        <button className="btn-ghost p-1" disabled={!data?.parent} onClick={() => data?.parent && setCur(data.parent)} title="Up">
          <ArrowUp size={14} />
        </button>
        <span className="truncate font-mono text-text-muted">{data?.path ?? cur ?? '…'}</span>
        {data?.isProject && <span className="badge ml-auto bg-accent-soft text-accent-text">Inkwell project</span>}
      </div>
      <div className="max-h-56 overflow-auto p-1">
        {isLoading && (
          <div className="p-3">
            <Spinner />
          </div>
        )}
        {error && <div className="p-3 text-xs text-danger">{(error as Error).message}</div>}
        {data?.dirs.map((d) => (
          <button key={d.path} className="menu-item" onDoubleClick={() => setCur(d.path)} onClick={() => setCur(d.path)}>
            {d.isProject ? <BookOpen size={14} className="text-accent-text" /> : <Folder size={14} className="text-text-faint" />}
            <span className="truncate">{d.name}</span>
          </button>
        ))}
        {data && data.dirs.length === 0 && <div className="p-3 text-xs text-text-faint">No subdirectories</div>}
      </div>
    </div>
  );
}

export function NewProjectDialog({ open, onClose }: { open: boolean; onClose: () => void }) {
  const { data: cfg } = useConfig();
  const [title, setTitle] = useState('');
  const [author, setAuthor] = useState('');
  const [book, setBook] = useState('');
  const [location, setLocation] = useState<string | undefined>(undefined);
  const [showPicker, setShowPicker] = useState(false);
  const qc = useQueryClient();
  const nav = useNavigate();
  const notify = useUi((s) => s.notify);
  const resetUi = useUi((s) => s.resetProjectUi);
  useEffect(() => {
    if (open) {
      setTitle('');
      setBook('');
      setShowPicker(false);
      setLocation(cfg?.config.projects.defaultRoot);
    }
  }, [open, cfg]);
  const create = useMutation({
    mutationFn: () => api.createProject({ title: title.trim(), ...(author.trim() ? { author: author.trim() } : {}), ...(location ? { location } : {}), ...(book.trim() ? { firstBookTitle: book.trim() } : {}) }),
    onSuccess: async () => {
      resetUi();
      await qc.invalidateQueries();
      onClose();
      void nav({ to: '/' });
    },
    onError: (e: Error) => notify('error', e.message),
  });
  const loc = location ?? cfg?.config.projects.defaultRoot ?? '~/Documents/Novels';
  return (
    <Dialog open={open} onClose={onClose} title="New Project">
      <form
        className="space-y-4"
        onSubmit={(e) => {
          e.preventDefault();
          if (title.trim()) create.mutate();
        }}
      >
        <Field label="Project title" hint="A project is a world: it can hold several books that share a story bible.">
          <input className="input" autoFocus value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Uranus System" />
        </Field>
        <div className="grid grid-cols-2 gap-3">
          <Field label="Author / pen name">
            <input className="input" value={author} onChange={(e) => setAuthor(e.target.value)} />
          </Field>
          <Field label="First book title" hint="Defaults to the project title.">
            <input className="input" value={book} onChange={(e) => setBook(e.target.value)} placeholder="The Amber Ledger" />
          </Field>
        </div>
        <Field label="Location">
          <div className="flex items-center gap-2">
            <code className="flex-1 truncate rounded bg-surface px-2 py-1.5 text-xs text-text-muted">
              {loc}/{title.trim() || '<title>'}
            </code>
            <button type="button" className="btn-secondary" onClick={() => setShowPicker((v) => !v)}>
              Change…
            </button>
          </div>
        </Field>
        {showPicker && <DirPicker value={loc} onChange={(p) => setLocation(p)} />}
        <div className="flex justify-end gap-2 pt-2">
          <button type="button" className="btn-secondary" onClick={onClose}>
            Cancel
          </button>
          <button type="submit" className="btn-primary" disabled={!title.trim() || create.isPending}>
            {create.isPending ? <Spinner /> : 'Create project'}
          </button>
        </div>
      </form>
    </Dialog>
  );
}

export function OpenProjectDialog({ open, onClose, relocateId }: { open: boolean; onClose: () => void; relocateId?: string }) {
  const [sel, setSel] = useState<{ path: string; isProject: boolean } | null>(null);
  const qc = useQueryClient();
  const nav = useNavigate();
  const notify = useUi((s) => s.notify);
  const resetUi = useUi((s) => s.resetProjectUi);
  const { data: cfg } = useConfig();
  const openMut = useMutation({
    mutationFn: async () => {
      if (!sel) return;
      if (relocateId) await api.relocateProject(relocateId, sel.path);
      await api.openProject({ path: sel.path });
    },
    onSuccess: async () => {
      resetUi();
      await qc.invalidateQueries();
      onClose();
      void nav({ to: '/' });
    },
    onError: (e: Error) => notify('error', e.message),
  });
  return (
    <Dialog open={open} onClose={onClose} title={relocateId ? 'Locate moved project' : 'Open Project'}>
      <p className="mb-3 text-xs text-text-muted">
        Choose a directory that is already an Inkwell project. To bring in material from elsewhere, use <em>Import Project</em> instead.
      </p>
      <DirPicker value={cfg?.config.projects.defaultRoot} onChange={(path, isProject) => setSel({ path, isProject })} />
      <div className="mt-4 flex justify-end gap-2">
        <button className="btn-secondary" onClick={onClose}>
          Cancel
        </button>
        <button className="btn-primary" disabled={!sel?.isProject || openMut.isPending} onClick={() => openMut.mutate()}>
          {openMut.isPending ? <Spinner /> : relocateId ? 'Reconnect & open' : 'Open'}
        </button>
      </div>
    </Dialog>
  );
}


/** Rename the open project and/or change the author. The folder on disk keeps its name. */
export function RenameProjectDialog({ open, onClose }: { open: boolean; onClose: () => void }) {
  const { data: project } = useProject();
  const qc = useQueryClient();
  const notify = useUi((s) => s.notify);
  const m = useMutation({
    mutationFn: api.renameProject,
    onSuccess: () => {
      void qc.invalidateQueries();
      onClose();
    },
    onError: (e: Error) => notify('error', e.message),
  });
  if (!project) return null;
  return (
    <Dialog open={open} onClose={onClose} title="Rename project" width="max-w-md">
      <form
        className="space-y-3"
        onSubmit={(e) => {
          e.preventDefault();
          const fd = new FormData(e.currentTarget);
          m.mutate({ title: (fd.get('title') as string).trim(), author: (fd.get('author') as string).trim() });
        }}
      >
        <Field label="Project title" hint={`The folder stays ${project.root.split('/').pop()} — only the name shown in Inkwell changes.`}>
          <input name="title" className="input" defaultValue={project.manifest.title} autoFocus required />
        </Field>
        <Field label="Author">
          <input name="author" className="input" defaultValue={project.manifest.author ?? ''} />
        </Field>
        <div className="flex justify-end gap-2">
          <button type="button" className="btn-secondary" onClick={onClose}>
            Cancel
          </button>
          <button className="btn-primary" disabled={m.isPending}>
            Rename
          </button>
        </div>
      </form>
    </Dialog>
  );
}
