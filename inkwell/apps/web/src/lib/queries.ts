import { useQuery } from '@tanstack/react-query';
import { api, type DocSummary, type ProjectSummary } from './api';

export const useProject = () =>
  useQuery({
    queryKey: ['project'],
    queryFn: async () => (await api.currentProject()) ?? null,
    staleTime: 5_000,
  });

export const useProjects = () => useQuery({ queryKey: ['projects'], queryFn: api.projects });
export const useConfig = () => useQuery({ queryKey: ['config'], queryFn: api.config, staleTime: 60_000 });
export const useTree = (path: string) => useQuery({ queryKey: ['tree', path], queryFn: () => api.tree(path) });
export const useConversations = () => useQuery({ queryKey: ['conversations'], queryFn: api.conversations });
export const useConversation = (id: string) => useQuery({ queryKey: ['conversation', id], queryFn: () => api.conversation(id) });
export const useHistory = (path: string | null) => useQuery({ queryKey: ['history', path], queryFn: () => api.history(path!), enabled: !!path });

export function findDoc(p: ProjectSummary | null | undefined, path: string): DocSummary | undefined {
  return p?.documents.find((d) => d.path === path);
}

export function currentBook(p: ProjectSummary | null | undefined) {
  if (!p) return undefined;
  return p.books.find((b) => b.manifest.id === p.manifest.currentBook) ?? p.books[0];
}

export function currentManuscript(p: ProjectSummary | null | undefined, bookId?: string) {
  const b = bookId ? p?.books.find((x) => x.manifest.id === bookId) : currentBook(p);
  return b?.manuscripts.find((m) => m.isCurrent) ?? b?.manuscripts[0];
}

export const fmtWords = (n: number) => (n >= 10_000 ? `${(n / 1000).toFixed(1)}k` : n.toLocaleString());
export const fmtDate = (iso?: string) => (iso ? new Date(iso).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' }) : '');
export const fmtRelative = (iso?: string) => {
  if (!iso) return '';
  const d = Date.now() - new Date(iso).getTime();
  const m = Math.round(d / 60000);
  if (m < 1) return 'just now';
  if (m < 60) return `${m}m ago`;
  const h = Math.round(m / 60);
  if (h < 24) return `${h}h ago`;
  const days = Math.round(h / 24);
  if (days < 30) return `${days}d ago`;
  return new Date(iso).toLocaleDateString();
};

export const TIER_LABEL: Record<string, string> = {
  'manuscript-current': 'Current manuscript',
  canon: 'Canon',
  'decision-accepted': 'Accepted decision',
  outline: 'Outline',
  notes: 'Notes',
  conversation: 'Conversation',
  'decision-open': 'Open question',
  'manuscript-historical': 'Historical version',
  rejected: 'Rejected',
  'ai-suggestion': 'AI suggestion',
};

export const TYPE_LABEL: Record<string, string> = {
  chapter: 'Chapter',
  character: 'Character',
  location: 'Location',
  technology: 'Technology',
  world: 'World',
  faction: 'Faction',
  event: 'Event',
  decision: 'Decision',
  note: 'Note',
  research: 'Research',
  scratch: 'Scratch',
  inbox: 'Inbox item',
  outline: 'Outline',
  conversation: 'Conversation',
  instructions: 'AI instructions',
  custom: 'Document',
};
