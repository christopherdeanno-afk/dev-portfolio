import { useNavigate } from '@tanstack/react-router';
import { clsx } from 'clsx';
import { Bot, FileText, Search, Settings, Sparkles, type LucideIcon } from 'lucide-react';
import { useEffect, useMemo, useRef, useState } from 'react';
import { TYPE_LABEL, useProject } from '@/lib/queries';
import { useUi } from '@/lib/store';

interface Item {
  id: string;
  label: string;
  hint?: string;
  icon: LucideIcon;
  run: () => void;
  group: 'Actions' | 'Documents' | 'Go to';
}

/** Ctrl+P: fuzzy jump to any document, section or action. */
export function CommandPalette() {
  const [open, setOpen] = useState(false);
  const [q, setQ] = useState('');
  const [idx, setIdx] = useState(0);
  const input = useRef<HTMLInputElement>(null);
  const nav = useNavigate();
  const { data: project } = useProject();
  const ui = useUi();

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'p') {
        e.preventDefault();
        setOpen((v) => !v);
        setQ('');
        setIdx(0);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, []);
  useEffect(() => {
    if (open) setTimeout(() => input.current?.focus(), 10);
  }, [open]);

  const items = useMemo<Item[]>(() => {
    const go = (to: string, search?: Record<string, string>) => () => void nav({ to, search } as never);
    const actions: Item[] = [
      { id: 'a:chat', label: 'New AI conversation', icon: Bot, group: 'Actions', run: go('/chat', { new: '1' }) },
      { id: 'a:search', label: 'Search project', hint: 'Ctrl+K', icon: Search, group: 'Actions', run: go('/search') },
      { id: 'a:focus', label: ui.focusMode ? 'Exit focus mode' : 'Focus mode', hint: 'Esc to exit', icon: Sparkles, group: 'Actions', run: () => ui.setFocusMode(!ui.focusMode) },
      { id: 'a:settings', label: 'Settings', icon: Settings, group: 'Actions', run: go('/settings') },
    ];
    const goto: Item[] = [
      ['/', 'Dashboard'],
      ['/manuscript', 'Manuscript'],
      ['/versions', 'Manuscript versions'],
      ['/characters', 'Characters'],
      ['/locations', 'Locations'],
      ['/technology', 'Technology'],
      ['/factions', 'Factions'],
      ['/browse/bible/world', 'World'],
      ['/timeline', 'Timeline'],
      ['/decisions', 'Decisions'],
      ['/browse/notes', 'Notes'],
      ['/browse/research', 'Research'],
      ['/inbox', 'Inbox'],
      ['/chat', 'AI Chat'],
      ['/publishing', 'Publishing'],
      ['/history', 'History'],
      ['/trash', 'Trash'],
      ['/import-files', 'Import files into project'],
    ].map(([to, label]) => ({ id: `g:${to}`, label: label!, icon: FileText, group: 'Go to' as const, run: go(to!) }));
    const docs: Item[] = (project?.documents ?? [])
      .filter((d) => d.type !== 'conversation')
      .map((d) => ({ id: `d:${d.id}`, label: d.title, hint: `${TYPE_LABEL[d.type] ?? d.type}${d.number !== null ? ` ${d.number}` : ''} · ${d.path}`, icon: FileText, group: 'Documents' as const, run: go('/edit', { path: d.path }) }));
    return [...actions, ...goto, ...docs];
  }, [project, nav, ui]);

  const results = useMemo(() => {
    const needle = q.trim().toLowerCase();
    if (!needle) return items.filter((i) => i.group !== 'Documents').concat(items.filter((i) => i.group === 'Documents').slice(0, 8));
    const score = (s: string) => {
      const t = s.toLowerCase();
      if (t === needle) return 100;
      if (t.startsWith(needle)) return 80;
      if (t.includes(needle)) return 60;
      // subsequence fuzzy
      let j = 0;
      for (const ch of t) if (ch === needle[j]) j++;
      return j === needle.length ? 30 : 0;
    };
    return items
      .map((i) => ({ i, s: Math.max(score(i.label), (i.hint ? score(i.hint) - 20 : 0)) }))
      .filter((x) => x.s > 0)
      .sort((a, b) => b.s - a.s)
      .slice(0, 40)
      .map((x) => x.i);
  }, [q, items]);

  useEffect(() => setIdx(0), [q]);
  if (!open) return null;

  const pick = (it: Item) => {
    setOpen(false);
    it.run();
  };
  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center bg-black/50 pt-[14vh]" onMouseDown={(e) => e.target === e.currentTarget && setOpen(false)}>
      <div className="w-full max-w-xl overflow-hidden rounded-lg border border-border bg-surface-2 shadow-[var(--shadow-popover)]">
        <input
          ref={input}
          className="w-full border-b border-border bg-transparent px-4 py-3 text-base outline-none placeholder:text-text-faint"
          placeholder="Jump to a chapter, character, note… or an action"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'ArrowDown') (e.preventDefault(), setIdx((i) => Math.min(results.length - 1, i + 1)));
            else if (e.key === 'ArrowUp') (e.preventDefault(), setIdx((i) => Math.max(0, i - 1)));
            else if (e.key === 'Enter' && results[idx]) pick(results[idx]!);
            else if (e.key === 'Escape') setOpen(false);
          }}
        />
        <ul className="max-h-[50vh] overflow-auto p-1">
          {results.map((it, i) => {
            const showGroup = i === 0 || results[i - 1]!.group !== it.group;
            return (
              <li key={it.id}>
                {showGroup && <div className="px-3 pb-1 pt-2 text-[10px] font-semibold uppercase tracking-wide text-text-faint">{it.group}</div>}
                <button className={clsx('flex w-full items-center gap-3 rounded-md px-3 py-1.5 text-left text-sm', i === idx ? 'bg-accent-softer text-text' : 'text-text-muted hover:bg-surface-3')} onMouseEnter={() => setIdx(i)} onClick={() => pick(it)}>
                  <it.icon size={14} className="shrink-0 text-text-faint" />
                  <span className="truncate">{it.label}</span>
                  {it.hint && <span className="ml-auto truncate text-[11px] text-text-faint">{it.hint}</span>}
                </button>
              </li>
            );
          })}
          {results.length === 0 && <li className="px-3 py-4 text-center text-sm text-text-faint">No matches</li>}
        </ul>
        <div className="flex gap-3 border-t border-border px-3 py-1.5 text-[11px] text-text-faint">
          <span>
            <span className="kbd">↑↓</span> navigate
          </span>
          <span>
            <span className="kbd">↵</span> open
          </span>
          <span>
            <span className="kbd">Esc</span> close
          </span>
          <span className="ml-auto">
            <span className="kbd">Ctrl</span>+<span className="kbd">P</span>
          </span>
        </div>
      </div>
    </div>
  );
}
