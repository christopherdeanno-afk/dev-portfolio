import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { ProposalCard } from './ProposalCard';
import { Empty } from '@/components/ui';

/** Every pending AI proposal — from the app or ChatGPT — in one review list. */
export function ProposalsView() {
  const { data } = useQuery({ queryKey: ['proposals', 'pending'], queryFn: () => api.proposals({ state: 'pending' }), refetchInterval: 10_000 });
  const list = (data?.proposals ?? []).filter((p) => p.state === 'pending' || p.state === 'conflict');
  return (
    <div className="mx-auto max-w-3xl space-y-4 p-6">
      <div>
        <h1 className="text-lg font-semibold">Waiting on you</h1>
        <p className="mt-1 text-sm text-text-muted">The AI (or ChatGPT) proposed these changes. Nothing applies until you accept — or just say "accept it" in chat.</p>
      </div>
      {list.length === 0 && <Empty title="Nothing waiting">When the AI proposes a change instead of writing directly, it lands here.</Empty>}
      {list.map((p) => (
        <ProposalCard key={p.id} id={p.id} />
      ))}
    </div>
  );
}
