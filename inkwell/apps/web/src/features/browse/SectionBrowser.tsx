import { useMutation, useQueryClient } from '@tanstack/react-query';
import { Link, useNavigate } from '@tanstack/react-router';
import { clsx } from 'clsx';
import { File, FileText, Folder, FolderPlus, MoreHorizontal, Pencil, Plus, Trash2, ArrowRightLeft } from 'lucide-react';
import { useState, type DragEvent } from 'react';
import { prettify } from '@/app/Breadcrumbs';
import { api, type TreeEntry } from '@/lib/api';
import { fmtWords, TYPE_LABEL, useTree } from '@/lib/queries';
import { useUi } from '@/lib/store';
import { Dialog, Empty, Field, Menu, MenuItem, Spinner, TierBadge, useConfirm } from '@/components/ui';

const DOC_TYPES_BY_SECTION: Record<string, string[]> = {
  'bible/characters': ['character'],
  'bible/locations': ['location'],
  'bible/technology': ['technology'],
  'bible/world': ['world'],
  'bible/factions': ['faction'],
  timeline: ['event'],
  decisions: ['decision'],
  notes: ['note'],
  research: ['research'],
  scratchpad: ['scratch'],
  'scratchpad/inbox': ['inbox'],
};

/** Generic browser for any project directory: real files, real folders, real moves. */
export function SectionBrowser({ path }: { path: string }) {
  const { data, isLoading } = useTree(path);
  const qc = useQueryClient();
  const nav = useNavigate();
  const notify = useUi((s) => s.notify);
  const closeTab = useUi((s) => s.closeTab);
  const { confirm, el } = useConfirm();
  const [creating, setCreating] = useState<'document' | 'folder' | null>(null);
  const [renaming, setRenaming] = useState<TreeEntry | null>(null);
  const [dragOver, setDragOver] = useState<string | null>(null);

  const invalidate = () => {
    void qc.invalidateQueries({ queryKey: ['tree'] });
    void qc.invalidateQueries({ queryKey: ['project'] });
  };
  const create = useMutation({
    mutationFn: (b: { title: string; kind: 'document' | 'folder' }) => api.createFile({ dir: path, title: b.title, kind: b.kind }),
    onSuccess: (r, v) => {
      invalidate();
      setCreating(null);
      if (v.kind === 'document') void nav({ to: '/edit', search: { path: r.path } });
    },
    onError: (e: Error) => notify('error', e.message),
  });
  const move = useMutation({
    mutationFn: ({ from, to }: { from: string; to: string }) => api.moveFile(from, to),
    onSuccess: (_r, v) => {
      invalidate();
      closeTab(v.from);
      setRenaming(null);
    },
    onError: (e: Error) => notify('error', e.message),
  });
  const trash = useMutation({
    mutationFn: (p: string) => api.trashFile(p),
    onSuccess: (_r, p) => {
      invalidate();
      closeTab(p);
      notify('info', 'Moved to trash. Recover any time from Trash.');
    },
    onError: (e: Error) => notify('error', e.message),
  });

  const sectionKey = Object.keys(DOC_TYPES_BY_SECTION).find((k) => path === k || path.startsWith(k + '/'));
  const label = path ? prettify(path.split('/').pop()!) : 'All files';

  const onDrop = (e: DragEvent, targetDir: string) => {
    e.preventDefault();
    setDragOver(null);
    const from = e.dataTransfer.getData('text/inkwell-path');
    if (!from) return;
    const name = from.split('/').pop()!;
    const to = targetDir ? `${targetDir}/${name}` : name;
    if (to === from || to.startsWith(from + '/')) return;
    move.mutate({ from, to });
  };

  return (
    <div className="mx-auto max-w-5xl p-6">
      <div className="mb-4 flex items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold">{label}</h1>
          <div className="font-mono text-xs text-text-faint">{path || '/'}</div>
        </div>
        <div className="flex gap-2">
          <button className="btn-secondary" onClick={() => setCreating('folder')}>
            <FolderPlus size={14} /> Folder
          </button>
          <button className="btn-primary" onClick={() => setCreating('document')}>
            <Plus size={14} /> New {sectionKey ? TYPE_LABEL[DOC_TYPES_BY_SECTION[sectionKey]![0]!]?.toLowerCase() : 'document'}
          </button>
        </div>
      </div>

      {isLoading ? (
        <Spinner />
      ) : !data || data.entries.length === 0 ? (
        <Empty title="Nothing here yet" icon={<Folder size={36} />}>
          Create a document or folder, or drop files into this directory in your file manager — Inkwell will pick them up.
        </Empty>
      ) : (
        <ul
          className={clsx('divide-y divide-border rounded-md border border-border bg-surface-2', dragOver === '' && 'ring-2 ring-accent-ring')}
          onDragOver={(e) => (e.preventDefault(), setDragOver(''))}
          onDragLeave={() => setDragOver(null)}
          onDrop={(e) => onDrop(e, path)}
        >
          {[...data.entries]
            .sort((a, b) => (a.kind === b.kind ? 0 : a.kind === 'dir' ? -1 : 1))
            .map((e) => (
              <li
                key={e.path}
                draggable
                onDragStart={(ev) => ev.dataTransfer.setData('text/inkwell-path', e.path)}
                onDragOver={(ev) => e.kind === 'dir' && (ev.preventDefault(), ev.stopPropagation(), setDragOver(e.path))}
                onDrop={(ev) => e.kind === 'dir' && (ev.stopPropagation(), onDrop(ev, e.path))}
                className={clsx('group flex items-center gap-3 px-3 py-2 text-sm hover:bg-surface-3', dragOver === e.path && 'bg-accent-softer')}
              >
                {e.kind === 'dir' ? (
                  <Link to="/browse/$" params={{ _splat: e.path }} className="flex flex-1 items-center gap-3">
                    <Folder size={16} className="text-accent-text" />
                    <span className="flex-1 truncate">{prettify(e.name)}</span>
                  </Link>
                ) : e.doc ? (
                  <Link to="/edit" search={{ path: e.path }} className="flex flex-1 items-center gap-3">
                    <FileText size={16} className="text-text-muted" />
                    <span className="flex-1 truncate">{e.doc.title}</span>
                    {e.doc.status && <span className="text-xs text-text-faint">{e.doc.status}</span>}
                    <TierBadge tier={e.doc.tier} />
                    <span className="w-14 text-right text-xs text-text-faint">{fmtWords(e.doc.wordCount)}</span>
                  </Link>
                ) : (
                  <div className="flex flex-1 items-center gap-3 text-text-muted">
                    <File size={16} />
                    <span className="flex-1 truncate">{e.name}</span>
                    <span className="text-xs text-text-faint">{(e.size / 1024).toFixed(0)} KB</span>
                  </div>
                )}
                <Menu
                  align="right"
                  trigger={() => (
                    <button className="btn-ghost p-1 opacity-0 group-hover:opacity-100">
                      <MoreHorizontal size={14} />
                    </button>
                  )}
                >
                  {(close) => (
                    <>
                      <MenuItem icon={<Pencil size={14} />} onClick={() => (close(), setRenaming(e))}>
                        Rename / move…
                      </MenuItem>
                      <div className="menu-sep" />
                      <MenuItem
                        icon={<Trash2 size={14} />}
                        onClick={async () => {
                          close();
                          if (await confirm(`Move “${e.doc?.title ?? e.name}” to trash?`, 'Recoverable from Trash. Its history stays in the project.', true)) trash.mutate(e.path);
                        }}
                      >
                        Move to trash
                      </MenuItem>
                    </>
                  )}
                </Menu>
              </li>
            ))}
        </ul>
      )}

      <Dialog open={creating !== null} onClose={() => setCreating(null)} title={creating === 'folder' ? 'New folder' : 'New document'} width="max-w-md">
        <form
          className="space-y-3"
          onSubmit={(e) => {
            e.preventDefault();
            const t = (new FormData(e.currentTarget).get('title') as string).trim();
            if (t) create.mutate({ title: t, kind: creating! });
          }}
        >
          <Field label={creating === 'folder' ? 'Folder name' : 'Title'}>
            <input name="title" className="input" autoFocus />
          </Field>
          <div className="flex justify-end gap-2">
            <button type="button" className="btn-secondary" onClick={() => setCreating(null)}>
              Cancel
            </button>
            <button className="btn-primary" disabled={create.isPending}>
              Create
            </button>
          </div>
        </form>
      </Dialog>

      <Dialog open={!!renaming} onClose={() => setRenaming(null)} title="Rename or move" width="max-w-md">
        {renaming && (
          <form
            className="space-y-3"
            onSubmit={(e) => {
              e.preventDefault();
              const to = (new FormData(e.currentTarget).get('to') as string).trim();
              if (to && to !== renaming.path) move.mutate({ from: renaming.path, to });
            }}
          >
            <Field label="New path (relative to the project)" hint="Renaming keeps the document's id, so references and history follow it.">
              <input name="to" className="input font-mono text-xs" defaultValue={renaming.path} autoFocus />
            </Field>
            <div className="flex justify-end gap-2">
              <button type="button" className="btn-secondary" onClick={() => setRenaming(null)}>
                Cancel
              </button>
              <button className="btn-primary" disabled={move.isPending}>
                <ArrowRightLeft size={14} /> Apply
              </button>
            </div>
          </form>
        )}
      </Dialog>
      {el}
    </div>
  );
}
