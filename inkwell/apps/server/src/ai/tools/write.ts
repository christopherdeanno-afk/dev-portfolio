import { z } from 'zod';
import { newId, slugify, type DocumentType } from '@inkwell/shared';
import { parseFrontMatter, serializeFrontMatter } from '../../model/frontmatter.js';
import { ProposalService, type Edit } from '../proposals.js';
import { exportBook, PresetSchema } from '../../publishing/export.js';
import { ToolError, type ToolContext, type ToolRegistry } from './registry.js';

const EditSchema = z.union([
  z.object({ find: z.string().min(1).describe('Exact existing text to replace (must be unique in the document; include enough context)'), replace: z.string().describe('Replacement text (empty string deletes)') }),
  z.object({ range: z.object({ from: z.number().int().min(0), to: z.number().int().min(0) }), replace: z.string() }).describe('Character-offset replacement; offsets are into the full file text as returned by read_document without range/scene'),
  z.object({ insertAt: z.number().int().min(0), text: z.string() }).describe('Insert at a character offset (e.g. the cursor offset from the editor state)'),
  z.object({ fullText: z.string() }).describe('Replace the whole file (must include the front matter block)'),
]);

const DIRECT_OK_ALWAYS = new Set(['scratchpad/inbox']);
/** Can this client write directly to this path, or must it propose? Governed by writeMode.direct; chapters are included when the author allows `books`. */
function canWriteDirect(tc: ToolContext, relPath: string, type?: DocumentType): boolean {
  const section = relPath.split('/')[0] ?? '';
  const sub = relPath.split('/').slice(0, 2).join('/');
  if (DIRECT_OK_ALWAYS.has(sub)) return true;
  if (tc.writeMode === 'propose') return false;
  return tc.writeMode.direct.some((s) => section === s || relPath.startsWith(s.replace(/\/$/, '') + '/'));
}

export function registerWriteTools(reg: ToolRegistry): void {
  reg.register({
    name: 'propose_edit',
    description:
      "Propose a change to an existing document. The author sees a diff and accepts or rejects it — nothing is written until they do (unless the author enabled direct writes for that section, in which case the change is applied atomically and remains undoable). Always call read_document first and pass its `revision`; use `find` anchors with enough surrounding text to be unique. For 'continue from here' use insertAt with the editor cursor offset. Keep manuscript edits scoped to what was asked; do not rewrite surrounding prose.",
    input: z.object({
      ref: z.string().describe('Document id or path'),
      baseRevision: z.string().describe('revision from read_document'),
      edits: z.array(EditSchema).min(1),
      rationale: z.string().optional().describe('One or two sentences for the author: what changed and why'),
    }),
    annotations: { readOnlyHint: false, destructiveHint: false, idempotentHint: false },
    progressLabel: (a) => `Drafting a change to ${a.ref.split('/').pop()}…`,
    handler: async (tc, a) => {
      const doc = tc.ctx.scan.documents.find((d) => d.id === a.ref || d.path === a.ref);
      if (!doc) throw new ToolError('NOT_FOUND', `No document ${a.ref}`);
      const svc = new ProposalService(tc.index.db, tc.ctx);
      const direct = canWriteDirect(tc, doc.path, doc.type);
      const p = await svc.create({ path: doc.path, baseRevision: a.baseRevision, edits: a.edits as Edit[], client: tc.client, ...(a.rationale ? { rationale: a.rationale } : {}), ...(tc.conversationId ? { convId: tc.conversationId } : {}), ...(tc.messageId ? { messageId: tc.messageId } : {}) });
      tc.progress?.(direct ? `Applying change to ${doc.title}…` : `Proposal ready for ${doc.title}`);
      if (direct) {
        const r = await svc.accept(p.id);
        return { proposalId: p.id, applied: true, path: doc.path, revision: r.revision, note: 'Applied directly (author-authorized section). The change is in history and undoable.' };
      }
      const before = (p.baseText ?? '').length;
      const after = (p.proposedText ?? '').length;
      return { proposalId: p.id, applied: false, path: doc.path, state: 'pending', charsDelta: after - before, note: 'The author must accept this proposal in Inkwell before it takes effect. Do not assume it was applied.' };
    },
  });

  reg.register({
    name: 'create_document',
    description:
      'Create a new document: a note, research note, story-bible entry (character, location, technology, world, faction), timeline event, outline (section "outlines", or "books/<book>/outlines" for a book-specific outline — never inside manuscripts/), scratchpad item — or a chapter, with section "books/<book>/manuscripts/<version>" (it is appended to that manuscript; the manuscript manifest updates itself). Sections the author allows are written directly; otherwise a proposal is created. Provide a good title and, for bible entries, `name`, `aliases`, and `status: provisional` unless the author said it is canon.',
    input: z.object({
      section: z.string().describe('Project-relative directory, e.g. "notes", "bible/characters", "bible/technology", "timeline/events", "scratchpad", "research", "outlines", or "books/<book>/manuscripts/<version>" for a chapter'),
      type: z.enum(['note', 'research', 'character', 'location', 'technology', 'world', 'faction', 'event', 'outline', 'scratch', 'inbox', 'chapter', 'custom']),
      title: z.string().min(1),
      body: z.string().describe('Markdown body'),
      frontMatter: z.record(z.string(), z.unknown()).optional().describe('Extra front matter: name, aliases, status, when, sort, participants, related…'),
    }),
    annotations: { readOnlyHint: false, destructiveHint: false },
    progressLabel: (a) => `Creating “${a.title}”…`,
    handler: async (tc, a) => {
      // Tolerate bare bible subsection names: "world" → "bible/world", "characters" → "bible/characters".
      const BARE_BIBLE: Record<string, string> = { characters: 'bible/characters', character: 'bible/characters', locations: 'bible/locations', places: 'bible/locations', technology: 'bible/technology', tech: 'bible/technology', world: 'bible/world', factions: 'bible/factions', organizations: 'bible/factions', governance: 'bible/governance' };
      const rawDir = tc.ctx.fs.normalize(a.section);
      const dir = BARE_BIBLE[rawDir.toLowerCase()] ?? rawDir;
      if (dir === 'conversations' || dir.startsWith('conversations/')) throw new ToolError('NOT_ALLOWED', 'Cannot create files in conversations/ with this tool');
      if (dir.startsWith('books/')) {
        const msDir = /^books\/[^/]+\/manuscripts\/[^/]+$/.test(dir);
        if (a.type !== 'chapter' || !msDir) throw new ToolError('NOT_ALLOWED', 'In books/, only type "chapter" may be created, and only inside books/<book>/manuscripts/<version>/');
        if (!(await tc.ctx.fs.exists(`${dir}/manuscript.yaml`))) throw new ToolError('NOT_FOUND', `No manuscript at ${dir}`, 'Use list_structure to see the books and manuscript versions.');
      }
      if (a.type === 'chapter' && !dir.startsWith('books/')) throw new ToolError('NOT_ALLOWED', 'Chapters must be created inside books/<book>/manuscripts/<version>/');
      let rel = `${dir}/${slugify(a.title)}.md`;
      let n = 2;
      while (await tc.ctx.fs.exists(rel)) rel = `${dir}/${slugify(a.title)}-${n++}.md`;
      const fm: Record<string, unknown> = {
        id: newId(idKind(a.type)),
        type: a.type,
        title: a.title,
        created: new Date().toISOString(),
        ...(a.frontMatter ?? {}),
        createdBy: tc.client === 'chatgpt-mcp' ? 'chatgpt' : 'inkwell-ai',
        ...(tc.conversationId ? { conversation: tc.conversationId } : {}),
      };
      if (['character', 'location', 'technology', 'world', 'faction'].includes(a.type) && fm['status'] === undefined) fm['status'] = 'provisional';
      if (a.type === 'chapter' && fm['number'] === undefined) {
        const nums = tc.ctx.scan.documents.filter((d) => d.type === 'chapter' && d.path.startsWith(dir + '/')).map((d) => d.number ?? 0);
        fm['number'] = nums.length ? Math.max(...nums) + 1 : 1;
        if (fm['status'] === undefined) fm['status'] = 'draft';
      }
      const text = serializeFrontMatter(fm, a.body);
      if (canWriteDirect(tc, rel, a.type)) {
        const r = await tc.ctx.saveText(rel, text, { baseRevision: null, actor: 'ai', immediate: true, meta: { op: 'create', summary: `ai create: ${rel}`, ...(tc.conversationId ? { conversation: tc.conversationId } : {}), ...(tc.messageId ? { message: tc.messageId } : {}) } });
        await tc.ctx.rescan();
        return { created: true, path: r.path, id: fm['id'], revision: r.revision, tier: fm['status'] === 'provisional' ? 'notes' : undefined, note: 'Created directly (author-authorized section).' };
      }
      // proposal for a new file: represent as fullText against a non-existent base
      const svc = new ProposalService(tc.index.db, tc.ctx);
      // create an empty placeholder is destructive; instead store the proposal with baseRevision "new"
      const id = newId('proposal');
      tc.index.db
        .prepare('insert into proposals(id, conv_id, message_id, path, base_revision, edits, rationale, state, created, client) values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)')
        .run(id, tc.conversationId ?? null, tc.messageId ?? null, rel, 'new', JSON.stringify([{ fullText: text }]), `Create ${a.type}: ${a.title}`, 'pending', new Date().toISOString(), tc.client);
      void svc;
      return { created: false, proposalId: id, path: rel, note: 'Proposed; the author must accept it in Inkwell.' };
    },
  });

  reg.register({
    name: 'revert_document',
    description:
      'Restore a document to an earlier revision from get_revision_history — use when the author says "undo that", "put it back", "go back to the version before…". The current content is not lost: the revert is itself a new commit. Needs read_document\'s current `revision` as baseRevision. Follows the same propose/direct policy as other writes.',
    input: z.object({ ref: z.string().describe('Document id or path'), commit: z.string().describe('Commit hash to restore, from get_revision_history'), baseRevision: z.string() }),
    annotations: { readOnlyHint: false, destructiveHint: true },
    progressLabel: (a) => `Restoring an earlier version of “${a.ref}”…`,
    handler: async (tc, a) => {
      const doc = tc.ctx.scan.documents.find((d) => d.id === a.ref || d.path === a.ref);
      if (!doc) throw new ToolError('NOT_FOUND', `No document ${a.ref}`);
      if (!/^[0-9a-f]{7,40}$/.test(a.commit)) throw new ToolError('NOT_FOUND', `No revision ${a.commit}`);
      const text = await tc.ctx.history.show(a.commit, doc.path);
      if (canWriteDirect(tc, doc.path, doc.type)) {
        const r = await tc.ctx.saveText(doc.path, text, { baseRevision: a.baseRevision, actor: 'ai', immediate: true, meta: { op: 'restore', summary: `ai revert: ${doc.path} → ${a.commit.slice(0, 7)}`, ...(tc.conversationId ? { conversation: tc.conversationId } : {}), ...(tc.messageId ? { message: tc.messageId } : {}) } });
        await tc.ctx.rescan();
        return { reverted: true, path: doc.path, revision: r.revision, restoredFrom: a.commit };
      }
      const svc = new ProposalService(tc.index.db, tc.ctx);
      const p = await svc.create({ path: doc.path, baseRevision: a.baseRevision, edits: [{ fullText: text }], rationale: `Revert to ${a.commit.slice(0, 7)}`, client: tc.client, ...(tc.conversationId ? { convId: tc.conversationId } : {}), ...(tc.messageId ? { messageId: tc.messageId } : {}) });
      return { reverted: false, proposalId: p.id, note: 'Proposed; the author must accept it.' };
    },
  });

  reg.register({
    name: 'export_project',
    description:
      'Export the book to a file the author can download: docx, epub, pdf, markdown, or plain txt. Use when the author says "export", "give me a DOCX/EPUB", "make a backup", "give me the manuscript as a file". The result includes a download link to give them. Requires pandoc for docx/epub/pdf; markdown and txt always work.',
    input: z.object({
      format: z.enum(['markdown', 'txt', 'docx', 'epub', 'pdf']),
      book: z.string().optional().describe('Book id or slug; defaults to the current book'),
      manuscript: z.string().optional().describe('Manuscript version id or "current"'),
    }),
    annotations: { readOnlyHint: false, destructiveHint: false, idempotentHint: true },
    progressLabel: (a) => `Exporting ${a.format.toUpperCase()}…`,
    handler: async (tc, a) => {
      if (!tc.extTools) throw new ToolError('NOT_ALLOWED', 'Export is only available from inside the app', undefined);
      tc.progress?.(`Exporting ${a.format.toUpperCase()}…`);
      const preset = PresetSchema.parse({ name: `AI ${a.format.toUpperCase()} export`, format: a.format, ...(a.book ? { book: a.book } : {}), manuscript: a.manuscript ?? 'current' });
      const res = await exportBook(tc.ctx, tc.extTools, preset, (m) => tc.progress?.(m));
      return { outputPath: res.outputPath, bytes: res.bytes, downloadUrl: `/api/publishing/download?path=${encodeURIComponent(res.outputPath)}`, warnings: res.warnings, note: 'Give the author the downloadUrl as a link; the file is saved under exports/ in the project.' };
    },
  });

  reg.register({
    name: 'update_front_matter',
    description: 'Change metadata of a document (status, aliases, tags, related, synopsis, pov, number…) without touching its body. Follows the same propose/direct policy as propose_edit.',
    input: z.object({ ref: z.string(), baseRevision: z.string(), patch: z.record(z.string(), z.unknown()).describe('Keys to set; use null to remove a key') }),
    annotations: { readOnlyHint: false, destructiveHint: false, idempotentHint: true },
    handler: async (tc, a) => {
      const doc = tc.ctx.scan.documents.find((d) => d.id === a.ref || d.path === a.ref);
      if (!doc) throw new ToolError('NOT_FOUND', `No document ${a.ref}`);
      if ('id' in a.patch || 'type' in a.patch) throw new ToolError('NOT_ALLOWED', 'id and type cannot be changed');
      const { text } = await tc.ctx.fs.readText(doc.path);
      const parsed = parseFrontMatter(text);
      const fm = { ...parsed.data };
      for (const [k, v] of Object.entries(a.patch)) {
        if (v === null) delete fm[k];
        else fm[k] = v;
      }
      const next = serializeFrontMatter(fm, parsed.body);
      const svc = new ProposalService(tc.index.db, tc.ctx);
      const p = await svc.create({ path: doc.path, baseRevision: a.baseRevision, edits: [{ fullText: next }], rationale: `Metadata: ${Object.keys(a.patch).join(', ')}`, client: tc.client, ...(tc.conversationId ? { convId: tc.conversationId } : {}), ...(tc.messageId ? { messageId: tc.messageId } : {}) });
      if (canWriteDirect(tc, doc.path, doc.type)) {
        const r = await svc.accept(p.id);
        await tc.ctx.rescan();
        return { applied: true, path: doc.path, revision: r.revision };
      }
      return { applied: false, proposalId: p.id, note: 'Proposed; awaiting the author.' };
    },
  });

  reg.register({
    name: 'record_decision',
    description:
      "Record a decision the AUTHOR has stated (accepted), explicitly rejected, or left open, as a file in decisions/ with provenance to this conversation. Use when the author says things like 'let's go with X', 'no, we're not doing Y', or 'leave that open for now'. Do not record your own suggestions as accepted.",
    input: z.object({
      title: z.string().min(1),
      status: z.enum(['accepted', 'rejected', 'open']),
      body: z.string().describe('The decision, alternatives considered, rationale; quote the author where useful'),
      related: z.array(z.string()).optional().describe('Entity/document ids this concerns'),
      supersedes: z.string().optional().describe('Decision id this replaces'),
    }),
    annotations: { readOnlyHint: false, destructiveHint: false },
    progressLabel: (a) => `Recording decision: ${a.title}…`,
    handler: async (tc, a) => {
      const date = new Date().toISOString().slice(0, 10);
      let rel = `decisions/${date}-${slugify(a.title)}.md`;
      let n = 2;
      while (await tc.ctx.fs.exists(rel)) rel = `decisions/${date}-${slugify(a.title)}-${n++}.md`;
      const fm: Record<string, unknown> = {
        id: newId('decision'),
        type: 'decision',
        title: a.title,
        created: new Date().toISOString(),
        status: a.status,
        ...(a.status !== 'open' ? { decidedAt: new Date().toISOString() } : {}),
        sources: tc.conversationId ? [{ conversation: tc.conversationId, ...(tc.messageId ? { message: tc.messageId } : {}) }] : [],
        ...(a.related?.length ? { related: a.related } : {}),
        ...(a.supersedes ? { supersedes: a.supersedes } : {}),
        recordedBy: tc.client === 'chatgpt-mcp' ? 'chatgpt' : 'inkwell-ai',
      };
      const r = await tc.ctx.saveText(rel, serializeFrontMatter(fm, a.body), { baseRevision: null, actor: 'ai', immediate: true, meta: { op: 'create', summary: `record decision (${a.status}): ${a.title}`, ...(tc.conversationId ? { conversation: tc.conversationId } : {}), ...(tc.messageId ? { message: tc.messageId } : {}) } });
      await tc.ctx.rescan();
      if (a.supersedes) {
        const old = tc.ctx.scan.documents.find((d) => d.id === a.supersedes);
        if (old) {
          const { text, revision } = await tc.ctx.fs.readText(old.path);
          const p = parseFrontMatter(text);
          await tc.ctx.saveText(old.path, serializeFrontMatter({ ...p.data, status: 'superseded', supersededBy: fm['id'] }, p.body), { baseRevision: revision, actor: 'ai', immediate: true, meta: { op: 'save', summary: `supersede decision: ${old.title}` } });
          await tc.ctx.rescan();
        }
      }
      return { path: r.path, id: fm['id'], revision: r.revision, tier: a.status === 'accepted' ? 'decision-accepted' : a.status === 'rejected' ? 'rejected' : 'decision-open' };
    },
  });

  reg.register({
    name: 'create_inbox_item',
    description: 'Drop a quick capture into the Inbox (scratchpad/inbox/): an idea, a fragment, a question to triage later. Always written directly; never canon. Use when the author says "note this for later" or when working from ChatGPT away from the desk.',
    input: z.object({ title: z.string().min(1), body: z.string(), source: z.enum(['paste', 'voice', 'file', 'note-app', 'email', 'unknown']).optional() }),
    annotations: { readOnlyHint: false, destructiveHint: false },
    progressLabel: (a) => `Adding “${a.title}” to the inbox…`,
    handler: async (tc, a) => {
      const stamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 16);
      let rel = `scratchpad/inbox/${stamp}-${slugify(a.title)}.md`;
      let n = 2;
      while (await tc.ctx.fs.exists(rel)) rel = `scratchpad/inbox/${stamp}-${slugify(a.title)}-${n++}.md`;
      const fm = { id: newId('inbox'), type: 'inbox', title: a.title, created: new Date().toISOString(), captured: new Date().toISOString(), source: a.source ?? (tc.client === 'chatgpt-mcp' ? 'note-app' : 'paste'), triage: 'untriaged', filedTo: [], via: tc.client };
      const r = await tc.ctx.saveText(rel, serializeFrontMatter(fm, a.body), { baseRevision: null, actor: 'ai', immediate: true, meta: { op: 'create', summary: `inbox: ${a.title}`, ...(tc.conversationId ? { conversation: tc.conversationId } : {}) } });
      await tc.ctx.rescan();
      return { path: r.path, id: fm.id };
    },
  });

  reg.register({
    name: 'rename_document',
    description:
      "Rename a document: sets a new title and renames the file to match (same folder; a leading number prefix like '09-' is preserved). Use when a document was created with a wrong or misleading name — e.g. a chapter saved as 'outline'. Follows the same direct/propose policy as other writes.",
    input: z.object({
      ref: z.string().describe('Document id or path'),
      title: z.string().min(1).describe('New title; the filename is slugified from it'),
    }),
    annotations: { readOnlyHint: false, destructiveHint: false },
    progressLabel: (a) => `Renaming “${a.ref}”…`,
    handler: async (tc, a) => {
      const doc = tc.ctx.scan.documents.find((d) => d.id === a.ref || d.path === a.ref);
      if (!doc) throw new ToolError('NOT_FOUND', `No document ${a.ref}`);
      if (!canWriteDirect(tc, doc.path, doc.type)) throw new ToolError('NOT_ALLOWED', `Renaming is not author-authorized in section "${doc.path.split('/')[0]}"`);
      const dir = doc.path.includes('/') ? doc.path.slice(0, doc.path.lastIndexOf('/')) : '';
      const prefix = /^(\d+-)/.exec(doc.path.split('/').pop() ?? '')?.[1] ?? '';
      const rel = `${dir ? dir + '/' : ''}${prefix}${slugify(a.title)}.md`;
      const { text, revision } = await tc.ctx.fs.readText(doc.path);
      const p = parseFrontMatter(text);
      const newText = p.hasFrontMatter ? serializeFrontMatter({ ...p.data, title: a.title }, p.body) : text;
      if (rel !== doc.path) {
        if (await tc.ctx.fs.exists(rel)) throw new ToolError('CONFLICT', `${rel} already exists`);
        await tc.ctx.fs.move(doc.path, rel);
      }
      const r = await tc.ctx.saveText(rel, newText, { baseRevision: revision, actor: 'ai', immediate: true, meta: { op: 'rename', summary: `rename: ${doc.title} → ${a.title}`, ...(tc.conversationId ? { conversation: tc.conversationId } : {}) } });
      await tc.ctx.rescan();
      return { renamed: true, oldPath: doc.path, path: r.path, title: a.title, revision: r.revision, note: 'Applied directly; recorded in history and undoable.' };
    },
  });
}

function idKind(type: string): Parameters<typeof newId>[0] {
  const map: Record<string, Parameters<typeof newId>[0]> = { note: 'note', research: 'research', character: 'character', location: 'location', technology: 'technology', world: 'world', faction: 'faction', event: 'event', outline: 'outline', scratch: 'scratch', inbox: 'inbox', chapter: 'chapter' };
  return map[type] ?? 'custom';
}
