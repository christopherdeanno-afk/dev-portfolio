import { useEffect, useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { api, refreshAll, setPairingHandler } from './api.ts';
import { Today } from './pages/Today.tsx';
import { Ask } from './pages/Ask.tsx';
import { History } from './pages/History.tsx';
import { Trends } from './pages/Trends.tsx';
import { Settings } from './pages/Settings.tsx';
import { ErrorText } from './ui.tsx';

const TABS = [
  { id: 'today', label: 'Today', icon: '●' },
  { id: 'ask', label: 'Ask', icon: '?' },
  { id: 'history', label: 'History', icon: '≡' },
  { id: 'trends', label: 'Trends', icon: '∿' },
  { id: 'settings', label: 'Settings', icon: '⚙' },
] as const;
type Tab = (typeof TABS)[number]['id'];

const tabFromHash = (): Tab => (TABS.find((t) => `#${t.id}` === location.hash)?.id ?? 'today');

export function App() {
  const [tab, setTab] = useState<Tab>(tabFromHash);
  const [needsPairing, setNeedsPairing] = useState(false);
  useEffect(() => setPairingHandler(() => setNeedsPairing(true)), []);
  useEffect(() => {
    const h = () => setTab(tabFromHash());
    window.addEventListener('hashchange', h);
    return () => window.removeEventListener('hashchange', h);
  }, []);
  const { data: me } = useQuery<{ local: boolean; today: string }>({ queryKey: ['me'], queryFn: () => api('/me'), refetchInterval: 60_000 });
  if (needsPairing) return <Pairing onDone={() => { setNeedsPairing(false); refreshAll(); }} />;
  if (!me) return null;
  const go = (t: Tab) => { location.hash = t; setTab(t); window.scrollTo(0, 0); };
  return (
    <>
      <main className="app">
        {tab === 'today' && <Today today={me.today} />}
        {tab === 'ask' && <Ask />}
        {tab === 'history' && <History />}
        {tab === 'trends' && <Trends />}
        {tab === 'settings' && <Settings local={me.local} />}
      </main>
      <nav className="nav">
        {TABS.map((t) => (
          <button key={t.id} className={tab === t.id ? 'active' : ''} onClick={() => go(t.id)}><span>{t.icon}</span>{t.label}</button>
        ))}
      </nav>
    </>
  );
}

function Pairing({ onDone }: { onDone: () => void }) {
  const [code, setCode] = useState('');
  const [error, setError] = useState<unknown>(null);
  return (
    <main className="app" style={{ maxWidth: 420 }}>
      <div className="card" style={{ marginTop: 40 }}>
        <h3>Connect this device</h3>
        <p className="small muted">On the computer running Ledger, open Settings → iPhone / other devices → <em>Pair a phone</em>, then enter the 6-digit code here.</p>
        <form className="stack" onSubmit={async (e) => {
          e.preventDefault();
          setError(null);
          try { await api('/pairing/complete', { body: { code, name: /iPhone/.test(navigator.userAgent) ? 'iPhone' : 'Device' } }); onDone(); } catch (err) { setError(err); }
        }}>
          <input type="text" inputMode="numeric" pattern="\d{6}" maxLength={6} placeholder="123456" value={code} onChange={(e) => setCode(e.target.value.replace(/\D/g, ''))} autoFocus style={{ fontSize: 28, letterSpacing: 8, textAlign: 'center' }} />
          <ErrorText error={error} />
          <button className="btn primary" disabled={code.length !== 6}>Connect</button>
        </form>
      </div>
    </main>
  );
}
