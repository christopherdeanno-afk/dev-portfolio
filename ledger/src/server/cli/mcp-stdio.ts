// MCP over stdio, for local clients (ChatGPT desktop/Codex, OpenAI tunnel-client, Claude, …).
// Usage: node src/server/cli/mcp-stdio.ts            (read + write)
//        LEDGER_MCP_SCOPE=read node src/server/cli/mcp-stdio.ts
// Runs alongside the web server safely (SQLite WAL). stdout carries protocol only.
console.log = console.error;
const { StdioServerTransport } = await import('@modelcontextprotocol/sdk/server/stdio.js');
const { loadConfig } = await import('../config.ts');
const { openDb } = await import('../db/connection.ts');
const { preMigrationBackup } = await import('../backup/backup.ts');
const { createMcpServer } = await import('../mcp/server.ts');

const cfg = loadConfig();
const db = openDb(cfg.dbFile, { beforeMigrate: preMigrationBackup(cfg) });
const scope = process.env.LEDGER_MCP_SCOPE === 'read' ? 'read' : 'write';
const server = createMcpServer({ db, cfg, client: process.env.LEDGER_MCP_CLIENT ?? 'stdio' }, scope);
await server.connect(new StdioServerTransport());
const close = () => { db.close(); process.exit(0); };
process.stdin.on('end', close);
process.on('SIGTERM', close);
process.on('SIGINT', close);
