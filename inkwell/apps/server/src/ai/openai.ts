import OpenAI from 'openai';
import type { Logger } from 'pino';
import type { Config } from '../config/config.js';
import { loadOpenAIKey } from '../config/config.js';
import type { Embedder } from '../index/embeddings.js';

/**
 * Process-wide OpenAI client holder. The key is loaded on demand and lives only
 * inside the SDK client. Nothing here is ever serialized to the browser.
 */
export class OpenAIProvider {
  private client: OpenAI | null = null;
  private checked = false;
  private verifiedModels: Set<string> | null = null;

  constructor(
    private config: () => Config,
    private log: Logger,
  ) {}

  async available(): Promise<boolean> {
    return (await this.get()) !== null;
  }

  async get(): Promise<OpenAI | null> {
    if (this.client || this.checked) return this.client;
    this.checked = true;
    const { key, warning } = await loadOpenAIKey();
    if (warning) this.log.warn(warning);
    if (!key) return null;
    this.client = new OpenAI({ apiKey: key, maxRetries: 2, timeout: 120_000 });
    return this.client;
  }

  /** Re-read the key (after the user edits secrets.env). */
  reset(): void {
    this.client = null;
    this.checked = false;
    this.verifiedModels = null;
  }

  /** Verify configured model ids exist for this account; returns the ones that do not. */
  /** Live model ids (cached for the process lifetime; `reset()` clears). */
  async listModelIds(): Promise<Set<string> | null> {
    const client = await this.get();
    if (!client) return null;
    if (!this.verifiedModels) {
      try {
        const ids = new Set<string>();
        for await (const m of client.models.list()) ids.add(m.id);
        this.verifiedModels = ids;
      } catch (err) {
        this.log.warn({ err: (err as Error).message }, 'could not list models');
        return null;
      }
    }
    return this.verifiedModels;
  }

  async verifyModels(): Promise<{ missing: string[]; checked: boolean }> {
    const client = await this.get();
    if (!client) return { missing: [], checked: false };
    try {
      if (!this.verifiedModels) {
        const ids = new Set<string>();
        for await (const m of client.models.list()) ids.add(m.id);
        this.verifiedModels = ids;
      }
      const c = this.config().ai;
      const wanted = [c.models.primary, c.models.fast, c.models.embedding];
      return { missing: wanted.filter((m) => !this.verifiedModels!.has(m)), checked: true };
    } catch (err) {
      this.log.warn({ err: (err as Error).message }, 'could not list models');
      return { missing: [], checked: false };
    }
  }

  embedder(): Embedder | null {
    const cfg = this.config().ai;
    const provider = this;
    return {
      model: cfg.models.embedding,
      dims: cfg.embeddingDims,
      async embed(texts: string[]): Promise<Float32Array[]> {
        const client = await provider.get();
        if (!client) throw new Error('OpenAI API key not configured');
        const out: Float32Array[] = [];
        // API accepts up to 2048 inputs per call; keep batches modest to bound request size
        for (let i = 0; i < texts.length; i += 64) {
          const batch = texts.slice(i, i + 64).map((t) => t.slice(0, 32_000));
          const res = await client.embeddings.create({ model: cfg.models.embedding, input: batch, dimensions: cfg.embeddingDims, encoding_format: 'float' });
          const sorted = [...res.data].sort((a, b) => a.index - b.index);
          for (const d of sorted) out.push(Float32Array.from(d.embedding));
        }
        return out;
      },
    };
  }
}
