/** Filesystem-safe slug from a human title. Keeps it readable in a terminal. */
export function slugify(title: string, maxLen = 80): string {
  const s = title
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/['’"]/g, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, maxLen)
    .replace(/-+$/g, '');
  return s || 'untitled';
}

/** `07-the-carriers` style chapter file stem. */
export function chapterFileStem(number: number | undefined, title: string): string {
  const slug = slugify(title);
  if (number === undefined) return slug;
  return `${String(number).padStart(2, '0')}-${slug}`;
}

const FORBIDDEN_NAME_RE = /[\u0000-\u001f\u007f/\\]/;

/** Validates a single path component supplied by a user or the AI. */
export function validateFileName(name: string): string | null {
  if (!name || name === '.' || name === '..') return 'Name is empty or reserved';
  if (FORBIDDEN_NAME_RE.test(name)) return 'Name contains forbidden characters';
  if (name.startsWith('-')) return 'Name may not start with "-"';
  if (new TextEncoder().encode(name).byteLength > 200) return 'Name is too long';
  if (name.endsWith('.tmp')) return 'Name may not end with .tmp';
  return null;
}
