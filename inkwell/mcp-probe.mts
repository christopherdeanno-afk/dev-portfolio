import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StreamableHTTPClientTransport } from '@modelcontextprotocol/sdk/client/streamableHttp.js';
// Point at your MCP endpoint: http://127.0.0.1:4748/mcp/<token> locally,
// or https://<your-host>.ts.net/mcp/<token> via Tailscale Funnel.
const url = new URL(process.env.INKWELL_MCP_URL ?? 'http://127.0.0.1:4748/mcp/<token>');
const c = new Client({ name: 'probe', version: '1' });
await c.connect(new StreamableHTTPClientTransport(url));
const tools = await c.listTools();
console.log('connected, tools:', tools.tools.length);
await c.close();
