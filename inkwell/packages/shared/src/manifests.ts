import { z } from 'zod';

export const PROJECT_SCHEMA_VERSION = 1;

export const RESERVED_TOP_LEVEL = [
  'books',
  'bible',
  'timeline',
  'decisions',
  'notes',
  'research',
  'scratchpad',
  'conversations',
  'attachments',
  'publishing',
  'imports',
  'exports',
  '.inkwell',
  '.git',
] as const;

/** Directories excluded from indexing, watching and history. */
export const IGNORED_DIRS = ['.git', 'exports', '.inkwell', 'node_modules'] as const;

export const PROJECT_MANIFEST_FILE = 'inkwell.yaml';
export const BOOK_MANIFEST_FILE = 'book.yaml';
export const MANUSCRIPT_MANIFEST_FILE = 'manuscript.yaml';
export const SECTION_MANIFEST_FILE = 'section.yaml';
export const AI_INSTRUCTIONS_FILE = 'ai-instructions.md';
export const MAIN_CONVERSATION_FILE = 'conversations/main.md';

/** ISO timestamp; tolerates YAML parsers that already turned an unquoted timestamp into a Date. */
const isoDate = z.preprocess((v) => {
  if (v instanceof Date) return v.toISOString();
  if (typeof v === 'string' && !/^\d{4}-\d{2}-\d{2}T/.test(v)) {
    const t = Date.parse(v);
    if (Number.isFinite(t)) return new Date(t).toISOString();
  }
  return v;
}, z.string().datetime({ offset: true }));

export const SectionOverrideSchema = z.object({
  path: z.string(),
  label: z.string().optional(),
  icon: z.string().optional(),
  /** Treat documents in this section as this type when front matter has none. */
  defaultType: z.string().optional(),
});

export const ProjectManifestSchema = z.object({
  inkwell: z.number().int().positive(),
  id: z.string(),
  title: z.string().min(1),
  author: z.string().optional(),
  created: isoDate,
  currentBook: z.string().optional(),
  defaults: z
    .object({
      language: z.string().default('en'),
      pov: z.string().optional(),
    })
    .default({ language: 'en' }),
  sections: z.array(SectionOverrideSchema).default([]),
});
export type ProjectManifest = z.infer<typeof ProjectManifestSchema>;

export const BookStatusSchema = z.enum(['planning', 'drafting', 'revising', 'complete']);

export const BookManifestSchema = z.object({
  id: z.string(),
  title: z.string().min(1),
  subtitle: z.string().optional(),
  order: z.number().int().optional(),
  status: BookStatusSchema.default('drafting'),
  currentManuscript: z.string().optional(),
  targetWords: z.number().int().positive().optional(),
});
export type BookManifest = z.infer<typeof BookManifestSchema>;

export const ManuscriptManifestSchema = z.object({
  id: z.string(),
  name: z.string().min(1),
  created: isoDate,
  basedOn: z.string().optional(),
  notes: z.string().optional(),
  /** Authoritative chapter order, by chapter id. */
  chapters: z.array(z.string()).default([]),
});
export type ManuscriptManifest = z.infer<typeof ManuscriptManifestSchema>;

export const SectionManifestSchema = z.object({
  label: z.string().optional(),
  icon: z.string().optional(),
  defaultType: z.string().optional(),
  authority: z.enum(['canon', 'notes']).optional(),
});
export type SectionManifest = z.infer<typeof SectionManifestSchema>;

/** ~/.local/share/inkwell/registry.yaml */
export const RegistryEntrySchema = z.object({
  id: z.string(),
  path: z.string(),
  title: z.string(),
  author: z.string().optional(),
  lastOpened: isoDate.optional(),
  wordCount: z.number().int().nonnegative().optional(),
  status: z.string().optional(),
});
export type RegistryEntry = z.infer<typeof RegistryEntrySchema>;

export const RegistrySchema = z.object({
  version: z.literal(1).default(1),
  projects: z.array(RegistryEntrySchema).default([]),
});
export type Registry = z.infer<typeof RegistrySchema>;
