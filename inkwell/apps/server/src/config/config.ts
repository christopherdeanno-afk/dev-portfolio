import fs from 'node:fs/promises';
import path from 'node:path';
import YAML from 'yaml';
import { z } from 'zod';
import { appFiles, expandHome, xdgPaths } from './xdg.js';
import { writeFileAtomic } from '../fs/atomic.js';

export const ConfigSchema = z.object({
  version: z.literal(1).default(1),
  server: z
    .object({
      port: z.number().int().min(1024).max(65535).default(4747),
      openBrowser: z.boolean().default(true),
    })
    .prefault({}),
  projects: z
    .object({ defaultRoot: z.string().default('~/Documents/Novels') })
    .prefault({}),
  ai: z
    .object({
      models: z
        .object({
          primary: z.string().default('gpt-6-astra'),
          fast: z.string().default('gpt-6-luna'),
          embedding: z.string().default('text-embedding-3-large'),
        })
        .prefault({}),
      embeddingDims: z.number().int().default(1536),
      reasoningEffort: z.enum(['low', 'medium', 'high', 'xhigh', 'max']).default('medium'),
      writeMode: z
        .union([z.literal('propose'), z.object({ direct: z.array(z.string()) })])
        .default({ direct: ['notes', 'scratchpad', 'decisions'] }),
      context: z
        .object({
          verbatimTokens: z.number().int().default(250_000),
          seedHits: z.number().int().default(12),
        })
        .prefault({}),
      investigation: z
        .object({ maxSteps: z.number().int().default(25), maxSeconds: z.number().int().default(120) })
        .prefault({}),
      backgroundJobs: z.boolean().default(true),
    })
    .prefault({}),
  history: z.object({ location: z.enum(['project', 'xdg']).default('project') }).prefault({}),
  reconcile: z.object({ intervalSeconds: z.number().int().min(5).default(30) }).prefault({}),
  backups: z
    .object({
      enabled: z.boolean().default(true),
      everyHours: z.number().default(6),
      keepDaily: z.number().int().default(14),
      keepWeekly: z.number().int().default(8),
    })
    .prefault({}),
  trash: z.object({ retentionDays: z.number().int().default(30) }).prefault({}),
  editor: z
    .object({
      fontFamily: z.string().default('"Iowan Old Style", "Palatino Linotype", "Book Antiqua", Georgia, serif'),
      fontSize: z.number().default(18),
      lineHeight: z.number().default(1.7),
      width: z.string().default('72ch'),
      spellcheck: z.boolean().default(true),
      autosaveMs: z.number().int().default(1500),
    })
    .prefault({}),
  theme: z.object({ accent: z.string().default('#8b2635') }).prefault({}),
  tools: z.object({ extraPaths: z.array(z.string()).default([]) }).prefault({}),
  mcp: z
    .object({
      enabled: z.boolean().default(false),
      port: z.number().int().min(1024).max(65535).default(4748),
      exposeWriteTools: z.boolean().default(true),
      maxResultChars: z.number().int().default(200_000),
      rateLimitPerMinute: z.number().int().default(60),
    })
    .prefault({}),
});
export type Config = z.infer<typeof ConfigSchema>;

export async function loadConfig(): Promise<Config> {
  const files = appFiles(xdgPaths());
  let raw: unknown = {};
  try {
    raw = YAML.parse(await fs.readFile(files.configFile, 'utf8')) ?? {};
  } catch (err) {
    if ((err as NodeJS.ErrnoException).code !== 'ENOENT') throw err;
  }
  const cfg = ConfigSchema.parse(raw);
  cfg.projects.defaultRoot = expandHome(cfg.projects.defaultRoot);
  return cfg;
}

export async function saveConfig(cfg: Config): Promise<void> {
  const files = appFiles(xdgPaths());
  await fs.mkdir(path.dirname(files.configFile), { recursive: true });
  await writeFileAtomic(files.configFile, YAML.stringify(cfg), { mode: 0o600 });
}

/**
 * Load the OpenAI API key from the environment or the secrets file.
 * The value is returned only to the caller; it must never be logged or serialized.
 */
export async function loadOpenAIKey(): Promise<{ key: string | null; warning?: string }> {
  const fromEnv = process.env['OPENAI_API_KEY'];
  if (fromEnv && fromEnv.trim()) return { key: fromEnv.trim() };
  const files = appFiles(xdgPaths());
  try {
    const st = await fs.stat(files.secretsFile);
    const text = await fs.readFile(files.secretsFile, 'utf8');
    const m = /^\s*(?:export\s+)?OPENAI_API_KEY\s*=\s*["']?([^"'\r\n]+)["']?\s*$/m.exec(text);
    const key = m?.[1]?.trim() ?? null;
    const perms = st.mode & 0o777;
    const warning =
      perms & 0o077 ? `${files.secretsFile} is readable by other users (mode ${perms.toString(8)}); chmod 600 it.` : undefined;
    return warning ? { key, warning } : { key };
  } catch (err) {
    if ((err as NodeJS.ErrnoException).code === 'ENOENT') return { key: null };
    throw err;
  }
}
