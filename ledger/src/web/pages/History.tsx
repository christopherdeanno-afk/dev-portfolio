import { useMemo, useState } from 'react';
import { useInfiniteQuery, useQuery } from '@tanstack/react-query';
import { api, refreshAll } from '../api.ts';
import { Card, Chips, Pill, Sheet, dateLabel, timeLabel, useToast } from '../ui.tsx';

const KINDS = [
  { value: 'weight', label: 'Weight' }, { value: 'meal', label: 'Food' }, { value: 'symptom', label: 'Symptoms' },
  { value: 'bowel', label: 'Bowel' }, { value: 'activity', label: 'Activity' }, { value: 'note', label: 'Notes' },
  { value: 'deviation', label: 'Off plan' }, { value: 'context', label: 'Sleep/work' }, { value: 'lab_result', label: 'Labs' },
  { value: 'medication_event', label: 'Meds' }, { value: 'phase', label: 'Phases' },
] as const;

const OBS_KIND: Record<string, string> = { weight: 'weight', symptom: 'symptom', bowel: 'bowel', activity: 'activity', note: 'note', deviation: 'deviation', context: 'context', lab_result: 'lab_result', medication_event: 'medication_event' };
const TABLE: Record<string, string> = { weight: 'weight_observation', symptom: 'symptom_observation', bowel: 'bowel_movement', activity: 'activity_observation', note: 'note', deviation: 'deviation', context: 'context_observation', lab_result: 'lab_result', medication_event: 'medication_event', meal: 'meal', phase: 'diet_phase' };

export function History() {
  const [q, setQ] = useState('');
  const [kinds, setKinds] = useState<string[]>([]);
  const [sel, setSel] = useState<any>(null);
  const key = ['timeline', q, kinds.join(',')];
  const { data, fetchNextPage, hasNextPage, isFetching } = useInfiniteQuery({
    queryKey: key,
    initialPageParam: '',
    queryFn: ({ pageParam }) => api<any[]>(`/timeline?limit=100${q ? `&q=${encodeURIComponent(q)}` : ''}${kinds.length ? `&kinds=${kinds.join(',')}` : ''}${pageParam ? `&before=${encodeURIComponent(pageParam)}` : ''}`),
    getNextPageParam: (last) => (last.length === 100 ? last.at(-1)!.observed_at : undefined),
  });
  const rows = useMemo(() => data?.pages.flat() ?? [], [data]);
  const byDate = useMemo(() => {
    const m = new Map<string, any[]>();
    for (const r of rows) (m.get(r.local_date) ?? m.set(r.local_date, []).get(r.local_date)!).push(r);
    return [...m.entries()];
  }, [rows]);
  return (
    <div>
      <h2 style={{ margin: '4px 0 10px' }}>History</h2>
      <div className="card" style={{ padding: 10 }}>
        <input type="search" placeholder="Search everything (notes, foods, symptoms…)" value={q} onChange={(e) => setQ(e.target.value)} />
        <div style={{ marginTop: 8 }}>
          <Chips multi options={[...KINDS]} value={kinds} onChange={(k) => setKinds(kinds.includes(k) ? kinds.filter((x) => x !== k) : [...kinds, k])} />
        </div>
      </div>
      {byDate.map(([d, items]) => (
        <Card key={d} title={dateLabel(d)}>
          <ul className="list small">
            {items.map((r) => (
              <li key={r.kind + r.id}>
                <button className="row nowrap btn ghost" style={{ width: '100%', color: 'inherit', padding: 0, textAlign: 'left', whiteSpace: 'normal' }} onClick={() => setSel(r)}>
                  <span className="muted mono" style={{ width: 64, flex: 'none' }}>{r.time_precision === 'exact' ? timeLabel(r.observed_at) : '—'}</span>
                  <span className="grow">{r.title}{r.detail ? <span className="muted"> · {r.detail}</span> : null}</span>
                  <Pill c={r.certainty} />
                </button>
              </li>
            ))}
          </ul>
        </Card>
      ))}
      {!rows.length && !isFetching && <div className="muted small">Nothing found.</div>}
      {hasNextPage && <button className="btn" onClick={() => void fetchNextPage()} disabled={isFetching}>Load older</button>}
      {sel && <RecordSheet r={sel} onClose={() => setSel(null)} />}
    </div>
  );
}

function RecordSheet({ r, onClose }: { r: any; onClose: () => void }) {
  const toast = useToast();
  const table = TABLE[r.kind];
  const { data: audit } = useQuery<any[]>({ queryKey: ['audit', table, r.id], queryFn: () => api(`/audit/${table}/${r.id}`), enabled: !!table });
  const current = audit?.at(-1)?.after ?? audit?.at(-1)?.before;
  const del = async () => {
    const path = r.kind === 'meal' ? `/meals/${r.id}` : r.kind === 'phase' ? `/phases/${r.id}` : `/obs/${OBS_KIND[r.kind]}/${r.id}`;
    await api(path, { method: 'DELETE' });
    refreshAll();
    onClose();
    toast({ text: 'Removed (kept in history)', undo: OBS_KIND[r.kind] || r.kind === 'meal' ? async () => { await api(r.kind === 'meal' ? `/meals/${r.id}/restore` : `/obs/${OBS_KIND[r.kind]}/${r.id}/restore`, { body: {} }); refreshAll(); } : undefined });
  };
  return (
    <Sheet onClose={onClose}>
      <h3 style={{ marginTop: 0 }}>{r.title}</h3>
      <dl className="kv">
        <dt>When</dt><dd>{dateLabel(r.local_date)}{r.time_precision === 'exact' ? ` ${timeLabel(r.observed_at)}` : r.time_precision === 'day' ? ' (time unknown)' : ' (approximate)'}</dd>
        <dt>Source</dt><dd>{r.source_type.replace(/_/g, ' ')}</dd>
        <dt>Certainty</dt><dd>{r.certainty}</dd>
        {current?.raw_input_id && <><dt>From text</dt><dd><RawText id={current.raw_input_id} /></dd></>}
        {current?.note && <><dt>Note</dt><dd>{current.note}</dd></>}
      </dl>
      {audit && audit.length > 1 && (
        <details className="collapse small" style={{ marginTop: 10 }} open>
          <summary>Change history ({audit.length - 1} change{audit.length > 2 ? 's' : ''})</summary>
          <ul className="list">{audit.slice(1).map((e) => <li key={e.seq}><span className="muted">{new Date(e.at).toLocaleString()} · {e.actor}{e.reason ? ` · ${e.reason}` : ''}</span><br />{diff(e.before, e.after)}</li>)}</ul>
        </details>
      )}
      <div className="row" style={{ marginTop: 12 }}>
        <button className="btn danger" onClick={() => void del()}>Delete</button>
        <button className="btn ghost" onClick={onClose}>Close</button>
      </div>
      <p className="tiny muted">To correct a value, open the day in Today and tap it. Every change is kept in this history.</p>
    </Sheet>
  );
}

function RawText({ id }: { id: string }) {
  const { data } = useQuery<any[]>({ queryKey: ['audit', 'raw_input', id], queryFn: () => api(`/audit/raw_input/${id}`) });
  return <q>{data?.[0]?.after?.text ?? '…'}</q>;
}

const SKIP = new Set(['updated_at', 'created_at']);
function diff(before: any, after: any) {
  if (!before || !after) return after ? 'created' : 'deleted';
  const changes = Object.keys(after).filter((k) => !SKIP.has(k) && JSON.stringify(before[k]) !== JSON.stringify(after[k]));
  return changes.map((k) => `${k}: ${before[k] ?? '∅'} → ${after[k] ?? '∅'}`).join('; ') || 'no visible change';
}
