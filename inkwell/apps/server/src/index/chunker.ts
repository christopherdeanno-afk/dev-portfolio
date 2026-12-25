import { encode } from 'gpt-tokenizer';

export interface Chunk {
  ord: number;
  sceneIndex: number;
  headingPath: string;
  kind: 'prose' | 'dialogue-heavy' | 'facts' | 'meta' | 'message';
  charStart: number;
  charEnd: number;
  text: string;
  tokenCount: number;
}

export interface ChunkOptions {
  /** target tokens per chunk */
  target?: number;
  /** hard maximum before a paragraph is split by sentences */
  max?: number;
  /** overlap: repeat the last paragraph of the previous chunk */
  overlap?: boolean;
  /** document title for heading paths */
  title?: string;
  /** chapters: split on scene breaks and label "scene N" */
  scenes?: boolean;
}

const SCENE_BREAK_RE = /^(?:\*\s*){3,}$|^(?:-\s*){3,}$|^(?:_\s*){3,}$|^(?:#\s*){3,}$/;
const HEADING_RE = /^(#{1,6})\s+(.+?)\s*#*\s*$/;

export function tokenCount(text: string): number {
  try {
    return encode(text).length;
  } catch {
    return Math.ceil(text.length / 4);
  }
}

interface Block {
  text: string;
  start: number;
  end: number;
  heading?: { level: number; text: string };
  sceneBreak?: boolean;
}

/** Split Markdown body into paragraph-level blocks with absolute offsets. */
function blocks(body: string): Block[] {
  const out: Block[] = [];
  const lines = body.split('\n');
  let pos = 0;
  let cur: { start: number; lines: string[] } | null = null;
  let fence: string | null = null;
  const flush = (end: number) => {
    if (cur && cur.lines.join('\n').trim()) out.push({ text: cur.lines.join('\n'), start: cur.start, end });
    cur = null;
  };
  for (const line of lines) {
    const lineStart = pos;
    pos += line.length + 1;
    const f = /^(`{3,}|~{3,})/.exec(line);
    if (f) {
      if (!fence) fence = f[1]!;
      else if (line.startsWith(fence)) fence = null;
    }
    if (!fence) {
      const h = HEADING_RE.exec(line);
      if (h) {
        flush(lineStart - 1);
        out.push({ text: line, start: lineStart, end: lineStart + line.length, heading: { level: h[1]!.length, text: h[2]! } });
        continue;
      }
      if (SCENE_BREAK_RE.test(line.trim()) && line.trim()) {
        flush(lineStart - 1);
        out.push({ text: line, start: lineStart, end: lineStart + line.length, sceneBreak: true });
        continue;
      }
      if (line.trim() === '') {
        flush(lineStart - 1);
        continue;
      }
    }
    if (!cur) cur = { start: lineStart, lines: [] };
    cur.lines.push(line);
  }
  flush(body.length);
  return out;
}

function dialogueRatio(text: string): number {
  const lines = text.split('\n').filter((l) => l.trim());
  if (!lines.length) return 0;
  const quoted = lines.filter((l) => /[“"]/.test(l)).length;
  return quoted / lines.length;
}

function splitSentences(text: string): string[] {
  return text.match(/[^.!?…]+[.!?…]+["”’)]*\s*|[^.!?…]+$/g)?.map((s) => s) ?? [text];
}

/**
 * Structural chunker: headings and scene breaks define boundaries; paragraphs
 * are packed to ~`target` tokens with one-paragraph overlap. Offsets are into
 * the body string passed in (callers add the front-matter offset).
 */
export function chunkMarkdown(body: string, opts: ChunkOptions = {}): Chunk[] {
  const target = opts.target ?? 500;
  const max = opts.max ?? 800;
  const overlap = opts.overlap ?? true;
  const chunks: Chunk[] = [];
  const bl = blocks(body);

  let scene = 0;
  let headingStack: string[] = opts.title ? [opts.title] : [];
  let headingLevels: number[] = opts.title ? [0] : [];
  let buf: Block[] = [];
  let bufTokens = 0;

  const headingPath = () => {
    const parts = [...headingStack];
    if (opts.scenes && scene > 0) parts.push(`scene ${scene + 1}`);
    return parts.join(' › ');
  };
  const emit = (keepOverlap = overlap) => {
    if (!buf.length) return;
    const text = buf.map((b) => b.text).join('\n\n');
    const ratio = dialogueRatio(text);
    chunks.push({
      ord: chunks.length,
      sceneIndex: scene,
      headingPath: headingPath(),
      kind: ratio > 0.4 ? 'dialogue-heavy' : 'prose',
      charStart: buf[0]!.start,
      charEnd: buf[buf.length - 1]!.end,
      text,
      tokenCount: bufTokens,
    });
    if (keepOverlap && buf.length > 1) {
      const last = buf[buf.length - 1]!;
      buf = [last];
      bufTokens = tokenCount(last.text);
    } else {
      buf = [];
      bufTokens = 0;
    }
  };
  // no overlap across structural boundaries (headings, scene breaks)
  const hardFlush = () => emit(false);

  for (const b of bl) {
    if (b.heading) {
      hardFlush();
      while (headingLevels.length && headingLevels[headingLevels.length - 1]! >= b.heading.level) {
        headingLevels.pop();
        headingStack.pop();
      }
      headingStack.push(b.heading.text);
      headingLevels.push(b.heading.level);
      continue;
    }
    if (b.sceneBreak) {
      hardFlush();
      if (opts.scenes) scene++;
      continue;
    }
    const t = tokenCount(b.text);
    if (t > max) {
      // giant paragraph: split by sentences into sub-blocks
      hardFlush();
      let acc = '';
      let accStart = b.start;
      let offset = b.start;
      for (const s of splitSentences(b.text)) {
        if (tokenCount(acc + s) > target && acc) {
          buf.push({ text: acc.trimEnd(), start: accStart, end: offset });
          bufTokens = tokenCount(acc);
          hardFlush();
          acc = '';
          accStart = offset;
        }
        acc += s;
        offset += s.length;
      }
      if (acc.trim()) {
        buf.push({ text: acc.trimEnd(), start: accStart, end: b.end });
        bufTokens = tokenCount(acc);
      }
      continue;
    }
    if (bufTokens + t > target && buf.length) emit();
    buf.push(b);
    bufTokens += t;
  }
  hardFlush();
  return chunks;
}

/** Bullet lines under a `## Facts` heading become discrete facts. */
export function extractFacts(body: string): { text: string; charStart: number; charEnd: number }[] {
  const out: { text: string; charStart: number; charEnd: number }[] = [];
  const lines = body.split('\n');
  let pos = 0;
  let inFacts = false;
  for (const line of lines) {
    const start = pos;
    pos += line.length + 1;
    const h = HEADING_RE.exec(line);
    if (h) {
      inFacts = /^facts?\b/i.test(h[2]!);
      continue;
    }
    if (!inFacts) continue;
    const m = /^\s*[-*+]\s+(.+)$/.exec(line);
    if (m) out.push({ text: m[1]!.trim(), charStart: start, charEnd: start + line.length });
  }
  return out;
}
