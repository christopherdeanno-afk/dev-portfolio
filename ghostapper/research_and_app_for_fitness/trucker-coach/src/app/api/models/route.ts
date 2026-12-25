import OpenAI from "openai";

import { getProfile } from "@/lib/db";
import { filterCoachModels, preferredModelOrder, resolveActiveModel } from "@/lib/models";

export const runtime = "nodejs";

export async function GET(): Promise<Response> {
  const apiKey = process.env.OPENAI_API_KEY;
  if (!apiKey) {
    return Response.json(
      { error: "Missing OPENAI_API_KEY. Add it to .env.local before loading models." },
      { status: 400 }
    );
  }

  try {
    const client = new OpenAI({ apiKey });
    const page = await client.models.list();
    const modelIds = page.data.map((model) => model.id);
    const models = filterCoachModels(modelIds);
    const profile = getProfile();
    const activeModel = resolveActiveModel(profile);

    return Response.json({
      models,
      recommended: preferredModelOrder(models),
      activeModel,
    });
  } catch (error) {
    return Response.json(
      {
        error: error instanceof Error ? error.message : "Failed to load available models.",
      },
      { status: 500 }
    );
  }
}

