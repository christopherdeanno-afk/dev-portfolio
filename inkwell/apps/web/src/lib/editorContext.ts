import { create } from 'zustand';
import type { EditorStatePayload } from './aiStream';

interface EditorContextState {
  /** The document currently focused in an editor, with live cursor/selection. */
  current: EditorStatePayload | null;
  /** Which conversation is docked next to the editor (per document path). */
  dockedConversation: Record<string, string>;
  /** Prefilled prompt sent from an editor quick action. */
  pendingPrompt: { text: string; send: boolean } | null;
  set: (s: EditorStatePayload | null) => void;
  dock: (path: string, conversationId: string) => void;
  setPendingPrompt: (p: { text: string; send: boolean } | null) => void;
}

export const useEditorContext = create<EditorContextState>()((set) => ({
  current: null,
  dockedConversation: {},
  pendingPrompt: null,
  set: (current) => set({ current }),
  dock: (path, conversationId) => set((s) => ({ dockedConversation: { ...s.dockedConversation, [path]: conversationId } })),
  setPendingPrompt: (pendingPrompt) => set({ pendingPrompt }),
}));
