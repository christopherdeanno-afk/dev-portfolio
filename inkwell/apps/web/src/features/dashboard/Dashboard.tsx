import { Link, useNavigate } from '@tanstack/react-router';
import { clsx } from 'clsx';
import { BookMarked, BookOpen, Clock3, FileText, Layers, MessageSquare, Plus } from 'lucide-react';
import type { ReactNode } from 'react';
import { SECTIONS } from '@/app/Layout';
import { currentBook, currentManuscript, fmtRelative, fmtWords, useConversations, useProject } from '@/lib/queries';
import { useUi } from '@/lib/store';
import { ProjectManager } from '@/features/projects/ProjectManager';
import { InlineEdit } from '@/components/InlineEdit';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '@/lib/api';

const NO_RECENTS: never[] = [];

export function Dashboard() {
  const { data: project, isLoading } = useProject();
  const { data: convs } = useConversations();
  // zustand selectors must return stable references; a fresh [] per call would loop forever
  const recentsMap = useUi((s) => s.recents);
  const recents = (project ? recentsMap[project.id] : undefined) ?? NO_RECENTS;
  const nav = useNavigate();
  const qc = useQueryClient();
  const rename = useMutation({ mutationFn: api.renameProject, onSuccess: () => void qc.invalidateQueries() });

  if (isLoading) return null;
  if (!project) return <ProjectManager />;

  const book = currentBook(project);
  const ms = currentManuscript(project);
  const docsIn = (prefix: string) => project.documents.filter((d) => d.path.startsWith(prefix + '/'));
  const totalWords = ms?.wordCount ?? 0;
  const target = book?.manifest.targetWords;

  const tile = (to: string, label: string, icon: ReactNode, meta: ReactNode, search?: Record<string, string>, big = false) => (
    <Link key={to + label} to={to} search={search} className={clsx('tile min-h-28', big && 'sm:col-span-2')}>
      <span className="tile-accent" />
      <div className="flex items-center gap-2 text-text-muted">
        <span className="text-accent-text">{icon}</span>
        <span className="text-xs font-medium uppercase tracking-wide">{label}</span>
      </div>
      <div className="mt-auto">{meta}</div>
    </Link>
  );

  return (
    <div className="mx-auto max-w-6xl p-8">
      <header className="mb-8 flex flex-wrap items-end justify-between gap-4">
        <div>
          <InlineEdit value={project.manifest.title} onSave={(title) => rename.mutate({ title })} className="text-3xl font-semibold tracking-tight" inputClassName="text-2xl font-semibold" title="Click to rename the project" />
          <p className="mt-1 flex items-center gap-1 text-sm text-text-muted">
            <InlineEdit value={project.manifest.author ?? ''} placeholder="add author" onSave={(author) => rename.mutate({ author })} inputClassName="py-0.5 text-sm" title="Click to change the author" />
            <span>· {project.books.length} {project.books.length === 1 ? 'book' : 'books'} · {project.documents.length} documents</span>
          </p>
        </div>
        <div className="flex gap-2">
          <button
            className="btn-secondary"
            onClick={() => void nav({ to: '/chat', search: { new: '1' } })}
          >
            <MessageSquare size={14} /> New conversation
          </button>
          {ms && (
            <Link to="/manuscript" className="btn-primary">
              <BookOpen size={14} /> Open manuscript
            </Link>
          )}
        </div>
      </header>

      <section className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
        {tile(
          '/manuscript',
          'Manuscript',
          <BookOpen size={15} />,
          <div>
            <div className="text-lg font-semibold">{book?.manifest.title ?? '—'}</div>
            <div className="text-xs text-text-muted">
              {ms ? `${ms.manifest.name} · ${ms.chapters.length} chapters · ${fmtWords(totalWords)} words` : 'No manuscript'}
              {target && (
                <span>
                  {' '}
                  · {Math.round((totalWords / target) * 100)}% of {fmtWords(target)}
                </span>
              )}
            </div>
            {target && (
              <div className="mt-2 h-1 w-full overflow-hidden rounded bg-surface-4">
                <div className="h-full bg-accent" style={{ width: `${Math.min(100, (totalWords / target) * 100)}%` }} />
              </div>
            )}
          </div>,
          undefined,
          true,
        )}
        {tile(
          '/chat',
          'AI Chat',
          <MessageSquare size={15} />,
          <div>
            <div className="text-lg font-semibold">{convs?.conversations.filter((c) => !c.archived).length ?? 0}</div>
            <div className="text-xs text-text-muted">conversations{convs?.conversations[0]?.updated ? ` · last ${fmtRelative(convs.conversations[0].updated)}` : ''}</div>
          </div>,
        )}
        {tile(
          '/versions',
          'Versions',
          <Layers size={15} />,
          <div>
            <div className="text-lg font-semibold">{book?.manuscripts.length ?? 0}</div>
            <div className="text-xs text-text-muted">manuscript versions</div>
          </div>,
        )}
        {tile(
          '/publishing',
          'Publishing',
          <BookMarked size={15} />,
          <div>
            <div className="text-lg font-semibold">Export</div>
            <div className="text-xs text-text-muted">DOCX · EPUB · PDF</div>
          </div>,
        )}
        {SECTIONS.filter((s) => s.path !== 'books' && s.path !== 'conversations').map((s) => {
          const docs = docsIn(s.path);
          return tile(
            s.to,
            s.label,
            s.icon,
            <div>
              <div className="text-lg font-semibold">{docs.length}</div>
              <div className="text-xs text-text-muted">{docs.length === 1 ? 'entry' : 'entries'}</div>
            </div>,
          );
        })}
      </section>

      <section className="mt-10 grid grid-cols-1 gap-8 lg:grid-cols-2">
        <div>
          <h2 className="mb-3 flex items-center gap-2 text-sm font-semibold text-text-muted">
            <Clock3 size={14} /> Recent
          </h2>
          {recents.length === 0 ? (
            <p className="text-sm text-text-faint">Documents you open will appear here.</p>
          ) : (
            <ul className="divide-y divide-border rounded-md border border-border bg-surface-2">
              {recents.slice(0, 8).map((r) => (
                <li key={r.path}>
                  <Link to="/edit" search={{ path: r.path }} className="flex items-center gap-3 px-3 py-2 text-sm hover:bg-surface-3">
                    <FileText size={14} className="text-text-faint" />
                    <span className="flex-1 truncate">{r.title}</span>
                    <span className="text-xs text-text-faint">{fmtRelative(new Date(r.at).toISOString())}</span>
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </div>
        <div>
          <h2 className="mb-3 flex items-center gap-2 text-sm font-semibold text-text-muted">
            <BookOpen size={14} /> Chapters · {ms?.manifest.name}
          </h2>
          {ms && ms.chapters.length > 0 ? (
            <ul className="divide-y divide-border rounded-md border border-border bg-surface-2">
              {ms.chapters.map((c) => (
                <li key={c.id}>
                  <Link to="/edit" search={{ path: c.path }} className="flex items-center gap-3 px-3 py-2 text-sm hover:bg-surface-3">
                    <span className="w-6 text-right font-mono text-xs text-text-faint">{c.number ?? '–'}</span>
                    <span className="flex-1 truncate">{c.title}</span>
                    <span className="text-xs text-text-faint">{fmtWords(c.wordCount)}</span>
                  </Link>
                </li>
              ))}
            </ul>
          ) : (
            <div className="rounded-md border border-dashed border-border p-6 text-center text-sm text-text-muted">
              No chapters yet.{' '}
              <Link to="/manuscript" className="text-accent-text underline">
                <Plus size={12} className="inline" /> Create the first chapter
              </Link>
            </div>
          )}
        </div>
      </section>
    </div>
  );
}
