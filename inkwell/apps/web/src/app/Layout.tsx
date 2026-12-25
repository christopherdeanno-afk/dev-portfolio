import { Link, Outlet, useRouterState } from '@tanstack/react-router';
import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { clsx } from 'clsx';
import {
  BookText,
  Clock3,
  FolderTree,
  History,
  LayoutDashboard,
  Layers,
  MessageSquare,
  PanelLeft,
  Search,
  Settings,
  Trash2,
  Users,
  Globe2,
  Cpu,
  MapPin,
  Lightbulb,
  Inbox,
  StickyNote,
  FlaskConical,
  X,
  BookMarked,
  ChevronDown,
  ListTree,
  FileDiff,
} from 'lucide-react';
import type { ReactNode } from 'react';
import { useAppEvents } from '@/lib/events';
import { currentBook, useProject } from '@/lib/queries';
import { useUi } from '@/lib/store';
import { ProjectsMenu } from './ProjectsMenu';
import { Breadcrumbs } from './Breadcrumbs';
import { IndexStatus } from './IndexStatus';
import { CommandPalette } from './CommandPalette';
import { useEffect } from 'react';
import { useNavigate } from '@tanstack/react-router';

export const SECTIONS: { path: string; label: string; icon: ReactNode; to: string }[] = [
  { path: 'books', label: 'Manuscript', icon: <BookText size={15} />, to: '/manuscript' },
  { path: 'bible/characters', label: 'Characters', icon: <Users size={15} />, to: '/characters' },
  { path: 'bible/world', label: 'World', icon: <Globe2 size={15} />, to: '/browse/bible/world' },
  { path: 'bible/locations', label: 'Locations', icon: <MapPin size={15} />, to: '/locations' },
  { path: 'bible/technology', label: 'Technology', icon: <Cpu size={15} />, to: '/technology' },
  { path: 'timeline', label: 'Timeline', icon: <Clock3 size={15} />, to: '/timeline' },
  { path: 'decisions', label: 'Decisions', icon: <Lightbulb size={15} />, to: '/decisions' },
  { path: 'outlines', label: 'Outlines', icon: <ListTree size={15} />, to: '/browse/outlines' },
  { path: 'notes', label: 'Notes', icon: <StickyNote size={15} />, to: '/browse/notes' },
  { path: 'research', label: 'Research', icon: <FlaskConical size={15} />, to: '/browse/research' },
  { path: 'scratchpad/inbox', label: 'Inbox', icon: <Inbox size={15} />, to: '/inbox' },
  { path: 'conversations', label: 'AI Chat', icon: <MessageSquare size={15} />, to: '/chat' },
];

export function Layout() {
  useAppEvents();
  const { data: project } = useProject();
  const ui = useUi();
  const loc = useRouterState({ select: (s) => s.location.pathname });
  const book = currentBook(project);
  const nav = useNavigate();
  const { data: pendingProps } = useQuery({ queryKey: ['proposals', 'pending'], queryFn: () => api.proposals({ state: 'pending' }), refetchInterval: 15_000, enabled: !!project });
  const pendingCount = (pendingProps?.proposals ?? []).filter((p) => p.state === 'pending' || p.state === 'conflict').length;
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        void nav({ to: '/search', search: {} });
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [nav]);

  const navItem = (to: string, label: string, icon: ReactNode, active?: boolean) => (
    <Link
      key={to}
      to={to}
      className={clsx(
        'flex items-center gap-2 rounded-md px-2.5 py-1.5 text-[13px] text-text-muted transition-colors hover:bg-surface-3 hover:text-text',
        (active ?? loc.startsWith(to)) && 'bg-accent-softer text-text [&>svg]:text-accent-text',
      )}
    >
      {icon}
      <span className="truncate">{label}</span>
    </Link>
  );

  return (
    <div className={clsx('flex h-full flex-col', ui.focusMode && 'focus-mode')}>
      {!ui.focusMode && (
        <header className="flex h-11 shrink-0 items-center gap-2 border-b border-border bg-surface px-2">
          <button className="btn-ghost p-1.5" onClick={ui.toggleSidebar} title="Toggle sidebar">
            <PanelLeft size={16} />
          </button>
          <ProjectsMenu />
          <div className="mx-1 h-5 w-px bg-border" />
          <Breadcrumbs />
          <div className="ml-auto flex items-center gap-1">
            <Link to="/search" className="btn-ghost p-1.5" title="Search (Ctrl+K)">
              <Search size={16} />
            </Link>
            <Link to="/settings" className="btn-ghost p-1.5" title="Settings">
              <Settings size={16} />
            </Link>
          </div>
        </header>
      )}
      <div className="flex min-h-0 flex-1">
        {project && ui.sidebarOpen && !ui.focusMode && (
          <aside className="flex w-56 shrink-0 flex-col border-r border-border bg-surface">
            <div className="px-3 pb-1 pt-3">
              <div className="truncate text-sm font-semibold">{project.manifest.title}</div>
              {book && <div className="truncate text-xs text-text-muted">{book.manifest.title}</div>}
            </div>
            <nav className="flex-1 space-y-0.5 overflow-auto px-2 py-2">
              <Link
                to="/"
                className={clsx(
                  'flex items-center gap-2 rounded-md px-2.5 py-1.5 text-[13px] font-medium transition-colors',
                  loc === '/' || loc.startsWith('/chat') ? 'bg-accent-softer text-text [&>svg]:text-accent-text' : 'text-text hover:bg-surface-3',
                )}
              >
                <MessageSquare size={15} />
                <span>Chat</span>
                {(ui.aiActive && Object.values(ui.aiActive).some(Boolean)) && <span className="ml-auto h-2 w-2 animate-pulse rounded-full bg-accent" title="The AI is working" />}
              </Link>
              {navItem('/manuscript', 'Write', <BookText size={15} />, loc === '/manuscript' || loc.startsWith('/edit'))}
              {navItem('/browse/notes', 'Notes', <StickyNote size={15} />)}
              {pendingCount > 0 && (
                <Link to="/proposals" className="flex items-center gap-2 rounded-md px-2.5 py-1.5 text-[13px] font-medium text-warning hover:bg-surface-3">
                  <FileDiff size={15} />
                  <span>Review</span>
                  <span className="ml-auto rounded-full bg-warning/15 px-1.5 text-xs text-warning">{pendingCount}</span>
                </Link>
              )}
              <button
                className="flex w-full items-center gap-2 rounded-md px-2.5 py-1.5 text-[13px] text-text-faint transition-colors hover:bg-surface-3 hover:text-text"
                onClick={() => ui.setProjectNavOpen(!ui.projectNavOpen)}
                aria-expanded={ui.projectNavOpen}
              >
                <FolderTree size={15} />
                <span>Everything else</span>
                <ChevronDown size={13} className={clsx('ml-auto transition-transform', ui.projectNavOpen && 'rotate-180')} />
              </button>
              {ui.projectNavOpen && (
                <div className="space-y-0.5 border-l border-border/60 pl-3 ml-3">
                  {navItem('/dashboard', 'Dashboard', <LayoutDashboard size={14} />, loc === '/dashboard')}
                  {SECTIONS.filter((s) => s.path !== 'books' && s.path !== 'conversations' && s.path !== 'notes').map((s) => navItem(s.to, s.label, s.icon))}
                  {navItem('/proposals', 'Proposals', <FileDiff size={14} />, loc === '/proposals')}
                  {navItem('/versions', 'Versions', <Layers size={14} />)}
                  {navItem('/publishing', 'Export', <BookMarked size={14} />)}
                  {navItem('/browse', 'All files', <FolderTree size={14} />, loc === '/browse')}
                  {navItem('/history', 'History', <History size={14} />)}
                  {navItem('/trash', 'Trash', <Trash2 size={14} />)}
                </div>
              )}
            </nav>
            <IndexStatus />
          </aside>
        )}
        <main className="flex min-w-0 flex-1 flex-col bg-bg">
          {project && ui.tabs.length > 0 && !ui.focusMode && <Tabs />}
          <div className="min-h-0 flex-1 overflow-auto">
            <Outlet />
          </div>
        </main>
      </div>
      <NoticeStack />
      <CommandPalette />
    </div>
  );
}

function Tabs() {
  const ui = useUi();
  const loc = useRouterState({ select: (s) => s.location });
  const activePath = (loc.search as { path?: string }).path;
  return (
    <div className="flex h-9 shrink-0 items-stretch gap-px overflow-x-auto border-b border-border bg-surface px-1">
      {ui.tabs.map((t) => {
        const active = activePath === t.path && loc.pathname === '/edit';
        return (
          <Link
            key={t.path}
            to="/edit"
            search={{ path: t.path }}
            className={clsx(
              'group relative flex max-w-56 items-center gap-2 px-3 text-xs transition-colors',
              active ? 'bg-bg text-text' : 'text-text-muted hover:bg-surface-2 hover:text-text',
            )}
          >
            {active && <span className="absolute inset-x-0 top-0 h-0.5 bg-accent" />}
            <span className="truncate">{t.title}</span>
            <button
              className="rounded p-0.5 opacity-0 hover:bg-surface-4 group-hover:opacity-100"
              onClick={(e) => {
                e.preventDefault();
                e.stopPropagation();
                ui.closeTab(t.path);
              }}
              aria-label="Close tab"
            >
              <X size={12} />
            </button>
          </Link>
        );
      })}
    </div>
  );
}

function NoticeStack() {
  const notices = useUi((s) => s.notices);
  const dismiss = useUi((s) => s.dismiss);
  if (!notices.length) return null;
  return (
    <div className="pointer-events-none fixed bottom-4 right-4 z-50 flex w-96 flex-col gap-2">
      {notices.map((n) => (
        <div
          key={n.id}
          className={clsx(
            'pointer-events-auto flex items-start gap-2 rounded-md border px-3 py-2 text-sm shadow-[var(--shadow-popover)]',
            n.kind === 'error' ? 'border-danger/40 bg-surface-2 text-danger' : n.kind === 'warn' ? 'border-warning/40 bg-surface-2 text-warning' : 'border-border bg-surface-2',
          )}
        >
          <span className="flex-1">{n.text}</span>
          <button className="text-text-faint hover:text-text" onClick={() => dismiss(n.id)}>
            <X size={14} />
          </button>
        </div>
      ))}
    </div>
  );
}
