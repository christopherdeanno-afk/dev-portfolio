import type OpenAI from 'openai';
import type { ResponseInputItem, Tool, ResponseStreamEvent } from 'openai/resources/responses/responses';
import { z } from 'zod';
import { clampEffort } from './models.js';
import type { Logger } from 'pino';
import type { InvestigationStep, Message, SourceRef } from '@inkwell/shared';
import type { Config } from '../config/config.js';
import type { SearchHit } from '../retrieval/search.js';
import type { ToolContext, ToolRegistry } from './tools/registry.js';

export type AgentEvent =
  | { type: 'text.delta'; delta: string }
  | { type: 'reasoning.delta'; delta: string }
  | { type: 'tool.started'; callId: string; name: string; label: string }
  | { type: 'tool.finished'; callId: string; name: string; ok: boolean; summary: string; durationMs: number }
  | { type: 'proposal'; proposalId: string; path: string; applied: boolean }
  | { type: 'sources'; sources: SourceRef[] }
  | { type: 'status'; text: string }
  | { type: 'done'; message: Message }
  | { type: 'error'; message: string; retryable: boolean };

export interface AgentRunOptions {
  client: OpenAI;
  config: Config['ai'];
  registry: ToolRegistry;
  toolContext: ToolContext;
  instructions: string;
  /** Replayed conversation (already windowed) */
  history: ResponseInputItem[];
  userMessage: string;
  seedSources: SearchHit[];
  model?: string | undefined;
  effort?: Config['ai']['reasoningEffort'] | 'none' | undefined;
  signal: AbortSignal;
  log: Logger;
  emit: (ev: AgentEvent) => void;
}

const MAX_TOOL_RESULT_CHARS = 120_000;

function toolsForOpenAI(registry: ToolRegistry): Tool[] {
  return registry.list().map((t) => ({
    type: 'function' as const,
    name: t.name,
    description: t.description,
    parameters: z.toJSONSchema(t.input, { target: 'draft-2020-12', io: 'input', unrepresentable: 'any' }) as Record<string, unknown>,
    strict: false,
  }));
}

function summarizeToolResult(name: string, args: Record<string, unknown>, result: unknown, ok: boolean): string {
  if (!ok) return `${name} failed: ${(result as { message?: string })?.message ?? 'error'}`;
  const r = result as Record<string, unknown>;
  switch (name) {
    case 'search': {
      const hits = (r['hits'] as unknown[] | undefined)?.length ?? 0;
      return `"${String(args['query']).slice(0, 60)}"${(args['scope'] as { conversations?: unknown } | undefined)?.conversations ? ' (conversations)' : ''} → ${hits} passages`;
    }
    case 'read_document':
      return `${(r['title'] as string) ?? args['ref']}${r['scene'] ? ` scene ${r['scene']}` : ''} (${(r['wordCount'] as number) ?? '?'} words)`;
    case 'read_conversation':
      return `${((r['conversation'] as { title?: string })?.title ?? '') as string} messages ${(r['range'] as { from: number; to: number })?.from}–${(r['range'] as { from: number; to: number })?.to}`;
    case 'get_entity':
    case 'get_character_evidence':
    case 'get_mentions':
      return `${((r['entity'] as { name?: string })?.name ?? args['nameOrId'] ?? args['name']) as string}`;
    case 'propose_edit':
      return r['applied'] ? `applied change to ${r['path']}` : `proposal ${r['proposalId']} for ${r['path']}`;
    case 'record_decision':
      return `${args['status']}: ${args['title']}`;
    default:
      return Object.keys(args).length ? JSON.stringify(args).slice(0, 100) : 'ok';
  }
}

function sourcesFromResult(name: string, result: unknown): SourceRef[] {
  const out: SourceRef[] = [];
  const r = result as Record<string, unknown>;
  const push = (h: Record<string, unknown>) => {
    if (!h || typeof h !== 'object') return;
    const src: SourceRef = { kind: h['messageId'] ? 'conversation' : 'document' };
    if (typeof h['path'] === 'string') src.path = h['path'];
    if (typeof h['docId'] === 'string') src.id = h['docId'];
    else if (typeof h['id'] === 'string') src.id = h['id'];
    if (typeof h['title'] === 'string') src.title = h['title'];
    if (typeof h['headingPath'] === 'string' && h['headingPath'] !== h['title']) src.headingPath = h['headingPath'];
    if (typeof h['revision'] === 'string') src.revision = h['revision'];
    if (typeof h['tier'] === 'string') src.tier = h['tier'];
    if (typeof h['messageId'] === 'string') src.messageId = h['messageId'];
    if (Array.isArray(h['charRange'])) src.charRange = h['charRange'] as [number, number];
    out.push(src);
  };
  if (name === 'search' || name === 'get_character_evidence') for (const h of ((r['hits'] ?? r['passages']) as Record<string, unknown>[]) ?? []) push(h);
  else if (name === 'read_document') push(r);
  else if (name === 'get_entity') push({ ...(r['entity'] as Record<string, unknown>), title: (r['entity'] as { name?: string })?.name });
  else if (name === 'read_conversation') {
    const c = r['conversation'] as Record<string, unknown>;
    if (c) out.push({ kind: 'conversation', id: c['id'] as string, title: c['title'] as string, path: c['path'] as string, tier: 'conversation' });
  } else if (name === 'get_mentions') for (const d of (r['documents'] as { passages: Record<string, unknown>[] }[]) ?? []) for (const p of d.passages.slice(0, 2)) push(p);
  return out;
}

function dedupeSources(list: SourceRef[]): SourceRef[] {
  const seen = new Set<string>();
  const out: SourceRef[] = [];
  for (const s of list) {
    const k = `${s.kind}|${s.path ?? s.id}|${s.messageId ?? ''}|${s.headingPath ?? ''}`;
    if (seen.has(k)) continue;
    seen.add(k);
    out.push(s);
  }
  return out.slice(0, 40);
}

/**
 * One conversational turn: stream the model, run tool calls locally, feed
 * results back (manual item replay, store:false), repeat until the model
 * answers or a budget is exhausted. Emits UI events; returns the assistant
 * message ready to append to the transcript.
 */
export async function runAgentTurn(o: AgentRunOptions): Promise<Message> {
  const started = Date.now();
  const model = o.model ?? o.config.models.primary;
  // non-reasoning models (4.1, 4o, *-chat-latest) reject the reasoning parameter; others accept only some efforts
  const effort = clampEffort(model, o.effort ?? o.config.reasoningEffort) ?? 'none';
  const tools = toolsForOpenAI(o.registry);
  const input: ResponseInputItem[] = [...o.history, { role: 'user', content: o.userMessage }];
  const investigation: InvestigationStep[] = [];
  const sources: SourceRef[] = o.seedSources.slice(0, 6).map((h) => ({ kind: h.messageId ? 'conversation' : 'document', path: h.path, id: h.docId, title: h.title, tier: h.tier, revision: h.revision, ...(h.messageId ? { messageId: h.messageId } : {}), ...(h.headingPath && h.headingPath !== h.title ? { headingPath: h.headingPath } : {}) }));
  let text = '';
  let responseId: string | undefined;
  let usage = { input: 0, output: 0, reasoning: 0 };
  let steps = 0;
  const proposals: string[] = [];

  for (;;) {
    if (o.signal.aborted) throw new Error('cancelled');
    const overBudget = steps >= o.config.investigation.maxSteps || Date.now() - started > o.config.investigation.maxSeconds * 1000;
    const stream = o.client.responses.stream(
      {
        model,
        instructions: overBudget ? o.instructions + '\n\nBUDGET EXHAUSTED: answer now with what you have; say what you could not verify. Do not call more tools.' : o.instructions,
        input,
        tools: overBudget ? [] : tools,
        tool_choice: overBudget ? 'none' : 'auto',
        parallel_tool_calls: true,
        store: false,
        ...(effort !== 'none' ? { reasoning: { effort: effort as NonNullable<OpenAI.Reasoning['effort']>, summary: 'auto' as const }, include: ['reasoning.encrypted_content'] } : {}),
      },
      { signal: o.signal },
    );

    const calls: { callId: string; name: string; args: string }[] = [];
    let turnText = '';
    for await (const ev of stream as AsyncIterable<ResponseStreamEvent>) {
      switch (ev.type) {
        case 'response.output_text.delta':
          turnText += ev.delta;
          o.emit({ type: 'text.delta', delta: ev.delta });
          break;
        case 'response.reasoning_summary_text.delta':
          o.emit({ type: 'reasoning.delta', delta: ev.delta });
          break;
        case 'response.output_item.added':
          if (ev.item.type === 'function_call') o.emit({ type: 'tool.started', callId: ev.item.call_id, name: ev.item.name, label: `${ev.item.name.replace(/_/g, ' ')}…` });
          break;
        case 'response.completed': {
          responseId = ev.response.id;
          const u = ev.response.usage;
          if (u) usage = { input: usage.input + u.input_tokens, output: usage.output + u.output_tokens, reasoning: usage.reasoning + (u.output_tokens_details?.reasoning_tokens ?? 0) };
          for (const item of ev.response.output) {
            input.push(item as ResponseInputItem);
            if (item.type === 'function_call') calls.push({ callId: item.call_id, name: item.name, args: item.arguments });
          }
          break;
        }
        case 'error':
          throw new Error(ev.message ?? 'stream error');
        default:
          break;
      }
    }
    text += turnText;

    if (!calls.length) break;
    steps += calls.length;

    // run tool calls (parallel where independent — all local, so simply concurrent)
    const results = await Promise.all(
      calls.map(async (c) => {
        const args = safeJson(c.args);
        const r = await o.registry.invoke(c.name, args, { ...o.toolContext, progress: (l) => o.emit({ type: 'status', text: l }) });
        const summary = summarizeToolResult(c.name, args, r.ok ? r.result : r.error, r.ok);
        investigation.push({ tool: c.name, summary });
        o.emit({ type: 'tool.finished', callId: c.callId, name: c.name, ok: r.ok, summary, durationMs: r.durationMs });
        if (r.ok) {
          for (const s of sourcesFromResult(c.name, r.result)) sources.push(s);
          const res = r.result as Record<string, unknown> | undefined;
          if (c.name === 'propose_edit' && res?.['proposalId']) {
            proposals.push(res['proposalId'] as string);
            o.emit({ type: 'proposal', proposalId: res['proposalId'] as string, path: res['path'] as string, applied: !!res['applied'] });
          }
        }
        let output = JSON.stringify(r.ok ? r.result : { error: r.error });
        if (output.length > MAX_TOOL_RESULT_CHARS) output = output.slice(0, MAX_TOOL_RESULT_CHARS) + '…"[truncated: request a narrower range]"}';
        return { callId: c.callId, output };
      }),
    );
    for (const r of results) input.push({ type: 'function_call_output', call_id: r.callId, output: r.output });
  }

  const message: Message = {
    role: 'assistant',
    meta: {
      id: '',
      ts: new Date().toISOString(),
      model,
      effort: String(effort),
      ...(responseId ? { responseId } : {}),
      usage,
      ...(proposals[0] ? { proposal: proposals[0] } : {}),
    },
    text: text.trim(),
  };
  const ded = dedupeSources(sources);
  if (ded.length) message.sources = ded;
  if (investigation.length) message.investigation = investigation;
  o.emit({ type: 'sources', sources: ded });
  return message;
}

function safeJson(s: string): Record<string, unknown> {
  try {
    const v = JSON.parse(s || '{}');
    return v && typeof v === 'object' ? (v as Record<string, unknown>) : {};
  } catch {
    return {};
  }
}

/** Convert transcript messages to Responses input items (windowed by the caller). */
export function transcriptToInput(messages: Message[]): ResponseInputItem[] {
  const out: ResponseInputItem[] = [];
  for (const m of messages) {
    if (m.role === 'system') {
      out.push({ role: 'developer', content: `[Inkwell event] ${m.text}` });
      continue;
    }
    let content = m.text;
    if (m.role === 'assistant' && m.investigation?.length) content += `\n\n[Earlier investigation: ${m.investigation.map((s) => `${s.tool} ${s.summary}`).join('; ')}]`;
    out.push({ role: m.role, content });
  }
  return out;
}
