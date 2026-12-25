import { z } from "zod";

import { getProfile, upsertProfile } from "@/lib/db";

export const runtime = "nodejs";

const profileSchema = z.record(z.string(), z.string());

export async function GET(): Promise<Response> {
  return Response.json({ profile: getProfile() });
}

export async function POST(request: Request): Promise<Response> {
  const parsed = profileSchema.safeParse(await request.json());
  if (!parsed.success) {
    return Response.json({ error: "Invalid profile payload." }, { status: 400 });
  }

  upsertProfile(parsed.data);
  return Response.json({ ok: true });
}
