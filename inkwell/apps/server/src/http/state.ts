import { EventEmitter } from 'node:events';
import type { Logger } from 'pino';
import type { Config } from '../config/config.js';
import { appFiles, xdgPaths } from '../config/xdg.js';
import { ProjectContext } from '../project/context.js';
import { ProjectRegistry } from '../project/registry.js';
import { IndexService } from '../index/service.js';
import { OpenAIProvider } from '../ai/openai.js';
import { McpService } from '../mcp/server.js';
import { registerBackgroundJobs } from '../ai/background.js';
import { ToolRegistry as ExternalTools } from '../tools/adapters.js';
import { BackupScheduler } from '../project/backups.js';

/** Server-sent event envelope. */
export interface AppEvent {
  type: string;
  payload: unknown;
  /** project id the event belongs to (omitted for app-level events) */
  project?: string;
}

/**
 * Process-wide state: config, registry, the single open ProjectContext, and
 * the event bus feeding SSE clients.
 */
export class AppState extends EventEmitter<{ event: [AppEvent] }> {
  readonly registry: ProjectRegistry;
  readonly openai: OpenAIProvider;
  readonly mcp: McpService;
  readonly tools: ExternalTools;
  private ctx: ProjectContext | null = null;
  private idx: IndexService | null = null;
  private backups: BackupScheduler | null = null;
  private opening: Promise<ProjectContext> | null = null;

  constructor(
    public config: Config,
    readonly log: Logger,
  ) {
    super();
    this.registry = new ProjectRegistry(appFiles(xdgPaths()).registryFile);
    this.openai = new OpenAIProvider(() => this.config, log);
    this.mcp = new McpService(this, log.child({ component: 'mcp' }));
    this.tools = new ExternalTools(config.tools.extraPaths, log.child({ component: 'tools' }));
  }

  async init(): Promise<void> {
    await this.registry.load();
    void this.tools.discover().catch(() => {});
    await this.mcp.start().catch((err) => this.log.warn({ err }, 'MCP server failed to start'));
  }

  get project(): ProjectContext | null {
    return this.ctx;
  }

  requireProject(): ProjectContext {
    if (!this.ctx) throw new NoProjectError();
    return this.ctx;
  }

  get backupScheduler(): BackupScheduler | null {
    return this.backups;
  }

  get index(): IndexService | null {
    return this.idx;
  }

  requireIndex(): IndexService {
    if (!this.idx) throw new NoProjectError();
    return this.idx;
  }

  emitEvent(type: string, payload: unknown): void {
    const ev: AppEvent = { type, payload };
    if (this.ctx) ev.project = this.ctx.id;
    this.emit('event', ev);
  }

  async openProject(root: string): Promise<ProjectContext> {
    if (this.opening) await this.opening.catch(() => {});
    if (this.ctx && this.ctx.root === root) return this.ctx;
    await this.closeProject();
    // The index DB persists fs_state, so it is created first and lent to the context's reconciler.
    const { ProjectFS } = await import('../fs/projectfs.js');
    const { ProjectModel } = await import('../model/project.js');
    const pfs = new ProjectFS(root);
    await pfs.init();
    const manifest = await new ProjectModel(pfs).readProjectManifest();
    const embedder = (await this.openai.available()) ? this.openai.embedder() : null;
    const idx = new IndexService({
      projectId: manifest.id,
      fs: pfs,
      cacheDir: appFiles(xdgPaths()).projectCacheDir(manifest.id),
      embedder,
      log: this.log.child({ component: 'index' }),
      background: true,
    });
    this.opening = ProjectContext.open(root, { config: this.config, log: this.log.child({ project: root }), fsStateStore: idx.fsStateStore }).catch(async (err) => {
      await idx.close();
      throw err;
    });
    try {
      const ctx = await this.opening;
      this.ctx = ctx;
      this.idx = idx;
      idx.on('state', (st) => this.emitEvent('index.state', st));
      registerBackgroundJobs(idx, this.openai, () => this.config, this.log.child({ component: 'luna' }));
      await idx.attach(ctx);
      this.backups = new BackupScheduler(ctx, () => this.config, this.log.child({ component: 'backups' }));
      this.backups.start();
      ctx.on('fs.changes', (changes) => this.emitEvent('fs.changes', changes));
      ctx.on('document.saved', (p) => this.emitEvent('document.saved', p));
      ctx.on('history.error', (err) => this.emitEvent('history.error', { message: err.message }));
      ctx.on('watcher.degraded', (reason) => this.emitEvent('watcher.degraded', { reason }));
      ctx.on('error', (err) => this.log.error({ err }, 'project error'));
      const words = ctx.scan.documents.filter((d) => d.type === 'chapter' && d.isCurrentManuscript).reduce((a, d) => a + d.wordCount, 0);
      await this.registry.upsert({
        id: ctx.id,
        path: ctx.root,
        title: ctx.manifest.title,
        ...(ctx.manifest.author ? { author: ctx.manifest.author } : {}),
        lastOpened: new Date().toISOString(),
        wordCount: words,
      });
      this.emitEvent('project.opened', { id: ctx.id, title: ctx.manifest.title, path: ctx.root });
      return ctx;
    } finally {
      this.opening = null;
    }
  }

  async closeProject(): Promise<void> {
    if (!this.ctx) return;
    const ctx = this.ctx;
    this.ctx = null;
    const idx = this.idx;
    this.idx = null;
    this.backups?.stop();
    this.backups = null;
    await ctx.close();
    await idx?.close();
    this.emit('event', { type: 'project.closed', payload: { id: ctx.id } });
  }
}

export class NoProjectError extends Error {
  readonly code = 'NO_PROJECT';
  constructor() {
    super('No project is open');
  }
}
