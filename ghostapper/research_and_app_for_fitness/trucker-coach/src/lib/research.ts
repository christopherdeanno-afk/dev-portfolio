import crypto from "node:crypto";
import fs from "node:fs/promises";
import path from "node:path";
import OpenAI from "openai";

import { chunkTextWithLines } from "@/lib/chunking";
import {
  hasSourceAtMtime,
  insertChunks,
  listAllChunks,
  removeChunksForSource,
  type ResearchChunkRow,
} from "@/lib/db";

export type RetrievedChunk = {
  id: string;
  sourcePath: string;
  startLine: number;
  endLine: number;
  content: string;
  score: number;
};

const EMBEDDING_MODEL = process.env.COACH_EMBEDDING_MODEL ?? "text-embedding-3-small";
const MAX_FILE_BYTES = Number(process.env.RESEARCH_MAX_FILE_BYTES ?? 2_500_000);
const MIN_SCORE = Number(process.env.COACH_MIN_RETRIEVAL_SCORE ?? 0.12);
const MIN_STRONG_CHUNKS = 3;
const SKIP_DIRS = new Set([".git", ".next", "node_modules", "dist", "build", ".venv", "venv"]);

function sourcePriorityBoost(sourcePath: string): number {
  const normalized = sourcePath.toLowerCase();
  const base = path.basename(normalized);

  if (base.includes("fitnessai one")) {
    return 0.06;
  }
  if (base.includes("diet bs 2.0")) {
    return 0.05;
  }
  if (base.includes("diet bs")) {
    return 0.04;
  }
  if (base.includes("economic lies")) {
    return 0.03;
  }
  if (normalized.includes("scientific_papers")) {
    return 0.02;
  }
  return 0;
}

function researchDir(): string {
  const configured = process.env.RESEARCH_DOCS_DIR;
  if (configured && configured.trim().length > 0) {
    return path.resolve(configured);
  }
  return path.resolve(process.cwd(), "..");
}

function chunkId(sourcePath: string, fileMtime: number, chunkIndex: number): string {
  return crypto
    .createHash("sha256")
    .update(`${sourcePath}|${fileMtime}|${chunkIndex}`)
    .digest("hex");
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

async function listResearchFiles(): Promise<string[]> {
  const dir = researchDir();
  const appRoot = path.resolve(process.cwd());
  const stack = [dir];
  const files: string[] = [];

  while (stack.length > 0) {
    const currentDir = stack.pop();
    if (!currentDir) {
      continue;
    }

    const entries = await fs.readdir(currentDir, { withFileTypes: true });
    for (const entry of entries) {
      const fullPath = path.join(currentDir, entry.name);
      const resolved = path.resolve(fullPath);

      if (entry.isDirectory()) {
        if (entry.name.startsWith(".") || SKIP_DIRS.has(entry.name)) {
          continue;
        }
        // Avoid recursively indexing the application itself when docs dir defaults to parent.
        if (resolved === appRoot || resolved.startsWith(`${appRoot}${path.sep}`)) {
          continue;
        }
        stack.push(fullPath);
        continue;
      }

      if (!entry.isFile()) {
        continue;
      }

      const lower = entry.name.toLowerCase();
      if (!lower.endsWith(".txt") && !lower.endsWith(".md")) {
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

export async function ensureResearchIndexed(apiKey: string): Promise<{ indexedFiles: number }> {
  const files = await listResearchFiles();
  const client = new OpenAI({ apiKey });
  const baseDir = researchDir();

  let indexedFiles = 0;

  for (const filePath of files) {
    const stat = await fs.stat(filePath);
    const fileMtime = Math.trunc(stat.mtimeMs);
    const sourcePath = path.relative(baseDir, filePath) || path.basename(filePath);

    if (hasSourceAtMtime(sourcePath, fileMtime)) {
      continue;
    }

    removeChunksForSource(sourcePath);

    const content = await fs.readFile(filePath, "utf8");
    const chunks = chunkTextWithLines(content);
    if (chunks.length === 0) {
      continue;
    }

    const rows: ResearchChunkRow[] = [];
    const batchSize = 32;

    for (let i = 0; i < chunks.length; i += batchSize) {
      const batchChunks = chunks.slice(i, i + batchSize);
      const embeddings = await embedBatch(client, batchChunks.map((chunk) => chunk.content));

      for (let j = 0; j < batchChunks.length; j += 1) {
        const chunkMeta = chunks[i + j];
        rows.push({
          id: chunkId(sourcePath, fileMtime, chunkMeta.chunkIndex),
          sourcePath,
          fileMtime,
          chunkIndex: chunkMeta.chunkIndex,
          startLine: chunkMeta.startLine,
          endLine: chunkMeta.endLine,
          content: batchChunks[j].content,
          embedding: embeddings[j],
        });
      }
    }

    insertChunks(rows);
    indexedFiles += 1;
  }

  return { indexedFiles };
}

export async function retrieveRelevantChunks(
  query: string,
  apiKey: string,
  topK = 8,
  minScore = MIN_SCORE
): Promise<RetrievedChunk[]> {
  const cleanedQuery = query.trim();
  if (!cleanedQuery) {
    return [];
  }

  const allChunks = listAllChunks();
  if (allChunks.length === 0) {
    return [];
  }

  const client = new OpenAI({ apiKey });
  const [queryEmbedding] = await embedBatch(client, [cleanedQuery]);

  const scored = allChunks
    .map((chunk) => ({
      ...chunk,
      score: cosineSimilarity(queryEmbedding, chunk.embedding) + sourcePriorityBoost(chunk.sourcePath),
    }))
    .sort((a, b) => b.score - a.score)
    .slice(0, topK);

  const strong = scored.filter((chunk) => chunk.score >= minScore);
  const selected = strong.length >= MIN_STRONG_CHUNKS ? strong : scored;

  return selected.map((chunk) => ({
    id: chunk.id,
    sourcePath: chunk.sourcePath,
    startLine: chunk.startLine,
    endLine: chunk.endLine,
    content: chunk.content,
    score: chunk.score,
  }));
}

export async function researchFilesSummary(): Promise<{ directory: string; files: string[] }> {
  const files = await listResearchFiles();
  return {
    directory: researchDir(),
    files,
  };
}
