import type { FoundryDesktopAPI } from "./desktopApi.js";

interface JsonEnvelope {
  ok: boolean;
  result?: unknown;
  error?: { code?: string; message?: string };
}

async function readJson(response: Response): Promise<JsonEnvelope> {
  const payload = (await response.json()) as JsonEnvelope;
  if (!response.ok || !payload.ok) {
    const message = payload.error?.message ?? `development host request failed (${response.status})`;
    throw new Error(message);
  }
  return payload;
}

export class DevelopmentDesktopAPI implements FoundryDesktopAPI {
  readonly hostKind = "development" as const;
  private eventCursor = 0;

  async callEngine(operation: string, params: Record<string, unknown> = {}): Promise<unknown> {
    const response = await fetch("/__foundry_dev__/engine", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ operation, params }),
    });
    return (await readJson(response)).result;
  }

  async chooseImportFiles(): Promise<string[]> {
    const payload = await readJson(await fetch("/__foundry_dev__/native/open-files"));
    return Array.isArray(payload.result) ? payload.result.filter((item): item is string => typeof item === "string") : [];
  }

  async chooseFolder(): Promise<string | null> {
    const payload = await readJson(await fetch("/__foundry_dev__/native/open-folder"));
    return typeof payload.result === "string" ? payload.result : null;
  }

  async chooseSavePath(defaultPath?: string): Promise<string | null> {
    const suffix = defaultPath ? `?default=${encodeURIComponent(defaultPath)}` : "";
    const payload = await readJson(await fetch(`/__foundry_dev__/native/save-path${suffix}`));
    return typeof payload.result === "string" ? payload.result : null;
  }

  async revealPath(path: string): Promise<void> {
    await readJson(await fetch("/__foundry_dev__/native/reveal", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ path }),
    }));
  }

  async openWithSystemDefault(path: string): Promise<void> {
    await readJson(await fetch("/__foundry_dev__/native/open-default", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ path }),
    }));
  }

  async listenForDroppedPaths(handler: (paths: string[]) => void): Promise<() => void> {
    let stopped = false;
    let timer: number | undefined;
    const poll = async () => {
      if (stopped) return;
      try {
        const response = await fetch(`/__foundry_dev__/events?after=${this.eventCursor}`, { cache: "no-store" });
        const payload = await readJson(response);
        const result = payload.result as { cursor?: number; events?: Array<{ paths?: string[] }> } | undefined;
        if (typeof result?.cursor === "number") this.eventCursor = result.cursor;
        for (const event of result?.events ?? []) {
          const paths = Array.isArray(event.paths) ? event.paths.filter((item): item is string => typeof item === "string") : [];
          if (paths.length) handler(paths);
        }
      } catch (error) {
        console.warn("Conversation Foundry development-host event poll failed", error);
      } finally {
        if (!stopped) timer = window.setTimeout(poll, 750);
      }
    };
    void poll();
    return () => {
      stopped = true;
      if (timer !== undefined) window.clearTimeout(timer);
    };
  }

  async simulateConfiguredDrop(): Promise<string[]> {
    const payload = await readJson(await fetch("/__foundry_dev__/simulate-drop", { method: "POST" }));
    const result = payload.result as { paths?: string[] } | undefined;
    return Array.isArray(result?.paths) ? result.paths.filter((item): item is string => typeof item === "string") : [];
  }
}
