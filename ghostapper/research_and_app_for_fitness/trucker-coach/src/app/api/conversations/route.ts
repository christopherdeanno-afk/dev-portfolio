import { z } from "zod";

import { createConversation, getOrCreatePrimaryConversation, listConversations } from "@/lib/db";

export const runtime = "nodejs";

const createSchema = z.object({
  title: z.string().max(80).optional(),
});

export async function GET(): Promise<Response> {
  const conversations = listConversations(100);
  const primary = conversations[0] ?? getOrCreatePrimaryConversation();
  const finalList = conversations.length > 0 ? conversations : [primary];

  return Response.json({
    activeConversationId: primary.id,
    conversations: finalList,
  });
}

export async function POST(request: Request): Promise<Response> {
  const parsed = createSchema.safeParse(await request.json().catch(() => ({})));
  if (!parsed.success) {
    return Response.json({ error: "Invalid conversation payload." }, { status: 400 });
  }

  const conversation = createConversation(parsed.data.title);
  return Response.json({ conversation });
}

