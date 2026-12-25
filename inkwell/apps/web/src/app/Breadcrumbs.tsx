import { Link, useRouterState } from '@tanstack/react-router';
import { ChevronRight } from 'lucide-react';
import { Fragment } from 'react';
import { findDoc, useProject } from '@/lib/queries';

interface Crumb {
  label: string;
  to?: string;
  search?: Record<string, string>;
}

/** Path-aware breadcrumbs: Novel › Manuscript › Version › Chapter, or Novel › Bible › Characters › Elara. */
export function Breadcrumbs() {
  const { data: project } = useProject();
  const loc = useRouterState({ select: (s) => s.location });
  if (!project) return <span className="text-sm text-text-muted">No project open</span>;

  const crumbs: Crumb[] = [{ label: project.manifest.title, to: '/' }];
  const p = loc.pathname;
  const search = loc.search as Record<string, string>;

  const pushPath = (path: string) => {
    const parts = path.split('/').filter(Boolean);
    let acc = '';
    parts.forEach((part, i) => {
      acc = acc ? `${acc}/${part}` : part;
      const last = i === parts.length - 1;
      // Manuscript paths: books/<book>/manuscripts/<ver>/<chapter>
      if (parts[0] === 'books') {
        if (i === 0) return crumbs.push({ label: 'Manuscript', to: '/manuscript' });
        if (i === 1) return crumbs.push({ label: project.books.find((b) => b.slug === part)?.manifest.title ?? part, to: '/manuscript' });
        if (i === 2) return; // "manuscripts"
        if (i === 3) {
          const ms = project.books.flatMap((b) => b.manuscripts).find((m) => m.path === acc);
          return crumbs.push({ label: ms?.manifest.name ?? part, to: '/versions' });
        }
      }
      if (last && path.endsWith('.md')) {
        const d = findDoc(project, path);
        return crumbs.push({ label: d?.title ?? part.replace(/\.md$/, '') });
      }
      crumbs.push({ label: prettify(part), to: '/browse/' + acc });
    });
  };

  if (p === '/edit' && search.path) pushPath(search.path);
  else if (p.startsWith('/browse/')) pushPath(decodeURIComponent(p.slice('/browse/'.length)));
  else if (p === '/browse') crumbs.push({ label: 'All files' });
  else if (p === '/manuscript') crumbs.push({ label: 'Write' });
  else if (p === '/versions') crumbs.push({ label: 'Write' }, { label: 'Versions' });
  else if (p === '/dashboard') crumbs.push({ label: 'Dashboard' });
  else if (p === '/' || p.startsWith('/chat')) {
    crumbs.push({ label: 'Chat', to: '/' });
    const id = p.split('/')[2];
    if (id) crumbs.push({ label: 'Conversation' });
  } else if (p === '/history') crumbs.push({ label: 'History' });
  else if (p === '/trash') crumbs.push({ label: 'Trash' });
  else if (p === '/settings') crumbs.push({ label: 'Settings' });
  else if (p === '/search') crumbs.push({ label: 'Search' });
  else if (p === '/projects') crumbs.push({ label: 'Project Manager' });
  else if (p === '/characters') crumbs.push({ label: 'Story Bible' }, { label: 'Characters' });
  else if (p === '/locations') crumbs.push({ label: 'Story Bible' }, { label: 'Locations' });
  else if (p === '/technology') crumbs.push({ label: 'Story Bible' }, { label: 'Technology' });
  else if (p === '/factions') crumbs.push({ label: 'Story Bible' }, { label: 'Factions' });
  else if (p === '/decisions') crumbs.push({ label: 'Decisions' });
  else if (p === '/timeline') crumbs.push({ label: 'Timeline' });
  else if (p === '/inbox') crumbs.push({ label: 'Inbox' });
  else if (p === '/publishing') crumbs.push({ label: 'Publishing' });
  else if (p === '/import') crumbs.push({ label: 'Import project' });
  else if (p === '/import-files') crumbs.push({ label: 'Import files' });

  return (
    <nav className="flex min-w-0 items-center gap-1 text-sm" aria-label="Breadcrumb">
      {crumbs.map((c, i) => (
        <Fragment key={i}>
          {i > 0 && <ChevronRight size={13} className="shrink-0 text-text-faint" />}
          {c.to && i < crumbs.length - 1 ? (
            <Link to={c.to} className="truncate text-text-muted hover:text-text">
              {c.label}
            </Link>
          ) : (
            <span className="truncate text-text">{c.label}</span>
          )}
        </Fragment>
      ))}
    </nav>
  );
}

const PRETTY: Record<string, string> = {
  bible: 'Story Bible',
  characters: 'Characters',
  locations: 'Locations',
  technology: 'Technology',
  world: 'World',
  factions: 'Factions',
  timeline: 'Timeline',
  events: 'Events',
  decisions: 'Decisions',
  notes: 'Notes',
  research: 'Research',
  scratchpad: 'Scratchpad',
  inbox: 'Inbox',
  conversations: 'Conversations',
  attachments: 'Attachments',
  publishing: 'Publishing',
  outlines: 'Outlines',
  imports: 'Imports',
};
export function prettify(part: string): string {
  return PRETTY[part] ?? part.replace(/[-_]+/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
}
