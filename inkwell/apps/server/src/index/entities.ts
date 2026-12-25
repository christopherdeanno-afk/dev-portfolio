/** Name normalization and a small alias trie for deterministic mention detection. */

export function normalizeName(s: string): string {
  return s
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[’']/g, '')
    .replace(/[^a-z0-9]+/g, ' ')
    .trim();
}

interface Node {
  next: Map<string, Node>;
  ids: string[]; // entity ids that end here
}

export interface AliasTrie {
  root: Node;
  size: number;
}

export function buildAliasTrie(rows: { alias: string; entityId: string }[]): AliasTrie {
  const root: Node = { next: new Map(), ids: [] };
  let size = 0;
  for (const r of rows) {
    const words = r.alias.split(' ').filter(Boolean);
    if (!words.length) continue;
    let n = root;
    for (const w of words) {
      let c = n.next.get(w);
      if (!c) {
        c = { next: new Map(), ids: [] };
        n.next.set(w, c);
      }
      n = c;
    }
    if (!n.ids.includes(r.entityId)) {
      n.ids.push(r.entityId);
      size++;
    }
  }
  return { root, size };
}

/**
 * Count entity mentions in a text. Longest match wins; single-word aliases
 * shared by several entities (e.g. two characters named "Mara") are skipped
 * as ambiguous unless a longer alias disambiguates.
 */
export function findMentions(text: string, trie: AliasTrie): Map<string, number> {
  const counts = new Map<string, number>();
  const words = normalizeName(text).split(' ').filter(Boolean);
  for (let i = 0; i < words.length; i++) {
    let n: Node | undefined = trie.root;
    let best: { ids: string[]; len: number } | null = null;
    for (let j = i; j < words.length && n; j++) {
      n = n.next.get(words[j]!);
      if (!n) break;
      if (n.ids.length) best = { ids: n.ids, len: j - i + 1 };
    }
    if (best && (best.ids.length === 1 || best.len > 1)) {
      for (const id of best.ids.length === 1 ? best.ids : []) counts.set(id, (counts.get(id) ?? 0) + 1);
      i += best.len - 1;
    }
  }
  return counts;
}

/** Candidate proper nouns (capitalized runs) not covered by known aliases. */
export function candidateNames(text: string, trie: AliasTrie): Map<string, number> {
  const out = new Map<string, number>();
  const re = /\b([A-Z][a-z’']+(?:\s+(?:of|the|de|von|van|al)?\s*[A-Z][a-z’']+){0,2})\b/g;
  let m: RegExpExecArray | null;
  while ((m = re.exec(text))) {
    const raw = m[1]!;
    if (/^(The|And|But|She|He|They|It|When|Then|There|This|That|What|Where|Why|How|Chapter|Commander|Captain|Doctor)$/.test(raw)) continue;
    const norm = normalizeName(raw);
    if (findMentions(raw, trie).size) continue;
    out.set(norm, (out.get(norm) ?? 0) + 1);
  }
  return out;
}
