import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Copy, KeyRound, RefreshCw } from 'lucide-react';
import { useState } from 'react';
import { api, type AppConfig } from '@/lib/api';
import { useUi } from '@/lib/store';

/** Settings → ChatGPT: enable the MCP endpoint, manage the token, show tools and the connection procedure. */
export function McpSection({ form, set }: { form: AppConfig; set: (v: Partial<AppConfig['mcp']>) => void }) {
  const { data } = useQuery({ queryKey: ['mcp-status'], queryFn: api.mcpStatus, refetchInterval: 10_000 });
  const qc = useQueryClient();
  const notify = useUi((s) => s.notify);
  const [token, setToken] = useState<string | null>(null);
  const rotate = useMutation({
    mutationFn: api.mcpRotateToken,
    onSuccess: (r) => {
      setToken(r.token);
      void qc.invalidateQueries({ queryKey: ['mcp-status'] });
    },
    onError: (e: Error) => notify('error', e.message),
  });
  const st = data?.status;
  return (
    <div className="space-y-4">
      <p className="text-sm text-text-muted">
        Inkwell can act as a private <strong>MCP server</strong> so ChatGPT (web, Developer mode) can search and read the <em>currently open</em> project and drop notes or edit proposals into it. Manuscript changes from ChatGPT always arrive as proposals you review here. Inkwell itself stays local — you decide when to expose the endpoint through a tunnel.
      </p>
      <div className="grid grid-cols-2 gap-3">
        <label className="flex items-center gap-2 text-sm">
          <input type="checkbox" checked={form.mcp.enabled} onChange={(e) => set({ enabled: e.target.checked })} /> Enable MCP server
        </label>
        <label className="flex items-center gap-2 text-sm">
          <input type="checkbox" checked={form.mcp.exposeWriteTools} onChange={(e) => set({ exposeWriteTools: e.target.checked })} /> Expose write tools (proposals, notes, inbox, decisions)
        </label>
        <label className="block space-y-1">
          <span className="text-xs font-medium text-text-muted">Port (localhost only)</span>
          <input type="number" className="input w-32" value={form.mcp.port} onChange={(e) => set({ port: Number(e.target.value) })} />
        </label>
        <label className="block space-y-1">
          <span className="text-xs font-medium text-text-muted">Rate limit (requests / minute)</span>
          <input type="number" className="input w-32" value={form.mcp.rateLimitPerMinute} onChange={(e) => set({ rateLimitPerMinute: Number(e.target.value) })} />
        </label>
      </div>

      <div className="rounded-md border border-border bg-surface-2 p-3 text-sm">
        <div className="flex items-center gap-2">
          <span className={`h-2 w-2 rounded-full ${st?.running ? 'bg-success' : 'bg-text-faint'}`} />
          <span>{st?.running ? `Listening on http://127.0.0.1:${st.port}/mcp` : st?.enabled ? 'Enabled but not running' : 'Disabled'}</span>
          {st?.lastError && <span className="text-warning">· {st.lastError}</span>}
          <span className="ml-auto text-xs text-text-faint">
            {st?.requests ?? 0} requests{st?.lastRequestAt ? ` · last ${new Date(st.lastRequestAt).toLocaleTimeString()}` : ''}
          </span>
        </div>
        <div className="mt-3 flex items-center gap-2">
          <KeyRound size={14} className="text-text-muted" />
          <span className="text-xs text-text-muted">Bearer token: {data?.hasToken ? 'set (stored in secrets.env)' : 'not generated'}</span>
          <button className="btn-secondary ml-auto" onClick={() => rotate.mutate()} disabled={rotate.isPending}>
            <RefreshCw size={13} /> {data?.hasToken ? 'Rotate token' : 'Generate token'}
          </button>
        </div>
        {token && (
          <div className="mt-2 flex items-center gap-2 rounded bg-surface px-2 py-1.5 font-mono text-xs">
            <span className="flex-1 break-all">{token}</span>
            <button className="btn-ghost p-1" title="Copy" onClick={() => void navigator.clipboard.writeText(token).then(() => notify('info', 'Token copied. It will not be shown again.'))}>
              <Copy size={13} />
            </button>
          </div>
        )}
        {token && <p className="mt-1 text-xs text-warning">Copy it now — it is shown only once. Rotating invalidates the old token.</p>}
      </div>

      <details className="text-sm">
        <summary className="cursor-pointer text-text-muted">Connecting ChatGPT (step by step)</summary>
        <ol className="mt-2 list-decimal space-y-1 pl-5 text-text-muted">
          <li>Enable the server above, save settings, and generate a token.</li>
          <li>
            Expose the port with a tunnel, e.g. <code className="font-mono text-xs">cloudflared tunnel --url http://127.0.0.1:{form.mcp.port}</code> or <code className="font-mono text-xs">ngrok http {form.mcp.port}</code>. Note the public <code className="font-mono text-xs">https://…</code> URL.
          </li>
          <li>
            In ChatGPT (web): Settings → <em>Security and login</em> (or Apps → Advanced) → turn on <strong>Developer mode</strong>.
          </li>
          <li>
            Apps/Plugins → <strong>+</strong> → name “Inkwell”, URL <code className="font-mono text-xs">https://&lt;tunnel&gt;/mcp</code>, authentication: bearer / API key → paste the token → Create. ChatGPT scans the tools.
          </li>
          <li>In a chat, enable Inkwell and ask about your open project. Proposed manuscript edits show up in Inkwell’s chat/proposal cards for review.</li>
        </ol>
        <p className="mt-2 text-xs text-text-faint">
          Current ChatGPT limits: write tools and custom tool names require Business/Enterprise/Edu; Plus/Pro connectors get the read-only <code className="font-mono">search</code>/<code className="font-mono">fetch</code> pair, which Inkwell also exposes. Tool calls time out around 60 s; large results are truncated and can be paged.
        </p>
      </details>

      {st && st.tools.length > 0 && (
        <details className="text-sm">
          <summary className="cursor-pointer text-text-muted">Exposed tools ({st.tools.length})</summary>
          <ul className="mt-2 columns-2 text-xs">
            {st.tools.map((t) => (
              <li key={t.name} className="font-mono">
                {t.name} <span className="text-text-faint">{t.readOnly ? 'read' : 'write'}</span>
              </li>
            ))}
          </ul>
        </details>
      )}
    </div>
  );
}
