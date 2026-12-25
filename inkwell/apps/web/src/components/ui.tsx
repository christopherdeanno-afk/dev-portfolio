import { clsx } from 'clsx';
import { X } from 'lucide-react';
import { useEffect, useRef, useState, type ReactNode } from 'react';
import { createPortal } from 'react-dom';

export function Dialog({ open, onClose, title, children, width = 'max-w-lg' }: { open: boolean; onClose: () => void; title: string; children: ReactNode; width?: string }) {
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && onClose();
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [open, onClose]);
  if (!open) return null;
  return createPortal(
    <div className="fixed inset-0 z-50 flex items-start justify-center bg-black/60 p-4 pt-[12vh]" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <div role="dialog" aria-modal className={clsx('w-full rounded-lg border border-border bg-surface-2 shadow-[var(--shadow-popover)]', width)}>
        <div className="flex items-center justify-between border-b border-border px-4 py-3">
          <h2 className="text-sm font-semibold">{title}</h2>
          <button className="btn-ghost -mr-2 p-1" onClick={onClose} aria-label="Close">
            <X size={16} />
          </button>
        </div>
        <div className="p-4">{children}</div>
      </div>
    </div>,
    document.body,
  );
}

export function Menu({ trigger, children, align = 'left' }: { trigger: (open: boolean) => ReactNode; children: ReactNode | ((close: () => void) => ReactNode); align?: 'left' | 'right' }) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!open) return;
    const onDoc = (e: MouseEvent) => !ref.current?.contains(e.target as Node) && setOpen(false);
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && setOpen(false);
    document.addEventListener('mousedown', onDoc);
    window.addEventListener('keydown', onKey);
    return () => {
      document.removeEventListener('mousedown', onDoc);
      window.removeEventListener('keydown', onKey);
    };
  }, [open]);
  const close = () => setOpen(false);
  return (
    <div ref={ref} className="relative">
      <div onClick={() => setOpen((v) => !v)}>{trigger(open)}</div>
      {open && (
        <div className={clsx('menu absolute z-40 mt-1', align === 'right' ? 'right-0' : 'left-0')} onClick={(e) => e.stopPropagation()}>
          {typeof children === 'function' ? children(close) : children}
        </div>
      )}
    </div>
  );
}

export function MenuItem({ icon, children, onClick, disabled, shortcut }: { icon?: ReactNode; children: ReactNode; onClick?: () => void; disabled?: boolean; shortcut?: string }) {
  return (
    <button className="menu-item" onClick={onClick} disabled={disabled}>
      {icon && <span className="w-4 text-text-muted">{icon}</span>}
      <span className="flex-1">{children}</span>
      {shortcut && <span className="kbd">{shortcut}</span>}
    </button>
  );
}

export function Field({ label, children, hint }: { label: string; children: ReactNode; hint?: string }) {
  return (
    <label className="block space-y-1">
      <span className="text-xs font-medium text-text-muted">{label}</span>
      {children}
      {hint && <span className="block text-xs text-text-faint">{hint}</span>}
    </label>
  );
}

export function Empty({ title, children, icon }: { title: string; children?: ReactNode; icon?: ReactNode }) {
  return (
    <div className="flex h-full flex-col items-center justify-center gap-2 p-12 text-center text-text-muted">
      {icon && <div className="text-text-faint">{icon}</div>}
      <div className="text-base font-medium text-text">{title}</div>
      {children && <div className="max-w-md text-sm">{children}</div>}
    </div>
  );
}

export function Spinner({ className }: { className?: string }) {
  return <span className={clsx('inline-block h-4 w-4 animate-spin rounded-full border-2 border-text-faint border-t-accent', className)} />;
}

export function TierBadge({ tier }: { tier: string }) {
  const color =
    tier === 'manuscript-current'
      ? 'text-tier-current bg-tier-current/10'
      : tier === 'canon' || tier === 'decision-accepted'
        ? 'text-tier-canon bg-tier-canon/10'
        : tier === 'manuscript-historical'
          ? 'text-tier-historical bg-tier-historical/10'
          : tier === 'rejected'
            ? 'text-tier-rejected bg-tier-rejected/10'
            : 'text-text-muted bg-surface-3';
  const label: Record<string, string> = {
    'manuscript-current': 'current',
    canon: 'canon',
    'decision-accepted': 'accepted',
    outline: 'outline',
    notes: 'notes',
    conversation: 'chat',
    'decision-open': 'open',
    'manuscript-historical': 'historical',
    rejected: 'rejected',
    'ai-suggestion': 'suggestion',
  };
  return <span className={clsx('badge', color)}>{label[tier] ?? tier}</span>;
}

export function Notices() {
  return null;
}

export function useConfirm() {
  const [state, setState] = useState<{ title: string; body?: string; danger?: boolean; resolve: (ok: boolean) => void } | null>(null);
  const confirm = (title: string, body?: string, danger = false) => new Promise<boolean>((resolve) => setState({ title, body, danger, resolve }));
  const el = (
    <Dialog open={!!state} onClose={() => state?.resolve(false) || setState(null)} title={state?.title ?? ''} width="max-w-md">
      {state?.body && <p className="mb-4 text-sm text-text-muted">{state.body}</p>}
      <div className="flex justify-end gap-2">
        <button
          className="btn-secondary"
          onClick={() => {
            state?.resolve(false);
            setState(null);
          }}
        >
          Cancel
        </button>
        <button
          className={state?.danger ? 'btn-danger' : 'btn-primary'}
          autoFocus
          onClick={() => {
            state?.resolve(true);
            setState(null);
          }}
        >
          Confirm
        </button>
      </div>
    </Dialog>
  );
  return { confirm, el };
}
