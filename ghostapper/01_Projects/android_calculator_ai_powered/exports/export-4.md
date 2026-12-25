# FILE: app/static/app.js
```
const statusPill = document.getElementById("status-pill");
const statusNote = document.getElementById("status-note");
const providerChip = document.getElementById("provider-chip");

const providerSelect = document.getElementById("provider-select");
const openaiModelRow = document.getElementById("openai-model-row");
const openaiModelSelect = document.getElementById("openai-model-select");
const localModelRow = document.getElementById("local-model-row");
const localModelInput = document.getElementById("local-model-input");

const helpModeToggle = document.getElementById("help-mode-toggle");
const libraryModeToggle = document.getElementById("library-mode-toggle");
const sandboxModeToggle = document.getElementById("sandbox-mode-toggle");

const libraryForm = document.getElementById("library-form");
const libraryList = document.getElementById("resource-list");
const libraryReindexBtn = document.getElementById("library-reindex");
const appReindexBtn = document.getElementById("app-reindex");

const chatLog = document.getElementById("chat-log");
const chatForm = document.getElementById("chat-form");
const chatInput = document.getElementById("chat-input");

const PREF_KEY = "math_buddy_prefs";

function loadPrefs() {
  try {
    const raw = localStorage.getItem(PREF_KEY);
    if (!raw) return {};
    return JSON.parse(raw);
  } catch (err) {
    return {};
  }
}

function savePrefs(prefs) {
  localStorage.setItem(PREF_KEY, JSON.stringify(prefs));
}

function applyPrefs(prefs) {
  if (prefs.provider) providerSelect.value = prefs.provider;
  if (prefs.openaiModel) openaiModelSelect.value = prefs.openaiModel;
  if (prefs.localModel) localModelInput.value = prefs.localModel;
  if (typeof prefs.helpMode === "boolean") helpModeToggle.checked = prefs.helpMode;
  if (typeof prefs.libraryMode === "boolean") libraryModeToggle.checked = prefs.libraryMode;
  if (typeof prefs.sandboxMode === "boolean") sandboxModeToggle.checked = prefs.sandboxMode;
}

function readPrefsFromUI() {
  return {
    provider: providerSelect.value,
    openaiModel: openaiModelSelect.value,
    localModel: localModelInput.value.trim() || localModelInput.placeholder,
    helpMode: helpModeToggle.checked,
    libraryMode: libraryModeToggle.checked,
    sandboxMode: sandboxModeToggle.checked,
  };
}

function updateProviderUI() {
  const provider = providerSelect.value;
  const isOpenAI = provider === "openai";
  openaiModelRow.style.display = isOpenAI ? "grid" : "none";
  localModelRow.style.display = isOpenAI ? "none" : "grid";
  const modelName = isOpenAI
    ? openaiModelSelect.value
    : (localModelInput.value.trim() || localModelInput.placeholder);
  providerChip.textContent = `Provider: ${isOpenAI ? "OpenAI" : "Local"} • ${modelName}`;
  savePrefs(readPrefsFromUI());
}

function setStatusNote(text) {
  statusNote.textContent = text;
}

function renderResources(resources) {
  libraryList.innerHTML = "";
  if (!resources || resources.length === 0) {
    libraryList.innerHTML = '<div class="resource-item">No resources yet.</div>';
    return;
  }
  resources.forEach((resource) => {
    const item = document.createElement("div");
    item.className = "resource-item";
    const label = document.createElement("div");
    const date = resource.uploaded_at ? resource.uploaded_at.split("T")[0] : "";
    label.textContent = `${resource.title} (${resource.file_type}) ${date}`.trim();
    const button = document.createElement("button");
    button.className = "danger-btn";
    button.textContent = "Delete";
    button.addEventListener("click", () => deleteResource(resource.id));
    item.appendChild(label);
    item.appendChild(button);
    libraryList.appendChild(item);
  });
}

async function fetchStatus() {
  const res = await fetch("/api/status");
  if (!res.ok) {
    statusPill.textContent = "Status unavailable";
    return;
  }
  const data = await res.json();
  const saved = loadPrefs();
  const provider = saved.provider || data.provider_default || "local";
  const openaiModel = saved.openaiModel || data.openai_model_default || "gpt-4.1";
  const localModel = saved.localModel || data.local_model_default || "qwen2.5-3b-instruct";

  statusPill.textContent = `App RAG ${data.app_rag_chunks} • Library RAG ${data.library_rag_chunks}`;

  const embedStatus = data.embeddings_enabled
    ? `Embeddings: ${data.embedding_provider}`
    : "Embeddings: disabled";
  const keyStatus = data.openai_key_set ? "OpenAI key: set" : "OpenAI key: missing";
  setStatusNote(`${embedStatus} • ${keyStatus}`);

  if (data.openai_models && data.openai_models.length) {
    openaiModelSelect.innerHTML = "";
    data.openai_models.forEach((model) => {
      const option = document.createElement("option");
      option.value = model;
      option.textContent = model;
      openaiModelSelect.appendChild(option);
    });
  }
  const prefs = {
    provider,
    openaiModel,
    localModel,
    helpMode: typeof saved.helpMode === "boolean" ? saved.helpMode : true,
    libraryMode: typeof saved.libraryMode === "boolean" ? saved.libraryMode : true,
    sandboxMode: typeof saved.sandboxMode === "boolean" ? saved.sandboxMode : true,
  };
  applyPrefs(prefs);
  updateProviderUI();
  renderResources(data.library_resources || []);
}

function appendMessage(role, text) {
  const bubble = document.createElement("div");
  bubble.className = `chat-bubble ${role}`;
  bubble.textContent = text;
  chatLog.appendChild(bubble);
  chatLog.scrollTop = chatLog.scrollHeight;
}

async function sendChatMessage(message) {
  const prefs = readPrefsFromUI();
  savePrefs(prefs);

  const payload = {
    message,
    provider: prefs.provider,
    model: prefs.provider === "openai" ? prefs.openaiModel : prefs.localModel,
    help_mode: prefs.helpMode,
    library_mode: prefs.libraryMode,
    sandbox_mode: prefs.sandboxMode,
  };

  const res = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    const error = await res.json();
    throw new Error(error.detail || "Chat failed");
  }
  const data = await res.json();
  return data.reply;
}

async function handleChatSubmit(event) {
  event.preventDefault();
  const message = chatInput.value.trim();
  if (!message) return;
  appendMessage("user", message);
  chatInput.value = "";
  try {
    const reply = await sendChatMessage(message);
    appendMessage("assistant", reply);
  } catch (err) {
    appendMessage("assistant", `Error: ${err.message}`);
  }
}

async function handleLibraryUpload(event) {
  event.preventDefault();
  const formData = new FormData(libraryForm);
  const res = await fetch("/api/library/upload", {
    method: "POST",
    body: formData,
  });
  if (!res.ok) {
    const error = await res.json();
    appendMessage("assistant", `Upload error: ${error.detail}`);
    return;
  }
  libraryForm.reset();
  await fetchStatus();
}

async function deleteResource(resourceId) {
  const res = await fetch(`/api/library/${resourceId}`, { method: "DELETE" });
  if (!res.ok) {
    const error = await res.json();
    appendMessage("assistant", `Delete error: ${error.detail}`);
    return;
  }
  await fetchStatus();
}

async function reindexLibrary() {
  const res = await fetch("/api/library/reindex", { method: "POST" });
  if (!res.ok) {
    const error = await res.json();
    appendMessage("assistant", `Library reindex error: ${error.detail}`);
    return;
  }
  await fetchStatus();
}

async function reindexApp() {
  const res = await fetch("/api/rag/reindex", { method: "POST" });
  if (!res.ok) {
    const error = await res.json();
    appendMessage("assistant", `App reindex error: ${error.detail}`);
    return;
  }
  await fetchStatus();
}

providerSelect.addEventListener("change", updateProviderUI);
openaiModelSelect.addEventListener("change", () => updateProviderUI());
localModelInput.addEventListener("input", () => updateProviderUI());
helpModeToggle.addEventListener("change", () => savePrefs(readPrefsFromUI()));
libraryModeToggle.addEventListener("change", () => savePrefs(readPrefsFromUI()));
sandboxModeToggle.addEventListener("change", () => savePrefs(readPrefsFromUI()));

chatForm.addEventListener("submit", handleChatSubmit);
libraryForm.addEventListener("submit", handleLibraryUpload);
libraryReindexBtn.addEventListener("click", reindexLibrary);
appReindexBtn.addEventListener("click", reindexApp);

applyPrefs(loadPrefs());
updateProviderUI();
fetchStatus();
```

# FILE: app/templates/index.html
```
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Math Buddy</title>
  <link rel="stylesheet" href="/static/app.css" />
</head>
<body>
  <div class="bg-orbit"></div>
  <div class="bg-grid"></div>
  <div class="app-shell">
    <header class="app-header">
      <div class="brand">
        <div class="brand-mark">MB</div>
        <div>
          <h1>Math Buddy</h1>
          <p class="subtitle">Sandboxed math tutor with RAG + memory</p>
        </div>
      </div>
      <div class="status-pill" id="status-pill">Loading status...</div>
    </header>

    <main class="app-body">
      <aside class="panel">
        <h2>Model & Modes</h2>
        <div class="stack">
          <label>
            Provider
            <select id="provider-select">
              <option value="local">Local (Qwen)</option>
              <option value="openai">OpenAI</option>
            </select>
          </label>
          <label id="openai-model-row">
            OpenAI Model
            <select id="openai-model-select">
              <option value="gpt-4.1">gpt-4.1</option>
              <option value="gpt-5.1">gpt-5.1</option>
            </select>
          </label>
          <label id="local-model-row">
            Local Model
            <input type="text" id="local-model-input" placeholder="qwen2.5-3b-instruct" />
          </label>
          <div class="toggle-row">
            <label class="toggle"><input type="checkbox" id="help-mode-toggle" checked /> Help Mode (App Brain)</label>
            <label class="toggle"><input type="checkbox" id="library-mode-toggle" checked /> Library Mode (RAG)</label>
            <label class="toggle"><input type="checkbox" id="sandbox-mode-toggle" checked /> Sandbox Mode</label>
          </div>
        </div>

        <div class="panel-block" id="status-note">Status: Loading...</div>

        <h2>Resource Library</h2>
        <form id="library-form" class="stack">
          <label>
            Resource Name (optional)
            <input type="text" name="title" placeholder="Calculus Notes" />
          </label>
          <label>
            File (PDF/TXT/MD)
            <input type="file" name="file" required />
          </label>
          <button type="submit">Upload Resource</button>
        </form>
        <div class="button-row">
          <button class="ghost-btn" id="library-reindex" type="button">Reindex Library</button>
          <button class="ghost-btn" id="app-reindex" type="button">Reindex App Brain</button>
        </div>
        <div class="resource-list" id="resource-list"></div>
      </aside>

      <section class="chat-panel">
        <div class="chat-header">
          <h2>Math Buddy</h2>
          <div class="chip" id="provider-chip">Provider: Local</div>
        </div>
        <div class="chat-log" id="chat-log"></div>
        <form id="chat-form" class="chat-input">
          <textarea id="chat-input" name="message" placeholder="Ask a math question..."></textarea>
          <button type="submit">Send</button>
        </form>
      </section>
    </main>
  </div>
  <script src="/static/app.js"></script>
</body>
</html>
```

# FILE: README.md
```
# Math Buddy

Local-first math tutor built on the OpenAI Agents SDK with RAG, chat memory, and sandboxed math tools.

## What it does
- Chat with a rigorous math tutor that uses tools for verified results.
- Symbolic + numeric math via a safe SymPy sandbox.
- Upload PDF/TXT/MD resources and retrieve them with RAG.
- App Brain Help Mode for built-in guidance.
- Chat memory: last 10 turns + optional memory retrieval.
- Model toggle: Local Qwen (OpenAI-compatible endpoint) or OpenAI.

## Setup (one-time)
```bash
cd /home/deanno/Desktop/meta_math/Math_Buddy
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
cp .env.example .env
```
Edit `.env` and set your provider and API key.

## Run
```bash
./run.sh
```
Open `http://127.0.0.1:8000`.

## Notes
- PDF uploads require `pdftotext` (package: poppler-utils).
- RAG + memory embeddings default to OpenAI. If you do not provide `OPENAI_API_KEY`, those features are disabled.
- Local mode expects an OpenAI-compatible server (e.g. vLLM, llama.cpp server, Ollama) with a Chat Completions endpoint.

## Suggested local Qwen setup (example)
- Run your local server with a Qwen instruct model.
- Set `LOCAL_BASE_URL` to the server base URL (ending in `/v1`).
- Set `LOCAL_MODEL` to the served model name.
- Keep `LLM_PROVIDER=local` in `.env` or choose Local in the UI.
```

# FILE: requirements.txt
```
openai-agents==0.7.0
openai
fastapi==0.111.0
uvicorn==0.40.0
python-multipart==0.0.21
python-dotenv==1.2.1
pydantic==2.12.5
pydantic-settings==2.12.0
jinja2==3.1.4
sympy==1.13.3
```

# FILE: run.sh
```
#!/usr/bin/env bash
set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$APP_DIR"

if [ ! -d ".venv" ]; then
  echo "Missing .venv. Run setup steps in README.md." >&2
  exit 1
fi

source .venv/bin/activate
python3 -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

