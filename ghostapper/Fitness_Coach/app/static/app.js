// Fitness Coach frontend runtime.
// This file is intentionally verbose/commented because it is indexed into RAG,
// and the assistant reasons over these comments to explain UI behavior.

class FitnessCoachApp {
    constructor() {
        // Lightweight client-side observability stats shown in the sidebar.
        this.messageCount = 0;
        this.toolsUsedCount = 0;
        this.recentTools = new Set();
        this.recentSources = new Set();
        this.runtimeMode = 'openai';
        
        this.init();
    }
    
    init() {
        // DOM elements
        this.chatMessages = document.getElementById('chat-messages');
        this.userInput = document.getElementById('user-input');
        this.sendButton = document.getElementById('send-button');
        this.loadingIndicator = document.getElementById('loading-indicator');
        this.clearChatButton = document.getElementById('clear-chat');
        this.modeSelect = document.getElementById('chat-mode');
        
        // Stats elements
        this.messageCountEl = document.getElementById('message-count');
        this.toolsCountEl = document.getElementById('tools-count');
        this.recentToolsEl = document.getElementById('recent-tools');
        this.recentSourcesEl = document.getElementById('recent-sources');
        
        // System info elements
        this.modelNameEl = document.getElementById('model-name');
        this.ragChunksEl = document.getElementById('rag-chunks');
        this.runtimeModeEl = document.getElementById('runtime-mode');
        this.statusIndicator = document.getElementById('status-indicator');
        this.statusText = document.getElementById('status-text');
        
        // Event listeners
        // Enter submits; Shift+Enter keeps multiline authoring for longer prompts.
        this.sendButton.addEventListener('click', () => this.sendMessage());
        this.userInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
        
        this.clearChatButton.addEventListener('click', () => this.clearChat());
        if (this.modeSelect) {
            this.modeSelect.addEventListener('change', () => {
                this.runtimeMode = this.modeSelect.value || 'openai';
                localStorage.setItem('fitnessCoach.runtimeMode', this.runtimeMode);
                this.updateRuntimeModeDisplay();
            });
        }
        
        // Auto-resize keeps prompts readable while preserving viewport space.
        this.userInput.addEventListener('input', () => this.autoResizeTextarea());
        
        // Load system status
        this.loadSystemStatus();
        
        // Focus input
        this.userInput.focus();
    }
    
    async loadSystemStatus() {
        try {
            const response = await fetch('/api/status');
            const data = await response.json();
            
            this.modelNameEl.textContent = data.model || 'Unknown';
            this.ragChunksEl.textContent = data.rag_chunks?.toLocaleString() || '0';
            this.runtimeMode = localStorage.getItem('fitnessCoach.runtimeMode') || data.default_chat_mode || 'openai';
            if (this.modeSelect) {
                this.modeSelect.value = this.runtimeMode;
            }
            this.updateRuntimeModeDisplay();
            
            this.setStatus('connected', 'Connected');
        } catch (error) {
            console.error('Failed to load system status:', error);
            this.setStatus('error', 'Disconnected');
        }
    }
    
    setStatus(type, text) {
        this.statusText.textContent = text;
        this.statusIndicator.style.color = type === 'connected' ? '#10b981' : '#ef4444';
    }
    
    autoResizeTextarea() {
        this.userInput.style.height = 'auto';
        this.userInput.style.height = this.userInput.scrollHeight + 'px';
    }

    updateRuntimeModeDisplay() {
        if (!this.runtimeModeEl) return;
        this.runtimeModeEl.textContent = this.runtimeMode === 'local' ? 'Local' : 'OpenAI';
    }
    
    async sendMessage() {
        const message = this.userInput.value.trim();
        if (!message) return;
        
        // Disable input
        this.userInput.disabled = true;
        this.sendButton.disabled = true;
        this.showLoading(true);
        
        // Add user message to chat
        this.addMessage('user', message);
        
        // Clear input
        this.userInput.value = '';
        this.autoResizeTextarea();
        
        // Update stats
        this.messageCount++;
        this.updateStats();
        
        try {
            // Send the message to backend orchestration.
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message, mode: this.runtimeMode }),
            });
            
            const data = await response.json();
            // Backend can return structured metadata (tools/sources/evidence mode).
            // We render those details so users can audit model behavior in real time.
            
            if (data.success) {
                // Add assistant message plus observability payload.
                this.addMessage('assistant', data.reply, {
                    chunks_used: data.chunks_used,
                    tools_used: data.tools_used,
                    metadata: data.metadata,
                });
                if (data.metadata?.runtime_mode) {
                    this.runtimeMode = data.metadata.runtime_mode;
                    if (this.modeSelect) this.modeSelect.value = this.runtimeMode;
                    this.updateRuntimeModeDisplay();
                }
                
                // Update tool/source chips used by sidebar telemetry.
                if (data.tools_used) {
                    data.tools_used.forEach(tool => {
                        this.recentTools.add(tool.name);
                        this.toolsUsedCount++;
                    });
                }
                
                if (data.chunks_used) {
                    data.chunks_used.forEach(source => {
                        this.recentSources.add(source);
                    });
                }
                
                this.updateStats();
                this.updateRecentTools();
                this.updateRecentSources();
            } else {
                // Error path still renders as a chat bubble to preserve transcript continuity.
                this.addMessage('assistant', `❌ Error: ${data.reply}`, {
                    error: true,
                    reason: data.reason,
                });
            }
        } catch (error) {
            console.error('Chat error:', error);
            this.addMessage('assistant', `❌ Network error: ${error.message}`, { error: true });
        } finally {
            // Re-enable input
            this.userInput.disabled = false;
            this.sendButton.disabled = false;
            this.showLoading(false);
            this.userInput.focus();
        }
    }
    
    addMessage(role, text, options = {}) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${role}`;
        
        // Avatar
        const avatar = document.createElement('div');
        avatar.className = 'message-avatar';
        avatar.textContent = role === 'user' ? '👤' : '🤖';
        
        // Content
        const content = document.createElement('div');
        content.className = 'message-content';
        
        // Text payload is formatted as safe HTML from escaped markdown-like syntax.
        const textDiv = document.createElement('div');
        textDiv.className = 'message-text';
        textDiv.innerHTML = this.formatMessage(text);
        content.appendChild(textDiv);
        
        // Tools used block improves trust by showing which server-side functions executed.
        if (options.tools_used && options.tools_used.length > 0) {
            const toolsDiv = document.createElement('div');
            toolsDiv.className = 'message-tools';
            toolsDiv.innerHTML = '<strong>🔧 Tools Used:</strong>';
            
            options.tools_used.forEach(tool => {
                const toolItem = document.createElement('div');
                toolItem.className = 'tool-item';
                toolItem.innerHTML = `
                    <span class="tool-icon">🔧</span>
                    <span class="tool-name">${tool.name}</span>
                `;
                toolsDiv.appendChild(toolItem);
            });
            
            content.appendChild(toolsDiv);
        }
        
        // Citations block surfaces source lines so users can verify claims quickly.
        if (options.chunks_used && options.chunks_used.length > 0) {
            const citationsDiv = document.createElement('div');
            citationsDiv.className = 'message-citations';
            citationsDiv.innerHTML = '<strong>📚 Sources:</strong><br>';
            
            options.chunks_used.slice(0, 5).forEach(source => {
                const citationSpan = document.createElement('span');
                citationSpan.className = 'citation-item';
                citationSpan.textContent = source;
                citationsDiv.appendChild(citationSpan);
            });
            
            if (options.chunks_used.length > 5) {
                const moreSpan = document.createElement('span');
                moreSpan.className = 'citation-item';
                moreSpan.textContent = `+${options.chunks_used.length - 5} more`;
                citationsDiv.appendChild(moreSpan);
            }
            
            content.appendChild(citationsDiv);
        }
        
        messageDiv.appendChild(avatar);
        messageDiv.appendChild(content);
        
        this.chatMessages.appendChild(messageDiv);
        
        // Scroll to bottom (independent scrolling)
        this.scrollToBottom();
    }
    
    formatMessage(text) {
        // SECURITY: escape user/model text before injecting into innerHTML.
        // Only our small markdown subset is reintroduced as HTML tags after escaping.
        let formatted = this.escapeHtml(String(text ?? ''));
        
        // Bold markdown.
        formatted = formatted.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        
        // Inline code markdown.
        formatted = formatted.replace(/`([^`]+)`/g, '<code>$1</code>');
        
        // Preserve line breaks.
        formatted = formatted.replace(/\n/g, '<br>');
        
        // Very small list parser; keeps frontend dependency-free.
        formatted = formatted.replace(/^- (.+)$/gm, '<li>$1</li>');
        formatted = formatted.replace(/(<li>.*<\/li>)/s, '<ul>$1</ul>');
        
        return formatted;
    }

    escapeHtml(value) {
        return value
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;');
    }
    
    scrollToBottom() {
        // Smooth scroll to bottom - INDEPENDENT SCROLLING
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }
    
    showLoading(show) {
        if (show) {
            this.loadingIndicator.classList.add('active');
        } else {
            this.loadingIndicator.classList.remove('active');
        }
    }
    
    updateStats() {
        this.messageCountEl.textContent = this.messageCount;
        this.toolsCountEl.textContent = this.toolsUsedCount;
    }
    
    updateRecentTools() {
        if (this.recentTools.size === 0) {
            this.recentToolsEl.innerHTML = '<p class="empty-state">No tools used yet</p>';
            return;
        }
        
        this.recentToolsEl.innerHTML = '';
        Array.from(this.recentTools).slice(-5).reverse().forEach(tool => {
            const toolTag = document.createElement('div');
            toolTag.className = 'tool-tag';
            toolTag.textContent = tool;
            this.recentToolsEl.appendChild(toolTag);
        });
    }
    
    updateRecentSources() {
        if (this.recentSources.size === 0) {
            this.recentSourcesEl.innerHTML = '<p class="empty-state">No sources cited yet</p>';
            return;
        }
        
        this.recentSourcesEl.innerHTML = '';
        Array.from(this.recentSources).slice(-5).reverse().forEach(source => {
            const sourceTag = document.createElement('div');
            sourceTag.className = 'source-tag';
            sourceTag.textContent = source;
            this.recentSourcesEl.appendChild(sourceTag);
        });
    }
    
    clearChat() {
        // Local-only clear. Server-side memory is intentionally preserved.
        if (!confirm('Clear all messages? This cannot be undone.')) {
            return;
        }
        
        // Keep only welcome message
        const messages = this.chatMessages.querySelectorAll('.message');
        messages.forEach((msg, index) => {
            if (index > 0) { // Skip first (welcome) message
                msg.remove();
            }
        });
        
        // Reset stats
        this.messageCount = 0;
        this.toolsUsedCount = 0;
        this.recentTools.clear();
        this.recentSources.clear();
        
        this.updateStats();
        this.updateRecentTools();
        this.updateRecentSources();
        
        this.userInput.focus();
    }
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.app = new FitnessCoachApp();
});
