import { invoke } from "@tauri-apps/api/core";
import { getCurrentWebview } from "@tauri-apps/api/webview";
import { open, save } from "@tauri-apps/plugin-dialog";
import { openPath, revealItemInDir } from "@tauri-apps/plugin-opener";
import type { FoundryDesktopAPI } from "../../react_frontend/src/desktopApi";
export class TauriDesktopAPI implements FoundryDesktopAPI {
  readonly hostKind = "tauri" as const;
  async callEngine(operation: string, params: Record<string, unknown> = {}): Promise<unknown> { return invoke("call_engine", { operation, params }); }
  async chooseImportFiles(): Promise<string[]> { const selected = await open({ multiple: true, directory: false }); if (selected === null) return []; return Array.isArray(selected) ? selected : [selected]; }
  async chooseFolder(): Promise<string | null> { const selected = await open({ multiple: false, directory: true }); return typeof selected === "string" ? selected : null; }
  async chooseSavePath(defaultPath?: string): Promise<string | null> { return save({ defaultPath }); }
  async revealPath(path: string): Promise<void> { await revealItemInDir(path); }
  async openWithSystemDefault(path: string): Promise<void> { await openPath(path); }
  async listenForDroppedPaths(handler: (paths: string[]) => void): Promise<() => void> { return getCurrentWebview().onDragDropEvent((event) => { if (event.payload.type === "drop") handler(event.payload.paths); }); }
}
const defaultApi = new TauriDesktopAPI();
export const callEngine = (operation: string, params: Record<string, unknown> = {}) => defaultApi.callEngine(operation, params);
export const chooseImportFiles = () => defaultApi.chooseImportFiles(); export const chooseFolder = () => defaultApi.chooseFolder(); export const chooseSavePath = (defaultPath?: string) => defaultApi.chooseSavePath(defaultPath);
export const revealPath = (path: string) => defaultApi.revealPath(path); export const openWithSystemDefault = (path: string) => defaultApi.openWithSystemDefault(path); export const listenForDroppedPaths = (handler: (paths: string[]) => void) => defaultApi.listenForDroppedPaths(handler);
