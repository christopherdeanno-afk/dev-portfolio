import type { FoundryDesktopAPI } from "./desktopApi.js";
import { selectionOriginFor } from "./desktopApi.js";

type ReactLike = { Component: new (props: unknown) => any; createElement: (...args: any[]) => any };
type AppState = {
  connected: boolean; busy: boolean; error: string; activity: string; library: string;
  summary: Record<string, unknown> | null; conversations: Array<Record<string, unknown>>;
  assets: Array<Record<string, unknown>>; searchQuery: string; searchResults: Array<Record<string, unknown>>;
  selectedPaths: string[]; savePath: string;
};

function asRecords(value: unknown): Array<Record<string, unknown>> {
  return Array.isArray(value) ? value.filter((item): item is Record<string, unknown> => typeof item === "object" && item !== null) : [];
}
function stringifyCompact(value: unknown): string {
  if (value === null || value === undefined) return "";
  if (typeof value === "string") return value;
  if (typeof value === "number" || typeof value === "boolean") return String(value);
  try { return JSON.stringify(value); } catch { return String(value); }
}

export function createFoundryApp(React: ReactLike, api: FoundryDesktopAPI): any {
  const h = React.createElement;
  return class FoundryApp extends (React.Component as any) {
    state: AppState = {
      connected: false, busy: false, error: "", activity: "Starting desktop host…", library: "", summary: null,
      conversations: [], assets: [], searchQuery: "", searchResults: [], selectedPaths: [], savePath: "",
    };
    private disposeDrop?: () => void;

    async componentDidMount() {
      try {
        await api.callEngine("system.health");
        this.setState({ connected: true, activity: `Connected through ${api.hostKind} host.` });
      } catch (error) { this.setError(error); }
      this.disposeDrop = await api.listenForDroppedPaths((paths) => { void this.acceptPaths(paths, "drop"); });
    }
    componentWillUnmount() { this.disposeDrop?.(); }
    private setError(error: unknown) {
      const message = error instanceof Error ? error.message : String(error);
      this.setState({ error: message, busy: false, activity: "Operation failed." });
    }
    private async run(activity: string, fn: () => Promise<void>) {
      this.setState({ busy: true, error: "", activity });
      try { await fn(); this.setState({ busy: false }); } catch (error) { this.setError(error); }
    }
    private async chooseLibrary() {
      await this.run("Choosing library folder…", async () => {
        const library = await api.chooseFolder();
        if (!library) return void this.setState({ activity: "Library selection cancelled." });
        this.setState({ library, activity: `Selected library: ${library}` });
      });
    }
    private async initializeLibrary() {
      const library = this.state.library.trim();
      if (!library) return this.setState({ error: "Choose or enter a library path first." });
      await this.run("Initializing Foundry Vault…", async () => {
        await api.callEngine("vault.initialize", { library, library_selection_origin: api.hostKind === "tauri" ? "native_folder_dialog" : "desktop_test_harness" });
        this.setState({ activity: "Vault initialized." });
        await this.refreshLibrary();
      });
    }
    private async refreshLibrary() {
      const library = this.state.library.trim();
      if (!library) return this.setState({ error: "Choose or enter a library path first." });
      await this.run("Refreshing library…", async () => {
        const [summary, conversations, assets] = await Promise.all([
          api.callEngine("library.summary", { library }), api.callEngine("library.list_conversations", { library }), api.callEngine("asset.list", { library }),
        ]);
        this.setState({
          summary: (summary && typeof summary === "object" ? summary : {}) as Record<string, unknown>,
          conversations: asRecords(conversations), assets: asRecords(assets), activity: "Library refreshed.",
        });
      });
    }
    private async chooseImportFiles() {
      await this.run("Choosing files…", async () => { const paths = await api.chooseImportFiles(); await this.acceptPaths(paths, "open"); });
    }
    private async acceptPaths(paths: string[], origin: "open" | "drop") {
      this.setState({ selectedPaths: paths });
      if (!paths.length) return void this.setState({ activity: "No paths selected." });
      const library = this.state.library.trim();
      if (!library) return void this.setState({ activity: `${paths.length} path(s) received. Choose a library to ingest them.` });
      await this.run(`Ingesting ${paths.length} file(s)…`, async () => {
        for (const source of paths) {
          await api.callEngine("asset.ingest_selected_file", { library, source, managed_copy: true, selection_origin: selectionOriginFor(api, origin) });
        }
        this.setState({ activity: `Ingested ${paths.length} file(s).` });
        await this.refreshLibrary();
      });
    }
    private async search() {
      const library = this.state.library.trim(); const query = this.state.searchQuery.trim();
      if (!library || !query) return this.setState({ error: "Library and search query are required." });
      await this.run(`Searching for “${query}”…`, async () => {
        const result = await api.callEngine("search.messages", { library, query, limit: 50 });
        this.setState({ searchResults: asRecords(result), activity: `Search returned ${asRecords(result).length} result(s).` });
      });
    }
    private async chooseSavePath() {
      await this.run("Choosing save destination…", async () => {
        const savePath = await api.chooseSavePath(this.state.savePath || undefined);
        this.setState({ savePath: savePath ?? "", activity: savePath ? `Save destination: ${savePath}` : "Save selection cancelled." });
      });
    }
    private async simulateDrop() {
      if (!api.simulateConfiguredDrop) return;
      await this.run("Triggering configured development drop…", async () => {
        const paths = await api.simulateConfiguredDrop!();
        this.setState({ activity: paths.length ? `Queued simulated drop of ${paths.length} path(s).` : "No development drop paths configured." });
      });
    }
    render() {
      const state = this.state as AppState;
      const button = (label: string, action: () => void, disabled = false) => h("button", { type: "button", onClick: action, disabled: disabled || state.busy }, label);
      const list = (items: string[]) => h("ul", { className: "compact-list" }, items.length ? items.map((item) => h("li", { key: item }, item)) : h("li", { className: "muted" }, "None"));
      const recordList = (items: Array<Record<string, unknown>>, empty: string) => h("ul", { className: "record-list" }, items.length ? items.slice(0, 50).map((item, index) => {
        const title = stringifyCompact(item.title ?? item.original_filename ?? item.filename ?? item.conversation_id ?? item.asset_id ?? `Item ${index + 1}`);
        const detail = stringifyCompact(item.snippet ?? item.role ?? item.media_type ?? item.provider ?? "");
        return h("li", { key: `${title}-${index}` }, h("strong", null, title || `Item ${index + 1}`), detail ? h("span", null, detail) : null);
      }) : h("li", { className: "muted" }, empty));
      return h("main", { className: "foundry-app" },
        h("header", { className: "app-header" }, h("div", null, h("p", { className: "eyebrow" }, "CONVERSATION FOUNDRY"), h("h1", null, "Foundry Vault")), h("div", { className: `status ${state.connected ? "ok" : "bad"}` }, state.connected ? `Connected · ${api.hostKind}` : "Disconnected")),
        h("section", { className: "panel" }, h("h2", null, "Library"), h("div", { className: "path-row" }, h("input", { value: state.library, placeholder: "/path/to/Foundry library", onChange: (event: any) => this.setState({ library: event.target.value }) }), button("Choose folder", () => void this.chooseLibrary())), h("div", { className: "actions" }, button("Initialize Vault", () => void this.initializeLibrary()), button("Refresh", () => void this.refreshLibrary()), button("Choose files", () => void this.chooseImportFiles()), api.simulateConfiguredDrop ? button("Simulate drop", () => void this.simulateDrop()) : null), state.summary ? h("pre", { className: "summary" }, JSON.stringify(state.summary, null, 2)) : h("p", { className: "muted" }, "No library summary loaded.")),
        h("section", { className: "panel" }, h("h2", null, "Search"), h("div", { className: "path-row" }, h("input", { value: state.searchQuery, placeholder: "Search conversation messages", onChange: (event: any) => this.setState({ searchQuery: event.target.value }), onKeyDown: (event: any) => { if (event.key === "Enter") void this.search(); } }), button("Search", () => void this.search())), recordList(state.searchResults, "No search results yet.")),
        h("div", { className: "grid" }, h("section", { className: "panel" }, h("h2", null, `Conversations (${state.conversations.length})`), recordList(state.conversations, "No conversations loaded.")), h("section", { className: "panel" }, h("h2", null, `Assets (${state.assets.length})`), recordList(state.assets, "No assets loaded."))),
        h("section", { className: "panel" }, h("h2", null, "Selected / dropped paths"), list(state.selectedPaths), h("div", { className: "path-row" }, h("input", { value: state.savePath, placeholder: "Save destination", onChange: (event: any) => this.setState({ savePath: event.target.value }) }), button("Choose save path", () => void this.chooseSavePath())), h("div", { className: "actions" }, state.selectedPaths[0] ? button("Reveal first path", () => void api.revealPath(state.selectedPaths[0])) : null, state.selectedPaths[0] ? button("Open first path", () => void api.openWithSystemDefault(state.selectedPaths[0])) : null)),
        h("footer", { className: "activity", "aria-live": "polite" }, state.busy ? h("span", { className: "spinner", "aria-hidden": "true" }, "●") : null, h("span", null, state.activity), state.error ? h("strong", { className: "error" }, state.error) : null),
      );
    }
  };
}
