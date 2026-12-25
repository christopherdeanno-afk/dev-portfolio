import { researchStats } from "@/lib/db";
import { ensureResearchIndexed, researchFilesSummary } from "@/lib/research";

export const runtime = "nodejs";

export async function GET(): Promise<Response> {
  const summary = await researchFilesSummary();
  return Response.json({ ...summary, ...researchStats() });
}

export async function POST(): Promise<Response> {
  const apiKey = process.env.OPENAI_API_KEY;
  if (!apiKey) {
    return Response.json(
      { error: "Missing OPENAI_API_KEY. Add it to .env.local before indexing." },
      { status: 400 }
    );
  }

  const result = await ensureResearchIndexed(apiKey);
  return Response.json({ ...result, ...researchStats() });
}
