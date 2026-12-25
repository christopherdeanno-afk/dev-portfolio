// DOM Elements - Screens
const loginScreen = document.getElementById("login-screen");
const mainApp = document.getElementById("main-app");
const loginForm = document.getElementById("login-form");

// DOM Elements - Views & Nav
const views = document.querySelectorAll(".view");
const navItems = document.querySelectorAll(".nav-item");

// DOM Elements - Settings
const settingsIcon = document.getElementById("settings-icon");
const settingsPanel = document.getElementById("settings-panel");
const closeSettingsBtn = document.getElementById("close-settings");

const providerSelect = document.getElementById("provider-select");
const openaiModelRow = document.getElementById("openai-model-row");
const openaiModelSelect = document.getElementById("openai-model-select");

const helpModeToggle = document.getElementById("help-mode-toggle");
const libraryModeToggle = document.getElementById("library-mode-toggle");
const sandboxModeToggle = document.getElementById("sandbox-mode-toggle");
const appReindexBtn = document.getElementById("app-reindex");

// DOM Elements - Chat
const chatLog = document.getElementById("chat-log");
const chatForm = document.getElementById("chat-form");
const chatInput = document.getElementById("chat-input");

// DOM Elements - Calculator
const calcDisplay = document.getElementById("calc-display");
const calcHistory = document.getElementById("calc-history");
const keys = document.querySelectorAll(".key");

// Preferences
const PREF_KEY = "ai_calc_prefs";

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
  if (typeof prefs.helpMode === "boolean") helpModeToggle.checked = prefs.helpMode;
  if (typeof prefs.libraryMode === "boolean") libraryModeToggle.checked = prefs.libraryMode;
  if (typeof prefs.sandboxMode === "boolean") sandboxModeToggle.checked = prefs.sandboxMode;
}

function readPrefsFromUI() {
  return {
    helpMode: helpModeToggle.checked,
    libraryMode: libraryModeToggle.checked,
    sandboxMode: sandboxModeToggle.checked,
  };
}

// Initialization & Login
loginForm.addEventListener("submit", (e) => {
  e.preventDefault();
  loginScreen.classList.remove("active");
  mainApp.classList.add("active");
  // Simple fake login sync delay
  setTimeout(() => {
    appendMessage("assistant", "Brain synced. Ready to calculate and solve!");
  }, 500);
});

// Navigation
navItems.forEach(item => {
  item.addEventListener("click", () => {
    const targetId = item.getAttribute("data-target");
    
    // Update nav active state
    navItems.forEach(nav => nav.classList.remove("active"));
    item.classList.add("active");

    // Update view active state
    views.forEach(view => {
      view.classList.remove("active");
      if (view.id === targetId) {
        view.classList.add("active");
      }
    });
  });
});

// Settings Overlay
settingsIcon.addEventListener("click", () => {
  settingsPanel.classList.toggle("hidden");
});
closeSettingsBtn.addEventListener("click", () => {
  settingsPanel.classList.add("hidden");
});

// Tip Jar Modal Logic
const tipJarModal = document.getElementById("tip-jar-modal");
const openTipJarBtn = document.getElementById("open-tip-jar");
const closeModalBtn = document.querySelector(".close-modal-btn");
const tipBtns = document.querySelectorAll(".tip-btn");
const customTipInput = document.getElementById("custom-tip");
const tipSubmitBtn = document.querySelector(".tip-submit-btn");

openTipJarBtn.addEventListener("click", () => {
  settingsPanel.classList.add("hidden");
  tipJarModal.classList.remove("hidden");
});

closeModalBtn.addEventListener("click", () => {
  tipJarModal.classList.add("hidden");
});

let selectedTipAmount = 0;

tipBtns.forEach(btn => {
  btn.addEventListener("click", () => {
    tipBtns.forEach(b => b.classList.remove("selected"));
    btn.classList.add("selected");
    customTipInput.value = "";
    selectedTipAmount = parseFloat(btn.getAttribute("data-amount"));
  });
});

customTipInput.addEventListener("input", () => {
  tipBtns.forEach(b => b.classList.remove("selected"));
  selectedTipAmount = parseFloat(customTipInput.value) || 0;
});

tipSubmitBtn.addEventListener("click", () => {
  if (selectedTipAmount > 0) {
    alert(`Thank you so much for the $${selectedTipAmount} tip! It means the world to me.`);
    tipJarModal.classList.add("hidden");
  } else {
    alert("Please select or enter an amount.");
  }
});

// Local IndexedDB Storage
const DB_NAME = "AICalcDB";
const DB_VERSION = 1;
const STORE_NAME = "chatHistory";

function initDB() {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open(DB_NAME, DB_VERSION);
    request.onupgradeneeded = (e) => {
      const db = e.target.result;
      if (!db.objectStoreNames.contains(STORE_NAME)) {
        db.createObjectStore(STORE_NAME, { keyPath: "id", autoIncrement: true });
      }
    };
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
}

async function saveMessage(role, content) {
  const db = await initDB();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_NAME, "readwrite");
    const store = tx.objectStore(STORE_NAME);
    store.add({ role, content, timestamp: Date.now() });
    tx.oncomplete = () => resolve();
    tx.onerror = () => reject(tx.error);
  });
}

async function getRecentHistory(limit = 10) {
  const db = await initDB();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_NAME, "readonly");
    const store = tx.objectStore(STORE_NAME);
    const request = store.getAll();
    request.onsuccess = () => {
      const all = request.result;
      all.sort((a, b) => a.timestamp - b.timestamp);
      resolve(all.slice(-limit));
    };
    request.onerror = () => reject(request.error);
  });
}

async function searchHistory(query) {
  const db = await initDB();
  return new Promise((resolve, reject) => {
    const tx = db.transaction(STORE_NAME, "readonly");
    const store = tx.objectStore(STORE_NAME);
    const request = store.getAll();
    request.onsuccess = () => {
      const all = request.result;
      const lowerQuery = query.toLowerCase();
      const keywords = lowerQuery.split(' ').filter(w => w.length > 3);
      if (keywords.length === 0) return resolve([]);
      
      let scored = all.map(msg => {
        let score = 0;
        let lowerContent = msg.content.toLowerCase();
        keywords.forEach(kw => {
          if (lowerContent.includes(kw)) score++;
        });
        return { ...msg, score };
      });
      
      let results = scored.filter(msg => msg.score > 0).sort((a, b) => b.score - a.score);
      resolve(results.slice(0, 5));
    };
    request.onerror = () => reject(request.error);
  });
}

// Chat Logic
function appendMessage(role, text, save = true) {
  const bubble = document.createElement("div");
  bubble.className = `chat-bubble ${role}`;
  bubble.textContent = text;
  chatLog.appendChild(bubble);
  chatLog.scrollTop = chatLog.scrollHeight;
  if (save) {
    saveMessage(role, text).catch(e => console.error("Failed to save message:", e));
  }
}

async function loadHistoryUI() {
  try {
    const history = await getRecentHistory(20);
    chatLog.innerHTML = ""; // Clear existing generic bubble
    if (history.length === 0) {
        appendMessage("assistant", "Hello! I am Meta Math. I can help with complex math problems or explain your calculator history.", false);
    } else {
        history.forEach(msg => {
            appendMessage(msg.role, msg.content, false);
        });
    }
  } catch (e) {
    console.error("Failed to load history UI", e);
  }
}

async function sendChatMessage(message) {
  const prefs = readPrefsFromUI();
  savePrefs(prefs);

  const recentHistory = await getRecentHistory(10);
  const recentChatStr = recentHistory.map(m => `${m.role}: ${m.content}`).join("\n");

  const searchResults = await searchHistory(message);
  const memoryContextStr = searchResults.map(m => `${m.role}: ${m.content}`).join("\n");

  const payload = {
    message,
    help_mode: prefs.helpMode,
    library_mode: prefs.libraryMode,
    sandbox_mode: prefs.sandboxMode,
    recent_chat: recentChatStr,
    memory_context: memoryContextStr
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

chatForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const message = chatInput.value.trim();
  if (!message) return;
  appendMessage("user", message);
  chatInput.value = "";
  try {
    const reply = await sendChatMessage(message);
    appendMessage("assistant", reply);
  } catch (err) {
    appendMessage("assistant", `Error: ${err.message}`, false);
  }
});

appReindexBtn.addEventListener("click", async () => {
  const res = await fetch("/api/rag/reindex", { method: "POST" });
  if (!res.ok) {
    appendMessage("assistant", "App reindex error");
    return;
  }
  appendMessage("assistant", "App Brain reindexed successfully.");
  settingsPanel.classList.add("hidden");
});

// Calculator Logic
let currentInput = "0";
let previousInput = "";
let operator = null;
let memory = 0;
let newCalculation = false;

function updateDisplay() {
  calcDisplay.textContent = currentInput;
  calcHistory.textContent = previousInput + (operator ? " " + operator : "");
}

function evaluate(a, b, op) {
  const n1 = parseFloat(a);
  const n2 = parseFloat(b);
  if (isNaN(n1) || isNaN(n2)) return "";
  switch (op) {
    case "+": return (n1 + n2).toString();
    case "-": return (n1 - n2).toString();
    case "*": return (n1 * n2).toString();
    case "/": return n2 === 0 ? "Error" : (n1 / n2).toString();
    case "^": return Math.pow(n1, n2).toString();
    default: return "";
  }
}

keys.forEach(key => {
  key.addEventListener("click", () => {
    const val = key.getAttribute("data-val");

    if (key.classList.contains("num")) {
      if (val === ".") {
        if (!currentInput.includes(".")) {
          currentInput += ".";
        }
      } else {
        if (currentInput === "0" || newCalculation) {
          currentInput = val;
          newCalculation = false;
        } else {
          currentInput += val;
        }
      }
    } 
    else if (key.classList.contains("op") || val === "^") {
      if (operator && !newCalculation) {
        currentInput = evaluate(previousInput, currentInput, operator);
      }
      operator = val;
      previousInput = currentInput;
      newCalculation = true;
    } 
    else if (key.classList.contains("eq")) {
      if (operator && !newCalculation) {
        currentInput = evaluate(previousInput, currentInput, operator);
        previousInput = "";
        operator = null;
        newCalculation = true;
      }
    }
    else if (key.classList.contains("act")) {
      if (val === "ac") {
        currentInput = "0";
        previousInput = "";
        operator = null;
      } else if (val === "c") {
        currentInput = "0";
      } else if (val === "back") {
        if (currentInput !== "0" && currentInput.length > 1) {
          currentInput = currentInput.slice(0, -1);
        } else {
          currentInput = "0";
        }
      }
    }
    else if (key.classList.contains("func")) {
      const num = parseFloat(currentInput);
      if (val === "sin") currentInput = Math.sin(num).toString();
      else if (val === "cos") currentInput = Math.cos(num).toString();
      else if (val === "tan") currentInput = Math.tan(num).toString();
      else if (val === "sqrt") currentInput = Math.sqrt(num).toString();
      else if (val === "ln") currentInput = Math.log(num).toString();
      else if (val === "log") currentInput = Math.log10(num).toString();
      else if (val === "pi") { currentInput = Math.PI.toString(); newCalculation = true; }
      newCalculation = true;
    }
    else if (key.classList.contains("mem")) {
      if (val === "mc") memory = 0;
      else if (val === "mr") { currentInput = memory.toString(); newCalculation = true; }
      else if (val === "m+") memory += parseFloat(currentInput) || 0;
      else if (val === "m-") memory -= parseFloat(currentInput) || 0;
    }

    updateDisplay();
  });
});

// Init
applyPrefs(loadPrefs());
loadHistoryUI();
 newCalculation = true; }
      else if (val === "m+") memory += parseFloat(currentInput) || 0;
      else if (val === "m-") memory -= parseFloat(currentInput) || 0;
    }

    updateDisplay();
  });
});

// Init
applyPrefs(loadPrefs());
loadHistoryUI();
