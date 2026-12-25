import { z } from 'zod';
import type { ProjectContext } from '../../project/context.js';
import type { IndexService } from '../../index/service.js';

/** Where a tool call came from; affects write policy and provenance. */
export type ToolClient = 'inkwell' | 'chatgpt-mcp';

export interface EditorState {
  path: string;
  revision: string;
  cursorLine: number;
  cursorOffset: number;
  selection?: { from: number; to: number; text: string } | undefined;
  around?: string | undefined;
}

export interface ToolContext {
  ctx: ProjectContext;
  index: IndexService;
  client: ToolClient;
  conversationId?: string | undefined;
  messageId?: string | undefined;
  editor?: EditorState | undefined;
  /** Conversation-level write mode override */
  writeMode: 'propose' | { direct: string[] };
  /** External CLI tools (pandoc etc.) — present when running inside the app server */
  extTools?: import('../../tools/adapters.js').ToolRegistry;
  /** Progress label for the UI ("Searching conversations for …") */
  progress?: (label: string) => void;
}

export interface ToolAnnotations {
  readOnlyHint: boolean;
  destructiveHint?: boolean;
  idempotentHint?: boolean;
  openWorldHint?: boolean;
}

export interface ToolDef<I extends z.ZodTypeAny = z.ZodTypeAny, O = unknown> {
  name: string;
  /** Written for a model: what it does, when to use it, what it returns. */
  description: string;
  input: I;
  annotations: ToolAnnotations;
  /** Expose over MCP (default true). Editor-state-only tools set false. */
  mcp?: boolean;
  /** Short human label for progress UI, may reference args. */
  progressLabel?: (args: z.infer<I>) => string;
  handler: (tc: ToolContext, args: z.infer<I>) => Promise<O>;
}

export class ToolError extends Error {
  constructor(
    readonly code: string,
    message: string,
    readonly hint?: string,
  ) {
    super(message);
  }
}

export interface ToolResult {
  ok: boolean;
  result?: unknown;
  error?: { code: string; message: string; hint?: string };
  durationMs: number;
}

/**
 * Single source of truth for AI-callable operations. The OpenAI agent and the
 * MCP server are both thin adapters over this.
 */
export class ToolRegistry {
  private tools = new Map<string, ToolDef>();

  register<I extends z.ZodTypeAny, O>(def: ToolDef<I, O>): this {
    if (this.tools.has(def.name)) throw new Error(`duplicate tool ${def.name}`);
    this.tools.set(def.name, def as unknown as ToolDef);
    return this;
  }

  get(name: string): ToolDef | undefined {
    return this.tools.get(name);
  }

  list(opts: { mcp?: boolean; readOnly?: boolean } = {}): ToolDef[] {
    return [...this.tools.values()].filter((t) => (opts.mcp ? t.mcp !== false : true) && (opts.readOnly ? t.annotations.readOnlyHint : true));
  }

  /** Validate + run. Never throws; errors are returned so the model can recover. */
  async invoke(name: string, rawArgs: unknown, tc: ToolContext): Promise<ToolResult> {
    const started = Date.now();
    const def = this.tools.get(name);
    if (!def) return { ok: false, error: { code: 'UNKNOWN_TOOL', message: `No tool named ${name}` }, durationMs: 0 };
    const parsed = def.input.safeParse(rawArgs ?? {});
    if (!parsed.success) {
      const issues = parsed.error.issues.map((i) => `${i.path.join('.') || '(root)'}: ${i.message}`).join('; ');
      return { ok: false, error: { code: 'INVALID_ARGS', message: `Invalid arguments: ${issues}`, hint: 'Check the tool schema and retry.' }, durationMs: Date.now() - started };
    }
    try {
      try {
        tc.progress?.(def.progressLabel?.(parsed.data) ?? humanLabel(name));
      } catch {
        tc.progress?.(humanLabel(name));
      }
      const result = await def.handler(tc, parsed.data);
      return { ok: true, result, durationMs: Date.now() - started };
    } catch (err) {
      if (err instanceof ToolError) return { ok: false, error: { code: err.code, message: err.message, ...(err.hint ? { hint: err.hint } : {}) }, durationMs: Date.now() - started };
      const e = err as { code?: string; message?: string };
      const code = e.code === 'REVISION_CONFLICT' ? 'REVISION_CONFLICT' : e.code === 'PATH_VIOLATION' ? 'PATH_VIOLATION' : e.code === 'NOT_FOUND' ? 'NOT_FOUND' : 'TOOL_FAILED';
      const hint = code === 'REVISION_CONFLICT' ? 'The document changed since you read it. Call read_document again and rebase your edit.' : code === 'NOT_FOUND' ? 'Use search or list_structure to find the right path or id.' : undefined;
      return { ok: false, error: { code, message: sanitize(e.message ?? 'Tool failed'), ...(hint ? { hint } : {}) }, durationMs: Date.now() - started };
    }
  }
}

function humanLabel(name: string): string {
  return name.replace(/_/g, ' ').replace(/^\w/, (c) => c.toUpperCase()) + '…';
}

/** Strip absolute filesystem paths from messages before they leave the process. */
function sanitize(msg: string): string {
  return msg.replace(/\/home\/[^\s"']+/g, '<project>').replace(/\/(?:tmp|var|etc|usr)\/[^\s"']+/g, '<path>');
}

export { z };
