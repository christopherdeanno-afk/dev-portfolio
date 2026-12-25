import { useQuery } from '@tanstack/react-query';
import { api } from '../api.ts';
import { QuickEntry, AnswerView } from '../QuickEntry.tsx';
import { Card, dateLabel, timeLabel } from '../ui.tsx';
import { useState } from 'react';

const EXAMPLES = [
  'Am I on plan today?', 'Why are seed oils harmful?', 'What does my research say about stearic acid?',
  'How much have I lost?', 'How many calories did I average last week?', 'What did I weigh 3 weeks ago?',
  'How quickly am I losing weight?', 'When was my last bowel movement?', 'Show dermatitis for the last month',
  'How many strict days have I had?', 'Find mentions of bloating', 'What did I eat yesterday?',
];

export function Ask() {
  const { data: recent } = useQuery<any[]>({ queryKey: ['recent-asks'], queryFn: () => api('/timeline?kinds=raw_input&limit=30') });
  const [open, setOpen] = useState<string | null>(null);
  return (
    <div>
      <h2 style={{ margin: '4px 0 10px' }}>Ask</h2>
      <QuickEntry autoFocus placeholder="Ask a question or log something…" />
      <Card title="Try">
        <div className="chips">{EXAMPLES.map((e) => <span key={e} className="chip" style={{ cursor: 'default' }}>{e}</span>)}</div>
        <p className="tiny muted" style={{ marginBottom: 0 }}>Answers come from your records and your research library, using built-in calculations and quotes. AI is not enabled, so open-ended questions fall back to keyword search.</p>
      </Card>
      <Card title="Recent">
        <ul className="list small">
          {(recent ?? []).map((r) => (
            <li key={r.id}>
              <button className="btn ghost" style={{ color: 'inherit', textAlign: 'left', width: '100%', whiteSpace: 'normal', padding: 0 }} onClick={() => setOpen(open === r.id ? null : r.id)}>
                <span className="muted">{dateLabel(r.local_date)} {timeLabel(r.observed_at)} · {r.detail}</span><br />{r.title}
              </button>
              {open === r.id && <RecentDetail id={r.id} />}
            </li>
          ))}
        </ul>
      </Card>
    </div>
  );
}

function RecentDetail({ id }: { id: string }) {
  const { data } = useQuery<any[]>({ queryKey: ['audit', 'raw_input', id], queryFn: () => api(`/audit/raw_input/${id}`) });
  const interp = data?.[0]?.after?.interpretation ? JSON.parse(data[0].after.interpretation) : null;
  if (interp?.answer) return <AnswerView a={interp.answer} />;
  if (interp?.actions) return <div className="tiny muted" style={{ marginTop: 4 }}>Interpreted as: {interp.actions.map((a: any) => a.label).join(' · ') || 'nothing'}</div>;
  return null;
}
