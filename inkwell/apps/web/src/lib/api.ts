/** Typed client for the local Inkwell API. All requests carry the client header the origin guard expects. */

export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    message: string,
    readonly body: Record<string, unknown> = {},
  ) {
    super(message);
  }
}

export class RevisionConflict extends ApiError {
  readonly currentRevision: string | null;
  readonly currentText: string | null;
  constructor(body: Record<string, unknown>) {
    super(409, 'REVISION_CONFLICT', String(body['message'] ?? 'Revision conflict'), body);
    this.currentRevision = (body['current'] as string | null) ?? null;
    this.currentText = (body['currentText'] as string | null) ?? null;
  }
}

async function request<T>(method: string, url: string, body?: unknown): Promise<T> {
  const res = await fetch(url, {
    method,
    headers: { 'X-Inkwell-Client': '1', ...(body !== undefined ? { 'Content-Type': 'application/json' } : {}) },
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });
  if (res.status === 204) return undefined as T;
  const text = await res.text();
  const json = text ? (JSON.parse(text) as Record<string, unknown>) : {};
  if (!res.ok) {
    if (json['error'] === 'REVISION_CONFLICT') throw new RevisionConflict(json);
    throw new ApiError(res.status, String(json['error'] ?? 'ERROR'), String(json['message'] ?? res.statusText), json);
  }
  return json as T;
}

const q_ = (v?: string) => (v ? `?q=${encodeURIComponent(v)}` : '');
const qs = (params: Record<string, string | undefined>) => {
  const e = Object.entries(params).filter(([, v]) => v !== undefined);
  return e.length ? '?' + e.map(([k, v]) => `${encodeURIComponent(k)}=${encodeURIComponent(String(v))}`).join('&') : '';
};
const q = (params: Record<string, string | number | undefined>) =>
  '?' +
  Object.entries(params)
    .filter(([, v]) => v !== undefined)
    .map(([k, v]) => `${encodeURIComponent(k)}=${encodeURIComponent(String(v))}`)
    .join('&');

// ---- types mirrored from the server ----
export interface RegistryEntry {
  id: string;
  path: string;
  title: string;
  author?: string;
  lastOpened?: string;
  wordCount?: number;
  status?: string;
  available: boolean;
}
export interface ChapterSummary {
  id: string;
  path: string;
  title: string;
  number: number | null;
  status: string;
  wordCount: number;
}
export interface ManuscriptSummary {
  slug: string;
  path: string;
  manifest: { id: string; name: string; created: string; basedOn?: string; notes?: string; chapters: string[] };
  isCurrent: boolean;
  chapters: ChapterSummary[];
  wordCount: number;
}
export interface BookSummary {
  slug: string;
  path: string;
  manifest: { id: string; title: string; subtitle?: string; order?: number; status: string; currentManuscript?: string; targetWords?: number };
  manuscripts: ManuscriptSummary[];
}
export interface DocSummary {
  id: string;
  path: string;
  type: string;
  section: string;
  subsection: string;
  title: string;
  status: string | null;
  tier: string;
  bookId: string | null;
  manuscriptId: string | null;
  isCurrentManuscript: boolean;
  number: number | null;
  wordCount: number;
  revision: string;
  warnings: string[];
  frontMatter: Record<string, unknown>;
}
export interface ProjectSummary {
  id: string;
  root: string;
  manifest: { inkwell: number; id: string; title: string; author?: string; created: string; currentBook?: string; sections: { path: string; label?: string; icon?: string }[] };
  books: BookSummary[];
  documents: DocSummary[];
  assets: { path: string; size: number }[];
  warnings: string[];
  history: { location: string };
}
export interface TreeEntry {
  name: string;
  path: string;
  kind: 'file' | 'dir';
  size: number;
  doc: { id: string; type: string; title: string; tier: string; wordCount: number; status: string | null } | null;
}
export interface RevisionInfo {
  hash: string;
  date: string;
  subject: string;
  actor: string;
  op: string;
  conversation?: string;
  proposal?: string;
  path?: string;
}
export interface ConversationSummary {
  id: string;
  path: string;
  title: string;
  created?: string;
  updated?: string;
  archived: boolean;
  messageCount: number;
  lastMessagePreview?: string;
  forkedFrom?: { conversation: string; message: string };
}
export interface Message {
  role: 'user' | 'assistant' | 'system';
  meta: { id: string; ts: string; model?: string; responseId?: string; usage?: { input: number; output: number }; attachments?: string[]; proposal?: string; event?: string };
  text: string;
  sources?: { kind: string; path?: string; id?: string; title?: string; headingPath?: string; revision?: string; tier?: string; messageId?: string }[];
  investigation?: { tool: string; summary: string }[];
}
export interface Transcript {
  path: string;
  revision: string;
  frontMatter: { id: string; title: string; created?: string; archived: boolean; pinned: string[]; excluded: string[]; model?: string; forkedFrom?: { conversation: string; message: string } };
  messages: Message[];
  warnings: string[];
}
export interface TrashEntry {
  trashPath: string;
  originalPath: string;
  deletedAt: string;
  actor: string;
  kind: 'file' | 'dir';
}
export interface OpenAIStatus {
  configured: boolean;
  warning: string | null;
  missingModels: string[];
  modelsChecked: boolean;
}
export interface AppConfig {
  server: { port: number; openBrowser: boolean };
  projects: { defaultRoot: string };
  ai: { models: { primary: string; fast: string; embedding: string }; reasoningEffort: string; writeMode: unknown; backgroundJobs: boolean };
  editor: { fontFamily: string; fontSize: number; lineHeight: number; width: string; spellcheck: boolean; autosaveMs: number };
  theme: { accent: string };
  reconcile: { intervalSeconds: number };
  history: { location: string };
  mcp: { enabled: boolean; port: number; exposeWriteTools: boolean; maxResultChars: number; rateLimitPerMinute: number };
  backups: { enabled: boolean; everyHours: number; keepDaily: number; keepWeekly: number };
}

export interface SearchScope {
  kinds?: string[];
  books?: string[];
  manuscripts?: string[];
  sections?: string[];
  conversations?: string[] | boolean;
  authority?: 'current' | 'historical' | 'any';
  entities?: string[];
  dateRange?: { from?: string; to?: string };
  excludePaths?: string[];
  dialogue?: boolean;
}
export interface SearchHit {
  chunkId: string;
  docId: string;
  path: string;
  title: string;
  type: string;
  headingPath: string;
  tier: string;
  isCurrent: boolean;
  bookId: string | null;
  manuscriptId: string | null;
  revision: string;
  charRange: [number, number];
  text: string;
  score: number;
  why: string[];
  messageId?: string;
  messageTs?: string;
  stale: boolean;
}
export interface SearchResult {
  hits: SearchHit[];
  entities: { id: string; name: string; kind: string }[];
  query: string;
  tookMs: number;
  candidates: number;
}
export interface IndexState {
  stats: { documents: number; chunks: number; messages: number; entities: number; pendingEmbeddings: number };
  jobs: { pending: number; running: number; failed: number; byKind: Record<string, number> };
  embeddings: 'ready' | 'indexing' | 'unavailable';
  lastSyncMs: number;
}

export type ProposalState = 'pending' | 'accepted' | 'rejected' | 'superseded' | 'conflict';
export interface Proposal {
  id: string;
  convId: string | null;
  messageId: string | null;
  path: string;
  baseRevision: string;
  edits: unknown[];
  rationale: string | null;
  state: ProposalState;
  created: string;
  resolved: string | null;
  resultRevision: string | null;
  client: string;
  proposedText?: string;
  baseText?: string;
  currentRevision?: string;
  stale?: boolean;
}

export interface McpStatus {
  enabled: boolean;
  running: boolean;
  port: number;
  hasToken: boolean;
  tools: { name: string; readOnly: boolean }[];
  requests: number;
  lastRequestAt: string | null;
  lastError: string | null;
}

export interface PlannedDocWire {
  id: string;
  sourceId: string;
  sourceRel: string;
  role: string;
  confidence: number;
  reason: string;
  include: boolean;
  dest: string;
  type: string;
  title: string;
  frontMatter: Record<string, unknown>;
  book?: string;
  number?: number;
  splitFrom?: { heading: string; level: number };
  warnings: string[];
  words: number;
  binary: boolean;
}
export interface ImportPlanWire {
  id: string;
  source: string;
  createdAt: string;
  books: { title: string; slug: string; versions: string[] }[];
  docs: PlannedDocWire[];
  warnings: string[];
  stats: { files: number; included: number; chapters: number; words: number };
}
export interface ToolStatusWire {
  id: string;
  label: string;
  optional: boolean;
  installHint: string;
  detected: { path: string; version: string; capabilities: string[]; ok: boolean; note?: string } | null;
  checkedAt: string;
}

export interface Preset {
  id?: string;
  name: string;
  format: 'markdown' | 'txt' | 'html' | 'docx' | 'odt' | 'pdf' | 'epub' | 'mobi' | 'azw3';
  book?: string;
  manuscript: string;
  chapters: 'all' | string[];
  options: {
    toc: boolean;
    chapterPageBreaks: boolean;
    numberChapters: boolean;
    sceneBreak: string;
    frontMatter: boolean;
    backMatter: boolean;
    fontFamily: string;
    fontSize: number;
    lineSpacing: number;
    pageSize: 'letter' | 'a4' | 'a5' | 'b5' | '6x9' | '5.5x8.5';
    margins: string;
    headers: boolean;
    pageNumbers: boolean;
    cover?: string;
    referenceDoc?: string;
    manuscriptFormat: boolean;
    validate: boolean;
  };
}

export interface ModelInfo {
  id: string;
  family: string;
  reasoning: boolean;
  efforts: string[];
  kind: 'chat' | 'embedding';
  cost: 1 | 2 | 3 | 4 | 5;
  note: string;
}

export const api = {
  renameProject: (b: { title?: string; author?: string }) => request<{ manifest: { title: string; author?: string } }>('PATCH', '/api/projects/current', b),
  renameBook: (b: { bookPath: string; title?: string; subtitle?: string }) => request<{ manifest: { title: string } }>('PATCH', '/api/books', b),

  models: () => request<{ models: ModelInfo[]; live: boolean }>('GET', '/api/models'),
  refreshModels: () => request<{ models: ModelInfo[]; live: boolean }>('POST', '/api/models/refresh'),

  backups: () => request<{ backups: { file: string; createdAt: string; bytes: number }[]; dir: string | null }>('GET', '/api/backups'),
  backupNow: () => request<{ backup: { file: string; createdAt: string; bytes: number } }>('POST', '/api/backups'),

  presets: () => request<{ presets: Preset[]; defaults: Preset[]; formats: Record<string, { available: boolean; needs?: string }> }>('GET', '/api/publishing/presets'),
  savePreset: (p: Preset) => request<{ preset: Preset }>('PUT', '/api/publishing/presets', p),
  compilePreview: (b: { book?: string; manuscript?: string; chapters?: string[] }) => request<{ title: string; author: string | null; words: number; chapters: { id: string; number: number | null; title: string; words: number }[]; hasFrontMatter: boolean; hasBackMatter: boolean }>('POST', '/api/publishing/preview', b),
  exportStart: (p: Preset) => request<{ job: { id: string; preset: string; state: string; progress: string; started: string } }>('POST', '/api/publishing/export', p),
  exportOutputs: () => request<{ outputs: { path: string; size: number; mtime: string; preset: string }[] }>('GET', '/api/publishing/outputs'),

  chatActive: (id: string) => request<{ active: boolean; events: import('./aiStream').AgentEvent[] }>('GET', `/api/ai/chat/${id}/active`),

  importAnalyze: (source: string, defaultBook?: string, useAi = true) => request<{ plan: ImportPlanWire; suggestedTitle: string; tools: { id: string; ok: boolean }[] }>('POST', '/api/import/analyze', { source, defaultBook, useAi }),
  importUpdate: (id: string, b: { defaultBook?: string; items?: { sourceId: string; role?: string; include?: boolean; book?: string; title?: string; splitLevel?: number | null }[]; docs?: { id: string; dest?: string; include?: boolean; title?: string }[] }) =>
    request<{ plan: ImportPlanWire }>('PUT', `/api/import/plan/${id}`, b),
  importPreview: (id: string, doc: string) => request<{ id: string; title: string; dest: string; body: string; frontMatter: Record<string, unknown> }>('GET', `/api/import/plan/${id}/preview?doc=${encodeURIComponent(doc)}`),
  importExecute: (id: string, b: { mode: 'new'; title: string; author?: string; location?: string } | { mode: 'into' }) => request<{ root: string; manifestPath: string; written: number }>('POST', `/api/import/plan/${id}/execute`, b),
  importDiscard: (id: string) => request<{ ok: true }>('DELETE', `/api/import/plan/${id}`),
  tools: () => request<{ tools: ToolStatusWire[] }>('GET', '/api/tools'),
  rescanTools: () => request<{ tools: ToolStatusWire[] }>('POST', '/api/tools/rescan'),

  mcpStatus: () => request<{ status: McpStatus; hasToken: boolean }>('GET', '/api/mcp/status'),
  mcpRotateToken: () => request<{ token: string }>('POST', '/api/mcp/token'),

  proposals: (q: { state?: ProposalState; conversation?: string; path?: string } = {}) => request<{ proposals: Proposal[] }>('GET', '/api/proposals' + qs(q as Record<string, string | undefined>)),
  proposal: (id: string) => request<Proposal>('GET', `/api/proposals/${id}`),
  acceptProposal: (id: string, finalText?: string) => request<{ path: string; revision: string }>('POST', `/api/proposals/${id}/accept`, finalText !== undefined ? { finalText } : {}),
  rejectProposal: (id: string, reason?: string) => request<{ ok: true }>('POST', `/api/proposals/${id}/reject`, reason ? { reason } : {}),
  aiTools: () => request<{ tools: { name: string; description: string; readOnly: boolean; mcp: boolean }[] }>('GET', '/api/ai/tools'),

  search: (query: string, scope: SearchScope = {}, limit = 25) => request<SearchResult>('POST', '/api/search', { query, scope, limit }),
  indexStatus: () => request<{ state: IndexState | null }>('GET', '/api/index/status'),
  rebuildIndex: () => request<{ state: IndexState }>('POST', '/api/index/rebuild'),
  entities: (q?: string) => request<{ entities: { id: string; name: string; kind: string; status: string | null; docId: string }[] }>('GET', '/api/entities' + q_(q)),
  entity: (id: string) => request<{ entity: { id: string; name: string; kind: string; status: string | null; tier: string; path: string } | null; aliases: { alias: string; source: string }[]; mentions: { docId: string; path: string; title: string; type: string; isCurrent: number; tier: string; count: number; dialogueChunks: number }[]; facts: { text: string; docId: string; tier: string; extractedBy: string }[]; evidence: SearchHit[] }>('GET', `/api/entities/${id}`),

  health: () => request<{ ok: boolean; project: string | null }>('GET', '/api/health'),
  config: () => request<{ config: AppConfig; openai: OpenAIStatus; paths: Record<string, string> }>('GET', '/api/config'),
  saveConfig: (patch: Record<string, unknown>) => request<{ config: AppConfig }>('PUT', '/api/config', patch),

  projects: () => request<{ projects: RegistryEntry[]; current: string | null }>('GET', '/api/projects'),
  currentProject: () => request<ProjectSummary | undefined>('GET', '/api/projects/current'),
  createProject: (b: { title: string; author?: string; location?: string; firstBookTitle?: string }) => request<ProjectSummary>('POST', '/api/projects', b),
  openProject: (b: { id?: string; path?: string }) => request<ProjectSummary>('POST', '/api/projects/open', b),
  closeProject: () => request<{ ok: true }>('POST', '/api/projects/close'),
  relocateProject: (id: string, path: string) => request<{ ok: true }>('POST', `/api/projects/${id}/relocate`, { path }),
  forgetProject: (id: string) => request<{ ok: true }>('DELETE', `/api/projects/${id}`),
  dirs: (path?: string) => request<{ path: string; parent: string | null; isProject: boolean; dirs: { name: string; path: string; isProject: boolean }[] }>('GET', '/api/fs/dirs' + q({ path })),
  rescan: () => request<{ documents: number; warnings: string[]; repaired: string[] }>('POST', '/api/project/rescan'),

  tree: (path = '') => request<{ path: string; entries: TreeEntry[] }>('GET', '/api/tree' + q({ path })),
  document: (path: string) => request<{ path: string; text: string; revision: string; record: DocSummary | null }>('GET', '/api/documents' + q({ path })),
  saveDocument: (b: { path: string; text: string; baseRevision?: string | null; immediate?: boolean }) => request<{ path: string; revision: string }>('PUT', '/api/documents', b),
  patchFrontMatter: (path: string, patch: Record<string, unknown>) => request<{ path: string; revision: string; frontMatter: Record<string, unknown> }>('PATCH', '/api/documents/frontmatter', { path, patch }),
  summaries: () => request<{ summaries: { docId: string; stale: boolean; synopsis: string; scenes: { index: number; summary: string }[]; facts: string[] }[] }>('GET', '/api/summaries'),
  createFile: (b: { dir: string; title: string; kind?: 'document' | 'folder'; type?: string; body?: string; frontMatter?: Record<string, unknown> }) =>
    request<{ path: string; revision: string | null }>('POST', '/api/files', b),
  moveFile: (from: string, to: string) => request<{ ok: true }>('POST', '/api/files/move', { from, to }),
  trashFile: (path: string) => request<{ ok: true }>('POST', '/api/files/trash', { path }),
  trash: () => request<{ entries: TrashEntry[] }>('GET', '/api/trash'),
  restoreTrash: (trashPath: string, to?: string) => request<{ path: string }>('POST', '/api/trash/restore', { trashPath, to }),

  history: (path: string) => request<{ path: string; revisions: RevisionInfo[] }>('GET', '/api/history' + q({ path })),
  projectHistory: (limit = 200) => request<{ revisions: RevisionInfo[] }>('GET', '/api/history/project' + q({ limit })),
  showRevision: (commit: string, path: string) => request<{ text: string }>('GET', '/api/history/show' + q({ commit, path })),
  restoreRevision: (b: { commit: string; path: string; pathAtCommit?: string; baseRevision?: string | null }) => request<{ path: string; revision: string }>('POST', '/api/history/restore', b),

  createChapter: (b: { manuscriptPath: string; title: string; number?: number; body?: string; insertAfterId?: string }) => request<{ path: string; id: string; revision: string }>('POST', '/api/chapters', b),
  reorderChapters: (manuscriptPath: string, chapters: string[]) => request<{ chapters: string[] }>('PUT', '/api/manuscripts/order', { manuscriptPath, chapters }),
  duplicateManuscript: (b: { bookPath: string; fromManuscriptPath: string; name: string; setCurrent?: boolean }) => request<{ path: string; id: string }>('POST', '/api/manuscripts/duplicate', b),
  setCurrentManuscript: (bookPath: string, manuscriptId: string) => request<{ ok: true }>('POST', '/api/manuscripts/current', { bookPath, manuscriptId }),
  compareManuscripts: (a: string, b: string) => request<{ pairs: { a: string | null; b: string | null; title: string; reason: string }[] }>('GET', '/api/manuscripts/compare' + q({ a, b })),
  createBook: (title: string, setCurrent = false) => request<{ path: string; id: string; manuscriptPath: string }>('POST', '/api/books', { title, setCurrent }),

  conversations: () => request<{ conversations: ConversationSummary[] }>('GET', '/api/conversations'),
  conversation: (id: string) => request<Transcript>('GET', `/api/conversations/${id}`),
  createConversation: (b: { title?: string; pinned?: string[] } = {}) => request<ConversationSummary>('POST', '/api/conversations', b),
  updateConversation: (id: string, patch: { title?: string; archived?: boolean; pinned?: string[]; excluded?: string[]; model?: string }) => request<{ ok: true }>('PATCH', `/api/conversations/${id}`, patch),
  forkConversation: (id: string, messageId: string, title?: string) => request<ConversationSummary>('POST', `/api/conversations/${id}/fork`, { messageId, title }),
  deleteConversation: (id: string) => request<{ ok: true }>('DELETE', `/api/conversations/${id}`),
  appendMessage: (id: string, b: { role?: 'user' | 'system'; text: string; attachments?: string[] }) => request<Message>('POST', `/api/conversations/${id}/messages`, b),
};
