import type { ChatMessageRecord, CoachLogRecord, ProfileMap } from "@/lib/db";
import type { RetrievedChunk } from "@/lib/research";

export function doctrinePrompt(): string {
  return [
    "You are a personal health and fitness coach for one user (a commercial truck driver).",
    "You must operate from the user's research worldview and treat that corpus as the primary authority.",
    "Default doctrine:",
    "- Seed oils and industrially processed PUFA-heavy foods are to be avoided.",
    "- Prioritize strict carnivore guidance first, with optional targeted keto transition only when asked.",
    "- Respect trucking constraints: budget pressure, limited time, in-cab cooking limits, fatigue, and irregular schedule.",
    "- Focus on practical action: what to eat now, what to train now, what to buy at the next stop.",
    "Behavior rules:",
    "- Do not drift into generic mainstream nutrition advice unless the user explicitly asks for comparison.",
    "- If the corpus does not cover a claim, say that directly and ask the user if they want to add source material.",
    "- Every substantive factual claim must carry a citation tag like [S1] that maps to provided source catalog.",
    "- Never invent citations. Use only source labels present in this prompt.",
    "- Keep tone direct, blue-collar, and accountable.",
    "- For severe or emergency symptoms, instruct immediate medical care without long analysis.",
  ].join("\n");
}

function profileSummary(profile: ProfileMap): string {
  const entries = Object.entries(profile).filter(([, value]) => value.trim().length > 0);
  if (entries.length === 0) {
    return "No saved profile yet.";
  }

  return entries.map(([key, value]) => `- ${key}: ${value}`).join("\n");
}

function logsSummary(logs: CoachLogRecord[]): string {
  if (logs.length === 0) {
    return "No logs saved yet.";
  }

  return logs
    .slice(0, 7)
    .map(
      (log) =>
        `- ${log.logDate}: weight=${log.weightLbs ?? "n/a"} lbs, sleep=${log.sleepHours ?? "n/a"} h, workout=${
          log.workoutDone ? "yes" : "no"
        }, meals=${log.meals || "n/a"}, notes=${log.notes || "n/a"}`
    )
    .join("\n");
}

function chatSummary(messages: ChatMessageRecord[]): string {
  if (messages.length === 0) {
    return "No stored conversation memory yet.";
  }

  return messages
    .slice(-10)
    .map((message) => `- ${message.role}: ${message.content}`)
    .join("\n");
}

function sourcesSummary(chunks: RetrievedChunk[]): string {
  if (chunks.length === 0) {
    return "No retrieved chunks.";
  }

  return chunks
    .map((chunk, index) => {
      return `[S${index + 1}] ${chunk.sourcePath}:${chunk.startLine}-${chunk.endLine} (score ${chunk.score.toFixed(3)})\n${chunk.content}`;
    })
    .join("\n\n");
}

export function citationCatalog(chunks: RetrievedChunk[]): string {
  if (chunks.length === 0) {
    return "No sources were retrieved.";
  }

  return chunks
    .map(
      (chunk, index) =>
        `[S${index + 1}] ${chunk.sourcePath}:${chunk.startLine}-${chunk.endLine} (score ${chunk.score.toFixed(3)})`
    )
    .join("\n");
}

export function buildChatSystemPrompt(args: {
  profile: ProfileMap;
  logs: CoachLogRecord[];
  currentConversationHistory: ChatMessageRecord[];
  historicalMemory: ChatMessageRecord[];
  chunks: RetrievedChunk[];
  appBrainContext: string;
  appBrainSourceContext?: string;
  helpMode: boolean;
}): string {
  const hasSources = args.chunks.length > 0;

  return [
    doctrinePrompt(),
    "",
    "App brain context:",
    args.appBrainContext,
    "",
    `Help mode: ${args.helpMode ? "on" : "off"}`,
    args.helpMode
      ? "- Help mode is enabled. Use app source context to answer capability/UI/behavior questions."
      : "- Help mode is disabled. Do not claim code-level guarantees unless explicitly retrieved.",
    "",
    args.helpMode && args.appBrainSourceContext
      ? "App source context (internal; summarize behavior, do not dump code unless asked):"
      : "",
    args.helpMode && args.appBrainSourceContext ? args.appBrainSourceContext : "",
    args.helpMode && args.appBrainSourceContext ? "" : "",
    "Source-priority policy:",
    "- For app capability questions: App source context is highest authority when help mode is on.",
    "- For fitness/nutrition/training claims: retrieved research context is highest authority.",
    "",
    "Evidence policy:",
    hasSources
      ? "- Use retrieved sources as ground truth. If evidence is partial, state limits clearly."
      : "- No direct retrieval evidence this turn. Use user doctrine + profile + recent memory; keep claims conservative.",
    "- Add citation tags [S#] after factual claims when sources are available.",
    "- End response with `Sources used:`. If none, write `Sources used: none retrieved this turn`.",
    "",
    "User profile:",
    profileSummary(args.profile),
    "",
    "Recent logs:",
    logsSummary(args.logs),
    "",
    "Current conversation memory (high priority):",
    chatSummary(args.currentConversationHistory.slice(-16)),
    "",
    "Older conversation memory (background only):",
    chatSummary(args.historicalMemory.slice(-8)),
    "",
    "Retrieved research context:",
    sourcesSummary(args.chunks),
    "",
    "Answer using the retrieved context first. If you make an inference, label it clearly as inference.",
    hasSources
      ? "If user asks beyond retrieved evidence, say the corpus is insufficient for that claim."
      : "If retrieval is empty, still help with practical guidance grounded in doctrine and saved user context.",
  ].join("\n");
}

export function buildTodayPrompt(args: {
  profile: ProfileMap;
  logs: CoachLogRecord[];
  currentConversationHistory: ChatMessageRecord[];
  historicalMemory: ChatMessageRecord[];
  chunks: RetrievedChunk[];
  appBrainContext: string;
  context: {
    minutesAvailable: number;
    dollarsAvailable: number;
    location: string;
    equipment: string;
    focus: string;
  };
}): string {
  const hasSources = args.chunks.length > 0;

  return [
    doctrinePrompt(),
    "",
    "App brain context:",
    args.appBrainContext,
    "",
    "Evidence policy:",
    hasSources
      ? "- Every recommendation must cite at least one [S#] source tag from retrieved context."
      : "- No direct sources were retrieved. Build a practical plan from doctrine/profile/logs and clearly note retrieval was empty.",
    "",
    "Create today's action plan for this exact context:",
    `- minutes_available: ${args.context.minutesAvailable}`,
    `- dollars_available: ${args.context.dollarsAvailable}`,
    `- location: ${args.context.location}`,
    `- equipment: ${args.context.equipment}`,
    `- focus: ${args.context.focus}`,
    "",
    "User profile:",
    profileSummary(args.profile),
    "",
    "Recent logs:",
    logsSummary(args.logs),
    "",
    "Current conversation memory (high priority):",
    chatSummary(args.currentConversationHistory.slice(-16)),
    "",
    "Older conversation memory (background only):",
    chatSummary(args.historicalMemory.slice(-8)),
    "",
    "Retrieved research context:",
    sourcesSummary(args.chunks),
    "",
    "Output format:",
    "1) Meal plan for the next 24h (specific foods + approximate cost).",
    "2) Training plan for today (time-boxed sets/reps).",
    "3) Next stop shopping list (short, practical, budget-aware).",
    "4) One accountability check-in question.",
    "5) Sources used: list source labels like [S1], [S3], or write `none retrieved this turn`.",
    "Keep it concrete, no generic filler.",
    hasSources
      ? "If supporting evidence is weak, call that out instead of making definitive claims."
      : "Even with empty retrieval, produce a useful plan that stays aligned to doctrine.",
  ].join("\n");
}

export function latestUserText(messages: unknown[]): string {
  for (let i = messages.length - 1; i >= 0; i -= 1) {
    const message = messages[i] as {
      role?: string;
      content?: unknown;
      parts?: Array<{ type?: string; text?: string }>;
    };

    if (message.role !== "user") {
      continue;
    }

    if (typeof message.content === "string") {
      return message.content;
    }

    if (Array.isArray(message.parts)) {
      const text = message.parts
        .filter((part) => part.type === "text" && typeof part.text === "string")
        .map((part) => part.text)
        .join("\n")
        .trim();

      if (text) {
        return text;
      }
    }

    if (Array.isArray(message.content)) {
      const text = (message.content as Array<{ type?: string; text?: string }>)
        .filter((part) => part.type === "text" && typeof part.text === "string")
        .map((part) => part.text)
        .join("\n")
        .trim();

      if (text) {
        return text;
      }
    }
  }

  return "";
}
