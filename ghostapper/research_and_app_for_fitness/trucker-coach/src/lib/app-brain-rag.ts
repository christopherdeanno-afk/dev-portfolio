import crypto from "node:crypto";
import fs from "node:fs/promises";
import path from "node:path";

import { openai } from "@ai-sdk/openai";
import { generateObject } from "ai";
import OpenAI from "openai";
import { z } from "zod";

import { chunkTextWithLines } from "@/lib/chunking";
import {
  appBrainStats,
  clearAppBrainIndex,
  insertAppBrainChunks,
  listAllAppBrainChunks,
  type AppBrainChunkRow,
  type StoredAppBrainChunk,
} from "@/lib/db";

export type RetrievedAppBrainChunk = {
  sourcePath: string;
  startLine: number;
  endLine: number;
  content: string;
  score: number;
};

const EMBEDDING_MODEL = process.env.COACH_EMBEDDING_MODEL ?? "text-embedding-3-small";
const RERANK_MODEL = process.env.COACH_APP_BRAIN_RERANK_MODEL ?? "gpt-4.1-mini";
const MAX_FILE_BYTES = Number(process.env.APP_BRAIN_MAX_FILE_BYTES ?? 2_000_000);
const PREFILTER_K = Number(process.env.APP_BRAIN_PREFILTER_K ?? 18);
const TOP_K = Number(process.env.APP_BRAIN_TOP_K ?? 6);
const SKIP_DIRS = new Set([".git", ".next", "node_modules", "dist", "build", ".local", ".venv", "venv", "coverage"]);
const INCLUDE_EXTS = new Set([".ts", ".tsx", ".js", ".mjs", ".md", ".txt", ".css", ".json"]);

function appBrainRootDir(): string {
  const configured = process.env.APP_BRAIN_ROOT_DIR;
  if (configured && configured.trim().length > 0) {
    return path.resolve(configured);
  }
  return path.resolve(process.cwd());
}

function clipText(text: string, maxLength: number): string {
  if (text.length <= maxLength) {
    return text;
  }
  return `${text.slice(0, maxLength - 3)}...`;
}

function chunkId(sourcePath: string, fileMtime: number, chunkIndex: number): string {
  return crypto
    .createHash("sha256")
    .update(`app-brain|${sourcePath}|${fileMtime}|${chunkIndex}`)
    .digest("hex");
}

async function listAppBrainFiles(): Promise<string[]> {
  const root = appBrainRootDir();
  const stack = [root];
  const files: string[] = [];

  while (stack.length > 0) {
    const current = stack.pop();
    if (!current) {
      continue;
    }

    const entries = await fs.readdir(current, { withFileTypes: true });
    for (const entry of entries) {
      const fullPath = path.join(current, entry.name);

      if (entry.isDirectory()) {
        if (entry.name.startsWith(".") || SKIP_DIRS.has(entry.name)) {
          continue;
        }
        stack.push(fullPath);
        continue;
      }

      if (!entry.isFile()) {
        continue;
      }

      const ext = path.extname(entry.name).toLowerCase();
      if (!INCLUDE_EXTS.has(ext)) {
        continue;
      }

      const stat = await fs.stat(fullPath);
      if (stat.size > MAX_FILE_BYTES) {
        continue;
      }

      files.push(fullPath);
    }
  }

  return files.sort();
}

async function embedBatch(client: OpenAI, texts: string[]): Promise<number[][]> {
  const response = await client.embeddings.create({
    model: EMBEDDING_MODEL,
    input: texts,
  });
  return response.data.map((item) => item.embedding);
}

function cosineSimilarity(a: number[], b: number[]): number {
  if (a.length !== b.length) {
    return -1;
  }

  let dot = 0;
  let normA = 0;
  let normB = 0;
  for (let i = 0; i < a.length; i += 1) {
    dot += a[i] * b[i];
    normA += a[i] * a[i];
    normB += b[i] * b[i];
  }

  if (normA === 0 || normB === 0) {
    return -1;
  }

  return dot / (Math.sqrt(normA) * Math.sqrt(normB));
}

async function rerankCandidates(
  query: string,
  candidates: Array<StoredAppBrainChunk & { score: number }>
): Promise<number[]> {
  if (candidates.length === 0) {
    return [];
  }

  const schema = z.object({
    indices: z.array(z.number().int()).max(candidates.length),
  });

  const snippets = candidates
    .map(
      (chunk, index) =>
        `[${index}] ${chunk.sourcePath}:${chunk.startLine}-${chunk.endLine}\n${clipText(chunk.content, 900)}`
    )
    .join("\n\n");

  const prompt = [
    "You are a reranker for app capability context.",
    "Given a user query and snippets from the app codebase, rank snippet indices by relevance.",
    "Prefer snippets that explain app behavior, routes, data flow, settings, and UI controls.",
    "Return only valid indices in descending relevance.",
    "",
    `Query: ${query}`,
    "",
    "Snippets:",
    snippets,
  ].join("\n");

  const { object } = await generateObject({
    model: openai(RERANK_MODEL),
    schema,
    prompt,
    temperature: 0,
  });

  return object.indices;
}

export async function rebuildAppBrainIndex(apiKey: string): Promise<{ indexedFiles: number; chunkCount: number }> {
  const files = await listAppBrainFiles();
  const client = new OpenAI({ apiKey });
  const baseDir = appBrainRootDir();

  clearAppBrainIndex();

  let indexedFiles = 0;
  let chunkCount = 0;

  for (const filePath of files) {
    const stat = await fs.stat(filePath);
    const sourcePath = path.relative(baseDir, filePath) || path.basename(filePath);
    const fileMtime = Math.trunc(stat.mtimeMs);
    const content = await fs.readFile(filePath, "utf8");
    const chunks = chunkTextWithLines(content);

    if (chunks.length === 0) {
      continue;
    }

    const rows: AppBrainChunkRow[] = [];
    const batchSize = 24;

    for (let i = 0; i < chunks.length; i += batchSize) {
      const batchChunks = chunks.slice(i, i + batchSize);
      const embeddings = await embedBatch(client, batchChunks.map((chunk) => chunk.content));

      for (let j = 0; j < batchChunks.length; j += 1) {
        const chunkMeta = batchChunks[j];
        rows.push({
          id: chunkId(sourcePath, fileMtime, chunkMeta.chunkIndex),
          sourcePath,
          fileMtime,
          chunkIndex: chunkMeta.chunkIndex,
          startLine: chunkMeta.startLine,
          endLine: chunkMeta.endLine,
          content: chunkMeta.content,
          embedding: embeddings[j],
        });
      }
    }

    insertAppBrainChunks(rows);
    indexedFiles += 1;
    chunkCount += rows.length;
  }

  return { indexedFiles, chunkCount };
}

export async function retrieveAppBrainContext(
  query: string,
  apiKey: string,
  options?: { topK?: number; prefilterK?: number }
): Promise<RetrievedAppBrainChunk[]> {
  const cleanedQuery = query.trim();
  if (!cleanedQuery) {
    return [];
  }

  const allChunks = listAllAppBrainChunks();
  if (allChunks.length === 0) {
    throw new Error("App Brain index is empty. Click Reindex App Brain.");
  }

  const client = new OpenAI({ apiKey });
  const [queryEmbedding] = await embedBatch(client, [cleanedQuery]);

  const scored = allChunks
    .map((chunk) => ({
      ...chunk,
      score: cosineSimilarity(queryEmbedding, chunk.embedding),
    }))
    .sort((a, b) => b.score - a.score);

  const prefilterK = Math.max(1, options?.prefilterK ?? PREFILTER_K);
  const topK = Math.max(1, options?.topK ?? TOP_K);
  const candidates = scored.slice(0, prefilterK);
  if (candidates.length === 0) {
    return [];
  }

  let rerankedIndices: number[] = [];
  try {
    rerankedIndices = await rerankCandidates(cleanedQuery, candidates);
  } catch {
    rerankedIndices = [];
  }

  const selected: Array<StoredAppBrainChunk & { score: number }> = [];
  const used = new Set<number>();
  for (const index of rerankedIndices) {
    if (!Number.isInteger(index) || index < 0 || index >= candidates.length || used.has(index)) {
      continue;
    }
    used.add(index);
    selected.push(candidates[index]);
    if (selected.length >= topK) {
      break;
    }
  }

  if (selected.length === 0) {
    selected.push(...candidates.slice(0, topK));
  }

  return selected.map((chunk) => ({
    sourcePath: chunk.sourcePath,
    startLine: chunk.startLine,
    endLine: chunk.endLine,
    content: chunk.content,
    score: chunk.score,
  }));
}

export function formatRetrievedAppBrainChunks(chunks: RetrievedAppBrainChunk[]): string {
  if (chunks.length === 0) {
    return "";
  }

  return chunks
    .map((chunk) => {
      return [
        `File: ${chunk.sourcePath}`,
        `Lines: ${chunk.startLine}-${chunk.endLine}`,
        "Content:",
        clipText(chunk.content, 1200),
      ].join("\n");
    })
    .join("\n\n---\n\n");
}

export async function appBrainFilesSummary(): Promise<{ directory: string; fileCount: number }> {
  const files = await listAppBrainFiles();
  return {
    directory: appBrainRootDir(),
    fileCount: files.length,
  };
}

export function appBrainIndexStats(): { chunkCount: number; sourceCount: number } {
  return appBrainStats();
}
