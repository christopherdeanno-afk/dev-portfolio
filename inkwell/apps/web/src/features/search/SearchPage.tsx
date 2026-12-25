import { useMutation } from '@tanstack/react-query';
import { Link } from '@tanstack/react-router';
import { clsx } from 'clsx';
import { Search as SearchIcon, Sparkles } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { api, type SearchHit, type SearchScope } from '@/lib/api';
import { fmtRelative, TIER_LABEL, TYPE_LABEL, useProject } from '@/lib/queries';
import { Empty, Spinner, TierBadge } from '@/components/ui';

const KIND_FILTERS: { label: string; kinds?: string[]; conversations?: boolean }[] = [
  { label: 'Everything' },
  { label: 'Manuscript', kinds: ['chapter'] },
  { label: 'Story bible', kinds: ['character', 'location', 'technology', 'world', 'faction', 'event'] },
  { label: 'Notes & research', kinds: ['note', 'research', 'scratch', 'inbox', 'outline', 'custom'] },
  { label: 'Decisions', kinds: ['decision'] },
  { label: 'Conversations', kinds: ['conversation'], conversations: true },
];

export function SearchPage({ initialQuery = '' }: { initialQuery?: string }) {
  const { data: project } = useProject();
  const [q, setQ] = useState(initialQuery);
  const [kind, setKind] = useState(0);
  const [authority, setAuthority] = useState<'current' | 'historical' | 'any'>('current');
  const [manuscript, setManuscript] = useState<string>('');
  const input = useRef<HTMLInputElement>(null);
  const search = useMutation({ mutationFn: (b: { query: string; scope: SearchScope }) => api.search(b.query, b.scope, 40) });

  const run = () => {
    if (!q.trim()) return;
    const kf = KIND_FILTERS[kind]!;
    const scope: SearchScope = { authority };
    if (kf.kinds) scope.kinds = kf.kinds;
    if (kf.conversations) scope.conversations = true;
    if (manuscript) scope.manuscripts = [manuscript];
    search.mutate({ query: q.trim(), scope });
  };
  useEffect(() => {
    input.current?.focus();
    if (initialQuery) run();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  useEffect(() => {
    if (search.data) run();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [kind, authority, manuscript]);

  const versions = project?.books.flatMap((b) => b.manuscripts.map((m) => ({ id: m.manifest.id, label: `${b.manifest.title} · ${m.manifest.name}${m.isCurrent ? ' (current)' : ''}` }))) ?? [];

  return (
    <div className="mx-auto max-w-4xl p-6">
      <form
        className="flex gap-2"
        onSubmit={(e) => {
          e.preventDefault();
          run();
        }}
      >
        <div className="relative flex-1">
          <SearchIcon size={16} className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 text-text-faint" />
          <input ref={input} className="input py-2.5 pl-9 text-base" placeholder='Search the project… use "quotes" for exact phrases' value={q} onChange={(e) => setQ(e.target.value)} />
        </div>
        <button className="btn-primary px-4" disabled={search.isPending}>
          {search.isPending ? <Spinner /> : 'Search'}
        </button>
      </form>

      <div className="mt-3 flex flex-wrap items-center gap-2 text-xs">
        {KIND_FILTERS.map((k, i) => (
          <button key={k.label} className={clsx('rounded-full border px-2.5 py-1', kind === i ? 'border-accent bg-accent-soft text-accent-text' : 'border-border text-text-muted hover:text-text')} onClick={() => setKind(i)}>
            {k.label}
          </button>
        ))}
        <span className="mx-1 h-4 w-px bg-border" />
        <select className="input w-auto py-1 text-xs" value={authority} onChange={(e) => setAuthority(e.target.value as typeof authority)} title="Which material counts">
          <option value="current">Current canon first</option>
          <option value="any">Everything, weighted</option>
          <option value="historical">Include historical & rejected equally</option>
        </select>
        {versions.length > 1 && (
          <select className="input w-auto py-1 text-xs" value={manuscript} onChange={(e) => setManuscript(e.target.value)}>
            <option value="">All manuscript versions</option>
            {versions.map((v) => (
              <option key={v.id} value={v.id}>
                {v.label}
              </option>
            ))}
          </select>
        )}
      </div>

      {search.data && (
        <div className="mt-2 flex items-center gap-2 text-xs text-text-faint">
          <span>
            {search.data.hits.length} passages from {search.data.candidates} candidates · {search.data.tookMs} ms
          </span>
          {search.data.entities.length > 0 && (
            <span className="flex items-center gap-1">
              <Sparkles size={12} /> recognized: {search.data.entities.map((e) => e.name).join(', ')}
            </span>
          )}
        </div>
      )}

      <div className="mt-4 space-y-3">
        {search.isError && <div className="text-sm text-danger">{(search.error as Error).message}</div>}
        {search.data?.hits.length === 0 && <Empty title="No matches">Try fewer words, or switch to “Everything, weighted”.</Empty>}
        {search.data?.hits.map((h) => <Hit key={h.chunkId} h={h} query={q} />)}
      </div>
    </div>
  );
}

function Hit({ h, query }: { h: SearchHit; query: string }) {
  const terms = query
    .replace(/"/g, '')
    .split(/\s+/)
    .filter((w) => w.length > 2)
    .map((w) => w.toLowerCase());
  const snippet = makeSnippet(h.text, terms, 420);
  const inner = (
    <>
      <span className="tile-accent" />
      <div className="flex items-center gap-2 text-xs text-text-muted">
        <span className="font-medium text-text">{h.title}</span>
        {h.headingPath && h.headingPath !== h.title && <span className="truncate">› {h.headingPath.replace(h.title + ' › ', '')}</span>}
        <span className="ml-auto flex items-center gap-2">
          <span>{TYPE_LABEL[h.type] ?? h.type}</span>
          <TierBadge tier={h.tier} />
          {h.messageTs && <span>{fmtRelative(h.messageTs)}</span>}
        </span>
      </div>
      <p className="prose-readonly text-[15px] leading-relaxed text-text" dangerouslySetInnerHTML={{ __html: snippet }} />
      <div className="flex gap-2 text-[11px] text-text-faint">
        <span className="font-mono">{h.path}</span>
        <span>· matched by {h.why.filter((w) => w !== 'expanded').join(', ')}</span>
        <span title={TIER_LABEL[h.tier]}>· rev {h.revision.slice(0, 7)}</span>
      </div>
    </>
  );
  return h.type === 'conversation' ? (
    <Link to="/chat/$id" params={{ id: h.docId }} search={{}} className="tile block">
      {inner}
    </Link>
  ) : (
    <Link to="/edit" search={{ path: h.path }} className="tile block">
      {inner}
    </Link>
  );
}

function escapeHtml(s: string) {
  return s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]!);
}

/** Window the text around the first term hit and bold the terms. Output is HTML built only from escaped text. */
function makeSnippet(text: string, terms: string[], max: number): string {
  const lower = text.toLowerCase();
  let first = -1;
  for (const t of terms) {
    const i = lower.indexOf(t);
    if (i >= 0 && (first < 0 || i < first)) first = i;
  }
  let start = Math.max(0, first < 0 ? 0 : first - Math.floor(max / 3));
  if (start > 0) {
    const sp = text.lastIndexOf(' ', start);
    if (sp > 0) start = sp + 1;
  }
  let piece = text.slice(start, start + max);
  if (start + max < text.length) piece = piece.replace(/\s+\S*$/, '') + '…';
  if (start > 0) piece = '…' + piece;
  let html = escapeHtml(piece);
  for (const t of [...new Set(terms)].sort((a, b) => b.length - a.length)) {
    const re = new RegExp(`(${t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'gi');
    html = html.replace(re, '<mark class="rounded bg-accent-soft px-0.5 text-accent-text">$1</mark>');
  }
  return html;
}
