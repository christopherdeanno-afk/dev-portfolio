import type Database from 'better-sqlite3';

/** Anything that turns texts into vectors. The OpenAI implementation lives in ai/openai.ts; tests use a deterministic fake. */
export interface Embedder {
  readonly model: string;
  readonly dims: number;
  embed(texts: string[]): Promise<Float32Array[]>;
}

/** Deterministic hashing embedder for tests and offline mode — not semantically meaningful. */
export class HashEmbedder implements Embedder {
  readonly model = 'hash-test';
  constructor(readonly dims = 64) {}
  async embed(texts: string[]): Promise<Float32Array[]> {
    return texts.map((t) => {
      const v = new Float32Array(this.dims);
      for (const w of t.toLowerCase().split(/\W+/).filter(Boolean)) {
        let h = 2166136261;
        for (let i = 0; i < w.length; i++) h = (h ^ w.charCodeAt(i)) * 16777619;
        v[Math.abs(h) % this.dims] = (v[Math.abs(h) % this.dims] ?? 0) + 1;
      }
      let n = 0;
      for (const x of v) n += x * x;
      n = Math.sqrt(n) || 1;
      for (let i = 0; i < v.length; i++) v[i] = v[i]! / n;
      return v;
    });
  }
}

/**
 * Embeds pending chunks in batches with a content-hash cache, writing into
 * chunk_vec with the metadata the search filters need.
 */
export class EmbeddingIndexer {
  constructor(
    private db: Database.Database,
    private embedder: Embedder,
  ) {}

  /** Returns the number of chunks embedded. */
  async embedPending(limit = 128): Promise<number> {
    const pending = this.db
      .prepare(
        `select c.id, c.text, c.text_hash as textHash, c.doc_id as docId, c.doc_revision as docRevision,
                d.tier, d.is_current as isCurrent, d.type, d.book_id as bookId, d.manuscript_id as manuscriptId
         from chunks c join documents d on d.id = c.doc_id
         left join chunk_vec v on v.chunk_id = c.id
         where v.chunk_id is null limit ?`,
      )
      .all(limit) as { id: string; text: string; textHash: string; docId: string; docRevision: string; tier: string; isCurrent: number; type: string; bookId: string | null; manuscriptId: string | null }[];
    if (!pending.length) return 0;

    const { AUTHORITY_TIERS } = await import('@inkwell/shared');
    const getCache = this.db.prepare('select vector from embedding_cache where text_hash = ? and model = ? and dims = ?').pluck();
    const putCache = this.db.prepare('insert or ignore into embedding_cache(text_hash, model, dims, vector) values (?, ?, ?, ?)');
    const insVec = this.db.prepare(
      'insert or replace into chunk_vec(chunk_id, embedding, tier_weight, is_current, doc_type, book_id, manuscript_id, doc_id, doc_revision) values (?, ?, ?, ?, ?, ?, ?, ?, ?)',
    );

    const vectors = new Map<string, Float32Array>();
    const toEmbed: typeof pending = [];
    for (const p of pending) {
      const cached = getCache.get(p.textHash, this.embedder.model, this.embedder.dims) as Buffer | undefined;
      if (cached) vectors.set(p.id, new Float32Array(cached.buffer, cached.byteOffset, cached.byteLength / 4));
      else toEmbed.push(p);
    }
    // de-duplicate identical texts within the batch
    const uniq = new Map<string, string>();
    for (const p of toEmbed) if (!uniq.has(p.textHash)) uniq.set(p.textHash, p.text);
    if (uniq.size) {
      const hashes = [...uniq.keys()];
      const vecs = await this.embedder.embed(hashes.map((h) => uniq.get(h)!));
      const byHash = new Map(hashes.map((h, i) => [h, vecs[i]!]));
      this.db.transaction(() => {
        for (const [h, v] of byHash) putCache.run(h, this.embedder.model, this.embedder.dims, Buffer.from(v.buffer, v.byteOffset, v.byteLength));
      })();
      for (const p of toEmbed) vectors.set(p.id, byHash.get(p.textHash)!);
    }

    this.db.transaction(() => {
      for (const p of pending) {
        const v = vectors.get(p.id);
        if (!v) continue;
        // chunk may have been replaced by a newer revision while we were embedding
        if (!this.db.prepare('select 1 from chunks where id = ?').get(p.id)) continue;
        insVec.run(p.id, v, AUTHORITY_TIERS[p.tier as keyof typeof AUTHORITY_TIERS] ?? 0.5, BigInt(p.isCurrent), p.type, p.bookId ?? '', p.manuscriptId ?? '', p.docId, p.docRevision);
      }
    })();
    return pending.length;
  }

  async embedQuery(text: string): Promise<Float32Array> {
    return (await this.embedder.embed([text]))[0]!;
  }
}
