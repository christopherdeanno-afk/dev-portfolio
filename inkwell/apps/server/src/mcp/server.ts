import { randomBytes, timingSafeEqual } from 'node:crypto';
import fs from 'node:fs/promises';
import http from 'node:http';
import { McpServer } from '@modelcontextprotocol/sdk/server/mcp.js';
import { StreamableHTTPServerTransport } from '@modelcontextprotocol/sdk/server/streamableHttp.js';
import type { Logger } from 'pino';
import { z } from 'zod';
import { appFiles, xdgPaths } from '../config/xdg.js';
import { buildRegistry } from '../ai/chat.js';
import type { ToolContext, ToolRegistry } from '../ai/tools/registry.js';
import type { AppState } from '../http/state.js';

const TOKEN_KEY = 'INKWELL_MCP_TOKEN';

/** Read the MCP bearer token from secrets.env (never from config.yaml). */
export async function readMcpToken(): Promise<string | null> {
  const file = appFiles(xdgPaths()).secretsFile;
  try {
    const text = await fs.readFile(file, 'utf8');
    const m = new RegExp(`^\\s*(?:export\\s+)?${TOKEN_KEY}\\s*=\\s*["']?([^"'\\r\\n]+)["']?\\s*$`, 'm').exec(text);
    return m?.[1]?.trim() ?? null;
  } catch {
    return null;
  }
}

/** Generate (or rotate) the token; appends/replaces the line in secrets.env with mode 0600. */
export async function rotateMcpToken(): Promise<string> {
  const file = appFiles(xdgPaths()).secretsFile;
  const token = randomBytes(32).toString('base64url');
  let text = '';
  try {
    text = await fs.readFile(file, 'utf8');
  } catch {
    /* new file */
  }
  const re = new RegExp(`^\\s*(?:export\\s+)?${TOKEN_KEY}\\s*=.*$`, 'm');
  text = re.test(text) ? text.replace(re, `${TOKEN_KEY}=${token}`) : text + (text.endsWith('\n') || text === '' ? '' : '\n') + `${TOKEN_KEY}=${token}\n`;
  const { writeFileAtomic } = await import('../fs/atomic.js');
  await fs.mkdir(xdgPaths().config, { recursive: true });
  await writeFileAtomic(file, text, { mode: 0o600 });
  await fs.chmod(file, 0o600);
  return token;
}

export interface McpStatus {
  enabled: boolean;
  running: boolean;
  port: number;
  hasToken: boolean;
  tools: { name: string; readOnly: boolean }[];
  requests: number;
  lastRequestAt: string | null;
  lastError: string | null;
}

/**
 * Streamable-HTTP MCP endpoint on its own localhost listener. Every request
 * builds a fresh McpServer over the shared ToolRegistry (stateless mode), so
 * the tool set always reflects the current registry and open project.
 */
export class McpService {
  private server: http.Server | null = null;
  private registry: ToolRegistry = buildRegistry();
  private token: string | null = null;
  private hits: number[] = [];
  private requests = 0;
  private lastRequestAt: string | null = null;
  private lastError: string | null = null;

  constructor(
    private state: AppState,
    private log: Logger,
  ) {}

  status(): McpStatus {
    const cfg = this.state.config.mcp;
    return {
      enabled: cfg.enabled,
      running: !!this.server,
      port: cfg.port,
      hasToken: !!this.token,
      tools: [...this.exposedTools().map((t) => ({ name: t.name === 'search' ? 'search_project' : t.name, readOnly: t.annotations.readOnlyHint })), { name: 'search', readOnly: true }, { name: 'fetch', readOnly: true }],
      requests: this.requests,
      lastRequestAt: this.lastRequestAt,
      lastError: this.lastError,
    };
  }

  private exposedTools() {
    const cfg = this.state.config.mcp;
    return this.registry.list({ mcp: true, readOnly: !cfg.exposeWriteTools });
  }

  async start(): Promise<void> {
    await this.stop();
    const cfg = this.state.config.mcp;
    if (!cfg.enabled) return;
    this.token = await readMcpToken();
    if (!this.token) {
      this.lastError = 'No MCP token; generate one in Settings → ChatGPT.';
      this.log.warn(this.lastError);
      return;
    }
    this.server = http.createServer((req, res) => void this.handle(req, res));
    await new Promise<void>((resolve, reject) => {
      this.server!.once('error', reject);
      this.server!.listen(cfg.port, '127.0.0.1', () => resolve());
    });
    this.lastError = null;
    this.log.info({ port: cfg.port }, 'MCP server listening (localhost only; expose with a tunnel)');
  }

  async stop(): Promise<void> {
    if (!this.server) return;
    const s = this.server;
    this.server = null;
    await new Promise<void>((r) => s.close(() => r()));
  }

  /** Bearer header, or the token as the path segment after /mcp/ (ChatGPT's connector UI offers no API-key field; a secret URL is the practical equivalent). */
  private authorized(req: http.IncomingMessage, pathToken: string | null): boolean {
    if (!this.token) return false;
    const h = req.headers.authorization ?? '';
    const m = /^Bearer\s+(.+)$/i.exec(h);
    const presented = m?.[1]?.trim() ?? pathToken;
    if (!presented) return false;
    const a = Buffer.from(presented);
    const b = Buffer.from(this.token);
    return a.length === b.length && timingSafeEqual(a, b);
  }

  private rateLimited(): boolean {
    const now = Date.now();
    this.hits = this.hits.filter((t) => now - t < 60_000);
    if (this.hits.length >= this.state.config.mcp.rateLimitPerMinute) return true;
    this.hits.push(now);
    return false;
  }

  private async handle(req: http.IncomingMessage, res: http.ServerResponse): Promise<void> {
    const url = new URL(req.url ?? '/', 'http://localhost');
    if (url.pathname === '/health') {
      res.writeHead(200, { 'content-type': 'application/json' }).end(JSON.stringify({ ok: true, project: this.state.project?.id ?? null }));
      return;
    }
    const seg = /^\/mcp(?:\/([A-Za-z0-9_-]+))?\/?$/.exec(url.pathname);
    if (!seg) {
      res.writeHead(404).end();
      return;
    }
    if (!this.authorized(req, seg[1] ?? null)) {
      res.writeHead(401, { 'WWW-Authenticate': 'Bearer realm="inkwell"', 'content-type': 'application/json' }).end(JSON.stringify({ error: 'unauthorized' }));
      return;
    }
    if (this.rateLimited()) {
      res.writeHead(429, { 'content-type': 'application/json' }).end(JSON.stringify({ error: 'rate_limited' }));
      return;
    }
    this.requests++;
    this.lastRequestAt = new Date().toISOString();
    try {
      const server = this.buildServer();
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const transport = new StreamableHTTPServerTransport({ sessionIdGenerator: undefined } as any);
      res.on('close', () => void transport.close().catch(() => {}));
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      await server.connect(transport as any);
      await transport.handleRequest(req, res);
    } catch (err) {
      this.lastError = (err as Error).message;
      this.log.error({ err }, 'MCP request failed');
      if (!res.headersSent) res.writeHead(500, { 'content-type': 'application/json' }).end(JSON.stringify({ error: 'internal' }));
    }
  }

  private toolContext(): ToolContext {
    const ctx = this.state.requireProject();
    const index = this.state.requireIndex();
    return { ctx, index, client: 'chatgpt-mcp', writeMode: this.state.config.ai.writeMode };
  }

  private buildServer(): McpServer {
    const server = new McpServer({ name: 'inkwell', version: '0.1.0' }, { instructions: this.instructions() });
    const max = this.state.config.mcp.maxResultChars;

    const wrap = (result: unknown, isError = false) => {
      let text = typeof result === 'string' ? result : JSON.stringify(result, null, 1);
      let truncated = false;
      if (text.length > max) {
        const cut = text.lastIndexOf('\n', max);
        text = text.slice(0, cut > 0 ? cut : max) + '\n…[truncated — narrow the request or page with range/scene]';
        truncated = true;
      }
      const structured = result && typeof result === 'object' && !Array.isArray(result) ? (result as Record<string, unknown>) : { value: result };
      return { content: [{ type: 'text' as const, text }], structuredContent: truncated ? { truncated: true, ...structured } : structured, isError };
    };

    for (const def of this.exposedTools()) {
      // `search`/`fetch` are reserved for the ChatGPT compatibility pair below.
      const exposedName = def.name === 'search' ? 'search_project' : def.name;
      server.registerTool(
        exposedName,
        {
          description: def.description,
          inputSchema: def.input as z.ZodObject<z.ZodRawShape>,
          annotations: { readOnlyHint: def.annotations.readOnlyHint, destructiveHint: def.annotations.destructiveHint ?? false, idempotentHint: def.annotations.idempotentHint ?? false, openWorldHint: false },
        },
        async (args: Record<string, unknown>) => {
          let tc: ToolContext;
          try {
            tc = this.toolContext();
          } catch {
            return wrap({ error: 'NO_PROJECT', message: 'Open a project in Inkwell first.' }, true);
          }
          const r = await this.registry.invoke(def.name, args, tc);
          this.log.info({ tool: def.name, ok: r.ok, ms: r.durationMs, client: 'chatgpt-mcp' }, 'mcp tool call');
          return wrap(r.ok ? r.result : { error: r.error }, !r.ok);
        },
      );
    }

    // Deep-Research-style compatibility pair (works on plans limited to read-only search/fetch connectors).
    server.registerTool(
      'search',
      {
        description: 'Search the active Inkwell project (manuscript, story bible, notes, decisions, past conversations). Returns result ids for fetch.',
        inputSchema: z.object({ query: z.string() }) as z.ZodObject<z.ZodRawShape>,
        annotations: { readOnlyHint: true, openWorldHint: false },
      },
      async (args: Record<string, unknown>) => {
        const query = String(args['query'] ?? '');
        let tc: ToolContext;
        try {
          tc = this.toolContext();
        } catch {
          return wrap({ results: [], error: 'NO_PROJECT' }, true);
        }
        const r = await tc.index.search.search(query, { authority: 'any', conversations: true }, 20);
        const results = r.hits.map((h) => ({ id: h.messageId ? `msg:${h.messageId}` : h.docId, title: `${h.title}${h.headingPath && h.headingPath !== h.title ? ' › ' + h.headingPath.replace(h.title + ' › ', '') : ''} [${h.tier}]`, url: `inkwell://${tc.ctx.id}/${h.path}`, text: h.text.slice(0, 600) }));
        return wrap({ results });
      },
    );
    server.registerTool(
      'fetch',
      {
        description: 'Fetch the full content of a search result by id (document id, chapter id, or msg:<message id>).',
        inputSchema: z.object({ id: z.string() }) as z.ZodObject<z.ZodRawShape>,
        annotations: { readOnlyHint: true, openWorldHint: false },
      },
      async (args: Record<string, unknown>) => {
        const id = String(args['id'] ?? '');
        let tc: ToolContext;
        try {
          tc = this.toolContext();
        } catch {
          return wrap({ error: 'NO_PROJECT' }, true);
        }
        if (id.startsWith('msg:')) {
          const row = tc.index.db.prepare('select m.text, m.role, m.ts, c.title, c.path, c.id as convId from messages m join conversations c on c.id = m.conv_id where m.id = ?').get(id.slice(4)) as { text: string; role: string; ts: string; title: string; path: string; convId: string } | undefined;
          if (!row) return wrap({ error: 'NOT_FOUND' }, true);
          return wrap({ id, title: `${row.title} — ${row.role} message`, text: row.text, url: `inkwell://${tc.ctx.id}/${row.path}`, metadata: { tier: 'conversation', ts: row.ts, conversation: row.convId } });
        }
        const r = await this.registry.invoke('read_document', { ref: id }, tc);
        if (!r.ok) return wrap({ error: r.error }, true);
        const d = r.result as { title: string; text: string; path: string; tier: string; revision: string; type: string };
        return wrap({ id, title: d.title, text: d.text, url: `inkwell://${tc.ctx.id}/${d.path}`, metadata: { tier: d.tier, revision: d.revision, type: d.type } });
      },
    );
    return server;
  }

  private instructions(): string {
    const p = this.state.project;
    return [
      'Inkwell is a local novel-development environment. These tools operate ONLY on the project currently open in Inkwell' + (p ? ` ("${p.manifest.title}")` : ' (none open right now)') + '.',
      'Authority tiers: manuscript-current > canon > decision-accepted > outline > notes > conversation (brainstorm) > manuscript-historical > rejected. State which tier supports a claim; never present brainstorm or rejected material as canon.',
      'Writes never change the manuscript directly: propose_edit creates a proposal the author reviews in Inkwell. Notes, inbox items and decisions are written directly and are undoable.',
      'Investigate before answering: use search_project (rich, scoped) or search (simple) with several phrasings, read whole chapters with read_document, re-read earlier conversations with read_conversation.',
    ].join('\n');
  }
}
