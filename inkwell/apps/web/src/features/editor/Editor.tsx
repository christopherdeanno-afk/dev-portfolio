import { EditorView } from '@codemirror/view';
import { useNavigate } from '@tanstack/react-router';
import { clsx } from 'clsx';
import { AlertTriangle, Bot, Check, Cloud, CloudOff, History, Loader2, Maximize2, Minimize2, MoreHorizontal, RefreshCw, Search as SearchIcon, Sparkles } from 'lucide-react';
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { openSearchPanel } from '@codemirror/search';
import { findDoc, TYPE_LABEL, useConfig, useProject } from '@/lib/queries';
import { useUi } from '@/lib/store';
import { Menu, MenuItem, Spinner, TierBadge } from '@/components/ui';
import { bodyStart, countWords, createEditorState, insertSceneBreak, spellcheckCompartment } from './cm/setup';
import { useDocument } from './useDocument';
import { ConflictDialog } from './ConflictDialog';
import { HistoryPanel } from './HistoryPanel';
import { AiDrawer } from './AiDrawer';
import { StatusControl } from '@/features/bible/StatusControl';
import { useEditorContext } from '@/lib/editorContext';

export function Editor({ path }: { path: string }) {
  const { data: project } = useProject();
  const { data: cfg } = useConfig();
  const ui = useUi();
  const nav = useNavigate();
  const autosaveMs = cfg?.config.editor.autosaveMs ?? 1500;
  const spell = cfg?.config.editor.spellcheck ?? true;
  const d = useDocument(project?.id, path, { autosaveMs });
  const record = findDoc(project, path) ?? d.doc?.record ?? null;

  const host = useRef<HTMLDivElement>(null);
  const viewRef = useRef<EditorView | null>(null);
  const [words, setWords] = useState(0);
  const [sel, setSel] = useState<{ chars: number; words: number; line: number }>({ chars: 0, words: 0, line: 1 });
  const [showHistory, setShowHistory] = useState(false);
  const [showAi, setShowAi] = useState(false);
  const setEditorCtx = useEditorContext((s) => s.set);
  const setPendingPrompt = useEditorContext((s) => s.setPendingPrompt);

  // register as tab + recent
  useEffect(() => {
    if (!project) return;
    const title = record?.title ?? path.split('/').pop()!.replace(/\.md$/, '');
    ui.openTab({ path, title });
    ui.touchRecent(project.id, { path, title, kind: record?.type ?? 'file' });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [path, project?.id, record?.title]);

  const onDocChanged = useCallback(
    (v: EditorView) => {
      const text = v.state.doc.toString();
      d.onChange(text);
      setWords(countWords(text));
    },
    [d],
  );
  const onSelectionChanged = useCallback(
    (v: EditorView) => {
      const r = v.state.selection.main;
      const t = v.state.sliceDoc(r.from, r.to);
      setSel({ chars: t.length, words: t ? countWords(t) : 0, line: v.state.doc.lineAt(r.head).number });
      const rev = d.latest.current?.revision;
      if (!rev) return;
      const aroundFrom = Math.max(0, r.head - 1500);
      const aroundTo = Math.min(v.state.doc.length, r.head + 1500);
      setEditorCtx({
        path,
        revision: rev,
        cursorLine: v.state.doc.lineAt(r.head).number,
        cursorOffset: r.head,
        ...(t ? { selection: { from: r.from, to: r.to, text: t.slice(0, 20_000) } } : {}),
        around: v.state.sliceDoc(aroundFrom, aroundTo),
      });
    },
    [path, d.latest, setEditorCtx],
  );
  useEffect(() => () => setEditorCtx(null), [path, setEditorCtx]);

  const quick = (text: string, send = true) => {
    setShowAi(true);
    setTimeout(() => setPendingPrompt({ text, send }), 50);
  };

  // (re)create the editor when the loaded document identity changes
  const docKey = d.doc ? `${d.doc.path}` : null;
  useEffect(() => {
    if (!host.current || !d.doc || !docKey) return;
    const state = createEditorState(d.doc.text, { onDocChanged, onSelectionChanged, onSave: () => void d.saveNow() }, { spellcheck: spell });
    const view = new EditorView({ state, parent: host.current });
    viewRef.current = view;
    setWords(countWords(d.doc.text));
    // start in the prose, not the metadata block (which then collapses to its summary line)
    view.dispatch({ selection: { anchor: bodyStart(d.doc.text) } });
    view.focus();
    return () => {
      view.destroy();
      viewRef.current = null;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [docKey]);

  // Replace content in place when the doc text changes from the outside (reload, draft apply, conflict resolution)
  useEffect(() => {
    const v = viewRef.current;
    if (!v || !d.doc) return;
    if (v.state.doc.toString() !== d.doc.text && d.latest.current?.text === d.doc.text) {
      v.dispatch({ changes: { from: 0, to: v.state.doc.length, insert: d.doc.text } });
    }
  }, [d.doc, d.latest]);

  useEffect(() => {
    viewRef.current?.dispatch({ effects: spellcheckCompartment.reconfigure(EditorView.contentAttributes.of({ spellcheck: spell ? 'true' : 'false' })) });
  }, [spell]);

  // flush on unmount / route change
  useEffect(() => () => void d.saveNow(), [path]); // eslint-disable-line react-hooks/exhaustive-deps

  // editor typography from config
  const style = useMemo(
    () =>
      cfg
        ? ({
            '--editor-font': cfg.config.editor.fontFamily,
            '--editor-size': `${cfg.config.editor.fontSize}px`,
            '--editor-line-height': String(cfg.config.editor.lineHeight),
            '--editor-width': cfg.config.editor.width,
          } as React.CSSProperties)
        : undefined,
    [cfg],
  );

  useAiShortcut(useCallback(() => setShowAi((v) => !v), []));

  if (d.loading && !d.doc) {
    return (
      <div className="flex h-full items-center justify-center">
        <Spinner />
      </div>
    );
  }
  if (d.error && !d.doc) {
    return (
      <div className="p-8 text-sm text-danger">
        {d.error}{' '}
        <button className="btn-secondary ml-2" onClick={() => void d.reload()}>
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="flex h-full flex-col" style={style}>
      {/* banners */}
      {d.externalChange && (
        <Banner tone="warn" icon={<AlertTriangle size={14} />}>
          This file changed on disk while you had unsaved edits.
          <div className="ml-auto flex gap-2">
            <button className="btn-secondary" onClick={() => void d.reload()}>
              Reload (discard mine)
            </button>
            <button className="btn-primary" onClick={() => void d.keepMine()}>
              Keep mine
            </button>
          </div>
        </Banner>
      )}
      {d.draft && (
        <Banner tone="info" icon={<History size={14} />}>
          A newer unsaved draft from {new Date(d.draft.ts).toLocaleString()} was recovered.
          <div className="ml-auto flex gap-2">
            <button className="btn-secondary" onClick={d.discardDraft}>
              Discard
            </button>
            <button className="btn-primary" onClick={d.applyDraft}>
              Restore draft
            </button>
          </div>
        </Banner>
      )}
      {record?.warnings?.length ? (
        <Banner tone="warn" icon={<AlertTriangle size={14} />}>
          Metadata problem: {record.warnings[0]}
        </Banner>
      ) : null}

      <div className="flex min-h-0 flex-1">
        <div className="relative min-h-0 flex-1">
          <div ref={host} className="h-full" />
          {sel.chars > 0 && !ui.focusMode && (
            <div className="absolute bottom-3 left-1/2 z-10 flex -translate-x-1/2 items-center gap-1 rounded-full border border-border bg-surface-2 px-2 py-1 text-xs shadow-[var(--shadow-popover)]">
              <Sparkles size={12} className="text-accent-text" />
              <button className="btn-ghost px-2 py-0.5" onClick={() => quick('What do you think of this passage? Be specific about what works and what does not.')}>
                Ask about this
              </button>
              <button className="btn-ghost px-2 py-0.5" onClick={() => quick('Check this passage for continuity problems against the rest of the project (characters, timeline, established facts). Cite sources.')}>
                Check continuity
              </button>
              <button className="btn-ghost px-2 py-0.5" onClick={() => quick("Tighten this passage without changing what happens or the character's voice. Propose the edit.")}>
                Tighten
              </button>
              <button className="btn-ghost px-2 py-0.5" onClick={() => quick('Rewrite this selection so that ', false)}>
                Rewrite…
              </button>
            </div>
          )}
          {showHistory && <HistoryPanel path={path} currentText={d.latest.current?.text ?? ''} onClose={() => setShowHistory(false)} onRestored={() => void d.reload()} />}
        </div>
        {showAi && !ui.focusMode && <AiDrawer path={path} onClose={() => setShowAi(false)} />}
      </div>

      {/* status bar */}
      <footer className={clsx('flex h-8 shrink-0 items-center gap-3 border-t border-border bg-surface px-3 text-xs text-text-muted', ui.focusMode && 'opacity-40 hover:opacity-100')}>
        <SaveIndicator state={d.saveState} />
        {record && (
          <>
            <span className="text-text-faint">·</span>
            <span>{TYPE_LABEL[record.type] ?? record.type}</span>
            <TierBadge tier={record.tier} />
            {['character', 'location', 'technology', 'world', 'faction', 'event'].includes(record.type) && <StatusControl path={path} status={record.status ?? 'canon'} kind="bible" />}
            {record.type === 'decision' && <StatusControl path={path} status={record.status ?? 'open'} kind="decision" />}
            {record.type === 'chapter' && <StatusControl path={path} status={record.status ?? 'draft'} kind="chapter" />}
            {record.type === 'inbox' && <StatusControl path={path} status={String(record.frontMatter['triage'] ?? 'untriaged')} kind="inbox" field="triage" />}
          </>
        )}
        <span className="ml-auto" />
        {sel.chars > 0 && <span>{sel.words} words selected</span>}
        <span>Ln {sel.line}</span>
        <span className="font-medium text-text">{words.toLocaleString()} words</span>
        <button className={clsx('btn-ghost p-1', showAi && 'text-accent-text')} title="AI panel (Ctrl+J)" onClick={() => setShowAi((v) => !v)}>
          <Bot size={14} />
        </button>
        <button className="btn-ghost p-1" title="Find / replace (Ctrl+F)" onClick={() => viewRef.current && openSearchPanel(viewRef.current)}>
          <SearchIcon size={14} />
        </button>
        <button className={clsx('btn-ghost p-1', showHistory && 'text-accent-text')} title="Revision history" onClick={() => setShowHistory((v) => !v)}>
          <History size={14} />
        </button>
        <button className="btn-ghost p-1" title={ui.focusMode ? 'Exit focus mode (Esc)' : 'Focus mode'} onClick={() => ui.setFocusMode(!ui.focusMode)}>
          {ui.focusMode ? <Minimize2 size={14} /> : <Maximize2 size={14} />}
        </button>
        <Menu
          align="right"
          trigger={() => (
            <button className="btn-ghost p-1" title="More">
              <MoreHorizontal size={14} />
            </button>
          )}
        >
          {(close) => (
            <>
              <MenuItem onClick={() => (close(), viewRef.current && insertSceneBreak(viewRef.current))} shortcut="Ctrl+↵">
                Insert scene break
              </MenuItem>
              <MenuItem icon={<Sparkles size={14} />} onClick={() => (close(), quick('Continue writing from the cursor: pick up mid-scene in the established voice and propose the insertion (about 300–500 words unless the scene clearly needs less).'))}>
                Continue from cursor with AI
              </MenuItem>
              <MenuItem onClick={() => (close(), void d.saveNow())} shortcut="Ctrl+S">
                Save now
              </MenuItem>
              <MenuItem icon={<RefreshCw size={14} />} onClick={() => (close(), void d.reload())}>
                Reload from disk
              </MenuItem>
              <div className="menu-sep" />
              <MenuItem onClick={() => (close(), void nav({ to: '/history', search: { path } }))}>
                Open in History
              </MenuItem>
            </>
          )}
        </Menu>
      </footer>

      {d.conflict && (
        <ConflictDialog
          conflict={d.conflict}
          onResolve={(text) => void d.resolveConflict(text)}
          onDiscardMine={() => void d.reload()}
        />
      )}
      <FocusEscape />
    </div>
  );
}

function useAiShortcut(toggle: () => void) {
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'j') {
        e.preventDefault();
        toggle();
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [toggle]);
}

function FocusEscape() {
  const ui = useUi();
  useEffect(() => {
    if (!ui.focusMode) return;
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && ui.setFocusMode(false);
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [ui]);
  return null;
}

function Banner({ tone, icon, children }: { tone: 'warn' | 'info'; icon: React.ReactNode; children: React.ReactNode }) {
  return (
    <div className={clsx('flex items-center gap-2 border-b px-3 py-1.5 text-xs', tone === 'warn' ? 'border-warning/30 bg-warning/10 text-warning' : 'border-info/30 bg-info/10 text-info')}>
      {icon}
      {children}
    </div>
  );
}

function SaveIndicator({ state }: { state: string }) {
  switch (state) {
    case 'saving':
      return (
        <span className="flex items-center gap-1">
          <Loader2 size={12} className="animate-spin" /> Saving…
        </span>
      );
    case 'saved':
    case 'clean':
      return (
        <span className="flex items-center gap-1">
          <Check size={12} className="text-success" /> Saved
        </span>
      );
    case 'dirty':
      return (
        <span className="flex items-center gap-1">
          <Cloud size={12} /> Unsaved
        </span>
      );
    default:
      return (
        <span className="flex items-center gap-1 text-danger">
          <CloudOff size={12} /> Not saved
        </span>
      );
  }
}
