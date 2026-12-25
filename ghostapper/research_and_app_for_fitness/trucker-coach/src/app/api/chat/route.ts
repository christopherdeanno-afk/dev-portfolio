import { generateText, type ModelMessage } from "ai";
import { openai } from "@ai-sdk/openai";
import { z } from "zod";

import { buildAppBrainContext, profileCoverage } from "@/lib/app-brain";
import { formatRetrievedAppBrainChunks, retrieveAppBrainContext } from "@/lib/app-brain-rag";
import { buildChatSystemPrompt, citationCatalog } from "@/lib/coach";
import {
  addChatMessage,
  coachMemoryStats,
  ensureConversation,
  getProfile,
  listCoachLogs,
  listConversationMessages,
  listRecentMessagesExcludingConversation,
  researchStats,
} from "@/lib/db";
import { resolveActiveModel } from "@/lib/models";
import { ensureResearchIndexed, retrieveRelevantChunks } from "@/lib/research";

export const runtime = "nodejs";
export const maxDuration = 60;

const requestSchema = z.object({
  conversationId: z.string().min(1).max(128),
  message: z.string().min(1).max(5000),
  helpMode: z.boolean().optional(),
});

export async function POST(request: Request): Promise<Response> {
  const apiKey = process.env.OPENAI_API_KEY;
  if (!apiKey) {
    return Response.json(
      { error: "Missing OPENAI_API_KEY. Add it to .env.local before chatting." },
      { status: 400 }
    );
  }

  const parsed = requestSchema.safeParse(await request.json().catch(() => ({})));
  if (!parsed.success) {
    return Response.json({ error: "Invalid chat payload." }, { status: 400 });
  }

  const conversation = ensureConversation(parsed.data.conversationId);
  const userMessage = parsed.data.message.trim();
  const helpMode = Boolean(parsed.data.helpMode);
  if (!userMessage) {
    return Response.json({ error: "Message cannot be empty." }, { status: 400 });
  }

  addChatMessage({
    conversationId: conversation.id,
    role: "user",
    content: userMessage,
  });

  await ensureResearchIndexed(apiKey);
  const retrieved = await retrieveRelevantChunks(userMessage, apiKey, 8);

  const profile = getProfile();
  const modelName = resolveActiveModel(profile);
  const memoryStats = coachMemoryStats(conversation.id);
  const sourceStats = researchStats();
  const filledProfile = profileCoverage(profile);

  const appBrainContext = buildAppBrainContext({
    message: userMessage,
    liveState: {
      ...memoryStats,
      activeConversationId: conversation.id,
      activeModel: modelName,
      sourceCount: sourceStats.sourceCount,
      chunkCount: sourceStats.chunkCount,
      profileFieldsSet: filledProfile.set,
      profileFieldsTotal: filledProfile.total,
    },
  });
  let appBrainSourceContext: string | undefined;
  if (helpMode) {
    try {
      const appSourceChunks = await retrieveAppBrainContext(userMessage, apiKey);
      appBrainSourceContext = formatRetrievedAppBrainChunks(appSourceChunks);
    } catch (error) {
      return Response.json(
        {
          error: error instanceof Error ? error.message : "Could not retrieve App Brain context.",
        },
        { status: 400 }
      );
    }
  }

  const currentConversationHistory = listConversationMessages(conversation.id, 32);
  const historicalMemory = listRecentMessagesExcludingConversation(conversation.id, 10);
  const system = buildChatSystemPrompt({
    profile,
    logs: listCoachLogs(7),
    currentConversationHistory,
    historicalMemory,
    chunks: retrieved,
    appBrainContext,
    appBrainSourceContext,
    helpMode,
  });

  const conversationMessages: ModelMessage[] = currentConversationHistory.slice(-18).map((message) => ({
    role: message.role === "assistant" ? "assistant" : "user",
    content: message.content,
  }));

  const { text } = await generateText({
    model: openai(modelName),
    system,
    messages: conversationMessages,
    temperature: 0.2,
  });

  const assistantMessage = addChatMessage({
    conversationId: conversation.id,
    role: "assistant",
    content: text.trim(),
  });

  const sourceCatalog =
    retrieved.length > 0
      ? citationCatalog(retrieved)
      : "none retrieved this turn (response based on doctrine/current+historical memory)";

  return Response.json({
    conversationId: conversation.id,
    assistantMessage,
    sourceCatalog,
  });
}
