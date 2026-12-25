import { useQuery } from '@tanstack/react-query';
import { Link } from '@tanstack/react-router';
import { Bot, Terminal, User, Wrench } from 'lucide-react';
import { api } from '@/lib/api';
import { fmtDate } from '@/lib/queries';
import { Spinner } from '@/components/ui';

const ICON: Record<string, React.ReactNode> = { human: <User size={13} />, ai: <Bot size={13} />, external: <Terminal size={13} />, system: <Wrench size={13} /> };

/** Project-wide revision log: who changed what, when — humans, the AI, external tools. */
export function HistoryPage({ path }: { path?: string }) {
  const q = useQuery({ queryKey: ['history', path ?? '__project'], queryFn: () => (path ? api.history(path) : api.projectHistory(300)) });
  return (
    <div className="mx-auto max-w-4xl p-6">
      <h1 className="text-2xl font-semibold tracking-tight">History</h1>
      <p className="mt-1 text-sm text-text-muted">
        {path ? (
          <>
            Revisions of <code className="font-mono text-xs">{path}</code>.{' '}
            <Link to="/history" className="text-accent-text">
              Show whole project
            </Link>
          </>
        ) : (
          'Every save in this project is a git commit inside the project folder — inspectable with plain git too.'
        )}
      </p>
      {q.isLoading ? (
        <Spinner className="mt-6" />
      ) : (
        <ol className="mt-4 divide-y divide-border rounded-md border border-border bg-surface-2">
          {q.data?.revisions.map((r) => (
            <li key={r.hash} className="flex items-center gap-3 px-3 py-2 text-sm">
              <span className="text-text-muted" title={r.actor}>
                {ICON[r.actor] ?? <Terminal size={13} />}
              </span>
              <span className="flex-1 truncate">{r.subject}</span>
              {r.conversation && <span className="font-mono text-[10px] text-text-faint">{r.conversation.slice(0, 12)}</span>}
              <span className="font-mono text-[11px] text-text-faint">{r.hash.slice(0, 7)}</span>
              <span className="w-40 text-right text-xs text-text-faint">{fmtDate(r.date)}</span>
            </li>
          ))}
        </ol>
      )}
    </div>
  );
}
