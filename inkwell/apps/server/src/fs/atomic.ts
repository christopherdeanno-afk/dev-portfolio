import { createHash, randomBytes } from 'node:crypto';
import fs from 'node:fs/promises';
import path from 'node:path';

export function hashBytes(bytes: Uint8Array | string): string {
  return createHash('sha256').update(bytes).digest('hex');
}

export async function hashFile(absPath: string): Promise<string | null> {
  try {
    return hashBytes(await fs.readFile(absPath));
  } catch (err) {
    if ((err as NodeJS.ErrnoException).code === 'ENOENT') return null;
    throw err;
  }
}

export class RevisionConflictError extends Error {
  readonly code = 'REVISION_CONFLICT';
  constructor(
    readonly path: string,
    readonly expected: string | null,
    readonly current: string | null,
  ) {
    super(`Revision conflict on ${path}: expected ${expected ?? 'none'}, found ${current ?? 'none'}`);
  }
}

export interface AtomicWriteOptions {
  /** sha256 hex of the bytes the writer started from; `null` means "file must not exist". */
  baseRevision?: string | null;
  mode?: number;
}

export interface WriteResult {
  revision: string;
  bytes: number;
}

async function fsyncDir(dir: string): Promise<void> {
  let handle: fs.FileHandle | undefined;
  try {
    handle = await fs.open(dir, 'r');
    await handle.sync();
  } catch {
    // Some filesystems do not support fsync on directories; the rename is still atomic.
  } finally {
    await handle?.close();
  }
}

/**
 * Write bytes atomically: temp file in the same directory → fsync → rename → fsync dir.
 * When `baseRevision` is provided, the current on-disk content must match it.
 */
export async function writeFileAtomic(
  absPath: string,
  data: Uint8Array | string,
  opts: AtomicWriteOptions = {},
): Promise<WriteResult> {
  const bytes = typeof data === 'string' ? Buffer.from(data, 'utf8') : Buffer.from(data);
  const dir = path.dirname(absPath);
  await fs.mkdir(dir, { recursive: true });

  if (opts.baseRevision !== undefined) {
    const current = await hashFile(absPath);
    if (current !== opts.baseRevision) throw new RevisionConflictError(absPath, opts.baseRevision, current);
  }

  const tmp = path.join(dir, `.${path.basename(absPath)}.${process.pid}.${randomBytes(6).toString('hex')}.tmp`);
  const handle = await fs.open(tmp, 'wx', opts.mode ?? 0o644);
  try {
    await handle.writeFile(bytes);
    await handle.sync();
  } finally {
    await handle.close();
  }
  try {
    await fs.rename(tmp, absPath);
  } catch (err) {
    await fs.rm(tmp, { force: true });
    throw err;
  }
  await fsyncDir(dir);
  return { revision: hashBytes(bytes), bytes: bytes.length };
}

export const TMP_FILE_RE = /^\..*\.\d+\.[0-9a-f]{12}\.tmp$/;
export const isTmpFile = (name: string): boolean => TMP_FILE_RE.test(name) || name.endsWith('.tmp');
