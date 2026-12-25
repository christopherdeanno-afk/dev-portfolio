import YAML from 'yaml';

export interface ParsedDocument {
  /** Raw front matter as parsed (unknown keys preserved). Empty object when absent. */
  data: Record<string, unknown>;
  /** Body text after the front matter block (leading newline stripped). */
  body: string;
  hasFrontMatter: boolean;
  /** Any YAML parse error; the document is still usable via `body`. */
  error?: string;
}

const FM_OPEN = /^---[ \t]*\r?\n/;

/**
 * Parse `---\nyaml\n---\n` front matter. Tolerant: malformed YAML yields
 * `error` and treats the whole text as body so the author never loses access.
 */
export function parseFrontMatter(text: string): ParsedDocument {
  const bom = text.charCodeAt(0) === 0xfeff ? 1 : 0;
  const src = bom ? text.slice(1) : text;
  if (!FM_OPEN.test(src)) return { data: {}, body: src, hasFrontMatter: false };
  const start = src.indexOf('\n') + 1;
  const closeRe = /^---[ \t]*(?:\r?\n|$)/m;
  const rest = src.slice(start);
  const m = closeRe.exec(rest);
  if (!m) return { data: {}, body: src, hasFrontMatter: false, error: 'Unterminated front matter' };
  const yamlText = rest.slice(0, m.index);
  const body = rest.slice(m.index + m[0].length).replace(/^\r?\n/, '');
  try {
    const parsed = YAML.parse(yamlText);
    if (parsed !== null && (typeof parsed !== 'object' || Array.isArray(parsed))) {
      return { data: {}, body: src, hasFrontMatter: false, error: 'Front matter must be a mapping' };
    }
    return { data: (parsed ?? {}) as Record<string, unknown>, body, hasFrontMatter: true };
  } catch (err) {
    return { data: {}, body: src, hasFrontMatter: false, error: `Invalid front matter: ${(err as Error).message}` };
  }
}

/** Serialize with stable key ordering: id, type, title first, then the rest in given order. */
export function serializeFrontMatter(data: Record<string, unknown>, body: string): string {
  const ordered: Record<string, unknown> = {};
  for (const k of ['id', 'type', 'title', 'name']) if (k in data) ordered[k] = data[k];
  for (const [k, v] of Object.entries(data)) if (!(k in ordered) && v !== undefined) ordered[k] = v;
  const yaml = YAML.stringify(ordered, { lineWidth: 0, defaultStringType: 'PLAIN', defaultKeyType: 'PLAIN' });
  const trimmedBody = body.replace(/^\r?\n/, '');
  return `---\n${yaml}---\n\n${trimmedBody}${trimmedBody.endsWith('\n') || trimmedBody === '' ? '' : '\n'}`;
}

/** First `# Heading` in the body, used as a title fallback. */
export function firstHeading(body: string): string | null {
  const m = /^#\s+(.+?)\s*$/m.exec(body);
  return m ? m[1]!.replace(/\s+#+$/, '') : null;
}

export function countWords(text: string): number {
  const stripped = text
    .replace(/```[\s\S]*?```/g, ' ')
    .replace(/<!--[\s\S]*?-->/g, ' ')
    .replace(/[#*_>`~\[\]()]/g, ' ');
  const m = stripped.match(/[\p{L}\p{N}'’-]+/gu);
  return m ? m.length : 0;
}
