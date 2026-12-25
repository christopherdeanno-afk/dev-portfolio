"use client";

import { useEffect, useMemo, useRef, useState } from "react";

type CoachLog = {
  id: number;
  logDate: string;
  weightLbs: number | null;
  sleepHours: number | null;
  workoutDone: boolean;
  meals: string;
  notes: string;
};

type ConversationSummary = {
  id: string;
  title: string;
  createdAt: string;
  updatedAt: string;
  messageCount: number;
  lastMessagePreview: string;
};

type ChatMessage = {
  id: number;
  conversationId: string;
  role: string;
  content: string;
  createdAt: string;
  turnIndex: number;
};

type TabKey = "today" | "chat" | "log";

const profileKeys = [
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

type ProfileKey = (typeof profileKeys)[number];

type ProfileMap = Record<ProfileKey, string>;

type TodayContext = {
  minutesAvailable: number;
  dollarsAvailable: number;
  location: string;
  equipment: string;
  focus: string;
};

function emptyProfile(): ProfileMap {
  return {
    mission: "",
    phase: "Strict carnivore",
    equipment: "12V fridge/freezer, air fryer, slow cooker, resistance bands",
    budget: "",
    non_negotiables: "No seed oils, no sugar-sweetened foods, no generic diet advice",
    avoid_list: "Seed oils, packaged junk, sugary drinks",
    sleep_reality: "",
    schedule: "",
    notes: "",
  };
}

function formatConversationMeta(updatedAt: string, messageCount: number): string {
  const date = new Date(updatedAt);
  const displayDate = Number.isNaN(date.getTime()) ? "unknown" : date.toLocaleString();
  return `${messageCount} msg • ${displayDate}`;
}

export default function Home(): React.JSX.Element {
  const [activeTab, setActiveTab] = useState<TabKey>("today");
  const [profile, setProfile] = useState<ProfileMap>(emptyProfile());
  const [logs, setLogs] = useState<CoachLog[]>([]);
  const [todayContext, setTodayContext] = useState<TodayContext>({
    minutesAvailable: 30,
    dollarsAvailable: 35,
    location: "On route / truck stop",
    equipment: "In-cab + resistance bands",
    focus: "Fat loss + consistency",
  });
  const [todayPlan, setTodayPlan] = useState("");
  const [todayLoading, setTodayLoading] = useState(false);
  const [statusMsg, setStatusMsg] = useState("");
  const [indexing, setIndexing] = useState(false);
  const [researchFiles, setResearchFiles] = useState<string[]>([]);
  const [researchChunkCount, setResearchChunkCount] = useState(0);
  const [researchSourceCount, setResearchSourceCount] = useState(0);
  const [appBrainFileCount, setAppBrainFileCount] = useState(0);
  const [appBrainChunkCount, setAppBrainChunkCount] = useState(0);
  const [appBrainSourceCount, setAppBrainSourceCount] = useState(0);
  const [appBrainIndexing, setAppBrainIndexing] = useState(false);

  const [availableModels, setAvailableModels] = useState<string[]>([]);
  const [recommendedModels, setRecommendedModels] = useState<string[]>([]);
  const [activeModel, setActiveModel] = useState("");
  const [modelsLoading, setModelsLoading] = useState(false);

  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [activeConversationId, setActiveConversationId] = useState("");
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([]);
  const [chatInput, setChatInput] = useState("");
  const [chatSending, setChatSending] = useState(false);
  const [helpMode, setHelpMode] = useState(false);

  const chatScrollRef = useRef<HTMLDivElement | null>(null);

  const activeConversation = useMemo(
    () => conversations.find((conversation) => conversation.id === activeConversationId) ?? null,
    [conversations, activeConversationId]
  );

  async function loadProfileAndLogs(): Promise<void> {
    const [profileRes, logsRes, researchRes] = await Promise.all([
      fetch("/api/profile"),
      fetch("/api/logs"),
      fetch("/api/research"),
    ]);

    if (profileRes.ok) {
      const body = (await profileRes.json()) as { profile: Record<string, string> };
      setProfile((prev) => {
        const next = { ...prev };
        for (const key of profileKeys) {
          next[key] = body.profile[key] ?? prev[key];
        }
        return next;
      });
    }

    if (logsRes.ok) {
      const body = (await logsRes.json()) as { logs: CoachLog[] };
      setLogs(body.logs);
    }

    if (researchRes.ok) {
      const body = (await researchRes.json()) as {
        files?: string[];
        chunkCount?: number;
        sourceCount?: number;
      };
      setResearchFiles(body.files ?? []);
      setResearchChunkCount(body.chunkCount ?? 0);
      setResearchSourceCount(body.sourceCount ?? 0);
    }
  }

  async function loadModels(): Promise<void> {
    setModelsLoading(true);
    const res = await fetch("/api/models");
    const body = (await res.json()) as {
      models?: string[];
      recommended?: string[];
      activeModel?: string;
      error?: string;
    };

    if (res.ok) {
      setAvailableModels(body.models ?? []);
      setRecommendedModels(body.recommended ?? []);
      setActiveModel(body.activeModel ?? "");
    } else {
      setStatusMsg(body.error ?? "Could not load models.");
    }

    setModelsLoading(false);
  }

  async function loadAppBrainStatus(): Promise<void> {
    const res = await fetch("/api/app-brain");
    const body = (await res.json()) as {
      fileCount?: number;
      chunkCount?: number;
      sourceCount?: number;
      error?: string;
    };

    if (!res.ok) {
      setStatusMsg(body.error ?? "Could not load App Brain status.");
      return;
    }

    setAppBrainFileCount(body.fileCount ?? 0);
    setAppBrainChunkCount(body.chunkCount ?? 0);
    setAppBrainSourceCount(body.sourceCount ?? 0);
  }

  async function loadConversations(preferredConversationId?: string): Promise<void> {
    const res = await fetch("/api/conversations");
    const body = (await res.json()) as {
      activeConversationId?: string;
      conversations?: ConversationSummary[];
      error?: string;
    };

    if (!res.ok) {
      setStatusMsg(body.error ?? "Could not load conversations.");
      return;
    }

    const list = body.conversations ?? [];
    setConversations(list);

    const candidate = preferredConversationId ?? activeConversationId;
    const hasCandidate = candidate && list.some((conversation) => conversation.id === candidate);
    const nextActive = hasCandidate ? candidate : body.activeConversationId ?? list[0]?.id ?? "";

    if (nextActive && nextActive !== activeConversationId) {
      setActiveConversationId(nextActive);
    } else if (!nextActive) {
      setChatMessages([]);
    }
  }

  async function loadConversationMessages(conversationId: string): Promise<void> {
    if (!conversationId) {
      setChatMessages([]);
      return;
    }

    const res = await fetch(`/api/conversations/${conversationId}`);
    const body = (await res.json()) as {
      messages?: ChatMessage[];
      error?: string;
    };

    if (res.ok) {
      setChatMessages(body.messages ?? []);
    } else {
      setStatusMsg(body.error ?? "Could not load conversation.");
      setChatMessages([]);
    }
  }

  useEffect(() => {
    const timer = window.setTimeout(() => {
      void loadProfileAndLogs();
      void loadModels();
      void loadConversations();
      void loadAppBrainStatus();
    }, 0);

    return () => {
      window.clearTimeout(timer);
    };
    // Initial local data bootstrap on mount.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    if (!activeConversationId) {
      return;
    }

    const timer = window.setTimeout(() => {
      void loadConversationMessages(activeConversationId);
    }, 0);

    return () => {
      window.clearTimeout(timer);
    };
  }, [activeConversationId]);

  useEffect(() => {
    const element = chatScrollRef.current;
    if (!element) {
      return;
    }
    element.scrollTop = element.scrollHeight;
  }, [chatMessages, activeConversationId]);

  async function saveProfile(): Promise<void> {
    setStatusMsg("Saving profile...");
    const payload: Record<string, string> = {};
    for (const key of profileKeys) {
      payload[key] = profile[key];
    }

    const res = await fetch("/api/profile", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    setStatusMsg(res.ok ? "Profile saved." : "Could not save profile.");
  }

  async function addLog(formData: FormData): Promise<void> {
    const payload = {
      logDate: String(formData.get("logDate") ?? ""),
      weightLbs: formData.get("weightLbs") ? Number(formData.get("weightLbs")) : null,
      sleepHours: formData.get("sleepHours") ? Number(formData.get("sleepHours")) : null,
      workoutDone: formData.get("workoutDone") === "on",
      meals: String(formData.get("meals") ?? ""),
      notes: String(formData.get("notes") ?? ""),
    };

    const res = await fetch("/api/logs", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    setStatusMsg(res.ok ? "Log added." : "Could not add log.");
    if (res.ok) {
      await loadProfileAndLogs();
    }
  }

  async function createConversation(): Promise<void> {
    setStatusMsg("Creating new conversation...");
    const res = await fetch("/api/conversations", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({}),
    });

    const body = (await res.json()) as { conversation?: ConversationSummary; error?: string };
    if (!res.ok || !body.conversation) {
      setStatusMsg(body.error ?? "Could not create conversation.");
      return;
    }

    setChatInput("");
    setStatusMsg("New conversation created.");
    await loadConversations(body.conversation.id);
    await loadConversationMessages(body.conversation.id);
  }

  async function sendChatMessage(): Promise<void> {
    const text = chatInput.trim();
    if (!text || !activeConversationId || chatSending) {
      return;
    }

    const optimisticId = Date.now() * -1;
    const optimisticMessage: ChatMessage = {
      id: optimisticId,
      conversationId: activeConversationId,
      role: "user",
      content: text,
      createdAt: new Date().toISOString(),
      turnIndex: chatMessages.length + 1,
    };

    setChatMessages((prev) => [...prev, optimisticMessage]);
    setChatInput("");
    setChatSending(true);

    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        conversationId: activeConversationId,
        message: text,
        helpMode,
      }),
    });

    const body = (await res.json()) as {
      conversationId?: string;
      assistantMessage?: ChatMessage;
      sourceCatalog?: string;
      error?: string;
    };

    if (!res.ok) {
      setStatusMsg(body.error ?? "Chat request failed.");
      setChatSending(false);
      await loadConversationMessages(activeConversationId);
      return;
    }

    await loadConversationMessages(activeConversationId);
    await loadConversations(activeConversationId);

    const sourceSignal = body.sourceCatalog?.startsWith("none retrieved")
      ? "Used doctrine + memory this turn."
      : "Reply grounded in retrieved sources.";
    const helpSignal = helpMode ? " App Brain help mode was on." : "";
    setStatusMsg(`Reply added. ${sourceSignal}${helpSignal}`);
    setChatSending(false);
  }

  async function generateTodayPlan(): Promise<void> {
    setTodayLoading(true);
    setStatusMsg("Building your plan...");

    const res = await fetch("/api/today", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        ...todayContext,
        conversationId: activeConversationId || undefined,
      }),
    });

    if (!res.ok) {
      const body = (await res.json()) as { error?: string };
      setTodayPlan("");
      setStatusMsg(body.error ?? "Could not generate plan.");
      setTodayLoading(false);
      return;
    }

    const body = (await res.json()) as { plan: string };
    setTodayPlan(body.plan);
    setStatusMsg("Plan generated.");
    setTodayLoading(false);
  }

  async function reindexResearch(): Promise<void> {
    setIndexing(true);
    setStatusMsg("Indexing research files...");

    const res = await fetch("/api/research", { method: "POST" });
    const body = (await res.json()) as {
      indexedFiles?: number;
      chunkCount?: number;
      sourceCount?: number;
      error?: string;
    };

    if (res.ok) {
      setStatusMsg(
        `Indexed ${body.indexedFiles ?? 0} file(s). Sources: ${body.sourceCount ?? 0}, chunks: ${body.chunkCount ?? 0}.`
      );
      await loadProfileAndLogs();
    } else {
      setStatusMsg(body.error ?? "Could not index files.");
    }

    setIndexing(false);
  }

  async function reindexAppBrain(): Promise<void> {
    setAppBrainIndexing(true);
    setStatusMsg("Indexing App Brain (app code and docs)...");

    const res = await fetch("/api/app-brain", { method: "POST" });
    const body = (await res.json()) as {
      indexedFiles?: number;
      chunkCount?: number;
      sourceCount?: number;
      error?: string;
    };

    if (res.ok) {
      setAppBrainChunkCount(body.chunkCount ?? 0);
      setAppBrainSourceCount(body.sourceCount ?? 0);
      await loadAppBrainStatus();
      setStatusMsg(
        `App Brain indexed ${body.indexedFiles ?? 0} file(s). Sources: ${body.sourceCount ?? 0}, chunks: ${
          body.chunkCount ?? 0
        }.`
      );
    } else {
      setStatusMsg(body.error ?? "Could not index App Brain.");
    }

    setAppBrainIndexing(false);
  }

  async function saveActiveModel(): Promise<void> {
    if (!activeModel) {
      setStatusMsg("Choose a model first.");
      return;
    }

    setStatusMsg("Saving model setting...");
    const res = await fetch("/api/settings", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ activeModel }),
    });
    const body = (await res.json()) as { activeModel?: string; error?: string };

    if (res.ok) {
      setActiveModel(body.activeModel ?? activeModel);
      setStatusMsg(`Active model set to ${body.activeModel ?? activeModel}.`);
    } else {
      setStatusMsg(body.error ?? "Could not save model setting.");
    }
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <div>
          <h1>Personal Trucker Coach</h1>
          <p>Local-first coach locked to your research worldview.</p>
        </div>
        <div className="topbar-actions">
          <button type="button" onClick={reindexResearch} disabled={indexing}>
            {indexing ? "Indexing..." : "Reindex Papers"}
          </button>
        </div>
      </header>

      <aside className="sidebar">
        <h2>Profile</h2>
        {profileKeys.map((key) => (
          <label key={key} className="field">
            <span>{key}</span>
            <textarea
              value={profile[key]}
              onChange={(event) =>
                setProfile((prev) => ({
                  ...prev,
                  [key]: event.target.value,
                }))
              }
              rows={key === "notes" || key === "non_negotiables" || key === "avoid_list" ? 3 : 2}
            />
          </label>
        ))}
        <button type="button" onClick={saveProfile}>
          Save Profile
        </button>

        <div className="meta-box">
          <strong>Model</strong>
          <p>Used by both Chat and Today.</p>
          <select
            value={activeModel}
            onChange={(event) => setActiveModel(event.target.value)}
            disabled={modelsLoading || availableModels.length === 0}
          >
            {availableModels.length === 0 ? (
              <option value="">No models loaded</option>
            ) : (
              availableModels.map((model) => (
                <option key={model} value={model}>
                  {model}
                </option>
              ))
            )}
          </select>
          <button type="button" onClick={saveActiveModel} disabled={modelsLoading || !activeModel}>
            Save Model
          </button>
          {recommendedModels.length > 0 && <p>Recommended: {recommendedModels.join(", ")}</p>}
        </div>

        <div className="meta-box">
          <strong>Research Files</strong>
          <p>
            {researchSourceCount} indexed source(s), {researchChunkCount} chunk(s)
          </p>
          <ul>
            {researchFiles.map((file) => (
              <li key={file}>{file.split("/").pop()}</li>
            ))}
          </ul>
        </div>
      </aside>

      <main className="main">
        <nav className="tabs">
          <button
            type="button"
            className={activeTab === "today" ? "active" : ""}
            onClick={() => setActiveTab("today")}
          >
            Today
          </button>
          <button
            type="button"
            className={activeTab === "chat" ? "active" : ""}
            onClick={() => setActiveTab("chat")}
          >
            Chat
          </button>
          <button
            type="button"
            className={activeTab === "log" ? "active" : ""}
            onClick={() => setActiveTab("log")}
          >
            Log
          </button>
        </nav>

        {activeTab === "today" && (
          <section className="panel">
            <h2>Today Command</h2>
            <div className="grid-two">
              <label className="field">
                <span>Minutes Available</span>
                <input
                  type="number"
                  min={5}
                  max={600}
                  value={todayContext.minutesAvailable}
                  onChange={(event) =>
                    setTodayContext((prev) => ({
                      ...prev,
                      minutesAvailable: Number(event.target.value),
                    }))
                  }
                />
              </label>
              <label className="field">
                <span>Dollars Available</span>
                <input
                  type="number"
                  min={0}
                  max={1000}
                  value={todayContext.dollarsAvailable}
                  onChange={(event) =>
                    setTodayContext((prev) => ({
                      ...prev,
                      dollarsAvailable: Number(event.target.value),
                    }))
                  }
                />
              </label>
              <label className="field">
                <span>Location</span>
                <input
                  value={todayContext.location}
                  onChange={(event) =>
                    setTodayContext((prev) => ({
                      ...prev,
                      location: event.target.value,
                    }))
                  }
                />
              </label>
              <label className="field">
                <span>Equipment</span>
                <input
                  value={todayContext.equipment}
                  onChange={(event) =>
                    setTodayContext((prev) => ({
                      ...prev,
                      equipment: event.target.value,
                    }))
                  }
                />
              </label>
            </div>
            <label className="field">
              <span>Primary Focus</span>
              <input
                value={todayContext.focus}
                onChange={(event) =>
                  setTodayContext((prev) => ({
                    ...prev,
                    focus: event.target.value,
                  }))
                }
              />
            </label>
            <button type="button" onClick={generateTodayPlan} disabled={todayLoading}>
              {todayLoading ? "Generating..." : "Generate Plan"}
            </button>
            <pre className="output">{todayPlan || "No plan generated yet."}</pre>
          </section>
        )}

        {activeTab === "chat" && (
          <section className="panel chat-panel">
            <h2>Coach Chat</h2>
            <div className="chat-controls-row">
              <label className="toggle-inline">
                <input type="checkbox" checked={helpMode} onChange={(event) => setHelpMode(event.target.checked)} />
                <span>Help Mode (App Brain)</span>
              </label>
              <button type="button" onClick={reindexAppBrain} disabled={appBrainIndexing}>
                {appBrainIndexing ? "Indexing App Brain..." : "Reindex App Brain"}
              </button>
              <span className="chat-meta">
                App Brain: {appBrainSourceCount} source(s), {appBrainChunkCount} chunk(s), {appBrainFileCount} file(s) scannable
              </span>
            </div>
            <div className="chat-layout">
              <aside className="conversation-pane">
                <div className="conversation-toolbar">
                  <button type="button" onClick={createConversation}>
                    New Conversation
                  </button>
                </div>
                <div className="conversation-list" aria-label="Conversation list">
                  {conversations.map((conversation) => (
                    <button
                      key={conversation.id}
                      type="button"
                      className={`conversation-item ${conversation.id === activeConversationId ? "active" : ""}`}
                      onClick={() => setActiveConversationId(conversation.id)}
                    >
                      <strong>{conversation.title}</strong>
                      <span>{formatConversationMeta(conversation.updatedAt, conversation.messageCount)}</span>
                      <span>{conversation.lastMessagePreview || "No messages yet."}</span>
                    </button>
                  ))}
                </div>
              </aside>

              <div className="chat-pane">
                <div className="chat-pane-header">
                  <strong>{activeConversation?.title ?? "Conversation"}</strong>
                  <span>{activeConversation ? formatConversationMeta(activeConversation.updatedAt, activeConversation.messageCount) : ""}</span>
                </div>

                <div ref={chatScrollRef} className="chat-box chat-scroll">
                  {chatMessages.length === 0 ? (
                    <p className="chat-empty">No messages yet. Send the first prompt.</p>
                  ) : (
                    chatMessages.map((message) => (
                      <article key={`${message.id}-${message.turnIndex}`} className={`bubble ${message.role}`}>
                        <strong>{message.role === "user" ? "You" : "Coach"}</strong>
                        <p>{message.content}</p>
                      </article>
                    ))
                  )}
                </div>

                <form
                  className="chat-form"
                  onSubmit={(event) => {
                    event.preventDefault();
                    void sendChatMessage();
                  }}
                >
                  <input
                    value={chatInput}
                    onChange={(event) => setChatInput(event.target.value)}
                    disabled={chatSending || !activeConversationId}
                    placeholder="Ask for meal plan, workout, shopping list, or explanation..."
                  />
                  <button type="submit" disabled={chatSending || chatInput.trim().length === 0 || !activeConversationId}>
                    {chatSending ? "Sending..." : "Send"}
                  </button>
                </form>
              </div>
            </div>
          </section>
        )}

        {activeTab === "log" && (
          <section className="panel">
            <h2>Daily Log</h2>
            <form
              className="log-form"
              onSubmit={(event) => {
                event.preventDefault();
                const formData = new FormData(event.currentTarget);
                void addLog(formData);
                event.currentTarget.reset();
              }}
            >
              <div className="grid-two">
                <label className="field">
                  <span>Date</span>
                  <input type="date" name="logDate" defaultValue={new Date().toISOString().slice(0, 10)} required />
                </label>
                <label className="field">
                  <span>Weight (lbs)</span>
                  <input type="number" name="weightLbs" step="0.1" />
                </label>
                <label className="field">
                  <span>Sleep (hours)</span>
                  <input type="number" name="sleepHours" step="0.1" />
                </label>
                <label className="field checkbox">
                  <input type="checkbox" name="workoutDone" />
                  <span>Workout completed</span>
                </label>
              </div>
              <label className="field">
                <span>Meals</span>
                <textarea name="meals" rows={3} />
              </label>
              <label className="field">
                <span>Notes</span>
                <textarea name="notes" rows={3} />
              </label>
              <button type="submit">Add Log</button>
            </form>

            <div className="history">
              <h3>Recent Logs</h3>
              {logs.map((log) => (
                <article key={log.id} className="history-item">
                  <strong>{log.logDate}</strong>
                  <p>
                    Weight: {log.weightLbs ?? "n/a"} | Sleep: {log.sleepHours ?? "n/a"} | Workout: {log.workoutDone ? "yes" : "no"}
                  </p>
                  <p>Meals: {log.meals || "n/a"}</p>
                  <p>Notes: {log.notes || "n/a"}</p>
                </article>
              ))}
            </div>
          </section>
        )}
      </main>

      <footer className="statusbar">{statusMsg}</footer>
    </div>
  );
}
