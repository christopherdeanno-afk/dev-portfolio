import { useMutation, useQueryClient } from '@tanstack/react-query';
import { Link, useNavigate } from '@tanstack/react-router';
import { clsx } from 'clsx';
import { Archive, ArchiveRestore, GitFork, MessageSquare, MoreHorizontal, Pencil, Plus, Trash2 } from 'lucide-react';
import { useEffect, useState } from 'react';
import { api } from '@/lib/api';
import { fmtRelative, useConversations } from '@/lib/queries';
import { useUi } from '@/lib/store';
import { Dialog, Empty, Field, Menu, MenuItem, useConfirm } from '@/components/ui';

export function ConversationsList({ activeId, autoNew }: { activeId?: string; autoNew?: boolean }) {
  const { data } = useConversations();
  const qc = useQueryClient();
  const nav = useNavigate();
  const notify = useUi((s) => s.notify);
  const { confirm, el } = useConfirm();
  const [showArchived, setShowArchived] = useState(false);
  const [renaming, setRenaming] = useState<{ id: string; title: string } | null>(null);

  const create = useMutation({
    mutationFn: () => api.createConversation({}),
    onSuccess: (c) => {
      void qc.invalidateQueries({ queryKey: ['conversations'] });
      void nav({ to: '/chat/$id', params: { id: c.id }, search: {} });
    },
    onError: (e: Error) => notify('error', e.message),
  });
  const update = useMutation({
    mutationFn: ({ id, patch }: { id: string; patch: Parameters<typeof api.updateConversation>[1] }) => api.updateConversation(id, patch),
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ['conversations'] });
      void qc.invalidateQueries({ queryKey: ['conversation'] });
      setRenaming(null);
    },
  });
  const remove = useMutation({
    mutationFn: (id: string) => api.deleteConversation(id),
    onSuccess: (_r, id) => {
      void qc.invalidateQueries({ queryKey: ['conversations'] });
      if (id === activeId) void nav({ to: '/chat', search: {} });
      notify('info', 'Conversation moved to trash.');
    },
  });

  useEffect(() => {
    if (autoNew && !create.isPending) create.mutate();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [autoNew]);

  const list = (data?.conversations ?? []).filter((c) => showArchived || !c.archived);
  return (
    <div className="flex h-full w-72 shrink-0 flex-col border-r border-border bg-surface">
      <div className="flex items-center gap-2 px-3 py-2">
        <span className="text-xs font-semibold uppercase tracking-wide text-text-muted">Conversations</span>
        <button className="btn-ghost ml-auto p-1" title="New conversation" onClick={() => create.mutate()}>
          <Plus size={15} />
        </button>
      </div>
      <div className="min-h-0 flex-1 overflow-auto px-1.5">
        {list.length === 0 && (
          <Empty title="No conversations" icon={<MessageSquare size={28} />}>
            Start one — everything you discuss is saved to <code className="font-mono text-xs">conversations/</code>.
          </Empty>
        )}
        {list.map((c) => (
          <div key={c.id} className={clsx('group relative rounded-md hover:bg-surface-3', activeId === c.id && 'bg-accent-softer')}>
            <Link to="/chat/$id" params={{ id: c.id }} search={{}} className="block px-2.5 py-2">
              <div className="flex items-center gap-1.5">
                {c.forkedFrom && <GitFork size={11} className="text-text-faint" />}
                <span className={clsx('truncate text-sm', c.archived && 'text-text-faint')}>{c.title}</span>
                <span className="ml-auto shrink-0 text-[11px] text-text-faint">{fmtRelative(c.updated ?? c.created)}</span>
              </div>
              {c.lastMessagePreview && <div className="mt-0.5 truncate text-xs text-text-faint">{c.lastMessagePreview}</div>}
            </Link>
            <div className="absolute right-1 top-1 opacity-0 group-hover:opacity-100">
              <Menu
                align="right"
                trigger={() => (
                  <button className="btn-ghost p-1">
                    <MoreHorizontal size={13} />
                  </button>
                )}
              >
                {(close) => (
                  <>
                    <MenuItem icon={<Pencil size={13} />} onClick={() => (close(), setRenaming({ id: c.id, title: c.title }))}>
                      Rename
                    </MenuItem>
                    <MenuItem icon={c.archived ? <ArchiveRestore size={13} /> : <Archive size={13} />} onClick={() => (close(), update.mutate({ id: c.id, patch: { archived: !c.archived } }))}>
                      {c.archived ? 'Unarchive' : 'Archive'}
                    </MenuItem>
                    <div className="menu-sep" />
                    <MenuItem
                      icon={<Trash2 size={13} />}
                      onClick={async () => {
                        close();
                        if (await confirm('Move this conversation to trash?', 'It can be restored from Trash.', true)) remove.mutate(c.id);
                      }}
                    >
                      Delete
                    </MenuItem>
                  </>
                )}
              </Menu>
            </div>
          </div>
        ))}
      </div>
      <button className="border-t border-border px-3 py-2 text-left text-xs text-text-faint hover:text-text" onClick={() => setShowArchived((v) => !v)}>
        {showArchived ? 'Hide archived' : `Show archived (${(data?.conversations ?? []).filter((c) => c.archived).length})`}
      </button>
      <Dialog open={!!renaming} onClose={() => setRenaming(null)} title="Rename conversation" width="max-w-sm">
        <form
          className="space-y-3"
          onSubmit={(e) => {
            e.preventDefault();
            const t = (new FormData(e.currentTarget).get('title') as string).trim();
            if (t && renaming) update.mutate({ id: renaming.id, patch: { title: t } });
          }}
        >
          <Field label="Title">
            <input name="title" className="input" defaultValue={renaming?.title} autoFocus />
          </Field>
          <div className="flex justify-end gap-2">
            <button type="button" className="btn-secondary" onClick={() => setRenaming(null)}>
              Cancel
            </button>
            <button className="btn-primary">Rename</button>
          </div>
        </form>
      </Dialog>
      {el}
    </div>
  );
}
