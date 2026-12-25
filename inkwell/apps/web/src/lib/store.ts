import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { applyAgentEvent } from './aiStream';

export interface Tab {
  path: string;
  title: string;
}

export interface RecentItem {
  path: string;
  title: string;
  kind: string;
  at: number;
}

interface UiState {
  sidebarOpen: boolean;
  projectNavOpen: boolean;
  focusMode: boolean;
  tabs: Tab[];
  activeTab: string | null;
  recents: Record<string, RecentItem[]>; // projectId → recents
  notices: { id: number; kind: 'info' | 'warn' | 'error'; text: string }[];
  /** conversationId → live turn snapshot (runs survive navigation; not persisted) */
  liveRuns: Record<string, import('./aiStream').LiveTurn>;
  /** conversationId → AI currently working (set from server ai.activity events) */
  aiActive: Record<string, boolean>;

  toggleSidebar: () => void;
  setProjectNavOpen: (v: boolean) => void;
  setFocusMode: (v: boolean) => void;
  openTab: (t: Tab) => void;
  closeTab: (path: string) => void;
  renameTab: (path: string, next: Tab) => void;
  setActiveTab: (path: string | null) => void;
  touchRecent: (projectId: string, item: Omit<RecentItem, 'at'>) => void;
  notify: (kind: 'info' | 'warn' | 'error', text: string) => void;
  dismiss: (id: number) => void;
  resetProjectUi: () => void;
  setLiveRun: (convId: string, turn: import('./aiStream').LiveTurn) => void;
  pushRunEvent: (convId: string, ev: import('./aiStream').AgentEvent) => void;
  markRunDone: (convId: string) => void;
  clearLiveRun: (convId: string) => void;
  setAiActive: (convId: string, on: boolean) => void;
}

let noticeSeq = 1;

export const useUi = create<UiState>()(
  persist(
    (set) => ({
      sidebarOpen: true,
      projectNavOpen: false,
      focusMode: false,
      tabs: [],
      activeTab: null,
      recents: {},
      notices: [],
      liveRuns: {},
      aiActive: {},

      toggleSidebar: () => set((s) => ({ sidebarOpen: !s.sidebarOpen })),
      setProjectNavOpen: (v) => set({ projectNavOpen: v }),
      setFocusMode: (v) => set({ focusMode: v }),
      openTab: (t) =>
        set((s) => {
          const exists = s.tabs.some((x) => x.path === t.path);
          return { tabs: exists ? s.tabs.map((x) => (x.path === t.path ? t : x)) : [...s.tabs, t], activeTab: t.path };
        }),
      closeTab: (path) =>
        set((s) => {
          const i = s.tabs.findIndex((x) => x.path === path);
          const tabs = s.tabs.filter((x) => x.path !== path);
          const activeTab = s.activeTab === path ? (tabs[Math.min(i, tabs.length - 1)]?.path ?? null) : s.activeTab;
          return { tabs, activeTab };
        }),
      renameTab: (path, next) => set((s) => ({ tabs: s.tabs.map((x) => (x.path === path ? next : x)), activeTab: s.activeTab === path ? next.path : s.activeTab })),
      setActiveTab: (path) => set({ activeTab: path }),
      touchRecent: (projectId, item) =>
        set((s) => {
          const list = (s.recents[projectId] ?? []).filter((r) => r.path !== item.path);
          list.unshift({ ...item, at: Date.now() });
          return { recents: { ...s.recents, [projectId]: list.slice(0, 20) } };
        }),
      notify: (kind, text) => set((s) => ({ notices: [...s.notices.slice(-4), { id: noticeSeq++, kind, text }] })),
      dismiss: (id) => set((s) => ({ notices: s.notices.filter((n) => n.id !== id) })),
      resetProjectUi: () => set({ tabs: [], activeTab: null, focusMode: false, liveRuns: {}, aiActive: {} }),
      setLiveRun: (convId, turn) => set((s) => ({ liveRuns: { ...s.liveRuns, [convId]: turn } })),
      pushRunEvent: (convId, ev) =>
        set((s) => {
          const prev = s.liveRuns[convId];
          if (!prev) return s;
          const turn: import('./aiStream').LiveTurn = { ...prev, steps: [...prev.steps], proposals: [...prev.proposals] };
          applyAgentEvent(turn, ev);
          return { liveRuns: { ...s.liveRuns, [convId]: turn } };
        }),
      markRunDone: (convId) =>
        set((s) => {
          const prev = s.liveRuns[convId];
          return prev ? { liveRuns: { ...s.liveRuns, [convId]: { ...prev, done: true } } } : s;
        }),
      clearLiveRun: (convId) =>
        set((s) => {
          if (s.liveRuns[convId] && !s.liveRuns[convId].done) return s; // a new turn already replaced it
          const { [convId]: _drop, ...rest } = s.liveRuns;
          return { liveRuns: rest };
        }),
      setAiActive: (convId, on) => set((s) => ({ aiActive: { ...s.aiActive, [convId]: on } })),
    }),
    { name: 'inkwell-ui', partialize: (s) => ({ sidebarOpen: s.sidebarOpen, projectNavOpen: s.projectNavOpen, tabs: s.tabs, activeTab: s.activeTab, recents: s.recents }) },
  ),
);
