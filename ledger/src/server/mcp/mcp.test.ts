import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { InMemoryTransport } from '@modelcontextprotocol/sdk/inMemory.js';
import { openDb, type Db } from '../db/connection.ts';
import { loadConfig, type Config } from '../config.ts';
import { updateSettings } from '../settings.ts';
import { importFoods, type FdcFood } from '../nutrition/usda.ts';
import { createMcpServer, createToken } from './server.ts';
import { buildApp } from '../app.ts';
import { TOOLS } from './tools.ts';

const nut = (id: number, amount: number) => ({ nutrient: { id, name: String(id), unitName: id === 1008 ? 'kcal' : 'g' }, amount });
const FOODS: FdcFood[] = [
  { fdcId: 10, description: 'Butter, salted', foodNutrients: [nut(1008, 717), nut(1003, 0.85), nut(1004, 81.1), nut(1005, 0.06)], foodPortions: [{ value: 1, measureUnit: { name: 'undetermined' }, modifier: 'tbsp', gramWeight: 14.2 }] },
  { fdcId: 11, description: 'Egg, whole, raw, fresh', foodNutrients: [nut(1008, 143), nut(1003, 12.6), nut(1004, 9.5), nut(1005, 0.7)], foodPortions: [{ value: 1, measureUnit: { name: 'undetermined' }, modifier: 'large', gramWeight: 50 }] },
];

let dir: string, cfg: Config, db: Db;
const connect = async (scope: 'read' | 'write') => {
  const server = createMcpServer({ db, cfg, client: 'test-client' }, scope);
  const [a, b] = InMemoryTransport.createLinkedPair();
  await server.connect(a);
  const client = new Client({ name: 'test', version: '1' });
  await client.connect(b);
  return client;
};
const call = async (c: Client, name: string, args: Record<string, unknown> = {}) => {
  const r = (await c.callTool({ name, arguments: args })) as { isError?: boolean; content: { text: string }[] };
  if (r.isError) throw new Error(r.content[0]!.text);
  return JSON.parse(r.content[0]!.text);
};

beforeAll(() => {
  dir = mkdtempSync(join(tmpdir(), 'ledger-mcp-'));
  cfg = loadConfig({ LEDGER_DATA_DIR: dir } as NodeJS.ProcessEnv);
  db = openDb(cfg.dbFile);
  updateSettings(db, { 'app.timezone': 'America/Chicago' });
  importFoods(db, 'fdc_sr_legacy_2018_04', FOODS, 'b');
});
afterAll(() => {
  db.close();
  rmSync(dir, { recursive: true, force: true });
});

describe('MCP tools', () => {
  it('exposes every tool with correct hints; read scope hides writes', async () => {
    const w = await (await connect('write')).listTools();
    expect(w.tools).toHaveLength(TOOLS.length);
    expect(w.tools.find((t) => t.name === 'get_day')!.annotations?.readOnlyHint).toBe(true);
    expect(w.tools.find((t) => t.name === 'delete_record')!.annotations?.destructiveHint).toBe(true);
    const r = await (await connect('read')).listTools();
    expect(r.tools.every((t) => t.annotations?.readOnlyHint)).toBe(true);
    expect(r.tools.some((t) => t.name === 'log_weight')).toBe(false);
  });

  it('writes carry provenance, raw source text, and mcp_client in the audit log', async () => {
    const c = await connect('write');
    const w = await call(c, 'log_weight', { value: 359.6, context: 'am', user_text: 'weighed 359.6 this morning' });
    expect(w).toMatchObject({ value: 359.6, source_type: 'assistant_relayed', evidence_level: 2, certainty: 'known' });
    const raw = db.sql.prepare('SELECT text, channel FROM raw_input WHERE id = ?').get(w.raw_input_id);
    expect(raw).toEqual({ text: 'weighed 359.6 this morning', channel: 'mcp' });
    const hist = await call(c, 'get_record_history', { table: 'weight_observation', id: w.id });
    expect(hist[0].actor).toBe('mcp_client');
    const p = await call(c, 'get_progress');
    expect(p.baseline.weight_lb).toBeCloseTo(359.6, 6);
  });

  it('inferred and historical values are labelled as such', async () => {
    const c = await connect('write');
    const s = await call(c, 'log_symptom', { symptom: 'tired', severity: 6, provenance: 'assistant_inferred' });
    expect(s).toMatchObject({ symptom_type_id: 'fatigue', source_type: 'cloud_model_extraction', certainty: 'inferred' });
    const h = await call(c, 'log_weight', { value: 340, date: '2025-03-01', provenance: 'historical_recollection' });
    expect(h).toMatchObject({ source_type: 'historical_self_report', evidence_level: 5, time_precision: 'day', local_date: '2025-03-01' });
  });

  it('log_text refuses to guess an unconfirmed food, then saves after confirmation', async () => {
    const c = await connect('write');
    const r1 = await call(c, 'log_text', { text: '2 tbsp butter' });
    expect(r1.saved).toBe(false);
    expect(r1.needs_confirmation.length).toBe(1);
    const r2 = await call(c, 'submit_log', { text: r1.proposal.text, date: r1.proposal.date, actions: r1.proposal.actions });
    expect(r2.created[0].kind).toBe('meal');
    const r3 = await call(c, 'log_text', { text: '2 tbsp butter' });
    expect(r3.saved).toBe(true); // alias learned from the confirmed submission
  });

  it('meals via explicit food ids, corrections, soft delete and restore', async () => {
    const c = await connect('write');
    const [egg] = await call(c, 'search_foods', { query: 'egg' });
    const m = await call(c, 'create_meal', { slot: 'breakfast', items: [{ food_id: egg.id, quantity: 4 }] });
    expect(m.items[0].grams).toBe(200);
    const m2 = await call(c, 'update_meal_item', { item_id: m.items[0].id, quantity: 3 });
    expect(m2.items[0].grams).toBe(150);
    await call(c, 'delete_meal', { meal_id: m.id });
    expect((await call(c, 'list_meals', { from: m.local_date, to: m.local_date })).some((x: { id: string }) => x.id === m.id)).toBe(false);
    await call(c, 'restore_meal', { meal_id: m.id });
    expect((await call(c, 'list_meals', { from: m.local_date, to: m.local_date })).some((x: { id: string }) => x.id === m.id)).toBe(true);
  });

  it('ask answers deterministically; settings cannot touch device access', async () => {
    const c = await connect('write');
    expect((await call(c, 'ask', { question: 'how much have I lost?' })).handler).toBe('progress');
    await expect(call(c, 'update_settings', { settings: { 'access.lan_enabled': true } })).rejects.toThrow(/Not allowed/);
    expect((await call(c, 'update_settings', { settings: { 'profile.height_in': 72 } }))['profile.height_in']).toBe(72);
  });
});

describe('MCP over HTTP', () => {
  it('requires a bearer token, and the token scope limits tools', async () => {
    const app = buildApp(db, cfg);
    const body = { jsonrpc: '2.0', id: 1, method: 'tools/list', params: {} };
    const headers = { 'content-type': 'application/json', accept: 'application/json, text/event-stream' };
    expect((await app.inject({ method: 'POST', url: '/mcp', headers, payload: body })).statusCode).toBe(401);
    const read = createToken(db, 'chatgpt-read', 'read');
    const res = await app.inject({ method: 'POST', url: '/mcp', headers: { ...headers, authorization: `Bearer ${read.token}` }, payload: body });
    expect(res.statusCode).toBe(200);
    const tools = JSON.parse(res.body).result.tools as { name: string }[];
    expect(tools.some((t) => t.name === 'get_day')).toBe(true);
    expect(tools.some((t) => t.name === 'log_weight')).toBe(false);
    expect(db.sql.prepare('SELECT token_hash FROM api_token WHERE id = ?').get(read.id)).not.toEqual({ token_hash: read.token });
    await app.close();
  });
});
