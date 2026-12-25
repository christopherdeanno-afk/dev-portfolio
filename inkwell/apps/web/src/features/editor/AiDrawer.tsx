import { useMutation } from '@tanstack/react-query';
import { Link } from '@tanstack/react-router';
import { ChevronDown, ExternalLink, Plus, X } from 'lucide-react';
import { useEffect } from 'react';
import { api } from '@/lib/api';
import { useEditorContext } from '@/lib/editorContext';
import { useConversations } from '@/lib/queries';
import { Menu, MenuItem, Spinner } from '@/components/ui';
import { ConversationView } from '@/features/conversations/ConversationView';

/** Chat docked beside the editor. Uses the conversation pinned to this document, or lets you pick/create one. */
export function AiDrawer({ path, onClose }: { path: string; onClose: () => void }) {
  const { data } = useConversations();
  const docked = useEditorContext((s) => s.dockedConversation[path]);
  const dock = useEditorContext((s) => s.dock);
  const create = useMutation({ mutationFn: () => api.createConversation({ title: 'New conversation' }), onSuccess: (c) => dock(path, c.id) });

  useEffect(() => {
    if (docked || !data) return;
    const main = data.conversations.find((c) => c.path === 'conversations/main.md') ?? data.conversations.find((c) => !c.archived);
    if (main) dock(path, main.id);
    else if (!create.isPending) create.mutate();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [data, docked]);

  const conv = data?.conversations.find((c) => c.id === docked);
  return (
    <aside className="flex h-full w-[min(44vw,620px)] shrink-0 flex-col border-l border-border bg-surface">
      <div className="flex items-center gap-1 border-b border-border px-2 py-1.5">
        <Menu
          trigger={(o) => (
            <button className={`btn-ghost gap-1 px-2 text-xs ${o ? 'bg-surface-3' : ''}`}>
              <span className="max-w-64 truncate font-medium">{conv?.title ?? 'Conversation'}</span>
              <ChevronDown size={12} />
            </button>
          )}
        >
          {(close) => (
            <>
              <MenuItem icon={<Plus size={13} />} onClick={() => (close(), create.mutate())}>
                New conversation
              </MenuItem>
              <div className="menu-sep" />
              {(data?.conversations ?? [])
                .filter((c) => !c.archived)
                .slice(0, 12)
                .map((c) => (
                  <MenuItem key={c.id} onClick={() => (close(), dock(path, c.id))}>
                    <span className="truncate">{c.title}</span>
                  </MenuItem>
                ))}
            </>
          )}
        </Menu>
        <span className="ml-auto" />
        {docked && (
          <Link to="/chat/$id" params={{ id: docked }} search={{}} className="btn-ghost p-1" title="Open in full chat">
            <ExternalLink size={13} />
          </Link>
        )}
        <button className="btn-ghost p-1" onClick={onClose} title="Close AI panel">
          <X size={14} />
        </button>
      </div>
      <div className="min-h-0 flex-1">
        {docked ? (
          <ConversationView id={docked} compact />
        ) : (
          <div className="flex h-full items-center justify-center">
            <Spinner />
          </div>
        )}
      </div>
    </aside>
  );
}
