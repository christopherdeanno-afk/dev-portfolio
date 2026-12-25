import { createRootRoute, createRoute, createRouter, redirect } from '@tanstack/react-router';
import React, { lazy, Suspense } from 'react';
import { Spinner } from '@/components/ui';
import { z } from 'zod';
import { api } from '@/lib/api';
import { Layout } from './Layout';
import { Dashboard } from '@/features/dashboard/Dashboard';
import { ProjectManager } from '@/features/projects/ProjectManager';
const Editor = lazyRetry(() => import('@/features/editor/Editor').then((m) => ({ default: m.Editor })));
import { SectionBrowser } from '@/features/browse/SectionBrowser';
import { ManuscriptView } from '@/features/manuscript/ManuscriptView';
const VersionsView = lazyRetry(() => import('@/features/manuscript/VersionsView').then((m) => ({ default: m.VersionsView })));
const ProposalsView = lazyRetry(() => import('@/features/conversations/ProposalsView').then((m) => ({ default: m.ProposalsView })));
const ChatPage = lazyRetry(() => import('@/features/conversations/ConversationView').then((m) => ({ default: m.ChatPage })));
import { HistoryPage } from '@/features/history/HistoryPage';
import { TrashPage } from '@/features/history/TrashPage';
const SettingsPage = lazyRetry(() => import('@/features/settings/SettingsPage').then((m) => ({ default: m.SettingsPage })));
const SearchPage = lazyRetry(() => import('@/features/search/SearchPage').then((m) => ({ default: m.SearchPage })));
const CharactersView = lazyRetry(() => import('@/features/bible/CharactersView').then((m) => ({ default: m.CharactersView })));
import { DecisionsView } from '@/features/bible/DecisionsView';
import { TimelineView } from '@/features/bible/TimelineView';
import { InboxView } from '@/features/inbox/InboxView';
const ImportWizard = lazyRetry(() => import('@/features/import/ImportWizard').then((m) => ({ default: m.ImportWizard })));
const PublishingView = lazyRetry(() => import('@/features/publishing/PublishingView').then((m) => ({ default: m.PublishingView })));

/** lazy() that reloads the page when a chunk from a stale build cannot be fetched (see main.tsx). */
// eslint-disable-next-line @typescript-eslint/no-explicit-any
function lazyRetry<T extends React.ComponentType<any>>(load: () => Promise<{ default: T }>) {
  return lazy(() =>
    load().catch((err: Error) => {
      // A stale tab references chunks deleted by a newer build. Reload heals it — allow a few
      // reloads per session (any chunk, any URL) before giving up to the error boundary.
      const key = 'inkwell:chunk-reloads';
      const n = Number(sessionStorage.getItem(key) ?? 0);
      if (n < 3) {
        sessionStorage.setItem(key, String(n + 1));
        location.reload();
        return new Promise<never>(() => {});
      }
      throw err;
    }),
  );
}

// TanStack Router parses `?q=127` or `?new=1` as numbers; accept both and normalise to string.
const str = z.union([z.string(), z.number()]).transform(String);

const root = createRootRoute({ component: Layout });
const Fallback = () => (
  <div className="flex h-full items-center justify-center">
    <Spinner />
  </div>
);

/** Routes that need an open project redirect to the manager otherwise. */
const requireProject = async () => {
  const h = await api.health();
  if (!h.project) throw redirect({ to: '/projects' });
};

const index = createRoute({
  getParentRoute: () => root,
  path: '/',
  beforeLoad: requireProject,
  component: () => (<Suspense fallback={<Fallback />}><ChatPage /></Suspense>),
});
const dashboard = createRoute({ getParentRoute: () => root, path: '/dashboard', beforeLoad: requireProject, component: Dashboard });
const projects = createRoute({ getParentRoute: () => root, path: '/projects', component: ProjectManager });
const settings = createRoute({ getParentRoute: () => root, path: '/settings', component: () => (<Suspense fallback={<Fallback />}><SettingsPage /></Suspense>) });

const edit = createRoute({
  getParentRoute: () => root,
  path: '/edit',
  validateSearch: z.object({ path: str }),
  beforeLoad: requireProject,
  component: function EditRoute() {
    const { path } = edit.useSearch();
    return (<Suspense fallback={<Fallback />}><Editor key={path} path={path} /></Suspense>);
  },
});

const browseRoot = createRoute({ getParentRoute: () => root, path: '/browse', beforeLoad: requireProject, component: () => <SectionBrowser path="" /> });
const browse = createRoute({
  getParentRoute: () => root,
  path: '/browse/$',
  beforeLoad: requireProject,
  component: function BrowseRoute() {
    const { _splat } = browse.useParams();
    return <SectionBrowser key={_splat} path={_splat ?? ''} />;
  },
});

const manuscript = createRoute({ getParentRoute: () => root, path: '/manuscript', beforeLoad: requireProject, component: ManuscriptView });
const versions = createRoute({ getParentRoute: () => root, path: '/versions', beforeLoad: requireProject, component: () => (<Suspense fallback={<Fallback />}><VersionsView /></Suspense>) });
const proposals = createRoute({ getParentRoute: () => root, path: '/proposals', beforeLoad: requireProject, component: () => (<Suspense fallback={<Fallback />}><ProposalsView /></Suspense>) });

const chat = createRoute({
  getParentRoute: () => root,
  path: '/chat',
  validateSearch: z.object({ new: str.optional() }),
  beforeLoad: requireProject,
  component: function ChatRoute() {
    const s = chat.useSearch();
    return (<Suspense fallback={<Fallback />}><ChatPage autoNew={s.new === '1'} /></Suspense>);
  },
});
const chatConv = createRoute({
  getParentRoute: () => root,
  path: '/chat/$id',
  beforeLoad: requireProject,
  component: function ChatConvRoute() {
    const { id } = chatConv.useParams();
    return (<Suspense fallback={<Fallback />}><ChatPage id={id} /></Suspense>);
  },
});

const history = createRoute({
  getParentRoute: () => root,
  path: '/history',
  validateSearch: z.object({ path: str.optional() }),
  beforeLoad: requireProject,
  component: function HistoryRoute() {
    const s = history.useSearch();
    return <HistoryPage path={s.path} />;
  },
});
const trash = createRoute({ getParentRoute: () => root, path: '/trash', beforeLoad: requireProject, component: TrashPage });
const search = createRoute({
  getParentRoute: () => root,
  path: '/search',
  validateSearch: z.object({ q: str.optional() }),
  beforeLoad: requireProject,
  component: function SearchRoute() {
    const s = search.useSearch();
    return (<Suspense fallback={<Fallback />}><SearchPage key={s.q ?? ''} initialQuery={s.q ?? ''} /></Suspense>);
  },
});

const characters = createRoute({ getParentRoute: () => root, path: '/characters', beforeLoad: requireProject, component: () => (<Suspense fallback={<Fallback />}><CharactersView /></Suspense>) });
const locations = createRoute({ getParentRoute: () => root, path: '/locations', beforeLoad: requireProject, component: () => (<Suspense fallback={<Fallback />}><CharactersView kind="location" section="bible/locations" label="Locations" /></Suspense>) });
const technology = createRoute({ getParentRoute: () => root, path: '/technology', beforeLoad: requireProject, component: () => (<Suspense fallback={<Fallback />}><CharactersView kind="technology" section="bible/technology" label="Technology" /></Suspense>) });
const factions = createRoute({ getParentRoute: () => root, path: '/factions', beforeLoad: requireProject, component: () => (<Suspense fallback={<Fallback />}><CharactersView kind="faction" section="bible/factions" label="Factions" /></Suspense>) });
const decisions = createRoute({ getParentRoute: () => root, path: '/decisions', beforeLoad: requireProject, component: DecisionsView });
const timeline = createRoute({ getParentRoute: () => root, path: '/timeline', beforeLoad: requireProject, component: TimelineView });
const inbox = createRoute({ getParentRoute: () => root, path: '/inbox', beforeLoad: requireProject, component: InboxView });

const importProject = createRoute({ getParentRoute: () => root, path: '/import', component: () => (<Suspense fallback={<Fallback />}><ImportWizard mode="project" /></Suspense>) });
const importFiles = createRoute({ getParentRoute: () => root, path: '/import-files', beforeLoad: requireProject, component: () => (<Suspense fallback={<Fallback />}><ImportWizard mode="files" /></Suspense>) });

const publishing = createRoute({ getParentRoute: () => root, path: '/publishing', beforeLoad: requireProject, component: () => (<Suspense fallback={<Fallback />}><PublishingView /></Suspense>) });

const routeTree = root.addChildren([importProject, importFiles, publishing, index, dashboard, projects, settings, edit, browseRoot, browse, manuscript, versions, proposals, chat, chatConv, history, trash, search, characters, locations, technology, factions, decisions, timeline, inbox]);

export const router = createRouter({ routeTree, defaultPreload: 'intent', scrollRestoration: true });

declare module '@tanstack/react-router' {
  interface Register {
    router: typeof router;
  }
}
