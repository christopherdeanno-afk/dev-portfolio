import { useQuery } from '@tanstack/react-query';
import { api, type ModelInfo } from '@/lib/api';

export function useModels() {
  return useQuery({ queryKey: ['models'], queryFn: api.models, staleTime: 5 * 60_000 });
}

const COST = ['', '$', '$$', '$$$', '$$$$', '$$$$$'];

/**
 * Model dropdown fed by the account's live model list, grouped by family.
 * `kind` filters chat vs embedding models. A value not in the list is kept as a "custom" option so nothing is silently changed.
 */
export function ModelSelect({ value, onChange, kind = 'chat', compact = false, className = 'input' }: { value: string; onChange: (id: string) => void; kind?: 'chat' | 'embedding'; compact?: boolean; className?: string }) {
  const { data } = useModels();
  const models = (data?.models ?? []).filter((m) => m.kind === kind);
  const families = [...new Set(models.map((m) => m.family))];
  const known = models.some((m) => m.id === value);
  const label = (m: ModelInfo) => (compact ? m.id : `${m.id}  ${COST[m.cost]}${m.note ? ` — ${m.note}` : ''}${m.reasoning ? '' : '  (no reasoning)'}`);
  return (
    <select className={className} value={value} onChange={(e) => onChange(e.target.value)} title={models.find((m) => m.id === value)?.note}>
      {!known && <option value={value}>{value} (custom / not on this account)</option>}
      {families.map((f) => (
        <optgroup key={f} label={f}>
          {models
            .filter((m) => m.family === f)
            .map((m) => (
              <option key={m.id} value={m.id}>
                {label(m)}
              </option>
            ))}
        </optgroup>
      ))}
      {models.length === 0 && <option value={value}>{value}</option>}
    </select>
  );
}
