import { useMemo, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import type uPlot from 'uplot';
import { api } from '../api.ts';
import { Card, Chart, Chips, dayTs, fmt0, fmt1 } from '../ui.tsx';

const RANGES = [{ value: '30', label: '30 d' }, { value: '90', label: '90 d' }, { value: '365', label: '1 yr' }, { value: '3650', label: 'All' }];

export function Trends() {
  const [days, setDays] = useState('90');
  const { data: t } = useQuery<any>({ queryKey: ['trends', days], queryFn: () => api(`/trends?days=${days}`) });
  const { data: types } = useQuery<any[]>({ queryKey: ['symptom-types'], queryFn: () => api('/symptom-types') });
  const [sym, setSym] = useState<string>('fatigue');

  const weight = useMemo(() => {
    if (!t) return null;
    const dates = [...new Set<string>([...t.trend.map((x: any) => x.date), ...t.weights.map((w: any) => w.date)])].sort();
    const am = new Map<string, number>(), pm = new Map<string, number>(), tr = new Map<string, number>();
    for (const w of t.weights) {
      const m = w.context === 'pm' ? pm : am;
      if (!m.has(w.date)) m.set(w.date, w.weight_lb);
    }
    for (const p of t.trend) tr.set(p.date, p.trend_lb);
    return [dates.map(dayTs), dates.map((d) => am.get(d) ?? null), dates.map((d) => pm.get(d) ?? null), dates.map((d) => tr.get(d) ?? null)] as uPlot.AlignedData;
  }, [t]);
  const weightSeries = useMemo<uPlot.Series[]>(() => [
    { label: 'Morning', stroke: '#0ea5e9', width: 0, points: { show: true, size: 5, fill: '#0ea5e9' } },
    { label: 'Evening', stroke: '#a78bfa', width: 0, points: { show: true, size: 5, fill: '#a78bfa' } },
    { label: 'Trend', stroke: '#059669', width: 2.5, points: { show: false }, spanGaps: true },
  ], []);

  const kcal = useMemo(() => t && ([t.nutrition.map((d: any) => dayTs(d.local_date)), t.nutrition.map((d: any) => d.totals.energy_kcal), t.nutrition.map((d: any) => d.totals.protein_g)] as uPlot.AlignedData), [t]);
  const kcalSeries = useMemo<uPlot.Series[]>(() => [{ label: 'kcal', stroke: '#f59e0b', fill: 'rgba(245,158,11,.35)' }, { label: 'protein g', stroke: '#ef4444', fill: 'rgba(239,68,68,.3)' }], []);
  const steps = useMemo(() => t && ([t.steps.map((d: any) => dayTs(d.local_date)), t.steps.map((d: any) => d.value)] as uPlot.AlignedData), [t]);
  const stepSeries = useMemo<uPlot.Series[]>(() => [{ label: 'steps', stroke: '#6366f1', fill: 'rgba(99,102,241,.35)' }], []);
  const symData = useMemo(() => {
    if (!t) return null;
    const rows = t.symptoms.filter((s: any) => s.symptom_type_id === sym);
    return [rows.map((r: any) => dayTs(r.local_date)), rows.map((r: any) => (r.present ? r.severity ?? 5 : 0))] as uPlot.AlignedData;
  }, [t, sym]);
  const symSeries = useMemo<uPlot.Series[]>(() => [{ label: 'severity (0–10)', stroke: '#dc2626', width: 2, points: { show: true, size: 6 } }], []);

  if (!t) return null;
  const range: [number, number] = [dayTs(t.from), dayTs(t.to)];
  const rate = t.rates;
  const symTypes = (types ?? []).filter((x) => !x.archived_at);
  const logged = t.nutrition.length;
  const complete = t.nutrition.filter((d: any) => d.food_log_status === 'complete');
  const avgKcal = complete.length ? complete.reduce((a: number, d: any) => a + (d.totals.energy_kcal ?? 0), 0) / complete.length : null;
  return (
    <div>
      <div className="row" style={{ margin: '4px 0 10px' }}><h2 className="grow" style={{ margin: 0 }}>Trends</h2><Chips options={RANGES} value={days} onChange={setDays} /></div>
      <Card title="Weight" right={t.trend.length ? `trend ${fmt1(t.trend.at(-1).trend_lb)} lb` : null}>
        {weight && <Chart data={weight} series={weightSeries} range={range} fitY />}
        <table className="t" style={{ marginTop: 8 }}>
          <thead><tr><th>Window</th><th>Rate</th><th>95% CI</th><th>n</th><th>Confidence</th></tr></thead>
          <tbody>{rate.map((r: any) => <tr key={r.window_days}><td>{r.window_days} d</td><td>{r.confidence === 'insufficient' ? '—' : `${fmt1(r.lb_per_week)} lb/wk`}</td><td>{r.confidence === 'insufficient' ? '—' : `${fmt1(r.ci95_lb_per_week[0])} to ${fmt1(r.ci95_lb_per_week[1])}`}</td><td>{r.n}</td><td>{r.confidence}</td></tr>)}</tbody>
        </table>
      </Card>
      <Card title="Calories & protein" right={avgKcal !== null ? `${fmt0(avgKcal)} kcal/day avg (${complete.length} complete days)` : `${logged} days logged`}>
        {kcal && <Chart data={kcal} series={kcalSeries} bars height={180} range={range} />}
        {logged > complete.length && <div className="tiny muted">{logged - complete.length} logged day(s) not marked complete are shown but excluded from the average.</div>}
      </Card>
      <Card title="Steps">{steps && <Chart data={steps} series={stepSeries} bars height={160} range={range} />}</Card>
      <Card title="Symptoms">
        <Chips options={symTypes.map((s) => ({ value: s.id, label: s.name }))} value={sym} onChange={setSym} />
        <div className="spacer" />
        {symData && <Chart data={symData} series={symSeries} height={160} range={range} />}
        <div className="tiny muted">Days without an entry are unknown, not symptom-free.</div>
      </Card>
      <Card title="Plan adherence">
        <AdherenceStrip days={t.days} from={t.from} to={t.to} phases={t.phases} />
      </Card>
    </div>
  );
}

const COLORS: Record<string, string> = { on_plan: 'var(--accent)', minor_deviation: '#f59e0b', off_plan: '#ef4444', unknown: 'var(--chip)' };

function AdherenceStrip({ days, from, to, phases }: { days: any[]; from: string; to: string; phases: any[] }) {
  const map = new Map(days.map((d) => [d.local_date, d.adherence]));
  const all: string[] = [];
  for (let d = new Date(from + 'T12:00:00Z'); d.toISOString().slice(0, 10) <= to; d.setUTCDate(d.getUTCDate() + 1)) all.push(d.toISOString().slice(0, 10));
  const shown = all.slice(-180);
  const counts = { on_plan: 0, minor_deviation: 0, off_plan: 0 } as Record<string, number>;
  for (const d of shown) { const a = map.get(d); if (a && a in counts) counts[a]!++; }
  return (
    <div>
      <div style={{ display: 'flex', flexWrap: 'wrap', gap: 2 }}>
        {shown.map((d) => <div key={d} title={`${d}: ${map.get(d) ?? 'unknown'}`} style={{ width: 10, height: 18, borderRadius: 2, background: COLORS[map.get(d) ?? 'unknown'] }} />)}
      </div>
      <div className="small muted" style={{ marginTop: 6 }}>On plan {counts.on_plan} · minor slip {counts.minor_deviation} · off plan {counts.off_plan} · unlabelled {shown.length - counts.on_plan! - counts.minor_deviation! - counts.off_plan!}</div>
      {phases.length > 0 && <div className="small" style={{ marginTop: 6 }}>{phases.map((p) => <div key={p.id}>{p.phase_name}: {p.start_date} → {p.end_date ?? 'now'}</div>)}</div>}
    </div>
  );
}
