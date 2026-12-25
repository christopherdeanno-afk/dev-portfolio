import { AlertTriangle } from 'lucide-react';
import { useMemo, useState } from 'react';
import { Dialog } from '@/components/ui';
import { merge3 } from './merge3';
import { SideBySide } from './MergeView';
import type { Conflict } from './useDocument';

/**
 * Shown when a save is rejected because the file changed on disk since it was
 * loaded. Offers an automatic 3-way merge, manual editing of the merged
 * result, or picking one side.
 */
export function ConflictDialog({ conflict, onResolve, onDiscardMine }: { conflict: Conflict; onResolve: (text: string) => void; onDiscardMine: () => void }) {
  const merged = useMemo(() => merge3(conflict.base, conflict.mine, conflict.theirs), [conflict]);
  const [text, setText] = useState(merged.text);
  const [view, setView] = useState<'merge' | 'compare'>(merged.conflicts ? 'merge' : 'compare');
  return (
    <Dialog open onClose={() => {}} title="This file changed on disk" width="max-w-6xl">
      <div className="mb-3 flex items-start gap-2 text-sm text-text-muted">
        <AlertTriangle size={16} className="mt-0.5 shrink-0 text-warning" />
        <div>
          Someone (or something — a terminal editor, a sync tool, or the AI) saved a newer version while you were editing.{' '}
          {merged.conflicts === 0 ? (
            <span className="text-success">The two sets of changes do not overlap and were merged automatically. Review and confirm.</span>
          ) : (
            <span className="text-warning">
              {merged.conflicts} overlapping {merged.conflicts === 1 ? 'region needs' : 'regions need'} a decision — edit the right-hand pane, keeping the lines you want between the markers.
            </span>
          )}
        </div>
      </div>
      <div className="mb-2 flex gap-1 text-xs">
        <button className={view === 'merge' ? 'btn-secondary' : 'btn-ghost'} onClick={() => setView('merge')}>
          Disk → merged (editable)
        </button>
        <button className={view === 'compare' ? 'btn-secondary' : 'btn-ghost'} onClick={() => setView('compare')}>
          Mine vs disk
        </button>
      </div>
      <div className="h-[55vh] overflow-hidden rounded-md border border-border bg-bg">
        {view === 'merge' ? <SideBySide a={conflict.theirs} b={text} onChangeB={setText} labelA="On disk now" labelB="Merged result (edit me)" /> : <SideBySide a={conflict.mine} b={conflict.theirs} labelA="Mine (unsaved)" labelB="On disk now" />}
      </div>
      <div className="mt-4 flex flex-wrap items-center justify-end gap-2">
        <button className="btn-ghost" onClick={onDiscardMine}>
          Discard mine, take disk
        </button>
        <button className="btn-secondary" onClick={() => onResolve(conflict.mine)}>
          Overwrite with mine
        </button>
        <button className="btn-primary" disabled={/^(<<<<<<<|=======|>>>>>>>)/m.test(text)} onClick={() => onResolve(text)} title={/^<<<<<<</m.test(text) ? 'Resolve the conflict markers first' : ''}>
          Save merged result
        </button>
      </div>
    </Dialog>
  );
}
