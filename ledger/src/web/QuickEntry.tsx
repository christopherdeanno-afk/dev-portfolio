import { useState, useRef } from 'react';
import type { Action, Answer, ItemProposal, Proposal } from '../shared/ask.ts';
import { api, refreshAll } from './api.ts';
import { Pill, dateLabel, fmt0, ErrorText, useToast } from './ui.tsx';

const UNDO_PATH: Record<string, (id: string) => string> = {
  weight: (id) => `/obs/weight/${id}`, activity: (id) => `/obs/activity/${id}`, context: (id) => `/obs/context/${id}`,
  symptom: (id) => `/obs/symptom/${id}`, bowel: (id) => `/obs/bowel/${id}`, note: (id) => `/obs/note/${id}`,
  deviation: (id) => `/obs/deviation/${id}`, meal: (id) => `/meals/${id}`,
};

export function QuickEntry({ placeholder, autoFocus, date }: { placeholder?: string; autoFocus?: boolean; date?: string }) {
  const [text, setText] = useState('');
  const [proposal, setProposal] = useState<Proposal | null>(null);
  const [lastText, setLastText] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<unknown>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const toast = useToast();

  const run = async () => {
    const t = text.trim();
    if (!t) return;
    if (proposal && t === lastText && proposal.mode === 'log' && proposal.actions.length) return save(proposal);
    setBusy(true);
    setError(null);
    try {
      const p = await api<Proposal>('/ask/interpret', { body: { text: t } });
      // Logging from a past day's Today screen defaults to that day unless the text names a date.
      if (date && !p.date_phrase && p.mode === 'log') p.date = date;
      setProposal({ ...p, actions: p.actions.map((a) => ({ ...a, enabled: true }) as Action & { enabled: boolean }) });
      setLastText(t);
    } catch (e) {
      setError(e);
    } finally {
      setBusy(false);
    }
  };

  const save = async (p: Proposal & { save_note_choice?: boolean }) => {
    setBusy(true);
    setError(null);
    try {
      const actions = (p.actions as (Action & { enabled?: boolean })[]).filter((a) => a.enabled !== false);
      const res = await api<{ created: { kind: string; id: string; label: string }[] }>('/ask/submit', {
        body: { text: p.text, date: p.date, actions, save_note: p.save_note_choice ?? (p.suggest_note && actions.length === 0) },
      });
      setProposal(null);
      setText('');
      refreshAll();
      const undoable = res.created.filter((c) => UNDO_PATH[c.kind]);
      toast({
        text: res.created.length ? `Saved: ${res.created.map((c) => c.label).join(' · ').slice(0, 120)}` : 'Nothing saved',
        undo: undoable.length ? async () => { for (const c of undoable) await api(UNDO_PATH[c.kind]!(c.id), { method: 'DELETE' }); refreshAll(); } : undefined,
      });
      inputRef.current?.focus();
    } catch (e) {
      setError(e);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className={`entry ${proposal ? 'open' : ''}`}>
      <div className="card" style={{ padding: 10 }}>
        <form className="box" onSubmit={(e) => { e.preventDefault(); void run(); }}>
          <input ref={inputRef} type="text" value={text} onChange={(e) => setText(e.target.value)} autoFocus={autoFocus}
            placeholder={placeholder ?? 'Log or ask anything… “291.4 am”, “4 eggs and bacon”, “tired 6”'} enterKeyHint="send" autoComplete="off" />
          <button className="btn primary" disabled={busy || !text.trim()}>{proposal && text.trim() === lastText && proposal.mode === 'log' && proposal.actions.length ? 'Save' : 'Go'}</button>
        </form>
        <ErrorText error={error} />
        {proposal && <ProposalView p={proposal} onChange={setProposal} onSave={save} onCancel={() => setProposal(null)} busy={busy} />}
      </div>
    </div>
  );
}

function ProposalView({ p, onChange, onSave, onCancel, busy }: { p: Proposal & { save_note_choice?: boolean }; onChange: (p: Proposal) => void; onSave: (p: Proposal) => void; onCancel: () => void; busy: boolean }) {
  if (p.mode === 'question' && p.answer) return <AnswerView a={p.answer} onClose={onCancel} />;
  const actions = p.actions as (Action & { enabled?: boolean })[];
  const setAction = (i: number, a: Action & { enabled?: boolean }) => onChange({ ...p, actions: actions.map((x, j) => (j === i ? a : x)) });
  const saveNote = p.save_note_choice ?? p.suggest_note;
  return (
    <div className="proposal" style={{ marginTop: 10 }}>
      <div className="row small muted" style={{ marginBottom: 4 }}>
        <span>For</span>
        <input type="date" value={p.date} onChange={(e) => onChange({ ...p, date: e.target.value })} style={{ width: 'auto', padding: '4px 8px' }} />
        <span>{dateLabel(p.date)}</span>
      </div>
      {actions.length === 0 && <div className="small muted">I couldn’t turn this into structured entries. It can be saved as a note.</div>}
      {actions.map((a, i) => (
        <div className="action" key={i}>
          <input type="checkbox" checked={a.enabled !== false} onChange={(e) => setAction(i, { ...a, enabled: e.target.checked })} style={{ marginTop: 4 }} />
          <div className="grow">
            <div className="row"><strong>{a.label}</strong> <Pill c={a.certainty} /></div>
            {a.kind === 'symptom' && a.data.severity === null && a.data.present && (
              <SeverityPicker value={null} onPick={(n) => setAction(i, { ...a, certainty: 'known', label: a.label.replace(/ \d+\/10/, '') + ` ${n}/10`, data: { ...a.data, severity: n } })} />
            )}
            {a.kind === 'meal' && <MealItems items={a.data.items} onChange={(items) => setAction(i, { ...a, data: { ...a.data, items } })} />}
          </div>
        </div>
      ))}
      {p.facts.length > 0 && <ul className="small muted" style={{ margin: '6px 0 0 18px', padding: 0 }}>{p.facts.map((f) => <li key={f}>{f}</li>)}</ul>}
      <label className="row small" style={{ marginTop: 8 }}>
        <input type="checkbox" checked={saveNote} onChange={(e) => onChange({ ...p, save_note_choice: e.target.checked } as Proposal)} />
        Also keep the full text as a note
      </label>
      <div className="row" style={{ marginTop: 10 }}>
        <button className="btn primary" disabled={busy} onClick={() => onSave(p)}>Save</button>
        <button className="btn ghost" onClick={onCancel}>Cancel</button>
      </div>
    </div>
  );
}

function SeverityPicker({ value, onPick }: { value: number | null; onPick: (n: number) => void }) {
  return (
    <div className="row tiny muted" style={{ marginTop: 4 }}>
      <span>How bad (optional)?</span>
      <div className="chips">{[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((n) => <button key={n} type="button" className={`chip ${value === n ? 'on' : ''}`} style={{ padding: '3px 8px' }} onClick={() => onPick(n)}>{n}</button>)}</div>
    </div>
  );
}

const MASS = ['g', 'oz', 'lb'];

function MealItems({ items, onChange }: { items: ItemProposal[]; onChange: (items: ItemProposal[]) => void }) {
  const update = async (idx: number, patch: Partial<{ food_id: string; quantity: number; unit: string | null; portion_id: string | null }>) => {
    const it = items[idx]!;
    const next = { ...it, ...patch };
    const r = await api<ItemProposal>('/ask/resolve-item', {
      body: { text: it.text, phrase: it.phrase, quantity: next.quantity, unit: next.portion_id ? null : next.unit, preparation: it.preparation, food_id: next.food_id, portion_id: next.portion_id },
    });
    // Keep the user's explicit choices; remember the phrase if they picked a different food.
    onChange(items.map((x, j) => (j === idx ? { ...r, candidates: r.candidates.length ? r.candidates : it.candidates, remember: patch.food_id ? true : it.remember, quantity_given: true } : x)));
  };
  return (
    <div style={{ marginTop: 4 }}>
      {items.map((it, i) => {
        const unitValue = it.portion_id ? `p:${it.portion_id}` : it.unit ? `u:${it.unit}` : '';
        return (
          <div key={i} className="stack" style={{ padding: '6px 0', borderTop: i ? '1px solid var(--line)' : undefined }}>
            <div className="row nowrap">
              <input className="num-sm" type="number" inputMode="decimal" step="any" value={it.quantity} onChange={(e) => void update(i, { quantity: Number(e.target.value) })} />
              <select value={unitValue} onChange={(e) => {
                const v = e.target.value;
                void update(i, v.startsWith('p:') ? { portion_id: v.slice(2), unit: null } : { unit: v.slice(2) || null, portion_id: null });
              }} style={{ width: 'auto', maxWidth: 170 }}>
                {!unitValue && <option value="">count</option>}
                {it.portions.map((p) => <option key={p.id} value={`p:${p.id}`}>{p.label} ({fmt0(p.gram_weight)} g)</option>)}
                {MASS.map((u) => <option key={u} value={`u:${u}`}>{u}</option>)}
                {it.unit && !MASS.includes(it.unit) && !it.portion_id && <option value={`u:${it.unit}`}>{it.unit}</option>}
              </select>
              <span className="small muted mono" style={{ marginLeft: 'auto' }}>{it.grams !== null ? `${fmt0(it.grams)} g · ${fmt0(it.kcal)} kcal` : ''}</span>
            </div>
            <div className="row nowrap">
              <select value={it.food_id ?? ''} onChange={(e) => void update(i, { food_id: e.target.value, portion_id: null })} className="grow">
                {!it.food_id && <option value="">— choose food for “{it.phrase}” —</option>}
                {it.food_id && !it.candidates.some((c) => c.id === it.food_id) && <option value={it.food_id}>{it.food_name}</option>}
                {it.candidates.map((c) => <option key={c.id} value={c.id}>{c.name}{c.kcal_per_100g !== null ? ` · ${fmt0(c.kcal_per_100g)} kcal/100g` : ''}{c.origin !== 'usda' ? ' · mine' : ''}</option>)}
              </select>
              <Pill c={it.certainty} />
            </div>
            {it.problem && <div className="err">{it.problem}</div>}
            {it.via === 'search' && it.food_id && (
              <label className="row tiny muted">
                <input type="checkbox" checked={it.remember} onChange={(e) => onChange(items.map((x, j) => (j === i ? { ...x, remember: e.target.checked } : x)))} />
                Remember “{it.phrase}” as this food
              </label>
            )}
            {it.via === 'alias' && <div className="tiny muted">Known: “{it.phrase}”</div>}
          </div>
        );
      })}
    </div>
  );
}

export function AnswerView({ a, onClose }: { a: Answer; onClose?: () => void }) {
  return (
    <div style={{ marginTop: 10 }}>
      <div className="answer">{a.text}</div>
      {a.caveats.length > 0 && <ul className="small muted" style={{ margin: '8px 0 0 18px', padding: 0 }}>{a.caveats.map((c) => <li key={c}>{c}</li>)}</ul>}
      {a.table && (
        <details className="collapse small" style={{ marginTop: 8 }}>
          <summary>Table</summary>
          <table className="t"><thead><tr>{a.table.columns.map((c) => <th key={c}>{c}</th>)}</tr></thead>
            <tbody>{a.table.rows.map((r, i) => <tr key={i}>{r.map((v, j) => <td key={j}>{v ?? ''}</td>)}</tr>)}</tbody></table>
        </details>
      )}
      {a.evidence.length > 0 && (
        <details className="collapse small" style={{ marginTop: 6 }}>
          <summary>Evidence ({a.evidence.length})</summary>
          <ul className="list">{a.evidence.map((e, i) => <li key={i}><span className="muted">{e.date ?? ''} {e.kind}</span> — {e.label}</li>)}</ul>
        </details>
      )}
      <div className="row tiny muted" style={{ marginTop: 8 }}>
        <span>Answered by built-in calculations (no AI) · {a.handler}</span>
        {onClose && <button className="btn ghost sm" onClick={onClose} style={{ marginLeft: 'auto' }}>Close</button>}
      </div>
    </div>
  );
}
