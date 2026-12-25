/**
 * Model catalog: the account's live model list, filtered to what Inkwell can
 * use, grouped by family, with capability flags and a plain-language cost
 * hint. Nothing here is hardcoded as "available" — only the notes are.
 */
export interface ModelInfo {
  id: string;
  family: string;
  /** supports the Responses `reasoning` parameter */
  reasoning: boolean;
  /** which effort levels the model accepts */
  efforts: string[];
  kind: 'chat' | 'embedding';
  /** rough relative price: 1 cheapest … 5 most expensive */
  cost: 1 | 2 | 3 | 4 | 5;
  note: string;
}

const FAMILY_ORDER = ['GPT-6', 'GPT-5.6', 'GPT-5.5', 'GPT-5.4', 'GPT-5.3', 'GPT-5.2', 'GPT-5.1', 'GPT-5', 'o-series', 'GPT-4.1', 'GPT-4o', 'Embeddings', 'Other'];

const EXCLUDE = /(realtime|audio|tts|whisper|dall-e|image|transcribe|moderation|search|davinci|babbage|codex|computer-use|sora|deep-research|instruct|gpt-live|^chat-latest$|gpt-3\.5|^gpt-4$|^gpt-4-|^o1)/;
const DATED = /-\d{4}-\d{2}-\d{2}$/;

function family(id: string): string {
  if (/^text-embedding/.test(id)) return 'Embeddings';
  if (/^gpt-6/.test(id)) return 'GPT-6';
  const m = /^gpt-(5\.\d|5)(?![\d.])/.exec(id);
  if (m) return `GPT-${m[1]}`;
  if (/^o\d/.test(id)) return 'o-series';
  if (/^gpt-4\.1/.test(id)) return 'GPT-4.1';
  if (/^gpt-4o/.test(id)) return 'GPT-4o';
  return 'Other';
}

function describe(id: string): Pick<ModelInfo, 'reasoning' | 'efforts' | 'cost' | 'note' | 'kind'> {
  if (/^text-embedding/.test(id)) return { kind: 'embedding', reasoning: false, efforts: [], cost: id.includes('large') ? 2 : 1, note: id.includes('large') ? 'Best retrieval quality (default)' : id.includes('small') ? 'Cheaper, slightly weaker retrieval' : 'Legacy' };
  const pro = /-pro\b/.test(id);
  const nano = /-nano\b/.test(id);
  const mini = /-mini\b/.test(id);
  const chatLatest = /chat-latest$/.test(id);
  if (/^gpt-6/.test(id)) return { kind: 'chat', reasoning: true, efforts: ['low', 'medium', 'high', 'xhigh'], cost: /luna/.test(id) ? 2 : 5, note: /luna/.test(id) ? 'Fast/cheap GPT-6 tier — good for summaries, triage, classification' : /sol/.test(id) ? 'GPT-6 mid tier' : 'Top tier — best writing and investigation (default)' };
  if (/^gpt-5\.6/.test(id)) return { kind: 'chat', reasoning: true, efforts: ['low', 'medium', 'high', 'xhigh'], cost: /luna/.test(id) ? 2 : /terra/.test(id) ? 3 : 4, note: /luna/.test(id) ? 'Fast/cheap' : /terra/.test(id) ? 'Mid tier' : 'Strong general model' };
  if (/^gpt-5/.test(id)) {
    if (chatLatest) return { kind: 'chat', reasoning: false, efforts: [], cost: 3, note: 'Non-reasoning chat variant; quick conversational replies' };
    if (pro) return { kind: 'chat', reasoning: true, efforts: ['high'], cost: 5, note: 'Very slow and very expensive; deep problems only' };
    if (nano) return { kind: 'chat', reasoning: true, efforts: ['minimal', 'low', 'medium', 'high'], cost: 1, note: 'Cheapest — fine for classification and short summaries' };
    if (mini) return { kind: 'chat', reasoning: true, efforts: ['minimal', 'low', 'medium', 'high'], cost: 2, note: 'Cheap and capable — good fast model' };
    return { kind: 'chat', reasoning: true, efforts: ['minimal', 'low', 'medium', 'high', ...(/^gpt-5\.[2-9]/.test(id) ? ['xhigh'] : [])], cost: 4, note: 'Strong reasoning model' };
  }
  if (/^o3-mini|^o4-mini/.test(id)) return { kind: 'chat', reasoning: true, efforts: ['low', 'medium', 'high'], cost: 2, note: 'Cheap reasoning model' };
  if (/^o3$/.test(id)) return { kind: 'chat', reasoning: true, efforts: ['low', 'medium', 'high'], cost: 3, note: 'Reasoning model; slower, careful' };
  if (/^o\d-pro/.test(id)) return { kind: 'chat', reasoning: true, efforts: ['high'], cost: 5, note: 'Very expensive' };
  if (/^gpt-4\.1/.test(id)) return { kind: 'chat', reasoning: false, efforts: [], cost: nano ? 1 : mini ? 1 : 3, note: nano ? 'Cheapest 4.1; classification only' : mini ? 'Cheap, fast, no reasoning — decent prose' : 'Fast, no reasoning, 1M context — good for long-document reads' };
  if (/^gpt-4o/.test(id)) return { kind: 'chat', reasoning: false, efforts: [], cost: mini ? 1 : 3, note: mini ? 'Very cheap, no reasoning' : 'Older general model, no reasoning' };
  return { kind: 'chat', reasoning: /^o\d|^gpt-5|^gpt-6/.test(id), efforts: ['low', 'medium', 'high'], cost: 3, note: '' };
}

/** Build the catalog from a live id list. Dated snapshots are folded into their alias. */
export function buildCatalog(ids: Iterable<string>): ModelInfo[] {
  const out: ModelInfo[] = [];
  for (const id of ids) {
    if (EXCLUDE.test(id) || DATED.test(id)) continue;
    out.push({ id, family: family(id), ...describe(id) });
  }
  const rank = (f: string) => (FAMILY_ORDER.includes(f) ? FAMILY_ORDER.indexOf(f) : FAMILY_ORDER.length - 1);
  return out.sort((a, b) => rank(a.family) - rank(b.family) || b.cost - a.cost || a.id.localeCompare(b.id));
}

/** Capability lookup for request building. Unknown ids are assumed to be reasoning models (the current default families). */
export function supportsReasoning(id: string): boolean {
  return describe(id).reasoning;
}

export function clampEffort(id: string, effort: string): string | null {
  const d = describe(id);
  if (!d.reasoning) return null;
  if (d.efforts.includes(effort)) return effort;
  // nearest supported
  const order = ['minimal', 'low', 'medium', 'high', 'xhigh', 'max'];
  const want = order.indexOf(effort);
  const have = d.efforts.map((e) => order.indexOf(e)).sort((a, b) => a - b);
  const pick = have.reduce((best, h) => (Math.abs(h - want) < Math.abs(best - want) ? h : best), have[0] ?? 2);
  return order[pick] ?? null;
}
