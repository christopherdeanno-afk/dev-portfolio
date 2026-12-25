import { useMutation, useQueryClient } from '@tanstack/react-query';
import { Link, useNavigate } from '@tanstack/react-router';
import { clsx } from 'clsx';
import { BookOpen, GripVertical, Layers, Plus, Pencil } from 'lucide-react';
import { useEffect, useState } from 'react';
import { api, type BookSummary } from '@/lib/api';
import { currentBook, fmtWords, useProject } from '@/lib/queries';
import { useUi } from '@/lib/store';
import { Dialog, Empty, Field, Spinner } from '@/components/ui';
import { InlineEdit } from '@/components/InlineEdit';

/** Chapters of the current manuscript version: order, status, word counts, create, drag to reorder. */
export function ManuscriptView() {
  const { data: project } = useProject();
  const qc = useQueryClient();
  const nav = useNavigate();
  const notify = useUi((s) => s.notify);
  const [bookId, setBookId] = useState<string | undefined>(undefined);
  const [creating, setCreating] = useState(false);
  const [order, setOrder] = useState<string[] | null>(null);
  const [drag, setDrag] = useState<string | null>(null);

  const book: BookSummary | undefined = project?.books.find((b) => b.manifest.id === (bookId ?? project.manifest.currentBook)) ?? currentBook(project);
  const ms = book?.manuscripts.find((m) => m.isCurrent) ?? book?.manuscripts[0];
  useEffect(() => setOrder(null), [ms?.manifest.chapters.join(',')]); // eslint-disable-line react-hooks/exhaustive-deps

  const create = useMutation({
    mutationFn: (b: { title: string; number?: number }) => api.createChapter({ manuscriptPath: ms!.path, ...b }),
    onSuccess: (r) => {
      void qc.invalidateQueries({ queryKey: ['project'] });
      setCreating(false);
      void nav({ to: '/edit', search: { path: r.path } });
    },
    onError: (e: Error) => notify('error', e.message),
  });
  const reorder = useMutation({
    mutationFn: (ids: string[]) => api.reorderChapters(ms!.path, ids),
    onSuccess: () => void qc.invalidateQueries({ queryKey: ['project'] }),
    onError: (e: Error) => notify('error', e.message),
  });
  const renameBook = useMutation({ mutationFn: api.renameBook, onSuccess: () => void qc.invalidateQueries() });
  const createBook = useMutation({
    mutationFn: (title: string) => api.createBook(title, true),
    onSuccess: () => void qc.invalidateQueries({ queryKey: ['project'] }),
  });

  if (!project) return null;
  if (!book || !ms) {
    return (
      <Empty title="No book yet" icon={<BookOpen size={36} />}>
        <button className="btn-primary mt-2" onClick={() => createBook.mutate(project.manifest.title)}>
          Create the first book
        </button>
      </Empty>
    );
  }

  const chapters = order ? order.map((id) => ms.chapters.find((c) => c.id === id)!).filter(Boolean) : ms.chapters;
  const nextNumber = (chapters.filter((c) => c.number !== null).map((c) => c.number!).sort((a, b) => b - a)[0] ?? 0) + 1;

  return (
    <div className="mx-auto max-w-4xl p-6">
      <div className="mb-6 flex flex-wrap items-end justify-between gap-3">
        <div>
          {project.books.length > 1 ? (
            <div className="mb-1 flex items-center gap-2">
              <select className="input w-auto text-lg font-semibold" value={book.manifest.id} onChange={(e) => setBookId(e.target.value)}>
                {project.books.map((b) => (
                  <option key={b.manifest.id} value={b.manifest.id}>
                    {b.manifest.title}
                  </option>
                ))}
              </select>
              <button className="btn-ghost p-1" title="Rename this book" onClick={() => { const t = prompt('Book title', book.manifest.title); if (t?.trim()) renameBook.mutate({ bookPath: book.path, title: t.trim() }); }}>
                <Pencil size={14} />
              </button>
            </div>
          ) : (
            <InlineEdit value={book.manifest.title} onSave={(title) => renameBook.mutate({ bookPath: book.path, title })} className="text-2xl font-semibold tracking-tight" inputClassName="text-xl font-semibold" title="Click to rename the book" />
          )}
          <div className="flex items-center gap-2 text-sm text-text-muted">
            <Layers size={14} />
            <span>{ms.manifest.name}</span>
            <span className="badge bg-accent-soft text-accent-text">current version</span>
            <span>· {ms.chapters.length} chapters · {fmtWords(ms.wordCount)} words</span>
            <Link to="/versions" className="text-accent-text hover:underline">
              versions
            </Link>
          </div>
        </div>
        <button className="btn-primary" onClick={() => setCreating(true)}>
          <Plus size={14} /> New chapter
        </button>
      </div>

      {chapters.length === 0 ? (
        <Empty title="No chapters yet">Create the first chapter, or drop Markdown files into <code className="font-mono text-xs">{ms.path}</code>.</Empty>
      ) : (
        <ol className="divide-y divide-border rounded-md border border-border bg-surface-2">
          {chapters.map((c, i) => (
            <li
              key={c.id}
              draggable
              onDragStart={() => setDrag(c.id)}
              onDragOver={(e) => {
                e.preventDefault();
                if (!drag || drag === c.id) return;
                const ids = (order ?? ms.chapters.map((x) => x.id)).filter((x) => x !== drag);
                ids.splice(i, 0, drag);
                setOrder(ids);
              }}
              onDragEnd={() => {
                if (order) reorder.mutate(order);
                setDrag(null);
              }}
              className={clsx('group flex items-center gap-3 px-3 py-2.5 hover:bg-surface-3', drag === c.id && 'opacity-50')}
            >
              <GripVertical size={14} className="cursor-grab text-text-faint opacity-0 group-hover:opacity-100" />
              <span className="w-8 text-right font-mono text-xs text-text-faint">{c.number ?? '—'}</span>
              <Link to="/edit" search={{ path: c.path }} className="flex-1 truncate text-sm">
                {c.title}
              </Link>
              <span className={clsx('badge', c.status === 'final' ? 'bg-success/15 text-success' : c.status === 'revised' ? 'bg-info/15 text-info' : 'bg-surface-3 text-text-muted')}>{c.status}</span>
              <span className="w-16 text-right text-xs text-text-faint">{fmtWords(c.wordCount)}</span>
            </li>
          ))}
        </ol>
      )}

      <Dialog open={creating} onClose={() => setCreating(false)} title="New chapter" width="max-w-md">
        <form
          className="space-y-3"
          onSubmit={(e) => {
            e.preventDefault();
            const fd = new FormData(e.currentTarget);
            const title = (fd.get('title') as string).trim();
            const num = fd.get('number') as string;
            if (title) create.mutate({ title, ...(num ? { number: Number(num) } : {}) });
          }}
        >
          <Field label="Title">
            <input name="title" className="input" autoFocus placeholder="Ledger Amber" />
          </Field>
          <Field label="Chapter number" hint="Leave empty for a prologue, interlude or epilogue.">
            <input name="number" type="number" min={0} className="input w-32" defaultValue={nextNumber} />
          </Field>
          <div className="flex justify-end gap-2">
            <button type="button" className="btn-secondary" onClick={() => setCreating(false)}>
              Cancel
            </button>
            <button className="btn-primary" disabled={create.isPending}>
              {create.isPending ? <Spinner /> : 'Create & open'}
            </button>
          </div>
        </form>
      </Dialog>
    </div>
  );
}
