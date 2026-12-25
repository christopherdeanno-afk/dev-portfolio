import { generateText } from "ai";
import { openai } from "@ai-sdk/openai";
import { z } from "zod";

import { buildAppBrainContext, profileCoverage } from "@/lib/app-brain";
import { buildTodayPrompt, citationCatalog } from "@/lib/coach";
import {
  coachMemoryStats,
  getOrCreatePrimaryConversation,
  getProfile,
  listCoachLogs,
  listConversationMessages,
  listRecentMessagesExcludingConversation,
  researchStats,
} from "@/lib/db";
import { resolveActiveModel } from "@/lib/models";
import { ensureResearchIndexed, retrieveRelevantChunks } from "@/lib/research";

export const runtime = "nodejs";

const requestSchema = z.object({
  minutesAvailable: z.number().int().min(5).max(600),
  dollarsAvailable: z.number().min(0).max(1000),
  location: z.string().min(1).max(200),
  equipment: z.string().min(1).max(300),
  focus: z.string().min(1).max(300),
  conversationId: z.string().min(1).max(128).optional(),
});

export async function POST(request: Request): Promise<Response> {
  const apiKey = process.env.OPENAI_API_KEY;
  if (!apiKey) {
    return Response.json(
      { error: "Missing OPENAI_API_KEY. Add it to .env.local before generating a plan." },
      { status: 400 }
    );
  }

  const parsed = requestSchema.safeParse(await request.json());
  if (!parsed.success) {
    return Response.json({ error: "Invalid plan request." }, { status: 400 });
  }

  const data = parsed.data;

  await ensureResearchIndexed(apiKey);
  const retrievalQuery = [
    `Focus: ${data.focus}`,
    `Location: ${data.location}`,
    `Equipment: ${data.equipment}`,
    `Budget: ${data.dollarsAvailable}`,
    `Minutes available: ${data.minutesAvailable}`,
  ].join("\n");

  const chunks = await retrieveRelevantChunks(retrievalQuery, apiKey, 8);

  const profile = getProfile();
  const modelName = resolveActiveModel(profile);
  const activeConversationId = parsed.data.conversationId ?? getOrCreatePrimaryConversation().id;
  const memoryStats = coachMemoryStats(activeConversationId);
  const sourceStats = researchStats();
  const filledProfile = profileCoverage(profile);
  const appBrainContext = buildAppBrainContext({
    message: `today plan ${data.focus} ${data.location} ${data.equipment}`,
    liveState: {
      ...memoryStats,
      activeConversationId,
      activeModel: modelName,
      sourceCount: sourceStats.sourceCount,
      chunkCount: sourceStats.chunkCount,
      profileFieldsSet: filledProfile.set,
      profileFieldsTotal: filledProfile.total,
    },
  });

  const prompt = buildTodayPrompt({
    profile,
    logs: listCoachLogs(7),
    currentConversationHistory: listConversationMessages(activeConversationId, 24),
    historicalMemory: listRecentMessagesExcludingConversation(activeConversationId, 10),
    chunks,
    appBrainContext,
    context: data,
  });

  const { text } = await generateText({
    model: openai(modelName),
    prompt,
    temperature: 0.1,
  });

  const sourceCatalog =
    chunks.length > 0
      ? citationCatalog(chunks)
      : "none retrieved this turn (guidance based on doctrine/profile/log history)";
  const withEvidence = `${text.trim()}\n\nSource catalog:\n${sourceCatalog}`;
  return Response.json({ plan: withEvidence });
}
