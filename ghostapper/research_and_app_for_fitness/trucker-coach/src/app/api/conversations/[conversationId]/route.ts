import { z } from "zod";

import { getConversation, listConversationMessages } from "@/lib/db";

export const runtime = "nodejs";

const paramsSchema = z.object({
  conversationId: z.string().min(1).max(128),
});

export async function GET(
  _request: Request,
  context: { params: Promise<{ conversationId: string }> }
): Promise<Response> {
  const parsed = paramsSchema.safeParse(await context.params);
  if (!parsed.success) {
    return Response.json({ error: "Invalid conversation id." }, { status: 400 });
  }

  const conversation = getConversation(parsed.data.conversationId);
  if (!conversation) {
    return Response.json({ error: "Conversation not found." }, { status: 404 });
  }

  const messages = listConversationMessages(parsed.data.conversationId, 400);
  return Response.json({ conversation, messages });
}

