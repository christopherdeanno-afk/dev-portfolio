import { appBrainFilesSummary, appBrainIndexStats, rebuildAppBrainIndex } from "@/lib/app-brain-rag";

export const runtime = "nodejs";

export async function GET(): Promise<Response> {
  const summary = await appBrainFilesSummary();
  return Response.json({ ...summary, ...appBrainIndexStats() });
}

export async function POST(): Promise<Response> {
  const apiKey = process.env.OPENAI_API_KEY;
  if (!apiKey) {
    return Response.json(
      { error: "Missing OPENAI_API_KEY. Add it to .env.local before indexing App Brain." },
      { status: 400 }
    );
  }

  const result = await rebuildAppBrainIndex(apiKey);
  return Response.json({ ...result, ...appBrainIndexStats() });
}
