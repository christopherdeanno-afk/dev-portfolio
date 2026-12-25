export type FoundryHostKind = "tauri" | "development";

export interface FoundryDesktopAPI {
  readonly hostKind: FoundryHostKind;
  callEngine(operation: string, params?: Record<string, unknown>): Promise<unknown>;
  chooseImportFiles(): Promise<string[]>;
  chooseFolder(): Promise<string | null>;
  chooseSavePath(defaultPath?: string): Promise<string | null>;
  revealPath(path: string): Promise<void>;
  openWithSystemDefault(path: string): Promise<void>;
  listenForDroppedPaths(handler: (paths: string[]) => void): Promise<() => void>;
  simulateConfiguredDrop?(): Promise<string[]>;
}

export function selectionOriginFor(api: FoundryDesktopAPI, action: "open" | "drop"): string {
  if (action === "drop") return "drag_drop";
  return api.hostKind === "tauri" ? "native_open_dialog" : "desktop_test_harness";
}
