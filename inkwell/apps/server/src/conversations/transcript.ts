import {
  ConversationFrontMatterSchema,
  MessageMetaSchema,
  type ConversationFrontMatter,
  type InvestigationStep,
  type Message,
  type MessageRole,
  type SourceRef,
} from '@inkwell/shared';
import { parseFrontMatter, serializeFrontMatter } from '../model/frontmatter.js';

export interface Transcript {
  frontMatter: ConversationFrontMatter & Record<string, unknown>;
  messages: Message[];
  /** Parse problems; the transcript is still usable. */
  warnings: string[];
}

const MSG_HEADING_RE = /^## (user|assistant|system)\b.*$/;
const MSG_META_RE = /^<!--\s*inkwell:msg\s+(\{.*\})\s*-->\s*$/;
const DETAILS_OPEN_RE = /^<details>\s*<summary>(Sources|Investigation)<\/summary>\s*$/;
const DETAILS_CLOSE = '</details>';

function fmtHumanTime(iso: string): string {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  const pad = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`;
}

/** Parse a conversation transcript file (doc 01 §5). */
export function parseTranscript(text: string): Transcript {
  const warnings: string[] = [];
  const parsed = parseFrontMatter(text);
  if (parsed.error) warnings.push(parsed.error);
  const fmResult = ConversationFrontMatterSchema.safeParse({ type: 'conversation', ...parsed.data });
  const frontMatter = (fmResult.success
    ? { ...parsed.data, ...fmResult.data }
    : { ...parsed.data, type: 'conversation', archived: false, pinned: [], excluded: [] }) as Transcript['frontMatter'];
  if (!fmResult.success) warnings.push(...fmResult.error.issues.map((i) => `front matter ${i.path.join('.')}: ${i.message}`));

  const lines = parsed.body.split('\n');
  const messages: Message[] = [];
  let cur: { role: MessageRole; metaLine?: string; body: string[] } | null = null;

  const finish = () => {
    if (!cur) return;
    let meta: Message['meta'];
    const m = cur.metaLine ? MSG_META_RE.exec(cur.metaLine) : null;
    if (m) {
      try {
        const r = MessageMetaSchema.safeParse(JSON.parse(m[1]!));
        if (r.success) meta = r.data;
        else {
          warnings.push(`message metadata invalid: ${r.error.issues[0]?.message ?? ''}`);
          meta = { id: `msg_unknown_${messages.length}`, ts: new Date(0).toISOString() };
        }
      } catch {
        warnings.push('message metadata is not valid JSON');
        meta = { id: `msg_unknown_${messages.length}`, ts: new Date(0).toISOString() };
      }
    } else {
      warnings.push(`message ${messages.length} has no metadata comment`);
      meta = { id: `msg_unknown_${messages.length}`, ts: new Date(0).toISOString() };
    }
    const { text: bodyText, sources, investigation } = extractDetails(cur.body);
    const msg: Message = { role: cur.role, meta, text: bodyText };
    if (sources.length) msg.sources = sources;
    if (investigation.length) msg.investigation = investigation;
    messages.push(msg);
    cur = null;
  };

  let fence: string | null = null;
  for (const line of lines) {
    const f = /^(`{3,}|~{3,})/.exec(line);
    if (f) {
      if (!fence) fence = f[1]!;
      else if (line.startsWith(fence)) fence = null;
    }
    const h = fence ? null : MSG_HEADING_RE.exec(line);
    if (h) {
      finish();
      cur = { role: h[1] as MessageRole, body: [] };
      continue;
    }
    if (!cur) continue; // preamble before first message is ignored
    if (!cur.metaLine && MSG_META_RE.test(line)) {
      cur.metaLine = line;
      continue;
    }
    cur.body.push(line);
  }
  finish();
  return { frontMatter, messages, warnings };
}

function extractDetails(bodyLines: string[]): { text: string; sources: SourceRef[]; investigation: InvestigationStep[] } {
  const textLines: string[] = [];
  const sources: SourceRef[] = [];
  const investigation: InvestigationStep[] = [];
  let mode: 'text' | 'Sources' | 'Investigation' = 'text';
  for (const line of bodyLines) {
    if (mode === 'text') {
      const d = DETAILS_OPEN_RE.exec(line);
      if (d) {
        mode = d[1] as 'Sources' | 'Investigation';
        continue;
      }
      textLines.push(line);
      continue;
    }
    if (line.trim() === DETAILS_CLOSE) {
      mode = 'text';
      continue;
    }
    const item = /^-\s+(.*)$/.exec(line.trim());
    if (!item) continue;
    if (mode === 'Sources') sources.push(parseSourceLine(item[1]!));
    else {
      const [tool, ...rest] = item[1]!.split(/\s+/);
      investigation.push({ tool: tool ?? '', summary: rest.join(' ') });
    }
  }
  return { text: textLines.join('\n').replace(/^\n+/, '').replace(/\n+$/, ''), sources, investigation };
}

// Source line format: `kind: label (rev abcd…) — tier` with optional `› heading` and `<!-- {json} -->`
function parseSourceLine(s: string): SourceRef {
  const json = /<!--\s*(\{.*\})\s*-->/.exec(s);
  if (json) {
    try {
      const r = JSON.parse(json[1]!);
      if (r && typeof r === 'object' && typeof r.kind === 'string') return r as SourceRef;
    } catch {
      /* fall through */
    }
  }
  const m = /^(document|conversation|revision|chapter|bible|note|research):\s*(.*)$/.exec(s);
  const kind = (m?.[1] === 'conversation' ? 'conversation' : m?.[1] === 'revision' ? 'revision' : 'document') as SourceRef['kind'];
  return { kind, title: (m?.[2] ?? s).trim() };
}

function sourceLine(src: SourceRef): string {
  const label = [src.title ?? src.path ?? src.id ?? '', src.headingPath ? `› ${src.headingPath}` : '']
    .filter(Boolean)
    .join(' ');
  const rev = src.revision ? ` (rev ${src.revision.slice(0, 7)})` : '';
  const tier = src.tier ? ` — ${src.tier}` : '';
  return `- ${src.kind}: ${label}${rev}${tier} <!-- ${JSON.stringify(src)} -->`;
}

const META_KEY_ORDER = Object.keys(MessageMetaSchema.shape);
function canonicalMeta(meta: Message['meta']): Record<string, unknown> {
  const out: Record<string, unknown> = {};
  const m = meta as Record<string, unknown>;
  for (const k of META_KEY_ORDER) if (m[k] !== undefined) out[k] = m[k];
  for (const k of Object.keys(m)) if (!(k in out) && m[k] !== undefined) out[k] = m[k];
  return out;
}

/** Serialize a transcript back to Markdown. */
export function serializeTranscript(t: Transcript): string {
  const parts: string[] = [];
  for (const m of t.messages) {
    parts.push(`## ${m.role} · ${fmtHumanTime(m.meta.ts)}`);
    parts.push(`<!-- inkwell:msg ${JSON.stringify(canonicalMeta(m.meta))} -->`);
    parts.push('');
    parts.push(m.text);
    if (m.sources?.length) {
      parts.push('');
      parts.push('<details><summary>Sources</summary>');
      parts.push('');
      for (const s of m.sources) parts.push(sourceLine(s));
      parts.push('');
      parts.push(DETAILS_CLOSE);
    }
    if (m.investigation?.length) {
      parts.push('');
      parts.push('<details><summary>Investigation</summary>');
      parts.push('');
      for (const s of m.investigation) parts.push(`- ${s.tool} ${s.summary}`);
      parts.push('');
      parts.push(DETAILS_CLOSE);
    }
    parts.push('');
  }
  return serializeFrontMatter(t.frontMatter, parts.join('\n'));
}

/** Append a message without re-serializing existing ones (cheap for long transcripts). */
export function appendMessageText(existing: string, m: Message): string {
  const one: Transcript = { frontMatter: { id: '', type: 'conversation', title: '', archived: false, pinned: [], excluded: [] }, messages: [m], warnings: [] };
  const serialized = serializeTranscript(one);
  const body = serialized.slice(serialized.indexOf('\n---\n') + 5).replace(/^\n+/, '');
  const sep = existing.endsWith('\n\n') ? '' : existing.endsWith('\n') ? '\n' : '\n\n';
  return existing + sep + body;
}
