import { z } from 'zod';

/** Document types that can appear in front matter `type:`. */
export const DOCUMENT_TYPES = [
  'chapter',
  'character',
  'location',
  'technology',
  'world',
  'faction',
  'event',
  'decision',
  'note',
  'research',
  'scratch',
  'inbox',
  'outline',
  'conversation',
  'instructions',
  'custom',
] as const;
export type DocumentType = (typeof DOCUMENT_TYPES)[number];
export const DocumentTypeSchema = z.enum(DOCUMENT_TYPES);

/** Bible-style entry types (share the name/aliases/status fields). */
export const BIBLE_TYPES = ['character', 'location', 'technology', 'world', 'faction'] as const;
export type BibleType = (typeof BIBLE_TYPES)[number];
export const isBibleType = (t: string): t is BibleType => (BIBLE_TYPES as readonly string[]).includes(t);

export const BibleStatusSchema = z.enum(['canon', 'provisional', 'rejected', 'superseded']);
export const ChapterStatusSchema = z.enum(['draft', 'revised', 'final']);
export const DecisionStatusSchema = z.enum(['accepted', 'rejected', 'open', 'superseded']);
export const EventStatusSchema = z.enum(['canon', 'provisional', 'rejected']);
export const InboxTriageSchema = z.enum(['untriaged', 'proposed', 'filed', 'dismissed']);

/** ISO timestamp; tolerates YAML parsers that already turned an unquoted timestamp into a Date. */
const isoDate = z.preprocess((v) => {
  if (v instanceof Date) return v.toISOString();
  if (typeof v === 'string' && !/^\d{4}-\d{2}-\d{2}T/.test(v)) {
    const t = Date.parse(v);
    if (Number.isFinite(t)) return new Date(t).toISOString();
  }
  return v;
}, z.string().datetime({ offset: true }));

/** Fields shared by every Markdown document. Unknown keys are preserved by the model layer. */
export const BaseFrontMatterSchema = z.object({
  id: z.string().regex(/^[a-z]+_[0-9A-HJKMNP-TV-Z]{26}$/),
  type: DocumentTypeSchema,
  title: z.string().min(1),
  created: isoDate.optional(),
  tags: z.array(z.string()).optional(),
  related: z.array(z.string()).optional(),
  /** Promotes a note to canon tier without moving it into the bible. */
  authority: z.enum(['canon']).optional(),
  imported: z
    .object({ source: z.string(), hash: z.string().optional(), importId: z.string().optional() })
    .optional(),
});
export type BaseFrontMatter = z.infer<typeof BaseFrontMatterSchema>;

export const ChapterFrontMatterSchema = BaseFrontMatterSchema.extend({
  type: z.literal('chapter'),
  number: z.number().int().nonnegative().optional(),
  status: ChapterStatusSchema.default('draft'),
  pov: z.string().optional(),
  synopsis: z.string().optional(),
  /** Chapter this one was duplicated from when a manuscript version was created. */
  derivedFrom: z.string().optional(),
});
export type ChapterFrontMatter = z.infer<typeof ChapterFrontMatterSchema>;

export const BibleFrontMatterSchema = BaseFrontMatterSchema.extend({
  type: z.enum(BIBLE_TYPES),
  name: z.string().min(1).optional(),
  aliases: z.array(z.string()).default([]),
  status: BibleStatusSchema.default('canon'),
  supersededBy: z.string().optional(),
  firstAppearance: z.string().optional(),
});
export type BibleFrontMatter = z.infer<typeof BibleFrontMatterSchema>;

export const EventFrontMatterSchema = BaseFrontMatterSchema.extend({
  type: z.literal('event'),
  when: z.string().optional(),
  sort: z.number(),
  span: z.object({ from: z.number(), to: z.number() }).optional(),
  participants: z.array(z.string()).default([]),
  locations: z.array(z.string()).default([]),
  sources: z.array(z.string()).default([]),
  status: EventStatusSchema.default('canon'),
});
export type EventFrontMatter = z.infer<typeof EventFrontMatterSchema>;

export const DecisionSourceSchema = z.union([
  z.object({ conversation: z.string(), message: z.string().optional() }),
  z.object({ document: z.string() }),
]);
export const DecisionFrontMatterSchema = BaseFrontMatterSchema.extend({
  type: z.literal('decision'),
  status: DecisionStatusSchema.default('open'),
  decidedAt: isoDate.optional(),
  sources: z.array(DecisionSourceSchema).default([]),
  supersedes: z.string().optional(),
});
export type DecisionFrontMatter = z.infer<typeof DecisionFrontMatterSchema>;

export const InboxFrontMatterSchema = BaseFrontMatterSchema.extend({
  type: z.literal('inbox'),
  captured: isoDate.optional(),
  source: z.enum(['paste', 'voice', 'file', 'note-app', 'email', 'unknown']).default('unknown'),
  triage: InboxTriageSchema.default('untriaged'),
  filedTo: z.array(z.string()).default([]),
});
export type InboxFrontMatter = z.infer<typeof InboxFrontMatterSchema>;

export const ConversationFrontMatterSchema = BaseFrontMatterSchema.extend({
  type: z.literal('conversation'),
  model: z.string().optional(),
  archived: z.boolean().default(false),
  pinned: z.array(z.string()).default([]),
  excluded: z.array(z.string()).default([]),
  writeMode: z.union([z.literal('propose'), z.object({ direct: z.array(z.string()) })]).optional(),
  forkedFrom: z.object({ conversation: z.string(), message: z.string() }).optional(),
});
export type ConversationFrontMatter = z.infer<typeof ConversationFrontMatterSchema>;

/** Generic schema used when the type has no specialised fields. */
export const GenericFrontMatterSchema = BaseFrontMatterSchema;

export function frontMatterSchemaFor(type: DocumentType): z.ZodType<BaseFrontMatter> {
  switch (type) {
    case 'chapter':
      return ChapterFrontMatterSchema as unknown as z.ZodType<BaseFrontMatter>;
    case 'character':
    case 'location':
    case 'technology':
    case 'world':
    case 'faction':
      return BibleFrontMatterSchema as unknown as z.ZodType<BaseFrontMatter>;
    case 'event':
      return EventFrontMatterSchema as unknown as z.ZodType<BaseFrontMatter>;
    case 'decision':
      return DecisionFrontMatterSchema as unknown as z.ZodType<BaseFrontMatter>;
    case 'inbox':
      return InboxFrontMatterSchema as unknown as z.ZodType<BaseFrontMatter>;
    case 'conversation':
      return ConversationFrontMatterSchema as unknown as z.ZodType<BaseFrontMatter>;
    default:
      return GenericFrontMatterSchema;
  }
}

/** Source authority tiers (doc 03 §2). */
export const AUTHORITY_TIERS = {
  'manuscript-current': 1.0,
  canon: 0.95,
  'decision-accepted': 0.92,
  outline: 0.75,
  notes: 0.65,
  conversation: 0.55,
  'decision-open': 0.55,
  'manuscript-historical': 0.35,
  rejected: 0.2,
  'ai-suggestion': 0.1,
} as const;
export type AuthorityTier = keyof typeof AUTHORITY_TIERS;
export const AuthorityTierSchema = z.enum(
  Object.keys(AUTHORITY_TIERS) as [AuthorityTier, ...AuthorityTier[]],
);
