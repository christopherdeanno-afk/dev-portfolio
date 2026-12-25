import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import pino from 'pino';
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StreamableHTTPClientTransport } from '@modelcontextprotocol/sdk/client/streamableHttp.js';
import { ConfigSchema } from '../config/config.js';
import { ProjectModel } from '../model/project.js';
import { AppState } from '../http/state.js';
import { rotateMcpToken } from './server.js';

const log = pino({ level: 'error' });
let tmp: string;
let state: AppState;
let token: string;
const PORT = 47480 + Math.floor(Math.random() * 100);

beforeEach(async () => {
  tmp = await fs.mkdtemp(path.join(os.tmpdir(), 'inkwell-mcp-'));
  process.env['INKWELL_HOME'] = path.join(tmp, 'xdg');
  delete process.env['OPENAI_API_KEY'];
  const rootA = path.join(tmp, 'A');
  const rootB = path.join(tmp, 'B');
  const a = await ProjectModel.create(rootA, { title: 'Project A' });
  const msA = (await a.scan()).books[0]!.manuscripts[0]!.path;
  await a.createChapter(msA, { title: 'Alpha', number: 1, body: 'The zephyr carrier Ostrakon docked at Titania.\n' });
  const b = await ProjectModel.create(rootB, { title: 'Project B' });
  const msB = (await b.scan()).books[0]!.manuscripts[0]!.path;
  await b.createChapter(msB, { title: 'Beta', number: 1, body: 'The dragon Vermithrax burned the village of Ossory.\n' });

  token = await rotateMcpToken();
  const config = ConfigSchema.parse({ mcp: { enabled: true, port: PORT } });
  state = new AppState(config, log);
  await state.init();
  await state.openProject(rootA);
});
afterEach(async () => {
  await state.closeProject();
  await state.mcp.stop();
  delete process.env['INKWELL_HOME'];
  await fs.rm(tmp, { recursive: true, force: true });
});

async function connect(bearer: string) {
  const client = new Client({ name: 'test', version: '0' });
  const transport = new StreamableHTTPClientTransport(new URL(`http://127.0.0.1:${PORT}/mcp`), { requestInit: { headers: { Authorization: `Bearer ${bearer}` } } });
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  await client.connect(transport as any);
  return client;
}

describe('MCP server', () => {
  it('rejects missing/wrong tokens', async () => {
    await expect(connect('nope')).rejects.toBeTruthy();
    const res = await fetch(`http://127.0.0.1:${PORT}/mcp`, { method: 'POST', headers: { 'content-type': 'application/json', accept: 'application/json, text/event-stream' }, body: '{}' });
    expect(res.status).toBe(401);
    expect(res.headers.get('www-authenticate')).toContain('Bearer');
  });

  it('accepts the token as a path segment (secret URL) and rejects a wrong one', async () => {
    const ok = await fetch(`http://127.0.0.1:${PORT}/mcp/${token}`, { method: 'POST', headers: { 'content-type': 'application/json', accept: 'application/json, text/event-stream' }, body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'initialize', params: { protocolVersion: '2025-06-18', capabilities: {}, clientInfo: { name: 'path-token', version: '0' } } }) });
    expect(ok.status).toBe(200);
    const bad = await fetch(`http://127.0.0.1:${PORT}/mcp/not-the-token`, { method: 'POST', headers: { 'content-type': 'application/json', accept: 'application/json, text/event-stream' }, body: '{}' });
    expect(bad.status).toBe(401);
  });

  it('lists registry tools plus search/fetch with annotations, and only sees the ACTIVE project', async () => {
    const client = await connect(token);
    try {
      const { tools } = await client.listTools();
      const names = tools.map((t) => t.name);
      expect(names).toEqual(expect.arrayContaining(['search', 'fetch', 'search_project', 'read_document', 'list_structure', 'get_entity', 'propose_edit', 'create_inbox_item', 'record_decision']));
      expect(tools.find((t) => t.name === 'read_document')!.annotations?.readOnlyHint).toBe(true);
      expect(tools.find((t) => t.name === 'propose_edit')!.annotations?.readOnlyHint).toBe(false);

      const s = await client.callTool({ name: 'search', arguments: { query: 'Ostrakon carrier' } });
      const sc = s.structuredContent as { results: { id: string; title: string; url: string }[] };
      expect(sc.results.length).toBeGreaterThan(0);
      expect(sc.results[0]!.url).toMatch(/^inkwell:\/\/prj_/);

      // Project B's content must be invisible
      const iso = await client.callTool({ name: 'search', arguments: { query: 'Vermithrax dragon Ossory' } });
      const isoRes = (iso.structuredContent as { results: { title: string }[] }).results;
      expect(isoRes.every((r) => !/beta/i.test(r.title))).toBe(true);
      const struct = await client.callTool({ name: 'list_structure', arguments: {} });
      expect(JSON.stringify(struct.structuredContent)).not.toContain('Beta');
      expect(JSON.stringify(struct.structuredContent)).toContain('Alpha');
    } finally {
      await client.close();
    }
  });

  it('writes from MCP go through proposals for the manuscript and directly to the inbox', async () => {
    const client = await connect(token);
    try {
      const struct = await client.callTool({ name: 'list_structure', arguments: {} });
      const ch = (struct.structuredContent as { books: { manuscripts: { chapters: { id: string; path: string }[] }[] }[] }).books[0]!.manuscripts[0]!.chapters[0]!;
      const doc = await client.callTool({ name: 'read_document', arguments: { ref: ch.id } });
      const rev = (doc.structuredContent as { revision: string }).revision;
      const prop = await client.callTool({ name: 'propose_edit', arguments: { ref: ch.id, baseRevision: rev, edits: [{ find: 'docked at Titania', replace: 'moored at Titania' }], rationale: 'word choice' } });
      const pr = prop.structuredContent as { applied: boolean; proposalId: string };
      expect(pr.applied).toBe(false);
      expect(pr.proposalId).toMatch(/^prop_/);
      // manuscript untouched
      const after = await state.requireProject().fs.readText(ch.path);
      expect(after.text).toContain('docked at Titania');

      const inbox = await client.callTool({ name: 'create_inbox_item', arguments: { title: 'Road idea', body: 'What if the carrier has a stowaway?' } });
      const ib = inbox.structuredContent as { path: string };
      expect(ib.path).toMatch(/^scratchpad\/inbox\//);
      const t = await state.requireProject().fs.readText(ib.path);
      expect(t.text).toContain('via: chatgpt-mcp');
      const log1 = await state.requireProject().history.log(ib.path);
      expect(log1[0]!.actor).toBe('ai');

      // errors are structured and path-free
      const bad = await client.callTool({ name: 'read_document', arguments: { ref: '../../etc/passwd' } });
      expect(bad.isError).toBe(true);
      expect(JSON.stringify(bad.structuredContent)).not.toContain('/home/');
    } finally {
      await client.close();
    }
  });

  it('reports NO_PROJECT when nothing is open', async () => {
    await state.closeProject();
    const client = await connect(token);
    try {
      const r = await client.callTool({ name: 'list_structure', arguments: {} });
      expect(r.isError).toBe(true);
      expect((r.structuredContent as { error: string }).error).toBe('NO_PROJECT');
    } finally {
      await client.close();
    }
  });
});
