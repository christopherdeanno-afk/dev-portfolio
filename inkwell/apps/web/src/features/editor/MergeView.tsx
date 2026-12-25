import { markdown } from '@codemirror/lang-markdown';
import { MergeView as CMMergeView, unifiedMergeView } from '@codemirror/merge';
import { EditorState } from '@codemirror/state';
import { EditorView } from '@codemirror/view';
import { useEffect, useRef } from 'react';

/** Side-by-side diff. `b` is editable when `onChangeB` is given. */
export function SideBySide({ a, b, onChangeB, labelA = 'Before', labelB = 'After' }: { a: string; b: string; onChangeB?: (text: string) => void; labelA?: string; labelB?: string }) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!ref.current) return;
    const mv = new CMMergeView({
      a: { doc: a, extensions: [markdown(), EditorView.editable.of(false), EditorState.readOnly.of(true), EditorView.lineWrapping] },
      b: {
        doc: b,
        extensions: [
          markdown(),
          EditorView.lineWrapping,
          EditorView.editable.of(!!onChangeB),
          EditorState.readOnly.of(!onChangeB),
          EditorView.updateListener.of((u) => u.docChanged && onChangeB?.(u.state.doc.toString())),
        ],
      },
      parent: ref.current,
      collapseUnchanged: { margin: 3, minSize: 4 },
      highlightChanges: true,
      gutter: true,
    });
    return () => mv.destroy();
    // Recreate only when inputs change identity
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [a, b]);
  return (
    <div className="flex h-full flex-col">
      <div className="grid grid-cols-2 border-b border-border text-xs text-text-muted">
        <div className="px-3 py-1.5">{labelA}</div>
        <div className="border-l border-border px-3 py-1.5">{labelB}</div>
      </div>
      <div ref={ref} className="cm-mergeView min-h-0 flex-1 overflow-auto [&_.cm-mergeView]:h-full [&_.cm-mergeViewEditors]:h-full" />
    </div>
  );
}

/** Unified inline diff of `original` → `current` (read-only). */
export function UnifiedDiff({ original, current }: { original: string; current: string }) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!ref.current) return;
    const view = new EditorView({
      state: EditorState.create({
        doc: current,
        extensions: [markdown(), EditorView.lineWrapping, EditorView.editable.of(false), EditorState.readOnly.of(true), unifiedMergeView({ original, mergeControls: false, highlightChanges: true, collapseUnchanged: { margin: 3, minSize: 4 } })],
      }),
      parent: ref.current,
    });
    return () => view.destroy();
  }, [original, current]);
  return <div ref={ref} className="cm-mergeView h-full overflow-auto" />;
}
