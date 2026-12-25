import path from 'node:path';
import {
  type AuthorityTier,
  type DocumentType,
  MANUSCRIPT_MANIFEST_FILE,
  BOOK_MANIFEST_FILE,
  PROJECT_MANIFEST_FILE,
  SECTION_MANIFEST_FILE,
  AI_INSTRUCTIONS_FILE,
} from '@inkwell/shared';

export interface PathInfo {
  /** Top-level section: books, bible, timeline, decisions, notes, research, scratchpad, conversations, attachments, publishing, imports, or a custom name; '' for root files. */
  section: string;
  /** Sub-path inside the section, e.g. `characters` for bible/characters/x.md. */
  subsection: string;
  bookSlug?: string;
  manuscriptSlug?: string;
  isManifest: boolean;
  isMarkdown: boolean;
  /** Default document type implied by the location. */
  impliedType: DocumentType | null;
}

export const MANIFEST_FILES = new Set([
  PROJECT_MANIFEST_FILE,
  BOOK_MANIFEST_FILE,
  MANUSCRIPT_MANIFEST_FILE,
  SECTION_MANIFEST_FILE,
]);

const BIBLE_SUBSECTION_TYPES: Record<string, DocumentType> = {
  characters: 'character',
  character: 'character',
  locations: 'location',
  places: 'location',
  technology: 'technology',
  tech: 'technology',
  world: 'world',
  factions: 'faction',
  organizations: 'faction',
};

export function classifyPath(relPath: string): PathInfo {
  const parts = relPath.split('/');
  const base = parts[parts.length - 1] ?? '';
  const ext = path.posix.extname(base).toLowerCase();
  const isMarkdown = ext === '.md' || ext === '.markdown';
  const isManifest = MANIFEST_FILES.has(base) && (ext === '.yaml' || ext === '.yml');
  const section = parts.length > 1 ? parts[0]! : '';
  const subsection = parts.length > 2 ? parts.slice(1, -1).join('/') : '';

  const info: PathInfo = { section, subsection, isManifest, isMarkdown, impliedType: null };

  if (parts.length === 1) {
    if (base === AI_INSTRUCTIONS_FILE) info.impliedType = 'instructions';
    else if (isMarkdown) info.impliedType = 'note';
    return info;
  }

  switch (section) {
    case 'books': {
      if (parts[1]) info.bookSlug = parts[1];
      if (parts[2] === 'manuscripts' && parts.length >= 5) {
        if (parts[3]) info.manuscriptSlug = parts[3];
        if (isMarkdown) info.impliedType = 'chapter';
      } else if (parts[2] === 'outlines' && isMarkdown) info.impliedType = 'outline';
      else if (isMarkdown) info.impliedType = 'note';
      break;
    }
    case 'bible': {
      const sub = (parts[1] ?? '').toLowerCase();
      info.impliedType = isMarkdown ? (BIBLE_SUBSECTION_TYPES[sub] ?? 'world') : null;
      break;
    }
    case 'timeline':
      info.impliedType = isMarkdown ? 'event' : null;
      break;
    case 'decisions':
      info.impliedType = isMarkdown ? 'decision' : null;
      break;
    case 'notes':
      info.impliedType = isMarkdown ? 'note' : null;
      break;
    case 'outlines':
      info.impliedType = isMarkdown ? 'outline' : null;
      break;
    case 'research':
      info.impliedType = 'research';
      break;
    case 'scratchpad':
      info.impliedType = parts[1] === 'inbox' ? 'inbox' : isMarkdown ? 'scratch' : null;
      break;
    case 'conversations':
      info.impliedType = isMarkdown ? 'conversation' : null;
      break;
    case 'attachments':
    case 'publishing':
    case 'imports':
      info.impliedType = null;
      break;
    default:
      info.impliedType = isMarkdown ? 'custom' : null;
  }
  return info;
}

export interface TierInput {
  type: DocumentType | null;
  section: string;
  status?: string | undefined;
  authority?: string | undefined;
  isCurrentManuscript?: boolean | undefined;
  sectionAuthority?: 'canon' | 'notes' | undefined;
}

/** Derive the source-authority tier from location + front matter (doc 03 §2). */
export function deriveTier(i: TierInput): AuthorityTier {
  if (i.status === 'rejected' || i.status === 'superseded') return 'rejected';
  switch (i.type) {
    case 'chapter':
      return i.isCurrentManuscript ? 'manuscript-current' : 'manuscript-historical';
    case 'character':
    case 'location':
    case 'technology':
    case 'world':
    case 'faction':
    case 'event':
      return i.status === 'provisional' ? 'notes' : 'canon';
    case 'decision':
      return i.status === 'accepted' ? 'decision-accepted' : 'decision-open';
    case 'outline':
      return 'outline';
    case 'conversation':
      return 'conversation';
    case 'instructions':
      return 'canon';
    default:
      if (i.authority === 'canon' || i.sectionAuthority === 'canon') return 'canon';
      return 'notes';
  }
}
