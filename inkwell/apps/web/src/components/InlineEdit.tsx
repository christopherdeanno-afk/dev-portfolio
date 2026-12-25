import { clsx } from 'clsx';
import { Pencil } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';

/** Text that turns into an input on click (or the pencil). Enter saves, Esc cancels, blur saves. */
export function InlineEdit({ value, onSave, className, inputClassName, placeholder, title = 'Click to rename' }: { value: string; onSave: (v: string) => void | Promise<unknown>; className?: string; inputClassName?: string; placeholder?: string; title?: string }) {
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState(value);
  const ref = useRef<HTMLInputElement>(null);
  useEffect(() => setDraft(value), [value]);
  useEffect(() => {
    if (editing) ref.current?.focus();
  }, [editing]);
  const commit = () => {
    setEditing(false);
    const v = draft.trim();
    if (v && v !== value) void onSave(v);
    else setDraft(value);
  };
  if (editing)
    return (
      <input
        ref={ref}
        className={clsx('input', inputClassName)}
        value={draft}
        placeholder={placeholder}
        autoFocus
        onFocus={(e) => e.target.select()}
        onChange={(e) => setDraft(e.target.value)}
        onBlur={commit}
        onKeyDown={(e) => {
          if (e.key === 'Enter') commit();
          if (e.key === 'Escape') (setDraft(value), setEditing(false));
        }}
      />
    );
  return (
    <button type="button" className="group inline-flex items-center gap-2 rounded-md text-left hover:bg-surface-3" style={{ font: 'inherit' }} onClick={() => setEditing(true)} title={title}>
      <span className={clsx('border-b border-dashed border-transparent group-hover:border-text-faint', className, !value && 'text-text-faint')}>{value || placeholder}</span>
      <Pencil size={14} className="shrink-0 text-text-faint transition-colors group-hover:text-text" />
    </button>
  );
}
