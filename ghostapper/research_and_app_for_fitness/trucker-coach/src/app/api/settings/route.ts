import { z } from "zod";

import { getProfile, upsertProfile } from "@/lib/db";
import { coerceModelSetting, resolveActiveModel } from "@/lib/models";

export const runtime = "nodejs";

const settingsSchema = z.object({
  activeModel: z.string().min(1).max(128),
});

export async function GET(): Promise<Response> {
  const profile = getProfile();
  return Response.json({
    activeModel: resolveActiveModel(profile),
  });
}

export async function POST(request: Request): Promise<Response> {
  const parsed = settingsSchema.safeParse(await request.json());
  if (!parsed.success) {
    return Response.json({ error: "Invalid settings payload." }, { status: 400 });
  }

  const activeModel = coerceModelSetting(parsed.data.activeModel);
  upsertProfile({ active_model: activeModel });

  return Response.json({ ok: true, activeModel });
}

