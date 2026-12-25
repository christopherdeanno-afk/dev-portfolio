import type { CoachMemoryStats, ProfileMap } from "@/lib/db";

const PROFILE_FIELDS = [
  "mission",
  "phase",
  "equipment",
  "budget",
  "non_negotiables",
  "avoid_list",
  "sleep_reality",
  "schedule",
  "notes",
] as const;

const APP_BRAIN_SUMMARY = `App Brain Summary
- Single-user, local-first fitness coach aligned to your research corpus.
- Sidebar controls profile, model choice, and research indexing status.
- Main workspace has Today, Chat, and Log tabs.
- Chat is thread-based and append-only, with reopenable conversation history.
- Chat includes Help Mode for capability/manual answers grounded in indexed app source.
- Claims should map to retrieved source tags [S#] when evidence is available.`;

const APP_BRAIN_SECTIONS = {
  run: `Run the app
1) Open a terminal in trucker-coach.
2) Run: npm run dev
3) Open: http://localhost:3000`,
  profile: `Profile setup
- Fill mission, phase, equipment, non-negotiables, and schedule reality.
- Save profile before heavy chat usage so the coach has stable constraints.
- Profile memory is local in SQLite.`,
  research: `Research indexing
- Papers are read from RESEARCH_DOCS_DIR (defaults to the parent folder).
- Use Reindex Papers after editing or adding .txt/.md files.
- Retrieval uses embeddings and should cite [S#] labels tied to file line ranges.`,
  today: `Today tab workflow
- Set minutes, dollars, location, equipment, and focus.
- Generate a 24-hour execution plan: food, training, shopping, accountability.
- Plan should remain doctrine-aligned and practical for truck-stop constraints.`,
  chat: `Chat workflow
- Ask for concrete actions, tradeoffs, explanations, and troubleshooting.
- Create new conversation threads with New Conversation.
- Open prior threads from the conversation list on the left.`,
  app_brain: `App Brain help mode
- Toggle Help Mode in Chat when asking what the app can do or how it works.
- Reindex App Brain after code changes so capability answers stay current.
- In Help Mode, app-source context is used for feature/UI behavior questions.`,
  memory: `Memory policy
- Current conversation history is high-priority context.
- Older conversations are background memory only.
- History is append-only; prior messages are not rewritten.`,
  log: `Log workflow
- Save daily weight, sleep, workout status, meals, and notes.
- Logs feed context for Today plans and chat guidance.
- Recent logs should be used for trend-aware accountability.`,
  models: `Model settings
- Load available OpenAI models from your API key.
- Pick one active model for both Chat and Today flows.
- Save model selection to local profile memory.`,
  errors: `Failure states
- Missing OPENAI_API_KEY blocks chat, models, and indexing endpoints.
- Empty retrieval can happen; coach should still respond and mark retrieval status.
- Invalid payloads should return explicit request errors.`,
  files: `Local files
- SQLite DB: .local/coach.db
- Research docs: RESEARCH_DOCS_DIR (default ../)
- Env config: .env.local`,
} as const;

type AppBrainSectionKey = keyof typeof APP_BRAIN_SECTIONS;

const KEYWORD_MAP: Record<AppBrainSectionKey, string[]> = {
  run: ["run", "start", "launch", "open", "localhost", "dev server"],
  profile: ["profile", "mission", "phase", "non-negotiable", "schedule"],
  research: ["research", "paper", "index", "embedding", "citation", "source"],
  today: ["today", "plan", "meal", "training", "shopping", "focus"],
  chat: ["chat", "conversation", "thread", "message", "ask"],
  app_brain: ["help mode", "app brain", "capability", "what can you do", "manual", "how it works"],
  memory: ["memory", "remember", "history", "old chats", "weight", "context"],
  log: ["log", "sleep", "weight", "workout", "meals", "notes"],
  models: ["model", "gpt", "openai", "sdk"],
  errors: ["error", "fail", "broken", "issue", "api key"],
  files: ["file", "folder", "db", "sqlite", "path", "where"],
};

const HELP_PHRASES = ["help", "how do i", "what can you do", "manual", "how it works"];

export type AppBrainLiveState = CoachMemoryStats & {
  activeConversationId: string;
  activeModel: string;
  sourceCount: number;
  chunkCount: number;
  profileFieldsSet: number;
  profileFieldsTotal: number;
};

function collectSections(message: string): string[] {
  const lowered = message.toLowerCase();
  if (HELP_PHRASES.some((phrase) => lowered.includes(phrase))) {
    return Object.values(APP_BRAIN_SECTIONS);
  }

  const selected: string[] = [];
  for (const [section, keywords] of Object.entries(KEYWORD_MAP) as Array<[AppBrainSectionKey, string[]]>) {
    if (keywords.some((word) => lowered.includes(word))) {
      selected.push(APP_BRAIN_SECTIONS[section]);
    }
  }
  return selected;
}

export function profileCoverage(profile: ProfileMap): { set: number; total: number } {
  const set = PROFILE_FIELDS.filter((field) => (profile[field] ?? "").trim().length > 0).length;
  return { set, total: PROFILE_FIELDS.length };
}

export function buildAppBrainContext(args: { message: string; liveState: AppBrainLiveState }): string {
  const sections = collectSections(args.message);
  const appMap = sections.length > 0 ? `${APP_BRAIN_SUMMARY}\n\n${sections.join("\n\n")}` : APP_BRAIN_SUMMARY;

  const liveState = [
    "Live State",
    `- active_model: ${args.liveState.activeModel}`,
    `- active_conversation_id: ${args.liveState.activeConversationId}`,
    `- conversations_total: ${args.liveState.conversationCount}`,
    `- messages_total: ${args.liveState.totalMessageCount}`,
    `- messages_in_active_conversation: ${args.liveState.currentConversationMessageCount}`,
    `- logs_total: ${args.liveState.logCount}`,
    `- profile_fields_set: ${args.liveState.profileFieldsSet}/${args.liveState.profileFieldsTotal}`,
    `- indexed_sources: ${args.liveState.sourceCount}`,
    `- indexed_chunks: ${args.liveState.chunkCount}`,
  ].join("\n");

  return `${appMap}\n\n${liveState}`;
}
