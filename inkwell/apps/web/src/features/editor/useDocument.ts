import { useQueryClient } from '@tanstack/react-query';
import { useCallback, useEffect, useRef, useState } from 'react';
import { api, RevisionConflict, type DocSummary } from '@/lib/api';
import { onAppEvent } from '@/lib/events';
import { clearDraft, loadDraft, saveDraft, type Draft } from './drafts';

export type SaveState = 'clean' | 'dirty' | 'saving' | 'saved' | 'error';

export interface DocState {
  path: string;
  text: string;
  revision: string;
  record: DocSummary | null;
}

export interface Conflict {
  /** what the editor currently holds */
  mine: string;
  /** content the save was based on */
  base: string;
  /** what is on disk now */
  theirs: string;
  theirsRevision: string;
}

/**
 * Owns one document's server state: load, debounced autosave with base
 * revision, explicit save, conflict detection, external-change reload and
 * crash drafts. The editor pushes text via `onChange`; this hook decides when
 * to persist.
 */
export function useDocument(projectId: string | undefined, path: string, opts: { autosaveMs: number }) {
  const qc = useQueryClient();
  const [doc, setDoc] = useState<DocState | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [saveState, setSaveState] = useState<SaveState>('clean');
  const [conflict, setConflict] = useState<Conflict | null>(null);
  const [externalChange, setExternalChange] = useState<{ revision: string } | null>(null);
  const [draft, setDraft] = useState<Draft | null>(null);

  const latest = useRef<{ text: string; revision: string; base: string } | null>(null);
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const saving = useRef<Promise<void> | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const d = await api.document(path);
      latest.current = { text: d.text, revision: d.revision, base: d.text };
      setDoc(d);
      setSaveState('clean');
      setConflict(null);
      setExternalChange(null);
      if (projectId) {
        const dr = await loadDraft(projectId, path);
        if (dr && dr.text !== d.text && (dr.baseRevision === d.revision || dr.ts > Date.now() - 7 * 86_400_000)) setDraft(dr);
        else if (dr) await clearDraft(projectId, path);
      }
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  }, [path, projectId]);

  useEffect(() => {
    void load();
    return () => {
      if (timer.current) clearTimeout(timer.current);
    };
  }, [load]);

  const persist = useCallback(
    async (immediate: boolean) => {
      const cur = latest.current;
      if (!cur || !doc) return;
      if (saving.current) await saving.current;
      const snapshot = latest.current!;
      if (snapshot.text === snapshot.base) {
        setSaveState('clean');
        return;
      }
      setSaveState('saving');
      const run = (async () => {
        try {
          const r = await api.saveDocument({ path, text: snapshot.text, baseRevision: snapshot.revision, immediate });
          latest.current = { text: latest.current!.text, revision: r.revision, base: snapshot.text };
          setDoc((d) => (d ? { ...d, revision: r.revision } : d));
          setSaveState(latest.current.text === snapshot.text ? 'saved' : 'dirty');
          if (projectId) void clearDraft(projectId, path);
          void qc.invalidateQueries({ queryKey: ['project'] });
          if (latest.current.text !== snapshot.text) schedule();
        } catch (e) {
          if (e instanceof RevisionConflict && e.currentText !== null) {
            setConflict({ mine: snapshot.text, base: snapshot.base, theirs: e.currentText, theirsRevision: e.currentRevision ?? '' });
            setSaveState('error');
          } else {
            setSaveState('error');
            setError((e as Error).message);
          }
        }
      })();
      saving.current = run;
      await run;
      saving.current = null;
    },
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [doc, path, projectId, qc],
  );

  const schedule = useCallback(() => {
    if (timer.current) clearTimeout(timer.current);
    timer.current = setTimeout(() => void persist(false), opts.autosaveMs);
  }, [persist, opts.autosaveMs]);

  const onChange = useCallback(
    (text: string) => {
      if (!latest.current) return;
      latest.current.text = text;
      setSaveState(text === latest.current.base ? 'clean' : 'dirty');
      if (conflict) return; // don't autosave over a conflict; user must resolve
      schedule();
      if (projectId) void saveDraft({ projectId, path, baseRevision: latest.current.revision, text, ts: Date.now() });
    },
    [schedule, projectId, path, conflict],
  );

  const saveNow = useCallback(() => {
    if (timer.current) clearTimeout(timer.current);
    return persist(true);
  }, [persist]);

  // External changes to this file (vim, sync, AI direct write from another tab).
  useEffect(
    () =>
      onAppEvent((ev) => {
        if (ev.type !== 'fs.changes' && ev.type !== 'document.saved') return;
        const cur = latest.current;
        if (!cur) return;
        const hits: { revision: string }[] = [];
        if (ev.type === 'document.saved') {
          const p = ev.payload as { path: string; revision: string };
          if (p.path === path && p.revision !== cur.revision) hits.push(p);
        } else {
          for (const c of ev.payload as { kind: string; path?: string; to?: string; revision?: string }[]) {
            const target = c.kind === 'move' ? c.to : c.path;
            if (target === path && c.revision && c.revision !== cur.revision) hits.push({ revision: c.revision });
          }
        }
        const h = hits[0];
        if (!h) return;
        if (cur.text === cur.base) void load();
        else setExternalChange(h);
      }),
    [path, load],
  );

  const resolveConflict = useCallback(
    async (text: string) => {
      const rev = conflict?.theirsRevision ?? (await api.document(path)).revision;
      latest.current = { text, revision: rev, base: latest.current?.base ?? '' };
      setConflict(null);
      setDoc((d) => (d ? { ...d, text, revision: rev } : d));
      await persist(true);
    },
    [conflict, path, persist],
  );

  /** Overwrite the disk version with the editor's text (user explicitly chose to). */
  const keepMine = useCallback(async () => {
    const cur = await api.document(path);
    if (latest.current) latest.current.revision = cur.revision;
    setExternalChange(null);
    await persist(true);
  }, [path, persist]);

  const applyDraft = useCallback(() => {
    if (!draft || !latest.current) return;
    latest.current.text = draft.text;
    setDoc((d) => (d ? { ...d, text: draft.text } : d));
    setSaveState('dirty');
    setDraft(null);
    schedule();
  }, [draft, schedule]);

  const discardDraft = useCallback(() => {
    setDraft(null);
    if (projectId) void clearDraft(projectId, path);
  }, [projectId, path]);

  return { doc, loading, error, saveState, conflict, externalChange, draft, onChange, saveNow, reload: load, resolveConflict, keepMine, applyDraft, discardDraft, latest };
}
