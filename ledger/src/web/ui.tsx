import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from 'react';
import uPlot from 'uplot';
import 'uplot/dist/uPlot.min.css';

export const fmt1 = (n: number | null | undefined) => (n === null || n === undefined || Number.isNaN(n) ? '—' : (Math.round(n * 10) / 10).toFixed(1));
export const fmt0 = (n: number | null | undefined) => (n === null || n === undefined || Number.isNaN(n) ? '—' : Math.round(n).toLocaleString('en-US'));
export const dateLabel = (d: string) => new Date(d + 'T12:00:00').toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' });
export const timeLabel = (iso: string) => new Date(iso).toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit' });
export const shiftDate = (d: string, n: number) => {
  const x = new Date(d + 'T12:00:00Z');
  x.setUTCDate(x.getUTCDate() + n);
  return x.toISOString().slice(0, 10);
};

export function Card({ title, right, children }: { title?: ReactNode; right?: ReactNode; children: ReactNode }) {
  return (
    <section className="card">
      {title && <h3>{title}{right && <span className="right">{right}</span>}</h3>}
      {children}
    </section>
  );
}

export const Pill = ({ c }: { c: string }) => (c === 'known' ? null : <span className={`pill ${c}`}>{c === 'inferred' ? 'assumed' : 'check'}</span>);

export function Chips<T extends string>({ options, value, onChange, multi }: { options: { value: T; label: string }[]; value: T | T[] | null; onChange: (v: T) => void; multi?: boolean }) {
  const on = (v: T) => (multi ? (value as T[]).includes(v) : value === v);
  return (
    <div className="chips">
      {options.map((o) => (
        <button key={o.value} type="button" className={`chip ${on(o.value) ? 'on' : ''}`} onClick={() => onChange(o.value)}>{o.label}</button>
      ))}
    </div>
  );
}

export function Scale({ value, onPick }: { value: number | null; onPick: (n: number) => void }) {
  return (
    <div className="scale">
      {Array.from({ length: 11 }, (_, i) => (
        <button key={i} type="button" className={value === i ? 'on' : ''} onClick={() => onPick(i)}>{i}</button>
      ))}
    </div>
  );
}

export function Sheet({ onClose, children }: { onClose: () => void; children: ReactNode }) {
  useEffect(() => {
    const k = (e: KeyboardEvent) => e.key === 'Escape' && onClose();
    window.addEventListener('keydown', k);
    return () => window.removeEventListener('keydown', k);
  }, [onClose]);
  return (
    <div className="sheet-bg" onClick={onClose}>
      <div className="sheet" onClick={(e) => e.stopPropagation()}>{children}</div>
    </div>
  );
}

interface ToastState { text: string; undo?: () => void }
const ToastCtx = createContext<(t: ToastState) => void>(() => {});
export const useToast = () => useContext(ToastCtx);

export function ToastProvider({ children }: { children: ReactNode }) {
  const [t, setT] = useState<ToastState | null>(null);
  const timer = useRef<number | undefined>(undefined);
  const show = useCallback((x: ToastState) => {
    setT(x);
    window.clearTimeout(timer.current);
    timer.current = window.setTimeout(() => setT(null), x.undo ? 6000 : 2500);
  }, []);
  return (
    <ToastCtx.Provider value={show}>
      {children}
      {t && (
        <div className="toast" role="status">
          <span>{t.text}</span>
          {t.undo && <button onClick={() => { t.undo!(); setT(null); }}>Undo</button>}
        </div>
      )}
    </ToastCtx.Provider>
  );
}

export function ErrorText({ error }: { error: unknown }) {
  if (!error) return null;
  return <div className="err">{error instanceof Error ? error.message : String(error)}</div>;
}

/** Minimal uPlot wrapper; re-creates the plot when data/options change. */
export function Chart({ data, series, height = 220, bars, range, fitY }: { data: uPlot.AlignedData; series: uPlot.Series[]; height?: number; bars?: boolean; range?: [number, number]; fitY?: boolean }) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!ref.current || !data[0]?.length) return;
    const el = ref.current;
    const css = getComputedStyle(document.documentElement);
    const muted = css.getPropertyValue('--muted').trim() || '#64748b';
    const line = css.getPropertyValue('--line').trim() || '#e2e8f0';
    const axis = { stroke: muted, grid: { stroke: line, width: 1 }, ticks: { stroke: line } };
    const opts: uPlot.Options = {
      width: el.clientWidth, height,
      series: [{}, ...series.map((s) => (bars ? { ...s, paths: uPlot.paths.bars!({ size: [0.7, 40] }) } : s))],
      axes: [{ ...axis }, { ...axis, size: 48 }],
      scales: {
        x: { time: true, ...(range ? { range: () => [range[0] - 43200, range[1] + 43200] as uPlot.Range.MinMax } : {}) },
        // Weight-like data: fit to the data instead of anchoring at zero.
        ...(fitY ? { y: { range: (_u: uPlot, min: number, max: number) => { const pad = Math.max(2, (max - min) * 0.1); return [Math.floor(min - pad), Math.ceil(max + pad)] as uPlot.Range.MinMax; } } } : {}),
      },
      cursor: { drag: { x: true, y: false } },
      legend: { show: true },
    };
    const plot = new uPlot(opts, data, el);
    const ro = new ResizeObserver(() => plot.setSize({ width: el.clientWidth, height }));
    ro.observe(el);
    return () => { ro.disconnect(); plot.destroy(); };
  }, [data, series, height, bars, range?.[0], range?.[1], fitY]);
  if (!data[0]?.length) return <div className="muted small">No data in this range yet.</div>;
  return <div ref={ref} className="chart" />;
}

export const dayTs = (d: string) => Date.parse(d + 'T12:00:00Z') / 1000;
