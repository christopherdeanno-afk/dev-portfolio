import { Fragment, useEffect, useState, type ReactNode } from 'react';
import { useQuery } from '@tanstack/react-query';
import { api, refreshAll } from '../api.ts';
import { Chips, ErrorText, fmt0, fmt1, useToast } from '../ui.tsx';

function Section({ title, children, open }: { title: string; children: ReactNode; open?: boolean }) {
  return (
    <details className="card collapse" open={open}>
      <summary>{title}</summary>
      <div style={{ marginTop: 10 }}>{children}</div>
    </details>
  );
}

const Field = ({ label, children }: { label: string; children: ReactNode }) => (
  <label className="row nowrap" style={{ marginBottom: 8 }}><span className="small muted" style={{ width: 150, flex: 'none' }}>{label}</span><span className="grow">{children}</span></label>
);

export function Settings({ local }: { local: boolean }) {
  return (
    <div>
      <h2 style={{ margin: '4px 0 10px' }}>Settings</h2>
      <Profile />
      {local && <PhoneAccess />}
      <ResearchLibrary />
      <Foods local={local} />
      <Symptoms />
      <Phases />
      <Medications />
      <Labs />
      <Backups />
      <Methods />
      {local && <McpConnections />}
      <Intelligence />
      <Diagnostics />
    </div>
  );
}

function Profile() {
  const toast = useToast();
  const { data: s } = useQuery<any>({ queryKey: ['settings'], queryFn: () => api('/settings') });
  const [f, setF] = useState<any>(null);
  const [error, setError] = useState<unknown>(null);
  useEffect(() => { if (s) setF({ ...s, ft: s['profile.height_in'] ? Math.floor(s['profile.height_in'] / 12) : '', inch: s['profile.height_in'] ? s['profile.height_in'] % 12 : '' }); }, [s]);
  if (!f) return null;
  const set = (k: string) => (e: any) => setF({ ...f, [k]: e.target.value });
  const save = async () => {
    setError(null);
    try {
      const height = f.ft !== '' ? Number(f.ft) * 12 + Number(f.inch || 0) : null;
      await api('/settings', { method: 'PATCH', body: {
        'profile.name': f['profile.name'] || null, 'profile.sex': f['profile.sex'] || null, 'profile.birth_date': f['profile.birth_date'] || null,
        'profile.height_in': height, 'goal.total_loss_lb': Number(f['goal.total_loss_lb']),
        'goal.baseline_weight_lb': f['goal.baseline_weight_lb'] ? Number(f['goal.baseline_weight_lb']) : null,
        'goal.baseline_date': f['goal.baseline_weight_lb'] ? f['goal.baseline_date'] || null : null, 'app.timezone': f['app.timezone'],
      } });
      refreshAll();
      toast({ text: 'Settings saved' });
    } catch (e) { setError(e); }
  };
  return (
    <Section title="Profile & goal">
      <p className="tiny muted" style={{ marginTop: 0 }}>Sex, birth date and height are used only as inputs to resting-energy equations.</p>
      <Field label="Name"><input type="text" value={f['profile.name'] ?? ''} onChange={set('profile.name')} /></Field>
      <Field label="Sex (for equations)"><select value={f['profile.sex'] ?? ''} onChange={set('profile.sex')}><option value="">—</option><option value="male">Male</option><option value="female">Female</option></select></Field>
      <Field label="Birth date"><input type="date" value={f['profile.birth_date'] ?? ''} onChange={set('profile.birth_date')} /></Field>
      <Field label="Height"><span className="row nowrap"><input className="num-sm" type="number" value={f.ft} onChange={set('ft')} /> ft <input className="num-sm" type="number" value={f.inch} onChange={set('inch')} /> in</span></Field>
      <Field label="Total loss goal (lb)"><input className="num" type="number" value={f['goal.total_loss_lb']} onChange={set('goal.total_loss_lb')} /></Field>
      <Field label="Starting weight (lb)"><input className="num" type="number" step="0.1" placeholder="first weigh-in" value={f['goal.baseline_weight_lb'] ?? ''} onChange={set('goal.baseline_weight_lb')} /></Field>
      {f['goal.baseline_weight_lb'] && <Field label="Starting date"><input type="date" value={f['goal.baseline_date'] ?? ''} onChange={set('goal.baseline_date')} /></Field>}
      <Field label="Time zone"><input type="text" value={f['app.timezone']} onChange={set('app.timezone')} /></Field>
      <ErrorText error={error} />
      <button className="btn primary" onClick={() => void save()}>Save</button>
      <BmrInfo />
    </Section>
  );
}

function BmrInfo() {
  const { data } = useQuery<any>({ queryKey: ['bmr'], queryFn: () => api('/energy/bmr') });
  if (!data) return null;
  if (!data.available) return <p className="tiny muted">Resting-energy estimates need: {data.missing.join(', ')}.</p>;
  return (
    <div className="small" style={{ marginTop: 12 }}>
      <strong>Resting energy (population estimates)</strong>
      <ul style={{ margin: '4px 0 0 18px', padding: 0 }}>{data.priors.map((p: any) => <li key={p.method}>{p.method.replace(/_/g, ' ')}: ~{fmt0(Math.round(p.kcal_per_day / 10) * 10)} kcal/day</li>)}</ul>
      <div className="tiny muted">{data.note}</div>
    </div>
  );
}

function PhoneAccess() {
  const { data: s } = useQuery<any>({ queryKey: ['settings'], queryFn: () => api('/settings') });
  const { data: devices } = useQuery<any[]>({ queryKey: ['devices'], queryFn: () => api('/devices') });
  const [pair, setPair] = useState<any>(null);
  if (!s) return null;
  const enabled = s['access.lan_enabled'];
  return (
    <Section title="iPhone / other devices">
      <label className="row small"><input type="checkbox" checked={enabled} onChange={async (e) => { await api('/settings', { method: 'PATCH', body: { 'access.lan_enabled': e.target.checked } }); refreshAll(); }} /> Allow access from devices on my home network</label>
      {enabled && (
        <div className="stack" style={{ marginTop: 8 }}>
          <button className="btn" onClick={async () => setPair(await api('/pairing/start', { body: {} }))}>Pair a phone</button>
          {pair && (
            <div className="card" style={{ background: 'var(--bg)' }}>
              <ol className="small" style={{ margin: 0, paddingLeft: 18 }}>
                <li>On the iPhone (same Wi-Fi), open Safari and go to:<br />{pair.urls.map((u: string) => <strong key={u} className="mono">{u}<br /></strong>)}</li>
                <li>Enter this code: <span className="big mono">{pair.code}</span> (valid 10 minutes)</li>
                <li>Then tap Share → <em>Add to Home Screen</em> to use it like an app.</li>
              </ol>
            </div>
          )}
          <div className="small"><strong>Paired devices</strong></div>
          <ul className="list small">{(devices ?? []).map((d) => (
            <li key={d.id} className="row"><span className="grow">{d.name} <span className="muted">· paired {d.created_at.slice(0, 10)}{d.last_seen_at ? ` · last seen ${d.last_seen_at.slice(0, 10)}` : ''}</span></span>
              {d.revoked_at ? <span className="muted">revoked</span> : <button className="btn sm danger" onClick={async () => { await api(`/devices/${d.id}`, { method: 'DELETE' }); refreshAll(); }}>Revoke</button>}</li>
          ))}</ul>
          <p className="tiny muted">The phone talks directly to this computer; nothing goes through the internet. Away from home this needs a private network such as Tailscale.</p>
        </div>
      )}
    </Section>
  );
}

function Foods({ local }: { local: boolean }) {
  const toast = useToast();
  const { data: status } = useQuery<any>({ queryKey: ['usda'], queryFn: () => api('/usda/status') });
  const { data: job } = useQuery<any>({ queryKey: ['usda-job'], queryFn: () => api('/usda/job'), refetchInterval: (q) => (q.state.data?.running ? 1500 : false) });
  const { data: aliases } = useQuery<any[]>({ queryKey: ['aliases'], queryFn: () => api('/aliases') });
  const { data: templates } = useQuery<any[]>({ queryKey: ['templates'], queryFn: () => api('/templates') });
  const total = status?.datasets.reduce((a: number, d: any) => a + d.foods, 0) ?? 0;
  return (
    <Section title="Foods, saved meals & phrases" open={total === 0}>
      <div className="small"><strong>USDA FoodData Central</strong> <span className="muted">· public-domain reference data, stored locally</span></div>
      <ul className="list small">{status?.datasets.map((d: any) => <li key={d.key}>{d.label}: {fmt0(d.foods)} foods{d.last ? ` · ${d.last.status} ${d.last.finished_at?.slice(0, 10) ?? ''}` : ''}</li>)}</ul>
      {local && <button className="btn sm" disabled={job?.running} onClick={async () => { await api('/usda/import', { body: {} }); refreshAll(); }}>{job?.running ? 'Importing…' : total ? 'Re-check for updates' : 'Download & import USDA foods (~17 MB, about a minute)'}</button>}
      {job && job.log.length > 0 && <pre className="tiny muted" style={{ whiteSpace: 'pre-wrap' }}>{job.log.slice(-6).join('\n')}</pre>}
      <hr />
      <CustomFood />
      <hr />
      <div className="small"><strong>Saved meals</strong> <span className="muted">· type the name to log</span></div>
      <ul className="list small">{(templates ?? []).map((t) => (
        <li key={t.id} className="row"><span className="grow">{t.name} <span className="muted">· {t.items.map((i: any) => `${i.quantity} ${i.unit} ${i.food_name}`).join(', ')}</span></span>
          <button className="btn sm ghost danger" onClick={async () => { await api(`/templates/${t.id}/archive`, { body: {} }); refreshAll(); }}>Remove</button></li>
      ))}</ul>
      <div className="small"><strong>Remembered phrases</strong></div>
      <ul className="list small">{(aliases ?? []).map((a) => (
        <li key={a.id} className="row"><span className="grow">“{a.phrase}” → {a.food_name ?? a.template_name}{a.default_quantity ? ` (${a.default_quantity} ${a.default_unit ?? ''})` : ''} <span className="muted">· used {a.use_count}×</span></span>
          <button className="btn sm ghost danger" onClick={async () => { await api(`/aliases/${a.id}`, { method: 'DELETE' }); refreshAll(); toast({ text: 'Forgotten' }); }}>Forget</button></li>
      ))}</ul>
    </Section>
  );
}

function CustomFood() {
  const toast = useToast();
  const empty = { name: '', brand: '', basis: '100', energy_kcal: '', protein_g: '', fat_g: '', carb_g: '', portion: '', portion_g: '' };
  const [f, setF] = useState(empty);
  const [error, setError] = useState<unknown>(null);
  const set = (k: keyof typeof empty) => (e: any) => setF({ ...f, [k]: e.target.value });
  const n = (v: string) => (v === '' ? null : Number(v));
  return (
    <details className="collapse small">
      <summary>Add a custom food (from a label)</summary>
      <div className="stack" style={{ marginTop: 8 }}>
        <input type="text" placeholder="Name" value={f.name} onChange={set('name')} />
        <input type="text" placeholder="Brand (optional)" value={f.brand} onChange={set('brand')} />
        <div className="row nowrap">Values per <input className="num-sm" type="number" value={f.basis} onChange={set('basis')} /> g (label serving size)</div>
        <div className="row">
          <input className="num" type="number" placeholder="kcal" value={f.energy_kcal} onChange={set('energy_kcal')} />
          <input className="num" type="number" placeholder="protein g" value={f.protein_g} onChange={set('protein_g')} />
          <input className="num" type="number" placeholder="fat g" value={f.fat_g} onChange={set('fat_g')} />
          <input className="num" type="number" placeholder="carb g" value={f.carb_g} onChange={set('carb_g')} />
        </div>
        <div className="row nowrap"><input type="text" placeholder="Portion name, e.g. 1 patty (optional)" value={f.portion} onChange={set('portion')} /><input className="num-sm" type="number" placeholder="g" value={f.portion_g} onChange={set('portion_g')} /></div>
        <ErrorText error={error} />
        <div><button className="btn sm primary" disabled={!f.name} onClick={async () => {
          setError(null);
          try {
            await api('/foods', { body: { name: f.name, brand: f.brand || null, basis_grams: Number(f.basis), source: 'label', nutrients: { energy_kcal: n(f.energy_kcal), protein_g: n(f.protein_g), fat_g: n(f.fat_g), carb_g: n(f.carb_g) }, portions: f.portion && f.portion_g ? [{ label: f.portion, gram_weight: Number(f.portion_g) }] : [] } });
            setF(empty); refreshAll(); toast({ text: 'Food added' });
          } catch (e) { setError(e); }
        }}>Add food</button></div>
      </div>
    </details>
  );
}

function ResearchLibrary() {
  const toast = useToast();
  const { data: docs } = useQuery<any[]>({ queryKey: ['research'], queryFn: () => api('/research') });
  const { data: plan } = useQuery<any>({ queryKey: ['plan'], queryFn: () => api('/plan') });
  const [busy, setBusy] = useState(false);
  const upload = async (files: FileList) => {
    setBusy(true);
    try {
      for (const f of Array.from(files)) {
        const r = await api('/research', { raw: f, headers: { 'content-type': 'application/octet-stream', 'x-file-name': encodeURIComponent(f.name) } });
        toast({ text: `${f.name}: ${r.status.replace('_', ' ')} (${r.chunks} passages)` });
      }
      refreshAll();
    } finally { setBusy(false); }
  };
  const cites = (plan?.rules ?? []).flatMap((r: any) => r.citations);
  const verified = cites.filter((c: any) => c.located).length;
  return (
    <Section title="Research library & plan" open={!docs?.length}>
      <p className="tiny muted" style={{ marginTop: 0 }}>Your research is the foundation of your plan. Originals are stored unchanged. Changing a file and importing it again keeps the old version too.</p>
      <ul className="list small">{(docs ?? []).map((d) => (
        <li key={d.id} className="row nowrap"><span className="grow">{d.title} <span className="muted tiny">· v{d.version} · {d.chunks} passages</span></span>
          <select value={d.role} style={{ width: 'auto' }} onChange={async (e) => { await api(`/research/${d.id}`, { method: 'PATCH', body: { role: e.target.value } }); refreshAll(); }}>
            <option value="foundational">Foundational</option><option value="core">Core</option><option value="context">Context</option>
          </select></li>
      ))}</ul>
      <label className="small">Add documents (.txt, .md): <input type="file" multiple accept=".txt,.md,text/plain,text/markdown" disabled={busy} onChange={(e) => e.target.files && void upload(e.target.files)} /></label>
      {plan && (
        <div style={{ marginTop: 10 }}>
          <div className="small"><strong>Plan: strict carnivore</strong> <span className="muted tiny">({plan.version} · {verified}/{cites.length} citations found in your documents)</span></div>
          <ul className="list small">{plan.rules.map((r: any) => <li key={r.id}><strong>{r.title}.</strong> {r.statement}{r.user_decision && <span className="muted"> (your decision, {r.user_decision.date})</span>}</li>)}</ul>
        </div>
      )}
    </Section>
  );
}

function Symptoms() {
  const { data: types } = useQuery<any[]>({ queryKey: ['symptom-types'], queryFn: () => api('/symptom-types') });
  const [name, setName] = useState('');
  const patch = async (id: string, body: any) => { await api(`/symptom-types/${id}`, { method: 'PATCH', body }); refreshAll(); };
  return (
    <Section title="Symptoms">
      <p className="tiny muted" style={{ marginTop: 0 }}>Pinned symptoms show on Today. Words listed are recognised when you type them.</p>
      <ul className="list small">{(types ?? []).map((t) => (
        <li key={t.id} className="row"><span className="grow" style={{ opacity: t.archived_at ? 0.5 : 1 }}>{t.name} <span className="muted tiny">{t.aliases.slice(0, 5).join(', ')}</span></span>
          <button className={`chip ${t.pinned ? 'on' : ''}`} onClick={() => void patch(t.id, { pinned: !t.pinned })}>{t.pinned ? 'Pinned' : 'Pin'}</button>
          <button className="btn sm ghost" onClick={() => void patch(t.id, { archived: !t.archived_at })}>{t.archived_at ? 'Restore' : 'Hide'}</button></li>
      ))}</ul>
      <form className="row nowrap" onSubmit={async (e) => { e.preventDefault(); await api('/symptom-types', { body: { name, pinned: true } }); setName(''); refreshAll(); }}>
        <input type="text" placeholder="Add a symptom to track" value={name} onChange={(e) => setName(e.target.value)} /><button className="btn sm" disabled={!name.trim()}>Add</button>
      </form>
    </Section>
  );
}

function Phases() {
  const { data: phases } = useQuery<any[]>({ queryKey: ['phases'], queryFn: () => api('/phases') });
  const { data: types } = useQuery<any[]>({ queryKey: ['phase-types'], queryFn: () => api('/phase-types') });
  const [f, setF] = useState({ phase_type_id: 'strict_carnivore', start_date: new Date().toISOString().slice(0, 10), end_date: '', note: '', historical: false });
  const [error, setError] = useState<unknown>(null);
  const [newType, setNewType] = useState('');
  return (
    <Section title="Diet phases">
      <p className="tiny muted" style={{ marginTop: 0 }}>Label periods of your diet. Phases never overlap; starting a new one ends the previous. Use “past period” for the earlier carnivore months, recorded as your own recollection.</p>
      <ul className="list small">{(phases ?? []).map((p) => (
        <li key={p.id} className="row"><span className="grow">{p.phase_name}: {p.start_date} → {p.end_date ?? 'now'} <span className="muted">{p.source_type === 'historical_self_report' ? '· recalled' : ''}{p.note ? ` · ${p.note}` : ''}</span></span>
          <button className="btn sm ghost danger" onClick={async () => { await api(`/phases/${p.id}`, { method: 'DELETE' }); refreshAll(); }}>Delete</button></li>
      ))}</ul>
      <div className="stack">
        <Chips options={(types ?? []).map((t) => ({ value: t.id, label: t.name }))} value={f.phase_type_id} onChange={(v) => setF({ ...f, phase_type_id: v })} />
        <div className="row nowrap"><span className="small muted">From</span><input type="date" value={f.start_date} onChange={(e) => setF({ ...f, start_date: e.target.value })} /><span className="small muted">to</span><input type="date" value={f.end_date} onChange={(e) => setF({ ...f, end_date: e.target.value })} /></div>
        <input type="text" placeholder="Note (optional)" value={f.note} onChange={(e) => setF({ ...f, note: e.target.value })} />
        <label className="row small"><input type="checkbox" checked={f.historical} onChange={(e) => setF({ ...f, historical: e.target.checked })} /> Past period from memory (not recorded at the time)</label>
        <ErrorText error={error} />
        <div><button className="btn sm primary" onClick={async () => {
          setError(null);
          try { await api('/phases', { body: { phase_type_id: f.phase_type_id, start_date: f.start_date, end_date: f.end_date || null, note: f.note || null, source_type: f.historical ? 'historical_self_report' : 'structured_entry' } }); refreshAll(); } catch (e) { setError(e); }
        }}>Add phase</button></div>
        <form className="row nowrap" onSubmit={async (e) => { e.preventDefault(); await api('/phase-types', { body: { name: newType } }); setNewType(''); refreshAll(); }}>
          <input type="text" placeholder="New phase type name" value={newType} onChange={(e) => setNewType(e.target.value)} /><button className="btn sm" disabled={!newType.trim()}>Add type</button>
        </form>
      </div>
    </Section>
  );
}

function Medications() {
  const { data: meds } = useQuery<any[]>({ queryKey: ['meds'], queryFn: () => api('/medications') });
  const [name, setName] = useState('');
  const [kind, setKind] = useState('supplement');
  const [ev, setEv] = useState<{ id: string; event: string } | null>(null);
  return (
    <Section title="Medications & supplements">
      <p className="tiny muted" style={{ marginTop: 0 }}>Starts, stops and dose changes matter: they can explain symptom or weight changes that diet would otherwise get credit for.</p>
      <ul className="list small">{(meds ?? []).map((m) => (
        <li key={m.id}>
          <div className="row"><span className="grow">{m.name} <span className="muted">· {m.kind}{m.last_event ? ` · ${m.last_event} ${m.last_event_date}` : ''}</span></span>
            <button className="btn sm" onClick={() => setEv({ id: m.id, event: m.last_event && m.last_event !== 'stop' ? 'change' : 'start' })}>Log change</button></div>
          {ev && ev.id === m.id && <MedEventForm medId={m.id} initial={ev.event} onDone={() => setEv(null)} />}
        </li>
      ))}</ul>
      <form className="row nowrap" onSubmit={async (e) => { e.preventDefault(); await api('/medications', { body: { name, kind } }); setName(''); refreshAll(); }}>
        <input type="text" placeholder="Name" value={name} onChange={(e) => setName(e.target.value)} />
        <select value={kind} onChange={(e) => setKind(e.target.value)} style={{ width: 'auto' }}><option value="supplement">Supplement</option><option value="medication">Medication</option></select>
        <button className="btn sm" disabled={!name.trim()}>Add</button>
      </form>
    </Section>
  );
}

function MedEventForm({ medId, initial, onDone }: { medId: string; initial: string; onDone: () => void }) {
  const [ev, setEv] = useState({ event: initial, amount: '', unit: '', frequency: '', date: new Date().toISOString().slice(0, 10) });
  return (
    <div className="stack" style={{ marginTop: 6 }}>
      <Chips options={[{ value: 'start', label: 'Start' }, { value: 'change', label: 'Change' }, { value: 'stop', label: 'Stop' }]} value={ev.event} onChange={(v) => setEv({ ...ev, event: v })} />
      <div className="row nowrap"><input className="num-sm" type="number" placeholder="amt" value={ev.amount} onChange={(e) => setEv({ ...ev, amount: e.target.value })} /><input className="num-sm" type="text" placeholder="unit" value={ev.unit} onChange={(e) => setEv({ ...ev, unit: e.target.value })} /><input type="text" placeholder="how often" value={ev.frequency} onChange={(e) => setEv({ ...ev, frequency: e.target.value })} /></div>
      <input type="date" value={ev.date} onChange={(e) => setEv({ ...ev, date: e.target.value })} />
      <div><button className="btn sm primary" onClick={async () => { await api('/obs/medication_event', { body: { medication_id: medId, event: ev.event, amount: ev.amount ? Number(ev.amount) : null, unit: ev.unit || null, frequency: ev.frequency || null, local_date: ev.date } }); onDone(); refreshAll(); }}>Save</button></div>
    </div>
  );
}

function Labs() {
  const toast = useToast();
  const { data: labs } = useQuery<any[]>({ queryKey: ['labs'], queryFn: () => api('/obs/lab_result?limit=200') });
  const empty = { test_name: '', value: '', unit: '', ref_low: '', ref_high: '', date: new Date().toISOString().slice(0, 10), lab: '' };
  const [f, setF] = useState(empty);
  const [reportSha, setReportSha] = useState<string | null>(null);
  const [error, setError] = useState<unknown>(null);
  const set = (k: keyof typeof empty) => (e: any) => setF({ ...f, [k]: e.target.value });
  const upload = async (file: File) => {
    const b = await api('/blobs', { raw: file, headers: { 'content-type': 'application/octet-stream', 'x-file-name': encodeURIComponent(file.name), 'x-file-type': file.type } });
    const r = await api('/obs/lab_report', { body: { local_date: f.date, lab_name: f.lab || null, blob_sha256: b.sha256 } });
    setReportSha(r.id);
    toast({ text: 'Original report stored. Add its values below.' });
  };
  return (
    <Section title="Lab results">
      <p className="tiny muted" style={{ marginTop: 0 }}>Enter the actual numbers with units and reference range — not just “normal”. Attach the original report to keep it permanently.</p>
      <div className="stack">
        <div className="row nowrap"><input type="date" value={f.date} onChange={set('date')} /><input type="text" placeholder="Lab / provider" value={f.lab} onChange={set('lab')} /></div>
        <label className="small">Original report (PDF/photo): <input type="file" onChange={(e) => e.target.files?.[0] && void upload(e.target.files[0])} /></label>
        {reportSha && <div className="tiny muted">Results added now are linked to this report.</div>}
        <input type="text" placeholder="Test, e.g. Uric acid" value={f.test_name} onChange={set('test_name')} />
        <div className="row nowrap"><input className="num" type="text" placeholder="value" value={f.value} onChange={set('value')} /><input className="num" type="text" placeholder="unit" value={f.unit} onChange={set('unit')} /><input className="num-sm" type="number" placeholder="ref low" value={f.ref_low} onChange={set('ref_low')} /><input className="num-sm" type="number" placeholder="ref high" value={f.ref_high} onChange={set('ref_high')} /></div>
        <ErrorText error={error} />
        <div><button className="btn sm primary" disabled={!f.test_name || !f.value} onClick={async () => {
          setError(null);
          try {
            const num = Number(f.value);
            await api('/obs/lab_result', { body: { test_name: f.test_name, value_num: Number.isFinite(num) && f.value.trim() !== '' ? num : null, value_text: Number.isFinite(num) ? null : f.value, unit: f.unit || null, ref_low: f.ref_low ? Number(f.ref_low) : null, ref_high: f.ref_high ? Number(f.ref_high) : null, local_date: f.date, report_id: reportSha, note: f.lab || null } });
            setF({ ...empty, date: f.date, lab: f.lab }); refreshAll();
          } catch (e) { setError(e); }
        }}>Add result</button></div>
      </div>
      <table className="t" style={{ marginTop: 10 }}><thead><tr><th>Date</th><th>Test</th><th>Value</th><th>Ref</th></tr></thead>
        <tbody>{(labs ?? []).map((l) => <tr key={l.id}><td>{l.local_date}</td><td>{l.test_name}</td><td>{l.value_num ?? l.value_text} {l.unit ?? ''}</td><td>{l.ref_low ?? ''}{l.ref_low !== null || l.ref_high !== null ? '–' : ''}{l.ref_high ?? ''}</td></tr>)}</tbody></table>
    </Section>
  );
}

function Backups() {
  const toast = useToast();
  const { data: b } = useQuery<any>({ queryKey: ['backups'], queryFn: () => api('/backups') });
  const { data: ex } = useQuery<any>({ queryKey: ['exports'], queryFn: () => api('/exports') });
  const { data: s } = useQuery<any>({ queryKey: ['settings'], queryFn: () => api('/settings') });
  const [busy, setBusy] = useState('');
  const [extra, setExtra] = useState('');
  useEffect(() => setExtra(s?.['backup.extra_dir'] ?? ''), [s]);
  return (
    <Section title="Backups & export">
      <p className="tiny muted" style={{ marginTop: 0 }}>Automatic verified backups run every {s?.['backup.interval_hours'] ?? 6} h when data changed, in <span className="mono">{b?.dir}</span>. Older ones thin out to daily, weekly, then monthly (monthly kept indefinitely).</p>
      <div className="row">
        <button className="btn sm" disabled={!!busy} onClick={async () => { setBusy('b'); try { const m = await api('/backups', { body: {} }); toast({ text: `Backup ok (${fmt1(m.size_bytes / 1e6)} MB)` }); refreshAll(); } finally { setBusy(''); } }}>{busy === 'b' ? 'Backing up…' : 'Back up now'}</button>
        <button className="btn sm" disabled={!!busy} onClick={async () => { setBusy('e'); try { const r = await api('/exports', { body: {} }); window.location.href = `/api/exports/${r.file}`; refreshAll(); } finally { setBusy(''); } }}>{busy === 'e' ? 'Exporting…' : 'Export all my data (zip)'}</button>
      </div>
      <Field label="Also copy backups to"><span className="row nowrap"><input type="text" placeholder="/media/usb/ledger-backups" value={extra} onChange={(e) => setExtra(e.target.value)} /><button className="btn sm" onClick={async () => { await api('/settings', { method: 'PATCH', body: { 'backup.extra_dir': extra || null } }); refreshAll(); toast({ text: 'Saved' }); }}>Save</button></span></Field>
      <ul className="list tiny">{(b?.backups ?? []).slice(0, 8).map((x: any) => <li key={x.file} className="mono">{x.created_at.slice(0, 16).replace('T', ' ')} · {x.kind} · {fmt1(x.size_bytes / 1e6)} MB · integrity {x.integrity}</li>)}</ul>
      {ex?.exports?.length > 0 && <div className="tiny">Exports: {ex.exports.slice(0, 3).map((e: any) => <a key={e.file} href={`/api/exports/${e.file}`} style={{ marginRight: 8 }}>{e.file}</a>)}</div>}
      <p className="tiny muted">Exports are plain CSV + JSON with a README explaining every field, so the data stays readable without this app.</p>
    </Section>
  );
}

function Methods() {
  const { data } = useQuery<any[]>({ queryKey: ['methods'], queryFn: () => api('/methods') });
  return (
    <Section title="Methods library">
      {(data ?? []).map((m) => (
        <details key={m.id} className="collapse small" style={{ marginBottom: 6 }}>
          <summary>{m.name} <span className="muted">v{m.version}</span></summary>
          <dl className="kv" style={{ marginTop: 6 }}>
            <dt>Equation</dt><dd className="mono">{m.equation}</dd>
            <dt>Units</dt><dd>{m.units}</dd>
            <dt>Inputs</dt><dd>{m.inputs.join('; ')}</dd>
            <dt>Assumes</dt><dd>{m.assumptions.join(' ')}</dd>
            <dt>Limits</dt><dd>{m.limitations.join(' ')}</dd>
            <dt>Sources</dt><dd>{m.references.map((r: string) => <div key={r}>{r}</div>)}</dd>
          </dl>
        </details>
      ))}
    </Section>
  );
}

function McpConnections() {
  const toast = useToast();
  const { data } = useQuery<any>({ queryKey: ['mcp'], queryFn: () => api('/mcp/info') });
  const [name, setName] = useState('ChatGPT');
  const [scope, setScope] = useState<'read' | 'write'>('write');
  const [created, setCreated] = useState<any>(null);
  if (!data) return null;
  const [node, script] = data.stdio_command.split(' ');
  const copy = (t: string) => { void navigator.clipboard?.writeText(t); toast({ text: 'Copied' }); };
  const Code = ({ children }: { children: string }) => (
    <pre className="tiny mono" style={{ whiteSpace: 'pre-wrap', overflowWrap: 'anywhere', background: 'var(--bg)', padding: 8, borderRadius: 8, cursor: 'copy' }} onClick={() => copy(children)} title="Click to copy">{children}</pre>
  );
  const w = data.tools.filter((t: any) => t.access !== 'read').length;
  return (
    <Section title="AI connections (MCP)">
      <p className="tiny muted" style={{ marginTop: 0 }}>Lets ChatGPT or another AI assistant read and write your records through {data.tools.length} tools ({data.tools.length - w} read, {w} write). Everything it records is labelled as coming through an assistant and keeps your exact words. Every change shows up in History.</p>
      <div className="small"><strong>Local (ChatGPT desktop / Codex, OpenAI tunnel-client, other MCP apps)</strong>: run this command (stdio):</div>
      <Code>{data.stdio_command}</Code>
      <div className="tiny muted">Example config (Codex / ChatGPT desktop, <span className="mono">~/.codex/config.toml</span>):</div>
      <Code>{`[mcp_servers.ledger]\ncommand = "${node}"\nargs = ["${script}"]`}</Code>
      <div className="tiny muted">For ChatGPT on the web, use OpenAI's Secure MCP Tunnel so your data never sits on a public server:</div>
      <Code>{`tunnel-client init --sample sample_mcp_stdio_local --profile ledger --tunnel-id <your tunnel id> --mcp-command "${data.stdio_command}"\ntunnel-client run --profile ledger`}</Code>
      <div className="small" style={{ marginTop: 8 }}><strong>HTTP</strong>: <span className="mono">{data.http_url}</span> (Streamable HTTP; needs <span className="mono">Authorization: Bearer &lt;token&gt;</span>)</div>
      <form className="row nowrap" style={{ marginTop: 6 }} onSubmit={async (e) => { e.preventDefault(); setCreated(await api('/mcp/tokens', { body: { name, scope } })); refreshAll(); }}>
        <input type="text" value={name} onChange={(e) => setName(e.target.value)} placeholder="Token name" />
        <select value={scope} onChange={(e) => setScope(e.target.value as 'read' | 'write')} style={{ width: 'auto' }}><option value="write">Read + write</option><option value="read">Read only</option></select>
        <button className="btn sm">Create token</button>
      </form>
      {created && <div className="card" style={{ background: 'var(--warn-soft)' }}><div className="small">Copy this token now. It won’t be shown again:</div><Code>{created.token}</Code></div>}
      <ul className="list small">{(data.tokens ?? []).map((t: any) => (
        <li key={t.id} className="row"><span className="grow">{t.name} <span className="muted">· {t.scope} · created {t.created_at.slice(0, 10)}{t.last_used_at ? ` · used ${t.last_used_at.slice(0, 10)}` : ''}</span></span>
          {t.revoked_at ? <span className="muted">revoked</span> : <button className="btn sm danger" onClick={async () => { await api(`/mcp/tokens/${t.id}`, { method: 'DELETE' }); refreshAll(); }}>Revoke</button>}</li>
      ))}</ul>
      <details className="collapse tiny"><summary>All tools</summary><div className="mono">{data.tools.map((t: any) => `${t.name}${t.access === 'read' ? '' : t.access === 'destructive' ? ' (delete)' : ' (write)'}`).join(' · ')}</div></details>
    </Section>
  );
}

function Intelligence() {
  return (
    <Section title="AI assistance">
      <p className="small" style={{ marginTop: 0 }}>Current mode: <strong>Level 0, built-in only</strong>. Logging, calculations, search and the answers in Ask all work with no AI and no internet.</p>
      <p className="small muted">You can connect an external assistant now under <em>AI connections (MCP)</em>. Built-in local-model and OpenAI features are still planned. They will be off until you turn them on, and the app keeps working without them.</p>
    </Section>
  );
}

function Diagnostics() {
  const { data } = useQuery<any>({ queryKey: ['diag'], queryFn: () => api('/diagnostics') });
  if (!data) return null;
  return (
    <Section title="Diagnostics">
      <dl className="kv tiny mono">
        <dt>Version</dt><dd>{data.version} · schema {data.schema_version} · {data.node}</dd>
        <dt>Database</dt><dd>{data.db_file} ({fmt1(data.db_bytes / 1e6)} MB)</dd>
        <dt>Memory</dt><dd>{fmt0(data.rss_bytes / 1e6)} MB</dd>
        {Object.entries(data.counts).map(([k, v]) => <Fragment key={k}><dt>{k}</dt><dd>{fmt0(v as number)}</dd></Fragment>)}
      </dl>
    </Section>
  );
}

