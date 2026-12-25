import { useEffect, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { api, refreshAll } from '../api.ts';
import { QuickEntry } from '../QuickEntry.tsx';
import { Card, Chips, Scale, Sheet, dateLabel, fmt0, fmt1, shiftDate, timeLabel, useToast, ErrorText, Pill } from '../ui.tsx';
import { DEVIATION_REASONS } from '../../shared/schemas.ts';

type Summary = any;

export function Today({ today }: { today: string }) {
  const [date, setDate] = useState(today);
  useEffect(() => setDate(today), [today]);
  const { data: s, error } = useQuery<Summary>({ queryKey: ['today', date], queryFn: () => api(`/today?date=${date}`) });
  const isToday = date === today;
  return (
    <div>
      <div className="daynav">
        <button className="btn ghost" onClick={() => setDate(shiftDate(date, -1))} aria-label="Previous day">‹</button>
        <h2>{isToday ? 'Today' : dateLabel(date)}{isToday && <span className="muted small" style={{ fontWeight: 400 }}> · {dateLabel(date)}</span>}</h2>
        {!isToday && <button className="btn ghost sm" onClick={() => setDate(today)}>Today</button>}
        <button className="btn ghost" onClick={() => setDate(shiftDate(date, 1))} disabled={date >= today} aria-label="Next day">›</button>
      </div>
      <QuickEntry date={date} />
      <ErrorText error={error} />
      {s && (
        <>
          <ProgressCard p={s.progress} />
          <WeightCard s={s} date={date} isToday={isToday} />
          <FoodCard s={s} date={date} isToday={isToday} />
          <PlanCard p={s.plan} />
          <SymptomCard s={s} date={date} isToday={isToday} />
          <BowelCard s={s} date={date} isToday={isToday} />
          <DayCard s={s} date={date} isToday={isToday} />
          <NotesCard s={s} date={date} isToday={isToday} />
        </>
      )}
    </div>
  );
}

const when = (date: string, isToday: boolean) => (isToday ? {} : { local_date: date });

function ProgressCard({ p }: { p: any }) {
  const [open, setOpen] = useState(false);
  if (!p.baseline) return <Card title="Goal"><div className="small muted">Log your first weight to set the starting point for the {p.goal_total_loss_lb} lb goal.</div></Card>;
  const r28 = p.rates.find((r: any) => r.window_days === 28);
  return (
    <Card title="Progress" right={<button className="btn ghost sm" onClick={() => setOpen(true)}>How is this calculated?</button>}>
      <div className="row" style={{ alignItems: 'baseline' }}>
        <span className="big mono">{fmt1(p.lost_lb)}</span><span className="muted">lb lost of {p.goal_total_loss_lb}</span>
        <span className="grow" />
        <span className="small muted mono">{fmt1(p.remaining_lb)} lb to go</span>
      </div>
      <div className="progress" style={{ margin: '8px 0' }}><div style={{ width: `${Math.round((p.fraction ?? 0) * 100)}%` }} /></div>
      <div className="row small muted mono">
        <span>Trend {fmt1(p.trend_lb)} lb</span>
        <span>·</span>
        <span>{r28 && r28.confidence !== 'insufficient' ? `${r28.lb_per_week <= 0 ? '−' : '+'}${fmt1(Math.abs(r28.lb_per_week))} lb/wk (28 d, ${r28.confidence})` : 'Rate: need more weigh-ins'}</span>
      </div>
      {open && (
        <Sheet onClose={() => setOpen(false)}>
          <h3>How progress is calculated</h3>
          <dl className="kv">
            <dt>Baseline</dt><dd>{fmt1(p.baseline.weight_lb)} lb — {p.baseline.source === 'setting' ? 'set in Settings' : `first measured weight (${p.baseline.date})`}</dd>
            <dt>Trend weight</dt><dd>{fmt1(p.trend_lb)} lb on {p.trend_date}. Exponentially smoothed morning weights (α = 0.1), which filters day-to-day water swings. Lags real change by about 10 days.</dd>
            <dt>Lost</dt><dd>baseline − trend = {fmt1(p.lost_lb)} lb</dd>
            <dt>Target</dt><dd>{fmt1(p.target_weight_lb)} lb (baseline − {p.goal_total_loss_lb})</dd>
            <dt>PM adjustment</dt><dd>{p.pm_am_offset.offset_lb !== null ? `Evening-only days are adjusted by your median evening−morning difference: ${fmt1(p.pm_am_offset.offset_lb)} lb (${p.pm_am_offset.paired_days} paired days).` : `Not learned yet (${p.pm_am_offset.paired_days}/${p.pm_am_offset.required} days with both AM and PM weights).`}</dd>
          </dl>
          <h4>Rate of change (least-squares slope)</h4>
          <table className="t"><thead><tr><th>Window</th><th>lb/week</th><th>95% CI</th><th>Weigh-ins</th><th>Confidence</th></tr></thead>
            <tbody>{p.rates.map((r: any) => (
              <tr key={r.window_days}><td>{r.window_days} d</td><td>{fmt1(r.lb_per_week)}</td><td>{r.confidence === 'insufficient' ? '—' : `${fmt1(r.ci95_lb_per_week[0])} to ${fmt1(r.ci95_lb_per_week[1])}`}</td><td>{r.n}</td><td>{r.confidence}</td></tr>
            ))}</tbody></table>
          <p className="small muted">Methods: {p.methods.map((m: any) => `${m.id} v${m.version}`).join(', ')}. Full documentation in Settings → Methods.</p>
          <button className="btn" onClick={() => setOpen(false)}>Close</button>
        </Sheet>
      )}
    </Card>
  );
}

function WeightCard({ s, date, isToday }: { s: Summary; date: string; isToday: boolean }) {
  const toast = useToast();
  const [vals, setVals] = useState<{ am: string; pm: string }>({ am: '', pm: '' });
  const save = async (context: 'am' | 'pm') => {
    const v = Number(vals[context]);
    if (!v) return;
    const r = await api('/obs/weight', { body: { value: v, unit: 'lb', context, ...when(date, isToday) } });
    setVals({ ...vals, [context]: '' });
    refreshAll();
    toast({ text: `Weight ${v} lb (${context.toUpperCase()}) saved`, undo: async () => { await api(`/obs/weight/${r.id}`, { method: 'DELETE' }); refreshAll(); } });
  };
  const logged = (ctx: string) => s.weights.filter((w: any) => w.context === ctx);
  return (
    <Card title="Weight">
      <div className="stack">
        {(['am', 'pm'] as const).map((c) => (
          <form key={c} className="row nowrap" onSubmit={(e) => { e.preventDefault(); void save(c); }}>
            <span className="small muted" style={{ width: 70 }}>{c === 'am' ? 'Morning' : 'Evening'}</span>
            {logged(c).length ? (
              <span className="mono grow">{logged(c).map((w: any) => <EditableWeight key={w.id} w={w} />)}</span>
            ) : (
              <>
                <input className="num" type="number" inputMode="decimal" step="0.1" placeholder="lb" value={vals[c]} onChange={(e) => setVals({ ...vals, [c]: e.target.value })} />
                <button className="btn sm" disabled={!vals[c]}>Save</button>
              </>
            )}
          </form>
        ))}
      </div>
      {s.weights.filter((w: any) => w.context === 'other').map((w: any) => <div key={w.id} className="small muted">Other: <EditableWeight w={w} /></div>)}
    </Card>
  );
}

function EditableWeight({ w }: { w: any }) {
  const [edit, setEdit] = useState(false);
  const [v, setV] = useState(String(w.value));
  const toast = useToast();
  if (!edit) return <button className="btn ghost" style={{ padding: '2px 4px', color: 'inherit' }} onClick={() => setEdit(true)} title="Tap to correct">{fmt1(w.value)} {w.unit}{w.time_precision === 'exact' ? <span className="muted small"> {timeLabel(w.observed_at)}</span> : null} <Pill c={w.certainty} /></button>;
  return (
    <span className="row nowrap">
      <input className="num" type="number" step="0.1" value={v} onChange={(e) => setV(e.target.value)} autoFocus />
      <button className="btn sm" onClick={async () => { await api(`/obs/weight/${w.id}`, { method: 'PATCH', body: { value: Number(v), reason: 'correction' } }); setEdit(false); refreshAll(); toast({ text: 'Corrected (original kept in history)' }); }}>Save</button>
      <button className="btn sm danger" onClick={async () => { await api(`/obs/weight/${w.id}`, { method: 'DELETE' }); refreshAll(); toast({ text: 'Removed', undo: async () => { await api(`/obs/weight/${w.id}/restore`, { body: {} }); refreshAll(); } }); }}>Delete</button>
      <button className="btn ghost sm" onClick={() => setEdit(false)}>×</button>
    </span>
  );
}

const SLOTS = ['breakfast', 'lunch', 'dinner', 'snack'] as const;
const slotNow = () => { const h = new Date().getHours(); return h < 11 ? 'breakfast' : h < 15 ? 'lunch' : h < 21 ? 'dinner' : 'snack'; };

function FoodCard({ s, date, isToday }: { s: Summary; date: string; isToday: boolean }) {
  const toast = useToast();
  const [adding, setAdding] = useState(false);
  const { data: templates } = useQuery<any[]>({ queryKey: ['templates'], queryFn: () => api('/templates') });
  const n = s.nutrition;
  const complete = s.day.food_log_status === 'complete';
  return (
    <Card title="Food" right={n ? <span className="mono">{fmt0(n.totals.energy_kcal)} kcal</span> : null}>
      {n && <div className="small muted mono" style={{ marginBottom: 6 }}>P {fmt0(n.totals.protein_g)} g · F {fmt0(n.totals.fat_g)} g · C {fmt0(n.totals.carb_g)} g{n.items_missing_energy ? ` · ${n.items_missing_energy} item(s) without calorie data` : ''}</div>}
      {s.meals.map((m: any) => <MealView key={m.id} m={m} verdicts={verdictMap(s.plan)} />)}
      <div className="row" style={{ marginTop: 8 }}>
        <button className="btn sm" onClick={() => setAdding(true)}>+ Add food</button>
        <button className="btn sm" onClick={async () => {
          const r = await api<any[]>('/meals/copy-day', { body: { from: shiftDate(date, -1), to: date } });
          refreshAll();
          toast({ text: r.length ? `Copied ${r.length} meal(s) from yesterday` : 'Nothing logged yesterday', undo: r.length ? async () => { for (const m of r) await api(`/meals/${m.id}`, { method: 'DELETE' }); refreshAll(); } : undefined });
        }}>Copy yesterday</button>
        <label className="row small" style={{ marginLeft: 'auto' }}>
          <input type="checkbox" checked={complete} onChange={async (e) => { await api(`/day/${date}`, { method: 'PUT', body: { food_log_status: e.target.checked ? 'complete' : 'partial' } }); refreshAll(); }} />
          Day complete
        </label>
      </div>
      {!!templates?.length && (
        <div className="chips" style={{ marginTop: 8 }}>
          {templates.slice(0, 8).map((t) => (
            <button key={t.id} className="chip" onClick={async () => {
              const m = await api(`/templates/${t.id}/log`, { body: { ...when(date, isToday), slot: isToday ? slotNow() : null } });
              refreshAll();
              toast({ text: `Logged ${t.name}`, undo: async () => { await api(`/meals/${m.id}`, { method: 'DELETE' }); refreshAll(); } });
            }}>+ {t.name}</button>
          ))}
        </div>
      )}
      {adding && <FoodAdder s={s} date={date} isToday={isToday} onClose={() => setAdding(false)} />}
    </Card>
  );
}

const verdictMap = (p: any) => Object.fromEntries((p?.items ?? []).map((i: any) => [i.item_id, i]));

function MealView({ m, verdicts }: { m: any; verdicts: Record<string, any> }) {
  const toast = useToast();
  const [saving, setSaving] = useState(false);
  const [name, setName] = useState('');
  return (
    <div style={{ padding: '6px 0', borderTop: '1px solid var(--line)' }}>
      <div className="row small">
        <strong style={{ textTransform: 'capitalize' }}>{m.name ?? m.slot ?? 'Meal'}</strong>
        {m.time_precision === 'exact' && <span className="muted">{timeLabel(m.observed_at)}</span>}
        <span className="muted mono" style={{ marginLeft: 'auto' }}>{fmt0(m.totals.energy_kcal)} kcal</span>
        {!m.template_id && <button className="btn ghost sm" onClick={() => setSaving(!saving)}>Save as usual</button>}
        <button className="btn ghost sm danger" onClick={async () => { await api(`/meals/${m.id}`, { method: 'DELETE' }); refreshAll(); toast({ text: 'Meal removed', undo: async () => { await api(`/meals/${m.id}/restore`, { body: {} }); refreshAll(); } }); }}>×</button>
      </div>
      {saving && (
        <form className="row nowrap" style={{ margin: '6px 0' }} onSubmit={async (e) => { e.preventDefault(); await api(`/meals/${m.id}/save-template`, { body: { name } }); setSaving(false); refreshAll(); toast({ text: `Saved “${name}”. Type it any time to log this meal.` }); }}>
          <input type="text" placeholder="Name, e.g. usual breakfast" value={name} onChange={(e) => setName(e.target.value)} autoFocus />
          <button className="btn sm primary" disabled={!name.trim()}>Save</button>
        </form>
      )}
      <ul className="list small">
        {m.items.map((it: any) => <MealItemRow key={it.id} it={it} v={verdicts[it.id]} />)}
      </ul>
    </div>
  );
}

function MealItemRow({ it, v }: { it: any; v?: any }) {
  const [edit, setEdit] = useState(false);
  const [q, setQ] = useState(String(it.quantity));
  return (
    <li className="row nowrap" style={{ padding: '4px 0' }}>
      {edit ? (
        <form className="row nowrap" onSubmit={async (e) => { e.preventDefault(); await api(`/meal-items/${it.id}`, { method: 'PATCH', body: { quantity: Number(q), reason: 'correction' } }); setEdit(false); refreshAll(); }}>
          <input className="num-sm" type="number" step="any" value={q} onChange={(e) => setQ(e.target.value)} autoFocus />
          <button className="btn sm">OK</button>
        </form>
      ) : (
        <button className="btn ghost sm mono" onClick={() => setEdit(true)} style={{ color: 'inherit' }}>{it.quantity} {it.portion_label ? it.portion_label.replace(/^[\d.\s/]+/, '') : it.unit}</button>
      )}
      <span className="grow" style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={v?.reason}>
        {v && v.status !== 'on_plan' && <span style={{ color: v.status === 'off_plan' ? 'var(--bad)' : 'var(--warn)', marginRight: 4 }}>●</span>}{it.food_name}
      </span>
      <span className="muted mono">{fmt0(it.grams)} g · {fmt0(it.energy_kcal)}</span>
      <button className="btn ghost sm" onClick={async () => { await api(`/meal-items/${it.id}`, { method: 'DELETE' }); refreshAll(); }} aria-label="Remove">×</button>
    </li>
  );
}

function FoodAdder({ s, date, isToday, onClose }: { s: Summary; date: string; isToday: boolean; onClose: () => void }) {
  const toast = useToast();
  const [q, setQ] = useState('');
  const [food, setFood] = useState<any>(null);
  const [qty, setQty] = useState('1');
  const [portion, setPortion] = useState<string>('');
  const [slot, setSlot] = useState<string>(isToday ? slotNow() : 'dinner');
  const [error, setError] = useState<unknown>(null);
  const { data: hits } = useQuery<any[]>({ queryKey: ['foodsearch', q], queryFn: () => api(`/foods/search?q=${encodeURIComponent(q)}&limit=25`) });
  const pick = async (id: string) => {
    const f = await api(`/foods/${id}`);
    setFood(f);
    const count = f.portions.find((p: any) => ['each', 'piece', 'large', 'slice', 'medium'].includes(p.unit) || p.unit?.startsWith('item:'));
    setPortion(count ? `p:${count.id}` : 'u:oz');
  };
  const add = async () => {
    setError(null);
    try {
      const item = { food_id: food.id, quantity: Number(qty), ...(portion.startsWith('p:') ? { portion_id: portion.slice(2) } : { unit: portion.slice(2) }) };
      const existing = s.meals.find((m: any) => m.slot === slot && !m.template_id);
      const m = existing ? await api(`/meals/${existing.id}/items`, { body: [item] }) : await api('/meals', { body: { ...when(date, isToday), slot, items: [item] } });
      refreshAll();
      toast({ text: `Added ${food.name}` });
      void m;
      setFood(null);
      setQ('');
    } catch (e) {
      setError(e);
    }
  };
  return (
    <Sheet onClose={onClose}>
      <div className="row"><h3 className="grow" style={{ margin: 0 }}>Add food</h3><button className="btn ghost" onClick={onClose}>Done</button></div>
      <Chips options={SLOTS.map((x) => ({ value: x, label: x[0]!.toUpperCase() + x.slice(1) }))} value={slot} onChange={setSlot} />
      <div className="spacer" />
      {!food ? (
        <>
          <input type="search" placeholder="Search foods (your foods and recent first)" value={q} onChange={(e) => setQ(e.target.value)} autoFocus />
          {!q && <div className="tiny muted" style={{ marginTop: 6 }}>Recent</div>}
          <ul className="list">
            {(hits ?? []).map((h) => (
              <li key={h.id}><button className="btn ghost" style={{ textAlign: 'left', width: '100%', color: 'inherit', whiteSpace: 'normal' }} onClick={() => void pick(h.id)}>
                {h.name}{h.brand ? ` · ${h.brand}` : ''} <span className="muted small">{h.energy_kcal !== null ? `${fmt0(h.energy_kcal)} kcal/100 g` : ''} {h.origin !== 'usda' ? '· mine' : ''}{h.uses ? ` · used ${h.uses}×` : ''}</span>
              </button></li>
            ))}
          </ul>
        </>
      ) : (
        <div className="stack">
          <div><strong>{food.name}</strong> <button className="btn ghost sm" onClick={() => setFood(null)}>change</button></div>
          <div className="small muted">{food.revision?.energy_kcal !== null ? `${fmt0(food.revision?.energy_kcal)} kcal · P ${fmt1(food.revision?.protein_g)} · F ${fmt1(food.revision?.fat_g)} · C ${fmt1(food.revision?.carb_g)} per 100 g` : 'No calorie data'} · source: {food.dataset ?? food.origin}</div>
          <div className="row nowrap">
            <input className="num-sm" type="number" inputMode="decimal" step="any" value={qty} onChange={(e) => setQty(e.target.value)} />
            <select value={portion} onChange={(e) => setPortion(e.target.value)}>
              {food.portions.map((p: any) => <option key={p.id} value={`p:${p.id}`}>{p.label} ({fmt0(p.gram_weight)} g)</option>)}
              {['g', 'oz', 'lb'].map((u) => <option key={u} value={`u:${u}`}>{u}</option>)}
            </select>
            <button className="btn primary" onClick={() => void add()} disabled={!Number(qty)}>Add</button>
          </div>
          <ErrorText error={error} />
        </div>
      )}
    </Sheet>
  );
}

const VERDICT: Record<string, [string, string]> = {
  on_plan: ['On plan', 'on'], on_plan_with_questions: ['On plan, check items', 'warn'], probably_off_plan: ['Probably off plan', 'warn'],
  off_plan: ['Off plan', 'bad'], no_food_logged: ['No food logged', ''],
};

function PlanCard({ p }: { p: any }) {
  const toast = useToast();
  const [rule, setRule] = useState<string | null>(null);
  const t = p.totals;
  const [label, cls] = VERDICT[p.verdict] ?? [p.verdict, ''];
  const decide = async (foodId: string, status: 'on_plan' | 'off_plan') => {
    await api(`/plan/food/${foodId}`, { method: 'PUT', body: { plan_status: status } });
    refreshAll();
    toast({ text: 'Saved. This food will count that way from now on.' });
  };
  return (
    <Card title="Carnivore plan" right={<span className={`chip ${cls}`} style={{ padding: '3px 10px' }}>{label}</span>}>
      {p.healing && (
        <div className="small" style={{ marginBottom: 6 }}>
          <strong>Strict day {p.healing.day}</strong> · {p.healing.phase_label} <button className="btn ghost sm" onClick={() => setRule('healing_timeline')}>source</button>
        </div>
      )}
      {p.off_plan.map((o: any) => (
        <div key={o.item_id} className="small" style={{ color: 'var(--bad)' }}>● {o.food_name}: {o.reason}{o.certainty === 'inferred' ? ' (probably)' : ''} {o.rule_ids[0] && <button className="btn ghost sm" onClick={() => setRule(o.rule_ids[0])}>why</button>}</div>
      ))}
      {p.questions.map((o: any) => (
        <div key={o.item_id} className="small" style={{ color: 'var(--warn)' }}>
          ● {o.food_name}: {o.reason}
          {o.status === 'not_covered' && <span> <button className="btn sm" onClick={() => void decide(o.food_id, 'on_plan')}>Count as on plan</button> <button className="btn sm" onClick={() => void decide(o.food_id, 'off_plan')}>Off plan</button></span>}
        </div>
      ))}
      {p.flags.map((f: any) => <div key={f.text} className="small" style={{ color: 'var(--warn)' }}>● {f.text} <button className="btn ghost sm" onClick={() => setRule(f.rule_id)}>why</button></div>)}
      {t.kcal > 0 && (
        <div className="small muted mono" style={{ marginTop: 6 }}>
          Linoleic: off-plan {t.linoleic_off_plan_pct_kcal === null ? '—' : `${t.linoleic_off_plan_pct_kcal.toFixed(1)}%`} kcal (≤ 2%) · whole-food {fmt1(t.linoleic_whole_food_g)} g · Stearic {fmt1(t.stearic_g)} g · Oleic {fmt1(t.oleic_g)} g · Butyric {fmt1(t.butyric_g)} g · EPA+DHA {fmt0(t.epa_dha_g * 1000)} mg · Net carbs {fmt0(t.net_carb_g)} g
        </div>
      )}
      {p.caveats.map((c: string) => <div key={c} className="tiny muted">{c}</div>)}
      <div className="tiny muted" style={{ marginTop: 4 }}>Rules from your research · <button className="btn ghost sm" onClick={() => setRule('*')}>all rules</button></div>
      {rule && <RuleSheet ruleId={rule} onClose={() => setRule(null)} />}
    </Card>
  );
}

function RuleSheet({ ruleId, onClose }: { ruleId: string; onClose: () => void }) {
  const { data } = useQuery<any>({ queryKey: ['plan'], queryFn: () => api('/plan') });
  const rules = (data?.rules ?? []).filter((r: any) => ruleId === '*' || r.id === ruleId);
  return (
    <Sheet onClose={onClose}>
      {rules.map((r: any) => (
        <div key={r.id} style={{ marginBottom: 14 }}>
          <h3 style={{ margin: '0 0 4px' }}>{r.title}</h3>
          <div className="small">{r.statement}</div>
          {r.user_decision && <div className="tiny muted">Your decision ({r.user_decision.date}): {r.user_decision.text}</div>}
          {r.citations.map((c: any) => <Citation key={c.quote} c={c} />)}
        </div>
      ))}
      <button className="btn" onClick={onClose}>Close</button>
    </Sheet>
  );
}

function Citation({ c }: { c: any }) {
  const [open, setOpen] = useState(false);
  const { data } = useQuery<any>({ queryKey: ['passage', c.located?.chunk_id], queryFn: () => api(`/research/passages/${c.located.chunk_id}`), enabled: open && !!c.located });
  return (
    <div className="small" style={{ borderLeft: '3px solid var(--accent)', padding: '4px 8px', margin: '6px 0', background: 'var(--bg)' }}>
      “{c.quote}”
      <div className="tiny muted">{c.located ? `${c.located.title} › ${c.located.heading_path.split(' › ').slice(1).join(' › ')}` : `Not found in imported documents (${c.doc_key})`}
        {c.located && <button className="btn ghost sm" onClick={() => setOpen(!open)}>{open ? 'hide' : 'read passage'}</button>}</div>
      {open && data && <div className="tiny" style={{ whiteSpace: 'pre-wrap', marginTop: 4 }}>{data.text}</div>}
    </div>
  );
}

function SymptomCard({ s, date, isToday }: { s: Summary; date: string; isToday: boolean }) {
  const [openId, setOpenId] = useState<string | null>(null);
  const [more, setMore] = useState(false);
  const toast = useToast();
  const types = s.symptom_types.filter((t: any) => more || t.pinned || s.symptom_latest[t.id]);
  const record = async (t: any, severity: number) => {
    const r = await api('/obs/symptom', { body: { symptom_type_id: t.id, present: severity > 0, severity, ...when(date, isToday) } });
    setOpenId(null);
    refreshAll();
    toast({ text: `${t.name}: ${severity === 0 ? 'none' : severity + '/10'}`, undo: async () => { await api(`/obs/symptom/${r.id}`, { method: 'DELETE' }); refreshAll(); } });
  };
  return (
    <Card title="How are you?" right={<span>0 = none · 10 = worst</span>}>
      <ul className="list">
        {types.map((t: any) => {
          const cur = s.symptom_latest[t.id];
          return (
            <li key={t.id}>
              <button className="row nowrap btn ghost" style={{ width: '100%', color: 'inherit', padding: 0 }} onClick={() => setOpenId(openId === t.id ? null : t.id)}>
                <span className="grow" style={{ textAlign: 'left' }}>{t.name}</span>
                <span className={`chip ${cur ? (cur.present ? (cur.severity ?? 5) >= 6 ? 'bad' : 'warn' : 'on') : ''}`}>{cur ? (cur.present ? (cur.severity !== null ? `${cur.severity}/10` : 'yes') : 'none') : '—'}</span>
              </button>
              {openId === t.id && <div style={{ marginTop: 8 }}><Scale value={cur?.severity ?? null} onPick={(n) => void record(t, n)} /></div>}
            </li>
          );
        })}
      </ul>
      <button className="btn ghost sm" onClick={() => setMore(!more)}>{more ? 'Fewer' : 'More symptoms…'}</button>
    </Card>
  );
}

function BowelCard({ s, date, isToday }: { s: Summary; date: string; isToday: boolean }) {
  const toast = useToast();
  const last = s.last_bowel_movement;
  const hoursAgo = last && last.time_precision === 'exact' ? (Date.now() - Date.parse(last.observed_at)) / 3600_000 : null;
  return (
    <Card title="Bowel" right={last ? `last: ${hoursAgo !== null ? (hoursAgo < 48 ? `${Math.round(hoursAgo)} h ago` : `${fmt1(hoursAgo / 24)} days ago`) : last.local_date}` : 'none recorded'}>
      <div className="row">
        <button className="btn sm" onClick={async () => {
          const r = await api('/obs/bowel', { body: { ...when(date, isToday) } });
          refreshAll();
          toast({ text: 'Bowel movement logged', undo: async () => { await api(`/obs/bowel/${r.id}`, { method: 'DELETE' }); refreshAll(); } });
        }}>+ Bowel movement{isToday ? ' now' : ''}</button>
      </div>
      {s.bowel.map((b: any) => (
        <div key={b.id} className="stack" style={{ marginTop: 8 }}>
          <div className="small">{b.time_precision === 'exact' ? timeLabel(b.observed_at) : 'Time unknown'} <span className="muted">· details optional</span></div>
          <div className="row tiny muted">Bristol type
            <div className="chips">{[1, 2, 3, 4, 5, 6, 7].map((n) => (
              <button key={n} className={`chip ${b.bristol === n ? 'on' : ''}`} style={{ padding: '4px 10px' }} onClick={async () => { await api(`/obs/bowel/${b.id}`, { method: 'PATCH', body: { bristol: n } }); refreshAll(); }}>{n}</button>
            ))}</div>
          </div>
          <div className="chips">
            {([['straining', 'Straining'], ['incomplete', 'Incomplete'], ['urgency', 'Urgent']] as const).map(([k, l]) => (
              <button key={k} className={`chip ${b[k] ? 'on' : ''}`} onClick={async () => { await api(`/obs/bowel/${b.id}`, { method: 'PATCH', body: { [k]: !b[k] } }); refreshAll(); }}>{l}</button>
            ))}
            <button className={`chip ${b.blood && b.blood !== 'none' ? 'bad' : ''}`} onClick={async () => { await api(`/obs/bowel/${b.id}`, { method: 'PATCH', body: { blood: b.blood === 'trace' ? 'visible' : b.blood === 'visible' ? 'none' : 'trace' } }); refreshAll(); }}>Blood: {b.blood ?? '—'}</button>
          </div>
        </div>
      ))}
      <details className="collapse tiny muted" style={{ marginTop: 6 }}><summary>Bristol scale</summary>1 hard lumps · 2 lumpy sausage · 3 cracked sausage · 4 smooth soft sausage · 5 soft blobs · 6 mushy · 7 watery</details>
    </Card>
  );
}

function NumberObs({ label, value, onSave, step = '1', suffix }: { label: string; value: number | null | undefined; onSave: (n: number) => Promise<void>; step?: string; suffix?: string }) {
  const [v, setV] = useState('');
  useEffect(() => setV(value === null || value === undefined ? '' : String(value)), [value]);
  return (
    <form className="row nowrap" onSubmit={async (e) => { e.preventDefault(); if (v !== '' && Number(v) !== value) await onSave(Number(v)); }}>
      <span className="small muted" style={{ width: 120 }}>{label}</span>
      <input className="num" type="number" inputMode="decimal" step={step} value={v} onChange={(e) => setV(e.target.value)} onBlur={async () => { if (v !== '' && Number(v) !== value) await onSave(Number(v)); }} />
      {suffix && <span className="small muted">{suffix}</span>}
    </form>
  );
}

const ADHERENCE = [{ value: 'on_plan', label: 'On plan' }, { value: 'minor_deviation', label: 'Minor slip' }, { value: 'off_plan', label: 'Off plan' }] as const;

function DayCard({ s, date, isToday }: { s: Summary; date: string; isToday: boolean }) {
  const toast = useToast();
  const [reasons, setReasons] = useState<string[]>([]);
  const [why, setWhy] = useState('');
  const act = (m: string) => s.activity[m]?.value;
  const saveAct = (metric: string) => async (value: number) => {
    await api('/obs/activity', { body: { metric, value, ...when(date, isToday) } });
    refreshAll();
    toast({ text: 'Saved' });
  };
  const deviated = s.day.adherence === 'off_plan' || s.day.adherence === 'minor_deviation';
  return (
    <Card title="Day" right={s.phase ? `${s.phase.phase_name} since ${s.phase.start_date}` : null}>
      <Chips options={[...ADHERENCE]} value={s.day.adherence} onChange={async (v) => { await api(`/day/${date}`, { method: 'PUT', body: { adherence: v } }); refreshAll(); }} />
      {deviated && !s.deviations.length && (
        <div className="stack" style={{ marginTop: 8 }}>
          <div className="small muted">What made it hard? (optional — this is data, not judgment)</div>
          <Chips multi options={DEVIATION_REASONS.map((r) => ({ value: r, label: r.replace(/_/g, ' ') }))} value={reasons} onChange={(r) => setReasons(reasons.includes(r) ? reasons.filter((x) => x !== r) : [...reasons, r])} />
          <input type="text" placeholder="Anything else? (optional)" value={why} onChange={(e) => setWhy(e.target.value)} />
          <div><button className="btn sm" onClick={async () => { await api('/obs/deviation', { body: { reasons, description: why || null, ...when(date, isToday) } }); setReasons([]); setWhy(''); refreshAll(); toast({ text: 'Noted' }); }}>Save</button></div>
        </div>
      )}
      {s.deviations.map((d: any) => <div key={d.id} className="small muted" style={{ marginTop: 6 }}>Reasons: {JSON.parse(d.reasons).join(', ').replace(/_/g, ' ') || '—'}{d.description ? ` · ${d.description}` : ''}</div>)}
      <hr />
      <div className="stack">
        <NumberObs label="Steps" value={act('steps')} onSave={saveAct('steps')} />
        <NumberObs label="Exercise" value={act('exercise_minutes')} onSave={saveAct('exercise_minutes')} suffix="min" />
        <NumberObs label="Sleep" value={s.context.sleep_hours?.value_num} step="0.25" suffix="hours" onSave={async (v) => { await api('/obs/context', { body: { kind: 'sleep_hours', value_num: v, ...when(date, isToday) } }); refreshAll(); }} />
      </div>
      <details className="collapse small" style={{ marginTop: 8 }}>
        <summary>More (work, active calories)</summary>
        <div className="stack" style={{ marginTop: 6 }}>
          <NumberObs label="Active kcal (watch)" value={act('active_kcal')} onSave={saveAct('active_kcal')} />
          <div className="small muted">Work / day type</div>
          <Chips options={[{ value: 'day_off', label: 'Day off' }, { value: 'mostly_driving', label: 'Mostly driving' }, { value: 'desk', label: 'Desk' }, { value: 'on_feet', label: 'On my feet' }, { value: 'physically_demanding', label: 'Physically demanding' }]}
            value={s.context.work_day?.value_text ?? null} onChange={async (v) => { await api('/obs/context', { body: { kind: 'work_day', value_text: v, ...when(date, isToday) } }); refreshAll(); }} />
          <NumberObs label="Shift length" value={s.context.shift_hours?.value_num} step="0.5" suffix="hours" onSave={async (v) => { await api('/obs/context', { body: { kind: 'shift_hours', value_num: v, ...when(date, isToday) } }); refreshAll(); }} />
        </div>
      </details>
    </Card>
  );
}

function NotesCard({ s, date, isToday }: { s: Summary; date: string; isToday: boolean }) {
  const [t, setT] = useState('');
  return (
    <Card title="Notes">
      {s.notes.map((n: any) => <p key={n.id} className="small" style={{ margin: '0 0 6px', whiteSpace: 'pre-wrap' }}>{n.time_precision === 'exact' && <span className="muted">{timeLabel(n.observed_at)} · </span>}{n.text}</p>)}
      <form className="stack" onSubmit={async (e) => { e.preventDefault(); await api('/obs/note', { body: { text: t, ...when(date, isToday) } }); setT(''); refreshAll(); }}>
        <textarea placeholder="Anything worth remembering…" value={t} onChange={(e) => setT(e.target.value)} rows={2} />
        {t.trim() && <div><button className="btn sm">Save note</button></div>}
      </form>
    </Card>
  );
}
