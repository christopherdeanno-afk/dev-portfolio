import { z } from 'zod';
import { zodTextFormat } from 'openai/helpers/zod';
import type { Logger } from 'pino';
import type { Config } from '../config/config.js';
import type { IndexService } from '../index/service.js';
import { normalizeName } from '../index/entities.js';
import { parseFrontMatter } from '../model/frontmatter.js';
import type { OpenAIProvider } from './openai.js';

const SummarySchema = z.object({
  synopsis: z.string().describe('3–6 sentences: what happens, who is present, what changes'),
  scenes: z.array(z.object({ index: z.number().int(), summary: z.string() })),
  facts: z.array(z.string()).describe('Concrete facts the chapter establishes (numbers, dates, names, places, decisions) — verbatim-faithful, no speculation'),
});

const AliasSchema = z.object({
  aliases: z.array(z.object({ entity: z.string().describe('Canonical name exactly as given in the known-entities list'), alias: z.string().describe('How the text refers to them: nickname, title, epithet, surname') })),
  candidates: z.array(z.object({ name: z.string(), kind: z.enum(['character', 'location', 'technology', 'faction', 'world', 'other']), evidence: z.string() })).describe('Recurring proper nouns that are NOT in the known-entities list'),
});

/**
 * Cheap-model derived knowledge, run in the background after indexing:
 * chapter synopses (navigation + AI project card) and alias/candidate
 * extraction (retrieval). Everything written is tagged as derived.
 */
export function registerBackgroundJobs(index: IndexService, openai: OpenAIProvider, config: () => Config, log: Logger): void {
  const db = index.db;

  index.jobs.register('summarize', async (payload) => {
    const client = await openai.get();
    if (!client) return;
    const docId = String(payload['docId']);
    const doc = index.ctx.scan.documents.find((d) => d.id === docId);
    if (!doc || doc.type !== 'chapter') return;
    const existing = db.prepare('select source_revision from summaries where target_kind = ? and target_id = ?').pluck().get('chapter', docId) as string | undefined;
    if (existing === doc.revision) return;
    const { text } = await index.ctx.fs.readText(doc.path);
    const body = parseFrontMatter(text).body.slice(0, 120_000);
    const res = await client.responses.parse({
      model: config().ai.models.fast,
      instructions: 'You summarize novel chapters for the author\'s own reference. Be concrete and faithful to the text; never invent. Scenes are separated by *** lines.',
      input: `Chapter: ${doc.title}\n\n${body}`,
      text: { format: zodTextFormat(SummarySchema, 'summary') },
      store: false,
    });
    const out = res.output_parsed;
    if (!out) return;
    db.prepare('insert or replace into summaries(target_kind, target_id, source_revision, model, text, created) values (?, ?, ?, ?, ?, ?)').run('chapter', docId, doc.revision, config().ai.models.fast, JSON.stringify(out), new Date().toISOString());
    // derived facts (tier follows the chapter; extracted_by marks provenance)
    db.prepare("delete from facts where doc_id = ? and extracted_by = 'luna'").run(docId);
    const ins = db.prepare('insert into facts(id, entity_id, text, doc_id, doc_revision, chunk_id, tier, extracted_by) values (?, NULL, ?, ?, ?, NULL, ?, ?)');
    out.facts.slice(0, 40).forEach((f, i) => ins.run(`${docId}:luna:${i}`, f, docId, doc.revision, doc.tier, 'luna'));
    log.debug({ doc: doc.title }, 'summarized');
  });

  index.jobs.register('aliases', async (payload) => {
    const client = await openai.get();
    if (!client) return;
    const docId = String(payload['docId']);
    const doc = index.ctx.scan.documents.find((d) => d.id === docId);
    if (!doc || doc.type !== 'chapter') return;
    const known = db.prepare('select id, name, kind from entities').all() as { id: string; name: string; kind: string }[];
    if (!known.length) return;
    const { text } = await index.ctx.fs.readText(doc.path);
    const body = parseFrontMatter(text).body.slice(0, 120_000);
    const res = await client.responses.parse({
      model: config().ai.models.fast,
      instructions: 'Extract how a chapter refers to known entities (nicknames, titles, epithets) and list recurring proper nouns that are not yet known. Only include aliases actually used in the text.',
      input: `Known entities:\n${known.map((k) => `- ${k.name} (${k.kind})`).join('\n')}\n\nChapter: ${doc.title}\n\n${body}`,
      text: { format: zodTextFormat(AliasSchema, 'aliases') },
      store: false,
    });
    const out = res.output_parsed;
    if (!out) return;
    const byName = new Map(known.map((k) => [normalizeName(k.name), k.id]));
    const insAlias = db.prepare("insert or ignore into entity_aliases(alias_norm, entity_id, source) values (?, ?, 'extracted')");
    const upCand = db.prepare('insert into entity_candidates(name_norm, name, kind_guess, count, first_doc_id) values (?, ?, ?, 1, ?) on conflict(name_norm) do update set count = count + 1');
    db.transaction(() => {
      for (const a of out.aliases) {
        const id = byName.get(normalizeName(a.entity));
        const norm = normalizeName(a.alias);
        if (!id || norm.length < 3 || norm.split(' ').length > 4) continue;
        // never learn an alias that is itself another entity's canonical name
        if (byName.has(norm) && byName.get(norm) !== id) continue;
        insAlias.run(norm, id);
      }
      for (const c of out.candidates) {
        const norm = normalizeName(c.name);
        if (!norm || byName.has(norm) || c.kind === 'other') continue;
        upCand.run(norm, c.name, c.kind, docId);
      }
    })();
    log.debug({ doc: doc.title, aliases: out.aliases.length, candidates: out.candidates.length }, 'aliases extracted');
  });

  // enqueue after each sync for changed chapters
  index.on('synced', () => {
    if (!config().ai.backgroundJobs) return;
    for (const d of index.ctx.scan.documents) {
      if (d.type !== 'chapter') continue;
      const done = db.prepare('select source_revision from summaries where target_kind = ? and target_id = ?').pluck().get('chapter', d.id) as string | undefined;
      if (done !== d.revision) {
        index.jobs.enqueue('summarize', d.id, { docId: d.id }, 3, 5000);
        index.jobs.enqueue('aliases', d.id, { docId: d.id }, 3, 5000);
      }
    }
  });
}

export function chapterSummary(index: IndexService, docId: string): z.infer<typeof SummarySchema> | null {
  const row = db(index).prepare('select text, source_revision as rev from summaries where target_kind = ? and target_id = ?').get('chapter', docId) as { text: string; rev: string } | undefined;
  if (!row) return null;
  try {
    return JSON.parse(row.text) as z.infer<typeof SummarySchema>;
  } catch {
    return null;
  }
}
const db = (i: IndexService) => i.db;
