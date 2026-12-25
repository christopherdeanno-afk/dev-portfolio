import { createHash, randomBytes } from 'node:crypto';
import { McpServer } from '@modelcontextprotocol/sdk/server/mcp.js';
import { StreamableHTTPServerTransport } from '@modelcontextprotocol/sdk/server/streamableHttp.js';
import type { FastifyInstance, FastifyReply, FastifyRequest } from 'fastify';
import type { Db } from '../db/connection.ts';
import type { Config } from '../config.ts';
import { uuidv7 } from '../../shared/ids.ts';
import { insertRow, updateRow } from '../domain/observations.ts';
import { AppError } from '../errors.ts';
import { SERVER_INSTRUCTIONS, TOOLS, type ToolContext } from './tools.ts';
import pkg from '../../../package.json' with { type: 'json' };

export type Scope = 'read' | 'write';

/** Build an MCP server exposing Ledger's tools. Read scope gets only read-only tools. */
export function createMcpServer(ctx: ToolContext, scope: Scope): McpServer {
  const server = new McpServer({ name: 'ledger', title: 'Ledger — personal health record', version: pkg.version }, { instructions: SERVER_INSTRUCTIONS });
  for (const t of TOOLS) {
    if (scope === 'read' && t.access !== 'read') continue;
    server.registerTool(
      t.name,
      {
        title: t.title,
        description: t.description,
        inputSchema: t.input,
        annotations: {
          title: t.title,
          readOnlyHint: t.access === 'read',
          destructiveHint: t.access === 'destructive',
          idempotentHint: t.access === 'read',
          openWorldHint: false,
        },
      },
      async (args: unknown) => {
        try {
          const result = await t.run(ctx, args ?? {});
          return { content: [{ type: 'text' as const, text: JSON.stringify(result ?? { ok: true }) }] };
        } catch (e) {
          const msg = e instanceof AppError || e instanceof Error ? e.message : String(e);
          return { isError: true, content: [{ type: 'text' as const, text: `Error: ${msg}` }] };
        }
      },
    );
  }
  return server;
}

// ---- tokens -----------------------------------------------------------------------------------

const sha = (s: string) => createHash('sha256').update(s).digest('hex');

export function createToken(db: Db, name: string, scope: Scope) {
  const token = `ldg_${randomBytes(32).toString('base64url')}`;
  const id = uuidv7();
  db.write('user', () => insertRow(db, 'api_token', { id, name: name.slice(0, 80) || 'MCP client', token_hash: sha(token), scope, created_at: new Date().toISOString() }));
  return { id, name, scope, token };
}

export const listTokens = (db: Db) =>
  db.sql.prepare('SELECT id, name, scope, created_at, last_used_at, revoked_at FROM api_token ORDER BY created_at DESC').all();

export const revokeToken = (db: Db, id: string) => updateRow(db, 'api_token', id, { revoked_at: new Date().toISOString() }, 'user', 'revoked');

export function verifyToken(db: Db, token: string | undefined) {
  if (!token) return undefined;
  const row = db.sql.prepare('SELECT id, name, scope, last_used_at FROM api_token WHERE token_hash = ? AND revoked_at IS NULL').get(sha(token)) as
    | { id: string; name: string; scope: Scope; last_used_at: string | null }
    | undefined;
  if (row && (!row.last_used_at || Date.now() - Date.parse(row.last_used_at) > 3600_000)) {
    db.sql.prepare('UPDATE api_token SET last_used_at = ? WHERE id = ?').run(new Date().toISOString(), row.id);
  }
  return row;
}

// ---- Streamable HTTP endpoint -------------------------------------------------------------------

/**
 * POST /mcp — stateless Streamable HTTP (a fresh server per request; no session state).
 * Always requires `Authorization: Bearer <token>`, even from localhost, because tunnels and
 * proxies (e.g. OpenAI's tunnel-client) arrive via loopback.
 */
export function registerMcpHttp(app: FastifyInstance, db: Db, cfg: Config) {
  const handler = async (req: FastifyRequest, reply: FastifyReply) => {
    const auth = req.headers.authorization;
    const token = auth?.startsWith('Bearer ') ? auth.slice(7).trim() : undefined;
    const t = verifyToken(db, token);
    if (!t) return reply.code(401).header('www-authenticate', 'Bearer realm="ledger"').send({ error: 'Missing or invalid bearer token. Create one in Settings → AI connections (MCP).' });
    if (req.method !== 'POST') return reply.code(405).header('allow', 'POST').send({ error: 'This server is stateless; use POST.' });
    const server = createMcpServer({ db, cfg, client: t.name }, t.scope);
    const transport = new StreamableHTTPServerTransport({ sessionIdGenerator: undefined, enableJsonResponse: true });
    reply.hijack();
    reply.raw.on('close', () => {
      void transport.close();
      void server.close();
    });
    await server.connect(transport);
    await transport.handleRequest(req.raw, reply.raw, req.body);
  };
  app.route({ method: ['GET', 'POST', 'DELETE'], url: '/mcp', handler });
}
