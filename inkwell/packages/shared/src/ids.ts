import { ulid } from 'ulid';

export const ID_PREFIXES = {
  project: 'prj',
  book: 'bk',
  manuscript: 'ms',
  chapter: 'ch',
  character: 'char',
  location: 'loc',
  technology: 'tech',
  world: 'wld',
  faction: 'fac',
  event: 'ev',
  decision: 'dec',
  note: 'note',
  research: 'res',
  scratch: 'scr',
  inbox: 'inb',
  outline: 'out',
  conversation: 'conv',
  message: 'msg',
  proposal: 'prop',
  preset: 'pre',
  instructions: 'ins',
  custom: 'doc',
  import: 'imp',
  job: 'job',
} as const;

export type IdKind = keyof typeof ID_PREFIXES;
export type IdPrefix = (typeof ID_PREFIXES)[IdKind];

const PREFIX_TO_KIND = Object.fromEntries(
  Object.entries(ID_PREFIXES).map(([k, v]) => [v, k]),
) as Record<IdPrefix, IdKind>;

const ID_RE = /^([a-z]+)_([0-9A-HJKMNP-TV-Z]{26})$/;

export function newId(kind: IdKind): string {
  return `${ID_PREFIXES[kind]}_${ulid()}`;
}

export function parseId(id: string): { kind: IdKind; ulid: string } | null {
  const m = ID_RE.exec(id);
  if (!m) return null;
  const kind = PREFIX_TO_KIND[m[1] as IdPrefix];
  if (!kind) return null;
  return { kind, ulid: m[2]! };
}

export function isId(id: unknown, kind?: IdKind): id is string {
  if (typeof id !== 'string') return false;
  const p = parseId(id);
  return p !== null && (kind === undefined || p.kind === kind);
}
