import fs from 'node:fs/promises';
import path from 'node:path';
import { simpleGit, type SimpleGit } from 'simple-git';

export type Actor = 'human' | 'ai' | 'external' | 'system';
export type Op =
  | 'save'
  | 'create'
  | 'rename'
  | 'move'
  | 'delete'
  | 'restore'
  | 'reorder'
  | 'import'
  | 'duplicate-version'
  | 'assign-ids'
  | 'repair'
  | 'migrate'
  | 'init';

export interface CommitMeta {
  actor: Actor;
  op: Op;
  summary?: string;
  conversation?: string;
  message?: string;
  proposal?: string;
}

export interface RevisionInfo {
  hash: string;
  date: string;
  subject: string;
  actor: Actor | 'unknown';
  op: string;
  conversation?: string;
  proposal?: string;
  /** Path of the file at that commit (differs from the query path across renames). */
  path?: string;
}

export interface HistoryOptions {
  /** 'project' → <root>/.git ; 'xdg' → detached git dir with root as work tree. */
  location: 'project' | 'xdg';
  xdgGitDir?: string;
  authorName?: string;
  authorEmail?: string;
}

const AUTHOR = { name: 'Inkwell', email: 'inkwell@localhost' };

/**
 * Git-backed revision history for a project. Never blocks writes: callers
 * treat commit failures as non-fatal and retry later.
 */
export class History {
  private git: SimpleGit;
  private queue: Promise<unknown> = Promise.resolve();
  private pendingPaths = new Set<string>();
  private debounceTimer: NodeJS.Timeout | null = null;
  private pendingMeta: CommitMeta | null = null;
  readonly debounceMs: number;

  constructor(
    readonly root: string,
    readonly opts: HistoryOptions,
    debounceMs = 10_000,
  ) {
    this.debounceMs = debounceMs;
    const env: Record<string, string> = {
      GIT_AUTHOR_NAME: opts.authorName ?? AUTHOR.name,
      GIT_AUTHOR_EMAIL: opts.authorEmail ?? AUTHOR.email,
      GIT_COMMITTER_NAME: opts.authorName ?? AUTHOR.name,
      GIT_COMMITTER_EMAIL: opts.authorEmail ?? AUTHOR.email,
      GIT_CONFIG_NOSYSTEM: '1',
      // Keep the user's global hooks/config from interfering.
      GIT_CONFIG_GLOBAL: '/dev/null',
    };
    if (opts.location === 'xdg') {
      if (!opts.xdgGitDir) throw new Error('xdgGitDir required for location=xdg');
      env['GIT_DIR'] = opts.xdgGitDir;
      env['GIT_WORK_TREE'] = root;
    }
    this.git = simpleGit({
      baseDir: root,
      binary: 'git',
      maxConcurrentProcesses: 1,
      unsafe: { allowUnsafeConfigPaths: true },
      allowEnvironment: Object.keys(env),
    }).env(env);
  }

  /** Does the project root already contain a repo not created by Inkwell? */
  static async hasForeignRepo(root: string): Promise<boolean> {
    try {
      await fs.access(path.join(root, '.git'));
      const marker = path.join(root, '.git', 'inkwell');
      try {
        await fs.access(marker);
        return false;
      } catch {
        return true;
      }
    } catch {
      return false;
    }
  }

  async init(): Promise<void> {
    const gitDir = this.opts.location === 'xdg' ? this.opts.xdgGitDir! : path.join(this.root, '.git');
    let exists = false;
    try {
      await fs.access(gitDir);
      exists = true;
    } catch {
      /* not yet */
    }
    if (!exists) {
      if (this.opts.location === 'xdg') await fs.mkdir(path.dirname(gitDir), { recursive: true });
      await this.git.init(['-q', '--initial-branch=main']);
      await fs.writeFile(path.join(gitDir, 'inkwell'), 'managed by inkwell\n').catch(() => {});
    }
    await this.git.addConfig('core.quotepath', 'off');
    await this.git.addConfig('core.autocrlf', 'false');
    await this.git.addConfig('gc.auto', '256');
    if (!exists) await this.commitNow(['.'], { actor: 'system', op: 'init', summary: 'initialize project history' });
  }

  private enqueue<T>(fn: () => Promise<T>): Promise<T> {
    const run = this.queue.then(fn, fn);
    this.queue = run.catch(() => {});
    return run;
  }

  private formatMessage(meta: CommitMeta, paths: string[]): string {
    const subject =
      meta.summary ??
      (paths.length === 1 ? `${meta.op}: ${paths[0]}` : `${meta.op}: ${paths.length} files`);
    const trailers = [`Inkwell-Actor: ${meta.actor}`, `Inkwell-Op: ${meta.op}`];
    if (meta.conversation) trailers.push(`Inkwell-Conversation: ${meta.conversation}`);
    if (meta.message) trailers.push(`Inkwell-Message: ${meta.message}`);
    if (meta.proposal) trailers.push(`Inkwell-Proposal: ${meta.proposal}`);
    return `${subject}\n\n${trailers.join('\n')}\n`;
  }

  /** Stage the given paths (or everything) and commit immediately. Returns hash or null if nothing changed. */
  commitNow(paths: string[] | 'all', meta: CommitMeta): Promise<string | null> {
    return this.enqueue(async () => {
      if (paths === 'all' || paths.includes('.')) await this.git.add(['-A', '.']);
      else await this.git.add(['-A', '--', ...paths]);
      const staged = await this.git.diff(['--cached', '--name-only']);
      if (!staged.trim()) return null;
      const list = paths === 'all' || paths.includes('.') ? staged.trim().split('\n') : paths;
      await this.git.commit(this.formatMessage(meta, list), undefined, { '--quiet': null, '--no-verify': null });
      return (await this.git.revparse(['HEAD'])).trim();
    });
  }

  /**
   * Debounced commit for human autosave bursts. Paths accumulate; the commit
   * fires after `debounceMs` of quiet or when `flush()` is called.
   */
  commitDebounced(relPath: string, meta: CommitMeta): void {
    this.pendingPaths.add(relPath);
    this.pendingMeta = meta;
    if (this.debounceTimer) clearTimeout(this.debounceTimer);
    this.debounceTimer = setTimeout(() => void this.flush(), this.debounceMs);
  }

  async flush(): Promise<string | null> {
    if (this.debounceTimer) {
      clearTimeout(this.debounceTimer);
      this.debounceTimer = null;
    }
    if (!this.pendingPaths.size || !this.pendingMeta) return null;
    const paths = [...this.pendingPaths];
    const meta = this.pendingMeta;
    this.pendingPaths.clear();
    this.pendingMeta = null;
    return this.commitNow(paths, meta);
  }

  /** History of one path, following renames. */
  async log(relPath: string, limit = 50): Promise<RevisionInfo[]> {
    const raw = await this.git.raw([
      'log',
      `--max-count=${limit}`,
      '--follow',
      '--name-only',
      '--format=%x1e%H%x1f%aI%x1f%s%x1f%(trailers:key=Inkwell-Actor,valueonly)%x1f%(trailers:key=Inkwell-Op,valueonly)%x1f%(trailers:key=Inkwell-Conversation,valueonly)%x1f%(trailers:key=Inkwell-Proposal,valueonly)%x1d',
      '--',
      relPath,
    ]);
    return parseLog(raw);
  }

  async projectLog(limit = 100): Promise<RevisionInfo[]> {
    const raw = await this.git.raw([
      'log',
      `--max-count=${limit}`,
      '--format=%x1e%H%x1f%aI%x1f%s%x1f%(trailers:key=Inkwell-Actor,valueonly)%x1f%(trailers:key=Inkwell-Op,valueonly)%x1f%(trailers:key=Inkwell-Conversation,valueonly)%x1f%(trailers:key=Inkwell-Proposal,valueonly)%x1d',
    ]);
    return parseLog(raw);
  }

  /** Content of a path at a commit. `pathAtCommit` should come from `log()` when renames are involved. */
  async show(commit: string, pathAtCommit: string): Promise<string> {
    return this.git.show([`${commit}:${pathAtCommit}`]);
  }

  async diff(commitA: string, commitB: string, relPath?: string): Promise<string> {
    const args = [commitA, commitB];
    if (relPath) args.push('--', relPath);
    return this.git.diff(args);
  }

  async head(): Promise<string | null> {
    try {
      return (await this.git.revparse(['HEAD'])).trim();
    } catch {
      return null;
    }
  }

  async gc(): Promise<void> {
    await this.enqueue(() => this.git.raw(['gc', '--quiet']));
  }

  async bundle(outFile: string): Promise<void> {
    await fs.mkdir(path.dirname(outFile), { recursive: true });
    await this.enqueue(() => this.git.raw(['bundle', 'create', outFile, '--all']));
  }
}

function parseLog(raw: string): RevisionInfo[] {
  const out: RevisionInfo[] = [];
  for (const rec of raw.split('\x1e')) {
    const t = rec.trim();
    if (!t) continue;
    const sentinel = t.indexOf('\x1d');
    const header = sentinel >= 0 ? t.slice(0, sentinel) : t;
    const f = header.split('\x1f').map((x) => x.trim());
    const files = (sentinel >= 0 ? t.slice(sentinel + 1) : '').split('\n').map((l) => l.trim()).filter(Boolean);
    const actor = (f[3] ?? '').trim();
    const info: RevisionInfo = {
      hash: f[0] ?? '',
      date: f[1] ?? '',
      subject: f[2] ?? '',
      actor: (['human', 'ai', 'external', 'system'] as const).includes(actor as Actor) ? (actor as Actor) : 'unknown',
      op: (f[4] ?? '').trim(),
    };
    const conv = (f[5] ?? '').trim();
    const prop = (f[6] ?? '').trim();
    if (conv) info.conversation = conv;
    if (prop) info.proposal = prop;
    if (files[0]) info.path = files[0];
    out.push(info);
  }
  return out;
}
